"""產生分享預覽圖 static/img/og-image.jpg (1200×630)：貼到 LINE、Facebook 時顯示。改名稱或換照片後重跑一次。"""
import os

from PIL import Image, ImageDraw, ImageEnhance, ImageFont, ImageOps

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMG = os.path.join(ROOT, "static", "img")
FONT = next(p for p in (r"C:\Windows\Fonts\msjhbd.ttc", "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc") if os.path.exists(p))
W, H = 1200, 630

photo = ImageOps.fit(Image.open(os.path.join(IMG, "hero", "campus-gate-2017.jpg")).convert("RGB"), (W, H))
navy = Image.new("RGB", (W, H), "#00295f")
base = Image.blend(ImageEnhance.Brightness(photo).enhance(0.9), navy, 0.72)
d = ImageDraw.Draw(base)
logo = Image.open(os.path.join(IMG, "ukn-logo.png")).convert("RGBA")
logo.thumbnail((440, 130))
d.rounded_rectangle((80, 80, 80 + logo.width + 40, 80 + logo.height + 30), 8, fill="white")
base.paste(logo, (100, 95), logo)
d.text((80, 305), "資管科智慧校園服務平台", font=ImageFont.truetype(FONT, 84), fill="white")
d.rectangle((84, 430, 184, 436), fill="#ff5511")
d.text((80, 462), "課表、請假、獎學金、實習，一次找到", font=ImageFont.truetype(FONT, 44), fill="#dbe6f5")
out = os.path.join(IMG, "og-image.jpg")
base.save(out, quality=86, optimize=True, progressive=True)
print(out, os.path.getsize(out) // 1024, "KB")
