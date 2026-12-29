"""
獎助學金線上申請：上傳證明文件 → 承辦單位審核 → 核准後產生電子章核定通知

- 學生只能申請「符合」且還沒截止的獎學金 (後端重新比對，不信任前端)，同一項不能重複送件
- 文件限 PDF / JPG / PNG，每個檔案 5 MB 以內、最多 5 個、合計 15 MB 以內；會檢查檔頭，改副檔名的檔案會被擋
- 文件存在 data/scholarship_uploads (不在 static 底下，不能用網址直接打開)，
  只有學生本人、綁定家長、教職員/管理員可以下載
- 核准時蓋電子章：核定字號 + 驗證碼 (SHA-256 摘要，綁申請內容與上傳檔案)；
  /scholarship/applications/<id>/certificate 是可列印的核定通知，/api/scholarships/stamp/<驗證碼> 可查驗真偽

app.py 呼叫 scholarship_apply.init_app(app, deps)；deps 提供 fetch_db_rows、db_execute、write_audit_log、
match_for(student_id) → {獎學金 id: 比對結果}、load_scholarships、load_student、notify_student、upload_dir。
/scholarship/<id>/form-template 是申請表範本 (空白表 / 填寫範例 + 示範章)。
"""
import hashlib
import json
import os
import uuid
from datetime import datetime
from types import SimpleNamespace

from flask import Blueprint, abort, jsonify, render_template, request, send_from_directory, session
from werkzeug.utils import secure_filename

bp = Blueprint("scholarship_apply", __name__, template_folder="templates")
deps = SimpleNamespace()

RUNNING, APPROVED, REJECTED, WITHDRAWN = "審核中", "已核准", "已退回", "已撤回"
STAFF = ("管理員", "系統管理員", "教職員", "行政人員", "內容管理人員", "處室承辦", "科助")


def office_name(scholarship):
    """這項獎學金的承辦單位 (試算表「獎助學金」分頁)；傳獎學金資料或名稱"""
    from campus import scholarship_offices
    sch = scholarship if isinstance(scholarship, dict) else next(
        (s for s in deps.load_scholarships() if s.get("name") == scholarship), {"name": scholarship})
    return scholarship_offices.office_of(sch.get("name"), sch.get("departments"))["office"]


MAX_FILE_MB = 5
MAX_FILES = 5
# 合計上限要比 app.py 的 MAX_CONTENT_LENGTH (20 MB) 小，不然 5 個 5 MB 會被 413 擋下、只看到籠統的錯誤訊息
MAX_TOTAL_MB = 15
# 副檔名 → 檔頭；只看副檔名會被「把 .exe 改名成 .pdf」騙過
FILE_SIGNATURES = {"pdf": (b"%PDF",), "png": (b"\x89PNG",), "jpg": (b"\xff\xd8\xff",), "jpeg": (b"\xff\xd8\xff",)}

DEMO_APPLICATIONS = []  # MySQL 離線時暫存在記憶體

TABLE_SQL = """
CREATE TABLE IF NOT EXISTS `scholarship_applications` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `student_id` varchar(20) NOT NULL,
  `scholarship_id` int(11) NOT NULL,
  `scholarship_name` varchar(100) NOT NULL,
  `status` varchar(10) NOT NULL DEFAULT '審核中' COMMENT '審核中/已核准/已退回/已撤回',
  `files_json` text NOT NULL COMMENT '上傳文件：原始檔名、存放檔名、大小、SHA-256',
  `note` varchar(300) DEFAULT NULL COMMENT '學生備註',
  `review_note` varchar(200) DEFAULT NULL,
  `reviewer` varchar(50) DEFAULT NULL,
  `reviewed_at` datetime DEFAULT NULL,
  `stamp_json` text DEFAULT NULL COMMENT '電子章：核定字號、承辦、時間、驗證碼',
  `submitted_at` datetime NOT NULL,
  PRIMARY KEY (`id`),
  KEY `idx_sch_app_student` (`student_id`),
  KEY `idx_sch_app_status` (`status`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='獎助學金線上申請與審核紀錄'
"""
_table_ready = False


def _ensure_table():
    """MySQL 連線正常但尚未建立 scholarship_applications 表時自動建立（離線展示或單元測試時略過）"""
    global _table_ready
    if _table_ready:
        return True
    if deps.fetch_db_rows("SELECT 1 FROM scholarship_applications LIMIT 1") is not None:
        _table_ready = True
        return True
    if deps.fetch_db_rows("SELECT 1") is not None:
        if deps.db_execute(TABLE_SQL) is not None:
            _table_ready = True
            return True
    return False


