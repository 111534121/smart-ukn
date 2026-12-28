"""產生圖文選單圖片 line_assets/richmenu-student.jpg、richmenu-staff.jpg (2500×1686，兩排各 4 格)。

上方標題列、下方說明列沿用現有圖片，只重畫中間 8 格；格子位置跟 tools/setup_richmenu.py 的 quad_cell 共用。
改按鈕文字後重跑一次：python tools/build_richmenu.py (只產生圖片，不會連線到 LINE)
"""
import math
import os
import sys

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from setup_richmenu import ASSETS_DIR, FOOTER_TOP, HEADER_H, QUAD_W, QUAD_X, ROW_H, ROW_Y, W  # noqa: E402


def _font(bold):
    names = ("msjhbd.ttc", "NotoSansCJK-Bold.ttc") if bold else ("msjh.ttc", "NotoSansCJK-Regular.ttc")
    for folder in (r"C:\Windows\Fonts", "/usr/share/fonts/opentype/noto"):
        for name in names:
            if os.path.exists(os.path.join(folder, name)):
                return os.path.join(folder, name)
    sys.exit("找不到中文字型 (微軟正黑體或 Noto Sans CJK)")


GREEN, TEAL, ORANGE, BLUE, RED, PURPLE = "#1f7d57", "#288c93", "#d88828", "#3c70a8", "#c8453c", "#6d5caa"
BG, INK, MUTED = "#edf2ee", "#1f2a26", "#66726c"
S = 4  # 圖示先畫 4 倍大再縮小，邊緣才平滑
WHITE = "white"


