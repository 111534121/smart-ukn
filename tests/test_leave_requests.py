import io
from datetime import date, timedelta

import pytest
from PIL import Image

from school_days import leave_range, next_school_day

_TOMORROW = next_school_day(1)  # 明天起第一個上課日 (明天剛好放假會被擋，Issue #28)
LEAVE = {"leave_type": "病假", "start_date": _TOMORROW, "end_date": _TOMORROW, "periods": "3-4", "reason": "發燒就醫"}


def submit(client, **overrides):
    return client.post("/api/student/leave-requests", json={**LEAVE, **overrides})


def test_submit_validation(client, login):
    login("student1")
    assert submit(client, leave_type="颱風假").status_code == 400
    assert submit(client, start_date="2026/10/08").status_code == 400
    assert submit(client, end_date=date.today().isoformat()).status_code == 400  # 結束日期早於開始日期
    assert submit(client, periods="第三節").status_code == 400
    assert submit(client, reason="").status_code == 400
    assert submit(client, end_date=(date.today() + timedelta(days=40)).isoformat()).status_code == 400  # 超過 30 天
    assert submit(client, periods="0-5").status_code == 400  # 節次範圍須為 1-9
    assert submit(client, periods="8-3").status_code == 400  # 結束節次不可小於開始節次


def test_submit_requires_end_date(client, login):
    """結束日期不能留空自動當成跟開始日期同一天，使用者要自己選"""
    login("student1")
    assert submit(client, end_date="").status_code == 400


def test_submit_rejects_past_start_date_for_personal_leave(client, login):
    """事假事後補請：沒勾「突發或不可抗拒的情況」、沒填說明都不能送出"""
    login("student1")
    yesterday = (date.today() - timedelta(days=1)).isoformat()
    day = {"leave_type": "事假", "start_date": yesterday, "end_date": yesterday}
    res = submit(client, **day)
    assert res.status_code == 400 and "突發或不可抗拒的情況" in res.get_json()["message"]
    assert submit(client, **day, backfill_reason="家人送醫").status_code == 400  # 沒勾
    for bad in ("", "急", "啊啊啊啊"):
        res = submit(client, **day, backfill_confirm=True, backfill_reason=bad)
        assert res.status_code == 400 and "說明" in res.get_json()["message"]


def test_personal_leave_backfill_shows_reason_to_teacher(client, login, offline_db, no_calendar_block):
    login("student1")
    day = lambda n: (date.today() - timedelta(days=n)).isoformat()  # noqa: E731
    ok = {"leave_type": "事假", "backfill_confirm": True, "backfill_reason": "家人臨時送醫"}
    res = submit(client, start_date=day(6), end_date=day(6), **ok)
    assert res.status_code == 400 and "生輔組" in res.get_json()["message"]  # 超過期限
    res = submit(client, start_date=day(1), end_date=day(1), **ok)
    assert res.status_code == 201, res.get_json()
    leave_id = res.get_json()["data"]["id"]
    login("teacher1")
    row = next(r for r in client.get("/api/leave-requests/review").get_json()["data"] if r["id"] == leave_id)
    assert row["is_backfill"] is True and row["backfill_reason"] == "家人臨時送醫"
    alert = next(a for a in client.get("/api/staff/alerts").get_json()["data"] if a["key"] == f"leave-{leave_id}")
    assert alert["detail"].startswith("事後補請")
    login("student1")
    client.delete(f"/api/student/leave-requests/{leave_id}")


def test_official_leave_backfill_needs_proof(client, login, offline_db, no_calendar_block):
    login("student1")
    yesterday = (date.today() - timedelta(days=1)).isoformat()
    form = {"leave_type": "公假", "start_date": yesterday, "end_date": yesterday, "reason": "代表學校比賽"}
    res = submit(client, **form)
    assert res.status_code == 400 and "時間緊迫來不及事先辦理" in res.get_json()["message"]
    form |= {"backfill_confirm": "1", "backfill_reason": "前一天才接到通知"}
    res = submit(client, **form)
    assert res.status_code == 400 and "公假證明" in res.get_json()["message"]
    png = io.BytesIO()
    Image.new("RGB", (60, 60), "white").save(png, "PNG")
    res = client.post("/api/student/leave-requests", data={**form, "attachment": (io.BytesIO(png.getvalue()), "公假單.png")}, content_type="multipart/form-data")
    assert res.status_code == 201, res.get_json()
    client.delete(f"/api/student/leave-requests/{res.get_json()['data']['id']}")


