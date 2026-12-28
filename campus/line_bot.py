"""LINE 官方帳號「自己問就回」：使用者在 LINE 輸入「我的通知」「還差幾學分」「我的課表」「我的申請」，用 reply 回覆。

- 只用 reply API (不算每月訊息額度)，這支程式沒有任何主動推播。
- 收件網址 POST /api/line/webhook：一定先核對 LINE 的簽章 (X-Line-Signature)，簽章不對就不處理。
- 資料全部用綁定帳號的身分，呼叫網站原本的 API 取得 (internal_get)：權限規則跟網站同一套，
  家長只看得到自己的孩子、老師只看得到導師班。
- 只在一對一聊天回個人資料；群組裡不回。
- 隱私：不放成績分數、身分證字號；成績預警只寫「有一則成績預警，請到網站查看」；
  請假原因、退件原因、關懷內容、家長留言內容都不放。
"""
import base64
import hashlib
import hmac
import json
import os
import re
import threading
import time
import unicodedata
import urllib.error
import urllib.request
from collections import OrderedDict
from datetime import datetime, timedelta, timezone

from flask import Blueprint, current_app, request

from . import line_binding
from .common import SCHOOL_STAFF_AND_ADMIN_ROLES, deps, error, ok, store
from .line_links import fixed_link as site_link

bp = Blueprint("line_bot", __name__)

TZ = timezone(timedelta(hours=8))
REPLY_URL = "https://api.line.me/v2/bot/message/reply"
MAX_BODY = 1024 * 1024
MAX_TEXT = 4900          # LINE 一則文字訊息上限 5000 字
NOTICE_LIMIT = 5
APPLY_LIMIT = 8
BIND_FAIL_LIMIT, BIND_FAIL_WINDOW = 5, 600   # 同一個 LINE 10 分鐘內最多輸錯 5 次代碼

CMD_NOTICE, CMD_CREDIT, CMD_SCHEDULE, CMD_APPLY = "我的通知", "還差幾學分", "我的課表", "我的申請"
COMMANDS = (CMD_NOTICE, CMD_CREDIT, CMD_SCHEDULE, CMD_APPLY)
ALIASES = {
    CMD_NOTICE: ("我的通知", "通知", "小鈴鐺", "未讀通知", "待辦", "待辦通知"),
    CMD_CREDIT: ("還差幾學分", "還差多少學分", "學分", "我的學分", "畢業進度", "畢業學分"),
    CMD_SCHEDULE: ("我的課表", "課表", "今天的課", "今天課表", "明天的課"),
    CMD_APPLY: ("我的申請", "申請", "申請進度", "我的申請進度"),
}
_COMMAND_OF = {alias: cmd for cmd, names in ALIASES.items() for alias in names}
BOUND_TEXT = "LINE 綁定完成"   # LIFF 綁定頁綁好後代使用者送出的文字，收到就回歡迎訊息
HELP_TEXT = "可以輸入：我的通知、還差幾學分、我的課表、我的申請"
TEACHER_HELP_TEXT = "可以輸入：我的通知（待簽核與提醒）、我的課表"
OFFICE_HELP_TEXT = "可以輸入：我的通知（待處理的案件）"
GRADE_TEXT = "有一則成績預警，請到網站查看"
STUDENT_ROLES = ("學生", "家長")
STAFF_ROLES = SCHOOL_STAFF_AND_ADMIN_ROLES
WEEKDAYS = "一二三四五六日"


# ---------- 設定與簽章 ----------

def _secret():
    return (os.getenv("LINE_CHANNEL_SECRET") or "").strip()


def _token():
    return (os.getenv("LINE_CHANNEL_ACCESS_TOKEN") or "").strip()


def valid_signature(body, signature):
    secret = _secret()
    if not secret or not signature:
        return False
    digest = base64.b64encode(hmac.new(secret.encode(), body, hashlib.sha256).digest())
    return hmac.compare_digest(digest, str(signature).encode("utf-8", "ignore"))


def chat_ready():
    """官方帳號的訊息真的有送到本站 (收過簽章正確的 webhook)；還沒切過來時，網站不會叫人在聊天室輸入代碼"""
    if not (_secret() and _token()):
        return False
    with store.lock:
        return bool(store.section("line_webhook", dict).get("seen_at"))


