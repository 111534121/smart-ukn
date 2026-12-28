"""12/28：老師辦公室與目前狀態「只看本學期有課」— 依本學期全校課表 (timetable) 篩系科有排課的老師；
科主任、導師、專題指導老師、科助沒課也列出；取消勾選跟原本一樣全部列出。"""
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]

ROWS = [
    {"program": "534五專資管", "teachers": ["上課甲"], "course_name": "程式設計"},
    {"program": "512五專護理", "teachers": ["護理乙"], "course_name": "基本護理"},
    {"program": "534五專資管", "teachers": ["待聘"], "course_name": "選修"},
]
PROFILES = [
    {"id": 1, "name": "上課甲", "title": "講師", "dept_name": "資訊管理科", "email": "", "fields": "資訊科技",
     "expertise": "程式", "research_summary": "", "accepts_projects": 1, "is_public": 1},
    {"id": 2, "name": "沒課丙", "title": "兼任講師", "dept_name": "資訊管理科", "email": "", "fields": "資訊科技",
     "expertise": "程式", "research_summary": "", "accepts_projects": 0, "is_public": 1},
    {"id": 3, "name": "主任丁", "title": "講師兼資管科代理主任", "dept_name": "資訊管理科", "email": "", "fields": "資訊科技",
     "expertise": "程式", "research_summary": "", "accepts_projects": 1, "is_public": 1},
    {"id": 4, "name": "護理乙", "title": "講師", "dept_name": "資訊管理科", "email": "", "fields": "資訊科技",
     "expertise": "程式", "research_summary": "", "accepts_projects": 0, "is_public": 1},
]


@pytest.fixture
def fac(monkeypatch):
    import app as A
    import faculty
    import timetable
    monkeypatch.setattr(timetable, "rows", lambda: ROWS)
    monkeypatch.setattr(timetable, "semester", lambda: "115-1")
    monkeypatch.setattr(faculty, "load_profiles", lambda: [dict(p) for p in PROFILES])
    monkeypatch.setattr(faculty, "published_teachers", lambda schedule=None: [])
    monkeypatch.setattr(faculty, "load_schedule", lambda: [])
    monkeypatch.setattr(faculty.deps, "fetch_db_rows", lambda *a, **k: [], raising=False)
    import im_projects
    monkeypatch.setattr(im_projects, "_teams", lambda: [
        {"advisor": "沒課丙", "advisor_status": "已確認", "demo": True},  # 虛構展示組不算
    ])
    return A.app.test_client()


def _names(client, qs):
    return sorted(t["name"] for t in client.get(f"/api/faculty?{qs}").get_json()["data"])


def test_term_only_keeps_teachers_with_classes_in_selected_dept(fac):
    assert _names(fac, "dept=資訊管理科&term=1") == ["上課甲", "主任丁"]  # 主任沒課也列出；護理乙只在護理科有課
    assert _names(fac, "dept=資訊管理科") == ["上課甲", "主任丁", "沒課丙", "護理乙"]


def test_badge_flags_and_exempt_reason(fac):
    data = {t["name"]: t for t in fac.get("/api/faculty?dept=資訊管理科").get_json()["data"]}
    assert data["上課甲"]["term_has_classes"] is True
    assert data["沒課丙"]["term_has_classes"] is False and data["沒課丙"]["term_exempt"] == ""
    assert data["主任丁"]["term_exempt"] == "主任"


def test_real_project_advisor_and_homeroom_are_exempt(fac, monkeypatch):
    import faculty
    import im_projects
    monkeypatch.setattr(im_projects, "_teams", lambda: [{"advisor": "沒課丙", "advisor_status": "已確認"}])
    assert "沒課丙" in _names(fac, "dept=資訊管理科&term=1")
    monkeypatch.setattr(im_projects, "_teams", lambda: [])
    monkeypatch.setattr(faculty.deps, "fetch_db_rows",
                        lambda sql, *a, **k: [{"full_name": "護理乙 老師"}] if "advised_class" in sql else [], raising=False)
    assert _names(fac, "dept=資訊管理科&term=1") == ["上課甲", "主任丁", "護理乙"]


def test_semester_follows_timetable_file():
    import timetable
    import faculty
    names, sem = faculty.term_teachers("資訊管理科")
    assert sem == timetable.semester()
    assert "秦宥林" not in names and "彭賓鈺" in names


def test_page_has_default_checked_term_checkbox():
    js = (ROOT / "static/js/faculty.js").read_text(encoding="utf-8")
    assert "termOnly: true" in js and "只看本學期有課" in js and "本學期無課" in js
    assert "params.set('term', '1')" in js
