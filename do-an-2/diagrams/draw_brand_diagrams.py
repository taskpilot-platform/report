#!/usr/bin/env python3
"""Dựng các sơ đồ kiến trúc kèm logo thương hiệu (300 DPI) cho Chương 3:

    python draw_brand_diagrams.py

Sinh ra:
  - diagrams/out/ch3_recording_storage.png (Hình 3.12, 15,5 cm)
  - diagrams/out/ch3_deploy.png            (Hình 3.14, 15,5 cm)
  - diagrams/out/ch3_observability.png     (Hình 3.15, 14,5 cm)
"""
from __future__ import annotations

import subprocess
import tempfile
from pathlib import Path

from PIL import Image, ImageChops

from draw_context import BROWSERS, load_inline_svg

HERE = Path(__file__).resolve().parent
OUT_DIR = HERE / "out"
TARGET_DPI = 300


def render_html_to_png(html: str, out_path: Path, target_width_cm: float, window_size: str = "1300,900", pad: int = 18) -> tuple[int, int]:
    browser = next((b for b in BROWSERS if Path(b).exists()), None)
    if not browser:
        raise FileNotFoundError("Không tìm thấy Microsoft Edge hoặc Google Chrome")

    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        html_path = tmp_dir / f"{out_path.stem}.html"
        raw_png = tmp_dir / "raw.png"
        profile_dir = tmp_dir / "edge_profile"
        profile_dir.mkdir()
        html_path.write_text(html, encoding="utf-8")

        cmd = [
            browser,
            "--headless=new",
            "--disable-gpu",
            "--no-sandbox",
            "--disable-extensions",
            "--hide-scrollbars",
            "--force-device-scale-factor=3",
            f"--window-size={window_size}",
            f"--user-data-dir={profile_dir}",
            f"--screenshot={raw_png}",
            html_path.as_uri(),
        ]
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
        if res.returncode != 0 or not raw_png.exists():
            raise RuntimeError(f"Edge render thất bại ({out_path.stem}):\n{res.stderr}\n{res.stdout}")

        with Image.open(raw_png) as im:
            rgb = im.convert("RGB")
            bg = Image.new("RGB", rgb.size, (255, 255, 255))
            bbox = ImageChops.difference(rgb, bg).getbbox()
            if not bbox:
                raise RuntimeError(f"Ảnh {out_path.stem} trống trắng")
            cropped = rgb.crop(bbox)
            canvas = Image.new("RGB", (cropped.width + 2 * pad, cropped.height + 2 * pad), (255, 255, 255))
            canvas.paste(cropped, (pad, pad))

            target_w = round(target_width_cm / 2.54 * TARGET_DPI)
            target_h = round(canvas.height * (target_w / canvas.width))
            final = canvas.resize((target_w, target_h), Image.Resampling.LANCZOS) if canvas.width > target_w else canvas
            out_path.parent.mkdir(parents=True, exist_ok=True)
            final.save(out_path, optimize=True, dpi=(TARGET_DPI, TARGET_DPI))
            return final.size


def lucide_svg(inner: str, color: str, cls: str = "brand-svg") -> str:
    return (
        f'<svg class="{cls}" viewBox="0 0 24 24" fill="none" stroke="{color}" '
        f'stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{inner}</svg>'
    )


def tile(slug_or_svg: str, is_raw_svg: bool = False, size: int = 40) -> str:
    svg = slug_or_svg if is_raw_svg else load_inline_svg(slug_or_svg, "brand-svg")
    return f'<div class="icon-tile" style="width:{size}px;height:{size}px">{svg}</div>'