def _mark_seen():
    today = datetime.now(TZ).date().isoformat()
    with store.lock:
        info = store.section("line_webhook", dict)
        if info.get("seen_at") != today:  # 一天最多寫一次檔
            info["seen_at"] = today
            store.save()


_seen_events = OrderedDict()
_mem_lock = threading.Lock()


def _first_time(event_id):
    """LINE 沒收到回應時會重送同一個事件，只處理一次"""
    if not event_id:
        return True
    with _mem_lock:
        if event_id in _seen_events:
            return False
        _seen_events[event_id] = True
        while len(_seen_events) > 2000:
            _seen_events.popitem(last=False)
        return True


# ---------- 文字小工具 ----------

_ID_RE = re.compile(r"(?<![A-Za-z0-9])[A-Za-z][1289]\d{8}(?!\d)")
_GRADE_RE = re.compile(r"預警|不及格|分數|成績(退步|警示|太低)|\d+(\.\d+)?\s*分(?![機鐘校部組])")
_PRIVATE_RE = re.compile(r"低收|清寒|身障|身心障礙|特殊境遇|原住民|急難|貸款|減免|弱勢")


def clean(text, limit=60):
    """一行文字：去掉換行、遮住身分證字號；講到成績的整句換成固定說法"""
    text = re.sub(r"\s+", " ", str(text or "")).strip()
    if _GRADE_RE.search(text):
        return GRADE_TEXT
    text = _ID_RE.sub("（已隱藏）", text)
    return text if len(text) <= limit else text[:limit - 1] + "…"


def when(value):
    """2026-12-18 14:13 → 12/18 14:13；只有日期就只給日期"""
    m = re.match(r"\d{4}-(\d\d)-(\d\d)(?:[ T](\d\d:\d\d))?", str(value or ""))
    return "" if not m else f"{m[1]}/{m[2]}" + (f" {m[3]}" if m[3] else "")


def normalize(text):
    text = unicodedata.normalize("NFKC", str(text or ""))
    return re.sub(r"[\s。，、！？!?,.~「」『』]+", "", text)


def command_of(text):
    return _COMMAND_OF.get(normalize(text))


def days_ago(value, today):
    try:
        return (today - datetime.strptime(str(value)[:10], "%Y-%m-%d").date()).days
    except ValueError:
        return 9999


def _list(value):
    return value if isinstance(value, list) else []


# ---------- 我的通知 (跟網站小鈴鐺 static/index.html buildNotifications 同一套來源、順序、id；id 一樣，已讀狀態才對得上) ----------

PIN = {"message": 0, "absence": 1, "meeting": 2, "application": 3, "normal": 4}
LEVEL = {"urgent": 0, "warning": 1, "info": 2}
TYPE_BY_PREFIX = (("notice-", "announcement"), ("ann-", "announcement"), ("hw-", "assignment"), ("sch-", "deadline"),
                  ("schfav-", "deadline"), ("cal-", "deadline"), ("leave-", "application"), ("todo-", "application"))


class _Items(list):
    def add(self, id_, title, time_="", level="info", pin="normal", type_=None):
        self.append({"id": str(id_), "title": title, "time": time_, "level": level, "pin": pin, "type": type_})


def _server_items(items, inbox):
    for n in _list(inbox.get("data")):
        title = str(n.get("title") or "")
        back = bool(re.search("被退件|待補件", title))
        pin = "application" if n.get("type") == "comment" or back else "normal"
        if n.get("type") == "deadline":
            left = n.get("days_left") or 0
            items.add(n["id"], re.sub(r"^(剩 \d+ 天|今天截止|明天截止)：", "", title), "今天截止" if left == 0 else f"剩 {left} 天",
                      "urgent" if left <= 1 else "warning", pin, "deadline")
        else:
            items.add(n["id"], title, when(n.get("at")), "warning" if back else "info", pin, n.get("type"))


