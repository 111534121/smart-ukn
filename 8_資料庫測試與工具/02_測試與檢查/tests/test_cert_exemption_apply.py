"""證照學分抵免：證照達標就能在「證照學分抵免提醒」按「申請抵免」，走既有線上申請逐關簽核 (導師 → 科主任 → 教務處註冊組)"""
from campus import certificates as certs

TOEIC = next(r for r in certs.CERT_EXEMPTION_RULES if r["id"] == "toeic550")
GEPT = next(r for r in certs.CERT_EXEMPTION_RULES if r["id"] == "gept_mid")


def test_threshold_needs_score_or_level():
    assert certs.meets_rule(TOEIC, "多益測驗 600 分")
    assert not certs.meets_rule(TOEIC, "多益測驗 450 分")
    assert certs.meets_rule(GEPT, "全民英檢中高級")
    assert not certs.meets_rule(GEPT, "全民英檢初級")
    assert certs.cert_score_text("全民英檢中高級") == "中高級"
    assert certs.cert_score_text("多益測驗 600 分") == "600 分"


def _approved(monkeypatch, sid, name):
    monkeypatch.setattr(certs, "submissions", lambda: [
        {"id": 1, "student_id": sid, "name": name, "issue_date": "2025-11-23", "status": "已通過"}])


def test_ready_prefills_and_tracks_application(client, login, monkeypatch):
    login("student1")
    sid = client.get("/api/auth/me").get_json()["user"]["student_id"]
    _approved(monkeypatch, sid, "多益測驗 600 分")
    body = client.get("/api/campus/certs/exemption-reminder").get_json()
    ready = body["ready"]
    assert len(ready) == 1 and ready[0]["application"] is None
    item_id, prefill = ready[0]["apply_item_id"], ready[0]["prefill"]
    assert prefill["exam_name"] == "多益測驗 600 分" and prefill["score"] == "600 分"
    # 同一門課已經能抵免，不再提醒用別的證照抵同一門
    assert all(r["exempts_course"] != ready[0]["exempts_course"] for r in body["data"])

    form = client.get(f"/api/applications/form/{item_id}").get_json()
    stages = [s["name"] for s in form["data"]["stages"]] if "stages" in form.get("data", {}) else str(form)
    assert "導師簽核" in str(stages) and "科主任簽核" in str(stages) and "教務處註冊組審核" in str(stages)

    res = client.post("/api/applications", json={"item_id": item_id, "fields": {**prefill, "phone": "0912-345-678"}})
    assert res.status_code in (200, 201), res.get_json()
    again = client.get("/api/campus/certs/exemption-reminder").get_json()["ready"][0]
    assert again["application"] and again["application"]["status"]


def test_no_ready_without_cert(client, login, monkeypatch):
    login("student1")
    monkeypatch.setattr(certs, "submissions", lambda: [])
    assert client.get("/api/campus/certs/exemption-reminder").get_json()["ready"] == []
