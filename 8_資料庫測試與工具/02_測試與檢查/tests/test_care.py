"""智慧搜尋「關懷轉介」(試算表「智慧搜尋回答規則」第 75、89、107 列)：最優先顯示、四種身分都看得到、完全不記錄"""
import os
import re

import pytest

import app as app_module
import assistant
from assistant import care, search_stats

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
USERS = [None, "S112001", "parent1", "teacher1"]
UNSURE = ("我不太確定你要查什麼", "本站沒有這項資料", "記錄下來", "記錄至")


@pytest.fixture
def traces(monkeypatch):
    """記下所有會留紀錄或送 AI 的呼叫；Claude 假裝有開"""
    calls = []
    monkeypatch.setattr(assistant.deps, "log_search", lambda *a: calls.append(("log_search", a)))
    monkeypatch.setattr(assistant.deps, "record_unmatched_query", lambda *a: calls.append(("unmatched", a)))
    monkeypatch.setattr(app_module, "log_search", lambda *a: calls.append(("log_search", a)))
    monkeypatch.setattr(app_module, "record_unmatched_query", lambda *a: calls.append(("unmatched", a)))
    monkeypatch.setattr(search_stats, "record_search", lambda *a, **k: calls.append(("popular", a)))
    monkeypatch.setattr(assistant, "claude_enabled", lambda: True)
    monkeypatch.setattr(assistant, "_too_many", lambda *_: False)
    monkeypatch.setattr(assistant, "ask_claude", lambda *a: calls.append(("claude", a)))
    return calls


def ask(client, q, user=None):
    if user:
        assert client.post("/api/auth/login", json={"username": user, "password": "123456"}).status_code == 200
    res = client.post("/api/assistant/ask", json={"question": q})
    assert res.status_code == 200, res.get_json()
    return res.get_json()


@pytest.mark.parametrize("user", USERS)
@pytest.mark.parametrize("q", ["壓力很大撐不下去了", "好難過", "壓力 很大", "我不想活了怎麼辦", "學生說想自殺怎麼辦", "朋友一直說不想活"])
def test_care_shows_for_everyone_and_leaves_no_trace(client, traces, user, q):
    d = ask(client, q, user)
    c = d["care"]
    assert c["center"]["location"] == "行政大樓 1 樓" and c["center"]["phone"] == "(02)2632-1181 轉 440～443"
    assert "諮商申請系統" in c["center"]["booking"]
    assert c["hotline"]["phone"] == "1925" and "24 小時" in c["hotline"]["hours"]
    assert d["card"] is None and d["flows"] == [] and d["rules"] == [] and d["contacts"] == [] and d["digest"] is None
    assert not any(w in str(d) for w in UNSURE)
    assert traces == []


@pytest.mark.parametrize("w", ["壓力很大", "壓力好大", "撐不下去", "不想活", "活不下去", "想死", "自殺", "輕生", "自殘", "自傷", "想放棄", "好難過"])
def test_care_required_words(w):
    assert care.is_care(f"我{w}")


@pytest.mark.parametrize("q", ["心理學幾學分", "心理諮商怎麼預約", "壓力", "抗壓力課程", "減輕生活負擔的助學金", "年輕生活營", "來自殘障家庭的補助", "請假"])
def test_care_does_not_trigger(client, q):
    assert not care.is_care(q)
    assert "care" not in ask(client, q)


def test_normal_search_is_still_recorded(client, traces):
    ask(client, "心理學幾學分")
    assert "log_search" in [k for k, _ in traces] and "popular" in [k for k, _ in traces]


@pytest.mark.parametrize("user", USERS)
def test_care_keeps_the_original_answer_below(client, traces, user):
    d = ask(client, "壓力很大撐不下去了，請假怎麼申請", user)
    assert d["care"] and d["card"]["topic"] == "leave" and d["card"]["asked"] == "how"
    assert d["question"] == "壓力很大撐不下去了，請假怎麼申請"
    assert not any(w in str(d) for w in UNSURE)
    assert traces == []