def init_app(app, app_deps):
    deps.__dict__.update(app_deps.__dict__)
    app.register_blueprint(bp)
    import secure_docs
    # 遮蔽版：看得到這張申請的人 (本人、家長、教職員)；原件：負責審核的行政人員
    secure_docs.register_context(
        "scholarship",
        lambda app_id: bool(get_application(app_id)) and _can_view(get_application(app_id)),
        lambda app_id: bool(get_application(app_id)) and session.get("role") == "行政人員")
    import interaction
    interaction.register_thread("scholarship", _thread_info, lambda app_id: bool(get_application(app_id)) and session.get("role") == "行政人員")


# ---------- ①互動服務：留言串、通知 ----------

def _thread_info(app_id):
    app = get_application(app_id)
    if not app:
        return None
    student = deps.load_student(app["student_id"]) or {}
    return {"student_id": app["student_id"], "title": f"獎助學金：{app['scholarship_name']}", "status": app["status"],
            "finished": app["status"] in (APPROVED, REJECTED), "reviewers": [{"role": "行政人員"}],
            "link": {"tab": "tab-scholarship"}, "type": "獎助學金申請", "office": office_name(app["scholarship_name"]), "class": student.get("class_name") or ""}


def _thread_flags(app_id):
    import interaction
    return interaction.thread_flags("scholarship", app_id)


def _error(message, code=400):
    return jsonify({"status": "error", "message": message}), code


def _now():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


# ---------- 需要哪些文件 (依獎學金條件提示) ----------

def required_docs(sch):
    docs = []
    for identity in [x.strip() for x in str(sch.get("identity_required") or "").split(",") if x.strip()]:
        docs.append(f"{identity}證明文件")
    if len(docs) > 1:
        docs = [f"身分證明文件（{'、'.join(d.replace('證明文件', '') for d in docs)} 擇一）"]
    if "所得" in str(sch.get("self_check_items") or ""):  # 12/27 清寒助學金：家庭年所得 70 萬元以下
        docs.append("家庭年所得證明 (國稅局所得清單)")
    # 12/27：成績條件改成前一學期學業平均、修習學分、記過處分 (不再比 GPA)
    if (any(sch.get(k) not in (None, 0, "") for k in ("min_avg", "min_credits", "no_fail_required", "no_demerit_required",
                                                       "min_year_conduct", "year_all_pass"))
            or any(w in str(sch.get("academic_note") or "") for w in ("學業", "操行"))):
        docs.append("前學期成績單")
    if "計畫書" in str(sch.get("description") or ""):
        docs.append("專題計畫書")
    return docs or ["申請相關證明文件"]


# ---------- 資料存取 (MySQL scholarship_applications；離線用 DEMO_APPLICATIONS) ----------

def _row(r):
    load = lambda v, d: json.loads(v) if isinstance(v, str) else (v if v is not None else d)
    fmt = lambda v: v.strftime("%Y-%m-%d %H:%M:%S") if isinstance(v, datetime) else v
    return {"id": r["id"], "student_id": r["student_id"], "scholarship_id": int(r["scholarship_id"]),
            "scholarship_name": r["scholarship_name"], "status": r["status"],
            "files": load(r.get("files_json", r.get("files")), []), "note": r.get("note") or "",
            "review_note": r.get("review_note") or "", "reviewer": r.get("reviewer") or "",
            "reviewed_at": fmt(r.get("reviewed_at")), "stamp": load(r.get("stamp_json", r.get("stamp")), None),
            "submitted_at": fmt(r["submitted_at"])}


def load_applications(student_id=None):
    _ensure_table()
    sql, params = "SELECT * FROM scholarship_applications", ()
    if student_id:
        sql, params = sql + " WHERE student_id = %s", (student_id,)
    rows = deps.fetch_db_rows(sql + " ORDER BY submitted_at DESC, id DESC", params)
    if rows is None:
        rows = sorted((a for a in DEMO_APPLICATIONS if not student_id or a["student_id"] == student_id),
                      key=lambda a: (a["submitted_at"], a["id"]), reverse=True)
    return [_row(r) for r in rows]


def get_application(app_id):
    _ensure_table()
    rows = deps.fetch_db_rows("SELECT * FROM scholarship_applications WHERE id = %s", (app_id,))
    if rows is None:
        rows = [a for a in DEMO_APPLICATIONS if a["id"] == app_id]
    return _row(rows[0]) if rows else None


