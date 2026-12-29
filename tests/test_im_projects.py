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
    "recheck": {"form": ("修正申請單.pdf", PDF), "reply": ("審查意見回覆表.docx", DOCX)},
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
    if stage == "midterm":
        data.update(track="software",year="116",overview="資"*600,progress="已完成",dictionary="資料表",
                    repository="更新紀錄",member_S112001="組員甲",member_S112002="組員乙")
    if stage in ("proposal", "recheck"):
        data["topic"] = topic
    return client.post(f"/api/projects/teams/{team_id}/stages/{stage}/submit", data=data, content_type="multipart/form-data")


def review(client, team_id, stage, action, comment=""):
    payload = dict(action=action,comment=comment)
    if stage=="midterm" and action=="approve":
        from PIL import Image, ImageDraw
        version=len(im_projects.get_team(team_id)["stages"]["midterm"].get("versions",[]))+1
        prefix=f"/api/projects/teams/{team_id}/midterm"
        path=f"/api/projects/teams/{team_id}/stages/midterm/review"
        assert client.post(path,json=payload).status_code==400
        signed=client.post(prefix+"/sign-link",json=dict(version=version)).json["data"]
        assert client.get(signed["path"]).status_code==200
        buf=io.BytesIO()
        img=Image.new("RGB",(150,60),"white")
        ImageDraw.Draw(img).line((4,5,80,47,130,14),fill="black",width=4)
        img.save(buf,format="PNG")
        buf.seek(0)
        assert client.post(signed["path"],data={"signature":(buf,"test.png")}).status_code==200
        assert client.post(signed["path"]).status_code==410
        payload.update(version=version,signature_token=signed["token"])
    return client.post(f"/api/projects/teams/{team_id}/stages/{stage}/review", json=payload)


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

def chair_fixture(client,tmp_path,monkeypatch):
    from werkzeug.security import generate_password_hash
    monkeypatch.setattr(client.application,"instance_path",str(tmp_path))
    monkeypatch.setenv("IM_PROJECT_DIRECTORS","imchair")
    (tmp_path/"imchair.hash").write_text(generate_password_hash("84912753"))


def sign_office(client,office,role,version):
    from PIL import Image, ImageDraw

    base = office.removesuffix("/office")
    link = client.post(base+"/sign-link",json={"version":version}).json["data"]
    buf = io.BytesIO()
    image = Image.new("RGB",(150,60),"white")
    ImageDraw.Draw(image).line((2,5,120,55),fill="black",width=5)
    image.save(buf,format="PNG")
    buf.seek(0)
    phone=client.application.test_client()
    assert phone.post(link["path"],data={"signature":(buf,"sig.png")}).status_code==200
    assert client.get(base+"/sign-status/"+link["token"]).json["data"]
    assert client.post(office,json=dict(action="approve",version=version,signature_token=link["token"],comment=role+"通過")).status_code==200



def test_full_flow_reject_resubmit_and_pass(client, login, tmp_path, monkeypatch):
    chair_fixture(client,tmp_path,monkeypatch)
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
    assert [s["status"] for s in team["stages"]] == ["已通過", "不需複評", "待送件", "未開放"]  # 初審直接過，不用複評
    assert team["topic"] == "校園活動報名系統"

    assert submit(client, tid, "midterm", files={"ppt": FILES["midterm"]["ppt"]}).status_code == 400  # 少 Word
    assert submit(client, tid, "midterm").status_code == 200
    login("teacher1")
    assert review(client, tid, "midterm", "approve").status_code == 200
    login("student1")
    assert submit(client, tid, "final").status_code == 400
    login("cs")
    office=f"/api/projects/teams/{tid}/midterm/office"
    sign_office(client,office,"科助",1)
    login("student1")
    assert submit(client, tid, "final").status_code == 400
    login("imchair","84912753")
    sign_office(client,office,"科主任",1)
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
    assert put(["IM01", "IM01"]).status_code == 400
    assert put(["S99"]).status_code == 400
    assert put(["IM01", "IM02", "IM03", "IM04", "IM05", "IM06"]).status_code == 400
    assert put("IM01").status_code == 400
    assert put(["IM03", "IM01"]).status_code == 200
    assert client.get("/api/internship/mine").get_json()["data"]["choices"] == ["IM03", "IM01"]
    login("teacher1")
    assert client.put("/api/internship/choices", json={"choices": ["IM01"]}).status_code == 403
    assert len(im_projects.INTERNSHIP_SITES) == 38 and not any("虛構" in s["name"] or "校內" in s["name"] for s in im_projects.INTERNSHIP_SITES)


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


