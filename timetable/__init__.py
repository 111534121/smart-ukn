"""全校班級課表 (115-1)：課表查詢 (校園生活) 與補課找時間 (老師用)。

資料：timetable/data/class_schedule_1151.json (tools/build_class_schedule.py 從試算表「全校班級課表1151」產生，
      20 個學制科系、205 個班別、1,901 段課)；節次時間在 timetable/data/periods.json。
      每學期一個檔 (class_schedule_學期碼.json)，開學後自動換成新學期，不用改程式。
- 課表查詢：任一班級、老師、教室的課表；備註是「分組或選修用的班別」「開課單位」「跟某班課表完全一樣」時一併提示
- 補課找時間：選要補課的班級 (可多選、跨科系跨年級) → 列出這些班級和老師本人都沒課的時段 (週一～週五第 1～10 節)，
  可再篩「有空教室」。自習／班週會／教師諮詢時間另外標「需跟導師確認」，跟完全空堂分開，也可以只看完全空堂。
  選定後由前端帶到既有的停調課通知發布。
- 權限：課表是官網公開資料，查詢不用登入；補課找時間限老師、行政人員 (老師只能用自己的課表)
"""
import json
import os
import re
from datetime import date

from flask import Blueprint, request

from campus.common import current_user, error, ok, require

bp = Blueprint("timetable", __name__)

HERE = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(HERE, "data")
PERIODS_FILE = os.path.join(HERE, "data", "periods.json")
WEEKDAY_TEXT = ["", "一", "二", "三", "四", "五", "六", "日"]
SOFT_WORDS = ("自習", "班週會", "教師諮詢")  # 這類時段沒有正式上課，但不是真的空堂：要跟導師確認才能拿來補課
MAX_CLASSES = 12
MAX_QUERY_LEN = 40

_cache = {}


def _load(path):
    mtime = os.path.getmtime(path)
    hit = _cache.get(path)
    if not hit or hit[0] != mtime:
        with open(path, encoding="utf-8") as f:
            _cache[path] = (mtime, json.load(f))
    return _cache[path][1]


def semester_code(today=None):
    """今天是哪個學期：115 學年度第 1 學期 → 1151。8 月到隔年 1 月是第 1 學期，2 月到 7 月是第 2 學期"""
    today = today or date.today()
    if today.month >= 8:
        return (today.year - 1911) * 10 + 1
    return (today.year - 1912) * 10 + (1 if today.month == 1 else 2)


def schedule_files():
    """{學期碼: 檔案路徑}"""
    found = {}
    for name in os.listdir(DATA_DIR):
        m = re.fullmatch(r"class_schedule_(\d{3}[12])\.json", name)
        if m:
            found[int(m.group(1))] = os.path.join(DATA_DIR, name)
    return found


def data_file(today=None):
    """現在要用的課表檔：已經開始的學期裡最新的一份。下學期課表可以先放進來，開學後才會換過去"""
    files = schedule_files()
    started = [code for code in files if code <= semester_code(today)]
    return files[max(started) if started else min(files)]


def rows():
    return _load(data_file())["rows"]


def semester():
    return _load(data_file()).get("semester", "")


def periods():
    return _load(PERIODS_FILE)


def period_time(weekday, period):
    """(開始, 結束) 或 None (時間待確認)"""
    cfg = periods()
    table = cfg["weekend"] if weekday >= 6 else cfg["weekday"]
    if period in cfg.get("unconfirmed", []):
        return None
    t = table.get(str(period))
    return tuple(t) if t else None


def time_text(weekday, start, end):
    a, b = period_time(weekday, start), period_time(weekday, end)
    if not a or not b:
        return "時間待確認"
    return f"{a[0]}–{b[1]}"


def is_soft(row):
    return any(w in row["course_name"] for w in SOFT_WORDS)


