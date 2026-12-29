"""選課規劃檢查：學分夠不夠 (五專畢業 220 學分) 與撞修 (上課時間衝突、重複修習、先修未過)。

開課時段 (COURSE_OFFERINGS) 為示範資料，正式上線時改接教務系統的開課資料。
"""
import re

from flask import Blueprint, request

from .common import deps, error, ok, current_user, require, store, now_str, find_student

bp = Blueprint("campus_courses", __name__)

WEEKDAYS = ["", "一", "二", "三", "四", "五", "六", "日"]

# 每學期修課學分上下限：資管科修業科目表「教務相關規定」五專 4-5 年級為 12-28 學分 (1-3 年級為 20-32 學分)
SEMESTER_MIN_CREDITS = 12
SEMESTER_MAX_CREDITS = 28
SEMESTERS_TOTAL = 10  # 五專共 10 學期
CREDIT_LIMITS_BY_GRADE = {1: (20, 32), 2: (20, 32), 3: (20, 32), 4: (12, 28), 5: (12, 28)}
# 12/22 課務組公告「每學期學分上下限」：學制 → {年級: (下限, 上限)}。超過上限或低於下限只提示，不擋儲存
CREDIT_LIMITS_BY_PROGRAM = {
    "五專": CREDIT_LIMITS_BY_GRADE,
    "二專在職專班": {1: (9, 28), 2: (9, 28)},
    "大學部": {1: (15, 25), 2: (15, 25), 3: (15, 25), 4: (9, 25)},
    "進修學士班暨二年制在職專班": {1: (9, 25), 2: (9, 25), 3: (9, 25), 4: (9, 25)},
}
FULL_INTERNSHIP_MIN = 9  # 全學期實習：不得少於 9 學分
FULL_INTERNSHIP_WORDS = ("全學期實習", "學期校外實習", "全學期校外實習")
LIMIT_SOURCE = "課務組公告"


def program_of(class_name):
    """班級名稱 → 學制：二專在職、進修學士班／二技在職、大學部 (系、四技)，其他 (資管五忠…) 是五專"""
    c = str(class_name or "")
    if "二專" in c:
        return "二專在職專班"
    if any(w in c for w in ("進修", "進學", "二技", "在職")):
        return "進修學士班暨二年制在職專班"
    if any(w in c for w in ("大學", "四技", "學士", "系")):
        return "大學部"
    return "五專"


def is_night_class(class_name):
    """班名 → 是不是夜間學生 (含在職專班)：True／False；班名看不出來 (學士後教保專班、沒有班名…) 回傳 None，不猜"""
    c = str(class_name or "")
    if any(w in c for w in ("在職", "進修", "進學", "夜")):  # 二年制在職企管系1A、夜二視光專2A
        return True
    if c.startswith(("五專", "日學")) or re.search(r"[一二三四五][忠孝仁愛]$", c):  # 五專資管5F、日學長照系1A、資管五忠
        return False
    return None


def credit_limits(grade_level, program="五專"):
    """(下限, 上限)；不知道年級 (未登入) 時用五專 4-5 年級的 12-28；年級超出該學制 (延修) 用該學制最高年級"""
    table = CREDIT_LIMITS_BY_PROGRAM.get(program) or CREDIT_LIMITS_BY_GRADE
    try:
        g = int(grade_level)
    except (TypeError, ValueError):
        return SEMESTER_MIN_CREDITS, SEMESTER_MAX_CREDITS
    return (table.get(g) or table[max(table)]) if g > 0 else table[min(table)]


def limit_basis(grade_level, program="五專"):
    """提示用：「五專 4 年級每學期 12～28 學分（課務組公告）」"""
    lo, hi = credit_limits(grade_level, program)
    try:
        who = f"{program} {int(grade_level)} 年級"
    except (TypeError, ValueError):
        who = "未登入 (以五專 4～5 年級計)"
    return f"{who}每學期 {lo}～{hi} 學分（{LIMIT_SOURCE}）"

# 下學期 (115-2) 開課時段 (示範)：同一門課可能有多個班別。
# 只列資管科修業科目表排在「下學期」的課；時段、老師為示範值，教室代碼依資管五忠真實課表 (class_schedule) 採用的教室
# 12/17：時段改排在資管五忠課表的空堂／自習時段 (智慧選課會擋跟正式課撞堂的課)；同一時段的選修互為替代
COURSE_OFFERINGS = [
    {"offering_id": "CS102-A", "course_id": "CS102", "weekday": 1, "period_start": 3, "period_end": 5, "teacher": "朱錦文", "classroom": "C4070"},
    {"offering_id": "CS102-B", "course_id": "CS102", "weekday": 4, "period_start": 2, "period_end": 4, "teacher": "朱錦文", "classroom": "C4070"},
    {"offering_id": "CS301-A", "course_id": "CS301", "weekday": 3, "period_start": 1, "period_end": 3, "teacher": "謝樹明", "classroom": "C4110"},
    {"offering_id": "CS302-A", "course_id": "CS302", "weekday": 4, "period_start": 1, "period_end": 3, "teacher": "彭賓鈺", "classroom": "C4060"},
    {"offering_id": "CS303-A", "course_id": "CS303", "weekday": 1, "period_start": 8, "period_end": 9, "teacher": "嚴竹華", "classroom": "C3060 電腦教室"},
    {"offering_id": "CS304-A", "course_id": "CS304", "weekday": 5, "period_start": 8, "period_end": 9, "teacher": "嚴竹華", "classroom": "C3060 電腦教室"},
    {"offering_id": "CS401-A", "course_id": "CS401", "weekday": 1, "period_start": 1, "period_end": 2, "teacher": "彭賓鈺", "classroom": "C4100"},
    {"offering_id": "EN102-A", "course_id": "EN102", "weekday": 2, "period_start": 1, "period_end": 2, "teacher": "李智偉", "classroom": "C2060"},
    {"offering_id": "EN102-B", "course_id": "EN102", "weekday": 3, "period_start": 3, "period_end": 4, "teacher": "李智偉", "classroom": "C3050"},
    # 12/16：一鍵選課要有選修可以補 → 加上資管科修業科目表的專業選修 (課號、學分照 course_map；時段、老師為示範值)
    {"offering_id": "CS305-A", "course_id": "CS305", "weekday": 1, "period_start": 3, "period_end": 5, "teacher": "謝樹明", "classroom": "C4110"},
    {"offering_id": "CS306-A", "course_id": "CS306", "weekday": 4, "period_start": 2, "period_end": 4, "teacher": "嚴竹華", "classroom": "C3060 電腦教室"},
    {"offering_id": "WEB356-A", "course_id": "5344356H", "weekday": 1, "period_start": 8, "period_end": 9, "teacher": "管育潔", "classroom": "C3050"},
    {"offering_id": "WEB356-B", "course_id": "5344356H", "weekday": 5, "period_start": 8, "period_end": 9, "teacher": "管育潔", "classroom": "C3050"},
    {"offering_id": "SEC124-A", "course_id": "5344124H", "weekday": 3, "period_start": 3, "period_end": 4, "teacher": "朱錦文", "classroom": "C3060 電腦教室"},
    {"offering_id": "WIN353-A", "course_id": "5344353H", "weekday": 4, "period_start": 1, "period_end": 3, "teacher": "朱錦文", "classroom": "C3060 電腦教室"},
    {"offering_id": "GAI336-A", "course_id": "5341336H", "weekday": 1, "period_start": 8, "period_end": 9, "teacher": "彭賓鈺", "classroom": "C4100"},
    {"offering_id": "INV211-A", "course_id": "5343211H", "weekday": 5, "period_start": 8, "period_end": 9, "teacher": "顏家棟", "classroom": "C4060"},
    {"offering_id": "CRM103-A", "course_id": "5344103H", "weekday": 2, "period_start": 9, "period_end": 9, "teacher": "謝樹明", "classroom": "C4110"},
    {"offering_id": "FIN097-A", "course_id": "5343097H", "weekday": 3, "period_start": 9, "period_end": 9, "teacher": "嚴竹華", "classroom": "C4060"},
    {"offering_id": "BOT603-A", "course_id": "5345603H", "weekday": 2, "period_start": 5, "period_end": 5, "teacher": "顏家棟", "classroom": "C3050"},
    {"offering_id": "MMD220-A", "course_id": "5344220H", "weekday": 4, "period_start": 4, "period_end": 4, "teacher": "管育潔", "classroom": "C3060 電腦教室"},
    {"offering_id": "MMA397-A", "course_id": "5343397H", "weekday": 5, "period_start": 1, "period_end": 1, "teacher": "管育潔", "classroom": "C3050"},
]