# ---------- 初審複評 ----------

def test_proposal_fail_goes_to_recheck_then_midterm(client, login):
    tid = accepted_team(client, login)
    login("student1")
    assert submit(client, tid, "recheck").status_code == 400  # 初審還沒判未通過，不能送複評
    assert submit(client, tid, "proposal").status_code == 200

    login("teacher1")
    assert review(client, tid, "proposal", "fail").status_code == 400  # 未通過一定要寫審查意見
    res = review(client, tid, "proposal", "fail", "範圍太大，請聚焦一個功能並說明資料來源")
    assert res.status_code == 200
    stages = {s["key"]: s["status"] for s in res.get_json()["data"]["stages"]}
    assert stages == {"proposal": "未通過", "recheck": "待送件", "midterm": "未開放", "final": "未開放"}
    assert review(client, tid, "midterm", "fail", "x").status_code == 400  # 只有初審可以判未通過

    login("student2")
    team = client.get("/api/projects/mine").get_json()["data"]["team"]
    assert team["current_stage"] == "recheck"
    assert "範圍太大" in client.get(f"/api/threads/project/{tid}").get_json()["data"]["comments"][-1]["text"]
    assert submit(client, tid, "proposal").status_code == 400  # 初審已結束，要走複評
    assert submit(client, tid, "recheck", files={"form": FILES["recheck"]["form"]}).status_code == 400  # 少回覆表
    assert submit(client, tid, "recheck", topic="校園活動報名系統（聚焦報名）").status_code == 200

    login("teacher1")
    assert review(client, tid, "recheck", "reject", "回覆表沒有逐條回應").status_code == 200  # 複評也可以退回重送
    login("student1")
    assert submit(client, tid, "recheck", topic="校園活動報名系統（聚焦報名）").status_code == 200
    login("teacher1")
    res = review(client, tid, "recheck", "approve", "修正完整，通過")
    assert res.status_code == 200
    data = res.get_json()["data"]
    assert [s["status"] for s in data["stages"]] == ["未通過", "已通過", "待送件", "未開放"]
    assert data["topic"] == "校園活動報名系統（聚焦報名）" and data["current_stage"] == "midterm"

    results = {r["key"]: r for r in client.get("/api/projects/results").get_json()["data"]["stages"]}
    assert results["recheck"]["total"] == 1 and results["recheck"]["passed"] == 1
    assert results["proposal"]["passed"] == 0
    # 校務統計：複評通過也算初審完成
    stats = next(t for t in im_projects.insight_teams() if t["team"] == "測試組")
    assert stats["stages"]["初審"]["done"] is True and set(stats["stages"]) == {"初審", "期中", "期末"}


def test_old_teams_get_recheck_stage(client, login):
    """加複評之前建立的組別：初審已過 → 不需複評；還沒過 → 未開放"""
    tid = accepted_team(client, login)
    team = im_projects.get_team(tid)
    del team["stages"]["recheck"]
    assert im_projects.get_team(tid)["stages"]["recheck"]["status"] == "未開放"
    team["stages"]["proposal"]["status"] = "已通過"
    del team["stages"]["recheck"]
    assert im_projects.get_team(tid)["stages"]["recheck"]["status"] == "不需複評"


def test_recheck_demo_team(client, login, monkeypatch):
    monkeypatch.setenv("CAMPUS_DEMO_DATA", "1")
    login("teacher1")
    teams = client.get("/api/projects/advising").get_json()["data"]["teams"]
    demo = [t for t in teams if t["demo"] and {s["key"]: s["status"] for s in t["stages"]}["recheck"] == "審查中"]
    assert len(demo) == 1 and demo[0]["stages"][0]["status"] == "未通過"
    assert all("（虛構）" in m["name"] for m in demo[0]["members"])


