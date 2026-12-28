"""課程地圖與課程大綱 (12/24 官網學生專區 8/8)。

擴充既有的「智慧選課」(每門課旁加「看大綱」) 與「畢業門檻」(加「課程地圖」區塊)。
資料來源：資訊管理科官網「修業科目表」111 學年度入學五專 (民國 111 年 3 月 30 日校課程委員會議訂定、114 年 6 月 25 日修訂)
https://im.ukn.edu.tw/p/405-1028-609,c82.php — 各科的學年學期、學分、必選修、模組、證照備註都照這份表。
官網沒有公開各科的課程大綱 (教學目標、每週進度、評分方式)，這些欄位一律標「待補」；
課程地圖資料表 (course_map) 有課程說明的就帶出來。其他入學年度請看官網的修業科目表。
"""
import re

from flask import Blueprint, request, session

from .common import deps, error, ok

bp = Blueprint("campus_curriculum", __name__)

COHORT = 111
SOURCE_NAME = "資訊管理科 111 學年度入學五專修業科目表"
SOURCE_URL = "https://im.ukn.edu.tw/var/file/28/1028/img/519/369604849.pdf"
SOURCE_PAGE = "https://im.ukn.edu.tw/p/405-1028-609,c82.php?Lang=zh-tw"
MAP_PAGE = "https://im.ukn.edu.tw/p/405-1028-218,c82.php?Lang=zh-tw"
OPEN_COURSES_PAGE = "https://ec.ukn.edu.tw/ScInfo/4-4-1_other_important.html"
TODO = "待補"
TOTAL_CREDITS, REQUIRED_CREDITS, ELECTIVE_CREDITS = 220, 181, 39
SEMESTERS = ["1上", "1下", "2上", "2下", "3上", "3下", "4上", "4下", "5上", "5下"]
RULES = [
    "總畢業學分 220 學分（必修 181、選修 39）。",
    "五專 1～3 年級每學期修讀 20～32 學分；4～5 年級 12～28 學分，全學期實習的學期不得少於 9 學分。",
    "進階分類通識課程依每學期實際開設的科目。",
    "專業選修以外可跨科選修，列計畢業選修學分最多 20 學分。",
    "自主學習專業課程可認列畢業學分，最多 6 學分。",
    "畢業前要符合本科學生畢業門檻實施要點。",
]

R_SCHOOL, R_COLLEGE, R_GENERAL, R_GE, R_PRO, E_PRO = "校定必修", "院定必修", "一般科目必修", "進階分類通識必修", "專業必修", "專業選修"
M_BIZ, M_SW, M_INTERN, M_MICRO = "商務網站經營模組", "資訊軟體開發模組", "校外實習", "微學分"


def _c(name, en, credits, category, sems, kind="", module="", note=""):
    return {"name": name, "en": en, "credits": credits, "category": category, "kind": kind, "module": module,
            "semesters": sems, "note": note, "required": category != E_PRO}