def slot_text(o):
    p = f"{o['period_start']}" if o["period_start"] == o["period_end"] else f"{o['period_start']}-{o['period_end']}"
    return f"週{WEEKDAYS[o['weekday']]} 第 {p} 節"


# 12/17 老師意見：這次智慧選課排的是哪一學期；推薦只放這學期有開的課
PLAN_TERM = "115-2"
HALF_TEXT = {1: "上", 2: "下"}


def plan_term_half():
    return 2 if str(PLAN_TERM).endswith("2") else 1


def term_half(course_id, course_name, course_ids=()):
    """這門課固定在上學期 (1) 還是下學期 (2) 開；兩學期都可能開 (一學期的選修) 回傳 None。
    依據 (12/17 對過 5 位學生的成績紀錄)：
    - 課名寫 (一)/(三) 是上學期、(二)/(四) 是下學期 (例如 基礎英文(一)/(二))
    - 學校正式課號：分上下學期的整年課 (一年英文、一年數學、國文、程式設計、會計學…) 下學期課號結尾加 B，
      上學期是沒有 B 的那個 (同一課號另外有 B 的才算)"""
    name = _norm(course_name)
    if name.endswith(("(一)", "(三)")):
        return 1
    if name.endswith(("(二)", "(四)")):
        return 2
    cid = str(course_id or "")
    if cid[:-1].isdigit() and cid.endswith("B"):
        return 2
    if cid.isdigit() and f"{cid}B" in course_ids:
        return 1
    return None


def off_term_reason(half):
    target = plan_term_half()
    if half and half != target:
        return f"{HALF_TEXT[half]}學期才開的課，這次排的 {PLAN_TERM} {HALF_TEXT[target]}學期沒開"
    return None


# 錄音17 老師意見：智慧選課只顯示資管科的課 (course_map.dept_id = CS 資訊管理科)；智慧搜尋維持全校
PLAN_DEPT_ID = "CS"


# 12/29：科助現場調整開課時間 (展示「必修撞必修」怎麼處理)：存在 campus_store.json 的 course_offering_overrides
# {開課代碼: {"weekday", "period_start", "period_end", "by", "at"}}；按「恢復原時間」就刪掉
SLOT_KEYS = ("weekday", "period_start", "period_end")


def _overrides():
    return store.data.get("course_offering_overrides") or {}


def offerings_with_course():
    courses = {c["course_id"]: c for c in deps.load_course_map()}
    result = []
    moved = _overrides()
    for o in COURSE_OFFERINGS:
        if o["offering_id"] in moved:
            m = moved[o["offering_id"]]
            o = {**o, **{k: int(m[k]) for k in SLOT_KEYS}, "moved_from": slot_text(o), "moved_by": m.get("by", ""), "moved_at": m.get("at", "")}
        c = courses.get(o["course_id"])
        if not c or (c.get("dept_id") or PLAN_DEPT_ID) != PLAN_DEPT_ID:
            continue
        half = term_half(o["course_id"], c["course_name"], courses)
        result.append({**o, "course_name": c["course_name"], "credits": c["credits"],
                       "course_type": c.get("course_type", ""), "is_required": c.get("is_required", 0),
                       "prerequisite_id": c.get("prerequisite_id"), "prerequisite_name": c.get("prerequisite_name"),
                       "slot": slot_text(o), "term_half": half, "off_term": off_term_reason(half)})
    return result


def _norm(name):
    """課名比對用：去空白、全形括號換半形"""
    return str(name or "").replace(" ", "").replace("（", "(").replace("）", ")")


# 學校正式課名 → 選課清單上的同一門課 (課名不同但內容相同，修過就算通過，不擋修)
# 依 111534121 (資管科五專) 歷年成績單上的正式課名對照
EQUIVALENT_COURSES = {
    "一年英文": ["基礎英文(一)"],
    "一年英文(二)": ["基礎英文(二)"],
    "資訊科技": ["計算機概論"],
    "資料庫管理實務(SQL)": ["資料庫系統概論"],
    "資料庫伺服器管理與實作": ["資料庫系統概論"],
    "行動應用服務開發": ["行動應用程式開發"],
}


class Passed:
    """已及格的課。用課號比對，也用課名比對：
    學校正式課號 (例如 5343113 資料結構) 和示範課號 (CS201 資料結構) 是同一門課，課號不同也算修過。
    正式課號結尾是 B 的是下學期 (例如 5342829B 程式設計) → 也算修過「程式設計(二)」，沒有 B 的算「程式設計(一)」。
    用起來跟原本的課號 set 一樣：`course_id in passed`、`for cid in passed`。"""

    def __init__(self, ids, course_map=None):
        self.ids = set(ids)
        self.names_by_id = {c["course_id"]: c["course_name"] for c in (course_map if course_map is not None else deps.load_course_map())}
        self.names = set()
        for cid in self.ids:
            name = _norm(self.names_by_id.get(cid))
            if not name:
                continue
            base = name.split("(")[0] if name.endswith(("(一)", "(二)", "(三)")) else name
            names = {name, base, base + ("(二)" if cid.endswith("B") else "(一)")}
            for n in list(names):
                names |= {_norm(x) for x in EQUIVALENT_COURSES.get(n, [])}
            self.names |= names

    def __contains__(self, course_id):
        return course_id in self.ids or _norm(self.names_by_id.get(course_id)) in self.names

    def __iter__(self):
        return iter(self.ids)

    def __len__(self):
        return len(self.ids)


def passed_ids_for(student_id):
    passed, failed, _ = deps.summarize_credits(deps.load_student_credits(student_id))
    return Passed(passed), failed


def student_passed_ids():
    u = current_user()
    if u and u["role"] in ("學生", "家長") and u["student_id"]:
        passed, failed = passed_ids_for(u["student_id"])
        return passed, failed, True
    return None, set(), False


SELF_STUDY_WORD = "自習"
# 12/22 班級課表的三種時段：
# - 可以被推薦覆蓋 (flexible)：「自習／班週會／教師諮詢時間／證照輔導」這類時段，推薦的課可以排進去
# - 固定、不能排：全校固定活動 (event：校部週會、社團活動) 跟已經有的正式課程 (course：實務專題、投資管理…)
# - 完全空堂：班級課表沒有這格，照常可以排
FLEXIBLE_WORDS = (SELF_STUDY_WORD, "班週會", "教師諮詢", "證照輔導")
SCHOOL_EVENT_WORDS = ("校部週會", "社團活動")


def slot_kind(course_name):
    """班級課表一格是哪一種：flexible (可排課)、event (全校固定活動)、course (正式課程)"""
    name = str(course_name or "")
    if any(w in name for w in FLEXIBLE_WORDS):
        return "flexible"
    if any(w in name for w in SCHOOL_EVENT_WORDS):
        return "event"
    return "course"


def _class_rows(student_id=None):
    """這位學生本學期的班級課表 (不含智慧選課存的課)；沒傳學號就用登入學生 (家長看子女)"""
    if student_id is None:
        u = current_user()
        student_id = u["student_id"] if u and u["role"] in ("學生", "家長") else None
    if not student_id or not getattr(deps, "fixed_schedule", None):
        return []
    try:
        rows = deps.fixed_schedule(student_id) or []
    except Exception:  # 課表讀不到就不比對，不影響其他檢查
        return []
    return [r for r in rows if not r.get("planned")]


def fixed_classes(student_id=None):
    """12/17：學生本學期已經排定、不能排課的時段 (正式課程與校部週會、社團活動)；不含可以被覆蓋的
    自習／班週會／教師諮詢時間／證照輔導，也不含智慧選課存的課。智慧選課的課跟這些撞堂就不能選。
    沒傳學號就用登入學生 (家長看子女)；老師幫導師班學生排課時傳該生學號"""
    return [r for r in _class_rows(student_id) if slot_kind(r.get("course_name")) != "flexible"]


def class_timetable(student_id=None):
    """12/22：選課頁的課表要把整份班級課表帶進來 (跟「課表」頁一樣)，每格標 kind 給畫面分三種顏色；
    同一格重複的列 (例如實務專題 5 位老師各一列) 只留一筆"""
    out, seen = [], set()
    for r in _class_rows(student_id):
        try:
            key = (int(r["weekday"]), int(r["period_start"]), int(r["period_end"]), str(r.get("course_name") or ""))
        except (KeyError, TypeError, ValueError):
            continue
        if key in seen:
            continue
        seen.add(key)
        out.append({"weekday": key[0], "period_start": key[1], "period_end": key[2], "course_name": key[3],
                    "classroom": r.get("classroom") or "", "kind": slot_kind(key[3])})
    return sorted(out, key=lambda x: (x["weekday"], x["period_start"]))


