"""12/17 老師意見 7：其他處室的表單在申請與表單清單裡隱藏，但智慧搜尋/表單搜尋要找得到、點得開"""
import app as app_module
from tests.test_im_forms import im_scope  # noqa: F401  (fixture)


def _client(monkeypatch):
    monkeypatch.setattr(app_module, "get_db_connection", lambda: None)
    return app_module.app.test_client()


def test_hidden_office_not_in_default_list(im_scope, monkeypatch):
    c = _client(monkeypatch)
    names = [d["business_name"] for d in c.get("/api/checklists").get_json()["data"]]
    assert "學生課程停修（棄修）申請" not in names
    forms = c.get("/api/campus/forms").get_json()["data"]
    assert forms and not any(f["other_office"] for f in forms)


def test_form_search_finds_other_office(im_scope, monkeypatch):
    c = _client(monkeypatch)
    hits = c.get("/api/campus/forms", query_string={"q": "停修"}).get_json()["data"]
    assert hits and hits[0]["checklist_id"] == 1 and hits[0]["other_office"] is True
    # 本科的照樣找得到，排在其他處室前面
    mixed = c.get("/api/campus/forms", query_string={"q": "申請"}).get_json()["data"]
    flags = [f["other_office"] for f in mixed]
    assert flags == sorted(flags)


def test_single_item_opens_hidden(im_scope, monkeypatch):
    c = _client(monkeypatch)
    res = c.get("/api/checklists", query_string={"item": "1"})
    assert res.status_code == 200
    row = res.get_json()["data"][0]
    assert row["item_id"] == 1 and row["other_office"] is True and row["steps_json"]
    own = c.get("/api/checklists", query_string={"item": "900"}).get_json()["data"][0]
    assert own["other_office"] is False


def test_single_item_validation(im_scope, monkeypatch):
    c = _client(monkeypatch)
    for bad in ("", "abc", "-1", "1;drop", "9999999999"):
        assert c.get("/api/checklists", query_string={"item": bad}).status_code == 400, bad
    assert c.get("/api/checklists", query_string={"item": "123456"}).status_code == 404


def test_assistant_finds_hidden_flow(im_scope, monkeypatch):
    c = _client(monkeypatch)
    res = c.post("/api/assistant/ask", json={"question": "我要停修一門課"})
    assert res.status_code == 200
    body = res.get_json()
    flows = body.get("flows") or body.get("data", {}).get("flows") or []
    assert any(str(f.get("item_id")) == "1" for f in flows), body.keys()


def test_favorite_hidden_form_allowed(im_scope, monkeypatch, client, login):
    monkeypatch.setattr(app_module, "get_db_connection", lambda: None)
    login("student1")
    code = client.get("/api/campus/forms", query_string={"q": "停修"}).get_json()["data"][0]["code"]
    assert client.put("/api/campus/forms/favorites", json={"code": code, "favorite": True}).status_code == 200
    listed = client.get("/api/campus/forms").get_json()["data"]
    assert listed[0]["code"] == code and listed[0]["is_favorite"]  # 收藏過的平常也列在最上面
    assert client.put("/api/campus/forms/favorites", json={"code": "nope", "favorite": True}).status_code == 400
    client.put("/api/campus/forms/favorites", json={"code": code, "favorite": False})
