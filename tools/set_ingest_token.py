"""產生 ANNOUNCE_INGEST_TOKEN 寫進 .env，並複製到剪貼簿。畫面上不顯示密鑰本身。
用法：雙擊 set_ingest_token.bat（第一次產生）；之後要再複製一次就雙擊 copy_ingest_token.bat。"""
import re, secrets, subprocess, sys
from pathlib import Path

ENV = Path(__file__).resolve().parent.parent / ".env"
KEY = "ANNOUNCE_INGEST_TOKEN"

def to_clipboard(text):
    subprocess.run("clip", input=text.encode("utf-16le"), check=True, shell=True)

def read_env():
    return ENV.read_text(encoding="utf-8") if ENV.exists() else ""

def current(text):
    m = re.search(rf"^{KEY}=(.*)$", text, re.M)
    return m.group(1).strip() if m else ""

text = read_env()
if len(sys.argv) > 1 and sys.argv[1] == "copy":
    tok = current(text)
    if not tok:
        print(f".env 裡還沒有 {KEY}，請先雙擊 set_ingest_token.bat")
    else:
        to_clipboard(tok)
        print("已把密鑰複製到剪貼簿（畫面不顯示）。到 Apps Script 貼上就好。")
    sys.exit(0)

if current(text):
    print(f".env 已經有 {KEY}，不會覆蓋。要再複製請雙擊 copy_ingest_token.bat")
    sys.exit(0)

tok = secrets.token_urlsafe(32)
line = f"{KEY}={tok}"
if re.search(rf"^{KEY}=.*$", text, re.M):
    text = re.sub(rf"^{KEY}=.*$", line, text, flags=re.M)
else:
    text = text.rstrip("\n") + ("\n" if text else "") + line + "\n"
ENV.write_text(text, encoding="utf-8")
to_clipboard(tok)
print(f"完成：已寫進 .env 的 {KEY}，也複製到剪貼簿了（畫面不顯示密鑰）。")
print("接下來請重開網站（start_public.bat），讓設定生效。")
