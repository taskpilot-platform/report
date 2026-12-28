"""Xem trợ lý đã tự viết truy vấn gì, xin bao nhiêu đoạn, và trong các đoạn nhận được có đáp án hay không.
Khi trả lời, trợ lý không tìm bằng nguyên văn câu hỏi mà tự rút gọn thành truy vấn riêng, nên cần đo thêm bằng chính truy vấn đó.

  python -X utf8 truy_van_mo_hinh.py lay            đọc các lần gọi searchProjectKnowledge từ cơ sở dữ liệu tạm
  python -X utf8 truy_van_mo_hinh.py tim <lần đo>   tìm lại bằng các truy vấn đó, trên chỉ mục và phiên bản của đúng lần đo
Kết quả: ket-qua/truy-van-mo-hinh.json. Lần đo đã có trong tệp này thì được giữ nguyên, vì cơ sở dữ liệu tạm của lần đó có thể đã bị xóa. Biến môi trường của lệnh tim giống chay_danh_gia.py."""
import json, os, pathlib, subprocess, sys
G = pathlib.Path(__file__).parent; KQ = G / "ket-qua"; RA = KQ / "truy-van-mo-hinh.json"
HAU_TO = {"1": ""} | {n: f"-lan{n}" for n in sorted(p.stem.rsplit("-lan", 1)[1] for p in KQ.glob("du-an-hoi-lan*.json"))}
doc = lambda p: json.loads(p.read_text(encoding="utf-8"))
ghi = lambda d: RA.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8", newline="\n")

def lay():
    ra = doc(RA) if RA.exists() else []; da_co = {x["lan"] for x in ra}
    for lan, h in HAU_TO.items():
        if lan in da_co: continue
        phien = {x["phien"]: x["id"] for x in doc(KQ / f"du-an-hoi{h}.json")}
        cau = f"SELECT json_build_object('s', session_id, 't', tool_output) FROM ai_logs WHERE session_id IN ({','.join(map(str, phien))}) ORDER BY id"
        r = subprocess.run([*os.environ.get("TP_DOCKER", "wsl -e docker").split(), "exec", "-i", "tp-report-db", "psql", "-U", "uat", "-d", "tp_report", "-tA"], input=cau.encode(), capture_output=True, check=True)
        for d in r.stdout.decode("utf-8").splitlines():
            x = json.loads(d)
            for t in x["t"] or []:
                a = json.loads(t.get("arguments") or "{}")
                if t["name"] != "searchProjectKnowledge": continue
                ra.append({"lan": lan, "id": phien[x["s"]], "truy_van": a.get("query"), "so_doan_xin": a.get("limit")})
    ghi(ra); print({lan: sum(x["lan"] == lan for x in ra) for lan in HAU_TO})

def tim(lan):
    import chay_danh_gia as c
    m = KQ / f"du-an-chi-muc-lan{lan}.json"; p = doc(m if m.exists() else KQ / "du-an-chi-muc.json")["projectId"]; ds = doc(RA)
    for x in ds:
        if x["lan"] != lan or x.get("doan"): continue
        x["doan"] = [{k: d[k] for k in ("tai_lieu", "doan", "diem")} for d in c.tim(p, {"id": x["id"], "cau_hoi": x["truy_van"]})["doan"]]; ghi(ds); print(x["id"], x["truy_van"], flush=True)

if __name__ == "__main__":
    lay() if sys.argv[1] == "lay" else tim(sys.argv[2])
