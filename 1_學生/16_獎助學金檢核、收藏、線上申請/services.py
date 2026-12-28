"""行政服務線上化：宿舍床位申請與進度、總務處報帳 / 成果報告檢查、獎助學金資格自我檢核、
申辦資料自評表、常用功能置頂設定。
"""
import json
import os
import re
from datetime import date, datetime, timedelta
from functools import wraps

from flask import Blueprint, request, session

from . import dorm_store
from .common import deps, error, ok, require, store, next_id, now_str, current_user, user_key, STAFF_ROLES

bp = Blueprint("campus_services", __name__)


# ---------- 常用功能置頂 ----------

DEFAULT_PINNED = ["calendar", "course-plan", "rules", "notices"]
STAFF_DEFAULT_PINNED = ["my-schedule", "notices", "graduation", "certs", "calendar"]  # 老師、教職員、管理員


def _prefs_db():
    """MySQL 的 user_preferences 有 pinned_features 欄位就存 MySQL (T10)；第一次使用時搬入 JSON 舊資料"""
    if deps.fetch_db_rows("SELECT pinned_features FROM user_preferences LIMIT 1") is None:
        return False
    flags = store.data.setdefault("migrated_to_mysql", {})
    if not flags.get("prefs"):
        with store.lock:
            for key, value in (store.data.get("prefs") or {}).items():
                if key.startswith("user:"):
                    names = [key[5:]]
                else:  # 學生用學號當鍵：找出這個學號的登入帳號
                    names = [r["username"] for r in deps.fetch_db_rows(
                        "SELECT username FROM users WHERE student_id = %s", (key,)) or []]
                for name in names:
                    deps.db_execute("INSERT INTO user_preferences (username, pinned_features) VALUES (%s, %s) "
                                    "ON DUPLICATE KEY UPDATE pinned_features = VALUES(pinned_features)",
                                    (name, ",".join(value.get("pinned") or [])))
            flags["prefs"] = True
            store.save()
    return True


def _json_prefs_key(username):
    """JSON 示範模式的鍵跟 user_key() 一致：學生用學號，其他身分用 "user:帳號"。"""
    user = next((u for u in (deps.users or []) if u["username"] == username), None)
    if user and user.get("role") == "學生" and user.get("student_id"):
        return user["student_id"]
    return f"user:{username}"


def get_pinned(username, role):
    """供網站與 LINE 常用功能共用：回傳某帳號的置頂清單 (DB 優先，JSON 示範模式退回)。"""
    default = STAFF_DEFAULT_PINNED if role in STAFF_ROLES else DEFAULT_PINNED
    if _prefs_db():
        rows = deps.fetch_db_rows("SELECT pinned_features FROM user_preferences WHERE username = %s", (username,)) or []
        saved = rows[0]["pinned_features"] if rows else None
        return saved.split(",") if saved else ([] if saved == "" else list(default))
    with store.lock:
        mine = store.section("prefs", dict).get(_json_prefs_key(username)) or {}
    return [str(p) for p in mine.get("pinned", [])] if "pinned" in mine else list(default)


def set_pinned(username, pinned):
    pinned = [str(p)[:40] for p in pinned or []][:12]
    if _prefs_db():
        deps.db_execute("INSERT INTO user_preferences (username, pinned_features) VALUES (%s, %s) "
                        "ON DUPLICATE KEY UPDATE pinned_features = VALUES(pinned_features)",
                        (username, ",".join(pinned)))
    else:
        with store.lock:
            all_prefs = store.section("prefs", dict)
            all_prefs.setdefault(_json_prefs_key(username), {})["pinned"] = pinned
            store.save()
    return pinned


@bp.route("/api/campus/prefs", methods=["GET", "PUT"])
@require()
def prefs():
    u = current_user()
    data = (request.get_json(silent=True) or {}) if request.method == "PUT" else {}
    if "session_tour_dismiss" in data:
        # 只存在登入 session，不寫資料庫：共用示範帳號有人暫時關掉導覽，不會害別人也再也看不到，
        # 登出 (session.clear()) 後這個設定就會消失，跟真正「看過/跳過」(tour_seen，永久) 是分開的兩件事
        session["tour_dismissed"] = bool(data["session_tour_dismiss"])
    session_dismissed = bool(session.get("tour_dismissed"))

    if _prefs_db():
        if request.method == "PUT":
            # 置頂與網站導覽分開存不會互相蓋掉：只更新有送來的欄位
            if "pinned" in data:
                set_pinned(u["username"], data.get("pinned", []))
            if "tour_seen" in data:
                deps.db_execute("INSERT INTO user_preferences (username, tour_seen) VALUES (%s, %s) "
                                "ON DUPLICATE KEY UPDATE tour_seen = VALUES(tour_seen)",
                                (u["username"], 1 if data["tour_seen"] else 0))
        rows = deps.fetch_db_rows("SELECT tour_seen FROM user_preferences WHERE username = %s", (u["username"],)) or []
        tour_seen = bool(rows[0]["tour_seen"]) if rows else False
        return ok(data={"pinned": get_pinned(u["username"], u["role"]),
                        "tour_seen": tour_seen, "session_tour_dismissed": session_dismissed})
    key = user_key()
    default = STAFF_DEFAULT_PINNED if u["role"] in STAFF_ROLES else DEFAULT_PINNED
    with store.lock:
        all_prefs = store.section("prefs", dict)
        mine = all_prefs.setdefault(key, {"pinned": list(default)})
        if request.method == "PUT":
            # 只更新有送來的欄位，置頂與網站導覽分開存不會互相蓋掉
            if "pinned" in data:
                pinned = data["pinned"] if isinstance(data["pinned"], list) else []
                mine["pinned"] = [str(p)[:40] for p in pinned][:12]
            if "tour_seen" in data:
                mine["tour_seen"] = bool(data["tour_seen"])
            store.save()
    # tour_seen：這個帳號是否看過 (或跳過) 網站導覽；新帳號第一次登入時為 False，前端會自動開始導覽
    return ok(data={**mine, "tour_seen": bool(mine.get("tour_seen")), "session_tour_dismissed": session_dismissed})


# ---------- 表單下載：隨時查詢 + 常用表單 ----------

MAX_FAVORITE_FORMS = 20
# 學生找表單常用的說法 (表單名稱裡沒有這些字)
FORM_KEYWORDS = {
    "course_withdraw_form": "棄選 退選 不想修 停修",
    "leave_application_form": "病假 事假 喪假 公假 心理假 生理假 缺課 曠課",
    "english_waiver_form": "英文 多益 托福 全民英檢 英檢 外語 免修 抵免",
    "graduation_audit_form": "畢業 學分 預審 審查 畢業門檻",
    "certificate_reward_form": "證照 比賽 競賽 獎金 獎勵 補助 乙級",
}


