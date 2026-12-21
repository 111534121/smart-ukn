"""LINE 帳號綁定與「我的常用功能」：讓已登入網站的使用者把自己的帳號跟 LINE 綁在一起，
之後在 LINE LIFF 頁面可以直接看/改常用功能，不用在 LIFF 裡重新輸入帳密。

綁定流程 (不接受瀏覽器自己宣稱的 LINE user id，一律要經過 LINE 官方驗證)：
1. 使用者先登入網站，呼叫 POST /api/line/bind/start 取得一組 6 碼代碼 (5 分鐘內有效)。
2. 使用者在 LINE 選單打開「設定常用功能」LIFF 頁面；頁面用 liff.getIDToken() 取得 LINE 簽過名
   的身分權杖，把代碼和權杖一起送到 POST /api/line/bind/confirm。
3. 伺服器呼叫 LINE 官方的 /oauth2/v2.1/verify，確認權杖真的是 LINE 核發、對象是我們的 LIFF
   (client_id 必須等於 LIFF ID 開頭的 channel id)，驗證通過才拿得到裡面的 LINE user id (sub)。

之後 LIFF 頁面每次打開都附上目前的 liff.getIDToken()，伺服器每次都重新驗證，
找得到對應的帳號才讀寫得到常用功能；沒有「誰都可以丟一個 user id 就看到別人設定」的問題。
"""
import json
import os
import secrets
import time
import urllib.error
import urllib.parse
import urllib.request
from io import BytesIO

import qrcode
from qrcode.image.svg import SvgPathFillImage
from flask import Blueprint, Response, request

from .common import current_user, deps, error, ok, require, store, SCHOOL_STAFF_AND_ADMIN_ROLES
from .services import get_pinned, set_pinned


bp = Blueprint("line_binding", __name__)

BIND_CODE_TTL = 300  # 5 分鐘


def _this_site():
    """代碼存在「這台」伺服器，錯誤訊息要講清楚代碼得在哪個網站拿"""
    from .site_pages import site_url
    return site_url().rstrip("/")


def _line_site():
    """LINE 官方帳號目前連到的網站 (.env 的 LINE_SITE_URL，可不填)；跟這台不同時，這裡拿的代碼在 LINE 用不了"""
    value = (os.environ.get("LINE_SITE_URL") or "").strip().rstrip("/")
    return value if value.startswith("https://") else ""


def _expired_message(site):
    return (f"這組代碼在 {site} 找不到：可能是在別的網站拿的、超過 {BIND_CODE_TTL // 60} 分鐘，或打錯了。"
            f"請用瀏覽器打開 {site} 登入 → 全部功能 →「綁定 LINE」拿新代碼，再輸入一次。")


def _user_record_for_username(username):
    """role/student_id 查詢共用：MySQL 查無此人時，不能直接當作「這個人沒有」，
    因為登入 (/api/auth/login) 本身查不到 MySQL 帳號時會退回 admin_db 的 SQLite 備援資料庫，
    這裡要跟登入用一樣的退路，不然帳號其實存在 (在 SQLite 裡)，卻被誤判成查無學號/角色。
    """
    rows = deps.fetch_db_rows("SELECT role, student_id, full_name FROM users WHERE username = %s", (username,))
    if rows:
        return rows[0]
    if rows is None:
        user = next((u for u in (deps.users or []) if u["username"] == username), None)
        return user
    try:
        import admin_db  # 延後匯入，避免跟 admin_db/app 互相匯入造成循環
        candidates = admin_db.query_db("SELECT role, student_id, full_name FROM users WHERE username = %s", (username,))
        return candidates[0] if candidates else None
    except Exception:
        return None


def _role_for_username(username):
    user = _user_record_for_username(username)
    return user["role"] if user else None


# 所有 LIFF 頁面共用這份綁定資料，但各頁面的 LIFF app 不一定都開在同一個 LINE Login
# 頻道底下（例如 2026-11 新增的「待辦通知」就是在另一個帳號管理的新頻道）。LINE 的
# token 驗證要求 client_id 必須等於簽發 token 的那個頻道，猜錯頻道整次驗證就直接失敗
# (不是「驗證成功但拿到別的 sub」)，所以這裡把目前所有已知頻道都列出來，依序試到對的為止。
_LIFF_CHANNEL_ENV_VARS = (
    "LINE_LIFF_ID", "LINE_LIFF_ID_SCHEDULE", "LINE_LIFF_ID_FAVORITES",
    "LINE_LIFF_ID_NOTICES", "LINE_LIFF_ID_TODO",
)