# 學期欄：{學期: 該學期學分}；照修業科目表的位置填
COURSES = [
    _c("全民國防教育", "All-Out Defense Education", 2, R_SCHOOL, {"1上": 1, "1下": 1}),
    _c("康寧全人教育", "Kang Ning Holistic Education", 2, R_SCHOOL, {"1上": 2}),
    _c("服務學習與實踐", "Service Learning & Practice", 0, R_SCHOOL, {"2上": 0, "2下": 0}),
    _c("康寧勞作教育", "Kang Ning Labor Education", 0, R_SCHOOL, {"1上": 0, "1下": 0, "2上": 0, "2下": 0, "3上": 0}),
    _c("實務專題", "Project", 2, R_COLLEGE, {"5上": 1, "5下": 1}),
    _c("管理學", "Management", 2, R_COLLEGE, {"1上": 2}),
    _c("國文", "Chinese", 8, R_GENERAL, {"1上": 2, "1下": 2, "2上": 2, "2下": 2}),
    _c("本土語文/台灣手語", "Native Language/Sign Language", 2, R_GENERAL, {"3下": 2}),
    _c("英文", "English", 8, R_GENERAL, {"1上": 2, "1下": 2, "2上": 2, "2下": 2}),
    _c("數學", "Mathematics", 4, R_GENERAL, {"1上": 2, "1下": 2}),
    _c("歷史", "History", 2, R_GENERAL, {"2下": 2}),
    _c("公民與社會", "Citizen and Society", 2, R_GENERAL, {"3上": 2}),
    _c("物理", "Physics", 2, R_GENERAL, {"2上": 2}),
    _c("化學", "Chemistry", 2, R_GENERAL, {"2下": 2}),
    _c("音樂", "Music", 2, R_GENERAL, {"1上": 2}),
    _c("藝術生活", "Arts Life", 2, R_GENERAL, {"3上": 2}),
    _c("資訊科技", "Information Technology", 2, R_GENERAL, {"1上": 2}),
    _c("生涯規畫", "Career Development", 2, R_GENERAL, {"3下": 2}),
    _c("健康與護理", "Health and Nursing", 2, R_GENERAL, {"2上": 2}),
    _c("體育", "Physical Education", 6, R_GENERAL, {s: 1 for s in SEMESTERS[:6]}),
    _c("進階分類通識課程國文藝術類", "GE Advanced Course-Chinese & Arts", 2, R_GE, {"4上": 2}),
    _c("進階分類通識課程數學類", "GE Advanced Course-Mathematics", 2, R_GE, {"2上": 2}),
    _c("進階分類通識課程自然健康類", "GE Advanced Course-Nature & Health", 2, R_GE, {"4上": 2}),
    _c("進階分類通識課程社會類", "GE Advanced Course-Social Studies", 2, R_GE, {"5下": 2}),
    _c("進階分類通識課程外語類", "GE Advanced Course-Foreign Languages", 2, R_GE, {"5上": 2}),
    # 專業必修：理論課程
    _c("資訊科技進階", "Advanced Information Technology", 2, R_PRO, {"1下": 2}, "理論課程"),
    _c("會計概論", "Introduction to Accounting", 6, R_PRO, {"1上": 3, "1下": 3}, "理論課程"),
    _c("會計學", "Accounting", 6, R_PRO, {"2上": 3, "2下": 3}, "理論課程", note="會計丙級"),
    _c("管理學 (專業)", "Management", 2, R_PRO, {"1下": 2}, "理論課程"),
    _c("行銷管理", "Marketing Management", 4, R_PRO, {"2上": 2, "2下": 2}, "理論課程"),
    _c("統計學", "Statistics", 3, R_PRO, {"2上": 3}, "理論課程"),
    _c("微積分", "Calculus", 3, R_PRO, {"2下": 3}, "理論課程"),
    _c("經濟學", "Economics", 6, R_PRO, {"3上": 3, "3下": 3}, "理論課程"),
    _c("管理資訊系統", "Information Management System", 3, R_PRO, {"5下": 3}, "理論課程"),
    _c("商務網站經營", "Commerce Website Management", 3, R_PRO, {"3下": 3}, "理論課程"),
    _c("溝通與簡報實務", "Communication and Presentation Practice", 3, R_PRO, {"4上": 3}, "理論課程"),
    _c("行銷企劃書撰寫", "Marketing Proposal Writing", 2, R_PRO, {"3上": 2}, "理論課程"),
    _c("資料庫伺服器管理與實作", "Database Server Implementation and Administration", 2, R_PRO, {"3上": 2}, "理論課程"),
    _c("計算機網路", "Computer networking and management", 2, R_PRO, {"3下": 2}, "理論課程"),
    _c("系統分析與設計", "System Analysis and Design", 3, R_PRO, {"3下": 3}, "理論課程"),
    _c("作業系統", "Operating System", 2, R_PRO, {"3上": 2}, "理論課程"),
    _c("資料結構", "Data Structures", 3, R_PRO, {"3上": 3}, "理論課程"),
    _c("資訊安全與智慧財產保護", "Information Security And Intellectual Property Protection", 2, R_PRO, {"5上": 2}, "理論課程"),
    # 專業必修：實作課程
    _c("商業套裝軟體", "Business Package Software", 4, R_PRO, {"2上": 2, "2下": 2}, "實作課程", note="軟體應用丙乙級"),
    _c("硬體裝修", "PC DIY and Repairing", 4, R_PRO, {"1上": 2, "1下": 2}, "實作課程", note="硬體裝修丙級"),
    _c("程式設計", "Programming Language", 6, R_PRO, {"1上": 3, "1下": 3}, "實作課程"),
    _c("行動網頁程式開發", "Mobile Webpage Programming", 6, R_PRO, {"2上": 3, "2下": 3}, "實作課程"),
    _c("辦公室自動化", "Office Automation", 4, R_PRO, {"3上": 2, "3下": 2}, "實作課程"),
    _c("數位化資料處理", "Digital Data Processing", 4, R_PRO, {"1上": 2, "1下": 2}, "實作課程", note="軟體應用丙級"),
    _c("網頁設計", "Webpage Design", 4, R_PRO, {"2上": 2, "2下": 2}, "實作課程", note="網頁設計丙級"),
    _c("電腦繪圖與動畫", "Computer Graphics and Animation", 3, R_PRO, {"1下": 3}, "實作課程"),
    _c("商務智慧數據分析", "Business Intelligence and Data Analysis", 3, R_PRO, {"5上": 3}, "實作課程"),
    _c("行動應用服務開發", "Mobile application service development", 3, R_PRO, {"4上": 3}, "實作課程"),
    _c("商品攝影與後製", "Commodity photography and post-production", 2, R_PRO, {"1下": 2}, "實作課程"),
    _c("中英文輸入", "Typing", 2, R_PRO, {"1上": 1, "1下": 1}, "實作課程"),
    _c("微電影製作", "Microfilm Production", 2, R_PRO, {"2上": 2}, "實作課程"),
    _c("JAVA程式語言", "JAVA Programming Language", 6, R_PRO, {"3上": 3, "3下": 3}, "實作課程"),
    _c("資料庫管理實務(SQL)", "Database Management Practice (SQL)", 2, R_PRO, {"3下": 2}, "實作課程"),
    _c("PYTHON程式語言", "PYTHON Programming Language", 3, R_PRO, {"4上": 3}, "實作課程"),
    _c("創意機器人", "Creative Robotic", 2, R_PRO, {"1上": 2}, "實作課程"),
    # 專業選修：商務網站經營模組
    _c("會計實務", "Practice In Accounting", 3, E_PRO, {"3上": 3}, "實作課程", M_BIZ),
    _c("會計實務進階", "Advance Empirical Accounting", 3, E_PRO, {"3下": 3}, "實作課程", M_BIZ),
    _c("電子書製作與應用", "E-book production and application", 3, E_PRO, {"5上": 3}, "實作課程", M_BIZ),
    _c("大數據應用", "Big Data Applications", 3, E_PRO, {"5下": 3}, "實作課程", M_BIZ),
    _c("生活理財", "Life Financial Management", 3, E_PRO, {"5下": 3}, "實作課程", M_BIZ),
    _c("微電影製作 (選修)", "Microfilm Production", 3, E_PRO, {"4上": 3}, "實作課程", M_BIZ),
    _c("消費者行為", "Customer Behavior", 3, E_PRO, {"2下": 3}, "理論課程", M_BIZ),
    _c("顧客關係管理", "Customer Relationship Management", 3, E_PRO, {"3上": 3}, "理論課程", M_BIZ),
    _c("財務管理", "Financial Management", 3, E_PRO, {"4上": 3}, "理論課程", M_BIZ),
    _c("投資管理", "Investment Management", 3, E_PRO, {"5上": 3}, "理論課程", M_BIZ),
    _c("醫療資訊系統", "Healthcare Information System", 3, E_PRO, {"5下": 3}, "理論課程", M_BIZ),
    _c("資訊倫理與法規", "Information Ethics and Regulations", 3, E_PRO, {"2下": 3}, "理論課程", M_BIZ),
    _c("智慧生活產品應用", "Smart Living Product Applications", 3, E_PRO, {"2下": 3}, "理論課程", M_BIZ),
    _c("Office VBA應用", "Office VBA Applications", 3, E_PRO, {"2下": 3}, "理論課程", M_BIZ),
    _c("創意發明實務", "Creative Invention Practices", 3, E_PRO, {"3下": 3}, "理論課程", M_BIZ),
    _c("自媒體經營管理", "The Operation and Management of Self-media", 3, E_PRO, {"4上": 3}, "理論課程", M_BIZ),
    _c("創新與創業管理", "Innovation and Entrepreneurship Management", 3, E_PRO, {"5下": 3}, "理論課程", M_BIZ),
    _c("電商資訊安全", "E-commerce Information Security", 3, E_PRO, {"5上": 3}, "理論課程", M_BIZ),
    # 專業選修：資訊軟體開發模組
    _c("創意機器人進階", "Advance Robotics", 3, E_PRO, {"2下": 3}, "實作課程", M_SW),
    _c("物聯網應用(arduino)", "Applications of Internet of Things (arduino)", 3, E_PRO, {"3下": 3}, "實作課程", M_SW),
    _c("作業系統與網路安全實務", "Operating System and Network Security Practice", 3, E_PRO, {"4上": 3}, "實作課程", M_SW),
    _c("作業系統管理", "Operating system management", 3, E_PRO, {"3下": 3}, "實作課程", M_SW),
    _c("多媒體設計", "Computer Multimedia Design", 3, E_PRO, {"2下": 3}, "實作課程", M_SW),
    _c("商品3D設計與列印", "Commercial 3D product design", 3, E_PRO, {"3上": 3}, "實作課程", M_SW),
    _c("影像處理", "Image Processing", 3, E_PRO, {"2下": 3}, "實作課程", M_SW),
    _c("多媒體製作與應用", "Multimedia Production and Application", 3, E_PRO, {"3上": 3}, "實作課程", M_SW),
    _c("行動裝置程式設計", "Mobile Device Programming", 3, E_PRO, {"2下": 3}, "實作課程", M_SW),
    _c("Linux系統管理", "Linux System Management", 3, E_PRO, {"4上": 3}, "實作課程", M_SW),
    _c("Windows伺服器管理", "Windows Server Management", 3, E_PRO, {"4上": 3}, "實作課程", M_SW),
    _c("軟體測試實務", "Software Testing Practice", 3, E_PRO, {"3下": 3}, "實作課程", M_SW),
    _c("生成式人工智慧之應用", "Applications of Generative Artificial Intelligence", 3, E_PRO, {"4上": 3}, "實作課程", M_SW),
    _c("動態網頁程式設計進階", "Advance Dynamic Web Programming", 3, E_PRO, {"3下": 3}, "實作課程", M_SW),
    _c("物件導向程式設計", "Object-Oriented Programming", 3, E_PRO, {"5上": 3}, "實作課程", M_SW),
    _c("物件導向程式設計進階", "Advanced Object-Oriented Programming", 3, E_PRO, {"5下": 3}, "實作課程", M_SW),
    _c("響應式網頁設計", "Responsive Web Design", 3, E_PRO, {"4上": 3}, "實作課程", M_SW),
    _c("R語言與資料分析", "R Language and Data Analysis", 3, E_PRO, {"5下": 3}, "理論課程", M_SW),
    _c("嵌入式系統與物聯網", "Embedded Systems and Internet of Things", 3, E_PRO, {"5上": 3}, "理論課程", M_SW),
    _c("雲端應用", "Cloud applications", 3, E_PRO, {"5下": 3}, "理論課程", M_SW),
    _c("軟體工程", "Software Engineering", 3, E_PRO, {"4上": 3}, "理論課程", M_SW),
    _c("軟體品質", "Software Quality", 3, E_PRO, {"5上": 3}, "理論課程", M_SW),
    _c("專案管理", "Project Management", 3, E_PRO, {"5下": 3}, "理論課程", M_SW),
    # 專業選修：校外實習、微學分
    _c("資訊管理企業實習", "Information Management Internship in Enterprises", 9, E_PRO, {"4下": 9}, "", M_INTERN, "每週 40 小時"),
    _c("資訊管理產業實習", "Information Management Internship in Industries", 6, E_PRO, {"4下": 6}, "", M_INTERN, "每週 27 小時"),
    _c("資訊產業實務實習", "Information Industry Practical Internship", 9, E_PRO, {"5上": 9}, "", M_INTERN, "每週 40 小時"),
    _c("資訊管理實務實習", "Information Management Practice Internship", 6, E_PRO, {"5上": 6}, "", M_INTERN, "每週 27 小時"),
    _c("資訊管理就業接軌實習", "Information Management Internship for Employment Connection", 6, E_PRO, {"5下": 6}, "", M_INTERN, "每週 27 小時"),
    *[_c(f"微學分({n})", f"Micro credits({r})", 1, E_PRO, {}, "", M_MICRO, "不限學期")
      for n, r in (("一", "I"), ("二", "II"), ("三", "III"), ("四", "IV"))],
]
for i, c in enumerate(COURSES, 1):
    c["id"] = f"im111-{i:03d}"
    c["plain_name"] = re.sub(r"\s*\((專業|選修)\)$", "", c["name"])


