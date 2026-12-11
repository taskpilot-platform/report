#!/usr/bin/env python3
"""Post-process the Pandoc .docx so it follows the UIT "Đồ án 1/2" format.

Pandoc gives us the content (headings, text, tables, pictures, equations), but
not the layout rules in "Phụ lục 1 - Hình thức trình bày đồ án 1/2":

* A4, margins top 3 / bottom 3.5 / left 3.5 / right 2 cm.
* Times New Roman 13 pt, line spacing 1.5.
* A real cover page, no page number on cover, "Lời cảm ơn" and "Mục lục";
  page numbers (Arabic, centered, bottom) start at "Tóm tắt".
* Chapter / section numbers are *automatic* (Chương 1., 1.1., 1.1.1.), linked to
  the Heading 1-4 styles, so editing the report in Word never needs manual
  renumbering.
* Tables with borders, bold shaded header row repeated on every page.

It is called at the end of build_report_docx.py, which supplies the metadata and the logo.
Running it twice on the same file would add a second cover, so always start from a fresh Pandoc output.
"""

from __future__ import annotations

import copy
import re
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Cm, Pt, Twips

FONT = "Times New Roman"
TEXT_WIDTH_CM = 21.0 - 3.5 - 2.0
REFERENCE_NUM_ID = 881  # private list for the bibliography ([1], [2], ...)
HEADING_NUM_ID = 880  # our own multilevel list (abstractNum and num share this id)

# Unnumbered, centered titles of the front matter (style "Title", not in the TOC).
FRONT_TITLES = {
    "LỜI CẢM ƠN",
    "MỤC LỤC",
    "DANH MỤC HÌNH ẢNH",
    "DANH MỤC BẢNG BIỂU",
    "DANH MỤC CÔNG THỨC",
    "DANH MỤC TỪ VIẾT TẮT",
    "TÓM TẮT ĐỀ TÀI",
}
# Unnumbered chapters that still belong to the TOC (Heading 1 without numbering).
UNNUMBERED_H1 = {"TÀI LIỆU THAM KHẢO", "PHỤ LỤC"}

HEADING_INDENT = {  # style -> (ilvl, left twips, hanging twips)
    "Heading 2": (1, 709, 709),
    "Heading 3": (2, 1021, 1021),
    "Heading 4": (3, 1247, 1247),
}


# --------------------------------------------------------------------------- helpers
def set_fonts(element_parent, name: str = FONT) -> None:
    """Force Times New Roman for every script (ascii, hAnsi, cs, eastAsia)."""
    rpr = element_parent.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.insert(0, rfonts)
    for attr in ("ascii", "hAnsi", "cs", "eastAsia"):
        rfonts.set(qn(f"w:{attr}"), name)
    for attr in ("asciiTheme", "hAnsiTheme", "cstheme", "eastAsiaTheme"):
        if rfonts.get(qn(f"w:{attr}")) is not None:
            del rfonts.attrib[qn(f"w:{attr}")]


def paragraph_text(p) -> str:
    return "".join(t.text or "" for t in p.iter(qn("w:t"))).strip()


def set_numpr(p_pr, ilvl: int, num_id: int) -> None:
    num_pr = p_pr.get_or_add_numPr()
    num_pr.get_or_add_ilvl().val = ilvl
    num_pr.get_or_add_numId().val = num_id


def clear_pr_children(p_pr, *tags: str) -> None:
    for tag in tags:
        for el in p_pr.findall(qn(tag)):
            p_pr.remove(el)


# --------------------------------------------------------------------------- styles
def dedupe_styles(doc: Document) -> None:
    """The UIT sample declares Heading 1-4 twice; the second copy points to a missing list (numId 44).

    Word honours the last definition, which silently breaks heading numbering. Keep the first one.
    """
    seen: set[str] = set()
    root = doc.styles.element
    for style in list(root.findall(qn("w:style"))):
        style_id = style.get(qn("w:styleId"))
        if style_id in seen:
            root.remove(style)
        seen.add(style_id)


