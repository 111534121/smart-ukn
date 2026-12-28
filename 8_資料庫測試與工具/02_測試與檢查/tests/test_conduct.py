"""我的操行：計算明細、權限 (學生/家長看本人、導師看導師班、生輔組登錄獎懲)"""
import copy

import pytest

import conduct


@pytest.fixture(autouse=True)
def fresh_conduct(monkeypatch):
    monkeypatch.setattr(conduct, "DEMO_RECORDS", copy.deepcopy(conduct.DEMO_RECORDS))
    monkeypatch.setattr(conduct, "DEMO_EVALUATIONS", copy.deepcopy(conduct.DEMO_EVALUATIONS))
    monkeypatch.setattr(conduct.deps, "current_semester", lambda: "115-1")
    monkeypatch.setattr(conduct, "DEMO_SETTINGS", {})


def semester(data, sem):
    return next(s for s in data["data"] if s["semester"] == sem)


def test_student_sees_breakdown(client, login):
    login("student1")
    data = client.get("/api/conduct/me").get_json()
    last = semester(data, "114-2")
    assert last["score"] == 89 and last["grade"] == "甲"  # 82 + 導師 2 + 嘉獎 2 + 全勤 3 (辦法第 6 條)
    assert last["full_attendance"] is True
    now = semester(data, "115-1")
    points = {b["key"]: b["points"] for b in now["breakdown"]}
    # 嘉獎 1 − 警告 1；示範缺曠 4 節曠課 (−2) + 1 次遲到 (−0.1)
    assert points == {"base": 82, "advisor": 0, "instructor": 0, "merits": 0, "attendance": -2.1}  # 有缺曠 → 沒有全勤加分
    assert now["score"] == 79.9 and now["grade"] == "乙" and now["is_current"]
    assert data["can_record"] is False and data["can_evaluate"] is False


def test_parent_sees_child_but_others_need_student_id(client, login):
    login("parent1")
    assert client.get("/api/conduct/me").get_json()["student"]["student_id"] == "S112001"
    client.post("/api/auth/logout")
    login("teacher1")
    assert client.get("/api/conduct/me").status_code == 403


def test_teacher_evaluates_own_class_only(client, login):
    login("teacher1")  # 資管四忠
    res = client.put("/api/conduct/evaluations/S112001/115-1", json={"advisor_adjust": 3, "comment": "進步很多"})
    assert res.status_code == 200 and semester(res.get_json(), "115-1")["score"] == 82.9
    assert client.put("/api/conduct/evaluations/S112001/115-1", json={"advisor_adjust": 8}).status_code == 400
    assert client.put("/api/conduct/evaluations/S112004/115-1", json={"advisor_adjust": 1}).status_code == 403  # 資管四孝
    assert client.post("/api/conduct/records", json={"student_id": "S112001", "type": "嘉獎", "reason": "x"}).status_code == 403


def test_staff_records_and_deletes_merit(client, login):
    login("staff1")
    res = client.post("/api/conduct/records", json={"student_id": "S112002", "type": "大功", "count": 1,
                                                    "record_date": "2026-10-05", "reason": "見義勇為"})
    assert res.status_code == 201
    now = semester(res.get_json(), "115-1")
    record = next(m for m in now["merits"] if m["type"] == "大功")
    assert record["points"] == 9
    assert client.post("/api/conduct/records", json={"student_id": "S112002", "type": "嘉獎"}).status_code == 400  # 沒寫事由
    res = client.delete(f"/api/conduct/records/{record['id']}")
    assert all(m["type"] != "大功" for m in semester(res.get_json(), "115-1")["merits"])


def rules_with(**changes):
    rules = copy.deepcopy(conduct.DEFAULT_RULES)
    rules.update(changes)
    return rules


def test_settings_staff_only(client, login):
    assert client.get("/api/admin/conduct-settings").status_code == 401
    login("teacher1")
    assert client.get("/api/admin/conduct-settings").status_code == 403
    client.post("/api/auth/logout")
    login("staff1")
    data = client.get("/api/admin/conduct-settings").get_json()
    assert data["rules"]["is_default"] and data["rules"]["pass_score"] == 60