def _all_forms(include_hidden=False):
    """申辦流程有附表單的都列出來 (本站範本可線上填寫、下載 Word、看填寫範例)

    include_hidden=True：連其他處室 (不在申請與表單清單裡) 的也列，標 other_office，給搜尋用"""
    from applications.forms import FORMS, display_name, form_code_from_url, in_form_scope
    from .calendar_ext import load_checklists
    forms = []
    # 照 item_id (= 科網編號順序：實習 01–08 再專題 01–09)，0 號自行上傳放最後
    for c in sorted(load_checklists(), key=lambda c: (int(c.get("item_id") or 0) == 0, int(c.get("item_id") or 0))):
        url = c.get("form_download_url") or ""
        in_scope = in_form_scope(c)
        if not url or (not in_scope and not include_hidden):
            continue
        code = form_code_from_url(url) or url
        tpl = FORMS.get(code)
        files = im_form_files(c)
        # 資管科：「開啟 / 列印」直接開第一份的 PDF，不再停在科網文章頁 (code 照舊用原網址，常用表單星號不會掉)
        # 實習週記這類改連學校系統的不換，附件一樣列在下面
        open_url = files[0]["pdf"] if files and url.startswith(IM_ARTICLE_PREFIX) else url
        forms.append({
            "code": code,
            "title": display_name(tpl["title"] if tpl else c["business_name"]),
            "business_name": display_name(c["business_name"]),
            "office": c.get("category_name") or "",
            "office_location": c.get("office_location") or "",
            "deadline": c.get("deadline_week_info") or "",
            "checklist_id": c["item_id"],
            "keywords": FORM_KEYWORDS.get(code, ""),
            "url": open_url,
            "page_url": url if open_url != url else "",
            "word_url": f"{url}?download=doc" if tpl else "",
            "example_url": f"{url}?example=1" if tpl else "",
            "other_office": not in_scope,
            "files": files,
            "sign": _sign_info(c),
            "variants": _form_variants().get(display_name(c["business_name"]), []),
        })
    return forms


IM_ARTICLE_PREFIX = "https://im.ukn.edu.tw/p/405-1028-"
_IM_FILES_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "im_form_files.json")
_im_files_cache = {}


def im_form_files(item):
    """資管科科網表單的附件 (campus/im_form_files.json)：[{name, pdf, word, odt}]；不是資管科這 17 張回傳 []

    「開啟」連到科網文章頁還要再點一次才拿得到檔案，這裡直接給 PDF / Word / ODT 下載連結。
    用表單名稱 (去掉 01. 02.) 對應，所以「實習週記」改連實習系統後一樣找得到。"""
    if "資訊管理" not in str(item.get("category_name") or ""):
        return []
    from applications.forms import _im_key
    try:
        mtime = os.path.getmtime(_IM_FILES_PATH)
        if _im_files_cache.get("mtime") != mtime:
            with open(_IM_FILES_PATH, encoding="utf-8") as f:
                _im_files_cache.update(mtime=mtime, forms=json.load(f).get("forms") or {})
    except (OSError, ValueError):
        return []
    key = _im_key(item.get("business_name")).replace("書被", "書背")  # 科網把「書背」打成「書被」
    return list((_im_files_cache["forms"].get(key) or {}).get("files") or [])


# 12/24：科網公告附的分組版表單 (專題初審申請單 4 組、期中進度審查申請表 2 組)，見 campus/form_variants.json
_VARIANTS_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "form_variants.json")


def _form_variants():
    try:
        with open(_VARIANTS_FILE, encoding="utf-8") as f:
            return json.load(f).get("forms", {})
    except (OSError, ValueError):
        return {}


# 12/24：表單能不能線上簽核、要經過誰。
#   online：線上填寫送出 → 老師／行政人員逐關蓋電子章 (applications)；system：專題、實習表單在各自系統由老師審核；
#   None：格式說明、封面範本這類只供下載，不用簽核
def _sign_info(item):
    from applications.forms import online_mode, stages_for, template_for_item
    im = online_mode(item)
    if im and im["mode"] == "reference":
        return None
    if im and im["mode"] == "projects":
        return {"mode": "system", "label": f"{im['group']}系統", "task": im["label"],
                "tab": "tab-internship" if im["group"] == "實習" else "tab-projects",
                "signers": ["指導老師" if im["group"] == "專題" else "導師"]}
    _, tpl = template_for_item(item)
    # 關卡名稱只留「誰簽」：康寧實習指導老師核准 → 康寧實習指導老師、家長同意簽章 → 家長
    signers = [re.sub(r"(同意簽章|借出登記|評審結果|簽核|核備|核准|核定|存查|收件|回饋|確認|簽名|審核)$", "", s["name"]) or s["name"]
               for s in stages_for(tpl)[1:-1]]
    return {"mode": "online", "item_id": int(item["item_id"]), "signers": signers} if signers else None


# 【功能：表單下載】表單名稱、業務、處室、口語關鍵字裡找查詢字；三個字以上可錯一個字
def _form_matches(form, q):
    text = " ".join([str(form[k]) for k in ("title", "business_name", "office", "keywords")]
                    + [v["label"] for v in form.get("variants") or []]).lower()  # 分組名稱 (頻道經營…) 也找得到
    q = q.lower()
    # 三個字以上打錯一個字也找得到 (例如「畢業審查」找到畢業學分資格預審)；兩個字以內要完全符合
    chars = set(q)
    return q in text or (len(chars) >= 3 and sum(ch in text for ch in chars) >= len(chars) - 1)


def _favorite_forms(u):
    if not u:
        return []
    rows = deps.fetch_db_rows("SELECT favorite_forms FROM user_preferences WHERE username = %s", (u["username"],))
    if rows is not None:
        return [c for c in (rows[0]["favorite_forms"] or "").split(",") if c] if rows else []
    return list((store.data.get("favorite_forms") or {}).get(user_key(), []))


# 【功能：表單下載】列出全部表單，登入者的常用表單排最前面
@bp.route("/api/campus/forms", methods=["GET"])
def forms_list():
    """?q=關鍵字；登入後回傳自己的常用表單 (常用的排前面)"""
    q = request.args.get("q", "").strip()[:30]
    u = current_user()
    favorites = _favorite_forms(u)
    items = [{**f, "is_favorite": f["code"] in favorites} for f in _all_forms(include_hidden=True)
             if (_form_matches(f, q) if q else (not f["other_office"] or f["code"] in favorites))]
    # 12/17：其他處室的表單平常不列 (收藏過的除外)，搜尋時才找得到，排在本科之後
    # 非常用的照原本編號順序 (_all_forms 已依科網編號排好)，不依去掉編號後的名稱重排
    items.sort(key=lambda f: (not f["is_favorite"], favorites.index(f["code"]) if f["is_favorite"] else 0, f["other_office"]))
    return ok(data=items, favorites=favorites, logged_in=bool(u))


