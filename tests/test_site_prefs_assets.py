"""12/18 黑暗模式、介面語言：主要頁面都載入、深色 CSS 是最新產生的、字典沒有重複的字"""
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
PAGES = ["index", "login", "admin", "staff-admin", "admin-core"]


@pytest.mark.parametrize("page", PAGES)
def test_page_loads_prefs(page):
    html = (ROOT / "static" / f"{page}.html").read_text(encoding="utf-8")
    head = html[: html.index("</head>")]
    for asset in ("/css/theme-dark.css", "/js/site-prefs.js", "/js/i18n-dict.js"):
        assert asset in head, (page, asset)
    # 深色要在畫面出來前套用：site-prefs.js 不能 defer/async
    assert re.search(r'<script src="/js/site-prefs\.js[^"]*"></script>', head)


def test_dark_css_is_generated():
    import importlib.util
    spec = importlib.util.spec_from_file_location("bdt", ROOT / "tools" / "build_dark_theme.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    css = (ROOT / "static" / "css" / "theme-dark.css").read_text(encoding="utf-8")
    current = css
    mod.build()
    rebuilt = (ROOT / "static" / "css" / "theme-dark.css").read_text(encoding="utf-8")
    assert rebuilt == current, "改了 tools/build_dark_theme.py 要重跑產生 theme-dark.css"
    assert 'html[data-theme="dark"] .bg-white' in css


def test_dictionary_keys_unique():
    src = (ROOT / "static" / "js" / "i18n-dict.js").read_text(encoding="utf-8")
    keys = re.findall(r"^\s*'([^']+)': \[", src, re.M)
    assert len(keys) == len(set(keys)), [k for k in keys if keys.count(k) > 1]
    assert len(keys) > 250


def test_service_worker_caches_prefs():
    sw = (ROOT / "static" / "sw.js").read_text(encoding="utf-8")
    for asset in ("/css/theme-dark.css", "/js/site-prefs.js", "/js/i18n-dict.js"):
        assert asset in sw
