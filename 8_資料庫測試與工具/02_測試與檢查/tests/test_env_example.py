""".env.example 要列出程式會讀的所有環境變數 (只放名稱跟說明，不放真的值)

12/27 組員實測：CWA_API_KEY、JITSI_DOMAIN、DISABLE_AUTO_NGROK… 程式有用但 .env.example 沒列，組員不知道可以設；
PORT 範例寫 8000 但網站預設 8080、DB_USER 範例 smart_ukn 但 XAMPP 是 root，照抄就連不上。
"""
import os
import re
import subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# 不放 .env 的：系統或 CI 自己會有的、GitHub Actions 的 Secrets (.env.example 最後一段有寫)
NOT_IN_ENV = {
    "PATH", "HOME", "USERPROFILE", "APPDATA", "LOCALAPPDATA", "TEMP", "TMP", "PYTHONIOENCODING", "COMPUTERNAME", "USERNAME",
    "PROGRAMFILES", "SYSTEMROOT", "WERKZEUG_RUN_MAIN", "PYTEST_CURRENT_TEST", "CI",
    "GITHUB_TOKEN", "GITHUB_REPOSITORY", "GITHUB_OUTPUT", "GITHUB_STEP_SUMMARY", "GITHUB_SERVER_URL", "GITHUB_RUN_ID", "GITHUB_ACTIONS",
    "SERVER_PORT",  # 這是 WSGI request.environ 的欄位，不是環境變數
}
CALL = re.compile(r"""(?:os\.getenv|os\.environ\.get|environ\.get|getenv|os\.environ\[)\(?\s*["']([A-Z][A-Z0-9_]{2,})["']""")


def code_files():
    out = subprocess.check_output(["git", "-c", "core.quotepath=false", "ls-files", "*.py"], cwd=ROOT, text=True, encoding="utf-8")
    # 數字開頭的資料夾是給老師看的副本，tests 自己會設假的變數
    return [f for f in out.splitlines() if not re.match(r'^"?[0-9]_|tests/', f)]


def example():
    return open(os.path.join(ROOT, ".env.example"), encoding="utf-8").read()


def test_every_env_var_used_by_code_is_listed():
    text = example()
    listed = set(re.findall(r"^#?\s*([A-Z][A-Z0-9_]+)=", text, re.M)) | set(re.findall(r"\b([A-Z][A-Z0-9_]{2,})\b", text))
    missing = {}
    for f in code_files():
        for name in CALL.findall(open(os.path.join(ROOT, f), encoding="utf-8", errors="ignore").read()):
            if name not in listed and name not in NOT_IN_ENV:
                missing.setdefault(name, f)
    assert not missing, f".env.example 沒列這些變數 (程式有用)：{missing}"


def test_example_defaults_match_local_setup():
    values = dict(re.findall(r"^([A-Z][A-Z0-9_]+)=(\S*)", example(), re.M))
    assert values["PORT"] == "8080"      # 跟 app.py 預設、ngrok 固定網址一致
    assert values["DB_USER"] == "root"   # XAMPP 預設
    assert values["DB_PASSWORD"] == ""
    for secret in ("LINE_CHANNEL_SECRET", "LINE_CHANNEL_ACCESS_TOKEN", "GOOGLE_CLIENT_SECRET", "SMTP_PASSWORD",
                   "ANTHROPIC_API_KEY", "LINE_LOGIN_CHANNEL_SECRET", "ANNOUNCE_INGEST_TOKEN", "SECURE_DOC_KEY"):
        assert values.get(secret, "") == "", f"{secret} 不能放真的值"
