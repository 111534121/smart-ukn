"""12/28：通知鈴鐺分類細一點 (專題、實習、請假…)；送出實習志願、專題送件自己也收得到「已送出」，不會掉到「其他」"""
import io

import pytest

import interaction
from doc_samples import PDF



def _resume(client):
    """12/29 起沒上傳履歷不能送出實習志願：送出前先上傳"""
    import io
    from doc_samples import PDF
    r = client.post("/api/internship/resume", data={"file": (io.BytesIO(PDF), "履歷.pdf")}, content_type="multipart/form-data")
    assert r.status_code == 200, r.get_json()

@pytest.fixture(autouse=True)
def clean(monkeypatch, tmp_path):
    import im_projects
    from campus.common import store
    monkeypatch.setenv("CAMPUS_DEMO_DATA", "0")
    monkeypatch.setattr(im_projects.deps, "upload_dir", str(tmp_path / "proj"))
    keys = ("im_internship", "im_project_teams", "im_project_demo_seeded", "notify_inbox")
    with store.lock:
        saved = {k: store.data.pop(k, None) for k in keys}
    yield
    with store.lock:
        for k, v in saved.items():
            store.data.pop(k, None)
            if v is not None:
                store.data[k] = v


def test_types_and_classify():
    for t in ("project", "internship", "leave", "attendance", "scholarship", "meeting", "class_meeting"):
        assert t in interaction.TYPES
    c = interaction.classify
    assert c("application", "專題題目初審待審：A 組", "project:3") == "project"
    assert c("announcement", "專題期中審查結果公告", "project-results:midterm") == "project"
    assert c("application", "新申請待審：資訊管理科 實習週記", "application:9") == "internship"
    assert c("internship", "李同學 送出實習志願", "internship:S1") == "internship"
    assert c("application", "假單已核准", "") == "leave"
    assert c("application", "已送出：停車證申請", "application:2") == "application"
    assert c("class_meeting", "班會紀錄待核閱") == "class_meeting"
    assert c("nonsense", "x") == "other"


def _types(client):
    return {n["title"]: n["type"] for n in client.get("/api/notifications").get_json()["data"]}


def test_internship_submit_notifies_student_staff_and_homeroom_as_internship(client, login):
    login("student1")
    assert client.put("/api/internship/choices", json={"choices": ["IM01"]}).status_code == 200
    _resume(client)
    assert client.post("/api/internship/submit").status_code == 200
    assert _types(client).get("已送出實習志願") == "internship"
    login("teacher1")
    assert any("已繳交實習志願" in t and v == "internship" for t, v in _types(client).items())
    login("staff1")
    assert any("送出實習志願" in t and v == "internship" for t, v in _types(client).items())


def test_project_stage_submit_confirms_to_members_as_project(client, login):
    login("student1")
    tid = client.post("/api/projects/teams", json={"name": "分類測試組", "members": ["S112002"], "advisor": "彭賓鈺"}).get_json()["data"]["id"]
    assert all(v == "project" for t, v in _types(client).items() if "分類測試組" in t)
    login("teacher1")
    assert client.post(f"/api/projects/teams/{tid}/advisor-decision", json={"action": "accept"}).status_code == 200
    login("student1")
    r = client.post(f"/api/projects/teams/{tid}/stages/proposal/submit",
                    data={"topic": "分類測試題目", "form": (io.BytesIO(PDF), "p.pdf")}, content_type="multipart/form-data")
    assert r.status_code == 200, r.get_json()
    t = _types(client)
    assert t.get("已送出專題題目初審：分類測試組") == "project"
    assert t.get("指導老師已確認：分類測試組") == "project"
    login("student2")  # 組員也收到
    assert _types(client).get("已送出專題題目初審：分類測試組") == "project"
