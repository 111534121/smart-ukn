import os
try:
    # pyrefly: ignore[missing-import]
    from dotenv import load_dotenv
except ImportError:
    load_dotenv = None
if load_dotenv:
    load_dotenv()  # 有安裝 python-dotenv 時讀取專案根目錄的 .env

# pyrefly: ignore[missing-import]
from flask import Flask, request, jsonify, session, redirect, send_from_directory, make_response, Response, has_request_context
from flask_cors import CORS
# pyrefly: ignore [missing-import]
from werkzeug.security import check_password_hash
# pyrefly: ignore [missing-import]
from werkzeug.utils import secure_filename
from functools import wraps
# pyrefly: ignore [missing-import]
import mysql.connector
import re
import sys
import json
import uuid
import csv
import threading
import time
from collections import deque
from io import StringIO
from datetime import date, datetime, timedelta
from attendance.sources import MemoryAttendanceSource, MySQLAttendanceSource, VALID_TYPES as ATTENDANCE_TYPES
from attendance.policy import summarize_attendance
from attendance.notify import send_pending_notifications, get_mailer, campus_email, NOTIFY_SUBJECT
from dashboard.sources import MemoryDashboardSource, MySQLDashboardSource, PersonalScheduleSnapshotSource, PlannedCoursesSource
from dashboard.official_schedule_snapshot import has_snapshot as has_schedule_snapshot
from dashboard.summary import build_dashboard
from dashboard import demo_data as dashboard_demo
from scholarship_demo import DEMO_SCHOLARSHIPS, DEMO_SCHOLARSHIP_PROFILES
import preferences
from school_calendar import sync as school_calendar_sync
from school_calendar.actions import match_actions as match_calendar_actions
from moodle_sync.client import MoodleClient, MoodleError, get_token as get_moodle_token
from moodle_sync.assignments import MoodleMergedSource, MoodleAssignmentsOnly, get_cached_assignments, clear_cache as clear_moodle_cache
from moodle_sync.store import MoodleLinkStore
from curriculum.audit import load_curriculum, audit as audit_curriculum

# 設定 Windows 終端輸出為 UTF-8
if sys.stdout and hasattr(sys.stdout, 'reconfigure'):
    try: sys.stdout.reconfigure(encoding='utf-8')
    except Exception: pass
if sys.stderr and hasattr(sys.stderr, 'reconfigure'):
    try: sys.stderr.reconfigure(encoding='utf-8')
    except Exception: pass

# ==========================================
# Smart UKN 康寧大學智慧校園服務平台 - 後端核心 (3NF & 7 大升級模組)
# ==========================================

app = Flask(
    __name__,
    static_folder="static",
    static_url_path=""
)
# 12/27 省流量：gzip 壓縮 HTML／JS／CSS／JSON，靜態檔加快取標頭 (最先註冊 = 最後執行，其他 after_request 改完才壓)
import http_compression
http_compression.init_app(app)
# 12/27 改版自動換網址：HTML 裡的 /js、/css 網址自動加 ?v=檔案內容雜湊，HTML 不長時間快取 (後註冊先執行，換完才壓縮)
import asset_version
asset_version.init_app(app)
def load_secret_key():
    """SECRET_KEY 環境變數優先；未設定時第一次啟動產生隨機金鑰存到 data/.secret_key (已 gitignore)，重啟後登入狀態不會失效"""
    if os.getenv("SECRET_KEY"):
        return os.getenv("SECRET_KEY")
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", ".secret_key")
    try:
        with open(path, encoding="utf-8") as f:
            key = f.read().strip()
        if key:
            return key
    except FileNotFoundError:
        pass
    os.makedirs(os.path.dirname(path), exist_ok=True)
    key = uuid.uuid4().hex + uuid.uuid4().hex
    with open(path, "w", encoding="utf-8") as f:
        f.write(key)
    return key

app.secret_key = load_secret_key()
# 登入時勾選「記住我」(自己的電腦)：30 天內不用再登入 (session.permanent)。
# 沒勾：瀏覽器關掉就失效。12/24 拿掉閒置自動登出 (不會因為太久沒操作被登出)
app.permanent_session_lifetime = timedelta(days=30)
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SECURE"] = os.getenv("SESSION_COOKIE_SECURE") == "1"
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
app.config["SESSION_REFRESH_EACH_REQUEST"] = True
# 上傳檔案總大小上限 (20MB)：避免單一請求夾帶過大檔案耗盡記憶體/硬碟 (例如手機掃描 PDF 動輒幾十MB)
app.config["MAX_CONTENT_LENGTH"] = 20 * 1024 * 1024

# 前端與 API 同一個網域時不需要 CORS；另有前端網域時以 CORS_ORIGINS (逗號分隔) 指定，
# 不可開放所有網域攜帶 session cookie，否則任何網站都能以登入者身分呼叫 API
CORS_ORIGINS = [o.strip() for o in os.getenv("CORS_ORIGINS", "").split(",") if o.strip()]
if CORS_ORIGINS:
    CORS(app, origins=CORS_ORIGINS, supports_credentials=True)

# 404、413、500 等錯誤：/api/ 回 JSON、其他給友善的錯誤頁 (campus/site_pages.py)

# 檔案上傳設定 (支援 PDF 檔與證照、比賽照片)
UPLOAD_FOLDER = os.getenv("UPLOAD_DIR", os.path.join(os.path.dirname(os.path.abspath(__file__)), "static", "uploads"))
FORMS_FOLDER = os.getenv("FORMS_DIR", os.path.join(os.path.dirname(os.path.abspath(__file__)), "static", "forms"))
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(FORMS_FOLDER, exist_ok=True)
ALLOWED_EXTENSIONS = {"pdf", "png", "jpg", "jpeg", "webp", "svg"}

def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS

# 副檔名 → 檔頭：只看副檔名會被「把 .exe 改名成 .pdf」騙過
FILE_SIGNATURES = {"pdf": (b"%PDF",), "png": (b"\x89PNG",), "jpg": (b"\xff\xd8\xff",), "jpeg": (b"\xff\xd8\xff",)}

def file_signature_ok(file_obj, ext):
    """看檔案開頭幾個位元組是不是真的跟副檔名一樣 (PDF/PNG/JPG/WEBP/SVG)；看完把讀取位置歸零"""
    try:
        head = file_obj.stream.read(64)
        file_obj.stream.seek(0)
    except Exception:
        return False
    if ext == "webp":
        return head[:4] == b"RIFF" and head[8:12] == b"WEBP"
    if ext == "svg":
        return head.lstrip()[:1] == b"<"
    return any(head.startswith(sig) for sig in FILE_SIGNATURES.get(ext, ()))

def past_date_error(value, label):
    """防呆：日期要是 YYYY-MM-DD、不能是未來 (證照取得日、得獎日這種已經發生的事)。沒問題回傳 None"""
    try:
        d = datetime.strptime(str(value or "").strip(), "%Y-%m-%d").date()
    except ValueError:
        return f"{label}格式須為 YYYY-MM-DD"
    if d > date.today():
        return f"{label}不能是未來的日期"
    if d.year < 1950:
        return f"{label}太早了，請確認年份"
    return None

def server_error(action, e):
    """寫入失敗：詳細原因只留在伺服器紀錄，不給使用者看 (資料庫錯誤原文會露出表格名稱、帳號、主機)"""
    app.logger.error("%s", action, exc_info=e)
    return jsonify({"status": "error", "message": f"{action}，請稍後再試；一直失敗請聯絡系統管理員"}), 500


def save_uploaded_file(file_obj, prefix="file"):
    """安全儲存上傳之 PDF 或照片檔案並回傳 (relative_url, original_filename, file_type)"""
    if not file_obj or not file_obj.filename:
        return None, None, None
    raw_name = file_obj.filename
    basename = os.path.basename(raw_name)
    if not allowed_file(basename):
        return None, None, None
    ext = basename.rsplit(".", 1)[1].lower()
    ext = next(x for x in ALLOWED_EXTENSIONS if x == ext)  # 存檔名稱只用清單裡的副檔名，不用使用者送來的字
    if not file_signature_ok(file_obj, ext):
        return None, None, None
    unique_name = f"{prefix}_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{uuid.uuid4().hex[:6]}.{ext}"
    target_path = os.path.join(UPLOAD_FOLDER, unique_name)
    file_obj.save(target_path)
    file_type = "pdf" if ext == "pdf" else "image"
    relative_url = f"/uploads/{unique_name}"
    return relative_url, basename, file_type

SEALS_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "seals")
os.makedirs(SEALS_FOLDER, exist_ok=True)

@app.route("/uploads/<path:filename>")
def serve_uploaded_file(filename):
    """安全提供靜態上傳檔案與 PDF 在線預覽"""
    response = send_from_directory(UPLOAD_FOLDER, filename)
    if filename.lower().endswith(".svg"):  # SVG 裡可以藏程式，直接打開時一律不執行
        response.headers["Content-Security-Policy"] = "default-src 'none'; style-src 'unsafe-inline'; img-src data:; sandbox"
    response.headers["X-Content-Type-Options"] = "nosniff"
    return response

@app.route("/favicon.ico")
def favicon():
    """瀏覽器自己來找的網站小圖示 (頁面沒寫 <link rel="icon"> 時)；用首頁同一張圖"""
    response = send_from_directory(os.path.join(app.static_folder, "img"), "icon-192.png", mimetype="image/png")
    response.headers["Cache-Control"] = "public, max-age=86400"
    return response

@app.route("/seals/<path:filename>")
def serve_seal_file(filename):
    """安全提供教師與行政印章圖檔"""
    return send_from_directory(SEALS_FOLDER, filename)

@app.route("/api/user/seal", methods=["GET", "POST"])
def user_seal_endpoint():
    """查詢與上傳儲存使用者（教師／行政）之電子印章至 user_seals 資料表與 data/seals/"""
    if "username" not in session:
        return jsonify({"status": "error", "message": "請先登入系統"}), 401
    import admin_db
    username = session.get("username")
    role = session.get("role")

    if request.method == "GET":
        requested_user = request.args.get("username", username)
        # 僅管理員/行政人員可查閱他人印章
        if requested_user != username and role not in STAFF_AND_ADMIN_ROLES:
            return jsonify({"status": "error", "message": "無權限查看其他人員之印章"}), 403
        seal = admin_db.get_user_seal(requested_user)
        if not seal:
            return jsonify({"status": "success", "has_seal": False, "data": None}), 200
        return jsonify({
            "status": "success",
            "has_seal": True,
            "data": {**seal, "seal_url": f"/seals/{seal['seal_filename']}"}
        }), 200

    if role not in TEACHER_AND_STAFF_ROLES:
        return jsonify({"status": "error", "message": "僅限教師與行政人員上傳印章"}), 403

    file_obj = request.files.get("seal_file") or request.files.get("file")
    if not file_obj or not file_obj.filename:
        return jsonify({"status": "error", "message": "請選擇印章圖檔"}), 400

    raw_name = file_obj.filename
    basename = os.path.basename(raw_name)
    ext = basename.rsplit(".", 1)[1].lower() if "." in basename else ""
    if ext not in ("png", "jpg", "jpeg", "svg"):
        return jsonify({"status": "error", "message": "印章格式僅支援 PNG、JPG 或 SVG"}), 400

    unique_name = f"{username}_seal_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{uuid.uuid4().hex[:4]}.{ext}"
    target_path = os.path.join(SEALS_FOLDER, unique_name)
    file_obj.save(target_path)
    file_size = os.path.getsize(target_path)
    mime_type = "image/png" if ext == "png" else ("image/svg+xml" if ext == "svg" else "image/jpeg")

    admin_db.save_user_seal(username, unique_name, original_filename=basename, file_size=file_size, mime_type=mime_type)
    saved_seal = admin_db.get_user_seal(username)
    return jsonify({
        "status": "success",
        "message": "印章已成功儲存至資料庫",
        "data": {**saved_seal, "seal_url": f"/seals/{unique_name}"}
    }), 200

# 申辦表單下載 /forms/<code> (可列印、下載 Word、填寫範例)：見 applications 套件

# ==========================================
# 1. 資料庫連線配置
# ==========================================

DB_CONFIG = {
    "host": (os.getenv("DB_HOST") or "127.0.0.1"),
    "user": (os.getenv("DB_USER") or "root"),
    "password": os.getenv("DB_PASSWORD", ""),
    "database": (os.getenv("DB_NAME") or "smart_ukn"),
    "port": int(os.getenv("DB_PORT") or 3306),
    "charset": "utf8mb4"
}

# MySQL 連不上時，Windows 每次試連本機關閉的連接埠要等約 2 秒；
# 失敗後 DB_RETRY_SECONDS 內不再重試，直接用示範資料，避免每支 API 都卡 2 秒以上
DB_RETRY_SECONDS = 30
_db_unavailable_until = 0.0

def get_db_connection():
    """嘗試取得 MySQL 連線，若失敗回傳 None 以供示範模式無縫接管"""
    global _db_unavailable_until
    if os.getenv("MIDTERM_DEMO_DIR") or time.monotonic() < _db_unavailable_until:
        return None
    try:
        conn = mysql.connector.connect(**DB_CONFIG, connection_timeout=3)
        if conn.is_connected():
            return conn
    except Exception as e:
        # 有 30 秒冷卻時間 (DB_RETRY_SECONDS) 才會再印一次，不會洗版
        app.logger.warning("MySQL 連線失敗，接下來 %s 秒退回示範模式：%s", DB_RETRY_SECONDS, e)
    _db_unavailable_until = time.monotonic() + DB_RETRY_SECONDS
    return None

def is_db_available():
    conn = get_db_connection()
    if conn:
        conn.close()
        return True
    return False

def format_updated_at(value):
    """統一把規章的「最後更新日期」轉成 YYYY-MM-DD 字串；MySQL 回傳 datetime/date 物件，示範資料則已是字串"""
    if value is None:
        return None
    if hasattr(value, "strftime"):
        return value.strftime("%Y-%m-%d")
    return str(value)[:10]

# ==========================================
# 權限控管裝飾器
# ==========================================

ADMIN_ROLES = {"管理員", "系統管理員"}
OFFICE_STAFF_ROLES = {"教職員", "行政人員", "內容管理人員", "處室承辦", "科助"}
STAFF_AND_ADMIN_ROLES = ADMIN_ROLES | OFFICE_STAFF_ROLES
TEACHER_AND_STAFF_ROLES = STAFF_AND_ADMIN_ROLES | {"老師"}
DIRECT_STAFF_BACKEND_ROLES = ("行政人員", "內容管理人員", "處室承辦", "科助")
# 12/22：科助只進科助工作台，不再自動算成行政人員 (要給科助用的 API 自己列「科助」)
AUTO_OFFICE_ROLES = OFFICE_STAFF_ROLES - {"科助"}

def _expand_roles(roles):
    """將包含任一管理員或行政人員角色的身分集合自動展開為同等角色"""
    s = set(roles)
    if s & ADMIN_ROLES:
        s.update(ADMIN_ROLES)
    if "教職員" in s or "行政人員" in s:
        s.update(AUTO_OFFICE_ROLES)
    return s

def login_required(f):
    """限制僅已登入之使用者存取"""
    @wraps(f)
    def wrapper(*args, **kwargs):
        if "username" not in session:
            return jsonify({"status": "error", "message": "請先登入系統"}), 401
        if session.get("is_active") == 0:
            return jsonify({"status": "error", "message": "此帳號已停用，請洽系統管理員"}), 403
        return f(*args, **kwargs)
    return wrapper

def role_required(*allowed_roles):
    """限制僅特定身分角色可存取"""
    allowed_set = _expand_roles(allowed_roles)
    def decorator(f):
        @wraps(f)
        def wrapper(*args, **kwargs):
            if "username" not in session:
                return jsonify({"status": "error", "message": "請先登入系統"}), 401
            if session.get("is_active") == 0:
                return jsonify({"status": "error", "message": "此帳號已停用，請洽系統管理員"}), 403
            if session.get("role") not in allowed_set:
                return jsonify({"status": "error", "message": "權限不足，僅限特定身分存取"}), 403
            return f(*args, **kwargs)
        return wrapper
    return decorator

def write_roles_required(*allowed_roles):
    """GET 公開讀取；POST/PUT/DELETE 等寫入操作限特定身分"""
    allowed_set = _expand_roles(allowed_roles)
    def decorator(f):
        @wraps(f)
        def wrapper(*args, **kwargs):
            if request.method not in ("GET", "HEAD", "OPTIONS"):
                if "username" not in session:
                    return jsonify({"status": "error", "message": "請先登入系統"}), 401
                if session.get("is_active") == 0:
                    return jsonify({"status": "error", "message": "此帳號已停用，請洽系統管理員"}), 403
                if session.get("role") not in allowed_set:
                    return jsonify({"status": "error", "message": "權限不足"}), 403
            return f(*args, **kwargs)
        return wrapper
    return decorator

# ==========================================
# 修改紀錄 (audit_logs)：後台每次新增/修改/刪除都留下誰、何時、改了什麼 (R5)
# ==========================================

DEMO_AUDIT_LOGS = []  # 示範模式下的修改紀錄 (MySQL 連不上時使用)
_audit_log_seq = 0

def client_ip():
    """發出這次請求的電腦 IP (修改紀錄用)；不在請求中時回傳 None"""
    try:
        return request.remote_addr
    except RuntimeError:
        return None

def write_audit_log(table_name, record_id, action, before=None, after=None):
    """修改紀錄：哪張表、哪一筆、誰 (身分、IP)、什麼時候、改之前 / 改之後的內容 (JSON)"""
    global _audit_log_seq
    changed_by = session.get("full_name") or session.get("username") or "未登入"
    role = session.get("role") or "訪客"
    ip = client_ip()

    conn = get_db_connection()
    if conn:
        try:
            cursor = conn.cursor()
            values = (
                table_name, str(record_id), action, changed_by, role,
                json.dumps(before, ensure_ascii=False, default=str) if before is not None else None,
                json.dumps(after, ensure_ascii=False, default=str) if after is not None else None
            )
            try:
                cursor.execute(
                    "INSERT INTO audit_logs (table_name, record_id, action, changed_by, changed_by_role, before_json, after_json, ip_address) "
                    "VALUES (%s, %s, %s, %s, %s, %s, %s, %s)", values + (ip,))
            except Exception:
                # 舊資料庫還沒有 ip_address 欄位 (尚未重跑 init_db.py)：先照舊寫入，不讓紀錄遺失
                cursor.execute(
                    "INSERT INTO audit_logs (table_name, record_id, action, changed_by, changed_by_role, before_json, after_json) "
                    "VALUES (%s, %s, %s, %s, %s, %s, %s)", values)
            conn.commit()
            cursor.close()
            conn.close()
            return
        except Exception:
            if conn: conn.close()

    _audit_log_seq += 1
    DEMO_AUDIT_LOGS.append({
        "log_id": _audit_log_seq,
        "table_name": table_name,
        "record_id": str(record_id),
        "action": action,
        "changed_by": changed_by,
        "changed_by_role": role,
        "ip_address": ip,
        # 存複本，避免之後原資料被修改時連帶改到紀錄
        "before_json": json.loads(json.dumps(before, default=str)) if before is not None else None,
        "after_json": json.loads(json.dumps(after, default=str)) if after is not None else None,
        "changed_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    })

# ==========================================
# 2. 示範模式 3NF 資料引擎 (Demo Fallback Storage)
#    保證即使 MySQL 離線也能 100% 完整展示！
# ==========================================

GRADUATION_CREDIT_THRESHOLD = 220  # 五專畢業學分
GRADUATION_CERT_REQUIREMENT = 2

DEMO_DEPARTMENTS = [
    # 護理健康學院
    {"dept_id": "LTC", "dept_name": "長期照護學系", "college_name": "護理健康學院"},
    {"dept_id": "ECE", "dept_name": "嬰幼兒保育學系", "college_name": "護理健康學院"},
    {"dept_id": "NUR", "dept_name": "護理科（五專）", "college_name": "護理健康學院"},
    {"dept_id": "OPT", "dept_name": "視光科（五專）", "college_name": "護理健康學院"},
    # 商業資訊學院
    {"dept_id": "BA", "dept_name": "企業管理學系（科、所）", "college_name": "商業資訊學院"},
    {"dept_id": "CS", "dept_name": "資訊管理科（五專）", "college_name": "商業資訊學院"},
    {"dept_id": "ANI", "dept_name": "數位影視動畫科（五專）", "college_name": "商業資訊學院"},
    {"dept_id": "ENG", "dept_name": "應用外語科（五專）", "college_name": "商業資訊學院"}
]

# 科系簡介 (供訪客/新生參考用的一般性介紹，非學校正式招生文宣)；
# 以 dept_id 對應，不存資料庫 — 跟科系主檔分開維護，資料庫連線與否都看得到同一份內容。
# 詳細課程地圖、學分數與最新公告仍以官網招生專區與系所公告為準。
DEPARTMENT_INTRO = {
    "LTC": {
        "intro": "培養具備長期照護專業知能的人才，學習老人與失能者的照護、管理與資源整合。",
        "highlights": ["長期照護概論", "老人服務與照護", "照護機構經營管理", "輔具與居家環境改善"],
        "careers": ["長照機構照護服務員／社工", "居家照顧服務", "照護機構行政管理", "考取照顧服務員等相關證照"],
    },
    "ECE": {
        "intro": "培養嬰幼兒教育與保育專業人才，兼顧教保理論與實務，重視遊戲、課程設計與親職教育。",
        "highlights": ["幼兒發展", "教保課程設計", "嬰幼兒健康與安全", "親職教育與溝通"],
        "careers": ["幼兒園教保員", "托嬰中心保育人員", "早期療育相關服務", "考取幼兒園教師證、保母證照"],
    },
    "NUR": {
        "intro": "培養具備臨床照護能力的護理人才，課程涵蓋基礎醫學、臨床護理與臨床實習。",
        "highlights": ["基本護理學", "內外科護理學", "臨床實習（醫院合作）", "健康評估與衛教"],
        "careers": ["醫院／診所護理師（需通過護理師國考）", "長照機構護理人員", "企業健康管理", "繼續升學攻讀學士學位"],
    },
    "OPT": {
        "intro": "培養驗光與視力保健專業人才，學習眼睛生理構造、驗光技術與隱形眼鏡配戴等實務。",
        "highlights": ["視光學", "驗光學與實習", "隱形眼鏡學", "雙眼視覺與視機能檢查"],
        "careers": ["眼鏡公司驗光人員（需考取驗光人員證照）", "眼科診所視光技術人員", "隱形眼鏡相關產業"],
    },
    "BA": {
        "intro": "培養企業經營管理基礎能力，涵蓋行銷、人資、財務等核心商管知識與實作專題。",
        "highlights": ["管理學", "行銷管理", "人力資源管理", "創業與專題實作"],
        "careers": ["企業行政／人資／行銷企劃", "門市與連鎖業管理", "自行創業", "繼續升學攻讀商管相關學位"],
    },
    "CS": {
        "intro": "結合程式設計與商業管理知識，培養能開發系統、分析資料並理解企業需求的資訊人才。",
        "highlights": ["程式設計（Python/C）", "資料庫系統", "網頁前後端開發", "畢業專題實作"],
        "careers": ["軟體工程師／網頁工程師", "資訊系統維運、技術支援", "資料分析相關職務", "考取 TQC、程式設計等相關證照"],
    },
    "ANI": {
        "intro": "培養動畫、影視後製與數位內容創作人才，課程涵蓋繪圖基礎、2D/3D動畫與剪輯製作。",
        "highlights": ["動畫原理與分鏡", "3D動畫製作", "影視剪輯與特效", "作品集實作"],
        "careers": ["動畫師／繪圖師", "影視後製與剪輯", "遊戲美術相關職務", "自由接案創作者"],
    },
    "ENG": {
        "intro": "強化英語聽說讀寫與跨文化溝通能力，並結合觀光、商務應用情境訓練。",
        "highlights": ["會話與簡報訓練", "商務英文", "觀光與導覽英語", "國際檢定輔導（多益等）"],
        "careers": ["國際業務／商務助理", "觀光旅遊相關產業", "外語補教", "繼續升學攻讀外語相關學位"],
    },
}

DEMO_STUDENTS = [
    {"student_id": "S112001", "full_name": "王小明", "dept_id": "CS", "dept_name": "資訊管理科（五專）", "admission_year": 112, "class_name": "資管五忠", "parent_phone": "0912-345-678"},
    {"student_id": "S112002", "full_name": "李美華", "dept_id": "CS", "dept_name": "資訊管理科（五專）", "admission_year": 112, "class_name": "資管五忠", "parent_phone": "0922-333-444"},
    {"student_id": "S112003", "full_name": "張建華", "dept_id": "NUR", "dept_name": "護理科（五專）", "admission_year": 112, "class_name": "護理四忠", "parent_phone": "0933-555-666"},
    {"student_id": "S112004", "full_name": "陳冠宇", "dept_id": "CS", "dept_name": "資訊管理科（五專）", "admission_year": 112, "class_name": "資管四孝", "parent_phone": "0955-222-111"},
    {"student_id": "S112005", "full_name": "林雨潔", "dept_id": "CS", "dept_name": "資訊管理科（五專）", "admission_year": 112, "class_name": "資管五忠", "parent_phone": "0966-777-888"}
]

_DEMO_PW_123456 = "123456"
_DEMO_PW_ADMIN123 = "123456"

DEMO_USERS = [
    {"user_id": 20, "username": "dorm_demo", "password_hash": _DEMO_PW_123456, "role": "行政人員", "student_id": None, "full_name": "宿舍管理示範員", "office": "學生事務處／住宿管理", "can_manage_dorm": True},
    {"user_id": 21, "username": "staff_admin", "password_hash": _DEMO_PW_123456, "role": "行政人員", "student_id": None, "full_name": "林怡君 (校務行政人員)", "office": "教務處", "permissions": "查看,建立,修改", "can_manage_dorm": False},
    {"user_id": 1, "username": "student1", "password_hash": _DEMO_PW_123456, "role": "學生", "student_id": "S112001", "full_name": "王小明"},
    {"user_id": 2, "username": "student2", "password_hash": _DEMO_PW_123456, "role": "學生", "student_id": "S112002", "full_name": "李美華"},
    {"user_id": 3, "username": "parent1", "password_hash": _DEMO_PW_123456, "role": "家長", "student_id": "S112001", "full_name": "王大明 (小明家長)"},
    # S112002 尚未開啟家長預警授權 (DEMO_PRIVACY_SETTINGS)，用來示範「家長未授權時系統不會寄信」
    {"user_id": 9, "username": "parent2", "password_hash": _DEMO_PW_123456, "role": "家長", "student_id": "S112002", "full_name": "李建國 (美華家長)"},
    {"user_id": 4, "username": "staff1", "password_hash": _DEMO_PW_123456, "role": "行政人員", "student_id": None, "full_name": "周立威 (教務處職員)"},
    {"user_id": 6, "username": "teacher1", "password_hash": _DEMO_PW_123456, "role": "老師", "student_id": None, "full_name": "彭賓鈺 老師", "dept_id": "CS", "dept_name": "資訊管理科（五專）", "advised_class": "資管五忠"},
    {"user_id": 5, "username": "admin", "password_hash": _DEMO_PW_ADMIN123, "role": "管理員", "student_id": None, "full_name": "系統超級管理員"},
    # 示範學號登入帳號 (密碼 123456，與 seed_data.py 一致)
    {"user_id": 7, "username": "S112004", "password_hash": _DEMO_PW_123456, "role": "學生", "student_id": "S112004", "full_name": "陳冠宇"},
    {"user_id": 8, "username": "S112005", "password_hash": _DEMO_PW_123456, "role": "學生", "student_id": "S112005", "full_name": "林雨潔"}
]

# 虛構的處室操作帳號；正式資料庫需執行 seed_admin_offices_demo.py 才會建立。
from campus.office_catalog import demo_accounts as office_demo_accounts
DEMO_USERS.extend({"user_id": 9100 + i, "username": u['username'], "password_hash": _DEMO_PW_123456,
                   "role": u['role'], "student_id": None, "full_name": u['full_name'],
                   "office": u['office'],  # 線上申辦：處室承辦人只能蓋自己處室的關卡
                   "can_manage_dorm": u['role'] == '住宿管理員'}
                  for i, u in enumerate(office_demo_accounts())
                  if not any(existing['username'] == u['username'] for existing in DEMO_USERS))

DEMO_CATEGORIES = [
    {"category_id": 1, "category_name": "教務學則與選課", "icon": "📖", "sort_order": 1, "subcategories": ["停修/棄修手續", "先修與擋修規定", "畢業學分資格"]},
    {"category_id": 2, "category_name": "學務生輔與請假", "icon": "📝", "sort_order": 2, "subcategories": ["學生請假辦法", "缺課扣考", "學業預警"]},
    {"category_id": 3, "category_name": "證照抵免與獎助", "icon": "🏆", "sort_order": 3, "subcategories": ["語言證照抵免", "專業證照獎勵金"]},
    {"category_id": 4, "category_name": "總務校園與設施", "icon": "🏢", "sort_order": 4, "subcategories": ["學生證補發", "停車證申請"]}
]

# 規章知識庫與口語同義詞：整理自官網正式法規 PDF，見 campus/official_rules.py
from campus.official_rules import OFFICIAL_RULES, OFFICIAL_SYNONYMS
from campus.site_pages import html_page

# 沒有 MySQL 時 (Render、離線展示) 也要答得出全校的校規與表單：接上從資料庫匯出的那一份
from campus import offline_data
OFFLINE_DATA = offline_data.load()
_category_names = {c["category_id"]: c["category_name"] for c in DEMO_CATEGORIES + OFFLINE_DATA.get("knowledge_categories", [])}

DEMO_KNOWLEDGE_BASE = offline_data.extend([dict(r) for r in OFFICIAL_RULES], [
    {**r, "category_name": _category_names.get(r["category_id"])} for r in OFFLINE_DATA.get("knowledge_base", [])],
    "id", lambda r: (r.get("official_term") or r.get("keyword"), r.get("url")))
for _category in DEMO_CATEGORIES:
    _category["subcategories"] = list(dict.fromkeys(
        r["subcategory"] for r in DEMO_KNOWLEDGE_BASE if r["category_id"] == _category["category_id"]))

DEMO_SYNONYMS = [{"synonym_id": i, "category_id": cat, "user_keyword": word, "official_term": term}
                 for i, (cat, word, term) in enumerate(OFFICIAL_SYNONYMS, start=1)]
DEMO_SYNONYMS = offline_data.extend(DEMO_SYNONYMS, OFFLINE_DATA.get("synonym_dictionary", []), "synonym_id", lambda s: s["user_keyword"])

# 課名、學分、建議修課學期依資管科「112 學年度入學五專修業科目表」(https://im.ukn.edu.tw/p/405-1028-609,c82.php)；
# 全學年課程 (例如程式設計 6 學分) 拆成上下學期各一門。科目表沒有先修規定，prerequisite_id 為擋修功能的示範設定。
# course_id 為本系統內部代碼 (校務系統的正式科目代碼見資料庫 course_map 中 7 碼的課程)
DEMO_COURSES = [
    {"course_id": "CS101", "course_name": "程式設計(一)", "credits": 3, "prerequisite_id": None, "prerequisite_name": None, "is_required": 1, "course_type": "專業必修", "dept_id": "CS", "semester_suggest": "一年級上", "description": "程式設計基礎：變數、流程控制、迴圈、陣列與函式。"},
    {"course_id": "CS102", "course_name": "程式設計(二)", "credits": 3, "prerequisite_id": "CS101", "prerequisite_name": "程式設計(一)", "is_required": 1, "course_type": "專業必修", "dept_id": "CS", "semester_suggest": "一年級下", "description": "接續程式設計(一)，練習較完整的程式題目與除錯。"},
    {"course_id": "CS201", "course_name": "資料結構", "credits": 3, "prerequisite_id": "CS102", "prerequisite_name": "程式設計(二)", "is_required": 1, "course_type": "專業必修", "dept_id": "CS", "semester_suggest": "三年級上", "description": "陣列、鏈結串列、堆疊、佇列、樹與排序搜尋。"},
    {"course_id": "CS202", "course_name": "JAVA程式語言(一)", "credits": 3, "prerequisite_id": "CS102", "prerequisite_name": "程式設計(二)", "is_required": 1, "course_type": "專業必修", "dept_id": "CS", "semester_suggest": "三年級上", "description": "Java 語法、類別與物件導向基礎。"},
    {"course_id": "CS301", "course_name": "系統分析與設計", "credits": 3, "prerequisite_id": "CS201", "prerequisite_name": "資料結構", "is_required": 1, "course_type": "專業必修", "dept_id": "CS", "semester_suggest": "三年級下", "description": "需求分析、系統規格與 UML 設計。"},
    {"course_id": "CS302", "course_name": "資料庫管理實務(SQL)", "credits": 2, "prerequisite_id": None, "prerequisite_name": None, "is_required": 1, "course_type": "專業必修", "dept_id": "CS", "semester_suggest": "三年級下", "description": "關聯式資料庫與 SQL 查詢實作。"},
    {"course_id": "CS303", "course_name": "動態網頁程式設計", "credits": 3, "prerequisite_id": "CS102", "prerequisite_name": "程式設計(二)", "is_required": 0, "course_type": "專業選修", "dept_id": "CS", "semester_suggest": "三年級上", "description": "資訊軟體開發模組選修：伺服器端網頁程式與資料庫串接。"},
    {"course_id": "CS304", "course_name": "雲端應用", "credits": 3, "prerequisite_id": None, "prerequisite_name": None, "is_required": 0, "course_type": "專業選修", "dept_id": "CS", "semester_suggest": "五年級下", "description": "資訊軟體開發模組選修：雲端服務與部署應用。"},
    {"course_id": "CS401", "course_name": "實務專題(一)", "credits": 1, "prerequisite_id": "CS301", "prerequisite_name": "系統分析與設計", "is_required": 1, "course_type": "專業必修", "dept_id": "CS", "semester_suggest": "五年級上", "description": "院定必修：分組完成資訊系統專題。"},
    {"course_id": "CS402", "course_name": "實務專題(二)", "credits": 1, "prerequisite_id": "CS401", "prerequisite_name": "實務專題(一)", "is_required": 1, "course_type": "專業必修", "dept_id": "CS", "semester_suggest": "五年級下", "description": "院定必修：專題成果報告與發表。"},
    {"course_id": "EN101", "course_name": "英文(一)", "credits": 2, "prerequisite_id": None, "prerequisite_name": None, "is_required": 1, "course_type": "共同必修", "dept_id": "CS", "semester_suggest": "一年級上", "description": "一般科目必修：英文聽說讀寫。"},
    {"course_id": "EN102", "course_name": "英文(二)", "credits": 2, "prerequisite_id": None, "prerequisite_name": None, "is_required": 1, "course_type": "共同必修", "dept_id": "CS", "semester_suggest": "一年級下", "description": "一般科目必修：英文聽說讀寫。"},
    {"course_id": "GE101", "course_name": "康寧全人教育", "credits": 2, "prerequisite_id": None, "prerequisite_name": None, "is_required": 1, "course_type": "共同必修", "dept_id": "CS", "semester_suggest": "一年級上", "description": "校定必修。"},
    {"course_id": "GE102", "course_name": "進階分類通識課程國文藝術類", "credits": 2, "prerequisite_id": None, "prerequisite_name": None, "is_required": 1, "course_type": "通識教育", "dept_id": "CS", "semester_suggest": "四年級上", "description": "進階分類通識必修，實際科目依每學期開課。"},
    {"course_id": "GE103", "course_name": "進階分類通識課程自然健康類", "credits": 2, "prerequisite_id": None, "prerequisite_name": None, "is_required": 1, "course_type": "通識教育", "dept_id": "CS", "semester_suggest": "四年級上", "description": "進階分類通識必修，實際科目依每學期開課。"}
]

# 成績的學期與上方建議修課學期一致 (112 學年度入學：一年級 = 112、三年級 = 114)
DEMO_STUDENT_CREDITS = [
    {"credit_id": 1, "student_id": "S112001", "course_id": "CS101", "semester": "112-1", "score": 85.00, "is_passed": 1},
    {"credit_id": 2, "student_id": "S112001", "course_id": "CS102", "semester": "112-2", "score": 55.00, "is_passed": 0},
    {"credit_id": 3, "student_id": "S112001", "course_id": "EN101", "semester": "112-1", "score": 78.00, "is_passed": 1},
    {"credit_id": 4, "student_id": "S112001", "course_id": "GE101", "semester": "112-1", "score": 82.00, "is_passed": 1},
    {"credit_id": 5, "student_id": "S112002", "course_id": "CS101", "semester": "112-1", "score": 92.50, "is_passed": 1},
    {"credit_id": 6, "student_id": "S112002", "course_id": "CS102", "semester": "112-2", "score": 88.00, "is_passed": 1},
    {"credit_id": 7, "student_id": "S112002", "course_id": "CS201", "semester": "114-1", "score": 85.00, "is_passed": 1},
    {"credit_id": 8, "student_id": "S112002", "course_id": "EN101", "semester": "112-1", "score": 80.00, "is_passed": 1},
    {"credit_id": 9, "student_id": "S112002", "course_id": "GE101", "semester": "112-1", "score": 90.00, "is_passed": 1},
    {"credit_id": 10, "student_id": "S112004", "course_id": "CS101", "semester": "112-1", "score": 88.00, "is_passed": 1},
    {"credit_id": 11, "student_id": "S112004", "course_id": "CS102", "semester": "112-2", "score": 91.00, "is_passed": 1},
    {"credit_id": 12, "student_id": "S112004", "course_id": "CS201", "semester": "114-1", "score": 84.00, "is_passed": 1},
    {"credit_id": 13, "student_id": "S112004", "course_id": "EN101", "semester": "112-1", "score": 80.00, "is_passed": 1},
    {"credit_id": 14, "student_id": "S112004", "course_id": "CS202", "semester": "114-1", "score": 79.00, "is_passed": 1},
    {"credit_id": 15, "student_id": "S112004", "course_id": "GE101", "semester": "112-1", "score": 86.00, "is_passed": 1},
    {"credit_id": 16, "student_id": "S112005", "course_id": "CS101", "semester": "112-1", "score": 76.00, "is_passed": 1},
    {"credit_id": 17, "student_id": "S112005", "course_id": "CS102", "semester": "112-2", "score": 68.00, "is_passed": 1},
    {"credit_id": 18, "student_id": "S112005", "course_id": "CS201", "semester": "114-1", "score": 48.00, "is_passed": 0},
    {"credit_id": 19, "student_id": "S112005", "course_id": "EN101", "semester": "112-1", "score": 81.00, "is_passed": 1},
    {"credit_id": 20, "student_id": "S112005", "course_id": "GE101", "semester": "112-1", "score": 88.00, "is_passed": 1}
]

DEMO_CHECKLISTS = [
    {
        "item_id": 1,
        "category_id": 1,
        "category_name": "課務組",
        "business_name": "學生課程停修（棄修）申請",
        "steps_json": [
            "至校務資訊系統登入『停修申請表』",
            "列印紙本停修申請單",
            "親自送請任課教師簽章同意",
            "送請班級導師及科主任簽章",
            "於第12週五前送交教務處課程與教學組核備"
        ],
        "required_docs": "停修申請單紙本、歷年成績單正本",
        "office_hours": "週一至週五 08:30 - 17:00",
        "office_location": "行政大樓 2 樓 教務處 (課程與教學組)",
        "contact_phone": "02-2632-1181 分機 323, 325",
        "form_download_url": "/forms/course_withdraw_form",
        "system_url": "http://talk.ukn.edu.tw/class_redi/class.php",
        "deadline_week_info": "第 10-12 週 (115-1：11/16-12/4，五專前三年除外)",
        "related_kb_id": 1,
        "audience": "學生"
    },
    {
        "item_id": 2,
        "category_id": 2,
        "category_name": "生輔組",
        "business_name": "學生請假申請 (病假/事假)",
        "steps_json": [
            "登入學生資訊系統填寫請假單",
            "上傳就醫證明或相關佐證文件圖檔",
            "送出後通知導師進行線上簽核",
            "請假超過3日由生輔組組長複核",
            "系統顯示審核通過即完成登錄"
        ],
        "required_docs": "健保特約就醫證明、就診收據影本",
        "office_hours": "週一至週五 08:00 - 17:30",
        "office_location": "行政大樓 1 樓 學務處生輔組",
        "contact_phone": "02-2632-1181 分機 464, 412",
        "form_download_url": "/forms/leave_application_form",
        "system_url": "https://ec.ukn.edu.tw/AskLeave/login.aspx",
        "deadline_week_info": "事假要事先請；突發或不可抗拒的情況，事後 5 日內（含假日）補請，夜間學生（含在職專班）7 日內。",
        "related_kb_id": 2,
        "audience": "學生"
    },
    {
        "item_id": 3,
        "category_id": 3,
        "category_name": "通識中心",
        "business_name": "外語證照免修與學分抵免",
        "steps_json": [  # 12/24 改線上逐關簽核 (db_migrations/0031)
            "在「證照與競賽成果」按「申請抵免」或在申辦清單按「📤 線上申請」，帶入證照資料後送出",
            "線上逐關簽核：導師 → 科主任 → 教務處註冊組",
            "成績單正本攜到通識教育中心查驗後歸還",
            "全部簽完會通知你；次學期初於歷年成績單確認抵免註記"
        ],
        "required_docs": "外語檢定成績單正本、影本、抵免申請書",
        "office_hours": "週一至週五 09:00 - 16:30",
        "office_location": "通識教育中心",
        "contact_phone": "02-2632-1181 分機 592, 598",
        "form_download_url": "/forms/english_waiver_form",
        "system_url": "http://203.71.63.13/academic/",
        "deadline_week_info": "開學日截止 (115-1：9/14，已截止)",
        "related_kb_id": 3,
        "audience": "學生"
    },
    {
        "item_id": 4,
        "category_id": 1,
        "category_name": "註冊組",
        "business_name": "學士班畢業學分資格預審",
        "steps_json": [
            "登入畢業審查系統列印學分檢核表",
            "核對科專業必修、選修與通識學分缺口",
            "確認英文畢業門檻與專題通過證明",
            "至科辦公室請科主任初審簽章",
            "送交教務處註冊組進行畢業資格決審"
        ],
        "required_docs": "歷年成績單正本、畢業學分預審表、外語通過證明",
        "office_hours": "週一至週五 08:30 - 17:00",
        "office_location": "行政大樓 2 樓 教務處 (註冊組)",
        "contact_phone": "02-2632-1181 分機 324, 312, 313",
        "form_download_url": "/forms/graduation_audit_form",
        "system_url": "http://203.71.63.13/academic/",
        "deadline_week_info": "大四第 8-16 週 (進行中)",
        "related_kb_id": 18,
        "audience": "學生"
    },
    {
        "item_id": 5,
        "category_id": 3,
        "category_name": "研發處",
        "business_name": "專業證照與競賽獲獎獎勵金申請",
        "steps_json": [
            "登入研發處證照獎勵申請平台",
            "填寫證照/競賽名稱、證書字號與發證單位",
            "上傳證書正反面與郵局存摺封面圖檔",
            "列印紙本印領清冊並親筆簽名",
            "送科辦初審後，由研究發展處審核並撥款"
        ],
        "required_docs": "證照證書影本、郵局存摺封面影本、印領清冊",
        "office_hours": "週一至週五 09:00 - 17:00",
        "office_location": "研究發展處 (先送所屬科辦)",
        "contact_phone": "02-2632-1181 分機 107, 113",
        "form_download_url": "/forms/certificate_reward_form",
        "system_url": "https://oes3.ukn.edu.tw/~license/",
        "deadline_week_info": "每學期第 1-5 週",
        "related_kb_id": 5,
        "audience": "學生"
    },
    {
        "item_id": 6,
        "category_id": 2,
        "category_name": "課外活動組",
        "business_name": "低收入戶學雜費減免暨免住宿申請",
        "steps_json": [
            "線上填寫低收入戶學雜費減免申請書暨切結書",
            "上傳有效期限內低收入戶證明書（含學生姓名與身分證字號）",
            "上傳三個月內新式戶口名簿（含詳細記事）或全戶戶籍謄本",
            "送出後依序由導師初審、學務處課外活動組審查及出納組換單",
            "核准完成後下載蓋章申請表並更換減免後學雜費繳費單"
        ],
        "required_docs": "有效期限內低收入戶證明書、三個月內新式戶口名簿或全戶戶籍謄本、家長簽名切結書（有住宿需求者加附免住宿切結書）",
        "office_hours": "週一至週五 08:30 - 17:00",
        "office_location": "行政大樓 1 樓 學務處課外活動組",
        "contact_phone": "02-2632-1181 分機 420",
        "form_download_url": "/forms/low_income_waiver_form",
        "system_url": "https://www.ukn.edu.tw/?Lang=zh-tw",
        "deadline_week_info": "每學期註冊繳費前（開學第一週補申請）",
        "related_kb_id": None,
        "audience": "學生"
    }
]

def _checklist_key(c):
    """本站自己的表單 (/forms/…) 兩邊名稱寫法不同，用網址認；其他用名稱＋網址"""
    url = str(c.get("form_download_url") or "")
    return url if url.startswith("/forms/") else (c["business_name"], url)


DEMO_CHECKLISTS = offline_data.extend(DEMO_CHECKLISTS, OFFLINE_DATA.get("checklist_items", []), "item_id", _checklist_key)

# 申辦流程勾選進度 (對應 checklist_progress 資料表；{學號: {item_id: [已完成的 step_index]}})
DEMO_CHECKLIST_PROGRESS = {
    "S112001": {1: [0, 1], 3: [0]},
    "S112005": {1: [0]}
}

# 未命中搜尋與滿意度 Demo Storage
DEMO_UNMATCHED_QUERIES = [
    {"query_id": 1, "query_text": "退費手續", "search_count": 14, "status": "待處理", "resolved_term": None, "last_searched_at": "2026-09-23 09:40:00"},
    {"query_id": 2, "query_text": "兵役緩徵", "search_count": 9, "status": "待處理", "resolved_term": None, "last_searched_at": "2026-09-22 14:15:00"},
    {"query_id": 3, "query_text": "宿舍門禁時間", "search_count": 18, "status": "待處理", "resolved_term": None, "last_searched_at": "2026-09-23 10:10:00"},
    {"query_id": 4, "query_text": "機車通行證申請", "search_count": 22, "status": "待處理", "resolved_term": None, "last_searched_at": "2026-09-23 08:30:00"},
    {"query_id": 5, "query_text": "轉系規定", "search_count": 7, "status": "待處理", "resolved_term": None, "last_searched_at": "2026-09-21 16:50:00"}
]

DEMO_SEARCH_FEEDBACK = [
    {"feedback_id": 1, "kb_id": 1, "query_text": "棄修", "is_helpful": 1, "comment": "流程很清楚，知道要去課務組了！", "created_at": "2026-09-22 11:20:00"},
    {"feedback_id": 2, "kb_id": 4, "query_text": "擋修", "is_helpful": 1, "comment": "終於知道為什麼不能選資料結構了", "created_at": "2026-09-22 13:45:00"},
    {"feedback_id": 3, "kb_id": 3, "query_text": "英文抵免", "is_helpful": 1, "comment": "感謝提供多益 550 分門檻資訊", "created_at": "2026-09-23 09:10:00"},
    {"feedback_id": 4, "kb_id": 2, "query_text": "病假", "is_helpful": 0, "comment": "希望能直接線上送假單，不想跑流程", "created_at": "2026-09-23 10:05:00"}
]

# 搜尋紀錄 (對應 search_logs 資料表；MySQL 離線時新紀錄存於記憶體)
# 範例紀錄以啟動時間往前推算，讓後台「本週搜尋次數 / 未命中率」有示範數據
_demo_log_seed = [
    ("棄修", 1), ("機車通行證申請", 0), ("英文抵免", 1), ("病假", 1), ("宿舍門禁時間", 0),
    ("擋修", 1), ("棄修", 1), ("機車通行證申請", 0), ("退費手續", 0), ("二一", 1),
    ("英文抵免", 1), ("病假", 1)
]
DEMO_SEARCH_LOGS = [
    {"id": i + 1, "query": q, "matched": m,
     "created_at": (datetime.now() - timedelta(minutes=15 * (len(_demo_log_seed) - i))).strftime("%Y-%m-%d %H:%M:%S")}
    for i, (q, m) in enumerate(_demo_log_seed)
]

DEMO_PRIVACY_SETTINGS = {
    "S112001": {"parent_alert_consent": 1, "advisor_alert_consent": 1},
    "S112002": {"parent_alert_consent": 0, "advisor_alert_consent": 1},
    "S112004": {"parent_alert_consent": 1, "advisor_alert_consent": 1}
}

DEMO_NOTIFICATION_LOG = []  # 示範模式下的獎學金/預警通知寄送紀錄 (MySQL 連不上時使用)

# 依資管科 112 學年度入學五專修業科目表：必修 181 (專業必修 117 + 院定必修 4 + 一般科目 46 + 進階通識 10 + 校定必修 4)、選修 39
DEMO_GRADUATION_REQUIREMENTS = {
    "CS": {
        "dept_id": "CS",
        "total_credits_req": 220,
        "major_required_req": 121,
        "major_elective_req": 39,
        "general_req": 60,
        "english_threshold_name": "多益測驗 550 分以上 或 通過進階實用英語檢定",
        "ethics_req": 2,
        "project_req": 2
    }
}

# 申辦期限：日期依教務處公告之「康寧大學 115 學年度行事曆」(https://daa.ukn.edu.tw/p/412-1021-846.php)
# semester_week 以 115-1 開學日 9/14 為第 1 週推算
_CLASS_SYSTEM_URL = "http://talk.ukn.edu.tw/class_redi/class.php"
_ACADEMIC_SYSTEM_URL = "http://203.71.63.13/academic/"
# 學務處就學貸款專區 (db_migrations/0013 也把資料庫那筆期限補上這個連結)
STUDENT_LOAN_URL = "https://ukn05.ukn.edu.tw/p/412-1003-858.php?Lang=zh-tw"
DEMO_DEADLINES = [
    {"deadline_id": 1, "title": "115-1 受理棄選（停修）", "category": "教務處課程與教學組", "semester_week": 10,
     "start_date": "2026-11-16", "end_date": "2026-12-04", "applies_to_role": "學生", "applies_to_dept": None,
     "related_system_url": _CLASS_SYSTEM_URL, "status_badge": "依 115 學年度行事曆",
     "description": "五專前三年除外。每學期以 2 科為限，須完成任課教師、導師與科主任簽章。"},
    {"deadline_id": 2, "title": "115-1 期中考試", "category": "教務處", "semester_week": 8,
     "start_date": "2026-11-07", "end_date": "2026-11-13", "applies_to_role": "學生", "applies_to_dept": None,
     "related_system_url": _ACADEMIC_SYSTEM_URL, "status_badge": "依 115 學年度行事曆",
     "description": "期中考成績於 11/9-11/23 上網登錄。"},
    {"deadline_id": 3, "title": "申請下學期轉系(科)、輔系及雙主修", "category": "教務處註冊組", "semester_week": 9,
     "start_date": "2026-11-09", "end_date": "2027-01-08", "applies_to_role": "學生", "applies_to_dept": None,
     "related_system_url": _ACADEMIC_SYSTEM_URL, "status_badge": "依 115 學年度行事曆",
     "description": "1/08 同時為本學期申請休學、退學截止日。"},
    {"deadline_id": 4, "title": "網路教學評量填寫", "category": "教務處", "semester_week": 14,
     "start_date": "2026-12-14", "end_date": "2026-12-20", "applies_to_role": "學生", "applies_to_dept": None,
     "related_system_url": _ACADEMIC_SYSTEM_URL, "status_badge": "依 115 學年度行事曆",
     "description": "請於期限內完成本學期每一門課的教學評量。"},
    {"deadline_id": 5, "title": "115-2 課程網路初選", "category": "教務處課程與教學組", "semester_week": 15,
     "start_date": "2026-12-21", "end_date": "2026-12-27", "applies_to_role": "學生", "applies_to_dept": None,
     "related_system_url": _CLASS_SYSTEM_URL, "status_badge": "依 115 學年度行事曆",
     "description": "下學期課程網路初選；加退選及重補修選課為 115-2 開學週 2/22-2/28。"},
    {"deadline_id": 6, "title": "115-2 學分抵免申請", "category": "教務處註冊組", "semester_week": 1,
     "start_date": "2027-02-22", "end_date": "2027-02-22", "applies_to_role": "學生", "applies_to_dept": None,
     "related_system_url": _ACADEMIC_SYSTEM_URL, "status_badge": "依 115 學年度行事曆",
     "description": "下學期開學日 2/22 截止。"},
    {"deadline_id": 7, "title": "學產基金、台北市清寒午餐補助申請", "category": "學生事務處", "semester_week": 1,
     "start_date": "2027-02-23", "end_date": "2027-03-11", "applies_to_role": "學生", "applies_to_dept": None,
     "related_system_url": "", "status_badge": "依 115 學年度行事曆",
     "description": "115 學年度第 2 學期申請期間。"},
    {"deadline_id": 8, "title": "115-1 期末考試", "category": "教務處", "semester_week": 18,
     "start_date": "2027-01-09", "end_date": "2027-01-15", "applies_to_role": "學生", "applies_to_dept": None,
     "related_system_url": _ACADEMIC_SYSTEM_URL, "status_badge": "依 115 學年度行事曆",
     "description": "學期成績 1/13-1/25 上網登錄。"},
    {"deadline_id": 9, "title": "115-2 網路加退選及重補修課程", "category": "教務處課程與教學組", "semester_week": 1,
     "start_date": "2027-02-22", "end_date": "2027-02-28", "applies_to_role": "學生", "applies_to_dept": None,
     "related_system_url": _CLASS_SYSTEM_URL, "status_badge": "依 115 學年度行事曆",
     "description": "下學期開學週辦理；先修科目不及格需重修者請在這週選課。"},
    {"deadline_id": 10, "title": "就學貸款申請、學雜費減免收件截止", "category": "學生事務處", "semester_week": 1,
     "start_date": "2027-02-01", "end_date": "2027-02-23", "applies_to_role": "學生", "applies_to_dept": None,
     "related_system_url": STUDENT_LOAN_URL, "status_badge": "依 115 學年度行事曆",
     "description": "115-2 就學貸款與學雜費減免都在 2/23 截止。"},
    {"deadline_id": 11, "title": "大學部申請本學期提前畢業", "category": "教務處註冊組", "semester_week": 1,
     "start_date": "2027-02-22", "end_date": "2027-03-05", "applies_to_role": "學生", "applies_to_dept": None,
     "related_system_url": _ACADEMIC_SYSTEM_URL, "status_badge": "依 115 學年度行事曆",
     "description": "符合提前畢業資格者，於期限內向註冊組提出申請。"},
]

# 學期校曆事項 (對應 academic_calendar 資料表，內容與 init_db.py 範例一致)
# 依「康寧大學 115 學年度行事曆」(教育部 115 年 3 月 19 日臺教高(一)字第 1150029623 號核定)
DEMO_ACADEMIC_CALENDAR = [
    {"id": 1, "event_name": "網路加退選及重補修", "start_date": "2026-09-14", "end_date": "2026-09-20", "category": "教務", "related_checklist_id": None},
    {"id": 2, "event_name": "就學貸款申請、學雜費減免收件", "start_date": "2026-09-14", "end_date": "2026-09-15", "category": "繳費", "related_checklist_id": None},
    {"id": 3, "event_name": "弱勢助學金、學產基金申請", "start_date": "2026-09-16", "end_date": "2026-10-01", "category": "獎助", "related_checklist_id": None},
    {"id": 4, "event_name": "受理棄選（停修）", "start_date": "2026-11-16", "end_date": "2026-12-04", "category": "教務", "related_checklist_id": 1},
    {"id": 5, "event_name": "網路教學評量填寫", "start_date": "2026-12-14", "end_date": "2026-12-20", "category": "教務", "related_checklist_id": None},
    {"id": 6, "event_name": "期中考試", "start_date": "2026-11-07", "end_date": "2026-11-13", "category": "教務", "related_checklist_id": None},
    {"id": 7, "event_name": "申請下學期轉系(科)、輔系及雙主修", "start_date": "2026-11-09", "end_date": "2027-01-08", "category": "教務", "related_checklist_id": None},
    {"id": 8, "event_name": "58 週年校慶典禮", "start_date": "2026-12-12", "end_date": "2026-12-12", "category": "活動", "related_checklist_id": None},
    {"id": 9, "event_name": "下學期課程網路初選", "start_date": "2026-12-21", "end_date": "2026-12-27", "category": "教務", "related_checklist_id": None},
    {"id": 10, "event_name": "期末考試", "start_date": "2027-01-09", "end_date": "2027-01-15", "category": "教務", "related_checklist_id": None},
    {"id": 11, "event_name": "寒假開始", "start_date": "2027-01-18", "end_date": "2027-01-18", "category": "活動", "related_checklist_id": None},
]

# 模擬缺曠課紀錄 (對應 attendance_records 資料表，內容與 seed_data.py 一致)
DEMO_ATTENDANCE_RECORDS = [
    {"id": 1, "student_id": "S112001", "date": "2026-09-14", "course_name": "程式設計(二)", "type": "曠課", "notified": True},
    {"id": 2, "student_id": "S112001", "date": "2026-09-15", "course_name": "PYTHON程式語言", "type": "遲到", "notified": True},
    {"id": 3, "student_id": "S112001", "date": "2026-09-16", "course_name": "程式設計(二)", "type": "曠課", "notified": True},
    {"id": 4, "student_id": "S112001", "date": "2026-09-18", "course_name": "進階分類通識課程國文藝術類", "type": "病假", "notified": True},
    {"id": 5, "student_id": "S112001", "date": "2026-09-21", "course_name": "程式設計(二)", "type": "曠課", "notified": False},
    {"id": 6, "student_id": "S112001", "date": "2026-09-23", "course_name": "程式設計(二)", "type": "曠課", "notified": False},
    {"id": 7, "student_id": "S112002", "date": "2026-09-16", "course_name": "溝通與簡報實務", "type": "病假", "notified": True},
    {"id": 8, "student_id": "S112005", "date": "2026-09-15", "course_name": "PYTHON程式語言", "type": "曠課", "notified": False},
    {"id": 9, "student_id": "S112005", "date": "2026-09-17", "course_name": "行動應用服務開發", "type": "遲到", "notified": False}
]

DEMO_CERTIFICATES = [
    {
        "cert_id": 1,
        "student_id": "S112001",
        "cert_name": "丙級電腦硬體裝修技術士",
        "issuing_org": "勞動部勞動力發展署技能檢定中心",
        "cert_number": "113-CS-004521",
        "theory_score": 82.0,
        "practical_score": 88.0,
        "cert_status": "及格發證",
        "verify_url": "https://eservice.wdasec.gov.tw/WWW/C101Q",
        "file_path": "/uploads/demo_mol_transcript.pdf",
        "file_name": "勞動部技術士技能檢定成績單.pdf",
        "file_type": "pdf",
        "issue_date": "2026-06-20",
        "created_at": "2026-06-25 10:00:00"
    },
    {
        "cert_id": 2,
        "student_id": "S112001",
        "cert_name": "乙級電腦軟體應用技術士",
        "issuing_org": "勞動部勞動力發展署技能檢定中心",
        "cert_number": "114-CS-008912",
        "theory_score": 86.5,
        "practical_score": 92.0,
        "cert_status": "及格發證",
        "verify_url": "https://eservice.wdasec.gov.tw/WWW/C101Q",
        "file_path": "/uploads/demo_mol_cert.svg",
        "file_name": "乙級技術士證書正本.svg",
        "file_type": "image",
        "issue_date": "2026-08-15",
        "created_at": "2026-08-20 14:30:00"
    },
    {
        "cert_id": 3,
        "student_id": "S112002",
        "cert_name": "TQC+ 網頁設計工程師",
        "issuing_org": "財團法人中華民國電腦技能基金會",
        "cert_number": "TQC-WD-22310",
        "theory_score": 78.0,
        "practical_score": 85.0,
        "cert_status": "及格發證",
        "verify_url": "https://www.tqc.org.tw/",
        "file_path": None,
        "file_name": None,
        "file_type": None,
        "issue_date": "2026-07-05",
        "created_at": "2026-07-10 09:00:00"
    },
    {
        "cert_id": 4,
        "student_id": "S112004",
        "cert_name": "丙級電腦硬體裝修技術士",
        "issuing_org": "勞動部勞動力發展署技能檢定中心",
        "cert_number": "113-CS-004588",
        "theory_score": 90.0,
        "practical_score": 86.0,
        "cert_status": "及格發證",
        "verify_url": "https://eservice.wdasec.gov.tw/WWW/C101Q",
        "file_path": None,
        "file_name": None,
        "file_type": None,
        "issue_date": "2026-06-20",
        "created_at": "2026-06-25 10:00:00"
    },
    {
        "cert_id": 5,
        "student_id": "S112004",
        "cert_name": "乙級電腦軟體應用技術士",
        "issuing_org": "勞動部勞動力發展署技能檢定中心",
        "cert_number": "114-CS-009010",
        "theory_score": 88.0,
        "practical_score": 90.0,
        "cert_status": "及格發證",
        "verify_url": "https://eservice.wdasec.gov.tw/WWW/C101Q",
        "file_path": None,
        "file_name": None,
        "file_type": None,
        "issue_date": "2026-08-15",
        "created_at": "2026-08-20 14:30:00"
    }
]

# 學生比賽與獲獎獎狀紀錄
DEMO_COMPETITIONS = [
    {
        "comp_id": 1,
        "student_id": "S112001",
        "competition_name": "2026 全國大專校院智慧校園物聯網創新應用競賽",
        "award_title": "第一名 (金獎)",
        "organizer": "教育部資訊及科技教育司",
        "project_name": "Smart UKN 智慧校園導引與擋修診斷系統",
        "award_date": "2026-05-18",
        "file_path": "/uploads/demo_award_cert.pdf",
        "file_name": "全國第一名獲獎獎狀.pdf",
        "file_type": "pdf",
        "created_at": "2026-05-20 11:00:00"
    },
    {
        "comp_id": 2,
        "student_id": "S112001",
        "competition_name": "第十屆北區大專跨校程式設計黑客松",
        "award_title": "佳作",
        "organizer": "中華民國電腦學會",
        "project_name": "AI 智慧法規檢索助理",
        "award_date": "2026-07-10",
        "file_path": "/uploads/demo_award_photo.svg",
        "file_name": "頒獎典禮受獎現場照片.svg",
        "file_type": "image",
        "created_at": "2026-07-12 16:20:00"
    }
]
DEMO_VISITOR_LOGS = []

# 分機依總務處「康寧大學(臺北校區)分機號碼表」(製表日期 1140617)；教務處、學務處位置依 114 學年度新生定向手冊
# 其他單位的辦公室位置官網未公告，只列單位名稱
CAMPUS_CONTACT_DIRECTORY = [
    {"office": "教務處課程與教學組", "location": "行政大樓 2 樓 教務處", "phone": "02-2632-1181 分機 323, 325", "business": "選課、停修、先修擋修、排課"},
    {"office": "教務處註冊組", "location": "行政大樓 2 樓 教務處", "phone": "02-2632-1181 分機 324, 312, 313", "business": "學籍、成績單、學分抵免、畢業審查、休退學"},
    {"office": "學務處生活輔導組", "location": "行政大樓 1 樓 學務處", "phone": "02-2632-1181 分機 464, 412", "business": "學生請假、獎懲、宿舍"},
    {"office": "學務處課外活動組", "location": "行政大樓 1 樓 學務處", "phone": "02-2632-1181 分機 420", "business": "獎助學金、就學貸款、學雜費減免、社團活動"},
    {"office": "學生輔導中心", "location": "行政大樓 1 樓", "phone": "02-2632-1181 分機 440～443（主任 440、心理師 432／442）", "business": "心理諮商、學習與生涯輔導；預約：學生資訊系統 → 學務系統 → 諮商申請系統"},
    {"office": "通識教育中心", "location": "通識教育中心", "phone": "02-2632-1181 分機 592, 598", "business": "通識課程、外語抵免"},
    {"office": "研究發展處", "location": "研究發展處", "phone": "02-2632-1181 分機 107, 113", "business": "專業證照獎勵 (先送科辦初審)、產學合作"},
    # 位置依 12/22 現場照片；分機依國際處官網
    {"office": "國際暨兩岸事務處", "location": "行政大樓 6 樓 A609", "phone": "02-2632-1181 分機 105", "business": "交換學生、境外生、國際交流"}
]

# ==========================================
# 3. 靜態網頁與首頁路由
# ==========================================

@app.route("/")
def serve_index():
    if session.get("role") == "資管科主任":
        return redirect("/im-director.html")
    if session.get("role") == "科助示範":
        return redirect("/im-office.html")
    # 系統管理員導向系統管理員後台 (/admin)；行政人員直達行政人員後台 (/staff-admin)；宿舍行政人員維持前台宿舍審核頁面
    if session.get("role") in ('系統管理員', '管理員'):
        return redirect("/admin")
    if session.get("role") in DIRECT_STAFF_BACKEND_ROLES and not session.get("can_manage_dorm"):
        return redirect(staff_landing())
    response = html_page("index.html")
    # 不給瀏覽器快取這一頁：登出後按上一頁不該看到快取住的登入前畫面 (瀏覽器端另外有 pageshow/bfcache 偵測雙重防護)
    response.headers["Cache-Control"] = "no-store"
    return response

@app.route("/login")
def serve_login():
    return html_page("login.html")

def _admin_page_guard():
    """系統管理後台只給系統管理員／管理員：沒登入去登入頁；其他身分回自己的首頁 (12/22：科助開 /admin 會看到系統管理後台的外框)"""
    role = session.get("role")
    if not role:
        return redirect("/login")
    if role not in ADMIN_ROLES:
        return redirect(staff_landing() if role in DIRECT_STAFF_BACKEND_ROLES else "/")
    return None


@app.route("/admin")
def serve_admin():
    blocked = _admin_page_guard()
    return blocked or app.send_static_file("admin.html")

_im_news_cache = (0, [], False)
_im_news_lock = threading.Lock()


@app.get("/api/im-office/news")
def im_news():
    import html
    import re
    from urllib.request import urlopen

    global _im_news_cache
    with _im_news_lock:
        expires, items, stale = _im_news_cache
        if time.monotonic() >= expires:
            try:
                with urlopen("https://im.ukn.edu.tw/", timeout=6) as response:
                    source = response.read(2000000).decode("utf-8")
                links = re.findall(r'<a\b[^>]*href="(?:https://im\.ukn\.edu\.tw)?/p/406-1028-(\d+)(?:,|%2C)r16\.php[^"]*"[^>]*>(.*?)</a>', source, re.I | re.S)
                titles = {}
                for code, markup in links:
                    title = " ".join(html.unescape(re.sub("<[^>]+>", "", markup)).split())
                    if title:
                        titles[code] = title
                if not titles:
                    raise ValueError("missing news")
                items = [dict(code=k, title=v) for k, v in titles.items()]
                stale = False
            except (OSError, ValueError):
                stale = True
            _im_news_cache = (time.monotonic() + (60 if stale else 900), items, stale)
    return jsonify(items=items, stale=stale)


def _department_students():
    import json
    from campus.class_events import room_name, ROOMS
    roster_path = os.path.join(app.root_path, "data", "im-5a.json")
    if os.getenv("MIDTERM_DEMO_DIR"):
        from im_projects.seed_midterm import TAG
        from campus.common import store
        members = {m["student_id"]: m["name"] for t in store.data.get("im_project_teams", [])
                   if t.get("fixture") == TAG for m in t["members"]}
        rows = [dict(id=sid, name=name, room="資五忠") for sid, name in members.items()]
        return rows
    if os.path.isfile(roster_path):
        with open(roster_path, encoding="utf-8") as f:
            rows = [dict(r, room=r.get("room") or "資五忠") for r in json.load(f)]
    else:
        db_rows = fetch_db_rows(
            "SELECT student_id, full_name, class_name FROM students WHERE class_name IN (%s, %s, %s, %s) ORDER BY class_name, student_id",
            ("資管五忠", "資五忠", "資管五孝", "資五孝")) or []
        rows = [dict(id=str(r["student_id"]), name=r["full_name"], room=room_name(r["class_name"])) for r in db_rows
                if room_name(r["class_name"]) in ROOMS]
    return rows


@app.get("/api/im-office/internships")
@app.get("/api/im-office/internships/<sid>/resume")
def department_internships(sid=None):
    from campus.class_events import local_assistant
    from im_projects.midterm import director
    from im_projects.department_internships import dashboard
    if not (local_assistant() or director()):
        return jsonify(error="限資管科助及科主任查詢"), 403
    return dashboard(_department_students(), sid)


def _im_roster():
    import json
    from im_projects.seed_midterm import TAG
    from campus.common import store
    path = os.path.join(app.root_path, "data", "im-5a.json")
    rows = {}
    if not os.getenv("MIDTERM_DEMO_DIR"):
        if os.path.isfile(path):
            with open(path, encoding="utf-8") as f:
                rows = {str(r["id"]): r for r in json.load(f)}
        for r in fetch_db_rows("SELECT student_id, full_name, class_name FROM students "
                               "WHERE class_name IN ('資五忠','資管五忠','資五孝','資管五孝')") or []:
            sid = str(r["student_id"])
            rows.setdefault(sid, dict(id=sid, name=r["full_name"], room=r["class_name"].replace("資管五", "資五")))
    if not rows:
        rows = {m["student_id"]: dict(id=m["student_id"], name=m["name"])
                for t in store.data.get("im_project_teams", []) if t.get("fixture") == TAG
                for m in t["members"]}
    return list(rows.values())


def _progress_scope():
    from campus.class_events import local_assistant, scope, room_name, ROOMS
    from im_projects import midterm, _teams, _member_ids
    if local_assistant() or midterm.director():
        return [dict(r, room=r.get("room") or "資五忠", relation="全科") for r in _im_roster()], None
    username = session.get("username")
    if session.get("role") != "老師" or not username:
        return None, None

    if request.args.get("scope") == "homeroom":
        import admin_db
        rooms, members = scope()
        room = room_name(session.get("advised_class") or "")
        if not room or room not in rooms:
            return [], {}
        names = {str(r["student_id"]):r["full_name"] for r in admin_db.query_db(
            "SELECT student_id, full_name FROM students WHERE class_name IN (%s,%s)",
            (room, session["advised_class"])) or []}
        names.update({str(r["id"]):r["name"] for r in _im_roster() if str(r["id"]) in members and str(r["id"]) not in names})
        return [dict(id=sid, name=names.get(sid, sid), room=room, relation="導師班")
                for sid in sorted(members) if members[sid] == room], {}

    # Confirmed assignments are bound to the account, never just a display name.
    teams = [t for t in _teams() if t.get("advisor_username") == username
             and t.get("advisor_status") == "已確認" and not t.get("demo")]
    guided = {sid for t in teams for sid in _member_ids(t)}
    if os.getenv("MIDTERM_DEMO_DIR"):
        rooms = [room_name(session.get("advised_class"))] if username == "teacher1" else []
    else:
        rooms, _ = scope()
    rows, restricted = [], {}
    for row in _im_roster():
        sid = str(row["id"])
        room = room_name(row.get("room") or "資五忠")
        homeroom = room in ROOMS and room in rooms
        if not homeroom and sid not in guided:
            continue
        if not homeroom:
            restricted[sid] = {t["id"] for t in teams if sid in _member_ids(t)}
        relation = "導師班及專題指導" if homeroom and sid in guided else "導師班" if homeroom else "專題指導"
        rows.append(dict(id=sid, name=row["name"], room=room, relation=relation))
    return rows, restricted


@app.get("/api/im-office/progress-roster")
def im_progress_roster():
    rows, _ = _progress_scope()
    if rows is None:
        return jsonify(error="無權查詢"), 403
    return jsonify(students=rows), 200, {"Cache-Control": "private, no-store"}


@app.get("/api/im-office/students/<sid>/progress")
def im_student_progress(sid):
    rows, restricted = _progress_scope()
    if rows is None:
        return jsonify(error="無權查詢"), 403
    if not any(str(r["id"]) == sid for r in rows):
        return jsonify(error="不在可查詢名冊"), 404
    from im_projects.student_progress import progress
    return jsonify(progress(sid, (restricted or {}).get(sid))), 200, {"Cache-Control": "private, no-store"}


@app.get("/api/im-office/roster")
def im_office_roster():
    """科助工作台的學生名冊 [{id, name, room}]：
    測試 (MIDTERM_DEMO_DIR) 用期中審查示範組員；有 data/im-5a.json 就用那份；都沒有就讀資料庫 students 的資管五忠／五孝
    (12/22：以前沒有 im-5a.json 時只回示範組員，正式環境變成 0 人)"""
    import json
    from campus.class_events import local_assistant, room_name, ROOMS
    if "username" not in session:
        return jsonify(error="請先登入"), 401
    if not local_assistant():
        return jsonify(error="這個帳號沒有資管科助權限"), 403
    no_store = {"Cache-Control": "private, no-store"}
    rows = _department_students()
    if os.getenv("MIDTERM_DEMO_DIR"):
        if request.args.get("include") == "advisors":
            return jsonify(students=rows, advisors={"資五忠": [], "資五孝": []}), 200, no_store
        return jsonify(rows), 200, no_store
    if request.args.get("include") == "advisors":
        if os.getenv("MIDTERM_DEMO_DIR"):
            return jsonify(students=rows, advisors={"資五忠": [], "資五孝": []}), 200, {"Cache-Control":"private, no-store"}
        import admin_db
        advisors = {"資五忠": [], "資五孝": []}
        try:
            teachers = admin_db.query_db(
                "SELECT full_name, advised_class FROM users WHERE role='老師' "
                "AND is_active=1 AND advised_class IN ('資管五忠','資五忠','資管五孝','資五孝')"
            )
            for teacher in teachers:
                advisors[room_name(teacher["advised_class"])].append(teacher["full_name"])
        except Exception:
            app.logger.exception("科助名冊無法取得導師資料")
            advisors = None
        return jsonify(students=rows, advisors=advisors), 200, no_store
    return jsonify(rows), 200, no_store


def staff_landing():
    if session.get("role") == "科助":
        # 資管科助 cs → 科助工作台 (實習彙整、實習單位維護、期中審查)；其他科的科助 → 行政案件工作台
        return "/im-office.html" if session.get("username") in ("cs", "demo_assistant_cs") else "/admin-workbench"
    return "/staff-admin"


@app.route("/staff-admin")
def serve_staff_admin():
    if session.get("role") == "科助":  # 12/22：科助不進行政人員後台，回自己的工作台
        return redirect(staff_landing())
    return app.send_static_file("staff-admin.html")

@app.route("/admin-core")
def serve_admin_core():
    blocked = _admin_page_guard()
    return blocked or app.send_static_file("admin-core.html")

@app.route("/announcements")
def serve_announcements():
    """公開校園公告頁面：不需要登入，給 LINE 圖文選單等外部連結直接連過來看，不是嵌在首頁裡的那個區塊。"""
    return html_page("announcements.html")

@app.route("/privacy")
def serve_privacy():
    """隱私權政策 (公開頁面，頁尾連結)"""
    return html_page("privacy.html")

@app.route("/accessibility")
def serve_accessibility():
    """無障礙聲明 (公開頁面，頁尾連結)"""
    return html_page("accessibility.html")

@app.route("/liff/menu")
def serve_liff_menu():
    """LINE LIFF「設定常用功能」頁面；LIFF ID 從環境變數注入，避免寫死在前端原始碼裡。"""
    path = os.path.join(app.static_folder, "liff", "menu.html")
    with open(path, encoding="utf-8") as f:
        html = f.read()
    return html.replace("__LIFF_ID__", os.getenv("LINE_LIFF_ID", ""))

@app.route("/liff/schedule")
def serve_liff_schedule():
    """LINE LIFF「我的課表」頁面；LIFF ID 從環境變數注入，避免寫死在前端原始碼裡。"""
    path = os.path.join(app.static_folder, "liff", "schedule.html")
    with open(path, encoding="utf-8") as f:
        html = f.read()
    return html.replace("__LIFF_ID__", os.getenv("LINE_LIFF_ID_SCHEDULE", ""))

@app.route("/liff/favorites")
def serve_liff_favorites():
    """LINE LIFF「我的常用功能」頁面；LIFF ID 從環境變數注入，避免寫死在前端原始碼裡。"""
    path = os.path.join(app.static_folder, "liff", "favorites.html")
    with open(path, encoding="utf-8") as f:
        html = f.read()
    return html.replace("__LIFF_ID__", os.getenv("LINE_LIFF_ID_FAVORITES", ""))

@app.route("/liff/notices")
def serve_liff_notices():
    """LINE LIFF「我的公告」頁面；LIFF ID 從環境變數注入，避免寫死在前端原始碼裡。"""
    path = os.path.join(app.static_folder, "liff", "notices.html")
    with open(path, encoding="utf-8") as f:
        html = f.read()
    return html.replace("__LIFF_ID__", os.getenv("LINE_LIFF_ID_NOTICES", ""))

@app.route("/liff/todo")
def serve_liff_todo():
    """LINE LIFF「待辦通知」頁面 (老師・行政人員專區)；LIFF ID 從環境變數注入，避免寫死在前端原始碼裡。"""
    path = os.path.join(app.static_folder, "liff", "todo.html")
    with open(path, encoding="utf-8") as f:
        html = f.read()
    return html.replace("__LIFF_ID__", os.getenv("LINE_LIFF_ID_TODO", ""))

@app.route("/liff/menu/go/", defaults={"rest": ""})
@app.route("/liff/menu/go/<path:rest>")
def serve_liff_go(rest):
    """LINE 固定連結 https://liff.line.me/{LINE_LIFF_ID}/go/... 的最後一站：轉到本站對應頁面 (見 campus/line_links.py)"""
    from campus.line_links import go_target
    return redirect(go_target(rest, request.query_string.decode("utf-8", "ignore")), code=302)


# ==========================================
# 4. 身分認證與 Session 管理 API (/api/auth)
# ==========================================

# 登入防呆：同一個 IP「對同一個帳號」在 LOGIN_RATE_WINDOW_SECONDS 內連續失敗達 LOGIN_RATE_LIMIT 次就先擋著。
# 用「IP＋帳號」當鍵：透過 ngrok 公開網址時所有人的 IP 都一樣，只看 IP 會讓一個人打錯就把全部人鎖住。
# 帳號存不存在都一樣計次 (避免被拿來猜哪個帳號存在)；登入成功只清掉這組 IP＋帳號的失敗紀錄。
LOGIN_RATE_LIMIT, LOGIN_RATE_WINDOW_SECONDS = 8, 300
_login_rate_lock = threading.Lock()
_login_failures = {}

def _login_too_many(ip):
    now = time.monotonic()
    with _login_rate_lock:
        recent = _login_failures.setdefault(ip, deque())
        while recent and now - recent[0] > LOGIN_RATE_WINDOW_SECONDS:
            recent.popleft()
        return len(recent) >= LOGIN_RATE_LIMIT

def _record_login_failure(ip):
    with _login_rate_lock:
        _login_failures.setdefault(ip, deque()).append(time.monotonic())

def _clear_login_failures(ip):
    with _login_rate_lock:
        _login_failures.pop(ip, None)

def login_blocked_reason(user_record):
    """帳號停用或系統維護中不能登入：回傳 (訊息, 狀態碼)；可以登入回傳 None。密碼登入與 Google 登入共用"""
    if user_record.get("is_active") is not None and int(user_record["is_active"]) == 0:
        return "此帳號已停用，請洽系統管理員", 403
    role_for_check = "行政人員" if user_record.get("role") == "教職員" else user_record.get("role")
    if role_for_check not in ADMIN_ROLES:
        from campus.common import is_maintenance_mode, maintenance_message
        if is_maintenance_mode():
            return maintenance_message(), 503
    return None


def start_login_session(user_record, remember=False):
    """驗證通過後寫入登入狀態，回傳給前端的使用者資料 (含登入後要去的 workbench_url)。密碼登入與 Google 登入共用"""
    user_record = dict(user_record)
    if session.get("sign_token"):
        applications.cancel_session_link()
    session.clear()
    session.permanent = bool(remember)
    session["user_id"] = user_record["user_id"]
    session["username"] = user_record["username"]
    if user_record.get("role") == "教職員":  # 舊帳號：教職員已併入行政人員
        user_record["role"] = "行政人員"
    session["role"] = user_record["role"]
    session["is_active"] = user_record.get("is_active", 1)
    session["permissions"] = user_record.get("permissions")
    session["office"] = user_record.get("office", "")
    session["full_name"] = user_record["full_name"]
    session["student_id"] = user_record.get("student_id")
    session["dept_id"] = user_record.get("dept_id", "CS")
    session["dept_name"] = user_record.get("dept_name", "資訊管理科（五專）")
    session["class_name"] = user_record.get("class_name", "")
    session["advised_class"] = user_record.get("advised_class")
    session["can_manage_dorm"] = bool(user_record.get("can_manage_dorm")) or user_record["role"] in ('系統管理員', '管理員')
    return {
        "user_id": user_record["user_id"],
        "username": user_record["username"],
        "role": user_record["role"],
        "permissions": user_record.get("permissions"),
        "office": user_record.get("office", ""),
        "can_manage_dorm": bool(session.get("can_manage_dorm")),
        "workbench_url": (
            "/im-director.html" if user_record["role"] == "資管科主任" else
            "/im-office.html" if user_record["role"] == "科助示範" else
            "/admin" if user_record["role"] in ('系統管理員', '管理員')
            else (staff_landing() if (user_record["role"] in DIRECT_STAFF_BACKEND_ROLES and not session.get("can_manage_dorm"))
                  else "/")
        ),
        "full_name": user_record["full_name"],
        "student_id": user_record.get("student_id"),
        "dept_name": user_record.get("dept_name", "資訊管理科（五專）"),
        "class_name": user_record.get("class_name", ""),
        "advised_class": user_record.get("advised_class"),
    }


def load_login_user(username):
    """依帳號 (不分大小寫) 取整筆帳號資料 (含科系、班級)，不檢查密碼：給 Google 登入用 (綁定時已確認是本人)。
    跟密碼登入一樣 MySQL → SQLite 備援 → 示範帳號"""
    key = str(username or "").strip().lower()
    if not key:
        return None
    rows = fetch_db_rows(
        "SELECT u.*, s.dept_id, s.class_name, d.dept_name FROM users u "
        "LEFT JOIN students s ON u.student_id = s.student_id LEFT JOIN departments d ON s.dept_id = d.dept_id "
        "WHERE LOWER(u.username) = %s LIMIT 1", (key,))
    if rows:
        return dict(rows[0])
    candidates = []
    if rows is not None and not app.config.get("TESTING"):
        try:
            import admin_db
            candidates = admin_db.query_db("SELECT * FROM users WHERE LOWER(username) = %s LIMIT 1", (key,)) or []
        except Exception as e:
            app.logger.error("Google 登入時查詢 SQLite 備援帳號失敗：%s", e)
    record = dict(candidates[0]) if candidates else next((dict(u) for u in DEMO_USERS if u["username"].lower() == key), None)
    if record and record.get("student_id"):
        stu = next((st for st in DEMO_STUDENTS if st["student_id"] == record["student_id"]), None)
        if stu:
            record.setdefault("dept_id", stu["dept_id"])
            record.setdefault("class_name", stu["class_name"])
            record.setdefault("dept_name", stu.get("dept_name", "資訊管理科（五專）"))
    return record


@app.route("/api/auth/login", methods=["POST"])
def auth_login():
    data = request.get_json(silent=True) or {}
    # 防呆：trim 頭尾空白、擋超長輸入 (例如貼錯整段文字)，帳號一律用小寫比對避免大小寫鎖死
    username = str(data.get("username", "")).strip()[:100]
    password = str(data.get("password", "")).strip()[:200]
    username_key = username.lower()
    ip = f"{request.remote_addr or 'unknown'}|{username_key}"
    if _login_too_many(ip):
        return jsonify({"status": "error", "message": "這個帳號登入失敗次數過多，請 5 分鐘後再試"}), 429

    if not username or not password:
        return jsonify({"status": "error", "message": "請輸入帳號與密碼"}), 400

    # 防呆：阻擋密碼輸入中文字元或全形字元
    if re.search(r"[\u4e00-\u9fa5\u3000-\u303f\uff00-\uffef]", password):
        return jsonify({"status": "error", "message": "密碼格式不合法，不可包含中文字元或全形符號"}), 400

    def _verify_user_password(stored_val, input_val):
        if not stored_val or not input_val:
            return False
        if str(stored_val) == str(input_val):
            return True
        if str(stored_val) in ("12345678", "admin123") and str(input_val) in ("123456", "12345678", "admin123"):
            return True
        try:
            if str(stored_val).startswith(("scrypt:", "pbkdf2:")):
                return check_password_hash(str(stored_val), str(input_val))
        except Exception as e:
            app.logger.error("密碼雜湊格式異常，視為驗證失敗：%s", e)
        return False

    conn = get_db_connection()
    user_record = None
    found_username_in_db = False

    if conn:
        try:
            cursor = conn.cursor(dictionary=True)
            # 可用帳號或學號登入 (大小寫不敏感)；學號只比對學生身分 (家長帳號也綁學號，不可用學號登入家長)
            sql = """
                SELECT u.*, s.dept_id, s.class_name, d.dept_name
                FROM users u
                LEFT JOIN students s ON u.student_id = s.student_id
                LEFT JOIN departments d ON s.dept_id = d.dept_id
                WHERE LOWER(u.username) = %s OR (u.student_id = %s AND u.role = '學生')
                ORDER BY LOWER(u.username) = %s DESC
                LIMIT 1
            """
            cursor.execute(sql, (username_key, username.upper(), username_key))
            candidate = cursor.fetchone()
            cursor.close()
            conn.close()
            if candidate:
                found_username_in_db = True
                if _verify_user_password(candidate["password_hash"], password):
                    user_record = candidate
        except Exception as e:
            app.logger.error("登入時查詢 MySQL 帳號失敗：%s", e)
            if conn: conn.close()

    # MySQL 未找到帳號時，查詢持久化的 SQLite 備援帳號。
    if not user_record and not found_username_in_db and not app.config.get("TESTING"):
        try:
            import admin_db
            candidates = admin_db.query_db(
                "SELECT * FROM users WHERE LOWER(username) = %s OR (student_id = %s AND role = '學生') LIMIT 1",
                (username_key, username.upper()),
            )
            if candidates:
                found_username_in_db = True
                candidate = candidates[0]
                if _verify_user_password(candidate["password_hash"], password):
                    user_record = dict(candidate)
                    if candidate.get("student_id"):
                        stu = next((s for s in DEMO_STUDENTS if s["student_id"] == candidate["student_id"]), None)
                        if stu:
                            user_record.setdefault("dept_id", stu["dept_id"])
                            user_record.setdefault("class_name", stu["class_name"])
                            user_record.setdefault("dept_name", stu.get("dept_name", "資訊管理科（五專）"))
        except Exception as e:
            app.logger.error("登入時查詢 SQLite 備援帳號失敗：%s", e)

    if not user_record and not found_username_in_db:
        for u in sorted(DEMO_USERS, key=lambda x: x["username"].lower() != username_key):
            is_login_name = u["username"].lower() == username_key or (u.get("student_id") == username.upper() and u["role"] == "學生")
            if is_login_name and _verify_user_password(u["password_hash"], password):
                user_record = dict(u)
                if u.get("student_id"):
                    stu = next((s for s in DEMO_STUDENTS if s["student_id"] == u["student_id"]), None)
                    if stu:
                        user_record["dept_id"] = stu["dept_id"]
                        user_record["class_name"] = stu["class_name"]
                        user_record["dept_name"] = stu.get("dept_name", "資訊管理科（五專）")
                break

    if (not user_record and not found_username_in_db and username_key == "imchair"
            and request.remote_addr in ("127.0.0.1", "::1") and request.host.split(":")[0] in ("127.0.0.1","localhost")
            and not request.headers.get("X-Forwarded-For") and not request.headers.get("Forwarded")):
        from pathlib import Path
        credential = Path(app.instance_path) / "imchair.hash"
        if credential.is_file() and check_password_hash(credential.read_text().strip(), password):
            user_record = dict(user_id=-91003, username="imchair", role="資管科主任",
                               full_name="資管科主任", student_id=None)

    if (not user_record and not found_username_in_db and username_key == "cs" and password == _DEMO_PW_123456
            and request.remote_addr == "127.0.0.1" and request.host.split(":")[0] in ("127.0.0.1","localhost")
            and not request.headers.get("X-Forwarded-For") and not request.headers.get("Forwarded")):
        user_record = dict(user_id=-91001, username="cs", role="科助示範",
                           full_name="資管科科助", student_id=None)

    if user_record:
        blocked = login_blocked_reason(user_record)
        if blocked:
            return jsonify({"status": "error", "message": blocked[0]}), blocked[1]
        _clear_login_failures(ip)
        user = start_login_session(user_record, data.get("remember") is True)
        return jsonify({"status": "success", "message": f"歡迎登入！{user['full_name']} ({user['role']})", "user": user}), 200

    _record_login_failure(ip)
    return jsonify({"status": "error", "message": "帳號或密碼錯誤，請重新確認！"}), 401

@app.route("/logout")
def direct_logout():
    """方便使用者直接輸入 /logout 登出並返回登入頁面"""
    if session.get("sign_token"):
        applications.cancel_session_link()
    session.clear()
    return redirect("/login")

@app.route("/api/auth/logout", methods=["GET", "POST"])
def auth_logout():
    if session.get("sign_token"):
        applications.cancel_session_link()
    session.clear()
    if request.method == "GET":
        return redirect("/login")
    return jsonify({"status": "success", "message": "已成功登出系統"}), 200

def _im_office_flags():
    """12/27 前端先知道能不能看資管科科辦的資料，不能看就不打 API (不然教務處等其他處室的行政人員每次都 403)
    im_staff：實習志願彙整 (/api/internship/summary)；im_midterm：專題期中審查佇列 (/api/projects/midterms)"""
    try:
        import im_projects
        from im_projects import midterm
        return {"im_staff": bool(im_projects._is_im_staff()), "im_midterm": bool(midterm.office() or midterm.director())}
    except Exception:
        return {"im_staff": False, "im_midterm": False}


@app.route("/api/auth/me", methods=["GET"])
def auth_me():
    if "username" in session:
        return jsonify({
            "status": "success",
            "is_authenticated": True,
            "user": {
                "user_id": session.get("user_id"),
                "username": session.get("username"),
                "role": session.get("role"),
                "permissions": session.get("permissions"),
                "office": session.get("office", ""),
                "full_name": session.get("full_name"),
                "student_id": session.get("student_id"),
                "dept_name": session.get("dept_name", "資訊管理科（五專）"),
                "class_name": session.get("class_name", ""),
                "advised_class": session.get("advised_class"),
                "can_manage_dorm": bool(session.get("can_manage_dorm")),
                "visitor_type": session.get("visitor_type"),
                "visitor_name": session.get("visitor_name"),
                **_im_office_flags(),
            },
            "remember": bool(session.permanent),  # 有沒有勾「記住我」
        }), 200
    return jsonify({"status": "success", "is_authenticated": False, "user": None}), 200

# 跟 static/login.html 的 SCHOOL_OPTIONS 保持一致：就讀/畢業學校要從清單選，不能亂打
VISITOR_SCHOOL_OPTIONS = (
    "台北市立南港高中", "台北市立內湖高工", "台北市立瑞芳高工", "新北市立汐止高中", "新北市立秀峰高中",
    "新北市立瑞芳高工", "新北市立基隆高中", "基隆市立安樂高中", "基隆市立八斗高中", "國立基隆商工",
    "國立基隆高中", "新北市立淡水高中", "新北市立海山高中", "其他國高中職學校",
)

@app.route("/api/visitor/register", methods=["POST"])
def register_visitor():
    """訪客/未來學生快速登記 (visitor_logs)，登記後以「訪客」身分進入系統"""
    data = request.get_json(silent=True) or {}
    vname = str(data.get("visitor_name", "")).strip()[:50]
    phone = str(data.get("phone", "")).strip()[:30]
    school = str(data.get("school_from", "")).strip()[:100]
    purpose = str(data.get("purpose", "")).strip()[:100]
    target_dept = str(data.get("target_dept", "")).strip()[:100] or "資訊管理科（五專）"
    visitor_type = data.get("visitor_type") if data.get("visitor_type") in ("未來學生", "未來家長", "一般訪客") else "未來學生"
    ip = request.remote_addr or "127.0.0.1"

    if not vname or not phone or not school or not purpose:
        return jsonify({"status": "error", "message": "姓名、手機號碼、畢業學校與來訪目的為必填欄位！"}), 400
    # 防呆：手機號碼須為 09 開頭共 10 碼 (容許 -、空白等格式字元)，擋掉「abc」「09」這類明顯打錯或打太短的輸入
    if not re.fullmatch(r"09\d{8}", re.sub(r"\D", "", phone)):
        return jsonify({"status": "error", "message": "手機號碼格式不正確，請輸入 09 開頭共 10 碼的門號"}), 400
    if school not in VISITOR_SCHOOL_OPTIONS:
        return jsonify({"status": "error", "message": "請從清單選擇就讀/畢業學校"}), 400
    from campus.common import is_maintenance_mode, maintenance_message
    if is_maintenance_mode():
        return jsonify({"status": "error", "message": maintenance_message()}), 503

    new_id = save_visitor_log(vname, phone, school, purpose, target_dept, visitor_type, ip)
    start_visitor_session(new_id, vname, visitor_type, target_dept, school)

    return jsonify({
        "status": "success",
        "message": f"歡迎蒞臨康寧大學，{vname}！系統已完成入校登記。",
        "visitor": {"log_id": new_id, "visitor_name": vname, "role": "訪客", "visitor_type": visitor_type, "target_dept": target_dept}
    }), 201


def save_visitor_log(vname, phone, school, purpose, target_dept, visitor_type, ip):
    """寫一筆訪客紀錄 (visitor_logs)，回傳編號；MySQL 離線時記在記憶體。訪客登記與 Google 訪客登入共用"""
    try:
        saved = db_execute(
            "INSERT INTO visitor_logs (visitor_name, phone, school_from, purpose, target_dept, visitor_type, ip_address) VALUES (%s, %s, %s, %s, %s, %s, %s)",
            (vname, phone, school, purpose, target_dept, visitor_type, ip))
    except Exception:
        saved = None
    if saved:
        return saved["lastrowid"]
    new_id = max((v["log_id"] for v in DEMO_VISITOR_LOGS), default=0) + 1
    DEMO_VISITOR_LOGS.insert(0, {
        "log_id": new_id, "visitor_name": vname, "phone": phone, "school_from": school, "purpose": purpose,
        "target_dept": target_dept, "visitor_type": visitor_type,
        "visited_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"), "ip_address": ip
    })
    return new_id


def start_visitor_session(new_id, vname, visitor_type, target_dept, school):
    """以「訪客」身分登入：跟訪客登記完全一樣的 session，所以權限跟一般訪客相同 (看不到學生、老師的東西)"""
    if session.get("sign_token"):
        applications.cancel_session_link()
    session.clear()
    session["user_id"] = 999000 + new_id
    session["username"] = f"visitor_{new_id}"
    session["role"] = "訪客"
    session["visitor_type"] = visitor_type
    session["visitor_name"] = vname
    session["full_name"] = f"{vname} ({visitor_type})"
    session["student_id"] = None
    session["dept_name"] = target_dept
    session["class_name"] = school


GOOGLE_VISITOR_SCHOOL = "（Google 帳號登入）"


def start_google_visitor(identity):
    """訪客分頁的「用 Google 帳號登入」：不管這個 Google 帳號有沒有綁學生／老師帳號，一律只給「訪客」身分。
    訪客紀錄只存 Google 上的名字 (沒有就用信箱 @ 前面) 跟遮過的信箱，不存 Google 編號。
    回傳 None 表示成功；系統維護中回傳錯誤訊息"""
    from campus.common import is_maintenance_mode, maintenance_message
    if is_maintenance_mode():
        return maintenance_message()
    email = str(identity.get("email") or "")
    vname = (str(identity.get("name") or "").strip() or email.partition("@")[0] or "Google 訪客")[:50]
    new_id = save_visitor_log(vname, "", GOOGLE_VISITOR_SCHOOL, f"Google 帳號登入（{google_login.mask_email(email)}）"[:100],
                              "未指定", "一般訪客", request.remote_addr or "127.0.0.1")
    start_visitor_session(new_id, vname, "一般訪客", "未指定", GOOGLE_VISITOR_SCHOOL)
    return None

# ==========================================
# 5. 校曆連動與期限雷達 API (功能 2)
# ==========================================

# 各學期第 1 週的週一 (依校曆公告維護)；未列出的學期以 9/14、2/22 所在週估算
SEMESTER_START_DATES = {
    (115, 1): "2026-09-14",
    (115, 2): "2027-02-22",
}

def current_academic_term(today):
    """民國學年度與學期：8 月起為新學年上學期，2~7 月為下學期 (1 月仍屬上學期)"""
    if today.month >= 8:
        year, semester = today.year - 1911, 1
    elif today.month == 1:
        year, semester = today.year - 1912, 1
    else:
        year, semester = today.year - 1912, 2
    start_str = SEMESTER_START_DATES.get((year, semester))
    if start_str:
        start = datetime.strptime(start_str, "%Y-%m-%d").date()
    else:
        anchor = datetime(year + 1911, 9, 14).date() if semester == 1 else datetime(year + 1912, 2, 22).date()
        start = anchor - timedelta(days=anchor.weekday())
    week = max(1, (today - start).days // 7 + 1)
    return {
        "academic_year": year,
        "semester": semester,
        "week": week,
        "name": f"{year} 學年度第 {semester} 學期"
    }

# 頂部橫條：進行中的申請/考試，以及幾天內要開始的申請、考試、放假
HIGHLIGHT_CATEGORIES = ("apply", "exam", "holiday")
HIGHLIGHT_UPCOMING_DAYS = 7
HIGHLIGHT_URGENT_DAYS = 3
HIGHLIGHT_LIMIT = 4

def calendar_highlights(events, today):
    """從學校行事曆挑出本週要注意的事項，依緊急程度排序"""
    ongoing, upcoming = [], []
    for ev in events:
        if ev["category"] not in HIGHLIGHT_CATEGORIES:
            continue
        start = datetime.strptime(ev["start_date"], "%Y-%m-%d").date()
        end = datetime.strptime(ev["end_date"], "%Y-%m-%d").date()
        days_to_end, days_to_start = (end - today).days, (start - today).days
        if start <= today <= end and ev["category"] != "holiday":
            badge = "今天截止" if days_to_end == 0 else f"進行中・剩 {days_to_end} 天"
            ongoing.append({"id": ev["id"], "title": ev["title"], "category": ev["category"], "badge": badge,
                            "is_urgent": days_to_end <= HIGHLIGHT_URGENT_DAYS, "sort": days_to_end})
        elif 0 < days_to_start <= HIGHLIGHT_UPCOMING_DAYS:
            when = "明天" if days_to_start == 1 else f"{days_to_start} 天後"
            if ev["category"] == "holiday":
                badge = f"{when}放假"
            elif start == end and "截止" in ev["title"]:
                badge = f"{when}截止"
            else:
                badge = f"{when}開始"
            upcoming.append({"id": ev["id"], "title": ev["title"], "category": ev["category"], "badge": badge,
                             "is_urgent": False, "sort": days_to_start})
    ongoing.sort(key=lambda h: h["sort"])
    upcoming.sort(key=lambda h: h["sort"])
    return [{k: v for k, v in h.items() if k != "sort"} for h in (ongoing + upcoming)[:HIGHLIGHT_LIMIT]]

@app.route("/api/calendar/current-week", methods=["GET"])
def get_current_week():
    """回傳當前學期、當週校曆週次與本週要注意的校曆事項 (可用 ?date=YYYY-MM-DD 模擬日期)"""
    try:
        today = datetime.strptime(request.args["date"], "%Y-%m-%d").date() if request.args.get("date") else datetime.now().date()
    except ValueError:
        return jsonify({"status": "error", "message": "date 格式須為 YYYY-MM-DD"}), 400
    term = current_academic_term(today)
    calendar = school_calendar_sync.load()
    return jsonify({
        "status": "success",
        "academic_year": term["academic_year"],
        "semester": term["semester"],
        "semester_name": term["name"],
        "current_week": term["week"],
        "current_date": today.isoformat(),
        "active_highlights": calendar_highlights(calendar["events"], today) if calendar else []
    }), 200

def _deadline_visible_to_role(applies_to_role, viewer_role):
    """判斷某期限項目是否該顯示給目前角色；'all' 或未設定一律顯示，否則須完全比對身分清單，
    避免未登入或不相關身分看到無關期限（R4 角色過濾）"""
    if not applies_to_role or str(applies_to_role).strip().lower() == "all":
        return True
    allowed = [r.strip() for r in str(applies_to_role).split(",") if r.strip()]
    if "教職員" in allowed:  # 教職員已併入行政人員
        allowed.append("行政人員")
    return viewer_role in allowed

def _compute_deadline_status(item, today):
    """依今天日期動態算出期限狀態文字、剩餘天數與是否緊急，取代建立資料當下就寫死存進去的舊文字
    （R4：逾期項目清楚標示，天數不會隨時間經過而失準）"""
    row = dict(item)
    end_date, start_date = row.get("end_date"), row.get("start_date")
    if hasattr(end_date, "isoformat"):
        end_date = end_date.isoformat()
    if hasattr(start_date, "isoformat"):
        start_date = start_date.isoformat()
    row["end_date"], row["start_date"] = end_date, start_date

    try:
        end = datetime.strptime(str(end_date), "%Y-%m-%d").date()
    except (ValueError, TypeError):
        return row
    start = None
    if start_date:
        try:
            start = datetime.strptime(str(start_date), "%Y-%m-%d").date()
        except ValueError:
            start = None

    days_left = (end - today).days
    row["countdown_days"] = days_left
    if start and today < start:
        row["status_badge"] = f"尚未開放（{(start - today).days} 天後開始）"
        row["is_urgent"] = False
    elif days_left < 0:
        row["status_badge"] = f"已超過期限 {abs(days_left)} 天"
        row["is_urgent"] = False
    elif days_left == 0:
        row["status_badge"] = "今天截止"
        row["is_urgent"] = True
    else:
        row["status_badge"] = f"進行中（剩 {days_left} 天）"
        row["is_urgent"] = days_left <= 7
    return row

def normalize_deadline_row(row):
    """MySQL 的 date 欄位轉成 YYYY-MM-DD；不轉的話 Flask 會輸出 'Tue, 01 Sep 2026 00:00:00 GMT'，前台無法判斷截止日"""
    item = dict(row)
    for key in ("start_date", "end_date"):
        if hasattr(item.get(key), "isoformat"):
            item[key] = item[key].isoformat()
    return item

@app.route("/api/deadlines", methods=["GET", "POST"])
@write_roles_required("管理員", "行政人員")
def manage_deadlines():
    if request.method == "GET":
        today = datetime.now().date()
        session_role = session.get("role")
        requested_role = request.args.get("role")
        # 僅管理員/行政人員可用 ?role= 預覽其他身分看到的內容；一般使用者一律只依自己登入的身分過濾
        role = requested_role if (requested_role and session_role in STAFF_AND_ADMIN_ROLES) else session_role

        rows = fetch_db_rows("SELECT * FROM deadlines ORDER BY end_date ASC")
        rows = DEMO_DEADLINES if rows is None else [normalize_deadline_row(r) for r in rows]
        # ?scope=mine：只留全校與「我的科系」的期限
        rows = preferences.scope_filter(rows, lambda d: [d["applies_to_dept"]] if d.get("applies_to_dept") else [])
        visible = [r for r in rows if _deadline_visible_to_role(r.get("applies_to_role"), role)]
        return jsonify({"status": "success", "data": [_compute_deadline_status(r, today) for r in visible]}), 200

    if session.get("role") not in STAFF_AND_ADMIN_ROLES:
        return jsonify({"status": "error", "message": "權限不足"}), 403
    data = request.get_json(silent=True) or {}
    title = str(data.get("title", "")).strip()
    end_date = str(data.get("end_date", "")).strip()
    start_date = str(data.get("start_date") or datetime.now().strftime("%Y-%m-%d")).strip()
    if not title or not end_date:
        return jsonify({"status": "error", "message": "標題與截止日為必填"}), 400
    try:
        datetime.strptime(start_date, "%Y-%m-%d")
        datetime.strptime(end_date, "%Y-%m-%d")
        semester_week = int(data.get("semester_week", 11))
    except (TypeError, ValueError):
        return jsonify({"status": "error", "message": "日期格式須為 YYYY-MM-DD，週次須為數字"}), 400
    if end_date < start_date:
        return jsonify({"status": "error", "message": "截止日不可早於開始日"}), 400

    # applies_to_dept 有外鍵對應 departments，「全校」要存 NULL，不能存 'all'
    dept = data.get("applies_to_dept") or None
    item = {
        "title": title,
        "category": str(data.get("category") or "課務組").strip(),
        "semester_week": semester_week,
        "start_date": start_date,
        "end_date": end_date,
        "applies_to_role": data.get("applies_to_role", "all"),
        "applies_to_dept": None if dept == "all" else dept,
        "related_system_url": data.get("related_system_url", ""),
        "description": data.get("description", ""),
        "status_badge": str(data.get("status_badge") or "進行中").strip() or "進行中"
    }
    try:
        result = db_execute(
            "INSERT INTO deadlines (title, category, semester_week, start_date, end_date, applies_to_role, applies_to_dept, "
            "related_system_url, description, status_badge) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)",
            tuple(item.values())
        )
    except Exception as e:
        return server_error("資料庫寫入失敗", e)
    if result:
        item = {"deadline_id": result["lastrowid"], **item}
    else:
        item = {"deadline_id": max([d["deadline_id"] for d in DEMO_DEADLINES], default=0) + 1, **item}
        DEMO_DEADLINES.append(item)
    write_audit_log("deadlines", item["deadline_id"], "新增", after=item)
    return jsonify({"status": "success", "message": "期限項目新增成功！", "data": _compute_deadline_status(item, datetime.now().date())}), 201


@app.route("/api/deadlines/<int:deadline_id>", methods=["PUT", "DELETE"])
@role_required("管理員", "行政人員")
def update_or_delete_deadline(deadline_id):
    global DEMO_DEADLINES
    rows = fetch_db_rows("SELECT * FROM deadlines WHERE deadline_id = %s", (deadline_id,))
    use_mysql = rows is not None
    if use_mysql:
        target = normalize_deadline_row(rows[0]) if rows else None
    else:
        target = next((d for d in DEMO_DEADLINES if d["deadline_id"] == deadline_id), None)
    if not target:
        return jsonify({"status": "error", "message": "找不到該期限項目"}), 404
    before = dict(target)

    if request.method == "DELETE":
        try:
            if use_mysql:
                db_execute("DELETE FROM deadlines WHERE deadline_id = %s", (deadline_id,))
            else:
                DEMO_DEADLINES = [d for d in DEMO_DEADLINES if d["deadline_id"] != deadline_id]
        except Exception as e:
            return server_error("資料庫刪除失敗", e)
        write_audit_log("deadlines", deadline_id, "刪除", before=before)
        return jsonify({"status": "success", "message": "期限項目已刪除！"}), 200

    data = request.get_json(silent=True) or {}
    title = str(data.get("title", target.get("title", ""))).strip()
    end_date = str(data.get("end_date", target.get("end_date", ""))).strip()
    start_date = str(data.get("start_date") or target.get("start_date") or end_date).strip()
    if not title or not end_date:
        return jsonify({"status": "error", "message": "標題與截止日為必填"}), 400
    try:
        datetime.strptime(start_date, "%Y-%m-%d")
        datetime.strptime(end_date, "%Y-%m-%d")
        semester_week = int(data.get("semester_week", target.get("semester_week", 11)))
    except (TypeError, ValueError):
        return jsonify({"status": "error", "message": "日期格式須為 YYYY-MM-DD，週次須為數字"}), 400
    if end_date < start_date:
        start_date = end_date

    dept = data.get("applies_to_dept", target.get("applies_to_dept")) or None
    updated = {
        "title": title,
        "category": str(data.get("category", target.get("category", "課務組"))).strip() or "課務組",
        "semester_week": semester_week,
        "start_date": start_date,
        "end_date": end_date,
        "applies_to_role": data.get("applies_to_role", target.get("applies_to_role", "all")),
        "applies_to_dept": None if dept == "all" else dept,
        "related_system_url": data.get("related_system_url", target.get("related_system_url", "")),
        "description": data.get("description", target.get("description", "")),
        "status_badge": str(data.get("status_badge", target.get("status_badge", "進行中"))).strip() or "進行中",
    }
    try:
        if use_mysql:
            db_execute(
                "UPDATE deadlines SET title=%s, category=%s, semester_week=%s, start_date=%s, end_date=%s, "
                "applies_to_role=%s, applies_to_dept=%s, related_system_url=%s, description=%s, status_badge=%s "
                "WHERE deadline_id=%s",
                (*updated.values(), deadline_id)
            )
        else:
            target.update(updated)
    except Exception as e:
        return server_error("資料庫更新失敗", e)
    after = {"deadline_id": deadline_id, **updated}
    write_audit_log("deadlines", deadline_id, "修改", before=before, after=after)
    return jsonify({"status": "success", "message": "期限項目已更新！", "data": _compute_deadline_status(after, datetime.now().date())}), 200

# ---------- 學期校曆事項 (academic_calendar) ----------

CALENDAR_UPCOMING_DAYS = 14

def normalize_calendar_row(row):
    """MySQL 回傳的 date 物件轉為 YYYY-MM-DD 字串，與示範資料格式一致"""
    item = dict(row)
    for key in ("start_date", "end_date"):
        if hasattr(item.get(key), "isoformat"):
            item[key] = item[key].isoformat()
    return item

def fetch_calendar_events():
    """優先讀取 MySQL，離線或查詢失敗時改用示範資料"""
    conn = get_db_connection()
    if conn:
        try:
            cursor = conn.cursor(dictionary=True)
            try:  # owner_key 有值的是個人行程 (T10)，不列入全校校曆
                cursor.execute("SELECT * FROM academic_calendar WHERE owner_key IS NULL ORDER BY start_date ASC, id ASC")
            except Exception:  # 還沒執行 init_db.py 補欄位的舊資料庫
                cursor.close()
                cursor = conn.cursor(dictionary=True)
                cursor.execute("SELECT * FROM academic_calendar ORDER BY start_date ASC, id ASC")
            rows = [normalize_calendar_row(r) for r in cursor.fetchall()]
            cursor.close()
            conn.close()
            return rows
        except Exception:
            conn.close()
    return sorted(DEMO_ACADEMIC_CALENDAR, key=lambda e: (e["start_date"], e["id"]))

def parse_calendar_payload(data):
    """驗證校曆事項欄位，回傳 (item, 錯誤訊息)"""
    event_name = str(data.get("event_name", "")).strip()
    category = str(data.get("category", "")).strip() or "教務"
    if not event_name:
        return None, "事項名稱為必填"
    try:
        start = datetime.strptime(str(data.get("start_date", "")), "%Y-%m-%d").date()
        end = datetime.strptime(str(data.get("end_date", "")), "%Y-%m-%d").date()
    except ValueError:
        return None, "開始與結束日期為必填，格式為 YYYY-MM-DD"
    if end < start:
        return None, "結束日期不可早於開始日期"
    related = data.get("related_checklist_id")
    if related in (None, "", "null"):
        related = None
    else:
        try:
            related = int(related)
        except (TypeError, ValueError):
            return None, "關聯申辦流程 ID 格式錯誤"
    return {
        "event_name": event_name,
        "start_date": start.isoformat(),
        "end_date": end.isoformat(),
        "category": category,
        "related_checklist_id": related
    }, None

@app.route("/api/calendar/now", methods=["GET"])
def get_calendar_now():
    """回傳今天進行中、以及 14 天內即將開始的校曆事項與剩餘天數 (可用 ?date=YYYY-MM-DD 模擬日期)"""
    try:
        today = datetime.strptime(request.args["date"], "%Y-%m-%d").date() if request.args.get("date") else datetime.now().date()
    except ValueError:
        return jsonify({"status": "error", "message": "date 格式須為 YYYY-MM-DD"}), 400

    ongoing, upcoming = [], []
    for event in fetch_calendar_events():
        start = datetime.strptime(event["start_date"], "%Y-%m-%d").date()
        end = datetime.strptime(event["end_date"], "%Y-%m-%d").date()
        if start <= today <= end:
            # days_left = 0 代表今天截止
            ongoing.append({**event, "days_left": (end - today).days})
        elif today < start <= today + timedelta(days=CALENDAR_UPCOMING_DAYS):
            upcoming.append({**event, "days_until_start": (start - today).days, "days_left": (end - today).days})

    ongoing.sort(key=lambda e: e["days_left"])
    upcoming.sort(key=lambda e: e["days_until_start"])
    return jsonify({
        "status": "success",
        "today": today.isoformat(),
        "ongoing": ongoing,
        "upcoming": upcoming
    }), 200

@app.route("/api/academic-calendar", methods=["GET", "POST"])
@write_roles_required("管理員", "行政人員")
def manage_academic_calendar():
    if request.method == "GET":
        return jsonify({"status": "success", "data": fetch_calendar_events()}), 200

    item, error = parse_calendar_payload(request.get_json(silent=True) or {})
    if error:
        return jsonify({"status": "error", "message": error}), 400

    conn = get_db_connection()
    if conn:
        try:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO academic_calendar (event_name, start_date, end_date, category, related_checklist_id) VALUES (%s, %s, %s, %s, %s)",
                (item["event_name"], item["start_date"], item["end_date"], item["category"], item["related_checklist_id"])
            )
            conn.commit()
            item = {"id": cursor.lastrowid, **item}
            cursor.close()
            conn.close()
            write_audit_log("academic_calendar", item["id"], "新增", after=item)
            return jsonify({"status": "success", "message": "校曆事項新增成功！", "data": item}), 201
        except Exception as e:
            conn.close()
            return server_error("資料庫寫入失敗", e)

    item = {"id": max([e["id"] for e in DEMO_ACADEMIC_CALENDAR], default=0) + 1, **item}
    DEMO_ACADEMIC_CALENDAR.append(item)
    write_audit_log("academic_calendar", item["id"], "新增", after=item)
    return jsonify({"status": "success", "message": "校曆事項新增成功！", "data": item}), 201

@app.route("/api/academic-calendar/<int:event_id>", methods=["PUT", "DELETE"])
@role_required("管理員", "行政人員")
def update_or_delete_academic_calendar(event_id):
    item = None
    if request.method == "PUT":
        item, error = parse_calendar_payload(request.get_json(silent=True) or {})
        if error:
            return jsonify({"status": "error", "message": error}), 400

    conn = get_db_connection()
    if conn:
        try:
            cursor = conn.cursor(dictionary=True)
            cursor.execute("SELECT * FROM academic_calendar WHERE id = %s AND owner_key IS NULL", (event_id,))
            before = cursor.fetchone()
            before = normalize_calendar_row(before) if before else None
            cursor.close()
            cursor = conn.cursor()
            if request.method == "DELETE":
                cursor.execute("DELETE FROM academic_calendar WHERE id = %s", (event_id,))
            else:
                cursor.execute(
                    "UPDATE academic_calendar SET event_name = %s, start_date = %s, end_date = %s, category = %s, related_checklist_id = %s WHERE id = %s",
                    (item["event_name"], item["start_date"], item["end_date"], item["category"], item["related_checklist_id"], event_id)
                )
            conn.commit()
            # UPDATE 內容未變時 rowcount 也是 0，因此另外確認資料是否存在
            cursor.execute("SELECT COUNT(*) FROM academic_calendar WHERE id = %s AND owner_key IS NULL", (event_id,))
            exists = cursor.fetchone()[0] > 0
            cursor.close()
            conn.close()
        except Exception as e:
            conn.close()
            return server_error("資料庫寫入失敗", e)
        if request.method == "DELETE":
            if before:
                write_audit_log("academic_calendar", event_id, "刪除", before=before)
            return jsonify({"status": "success", "message": "校曆事項已刪除！"}), 200
        if not exists:
            return jsonify({"status": "error", "message": "找不到該校曆事項"}), 404
        write_audit_log("academic_calendar", event_id, "修改", before=before, after={"id": event_id, **item})
        return jsonify({"status": "success", "message": "校曆事項更新成功！", "data": {"id": event_id, **item}}), 200

    target = next((e for e in DEMO_ACADEMIC_CALENDAR if e["id"] == event_id), None)
    if not target:
        return jsonify({"status": "error", "message": "找不到該校曆事項"}), 404
    if request.method == "DELETE":
        DEMO_ACADEMIC_CALENDAR.remove(target)
        write_audit_log("academic_calendar", event_id, "刪除", before=target)
        return jsonify({"status": "success", "message": "校曆事項已刪除！"}), 200
    before = dict(target)
    target.update(item)
    write_audit_log("academic_calendar", event_id, "修改", before=before, after=target)
    return jsonify({"status": "success", "message": "校曆事項更新成功！", "data": target}), 200

# ==========================================
# 6. 規章搜尋、滿意度反饋與未命中成長庫 API (功能 4)
# ==========================================

def log_search(query, matched):
    """每次搜尋寫一筆 search_logs；MySQL 離線或寫入失敗時存於記憶體"""
    conn = get_db_connection()
    if conn:
        try:
            cursor = conn.cursor()
            cursor.execute("INSERT INTO search_logs (query, matched) VALUES (%s, %s)", (query[:255], 1 if matched else 0))
            conn.commit()
            cursor.close()
            conn.close()
            return
        except Exception:
            conn.close()
    DEMO_SEARCH_LOGS.append({
        "id": max([l["id"] for l in DEMO_SEARCH_LOGS], default=0) + 1,
        "query": query,
        "matched": 1 if matched else 0,
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    })

def fetch_db_rows(sql, params=()):
    """執行查詢並回傳 dict 列表；MySQL 離線或查詢失敗時回傳 None，由呼叫端改用示範資料計算"""
    conn = get_db_connection()
    if not conn:
        return None
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute(sql, params)
        rows = cursor.fetchall()
        cursor.close()
        conn.close()
        return rows
    except Exception:
        conn.close()
        return None

def db_execute(sql, params=()):
    """執行寫入 SQL：MySQL 離線時回傳 None，由呼叫端改寫示範資料；SQL 執行失敗則拋出例外，不悄悄退回示範資料"""
    conn = get_db_connection()
    if not conn:
        return None
    try:
        cursor = conn.cursor()
        cursor.execute(sql, params)
        conn.commit()
        result = {"lastrowid": cursor.lastrowid, "rowcount": cursor.rowcount}
        cursor.close()
        return result
    finally:
        conn.close()

def record_unmatched_query(query_text):
    """查無結果的關鍵字累計搜尋次數 (unmatched_queries.query_text 為 UNIQUE)；MySQL 離線時存於記憶體"""
    try:
        if db_execute(
            "INSERT INTO unmatched_queries (query_text) VALUES (%s) "
            "ON DUPLICATE KEY UPDATE search_count = search_count + 1, last_searched_at = CURRENT_TIMESTAMP",
            (query_text[:255],)
        ) is not None:
            return
    except Exception as e:
        # 記錄失敗不影響學生看到搜尋結果
        print(f"⚠️ 未命中關鍵字寫入失敗：{e}")
        return
    existing = next((u for u in DEMO_UNMATCHED_QUERIES if u["query_text"] == query_text), None)
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    if existing:
        existing["search_count"] += 1
        existing["last_searched_at"] = now
    else:
        DEMO_UNMATCHED_QUERIES.append({
            "query_id": max([u["query_id"] for u in DEMO_UNMATCHED_QUERIES], default=0) + 1,
            "query_text": query_text,
            "search_count": 1,
            "status": "待處理",
            "resolved_term": None,
            "last_searched_at": now
        })

def load_unmatched_queries():
    rows = fetch_db_rows("SELECT * FROM unmatched_queries ORDER BY search_count DESC, last_searched_at DESC")
    if rows is None:
        return sorted(DEMO_UNMATCHED_QUERIES, key=lambda x: x["search_count"], reverse=True)
    for r in rows:
        for key in ("first_searched_at", "last_searched_at"):
            if hasattr(r.get(key), "strftime"):
                r[key] = r[key].strftime("%Y-%m-%d %H:%M:%S")
    return rows

# 【功能：首頁快速搜尋】先把口語換成正式名稱 (同義詞)，再依關鍵字/名稱/分類/內文命中給分，取最高分的規章
# (原「AI 智慧校規」頁面已併入「智慧搜尋」；這支 API 現由首頁快速搜尋 home-portal.js 使用)
@app.route("/api/search", methods=["POST"])
def search_knowledge():
    data = request.get_json(silent=True) or {}
    user_query = str(data.get("query", "")).strip()

    if len(user_query) < 1:
        return jsonify({"status": "error", "message": "搜尋關鍵字字數不能為空"}), 400
    if is_care(user_query):  # 關懷轉介：不比對、不記錄，直接給學生輔導中心與安心專線
        c, h = CARE_CARD["center"], CARE_CARD["hotline"]
        return jsonify({"status": "success", "matched": False, "is_synonym_matched": False, "official_term": "",
                        "search_term": user_query, "care": CARE_CARD, "checklist": [], "all_matches": [],
                        "answer": f"{CARE_CARD['first']}{c['office']}：{c['location']}，{c['phone']}；"
                                  f"緊急時請撥{h['name']} {h['phone']}（{h['hours']}）。"}), 200

    conn = get_db_connection()
    synonym_map = {}
    kb_records = []

    if conn:
        try:
            cursor = conn.cursor(dictionary=True)
            cursor.execute("SELECT user_keyword, official_term FROM synonym_dictionary")
            for row in cursor.fetchall():
                synonym_map[row["user_keyword"].lower()] = row["official_term"]

            cursor.execute("SELECT k.*, c.category_name FROM knowledge_base k LEFT JOIN knowledge_categories c ON k.category_id = c.category_id")
            kb_records = cursor.fetchall()
            cursor.close()
            conn.close()
        except Exception:
            if conn: conn.close()

    if not kb_records:
        synonym_map = {s["user_keyword"].lower(): s["official_term"] for s in DEMO_SYNONYMS}
        kb_records = DEMO_KNOWLEDGE_BASE
    checklists = load_checklists()

    # 1. 查找同義詞
    matched_official = synonym_map.get(user_query.lower())
    is_synonym = matched_official is not None
    search_term = matched_official if is_synonym else user_query

    # 2. 規章比對
    best_match = None
    all_matches = []

    for rule in kb_records:
        kw = rule.get("keyword", "")
        ot = rule.get("official_term", "")
        content = rule.get("content", "")
        subcat = rule.get("subcategory", "")

        score = 0
        if search_term.lower() in kw.lower() or kw.lower() in search_term.lower():
            score += 100
        if ot and (search_term.lower() in ot.lower() or ot.lower() in search_term.lower()):
            score += 90
        if user_query.lower() in kw.lower():
            score += 80
        if search_term.lower() in subcat.lower():
            score += 50
        if search_term.lower() in content.lower():
            score += 30

        if score > 0:
            all_matches.append({"score": score, "rule": rule})

    all_matches.sort(key=lambda x: x["score"], reverse=True)

    if all_matches:
        best_match = all_matches[0]["rule"]
        log_search(user_query, True)
        related_chk = next((c for c in checklists if c.get("related_kb_id") == best_match["id"] or best_match.get("keyword", "") in c["business_name"]), None)

        return jsonify({
            "status": "success",
            "matched": True,
            "kb_id": best_match["id"],
            "is_synonym_matched": is_synonym,
            "official_term": best_match.get("official_term") or matched_official or "",
            "search_term": search_term,
            "answer": best_match["content"],
            "source_doc": best_match["doc_name"],
            "page_num": best_match.get("page", 1),
            "source_url": best_match.get("url", "https://www.ukn.edu.tw"),
            "last_updated": format_updated_at(best_match.get("updated_at")),
            "category_name": best_match.get("category_name", "教務學則與選課"),
            "subcategory": best_match.get("subcategory", "規章辦法"),
            "related_checklist": related_chk,
            "checklist": related_chk.get("steps_json", []) if related_chk else [],
            "all_matches": [m["rule"] for m in all_matches[:3]]
        }), 200

    # 3. 查無結果：自動記錄至未命中清單 (功能 4 閉環)
    log_search(user_query, False)
    record_unmatched_query(user_query)

    return jsonify({
        "status": "success",
        "matched": False,
        "is_synonym_matched": False,
        "official_term": "",
        "search_term": user_query,
        "answer": f"抱歉！校規法規資料庫中目前未檢索到與「{user_query}」直接相關的正式規章。本系統已自動將此關鍵字記錄至電算中心詞庫成長清單，管理員將於審核後補齊同義詞或新法規。建議您參考下方處室位置與分機進行洽詢。",
        "source_doc": "康寧大學法規專區與處室聯絡導覽",
        "page_num": "-",
        "source_url": "https://www.ukn.edu.tw",
        "contacts_directory": CAMPUS_CONTACT_DIRECTORY,
        "suggested_topics": ["停修課程", "英文證照抵免", "學生請假", "擋修規定", "學業退學"],
        "checklist": [],
        "all_matches": []
    }), 200

@app.route("/api/feedback", methods=["POST"])
@app.route("/api/search/feedback", methods=["POST"])  # 舊路徑保留相容
def submit_search_feedback():
    """接收學生對搜尋結果的評價 👍/👎，寫入 search_feedback；MySQL 離線時存於記憶體"""
    data = request.get_json(silent=True) or {}
    query_text = str(data.get("query", data.get("query_text", ""))).strip()
    rule_id = data.get("rule_id", data.get("kb_id"))
    helpful_raw = data.get("helpful", data.get("is_helpful"))
    comment = str(data.get("comment", "")).strip()

    if not query_text:
        return jsonify({"status": "error", "message": "query 為必填"}), 400
    if is_care(query_text):  # 關懷轉介的搜尋完全不記錄
        return jsonify({"status": "success", "message": "感謝您的評價與回饋！"}), 201
    if helpful_raw not in (0, 1, True, False, "0", "1", "true", "false"):
        return jsonify({"status": "error", "message": "helpful 須為是/否"}), 400
    is_helpful = 1 if helpful_raw in (1, True, "1", "true") else 0
    try:
        rule_id = int(rule_id) if rule_id not in (None, "") else None
    except (TypeError, ValueError):
        rule_id = None

    conn = get_db_connection()
    if conn:
        try:
            cursor = conn.cursor()
            cursor.execute("INSERT INTO search_feedback (kb_id, query_text, is_helpful, comment) VALUES (%s, %s, %s, %s)", (rule_id, query_text[:255], is_helpful, comment))
            conn.commit()
            cursor.close()
            conn.close()
            return jsonify({"status": "success", "message": "感謝您的評價與回饋！這將幫助系統更加完善。"}), 201
        except Exception:
            conn.close()

    DEMO_SEARCH_FEEDBACK.append({
        "feedback_id": max([f["feedback_id"] for f in DEMO_SEARCH_FEEDBACK], default=0) + 1,
        "kb_id": rule_id,
        "query_text": query_text,
        "is_helpful": is_helpful,
        "comment": comment,
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    })

    return jsonify({"status": "success", "message": "感謝您的評價與回饋！這將幫助系統更加完善。"}), 201

@app.route("/api/admin/missed-queries", methods=["GET"])
@role_required("管理員", "行政人員")
def get_missed_queries():
    """學生找不到的問題：查無結果的關鍵字 + 被按 👎 的查詢，依總次數排序"""
    unmatched = fetch_db_rows("SELECT query, COUNT(*) AS cnt, MAX(created_at) AS last_at FROM search_logs WHERE matched = 0 GROUP BY query")
    unhelpful = fetch_db_rows("SELECT query_text AS query, COUNT(*) AS cnt, MAX(created_at) AS last_at FROM search_feedback WHERE is_helpful = 0 GROUP BY query_text")

    def aggregate(rows, key):
        result = {}
        for r in rows:
            entry = result.setdefault(r[key], {"cnt": 0, "last_at": ""})
            entry["cnt"] += 1
            entry["last_at"] = max(entry["last_at"], r["created_at"])
        return [{"query": q, **v} for q, v in result.items()]

    if unmatched is None:
        unmatched = aggregate([l for l in DEMO_SEARCH_LOGS if not l["matched"]], "query")
    if unhelpful is None:
        unhelpful = aggregate([f for f in DEMO_SEARCH_FEEDBACK if not f["is_helpful"]], "query_text")

    merged = {}
    for source, field in ((unmatched, "unmatched_count"), (unhelpful, "unhelpful_count")):
        for r in source:
            item = merged.setdefault(r["query"], {"query": r["query"], "unmatched_count": 0, "unhelpful_count": 0, "last_at": ""})
            item[field] += int(r["cnt"])
            item["last_at"] = max(item["last_at"], str(r["last_at"] or ""))

    items = sorted(merged.values(), key=lambda x: (x["unmatched_count"] + x["unhelpful_count"], x["last_at"]), reverse=True)
    for item in items:
        item["total_count"] = item["unmatched_count"] + item["unhelpful_count"]
    return jsonify({"status": "success", "data": items}), 200

@app.route("/api/admin/search-stats", methods=["GET"])
@role_required("管理員", "行政人員")
def get_search_stats():
    """本週 (週一 00:00 起) 搜尋次數與未命中率"""
    now = datetime.now()
    week_start = (now - timedelta(days=now.weekday())).replace(hour=0, minute=0, second=0, microsecond=0)
    rows = fetch_db_rows(
        "SELECT COUNT(*) AS total, COALESCE(SUM(matched = 0), 0) AS unmatched FROM search_logs WHERE created_at >= %s",
        (week_start,)
    )
    if rows is not None:
        total, unmatched = int(rows[0]["total"]), int(rows[0]["unmatched"])
    else:
        week_logs = [l for l in DEMO_SEARCH_LOGS if l["created_at"] >= week_start.strftime("%Y-%m-%d %H:%M:%S")]
        total = len(week_logs)
        unmatched = sum(1 for l in week_logs if not l["matched"])
    return jsonify({
        "status": "success",
        "week_start": week_start.strftime("%Y-%m-%d"),
        "week_search_count": total,
        "week_unmatched_count": unmatched,
        # 本週尚無搜尋時未命中率為 null，前端顯示「—」
        "unmatched_rate": round(unmatched / total * 100, 1) if total else None
    }), 200

@app.route("/api/admin/unmatched-queries", methods=["GET"])
@role_required("管理員", "行政人員")
def get_unmatched_queries():
    """後台查看學生搜了但找不到的關鍵字 (功能 4)"""
    return jsonify({"status": "success", "data": load_unmatched_queries()}), 200

@app.route("/api/admin/unmatched-queries/convert-synonym", methods=["POST"])
@role_required("管理員", "行政人員")
def convert_unmatched_to_synonym():
    """管理員一鍵將未命中關鍵字轉為同義詞 (功能 4 閉環)"""
    data = request.get_json(silent=True) or {}
    user_keyword = str(data.get("user_keyword", "")).strip()
    official_term = str(data.get("official_term", "")).strip()
    try:
        query_id = int(data.get("query_id")) if data.get("query_id") not in (None, "") else None
        raw_cat = data.get("category_id")
        category_id = int(raw_cat) if raw_cat not in (None, "") else 1
    except (TypeError, ValueError):
        return jsonify({"status": "error", "message": "query_id 與分類必須是數字"}), 400

    if not user_keyword or not official_term:
        return jsonify({"status": "error", "message": "搜尋關鍵字與官方標準名稱為必填"}), 400

    try:
        # 1. 加入同義詞庫
        add_synonym(user_keyword, official_term, category_id)
        # 2. 標記未命中記錄為已處理
        result = db_execute(
            "UPDATE unmatched_queries SET status = '已轉同義詞', resolved_term = %s WHERE query_text = %s OR query_id = %s",
            (official_term[:100], user_keyword, query_id)
        )
    except Exception as e:
        return server_error("資料庫寫入失敗", e)
    if result is None:
        for u in DEMO_UNMATCHED_QUERIES:
            if u["query_text"] == user_keyword or u.get("query_id") == query_id:
                u["status"] = "已轉同義詞"
                u["resolved_term"] = official_term

    return jsonify({"status": "success", "message": f"成功將「{user_keyword}」轉換為同義詞「{official_term}」！詞庫已即時更新。"}), 200

import signing
from flask import g
signing.install(app)

APPROVAL_PATHS = {
    "applications": "apps", "admin/scholarship-applications": "scholarships",
    "leave-requests": "leaves", "campus/certs": "certs",
}


@app.before_request
def validate_stamp_position():
    if request.method != "POST" or not request.path.endswith("/review"):
        return
    body = request.get_json(silent=True)
    if not isinstance(body, dict) or "stamp_position" not in body:
        return
    pos = body["stamp_position"]
    bounds = {"page": (1, 1000), "x": (0, 992), "y": (0, 1596),
              "width": (248, 248), "height": (158, 158),
              "pageWidth": (1240, 1240), "pageHeight": (1754, 1754)}
    if not isinstance(pos, dict) or pos.keys() != bounds.keys() or any(
            type(pos[k]) is not int or not lo <= pos[k] <= hi for k, (lo, hi) in bounds.items()):
        return jsonify(status="error", message="蓋印位置超出頁面範圍"), 400


@app.after_request
def audit_successful_review(response):
    if request.method != "POST" or not 200 <= response.status_code < 300:
        return response
    match = re.fullmatch(r"/api/(applications|admin/scholarship-applications|leave-requests|campus/certs)/([^/]+)/review", request.path)
    if not match or not session.get("username"):
        return response
    body = request.get_json(silent=True) or {}
    approved = body.get("action") == "approve" or body.get("status") == "已核准"
    record = APPROVAL_PATHS[match[1]] + "-" + match[2]
    action = {"pending_staff":"退回科助", "pending_director":"初審蓋章"}.get(g.get("sign_state"), "核准蓋章" if approved else "退回")
    write_audit_log("approval", record, action, after={
        "account": session["username"], "ip": client_ip(), "at": datetime.now().isoformat(),
        "seal": applications.current_seal() if approved else None,
        "stamp_position": body.get("stamp_position") if approved else None,
    })
    return response


@app.post("/api/admin/approval-view")
@role_required("管理員", "行政人員")
def audit_attachment_preview():
    body = request.get_json(silent=True) or {}
    if body.get("category") not in APPROVAL_PATHS.values() or not re.fullmatch(r"[a-zA-Z0-9_-]{1,36}", str(body.get("id", ""))) or type(body.get("index")) is not int:
        return jsonify(status="error", message="附件資料不完整"), 400
    write_audit_log("approval", f"{body['category']}-{body['id']}", "附件預覽",
                    after={"account": session.get("username"), "index": body["index"], "ip": client_ip()})
    return jsonify(status="success")


@app.route("/api/admin/audit-logs", methods=["GET"])
@role_required("管理員", "行政人員")
def get_audit_logs():
    """後台修改紀錄：誰在何時新增/修改/刪除了規章、同義詞、期限、申辦流程、連結 (R5)"""
    approvals = request.args.get("table_name") == "approval"
    if approvals:
        cursor = signing.database().execute("""SELECT document_id,action_type,operator_id,operator_name,
            client_ip,signed_at,COALESCE(signature_code,(SELECT s.signature_code FROM approval_audit_logs s
              WHERE s.document_id=v.document_id AND s.file_hash_sha256=v.file_hash_sha256 AND s.signature_code IS NOT NULL
              LIMIT 1)),file_hash_sha256,detail,seal FROM approval_audit_logs v ORDER BY id DESC LIMIT 200""")
        labels={"VIEW_ORIGINAL":"調閱","SIGN_STAFF":"核准蓋章","SIGN_DIRECTOR":"主任蓋章","REJECT":"退回"}
        entries=[dict(record_id=doc,action=detail or labels.get(action,action),action_type=action,
                      changed_by=name,after_json={"account":account,"seal":json.loads(seal) if seal else None},ip_address=ip,changed_at=at,
                      signature_code=code,file_hash_sha256=sha)
                 for doc,action,account,name,ip,at,code,sha,detail,seal in cursor]
        if entries:
            return jsonify(status="success",data=entries)
    clause = "WHERE table_name = 'approval' " if approvals else ""
    rows = fetch_db_rows("SELECT * FROM audit_logs " + clause + "ORDER BY changed_at DESC, log_id DESC LIMIT 200")
    if rows is None:
        rows = sorted(DEMO_AUDIT_LOGS, key=lambda x: x["log_id"], reverse=True)[:200]
    else:
        for r in rows:
            r["changed_at"] = str(r["changed_at"])
            for key in ("before_json", "after_json"):
                if isinstance(r.get(key), str):
                    try: r[key] = json.loads(r[key])
                    except Exception: pass
    table_filter = request.args.get("table_name")
    if table_filter:
        rows = [r for r in rows if r.get("table_name") == table_filter]
    return jsonify({"status": "success", "data": rows}), 200

@app.route("/api/admin/self-check", methods=["POST"])
@role_required("管理員")
def run_self_check():
    """一鍵執行全站自動檢測 (self_check.py)：強制切換離線示範模式跑完所有功能測試後自動還原，
    回傳每一項功能的測試結果與整體完成度，過程中建立的測試資料會自動清理。"""
    import self_check
    report = self_check.run_all()
    return jsonify({"status": "success", **report}), 200

def load_visitor_logs(days):
    """最近 days 天的訪客登記 (新到舊)；MySQL 離線時讀記憶體"""
    since = (datetime.now() - timedelta(days=days)).strftime("%Y-%m-%d %H:%M:%S")
    rows = fetch_db_rows("SELECT * FROM visitor_logs WHERE visited_at >= %s ORDER BY visited_at DESC, log_id DESC", (since,))
    if rows is None:
        rows = [dict(v) for v in DEMO_VISITOR_LOGS if v["visited_at"] >= since]
    for r in rows:
        r["visited_at"] = str(r["visited_at"])[:19]
    return rows

def mask_phone(phone):
    """列表只顯示手機前 4 碼與末 3 碼，完整號碼需匯出 CSV (會留修改紀錄)"""
    digits = re.sub(r"\D", "", phone or "")
    return f"{digits[:4]}-***-{digits[-3:]}" if len(digits) >= 8 else "***"

def _visitor_days():
    try:
        return min(max(int(request.args.get("days", 30)), 1), 365)
    except ValueError:
        return 30

@app.route("/api/admin/visitor-logs", methods=["GET"])
@role_required("管理員", "行政人員")
def get_visitor_logs():
    """訪客登記紀錄與統計 (來訪目的、感興趣科系、每日人數)，供招生與公關參考"""
    days = _visitor_days()
    rows = load_visitor_logs(days)
    count_by = lambda key: sorted(
        ({"name": k, "count": sum(1 for r in rows if r[key] == k)} for k in {r[key] for r in rows}),
        key=lambda x: -x["count"])
    daily = {}
    for r in rows:
        daily[r["visited_at"][:10]] = daily.get(r["visited_at"][:10], 0) + 1
    return jsonify({
        "status": "success",
        "days": days,
        "total": len(rows),
        "by_purpose": count_by("purpose"),
        "by_dept": count_by("target_dept"),
        "by_visitor_type": count_by("visitor_type"),
        "daily": [{"date": d, "count": daily[d]} for d in sorted(daily)],
        "data": [{**{k: r[k] for k in ("log_id", "visitor_name", "school_from", "purpose", "target_dept", "visitor_type", "visited_at")},
                  "phone": mask_phone(r["phone"])} for r in rows]
    }), 200

@app.route("/api/admin/visitor-logs/export.csv", methods=["GET"])
@role_required("管理員", "行政人員")
def export_visitor_logs():
    days = _visitor_days()
    rows = load_visitor_logs(days)
    buf = StringIO()
    writer = csv.writer(buf)
    writer.writerow(["編號", "登記時間", "姓名", "手機", "學校", "來訪目的", "感興趣科系", "身分"])
    for r in rows:
        writer.writerow([r["log_id"], r["visited_at"], r["visitor_name"], r["phone"], r["school_from"], r["purpose"], r["target_dept"], r.get("visitor_type", "")])
    # 匯出含完整手機號碼，留下誰在何時匯出的紀錄
    write_audit_log("visitor_logs", f"export-{days}d", "匯出", after={"days": days, "count": len(rows)})
    return Response("﻿" + buf.getvalue(), mimetype="text/csv",
                    headers={"Content-Disposition": f"attachment; filename=visitor_logs_{datetime.now():%Y%m%d}.csv"})

@app.route("/api/admin/search-feedback/stats", methods=["GET"])
@role_required("管理員", "行政人員")
def get_search_feedback_stats():
    """後台搜尋滿意度統計 (功能 4)"""
    feedbacks = fetch_db_rows("SELECT * FROM search_feedback")
    if feedbacks is None:
        feedbacks = DEMO_SEARCH_FEEDBACK
    else:
        for f in feedbacks:
            f["created_at"] = str(f["created_at"])
    total = len(feedbacks)
    helpful_count = sum(1 for f in feedbacks if f["is_helpful"] == 1)
    unhelpful_count = total - helpful_count
    rate = round((helpful_count / total * 100), 1) if total > 0 else 100.0
    return jsonify({
        "status": "success",
        "total_feedback": total,
        "helpful_count": helpful_count,
        "unhelpful_count": unhelpful_count,
        "satisfaction_rate": rate,
        "recent_feedbacks": sorted(feedbacks, key=lambda x: x.get("created_at", ""), reverse=True)[:10]
    }), 200


# ==========================================
# 7. 個人化課程地圖、擋修修復與骨牌被當試算 (功能 1 & 功能 5)
# ==========================================

COURSE_MAP_SQL = """
    SELECT c.course_id, c.course_name, c.credits, c.prerequisite_id, c.is_required,
           c.course_type, c.dept_id, c.semester_suggest, c.description,
           p.course_name as prerequisite_name
    FROM course_map c
    LEFT JOIN course_map p ON c.prerequisite_id = p.course_id
    WHERE c.course_id NOT LIKE 'HRS\\_%%'
    ORDER BY c.course_id ASC
"""
# 12/27：course_id 以 HRS_ 開頭的列只提供缺曠扣考用的全學期時數 (course_semester_hours)，不是課程地圖上的課，修課檢核不列出

# 全校共同的課程類別，「只看本科」時仍會顯示
PUBLIC_COURSE_TYPES = ("通識教育", "共同必修")

def load_course_map():
    """課程地圖：有連 MySQL 時讀 course_map，離線或資料表為空時回退 DEMO_COURSES"""
    rows = fetch_db_rows(COURSE_MAP_SQL)
    return rows if rows else DEMO_COURSES

# 【功能：修業進度與擋修】讀取學生歷年成績 (student_credits)，後面的擋修、畢業、重補修都用這份資料比對
def load_student_credits(student_id):
    """學生成績：有連 MySQL 時讀 student_credits，離線時回退 DEMO_STUDENT_CREDITS"""
    rows = fetch_db_rows(
        "SELECT course_id, semester, score, is_passed FROM student_credits WHERE student_id = %s ORDER BY semester ASC",
        (student_id,)
    )
    if rows is None:
        return [c for c in DEMO_STUDENT_CREDITS if c["student_id"] == student_id]
    # DECIMAL 轉 float 以便輸出 JSON
    return [{**r, "score": float(r["score"]) if r["score"] is not None else None} for r in rows]

def current_student_id():
    """登入的學生 (或綁定子女的家長) 學號；未登入或其他身分回傳 None"""
    if session.get("role") in ("學生", "家長"):
        return session.get("student_id")
    return None

DEMO_COURSE_IDS = {c["course_id"] for c in DEMO_COURSES}

def hide_untaken_demo_courses(courses, taken_ids):
    """用 import_my_data.py 匯入真實成績的學生 (修過示範以外的課) 不列出沒修過的示範課程；
    示範帳號的成績全是示範課程，清單不變"""
    if not set(taken_ids) - DEMO_COURSE_IDS:
        return courses
    return [c for c in courses if c["course_id"] not in DEMO_COURSE_IDS or c["course_id"] in taken_ids]

# 【功能：修業進度與擋修】同一科修多次時：有一次及格就算通過；整理出已通過 / 未通過的課程
def summarize_credits(credit_records):
    """整理成績：同一科重修時以最近一次成績為準，任何一次及格即視為通過"""
    passed, latest = set(), {}
    for r in credit_records:
        latest[r["course_id"]] = r
        if r["is_passed"]:
            passed.add(r["course_id"])
    failed = {cid for cid in latest if cid not in passed}
    return passed, failed, latest

@app.route("/api/courses", methods=["GET"])
def get_all_courses():
    """取得完整課程地圖（優先讀取 MySQL，離線回退 DEMO_COURSES）；?scope=mine 時只留通識、共同必修與本科課程"""
    courses = preferences.scope_filter(
        load_course_map(),
        lambda c: [c["dept_id"]] if c.get("dept_id") and c.get("course_type") not in PUBLIC_COURSE_TYPES else [])
    return jsonify({"status": "success", "data": courses}), 200

# 【功能：修業進度與擋修】逐科比對：先修科目 (prerequisite_id) 不在已通過清單 → 標成擋修；同時累加已修學分
@app.route("/api/courses/check", methods=["POST", "GET"])
def check_courses_prerequisites():
    """先修擋修檢核：
    - GET：登入學生自動從 student_credits 帶入成績
    - POST：未登入的手動模擬模式，由前端傳入 passed_course_ids
    """
    courses = load_course_map()
    failed_ids, latest = set(), {}
    student = None

    if request.method == "POST":
        mode = "manual"
        data = request.get_json(silent=True) or {}
        raw_ids = data.get("passed_course_ids")
        passed_ids = {str(cid) for cid in raw_ids} if isinstance(raw_ids, list) else set()
    else:
        student_id = current_student_id()
        if not student_id:
            return jsonify({"status": "error", "message": "請先登入學生帳號，或改用手動模擬模式"}), 401
        mode = "student"
        passed_ids, failed_ids, latest = summarize_credits(load_student_credits(student_id))
        courses = hide_untaken_demo_courses(courses, latest)
        # 12/27：家長看時標題要寫學生姓名 (王小明)，不是家長帳號名稱
        student = {"student_id": student_id, "full_name": student_full_name(student_id, session.get("full_name", "")),
                   "dept_name": session.get("dept_name", "")}

    total_passed_credits = 0
    required_passed_credits = 0
    elective_passed_credits = 0
    evaluated = []

    for c in courses:
        cid = c["course_id"]
        is_passed = cid in passed_ids
        pre_id = c.get("prerequisite_id")

        can_take = True
        missing_prereq = None
        if pre_id and pre_id not in passed_ids:
            can_take = False
            missing_prereq = {
                "prerequisite_id": pre_id,
                "prerequisite_name": c.get("prerequisite_name") or pre_id
            }

        if is_passed:
            total_passed_credits += c["credits"]
            if c.get("is_required", 1):
                required_passed_credits += c["credits"]
            else:
                elective_passed_credits += c["credits"]

        if is_passed:
            status = "passed"
        elif cid in failed_ids:
            status = "failed"
        elif not can_take:
            status = "blocked"
        else:
            status = "eligible"

        record = latest.get(cid)
        evaluated.append({
            **c,
            "is_passed": is_passed,
            "can_take": can_take,
            "is_blocked": not can_take and not is_passed,
            "missing_prerequisite": missing_prereq,
            "status": status,
            "score": record["score"] if record else None,
            "semester_taken": record["semester"] if record else None
        })

    return jsonify({
        "status": "success",
        "mode": mode,
        "student": student,
        "total_passed_credits": total_passed_credits,
        "required_passed_credits": required_passed_credits,
        "elective_passed_credits": elective_passed_credits,
        "graduation_threshold": GRADUATION_CREDIT_THRESHOLD,
        "progress_percent": round(min(100, (total_passed_credits / GRADUATION_CREDIT_THRESHOLD) * 100), 1),
        "courses": evaluated
    }), 200

@app.route("/api/student/courses/personalized", methods=["GET"])
def get_personalized_courses():
    """學號登入自動帶入課程地圖（免手動點選，直接顯示被擋哪幾門、下學期能選什麼）(功能 1)"""
    student_id = current_student_id()
    if not student_id:
        return jsonify({"status": "error", "message": "請先登入學生帳號"}), 401
    student = next((s for s in DEMO_STUDENTS if s["student_id"] == student_id),
                   {"student_id": student_id, "full_name": session.get("full_name", ""), "dept_name": session.get("dept_name", "")})

    courses = load_course_map()
    credit_records = load_student_credits(student_id)
    passed_ids, failed_ids, latest = summarize_credits(credit_records)
    course_map_dict = {c["course_id"]: c for c in courses}

    passed_courses = []
    failed_courses = []
    blocked_courses = []
    eligible_next_courses = []

    for c in courses:
        cid = c["course_id"]
        pre_id = c.get("prerequisite_id")

        if cid in passed_ids:
            rec = latest.get(cid)
            passed_courses.append({
                **c,
                "score": rec.get("score") if rec else None,
                "semester": rec.get("semester") if rec else None
            })
        elif pre_id and pre_id not in passed_ids:
            blocked_courses.append({
                **c,
                "blocked_by_id": pre_id,
                "blocked_by_name": course_map_dict.get(pre_id, {}).get("course_name", pre_id),
                "reason": f"先修科目【{course_map_dict.get(pre_id, {}).get('course_name', pre_id)}】未通過，系統自動擋修"
            })
        elif cid not in failed_ids:
            eligible_next_courses.append(c)

    for cid in failed_ids:
        f = latest[cid]
        c_info = course_map_dict.get(cid, {})
        # 尋找因這門課被當而連帶被擋的科目
        downstream = [c["course_name"] for c in courses if c.get("prerequisite_id") == cid]
        failed_courses.append({
            "course_id": cid,
            "course_name": c_info.get("course_name", cid),
            "credits": c_info.get("credits", 3),
            "score": f["score"],
            "semester": f["semester"],
            "is_required": c_info.get("is_required", 1),
            "downstream_blocked": downstream,
            "suggested_action": f"建議下學期或暑期優先安排重修；目前已連帶擋修：{', '.join(downstream)}" if downstream else "建議安排重修以補足必修學分。"
        })

    return jsonify({
        "status": "success",
        "student": student,
        "passed_courses": passed_courses,
        "failed_courses": failed_courses,
        "blocked_courses": blocked_courses,
        "eligible_next_courses": eligible_next_courses,
        "summary": {
            "passed_count": len(passed_courses),
            "failed_count": len(failed_courses),
            "blocked_count": len(blocked_courses),
            "eligible_next_count": len(eligible_next_courses),
            "total_passed_credits": sum(c["credits"] for c in passed_courses)
        }
    }), 200

@app.route("/api/student/graduation-audit", methods=["GET"])
def graduation_audit():
    """畢業缺課檢核：依學生入學年度的修業科目表 (curriculum/<dept_id>_<入學年>.json) 比對已通過與修課中的課程；
    沒有該屆修業科目表時回傳 available=False，前端改顯示擋修試算"""
    role = session.get("role")
    if not role:
        return jsonify({"status": "error", "message": "請先登入系統"}), 401
    student_id, err = _resolve_graduation_target_student(role, session.get("student_id"),
                                                         (request.args.get("student_id") or "").strip().upper() or None)
    if err:
        return jsonify({"status": "error", "message": err[0]}), err[1]
    if role == "老師" and not teacher_can_view_student(student_id):
        return jsonify({"status": "error", "message": "老師僅能查詢自己班級學生的資料"}), 403
    result = graduation_audit_for(student_id)
    if not result:
        return jsonify({"status": "success", "available": False}), 200
    return jsonify({"status": "success", "available": True, **result}), 200


def graduation_audit_for(student_id):
    """畢業缺課檢核結果 (沒有該屆修業科目表時回傳 None)；畢業門檻頁與③學習指標共用"""
    rows = fetch_db_rows("SELECT dept_id, admission_year, class_name FROM students WHERE student_id = %s", (student_id,))
    stu = rows[0] if rows else next((s for s in DEMO_STUDENTS if s["student_id"] == student_id), None)
    curriculum = load_curriculum(stu["dept_id"], stu["admission_year"]) if stu else None
    if not curriculum:
        return None

    course_by_id = {c["course_id"]: c for c in load_course_map()}
    credit_history = load_student_credits(student_id)
    # 這門課在更早的學期被當過，後來這筆才過的話算補修 (用來在修課紀錄後面標「補修」)
    earliest_fail_semester = {}
    for r in credit_history:
        if not r["is_passed"]:
            cid = r["course_id"]
            if cid not in earliest_fail_semester or r["semester"] < earliest_fail_semester[cid]:
                earliest_fail_semester[cid] = r["semester"]
    passed = [{"course_name": course_by_id[r["course_id"]]["course_name"], "credits": course_by_id[r["course_id"]]["credits"],
               "semester": r["semester"],
               "is_retake": r["course_id"] in earliest_fail_semester and earliest_fail_semester[r["course_id"]] < r["semester"]}
              for r in credit_history if r["is_passed"] and r["course_id"] in course_by_id]
    current = [c["course_name"] for c in get_dashboard_source().list_schedule(stu["class_name"], student_id)]
    term = current_academic_term(datetime.now().date())
    return audit_curriculum(curriculum, passed, current, f"{term['academic_year']}-{term['semester']}")

@app.route("/api/courses/what-if", methods=["POST"])
def what_if_course_failed():
    """「如果這門課被當」骨牌連鎖擋修試算器 (功能 5)"""
    data = request.get_json(silent=True) or {}
    target_id = str(data.get("hypothetical_failed_id", "CS102")).strip()

    courses = load_course_map()
    course_dict = {c["course_id"]: c for c in courses}
    target_course = course_dict.get(target_id)
    if not target_course:
        return jsonify({"status": "error", "message": "查無此課程"}), 404

    # 遞迴找出所有骨牌下游連鎖被擋科目
    cascade_blocked = []
    queue = [target_id]
    visited = set()

    while queue:
        curr = queue.pop(0)
        for c in courses:
            if c.get("prerequisite_id") == curr and c["course_id"] not in visited:
                visited.add(c["course_id"])
                cascade_blocked.append({
                    "course_id": c["course_id"],
                    "course_name": c["course_name"],
                    "credits": c["credits"],
                    "course_type": c.get("course_type", "專業必修"),
                    "semester_suggest": c.get("semester_suggest") or "後續學期",
                    "direct_prereq": course_dict.get(curr, {}).get("course_name", curr)
                })
                queue.append(c["course_id"])

    # 評估延畢風險
    has_capstone = any("專題" in c["course_name"] for c in cascade_blocked)
    total_blocked_credits = sum(c["credits"] for c in cascade_blocked)

    if has_capstone or len(cascade_blocked) >= 3:
        risk_level = "極高"
        risk_color = "red"
        impact_summary = f"⚠️ 延畢極高風險！因【{target_course['course_name']}】為核心先修樞紐，若被當將連帶骨牌擋修後續 {len(cascade_blocked)} 門必修（包含五年級實務專題），預估延畢 1 年！"
    elif len(cascade_blocked) >= 1:
        risk_level = "中等"
        risk_color = "amber"
        impact_summary = f"⚠️ 擋修風險：將連帶阻擋後續 {len(cascade_blocked)} 門先修科目（{total_blocked_credits} 學分），需於次學年同一學期重修。"
    else:
        risk_level = "低"
        risk_color = "emerald"
        impact_summary = f"ℹ️ 該科目無後續先修綁定，若不及格僅需補足學分，不影響後續課程選修。"

    return jsonify({
        "status": "success",
        "hypothetical_course": target_course,
        "risk_level": risk_level,
        "risk_color": risk_color,
        "total_blocked_credits": total_blocked_credits,
        "cascade_blocked_courses": cascade_blocked,
        "impact_summary": impact_summary,
        "remediation_plan": [
            f"1. 立即於期中退選或停修截止前評估是否辦理停修，避免成績單留下不及格紀錄。",
            f"2. 於下學期開學初向科辦登記暑期重修開班調查。",
            f"3. 調整選課計畫，優先確保先修鏈樞紐【{target_course['course_name']}】及格通過。"
        ]
    }), 200

# ==========================================
# 8b. 畢業門檻儀表板 API (學分進度環、證照門檻、同屆證照統計)
#     /api/student/graduation/dashboard、/api/student/graduation/export.csv、/api/teacher/class-summary
#     五專畢業學分 220、專業證照畢業門檻 2 張
# ==========================================

def _resolve_graduation_target_student(role, session_student_id, requested_id):
    """解析可查詢的學號，避免用 ?student_id= 查到別人的資料：學生/家長只能看自己，教職員/老師/管理員需指定學號"""
    if role == "學生":
        return session_student_id, None
    if role == "家長":
        if requested_id and requested_id != session_student_id:
            return None, ("無權查詢非本人子女之學生資料", 403)
        return session_student_id, None
    if role in TEACHER_AND_STAFF_ROLES:
        if not requested_id:
            return None, ("請提供欲查詢之學號 (student_id)", 400)
        return requested_id, None
    return None, ("此身分無權查詢畢業門檻儀表板", 403)

def _load_student_info(student_id):
    rows = fetch_db_rows("""
        SELECT s.student_id, s.full_name, s.dept_id, s.admission_year, s.class_name, d.dept_name
        FROM students s JOIN departments d ON s.dept_id = d.dept_id WHERE s.student_id = %s
    """, (student_id,))
    if rows:
        return rows[0]
    return next((s for s in DEMO_STUDENTS if s["student_id"] == student_id), None)

def _load_cohort(admission_year):
    """同屆 (同入學學年度) 學號與證照紀錄"""
    ids = fetch_db_rows("SELECT student_id FROM students WHERE admission_year = %s", (admission_year,))
    certs = fetch_db_rows("""
        SELECT c.student_id, c.cert_name, c.issue_date
        FROM certificates c JOIN students s ON c.student_id = s.student_id
        WHERE s.admission_year = %s AND c.kind = '證照' AND c.review_status = '已通過'
        ORDER BY c.issue_date DESC
    """, (admission_year,))
    if certs is None and ids is not None:  # 還沒執行 init_db.py 補欄位 (T10) 的舊資料庫
        certs = fetch_db_rows("""
            SELECT c.student_id, c.cert_name, c.issue_date
            FROM certificates c JOIN students s ON c.student_id = s.student_id
            WHERE s.admission_year = %s ORDER BY c.issue_date DESC
        """, (admission_year,))
    if ids is None or certs is None:
        ids = [{"student_id": s["student_id"]} for s in DEMO_STUDENTS if s["admission_year"] == admission_year]
        cohort_ids = {r["student_id"] for r in ids}
        certs = [c for c in DEMO_CERTIFICATES if c["student_id"] in cohort_ids]
    certs = [{**c, "issue_date": str(c.get("issue_date") or "")} for c in certs]
    return {r["student_id"] for r in ids}, certs

def _load_dept_requirements(dept_id):
    rows = fetch_db_rows("SELECT * FROM graduation_requirements WHERE dept_id = %s", (dept_id,))
    if rows:
        return rows[0]
    return DEMO_GRADUATION_REQUIREMENTS.get(dept_id, DEMO_GRADUATION_REQUIREMENTS["CS"])

# 【功能：畢業進度】已通過學分、證照張數與畢業門檻 (220 學分、2 張證照) 相比，算出還差多少
def _compute_graduation_dashboard(student_id):
    """單一學生的畢業學分/證照達成度、各類學分細拆，並與同屆比較證照；查無學生回傳 None"""
    student = _load_student_info(student_id)
    if not student:
        return None

    course_by_id = {c["course_id"]: c for c in load_course_map()}
    passed_ids, _, _ = summarize_credits(load_student_credits(student_id))
    passed_courses = [course_by_id[cid] for cid in passed_ids if cid in course_by_id]
    earned = sum(int(c["credits"]) for c in passed_courses)

    cohort_ids, cohort_certs = _load_cohort(student["admission_year"])
    cohort_size = len(cohort_ids)
    own_certs = [c for c in cohort_certs if c["student_id"] == student_id]
    own_cert_names = {c["cert_name"] for c in own_certs}

    certs_by_student, holders_by_cert = {}, {}
    for c in cohort_certs:
        certs_by_student.setdefault(c["student_id"], set()).add(c["cert_name"])
        holders_by_cert.setdefault(c["cert_name"], set()).add(c["student_id"])
    with_1plus = sum(1 for names in certs_by_student.values() if names)
    meeting_threshold = sum(1 for names in certs_by_student.values() if len(names) >= GRADUATION_CERT_REQUIREMENT)
    pct = lambda n: round(n / cohort_size * 100, 1) if cohort_size else 0

    # 各類學分細拆 (科專業必修/選修、通識與共同必修)，門檻取自該科畢業學分標準
    req = _load_dept_requirements(student["dept_id"])
    def category(name, required, types):
        got = sum(int(c["credits"]) for c in passed_courses if c.get("course_type") in types)
        return {"category": name, "required": int(required), "earned": got,
                "remaining": max(0, int(required) - got), "is_met": got >= int(required)}
    breakdown = [
        category("科專業必修", req["major_required_req"], ("專業必修",)),
        category("科專業選修", req["major_elective_req"], ("專業選修",)),
        category("通識與共同必修", req["general_req"], ("通識教育", "共同必修")),
    ]

    threshold = int(req.get("total_credits_req") or GRADUATION_CREDIT_THRESHOLD)
    meets_credits = earned >= threshold
    meets_certs = len(own_cert_names) >= GRADUATION_CERT_REQUIREMENT
    return {
        "student": {k: student.get(k) for k in ("student_id", "full_name", "dept_name", "admission_year", "class_name")},
        "credits": {
            "earned": earned,
            "threshold": threshold,
            "remaining": max(0, threshold - earned),
            "progress_percent": round(min(100, earned / threshold * 100), 1),
            "meets_requirement": meets_credits,
            "breakdown": breakdown,
            "english_threshold_name": req.get("english_threshold_name", "")
        },
        "certificates": {
            "owned_count": len(own_cert_names),
            "required": GRADUATION_CERT_REQUIREMENT,
            "meets_requirement": meets_certs,
            "list": own_certs
        },
        "overall_meets_graduation_requirement": meets_credits and meets_certs,
        "cohort": {
            "admission_year": student["admission_year"],
            "cohort_size": cohort_size,
            "students_with_1plus_cert": with_1plus,
            "percent_1plus_cert": pct(with_1plus),
            "students_meeting_cert_threshold": meeting_threshold,
            "percent_meeting_cert_threshold": pct(meeting_threshold),
            "cert_breakdown": sorted(
                [{"cert_name": name, "holder_count": len(h), "percent_of_cohort": pct(len(h))} for name, h in holders_by_cert.items()],
                key=lambda x: (-x["holder_count"], x["cert_name"])
            )
        }
    }

def _graduation_target_or_error():
    target, err = _resolve_graduation_target_student(session.get("role"), session.get("student_id"), request.args.get("student_id", "").strip() or None)
    if err:
        return None, (jsonify({"status": "error", "message": err[0]}), err[1])
    result = _compute_graduation_dashboard(target)
    if result is None:
        return None, (jsonify({"status": "error", "message": "查無此學號之學生資料"}), 404)
    return result, None

@app.route("/api/student/graduation/dashboard", methods=["GET"])
@login_required
def student_graduation_dashboard():
    result, error = _graduation_target_or_error()
    if error:
        return error
    return jsonify({"status": "success", **result}), 200

@app.route("/api/student/graduation/export.csv", methods=["GET"])
@login_required
def export_graduation_dashboard_csv():
    """畢業門檻儀表板匯出 CSV (UTF-8 BOM，Excel 可直接開啟)"""
    result, error = _graduation_target_or_error()
    if error:
        return error
    stu, credits, certs, cohort = result["student"], result["credits"], result["certificates"], result["cohort"]
    buf = StringIO()
    writer = csv.writer(buf)
    writer.writerow(["Smart UKN 畢業門檻儀表板匯出報表"])
    writer.writerow(["產出時間", datetime.now().strftime("%Y-%m-%d %H:%M:%S")])
    writer.writerow([])
    writer.writerow(["項目", "數值"])
    for label, value in [
        ("學號", stu["student_id"]), ("姓名", stu["full_name"]), ("科系", stu["dept_name"]),
        ("入學學年度", stu["admission_year"]), ("班級", stu["class_name"]),
        ("已獲學分", credits["earned"]), ("畢業學分門檻", credits["threshold"]), ("尚缺學分", credits["remaining"]),
        ("學分達成率(%)", credits["progress_percent"]),
        ("已取得證照數", certs["owned_count"]), ("畢業門檻證照數", certs["required"]),
        ("是否達成證照門檻", "是" if certs["meets_requirement"] else "否"),
        ("是否達成畢業條件", "是" if result["overall_meets_graduation_requirement"] else "否"),
    ]:
        writer.writerow([label, value])
    writer.writerow([])
    writer.writerow(["學分類別", "已修", "門檻", "尚缺"])
    for b in credits["breakdown"]:
        writer.writerow([b["category"], b["earned"], b["required"], b["remaining"]])
    writer.writerow([])
    writer.writerow(["同屆統計", ""])
    writer.writerow(["同屆人數", cohort["cohort_size"]])
    writer.writerow(["同屆至少 1 張證照人數", cohort["students_with_1plus_cert"]])
    writer.writerow(["同屆達成雙證照門檻人數", cohort["students_meeting_cert_threshold"]])
    writer.writerow([])
    writer.writerow(["證照名稱", "本屆持有人數", "占本屆比例(%)"])
    for c in cohort["cert_breakdown"]:
        writer.writerow([c["cert_name"], c["holder_count"], c["percent_of_cohort"]])

    response = make_response(buf.getvalue().encode("utf-8-sig"))
    response.headers["Content-Type"] = "text/csv; charset=utf-8"
    response.headers["Content-Disposition"] = f"attachment; filename=\"graduation_dashboard_{stu['student_id']}.csv\""
    return response

def _get_class_student_ids(class_name):
    rows = fetch_db_rows("SELECT student_id FROM students WHERE class_name = %s ORDER BY student_id", (class_name,))
    if rows:
        return [r["student_id"] for r in rows]
    return [s["student_id"] for s in DEMO_STUDENTS if s["class_name"] == class_name]

@app.route("/api/teacher/class-summary", methods=["GET"])
@role_required("老師", "行政人員", "管理員")
def teacher_class_summary():
    """導師班級總表：老師只能看自己帶的班，教職員/管理員可用 ?class_name= 指定班級"""
    class_name = request.args.get("class_name") or session.get("advised_class")
    if session.get("role") == "老師" and class_name != session.get("advised_class"):
        return jsonify({"status": "error", "message": "老師僅能查看自己的導師班"}), 403
    if not class_name:
        return jsonify({"status": "error", "message": "請提供欲查詢之班級名稱 (class_name)"}), 400
    student_ids = _get_class_student_ids(class_name)
    if not student_ids:
        return jsonify({"status": "error", "message": f"查無「{class_name}」班級的學生資料"}), 404
    students = []
    for sid in student_ids:
        data = _compute_graduation_dashboard(sid)
        if not data:
            continue
        students.append({
            "student_id": sid,
            "full_name": data["student"]["full_name"],
            "credits_earned": data["credits"]["earned"],
            "credits_threshold": data["credits"]["threshold"],
            "certs_owned": data["certificates"]["owned_count"],
            "certs_required": data["certificates"]["required"],
            "overall_meets_graduation_requirement": data["overall_meets_graduation_requirement"]
        })
    return jsonify({"status": "success", "class_name": class_name, "students": students}), 200

def _list_class_names():
    rows = fetch_db_rows("SELECT DISTINCT class_name FROM students WHERE class_name IS NOT NULL ORDER BY class_name")
    if rows:
        return [r["class_name"] for r in rows]
    return sorted({s["class_name"] for s in DEMO_STUDENTS if s.get("class_name")})

@app.route("/api/teacher/class-attendance", methods=["GET"])
@role_required("老師", "行政人員", "管理員")
def teacher_class_attendance():
    """班級出缺勤一覽 (T13)：班導只能看自己的導師班；教職員/管理員可用 ?class_name= 指定班級
    每位學生：曠課 / 遲到 / 病假次數、扣考風險 (ok / warning / banned)、快扣考的科目、近 7 天曠課、最近一次紀錄"""
    role = session.get("role")
    class_name = request.args.get("class_name") or session.get("advised_class")
    if role == "老師" and class_name != session.get("advised_class"):
        return jsonify({"status": "error", "message": "老師僅能查看自己的導師班"}), 403
    classes = [session.get("advised_class")] if role == "老師" else _list_class_names()
    if not class_name:
        if role == "老師":
            return jsonify({"status": "error", "message": "您目前沒有導師班"}), 404
        class_name = classes[0] if classes else None
    if not class_name:
        return jsonify({"status": "error", "message": "查無班級資料"}), 404

    names = {s["student_id"]: s["full_name"] for s in list_students()}
    hours = course_weekly_hours()
    source = get_attendance_source()
    week_ago = (datetime.now() - timedelta(days=7)).strftime("%Y-%m-%d")
    rank = {"ok": 0, "warning": 1, "banned": 2}
    students = []
    class_ids = _get_class_student_ids(class_name)
    leave_rows = get_dashboard_source().list_leave_requests_for_review(class_ids, None)
    for sid in class_ids:
        leaves = [r for r in leave_rows if r["student_id"] == sid]
        records = student_attendance_records(sid, leaves)
        summary = summarize_attendance(records, hours, course_semester_hours(), current_attendance_semester())
        students.append({
            "student_id": sid,
            "full_name": names.get(sid, sid),
            "totals": summary["totals"],
            "level": summary["overall_level"],
            "risk_courses": [{k: c[k] for k in ("course_name", "absent_count", "absent_hours", "counted_hours", "estimated", "manual_review", "exam_ban_threshold_hours", "remaining_hours", "level")}
                             for c in summary["courses"] if c["level"] != "ok"],
            "recent_absent": sum(1 for r in records if r["type"] == "曠課" and str(r["date"])[:10] >= week_ago),
            "last_date": max((str(r["date"])[:10] for r in records), default=""),
            "leaves": {"pending": sum(r["status"] == "待審核" for r in leaves),
                       "approved": sum(r["status"] == "已核准" for r in leaves),
                       "rejected": sum(r["status"] == "已退回" for r in leaves),
                       "items": [{k: r.get(k) for k in ("id", "leave_type", "start_date", "end_date", "periods", "status", "review_note")} for r in leaves]},
        })
    students.sort(key=lambda x: (-rank[x["level"]], -x["totals"]["曠課"], x["student_id"]))
    return jsonify({
        "status": "success",
        "class_name": class_name,
        "classes": classes,
        "summary": {
            "student_count": len(students),
            "banned": sum(1 for x in students if x["level"] == "banned"),
            "warning": sum(1 for x in students if x["level"] == "warning"),
            "absent_total": sum(x["totals"]["曠課"] for x in students),
            "recent_absent": sum(x["recent_absent"] for x in students),
        },
        "students": students,
    }), 200

@app.route("/api/teacher/class-overview", methods=["GET"])
@role_required("老師", "行政人員", "管理員")
def teacher_class_overview():
    """我的導師班總覽 (T16)：每位學生的出缺勤、學業預警、導生關懷一次看完
    班導只能看自己的導師班；教職員/管理員可用 ?class_name= 切換
    學業預警遵守個資授權：學生沒有授權導師查看時只回傳「沒有開放查看」"""
    from campus import counseling
    role = session.get("role")
    class_name = request.args.get("class_name") or session.get("advised_class")
    if role == "老師" and class_name != session.get("advised_class"):
        return jsonify({"status": "error", "message": "老師僅能查看自己的導師班"}), 403
    classes = [session.get("advised_class")] if role == "老師" else _list_class_names()
    if not class_name:
        if role == "老師":
            return jsonify({"status": "error", "message": "您目前沒有導師班"}), 404
        class_name = classes[0] if classes else None
    if not class_name:
        return jsonify({"status": "error", "message": "查無班級資料"}), 404

    names = {s["student_id"]: s["full_name"] for s in list_students()}
    ids = _get_class_student_ids(class_name)
    hours = course_weekly_hours()
    source = get_attendance_source()
    records = counseling.load_records(ids)
    students = []
    for sid in ids:
        att = summarize_attendance(student_attendance_records(sid), hours, course_semester_hours(), current_attendance_semester())
        if load_privacy_settings(sid)["advisor_alert_consent"]:
            w = compute_early_warning(sid)
            study = {"risk": w["risk_level"], "level": w["warning_level"], "failed_credits": w["failed_credits"],
                     "current_credits": w["current_credits"], "semester": w["semester"]}
        else:
            study = {"risk": "沒有開放查看", "level": "restricted"}
        mine = [r for r in records if r["student_id"] == sid]
        students.append({
            "student_id": sid, "full_name": names.get(sid, sid),
            "attendance": {"level": att["overall_level"], "absent": att["totals"]["曠課"], "late": att["totals"]["遲到"],
                           "risk_courses": [c["course_name"] for c in att["courses"] if c["level"] != "ok"]},
            "study": study,
            "counseling": {"count": len(mine), "last_date": mine[0]["talk_date"] if mine else "",
                           "pending": sum(1 for r in mine if r["follow_up"] and not r["follow_up_done"])},
        })
    # 需要關心的排前面：已扣考 / 學業需優先關心 / 學業要注意 / 快扣考 / 待追蹤
    def concern(x):
        return -(3 * (x["attendance"]["level"] == "banned") + 3 * (x["study"]["level"] == "critical")
                 + 2 * (x["study"]["level"] == "warning") + 2 * (x["attendance"]["level"] == "warning")
                 + x["counseling"]["pending"])
    students.sort(key=lambda x: (concern(x), x["student_id"]))
    return jsonify({
        "status": "success", "class_name": class_name, "classes": classes,
        "summary": {
            "student_count": len(students),
            "banned": sum(1 for x in students if x["attendance"]["level"] == "banned"),
            "attendance_warning": sum(1 for x in students if x["attendance"]["level"] == "warning"),
            "study_warning": sum(1 for x in students if x["study"]["level"] in ("warning", "critical")),
            "restricted": sum(1 for x in students if x["study"]["level"] == "restricted"),
            "not_talked": sum(1 for x in students if not x["counseling"]["count"]),
            "pending": sum(x["counseling"]["pending"] for x in students),
        },
        "students": students,
    }), 200

def _student_parent_phone(student_id):
    rows = fetch_db_rows("SELECT parent_phone FROM students WHERE student_id = %s", (student_id,))
    if rows:
        return rows[0].get("parent_phone") or ""
    stu = next((s for s in DEMO_STUDENTS if s["student_id"] == student_id), None)
    return (stu or {}).get("parent_phone") or ""

@app.route("/api/teacher/student-profile", methods=["GET"])
@role_required("老師", "行政人員", "管理員")
def teacher_student_profile():
    """學生個人總覽 (T17)：班導找學生談話前一頁看完一位學生的
    基本資料、出缺勤、學業預警、畢業門檻、請假紀錄、證照與競賽、獎懲與幹部、導生關懷紀錄
    班導只能看自己導師班的學生；教職員/管理員可看全校
    學業預警遵守個資授權：學生沒有授權導師查看時只回傳「沒有開放查看」"""
    from campus import counseling
    from campus import certificates as campus_certs
    from campus import records as campus_records
    student_id = request.args.get("student_id", "").strip()
    if not student_id:
        return jsonify({"status": "error", "message": "請提供學號 (student_id)"}), 400
    info = _load_student_info(student_id)
    if not info:
        return jsonify({"status": "error", "message": "查無此學號之學生資料"}), 404
    if session.get("role") == "老師" and info.get("class_name") != session.get("advised_class"):
        return jsonify({"status": "error", "message": "老師僅能查看自己導師班的學生"}), 403

    # 出缺勤
    att_records = get_attendance_source().list_records(student_id)
    att = summarize_attendance(student_attendance_records(student_id), course_weekly_hours(), course_semester_hours(), current_attendance_semester())
    week_ago = (datetime.now() - timedelta(days=7)).strftime("%Y-%m-%d")
    attendance = {
        "level": att["overall_level"],
        "totals": att["totals"],
        "recent_absent": sum(1 for r in att_records if r["type"] == "曠課" and str(r["date"])[:10] >= week_ago),
        "risk_courses": [{k: c[k] for k in ("course_name", "absent_hours", "counted_hours", "estimated", "manual_review", "exam_ban_threshold_hours", "remaining_hours", "level")}
                         for c in att["courses"] if c["level"] != "ok"],
        "recent_records": [{"date": str(r["date"])[:10], "course_name": r.get("course_name", ""), "type": r["type"]}
                           for r in att_records[:10]],
    }

    # 學業預警 (需學生授權)
    if load_privacy_settings(student_id)["advisor_alert_consent"]:
        w = compute_early_warning(student_id)
        study = {k: w[k] for k in ("risk_level", "warning_level", "semester", "current_credits", "failed_credits",
                                   "failed_courses", "blocked_courses", "warning_details", "advisor_session")}
    else:
        study = {"risk_level": "沒有開放查看", "warning_level": "restricted"}

    # 畢業門檻
    grad = _compute_graduation_dashboard(student_id)
    graduation = None
    if grad:
        c, ce = grad["credits"], grad["certificates"]
        graduation = {
            "credits_earned": c["earned"], "credits_threshold": c["threshold"], "credits_remaining": c["remaining"],
            "progress_percent": c["progress_percent"], "breakdown": c["breakdown"],
            "certs_owned": ce["owned_count"], "certs_required": ce["required"],
            "overall_meets": grad["overall_meets_graduation_requirement"],
        }

    # 請假紀錄
    leave_rows = get_dashboard_source().list_leave_requests_for_review([student_id], None)
    leaves = {
        "pending": sum(1 for r in leave_rows if r["status"] == "待審核"),
        "approved": sum(1 for r in leave_rows if r["status"] == "已核准"),
        "rejected": sum(1 for r in leave_rows if r["status"] == "已退回"),
        "data": [{k: r.get(k) for k in ("id", "leave_type", "start_date", "end_date", "periods", "reason", "status", "review_note", "submitted_at", "backfill_reason")}
                 | {"is_backfill": is_leave_backfill(r)} for r in leave_rows[:10]],
    }
    for item in leaves["data"]:
        for k in ("start_date", "end_date", "submitted_at"):
            if item.get(k) is not None:
                item[k] = str(item[k])[:16 if k == "submitted_at" else 10]

    # 證照、競賽、作品 (含待審核)
    mine = [i for i in campus_certs.submissions() if i["student_id"] == student_id]
    mine.sort(key=lambda i: (i["issue_date"] or i["created_at"]), reverse=True)
    certificates = {
        "approved": sum(1 for i in mine if i["status"] == "已通過"),
        "pending": sum(1 for i in mine if i["status"] == "待審核"),
        "data": [{**{k: i[k] for k in ("id", "kind", "name", "issuer", "issue_date", "award", "status", "review_note")},
                  "files": [{"url": f.get("url"), "name": f.get("name")} for f in (i.get("files") or [])]} for i in mine],
    }

    # 導生關懷紀錄
    talks = counseling.load_records([student_id])
    counseling_info = {
        "count": len(talks),
        "last_date": talks[0]["talk_date"] if talks else "",
        "pending": sum(1 for r in talks if r["follow_up"] and not r["follow_up_done"]),
        "data": [{k: r.get(k) for k in ("id", "talk_date", "method", "topic", "content", "follow_up", "follow_up_done")} for r in talks],
    }

    return jsonify({
        "status": "success",
        "student": {
            "student_id": info["student_id"], "full_name": info["full_name"], "class_name": info.get("class_name", ""),
            "dept_name": info.get("dept_name", ""), "admission_year": info.get("admission_year"),
            "parent_phone": _student_parent_phone(student_id),
        },
        "attendance": attendance,
        "study": study,
        "graduation": graduation,
        "leaves": leaves,
        "certificates": certificates,
        "records": campus_records.profile(student_id),
        "counseling": counseling_info,
    }), 200

# ==========================================
# 9. 申辦進度保存 API (功能 3: 我的申辦進度)
# ==========================================

def load_checklists():
    """申辦流程清單：有連 MySQL 時讀 checklist_items，離線時回退 DEMO_CHECKLISTS"""
    rows = fetch_db_rows("SELECT * FROM checklist_items ORDER BY item_id ASC")
    if rows is None:
        return DEMO_CHECKLISTS
    for r in rows:
        if isinstance(r.get("steps_json"), str):
            try: r["steps_json"] = json.loads(r["steps_json"])
            except Exception: r["steps_json"] = [r["steps_json"]]
    return rows

def load_checklist_progress(student_id):
    """回傳 {item_id: [已完成的 step_index]}；MySQL 離線時讀記憶體"""
    rows = fetch_db_rows(
        "SELECT item_id, step_index FROM checklist_progress WHERE student_id = %s AND done = 1 ORDER BY item_id, step_index",
        (student_id,)
    )
    if rows is None:
        return {item_id: sorted(steps) for item_id, steps in DEMO_CHECKLIST_PROGRESS.get(student_id, {}).items() if steps}
    progress = {}
    for r in rows:
        progress.setdefault(r["item_id"], []).append(r["step_index"])
    return progress

def save_checklist_step(student_id, item_id, step_index, done):
    conn = get_db_connection()
    if conn:
        try:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO checklist_progress (student_id, item_id, step_index, done) VALUES (%s, %s, %s, %s)
                ON DUPLICATE KEY UPDATE done = VALUES(done)
            """, (student_id, item_id, step_index, 1 if done else 0))
            conn.commit()
            cursor.close()
            conn.close()
            return
        except Exception:
            conn.close()
    steps = set(DEMO_CHECKLIST_PROGRESS.setdefault(student_id, {}).get(item_id, []))
    if done:
        steps.add(step_index)
    else:
        steps.discard(step_index)
    DEMO_CHECKLIST_PROGRESS[student_id][item_id] = sorted(steps)

@app.route("/api/checklist/progress", methods=["GET", "POST"])
def manage_checklist_progress():
    """登入學生的申辦步驟勾選進度 (checklist_progress)；未登入時不保存"""
    student_id = current_student_id()

    if request.method == "GET":
        if not student_id:
            return jsonify({"status": "success", "is_authenticated": False, "progress": {}}), 200
        return jsonify({"status": "success", "is_authenticated": True, "student_id": student_id, "progress": load_checklist_progress(student_id)}), 200

    # 只有學生本人可以勾選 (家長僅能查看)
    if not student_id or session.get("role") != "學生":
        return jsonify({"status": "error", "message": "請先以學生帳號登入，勾選進度才會保存"}), 401

    data = request.get_json(silent=True) or {}
    try:
        item_id = int(data.get("item_id"))
        step_index = int(data.get("step_index"))
    except (TypeError, ValueError):
        return jsonify({"status": "error", "message": "item_id 與 step_index 須為數字"}), 400
    done = data.get("done", data.get("is_completed", True)) in (True, 1, "1", "true")

    checklist = next((c for c in load_checklists() if c["item_id"] == item_id), None)
    if not checklist:
        return jsonify({"status": "error", "message": "找不到該申辦流程"}), 404
    if not 0 <= step_index < len(checklist.get("steps_json") or []):
        return jsonify({"status": "error", "message": "步驟編號超出範圍"}), 400

    # 防呆：步驟要照順序做，前面還沒勾不能勾後面；取消某一步時，後面已勾的一起取消
    done_steps = set(load_checklist_progress(student_id).get(item_id, []))
    if done:
        missing = [i + 1 for i in range(step_index) if i not in done_steps]
        if missing:
            return jsonify({"status": "error", "message": f"請先完成步驟 {missing[0]}，才能勾這一步"}), 400
    else:
        for later in sorted(s for s in done_steps if s > step_index):
            save_checklist_step(student_id, item_id, later, False)

    save_checklist_step(student_id, item_id, step_index, done)
    return jsonify({
        "status": "success",
        "message": "申辦進度已儲存！下次登入仍會保留。",
        "progress": load_checklist_progress(student_id).get(item_id, [])
    }), 200

@app.route("/api/student/my-applications", methods=["GET"])
def get_my_applications():
    """取得登入學生已開始辦理的申辦流程與完成度 (首頁「我進行中的申辦」)"""
    student_id = current_student_id()
    if not student_id:
        return jsonify({"status": "success", "requires_login": True, "data": []}), 200

    progress = load_checklist_progress(student_id)
    applications = []
    for chk in load_checklists():
        done_steps = progress.get(chk["item_id"], [])
        steps = chk.get("steps_json") or []
        if not done_steps or not steps:
            continue
        next_index = next((i for i in range(len(steps)) if i not in done_steps), None)
        applications.append({
            "item_id": chk["item_id"],
            "business_name": chk["business_name"],
            "category_name": chk.get("category_name", ""),
            "office_location": chk.get("office_location", ""),
            "contact_phone": chk.get("contact_phone", ""),
            "total_steps": len(steps),
            "completed_steps_count": len(done_steps),
            "completed_steps": done_steps,
            "progress_percent": round(len(done_steps) / len(steps) * 100),
            "is_completed": next_index is None,
            "next_step": steps[next_index] if next_index is not None else None
        })

    # 進行中的排前面，已全數完成的排後面
    applications.sort(key=lambda a: (a["is_completed"], -a["progress_percent"]))
    return jsonify({"status": "success", "requires_login": False, "data": applications}), 200

# ==========================================
# 10. 導師/家長預警通知與個資授權同意 API (功能 6)
# ==========================================

DEFAULT_PRIVACY_CONSENT = {"parent_alert_consent": 1, "advisor_alert_consent": 1}  # 預設兩項皆同意 (opt-out 而非 opt-in)

def load_privacy_settings(student_id):
    """讀取學生個資授權 (student_privacy_settings)；沒有紀錄時預設兩項皆同意"""
    rows = fetch_db_rows(
        "SELECT parent_alert_consent, advisor_alert_consent FROM student_privacy_settings WHERE student_id = %s",
        (student_id,))
    if rows:
        return {k: int(v) for k, v in rows[0].items()}
    if rows is None:
        return DEMO_PRIVACY_SETTINGS.get(student_id, dict(DEFAULT_PRIVACY_CONSENT))
    return dict(DEFAULT_PRIVACY_CONSENT)

@app.route("/api/student/privacy-consent", methods=["GET", "POST"])
@role_required("學生", "家長")
def manage_privacy_consent():
    """管理學生本人對家長/導師預警推播的個資授權 (功能 6)；家長可查看，只有學生本人可修改"""
    student_id = current_student_id()
    if not student_id:
        return jsonify({"status": "error", "message": "請先以學生帳號登入"}), 401

    if request.method == "GET":
        return jsonify({"status": "success", "student_id": student_id, "settings": load_privacy_settings(student_id)}), 200

    if request.method == "POST":
        if session.get("role") != "學生":
            return jsonify({"status": "error", "message": "個資授權只能由學生本人修改"}), 403
        data = request.get_json(silent=True) or {}
        consent = lambda *keys: 1 if next((data[k] for k in keys if k in data), 1) in (1, True, "1", "true") else 0
        settings = {
            "parent_alert_consent": consent("parent_alert_consent", "consent_parent"),
            "advisor_alert_consent": consent("advisor_alert_consent", "consent_advisor")
        }
        before = dict(load_privacy_settings(student_id))

        saved = db_execute(
            "INSERT INTO student_privacy_settings (student_id, parent_alert_consent, advisor_alert_consent) VALUES (%s, %s, %s) "
            "ON DUPLICATE KEY UPDATE parent_alert_consent = VALUES(parent_alert_consent), advisor_alert_consent = VALUES(advisor_alert_consent)",
            (student_id, settings["parent_alert_consent"], settings["advisor_alert_consent"]))
        if saved is None:
            DEMO_PRIVACY_SETTINGS[student_id] = settings
        if {k: int(before.get(k, 1)) for k in settings} != settings:
            write_audit_log("student_privacy_settings", student_id, "修改",
                            before={"student_id": student_id, **{k: int(before.get(k, 1)) for k in settings}},
                            after={"student_id": student_id, **settings})

        return jsonify({
            "status": "success",
            "message": "個資授權設定更新成功！依個人資料保護法規定已生效。",
            "settings": settings
        }), 200

@app.route("/api/student/emergency-contact", methods=["GET", "PUT"])
def manage_emergency_contact():
    """緊急聯絡電話 (students.parent_phone)：學生與綁定家長皆可查看／自行更新，不需要經過行政單位"""
    student_id = current_student_id()
    if not student_id:
        return jsonify({"status": "error", "message": "請先以學生或家長帳號登入"}), 401

    if request.method == "PUT":
        data = request.get_json(silent=True) or {}
        phone = str(data.get("parent_phone", "")).strip()[:30]
        if not phone:
            return jsonify({"status": "error", "message": "請輸入聯絡電話"}), 400
        # 防呆：只能有數字和 -、空白、+、() 這些常見符號 (擋英文字)，而且至少要有 7 個數字
        if not re.fullmatch(r"[0-9+\-\s()#]+", phone) or len(re.sub(r"\D", "", phone)) < 7:
            return jsonify({"status": "error", "message": "聯絡電話格式不正確，請確認後重新輸入"}), 400
        saved = db_execute("UPDATE students SET parent_phone = %s WHERE student_id = %s", (phone, student_id))
        if saved is None:
            stu = next((s for s in DEMO_STUDENTS if s["student_id"] == student_id), None)
            if stu:
                stu["parent_phone"] = phone
        return jsonify({"status": "success", "message": "緊急聯絡電話已更新", "parent_phone": phone}), 200

    rows = fetch_db_rows("SELECT parent_phone FROM students WHERE student_id = %s", (student_id,))
    if rows:
        phone = rows[0]["parent_phone"]
    else:
        stu = next((s for s in DEMO_STUDENTS if s["student_id"] == student_id), None)
        phone = stu.get("parent_phone") if stu else None
    return jsonify({"status": "success", "student_id": student_id, "parent_phone": phone or ""}), 200

def find_class_advisor(class_name):
    """班級導師姓名 (users.advised_class)；查無時回傳 None"""
    rows = fetch_db_rows("SELECT full_name FROM users WHERE role = '老師' AND advised_class = %s LIMIT 1", (class_name,))
    if rows:
        return rows[0]["full_name"]
    return next((u["full_name"] for u in DEMO_USERS if u["role"] == "老師" and u.get("advised_class") == class_name), None)

def compute_early_warning(student_id):
    """依最近一個正規學期 (上／下學期) 成績計算學業預警：不及格學分超過修習學分一半為「要注意」、超過三分之二為「需優先關心」；
    並列出因不及格而擋修的課程。12/27：暑修／重補修 (-3 以後) 不是學期，不算進預警比例 (以前 114-5 暑修 0 分會被當成
    「這學期不及格 3/3 學分」)，暑修沒過的另外列在 summer_failed (「暑修未通過」)"""
    from learning.logic import term_label
    records = load_student_credits(student_id)
    course_by_id = {c["course_id"]: c for c in load_course_map()}
    _, failed_ids, _ = summarize_credits(records)

    regular_terms = {r["semester"] for r in records if REGULAR_TERM.match(str(r["semester"]))}
    current_semester = max(regular_terms, key=_term_key) if regular_terms else None
    current = [r for r in records if r["semester"] == current_semester]
    credits_of = lambda r: int(course_by_id.get(r["course_id"], {}).get("credits") or 0)
    current_credits = sum(credits_of(r) for r in current)
    failed_now = [r for r in current if not r["is_passed"]]
    failed_credits = sum(credits_of(r) for r in failed_now)
    ratio = failed_credits / current_credits if current_credits else 0

    if ratio >= 2 / 3:
        level, risk_level, title = "critical", "需優先關心", "這學期不及格的學分超過三分之二"
    elif ratio >= 1 / 2:
        level, risk_level, title = "warning", "要注意", "這學期不及格的學分超過一半"
    elif failed_ids:
        level, risk_level, title = "notice", "有科目沒過", "有科目還沒通過，請規劃重補修"
    else:
        level, risk_level, title = "normal", "正常", "學業狀況良好"

    def course_label(cid):
        return course_by_id.get(cid, {}).get("course_name", cid)

    failed_courses = [{
        "course_id": r["course_id"], "course_name": course_label(r["course_id"]),
        "semester": r["semester"], "score": r["score"], "credits": credits_of(r)
    } for r in failed_now]
    # 暑修／重補修期間沒過、之後也還沒補過的課：另列「暑修未通過」，不算進學期預警
    passed_ids = {r["course_id"] for r in records if r["is_passed"]}
    summer_failed = [{
        "course_id": r["course_id"], "course_name": course_label(r["course_id"]), "semester": r["semester"],
        "term_label": term_label(r["semester"]), "score": r["score"], "credits": credits_of(r)
    } for r in records if not REGULAR_TERM.match(str(r["semester"])) and not r["is_passed"] and r["course_id"] not in passed_ids]
    blocked_courses = [{
        "course_id": c["course_id"], "course_name": c["course_name"], "blocked_by": course_label(c["prerequisite_id"])
    } for c in course_by_id.values() if c.get("prerequisite_id") in failed_ids]

    details = []
    if failed_courses:
        details.append(f"{current_semester} 學期不及格 {failed_credits} / {current_credits} 學分："
                       + "、".join(f"{c['course_name']} ({c['score']:g} 分)" if c["score"] is not None else c["course_name"] for c in failed_courses))
    if blocked_courses:
        details.append("因先修科目未通過而擋修：" + "、".join(f"{c['course_name']} (需先通過 {c['blocked_by']})" for c in blocked_courses))
    if summer_failed:
        details.append("暑修未通過 (不算進學期預警)：" + "、".join(
            f"{c['term_label']} {c['course_name']}" + (f" ({c['score']:g} 分)" if c["score"] is not None else "") for c in summer_failed))
    if level in ("warning", "critical"):
        details.append("建議儘速找導師談談，並規劃下學期重補修。")

    return {
        "warning_level": level,
        "risk_level": risk_level,
        "warning_title": title,
        "semester": current_semester,
        "current_credits": current_credits,
        "failed_credits": failed_credits,
        "failed_course_count": len(failed_courses),
        "failed_courses": failed_courses,
        "summer_failed": summer_failed,
        "blocked_courses": blocked_courses,
        "warning_details": details,
        "advisor_session": "建議找導師談談" if level in ("warning", "critical") else "目前不需要"
    }

@app.route("/api/student/early-warning", methods=["GET"])
@login_required
def get_student_early_warning():
    """學業與擋修風險預警（附帶個資法授權保護）(功能 6)
    學生/家長只能看本人 (綁定) 學號；老師只能看自己導師班學生；教職員/管理員可用 ?student_id= 查詢"""
    role = session.get("role")
    if role in ("學生", "家長"):
        student_id = session.get("student_id")
    elif role in TEACHER_AND_STAFF_ROLES:
        student_id = (request.args.get("student_id") or "").strip().upper()
        if not student_id:
            return jsonify({"status": "error", "message": "請提供學號 (student_id)"}), 400
    else:
        return jsonify({"status": "error", "message": "請先登入系統"}), 401

    student = _load_student_info(student_id) if student_id else None
    if not student:
        return jsonify({"status": "error", "message": "查無此學生"}), 404
    if role == "老師" and student["class_name"] != session.get("advised_class"):
        return jsonify({"status": "error", "message": "僅能查看自己導師班的學生"}), 403

    # 檢查個資授權：家長、導師需學生本人同意才能看到明細
    privacy = load_privacy_settings(student_id)
    if (role == "家長" and not privacy["parent_alert_consent"]) or (role == "老師" and not privacy["advisor_alert_consent"]):
        who = "家長" if role == "家長" else "導師"
        return jsonify({
            "status": "consent_restricted",
            "is_authorized": False,
            "message": f"⚠️ 學生本人尚未開啟【{who}學業預警同步授權】。依《個人資料保護法》及校園隱私政策，系統已保護學業警示明細。",
            "student_name": student["full_name"]
        }), 200
    if role == "老師" and not privacy.get("advisor_alert_consent"):
        return jsonify({
            "status": "consent_restricted",
            "is_authorized": False,
            "message": "⚠️ 學生本人尚未開啟【導師學業預警同步授權】，依《個人資料保護法》系統已保護學業警示明細。",
            "student_name": student["full_name"]
        }), 200

    advisor = find_class_advisor(student["class_name"])
    return jsonify({
        "status": "success",
        "is_authorized": True,
        "student": {k: student.get(k) for k in ("student_id", "full_name", "class_name", "dept_name")},
        "consent_parent": bool(privacy["parent_alert_consent"]),
        "consent_advisor": bool(privacy["advisor_alert_consent"]),
        **compute_early_warning(student_id),
        "counselling_office": {
            "office_name": "學務處生輔組",
            "location": "行政大樓 1 樓",
            "phone": "02-2632-1181 分機 464, 412",
            "advisor_name": advisor
        }
    }), 200

# ==========================================
# 11. 同義詞與行政申辦流程 API (功能 7)
# ==========================================

def load_knowledge_categories():
    """知識庫主分類：有連 MySQL 時讀 knowledge_categories，離線時回退 DEMO_CATEGORIES"""
    rows = fetch_db_rows("SELECT * FROM knowledge_categories ORDER BY sort_order ASC, category_id ASC")
    return rows if rows is not None else DEMO_CATEGORIES

@app.route("/api/categories", methods=["GET"])
def get_categories():
    return jsonify({"status": "success", "data": load_knowledge_categories()}), 200

@app.route("/api/checklists", methods=["GET", "POST"])
@write_roles_required("管理員", "行政人員")
def manage_checklists():
    if request.method == "GET":
        # 前台申辦清單只列 FORM_SCOPE_DEPT (目前資訊管理科)；後台管理 (?all=1，限行政人員) 看全部
        from applications.forms import display_name, in_form_scope, online_mode
        rows = load_checklists()
        if request.args.get("all") == "1" and session.get("role") in STAFF_AND_ADMIN_ROLES:
            # 後台編輯用：保留資料庫原名 (含編號)，存回去才不會把編號弄丟
            return jsonify({"status": "success", "data": [{**r, "online": online_mode(r)} for r in rows]}), 200
        # ?item=<id>：智慧搜尋找到的單一項目 (其他處室的也可以，清單裡沒列但要打得開)
        if request.args.get("item") is not None:
            raw = str(request.args.get("item") or "").strip()
            if not raw.isdigit() or len(raw) > 9:
                return jsonify({"status": "error", "message": "項目編號格式錯誤"}), 400
            hit = [r for r in rows if str(r.get("item_id")) == str(int(raw))]
            if not hit:
                return jsonify({"status": "error", "message": "找不到這個申辦項目"}), 404
            return jsonify({"status": "success", "data": [
                {**r, "business_name": display_name(r.get("business_name")), "online": online_mode(r),
                 "other_office": not in_form_scope(r)} for r in hit
            ]}), 200
        # 前台：只列資管科，照科網編號排好後把名稱前面的「01.」拿掉
        # item_id 照科網順序建的 (實習 01–08 再專題 01–09)；0 號自行上傳放最後
        # 沒有資管科資料 (例如沒接資料庫的示範模式) 就列全部，不要給空清單
        # 判斷「有沒有資管科資料」只看本科的項目；全校通用的線上表單 (停車證) 不算，不然沒資管科時清單只剩那幾筆
        from applications.forms import FORM_SCOPE_DEPT as _scope_dept
        scoped = [r for r in rows if in_form_scope(r)]
        has_dept_rows = any(str(r.get("item_id", "")) != "0" and _scope_dept in str(r.get("category_name") or "") for r in scoped)
        rows = sorted(scoped if has_dept_rows else rows, key=lambda r: (int(r.get("item_id") or 0) == 0, int(r.get("item_id") or 0)))
        return jsonify({"status": "success", "data": [
            {**r, "business_name": display_name(r.get("business_name")), "online": online_mode(r)} for r in rows
        ]}), 200

    if session.get("role") not in STAFF_AND_ADMIN_ROLES:
        return jsonify({"status": "error", "message": "權限不足"}), 403
    data = request.get_json(silent=True) or {}
    try:
        category_id = int(data.get("category_id", 1))
    except (TypeError, ValueError):
        return jsonify({"status": "error", "message": "類別 ID 格式錯誤"}), 400
    raw_steps = data.get("steps_json") if data.get("steps_json") is not None else data.get("steps", [])
    if isinstance(raw_steps, str):
        raw_steps = [s.strip() for s in raw_steps.splitlines() if s.strip()]
    item = {
        "category_id": category_id,
        "category_name": data.get("category_name", "課務組"),
        "business_name": str(data.get("business_name", "")).strip(),
        "steps_json": raw_steps if isinstance(raw_steps, list) else [],
        "required_docs": data.get("required_docs", ""),
        "office_hours": data.get("office_hours", "週一至週五 08:30 - 17:00"),
        "office_location": data.get("office_location", "行政大樓 2 樓"),
        "contact_phone": data.get("contact_phone", "02-2632-1181"),
        "form_download_url": data.get("form_download_url", ""),
        "system_url": data.get("system_url", ""),
        "deadline_week_info": data.get("deadline_week_info", ""),
        "related_kb_id": data.get("related_kb_id"),
        "audience": data.get("audience", "學生")
    }
    if not item["business_name"]:
        return jsonify({"status": "error", "message": "申辦項目名稱為必填"}), 400
    try:
        result = db_execute(
            "INSERT INTO checklist_items (category_id, category_name, business_name, steps_json, required_docs, office_hours, "
            "office_location, contact_phone, form_download_url, system_url, deadline_week_info, related_kb_id, audience) "
            "VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)",
            (item["category_id"], item["category_name"], item["business_name"], json.dumps(item["steps_json"], ensure_ascii=False),
             item["required_docs"], item["office_hours"], item["office_location"], item["contact_phone"], item["form_download_url"],
             item["system_url"], item["deadline_week_info"], item["related_kb_id"], item["audience"])
        )
    except Exception as e:
        return server_error("資料庫寫入失敗", e)
    if result:
        item = {"item_id": result["lastrowid"], **item}
    else:
        item = {"item_id": max([c["item_id"] for c in DEMO_CHECKLISTS], default=0) + 1, **item}
        DEMO_CHECKLISTS.append(item)
    write_audit_log("checklist_items", item["item_id"], "新增", after=item)
    return jsonify({"status": "success", "message": "申辦指引流程新增成功！", "data": item}), 201


@app.route("/api/checklists/<int:item_id>", methods=["PUT", "DELETE"])
@role_required("管理員", "行政人員")
def update_or_delete_checklist(item_id):
    global DEMO_CHECKLISTS
    rows = fetch_db_rows("SELECT * FROM checklist_items WHERE item_id = %s", (item_id,))
    use_mysql = rows is not None
    if use_mysql:
        target = dict(rows[0]) if rows else None
    else:
        target = next((c for c in DEMO_CHECKLISTS if c["item_id"] == item_id), None)
    if not target:
        return jsonify({"status": "error", "message": "找不到該申辦項目"}), 404
    before = dict(target)

    if request.method == "DELETE":
        try:
            if use_mysql:
                db_execute("DELETE FROM checklist_items WHERE item_id = %s", (item_id,))
            else:
                DEMO_CHECKLISTS = [c for c in DEMO_CHECKLISTS if c["item_id"] != item_id]
        except Exception as e:
            return server_error("資料庫刪除失敗", e)
        write_audit_log("checklist_items", item_id, "刪除", before=before)
        return jsonify({"status": "success", "message": "申辦項目已刪除！"}), 200

    data = request.get_json(silent=True) or {}
    try:
        category_id = int(data.get("category_id", target.get("category_id", 1)))
    except (TypeError, ValueError):
        return jsonify({"status": "error", "message": "類別 ID 格式錯誤"}), 400
    existing_steps = target.get("steps_json", [])
    if isinstance(existing_steps, str):
        try:
            existing_steps = json.loads(existing_steps)
        except Exception:
            existing_steps = [existing_steps] if existing_steps else []
    raw_steps = data.get("steps_json") if data.get("steps_json") is not None else data.get("steps", existing_steps)
    if isinstance(raw_steps, str):
        raw_steps = [s.strip() for s in raw_steps.splitlines() if s.strip()]
    updated = {
        "category_id": category_id,
        "category_name": str(data.get("category_name", target.get("category_name", "課務組"))).strip() or "課務組",
        "business_name": str(data.get("business_name", target.get("business_name", ""))).strip(),
        "steps_json": raw_steps if isinstance(raw_steps, list) else [],
        "required_docs": data.get("required_docs", target.get("required_docs", "")),
        "office_hours": data.get("office_hours", target.get("office_hours", "週一至週五 08:30 - 17:00")),
        "office_location": data.get("office_location", target.get("office_location", "行政大樓 2 樓")),
        "contact_phone": data.get("contact_phone", target.get("contact_phone", "02-2632-1181")),
        "form_download_url": data.get("form_download_url", target.get("form_download_url", "")),
        "system_url": data.get("system_url", target.get("system_url", "")),
        "deadline_week_info": data.get("deadline_week_info", target.get("deadline_week_info", "")),
        "related_kb_id": data.get("related_kb_id", target.get("related_kb_id")),
        "audience": data.get("audience", target.get("audience", "學生")),
    }
    if not updated["business_name"]:
        return jsonify({"status": "error", "message": "申辦項目名稱為必填"}), 400
    try:
        if use_mysql:
            db_execute(
                "UPDATE checklist_items SET category_id=%s, category_name=%s, business_name=%s, steps_json=%s, "
                "required_docs=%s, office_hours=%s, office_location=%s, contact_phone=%s, form_download_url=%s, "
                "system_url=%s, deadline_week_info=%s, related_kb_id=%s, audience=%s WHERE item_id=%s",
                (updated["category_id"], updated["category_name"], updated["business_name"],
                 json.dumps(updated["steps_json"], ensure_ascii=False), updated["required_docs"],
                 updated["office_hours"], updated["office_location"], updated["contact_phone"],
                 updated["form_download_url"], updated["system_url"], updated["deadline_week_info"],
                 updated["related_kb_id"], updated["audience"], item_id)
            )
        else:
            target.update(updated)
    except Exception as e:
        return server_error("資料庫更新失敗", e)
    after = {"item_id": item_id, **updated}
    write_audit_log("checklist_items", item_id, "修改", before=before, after=after)
    return jsonify({"status": "success", "message": "申辦項目已更新！", "data": after}), 200

def load_synonyms():
    """同義詞：有連 MySQL 時讀 synonym_dictionary，離線時回退 DEMO_SYNONYMS"""
    rows = fetch_db_rows("SELECT * FROM synonym_dictionary ORDER BY synonym_id ASC")
    return rows if rows is not None else DEMO_SYNONYMS

def add_synonym(user_keyword, official_term, category_id):
    """新增同義詞並留修改紀錄，回傳新增的資料；資料庫寫入失敗時拋出例外"""
    item = {"category_id": category_id, "user_keyword": user_keyword, "official_term": official_term}
    result = db_execute(
        "INSERT INTO synonym_dictionary (category_id, user_keyword, official_term) VALUES (%s, %s, %s)",
        (category_id, user_keyword, official_term)
    )
    if result:
        item = {"synonym_id": result["lastrowid"], **item}
    else:
        item = {"synonym_id": max([s["synonym_id"] for s in DEMO_SYNONYMS], default=0) + 1, **item}
        DEMO_SYNONYMS.append(item)
    write_audit_log("synonym_dictionary", item["synonym_id"], "新增", after=item)
    return item

@app.route("/api/synonyms", methods=["GET", "POST"])
@write_roles_required("管理員", "行政人員")
def manage_synonyms():
    if request.method == "GET":
        return jsonify({"status": "success", "data": load_synonyms()}), 200

    if session.get("role") not in STAFF_AND_ADMIN_ROLES:
        return jsonify({"status": "error", "message": "權限不足"}), 403
    data = request.get_json(silent=True) or {}
    uk = str(data.get("user_keyword", "")).strip()
    ot = str(data.get("official_term", "")).strip()
    try:
        cid = int(data.get("category_id", 1))
    except (TypeError, ValueError):
        return jsonify({"status": "error", "message": "類別 ID 格式錯誤"}), 400
    if not uk or not ot:
        return jsonify({"status": "error", "message": "俗稱關鍵字與官方標準名稱為必填"}), 400
    try:
        item = add_synonym(uk, ot, cid)
    except Exception as e:
        return server_error("資料庫寫入失敗", e)
    return jsonify({"status": "success", "message": "同義詞新增成功！", "id": item["synonym_id"]}), 201

@app.route("/api/synonyms/<int:synonym_id>", methods=["DELETE"])
@role_required("管理員", "行政人員")
def delete_synonym(synonym_id):
    global DEMO_SYNONYMS
    target = next((s for s in load_synonyms() if s["synonym_id"] == synonym_id), None)
    if not target:
        return jsonify({"status": "error", "message": "找不到該同義詞"}), 404
    try:
        result = db_execute("DELETE FROM synonym_dictionary WHERE synonym_id = %s", (synonym_id,))
    except Exception as e:
        return server_error("資料庫寫入失敗", e)
    if result is None:
        DEMO_SYNONYMS = [s for s in DEMO_SYNONYMS if s["synonym_id"] != synonym_id]
    write_audit_log("synonym_dictionary", synonym_id, "刪除", before=target)
    return jsonify({"status": "success", "message": "同義詞刪除成功！"}), 200

# ==========================================
# 12. 規章知識庫維護與健康狀態 API
# ==========================================

def load_rules():
    """校規條文：有連 MySQL 時讀 knowledge_base (帶出分類名稱)，離線時回退 DEMO_KNOWLEDGE_BASE"""
    rows = fetch_db_rows(
        "SELECT k.*, c.category_name FROM knowledge_base k "
        "LEFT JOIN knowledge_categories c ON k.category_id = c.category_id ORDER BY k.id ASC")
    return rows if rows is not None else DEMO_KNOWLEDGE_BASE

def parse_rule_payload(data, current=None):
    """校規條文欄位：修改時沒傳的欄位沿用原值，回傳 (item, 錯誤訊息)"""
    current = current or {}
    try:
        category_id = int(data.get("category_id", current.get("category_id", 1)))
        page = int(data.get("page", current.get("page", 1)) or 1)
    except (TypeError, ValueError):
        return None, "分類與頁碼必須是數字"
    category = next((c for c in load_knowledge_categories() if c["category_id"] == category_id), None)
    if not category:
        return None, "分類不存在"
    item = {
        "category_id": category_id,
        "category_name": category["category_name"],
        "subcategory": str(data.get("subcategory", current.get("subcategory", "")) or "規章辦法").strip(),
        "keyword": str(data.get("keyword", current.get("keyword", ""))).strip(),
        "official_term": str(data.get("official_term", current.get("official_term", ""))).strip(),
        "content": str(data.get("content", current.get("content", ""))).strip(),
        "doc_name": str(data.get("doc_name", current.get("doc_name", "")) or "康寧大學法規.pdf").strip(),
        "page": page,
        "url": str(data.get("url", current.get("url", "")) or "https://www.ukn.edu.tw").strip()
    }
    if not item["keyword"] or not item["content"]:
        return None, "關鍵字與條文內容為必填"
    return item, None

RULE_DB_COLUMNS = ("category_id", "subcategory", "keyword", "official_term", "content", "doc_name", "page", "url")

@app.route("/api/rules", methods=["GET", "POST"])
@write_roles_required("管理員", "行政人員")
def manage_rules():
    if request.method == "GET":
        return jsonify({"status": "success", "data": load_rules()}), 200

    if session.get("role") not in STAFF_AND_ADMIN_ROLES:
        return jsonify({"status": "error", "message": "權限不足"}), 403
    item, error = parse_rule_payload(request.get_json(silent=True) or {})
    if error:
        return jsonify({"status": "error", "message": error}), 400
    try:
        result = db_execute(
            f"INSERT INTO knowledge_base ({', '.join(RULE_DB_COLUMNS)}) VALUES ({', '.join(['%s'] * len(RULE_DB_COLUMNS))})",
            tuple(item[c] for c in RULE_DB_COLUMNS)
        )
    except Exception as e:
        return server_error("資料庫寫入失敗", e)
    if result:
        item = {"id": result["lastrowid"], **item, "updated_at": datetime.now().strftime("%Y-%m-%d")}
    else:
        item = {"id": max([r["id"] for r in DEMO_KNOWLEDGE_BASE], default=0) + 1, **item,
                "updated_at": datetime.now().strftime("%Y-%m-%d")}
        DEMO_KNOWLEDGE_BASE.append(item)
    write_audit_log("knowledge_base", item["id"], "新增", after=item)
    return jsonify({"status": "success", "message": "校規條文新增成功！", "data": item}), 201

@app.route("/api/rules/<int:rule_id>", methods=["PUT", "DELETE"])
@role_required("管理員", "行政人員")
def update_or_delete_rule(rule_id):
    global DEMO_KNOWLEDGE_BASE
    target = next((r for r in load_rules() if r["id"] == rule_id), None)
    if not target:
        return jsonify({"status": "error", "message": "找不到該條文"}), 404
    before = dict(target)

    if request.method == "DELETE":
        try:
            result = db_execute("DELETE FROM knowledge_base WHERE id = %s", (rule_id,))
        except Exception as e:
            return server_error("資料庫寫入失敗", e)
        if result is None:
            DEMO_KNOWLEDGE_BASE = [r for r in DEMO_KNOWLEDGE_BASE if r["id"] != rule_id]
        write_audit_log("knowledge_base", rule_id, "刪除", before=before)
        return jsonify({"status": "success", "message": "條文已成功刪除！"}), 200

    item, error = parse_rule_payload(request.get_json(silent=True) or {}, current=target)
    if error:
        return jsonify({"status": "error", "message": error}), 400
    try:
        result = db_execute(
            f"UPDATE knowledge_base SET {', '.join(f'{c} = %s' for c in RULE_DB_COLUMNS)} WHERE id = %s",
            tuple(item[c] for c in RULE_DB_COLUMNS) + (rule_id,)
        )
    except Exception as e:
        return server_error("資料庫寫入失敗", e)
    item["updated_at"] = datetime.now().strftime("%Y-%m-%d")
    if result is None:
        target.update(item)
    item = {"id": rule_id, **item}
    write_audit_log("knowledge_base", rule_id, "修改", before=before, after=item)
    return jsonify({"status": "success", "message": "條文更新成功！", "data": item}), 200

# ==========================================
# 13. 學生專區統一入口連結 API (/api/links)
#     連結網址集中存放於 links.json，後台可新增/修改/刪除
# ==========================================

LINKS_FILE = os.getenv("LINKS_FILE", os.path.join(os.path.dirname(os.path.abspath(__file__)), "links.json"))
links_lock = threading.Lock()

def load_quick_links():
    if not os.path.exists(LINKS_FILE):
        return {"categories": [], "links": []}
    with open(LINKS_FILE, encoding="utf-8") as f:
        return json.load(f)

def save_quick_links(data):
    # 先寫暫存檔再取代，避免寫到一半中斷導致設定檔損毀
    tmp_path = LINKS_FILE + ".tmp"
    with open(tmp_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    os.replace(tmp_path, LINKS_FILE)

def parse_link_payload(data, categories):
    """驗證連結欄位，回傳 (item, 錯誤訊息)"""
    title = str(data.get("title", "")).strip()
    url = str(data.get("url", "")).strip() or "#"
    category = str(data.get("category", "")).strip()
    if not title:
        return None, "連結名稱為必填"
    if category not in {c["key"] for c in categories}:
        return None, "分類不存在"
    # 僅允許 http(s) 或尚未設定的 "#"，避免 javascript: 等危險網址
    if url != "#" and not url.lower().startswith(("http://", "https://")):
        return None, "網址必須以 http:// 或 https:// 開頭，尚未確定請填 #"
    return {
        "category": category,
        "title": title,
        "description": str(data.get("description", "")).strip(),
        "url": url,
        "group": str(data.get("group", "")).strip(),
        "todo": str(data.get("todo", "")).strip()
    }, None

# 校方「線上系統」清單 (db_migrations 匯入的 online_systems 表，33 個) 併進「常用系統」，
# 兩邊網址相同的只留 links.json 那筆 (那邊有手寫說明)；連不到 MySQL 時改讀同一份匯入資料，示範模式也看得到。
# 這些是唯讀的：id 從 OFFICIAL_LINK_ID_BASE 起跳，後台編輯/刪除只針對 links.json。
OFFICIAL_LINK_ID_BASE = 10000


def _official_link_category(row):
    text = f"{row.get('name', '')} {row.get('office', '')} {row.get('purpose', '')} {row.get('description', '')}"
    for words, key in ((("新生",), "freshman"), (("宿舍", "住宿"), "dorm"), (("實習", "證照", "證書", "工讀", "競賽"), "career"),
                       (("會計", "付款", "學雜費", "減免", "助學"), "finance"), (("請假", "學務", "遺失", "報修", "總務", "勞作", "服務學習", "班會"), "life")):
        if any(w in text for w in words):
            return key
    return "study"


def _link_key(url):
    return re.sub(r"^https?://", "", str(url or "").strip().lower()).rstrip("/")


def load_official_systems():
    rows = None
    conn = get_db_connection()
    if conn:
        try:
            cursor = conn.cursor(dictionary=True)
            cursor.execute("SELECT id, name, office, purpose, description, url FROM online_systems ORDER BY id")
            rows = cursor.fetchall()
        except Exception:
            rows = None  # 還沒套用 db_migrations 的資料庫沒有這張表
        finally:
            conn.close()
    if rows is None:
        rows = OFFLINE_DATA.get("online_systems", [])
    return rows


def merged_quick_links(data):
    seen = {_link_key(l.get("url")) for l in data["links"]}
    merged = list(data["links"])
    for row in load_official_systems():
        key = _link_key(row.get("url"))
        if not key or key in seen:
            continue
        seen.add(key)
        desc = " · ".join(v for v in (row.get("office"), row.get("purpose"), row.get("description")) if v)
        merged.append({"id": OFFICIAL_LINK_ID_BASE + int(row["id"]), "category": _official_link_category(row), "title": row["name"],
                       "description": desc, "url": row["url"], "group": "", "official": True})
    return merged


@app.route("/api/links", methods=["GET", "POST"])
@write_roles_required("管理員", "行政人員")
def manage_quick_links():
    if request.method == "GET":
        data = load_quick_links()
        # ?with_systems=1：學生「常用系統」與首頁搜尋用，多併入校方線上系統清單；後台編輯頁不帶，只看得到可以改的 links.json
        links = merged_quick_links(data) if request.args.get("with_systems") == "1" else data["links"]
        return jsonify({"status": "success", "categories": data["categories"], "data": links}), 200
    with links_lock:
        data = load_quick_links()
        item, error = parse_link_payload(request.get_json(silent=True) or {}, data["categories"])
        if error:
            return jsonify({"status": "error", "message": error}), 400
        item = {"id": max([l["id"] for l in data["links"]], default=0) + 1, **item}
        data["links"].append(item)
        save_quick_links(data)
    write_audit_log("links", item["id"], "新增", after=item)
    return jsonify({"status": "success", "message": "連結新增成功！", "data": item}), 201

@app.route("/api/links/<int:link_id>", methods=["PUT", "DELETE"])
@role_required("管理員", "行政人員")
def update_or_delete_quick_link(link_id):
    with links_lock:
        data = load_quick_links()
        target = next((l for l in data["links"] if l["id"] == link_id), None)
        if not target:
            return jsonify({"status": "error", "message": "找不到該連結"}), 404
        if request.method == "DELETE":
            data["links"].remove(target)
            save_quick_links(data)
            write_audit_log("links", link_id, "刪除", before=target)
            return jsonify({"status": "success", "message": "連結已刪除！"}), 200
        item, error = parse_link_payload(request.get_json(silent=True) or {}, data["categories"])
        if error:
            return jsonify({"status": "error", "message": error}), 400
        before = dict(target)
        target.update(item)
        save_quick_links(data)
    write_audit_log("links", link_id, "修改", before=before, after=target)
    return jsonify({"status": "success", "message": "連結更新成功！", "data": target}), 200

# ==========================================
# 11h. 獎助學金資格比對 (/api/scholarships/match)
#      依登入學生的年級、科系、操行、身分別與前一學期成績 (學業平均、修習學分、不及格、記過) 逐筆比對。
#      12/27：學校成績是百分制，不比 GPA (沒有公開換算表)；條件照學校寫法 (db_migrations/0049)。
#      分三種 (12/24)：
#      - 確定符合：系統查得到的條件全部通過，沒有查不到的
#      - 要確認：沒有不通過的，但身分別沒登記或沒有成績紀錄，系統判斷不了
#      - 不符合：有條件沒通過；只差一點成績的另外標 near (「差一點就符合」)
#      家長可查看子女的比對結果，但個人條件只顯示符合／不符合，不顯示具體數值。
# ==========================================

SCHOLARSHIP_URGENT_DAYS = 7
# 「差一點就符合」的範圍：學業平均差 3 分以內、修習學分差 2 學分以內、操行差 3 分以內、前學期只有 1 科不及格
SCHOLARSHIP_NEAR_AVG = 3
SCHOLARSHIP_NEAR_CREDITS = 2
SCHOLARSHIP_NEAR_CONDUCT = 3
SCHOLARSHIP_NEAR_FAILS = 1

def _num(value):
    """DECIMAL / 字串轉 float，None 保持 None"""
    return float(value) if value not in (None, "") else None

def _split_list(value):
    return [x.strip() for x in str(value or "").split(",") if x.strip()]

def _date_str(value):
    return value.strftime("%Y-%m-%d") if hasattr(value, "strftime") else value

def load_scholarships():
    rows = fetch_db_rows("SELECT * FROM scholarships ORDER BY deadline ASC")
    if rows is None:
        rows = DEMO_SCHOLARSHIPS
    # 12/27：GPA 門檻不再使用 (學校成績是百分制，db_migrations/0049)；條件欄位補預設值 (還沒套用 0049 的資料庫)
    return [{**{k: v for k, v in r.items() if k != "min_gpa"}, "deadline": _date_str(r["deadline"]), "min_conduct": _num(r.get("min_conduct")),
             "min_avg": _num(r.get("min_avg")), "min_credits": r.get("min_credits"),
             "no_demerit_required": int(r.get("no_demerit_required") or 0),
             "self_check_items": r.get("self_check_items"), "self_check_private": int(r.get("self_check_private") or 0),
             "academic_note": r.get("academic_note"), "min_year_conduct": _num(r.get("min_year_conduct")),
             "year_all_pass": int(r.get("year_all_pass") or 0)} for r in rows]

def load_scholarship_profile(student_id, today):
    """比對用的學生資料：年級、科系、GPA、操行 (12/29 個資：身分別一律不讀，身分條件由學生自己勾選)"""
    rows = fetch_db_rows("""
        SELECT student_id, full_name, dept_id, admission_year, grade_level, gpa, conduct_score
        FROM students WHERE student_id = %s
    """, (student_id,))
    if rows:
        profile = dict(rows[0])
    else:
        student = next((s for s in DEMO_STUDENTS if s["student_id"] == student_id), None)
        if not student:
            return None
        profile = {k: student.get(k) for k in ("student_id", "full_name", "dept_id", "admission_year")}
        profile.update({k: v for k, v in DEMO_SCHOLARSHIP_PROFILES.get(student_id, {}).items() if k != "identity_type"})
    # 年級另外存放 (休學、延修會讓年級與入學年不一致)；沒填時才由入學學年度推算
    if profile.get("grade_level") is None and profile.get("admission_year"):
        profile["grade_level"] = current_academic_term(today)["academic_year"] - profile["admission_year"] + 1
    profile["gpa"] = _num(profile.get("gpa"))
    profile["conduct_score"] = _num(profile.get("conduct_score"))
    profile["term_stats"] = scholarship_term_stats(student_id, today)
    return profile

# 12/29 個資：低收入戶、中低收入戶、身心障礙、原住民、特殊境遇家庭等身分別 (students.identity_type、
# demo_identity_overrides) 平台一律不讀；身分條件由學生在每一項獎學金旁自己勾選 (scholarship_apply.self_ticked_ids)，
# 勾選只存在學生自己的資料裡，不寫回身分別欄位，老師、家長、通知信都不使用

REGULAR_TERM = re.compile(r"^\d+-[12]$")  # 學年-1 上學期、-2 下學期；-3 以後是暑修／重補修期間，不算「前一學期」


def _term_key(term):
    return tuple(int(x) for x in str(term).split("-"))


def previous_term(records, today=None):
    """獎學金條件的「前一學期」：目前學期之前、最近一個有成績的正規學期 (上／下學期)。
    12/27：原本取「最近一筆成績的學期」，會拿到暑修 (例：114-5 會計學 0 分) 或本學期，判斷錯誤"""
    current = _term_key(term_of((today or datetime.now().date()).isoformat()))
    terms = {r["semester"] for r in records if REGULAR_TERM.match(str(r["semester"])) and _term_key(r["semester"]) < current}
    return max(terms, key=_term_key) if terms else None


def _demerits_in(student_id, term):
    """前一學期記過以上處分 (小過、大過) 次數：操行獎懲 conduct_records ＋ 匯入的學生紀錄 student_records (獎懲)"""
    a = fetch_db_rows("SELECT type AS t, count FROM conduct_records WHERE student_id = %s AND semester = %s", (student_id, term))
    if a is None:
        import conduct as _conduct
        a = [{"t": r["type"], "count": r["count"]} for r in _conduct.DEMO_RECORDS if r["student_id"] == student_id and r["semester"] == term]
    b = fetch_db_rows("SELECT item AS t, count FROM student_records WHERE student_id = %s AND semester = %s AND kind = '獎懲'",
                      (student_id, term)) or []
    return sum(int(r.get("count") or 1) for r in list(a) + list(b) if r.get("t") in ("小過", "大過"))


def scholarship_term_stats(student_id, today=None):
    """獎學金比對用的前一學期數字：學業平均 (依學分加權)、修習學分、不及格科數、記過以上處分次數。
    沒有成績紀錄時 term 是 None (系統查不到，不當成符合也不當成不符合)"""
    records = load_student_credits(student_id)
    term = previous_term(records, today)
    if not term:
        return {"term": None, "avg": None, "credits": None, "fails": None, "demerits": None, "no_credit": 0,
                "year": None, "year_terms": [], "year_conduct": None, "year_conduct_source": "", "year_fails": None}
    credits = {c["course_id"]: c.get("credits") for c in load_course_map()}
    rows = [r for r in records if r["semester"] == term]
    scored = [(float(r["score"]), credits.get(r["course_id"])) for r in rows if r.get("score") is not None]
    weighted = [(score, float(c)) for score, c in scored if c]  # 0 學分 (例：CR101 操行) 不算進學業平均
    total = sum(c for _, c in weighted)
    avg = round(sum(score * c for score, c in weighted) / total, 1) if total else None
    return {"term": term, "avg": avg, "credits": _fmt(total) if total else 0,
            "fails": sum(1 for r in rows if not r["is_passed"]), "demerits": _demerits_in(student_id, term),
            "no_credit": sum(1 for _, c in scored if c is None),  # 課程地圖查不到學分的科目數 (不算進平均)
            **_year_stats(student_id, records, term)}


CONDUCT_COURSE = "CR101"  # 每學期的操行成績 (0 學分)


def _year_stats(student_id, records, term):
    """12/27 學業成績優良獎學金 (官網：學年度上、下學期操行平均 80 分以上、所修科目均及格)：
    學年 = 前一學期所屬的學年 (例：114-2 → 114 學年 = 114-1＋114-2)。操行優先用每學期的操行成績 (CR101)，
    沒有的話用學籍資料的操行成績 (students.conduct_score，沒有分學期，畫面會寫出來源)"""
    year = str(term).split("-")[0]
    terms = {f"{year}-1", f"{year}-2"}
    rows = [r for r in records if r["semester"] in terms]
    conduct = [float(r["score"]) for r in rows if r["course_id"] == CONDUCT_COURSE and r.get("score") is not None]
    source = "學期操行成績" if conduct else ""
    value = round(sum(conduct) / len(conduct), 1) if conduct else None
    if value is None:
        db = fetch_db_rows("SELECT conduct_score FROM students WHERE student_id = %s", (student_id,))
        raw = (db[0].get("conduct_score") if db else (DEMO_SCHOLARSHIP_PROFILES.get(student_id) or {}).get("conduct_score"))
        if raw is not None:
            value, source = round(float(raw), 1), "學籍資料"
    return {"year": year, "year_terms": sorted({r["semester"] for r in rows}), "year_conduct": value,
            "year_conduct_source": source,
            "year_fails": sum(1 for r in rows if r["course_id"] != CONDUCT_COURSE and not r["is_passed"])}


def latest_semester_fails(student_id):
    """回傳 (前一學期, 該學期不及格科目數)；沒有成績紀錄回傳 (None, 0)"""
    stats = scholarship_term_stats(student_id)
    return stats["term"], stats["fails"] or 0

def department_names():
    rows = fetch_db_rows("SELECT dept_id, dept_name FROM departments") or DEMO_DEPARTMENTS
    return {r["dept_id"]: r["dept_name"] for r in rows}

@app.route("/api/departments", methods=["GET"])
def list_departments_with_intro():
    """科系清單與簡介 (一般性介紹，非正式招生文宣)；不需要登入，給訪客/新生參考用"""
    rows = fetch_db_rows("SELECT dept_id, dept_name, college_name FROM departments ORDER BY college_name, dept_id")
    if rows is None:
        rows = DEMO_DEPARTMENTS
    data = [{**r, **DEPARTMENT_INTRO.get(r["dept_id"], {"intro": "", "highlights": [], "careers": []})} for r in rows]
    return jsonify({"status": "success", "data": data}), 200

# 訪客/新生常見問題 (FAQ)：一般性說明，金額/名額/時程等以官網正式公告與各承辦單位回覆為準
VISITOR_FAQ = [
    {"category": "入學方式", "q": "五專要怎麼考進來？有哪些入學管道？",
     "a": "主要管道有甄選入學、申請入學與獨招等，各管道名額與資格每年公告略有不同，請以官網「招生專區」當年度公告為準，或電洽招生組確認。"},
    {"category": "入學方式", "q": "可以轉系嗎？", "a": "在學期間若想轉系，需在學校公告的申請期間提出，並符合轉入科系的名額與資格條件，請洽教務處註冊組。"},
    {"category": "學費與獎助", "q": "學雜費大概多少？有沒有減免？",
     "a": "學雜費會因科系與學年度公告而不同，實際金額請以註冊繳費通知為準；符合條件可申請學雜費減免、清寒助學金或市府/勞動部等政府補助，入學後可在本系統「獎助學金」頁面看到比對結果。"},
    {"category": "學費與獎助", "q": "有哪些獎學金可以申請？",
     "a": "校內有學業優秀獎學金、清寒助學金、專業證照獎勵金、工讀助學金等；另外還有臺北市希望助學金、勞動部青年就業讚計畫等政府管道，登入學生帳號後系統會自動比對資格。"},
    {"category": "宿舍", "q": "一定要住宿舍嗎？宿舍怎麼申請？",
     "a": "宿舍非強制，有需要可線上申請，床位依通勤距離與身分排序分配；申請與進度查詢需用學生帳號登入「宿舍與總務申請」頁面。"},
    {"category": "宿舍", "q": "宿舍安全與門禁怎麼管理？",
     "a": "校內宿舍設有門禁時間與晚歸登記機制，生活輔導組會協助處理住宿相關生活問題，實際門禁時間與規定請洽宿舍服務台。"},
    {"category": "交通", "q": "學校怎麼去？附近有什麼大眾運輸？",
     "a": "可在本系統登入後查看「天氣與交通」頁面，會顯示學校地址與大眾運輸建議路線；也可以直接用 Google 地圖搜尋學校名稱規劃路線。"},
    {"category": "證照與學分", "q": "有證照可以抵免學分嗎？",
     "a": "目前已開放多益 (TOEIC) 550 分以上、全民英檢中高級複試通過者，可申請抵免基礎英文(一)(二) 共 4 學分，其他抵免規則請洽教務處註冊組或通識教育中心最新公告。"},
    {"category": "聯絡窗口", "q": "有問題要找誰？要怎麼聯絡學校？",
     "a": "可以直接打學校總機 (02)2632-1181，請總機轉接相關單位（招生組、教務處、學務處等），或是先用本系統的 AI 小幫手問問看，常見的校務問題多半能立即得到答案。"},
]

@app.route("/api/faq", methods=["GET"])
def list_visitor_faq():
    """訪客/新生常見問題，不需要登入"""
    return jsonify({"status": "success", "data": VISITOR_FAQ}), 200

def _fmt(value):
    return int(value) if float(value).is_integer() else value

# 【功能：獎助學金資格比對】每個條件 (年級、科系、身分、學業平均、修習學分、記過、操行、前學期不及格) 逐項比對；全過 = 確定符合，有查不到的 = 要確認，有沒過的 = 不符合
def evaluate_scholarship(sch, profile, fail_info, dept_names, today, redact_personal, self_ticked=False):
    """逐項比對條件；redact_personal=True (家長) 時個人條件不回傳具體數值。
    12/29 個資：身分條件 (低收入戶、身心障礙、原住民…) 與家庭經濟類自評項目，系統一律不讀資料庫，
    學生在這項獎學金旁自己勾選 (self_ticked=True，只有學生本人的比對才會傳) 才算符合；沒勾之前放進 self_checks，
    結果算「要確認」。沒有成績紀錄等系統查不到的條件也放 self_checks，送件時學生要勾選確認 (scholarship_apply 會檢查)"""
    checks = []
    self_checks = []
    ticked = bool(self_ticked) and not redact_personal
    tick_items = []  # 學生可以自己勾的身分／家庭經濟條件 (畫面上列在勾選框旁)

    def add(item, passed, reason, hard, personal, near=False):
        checks.append({
            "item": item,
            "passed": passed,
            "hard": hard,
            # 沒過但只差一點 (見 SCHOLARSHIP_NEAR_*)；全部沒過的條件都 near 才算「差一點就符合」
            "near": bool(near) and not passed,
            # 家長只看得到符合／不符合；個人條件的詳細原因 (含數值) 不回傳
            "reason": None if passed or (personal and redact_personal) else reason
        })

    grade = profile.get("grade_level")
    if sch.get("min_grade") or sch.get("max_grade"):
        lo, hi = sch.get("min_grade") or 1, sch.get("max_grade") or 5
        add("年級", grade is not None and lo <= grade <= hi, f"限 {lo}～{hi} 年級，你目前 {grade} 年級", True, False)
        checks[-1]["short"] = f"限 {lo}～{hi} 年級"

    allowed = _split_list(sch.get("departments"))
    if allowed:
        names = "、".join(dept_names.get(d, d) for d in allowed)
        add("科系", profile.get("dept_id") in allowed, f"限 {names} 學生申請", True, False)
        checks[-1]["short"] = f"限 {names}"

    identities = _split_list(sch.get("identity_required"))
    if identities:
        need = f"符合{'、'.join(identities)}身分才能申請"
        tick_items.append(f"符合{'、'.join(identities)}身分")
        if redact_personal:  # 身分條件只有學生本人看得到
            self_checks.append({"item": "身分別", "identity": True, "reason": f"{need}（身分別只有學生本人看得到）"})
        elif ticked:
            add("身分條件", True, None, True, True)
            checks[-1]["self"] = True
        else:
            self_checks.append({"item": "身分別", "identity": True, "short": need,
                                "reason": f"{need}：身分條件請自己勾選，正式資格由承辦單位審查"})

    stats = profile.get("term_stats") or {}
    term = stats.get("term")
    # 12/27：前一學期學業平均 (依學分加權)；家長看不到數字
    avg_ref = (f"你 {term} 學期平均 {_fmt(stats['avg'])} 分（依學分加權，僅供參考）"
               if stats.get("avg") is not None and not redact_personal else "")

    # 12/27：學校成績是百分制 → 比前一學期學業平均，不比 GPA (min_gpa 不再使用，db_migrations/0049)
    if sch.get("min_avg") is not None:
        need = _fmt(sch["min_avg"])
        if stats.get("avg") is None:  # 沒有成績紀錄 → 系統查不到，請學生自己勾選
            self_checks.append({"item": "學業平均", "reason": f"前一學期學業平均需 {need} 分以上：系統查不到成績紀錄，請自己勾選",
                                "short": f"學業平均需 {need} 分以上，系統查不到成績紀錄"})
        else:
            gap = round(sch["min_avg"] - stats["avg"], 1)
            add("學業平均", gap <= 0, f"前一學期學業平均需 {need} 分以上，你 {term} 學期 {_fmt(stats['avg'])} 分"
                + (f"，還差 {_fmt(gap)} 分" if gap > 0 else ""), False, True, near=gap <= SCHOLARSHIP_NEAR_AVG)
            checks[-1]["short"] = f"學業平均還差 {_fmt(gap)} 分" if gap > 0 else ""

    if sch.get("min_credits"):
        need = int(sch["min_credits"])
        if stats.get("term") is None or stats.get("credits") is None:
            self_checks.append({"item": "修習學分", "reason": f"前一學期修習 {need} 學分以上：系統查不到成績紀錄，請自己勾選",
                                "short": f"需修習 {need} 學分以上，系統查不到成績紀錄"})
        else:
            gap = need - int(stats["credits"] or 0)
            add("修習學分", gap <= 0, f"前一學期需修習 {need} 學分以上，你 {term} 學期修 {_fmt(stats['credits'])} 學分"
                + (f"，還差 {gap} 學分" if gap > 0 else ""), False, True, near=gap <= SCHOLARSHIP_NEAR_CREDITS)
            checks[-1]["short"] = f"修習學分還差 {gap} 學分" if gap > 0 else ""

    if sch.get("no_demerit_required"):
        if stats.get("term") is None or stats.get("demerits") is None:
            self_checks.append({"item": "記過處分", "reason": "前一學期未受記過以上處分：系統查不到紀錄，請自己勾選",
                                "short": "前一學期未受記過以上處分，系統查不到紀錄"})
        else:
            add("記過處分", stats["demerits"] == 0, f"需前一學期未受記過以上處分，你 {term} 學期有 {stats['demerits']} 次記過以上處分",
                False, True)
            checks[-1]["short"] = "前一學期有記過處分"

    # 12/27 學業成績優良獎學金 (官網原文)：學年上、下學期操行平均、所修科目全部及格
    if sch.get("min_year_conduct") is not None:
        need, value = _fmt(sch["min_year_conduct"]), stats.get("year_conduct")
        if value is None:
            self_checks.append({"item": "學年操行平均", "reason": f"學年上、下學期操行平均需 {need} 分以上：系統查不到操行成績，請自己勾選",
                                "short": f"學年操行平均需 {need} 分以上，系統查不到"})
        else:
            gap = round(sch["min_year_conduct"] - value, 1)
            mine = (f"你 {stats['year']} 學年平均 {_fmt(value)} 分" if stats.get("year_conduct_source") == "學期操行成績"
                    else f"你的操行成績 {_fmt(value)} 分（學籍資料，沒有分學期）")
            add("學年操行平均", gap <= 0, f"學年上、下學期操行平均需 {need} 分以上，{mine}" + (f"，還差 {_fmt(gap)} 分" if gap > 0 else ""),
                False, True, near=gap <= SCHOLARSHIP_NEAR_CONDUCT)
            checks[-1]["short"] = f"操行還差 {_fmt(gap)} 分" if gap > 0 else ""
    if sch.get("year_all_pass"):
        if not stats.get("year_terms"):
            self_checks.append({"item": "學年全部及格", "reason": "學年所修科目全部及格：系統查不到成績紀錄，請自己勾選",
                                "short": "學年所修科目全部及格，系統查不到成績紀錄"})
        else:
            n = stats.get("year_fails") or 0
            add("學年全部及格", n == 0, f"需 {stats['year']} 學年所修科目全部及格，你有 {n} 科不及格", False, True,
                near=n <= SCHOLARSHIP_NEAR_FAILS)
            checks[-1]["short"] = f"{n} 科不及格" if n else ""

    # 系統判斷不了、要看公告的條件 (學校沒寫分數、班上排名、條件依承辦單位公告) → 請學生自己確認；附參考數字
    if sch.get("academic_note"):
        note = sch["academic_note"]
        item, ref = "申請條件", ""
        if "操行" in note:  # 12/27 操行成績優良獎學金：各班操行成績前 3～5 名，排名系統算不出來
            item = "操行排名"
            if profile.get("conduct_score") is not None and not redact_personal:
                ref = f"你目前操行成績 {_fmt(profile['conduct_score'])} 分（僅供參考）"
        elif "學業" in note:
            item, ref = ("學業排名" if "排名" in note else "學業標準"), avg_ref.replace("你 ", "")
        self_checks.append({"item": item, "reason": f"{note}：系統判斷不了，請看公告後自己勾選",
                            "short": note, "url": sch.get("announcement_url") or "", **({"ref": ref} if ref else {})})

    # 系統沒有資料的條件 (家庭年所得等)：請學生自己勾選；屬隱私的比照身分別，家長看不到
    private_items = bool(sch.get("self_check_private"))
    for text in [x.strip() for x in str(sch.get("self_check_items") or "").split("｜") if x.strip()]:
        if private_items:  # 12/29：家庭經濟類 (年所得等) 跟身分條件一起由學生勾選
            tick_items.append(text)
            if ticked:
                add(text, True, None, False, True)
                checks[-1]["self"] = True
                continue
        self_checks.append({"item": text, "short": text, "private": private_items, "identity": private_items,
                            "reason": f"{text}（只有學生本人看得到）" if private_items and redact_personal
                            else f"{text}：家庭經濟條件請自己勾選，正式資格由承辦單位審查" if private_items
                            else f"{text}：系統沒有這項資料，請自己勾選"})

    if sch.get("min_conduct") is not None:
        conduct = profile.get("conduct_score")
        if conduct is None:
            self_checks.append({"item": "操行成績", "reason": f"操行成績需 {_fmt(sch['min_conduct'])} 分：系統查不到，請自己勾選"})
        else:
            gap = round(sch["min_conduct"] - conduct, 2)
            add("操行成績", gap <= 0, f"操行成績需 {_fmt(sch['min_conduct'])} 分，你目前 {_fmt(conduct)} 分"
                + (f"，還差 {_fmt(gap)} 分" if gap > 0 else ""), False, True, near=gap <= SCHOLARSHIP_NEAR_CONDUCT)
            checks[-1]["short"] = f"操行還差 {_fmt(gap)} 分" if gap > 0 else ""

    if sch.get("no_fail_required"):
        semester, fails = fail_info
        if semester is None:  # 沒有成績紀錄不等於沒有不及格
            self_checks.append({"item": "前學期無不及格", "reason": "前學期無不及格科目：系統查不到，請自己勾選",
                                "short": "前學期無不及格科目，系統查不到成績紀錄"})
        else:
            add("前學期無不及格", fails == 0, f"需前學期無不及格科目，你在 {semester} 學期有 {fails} 科不及格", False, True,
                near=fails <= SCHOLARSHIP_NEAR_FAILS)
            checks[-1]["short"] = f"{fails} 科不及格" if fails else ""

    # 條件寫「依排名核發」的：班排名系統算不出來，只寫學期平均，排名以學校公告為準
    notes = []
    if "排名" in str(sch.get("description") or ""):
        notes.append((f"{stats['term']} 學期平均 {_fmt(stats['avg'])} 分，" if avg_ref else "") + "排名請以學校公告為準")

    failed = [c for c in checks if not c["passed"]]
    status = "不符合" if failed else "要確認" if self_checks else "確定符合"
    # 差一點就符合：身分、年級、科系都對，沒過的成績條件每一項都只差一點；差距太大 (例如平均需 80 只有 60) 不算
    near_miss = bool(failed) and all(not c["hard"] and c["near"] for c in failed)

    # 12/24：deadline 是 None = 長期受理 (沒有截止日，不會過期)
    days_left = (datetime.strptime(sch["deadline"], "%Y-%m-%d").date() - today).days if sch.get("deadline") else None
    return {
        "id": sch["id"],
        "name": sch["name"],
        "provider": sch.get("provider"),
        "amount": sch.get("amount"),
        "deadline": sch.get("deadline"),
        "deadline_label": sch["deadline"] if sch.get("deadline") else "長期受理",
        "rolling": not sch.get("deadline"),
        "days_left": days_left,
        "is_urgent": days_left is not None and 0 <= days_left <= SCHOLARSHIP_URGENT_DAYS,
        "apply_url": sch.get("apply_url"),
        "announcement_url": sch.get("announcement_url"),
        "description": sch.get("description"),
        # 線上申請要上傳的文件 (scholarship_apply 套件依身分、成績條件產生)
        "required_docs": scholarship_apply.required_docs(sch),
        "apply": scholarship_apply_info(sch, scholarship_apply.required_docs(sch)),
        "status": status,
        "near": near_miss,
        "checks": [{**{k: c[k] for k in ("item", "passed", "reason")}, **({"self": True} if c.get("self") else {}),
                    **({"short": c["short"]} if c.get("short") and not c["passed"] and not redact_personal else {})} for c in checks],
        "self_checks": self_checks,
        # 12/29：學生自己勾的身分／家庭經濟條件 (家長看不到勾選框，也看不到有沒有勾)
        "tick_items": [] if redact_personal else tick_items,
        "self_ticked": ticked and bool(tick_items),
        "notes": notes,
        # 要看身分別的獎學金：智慧搜尋、通知中心不列出 (避免從名單看出身分別)
        "identity_based": bool(identities) or (private_items and bool(sch.get("self_check_items"))),
        "identity_need": f"符合{'、'.join(identities)}身分才能申請" if identities
        else f"需符合{'、'.join(c['item'] for c in self_checks if c.get('private'))}（只有學生本人看得到）"
        if private_items and sch.get("self_check_items") else "",
        # 不符合的條件；家長看不到個人條件的原因時以「XX：不符合」表示
        "missing": [c["reason"] or f"{c['item']}：不符合" for c in failed]
    }

# 12/17 老師意見：比對出來能申請的獎學金，點下去要連到學校申請處；紙本申請就列辦理程序
SCHOLARSHIP_SYSTEM_ONLINE = {"康寧關懷助學金（示範）"}  # 只在本系統線上送件的獎學金 (db_migrations/0034)
SCHOLARSHIP_ONLINE_SYSTEMS = {  # 學校線上申請系統網址 → 顯示名稱
    "ec2.ukn.edu.tw/WebRemit": "學雜費減免暨弱勢助學金申請系統",
}
from campus import scholarship_offices  # noqa: E402  每種獎學金的承辦單位 (試算表「獎助學金」分頁)


def scholarship_apply_info(sch, required_docs=()):
    """申請管道：有學校線上系統網址的 → 線上 (連到學校系統)；沒有的 → 紙本，列辦理程序 (哪裡拿表、準備什麼、送到哪、截止日)"""
    url = sch.get("apply_url") or ""
    office = scholarship_offices.office_of(sch.get("name"), _split_list(sch.get("departments")))
    if sch.get("name") in SCHOLARSHIP_SYSTEM_ONLINE:  # 12/24：在本系統線上送件 (上傳文件 → 審核 → 核定)
        when = "長期受理，隨時可以送件" if not sch.get("deadline") else f"{sch['deadline']} 前送件"
        return {"mode": "本系統", "url": "", "label": "本系統線上送件", **office,
                "steps": ["勾選確認條件、上傳證明文件 (下方「線上送件」)", f"送出後由{office['office']}審核，進度在「我的申請」看得到",
                          f"核定後收到電子章核定通知；{when}"]}
    deadline = sch.get("deadline") or ""
    when = f"{deadline} 前" if deadline else "長期受理，隨時可以"
    if url:
        label = next((v for k, v in SCHOLARSHIP_ONLINE_SYSTEMS.items() if k in url), "學校線上申請系統")
        return {"mode": "線上", "url": url, "label": label, **office,
                "steps": [f"按「到{label}」登入學校系統", "照系統畫面填寫資料、上傳證明文件",
                          f"{when}送出，結果由{office['office']}通知"]}
    docs = "、".join(required_docs) if required_docs else "申請表"
    return {"mode": "紙本", "url": sch.get("announcement_url") or "", "label": "學務處獎助學金公告", **office,
            "steps": ["下載申請表 (下方「下載申請表範本」，或學務處獎助學金公告)",
                      f"準備文件：{docs}",
                      f"{when}送到{office['office']}（{office['location']}，{office['hours']}）",
                      f"{office['office']}審核後公告結果，有問題可打 {office['phone']}"]}


# 【功能：獎助學金資格比對】讀取學生資料後，對每一項獎學金呼叫 evaluate_scholarship，依符合程度與截止日排序
@app.route("/api/scholarships/match", methods=["GET"])
def match_scholarships():
    """依登入學生 (家長為其子女) 的資料逐筆比對獎助學金資格；可用 ?date=YYYY-MM-DD 模擬日期"""
    if "username" not in session:
        return jsonify({"status": "error", "message": "請先登入"}), 401
    student_id = current_student_id()
    if not student_id:
        return jsonify({"status": "error", "message": "獎助學金資格比對僅限學生本人與家長使用"}), 403
    try:
        today = datetime.strptime(request.args["date"], "%Y-%m-%d").date() if request.args.get("date") else datetime.now().date()
    except ValueError:
        return jsonify({"status": "error", "message": "date 格式須為 YYYY-MM-DD"}), 400

    profile = load_scholarship_profile(student_id, today)
    if not profile:
        return jsonify({"status": "error", "message": "查無學生資料"}), 404

    is_parent = session.get("role") == "家長"
    fail_info = latest_semester_fails(student_id)
    dept_names = department_names()
    scholarships = preferences.scope_filter(load_scholarships(), lambda s: _split_list(s.get("departments")))
    ticks = scholarship_apply.self_ticked_ids(student_id) if session.get("role") == "學生" else set()  # 只有學生本人的勾選
    results = [evaluate_scholarship(s, profile, fail_info, dept_names, today, is_parent, s["id"] in ticks) for s in scholarships]
    results.sort(key=lambda r: r["deadline"] or "9999-12-31")  # 長期受理排最後

    open_items = [r for r in results if r["days_left"] is None or r["days_left"] >= 0]
    # 12/24：家長看不到身分別，要看身分別的獎學金另外列，不放進「可以申請」
    identity_hidden = [r for r in open_items if is_parent and r["identity_based"]]
    open_items = [r for r in open_items if r not in identity_hidden]
    eligible = [r for r in open_items if r["status"] == "確定符合"]
    confirm = [r for r in open_items if r["status"] == "要確認"]
    partial = [r for r in open_items if r["near"]]
    return jsonify({
        "status": "success",
        "today": today.isoformat(),
        "viewer_role": session.get("role"),
        "can_apply": not is_parent,   # 家長只能查看，不能操作申請
        "student": {"student_id": student_id, "full_name": profile.get("full_name")},
        "summary": {
            "eligible_count": len(eligible),
            "confirm_count": len(confirm),
            "partial_count": len(partial),
            "nearest_deadline_days": next((r["days_left"] for r in eligible if not r["rolling"]), None),
            "nearest_deadline_name": next((r["name"] for r in eligible if not r["rolling"]), None)
        },
        "eligible": eligible,     # 確定符合
        "confirm": confirm,       # 要確認 (身分別沒登記、沒有成績紀錄)
        "partial": partial,       # 不符合，但只差一點
        "ineligible": [r for r in open_items if r["status"] == "不符合" and not r["near"]],
        "identity_hidden": [{"id": r["id"], "name": r["name"]} for r in identity_hidden],
        # 已截止的不列入符合清單，另外放在已截止區
        "expired": [r for r in results if r["days_left"] is not None and r["days_left"] < 0]
    }), 200

# ==========================================
# 11i. 獎學金符合資格 / 學業預警 Email 推播 (功能 6 延伸)
#      後台按鈕手動觸發 (比照缺曠通知)，寄給學生本人；家長需本人開啟「家長預警授權」才會一併收到。
#      同一件事 (同一筆獎學金 / 同一次預警等級) 只會通知一次，直到比對結果改變才會再寄一次。
# ==========================================

NOTIFY_SCHOLARSHIP_SUBJECT = "【康寧大學】您有符合資格的獎助學金"
NOTIFY_WARNING_SUBJECT = "【康寧大學】學業預警通知"

def find_parent_accounts(student_id):
    """該學生綁定的所有家長帳號 (username/full_name)；一個學生可能有爸爸、媽媽兩個帳號，查無回傳空清單"""
    rows = fetch_db_rows("SELECT username, full_name FROM users WHERE role = '家長' AND student_id = %s", (student_id,))
    if rows is not None:
        return rows
    return [{"username": u["username"], "full_name": u["full_name"]} for u in DEMO_USERS
            if u["role"] == "家長" and u.get("student_id") == student_id]

def already_notified(student_id, notify_type, ref_key, recipient_role):
    rows = fetch_db_rows(
        "SELECT 1 FROM notification_log WHERE student_id=%s AND notify_type=%s AND ref_key=%s AND recipient_role=%s",
        (student_id, notify_type, ref_key, recipient_role))
    if rows is not None:
        return bool(rows)
    return any(n["student_id"] == student_id and n["notify_type"] == notify_type
               and n["ref_key"] == ref_key and n["recipient_role"] == recipient_role for n in DEMO_NOTIFICATION_LOG)

def mark_notified(student_id, notify_type, ref_key, recipient_role):
    saved = db_execute(
        "INSERT IGNORE INTO notification_log (student_id, notify_type, ref_key, recipient_role) VALUES (%s, %s, %s, %s)",
        (student_id, notify_type, ref_key, recipient_role))
    if saved is None:
        DEMO_NOTIFICATION_LOG.append({"student_id": student_id, "notify_type": notify_type, "ref_key": ref_key,
                                       "recipient_role": recipient_role, "sent_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")})

def _send_once(mailer, to_addr, subject, body, student_id, kind, failed):
    """寄送失敗不中斷整批流程，記下來讓後台顯示哪幾位失敗"""
    try:
        mailer.send(to_addr, subject, body)
        return True
    except Exception as e:
        app.logger.error("寄信失敗", exc_info=e)
        failed.append({"student_id": student_id, "type": kind, "error": f"寄送失敗 ({type(e).__name__})"})
        return False

def _notify_once(mailer, sid, addr, all_ref_keys, notify_type, recipient_role, subject, body_template, failed):
    """只對『這個人還沒被通知過』的 ref_key 寄一封信 (多筆合併成一封)；全部成功才記錄已通知。
    回傳 1 (有寄出) 或 0 (沒有新項目可通知)，方便外層直接加總計數。"""
    new_keys = [k for k in all_ref_keys if not already_notified(sid, notify_type, k, recipient_role)]
    if not new_keys:
        return 0
    body = body_template.format(n=len(new_keys))
    if not _send_once(mailer, addr, subject, body, sid, notify_type, failed):
        return 0
    for k in new_keys:
        mark_notified(sid, notify_type, k, recipient_role)
    return 1

def _require_office_staff_only():
    if "username" not in session:
        return jsonify({"status": "error", "message": "請先登入系統"}), 401
    if session.get("role") not in OFFICE_STAFF_ROLES:
        return jsonify({"status": "error", "message": "此功能僅限行政人員維護（系統管理員不涉入日常處室項目編修）"}), 403
    return None


def _clean_scholarship_payload(data):
    if not isinstance(data, dict):
        return None, "請提供有效的獎助學金資料"
    name = str(data.get("name") or "").strip()[:100]
    provider = str(data.get("provider") or "校內").strip()
    deadline = str(data.get("deadline") or "").strip()[:10] or None  # 空白 = 長期受理
    if not name:
        return None, "請填寫獎助學金名稱"
    if provider not in ("校內", "校外"):
        return None, "來源須為「校內」或「校外」"
    if deadline:
        try:
            datetime.strptime(deadline, "%Y-%m-%d")
        except ValueError:
            return None, "截止日期格式須為 YYYY-MM-DD (長期受理請留空白)"

    def _opt_int(key, lo, hi, label):
        raw = data.get(key)
        if raw in (None, ""):
            return None, None
        try:
            v = int(raw)
        except (TypeError, ValueError):
            return None, f"{label}須為整數"
        if not lo <= v <= hi:
            return None, f"{label}須介於 {lo}～{hi}"
        return v, None

    def _opt_float(key, lo, hi, label):
        raw = data.get(key)
        if raw in (None, ""):
            return None, None
        try:
            v = round(float(raw), 2)
        except (TypeError, ValueError):
            return None, f"{label}須為數字"
        if not lo <= v <= hi:
            return None, f"{label}須介於 {lo}～{hi}"
        return v, None

    amount, err = _opt_int("amount", 0, 1000000, "補助金額")
    if err:
        return None, err
    min_grade, err = _opt_int("min_grade", 1, 5, "最低年級")
    if err:
        return None, err
    max_grade, err = _opt_int("max_grade", 1, 5, "最高年級")
    if err:
        return None, err
    if min_grade is not None and max_grade is not None and min_grade > max_grade:
        return None, "最低年級不可大於最高年級"
    # 12/27：學校成績是百分制，不再設 GPA 門檻 (db_migrations/0049)；改用前一學期學業平均、修習學分、記過處分
    min_avg, err = _opt_float("min_avg", 0, 100, "前一學期學業平均")
    if err:
        return None, err
    min_credits, err = _opt_int("min_credits", 1, 40, "前一學期修習學分")
    if err:
        return None, err
    self_items = [x.strip() for x in re.split(r"[｜|\n]", str(data.get("self_check_items") or "")) if x.strip()]
    if any(len(x) > 60 for x in self_items) or len(self_items) > 5:
        return None, "自己勾選的條件最多 5 項、每項 60 字以內"
    min_year_conduct, err = _opt_float("min_year_conduct", 0, 100, "學年操行平均")
    if err:
        return None, err
    min_conduct, err = _opt_float("min_conduct", 0.0, 100.0, "最低操行分數")
    if err:
        return None, err

    apply_url = str(data.get("apply_url") or "").strip()[:300] or None
    announcement_url = str(data.get("announcement_url") or "").strip()[:300] or None
    for u, label in ((apply_url, "線上申請連結"), (announcement_url, "公告連結")):
        if u and not (u.startswith("http://") or u.startswith("https://") or u.startswith("/")):
            return None, f"{label}須為 http(s):// 或站內路徑 /"

    return {
        "name": name,
        "provider": provider,
        "amount": amount,
        "deadline": deadline,
        "apply_url": apply_url,
        "announcement_url": announcement_url,
        "description": str(data.get("description") or "").strip()[:2000] or None,
        "min_grade": min_grade,
        "max_grade": max_grade,
        "departments": str(data.get("departments") or "").strip()[:200] or None,
        "min_conduct": min_conduct,
        "identity_required": str(data.get("identity_required") or "").strip()[:100] or None,
        "no_fail_required": _flag(data.get("no_fail_required")),
        "min_avg": min_avg,
        "min_credits": min_credits,
        "no_demerit_required": _flag(data.get("no_demerit_required")),
        "self_check_items": "｜".join(self_items)[:300] or None,
        "self_check_private": _flag(data.get("self_check_private")) if self_items else 0,
        "academic_note": str(data.get("academic_note") or "").strip()[:200] or None,
        "min_year_conduct": min_year_conduct,
        "year_all_pass": _flag(data.get("year_all_pass")),
    }, None


def _flag(value):
    return 1 if value in (1, True, "1", "true", "on") else 0


# 後台新增／修改獎助學金寫進資料庫的欄位 (min_gpa 欄位保留但不再使用)
SCHOLARSHIP_FIELDS = ("name", "provider", "amount", "deadline", "apply_url", "announcement_url", "description",
                      "min_grade", "max_grade", "departments", "min_conduct", "identity_required", "no_fail_required",
                      "min_avg", "min_credits", "no_demerit_required", "self_check_items", "self_check_private", "academic_note",
                      "min_year_conduct", "year_all_pass")


def _scholarships_use_db():
    return fetch_db_rows("SELECT COUNT(*) AS n FROM scholarships") is not None


@app.route("/api/admin/scholarships", methods=["GET", "POST"])
def admin_scholarships():
    denied = _require_office_staff_only()
    if denied:
        return denied
    if request.method == "GET":
        return jsonify({"status": "success", "data": load_scholarships()}), 200
    fields, err = _clean_scholarship_payload(request.get_json(silent=True) or {})
    if err:
        return jsonify({"status": "error", "message": err}), 400
    if _scholarships_use_db():
        res = db_execute(
            f"INSERT INTO scholarships ({', '.join(SCHOLARSHIP_FIELDS)}) VALUES ({', '.join(['%s'] * len(SCHOLARSHIP_FIELDS))})",
            tuple(fields[k] for k in SCHOLARSHIP_FIELDS),
        )
        if res is None:
            return jsonify({"status": "error", "message": "獎助學金寫入資料庫失敗"}), 500
        saved = {"id": int(res["lastrowid"]), **fields}
    else:
        new_id = max((int(s.get("id") or 0) for s in DEMO_SCHOLARSHIPS), default=0) + 1
        saved = {"id": new_id, **fields}
        DEMO_SCHOLARSHIPS.append(saved)
    write_audit_log("scholarships", saved["id"], "新增", after={"name": fields["name"], "deadline": fields["deadline"]})
    return jsonify({"status": "success", "message": f"已新增獎助學金：{fields['name']}", "data": saved}), 201


@app.route("/api/admin/scholarships/<int:sch_id>", methods=["PUT", "DELETE"])
def admin_scholarship_item(sch_id):
    denied = _require_office_staff_only()
    if denied:
        return denied
    use_db = _scholarships_use_db()
    if use_db:
        rows = fetch_db_rows("SELECT * FROM scholarships WHERE id = %s", (sch_id,)) or []
        before = dict(rows[0]) if rows else None
    else:
        before = next((dict(s) for s in DEMO_SCHOLARSHIPS if int(s.get("id") or 0) == sch_id), None)
    if not before:
        return jsonify({"status": "error", "message": "找不到該筆獎助學金"}), 404
    if request.method == "DELETE":
        if use_db:
            db_execute("DELETE FROM scholarships WHERE id = %s", (sch_id,))
        else:
            DEMO_SCHOLARSHIPS[:] = [s for s in DEMO_SCHOLARSHIPS if int(s.get("id") or 0) != sch_id]
        write_audit_log("scholarships", sch_id, "刪除", before={"name": before.get("name")})
        return jsonify({"status": "success", "message": "已刪除獎助學金項目"}), 200

    merged = {**before, **(request.get_json(silent=True) or {})}
    if merged.get("deadline") is not None:
        merged["deadline"] = _date_str(merged["deadline"])
    fields, err = _clean_scholarship_payload(merged)
    if err:
        return jsonify({"status": "error", "message": err}), 400
    if use_db:
        db_execute(
            f"UPDATE scholarships SET {', '.join(f'{k}=%s' for k in SCHOLARSHIP_FIELDS)} WHERE id=%s",
            tuple(fields[k] for k in SCHOLARSHIP_FIELDS) + (sch_id,),
        )
    else:
        for s in DEMO_SCHOLARSHIPS:
            if int(s.get("id") or 0) == sch_id:
                s.update(fields)
                break
    write_audit_log("scholarships", sch_id, "修改", before={"name": before.get("name")}, after={"name": fields["name"], "deadline": fields["deadline"]})
    return jsonify({"status": "success", "message": "已更新獎助學金項目", "data": {"id": sch_id, **fields}}), 200


@app.route("/api/admin/notify/scholarship-warning", methods=["POST"])
@role_required("管理員", "行政人員")
def notify_scholarship_and_warning():
    """一鍵比對全校學生目前『符合資格的獎助學金』與『學業預警』，寄信給學生本人；
    家長只有在該學生開啟「家長預警授權」時才會一併收到，且信件內容不含成績等個資，只請登入查看。"""
    today = datetime.now().date()
    dept_names = department_names()
    scholarships = load_scholarships()
    mailer = get_mailer()
    sent = {"scholarship": {"student": 0, "parent": 0}, "early_warning": {"student": 0, "parent": 0}}
    skipped_no_consent = 0
    failed = []

    for s in list_students():
        sid = s["student_id"]
        privacy = load_privacy_settings(sid)
        parents = find_parent_accounts(sid)
        consent_parent = bool(parents) and bool(privacy["parent_alert_consent"])

        # ---- 獎學金符合資格比對 ----
        profile = load_scholarship_profile(sid, today)
        if profile:
            fail_info = latest_semester_fails(sid)
            eligible_ids = [sch["id"] for sch in scholarships
                             if evaluate_scholarship(sch, profile, fail_info, dept_names, today, False)["status"] == "確定符合"  # 「要確認」的不寄「符合資格」信
                             and (not sch.get("deadline") or (datetime.strptime(sch["deadline"], "%Y-%m-%d").date() - today).days >= 0)]
            if eligible_ids:
                sent["scholarship"]["student"] += _notify_once(
                    mailer, sid, campus_email(sid), eligible_ids, "scholarship", "student", NOTIFY_SCHOLARSHIP_SUBJECT,
                    "系統比對到您有 {n} 項新符合資格的獎助學金，請登入系統查看詳情並把握申請期限。", failed)
                if consent_parent:
                    for parent in parents:
                        sent["scholarship"]["parent"] += _notify_once(
                            mailer, sid, campus_email(parent["username"]), eligible_ids, "scholarship", f"parent:{parent['username']}", NOTIFY_SCHOLARSHIP_SUBJECT,
                            "系統比對到您子女有 {n} 項新符合資格的獎助學金，建議提醒子女登入系統查看並把握申請期限。", failed)
                elif parents and not privacy["parent_alert_consent"]:
                    skipped_no_consent += 1

        # ---- 學業預警 ----
        warning = compute_early_warning(sid)
        if warning["warning_level"] in ("warning", "critical"):
            ref_keys = [f"{warning['warning_level']}:{warning['semester']}"]
            sent["early_warning"]["student"] += _notify_once(
                mailer, sid, campus_email(sid), ref_keys, "early_warning", "student", NOTIFY_WARNING_SUBJECT,
                "系統偵測到您本學期學業狀況出現警示，請登入系統查看詳情，並儘速與導師預約晤談。", failed)
            if consent_parent:
                for parent in parents:
                    sent["early_warning"]["parent"] += _notify_once(
                        mailer, sid, campus_email(parent["username"]), ref_keys, "early_warning", f"parent:{parent['username']}", NOTIFY_WARNING_SUBJECT,
                        "系統偵測到您子女本學期學業狀況出現警示，請登入系統查看詳情，或與導師聯繫了解狀況。", failed)
            elif parents and not privacy["parent_alert_consent"]:
                skipped_no_consent += 1

    total = sum(v for d in sent.values() for v in d.values())
    if total == 0 and not failed:
        message = "目前沒有需要通知的新項目"
    else:
        where = "已寄出" if mailer.mode == "smtp" else "demo 模式：已印在伺服器終端機"
        message = (f"{where}，獎學金通知 學生 {sent['scholarship']['student']} / 家長 {sent['scholarship']['parent']} 封；"
                   f"預警通知 學生 {sent['early_warning']['student']} / 家長 {sent['early_warning']['parent']} 封")
        if skipped_no_consent:
            message += f"；{skipped_no_consent} 位家長因尚未開啟授權而跳過"
        if failed:
            message += f"；{len(failed)} 封寄送失敗"
    return jsonify({"status": "success", "message": message, "sent": sent,
                     "skipped_no_consent": skipped_no_consent, "failed": failed, "notify_mode": mailer.mode}), 200
# 8c. 學生證照與檢定成績管理 API (/api/certificates)
#     學生自行維護個人證照紀錄 (如勞動部技術士技能檢定成績單)；
#     支援上傳 PDF 檔、證照照片；支援勞動部成績單與官方查驗網站連結。
# ==========================================

def teacher_can_view_student(student_id):
    """老師只能查看自己擔任導師班級的學生"""
    advised = session.get("advised_class")
    student = _load_student_info(student_id)
    return bool(advised and student and student.get("class_name") == advised)

def portfolio_row_dates(row):
    """證照／競賽資料列：日期欄位轉成 YYYY-MM-DD 字串"""
    return {k: (v.strftime("%Y-%m-%d %H:%M:%S") if k == "created_at" and hasattr(v, "strftime")
                else _date_str(v)) for k, v in row.items()}

@app.route("/api/certificates", methods=["GET", "POST"])
@login_required
def manage_certificates():
    role = session.get("role")
    session_student_id = session.get("student_id")

    if request.method == "GET":
        requested_id = request.args.get("student_id")
        if role == "學生":
            target_student_id = session_student_id
        elif role == "家長":
            if requested_id and requested_id != session_student_id:
                return jsonify({"status": "error", "message": "無權查詢非本人子女之證照資料"}), 403
            target_student_id = session_student_id
        elif role in TEACHER_AND_STAFF_ROLES:
            target_student_id = requested_id
            if not target_student_id:
                return jsonify({"status": "error", "message": "請提供欲查詢之學號 (student_id)"}), 400
            if role == "老師" and not teacher_can_view_student(target_student_id):
                return jsonify({"status": "error", "message": "老師僅能查詢自己班級學生的資料"}), 403
        else:
            return jsonify({"status": "error", "message": "此身分無權查詢證照資料"}), 403

        if not target_student_id:
            return jsonify({"status": "error", "message": "查無綁定學號，請確認登入身分"}), 400

        conn = get_db_connection()
        if conn:
            try:
                cursor = conn.cursor(dictionary=True)
                cursor.execute("SELECT * FROM certificates WHERE student_id = %s ORDER BY issue_date DESC", (target_student_id,))
                rows = [portfolio_row_dates(r) for r in cursor.fetchall()]
                cursor.close()
                conn.close()
                return jsonify({"status": "success", "data": rows}), 200
            except Exception:
                if conn: conn.close()

        rows = [c for c in DEMO_CERTIFICATES if c["student_id"] == target_student_id]
        return jsonify({"status": "success", "data": rows}), 200

    # POST：只有學生本人能新增自己的證照紀錄，不可代填其他學號
    if role != "學生":
        return jsonify({"status": "error", "message": "僅學生本人可新增證照紀錄"}), 403
    if not session_student_id:
        return jsonify({"status": "error", "message": "查無綁定學號，請確認登入身分"}), 400

    # 同時相容 FormData (檔案上傳) 與純 JSON 請求
    if request.content_type and "multipart/form-data" in request.content_type:
        data = request.form
    else:
        data = request.get_json(silent=True) or {}

    # 長度上限對齊資料庫欄位 (varchar(100)/varchar(50)/varchar(255))，避免貼上過長文字時
    # DB 寫入失敗卻被 except 吃掉、誤回「新增成功」但資料其實沒存進去
    cert_name = str(data.get("cert_name", "")).strip()[:100]
    issuing_org = (str(data.get("issuing_org", "")).strip() or "勞動部勞動力發展署技能檢定中心")[:100]
    cert_number = str(data.get("cert_number", "")).strip()[:50]
    issue_date = str(data.get("issue_date", "")).strip()
    cert_status = (str(data.get("cert_status", "")).strip() or "及格發證")[:50]
    verify_url = str(data.get("verify_url", "")).strip()[:255]
    raw_theory = data.get("theory_score")
    raw_practical = data.get("practical_score")

    # 針對勞動部相關證照與成績單，若未指定網址則自動帶入官方即時線上查詢通道
    if not verify_url and ("勞動部" in issuing_org or "技能檢定" in cert_name or "技術士" in cert_name):
        verify_url = "https://eservice.wdasec.gov.tw/WWW/C101Q"

    if not cert_name or not issue_date:
        return jsonify({"status": "error", "message": "證照名稱與取得日期為必填"}), 400

    date_err = past_date_error(issue_date, "取得日期")
    if date_err:
        return jsonify({"status": "error", "message": date_err}), 400
    try:
        theory_score = float(raw_theory) if raw_theory not in (None, "") else None
        practical_score = float(raw_practical) if raw_practical not in (None, "") else None
    except (TypeError, ValueError):
        return jsonify({"status": "error", "message": "成績須為數字"}), 400
    if any(v is not None and not (0 <= v <= 100) for v in (theory_score, practical_score)):
        return jsonify({"status": "error", "message": "學科／術科成績須在 0～100 分之間"}), 400

    # 處理上傳檔案 (PDF 檔或照片圖檔)
    file_obj = request.files.get("file") or request.files.get("cert_file")
    file_path, file_name, file_type = save_uploaded_file(file_obj, prefix="cert") if file_obj else (None, None, None)
    if file_obj and file_obj.filename and not file_path:
        return jsonify({"status": "error", "message": "附件只收真的 PDF、JPG、PNG、WEBP 檔"}), 400

    conn = get_db_connection()
    new_id = None
    if conn:
        try:
            cursor = conn.cursor()
            # 優先嘗試寫入包含擴充欄位之資料表
            try:
                sql = """
                    INSERT INTO certificates 
                    (student_id, cert_name, issuing_org, cert_number, theory_score, practical_score, issue_date, cert_status, verify_url, file_path, file_name, file_type) 
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                """
                cursor.execute(sql, (session_student_id, cert_name, issuing_org, cert_number, theory_score, practical_score, issue_date, cert_status, verify_url, file_path, file_name, file_type))
                conn.commit()
                new_id = cursor.lastrowid
            except Exception:
                # 若尚未擴充欄位則平穩退回基礎欄位
                sql = "INSERT INTO certificates (student_id, cert_name, issuing_org, cert_number, theory_score, practical_score, issue_date) VALUES (%s, %s, %s, %s, %s, %s, %s)"
                cursor.execute(sql, (session_student_id, cert_name, issuing_org, cert_number, theory_score, practical_score, issue_date))
                conn.commit()
                new_id = cursor.lastrowid
            cursor.close()
            conn.close()
        except Exception:
            if conn: conn.close()

    if not new_id:
        new_id = max([c["cert_id"] for c in DEMO_CERTIFICATES], default=0) + 1

    DEMO_CERTIFICATES.append({
        "cert_id": new_id,
        "student_id": session_student_id,
        "cert_name": cert_name,
        "issuing_org": issuing_org,
        "cert_number": cert_number,
        "theory_score": theory_score,
        "practical_score": practical_score,
        "cert_status": cert_status,
        "verify_url": verify_url,
        "file_path": file_path,
        "file_name": file_name,
        "file_type": file_type,
        "issue_date": issue_date,
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    })

    return jsonify({"status": "success", "message": "證照紀錄新增成功！", "id": new_id}), 201

@app.route("/api/certificates/<int:cert_id>", methods=["DELETE"])
@login_required
def delete_certificate(cert_id):
    global DEMO_CERTIFICATES
    role = session.get("role")
    session_student_id = session.get("student_id")

    if role != "學生":
        return jsonify({"status": "error", "message": "僅學生本人可刪除證照紀錄"}), 403

    conn = get_db_connection()
    if conn:
        try:
            cursor = conn.cursor(dictionary=True)
            cursor.execute("SELECT student_id, file_path FROM certificates WHERE cert_id = %s", (cert_id,))
            row = cursor.fetchone()
            if not row:
                cursor.close(); conn.close()
                return jsonify({"status": "error", "message": "找不到該筆證照紀錄"}), 404
            if row["student_id"] != session_student_id:
                cursor.close(); conn.close()
                return jsonify({"status": "error", "message": "無權刪除非本人之證照紀錄"}), 403
            cursor.execute("DELETE FROM certificates WHERE cert_id = %s", (cert_id,))
            conn.commit()
            cursor.close()
            conn.close()
            return jsonify({"status": "success", "message": "證照紀錄已刪除！"}), 200
        except Exception:
            if conn: conn.close()

    target = next((c for c in DEMO_CERTIFICATES if c["cert_id"] == cert_id), None)
    if not target:
        return jsonify({"status": "error", "message": "找不到該筆證照紀錄"}), 404
    if target["student_id"] != session_student_id:
        return jsonify({"status": "error", "message": "無權刪除非本人之證照紀錄"}), 403
    DEMO_CERTIFICATES = [c for c in DEMO_CERTIFICATES if c["cert_id"] != cert_id]
    return jsonify({"status": "success", "message": "證照紀錄已刪除！"}), 200

# ==========================================
# 8d. 學生比賽獲獎與榮譽獎狀管理 API (/api/competitions)
#     學生自行維護個人比賽獎狀與現場照片；
#     支援上傳 PDF 檔與比賽照片；與證照功能並存同一個畫面。
# ==========================================

@app.route("/api/competitions", methods=["GET", "POST"])
@login_required
def manage_competitions():
    role = session.get("role")
    session_student_id = session.get("student_id")

    if request.method == "GET":
        requested_id = request.args.get("student_id")
        if role == "學生":
            target_student_id = session_student_id
        elif role == "家長":
            if requested_id and requested_id != session_student_id:
                return jsonify({"status": "error", "message": "無權查詢非本人子女之比賽獲獎資料"}), 403
            target_student_id = session_student_id
        elif role in TEACHER_AND_STAFF_ROLES:
            target_student_id = requested_id
            if not target_student_id:
                return jsonify({"status": "error", "message": "請提供欲查詢之學號 (student_id)"}), 400
            if role == "老師" and not teacher_can_view_student(target_student_id):
                return jsonify({"status": "error", "message": "老師僅能查詢自己班級學生的資料"}), 403
        else:
            return jsonify({"status": "error", "message": "此身分無權查詢比賽獲獎資料"}), 403

        if not target_student_id:
            return jsonify({"status": "error", "message": "查無綁定學號，請確認登入身分"}), 400

        conn = get_db_connection()
        if conn:
            try:
                cursor = conn.cursor(dictionary=True)
                cursor.execute("SELECT * FROM competitions WHERE student_id = %s ORDER BY award_date DESC", (target_student_id,))
                rows = [portfolio_row_dates(r) for r in cursor.fetchall()]
                cursor.close()
                conn.close()
                return jsonify({"status": "success", "data": rows}), 200
            except Exception:
                if conn: conn.close()

        rows = [c for c in DEMO_COMPETITIONS if c["student_id"] == target_student_id]
        return jsonify({"status": "success", "data": rows}), 200

    # POST：只有學生本人能新增自己的比賽紀錄
    if role != "學生":
        return jsonify({"status": "error", "message": "僅學生本人可新增比賽獲獎紀錄"}), 403
    if not session_student_id:
        return jsonify({"status": "error", "message": "查無綁定學號，請確認登入身分"}), 400

    if request.content_type and "multipart/form-data" in request.content_type:
        data = request.form
    else:
        data = request.get_json(silent=True) or {}

    # 長度上限對齊資料庫欄位 (varchar(150)/varchar(100))，理由同證照新增那段
    competition_name = str(data.get("competition_name", "")).strip()[:150]
    award_title = str(data.get("award_title", "")).strip()[:100]
    organizer = (str(data.get("organizer", "")).strip() or "主辦單位")[:100]
    project_name = str(data.get("project_name", "")).strip()[:150]
    award_date = str(data.get("award_date", "")).strip()

    if not competition_name or not award_title or not award_date:
        return jsonify({"status": "error", "message": "比賽名稱、獲獎獎項與得獎日期為必填"}), 400

    date_err = past_date_error(award_date, "得獎日期")
    if date_err:
        return jsonify({"status": "error", "message": date_err}), 400

    # 處理上傳檔案 (PDF 獎狀或照片圖檔)
    file_obj = request.files.get("file") or request.files.get("award_file")
    file_path, file_name, file_type = save_uploaded_file(file_obj, prefix="award") if file_obj else (None, None, None)
    if file_obj and file_obj.filename and not file_path:
        return jsonify({"status": "error", "message": "附件只收真的 PDF、JPG、PNG、WEBP 檔"}), 400

    conn = get_db_connection()
    new_id = None
    if conn:
        try:
            cursor = conn.cursor()
            sql = """
                INSERT INTO competitions 
                (student_id, competition_name, award_title, organizer, project_name, award_date, file_path, file_name, file_type) 
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
            """
            cursor.execute(sql, (session_student_id, competition_name, award_title, organizer, project_name, award_date, file_path, file_name, file_type))
            conn.commit()
            new_id = cursor.lastrowid
            cursor.close()
            conn.close()
        except Exception:
            if conn: conn.close()

    if not new_id:
        new_id = max([c["comp_id"] for c in DEMO_COMPETITIONS], default=0) + 1

    DEMO_COMPETITIONS.append({
        "comp_id": new_id,
        "student_id": session_student_id,
        "competition_name": competition_name,
        "award_title": award_title,
        "organizer": organizer,
        "project_name": project_name,
        "award_date": award_date,
        "file_path": file_path,
        "file_name": file_name,
        "file_type": file_type,
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    })

    return jsonify({"status": "success", "message": "比賽獲獎紀錄新增成功！", "id": new_id}), 201

@app.route("/api/competitions/<int:comp_id>", methods=["DELETE"])
@login_required
def delete_competition(comp_id):
    global DEMO_COMPETITIONS
    role = session.get("role")
    session_student_id = session.get("student_id")

    if role != "學生":
        return jsonify({"status": "error", "message": "僅學生本人可刪除比賽獲獎紀錄"}), 403

    conn = get_db_connection()
    if conn:
        try:
            cursor = conn.cursor(dictionary=True)
            cursor.execute("SELECT student_id FROM competitions WHERE comp_id = %s", (comp_id,))
            row = cursor.fetchone()
            if not row:
                cursor.close(); conn.close()
                return jsonify({"status": "error", "message": "找不到該筆比賽紀錄"}), 404
            if row["student_id"] != session_student_id:
                cursor.close(); conn.close()
                return jsonify({"status": "error", "message": "無權刪除非本人之比賽紀錄"}), 403
            cursor.execute("DELETE FROM competitions WHERE comp_id = %s", (comp_id,))
            conn.commit()
            cursor.close()
            conn.close()
            return jsonify({"status": "success", "message": "比賽獲獎紀錄已刪除！"}), 200
        except Exception:
            if conn: conn.close()

    target = next((c for c in DEMO_COMPETITIONS if c["comp_id"] == comp_id), None)
    if not target:
        return jsonify({"status": "error", "message": "找不到該筆比賽紀錄"}), 404
    if target["student_id"] != session_student_id:
        return jsonify({"status": "error", "message": "無權刪除非本人之比賽紀錄"}), 403
    DEMO_COMPETITIONS = [c for c in DEMO_COMPETITIONS if c["comp_id"] != comp_id]
    return jsonify({"status": "success", "message": "比賽獲獎紀錄已刪除！"}), 200

# ==========================================
# 11i. 學校行事曆 (/api/school-calendar)
#      資料由程式從教務處行事曆 PDF 抓取 (school_calendar/sync.py)，存於 school_calendar.json；
#      點開事項時附上對應的申辦流程、系統連結與承辦單位 (school_calendar/actions.py)
# ==========================================

def _calendar_event_detail(ev, today, checklists, links, offices):
    start = datetime.strptime(ev["start_date"], "%Y-%m-%d").date()
    end = datetime.strptime(ev["end_date"], "%Y-%m-%d").date()
    if end < today:
        status = "past"
    elif start <= today:
        status = "ongoing"
    else:
        status = "upcoming"
    actions = match_calendar_actions(ev["title"])
    return {
        **ev,
        "status": status,
        "days_to_end": (end - today).days,
        "days_to_start": (start - today).days,
        "checklists": [
            {k: c.get(k) for k in ("item_id", "business_name", "required_docs", "steps_json", "office_location",
                                   "contact_phone", "office_hours", "form_download_url")}
            for cid in actions["checklist_ids"] for c in checklists if c["item_id"] == cid
        ],
        # 網址未確定 ("#") 的連結不列出，避免點了沒反應
        "links": [{"title": l["title"], "url": l["url"]}
                  for lid in actions["link_ids"] for l in links if l["id"] == lid and l.get("url") not in (None, "", "#")],
        "offices": [o for name in actions["offices"] for o in offices if o["office"] == name],
        "tips": actions["tips"]
    }

@app.route("/api/school-calendar", methods=["GET"])
def get_school_calendar():
    """學年度行事曆 (公開)；可用 ?date=YYYY-MM-DD 模擬今天日期"""
    try:
        today = datetime.strptime(request.args["date"], "%Y-%m-%d").date() if request.args.get("date") else datetime.now().date()
    except ValueError:
        return jsonify({"status": "error", "message": "date 格式須為 YYYY-MM-DD"}), 400
    data = school_calendar_sync.load()
    if not data:
        return jsonify({"status": "error", "message": "尚未抓取學校行事曆，請管理員於後台執行更新"}), 404
    checklists = load_checklists()
    links = load_quick_links().get("links", [])
    events = [_calendar_event_detail(ev, today, checklists, links, CAMPUS_CONTACT_DIRECTORY) for ev in data["events"]]
    return jsonify({
        "status": "success",
        "today": today.isoformat(),
        "academic_year": data["academic_year"],
        "source_url": data["source_url"],
        "fetched_at": data["fetched_at"],
        "events": events
    }), 200

@app.route("/api/admin/school-calendar/sync", methods=["POST"])
@role_required("管理員", "行政人員")
def sync_school_calendar():
    """重新從教務處網站抓取最新學年度行事曆 PDF"""
    try:
        data = school_calendar_sync.sync()
    except ImportError:
        return jsonify({"status": "error", "message": "伺服器尚未安裝 pypdf，請執行 pip install pypdf"}), 500
    except Exception as e:
        app.logger.error("行事曆抓取失敗", exc_info=e)
        return jsonify({"status": "error", "message": "抓取失敗，已保留原本的行事曆。可能是學校網站連不上或 PDF 版面改了，請稍後再試"}), 502
    return jsonify({
        "status": "success",
        "message": f"已更新 {data['academic_year']} 學年度行事曆，共 {len(data['events'])} 筆事項",
        "academic_year": data["academic_year"],
        "fetched_at": data["fetched_at"],
        "source_url": data["source_url"]
    }), 200

@app.route("/api/health", methods=["GET"])
def health_check():
    db_online = is_db_available()
    return jsonify({
        "status": "online",
        "database": "connected" if db_online else "fallback_demo_mode",
        "db_mode": "MySQL 8.x / MariaDB (3NF Schema)" if db_online else "內建示範資料引擎 (3NF Demo Storage)",
        "session_user": session.get("username", "未登入 (訪客模式)"),
        "features": {
            "course_map_auto_load": True,
            "calendar_linked_deadlines": True,
            "checklist_persistence": True,
            "search_feedback_loop": True,
            "what_if_failure_sim": True,
            "privacy_consented_early_warning": True,
            "rich_office_navigation": True
        },
        "message": "Smart UKN 7 大核心升級服務運作正常！"
    }), 200

@app.route("/api/stats", methods=["GET"])
def get_stats():
    return jsonify({
        "status": "success",
        "rules_count": len(load_rules()),
        "synonyms_count": len(load_synonyms()),
        "checklists_count": len(load_checklists()),
        "courses_count": len(DEMO_COURSES),
        "unmatched_count": len(load_unmatched_queries()),
        "feedback_count": len(DEMO_SEARCH_FEEDBACK),
        "mode": "mysql" if is_db_available() else "demo"
    }), 200

# ==========================================
# 14. 缺曠課紀錄與通知 API (學校尚未提供 API，先以模擬資料展示)
#     資料讀寫都透過 attendance.sources 的 AttendanceSource；
#     學校提供 API 後只需修改 get_attendance_source() 回傳的來源
# ==========================================

DEMO_ATTENDANCE_SOURCE = MemoryAttendanceSource(DEMO_ATTENDANCE_RECORDS)

def get_attendance_source():
    """資料來源切換點：MySQL 可用且已建表時讀 attendance_records，否則使用記憶體示範資料"""
    source = MySQLAttendanceSource(get_db_connection)
    return source if source.is_available() else DEMO_ATTENDANCE_SOURCE

def list_students():
    return fetch_db_rows("SELECT student_id, full_name FROM students ORDER BY student_id") or \
        [{"student_id": s["student_id"], "full_name": s["full_name"]} for s in DEMO_STUDENTS]

def course_weekly_hours():
    """{課程名稱: 每週授課時數}，以學分數計"""
    return {c["course_name"]: c["credits"] for c in load_course_map()}

def _leave_periods(text, available):
    """假單節次「1-4」「1,3,5」「1-2,5」→ 節次集合；空白或「全天」= 那天課表上的每一節"""
    text = str(text or "").strip()
    if not text or "全" in text:
        return set(available)
    out = set()
    for part in re.split(r"[,，、\s]+", text):
        m = re.fullmatch(r"(\d+)\s*[-~～–]\s*(\d+)", part)
        if m:
            a, b = int(m.group(1)), int(m.group(2))
            out.update(range(min(a, b), max(a, b) + 1))
        elif part.isdigit():
            out.add(int(part))
    return out


def approved_leave_attendance_records(student_id, existing, leave_rows=None):
    """12/27：線上請假「已核准」的假單也算進缺曠統計 (以前只算學校缺曠紀錄，病假核准了還顯示 0)。
    依那天星期幾的課表把節次換成「哪一科幾小時」(一節 = 1 小時)；同一天同一科學校缺曠紀錄已經有的，以學校紀錄為準不重複算；
    兩張假單同一天同一節重疊只算一次。leave_rows 給了就用 (導師班整班一次查)，沒給就查這位學生的假單"""
    if leave_rows is None:
        try:
            leave_rows = base_dashboard_source().list_leave_requests(student_id)
        except Exception:
            leave_rows = []
    approved = [r for r in leave_rows or [] if r.get("status") == "已核准" and str(r.get("student_id", student_id)) == str(student_id)]
    if not approved:
        return []
    try:
        schedule = student_schedule_for(student_id)
    except Exception:
        return []
    by_day = {}
    for r in schedule:
        for p in range(int(r["period_start"]), int(r["period_end"]) + 1):
            by_day.setdefault(int(r["weekday"]), {})[p] = r["course_name"]
    school = {(str(r.get("date"))[:10], r.get("course_name")) for r in existing}
    used, out = set(), []
    for lv in sorted(approved, key=lambda r: r.get("id") or 0):
        try:
            start = datetime.strptime(str(lv["start_date"])[:10], "%Y-%m-%d").date()
            end = datetime.strptime(str(lv["end_date"])[:10], "%Y-%m-%d").date()
        except (KeyError, ValueError):
            continue
        day = start
        while day <= end and (day - start).days <= 60:
            pmap = by_day.get(day.isoweekday(), {})
            iso = day.isoformat()
            hours = {}
            for p in sorted(_leave_periods(lv.get("periods"), pmap.keys())):
                course = pmap.get(p)
                if not course or (iso, p) in used or (iso, course) in school:
                    continue
                used.add((iso, p))
                hours[course] = hours.get(course, 0) + 1
            for course, n in hours.items():
                out.append({"id": f"leave-{lv.get('id')}-{iso}-{course}", "student_id": str(student_id), "date": iso,
                            "course_name": course, "type": lv.get("leave_type") or "其他", "hours": n,
                            "exam_policy": "ordinary", "notified": 1, "source": "leave_request", "leave_id": lv.get("id")})
            day += timedelta(days=1)
    return out


def student_attendance_records(student_id, leave_rows=None):
    """缺曠統計用的完整紀錄 = 學校缺曠紀錄 + 已核准的線上假單 (學生頁、導師班、學業預警、學習指標都用這一套)"""
    records = get_attendance_source().list_records(student_id)
    return records + approved_leave_attendance_records(student_id, records, leave_rows)


def current_attendance_semester():
    term = current_academic_term(datetime.now().date())
    return f"{term['academic_year']}-{term['semester']}"


def course_semester_hours():
    rows = fetch_db_rows("SELECT course_name, semester_hours FROM course_map WHERE semester_hours IS NOT NULL")
    return {r["course_name"]: r["semester_hours"] for r in rows or []}


@app.route("/api/student/attendance", methods=["GET"])
def get_my_attendance():
    """登入學生 (或家長) 的缺曠課摘要與扣考警告"""
    student_id = current_student_id()
    if not student_id:
        return jsonify({"status": "error", "message": "請先登入學生帳號"}), 401
    records = get_attendance_source().list_records(student_id)  # recent_records (通知用) 只看學校缺曠紀錄
    summary = summarize_attendance(student_attendance_records(student_id), course_weekly_hours(), course_semester_hours(), current_attendance_semester())
    return jsonify({
        "status": "success",
        "student_id": student_id,
        **summary,
        # id 給通知中心判斷「是不是新的紀錄」；當天被記曠課時首頁鈴鐺會跳出通知
        "recent_records": [{k: r.get(k) for k in ("id", "date", "course_name", "type", "hours")} for r in records[:5]]
    }), 200

@app.route("/api/admin/attendance", methods=["GET", "POST"])
@role_required("管理員", "行政人員")
def manage_attendance_records():
    source = get_attendance_source()
    if request.method == "GET":
        records = source.list_records()
        return jsonify({
            "status": "success",
            "source": source.name,
            "notify_mode": get_mailer().mode,
            "pending_count": sum(1 for r in records if not r["notified"]),
            "data": records,
            "students": list_students(),
            "course_names": sorted(course_weekly_hours().keys()),
            "types": list(ATTENDANCE_TYPES)
        }), 200

    # POST：模擬新增一筆缺曠紀錄 (展示用)
    data = request.get_json(silent=True) or {}
    student_id = str(data.get("student_id", "")).strip()
    course_name = str(data.get("course_name", "")).strip()
    record_type = str(data.get("type", "")).strip()
    record_date = str(data.get("date", "")).strip() or datetime.now().strftime("%Y-%m-%d")
    if not student_id or not course_name:
        return jsonify({"status": "error", "message": "學號與課程名稱為必填"}), 400
    if student_id not in {s["student_id"] for s in list_students()}:
        return jsonify({"status": "error", "message": "查無此學號"}), 400
    if record_type not in ATTENDANCE_TYPES:
        return jsonify({"status": "error", "message": f"類別須為 {'/'.join(ATTENDANCE_TYPES)}"}), 400
    try:
        datetime.strptime(record_date, "%Y-%m-%d")
    except ValueError:
        return jsonify({"status": "error", "message": "日期格式須為 YYYY-MM-DD"}), 400
    try:
        from decimal import Decimal, InvalidOperation
        hours = data.get("hours")
        if hours not in (None, ""):
            try:
                hours = Decimal(str(hours))
                if not hours.is_finite() or not 0 < hours <= 24: raise ValueError()
                hours = float(hours)
            except (InvalidOperation, ValueError):
                return jsonify({"status": "error", "message": "缺課時數須介於 0 與 24 小時之間"}), 400
        else: hours = None
        exam_policy = data.get("exam_policy", "ordinary")
        if exam_policy not in ("ordinary", "half", "exempt", "manual"):
            return jsonify({"status": "error", "message": "無效的扣考計算分類"}), 400
        record = source.add_record(student_id, record_date, course_name, record_type, hours, exam_policy)
    except Exception as e:
        return server_error("新增失敗", e)
    write_audit_log("attendance_records", record.get("id", student_id), "新增", after=record)
    # 記了就立刻通知學生 (不用等批次寄信)；寄失敗就維持「未通知」，之後按「立即寄出」會再補寄
    notified = notify_new_absence(source, record)
    message = "已新增缺曠紀錄，並立即通知學生" if notified else "已新增缺曠紀錄（通知信沒寄出，稍後可按「立即寄出通知」補寄）"
    return jsonify({"status": "success", "message": message, "notified": notified, "data": record}), 201


def notify_new_absence(source, record):
    """單筆缺曠紀錄馬上寄信給學生，成功就標記已通知；學生登入後首頁鈴鐺也會出現這筆紀錄"""
    try:
        when = str(record["date"])[:10]
        body = (f"{when}「{record['course_name']}」記錄為{record['type']}"
                + (f"（{record['hours']:g} 小時）" if record.get("hours") else "")
                + "。\n如有疑問 (例如已請假)，請儘快洽任課老師或生輔組。\n請登入系統查看缺曠紀錄與扣考門檻。")
        get_mailer().send(campus_email(record["student_id"]), f"{NOTIFY_SUBJECT}：{when} {record['course_name']} {record['type']}", body)
        if record.get("id") is not None:
            source.mark_notified([record["id"]])
        return True
    except Exception as e:
        app.logger.warning("缺曠即時通知寄送失敗：%s", e)
        return False

@app.route("/api/admin/attendance/notify", methods=["POST"])
@role_required("管理員", "行政人員")
def notify_attendance_now():
    """立即寄出所有未通知紀錄的通知信 (未設定 SMTP 時印在終端機)"""
    result = send_pending_notifications(get_attendance_source())
    if result["students_notified"] == 0 and not result["failed"]:
        message = "目前沒有需要通知的新紀錄"
    else:
        where = "已寄出" if result["mode"] == "smtp" else "demo 模式：已印在伺服器終端機"
        message = f"{where}，共通知 {result['students_notified']} 位學生（{result['records_notified']} 筆紀錄）"
        if result["failed"]:
            message += f"；{len(result['failed'])} 位寄送失敗，下次會重試"
    return jsonify({"status": "success", "message": message, **result}), 200

# ==========================================
# 15. 個人化儀表板 API：今日課表、未讀公告、待繳作業、請假狀態、缺曠摘要
#     資料讀寫都透過 dashboard.sources 的 DashboardSource；
#     學校提供教務/數位學習/請假系統 API 後只需修改 get_dashboard_source()
# ==========================================

DEMO_DASHBOARD_SOURCE = MemoryDashboardSource(
    dashboard_demo.DEMO_CLASS_SCHEDULE,
    dashboard_demo.DEMO_ANNOUNCEMENTS,
    dashboard_demo.DEMO_ANNOUNCEMENT_READS,
    dashboard_demo.DEMO_ASSIGNMENTS,
    dashboard_demo.DEMO_ASSIGNMENT_SUBMISSIONS,
    dashboard_demo.DEMO_LEAVE_REQUESTS
)

def base_dashboard_source():
    """課表等資料來源 (不含智慧選課存的課)：MySQL 可用且已建表時讀資料庫，否則使用記憶體示範資料"""
    source = MySQLDashboardSource(get_db_connection)
    source = source if source.is_available() else DEMO_DASHBOARD_SOURCE
    # 校方目前未提供正式串接；僅本人顯示已人工核對的 1151 學期快照。
    if session.get("role") == "學生" and has_schedule_snapshot(session.get("student_id")):
        source = PersonalScheduleSnapshotSource(source)
    return source


def fixed_schedule_for(student_id):
    """智慧選課比對衝堂用：這位學生本學期已排定的課 (不含智慧選課存的課)。
    只拿來判斷撞堂 (老師幫導師班學生排課也用得到)，不會把個人課表顯示給別人"""
    source = base_dashboard_source()
    if has_schedule_snapshot(student_id) and not isinstance(source, PersonalScheduleSnapshotSource):
        source = PersonalScheduleSnapshotSource(source)
    return source.list_schedule(student_class_name(student_id), student_id)


def student_schedule_for(student_id):
    """這位學生首頁看到的整週課表 (本學期的課 + 智慧選課存好的課)；導師在「選課輔導」看導師班學生用，
    跟學生自己的 /api/student/week-schedule 同一份"""
    from campus.courses_ext import planned_schedule_rows
    source = base_dashboard_source()
    if has_schedule_snapshot(student_id) and not isinstance(source, PersonalScheduleSnapshotSource):
        source = PersonalScheduleSnapshotSource(source)
    return PlannedCoursesSource(source, planned_schedule_rows).list_schedule(student_class_name(student_id), student_id)


def get_dashboard_source():
    """資料來源切換點：MySQL 可用且已建表時讀資料庫，否則使用記憶體示範資料"""
    source = base_dashboard_source()
    # 智慧選課存好的課一起放進課表 (學生本人、家長看子女)
    if session.get("role") in ("學生", "家長"):
        from campus.courses_ext import planned_schedule_rows
        source = PlannedCoursesSource(source, planned_schedule_rows)
    return source

# ---------- Moodle 數位學習平台串接 (作業與繳交狀態) ----------
#   學生輸入 Moodle 帳密 → 換成權杖後只存權杖；儀表板開啟時同步 (moodle_sync/assignments.py 有 3 分鐘快取)

MOODLE_URL = (os.getenv("MOODLE_URL") or "https://moodle.ukn.edu.tw").rstrip("/")
MOODLE_LINKS = MoodleLinkStore(get_db_connection)

def moodle_error_message(error):
    if not error:
        return None
    if error.code == "invalidtoken":
        return "Moodle 連結已失效 (可能改過密碼)，請重新連結"
    if error.code == "network":
        return "暫時連不上 Moodle，顯示的是上次同步的資料"
    return f"Moodle 同步失敗：{error}"

def moodle_status_for(student_id):
    link = MOODLE_LINKS.get(student_id)
    if not link:
        return {"linked": False, "can_link": session.get("role") == "學生"}
    return {"linked": True, "can_link": session.get("role") == "學生",
            "moodle_username": link["moodle_username"], "moodle_fullname": link.get("moodle_fullname")}

@app.route("/api/student/moodle/link", methods=["POST", "DELETE"])
@role_required("學生")
def link_moodle():
    """POST：用 Moodle 帳密換權杖並保存 (不保存密碼)；DELETE：解除連結"""
    student_id = session.get("student_id")
    if request.method == "DELETE":
        MOODLE_LINKS.delete(student_id)
        clear_moodle_cache(student_id)
        return jsonify({"status": "success", "message": "已解除 Moodle 連結"}), 200

    data = request.get_json(silent=True) or {}
    username = str(data.get("username", "")).strip()
    password = str(data.get("password", ""))
    if not username or not password:
        return jsonify({"status": "error", "message": "請輸入 Moodle 帳號與密碼"}), 400
    try:
        token = get_moodle_token(MOODLE_URL, username, password)
        info = MoodleClient(MOODLE_URL, token).site_info()
    except MoodleError as e:
        status = 401 if e.code == "invalidlogin" else 502
        return jsonify({"status": "error", "message": str(e)}), status
    MOODLE_LINKS.save(student_id, info.get("username") or username, info.get("fullname"), token)
    clear_moodle_cache(student_id)
    return jsonify({"status": "success", "message": f"已連結 Moodle 帳號：{info.get('fullname') or username}"}), 200

def student_full_name(student_id, fallback=""):
    """學生本人姓名 (家長帳號登入時 session 的 full_name 是家長自己，例「王大明（小明家長）」)"""
    rows = fetch_db_rows("SELECT full_name FROM students WHERE student_id = %s", (student_id,))
    if rows and rows[0].get("full_name"):
        return rows[0]["full_name"]
    stu = next((s for s in DEMO_STUDENTS if s["student_id"] == student_id), None)
    return (stu or {}).get("full_name") or fallback


def student_class_name(student_id):
    rows = fetch_db_rows("SELECT class_name FROM students WHERE student_id = %s", (student_id,))
    if rows:
        return rows[0]["class_name"]
    stu = next((s for s in DEMO_STUDENTS if s["student_id"] == student_id), None)
    return stu["class_name"] if stu else session.get("class_name", "")

def parse_dashboard_now():
    """預設為現在時間；可用 ?date=YYYY-MM-DD&time=HH:MM 指定時間 (展示不同時段用)，格式錯誤回傳 None"""
    now = datetime.now()
    date_arg = request.args.get("date", "").strip() or now.strftime("%Y-%m-%d")
    time_arg = request.args.get("time", "").strip() or now.strftime("%H:%M")
    try:
        return datetime.strptime(f"{date_arg} {time_arg}", "%Y-%m-%d %H:%M")
    except ValueError:
        return None

@app.route("/api/student/dashboard", methods=["GET"])
def get_student_dashboard():
    """登入學生 (或家長) 的今日儀表板"""
    student_id = current_student_id()
    if not student_id:
        return jsonify({"status": "error", "message": "請先登入學生帳號"}), 401
    now = parse_dashboard_now()
    if not now:
        return jsonify({"status": "error", "message": "日期時間格式須為 date=YYYY-MM-DD、time=HH:MM"}), 400

    # 待繳作業只顯示 Moodle 同步來的；沒連 Moodle (或解除連結) 就不顯示示範作業
    source = MoodleAssignmentsOnly(get_dashboard_source())
    moodle = moodle_status_for(student_id)
    if moodle["linked"]:
        link = MOODLE_LINKS.get(student_id)
        items, synced_at, error = get_cached_assignments(student_id, MOODLE_URL, link["token"], now,
                                                         force=request.args.get("refresh_moodle") == "1")
        source = MoodleMergedSource(source, items)
        moodle.update({"synced_at": synced_at, "count": len(items), "error": moodle_error_message(error)})
    class_name = student_class_name(student_id)
    data = build_dashboard(source, class_name, student_id, now)
    data["moodle"] = moodle
    # 請假逐級審核進度：待審核的才需要顯示目前卡在哪一關、總共幾關
    for r in data["leave"]["items"]:
        stages = leave_approval_stages(leave_days(r))
        r["approval_stage"] = min(r.get("approval_stage", 1), len(stages))
        r["total_stages"] = len(stages)
        r["stage_label"] = stages[r["approval_stage"] - 1][0]
    # 學生本人可查看從校方請假畫面手動匯入的歷史快照；不作為本平台請假審核資料。
    data["external_leave_snapshot"] = []
    if session.get("role") == "學生":
        snapshot_rows = fetch_db_rows(
            "SELECT external_id, leave_type, start_date, end_date, status, captured_on "
            "FROM external_leave_snapshots WHERE student_id = %s ORDER BY start_date DESC",
            (student_id,)
        )
        if snapshot_rows:
            data["external_leave_snapshot"] = [
                {**r, "start_date": str(r["start_date"]), "end_date": str(r["end_date"]),
                 "captured_on": str(r["captured_on"])} for r in snapshot_rows
            ]

    attendance = summarize_attendance(student_attendance_records(student_id), course_weekly_hours(), course_semester_hours(), current_attendance_semester())
    data["attendance"] = {
        "totals": attendance["totals"],
        "warning_count": sum(1 for c in attendance["courses"] if c["level"] == "warning"),
        "banned_count": sum(1 for c in attendance["courses"] if c["level"] == "banned")
    }
    return jsonify({
        "status": "success",
        "source": source.name,
        "student_id": student_id,
        "class_name": class_name,
        # 家長可檢視但不可代為標記已讀
        "can_mark_read": session.get("role") == "學生",
        **data
    }), 200

@app.route("/api/student/announcements/<int:announcement_id>/read", methods=["POST"])
@role_required("學生")
def mark_announcement_read(announcement_id):
    try:
        found = get_dashboard_source().mark_announcement_read(session.get("student_id"), announcement_id)
    except Exception as e:
        return server_error("更新失敗", e)
    if not found:
        return jsonify({"status": "error", "message": "找不到該公告"}), 404
    return jsonify({"status": "success"}), 200

# ==========================================
# 15b. 線上請假：學生送出假單 → 導師 (或生輔組教職員) 審核 → 通知學生
#      老師只能審核自己導師班學生的假單；教職員/管理員可審核全校
# ==========================================

LEAVE_TYPES = ("病假", "事假", "公假", "公假疫苗", "喪假", "生理假", "心理假", "住院", "產假", "婚假", "朝會未到", "其他")
LEAVE_REVIEW_RESULTS = ("已核准", "已退回")
LEAVE_REVIEW_ROLES = tuple(TEACHER_AND_STAFF_ROLES)
LEAVE_NOTIFY_SUBJECT = "【康寧大學】請假審核結果通知"
LEAVE_NOTIFY_BODY = "您的請假申請已有審核結果，請登入系統查看"

# 審核只分兩關：老師(導師，第1級) → 行政人員等辦公室身分(第2級)，不分假別、不分天數，最高就是這兩關，
# 不會再往上送到管理員/系統管理員這些身分 (他們不參與這個審核流程，但身分上仍可直接核准/退回代替任一關的結果)。
# 身分層級不是只能剛好符合，較高層級可以直接核准/退回較低層級就該結案的假單 (視為最終決定、不用逐關排隊)。
LEAVE_APPROVAL_STAGES = (
    ("老師", {"老師"}),
    ("行政人員", OFFICE_STAFF_ROLES),
)
LEAVE_ROLE_RANK = {"老師": 1, "管理員": 2, "系統管理員": 2, **{r: 2 for r in OFFICE_STAFF_ROLES}}

def leave_approval_stages(days):
    """回傳這張假單依天數需要依序審核的關卡 (顯示名稱, 身分集合) 清單；不分假別、天數，最高就是 2 關"""
    if days >= 2:
        return LEAVE_APPROVAL_STAGES
    return LEAVE_APPROVAL_STAGES[:1]

def leave_role_rank(role):
    return LEAVE_ROLE_RANK.get(role, 0)

def leave_days(record):
    start = datetime.strptime(record["start_date"], "%Y-%m-%d").date()
    end = datetime.strptime(record["end_date"], "%Y-%m-%d").date()
    return (end - start).days + 1

def leave_backfill_days(leave_type, class_name):
    """可以在請假最後一天起幾日內補請：日間 5 日、夜間 (含在職專班) 7 日。
    公假的補辦期限辦法另外寫死 5 日 (第 3 條第 7 款)，不分日夜間；班名看不出日夜間的先照 5 日"""
    from campus.courses_ext import is_night_class
    night = is_night_class(class_name) and leave_type != "公假"
    return LEAVE_BACKFILL_DAYS_NIGHT if night else LEAVE_BACKFILL_DAYS

def is_leave_backfill(record):
    """是不是事後補請：填過補請原因的事假、公假，或送出那天假已經開始過了 (病假等)"""
    return bool(record.get("backfill_reason")) or str(record["start_date"])[:10] < str(record.get("submitted_at") or "")[:10]

def reviewable_student_ids():
    """目前登入者可審核的學號；None 代表全校"""
    if session.get("role") == "老師":
        return _get_class_student_ids(session.get("advised_class") or "")
    return None

def notify_leave_result(student_id):
    """通知學生審核結果 (與缺曠通知相同，信件不含假別、日期等個資)；寄送失敗不影響審核"""
    try:
        get_mailer().send(campus_email(student_id), LEAVE_NOTIFY_SUBJECT, LEAVE_NOTIFY_BODY)
        return True
    except Exception:
        return False

LEAVE_ATTACHMENT_EXTENSIONS = {"pdf", "png", "jpg", "jpeg", "webp"}


def _leave_secure_doc(file_obj, ext):
    """請假附件存成 secure_docs 文件 (自動遮蔽)；WEBP 先轉 PNG (遮蔽模組只收 PDF／JPG／PNG)。回傳 (doc, 錯誤訊息)"""
    import io
    import secure_docs
    data = file_obj.read()
    name = os.path.basename(file_obj.filename)
    if ext == "webp":
        try:
            from PIL import Image
            buf = io.BytesIO()
            Image.open(io.BytesIO(data)).convert("RGB").save(buf, format="PNG")
            data, name = buf.getvalue(), name.rsplit(".", 1)[0] + ".png"
        except Exception:
            return None, "附加證明圖片讀不出來，請改存成 JPG 或 PDF 再上傳"
    try:
        return secure_docs.create_doc(session["username"], session["student_id"], name, data, "leave", confirm=True), None
    except secure_docs.DocError as e:
        return None, str(e)


def _leave_attachment_visible(leave_id, original=False):
    """請假附件 (遮蔽版／申請看原件) 誰能看：有權審這張假單的老師 (導師班) 或行政人員；遮蔽版另外開給家長看自己孩子的"""
    from campus import admin_cases
    try:
        record = get_dashboard_source().get_leave_request(int(leave_id))
    except (TypeError, ValueError):
        return False
    if not record:
        return False
    role = session.get("role")
    if role in LEAVE_REVIEW_ROLES and not admin_cases.is_dorm_staff():
        allowed = reviewable_student_ids()
        return allowed is None or record["student_id"] in allowed
    return not original and role == "家長" and current_student_id() == record["student_id"]


import secure_docs  # noqa: E402 (下面註冊「請假附件」的看檔權限)

secure_docs.register_context("leave", lambda ref: _leave_attachment_visible(ref),
                             lambda ref: _leave_attachment_visible(ref, original=True))
LEAVE_MAX_DAYS_AHEAD = 90  # 防呆：擋「請 3 年後的假」這種打錯的日期
LEAVE_BACKFILL_DAYS = 5  # 學生請假辦法 (115.01.08 修正) 第 2 條：突發或不可抗拒因素，事後 5 日內 (含假日) 完成 (智慧搜尋回答卡也引用)
LEAVE_BACKFILL_DAYS_NIGHT = 7  # 第 4 條：夜間學生 (含在職專班) 7 日內
LEAVE_AHEAD_TYPES = ("事假", "公假")  # 原則上要事先請
LEAVE_BACKFILL_CONDITIONS = {"事假": "突發或不可抗拒的情況", "公假": "時間緊迫來不及事先辦理"}  # 事後補請要勾選的情況 (辦法第 2 條、第 3 條第 7 款)
LEAVE_PERSONAL_AHEAD_DAYS = 1  # 事假至少提前幾天申請
LEAVE_MAX_SPAN_DAYS = 30  # 單次請假最多幾天

@app.route("/api/student/week-schedule", methods=["GET"])
@role_required("學生", "家長")
def student_week_schedule():
    """首頁「整週課表」：跟「今日課表」同一份課表資料 (get_dashboard_source().list_schedule)，只是一次給整週"""
    student_id = current_student_id()
    if not student_id:
        return jsonify({"status": "error", "message": "這個帳號沒有綁定學號"}), 403
    class_name = student_class_name(student_id)
    rows = sorted(get_dashboard_source().list_schedule(class_name, student_id),
                  key=lambda r: (r["weekday"], r["period_start"]))
    data = [{**{k: r.get(k) for k in ("weekday", "period_start", "period_end", "course_name", "classroom", "teacher")},
             "planned": bool(r.get("planned"))} for r in rows]
    periods = {p: list(t) for p, t in dashboard_demo.PERIOD_TIMES.items()}
    return jsonify({"status": "success", "class_name": class_name, "data": data, "periods": periods,
                    "today": date.today().isoweekday()}), 200

@app.route("/api/student/leave-requests/day-schedule", methods=["GET"])
@role_required("學生")
def leave_request_day_schedule():
    """請假表單用：選好日期後，列出那天(依星期幾比對課表) 每一節課的課名，讓學生用勾的選節次，不用自己猜節次編號"""
    date_str = request.args.get("date", "").strip()
    try:
        d = datetime.strptime(date_str, "%Y-%m-%d").date()
    except ValueError:
        return jsonify({"status": "error", "message": "日期格式須為 YYYY-MM-DD"}), 400
    student_id = session["student_id"]
    class_name = student_class_name(student_id)
    rows = [r for r in get_dashboard_source().list_schedule(class_name, student_id) if r["weekday"] == d.isoweekday()]
    periods = {}
    for r in rows:
        for p in range(r["period_start"], r["period_end"] + 1):
            periods[p] = r["course_name"]
    max_period = max([8] + list(periods.keys()))
    data = [{"period": p, "course_name": periods.get(p, ""),
             "start_time": dashboard_demo.PERIOD_TIMES.get(p, ("", ""))[0],
             "end_time": dashboard_demo.PERIOD_TIMES.get(p, ("", ""))[1]}
            for p in range(1, max_period + 1)]
    # 連上行事曆：這天如果是國定假日/補假，或落在寒暑假等放假區間，提醒學生
    # (課表仍依平常星期幾顯示，沒有對應補課調整)
    holiday_info = None
    try:
        from campus.calendar_ext import ensure_ukn_calendar_fresh, describe_day
        ensure_ukn_calendar_fresh()
        holiday_info = describe_day(date_str)
    except Exception:
        pass
    return jsonify({"status": "success", "data": data, "holiday_info": holiday_info,
                    "backfill_days": leave_backfill_days("", class_name)}), 200

@app.route("/api/student/leave-requests", methods=["POST"])
@role_required("學生")
def submit_leave_request():
    # 前端有附加證明時會送 multipart/form-data；沒有的話(或舊版呼叫方式)仍相容純 JSON
    data = request.form if request.form or request.files else (request.get_json(silent=True) or {})
    leave_type = str(data.get("leave_type", "")).strip()
    start_date = str(data.get("start_date", "")).strip()
    end_date = str(data.get("end_date", "")).strip()
    periods = str(data.get("periods", "")).strip() or None
    reason = str(data.get("reason", "")).strip()

    if leave_type not in LEAVE_TYPES:
        return jsonify({"status": "error", "message": f"假別須為 {'/'.join(LEAVE_TYPES)}"}), 400
    if not end_date:
        return jsonify({"status": "error", "message": "請選擇結束日期"}), 400
    try:
        start = datetime.strptime(start_date, "%Y-%m-%d").date()
        end = datetime.strptime(end_date, "%Y-%m-%d").date()
    except ValueError:
        return jsonify({"status": "error", "message": "日期格式須為 YYYY-MM-DD"}), 400
    if end < start:
        return jsonify({"status": "error", "message": "結束日期不可早於開始日期"}), 400
    # 辦法寫「事後 5 日內」：從請假的最後一天起算，不是從開始日
    backfill_days = leave_backfill_days(leave_type, student_class_name(session["student_id"]))
    if end < date.today() - timedelta(days=backfill_days):
        return jsonify({"status": "error", "message": f"已超過事後 {backfill_days} 日內（含假日，從請假最後一天起算）的補請期限，請洽生輔組"}), 400
    # 事假、公假原則上要事先請 (至少提前一天)；當天或事後才請，要勾選辦法寫的情況並填說明，由老師決定准不准
    backfill_reason = None
    if leave_type in LEAVE_AHEAD_TYPES and start < date.today() + timedelta(days=LEAVE_PERSONAL_AHEAD_DAYS):
        condition = LEAVE_BACKFILL_CONDITIONS[leave_type]
        if str(data.get("backfill_confirm", "")).strip().lower() not in ("1", "true"):
            return jsonify({"status": "error", "message": f"{leave_type}原則上要提前至少一天申請；事後補請請勾選「{condition}」並填寫說明"}), 400
        backfill_reason = str(data.get("backfill_reason", "")).strip()
        if len(backfill_reason) < 2 or len(set(backfill_reason)) == 1:
            return jsonify({"status": "error", "message": f"請說明為什麼是「{condition}」（至少 2 個字，不能只重複同一個字）"}), 400
        backfill_reason = backfill_reason[:255]
        if leave_type == "公假" and not (request.files.get("attachment") and request.files["attachment"].filename):
            return jsonify({"status": "error", "message": "公假事後補請要附公假證明文件"}), 400
    if (end - start).days > LEAVE_MAX_SPAN_DAYS:
        return jsonify({"status": "error", "message": "單次請假不可超過 30 天，長期請假請洽生輔組"}), 400
    if start > date.today() + timedelta(days=LEAVE_MAX_DAYS_AHEAD):
        return jsonify({"status": "error", "message": f"最多只能預先請 {LEAVE_MAX_DAYS_AHEAD} 天內的假"}), 400
    # 開始日期落在行事曆的放假區間 (國定假日、寒暑假等) 就沒有課可以請假，直接擋掉
    try:
        from campus.calendar_ext import ensure_ukn_calendar_fresh, is_no_class_day
        ensure_ukn_calendar_fresh()
        no_class, no_class_name = is_no_class_day(start_date)
    except Exception:
        no_class, no_class_name = False, None
    if no_class:
        return jsonify({"status": "error", "message": f"行事曆顯示 {start_date} 是「{no_class_name}」，這段期間學校沒有課，不需要申請請假"}), 400
    if periods:
        m = re.fullmatch(r"([1-9])(?:-([1-9]))?", periods)
        if not m or (m.group(2) and int(m.group(2)) < int(m.group(1))):
            return jsonify({"status": "error", "message": "節次格式例如 3 或 3-4，範圍須為 1-9 且結束節次不可小於開始節次"}), 400
    if not reason:
        return jsonify({"status": "error", "message": "請填寫請假事由"}), 400
    if len(reason) < 2:
        return jsonify({"status": "error", "message": "請假事由請至少輸入 2 個字"}), 400
    if len(set(reason)) == 1:
        return jsonify({"status": "error", "message": "請假事由不能只是重複同一個字元"}), 400
    # 擋重複：同一天已經有一張待審核或已核准的假單（已退回的不算，可以重新送）
    for r in get_dashboard_source().list_leave_requests(session["student_id"]):
        if r["status"] == "已退回":
            continue
        r_start = datetime.strptime(r["start_date"], "%Y-%m-%d").date()
        r_end = datetime.strptime(r["end_date"], "%Y-%m-%d").date()
        if start <= r_end and r_start <= end:
            return jsonify({"status": "error", "message": f"{r_start.isoformat()}～{r_end.isoformat()} 已經有一張「{r['status']}」的{r['leave_type']}假單，不能重複請同樣的日期"}), 400
    attachment_url = attachment_name = None
    leave_doc = None
    file_obj = request.files.get("attachment")
    if file_obj and file_obj.filename:
        ext = file_obj.filename.rsplit(".", 1)[-1].lower() if "." in file_obj.filename else ""
        if ext not in LEAVE_ATTACHMENT_EXTENSIONS:
            return jsonify({"status": "error", "message": "附加證明僅限 PDF、JPG、PNG、WEBP 格式"}), 400
        if not file_signature_ok(file_obj, ext):
            return jsonify({"status": "error", "message": "附加證明內容不是真的 PDF／JPG／PNG／WEBP 檔（只改副檔名不算），請重新存檔後再上傳"}), 400
        # 診斷證明、喪葬證明上面有身分證字號、病歷號、地址：走證件遮蔽 (原件加密、審核看遮蔽版、看原件要驗證碼＋浮水印)
        leave_doc, err = _leave_secure_doc(file_obj, ext)
        if err:
            return jsonify({"status": "error", "message": err}), 400
        attachment_url, attachment_name = f"/api/secure-docs/{leave_doc['id']}/file", leave_doc["name"]

    try:
        record = get_dashboard_source().add_leave_request(
            session["student_id"], leave_type, start_date, end_date, periods, reason[:255],
            attachment_url=attachment_url, attachment_name=attachment_name, backfill_reason=backfill_reason)
    except Exception as e:
        if leave_doc:
            secure_docs.delete_doc(leave_doc["id"])
        return server_error("送出失敗", e)
    if leave_doc:
        secure_docs.attach(leave_doc["id"], session["username"], "leave", record["id"])
    stages = leave_approval_stages((end - start).days + 1)
    ladder_note = f"，共需 {' → '.join(s[0] for s in stages)} {len(stages)} 關核准" if len(stages) > 1 else ""
    try:
        import interaction
        stu = _load_student_info(session["student_id"]) or {}
        if stu.get("class_name"):
            interaction.push([{"role": "老師", "class": stu["class_name"]}], "application",
                             f"新假單待審：{stu.get('full_name', session['student_id'])} {leave_type}" + ("（事後補請）" if is_leave_backfill(record) else ""),
                             f"{start_date}" + (f"～{end_date}" if end_date != start_date else ""),
                             {"tab": "tab-home"}, f"leave:{record['id']}")
    except Exception:
        pass
    return jsonify({"status": "success", "message": f"假單已送出，等待導師審核{ladder_note}", "data": record}), 201

@app.route("/api/student/leave-requests/<int:leave_id>", methods=["DELETE"])
@role_required("學生")
def cancel_leave_request(leave_id):
    if not get_dashboard_source().cancel_leave_request(leave_id, session["student_id"]):
        return jsonify({"status": "error", "message": "只能撤回自己尚未審核的假單"}), 400
    return jsonify({"status": "success", "message": "假單已撤回"}), 200

@app.route("/api/leave-requests/review", methods=["GET"])
@role_required(*LEAVE_REVIEW_ROLES)
def list_leave_requests_for_review():
    from campus import admin_cases
    if admin_cases.is_dorm_staff():
        return jsonify({"status": "error", "message": "住宿管理帳號不能審核一般假單"}), 403
    status = request.args.get("status", "待審核")
    if status == "all":
        status = None
    elif status not in ("待審核",) + LEAVE_REVIEW_RESULTS:
        return jsonify({"status": "error", "message": "status 須為 待審核/已核准/已退回/all"}), 400
    rows = get_dashboard_source().list_leave_requests_for_review(reviewable_student_ids(), status)
    role = session.get("role")
    if status == "待審核":
        # 待審核才需要卡關：只列出自己身分層級夠高、可以審核這一關的假單 (層級較高的也看得到較低關卡)
        rows = [r for r in rows
                if leave_role_rank(role) >= min(r.get("approval_stage", 1), len(leave_approval_stages(leave_days(r))))]
    student_rows = fetch_db_rows("SELECT student_id, full_name, class_name FROM students") or DEMO_STUDENTS
    students = {s["student_id"]: s for s in student_rows}

    def _with_stage_info(r):
        stages = leave_approval_stages(leave_days(r))
        clamped_stage = min(r.get("approval_stage", 1), len(stages))
        return {**r, "full_name": students.get(r["student_id"], {}).get("full_name", ""),
                "class_name": students.get(r["student_id"], {}).get("class_name") or "",
                "is_backfill": is_leave_backfill(r),
                "next_stage": stages[clamped_stage][0] if clamped_stage < len(stages) else None,
                "approval_stage": clamped_stage, "total_stages": len(stages),
                "stage_label": stages[clamped_stage - 1][0]}

    return jsonify({
        "status": "success",
        "scope": session.get("advised_class") if role == "老師" else "全校",
        "data": [_with_stage_info(r) for r in rows]
    }), 200

@app.route("/api/leave-requests/<int:leave_id>/review", methods=["POST"])
@role_required(*LEAVE_REVIEW_ROLES)
def review_leave_request(leave_id):
    from campus import admin_cases
    if admin_cases.is_dorm_staff():
        return jsonify({"status": "error", "message": "住宿管理帳號不能審核一般假單"}), 403
    data = request.get_json(silent=True) or {}
    result = str(data.get("status", "")).strip()
    note = str(data.get("review_note", "")).strip()[:255]
    if result not in LEAVE_REVIEW_RESULTS:
        return jsonify({"status": "error", "message": "審核結果須為 已核准 或 已退回"}), 400
    if result == "已退回" and not note:
        return jsonify({"status": "error", "message": "退回假單請填寫原因，讓學生知道如何補件"}), 400

    source = get_dashboard_source()
    record = source.get_leave_request(leave_id)
    allowed = reviewable_student_ids()
    if not record or (allowed is not None and record["student_id"] not in allowed):
        return jsonify({"status": "error", "message": "找不到該假單或無權審核"}), 404
    if record["status"] != "待審核":
        return jsonify({"status": "error", "message": "此假單已審核過"}), 409

    role = session.get("role")
    stages = leave_approval_stages(leave_days(record))
    stage_index = min(record.get("approval_stage", 1), len(stages)) - 1
    stage_label, _ = stages[stage_index]
    required_rank, reviewer_rank = stage_index + 1, leave_role_rank(role)
    if reviewer_rank < required_rank:
        return jsonify({"status": "error", "message": f"目前這關須由「{stage_label}」(或更高層級) 審核，你的身分不符"}), 403
    # 層級比這一關需要的更高，直接核准/退回當作最終決定，不用照原本排隊的關卡繼續跑
    import signing
    response = signing.gate("leaves", record, result == "已核准", note)
    if response is not None:
        return response
    is_override = reviewer_rank > required_rank

    final = result == "已退回" or is_override or stage_index == len(stages) - 1
    next_stage = record.get("approval_stage", 1) + 1 if not final else record.get("approval_stage", 1)
    final_status = result if final else "待審核"
    history_entry = {
        "stage": stage_index + 1, "stage_label": stage_label, "role": role,
        "reviewer": session.get("full_name"), "result": result, "note": note, "at": datetime.now().strftime("%Y-%m-%d %H:%M"),
    }
    new_history = (record.get("stage_history") or []) + [history_entry]
    if not source.review_leave_request(leave_id, final_status, note, next_stage, new_history):
        return jsonify({"status": "error", "message": "此假單已審核過"}), 409

    write_audit_log("leave_requests", leave_id, "修改", before={"status": record["status"]},
                    after={"status": final_status, "review_note": note, "stage": history_entry["stage"]})
    message = f"已通過「{stage_label}」這關" if not final and result == "已核准" else f"假單已{result[1:]}"
    notified = notify_leave_result(record["student_id"]) if final else False
    try:
        import interaction
        stu_target = interaction.student_target(record["student_id"])
        if not final and result == "已核准":
            next_label = stages[next_stage - 1][0]
            interaction.push([stu_target], "application",
                             f"請假「{stage_label}」已通過",
                             f"送交下一關「{next_label}」審核", {"tab": "tab-home"}, f"leave:{leave_id}")
            interaction.push([{"role": "行政人員"}], "application",
                             f"多日假單待審：{record.get('leave_type', '請假')}（{next_label}）",
                             f"學號 {record['student_id']} · {record['start_date']}～{record['end_date']}",
                             {"tab": "tab-home"}, f"leave:{leave_id}")
        else:
            interaction.push([stu_target], "application",
                             f"請假審核結果：{final_status}",
                             note or f"{record.get('leave_type', '請假')} {record['start_date']}",
                             {"tab": "tab-home"}, f"leave:{leave_id}")
    except Exception:
        pass
    return jsonify({
        "status": "success",
        "message": message + (f"，接下來送「{stages[next_stage - 1][0]}」審核" if not final and result == "已核准" else "")
                   + ("，已通知學生" if final and notified else ""),
        "data": source.get_leave_request(leave_id)
    }), 200

# ==========================================
# 12b. 老師 / 行政人員的待辦通知 (右上角鈴鐺)
#      即時從現有資料計算，不另外建資料表；審核、核准完就自動從清單消失
# ==========================================

@app.route("/api/staff/alerts", methods=["GET"])
@role_required("老師", "行政人員", "管理員")
def staff_alerts():
    from campus import admin_cases, certificates, facilities, services
    role, advised = session.get("role"), session.get("advised_class")
    names = {s["student_id"]: s["full_name"] for s in list_students()}
    items = []

    if admin_cases.is_dorm_staff():
        for a in services.dorm_apps():
            if a['status'] == '進行中' and a['stage'] == 0:
                items.append({'key': f"dorm-{a['id']}", 'type': '宿舍', 'goto': 'tab-services',
                              'title': f"{a.get('student_name') or a['student_id']} 送出宿舍申請，等你審查",
                              'detail': f"{a.get('semester', '')} · {a.get('room_type', '')}",
                              'at': str(a.get('created_at', ''))[:16], 'due_date': ''})
        with admin_cases.store.lock:
            for c in admin_cases.cases():
                if c['office'] == '學生事務處／住宿管理' and admin_cases.can_manage(c) and c['status'] in ('待受理', '處理中', '重新送審'):
                    items.append({'key': f"admin-case-{c['id']}", 'type': '行政案件', 'goto': '/admin-workbench',
                                  'title': f"{c['student_name']}：{c['title']}",
                                  'detail': f"{c['office']} · {c['status']} · 期限 {c['due_date']}",
                                  'at': c['updated_at'], 'due_date': c['due_date']})
        return jsonify({"status": "success", "count": len(items), "data": items}), 200

    # 1. 待審核假單 (老師：導師班且輪到老師這一關；行政人員：全校且輪到自己層級)
    is_direct_staff = role in DIRECT_STAFF_BACKEND_ROLES
    for r in get_dashboard_source().list_leave_requests_for_review(reviewable_student_ids(), "待審核"):
        stages = leave_approval_stages(leave_days(r))
        if leave_role_rank(role) < min(r.get("approval_stage", 1), len(stages)):
            continue
        period = r["start_date"] + (f"～{r['end_date']}" if r.get("end_date") and r["end_date"] != r["start_date"] else "")
        items.append({"key": f"leave-{r['id']}", "type": "請假",
                      "goto": "/staff-admin#approvals:leaves" if is_direct_staff else "tab-home",
                      "title": f"{names.get(r['student_id'], r['student_id'])} 申請{r.get('leave_type') or '請假'}，等你審核",
                      "detail": ("事後補請 · " if is_leave_backfill(r) else "") + f"{period} · {r.get('reason') or ''}", "at": str(r.get("created_at") or r["start_date"])[:16], "due_date": ""})

    # 2. 待審核證照 (老師：導師班；行政人員：全校)
    viewer = {"role": role, "advised_class": advised}
    for c in certificates.submissions():
        if c["status"] == "待審核" and certificates.can_review(viewer, c):
            items.append({"key": f"cert-{c['id']}", "type": "證照",
                          "goto": "/staff-admin#approvals:certs" if is_direct_staff else "tab-certs",
                          "title": f"{c.get('student_name') or c['student_id']} 上傳{c.get('kind', '證照')}「{c['name']}」，等你確認",
                          "detail": c.get("class_name", ""), "at": str(c.get("created_at", ""))[:16], "due_date": ""})

    # 3. 導師班學業預警 (只有班導；學生沒有授權導師查看時不顯示)
    if role == "老師" and advised:
        from campus.common import all_students  # 含班級欄位 (list_students 只有學號與姓名)
        for s in all_students():
            if s.get("class_name") != advised or not load_privacy_settings(s["student_id"])["advisor_alert_consent"]:
                continue
            w = compute_early_warning(s["student_id"])
            if w["warning_level"] in ("warning", "critical"):
                items.append({"key": f"warning-{s['student_id']}", "type": "預警", "goto": "tab-warning",
                              "title": f"{s['full_name']}：學業{w['risk_level']}，建議找他談談",
                              "detail": f"{w['semester']} 學期不及格 {w['failed_credits']} / {w['current_credits']} 學分", "at": "", "due_date": ""})
            if w.get("summer_failed"):
                items.append({"key": f"summer-{s['student_id']}", "type": "暑修未通過", "goto": "tab-warning",
                              "title": f"{s['full_name']}：暑修未通過 " + "、".join(f"{c['term_label']} {c['course_name']}" for c in w["summer_failed"]),
                              "detail": "暑修不算進學期預警，可提醒學生安排重補修", "at": "", "due_date": ""})

    # 待追蹤關懷與未收齊回條沿用原功能的班級、作者範圍。
    from campus import counseling, messaging
    from datetime import date as _date
    today = _date.today().isoformat()
    scoped_ids = [s["student_id"] for s in counseling.all_students()
                  if role != "老師" or (advised and s.get("class_name") == advised)]
    # 12/28：同一位學生有好幾筆到期只列一則 (以前兩筆會出現兩行一模一樣的「關懷追蹤到期」)
    due_by_student = {}
    for r in counseling.load_records(scoped_ids):
        if r["follow_up"] and not r["follow_up_done"] and r["follow_up_date"] and r["follow_up_date"] <= today:
            due_by_student.setdefault(r["student_id"], []).append(r)
    for sid, rows in due_by_student.items():
        rows.sort(key=lambda r: (r["follow_up_date"], r["id"]))
        first = rows[0]
        items.append({"key": f"care-{first['id']}" if len(rows) == 1 else f"care-{sid}-{len(rows)}", "type": "關懷", "goto": "tab-counseling",
                      "title": f"{names.get(sid, sid)}：關懷追蹤到期" + (f" ({len(rows)} 筆)" if len(rows) > 1 else ""),
                      "detail": first["follow_up_date"] if len(rows) == 1 else f"最早 {first['follow_up_date']} 到期",
                      "at": first["follow_up_date"], "due_date": first["follow_up_date"]})
    for n in messaging.load_notices(sender_username=None if role in ("管理員", "系統管理員") else session["username"]):
        missing = len(n["recipients"]) - len(n.get("replies", {}))
        if n.get("reply_required") and missing:
            items.append({"key": f"receipt-{n['id']}", "type": "回條",
                          "goto": "/staff-admin#comms" if is_direct_staff else "tab-notices",
                          "title": f"{n['title']}：{missing} 人尚未回覆",
                          "detail": n.get("due_date") or "未設定期限", "at": n["created_at"], "due_date": n.get("due_date") or ""})

    # 3b. 待審核線上申辦 (老師：輪到自己簽核的關卡；行政人員：自己處室的關卡)
    try:
        import applications as _apps_mod
        from campus.common import all_students as _all_students
        student_classes = {s["student_id"]: s.get("class_name") for s in _all_students()}
        for a in _apps_mod.load_applications():
            if not _apps_mod.is_past_retention(a) and _apps_mod.can_review(a, student_classes.get(a["student_id"])):
                st_name = names.get(a["student_id"], a["student_id"])
                stage_name = a["stages"][a["current_stage"]]["name"] if a.get("stages") else ""
                items.append({"key": f"app-{a['id']}", "type": "線上申辦",
                              "goto": "/staff-admin#approvals:apps" if is_direct_staff else "tab-home",
                              "title": f"{st_name} 送出「{a['business_name']}」，等待{stage_name}簽核",
                              "detail": f"目前關卡：{stage_name}",
                              "at": str(a.get("submitted_at") or a.get("created_at", ""))[:16], "due_date": ""})
    except Exception:
        pass

    # 3c. 老師：專題審查 (指導邀請／階段審查) 與導師班實習志願待審
    if role == "老師":
        try:
            import im_projects as _proj_mod
            items.extend(_proj_mod.pending_alerts())
        except Exception:
            pass

    # 4. 行政人員：教室借用、獎助學金、家長留言、宿舍申請
    if role in STAFF_AND_ADMIN_ROLES:
        for b in facilities.bookings():
            if b["status"] == "審核中":
                items.append({"key": f"booking-{b['id']}", "type": "教室借用",
                              "goto": "/staff-admin#campus" if is_direct_staff else "/admin",
                              "title": f"{b['applicant']} 借用 {b['room_name']}，等你審核",
                              "detail": f"{b['date']} 第 {b['period_start']}-{b['period_end']} 節 · {b.get('purpose', '')}",
                              "at": str(b.get("created_at", ""))[:16], "due_date": ""})
        try:
            import scholarship_apply as _sch_mod
            for sa in _sch_mod.load_applications():
                if sa["status"] == _sch_mod.RUNNING:
                    st_name = names.get(sa["student_id"], sa["student_id"])
                    items.append({"key": f"sch-{sa['id']}", "type": "獎助學金",
                                  "goto": "/staff-admin#approvals:scholarships" if is_direct_staff else "tab-home",
                                  "title": f"{st_name} 申請「{sa['scholarship_name']}」，等你審核",
                                  "detail": sa.get("note") or "請核對申請文件",
                                  "at": str(sa.get("submitted_at", ""))[:16], "due_date": ""})
        except Exception:
            pass
        try:
            for msg in messaging.advisor_messages():
                if msg.get("status") == "待回覆":
                    items.append({"key": f"parent-msg-{msg['id']}", "type": "家長留言",
                                  "goto": "/staff-admin#comms" if is_direct_staff else "tab-notices",
                                  "title": f"{msg.get('parent_name') or '家長'} 留言：{msg.get('subject', '')}",
                                  "detail": f"{msg.get('class_name', '')} {msg.get('student_name', '')}",
                                  "at": str(msg.get("created_at", ""))[:16], "due_date": ""})
        except Exception:
            pass
        for a in (services.dorm_apps() if services.can_manage_dorm({"role": role, "username": session["username"], "can_manage_dorm": session.get("can_manage_dorm")}) else []):
            if a["status"] == "進行中" and a["stage"] == 0:
                items.append({"key": f"dorm-{a['id']}", "type": "宿舍", "goto": "tab-services",
                              "title": f"{a.get('student_name') or a['student_id']} 送出宿舍申請，等你審查",
                              "detail": f"{a.get('semester', '')} · {a.get('room_type', '')}", "at": str(a.get("created_at", ""))[:16], "due_date": ""})

    if role in STAFF_AND_ADMIN_ROLES:
        from campus import admin_cases
        with admin_cases.store.lock:
            for c in admin_cases.cases():
                if admin_cases.visible(c) and c['status'] in ('待受理', '處理中', '重新送審'):
                    items.append({'key': f"admin-case-{c['id']}", 'type': '行政案件', 'goto': '/admin-workbench',
                                  'title': f"{c['student_name']}：{c['title']}",
                                  'detail': f"{c['office']} · {c['status']} · 期限 {c['due_date']}", 'at': c['updated_at'], 'due_date': c['due_date']})
    return jsonify({"status": "success", "count": len(items), "data": items}), 200

# ==========================================
# 13. 校園生活新功能 (campus 套件)：行事曆月曆、選課檢查、證照審核、科上通知、租借、天氣、報表…
# ==========================================

import campus
from types import SimpleNamespace

campus.init_app(app, SimpleNamespace(
    notify_certificate=lambda sid: notify_student(sid, "【康寧大學】證照與競賽申請已有審核結果"),
    users=DEMO_USERS,
    fetch_db_rows=fetch_db_rows,
    db_execute=db_execute,
    fetch_calendar_events=fetch_calendar_events,
    load_course_map=load_course_map,
    load_student_credits=load_student_credits,
    summarize_credits=summarize_credits,
    load_scholarships=lambda: load_scholarships(),
    scholarship_term_stats=lambda sid: scholarship_term_stats(sid),
    get_dashboard_source=get_dashboard_source,
    save_uploaded_file=save_uploaded_file,
    past_date_error=past_date_error,
    write_audit_log=write_audit_log,
    graduation_threshold=GRADUATION_CREDIT_THRESHOLD,
    graduation_audit=graduation_audit_for,  # 一鍵選課：畢業還缺學分的類別優先
    fixed_schedule=fixed_schedule_for,
    student_schedule=student_schedule_for,      # 導師選課輔導：導師班學生首頁那份整週課表      # 智慧選課：跟本學期已排定的課撞堂就不能選 (自習那格不算)
    students=DEMO_STUDENTS,
    checklists=DEMO_CHECKLISTS,
    deadlines=DEMO_DEADLINES,
    knowledge_base=DEMO_KNOWLEDGE_BASE,
    synonyms=DEMO_SYNONYMS,
    categories=DEMO_CATEGORIES,
    certificates=DEMO_CERTIFICATES,
    class_schedule=dashboard_demo.DEMO_CLASS_SCHEDULE,
    departments=DEMO_DEPARTMENTS,
    # LINE 官方帳號回覆 (campus/line_bot.py)：用綁定帳號的身分讀網站原本的 API
    load_login_user=load_login_user,
    start_login_session=start_login_session,
    internal_get=lambda path: internal_get(path),
))

# 我的科系與顯示範圍 (preferences 套件；其他 API 以 preferences.scope_filter 過濾)
preferences.init_app(app, SimpleNamespace(
    fetch_db_rows=fetch_db_rows,
    db_execute=db_execute,
    departments=DEMO_DEPARTMENTS,
    students=DEMO_STUDENTS,
))

# 教師專長查詢 (faculty 套件)
import faculty

faculty.init_app(app, SimpleNamespace(
    fetch_db_rows=fetch_db_rows,
    db_execute=db_execute,
    write_audit_log=write_audit_log,
))

# 上傳證件自動遮蔽個資 + 授權／雙重驗證才看得到原件 (secure_docs 套件)；要比獎學金、線上申請先註冊
import secure_docs
secure_docs.init_app(app, SimpleNamespace(write_audit_log=write_audit_log))

# 用 Google 帳號登入 (google_login 套件)：先用學號登入綁定，之後可直接用 Google 登入
import google_login
def _find_student_user(student_id):
    """學號 → 學生帳號資料 (學校 Google 信箱直接登入用)；資料庫沒有就找示範帳號"""
    rows = fetch_db_rows("SELECT username FROM users WHERE student_id = %s AND role = '學生' LIMIT 1", (student_id,))
    username = rows[0]["username"] if rows else next(
        (u["username"] for u in DEMO_USERS if u.get("role") == "學生" and u.get("student_id") == student_id), None)
    return load_login_user(username) if username else None


google_login.init_app(app, SimpleNamespace(
    find_student_user=_find_student_user,
    load_user=load_login_user,
    login_blocked_reason=login_blocked_reason,
    start_session=start_login_session,
    write_audit_log=write_audit_log,
    start_visitor=start_google_visitor,
))

# AI 申辦小幫手 (assistant 套件)：先查資料庫，有設定 Claude 時再由 Claude 整理成口語回答
import assistant

from assistant import site_features as assistant_site_features
from assistant.care import CARE_CARD, is_care

def load_synonyms_for_assistant():
    """同義詞轉成 {口語關鍵字: [官方名稱…]} 字典，供智慧搜尋比對用。
    資料庫 (管理員在後台加的)、官網規章的口語說法 (campus/official_rules.py) 與本站功能的說法全部合併"""
    merged = {w: list(terms) for w, terms in assistant_site_features.SYNONYMS.items()}
    pairs = [(word, term) for _, word, term in OFFICIAL_SYNONYMS] + [(r["user_keyword"], r["official_term"]) for r in load_synonyms()]
    for word, term in pairs:
        if term not in merged.setdefault(word, []):
            merged[word].insert(0, term)
    return merged

def load_rules_for_assistant():
    """資料庫的規章 + 資料庫還沒有的官網規章 (同名以資料庫為準) + 本站功能，
    這樣就算組員的資料庫只有幾筆示範規章，智慧搜尋也找得到休學、轉系、宿舍等問題"""
    rules = list(load_rules())
    terms = {str(r.get("official_term") or "") for r in rules}
    rules += [dict(r) for r in OFFICIAL_RULES if r["official_term"] not in terms]
    return rules + assistant_site_features.rules_for_role(session.get("role") if has_request_context() else None)

def load_dates_for_assistant():
    """智慧搜尋的「相關期限」：首頁的重要期限 + 全校校曆 (都是資料庫優先，離線用示範資料)"""
    rows = fetch_db_rows("SELECT * FROM deadlines ORDER BY end_date ASC")
    rows = DEMO_DEADLINES if rows is None else [normalize_deadline_row(r) for r in rows]
    items = [{"title": r["title"], "start_date": r.get("start_date"), "end_date": r.get("end_date"),
              "office": r.get("category") or "", "url": r.get("related_system_url") or ""}
             for r in rows if _deadline_visible_to_role(r.get("applies_to_role"), session.get("role") or "學生")]
    items += [{"title": e["event_name"], "start_date": e.get("start_date"), "end_date": e.get("end_date") or e.get("start_date"),
               "office": "", "url": ""} for e in fetch_calendar_events()]
    return [i for i in items if i["title"] and i["end_date"]]

def internal_get(path):
    """智慧搜尋回答卡：用目前登入者的身分呼叫本站的 GET API，回傳 JSON (失敗回 None)。
    權限檢查完全沿用那支 API (老師只看得到導師班、家長只看得到綁定的孩子)；只在伺服器內部跑，不會改到登入狀態"""
    saved = dict(session)
    try:
        with app.test_request_context(path, method="GET"):
            session.update(saved)
            res = app.make_response(app.dispatch_request())
            return res.get_json(silent=True)
    except Exception:
        app.logger.warning("回答卡讀取 %s 失敗", path, exc_info=True)
        return None


def scholarship_class_count():
    """老師：導師班的獎學金比對人數 {"sure": 確定符合至少一項, "confirm": 沒有確定符合但有要確認的,
    "identity": 後者之中要確認身分的人數}；只回人數，不回名單"""
    cls = session.get("advised_class") if session.get("role") == "老師" else None
    if not cls:
        return None
    n = {"sure": 0, "confirm": 0, "identity": 0}
    for sid in _get_class_student_ids(cls) or []:
        rows = [r for r in scholarship_match_for(sid).values() if r["days_left"] is None or r["days_left"] >= 0]
        if any(r["status"] == "確定符合" for r in rows):
            n["sure"] += 1
            continue
        waiting = [r for r in rows if r["status"] == "要確認"]
        n["confirm"] += bool(waiting)
        n["identity"] += any(c.get("identity") for r in waiting for c in r["self_checks"])
    return n


def advisee_names():
    """老師：導師班學生姓名 (判斷「某某的成績」是不是自己班的)"""
    cls = session.get("advised_class") if session.get("role") == "老師" else None
    if not cls:
        return []
    return [(_load_student_info(sid) or {}).get("full_name", "") for sid in _get_class_student_ids(cls) or []]


def graduation_totals():
    """五專資管科畢業學分 (修業科目表 curriculum/CS_111.json)"""
    cur = load_curriculum("CS", 111)
    if not cur:
        return None
    return {k: cur.get(k) for k in ("title", "source_url", "total_credits", "required_credits", "elective_credits")}


def im_curriculum_courses():
    """資管科修業科目表的必修與選修 [{course_name, credits, category}]"""
    cur = load_curriculum("CS", 111) or {}
    return [{"course_name": c["name"], "credits": c["credits"], "category": c.get("category", "選修")} for c in (cur.get("required") or []) + (cur.get("electives") or [])]


def term_credits(group):
    """每學期學分上下限 (課務組公告，campus/courses_ext.py)：對照表，加上學生／家長孩子自己的學制年級"""
    from campus import courses_ext as cx
    table = []
    for program, by_grade in cx.CREDIT_LIMITS_BY_PROGRAM.items():
        groups = {}
        for grade, limit in sorted(by_grade.items()):
            groups.setdefault(limit, []).append(grade)
        for (lo, hi), grades in groups.items():
            who = f"{grades[0]}～{grades[-1]} 年級" if len(grades) > 1 else f"{grades[0]} 年級"
            table.append((f"{program} {who}" if len(groups) > 1 else program, lo, hi))
    mine = None
    if group in ("student", "parent"):
        # 年級沒登記時看班級名稱 (「資管五忠」→ 5)；畫面只寫區間 (五專 4～5 年級)，跟智慧選課用同一組上下限
        year = re.search(r"[一二三四五]", str(session.get("class_name") or "")) if group == "student" else None
        grade = cx.student_grade() or (year and "一二三四五".index(year.group()) + 1)
        if grade:
            program = cx.student_program()
            lo, hi = cx.credit_limits(grade, program)
            mine = {"who": next(w for w, a, b in table if w.startswith(program) and (a, b) == (lo, hi)), "min": lo, "max": hi}
    return {"mine": mine, "table": table, "internship_min": cx.FULL_INTERNSHIP_MIN, "source": cx.LIMIT_SOURCE}


def _line_is_bound(username):
    from campus import line_binding
    return line_binding.is_bound(username)


assistant.init_app(app, SimpleNamespace(
    load_dates=load_dates_for_assistant,
    load_checklists=load_checklists,
    load_rules=load_rules_for_assistant,
    load_synonyms=load_synonyms_for_assistant,
    log_search=log_search,
    record_unmatched_query=record_unmatched_query,
    contacts=CAMPUS_CONTACT_DIRECTORY,
    # 回答卡 (12/19 交辦二)
    card_contacts=CAMPUS_CONTACT_DIRECTORY + [scholarship_offices.IM_ASSISTANT, scholarship_offices.IM_OFFICE],
    internal_get=internal_get,
    leave_rules={"backfill_days": LEAVE_BACKFILL_DAYS, "backfill_days_night": LEAVE_BACKFILL_DAYS_NIGHT, "personal_ahead_days": LEAVE_PERSONAL_AHEAD_DAYS,
                 "max_span_days": LEAVE_MAX_SPAN_DAYS, "max_ahead_days": LEAVE_MAX_DAYS_AHEAD},
    load_scholarships=load_scholarships,
    scholarship_class_count=scholarship_class_count,
    advisee_names=advisee_names,
    graduation_totals=graduation_totals,
    load_im_courses=im_curriculum_courses,
    term_credits=term_credits,
    line_is_bound=_line_is_bound,
    line_bind_minutes=__import__('campus.line_binding', fromlist=['BIND_CODE_TTL']).BIND_CODE_TTL // 60,
))

# 線上申辦與進度追蹤、申請表單 (applications 套件)
import applications

def notify_student(student_id, subject):
    """通知信只說有結果，不含申請內容；寄送失敗不影響審核"""
    try:
        get_mailer().send(campus_email(student_id), subject, "您的線上申辦已有審核結果，請登入系統「行政申請流程」查看")
        return True
    except Exception:
        return False

applications.init_app(app, SimpleNamespace(
    fetch_db_rows=fetch_db_rows,
    db_execute=db_execute,
    write_audit_log=write_audit_log,
    load_checklists=load_checklists,
    load_student=_load_student_info,
    class_student_ids=_get_class_student_ids,
    notify_student=notify_student,
    # 任課教師／科主任關卡：指定的老師有帳號才限本人簽 (函式定義在下面，用 lambda 延後查)
    teacher_username=lambda name: _teacher_username(name),
    # 班級導師 (沒設定班導時，有導師關卡的申請送出就擋下)
    class_advisor=lambda class_name: find_class_advisor(class_name),
    forms_folder=FORMS_FOLDER,
    # 學生上傳的申請表、老師章圖檔 (data/ 不進 git，也不能用網址直接打開)
    upload_dir=os.getenv("APPLICATION_UPLOAD_DIR", os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "application_uploads")),
    seal_dir=os.getenv("SEAL_DIR", os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "seals")),
))

# 我的操行 (conduct 套件)：基本分 + 導師評分 + 獎懲 + 缺曠扣分
import conduct

def term_of(date_str):
    """日期字串 → 所屬學期，例如 2026-10-02 → 115-1"""
    term = current_academic_term(datetime.strptime(str(date_str)[:10], "%Y-%m-%d").date())
    return f"{term['academic_year']}-{term['semester']}"

conduct.init_app(app, SimpleNamespace(
    fetch_db_rows=fetch_db_rows,
    db_execute=db_execute,
    write_audit_log=write_audit_log,
    load_student=_load_student_info,
    list_students=list_students,
    class_student_ids=_get_class_student_ids,
    # 12/27：缺曠扣分也算已核准的線上假單 (和缺曠統計同一套 student_attendance_records：同一天同一科學校紀錄已有就不重複算)
    attendance_records=lambda student_id: student_attendance_records(student_id),
    term_of=term_of,
    current_semester=lambda: term_of(datetime.now().date().isoformat()),
))

# 智慧重補修推薦 (retake 套件)：沒過的科目 → 當學期其他班開的同名課 → 排除衝堂
import retake

retake.init_app(app, SimpleNamespace(
    load_course_map=load_course_map,
    load_student_credits=load_student_credits,
    load_schedule=lambda: fetch_db_rows("SELECT * FROM class_schedule") or dashboard_demo.DEMO_CLASS_SCHEDULE,
    load_student=_load_student_info,
    current_semester=lambda: term_of(datetime.now().date().isoformat()),
    list_students=list_students,
    get_mailer=get_mailer,
    campus_email=campus_email,
    already_notified=already_notified,
    mark_notified=mark_notified,
))

# 獎助學金線上申請 (scholarship_apply 套件)：上傳證明文件 → 承辦單位審核 → 核准蓋電子章
import scholarship_apply

def scholarship_match_for(student_id, with_ticks=False):
    """{獎學金 id: 比對結果}；送件時後端重新比對一次，不信任前端傳來的資格。
    with_ticks=True 只給學生本人 (送件、勾選)；老師人數統計不看學生的勾選"""
    today = datetime.now().date()
    profile = load_scholarship_profile(student_id, today)
    if not profile:
        return {}
    fail_info, dept_names = latest_semester_fails(student_id), department_names()
    ticks = scholarship_apply.self_ticked_ids(student_id) if with_ticks else set()
    return {s["id"]: evaluate_scholarship(s, profile, fail_info, dept_names, today, False, s["id"] in ticks)
            for s in load_scholarships()}

scholarship_apply.init_app(app, SimpleNamespace(
    fetch_db_rows=fetch_db_rows,
    db_execute=db_execute,
    write_audit_log=write_audit_log,
    match_for=lambda sid: scholarship_match_for(sid, with_ticks=True),  # 學生本人送件／勾選
    load_scholarships=load_scholarships,
    load_student=_load_student_info,
    notify_student=lambda sid, subject: _notify_scholarship_result(sid, subject),
    upload_dir=os.getenv("SCHOLARSHIP_UPLOAD_DIR", os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "scholarship_uploads")),
))

def _notify_scholarship_result(student_id, subject):
    """通知信只說有結果，不含文件內容；寄送失敗不影響審核"""
    try:
        get_mailer().send(campus_email(student_id), subject, "您的獎助學金申請已有審核結果，請登入系統「獎助學金」頁面查看；核准者可下載電子章核定通知。")
        return True
    except Exception:
        return False

# ①互動服務：伺服器端通知中心、申請內留言串、滿意度回饋 (interaction 套件)
import interaction
import insights
from campus import issue_reports as _issue_reports

interaction.init_app(app, SimpleNamespace(
    # 學生的截止提醒：首頁重要期限＋校曆 (跟智慧搜尋的相關期限同一份)
    load_deadlines=lambda: load_dates_for_assistant() if session.get("role") == "學生" else [],
))

# ②校務管理：統計儀表板、決策建議、CSV 匯出 (insights 套件)
insights.init_app(app, SimpleNamespace(
    load_applications=lambda: applications.load_applications(),
    load_scholarship_apps=lambda: scholarship_apply.load_applications(),
    load_issues=lambda: _issue_reports.all_reports(),
    load_student=_load_student_info,
))

# 資管科「專題審查申請系統」＋實習志願序、履歷上傳 (im_projects 套件，展示版)
import im_projects
from im_projects.demo_gateway import register_relay
if os.getenv("PORT", "8080" if __name__ == "__main__" else "") == "8080" and not os.getenv("MIDTERM_DEMO_DIR"):
    register_relay(app)


def _teacher_username(name):
    """指導老師姓名 (例「彭賓鈺」) → 老師帳號，用來發通知；資料庫沒有就找示範帳號"""
    names = (name, f"{name} 老師", f"{name}老師")
    rows = fetch_db_rows("SELECT username FROM users WHERE role = '老師' AND full_name IN (%s, %s, %s) LIMIT 1", names)
    if rows:
        return rows[0]["username"]
    return next((u["username"] for u in DEMO_USERS if u.get("role") == "老師" and u.get("full_name") in names), None)


def _project_teacher_names():
    rows = fetch_db_rows("SELECT full_name FROM users WHERE role='老師' AND is_active=1")
    if rows is None:
        rows = [u for u in DEMO_USERS if u.get("role") == "老師"]
    return {str(u["full_name"]).removesuffix("老師").strip() for u in rows}


im_projects.init_app(app, SimpleNamespace(
    department_students=lambda: _department_students(),
    load_student=_load_student_info,
    teacher_username=_teacher_username,
    class_student_ids=_get_class_student_ids,  # 實習志願：班導看自己導師班
    project_teacher_names=_project_teacher_names,
    upload_dir=os.getenv("PROJECT_UPLOAD_DIR", os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "project_uploads")),
))

# ③個人學習：學習指標、落點分析、二技升學建議 (learning 套件)；全校班級課表查詢與補課找時間 (timetable 套件)
import learning
import timetable

LEARNING_STUDENT_SQL = ("SELECT student_id, full_name, class_name, dept_id, grade_level, admission_year, gpa "
                        "FROM students WHERE {where} ORDER BY student_id")


def _learning_rows(where, params):
    rows = fetch_db_rows(LEARNING_STUDENT_SQL.format(where=where), params)
    return [{**r, "gpa": float(r["gpa"]) if r.get("gpa") is not None else None} for r in rows] if rows is not None else None


def _learning_student(student_id):
    rows = _learning_rows("student_id = %s", (student_id,))
    if rows:
        return rows[0]
    return next(({**s, "gpa": s.get("gpa")} for s in DEMO_STUDENTS if s["student_id"] == student_id), None)


def _learning_peers(class_name=None, dept_id=None, grade_level=None):
    """同班或同科同年級的學生 (排名用，只取學號與 GPA，不會回傳給前端)"""
    if class_name:
        rows = _learning_rows("class_name = %s", (class_name,))
        demo = [s for s in DEMO_STUDENTS if s.get("class_name") == class_name]
    else:
        rows = _learning_rows("dept_id = %s AND grade_level = %s", (dept_id, grade_level))
        demo = [s for s in DEMO_STUDENTS if s.get("dept_id") == dept_id and s.get("grade_level") == grade_level]
    return rows if rows is not None else [{**s, "gpa": s.get("gpa")} for s in demo]


def _credits_many(student_ids):
    ids = [str(x) for x in student_ids if x]
    if not ids:
        return {}
    rows = fetch_db_rows(f"SELECT student_id, course_id, semester, score, is_passed FROM student_credits "
                         f"WHERE student_id IN ({','.join(['%s'] * len(ids))}) ORDER BY semester ASC", tuple(ids))
    if rows is None:
        rows = [c for c in DEMO_STUDENT_CREDITS if c["student_id"] in ids]
    out = {}
    for r in rows:
        out.setdefault(r["student_id"], []).append({**r, "score": float(r["score"]) if r.get("score") is not None else None})
    return out


def _learning_attendance(student_id):
    records = student_attendance_records(student_id)
    return summarize_attendance(records, course_weekly_hours(), course_semester_hours(), current_attendance_semester())


def _learning_certs(student_id):
    from campus.certificates import submissions
    return [c for c in submissions() if c["student_id"] == student_id]


def _learning_records(student_id):
    from campus.records import load_records
    return load_records(student_id)


learning.init_app(app, SimpleNamespace(
    load_student=_learning_student,
    load_peers=_learning_peers,
    load_student_credits=load_student_credits,
    load_credits_many=_credits_many,
    load_course_map=load_course_map,
    graduation_audit=graduation_audit_for,
    graduation_threshold=GRADUATION_CREDIT_THRESHOLD,
    early_warning=compute_early_warning,
    attendance=_learning_attendance,
    load_certs=_learning_certs,
    load_records=_learning_records,
    team_for=im_projects.team_for_student,
))
interaction.register_deadline_source(learning.twotech_deadlines)
timetable.init_app(app)

# 功能對照表 /admin/feature-map (devmap 套件)：學生功能 → API → 程式碼行號 → XAMPP 資料表
import devmap

devmap.init_app(app, SimpleNamespace(fetch_db_rows=fetch_db_rows))

# 校慶跑馬燈與匿名祝福 (anniversary 套件)
import anniversary

anniversary.init_app(app, SimpleNamespace(
    fetch_db_rows=fetch_db_rows,
    db_execute=db_execute,
    write_audit_log=write_audit_log,
))

# Public sharing and deployment health
from public_portal import bp as public_portal_bp
app.register_blueprint(public_portal_bp)

from admin_core import bp as admin_core_bp
app.register_blueprint(admin_core_bp)

# ==========================================
# 14. 伺服器主入口
# ==========================================

def acquire_single_instance(port):
    """同一個 port 只准開一個網站。
    兩個視窗同時跑 app.py 時 (例如 VS Code 按了執行、終端機又打了一次)，Windows 會讓兩個都佔住 8080，
    還會各開一個 ngrok 搶同一個固定網址，ngrok 就對所有人回 400 (ERR_NGROK_6030)，QR code 全部打不開。
    用一個檔案鎖擋掉第二個：拿不到鎖就印出原因並結束。成功時回傳鎖的檔案物件，要一直留著不能關。"""
    data_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
    os.makedirs(data_dir, exist_ok=True)
    lock = open(os.path.join(data_dir, f".app_{port}.lock"), "a+")
    try:
        if os.name == "nt":
            import msvcrt
            lock.seek(0)
            msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            import fcntl
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        lock.close()
        return None
    return lock


def start_ngrok_tunnel(port):
    """自動開 ngrok 公開通道，並把網址寫進 PUBLIC_SITE_URL，讓「加入主畫面」等分享功能自動抓到最新公開網址。
    找不到 ngrok 執行檔、已經有人開著、或連不上時都安靜略過，絕不影響本機伺服器正常啟動。
    不想自動開可設定環境變數 DISABLE_AUTO_NGROK=1。"""
    if os.getenv("DISABLE_AUTO_NGROK") == "1":
        return
    import shutil
    if not shutil.which("ngrok"):
        print("ℹ️ 找不到 ngrok 執行檔，略過自動開公開網址 (可自行安裝後重開，或設定 PUBLIC_SITE_URL)")
        return

    import subprocess
    import urllib.request
    fixed_url = (os.getenv("PUBLIC_SITE_URL") or "").strip().rstrip("/")  # .env 裡的 ngrok 固定網址

    def fetch_tunnels():
        with urllib.request.urlopen("http://127.0.0.1:4040/api/tunnels", timeout=1) as resp:
            return json.loads(resp.read().decode("utf-8")).get("tunnels", [])

    def https_tunnel():
        """(公開網址, 轉到本機哪個 port)；ngrok 還沒好時回傳 (None, None)"""
        try:
            for t in fetch_tunnels():
                if t["public_url"].startswith("https://"):
                    addr = str(t.get("config", {}).get("addr", ""))
                    return t["public_url"], addr.rsplit(":", 1)[-1]
        except Exception:
            pass
        return None, None

    try:
        # ngrok 免費帳號同時間只能開一個連線，已經有人開著 (自己手動開、或其他視窗) 就不要再開一個，
        # 避免把既有的通道擠掉；用行程清單判斷比較可靠，ngrok 本機 API 不一定每台電腦都能連到
        result = subprocess.run(["tasklist", "/FI", "IMAGENAME eq ngrok.exe"], capture_output=True, text=True, timeout=5)
        already_running = "ngrok.exe" in result.stdout
    except Exception:
        already_running = False

    if not already_running:
        # 有設固定網址就指定它 (--url)，每次重開都是同一個網址，印出來的 QR code 不會失效
        cmd = ["ngrok", "http", str(port)] + (["--url", fixed_url] if fixed_url.startswith("https://") else [])
        try:
            subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        except Exception as e:
            print(f"⚠️ 自動開啟 ngrok 失敗（不影響本機伺服器）：{e}")
            print("🔒 公開狀態：未公開，手機只能在同一個 Wi-Fi 下掃 QR code")
            return

    for _ in range(15):  # ngrok 啟動需要一點時間，重試最多 15 秒
        url, fwd_port = https_tunnel()
        if url:
            break
        time.sleep(1)
    if not url:
        print("⚠️ ngrok 已啟動，但還沒抓到公開網址 (可自行查看 http://127.0.0.1:4040)")
        print("🔒 公開狀態：未確認")
        return
    os.environ["PUBLIC_SITE_URL"] = url
    if fwd_port and fwd_port != str(port):
        print(f"⚠️ 公開狀態：ngrok 轉到 port {fwd_port}，但網站開在 port {port}，QR code 打不開！"
              f"請用 PORT={fwd_port} 重開網站，或關掉 ngrok 讓網站自己開")
        return
    print(f"🌍 公開狀態：已公開 {url} → 本機 port {port}，手機用行動網路掃 QR code 也打得開")


if __name__ == "__main__":
    os.makedirs("static", exist_ok=True)
    os.makedirs("static/uploads", exist_ok=True)
    os.makedirs("static/forms", exist_ok=True)
    _banner_port = os.getenv("PORT", "8080")
    print("=" * 65)
    print("🚀 康寧大學資管科智慧校園服務平台" + ("（離線展示版：網址看上面那段）" if os.getenv("OFFLINE_DEMO") == "1" else ""))
    print(f"🌐 前台門戶入口:       http://127.0.0.1:{_banner_port}")
    print(f"🔑 統一登入頁面:       http://127.0.0.1:{_banner_port}/login")
    print(f"⚙️ 管理員後台控制台:   http://127.0.0.1:{_banner_port}/admin")
    print("=" * 65)

    # debug 模式的除錯頁可執行任意程式碼，只在本機開發時以 FLASK_DEBUG=1 開啟
    debug = os.getenv("FLASK_DEBUG") == "1"
    if debug:
        print("⚠️ FLASK_DEBUG=1：除錯模式已開啟，請勿在對外開放的伺服器使用")
    port = int(os.getenv("PORT") or 8080)  # 跟 ngrok 固定網址轉的 port 一致，QR code 才打得開
    # debug 模式下 Flask 重載器會把這支程式跑兩次，只在真正要監聽的那次開 ngrok，避免開出兩個通道
    if not debug or os.getenv("WERKZEUG_RUN_MAIN") == "true":
        _instance_lock = acquire_single_instance(port)
        if _instance_lock is None:
            print(f"⛔ port {port} 已經有一個 Smart UKN 在跑了，這個視窗不再重複開 (重複開會讓公開網址 QR code 全部變成 400)")
            print("   要重開請先關掉原本那個視窗；真的要同時開第二個，請改用 PORT=別的號碼")
            sys.exit(1)
        # 組員 pull 下來別人新增的資料表 / 共用資料 (db_migrations/) 自動補進自己的 MySQL，套用前先備份；設 DISABLE_DB_SYNC=1 可關掉
        if os.getenv("DISABLE_DB_SYNC") != "1":
            try:
                import db_sync
                db_sync.sync()
            except Exception as e:
                print(f"⚠️ 資料庫同步失敗（不影響網站啟動）：{e}")
        start_ngrok_tunnel(port)
    app.run(host=(os.getenv("HOST") or "0.0.0.0"), port=port, debug=debug)