def test_care_only_searches_a_real_question():
    assert care.other_question("學生說想自殺怎麼辦") == "" and care.other_question("最近壓力很大睡不著") == ""
    assert "學生證" in care.other_question("好難過，學生證掉了怎麼辦")
    assert "休學" in care.other_question("想放棄，想休學怎麼辦")


def test_care_comes_before_every_limit_and_error(client, traces, monkeypatch, caplog):
    monkeypatch.setattr(assistant, "_too_many", lambda *_: True)
    assert ask(client, "好難過")["care"]
    assert ask(client, "撐不下去" + "很長" * 200)["care"]

    def broken(*_):
        raise RuntimeError("壞掉")
    monkeypatch.setattr(assistant, "retrieve", broken)
    d = ask(client, "想死，請假怎麼申請")
    assert d["care"] and d["card"] is None
    assert "想死" not in caplog.text and "請假怎麼申請" not in caplog.text


def test_care_leaves_nothing_in_the_real_stores(client):
    """不換掉紀錄函式，直接看搜尋紀錄、對不到的詞、評價、常見搜尋裡有沒有留下東西"""
    from campus.common import store
    stores = (app_module.DEMO_SEARCH_LOGS, app_module.DEMO_UNMATCHED_QUERIES, app_module.DEMO_SEARCH_FEEDBACK)
    before = [list(x) for x in stores]
    for q in ("壓力很大撐不下去了", "好難過", "好難過，獎學金怎麼申請"):
        ask(client, q)
        r = client.post("/api/search", json={"query": q}).get_json()
        assert r["care"] and "1925" in r["answer"] and "440～443" in r["answer"] and not any(w in r["answer"] for w in UNSURE)
        assert client.post("/api/feedback", json={"query": q, "helpful": 0}).status_code == 201
        assert client.get("/api/assistant/suggest", query_string={"q": q}).get_json()["data"] == []
    assert [list(x) for x in stores] == before
    assert not (store.data.get("search_card_stats") or {}).get("counts")


def test_care_contact_matches_the_office_directory():
    row = next(c for c in app_module.CAMPUS_CONTACT_DIRECTORY if c["office"] == care.CARE_CARD["center"]["office"])
    assert row["location"] == care.CARE_CARD["center"]["location"] and "440～443" in row["phone"]


def test_browser_word_list_is_the_same():
    with open(os.path.join(ROOT, "static", "js", "search-card.js"), encoding="utf-8") as f:
        js = f.read()
    for name, words in (("CARE_WORDS", care.CARE_WORDS), ("CARE_EXCLUDES", care.CARE_EXCLUDES)):
        block = re.search(rf"const {name} = \[(.*?)\];", js, re.S).group(1)
        assert tuple(re.findall(r"'([^']+)'", block)) == words


# ---------- 12/28 關心的話：一般問題帶到身體不舒服、家裡有事，回答卡最上面先關心一句 ----------
def test_comfort_line_words():
    assert care.comfort_line("我發燒兩天沒去上課，要怎麼請假？").startswith("身體不舒服辛苦了")
    assert care.comfort_line("家人過世要請幾天").startswith("很遺憾")
    assert care.comfort_line("休學怎麼申請") == ""
    assert care.comfort_line("壓力很大撐不下去") == ""  # 關懷轉介另外處理，不重複


@pytest.mark.parametrize("user", USERS)
def test_fever_card_cares_then_shows_leave_steps(client, login, user):
    if user:
        login(user)
    card = client.post("/api/assistant/ask", json={"question": "發燒"}).get_json()["card"]
    assert card["topic"] == "leave"
    assert card["comfort"].startswith("身體不舒服辛苦了") and card["comfort"].endswith("下面是請假的方式：")
    assert "請假單" in card["first"] or "請假" in card["first"]
    assert "沒有請假紀錄" not in card["first"]
    plain = client.post("/api/assistant/ask", json={"question": "休學怎麼申請"}).get_json()["card"]
    assert not plain.get("comfort")
