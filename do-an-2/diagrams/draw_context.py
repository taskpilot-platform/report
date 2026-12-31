#!/usr/bin/env python3
"""Dựng sơ đồ bối cảnh hệ thống (Hình 3.2) kèm logo thương hiệu chính thức.

    python draw_context.py

Dùng bộ SVG cục bộ trong diagrams/icons/ (không cần Internet khi render),
chạy Microsoft Edge headless ở scale 3x rồi cắt viền trắng gọn bằng Pillow.
"""
from __future__ import annotations

import re
import subprocess
import tempfile
from pathlib import Path

from PIL import Image, ImageChops

HERE = Path(__file__).resolve().parent
ICONS_DIR = HERE / "icons"
OUT_PATH = HERE / "out" / "ch3_context.png"

BROWSERS = [
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
]


def load_inline_svg(slug: str, css_class: str = "brand-svg") -> str:
    """Đọc file SVG và đặt tiền tố namespace cho mọi id để tránh xung đột khi inline."""
    raw = (ICONS_DIR / f"{slug}.svg").read_text(encoding="utf-8").strip()
    # Bỏ khai báo XML / comment nếu có
    raw = re.sub(r"<\?xml[^>]*\?>", "", raw).strip()
    raw = re.sub(r"<!--.*?-->", "", raw, flags=re.S).strip()

    # Thu thập mọi id nội bộ trong SVG
    ids = set(re.findall(r'\bid="([^"]+)"', raw))
    ids.update(re.findall(r"\bid='([^']+)'", raw))
    # Sắp xếp dài trước để tránh thay thế tiền tố con
    for old_id in sorted(ids, key=len, reverse=True):
        new_id = f"{slug}_{old_id}"
        raw = raw.replace(f'id="{old_id}"', f'id="{new_id}"')
        raw = raw.replace(f"id='{old_id}'", f"id='{new_id}'")
        raw = raw.replace(f"url(#{old_id})", f"url(#{new_id})")
        raw = raw.replace(f'href="#{old_id}"', f'href="#{new_id}"')
        raw = raw.replace(f"href='#{old_id}'", f"href='#{new_id}'")
        raw = raw.replace(f'xlink:href="#{old_id}"', f'xlink:href="#{new_id}"')
        raw = raw.replace(f"xlink:href='#{old_id}'", f"xlink:href='#{new_id}'")

    # Chuẩn hóa kích thước thẻ <svg> ngoài cùng để vừa gọn khung icon
    match = re.match(r"<svg\b([^>]*)>", raw)
    if not match:
        raise ValueError(f"Không tìm thấy thẻ <svg> hợp lệ trong {slug}.svg")
    attrs = match.group(1)
    # Gỡ width/height/class cố định ở thẻ gốc để CSS kiểm soát đồng đều
    attrs = re.sub(r'\s(?:width|height|class)="[^"]*"', "", attrs)
    attrs = re.sub(r"\s(?:width|height|class)='[^']*'", "", attrs)
    if "preserveAspectRatio=" not in attrs:
        attrs += ' preserveAspectRatio="xMidYMid meet"'
    new_open = f'<svg{attrs} class="{css_class}" role="img" aria-label="{slug}">'
    return new_open + raw[match.end():]


def icon_tile(slug: str, label: str = "") -> str:
    svg = load_inline_svg(slug, "brand-svg")
    if label:
        return (
            f'<div class="tile-wrap">'
            f'  <div class="icon-tile">{svg}</div>'
            f'  <span class="tile-label">{label}</span>'
            f'</div>'
        )
    return f'<div class="icon-tile" title="{slug}">{svg}</div>'


def service_card(
    card_id: str,
    theme: str,
    icons: list[str],
    title: str,
    subtitle: str,
) -> str:
    tiles = "".join(icon_tile(slug) for slug in icons)
    return (
        f'<div class="svc-card svc-{theme}" id="{card_id}">'
        f'  <div class="svc-icons">{tiles}</div>'
        f'  <div class="svc-text">'
        f'    <div class="svc-title">{title}</div>'
        f'    <div class="svc-sub">{subtitle}</div>'
        f'  </div>'
        f'</div>'
    )