# ---------- 科網公告：初審、複評結果 ----------

def test_official_reviews_split_and_no_student_ids(client, login):
    import re
    assert client.get("/api/projects/official-reviews").status_code == 401
    login("student1")
    data = client.get("/api/projects/official-reviews").get_json()["data"]
    assert set(data) == {"初審", "複評"} and data["初審"] and data["複評"]
    for kind in ("初審", "複評"):
        for a in data[kind]:
            assert a["group"] in ("資訊軟體開發組", "商務網站經營組") and a["url"].startswith("https://im.ukn.edu.tw/")
            for t in a["teams"]:
                assert t["result"] in ("通過", "不通過", "修改後通過") and t["members"]
                assert all("○" in m for m in t["members"])  # 姓名都遮蔽
    with open(im_projects.REVIEW_RESULTS_FILE, encoding="utf-8") as fh:
        assert not re.search(r"\d{9}", fh.read())  # 不存學號


def test_import_project_reviews_mask():
    import sys, os
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))
    import import_project_reviews as imp
    assert imp.mask("王博慶") == "王○慶" and imp.mask("林芯") == "林○" and imp.mask("歐陽娜娜") == "歐○○娜"


def test_midterm_three_roles(client, login, tmp_path, monkeypatch):
    chair_fixture(client,tmp_path,monkeypatch)
    tid = accepted_team(client, login)
    office = f"/api/projects/teams/{tid}/midterm/office"
    thread = f"/api/threads/project/{tid}"
    def decide(action, version=1, comment=""):
        return client.post(office, json=dict(action=action, version=version, comment=comment,slides=3,reports=1))
    login("student1")
    assert submit(client, tid, "proposal").status_code == 200
    login("teacher1")
    assert review(client, tid, "proposal", "approve").status_code == 200
    login("student1")
    first = submit(client, tid, "midterm").json["data"]["stages"][2]
    old = first["files"][0]["url"]
    assert decide("approve").status_code == 403
    login("cs")
    assert decide("approve").status_code == 409
    assert client.get(old).status_code == 200
    login("teacher1")
    assert review(client, tid, "midterm", "reject", "請修正簡報").status_code == 200
    login("student2")
    assert submit(client, tid, "midterm").status_code == 200
    login("teacher1")
    assert review(client, tid, "midterm", "approve").status_code == 200
    assert decide("approve", 2).status_code == 403
    login("cs")
    assert client.get("/api/projects/midterms").json["data"][0]["stage"]["status"] == "待科助審查"
    assert decide("receive", 2).status_code == 409
    assert decide("reject", 2).status_code == 400
    assert decide("reject", 2, "缺少簽名").status_code == 200
    assert client.post(thread + "/comments", json={"text": "請補第二頁"}).status_code == 201
    login("student1")
    assert "缺少簽名" in client.get(thread).json["data"]["comments"][-2]["text"]
    assert client.post(thread + "/comments", json={"text": "已修正"}).status_code == 201
    assert submit(client, tid, "midterm").status_code == 200
    login("teacher1")
    assert client.get(thread).json["data"]["comments"][-1]["text"] == "已修正"
    assert review(client, tid, "midterm", "approve").status_code == 200
    login("cs")
    assert client.get(old).status_code == 200
    assert decide("approve", 2).status_code == 409
    assert decide("approve", 3).status_code == 400
    sign_office(client,office,"科助",3)
    pdf=f"/projects/{tid}/midterm/3?pdf=1"
    assert client.get(pdf).status_code==409
    assert decide("receive",3).status_code==409
    login("imchair","84912753")
    assert client.get("/api/projects/midterms").json["data"][0]["stage"]["status"]=="待科主任複審"
    sign_office(client,office,"科主任",3)
    assert decide("receive",3).status_code==403
    login("cs")
    assert decide("committee", 3).status_code == 400  # 12/29：審查小組評分已拿掉
    assert client.post(office,json=dict(action="receive",version=3)).status_code==400
    assert decide("receive", 3, "一份").status_code == 200
    assert decide("receive", 3).status_code == 409
    login("student1")
    mid = client.get("/api/projects/mine").json["data"]["team"]["stages"][2]
    assert len(mid["signoffs"])==3
    from pypdf import PdfReader
    result=client.get(pdf)
    assert result.mimetype=="application/pdf"
    pages=PdfReader(io.BytesIO(result.data)).pages
    content="".join(page.extract_text() for page in pages)
    assert "科助通過" in content and "科主任通過" in content
    assert mid["signed"] and "score" not in mid and "committee" not in mid  # 12/29：期中審查不打分數
    assert "評分" not in content
    assert client.get(f"/projects/{tid}/midterm/3").status_code==200
    assert client.get(f"/projects/{tid}/midterm/2?signature=1").mimetype=="image/png"
    assert client.get(f"/projects/{tid}/midterm/1?signature=1").status_code==404
    assert len(mid["versions"]) == 2 and mid["paper"]["note"] == "一份"
    assert client.get("/api/projects/midterms").status_code == 403


