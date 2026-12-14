"""全站 API 亂打：每一種身分 × 每一支 API × 各種亂七八糟的輸入，都不可以回 500 (程式當掉)。

用法：
    python tools/api_fuzz.py         單獨跑 (約 45 秒)，列出會當掉的 API 與出錯的程式行
    (pytest 的 tests/test_api_fuzz.py 也會呼叫這支)

為什麼要有這個：
    一般測試只測「正常操作」和幾個想得到的錯誤；但前端改版、有人用 Postman 亂打、手機舊版快取送錯格式時，
    欄位可能是數字、清單、物件、null，甚至不是 JSON。以前很多 API 直接對這些值呼叫 .strip()，就噴 500。
    這支把程式碼裡所有 data.get("欄位") 的欄位名稱找出來，每次換一種錯誤型別整包送進去，
    結果只能是 2xx / 4xx (擋下來並說明原因)，不能是 500。

一定要在「獨立的 Python 行程」裡跑：亂打會改到改密碼、帳號等示範資料 (記憶體裡的全域變數)，
跟其他測試放在同一個行程會害後面的測試登入失敗。
安全：示範模式 (不連 MySQL)、資料寫到暫存資料夾、不連外網、不寄信、不呼叫 AI。
502 / 503 不算失敗：那是「外部服務 (天氣、Moodle、LINE、學校官網) 連不上」的正常回應。
"""
import contextlib
import io
import json
import os
import re
import sys
import tempfile
import types
import urllib.request
from collections import OrderedDict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tests"))

# 每種身分登入後 session 裡的內容，跟權限矩陣測試共用同一份
from test_permissions import SESSIONS  # noqa: E402

QUERY = "?id=abc&days=-1&limit=x&page=abc&date=2026-02-30&q=%00&status=%27&year=abc&month=13&student_id=%3Cs%3E&offset=-9"


def field_names():
    """程式碼裡 data.get("xxx") / payload.get("xxx") 用到的所有欄位名稱"""
    keys = set()
    pattern = re.compile(r"""(?:data|payload|body|form|j)\.get\(\s*["']([A-Za-z_]\w*)["']""")
    for folder, dirs, names in os.walk(ROOT):
        dirs[:] = [d for d in dirs if d not in {".git", "tests", "__pycache__", "node_modules", "data"} and not re.match(r"\d_", d)]
        for name in names:
            if name.endswith(".py"):
                with open(os.path.join(folder, name), encoding="utf-8", errors="ignore") as f:
                    keys |= set(pattern.findall(f.read()))
    return sorted(keys)


def bodies():
    keys = field_names()
    return [
        None, {}, "NOT_JSON",
        {k: {"x": 1} for k in keys}, {k: [1] for k in keys}, {k: 12345 for k in keys}, {k: None for k in keys},
        {k: True for k in keys}, {k: 1.5 for k in keys}, {k: -1 for k in keys}, {k: "" for k in keys},
        {k: "1" for k in keys}, {k: "x" * 300 for k in keys},
    ]


def fill(rule, odd):
    """把網址裡的 <int:id> / <code> 換成實際值；odd=True 時換成不存在 / 奇怪的值"""
    def rep(m):
        conv = m.group(1) or ""
        if "int" in conv or "float" in conv:
            return "999999" if odd else "1"
        return "zz%27%3Cx" if odd else "1"
    return re.sub(r"<(?:([^:>]+):)?[^>]+>", rep, rule)


def isolate():
    """切成示範模式、資料寫暫存、斷網、不寄信，回傳 app 模組"""
    os.environ.update(DISABLE_AUTO_NGROK="1", DISABLE_DB_SYNC="1")
    for key in ("ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN", "ASSISTANT_AI"):
        os.environ.pop(key, None)
    with contextlib.redirect_stdout(io.StringIO()):
        import app as A
    import admin_db
    import applications
    from campus import events, reports
    from campus.common import store
    tmp = tempfile.mkdtemp(prefix="api_fuzz_")
    A.get_db_connection = lambda *a, **k: None
    admin_db._get_mysql_conn = lambda: None
    admin_db.SQLITE_DB_PATH = os.path.join(tmp, "admin.sqlite3")
    with contextlib.redirect_stdout(io.StringIO()):
        admin_db.init_sqlite_schema()
    store.data, store.path = {}, os.path.join(tmp, "campus_store.json")
    A.send_pending_notifications = lambda *a, **k: {"students_notified": 0, "records_notified": 0, "failed": [], "mode": "test"}
    A.save_quick_links = lambda *a, **k: None
    applications.deps.upload_dir = os.path.join(tmp, "uploads")
    applications.deps.seal_dir = os.path.join(tmp, "seals")
    sys.modules["self_check"] = types.SimpleNamespace(run_all=lambda: {})

    class FakeMailer:
        mode = "test"

        def send(self, *a):
            pass
    A.get_mailer = reports.get_mailer = events.get_mailer = lambda: FakeMailer()

    def no_network(*a, **k):
        raise OSError("測試中不連外網")
    urllib.request.urlopen = no_network
    A.app.config["TESTING"] = True
    A.app.config["PROPAGATE_EXCEPTIONS"] = True  # 程式當掉讓例外直接冒出來，才抓得到是哪一行
    return A


def run():
    """回傳 (呼叫次數, [{method, rule, problem, example}])"""
    A = isolate()
    body_list = bodies()
    client = A.app.test_client()
    rules = [r for r in A.app.url_map.iter_rules() if r.endpoint != "static"]
    crashes, calls = OrderedDict(), 0
    for role, sess in SESSIONS.items():
        for rule in rules:
            for method in sorted(rule.methods - {"HEAD", "OPTIONS"}):
                for odd in (False, True):
                    url = fill(rule.rule, odd) + (QUERY if method == "GET" and odd else "")
                    for body in ([None] if method == "GET" else body_list):
                        with client.session_transaction() as s:
                            s.clear()
                            if sess:
                                s.update(sess)
                        kwargs = {}
                        if body == "NOT_JSON":
                            kwargs = {"data": "{bad json", "content_type": "application/json"}
                        elif body is not None:
                            kwargs = {"json": body}
                        calls += 1
                        try:
                            with contextlib.redirect_stdout(io.StringIO()):
                                status = client.open(url, method=method, **kwargs).status_code
                            problem = "HTTP 500" if status == 500 else None
                        except Exception as e:  # noqa: BLE001  要收集所有當掉的地方一次列出
                            tb = e.__traceback__
                            while tb.tb_next:
                                tb = tb.tb_next
                            where = os.path.relpath(tb.tb_frame.f_code.co_filename, ROOT)
                            problem = f"{type(e).__name__}: {e}  ({where}:{tb.tb_lineno})"
                        if problem:
                            crashes.setdefault((method, rule.rule, problem), f"[{role}] body={str(body)[:60]}")
    return calls, [{"method": m, "rule": r, "problem": p, "example": ex} for (m, r, p), ex in crashes.items()]


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    calls, crashes = run()
    if "--json" in sys.argv:
        print(json.dumps({"calls": calls, "crashes": crashes}, ensure_ascii=False))
    else:
        print(f"打了 {calls} 次 API，{len(crashes)} 個會當掉")
        for c in crashes:
            print(f"  {c['method']} {c['rule']}\n      {c['problem']}\n      例：{c['example']}")
    sys.exit(1 if crashes else 0)
