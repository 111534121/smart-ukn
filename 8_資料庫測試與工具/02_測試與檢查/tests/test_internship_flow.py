"""12/17 老師意見：實習流程做完整
實習單位基本資料 (科助增刪改) → 學生填志願「送出」→ 班導線上看、給意見 (同意／退回) → 班導同意後傳給科助彙整
權限：只有本班班導能審、只有資管科科助 (行政人員) 與管理員能看彙整／改單位；學生、家長、別處室都不行
"""
import pytest

import im_projects


@pytest.fixture(autouse=True)
def fresh_internship(monkeypatch):
    from campus.common import store
    with store.lock:
        store.data.pop("im_internship", None)
    monkeypatch.setenv("CAMPUS_DEMO_DATA", "0")
    yield
    with store.lock:
        store.data.pop("im_internship", None)


def save(client, choices):
    return client.put("/api/internship/choices", json={"choices": choices})


def test_sites_have_basic_data_and_are_fictional(client, login):
    assert client.get("/api/internship/sites").status_code == 401
    login("student1")
    d = client.get("/api/internship/sites").get_json()["data"]
    assert d["can_edit"] is False and len(d["sites"]) == 8
    for x in d["sites"]:
        assert x["name"].endswith("（虛構）") or "校內" in x["name"]
        assert x["description"] and x["requirements"] and x["period"]


def test_full_flow_submit_return_resubmit_approve_summary(client, login):
    login("student1")
    assert client.post("/api/internship/submit").status_code == 400   # 還沒選志願
    assert save(client, ["S03", "S01"]).status_code == 200
    mine = client.get("/api/internship/mine").get_json()["data"]
    assert mine["status"] == "草稿"
    r = client.post("/api/internship/submit")
    assert r.status_code == 200 and r.get_json()["data"]["status"] == "待導師審核"
    assert client.post("/api/internship/submit").status_code == 409          # 不能重送
    assert save(client, ["S02"]).status_code == 409                          # 送出後不能改
    # 撤回再送
    assert client.post("/api/internship/withdraw").status_code == 200
    assert save(client, ["S02", "S03"]).status_code == 200
    assert client.post("/api/internship/submit").status_code == 200

    # 科助還看不到 (導師還沒同意)
    login("staff1")
    s = client.get("/api/internship/summary").get_json()["data"]
    assert s["students"] == [] and s["waiting_advisor"] == 1

    # 班導退回要寫意見
    login("teacher1")
    adv = client.get("/api/internship/advisees").get_json()["data"]
    me = next(x for x in adv["students"] if x["student_id"] == "S112001")
    assert me["status"] == "待導師審核" and [c["id"] for c in me["choices"]] == ["S02", "S03"] and adv["pending"] == 1
    assert client.post("/api/internship/review/S112001", json={"decision": "return"}).status_code == 400
    assert client.post("/api/internship/review/S112001", json={"decision": "maybe"}).status_code == 400
    assert client.post("/api/internship/review/S112001", json={"decision": "return", "comment": "x" * 501}).status_code == 400
    r = client.post("/api/internship/review/S112001", json={"decision": "return", "comment": "第一志願請改成跟你專題相關的單位"})
    assert r.status_code == 200
    assert client.post("/api/internship/review/S112001", json={"decision": "approve"}).status_code == 409  # 已退回

    login("student1")
    mine = client.get("/api/internship/mine").get_json()["data"]
    assert mine["status"] == "導師退回" and "專題" in mine["advisor_comment"]
    assert save(client, ["S01", "S02"]).status_code == 200
    assert client.post("/api/internship/submit").status_code == 200

    login("teacher1")
    r = client.post("/api/internship/review/S112001", json={"decision": "approve", "comment": "可以"})
    assert r.status_code == 200 and r.get_json()["data"]["status"] == "已送科助"

    login("student1")
    assert save(client, ["S03"]).status_code == 409   # 已送科助不能改
    assert client.post("/api/internship/withdraw").status_code == 409

    login("staff1")
    s = client.get("/api/internship/summary").get_json()["data"]
    assert [r["student_id"] for r in s["students"]] == ["S112001"]
    assert s["students"][0]["choices"][0].startswith("晨曦資訊")
    s01 = next(x for x in s["sites"] if x["id"] == "S01")
    assert s01["ranks"][0] == 1
    csv = client.get("/api/internship/summary.csv")
    assert csv.status_code == 200 and "S112001" in csv.get_data(as_text=True) and "第1志願" in csv.get_data(as_text=True)