def save_status(app, status, expect, **fields):
    """只在狀態仍是 expect 時更新 (兩位承辦同時按核准只會成功一次)"""
    _ensure_table()
    result = deps.db_execute(
        "UPDATE scholarship_applications SET status=%s, review_note=%s, reviewer=%s, reviewed_at=%s, stamp_json=%s "
        "WHERE id=%s AND status=%s",
        (status, fields.get("review_note", ""), fields.get("reviewer", ""), fields.get("reviewed_at"),
         json.dumps(fields["stamp"], ensure_ascii=False) if fields.get("stamp") else None, app["id"], expect))
    if result is not None:
        return result["rowcount"] > 0
    demo = next((a for a in DEMO_APPLICATIONS if a["id"] == app["id"]), None)
    if not demo or demo["status"] != expect:
        return False
    demo.update(status=status, **fields)
    return True


# ---------- 上傳檢查 ----------

def check_files(files, existing=()):
    """回傳 (錯誤訊息, None) 或 (None, [(檔名, 副檔名, 內容), ...])
    existing：暫存裡已經上傳好的檔案 (dict，有 size)，跟這次的一起算數量與合計大小"""
    files = [f for f in files if f and f.filename]
    if not files and not existing:
        return "請至少上傳 1 個證明文件", None
    if len(files) + len(existing) > MAX_FILES:
        return f"最多上傳 {MAX_FILES} 個檔案" + (f"（暫存裡已經有 {len(existing)} 個）" if existing else ""), None
    checked = []
    for f in files:
        name = os.path.basename(f.filename)
        ext = name.rsplit(".", 1)[-1].lower() if "." in name else ""
        if ext not in FILE_SIGNATURES:
            return f"「{name}」格式不支援，只能上傳 PDF、JPG、PNG", None
        data = f.read()
        if not data:
            return f"「{name}」是空檔案", None
        if len(data) > MAX_FILE_MB * 1024 * 1024:
            return f"「{name}」超過 {MAX_FILE_MB} MB（目前 {len(data) / 1024 / 1024:.1f} MB），請壓縮或改用較低解析度掃描", None
        if not data.startswith(FILE_SIGNATURES[ext]):
            return f"「{name}」內容不是真的 {ext.upper()} 檔，請重新匯出後再上傳", None
        checked.append((name, ext, data))
    total = sum(len(d) for _, _, d in checked) + sum(f["size"] for f in existing)
    if total > MAX_TOTAL_MB * 1024 * 1024:
        return f"檔案合計超過 {MAX_TOTAL_MB} MB（目前 {total / 1024 / 1024:.1f} MB），請壓縮或分開送件", None
    return None, checked


def store_files(student_id, checked):
    """證明文件一律交給 secure_docs：原件加密、自動遮蔽個資，申請上只記文件編號 (前端預覽確認過的走 attach_secure_doc)"""
    import secure_docs
    saved = []
    for name, ext, data in checked:
        doc = secure_docs.create_doc(session.get("username", ""), student_id, name, data, "scholarship", confirm=True)
        saved.append({"name": doc["name"], "size": doc["size"], "sha256": doc["sha256"], "secure_doc": doc["id"]})
    return saved


def store_plain_files(student_id, checked):
    """舊做法 (直接存檔)：只留給沒有 secure_docs 的環境備用"""
    os.makedirs(deps.upload_dir, exist_ok=True)
    saved = []
    for name, ext, data in checked:
        stored = f"sch_{secure_filename(student_id)}_{datetime.now():%Y%m%d%H%M%S}_{uuid.uuid4().hex[:8]}.{ext}"
        with open(os.path.join(deps.upload_dir, stored), "wb") as fh:
            fh.write(data)
        saved.append({"name": name, "stored": stored, "size": len(data), "sha256": hashlib.sha256(data).hexdigest()})
    return saved


# ---------- 電子章 ----------

def make_stamp(app, reviewer, at, office=None):
    """核定字號 + 驗證碼：驗證碼由申請內容與每個檔案的 SHA-256 算出，內容被改過就對不上"""
    office = office or office_name(app["scholarship_name"])
    payload = json.dumps({"id": app["id"], "student_id": app["student_id"], "scholarship_id": app["scholarship_id"],
                          "files": [f["sha256"] for f in app["files"]], "at": at, "office": office},
                         sort_keys=True, ensure_ascii=False)
    return {"no": f"康大學輔字第 {at[:4]}{app['id']:05d} 號", "office": office, "by": reviewer, "at": at,
            "code": hashlib.sha256(payload.encode("utf-8")).hexdigest()[:16].upper()}


