"""資管科「專題審查申請系統」(展示版) 與實習志願序、履歷上傳 (im_projects)

流程：學生送分組名單 → 指導老師確認 → 題目初審 → 期中審查 → 期末審查；退回走①互動服務的退件原因與留言串。
權限：只有組員看得到自己的組、只有該組指導老師能審、行政人員唯讀；檔案只有組員、指導老師、行政人員下載得到。
"""
import io
import zipfile

import pytest

import im_projects
import interaction

PDF = b"%PDF-1.4\n% test\n"
DOCX = b"PK\x03\x04" + b"\x00" * 40
PNG = b"\x89PNG\r\n\x1a\n" + b"\x00" * 40


def _zip():
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        z.writestr("main.py", "print('hi')")
    return buf.getvalue()


FILES = {
    "proposal": {"form": ("申請單.pdf", PDF)},
    "midterm": {"ppt": ("期中簡報.pdf", PDF), "report": ("期中報告.docx", DOCX)},
    "final": {"report": ("期末報告.pdf", PDF), "ppt": ("期末簡報.pdf", PDF), "poster": ("海報.png", PNG),
              "code": ("source.zip", _zip()), "license": ("授權書.pdf", PDF)},
}


@pytest.fixture(autouse=True)
def no_demo(monkeypatch):
    """流程測試不用展示組別 (另外有一個測試專門測展示資料)"""
    monkeypatch.setenv("CAMPUS_DEMO_DATA", "0")


def create(client, login, advisor="彭賓鈺", members=("S112002",), name="測試組"):
    login("student1")
    return client.post("/api/projects/teams", json={"name": name, "members": list(members), "advisor": advisor})


def submit(client, team_id, stage, files=None, topic="校園活動報名系統"):
    data = {k: (io.BytesIO(v[1]), v[0]) for k, v in (files or FILES[stage]).items()}
    if stage == "proposal":
        data["topic"] = topic
    return client.post(f"/api/projects/teams/{team_id}/stages/{stage}/submit", data=data, content_type="multipart/form-data")


def review(client, team_id, stage, action, comment=""):
    return client.post(f"/api/projects/teams/{team_id}/stages/{stage}/review", json={"action": action, "comment": comment})


def accepted_team(client, login):
    tid = create(client, login).get_json()["data"]["id"]
    login("teacher1")
    assert client.post(f"/api/projects/teams/{tid}/advisor-decision", json={"action": "accept"}).status_code == 200
    return tid


# ---------- 分組 ----------

def test_create_team_validation(client, login):
    login("student1")
    post = lambda **kw: client.post("/api/projects/teams", json={"name": "好組名", "members": ["S112002"], "advisor": "彭賓鈺", **kw})
    assert post(name="").status_code == 400
    assert post(name="甲").status_code == 400  # 太短
    assert post(name="字" * 31).status_code == 400
    assert post(members=[]).status_code == 400  # 只有自己，不到 2 人
    assert post(members=["S112002", "S112004", "S112005", "S112006", "S112007"]).status_code == 400  # 超過 5 人
    assert post(members=["abc"]).status_code == 400
    assert post(members=["S999999"]).status_code == 400  # 找不到學號
    res = post(members=["S112003"])  # 護理科學生不能加入資管科專題
    assert res.status_code == 400 and "不是資管科" in res.get_json()["message"]
    assert post(advisor="不存在老師").status_code == 400
    assert post(members="S112002").status_code == 400
    assert post().status_code == 201


def test_student_cannot_join_two_teams(client, login):
    assert create(client, login).status_code == 201
    login("S112004")
    res = client.post("/api/projects/teams", json={"name": "第二組", "members": ["S112002"], "advisor": "彭賓鈺"})
    assert res.status_code == 400 and "已經在別的組" in res.get_json()["message"]