def _student_items(items, get, role, today):
    notices = _list((get("/api/campus/notices/inbox") or {}).get("data"))
    for n in [n for n in notices if not n.get("is_read")][:5]:
        items.add(f"notice-{n['id']}", f"班級通知：{n['title']}", when(n.get("created_at")),
                  {"緊急": "urgent", "重要": "warning"}.get(n.get("priority"), "info"), "message")
    dash = get("/api/student/dashboard")
    for a in _list((dash.get("assignments") or {}).get("items")):
        if a.get("overdue"):
            items.add(f"hw-{a['id']}-overdue", f"作業已逾期：{a['title']}", when(a.get("due_at")), "urgent")
        elif a.get("hours_left", 999) <= 48:
            items.add(f"hw-{a['id']}-soon", f"作業快截止：{a['title']}", when(a.get("due_at")), "warning")
        elif a.get("source") == "moodle":
            items.add(f"hw-{a['id']}-new", f"Moodle 新作業：{a['title']}", when(a.get("due_at")))
    ann = dash.get("announcements") or {}
    unread = [a for a in _list(ann.get("items")) if not a.get("is_read")]
    if unread:
        latest = max(unread, key=lambda a: str(a.get("publish_date")))
        items.add("ann-" + "_".join(str(i) for i in sorted(int(a["id"]) for a in unread)),
                  f"{ann.get('unread_count', len(unread))} 則未讀公告，最新：{latest['title']}", when(latest.get("publish_date")))
    for r in _list((dash.get("leave") or {}).get("items")):
        if r.get("status") != "待審核" and days_ago(r.get("submitted_at"), today) <= 7:
            items.add(f"leave-{r['id']}-{r['status']}", f"請假{r['status']}（{when(r.get('start_date'))}）", when(r.get("submitted_at")),
                      "warning" if r["status"] == "已退回" else "info")
    att = get("/api/student/attendance")
    for r in _list(att.get("recent_records")):
        if r.get("id") is not None and r.get("type") in ("曠課", "遲到") and days_ago(r.get("date"), today) <= 3:
            items.add(f"absence-{r['id']}", f"被記{r['type']}：{r['course_name']}", when(str(r.get("date"))[:10]),
                      "urgent" if r["type"] == "曠課" else "warning", "absence")
    if role == "學生":
        for r in _list(get("/api/campus/counseling/mine").get("recent_records")):
            if days_ago(r.get("talk_date"), today) <= 7:
                items.add(f"counsel-{r['id']}", "老師記錄了一次關懷", when(r.get("talk_date")))
    for c in _list(att.get("courses")):
        if c.get("level") not in (None, "ok"):
            banned = c["level"] == "banned"
            items.add(f"att-{c['course_name']}-{c['level']}", f"{c['course_name']} {'已達扣考門檻' if banned else '曠課接近扣考'}",
                      "本學期", "urgent" if banned else "warning")
    if role == "學生":
        for s in _list(get("/api/campus/scholarships").get("data")):
            if s.get("favorited") and not s.get("expired"):
                left = s.get("days_left")
                if left is None:  # 長期受理：沒有截止日
                    items.add(f"schfav-{s['id']}-fav", f"準備申請：{s['name']}", "長期受理", "warning")
                    continue
                items.add(f"schfav-{s['id']}-{'due' if left <= 3 else 'week' if left <= 7 else 'fav'}", f"準備申請：{s['name']}",
                          f"{when(s.get('deadline'))} 截止", "urgent" if left <= 7 else "warning")


def _retake_items(items, get):
    for r in _list(get("/api/student/retake-recommendations").get("notifications")):  # 重補修＝有科目沒過，不寫科目名稱
        items.add(r["key"], "有重補修建議，請到網站查看", "本學期",
                  "warning" if r.get("status") in ("prereq_blocked", "all_conflict") else "info")


def _calendar_items(items, get):
    for e in _list(get("/api/calendar/now").get("ongoing")):
        left = e.get("days_left")
        if left is not None and 3 < left <= 7:
            items.add(f"cal-{e['id']}-week", f"快截止：{e['event_name']}", f"剩 {left} 天", "warning")