def configure_styles(doc: Document) -> None:
    dedupe_styles(doc)
    styles = doc.styles

    normal = styles["Normal"]
    normal.font.name = FONT
    normal.font.size = Pt(13)
    set_fonts(normal.element)
    pf = normal.paragraph_format
    pf.line_spacing = 1.5
    pf.space_before = Pt(0)
    pf.space_after = Pt(4)
    pf.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

    title = styles["Title"]
    title.font.name = FONT
    title.font.size = Pt(14)
    title.font.bold = True
    set_fonts(title.element)
    title.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    title.paragraph_format.page_break_before = True
    title.paragraph_format.space_after = Pt(12)

    # Heading 1 = chapter ("Chương 1. TITLE"), bold 14, centered, new page.
    h1 = styles["Heading 1"]
    h1.font.name = FONT
    h1.font.size = Pt(14)
    h1.font.bold = True
    set_fonts(h1.element)
    p_pr = h1.element.get_or_add_pPr()
    clear_pr_children(p_pr, "w:ind", "w:numPr")
    set_numpr(p_pr, 0, HEADING_NUM_ID)
    h1.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    h1.paragraph_format.page_break_before = True
    h1.paragraph_format.keep_with_next = True
    h1.paragraph_format.space_before = Pt(0)
    h1.paragraph_format.space_after = Pt(12)
    h1.paragraph_format.left_indent = Cm(0)
    h1.paragraph_format.first_line_indent = Cm(0)

    for name, (ilvl, left, hanging) in HEADING_INDENT.items():
        style = styles[name]
        style.font.name = FONT
        style.font.size = Pt(13)
        style.font.bold = True
        style.font.italic = name == "Heading 4"
        set_fonts(style.element)
        p_pr = style.element.get_or_add_pPr()
        clear_pr_children(p_pr, "w:ind", "w:numPr")
        set_numpr(p_pr, ilvl, HEADING_NUM_ID)
        style.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
        style.paragraph_format.keep_with_next = True
        style.paragraph_format.keep_together = True
        style.paragraph_format.space_before = Pt(10)
        style.paragraph_format.space_after = Pt(6)
        ind = OxmlElement("w:ind")
        ind.set(qn("w:left"), str(left))
        ind.set(qn("w:hanging"), str(hanging))
        # w:ind must come after w:spacing and before w:jc in pPr
        jc = p_pr.find(qn("w:jc"))
        if jc is not None:
            jc.addprevious(ind)
        else:
            p_pr.append(ind)

    for level, name in enumerate(("Heading 1", "Heading 2", "Heading 3", "Heading 4")):
        p_pr = styles[name].element.get_or_add_pPr()
        for el in p_pr.findall(qn("w:outlineLvl")):
            p_pr.remove(el)
        outline = OxmlElement("w:outlineLvl")
        outline.set(qn("w:val"), str(level))
        p_pr.append(outline)

    caption = styles["Caption"]
    caption.font.name = FONT
    caption.font.size = Pt(12)
    caption.font.italic = True
    caption.font.bold = False
    set_fonts(caption.element)
    caption.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    caption.paragraph_format.line_spacing = 1.0
    caption.paragraph_format.space_before = Pt(3)
    caption.paragraph_format.space_after = Pt(6)

    # Style used for every table cell: 12 pt, single spacing, left aligned.
    if "Table Text" in [s.name for s in styles]:
        table_text = styles["Table Text"]
    else:
        table_text = styles.add_style("Table Text", 1)
    table_text.base_style = normal
    table_text.font.name = FONT
    table_text.font.size = Pt(12)
    set_fonts(table_text.element)
    table_text.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
    table_text.paragraph_format.line_spacing = 1.0
    table_text.paragraph_format.space_before = Pt(1)
    table_text.paragraph_format.space_after = Pt(1)

    # Big tables (many rows or many columns) use 11 pt to stay compact.
    if "Table Text Small" in [x.name for x in styles]:
        small = styles["Table Text Small"]
    else:
        small = styles.add_style("Table Text Small", 1)
    small.base_style = table_text
    small.font.name = FONT
    small.font.size = Pt(11)
    set_fonts(small.element)


