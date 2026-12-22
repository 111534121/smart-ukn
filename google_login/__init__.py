"""
用 Google 帳號登入 (先綁定再用)

1. 學校 Google 信箱直接登入 (12/14)：學生用「學號@stu.ukn.edu.tw」、老師／行政人員用「帳號@ukn.edu.tw」，
   第一次登入就自動綁定，不用先用學號登入。條件全部要符合才算：
   - Google 驗證過信箱 (email_verified)，而且帳號由學校的 Google Workspace 管理 (id_token 的 hd 是學校網域)
     → 自己用學校信箱去註冊的一般 Google 帳號沒有 hd，不算
   - 學生：信箱 @ 前面是學號、系統裡有這個學號的學生帳號
   - 老師／行政人員：信箱 @ 前面跟系統帳號一樣；管理員帳號不自動對應 (一定要先綁定)
2. 個人 Gmail：先用學號／帳號密碼登入，到「全部功能」頁按「綁定 Google 帳號」→ 回到 /auth/google/callback，
   把這個 Google 帳號 (sub，Google 給的固定編號) 綁到目前登入的帳號；之後就能直接用 Google 登入
3. 沒綁過、也不是學校信箱的 Google 帳號一律不能登入 (不會因為信箱長得像學號就讓人登進別人的帳號)
4. 訪客 (12/22)：登入頁「訪客」分頁按 Google 登入 (mode=visitor) → 任何 Google 帳號都可以，但一律只是「訪客」身分，
   跟填訪客登記一樣 (deps.start_visitor)；不查綁定、不對學校帳號，所以不會因此看到學生、老師的資料

安全：
- state 隨機產生存在 session，回來時比對，防止別人把他的 Google 帳號偷綁到你的帳號 (CSRF)
- 用授權碼向 Google 換 id_token，再交給 Google 的 tokeninfo 驗證簽章；aud 必須是我們的用戶端 ID、
  iss 必須是 Google、信箱要驗證過，才採用裡面的 sub
- 綁定資料存在 campus_store.json 的 google_bindings：{sub: {username, email, linked_at}}，跟 LINE 綁定同一個檔案

設定 (.env)：GOOGLE_CLIENT_ID、GOOGLE_CLIENT_SECRET；沒設定時按鈕顯示「尚未設定」，其他功能不受影響。
GOOGLE_STUDENT_DOMAINS (預設 stu.ukn.edu.tw)、GOOGLE_STAFF_DOMAINS (預設 ukn.edu.tw)、
GOOGLE_SCHOOL_HD (學校 Workspace 網域，預設兩個都算) 可以改；任一個設成空白就關掉那種自動對應。
GOOGLE_REDIRECT_URI 可選，沒填就用目前網址的 /auth/google/callback (經過 ngrok 時自動用 https)。

app.py 呼叫 google_login.init_app(app, deps)；deps 提供 load_user(username)、login_blocked_reason(record)、
start_session(record, remember) → 前端使用者資料 (含 workbench_url)、write_audit_log。
"""
import json
import logging
import os
import re
import secrets
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime
from types import SimpleNamespace

from flask import Blueprint, jsonify, redirect, request, session

bp = Blueprint("google_login", __name__)
deps = SimpleNamespace()
log = logging.getLogger(__name__)

AUTH_URL = "https://accounts.google.com/o/oauth2/v2/auth"
TOKEN_URL = "https://oauth2.googleapis.com/token"
TOKENINFO_URL = "https://oauth2.googleapis.com/tokeninfo"
GOOGLE_ISSUERS = ("accounts.google.com", "https://accounts.google.com")
STAFF_AUTO_ROLES = ("老師", "行政人員")  # 管理員不自動對應，一定要先綁定
TIMEOUT_SECONDS = 10


def init_app(app, app_deps):
    deps.__dict__.update(app_deps.__dict__)
    app.register_blueprint(bp)


def client_id():
    return os.getenv("GOOGLE_CLIENT_ID", "").strip()


def client_secret():
    return os.getenv("GOOGLE_CLIENT_SECRET", "").strip()


def enabled():
    return bool(client_id() and client_secret())


def redirect_uri():
    fixed = os.getenv("GOOGLE_REDIRECT_URI", "").strip()
    if fixed:
        return fixed
    # 經過 ngrok 時 Flask 看到的是 http，但 Google 那邊登記的是 https 網址，要照外面實際的協定
    scheme = request.headers.get("X-Forwarded-Proto", request.scheme).split(",")[0].strip()
    host = request.headers.get("X-Forwarded-Host", request.host).split(",")[0].strip()
    return f"{scheme}://{host}/auth/google/callback"


# ---------- 綁定資料 ----------

def _bindings():
    from campus.common import store
    return store.section("google_bindings", dict)