BASE_CSS = """
  * { box-sizing: border-box; margin: 0; padding: 0; }
  html, body {
    background: #ffffff;
    font-family: "Segoe UI", "Inter", Arial, sans-serif;
    color: #0f172a;
    -webkit-font-smoothing: antialiased;
  }
  #canvas {
    position: relative;
    display: inline-block;
    padding: 20px 22px;
    background: #ffffff;
  }
  #connectors {
    position: absolute;
    inset: 0;
    pointer-events: none;
    z-index: 4;
  }
  .layer { position: relative; z-index: 2; }
  .icon-tile {
    border-radius: 10px;
    background: #ffffff;
    border: 1.2px solid rgba(15, 23, 42, 0.12);
    box-shadow: 0 1px 4px rgba(15, 23, 42, 0.06);
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 6px;
    flex-shrink: 0;
  }
  .brand-svg { width: 100%; height: 100%; display: block; }
  .card {
    border-radius: 13px;
    padding: 12px 14px;
    display: flex;
    flex-direction: column;
    align-items: center;
    text-align: center;
    gap: 6px;
    box-shadow: 0 2px 7px rgba(15, 23, 42, 0.04);
  }
  .tiles-row {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 7px;
  }
  .c-title { font-size: 14.5px; font-weight: 700; line-height: 1.22; }
  .c-sub { font-size: 12.2px; font-weight: 500; color: #334155; line-height: 1.28; }
  .t-person { background: #fffbf5; border: 1.9px solid #f97316; }
  .t-person .c-title { color: #7c2d12; }
  .t-app { background: #eff6ff; border: 1.9px solid #2563eb; }
  .t-app .c-title { color: #1e3a8a; }
  .t-be { background: #eef2ff; border: 1.9px solid #4f46e5; }
  .t-be .c-title { color: #312e81; }
  .t-data { background: #f0fdf7; border: 1.9px solid #059669; }
  .t-data .c-title { color: #064e3b; }
  .t-ext { background: #fff5f9; border: 1.9px solid #db2777; }
  .t-ext .c-title { color: #831843; }
  .t-warn { background: #fffbeb; border: 1.9px solid #d97706; }
  .t-warn .c-title { color: #78350f; }
  .t-proc { background: #f8fafc; border: 1.9px solid #64748b; }
  .t-proc .c-title { color: #0f172a; }
  .edge-pill {
    position: absolute;
    z-index: 5;
    transform: translate(-50%, -50%);
    font-size: 11.4px;
    font-weight: 700;
    color: #1e293b;
    background: #ffffff;
    border: 1.3px solid #94a3b8;
    border-radius: 999px;
    padding: 2.5px 9px;
    white-space: nowrap;
    box-shadow: 0 1px 3px rgba(15, 23, 42, 0.06);
  }
"""

JS_HELPERS = """
  const canvas = document.getElementById("canvas");
  const svg = document.getElementById("connectors");
  const ns = "http://www.w3.org/2000/svg";
  const cRect = canvas.getBoundingClientRect();
  svg.setAttribute("width", Math.ceil(cRect.width));
  svg.setAttribute("height", Math.ceil(cRect.height));
  svg.setAttribute("viewBox", `0 0 ${Math.ceil(cRect.width)} ${Math.ceil(cRect.height)}`);

  function R(id) {
    const r = document.getElementById(id).getBoundingClientRect();
    return {
      left: r.left - cRect.left, right: r.right - cRect.left,
      top: r.top - cRect.top, bottom: r.bottom - cRect.top,
      cx: r.left - cRect.left + r.width / 2, cy: r.top - cRect.top + r.height / 2,
    };
  }
  function arrow(d, dashed=false, color="#334155") {
    const p = document.createElementNS(ns, "path");
    p.setAttribute("d", d);
    p.setAttribute("fill", "none");
    p.setAttribute("stroke", color);
    p.setAttribute("stroke-width", "2");
    p.setAttribute("stroke-linecap", "round");
    p.setAttribute("stroke-linejoin", "round");
    if (dashed) p.setAttribute("stroke-dasharray", "6 4");
    p.setAttribute("marker-end", "url(#arr)");
    svg.appendChild(p);
  }
  function dot(x, y, color="#334155") {
    const c = document.createElementNS(ns, "circle");
    c.setAttribute("cx", x); c.setAttribute("cy", y); c.setAttribute("r", "3.2"); c.setAttribute("fill", color);
    svg.appendChild(c);
  }
  function pill(x, y, text) {
    const el = document.createElement("div");
    el.className = "edge-pill";
    el.style.left = `${x}px`; el.style.top = `${y}px`;
    el.textContent = text;
    canvas.appendChild(el);
  }
"""

SVG_DEFS = """
  <svg id="connectors" xmlns="http://www.w3.org/2000/svg">
    <defs>
      <marker id="arr" viewBox="0 0 10 10" refX="9" refY="5"
              markerWidth="7.5" markerHeight="7.5" orient="auto-start-reverse">
        <path d="M 0 1.1 L 9.6 5 L 0 8.9 z" fill="#334155" />
      </marker>
    </defs>
  </svg>
"""


