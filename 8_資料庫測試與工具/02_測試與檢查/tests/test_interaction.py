"""①互動服務：通知中心、申請內留言串、滿意度回饋、問題反映回覆通知"""
import io
from datetime import date, timedelta

import pytest

import interaction
import scholarship_apply
from doc_samples import PDF

SCH_ID = 90  # conftest.TEST_SCHOLARSHIP (測試用操行獎學金)


@pytest.fixture(autouse=True)
def isolated(monkeypatch, tmp_path):
    monkeypatch.setattr(scholarship_apply.deps, "upload_dir", str(tmp_path / "uploads"))
    monkeypatch.setattr(scholarship_apply.deps, "notify_student", lambda sid, subject: True)
    monkeypatch.setenv("CAMPUS_DEMO_DATA", "0")  # 截止提醒不混入展示期限，數字才固定
    scholarship_apply.DEMO_APPLICATIONS.clear()
    yield
    scholarship_apply.DEMO_APPLICATIONS.clear()


def logout(client):
    client.post("/api/auth/logout")


def apply_scholarship(client, login):
    login("student2")
    res = client.post(f"/api/scholarships/{SCH_ID}/apply", data={"files": [(io.BytesIO(PDF), "a.pdf")], "note": ""},
                      content_type="multipart/form-data")
    assert res.status_code == 201, res.get_json()
    logout(client)
    return res.get_json()["data"]["id"]


def notifs(client, **params):
    res = client.get("/api/notifications", query_string=params)
    assert res.status_code == 200, res.get_json()
    return res.get_json()


def thread(client, app_id, kind="scholarship"):
    return client.get(f"/api/threads/{kind}/{app_id}")


def comment(client, app_id, text, kind="scholarship", **extra):
    return client.post(f"/api/threads/{kind}/{app_id}/comments", json={"text": text, **extra})


def reject(client, app_id, note="請補上低收入戶證明", tag=None):
    res = client.post(f"/api/admin/scholarship-applications/{app_id}/review", json={"action": "reject", "note": note, "tag": tag})
    assert res.status_code == 200, res.get_json()


# ---------- 通知中心 ----------

def test_notifications_need_login(client):
    assert client.get("/api/notifications").status_code == 401
    assert client.post("/api/notifications/read", json={"all": True}).status_code == 401


def test_status_changes_notify_student_and_reviewers(client, login):
    app_id = apply_scholarship(client, login)
    login("staff1")
    staff = notifs(client)
    assert any(n["title"].startswith("新申請待審") and n["type"] == "application" for n in staff["data"])
    reject(client, app_id)
    logout(client)

    login("student2")
    data = notifs(client)
    titles = [n["title"] for n in data["data"]]
    assert any(t.startswith("已送出") for t in titles) and any(t.startswith("被退件") for t in titles)
    rejected = next(n for n in data["data"] if n["title"].startswith("被退件"))
    assert "請補上低收入戶證明" in rejected["body"] and rejected["link"]["tab"] == "tab-scholarship"
    assert data["unread"] == len(data["data"]) >= 2
    logout(client)
    login("student1")  # 別人看不到
    assert not any("獎助學金" in n["title"] for n in notifs(client)["data"])


def test_mark_read_one_and_all(client, login):
    apply_scholarship(client, login)
    login("student2")
    data = notifs(client)
    first = data["data"][0]["id"]
    assert client.post("/api/notifications/read", json={"ids": [first]}).status_code == 200
    after = notifs(client)
    assert after["unread"] == data["unread"] - 1 and first in after["read_ids"]
    # 全部標為已讀：連前端自己算的通知 id 一起記在帳號裡
    client.post("/api/notifications/read", json={"all": True, "ids": ["hw-5-soon"]})
    after = notifs(client)
    assert after["unread"] == 0 and "hw-5-soon" in after["read_ids"]
    assert client.post("/api/notifications/read", json={"ids": "bad"}).status_code == 400


def test_filter_by_type_and_prefs(client, login):
    app_id = apply_scholarship(client, login)
    login("staff1")
    comment(client, app_id, "收到了，我們會盡快審核")
    logout(client)
    login("student2")
    assert {n["type"] for n in notifs(client, type="comment")["data"]} == {"comment"}
    res = client.put("/api/notifications/prefs", json={"prefs": {"comment": False}})
    assert res.status_code == 200 and res.get_json()["prefs"]["comment"] is False
    assert not any(n["type"] == "comment" for n in notifs(client)["data"])
    assert client.put("/api/notifications/prefs", json={"prefs": {"nope": True}}).status_code == 400
    assert client.get("/api/notifications/prefs").get_json()["prefs"]["application"] is True


