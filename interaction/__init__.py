"""①互動服務：通知中心 (伺服器端)、申請內留言串、滿意度回饋。

資料都存在 campus_store.json (campus.common.store)，不用新增 MySQL 資料表：
  notify_inbox      [{id, targets, type, title, body, link, ref, actor, at}]   事件型通知 (申請送出/核准/退件/待補件、新留言、問題反映回覆)
  notify_reads      {使用者鍵: [已讀通知 id]}                                   已讀狀態跟著帳號走，換電腦也一樣
  notify_prefs      {使用者鍵: {類型: true/false}}                               學生自己設定要收哪些類型
  app_threads       {"application:12": {comments, need_more, reject_tag, rating}} 每一筆申請的留言串與滿意度

使用者鍵跟 campus 其他功能一樣：學生用學號，其他身分用 "user:帳號"。
通知對象 targets：{"user": 使用者鍵}、{"role": "行政人員"}、{"role": "老師", "class": 導師班}。

各申請模組用 register_thread(kind, info, is_reviewer) 告訴這裡「這張申請是誰的、誰能審」，
這裡不直接讀申請資料表，所以線上申請、獎助學金都能共用同一套留言與評分。
"""
import hashlib
import re
import uuid
from datetime import date, datetime, timedelta
from types import SimpleNamespace

from flask import Blueprint, jsonify, request, session
from markupsafe import escape

bp = Blueprint("interaction", __name__)
deps = SimpleNamespace()

TYPES = {
    "application": "申請進度",
    "project": "專題",
    "internship": "實習",
    "leave": "請假",
    "care": "學生關懷",
    "attendance": "缺曠課",
    "scholarship": "獎助學金",
    "comment": "留言",
    "deadline": "截止提醒",
    "announcement": "公告",
    "assignment": "作業",
    "meeting": "會議",
    "class_meeting": "班會",
    "feedback": "問題反映",
    "other": "其他",
}


def classify(type_, title="", ref=""):
    """12/28：鈴鐺分類細一點 (專題、實習、請假…)，資訊太多才找得到。
    呼叫端多半只寫 "application"，這裡依 ref 與標題分到專題／實習／請假；沒對到維持原類型"""
    ref, title = str(ref or ""), str(title or "")
    if type_ in ("application", "announcement", "other"):
        if ref.startswith(("project:", "project-results:")) or "專題" in title:
            return "project"
        if ref.startswith("internship:") or "實習" in title:
            return "internship"
        if type_ == "application" and ("請假" in title or "假單" in title):
            return "leave"
    return type_ if type_ in TYPES else "other"
COMMENT_MAX = 500
RATING_COMMENT_MAX = 300
INBOX_KEEP = 5000
READS_KEEP = 3000
READ_ID_MAX = 120
REMIND_DAYS = (3, 1)  # 截止前 3 天、前 1 天提醒
REVIEWER_ROLES = ("老師", "行政人員", "教職員", "管理員", "系統管理員", "內容管理人員", "處室承辦", "科助")

# 退件原因分類 (給②統計前 5 名用)；審核者可以直接點選，沒點就依文字判斷
REJECT_TAGS = ("缺少附件", "資料填寫錯誤", "不符申請資格", "文件不清楚", "逾期申請", "其他")
_TAG_WORDS = (
    ("缺少附件", ("缺", "未附", "沒附", "補附", "補件", "附件", "補上", "證明")),
    ("文件不清楚", ("模糊", "不清楚", "看不清", "解析度", "清晰")),
    ("資料填寫錯誤", ("填錯", "錯誤", "不符合格式", "格式", "漏填", "填寫")),
    ("不符申請資格", ("資格", "不符", "未達", "成績不", "條件")),
    ("逾期申請", ("逾期", "過期", "截止", "超過期限")),
)

_threads = {}  # kind -> (info(ref_id) -> dict|None, is_reviewer(ref_id) -> bool)


def init_app(app, app_deps):
    deps.__dict__.update(app_deps.__dict__)
    app.register_blueprint(bp)


def register_thread(kind, info, is_reviewer):
    """info(ref_id) 回傳 {student_id, title, status, finished, reviewers: [targets]} 或 None；
    多人共有的 (例如專題組別) 另外給 student_ids: [學號…]，組員都算申請人"""
    _threads[kind] = (info, is_reviewer)


