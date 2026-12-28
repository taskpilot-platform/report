#!/usr/bin/env python3
"""Biểu đồ Chương 5: OGD phụ thuộc tốc độ học ra sao, so với tìm kiếm lưới.

Số liệu đọc thẳng từ evidence/ket-qua-mo-phong.txt nên hình luôn khớp với kết quả mô phỏng.
"""
import math
import re
from pathlib import Path

from draw import Canvas, OUT, S

SRC = OUT.parents[1] / "evidence" / "ket-qua-mo-phong.txt"
INK, MUTED, GRID = "#191919", "#666666", "#e4e4e4"
SERIES = [("OGD học ba trọng số", "OGD 3 trong so", "#257de0"), ("OGD chỉ học α", "OGD chi alpha", "#f47230")]
PANELS = [("Giong", "Giống trọng số gốc"), ("Hoi khac", "Hơi khác trọng số gốc"),
          ("Rat khac", "Rất khác trọng số gốc"), ("Coi trong", "Coi trọng kết quả trước đây")]
N = 20


def load():
    out, cur = {}, None
    for line in SRC.read_text(encoding="utf-8").splitlines():
        m = re.match(r"(.+?)\s+n=\s*(\d+) \| goc\s+([\d.]+).*?\| luoi\s+([\d.]+)", line)
        if m:
            cur = {"luoi": float(m[4])} if int(m[2]) == N else None
            if cur is not None:
                out[m[1]] = cur
        elif cur is not None:
            for _, key, _ in SERIES:
                if key in line:
                    cur[key] = [(float(a), float(b)) for a, b in re.findall(r"eta ([\d.]+):\s+([\d.]+)", line)]
    return out


def vn(x, digits=None):
    return (f"{x:.{digits}f}" if digits is not None else f"{x:g}").replace(".", ",")


def left(c, x, y, value, size, bold=False, color=INK):
    c.d.text((x * S, y * S), value, font=c.font(size, bold), fill=color, anchor="lm")


def main():
    data = load()
    c = Canvas(1100, 716)
    # chú giải
    x = 84
    for name, _, color in SERIES:
        c.line((x, 22), (x + 34, 22), 3, color)
        c.d.ellipse([(x + 12) * S, 17 * S, (x + 22) * S, 27 * S], fill=color)
        left(c, x + 44, 22, name, 20)
        x += 44 + c.font(20).getlength(name) / S + 42
    c.line((x, 22), (x + 34, 22), 2, MUTED, dashed=True)
    left(c, x + 44, 22, "Tìm kiếm lưới (không có tốc độ học)", 20)

    pw, ph, x0s, y0s = 430, 226, (84, 648), (92, 412)
    for i, (key, title) in enumerate(PANELS):
        d = next(v for k, v in data.items() if k.startswith(key))
        x0, y0 = x0s[i % 2], y0s[i // 2]
        rates = [a for a, _ in d[SERIES[0][1]]]
        px = lambda a, x0=x0, rates=rates: x0 + 22 + (pw - 44) * rates.index(a) / (len(rates) - 1)
        py = lambda v, y0=y0: y0 + ph * (100 - v) / 50
        left(c, x0, y0 - 24, title, 21, True)
        for v in range(50, 101, 10):
            c.d.line([x0 * S, py(v) * S, (x0 + pw) * S, py(v) * S], fill=GRID, width=S)
            c.d.text(((x0 - 10) * S, py(v) * S), f"{v}%", font=c.font(18), fill=MUTED, anchor="rm")
        for a in rates:
            c.text(px(a), y0 + ph + 17, vn(a), 18, color=MUTED)
        c.line((x0, py(d["luoi"])), (x0 + pw, py(d["luoi"])), 2, MUTED, dashed=True)
        for _, skey, color in SERIES:
            pts = [(px(a), py(v)) for a, v in d[skey]]
            c.d.line([(p[0] * S, p[1] * S) for p in pts], fill=color, width=3 * S, joint="curve")
            for p in pts:
                c.d.ellipse([(p[0] - 6.5) * S, (p[1] - 6.5) * S, (p[0] + 6.5) * S, (p[1] + 6.5) * S], fill="white")
                c.d.ellipse([(p[0] - 4.5) * S, (p[1] - 4.5) * S, (p[0] + 4.5) * S, (p[1] + 4.5) * S], fill=color)
        d["at"] = (px, py)
    # nhãn trực tiếp: điểm cao nhất của mỗi đường và giá trị của lưới; vị trí chọn để không đè lên đường
    offsets = {("Hoi khac", 0): (40, -11), ("Hoi khac", 1): (0, -17), ("Rat khac", 0): (0, -18), ("Rat khac", 1): (0, -17),
               ("Coi trong", 0): (0, -18), ("Coi trong", 1): (0, -18)}
    grid_at = {"Giong": (0.3, -14), "Hoi khac": (0.003, -15), "Rat khac": (0.003, -15), "Coi trong": (0.003, -15)}
    for i, (key, _) in enumerate(PANELS):
        d = next(v for k, v in data.items() if k.startswith(key))
        px, py = d["at"]
        for j, (_, skey, _) in enumerate(SERIES):
            off = offsets.get((key, j))
            if off is None:
                continue
            a, v = max(d[skey], key=lambda t: t[1])
            c.text(px(a) + off[0], py(v) + off[1], vn(v, 1), 19, True, box=True)
        a, dy = grid_at[key]
        c.text(px(a) + 34, py(d["luoi"]) + dy, "Lưới " + vn(d["luoi"], 1), 19, color=MUTED, box=key == "Giong")
    c.text(550, 700, "Tốc độ học (thang log). Kết quả mô phỏng, mỗi lần học từ 20 quyết định.", 19, color=MUTED)
    c.image.save(OUT / "ch5_ogd.png")
    print({k: v["luoi"] for k, v in data.items()})


main()
