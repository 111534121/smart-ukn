"""後台「老師辦公室」：新增 / 修改 / 刪除老師名錄與照片，管理員審核教職員送出的異動。

- 管理員：新增、修改、刪除直接生效，也負責核准 / 退回教職員送出的異動
- 教職員：新增、修改、刪除都先變成「待審核」，核准後才會出現在學生端「老師辦公室與目前狀態」
資料存取見 teachers_store.py。
"""
import os
import re

from flask import Blueprint, request

from . import teachers_store as db
from .common import deps, error, ok, require, current_user, now_str, store, next_id
from .facilities import PERIODS, TEACHER_OFFICES, load_buildings, load_rooms, load_schedule, _default_schedule

bp = Blueprint("campus_teacher_admin", __name__)

PHOTO_EXTENSIONS = {"png", "jpg", "jpeg", "webp"}
PHOTO_MAX_BYTES = 3 * 1024 * 1024
TIME_RE = re.compile(r"^([01]\d|2[0-3]):[0-5]\d$")


def _parse(data):
    """檢查表單欄位，回傳 (fields, 錯誤訊息)"""
    text = lambda key, limit: str(data.get(key) or "").strip()[:limit]
    fields = {"name": text("name", 50), "title": text("title", 50), "dept": text("dept", 100), "unit": text("unit", 100),
              "office": text("office", 20).upper(), "building": text("building", 10), "ext": text("ext", 30),
              "email": text("email", 100), "photo_url": text("photo_url", 255)}
    if not fields["name"]:
        return None, "請填寫老師姓名"
    if not fields["dept"] and not fields["unit"]:
        return None, "所屬科系與服務單位至少填一項"
    if fields["email"] and "@" not in fields["email"]:
        return None, "Email 格式不正確"
    if fields["building"] and fields["building"] not in {b["code"] for b in load_buildings()}:
        return None, "請從清單選擇辦公室所在大樓"
    if fields["photo_url"] and not re.fullmatch(r"/uploads/teacher_[\w.-]+", fields["photo_url"]):
        return None, "照片請用上傳按鈕上傳"
    try:
        floor = data.get("floor")
        fields["floor"] = int(floor) if floor not in (None, "") else None
    except (TypeError, ValueError):
        return None, "樓層請填數字"
    # 沒填樓層時，用辦公室代碼推算 (A410 → 4 樓)
    if fields["floor"] is None and re.fullmatch(r"[A-Z]\d{3,4}", fields["office"]):
        fields["floor"] = int(fields["office"][1])

    hours = []
    for oh in data.get("office_hours") or []:
        try:
            weekday, start, end = int(oh["weekday"]), str(oh["start"]), str(oh["end"])
        except (KeyError, TypeError, ValueError):
            return None, "可以找老師的時間格式不正確"
        if not 1 <= weekday <= 7 or not TIME_RE.match(start) or not TIME_RE.match(end) or start >= end:
            return None, "可以找老師的時間：請選星期並填寫正確的開始與結束時間"
        hours.append({"weekday": weekday, "start": start, "end": end})
    fields["office_hours"] = sorted(hours, key=lambda o: (o["weekday"], o["start"]))[:10]
    return fields, None


def _find(teacher_id):
    return next((t for t in db.all_teachers(TEACHER_OFFICES) if t["id"] == teacher_id), None)


def _name_taken(name, except_id=None):
    for t in db.all_teachers(TEACHER_OFFICES):
        if t["id"] == except_id:
            continue
        if t["name"] == name or (t.get("pending_data") or {}).get("name") == name:
            return True
    return False


def _reviewer_meta():
    u = current_user()
    return {"reviewed_by": u["full_name"] or u["username"], "reviewed_at": now_str(), "updated_at": now_str()}