def test_leave_in_advance_is_not_backfill(client, login, offline_db):
    login("student1")
    leave_id = submit(client, leave_type="事假").get_json()["data"]["id"]
    login("teacher1")
    row = next(r for r in client.get("/api/leave-requests/review").get_json()["data"] if r["id"] == leave_id)
    assert row["is_backfill"] is False and not row["backfill_reason"]
    login("student1")
    client.delete(f"/api/student/leave-requests/{leave_id}")


def test_submit_allows_retroactive_leave_within_a_week(client, login, no_calendar_block):
    """病假等假別可以事後補請，依請假辦法 5 日內 (含假日)"""
    login("student1")
    five_days_ago = (date.today() - timedelta(days=5)).isoformat()
    res = submit(client, start_date=five_days_ago, end_date=five_days_ago)
    assert res.status_code == 201


def test_submit_rejects_start_date_beyond_retroactive_window(client, login):
    login("student1")
    six_days_ago = (date.today() - timedelta(days=6)).isoformat()
    assert submit(client, start_date=six_days_ago, end_date=six_days_ago).status_code == 400
    yesterday = (date.today() - timedelta(days=1)).isoformat()
    assert submit(client, leave_type="公假", start_date=yesterday, end_date=yesterday).status_code == 400  # 公假要事先請


def test_deadline_counts_from_the_last_day_of_leave(client, login, no_calendar_block):
    """辦法寫「事後 5 日內」：7 天前請到昨天的病假還在期限內"""
    login("student1")
    day = lambda n: (date.today() - timedelta(days=n)).isoformat()  # noqa: E731
    res = submit(client, start_date=day(7), end_date=day(1))
    assert res.status_code == 201, res.get_json()
    client.delete(f"/api/student/leave-requests/{res.get_json()['data']['id']}")
    res = submit(client, start_date=day(8), end_date=day(6))
    assert res.status_code == 400 and "最後一天起算" in res.get_json()["message"] and "生輔組" in res.get_json()["message"]


@pytest.mark.parametrize("name,night", [
    ("資管五忠", False), ("五專資管5F", False), ("日學長照系1A", False), ("二年制在職企管系1A", True), ("夜二視光專2A", True),
    ("進修企管三忠", True), ("學士後教保專班1A", None), ("", None), (None, None)])
def test_night_class_from_name(name, night):
    from campus.courses_ext import is_night_class
    assert is_night_class(name) is night


def test_night_students_get_seven_days(client, login, offline_db, no_calendar_block, monkeypatch):
    import app as app_module
    login("student1")
    day = lambda n: (date.today() - timedelta(days=n)).isoformat()  # noqa: E731
    monkeypatch.setattr(app_module, "student_class_name", lambda sid: "二年制在職企管系1A")
    assert client.get(f"/api/student/leave-requests/day-schedule?date={day(1)}").get_json()["backfill_days"] == 7
    res = submit(client, start_date=day(7), end_date=day(7))
    assert res.status_code == 201, res.get_json()
    client.delete(f"/api/student/leave-requests/{res.get_json()['data']['id']}")
    assert submit(client, start_date=day(8), end_date=day(8)).status_code == 400
    # 公假的補辦期限辦法寫 5 日，不分日夜間
    res = submit(client, leave_type="公假", start_date=day(6), end_date=day(6), backfill_confirm=True, backfill_reason="臨時通知")
    assert res.status_code == 400 and "5 日內" in res.get_json()["message"]


def test_only_sick_leave_can_start_today(client, login, offline_db, no_calendar_block):
    login("student1")
    today = date.today().isoformat()
    res = submit(client, leave_type="病假", start_date=today, end_date=today)
    assert res.status_code == 201
    client.delete(f"/api/student/leave-requests/{res.get_json()['data']['id']}")
    assert submit(client, leave_type="事假", start_date=today, end_date=today).status_code == 400


def test_submit_rejects_meaningless_reason(client, login):
    login("student1")
    assert submit(client, reason="1").status_code == 400  # 太短
    assert submit(client, reason="aaaaaaaaaa").status_code == 400  # 只重複同一個字元


