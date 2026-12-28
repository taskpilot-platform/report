"""Gọi thử các yêu cầu sai mà bốn lỗi DEF nói tới, in mã trả về. Dùng: python -X utf8 thu_loi.py <nhãn>"""
import sys
from tp import *
print("san sang sau", cho_san_sang(), "giay")
lan, minh, ngoai = nguoi("Lan"), nguoi("Minh"), nguoi("Ngoai")
s, r = goi("POST", "/projects", lan["tk"], {"name": "Du an thu " + uuid.uuid4().hex[:6], "description": "x"}); assert s in (200, 201), (s, r)
p = r["data"]["id"]
sql(f"INSERT INTO project_members(project_id,user_id,role) VALUES ({p},{minh['id']},'MEMBER')")
s, r = goi("POST", "/tasks", lan["tk"], {"projectId": p, "title": "Viec 1", "priority": "MEDIUM", "requestId": str(uuid.uuid4())}); assert s in (200, 201), (s, r)
t = r["data"]["id"]
s, r = goi("POST", "/ai/sessions", lan["tk"], {"title": "Phien cua Lan"}); assert s in (200, 201), (s, r)
ss = r["data"]["id"]
gy = {"projectId": p, "requiredSkills": ["Java"], "taskDifficulty": 5}
khong_tep, kieu = nhieu_phan({"description": "khong co tep"})
SSE = "text/event-stream"
ca = [
 ("DEF-002 nguoi ngoai xin goi y", 403, lambda: goi("POST", "/ai/auto-assign", ngoai["tk"], gy)),
 ("DEF-002 thanh vien thuong xin goi y", 403, lambda: goi("POST", "/ai/auto-assign", minh["tk"], gy)),
 ("DEF-002 quan ly xin goi y (phai duoc)", 200, lambda: goi("POST", "/ai/auto-assign", lan["tk"], gy)),
 ("DEF-004 tai tep du an, thieu tep", 400, lambda: goi("POST", f"/projects/{p}/files", lan["tk"], tho=khong_tep, loai=kieu)),
 ("DEF-004 tai tai lieu RAG, thieu tep", 400, lambda: goi("POST", f"/projects/{p}/documents", lan["tk"], tho=khong_tep, loai=kieu)),
 ("DEF-004 doi anh dai dien, thieu tep", 400, lambda: goi("POST", "/users/me/avatar", lan["tk"], tho=khong_tep, loai=kieu)),
 ("DEF-007 trang thai khong ton tai", 400, lambda: goi("PATCH", f"/tasks/{t}/kanban", lan["tk"], {"status": "NON_EXISTENT_STATUS", "position": 1})),
 ("DEF-007 JSON bi hong", 400, lambda: goi("PATCH", f"/tasks/{t}/kanban", lan["tk"], tho=b'{"status": ')),
 ("DEF-010 nguoi ngoai, POST, Accept nhu giao dien", 404, lambda: goi("POST", f"/ai/sessions/{ss}/stream", ngoai["tk"], {"message": "xin chao"}, accept=SSE)),
 ("DEF-010 nguoi ngoai, GET", 404, lambda: goi("GET", f"/ai/sessions/{ss}/stream?message=xin", ngoai["tk"], accept=SSE)),
 ("DEF-010 nguoi ngoai, POST, Accept */*", 404, lambda: goi("POST", f"/ai/sessions/{ss}/stream", ngoai["tk"], {"message": "xin chao"}, accept="*/*")),
 ("Cung goc: tin nhan rong, Accept nhu giao dien", 400, lambda: goi("POST", f"/ai/sessions/{ss}/stream", lan["tk"], {"message": "   "}, accept=SSE)),
 ("Cung goc: luong binh luan cua viec, nguoi ngoai", 403, lambda: goi("GET", f"/tasks/{t}/comments/stream", ngoai["tk"], accept=SSE)),
 ("Cung goc: sai phuong thuc HTTP", 405, lambda: goi("PATCH", "/projects", lan["tk"], {})),
 ("Cung goc: sai Content-Type", 415, lambda: goi("POST", "/projects", lan["tk"], tho=b"abc", loai="text/plain")),
 ("Cung goc: dia chi khong ton tai", 404, lambda: goi("GET", "/khong-co-api-nay", lan["tk"])),
]
dat = 0
for ten, mong, f in ca:
    try: s, r = f()
    except Exception as e: s, r = type(e).__name__, str(e)
    ok = s == mong; dat += ok
    tn = r.get("message") if isinstance(r, dict) else str(r)[:90]
    print(f"{'DAT ' if ok else 'SAI '} {s} (dung ra {mong}) | {ten} | {tn}")
print(f"{sys.argv[1] if len(sys.argv) > 1 else ''}: {dat}/{len(ca)} dung")
