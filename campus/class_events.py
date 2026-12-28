"""班導和資管科助共用的報名檢視。班別只從後端取得。"""
import json
import re
from pathlib import Path

from flask import current_app, request, session

from . import events_store as db

ROOMS = ("資五忠", "資五孝")


def room_name(value):
    return {"資管五忠": "資五忠", "資管五孝": "資五孝"}.get(value, value)


def local_assistant():
    """資管科助：本機的科助帳號；或資料庫帳號 cs (12/22 用 set_password.py 建好、密碼本人設定，公開網址也能進科助工作台)。
    示範用的「科助示範」(免密碼) 和 demo_assistant_cs (預設密碼) 仍只限本機"""
    if (session.get("username"), session.get("role")) == ("cs", "科助") and int(session.get("user_id") or 0) > 0:
        return True
    return (request.remote_addr == "127.0.0.1"
            and request.host.split(":")[0] in ("127.0.0.1", "localhost")
            and not request.headers.get("X-Forwarded-For")
            and not request.headers.get("Forwarded")
            and request.headers.get("Sec-Fetch-Site", "same-origin") == "same-origin"
            and (session.get("username"), session.get("role")) in
            {("cs", "科助示範"), ("cs", "科助"), ("demo_assistant_cs", "科助")})


def scoped_role():
    return session.get("role") in ("老師", "科助示範") or (
        session.get("role") == "科助" and session.get("username") in ("cs", "demo_assistant_cs"))


def scope():
    """這個人可以看哪些班的報名；資料庫查不到 (例如離線備援的 SQLite 還沒建表) 就當作沒有權限，不要 500"""
    try:
        return _scope()
    except Exception:
        current_app.logger.exception("查班級報名權限失敗，先當作沒有權限")
        return [], {}


def _scope():
    import admin_db
    if local_assistant():
        rooms = list(ROOMS)
    elif session.get("role") == "老師" and session.get("advised_class"):
        active = admin_db.query_db(
            "SELECT advised_class FROM users WHERE username=%s AND role='老師' AND is_active=1",
            (session["username"],))
        if not active or active[0]["advised_class"] != session["advised_class"]:
            return [], {}
        rooms = [room_name(session["advised_class"])]
    else:
        return [], {}

    aliases = rooms + ["資管"+r[1:] for r in rooms if r in ROOMS]
    rows = admin_db.query_db(
        "SELECT student_id,class_name FROM students WHERE class_name IN (" +
        ",".join(["%s"] * len(aliases)) + ")", tuple(aliases))
    ids = {str(r["student_id"]).strip().upper(): room_name(r["class_name"]) for r in rows}
    import os
    path = Path(os.getenv("MIDTERM_DEMO_DIR") or (Path(current_app.root_path) / "data")) / "im-5a.json"
    if path.exists() and set(rooms).intersection(ROOMS):
        for row in json.loads(path.read_text(encoding="utf-8")):
            sid = str(row["id"]).strip().upper()
            if "資五忠" in rooms:
                ids[sid] = "資五忠"
            else:
                ids.pop(sid, None)
    return rooms, ids


def visible(registrations):
    if not scoped_role():
        return registrations
    _, ids = scope()
    return [r for r in registrations if str(r["student_id"]).strip().upper() in ids]


def overview(ids):
    events = {e["id"]: e for e in db.all_events()}
    result = []
    for r in db.all_registrations():
        sid = str(r["student_id"]).strip().upper()
        event = events.get(r["event_id"])
        if sid not in ids or not event:
            continue
        title = event["title"]
        contest = re.search(r"競賽|比賽|大賽|錦標賽|挑戰賽|盃賽|黑客松|hackathon|competition|contest", title, re.I)
        result.append(dict(room=ids[sid], student_id=sid, name=r["full_name"],
                           title=title, kind="比賽" if contest else "活動",
                           date=str(event["event_date"]), registered=str(r["created_at"])[:16],
                           status="活動取消" if event.get("cancelled") else r["status"],
                           attended=bool(r.get("checked_in"))))
    return sorted(result, key=lambda r: r["registered"], reverse=True)
