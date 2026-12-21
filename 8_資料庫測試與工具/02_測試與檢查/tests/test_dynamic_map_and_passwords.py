# -*- coding: utf-8 -*-
"""
驗證兩大需求：
1. 密碼全面統一為 6 位數（預設密碼全校包含管理員均為 123456，自訂密碼下限 6 字元）。
2. 「校園生活 → 校園地圖與老師辦公室」完全動態化：
   - 管理員／行政人員可隨時新增、修改、刪除校園地圖的大樓、教室與處室，前台地圖立即反映。
   - 管理員／行政人員可隨時修改老師授課班級、上課教室與節次 (class_schedule)，立即反映於校園地圖、
     老師辦公室名錄、老師課表與「上課中」即時狀態。
   - 系統管理員可直接編輯老師辦公室名錄並即時生效。
   - 嚴格權限隔離：學生、老師、宿舍專用人員不可呼叫動態地圖與課表維護 API (403)。
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_six_digit_password_policy_and_unified_default(client, login):
    """確認管理員以 123456 登入、接受 6 碼密碼、擋下 5 碼密碼，且全角色預設密碼皆為 123456。"""
    login("admin", "123456")

    # 5 碼密碼應被擋下 (400)
    r_short = client.post("/api/admin/users", json={
        "username": "pwd_five_test",
        "role": "老師",
        "full_name": "五碼測試",
        "password": "12345",
    })
    assert r_short.status_code == 400
    assert "6" in r_short.get_json()["message"]

    # 6 碼密碼可正常建立並登入
    r_ok = client.post("/api/admin/users", json={
        "username": "pwd_six_test",
        "role": "系統管理員",
        "full_name": "六碼管理員",
        "password": "654321",
    })
    assert r_ok.status_code == 201
    uid = r_ok.get_json()["user_id"]

    # 重設自訂密碼：5 碼拒絕、6 碼成功
    r_r5 = client.post(f"/api/admin/users/{uid}/reset-password", json={"mode": "custom", "new_password": "12345"})
    assert r_r5.status_code == 400
    r_r6 = client.post(f"/api/admin/users/{uid}/reset-password", json={"mode": "custom", "new_password": "112233"})
    assert r_r6.status_code == 200
    assert r_r6.get_json()["new_password"] == "112233"

    # 恢復預設密碼：系統管理員也統一為 123456
    r_def = client.post(f"/api/admin/users/{uid}/reset-password", json={"mode": "default"})
    assert r_def.status_code == 200
    assert r_def.get_json()["new_password"] == "123456"

    # 以恢復後的 123456 登入成功
    client.post("/api/auth/logout")
    r_login = client.post("/api/auth/login", json={"username": "pwd_six_test", "password": "123456"})
    assert r_login.status_code == 200


def test_dynamic_campus_map_crud_reflects_immediately(client, login):
    """管理員修改大樓、教室與處室，前台 /api/campus/map、/api/campus/map/find 與 /api/campus/rooms 即時同步。"""
    # 權限隔離：學生與宿舍專員不得存取 (403)
    login("student1")
    assert client.get("/api/admin/campus-map").status_code == 403
    assert client.post("/api/admin/campus-map/rooms", json={"room_id": "X101"}).status_code == 403

    login("dorm_demo")
    assert client.get("/api/admin/campus-map").status_code == 403

    # 管理員進行完整 CRUD
    login("admin", "123456")
    r_init = client.get("/api/admin/campus-map")
    assert r_init.status_code == 200
    assert r_init.get_json()["buildings"]

    # 1. 新增一棟大樓
    r_bld = client.post("/api/admin/campus-map/buildings", json={
        "code": "F", "name": "創新教學大樓", "floors": 4, "desc": "AI 實作教室與專題空間",
        "x": 5, "y": 48, "w": 12, "h": 12,
    })
    assert r_bld.status_code == 200

    # 更新大樓簡介
    r_bld_u = client.put("/api/admin/campus-map/buildings/F", json={"name": "創新教學館", "floors": 5, "desc": "智慧教室"})
    assert r_bld_u.status_code == 200

    # 2. 在新大樓新增教室
    r_rm = client.post("/api/admin/campus-map/rooms", json={
        "room_id": "F201", "building": "F", "floor": 2, "name": "F201 智慧實作教室",
        "capacity": 55, "equipment": "投影機、白板", "managed_by": "資管科辦公室",
        "apply_at": "創新教學館 2 樓", "rentable": True, "desc": "動態新增測試教室",
    })
    assert r_rm.status_code == 200

    # 更新教室名稱與容納人數
    r_rm_u = client.put("/api/admin/campus-map/rooms/F201", json={"name": "F201 創新專題教室", "capacity": 65})
    assert r_rm_u.status_code == 200

    # 3. 新增並更新處室
    r_off = client.post("/api/admin/campus-map/offices", json={
        "name": "產學合作中心", "building": "F", "location": "創新教學館 1 樓", "phone": "分機 777",
    })
    assert r_off.status_code == 200
    off_id = r_off.get_json()["data"]["id"]
    assert client.put(f"/api/admin/campus-map/offices/{off_id}", json={"phone": "分機 778"}).status_code == 200

    # 4. 驗證前台地圖、地圖搜尋、教室借用清單與老師大樓選項即時同步
    m = client.get("/api/campus/map").get_json()
    assert any(b["code"] == "F" and b["name"] == "創新教學館" and b["floors"] == 5 for b in m["buildings"])
    assert any(r["room_id"] == "F201" and r["name"] == "F201 創新專題教室" and r["capacity"] == 65 for r in m["rooms"])
    assert any(o["name"] == "產學合作中心" and o["phone"] == "分機 778" for o in m["offices"])

    found = client.get("/api/campus/map/find?q=F201").get_json()["data"]
    assert any(x["type"] == "教室" and x["building"] == "F" for x in found)

    avail = client.get("/api/campus/rooms").get_json()["data"]
    assert any(r["room_id"] == "F201" and r["capacity"] == 65 for r in avail)

    t_admin = client.get("/api/admin/teachers").get_json()
    assert any(b["code"] == "F" for b in t_admin["buildings"])

    # 5. 有關聯教室／處室時刪除大樓應防呆阻擋 (409)，移除後即可刪除
    assert client.delete("/api/admin/campus-map/buildings/F").status_code == 409
    assert client.delete("/api/admin/campus-map/rooms/F201").status_code == 200
    assert client.delete(f"/api/admin/campus-map/offices/{off_id}").status_code == 200
    assert client.delete("/api/admin/campus-map/buildings/F").status_code == 200


def test_dynamic_teacher_schedule_and_office_changes_reflect_in_map_and_teachers(client, login):
    """老師改班級、改教室、改辦公室後，校園地圖、老師即時狀態、課表與 /api/faculty 立即同步。"""
    # 學生與宿舍專員不可存取課表管理
    login("student1")
    assert client.get("/api/admin/schedules").status_code == 403
    login("dorm_demo")
    assert client.get("/api/admin/schedules").status_code == 403

    # 管理員查詢課表並修改彭賓鈺老師的一堂課（改班級 + 改教室）
    login("admin", "123456")
    r_list = client.get("/api/admin/schedules?teacher=彭賓鈺")
    assert r_list.status_code == 200
    scheds = r_list.get_json()["data"]
    assert len(scheds) > 0
    target = scheds[0]

    r_upd = client.put(f"/api/admin/schedules/{target['id']}", json={
        "class_name": "資管四孝",
        "classroom": "E201",
    })
    assert r_upd.status_code == 200

    # 確認 /api/campus/teachers 立即顯示新班級與新教室（包含當節上課中狀態）
    # 計算一個剛好落在該堂課開始時間的模擬時間（2026-10-12 為週一）
    import datetime
    from dashboard.demo_data import PERIOD_TIMES
    base_mon = datetime.date(2026, 10, 12)
    sim_day = base_mon + datetime.timedelta(days=int(target["weekday"]) - 1)
    sim_hm = PERIOD_TIMES[int(target["period_start"])][0]
    t_res = client.get(f"/api/campus/teachers?at={sim_day.isoformat()}%20{sim_hm}").get_json()["data"]
    peng = next(t for t in t_res if t["name"] == "彭賓鈺")
    assert "資管四孝" in peng["classes"]
    assert "E201" in peng["classrooms"]
    assert peng["status"]["state"] == "上課中"
    assert "資管四孝" in peng["status"]["detail"]
    assert "E201" in peng["status"]["detail"]

    # 確認 /api/campus/map 與 /api/campus/map/find 立即反映新班級與新教室
    m_teachers = client.get("/api/campus/map").get_json()["teachers"]
    m_peng = next(t for t in m_teachers if t["name"] == "彭賓鈺")
    assert "資管四孝" in m_peng["classes"]
    assert "E201" in m_peng["classrooms"]

    f_cls = client.get("/api/campus/map/find?q=資管四孝").get_json()["data"]
    assert any("E201" in x["where"] for x in f_cls)

    # 確認 /api/faculty 也即時反映新班級與新教室
    fac_list = client.get("/api/faculty?q=彭賓鈺").get_json()["data"]
    f_peng = next(t for t in fac_list if t["name"] == "彭賓鈺")
    assert "資管四孝" in f_peng["classes"]
    assert "E201" in f_peng["classrooms"]

    # 新增一筆課表與刪除一筆課表皆正常
    r_add = client.post("/api/admin/schedules", json={
        "teacher": "彭賓鈺",
        "class_name": "資管三忠",
        "course_name": "智慧校園實作",
        "classroom": "A301",
        "weekday": 5,
        "period_start": 7,
        "period_end": 8,
    })
    assert r_add.status_code == 200
    new_sid = r_add.get_json()["id"]
    assert client.delete(f"/api/admin/schedules/{new_sid}").status_code == 200

    # 系統管理員直接修改老師辦公室位置（立即生效，不需等待審核）
    t_all = client.get("/api/admin/teachers").get_json()["data"]
    peng_dir = next(t for t in t_all if t["name"] == "彭賓鈺")
    r_dir_upd = client.put(f"/api/admin/teachers/{peng_dir['id']}", json={
        "name": peng_dir["name"],
        "title": "副教授 / 資管四孝導師",
        "dept": peng_dir["dept"],
        "unit": peng_dir["unit"],
        "building": "E",
        "office": "E205",
        "floor": 2,
        "ext": "分機 888",
        "email": peng_dir["email"],
        "office_hours": [{"weekday": 2, "start": "13:20", "end": "15:10"}],
    })
    assert r_dir_upd.status_code == 200
    m_peng_after = next(t for t in client.get("/api/campus/map").get_json()["teachers"] if t["name"] == "彭賓鈺")
    assert m_peng_after["building"] == "E"
    assert m_peng_after["office"] == "E205"
    assert m_peng_after["ext"] == "分機 888"


def test_frontend_dynamic_map_and_admin_ui_hooks():
    """靜態檢查前端 campus-life.js 不快取過期地圖，且 admin.html / staff-admin.html 具備完整動態維護介面。"""
    life_js = (ROOT / "static/js/campus-life.js").read_text(encoding="utf-8")
    assert "if (mapData) { renderMap(); return; }" not in life_js
    assert "重新整理地圖" in life_js
    assert "c.class_name" in life_js

    faculty_js = (ROOT / "static/js/faculty.js").read_text(encoding="utf-8")
    assert "授課班級" in faculty_js
    assert "上課教室" in faculty_js

    for fn in ("static/admin.html", "static/staff-admin.html"):
        html = (ROOT / fn).read_text(encoding="utf-8")
        assert 'id="adminScheduleForm"' in html
        assert 'id="adminScheduleTableBody"' in html
        assert 'id="mapRoomForm"' in html
        assert 'id="mapBuildingForm"' in html
        assert 'id="mapOfficeForm"' in html

    admin_html = (ROOT / "static/admin.html").read_text(encoding="utf-8")
    assert 'id="adminTeacherDirForm"' in admin_html
    assert 'id="adminTeacherDirTableBody"' in admin_html