def _staff_items(items, alerts):
    """老師、行政人員的待辦。學生的預警、關懷、家長留言只寫件數，不寫是誰、什麼事"""
    for a in alerts:
        kind, title = a.get("type", ""), str(a.get("title") or "")
        name = re.split(r"[ ：]", title, maxsplit=1)[0]
        safe = {
            "預警": "有學生成績預警，請到網站查看",
            "關懷": "有關懷追蹤到期，請到網站查看",
            "家長留言": "有家長留言還沒回覆",
            "請假": f"{name} 請假，等你審核",
            "獎助學金": f"{name} 的獎助學金申請，等你審核",
            "行政案件": f"{name} 的行政案件待處理",
            "宿舍": f"{name} 的宿舍申請，等你審查",
        }.get(kind)
        if safe is None:
            safe = "有一件線上申請等你簽核" if _PRIVATE_RE.search(title) else title
        items.add(f"todo-{a['key']}", safe, when(a.get("at")), "warning" if kind == "預警" else "info")


def _meeting_items(items, get):
    for m in _list(get("/api/campus/meetings").get("data")):
        if m.get("is_host") or m.get("is_past"):
            continue
        state = "cancel" if m.get("status") == "已取消" else "open" if m.get("is_open") else "invite"
        label = {"cancel": "會議已取消", "open": "會議可以進入了", "invite": "會議邀請"}[state]
        items.add(f"meet-{m['id']}-{state}", f"{label}：{m['title']}", when(m.get("start_at")),
                  {"cancel": "warning", "open": "urgent"}.get(state, "info"), "meeting")


def collect_notifications(get, role, today):
    inbox = get("/api/notifications")
    prefs, read = inbox.get("prefs") or {}, set(inbox.get("read_ids") or [])
    items = _Items()
    _server_items(items, inbox)
    if role in STUDENT_ROLES:
        _student_items(items, get, role, today)
    else:
        _staff_items(items, _list(get("/api/staff/alerts").get("data")))
    _calendar_items(items, get)
    if role in STUDENT_ROLES:
        _retake_items(items, get)
    _meeting_items(items, get)
    out = []
    for n in items:
        kind = n["type"] or next((t for p, t in TYPE_BY_PREFIX if n["id"].startswith(p)), "other")
        if prefs.get(kind, True) is not False:
            out.append({**n, "read": n["id"] in read})
    out.sort(key=lambda n: (PIN[n["pin"]], LEVEL[n["level"]]))
    return out


def _merge_same(items):
    """同一句話只列一次，後面寫件數 (例如 3 位學生成績預警)"""
    merged = OrderedDict()
    for n in items:
        title = clean(n["title"])
        # 老師那邊的「有學生成績預警」本來就是固定說法，不要再被換成學生版的句子
        if n["title"].startswith("有學生成績預警"):
            title = n["title"]
        row = merged.setdefault(title, {"title": title, "time": n["time"], "read": True, "count": 0})
        row["count"] += 1
        row["read"] = row["read"] and n["read"]
    return list(merged.values())


def reply_notice(ctx):
    get, role, site = ctx["get"], ctx["role"], ctx["site"]
    student = role in STUDENT_ROLES
    items = collect_notifications(get, role, ctx["now"].date())
    unread = sum(1 for n in items if not n["read"])
    head = f"{ctx['whose']}的通知" if student else "我的通知（待簽核與提醒）"
    lines = [f"🔔 {head}　" + (f"{unread} 則未讀" if unread else "沒有未讀")]
    rows = _merge_same(items)
    if student and get("/api/student/early-warning").get("warning_level") in ("warning", "critical"):
        rows = [r for r in rows if r["title"] != GRADE_TEXT]
        lines.append(f"⚠️ {GRADE_TEXT}")
    for n in rows[:NOTICE_LIMIT]:
        count = f"（{n['count']} 件）" if n["count"] > 1 else ""
        lines.append(f"{'・' if n['read'] else '●'} {n['title']}{count}" + (f"　{n['time']}" if n["time"] else ""))
    if not rows:
        lines.append("目前沒有通知。" if student else "目前沒有待處理的事項。")
    backend = role in STAFF_ROLES and role not in ("管理員", "系統管理員") and not ctx["dorm"]
    return "\n".join(lines + ["", "到網站看全部：", site_link(site, '/staff-admin') if backend else site_link(site, '/#notif-center')])


# ---------- 還差幾學分 ----------

