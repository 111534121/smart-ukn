"""學校信箱公告匯入：存進既有校園公告，newsid 去重，依公告對象決定誰看得到，進通知中心不發 LINE"""
import pytest

from campus import announce_ingest as ai

URL = "/api/campus/announcements/ingest"
TOKEN = "test-ingest-token"
HEAD = {"X-Ingest-Token": TOKEN}

STUDENT_MAIL = """公告單位：學生事務處 課外活動組
連絡電話：(02)2632-1181 分機 430
公告對象：全校學生、全體教職員
公告標題：115學年度第2學期 社團博覽會
公告內容：社團博覽會將於 3/4 在康寧廣場舉行，
歡迎同學踴躍參加。
附件連結：https://ec.ukn.edu.tw/News/down_check.aspx?newsid=98765
"""
STAFF_MAIL = """公告單位：人事室
聯絡電話：分機 310
公告對象：全體教職員
公告標題：教職員年終考核資料繳交
公告內容：請於 1/10 前繳交。
"""


@pytest.fixture(autouse=True)
def token(monkeypatch):
    monkeypatch.setenv("ANNOUNCE_INGEST_TOKEN", TOKEN)
    from dashboard import demo_data
    backup = [dict(a) for a in demo_data.DEMO_ANNOUNCEMENTS]  # 示範資料來源拿的是同一個 list，原地還原
    yield
    demo_data.DEMO_ANNOUNCEMENTS[:] = backup


def mail(body, **kw):
    return {"from": "學校公告系統 <bbs3@g.ukn.edu.tw>", "subject": "【公告】測試", "date": "2026-12-24T09:30:00", "body": body, **kw}  # 固定日期：信件日期只拿來去重，跟今天無關


def titles(client):
    return [a["title"] for a in client.get("/api/campus/announcements").get_json()["data"]]


def test_parse_fields_and_audience():
    p = ai.parse_body(STUDENT_MAIL)
    assert p["office"] == "學生事務處 課外活動組" and p["phone"].endswith("分機 430")
    assert p["title"] == "115學年度第2學期 社團博覽會" and "歡迎同學踴躍參加" in p["content"]
    assert p["newsid"] == "98765" and p["attachment"].endswith("newsid=98765")
    assert ai.audience_for(p["target_text"]) is None
    staff = ai.parse_body(STAFF_MAIL)
    assert staff["phone"] == "分機 310" and ai.audience_for(staff["target_text"]) == "staff"


def test_token_json_and_sender_checks(client, monkeypatch):
    assert client.post(URL, json=mail(STUDENT_MAIL)).status_code == 401
    assert client.post(URL, json=mail(STUDENT_MAIL), headers={"X-Ingest-Token": "wrong"}).status_code == 401
    assert client.post(URL, data="body=x", headers=HEAD).status_code == 415
    assert client.post(URL, json=mail(STUDENT_MAIL, **{"from": "someone@gmail.com"}), headers=HEAD).status_code == 400
    monkeypatch.setenv("ANNOUNCE_INGEST_TOKEN", "")
    assert client.post(URL, json=mail(STUDENT_MAIL), headers=HEAD).status_code == 503


def test_ingest_dedupe_visibility_and_notification(client, login, monkeypatch):
    pushed = []
    import interaction
    monkeypatch.setattr(interaction, "push", lambda targets, type_, title, *a, **k: pushed.append((targets, type_, title)))
    res = client.post(URL, json=mail(STUDENT_MAIL), headers=HEAD)
    assert res.status_code == 201, res.get_json()
    data = res.get_json()["data"]
    assert data["source"] == "學校公告系統（信箱匯入）" and data["url"].endswith("newsid=98765")
    again = client.post(URL, json=mail(STUDENT_MAIL, date="2026-12-25"), headers=HEAD).get_json()  # 固定日期：換一天寄同一則，測 newsid 去重
    assert again["duplicate"] is True  # 同一個 newsid 不重複上架
    assert client.post(URL, json=mail(STAFF_MAIL), headers=HEAD).status_code == 201
    assert client.post(URL, json=mail(STAFF_MAIL), headers=HEAD).get_json()["duplicate"] is True  # 沒 newsid：標題+日期去重
    assert len(pushed) == 2 and all(t == "announcement" for _, t, _ in pushed)
    assert {"role": "學生"} in pushed[0][0] and {"role": "學生"} not in pushed[1][0]

    assert "115學年度第2學期 社團博覽會" in titles(client) and "教職員年終考核資料繳交" not in titles(client)  # 未登入
    login("student1")
    assert "115學年度第2學期 社團博覽會" in titles(client) and "教職員年終考核資料繳交" not in titles(client)
    client.post("/api/auth/logout")
    login("parent1")
    assert "教職員年終考核資料繳交" not in titles(client)
    client.post("/api/auth/logout")
    login("teacher1")
    assert {"115學年度第2學期 社團博覽會", "教職員年終考核資料繳交"} <= set(titles(client))
    row = next(a for a in client.get("/api/campus/announcements").get_json()["data"] if a["title"] == "教職員年終考核資料繳交")
    assert row["source"] == "學校公告系統（信箱匯入）"


def test_no_line_push(client, monkeypatch):
    calls = []
    from campus import line_notifications
    for name in dir(line_notifications):
        if name.startswith("push") or name.startswith("send"):
            monkeypatch.setattr(line_notifications, name, lambda *a, **k: calls.append(a))
    assert client.post(URL, json=mail(STUDENT_MAIL), headers=HEAD).status_code == 201
    assert calls == []
    src = open(ai.__file__, encoding="utf-8").read()
    assert "line_notifications" not in src and "line_bot" not in src