def norm(name):
    """比對課名用：去掉空白、標點、括號裡的副標，劃/畫 視為同字，英文轉大寫"""
    s = str(name or "").upper().replace("劃", "畫").replace("臺", "台").replace("通識課程", "通識")
    s = re.sub(r"[（(](?!SQL|ARDUINO|[一二三四])[^)）]*[)）]", "", s)
    s = re.sub(r"^[一二三四五]年", "", s.strip())
    s = re.split(r"[─—–]", s)[0]
    s = re.sub(r"[\s\-_‧·、/()（）]", "", s)
    return ALIASES.get(s, s)


ALIASES = {"本土語文": "本土語文台灣手語", "台灣手語": "本土語文台灣手語"}


def find_course(name):
    """用課名找修業科目表的那一門；找不到回傳 None"""
    key = norm(name)
    if not key:
        return None
    for k in dict.fromkeys((key, re.sub(r"[一二三四]$", "", key))):  # 程式設計(一) 也算程式設計
        for c in COURSES:
            if norm(c["plain_name"]) == k:
                return c
    return None


def syllabus(name, course_id="", map_id=""):
    """一門課的大綱卡：修業科目表有的照填，沒有公開的欄位標「待補」"""
    c = next((x for x in COURSES if x["id"] == map_id), None) if map_id else None
    c = c or find_course(name)
    desc = ""
    if course_id:
        row = next((r for r in deps.load_course_map() if r.get("course_id") == course_id), None)
        desc = (row or {}).get("description") or ""
    base = {
        "name": c["plain_name"] if c else str(name or ""),
        "objectives": desc or TODO, "weekly_plan": TODO, "grading": TODO, "textbook": TODO,
        "source_name": SOURCE_NAME, "source_url": SOURCE_URL, "open_courses_url": OPEN_COURSES_PAGE,
    }
    if not c:
        return {**base, "found": False, "en": "", "credits": None, "category": TODO, "semesters": TODO, "note": ""}
    sems = "、".join(f"{s[0]}年級{s[1]}學期" for s in c["semesters"]) or c["note"]
    return {**base, "found": True, "en": c["en"], "credits": c["credits"], "category": c["category"], "kind": c["kind"],
            "module": c["module"], "semesters": sems, "note": c["note"], "required": c["required"]}