def note_hints(note):
    """備註 → 查詢時顯示的提示"""
    hints = []
    if not note:
        return hints
    if "開課單位" in note:
        hints.append("這是開課單位（通識、體育等），不是一般班級")
    if "分組或選修" in note:
        hints.append("課很少，可能是分組或選修用的班別")
    m = re.search(r"跟同年級\s*(.+?)\s*課表完全一樣", note)
    if m:
        hints.append(f"跟同年級 {m.group(1)} 課表完全一樣")
    return hints


def _plain_name(full_name):
    return str(full_name or "").replace("老師", "").strip()


def class_index():
    """班級清單 (依學制分組)：[{label, class_name, program, grade, section, hints, day}]"""
    seen = {}
    for r in rows():
        c = seen.setdefault(r["class_label"], {
            "label": r["class_label"], "class_name": r["class_name"], "program": r["program"],
            "grade": r["grade"], "section": r["section"], "hints": note_hints(r["note"]), "count": 0,
            # 日間部：五專、日間學士 (A 開頭)；夜間、在職、週末班一起匯入但補課功能不特別處理
            "day": bool(re.match(r"^(5\d\d|A\d\d)", r["program"])),
        })
        c["count"] += 1
    return sorted(seen.values(), key=lambda c: (c["program"], c["grade"], "忠孝仁愛".find(c["section"]) if c["section"] in "忠孝仁愛" else 9))


def find_class(key):
    """班級：可以用官網班名 (五專資管5年級忠班) 或系統班名 (資管五忠)"""
    key = str(key or "").strip()
    return next((c for c in class_index() if key and key in (c["label"], c["class_name"])), None)


def all_teachers():
    return sorted({t for r in rows() for t in r["teachers"]})


def all_rooms():
    return sorted({r["classroom"] for r in rows() if r["classroom"]})


def _public(r):
    return {**{k: r[k] for k in ("class_label", "class_name", "weekday", "period_start", "period_end", "course_name", "classroom", "teachers")},
            "time": time_text(r["weekday"], r["period_start"], r["period_end"]), "soft": is_soft(r)}


def query(kind, q):
    q = str(q or "").strip()
    if kind == "class":
        c = find_class(q)
        if not c:
            return None, []
        return c, [_public(r) for r in rows() if r["class_label"] == c["label"]]
    if kind == "teacher":
        name = _plain_name(q)
        items = [_public(r) for r in rows() if name in r["teachers"]]
        return ({"label": name} if items else None), items
    if kind == "room":
        items = [_public(r) for r in rows() if r["classroom"] == q]
        return ({"label": q} if items else None), items
    return None, []


# ---------- 補課找時間 ----------

def _busy(items, weekday, period):
    return [r for r in items if r["weekday"] == weekday and r["period_start"] <= period <= r["period_end"]]


def common_free_slots(class_labels, teacher=None, need_room=False, weekdays=(1, 2, 3, 4, 5), day_periods=None, only_free=False):
    """這些班級 + 老師本人都沒課的時段。純函式 (測試直接呼叫)。
    回傳 [{weekday, period, time, kind: "free"|"soft", soft_classes:[原本是自習／班週會的班], soft_teacher, free_rooms:[...]}]
    kind = "soft"：原本是自習、班週會或教師諮詢時間，需跟導師確認；only_free=True 只回完全空堂"""
    day_periods = day_periods or periods().get("day_periods") or list(range(1, 11))
    data = rows()
    class_rows = [r for r in data if r["class_label"] in set(class_labels)]
    teacher_rows = [r for r in data if teacher and teacher in r["teachers"]] if teacher else []
    rooms = all_rooms()
    result = []
    for wd in weekdays:
        for p in day_periods:
            busy_classes = _busy(class_rows, wd, p)
            if any(not is_soft(r) for r in busy_classes):
                continue
            teacher_busy = _busy(teacher_rows, wd, p)
            if any(not is_soft(r) for r in teacher_busy):
                continue
            soft_classes = sorted({r["class_label"] for r in busy_classes})
            soft = bool(soft_classes or teacher_busy)
            if soft and only_free:
                continue
            slot = {"weekday": wd, "period": p, "time": time_text(wd, p, p), "kind": "soft" if soft else "free",
                    "soft_classes": soft_classes, "soft_teacher": bool(teacher_busy),
                    "soft_courses": sorted({r["course_name"] for r in busy_classes + teacher_busy})}
            if need_room:
                used = {r["classroom"] for r in _busy(data, wd, p) if r["classroom"]}
                slot["free_rooms"] = [x for x in rooms if x not in used]
                if not slot["free_rooms"]:
                    continue
            result.append(slot)
    return result


