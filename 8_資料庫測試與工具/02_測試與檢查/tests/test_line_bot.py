"""LINE 官方帳號「自己問就回」(campus/line_bot.py)：簽章、四個指令、沒綁定、家長與老師、敏感內容不出現。

不連外網：送到 LINE 的回覆一律攔下來檢查。
"""
import base64
import hashlib
import hmac
import json
import re
import time
from datetime import datetime

import pytest

import app as app_module
from campus import line_binding, line_bot
from campus.common import store

SECRET = "test-channel-secret"
SITE = "https://school.example"
ME = "U" + "a" * 32


@pytest.fixture
def line(client, monkeypatch):
    """line("我的通知") → 回覆文字；line.sent 是每一則送給 LINE 的訊息"""
    monkeypatch.setenv("LINE_CHANNEL_SECRET", SECRET)
    monkeypatch.setenv("LINE_CHANNEL_ACCESS_TOKEN", "test-token")
    monkeypatch.setenv("PUBLIC_SITE_URL", SITE)
    monkeypatch.delenv("LINE_LIFF_ID", raising=False)  # 這裡測網站網址；固定連結在 test_line_links.py
    line_bot._seen_events.clear()
    line_bot._bind_fails.clear()
    sent = []
    monkeypatch.setattr(line_bot, "send_reply", lambda token, message: sent.append(message))

    def post(events, signature=None):
        body = json.dumps({"destination": "x", "events": events}, ensure_ascii=False).encode("utf-8")
        sig = signature or base64.b64encode(hmac.new(SECRET.encode(), body, hashlib.sha256).digest()).decode()
        return client.post("/api/line/webhook", data=body, headers={"X-Line-Signature": sig, "Content-Type": "application/json"})

    def say(text, user=ME, source=None, **event):
        before = len(sent)
        res = post([{"type": "message", "replyToken": "r", "source": source or {"type": "user", "userId": user},
                     "message": {"type": "text", "text": text}, **event}])
        assert res.status_code == 200
        return sent[-1]["text"] if len(sent) > before else None

    say.post, say.sent = post, sent
    return say


def bind(username, user=ME):
    with store.lock:
        store.section("line_bindings", dict)[user] = username


# ---------- 簽章與設定 ----------

def test_webhook_needs_secret_and_valid_signature(client, line, monkeypatch):
    assert line.post([], signature="bad").status_code == 401
    assert client.post("/api/line/webhook", data=b"{}").status_code == 401
    assert line.post([], signature="中文簽章".encode().decode("latin-1")).status_code == 401
    assert line.post([]).status_code == 200  # LINE 後台按「驗證」送的就是空事件
    monkeypatch.delenv("LINE_CHANNEL_SECRET")
    assert line.post([]).status_code == 503
    assert line.sent == []


def test_bad_payload_is_rejected_not_crashed(client, line):
    for body in (b"not json", b"[]", b'{"events": "x"}'):
        sig = base64.b64encode(hmac.new(SECRET.encode(), body, hashlib.sha256).digest()).decode()
        assert client.post("/api/line/webhook", data=body, headers={"X-Line-Signature": sig}).status_code == 400
    assert line.post([None, 1, {}, {"type": "unfollow"}]).status_code == 200
    assert line.sent == []


def test_redelivered_event_is_answered_once(line):
    assert line("我的通知", webhookEventId="E1")
    assert line("我的通知", webhookEventId="E1") is None


def test_reply_api_only_never_push():
    with open(line_bot.__file__, encoding="utf-8") as f:
        src = f.read()
    assert "/message/push" not in src and "/message/multicast" not in src and "/message/broadcast" not in src
    assert line_bot.REPLY_URL.endswith("/message/reply")


# ---------- 沒綁定、歡迎、訪客 ----------

@pytest.mark.parametrize("text", ["我的通知", "還差幾學分", "我的課表", "我的申請", "你好"])
def test_unbound_user_is_told_to_bind(line, text):
    reply = line(text)
    assert "請先到網站「全部功能」綁定 LINE" in reply and f"{SITE}/#allservices" in reply