def passed_names(student_id):
    """學生已通過課程的課名 (比對用)"""
    if not student_id:
        return set(), set()
    names = {r["course_id"]: r["course_name"] for r in deps.load_course_map()}
    passed, failed, _ = deps.summarize_credits(deps.load_student_credits(student_id))
    return {norm(names.get(i, "")) for i in passed}, {norm(names.get(i, "")) for i in failed}


@bp.route("/api/courses/syllabus", methods=["GET"])
def course_syllabus():
    name = (request.args.get("name") or "").strip()
    if not name or len(name) > 80:
        return error("請提供課程名稱")
    return ok(data=syllabus(name, (request.args.get("course_id") or "").strip(), (request.args.get("map_id") or "").strip()))


@bp.route("/api/courses/curriculum-map", methods=["GET"])
def curriculum_map():
    """資管科 111 學年度入學五專課程地圖；學生／家長登入會標出已通過、未通過"""
    sid = session.get("student_id") if session.get("role") in ("學生", "家長") else None
    passed, failed = passed_names(sid)
    items = []
    for c in COURSES:
        key = norm(c["plain_name"])
        status = "passed" if key in passed else "failed" if key in failed else ""
        items.append({k: c[k] for k in ("id", "name", "en", "credits", "category", "kind", "module", "semesters", "note", "required")}
                     | {"status": status})
    return ok(data=items, semesters=SEMESTERS, cohort=COHORT, rules=RULES, personalized=bool(sid),
              totals={"total": TOTAL_CREDITS, "required": REQUIRED_CREDITS, "elective": ELECTIVE_CREDITS},
              source={"name": SOURCE_NAME, "url": SOURCE_URL, "page": SOURCE_PAGE, "map_image_page": MAP_PAGE})
