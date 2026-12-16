"""個人 1151 學期課表快照 (從校方「個人課表查詢」頁人工核對)。

這是手動快照，不是校方系統 API 或即時同步。只供該學號本人顯示。
- 111534117 張晴茹：2026-11-30 核對
- 111534115 李宗軒：2026-12-16 核對 (有補修：JAVA程式語言、行動網頁程式開發、會計學，跟班上的自習時段重疊)
"""

STUDENT_ID = "111534117"   # 舊程式相容用；新程式請用 SNAPSHOTS / has_snapshot()
SEMESTER = "1151"
CAPTURED_ON = "2026-11-30"
SOURCE_URL = "https://ec.ukn.edu.tw/Student/MainMenu.aspx"
SELF_STUDY = "自習/班週會/教師諮詢時間/證照輔導"

# 週次、起迄節、科目、老師、教室；保留校方課表同格併列的活動。
_CLASSES = [
    (1, 1, 2, "自習/班週會/教師諮詢時間/證照輔導", "彭賓鈺", "C4060"),
    (1, 3, 8, "自習/班週會/教師諮詢時間/證照輔導", "彭賓鈺", "C4110"),
    (2, 1, 2, "自習/班週會/教師諮詢時間/證照輔導", "彭賓鈺", "C4110"),
    (2, 3, 4, "統計學", "彭賓鈺", "C4070"),
    (2, 5, 5, "自習/班週會/教師諮詢時間/證照輔導", "彭賓鈺", "C4070"),
    (2, 6, 8, "AI應用精準管理", "謝樹明", "C3060"),
    (3, 1, 2, "自習/班週會/教師諮詢時間/證照輔導", "彭賓鈺", "C4070"),
    (3, 1, 2, "進階分類通識外語類(英文)", "蔡維岳", "A201"),
    (3, 3, 4, "自習/班週會/教師諮詢時間/證照輔導", "彭賓鈺", "C4070"),
    (3, 5, 6, "校部週會", "彭賓鈺", "C4110"),
    (3, 7, 8, "社團活動", "彭賓鈺", "C4110"),
    (4, 1, 2, "自習/班週會/教師諮詢時間/證照輔導", "彭賓鈺", "C4100"),
    (4, 3, 4, "自習/班週會/教師諮詢時間/證照輔導", "彭賓鈺", ""),
    (4, 5, 6, "自習/班週會/教師諮詢時間/證照輔導", "彭賓鈺", "C4100"),
    (4, 5, 6, "資訊安全與智慧財產保護", "張丕白", "C4110"),
    (4, 8, 8, "統計學", "彭賓鈺", "C4070"),
    (5, 1, 1, "自習/班週會/教師諮詢時間/證照輔導", "彭賓鈺", "C4110"),
    (5, 2, 4, "投資管理", "益西曲珍", "C4110"),
    (5, 5, 6, "商務智慧數據分析", "彭賓鈺", "C3050"),
    (5, 8, 8, "自習/班週會/教師諮詢時間/證照輔導", "彭賓鈺", ""),
    (6, 1, 1, "實務專題", "周建羽", "C2060"),
]

# 111534115 李宗軒 (資管五忠，補修 3 門)
_CLASSES_111534115 = [
    (1, 1, 2, SELF_STUDY, "彭賓鈺", "C4060"),
    (1, 3, 4, SELF_STUDY, "彭賓鈺", "C4110"),
    (1, 5, 7, "JAVA程式語言", "管育潔", "C3050"),
    (1, 5, 8, SELF_STUDY, "彭賓鈺", "C4110"),
    (2, 1, 2, SELF_STUDY, "彭賓鈺", "C4110"),
    (2, 3, 4, "進階分類通識外語類(英文)", "歐貞秀", "C4110"),
    (2, 5, 5, SELF_STUDY, "彭賓鈺", "C4070"),
    (2, 5, 5, "行動網頁程式開發", "謝樹明", "C3060"),
    (2, 7, 8, "會計學", "益西曲珍", "C4070"),
    (3, 1, 4, SELF_STUDY, "彭賓鈺", "C4070"),
    (3, 1, 2, "行動網頁程式開發", "謝樹明", "C3050"),
    (3, 5, 6, "校部週會", "彭賓鈺", "C4110"),
    (3, 7, 8, "社團活動", "彭賓鈺", "C4110"),
    (4, 1, 2, SELF_STUDY, "彭賓鈺", "C4100"),
    (4, 3, 4, SELF_STUDY, "彭賓鈺", ""),
    (4, 5, 6, SELF_STUDY, "彭賓鈺", "C4100"),
    (4, 5, 6, "資訊安全與智慧財產保護", "張丕白", "C4110"),
    (4, 7, 7, "會計學", "益西曲珍", "C4070"),
    (5, 1, 1, SELF_STUDY, "彭賓鈺", "C4110"),
    (5, 2, 4, "投資管理", "益西曲珍", "C4110"),
    (5, 5, 7, "商務智慧數據分析", "彭賓鈺", "C3050"),
    (5, 8, 8, SELF_STUDY, "彭賓鈺", ""),
    (6, 1, 1, "實務專題", "周建羽", "C2060"),
]

SNAPSHOTS = {"111534117": _CLASSES, "111534115": _CLASSES_111534115}


def has_snapshot(student_id):
    return student_id in SNAPSHOTS


def course_at(student_id, weekday, period):
    """快照裡某天某節的課名；同一節有補修課跟自習重疊時以補修課為準 (學生實際去上的課)"""
    names = [c[3] for c in SNAPSHOTS.get(student_id, []) if c[0] == weekday and c[1] <= period <= c[2]]
    real = [n for n in names if n != SELF_STUDY]
    return (real or names or [None])[0]


def rows(student_id=STUDENT_ID):
    classes = SNAPSHOTS.get(student_id, [])
    base = 100000 + 1000 * (list(SNAPSHOTS).index(student_id) if student_id in SNAPSHOTS else 0)  # 每人 id 不重疊
    return [dict(id=base + i, class_name=None, student_id=student_id,
                 weekday=weekday, period_start=start, period_end=end,
                 course_name=name, teacher=teacher, classroom=room,
                 activity_type="class", allow_retake_overlap=False, schedule_snapshot=True)
            for i, (weekday, start, end, name, teacher, room) in enumerate(classes, 1)]
