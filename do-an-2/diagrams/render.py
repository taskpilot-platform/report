#!/usr/bin/env python3
"""Dựng diagrams/src/*.mmd thành diagrams/out/*.png, mỗi lần một sơ đồ.

    python render.py             # chỉ dựng sơ đồ đã thay đổi
    python render.py ch3_deploy  # dựng một sơ đồ

Cần Node.js, @mermaid-js/mermaid-cli (mmdc) và Microsoft Edge.
"""
import ctypes
import hashlib
import json
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC, OUT, CONFIG = HERE / "src", HERE / "out", HERE / "config.json"
BROWSERS = [
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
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


# Nhãn quan hệ của sơ đồ ERD mặc định rất nhỏ và nền trong suốt nên bị đường kẻ đè lên.
ER_INIT = """%%{init: {"themeCSS": ".labelBkg{background-color:#ffffff !important;} .edgeLabel .label{font-size:17px !important;}"}}%%
"""


def free_commit_gb() -> float:
    class Status(ctypes.Structure):
        _fields_ = [("length", ctypes.c_ulong), ("load", ctypes.c_ulong)] + [
            (n, ctypes.c_ulonglong) for n in ("total", "avail", "total_page", "avail_page", "tv", "av", "ext")]
    status = Status()
    status.length = ctypes.sizeof(Status)
    ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(status))
    return status.avail_page / 2**30


def main() -> int:
    names = sys.argv[1:]
    mmdc = shutil.which("mmdc")
    browser = next(b for b in BROWSERS if Path(b).exists())
    sources = [SRC / f"{n}.mmd" for n in names] or sorted(SRC.glob("*.mmd"))
    OUT.mkdir(exist_ok=True)
    failed = []
    with tempfile.TemporaryDirectory() as tmp:
        puppeteer = Path(tmp) / "p.json"
        puppeteer.write_text(json.dumps({
            "executablePath": browser.replace("\\", "/"),
            "args": ["--no-sandbox", "--disable-gpu", "--disable-extensions", "--renderer-process-limit=1"]}))
        for source in sources:
            target, stamp = OUT / f"{source.stem}.png", OUT / f"{source.stem}.hash"
            digest = hashlib.sha256(source.read_bytes() + CONFIG.read_bytes()).hexdigest()[:20]
            if not names and target.exists() and stamp.exists() and stamp.read_text() == digest:
                continue
            free = free_commit_gb()
            if free < 1.2:
                print(f"DỪNG: chỉ còn {free:.1f} GB bộ nhớ cấp phát, chưa dựng {source.stem}")
                return 2
            text = source.read_text(encoding="utf-8")
            if re.search(r"^\s*flowchart\b", text, re.M):
                text = text.rstrip() + "\n" + CLASSDEFS
            if re.search(r"^\s*erDiagram\b", text, re.M):
                text = ER_INIT + text
            clean = Path(tmp) / source.name
            clean.write_text(text, encoding="utf-8")
            began = time.time()
            result = subprocess.run(
                [mmdc, "-p", str(puppeteer), "-c", str(CONFIG), "-i", str(clean), "-o", str(target), "-s", "2.5", "-b", "white"],
                capture_output=True, text=True, encoding="utf-8", shell=True)
            if result.returncode or not target.exists():
                failed.append(source.stem)
                print("LỖI", source.stem, (result.stderr or result.stdout)[-600:])
                continue
            stamp.write_text(digest)
            from PIL import Image
            with Image.open(target) as image:
                w, h = image.size
            points = 17 * 2.5 * (15.5 / 2.54 * 72) / max(w, 1)
            print(f"{source.stem:24s} {w/2.5:5.0f} x {h/2.5:5.0f} px, chữ khoảng {points:.1f} pt khi rộng 15,5 cm, {time.time()-began:.0f} giây")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