def build_recording_storage() -> str:
    cam_icon = lucide_svg('<path d="m16 13 5.223 3.482a.5.5 0 0 0 .777-.416V7.87a.5.5 0 0 0-.752-.432L16 10.5"/><rect x="2" y="6" width="14" height="12" rx="2"/>', "#d97706")
    shield_icon = lucide_svg('<path d="M20 13c0 5-3.5 7.5-7.66 8.95a1 1 0 0 1-.67-.01C7.5 20.5 4 18 4 13V6a1 1 0 0 1 1-1c2 0 4.5-1.2 6.24-2.72a1.17 1.17 0 0 1 1.52 0C14.51 3.81 17 5 19 5a1 1 0 0 1 1 1z"/><path d="m9 12 2 2 4-4"/>', "#4f46e5")
    play_icon = lucide_svg('<circle cx="12" cy="12" r="10"/><polygon points="10 8 16 12 10 16 10 8" fill="#2563eb" stroke="#2563eb"/>', "#2563eb")

    return f"""<!DOCTYPE html><html lang="vi"><head><meta charset="utf-8" /><style>
    {BASE_CSS}
    .grid {{
      display: flex;
      align-items: center;
      gap: 48px;
      padding-bottom: 42px;
    }}
    .col-src {{ display: flex; flex-direction: column; gap: 18px; width: 170px; }}
    .node-b2 {{ width: 158px; }}
    .node-verify {{ width: 162px; }}
    .node-gd {{ width: 154px; }}
    .node-play {{ width: 166px; }}
    </style></head><body><div id="canvas">{SVG_DEFS}
    <div class="layer grid">
      <div class="col-src">
        <div class="card t-ext" id="n-lk">
          <div class="tiles-row">{tile("livekit")}</div>
          <div class="c-title">LiveKit Egress</div>
          <div class="c-sub">Ghi trên máy chủ</div>
        </div>
        <div class="card t-warn" id="n-mr">
          <div class="tiles-row">{tile(cam_icon, True)}</div>
          <div class="c-title">MediaRecorder</div>
          <div class="c-sub">Dự phòng khi<br/>Egress lỗi</div>
        </div>
      </div>

      <div class="card t-data node-b2" id="n-b2">
        <div class="tiles-row">{tile("backblaze")}</div>
        <div class="c-title">Backblaze B2</div>
        <div class="c-sub">Bản ghi mới<br/>(MP4 1080p)</div>
      </div>

      <div class="card t-be node-verify" id="n-ver" style="margin-left:34px">
        <div class="tiles-row">{tile(shield_icon, True)}</div>
        <div class="c-title">Lưu trữ</div>
        <div class="c-sub">Đối chiếu<br/>dung lượng, MD5</div>
      </div>

      <div class="card t-data node-gd" id="n-gd">
        <div class="tiles-row">{tile("googledrive")}</div>
        <div class="c-title">Google Drive</div>
        <div class="c-sub">Lưu trữ<br/>riêng tư</div>
      </div>

      <div class="card t-app node-play" id="n-play">
        <div class="tiles-row">{tile(play_icon, True)}</div>
        <div class="c-title">Cổng xem lại</div>
        <div class="c-sub">Kiểm tra quyền,<br/>HTTP Range</div>
      </div>
    </div>
    <script>
    (function () {{
      {JS_HELPERS}
      const lk = R("n-lk"), mr = R("n-mr"), b2 = R("n-b2"), ver = R("n-ver"), gd = R("n-gd"), play = R("n-play");
      const mid1 = (lk.right + b2.left) / 2;

      dot(lk.right, lk.cy, "#db2777");
      arrow(`M ${{lk.right}} ${{lk.cy}} L ${{mid1 - 8}} ${{lk.cy}} Q ${{mid1}} ${{lk.cy}} ${{mid1}} ${{lk.cy + 8}} L ${{mid1}} ${{b2.cy - 22}} Q ${{mid1}} ${{b2.cy - 14}} ${{mid1 + 8}} ${{b2.cy - 14}} L ${{b2.left - 1}} ${{b2.cy - 14}}`);

      dot(mr.right, mr.cy, "#d97706");
      arrow(`M ${{mr.right}} ${{mr.cy}} L ${{mid1 - 8}} ${{mr.cy}} Q ${{mid1}} ${{mr.cy}} ${{mid1}} ${{mr.cy - 8}} L ${{mid1}} ${{b2.cy + 22}} Q ${{mid1}} ${{b2.cy + 14}} ${{mid1 + 8}} ${{b2.cy + 14}} L ${{b2.left - 1}} ${{b2.cy + 14}}`);

      // B2 -> Lưu trữ (nhãn "sau 3 ngày")
      dot(b2.right, b2.cy, "#059669");
      arrow(`M ${{b2.right}} ${{b2.cy}} L ${{ver.left - 1}} ${{ver.cy}}`);
      pill((b2.right + ver.left) / 2, b2.cy, "sau 3 ngày");

      // Lưu trữ -> Google Drive -> Cổng xem lại
      dot(ver.right, ver.cy, "#4f46e5");
      arrow(`M ${{ver.right}} ${{ver.cy}} L ${{gd.left - 1}} ${{gd.cy}}`);
      dot(gd.right, gd.cy, "#059669");
      arrow(`M ${{gd.right}} ${{gd.cy}} L ${{play.left - 1}} ${{play.cy}}`);

      // Đường tắt dưới: B2 -> Cổng xem lại (xem ngay khi mới ghi xong)
      const by = Math.max(b2.bottom, ver.bottom, gd.bottom) + 28;
      dot(b2.cx, b2.bottom, "#059669");
      arrow(`M ${{b2.cx}} ${{b2.bottom}} L ${{b2.cx}} ${{by - 9}} Q ${{b2.cx}} ${{by}} ${{b2.cx + 9}} ${{by}} L ${{play.cx - 9}} ${{by}} Q ${{play.cx}} ${{by}} ${{play.cx}} ${{by - 9}} L ${{play.cx}} ${{play.bottom + 1}}`);
      pill((b2.cx + play.cx) / 2, by, "xem ngay bản ghi mới (≤ 3 ngày)");
    }})();
    </script></div></body></html>"""