def reply_credit(ctx):
    get, site = ctx["get"], ctx["site"]
    if ctx["role"] not in STUDENT_ROLES:
        return "「還差幾學分」是學生和家長用的。\n" + ctx["help"]
    g = get("/api/learning/indicators").get("graduation") or {}
    lines, link = [f"🎓 {ctx['whose']}的畢業進度"], ["", "看學習指標：", site_link(site, '/#indicators')]
    if not g.get("available"):
        return "\n".join(lines + ["目前還沒有修課資料。"] + link)
    lines.append(f"已修 {g['earned']} 學分，畢業要 {g['threshold']} 學分")
    lines.append(f"還差 {g['remaining']} 學分" if g["remaining"] else "總學分已經修滿")
    cats = _list(g.get("categories"))
    if not cats:  # 這一屆沒有修業科目表：改用「畢業門檻」頁的類別
        cats = _list((get("/api/student/graduation/dashboard").get("credits") or {}).get("breakdown"))
    lacking = sorted((c for c in cats if c.get("remaining")), key=lambda c: -c["remaining"])
    if lacking:
        lines += ["", "還缺的類別："] + [f"・{c['category']}：還差 {c['remaining']} 學分" for c in lacking[:8]]
    elif cats:
        lines.append("各類別都修滿了。")
    return "\n".join(lines + link)


# ---------- 我的課表 ----------

def _holiday_name(day):
    try:
        from .calendar_ext import load_holidays
        h = load_holidays(day.year).get(day.isoformat())
        return h["name"] if h and h.get("is_holiday") else ""
    except Exception:
        return ""


def _day_lines(label, day, rows, periods):
    head = ["", f"{label} {day.month}/{day.day}（{WEEKDAYS[day.isoweekday() - 1]}）"]
    holiday = _holiday_name(day)
    if holiday:
        return head + [f"放假：{holiday}"]
    lines = []
    for r in sorted(rows, key=lambda r: int(r["period_start"])):
        first, last = int(r["period_start"]), int(r["period_end"])
        start = (periods.get(str(first)) or periods.get(first) or ("", ""))[0]
        end = (periods.get(str(last)) or periods.get(last) or ("", ""))[1]
        extra = "　".join(x for x in (r.get("class_name") or "", r.get("classroom") or "") if x)
        lines.append(f"・{start}–{end} {r['course_name']}" + (f"　{extra}" if extra else ""))
    return head + (lines or ["沒有課"])


def reply_schedule(ctx):
    role, site, today = ctx["role"], ctx["site"], ctx["now"].date()
    if role in STUDENT_ROLES:
        data = ctx["get"]("/api/student/week-schedule")
        link = site_link(site, '/#timetable')
        if not data.get("periods"):
            return f"🗓️ 目前查不到課表。\n\n到網站看課表：\n{link}"
        periods, head = data["periods"], f"🗓️ {ctx['whose']}的課表"
        # 班級不重複寫，只留教室
        week = [{**r, "class_name": ""} for r in _list(data.get("data"))]

        def of(day):
            return [r for r in week if int(r["weekday"]) == day.isoweekday()]
    elif role == "老師":
        from .facilities import PERIODS
        periods, head, link = PERIODS, "🗓️ 我的授課", site_link(site, '/#my-schedule')

        def of(day):
            return line_binding._teacher_today_classes(ctx["user"], day.isoweekday())
    else:
        return "這個帳號沒有課表。\n" + ctx["help"]
    lines = [head]
    for label, day in (("今天", today), ("明天", today + timedelta(days=1))):
        lines += _day_lines(label, day, of(day), periods)
    return "\n".join(lines + ["", "看整週：", link])


# ---------- 我的申請 ----------

# 老師關卡只寫身分 (不寫老師姓名、分機等個人資料)；先比對較長的名稱 (「指導老師」不能被當成「導師」)
TEACHER_STAGE_WHO = (("指導老師", "指導老師"), ("任課", "任課老師"), ("科主任", "科主任"), ("導師", "班導"))


def stage_waiter(stage):
    """這一關等誰簽核：老師關卡寫身分 (班導、任課老師、科主任…)，處室關卡寫處室 (例：教務處註冊組)，家長關卡寫家長"""
    name, who = str(stage.get("name") or ""), stage.get("role")
    if who == "家長":
        return "家長"
    if who == "老師":
        return next((label for key, label in TEACHER_STAGE_WHO if key in name), "老師")
    if who in ("行政人員", "教職員"):
        from applications import STAGE_OFFICES
        for keys, parent, group in STAGE_OFFICES:
            if any(k in name for k in keys):
                return "資管科辦" if parent.startswith("資訊管理科") else f"{parent}{group}"
        for tail in ("簽章", "核備", "審核", "簽核"):
            name = name[:-len(tail)] if name.endswith(tail) else name
        return name or "承辦單位"
    return ""


