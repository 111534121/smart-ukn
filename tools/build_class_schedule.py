"""把試算表「全校班級課表1151」分頁轉成 timetable/data/class_schedule_1151.json (課表查詢、補課找時間讀這份)。

試算表每一列：學制科系、年級、班別、班級、星期、星期代碼、開始節、結束節、上課時間、課程、教室、老師、備註
(官網班級課表，115-1 學期，20 個學制科系、205 個班別、1,901 段課)。M 節 (08:10 自主學習) 存成第 0 節。

五專的班級另外算出系統裡用的班名 (例如「五專資管5年級忠班」→「資管五忠」)，停調課通知、導師班都用這個名字。

用法：python tools/build_class_schedule.py "<試算表.xlsx>"
"""
import json
import os
import re
import sys
from datetime import date

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from import_campus_data import read_workbook  # noqa: E402

SHEET = "全校班級課表1151"
OUT = os.path.join(ROOT, "timetable", "data", "class_schedule_1151.json")
GRADE_TEXT = {1: "一", 2: "二", 3: "三", 4: "四", 5: "五"}


def system_class_name(program, grade, section):
    """五專：「534五專資管」5 年級 忠班 → 資管五忠；其他學制沒有對應的系統班名，回傳空字串"""
    m = re.match(r"^\d+五專(.+)$", program)
    if m and grade in GRADE_TEXT:
        return f"{m.group(1)}{GRADE_TEXT[grade]}{section}"
    return ""


def build(xlsx):
    rows, problems = [], []
    for r in read_workbook(xlsx)[SHEET]:
        get = lambda k: str(r.get(k) or "").strip()
        period = lambda k: 0 if get(k).upper() == "M" else int(get(k))  # M = 08:10 自主學習，存成第 0 節
        try:
            weekday, start, end, grade = int(get("星期代碼")), period("開始節"), period("結束節"), int(get("年級"))
        except ValueError:
            problems.append(f"第 {r.get('_pos')} 列星期或節次不是數字")
            continue
        program, section, label, course = get("學制科系"), get("班別"), get("班級"), get("課程")
        if not (program and label and course) or not (1 <= weekday <= 7) or not (0 <= start <= end <= 15):
            problems.append(f"第 {r.get('_pos')} 列資料不完整或節次不合理")
            continue
        rows.append({
            "program": program, "grade": grade, "section": section, "class_label": label,
            "class_name": system_class_name(program, grade, section),
            "weekday": weekday, "period_start": start, "period_end": end, "time": get("上課時間"),
            "course_name": course, "classroom": get("教室"),
            "teachers": [t for t in re.split(r"[、,，/]", get("老師")) if t.strip()],
            "note": get("備註"),
        })
    return rows, problems


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    rows, problems = build(sys.argv[1])
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump({"updated_at": date.today().isoformat(), "semester": "115-1", "source": "試算表「全校班級課表1151」(官網班級課表查詢)", "rows": rows},
                  f, ensure_ascii=False, indent=0)
    print(f"寫入 {OUT}：{len(rows)} 段課、{len({r['class_label'] for r in rows})} 個班別、{len({r['program'] for r in rows})} 個學制科系")
    for p in problems:
        print("  略過：", p)
