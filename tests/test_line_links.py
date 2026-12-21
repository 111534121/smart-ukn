"""12/21 A/B 兩台備援：LINE 裡的網站連結用 liff.line.me 固定連結，tools/switch_server.py 一次切換"""
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))

from campus import line_bot  # noqa: E402
from campus.line_links import fixed_link, go_target  # noqa: E402
import setup_richmenu  # noqa: E402
import switch_server  # noqa: E402

LIFF = "2012863681-oO7EUjem"
SITE = "https://school.example"


def test_fixed_link_uses_liff_and_falls_back_to_site(monkeypatch):
    monkeypatch.setenv("LINE_LIFF_ID", LIFF)
    assert fixed_link(SITE, "/#visit") == f"https://liff.line.me/{LIFF}/go/#visit"
    assert fixed_link(SITE, "/announcements") == f"https://liff.line.me/{LIFF}/go/announcements"
    assert fixed_link(SITE, "/") == f"https://liff.line.me/{LIFF}/go/"
    monkeypatch.setenv("LINE_LIFF_ID", "壞掉的 id")
    assert fixed_link(SITE + "/", "/#visit") == f"{SITE}/#visit"
    monkeypatch.delenv("LINE_LIFF_ID")
    assert fixed_link(SITE, "/announcements") == f"{SITE}/announcements"


@pytest.mark.parametrize("rest,query,expected", [
    ("", "", "/"),
    ("announcements", "", "/announcements"),
    ("staff-admin", "a=1", "/staff-admin?a=1"),
    ("/evil.example/x", "", "/evil.example/x"),   # 不能變成 //evil.example
    ("\\evil.example", "", "/evil.example"),
])
def test_go_target_stays_on_this_site(rest, query, expected):
    assert go_target(rest, query) == expected


def test_go_route_redirects_into_the_site(client):
    for path, location in [("/liff/menu/go/", "/"), ("/liff/menu/go/announcements", "/announcements"),
                           ("/liff/menu/go/%5Cevil.example", "/evil.example")]:
        res = client.get(path)
        assert res.status_code == 302 and res.headers["Location"] == location
    for path in ("/liff/menu/go//evil.example", "/liff/menu/go/%2F%2Fevil.example"):  # 不會轉到別的網站
        res = client.get(path)
        assert res.status_code == 404 or res.headers.get("Location", "").startswith("/") and not res.headers["Location"].startswith("//")


def test_menu_page_stops_while_liff_forwards_a_fixed_link(client):
    html = client.get("/liff/menu").data.decode("utf-8")
    assert "liff.state" in html


def test_bot_replies_and_menu_use_fixed_links(monkeypatch):
    for env, _name, _path in switch_server.LIFF_PAGES:  # GitHub 上沒有 .env，5 個 LIFF ID 都要自己給
        monkeypatch.setenv(env, f"2012863681-{env[-4:].replace('_', 'x')}")
    monkeypatch.setenv("LINE_LIFF_ID", LIFF)
    monkeypatch.setenv("PUBLIC_SITE_URL", "https://smart-ukn-1210.onrender.com")
    for key in ("參觀須知", "交通資訊", "聯絡我們", "行事曆"):
        reply = line_bot.visitor_reply(key, SITE)
        reply = reply[0] if isinstance(reply, tuple) else reply
        assert f"https://liff.line.me/{LIFF}/go/" in reply and SITE not in reply
    assert f"liff.line.me/{LIFF}/go/#allservices" in line_bot.bind_prompt(SITE)
    links = {a["action"].get("uri", "") for m in setup_richmenu.build_menus() for a in m["areas"]}
    assert not [u for u in links if "onrender.com" in u]  # 換伺服器時選單不用改
    assert f"https://liff.line.me/{LIFF}/go/announcements" in links


def test_switch_server_knows_both_servers():
    assert switch_server.which("https://smart-ukn-1210.onrender.com/api/line/webhook") == "A"
    assert switch_server.which("https://smart-ukn-b.onrender.com/liff/todo") == "B"
    assert switch_server.which("https://example.ngrok-free.dev/api/line/webhook") == "其他"


def test_switch_server_checks_the_target_before_switching(monkeypatch):
    good = {"/healthz": (200, "", ""), "/liff/menu/go/announcements": (302, "", "/announcements"),
            "/api/line/webhook": (401, "", "")}

    def fake(answers):
        def http(url, data=None, timeout=90):
            path = url.split(".com", 1)[1]
            return answers.get(path, (200, "", ""))
        return http
    monkeypatch.setattr(switch_server, "http", fake(good))
    assert switch_server.check_server("https://x.onrender.com") == []
    monkeypatch.setattr(switch_server, "http", fake({**good, "/liff/todo": (404, "", ""), "/api/line/webhook": (503, "", "")}))
    problems = switch_server.check_server("https://x.onrender.com")
    assert any("/liff/todo" in p for p in problems) and any("沒填" in p for p in problems)
    monkeypatch.setattr(switch_server, "http", fake({**good, "/liff/menu/go/announcements": (404, "", "")}))
    assert any("固定連結" in p for p in switch_server.check_server("https://x.onrender.com"))
    monkeypatch.setattr(switch_server, "http", fake({"/healthz": (0, "URLError", "")}))
    assert len(switch_server.check_server("https://x.onrender.com")) == 1


def test_switch_server_plans_every_liff(monkeypatch):
    for env, _name, _path in switch_server.LIFF_PAGES:
        monkeypatch.setenv(env, f"2012863681-{env[-4:]}")
    apps = {f"2012863681-{env[-4:]}": {"view": {"type": "full", "url": "https://smart-ukn-1210.onrender.com" + path}}
            for env, _n, path in switch_server.LIFF_PAGES}
    plan = switch_server.liff_plan(apps, switch_server.SERVERS["b"])
    assert len(plan) == 5
    assert all(new.startswith(switch_server.SERVERS["b"]) and now.endswith(new.split(".com")[1]) for *_x, now, new in plan)


def test_switch_server_never_prints_secrets(monkeypatch, capsys):
    monkeypatch.setenv("LINE_LOGIN_CHANNEL_ACCESS_TOKEN", "login-token-should-not-print")
    assert switch_server.login_token() == "login-token-should-not-print"
    assert "login-token-should-not-print" not in capsys.readouterr().out
    text = open(os.path.join(ROOT, "tools", "switch_server.py"), encoding="utf-8").read()
    assert "print(token" not in text and "print(ltoken" not in text and "print(secret" not in text


def test_switch_server_knows_local_ngrok():
    """12/21 改以筆電 ngrok 為主：--to local 要認得 ngrok 網址"""
    assert switch_server.SERVERS["local"] == "https://collected-bottle-citric.ngrok-free.dev"
    assert switch_server.which("https://collected-bottle-citric.ngrok-free.dev/liff/menu") == "LOCAL"
