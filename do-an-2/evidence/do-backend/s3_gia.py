"""Kho S3 giả lập trên máy, chỉ để đo: nhận PUT/GET/HEAD/DELETE, giữ tệp trong bộ nhớ.
Dùng: python s3_gia.py 19999"""
import hashlib, sys, re
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import unquote, urlparse
KHO = {}

def bo_khung_aws(b):
    out, i = bytearray(), 0
    while True:
        j = b.index(b"\r\n", i); n = int(b[i:j].split(b";")[0], 16)
        if n == 0: return bytes(out)
        out += b[j + 2:j + 2 + n]; i = j + 2 + n + 2

class H(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    def log_message(self, *a): pass
    def khoa(self): return unquote(urlparse(self.path).path)
    def tra(self, ma, body=b"", **h):
        self.send_response(ma)
        for k, v in h.items(): self.send_header(k.replace("_", "-"), v)
        self.send_header("Content-Length", str(len(body))); self.end_headers()
        if self.command != "HEAD": self.wfile.write(body)
    def do_PUT(self):
        if self.headers.get("Expect", "").lower() == "100-continue" and self.request_version != "HTTP/1.1": pass
        b = self.rfile.read(int(self.headers.get("Content-Length", 0)))
        if "STREAMING" in self.headers.get("x-amz-content-sha256", "") or "aws-chunked" in self.headers.get("Content-Encoding", ""):
            b = bo_khung_aws(b)
        KHO[self.khoa()] = (b, self.headers.get("Content-Type", "application/octet-stream"))
        self.tra(200, ETag='"%s"' % hashlib.md5(b).hexdigest())
    def do_GET(self):
        o = KHO.get(self.khoa())
        if not o:
            return self.tra(404, b"<Error><Code>NoSuchKey</Code></Error>", Content_Type="application/xml")
        b, ct = o; m = re.match(r"bytes=(\d+)-(\d*)", self.headers.get("Range", ""))
        if m:
            a = int(m[1]); z = min(int(m[2] or len(b) - 1), len(b) - 1)
            return self.tra(206, b[a:z + 1], Content_Type=ct, ETag='"%s"' % hashlib.md5(b).hexdigest(), Content_Range=f"bytes {a}-{z}/{len(b)}")
        self.tra(200, b, Content_Type=ct, ETag='"%s"' % hashlib.md5(b).hexdigest())
    do_HEAD = do_GET
    def do_DELETE(self): KHO.pop(self.khoa(), None); self.tra(204)

ThreadingHTTPServer(("127.0.0.1", int(sys.argv[1])), H).serve_forever()
