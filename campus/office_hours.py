"""Office Hour 與輔導老師預約 (12/24 官網學生專區)。

擴充既有的教師名錄 Office Hour (campus/facilities.py 的 office_hours，原本只顯示「可以找老師的時間」)：
學生可以直接預約老師 Office Hour 的時段 (每段 30 分鐘)，也可以預約學生輔導中心的輔導老師 (每段 50 分鐘)。
- 老師的預約：只有那位老師本人看得到、可以確認或婉拒
- 輔導老師的預約：學生事務處的承辦人 (行政案件工作台分派在學生事務處) 與管理員處理；諮商內容不寫進系統，只選大類
- 正式心理諮商仍可走學校「學生資訊系統 → 學務系統 → 諮商申請系統」
資料存在 campus_store.json 的 office_hour_bookings。
"""
from datetime import date, datetime, timedelta

from flask import Blueprint, request

from .common import current_user, deps, error, next_id, now_str, ok, require, store

bp = Blueprint("campus_office_hours", __name__)

BOOK_DAYS_AHEAD = 14
TEACHER_SLOT_MIN = 30
COUNSELOR_SLOT_MIN = 50
ACTIVE = ("待確認", "已確認")
TOPICS = ("課業問題", "專題討論", "生涯與升學", "學習困擾", "人際與情緒", "其他")
COUNSELOR_TOPICS = ("學習困擾", "生涯與升學", "人際與情緒", "其他")
NOTE_MAX = 200

# 學生輔導中心位置與分機是官網資料 (campus/facilities.py)；開放預約的時段為示範，依學輔中心公告調整
COUNSELORS = [{
    "id": "c:counselor", "kind": "counselor", "name": "學生輔導中心 輔導老師", "unit": "學生輔導中心",
    "location": "行政大樓 1 樓 學生輔導中心", "ext": "分機 440～443（心理師 432／442）",
    "office_hours": [{"weekday": d, "start": s, "end": e} for d in range(1, 6) for s, e in (("09:00", "12:00"), ("13:30", "16:30"))],
    "demo_hours": True,
}]


def bookings():
    return store.section("office_hour_bookings", list)


def _teacher_hosts():
    from . import facilities
    out = []
    names = {b["code"]: b["name"] for b in facilities.load_buildings()}
    for t in facilities.published_teachers():
        if t.get("office_hours"):
            where = " ".join(x for x in (names.get(t.get("building"), ""), t.get("office") or "") if x)
            out.append({"id": f"t:{t['name']}", "kind": "teacher", "name": t["name"], "unit": t.get("unit") or t.get("dept") or "",
                        "location": where or (t.get("office") or ""), "ext": t.get("ext") or "", "office_hours": t["office_hours"]})
    return out


def hosts():
    return _teacher_hosts() + COUNSELORS


def find_host(host_id):
    return next((h for h in hosts() if h["id"] == host_id), None)


def _no_class(day):
    try:
        from . import calendar_ext
        return bool(calendar_ext.is_no_class_day(day)[0])
    except Exception:
        return False


def slots_for(host, today=None, now=None):
    """接下來 BOOK_DAYS_AHEAD 天的可預約時段：依每週 Office Hour 切段，跳過放假日與已經過的時間"""
    now = now or datetime.now()
    today = today or now.date()
    length = timedelta(minutes=COUNSELOR_SLOT_MIN if host["kind"] == "counselor" else TEACHER_SLOT_MIN)
    step = timedelta(minutes=60) if host["kind"] == "counselor" else length  # 輔導每小時一段：談 50 分鐘、休息 10 分鐘
    taken = {(b["date"], b["start"]) for b in bookings() if b["host_id"] == host["id"] and b["status"] in ACTIVE}
    out = []
    for i in range(BOOK_DAYS_AHEAD + 1):
        day = today + timedelta(days=i)
        wd = day.isoweekday()  # 週一 = 1，跟 office_hours 的 weekday 一致
        windows = [o for o in host["office_hours"] if int(o.get("weekday") or 0) == wd]
        if not windows or _no_class(day):
            continue
        for o in windows:
            t = datetime.combine(day, datetime.strptime(o["start"], "%H:%M").time())
            end = datetime.combine(day, datetime.strptime(o["end"], "%H:%M").time())
            while t + length <= end:
                if t > now:
                    s = t.strftime("%H:%M")
                    out.append({"date": day.isoformat(), "start": s, "end": (t + length).strftime("%H:%M"),
                                "weekday": wd, "taken": (day.isoformat(), s) in taken})
                t += step
    return out