def test_follow_event_is_left_to_line_official_account_welcome(line):
    """加好友的歡迎訊息由 LINE 官方帳號後台發，程式不重複回 (綁定成功的回覆在下面另外測)"""
    event = {"type": "follow", "replyToken": "r", "source": {"type": "user", "userId": ME}}
    before = len(line.sent)
    assert line.post([event]).status_code == 200
    bind("student1")
    assert line.post([event]).status_code == 200
    assert len(line.sent) == before


@pytest.mark.parametrize("text,part", [("訪客", "#visit"), ("交通資訊", "#traffic"), ("聯絡我們", "02-2632-1181"), ("行事曆", "#calendar")])
def test_visitor_menu_words_work_without_binding(line, text, part):
    assert part in line(text)


def test_groups_never_get_personal_data(line):
    bind("student1")
    group = {"type": "group", "groupId": "C1", "userId": ME}
    assert "一對一聊天" in line("我的課表", source=group)
    assert line("大家好", source=group) is None  # 一般聊天不插話


# ---------- 在聊天室輸入代碼綁定 ----------

def test_bind_by_typing_code_then_welcome(client, login, line):
    login("student1")
    code = client.post("/api/line/bind/start").get_json()["data"]["code"]
    reply = line(f" {code} ")
    assert "LINE 綁定完成" in reply
    for command in line_bot.COMMANDS:
        assert command in reply
    assert line_binding.username_for_line_user(ME) == "student1"
    assert "代碼不對或已經過期" in line(code)  # 用過就失效


def test_code_guessing_is_limited(client, login, line):
    login("student1")
    code = client.post("/api/line/bind/start").get_json()["data"]["code"]
    wrong = f"{(int(code) + 1) % 1000000:06d}"
    for _ in range(line_bot.BIND_FAIL_LIMIT):
        assert "代碼不對" in line(wrong)
    assert "太多次" in line(code)  # 就算接著猜對也不給過
    assert line_binding.username_for_line_user(ME) is None


def test_expired_code_is_rejected(client, login, line):
    login("student1")
    code = client.post("/api/line/bind/start").get_json()["data"]["code"]
    store.section("line_bind_codes", dict)[code]["expires"] = time.time() - 1
    assert "過期" in line(code)


def test_site_offers_chat_binding_only_after_webhook_works(client, login, line, monkeypatch):
    monkeypatch.setenv("LINE_OA_ID", "@abc")
    login("student1")
    assert client.post("/api/line/bind/start").get_json()["data"]["chat_ready"] is False
    line.post([])
    data = client.post("/api/line/bind/start").get_json()["data"]
    assert data["chat_ready"] is True and data["oa_url"].endswith("@abc")
    bind("student1")
    assert "LINE 綁定完成" in line(data["bound_text"])  # LIFF 綁好後代送的文字，收到就回歡迎訊息


# ---------- 學生 ----------

def test_student_notifications(line):
    bind("student1")
    reply = line("我的通知")
    assert reply.startswith("🔔 我的通知") and f"{SITE}/#notif-center" in reply
    assert "則未讀" in reply.splitlines()[0]
    rows = [x for x in reply.splitlines() if x.startswith(("●", "・"))]
    assert 1 <= len(rows) <= 5
    assert len(line.sent[-1]["quickReply"]["items"]) == 4


def test_read_notifications_are_not_counted_as_unread(client, login, line):
    bind("student1")
    login("student1")
    with app_module.app.test_request_context("/"):
        app_module.start_login_session(app_module.load_login_user("student1"))
        items = line_bot.collect_notifications(lambda p: app_module.internal_get(p) or {}, "學生", datetime.now().date())
    client.post("/api/notifications/read", json={"all": True, "ids": [n["id"] for n in items]})
    reply = line("我的通知")
    assert "沒有未讀" in reply.splitlines()[0] and "●" not in reply


def test_notification_ids_match_the_site_bell():
    """id 要跟 static/index.html buildNotifications 一樣，網站按過已讀，LINE 才不會又算未讀"""
    with open("static/index.html", encoding="utf-8") as f:
        html = f.read()
    for piece in ("`todo-${a.key}`", "`notice-${n.id}`", "`hw-${a.id}-overdue`", "`hw-${a.id}-soon`", "`leave-${r.id}-${r.status}`",
                  "`absence-${r.id}`", "`counsel-${r.id}`", "`att-${c.course_name}-${c.level}`", "`schfav-${s.id}-",
                  "`cal-${e.id}-", "`meet-${m.id}-"):
        assert piece in html, piece