def configure_heading_numbering(doc: Document) -> None:
    """Add a proper multilevel list: Chương 1. / 1.1. / 1.1.1. / 1.1.1.1. linked to Heading 1-4.

    The list in the UIT sample file has no <w:multiLevelType>, so Word treats it as unrelated
    single-level lists ("1." everywhere). We therefore define our own complete one.
    """
    numbering = doc.part.numbering_part.element
    texts = ["Chương %1.", "%1.%2.", "%1.%2.%3.", "%1.%2.%3.%4."]
    levels = []
    for ilvl in range(9):
        if ilvl < 4:
            text = texts[ilvl]
            style = f'<w:pStyle w:val="Heading{ilvl + 1}"/>'
            suff = '<w:suff w:val="space"/>' if ilvl == 0 else ""
            if ilvl == 0:
                ind = '<w:ind w:left="0" w:firstLine="0"/>'
            else:
                _, left, hanging = HEADING_INDENT[f"Heading {ilvl + 1}"]
                ind = f'<w:ind w:left="{left}" w:hanging="{hanging}"/>'
            rpr = '<w:rPr><w:b/><w:i w:val="0"/></w:rPr>'
        else:
            text = "".join(f"%{n}." for n in range(1, ilvl + 2))
            style = suff = ""
            ind = f'<w:ind w:left="{720 + 360 * (ilvl - 4)}" w:hanging="360"/>'
            rpr = ""
        levels.append(
            f'<w:lvl w:ilvl="{ilvl}"><w:start w:val="1"/><w:numFmt w:val="decimal"/>{style}{suff}'
            f'<w:lvlText w:val="{text}"/><w:lvlJc w:val="left"/><w:pPr>{ind}</w:pPr>{rpr}</w:lvl>'
        )
    abstract = parse_xml(
        f'<w:abstractNum {nsdecls("w")} w:abstractNumId="{HEADING_NUM_ID}">'
        f'<w:multiLevelType w:val="multilevel"/>{"".join(levels)}</w:abstractNum>'
    )
    num = parse_xml(
        f'<w:num {nsdecls("w")} w:numId="{HEADING_NUM_ID}"><w:abstractNumId w:val="{HEADING_NUM_ID}"/></w:num>'
    )
    # schema order: all <w:abstractNum> first, then all <w:num>
    _add_numbering(numbering, abstract, num)


def allow_hard_line_breaks(doc: Document) -> None:
    """Do not stretch a justified line that ends with a manual line break (Shift+Enter)."""
    compat = doc.settings.element.find(qn("w:compat"))
    if compat is None or compat.find(qn("w:doNotExpandShiftReturn")) is not None:
        return
    flag = OxmlElement("w:doNotExpandShiftReturn")
    first = compat.find(qn("w:compatSetting"))
    if first is not None:
        first.addprevious(flag)
    else:
        compat.append(flag)


# --------------------------------------------------------------------------- headings
def classify_headings(doc: Document) -> None:
    for para in doc.paragraphs:
        if para.style.name != "Heading 1":
            continue
        text = paragraph_text(para._p).upper()
        if text in {t.upper() for t in FRONT_TITLES}:
            para.style = doc.styles["Title"]
        elif text in UNNUMBERED_H1:
            set_numpr(para._p.get_or_add_pPr(), 0, 0)  # numId 0 = no numbering


# --------------------------------------------------------------------------- tables
TEXT_WIDTH_TWIPS = 8780  # 15.5 cm
MAX_WORD_MIN_CM = 3.0  # cap on the width reserved for one long unbreakable token in a body cell


def _cell_text(tc) -> str:
    return "".join(t.text or "" for t in tc.iter(qn("w:t"))).strip()


def text_width_cm(text: str, font_pt: float, bold: bool = False) -> float:
    """Width of a string in Times New Roman, from per-character widths (in em)."""
    em = 0.0
    for ch in text:
        if ch.isupper():
            em += 0.70
        elif ch.isdigit():
            em += 0.50
        elif ch == " ":
            em += 0.25
        elif ch.isalpha():
            em += 0.46
        else:
            em += 0.42
    return em * font_pt * 0.03528 * (1.08 if bold else 1.0)


