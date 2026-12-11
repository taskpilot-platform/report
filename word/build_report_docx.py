#!/usr/bin/env python3
"""Build an editable Word document from the Typst report.

The converter is intentionally local and pragmatic. It flattens the current
Typst source, translates the report-shaped subset used in this repository to
Pandoc Markdown, then lets Pandoc write an editable .docx using the UIT sample
Word file as a reference document.
"""

from __future__ import annotations

import argparse
import os
import re
import shutil
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path


WORD = Path(__file__).resolve().parent  # <repo>/word
ROOT = WORD.parent  # repository root: Typst sources are in ROOT/src
SRC = ROOT / "src"
DEFAULT_REFERENCE = WORD / "template" / "uit_phu_luc_2_mau_bao_cao_do_an.docx"
TMP = WORD / "tmp"


@dataclass
class Caption:
    kind: str
    number: str
    text: str


def tool_cmd(prefix: list[str], name: str) -> list[str]:
    """Use the tool on PATH; only when it is missing and mise exists, run it through mise."""
    if shutil.which(name):
        return [name]
    return prefix + [name] if shutil.which("mise") else [name]


def run(cmd: list[str], cwd: Path) -> None:
    print("+", " ".join(str(c) for c in cmd), flush=True)
    try:
        subprocess.run(cmd, cwd=cwd, check=True)
    except FileNotFoundError:
        raise SystemExit(
            f"Cannot run '{cmd[0]}'. Install pandoc and typst (see word/README.md), then open a new terminal."
        ) from None


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def strip_comments(text: str) -> str:
    return "\n".join(line for line in text.splitlines() if not line.strip().startswith("//"))


def parse_metadata() -> dict[str, object]:
    text = read(SRC / "lib" / "metadata.typ")
    data: dict[str, object] = {}
    for key in ["title", "university", "school", "faculty", "supervisor", "supervisor-name", "location"]:
        match = re.search(rf"{re.escape(key)}:\s*\"([^\"]+)\"", text)
        if match:
            data[key] = match.group(1)
    students = re.findall(r'\(\s*id:\s*"([^"]+)",\s*name:\s*"([^"]+)"\s*\)', text)
    data["student_ids"] = [sid for sid, _ in students]
    data["authors"] = [name for _, name in students]
    return data


def find_matching(text: str, start: int, open_char: str = "(", close_char: str = ")") -> int:
    depth = 0
    quote: str | None = None
    i = start
    while i < len(text):
        ch = text[i]
        if quote:
            if ch == quote and text[i - 1] != "\\":
                quote = None
        elif ch == '"':
            quote = ch
        elif ch == open_char:
            depth += 1
        elif ch == close_char:
            depth -= 1
            if depth == 0:
                return i
        i += 1
    raise ValueError(f"unclosed {open_char} at offset {start}")


def split_top_level_args(text: str) -> list[str]:
    args: list[str] = []
    start = 0
    depth_paren = depth_bracket = depth_brace = 0
    quote: str | None = None
    for i, ch in enumerate(text):
        if quote:
            if ch == quote and text[i - 1] != "\\":
                quote = None
            continue
        if ch == '"':
            quote = ch
        elif ch == "(":
            depth_paren += 1
        elif ch == ")":
            depth_paren -= 1
        elif ch == "[":
            depth_bracket += 1
        elif ch == "]":
            depth_bracket -= 1
        elif ch == "{":
            depth_brace += 1
        elif ch == "}":
            depth_brace -= 1
        elif ch == "," and depth_paren == depth_bracket == depth_brace == 0:
            args.append(text[start:i].strip())
            start = i + 1
    tail = text[start:].strip()
    if tail:
        args.append(tail)
    return args


def bracket_text(value: str) -> str:
    value = value.strip()
    if value.startswith("["):
        try:
            end = find_matching(value, 0, "[", "]")
            value = value[1:end]
        except ValueError:
            value = value.strip("[]")
    return clean_inline(value)


def extract_caption(call: str) -> str:
    match = re.search(r"caption\s*:\s*\[", call)
    if not match:
        return ""
    start = call.find("[", match.start())
    end = find_matching(call, start, "[", "]")
    return bracket_text(call[start : end + 1])


