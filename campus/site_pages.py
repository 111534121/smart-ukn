"""公開頁面的分享預覽網址、找不到頁面與錯誤頁、各頁的「資料更新日期」(12/20 交辦五)。

- html_page(name)：送出 static/ 的網頁，把 __SITE_URL__ 換成目前對外網址 (LINE 抓 og:image 要完整網址，網址不寫死)
- 錯誤頁：static/error.html；/api/ 一律回 JSON，圖片、程式檔等不是給人看的也不回網頁
- /api/data-dates：規章、獎學金讀資料庫的更新時間；課表、二技升學、行事曆讀資料檔裡記的日期，沒有記才用檔案修改時間
"""
import json
import html
import os
from datetime import datetime

from flask import Blueprint, current_app, make_response, request
from werkzeug.exceptions import HTTPException

from .common import deps, error, ok

bp = Blueprint("campus_site_pages", __name__)
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

ERROR_TEXT = {
    400: ("這個連結怪怪的", "網址或送出的資料不完整。請回到上一頁再試一次。"),
    403: ("你不能看這一頁", "這一頁不開放給你目前的身分。換個帳號登入，或回首頁找其他功能。"),
    404: ("找不到這一頁", "網址可能打錯了，或這一頁已經搬家。可以從下面繼續。"),
    405: ("這個連結不能直接打開", "請回首頁，從功能按鈕進去。"),
    413: ("檔案太大了", "上傳的檔案總共不能超過 20 MB，請縮小後再試一次。"),
    500: ("系統暫時出了點問題", "不是你的操作有錯。請過幾分鐘再試；若一直這樣，請按「問題反映」告訴我們。"),
    503: ("系統維護中", "請稍後再回來。"),
}


def site_url():
    from .meetings import share_base
    return share_base()


def html_page(name):
    with open(os.path.join(ROOT, "static", name), encoding="utf-8") as f:
        response = make_response(f.read().replace("__SITE_URL__", html.escape(site_url())))  # 網址來自請求標頭，要跳脫
    response.headers["Content-Type"] = "text/html; charset=utf-8"
    response.headers["Cache-Control"] = "no-cache"  # 跟靜態檔一樣，每次向伺服器確認
    response.add_etag()
    return response.make_conditional(request)


def _wants_page():
    """瀏覽器直接打開網址才給錯誤頁；<img>、<script>、fetch 抓不到檔案時回一小段文字就好"""
    return request.method in ("GET", "HEAD", "POST") and "text/html" in request.headers.get("Accept", "")


def error_page(code):
    title, text = ERROR_TEXT.get(code) or ERROR_TEXT[500 if code >= 500 else 400]
    with open(os.path.join(ROOT, "static", "error.html"), encoding="utf-8") as f:
        page = f.read()
    for key, value in (("__CODE__", str(code)), ("__TITLE__", title), ("__TEXT__", text)):
        page = page.replace(key, value)
    response = make_response(page, code)
    response.headers["Cache-Control"] = "no-store"
    return response


def handle_http_error(e):
    code = e.code or 500
    if code < 400:
        return e  # 例如網址少一個 / 的自動轉址
    if request.path.startswith("/api/"):
        if e.response is not None:
            return e
        return error({404: "找不到這個功能或資料", 405: "這個功能不支援這種操作方式",
                      413: "上傳檔案太大，請確認檔案大小後再試一次",
                      500: "暫時無法載入，請稍後再試；若一直這樣，可以按頁尾的「問題反映」告訴我們"}.get(code, ERROR_TEXT.get(code, ERROR_TEXT[400])[1]), code)
    if code >= 500:
        # 錯誤細節只寫在伺服器紀錄，不給使用者看
        current_app.logger.error("頁面錯誤 %s %s：%s", request.method, request.path, getattr(e, "original_exception", None) or e)
    if _wants_page():
        return error_page(code)
    return e


# ---------- 資料更新日期 ----------

def _file_date(path, *keys):
    """資料檔裡記的日期 (keys)；沒有記就用檔案修改時間。檔案不在回傳 None"""
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        for key in keys:
            if data.get(key):
                return str(data[key])[:10]
        return datetime.fromtimestamp(os.path.getmtime(path)).strftime("%Y-%m-%d")
    except (OSError, ValueError, AttributeError):
        return None


def _db_date(table):
    """資料表最新的更新時間；資料庫沒開、還沒有 updated_at 欄位都回傳 None"""
    if table not in ("knowledge_base", "scholarships", "online_systems"):
        raise ValueError(table)
    try:
        rows = deps.fetch_db_rows(f"SELECT MAX(updated_at) AS d FROM {table}")
    except Exception:
        return None
    d = rows[0].get("d") if rows else None
    return str(d)[:10] if d else None


def data_dates():
    import timetable  # 放這裡：timetable 會用到 campus，放最上面會互相等待
    demo_rules = max((str(r.get("updated_at") or "")[:10] for r in deps.knowledge_base), default="") or None
    calendar = os.getenv("SCHOOL_CALENDAR_FILE") or os.path.join(ROOT, "school_calendar.json")
    return {
        "rules": _db_date("knowledge_base") or demo_rules,
        "scholarships": _db_date("scholarships") or _file_date(os.path.join(ROOT, "campus", "scholarship_offices.json")),
        "systems": _db_date("online_systems"),
        "timetable": _file_date(timetable.data_file(), "updated_at"),
        "twotech": _file_date(os.path.join(ROOT, "learning", "data", "twotech_115.json"), "updated_at"),
        "calendar": _file_date(calendar, "fetched_at"),
    }


@bp.route("/api/data-dates", methods=["GET"])
def get_data_dates():
    return ok(data=data_dates())


def init_app(app):
    app.register_error_handler(HTTPException, handle_http_error)