@bp.route("/api/campus/forms/favorites", methods=["PUT"])
@require()
def forms_favorites():
    """body：{"code": 表單代碼, "favorite": true/false}"""
    data = request.get_json(silent=True) or {}
    code = str(data.get("code") or "")
    if code not in {f["code"] for f in _all_forms(include_hidden=True)}:
        return error("找不到這張表單")
    u = current_user()
    favorites = [c for c in _favorite_forms(u) if c != code]
    if data.get("favorite"):
        if len(favorites) >= MAX_FAVORITE_FORMS:
            return error(f"常用表單最多 {MAX_FAVORITE_FORMS} 張，請先移除幾張")
        favorites.append(code)
    saved = None
    try:
        saved = deps.db_execute("INSERT INTO user_preferences (username, favorite_forms) VALUES (%s, %s) "
                                "ON DUPLICATE KEY UPDATE favorite_forms = VALUES(favorite_forms)",
                                (u["username"], ",".join(favorites)))
    except Exception:
        saved = None  # 舊資料庫沒有 favorite_forms 欄位 (未重跑 init_db.py)：改存 JSON
    if saved is None:
        with store.lock:
            store.section("favorite_forms", dict)[user_key()] = favorites
            store.save()
    return ok(message="已加入常用表單" if data.get("favorite") else "已從常用表單移除", favorites=favorites)


# ---------- 申辦資料自評表 (準備好的文件打勾) ----------

@bp.route("/api/campus/checklist-docs", methods=["GET", "POST"])
@require()
def checklist_docs():
    key = user_key()
    with store.lock:
        all_docs = store.section("checklist_docs", dict)
        mine = all_docs.setdefault(key, {})
        if request.method == "POST":
            data = request.get_json(silent=True) or {}
            try:
                item = str(int(data.get("item_id", 0)))
                idx = int(data.get("doc_index", -1))
            except (TypeError, ValueError):
                return error("item_id 或 doc_index 格式錯誤")
            if idx < 0:
                return error("doc_index 錯誤")
            done = set(mine.get(item, []))
            if data.get("done"):
                done.add(idx)
            else:
                done.discard(idx)
            mine[item] = sorted(done)
            store.save()
    return ok(data=mine)


# ---------- 宿舍床位申請 ----------

DORM_STAGES = ["已送件", "資格審查", "床位排序", "床位分配", "繳交住宿費", "完成入住"]
DORM_NEXT_ACTION = {
    0: "等待宿舍服務台審查資料（約 3 個工作天）",
    1: "資格審查中，若需補件會通知你",
    2: "依通勤距離與身分排序中，結果將在截止後一週公告",
    3: "已分配床位，請確認床號後繳費",
    4: "請於期限內到出納組或線上繳交住宿費",
    5: "已完成，入住當天請攜帶學生證到宿舍服務台報到",
}


def can_manage_dorm(user):
    """只有資料庫裡真的查到這個帳號、且角色不符時才否決；查無此帳號 (例如 dorm_demo 這類示範
    帳號沒有寫進 MySQL users 表) 就相信登入當下 session 已經確認過的角色/旗標，不要連帶判定沒有權限"""
    if user.get("role") in ("管理員", "系統管理員"): return True
    if user.get("role") == "住宿管理員":
        rows = deps.fetch_db_rows("SELECT role FROM users WHERE username=%s", (user.get("username"),))
        return rows[0]["role"] == "住宿管理員" if rows else True
    if user.get("role") not in ("教職員", "行政人員"): return False
    rows = deps.fetch_db_rows("SELECT role, can_manage_dorm FROM users WHERE username=%s", (user.get("username"),))
    if rows:
        return bool(rows[0].get("role") in ("教職員", "行政人員") and rows[0].get("can_manage_dorm"))
    return bool(user.get("can_manage_dorm"))


def dorm_manager_required(fn):
    @wraps(fn)
    def wrapped(*args, **kwargs):
        if not can_manage_dorm(current_user()):
            return error("此帳號沒有宿舍管理權限", 403)
        return fn(*args, **kwargs)
    return wrapped


def dorm_apps():
    return dorm_store.all_applications()


# 宿舍床位總表 (示範資料)：分配床位時行政人員用點的，不用自己手key床號
DORM_ROOMS = [
    {"room": "S305", "room_type": "四人房", "beds": 4},
    {"room": "S306", "room_type": "四人房", "beds": 4},
    {"room": "S307", "room_type": "六人房", "beds": 6},
    {"room": "S308", "room_type": "六人房", "beds": 6},
    {"room": "S405", "room_type": "四人房", "beds": 4},
    {"room": "S406", "room_type": "四人房", "beds": 4},
    {"room": "S407", "room_type": "六人房", "beds": 6},
    {"room": "S408", "room_type": "六人房", "beds": 6},
]


def dorm_bed_catalog():
    """全部床位代碼，附上目前是不是已經被「進行中」或「已完成」的申請占用"""
    occupied = {a["bed"]: {"student_name": a["student_name"], "student_id": a["student_id"]}
                for a in dorm_apps() if a.get("bed") and a["status"] in ("進行中", "已完成")}
    beds = []
    for r in DORM_ROOMS:
        for i in range(1, r["beds"] + 1):
            code = f"{r['room']}-{i}"
            beds.append({"bed": code, "room": r["room"], "room_type": r["room_type"],
                         "occupied": code in occupied, "occupied_by": occupied.get(code)})
    return beds


@bp.route("/api/campus/dorm/beds", methods=["GET"])
@require("管理員", "行政人員", "住宿管理員")
@dorm_manager_required
def dorm_beds():
    return ok(data=dorm_bed_catalog())


@bp.route("/api/campus/dorm/mine", methods=["GET"])
@require("學生", "家長")
def dorm_mine():
    key = current_user()["student_id"]
    apps = [a for a in dorm_apps() if a["student_id"] == key]
    apps.sort(key=lambda a: a["created_at"], reverse=True)
    return ok(data=[{**a, "stages": DORM_STAGES, "next_action": DORM_NEXT_ACTION.get(a["stage"], "") if a["status"] == "進行中" else a.get("note", "")}
                    for a in apps])


@bp.route("/api/campus/dorm/apply", methods=["POST"])
@require("學生")
def dorm_apply():
    u = current_user()
    data = request.get_json(silent=True) or {}
    semester = str(data.get("semester", "")).strip() or "115-2"
    if len(semester) > 20:
        return error("學期名稱最多 20 字")
    room_type = data.get("room_type") if data.get("room_type") in ("四人房", "六人房", "不限") else None
    try:
        commute = int(data.get("commute_minutes", 0))
    except (TypeError, ValueError):
        commute = 0
    missing = [label for label, v in (("房型", room_type), ("通勤時間", 0 < commute <= 1440), ("緊急聯絡人電話", data.get("emergency_phone")))
               if not v]
    emergency_phone = str(data.get("emergency_phone") or "").strip()
    if len(emergency_phone) > 20:
        return error("緊急聯絡電話最多 20 字")
    if emergency_phone and (not re.fullmatch(r"[0-9+\-\s()#]+", emergency_phone)
                            or len(re.sub(r"\D", "", emergency_phone)) < 7):
        return error("緊急聯絡電話只能填數字（可含 - 或空白），至少 7 碼")
    if missing:
        return error(f"還沒填：{'、'.join(missing)}")
    with store.lock:
        apps = dorm_apps()
        if any(a["student_id"] == u["student_id"] and a["semester"] == semester and a["status"] != "已取消" for a in apps):
            return error(f"{semester} 學期已經申請過了", 409)
        item = {"student_id": u["student_id"], "student_name": u["full_name"], "semester": semester,
                "room_type": room_type, "commute_minutes": commute, "special_needs": str(data.get("special_needs", ""))[:200],
                "emergency_phone": str(data.get("emergency_phone", ""))[:20], "stage": 0, "status": "進行中",
                "bed": "", "note": "", "history": [{"stage": 0, "at": now_str(), "note": "線上送件"}], "created_at": now_str()}
        try:
            item = dorm_store.insert(item)
        except ValueError as exc:
            return error(str(exc), 409)
    deps.write_audit_log("dorm_applications", item["id"], "新增", after={"student_id": item["student_id"], "semester": semester, "stage": 0})
    return ok(message="已送出宿舍申請，可隨時回來查看進度", data=item)


