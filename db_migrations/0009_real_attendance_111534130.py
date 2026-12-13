"""2026-12-13：匯入 111534130 (呂泑禎) 在學校「缺曠記錄查詢」的真實缺曠紀錄；修正課表上英文老師的名字。

1. attendance_records：這位學生原本 0 筆 (網站缺曠一直顯示全勤)，照學校系統 1111～1151 學期的缺曠表匯入。
   - 學校的表是「日期 × 節次」，網站是「日期 × 課程 × 時數」：同一天、同一門課、同一種假別的連續節次合成一筆，時數 = 節數。
   - 1151 學期 (本學期) 的日期都是週三，照目前課表把節次對到課名 (1-4 節自習、5-6 節校部週會、7-8 節社團活動)，
     網站才能照課程算扣考預警；以前的學期沒有當時的課表，課名記成「第 3-4 節」。
   - 「朝會未到」「朝會請假」不是上課節數、不算扣考，不匯入。
   - 匯入後各假別總數跟學校系統一致：曠課 9、事假 8、生理假 18、公假 64。
   - 這位學生已經有缺曠紀錄 (例如之後學校或後台補登過) 就整段略過，不重複匯入、不覆蓋。
2. class_schedule：資管五忠週二 3-4 節「進階分類通識外語類(英文)」的老師是「歐貞秀」(原本誤植成「歐良秀」)。
"""

STUDENT_ID = "111534130"

# 學校缺曠表：(民國日期, {節次: 假別})；朝會欄不列
ROWS = [
    ("111/10/06", {3: "曠課", 4: "曠課"}),
    ("112/02/23", {3: "曠課", 4: "曠課"}),
    ("112/02/24", {1: "曠課", 2: "曠課"}),
    ("112/03/29", {5: "公假", 6: "公假"}),
    ("112/12/19", {p: "生理假" for p in range(1, 9)}),
    ("113/03/22", {p: "生理假" for p in range(4, 9)}),
    ("113/03/25", {3: "曠課", 4: "曠課", 7: "公假", 8: "公假"}),
    ("113/05/22", {p: "生理假" for p in range(5, 9)}),
    ("113/05/23", {8: "曠課"}),
    ("113/06/20", {p: "公假" for p in range(1, 8)}),
    ("113/09/20", {p: "公假" for p in range(1, 9)}),
    ("113/11/12", {p: "公假" for p in range(5, 9)}),
    ("114/02/18", {p: "公假" for p in range(5, 8)}),
    ("114/05/20", {p: "公假" for p in range(1, 9)}),
    ("114/11/28", {p: "公假" for p in range(4, 9)}),
    ("114/12/03", {p: "公假" for p in range(1, 4)}),
    ("114/12/12", {p: "公假" for p in range(5, 9)}),
    ("114/12/19", {4: "公假"}),
    ("114/12/22", {p: "公假" for p in range(1, 6)}),
    ("115/01/09", {4: "生理假"}),
    ("115/09/30", {p: "公假" for p in range(5, 9)}),
    ("115/10/07", {p: "事假" for p in range(1, 9)}),
    ("115/11/25", {p: "公假" for p in range(1, 9)}),
]

# 1151 學期週三的課 (學校個人課表)：節次 → 課名
WEDNESDAY_1151 = {1: "自習/班週會/教師諮詢時間/證照輔導", 2: "自習/班週會/教師諮詢時間/證照輔導",
                  3: "自習/班週會/教師諮詢時間/證照輔導", 4: "自習/班週會/教師諮詢時間/證照輔導",
                  5: "校部週會", 6: "校部週會", 7: "社團活動", 8: "社團活動"}
SEMESTER_1151_START = "2026-08-01"


def to_iso(roc):
    y, m, d = roc.split("/")
    return f"{int(y) + 1911:04d}-{int(m):02d}-{int(d):02d}"


def records():
    """學校的「日期 × 節次」→ 網站的 (日期, 課名, 假別, 時數)"""
    out = []
    for roc, periods in ROWS:
        day = to_iso(roc)
        current = day >= SEMESTER_1151_START
        groups = []  # [課名或節次範圍, 假別, 起, 迄]
        for p in sorted(periods):
            kind = periods[p]
            course = WEDNESDAY_1151[p] if current else None
            last = groups[-1] if groups else None
            if last and last[1] == kind and last[3] == p - 1 and last[0] == course:
                last[3] = p
            else:
                groups.append([course, kind, p, p])
        for course, kind, start, end in groups:
            name = course or (f"第 {start}-{end} 節" if end > start else f"第 {start} 節")
            out.append((day, name, kind, end - start + 1))
    return out


def run(conn):
    cur = conn.cursor()
    try:
        cur.execute("SELECT COUNT(*) FROM students WHERE student_id = %s", (STUDENT_ID,))
        has_student = cur.fetchone()[0]
        cur.execute("SELECT COUNT(*) FROM attendance_records WHERE student_id = %s", (STUDENT_ID,))
        if has_student and not cur.fetchone()[0]:
            cur.executemany(
                "INSERT INTO attendance_records (student_id, date, course_name, type, notified, hours) VALUES (%s, %s, %s, %s, 1, %s)",
                [(STUDENT_ID, day, name, kind, hours) for day, name, kind, hours in records()])
        cur.execute("UPDATE class_schedule SET teacher = '歐貞秀' WHERE teacher = '歐良秀'")
        conn.commit()
    except Exception:
        conn.rollback()
        raise