def test_student_credits(line):
    bind("student1")
    reply = line("還差幾學分？")
    assert re.search(r"已修 \d+ 學分", reply) and re.search(r"還差 \d+ 學分", reply)
    assert "還缺的類別" in reply and f"{SITE}/#indicators" in reply


def test_student_schedule_today_and_tomorrow(line):
    bind("student1")
    reply = line("我的課表")
    assert "今天 " in reply and "明天 " in reply and f"{SITE}/#timetable" in reply


def test_schedule_lines_show_time_course_room_and_holiday(monkeypatch):
    day = datetime(2026, 12, 21).date()
    row = {"period_start": "1", "period_end": 2, "course_name": "資料庫", "classroom": "C406", "class_name": ""}
    periods = {"1": ["08:30", "09:20"], "2": ["09:30", "10:20"]}
    monkeypatch.setattr(line_bot, "_holiday_name", lambda d: "")
    assert line_bot._day_lines("明天", day, [row], periods)[1:] == ["明天 12/21（一）", "・08:30–10:20 資料庫　C406"]
    assert line_bot._day_lines("明天", day, [], periods)[-1] == "沒有課"
    monkeypatch.setattr(line_bot, "_holiday_name", lambda d: "元旦")
    assert line_bot._day_lines("明天", day, [row], periods)[-1] == "放假：元旦"


def test_student_applications_show_current_stage():
    data = {
        "/api/applications/mine": {"data": [
            {"business_name": "停修申請", "status": "審核中", "current_stage": 1, "stages": [{"name": "送出"}, {"name": "導師簽核", "role": "老師"}, {"name": "完成"}]},
            {"business_name": "校外實習", "status": "已完成", "current_stage": 1, "stages": [{"name": "送出"}, {"name": "完成"}]},
            {"business_name": "休學", "status": "已退回", "current_stage": 0, "stages": [{"name": "送出"}],
             "summary": "在「導師」被退回：家裡經濟因素"}]},
        "/api/student/dashboard": {"leave": {"items": [
            {"status": "待審核", "start_date": "2026-12-02", "end_date": "2026-12-04", "stage_label": "導師", "reason": "看身心科"}]}},  # 固定日期
        "/api/internship/mine": {"data": {"status": "待導師審核"}},
    }
    text = "\n".join(line_bot.collect_applications(lambda p: data.get(p, {}), "學生"))
    assert "第 2/3 關：導師簽核（等班導簽核）" in text and "請假 12/02～12/04" in text and "等導師審核" in text
    assert "待導師審核" in text and "校外實習" not in text
    assert "經濟" not in text and "身心" not in text  # 退件原因、請假原因不放


def test_application_stage_names_who_signs_without_teacher_info():
    """12/24：「第 n/m 關：關名」後面加「（等 ○○ 簽核）」，寫身分或處室，不寫老師姓名"""
    def row(stage, fields=None):
        app = {"business_name": "校外實習申請", "status": "審核中", "current_stage": 1, "fields": fields or {},
               "stages": [{"name": "線上送出"}, stage, {"name": "完成"}]}
        return "\n".join(line_bot.collect_applications(lambda p: {"data": [app]} if p == "/api/applications/mine" else {}, "學生"))
    assert "第 2/3 關：導師簽章（等班導簽核）" in row({"name": "導師簽章", "role": "老師"})
    assert "（等科主任簽核）" in row({"name": "科主任簽章", "role": "老師"})
    assert "（等任課老師簽核）" in row({"name": "任課教師簽章", "role": "老師"}, {"teacher": "林志明 老師"})
    assert "（等指導老師簽核）" in row({"name": "專題指導老師簽核", "role": "老師"}, {"advisor": "嚴竹華"})
    assert "（等教務處註冊組簽核）" in row({"name": "教務處註冊組", "role": "行政人員"})
    assert "（等教務處課務組簽核）" in row({"name": "課務組核備", "role": "教職員"})
    assert "（等研究發展處簽核）" in row({"name": "研究發展處", "role": "行政人員"})
    assert "（等資管科辦簽核）" in row({"name": "資管科辦公室審核", "role": "行政人員"})
    assert "（等家長簽核）" in row({"name": "家長同意", "role": "家長"})
    text = row({"name": "任課教師簽章", "role": "老師"}, {"teacher": "林志明 老師"})
    assert "林志明" not in text and "分機" not in text  # 不放老師個人資料


