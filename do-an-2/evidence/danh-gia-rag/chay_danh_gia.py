"""Đo RAG của TaskPilot bằng chính API mà giao diện dùng.

  python -X utf8 chay_danh_gia.py <bộ> tai-len            tạo dự án, tải tài liệu lên, chờ hệ thống lập chỉ mục
  python -X utf8 chay_danh_gia.py <bộ> tim                tầng 1: chỉ tìm kiếm, không gọi mô hình ngôn ngữ
  python -X utf8 chay_danh_gia.py <bộ> hoi [n] [k]        tầng 2: hỏi trợ lý AI n câu đầu còn thiếu, k phiên song song
<bộ> là du-an hoặc viquad. Biến môi trường: TP_URL, TP_EMAIL, TP_MAT_KHAU (tài khoản đã kích hoạt).
Kết quả nằm trong ket-qua/<bộ>-*.json; chạy lại thì chỉ hỏi tiếp những câu chưa có câu trả lời.
Đặt TP_LAN=2 (hoặc 3) để đo lại từ đầu và ghi ra tệp riêng, ví dụ <bộ>-hoi-lan2.json. Nếu lần đó không tải tài liệu
lên lại thì dùng dự án của lần đầu."""
import concurrent.futures as cf, csv, json, mimetypes, os, pathlib, re, sys, threading, time, urllib.error, urllib.parse, urllib.request, uuid
G = pathlib.Path(__file__).parent; URL = os.environ.get("TP_URL", "http://127.0.0.1:18091") + "/api/v1"
BO = {"du-an": ("Thư viện Sao Mai", G / "tai-lieu/tai-len", G / "cau-hoi.csv", "Trong tài liệu của dự án {ten} (projectId {p}), {q}"),
      "viquad": ("Kho bài đọc", pathlib.Path(os.environ.get("VIQUAD_DIR", G / "viquad")), pathlib.Path(os.environ.get("VIQUAD_DIR", G / "viquad")) / "cau-hoi.csv",
                 "Trong tài liệu của dự án {ten} (projectId {p}), bài {bai}: {q}")}

def goi(pt, duong, tk=None, body=None, tho=None, loai="application/json", doi=60):
    h = {"Accept": "application/json"}
    if tk: h["Authorization"] = "Bearer " + tk
    dl = tho if tho is not None else (json.dumps(body).encode() if body is not None else None)
    if dl is not None: h["Content-Type"] = loai
    try: r = urllib.request.urlopen(urllib.request.Request(URL + duong, data=dl, headers=h, method=pt), timeout=doi)
    except urllib.error.HTTPError as e: r = e
    b = r.read().decode("utf-8", "replace")
    if r.status >= 400: raise RuntimeError(f"{pt} {duong} -> {r.status}: {b[:300]}")
    return json.loads(b)["data"] if b else None

_kh = threading.Lock(); _phien = {}
def dang_nhap():
    """Access token chỉ sống 15 phút nên đăng nhập lại sau mỗi 10 phút."""
    with _kh:
        if time.time() - _phien.get("luc", 0) > 600:
            d = goi("POST", "/auth/login", body={"email": os.environ["TP_EMAIL"], "password": os.environ["TP_MAT_KHAU"]})
            _phien.update(luc=time.time(), tk=d.get("accessToken") or d.get("token"))
        return _phien["tk"]

def tai_len(bo):
    ten, thu_muc, _, _ = BO[bo]; tk = dang_nhap()
    # Tên dự án là duy nhất trong hệ thống. Khi đo lại trên cùng cơ sở dữ liệu thì đặt TP_TEN_DU_AN khác, rồi đổi tên về như câu hỏi.
    p = goi("POST", "/projects", tk, {"name": os.environ.get("TP_TEN_DU_AN", ten), "description": "Dữ liệu giả định để đo RAG"})["id"]; t0 = time.time()
    for f in sorted(x for x in thu_muc.iterdir() if x.suffix in (".md", ".docx", ".pdf", ".txt")):
        bd = uuid.uuid4().hex; ct = mimetypes.guess_type(f.name)[0] or "text/markdown"
        goi("POST", f"/projects/{p}/documents", tk, tho=f'--{bd}\r\nContent-Disposition: form-data; name="file"; filename="{f.name}"\r\nContent-Type: {ct}\r\n\r\n'.encode() + f.read_bytes() + f"\r\n--{bd}--\r\n".encode(), loai=f"multipart/form-data; boundary={bd}")
    while True:
        ds = goi("GET", f"/projects/{p}/documents", dang_nhap()); tt = [d["status"] for d in ds]
        print(round(time.time() - t0), "giây", {s: tt.count(s) for s in set(tt)}, flush=True)
        if not set(tt) - {"READY", "COMPLETED", "INDEXED", "FAILED"}: break
        time.sleep(5)
    return {"projectId": p, "giay_lap_chi_muc": round(time.time() - t0), "tai_lieu": [{k: d[k] for k in ("id", "originalFilename", "status", "chunkCount", "errorMessage")} for d in ds]}