@bp.route("/api/campus/dorm/applications", methods=["GET"])
@require("管理員", "行政人員", "住宿管理員")
@dorm_manager_required
def dorm_all():
    return ok(data=sorted(dorm_apps(), key=lambda a: (-a["commute_minutes"], a["created_at"])), stages=DORM_STAGES)


@bp.route("/api/campus/dorm/applications/<int:app_id>", methods=["POST"])
@require("管理員", "行政人員", "住宿管理員")
@dorm_manager_required
def dorm_update(app_id):
    data = request.get_json(silent=True) or {}
    if data.get("action") not in ("advance", "reject"):
        return error("請選擇推進或不通過")
    if data.get("action") == "reject" and not str(data.get("note") or "").strip():
        return error("不通過請填寫原因")
    with store.lock:
        a = next((x for x in dorm_apps() if x["id"] == app_id), None)
        if not a:
            return error("找不到申請", 404)
        if a["status"] != "進行中":
            return error("此申請已結案，無法重複審核", 409)
        previous_stage = a["stage"]
        if data["action"] == "advance" and previous_stage >= 2 and not (str(data.get("bed") or "").strip() or a.get("bed")):
            return error("分配床位前請填寫床號")
        snap = lambda: {"name": a.get("student_name"), "student_id": a.get("student_id"), "status": a.get("status"),
                        "stage": DORM_STAGES[a["stage"]] if isinstance(a.get("stage"), int) and a["stage"] < len(DORM_STAGES) else a.get("stage"),
                        "bed": a.get("bed")}
        before = snap()
        if data.get("action") == "reject":
            a["status"], a["note"] = "未通過", str(data.get("note", ""))[:200]
        else:
            a["stage"] = min(len(DORM_STAGES) - 1, a["stage"] + 1)
            if data.get("bed"):
                a["bed"] = str(data["bed"])[:20]
            if a["stage"] == len(DORM_STAGES) - 1:
                a["status"] = "已完成"
        a["history"].append({"stage": a["stage"], "at": now_str(), "note": str(data.get("note", ""))[:200],
                             "status": a["status"], "reviewed_by": current_user()["username"]})
        if not dorm_store.save_review(a, previous_stage):
            return error("資料已由其他人處理，請重新載入", 409)
    deps.write_audit_log("dorm_applications", app_id, "修改", before=before, after={**snap(), "note": str(data.get("note", ""))[:200]})
    return ok(data=a)


# ---------- 宿舍外宿／晚歸請假 (12/24 官網學生專區)：住宿生自己線上請，宿舍管理員審核，家長看得到子女的紀錄 ----------
# 跟「線上請假」(缺曠課) 分開：這裡只管宿舍門禁與晚點名，不影響課堂出缺席

DORM_LEAVE_KINDS = ("外宿", "晚歸")
# 門禁依官網《宿舍門禁與外出請假》(campus/official_rules.py 第 25 筆)：專一至專三週一至週四 19:40，
# 其他年級與週五至週日 22:00，每天 06:00 開門
DORM_CURFEW_TEXT = "專一至專三週一至週四 19:40、其他年級與週五至週日 22:00 (06:00 開門)"
DORM_OPEN = "06:00"
# 當天臨時請假的截止時間官網兩處寫法不同 (常見問答 16:00、宿舍規定 18:00)，程式不擋，畫面提醒以宿舍公告為準
DORM_SAME_DAY_NOTE = "當天臨時請假請盡早送出：官網常見問答寫當日 16:00 前、宿舍規定寫 18:00 前，以宿舍公告為準"
DORM_LEAVE_AHEAD_DAYS = 30   # 最多提前幾天請
DORM_LEAVE_MAX_NIGHTS = 14   # 一次外宿最多幾晚
DORM_LEAVE_ACTIVE = ("待審核", "已核准")


def _demo_dorm_leaves():
    """示範資料：王小明 (student1) 上週一筆已核准的晚歸，家長帳號 parent1 也看得到"""
    day = (date.today() - timedelta(days=5)).isoformat()
    return [{"id": 1, "student_id": "S112001", "student_name": "王小明", "kind": "晚歸", "date": day, "return_date": day,
             "return_time": "22:40", "curfew": "22:00", "destination": "臺北市大安區 (家教打工)", "reason": "家教課結束較晚",
             "phone": "0912-345-678", "status": "已核准", "review_note": "回宿舍請到服務台登記", "reviewed_by": "宿舍管理示範員",
             "reviewed_at": day + " 18:20:00", "created_at": day + " 12:05:00"}]


GRADE_DIGITS = {"一": 1, "二": 2, "三": 3, "四": 4, "五": 5}


def class_grade(class_name):
    """班級名稱裡的年級 (例「資管五忠」→ 5)；看不出來回傳 None"""
    m = re.search(r"([一二三四五])[忠孝仁愛信義和平甲乙丙丁]", str(class_name or ""))
    return GRADE_DIGITS.get(m.group(1)) if m else None


def dorm_curfew(class_name, day):
    grade = class_grade(class_name)
    return "19:40" if day.weekday() <= 3 and grade is not None and grade <= 3 else "22:00"


def dorm_leaves():
    return store.section("dorm_leaves", _demo_dorm_leaves)


def _parent_targets(student_id):
    rows = deps.fetch_db_rows("SELECT username FROM users WHERE role='家長' AND student_id=%s", (student_id,)) or []
    return [{"user": f"user:{r['username']}"} for r in rows if r.get("username")]


def _notify_dorm_leave(item, title, body):
    try:
        import interaction
        interaction.push([interaction.student_target(item["student_id"]), *_parent_targets(item["student_id"])],
                         "application", title, body, {"tab": "tab-services"}, f"dorm-leave:{item['id']}")
    except Exception:
        pass


def _parse_day(value):
    try:
        return datetime.strptime(str(value or "").strip(), "%Y-%m-%d").date()
    except ValueError:
        return None


