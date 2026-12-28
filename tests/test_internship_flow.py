"""12/17 老師意見：實習流程做完整
實習單位基本資料 (科助增刪改) → 學生填志願「送出」→ 直接傳給科助彙整 (12/28 起不經過導師；導師收到已繳交提醒、可看內容)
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


def test_sites_are_official_list_without_made_up_fields(client, login):
    """實習單位 = 資管科官網「實習合作單位一覽表」38 個；官網沒寫的名額、地區、期間、工作內容不編 (留空)"""
    assert client.get("/api/internship/sites").status_code == 401
    login("student1")
    d = client.get("/api/internship/sites").get_json()["data"]
    assert d["can_edit"] is False and len(d["sites"]) == 38
    assert d["source"]["url"] == "https://im.ukn.edu.tw/p/405-1028-2654,c82.php?Lang=zh-tw"
    assert d["source"]["name"] == "資管科官網 校外實習頁"
    for x in d["sites"]:
        assert "虛構" not in x["name"] and "校內" not in x["name"]
        assert x["slots"] is None and not any(x[k] for k in ("city", "period", "description", "requirements", "address", "hours", "contact"))
        assert x["source"]["url"] == d["source"]["url"] and x["categories"]
    names = {(x["name"], x["role"]) for x in d["sites"]}
    assert ("台北市聯合院本部資訊室", "醫院軟體系統開發人員") in names           # 官網原文 (一字不改)
    assert ("會通資訊股份有限公司", "程式設計系統測試與修改人員") in names
    assert ("皮斯瑞科技股份有限公司", "程式功能測試人員") in names
    cats = {x["name"]: x["categories"] for x in d["sites"]}
    assert cats["日盛聯合會計師事務所"] == ["行政／會計"] and "測試" in cats["宇泰華科技股份有限公司"]


def _make_legacy_pending(sid="S112001"):
    """12/28 前送出、還停在「待導師審核」的舊案件 (導師仍可同意／退回)"""
    from campus.common import store
    with store.lock:
        store.data["im_internship"]["choices"][sid]["status"] = "待導師審核"


def test_submit_goes_straight_to_staff_and_homeroom_is_notified(client, login):
    """12/28：簽核不經過導師；送出直接到科助彙整，導師收到「已繳交」提醒、可以看內容但不用審"""
    login("student1")
    assert client.post("/api/internship/submit").status_code == 400   # 還沒選志願
    assert save(client, ["IM03", "IM01"]).status_code == 200
    mine = client.get("/api/internship/mine").get_json()["data"]
    assert mine["status"] == "草稿"
    r = client.post("/api/internship/submit")
    assert r.status_code == 200 and r.get_json()["data"]["status"] == "已送科助"
    assert "導師" in r.get_json()["message"]
    assert client.post("/api/internship/submit").status_code == 409          # 不能重送
    assert save(client, ["IM02"]).status_code == 409                          # 送出後不能改
    assert client.post("/api/internship/withdraw").status_code == 409         # 已送科助不能自己撤回

    # 科助馬上看得到
    login("staff1")
    s = client.get("/api/internship/summary").get_json()["data"]
    assert [r["student_id"] for r in s["students"]] == ["S112001"] and s["waiting_advisor"] == 0
    assert s["students"][0]["choice_ids"] == ["IM03", "IM01"]
    s03 = next(x for x in s["sites"] if x["id"] == "IM03")
    assert s03["ranks"][0] == 1
    csv = client.get("/api/internship/summary.csv")
    assert csv.status_code == 200 and "S112001" in csv.get_data(as_text=True) and "第1志願" in csv.get_data(as_text=True)

    # 導師：看得到內容、已繳交人數；沒有要審的；不能再審
    login("teacher1")
    adv = client.get("/api/internship/advisees").get_json()["data"]
    me = next(x for x in adv["students"] if x["student_id"] == "S112001")
    assert me["status"] == "已送科助" and [c["id"] for c in me["choices"]] == ["IM03", "IM01"]
    assert adv["pending"] == 0 and adv["submitted"] == 1 and adv["total"] == len(adv["students"])
    assert client.post("/api/internship/review/S112001", json={"decision": "approve"}).status_code == 409
    notifs = client.get("/api/notifications").get_json()["data"]
    assert any("已繳交實習志願" in n["title"] for n in notifs)
    alerts = client.get("/api/staff/alerts").get_json()
    alerts = alerts.get("data", alerts) if isinstance(alerts, dict) else alerts
    assert not any(str(a.get("key")) == "intern-S112001" for a in (alerts if isinstance(alerts, list) else []))


def test_legacy_pending_can_still_be_returned_and_approved(client, login):
    """12/28 前就停在「待導師審核」的舊案件：導師仍可退回 (要寫意見) 或同意"""
    login("student1")
    save(client, ["IM02", "IM03"])
    client.post("/api/internship/submit")
    _make_legacy_pending()
    login("teacher1")
    assert client.get("/api/internship/advisees").get_json()["data"]["pending"] == 1
    assert client.post("/api/internship/review/S112001", json={"decision": "return"}).status_code == 400
    assert client.post("/api/internship/review/S112001", json={"decision": "maybe"}).status_code == 400
    assert client.post("/api/internship/review/S112001", json={"decision": "return", "comment": "x" * 501}).status_code == 400
    assert client.post("/api/internship/review/S112001", json={"decision": "return", "comment": "第一志願請改成跟你專題相關的單位"}).status_code == 200
    login("student1")
    mine = client.get("/api/internship/mine").get_json()["data"]
    assert mine["status"] == "導師退回" and "專題" in mine["advisor_comment"]
    assert save(client, ["IM01", "IM02"]).status_code == 200
    r = client.post("/api/internship/submit")   # 重送：一樣直接到科助
    assert r.status_code == 200 and r.get_json()["data"]["status"] == "已送科助"
    assert r.get_json()["data"]["advisor_comment"] == ""


def test_review_permissions(client, login):
    login("student1")
    save(client, ["IM01"])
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
    save(client, ["IM01"])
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
    save(client, ["IM01"])
    client.post("/api/internship/submit")
    _make_legacy_pending()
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
    assert client.post("/api/internship/sites", json={**new, "slots": True}).status_code == 400
    assert client.post("/api/internship/sites", json={**new, "description": "x" * 301}).status_code == 400
    assert client.post("/api/internship/sites", json={**new, "name": 123}).status_code == 400
    assert client.post("/api/internship/sites", json=["x"]).status_code == 400
    r = client.post("/api/internship/sites", json=new)
    assert r.status_code == 201
    sid = r.get_json()["data"]["id"]
    assert sid == "S09"
    assert client.post("/api/internship/sites", json=new).status_code == 409   # 重複
    assert client.put(f"/api/internship/sites/{sid}", json={"slots": 4}).get_json()["data"]["slots"] == 4
    assert client.put(f"/api/internship/sites/{sid}", json={"slots": ""}).get_json()["data"]["slots"] is None  # 名額沒公告 → 留空
    blank = client.post("/api/internship/sites", json={"name": "名額未定測試", "role": "助理"})
    assert blank.status_code == 201 and blank.get_json()["data"]["slots"] is None and blank.get_json()["data"]["city"] == ""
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
    save(client, ["IM01"])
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


def test_department_internship_inbox(client, login, monkeypatch):
    import app
    import secure_docs
    monkeypatch.setattr(app, "_department_students", lambda: [
        dict(id="S112001", name="甲", room="資五忠"), dict(id="B", name="乙", room="資五孝")])
    monkeypatch.delenv("IM_PROJECT_DIRECTORS", raising=False)
    monkeypatch.delenv("APPROVAL_DIRECTORS", raising=False)
    path = "/api/im-office/internships"
    resume = path + "/S112001/resume"
    login("student1")
    assert save(client, ["IM02", "IM03"]).status_code == 200
    assert client.post("/api/internship/submit").status_code == 200
    assert client.get(path).status_code == 403
    import io
    from doc_samples import PDF
    upload = client.post("/api/internship/resume", data={"file": (io.BytesIO(PDF), "履歷.pdf")},
                         content_type="multipart/form-data")
    assert upload.status_code == 200
    doc = secure_docs.get_doc(im_projects._intern()["resumes"]["S112001"]["doc"])
    # 12/28 起送出直接到科辦，不用等導師同意
    login("teacher1")
    assert client.get(path).status_code == 403
    login("cs")
    for role in ("科助", "主任"):
        if role == "主任":
            with client.session_transaction() as sess:
                sess.update(username="im", role="資管科主任")
        result = client.get(path)
        assert result.status_code == 200 and "no-store" in result.headers["Cache-Control"]
        row = next(x for x in result.json["students"] if x["id"] == "S112001")
        assert row["comment"] == "" and len(row["choices"]) == 2 and row["preview"]
        preview = client.get(resume)
        assert preview.data.startswith(b"%PDF") and preview.data != PDF
        assert "no-store" in preview.headers["Cache-Control"]
        assert client.get(path + "/B/resume").status_code == 404
    monkeypatch.setattr(secure_docs, "get_doc", lambda key: dict(doc, owner_student_id="B"))
    assert client.get(resume).status_code == 404
