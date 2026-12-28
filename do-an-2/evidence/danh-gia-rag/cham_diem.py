"""Chấm kết quả đo RAG: tầng truy xuất (bang-chung.csv) và câu trả lời của trợ lý (cham-tay*.csv).

  python -X utf8 cham_diem.py            in các bảng số liệu dùng trong báo cáo và ghi ket-qua/tong-hop.csv
bang-chung.csv: câu chữ chứa đáp án trong tài liệu gốc; && là cần đủ, | là một trong các câu.
cham-tay.csv: nhãn (dung, mot-phan, sai) kèm lý do, ghi sau khi đọc từng câu trả lời. Chỉ nhãn "dung" được tính là đúng: đủ ý, không có chi tiết sai;
câu không có đáp án thì phải nói rõ tài liệu không có thông tin."""
import collections, csv, json, math, pathlib, re, statistics as st
G = pathlib.Path(__file__).parent; doc = lambda f: list(csv.DictReader(open(G / f, encoding="utf-8-sig")))
CH = {r["id"]: r for r in doc("cau-hoi.csv")}; BC = {r["id"]: r["bang_chung"] for r in doc("bang-chung.csv")}
mh = lambda x: x["mo_hinh"][-1].split(" (")[0]; gon = lambda t: re.sub(r"\s+", "", t).lower(); goc = lambda t: re.sub(r"\.(docx|pdf|md)$", "", t)
KO = "khong-co-trong-tai-lieu"; so = lambda x, n=1: f"{x:.{n}f}".replace(".", ",")

def wilson(k, n, z=1.96):
    p = k / n; m = 1 + z * z / n; c = (p + z * z / 2 / n) / m; d = z * math.sqrt(p * (1 - p) / n + z * z / 4 / n / n) / m
    return f"{k}/{n} = {so(100 * p)}% (khoảng tin cậy 95%: {so(100 * (c - d))}–{so(100 * (c + d))}%)"

def ung_dung_chon(ds, nguong=0.40, moi=2, toi=6):
    """Giống quy tắc của ứng dụng: bỏ đoạn dưới ngưỡng, mỗi tài liệu tối đa 2 đoạn, còn chỗ thì bù bằng các đoạn bị gạt ra."""
    dem = collections.Counter(); dau, sau = [], []
    for d in ds:
        if d["diem"] < nguong: continue
        (dau if dem[d["tai_lieu"]] < moi else sau).append(d); dem[d["tai_lieu"]] += 1
    return (dau + sau)[:toi]

def du_bang_chung(ds, bc):
    t = [gon(d["noi_dung"]) for d in ds]; return all(any(gon(y) in x for x in t for y in nhom.split("|")) for nhom in bc.split("&&"))

def truy_xuat(tep, ten):
    T = {x["id"]: x["doan"] for x in json.loads((G / "ket-qua" / tep).read_text(encoding="utf-8"))}
    print(f"\n== TÌM KIẾM (bằng nguyên văn câu hỏi) – {ten} =="); hang = {i: next((k for k in range(1, 21) if du_bang_chung(T[i][:k], b)), None) for i, b in BC.items()}
    for k in (1, 3, 6, 10, 20): print(f"đủ bằng chứng trong {k} đoạn đầu:", wilson(sum(h is not None and h <= k for h in hang.values()), len(hang)))
    chon = {i: du_bang_chung(ung_dung_chon(T[i]), b) for i, b in BC.items()}; print("đủ bằng chứng trong 6 đoạn ứng dụng chọn:", wilson(sum(chon.values()), len(chon)))
    print("câu thiếu bằng chứng trong 6 đoạn ứng dụng chọn:", {i: f"hạng {hang[i]}" for i in chon if not chon[i]})
    print("câu có hạng khác 1:", {i: h for i, h in hang.items() if h != 1}, "| MRR:", so(sum(1 / h for h in hang.values() if h) / len(hang), 3))
    for ph in ("dieu-chinh", "danh-gia"): ids = [i for i in BC if CH[i]["phan"] == ph]; print(f"phần {ph}: đứng đầu {sum(hang[i] == 1 for i in ids)}/{len(ids)}, trong 6 đoạn ứng dụng chọn {sum(chon[i] for i in ids)}/{len(ids)}")
    for ten, ids in (("48 câu có đáp án", list(BC)), ("12 câu không có đáp án", [i for i in CH if CH[i]["loai"] == KO])):
        d = [T[i][0]["diem"] for i in ids]; print(f"điểm cao nhất, {ten}: {so(min(d), 2)}–{so(max(d), 2)}, trung bình {so(st.mean(d), 2)}; số đoạn từ 0,40 trở lên trong 20 đoạn: ít nhất {min(sum(x['diem'] >= .4 for x in T[i]) for i in ids)}")
    print("điểm thấp nhất trong mọi đoạn trả về:", so(min(d["diem"] for v in T.values() for d in v), 2))
    for n in (0.40, 0.50, 0.55, 0.60, 0.65):
        giu = sum(du_bang_chung(ung_dung_chon(T[i], n), b) for i, b in BC.items()); rong = sum(not ung_dung_chon(T[i], n) for i in CH if CH[i]["loai"] == KO)
        print(f"  thử ngưỡng {so(n, 2)}: còn đủ bằng chứng {giu}/48; câu không có đáp án bị chặn hết đoạn {rong}/12")
    return hang, chon

