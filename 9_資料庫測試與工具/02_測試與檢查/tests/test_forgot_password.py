# -*- coding: utf-8 -*-
"""
忘記密碼請求測試 (test_forgot_password.py)

驗收目標：
1. 登入頁可公開送出忘記密碼請求 (不需登入)，不管帳號存不存在都回覆同樣訊息 (避免帳號列舉)
2. 系統管理員可在後台看到待處理清單，查得到對應使用者時附帶姓名與角色
3. 非系統管理員不能查看或處理這些請求
4. 標記已處理後，該筆請求就不再出現在待處理清單
5. 同一 IP 短時間內送出太多次會被節流 (429)
"""

import admin_core
import admin_db
import pytest


@pytest.fixture(autouse=True)
def isolate_admin_db(monkeypatch, tmp_path):
    monkeypatch.setattr(admin_db, "SQLITE_DB_PATH", str(tmp_path / "admin_core.sqlite3"))
    monkeypatch.setattr(admin_db, "_get_mysql_conn", lambda: None)
    admin_db.init_sqlite_schema()
    admin_core._forgot_pwd_attempts.clear()  # 節流計數是模組全域的，每個測試重置，避免測試互相影響


def test_forgot_password_requires_account(client):
    res = client.post("/api/account/forgot-password", json={})
    assert res.status_code == 400


def test_forgot_password_known_account_matched_in_admin_list(client, login):
    res = client.post("/api/account/forgot-password", json={"account": "student1"})
    assert res.status_code == 201
    generic_message = res.get_json()["message"]

    login("admin", "admin123")
    pending = client.get("/api/admin/password-reset-requests?status=pending").get_json()["data"]
    assert len(pending) == 1
    assert pending[0]["account"] == "student1"
    assert pending[0]["matched_username"] == "student1"
    assert pending[0]["matched_full_name"]

    # 查無帳號時應回覆同一句話，不能透漏帳號是否存在
    client.post("/api/auth/logout")
    res2 = client.post("/api/account/forgot-password", json={"account": "沒有這個帳號xyz"})
    assert res2.status_code == 201
    assert res2.get_json()["message"] == generic_message


def test_forgot_password_unknown_account_not_matched(client, login):
    client.post("/api/account/forgot-password", json={"account": "沒有這個帳號xyz"})
    login("admin", "admin123")
    pending = client.get("/api/admin/password-reset-requests?status=pending").get_json()["data"]
    assert len(pending) == 1
    assert pending[0]["matched_user_id"] is None
    assert not pending[0]["matched_full_name"]


def test_forgot_password_requests_require_sys_admin(client, login):
    client.post("/api/account/forgot-password", json={"account": "student1"})

    # 未登入：拒絕
    assert client.get("/api/admin/password-reset-requests").status_code in (401, 403)

    # 學生登入：非系統管理員，拒絕
    login("student1")
    assert client.get("/api/admin/password-reset-requests").status_code == 403


def test_resolve_request_removes_it_from_pending(client, login):
    client.post("/api/account/forgot-password", json={"account": "student1"})
    login("admin", "admin123")
    pending = client.get("/api/admin/password-reset-requests?status=pending").get_json()["data"]
    request_id = pending[0]["request_id"]

    res = client.post(f"/api/admin/password-reset-requests/{request_id}/resolve")
    assert res.status_code == 200

    pending_after = client.get("/api/admin/password-reset-requests?status=pending").get_json()["data"]
    assert pending_after == []
    resolved = client.get("/api/admin/password-reset-requests?status=resolved").get_json()["data"]
    assert resolved[0]["request_id"] == request_id


def test_resolve_unknown_request_404(client, login):
    login("admin", "admin123")
    res = client.post("/api/admin/password-reset-requests/999999/resolve")
    assert res.status_code == 404


def test_forgot_password_rate_limited_per_ip(client):
    for _ in range(admin_core.FORGOT_PWD_RATE_LIMIT):
        res = client.post("/api/account/forgot-password", json={"account": "student1"})
        assert res.status_code == 201
    res = client.post("/api/account/forgot-password", json={"account": "student1"})
    assert res.status_code == 429
