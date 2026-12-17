"""選課規劃檢查：學分夠不夠 (五專畢業 220 學分) 與撞修 (上課時間衝突、重複修習、先修未過)。

開課時段 (COURSE_OFFERINGS) 為示範資料，正式上線時改接教務系統的開課資料。
"""
from flask import Blueprint, request

from .common import deps, error, ok, current_user, require, store, now_str

bp = Blueprint("campus_courses", __name__)

WEEKDAYS = ["", "一", "二", "三", "四", "五", "六", "日"]

# 每學期修課學分上下限：資管科修業科目表「教務相關規定」五專 4-5 年級為 12-28 學分 (1-3 年級為 20-32 學分)
SEMESTER_MIN_CREDITS = 12
SEMESTER_MAX_CREDITS = 28
SEMESTERS_TOTAL = 10  # 五專共 10 學期
CREDIT_LIMITS_BY_GRADE = {1: (20, 32), 2: (20, 32), 3: (20, 32), 4: (12, 28), 5: (12, 28)}


def credit_limits(grade_level):
    """(下限, 上限)；不知道年級 (未登入) 時用 4-5 年級的 12-28"""
    try:
        return CREDIT_LIMITS_BY_GRADE.get(int(grade_level), (SEMESTER_MIN_CREDITS, SEMESTER_MAX_CREDITS))
    except (TypeError, ValueError):
        return SEMESTER_MIN_CREDITS, SEMESTER_MAX_CREDITS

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


def offerings_with_course():
    courses = {c["course_id"]: c for c in deps.load_course_map()}
    result = []
    for o in COURSE_OFFERINGS:
        c = courses.get(o["course_id"])
        if not c:
            continue
        result.append({**o, "course_name": c["course_name"], "credits": c["credits"],
                       "course_type": c.get("course_type", ""), "is_required": c.get("is_required", 0),
                       "prerequisite_id": c.get("prerequisite_id"), "prerequisite_name": c.get("prerequisite_name"),
                       "slot": slot_text(o)})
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


def student_passed_ids():
    u = current_user()
    if u and u["role"] in ("學生", "家長") and u["student_id"]:
        passed, failed, _ = deps.summarize_credits(deps.load_student_credits(u["student_id"]))
        return Passed(passed), failed, True
    return None, set(), False


SELF_STUDY_WORD = "自習"


def fixed_classes():
    """12/17：登入學生 (家長看子女) 本學期已經排定的課 (不含自習／班週會那格、也不含智慧選課存的課)；
    智慧選課的課跟這些撞堂就不能選。跟自習同一節可以選 (自習時段可以拿來上課)"""
    u = current_user()
    if not (u and u["role"] in ("學生", "家長") and u["student_id"]) or not getattr(deps, "fixed_schedule", None):
        return []
    try:
        rows = deps.fixed_schedule(u["student_id"]) or []
    except Exception:  # 課表讀不到就不比對，不影響其他檢查
        return []
    return [r for r in rows if SELF_STUDY_WORD not in str(r.get("course_name") or "") and not r.get("planned")]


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


def student_grade():
    """登入學生 (家長看子女) 的年級；查不到回傳 None"""
    u = current_user()
    if not (u and u["role"] in ("學生", "家長") and u["student_id"]):
        return None
    rows = deps.fetch_db_rows("SELECT grade_level FROM students WHERE student_id = %s", (u["student_id"],))
    if rows:
        return rows[0].get("grade_level")
    return next((s.get("grade_level") for s in deps.students if s["student_id"] == u["student_id"]), None)


@bp.route("/api/campus/course-plan/offerings", methods=["GET"])
def list_offerings():
    """開課清單；登入學生 / 家長：已經修過 (及格) 的課直接不列出來，其他每門課帶 blocked (擋修原因)，
    前端標紅色並不能勾選。未登入時 blocked 一律 None，由前端依使用者勾的「已通過的課」自己判斷"""
    passed, _, from_record = student_passed_ids()
    fixed = fixed_classes() if from_record else []
    data = [{**o, "blocked": block_reason(o, passed, fixed) if from_record else None} for o in offerings_with_course()
            if not (from_record and o["course_id"] in passed)]
    grade = student_grade()
    lo, hi = credit_limits(grade)
    return ok(data=data, min_credits=lo, max_credits=hi, grade_level=grade,
              passed_course_ids=sorted(passed) if from_record else None)


# ---------- 儲存選課 (學生本人)：存在 data/campus_store.json 的 course_plans，不用改資料庫 ----------
# {學號: {"offering_ids": [...], "saved_at": "YYYY-MM-DD HH:MM"}}

@bp.route("/api/campus/course-plan/mine", methods=["GET"])
@require("學生", "家長")
def my_plan():
    """學生自己、家長看子女儲存過的選課；沒存過回傳 offering_ids = None"""
    saved = store.section("course_plans", dict).get(current_user()["student_id"])
    return ok(offering_ids=(saved or {}).get("offering_ids"), saved_at=(saved or {}).get("saved_at"))


