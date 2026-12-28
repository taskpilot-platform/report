"""Đo thời gian phản hồi của bốn API. Dùng: python do_do_tre.py <địa chỉ backend> <số vòng>
Mỗi vòng gọi lần lượt bốn API, các lượt cách nhau 0,7 giây, vòng đầu chỉ để làm nóng."""
import json
import os
import statistics as st
import sys
import time
import urllib.request

BE, N = sys.argv[1], int(sys.argv[2])
API = ("/api/v1/projects/my", "/api/v1/ai/sessions", "/api/v1/users/me", "/api/v1/notifications/my/unread-count")


def call(method, path, body=None, token=None):
    headers = {"Content-Type": "application/json"}
    if token:
        headers["Authorization"] = "Bearer " + token
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(BE + path, method=method, headers=headers, data=data)
    start = time.perf_counter()
    with urllib.request.urlopen(req, timeout=90) as res:
        text = res.read()
    return text, (time.perf_counter() - start) * 1000


def token_in(obj):
    for key, value in obj.items():
        if key.lower() in ("accesstoken", "access_token", "token") and isinstance(value, str):
            return value
        if isinstance(value, dict) and (found := token_in(value)):
            return found
    return None


# Tài khoản đã kích hoạt trong cơ sở dữ liệu tạm. Mặc định là tài khoản mẫu do tools/uat/adaptive/seed.py tạo.
email = os.environ.get("TP_EMAIL", "pm1.uat2248@uat.local")
password = os.environ.get("TP_MAT_KHAU") or os.environ["ADAPTIVE_UAT_LOCAL_PASSWORD"]
text, _ = call("POST", "/api/v1/auth/login", {"email": email, "password": password})
token = token_in(json.loads(text))
times = {path: [] for path in API}
for turn in range(N + 1):
    for path in API:
        time.sleep(0.7)
        ms = call("GET", path, token=token)[1]
        if turn:
            times[path].append(ms)
for path, v in times.items():
    print(f"{path:42s} n={len(v)}  trung bình {st.mean(v):7.0f} ms  nhỏ nhất {min(v):7.0f}  lớn nhất {max(v):7.0f}")