def tim(p, r):
    q = (r["bai"] + ": " if r.get("bai") else "") + r["cau_hoi"]
    for lan in range(6):
        time.sleep(1.5 if lan == 0 else 15)
        try: ds = goi("GET", f"/projects/{p}/documents/search?" + urllib.parse.urlencode({"query": q, "limit": 20, "minScore": 0}), dang_nhap()); break
        except RuntimeError as e:
            if lan == 5 or not re.search(r"-> (429|500|503)", str(e)): raise
    return {"id": r["id"], "doan": [{"tai_lieu": c["documentName"], "doan": c["chunkIndex"], "diem": round(c["similarity"], 4), "noi_dung": c["content"]} for c in ds]}

NGHI = float(os.environ.get("TP_NGHI", "10"))  # nghỉ giữa hai câu để không vượt giới hạn token mỗi phút của Groq
def hoi(bo, p, r):
    time.sleep(NGHI)
    ten, _, _, mau = BO[bo]; tk = dang_nhap()
    cau = mau.format(ten=ten, p=p, q=r["cau_hoi"], bai=r.get("bai", "")); s = goi("POST", "/ai/sessions", tk, {"title": f"RAG {r['id']}"})["id"]
    rq = urllib.request.Request(f"{URL}/ai/sessions/{s}/stream", data=json.dumps({"message": cau, "clientMessageId": str(uuid.uuid4())}).encode(), method="POST",
                                headers={"Authorization": "Bearer " + tk, "Content-Type": "application/json", "Accept": "text/event-stream"})
    t0 = time.time(); dau = None; chu = ""; mo_hinh = []; loi = None; su_kien, dl = None, []
    try:
        with urllib.request.urlopen(rq, timeout=150) as f:
            for dong in f:
                dong = dong.decode("utf-8", "replace").rstrip("\r\n")
                if dong.startswith("event:"): su_kien = dong[6:].strip()
                elif dong.startswith("data:"): dl.append(dong[5:])
                elif not dong and su_kien:
                    d = "\n".join(dl)
                    if su_kien == "token":
                        dau = dau or time.time() - t0
                        try: chu += json.loads(d)["token"]
                        except (ValueError, KeyError, TypeError): chu += d
                    elif su_kien == "reset_stream": chu = ""
                    elif su_kien == "model": mo_hinh.append(d.strip())
                    elif su_kien == "error": loi = d[:300]
                    su_kien, dl = None, []
    except Exception as e: loi = f"{type(e).__name__}: {e}"
    tra_loi = re.sub(r"<think>.*?</think>|<think>.*$", "", chu, flags=re.S).strip()
    return {"id": r["id"], "phien": s, "cau_gui": cau, "tra_loi": tra_loi, "mo_hinh": mo_hinh, "loi": loi, "giay_ra_chu_dau": dau and round(dau, 1), "giay_tong": round(time.time() - t0, 1)}

if __name__ == "__main__":
    bo, viec = sys.argv[1:3]; (G / "ket-qua").mkdir(exist_ok=True); LAN = f"-lan{os.environ['TP_LAN']}" if os.environ.get("TP_LAN") else ""
    F = lambda x: G / "ket-qua" / f"{bo}-{x}{LAN}.json"
    doc = lambda x: json.loads(F(x).read_text(encoding="utf-8")) if F(x).exists() else None
    ghi = lambda x, d: F(x).write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
    if viec == "tai-len": kq = tai_len(bo); ghi("chi-muc", kq); print(json.dumps(kq, ensure_ascii=False)); sys.exit()
    p = (doc("chi-muc") or json.loads((G / "ket-qua" / f"{bo}-chi-muc.json").read_text(encoding="utf-8")))["projectId"]; R = list(csv.DictReader(open(BO[bo][2], encoding="utf-8-sig")))
    if viec == "tim":
        ghi("tim", [tim(p, r) for r in R]); print("xong", len(R)); sys.exit()
    cu = {x["id"]: x for x in doc("hoi") or [] if x["tra_loi"] and not x["loi"]}; con = [r for r in R if r["id"] not in cu]
    n = int(sys.argv[3]) if len(sys.argv) > 3 else len(con); k = int(sys.argv[4]) if len(sys.argv) > 4 else 2
    with cf.ThreadPoolExecutor(k) as ex:
        for kq in cf.as_completed([ex.submit(hoi, bo, p, r) for r in con[:n]]):
            x = kq.result(); cu[x["id"]] = x; ghi("hoi", sorted(cu.values(), key=lambda z: int(z["id"]) if z["id"].isdigit() else z["id"]))
            print(f"[{x['id']}] {x['giay_tong']}s {x['mo_hinh']} {'LỖI ' + x['loi'] if x['loi'] else ''} {x['tra_loi'][:110]!r}", flush=True)