def test_submit_rejects_overlapping_dates(client, login):
    """同一天已經有一張待審核/已核准的假單時不能重複請；已退回的不算，可以重新送；日期沒重疊就可以另外送

    （demo 示範模式的假單清單是跨測試共用的全域記憶體，待審核的假單一定要撤回清掉，
    不然會卡住後面其他測試自己要送的、剛好日期重疊的假單）"""
    login("student1")
    first = submit(client)
    assert first.status_code == 201
    # 完全重疊同一天
    assert submit(client).status_code == 400
    # 部分重疊 (涵蓋同一天的更大範圍)
    end = (date.fromisoformat(_TOMORROW) + timedelta(days=1)).isoformat()
    res = submit(client, start_date=_TOMORROW, end_date=end)
    assert res.status_code == 400
    assert "不能重複請同樣的日期" in res.get_json()["message"]
    # 日期完全不重疊，可以另外送
    # 往後找一天有上課的日子 (固定天數可能碰到寒暑假或春節，會被擋成「學校沒有課」)
    later_start = next_school_day(14, unique=True)
    later = submit(client, start_date=later_start, end_date=later_start)
    assert later.status_code == 201, later.get_json()
    client.delete(f"/api/student/leave-requests/{later.get_json()['data']['id']}")

    # 已退回的假單不擋後續重新送
    login("teacher1")
    client.post(f"/api/leave-requests/{first.get_json()['data']['id']}/review",
                json={"status": "已退回", "review_note": "請補證明"})
    login("student1")
    resubmit = submit(client)
    assert resubmit.status_code == 201
    client.delete(f"/api/student/leave-requests/{resubmit.get_json()['data']['id']}")


def test_submit_accepts_full_leave_type_list(client, login, offline_db):
    # offline_db：避免連到本機真的有在跑的 MySQL，把測試資料寫進正式資料庫
    # 送出後馬上撤回：demo 示範模式的假單清單是跨測試共用的全域記憶體，
    # 一次留著 7 筆不清掉，會把後面其他測試自己剛送出的假單擠出儀表板只顯示最近 5 筆的範圍
    login("student1")
    for t in ("公假疫苗", "心理假", "住院", "產假", "婚假", "朝會未到", "其他"):
        res = submit(client, leave_type=t)
        assert res.status_code == 201
        client.delete(f"/api/student/leave-requests/{res.get_json()['data']['id']}")


def test_only_students_can_submit(client, login):
    assert submit(client).status_code == 401
    login("parent1")
    assert submit(client).status_code == 403


def test_submit_review_and_notify(client, login, offline_db):
    """核准後無法撤回，是永久紀錄；用專屬日期避免跟其他測試的假單日期重疊"""
    login("student1")
    # 往後 20 天起第一個上課日 (原本固定 +20 天，12/12 跑剛好是元旦會被擋)
    own_date = next_school_day(20, unique=True)
    res = submit(client, start_date=own_date, end_date=own_date)
    assert res.status_code == 201
    leave_id = res.get_json()["data"]["id"]
    leave = client.get("/api/student/dashboard").get_json()["leave"]
    assert any(i["id"] == leave_id and i["status"] == "待審核" for i in leave["items"])

    login("teacher1")
    pending = client.get("/api/leave-requests/review").get_json()
    assert any(r["id"] == leave_id and r["full_name"] == "王小明" for r in pending["data"])

    # 退回必須寫原因
    assert client.post(f"/api/leave-requests/{leave_id}/review", json={"status": "已退回"}).status_code == 400
    res = client.post(f"/api/leave-requests/{leave_id}/review", json={"status": "已核准", "review_note": "早日康復"})
    assert res.status_code == 200
    assert res.get_json()["data"]["status"] == "已核准"
    assert offline_db[-1][0] == "s112001@stu.ukn.edu.tw"
    # 通知信不含假別等個資
    assert "病假" not in offline_db[-1][2]

    # 不能重複審核
    assert client.post(f"/api/leave-requests/{leave_id}/review", json={"status": "已退回", "review_note": "x"}).status_code == 409


