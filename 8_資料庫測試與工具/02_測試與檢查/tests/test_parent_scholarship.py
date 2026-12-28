"""獎助學金資格比對 (/api/scholarships/match)：家長可查看子女的比對結果，但個人條件只顯示符合／不符合，
不洩漏成績等具體數值；家長也不能代為操作申請、也只能看到自己綁定的子女。"""
import re
import copy
import pytest
import app as app_module


@pytest.fixture(autouse=True)
def fixed_scholarship_profiles(monkeypatch):
    profiles = copy.deepcopy(app_module.DEMO_SCHOLARSHIP_PROFILES)
    profiles['S112001']['gpa'] = 2.8
    monkeypatch.setattr(app_module, 'DEMO_SCHOLARSHIP_PROFILES', profiles)


def test_requires_login(client):
    assert client.get("/api/scholarships/match?date=2026-10-01").status_code == 401


def test_requires_student_or_parent(client, login):
    login("teacher1")
    assert client.get("/api/scholarships/match?date=2026-10-01").status_code == 403


def test_student_sees_full_reasons_and_can_apply(client, login):
    login("student1")
    data = client.get("/api/scholarships/match?date=2026-10-01").get_json()
    assert data["can_apply"] is True
    assert data["student"]["student_id"] == "S112001"
    book_award = next(r for r in data["partial"] + data["ineligible"] if r["id"] == 1)
    # 學生自己看得到具體原因 (12/27 學業成績優良照官網：學年所修科目全部及格)；不比 GPA
    assert any("學年所修科目全部及格，你有" in m and "科不及格" in m for m in book_award["missing"])
    assert "GPA" not in str(book_award)


def test_parent_redacts_personal_criteria_and_cannot_apply(client, login):
    login("parent1")
    data = client.get("/api/scholarships/match?date=2026-10-01").get_json()
    # 家長只能看到自己綁定的子女，不能操作申請
    assert data["student"]["student_id"] == "S112001"
    assert data["can_apply"] is False

    book_award = next(r for r in data["partial"] + data["ineligible"] if r["id"] == 1)
    for reason in book_award["missing"]:
        # 個人條件 (學業平均、操行、前學期成績) 不得外洩具體數值給家長
        assert "你目前" not in reason and not re.search(r"\d", reason)
        assert reason.endswith("：不符合")


def test_parent_and_student_see_same_set_of_eligible_scholarships(client, login):
    """符合/不符合的判定結果本身對家長和學生應該一致，只有「原因文字」詳細程度不同"""
    login("student1")
    student_data = client.get("/api/scholarships/match?date=2026-10-01").get_json()
    login("parent1")
    parent_data = client.get("/api/scholarships/match?date=2026-10-01").get_json()

    # 12/24：要看身分別的獎學金家長另外列 (身分別只有學生本人看得到)，其他的判定結果一致
    hidden = {r["id"] for r in parent_data["identity_hidden"]}
    assert hidden and all("身分" not in str(r) for r in parent_data["identity_hidden"])
    assert {r["id"] for r in student_data["eligible"]} - hidden == {r["id"] for r in parent_data["eligible"]}
    assert {r["id"] for r in student_data["ineligible"]} - hidden == {r["id"] for r in parent_data["ineligible"]}
    assert not any(c["item"] == "身分別" for r in parent_data["eligible"] + parent_data["ineligible"] for c in r["checks"])
