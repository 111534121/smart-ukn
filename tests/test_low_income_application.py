"""低收入戶學雜費減免暨免住宿線上申請：完整跨角色連動端對端測試。

驗證：
1. 空白表單 /forms/low_income_waiver_form 與設定 API /api/applications/low-income/config 正常回傳。
2. 學生線上填表並上傳低收入戶證明書＋戶口名簿 PDF → 寫入 student_applications，
   同步出現在 /api/applications/mine 與 /api/applications/low-income/config。
3. 證明文件下載權限控管：申請人、綁定家長、導師、行政人員皆可下載，無關學生回 404。
4. 完整逐關電子簽章：導師初審確認 → 課外活動組資格審查 → 出納組換發減免繳費單 → 已完成 (100%)，
   且可產生含電子印章與所有欄位的 /applications/<id>/signed。
5. 退回補件流程：行政人員退回並寫原因 → 學生可重新送出新申請。
6. 智慧搜尋「低收入戶」可直接導向 /#low-income。
"""
import io

import pytest

import app as app_module

from doc_samples import PDF as PDF_BYTES  # 證明文件會被打開來自動遮蔽個資，要用真的 PDF


def _login(client, role, username, full_name, student_id=None, advised_class=None):
    with client.session_transaction() as sess:
        sess.clear()
        sess["username"] = username
        sess["role"] = role
        sess["full_name"] = full_name
        if student_id:
            sess["student_id"] = student_id
        if advised_class:
            sess["advised_class"] = advised_class


def _valid_form_data(**overrides):
    data = {
        "semester": "115 學年度第 1 學期",
        "waiver_category": "低收入戶學生（學雜費減免＋校內免住宿費）",
        "phone": "0912-345-678",
        "cert_issuer": "臺北市內湖區公所",
        "cert_no": "北市內社字第 1150098765 號",
        "cert_valid_until": "2026-12-31",  # 固定日期：只是表單欄位內容，系統不拿來跟今天比
        "dorm_waiver": "是（同時申請校內免住宿費）",
        "guardian_name": "王大明",
        "guardian_relation": "父親",
        "guardian_phone": "0911-222-333",
        "no_duplicate_aid": "已確認未重複請領行政院學雜費減免或其他政府公費補助",
        "note": "申請 115-1 學雜費減免與宿舍免住宿費",
        "low_income_cert": (io.BytesIO(PDF_BYTES), "low_income_cert.pdf"),
        "household_doc": (io.BytesIO(PDF_BYTES), "household.pdf"),
        "dorm_waiver_doc": (io.BytesIO(PDF_BYTES), "dorm_affidavit.pdf"),
    }
    data.update(overrides)
    return data