def collect_applications(get, role):
    rows = []

    def add(name, stage):
        rows.append(f"・{clean(name, 40)}\n　→ {clean(stage, 70)}")

    for a in _list(get("/api/applications/mine").get("data")):
        stages, cur = _list(a.get("stages")), a.get("current_stage") or 0
        if a.get("status") == "審核中" and cur < len(stages):
            who = stage_waiter(stages[cur])
            # 科主任沒有帳號、由科辦代簽：跟網站提示一致 (applications.reviewer_label)
            by_office = "，由科辦代為送簽" if who and a.get("current_by_office") else ""
            add(a["business_name"], f"第 {cur + 1}/{len(stages)} 關：{stages[cur]['name']}" + (f"（等{who}簽核{by_office}）" if who else ""))
        elif a.get("status") == "已退回":
            add(a["business_name"], "被退回，原因請到網站看")
    for a in _list(get("/api/scholarships/applications/mine").get("data")):
        if a.get("status") == "審核中":
            add(a["scholarship_name"], "承辦單位審核中")
    for r in _list((get("/api/student/dashboard").get("leave") or {}).get("items")):
        if r.get("status") == "待審核":
            end = r.get("end_date")
            add("請假 " + when(r.get("start_date")) + (f"～{when(end)}" if end and end != r.get("start_date") else ""),
                f"等{r.get('stage_label') or '導師'}審核")
    for a in _list(get("/api/campus/dorm/mine").get("data")):
        if a.get("status") == "進行中":
            stages, cur = _list(a.get("stages")), a.get("stage") or 0
            add("宿舍申請", f"第 {cur + 1}/{len(stages)} 關：{stages[cur]}" if cur < len(stages) else "處理中")
    if role == "學生":
        status = (get("/api/internship/mine").get("data") or {}).get("status")
        if status and status not in ("草稿", "已送科助"):
            add("實習志願", "被導師退回，請到網站看" if status == "已退回" else status)
        team = (get("/api/projects/mine").get("data") or {}).get("team")
        if team:
            stage = next((s for s in _list(team.get("stages")) if s.get("key") == team.get("current_stage")), None)
            if team.get("advisor_status") != "已確認":
                add("專題分組", f"指導老師：{team.get('advisor_status')}")
            elif stage:
                add("專題審查", f"{stage['name']}：{stage['status']}")
        for c in _list(get("/api/campus/certs/mine").get("data")):
            if c.get("status") == "待審核":
                add(f"{c.get('kind') or '證照'}：{c.get('name', '')}", "等班導確認")
    return rows


def reply_apply(ctx):
    if ctx["role"] not in STUDENT_ROLES:
        return "「我的申請」是學生和家長用的；要看待簽核的案件，請輸入「我的通知」。"
    rows = collect_applications(ctx["get"], ctx["role"])
    lines = [f"📝 {ctx['whose']}進行中的申請" + (f"　{len(rows)} 件" if rows else "")]
    lines += rows[:APPLY_LIMIT] or ["目前沒有進行中的申請。"]
    if len(rows) > APPLY_LIMIT:
        lines.append(f"還有 {len(rows) - APPLY_LIMIT} 件，請到網站看。")
    return "\n".join(lines + ["", "到網站看申請：", f"{ctx['site']}/#checklist"])


HANDLERS = {CMD_NOTICE: reply_notice, CMD_CREDIT: reply_credit, CMD_SCHEDULE: reply_schedule, CMD_APPLY: reply_apply}


# ---------- 綁定、歡迎、訪客 ----------

def bind_prompt(site):
    return (f"請先到網站「全部功能」綁定 LINE：\n{site_link(site, '/#allservices')}\n\n"
            "登入網站 → 全部功能 → 綁定 LINE，把 6 位數代碼傳來這裡就完成。")


def help_for(role):
    return TEACHER_HELP_TEXT if role == "老師" else OFFICE_HELP_TEXT if role in STAFF_ROLES else HELP_TEXT