def _file_flags(f):
    """遮蔽版文件：給前端「已遮蔽 N 處」與「查看原件」要用的編號"""
    if not f.get("secure_doc"):
        return {}
    import secure_docs
    doc = secure_docs.get_doc(f["secure_doc"])
    return secure_docs.summary(doc) if doc else {}


def public_view(app, student=None):
    """給前端的資料：檔案不回傳存放檔名；證明文件一律是遮蔽版"""
    return {**{k: v for k, v in app.items() if k != "files"},
            "files": [{"name": f["name"], "size": f["size"], "url": f"/api/scholarships/applications/{app['id']}/files/{i}",
                       **_file_flags(f)}
                      for i, f in enumerate(app["files"])],
            "certificate_url": f"/scholarship/applications/{app['id']}/certificate" if app["status"] == APPROVED else None,
            "student_name": (student or {}).get("full_name", ""), "class_name": (student or {}).get("class_name", ""),
            "thread": _thread_flags(app["id"])}


def _auth(roles):
    """未登入 401、身分不對 403；通過回傳 None"""
    if "username" not in session:
        return _error("請先登入", 401)
    if session.get("role") not in roles:
        return _error("你的身分無法使用這項功能", 403)
    return None


def _can_view(app):
    if session.get("role") in STAFF:
        return True
    return session.get("role") in ("學生", "家長") and session.get("student_id") == app["student_id"]


# ---------- 學生：申請、查看、撤回 ----------

@bp.route("/api/scholarships/<int:sch_id>/apply", methods=["POST"])
def apply(sch_id):
    """multipart/form-data：files (可多個)、note (選填)"""
    if "username" not in session:
        return _error("請先登入學生帳號", 401)
    if session.get("role") != "學生" or not session.get("student_id"):
        return _error("獎助學金只能由學生本人申請", 403)
    student_id = session["student_id"]
    result = deps.match_for(student_id).get(sch_id)
    if not result:
        return _error("找不到這項獎助學金", 404)
    if result["days_left"] is not None and result["days_left"] < 0:
        return _error("這項獎助學金已經截止")
    if result["status"] == "不符合":
        return _error("你目前不符合這項獎助學金的申請資格：" + "、".join(result["missing"]))
    if any(c.get("identity") for c in result.get("self_checks") or []):  # 12/29：身分條件要先在獎學金旁自己勾選
        return _error("請先在這項獎學金旁勾選身分條件（正式資格由承辦單位審查）")
    if result.get("self_checks") and request.form.get("self_confirm") != "1":  # 系統查不到的條件要學生自己勾選確認
        return _error("請先勾選確認：" + "、".join(c["reason"] for c in result["self_checks"]))
    if any(a["scholarship_id"] == sch_id and a["status"] in (RUNNING, APPROVED) for a in load_applications(student_id)):
        return _error("這項獎助學金你已經申請過了，請到「我的申請」查看進度", 409)
    draft = _drafts(student_id).get(str(sch_id)) or {}
    kept = list(draft.get("files") or [])
    message, checked = check_files(request.files.getlist("files"), kept)
    if message:
        return _error(message)
    note = str(request.form.get("note") or draft.get("note") or "").strip()[:300]
    from secure_docs import DocError
    try:
        files = kept + store_files(student_id, checked)
    except DocError as e:
        return _error(str(e))
    now = _now()
    saved = deps.db_execute(
        "INSERT INTO scholarship_applications (student_id, scholarship_id, scholarship_name, status, files_json, note, submitted_at) "
        "VALUES (%s, %s, %s, %s, %s, %s, %s)",
        (student_id, sch_id, result["name"], RUNNING, json.dumps(files, ensure_ascii=False), note, now))
    if saved is not None:
        app_id = saved["lastrowid"]
    else:
        app_id = max((a["id"] for a in DEMO_APPLICATIONS), default=0) + 1
        DEMO_APPLICATIONS.append({"id": app_id, "student_id": student_id, "scholarship_id": sch_id,
                                  "scholarship_name": result["name"], "status": RUNNING, "files": files, "note": note,
                                  "review_note": "", "reviewer": "", "reviewed_at": None, "stamp": None, "submitted_at": now})
    _drop_draft(student_id, sch_id, delete_files=False)  # 檔案已經變成正式申請的附件，只清暫存紀錄
    import secure_docs
    for f in files:
        if f.get("secure_doc"):
            secure_docs.attach(f["secure_doc"], session.get("username", ""), "scholarship", app_id)
    deps.write_audit_log("scholarship_applications", app_id, "新增", after={"scholarship_id": sch_id, "files": len(files)})
    import interaction
    interaction.push([interaction.student_target(student_id)], "application", f"已送出：獎助學金 {result['name']}", f"等待{office_name(result['name'])}審核",
                     {"tab": "tab-scholarship"}, f"scholarship:{app_id}", actor="system")
    interaction.push([{"role": "行政人員"}], "application", f"新申請待審：獎助學金 {result['name']}", f"申請編號 #{app_id}",
                     {"tab": "tab-scholarship"}, f"scholarship:{app_id}")
    return jsonify({"status": "success", "message": f"已送出「{result['name']}」申請，共 {len(files)} 個文件，等待承辦單位審核",
                    "data": public_view(get_application(app_id))}), 201


