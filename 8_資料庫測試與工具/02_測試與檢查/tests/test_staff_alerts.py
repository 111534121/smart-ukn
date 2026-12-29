"""老師 / 行政人員的待辦通知 (右上角鈴鐺)：有事要處理時出現，處理完自動消失"""
from datetime import date, timedelta

from school_days import next_school_day

_TOMORROW = next_school_day(1)  # 明天起第一個上課日 (明天剛好放假會被擋，Issue #28)
LEAVE = {"leave_type": "病假", "start_date": _TOMORROW, "end_date": _TOMORROW, "periods": "1-2", "reason": "ALERT-看醫生"}


def alerts(client, login, user):
    login(user)
    return client.get("/api/staff/alerts").get_json()["data"]


def test_homeroom_teacher_sees_pending_leave_until_reviewed(client, login):
    login("student1")
    leave_id = client.post("/api/student/leave-requests", json=LEAVE).get_json()["data"]["id"]
    hit = [a for a in alerts(client, login, "teacher1") if a["key"] == f"leave-{leave_id}"]
    assert hit and hit[0]["type"] == "請假" and "王小明" in hit[0]["title"]
    assert client.post(f"/api/leave-requests/{leave_id}/review", json={"status": "已核准"}).status_code == 200
    assert all(a["key"] != f"leave-{leave_id}" for a in alerts(client, login, "teacher1"))  # 審完就消失


def test_homeroom_teacher_sees_academic_warnings_of_own_class(client, login):
    warn = [a for a in alerts(client, login, "teacher1") if a["type"] == "預警"]
    assert any("王小明" in a["title"] for a in warn)          # 資管五忠、學業很嚴重
    assert all("陳冠宇" not in a["title"] for a in warn)       # 別班的學生不會出現


def test_warning_hidden_when_student_withdraws_advisor_consent(client, login):
    login("student1")
    client.post("/api/student/privacy-consent", json={"parent_alert_consent": 1, "advisor_alert_consent": 0})
    assert all("王小明" not in a["title"] for a in alerts(client, login, "teacher1") if a["type"] == "預警")
    login("student1")
    client.post("/api/student/privacy-consent", json={"parent_alert_consent": 1, "advisor_alert_consent": 1})  # 還原


def test_only_staff_can_read_alerts(client, login):
    assert client.get("/api/staff/alerts").status_code == 401
    login("student1")
    assert client.get("/api/staff/alerts").status_code == 403
    login("staff1")
    assert client.get("/api/staff/alerts").status_code == 200


def test_dorm_account_has_only_dorm_work_and_no_academic_review(client, login):
    login('student1')
    client.post('/api/student/leave-requests', json=LEAVE)
    login('dorm_demo')
    kinds = {item['type'] for item in client.get('/api/staff/alerts').get_json()['data']}
    assert kinds <= {'宿舍', '行政案件'}
    assert client.get('/api/leave-requests/review').status_code == 403
    assert client.get('/api/campus/certs/review').status_code == 403
    assert client.get('/api/campus/rooms/bookings?scope=all').status_code == 403
    assert client.get('/api/campus/dorm/applications').status_code == 200
    assert client.get('/api/auth/me').get_json()['user']['can_manage_dorm']


def test_dorm_demo_is_available_from_login_page(client):
    # 快捷填入測試帳號的按鈕已從登入頁移除 (帳號清單改放 demo_accounts.txt)，這裡只驗證帳號本身還能正常登入
    response = client.post('/api/auth/login', json={'username':'dorm_demo','password':'123456'})
    assert response.status_code == 200
    assert response.get_json()['user']['workbench_url'] == '/'
