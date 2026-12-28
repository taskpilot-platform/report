"""Đếm số câu lệnh SQL mà mỗi API gửi tới cơ sở dữ liệu, đọc từ log của container (log_statement=all).
BEGIN đi chung gói với câu đầu tiên nên không tính là một lượt; COMMIT/ROLLBACK là một lượt riêng."""
import subprocess, sys, re, time, collections
from tp import *
cho_san_sang(); lan = nguoi("Lan"); s, r = goi("POST", "/projects", lan["tk"], {"name": "Dem SQL " + uuid.uuid4().hex[:6], "description": "x"}); p = r["data"]["id"]
API = [("Danh sách dự án", "/projects/my"), ("Phiên trò chuyện AI", "/ai/sessions"), ("Thông tin người dùng", "/users/me"), ("Số thông báo chưa đọc", "/notifications/my/unread-count"), ("Bảng công việc", f"/projects/{p}/board")]
def log(): return subprocess.run([*DOCKER, "logs", "tp-report-db"], capture_output=True).stderr.decode("utf-8", "replace")
# Mỗi API đo 5 lần. Lần nào có tác vụ nền chen vào cùng kết nối thì loại lần đó, rồi lấy giá trị gặp nhiều nhất.
for ten, d in API:
    goi("GET", d, lan["tk"]); ket = []; mau = {}
    for _ in range(5):
        m = f"moc_{uuid.uuid4().hex}"; sql(f"SELECT '{m}a'"); s, _x = goi("GET", d, lan["tk"]); sql(f"SELECT '{m}b'")
        time.sleep(.3); doan = log().split(m + "a", 1)[1].split(m + "b", 1)[0]; theo = collections.defaultdict(list)
        for x in re.findall(r"\[(\d+)\] LOG:\s+(?:execute [^:]+|statement): (.*)", doan): theo[x[0]].append(re.sub(r"\s+", " ", x[1]).strip())
        theo = {k: [c for c in v if c != "SELECT '" and "moc_" not in c] for k, v in theo.items()}
        nen = [k for k, v in theo.items() if any(re.search(r"WITH candidate|document|outbox|storage_|recording|meeting|shedlock", c, re.I) for c in v)]
        chinh = [k for k in theo if theo[k] and k not in nen]
        if s != 200 or nen or not chinh: continue
        cau = [c for k in chinh for c in theo[k]]; n = sum(not c.upper().startswith(("BEGIN", "SET")) for c in cau); ket.append(n); mau[n] = cau
    if not ket: print(f"{ten} ({d}): lần nào cũng có tác vụ nền chen vào, chưa đo được"); continue
    n = collections.Counter(ket).most_common(1)[0][0]; print(f"{ten} ({d}): {n} lượt; các lần đo hợp lệ {ket}")
    if "-v" in sys.argv:
        for c in mau[n]: print("   ", c[:170])