def _store():
    from campus.common import store
    return store


def _now():
    return datetime.now()


def _ts(dt=None):
    return (dt or _now()).strftime("%Y-%m-%d %H:%M")


def _error(message, code=400):
    return jsonify({"status": "error", "message": message}), code


def classify_reason(note, tag=None):
    if tag in REJECT_TAGS:
        return tag
    text = str(note or "")
    for name, words in _TAG_WORDS:
        if any(w in text for w in words):
            return name
    return "其他"


# ---------- 目前登入者 ----------

def me():
    if "username" not in session:
        return None
    role = session.get("role")
    key = session.get("student_id") if role == "學生" and session.get("student_id") else f"user:{session['username']}"
    return {"key": key, "role": role, "class": session.get("advised_class") or "", "student_id": session.get("student_id"),
            "name": session.get("full_name") or session["username"]}


def student_target(student_id):
    return {"user": str(student_id)}


def owner_ids(info):
    """申請人學號 (專題組別是全部組員)"""
    ids = [str(x) for x in (info.get("student_ids") or []) if x]
    return ids or ([str(info["student_id"])] if info.get("student_id") else [])


def owner_targets(info):
    return [student_target(x) for x in owner_ids(info)]


OFFICE_STAFF_ROLES = ("行政人員", "教職員", "內容管理人員", "處室承辦", "科助")


def _matches(target, who):
    if "user" in target:
        return target["user"] == who["key"]
    target_role = target.get("role")
    if target_role in ("行政人員", "教職員"):
        if who["role"] not in OFFICE_STAFF_ROLES:
            return False
    elif target_role != who["role"]:
        return False
    return not target.get("class") or target["class"] == who["class"]


# ---------- 送出通知 ----------

def push(targets, type_, title, body="", link=None, ref="", actor=None):
    """targets：[{"user": 鍵} | {"role": 身分, "class"?: 導師班}]；actor：觸發者的使用者鍵 (自己不會收到)"""
    targets = [t for t in targets if t]
    if not targets:
        return None
    if actor is None:
        who = me()
        actor = who["key"] if who else ""
    item = {"id": "n" + uuid.uuid4().hex[:12], "targets": targets, "type": classify(type_, title, ref),
            "title": str(title)[:120], "body": str(body or "")[:300], "link": link or {}, "ref": str(ref)[:60],
            "actor": actor, "at": _ts()}
    s = _store()
    with s.lock:
        inbox = s.section("notify_inbox", list)
        inbox.append(item)
        del inbox[:-INBOX_KEEP]
        s.save()
    return item


def _prefs(key):
    saved = _store().data.get("notify_prefs", {}).get(key) or {}
    return {t: bool(saved.get(t, True)) for t in TYPES}


def _read_ids(key):
    return set(_store().data.get("notify_reads", {}).get(key) or [])


def _mark_read(key, ids):
    ids = [str(i)[:READ_ID_MAX] for i in ids if str(i).strip()][:600]
    if not ids:
        return 0
    s = _store()
    with s.lock:
        reads = s.section("notify_reads", dict)
        current = reads.get(key) or []
        seen = set(current)
        added = [i for i in ids if i not in seen]
        reads[key] = (current + added)[-READS_KEEP:]
        s.save()
    return len(added)


# ---------- 截止提醒 (前 3 天、前 1 天) ----------

def demo_deadlines(today):
    """展示用期限：日期跟著今天算，任何一天打開都有「剩 3 天」「明天截止」可以看。
    12/29：每個學生都會收到，所以只能放人人適用的事；不要放低收、身障等身分別 (平台不讀身分，沒有的人會被誤會)"""
    return [
        {"title": "（展示）下學期選課預選", "end_date": (today + timedelta(days=3)).isoformat(), "office": "教務處註冊組",
         "link": {"tab": "tab-plan"}},
        {"title": "（展示）操行成績優良獎學金送件", "end_date": (today + timedelta(days=1)).isoformat(), "office": "學務處課外活動組",
         "link": {"tab": "tab-scholarship"}},
    ]