def binding_for_user(username):
    from campus.common import store
    key = str(username or "").lower()
    with store.lock:
        return next(({"sub": sub, **b} for sub, b in _bindings().items() if str(b.get("username", "")).lower() == key), None)


def _bind(sub, username, email):
    from campus.common import store
    key = str(username).lower()
    with store.lock:
        data = _bindings()
        for old in [s for s, b in data.items() if str(b.get("username", "")).lower() == key]:
            data.pop(old)  # 一個帳號只綁一個 Google 帳號：換綁時舊的拿掉
        data[sub] = {"username": username, "email": email, "linked_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
        store.save()


def _unbind(username):
    from campus.common import store
    key = str(username).lower()
    with store.lock:
        data = _bindings()
        gone = [s for s, b in data.items() if str(b.get("username", "")).lower() == key]
        for s in gone:
            data.pop(s)
        if gone:
            store.save()
        return bool(gone)


def mask_email(email):
    """畫面上只顯示 ab***@gmail.com，避免旁人看到完整信箱"""
    name, _, domain = str(email or "").partition("@")
    return f"{name[:2]}***@{domain}" if domain else ""


# ---------- 跟 Google 溝通 ----------

def _http_json(url, data=None):
    body = urllib.parse.urlencode(data).encode() if data else None
    req = urllib.request.Request(url, data=body, headers={"Accept": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT_SECONDS) as res:
            return json.loads(res.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        log.warning("Google 回應錯誤 %s：%s", e.code, e.read()[:300])
        return None
    except (urllib.error.URLError, TimeoutError, ValueError) as e:
        log.warning("連不到 Google：%s", e)
        return None


def exchange_code(code, uri):
    """授權碼 → id_token → 交給 Google 驗證；回傳 {sub, email} 或 None"""
    token = _http_json(TOKEN_URL, {"code": code, "client_id": client_id(), "client_secret": client_secret(),
                                   "redirect_uri": uri, "grant_type": "authorization_code"})
    if not token or not token.get("id_token"):
        return None
    info = _http_json(f"{TOKENINFO_URL}?{urllib.parse.urlencode({'id_token': token['id_token']})}")
    return verified_identity(info)


def verified_identity(info):
    """tokeninfo 的結果要對象是我們、Google 核發、信箱已驗證，才採用"""
    if not info or info.get("aud") != client_id() or info.get("iss") not in GOOGLE_ISSUERS:
        return None
    if str(info.get("email_verified")).lower() != "true" or not info.get("sub"):
        return None
    out = {"sub": str(info["sub"]), "email": str(info.get("email") or "")}
    if info.get("name"):  # 訪客登入有要 profile 權限才有
        out["name"] = str(info["name"])[:50]
    if info.get("hd"):  # Google Workspace (學校) 管理的帳號才有
        out["hd"] = str(info["hd"]).lower()
    return out


def _domains(name, default):
    return {d.strip().lower() for d in os.getenv(name, default).split(",") if d.strip()}


def school_record(identity):
    """學校 Google 信箱 → 對應的帳號資料 (直接登入用)；對不到回 None"""
    email = str(identity.get("email") or "").strip().lower()
    local, _, domain = email.partition("@")
    hd_ok = _domains("GOOGLE_SCHOOL_HD", "ukn.edu.tw,stu.ukn.edu.tw")
    if not local or not domain or identity.get("hd") not in hd_ok:
        return None
    if domain in _domains("GOOGLE_STUDENT_DOMAINS", "stu.ukn.edu.tw"):
        # 學號：康寧是 9 碼數字 (111534130)；示範帳號是英文字母開頭 (S112001)
        if not re.fullmatch(r"[a-z]?\d{6,9}", local):
            return None
        record = deps.find_student_user(local.upper()) if hasattr(deps, "find_student_user") else None
        return record if record and record.get("role") == "學生" else None
    if domain in _domains("GOOGLE_STAFF_DOMAINS", "ukn.edu.tw"):
        if not re.fullmatch(r"[a-z0-9._-]{2,40}", local):
            return None
        record = deps.load_user(local)
        role = (record or {}).get("role")
        return record if role in STAFF_AUTO_ROLES else None
    return None


# ---------- 路由 ----------

def _back_for(mode):
    """各模式出錯時回哪裡：綁定回「全部功能」、訪客回登入頁的訪客分頁、一般登入回登入頁"""
    return {"link": "/#tab-allservices", "visitor": "/login?tab=visitor"}.get(mode, "/login")


def _back(path, **params):
    """參數要放在 # 前面：/?google_linked=...#tab-allservices"""
    base, _, frag = path.partition("#")
    query = "&".join(p for p in (base.partition("?")[2], urllib.parse.urlencode(params)) if p)
    base = base.partition("?")[0]
    return redirect(base + ("?" + query if query else "") + (f"#{frag}" if frag else ""))


@bp.route("/api/auth/google/status", methods=["GET"])
def status():
    """登入頁看要不要顯示可用的按鈕；登入後看自己綁了哪個 Google 帳號"""
    linked = binding_for_user(session.get("username")) if "username" in session else None
    return jsonify({"status": "success", "enabled": enabled(),
                    "linked": {"email": mask_email(linked["email"]), "linked_at": linked["linked_at"]} if linked else None}), 200


@bp.route("/auth/google/start", methods=["GET"])
def start():
    """?mode=login (登入頁)、mode=link (登入後綁定) 或 mode=visitor (登入頁訪客分頁，只給訪客身分)；跳到 Google 同意畫面"""
    mode = request.args.get("mode") if request.args.get("mode") in ("link", "visitor") else "login"
    back = _back_for(mode)
    if not enabled():
        return _back(back, google_error="系統還沒設定 Google 登入，請先用學號登入")
    if mode == "link" and "username" not in session:
        return _back("/login", google_error="請先用學號登入，再到「全部功能」綁定 Google 帳號")
    state = secrets.token_urlsafe(24)
    session["google_oauth"] = {"state": state, "mode": mode, "remember": request.args.get("remember") == "1"}
    # 訪客要顯示名字，多要 profile (只有名字跟大頭照網址，不含其他資料)
    params = {"client_id": client_id(), "redirect_uri": redirect_uri(), "response_type": "code",
              "scope": "openid email profile" if mode == "visitor" else "openid email",
              "state": state, "prompt": "select_account"}
    return redirect(f"{AUTH_URL}?{urllib.parse.urlencode(params)}")


@bp.route("/auth/google/callback", methods=["GET"])
def callback():
    pending = session.pop("google_oauth", None) or {}
    mode = pending.get("mode", "login")
    back = _back_for(mode)
    if request.args.get("error"):
        return _back(back, google_error="已取消 Google 登入")
    if not pending or not secrets.compare_digest(str(request.args.get("state", "")), str(pending.get("state", ""))):
        return _back(back, google_error="登入逾時或連結無效，請再按一次")
    identity = exchange_code(request.args.get("code", ""), redirect_uri()) if request.args.get("code") else None
    if not identity:
        return _back(back, google_error="無法向 Google 確認身分，請稍後再試")

    if mode == "visitor":
        # 訪客：不查綁定、不對學校帳號，就算這個 Google 帳號綁過學生帳號也只給訪客身分
        if not hasattr(deps, "start_visitor"):
            return _back(back, google_error="目前不開放用 Google 帳號以訪客身分登入，請填寫訪客登記")
        blocked = deps.start_visitor(identity)
        if blocked:
            return _back(back, google_error=blocked)
        return redirect("/")

    if mode == "link":
        username = session.get("username")
        if not username:
            return _back("/login", google_error="登入已過期，請重新登入後再綁定")
        with_sub = _bindings().get(identity["sub"])
        if with_sub and str(with_sub.get("username", "")).lower() != str(username).lower():
            return _back(back, google_error="這個 Google 帳號已經綁定其他帳號，請先從那個帳號解除綁定")
        _bind(identity["sub"], username, identity["email"])
        deps.write_audit_log("google_bindings", username, "新增", after={"email": mask_email(identity["email"])})
        return _back(back, google_linked=mask_email(identity["email"]))

    bound = _bindings().get(identity["sub"])
    record = deps.load_user(bound["username"]) if bound else None
    if not record:
        # 學校 Google 信箱 (學號@stu.ukn.edu.tw、帳號@ukn.edu.tw)：直接對到帳號，第一次登入順便綁定
        record = school_record(identity)
        if record:
            _bind(identity["sub"], record["username"], identity["email"])
            deps.write_audit_log("google_bindings", record["username"], "新增",
                                 after={"email": mask_email(identity["email"]), "via": "學校信箱自動綁定"})
    if not record:
        return _back("/login", google_error=f"這個 Google 帳號 ({mask_email(identity['email'])}) 還沒綁定。"
                                            "請改用學校信箱 (學號@stu.ukn.edu.tw) 登入；個人 Gmail 要先用學號登入，到「全部功能」按「綁定 Google 帳號」")
    blocked = deps.login_blocked_reason(record)
    if blocked:
        return _back("/login", google_error=blocked[0])
    user = deps.start_session(record, pending.get("remember") is True)
    return redirect(user.get("workbench_url") or "/")


@bp.route("/api/auth/google/unlink", methods=["POST"])
def unlink():
    if "username" not in session:
        return jsonify({"status": "error", "message": "請先登入"}), 401
    if not _unbind(session["username"]):
        return jsonify({"status": "error", "message": "這個帳號沒有綁定 Google 帳號"}), 404
    deps.write_audit_log("google_bindings", session["username"], "刪除")
    return jsonify({"status": "success", "message": "已解除 Google 帳號綁定，之後只能用學號密碼登入"}), 200
