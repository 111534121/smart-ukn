# -*- coding: utf-8 -*-
"""畢業缺課檢核 (curriculum/audit.py)：補修標記測試"""
from curriculum.audit import audit

CURRICULUM = {
    "title": "測試用修業科目表",
    "source_url": None,
    "total_credits": 10,
    "required_credits": 10,
    "elective_credits": 0,
    "required": [
        {"category": "一般科目必修", "name": "英文", "credits": 8, "term": "111-1", "aliases": [], "contains": ["英文"]},
    ],
    "electives": [],
    "cross_dept_elective_cap": 0,
}


def test_retake_flag_passes_through_to_matched():
    """同一門課早一學期被當、晚一學期才過，算補修；沒有被當過的正常修課不算"""
    passed = [
        {"course_name": "一年英文", "credits": 2, "semester": "111-1", "is_retake": False},
        {"course_name": "一年英文", "credits": 2, "semester": "114-1", "is_retake": True},  # 之前當過，這次補修才過
        {"course_name": "二年英文", "credits": 2, "semester": "112-1", "is_retake": False},
    ]
    result = audit(CURRICULUM, passed, [], "115-1")
    matched = result["requirements"][0]["matched"]
    by_semester = {m["semester"]: m["is_retake"] for m in matched}
    assert by_semester == {"111-1": False, "114-1": True, "112-1": False}


def test_matched_without_is_retake_defaults_to_false():
    """沒帶 is_retake 欄位時 (例如舊呼叫方式) 預設不是補修，不會噴錯"""
    passed = [{"course_name": "一年英文", "credits": 2, "semester": "111-1"}]
    result = audit(CURRICULUM, passed, [], "115-1")
    assert result["requirements"][0]["matched"][0]["is_retake"] is False


def test_graduation_audit_api_flags_real_retake(client, monkeypatch):
    """整合測試：/api/student/graduation-audit 真的用學生的歷年成績算出補修 (CS_111.json 有真的課程表可對)"""
    import app as app_module
    student_id = "S111999"
    monkeypatch.setattr(app_module, "DEMO_STUDENTS", app_module.DEMO_STUDENTS + [{
        "student_id": student_id, "full_name": "測試用學生", "dept_id": "CS", "dept_name": "資訊管理科（五專）",
        "admission_year": 111, "class_name": "資管五忠", "parent_phone": "",
    }])
    monkeypatch.setattr(app_module, "DEMO_STUDENT_CREDITS", app_module.DEMO_STUDENT_CREDITS + [
        {"credit_id": 9001, "student_id": student_id, "course_id": "EN101", "semester": "111-1", "score": 45.0, "is_passed": 0},  # 第一次被當
        {"credit_id": 9002, "student_id": student_id, "course_id": "EN101", "semester": "114-1", "score": 70.0, "is_passed": 1},  # 補修才過
        {"credit_id": 9003, "student_id": student_id, "course_id": "EN102", "semester": "112-1", "score": 80.0, "is_passed": 1},  # 一次就過，不是補修
    ])
    with client.session_transaction() as s:
        s["role"], s["student_id"] = "學生", student_id

    data = client.get("/api/student/graduation-audit").get_json()
    assert data["available"] is True
    english = next(r for r in data["requirements"] if r["name"] == "英文")
    by_semester = {m["semester"]: m["is_retake"] for m in english["matched"]}
    # 111-1 是被當掉的那次，不算「通過的修課紀錄」不會出現在 matched 裡；114-1 補修通過才算一筆
    assert by_semester == {"114-1": True, "112-1": False}