def check_dorm_leave(data, today=None, class_name=""):
    """回傳 (整理好的欄位, 錯誤訊息)"""
    today = today or date.today()
    kind = data.get("kind")
    if kind not in DORM_LEAVE_KINDS:
        return None, "請選擇外宿或晚歸"
    day = _parse_day(data.get("date"))
    if not day:
        return None, "請選擇日期"
    if day < today:
        return None, "不能請已經過去的日期"
    if day > today + timedelta(days=DORM_LEAVE_AHEAD_DAYS):
        return None, f"最多只能提前 {DORM_LEAVE_AHEAD_DAYS} 天申請"
    destination = str(data.get("destination") or "").strip()
    reason = str(data.get("reason") or "").strip()
    phone = str(data.get("phone") or "").strip()
    missing = [label for label, v in (("去處", destination), ("原因", reason), ("聯絡電話", phone)) if not v]
    if missing:
        return None, f"還沒填：{'、'.join(missing)}"
    if len(destination) > 50 or len(reason) > 200:
        return None, "去處最多 50 字、原因最多 200 字"
    if len(phone) > 20 or not re.fullmatch(r"[0-9+\-\s()#]+", phone) or len(re.sub(r"\D", "", phone)) < 7:
        return None, "聯絡電話只能填數字（可含 - 或空白），至少 7 碼"
    fields = {"kind": kind, "date": day.isoformat(), "destination": destination, "reason": reason, "phone": phone}
    if kind == "外宿":
        back = _parse_day(data.get("return_date"))
        if not back or back <= day:
            return None, "外宿請選「回宿舍日期」，要晚於外宿日期"
        if (back - day).days > DORM_LEAVE_MAX_NIGHTS:
            return None, f"一次外宿最多 {DORM_LEAVE_MAX_NIGHTS} 晚，更久請洽宿舍辦理"
        fields.update(return_date=back.isoformat(), return_time="")
    else:
        t = str(data.get("return_time") or "").strip()
        if not re.fullmatch(r"([01]\d|2[0-3]):[0-5]\d", t):
            return None, "請填預計回宿舍時間 (例 23:30)"
        curfew = dorm_curfew(class_name, day)
        if DORM_OPEN <= t <= curfew:
            return None, f"你這天的門禁是 {curfew}，這個時間之前回來不用請晚歸"
        fields.update(return_date=day.isoformat(), return_time=t, curfew=curfew)
    return fields, None


def _overlaps(a, fields):
    """外宿是「date 晚上到 return_date」，晚歸是當天；同一晚已經請過就不能重複"""
    a_end = a["return_date"] if a["kind"] == "外宿" else a["date"]
    f_end = fields["return_date"] if fields["kind"] == "外宿" else fields["date"]
    a_last = (date.fromisoformat(a_end) - timedelta(days=1)).isoformat() if a["kind"] == "外宿" else a_end
    f_last = (date.fromisoformat(f_end) - timedelta(days=1)).isoformat() if fields["kind"] == "外宿" else f_end
    return a["date"] <= f_last and fields["date"] <= a_last


@bp.route("/api/campus/dorm/leaves/mine", methods=["GET"])
@require("學生", "家長")
def dorm_leaves_mine():
    sid = current_user()["student_id"]
    rows = sorted((a for a in dorm_leaves() if a["student_id"] == sid), key=lambda a: (a["date"], a["id"]), reverse=True)
    return ok(data=rows, curfew=DORM_CURFEW_TEXT, same_day_note=DORM_SAME_DAY_NOTE,
              ahead_days=DORM_LEAVE_AHEAD_DAYS, max_nights=DORM_LEAVE_MAX_NIGHTS)


@bp.route("/api/campus/dorm/leaves", methods=["POST"])
@require("學生")
def dorm_leave_apply():
    u = current_user()
    fields, err = check_dorm_leave(request.get_json(silent=True) or {}, class_name=u.get("class_name", ""))
    if err:
        return error(err)
    with store.lock:
        items = dorm_leaves()
        clash = next((a for a in items if a["student_id"] == u["student_id"] and a["status"] in DORM_LEAVE_ACTIVE
                      and _overlaps(a, fields)), None)
        if clash:
            return error(f"{clash['date']} 已經有一筆{clash['kind']}申請 ({clash['status']})，不用重複請", 409)
        item = {"id": next_id(items), "student_id": u["student_id"], "student_name": u["full_name"], **fields,
                "status": "待審核", "review_note": "", "reviewed_by": "", "reviewed_at": "", "created_at": now_str()}
        items.append(item)
        store.save()
    deps.write_audit_log("dorm_leaves", item["id"], "新增", after={"student_id": item["student_id"], "kind": item["kind"], "date": item["date"]})
    _notify_dorm_leave(item, f"宿舍{item['kind']}申請已送出", f"{item['date']}，等宿舍管理員審核")
    return ok(message=f"已送出{item['kind']}申請，宿舍管理員審核後會通知你和家長", data=item)


@bp.route("/api/campus/dorm/leaves/<int:leave_id>/cancel", methods=["POST"])
@require("學生")
def dorm_leave_cancel(leave_id):
    sid = current_user()["student_id"]
    with store.lock:
        item = next((a for a in dorm_leaves() if a["id"] == leave_id and a["student_id"] == sid), None)
        if not item:
            return error("找不到這筆申請", 404)
        if item["status"] not in DORM_LEAVE_ACTIVE or item["date"] < date.today().isoformat():
            return error("這筆申請已結案或日期已過，不能取消", 409)
        item["status"] = "已取消"
        store.save()
    deps.write_audit_log("dorm_leaves", leave_id, "修改", after={"status": "已取消"})
    return ok(message="已取消", data=item)


@bp.route("/api/campus/dorm/leaves", methods=["GET"])
@require("管理員", "行政人員", "住宿管理員")
@dorm_manager_required
def dorm_leaves_all():
    rows = sorted(dorm_leaves(), key=lambda a: (a["status"] != "待審核", a["date"], a["id"]))
    return ok(data=rows, curfew=DORM_CURFEW_TEXT)


@bp.route("/api/campus/dorm/leaves/<int:leave_id>/review", methods=["POST"])
@require("管理員", "行政人員", "住宿管理員")
@dorm_manager_required
def dorm_leave_review(leave_id):
    data = request.get_json(silent=True) or {}
    action = data.get("action")
    note = str(data.get("note") or "").strip()[:200]
    if action not in ("approve", "reject"):
        return error("請選擇核准或不核准")
    if action == "reject" and not note:
        return error("不核准請填寫原因")
    with store.lock:
        item = next((a for a in dorm_leaves() if a["id"] == leave_id), None)
        if not item:
            return error("找不到這筆申請", 404)
        if item["status"] != "待審核":
            return error("這筆申請已處理過了，請重新整理", 409)
        before = {"status": item["status"]}
        item.update(status="已核准" if action == "approve" else "未核准", review_note=note,
                    reviewed_by=current_user()["full_name"], reviewed_at=now_str())
        store.save()
    deps.write_audit_log("dorm_leaves", leave_id, "修改", before=before, after={"status": item["status"], "review_note": note})
    _notify_dorm_leave(item, f"宿舍{item['kind']}申請{item['status']}", f"{item['date']}" + (f"：{note}" if note else ""))
    return ok(data=item)


# ---------- 總務處：報帳與成果報告 ----------

# 學生負責的社團 / 計畫 (示範)：報帳截止日與應繳成果報告次數
DEMO_PROJECTS = [
    {"project_id": "P01", "owner": "S112001", "name": "資管科學會 115-1 迎新活動", "budget": 15000,
     "reimburse_deadline": "2026-10-30", "reports_required": 2},
    {"project_id": "P02", "owner": "S112001", "name": "程式設計讀書會 (教學卓越補助)", "budget": 6000,
     "reimburse_deadline": "2026-12-15", "reports_required": 4},
    {"project_id": "P03", "owner": "S112002", "name": "熱舞社 校慶表演", "budget": 8000,
     "reimburse_deadline": "2026-11-20", "reports_required": 1},
]

