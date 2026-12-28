"""12/24 老師關卡只有老師本人能簽：
- 導師關卡只有該生班導本人能簽，科辦 / 處室承辦人 (staff1 等) 對導師關卡核准 → 403
- 任課老師、指導老師關卡一樣只有本人 (沒帳號時落到班導) 能簽，處室不能代簽
- 科辦代簽只限一種情況：科主任關卡且主任沒有系統帳號 → 班導簽完才輪到科辦代簽
示範資料：student1 = S112001 資管五忠，班導 teacher1 (彭賓鈺)；資管科代理主任周建羽目前沒有系統帳號。"""
import copy
import io

import pytest

import applications
from doc_samples import PDF

CHAIR = [{"name": "周建羽", "title": "講師兼資管科代理主任", "dept_name": "資訊管理科"}]


@pytest.fixture(autouse=True)
def fresh_apps(monkeypatch, tmp_path):
    import faculty
    monkeypatch.setattr(faculty, "load_profiles", lambda: CHAIR)
    monkeypatch.setattr(applications, "DEMO_APPLICATIONS", copy.deepcopy(applications.DEMO_APPLICATIONS))
    monkeypatch.setattr(applications.deps, "upload_dir", str(tmp_path / "uploads"))
    monkeypatch.setattr(applications.deps, "seal_dir", str(tmp_path / "seals"))


def submit_internship(client):
    data = {"type": "transfer", "phone": "0912-000-000", "reason": "寒假實習",  # 12/28 校外實習不經導師，改用轉科
            "form": [(io.BytesIO(PDF), "校外實習申請.pdf")]}
    res = client.post("/api/applications/upload", data=data, content_type="multipart/form-data")
    assert res.status_code == 201, res.get_json()
    return res.get_json()["data"]["id"]


def stage_of(app_id):
    return next(a for a in applications.DEMO_APPLICATIONS if a["id"] == app_id)["current_stage"]


def pending_ids(client):
    return [a["id"] for a in client.get("/api/applications/review").get_json()["data"]]


def test_office_cannot_sign_homeroom_stage_then_signs_chair_stage(client, login):
    login("student1")
    app_id = submit_internship(client)
    assert stage_of(app_id) == 1  # 導師簽章

    # 科辦 / 處室 / 管理員都不能代簽導師關卡，也不會出現在他們的待簽核
    for who in ("staff1", "admin"):
        login(who)
        assert app_id not in pending_ids(client)
        for action in ("approve", "reject"):
            res = client.post(f"/api/applications/{app_id}/review", json={"action": action, "note": "代簽"})
            assert res.status_code == 403, (who, action, res.get_json())
        assert stage_of(app_id) == 1

    # 班導本人簽
    login("teacher1")
    res = client.post(f"/api/applications/{app_id}/review", json={"action": "approve"})
    assert res.status_code == 200, res.get_json()
    assert stage_of(app_id) == 2  # 科主任簽章

    # 科主任沒有帳號 → 才輪到科辦代簽
    login("staff1")
    assert app_id in pending_ids(client)
    res = client.post(f"/api/applications/{app_id}/review", json={"action": "approve"})
    assert res.status_code == 200, res.get_json()
    assert stage_of(app_id) == 3  # 註冊組


def test_office_cannot_sign_course_teacher_stage(client, login):
    """停修單第 1 關「任課教師簽核」：任課老師沒帳號時落到班導，處室一樣不能代簽"""
    login("student1")
    fields = {"phone": "0912-000-000", "semester": "115-1", "course_code": "CS201", "course_name": "資料結構",
              "credits": "3", "teacher": "林老師", "reason": "跟不上進度"}
    res = client.post("/api/applications", json={"item_id": 1, "fields": fields})
    if res.status_code == 409:  # student1 示範資料已有一張停修單審核中，改用那一張
        app_id = next(a["id"] for a in applications.DEMO_APPLICATIONS
                      if a["student_id"] == "S112001" and a["item_id"] == 1 and a["status"] == "審核中")
    else:
        assert res.status_code == 201, res.get_json()
        app_id = res.get_json()["data"]["id"]
    app = next(a for a in applications.DEMO_APPLICATIONS if a["id"] == app_id)
    assert app["stages"][app["current_stage"]]["role"] == "老師"

    login("staff1")
    assert client.post(f"/api/applications/{app_id}/review", json={"action": "approve"}).status_code == 403
    login("teacher1")
    assert client.post(f"/api/applications/{app_id}/review", json={"action": "approve"}).status_code == 200


def test_staff_still_signs_own_office_stage():
    """處室關卡 (非老師關卡) 照舊由處室簽：只擋老師關卡"""
    app = {"stages": [{"name": "線上送出", "role": "學生"}, {"name": "研究發展處", "role": "行政人員"}],
           "current_stage": 1, "status": "審核中", "fields": {}, "student_id": "S112001"}
    from flask import Flask
    flask_app = Flask(__name__)
    flask_app.secret_key = "test"
    with flask_app.test_request_context():
        from flask import session
        session.update({"role": "行政人員", "office": ""})
        assert applications.can_review(app)
        app["stages"][1] = {"name": "導師簽章", "role": "老師"}
        assert not applications.can_review(app)


def test_line_reply_says_office_signs_for_chair(client, login):
    """LINE「我的申請」：導師關卡寫「等班導簽核」；到科主任關卡 (主任沒帳號) 寫「等科主任簽核，由科辦代為送簽」"""
    from campus import line_bot
    login("student1")
    app_id = submit_internship(client)

    def line_text():
        mine = client.get("/api/applications/mine").get_json()
        apps = {"data": [a for a in mine["data"] if a["id"] == app_id]}
        return "\n".join(line_bot.collect_applications(lambda p: apps if p == "/api/applications/mine" else {}, "學生"))
    assert "第 2/5 關：導師簽章（等班導簽核）" in line_text()

    login("teacher1")
    assert client.post(f"/api/applications/{app_id}/review", json={"action": "approve"}).status_code == 200
    login("student1")
    assert "第 3/5 關：科主任簽章（等科主任簽核，由科辦代為送簽）" in line_text()