def test_review_permissions(client, login):
    login("student1")
    save(client, ["S01"])
    client.post("/api/internship/submit")
    for user in ("student1", "student2", "parent1", "staff1", "admin"):
        login(user)
        assert client.post("/api/internship/review/S112001", json={"decision": "approve"}).status_code == 403, user
        assert client.get("/api/internship/advisees").status_code == 403, user
    login("teacher1")
    assert client.post("/api/internship/review/NOPE999", json={"decision": "approve"}).status_code == 404
    assert client.post("/api/internship/review/<script>", json={"decision": "approve"}).status_code == 404


def test_teacher_of_other_class_cannot_review(client, login, monkeypatch):
    login("student1")
    save(client, ["S01"])
    client.post("/api/internship/submit")
    login("teacher1")
    real = im_projects.deps.load_student
    monkeypatch.setattr(im_projects.deps, "load_student", lambda sid: {**(real(sid) or {}), "class_name": "別班"})
    assert client.post("/api/internship/review/S112001", json={"decision": "approve"}).status_code == 403


def test_summary_only_for_im_staff(client, login):
    assert client.get("/api/internship/summary").status_code == 401
    for user in ("student1", "parent1", "teacher1", "staff_admin", "dorm_demo"):
        login(user)
        assert client.get("/api/internship/summary").status_code == 403, user
        assert client.get("/api/internship/summary.csv").status_code == 403, user
    for user in ("staff1", "admin"):
        login(user)
        assert client.get("/api/internship/summary").status_code == 200, user


def test_csv_blocks_formula_injection(client, login):
    login("student1")
    save(client, ["S01"])
    client.post("/api/internship/submit")
    login("teacher1")
    client.post("/api/internship/review/S112001", json={"decision": "approve", "comment": "=HYPERLINK(\"x\")"})
    login("staff1")
    text = client.get("/api/internship/summary.csv").get_data(as_text=True)
    assert "'=HYPERLINK" in text


def test_site_crud_and_validation(client, login):
    new = {"name": "測試資訊（虛構）", "role": "測試實習生", "city": "臺北市", "slots": 2, "description": "測試"}
    login("student1")
    assert client.post("/api/internship/sites", json=new).status_code == 403
    login("teacher1")
    assert client.post("/api/internship/sites", json=new).status_code == 403
    login("staff_admin")  # 教務處的行政人員不是科助
    assert client.post("/api/internship/sites", json=new).status_code == 403

    login("staff1")
    assert client.post("/api/internship/sites", json={**new, "name": ""}).status_code == 400
    assert client.post("/api/internship/sites", json={**new, "slots": 0}).status_code == 400
    assert client.post("/api/internship/sites", json={**new, "slots": "abc"}).status_code == 400
    assert client.post("/api/internship/sites", json={**new, "description": "x" * 301}).status_code == 400
    assert client.post("/api/internship/sites", json={**new, "name": 123}).status_code == 400
    assert client.post("/api/internship/sites", json=["x"]).status_code == 400
    r = client.post("/api/internship/sites", json=new)
    assert r.status_code == 201
    sid = r.get_json()["data"]["id"]
    assert sid == "S09"
    assert client.post("/api/internship/sites", json=new).status_code == 409   # 重複
    assert client.put(f"/api/internship/sites/{sid}", json={"slots": 4}).get_json()["data"]["slots"] == 4
    assert client.put(f"/api/internship/sites/{sid}", json={}).status_code == 400
    assert client.put("/api/internship/sites/S99", json={"slots": 4}).status_code == 404

    # 學生看得到新單位、可以填
    login("student1")
    assert any(x["id"] == sid for x in client.get("/api/internship/sites").get_json()["data"]["sites"])
    assert save(client, [sid]).status_code == 200
    # 有人填了就不能刪
    login("staff1")
    r = client.delete(f"/api/internship/sites/{sid}")
    assert r.status_code == 409 and "不能刪" in r.get_json()["message"]
    login("student1")
    save(client, ["S01"])
    login("staff1")
    assert client.delete(f"/api/internship/sites/{sid}").status_code == 200
    assert client.delete(f"/api/internship/sites/{sid}").status_code == 404


def test_submit_blocks_deleted_site(client, login):
    login("staff1")
    sid = client.post("/api/internship/sites", json={"name": "暫時（虛構）", "role": "助理", "city": "臺北市", "slots": 1}).get_json()["data"]["id"]
    login("student1")
    save(client, [sid])
    # 科助直接從資料刪掉 (模擬資料不一致)，送出要擋
    from campus.common import store
    with store.lock:
        sites = store.data["im_internship"]["sites"]
        sites[:] = [x for x in sites if x["id"] != sid]
    assert client.post("/api/internship/submit").status_code == 409