_deadline_sources = []  # 其他套件的個人化期限：fn(who, today) -> [{title, end_date, office, link, remind_days?}]


def register_deadline_source(fn):
    """例如③二技升學建議的時程 (只給資管 4、5 年級)；remind_days 可以比預設的 3 天長"""
    if fn not in _deadline_sources:
        _deadline_sources.append(fn)


def deadline_items(today=None, who=None):
    today = today or date.today()
    rows = []
    try:
        rows += list(deps.load_deadlines()) if getattr(deps, "load_deadlines", None) else []
    except Exception:
        rows = []
    if who:
        for fn in _deadline_sources:
            try:
                rows += list(fn(who, today))
            except Exception:
                pass
    if demo_enabled():
        rows += demo_deadlines(today)
    out, seen = [], set()
    for r in rows:
        try:
            end = date.fromisoformat(str(r.get("end_date"))[:10])
        except ValueError:
            continue
        left = (end - today).days
        window = int(r.get("remind_days") or max(REMIND_DAYS))
        if left < 0 or left > window:
            continue
        stage = "1d" if left <= 1 else "3d" if left <= 3 else f"{window}d"
        rid = "dl-" + hashlib.sha1(f"{r['title']}|{end}".encode("utf-8")).hexdigest()[:10] + "-" + stage
        if rid in seen:
            continue
        seen.add(rid)
        when = "今天截止" if left == 0 else "明天截止" if left == 1 else f"剩 {left} 天"
        out.append({"id": rid, "type": "deadline", "title": f"{when}：{r['title']}",
                    "body": f"{r.get('office') or ''} {end.month}/{end.day} 截止".strip(), "link": r.get("link") or {"tab": "tab-calendar"},
                    "at": today.isoformat() + " 08:00", "days_left": left})
    return out


def demo_enabled():
    import os
    return os.getenv("CAMPUS_DEMO_DATA", "1").strip() != "0"


def inbox_for(who, today=None):
    items = [dict(n, _seq=i) for i, n in enumerate(_store().data.get("notify_inbox", [])) if n.get("actor") != who["key"]
             and any(_matches(t, who) for t in n.get("targets", []))]
    for n in items:
        n.pop("targets", None)
        n.pop("actor", None)
        n["type"] = classify(n.get("type"), n.get("title"), n.get("ref"))  # 舊通知 (分類變細以前存的) 也照新分類
    if who["role"] in ("學生",):
        items += deadline_items(today, who)
    # 時間只記到分鐘：同一分鐘裡後寫入的排前面 (12/27 情境 2：簽核連續完成時，
    # LINE「我的通知」只列前 5 則，舊的「已送出分組名單」排在「科主任核准」前面，學生看不到結果)
    items.sort(key=lambda n: (n["at"], n.get("_seq", -1)), reverse=True)
    for n in items:
        n.pop("_seq", None)
    return items[:200]


# ---------- 通知 API ----------

def _login():
    who = me()
    return (who, None) if who else (None, _error("請先登入", 401))


@bp.route("/api/notifications", methods=["GET"])
def list_notifications():
    who, err = _login()
    if err:
        return err
    prefs = _prefs(who["key"])
    only = request.args.get("type", "")
    items = [n for n in inbox_for(who) if prefs.get(n["type"], True)]
    if only:
        items = [n for n in items if n["type"] == only]
    reads = _read_ids(who["key"])
    for n in items:
        n["read"] = n["id"] in reads
        n["type_label"] = TYPES.get(n["type"], "其他")
    return jsonify({"status": "success", "data": items, "unread": sum(1 for n in items if not n["read"]),
                    "read_ids": sorted(reads)[-READS_KEEP:], "types": TYPES, "prefs": prefs}), 200


@bp.route("/api/notifications/read", methods=["POST"])
def read_notifications():
    """{ids: [...]} 標記這幾則；{all: true, ids?: [...]} 標記我目前所有伺服器通知 (加上前端自己算的 ids)"""
    who, err = _login()
    if err:
        return err
    data = request.get_json(silent=True) or {}
    ids = data.get("ids") or []
    if not isinstance(ids, list):
        return _error("ids 格式錯誤")
    if data.get("all"):
        ids = list(ids) + [n["id"] for n in inbox_for(who)]
    added = _mark_read(who["key"], ids)
    return jsonify({"status": "success", "message": "已全部標為已讀" if data.get("all") else "已讀", "added": added}), 200