def test_chair_signed_by_office_says_so():
    """12/24：科主任沒有帳號、由科辦代簽時，LINE 寫「（等科主任簽核，由科辦代為送簽）」，跟網站提示一致"""
    def row(by_office):
        app = {"business_name": "校外實習申請", "status": "審核中", "current_stage": 2, "current_by_office": by_office,
               "stages": [{"name": "線上送出"}, {"name": "導師簽章", "role": "老師"},
                          {"name": "科主任簽章", "role": "老師"}, {"name": "研究發展處", "role": "行政人員"}, {"name": "完成"}]}
        return "\n".join(line_bot.collect_applications(lambda p: {"data": [app]} if p == "/api/applications/mine" else {}, "學生"))
    assert "第 3/5 關：科主任簽章（等科主任簽核，由科辦代為送簽）" in row(True)
    assert "第 3/5 關：科主任簽章（等科主任簽核）" in row(False)


def test_other_text_lists_commands_and_search_link(line):
    bind("student1")
    reply = line("今天天氣如何")
    assert line_bot.HELP_TEXT in reply and f"{SITE}/#assistant" in reply
    line.post([{"type": "message", "replyToken": "r", "source": {"type": "user", "userId": ME}, "message": {"type": "sticker"}}])
    assert line_bot.HELP_TEXT in line.sent[-1]["text"]


def test_disabled_account_gets_nothing(line, monkeypatch):
    bind("student1")
    real = app_module.load_login_user
    from campus.common import deps
    monkeypatch.setattr(deps, "load_login_user", lambda u: {**real(u), "is_active": 0})
    for command in line_bot.COMMANDS:
        assert "已停用" in line(command)


# ---------- 家長、老師、行政人員 ----------

def test_parent_sees_own_child_only(line):
    bind("parent1")
    for command in ("我的通知", "還差幾學分", "我的課表", "我的申請"):
        reply = line(command)
        assert "王小明" in reply.splitlines()[0]
        assert "李美華" not in reply
    bind("parent2")
    assert "李美華" in line("還差幾學分").splitlines()[0]


def test_teacher_gets_approvals_and_class_reminders(line):
    bind("teacher1")
    reply = line("我的通知")
    assert "待簽核與提醒" in reply.splitlines()[0]
    assert "等你審核" in reply or "請到網站查看" in reply
    assert [i["action"]["text"] for i in line.sent[-1]["quickReply"]["items"]] == ["我的通知", "我的課表"]
    assert "我的授課" in line("我的課表")
    assert "學生和家長用" in line("還差幾學分") and "我的通知" in line("我的申請")


def test_office_staff_gets_pending_cases(line):
    bind("staff1")
    assert f"{SITE}/staff-admin" in line("我的通知")
    assert "沒有課表" in line("我的課表")


# ---------- 隱私 ----------

@pytest.mark.parametrize("username", ["student1", "parent1", "teacher1", "staff1"])
def test_replies_never_contain_scores_or_id_numbers(line, username):
    bind(username)
    for command in line_bot.COMMANDS:
        reply = line(command)
        assert not re.search(r"\d+(\.\d+)?\s*分(?![機鐘])", reply), reply
        assert not re.search(r"[A-Z][12]\d{8}", reply), reply
        assert "不及格" not in reply and "平均" not in reply


def test_grade_warning_is_one_fixed_sentence(line, monkeypatch):
    bind("student1")
    from campus.common import deps
    real = deps.internal_get
    monkeypatch.setattr(deps, "internal_get", lambda p: {"status": "success", "warning_level": "critical", "warning_details": ["程式設計 55 分"]}
                        if p == "/api/student/early-warning" else real(p))
    reply = line("我的通知")
    assert reply.count("有一則成績預警，請到網站查看") == 1 and "55" not in reply


def test_clean_hides_sensitive_text():
    assert line_bot.clean("程式設計 55 分，不及格") == line_bot.GRADE_TEXT
    assert "A123456789" not in line_bot.clean("身分證 A123456789 補件")
    assert line_bot.clean("會議 10 分鐘後開始") == "會議 10 分鐘後開始"
    assert line_bot.clean("申請中文成績單") == "申請中文成績單"


