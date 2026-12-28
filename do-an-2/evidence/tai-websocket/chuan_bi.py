"""Tạo một dự án và N tài khoản thành viên trong cơ sở dữ liệu TẠM để đo tải chat, ghi token ra tệp.
Dùng: python -X utf8 chuan_bi.py <địa chỉ backend> <số người> <tệp ra.json>
Chỉ chạy với cơ sở dữ liệu trong container (TP_CONTAINER, mặc định tp-report-db); không dùng cho cơ sở dữ liệu chung của nhóm."""
import concurrent.futures as cf, json, os, subprocess, sys, urllib.request, uuid
BE, N, RA = sys.argv[1], int(sys.argv[2]), sys.argv[3]; MK = "Mat.khau.thu.2026"; dot = uuid.uuid4().hex[:6]
if not BE.startswith(("http://127.0.0.1:", "http://localhost:")): sys.exit("Chỉ chạy với backend trên máy này.")
def sql(c):
    r = subprocess.run([*os.environ.get("TP_DOCKER", "wsl -e docker").split(), "exec", "-i", os.environ.get("TP_CONTAINER", "tp-report-db"), "psql", "-U", "uat", "-d", "tp_report", "-tA", "-v", "ON_ERROR_STOP=1"], input=c.encode(), capture_output=True)
    if r.returncode: sys.exit(r.stderr.decode()[:400])
    return r.stdout.decode().strip()
def goi(d, body, tk=None):
    h = {"Content-Type": "application/json", **({"Authorization": "Bearer " + tk} if tk else {})}
    return json.loads(urllib.request.urlopen(urllib.request.Request(BE + "/api/v1" + d, data=json.dumps(body).encode(), headers=h), timeout=90).read())["data"]
em = [f"tai.{dot}.{i}@example.test" for i in range(N)]
with cf.ThreadPoolExecutor(4) as ex:
    list(ex.map(lambda e: goi("/auth/register", {"fullName": "Người " + e.split(".")[2].split("@")[0], "email": e, "password": MK}), em))
    sql(f"UPDATE users SET account_state='ACTIVE', email_verified=TRUE, email_verified_at=now(), email_verification_provenance='UAT_LOCAL', lifecycle_changed_at=now(), lifecycle_reason='UAT_LOCAL' WHERE email LIKE 'tai.{dot}.%'")
    tk = [d.get("accessToken") or d["token"] for d in ex.map(lambda e: goi("/auth/login", {"email": e, "password": MK}), em)]
p = goi("/projects", {"name": "Do tai chat " + dot, "description": "x"}, tk[0])["id"]
sql(f"INSERT INTO project_members(project_id,user_id,role) SELECT {p}, id, 'MEMBER' FROM users WHERE email LIKE 'tai.{dot}.%' AND email <> '{em[0]}'")
json.dump({"projectId": p, "token": tk}, open(RA, "w")); print("dự án", p, "có", sql(f"SELECT count(*) FROM project_members WHERE project_id={p}"), "người")
