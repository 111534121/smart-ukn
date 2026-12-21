"""LINE 裡用的網站連結：能用 liff.line.me 固定連結就用固定連結 (12/21 A/B 兩台備援)。

固定連結 https://liff.line.me/{LINE_LIFF_ID}/go/announcements 由 LINE 先打開「設定常用功能」LIFF 的
Endpoint (例如 https://smart-ukn-1210.onrender.com/liff/menu)，liff.init() 再轉到
Endpoint + /go/announcements，app.py 的 /liff/menu/go/... 最後轉到網站的 /announcements。
所以換伺服器時只要改 LIFF 的 Endpoint (tools/switch_server.py)，選單、聊天紀錄裡舊訊息的連結都不用換。

沒有設定 LINE_LIFF_ID 時 (本機測試、還沒建 LIFF) 退回網站網址。
"""
import os
import re

_LIFF_ID_RE = re.compile(r"^\d+-[A-Za-z0-9]+$")


def links_liff_id():
    liff_id = (os.getenv("LINE_LIFF_ID") or "").strip()
    return liff_id if _LIFF_ID_RE.match(liff_id) else ""


def fixed_link(site, path):
    """path 是網站內的路徑，例如 "/#visit"、"/announcements"；回傳 LINE 裡要放的連結"""
    path = "/" + (path or "").lstrip("/")
    liff_id = links_liff_id()
    if liff_id:
        return f"https://liff.line.me/{liff_id}/go{path}"
    return f"{(site or '').rstrip('/')}{path}"


def go_target(rest, query=""):
    """/liff/menu/go/<rest> 要轉去的站內路徑；只轉到本站，不接受 //別的網站 或 \\ 開頭"""
    rest = (rest or "").replace("\\", "/").lstrip("/")
    target = "/" + rest
    if query:
        target += "?" + query
    return target