def column_widths(rows: list[list[str]], font_pt: float) -> list[int]:
    """Column widths (twips) that fit the text: every column at least as wide as its longest word
    (so words are never cut), the remaining width shared by how much text the column holds.
    The first row is the bold header."""
    pad = 0.42  # cell margins left + right, plus a little slack
    ncols = max(len(r) for r in rows)
    mins, prefs = [], []
    for c in range(ncols):
        col = [(r[c], i == 0) for i, r in enumerate(rows) if c < len(r)]
        def longest(rows_):
            return max(
                (text_width_cm(w, font_pt, bold) for t, bold in rows_ for w in re.split(r"[\s​]+", t) if w),
                default=0.5,
            )

        header_word = longest([x for x in col if x[1]])
        body_word = min(longest([x for x in col if not x[1]]), MAX_WORD_MIN_CM)  # a very long token may wrap
        longest_word = max(header_word, body_word)
        widths_ = [text_width_cm(t, font_pt, bold) for t, bold in col]
        avg = sum(widths_) / len(widths_)
        mins.append(longest_word * 1.10 + pad)
        prefs.append(min(0.7 * avg + 0.3 * max(widths_), 22.0) + pad)
    total = TEXT_WIDTH_TWIPS / 567
    if sum(mins) >= total:
        widths = [m * total / sum(mins) for m in mins]
    else:
        extra = total - sum(mins)
        need = [max(p - m, 0.0) for p, m in zip(prefs, mins)]
        if sum(need) <= extra:
            spare = extra - sum(need)
            widths = [m + n + spare * p / sum(prefs) for m, n, p in zip(mins, need, prefs)]
        else:
            widths = [m + extra * n / sum(need) for m, n in zip(mins, need)]
    twips = [int(round(w * 567)) for w in widths]
    twips[-1] += TEXT_WIDTH_TWIPS - sum(twips)
    return twips


def apply_column_widths(table, font_pt: float) -> None:
    tbl = table._tbl
    row_cells = [list(tr.tc_lst) for tr in tbl.tr_lst]
    if not row_cells or any(len(r) != len(row_cells[0]) for r in row_cells):
        return  # merged cells: leave the layout to Word
    widths = column_widths([[_cell_text(tc) for tc in r] for r in row_cells], font_pt)
    grid = tbl.tblGrid
    for col in list(grid):
        grid.remove(col)
    for w in widths:
        col = OxmlElement("w:gridCol")
        col.set(qn("w:w"), str(w))
        grid.append(col)
    for r in row_cells:
        for tc, w in zip(r, widths):
            tc.get_or_add_tcPr().width = Twips(w)


def style_tables(doc: Document) -> None:
    border = '<w:{0} w:val="single" w:sz="4" w:space="0" w:color="000000"/>'
    for table in doc.tables:
        tbl = table._tbl
        small = len(table.rows) > 12 or len(table.columns) >= 5
        cell_style = doc.styles["Table Text Small" if small else "Table Text"]
        tbl_pr = tbl.tblPr
        for child in list(tbl_pr):
            tbl_pr.remove(child)
        for xml in (
            '<w:tblW %s w:w="8780" w:type="dxa"/>',
            '<w:tblBorders %s>'
            + "".join(border.format(side) for side in ("top", "left", "bottom", "right", "insideH", "insideV"))
            + "</w:tblBorders>",
            '<w:tblLayout %s w:type="fixed"/>',
            '<w:tblCellMar %s><w:top w:w="25" w:type="dxa"/><w:left w:w="90" w:type="dxa"/>'
            '<w:bottom w:w="25" w:type="dxa"/><w:right w:w="90" w:type="dxa"/></w:tblCellMar>',
            '<w:tblLook %s w:val="04A0" w:firstRow="1" w:lastRow="0" w:firstColumn="0" w:lastColumn="0" '
            'w:noHBand="0" w:noVBand="1"/>',
        ):
            tbl_pr.append(parse_xml(xml % nsdecls("w")))

        for r_index, row in enumerate(table.rows):
            if r_index == 0:
                tr_pr = row._tr.get_or_add_trPr()
                if tr_pr.find(qn("w:tblHeader")) is None:
                    tr_pr.append(OxmlElement("w:tblHeader"))
            for cell in row.cells:
                if r_index == 0:
                    tc_pr = cell._tc.get_or_add_tcPr()
                    for shd in tc_pr.findall(qn("w:shd")):
                        tc_pr.remove(shd)
                    shd = parse_xml('<w:shd %s w:val="clear" w:color="auto" w:fill="D9D9D9"/>' % nsdecls("w"))
                    later = [qn(t) for t in ("w:noWrap", "w:tcMar", "w:textDirection", "w:tcFitText", "w:vAlign", "w:hideMark")]
                    anchor = next((c for c in tc_pr if c.tag in later), None)
                    if anchor is not None:
                        anchor.addprevious(shd)
                    else:
                        tc_pr.append(shd)
                for para in cell.paragraphs:
                    para.style = cell_style
                    if r_index == 0:
                        para.alignment = WD_ALIGN_PARAGRAPH.CENTER
                        for run in para.runs:
                            run.font.bold = True
        apply_column_widths(table, 11 if small else 12)