@bp.route("/api/notifications/prefs", methods=["GET", "PUT"])
def notification_prefs():
    who, err = _login()
    if err:
        return err
    if request.method == "PUT":
        data = request.get_json(silent=True) or {}
        prefs = data.get("prefs")
        if not isinstance(prefs, dict) or any(k not in TYPES for k in prefs):
            return _error("通知類型錯誤")
        s = _store()
        with s.lock:
            s.section("notify_prefs", dict)[who["key"]] = {**_prefs(who["key"]), **{k: bool(v) for k, v in prefs.items()}}
            s.save()
    return jsonify({"status": "success", "prefs": _prefs(who["key"]), "types": TYPES}), 200


# ---------- 留言串 ----------

def _thread_key(kind, ref_id):
    return f"{kind}:{int(ref_id)}"


def get_thread(kind, ref_id):
    return dict(_store().data.get("app_threads", {}).get(_thread_key(kind, ref_id)) or {})


def all_threads():
    return {k: dict(v) for k, v in (_store().data.get("app_threads") or {}).items()}


def _update_thread(kind, ref_id, fn):
    s = _store()
    with s.lock:
        threads = s.section("app_threads", dict)
        t = threads.setdefault(_thread_key(kind, ref_id), {"comments": [], "need_more": False})
        result = fn(t)
        s.save()
        return result


def _render(text):
    """留言一律 HTML 跳脫後才換行，前端直接放 text_html 也不會執行任何標籤"""
    return str(escape(text)).replace("\n", "<br>")


def _public_comment(c):
    return {"id": c["id"], "by": c["by"], "role": c["role"], "side": c["side"], "text": c["text"],
            "text_html": _render(c["text"]), "at": c["at"], "system": bool(c.get("system")), "need_more": bool(c.get("need_more"))}


def thread_flags(kind, ref_id):
    """申請清單上的小標示：幾則留言、是否待補件、評分過沒"""
    t = get_thread(kind, ref_id)
    comments = t.get("comments") or []
    return {"comment_count": len(comments), "need_more": bool(t.get("need_more")),
            "rated": bool(t.get("rating")), "last_comment_at": comments[-1]["at"] if comments else None}


def _access(kind, ref_id):
    """回傳 (info, side, err)；side：student / reviewer"""
    who = me()
    if not who:
        return None, None, _error("請先登入", 401)
    fns = _threads.get(kind)
    if not fns:
        return None, None, _error("找不到這筆申請", 404)
    info = fns[0](ref_id)
    if not info:
        return None, None, _error("找不到這筆申請", 404)
    if who["role"] == "學生" and who["student_id"] and str(who["student_id"]) in owner_ids(info):
        return info, "student", None
    try:
        if (who["role"] in REVIEWER_ROLES or (kind == "project" and who["role"] == "科助示範")) and fns[1](ref_id):
            return info, "reviewer", None
    except Exception:
        pass
    return None, None, _error("找不到這筆申請", 404)  # 不是申請人也不是審核者：連有沒有這筆都不透露


def add_comment(kind, ref_id, text, side, info, need_more=False, system=False, tag=None):
    who = me() or {"key": "", "name": "系統", "role": ""}
    c = {"id": uuid.uuid4().hex[:10], "by": who["name"], "by_key": who["key"], "role": who["role"], "side": side,
         "text": text, "at": _ts(), "system": system, "need_more": bool(need_more and side == "reviewer")}

    def apply(t):
        t["comments"].append(c)
        del t["comments"][:-300]
        if side == "reviewer" and need_more:
            t["need_more"] = True
        elif side == "student":
            t["need_more"] = False
        if tag:
            t["reject_tag"] = tag
        return c
    _update_thread(kind, ref_id, apply)
    link = info.get("link") or {}
    if side == "reviewer":
        if need_more:
            push(owner_targets(info), "application", f"待補件：{info['title']}", text[:120], link, f"{kind}:{ref_id}")
        elif not system:
            push(owner_targets(info), "comment", f"審核者留言：{info['title']}", text[:120], link, f"{kind}:{ref_id}")
    else:
        push(info.get("reviewers") or [], "comment", f"學生留言：{info['title']}", text[:120], info.get("review_link") or link,
             f"{kind}:{ref_id}")
    return c


