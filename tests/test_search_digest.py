"""智慧搜尋「整理頁」(assistant/topics.py) 與 12/14 老師意見：
- 「減免」「學雜費減免」不再被歸到獎助學金檢核；減免分 ①就學貸款 ②身分別學雜費減免，獎學金另一類
- 結果先整理成分類清單，每項都有連結 (本站功能、官網原文、承辦處室)
- 以資圖中心＋資管科為主；其他處室的問題只給正確處室連結
"""
import json
import re
import os

import pytest

from assistant import topics

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def ask(client, q):
    res = client.post("/api/assistant/ask", json={"question": q})
    assert res.status_code == 200
    return res.get_json()


def urls(digest):
    return [i["url"] for g in digest["groups"] for i in g["items"]]


@pytest.mark.parametrize("q", ["減免", "學雜費減免", "就學貸款", "低收入戶減免", "身障學雜費"])
def test_tuition_topic_has_two_kinds(client, q):
    d = ask(client, q)["digest"]
    assert d["topic"] == "tuition"
    names = [g["name"] for g in d["groups"]]
    assert "① 就學貸款" in names and "② 身分別學雜費減免" in names  # 指名身分時 ② 排前面 (見下面的測試)
    titles = " ".join(i["title"] for g in d["groups"] if g["name"].startswith("②") for i in g["items"])
    for identity in ("低收入戶", "中低收入戶", "身心障礙"):
        assert identity in titles
    assert "/#scholarship" not in urls(d)  # 減免不是獎助學金
    assert any(r["q"] == "獎學金" for r in d["related"])


def test_tuition_no_longer_routes_to_scholarship_feature(client):
    for q in ("減免", "學雜費減免"):
        data = ask(client, q)
        assert "獎助學金檢核" not in data["understood_as"]
        assert "獎助學金" not in data["answer"].split("\n")[0]


@pytest.mark.parametrize("q", ["獎學金", "清寒獎助學金"])
def test_scholarship_is_separate_topic(client, q):
    d = ask(client, q)["digest"]
    assert d["topic"] == "scholarship"
    assert "/#scholarship" in urls(d)


@pytest.mark.parametrize("q, url", [("專題", "/#projects"), ("實習", "/#internship"), ("履歷", "/#internship")])
def test_im_topics_link_to_projects(client, q, url):
    assert url in urls(ask(client, q)["digest"])


def test_other_office_question_only_gives_office_link(client):
    d = ask(client, "學生證補辦")["digest"]
    kinds = {i["kind"] for g in d["groups"] for i in g["items"]}
    assert "處室" in kinds
    assert any("註冊組" in i["title"] for g in d["groups"] for i in g["items"])


def test_office_links_are_official_pages():
    with open(os.path.join(ROOT, "campus", "source_pages.json"), encoding="utf-8") as fh:
        known = {p["url"].split("?")[0].rstrip("/") for p in json.load(fh)}
    for name, url in topics.OFFICE_LINKS.items():
        assert url.startswith("https://") and url.split("?")[0].rstrip("/") in known, name


def test_digest_items_are_safe_links(client):
    for q in ("減免", "獎學金", "專題", "wifi", "借書", "學生證"):
        d = ask(client, q)["digest"]
        assert d and d["groups"]
        for u in urls(d):
            # 學校的舊系統只有 http，其他一律 https
            assert re.match(r"https://|/|http://[\w.-]+\.ukn\.edu\.tw/", u), u
            assert not u.lower().startswith("javascript")


def test_unrelated_question_still_answers(client):
    data = ask(client, "<script>alert(1)</script>")
    assert data["status"] == "success"


@pytest.mark.parametrize("q, first", [
    ("低收", "低收入戶學生"), ("中低收入戶", "中低收入戶學生"), ("身障", "身心障礙學生／身心障礙人士子女"),
    ("身心障礙", "身心障礙學生／身心障礙人士子女"), ("原住民", "原住民族學生"), ("特殊境遇", "特殊境遇家庭子女"),
    ("軍公教遺族", "軍公教遺族、現役軍人子女"),
])
def test_identity_query_puts_that_identity_first(client, q, first):
    """指名某個身分別：② 身分別減免那組排最前面、那個身分是第一項，其他身分別照樣列在下面"""
    d = ask(client, q)["digest"]
    assert d["topic"] == "tuition"
    assert d["groups"][0]["name"].startswith("② 身分別學雜費減免")
    items = [i["title"] for i in d["groups"][0]["items"]]
    assert items[0] == first and len([t for t in items if t.endswith(("學生", "子女"))]) >= 6


@pytest.mark.parametrize("q", ["助學貸款", "學貸", "貸款", "就學貸款"])
def test_loan_query_is_not_scholarship(client, q):
    data = ask(client, q)
    assert data["digest"]["topic"] == "tuition"
    assert data["digest"]["groups"][0]["name"].startswith("① 就學貸款")
    assert "獎助學金檢核" not in data["understood_as"]
    assert all(r.get("title") != "獎助學金檢核" for r in data["rules"])


@pytest.mark.parametrize("q", ["身分別", "特殊身分"])
def test_identity_general_words(client, q):
    names = [g["name"] for g in ask(client, q)["digest"]["groups"]]
    assert names[:2] == ["① 就學貸款", "② 身分別學雜費減免"]


def test_pay_tuition_adds_cashier_group(client):
    groups = ask(client, "繳學費")["digest"]["groups"]
    assert groups[-1]["name"] == "③ 繳學費"
    assert any("出納組" in i["title"] for i in groups[-1]["items"])
    assert all(g["name"] != "③ 繳學費" for g in ask(client, "減免")["digest"]["groups"])


@pytest.mark.parametrize("q", ["低收入戶", "中低收入戶", "低收"])
def test_low_income_lists_aid_but_marks_not_waiver(client, q):
    """低收入戶、中低收入戶：身分別減免後面接「也可以申請的助學金」，標明是助學金、不是減免"""
    groups = ask(client, q)["digest"]["groups"]
    names = [g["name"] for g in groups]
    i = next(k for k, n in enumerate(names) if n.startswith("②"))
    aid = groups[i + 1]
    assert "助學金" in aid["name"] and "不是減免" in aid["name"]
    assert aid["items"][0]["title"] == "學產基金低收入戶助學金"


def test_aid_group_only_for_low_income(client):
    for q in ("身障", "減免", "就學貸款"):
        assert all("不是減免" not in g["name"] for g in ask(client, q)["digest"]["groups"])


def test_loan_digest_links_online_application(client):
    items = ask(client, "就學貸款")["digest"]["groups"][0]["items"]
    assert items[0]["url"] == "/#student-loan" and items[0]["kind"] == "本站"


def test_aid_descriptions_do_not_hardcode_rules(client):
    """助學金的申請時間、能否和減免同時領不寫死：一律「詳見學校公告」並連到學務處官網"""
    groups = ask(client, "低收入戶")["digest"]["groups"]
    aid = next(g for g in groups if "不是減免" in g["name"])
    for it in aid["items"]:
        assert "詳見學校公告" in it["desc"]
        assert not any(w in it["desc"] for w in ("擇一", "一個月", "30 小時", "開學"))
        assert it["url"].startswith("https://ukn05.ukn.edu.tw/")