def test_deadline_reminders_3_days_and_1_day(monkeypatch):
    today = date(2026, 12, 14)
    rows = [{"title": f"期限{d}", "end_date": (today + timedelta(days=d)).isoformat(), "office": "教務處"} for d in (5, 3, 2, 1, 0, -1)]
    monkeypatch.setattr(interaction.deps, "load_deadlines", lambda: rows, raising=False)
    items = interaction.deadline_items(today)
    assert [i["title"] for i in items] == ["剩 3 天：期限3", "剩 2 天：期限2", "明天截止：期限1", "今天截止：期限0"]
    assert [i["id"][-2:] for i in items] == ["3d", "3d", "1d", "1d"]  # 3 天前一則、1 天前再一則
    monkeypatch.setenv("CAMPUS_DEMO_DATA", "1")
    titles = [i["title"] for i in interaction.deadline_items(today)]
    assert any("（展示）" in t and t.startswith("剩 3 天") for t in titles) and any(t.startswith("明天截止：（展示）") for t in titles)
    later = today + timedelta(days=40)  # 展示期限跟著今天走，哪天打開都還沒過期
    assert len([i for i in interaction.deadline_items(later) if "（展示）" in i["title"]]) == 2


def test_demo_deadlines_have_no_identity_topics():
    """展示期限每個學生都收得到 (LINE「我的通知」也會出現)：不能寫低收、身障等身分別，沒有那個身分的人會被誤會"""
    from campus.line_bot import _PRIVATE_RE
    for r in interaction.demo_deadlines(date(2026, 12, 29)):
        assert not _PRIVATE_RE.search(r["title"]), r["title"]


# ---------- 留言串：權限、XSS、長度 ----------

def test_only_owner_and_reviewer_can_read_or_post(client, login):
    app_id = apply_scholarship(client, login)
    assert thread(client, app_id).status_code == 401
    for user in ("student1", "parent2", "teacher1"):
        login(user)
        assert thread(client, app_id).status_code == 404, user
        assert comment(client, app_id, "我也想看").status_code == 404, user
        logout(client)
    login("student2")
    assert thread(client, app_id).get_json()["data"]["side"] == "student"
    assert comment(client, app_id, "請問需要多久？").status_code == 201
    logout(client)
    login("staff1")
    data = thread(client, app_id).get_json()["data"]
    assert data["side"] == "reviewer" and [c["text"] for c in data["comments"]] == ["請問需要多久？"]
    assert thread(client, 9999).status_code == 404
    assert client.get(f"/api/threads/nope/{app_id}").status_code == 404


def test_comment_is_html_escaped(client, login):
    app_id = apply_scholarship(client, login)
    login("student2")
    attack = '<script>alert(1)</script><img src=x onerror="alert(2)">\n第二行'
    res = comment(client, app_id, attack)
    c = res.get_json()["data"]
    assert "<script" not in c["text_html"] and "<img" not in c["text_html"]
    assert "&lt;script&gt;" in c["text_html"] and c["text_html"].endswith("<br>第二行")
    assert c["text"] == attack  # 原文照存，顯示時一律用跳脫過的 text_html


@pytest.mark.parametrize("text", ["", "   ", "\n\n", "　　", None, 123])
def test_blank_comment_rejected(client, login, text):
    app_id = apply_scholarship(client, login)
    login("student2")
    assert comment(client, app_id, text).status_code == 400


def test_comment_length_limit(client, login):
    app_id = apply_scholarship(client, login)
    login("student2")
    assert comment(client, app_id, "字" * interaction.COMMENT_MAX).status_code == 201
    res = comment(client, app_id, "字" * (interaction.COMMENT_MAX + 1))
    assert res.status_code == 400 and "最多" in res.get_json()["message"]


def test_new_comment_notifies_other_side_and_need_more(client, login):
    app_id = apply_scholarship(client, login)
    login("staff1")
    assert comment(client, app_id, "請補附件：存摺封面", need_more=True).get_json()["need_more"] is True
    logout(client)
    login("student2")
    data = notifs(client)
    assert any(n["title"].startswith("待補件") and "存摺封面" in n["body"] for n in data["data"])
    mine = client.get("/api/scholarships/applications/mine").get_json()["data"][0]
    assert mine["thread"]["need_more"] and mine["thread"]["comment_count"] == 1
    assert comment(client, app_id, "已補上").get_json()["need_more"] is False
    logout(client)
    login("staff1")
    assert any(n["title"].startswith("學生留言") and n["body"] == "已補上" for n in notifs(client)["data"])


def test_student_cannot_mark_need_more(client, login):
    app_id = apply_scholarship(client, login)
    login("student2")
    comment(client, app_id, "自己標待補件", need_more=True)
    assert thread(client, app_id).get_json()["data"]["need_more"] is False


def test_rejection_reason_becomes_comment(client, login):
    app_id = apply_scholarship(client, login)
    login("staff1")
    reject(client, app_id, note="成績單看不清楚，請重新掃描", tag="文件不清楚")
    data = thread(client, app_id).get_json()["data"]
    assert data["comments"][-1]["system"] and data["comments"][-1]["text"] == "退件原因（文件不清楚）：成績單看不清楚，請重新掃描"
    assert interaction.get_thread("scholarship", app_id)["reject_tag"] == "文件不清楚"
    # 退件一定要寫原因
    app2 = apply_scholarship(client, login)
    login("staff1")
    res = client.post(f"/api/admin/scholarship-applications/{app2}/review", json={"action": "reject", "note": "  "})
    assert res.status_code == 400