def _sync_to_faculty_profile(fields, old_name=None):
    """當老師辦公室名錄已核准上線（新增／修改）時，若教師專長表 faculty_profiles 有同名老師，自動同步姓名、職稱、科系與 Email，避免兩邊顯示不一致。"""
    try:
        target_name = (old_name or fields.get("name") or "").strip()
        if not target_name:
            return
        rows = deps.fetch_db_rows("SELECT id, name, title, dept_name, email FROM faculty_profiles WHERE name = %s", (target_name,))
        if not rows:
            return
        sets, params = [], []
        if fields.get("name") and fields["name"] != rows[0]["name"]:
            sets.append("name = %s")
            params.append(fields["name"])
        if "title" in fields and fields.get("title"):
            sets.append("title = %s")
            params.append(fields["title"])
        if "dept" in fields and fields.get("dept"):
            sets.append("dept_name = %s")
            params.append(fields["dept"])
        if "email" in fields and fields.get("email") is not None and fields.get("email") != "":
            sets.append("email = %s")
            params.append(fields["email"])
        if sets:
            params.append(rows[0]["id"])
            deps.db_execute(f"UPDATE faculty_profiles SET {', '.join(sets)} WHERE id = %s", tuple(params))
    except Exception:
        pass


@bp.route("/api/admin/teachers", methods=["GET"])
@require("管理員", "行政人員")
def list_teachers():
    items = db.all_teachers(TEACHER_OFFICES)
    listed = {t["name"] for t in items}
    unlisted = sorted({s["teacher"] for s in load_schedule() if s.get("teacher") and s["teacher"] not in listed})
    return ok(data=items, my_role=current_user()["role"], unlisted_teachers=unlisted,
              buildings=[{"code": b["code"], "name": b["name"]} for b in load_buildings()],
              units=sorted({t["unit"] for t in items if t["unit"]}), depts=sorted({t["dept"] for t in items if t["dept"]}))


@bp.route("/api/admin/teachers", methods=["POST"])
@require("管理員", "行政人員")
def create_teacher():
    fields, problem = _parse(request.get_json(silent=True) or {})
    if problem:
        return error(problem)
    if _name_taken(fields["name"]):
        return error("已有同名老師的資料")
    u = current_user()
    now = now_str()
    meta = {"submitted_by": u["full_name"] or u["username"], "created_at": now, "updated_at": now}
    if u["role"] in ("管理員", "系統管理員"):
        meta.update(is_published=1, status="已核准", **_reviewer_meta())
    else:
        meta.update(is_published=0, status="待審核", pending_action="新增")
    saved = db.insert_teacher({**fields, **meta})
    if u["role"] in ("管理員", "系統管理員"):
        _sync_to_faculty_profile(fields)
    deps.write_audit_log("teacher_directory", saved["id"], "新增", after=fields)
    return ok(message="已新增並上線" if u["role"] in ("管理員", "系統管理員") else "已送出，等管理員審核後才會出現在學生端", id=saved["id"])


# 【功能：老師辦公室審核】教職員修改已上線的資料 → 存進 pending_data 等審核，學生仍看到舊資料
@bp.route("/api/admin/teachers/<int:teacher_id>", methods=["PUT"])
@require("管理員", "系統管理員", "行政人員")
def update_teacher(teacher_id):
    before = _find(teacher_id)
    if not before:
        return error("找不到該筆資料", 404)
    raw = request.get_json(silent=True) or {}
    base_src = {**before, **(before.get("pending_data") or {})} if (before.get("status") == "待審核" and before.get("pending_data")) else before
    merged_raw = dict(raw)
    if "office_hours" not in raw and base_src.get("office_hours") is not None:
        merged_raw["office_hours"] = base_src.get("office_hours")
    if "photo_url" not in raw and base_src.get("photo_url"):
        merged_raw["photo_url"] = base_src.get("photo_url")
    if "floor" not in raw and str(raw.get("office") or "").strip().upper() == str(base_src.get("office") or "").strip().upper():
        merged_raw["floor"] = base_src.get("floor")
    fields, problem = _parse(merged_raw)
    if problem:
        return error(problem)
    if _name_taken(fields["name"], teacher_id):
        return error("已有同名老師的資料")
    u = current_user()
    if u["role"] in ("管理員", "系統管理員"):
        db.update_teacher(teacher_id, {**fields, "status": "已核准", "is_published": 1, "pending_action": None, "pending_data": None, "updated_at": now_str()})
        _sync_to_faculty_profile(fields, old_name=before.get("name"))
        message = "已更新並同步至校園地圖"
    elif not before["is_published"]:
        # 還沒上線的新增申請 (含被退回的)：直接改內容，重新送審
        db.update_teacher(teacher_id, {**fields, "status": "待審核", "pending_action": "新增", "review_note": None,
                                       "submitted_by": u["full_name"] or u["username"], "updated_at": now_str()})
        message = "已更新並重新送審"
    else:
        db.update_teacher(teacher_id, {"pending_action": "修改", "pending_data": fields, "status": "待審核",
                                       "submitted_by": u["full_name"] or u["username"], "review_note": None,
                                       "updated_at": now_str()})
        message = "已送出修改，管理員核准前學生仍看到原本的資料"
    deps.write_audit_log("teacher_directory", teacher_id, "修改",
                         before={k: before.get(k) for k in fields}, after=fields)
    return ok(message=message)


