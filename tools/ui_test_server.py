"""瀏覽器實測用的隔離伺服器 (tools/ui_crawl.py 會自動開關，不用手動跑)。

示範模式 (不連 MySQL)、資料寫到暫存資料夾、不連外網、不寄信，跑完不會留下任何測試資料。
"""
import contextlib
import io
import os
import sys
import tempfile
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
sys.path.insert(0, ROOT)
PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8099
os.environ.update(DISABLE_AUTO_NGROK="1", DISABLE_DB_SYNC="1")
with contextlib.redirect_stdout(io.StringIO()):
    import app as A
import admin_db
from campus.common import store
tmp = tempfile.mkdtemp(prefix="ui_srv_")
A.get_db_connection = lambda *a, **k: None
admin_db._get_mysql_conn = lambda: None
admin_db.SQLITE_DB_PATH = os.path.join(tmp, "a.sqlite3")
with contextlib.redirect_stdout(io.StringIO()):
    admin_db.init_sqlite_schema()
store.data = {}; store.path = os.path.join(tmp, "cs.json")
A.save_quick_links = lambda *a, **k: None
class FM:
    mode = "test"
    def send(self, *a): pass
A.get_mailer = lambda: FM()
from campus import reports, events
reports.get_mailer = lambda: FM(); events.get_mailer = lambda: FM()
_real = urllib.request.urlopen
def guarded(req, *a, **k):
    url = req if isinstance(req, str) else req.full_url
    if "127.0.0.1" in url or "localhost" in url: return _real(req, *a, **k)
    raise OSError("UI 測試不連外網")
urllib.request.urlopen = guarded
print(f"UI test server on {PORT}, data in {tmp}", flush=True)
A.app.run(host="127.0.0.1", port=PORT, debug=False, use_reloader=False)
