"""2026-12-13：匯入 115-1 全校教師課表 (待辦「老師課表補上全校各年級的課」)。

資料在 db_migrations/data/0010_teacher_schedule_1151.json (由 tools/build_teacher_schedule.py 從試算表「全校教師課表1151」產生)：
205 位老師、157 個班級、1,329 列 (2,729 節)，不含 M 節。

寫進 class_schedule，老師的「我的課表」、地圖上「老師現在有沒有課」、班級通知可以發的課、學生首頁課表都讀這張表：
1. 試算表有的班級：先刪掉該班原本的整班課表 (多半是示範資料)，換成官網課表。
   - 一門課有好幾位老師 (例如週六實務專題 5 位老師) 時每位老師各存一列，每位老師的課表才查得到；
     學生看的時候由 dashboard/sources.py 的 merge_coteachers 合成一列。
   - 資管五忠例外：原本有、但官網教師課表沒有的時段 (週三 5-8 節校部週會、社團活動，學生個人課表上有，
     教師課表查詢沒有) 保留，其他照官網 (12/13 決定)。
2. 試算表沒有的班級 (例如示範用的護理四忠、資管三孝) 與學生個人加選的重補修 (class_name 為空) 不動。
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
KEEP_UNCOVERED = {"資管五忠"}


def _overlaps(a, b):
    return a["weekday"] == b["weekday"] and a["period_start"] <= b["period_end"] and b["period_start"] <= a["period_end"]


def run(conn):
    with open(os.path.join(HERE, "data", "0010_teacher_schedule_1151.json"), encoding="utf-8") as f:
        rows = json.load(f)["rows"]
    by_class = {}
    for r in rows:
        by_class.setdefault(r["class_name"], []).append(r)
    cur = conn.cursor(dictionary=True)
    try:
        for cls, new_rows in by_class.items():
            cur.execute("SELECT id, weekday, period_start, period_end FROM class_schedule WHERE class_name = %s AND student_id IS NULL", (cls,))
            old = cur.fetchall()
            drop = [o["id"] for o in old if cls not in KEEP_UNCOVERED or any(_overlaps(o, n) for n in new_rows)]
            if drop:
                cur.execute(f"DELETE FROM class_schedule WHERE id IN ({','.join(['%s'] * len(drop))})", drop)
            cur.executemany(
                "INSERT INTO class_schedule (class_name, student_id, weekday, period_start, period_end, course_name, classroom, teacher, activity_type, allow_retake_overlap) "
                "VALUES (%s, NULL, %s, %s, %s, %s, %s, %s, 'class', 0)",
                [(cls, r["weekday"], r["period_start"], r["period_end"], r["course_name"], r["classroom"], r["teacher"]) for r in new_rows])
        conn.commit()
    except Exception:
        conn.rollback()
        raise