def test_pass_score_change_regrades_and_preview_does_not_save(client, login):
    login("staff1")
    # 本學期王小明 79.9；及格分數改成 80 → 變不及格
    preview = client.post("/api/admin/conduct-settings/preview", json=rules_with(pass_score=80)).get_json()["impact"]
    hit = next(c for c in preview["items"] if c["student_id"] == "S112001" and c["semester"] == "115-1")
    assert hit["before"]["passed"] and not hit["after"]["passed"]
    assert client.get("/api/admin/conduct-settings").get_json()["rules"]["pass_score"] == 60  # 預覽不儲存

    res = client.put("/api/admin/conduct-settings", json=rules_with(pass_score=80, base_score=85)).get_json()
    assert res["rules"]["pass_score"] == 80 and not res["rules"]["is_default"]
    client.post("/api/auth/logout")
    login("student1")
    now = next(s for s in client.get("/api/conduct/me").get_json()["data"] if s["semester"] == "115-1")
    assert now["score"] == 82.9 and now["passed"] is True  # 基本分 85 − 2.1


def test_merit_points_and_grade_validation(client, login):
    login("staff1")
    bad_merit = rules_with(merit_points={**conduct.DEFAULT_RULES["merit_points"], "小過": 3})
    assert "懲處" in client.put("/api/admin/conduct-settings", json=bad_merit).get_json()["message"]
    no_zero = rules_with(grades=[{"min": 60, "label": "及格"}])
    assert client.put("/api/admin/conduct-settings", json=no_zero).status_code == 400
    two_grades = rules_with(grades=[{"min": 0, "label": "不及格"}, {"min": 70, "label": "及格"}])
    res = client.put("/api/admin/conduct-settings", json=two_grades).get_json()
    assert [g["label"] for g in res["rules"]["grades"]] == ["及格", "不及格"]  # 依分數排序
    reset = client.put("/api/admin/conduct-settings", json={"reset": True}).get_json()
    assert reset["rules"]["grades"] == conduct.DEFAULT_RULES["grades"]


# ---------- 依「學生操行成績評定辦法」 ----------
from conduct import DEFAULT_RULES, grade_cap, merit_offset


def test_official_rules_values():
    r = DEFAULT_RULES
    assert r["base_score"] == 82 and r["max_score"] == 99 and r["advisor_range"] == 5 and r["instructor_range"] == 3
    assert r["merit_points"] == {"大功": 9, "小功": 3, "嘉獎": 1, "警告": -1, "小過": -3, "大過": -9}
    assert r["attendance_deduct"] == {"曠課": 0.5, "遲到": 0.1, "早退": 0.1}
    assert r["leave_allowance"]["事假"] == {"free": 24, "per": 0.2} and r["leave_allowance"]["病假"] == {"free": 40, "per": 0.1}


def test_grade_cap_after_offset():
    r = DEFAULT_RULES
    pts = lambda *ps: [{"points": p} for p in ps]
    assert merit_offset(pts(3, -1), r) == 0                       # 小功抵掉警告
    assert grade_cap(merit_offset(pts(-1), r), r)[0] == "甲"       # 仍有申誡 → 不得評優
    assert grade_cap(merit_offset(pts(-3), r), r)[0] == "乙"       # 仍有記過 → 最高乙等
    assert grade_cap(merit_offset(pts(1, -3), r), r)[0] == "甲"    # 嘉獎抵掉 1 分，剩 2 次申誡 → 只是不得評優
    assert grade_cap(merit_offset(pts(-9), r), r)[0] == "丙"       # 大過 → 最高丙等


def test_approved_online_leaves_count_in_conduct(monkeypatch):
    """12/27：操行缺曠扣分讀 student_attendance_records (學校缺曠 + 已核准線上假單)"""
    import app as app_module
    monkeypatch.setattr(conduct.deps, "current_semester", lambda: "115-1")
    monkeypatch.setattr(conduct, "DEMO_SETTINGS", {})
    leave = {"date": "2026-09-30", "course_name": "投資管理", "type": "事假", "hours": 30, "source": "leave_request"}
    monkeypatch.setattr(app_module, "student_attendance_records", lambda sid, leave_rows=None: [leave])
    with app_module.app.test_request_context("/"):
        report = conduct.build_report("S999999")
    cur = next(r for r in report if r["semester"] == "115-1")
    assert cur["attendance"]["leaves"]["事假"]["count"] == 30
    # 事假超過 24 節的 6 節才扣 (每節 0.2)
    assert cur["attendance"]["leaves"]["事假"]["deduct"] == 1.2
    assert cur["full_attendance"] is False
