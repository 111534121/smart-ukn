"""
文件 → 頁面圖片 + 每個字的位置，以及塗黑、浮水印。

- 圖片 (JPG/PNG)：Pillow 開檔 (依 EXIF 轉正)；有 Tesseract 時用 OCR 取得字的位置
- PDF：pypdfium2 轉成圖片，字的位置直接讀 PDF 文字層 (掃描檔沒有文字層，有 Tesseract 時改用 OCR)
- 沒有 Tesseract：圖片無法自動辨識，ocr_mode = "none"，畫面提示學生手動框選

遮蔽版一律是「圖片上畫黑框後重新存檔」，不是在原檔蓋一層，黑框底下的字已經不存在，複製、另存都拿不回來。
"""
import io
import os
import shutil
from datetime import datetime

from PIL import Image, ImageDraw, ImageFont, ImageOps

MAX_PAGES = 5
MAX_SIDE = 2200          # 太大的照片先縮小，OCR 和預覽都比較快
PDF_SCALE = 2.0          # PDF 轉圖片的倍率 (72dpi × 2 = 144dpi)
WINDOWS_TESSERACT = r"C:\Program Files\Tesseract-OCR\tesseract.exe"


class DocError(ValueError):
    """檔案打不開或格式不對 (訊息可以直接顯示給使用者)"""


# ---------- OCR (Tesseract) ----------

def tesseract_cmd():
    """環境變數 TESSERACT_CMD → PATH 上的 tesseract → Windows 預設安裝位置；都沒有回傳 None"""
    for cand in (os.getenv("TESSERACT_CMD", "").strip(), shutil.which("tesseract") or "", WINDOWS_TESSERACT):
        if cand and os.path.isfile(cand):
            return cand
    return None


def ocr_status():
    """{"available": bool, "lang": "chi_tra+eng" | "eng" | ""}"""
    if os.getenv("SECURE_DOC_DISABLE_OCR") == "1":
        return {"available": False, "lang": ""}
    cmd = tesseract_cmd()
    if not cmd:
        return {"available": False, "lang": ""}
    try:
        import pytesseract
        pytesseract.pytesseract.tesseract_cmd = cmd
        langs = set(pytesseract.get_languages(config=""))
    except Exception:
        return {"available": False, "lang": ""}
    lang = "+".join(l for l in ("chi_tra", "eng") if l in langs)
    return {"available": bool(lang), "lang": lang}


def ocr_lines(img, lang):
    """Tesseract 每個詞的框 → 依行分組，詞裡每個字平均分配寬度 (中文一個詞常常是好幾個字)"""
    import pytesseract
    data = pytesseract.image_to_data(img, lang=lang, output_type=pytesseract.Output.DICT)
    lines = {}
    for i, word in enumerate(data["text"]):
        word = "".join(str(word).split())
        if not word or float(data["conf"][i]) < 0:
            continue
        key = (data["block_num"][i], data["par_num"][i], data["line_num"][i])
        left, top, w, h = data["left"][i], data["top"][i], data["width"][i], data["height"][i]
        step = w / len(word)
        lines.setdefault(key, []).extend(
            (ch, (left + step * k, top, left + step * (k + 1), top + h)) for k, ch in enumerate(word))
    return list(lines.values())


# ---------- 讀檔 ----------

def _fit(img):
    img = ImageOps.exif_transpose(img).convert("RGB")
    if max(img.size) > MAX_SIDE:
        img.thumbnail((MAX_SIDE, MAX_SIDE))
    return img


def _pdf_text_lines(page, height):
    """PDF 文字層 → 一行一行的 (字, 框)；座標換成轉出來的圖片像素"""
    textpage = page.get_textpage()
    lines, current = [], []
    try:
        for i in range(textpage.count_chars()):
            ch = textpage.get_text_range(i, 1)
            if ch in ("\r", "\n"):
                if current:
                    lines.append(current)
                current = []
                continue
            if not ch.strip():
                continue
            # loose：用字型的上下高度 (整行高)，不是字形本身；「-」「.」這種小字也會蓋滿整行
            left, bottom, right, top = textpage.get_charbox(i, loose=True)
            box = (left * PDF_SCALE, (height - top) * PDF_SCALE, right * PDF_SCALE, (height - bottom) * PDF_SCALE)
            # 沒有換行符號的 PDF：字的「中心高度」跟這一行差很多才算換行
            # (看上緣會出錯：「-」很扁，上緣比數字低很多，電話號碼會被切成好幾行)
            if current:
                line_top = min(b[1] for _, b in current)
                line_bottom = max(b[3] for _, b in current)
                center = (box[1] + box[3]) / 2
                if not line_top - 2 <= center <= line_bottom + 2:
                    lines.append(current)
                    current = []
            current.append((ch, box))
    finally:
        textpage.close()
    if current:
        lines.append(current)
    return lines