def extract_image_path(call: str) -> str | None:
    match = re.search(r'image\s*\(\s*"([^"]+)"', call)
    if match:
        return match.group(1)
    match = re.search(r'#?ui-figure\s*\(\s*"([^"]+)"', call)
    if match:
        return match.group(1)
    strings = re.findall(r'"([^"]+\.(?:png|jpg|jpeg|svg))"', call, re.I)
    return strings[0] if strings else None


def image_attrs(call: str) -> str:
    """Pandoc attribute block with the size given in Typst (width/height); default 90% width."""
    match = re.search(r"image\s*\([^)]*?\b(width|height)\s*:\s*([0-9.]+)\s*(%|cm|mm|pt|em)", call, re.S)
    if not match:
        return "{width=90%}"
    key, value, unit = match.group(1), float(match.group(2)), match.group(3)
    if unit == "pt":
        value, unit = value / 28.35, "cm"
    elif unit == "em":
        value, unit = value * 0.46, "cm"
    return "{%s=%s%s}" % (key, f"{value:.2f}".rstrip("0").rstrip("."), unit)


DIAGRAMS = WORD / "diagrams" / "out"
MERMAID_SCALE = 3  # render.py renders at 3x
CM_PER_PX = 0.0206  # keeps the 17 px diagram font at about 10 pt in Word
TEXT_WIDTH_CM = 15.5
MAX_HEIGHT_CM = 21.0


def png_size(path: Path) -> tuple[int, int]:
    with path.open("rb") as handle:
        header = handle.read(24)
    return int.from_bytes(header[16:20], "big"), int.from_bytes(header[20:24], "big")


def mermaid_attrs(png: Path) -> str:
    """Pandoc width so that small diagrams stay small and big ones shrink to the page."""
    width, height = (v / MERMAID_SCALE for v in png_size(png))
    factor = min(CM_PER_PX, TEXT_WIDTH_CM / width, MAX_HEIGHT_CM / height)
    return "{width=%.2fcm}" % (width * factor)


def figure_markdown(image: str, base: Path, call: str) -> str:
    """Use the Mermaid redraw from word/diagrams/out when there is one, else the original asset."""
    stem = Path(image).stem
    parts = sorted((DIAGRAMS / "parts").glob(f"{stem}__*.png"))
    if not parts and (DIAGRAMS / f"{stem}.png").exists():
        parts = [DIAGRAMS / f"{stem}.png"]
    if parts:
        return "\n\n".join(f"![]({p.relative_to(ROOT).as_posix()}){mermaid_attrs(p)}" for p in parts)
    return f"![]({resolve_asset(image, base)}){image_attrs(call)}"


def resolve_asset(path: str, base: Path) -> str:
    raw = Path(path)
    full = raw if raw.is_absolute() else (base / raw).resolve()
    try:
        return full.relative_to(ROOT).as_posix()
    except ValueError:
        return str(full)


def clean_math(expr: str) -> str:
    expr = expr.strip()
    expr = re.sub(r'"([^"]+)"', r"\\text{\1}", expr)
    expr = expr.replace(" dot ", r" \cdot ")
    expr = expr.replace(" dots ", r" \dots ")
    expr = re.sub(r"_\\text\{([^}]+)\}", r"_{\\text{\1}}", expr)
    return expr


def typst_math_to_tex(expr: str) -> str:
    """Convert a Typst math expression to TeX with pandoc's Typst reader."""
    expr = expr.strip()
    try:
        proc = subprocess.run(
            [*tool_cmd(["mise", "x", "pandoc@3.10", "--"], "pandoc"), "-f", "typst", "-t", "markdown", "--wrap=none"],
            input=f"$ {expr} $\n",
            capture_output=True,
            text=True,
            encoding="utf-8",
            check=True,
        )
        out = proc.stdout.strip()
        if out.startswith("$$") and out.endswith("$$"):
            return out
    except (OSError, subprocess.CalledProcessError):
        pass
    return f"$${clean_math(expr)}$$"


def extract_math(call: str) -> str | None:
    """Return the first display-math block of a #figure(...) call."""
    start = call.find("$")
    if start < 0:
        return None
    end = call.find("$", start + 1)
    if end < 0:
        return None
    return call[start + 1 : end]


def clean_inline(text: str) -> str:
    """Typst inline markup -> Markdown. Text inside `backticks` is never touched."""
    parts = re.split(r"(`[^`\n]*`)", text)
    return "".join(p if i % 2 else _clean_plain(p) for i, p in enumerate(parts)).strip()


