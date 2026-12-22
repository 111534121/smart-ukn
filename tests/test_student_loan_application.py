"""就學貸款線上申請 (比照低收入戶線上申請)

1. 設定 API、空白表單、前端分頁存在
2. 欄位防呆：學期、銀行、金額 (整數、範圍)、貸款項目、所得級距、電話格式、切結
3. 對保單、撥款通知書必附；檔頭不符擋下；附件一律存成 secure_docs 遮蔽版
4. 權限：申請人、綁定家長看得到；別的學生 404；行政人員審核 (課外活動組審對保單、改繳費單) 到完成
5. 退回走①互動服務的退件原因與留言串；退回後可重送；審核中不能重複送
"""
import io

import pytest

import secure_docs
from doc_samples import PDF as PDF_BYTES


def _login(client, role, username, full_name, student_id=None, advised_class=None, office=None):
    with client.session_transaction() as sess:
        sess.clear()
        sess.update({"username": username, "role": role, "full_name": full_name})
        if student_id:
            sess["student_id"] = student_id
        if advised_class:
            sess["advised_class"] = advised_class
        if office:
            sess["office"] = office


def form(**overrides):
    data = {
        "semester": "115 學年度第 1 學期", "loan_bank": "臺北富邦銀行", "loan_amount": "45,000",
        "loan_items": ["學雜費", "住宿費"], "income_level": "120 萬元以下（全額補貼利息）",
        "phone": "0912-345-678", "guardian_name": "王大明", "guardian_relation": "父親", "guardian_phone": "0911222333",
        "data_confirm": "1", "note": "減免後金額",
        "loan_contract": (io.BytesIO(PDF_BYTES), "對保單.pdf"),
        "disbursement_notice": (io.BytesIO(PDF_BYTES), "撥款通知書.pdf"),
    }
    data.update(overrides)
    return {k: v for k, v in data.items() if v is not None}


def submit(client, **overrides):
    return client.post("/api/applications/student-loan", data=form(**overrides), content_type="multipart/form-data")


def student(client):
    _login(client, "學生", "student1", "王小明", student_id="S112001")


def test_config_form_and_tab(client):
    assert client.get("/forms/student_loan_form").status_code == 200
    assert b'id="tab-studentloan"' in client.get("/").data
    cfg = client.get("/api/applications/student-loan/config").get_json()
    assert cfg["requires_login"] is True and cfg["can_apply"] is False
    student(client)
    cfg = client.get("/api/applications/student-loan/config").get_json()
    assert cfg["can_apply"] is True and len(cfg["stages"]) == 3  # 送出 → 課外活動組 → 完成
    assert cfg["options"]["banks"][0] == "臺北富邦銀行" and cfg["phone"].endswith("分機 422")


@pytest.mark.parametrize("override, word", [
    ({"semester": "100 學年度"}, "學期"),
    ({"loan_bank": "隨便銀行"}, "承貸銀行"),
    ({"loan_amount": "四萬五"}, "整數"),
    ({"loan_amount": "500"}, "之間"),
    ({"loan_amount": "999999"}, "之間"),
    ({"loan_items": None}, "貸款項目"),
    ({"loan_items": ["學雜費", "買手機"]}, "不在清單"),
    ({"income_level": "很多"}, "所得"),
    ({"guardian_name": "王"}, "姓名"),
    ({"guardian_relation": "朋友"}, "關係"),
    ({"phone": "abc"}, "電話"),
    ({"guardian_phone": "12345"}, "電話"),
    ({"note": "字" * 301}, "300"),
    ({"data_confirm": None}, "切結"),
    ({"loan_contract": None}, "對保單"),
    ({"disbursement_notice": None}, "撥款通知書"),
    ({"loan_contract": (io.BytesIO(b"not a pdf"), "對保單.pdf")}, "不是真的"),
    ({"loan_contract": (io.BytesIO(PDF_BYTES), "對保單.exe")}, "格式"),
])
def test_validation(client, override, word):
    student(client)
    res = submit(client, **override)
    assert res.status_code == 400 and word in res.get_json()["message"], res.get_json()


def test_only_student_can_submit(client):
    assert submit(client).status_code == 401
    _login(client, "家長", "parent1", "王大明", student_id="S112001")
    assert submit(client).status_code == 403
    _login(client, "老師", "teacher1", "彭賞鈺 老師", advised_class="資管五忠")
    assert submit(client).status_code == 403


def test_end_to_end_secure_docs_review_and_reject(client):
    student(client)
    res = submit(client)
    assert res.status_code == 201, res.get_json()
    app = res.get_json()["data"]
    assert app["form_code"] == "student_loan_form" and app["fields"]["loan_amount"] == "45000"
    assert app["fields"]["loan_items"] == "學雜費、住宿費"
    assert [f["label"] for f in app["files"]] == ["就學貸款對保單", "撥款通知書"]
    assert all(f.get("secure_doc") and f.get("redacted") for f in app["files"])  # 原件加密、只給遮蔽版
    doc = secure_docs.get_doc(app["files"][0]["secure_doc"])
    assert doc["status"] == secure_docs.ATTACHED and doc["context"] == {"kind": "application", "id": app["id"]}
    assert submit(client).status_code == 409  # 審核中不能重複送

    assert client.get(f"/api/applications/{app['id']}/files/0").status_code == 200
    _login(client, "家長", "parent1", "王大明", student_id="S112001")
    assert any(a["id"] == app["id"] for a in client.get("/api/applications/student-loan/config").get_json()["applications"])
    _login(client, "學生", "student2", "李美華", student_id="S112002")
    assert client.get(f"/api/applications/{app['id']}/files/0").status_code == 404
    assert client.get("/api/applications/student-loan/config").get_json()["applications"] == []

    # 課外活動組退回 → 原因寫進留言串 → 學生重送
    _login(client, "行政人員", "staff1", "周立威")
    assert client.post(f"/api/applications/{app['id']}/review", json={"action": "reject", "note": "對保單金額與本表不符"}).status_code == 200
    student(client)
    thread = client.get(f"/api/threads/application/{app['id']}").get_json()["data"]
    assert "對保單金額與本表不符" in thread["comments"][-1]["text"]
    res = submit(client)
    assert res.status_code == 201
    new_id = res.get_json()["data"]["id"]

    # 課外組核准 → 完成
    _login(client, "行政人員", "staff1", "周立威")
    for _ in range(1):
        assert client.post(f"/api/applications/{new_id}/review", json={"action": "approve", "note": "OK"}).status_code == 200
    student(client)
    mine = client.get("/api/applications/student-loan/config").get_json()["applications"]
    assert next(a for a in mine if a["id"] == new_id)["status"] == "已完成"
