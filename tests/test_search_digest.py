"""智慧搜尋「整理頁」(assistant/topics.py) 與 12/14 老師意見：
- 「減免」「學雜費減免」不再被歸到獎助學金檢核；減免分 ①就學貸款 ②身分別學雜費減免，獎學金另一類
- 結果先整理成分類清單，每項都有連結 (本站功能、官網原文、承辦處室)
- 以資圖中心＋資管科為主；其他處室的問題只給正確處室連結
"""
import json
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
    assert names[0].startswith("① 就學貸款") and names[1].startswith("② 身分別學雜費減免")
    titles = " ".join(i["title"] for i in d["groups"][1]["items"])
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


@pytest.mark.parametrize("q, url", [("專題", "/#projects"), ("實習", "/#projects"), ("履歷", "/#projects")])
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
            assert u.startswith("https://") or u.startswith("/"), u
            assert not u.lower().startswith("javascript")


def test_unrelated_question_still_answers(client):
    data = ask(client, "<script>alert(1)</script>")
    assert data["status"] == "success"
