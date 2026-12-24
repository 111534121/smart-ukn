"""12/21 起網站固定用筆電 ngrok：start_public.bat 開機自動啟動網站 + ngrok，掛掉自動重開"""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _read(path, encoding="utf-8"):
    with open(os.path.join(ROOT, path), encoding=encoding) as f:
        return f.read()


def test_start_public_bat_runs_watchdog():
    bat = _read("start_public.bat")
    assert "tools\\start_public.ps1" in bat
    assert "\r\n" in open(os.path.join(ROOT, "start_public.bat"), "rb").read().decode("utf-8")  # 批次檔要 CRLF


def test_watchdog_uses_fixed_domain_and_checks_webhook():
    ps = _read("tools/start_public.ps1", "utf-8-sig")
    assert open(os.path.join(ROOT, "tools/start_public.ps1"), "rb").read(3) == b"\xef\xbb\xbf"  # Windows PowerShell 5.1 讀中文要 BOM
    assert "https://collected-bottle-citric.ngrok-free.dev" in ps
    assert "$Port = 8080" in ps
    assert "/api/line/webhook" in ps and "-ne 401" in ps
    assert "Global\\SmartUknStartPublic" in ps  # 重複開只留一個
    assert "$home " not in ps  # $HOME 是 PowerShell 內建唯讀變數


def test_watchdog_starts_mysql_before_site():
    ps = _read("tools/start_public.ps1", "utf-8-sig")
    loop = ps[ps.index("while ($true)"):]
    assert loop.index("Start-MySql") < loop.index("Start-Site")
    assert "--defaults-file=" in ps and "MySQL 沒開" in ps
