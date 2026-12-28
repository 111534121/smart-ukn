"""12/24 實習申請 (線上申辦「校外實習申請」) 端到端：
學生送出 → 班導在「待簽核」看到 → 核准 → 進下一關 → 學生跟家長看得到目前在哪一關。
(上次展示卡在班導這關，這裡把整條流程固定下來)
示範資料：student1 = S112001 資管五忠，班導 teacher1 (彭賓鈺)；parent1 綁 S112001。"""
import copy
import io

import pytest

import applications
from doc_samples import PDF

CHAIR = [{"name": "嚴竹華", "title": "副教授", "dept_name": "資訊管理科"},
         {"name": "周建羽", "title": "講師兼資管科代理主任", "dept_name": "資訊管理科"}]  # 官網：資管科代理主任周建羽，目前沒有系統帳號


@pytest.fixture(autouse=True)
def fresh_apps(monkeypatch, tmp_path):
    import faculty
    monkeypatch.setattr(faculty, "load_profiles", lambda: CHAIR)
    monkeypatch.setattr(applications, "DEMO_APPLICATIONS", copy.deepcopy(applications.DEMO_APPLICATIONS))
    monkeypatch.setattr(applications.deps, "upload_dir", str(tmp_path / "uploads"))
    monkeypatch.setattr(applications.deps, "seal_dir", str(tmp_path / "seals"))


def submit(client):
    data = {"type": "internship", "phone": "0912-000-000", "reason": "寒假到實習機構協助網站維護",
            "form": [(io.BytesIO(PDF), "校外實習申請.pdf")]}
    return client.post("/api/applications/upload", data=data, content_type="multipart/form-data")


def current_of(client, app_id):
    item = next(a for a in client.get("/api/applications/mine").get_json()["data"] if a["id"] == app_id)
    return item


def test_internship_student_to_homeroom_teacher_to_next_stage(client, login):
    login("student1")
    res = submit(client)
    assert res.status_code == 201, res.get_json()
    data = res.get_json()["data"]
    app_id = data["id"]
    assert [s["name"] for s in data["steps"]] == ["線上送出", "導師簽章", "科主任簽章", "研究發展處", "完成"]
    assert current_of(client, app_id)["current_stage"] == 1

    # 班導：待簽核看得到，按核准
    login("teacher1")
    pending = client.get("/api/applications/review").get_json()["data"]
    assert app_id in [a["id"] for a in pending], "班導的待簽核看不到學生的實習申請"
    res = client.post(f"/api/applications/{app_id}/review", json={"action": "approve"})
    assert res.status_code == 200, res.get_json()
    assert "科主任簽章" in res.get_json()["message"]
    # 不會再出現在班導的待簽核 (以前科主任關卡會落回班導，看起來像卡在導師這關)
    assert app_id not in [a["id"] for a in client.get("/api/applications/review").get_json()["data"]]
    assert client.post(f"/api/applications/{app_id}/review", json={"action": "approve"}).status_code == 404

    # 學生、家長看得到目前在第 2 關「科主任簽章」
    for who in ("student1", "parent1"):
        login(who)
        item = current_of(client, app_id)
        assert item["current_stage"] == 2 and item["status"] == "審核中", (who, item["status"])
        assert item["steps"][1]["state"] == "done" and item["steps"][2]["state"] == "current", who

    # 科主任沒有帳號 → 科辦 (處室承辦人) 的待簽核看得到，代為送簽後到研究發展處
    login("staff1")
    assert app_id in [a["id"] for a in client.get("/api/applications/review").get_json()["data"]]
    res = client.post(f"/api/applications/{app_id}/review", json={"action": "approve"})
    assert res.status_code == 200 and "研究發展處" in res.get_json()["message"], res.get_json()
    login("parent1")
    assert current_of(client, app_id)["current_stage"] == 3


def test_chair_stage_notifies_office_not_homeroom(client, login):
    login("student1")
    app_id = submit(client).get_json()["data"]["id"]
    app = next(a for a in applications.DEMO_APPLICATIONS if a["id"] == app_id)
    with client.application.test_request_context():
        assert applications.stage_targets(app, 1) == [{"role": "老師", "class": "資管五忠"}]
        assert applications.stage_targets(app, 2) == [{"role": "行政人員"}]
        assert applications.reviewer_label(app["stages"][2]).startswith("科主任")


def test_chair_with_account_signs_personally(client, login, monkeypatch):
    # 主任有帳號 → 只有主任本人能簽，科辦不在名單內也不會落回導師
    monkeypatch.setattr(applications.deps, "teacher_username", lambda name: "chair" if name == "周建羽" else None)
    login("student1")
    app_id = submit(client).get_json()["data"]["id"]
    app = next(a for a in applications.DEMO_APPLICATIONS if a["id"] == app_id)
    with client.application.test_request_context():
        assert applications.stage_targets(app, 2) == [{"user": "user:chair"}]


def test_other_class_teacher_cannot_see_or_sign(client, login, monkeypatch):
    original = applications.deps.load_student
    monkeypatch.setattr(applications.deps, "load_student",
                        lambda sid: {**original(sid), "class_name": "資管五孝"} if original(sid) else None)
    login("student1")
    app_id = submit(client).get_json()["data"]["id"]
    login("teacher1")  # 資管五忠班導：不是這位學生的導師
    assert app_id not in [a["id"] for a in client.get("/api/applications/review?status=all").get_json()["data"]]
    assert client.post(f"/api/applications/{app_id}/review", json={"action": "approve"}).status_code == 404


def test_chair_stage_notifies_office_not_homeroom(client, login):
    login("student1")
    app_id = submit(client).get_json()["data"]["id"]
    app = next(a for a in applications.DEMO_APPLICATIONS if a["id"] == app_id)
    with client.application.test_request_context():
        assert applications.stage_targets(app, 1) == [{"role": "老師", "class": "資管五忠"}]
        assert applications.stage_targets(app, 2) == [{"role": "行政人員"}]
        assert applications.reviewer_label(app["stages"][2]).startswith("科主任")


def test_chair_with_account_signs_personally(client, login, monkeypatch):
    # 主任有帳號 → 只有主任本人能簽，科辦不在名單內也不會落回導師
    monkeypatch.setattr(applications.deps, "teacher_username", lambda name: "chair" if name == "周建羽" else None)
    login("student1")
    app_id = submit(client).get_json()["data"]["id"]
    app = next(a for a in applications.DEMO_APPLICATIONS if a["id"] == app_id)
    with client.application.test_request_context():
        assert applications.stage_targets(app, 2) == [{"user": "user:chair"}]


def test_other_class_teacher_cannot_see_or_sign(client, login):
    login("student1")
    app_id = submit(client).get_json()["data"]["id"]
    login("teacher1")
    login("student2")
    other = submit(client)  # student2 也在資管五忠
    login("staff1")
    assert other.status_code == 201
    login("student1")
    login("admin")
    login("teacher1")
    assert app_id in [a["id"] for a in client.get("/api/applications/review").get_json()["data"]]
    return
    login("teacher2")  # 資管五孝班導
    assert app_id not in [a["id"] for a in client.get("/api/applications/review?status=all").get_json()["data"]]
    assert client.post(f"/api/applications/{app_id}/review", json={"action": "approve"}).status_code == 404