@pytest.mark.parametrize("note, tag", [("缺少成績單", "缺少附件"), ("掃描檔模糊", "文件不清楚"), ("超過申請截止日", "逾期申請"),
                                       ("操行未達標準，不符資格", "不符申請資格"), ("看起來怪怪的", "其他")])
def test_reject_reason_classified(note, tag):
    assert interaction.classify_reason(note) == tag
    assert interaction.classify_reason(note, "其他") == "其他"  # 審核者點選的分類優先


# ---------- 滿意度：完成後一次 ----------

def test_rating_only_once_after_finished(client, login):
    app_id = apply_scholarship(client, login)
    login("student2")
    assert client.post(f"/api/threads/scholarship/{app_id}/rating", json={"stars": 5}).status_code == 400  # 還在審
    logout(client)
    login("staff1")
    reject(client, app_id)
    assert client.post(f"/api/threads/scholarship/{app_id}/rating", json={"stars": 1}).status_code == 403  # 審核者不能評
    logout(client)
    login("student2")
    assert thread(client, app_id).get_json()["data"]["can_rate"] is True
    for bad in (0, 6, "abc", True, None, 3.5):
        assert client.post(f"/api/threads/scholarship/{app_id}/rating", json={"stars": bad}).status_code == 400, bad
    assert client.post(f"/api/threads/scholarship/{app_id}/rating", json={"stars": 4, "comment": "很快"}).status_code == 201
    res = client.post(f"/api/threads/scholarship/{app_id}/rating", json={"stars": 1})
    assert res.status_code == 409 and "只能評一次" in res.get_json()["message"]
    data = thread(client, app_id).get_json()["data"]
    assert data["rating"]["stars"] == 4 and data["can_rate"] is False
    logout(client)
    login("student1")
    assert client.post(f"/api/threads/scholarship/{app_id}/rating", json={"stars": 1}).status_code == 404


# ---------- 線上申請 (導師關卡) ----------

def test_online_application_reviewer_is_class_teacher(client, login):
    login("student1")  # 資管五忠，導師 teacher1
    res = client.post("/api/applications/upload", data={"type": "resume", "phone": "0912-000-000", "reason": "測試",
                                                         "form": [(io.BytesIO(PDF), "表.pdf")]}, content_type="multipart/form-data")
    assert res.status_code == 201, res.get_json()
    app_id = res.get_json()["data"]["id"]
    logout(client)
    login("teacher1")
    assert any(n["title"].startswith("新申請待審") for n in notifs(client)["data"])
    assert thread(client, app_id, "application").status_code == 200
    res = client.post(f"/api/applications/{app_id}/review", json={"action": "reject", "note": "缺少家長同意書", "tag": "缺少附件"})
    assert res.status_code == 200
    data = res.get_json()["data"]
    assert data["history"][-1]["tag"] == "缺少附件" and data["thread"]["comment_count"] == 1
    logout(client)
    login("student2")
    assert thread(client, app_id, "application").status_code == 404


# ---------- 問題反映：回覆通知反映者 ----------

def test_issue_reply_notifies_reporter(client, login):
    login("student2")
    res = client.post("/api/campus/issue-reports", json={"kind": "功能壞掉", "description": "課表打不開", "page": "/#course"})
    report_id = res.get_json()["data"]["id"]
    logout(client)
    login("staff1")
    res = client.put(f"/api/admin/issue-reports/{report_id}", json={"status": "處理中", "admin_note": "已轉給資訊組"})
    assert res.status_code == 200 and "已通知反映者" in res.get_json()["message"]
    logout(client)
    login("student2")
    hit = [n for n in notifs(client)["data"] if n["type"] == "feedback"]
    assert hit and hit[0]["title"] == "你反映的問題處理中：功能壞掉" and hit[0]["body"] == "回覆：已轉給資訊組"


def test_same_minute_notifications_newest_first(client, login, monkeypatch):
    """時間只到分鐘：同一分鐘連續寫入時，後寫的 (例如「科主任核准」) 要排在前面，LINE 只列前幾則才看得到結果"""
    monkeypatch.setattr(interaction, "_ts", lambda: "2026-12-27 14:17")
    with client.application.test_request_context():
        for title in ("第一步", "第二步", "第三步"):
            interaction.push([{"user": "S112002"}], "application", title, actor="")
    login("student2")
    titles = [n["title"] for n in notifs(client)["data"] if n["title"].endswith("步")]
    assert titles[:3] == ["第三步", "第二步", "第一步"]
    assert all("_seq" not in n for n in notifs(client)["data"])
