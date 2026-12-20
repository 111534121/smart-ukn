"""「記住我」與閒置登出 (12/20 確認)：勾了＝自己的電腦，30 天內保持登入；沒勾＝17 分鐘閒置登出、關掉瀏覽器要重新登入。
畫面上的 15 分鐘提醒在 test_page_kit.js。"""
import time

import pytest

import app as app_module
from tests.test_secure_docs import get_code, isolated, submitted_scholarship_doc, verify  # noqa: F401  (isolated：每次清掉示範申請)


def sign_in(client, remember=None, username="student1"):
    body = {"username": username, "password": "123456"}
    if remember is not None:
        body["remember"] = remember
    res = client.post("/api/auth/login", json=body)
    assert res.status_code == 200
    return next(h for h in res.headers.getlist("Set-Cookie") if h.startswith("session="))


def me(client):
    return client.get("/api/auth/me").get_json()


@pytest.fixture
def clock(monkeypatch):
    """clock(分鐘)：時間往後走"""
    real, shift = time.time, [0]
    monkeypatch.setattr(time, "time", lambda: real() + shift[0])

    def forward(minutes):
        shift[0] += minutes * 60
    return forward


def test_remember_keeps_login_30_days(client, clock):
    cookie = sign_in(client, True)
    assert "Expires=" in cookie  # 存在電腦裡，關掉瀏覽器還在
    assert app_module.app.permanent_session_lifetime.days == 30
    assert me(client)["remember"] is True
    for days in (1, 28):
        clock(days * 24 * 60)
        assert me(client)["is_authenticated"] is True  # 閒置再久也不登出


@pytest.mark.parametrize("remember", [False, None])
def test_without_remember_is_browser_session_and_idles_out(client, clock, remember):
    cookie = sign_in(client, remember)
    assert "Expires=" not in cookie and "Max-Age" not in cookie  # 關掉瀏覽器就失效
    assert me(client)["remember"] is False
    clock(16)
    assert me(client)["is_authenticated"] is True
    clock(16)  # 中間有動作就重新算
    assert me(client)["is_authenticated"] is True
    clock(18)
    assert me(client)["is_authenticated"] is False
    assert client.get("/api/student/dashboard").status_code == 401


def test_login_page_defaults_to_not_remembered(client):
    html = client.get("/login").get_data(as_text=True)
    box = html[html.index('id="mRemember"'):]
    assert "checked" not in box[:box.index(">")]
    assert "公用電腦請勿勾選" in box[:500]


@pytest.mark.parametrize("remember", [True, False])
def test_original_document_always_needs_code(client, login, remember):
    doc_id = submitted_scholarship_doc(client, login)
    sign_in(client, remember, "staff1")
    assert client.get(f"/api/secure-docs/{doc_id}/original/0").status_code == 403
    assert verify(client, doc_id, get_code(client, doc_id)).status_code == 200
    assert client.get(f"/api/secure-docs/{doc_id}/original/0").status_code == 200