def _liff_channel_ids():
    seen = []
    for env_var in _LIFF_CHANNEL_ENV_VARS:
        liff_id = os.getenv(env_var, "")
        channel_id = liff_id.split("-")[0] if "-" in liff_id else ""
        if channel_id and channel_id not in seen:
            seen.append(channel_id)
    return seen


def verify_line_id_token(id_token):
    """回傳驗證過的 LINE user id (sub)；驗證失敗或未設定 LIFF ID 時回傳 None。

    同一個人在不同 LINE Login 頻道底下的 sub 不一樣，所以這裡拿到的 sub 只在
    「簽發這個 token 的那個頻道」底下有意義——跨頻道綁定不會自動互通，要在每個
    頻道各自綁定一次。"""
    if not id_token:
        return None
    for channel_id in _liff_channel_ids():
        payload = urllib.parse.urlencode({"id_token": id_token, "client_id": channel_id}).encode()
        req = urllib.request.Request("https://api.line.me/oauth2/v2.1/verify", data=payload, method="POST")
        try:
            with urllib.request.urlopen(req, timeout=10) as resp:
                data = json.loads(resp.read().decode("utf-8"))
        except (OSError, urllib.error.HTTPError, ValueError):
            continue
        sub = data.get("sub")
        if sub:
            return sub
    return None


def _bindings():
    return store.section("line_bindings", dict)  # line_user_id -> username


def username_for_line_user(line_user_id):
    with store.lock:
        return _bindings().get(line_user_id)


def is_bound(username):
    """這個帳號有沒有綁定 LINE (智慧搜尋回答「我的 LINE 綁定了嗎」用)"""
    if not username:
        return False
    with store.lock:
        return any(name == username for name in _bindings().values())


def _id_token_from_request():
    return request.headers.get("X-Line-Id-Token") or (request.get_json(silent=True) or {}).get("id_token") or ""


@bp.route("/api/line/bind/start", methods=["POST"])
@require()
def bind_start():
    u = current_user()
    username = u["username"]
    with store.lock:
        codes = store.section("line_bind_codes", dict)
        now = time.time()
        # 清掉這個人的舊代碼和過期代碼，一次只有一組有效代碼
        for old in [c for c, v in codes.items() if v["username"] == username or v["expires"] < now]:
            del codes[old]
        code = f"{secrets.randbelow(1000000):06d}"
        while code in codes:
            code = f"{secrets.randbelow(1000000):06d}"
        codes[code] = {"username": username, "expires": now + BIND_CODE_TTL}
        store.save()
        already_bound = any(name == username for name in _bindings().values())
    site, line_site = _this_site(), _line_site()
    return ok(data={"code": code, "expires_in": BIND_CODE_TTL, "already_bound": already_bound,
                    "issued_at": now, "site": site,
                    "line_site": line_site if line_site and line_site != site else None,
                    **_chat_info()})


@bp.route("/api/line/bind/status", methods=["GET"])
@require()
def bind_status():
    """網站的綁定視窗每幾秒問一次：LINE 那邊用掉代碼了沒，綁好就自動顯示完成、關掉視窗"""
    username = current_user()["username"]
    now = time.time()
    with store.lock:
        codes = store.section("line_bind_codes", dict)
        mine = [v for v in codes.values() if v["username"] == username]
        bound_at = store.section("line_bind_done", dict).get(username)
        bound = any(name == username for name in _bindings().values())
    left = max((v["expires"] - now for v in mine), default=0)
    return ok(data={"bound": bound, "bound_at": bound_at, "code_valid": left > 0, "expires_in": int(left)})


def _chat_info():
    """聊天室能不能直接輸入代碼 (官方帳號的訊息有接到本站才行) 與加好友連結"""
    from .line_bot import BOUND_TEXT, chat_ready
    oa_id = _oa_id()
    return {"chat_ready": bool(oa_id) and chat_ready(), "bound_text": BOUND_TEXT,
            "oa_url": f"https://line.me/R/ti/p/@{oa_id}" if oa_id else None}