@bp.route("/api/campus/course-plan/mine", methods=["PUT"])
@require("學生")
def save_my_plan():
    """儲存前再檢查一次：有擋修、已及格、衝堂、同一門課兩班、超過學分上限就不給存"""
    raw = (request.get_json(silent=True) or {}).get("offering_ids")
    ids = [str(x) for x in raw] if isinstance(raw, list) else []
    if not ids:
        return error("請至少選擇一門課")
    passed, failed, _ = student_passed_ids()
    result, message = evaluate_plan(ids, passed, failed, credit_limits(student_grade()), fixed_classes())
    if message:
        return error(message)
    errors = [i for i in result["issues"] if i["level"] == "error"]
    if errors:
        return error("還有問題沒解決，不能儲存：" + "；".join(i["message"] for i in errors))
    sid = current_user()["student_id"]
    saved = {"offering_ids": [o["offering_id"] for o in result["chosen"]], "saved_at": now_str()[:16]}
    with store.lock:
        store.section("course_plans", dict)[sid] = saved
        store.save()
    credits = result["credits"]["selected_total"]
    return ok(message=f"已儲存，共 {len(saved['offering_ids'])} 門 {credits} 學分", **saved)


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
            for oid in ids if (o := by_id.get(oid))]


def block_reason(o, passed, fixed=()):
    """這門課現在能不能選：已及格、先修未過 (擋修)、跟本學期固定的課撞堂 回傳原因，可以選回傳 None"""
    if o["course_id"] in passed:
        return f"已經及格，不用再修"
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
    result, message = evaluate_plan(chosen_ids, passed, failed, credit_limits(student_grade()),
                                    fixed_classes() if from_record else ())
    if message:
        return error(message)
    return ok(from_record=from_record, **result)


