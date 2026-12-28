"""Lấy mẫu từ UIT-ViQuAD 2.0 (tập validation, câu hỏi do người viết) làm phép đo độc lập.
  python -I -X utf8 lay_viquad.py validation.parquet <thư mục ra>
Kho tài liệu: 11 bài ngắn nhất (mỗi bài một tệp). Câu hỏi: 30 câu có đáp án và 10 câu không có đáp án, rút ngẫu nhiên với hạt giống cố định.
Dữ liệu gốc không được chép vào kho mã nguồn; chạy lại tập lệnh này sẽ ra đúng các câu cũ."""
import collections, csv, pathlib, random, re, sys, unicodedata
sys.path.insert(0, str(pathlib.Path(sys.argv[3]) if len(sys.argv) > 3 else "."))
import pyarrow.parquet as pq
R = pq.read_table(sys.argv[1]).to_pylist(); ra = pathlib.Path(sys.argv[2]); ra.mkdir(parents=True, exist_ok=True)
bai = collections.OrderedDict()
for r in R: bai.setdefault(r["title"], collections.OrderedDict())[r["context"]] = 1
chon = sorted(bai, key=lambda t: (len(bai[t]), t))[:11]
slug = lambda s: re.sub(r"[^a-z0-9]+", "-", unicodedata.normalize("NFD", s.lower().replace("đ", "d")).encode("ascii", "ignore").decode()).strip("-")
for t in chon: (ra / f"{slug(t)}.md").write_text(f"# {t}\n\n" + "\n\n".join(bai[t]), encoding="utf-8")
rd = random.Random(20261228); Q = []
for co, so in ((False, 30), (True, 10)):
    ung = sorted((r for r in R if r["title"] in chon and r["is_impossible"] == co), key=lambda r: r["id"]); rd.shuffle(ung)
    # rải đều các bài: lấy lần lượt mỗi bài một câu
    theo = {t: [r for r in ung if r["title"] == t] for t in chon}; lay = []
    while len(lay) < so:
        for t in chon:
            if theo[t] and len(lay) < so: lay.append(theo[t].pop())
    Q += lay
with open(ra / "cau-hoi.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f); w.writerow(["id", "phan", "loai", "bai", "cau_hoi", "dap_an", "y_chinh", "nguon", "doan_goc"])
    for i, r in enumerate(Q, 1):
        da = list(dict.fromkeys(a.strip() for a in (r["answers"]["text"] if isinstance(r["answers"], dict) else [])))
        w.writerow([i, "viquad", "khong-co-trong-tai-lieu" if r["is_impossible"] else "co-dap-an", r["title"], r["question"], " | ".join(da), "|".join(re.escape(a.rstrip(".")) for a in da), slug(r["title"]), r["id"]])
print("kho:", len(chon), "bài,", sum(len(bai[t]) for t in chon), "đoạn,", sum(len(c) for t in chon for c in bai[t]), "ký tự; câu hỏi:", collections.Counter(r["is_impossible"] for r in Q))