@bp.route("/api/admin/teachers/<int:teacher_id>", methods=["DELETE"])
@require("管理員", "系統管理員", "行政人員")
def delete_teacher(teacher_id):
    before = _find(teacher_id)
    if not before:
        return error("找不到該筆資料", 404)
    u = current_user()
    if u["role"] in ("管理員", "系統管理員") or not before["is_published"]:
        db.delete_teacher(teacher_id)
        deps.write_audit_log("teacher_directory", teacher_id, "刪除", before={k: before.get(k) for k in db.PROFILE_FIELDS})
        return ok(message="已刪除")
    db.update_teacher(teacher_id, {"pending_action": "刪除", "pending_data": None, "status": "待審核",
                                   "submitted_by": u["full_name"] or u["username"], "review_note": None,
                                   "updated_at": now_str()})
    deps.write_audit_log("teacher_directory", teacher_id, "申請刪除", before={"name": before["name"]})
    return ok(message="已送出刪除申請，等管理員審核")


# 【功能：老師辦公室審核】管理員核准：新增上線 / 套用修改 / 刪除；退回要寫原因
@bp.route("/api/admin/teachers/<int:teacher_id>/review", methods=["POST"])
@require("管理員", "系統管理員")
def review_teacher(teacher_id):
    item = _find(teacher_id)
    if not item:
        return error("找不到該筆資料", 404)
    if item["status"] != "待審核" or not item.get("pending_action"):
        return error("這筆資料沒有待審核的異動")
    data = request.get_json(silent=True) or {}
    decision = data.get("decision")
    note = str(data.get("note") or "").strip()[:200]
    action = item["pending_action"]
    if decision == "退回":
        if not note:
            return error("退回請填寫原因，讓送出的人知道要改什麼")
        db.update_teacher(teacher_id, {"status": "退回", "pending_action": None, "pending_data": None,
                                       "review_note": f"{action}申請退回：{note}", **_reviewer_meta()})
        deps.write_audit_log("teacher_directory", teacher_id, "審核退回", after={"action": action, "note": note})
        return ok(message="已退回")
    if decision != "核准":
        return error("請選擇核准或退回")

    if action == "刪除":
        db.delete_teacher(teacher_id)
        deps.write_audit_log("teacher_directory", teacher_id, "審核核准", before={"name": item["name"]}, after={"action": "刪除"})
        return ok(message="已核准刪除")
    patch = {"status": "已核准", "is_published": 1, "pending_action": None, "pending_data": None,
             "review_note": note or None, **_reviewer_meta()}
    if action == "修改":
        patch.update(item.get("pending_data") or {})
    db.update_teacher(teacher_id, patch)
    _sync_to_faculty_profile({**item, **patch}, old_name=item.get("name"))
    deps.write_audit_log("teacher_directory", teacher_id, "審核核准", after={"action": action})
    return ok(message="已核准，學生端已更新")


@bp.route("/api/admin/teachers/photo", methods=["POST"])
@require("管理員", "行政人員")
def upload_photo():
    file_obj = request.files.get("photo")
    if not file_obj or not file_obj.filename:
        return error("請選擇照片")
    ext = file_obj.filename.rsplit(".", 1)[-1].lower() if "." in file_obj.filename else ""
    if ext not in PHOTO_EXTENSIONS:
        return error("照片請用 JPG、PNG 或 WebP 格式")
    file_obj.stream.seek(0, os.SEEK_END)
    size = file_obj.stream.tell()
    file_obj.stream.seek(0)
    if size > PHOTO_MAX_BYTES:
        return error("照片請小於 3 MB")
    head = file_obj.stream.read(12)
    file_obj.stream.seek(0)
    is_image = head.startswith(b"\xff\xd8\xff") or head.startswith(b"\x89PNG") or (head[:4] == b"RIFF" and head[8:12] == b"WEBP")
    if not is_image:
        return error("檔案內容不是圖片")
    url, _, _ = deps.save_uploaded_file(file_obj, prefix="teacher")
    if not url:
        return error("照片上傳失敗")
    return ok(url=url)


