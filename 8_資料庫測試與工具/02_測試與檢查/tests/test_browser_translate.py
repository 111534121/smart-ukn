"""12/22 語言支援：<html lang> 維持中文、translate="no"、瀏覽器翻譯提示 (實際畫面在無頭 Chrome 驗過；這裡守住規則不被改掉)"""
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JS = open(os.path.join(ROOT, "static", "js", "site-prefs.js"), encoding="utf-8").read()


def test_html_lang_is_never_changed():
    assert not re.search(r"root\.lang\s*=", JS) and "setAttribute('lang', HTML_LANG[lang])" in JS


def test_protected_tokens_and_system_names():
    for token in ("分機", "https?:", "0\\d{1,2}-", "[A-Z]\\d{6}", "#\\d+"):
        assert token in JS, token
    assert "'學生資訊系統'" in JS and "translate', 'no'" in JS and "data-ukn-keep" in JS


def test_tip_is_translated_into_five_languages_and_can_be_closed():
    tip = JS[JS.index("const TIP = {"):JS.index("function showTip")]
    assert all(f"{code}: [" in tip for code in ("en", "ja", "ko", "vi", "id"))
    assert "ukn-translate-tip-closed" in JS and "prepend(tip)" in JS


def test_pages_load_the_new_version():
    for name in os.listdir(os.path.join(ROOT, "static")):
        if name.endswith(".html"):
            text = open(os.path.join(ROOT, "static", name), encoding="utf-8").read()
            assert "site-prefs.js?v=20261219-b" not in text, name