# ---------- 自動暫存：文件還沒備齊時，選好的檔案和備註先存在帳號裡，下次 (換台電腦也可以) 再進來繼續 ----------
# 存在 campus_store.json 的 scholarship_drafts：{學號: {獎學金 id: {files, note, saved_at}}}
# 檔案跟正式申請放同一個資料夾 (data/scholarship_uploads)；送出後變成申請附件，刪掉暫存或單一檔案時才刪實體檔

def _drafts(student_id):
    from campus.common import store
    return store.section("scholarship_drafts", dict).setdefault(student_id, {})


def _remove_stored(files):
    import secure_docs
    for f in files:
        if f.get("secure_doc"):
            secure_docs.delete_doc(f["secure_doc"])
            continue
        try:
            os.remove(os.path.join(deps.upload_dir, f["stored"]))
        except OSError:
            pass


def _drop_draft(student_id, sch_id, delete_files=True):
    from campus.common import store
    with store.lock:
        old = _drafts(student_id).pop(str(sch_id), None)
        if old is not None:
            store.save()
    if old and delete_files:
        _remove_stored(old.get("files") or [])


def _draft_view(sch_id, d):
    return {"scholarship_id": int(sch_id), "note": d.get("note", ""), "saved_at": d.get("saved_at", ""),
            "files": [{"name": f["name"], "size": f["size"], "url": f"/api/scholarships/{int(sch_id)}/draft/files/{i}",
                       **_file_flags(f)}
                      for i, f in enumerate(d.get("files") or [])]}


def _draft_student():
    if "username" not in session:
        return None, _error("請先登入學生帳號", 401)
    if session.get("role") != "學生" or not session.get("student_id"):
        return None, _error("暫存僅限學生本人使用", 403)
    return session["student_id"], None


def _save_draft(student_id, sch_id, **changes):
    from campus.common import store
    with store.lock:
        d = _drafts(student_id).setdefault(str(sch_id), {"files": [], "note": ""})
        d.update(changes)
        d["saved_at"] = _now()
        if not d["files"] and not d["note"]:
            _drafts(student_id).pop(str(sch_id), None)
        store.save()
        return dict(d)


# ---------- 12/29 個資：身分／家庭經濟條件由學生自己勾選 ----------
# 存在 campus_store.json 的 scholarship_self_ticks：{學號: [獎學金 id, ...]}，只有學生本人讀寫；
# 不寫回 students.identity_type，老師、家長、通知信、承辦人都看不到勾了哪些 (承辦人只看到「學生自行勾選」並核對證明文件)

def self_ticked_ids(student_id):
    from campus.common import store
    return {int(x) for x in (store.section("scholarship_self_ticks", dict).get(student_id) or [])}


@bp.route("/api/scholarships/<int:sch_id>/self-tick", methods=["PUT"])
def self_tick(sch_id):
    """{"checked": true|false}：學生自己勾選／取消「我符合這項的身分條件」"""
    student_id, err = _draft_student()
    if err:
        return err
    if not deps.match_for(student_id).get(sch_id):
        return _error("找不到這項獎助學金", 404)
    checked = bool((request.get_json(silent=True) or {}).get("checked"))
    from campus.common import store
    with store.lock:
        ticks = store.section("scholarship_self_ticks", dict)
        mine = set(ticks.get(student_id) or []) - {sch_id}
        if checked:
            mine.add(sch_id)
        if mine:
            ticks[student_id] = sorted(mine)
        else:
            ticks.pop(student_id, None)
        store.save()
    return jsonify({"status": "success", "message": "已勾選，正式資格由承辦單位審查" if checked else "已取消勾選",
                    "data": {"scholarship_id": sch_id, "checked": checked}}), 200


