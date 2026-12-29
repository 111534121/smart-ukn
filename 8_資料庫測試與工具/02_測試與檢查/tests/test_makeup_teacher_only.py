"""12/27：補課找時間是老師功能 —— 智慧搜尋只推薦給老師／行政人員；API 學生、家長、訪客都擋；直接打網址顯示「這是老師使用的功能」"""
import os

from assistant import site_features

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def test_site_feature_rules_hide_makeup_from_non_teachers():
    urls = lambda role: {r["url"] for r in site_features.rules_for_role(role)}
    for role in ("學生", "家長", None):
        assert "/#makeup" not in urls(role)
    assert "/#makeup" in urls("老師") and "/#makeup" in urls("行政人員")
    assert len(site_features.rules_for_role("學生")) == len(site_features.RULES) - 1


def test_makeup_api_blocks_students(client, login):
    assert client.post("/api/timetable/makeup-slots", json={"classes": ["資管五忠"]}).status_code == 401
    login("student1")
    assert client.post("/api/timetable/makeup-slots", json={"classes": ["資管五忠"]}).status_code == 403


def test_direct_url_shows_teacher_only_notice():
    js = open(os.path.join(ROOT, "static", "js", "timetable.js"), encoding="utf-8").read()
    shell = open(os.path.join(ROOT, "static", "js", "campus-shell.js"), encoding="utf-8").read()
    assert "這是老師使用的功能" in js
    assert "if (key === 'makeup') return 'tab-makeup';" in shell
    assert "onlyRoles: ['老師', '行政人員']" in shell.split("key: 'makeup'")[1].split("\n")[0]