def _clean_plain(text: str) -> str:
    text = re.sub(r"(?<![\*\w])\*(?!\s)([^*\n]+?)(?<!\s)\*(?![\*\w])", r"**\1**", text)
    text = re.sub(r"#box\(\s*image\(.*?\)\s*,\s*baseline:\s*[^)]*\)", "", text, flags=re.S)
    text = text.replace("\\\n", " ")
    text = re.sub(r"\s+", " ", text)
    text = re.sub(r"(?<=\s)<[a-z][a-z0-9_:.-]*>(?=\s|$)", "", text)
    text = re.sub(r"#(?:strong|emph)\s*\[([^\]]+)\]", r"**\1**", text)
    text = re.sub(r"#(?:strong|emph)\s*\(([^)]+)\)", r"**\1**", text)
    text = re.sub(r"#(?:text|box|align)\([^)]*\)\[([^\]]*)\]", r"\1", text)
    text = re.sub(r"#(?:link|ref)\([^)]*\)", "", text)
    text = re.sub(r"(?<![\w.])@([A-Za-z0-9_.:-]+)", r"\1", text)
    text = re.sub(r"#image\([^)]*\)", "", text)
    text = re.sub(r"#[A-Za-z0-9_.-]+\([^)]*\)", "", text)
    text = text.replace("[#", "[").replace("#", "")
    text = text.replace("“", '"').replace("”", '"')
    text = re.sub(r"\$([^$\n]+)\$", lambda m: f"${clean_math(m.group(1))}$", text)
    return text