FORM_FIELDS = {
    "報帳": [("activity", "活動名稱"), ("amount", "報帳金額"), ("invoice_count", "發票 / 收據張數"),
            ("invoice_date", "最早一張發票日期"), ("payee", "受款人 (帳戶戶名)"), ("attachments", "發票照片或掃描檔")],
    "成果報告": [("activity", "活動名稱"), ("held_date", "活動日期"), ("participants", "參加人數"),
               ("summary", "活動成果摘要 (100 字以上)"), ("attachments", "活動照片 (至少 2 張)")],
}
INVOICE_MAX_DAYS = 60  # 發票開立後多久內要報帳 (依總務處規定調整)


def affairs_submissions():
    return store.section("affairs_submissions", list)


def check_form(kind, fields, project):
    missing, warnings = [], []
    for key, label in FORM_FIELDS[kind]:
        v = fields.get(key)
        if v in (None, "", 0, []):
            missing.append(label)
    if kind == "成果報告" and len(str(fields.get("summary", ""))) < 100 and fields.get("summary"):
        missing.append("活動成果摘要還不到 100 字")
    if kind == "成果報告" and isinstance(fields.get("attachments"), int) and 0 < fields["attachments"] < 2:
        missing.append("活動照片至少 2 張")
    if kind == "報帳":
        try:
            amount = float(fields.get("amount") or 0)
            spent = sum(float(s["fields"].get("amount") or 0) for s in affairs_submissions()
                        if s["project_id"] == project["project_id"] and s["kind"] == "報帳" and s["status"] != "退件")
            if amount + spent > project["budget"]:
                warnings.append(f"累計報帳 {amount + spent:.0f} 元超過核定經費 {project['budget']} 元")
        except ValueError:
            missing.append("報帳金額格式錯誤")
        if fields.get("invoice_date"):
            try:
                days = (date.today() - datetime.strptime(fields["invoice_date"], "%Y-%m-%d").date()).days
                if days > INVOICE_MAX_DAYS:
                    warnings.append(f"發票已開立 {days} 天，超過 {INVOICE_MAX_DAYS} 天可能無法核銷")
            except ValueError:
                missing.append("發票日期格式錯誤")
        left = (datetime.strptime(project["reimburse_deadline"], "%Y-%m-%d").date() - date.today()).days
        if left < 0:
            warnings.append("已超過報帳截止日，請先洽總務處")
    return missing, warnings


def project_status(p):
    subs = [s for s in affairs_submissions() if s["project_id"] == p["project_id"]]
    reports = sum(1 for s in subs if s["kind"] == "成果報告" and s["status"] != "退件")
    spent = sum(float(s["fields"].get("amount") or 0) for s in subs if s["kind"] == "報帳" and s["status"] != "退件")
    left = (datetime.strptime(p["reimburse_deadline"], "%Y-%m-%d").date() - date.today()).days
    return {**p, "days_left": left, "reports_submitted": reports, "reports_met": reports >= p["reports_required"],
            "spent": spent, "submissions": sorted(subs, key=lambda s: s["created_at"], reverse=True)}


@bp.route("/api/campus/affairs/mine", methods=["GET"])
@require("學生")
def affairs_mine():
    sid = current_user()["student_id"]
    return ok(projects=[project_status(p) for p in DEMO_PROJECTS if p["owner"] == sid],
              fields={k: [{"key": a, "label": b} for a, b in v] for k, v in FORM_FIELDS.items()},
              invoice_max_days=INVOICE_MAX_DAYS)


@bp.route("/api/campus/affairs/check", methods=["POST"])
@require("學生")
def affairs_check():
    data = request.get_json(silent=True) or {}
    kind = data.get("kind")
    if not isinstance(kind, str):
        return error("請選擇計畫與表單類型")
    project = next((p for p in DEMO_PROJECTS if p["project_id"] == data.get("project_id")
                    and p["owner"] == current_user()["student_id"]), None)
    if kind not in FORM_FIELDS or not project:
        return error("請選擇計畫與表單類型")
    missing, warnings = check_form(kind, data.get("fields") or {}, project)
    return ok(complete=not missing, missing=missing, warnings=warnings)


@bp.route("/api/campus/affairs/submit", methods=["POST"])
@require("學生")
def affairs_submit():
    u = current_user()
    form = request.form
    kind = form.get("kind")
    project = next((p for p in DEMO_PROJECTS if p["project_id"] == form.get("project_id") and p["owner"] == u["student_id"]), None)
    if kind not in FORM_FIELDS or not project:
        return error("請選擇計畫與表單類型")
    saved = []
    for f in request.files.getlist("files")[:10]:
        if f and f.filename:
            url, original, ftype = deps.save_uploaded_file(f, prefix=f"affairs_{u['student_id']}")
            if not url:
                return error(f"檔案格式不支援：{f.filename}")
            saved.append({"url": url, "name": original, "type": ftype})
    fields = {key: form.get(key, "").strip() for key, _ in FORM_FIELDS[kind] if key != "attachments"}
    fields["attachments"] = len(saved)
    missing, warnings = check_form(kind, fields, project)
    if missing:
        return error(f"資料還沒填完整：{'、'.join(missing)}")
    with store.lock:
        subs = affairs_submissions()
        item = {"id": next_id(subs), "project_id": project["project_id"], "kind": kind, "fields": fields, "files": saved,
                "warnings": warnings, "status": "總務處審核中", "submitted_by": u["full_name"], "created_at": now_str()}
        subs.append(item)
        store.save()
    return ok(message=f"{kind}已線上送出", data=item)


# ---------- 獎助學金資格自我檢核 ----------

