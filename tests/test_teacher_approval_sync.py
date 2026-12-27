# -*- coding: utf-8 -*-
"""驗證老師端、學生端、行政人員／科助端所有線上申請與簽核流程的即時連動與狀態同步。"""
import copy
import io
from datetime import date, timedelta

import pytest

import applications
import im_projects
from campus.common import store

PDF = b"%PDF-1.4\n% sync-test\n"


@pytest.fixture(autouse=True)
def clean_state(monkeypatch, tmp_path):
    monkeypatch.setenv("CAMPUS_DEMO_DATA", "0")
    monkeypatch.setattr(applications, "DEMO_APPLICATIONS", copy.deepcopy(applications.DEMO_APPLICATIONS))
    monkeypatch.setattr(applications.deps, "upload_dir", str(tmp_path / "app_uploads"))
    monkeypatch.setattr(applications.deps, "seal_dir", str(tmp_path / "seals"))
    monkeypatch.setattr(im_projects.deps, "upload_dir", str(tmp_path / "proj_uploads"))
    with store.lock:
        for key in ("im_project_teams", "im_project_demo_seeded", "im_project_announcements", "im_internship", "notify_inbox"):
            store.data.pop(key, None)
    yield
    with store.lock:
        for key in ("im_project_teams", "im_project_demo_seeded", "im_project_announcements", "im_internship", "notify_inbox"):
            store.data.pop(key, None)


def _alerts(client, login, user, pw=None):
    if pw:
        login(user, pw)
    else:
        login(user)
    res = client.get("/api/staff/alerts")
    assert res.status_code == 200, res.get_json()
    return res.get_json()["data"]


def test_online_application_syncs_between_student_teacher_and_staff_alerts(client, login):
    # 學生送出停修申請 (任課教師 -> 導師 -> 科主任 -> 課務組)
    login("student2")
    r = client.post("/api/applications", json={
        "item_id": 1,
        "fields": {
            "phone": "0912-111-222", "semester": "115-1", "course_code": "CS201",
            "course_name": "資料結構", "credits": "3", "teacher": "未建帳老師", "reason": "學習進度調整",
        },
    })
    assert r.status_code == 201, r.get_json()
    app_id = r.get_json()["data"]["id"]

    # 老師待辦鈴鐺與工作台立刻看得到
    teacher_alerts = _alerts(client, login, "teacher1")
    hit = [a for a in teacher_alerts if a["key"] == f"app-{app_id}"]
    assert hit and hit[0]["type"] == "線上申辦" and hit[0]["goto"] == "tab-home"

    # 老師簽完任課教師 (沒帳號 → 導師簽)、導師 -> 科主任關卡 (主任沒帳號 → 科辦代為送簽)
    for _ in range(2):
        assert client.post(f"/api/applications/{app_id}/review", json={"action": "approve"}).status_code == 200

    # 老師端待辦立刻消失；行政人員端待辦立刻出現
    assert all(a["key"] != f"app-{app_id}" for a in _alerts(client, login, "teacher1"))
    assert any(a["key"] == f"app-{app_id}" for a in _alerts(client, login, "staff1"))
    assert client.post(f"/api/applications/{app_id}/review", json={"action": "approve"}).status_code == 200  # 科主任 (科辦代簽)
    assert any(a["key"] == f"app-{app_id}" for a in _alerts(client, login, "staff1"))  # 下一關課務組

    # 行政人員簽完最後一關 -> 行政待辦消失，學生端看到「已完成」
    assert client.post(f"/api/applications/{app_id}/review", json={"action": "approve"}).status_code == 200
    assert all(a["key"] != f"app-{app_id}" for a in _alerts(client, login, "staff1"))

    login("student2")
    mine = client.get("/api/applications/mine").get_json()["data"]
    app = next(a for a in mine if a["id"] == app_id)
    assert app["status"] == "已完成" and app["progress_percent"] == 100


def test_project_advisor_stage_routes_to_named_advisor_across_classes(client, login, monkeypatch):
    # S112004 (資管五孝) 不是 teacher1 (資管五忠) 的導師班學生，但指定彭賓鈺為指導老師
    fake_item = {
        "item_id": 901, "category_id": 1, "category_name": "資訊管理科",
        "business_name": "資訊管理科 專題審查意見回覆表",
        "form_download_url": "/forms/im_project_review_reply",
        "required_docs": "", "steps": ["送出", "審核"],
    }
    orig_load = applications.deps.load_checklists
    monkeypatch.setattr(applications.deps, "load_checklists", lambda: list(orig_load()) + [fake_item])

    login("S112004")
    r = client.post("/api/applications", json={
        "item_id": 901,
        "fields": {
            "phone": "0912-333-444", "project": "智慧校園助手", "group": "資訊軟體開發組",
            "members": "資管五孝 S112004 陳冠宇", "advisor": "彭賓鈺 老師",
            "comments": "補上測試結果", "changes": "已補上完整測試與系統架構圖說明。",
        },
    })
    assert r.status_code == 201, r.get_json()
    app_id = r.get_json()["data"]["id"]

    # 彭賓鈺老師雖非該生班導，仍須看得到並可簽核「指導老師確認」
    teacher_alerts = _alerts(client, login, "teacher1")
    assert any(a["key"] == f"app-{app_id}" for a in teacher_alerts)
    pending = client.get("/api/applications/review?status=pending").get_json()["data"]
    assert any(a["id"] == app_id and a["can_review"] for a in pending)

    res = client.post(f"/api/applications/{app_id}/review", json={"action": "approve", "note": "確認已修正"})
    assert res.status_code == 200
    assert all(a["key"] != f"app-{app_id}" for a in _alerts(client, login, "teacher1"))

    # 下一關「專題召集人評審結果」同步到行政人員端
    assert any(a["key"] == f"app-{app_id}" for a in _alerts(client, login, "staff1"))


