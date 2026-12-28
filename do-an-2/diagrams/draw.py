#!/usr/bin/env python3
"""Vẽ bằng Pillow hai hình mà Mermaid không hỗ trợ tốt: use case theo UML và ba mô hình họp."""
import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).resolve().parent / "out"
S = 2
INK, LINE, ACCENT, FILL = "#172033", "#64748b", "#2563eb", "#eef6ff"


class Canvas:
    def __init__(self, w, h):
        self.image = Image.new("RGB", (w * S, h * S), "white")
        self.d = ImageDraw.Draw(self.image)

    @staticmethod
    def font(size, bold=False):
        return ImageFont.truetype(r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf", int(size * S))

    def text(self, x, y, value, size=19, bold=False, color=INK, box=False):
        lines = value.split("\n")
        face = self.font(size, bold)
        step = int(size * 1.25 * S)
        top = y * S - step * (len(lines) - 1) / 2
        for i, line in enumerate(lines):
            at = (x * S, top + i * step)
            if box:
                l, t, r, b = self.d.textbbox(at, line, font=face, anchor="mm")
                self.d.rectangle([l - 6, t - 4, r + 6, b + 4], fill="white")
            self.d.text(at, line, font=face, fill=color, anchor="mm")

    def line(self, a, b, width=2, color=LINE, dashed=False):
        (x1, y1), (x2, y2) = a, b
        if not dashed:
            self.d.line([x1 * S, y1 * S, x2 * S, y2 * S], fill=color, width=width * S)
            return
        n = max(2, int(math.dist(a, b) / 6))
        for i in range(0, n, 2):
            t1, t2 = i / n, min(1, (i + 1) / n)
            self.d.line([(x1 + (x2 - x1) * t1) * S, (y1 + (y2 - y1) * t1) * S,
                         (x1 + (x2 - x1) * t2) * S, (y1 + (y2 - y1) * t2) * S], fill=color, width=width * S)

    def arrow(self, a, b, width=2, color=LINE, dashed=False, head=11, solid=True):
        self.line(a, b, width, color, dashed)
        angle = math.atan2(b[1] - a[1], b[0] - a[0])
        p = [(b[0] - head * math.cos(angle + s * 0.42), b[1] - head * math.sin(angle + s * 0.42)) for s in (-1, 1)]
        if solid:
            self.d.polygon([(b[0] * S, b[1] * S)] + [(x * S, y * S) for x, y in p], fill=color)
        else:
            for q in p:
                self.line(b, q, width, color)

    def actor(self, x, y, label):
        self.d.ellipse([(x - 13) * S, (y - 48) * S, (x + 13) * S, (y - 22) * S], outline=INK, width=3 * S)
        for a, b in (((x, y - 22), (x, y + 14)), ((x - 24, y - 8), (x + 24, y - 8)), ((x, y + 14), (x - 20, y + 42)), ((x, y + 14), (x + 20, y + 42))):
            self.line(a, b, 3, INK)
        lines = label.count("\n")
        self.text(x, y + 62 + 12 * lines, label, 19, True)


def use_case():
    rows, step, top = 17, 86, 112
    c = Canvas(1240, top + rows * step + 30)
    left, right, rx, ry = 410, 872, 152, 37
    y = lambda r: top + (r - 1) * step
    base = {
        1: "Đăng nhập bằng\nGoogle, GitHub", 2: "Liên kết tài khoản\nGoogle, GitHub", 3: "Hỏi trợ lý AI\nvề dự án",
        4: "Trò chuyện dự án,\ntrò chuyện nhóm", 5: "Dùng chung tệp", 6: "Họp trực tuyến", 7: "Xem lại bản ghi,\ntóm tắt cuộc họp",
        8: "Xem lịch họp", 9: "Xem Burndown,\nVelocity, Workload", 10: "Nộp kết quả\ncông việc", 11: "Quản lý tài liệu\ncho trợ lý AI",
        12: "Nghiệm thu\ncông việc", 13: "Chọn người\nnhận việc", 14: "Mời thành viên\nqua email", 15: "Duyệt trọng số\nthích ứng",
        16: "Cấu hình\nmô hình AI", 17: "Quản lý tài khoản\nngười dùng"}
    extra = [(3, 48, "Tìm đoạn tài liệu\nliên quan", "extend"), (3, 134, "Xác nhận thao tác\ndo AI đề xuất", "extend"),
             (6, 48, "Chia sẻ màn hình,\nphụ đề trực tiếp", "extend"), (6, 134, "Ghi hình\ncuộc họp", "extend"),
             (13, 0, "Nhận gợi ý kèm\nđiểm từng ứng viên", "extend"), (15, 0, "Kiểm định đề xuất\ntrên dữ liệu mới", "include")]
    c.d.rounded_rectangle([236 * S, 22 * S, 1044 * S, (y(rows) + 54) * S], radius=14 * S, outline=ACCENT, width=3 * S)
    c.text(636, 44, "Hệ thống TaskPilot – các chức năng của Đồ án 2", 24, True, ACCENT)
    guest, member, manager, admin = (100, y(1) + 8), (100, y(6)), (100, y(12) + 20), (100, y(16))
    for who, cases in ((guest, (1,)), (member, range(2, 11)), (manager, range(11, 15)), (admin, range(15, 18))):
        for r in cases:
            c.line((who[0] + 30, who[1] - 8), (left - rx, y(r)))
    for who, cases, py in (("Google,\nGitHub", (1, 2), y(1) + 5), ("Mô hình\nngôn ngữ", (3,), y(3) + 8), ("LiveKit\nCloud", (6,), y(6) + 10)):
        for r in cases:
            c.line((1130 - 30, py - 8), (left + rx, y(r)))
        c.actor(1130, py, who)
    for r, dy, _, kind in extra:
        a, b = (left + rx * 0.93, y(r) + (12 if dy else 0)), (right - rx, y(r) + dy)
        if dy == 0:
            a = (left + rx, y(r))
        c.arrow(*((a, b) if kind == "include" else (b, a)), dashed=True, solid=False)
        c.text((a[0] + b[0]) / 2 + (6 if dy else 0), (a[1] + b[1]) / 2 + (0 if dy else -13), f"«{kind}»", 19, box=bool(dy))
    for r, label in base.items():
        c.d.ellipse([(left - rx) * S, (y(r) - ry) * S, (left + rx) * S, (y(r) + ry) * S], fill=FILL, outline=ACCENT, width=2 * S)
        c.text(left, y(r), label, 22)
    for r, dy, label, _ in extra:
        yy = y(r) + dy
        c.d.ellipse([(right - rx) * S, (yy - ry) * S, (right + rx) * S, (yy + ry) * S], fill=FILL, outline=ACCENT, width=2 * S)
        c.text(right, yy, label, 22)
    for who, label in ((guest, "Khách"), (member, "Thành viên\ndự án"), (manager, "Quản lý\ndự án"), (admin, "Quản trị\nviên")):
        c.actor(*who, label)
    tip = member[1] + 108
    c.line((manager[0], manager[1] - 52), (member[0], tip + 16))
    c.d.polygon([(member[0] * S, tip * S), ((member[0] - 11) * S, (tip + 18) * S), ((member[0] + 11) * S, (tip + 18) * S)],
                fill="white", outline=INK, width=2 * S)
    c.image.save(OUT / "ch3_usecase.png")


def meeting_models():
    c = Canvas(1020, 372)
    people = ("An", "Bình", "Chi")
    for k, (name, note) in enumerate((("Mesh", "Mỗi máy gửi 2, nhận 2 luồng"), ("MCU", "Mỗi máy gửi 1, nhận 1 luồng đã trộn"),
                                      ("SFU", "Mỗi máy gửi 1, nhận 2 luồng"))):
        x0 = 12 + 336 * k
        c.d.rounded_rectangle([x0 * S, 10 * S, (x0 + 324) * S, 362 * S], radius=10 * S, outline="#94a3b8", fill="#f8fafc", width=2 * S)
        c.text(x0 + 162, 34, name, 21, True)
        cx, cy = x0 + 162, 186
        spots = [(cx, 90), (cx - 108, 274), (cx + 108, 274)]
        if name == "Mesh":
            for i in range(3):
                for j in range(3):
                    if i != j:
                        a, b = spots[i], spots[j]
                        ang = math.atan2(b[1] - a[1], b[0] - a[0])
                        ox, oy = 6 * math.sin(ang), -6 * math.cos(ang)
                        c.arrow((a[0] + 31 * math.cos(ang) + ox, a[1] + 31 * math.sin(ang) + oy),
                                (b[0] - 31 * math.cos(ang) + ox, b[1] - 31 * math.sin(ang) + oy), color="#2563eb")
        else:
            down = 1 if name == "MCU" else 2
            for p in spots:
                ang = math.atan2(cy - p[1], cx - p[0])
                sx, sy = math.sin(ang), -math.cos(ang)
                edge = min(56 / max(abs(math.cos(ang)), 1e-6), 29 / max(abs(math.sin(ang)), 1e-6)) + 3
                near, far = 31, math.dist(p, (cx, cy)) - edge
                total = down + 1
                for n in range(total):
                    off = (n - (total - 1) / 2) * 13
                    a = (p[0] + near * math.cos(ang) + off * sx, p[1] + near * math.sin(ang) + off * sy)
                    b = (p[0] + far * math.cos(ang) + off * sx, p[1] + far * math.sin(ang) + off * sy)
                    if n == 0:
                        c.arrow(a, b, color="#2563eb")
                    else:
                        c.arrow(b, a, color="#d97706" if name == "MCU" else "#16a34a")
            color = ("#fffbeb", "#d97706") if name == "MCU" else ("#f0fdf4", "#16a34a")
            c.d.rounded_rectangle([(cx - 56) * S, (cy - 29) * S, (cx + 56) * S, (cy + 29) * S], radius=6 * S, fill=color[0], outline=color[1], width=2 * S)
            c.text(cx, cy, "Máy chủ\n" + ("trộn hình" if name == "MCU" else "chuyển tiếp"), 17)
        for p, who in zip(spots, people):
            c.d.ellipse([(p[0] - 29) * S, (p[1] - 29) * S, (p[0] + 29) * S, (p[1] + 29) * S], fill="#fff7ed", outline="#f97316", width=2 * S)
            c.text(*p, who, 18, True)
        c.text(cx, 338, note, 17)
    c.image.save(OUT / "ch2_sfu.png")


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    use_case()
    meeting_models()