def split_flow_cells(doc: Document) -> None:
    """Use-case flows were flattened to '+ step one + step two'; show one numbered step per line."""
    for table in doc.tables:
        for row in table.rows[1:]:
            for cell in row.cells:
                if len(cell.paragraphs) != 1:
                    continue
                para = cell.paragraphs[0]
                text = para.text.strip()
                if not text.startswith("+ "):
                    continue
                steps = [part.strip() for part in re.split(r"(?:^|\s)\+\s", text) if part.strip()]
                if not steps or not para.runs:
                    continue
                for run in para.runs[1:]:
                    run._r.getparent().remove(run._r)
                para.runs[0].text = f"1. {steps[0]}"
                previous = para._p
                for number, step in enumerate(steps[1:], start=2):
                    clone = copy.deepcopy(para._p)
                    previous.addnext(clone)
                    for t_el in clone.iter(qn("w:t")):
                        t_el.text = f"{number}. {step}"
                        break
                    previous = clone


def style_references(doc: Document) -> None:
    """IEEE style: [1] numbering, left aligned. Uses a private list so other numbered lists keep "1."."""
    heading = None
    for para in doc.paragraphs:
        if paragraph_text(para._p).upper() == "TÀI LIỆU THAM KHẢO":
            heading = para
    if heading is None:
        return
    numbering = doc.part.numbering_part.element
    abstract = parse_xml(
        f'<w:abstractNum {nsdecls("w")} w:abstractNumId="{REFERENCE_NUM_ID}"><w:multiLevelType w:val="singleLevel"/>'
        '<w:lvl w:ilvl="0"><w:start w:val="1"/><w:numFmt w:val="decimal"/><w:lvlText w:val="[%1]"/>'
        '<w:lvlJc w:val="left"/><w:pPr><w:ind w:left="567" w:hanging="567"/></w:pPr></w:lvl></w:abstractNum>'
    )
    num = parse_xml(
        f'<w:num {nsdecls("w")} w:numId="{REFERENCE_NUM_ID}"><w:abstractNumId w:val="{REFERENCE_NUM_ID}"/></w:num>'
    )
    node = heading._p.getnext()
    used = False
    while node is not None:
        if node.tag == qn("w:p"):
            p_pr = node.find(qn("w:pPr"))
            num_pr = p_pr.find(qn("w:numPr")) if p_pr is not None else None
            if num_pr is not None and num_pr.find(qn("w:numId")) is not None:
                num_pr.find(qn("w:numId")).set(qn("w:val"), str(REFERENCE_NUM_ID))
                used = True
                jc = p_pr.find(qn("w:jc"))
                if jc is None:
                    jc = OxmlElement("w:jc")
                    p_pr.append(jc)
                jc.set(qn("w:val"), "left")
        node = node.getnext()
    if used:
        _add_numbering(numbering, abstract, num)


def _add_numbering(numbering, abstract, num) -> None:
    """Schema order: every <w:abstractNum> first, then every <w:num>."""
    numbering.findall(qn("w:abstractNum"))[-1].addnext(abstract)
    nums = numbering.findall(qn("w:num"))
    if nums:
        nums[-1].addnext(num)
    else:
        abstract.addnext(num)


def keep_captions_with_content(doc: Document) -> None:
    """Table captions sit above the table; picture paragraphs sit above their caption."""
    body = doc.element.body
    children = list(body)
    for index, el in enumerate(children[:-1]):
        nxt = children[index + 1]
        if el.tag == qn("w:p") and nxt.tag == qn("w:tbl"):
            p_pr = el.find(qn("w:pPr"))
            if p_pr is not None and p_pr.find(qn("w:pStyle")) is not None:
                if p_pr.find(qn("w:pStyle")).get(qn("w:val")) == "Caption":
                    keep = OxmlElement("w:keepNext")
                    p_style = p_pr.find(qn("w:pStyle"))
                    p_style.addnext(keep)