def bind_line_user(line_user_id, code):
    """用代碼把這個 LINE 綁到帳號，回傳帳號；代碼不對或過期回 None。LIFF 頁面與聊天室輸入代碼共用"""
    with store.lock:
        codes = store.section("line_bind_codes", dict)
        entry = codes.get(code)
        if not entry or entry["expires"] < time.time():
            return None
        username = entry["username"]
        del codes[code]
        bindings = _bindings()
        for old_line_user in [lu for lu, name in bindings.items() if name == username]:
            del bindings[old_line_user]  # 一個帳號只保留最新綁定的那個 LINE 帳號
        bindings[line_user_id] = username
        store.section("line_bind_done", dict)[username] = time.time()  # 網站的綁定視窗靠這個知道綁好了
        store.save()
    return username


@bp.route("/api/line/bind/confirm", methods=["POST"])
def bind_confirm():
    data = request.get_json(silent=True) or {}
    code = str(data.get("code") or "").strip()
    line_user_id = verify_line_id_token(str(data.get("id_token") or ""))
    if not line_user_id:
        return error("LINE 驗證失敗，請從 LINE 選單重新打開這個頁面", 401)
    username = bind_line_user(line_user_id, code)
    if not username:
        return error(_expired_message(_this_site()), 400)
    return ok(message="已綁定帳號", data={"username": username, **_chat_info()})


@bp.route("/api/line/unbind", methods=["POST"])
def unbind():
    data = request.get_json(silent=True) or {}
    line_user_id = verify_line_id_token(str(data.get("id_token") or ""))
    if not line_user_id:
        return error("LINE 驗證失敗", 401)
    with store.lock:
        _bindings().pop(line_user_id, None)
        store.save()
    return ok(message="已解除綁定")


@bp.route("/api/line/menu", methods=["GET", "PUT"])
def line_menu():
    """LIFF 頁面專用：帶 X-Line-Id-Token 標頭 (或 body.id_token) 呼叫，不需要網站登入 session。"""
    line_user_id = verify_line_id_token(_id_token_from_request())
    if not line_user_id:
        return error("LINE 驗證失敗，請從 LINE 選單重新打開這個頁面", 401)
    username = username_for_line_user(line_user_id)
    if not username:
        return ok(data={"bound": False})
    role = _role_for_username(username)
    if request.method == "PUT":
        data = request.get_json(silent=True) or {}
        pinned = set_pinned(username, data.get("pinned", []))
        return ok(message="已更新常用功能", data={"bound": True, "username": username, "role": role, "pinned": pinned})
    return ok(data={"bound": True, "username": username, "role": role, "pinned": get_pinned(username, role)})


@bp.route("/api/line/schedule", methods=["GET"])
def line_schedule():
    """LIFF「我的課表」頁面專用：帶 X-Line-Id-Token 標頭呼叫；學生看自己本學期課表，
    老師看自己的授課課表 (兩邊資料來源跟欄位形狀完全不同，分開處理，不能共用學生那一套)。"""
    line_user_id = verify_line_id_token(_id_token_from_request())
    if not line_user_id:
        return error("LINE 驗證失敗，請從 LINE 選單重新打開這個頁面", 401)
    username = username_for_line_user(line_user_id)
    if not username:
        return ok(data={"bound": False})
    user = _user_record_for_username(username) or {}
    role = user.get("role")
    if role == "老師":
        from campus.facilities import load_schedule, PERIODS  # 延後匯入，避免循環 import
        teacher_name = str(user.get("full_name") or "").replace("老師", "").strip() or username
        timetable = sorted(({"weekday": s["weekday"], "period_start": s["period_start"], "period_end": s["period_end"],
                             "course_name": s["course_name"], "classroom": s["classroom"],
                             "class_name": s.get("class_name") or "重補修"}
                            for s in load_schedule() if s["teacher"] == teacher_name),
                           key=lambda s: (s["weekday"], s["period_start"]))
        if not timetable:
            return error("系統裡還沒有你的授課資料，請洽教務處建立", 404)
        return ok(data={"bound": True, "username": username, "role": role,
                        "teacher_name": teacher_name, "timetable": timetable, "periods": PERIODS})
    if role in ("學生", "家長"):
        student_id = user.get("student_id")
        if not student_id:
            return error("這個帳號沒有綁定學號，無法查詢課表", 403)
        from retake import recommendations_for  # 延後匯入，避免跟 retake 互相匯入造成循環
        report = recommendations_for(student_id)
        if not report:
            return error("查無學生資料", 404)
        return ok(data={"bound": True, "username": username, "role": role, "student": report["student"],
                        "semester": report["semester"], "schedule": report["schedule"]})
    return error("這個身分目前沒有課表可以查詢", 403)


