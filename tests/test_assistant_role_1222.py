"""12/22：cs (資管科助，資料庫帳號) 登入後進科助工作台；不能進系統管理後台、不能用行政人員專屬 API"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import app as app_module  # noqa: E402

PUBLIC = {"X-Forwarded-For": "203.0.113.5"}  # 模擬從公開網址 (ngrok) 進來


def client_as(username, role, user_id):
    c = app_module.app.test_client()
    with c.session_transaction() as s:
        s.update(user_id=user_id, username=username, role=role, full_name=username, is_active=1)
    return c


def test_cs_lands_on_assistant_workbench_not_admin():
    c = client_as("cs", "科助", 213)
    for page in ("/", "/admin", "/admin-core", "/staff-admin"):
        r = c.get(page, headers=PUBLIC)
        assert r.status_code == 302 and r.headers["Location"].endswith("/im-office.html"), page
    with app_module.app.test_request_context():
        from flask import session
        session.update(role="科助", username="cs")
        assert app_module.staff_landing() == "/im-office.html"


def test_cs_blocked_from_admin_apis():
    c = client_as("cs", "科助", 213)
    for url in ("/api/admin/audit-logs", "/api/admin/users", "/api/admin/maintenance"):
        assert c.get(url, headers=PUBLIC).status_code == 403, url


def test_cs_can_use_workbench_from_public_url():
    c = client_as("cs", "科助", 213)
    for url in ("/api/im-office/roster?include=advisors", "/api/internship/summary", "/api/internship/sites", "/api/projects/midterms"):
        assert c.get(url, headers=PUBLIC).status_code == 200, url


def test_passwordless_demo_assistant_stays_local_only():
    c = client_as("cs", "科助示範", -91001)
    assert c.get("/api/im-office/roster", headers=PUBLIC).status_code == 403


def test_admin_page_guard():
    anon = app_module.app.test_client()
    assert anon.get("/admin").headers["Location"].endswith("/login")
    assert client_as("student1", "學生", 1).get("/admin").headers["Location"].endswith("/")
    assert client_as("admin", "系統管理員", 1).get("/admin").status_code == 200
    staff = client_as("staff1", "行政人員", 2)
    assert staff.get("/admin").headers["Location"].endswith("/staff-admin")
    assert staff.get("/api/admin/audit-logs").status_code == 200  # 行政人員照舊


def test_other_department_assistant_goes_to_case_workbench():
    c = client_as("demo_assistant_nur", "科助", 300)
    assert c.get("/").headers["Location"].endswith("/admin-workbench")
