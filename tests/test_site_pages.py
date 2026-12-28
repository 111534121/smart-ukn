"""12/20 交辦五：錯誤頁、分享預覽、跳到主要內容、資料更新日期、忘記密碼說明"""
import io
import json
import os
import re

import pytest
from PIL import Image

import app as app_module
from campus import site_pages

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HTML = {"Accept": "text/html,application/xhtml+xml"}


def read(*parts):
    with open(os.path.join(ROOT, *parts), encoding="utf-8") as f:
        return f.read()


def test_404_page_is_friendly_and_does_not_echo_the_url(client):
    r = client.get("/no-such-page<script>alert(1)</script>", headers=HTML)
    html = r.get_data(as_text=True)
    assert r.status_code == 404 and r.mimetype == "text/html"
    assert "找不到這一頁" in html and "錯誤代碼 404" in html
    assert 'href="/"' in html and 'href="/#assistant"' in html and "openIssueReport" in html
    assert "alert(1)" not in html and "__" not in re.sub(r"<script.*?</script>", "", html, flags=re.S)


def test_404_for_api_is_json_and_for_assets_is_not_a_page(client):
    r = client.get("/api/no-such-thing", headers=HTML)
    assert r.status_code == 404 and r.get_json()["message"] == "找不到這個功能或資料"
    r = client.get("/img/nope.png", headers={"Accept": "image/*"})
    assert r.status_code == 404 and "錯誤代碼" not in r.get_data(as_text=True)


def test_server_error_hides_program_message(monkeypatch):
    app = app_module.app
    monkeypatch.setitem(app.config, "PROPAGATE_EXCEPTIONS", False)
    monkeypatch.setitem(app.config, "TESTING", False)

    def boom():
        raise RuntimeError("secret-password-123")
    monkeypatch.setitem(app.view_functions, "serve_privacy", boom)
    monkeypatch.setitem(app.view_functions, "campus_site_pages.get_data_dates", boom)
    c = app.test_client()
    page = c.get("/privacy", headers=HTML)
    assert page.status_code == 500 and "系統暫時出了點問題" in page.get_data(as_text=True)
    api = c.get("/api/data-dates")
    assert api.status_code == 500 and "稍後再試" in api.get_json()["message"]
    for body in (page.get_data(as_text=True), api.get_data(as_text=True)):
        assert "secret-password" not in body and "Traceback" not in body and "RuntimeError" not in body


@pytest.mark.parametrize("url", ["/", "/login", "/announcements", "/privacy", "/accessibility"])
def test_share_preview_tags_use_the_public_address(client, url, monkeypatch):
    monkeypatch.delenv("PUBLIC_SITE_URL", raising=False)
    monkeypatch.delenv("RENDER_EXTERNAL_URL", raising=False)
    r = client.get(url, headers={"Host": "example.ngrok-free.dev", "X-Forwarded-Proto": "https"})
    html = r.get_data(as_text=True)
    assert r.status_code == 200 and "__SITE_URL__" not in html
    meta = dict(re.findall(r'<meta (?:property|name)="((?:og|twitter):[\w:]+)" content="([^"]+)"', html))
    assert meta["og:title"] and meta["og:description"]
    assert meta["og:url"] == "https://example.ngrok-free.dev" + url
    assert meta["og:image"] == "https://example.ngrok-free.dev/img/og-image.jpg"
    assert meta["twitter:card"] == "summary_large_image"


def test_share_image_size(client):
    r = client.get("/img/og-image.jpg")
    assert Image.open(io.BytesIO(r.data)).size == (1200, 630) and len(r.data) < 1024 * 1024


def test_every_page_loads_the_shared_kit():
    for name in os.listdir(os.path.join(ROOT, "static")):
        if name.endswith(".html"):
            html = read("static", name)
            assert "/js/page-kit.js" in html and "/css/page-kit.css" in html, name
            assert "<main" in html, name


def test_data_dates_are_real_and_every_label_has_a_source(client):
    data = client.get("/api/data-dates").get_json()["data"]
    labels = set(re.findall(r'data-updated="(\w+)"', read("static", "index.html")))
    assert labels == {"rules", "timetable", "twotech", "scholarships", "calendar"}
    for key in labels:
        assert re.fullmatch(r"\d{4}-\d{2}-\d{2}", data[key]), key
    assert data["timetable"] == json.loads(read("timetable", "data", "class_schedule_1151.json"))["updated_at"]


def test_data_date_comes_from_database_when_available(monkeypatch):
    seen = []
    monkeypatch.setattr(site_pages.deps, "fetch_db_rows", lambda sql, *a: seen.append(sql) or [{"d": "2026-12-12 23:32:27"}])  # 固定日期
    assert site_pages.data_dates()["rules"] == "2026-12-12"  # 固定日期
    assert any("knowledge_base" in s for s in seen)


def test_missing_data_file_has_no_date():
    assert site_pages._file_date(os.path.join(ROOT, "no-such.json")) is None


def test_forgot_password_link_comes_from_source_pages(client):
    html = client.get("/login").get_data(as_text=True)
    panel = html[html.index('id="forgotPasswordPanel"'):html.index('id="mRemember"')]
    assert "示範帳號忘記密碼：在下面輸入帳號，通知網站管理員協助。" in panel and "學校系統的密碼請洽資訊暨圖書中心資訊組，分機 370、372～374，或來信 cc@ukn.edu.tw。" in panel
    assert "目前為示範系統，請使用示範帳號登入；正式上線時改接學校帳號。" in html and "與學校系統相同" not in html and "電算中心" not in html
    urls = {x["url"] for x in json.loads(read("campus", "source_pages.json"))}
    links = re.findall(r'href="(https?://[^"]+)"', panel)
    assert links == ["https://ils.ukn.edu.tw/p/412-1002-222-1.php"] and set(links) <= urls


def test_every_page_title_has_the_system_name():
    """12/19 交辦一：分頁標題都用資管科的系統名稱 (LINE 內開的小頁面標題短，不在內)"""
    import glob
    missing = []
    for path in glob.glob(os.path.join(ROOT, "static", "*.html")):
        title = re.search(r"<title>([^<]*)", open(path, encoding="utf-8").read())
        if title and not os.path.basename(path).startswith("liff") and "康寧大學資管科智慧校園服務平台" not in title.group(1):
            missing.append((os.path.basename(path), title.group(1)))
    assert not missing
