# -*- coding: utf-8 -*-
"""系統維護模式測試 (test_maintenance_mode.py)

驗收目標：
1. 只有系統管理員/管理員可以查詢與切換維護模式
2. 開啟後一般帳號 (學生/老師/行政人員) 都不能登入，訪客登記也會暫停
3. 系統管理員/管理員不受影響，才有辦法登入把它關掉，不會把自己鎖在外面
4. 關閉後恢復正常登入
"""


def test_maintenance_requires_sys_admin(client, login):
    assert client.get("/api/admin/maintenance").status_code == 401
    login("student1")
    assert client.get("/api/admin/maintenance").status_code == 403
    assert client.post("/api/admin/maintenance", json={"enabled": True}).status_code == 403


def test_enable_blocks_normal_login_but_not_admin(client, login):
    login("admin", "123456")
    res = client.post("/api/admin/maintenance", json={"enabled": True, "message": "今晚 22:00 系統升級"})
    assert res.status_code == 200
    assert "開啟" in res.get_json()["message"]
    client.post("/api/auth/logout")

    # 一般帳號擋下來，訊息要是管理員填的那句
    res_student = client.post("/api/auth/login", json={"username": "student1", "password": "123456"})
    assert res_student.status_code == 503
    assert res_student.get_json()["message"] == "今晚 22:00 系統升級"

    res_teacher = client.post("/api/auth/login", json={"username": "teacher1", "password": "123456"})
    assert res_teacher.status_code == 503

    res_staff = client.post("/api/auth/login", json={"username": "staff1", "password": "123456"})
    assert res_staff.status_code == 503

    # 系統管理員自己不受影響，才關得掉
    res_admin = client.post("/api/auth/login", json={"username": "admin", "password": "123456"})
    assert res_admin.status_code == 200


def test_enable_without_message_uses_default(client, login):
    login("admin", "123456")
    client.post("/api/admin/maintenance", json={"enabled": True})
    client.post("/api/auth/logout")
    res = client.post("/api/auth/login", json={"username": "student1", "password": "123456"})
    assert res.status_code == 503
    assert res.get_json()["message"]  # 有預設訊息，不是空字串


def test_disable_restores_normal_login(client, login):
    login("admin", "123456")
    client.post("/api/admin/maintenance", json={"enabled": True})
    res = client.post("/api/admin/maintenance", json={"enabled": False})
    assert res.status_code == 200
    assert "關閉" in res.get_json()["message"]
    client.post("/api/auth/logout")

    res_student = client.post("/api/auth/login", json={"username": "student1", "password": "123456"})
    assert res_student.status_code == 200


def test_visitor_register_blocked_during_maintenance(client, login):
    login("admin", "123456")
    client.post("/api/admin/maintenance", json={"enabled": True})
    client.post("/api/auth/logout")

    res = client.post("/api/visitor/register", json={
        "visitor_name": "測試訪客", "phone": "0912345678", "school_from": "其他國高中職學校", "purpose": "參觀校園",
    })
    assert res.status_code == 503


def test_get_maintenance_status(client, login):
    login("admin", "123456")
    res = client.get("/api/admin/maintenance").get_json()
    assert res["data"]["enabled"] is False
    client.post("/api/admin/maintenance", json={"enabled": True, "message": "測試中"})
    res2 = client.get("/api/admin/maintenance").get_json()
    assert res2["data"]["enabled"] is True
    assert res2["data"]["message"] == "測試中"
    assert res2["data"]["updated_by"]