@bp.route("/api/scholarships/drafts", methods=["GET"])
def list_drafts():
    student_id, err = _draft_student()
    if err:
        return jsonify({"status": "success", "data": []}), 200
    return jsonify({"status": "success", "data": [_draft_view(k, v) for k, v in _drafts(student_id).items()]}), 200


@bp.route("/api/scholarships/<int:sch_id>/draft", methods=["PUT", "DELETE"])
def draft(sch_id):
    """PUT {note}：自動存備註；DELETE：整份暫存 (含已上傳的檔案) 刪掉"""
    student_id, err = _draft_student()
    if err:
        return err
    if request.method == "DELETE":
        _drop_draft(student_id, sch_id)
        return jsonify({"status": "success", "message": "已刪除暫存"}), 200
    if not deps.match_for(student_id).get(sch_id):
        return _error("找不到這項獎助學金", 404)
    note = str((request.get_json(silent=True) or {}).get("note") or "").strip()[:300]
    d = _save_draft(student_id, sch_id, note=note)
    return jsonify({"status": "success", "message": "已自動暫存", "data": _draft_view(sch_id, d)}), 200


@bp.route("/api/scholarships/<int:sch_id>/draft/files", methods=["POST"])
def draft_add_files(sch_id):
    """multipart/form-data：files。選好檔案就上傳存進暫存，跟送出時一樣檢查格式與大小"""
    student_id, err = _draft_student()
    if err:
        return err
    result = deps.match_for(student_id).get(sch_id)
    if not result:
        return _error("找不到這項獎助學金", 404)
    if result["days_left"] is not None and result["days_left"] < 0:
        return _error("這項獎助學金已經截止")
    kept = list((_drafts(student_id).get(str(sch_id)) or {}).get("files") or [])
    incoming = [f for f in request.files.getlist("files") if f and f.filename]
    if not incoming:
        return _error("請選擇要上傳的檔案")
    message, checked = check_files(incoming, kept)
    if message:
        return _error(message)
    from secure_docs import DocError
    try:
        new_files = store_files(student_id, checked)
    except DocError as e:
        return _error(str(e))
    d = _save_draft(student_id, sch_id, files=kept + new_files)
    return jsonify({"status": "success", "message": f"已暫存 {len(checked)} 個文件，還沒送出", "data": _draft_view(sch_id, d)}), 200


@bp.route("/api/scholarships/<int:sch_id>/draft/secure-docs", methods=["POST"])
def draft_add_secure_doc(sch_id):
    """{doc_id}：學生在預覽畫面確認過遮蔽範圍的文件，加進這項獎學金的暫存"""
    import secure_docs
    student_id, err = _draft_student()
    if err:
        return err
    result = deps.match_for(student_id).get(sch_id)
    if not result:
        return _error("找不到這項獎助學金", 404)
    if result["days_left"] is not None and result["days_left"] < 0:
        return _error("這項獎助學金已經截止")
    doc = secure_docs.usable_for(str((request.get_json(silent=True) or {}).get("doc_id") or ""), session.get("username"))
    if not doc:
        return _error("找不到這份文件，或還沒確認遮蔽範圍", 404)
    kept = list((_drafts(student_id).get(str(sch_id)) or {}).get("files") or [])
    if any(f.get("secure_doc") == doc["id"] for f in kept):
        return _error("這份文件已經加過了", 409)
    if len(kept) + 1 > MAX_FILES:
        return _error(f"最多上傳 {MAX_FILES} 個檔案（暫存裡已經有 {len(kept)} 個）")
    if sum(f["size"] for f in kept) + doc["size"] > MAX_TOTAL_MB * 1024 * 1024:
        return _error(f"檔案合計超過 {MAX_TOTAL_MB} MB，請壓縮或分開送件")
    kept.append({"name": doc["name"], "size": doc["size"], "sha256": doc["sha256"], "secure_doc": doc["id"]})
    d = _save_draft(student_id, sch_id, files=kept)
    return jsonify({"status": "success", "message": f"已加入「{doc['name']}」（遮蔽 {len(doc['boxes'])} 處），還沒送出",
                    "data": _draft_view(sch_id, d)}), 200