def counseling_staff(user):
    """輔導老師預約由學生事務處承辦人處理 (住宿管理除外)；管理員都可以"""
    if user["role"] in ("管理員", "系統管理員"):
        return True
    from . import admin_cases, office_catalog
    if user["role"] not in admin_cases.WORK_ROLES:
        return False
    office = office_catalog.canonical(admin_cases.assignments().get(user["username"]) or "")
    return office.startswith("學生事務處") and office != "學生事務處／住宿管理"


def teacher_name(user):
    return str(user.get("full_name") or "").replace("老師", "").strip()


def can_handle(item, user):
    if item["host_kind"] == "counselor":
        return counseling_staff(user)
    return user["role"] in ("管理員", "系統管理員") or (user["role"] == "老師" and item["host_name"] == teacher_name(user))


def _teacher_targets(name):
    rows = deps.fetch_db_rows("SELECT username FROM users WHERE role='老師' AND (full_name=%s OR full_name=%s)", (name, f"{name} 老師")) or []
    return [{"user": f"user:{r['username']}"} for r in rows if r.get("username")]


def _notify(targets, title, body):
    try:
        import interaction
        interaction.push(targets, "application", title, body, {"tab": "tab-map"})
    except Exception:
        pass


def public(item, user):
    """學生只看自己的；處理者看得到學生姓名與備註"""
    out = {**item, "can_handle": can_handle(item, user), "is_mine": item["student_id"] == user.get("student_id")}
    if item["status"] == "已確認" and (out["can_handle"] or out["is_mine"]):
        from .calendar_ext import list_my_events
        out["in_calendar"] = f"office-hour-{item['id']}" in {e.get("source") for e in list_my_events(_calendar_key(user))}
    return out


def _calendar_key(user):
    from .common import user_key
    return user_key()


@bp.route("/api/campus/office-hours/hosts", methods=["GET"])
@require()
def list_hosts():
    return ok(data=[{k: v for k, v in h.items()} for h in hosts()], topics=TOPICS, counselor_topics=COUNSELOR_TOPICS,
              days_ahead=BOOK_DAYS_AHEAD)


@bp.route("/api/campus/office-hours/slots", methods=["GET"])
@require()
def list_slots():
    host = find_host(request.args.get("host", ""))
    if not host:
        return error("找不到這位老師或沒有開放 Office Hour", 404)
    return ok(host=host, data=slots_for(host))


@bp.route("/api/campus/office-hours/book", methods=["POST"])
@require("學生")
def book():
    u = current_user()
    data = request.get_json(silent=True) or {}
    host = find_host(str(data.get("host_id") or ""))
    if not host:
        return error("請選擇老師或輔導老師")
    topic = data.get("topic")
    if topic not in (COUNSELOR_TOPICS if host["kind"] == "counselor" else TOPICS):
        return error("請選擇想談的事情")
    note = str(data.get("note") or "").strip()
    if len(note) > NOTE_MAX:
        return error(f"備註最多 {NOTE_MAX} 字")
    day, start = str(data.get("date") or ""), str(data.get("start") or "")
    with store.lock:
        slot = next((s for s in slots_for(host) if s["date"] == day and s["start"] == start), None)
        if not slot:
            return error("這個時段不在可預約範圍內 (可能已經過了或不是 Office Hour)")
        if slot["taken"]:
            return error("這個時段已經有人預約了，請換一個時段", 409)
        mine_active = [b for b in bookings() if b["student_id"] == u["student_id"] and b["status"] in ACTIVE and b["date"] >= date.today().isoformat()]
        if any(b["host_id"] == host["id"] for b in mine_active):
            return error("你已經預約過這位老師還沒到的時段，先完成或取消再約下一次", 409)
        if any(b["date"] == day and b["start"] == start for b in mine_active):
            return error("你在這個時段已經有別的預約", 409)
        items = bookings()
        item = {"id": next_id(items), "host_id": host["id"], "host_kind": host["kind"], "host_name": host["name"],
                "location": host.get("location", ""), "date": day, "start": slot["start"], "end": slot["end"],
                "student_id": u["student_id"], "student_name": u["full_name"], "class_name": u.get("class_name") or "",
                "topic": topic, "note": note, "status": "待確認", "reply": "", "handled_by": "", "created_at": now_str()}
        items.append(item)
        store.save()
    deps.write_audit_log("office_hour_bookings", item["id"], "新增", after={"host": host["name"], "date": day, "start": start})
    who = "輔導老師" if host["kind"] == "counselor" else f"{host['name']} 老師"
    if host["kind"] == "teacher":
        _notify(_teacher_targets(host["name"]), f"有學生預約你的 Office Hour：{day} {slot['start']}", f"{u['full_name']} · {topic}")
    return ok(message=f"已送出預約 ({who} {day} {slot['start']})，對方確認後會通知你", data=item)