def record_rejection(kind, ref_id, info, note, tag=None):
    """退件：原因自動變成一則留言，並記下原因分類 (給統計)"""
    tag = classify_reason(note, tag)
    add_comment(kind, ref_id, f"退件原因（{tag}）：{note}", "reviewer", info, system=True, tag=tag)
    return tag


_SPACE = re.compile(r"[ \t　]+")


@bp.route("/api/threads/<kind>/<int:ref_id>", methods=["GET"])
def view_thread(kind, ref_id):
    info, side, err = _access(kind, ref_id)
    if err:
        return err
    t = get_thread(kind, ref_id)
    rating = t.get("rating")
    return jsonify({"status": "success", "data": {
        "title": info["title"], "status": info["status"], "side": side,
        "comments": [_public_comment(c) for c in t.get("comments") or []],
        "need_more": bool(t.get("need_more")), "max_length": COMMENT_MAX,
        "can_comment": True, "can_mark_need_more": side == "reviewer" and not info.get("finished"),
        "rating": {k: rating[k] for k in ("stars", "comment", "at")} if rating else None,
        "can_rate": side == "student" and bool(info.get("finished")) and not rating,
    }}), 200


@bp.route("/api/threads/<kind>/<int:ref_id>/comments", methods=["POST"])
def post_comment(kind, ref_id):
    info, side, err = _access(kind, ref_id)
    if err:
        return err
    data = request.get_json(silent=True) or {}
    text = data.get("text")
    if not isinstance(text, str):
        return _error("請輸入留言內容")
    text = "\n".join(_SPACE.sub(" ", line).strip() for line in text.replace("\r\n", "\n").split("\n")).strip()
    text = re.sub(r"\n{3,}", "\n\n", text)
    if not text:
        return _error("留言不能是空白")
    if len(text) > COMMENT_MAX:
        return _error(f"留言最多 {COMMENT_MAX} 字")
    recent = [c for c in get_thread(kind, ref_id).get("comments") or [] if c.get("by_key") == (me() or {}).get("key")
              and c["at"] >= _ts(_now() - timedelta(minutes=10))]
    if len(recent) >= 20:
        return _error("留言太頻繁了，請稍後再試", 429)
    c = add_comment(kind, ref_id, text, side, info, need_more=bool(data.get("need_more")) and side == "reviewer")
    return jsonify({"status": "success", "message": "已送出，對方會收到通知", "data": _public_comment(c),
                    "need_more": get_thread(kind, ref_id).get("need_more", False)}), 201


@bp.route("/api/threads/<kind>/<int:ref_id>/rating", methods=["POST"])
def rate(kind, ref_id):
    info, side, err = _access(kind, ref_id)
    if err:
        return err
    if side != "student":
        return _error("只有申請人本人可以評分", 403)
    if not info.get("finished"):
        return _error("申請完成（核准或退件）後才能評分")
    data = request.get_json(silent=True) or {}
    raw = data.get("stars")
    if isinstance(raw, bool) or not (isinstance(raw, int) or (isinstance(raw, str) and raw.strip().isdigit())):
        return _error("請選 1～5 顆星")
    stars = int(raw)
    if not 1 <= stars <= 5:
        return _error("請選 1～5 顆星")
    comment = str(data.get("comment") or "").strip()
    if len(comment) > RATING_COMMENT_MAX:
        return _error(f"意見最多 {RATING_COMMENT_MAX} 字")

    def apply(t):
        if t.get("rating"):
            return False
        t["rating"] = {"stars": stars, "comment": comment, "at": _ts(), "title": info["title"], "type": info.get("type") or info["title"],
                       "office": info.get("office") or "", "class": info.get("class") or ""}
        return True
    if not _update_thread(kind, ref_id, apply):
        return _error("這張申請已經評過分了，每張只能評一次", 409)
    return jsonify({"status": "success", "message": "謝謝你的回饋！"}), 201
