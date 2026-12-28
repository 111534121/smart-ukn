"""
產生展示用的假證件 (資料全部虛構)：static/demo-docs/ 下的 PNG 與 PDF

    python tools/make_demo_docs.py

- PNG：一般拍照上傳的樣子；有 Tesseract OCR 時會自動辨識個資，沒有時要學生手動框選
- PDF：同一張圖片 + 一層看不見的文字 (像「掃描後做過文字辨識」的 PDF)；
  沒有 OCR 的環境 (例如 Render 免費方案) 也能自動遮蔽，展示一定成功
每張都印「展示用．資料虛構」。只在產生檔案時需要 reportlab 與 Windows 中文字型，網站執行時不需要。
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "static", "demo-docs")
FONT = r"C:\Windows\Fonts\msjh.ttc"
FONT_BOLD = r"C:\Windows\Fonts\msjhbd.ttc"
W, H = 1240, 780

# 文件：(檔名, 標題, 底色, [(標籤, 內容)], 備註)
DOCS = [
    ("fake_student_card", "康寧大學　學生證（展示用）", (232, 241, 252), [
        ("姓名", "林小雨"),
        ("學號", "111999001"),
        ("科系", "資訊管理科（五專）"),
        ("身分證字號", "A234567891"),
        ("出生日期", "民國96年4月12日"),
        ("手機", "0912-345-678"),
    ], "本證僅供展示，非真實證件"),
    ("fake_passbook", "中華郵政　存簿儲金簿（封面影本）", (250, 244, 232), [
        ("戶名", "林小雨"),
        ("局號帳號", "0001234-5678901"),
        ("通訊地址", "臺北市內湖區康寧路三段999號5樓"),
        ("聯絡電話", "(02)2632-9999"),
        ("電子郵件", "lin.xiaoyu.demo@example.com"),
    ], "存摺封面影本．展示用"),
    ("fake_id_copy", "國民身分證　影本（展示用）", (238, 247, 238), [
        ("姓名", "林小雨"),
        ("出生", "民國96年4月12日"),
        ("統一編號", "A234567891"),
        ("住址", "新北市汐止區大同路一段888號"),
        ("父", "林大山　　母　陳美玉"),
        ("發證日期", "民國111年8月1日"),
    ], "僅供申請獎助學金使用"),
]


def font(size, bold=False):
    return ImageFont.truetype(FONT_BOLD if bold else FONT, size)


def draw_doc(title, bg, fields, note):
    """畫一張證件，回傳 (圖片, [(文字, 像素框, 字級)]) —— 文字框給 PDF 的隱形文字層對位置"""
    img = Image.new("RGB", (W, H), bg)
    d = ImageDraw.Draw(img)
    d.rectangle([20, 20, W - 20, H - 20], outline=(90, 110, 140), width=4)
    d.text((60, 50), title, font=font(46, True), fill=(20, 40, 80))
    d.line([60, 125, W - 60, 125], fill=(90, 110, 140), width=3)
    spans = []
    y = 160
    for label, value in fields:
        size = 40
        d.text((70, y), label, font=font(size, True), fill=(60, 70, 90))
        x = 330
        d.text((x, y), value, font=font(size), fill=(10, 10, 10))
        ascent = font(size).getmetrics()[0]  # Pillow 從字的上緣往下畫，基準線 = y + ascent
        spans.append((label, d.textbbox((70, y), label, font=font(size, True)), size, y + ascent))
        spans.append((value, d.textbbox((x, y), value, font=font(size)), size, y + ascent))
        y += 80
    # 大頭照位置 (灰框) 與浮水印
    d.rectangle([W - 250, 470, W - 70, 680], outline=(120, 120, 120), width=3, fill=(220, 220, 220))
    d.text((W - 205, 550), "照片", font=font(44), fill=(130, 130, 130))
    d.text((60, H - 85), f"展示用．資料虛構　{note}", font=font(30), fill=(180, 40, 40))
    return img, spans


def write_pdf(path, img, spans):
    """圖片當底 + 隱形文字層 (render mode 3)；頁面 = 圖片像素 / 2 點 (網站用 2 倍轉回圖片時位置剛好對上)"""
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.cidfonts import UnicodeCIDFont
    from reportlab.pdfgen import canvas
    from reportlab.lib.utils import ImageReader

    pdfmetrics.registerFont(UnicodeCIDFont("MSung-Light"))
    pw, ph = W / 2, H / 2
    c = canvas.Canvas(path, pagesize=(pw, ph))
    c.setTitle("展示用假證件（資料虛構）")
    c.drawImage(ImageReader(img), 0, 0, width=pw, height=ph)
    for text, (left, top, right, bottom), size, baseline in spans:
        pt = size / 2
        natural = pdfmetrics.stringWidth(text, "MSung-Light", pt)
        t = c.beginText()
        t.setTextRenderMode(3)  # 看不見，但複製、搜尋、文字辨識讀得到
        t.setFont("MSung-Light", pt)
        t.setHorizScale(100 * ((right - left) / 2) / natural if natural else 100)
        t.setTextOrigin(left / 2, ph - baseline / 2)
        t.textOut(text)
        c.drawText(t)
    c.showPage()
    c.save()


def main():
    if not os.path.isfile(FONT):
        sys.exit("找不到中文字型 (C:\\Windows\\Fonts\\msjh.ttc)，請在 Windows 上執行")
    os.makedirs(OUT, exist_ok=True)
    for name, title, bg, fields, note in DOCS:
        img, spans = draw_doc(title, bg, fields, note)
        img.save(os.path.join(OUT, f"{name}.png"), optimize=True)
        write_pdf(os.path.join(OUT, f"{name}.pdf"), img, spans)
        print(f"OK {name}.png / .pdf")


if __name__ == "__main__":
    main()
