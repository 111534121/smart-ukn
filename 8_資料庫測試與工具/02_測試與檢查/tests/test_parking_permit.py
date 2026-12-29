"""停車證申請：接在既有「汽機車停車線上申請」項目上的線上表單，導師確認 → 總務處事務組審核"""
import pytest

import applications
from applications.forms import FORMS, in_form_scope

ITEM = {"item_id": 162, "category_id": 9, "category_name": "總務處 事務組", "business_name": "115-1 汽機車停車線上申請（新會員）",
        "steps_json": "[]", "required_docs": "", "office_hours": "", "office_location": "行政大樓 1 樓 總務處",
        "contact_phone": "02-2632-1181", "form_download_url": "/forms/parking_permit_form",
        "system_url": "https://forms.gle/ifYcJmCcDcgt7xua6", "deadline_week_info": "", "related_kb_id": None, "audience": "有駕照之教職員工生"}
GOOD = {"phone": "0912-345-678", "semester": "115 學年度第 2 學期", "vehicle_type": "機車", "plate": "abc-1234",
        "owner": "王小明", "owner_relation": "本人", "member_type": "新會員"}


@pytest.fixture(autouse=True)
def parking_item(monkeypatch):
    base = applications.deps.load_checklists
    monkeypatch.setattr(applications.deps, "load_checklists", lambda: [*base(), ITEM])


def test_form_chain_and_scope(monkeypatch):
    tpl = FORMS["parking_permit_form"]
    assert [s["name"] for s in tpl["signers"]] == ["導師確認", "總務處事務組審核"]
    import applications.forms as forms
    monkeypatch.setattr(forms, "FORM_SCOPE_DEPT", "資訊管理科")
    assert forms.in_form_scope(ITEM)  # 不是資管科也列在前台
    assert not forms.in_form_scope({**ITEM, "form_download_url": "https://forms.gle/x"})


def test_submit_validates_and_starts_chain(client, login):
    login("student1")
    form = client.get("/api/applications/form/162").get_json()
    assert "導師確認" in str(form) and "總務處事務組審核" in str(form)
    bad = lambda **kw: client.post("/api/applications", json={"item_id": 162, "fields": {**GOOD, **kw}})
    assert "車種" in bad(vehicle_type="腳踏車").get_json()["message"]
    assert "車牌" in bad(plate="一二三").get_json()["message"]
    assert "會員" in bad(member_type="VIP").get_json()["message"]
    res = client.post("/api/applications", json={"item_id": 162, "fields": GOOD})
    assert res.status_code == 201, res.get_json()
    assert "導師確認" in res.get_json()["message"]
    app = res.get_json()["data"]
    assert app["fields"]["plate"] == "ABC-1234"
    assert client.post("/api/applications", json={"item_id": 162, "fields": GOOD}).status_code == 409  # 審核中不能重複送