def commands_for(role):
    return (CMD_NOTICE, CMD_SCHEDULE) if role == "老師" else (CMD_NOTICE,) if role in STAFF_ROLES else COMMANDS


def help_text(site, role=None):
    return f"{help_for(role)}\n\n其他問題用智慧搜尋：\n{site_link(site, '/#assistant')}"


def welcome_bound(site, role):
    what = {CMD_NOTICE: "最近 5 則通知" if role in STUDENT_ROLES else "待簽核與提醒", CMD_CREDIT: "畢業進度",
            CMD_SCHEDULE: "今天和明天的課", CMD_APPLY: "進行中的申請到哪一關"}
    lines = ["✅ LINE 綁定完成", "", "按下面的按鈕，或直接輸入："] + [f"・{c}：{what[c]}" for c in commands_for(role)]
    # 12/28 起 LINE 選單只有學生專區、訪客專區；老師、行政人員沒有選單按鈕，直接輸入指令
    menu_hint = "下方選單的「學生專區」也有這些按鈕。" if role in STUDENT_ROLES else "直接輸入上面的字就會回覆你。"
    return "\n".join(lines + ["", menu_hint, f"其他問題用智慧搜尋：\n{site_link(site, '/#assistant')}"])


def visitor_reply(key, site):
    """圖文選單「訪客專區」的按鈕會送出這幾個詞，不用綁定就回"""
    from .info import CAMPUS_ADDRESS
    visit = f"🏫 參觀須知\n平日開放，分上午、下午兩個時段，要先預約；國定假日不開放。\n\n線上預約：\n{site_link(site, '/#visit')}"
    calendar = f"📅 校園行事曆：\n{site_link(site, '/#calendar')}"
    return {
        "訪客": visit, "參觀須知": visit,
        "交通資訊": f"🚌 康寧大學台北校區\n{CAMPUS_ADDRESS}\n\n公車、捷運與路線：\n{site_link(site, '/#traffic')}",
        "聯絡我們": f"☎️ 學校總機 02-2632-1181\n資管科：分機 282\n\n網站：\n{site_link(site, '/')}",
        "行事曆": calendar, "校園行事曆": calendar,
    }.get(key)


_bind_fails = {}


def _too_many_fails(line_user_id, add=False):
    since = time.time() - BIND_FAIL_WINDOW
    with _mem_lock:
        for key in [k for k, v in _bind_fails.items() if v[-1] < since]:
            del _bind_fails[key]
        times = [t for t in _bind_fails.get(line_user_id, []) if t >= since]
        if add:
            times.append(time.time())
            _bind_fails[line_user_id] = times
        return len(times) >= BIND_FAIL_LIMIT


# ---------- 事件 → 回覆文字 ----------

def _load_user(line_user_id):
    username = line_binding.username_for_line_user(line_user_id)
    user = deps.load_login_user(username) if username else None
    if user and user.get("role") == "教職員":  # 舊帳號：教職員已併入行政人員 (跟登入一樣)
        user["role"] = "行政人員"
    return user


def _disabled(user):
    return user.get("is_active") is not None and int(user["is_active"]) == 0