# =========================================================================
# 後台動態課表維護 (class_schedule)：老師改班級、改教室、改節次即時生效
# =========================================================================

def _deny_dorm_only_schedule():
    from .admin_cases import is_dorm_staff
    if is_dorm_staff(current_user()):
        return error("住宿管理帳號無法修改全校課表", 403)
    return None


def _parse_schedule_payload(data):
    teacher = str(data.get("teacher") or "").strip()[:50]
    class_name = str(data.get("class_name") or "").strip()[:50]
    course_name = str(data.get("course_name") or "").strip()[:100]
    classroom = str(data.get("classroom") or "").strip()[:50]
    activity_type = str(data.get("activity_type") or "class").strip()[:20] or "class"
    if not teacher:
        return None, "請填寫授課老師姓名"
    if not class_name:
        return None, "請填寫授課班級（例如：資管五忠）"
    if not course_name:
        return None, "請填寫課程名稱"
    if not classroom:
        return None, "請填寫上課教室（例如：A305）"
    try:
        weekday = int(data.get("weekday"))
        period_start = int(data.get("period_start"))
        period_end = int(data.get("period_end", period_start))
    except (TypeError, ValueError):
        return None, "星期與節次請選擇正確數字"
    if not (1 <= weekday <= 7):
        return None, "星期須介於 1（週一）～7（週日）"
    max_p = max(PERIODS.keys())
    if not (1 <= period_start <= max_p) or not (period_start <= period_end <= max_p):
        return None, f"節次須介於 1～{max_p}，且結束節次不可小於開始節次"
    return {
        "teacher": teacher,
        "class_name": class_name,
        "course_name": course_name,
        "classroom": classroom,
        "weekday": weekday,
        "period_start": period_start,
        "period_end": period_end,
        "activity_type": activity_type,
    }, None


def _schedule_using_db():
    return deps.fetch_db_rows("SELECT COUNT(*) AS n FROM class_schedule") is not None


@bp.route("/api/admin/schedules", methods=["GET"])
@require("管理員", "教職員")
def admin_list_schedules():
    denied = _deny_dorm_only_schedule()
    if denied:
        return denied
    rows = [dict(r) for r in load_schedule()]
    q_teacher = str(request.args.get("teacher") or "").strip()
    q_class = str(request.args.get("class_name") or "").strip()
    q_text = str(request.args.get("q") or "").strip().lower()

    all_teachers = sorted({t["name"] for t in db.all_teachers(TEACHER_OFFICES) if t.get("name")}
                          | {str(r.get("teacher") or "").strip() for r in rows if r.get("teacher")})
    all_classes = sorted({str(r.get("class_name") or "").strip() for r in rows if r.get("class_name")})

    filtered = []
    for r in rows:
        if q_teacher and str(r.get("teacher") or "").strip() != q_teacher:
            continue
        if q_class and str(r.get("class_name") or "").strip() != q_class:
            continue
        if q_text:
            hay = " ".join(str(r.get(k) or "") for k in ("teacher", "class_name", "course_name", "classroom")).lower()
            if q_text not in hay:
                continue
        filtered.append(r)

    filtered.sort(key=lambda s: (int(s.get("weekday") or 0), int(s.get("period_start") or 0), str(s.get("class_name") or ""), int(s.get("id") or 0)))
    rooms = [{"room_id": r["room_id"], "name": r["name"], "building": r["building"]} for r in load_rooms()]
    return ok(data=filtered, teachers=all_teachers, classes=all_classes, rooms=rooms, periods=PERIODS)