def build_deploy() -> str:
    team_icon = lucide_svg('<path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M22 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/>', "#ea580c")
    browser_icon = lucide_svg('<rect width="20" height="14" x="2" y="3" rx="2"/><line x1="8" x2="16" y1="21" y2="21"/><line x1="12" x2="12" y1="17" y2="21"/>', "#ea580c")

    return f"""<!DOCTYPE html><html lang="vi"><head><meta charset="utf-8" /><style>
    {BASE_CSS}
    .rows {{
      display: flex;
      flex-direction: column;
      align-items: center;
      gap: 46px;
    }}
    .row {{
      display: flex;
      align-items: center;
      justify-content: center;
      gap: 64px;
      width: 100%;
    }}
    .w-sm {{ width: 205px; }}
    .w-md {{ width: 265px; }}
    .w-lg {{ width: 292px; }}
    .row-top {{ gap: 110px; }}
    .row-bottom {{ gap: 52px; margin-top: 34px; }}
    .row-bottom .card {{ width: 215px; }}
    </style></head><body><div id="canvas">{SVG_DEFS}
    <div class="layer rows">
      <!-- Hàng 1: Dev -> GitHub -->
      <div class="row row-top">
        <div class="card t-person w-sm" id="d-dev">
          <div class="tiles-row">{tile(team_icon, True)}</div>
          <div class="c-title">Nhóm phát triển</div>
          <div class="c-sub">Lập trình &amp; review code</div>
        </div>
        <div class="card t-proc w-md" id="d-gh">
          <div class="tiles-row">{tile("github")}</div>
          <div class="c-title">GitHub</div>
          <div class="c-sub">Hai kho mã nguồn (BE &amp; FE)</div>
        </div>
      </div>

      <!-- Hàng 2: CI Backend & CI Frontend -->
      <div class="row">
        <div class="card t-be w-lg" id="d-ci-be">
          <div class="tiles-row">{tile("githubactions", size=38)}{tile("docker", size=38)}</div>
          <div class="c-title">CI Backend</div>
          <div class="c-sub">Kiểm tra migration, test,<br/>dựng ảnh Docker</div>
        </div>
        <div class="card t-app w-lg" id="d-ci-fe">
          <div class="tiles-row">{tile("githubactions", size=38)}{tile("vitest", size=38)}</div>
          <div class="c-title">CI Frontend</div>
          <div class="c-sub">Chạy Vitest, ESLint,<br/>dựng bản phát hành</div>
        </div>
      </div>

      <!-- Hàng 3: HF Space & Netlify -->
      <div class="row">
        <div class="card t-be w-lg" id="d-hf">
          <div class="tiles-row">{tile("huggingface", size=38)}{tile("docker", size=38)}{tile("java", size=38)}{tile("prometheus", size=38)}</div>
          <div class="c-title">Hugging Face Space</div>
          <div class="c-sub">Docker cổng 7860 · Java 25<br/>&amp; Prometheus Agent</div>
        </div>
        <div class="card t-app w-lg" id="d-nl">
          <div class="tiles-row">{tile("netlify", size=38)}{tile("react", size=38)}</div>
          <div class="c-title">Netlify</div>
          <div class="c-sub">Tệp tĩnh React (SPA)</div>
        </div>
      </div>

      <!-- Hàng 4: Supabase, LiveKit Cloud, Trình duyệt người dùng -->
      <div class="row row-bottom">
        <div class="card t-data" id="d-sb">
          <div class="tiles-row">{tile("supabase", size=38)}{tile("postgresql", size=38)}</div>
          <div class="c-title">Supabase</div>
          <div class="c-sub">PostgreSQL, pgvector, Storage</div>
        </div>
        <div class="card t-ext" id="d-lk">
          <div class="tiles-row">{tile("livekit", size=38)}</div>
          <div class="c-title">LiveKit Cloud</div>
          <div class="c-sub">Phòng họp WebRTC &amp; Egress</div>
        </div>
        <div class="card t-person" id="d-user">
          <div class="tiles-row">{tile(browser_icon, True, size=38)}</div>
          <div class="c-title">Trình duyệt người dùng</div>
          <div class="c-sub">Web / Mobile responsive</div>
        </div>
      </div>
    </div>
    <script>
    (function () {{
      {JS_HELPERS}
      const dev = R("d-dev"), gh = R("d-gh"), cibe = R("d-ci-be"), cife = R("d-ci-fe");
      const hf = R("d-hf"), nl = R("d-nl"), sb = R("d-sb"), lk = R("d-lk"), usr = R("d-user");

      // Dev -> GitHub
      dot(dev.right, dev.cy, "#f97316");
      arrow(`M ${{dev.right}} ${{dev.cy}} L ${{gh.left - 1}} ${{gh.cy}}`);
      pill((dev.right + gh.left) / 2, dev.cy, "pull request");

      // GitHub -> CI BE / CI FE
      const gby = (gh.bottom + cibe.top) / 2;
      dot(gh.cx, gh.bottom);
      arrow(`M ${{gh.cx}} ${{gh.bottom}} L ${{gh.cx}} ${{gby - 7}} Q ${{gh.cx}} ${{gby}} ${{gh.cx - 7}} ${{gby}} L ${{cibe.cx + 7}} ${{gby}} Q ${{cibe.cx}} ${{gby}} ${{cibe.cx}} ${{gby + 7}} L ${{cibe.cx}} ${{cibe.top - 1}}`);
      arrow(`M ${{gh.cx}} ${{gh.bottom}} L ${{gh.cx}} ${{gby - 7}} Q ${{gh.cx}} ${{gby}} ${{gh.cx + 7}} ${{gby}} L ${{cife.cx - 7}} ${{gby}} Q ${{cife.cx}} ${{gby}} ${{cife.cx}} ${{gby + 7}} L ${{cife.cx}} ${{cife.top - 1}}`);

      // CI -> HF / Netlify
      dot(cibe.cx, cibe.bottom, "#4f46e5");
      arrow(`M ${{cibe.cx}} ${{cibe.bottom}} L ${{hf.cx}} ${{hf.top - 1}}`);
      pill(hf.cx, (cibe.bottom + hf.top) / 2, "nhánh main đạt");

      dot(cife.cx, cife.bottom, "#2563eb");
      arrow(`M ${{cife.cx}} ${{cife.bottom}} L ${{nl.cx}} ${{nl.top - 1}}`);
      pill(nl.cx, (cife.bottom + nl.top) / 2, "nhánh main đạt");

      // HF -> Supabase (thẳng đứng từ HF xuống Supabase)
      dot(sb.cx, hf.bottom, "#4f46e5");
      arrow(`M ${{sb.cx}} ${{hf.bottom}} L ${{sb.cx}} ${{sb.top - 1}}`);

      // HF -> LiveKit (rãnh trên)
      const yUpper = hf.bottom + 24;
      const hfLkX = hf.cx + 14;
      dot(hfLkX, hf.bottom, "#4f46e5");
      arrow(`M ${{hfLkX}} ${{hf.bottom}} L ${{hfLkX}} ${{yUpper - 7}} Q ${{hfLkX}} ${{yUpper}} ${{hfLkX + 7}} ${{yUpper}} L ${{lk.cx - 7}} ${{yUpper}} Q ${{lk.cx}} ${{yUpper}} ${{lk.cx}} ${{yUpper + 7}} L ${{lk.cx}} ${{lk.top - 1}}`);

      // User -> Netlify (tải web tĩnh, HTTPS)
      const usrNlX = usr.cx + 26;
      dot(usrNlX, usr.top, "#f97316");
      arrow(`M ${{usrNlX}} ${{usr.top}} L ${{usrNlX}} ${{nl.bottom + 1}}`);
      pill(usrNlX, (nl.bottom + usr.top) / 2 + 12, "HTTPS");

      // User -> LiveKit (WebRTC)
      dot(usr.left, usr.cy, "#f97316");
      arrow(`M ${{usr.left}} ${{usr.cy}} L ${{lk.right + 1}} ${{lk.cy}}`);
      pill((usr.left + lk.right) / 2, usr.cy, "WebRTC");

      // User -> HF Space (REST, SSE, WebSocket — rãnh dưới tách bạch hoàn toàn)
      const yLower = hf.bottom + 54;
      const usrHfX = usr.left + 38;
      const hfInX = hf.right - 22;
      dot(usrHfX, usr.top, "#f97316");
      arrow(`M ${{usrHfX}} ${{usr.top}} L ${{usrHfX}} ${{yLower + 7}} Q ${{usrHfX}} ${{yLower}} ${{usrHfX - 7}} ${{yLower}} L ${{hfInX + 7}} ${{yLower}} Q ${{hfInX}} ${{yLower}} ${{hfInX}} ${{yLower - 7}} L ${{hfInX}} ${{hf.bottom + 1}}`);
      pill((lk.right + usrHfX) / 2 - 4, yLower, "REST · SSE · WebSocket");
    }})();
    </script></div></body></html>"""