def answer(line_user_id, text, site):
    """回傳 (回覆文字, 快速按鈕要放的指令)。要在 app context 裡呼叫"""
    key = normalize(text)
    if re.fullmatch(r"\d{6}", key):
        if _too_many_fails(line_user_id):
            return "代碼輸錯太多次，請 10 分鐘後再試。", ()
        if not line_binding.bind_line_user(line_user_id, key):
            _too_many_fails(line_user_id, add=True)
            return (f"代碼不對或已經過期（代碼要在 {site} 拿，{line_binding.BIND_CODE_TTL // 60} 分鐘內有效）。"
                    f"請回網站重新按「綁定 LINE」拿新代碼：\n{site_link(site, '/#allservices')}"), ()
        role = (_load_user(line_user_id) or {}).get("role")
        return welcome_bound(site, role), commands_for(role)
    public = visitor_reply(key, site)
    if public:
        return public, ()
    user = _load_user(line_user_id)
    if not user:
        return bind_prompt(site), ()
    if _disabled(user):
        return "這個帳號已停用，請洽系統管理員。", ()
    role, command = user.get("role"), command_of(text)
    if key == normalize(BOUND_TEXT):
        return welcome_bound(site, role), commands_for(role)
    if not command:
        return help_text(site, role), commands_for(role)
    if role in STUDENT_ROLES and not user.get("student_id"):
        return "這個帳號沒有綁定學號，請洽系統管理員。", ()
    with current_app.test_request_context("/api/line/webhook"):  # 獨立的登入狀態，用完就丟，不影響任何瀏覽器
        deps.start_login_session(user, remember=False)
        cache = {}

        def get(path):  # 同一個問題裡，同一支 API 只問一次；沒有權限或出錯的當作沒資料
            if path not in cache:
                data = deps.internal_get(path)
                cache[path] = data if isinstance(data, dict) and data.get("status") != "error" else {}
            return cache[path]

        whose = "我"
        if role == "家長":
            whose = (get("/api/learning/indicators").get("student") or {}).get("full_name") or "孩子"
        ctx = {"get": get, "role": role, "site": site, "user": user, "whose": whose, "help": help_for(role),
               "now": datetime.now(TZ), "dorm": bool(user.get("can_manage_dorm"))}
        return HANDLERS[command](ctx), commands_for(role)


def build_message(text, commands=()):
    message = {"type": "text", "text": text if len(text) <= MAX_TEXT else text[:MAX_TEXT - 1] + "…"}
    if commands:
        message["quickReply"] = {"items": [{"type": "action", "action": {"type": "message", "label": c, "text": c}} for c in commands]}
    return message


def send_reply(reply_token, message):
    """LINE reply API：回覆使用者剛剛的訊息，免費、不算每月額度"""
    body = json.dumps({"replyToken": reply_token, "messages": [message]}, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(REPLY_URL, data=body, method="POST", headers={
        "Authorization": f"Bearer {_token()}", "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=10):
            return True
    except urllib.error.HTTPError as e:
        current_app.logger.warning("LINE 回覆失敗：HTTP %s", e.code)  # 不記錄內容，避免個資進 log
    except OSError:
        current_app.logger.warning("LINE 回覆失敗：連不上 LINE")
    return False


def handle_event(event, site):
    kind, source, token = event.get("type"), event.get("source") or {}, event.get("replyToken")
    # 加好友的歡迎訊息由 LINE 官方帳號後台發，這裡不處理 follow 事件，免得重複
    if not token or kind != "message" or not _first_time(event.get("webhookEventId")):
        return
    message, user_id = event.get("message") or {}, source.get("userId")
    text = str(message.get("text") or "")[:500] if message.get("type") == "text" else ""
    if source.get("type") != "user" or not user_id:
        if command_of(text):  # 群組裡不放個人資料
            send_reply(token, build_message("為了保護個資，請加官方帳號好友，在一對一聊天裡問我。"))
        return
    try:
        reply = answer(user_id, text, site)
    except Exception:
        current_app.logger.exception("LINE 指令處理失敗")
        reply = f"系統忙線中，請稍後再試，或到網站查看：\n{site_link(site, '/')}", ()
    send_reply(token, build_message(*reply))


def _handle_all(app, events, site):
    with app.app_context():
        for event in events:
            try:
                if isinstance(event, dict):
                    handle_event(event, site)
            except Exception:
                app.logger.exception("LINE 事件處理失敗")


@bp.route("/api/line/webhook", methods=["POST"])
def webhook():
    if not (_secret() and _token()):
        return error("LINE 官方帳號回覆功能尚未設定", 503)
    if (request.content_length or 0) > MAX_BODY:
        return error("內容太大", 413)
    body = request.get_data()
    if not valid_signature(body, request.headers.get("X-Line-Signature")):
        return error("簽章不正確", 401)
    try:
        events = json.loads(body.decode("utf-8")).get("events") or []
    except (ValueError, AttributeError):
        return error("格式錯誤", 400)
    if not isinstance(events, list):
        return error("格式錯誤", 400)
    _mark_seen()
    from .site_pages import site_url
    app, site = current_app._get_current_object(), site_url()
    if app.config.get("TESTING"):
        _handle_all(app, events, site)
    elif events:  # LINE 要求很快回 200，查資料放到背景做
        threading.Thread(target=_handle_all, args=(app, events, site), daemon=True).start()
    return ok()
