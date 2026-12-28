"""Cắt và ghép ảnh chụp màn hình cho báo cáo: python -X utf8 diagrams/shots.py
Ảnh gốc nằm trong img/raw, ảnh đưa vào báo cáo nằm trong img."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

IMG = Path(__file__).resolve().parent.parent / "img"
RAW = IMG / "raw"
LINE = (203, 213, 225)


def crop(name, box=None):
    im = Image.open(RAW / f"{name}.png").convert("RGB")
    return im.crop(box) if box else im


def save(im, name, width=1500, border=True):
    if im.width > width:
        im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    if border:
        ImageDraw.Draw(im).rectangle((0, 0, im.width - 1, im.height - 1), outline=LINE, width=2)
    im.save(IMG / f"{name}.png", optimize=True)
    print(f"{name}: {im.size}")


def row(parts, labels, height, gap=36):
    """Ghép các ảnh thành một hàng cùng chiều cao, ghi (a), (b) ở dưới."""
    font = ImageFont.truetype("C:/Windows/Fonts/times.ttf", 30)
    parts = [p.resize((round(p.width * height / p.height), height), Image.LANCZOS) for p in parts]
    sheet = Image.new("RGB", (sum(p.width for p in parts) + gap * (len(parts) - 1), height + 52), "white")
    draw, x = ImageDraw.Draw(sheet), 0
    for part, label in zip(parts, labels):
        sheet.paste(part, (x, 0))
        draw.rectangle((x, 0, x + part.width - 1, height - 1), outline=LINE, width=2)
        draw.text((x + part.width / 2, height + 26), label, fill="black", font=font, anchor="mm")
        x += part.width + gap
    return sheet


def blur(im, box):
    im.paste(im.crop(box).filter(ImageFilter.GaussianBlur(9)), box[:2])


save(crop("copilot-confirm", (980, 736, 1712, 922)), "ch4_confirm")
save(crop("uat_6_ooad_search_results", (284, 220, 1280, 950)), "ch4_rag_search")
save(crop("teamchat", (446, 46, 1956, 1204)), "ch4_chat")
save(crop("calendar", (440, 46, 1956, 1110)), "ch4_calendar")

room = crop("25_project_meeting_live_screenshare_recording")
blur(room, (552, 280, 667, 618))     # tab trình duyệt trong màn hình được chia sẻ
blur(room, (884, 338, 931, 492))
blur(room, (552, 619, 1292, 642))
save(room.crop((340, 118, 1504, 930)), "ch4_meeting")

save(row([crop("login"), crop("profile-security", (1450, 186, 1946, 612))], ["(a) Trang đăng nhập", "(b) Liên kết tài khoản trong hồ sơ"], 700), "ch4_login", 1700, False)
save(crop("task-accept", (546, 122, 1420, 1108)), "ch4_accept", 1300)
save(crop("an-burndown", (0, 0, 1248, 690)), "ch4_burndown")
save(crop("an-velocity", (0, 0, 1248, 654)), "ch4_velocity")
save(crop("02-proposal-weights-metrics", (290, 108, 912, 455)), "ch4_proposal")

before = crop("03-recommendation-before-activation", (290, 58, 912, 514))
after = Image.new("RGB", (622, 506), "white")
after.paste(crop("05-recommendation-after-activation", (290, 54, 912, 560)))
before_full = Image.new("RGB", (622, 506), "white")
before_full.paste(before)
save(row([before_full, after], ["(a) Trước khi kích hoạt", "(b) Sau khi kích hoạt"], 760), "ch5_recommend", 2000, False)
