"""So cách ứng dụng đang tạo embedding với cách Google khuyến nghị cho gemini-embedding-2 (thêm tiền tố nhiệm vụ vào văn bản).

  python -X utf8 thu_tien_to.py <tệp vector cũ .tsv> <thư mục lưu tạm>
Tệp .tsv: tên tài liệu, số thứ tự đoạn, vector đang lưu trong bảng document_chunks. Biến môi trường GEMINI_API_KEY: khóa dùng để đo.
Chỉ gửi đi bộ tài liệu giả định và câu hỏi. Vector mới được lưu tạm để chạy lại không tốn thêm hạn mức."""
import csv, json, os, pathlib, sys, time, urllib.request
import cham_diem as C
G = pathlib.Path(__file__).parent; TAM = pathlib.Path(sys.argv[2]); LO = 20
URL = "https://generativelanguage.googleapis.com/v1beta/models/gemini-embedding-2:batchEmbedContents"

def nhung(ten, van_ban):
    f = TAM / f"{ten}.json"; v = json.loads(f.read_text()) if f.exists() else []
    while len(v) < len(van_ban):
        lo = van_ban[len(v):len(v) + LO]; b = {"requests": [{"model": "models/gemini-embedding-2", "content": {"parts": [{"text": t}]}, "outputDimensionality": 768} for t in lo]}
        rq = urllib.request.Request(URL, data=json.dumps(b).encode(), headers={"Content-Type": "application/json", "x-goog-api-key": os.environ["GEMINI_API_KEY"]})
        with urllib.request.urlopen(rq, timeout=60) as r: v += [e["values"] for e in json.loads(r.read())["embeddings"]]
        f.write_text(json.dumps(v)); print(ten, len(v), flush=True); time.sleep(15)   # không vượt 100 văn bản và 30.000 token mỗi phút
    return v

def cos(a, b): return sum(x * y for x, y in zip(a, b)) / (sum(x * x for x in a) ** .5 * sum(y * y for y in b) ** .5)

if __name__ == "__main__":
    T = {x["id"]: x["doan"] for x in json.loads((G / "ket-qua/du-an-tim.json").read_text(encoding="utf-8"))}
    nd = {(d["tai_lieu"], d["doan"]): d["noi_dung"] for v in T.values() for d in v}; K = sorted(nd)
    cu = {(t, int(i)): json.loads(v) for t, i, v in csv.reader(open(sys.argv[1], encoding="utf-8"), delimiter="\t")}; assert set(cu) == set(K), (len(cu), len(K))
    H = list(C.CH.values()); q = [r["cau_hoi"] for r in H]
    tl = {"cũ (không tiền tố)": [cu[k] for k in K],
          "title: <tên tệp> | text:": nhung("tl-tieu-de", [f"title: {C.goc(k[0])} | text: {nd[k]}" for k in K]),
          "title: none | text:": nhung("tl-khong-tieu-de", [f"title: none | text: {nd[k]}" for k in K])}
    ch = {"task: search result | query:": nhung("ch-tim-kiem", [f"task: search result | query: {x}" for x in q]),
          "task: question answering | query:": nhung("ch-hoi-dap", [f"task: question answering | query: {x}" for x in q])}
    kq = {("cũ (không tiền tố)", "cũ (không tiền tố)"): T}
    for tc, qv in ch.items():
        for tt, dv in tl.items():
            kq[(tt, tc)] = {r["id"]: sorted(({"tai_lieu": k[0], "doan": k[1], "diem": cos(a, d), "noi_dung": nd[k]} for k, d in zip(K, dv)), key=lambda x: -x["diem"])[:20] for r, a in zip(H, qv)}
    with open(G / "ket-qua/thu-tien-to.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f); w.writerow(["cach_viet_tai_lieu", "cach_viet_cau_hoi", "phan", "so_cau", "trong_1", "trong_3", "trong_6", "trong_6_ung_dung_chon", "MRR", "cau_thieu", "diem_thap_nhat_co_dap_an", "diem_cao_nhat_khong_dap_an"])
        for (tt, tc), T2 in kq.items():
            hang = {i: next((k for k in range(1, 21) if C.du_bang_chung(T2[i][:k], b)), None) for i, b in C.BC.items()}
            for ph in ("dieu-chinh", "danh-gia", "ca hai"):
                ids = [i for i in C.BC if ph in ("ca hai", C.CH[i]["phan"])]; ud = [i for i in ids if C.du_bang_chung(C.ung_dung_chon(T2[i]), C.BC[i])]
                h = [tt, tc, ph, len(ids), *(sum(bool(hang[i]) and hang[i] <= k for i in ids) for k in (1, 3, 6)), len(ud), round(sum(1 / hang[i] for i in ids if hang[i]) / len(ids), 3), " ".join(i for i in ids if i not in ud),
                     round(min(T2[i][0]["diem"] for i in ids), 3), round(max(T2[i][0]["diem"] for i, r in C.CH.items() if r["loai"] == C.KO and ph in ("ca hai", r["phan"])), 3)]
                w.writerow(h); print(" | ".join(map(str, h)))