def style_pictures(doc: Document) -> None:
    max_width = Cm(TEXT_WIDTH_CM)
    max_height = Cm(21)
    for shape in doc.inline_shapes:
        if shape.width > max_width or shape.height > max_height:
            ratio = min(max_width / shape.width, max_height / shape.height)
            shape.width = int(shape.width * ratio)
            shape.height = int(shape.height * ratio)
    for para in doc.paragraphs:
        if para._p.findall(".//" + qn("w:drawing")):
            para.alignment = WD_ALIGN_PARAGRAPH.CENTER
            para.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
            para.paragraph_format.keep_with_next = True
            para.paragraph_format.space_before = Pt(3)
            para.paragraph_format.space_after = Pt(2)


# --------------------------------------------------------------------------- cover & sections
def _cover_paragraph(doc, text="", size=13, bold=True, before=0, after=0, align=WD_ALIGN_PARAGRAPH.CENTER):
    para = doc.add_paragraph()
    para.alignment = align
    pf = para.paragraph_format
    pf.line_spacing_rule = WD_LINE_SPACING.SINGLE
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    if text:
        run = para.add_run(text)
        run.font.size = Pt(size)
        run.font.bold = bold
        run.font.name = FONT
    return para


def build_cover(doc: Document, meta: dict, logo: Path | None) -> None:
    body = doc.element.body
    anchor = body[0]
    created: list = []

    def add(para):
        created.append(para._p)
        return para

    add(_cover_paragraph(doc, str(meta.get("university", "")), 14))
    add(_cover_paragraph(doc, str(meta.get("school", "")), 16))
    add(_cover_paragraph(doc, str(meta.get("faculty", "")), 16))

    logo_para = add(_cover_paragraph(doc, before=60, after=0))
    if logo and logo.exists():
        logo_para.add_run().add_picture(str(logo), width=Cm(5))

    add(_cover_paragraph(doc, "ĐỒ ÁN 1", 16, before=48, after=12))
    add(_cover_paragraph(doc, str(meta.get("title", "")).upper(), 16, after=0))
    add(_cover_paragraph(doc, "", before=36))

    students = list(zip(meta.get("authors", []), meta.get("student_ids", [])))
    table = doc.add_table(rows=2, cols=2)
    table.alignment = 1  # center
    table.autofit = False
    widths = (Cm(7.4), Cm(8.0))
    for col, width in zip(table.columns, widths):
        col.width = width
    left_texts = (f"{meta.get('supervisor', 'GIẢNG VIÊN HƯỚNG DẪN')}:", "SINH VIÊN THỰC HIỆN:")
    right_texts = (
        str(meta.get("supervisor-name", "")),
        "\n".join(f"{name} - {sid}" for name, sid in students),
    )
    for r in range(2):
        for c, text in enumerate((left_texts[r], right_texts[r])):
            cell = table.cell(r, c)
            cell.width = widths[c]
            para = cell.paragraphs[0]
            para.alignment = WD_ALIGN_PARAGRAPH.LEFT
            para.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
            para.paragraph_format.space_after = Pt(8)
            lines = text.split("\n")
            for i, line in enumerate(lines):
                run = para.add_run(line)
                run.font.bold = True
                run.font.size = Pt(13)
                run.font.name = FONT
                if i < len(lines) - 1:
                    run.add_break()
    created.append(table._tbl)

    add(_cover_paragraph(doc, str(meta.get("location", "")), 13, before=90))

    for el in created:
        anchor.addprevious(el)


def _sect_pr(top, bottom, left, right, *, border=False, page_start=None) -> str:
    border_xml = ""
    if border:
        sides = "".join(
            f'<w:{side} w:val="single" w:sz="8" w:space="24" w:color="000000"/>'
            for side in ("top", "left", "bottom", "right")
        )
        border_xml = f'<w:pgBorders w:offsetFrom="page">{sides}</w:pgBorders>'
    pg_num = f'<w:pgNumType w:start="{page_start}"/>' if page_start else ""
    return (
        f'<w:sectPr {nsdecls("w")}><w:type w:val="nextPage"/>'
        f'<w:pgSz w:w="11906" w:h="16838"/>'
        f'<w:pgMar w:top="{top}" w:right="{right}" w:bottom="{bottom}" w:left="{left}" '
        f'w:header="709" w:footer="709" w:gutter="0"/>'
        f"{border_xml}{pg_num}<w:cols w:space=\"720\"/></w:sectPr>"
    )