def test_business_application_and_signature_scope(client, login):
    tid = accepted_team(client, login)
    login("student1")
    assert submit(client, tid, "proposal").status_code == 200
    login("teacher1")
    assert review(client, tid, "proposal", "approve").status_code == 200
    login("student1")
    prefix = f"/api/projects/teams/{tid}"
    def send(n):
        data = {k: (io.BytesIO(v[1]), v[0]) for k, v in FILES["midterm"].items()}
        data.update(year="116", track="business", overview="字 "*n,
                    progress="方法、困難及解決方案", outputs="成果與甘特圖",
                    references="資料來源", member_S112001="設計", member_S112002="開發")
        return client.post(prefix+"/stages/midterm/submit", data=data)
    assert send(599).status_code == 400
    assert send(600).status_code == 200
    path = f"/projects/{tid}/midterm/1"
    html = client.get(path).get_data(as_text=True)
    assert "商務網站經營" in html and "參考文獻" in html and "資料字典" not in html
    assert client.post(prefix+"/midterm/sign-link",json=dict(version=1)).status_code==403
    login("cs")
    assert client.post(prefix+"/midterm/sign-link",json=dict(version=1)).status_code==403
    login("teacher1")
    assert client.post(prefix+"/midterm/sign-link",json=dict(version=2)).status_code==409
    login("S112004")
    assert client.get(path).status_code==403


def test_midterm_schedule_and_reminders(client, login):
    from datetime import date, timedelta
    tid = accepted_team(client, login)
    path = "/api/projects/midterms"
    def plan(**changes):
        opts = client.get(path).json["settings"]
        return client.put(path+"/settings", json={**opts, **changes})
    def preview():
        return client.post(path+"/reminders", json=dict(ids=[tid], action="preview"))
    def send(key):
        return client.post(path+"/reminders", json=dict(ids=[tid],action="send",key=key))
    def notices():
        return [r for r in client.get("/api/notifications").json["data"] if r["title"].startswith("期中審查提醒")]
    def day(n):
        return (date.today()+timedelta(days=n)).isoformat()
    login("student1")
    assert preview().status_code==403
    assert client.put(path+"/settings",json={}).status_code==403
    assert submit(client,tid,"proposal").status_code==200
    login("cs")
    assert preview().status_code==409
    login("teacher1")
    assert review(client,tid,"proposal","approve").status_code==200
    login("cs")
    assert plan(opens=day(3),due=day(1)).status_code==400
    assert plan(due=day(1),correction=day(0)).status_code==400
    assert plan(opens=day(1),due=day(3)).status_code==200
    login("student1")
    assert submit(client,tid,"midterm").status_code==409
    login("cs")
    assert plan(opens=day(-2),due=day(-1)).status_code==200
    login("student1")
    assert submit(client,tid,"midterm").status_code==409
    login("cs")
    assert plan(due=day(3)).status_code==200
    p=preview().json["data"]
    assert len(p["items"][0]["people"])==2
    assert send(p["key"]).status_code==200
    assert send(p["key"]).status_code==409
    stale=preview().json["data"]["key"]
    login("S112004")
    assert not notices()
    login("student2")
    assert len(notices())==1
    assert any("期中審查送件" in n["title"] for n in client.get("/api/notifications").json["data"])
    assert submit(client,tid,"midterm").status_code==200
    login("cs")
    assert send(stale).status_code==409
    p=preview().json["data"]
    assert len(p["items"][0]["people"])==1
    assert send(p["key"]).status_code==200
    login("teacher1")
    assert len(notices())==1
    assert review(client,tid,"midterm","reject","請補交").status_code==200
    login("cs")
    assert plan(due=day(-1),correction=day(0),allow_resubmit=False).status_code==200
    assert preview().status_code==409
    login("student1")
    assert submit(client,tid,"midterm").status_code==409
    login("cs")
    assert plan(allow_resubmit=True).status_code==200
    assert "補件重送" in preview().json["data"]["items"][0]["text"]
    login("student1")
    assert submit(client,tid,"midterm").status_code==200