# 示範資料：請依學務處課外活動組實際公告修改。category 僅供前台分類篩選：校內／市府／就業／升學／出國。
# 市府／就業／升學／出國四筆為政府既有計畫的示範條目，金額與期限請以各主辦機關最新公告為準，
# 本系統不提供線上申請連結，僅作為「有這個管道」的提醒，實際申請請洽對應單位或研發處實習就業組。
SCHOLARSHIPS = [
    # 條件都符合時「前往申請」要去哪：internal_id = 本系統可線上上傳文件申請 (對應 /api/scholarships/<id>/apply)；
    # apply_url = 校外或校方系統的申請 / 公告頁
    {"id": "SCH01", "internal_id": 1, "prepare": ["上學期成績單", "獎學金申請表"], "name": "學業成績優良獎學金", "category": "校內", "amount": "第 1 名 3,000 元為上限", "deadline": "2027-03-26", "office": "學務處課外活動組",
     # 12/27 照官網原文 (學業成績優良獎學金獎勵作業要點)；跟資格比對 (db_migrations/0054) 同一套
     "criteria": [{"id": "rank", "text": "班上學業平均前 3～5 名（依班級人數），排名請以學校公告為準"},
                  {"id": "conduct", "text": "學年上、下學期操行平均 80 分以上", "auto": "year_conduct_80"},
                  {"id": "pass", "text": "學年所修科目全部及格", "auto": "year_all_pass"}]},
    {"id": "SCH02", "apply_url": "https://ec2.ukn.edu.tw/WebRemit/login.aspx", "apply_label": "學雜費減免暨弱勢助學金申請系統", "prepare": ["家庭年所得證明 (國稅局所得清單)", "戶口名簿影本", "上學期成績單", "獎學金申請表"], "name": "清寒助學金", "category": "校內", "amount": "10,000 元", "deadline": "2027-03-26", "office": "學務處課外活動組",
     "criteria": [{"id": "income", "text": "家庭年所得 70 萬元以下"},
                  {"id": "avg", "text": "前一學期學業平均 60 分以上", "auto": "avg_60"},
                  {"id": "other", "text": "本學期未領取其他政府助學金"}]},
    {"id": "SCH03", "apply_url": "https://oes3.ukn.edu.tw/~license/", "apply_label": "學生證照上傳管理系統", "prepare": ["證照影本 (正反面)", "郵局存摺封面影本", "獎勵金申請表"], "name": "專業證照獎勵金", "category": "校內", "amount": "3,000 – 10,000 元", "deadline": "2027-03-19", "office": "研發處實習就業組",
     "criteria": [{"id": "cert", "text": "在學期間取得乙級以上技術士或國際認證", "auto": "has_cert"},
                  {"id": "first", "text": "同一張證照未曾申請過獎勵"}]},
    {"id": "SCH04", "apply_url": "https://sa.ukn.edu.tw/p/412-1003-4377.php?Lang=zh-tw", "apply_label": "學務處獎助學金公告 (申請表與期限)", "prepare": ["本學期課表 (排可工讀時段)", "工讀申請表"], "name": "工讀助學金", "category": "校內", "amount": "時薪 190 元", "deadline": "2027-03-12", "office": "學務處課外活動組",
     "criteria": [{"id": "time", "text": "每週可排 4 小時以上工讀時段"},
                  {"id": "avg", "text": "前一學期沒有不及格科目", "auto": "no_warning"}]},
    {"id": "SCH05", "apply_url": "https://sa.ukn.edu.tw/p/412-1003-4377.php?Lang=zh-tw", "apply_label": "學務處獎助學金公告 (課外活動組協助送件)", "prepare": ["戶口名簿影本 (設籍臺北市證明)", "低收／中低收入戶證明", "在學證明"], "name": "臺北市希望助學金", "category": "市府", "amount": "依核定金額發給（參考金額，依公告為準）", "deadline": "2027-03-30", "office": "臺北市政府社會局（可洽學務處課外活動組協助）",
     "criteria": [{"id": "residence", "text": "學生本人或監護人設籍臺北市"},
                  {"id": "need", "text": "符合低收入戶、中低收入戶或特殊境遇家庭等經濟弱勢資格", "identity": ["低收入戶", "中低收入戶"]},
                  {"id": "enrolled", "text": "現為在學學生，無休學"}]},
    {"id": "SCH06", "apply_url": "https://special.taiwanjobs.gov.tw/internet/2025/YNGSRH/index.html", "apply_label": "勞動部青年就業方案專區", "prepare": ["畢業證書影本", "勞保投保證明", "就業服務機構媒合紀錄"], "name": "勞動部青年就業讚計畫", "category": "就業", "amount": "依穩定就業情形核發獎勵金（依公告為準）", "deadline": "2027-05-10", "office": "勞動部勞動力發展署（可洽研發處實習就業組）",
     "criteria": [{"id": "grad", "text": "應屆畢業或畢業未滿 1 年"},
                  {"id": "match", "text": "經公立就業服務機構媒合並受僱"},
                  {"id": "stay", "text": "於同一雇主連續在職達規定月數"}]},
    {"id": "SCH07", "apply_url": "https://www.yda.gov.tw/", "apply_label": "教育部青年發展署", "prepare": ["畢業證書或在學證明", "體驗學習計畫書"], "name": "青年教育與就業儲蓄帳戶方案", "category": "升學", "amount": "每月定額存款＋政府相對提撥（依公告為準）", "deadline": "2027-06-10", "office": "教育部青年發展署",
     "criteria": [{"id": "age", "text": "高中職畢業或在學應屆畢業，15–20 歲"},
                  {"id": "plan", "text": "規劃以體驗學習銜接未來升學或就業方向"}]},
    {"id": "SCH08", "internal_id": 9, "prepare": ["歷年成績單", "外語能力證明", "研修計畫書", "系所推薦函"], "name": "教育部學海飛颺獎學金（海外研修）", "category": "出國", "amount": "依研修期間核給（參考金額，依公告為準）", "deadline": "2027-02-23", "office": "教育部國際及兩岸教育司（可洽研發處國際交流窗口）",
     "criteria": [{"id": "grade", "text": "大二以上在學學生，學業成績達一定標準"},
                  {"id": "school", "text": "已取得國外姊妹校或合作學校研修名額"},
                  {"id": "plan", "text": "完成研修計畫書並經系所推薦"}]},
    # 12/24 示範：長期受理 (deadline None)，身分別條件系統自動判斷；條件都符合可在本系統線上送件 (internal_name 對到 scholarships 表)
    {"id": "SCH09", "internal_name": "康寧關懷助學金（示範）", "prepare": ["低收入戶或中低收入戶證明", "獎學金申請表"], "name": "康寧關懷助學金（示範）",
     "category": "校內", "amount": "5,000 元", "deadline": None, "office": "學務處課外活動組",
     "criteria": [{"id": "need", "text": "具低收入戶或中低收入戶資格", "identity": ["低收入戶", "中低收入戶"]},
                  {"id": "other", "text": "本學期未重複領取校內其他急難助學金"}]}
]


def auto_answers(student_id):
    """條件裡系統算得出來的部分。12/27：跟資格比對 (app.scholarship_term_stats) 用同一套數字：
    前一學期 = 目前學期之前最近一個有成績的正規學期 (不含暑修)，學業平均依學分加權"""
    stats = deps.scholarship_term_stats(student_id) if hasattr(deps, "scholarship_term_stats") else None
    if stats is None:  # 舊的呼叫方式 (沒有接上計算函式) 退回簡單平均
        records = deps.load_student_credits(student_id)
        last_sem = max((r["semester"] for r in records), default=None)
        scores = [r["score"] for r in records if r["semester"] == last_sem and r["score"] is not None]
        stats = {"term": last_sem, "avg": round(sum(scores) / len(scores), 1) if scores else None, "credits": None,
                 "fails": sum(1 for r in records if r["semester"] == last_sem and not r["is_passed"]) if records else None,
                 "demerits": None}
    avg, has_term = stats.get("avg"), stats.get("term") is not None
    has_cert = any(c["student_id"] == student_id and ("乙級" in c["cert_name"] or "甲級" in c["cert_name"]) for c in deps.certificates)
    return {
        "avg": avg,
        "term": stats.get("term"),
        "credits": stats.get("credits"),
        # 沒有成績紀錄時是 None (系統查不到，學生自己確認)，不當成符合也不當成不符合
        "avg_80": avg >= 80 if avg is not None else None,
        "avg_60": avg >= 60 if avg is not None else None,
        "has_cert": has_cert,
        "no_warning": stats["fails"] == 0 if has_term and stats.get("fails") is not None else None,
        "no_demerit": stats["demerits"] == 0 if has_term and stats.get("demerits") is not None else None,
        "credits_12": stats["credits"] >= 12 if has_term and stats.get("credits") is not None else None,
        # 12/27 學業成績優良 (官網)：學年操行平均 80 分以上、學年所修科目全部及格
        "year": stats.get("year"),
        "year_conduct": stats.get("year_conduct"),
        "year_conduct_80": stats["year_conduct"] >= 80 if stats.get("year_conduct") is not None else None,
        "year_all_pass": stats["year_fails"] == 0 if stats.get("year_terms") else None,
    }