def fixed_clash(o, fixed):
    """這個開課時段跟本學期哪一堂固定的課撞堂；沒撞回傳 None。課表上本來就是同一門課 (課名一樣) 不算撞堂"""
    for r in fixed or []:
        if _norm(r.get("course_name")) == _norm(o.get("course_name")):
            continue
        if int(r["weekday"]) == o["weekday"] and int(r["period_start"]) <= o["period_end"] and o["period_start"] <= int(r["period_end"]):
            return r
    return None


def fixed_clash_text(r):
    p = f"{r['period_start']}" if int(r["period_start"]) == int(r["period_end"]) else f"{r['period_start']}-{r['period_end']}"
    return f"跟本學期的「{r.get('course_name') or ''}」（週{WEEKDAYS[int(r['weekday'])]} 第 {p} 節）衝堂"


def student_grade(student_id=None):
    """學生年級；未傳 student_id 時取登入學生 (家長看子女)，查不到回傳 None"""
    if student_id is None:
        u = current_user()
        if not (u and u["role"] in ("學生", "家長") and u["student_id"]):
            return None
        student_id = u["student_id"]
    rows = deps.fetch_db_rows("SELECT grade_level FROM students WHERE student_id = %s", (student_id,))
    if rows:
        return rows[0].get("grade_level")
    return next((s.get("grade_level") for s in deps.students if s["student_id"] == student_id), None)


def student_program(student_id=None):
    """學生的學制 (看班級名稱)；未登入、查不到當五專"""
    if student_id is None:
        u = current_user()
        if not (u and u["role"] in ("學生", "家長") and u["student_id"]):
            return "五專"
        student_id = u["student_id"]
    rows = deps.fetch_db_rows("SELECT class_name FROM students WHERE student_id = %s", (student_id,))
    name = rows[0].get("class_name") if rows else next((s.get("class_name") for s in deps.students if s["student_id"] == student_id), "")
    return program_of(name)


def student_limits(student_id=None):
    """(下限, 上限, 說明)：依學制與年級"""
    grade, program = student_grade(student_id), student_program(student_id)
    lo, hi = credit_limits(grade, program)
    return lo, hi, limit_basis(grade, program)


def resolve_student_plan_ids(student_id, offerings=None, passed=None, fixed=None):
    """學生端與老師端共用的「目前實際選課清單」解析（單一資料來源，確保雙方課表同步）：
    若有儲存過選課就以此為基礎，否則為空，再自動補上未排入且不衝堂、不擋修的必修課。"""
    if offerings is None:
        offerings = offerings_with_course()
    if passed is None:
        passed, _ = passed_ids_for(student_id)
    if fixed is None:
        fixed = fixed_classes(student_id)
    by_id = {o["offering_id"]: o for o in offerings}
    saved = store.section("course_plans", dict).get(student_id)
    chosen = []
    if saved and isinstance(saved.get("offering_ids"), list):
        for oid in saved["offering_ids"]:
            o = by_id.get(oid)
            if o and o["course_id"] not in passed and not any(c["offering_id"] == oid for c in chosen):
                chosen.append(o)
    deferred = set((saved or {}).get("deferred_required") or [])  # 必修撞必修時學生選擇「這學期先不排」的課
    sections = {}
    for o in offerings:
        if _is_required(o) and o["course_id"] not in passed and not block_reason(o, passed, fixed):
            sections.setdefault(o["course_id"], []).append(o)
    for cid, secs in sections.items():
        if cid in deferred or any(c["course_id"] == cid for c in chosen):
            continue
        # 12/29：挑不衝堂的班；每一班都跟已排的課衝堂也照樣排進去，畫面才會出現「必修撞必修」讓學生處理
        chosen.append(next((o for o in secs if not any(_overlap(o, c) for c in chosen)), secs[0]))
    return [o["offering_id"] for o in chosen], saved


@bp.route("/api/campus/course-plan/offerings", methods=["GET"])
def list_offerings():
    """開課清單；登入學生 / 家長：已經修過 (及格) 的課直接不列出來，其他每門課帶 blocked (擋修原因)，
    前端標紅色並不能勾選。未登入時 blocked 一律 None，由前端依使用者勾的「已通過的課」自己判斷"""
    passed, _, from_record = student_passed_ids()
    fixed = fixed_classes() if from_record else []
    data = [{**o, "blocked": block_reason(o, passed, fixed) if from_record else o.get("off_term")} for o in offerings_with_course()
            if not (from_record and o["course_id"] in passed)]
    grade = student_grade()
    lo, hi, basis = student_limits()
    return ok(data=data, min_credits=lo, max_credits=hi, limit_basis=basis, grade_level=grade,
              passed_course_ids=sorted(passed) if from_record else None,
              class_schedule=class_timetable() if from_record else [])


# ---------- 儲存選課 (學生本人)：存在 data/campus_store.json 的 course_plans，不用改資料庫 ----------
# {學號: {"offering_ids": [...], "saved_at": "YYYY-MM-DD HH:MM"}}

@bp.route("/api/campus/course-plan/mine", methods=["GET"])
@require("學生", "家長")
def my_plan():
    """學生自己、家長看子女儲存過的選課與導師建議；沒存過回傳 offering_ids = None"""
    sid = current_user()["student_id"]
    effective_ids, saved = resolve_student_plan_ids(sid)
    advisory = store.section("course_plan_advisories", dict).get(sid)
    in_sync = bool(advisory and advisory.get("offering_ids") is not None
                   and set(effective_ids) == set(advisory["offering_ids"]))
    return ok(
        offering_ids=(saved or {}).get("offering_ids"),
        saved_at=(saved or {}).get("saved_at"),
        synced_by=(saved or {}).get("synced_by"),
        from_recommend=bool((saved or {}).get("from_recommend")),
        deferred_required=(saved or {}).get("deferred_required") or [],
        effective_offering_ids=effective_ids,
        advisory=advisory,
        in_sync=in_sync,
    )


@bp.route("/api/campus/course-plan/mine", methods=["PUT"])
@require("學生")
def save_my_plan():
    """儲存前再檢查一次：有擋修、已及格、衝堂、同一門課兩班就不給存；
    學分超過上限或低於下限 (12/22 課務組公告) 只提示，照樣儲存，回傳 warnings 讓畫面跳出提醒"""
    raw = (request.get_json(silent=True) or {}).get("offering_ids")
    ids = [str(x) for x in raw] if isinstance(raw, list) else []
    if not ids:
        return error("請至少選擇一門課")
    passed, failed, _ = student_passed_ids()
    result, message = evaluate_plan(ids, passed, failed, student_limits(), fixed_classes())
    if message:
        return error(message)
    errors = [i for i in result["issues"] if i["level"] == "error"]
    if errors:
        return error("還有問題沒解決，不能儲存：" + "；".join(i["message"] for i in errors))
    sid = current_user()["student_id"]
    from_recommend = bool((request.get_json(silent=True) or {}).get("from_recommend"))
    saved = {"offering_ids": [o["offering_id"] for o in result["chosen"]], "saved_at": now_str()[:16], "saved_ts": now_str(), "from_recommend": from_recommend}
    # 12/29 必修撞必修：學生選「這學期先不排」的必修 (沒排進去、而且每一班都跟已選的課衝堂) 記下來，下次打開不要又自動排回去
    raw_def = (request.get_json(silent=True) or {}).get("deferred_required")
    if isinstance(raw_def, list):
        fx, chosen = fixed_classes(), result["chosen"]
        ok_def = []
        for cid in {str(x)[:20] for x in raw_def[:10]}:
            secs = [o for o in offerings_with_course() if o["course_id"] == cid and _is_required(o)]
            if secs and not any(c["course_id"] == cid for c in chosen) and all(
                    any(_overlap(o, c) for c in chosen) or fixed_clash(o, fx) for o in secs):
                ok_def.append(cid)
        if ok_def:
            saved["deferred_required"] = sorted(ok_def)
    with store.lock:
        store.section("course_plans", dict)[sid] = saved
        store.save()
    credits = result["credits"]["selected_total"]
    warnings = [i["message"] for i in result["issues"] if i["type"] in ("under_min", "over_max")]
    label = "已儲存推薦選課" if from_recommend else "已儲存選課試排"
    return ok(message=f"{label}，共 {len(saved['offering_ids'])} 門 {credits} 學分 (正式選課請到學校選課系統)", warnings=warnings, **saved)


# ---------- 推薦選課進度 (12/24)：管理員／行政人員只看「完成推薦選課了沒」，班導看得到自己導師班學生選了什麼 ----------
PLAN_STATUS = {
    "done": "已完成推薦選課",
    "pressed": "已按推薦，還沒儲存",
    "manual": "已儲存（沒有用推薦）",
    "none": "還沒推薦選課",
}


