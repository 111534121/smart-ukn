"""12/27 首頁變短但內容不拿掉：手機選單去重複、老師待辦預設 5 件、公告預設 3 則、訪客天氣/行事曆預設收起。"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SHELL = (ROOT / "static/js/campus-shell.js").read_text(encoding="utf-8")
INDEX = (ROOT / "static/index.html").read_text(encoding="utf-8")
FEATURES = (ROOT / "static/js/campus-features.js").read_text(encoding="utf-8")
ADMIN = (ROOT / "static/js/admin-core.js").read_text(encoding="utf-8")


def test_mobile_menu_dedupe_rule_in_both_shells():
    assert "function dedupeMobileMenu()" in SHELL and "dedupeMobileMenu();" in SHELL
    assert "這一類的功能都在上面「常用功能」裡" in SHELL and "這一類的功能都在上面「常用功能」裡" in ADMIN


def test_teacher_todo_shows_five_then_show_all():
    assert "staffTodoItems.slice(0, isTeacher ? 5 : undefined)" in FEATURES
    assert "顯示全部 ${staffTodoItems.length} 件" in FEATURES


def test_announcements_default_three_with_expand():
    assert "function limitList(list, n, moreLabel)" in SHELL
    assert "limitList(list, 3, '看全部公告')" in SHELL
    assert "limitList(document.getElementById('dashAnnouncementList'), 3, '看全部公告')" in INDEX


def test_guest_weather_and_calendar_folded():
    assert 'id="homeWeatherFold"' in INDEX and 'id="homeUpcomingFold"' in INDEX
    assert "d.open = isLoggedIn()" in SHELL