@bp.route("/api/line/notices", methods=["GET"])
def line_notices():
    """LIFF「我的公告」頁面專用：帶 X-Line-Id-Token 標頭呼叫，綁定過的學生直接看自己的班級通知。"""
    line_user_id = verify_line_id_token(_id_token_from_request())
    if not line_user_id:
        return error("LINE 驗證失敗，請從 LINE 選單重新打開這個頁面", 401)
    username = username_for_line_user(line_user_id)
    if not username:
        return ok(data={"bound": False})
    user = _user_record_for_username(username) or {}
    role = user.get("role")
    from .messaging import load_notices  # 延後匯入，避免跟 messaging 互相匯入造成循環
    if role == "老師":
        # 老師沒有「收到的班級通知」，「我的公告」對老師來說是自己發出去的通知跟已讀狀況
        items = [{k: v for k, v in n.items() if k not in ("recipients", "read_by", "sender_username", "replies")}
                 | {"recipient_count": len(n.get("recipients", [])), "read_count": len(n.get("read_by", []))}
                 for n in load_notices(sender_username=username)]
        return ok(data={"bound": True, "username": username, "role": role, "items": items, "sent_count": len(items)})
    if role in ("學生", "家長"):
        student_id = user.get("student_id")
        if not student_id:
            return error("這個帳號沒有綁定學號，無法查詢公告", 403)
        items = [{k: v for k, v in n.items() if k not in ("recipients", "read_by", "sender_username", "replies")}
                 | {"is_read": student_id in n["read_by"], "my_reply": n.get("replies", {}).get(student_id)}
                 for n in load_notices(student_id=student_id)]
        return ok(data={"bound": True, "username": username, "role": role, "items": items,
                        "unread_count": sum(1 for i in items if not i["is_read"])})
    return error("這個身分目前沒有公告可以查詢", 403)


# ---------- 老師・行政人員專區「待辦通知」：綁定 LINE 後不用登入網站，直接看今天的課跟待處理事項 ----------

LINE_TODO_ROLES = ("老師",) + SCHOOL_STAFF_AND_ADMIN_ROLES


def _full_user_record(username):
    """跟 _user_record_for_username 一樣的 MySQL → 示範帳號 → SQLite 退路，但取整筆帳號資料：
    算待辦要用到導師班 (advised_class)、宿舍權限 (can_manage_dorm)、停用狀態 (is_active) 等欄位。"""
    rows = deps.fetch_db_rows("SELECT * FROM users WHERE username = %s", (username,))
    if rows:
        return dict(rows[0])
    if rows is None:
        user = next((u for u in (deps.users or []) if u["username"] == username), None)
        return dict(user) if user else None
    try:
        import admin_db  # 延後匯入，避免跟 admin_db/app 互相匯入造成循環
        candidates = admin_db.query_db("SELECT * FROM users WHERE username = %s", (username,))
        return dict(candidates[0]) if candidates else None
    except Exception:
        return None


def _staff_alerts_for(user):
    """用綁定帳號的身分算待辦，直接沿用網站右上角鈴鐺那支 /api/staff/alerts 的邏輯，
    LINE 跟網站看到的待辦才會一模一樣，不用維護兩套規則。

    那支 API 的權限範圍 (導師班、處室、宿舍權限…) 全部從登入 session 讀；LINE 這邊沒有網站 session，
    所以開一個獨立的請求情境、只在裡面放這個帳號的 session 資料去呼叫它。這個情境的 session 不會
    寫回瀏覽器 cookie，呼叫完就丟掉，不會讓 LINE 內建瀏覽器因此變成已登入網站。"""
    from flask import current_app, session as flask_session
    app = current_app._get_current_object()
    with app.test_request_context("/api/staff/alerts"):
        flask_session.update({
            "user_id": user.get("user_id"),
            "username": user["username"],
            "role": user["role"],
            "is_active": user.get("is_active", 1),
            "permissions": user.get("permissions"),
            "office": user.get("office") or "",
            "full_name": user.get("full_name") or "",
            "student_id": None,
            "advised_class": user.get("advised_class"),
            "can_manage_dorm": bool(user.get("can_manage_dorm")) or user["role"] in ("系統管理員", "管理員"),
        })
        result = app.view_functions["staff_alerts"]()
    response, status = result if isinstance(result, tuple) else (result, 200)
    if status != 200:
        return None
    return response.get_json().get("data", [])