def escape_xml(text: str) -> str:
    return (
        text.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def word_field(instruction: str, placeholder: str) -> str:
    return f"""```{{=openxml}}
<w:p>
  <w:r><w:fldChar w:fldCharType="begin"/></w:r>
  <w:r><w:instrText xml:space="preserve">{escape_xml(instruction)}</w:instrText></w:r>
  <w:r><w:fldChar w:fldCharType="separate"/></w:r>
  <w:r><w:t>{escape_xml(placeholder)}</w:t></w:r>
  <w:r><w:fldChar w:fldCharType="end"/></w:r>
</w:p>
```
"""


def caption_paragraph(label: str, number: str, text: str) -> str:
    entry = f'{label} {number}: {text}'
    tc_instr = f'TC "{entry.replace(chr(34), chr(92) + chr(34))}" \\f "{label}"'
    return f"""```{{=openxml}}
<w:p>
  <w:pPr><w:pStyle w:val="Caption"/></w:pPr>
  <w:r><w:t>{escape_xml(entry)}</w:t></w:r>
  <w:r>
    <w:fldChar w:fldCharType="begin"/>
  </w:r>
  <w:r>
    <w:instrText xml:space="preserve">{escape_xml(tc_instr)}</w:instrText>
  </w:r>
  <w:r>
    <w:fldChar w:fldCharType="end"/>
  </w:r>
</w:p>
```
"""


def markdown_table(rows: list[list[str]]) -> str:
    rows = [[clean_inline(cell).replace("|", "\\|") for cell in row] for row in rows if any(cell.strip() for cell in row)]
    if not rows:
        return ""
    width = max(len(row) for row in rows)
    rows = [row + [""] * (width - len(row)) for row in rows]
    header, body = rows[0], rows[1:]
    weights = []
    for col in range(width):
        lengths = [len(row[col]) for row in rows]
        weight = 0.5 * (sum(lengths) / len(lengths)) + 0.5 * max(lengths)
        weights.append(max(6, len(header[col]) + 4, min(int(round(weight)), 60)))
    lines = [
        "| " + " | ".join(header) + " |",
        "| " + " | ".join("-" * w for w in weights) + " |",
    ]
    lines.extend("| " + " | ".join(row) + " |" for row in body)
    return "\n".join(lines)


def bracket_cells(text: str) -> list[str]:
    cells: list[str] = []
    i = 0
    while i < len(text):
        if text[i] == "[":
            try:
                end = find_matching(text, i, "[", "]")
            except ValueError:
                break
            cells.append(bracket_text(text[i : end + 1]))
            i = end + 1
        else:
            i += 1
    return cells


def columns_count(table_call: str, cells: list[str]) -> int:
    header = re.search(r"table\.header\s*\(", table_call)
    if header:
        start = table_call.find("(", header.start())
        end = find_matching(table_call, start)
        header_cells = bracket_cells(table_call[start + 1 : end])
        if header_cells:
            return len(header_cells)
    match = re.search(r"columns\s*:\s*\((.*?)\)", table_call, re.S)
    if match:
        return max(1, len(split_top_level_args(match.group(1))))
    match = re.search(r"columns\s*:\s*(\d+)", table_call)
    if match:
        return int(match.group(1))
    if len(cells) % 5 == 0:
        return 5
    if len(cells) % 4 == 0:
        return 4
    return 2


def table_from_call(call: str) -> str:
    table_match = re.search(r"table\s*\(", call)
    if not table_match:
        return ""
    start = call.find("(", table_match.start())
    end = find_matching(call, start)
    table_call = call[start + 1 : end]
    cells = bracket_cells(table_call)
    if not cells:
        return ""
    cols = columns_count(table_call, cells)
    rows = [cells[i : i + cols] for i in range(0, len(cells), cols)]
    return markdown_table(rows)


def db_table_from_call(call: str) -> str:
    rows = [["STT", "Thuộc tính", "Kiểu dữ liệu", "Ràng buộc", "Diễn giải"]]
    index = 1
    pos = 0
    while True:
        match = re.search(r"\bcolumn\s*\(", call[pos:])
        if not match:
            break
        start = pos + match.end() - 1
        end = find_matching(call, start)
        args = split_top_level_args(call[start + 1 : end])
        if len(args) >= 4:
            name = args[0].strip().strip('"')
            typ = args[1].strip().strip('"')
            rows.append([str(index), name, typ, bracket_text(args[2]), bracket_text(args[3])])
            index += 1
        pos = end + 1
    return markdown_table(rows) if len(rows) > 1 else ""


def usecase_from_call(call: str) -> str:
    match = re.search(r"usecase\s*\(", call)
    if not match:
        return ""
    start = call.find("(", match.start())
    end = find_matching(call, start)
    args = split_top_level_args(call[start + 1 : end])
    labels = {
        "id": "ID",
        "name": "Name",
        "description": "Description",
        "actors": "Actor(s)",
        "priority": "Priority",
        "trigger": "Trigger",
        "pre-conditions": "Pre-condition(s)",
        "post-conditions": "Post-condition(s)",
        "basic-flow": "Basic Flow",
        "alternate-flow": "Alternate Flow",
        "exception-flow": "Exception Flow",
    }
    rows = [["Trường", "Nội dung"]]
    for arg in args:
        if ":" not in arg:
            continue
        key, value = arg.split(":", 1)
        key = key.strip()
        if key in labels:
            rows.append([labels[key], bracket_text(value)])
    return markdown_table(rows)


def extract_balanced_call(text: str, pos: int) -> tuple[str, int]:
    start = text.find("(", pos)
    if start < 0:
        return "", pos + 1
    end = find_matching(text, start)
    return text[pos : end + 1], end + 1


def skip_definition(text: str, pos: int) -> int:
    """Return the index just after a '#let ...' definition that starts at pos (balanced (), [], {})."""
    depth = 0
    quote = False
    i = pos
    while i < len(text):
        ch = text[i]
        if quote:
            if ch == '"' and text[i - 1] != "\\":
                quote = False
        elif ch == '"':
            quote = True
        elif ch in "([{":
            depth += 1
        elif ch in ")]}":
            depth -= 1
        elif ch == "\n" and depth <= 0:
            return i + 1
        i += 1
    return len(text)


def collect_files() -> list[Path]:
    files: list[Path] = [
        SRC / "thanks.typ",
        SRC / "summary.typ",
        SRC / "chapter1" / "index.typ",
        SRC / "chapter2" / "index.typ",
        SRC / "chapter3" / "index.typ",
        SRC / "chapter4" / "index.typ",
        SRC / "chapter5" / "index.typ",
        SRC / "references.typ",
    ]
    out: list[Path] = []

    def add(path: Path) -> None:
        path = path.resolve()
        if path in out:
            return
        text = strip_comments(read(path))
        out.append(path)
        for line in text.splitlines():
            match = re.match(r'\s*#?include\s+"([^"]+)"', line)
            if match:
                add((path.parent / match.group(1)).resolve())

    for file in files:
        add(file)
    return out


def chapter_names() -> dict[str, str]:
    """Map chapter labels (<introduction>) to 'Chương N. TITLE'."""
    names: dict[str, str] = {}
    for number in range(1, 10):
        index = SRC / f"chapter{number}" / "index.typ"
        if not index.exists():
            break
        match = re.search(r"^=\s+(.+?)\s+<([A-Za-z0-9_-]+)>\s*$", read(index), re.M)
        if match:
            names[match.group(2)] = f"Chương {number}. {match.group(1).strip()}"
    return names


def glossary_markdown() -> str:
    text = strip_comments(read(SRC / "glossaries.typ"))
    pairs = re.findall(r'\(\s*"([^"]+)"\s*,\s*"([^"]+)"\s*\)', text)
    rows = [["STT", "Ký hiệu", "Ý nghĩa"]]
    rows += [[str(i), abbr, meaning] for i, (abbr, meaning) in enumerate(pairs, start=1)]
    return "# DANH MỤC TỪ VIẾT TẮT\n\n" + markdown_table(rows) + "\n"


def thanks_date(text: str) -> str:
    match = re.search(r"TP\. Hồ Chí Minh, ngày[^\n\\]*", text)
    return match.group(0).strip() if match else "TP. Hồ Chí Minh"


def caption_number(kind: str, chapter: int, counters: dict[tuple[int, str], int]) -> str:
    key = (chapter, kind)
    counters[key] = counters.get(key, 0) + 1
    return f"{chapter}.{counters[key]}"


def _last_line(out: list[str]) -> str | None:
    lines = "".join(out[-6:]).split("\n")
    if lines and lines[-1] == "":
        lines = lines[:-1]
    return lines[-1] if lines else None


LIST_ITEM = re.compile(r"\s*(- |\d+\. )")


def previous_is_list(out: list[str]) -> bool:
    """True when the last emitted line is a list item (or a wrapped line of one)."""
    last = _last_line(out)
    if not last or not last.strip():
        return False
    if LIST_ITEM.match(last):
        return True
    # a wrapped continuation line belongs to the list when a list item comes right before it
    lines = [l for l in "".join(out[-8:]).split("\n")]
    while lines and lines[-1] == "":
        lines.pop()
    for line in reversed(lines):
        if not line.strip():
            return False
        if LIST_ITEM.match(line):
            return True
        if line.startswith("#") or line.startswith("```"):
            return False
    return False


def previous_is_text(out: list[str]) -> bool:
    """True when a list item would be glued to the paragraph above it (Pandoc needs a blank line)."""
    last = _last_line(out)
    return bool(last and last.strip() and not previous_is_list(out))


def convert_file(path: Path, chapter: int, counters: dict[tuple[int, str], int], caps: list[Caption]) -> tuple[str, int]:
    text = strip_comments(read(path))
    meta = parse_metadata()
    if path.name == "thanks.typ":
        students = "\n".join(
            f"- {name} - {sid}"
            for name, sid in zip(meta.get("authors", []), meta.get("student_ids", []))
        )
        text = re.sub(
            r"#v\(1em\)[\s\S]*$",
            f"\n\n{thanks_date(text)}\n\n"
            "*Nhóm sinh viên thực hiện*\n\n"
            f"{students}\n",
            text,
        )
    elif path.name == "summary.typ":
        heading_pos = text.find("#heading")
        if heading_pos >= 0:
            text = text[heading_pos:]
        text = re.sub(
            r"#heading\([^)]*\)\[\s*TÓM TẮT ĐỀ TÀI\s*\]",
            "= TÓM TẮT ĐỀ TÀI",
            text,
            count=1,
        )
        text = text.replace("#theory_reference[", "")
        names = chapter_names()
        text = re.sub(r"@([A-Za-z0-9_-]+)", lambda m: names.get(m.group(1), m.group(0)), text)
    base = path.parent
    out: list[str] = []
    i = 0
    skip_wrapper_depth = 0
    list_base = 0

    while i < len(text):
        if text.startswith("#let ", i):  # helper definitions: skip the whole (multi-line) block
            i = skip_definition(text, i)
            continue
        if text.startswith("#figure", i) or text.startswith("#ui-table-figure", i) or text.startswith("#db-table-figure", i) or text.startswith("#usecase-figure", i):
            call, i = extract_balanced_call(text, i)
            caption = extract_caption(call)
            if "usecase(" in call:
                table = usecase_from_call(call)
                if caption and table:
                    num = caption_number("Bảng", chapter, counters)
                    caps.append(Caption("table", num, caption))
                    out.append(f"\n\n{caption_paragraph('Bảng', num, caption)}\n{table}\n")
            elif "db-table-figure" in call:
                table = db_table_from_call(call)
                if caption and table:
                    num = caption_number("Bảng", chapter, counters)
                    caps.append(Caption("table", num, caption))
                    out.append(f"\n\n{caption_paragraph('Bảng', num, caption)}\n{table}\n")
            elif "table(" in call:
                table = table_from_call(call)
                if caption and table:
                    num = caption_number("Bảng", chapter, counters)
                    caps.append(Caption("table", num, caption))
                    out.append(f"\n\n{caption_paragraph('Bảng', num, caption)}\n{table}\n")
            elif 'kind: "equation"' in call and extract_math(call):
                tex = typst_math_to_tex(extract_math(call))
                num = caption_number("Công thức", chapter, counters)
                caps.append(Caption("equation", num, caption))
                out.append(f"\n\n{tex}\n\n{caption_paragraph('Công thức', num, caption)}\n")
            else:
                image = extract_image_path(call)
                if image and caption:
                    num = caption_number("Hình", chapter, counters)
                    caps.append(Caption("figure", num, caption))
                    out.append(f"\n\n{figure_markdown(image, base, call)}\n\n{caption_paragraph('Hình', num, caption)}\n")
            continue

        if text.startswith("#component-table-figure", i):
            call, i = extract_balanced_call(text, i)
            args = split_top_level_args(call[call.find("(") + 1 : -1])
            caption = bracket_text(args[0]) if args else ""
            rows_src = args[1].strip() if len(args) > 1 else ""
            if rows_src.startswith("(") and rows_src.endswith(")"):
                rows_src = rows_src[1:-1]
            rows = [["STT", "Tên", "Loại", "Mô tả"]]
            for row_src in split_top_level_args(rows_src):
                row_src = row_src.strip()
                if not row_src:
                    continue
                if row_src.startswith("(") and row_src.endswith(")"):
                    row_src = row_src[1:-1]
                cells = bracket_cells(row_src)
                if cells:
                    rows.append([str(len(rows))] + (cells + ["", "", ""])[:3])
            if caption and len(rows) > 1:
                num = caption_number("Bảng", chapter, counters)
                caps.append(Caption("table", num, caption))
                out.append(f"\n\n{caption_paragraph('Bảng', num, caption)}\n{markdown_table(rows)}\n")
            continue

        if text.startswith("#ui-figure", i) or text.startswith("#compact-sequence", i):
            call, i = extract_balanced_call(text, i)
            caption = extract_caption(call)
            if not caption:
                matches = re.findall(r"\[([^\]]+)\]", call, re.S)
                caption = clean_inline(matches[-1]) if matches else ""
            image = extract_image_path(call)
            if image and caption:
                num = caption_number("Hình", chapter, counters)
                caps.append(Caption("figure", num, caption))
                out.append(f"\n\n{figure_markdown(image, base, call)}\n\n{caption_paragraph('Hình', num, caption)}\n")
            continue

        line_end = text.find("\n", i)
        if line_end < 0:
            line_end = len(text)
        raw = text[i:line_end]
        i = line_end + 1
        line = raw.strip()

        if not line:
            out.append("\n")
            continue
        if line.startswith("#import") or line.startswith("#include") or re.match(r"include\s+\"", line) or line.startswith("#let ") or line.startswith("#set ") or line.startswith("#show") or line.startswith("#pagebreak") or line.startswith("#v(") or line in {"]", "}", "#}"}:
            continue
        if line.startswith("#{") or line.endswith(")[") or line.endswith("["):
            skip_wrapper_depth += line.count("[") - line.count("]")
            continue
        if skip_wrapper_depth and line == "]":
            skip_wrapper_depth = max(0, skip_wrapper_depth - 1)
            continue

        heading = re.match(r"^(=+)\s+(.+)$", line)
        if heading:
            level = len(heading.group(1))
            title = clean_inline(heading.group(2))
            if level == 1 and path.name != "summary.typ":  # the summary is not a numbered chapter
                chapter += 1
            out.append(f"\n{'#' * level} {title}\n")
            continue

        heading_func = re.match(r"#heading\([^)]*\)\[(.*)\]", line)
        if heading_func:
            out.append(f"\n# {clean_inline(heading_func.group(1))}\n")
            continue

        if line.startswith("$"):
            expr = line.strip("$ ")
            out.append(f"\n$${clean_math(expr)}$$\n")
            continue

        if line.startswith("+ ") or line.startswith("- "):
            indent = len(raw) - len(raw.lstrip())
            if previous_is_list(out):
                level = max(0, (indent - list_base) // 2)
            else:
                list_base, level = indent, 0
            marker = "1. " if line.startswith("+ ") else "- "
            lead = "\n" if previous_is_text(out) else ""
            out.append(f"{lead}{'    ' * level}{marker}{clean_inline(line[2:])}\n")
        else:
            out.append(clean_inline(line) + "\n")

    return "".join(out), chapter


def cover_markdown(meta: dict[str, object]) -> str:
    """Pandoc header only; the cover page itself is built by report_docx_postprocess."""
    return "---\nlang: vi-VN\n---\n\n"


def toc_field() -> str:
    return word_field(
        'TOC \\o "1-3" \\h \\z \\u',
        "Nhấn chuột phải và chọn Update Field để cập nhật mục lục.",
    )


def table_of_figures_field(label: str) -> str:
    return word_field(
        f'TOC \\h \\z \\f "{label}"',
        f"Nhấn chuột phải và chọn Update Field để cập nhật danh mục {label.lower()}.",
    )


def lists_markdown(caps: list[Caption]) -> str:
    parts = ["# MỤC LỤC\n\n", toc_field(), "\n\\newpage\n"]
    parts.append("# DANH MỤC HÌNH ẢNH\n\n")
    parts.append(table_of_figures_field("Hình"))
    parts.append("\n\\newpage\n# DANH MỤC BẢNG BIỂU\n\n")
    parts.append(table_of_figures_field("Bảng"))
    if any(c.kind == "equation" for c in caps):
        parts.append("\n\\newpage\n# DANH MỤC CÔNG THỨC\n\n")
        parts.append(table_of_figures_field("Công thức"))
    parts.append("\n\\newpage\n")
    return "".join(parts)


def build_markdown(output_md: Path) -> None:
    meta = parse_metadata()
    counters: dict[tuple[int, str], int] = {}
    caps: list[Caption] = []
    chapter = 0
    body_parts: list[str] = []

    for path in collect_files():
        converted, chapter = convert_file(path, chapter, counters, caps)
        body_parts.append(converted)

    # Order: lời cảm ơn, mục lục + các danh mục, từ viết tắt, tóm tắt, các chương, tài liệu tham khảo.
    thanks, rest = body_parts[0], body_parts[1:]
    content = (
        cover_markdown(meta)
        + thanks
        + "\n"
        + lists_markdown(caps)
        + glossary_markdown()
        + "\n".join(rest)
    )
    output_md.parent.mkdir(parents=True, exist_ok=True)
    output_md.write_text(content, encoding="utf-8")


def rasterize_svg_images(markdown_path: Path) -> None:
    """Replace SVG image references with PNG files generated by Typst.

    Pandoc's DOCX writer needs rsvg-convert for SVG input. The local machine
    may not have it, but Typst can render SVG reliably, so we create local PNG
    copies under word/tmp/svg-png.
    """

    text = markdown_path.read_text(encoding="utf-8")
    svgs = sorted(set(re.findall(r"\]\(([^)]+\.svg)\)", text)))
    if not svgs:
        return

    out_dir = TMP / "svg-png"
    out_dir.mkdir(parents=True, exist_ok=True)

    for index, svg in enumerate(svgs, start=1):
        source = (ROOT / svg).resolve()
        if not source.exists() or ROOT not in source.parents:
            print(f"Warning: SVG not found inside the repository, skipped: {svg}", file=sys.stderr)
            continue
        target = out_dir / f"{index:03d}-{source.stem}.png"
        typ = out_dir / f"{index:03d}-{source.stem}.typ"
        rel_target = target.relative_to(ROOT).as_posix()
        typ.write_text(
            "\n".join(
                [
                    "#set page(width: auto, height: auto, margin: 0pt)",
                    f'#image("/{source.relative_to(ROOT).as_posix()}", width: 1200pt)',
                    "",
                ]
            ),
            encoding="utf-8",
        )
        run(
            [
                *tool_cmd(["mise", "exec", "--"], "typst"),
                "compile",
                "--root",
                str(ROOT),
                "--font-path",
                str(SRC / "assets" / "fonts"),
                str(typ),
                str(target),
                "--format",
                "png",
                "--ppi",
                "144",
            ],
            cwd=ROOT,
        )
        text = text.replace(f"]({svg})", f"]({rel_target})")

    markdown_path.write_text(text, encoding="utf-8")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Generate an editable MS Word .docx from the Typst report.")
    parser.add_argument("-o", "--output", type=Path, default=ROOT / "build" / "report.docx")
    parser.add_argument("--markdown", type=Path, default=TMP / "report_editable.md")
    parser.add_argument(
        "--reference-doc",
        type=Path,
        default=DEFAULT_REFERENCE,
    )
    parser.add_argument("--keep-markdown", action="store_true")
    parser.add_argument("--no-postprocess", action="store_true", help="skip the UIT layout pass")
    parser.add_argument(
        "--no-update-fields",
        action="store_true",
        help="do not open Word to fill in the table of contents / lists of figures and tables",
    )
    parser.add_argument("--pdf", type=Path, help="also export a PDF preview through Word (needs Word, i.e. not with --no-update-fields)")
    args = parser.parse_args()
    for name in ("output", "markdown", "reference_doc", "pdf"):
        value = getattr(args, name)
        if value is not None:
            setattr(args, name, value.resolve())
    return args


def update_word_fields(docx_path: Path, pdf_path: Path | None) -> None:
    """Open the file in Word (Windows only) so the TOC and the lists of figures/tables are filled in."""
    if sys.platform != "win32":
        print("Skip field update: Word automation is only available on Windows.")
        return
    env = {**os.environ, "DOCX_PATH": str(docx_path.resolve()), "PDF_PATH": str(pdf_path.resolve()) if pdf_path else ""}
    script = """
$ErrorActionPreference = 'Stop'
$w = New-Object -ComObject Word.Application
$w.Visible = $false
$w.DisplayAlerts = 0
try {
  $d = $w.Documents.Open($env:DOCX_PATH, $false, $false)
  $d.Fields.Update() | Out-Null
  foreach ($t in $d.TablesOfContents) { $t.Update() }
  foreach ($t in $d.TablesOfFigures) { $t.Update() }
  $d.Repaginate()
  if ($env:PDF_PATH) { $d.ExportAsFixedFormat($env:PDF_PATH, 17) }
  $d.Save()
  Write-Host ('Word pages: ' + $d.ComputeStatistics(2))
  $d.Close($false)
} finally { $w.Quit() }
"""
    try:
        subprocess.run(["powershell", "-NoProfile", "-Command", script], check=True, env=env, timeout=900)
    except (OSError, subprocess.CalledProcessError, subprocess.TimeoutExpired) as exc:
        print(f"Warning: could not update fields through Word ({exc}). Press Ctrl+A, F9 in Word instead.")


def main() -> int:
    args = parse_args()
    if not args.reference_doc.exists():
        print(f"Missing reference docx: {args.reference_doc}", file=sys.stderr)
        return 1

    build_markdown(args.markdown)
    rasterize_svg_images(args.markdown)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    run(
        [
            *tool_cmd(["mise", "x", "pandoc@3.10", "--"], "pandoc"),
            str(args.markdown),
            "--from",
            "markdown+raw_tex+tex_math_dollars+pipe_tables+link_attributes",
            "--to",
            "docx",
            "--output",
            str(args.output),
            "--reference-doc",
            str(args.reference_doc),
            "--resource-path",
            str(ROOT),
            "--top-level-division=chapter",
        ],
        cwd=ROOT,
    )
    if args.pdf and (args.no_update_fields or sys.platform != "win32"):
        print("Warning: --pdf needs Word (Windows) and is ignored with --no-update-fields.", file=sys.stderr)
    if not args.no_postprocess:
        try:
            import docx  # noqa: F401
        except ImportError:
            raise SystemExit("python-docx is missing: pip install python-docx") from None
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        from report_docx_postprocess import postprocess

        postprocess(args.output, parse_metadata(), SRC / "assets" / "images" / "uit-logo.jpg")
    if not args.no_update_fields:
        update_word_fields(args.output, args.pdf)
    if not args.keep_markdown:
        try:
            args.markdown.unlink()
        except FileNotFoundError:
            pass
    print(f"Generated editable Word document: {args.output.resolve()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