def build_observability() -> str:
    loki_icon = lucide_svg('<path d="M3 6h18"/><path d="M3 12h18"/><path d="M3 18h12"/>', "#d97706")
    tempo_icon = lucide_svg('<circle cx="18" cy="18" r="3"/><circle cx="6" cy="6" r="3"/><path d="M6 21V9a9 9 0 0 0 9 9"/>', "#7c3aed")

    return f"""<!DOCTYPE html><html lang="vi"><head><meta charset="utf-8" /><style>
    {BASE_CSS}
    .stack {{
      display: flex;
      flex-direction: column;
      align-items: center;
      gap: 48px;
      width: 680px;
    }}
    .box {{
      width: 100%;
      border-radius: 16px;
      padding: 15px 18px 18px;
      display: flex;
      flex-direction: column;
      gap: 14px;
    }}
    .box-hf {{ background: #f8faff; border: 2px solid #4f46e5; }}
    .box-gc {{ background: #fffbf5; border: 2px solid #f97316; }}
    .box-hdr {{
      display: flex;
      align-items: center;
      justify-content: center;
      gap: 9px;
      font-size: 15.5px;
      font-weight: 700;
      padding-bottom: 10px;
      border-bottom: 1.4px dashed rgba(15, 23, 42, 0.16);
    }}
    .box-hf .box-hdr {{ color: #312e81; }}
    .box-gc .box-hdr {{ color: #9a3412; }}
    .hdr-logo {{ width: 26px; height: 26px; display: flex; align-items: center; }}
    .row-hf {{
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 158px;
    }}
    .row-hf .card {{ flex: 1; }}
    .row-gc {{
      display: grid;
      grid-template-columns: repeat(3, 1fr);
      gap: 16px;
    }}
    .card-dash {{ width: 320px; }}
    </style></head><body><div id="canvas">{SVG_DEFS}
    <div class="layer stack">
      <div class="box box-hf" id="o-hf">
        <div class="box-hdr">
          <span class="hdr-logo">{load_inline_svg("huggingface", "brand-svg")}</span>
          <span>Một container trên Hugging Face Space</span>
        </div>
        <div class="row-hf">
          <div class="card t-proc" id="o-pa">
            <div class="tiles-row">{tile("prometheus")}</div>
            <div class="c-title">Prometheus Agent</div>
            <div class="c-sub">Thu thập metric mỗi 60 giây</div>
          </div>
          <div class="card t-be" id="o-app">
            <div class="tiles-row">{tile("spring")}{tile("opentelemetry")}</div>
            <div class="c-title">Backend Spring Boot</div>
            <div class="c-sub">Micrometer, OpenTelemetry</div>
          </div>
        </div>
      </div>

      <div class="box box-gc" id="o-gc">
        <div class="box-hdr">
          <span class="hdr-logo">{load_inline_svg("grafana", "brand-svg")}</span>
          <span>Grafana Cloud</span>
        </div>
        <div class="row-gc">
          <div class="card t-data" id="o-m">
            <div class="tiles-row">{tile("prometheus", size=38)}</div>
            <div class="c-title">Prometheus</div>
            <div class="c-sub">Metric (chỉ số)</div>
          </div>
          <div class="card t-warn" id="o-l">
            <div class="tiles-row">{tile(loki_icon, True, size=38)}</div>
            <div class="c-title">Loki</div>
            <div class="c-sub">Log (nhật ký)</div>
          </div>
          <div class="card t-be" id="o-t">
            <div class="tiles-row">{tile(tempo_icon, True, size=38)}</div>
            <div class="c-title">Tempo</div>
            <div class="c-sub">Trace (vết xử lý)</div>
          </div>
        </div>
      </div>

      <div class="card t-app card-dash" id="o-dash">
        <div class="tiles-row">{tile("grafana", size=40)}</div>
        <div class="c-title">Bảng theo dõi Grafana</div>
        <div class="c-sub">Biểu đồ giám sát thời gian thực &amp; cảnh báo</div>
      </div>
    </div>
    <script>
    (function () {{
      {JS_HELPERS}
      const hf = R("o-hf"), pa = R("o-pa"), app = R("o-app"), gc = R("o-gc"), dash = R("o-dash");

      // PA -> App (scrape /actuator/prometheus)
      dot(pa.right, pa.cy);
      arrow(`M ${{pa.right}} ${{pa.cy}} L ${{app.left - 1}} ${{app.cy}}`);
      pill((pa.right + app.left) / 2, pa.cy, "/actuator/prometheus");

      // HF -> Grafana Cloud
      dot(hf.cx, hf.bottom, "#4f46e5");
      arrow(`M ${{hf.cx}} ${{hf.bottom}} L ${{gc.cx}} ${{gc.top - 1}}`);
      pill(hf.cx, (hf.bottom + gc.top) / 2, "metric: remote write 60s · log & trace: OTLP");

      // Grafana Cloud -> Dashboard
      dot(gc.cx, gc.bottom, "#f97316");
      arrow(`M ${{gc.cx}} ${{gc.bottom}} L ${{dash.cx}} ${{dash.top - 1}}`);
    }})();
    </script></div></body></html>"""


def main() -> int:
    import sys
    only = set(sys.argv[1:])
    jobs = [
        ("ch3_recording_storage", build_recording_storage(), 15.5, "1300,620"),
        ("ch3_deploy", build_deploy(), 15.5, "1300,980"),
        ("ch3_observability", build_observability(), 14.5, "1000,820"),
    ]
    for name, html, width_cm, win in jobs:
        if only and name not in only:
            continue
        out = OUT_DIR / f"{name}.png"
        w, h = render_html_to_png(html, out, target_width_cm=width_cm, window_size=win)
        print(f"Đã xuất {out.name:28s} {w} x {h} px ({TARGET_DPI} DPI @ {width_cm} cm)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