def _teacher_today_classes(user, weekday):
    from campus.facilities import load_schedule, PERIODS  # 延後匯入，避免循環 import
    teacher_name = str(user.get("full_name") or "").replace("老師", "").strip()
    classes = sorted((s for s in load_schedule() if s["teacher"] == teacher_name and s["weekday"] == weekday),
                     key=lambda s: s["period_start"])
    return [{"period_start": s["period_start"], "period_end": s["period_end"],
             "start_time": PERIODS.get(int(s["period_start"]), ("", ""))[0],
             "end_time": PERIODS.get(int(s["period_end"]), ("", ""))[1],
             "course_name": s["course_name"], "classroom": s["classroom"],
             "class_name": s.get("class_name") or "重補修"} for s in classes]


@bp.route("/api/line/todo", methods=["GET"])
def line_todo():
    """LIFF「待辦通知」頁面專用：帶 X-Line-Id-Token 標頭呼叫。老師看今天的課 + 待審假單、學業預警、
    關懷追蹤、未收齊回條；教職員看全校待審假單、教室借用、行政案件等。內容跟網站鈴鐺完全一致。"""
    line_user_id = verify_line_id_token(_id_token_from_request())
    if not line_user_id:
        return error("LINE 驗證失敗，請從 LINE 選單重新打開這個頁面", 401)
    username = username_for_line_user(line_user_id)
    if not username:
        return ok(data={"bound": False})
    user = _full_user_record(username)
    if not user:
        return error("找不到綁定的帳號，請回網站重新綁定 LINE", 404)
    if user.get("is_active") is not None and int(user["is_active"]) == 0:
        return error("此帳號已停用，請洽系統管理員", 403)
    role = user.get("role")
    if role not in LINE_TODO_ROLES:
        return error("待辦通知是老師・行政人員專用，這個身分沒有待辦可以查詢", 403)
    items = _staff_alerts_for(user)
    if items is None:
        return error("這個帳號目前沒有待辦可以查詢", 403)

    from datetime import datetime, timedelta, timezone
    now = datetime.now(timezone(timedelta(hours=8)))
    data = {"bound": True, "username": username, "role": role, "full_name": user.get("full_name") or username,
            "today": now.date().isoformat(), "items": items, "count": len(items)}
    if role == "老師":
        data["advised_class"] = user.get("advised_class") or ""
        data["today_classes"] = _teacher_today_classes(user, now.isoweekday())
    return ok(data=data)


# ---------- LINE 官方帳號加好友：QR Code 與連結，公開資訊，不含任何登入狀態 ----------

def _oa_id():
    raw = os.getenv("LINE_OA_ID", "").strip().lstrip("@")
    return raw or None


@bp.route("/api/line/oa", methods=["GET"])
def line_oa():
    oa_id = _oa_id()
    url = f"https://line.me/R/ti/p/@{oa_id}" if oa_id else None
    return ok(data={"ready": bool(oa_id), "add_friend_url": url,
                    "qr_url": "/api/line/oa-qr.svg" if oa_id else None})


@bp.route("/api/line/oa-qr.svg", methods=["GET"])
def line_oa_qr():
    oa_id = _oa_id()
    if not oa_id:
        return error("LINE 官方帳號尚未設定", 409)
    qr = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M, box_size=8, border=4)
    qr.add_data(f"https://line.me/R/ti/p/@{oa_id}")
    qr.make(fit=True)
    output = BytesIO()
    qr.make_image(image_factory=SvgPathFillImage).save(output)
    response = Response(output.getvalue(), mimetype="image/svg+xml")
    response.headers["Cache-Control"] = "no-store"
    response.headers["Content-Disposition"] = 'inline; filename="smart-ukn-line-oa-qr.svg"'
    response.headers["X-Content-Type-Options"] = "nosniff"
    return response
