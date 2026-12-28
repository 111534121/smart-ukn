"""12/27 改版自動換網址：送出 HTML 頁面時，把裡面引用的本站 JS／CSS 網址自動改成 ?v=<檔案內容雜湊>

為什麼：以前靠手動改 index.html／sw.js 裡的 ?v= 版本號，忘了改 (或檔案根本沒版本號，例 reports.js) 時，
已經開過網站的瀏覽器會繼續用舊 JS (帶版本號的檔案快取 30 天、service worker 也是先回快取)，要按重新整理才換新版。

做法：
- 所有 text/html 回應 (首頁、登入頁、/admin、/staff-admin、im-office.html…) 送出前，把
  src="/js/xxx.js?v=..."、href="/css/xxx.css?v=..." 的版本號換成檔案內容的雜湊 (前 10 碼)；
  檔案一改，網址就跟著變，瀏覽器和 service worker 一定抓新的。原本寫在 HTML 裡的 ?v= 不用再手動改 (留著也沒關係)。
- HTML 本身不長時間快取：沒有 no-store 的一律 no-cache (每次向伺服器確認)；ETag 改用「換好版本號之後的內容」算，
  只有 JS／CSS 改了而 HTML 檔沒改時也會拿到新頁面，沒改才回 304 (幾乎不用流量)。
  瀏覽器開頁面時帶來的 If-None-Match／If-Modified-Since 先拿掉，由這裡自己比對 (不然 Flask 會用 HTML 檔的修改時間回 304)。
用法：app.py 在 http_compression.init_app(app) 之後呼叫 asset_version.init_app(app) (after_request 後註冊先執行，換完才壓縮)
"""
import hashlib
import os
import re
import threading

from flask import g, request

ASSET_REF = re.compile(r'(\b(?:src|href)=")(/(?:js|css|vendor)/[^"?#]+\.(?:js|css))(?:\?v=[^"#]*)?(")')
_hashes = {}
_lock = threading.Lock()


def file_version(static_folder, path):
    """/js/xxx.js → 檔案內容雜湊前 10 碼；檔案不存在回 None。依 (修改時間, 大小) 記在記憶體，不用每次重算"""
    full = os.path.normpath(os.path.join(static_folder, path.lstrip("/")))
    if not full.startswith(os.path.normpath(static_folder) + os.sep):
        return None
    try:
        st = os.stat(full)
    except OSError:
        return None
    key = (full, st.st_mtime_ns, st.st_size)
    with _lock:
        hit = _hashes.get(full)
        if hit and hit[0] == key:
            return hit[1]
    with open(full, "rb") as f:
        digest = hashlib.md5(f.read()).hexdigest()[:10]
    with _lock:
        _hashes[full] = (key, digest)
    return digest


def rewrite_html(static_folder, text):
    def repl(m):
        version = file_version(static_folder, m.group(2))
        return m.group(0) if not version else f"{m.group(1)}{m.group(2)}?v={version}{m.group(3)}"
    return ASSET_REF.sub(repl, text)


def _is_page_request():
    return request.method in ("GET", "HEAD") and not request.path.startswith("/api/") \
        and "text/html" in request.headers.get("Accept", "")


def init_app(app):
    @app.before_request
    def _take_conditional_headers():
        # 開頁面時的條件請求由 after_request 依「換好版本號的內容」自己判斷
        if _is_page_request():
            g.asset_inm = request.environ.pop("HTTP_IF_NONE_MATCH", None)
            request.environ.pop("HTTP_IF_MODIFIED_SINCE", None)

    @app.after_request
    def _version_assets(response):
        if response.mimetype != "text/html" or response.status_code != 200 or response.headers.get("Content-Encoding"):
            return response
        response.direct_passthrough = False
        text = response.get_data(as_text=True)
        new = rewrite_html(app.static_folder, text)
        if new != text:
            response.set_data(new)
        cc = response.headers.get("Cache-Control", "")
        if "no-store" not in cc:
            response.headers["Cache-Control"] = "no-cache"
            response.headers.pop("Last-Modified", None)
            response.headers.pop("Expires", None)
            etag = '"' + hashlib.md5(response.get_data()).hexdigest()[:20] + '"'
            response.headers["ETag"] = etag
            inm = getattr(g, "asset_inm", None)
            if inm and etag in [t.strip() for t in inm.split(",")]:
                response.status_code = 304
                response.set_data(b"")
                response.headers.pop("Content-Length", None)
        else:
            response.headers.pop("ETag", None)
            response.headers.pop("Last-Modified", None)
        return response