def truy_van_cua_mo_hinh():
    """Trợ lý tự viết truy vấn và tự chọn số đoạn (truy_van_mo_hinh.py). Hàm này đếm số câu mà các đoạn nhận được có đủ đáp án."""
    ND = {(d["tai_lieu"], d["doan"]): d["noi_dung"] for x in json.loads((G / "ket-qua/du-an-tim.json").read_text(encoding="utf-8")) for d in x["doan"]}
    ds = json.loads((G / "ket-qua/truy-van-mo-hinh.json").read_text(encoding="utf-8")); print("\n== TÌM KIẾM (bằng truy vấn do trợ lý tự viết) ==")
    for lan in sorted({x["lan"] for x in ds}):
        X = [x for x in ds if x["lan"] == lan and x["id"] in BC and x.get("doan")]; print(f"lần {lan}: số đoạn trợ lý xin {dict(collections.Counter(x['so_doan_xin'] for x in ds if x['lan'] == lan))}")
        for n in (5, 6):
            co = {i for i in BC for x in X if x["id"] == i and du_bang_chung([dict(d, noi_dung=ND[d["tai_lieu"], d["doan"]]) for d in ung_dung_chon(x["doan"], toi=n)], BC[i])}
            print(f"  nếu đưa {n} đoạn: đủ bằng chứng", wilson(len(co), len(BC)), "| thiếu:", [i for i in BC if i not in co])

def cau_tra_loi(tep, nhan, ten):
    H = {x["id"]: x for x in json.loads((G / "ket-qua" / tep).read_text(encoding="utf-8"))}; N = {r["id"]: r for r in doc(nhan)}; assert set(H) == set(N) == set(CH), (len(H), len(N))
    dung = {i: N[i]["ket_qua"] == "dung" for i in CH}; nhom = lambda f: [i for i in CH if f(i)]; w = lambda ids: wilson(sum(dung[i] for i in ids), len(ids)) if ids else "không có câu nào"
    print(f"\n== {ten} =="); print("tất cả:", w(list(CH))); print("có đáp án:", w(nhom(lambda i: CH[i]["loai"] != KO))); print("không có đáp án (phải từ chối):", w(nhom(lambda i: CH[i]["loai"] == KO)))
    for ph in ("dieu-chinh", "danh-gia"): print(f"phần {ph}:", w(nhom(lambda i: CH[i]["phan"] == ph)))
    for l in dict.fromkeys(r["loai"] for r in CH.values()): print(f"  loại {l}: {sum(dung[i] for i in nhom(lambda i: CH[i]['loai'] == l))}/{len(nhom(lambda i: CH[i]['loai'] == l))}")
    for m in dict.fromkeys(mh(H[i]) for i in CH):
        ids = nhom(lambda i: mh(H[i]) == m); g = [H[i]["giay_tong"] for i in ids]; print(f"  mô hình {m}: {sum(dung[i] for i in ids)}/{len(ids)} đúng; thời gian trung vị {so(st.median(g))} giây, lâu nhất {so(max(g))} giây")
    co = nhom(lambda i: CH[i]["loai"] != KO); nhac = [i for i in co if any(goc(d) in gon(H[i]["tra_loi"]).replace("‑", "-") for d in CH[i]["nguon"].split(";"))]
    print("câu có đáp án mà câu trả lời nêu đúng tên tài liệu nguồn:", wilson(len(nhac), len(co)), "| thiếu:", [i for i in co if i not in nhac])
    tu_dong = {i: all(re.search(y, H[i]["tra_loi"], re.I | re.S) for y in CH[i]["y_chinh"].split(" && ")) for i in co}; print("máy so khớp ý chính khác nhãn đọc tay ở câu:", [i for i in co if tu_dong[i] != dung[i]])
    print("câu không đúng:", {i: f"{N[i]['ket_qua']}: {N[i]['ly_do']}" for i in CH if not dung[i]}); return {i: (N[i]["ket_qua"], mh(H[i]), H[i]["giay_tong"]) for i in CH}