def test_teacher_cannot_review_other_class(client, login):
    login("S112004")  # 資管四孝，不是 teacher1 的導師班
    leave_id = submit(client).get_json()["data"]["id"]

    login("teacher1")
    assert all(r["student_id"] != "S112004" for r in client.get("/api/leave-requests/review?status=all").get_json()["data"])
    assert client.post(f"/api/leave-requests/{leave_id}/review", json={"status": "已核准"}).status_code == 404

    login("staff1")
    assert client.post(f"/api/leave-requests/{leave_id}/review", json={"status": "已核准"}).status_code == 200


def test_student_can_cancel_only_own_pending(client, login):
    login("student1")
    leave_id = submit(client).get_json()["data"]["id"]

    login("student2")
    assert client.delete(f"/api/student/leave-requests/{leave_id}").status_code == 400

    login("student1")
    assert client.delete(f"/api/student/leave-requests/{leave_id}").status_code == 200
    assert client.delete(f"/api/student/leave-requests/{leave_id}").status_code == 400


def test_review_requires_staff_role(client, login):
    login("student1")
    assert client.get("/api/leave-requests/review").status_code == 403


def test_multiday_leave_escalates_through_approval_ladder(client, login, offline_db):
    """3 天的事假依規定要老師過一關、行政人員再過一關才算核准 (對應學校請假辦法的逐級核准)
    核准後無法撤回，是永久紀錄；用專屬日期避免跟其他測試的假單日期重疊"""
    login("student1")
    start, end = leave_range(25, 2)
    res = submit(client, leave_type="事假", start_date=start, end_date=end)
    assert res.status_code == 201
    assert "行政人員" in res.get_json()["message"]  # 送出時就提示要走幾關
    leave_id = res.get_json()["data"]["id"]

    login("teacher1")
    pending = client.get("/api/leave-requests/review").get_json()["data"]
    assert any(r["id"] == leave_id and r["stage_label"] == "老師" for r in pending)

    res = client.post(f"/api/leave-requests/{leave_id}/review", json={"status": "已核准", "review_note": "同意"})
    assert res.status_code == 200
    assert res.get_json()["data"]["status"] == "待審核"  # 老師過關了但還沒核准完畢，等下一關
    assert res.get_json()["data"]["approval_stage"] == 2

    # 老師只能過第一關，這張假單已經進到第二關，老師自己不能再審一次
    assert client.post(f"/api/leave-requests/{leave_id}/review", json={"status": "已核准"}).status_code == 403
    # 老師看待審核清單時，已經過了自己這關的假單不會再出現
    assert all(r["id"] != leave_id for r in client.get("/api/leave-requests/review").get_json()["data"])

    login("staff1")  # 行政人員：第二關
    pending2 = client.get("/api/leave-requests/review").get_json()["data"]
    assert any(r["id"] == leave_id for r in pending2)
    res = client.post(f"/api/leave-requests/{leave_id}/review", json={"status": "已核准", "review_note": "核准"})
    assert res.status_code == 200
    data = res.get_json()["data"]
    assert data["status"] == "已核准"
    assert len(data["stage_history"]) == 2
    assert [h["role"] for h in data["stage_history"]] == ["老師", "行政人員"]


def test_long_leave_still_caps_at_two_stages(client, login):
    """請假審核不分假別、不分天數，最高就是老師+行政人員 2 關，不會再往上送到管理員/系統管理員；
    較高層級身分 (如管理員) 仍可代替任一關直接核准定案
    核准後無法撤回，是永久紀錄；用專屬日期避免跟其他測試的假單日期重疊"""
    login("student1")
    start, end = leave_range(35, 10)  # 刻意拉長天數，確認不會多出第 3 關
    res = submit(client, leave_type="事假", start_date=start, end_date=end)
    assert res.status_code == 201
    assert "系統管理員" not in res.get_json()["message"]
    assert "管理員" not in res.get_json()["message"]
    leave_id = res.get_json()["data"]["id"]

    login("teacher1")
    res = client.post(f"/api/leave-requests/{leave_id}/review", json={"status": "已核准"})
    assert res.get_json()["data"]["approval_stage"] == 2

    login("admin")  # demo 資料裡唯一的管理層級帳號，角色是「管理員」
    pending = client.get("/api/leave-requests/review").get_json()["data"]
    match = next(r for r in pending if r["id"] == leave_id)
    assert match["stage_label"] == "行政人員"
    assert match["total_stages"] == 2
    res = client.post(f"/api/leave-requests/{leave_id}/review", json={"status": "已核准", "review_note": "核准"})
    assert res.status_code == 200
    data = res.get_json()["data"]
    assert data["status"] == "已核准"
    assert [h["role"] for h in data["stage_history"]] == ["老師", "管理員"]
    assert [h["stage_label"] for h in data["stage_history"]] == ["老師", "行政人員"]


