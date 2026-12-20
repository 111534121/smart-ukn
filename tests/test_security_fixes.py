"""CodeQL 掃描 (2026/12/20) 找到的問題：修好後要一直擋得住"""
import io
import os
import re
import time

import app as app_module

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def test_host_header_cannot_inject_html(client, monkeypatch):
    monkeypatch.delenv("PUBLIC_SITE_URL", raising=False)
    for headers in ({"X-Forwarded-Proto": 'http"><script>alert(1)</script>'}, {"Host": 'a"><script>alert(1)</script>'}):
        for path in ("/", "/login"):
            page = client.get(path, headers={**headers, "Accept": "text/html"}).get_data(as_text=True)
            assert "<script>alert(1)" not in page


def test_database_error_text_is_not_shown_to_users(client, login, monkeypatch):
    secret = "Access denied for user 'root'@'10.0.0.5' table ukn_private"

    def broken(*a, **k):
        raise RuntimeError(secret)
    monkeypatch.setattr(app_module, "db_execute", broken)
    login("admin")
    res = client.post("/api/deadlines", json={"title": "測試期限", "category": "教務", "start_date": "2099-01-01", "end_date": "2099-01-02", "semester_week": 1})
    assert res.status_code == 500
    text = res.get_data(as_text=True)
    assert "root" not in text and "ukn_private" not in text and "請稍後再試" in res.get_json()["message"]


def test_no_handler_returns_raw_exception_text():
    source = open(os.path.join(ROOT, "app.py"), encoding="utf-8").read()
    assert not re.findall(r'"message": f"[^"]*\{e\}', source)


def test_uploaded_svg_cannot_run_scripts(client, monkeypatch, tmp_path):
    (tmp_path / "x.svg").write_text("<svg xmlns='http://www.w3.org/2000/svg'><script>alert(1)</script></svg>", encoding="utf-8")
    monkeypatch.setattr(app_module, "UPLOAD_FOLDER", str(tmp_path))
    res = client.get("/uploads/x.svg")
    assert res.status_code == 200 and "sandbox" in res.headers["Content-Security-Policy"] and res.headers["X-Content-Type-Options"] == "nosniff"


def test_seal_file_name_only_uses_known_extension(tmp_path):
    from applications.seals import SealStore
    store = SealStore(str(tmp_path))
    message, stored = store.save("../../teacher1", "a.PNG", b"\x89PNG1234")
    assert message is None and stored.endswith(".png") and "/" not in stored and ".." not in stored
    assert (tmp_path / stored).exists()
    assert store.save("teacher1", "a.png/../../x", b"\x89PNG1234")[0]


def test_email_and_extension_patterns_stay_fast_and_correct():
    from assistant.answer_card import drop_280
    from campus.events import EMAIL_RE
    assert all(EMAIL_RE.match(x) for x in ("a@b.com", "a.b+c@mail.ukn.edu.tw"))
    assert not any(EMAIL_RE.match(x) for x in ("a@b", "a@b..com", "a@.com", "a b@c.com", "a@b.com ", "@b.com"))
    assert drop_280("分機 280 / 289") == "分機 289" and drop_280("分機 282、280") == "分機 282" and drop_280("分機 280") == "分機 282"
    start = time.perf_counter()
    EMAIL_RE.match("!@!." + "!." * 50000)
    drop_280("分機" + " " * 100000 + "x")
    assert time.perf_counter() - start < 1


def test_login_return_address_uses_browser_url_rules():
    page = open(os.path.join(ROOT, "static", "login.html"), encoding="utf-8").read()
    body = page[page.index("function safeReturnTo()"):page.index("const SCHOOL_OPTIONS")]
    assert "new URL(v, location.origin)" in body and "u.origin === location.origin" in body and "u.href" in body
