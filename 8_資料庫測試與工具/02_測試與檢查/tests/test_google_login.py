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


# ---------- 學校 Google 信箱直接登入 (不用先綁定) ----------

def test_school_student_email_logs_in_directly(client, google):
    google["identity"] = {"sub": "g-school-1", "email": "S112002@stu.ukn.edu.tw", "hd": "ukn.edu.tw"}
    res = go_google(client)
    assert res.status_code == 302 and res.headers["Location"] == "/"
    me = client.get("/api/auth/me").get_json()["user"]
    assert me["student_id"] == "S112002" and me["role"] == "學生"
    # 第一次登入順便綁定：之後同一個 Google 帳號直接用綁定登入
    assert google_login._bindings()["g-school-1"]["username"] == "student2"


def test_school_staff_email_logs_in_but_not_admin(client, google):
    google["identity"] = {"sub": "g-school-2", "email": "teacher1@ukn.edu.tw", "hd": "ukn.edu.tw"}
    go_google(client)
    assert client.get("/api/auth/me").get_json()["user"]["username"] == "teacher1"
    client.post("/api/auth/logout")
    google["identity"] = {"sub": "g-school-3", "email": "admin@ukn.edu.tw", "hd": "ukn.edu.tw"}
    res = go_google(client)
    assert "還沒綁定" in message(res)  # 管理員一定要先綁定
    assert client.get("/api/auth/me").get_json()["user"] is None


@pytest.mark.parametrize("identity", [
    {"sub": "x1", "email": "s112002@stu.ukn.edu.tw"},                         # 沒有 hd：自己註冊的一般 Google 帳號
    {"sub": "x2", "email": "s112002@stu.ukn.edu.tw", "hd": "evil.edu.tw"},    # 別的 Workspace
    {"sub": "x3", "email": "s112002@gmail.com", "hd": "ukn.edu.tw"},          # 不是學校網域
    {"sub": "x4", "email": "s999999@stu.ukn.edu.tw", "hd": "ukn.edu.tw"},     # 系統裡沒有這個學號
    {"sub": "x5", "email": "student2@stu.ukn.edu.tw", "hd": "ukn.edu.tw"},    # @ 前面不是學號
    {"sub": "x6", "email": "student1@ukn.edu.tw", "hd": "ukn.edu.tw"},        # 教職員網域但對到的是學生帳號
])
def test_not_school_account_cannot_login(client, google, identity):
    google["identity"] = identity
    res = go_google(client)
    assert "還沒綁定" in message(res)
    assert client.get("/api/auth/me").get_json()["user"] is None


def test_school_mapping_can_be_turned_off(client, google, monkeypatch):
    monkeypatch.setenv("GOOGLE_STUDENT_DOMAINS", "")
    google["identity"] = {"sub": "g-off", "email": "s112002@stu.ukn.edu.tw", "hd": "ukn.edu.tw"}
    assert "還沒綁定" in message(go_google(client))


def test_verified_identity_keeps_hosted_domain(monkeypatch):
    monkeypatch.setenv("GOOGLE_CLIENT_ID", "mine")
    info = {"aud": "mine", "iss": "accounts.google.com", "email_verified": "true", "sub": "1", "email": "a@stu.ukn.edu.tw", "hd": "UKN.edu.tw"}
    assert google_login.verified_identity(info)["hd"] == "ukn.edu.tw"


# ---------- 訪客用 Google 登入 (12/22)：任何 Google 帳號都行，但只有訪客身分 ----------

def go_google_visitor(client, code="good"):
    res = client.get("/auth/google/start?mode=visitor")
    assert res.status_code == 302 and res.headers["Location"].startswith(google_login.AUTH_URL)
    q = parse_qs(urlparse(res.headers["Location"]).query)
    assert q["scope"] == ["openid email profile"]
    return client.get(f"/auth/google/callback?code={code}&state={q['state'][0]}")


def test_google_visitor_login_gives_visitor_role_only(client, google):
    import app as app_module
    google["identity"] = {"sub": "g-visitor", "email": "someone.new@gmail.com", "name": "王小明"}
    res = go_google_visitor(client)
    assert res.status_code == 302 and res.headers["Location"] == "/"
    user = client.get("/api/auth/me").get_json()["user"]
    assert user["role"] == "訪客" and user["visitor_name"] == "王小明" and user["visitor_type"] == "一般訪客"
    assert user.get("student_id") in (None, "")
    # 訪客不能看的照樣擋
    assert client.get("/api/student/retake-recommendations").status_code == 403
    assert client.get("/api/admin/visitor-logs").status_code == 403
    # 有記訪客紀錄，信箱遮過、不存 Google 編號
    row = next(v for v in app_module.DEMO_VISITOR_LOGS if v["visitor_name"] == "王小明")
    assert "so***@gmail.com" in row["purpose"] and "someone.new" not in str(row) and "g-visitor" not in str(row)
    # 訪客登入不會順便綁定
    assert "g-visitor" not in google_login._bindings()


def test_google_visitor_with_bound_student_account_is_still_visitor(client, login, google):
    login("student2")
    go_google(client, mode="link")
    client.post("/api/auth/logout")
    res = go_google_visitor(client)
    assert res.headers["Location"] == "/"
    user = client.get("/api/auth/me").get_json()["user"]
    assert user["role"] == "訪客" and user["username"].startswith("visitor_")
    assert client.get("/api/student/retake-recommendations").status_code == 403


def test_google_visitor_school_mail_is_still_visitor(client, google):
    google["identity"] = {"sub": "g-school", "email": "s112002@stu.ukn.edu.tw", "hd": "stu.ukn.edu.tw"}
    go_google_visitor(client)
    user = client.get("/api/auth/me").get_json()["user"]
    assert user["role"] == "訪客" and user["visitor_name"] == "s112002"


def test_google_visitor_errors_return_to_visitor_tab(client, google):
    res = go_google_visitor(client, code="bad")
    loc = res.headers["Location"]
    assert loc.startswith("/login?tab=visitor&") and "無法向 Google 確認身分" in message(res)
    assert client.get("/api/auth/me").get_json()["user"] is None


def test_google_visitor_blocked_in_maintenance(client, google, monkeypatch):
    import campus.common as common
    monkeypatch.setattr(common, "is_maintenance_mode", lambda: True)
    res = go_google_visitor(client)
    assert res.headers["Location"].startswith("/login?tab=visitor&")
    assert client.get("/api/auth/me").get_json()["user"] is None


def test_school_mail_with_numeric_student_id_logs_in_directly(client, google, monkeypatch):
    """12/22：康寧學號是 9 碼數字，學號@stu.ukn.edu.tw 要能直接登入 (以前只認英文字母開頭的學號)"""
    import app as app_module
    record = app_module.load_login_user("student2")
    seen = {}

    def find(sid):
        seen["sid"] = sid
        return record if sid == "111534130" else None
    monkeypatch.setattr(google_login.deps, "find_student_user", find)
    google["identity"] = {"sub": "g-num", "email": "111534130@stu.ukn.edu.tw", "hd": "stu.ukn.edu.tw"}
    res = go_google(client)
    assert seen["sid"] == "111534130"
    assert res.status_code == 302 and res.headers["Location"] == "/", res.headers["Location"]
    assert client.get("/api/auth/me").get_json()["user"]["username"] == "student2"


def test_school_mail_rejects_non_student_id_local_part(client, google):
    google["identity"] = {"sub": "g-x", "email": "someone@stu.ukn.edu.tw", "hd": "stu.ukn.edu.tw"}
    assert "還沒綁定" in message(go_google(client))