def test_synthetic_midterm(client,login,monkeypatch,tmp_path):
    monkeypatch.setenv("MIDTERM_DEMO_DIR",str(tmp_path))
    from im_projects.seed_midterm import seed
    ids = seed()
    assert len(set(ids)) == 6 and seed() == ids
    tid = ids[0]
    login("student1")
    team = client.get("/api/projects/mine").json["data"]["team"]
    assert team["id"] == tid and team["current_stage"] == "midterm"
    statuses = ["審查中","待科助審查","已退回","待科主任複審","紙本已收件","待收紙本"]
    for i,num in enumerate(ids):
        data = client.get(f"/api/projects/mine?sample={num}").json["data"]
        assert [s["status"] for s in data["samples"]] == statuses
        assert data["team"]["id"] == num
        response = client.get(f"/projects/{num}/midterm/1?pdf=1")
        if i < 4:
            assert response.status_code == 409
        else:
            assert response.data.startswith(b"%PDF")
    assert len(client.get(f"/api/threads/project/{ids[2]}").json["data"]["comments"]) == 3
    login("student2")
    assert client.get(f"/api/projects/mine?sample={ids[4]}").json["data"]["team"] is None
    assert client.get(f"/projects/{ids[4]}/midterm/1?pdf=1").status_code == 403
    login("student1")
    stage = next(s for s in team["stages"] if s["key"] == "midterm")
    assert not stage["signoffs"] and len(stage["files"]) == 2
    for f in stage["files"]:
        assert client.get(f["url"]).data.startswith(b"%PDF")
    login("teacher1")
    assert review(client,tid,"midterm","approve","測試").status_code == 200
    login("cs")
    assert client.get("/api/projects/midterms").json["data"][0]["stage"]["status"] == "待科助審查"
    roster=client.get("/api/im-office/roster?include=advisors").json["students"]
    assert len(roster)==7 and all("虛構" in m["name"] for m in roster)
    from im_projects import _intern
    _intern()["choices"]["S112001"] = dict(choices=["A"], status="導師退回", advisor_comment="請修正")
    im_projects._store().save()
    url = "/api/im-office/students/{}/progress"
    result = client.get(url.format("S112001"))
    assert result.status_code == 200 and "no-store" in result.headers["Cache-Control"]
    assert result.json["internship"][0]["steps"][1]["state"] == "rejected"
    assert result.json["internship"][0]["note"] == "請修正"
    mids = [t["cards"][2] for t in result.json["teams"]]
    assert len(mids) == 6 and any(m["steps"][2]["state"] == "rejected" and m["note"] for m in mids)
    assert {m["status"] for m in mids} >= {"已完成", "已簽核，待收紙本"}
    assert len(client.get(url.format("D900099")).json["teams"]) == 1
    assert client.get(url.format("S112003")).status_code == 404
    login("student1")
    assert client.get(url.format("S112001")).status_code == 403
    login("cs")
    assert seed() == ids
    assert im_projects.get_team(tid)["stages"]["midterm"]["status"] == "待科助審查"
    receive = dict(action="receive",version=1,slides=3,reports=1)
    assert client.post(f"/api/projects/teams/{ids[5]}/midterm/office",json=receive).status_code == 200
    assert client.post(f"/api/projects/teams/{ids[4]}/midterm/office",json=receive).status_code == 409