def viquad():
    """40 câu của UIT-ViQuAD 2.0 (lay_viquad.py), hỏi trên phiên bản của lần 3. Mã câu hỏi nằm ở cột ma_viquad để tra trong bộ dữ liệu gốc."""
    N = doc("cham-tay-viquad.csv"); w = lambda ds: wilson(sum(x["ket_qua"] == "dung" for x in ds), len(ds)); print("\n== UIT-ViQuAD 2.0 ==")
    print("tất cả:", w(N)); print("có đáp án:", w([x for x in N if x["loai"] != KO])); print("không có đáp án:", w([x for x in N if x["loai"] == KO]))

if __name__ == "__main__":
    TIM = [("du-an-tim.json", "trước khi sửa cách tạo vector"), ("du-an-tim-tron.json", "một nửa tài liệu cũ, một nửa mới"), ("du-an-tim-lan3.json", "sau khi sửa, nạp lại mọi tài liệu")]
    LAN = [("", "LẦN 1: phiên bản đang triển khai"), ("-lan2", "LẦN 2: thêm bản sửa thời gian nghỉ của khóa Groq"), ("-lan3", "LẦN 3: thêm bản sửa cách tạo vector")]
    THEM = sorted(int(m[1]) for p in G.glob("cham-tay-lan*.csv") if (m := re.fullmatch(r"cham-tay-lan(\d+)\.csv", p.name)) and int(m[1]) > 3)  # các lần đo sau này
    TIM += [(f"du-an-tim-lan{n}.json", f"lần {n}") for n in THEM]; LAN += [(f"-lan{n}", f"LẦN {n}") for n in THEM]
    if (G / "ket-qua/truy-van-mo-hinh.json").exists(): truy_van_cua_mo_hinh()
    if (G / "cham-tay-viquad.csv").exists(): viquad()
    X = {t: truy_xuat(t, ten) for t, ten in TIM if (G / "ket-qua" / t).exists()}; L = {k: cau_tra_loi(f"du-an-hoi{k}.json", f"cham-tay{k}.csv", ten) for k, ten in LAN if (G / f"cham-tay{k}.csv").exists()}
    with open(G / "ket-qua/tong-hop.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f); w.writerow(["id", "phan", "loai", "hang_bang_chung_truoc", "du_trong_6_doan_truoc", "hang_bang_chung_sau", "du_trong_6_doan_sau"] + [f"{c}_lan{n}" for n in range(1, len(L) + 1) for c in ("ket_qua", "mo_hinh", "giay")])
        co = lambda t, i: [X[t][0].get(i) or "", {True: "co", False: "khong"}.get(X[t][1].get(i), "")] if t in X else ["", ""]
        for i, r in CH.items(): w.writerow([i, r["phan"], r["loai"], *co("du-an-tim.json", i), *co("du-an-tim-lan3.json", i)] + [c for x in L.values() for c in x[i]])
