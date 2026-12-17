"""12/16 匯入 111534115 (李宗軒) 學校系統真實資料：缺曠總數要跟學校一致、個人課表快照、敏感事由不進展示站"""
import collections
import importlib.util
import os

from dashboard import official_schedule_snapshot as snap

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _migration():
    spec = importlib.util.spec_from_file_location("m0014", os.path.join(ROOT, "db_migrations", "0014_real_data_111534115.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def test_attendance_totals_match_school_system():
    totals = collections.Counter()
    for _day, _name, kind, hours in _migration().attendance():
        totals[kind] += hours
    assert dict(totals) == {"曠課": 99, "遲到": 4, "事假": 20, "病假": 47, "心理假": 8, "公假": 25}


def test_current_semester_absences_mapped_to_courses():
    rows = [r for r in _migration().attendance() if r[0] >= "2026-08-01"]
    assert ("2026-09-14", "JAVA程式語言", "曠課", 3) in rows          # 補修課跟自習同時段，以補修課為準
    assert all(not name.startswith("第 ") or name == "第 8 節" for _d, name, _k, _h in rows)


def test_grades_and_types():
    m = _migration()
    g = m.grades()
    assert len(g) == 110
    assert {r["kind"] for r in g if r["kind"] not in ("補修", "寒修", "暑修")} <= set(m.COURSE_TYPE)
    assert ("114-5", "5341117", 0.0) in {(r["semester"], r["course_id"], r["score"]) for r in g}


def test_sensitive_reason_not_stored():
    reasons = [r[3] for r in _migration().AWARDS]
    assert "依學生獎懲規定處分" in reasons and not any("照片" in r for r in reasons)


def test_award_semesters():
    m = _migration()
    import datetime
    assert m.semester_of(datetime.date(2022, 12, 22)) == "111-1"
    assert m.semester_of(datetime.date(2023, 3, 17)) == "111-2"
    assert m.semester_of(datetime.date(2024, 1, 2)) == "112-1"


def test_schedule_snapshot_for_both_students():
    assert snap.has_snapshot("111534117") and snap.has_snapshot("111534115") and not snap.has_snapshot("111534130")
    a, b = snap.rows("111534117"), snap.rows("111534115")
    assert len(snap.rows()) == len(a) and not {r["id"] for r in a} & {r["id"] for r in b}
    assert all(r["student_id"] == "111534115" for r in b)
    assert snap.course_at("111534115", 2, 7) == "會計學"


def test_self_study_yields_to_chosen_courses():
    """12/17：自習時段可以上課，課表只顯示選好的課，自習只留沒被佔用的節次，不再出現「時段重疊」"""
    from dashboard.sources import yield_self_study
    rows = yield_self_study(snap.rows("111534115"))
    by_day = lambda d: [(r["period_start"], r["period_end"], r["course_name"]) for r in rows if r["weekday"] == d]
    assert by_day(1) == [(1, 2, snap.SELF_STUDY), (3, 4, snap.SELF_STUDY), (5, 7, "JAVA程式語言"), (8, 8, snap.SELF_STUDY)]
    assert by_day(4)[2:] == [(5, 6, "資訊安全與智慧財產保護"), (7, 7, "會計學")]
    for d in range(1, 7):   # 同一天不會再有節次重疊
        spans = sorted((a, b) for a, b, _ in by_day(d))
        assert all(spans[i][1] < spans[i + 1][0] for i in range(len(spans) - 1)), d
    # 兩門真正的課撞在一起 (不是自習) 還是照樣列出，讓前端標「時段重疊」
    clash = [{"weekday": 1, "period_start": 1, "period_end": 2, "course_name": "甲"},
             {"weekday": 1, "period_start": 2, "period_end": 3, "course_name": "乙"}]
    assert len(yield_self_study(clash)) == 2