def test_higher_rank_can_override_and_finalize_immediately(client, login):
    """行政人員層級比老師高，1 天的假 (本來只要老師過) 行政人員也能直接核准定案
    核准後無法撤回，是永久紀錄；用專屬日期避免跟其他測試的假單日期重疊"""
    login("student1")
    own_date = next_school_day(50, unique=True)  # 今天 +50 天可能剛好是寒暑假、春節 (行事曆沒課會被擋)
    res = submit(client, start_date=own_date, end_date=own_date)
    assert res.status_code == 201, res.get_json()
    leave_id = res.get_json()["data"]["id"]
    login("staff1")
    res = client.post(f"/api/leave-requests/{leave_id}/review", json={"status": "已核准", "review_note": "ok"})
    assert res.status_code == 200
    assert res.get_json()["data"]["status"] == "已核准"


def test_multiday_leave_rejected_at_any_stage_finalizes(client, login):
    """多關卡的假單在任何一關被退回就直接結案，不會跑完所有關卡"""
    login("student1")
    start, end = leave_range(1, 2)
    leave_id = submit(client, leave_type="事假", start_date=start, end_date=end).get_json()["data"]["id"]

    login("teacher1")
    res = client.post(f"/api/leave-requests/{leave_id}/review", json={"status": "已退回", "review_note": "請補證明"})
    assert res.status_code == 200
    assert res.get_json()["data"]["status"] == "已退回"


def test_leave_attachment_goes_through_secure_docs(client, login, monkeypatch):
    """診斷證明有身分證字號、病歷號：附件走證件遮蔽，審核看遮蔽版、看原件要驗證碼；別班導師、別的學生看不到"""
    import io

    import secure_docs
    from doc_samples import make_pdf, make_png
    login("student1")
    bad = client.post("/api/student/leave-requests", data={**LEAVE, "attachment": (io.BytesIO(b"not pdf"), "x.pdf")},
                      content_type="multipart/form-data")
    assert bad.status_code == 400
    res = client.post("/api/student/leave-requests", data={**LEAVE, "attachment": (io.BytesIO(make_pdf()), "診斷證明.pdf")},
                      content_type="multipart/form-data")
    assert res.status_code == 201, res.get_json()
    rec = res.get_json()["data"]
    assert rec["attachment_url"].startswith("/api/secure-docs/") and rec["attachment_url"].endswith("/file")
    doc_id = rec["attachment_url"].split("/")[3]
    doc = secure_docs.get_doc(doc_id)
    assert doc["status"] == secure_docs.ATTACHED and doc["context"] == {"kind": "leave", "id": rec["id"]}
    assert client.get(rec["attachment_url"]).status_code == 200  # 本人

    login("teacher1")  # 導師 (資管五忠)：看得到遮蔽版、可以申請看原件
    assert client.get(rec["attachment_url"]).status_code == 200
    assert client.post(f"/api/secure-docs/{doc_id}/original/request", json={"reason": "審核假單"}).status_code == 200
    login("parent1")  # 家長：看得到自己孩子的遮蔽版，不能看原件
    assert client.get(rec["attachment_url"]).status_code == 200
    assert client.post(f"/api/secure-docs/{doc_id}/original/request", json={"reason": "想看"}).status_code in (403, 404)
    for user in ("student2", "parent2"):
        login(user)
        assert client.get(rec["attachment_url"]).status_code == 404

    # WEBP 先轉 PNG 再遮蔽
    from PIL import Image
    buf = io.BytesIO()
    Image.open(io.BytesIO(make_png())).save(buf, "WEBP")
    login("student1")
    later = next_school_day(3, unique=True)  # 3 天後可能剛好放假 (例：12/22 → 12/25)
    res = client.post("/api/student/leave-requests", data={**LEAVE, "start_date": later, "end_date": later,
                                                         "attachment": (io.BytesIO(buf.getvalue()), "證明.webp")},
                      content_type="multipart/form-data")
    assert res.status_code == 201, res.get_json()
    assert res.get_json()["data"]["attachment_name"].endswith(".png")