@bp.route("/api/campus/office-hours/mine", methods=["GET"])
@require()
def mine():
    u = current_user()
    rows = [b for b in bookings() if (u["role"] == "學生" and b["student_id"] == u["student_id"]) or (u["role"] != "學生" and can_handle(b, u))]
    rows.sort(key=lambda b: (b["status"] not in ACTIVE, b["date"], b["start"]))
    return ok(data=[public(b, u) for b in rows], counseling_staff=counseling_staff(u) if u["role"] != "學生" else False)


@bp.route("/api/campus/office-hours/<int:booking_id>", methods=["POST"])
@require()
def update(booking_id):
    u = current_user()
    data = request.get_json(silent=True) or {}
    action = data.get("action")
    reply = str(data.get("reply") or "").strip()[:NOTE_MAX]
    if action not in ("cancel", "confirm", "decline"):
        return error("請選擇要做的動作")
    with store.lock:
        item = next((b for b in bookings() if b["id"] == booking_id), None)
        if not item or not (item["student_id"] == u.get("student_id") and u["role"] == "學生" or can_handle(item, u)):
            return error("找不到這筆預約", 404)
        if item["status"] not in ACTIVE:
            return error("這筆預約已經取消或婉拒了", 409)
        owner = u["role"] == "學生"
        if owner and action != "cancel":
            return error("學生只能取消自己的預約", 403)
        if action == "decline" and not reply:
            return error("婉拒請寫原因或建議的其他時間")
        if action == "confirm" and item["status"] == "已確認":
            return error("已經確認過了", 409)
        if item["date"] < date.today().isoformat():
            return error("日期已經過了，不能再修改", 409)
        before = item["status"]
        item["status"] = {"cancel": "已取消", "confirm": "已確認", "decline": "已婉拒"}[action]
        item["reply"] = reply if not owner else item["reply"]
        item["handled_by"] = u["full_name"] if not owner else item["handled_by"]
        store.save()
    deps.write_audit_log("office_hour_bookings", booking_id, "修改", before={"status": before}, after={"status": item["status"]})
    if owner:
        if item["host_kind"] == "teacher":
            _notify(_teacher_targets(item["host_name"]), f"學生取消了 Office Hour 預約：{item['date']} {item['start']}", item["student_name"])
    else:
        import interaction
        _notify([interaction.student_target(item["student_id"])], f"Office Hour 預約{item['status']}：{item['date']} {item['start']}",
                f"{item['host_name']}" + (f"：{reply}" if reply else ""))
    return ok(data=public(item, u))


# 預約確認後一鍵加入個人行事曆：沿用停調課「加入行事曆」的同一套個人行程 (calendar_ext.add_event)，不另做匯出檔
@bp.route("/api/campus/office-hours/<int:booking_id>/calendar", methods=["POST"])
@require()
def add_to_calendar(booking_id):
    from .calendar_ext import add_event, list_my_events
    u = current_user()
    item = next((b for b in bookings() if b["id"] == booking_id), None)
    if not item or not (u["role"] == "學生" and item["student_id"] == u.get("student_id") or can_handle(item, u)):
        return error("找不到這筆預約", 404)
    if item["status"] != "已確認":
        return error("對方確認後才能加入行事曆", 409)
    key, source = _calendar_key(u), f"office-hour-{item['id']}"
    if source in {e.get("source") for e in list_my_events(key)}:
        return error("已經加入過你的行事曆了", 409)
    who = item["student_name"] if u["role"] != "學生" else (item["host_name"] if item["host_kind"] == "counselor" else f"{item['host_name']} 老師")
    add_event(key, {"title": f"📅 Office Hour：{who} {item['start']}–{item['end']}", "start_date": item["date"], "end_date": item["date"],
                    "note": f"地點：{item.get('location') or '—'}\n想談：{item['topic']}", "source": source, "created_at": now_str()})
    return ok(message="已加入行事曆")
