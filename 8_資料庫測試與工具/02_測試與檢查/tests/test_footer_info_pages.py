"""12/19 交辦 一.2、一.4、五.3：頁尾改資管科辦公室、加隱私權政策與無障礙聲明頁、搜尋提示字不再出現停車證。"""
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
STATIC = ROOT / "static"
FOOTER = "康寧大學資訊管理科　科辦 (02)2632-1181 轉 282"


@pytest.fixture
def client():
    import app as app_module
    app_module.app.config["TESTING"] = True
    with app_module.app.test_client() as c:
        yield c


@pytest.mark.parametrize("page", ["index.html", "admin.html", "staff-admin.html"])
def test_footer_is_im_office_with_links(page):
    html = (STATIC / page).read_text(encoding="utf-8")
    assert "聯合維護" not in html
    assert FOOTER in html
    assert 'href="/privacy"' in html
    assert 'href="/accessibility"' in html


def test_search_placeholder_examples():
    html = (STATIC / "index.html").read_text(encoding="utf-8")
    assert 'placeholder="想辦什麼？例如：獎學金、實習志願、請假"' in html
    assert "例如：生病不能來上課怎麼辦、停車證" not in html


@pytest.mark.parametrize("url,title,must", [
    ("/privacy", "隱私權政策", ["不存是誰搜尋的", "(02)2632-1181 轉 282", "虛構"]),
    ("/accessibility", "無障礙聲明", ["字級", "深色", "鍵盤", "(02)2632-1181 轉 282"]),
])
def test_info_pages_public(client, url, title, must):
    res = client.get(url)  # 不登入也能看
    assert res.status_code == 200
    html = res.get_data(as_text=True)
    assert f"<title>{title}｜康寧大學資管科智慧校園服務平台</title>" in html
    assert 'name="viewport"' in html
    assert "/js/site-prefs.js" in html and "/css/theme-dark.css" in html  # 深色模式、語言切換
    assert 'href="/"' in html  # 可以回首頁
    for text in must:
        assert text in html


def test_info_page_css_has_dark_rules_and_wraps():
    css = (STATIC / "css" / "info-page.css").read_text(encoding="utf-8")
    assert 'html[data-theme="dark"] body' in css
    assert "overflow-wrap: anywhere" in css  # 手機長字不撐破
    assert "max-width: 720px" in css


def test_dictionary_has_new_words():
    js = (STATIC / "js" / "i18n-dict.js").read_text(encoding="utf-8")
    for word in ["'隱私權政策'", "'無障礙聲明'", "'回首頁'", "'想辦什麼？例如：獎學金、實習志願、請假'"]:
        assert word in js
    assert "聯合維護" not in js


@pytest.mark.parametrize("page", ["login.html", "privacy.html", "accessibility.html"])
def test_prefs_controls_have_slot_not_covering_header(page):
    """深色／語言按鈕嵌在頁首留的位置，不再浮在畫面上蓋到 logo 或標題"""
    html = (STATIC / page).read_text(encoding="utf-8")
    assert "data-ukn-prefs-slot" in html


def test_floating_prefs_styles_work_without_tailwind():
    js = (STATIC / "js" / "site-prefs.js").read_text(encoding="utf-8")
    assert "ukn-prefs-float-style" in js
    assert ".ukn-prefs-float svg{width:16px;height:16px" in js  # 沒 Tailwind 時圖示不會放超大
    assert "[data-ukn-prefs-slot]" in js
    assert 'html[data-theme="dark"] .ukn-prefs-float' in js