def load_pages(data, ext, with_text=True):
    """隔離 PDF 原生轉換，避免 DLL 異常終止網站程序。"""
    if ext.lower() != "pdf":
        return _load_pages_local(data, ext, with_text)
    import base64
    import json
    import subprocess
    import sys
    from pathlib import Path
    try:
        result = subprocess.run(
            [sys.executable, str(Path(__file__).with_name("pdf_worker.py")), "1" if with_text else "0"],
            input=data, capture_output=True, timeout=60, check=False,
        )
        if result.returncode:
            raise DocError("PDF 轉換失敗，請重新匯出後再上傳")
        payload = json.loads(result.stdout)
        images = [Image.open(io.BytesIO(base64.b64decode(value))).convert("RGB") for value in payload["images"]]
        return images, payload["texts"], payload["mode"]
    except subprocess.TimeoutExpired:
        raise DocError("PDF 轉換逾時，請縮小檔案後再上傳") from None
    except (ValueError, KeyError, OSError):
        raise DocError("PDF 轉換失敗，請重新匯出後再上傳") from None


def _load_pages_local(data, ext, with_text=True):
    """回傳 (頁面圖片清單, 每頁的文字行清單, ocr_mode)。ocr_mode：tesseract / pdf-text / none"""
    ext = ext.lower()
    ocr = ocr_status() if with_text else {"available": False, "lang": ""}
    if ext in ("jpg", "jpeg", "png"):
        try:
            img = _fit(Image.open(io.BytesIO(data)))
        except Exception:
            raise DocError("圖片打不開，請重新拍照或存成 JPG、PNG 再上傳")
        if not with_text:
            return [img], [[]], "none"
        if ocr["available"]:
            return [img], [ocr_lines(img, ocr["lang"])], "tesseract"
        return [img], [[]], "none"
    if ext == "pdf":
        import pypdfium2 as pdfium
        try:
            pdf = pdfium.PdfDocument(data)
        except Exception:
            raise DocError("PDF 打不開，請重新匯出後再上傳")
        try:
            if len(pdf) > MAX_PAGES:
                raise DocError(f"PDF 最多 {MAX_PAGES} 頁，請只留需要的頁面")
            images, texts, mode = [], [], "pdf-text"
            for i in range(len(pdf)):
                page = pdf[i]
                try:
                    img = page.render(scale=PDF_SCALE).to_pil().convert("RGB")
                    lines = _pdf_text_lines(page, page.get_height()) if with_text else []
                finally:
                    page.close()
                # 掃描的 PDF 沒有文字層：有 Tesseract 就改用 OCR
                if with_text and not lines and ocr["available"]:
                    lines, mode = ocr_lines(img, ocr["lang"]), "tesseract"
                images.append(img)
                texts.append(lines)
        finally:
            pdf.close()
        if with_text and not any(texts) and mode == "pdf-text":
            mode = "none"
        return images, texts, mode
    raise DocError("只能上傳 PDF、JPG、PNG")


# ---------- 塗黑、浮水印 ----------

def to_fraction(box, size):
    """像素框 → 0~1 的比例 (前端不管顯示多大都能對上)"""
    w, h = size
    left, top, right, bottom = box
    x, y = max(0.0, left / w), max(0.0, top / h)
    return {"x": round(x, 4), "y": round(y, 4),
            "w": round(min(1.0, right / w) - x, 4), "h": round(min(1.0, bottom / h) - y, 4)}


def redact(img, boxes):
    """boxes：[{"x","y","w","h"} (比例)]；回傳新圖片，原圖不動"""
    out = img.copy()
    draw = ImageDraw.Draw(out)
    w, h = out.size
    for b in boxes:
        draw.rectangle([b["x"] * w, b["y"] * h, (b["x"] + b["w"]) * w, (b["y"] + b["h"]) * h], fill=(0, 0, 0))
    return out


def _font(size):
    try:
        return ImageFont.load_default(size=size)
    except TypeError:  # 舊版 Pillow
        return ImageFont.load_default()


def watermark(img, viewer, at=None):
    """斜向重複浮水印：查看者帳號 + 時間 (只用英數字，伺服器沒有中文字型也能畫)"""
    at = at or datetime.now()
    text = f"{viewer}  {at:%Y-%m-%d %H:%M}  UKN CONFIDENTIAL"
    base = img.convert("RGBA")
    w, h = base.size
    size = max(18, w // 40)
    tile = Image.new("RGBA", (w * 2, h * 2), (0, 0, 0, 0))
    draw = ImageDraw.Draw(tile)
    font = _font(size)
    step_x, step_y = size * len(text) * 0.62 + size * 4, size * 5
    y = 0
    while y < h * 2:
        x = -step_x / 2 if int(y / step_y) % 2 else 0
        while x < w * 2:
            draw.text((x, y), text, fill=(200, 30, 30, 70), font=font)
            x += step_x
        y += step_y
    tile = tile.rotate(30, resample=Image.BICUBIC)
    tile = tile.crop((w // 2, h // 2, w // 2 + w, h // 2 + h))
    return Image.alpha_composite(base, tile).convert("RGB")


def png_bytes(img):
    buf = io.BytesIO()
    img.save(buf, "PNG", optimize=True)
    return buf.getvalue()


def pdf_bytes(images):
    """多頁遮蔽圖 → 一個 PDF (純圖片，沒有文字層，黑框底下的字拿不回來)"""
    buf = io.BytesIO()
    first, rest = images[0], images[1:]
    first.save(buf, "PDF", save_all=True, append_images=rest, resolution=144)
    return buf.getvalue()
