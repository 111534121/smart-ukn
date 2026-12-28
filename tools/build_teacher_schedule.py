"""把試算表「全校教師課表1151」分頁轉成 db_migrations/data/0010_teacher_schedule_1151.json (給 0010 更新檔匯入 class_schedule)。

試算表每一列：老師、星期、開始節、結束節、課程、學校班級代碼、班級（系統名稱）、教室
(由學校公開的教師課表查詢整理，115-1 學期，連堂已合成一列，不含 M 節)。

用法：python tools/build_teacher_schedule.py "<試算表.xlsx>"
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from import_campus_data import read_workbook  # noqa: E402

SHEET = "全校教師課表1151"
# 教師課表查詢跟學生個人課表寫的名字不一樣時，以使用者核對過的為準 (12/13：學生課表與使用者確認是「歐貞秀」)
NAME_FIXES = {"歐盈秀": "歐貞秀"}
OUT = os.path.join(ROOT, "db_migrations", "data", "0010_teacher_schedule_1151.json")


def build(xlsx):
    rows, problems = [], []
    for r in read_workbook(xlsx)[SHEET]:
        teacher = str(r.get("老師") or "").strip()
        teacher = NAME_FIXES.get(teacher, teacher)
        cls = str(r.get("班級（系統名稱）") or "").strip()
        course = str(r.get("課程") or "").strip()
        try:
            weekday, start, end = int(r["星期"]), int(r["開始節"]), int(r["結束節"])
        except (KeyError, TypeError, ValueError):
            problems.append(f"第 {r.get('_pos')} 列星期或節次不是數字")
            continue
        if not (teacher and cls and course) or not (1 <= weekday <= 7) or not (1 <= start <= end <= 15):
            problems.append(f"第 {r.get('_pos')} 列資料不完整或節次不合理")
            continue
        rows.append({"teacher": teacher, "weekday": weekday, "period_start": start, "period_end": end,
                     "course_name": course, "school_class_code": str(r.get("學校班級代碼") or "").strip(),
                     "class_name": cls, "classroom": str(r.get("教室") or "").strip() or None})
    return rows, problems


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    rows, problems = build(sys.argv[1])
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump({"semester": "115-1", "source": "試算表「全校教師課表1151」(學校公開教師課表查詢)", "rows": rows},
                  f, ensure_ascii=False, indent=0)
    print(f"寫入 {OUT}：{len(rows)} 列、{len({r['teacher'] for r in rows})} 位老師、{len({r['class_name'] for r in rows})} 個班級、"
          f"{sum(r['period_end'] - r['period_start'] + 1 for r in rows)} 節")
    for p in problems:
        print("  略過：", p)
