""".env 裡的設定留空白 (例如複製 .env.example 後把值刪掉) 也要能開網站，用預設值

12/27 組員實測：DB_PORT= 空白時 int('') 直接讓整個網站起不來；DB_USER= 空白則連不上 MySQL。
"""
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

BLANK = ("DB_HOST", "DB_USER", "DB_NAME", "DB_PORT", "PORT", "HOST", "SMTP_PORT", "CAMPUS_LAT", "CAMPUS_LON",
         "MOODLE_URL", "JITSI_DOMAIN", "FORM_SCOPE_DEPT", "IM_PDF_FONT")


def test_app_imports_with_blank_settings_and_uses_defaults():
    env = {**os.environ, **{k: "" for k in BLANK}, "PYTHONIOENCODING": "utf-8", "DISABLE_DB_SYNC": "1"}
    code = ("import app, admin_db, campus.info as info, campus.meetings as mt, applications.forms as forms;"
            "print(app.DB_CONFIG['host'], app.DB_CONFIG['user'], app.DB_CONFIG['database'], app.DB_CONFIG['port'],"
            " admin_db._DB_CONFIG['user'],"
            " info.CAMPUS_LAT, info.CAMPUS_LON, app.MOODLE_URL, forms.FORM_SCOPE_DEPT, sep='|')")
    out = subprocess.run([sys.executable, "-c", code], cwd=ROOT, env=env, capture_output=True, text=True, encoding="utf-8", timeout=180)
    assert out.returncode == 0, out.stderr[-1500:]
    last = out.stdout.strip().splitlines()[-1].split("|")
    assert last[:4] == ["127.0.0.1", "root", "smart_ukn", "3306"]
    assert last[4] == "root"  # admin_db 也一樣
    assert last[5:] == ["25.0726", "121.6075", "https://moodle.ukn.edu.tw", "資訊管理科"]
