"""12/27：缺曠統計 = 學校缺曠紀錄 + 已核准的線上假單 (同一套)；最上面的各假別時數加總 = 各科時數加總"""
import app as app_module
from attendance.policy import summarize_attendance


def test_leave_periods_parsing():
    assert app_module._leave_periods("1-4", [1, 2]) == {1, 2, 3, 4}
    assert app_module._leave_periods("1,3、5", []) == {1, 3, 5}
    assert app_module._leave_periods("", [2, 6]) == {2, 6}


def test_approved_leaves_become_course_hours(monkeypatch):
    # 星期三 (2026-12-02)：1-2 節 A 課、3-4 節 B 課
    monkeypatch.setattr(app_module, "student_schedule_for", lambda sid: [
        {"weekday": 3, "period_start": 1, "period_end": 2, "course_name": "A 課"},
        {"weekday": 3, "period_start": 3, "period_end": 4, "course_name": "B 課"}])
    leaves = [{"id": 1, "student_id": "X1", "leave_type": "病假", "start_date": "2026-12-02", "end_date": "2026-12-02", "periods": "1-4", "status": "已核准"},
              {"id": 2, "student_id": "X1", "leave_type": "病假", "start_date": "2026-12-02", "end_date": "2026-12-02", "periods": "1-3", "status": "已核准"},  # 重疊只算一次
              {"id": 3, "student_id": "X1", "leave_type": "事假", "start_date": "2026-12-02", "end_date": "2026-12-02", "periods": "1-4", "status": "待審核"}]  # 沒核准不算
    school = [{"id": 9, "student_id": "X1", "date": "2026-12-02", "course_name": "B 課", "type": "公假", "hours": 2}]   # 學校紀錄為準
    extra = app_module.approved_leave_attendance_records("X1", school, leaves)
    assert [(r["course_name"], r["type"], r["hours"]) for r in extra] == [("A 課", "病假", 2)]
    s = summarize_attendance(school + extra, {"A 課": 2, "B 課": 2}, {}, "115-1")
    assert s["hours_by_type"] == {"公假": 2, "病假": 2} and s["totals"]["病假"] == 1
    assert s["counted_hours_total"] == sum(c["counted_hours"] for c in s["courses"]) == 4
    assert {c["course_name"]: c["type_hours"] for c in s["courses"]} == {"A 課": {"病假": 2}, "B 課": {"公假": 2}}
