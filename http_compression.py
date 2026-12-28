"""12/27 省流量 (ngrok 免費帳號每月 1 GB)：回應壓縮 (gzip) 與靜態檔快取標頭

- gzip：瀏覽器有送 Accept-Encoding: gzip，而且是 HTML、JS、CSS、JSON、SVG、純文字，大於 1 KB 才壓縮
  (圖片、PDF 本來就壓縮過，不再壓)。靜態檔壓好的結果依「路徑＋修改時間＋大小」記在記憶體，不用每次重壓
- 快取標頭 (只管 Flask 直接送的靜態檔，API 和頁面路由自己決定)：
  - 網址帶 ?v= 版本號的 JS／CSS：30 天、immutable (改檔一定會改版本號)
  - 圖片、字型、vendor 函式庫：7 天
  - 其他 (沒版本號的 JS／CSS、.html、資料檔)：no-cache，每次用 ETag 問一下，沒改就回 304 (幾乎不用流量)
用法：app.py 呼叫 http_compression.init_app(app) (不叫 compression：Python 3.14 內建同名套件)
"""
import gzip
import os
import threading

from flask import request

COMPRESSIBLE = {"text/html", "text/css", "text/plain", "text/javascript", "application/javascript",
                "application/json", "application/manifest+json", "image/svg+xml", "application/xml", "text/xml"}
MIN_BYTES = 1024
LEVEL = 6
CACHE_LIMIT = 40 * 1024 * 1024  # 靜態檔壓縮結果最多記 40 MB

VERSIONED_AGE = 30 * 24 * 3600
ASSET_AGE = 7 * 24 * 3600
ASSET_EXT = (".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg", ".ico", ".woff", ".woff2", ".ttf", ".otf")

_cache = {}
_cache_bytes = 0
_lock = threading.Lock()


def cache_control_for(path, versioned):
    """靜態檔的 Cache-Control"""
    lower = path.lower()
    if versioned and lower.endswith((".js", ".css")):
        return f"public, max-age={VERSIONED_AGE}, immutable"
    if lower.endswith(ASSET_EXT) or lower.startswith("/vendor/"):
        return f"public, max-age={ASSET_AGE}"
    return "no-cache"


def _static_key(app):
    """靜態檔對應的 (路徑, 修改時間, 大小)；不是靜態檔回 None"""
    if request.endpoint != "static":
        return None
    filename = (request.view_args or {}).get("filename")
    if not filename:
        return None
    full = os.path.join(app.static_folder, filename)
    try:
        st = os.stat(full)
    except OSError:
        return None
    return (full, st.st_mtime_ns, st.st_size)


def _remember(key, data):
    global _cache_bytes
    with _lock:
        if key in _cache or len(data) > CACHE_LIMIT // 4:
            return
        while _cache and _cache_bytes + len(data) > CACHE_LIMIT:
            _, old = _cache.popitem()
            _cache_bytes -= len(old)
        _cache[key] = data
        _cache_bytes += len(data)


def compress_response(app, response):
    if request.method == "HEAD" or response.status_code != 200 or response.is_streamed and not response.direct_passthrough:
        return response
    if "gzip" not in request.headers.get("Accept-Encoding", "").lower():
        return response
    if response.headers.get("Content-Encoding") or response.mimetype not in COMPRESSIBLE:
        return response
    if response.headers.get("Content-Range"):
        return response
    key = _static_key(app)
    data = _cache.get(key) if key else None
    if data is None:
        response.direct_passthrough = False  # send_file 原本直接串流檔案，要先讀出來才能壓
        body = response.get_data()
        if len(body) < MIN_BYTES:
            return response
        data = gzip.compress(body, compresslevel=LEVEL, mtime=0)
        if len(data) >= len(body):
            return response
        if key:
            _remember(key, data)
    response.direct_passthrough = False
    response.set_data(data)
    response.headers["Content-Encoding"] = "gzip"
    response.headers["Content-Length"] = str(len(data))
    response.vary.add("Accept-Encoding")
    return response


def init_app(app):
    @app.after_request
    def _cache_and_compress(response):
        if request.endpoint == "static" and request.method in ("GET", "HEAD") and response.status_code in (200, 304):
            response.headers["Cache-Control"] = cache_control_for(request.path, bool(request.args.get("v")))
        return compress_response(app, response)
