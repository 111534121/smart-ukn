"""班會紀錄 (12/24 官網學生專區 7/8)。

擴充既有的「班級通知」分頁與表現紀錄的「幹部」資料 (campus/records.py)：
- 班級幹部 (這學期在表現紀錄登記為班長、副班長、各股長的學生；課程小老師不算) 填寫自己班的班會紀錄
- 同班同學可以看自己班「導師已核閱」的紀錄
- 班導 (users.advised_class) 核閱自己導師班的紀錄：核閱 (可寫導師意見) 或退回修改 (要寫原因)
- 學生事務處承辦人 (工作台分派在學生事務處，住宿管理除外) 與管理員看得到全部班級，也看得到「對學校的建議」
被退回的紀錄由幹部修改後重新送出；還沒核閱的紀錄填寫的幹部可以刪除。
資料存在 campus_store.json 的 class_meeting_records。
"""
from datetime import date, datetime, timedelta

from flask import Blueprint, request

from .common import STAFF_ROLES, all_students, current_user, deps, error, next_id, now_str, ok, require, store

bp = Blueprint("campus_class_meetings", __name__)

PENDING, APPROVED, RETURNED = "待導師核閱", "已核閱", "退回修改"
TEXT_LIMITS = {"topic": 60, "chair": 20, "discussion": 1000, "resolutions": 1000, "suggestions": 500}
COMMENT_MAX = 300
ADMIN_ROLES = ("管理員", "系統管理員")

DEMO_RECORDS = [{
    "id": 1, "class_name": "資管五忠", "semester": "115-1", "meeting_date": "2026-12-16",
    "topic": "期末考週注意事項與班級聖誕活動", "chair": "王小明", "attendance": 28, "expected": 30,
    "discussion": "1. 期末考週讀書計畫與互相借筆記。\n2. 12/24 班級聖誕交換禮物，金額上限 200 元。",
    "resolutions": "1. 由學藝股長整理各科考試範圍貼在班級群組。\n2. 交換禮物通過，康樂活動於 12/24 班會時間進行。",
    "suggestions": "希望期末考週圖書館延長開放時間。",
    "recorder_id": "S112001", "recorder_name": "王小明", "recorder_position": "班長",
    "status": APPROVED, "teacher_comment": "紀錄清楚，交換禮物注意安全與預算。", "reviewer": "彭賓鈺 老師",
    "reviewed_at": "2026-12-17 10:20:00", "created_at": "2026-12-16 13:30:00", "updated_at": "2026-12-16 13:30:00",
}]


def records():
    return store.section("class_meeting_records", lambda: [dict(r) for r in DEMO_RECORDS])


def is_affairs(user):
    """學生事務處承辦人 (住宿管理除外) 與管理員：全部班級"""
    from .office_hours import counseling_staff
    return counseling_staff(user)


def officer_position(user):
    """學生這學期擔任的班級幹部 (課程小老師不算)；不是幹部回傳 None"""
    if user.get("role") != "學生" or not user.get("student_id"):
        return None
    from .records import CLASS_POSITIONS, current_semester, load_records
    sem = current_semester()
    for r in load_records(user["student_id"]):
        if r["kind"] == "幹部" and r["semester"] == sem and r["item"] in CLASS_POSITIONS:
            return r["item"]
    return None


def student_class(user):
    sid = user.get("student_id")
    s = next((s for s in all_students() if s["student_id"] == sid), None) if sid else None
    return (s or {}).get("class_name") or user.get("class_name")


def class_size(class_name):
    return sum(1 for s in all_students() if s.get("class_name") == class_name)


def advisor_keys(class_name):
    rows = deps.fetch_db_rows("SELECT username FROM users WHERE role='老師' AND is_active=1 AND advised_class=%s", (class_name,))
    if rows is None:
        rows = [u for u in deps.users if u.get("role") == "老師" and u.get("advised_class") == class_name]
    return [{"user": f"user:{r['username']}"} for r in rows]


def viewer_scope(user):
    """(可看的班級集合或 None=全部, 看得到建議欄)"""
    if is_affairs(user):
        return None, True
    if user["role"] == "老師":
        return ({user["advised_class"]} if user.get("advised_class") else set()), True
    if user["role"] == "學生":
        c = student_class(user)
        return ({c} if c else set()), False
    return set(), False


def can_see(item, user):
    classes, _ = viewer_scope(user)
    if classes is not None and item["class_name"] not in classes:
        return False
    if user["role"] == "學生" and item["status"] != APPROVED and item["recorder_id"] != user.get("student_id"):
        return False
    return True


def view(item, user):
    _, see_suggest = viewer_scope(user)
    out = dict(item)
    if not see_suggest and item["recorder_id"] != user.get("student_id"):
        out.pop("suggestions", None)
    mine = user["role"] == "學生" and item["recorder_id"] == user.get("student_id")
    out["can_edit"] = mine and item["status"] in (PENDING, RETURNED)
    out["can_review"] = user["role"] == "老師" and user.get("advised_class") == item["class_name"] and item["status"] == PENDING
    return out


def _notify(targets, title, body, item):
    if not targets:
        return
    try:
        import interaction
        interaction.push(targets, "class_meeting", title, body, {"tab": "tab-notices", "scrollTo": f"class-meeting-{item['id']}"},
                         ref=f"class_meeting:{item['id']}", actor=current_user()["username"])
    except Exception:
        pass