def _section_break_paragraph(sect_pr_xml: str):
    p = OxmlElement("w:p")
    p_pr = OxmlElement("w:pPr")
    p_pr.append(parse_xml('<w:spacing %s w:before="0" w:after="0" w:line="240" w:lineRule="auto"/>' % nsdecls("w")))
    p_pr.append(parse_xml('<w:rPr %s><w:sz w:val="2"/></w:rPr>' % nsdecls("w")))
    p_pr.append(parse_xml(sect_pr_xml))
    p.append(p_pr)
    return p


def build_sections(doc: Document) -> None:
    """Cover | front matter (no page number) | main part (page numbers from 1)."""
    body = doc.element.body
    # drop section breaks that Pandoc/the template may have left in the middle
    for p_pr in list(body.iter(qn("w:pPr"))):
        sect = p_pr.find(qn("w:sectPr"))
        if sect is not None:
            p_pr.remove(sect)

    thanks = summary = None
    for para in doc.paragraphs:
        text = paragraph_text(para._p).upper()
        if text == "LỜI CẢM ƠN" and thanks is None:
            thanks = para._p
        elif text == "TÓM TẮT ĐỀ TÀI" and summary is None:
            summary = para._p
    if thanks is None or summary is None:
        raise RuntimeError("Cannot find 'LỜI CẢM ƠN' / 'TÓM TẮT ĐỀ TÀI' to split sections")

    cm = lambda v: int(round(v * 567))  # noqa: E731  (cm -> twips)
    # cover: 2 cm margins and a page border (like the Typst cover)
    thanks.addprevious(_section_break_paragraph(_sect_pr(cm(2), cm(2), cm(2), cm(2), border=True)))
    # front matter: UIT margins, no footer
    summary.addprevious(_section_break_paragraph(_sect_pr(cm(3), cm(3.5), cm(3.5), cm(2))))

    # main part = last section of the body
    final = doc.sections[-1]
    final.page_width, final.page_height = Cm(21), Cm(29.7)
    final.top_margin, final.bottom_margin = Cm(3), Cm(3.5)
    final.left_margin, final.right_margin = Cm(3.5), Cm(2)
    final.header_distance = final.footer_distance = Cm(1.25)
    sect_pr = final._sectPr
    for el in sect_pr.findall(qn("w:pgNumType")):
        sect_pr.remove(el)
    pg_num = OxmlElement("w:pgNumType")
    pg_num.set(qn("w:start"), "1")
    cols = sect_pr.find(qn("w:cols"))
    if cols is not None:
        cols.addprevious(pg_num)
    else:
        sect_pr.append(pg_num)

    footer = final.footer
    footer.is_linked_to_previous = False
    for para in footer.paragraphs:
        para._p.getparent().remove(para._p)
    para = footer.add_paragraph()
    para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    para.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
    for kind, text in (("begin", None), (None, " PAGE "), ("separate", None), ("t", "1"), ("end", None)):
        run = para.add_run()
        run.font.name = FONT
        run.font.size = Pt(13)
        if kind in ("begin", "separate", "end"):
            fld = OxmlElement("w:fldChar")
            fld.set(qn("w:fldCharType"), kind)
            run._r.append(fld)
        elif kind is None:
            instr = OxmlElement("w:instrText")
            instr.set(qn("xml:space"), "preserve")
            instr.text = text
            run._r.append(instr)
        else:
            run.text = text


# --------------------------------------------------------------------------- entry point
def postprocess(path: Path, meta: dict, logo: Path | None = None, output: Path | None = None) -> Path:
    doc = Document(str(path))
    configure_styles(doc)
    configure_heading_numbering(doc)
    allow_hard_line_breaks(doc)
    classify_headings(doc)
    split_flow_cells(doc)
    style_tables(doc)
    style_references(doc)
    keep_captions_with_content(doc)
    style_pictures(doc)
    build_cover(doc, meta, logo)
    build_sections(doc)

    props = doc.core_properties
    props.title = str(meta.get("title", ""))
    props.author = ", ".join(str(a) for a in meta.get("authors", []))
    props.language = "vi-VN"

    target = output or path
    doc.save(str(target))
    return target