SCHOLARSHIP_BY_ID = {s["id"]: s for s in SCHOLARSHIPS}


# ---------- 收藏獎學金：收藏後會貼在證照牆上，通知中心提醒要準備什麼 ----------
# 存在 data/campus_store.json 的 scholarship_favs (不用資料庫)：{學號: [獎學金 id, ...]}

def favorite_scholarships(student_id):
    favs = store.section("scholarship_favs", dict).get(student_id) or []
    return [i for i in favs if i in SCHOLARSHIP_BY_ID]


# 學生自己勾的條件也要保存 (重新整理、重新登入後還在)：scholarship_checks = {學號: {獎學金 id: {條件 id: true/false}}}
# 12/27 起依條件 id 存 (條件改了，舊的勾選不會套到別的條件上)；舊資料是照順序的 [true, false, ...]，條件 id 跟存的時候一樣才沿用
def scholarship_checks(student_id):
    return dict(store.section("scholarship_checks", dict).get(student_id) or {})


# 舊格式 (照順序的清單) 存的時候各獎學金的條件 id；條件換過的 (SCH01 12/27 照官網改) 舊勾選不沿用
LEGACY_CRITERIA_IDS = {"SCH01": ("avg", "conduct", "credits")}


def _saved_checks(sch, saved):
    """學生存過的勾選 → {條件 id: bool}"""
    if isinstance(saved, dict):
        return {k: bool(v) for k, v in saved.items()}
    ids = [c["id"] for c in sch["criteria"]]
    if not isinstance(saved, list) or tuple(LEGACY_CRITERIA_IDS.get(sch["id"], ids)) != tuple(ids):
        return {}
    return {cid: bool(v) for cid, v in zip(ids, saved)}


def _internal_id(name):
    """本系統線上申請的獎學金：用名稱對到 scholarships 表的 id (示範資料由 migration 新增，id 不固定)"""
    if not name or not hasattr(deps, "load_scholarships"):
        return None
    return next((x["id"] for x in deps.load_scholarships() if x.get("name") == name), None)


def scholarship_items(student_id=None, with_favs=False):
    """前台用的獎學金清單：帶系統判斷、是否截止、剩幾天、是否收藏、學生自己勾過的條件 (只有學生本人有收藏/勾選)"""
    auto = auto_answers(student_id) if student_id else None
    favs = set(favorite_scholarships(student_id)) if student_id and with_favs else set()
    checks = scholarship_checks(student_id) if student_id and with_favs else {}
    # 12/24：身分別只有學生本人比對 (家長、其他人看不到)；有登記且符合 → 系統判斷符合，沒登記 → 系統查不到，請自己勾選
    idents = set()
    if student_id and with_favs and hasattr(deps, "student_identity"):
        idents = {x.strip() for x in str(deps.student_identity(student_id) or "").split(",") if x.strip()}
    today = date.today()
    items = []
    for s in SCHOLARSHIPS:
        crit = []
        saved = _saved_checks(s, checks.get(s["id"]))
        for i, c in enumerate(s["criteria"]):
            if c.get("identity"):
                val = bool(idents & set(c["identity"])) if idents else None  # 跟資格比對 (evaluate_scholarship) 同一套
            else:
                val = auto.get(c["auto"]) if auto and c.get("auto") else None
            system = val is not None
            crit.append({k: v for k, v in c.items() if k != "identity"}
                        | {"auto_value": val, "source": "system" if system else "self",
                           "hint": "" if system else "系統查不到，請自己勾選",
                           "checked": bool(val) if system else bool(saved.get(c["id"]))})
        days_left = (date.fromisoformat(s["deadline"]) - today).days if s.get("deadline") else None  # None = 長期受理
        expired = days_left is not None and days_left < 0
        internal = s.get("internal_id") or _internal_id(s.get("internal_name"))
        items.append({**s, "internal_id": internal, "criteria": crit, "expired": expired, "days_left": days_left,
                      "deadline_label": s["deadline"] if s.get("deadline") else "長期受理",
                      "favorited": s["id"] in favs, "can_check": bool(with_favs) and not expired})
    return items, auto


@bp.route("/api/campus/scholarships", methods=["GET"])
def scholarships():
    u = current_user()
    items, auto = scholarship_items(u.get("student_id") if u else None, with_favs=bool(u) and u.get("role") == "學生")
    return ok(data=items, auto=auto, is_demo=True)


@bp.route("/api/campus/scholarships/<sch_id>/checks", methods=["PUT"])
@require("學生")
def save_scholarship_checks(sch_id):
    """body {"checks": [true, false, ...]}：保存學生自己勾的條件；已截止的不能再改"""
    s = SCHOLARSHIP_BY_ID.get(sch_id)
    if not s:
        return error("找不到這項獎學金", 404)
    if s.get("deadline") and s["deadline"] < date.today().isoformat():
        return error("這項獎學金已經截止，不能再勾選")
    checks = (request.get_json(silent=True) or {}).get("checks")
    if not isinstance(checks, list) or len(checks) != len(s["criteria"]):
        return error("勾選資料格式不正確")
    sid = current_user()["student_id"]
    with store.lock:
        section = store.section("scholarship_checks", dict)
        section[sid] = {**(section.get(sid) or {}), sch_id: {c["id"]: bool(v) for c, v in zip(s["criteria"], checks)}}
        store.save()
    return ok(message="已保存勾選", checks=[bool(c) for c in checks])


@bp.route("/api/campus/scholarships/<sch_id>/favorite", methods=["POST"])
@require("學生")
def toggle_scholarship_favorite(sch_id):
    """body {"on": true/false}；已截止的不能新收藏，但可以取消"""
    s = SCHOLARSHIP_BY_ID.get(sch_id)
    if not s:
        return error("找不到這項獎學金", 404)
    on = bool((request.get_json(silent=True) or {}).get("on", True))
    if on and s.get("deadline") and s["deadline"] < date.today().isoformat():
        return error("這項獎學金已經截止，不能收藏")
    sid = current_user()["student_id"]
    with store.lock:
        favs = [i for i in favorite_scholarships(sid) if i != sch_id]
        if on:
            favs.append(sch_id)
        store.section("scholarship_favs", dict)[sid] = favs
        store.save()
    return ok(message=f"已收藏「{s['name']}」，會貼在證照牆上並提醒你準備文件" if on else f"已取消收藏「{s['name']}」",
              favorited=on)