def icon(kind, color, size=250):
    """圓底白色圖示；座標用 100×100 的格子"""
    im = Image.new("RGBA", (size * S, size * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    u = size * S / 100

    def p(*xy):
        return [v * u for v in xy]

    def line(*xy, w=5, fill=WHITE):
        d.line(p(*xy), fill=fill, width=round(w * u), joint="curve")

    def box(x0, y0, x1, y1, r=3, fill=WHITE, outline=None, w=5):
        d.rounded_rectangle(p(x0, y0, x1, y1), radius=r * u, fill=fill, outline=outline, width=round(w * u))

    d.ellipse(p(0, 0, 99.5, 99.5), fill=color)
    if kind == "bell":
        d.pieslice(p(31, 24, 69, 62), 180, 360, fill=WHITE)
        d.polygon(p(31, 43, 69, 43, 75, 66, 25, 66), fill=WHITE)
        box(23, 63, 77, 69)
        d.ellipse(p(43, 71, 57, 81), fill=WHITE)
        d.ellipse(p(46, 19, 54, 27), fill=WHITE)
    elif kind == "cap":
        d.polygon(p(50, 26, 86, 43, 50, 60, 14, 43), fill=WHITE)
        d.polygon(p(30, 54, 50, 63.5, 70, 54, 70, 68, 50, 77, 30, 68), fill=WHITE)
        line(80, 45, 80, 66, w=3.5)
        d.ellipse(p(76, 64, 84, 72), fill=WHITE)
    elif kind in ("timetable", "calendar"):
        box(25, 28, 75, 75, r=5)
        for x in (37, 63):
            box(x - 2.5, 21, x + 2.5, 35, r=2)
        d.rectangle(p(30, 41, 70, 70), fill=color)
        if kind == "calendar":
            for y in (46, 58):
                for x in (35, 46.5, 58):
                    d.rectangle(p(x, y, x + 7, y + 7), fill=WHITE)
        else:
            for y, x0, x1 in ((45, 34, 48), (45, 52, 66), (53.5, 34, 48), (62, 34, 48), (62, 52, 66)):
                d.rectangle(p(x0, y, x1, y + 5), fill=WHITE)
    elif kind == "form":
        box(29, 21, 71, 79, r=5)
        for y in (33, 43):
            line(37, y, 63, y, w=3.5, fill=color)
        line(37, 60, 46, 69, 64, 51, w=5, fill=color)
    elif kind == "ticket":
        box(20, 33, 80, 67, r=5)
        for y in (33, 67):
            d.ellipse(p(55, y - 5, 65, y + 5), fill=color)
        for y in (43, 50, 57):
            d.ellipse(p(58.5, y - 1.5, 61.5, y + 1.5), fill=color)
        line(30, 45, 48, 45, w=4, fill=color)
        line(30, 55, 43, 55, w=4, fill=color)
    elif kind == "star":
        pts = []
        for i in range(10):
            r, a = (32 if i % 2 == 0 else 13.5), math.radians(-90 + i * 36)
            pts += [50 + r * math.cos(a), 52 + r * math.sin(a)]
        d.polygon(p(*pts), fill=WHITE)
    elif kind == "gear":
        for i in range(8):
            a, t = math.radians(i * 45), math.radians(9)
            d.polygon(p(*[v for r, b in ((20, a - t * 1.6), (33, a - t), (33, a + t), (20, a + t * 1.6))
                          for v in (50 + r * math.cos(b), 50 + r * math.sin(b))]), fill=WHITE)
        d.ellipse(p(26, 26, 74, 74), fill=WHITE)
        d.ellipse(p(40, 40, 60, 60), fill=color)
    elif kind == "todo":
        for y in (33, 50, 67):
            line(25, y, 30, y + 5, 38, y - 5, w=4)
            line(47, y, 76, y, w=5)
    elif kind == "horn":
        d.polygon(p(24, 42, 38, 42, 62, 27, 62, 71, 38, 57, 24, 57), fill=WHITE)
        d.polygon(p(32, 57, 42, 57, 46, 76, 37, 76), fill=WHITE)
        for r in (9, 17):
            d.arc(p(62 - r, 49 - r, 62 + r, 49 + r), -50, 50, fill=WHITE, width=round(4 * u))
    elif kind == "search":
        d.ellipse(p(25, 25, 61, 61), outline=WHITE, width=round(6.5 * u))
        line(58, 58, 75, 75, w=8)
    return im.resize((size, size), Image.LANCZOS)


STUDENT = [("bell", RED, "我的通知", "最近 5 則・幾則未讀"), ("cap", GREEN, "還差幾學分", "畢業進度・還缺哪類"),
           ("timetable", BLUE, "我的課表", "今天和明天的課"), ("form", PURPLE, "我的申請", "目前到哪一關"),
           ("ticket", TEAL, "活動報名", "報名・查詢・取消"), ("calendar", GREEN, "校園行事曆", "重要日程與假期"),
           ("star", ORANGE, "我的常用功能", "快速開啟常用項目"), ("gear", "#5b6b64", "設定常用功能", "綁定帳號・自訂清單")]
STAFF = [("bell", RED, "我的通知", "待簽核與提醒"), ("timetable", BLUE, "我的課表", "老師今明兩天授課"),
         ("todo", GREEN, "待辦通知", "待審案件清單"), ("horn", ORANGE, "我的公告", "發出的通知・已讀"),
         ("calendar", GREEN, "校園行事曆", "重要日程與假期"), ("search", TEAL, "智慧搜尋", "一句話問怎麼辦"),
         ("star", ORANGE, "我的常用功能", "快速開啟常用項目"), ("gear", "#5b6b64", "設定常用功能", "綁定帳號・自訂清單")]


def build(name, cells):
    path = os.path.join(ASSETS_DIR, f"richmenu-{name}.jpg")
    base = Image.open(path).convert("RGB")
    d = ImageDraw.Draw(base)
    d.rectangle((0, HEADER_H - 1, W, FOOTER_TOP - 5), fill=BG)
    title, sub = ImageFont.truetype(_font(True), 84), ImageFont.truetype(_font(False), 50)
    for i, (kind, color, text, note) in enumerate(cells):
        row, col = divmod(i, 4)
        x0, y0 = QUAD_X[col], ROW_Y[row] + 18
        x1, y1 = x0 + QUAD_W, ROW_Y[row] + ROW_H[row] - 22
        d.rounded_rectangle((x0 + 8, y0 + 10, x1 + 8, y1 + 10), 46, fill="#d9e1dc")
        d.rounded_rectangle((x0, y0, x1, y1), 46, fill="white")
        cx = (x0 + x1) // 2
        pic = icon(kind, color, 270)
        base.paste(pic, (cx - pic.width // 2, y0 + 80), pic)
        d.text((cx, y0 + 450), text, font=title, fill=INK, anchor="mm")
        d.text((cx, y0 + 550), note, font=sub, fill=MUTED, anchor="mm")
        if max(d.textlength(text, font=title), d.textlength(note, font=sub)) > QUAD_W - 40:
            sys.exit(f"「{text}」的字太寬，會超出格子")
    base.save(path, quality=90, optimize=True)
    size = os.path.getsize(path)
    if size > 1024 * 1024:
        sys.exit(f"{path} 超過 LINE 的 1 MB 上限")
    print(path, size // 1024, "KB")


def build_main():
    """12/28 起 LINE 先以學生為主：主選單左半邊從「校內人士」換成「學生專區」(直接用 richmenu-insider.jpg 左半邊那張卡片)，
    右半邊「訪客專區」不變。老師專區 (richmenu-staff.jpg) 先不上選單，圖留著以後要開再用。"""
    main_path = os.path.join(ASSETS_DIR, "richmenu-main.jpg")
    with Image.open(os.path.join(ASSETS_DIR, "richmenu-insider.jpg")) as src, Image.open(main_path) as dst:
        base = dst.convert("RGB")
        base.paste(src.convert("RGB").crop((0, HEADER_H, W // 2, FOOTER_TOP)), (0, HEADER_H))
    base.save(main_path, quality=90, optimize=True)
    if os.path.getsize(main_path) > 1024 * 1024:
        sys.exit(f"{main_path} 超過 LINE 的 1 MB 上限")
    print(main_path, os.path.getsize(main_path) // 1024, "KB")


if __name__ == "__main__":
    build("student", STUDENT)
    build("staff", STAFF)
    build_main()