def test_only_students_create_and_non_im_blocked(client, login):
    login("teacher1")
    assert client.post("/api/projects/teams", json={"name": "老師組", "members": ["S112002"], "advisor": "彭賓鈺"}).status_code == 403
    login("parent1")
    assert client.get("/api/projects/mine").status_code == 403
    client.post("/api/auth/logout")
    assert client.get("/api/projects/mine").status_code == 401


def test_advisor_accept_decline_and_change(client, login):
    tid = create(client, login, advisor="彭賓鈺").get_json()["data"]["id"]
    login("student2")  # 組員不能自己確認
    assert client.post(f"/api/projects/teams/{tid}/advisor-decision", json={"action": "accept"}).status_code == 404
    login("teacher1")
    assert client.post(f"/api/projects/teams/{tid}/advisor-decision", json={"action": "decline"}).status_code == 400  # 婉拒要寫原因
    assert client.post(f"/api/projects/teams/{tid}/advisor-decision", json={"action": "x"}).status_code == 400
    res = client.post(f"/api/projects/teams/{tid}/advisor-decision", json={"action": "decline", "note": "本學期指導組數已滿"})
    assert res.status_code == 200 and res.get_json()["data"]["advisor_status"] == "已婉拒"
    login("student2")
    assert client.put(f"/api/projects/teams/{tid}/advisor", json={"advisor": "亂填"}).status_code == 400
    res = client.put(f"/api/projects/teams/{tid}/advisor", json={"advisor": "周建羽"})
    assert res.status_code == 200 and res.get_json()["data"]["advisor_status"] == "待確認"
    # 改成別的老師之後，彭賓鈺老師 (teacher1) 就看不到也不能確認了
    login("teacher1")
    assert all(t["id"] != tid for t in client.get("/api/projects/advising").get_json()["data"]["teams"])
    assert client.post(f"/api/projects/teams/{tid}/advisor-decision", json={"action": "accept"}).status_code == 404


def test_cannot_submit_before_advisor_confirms(client, login):
    tid = create(client, login).get_json()["data"]["id"]
    res = submit(client, tid, "proposal")
    assert res.status_code == 400 and "指導老師確認" in res.get_json()["message"]


# ---------- 送審與審查 ----------

def test_full_flow_reject_resubmit_and_pass(client, login):
    tid = accepted_team(client, login)
    login("student2")  # 任一組員都可以送
    assert submit(client, tid, "midterm").status_code == 400  # 初審還沒過，不能跳到期中
    assert submit(client, tid, "proposal", topic="短").status_code == 400
    assert submit(client, tid, "proposal").status_code == 200
    assert submit(client, tid, "proposal").status_code == 400  # 審查中不能重送

    login("teacher1")
    assert review(client, tid, "proposal", "reject").status_code == 400  # 退回要寫原因
    assert review(client, tid, "proposal", "approve", "字" * 501).status_code == 400
    res = review(client, tid, "proposal", "reject", "題目範圍太大，請縮小")
    assert res.status_code == 200
    # 退件原因自動寫進留言串，兩個組員都看得到
    for user in ("student1", "student2"):
        login(user)
        thread = client.get(f"/api/threads/project/{tid}")
        assert thread.status_code == 200
        assert "題目範圍太大" in thread.get_json()["data"]["comments"][-1]["text"]
    login("S112004")  # 不是組員：連有沒有這組都不透露
    assert client.get(f"/api/threads/project/{tid}").status_code == 404

    login("student1")
    assert submit(client, tid, "proposal").status_code == 200  # 已退回可以重送
    login("teacher1")
    assert review(client, tid, "proposal", "approve", "可以").status_code == 200
    login("student1")
    team = client.get("/api/projects/mine").get_json()["data"]["team"]
    assert [s["status"] for s in team["stages"]] == ["已通過", "待送件", "未開放"]
    assert team["topic"] == "校園活動報名系統"

    assert submit(client, tid, "midterm", files={"ppt": FILES["midterm"]["ppt"]}).status_code == 400  # 少 Word
    assert submit(client, tid, "midterm").status_code == 200
    login("teacher1")
    assert review(client, tid, "midterm", "approve").status_code == 200
    login("student1")
    assert submit(client, tid, "final").status_code == 200
    login("teacher1")
    assert review(client, tid, "final", "approve").status_code == 200
    assert review(client, tid, "final", "approve").status_code == 400  # 已經通過，不能再審
    login("student1")
    assert client.get("/api/projects/mine").get_json()["data"]["team"]["current_stage"] is None


