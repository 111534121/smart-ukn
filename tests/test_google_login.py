"""
用 Google 帳號登入 (先綁定再用)：不連 Google，exchange_code 換成假的回應
"""
from urllib.parse import parse_qs, urlparse

import pytest

import google_login


@pytest.fixture
def google(monkeypatch):
    monkeypatch.setenv("GOOGLE_CLIENT_ID", "test-client.apps.googleusercontent.com")
    monkeypatch.setenv("GOOGLE_CLIENT_SECRET", "secret")
    who = {"identity": {"sub": "g-111", "email": "student.two@gmail.com"}}
    monkeypatch.setattr(google_login, "exchange_code", lambda code, uri: who["identity"] if code == "good" else None)
    return who


def go_google(client, mode="login", code="good"):
    """按按鈕 → 跳 Google → 帶著 state 回來"""
    res = client.get(f"/auth/google/start?mode={mode}")
    assert res.status_code == 302 and res.headers["Location"].startswith(google_login.AUTH_URL), res.headers.get("Location")
    q = parse_qs(urlparse(res.headers["Location"]).query)
    assert q["redirect_uri"] == ["http://localhost/auth/google/callback"] and q["scope"] == ["openid email"]
    return client.get(f"/auth/google/callback?code={code}&state={q['state'][0]}")


def message(res, key="google_error"):
    return parse_qs(urlparse(res.headers["Location"]).query).get(key, [""])[0]


def test_not_configured_shows_message(client, monkeypatch):
    monkeypatch.delenv("GOOGLE_CLIENT_ID", raising=False)
    assert client.get("/api/auth/google/status").get_json()["enabled"] is False
    res = client.get("/auth/google/start")
    assert res.status_code == 302 and "還沒設定" in message(res)


def test_unlinked_google_account_cannot_login(client, google):
    res = go_google(client)
    assert "還沒綁定" in message(res) and "st***@gmail.com" in message(res)
    assert client.get("/api/auth/me").get_json()["user"] is None


def test_link_then_login_with_google(client, login, google):
    login("student2")
    res = go_google(client, mode="link")
    assert res.headers["Location"].startswith("/?") and res.headers["Location"].endswith("#tab-allservices")
    assert message(res, "google_linked") == "st***@gmail.com"
    linked = client.get("/api/auth/google/status").get_json()["linked"]
    assert linked["email"] == "st***@gmail.com"
    # 登出後直接用 Google 登入
    client.post("/api/auth/logout")
    res = go_google(client)
    assert res.status_code == 302 and res.headers["Location"] == "/"
    me = client.get("/api/auth/me").get_json()
    assert me["user"]["username"] == "student2" and me["user"]["student_id"] == "S112002"


def test_one_google_account_cannot_be_bound_to_two_users(client, login, google):
    login("student2")
    go_google(client, mode="link")
    client.post("/api/auth/logout")
    login("student1")
    res = go_google(client, mode="link")
    assert "已經綁定其他帳號" in message(res)
    assert client.get("/api/auth/google/status").get_json()["linked"] is None


def test_unlink(client, login, google):
    login("student2")
    go_google(client, mode="link")
    assert client.post("/api/auth/google/unlink").status_code == 200
    assert client.post("/api/auth/google/unlink").status_code == 404
    client.post("/api/auth/logout")
    assert "還沒綁定" in message(go_google(client))


def test_state_must_match_and_link_needs_login(client, login, google):
    login("student2")
    client.get("/auth/google/start?mode=link")
    res = client.get("/auth/google/callback?code=good&state=forged")
    assert "連結無效" in message(res)
    assert client.get("/api/auth/google/status").get_json()["linked"] is None
    client.post("/api/auth/logout")
    res = client.get("/auth/google/start?mode=link")
    assert res.headers["Location"].startswith("/login") and "請先用學號登入" in message(res)
    assert client.post("/api/auth/google/unlink").status_code == 401


def test_google_failure_and_cancel(client, google):
    assert "無法向 Google 確認身分" in message(go_google(client, code="bad"))
    client.get("/auth/google/start")
    assert "已取消" in message(client.get("/auth/google/callback?error=access_denied"))


def test_verified_identity_checks_audience_issuer_and_email(monkeypatch):
    monkeypatch.setenv("GOOGLE_CLIENT_ID", "mine")
    good = {"aud": "mine", "iss": "https://accounts.google.com", "email_verified": "true", "sub": "1", "email": "a@b.c"}
    assert google_login.verified_identity(good) == {"sub": "1", "email": "a@b.c"}
    for bad in ({**good, "aud": "someone-else"}, {**good, "iss": "evil.com"}, {**good, "email_verified": "false"}, None):
        assert google_login.verified_identity(bad) is None


def test_login_page_has_google_button(client):
    html = client.get("/login").get_data(as_text=True)
    assert 'id="googleLoginBtn"' in html and "使用 Google 帳號登入" in html