def test_staff_items_hide_private_details():
    alerts = [{"key": "w1", "type": "預警", "title": "王小明：學業很嚴重，建議找他談談"},
              {"key": "w2", "type": "預警", "title": "李美華：學業嚴重，建議找他談談"},
              {"key": "l1", "type": "請假", "title": "王小明 申請病假，等你審核", "detail": "發燒"},
              {"key": "a1", "type": "線上申辦", "title": "王小明 送出「低收入戶學雜費減免」，等待生輔組簽核"},
              {"key": "p1", "type": "家長留言", "title": "王大明 留言：孩子最近情緒不好"}]
    items = line_bot._Items()
    line_bot._staff_items(items, alerts)
    rows = line_bot._merge_same([{**n, "read": False} for n in items])
    text = "\n".join(f"{r['title']} {r['count']}" for r in rows)
    assert "有學生成績預警，請到網站查看 2" in text and "王小明 請假，等你審核" in text
    for secret in ("病假", "發燒", "低收", "情緒", "很嚴重", "李美華"):
        assert secret not in text


def test_failure_in_one_command_still_answers(line, monkeypatch):
    bind("student1")

    def boom(ctx):
        raise RuntimeError("x")
    monkeypatch.setitem(line_bot.HANDLERS, "我的通知", boom)
    assert "稍後再試" in line("我的通知")


# ---------- 讓使用者知道有這些指令 ----------

def test_rich_menu_has_the_four_commands_and_correct_images():
    from PIL import Image
    from tools import setup_richmenu
    menus = {m["alias"]: m for m in setup_richmenu.build_menus()}
    texts = [a["action"].get("text") for a in menus["ukn-student"]["areas"]]
    assert all(command in texts for command in line_bot.COMMANDS)
    assert set(menus) == {"ukn-main", "ukn-student", "ukn-visitor"}  # 12/28 起只留學生、訪客
    assert [a["action"]["richMenuAliasId"] for a in menus["ukn-main"]["areas"]] == ["ukn-student", "ukn-visitor"]
    assert set(setup_richmenu.RETIRED_ALIASES) == {"ukn-insider", "ukn-staff"}
    for menu in menus.values():
        with Image.open(menu["image"]) as im:
            assert im.size == (2500, 1686)
        for a in menu["areas"]:
            b = a["bounds"]
            assert b["x"] + b["width"] <= 2500 and b["y"] + b["height"] <= 1686
            action = a["action"]
            if action["type"] == "message":  # 選單送出的每個詞，本站都要答得出來
                assert line_bot.command_of(action["text"]) or line_bot.visitor_reply(action["text"], SITE), action


def test_every_bind_button_has_the_hint():
    with open("static/index.html", encoding="utf-8") as f:
        html = f.read()
    with open("static/js/campus-shell.js", encoding="utf-8") as f:
        js = f.read()
    assert "data-line-bind-hint" in html
    assert "綁定後，在 LINE 就能查通知、學分、課表、申請進度" in js and js.count("lineBindHint()") >= 4
    with open("static/js/tour.js", encoding="utf-8") as f:
        assert "綁定 LINE 後，在 LINE 按「我的通知」" in f.read()


@pytest.mark.parametrize("q", ["LINE", "綁定", "LINE 怎麼綁定", "LINE 可以輸入什麼指令", "LINE 可以查什麼"])
def test_smart_search_explains_binding_and_commands(client, login, q):
    def text():
        card = client.post("/api/assistant/ask", json={"question": q}).get_json()["card"]
        return json.dumps(card, ensure_ascii=False)
    visitor = text()
    login("student1")
    student = text()
    for answer in (visitor, student):
        for command in line_bot.COMMANDS:
            assert command in answer, (q, command)
    login("teacher1")
    assert "待簽核" in text()


def test_bind_welcome_points_students_to_student_menu_only():
    # 12/28 起 LINE 選單只有學生專區、訪客專區
    assert "「學生專區」" in line_bot.welcome_bound(SITE, "學生")
    teacher = line_bot.welcome_bound(SITE, "老師")
    assert "學生專區" not in teacher and "校內人士" not in teacher and "直接輸入" in teacher