def test_file_type_and_fake_extension_rejected(client, login):
    tid = accepted_team(client, login)
    login("student1")
    res = submit(client, tid, "proposal", files={"form": ("申請單.exe", PDF)})
    assert res.status_code == 400 and "格式不對" in res.get_json()["message"]
    res = submit(client, tid, "proposal", files={"form": ("申請單.pdf", b"not a pdf at all")})
    assert res.status_code == 400 and "不是真的" in res.get_json()["message"]
    res = submit(client, tid, "proposal", files={"form": ("申請單.pdf", b"")})
    assert res.status_code == 400


def test_file_size_limit(monkeypatch):
    monkeypatch.setattr(im_projects, "FILE_MAX_MB", 0)
    ext, msg = im_projects.check_file("a.pdf", PDF, ("pdf",))
    assert ext is None and "MB" in msg


def test_only_advisor_reviews_and_file_access(client, login):
    tid = create(client, login, advisor="周建羽").get_json()["data"]["id"]
    login("teacher1")  # 不是這組的指導老師
    assert client.post(f"/api/projects/teams/{tid}/advisor-decision", json={"action": "accept"}).status_code == 404
    assert review(client, tid, "proposal", "approve").status_code == 404

    # 換一組是 teacher1 指導的，看檔案權限
    login("S112004")
    res = client.post("/api/projects/teams", json={"name": "檔案組", "members": ["S112005"], "advisor": "彭賓鈺"})
    tid = res.get_json()["data"]["id"]
    login("teacher1")
    client.post(f"/api/projects/teams/{tid}/advisor-decision", json={"action": "accept"})
    login("S112004")
    submit(client, tid, "proposal")
    fid = client.get("/api/projects/mine").get_json()["data"]["team"]["stages"][0]["files"][0]["id"]
    assert client.get(f"/api/projects/files/{fid}").status_code == 200
    login("teacher1")
    res = client.get(f"/api/projects/files/{fid}")
    assert res.status_code == 200 and res.data.startswith(b"%PDF")
    assert res.headers["Cache-Control"] == "private, no-store"
    login("staff1")
    assert client.get(f"/api/projects/files/{fid}").status_code == 200
    login("student1")  # 別組學生
    assert client.get(f"/api/projects/files/{fid}").status_code == 404
    assert client.get("/api/projects/files/../../app.py").status_code == 404
    login("parent1")
    assert client.get(f"/api/projects/files/{fid}").status_code == 404


def test_staff_read_only_and_results_announce(client, login):
    tid = accepted_team(client, login)
    login("staff1")
    data = client.get("/api/projects/advising").get_json()["data"]
    team = next(t for t in data["teams"] if t["id"] == tid)
    assert team["can_review"] is False
    assert review(client, tid, "proposal", "approve").status_code == 404
    assert client.post("/api/projects/results/announce", json={"stage": "nope"}).status_code == 400
    res = client.post("/api/projects/results/announce", json={"stage": "proposal"})
    assert res.status_code == 200 and "0／1" in res.get_json()["message"]
    login("student1")
    assert client.post("/api/projects/results/announce", json={"stage": "proposal"}).status_code == 403
    assert client.get("/api/projects/advising").status_code == 403
    results = client.get("/api/projects/results").get_json()["data"]
    assert results["announcements"][0]["stage"] == "proposal"
    # 公告會推到組員的通知中心
    items = client.get("/api/notifications").get_json()["data"]
    assert any("專題題目初審結果" in n["title"] for n in items)


