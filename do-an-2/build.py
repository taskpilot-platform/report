#!/usr/bin/env python3
"""Dựng báo cáo Đồ án 2 (.docx) từ các file trong src/.

    python build.py            # ghi file .docx
    powershell -File finish.ps1   # cập nhật mục lục bằng Word và xuất PDF

Cú pháp trong src/*.md
    # Chương        ## Mục        ### Tiểu mục
    #! TIÊU ĐỀ      chương không đánh số (Tóm tắt, Tài liệu tham khảo, Phụ lục)
    - gạch đầu dòng        1. danh sách đánh số        **đậm** *nghiêng* `mã`
    [@khoa]         trích dẫn tài liệu trong refs.py
    {hinh:id} {bang:id}    tham chiếu hình, bảng (tự đánh số lại khi cập nhật field trong Word)
    !hinh id | file | chú thích | bề rộng cm
    !congthuc id    công thức khai báo trong formulas.py, tham chiếu bằng {ct:id}
    !bang id | chú thích | bề rộng từng cột cm    ... các dòng ô cách nhau bằng " | " ...   !het
    ```  ... mã nguồn ...  ```
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING, WD_TAB_ALIGNMENT, WD_TAB_LEADER
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from formulas import omath  # noqa: E402
from refs import REFS  # noqa: E402

OUT = HERE / "DA2_23520952_PhanLeMinh_23521476_DangPhuThien_SE122.R11.docx"
FONT = "Times New Roman"
MONO = "Consolas"
BODY_CM = 15.5
HEAD_FILL = "DCE6F2"
CHAPTERS = [
    "00-tomtat.md", "01-tongquan.md", "02-lythuyet.md", "03-thietke.md",
    "04-xaydung.md", "05-danhgia.md", "06-ketluan.md",
]
APPENDIX = ["90-phuluc.md"]
# "python build.py --nhap <tệp.docx>": dựng bản nháp từ các chương đã có, bỏ qua chương còn thiếu.
DRAFT = Path(sys.argv[2]) if sys.argv[1:2] == ["--nhap"] else None
if DRAFT:
    OUT = DRAFT.resolve()
    CHAPTERS = [name for name in CHAPTERS if (HERE / "src" / name).exists()]
    APPENDIX = [name for name in APPENDIX if (HERE / "src" / name).exists()]


# ---------------------------------------------------------------- low-level XML helpers
def el(tag: str, **attrs):
    node = OxmlElement(tag)
    for key, value in attrs.items():
        node.set(qn("w:" + key), str(value))
    return node


def set_fonts(rpr, name: str) -> None:
    fonts = rpr.find(qn("w:rFonts"))
    if fonts is None:
        fonts = el("w:rFonts")
        rpr.insert(0, fonts)
    for key in list(fonts.attrib):
        del fonts.attrib[key]
    for key in ("ascii", "hAnsi", "cs", "eastAsia"):
        fonts.set(qn("w:" + key), name)


def add_field(par, instr: str, cached: str, bold=None, italic=None) -> None:
    """Insert a complex field with a cached result."""
    def run():
        r = par.add_run()
        if bold is not None:
            r.bold = bold
        if italic is not None:
            r.italic = italic
        return r
    run()._r.append(el("w:fldChar", fldCharType="begin"))
    text = el("w:instrText")
    text.set(qn("xml:space"), "preserve")
    text.text = f" {instr} "
    run()._r.append(text)
    run()._r.append(el("w:fldChar", fldCharType="separate"))
    result = run()
    result.text = cached
    run()._r.append(el("w:fldChar", fldCharType="end"))


class Builder:
    def __init__(self) -> None:
        self.doc = Document()
        self.chapter = 0
        self.counts = {"Hình": 0, "Bảng": 0, "CT": 0}
        self.labels: dict[str, str] = {}
        self.numbered_chapter = False
        self.bookmark = 100
        self.used_refs: set[str] = set()
        self.ref_no = {key: i for i, (key, _lang, _text) in enumerate(REFS, 1)}
        self.words = 0
        self._numbering()
        self._styles()

    # ------------------------------------------------------------ styles
    def _style(self, name, size, bold=False, italic=False, align=None, before=0, after=0,
               line=1.5, first=None, left=None, keep=False, font=FONT, color=None, base="Normal", kind=1):
        styles = self.doc.styles
        try:
            style = styles[name]
        except KeyError:
            style = styles.add_style(name, kind)
        if base and name != "Normal":
            style.base_style = styles[base]
        style.font.name = font
        set_fonts(style.element.get_or_add_rPr(), font)
        style.font.size = Pt(size)
        style.font.bold = bold
        style.font.italic = italic
        style.font.color.rgb = RGBColor(0, 0, 0) if color is None else RGBColor.from_string(color)
        fmt = style.paragraph_format
        fmt.space_before = Pt(before)
        fmt.space_after = Pt(after)
        fmt.line_spacing = line
        if align is not None:
            fmt.alignment = align
        fmt.first_line_indent = Cm(first) if first is not None else None
        fmt.left_indent = Cm(left) if left is not None else None
        fmt.keep_with_next = keep
        fmt.widow_control = True
        return style

    def _styles(self) -> None:
        A = WD_ALIGN_PARAGRAPH
        defaults = self.doc.styles.element.find(qn("w:docDefaults"))
        if defaults is not None:
            rpr = defaults.find(".//" + qn("w:rPr"))
            set_fonts(rpr, FONT)
            lang = rpr.find(qn("w:lang"))
            if lang is None:
                lang = el("w:lang")
                rpr.append(lang)
            lang.set(qn("w:val"), "vi-VN")
            lang.set(qn("w:eastAsia"), "en-US")
        self._style("Normal", 13, line=1.5, base=None)
        self._style("Body Text", 13, align=A.JUSTIFY, after=6, first=1.0)
        self._style("Heading 1", 14, bold=True, align=A.CENTER, before=0, after=14, keep=True)
        self._style("Heading 2", 13, bold=True, align=A.LEFT, before=12, after=6, keep=True)
        self._style("Heading 3", 13, bold=True, align=A.LEFT, before=8, after=4, keep=True)
        self._style("Heading 4", 13, bold=True, italic=True, align=A.LEFT, before=6, after=4, keep=True)
        for level in (1, 2, 3, 4):
            ppr = self.doc.styles[f"Heading {level}"].element.get_or_add_pPr()
            for old in ppr.findall(qn("w:numPr")):
                ppr.remove(old)
            num = el("w:numPr")
            num.append(el("w:ilvl", val=level - 1))
            num.append(el("w:numId", val=self.heading_num))
            # numPr must follow keepNext/keepLines/pageBreakBefore/widowControl
            anchor = None
            for tag in ("w:keepNext", "w:keepLines", "w:pageBreakBefore", "w:framePr", "w:widowControl"):
                found = ppr.find(qn(tag))
                if found is not None:
                    anchor = found
            if anchor is not None:
                anchor.addnext(num)
            else:
                ppr.insert(0, num)
        self.doc.styles["Heading 1"].paragraph_format.page_break_before = True
        self._style("Front Title", 14, bold=True, align=A.CENTER, before=0, after=14, keep=True)
        self.doc.styles["Front Title"].paragraph_format.page_break_before = True
        self._style("Caption", 12, italic=True, align=A.CENTER, before=4, after=10, line=1.15)
        self._style("Table Caption", 12, italic=True, align=A.CENTER, before=8, after=4, line=1.15, keep=True,
                    base="Caption")
        self._style("Figure", 13, align=A.CENTER, before=8, after=2, line=1.0, keep=True)
        self._style("Table Text", 11.5, align=A.LEFT, before=1.5, after=1.5, line=1.1)
        self._style("List Bullet", 13, align=A.JUSTIFY, after=3)
        self._style("List Number", 13, align=A.JUSTIFY, after=3)
        self._style("Reference", 12, align=A.LEFT, after=4, line=1.15)
        self._style("Reference Group", 13, bold=True, align=A.LEFT, before=8, after=4, keep=True)
        self._style("Code Block", 9.5, align=A.LEFT, line=1.05, font=MONO)
        self._style("Cover", 13, align=A.CENTER, line=1.3)
        self._style("Signature", 13, align=A.CENTER, line=1.5)
        width = Cm(BODY_CM)
        # Word nhận ra các kiểu này theo tên có sẵn, viết thường.
        for name, left, bold in (("toc 1", 0, True), ("toc 2", 0.5, False), ("toc 3", 1.1, False),
                                 ("table of figures", 0, False)):
            style = self._style(name, 13, bold=bold, align=A.LEFT, before=3 if bold else 0, after=1.0,
                                line=1.05, left=left)
            style.element.attrib.pop(qn("w:customStyle"), None)
            style.paragraph_format.tab_stops.add_tab_stop(width, WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS)

    # ------------------------------------------------------------ numbering
    def _abstract(self, aid: int, levels) -> None:
        root = self.doc.part.numbering_part.element
        abstract = el("w:abstractNum", abstractNumId=aid)
        abstract.append(el("w:multiLevelType", val="multilevel"))
        for ilvl, (fmt, text, left, hanging, suffix, pstyle, font) in enumerate(levels):
            lvl = el("w:lvl", ilvl=ilvl)
            lvl.append(el("w:start", val=1))
            lvl.append(el("w:numFmt", val=fmt))
            if pstyle:
                lvl.append(el("w:pStyle", val=pstyle))
            if suffix:
                lvl.append(el("w:suff", val=suffix))
            lvl.append(el("w:lvlText", val=text))
            lvl.append(el("w:lvlJc", val="left"))
            ppr = el("w:pPr")
            ppr.append(el("w:ind", left=left, hanging=hanging))
            lvl.append(ppr)
            if font:
                rpr = el("w:rPr")
                rpr.append(el("w:rFonts", ascii=font, hAnsi=font, hint="default"))
                lvl.append(rpr)
            abstract.append(lvl)
        first_num = root.find(qn("w:num"))
        if first_num is not None:
            first_num.addprevious(abstract)
        else:
            root.append(abstract)

    def _num(self, aid: int, restart=False) -> int:
        root = self.doc.part.numbering_part.element
        ids = [int(n.get(qn("w:numId"))) for n in root.findall(qn("w:num"))]
        nid = max(ids + [100]) + 1
        num = el("w:num", numId=nid)
        num.append(el("w:abstractNumId", val=aid))
        if restart:
            over = el("w:lvlOverride", ilvl=0)
            over.append(el("w:startOverride", val=1))
            num.append(over)
        root.append(num)
        return nid

    def _numbering(self) -> None:
        self._abstract(901, [
            ("decimal", "Chương %1.", 0, 0, "space", "Heading1", None),
            ("decimal", "%1.%2.", 0, 0, "space", "Heading2", None),
            ("decimal", "%1.%2.%3.", 0, 0, "space", "Heading3", None),
            ("decimal", "%1.%2.%3.%4.", 0, 0, "space", "Heading4", None),
        ])
        self._abstract(902, [("bullet", "\u2013", 851, 284, None, None, None),
                             ("bullet", "+", 1276, 284, None, None, None)])
        self._abstract(903, [("decimal", "%1.", 851, 397, None, None, None)])
        self.heading_num = self._num(901)
        self.bullet_num = self._num(902)
        self.list_num = None

    # ------------------------------------------------------------ inline text
    TOKEN = re.compile(r"(\*\*.+?\*\*|`[^`]+`|(?<![\w*])\*[^*\s][^*]*\*(?!\w)|\[@[^\]]+\]|\{(?:hinh|bang|ct):[\w-]+\})")

    def inline(self, par, text: str, bold=None, italic=None) -> None:
        for part in self.TOKEN.split(text):
            if not part:
                continue
            if part.startswith("**") and part.endswith("**"):
                self.inline(par, part[2:-2], bold=True, italic=italic)
            elif part.startswith("`"):
                run = par.add_run(part[1:-1])
                run.font.name = MONO
                set_fonts(run._r.get_or_add_rPr(), MONO)
                size = par.style.font.size.pt if par.style.font.size else 13
                run.font.size = Pt(max(8.5, size - 2))
                run.bold, run.italic = bold, italic
            elif part.startswith("[@"):
                numbers = []
                for key in part[2:-1].replace("@", "").split(","):
                    key = key.strip()
                    if key not in self.ref_no:
                        raise SystemExit(f"Thiếu tài liệu tham khảo: {key}")
                    self.used_refs.add(key)
                    numbers.append(self.ref_no[key])
                run = par.add_run(", ".join(f"[{n}]" for n in sorted(numbers)))
                run.bold, run.italic = bold, italic
            elif part.startswith("{"):
                kind, key = part[1:-1].split(":")
                label = self.labels.get(f"{kind}:{key}")
                if label is None:
                    raise SystemExit(f"Tham chiếu tới mục chưa khai báo: {part}")
                add_field(par, f"REF {kind}_{key.replace('-', '_')} \\h", label, bold, italic)
            elif part.startswith("*") and part.endswith("*") and len(part) > 2:
                self.inline(par, part[1:-1], bold=bold, italic=True)
            else:
                run = par.add_run(part)
                run.bold, run.italic = bold, italic
        self.words += len(text.split())

    def para(self, text: str, style="Body Text"):
        par = self.doc.add_paragraph(style=style)
        self.inline(par, text)
        return par

    # ------------------------------------------------------------ blocks
    def heading(self, text: str, level: int, numbered=True):
        par = self.doc.add_paragraph(style=f"Heading {level}")
        if level == 1:
            text = text.upper()
            self.numbered_chapter = numbered
            if numbered:
                self.chapter += 1
            self.counts = {"Hình": 0, "Bảng": 0, "CT": 0}
        if not numbered:
            ppr = par._p.get_or_add_pPr()
            num = el("w:numPr")
            num.append(el("w:ilvl", val=0))
            num.append(el("w:numId", val=0))
            ppr.append(num)
        par.add_run(text)
        self.words += len(text.split())
        return par

    def caption(self, kind: str, key: str, text: str, style: str):
        par = self.doc.add_paragraph(style=style)
        self.counts[kind] += 1
        number = self.counts[kind]
        prefix = "hinh" if kind == "Hình" else "bang"
        self.bookmark += 1
        start = el("w:bookmarkStart", id=self.bookmark, name=f"{prefix}_{key.replace('-', '_')}")
        par._p.append(start)
        par.add_run(f"{kind} ")
        add_field(par, "STYLEREF 1 \\s", str(self.chapter))
        par.add_run(".")
        add_field(par, f"SEQ {kind} \\* ARABIC \\s 1", str(number))
        par._p.append(el("w:bookmarkEnd", id=self.bookmark))
        self.inline(par, ": " + text)
        return par

    def formula(self, key: str) -> None:
        par = self.doc.add_paragraph(style="Normal")
        fmt = par.paragraph_format
        fmt.space_before, fmt.space_after = Pt(4), Pt(8)
        fmt.tab_stops.add_tab_stop(Cm(BODY_CM / 2), WD_TAB_ALIGNMENT.CENTER)
        fmt.tab_stops.add_tab_stop(Cm(BODY_CM), WD_TAB_ALIGNMENT.RIGHT)
        par.add_run("\t")
        par._p.append(omath(key))
        par.add_run("\t")
        self.counts["CT"] += 1
        self.bookmark += 1
        par._p.append(el("w:bookmarkStart", id=self.bookmark, name=f"ct_{key.replace('-', '_')}"))
        par.add_run("(")
        add_field(par, "STYLEREF 1 \\s", str(self.chapter))
        par.add_run(".")
        add_field(par, "SEQ Congthuc \\* ARABIC \\s 1", str(self.counts["CT"]))
        par.add_run(")")
        par._p.append(el("w:bookmarkEnd", id=self.bookmark))

    def figure(self, key: str, path: str, text: str, width: float) -> None:
        source = HERE / path
        if not source.exists():
            raise SystemExit(f"Thiếu ảnh {source}")
        from PIL import Image
        with Image.open(source) as image:
            w, h = image.size
        max_height = 17.5
        width = min(width, BODY_CM, max_height * w / h)
        par = self.doc.add_paragraph(style="Figure")
        shape = par.add_run().add_picture(str(source), width=Cm(width))
        plain = re.sub(r"[*`]|\[@[^\]]+\]|\{[^}]+\}", "", text)
        shape._inline.docPr.set("descr", plain)
        shape._inline.docPr.set("name", f"hinh-{key}")
        self.caption("Hình", key, text, "Caption")

    def table(self, key, text, widths, rows, numbered=True) -> None:
        if key:
            if self.numbered_chapter:
                self.caption("Bảng", key, text, "Table Caption")
            else:
                # Bảng trong phụ lục tự mang số, ví dụ "Bảng A.1: ..."
                label, rest = text.split(": ", 1)
                par = self.doc.add_paragraph(style="Table Caption")
                self.bookmark += 1
                par._p.append(el("w:bookmarkStart", id=self.bookmark, name=f"bang_{key.replace('-', '_')}"))
                par.add_run(label)
                par._p.append(el("w:bookmarkEnd", id=self.bookmark))
                self.inline(par, ": " + rest)
        columns = len(rows[0])
        if len(widths) != columns:
            raise SystemExit(f"Bảng {key}: {len(widths)} bề rộng cho {columns} cột")
        scale = BODY_CM / sum(widths)
        dxa = [round(w * scale * 567) for w in widths]
        table = self.doc.add_table(rows=0, cols=columns)
        table.style = "Table Grid"
        table.alignment = WD_TABLE_ALIGNMENT.CENTER
        table.autofit = False
        props = table._tbl.tblPr
        for old in props.findall(qn("w:tblW")):
            props.remove(old)
        width_node = el("w:tblW", w=sum(dxa), type="dxa")
        jc = props.find(qn("w:jc"))
        if jc is not None:
            jc.addprevious(width_node)
        else:
            props.append(width_node)
        borders = el("w:tblBorders")
        for side in ("top", "left", "bottom", "right", "insideH", "insideV"):
            borders.append(el(f"w:{side}", val="single", sz=4, space=0, color="8A94A6"))
        layout = props.find(qn("w:tblLayout"))
        margins = el("w:tblCellMar")
        for side in ("top", "left", "bottom", "right"):
            margins.append(el(f"w:{side}", w=85 if side in ("left", "right") else 28, type="dxa"))
        if layout is not None:
            layout.addprevious(borders)
            layout.addnext(margins)
        else:
            props.append(borders)
            props.append(margins)
        grid = table._tbl.tblGrid
        for col, w in zip(grid.findall(qn("w:gridCol")), dxa):
            col.set(qn("w:w"), str(w))
        for index, row in enumerate(rows):
            if len(row) != columns:
                raise SystemExit(f"Bảng {key}: dòng {index} có {len(row)} ô, cần {columns}: {row}")
            cells = table.add_row()
            trpr = cells._tr.get_or_add_trPr()
            trpr.append(el("w:cantSplit"))
            if index == 0:
                trpr.append(el("w:tblHeader"))
            for cell, content, w in zip(cells.cells, row, dxa):
                tcpr = cell._tc.get_or_add_tcPr()
                for old in tcpr.findall(qn("w:tcW")):
                    tcpr.remove(old)
                tcpr.insert(0, el("w:tcW", w=w, type="dxa"))
                if index == 0:
                    tcpr.append(el("w:shd", val="clear", color="auto", fill=HEAD_FILL))
                tcpr.append(el("w:vAlign", val="center" if index == 0 else "top"))
                pieces = content.split("<br>")
                for i, piece in enumerate(pieces):
                    par = cell.paragraphs[0] if i == 0 else cell.add_paragraph()
                    par.style = self.doc.styles["Table Text"]
                    if index == 0:
                        par.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    if index < len(rows) - 1 and (index == 0 or len(rows) <= 10):  # bảng nhỏ nằm trọn một trang
                        par.paragraph_format.keep_with_next = True
                    self.inline(par, piece.strip(), bold=True if index == 0 else None)
        spacer = self.doc.add_paragraph(style="Normal")
        spacer.paragraph_format.space_after = Pt(4)
        spacer.paragraph_format.line_spacing = Pt(8)
        spacer.paragraph_format.line_spacing_rule = WD_LINE_SPACING.EXACTLY

    def code(self, lines: list[str]) -> None:
        for i, line in enumerate(lines):
            par = self.doc.add_paragraph(style="Code Block")
            ppr = par._p.get_or_add_pPr()
            if i < len(lines) - 1:
                par.paragraph_format.keep_with_next = True
            border = el("w:pBdr")
            for side in ("top", "left", "bottom", "right"):
                border.append(el(f"w:{side}", val="single", sz=4, space=4, color="B8C0CC"))
            shade = el("w:shd", val="clear", color="auto", fill="F5F7FA")
            keep = ppr.find(qn("w:keepNext"))
            if keep is not None:
                keep.addnext(border)
            else:
                style = ppr.find(qn("w:pStyle"))
                style.addnext(border)
            border.addnext(shade)
            par.paragraph_format.left_indent = Cm(0.2)
            par.paragraph_format.right_indent = Cm(0.2)
            run = par.add_run(line if line else " ")
            text = run._r.find(qn("w:t"))
            if text is not None:
                text.set(qn("xml:space"), "preserve")
        spacer = self.doc.add_paragraph(style="Normal")
        spacer.paragraph_format.line_spacing = Pt(8)
        spacer.paragraph_format.line_spacing_rule = WD_LINE_SPACING.EXACTLY

    def list_item(self, text: str, ordered: bool) -> None:
        par = self.doc.add_paragraph(style="List Number" if ordered else "List Bullet")
        ppr = par._p.get_or_add_pPr()
        num = el("w:numPr")
        num.append(el("w:ilvl", val=0))
        num.append(el("w:numId", val=self.list_num if ordered else self.bullet_num))
        style = ppr.find(qn("w:pStyle"))
        style.addnext(num)
        self.inline(par, text)

    # ------------------------------------------------------------ parsing
    @staticmethod
    def cells(line: str) -> list[str]:
        return [c.strip().replace("&#124;", "|") for c in re.split(r"\s\|\s", line.strip())]

    def scan_labels(self, text: str, chapter: int) -> int:
        counts = {"hinh": 0, "bang": 0, "ct": 0}
        numbered = False
        for line in text.splitlines():
            if line.startswith("#! "):
                counts, numbered = {"hinh": 0, "bang": 0, "ct": 0}, False
            elif line.startswith("# "):
                chapter += 1
                counts, numbered = {"hinh": 0, "bang": 0, "ct": 0}, True
            match = re.match(r"!(hinh|bang|congthuc) ([\w-]+)", line)
            own = re.match(r"!bang [\w-]+ \| (Bảng [A-Z]\.\d+): ", line)
            if match and own and not numbered:
                self.labels[f"bang:{match.group(2)}"] = own.group(1)
            if match and numbered:
                kind, key = match.groups()
                kind = "ct" if kind == "congthuc" else kind
                counts[kind] += 1
                name = f"{kind}:{key}"
                if name in self.labels:
                    raise SystemExit(f"Trùng mã {name}")
                number = f"{chapter}.{counts[kind]}"
                self.labels[name] = {"hinh": f"Hình {number}", "bang": f"Bảng {number}", "ct": f"({number})"}[kind]
        return chapter

    def feed(self, text: str) -> None:
        lines = text.splitlines()
        i, buffer, in_list = 0, [], None

        def flush():
            if buffer:
                self.para(" ".join(buffer))
                buffer.clear()

        while i < len(lines):
            line = lines[i].rstrip()
            ordered = re.match(r"\d+\. (.*)", line)
            if line.startswith("```"):
                flush()
                block = []
                i += 1
                while not lines[i].startswith("```"):
                    block.append(lines[i].rstrip())
                    i += 1
                self.code(block)
            elif line.startswith("#"):
                flush()
                in_list = None
                match = re.match(r"(#+)(!?) (.*)", line)
                self.heading(match.group(3), len(match.group(1)), numbered=not match.group(2))
            elif line.startswith("!congthuc "):
                flush()
                self.formula(line[10:].strip())
            elif line.startswith("!hinh "):
                flush()
                key, path, text_, width = [p.strip() for p in line[6:].split(" | ")]
                self.figure(key, path, text_, float(width))
            elif line.startswith("!bang "):
                flush()
                key, text_, widths = [p.strip() for p in line[6:].split(" | ")]
                rows = []
                i += 1
                while lines[i].strip() != "!het":
                    if lines[i].strip():
                        rows.append(self.cells(lines[i]))
                    i += 1
                self.table(key, text_, [float(w) for w in widths.split()], rows)
            elif line.startswith("- "):
                flush()
                item = [line[2:]]
                while i + 1 < len(lines) and lines[i + 1].startswith("  ") and lines[i + 1].strip():
                    i += 1
                    item.append(lines[i].strip())
                self.list_item(" ".join(item), ordered=False)
                in_list = "bullet"
            elif ordered:
                flush()
                if in_list != "number":
                    self.list_num = self._num(903, restart=True)
                item = [ordered.group(1)]
                while i + 1 < len(lines) and lines[i + 1].startswith("  ") and lines[i + 1].strip():
                    i += 1
                    item.append(lines[i].strip())
                self.list_item(" ".join(item), ordered=True)
                in_list = "number"
            elif not line.strip():
                flush()
                if i + 1 < len(lines) and not re.match(r"(\d+\. |- )", lines[i + 1]):
                    in_list = None
            else:
                buffer.append(line.strip())
            i += 1
        flush()

    # ------------------------------------------------------------ document parts
    def page(self, section, numbered: bool, border=False, restart=False) -> None:
        section.page_width, section.page_height = Cm(21), Cm(29.7)
        section.top_margin, section.bottom_margin = Cm(3), Cm(3.5)
        section.left_margin, section.right_margin = Cm(3.5), Cm(2)
        section.header_distance = section.footer_distance = Cm(1.5)
        sect = section._sectPr
        for tag in ("w:pgBorders", "w:pgNumType"):
            for old in sect.findall(qn(tag)):
                sect.remove(old)
        anchor = sect.find(qn("w:pgMar"))
        if border:
            box = el("w:pgBorders", offsetFrom="text")
            for side in ("top", "left", "bottom", "right"):
                box.append(el(f"w:{side}", val="thinThickSmallGap", sz=18, space=10, color="1F3864"))
            anchor.addnext(box)
            anchor = box
        if restart:
            anchor.addnext(el("w:pgNumType", start=1))
        section.footer.is_linked_to_previous = False
        par = section.footer.paragraphs[0]
        par.alignment = WD_ALIGN_PARAGRAPH.CENTER
        for run in list(par.runs):
            run._r.getparent().remove(run._r)
        if numbered:
            add_field(par, "PAGE", "1")

    def cover(self) -> None:
        self.page(self.doc.sections[0], numbered=False, border=True)

        def line(text="", size=13, bold=False, before=0, after=0):
            par = self.doc.add_paragraph(style="Cover")
            par.paragraph_format.space_before, par.paragraph_format.space_after = Pt(before), Pt(after)
            if text:
                run = par.add_run(text)
                run.bold = bold
                run.font.size = Pt(size)
            return par

        line("ĐẠI HỌC QUỐC GIA TP. HỒ CHÍ MINH", 13, before=6)
        line("TRƯỜNG ĐẠI HỌC CÔNG NGHỆ THÔNG TIN", 14, True)
        line("KHOA CÔNG NGHỆ PHẦN MỀM", 14, True, after=24)
        logo = line()
        logo.add_run().add_picture(str(HERE / "img/uit-logo.jpg"), width=Cm(4.6))
        line("ĐỒ ÁN 2", 18, True, before=34, after=8)
        line("PHÁT TRIỂN HỆ THỐNG QUẢN LÝ DỰ ÁN THÔNG MINH TÍCH HỢP AI AGENT", 20, True, before=6, after=54)
        line("GIẢNG VIÊN HƯỚNG DẪN", 13, True)
        line("ThS. TRẦN THỊ HỒNG YẾN", 14, True, after=16)
        line("SINH VIÊN THỰC HIỆN", 13, True)
        line("PHAN LÊ MINH – 23520952", 14, True)
        line("ĐẶNG PHÚ THIỆN – 23521476", 14, True, after=8)
        line("LỚP: SE122.R11", 13, after=112)
        line("TP. HỒ CHÍ MINH, 2026", 13, True)

    def front(self) -> None:
        section = self.doc.add_section(WD_SECTION.NEW_PAGE)
        self.page(section, numbered=False)
        title = self.para("LỜI CẢM ƠN", "Front Title")
        title.paragraph_format.page_break_before = False
        thanks = (HERE / "src/loi-cam-on.md").read_text(encoding="utf-8").strip().split("\n\n")
        for block in thanks:
            if block.startswith(">"):
                for item in block.splitlines():
                    par = self.para(item.lstrip("> ").strip(), "Signature")
                    par.paragraph_format.left_indent = Cm(7)
            else:
                self.para(" ".join(block.split()))
        self.para("MỤC LỤC", "Front Title")
        self._toc('TOC \\o "1-3" \\h \\z \\u')
        self.para("DANH MỤC HÌNH", "Front Title")
        self._toc('TOC \\h \\z \\c "Hình"')
        title = self.para("DANH MỤC BẢNG", "Front Title")
        title.paragraph_format.page_break_before = False
        title.paragraph_format.space_before = Pt(20)
        self._toc('TOC \\h \\z \\c "Bảng"')
        self.para("DANH MỤC TỪ VIẾT TẮT", "Front Title")
        rows = [["Từ viết tắt", "Dạng đầy đủ", "Giải thích"]]
        for raw in (HERE / "src/tu-viet-tat.txt").read_text(encoding="utf-8").splitlines():
            if raw.strip():
                rows.append(self.cells(raw))
        self.table("", "", [2.2, 6.6, 6.7], rows)

    def _toc(self, instr: str) -> None:
        par = self.doc.add_paragraph(style="Normal")
        add_field(par, instr, "Mở bằng Word, chọn toàn bộ và bấm F9 để cập nhật mục này.")

    def references(self) -> None:
        self.heading("Tài liệu tham khảo", 1, numbered=False)
        for lang, title in (("vi", "Tài liệu tiếng Việt"), ("en", "Tài liệu tiếng Anh")):
            entries = [(key, text) for key, code, text in REFS if code == lang]
            if not entries:
                continue
            self.doc.add_paragraph(title, style="Reference Group")
            for key, text in entries:
                par = self.doc.add_paragraph(style="Reference")
                par.paragraph_format.left_indent = Cm(1.1)
                par.paragraph_format.first_line_indent = Cm(-1.1)
                par.paragraph_format.tab_stops.add_tab_stop(Cm(1.1))
                par.add_run(f"[{self.ref_no[key]}]\t")
                self.inline(par, text)

    def build(self) -> None:
        texts = [(HERE / "src" / name).read_text(encoding="utf-8") for name in CHAPTERS]
        chapter = 0
        for text in texts + [(HERE / "src" / name).read_text(encoding="utf-8") for name in APPENDIX]:
            chapter = self.scan_labels(text, chapter)
        self.cover()
        self.front()
        section = self.doc.add_section(WD_SECTION.NEW_PAGE)
        self.page(section, numbered=True, restart=True)
        self.words = 0
        first = True
        for text in texts:
            before = len(self.doc.paragraphs)
            self.feed(text)
            if first:
                self.doc.paragraphs[before].paragraph_format.page_break_before = False
                first = False
        body_words = self.words
        self.references()
        for name in APPENDIX:
            self.feed((HERE / "src" / name).read_text(encoding="utf-8"))
        unused = [key for key in self.ref_no if key not in self.used_refs]
        if unused and not DRAFT:
            raise SystemExit("Tài liệu chưa được trích dẫn: " + ", ".join(unused))
        core = self.doc.core_properties
        core.title = "Phát triển hệ thống quản lý dự án thông minh tích hợp AI Agent"
        core.subject = "Báo cáo Đồ án 2 – SE122.R11"
        core.author = "Phan Lê Minh, Đặng Phú Thiện"
        core.keywords = "TaskPilot, AI Agent, RAG, WebRTC, OAuth2, quản lý dự án"
        core.comments = ""
        settings = self.doc.settings.element
        update = settings.find(qn("w:updateFields"))
        if update is not None:
            settings.remove(update)
        self.doc.save(OUT)
        print(f"{OUT.name}: {body_words} từ trong phần nội dung, {len(self.used_refs)} tài liệu tham khảo, "
              f"{sum(k.startswith('hinh') for k in self.labels)} hình, "
              f"{sum(k.startswith('bang') for k in self.labels)} bảng")


if __name__ == "__main__":
    Builder().build()