def build_html() -> str:
    taskpilot_logo = load_inline_svg("taskpilot", "tp-logo")
    react_tile = icon_tile("react", "React")
    netlify_tile = icon_tile("netlify", "Netlify")
    spring_tile = icon_tile("spring", "Spring Boot")
    hf_tile = icon_tile("huggingface", "HF Space")

    user_svg = (
        '<svg class="actor-svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
        'stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">'
        '<path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/>'
        '<circle cx="9" cy="7" r="4"/>'
        '<path d="M22 21v-2a4 4 0 0 0-3-3.87"/>'
        '<path d="M16 3.13a4 4 0 0 1 0 7.75"/>'
        '</svg>'
    )

    data_cards = "\n".join([
        service_card(
            "svc-supabase", "data",
            ["supabase", "postgresql"],
            "Supabase",
            "PostgreSQL, pgvector, Storage",
        ),
        service_card(
            "svc-recordings", "data",
            ["backblaze", "googledrive"],
            "Bản ghi cuộc họp",
            "Backblaze B2, Google Drive",
        ),
    ])

    cloud_cards = "\n".join([
        service_card(
            "svc-llm", "ext",
            ["groq", "gemini", "openrouter"],
            "LLM và embedding",
            "Groq, Gemini, OpenRouter",
        ),
        service_card(
            "svc-livekit", "ext",
            ["livekit"],
            "Họp video, ghi hình",
            "LiveKit Cloud",
        ),
        service_card(
            "svc-oauth", "ext",
            ["google", "github"],
            "Đăng nhập OAuth2",
            "Google, GitHub",
        ),
        service_card(
            "svc-notify", "ext",
            ["brevo", "onesignal"],
            "Email, thông báo đẩy",
            "Brevo, OneSignal",
        ),
        service_card(
            "svc-grafana", "ext",
            ["grafana"],
            "Giám sát vận hành",
            "Grafana Cloud (metric, log, trace)",
        ),
    ])

    return f"""<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="utf-8" />
<style>
  * {{
    box-sizing: border-box;
    margin: 0;
    padding: 0;
  }}
  html, body {{
    background: #ffffff;
    font-family: "Segoe UI", "Inter", Arial, sans-serif;
    color: #0f172a;
    -webkit-font-smoothing: antialiased;
  }}
  #canvas {{
    position: relative;
    display: inline-flex;
    align-items: center;
    gap: 96px;
    padding: 34px 38px;
    background: #ffffff;
  }}
  #connectors {{
    position: absolute;
    inset: 0;
    width: 100%;
    height: 100%;
    pointer-events: none;
    z-index: 3;
  }}
  .col-actor, .col-system, .col-external {{
    position: relative;
    z-index: 2;
  }}

  /* --- Cột trái: Người dùng --- */
  .actor-card {{
    width: 218px;
    padding: 22px 18px 20px;
    background: #fffbf5;
    border: 1.8px solid #f97316;
    border-radius: 16px;
    box-shadow: 0 4px 14px rgba(249, 115, 22, 0.08);
    display: flex;
    flex-direction: column;
    align-items: center;
    text-align: center;
    gap: 10px;
  }}
  .actor-badge {{
    width: 58px;
    height: 58px;
    border-radius: 50%;
    background: #ffedd5;
    border: 1.5px solid #fdba74;
    display: flex;
    align-items: center;
    justify-content: center;
    color: #ea580c;
  }}
  .actor-svg {{
    width: 30px;
    height: 30px;
  }}
  .actor-title {{
    font-size: 16px;
    font-weight: 700;
    color: #7c2d12;
    letter-spacing: -0.01em;
  }}
  .actor-roles {{
    display: flex;
    flex-wrap: wrap;
    justify-content: center;
    gap: 6px;
    margin-top: 2px;
  }}
  .role-pill {{
    font-size: 12.2px;
    font-weight: 500;
    color: #9a3412;
    background: #ffffff;
    border: 1px solid #fed7aa;
    border-radius: 999px;
    padding: 3px 9px;
    line-height: 1.3;
  }}

  /* --- Cột giữa: Hệ thống TaskPilot --- */
  .system-box {{
    width: 304px;
    padding: 18px 18px 20px;
    background: #f8faff;
    border: 2px solid #3b82f6;
    border-radius: 18px;
    box-shadow: 0 8px 24px rgba(37, 99, 235, 0.08);
    display: flex;
    flex-direction: column;
    align-items: stretch;
  }}
  .system-header {{
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 10px;
    padding-bottom: 14px;
    margin-bottom: 14px;
    border-bottom: 1px dashed #bfdbfe;
  }}
  .tp-logo {{
    width: 28px;
    height: 28px;
    flex-shrink: 0;
  }}
  .system-title {{
    font-size: 16.5px;
    font-weight: 700;
    color: #1e3a8a;
    letter-spacing: -0.01em;
  }}

  .layer-card {{
    border-radius: 13px;
    padding: 15px 14px 14px;
    display: flex;
    flex-direction: column;
    align-items: center;
    text-align: center;
    gap: 10px;
    background: #ffffff;
    box-shadow: 0 2px 8px rgba(15, 23, 42, 0.04);
  }}
  .layer-fe {{
    background: #eff6ff;
    border: 1.6px solid #2563eb;
  }}
  .layer-be {{
    background: #eef2ff;
    border: 1.6px solid #4f46e5;
  }}
  .layer-tiles {{
    display: flex;
    align-items: flex-start;
    justify-content: center;
    gap: 14px;
  }}
  .tile-wrap {{
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 4px;
  }}
  .tile-label {{
    font-size: 11px;
    font-weight: 600;
    color: #475569;
    line-height: 1.1;
  }}
  .icon-tile {{
    width: 44px;
    height: 44px;
    border-radius: 11px;
    background: #ffffff;
    border: 1px solid rgba(15, 23, 42, 0.10);
    box-shadow: 0 1px 4px rgba(15, 23, 42, 0.06);
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 7px;
    flex-shrink: 0;
  }}
  .brand-svg {{
    width: 100%;
    height: 100%;
    display: block;
  }}
  .layer-title {{
    font-size: 14.5px;
    font-weight: 700;
    color: #0f172a;
    line-height: 1.25;
  }}
  .layer-fe .layer-title {{ color: #1e3a8a; }}
  .layer-be .layer-title {{ color: #312e81; }}
  .layer-sub {{
    font-size: 12.5px;
    font-weight: 500;
    color: #475569;
    margin-top: 2px;
  }}

  .internal-link {{
    display: flex;
    flex-direction: column;
    align-items: center;
    padding: 7px 0;
    gap: 0;
  }}
  .internal-line {{
    width: 2px;
    height: 12px;
    background: #475569;
  }}
  .internal-pill {{
    font-size: 11.8px;
    font-weight: 600;
    color: #334155;
    background: #ffffff;
    border: 1px solid #cbd5e1;
    border-radius: 999px;
    padding: 3px 11px;
    box-shadow: 0 1px 3px rgba(15, 23, 42, 0.04);
    white-space: nowrap;
  }}
  .internal-arrow {{
    width: 0;
    height: 0;
    border-left: 5px solid transparent;
    border-right: 5px solid transparent;
    border-top: 7px solid #475569;
  }}

  /* --- Cột phải: Các dịch vụ bên ngoài --- */
  .col-external {{
    display: flex;
    flex-direction: column;
    gap: 16px;
    width: 446px;
  }}
  .ext-group {{
    border-radius: 15px;
    padding: 13px 14px 14px;
    display: flex;
    flex-direction: column;
    gap: 9px;
  }}
  .group-data {{
    background: #f0fdf7;
    border: 1.5px dashed #10b981;
  }}
  .group-cloud {{
    background: #fff5f9;
    border: 1.5px dashed #ec4899;
  }}
  .group-heading {{
    font-size: 11.8px;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    padding-left: 4px;
  }}
  .group-data .group-heading {{ color: #047857; }}
  .group-cloud .group-heading {{ color: #be185d; }}

  .svc-card {{
    display: flex;
    align-items: center;
    gap: 13px;
    padding: 9px 14px 9px 11px;
    background: #ffffff;
    border-radius: 12px;
    box-shadow: 0 2px 6px rgba(15, 23, 42, 0.04);
  }}
  .svc-data {{
    border: 1.5px solid #059669;
  }}
  .svc-ext {{
    border: 1.5px solid #db2777;
  }}
  .svc-icons {{
    display: flex;
    align-items: center;
    gap: 6px;
    width: 132px;
    flex-shrink: 0;
  }}
  .svc-icons .icon-tile {{
    width: 40px;
    height: 40px;
    border-radius: 10px;
    padding: 6px;
  }}
  .svc-text {{
    min-width: 0;
    flex: 1;
  }}
  .svc-title {{
    font-size: 14px;
    font-weight: 700;
    line-height: 1.25;
  }}
  .svc-data .svc-title {{ color: #064e3b; }}
  .svc-ext .svc-title {{ color: #831843; }}
  .svc-sub {{
    font-size: 12.2px;
    font-weight: 500;
    color: #475569;
    margin-top: 2px;
    line-height: 1.28;
  }}
</style>
</head>
<body>
<div id="canvas">
  <svg id="connectors" xmlns="http://www.w3.org/2000/svg">
    <defs>
      <marker id="arrow-slate" viewBox="0 0 10 10" refX="9" refY="5"
              markerWidth="7" markerHeight="7" orient="auto-start-reverse">
        <path d="M 0 1.2 L 9.5 5 L 0 8.8 z" fill="#475569" />
      </marker>
    </defs>
  </svg>

  <!-- Người dùng -->
  <div class="col-actor">
    <div class="actor-card" id="actor-users">
      <div class="actor-badge">{user_svg}</div>
      <div class="actor-title">Người dùng</div>
      <div class="actor-roles">
        <span class="role-pill">Khách</span>
        <span class="role-pill">Thành viên</span>
        <span class="role-pill">Quản lý dự án</span>
        <span class="role-pill">Quản trị viên</span>
      </div>
    </div>
  </div>

  <!-- Hệ thống TaskPilot -->
  <div class="col-system">
    <div class="system-box" id="system-taskpilot">
      <div class="system-header">
        {taskpilot_logo}
        <span class="system-title">Hệ thống TaskPilot</span>
      </div>

      <div class="layer-card layer-fe" id="layer-fe">
        <div class="layer-tiles">
          {react_tile}
          {netlify_tile}
        </div>
        <div>
          <div class="layer-title">Giao diện React</div>
          <div class="layer-sub">Netlify</div>
        </div>
      </div>

      <div class="internal-link">
        <div class="internal-line"></div>
        <div class="internal-pill">REST · SSE · WebSocket</div>
        <div class="internal-line"></div>
        <div class="internal-arrow"></div>
      </div>

      <div class="layer-card layer-be" id="layer-be">
        <div class="layer-tiles">
          {spring_tile}
          {hf_tile}
        </div>
        <div>
          <div class="layer-title">Backend Spring Boot</div>
          <div class="layer-sub">Hugging Face Space</div>
        </div>
      </div>
    </div>
  </div>

  <!-- Các dịch vụ bên ngoài -->
  <div class="col-external">
    <div class="ext-group group-data">
      <div class="group-heading">Lưu trữ &amp; Dữ liệu</div>
      {data_cards}
    </div>
    <div class="ext-group group-cloud">
      <div class="group-heading">Dịch vụ đám mây tích hợp</div>
      {cloud_cards}
    </div>
  </div>
</div>

<script>
(function () {{
  const canvas = document.getElementById("canvas");
  const svg = document.getElementById("connectors");
  const ns = "http://www.w3.org/2000/svg";
  const cRect = canvas.getBoundingClientRect();

  svg.setAttribute("width", Math.ceil(cRect.width));
  svg.setAttribute("height", Math.ceil(cRect.height));
  svg.setAttribute("viewBox", `0 0 ${{Math.ceil(cRect.width)}} ${{Math.ceil(cRect.height)}}`);

  function rect(id) {{
    const r = document.getElementById(id).getBoundingClientRect();
    return {{
      left: r.left - cRect.left,
      right: r.right - cRect.left,
      top: r.top - cRect.top,
      bottom: r.bottom - cRect.top,
      cy: r.top - cRect.top + r.height / 2,
    }};
  }}

  function orthoPath(x1, y1, x2, y2, midX, r = 10) {{
    if (Math.abs(y2 - y1) < 2) {{
      return `M ${{x1}} ${{y1}} L ${{x2}} ${{y2}}`;
    }}
    const dy = y2 > y1 ? 1 : -1;
    const rad = Math.min(r, Math.abs(y2 - y1) / 2, Math.abs(midX - x1), Math.abs(x2 - midX));
    return [
      `M ${{x1}} ${{y1}}`,
      `L ${{midX - rad}} ${{y1}}`,
      `Q ${{midX}} ${{y1}} ${{midX}} ${{y1 + dy * rad}}`,
      `L ${{midX}} ${{y2 - dy * rad}}`,
      `Q ${{midX}} ${{y2}} ${{midX + rad}} ${{y2}}`,
      `L ${{x2}} ${{y2}}`,
    ].join(" ");
  }}

  function addPath(d, color = "#475569") {{
    const p = document.createElementNS(ns, "path");
    p.setAttribute("d", d);
    p.setAttribute("fill", "none");
    p.setAttribute("stroke", color);
    p.setAttribute("stroke-width", "1.8");
    p.setAttribute("stroke-linecap", "round");
    p.setAttribute("stroke-linejoin", "round");
    p.setAttribute("marker-end", "url(#arrow-slate)");
    svg.appendChild(p);
  }}

  function addDot(x, y, color = "#475569") {{
    const c = document.createElementNS(ns, "circle");
    c.setAttribute("cx", x);
    c.setAttribute("cy", y);
    c.setAttribute("r", "3.2");
    c.setAttribute("fill", color);
    svg.appendChild(c);
  }}

  const actor = rect("actor-users");
  const sys = rect("system-taskpilot");

  // Người dùng -> Hệ thống TaskPilot
  addDot(actor.right, actor.cy, "#f97316");
  addPath(`M ${{actor.right}} ${{actor.cy}} L ${{sys.left - 1}} ${{actor.cy}}`);

  // Hệ thống TaskPilot -> 7 dịch vụ bên ngoài (đường trực giao xếp lớp không giao cắt)
  const targetIds = [
    "svc-supabase",
    "svc-recordings",
    "svc-llm",
    "svc-livekit",
    "svc-oauth",
    "svc-notify",
    "svc-grafana",
  ];
  const targets = targetIds.map((id) => ({{ id, ...rect(id) }}));
  const gapStart = sys.right;
  const gapEnd = Math.min(...targets.map((t) => t.left));
  const gapW = gapEnd - gapStart;

  // 7 cổng xuất cách đều bên cạnh phải hộp TaskPilot
  const topY = sys.top + 86;
  const botY = sys.bottom - 52;
  const stepY = (botY - topY) / (targets.length - 1);

  // Xếp vị trí nhánh dọc (midX) hình chữ V mở ra hai phía trên/dưới để không cắt nhau
  const trunkRatios = [0.20, 0.36, 0.52, 0.64, 0.52, 0.36, 0.20];

  targets.forEach((t, i) => {{
    const y1 = topY + i * stepY;
    const x1 = gapStart;
    const x2 = t.left - 1;
    const midX = gapStart + gapW * trunkRatios[i];
    const color = i < 2 ? "#059669" : "#db2777";
    addDot(x1, y1, color);
    const p = document.createElementNS(ns, "path");
    p.setAttribute("d", orthoPath(x1, y1, x2, t.cy, midX, 10));
    p.setAttribute("fill", "none");
    p.setAttribute("stroke", "#475569");
    p.setAttribute("stroke-width", "1.75");
    p.setAttribute("stroke-linecap", "round");
    p.setAttribute("stroke-linejoin", "round");
    p.setAttribute("marker-end", "url(#arrow-slate)");
    svg.appendChild(p);
  }});
}})();
</script>
</body>
</html>
"""


