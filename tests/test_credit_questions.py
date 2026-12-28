"""「學分」不等於「畢業學分」(12/24)：每一題都檢查回答的第一句，不只檢查類型"""
import pytest

import app as app_module
from assistant import credits
from campus.courses_ext import CREDIT_LIMITS_BY_PROGRAM

STUDENT, PARENT, TEACHER = "S112001", "parent1", "teacher1"


def ask(client, q, user=None):
    if user:
        assert client.post("/api/auth/login", json={"username": user, "password": "123456"}).status_code == 200
    return client.post("/api/assistant/ask", json={"question": q}).get_json()["card"]


@pytest.mark.parametrize("user", [None, STUDENT, PARENT, TEACHER])
@pytest.mark.parametrize("q,first", [
    ("暑修可以申請幾學分", "暑修每學年以 12 學分為限，應屆畢業生可加 6 學分。"),
    ("暑修可以修幾學分", "暑修每學年以 12 學分為限，應屆畢業生可加 6 學分。"),
    ("應屆畢業生暑修可以修幾學分", "暑修每學年以 12 學分為限，應屆畢業生可加 6 學分。"),
    ("暑修一學分多少錢", "暑修依授課時數計費，不是用學分算；本站沒有收費單價的資料，請洽教務處課程與教學組。"),
    ("通識要修幾學分", "大學部要在六大領域修滿 14 學分，每科 2 學分。五專資管科：進階分類通識 10 學分（只適用資管科）。"),
    ("輔系要幾學分", "輔系至少要修 20 學分，由各系從專業必修科目指定，而且要在主系的畢業學分以外加修。"),
    ("心理學幾學分", "本站沒有這項資料（「心理學」的學分數），請洽教務處課程與教學組。"),
    ("資料結構是幾學分", "「資料結構」是 3 學分（資管科修業科目表）。"),
    ("學分費", "本站沒有學分費金額的資料，請洽教務處課程與教學組。"),
    ("學分費多少", "本站沒有學分費金額的資料，請洽教務處課程與教學組。"),
    ("實習要幾學分", "資管科的實習課是 6 或 9 學分，看你修的是哪一門。"),
])
def test_same_answer_for_everyone(client, user, q, first):
    assert ask(client, q, user)["first"] == first


@pytest.mark.parametrize("q", ["每學期可以修幾學分", "這學期最多可以選幾學分", "可以修幾學分"])
def test_term_limits_by_identity(client, q):
    card = ask(client, q)
    assert card["first"] == ("每學期可以修的學分看學制和年級：五專 1～3 年級 20～32 學分；五專 4～5 年級 12～28 學分；二專在職專班 9～28 學分；"
                             "大學部 1～3 年級 15～25 學分；大學部 4 年級 9～25 學分；"
                             "進修學士班暨二年制在職專班 9～25 學分。")
    for program in CREDIT_LIMITS_BY_PROGRAM:  # 訪客看得到每個學制
        assert any(x.startswith(program) for x in card["lines"])
    assert ask(client, q, STUDENT)["first"] == "你的學制是五專 4～5 年級，每學期最少 12 學分、最多 28 學分。"


def test_term_limits_follow_the_registered_grade(client, monkeypatch):
    from campus import courses_ext
    monkeypatch.setattr(courses_ext, "student_grade", lambda *_: 2)
    assert ask(client, "每學期可以修幾學分", PARENT)["first"] == "孩子的學制是五專 1～3 年級，每學期最少 20 學分、最多 32 學分。"
    monkeypatch.setattr(courses_ext, "student_program", lambda *_: "大學部")
    assert "大學部 1～3 年級，每學期最少 15 學分、最多 25 學分" in ask(client, "每學期可以修幾學分")["first"]


def test_graduation_still_answers_graduation(client):
    assert ask(client, "畢業要幾學分")["first"] == "五專資管科畢業要 220 學分（必修 181、選修 39）。"
    assert ask(client, "我還差幾學分")["first"] == "這需要登入才能看。"
    for q in ("畢業要幾學分", "我還差幾學分", "我修了幾學分"):
        first = ask(client, q, STUDENT)["first"]
        assert first.startswith("畢業要 220 學分，你已修過") and "還差" in first


def test_credit_transfer_is_not_hijacked(client):
    card = ask(client, "學分抵免")
    assert card["topic"] not in ("graduation", "credits") and "抵免" in card["first"] and "220" not in card["first"]


def test_credit_program_uses_the_school_faq(client, monkeypatch):
    import assistant
    rows = assistant.deps.load_rules() + [{"id": 9, "official_term": "學程要修多少學分？", "keyword": "", "url": "https://daa.ukn.edu.tw/x",
                                           "content": "學分學程至少 15 學分，微學程 8–12 學分。（承辦：教務處 課程與教學組）"}]
    monkeypatch.setattr(assistant.deps, "load_rules", lambda: rows)
    assert ask(client, "學分學程要幾學分")["first"] == "學分學程至少 15 學分，微學程 8–12 學分。"


def test_general_education_says_it_is_only_for_im(client):
    assert "不是五專全部的通識學分" in "".join(ask(client, "通識要修幾學分")["lines"])


def test_no_price_is_made_up(client):
    card = ask(client, "暑修一學分多少錢")
    assert not any(ch.isdigit() for ch in card["first"] + "".join(card["lines"]))


def test_database_rule_wins_over_the_built_in_sentence(client, monkeypatch):
    import assistant
    rule = {"id": 1, "official_term": "暑修可以修幾學分？", "keyword": "", "content": "每學年以 10 學分為限。（承辦：教務處）", "url": "https://daa.ukn.edu.tw/x"}
    monkeypatch.setattr(assistant.deps, "load_rules", lambda: [rule])
    card = ask(client, "暑修可以修幾學分")
    assert card["first"] == "暑修每學年以 10 學分為限。" and card["source"]["url"] == rule["url"]


@pytest.mark.parametrize("q", ["暑修可以申請幾學分", "暑修一學分多少錢", "通識要修幾學分", "輔系要幾學分"])
def test_answers_link_to_the_official_page(client, q):
    assert ".ukn.edu.tw/" in ask(client, q)["source"]["url"]


@pytest.mark.parametrize("q,kind", [("學分學程要幾學分", "course"), ("重修最多幾學分", None), ("專題幾學分", None), ("暑期實習獎學金", None),
                                    ("學分", None), ("畢業學分", None), ("通識學分抵免", None), ("畢業前要修幾個通識學分", "general")])
def test_credit_kind(q, kind):
    assert credits.credit_kind(q) == kind


def test_built_in_sentences_match_the_school_faq():
    """程式裡備用的句子要跟匯入的官網常見問答一樣"""
    import os
    with open(os.path.join(os.path.dirname(app_module.__file__), "campus", "offline_data.json"), encoding="utf-8") as f:
        faq = f.read()
    for text in ("六大領域修滿 14 學分，每科 2 學分。", "每學年以 12 學分為限，應屆畢業生可加 6 學分。", "要，依授課時數計費，開課後原則不退費。"):
        assert text in faq