@bp.route("/api/admin/schedules", methods=["POST"])
@require("管理員", "教職員")
def admin_create_schedule():
    denied = _deny_dorm_only_schedule()
    if denied:
        return denied
    fields, problem = _parse_schedule_payload(request.get_json(silent=True) or {})
    if problem:
        return error(problem)

    if _schedule_using_db():
        res = deps.db_execute(
            "INSERT INTO class_schedule (class_name, student_id, weekday, period_start, period_end, course_name, classroom, teacher, activity_type) "
            "VALUES (%s, NULL, %s, %s, %s, %s, %s, %s, %s)",
            (fields["class_name"], fields["weekday"], fields["period_start"], fields["period_end"],
             fields["course_name"], fields["classroom"], fields["teacher"], fields["activity_type"])
        )
        if res is None:
            return error("課表寫入資料庫失敗", 500)
        saved = {"id": res["lastrowid"], "student_id": None, "allow_retake_overlap": 0, **fields}
    else:
        with store.lock:
            items = store.section("class_schedule", _default_schedule)
            saved = {"id": next_id(items), "student_id": None, "allow_retake_overlap": 0, **fields}
            items.append(saved)
            store.save()

    deps.write_audit_log("class_schedule", saved["id"], "新增", after=fields)
    return ok(message=f"已新增課表：{fields['teacher']}／{fields['class_name']}／{fields['classroom']}", data=saved, id=saved["id"])


@bp.route("/api/admin/schedules/<int:schedule_id>", methods=["PUT"])
@require("管理員", "教職員")
def admin_update_schedule(schedule_id):
    denied = _deny_dorm_only_schedule()
    if denied:
        return denied
    data = request.get_json(silent=True) or {}

    if _schedule_using_db():
        rows = deps.fetch_db_rows("SELECT * FROM class_schedule WHERE id = %s", (schedule_id,)) or []
        if not rows:
            return error("找不到該筆課表紀錄", 404)
        before = dict(rows[0])
        merged = {**before, **data}
        fields, problem = _parse_schedule_payload(merged)
        if problem:
            return error(problem)
        res = deps.db_execute(
            "UPDATE class_schedule SET class_name=%s, weekday=%s, period_start=%s, period_end=%s, "
            "course_name=%s, classroom=%s, teacher=%s, activity_type=%s WHERE id=%s",
            (fields["class_name"], fields["weekday"], fields["period_start"], fields["period_end"],
             fields["course_name"], fields["classroom"], fields["teacher"], fields["activity_type"], schedule_id)
        )
        if res is None:
            return error("課表更新資料庫失敗", 500)
        after = {**before, **fields}
    else:
        with store.lock:
            items = store.section("class_schedule", _default_schedule)
            target = next((s for s in items if int(s.get("id") or 0) == schedule_id), None)
            if not target:
                return error("找不到該筆課表紀錄", 404)
            before = dict(target)
            merged = {**before, **data}
            fields, problem = _parse_schedule_payload(merged)
            if problem:
                return error(problem)
            target.update(fields)
            after = dict(target)
            store.save()

    deps.write_audit_log("class_schedule", schedule_id, "修改",
                         before={k: before.get(k) for k in fields}, after=fields)
    return ok(message=f"已更新課表：{fields['teacher']}（{fields['class_name']} @ {fields['classroom']}），校園地圖與老師狀態已即時同步", data=after)


@bp.route("/api/admin/schedules/<int:schedule_id>", methods=["DELETE"])
@require("管理員", "教職員")
def admin_delete_schedule(schedule_id):
    denied = _deny_dorm_only_schedule()
    if denied:
        return denied

    if _schedule_using_db():
        rows = deps.fetch_db_rows("SELECT * FROM class_schedule WHERE id = %s", (schedule_id,)) or []
        if not rows:
            return error("找不到該筆課表紀錄", 404)
        before = dict(rows[0])
        if deps.db_execute("DELETE FROM class_schedule WHERE id = %s", (schedule_id,)) is None:
            return error("課表刪除失敗", 500)
    else:
        with store.lock:
            items = store.section("class_schedule", _default_schedule)
            target = next((s for s in items if int(s.get("id") or 0) == schedule_id), None)
            if not target:
                return error("找不到該筆課表紀錄", 404)
            before = dict(target)
            items[:] = [s for s in items if int(s.get("id") or 0) != schedule_id]
            store.save()

    deps.write_audit_log("class_schedule", schedule_id, "刪除",
                         before={k: before.get(k) for k in ("teacher", "class_name", "course_name", "classroom", "weekday", "period_start", "period_end")})
    return ok(message="已刪除課表紀錄")