def _parse(data, class_name):
    """檢查表單欄位；回傳 (欄位 dict, 錯誤訊息)"""
    vals = {k: str(data.get(k) or "").strip() for k in TEXT_LIMITS}
    for k, label in (("topic", "班會主題"), ("chair", "主席"), ("discussion", "討論事項"), ("resolutions", "決議事項")):
        if not vals[k]:
            return None, f"請填寫{label}"
    for k, n in TEXT_LIMITS.items():
        if len(vals[k]) > n:
            return None, f"內容太長 (最多 {n} 字)"
    try:
        d = datetime.strptime(str(data.get("meeting_date") or ""), "%Y-%m-%d").date()
    except ValueError:
        return None, "請選擇開會日期"
    if d > date.today():
        return None, "開會日期不能是未來的日期"
    if d < date.today() - timedelta(days=120):
        return None, "開會日期太久以前 (只收 120 天內)"
    expected = class_size(class_name)
    try:
        attendance = int(data.get("attendance"))
    except (TypeError, ValueError):
        return None, "請填寫出席人數"
    if attendance < 1 or (expected and attendance > expected):
        return None, f"出席人數要在 1～{expected or '全班'} 人之間"
    vals.update(meeting_date=d.isoformat(), attendance=attendance, expected=expected)
    return vals, None


@bp.route("/api/campus/class-meetings", methods=["GET"])
@require("學生", *STAFF_ROLES)
def list_meetings():
    u = current_user()
    classes, see_suggest = viewer_scope(u)
    want = request.args.get("class_name") or ""
    items = [view(r, u) for r in records() if can_see(r, u) and (not want or r["class_name"] == want)]
    items.sort(key=lambda r: (r["meeting_date"], r["id"]), reverse=True)
    position = officer_position(u)
    my_class = student_class(u) if u["role"] == "學生" else (u.get("advised_class") if u["role"] == "老師" else None)
    all_classes = sorted({s["class_name"] for s in all_students() if s.get("class_name")}) if classes is None else sorted(classes)
    return ok(data=items, position=position, can_write=bool(position and my_class), my_class=my_class,
              classes=all_classes, school_wide=classes is None, see_suggestions=see_suggest,
              class_size=class_size(my_class) if my_class else 0)


@bp.route("/api/campus/class-meetings", methods=["POST"])
@require("學生")
def create_meeting():
    u = current_user()
    position = officer_position(u)
    class_name = student_class(u)
    if not position or not class_name:
        return error("只有這學期登記的班級幹部可以填寫班會紀錄", 403)
    vals, msg = _parse(request.get_json(silent=True) or {}, class_name)
    if msg:
        return error(msg)
    from .records import current_semester
    with store.lock:
        items = records()
        item = {"id": next_id(items), "class_name": class_name, "semester": current_semester(), **vals,
            "recorder_id": u["student_id"], "recorder_name": u.get("full_name") or u["student_id"], "recorder_position": position,
            "status": PENDING, "teacher_comment": "", "reviewer": "", "reviewed_at": "",
            "created_at": now_str(), "updated_at": now_str()}
        items.append(item)
        store.save()
    _notify(advisor_keys(class_name), "班會紀錄待核閱", f"{class_name} {item['meeting_date']}「{item['topic']}」", item)
    return ok(data=view(item, u))[0], 201


def _find(item_id):
    return next((r for r in records() if r["id"] == item_id), None)


@bp.route("/api/campus/class-meetings/<int:item_id>", methods=["PUT"])
@require("學生")
def update_meeting(item_id):
    u = current_user()
    item = _find(item_id)
    if not item or item["recorder_id"] != u.get("student_id"):
        return error("找不到這筆班會紀錄", 404)
    if item["status"] == APPROVED:
        return error("導師已核閱，不能再修改", 409)
    vals, msg = _parse(request.get_json(silent=True) or {}, item["class_name"])
    if msg:
        return error(msg)
    resubmit = item["status"] == RETURNED
    with store.lock:
        item.update(vals, status=PENDING, updated_at=now_str())
        store.save()
    if resubmit:
        _notify(advisor_keys(item["class_name"]), "班會紀錄已修改重送", f"{item['class_name']} {item['meeting_date']}「{item['topic']}」", item)
    return ok(data=view(item, u))


@bp.route("/api/campus/class-meetings/<int:item_id>", methods=["DELETE"])
@require("學生")
def delete_meeting(item_id):
    u = current_user()
    item = _find(item_id)
    if not item or item["recorder_id"] != u.get("student_id"):
        return error("找不到這筆班會紀錄", 404)
    if item["status"] == APPROVED:
        return error("導師已核閱，不能刪除", 409)
    with store.lock:
        records().remove(item)
        store.save()
    return ok()


@bp.route("/api/campus/class-meetings/<int:item_id>/review", methods=["POST"])
@require("老師")
def review_meeting(item_id):
    u = current_user()
    item = _find(item_id)
    if not item or item["class_name"] != u.get("advised_class"):
        return error("找不到這筆班會紀錄", 404)
    if item["status"] != PENDING:
        return error("這筆紀錄目前不是待核閱", 409)
    data = request.get_json(silent=True) or {}
    action = data.get("action")
    comment = str(data.get("comment") or "").strip()
    if len(comment) > COMMENT_MAX:
        return error(f"導師意見最多 {COMMENT_MAX} 字")
    if action == "approve":
        item["status"] = APPROVED
    elif action == "return":
        if not comment:
            return error("退回請寫原因，讓幹部知道要改哪裡")
        item["status"] = RETURNED
    else:
        return error("不支援的動作")
    with store.lock:
        item.update(teacher_comment=comment, reviewer=u.get("full_name") or u["username"], reviewed_at=now_str())
        store.save()
    title = "班會紀錄導師已核閱" if action == "approve" else "班會紀錄被退回修改"
    _notify([{"user": item["recorder_id"]}], title, f"{item['meeting_date']}「{item['topic']}」" + (f"：{comment}" if comment else ""), item)
    return ok(data=view(item, u))
