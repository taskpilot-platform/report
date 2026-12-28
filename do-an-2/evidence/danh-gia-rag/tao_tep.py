"""Đổi tài liệu nguồn (.md) thành tệp sẽ tải lên: 01, 04, 08 thành DOCX; 03, 06, 10 thành PDF; còn lại giữ nguyên MD.
Cần python-docx, và Word trên Windows để xuất PDF."""
import pathlib, re, shutil, sys
from docx import Document
from docx.shared import Pt
G = pathlib.Path(__file__).parent / "tai-lieu"; ra = G / "tai-len"; pdf = []
for f in sorted((G / "nguon").glob("*.md")):
    so = f.name[:2]
    if so not in ("01", "03", "04", "06", "08", "10"): shutil.copyfile(f, ra / f.name); continue
    d = Document(); d.styles["Normal"].font.name = "Times New Roman"; d.styles["Normal"].font.size = Pt(12)
    for doan in f.read_text(encoding="utf-8").split("\n\n"):
        doan = " ".join(doan.split()).replace("`", "")
        m = re.match(r"(#+) (.*)", doan)
        if m: d.add_heading(m[2], level=len(m[1]))
        elif doan: d.add_paragraph(doan)
    t = ra / (f.stem + ".docx"); d.save(t)
    if so in ("03", "06", "10"): pdf.append(t)
import win32com.client as w
a = w.DispatchEx("Word.Application"); a.Visible = False
try:
    for t in pdf:
        x = a.Documents.Open(str(t), ReadOnly=True); x.ExportAsFixedFormat(str(t.with_suffix(".pdf")), 17); x.Close(False)
finally: a.Quit()
for t in pdf: t.unlink()
print(sorted(p.name for p in ra.iterdir()))
