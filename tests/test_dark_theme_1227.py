"""12/27 深色模式補強：半透明淺底、康寧深藍字、科辦頁接上深色設定、深色保護網 (dark-guard.js)。"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CSS = (ROOT / "static/css/theme-dark.css").read_text(encoding="utf-8")


def test_generated_css_is_up_to_date():
    before = CSS
    subprocess.run([sys.executable, str(ROOT / "tools/build_dark_theme.py")], check=True, capture_output=True)
    assert (ROOT / "static/css/theme-dark.css").read_text(encoding="utf-8") == before, "改了 build_dark_theme.py 要重新產生 theme-dark.css"


def test_translucent_light_backgrounds_are_covered():
    for cls in ("bg-amber-50\\/60", "bg-ukn-50\\/50", "bg-emerald-50\\/70", "bg-sky-50\\/60", "bg-rose-50\\/40"):
        assert f'html[data-theme="dark"] .{cls}' in CSS, cls


def test_brand_blue_text_and_known_widgets_turn_light():
    assert 'html[data-theme="dark"] .ukn-title' in CSS
    for sel in (".table-download-btn", "#aqTabs button", ".cert-board", ".reg-row"):
        assert f'html[data-theme="dark"] {sel}' in CSS, sel


def test_pages_load_dark_guard_and_im_office_has_dark_mode():
    for page in ("index.html", "staff-admin.html", "admin.html", "login.html", "im-office.html"):
        html = (ROOT / "static" / page).read_text(encoding="utf-8")
        assert "/js/dark-guard.js" in html, page
    im = (ROOT / "static/im-office.html").read_text(encoding="utf-8")
    assert "/css/theme-dark.css" in im and "/js/site-prefs.js" in im
    assert 'html[data-theme="dark"] #dashStats .summary' in im
    assert "UKNPrefs.toggleTheme()" in im  # 手機選單的深色切換


def test_dark_guard_restores_and_can_be_disabled():
    js = (ROOT / "static/js/dark-guard.js").read_text(encoding="utf-8")
    assert "function restore()" in js and "ukn-dark-guard" in js