def test_insights_uses_project_teams(client, login):
    tid = accepted_team(client, login)
    login("student1")
    submit(client, tid, "proposal")
    login("teacher1")
    review(client, tid, "proposal", "approve")
    login("staff1")
    rows = {r["stage"]: r for r in client.get("/api/insights/summary?period=semester").get_json()["data"]["stats"]["projects"]}
    assert rows["初審"]["total"] == 1 and rows["初審"]["done"] == 1
    assert rows["期中"]["done"] == 0


def test_demo_teams_are_fictional_and_teacher_scope(client, login, monkeypatch):
    monkeypatch.setenv("CAMPUS_DEMO_DATA", "1")
    login("teacher1")
    teams = client.get("/api/projects/advising").get_json()["data"]["teams"]
    assert teams and all(t["advisor"] == "彭賓鈺" for t in teams)
    statuses = {s["status"] for t in teams for s in t["stages"]} | {t["advisor_status"] for t in teams}
    assert {"待確認", "審查中", "已退回", "已通過"} <= statuses
    assert all(t["demo"] and all("虛構" in m["name"] and m["student_id"].startswith("D") for m in t["members"]) for t in teams)
    # 展示組的檔案下載時才產生
    f = next(f for t in teams for s in t["stages"] for f in s["files"])
    assert client.get(f["url"]).status_code == 200
    # 校務統計：老師只看到導師班，各階段組數不超過 12
    data = client.get("/api/insights/summary?period=semester").get_json()["data"]
    assert all(p["total"] <= 12 for p in data["stats"]["projects"])


def test_demo_off_has_no_demo_teams(client, login):
    login("staff1")
    assert client.get("/api/projects/advising").get_json()["data"]["teams"] == []


# ---------- 實習志願與履歷 ----------

def test_internship_choices_validation(client, login):
    login("student1")
    put = lambda c: client.put("/api/internship/choices", json={"choices": c})
    assert put([]).status_code == 400
    assert put(["S01", "S01"]).status_code == 400
    assert put(["S99"]).status_code == 400
    assert put(["S01", "S02", "S03", "S04", "S05", "S06"]).status_code == 400
    assert put("S01").status_code == 400
    assert put(["S03", "S01"]).status_code == 200
    assert client.get("/api/internship/mine").get_json()["data"]["choices"] == ["S03", "S01"]
    login("teacher1")
    assert client.put("/api/internship/choices", json={"choices": ["S01"]}).status_code == 403
    assert all(s["name"].endswith("（虛構）") or "校內" in s["name"] for s in im_projects.INTERNSHIP_SITES)


def test_resume_is_secure_doc(client, login):
    from doc_samples import PDF as SAMPLE_PDF
    login("student1")
    assert client.post("/api/internship/resume", json={}).status_code == 400
    assert client.post("/api/internship/resume", json={"doc_id": "0" * 16}).status_code == 400
    res = client.post("/api/internship/resume", data={"file": (io.BytesIO(SAMPLE_PDF), "履歷.pdf")}, content_type="multipart/form-data")
    assert res.status_code == 200, res.get_json()
    doc_id = res.get_json()["data"]["secure_doc"]
    mine = client.get("/api/internship/mine").get_json()["data"]["resume"]
    assert mine["secure_doc"] == doc_id and mine["redacted"] is True
    # 導師 (資管科老師) 看得到遮蔽版；別的學生看不到
    login("teacher1")
    over = client.get("/api/internship/overview").get_json()["data"]["students"]
    assert any(r["student_id"] == "S112001" and r["resume"]["secure_doc"] == doc_id for r in over)
    assert client.get(f"/api/secure-docs/{doc_id}/file").status_code == 200
    login("student2")
    assert client.get(f"/api/secure-docs/{doc_id}/file").status_code == 404
    assert client.get("/api/internship/overview").status_code == 403
    login("student1")
    assert client.delete("/api/internship/resume").status_code == 200
    assert client.delete("/api/internship/resume").status_code == 404