def crop_with_padding(img_path: Path, out_path: Path, pad: int = 28) -> tuple[int, int]:
    with Image.open(img_path) as im:
        rgb = im.convert("RGB")
        bg = Image.new("RGB", rgb.size, (255, 255, 255))
        diff = ImageChops.difference(rgb, bg)
        bbox = diff.getbbox()
        if not bbox:
            raise RuntimeError("Ảnh chụp từ trình duyệt trống trắng hoàn toàn")
        cropped = rgb.crop(bbox)
        canvas = Image.new(
            "RGB",
            (cropped.width + 2 * pad, cropped.height + 2 * pad),
            (255, 255, 255),
        )
        canvas.paste(cropped, (pad, pad))
        out_path.parent.mkdir(parents=True, exist_ok=True)
        canvas.save(out_path, optimize=True)
        return canvas.size


def main() -> int:
    browser = next((b for b in BROWSERS if Path(b).exists()), None)
    if not browser:
        raise FileNotFoundError("Không tìm thấy Microsoft Edge hoặc Google Chrome")

    html = build_html()
    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        html_path = tmp_dir / "ch3_context.html"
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
            "--window-size=1320,900",
            f"--user-data-dir={profile_dir}",
            f"--screenshot={raw_png}",
            html_path.as_uri(),
        ]
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
        if res.returncode != 0 or not raw_png.exists():
            raise RuntimeError(
                f"Edge render thất bại (code={res.returncode}):\n{res.stderr}\n{res.stdout}"
            )

        w, h = crop_with_padding(raw_png, OUT_PATH, pad=28)
        print(f"Đã xuất {OUT_PATH} ({w} x {h} px, scale 3x)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
