"""測試用的真實小檔案 (Pillow 產生)：上傳的證件會真的被打開來找個資，不能再用只有檔頭的假檔"""
import io

from PIL import Image


def _image(color=(240, 240, 240), size=(120, 80)):
    return Image.new("RGB", size, color)


def make_pdf(color=(240, 240, 240)):
    buf = io.BytesIO()
    _image(color).save(buf, "PDF")
    return buf.getvalue()


def make_png(color=(240, 240, 240)):
    buf = io.BytesIO()
    _image(color).save(buf, "PNG")
    return buf.getvalue()


PDF = make_pdf()
PNG = make_png()
