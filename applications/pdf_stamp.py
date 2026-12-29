"""Overlay review seals on a copy of the student's PDF. Never replace the upload."""
import hashlib
import io
import os
from pathlib import Path
from threading import Lock

from PIL import Image, ImageDraw, ImageFont
from werkzeug.utils import safe_join

_render_lock = Lock()


def form_file(app):
    return next((f for f in app["fields"].get("_files", [])
                 if f.get("slot") in ("form", None) and f.get("stored", "").lower().endswith(".pdf")
                 and not f.get("secure_doc")), None)


def seal_png(seal, folder):
    if seal["type"] == "image":
        with Image.open(safe_join(folder, seal["file"])) as image:
            image.thumbnail((1200, 1200))
            image = image.convert("RGBA")
    else:
        font = None
        for face in ("kaiu.ttf", "msjh.ttc", "NotoSerifCJK-Regular.ttc", "NotoSansCJK-Regular.ttc", "WenQuanYi Zen Hei"):
            try:
                font = ImageFont.truetype(face, 110)
                break
            except OSError:
                continue
        if not font:
            raise ValueError("缺少中文字型")
        image = Image.new("RGBA", (360, 360))
        pen = ImageDraw.Draw(image)
        color = "#be2222"
        pen.rounded_rectangle((8, 8, 351, 351), 18, outline=color, width=11)
        text = seal["text"][:4]
        text += {1: "印", 2: "之印", 3: "印"}.get(len(text), "")
        for i, char in enumerate(text):
            pen.text((250 - 140*(i//2) if len(text)>2 else 180, 110+140*(i%2)),
                     char, font=font, fill=color, anchor="mm")
    if seal.get("audit"):
        from approval_security import compound
        image = compound(image,seal["audit"])
    buf = io.BytesIO()
    image.save(buf, "PNG")
    return buf.getvalue()


def build(app, stamps, deps):
    from pypdf import PdfReader, PdfWriter
    from reportlab.pdfgen.canvas import Canvas
    from reportlab.lib.utils import ImageReader

    f = form_file(app)
    raw = Path(safe_join(deps.upload_dir, f["stored"])).read_bytes()
    if f.get("sha256") and hashlib.sha256(raw).hexdigest() != f["sha256"]:
        raise ValueError("原件已變更")
    reader = PdfReader(io.BytesIO(raw))
    if reader.is_encrypted or not len(reader.pages):
        raise ValueError("無法讀取原件")
    writer = PdfWriter(clone_from=reader)
    layers = []
    for stamp in stamps:
        if stamp["seal"].get("initial"):
            layers.append({"seal":stamp["seal"]["initial"]})
        layers.append(stamp)
    for index, stamp in enumerate(layers):
        seal = stamp["seal"]
        pos = seal.get("position") or {}
        page = writer.pages[pos.get("page", 1)-1]
        if page.rotation:
            page.transfer_rotation_to_content()
        box = page.cropbox
        w, h = float(box.width), float(box.height)
        # UI coordinates are normalized to a 1240 x 1754 grid, starting at top left.
        x = w * pos.get("x", 896 - (index % 4)*264) / 1240
        y = h * (1754 - pos.get("y", 1492 - (index//4)*170) - 158) / 1754
        overlay = io.BytesIO()
        layer = Canvas(overlay, pagesize=(w,h))
        layer.drawImage(ImageReader(io.BytesIO(seal_png(seal, deps.seal_dir))),
                        x, y, w*248/1240, h*158/1754, preserveAspectRatio=True, anchor="c", mask="auto")
        layer.save()
        overlay.seek(0)
        page.merge_translated_page(PdfReader(overlay).pages[0], float(box.left), float(box.bottom))
    output = io.BytesIO()
    writer.write(output)
    return output.getvalue(), len(writer.pages)


def preview(pdf, number):
    import subprocess
    import sys
    from pathlib import Path
    worker = Path(__file__).resolve().parents[1] / "secure_docs" / "pdf_worker.py"
    try:
        result = subprocess.run([sys.executable, str(worker), "preview", str(number)],
                                input=pdf, capture_output=True, timeout=60, check=False)
    except subprocess.TimeoutExpired:
        raise ValueError("PDF 預覽逾時，請稍後再試") from None
    if result.returncode or not result.stdout.startswith(b"\x89PNG"):
        raise ValueError("PDF 預覽失敗，請重新匯出後再試")
    return result.stdout