def _teacher_for(u, data):
    """老師用自己的課表；行政人員可以指定老師 (也可以不指定)"""
    if u["role"] == "老師":
        return _plain_name(u["full_name"]), None
    name = _plain_name(data.get("teacher"))[:20]
    if name and name not in all_teachers():
        return None, "課表上沒有這位老師"
    return name or None, None


@bp.route("/api/timetable/options", methods=["GET"])
def options():
    """查詢頁的選項：班級 (依學制)、老師、教室、節次時間"""
    cfg = periods()
    return ok(semester=semester(), classes=class_index(), teachers=all_teachers(), rooms=all_rooms(),
              periods={"weekday": cfg["weekday"], "weekend": cfg["weekend"], "unconfirmed": cfg.get("unconfirmed", [])},
              source=_load(data_file()).get("source", ""))


@bp.route("/api/timetable/query", methods=["GET"])
def query_api():
    kind = request.args.get("type", "class")
    q = str(request.args.get("q") or "").strip()
    if kind not in ("class", "teacher", "room"):
        return error("查詢類型只能是班級、老師或教室")
    if not q:
        return error("請輸入要查的班級、老師或教室")
    if len(q) > MAX_QUERY_LEN:
        return error(f"查詢文字最多 {MAX_QUERY_LEN} 字")
    target, items = query(kind, q)
    if not target:
        return error("查無這個班級、老師或教室的課表", 404)
    return ok(target=target, data=items, semester=semester())


@bp.route("/api/timetable/makeup-slots", methods=["POST"])
@require("老師", "行政人員")
def makeup_slots():
    """補課找時間：classes=[班名…] (官網班名或系統班名)、need_room=是否只要有空教室的時段"""
    u = current_user()
    data = request.get_json(silent=True) or {}
    raw = data.get("classes")
    if not isinstance(raw, list) or not raw:
        return error("請至少選一個要補課的班級")
    if len(raw) > MAX_CLASSES:
        return error(f"一次最多選 {MAX_CLASSES} 個班級")
    labels, unknown = [], []
    for x in raw:
        c = find_class(str(x)[:MAX_QUERY_LEN])
        (labels.append(c["label"]) if c else unknown.append(str(x)[:MAX_QUERY_LEN]))
    if unknown:
        return error("找不到班級：" + "、".join(unknown))
    teacher, problem = _teacher_for(u, data)
    if problem:
        return error(problem)
    labels = list(dict.fromkeys(labels))
    slots = common_free_slots(labels, teacher, need_room=bool(data.get("need_room")), only_free=bool(data.get("only_free")))
    free = sum(1 for s in slots if s["kind"] == "free")
    teacher_rows = [_public(r) for r in rows() if teacher and teacher in r["teachers"]]
    return ok(classes=[find_class(x) for x in labels], teacher=teacher, slots=slots, teacher_rows=teacher_rows,
              class_rows=[_public(r) for r in rows() if r["class_label"] in labels],
              free_count=free, soft_count=len(slots) - free,
              message=(f"完全空堂 {free} 個" + (f"、原本是自習／班週會 {len(slots) - free} 個 (需跟導師確認)" if len(slots) > free else ""))
              if slots else "這些班級和你沒有共同的空堂，試著少選一個班")


def init_app(app):
    app.register_blueprint(bp)