def plan_status(student_id):
    """這位學生推薦選課的進度：按過「推薦選課」並儲存 = 完成；只按推薦沒存、自己選了存、都沒動"""
    sid = str(student_id or "")
    saved = store.section("course_plans", dict).get(sid) or {}
    pressed_at = store.section("course_plan_recommends", dict).get(sid) or ""
    if saved.get("offering_ids") and saved.get("from_recommend"):
        code = "done"
    elif pressed_at and pressed_at > (saved.get("saved_ts") or saved.get("saved_at") or ""):
        code = "pressed"
    elif saved.get("offering_ids"):
        code = "manual"
    else:
        code = "none"
    return {"code": code, "label": PLAN_STATUS[code], "saved_at": saved.get("saved_at") or "", "recommended_at": pressed_at[:16]}


@bp.route("/api/campus/course-plan/class-status", methods=["GET"])
@require("老師", "行政人員", "管理員")
def class_plan_status():
    """班級推薦選課進度：班導 (自己導師班) 看得到每位學生儲存的課；行政人員、管理員只看進度，不看選了什麼"""
    from .common import all_students
    u = current_user()
    classes = sorted({s["class_name"] for s in all_students() if s.get("class_name")})
    is_teacher = u["role"] == "老師"
    want = (request.args.get("class_name") or "").strip()
    if is_teacher:
        mine = u.get("advised_class")
        if not mine:
            return error("您目前沒有導師班", 404)
        if want and want != mine:
            return error("老師僅能查看自己導師班的學生", 403)
        class_name, classes = mine, [mine]
    else:
        sizes = {c: sum(1 for s in all_students() if s.get("class_name") == c) for c in classes}
        class_name = want or (max(classes, key=lambda c: sizes[c]) if classes else "")  # 預設學生最多的班
        if class_name not in classes:
            return error("找不到這個班級", 404)
    by_id = {o["offering_id"]: o for o in offerings_with_course()} if is_teacher else {}
    plans = store.section("course_plans", dict)
    rows = []
    for st in sorted((s for s in all_students() if s.get("class_name") == class_name), key=lambda s: s["student_id"]):
        row = {"student_id": st["student_id"], "full_name": st["full_name"], "status": plan_status(st["student_id"])}
        if is_teacher:
            ids = (plans.get(st["student_id"]) or {}).get("offering_ids") or []
            row["courses"] = [{"offering_id": i, "course_name": by_id[i]["course_name"], "credits": by_id[i]["credits"],
                               "slot": by_id[i].get("slot") or ""} for i in ids if i in by_id]
            row["credits"] = sum(c["credits"] for c in row["courses"])
        rows.append(row)
    counts = {k: sum(1 for r in rows if r["status"]["code"] == k) for k in PLAN_STATUS}
    return ok(class_name=class_name, classes=classes, show_courses=is_teacher, data=rows, counts=counts, labels=PLAN_STATUS)


def planned_schedule_rows(student_id):
    """12/17：智慧選課「儲存」後，選好的課也放進首頁課表 (標 planned，前端顯示「智慧選課」)；沒存過回傳 []"""
    saved = store.section("course_plans", dict).get(str(student_id or "")) or {}
    ids = saved.get("offering_ids") or []
    if not ids:
        return []
    by_id = {o["offering_id"]: o for o in offerings_with_course()}
    return [{"id": f"plan-{oid}", "class_name": None, "student_id": student_id, "weekday": o["weekday"],
             "period_start": o["period_start"], "period_end": o["period_end"], "course_name": o["course_name"],
             "classroom": o.get("classroom") or "", "teacher": o.get("teacher") or "", "planned": True}
            for oid in ids if (o := by_id.get(oid)) and not o.get("off_term")]  # 這學期沒開的課不排進課表


def block_reason(o, passed, fixed=()):
    """這門課現在能不能選：已及格、先修未過 (擋修)、跟本學期固定的課撞堂 回傳原因，可以選回傳 None"""
    if o["course_id"] in passed:
        return f"已經及格，不用再修"
    if o.get("off_term"):
        return o["off_term"]
    pre = o.get("prerequisite_id")
    if pre and pre not in passed:
        return f"擋修：需先通過「{o.get('prerequisite_name') or pre}」"
    clash = fixed_clash(o, fixed)
    if clash:
        return fixed_clash_text(clash)
    return None


@bp.route("/api/campus/course-plan/check", methods=["POST"])
def check_plan():
    """檢查選課清單。登入學生自動帶入已修成績；未登入可傳 passed_course_ids 模擬。"""
    data = request.get_json(silent=True) or {}
    raw = data.get("offering_ids")
    chosen_ids = [str(x) for x in raw] if isinstance(raw, list) else []
    if not chosen_ids:
        return error("請至少選擇一門課")
    passed, failed, from_record = student_passed_ids()
    if passed is None:
        raw_passed = data.get("passed_course_ids")
        passed = Passed({str(x)[:20] for x in raw_passed[:300]} if isinstance(raw_passed, list) else set())
    result, message = evaluate_plan(chosen_ids, passed, failed, student_limits(),
                                    fixed_classes() if from_record else ())
    if message:
        return error(message)
    return ok(from_record=from_record, **result)


def required_conflict_solutions(a, b, chosen, by_id, passed, fixed=()):
    """必修撞必修的解法 (由好到壞)：
    1. 換班：其中一門有別的班，跟其他已選的課都不衝堂 → 按一下就換
    2. 每一班都衝堂 → 這學期先修其中一門，另一門先不排 (之後跨班、暑修或下學年重補修)
    3. 一定要同時修 → 向課務組申請衝堂修課 (要兩位授課老師同意)"""
    out = []
    for keep, move in ((a, b), (b, a)):
        others = [c for c in chosen if c["offering_id"] != move["offering_id"]]
        for o in by_id.values():
            if o["course_id"] == move["course_id"] and o["offering_id"] != move["offering_id"] and not o.get("off_term") \
                    and not fixed_clash(o, fixed) and not any(_overlap(o, c) for c in others):
                out.append({"action": "switch", "from": move["offering_id"], "to": o["offering_id"],
                            "label": f"把「{move['course_name']}」換到 {o['offering_id']}（{o['slot']}）"})
    if not out:
        for keep, drop in ((a, b), (b, a)):
            out.append({"action": "defer", "drop": drop["offering_id"], "course_id": drop["course_id"],
                        "label": f"這學期先修「{keep['course_name']}」，「{drop['course_name']}」先不排",
                        "note": f"「{drop['course_name']}」之後可以跨班修、暑修或下學年重補修，請先跟導師確認"})
    out.append({"action": "advice", "label": "兩門都要這學期修：向課務組申請衝堂修課",
                "note": "要兩位授課老師同意、衝堂時數不能超過規定，核准後由課務組加選"})
    return out


# ---------- 12/29 每學期學分進度：上／下學期分開看，對照「正常進度」(畢業 220 學分 ÷ 10 學期 = 每學期 22 學分) ----------
NORMAL_PER_SEMESTER_NOTE = "五專畢業 220 學分 ÷ 10 學期，平均每學期 22 學分算正常進度"
BEHIND_TOLERANCE = 4  # 累計比正常進度少 4 學分以內還算正常


def current_term(today=None):
    """今天是哪一學期 (民國學年-學期)：8 月～隔年 1 月是上學期，2～7 月是下學期"""
    from datetime import date
    d = today or date.today()
    year = d.year - 1911
    if d.month >= 8:
        return f"{year}-1"
    return f"{year - 1}-{2 if d.month >= 2 else 1}"