def test_midterm_chair_proxy_when_imchair_has_no_password(client, login, tmp_path, monkeypatch):
    """12/27：imchair 沒設密碼 (! 開頭記號) → 科主任關卡交給科辦 cs 代簽，不會卡在待科主任複審"""
    import admin_db
    from im_projects import midterm
    monkeypatch.setattr(client.application, "instance_path", str(tmp_path))  # 沒有 imchair.hash
    monkeypatch.setenv("IM_PROJECT_DIRECTORS", "imchair")
    monkeypatch.setattr(admin_db, "query_one",
                        lambda sql, params=(): {"password_hash": "!未設定密碼:ab12", "is_active": 1} if params == ("imchair",) else None)
    tid = accepted_team(client, login)
    office = f"/api/projects/teams/{tid}/midterm/office"
    login("student1")
    assert submit(client, tid, "proposal").status_code == 200
    login("teacher1")
    assert review(client, tid, "proposal", "approve").status_code == 200
    login("student1")
    assert submit(client, tid, "midterm").status_code == 200
    login("teacher1")
    assert review(client, tid, "midterm", "approve").status_code == 200
    login("cs")
    sign_office(client, office, "科助", 1)
    listing = client.get("/api/projects/midterms").json
    assert listing["proxy"] is True and listing["data"][0]["stage"]["status"] == "待科主任複審"
    assert "由科辦代簽" in im_projects.get_team(tid)["stages"]["midterm"]["reviews"][-1]["action"]
    sign_office(client, office, "科主任", 1)  # 同一個 cs 代簽主任關卡
    st = im_projects.get_team(tid)["stages"]["midterm"]
    assert st["status"] == "已通過" and st["office_approved"]
    assert st["director_signature"]["proxy"] and "科辦代簽" in st["director_signature"]["by"]
    assert st["reviews"][-1]["action"] == "科主任核准（科辦代簽），待繳紙本"
    login("student1")
    titles = [n["title"] for n in client.get("/api/notifications").json["data"]]
    assert any("科辦代簽" in t for t in titles)
    assert submit(client, tid, "final").status_code == 200  # 期末已開放


def test_midterm_no_proxy_when_imchair_can_log_in(client, login, tmp_path, monkeypatch):
    """imchair 有密碼時，科辦不能代簽 (維持主任本人簽)"""
    import admin_db
    monkeypatch.setattr(client.application, "instance_path", str(tmp_path))
    monkeypatch.setenv("IM_PROJECT_DIRECTORS", "imchair")
    monkeypatch.setattr(admin_db, "query_one",
                        lambda sql, params=(): {"password_hash": "scrypt:abc", "is_active": 1} if params == ("imchair",) else None)
    tid = accepted_team(client, login)
    office = f"/api/projects/teams/{tid}/midterm/office"
    login("student1")
    assert submit(client, tid, "proposal").status_code == 200
    login("teacher1")
    assert review(client, tid, "proposal", "approve").status_code == 200
    login("student1")
    assert submit(client, tid, "midterm").status_code == 200
    login("teacher1")
    assert review(client, tid, "midterm", "approve").status_code == 200
    login("cs")
    sign_office(client, office, "科助", 1)
    assert client.get("/api/projects/midterms").json["proxy"] is False
    assert client.post(office.removesuffix("/office") + "/sign-link", json={"version": 1}).status_code == 403
    assert im_projects.get_team(tid)["stages"]["midterm"]["status"] == "待科主任複審"