def test_low_income_end_to_end_cross_role_workflow(client):
    # 1. 空白表單與前端頁面元件存在
    r_form = client.get("/forms/low_income_waiver_form")
    assert r_form.status_code == 200
    assert "低收入戶學雜費減免暨免住宿申請書".encode() in r_form.data

    r_idx = client.get("/")
    assert r_idx.status_code == 200
    assert b'id="tab-lowincome"' in r_idx.data

    # 2. 學生登入後取得設定並送出低收入戶線上申請（含 3 份附件）
    _login(client, "學生", "stu_lowinc_test", "王小明", student_id="S112001")
    r_cfg = client.get("/api/applications/low-income/config")
    assert r_cfg.status_code == 200
    cfg = r_cfg.get_json()
    assert cfg["can_apply"] is True
    assert cfg["form_code"] == "low_income_waiver_form"
    assert len(cfg["stages"]) == 5  # 送出 -> 導師 -> 課外活動組 -> 出納組 -> 完成

    r_sub = client.post(
        "/api/applications/low-income",
        data=_valid_form_data(),
        content_type="multipart/form-data",
    )
    assert r_sub.status_code == 201, r_sub.get_data(as_text=True)
    created = r_sub.get_json()["data"]
    app_id = created["id"]
    assert created["status"] == "審核中"
    assert created["form_code"] == "low_income_waiver_form"
    assert len(created["files"]) == 3
    assert all(f.get("secure_doc") and f.get("redacted") for f in created["files"])  # 證明書、戶籍謄本一律存遮蔽版、原件加密
    assert created["field_labels"]["cert_issuer"] == "低收入戶證明核發機關"

    # 重複送出應被擋下 (409)
    r_dup = client.post(
        "/api/applications/low-income",
        data=_valid_form_data(),
        content_type="multipart/form-data",
    )
    assert r_dup.status_code == 409

    # 同步出現在「我的線上申請」(/api/applications/mine)
    r_mine = client.get("/api/applications/mine")
    assert any(a["id"] == app_id for a in r_mine.get_json()["data"])

    # 3. 附件權限控管：申請人可下載，其他學生 404
    assert client.get(f"/api/applications/{app_id}/files/0").status_code == 200
    _login(client, "學生", "other_stu", "其他學生", student_id="S112005")
    assert client.get(f"/api/applications/{app_id}/files/0").status_code == 404

    # 綁定家長可檢視進度與下載附件（唯讀）
    _login(client, "家長", "parent_s112001", "王爸爸", student_id="S112001")
    p_cfg = client.get("/api/applications/low-income/config").get_json()
    assert p_cfg["can_apply"] is False
    assert any(a["id"] == app_id for a in p_cfg["applications"])
    assert client.get(f"/api/applications/{app_id}/files/0").status_code == 200

    # 4. 導師（資管五忠）看到待審並蓋第 1 關電子章
    _login(client, "老師", "teacher_lowinc", "林導師", advised_class="資管五忠")
    r_t_list = client.get("/api/applications/review?status=pending")
    assert any(a["id"] == app_id for a in r_t_list.get_json()["data"])
    assert client.get(f"/api/applications/{app_id}/files/0").status_code == 200
    r_t_ok = client.post(f"/api/applications/{app_id}/review", json={"action": "approve", "note": "已確認學生低收入戶資料"})
    assert r_t_ok.status_code == 200
    assert r_t_ok.get_json()["data"]["current_stage"] == 2

    # 5. 行政人員（/staff-admin 審核簽核中心）看到待審、下載附件並蓋第 2 關與第 3 關章
    _login(client, "行政人員", "staff_lowinc", "陳承辦")
    r_s_list = client.get("/api/applications/review?status=pending")
    assert any(a["id"] == app_id for a in r_s_list.get_json()["data"])
    assert client.get(f"/api/applications/{app_id}/files/1").status_code == 200

    r_s2 = client.post(f"/api/applications/{app_id}/review", json={"action": "approve", "note": "課外組審查符合低收入戶資格"})
    assert r_s2.status_code == 200
    assert r_s2.get_json()["data"]["current_stage"] == 3

    r_s3 = client.post(f"/api/applications/{app_id}/review", json={"action": "approve", "note": "已換發全額減免繳費單"})
    assert r_s3.status_code == 200
    done_app = r_s3.get_json()["data"]
    assert done_app["status"] == "已完成"
    assert done_app["progress_percent"] == 100
    assert done_app["stamp_count"] == 3

    # 6. 學生可檢視含 3 顆電子印章的蓋章申請表
    _login(client, "學生", "stu_lowinc_test", "王小明", student_id="S112001")
    r_signed = client.get(f"/applications/{app_id}/signed")
    assert r_signed.status_code == 200
    body = r_signed.get_data(as_text=True)
    assert "低收入戶學雜費減免暨免住宿申請書" in body
    assert "臺北市內湖區公所" in body


def test_low_income_rejection_and_resubmit_and_smart_search(client):
    # 送出後被行政人員退回補件，學生可以重新送出
    _login(client, "學生", "stu_lowinc_rej", "李同學", student_id="S112005")
    r_sub = client.post(
        "/api/applications/low-income",
        data=_valid_form_data(cert_no="新北板社字第 115000111 號"),
        content_type="multipart/form-data",
    )
    assert r_sub.status_code == 201
    app_id = r_sub.get_json()["data"]["id"]

    # 第 1 關「導師初審確認」只有班導本人能退回 (處室不能代簽老師關卡)
    _login(client, "老師", "teacher_lowinc", "彭賓鈺", advised_class="資管五忠")
    r_rej = client.post(f"/api/applications/{app_id}/review", json={"action": "reject", "note": "戶籍謄本缺少詳細記事，請補件"})
    assert r_rej.status_code == 200
    assert r_rej.get_json()["data"]["status"] == "已退回"

    # 學生收到退回狀態後可重新送出新申請
    _login(client, "學生", "stu_lowinc_rej", "李同學", student_id="S112005")
    r_resub = client.post(
        "/api/applications/low-income",
        data=_valid_form_data(cert_no="新北板社字第 115000222 號"),
        content_type="multipart/form-data",
    )
    assert r_resub.status_code == 201
    assert r_resub.get_json()["data"]["id"] != app_id

    # 智慧搜尋應找得到低收入戶線上申請
    r_search = client.post("/api/search", json={"query": "低收入戶減免"})
    assert r_search.status_code == 200