def term_credit_rows(student_id, today=None):
    rows = deps.fetch_db_rows("SELECT admission_year, grade_level, class_name FROM students WHERE student_id = %s", (student_id,))
    stu = rows[0] if rows else next((x for x in deps.students if x["student_id"] == student_id), None)
    if not stu or not stu.get("admission_year"):
        return None
    ay, program = int(stu["admission_year"]), program_of(stu.get("class_name"))
    threshold = deps.graduation_threshold
    normal = round(threshold / SEMESTERS_TOTAL)
    credits_of = {c["course_id"]: c["credits"] for c in deps.load_course_map()}
    earned, summer = {}, {}
    for r in deps.load_student_credits(student_id):
        if not r.get("is_passed"):
            continue
        term = str(r.get("semester") or "")
        y, _, n = term.partition("-")
        if n in ("1", "2"):
            earned[term] = earned.get(term, 0) + credits_of.get(r["course_id"], 0)
        elif y.isdigit():  # 113-3、113-4…：暑修，算進那一學年的下學期之後
            summer[f"{y}-2"] = summer.get(f"{y}-2", 0) + credits_of.get(r["course_id"], 0)
    now = current_term(today)
    saved = store.section("course_plans", dict).get(student_id) or {}
    by_id = {o["offering_id"]: o for o in offerings_with_course()}
    planned = sum(by_id[i]["credits"] for i in saved.get("offering_ids") or [] if i in by_id)
    out, cum = [], 0
    for k in range(1, SEMESTERS_TOTAL + 1):
        grade, half = (k + 1) // 2, 1 if k % 2 else 2
        term = f"{ay + grade - 1}-{half}"
        lo, hi = credit_limits(grade, program)
        row = {"term": term, "label": f"{grade} 年級{HALF_TEXT[half]}學期", "half": HALF_TEXT[half], "grade": grade,
               "min": lo, "max": hi, "normal": normal, "normal_cumulative": normal * k}
        if term < now:
            got = earned.get(term, 0) + summer.get(term, 0)
            cum += got
            diff = cum - normal * k
            row.update(state="done", earned=got, summer=summer.get(term, 0), cumulative=cum, diff=diff,
                       status="超前" if diff > BEHIND_TOLERANCE else "正常" if diff >= -BEHIND_TOLERANCE else "落後")
        elif term == now:
            row.update(state="current", note="修課中，學期結束後才算學分")
        else:
            row.update(state="future")
            if term == PLAN_TERM and planned:
                row["planned"] = planned
        out.append(row)
    future = [r for r in out if r["state"] != "done"]
    remaining = max(0, threshold - cum)
    for r in future:  # 剩下的學分平均分到還沒修完的學期 (含修課中)，不能低於下限、不能超過上限
        r["suggested"] = min(r["max"], max(r["min"], -(-remaining // len(future)))) if future else 0
    return {"rows": out, "earned_total": cum, "threshold": threshold, "remaining": remaining, "normal_per_semester": normal,
            "note": NORMAL_PER_SEMESTER_NOTE, "current_term": now, "plan_term": PLAN_TERM, "program": program}


@bp.route("/api/campus/course-plan/term-credits", methods=["GET"])
@require("學生", "家長")
def my_term_credits():
    data = term_credit_rows(current_user()["student_id"])
    if not data:
        return error("找不到入學年度，無法排每學期進度", 404)
    return ok(**data)


SLOT_EDIT_ROLES = ("科助", "行政人員", "教職員", "處室承辦", "管理員", "系統管理員")


def _slot_editor():
    """可以改開課時間的人：科助、行政人員、管理員；本機的科助示範帳號 (local_assistant) 也可以。回傳 None 表示可以，否則回錯誤"""
    from .class_events import local_assistant
    u = current_user()
    if not u:
        return error("請先登入系統", 401)
    if u["role"] in SLOT_EDIT_ROLES or local_assistant():
        return None
    return error("限科助、行政人員調整開課時間", 403)


@bp.route("/api/campus/course-plan/offerings/manage", methods=["GET"])
def manage_offerings():
    """科助看全部開課時段 (含被改過的原時間)"""
    denied = _slot_editor()
    if denied:
        return denied
    return ok(data=sorted(offerings_with_course(), key=lambda o: (not _is_required(o), o["course_id"], o["offering_id"])),
              plan_term=PLAN_TERM)


@bp.route("/api/campus/course-plan/offerings/<offering_id>/slot", methods=["PUT", "DELETE"])
def edit_offering_slot(offering_id):
    """12/29：科助現場改開課時間 (PUT) 或恢復原時間 (DELETE)；選了這門課的學生會收到通知"""
    denied = _slot_editor()
    if denied:
        return denied
    base = next((o for o in COURSE_OFFERINGS if o["offering_id"] == offering_id), None)
    if not base:
        return error("找不到這個開課代碼", 404)
    if request.method == "PUT":
        data = request.get_json(silent=True) or {}
        try:
            slot = {k: int(data.get(k)) for k in SLOT_KEYS}
        except (TypeError, ValueError):
            return error("請選擇星期與節次")
        if not 1 <= slot["weekday"] <= 6 or not 1 <= slot["period_start"] <= slot["period_end"] <= 14:
            return error("星期要是一到六，節次 1～14 且開始節不能晚於結束節")
    u = current_user()
    with store.lock:
        moved = store.data.setdefault("course_offering_overrides", {})
        if request.method == "DELETE":
            moved.pop(offering_id, None)
        else:
            moved[offering_id] = {**slot, "by": u.get("full_name") or u.get("username"), "at": now_str()[:16]}
        store.save()
    o = next(x for x in offerings_with_course() if x["offering_id"] == offering_id) if any(
        x["offering_id"] == offering_id for x in offerings_with_course()) else {**base, "slot": slot_text(base), "course_name": offering_id}
    text = f"{o['course_name']}（{offering_id}）上課時間" + ("恢復為" if request.method == "DELETE" else "改為") + f" {o['slot']}"
    affected = [sid for sid, p in store.section("course_plans", dict).items() if offering_id in (p.get("offering_ids") or [])]
    try:
        import interaction
        if affected:
            interaction.push([interaction.student_target(sid) for sid in affected], "announcement", "開課時間異動",
                             text + "，請到選課頁確認有沒有衝堂", {"tab": "tab-plan"}, f"course-slot:{offering_id}")
    except Exception:
        pass
    return ok(message=text + (f"，已通知 {len(affected)} 位選了這門課的學生" if affected else ""), offering=o)


def evaluate_plan(chosen_ids, passed, failed, limits=None, fixed=()):
    """回傳 (檢查結果, None) 或 (None, 錯誤訊息)；check 與儲存共用。limits = (下限, 上限)，依年級；
    fixed = 本學期已排定的課 (fixed_classes())，撞堂算錯誤"""
    limits = tuple(limits or (SEMESTER_MIN_CREDITS, SEMESTER_MAX_CREDITS))
    min_credits, max_credits = limits[0], limits[1]
    basis = limits[2] if len(limits) > 2 else f"每學期 {min_credits}～{max_credits} 學分（{LIMIT_SOURCE}）"
    if len(chosen_ids) > 60:
        return None, "選課數量不合理"
    by_id = {o["offering_id"]: o for o in offerings_with_course()}
    unknown = [i for i in chosen_ids if i not in by_id]
    if unknown:
        return None, f"找不到開課代碼：{', '.join(unknown)}"
    chosen = [by_id[i] for i in dict.fromkeys(chosen_ids)]

    issues = []
    # 1. 上課時間衝突 (同一天節次重疊)；兩門都是必修 → 必修撞必修，附上解法 (換班、這學期先不排其中一門)
    for i, a in enumerate(chosen):
        for b in chosen[i + 1:]:
            if a["weekday"] == b["weekday"] and a["period_start"] <= b["period_end"] and b["period_start"] <= a["period_end"]:
                if _is_required(a) and _is_required(b):
                    issues.append({"type": "required_conflict", "level": "error", "offering_ids": [a["offering_id"], b["offering_id"]],
                                   "message": f"必修撞必修（衝堂）：{a['course_name']}（{a['slot']}）與 {b['course_name']}（{b['slot']}）時間重疊",
                                   "solutions": required_conflict_solutions(a, b, chosen, by_id, passed, fixed)})
                    continue
                issues.append({"type": "time_conflict", "level": "error", "offering_ids": [a["offering_id"], b["offering_id"]],
                               "message": f"衝堂：{a['course_name']}（{a['slot']}）與 {b['course_name']}（{b['slot']}）時間重疊"})
    # 1b. 跟本學期已經排定的課撞堂 (自習／班週會／教師諮詢／證照輔導那格不算，可以排課；校部週會、社團活動、正式課程要擋)
    for o in chosen:
        clash = fixed_clash(o, fixed)
        if clash:
            issues.append({"type": "fixed_conflict", "level": "error", "offering_ids": [o["offering_id"]],
                           "message": f"衝堂：{o['course_name']}（{o['slot']}）{fixed_clash_text(clash)}"})
    # 1c. 這學期沒開的課 (上學期才開的課排到下學期)
    for o in chosen:
        if o.get("off_term"):
            issues.append({"type": "off_term", "level": "error", "offering_ids": [o["offering_id"]],
                           "message": f"{o['course_name']}：{o['off_term']}"})
    # 2. 同一門課選了兩個班
    seen = {}
    for o in chosen:
        if o["course_id"] in seen:
            issues.append({"type": "duplicate_course", "level": "error", "offering_ids": [seen[o["course_id"]], o["offering_id"]],
                           "message": f"重複選課：{o['course_name']} 選了兩個班別，只能保留一班"})
        seen[o["course_id"]] = o["offering_id"]
    # 3. 已經修過且及格 (重複修習學分不採計)
    for o in chosen:
        if o["course_id"] in passed:
            issues.append({"type": "already_passed", "level": "error", "offering_ids": [o["offering_id"]],
                           "message": f"重複修習：{o['course_name']} 已經及格，再修學分不列入畢業學分"})
    # 4. 先修未通過 (擋修)
    for o in chosen:
        pre = o.get("prerequisite_id")
        if pre and pre not in passed and not any(c["course_id"] == pre for c in chosen):
            issues.append({"type": "prerequisite", "level": "error", "offering_ids": [o["offering_id"]],
                           "message": f"擋修：{o['course_name']} 需先通過「{o.get('prerequisite_name') or pre}」"})
        elif pre and pre not in passed:
            issues.append({"type": "prerequisite_same_term", "level": "warn", "offering_ids": [o["offering_id"]],
                           "message": f"{o['course_name']} 的先修課「{o.get('prerequisite_name') or pre}」和它排在同一學期，需先修課及格才可修，請與導師確認"})
    # 5. 重修提醒 (不及格的課有選到是好事)
    retake = [o for o in chosen if o["course_id"] in failed]

    counted = {o["offering_id"] for o in chosen if o["course_id"] not in passed}
    unique_counted = {}
    for o in chosen:
        if o["offering_id"] in counted:
            unique_counted.setdefault(o["course_id"], o)
    planned_credits = sum(o["credits"] for o in unique_counted.values())
    total_selected = sum(o["credits"] for o in chosen)

    # 全學期實習：這學期下限改成不得少於 9 學分
    internship = next((o for o in chosen if any(w in str(o.get("course_name") or "") for w in FULL_INTERNSHIP_WORDS)), None)
    if internship:
        min_credits = FULL_INTERNSHIP_MIN
        basis = f"有全學期實習（{internship['course_name']}）：不得少於 {FULL_INTERNSHIP_MIN} 學分，上限 {max_credits} 學分（{LIMIT_SOURCE}）"
    # 12/22：學分上下限只提示、不擋儲存 (level = warn)
    if planned_credits < min_credits:
        issues.append({"type": "under_min", "level": "warn", "offering_ids": [],
                       "message": f"本學期可採計 {planned_credits} 學分，低於下限 {min_credits} 學分 ({basis})"})
    if total_selected > max_credits:
        issues.append({"type": "over_max", "level": "warn", "offering_ids": [],
                       "message": f"選課共 {total_selected} 學分，超過上限 {max_credits} 學分 ({basis})"})

    threshold = deps.graduation_threshold
    all_courses = {c["course_id"]: c for c in deps.load_course_map()}
    earned = sum(all_courses[c]["credits"] for c in passed if c in all_courses)
    projected = earned + planned_credits
    remaining = max(0, threshold - projected)
    # 12/28：220 是畢業「最低」學分 (五專畢業應修學分不得少於 220)，超過可以，不擋也不提醒；每學期上限看 max_credits

    # 評分：以畢業 220 學分為 100 分，加上本學期選課健康度
    progress_score = round(min(100, projected / threshold * 100), 1)
    errors = [i for i in issues if i["level"] == "error"]
    grade = "可以送出" if not errors else "需要調整"

    return dict(
        chosen=chosen,
        issues=issues,
        retake=[{"offering_id": o["offering_id"], "course_name": o["course_name"]} for o in retake],
        credits={
            "threshold": threshold,
            "earned": earned,
            "planned": planned_credits,
            # 12/24 圓餅圖點深色／淺色時列出是哪些課
            "earned_courses": sorted(({"course_name": all_courses[c]["course_name"], "credits": all_courses[c]["credits"]}
                                      for c in passed if c in all_courses), key=lambda x: x["course_name"]),
            "planned_courses": [{"course_name": o["course_name"], "credits": o["credits"], "offering_id": o["offering_id"]}
                                for o in unique_counted.values()],
            "selected_total": total_selected,
            "projected": projected,
            "remaining": remaining,
            "progress_score": progress_score,
            "enough": projected >= threshold,
            "min": min_credits,
            "max": max_credits,
            "limit_basis": basis,
            # 以目前規劃的學分數推估還要幾個學期
            "semesters_needed": (-(-remaining // planned_credits) if planned_credits else None) if remaining else 0,
        },
        verdict=grade,
        timetable=[{"offering_id": o["offering_id"], "course_name": o["course_name"], "weekday": o["weekday"],
                    "period_start": o["period_start"], "period_end": o["period_end"], "classroom": o["classroom"],
                    "conflict": any(o["offering_id"] in i["offering_ids"] and i["type"] in ("time_conflict", "required_conflict") for i in issues)}
                   for o in chosen],
    ), None


# =====================================================================
# 一鍵選課 (12/16)：保留已排入的必修，再從選修補到接近學分上限；只回傳「推薦」，按「確定」才走上面的儲存
# =====================================================================

REQUIRED_TYPES = ("專業必修", "共同必修")


def _is_required(o):
    return int(o.get("is_required") or 0) == 1 or o.get("course_type") in REQUIRED_TYPES


def _overlap(a, b):
    return a["weekday"] == b["weekday"] and a["period_start"] <= b["period_end"] and b["period_start"] <= a["period_end"]


def _shortfall_types(audit):
    """畢業還缺學分的課程類別 → 一鍵選課優先補這些類別的課"""
    if not audit:
        return set()
    short = set()
    if audit["elective"]["earned"] < audit["elective"]["required"]:
        short.add("專業選修")
    for c in audit["categories"]:
        if c["earned"] < c["credits"] and "通識" in c["category"]:
            short.add("通識教育")
    return short


def recommend_plan(offerings, passed, base_ids, cap, short_types=frozenset(), retake=None, busy_days=frozenset(),
                   retake_missing=()):
    """純函式 (pytest 直接呼叫)。
    offerings：offerings_with_course() 的格式 (可以帶 blocked)；passed：已及格課號 (支援 `in`)；
    base_ids：目前已排入的課 (只保留必修)；cap：這次最多排幾學分。
    12/24 重修優先：retake = 以前沒通過的課 (支援 `in`，例 Passed(failed))，必修的重修課排在選修前面；
    挑不衝堂的班，同一天本來就有課 (busy_days = 星期幾，不用多到校一天) 的班優先；
    retake_missing = 沒通過、下學期也沒開的必修課名 (列進排不進去的原因)。
    回傳 {base, recommended, total, skipped:[{course_name, reason}], reason (排不滿的原因或 None),
          retake (排進去的重修開課代碼), retake_skipped:[{course_name, reason}]}"""
    by_id = {o["offering_id"]: o for o in offerings}
    chosen = []
    for oid in base_ids:
        o = by_id.get(oid)
        if o and _is_required(o) and o["course_id"] not in passed and not o.get("blocked") and not o.get("off_term") \
                and not any(c["course_id"] == o["course_id"] for c in chosen) \
                and not any(_overlap(o, c) for c in chosen):
            chosen.append(o)
    base = [o["offering_id"] for o in chosen]
    total = sum(o["credits"] for o in chosen)

    def reason_of(o):
        if o["course_id"] in passed:
            return "已經及格"
        if o.get("off_term"):
            return o["off_term"]
        if o.get("blocked"):
            return o["blocked"]
        pre = o.get("prerequisite_id")
        if pre and pre not in passed:
            return f"擋修：需先通過「{o.get('prerequisite_name') or pre}」"
        return None

    # 12/24 重修優先：以前沒通過的必修課先排 (選修之後才補)，排不進去列原因
    recommended, skipped = [], []
    retake_added, retake_skipped = [], [{"course_name": n, "reason": "下學期沒有開這門課"} for n in retake_missing]
    retake_courses = {}
    if retake is not None:
        for o in offerings:
            if _is_required(o) and o["course_id"] in retake and o["course_id"] not in passed:
                retake_courses.setdefault(o["course_id"], []).append(o)
    for secs in sorted(retake_courses.values(), key=lambda secs: secs[0]["course_id"]):
        name = secs[0]["course_name"]
        if any(c["course_id"] == secs[0]["course_id"] for c in chosen):
            retake_added += [c["offering_id"] for c in chosen if c["course_id"] == secs[0]["course_id"]]
            continue  # 目前的課已經有這門 (例如已排的必修)
        why = secs[0].get("off_term") or (reason_of(secs[0]) if secs[0].get("prerequisite_id") else None)
        if why:
            retake_skipped.append({"course_name": name, "reason": why})
            continue
        if total + secs[0]["credits"] > cap:
            retake_skipped.append({"course_name": name, "reason": "再加會超過學分上限"})
            continue
        days = set(busy_days) | {c["weekday"] for c in chosen}
        open_secs = [o for o in secs if not o.get("blocked") and not any(_overlap(o, c) for c in chosen)]
        open_secs.sort(key=lambda o: (o["weekday"] not in days, o["weekday"], o["period_start"]))
        if not open_secs:
            clash = next((c for o in secs for c in chosen if _overlap(o, c)), None)
            retake_skipped.append({"course_name": name, "reason": f"每一班都跟「{clash['course_name']}」衝堂" if clash
                                   else (secs[0].get("blocked") or "每一班都不能選")})
            continue
        pick = open_secs[0]
        chosen.append(pick)
        recommended.append(pick["offering_id"])
        retake_added.append(pick["offering_id"])
        total += pick["credits"]
    skipped += retake_skipped

    # 候選：選修 (不是必修) 的每門課，同一門課多班時一起考慮
    courses = {}
    for o in offerings:
        if not _is_required(o):
            courses.setdefault(o["course_id"], []).append(o)
    order = sorted(courses.values(), key=lambda secs: (secs[0].get("course_type") not in short_types, -secs[0]["credits"], secs[0]["course_id"]))
    for secs in order:
        name = secs[0]["course_name"]
        if any(c["course_id"] == secs[0]["course_id"] for c in chosen):
            continue
        why = reason_of(secs[0])
        if why:
            skipped.append({"course_name": name, "reason": why})
            continue
        if total + secs[0]["credits"] > cap:
            skipped.append({"course_name": name, "reason": "再加會超過學分上限"})
            continue
        pick = next((o for o in secs if not any(_overlap(o, c) for c in chosen)), None)
        if not pick:
            clash = next(c for c in chosen if _overlap(secs[0], c))
            skipped.append({"course_name": name, "reason": f"每一班都跟「{clash['course_name']}」衝堂"})
            continue
        chosen.append(pick)
        recommended.append(pick["offering_id"])
        total += pick["credits"]

    reason = None
    if cap - total >= 3:
        clashes = [s for s in skipped if "衝堂" in s["reason"] and s not in retake_skipped]
        blocked = [s for s in skipped if s["reason"].startswith(("擋修", "已經及格")) and s not in retake_skipped]
        if not any(s["reason"] == "再加會超過學分上限" for s in skipped):
            parts = []
            if clashes:
                parts.append(f"{len(clashes)} 門選修都跟已排的課衝堂")
            if blocked:
                parts.append(f"{len(blocked)} 門已經修過或擋修")
            reason = ("排不滿：" + "、".join(parts) + "，下學期開的選修只剩這些能選") if parts else "排不滿：下學期開的選修都已經排進去了"
    if retake_skipped:  # 重修排不進去一定要說原因 (不管有沒有排滿)
        why = "重修排不進去：" + "、".join(f"{s['course_name']}（{s['reason']}）" for s in retake_skipped)
        reason = why + ("；" + reason if reason else "")
    return {"base": base, "recommended": recommended, "total": total, "skipped": skipped, "reason": reason, "cap": cap,
            "retake": retake_added, "retake_skipped": retake_skipped}


def _parse_base_ids():
    raw = (request.get_json(silent=True) or {}).get("offering_ids")
    if raw is not None and not isinstance(raw, list):
        return None
    return [str(x)[:20] for x in (raw or [])][:60]


def recommend_for(student_id, base_ids):
    """推薦選課 (學生自己、導師幫導師班學生共用)：回傳 (結果, None) 或 (None, 錯誤訊息)；不會存檔"""
    passed, failed = passed_ids_for(student_id)
    fixed = fixed_classes(student_id)
    offerings = [{**o, "blocked": block_reason(o, passed, fixed)} for o in offerings_with_course()]
    lo, hi, _ = student_limits(student_id)
    # 12/28：推薦只受每學期學分上限限制；已修學分超過畢業 220 學分也照樣推薦 (220 是最低門檻，不是上限)
    all_courses = {c["course_id"]: c for c in deps.load_course_map()}
    earned = sum(all_courses[c]["credits"] for c in passed if c in all_courses)
    cap = hi
    audit = None
    try:
        audit = deps.graduation_audit(student_id) if getattr(deps, "graduation_audit", None) else None
    except Exception:
        audit = None
    # 12/24 重修優先：沒通過的課 (課號或課名、上下學期、同義課名都比對)；班級課表有課的那幾天排重修不用多到校
    retake = Passed(failed) if failed else None
    missing = []
    if failed:
        names = {c["course_id"]: c["course_name"] for c in deps.load_course_map()}
        for cid in sorted(failed):
            one = Passed({cid})
            if not any(o["course_id"] in one for o in offerings):
                n = names.get(cid) or cid
                if not n.endswith(")"):  # 正式課號結尾 B 是下學期那一門，另一門 (上學期) 標 (一)
                    n += "(二)" if cid.endswith("B") else "(一)" if f"{cid}B" in names else ""
                missing.append(n)
    busy = {int(r["weekday"]) for r in _class_rows(student_id) if r.get("weekday") is not None}
    result = recommend_plan(offerings, passed, base_ids, cap, _shortfall_types(audit), retake, busy, list(dict.fromkeys(missing)))
    ids = result["base"] + result["recommended"]
    check, message = evaluate_plan(ids, passed, failed, (lo, hi), fixed) if ids else ({"credits": {"remaining": None, "progress_score": None, "earned": earned, "projected": earned, "threshold": deps.graduation_threshold}}, None)
    if message:
        return None, message
    by_id = {o["offering_id"]: o for o in offerings}
    rec = [by_id[i] for i in result["recommended"]]
    cr = check["credits"]
    return dict(**result, offering_ids=ids, min_credits=lo, max_credits=hi, plan_term=PLAN_TERM,
                recommended_credits=sum(o["credits"] for o in rec),
                graduation_remaining=cr["remaining"],
                # 推薦的課都修過後：已修 + 這次排的 (可採計) 學分 / 畢業學分 (畫面上「xx%」的算法)
                graduation_progress={"earned": cr.get("earned"), "projected": cr.get("projected"),
                                     "threshold": cr.get("threshold"), "percent": cr.get("progress_score")},
                summary=(f"推薦了 {len(rec)} 門、共 {sum(o['credits'] for o in rec)} 學分" if rec else "沒有可以再推薦的選修")), None


@bp.route("/api/campus/course-plan/recommend", methods=["POST"])
@require("學生")
def recommend_my_plan():
    """推薦選課 (原「一鍵選課」)：回傳推薦結果 (不會存檔)；學生看完按「確定」才呼叫 PUT /mine 儲存"""
    base_ids = _parse_base_ids()
    if base_ids is None:
        return error("目前選課格式不對")
    sid = current_user()["student_id"]
    result, message = recommend_for(sid, base_ids)
    if message:
        return error(message)
    with store.lock:
        store.section("course_plan_recommends", dict)[sid] = now_str()
        store.save()
    return ok(**result)


@bp.route("/api/campus/course-plan/student/<student_id>/recommend", methods=["POST"])
@require("老師", "行政人員", "管理員")
def teacher_recommend_student_plan(student_id):
    """導師幫導師班學生跑推薦選課 (只看結果，不會存；要給學生就用下面的「送出建議」)"""
    stu, err = _check_teacher_student_access(student_id)
    if err:
        return error(err[0], err[1])
    base_ids = _parse_base_ids()
    if base_ids is None:
        return error("目前選課格式不對")
    result, message = recommend_for(stu["student_id"], base_ids)
    if message:
        return error(message)
    return ok(**result)


# =====================================================================
# 老師端選課連動與建議：查看學生應修/重修狀況、同步課表、給建議或推薦選課
# =====================================================================

def _check_teacher_student_access(student_id):
    sid = str(student_id or "").strip()
    if not sid:
        return None, ("請提供學號 (student_id)", 400)
    stu = find_student(sid)
    if not stu:
        return None, ("查無此學號之學生資料", 404)
    u = current_user()
    if u and u["role"] == "老師" and stu.get("class_name") != u.get("advised_class"):
        return None, ("老師僅能查看自己導師班的學生", 403)
    return stu, None


def _empty_evaluation(passed, limits):
    lo, hi = limits[0], limits[1]
    all_courses = {c["course_id"]: c for c in deps.load_course_map()}
    earned = sum(all_courses[c]["credits"] for c in passed if c in all_courses)
    threshold = deps.graduation_threshold
    remaining = max(0, threshold - earned)
    return {
        "chosen": [],
        "issues": [],
        "retake": [],
        "credits": {
            "threshold": threshold,
            "earned": earned,
            "planned": 0,
            "selected_total": 0,
            "projected": earned,
            "remaining": remaining,
            "progress_score": round(min(100, earned / threshold * 100), 1) if threshold else 0,
            "enough": earned >= threshold,
            "min": lo,
            "max": hi,
            "limit_basis": limits[2] if len(limits) > 2 else f"每學期 {lo}～{hi} 學分（{LIMIT_SOURCE}）",
            "semesters_needed": None if remaining else 0,
        },
        "verdict": "尚未選課",
        "timetable": [],
    }


def student_course_status(student_id):
    """彙整單一學生的選課連動資料（與學生端「選課檢查」及「本週課表」共用同一資料來源）。"""
    from retake.logic import needs_retake
    stu = find_student(student_id)
    grade = student_grade(student_id)
    limits = student_limits(student_id)
    passed, failed = passed_ids_for(student_id)
    all_offerings = offerings_with_course()
    fixed = fixed_classes(student_id)
    available_offerings = [
        {**o, "blocked": block_reason(o, passed, fixed), "is_retake": o["course_id"] in failed}
        for o in all_offerings if o["course_id"] not in passed
    ]
    effective_ids, saved = resolve_student_plan_ids(student_id, all_offerings, passed, fixed)
    effective_set = set(effective_ids)
    if effective_ids:
        evaluation, _ = evaluate_plan(effective_ids, passed, failed, limits, fixed)
    else:
        evaluation = _empty_evaluation(passed, limits)

    # 要修的必修科目（下學期開課且尚未通過）
    required_by_cid = {}
    for o in available_offerings:
        if not _is_required(o):
            continue
        entry = required_by_cid.setdefault(o["course_id"], {
            "course_id": o["course_id"],
            "course_name": o["course_name"],
            "credits": o["credits"],
            "course_type": o.get("course_type", ""),
            "is_retake": o["is_retake"],
            "blocked": o["blocked"],
            "in_plan": False,
            "offerings": [],
        })
        if o["offering_id"] in effective_set:
            entry["in_plan"] = True
        entry["offerings"].append({
            "offering_id": o["offering_id"],
            "slot": o["slot"],
            "teacher": o["teacher"],
            "classroom": o["classroom"],
            "selected": o["offering_id"] in effective_set,
        })

    # 需要重修的科目（歷年不及格且尚未補過）
    course_by_id = {c["course_id"]: c for c in deps.load_course_map()}
    credit_history = deps.load_student_credits(student_id)
    retake_list = needs_retake(credit_history, course_by_id)
    for item in retake_list:
        matched = [
            {
                "offering_id": o["offering_id"],
                "slot": o["slot"],
                "teacher": o["teacher"],
                "classroom": o["classroom"],
                "blocked": o["blocked"],
                "in_plan": o["offering_id"] in effective_set,
            }
            for o in available_offerings
            if o["course_id"] == item["course_id"] or _norm(o["course_name"]) == _norm(item["course_name"])
        ]
        item["offered_next_term"] = matched
        item["in_plan"] = any(m["in_plan"] for m in matched)

    # 修業科目表缺修摘要（若有對應入學年科目表）
    audit_summary = None
    try:
        audit = deps.graduation_audit(student_id) if getattr(deps, "graduation_audit", None) else None
        if audit:
            audit_summary = {
                "categories": audit.get("categories", []),
                "elective": audit.get("elective"),
                "missing_required": [
                    c.get("course_name") for cat in audit.get("categories", [])
                    for c in cat.get("missing", [])
                ],
            }
    except Exception:
        audit_summary = None

    # 本學期既有課表（與 /api/student/week-schedule 完全同一份資料）
    sched_source = getattr(deps, "student_schedule", None)
    sched_rows = sorted(
        sched_source(student_id) if sched_source else deps.get_dashboard_source().list_schedule(stu.get("class_name"), student_id),
        key=lambda r: (r["weekday"], r["period_start"]),
    )
    current_schedule = [
        {**{k: r.get(k) for k in ("weekday", "period_start", "period_end", "course_name", "classroom", "teacher")},
         "planned": bool(r.get("planned"))}
        for r in sched_rows
    ]

    advisory = store.section("course_plan_advisories", dict).get(student_id)
    in_sync = bool(
        advisory and advisory.get("offering_ids") is not None
        and set(effective_ids) == set(advisory["offering_ids"])
    )

    return {
        "student": {
            "student_id": stu["student_id"],
            "full_name": stu["full_name"],
            "class_name": stu.get("class_name", ""),
            "grade_level": grade,
        },
        "offerings": available_offerings,
        "min_credits": limits[0],
        "max_credits": limits[1],
        "courses_to_take": list(required_by_cid.values()),
        "retake_courses": retake_list,
        "audit_summary": audit_summary,
        "plan": {
            "is_saved": bool(saved),
            "saved_at": (saved or {}).get("saved_at"),
            "synced_by": (saved or {}).get("synced_by"),
            "saved_offering_ids": (saved or {}).get("offering_ids"),
            "effective_offering_ids": effective_ids,
            "evaluation": evaluation,
        },
        "current_schedule": current_schedule,
        "advisory": advisory,
        "in_sync": in_sync,
    }


@bp.route("/api/campus/course-plan/student/<student_id>", methods=["GET"])
@require("老師", "行政人員", "管理員")
def teacher_student_course_plan(student_id):
    """老師／教職員查看學生的選課狀況、要修與重修科目、同步課表與導師建議。"""
    stu, err = _check_teacher_student_access(student_id)
    if err:
        return error(err[0], err[1])
    if current_user()["role"] != "老師":  # 行政人員、管理員只看推薦選課進度，不看學生選了什麼
        return ok(limited=True, student={"student_id": stu["student_id"], "full_name": stu.get("full_name", ""),
                                         "class_name": stu.get("class_name", "")}, status=plan_status(stu["student_id"]))
    return ok(**student_course_status(stu["student_id"]), class_schedule=class_timetable(stu["student_id"]),
              status=plan_status(stu["student_id"]))


@bp.route("/api/campus/course-plan/student/<student_id>/check", methods=["POST"])
@require("老師", "行政人員", "管理員")
def teacher_check_student_plan(student_id):
    """老師幫學生試排推薦選課時的即時撞修／學分／課表檢查。"""
    stu, err = _check_teacher_student_access(student_id)
    if err:
        return error(err[0], err[1])
    data = request.get_json(silent=True) or {}
    raw = data.get("offering_ids")
    chosen_ids = [str(x) for x in raw] if isinstance(raw, list) else []
    passed, failed = passed_ids_for(stu["student_id"])
    limits = student_limits(stu["student_id"])
    if not chosen_ids:
        return ok(**_empty_evaluation(passed, limits))
    result, message = evaluate_plan(chosen_ids, passed, failed, limits, fixed_classes(stu["student_id"]))
    if message:
        return error(message)
    return ok(**result)


@bp.route("/api/campus/course-plan/student/<student_id>/advisory", methods=["PUT"])
@require("老師", "行政人員", "管理員")
def save_teacher_advisory(student_id):
    """老師送出給學生的選課建議與推薦課程；可選擇直接同步套用到學生的選課課表。"""
    stu, err = _check_teacher_student_access(student_id)
    if err:
        return error(err[0], err[1])
    sid = stu["student_id"]
    data = request.get_json(silent=True) or {}
    raw = data.get("offering_ids")
    if raw is not None and not isinstance(raw, list):
        return error("推薦課程格式不對")
    ids = [str(x) for x in raw] if isinstance(raw, list) else []
    note = str(data.get("note") or "").strip()[:500]
    sync_to_student = bool(data.get("sync_to_student"))

    if not ids and not note:
        return error("請至少選擇推薦課程或填寫選課建議")
    if sync_to_student and not ids:
        return error("要直接同步到學生課表，請至少選擇一門推薦課程")

    chosen_ids = []
    if ids:
        passed, failed = passed_ids_for(sid)
        limits = student_limits(sid)
        result, message = evaluate_plan(ids, passed, failed, limits, fixed_classes(sid))
        if message:
            return error(message)
        errors = [i for i in result["issues"] if i["level"] == "error"]
        if errors:
            return error("推薦課表還有問題，請先調整：" + "；".join(i["message"] for i in errors))
        chosen_ids = [o["offering_id"] for o in result["chosen"]]

    u = current_user()
    now = now_str()[:16]
    advisory = {
        "offering_ids": chosen_ids,
        "note": note,
        "teacher_username": u["username"],
        "teacher_name": u["full_name"] or u["username"],
        "updated_at": now,
        "synced_to_student": sync_to_student,
    }
    with store.lock:
        store.section("course_plan_advisories", dict)[sid] = advisory
        if sync_to_student:
            store.section("course_plans", dict)[sid] = {
                "offering_ids": chosen_ids,
                "saved_at": now,
                "synced_by": u["full_name"] or u["username"],
                "from_recommend": True,  # 導師的推薦組合直接套用，也算完成推薦選課
            }
        store.save()

    status = student_course_status(sid)
    msg = ("已同步套用到學生選課課表，並送出導師建議" if sync_to_student
           else "已送出導師選課建議，學生在「選課檢查」會看到並可一鍵套用")
    return ok(message=msg, **status)