def test_progress_access_by_relationship(client, login, monkeypatch):
    import app
    from campus import class_events
    monkeypatch.delenv("MIDTERM_DEMO_DIR", raising=False)
    monkeypatch.setenv("IM_PROJECT_DIRECTORS", "imchair")
    rows = [dict(id=sid, name=sid, room=room) for sid, room in
            [("A", "資五忠"), ("B", "資五孝"), ("C", "資五孝")]]
    monkeypatch.setattr(app, "_im_roster", lambda: rows)
    rooms = ["資五忠"]
    monkeypatch.setattr(class_events, "scope", lambda: (rooms, {"A": "資五忠"}))
    teams = im_projects._teams()
    for name, teacher, sid in [("one", "teacher1", "B"), ("two", "teacher2", "B"),
                               ("three", "teacher2", "C")]:
        teams.append(dict(id=name, name=name, advisor_username=teacher, advisor_status="已確認",
                          members=[dict(student_id=sid)], stages=im_projects._new_stages()))
    roster = "/api/im-office/progress-roster"
    url = "/api/im-office/students/{}/progress"
    login("teacher1")
    assert [r["id"] for r in client.get(roster).json["students"]] == ["A", "B"]
    assert client.get(url.format("A")).json["internship"]
    guided = client.get(url.format("B")).json
    assert guided["internship"] and [t["name"] for t in guided["teams"]] == ["one"]
    assert client.get(url.format("C")).status_code == 404
    rooms.clear()
    assert client.get(url.format("A")).status_code == 404
    teams[0]["advisor_status"] = "已婉拒"
    assert client.get(url.format("B")).status_code == 404
    with client.session_transaction() as sess:
        sess.update(username="imchair", role="資管科主任")
    assert len(client.get(roster).json["students"]) == 3
    assert len(client.get(url.format("B")).json["teams"]) == 2
    assert client.get(url.format("D")).status_code == 404
    login("student1")
    assert client.get(roster).status_code == 403


def test_group_progress_deadline_and_file(client, login):
    from datetime import datetime, timedelta
    from im_projects import tracking
    tid = accepted_team(client, login)
    path = "/api/projects/midterms"
    login("cs")
    cfg = client.get(path).json["settings"]
    due = (datetime.now(tracking.TAIPEI).date()+timedelta(days=2)).isoformat()
    assert client.put(path+"/settings", json=dict(cfg, proposal=due)).status_code == 200
    row = client.get(path).json["data"][0]["submissions"]["proposal"]
    assert row["can_notify"] and row["due"] == due
    data = dict(stage="proposal", ids=[tid], action="preview")
    preview = client.post(path+"/reminders", json=data).json["data"]
    item = preview["items"][0]
    assert len(item["people"]) == 2 and "剩餘" in item["text"] and due+" 23:59" in item["text"]
    assert client.post(path+"/reminders",json=dict(data,action="send",key=preview["key"])).status_code == 200
    stale = client.post(path+"/reminders",json=data).json["data"]["key"]
    for account in ["student1","student2"]:
        login(account)
        assert any("題目初審提醒" in n["title"] for n in client.get("/api/notifications").json["data"])
    login("student1")
    assert submit(client,tid,"proposal").status_code == 200
    login("cs")
    assert client.post(path+"/reminders",json=dict(data,action="send",key=stale)).status_code == 409
    row = client.get(path).json["data"][0]["submissions"]["proposal"]
    assert row["submitted_at"] and not row["can_notify"]
    url = row["files"][0]["url"]
    assert client.get(url).status_code == 200
    login("S112004")
    assert client.get(url).status_code == 404
    assert tracking.remaining("2026-12-28",datetime(2026,12,28,23,59,50,tzinfo=tracking.TAIPEI)) == "剩不到 1 分鐘"
    assert tracking.remaining("2026-12-28",datetime(2026,12,29,tzinfo=tracking.TAIPEI)) == "已逾期"


def test_reject_auto_assigns_7_day_resubmit_deadline(client, login):
    """12/29：老師退回時系統自動給 7 天補件 (不用科助手動設日期)；通知寫補件截止日；重送後清掉"""
    from datetime import date, timedelta
    tid = accepted_team(client, login)
    login("student1")
    assert submit(client, tid, "proposal").status_code == 200
    login("teacher1")
    assert review(client, tid, "proposal", "reject", "題目太大，請縮小範圍").status_code == 200
    due = (date.today() + timedelta(days=7)).isoformat()
    login("student1")
    st = client.get("/api/projects/mine").json["data"]["team"]["stages"][0]
    assert st["status"] == "已退回" and st["due"] == due and "退回後 7 天" in st["due_source"]
    titles = [n["body"] for n in client.get("/api/notifications").json["data"] if "被退回" in n["title"]]
    assert any(due in b for b in titles)
    assert submit(client, tid, "proposal").status_code == 200
    st = client.get("/api/projects/mine").json["data"]["team"]["stages"][0]
    assert st["status"] == "審查中" and "退回後" not in st["due_source"]
    assert "resubmit_due" not in im_projects.get_team(tid)["stages"]["proposal"]