def test_project_review_and_internship_sync_with_teacher_alerts_and_assistant_role(client, login):
    # 建立「科助」身分帳號，確認科助能看專題總覽、實習彙整並收到互動通知
    login("admin", "123456")
    r_user = client.post("/api/admin/users", json={
        "username": "im_assistant_sync",
        "password": "Pass12345",
        "full_name": "資管科助測試",
        "role": "科助",
        "office": "資訊管理科（五專）",
        "permissions": "查看,建立,修改,審核",
    })
    assert r_user.status_code == 201, r_user.get_json()

    # 1. 專題：學生建立分組 -> 老師待辦出現 -> 同意後消失 -> 送初審 -> 老師待辦出現 -> 通過後消失且科助同步看到
    login("student1")
    r_team = client.post("/api/projects/teams", json={"name": "同步驗證組", "members": ["S112002"], "advisor": "彭賓鈺"})
    assert r_team.status_code == 201, r_team.get_json()
    tid = r_team.get_json()["data"]["id"]

    t_alerts = _alerts(client, login, "teacher1")
    assert any(a["key"] == f"proj-adv-{tid}" and a["type"] == "專題審查" for a in t_alerts)

    assert client.post(f"/api/projects/teams/{tid}/advisor-decision", json={"action": "accept"}).status_code == 200
    assert all(a["key"] != f"proj-adv-{tid}" for a in _alerts(client, login, "teacher1"))

    login("student1")
    r_sub = client.post(
        f"/api/projects/teams/{tid}/stages/proposal/submit",
        data={"topic": "校園簽核同步平台", "form": (io.BytesIO(PDF), "proposal.pdf")},
        content_type="multipart/form-data",
    )
    assert r_sub.status_code == 200, r_sub.get_json()
    assert any(a["key"] == f"proj-stage-{tid}-proposal" for a in _alerts(client, login, "teacher1"))

    assert client.post(f"/api/projects/teams/{tid}/stages/proposal/review", json={"action": "approve", "comment": "通過"}).status_code == 200
    assert all(a["key"] != f"proj-stage-{tid}-proposal" for a in _alerts(client, login, "teacher1"))

    # 科助帳號可看專題總覽且狀態同步為已通過
    login("im_assistant_sync", "Pass12345")
    adv = client.get("/api/projects/advising")
    assert adv.status_code == 200, adv.get_json()
    team = next(t for t in adv.get_json()["data"]["teams"] if t["id"] == tid)
    assert team["stages"][0]["status"] == "已通過"

    # 2. 實習志願：學生送出 -> 導師待辦出現 -> 導師同意 -> 導師待辦消失、科助彙整與通知同步收到
    login("student1")
    assert client.put("/api/internship/choices", json={"choices": ["IM01", "IM02"]}).status_code == 200
    assert client.post("/api/internship/submit").status_code == 200

    t_alerts = _alerts(client, login, "teacher1")
    assert any(a["key"] == "intern-S112001" and a["type"] == "實習志願" for a in t_alerts)

    assert client.post("/api/internship/review/S112001", json={"decision": "approve", "comment": "同意"}).status_code == 200
    assert all(a["key"] != "intern-S112001" for a in _alerts(client, login, "teacher1"))

    login("im_assistant_sync", "Pass12345")
    summary = client.get("/api/internship/summary")
    assert summary.status_code == 200, summary.get_json()
    assert any(s["student_id"] == "S112001" for s in summary.get_json()["data"]["students"])

    overview = client.get("/api/internship/overview")
    assert overview.status_code == 200
    ov_row = next(s for s in overview.get_json()["data"]["students"] if s["student_id"] == "S112001")
    assert ov_row["status"] == "已送科助"

    notifs = client.get("/api/notifications").get_json()["data"]
    assert any("實習志願已由導師同意" in n["title"] for n in notifs)


def test_multiday_leave_disappears_from_teacher_alerts_after_stage1(client, login):
    from school_days import leave_range
    start, end = leave_range(5, 3)  # 4 天 -> 導師 + 生輔組多關審核；開始日挑上課日 (Issue #28)
    login("student1")
    r = client.post("/api/student/leave-requests", json={
        "leave_type": "事假", "start_date": start, "end_date": end, "periods": "1-8", "reason": "多日請假同步測試",
    })
    assert r.status_code == 201, r.get_json()
    leave_id = r.get_json()["data"]["id"]

    # 第 1 關：老師看得到
    assert any(a["key"] == f"leave-{leave_id}" for a in _alerts(client, login, "teacher1"))

    # 老師核准第 1 關 -> 推進到第 2 關，老師待辦立刻消失，行政人員待辦仍有
    r_rev = client.post(f"/api/leave-requests/{leave_id}/review", json={"status": "已核准", "review_note": "導師同意"})
    assert r_rev.status_code == 200, r_rev.get_json()
    assert r_rev.get_json()["data"]["status"] == "待審核"
    assert all(a["key"] != f"leave-{leave_id}" for a in _alerts(client, login, "teacher1"))
    assert any(a["key"] == f"leave-{leave_id}" for a in _alerts(client, login, "staff1"))

    # 行政人員核准 -> 行政待辦消失，學生看到已核准與通知
    assert client.post(f"/api/leave-requests/{leave_id}/review", json={"status": "已核准"}).status_code == 200
    assert all(a["key"] != f"leave-{leave_id}" for a in _alerts(client, login, "staff1"))

    login("student1")
    notifs = client.get("/api/notifications").get_json()["data"]
    assert any("請假審核結果：已核准" in n["title"] for n in notifs)