def evaluate_plan(chosen_ids, passed, failed, limits=None, fixed=()):
    """回傳 (檢查結果, None) 或 (None, 錯誤訊息)；check 與儲存共用。limits = (下限, 上限)，依年級；
    fixed = 本學期已排定的課 (fixed_classes())，撞堂算錯誤"""
    min_credits, max_credits = limits or (SEMESTER_MIN_CREDITS, SEMESTER_MAX_CREDITS)
    if len(chosen_ids) > 60:
        return None, "選課數量不合理"
    by_id = {o["offering_id"]: o for o in offerings_with_course()}
    unknown = [i for i in chosen_ids if i not in by_id]
    if unknown:
        return None, f"找不到開課代碼：{', '.join(unknown)}"
    chosen = [by_id[i] for i in dict.fromkeys(chosen_ids)]

    issues = []
    # 1. 上課時間衝突 (同一天節次重疊)
    for i, a in enumerate(chosen):
        for b in chosen[i + 1:]:
            if a["weekday"] == b["weekday"] and a["period_start"] <= b["period_end"] and b["period_start"] <= a["period_end"]:
                issues.append({"type": "time_conflict", "level": "error", "offering_ids": [a["offering_id"], b["offering_id"]],
                               "message": f"衝堂：{a['course_name']}（{a['slot']}）與 {b['course_name']}（{b['slot']}）時間重疊"})
    # 1b. 跟本學期已經排定的課撞堂 (自習那格不算，自習時段可以上課)
    for o in chosen:
        clash = fixed_clash(o, fixed)
        if clash:
            issues.append({"type": "fixed_conflict", "level": "error", "offering_ids": [o["offering_id"]],
                           "message": f"衝堂：{o['course_name']}（{o['slot']}）{fixed_clash_text(clash)}"})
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

    if planned_credits < min_credits:
        issues.append({"type": "under_min", "level": "warn", "offering_ids": [],
                       "message": f"本學期可採計 {planned_credits} 學分，低於下限 {min_credits} 學分"})
    if total_selected > max_credits:
        issues.append({"type": "over_max", "level": "error", "offering_ids": [],
                       "message": f"選課共 {total_selected} 學分，超過上限 {max_credits} 學分"})

    threshold = deps.graduation_threshold
    all_courses = {c["course_id"]: c for c in deps.load_course_map()}
    earned = sum(all_courses[c]["credits"] for c in passed if c in all_courses)
    projected = earned + planned_credits
    remaining = max(0, threshold - projected)
    if projected > threshold:
        issues.append({"type": "over_graduation_cap", "level": "error", "offering_ids": [],
                       "message": f"已修 {earned} 學分 + 本次規劃 {planned_credits} 學分，合計 {projected} 學分會超過畢業學分上限 {threshold}，請減少選課學分數"})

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
            "selected_total": total_selected,
            "projected": projected,
            "remaining": remaining,
            "progress_score": progress_score,
            "enough": projected >= threshold,
            "min": min_credits,
            "max": max_credits,
            # 以目前規劃的學分數推估還要幾個學期
            "semesters_needed": (-(-remaining // planned_credits) if planned_credits else None) if remaining else 0,
        },
        verdict=grade,
        timetable=[{"offering_id": o["offering_id"], "course_name": o["course_name"], "weekday": o["weekday"],
                    "period_start": o["period_start"], "period_end": o["period_end"], "classroom": o["classroom"],
                    "conflict": any(o["offering_id"] in i["offering_ids"] and i["type"] == "time_conflict" for i in issues)}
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


def recommend_plan(offerings, passed, base_ids, cap, short_types=frozenset()):
    """純函式 (pytest 直接呼叫)。
    offerings：offerings_with_course() 的格式 (可以帶 blocked)；passed：已及格課號 (支援 `in`)；
    base_ids：目前已排入的課 (只保留必修)；cap：這次最多排幾學分。
    回傳 {base, recommended, total, skipped:[{course_name, reason}], reason (排不滿的原因或 None)}"""
    by_id = {o["offering_id"]: o for o in offerings}
    chosen = []
    for oid in base_ids:
        o = by_id.get(oid)
        if o and _is_required(o) and o["course_id"] not in passed and not o.get("blocked") \
                and not any(c["course_id"] == o["course_id"] for c in chosen) \
                and not any(_overlap(o, c) for c in chosen):
            chosen.append(o)
    base = [o["offering_id"] for o in chosen]
    total = sum(o["credits"] for o in chosen)

    def reason_of(o):
        if o["course_id"] in passed:
            return "已經及格"
        if o.get("blocked"):
            return o["blocked"]
        pre = o.get("prerequisite_id")
        if pre and pre not in passed:
            return f"擋修：需先通過「{o.get('prerequisite_name') or pre}」"
        return None

    # 候選：選修 (不是必修) 的每門課，同一門課多班時一起考慮
    courses = {}
    for o in offerings:
        if not _is_required(o):
            courses.setdefault(o["course_id"], []).append(o)
    order = sorted(courses.values(), key=lambda secs: (secs[0].get("course_type") not in short_types, -secs[0]["credits"], secs[0]["course_id"]))
    recommended, skipped = [], []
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
        clashes = [s for s in skipped if "衝堂" in s["reason"]]
        blocked = [s for s in skipped if s["reason"].startswith(("擋修", "已經及格"))]
        if not any(s["reason"] == "再加會超過學分上限" for s in skipped):
            parts = []
            if clashes:
                parts.append(f"{len(clashes)} 門選修都跟已排的課衝堂")
            if blocked:
                parts.append(f"{len(blocked)} 門已經修過或擋修")
            reason = ("排不滿：" + "、".join(parts) + "，下學期開的選修只剩這些能選") if parts else "排不滿：下學期開的選修都已經排進去了"
    return {"base": base, "recommended": recommended, "total": total, "skipped": skipped, "reason": reason, "cap": cap}


@bp.route("/api/campus/course-plan/recommend", methods=["POST"])
@require("學生")
def recommend_my_plan():
    """一鍵選課：回傳推薦結果 (不會存檔)；學生看完按「確定」才呼叫 PUT /mine 儲存"""
    raw = (request.get_json(silent=True) or {}).get("offering_ids")
    if raw is not None and not isinstance(raw, list):
        return error("目前選課格式不對")
    base_ids = [str(x)[:20] for x in (raw or [])][:60]
    passed, failed, _ = student_passed_ids()
    fixed = fixed_classes()
    offerings = [{**o, "blocked": block_reason(o, passed, fixed)} for o in offerings_with_course()]
    lo, hi = credit_limits(student_grade())
    # 不能超過畢業學分上限 (evaluate_plan 的 over_graduation_cap)：已修 + 本學期 ≤ 畢業學分
    all_courses = {c["course_id"]: c for c in deps.load_course_map()}
    earned = sum(all_courses[c]["credits"] for c in passed if c in all_courses)
    room = deps.graduation_threshold - earned
    cap = min(hi, room) if room > 0 else hi
    audit = None
    try:
        audit = deps.graduation_audit(current_user()["student_id"]) if getattr(deps, "graduation_audit", None) else None
    except Exception:
        audit = None
    result = recommend_plan(offerings, passed, base_ids, cap, _shortfall_types(audit))
    ids = result["base"] + result["recommended"]
    check, message = evaluate_plan(ids, passed, failed, (lo, hi), fixed) if ids else ({"credits": {"remaining": None}}, None)
    if message:
        return error(message)
    by_id = {o["offering_id"]: o for o in offerings}
    rec = [by_id[i] for i in result["recommended"]]
    return ok(**result, offering_ids=ids, min_credits=lo, max_credits=hi,
              recommended_credits=sum(o["credits"] for o in rec),
              graduation_remaining=check["credits"]["remaining"],
              summary=(f"推薦了 {len(rec)} 門、共 {sum(o['credits'] for o in rec)} 學分" if rec else "沒有可以再推薦的選修"))
