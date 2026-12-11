#!/usr/bin/env python3
"""Render every word/diagrams/src/*.mmd to a high-resolution PNG in word/diagrams/out.

One shared theme (config.json) is applied to all diagrams, so the per-file
"---config---" frontmatter and %%{init}%% lines are stripped before rendering
(only `title:` and `layout: elk` survive). Flowcharts also get the shared colour classes.

Files named  <name>__1.mmd, <name>__2.mmd ...  are rendered separately and stacked
into one picture  out/<name>.png  (used for the ERD, which is too wide for one page).

Requirements: Node.js + @mermaid-js/mermaid-cli (npm i -g @mermaid-js/mermaid-cli),
Microsoft Edge or Chrome, and Pillow (pip install pillow) for stacking parts.
Set MMDC to the mmdc executable if it is not on PATH.

    python render.py                 # render everything that changed
    python render.py --force         # re-render everything
    python render.py ch3_03_system_context sequence-auth-login   # only these
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE / "src"
OUT = HERE / "out"
PARTS = OUT / "parts"
CONFIG = HERE / "config.json"
BROWSERS = [
    os.environ.get("PUPPETEER_EXECUTABLE_PATH", ""),
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    os.path.expandvars(r"%LOCALAPPDATA%\Google\Chrome\Application\chrome.exe"),
    "/usr/bin/google-chrome",
    "/usr/bin/chromium",
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
]

CLASSDEFS = """
classDef person fill:#fff7ed,stroke:#f97316,color:#7c2d12,stroke-width:1.5px;
classDef app fill:#eef6ff,stroke:#2563eb,color:#172554,stroke-width:1.5px;
classDef backend fill:#eef2ff,stroke:#4f46e5,color:#1e1b4b,stroke-width:1.5px;
classDef data fill:#ecfdf5,stroke:#059669,color:#064e3b,stroke-width:1.5px;
classDef external fill:#fdf2f8,stroke:#db2777,color:#831843,stroke-width:1.5px;
classDef process fill:#f8fafc,stroke:#64748b,color:#0f172a,stroke-width:1.5px;
classDef warn fill:#fffbeb,stroke:#d97706,color:#78350f,stroke-width:1.5px;
classDef ok fill:#f0fdf4,stroke:#16a34a,color:#14532d,stroke-width:1.5px;
classDef bad fill:#fef2f2,stroke:#dc2626,color:#7f1d1d,stroke-width:1.5px;
"""


def find_mmdc() -> list[str]:
    env = os.environ.get("MMDC")
    if env:
        return [env]
    found = shutil.which("mmdc")
    if found:
        return [found]
    if shutil.which("mise"):
        return ["mise", "exec", "--", "mmdc"]
    raise SystemExit("mmdc not found. Install: npm i -g @mermaid-js/mermaid-cli, or set MMDC=<path>")


def strip_theme(text: str) -> str:
    """Drop per-file themes; keep only a title and the layout engine from the frontmatter."""
    front = re.match(r"\A---\n(.*?)\n---\n", text, flags=re.S)
    if front:
        body = front.group(1)
        text = text[front.end():]
        keep = []
        title = re.search(r"^title:.*$", body, flags=re.M)
        if title:
            keep.append(title.group(0))
        if re.search(r"^\s*layout:\s*elk", body, flags=re.M):
            keep.append("config:\n  layout: elk")
        if keep:
            text = "---\n" + "\n".join(keep) + "\n---\n" + text
    text = re.sub(r"^%%\{init:.*?\}%%\s*\n", "", text, flags=re.M)
    body = re.sub(r"\A---\n.*?\n---\n", "", text, flags=re.S)
    if re.match(r"\s*(flowchart|graph)\b", body) and "classDef app" not in text:
        text = text.rstrip() + "\n" + CLASSDEFS
    return text


def part_key(path: Path) -> int:
    return int(path.stem.rsplit("__", 1)[1]) if path.stem.rsplit("__", 1)[-1].isdigit() else 0


def stitch(stem: str, parts: list[Path]) -> None:
    """Stack several rendered parts into one picture, centered, with a gap between them."""
    from PIL import Image

    images = [Image.open(p).convert("RGB") for p in parts]
    width = max(i.width for i in images)
    gap = 90
    canvas = Image.new("RGB", (width, sum(i.height for i in images) + gap * (len(images) - 1)), "white")
    y = 0
    for image in images:
        canvas.paste(image, ((width - image.width) // 2, y))
        y += image.height + gap
    canvas.save(OUT / f"{stem}.png")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("names", nargs="*")
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args()
    args.scale = 3.0  # build_report_docx.py assumes 3x when it sizes the pictures

    mmdc = find_mmdc()
    browser = next((b for b in BROWSERS if b and Path(b).exists()), None)
    if not browser:
        raise SystemExit("Edge/Chrome not found")
    OUT.mkdir(exist_ok=True)
    PARTS.mkdir(exist_ok=True)

    if args.names:
        sources = []
        for n in args.names:  # "name" also selects the parts name__1.mmd, name__2.mmd ...
            single = SRC / f"{n}.mmd"
            sources += [single] if single.exists() else sorted(SRC.glob(f"{n}__*.mmd"), key=part_key)
        if not sources:
            raise SystemExit(f"No diagram source matches: {' '.join(args.names)}")
    else:
        sources = sorted(SRC.glob("*.mmd"))
    config_hash = hashlib.sha256(CONFIG.read_bytes()).hexdigest()[:8]
    failed = []
    with tempfile.TemporaryDirectory() as tmp:
        puppeteer = Path(tmp) / "puppeteer.json"
        puppeteer.write_text(
            json.dumps({"executablePath": browser.replace("\\", "/"), "args": ["--no-sandbox", "--disable-gpu"]}),
            encoding="utf-8",
        )
        for source in sources:
            folder = PARTS if "__" in source.stem else OUT
            target = folder / f"{source.stem}.png"
            stamp = folder / f"{source.stem}.hash"
            clean_text = strip_theme(source.read_text(encoding="utf-8"))
            digest = hashlib.sha256(clean_text.encode("utf-8")).hexdigest()[:16] + config_hash + str(args.scale)
            if not args.force and target.exists() and stamp.exists() and stamp.read_text() == digest:
                print(f"skip   {source.stem}")
                continue
            clean = Path(tmp) / source.name
            clean.write_text(clean_text, encoding="utf-8")
            cmd = [
                *mmdc, "-p", str(puppeteer), "-c", str(CONFIG), "-i", str(clean), "-o", str(target),
                "-s", str(args.scale), "-b", "white",
            ]
            result = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", shell=False)
            if result.returncode != 0 or not target.exists():
                print(f"FAILED {source.stem}\n{result.stderr[-600:]}")
                failed.append(source.stem)
            else:
                stamp.write_text(digest)
                print(f"ok     {source.stem}")

    for stem in sorted({p.stem.split("__")[0] for p in SRC.glob("*__*.mmd")}):
        parts = [PARTS / f"{p.stem}.png" for p in sorted(SRC.glob(f"{stem}__*.mmd"), key=part_key)]
        parts = [p for p in parts if p.exists()]
        if parts:
            stitch(stem, parts)
            print(f"stitch {stem} ({len(parts)} parts)")
    if failed:
        print("failed:", ", ".join(failed))
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
