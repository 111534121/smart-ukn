"""PDF native rendering worker. Output contains only rendered pages and text boxes."""
import base64
import io
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from secure_docs.pages import _load_pages_local

if __name__ == "__main__":
    if sys.argv[1] == "protect":
        import pypdfium2 as pdfium
        rows = []
        with pdfium.PdfDocument(sys.stdin.buffer.read()) as doc:
            for page in doc:
                try:
                    scale = min(1800/page.get_width(), 2600/page.get_height())
                    bitmap = page.render(scale=scale)
                    try:
                        out = io.BytesIO()
                        bitmap.to_pil().convert("RGB").save(out,"PNG")
                        rows.append([base64.b64encode(out.getvalue()).decode("ascii"),scale])
                    finally:
                        bitmap.close()
                finally:
                    page.close()
        sys.stdout.buffer.write(json.dumps(rows).encode("utf-8"))
        raise SystemExit(0)
    if sys.argv[1] == "preview":
        import pypdfium2 as pdfium
        with pdfium.PdfDocument(sys.stdin.buffer.read()) as doc:
            page = doc[int(sys.argv[2])-1]
            try:
                bitmap = page.render(scale=1600/max(page.get_size()))
                try:
                    out = io.BytesIO()
                    bitmap.to_pil().save(out, "PNG")
                    sys.stdout.buffer.write(out.getvalue())
                finally:
                    bitmap.close()
            finally:
                page.close()
        raise SystemExit(0)
    images, texts, mode = _load_pages_local(sys.stdin.buffer.read(), "pdf", sys.argv[1] == "1")
    encoded = []
    for image in images:
        buffer = io.BytesIO()
        image.save(buffer, format="PNG")
        encoded.append(base64.b64encode(buffer.getvalue()).decode("ascii"))
    sys.stdout.buffer.write(json.dumps(dict(images=encoded, texts=texts, mode=mode)).encode("utf-8"))
