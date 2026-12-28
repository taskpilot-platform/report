"""Hàm dùng chung: gọi API và truy vấn cơ sở dữ liệu tạm (container tp-report-db)."""
import json, os, subprocess, time, urllib.error, urllib.request, uuid
GOC = os.environ.get("TP_GOC", "http://127.0.0.1:18091"); MK = "Mat.khau.thu.2026"
DOCKER = os.environ.get("TP_DOCKER", "wsl -e docker").split()  # máy có sẵn lệnh docker thì đặt TP_DOCKER=docker

def sql(cau):
    r = subprocess.run([*DOCKER, "exec", "-i", "tp-report-db", "psql", "-U", "uat", "-d", "tp_report", "-tA", "-v", "ON_ERROR_STOP=1"],
                       input=cau.encode(), capture_output=True)
    if r.returncode: raise RuntimeError(r.stderr.decode()[:400])
    return r.stdout.decode().strip()

def goi(pt, duong, tk=None, body=None, tho=None, loai="application/json", accept="application/json", doi=60):
    h = {"Accept": accept}
    if tk: h["Authorization"] = "Bearer " + tk
    dl = None
    if tho is not None: dl = tho; h["Content-Type"] = loai
    elif body is not None: dl = json.dumps(body).encode(); h["Content-Type"] = loai
    rq = urllib.request.Request(GOC + "/api/v1" + duong, data=dl, headers=h, method=pt)
    try: r = urllib.request.urlopen(rq, timeout=doi)
    except urllib.error.HTTPError as e: r = e
    b = r.read().decode("utf-8", "replace")
    try: return r.status, json.loads(b)
    except ValueError: return r.status, b

def nhieu_phan(truong, tep=None):
    """Tạo thân multipart; tep = (tên trường, tên tệp, kiểu, nội dung bytes)."""
    bd = uuid.uuid4().hex; out = b""
    for k, v in truong.items(): out += f'--{bd}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode()
    if tep: out += f'--{bd}\r\nContent-Disposition: form-data; name="{tep[0]}"; filename="{tep[1]}"\r\nContent-Type: {tep[2]}\r\n\r\n'.encode() + tep[3] + b"\r\n"
    return out + f"--{bd}--\r\n".encode(), f"multipart/form-data; boundary={bd}"

def nguoi(ten):
    email = f"{ten.lower()}.{uuid.uuid4().hex[:8]}@example.test"
    s, r = goi("POST", "/auth/register", body={"fullName": ten, "email": email, "password": MK}); assert s in (200, 201), (s, r)
    sql(f"UPDATE users SET account_state='ACTIVE', email_verified=TRUE, email_verified_at=now(), email_verification_provenance='UAT_LOCAL', lifecycle_changed_at=now(), lifecycle_reason='UAT_LOCAL' WHERE email='{email}'")
    s, r = goi("POST", "/auth/login", body={"email": email, "password": MK}); assert s == 200, (s, r)
    d = r["data"]; tk = d.get("accessToken") or d.get("token")
    return {"ten": ten, "email": email, "tk": tk, "id": int(sql(f"SELECT id FROM users WHERE email='{email}'"))}

def cho_san_sang(giay=150):
    t = time.time()
    while time.time() - t < giay:
        try:
            if goi("GET", "/auth/oauth2/providers", doi=3)[0] < 500: return round(time.time() - t)
        except Exception: pass
        time.sleep(1)
    raise SystemExit("backend khong len")