@bp.route("/api/scholarships/<int:sch_id>/draft/files/<int:index>", methods=["GET", "DELETE"])
def draft_file(sch_id, index):
    student_id, err = _draft_student()
    if err:
        return err
    files = list((_drafts(student_id).get(str(sch_id)) or {}).get("files") or [])
    if not 0 <= index < len(files):
        return _error("找不到這個暫存檔案", 404)
    if request.method == "GET":
        if files[index].get("secure_doc"):
            import secure_docs
            return secure_docs.redacted_response(files[index]["secure_doc"], files[index]["name"])
        return send_from_directory(deps.upload_dir, files[index]["stored"], download_name=files[index]["name"])
    removed = files.pop(index)
    d = _save_draft(student_id, sch_id, files=files)
    _remove_stored([removed])
    return jsonify({"status": "success", "message": f"已移除「{removed['name']}」", "data": _draft_view(sch_id, d)}), 200


@bp.route("/api/scholarships/applications/mine", methods=["GET"])
def mine():
    denied = _auth(("學生", "家長"))
    if denied:
        return denied
    if not session.get("student_id"):
        return _error("帳號沒有綁定學號", 403)
    return jsonify({"status": "success", "required_docs_limit": {"max_mb": MAX_FILE_MB, "max_files": MAX_FILES, "max_total_mb": MAX_TOTAL_MB},
                    "data": [public_view(a) for a in load_applications(session["student_id"])]}), 200


@bp.route("/api/scholarships/applications/<int:app_id>/withdraw", methods=["POST"])
def withdraw(app_id):
    denied = _auth(("學生",))
    if denied:
        return denied
    app = get_application(app_id)
    if not app or app["student_id"] != session.get("student_id"):
        return _error("找不到這張申請", 404)
    if not save_status(app, WITHDRAWN, RUNNING, review_note="", reviewer="", reviewed_at=None, stamp=None):
        return _error("只能撤回審核中的申請")
    deps.write_audit_log("scholarship_applications", app_id, "修改", before={"status": RUNNING}, after={"status": WITHDRAWN})
    return jsonify({"status": "success", "message": "已撤回申請"}), 200


@bp.route("/api/scholarships/applications/<int:app_id>/files/<int:index>", methods=["GET"])
def download_file(app_id, index):
    denied = _auth(("學生", "家長") + STAFF)
    if denied:
        return denied
    app = get_application(app_id)
    if not app or not _can_view(app) or not 0 <= index < len(app["files"]):
        abort(404)
    f = app["files"][index]
    if f.get("secure_doc"):
        import secure_docs
        return secure_docs.redacted_response(f["secure_doc"], f["name"])
    return send_from_directory(deps.upload_dir, f["stored"], download_name=f["name"])


# ---------- 承辦單位：審核、蓋電子章 ----------

@bp.route("/api/admin/scholarship-applications", methods=["GET"])
def review_list():
    denied = _auth(STAFF)
    if denied:
        return denied
    status = request.args.get("status", RUNNING)
    apps = [a for a in load_applications() if status == "all" or a["status"] == status]
    data = [public_view(a, deps.load_student(a["student_id"])) for a in apps]
    # 12/29 個資：平台不讀身分別；要看身分的獎學金只註明「學生自行勾選」，由承辦人核對證明文件
    needs = {s["id"] for s in deps.load_scholarships() if s.get("identity_required")}
    for a, view in zip(apps, data):
        if a["scholarship_id"] in needs:
            view["identity"] = "學生自行勾選身分條件，請核對證明文件"
    return jsonify({"status": "success", "data": data}), 200


