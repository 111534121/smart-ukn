"""12/17 老師意見：獎學金依登入者篩選 —— 用基本資料和成績列出他能申請的；
點下去連到學校申請處 (線上系統)，紙本申請就列辦理程序 (哪裡拿表、準備什麼、送到哪、截止日)"""
import copy

import pytest

import app as app_module
from app import scholarship_apply_info


@pytest.fixture(autouse=True)
def profiles(monkeypatch):
    p = copy.deepcopy(app_module.DEMO_SCHOLARSHIP_PROFILES)
    monkeypatch.setattr(app_module, "DEMO_SCHOLARSHIP_PROFILES", p)
    return p


def test_online_scholarship_links_to_school_system():
    a = scholarship_apply_info({"apply_url": "https://ec2.ukn.edu.tw/WebRemit/login.aspx", "deadline": "2027-03-08"})  # 固定日期：截止日只是顯示文字
    assert a["mode"] == "線上" and a["url"].startswith("https://ec2.ukn.edu.tw")
    assert a["label"] == "學雜費減免暨弱勢助學金申請系統"
    assert any("2027-03-08" in s for s in a["steps"])  # 固定日期：截止日只是顯示文字


def test_paper_scholarship_lists_procedure_and_office():
    a = scholarship_apply_info({"apply_url": None, "announcement_url": "https://sa.ukn.edu.tw/x", "deadline": "2027-03-25"},  # 固定日期：截止日只是顯示文字
                               ["成績單", "申請表"])
    assert a["mode"] == "紙本"
    text = " ".join(a["steps"])
    assert "下載申請表" in text and "成績單、申請表" in text and "2027-03-25" in text and "學務處課外活動組" in text  # 固定日期：截止日只是顯示文字
    assert a["location"] and a["phone"]
    # 資管科限定的獎學金送到資管科辦公室
    im = scholarship_apply_info({"departments": "CS", "deadline": "2027-03-15"})  # 固定日期：截止日只是顯示文字
    assert im["office"] == "資管科科助" and "3 樓" in im["location"] and "C2100" not in im["location"] and im["phone"].endswith("分機 283")  # 12/24 官網首頁聯絡人：科助分機 283，不再標待核對


def test_match_lists_only_what_student_can_apply_with_channel(client, login):
    login("student1")
    d = client.get("/api/scholarships/match?date=2026-10-01").get_json()
    assert all(r["status"] == "確定符合" and not r["self_checks"] for r in d["eligible"])
    assert all(r["status"] == "要確認" and r["self_checks"] and not r["missing"] for r in d["confirm"])
    assert all(r["status"] == "不符合" and r["near"] for r in d["partial"])
    assert all(r["status"] == "不符合" and r["missing"] for r in d["ineligible"])  # 不符合的另外列，看得到原因
    for r in d["eligible"] + d["confirm"] + d["partial"] + d["ineligible"]:
        assert r["apply"]["mode"] in ("線上", "紙本", "本系統")  # 12/24：本系統線上送件 (示範獎學金)
        if r["apply"]["mode"] == "線上":
            assert r["apply"]["url"].startswith("https://")
        else:
            assert len(r["apply"]["steps"]) >= 3


def test_filter_follows_student_data(client, login, profiles):
    """同一位學生：身分別變了，能申請的清單就跟著變 (康寧關懷助學金限低收／中低收；12/27 清寒助學金改照學校條件，不看身分別)"""
    login("student1")
    profiles["S112001"]["identity_type"] = ""
    before = {r["id"]: r for r in client.get("/api/scholarships/match?date=2026-10-01").get_json()["confirm"]}
    profiles["S112001"]["identity_type"] = "低收入戶"
    profiles["S112001"]["conduct_score"] = 90
    after = {r["id"]: r for r in client.get("/api/scholarships/match?date=2026-10-01").get_json()["eligible"]}
    # 12/24：沒登記身分別 → 系統查不到，請自己勾選 (列在要確認，送件要勾選確認)；登記了 → 系統判斷符合
    assert 11 in before and before[11]["self_checks"] and after[11]["self_checks"] == []
    profiles["S112001"]["identity_type"] = "原住民"  # 登記了但不是低收／中低收 → 系統判斷不符合
    no = {r["id"] for r in client.get("/api/scholarships/match?date=2026-10-01").get_json()["ineligible"]}
    assert 11 in no


def test_other_students_data_not_visible(client, login):
    login("student1")
    assert client.get("/api/scholarships/match?date=2026-10-01").get_json()["student"]["student_id"] == "S112001"
    login("teacher1")
    assert client.get("/api/scholarships/match").status_code == 403
    assert client.get("/api/scholarships/match?date=bad").status_code in (400, 403)