@bp.route("/api/admin/scholarship-applications/<int:app_id>/review", methods=["POST"])
def review(app_id):
    """{"action": "approve" | "reject", "note": "..."}；退回一定要寫原因"""
    denied = _auth(STAFF)
    if denied:
        return denied
    app = get_application(app_id)
    if not app:
        return _error("找不到這張申請", 404)
    data = request.get_json(silent=True) or {}
    action, note = data.get("action"), str(data.get("note") or "").strip()[:200]
    if action not in ("approve", "reject"):
        return _error("action 須為 approve 或 reject")
    if action == "reject" and not note:
        return _error("退回請寫原因，讓學生知道要補什麼文件")
    import interaction
    reviewer, at = session.get("full_name") or session.get("username"), _now()
    if app["status"] != RUNNING:
        return _error("案件已處理", 409)
    import signing
    response = signing.gate("scholarships", app, action == "approve", note)
    if response is not None:
        return response
    status = APPROVED if action == "approve" else REJECTED
    stamp = make_stamp(app, reviewer, at) if action == "approve" else None
    if not save_status(app, status, RUNNING, review_note=note, reviewer=reviewer, reviewed_at=at, stamp=stamp):
        return _error("這張申請已經處理過了，請重新整理", 409)
    deps.write_audit_log("scholarship_applications", app_id, "修改", before={"status": RUNNING},
                         after={"status": status, "stamp_no": (stamp or {}).get("no")})
    notified = deps.notify_student(app["student_id"], f"【康寧大學】獎助學金「{app['scholarship_name']}」申請{status}")
    info = _thread_info(app_id)
    target = [interaction.student_target(app["student_id"])]
    if action == "reject":
        interaction.record_rejection("scholarship", app_id, info, note, data.get("tag"))
        interaction.push(target, "application", f"被退件：獎助學金 {app['scholarship_name']}", f"原因：{note}", info["link"], f"scholarship:{app_id}")
    else:
        interaction.push(target, "application", f"已核准：獎助學金 {app['scholarship_name']}", "歡迎給這次申請一個評分", info["link"],
                         f"scholarship:{app_id}")
    message = (f"已核准並蓋上電子章（{stamp['no']}）" if stamp else "已退回") + ("，已通知學生" if notified else "")
    return jsonify({"status": "success", "message": message, "data": public_view(get_application(app_id))}), 200


# ---------- 申請表範本 (空白表 / 填寫範例 + 示範印章) ----------

# 填寫範例用的虛構資料；示範章與浮水印都標「範例」，避免被當成真的文件
SAMPLE_STUDENT = {"full_name": "王小明", "student_id": "S000000", "class_name": "資管系二年甲班", "dept_name": "資訊管理系",
                  "phone": "0912-345-678", "email": "s000000@g.ukn.edu.tw", "address": "臺北市內湖區康寧路三段 75 巷 137 號"}


@bp.route("/scholarship/<int:sch_id>/form-template", methods=["GET"])
def form_template(sch_id):
    """?mode=blank (預設，學生登入時帶入自己的基本資料) 或 ?mode=sample (填寫範例 + 示範章)；可列印或存成 PDF"""
    denied = _auth(("學生", "家長") + STAFF)
    if denied:
        return denied
    sch = next((s for s in deps.load_scholarships() if int(s["id"]) == sch_id), None)
    if not sch:
        abort(404)
    sample = request.args.get("mode") == "sample"
    if sample:
        student = SAMPLE_STUDENT
    elif session.get("role") in ("學生", "家長") and session.get("student_id"):
        student = {**(deps.load_student(session["student_id"]) or {}), "student_id": session["student_id"]}
    else:
        student = {}
    return render_template("scholarship_form_template.html", sch=sch, docs=required_docs(sch), sample=sample,
                           student=student, office=office_name(sch),
                           limits={"max_mb": MAX_FILE_MB, "max_files": MAX_FILES, "max_total_mb": MAX_TOTAL_MB})


# ---------- 核定通知 (電子章) 與查驗 ----------

@bp.route("/scholarship/applications/<int:app_id>/certificate", methods=["GET"])
def certificate(app_id):
    denied = _auth(("學生", "家長") + STAFF)
    if denied:
        return denied
    app = get_application(app_id)
    if not app or not _can_view(app) or app["status"] != APPROVED or not app["stamp"]:
        abort(404)
    student = deps.load_student(app["student_id"]) or {}
    return render_template("scholarship_certificate.html", app=app, stamp=app["stamp"], student=student)


@bp.route("/api/scholarships/stamp/<code>", methods=["GET"])
def verify_stamp(code):
    """任何人拿到核定通知都能查驗；只回傳遮蔽後的姓名，不回傳學號與文件"""
    code = code.strip().upper()
    app = next((a for a in load_applications() if a["status"] == APPROVED and (a["stamp"] or {}).get("code") == code), None)
    # 用核章當時的單位驗：承辦單位之後有調整，以前核的章仍然有效
    if not app or make_stamp(app, app["stamp"]["by"], app["stamp"]["at"], app["stamp"]["office"])["code"] != code:
        return jsonify({"status": "success", "valid": False, "message": "查無此驗證碼，或文件內容已被變更"}), 200
    name = (deps.load_student(app["student_id"]) or {}).get("full_name") or ""
    masked = name[:1] + "○" * max(len(name) - 2, 0) + (name[-1:] if len(name) > 1 else "")
    return jsonify({"status": "success", "valid": True, "no": app["stamp"]["no"], "office": app["stamp"]["office"],
                    "scholarship_name": app["scholarship_name"], "student_name": masked, "approved_at": app["stamp"]["at"]}), 200
