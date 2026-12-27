"""
測試一律使用示範模式 (記憶體資料)，不連線 MySQL，避免測試資料寫進真正的資料庫。
campus 功能 (科上通知、證照、租借…) 的 data/campus_store.json 也改寫到暫存檔，且不連外網。
執行：python -m pytest
"""
import copy
import os
import shutil
import sys
import tempfile
import urllib.request

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import app as app_module  # noqa: E402
import admin_db  # noqa: E402

# 示範模式的請假清單是模組層級的全域記憶體 (dashboard/sources.py 的 MemoryDashboardSource)，
# 在這裡 (整個測試階段最早匯入 app 時) 先存一份原始內容的深層複製，每個測試開始前都重設回這份快照，
# 不然某個測試核准完的假單是永久紀錄 (沒有「取消核准」這種 API)，會一直卡著擋到後面其他測試剛好
# 選到同樣日期的假單 (新增的「同一天不能重複請假」檢查就是看這份清單)
_PRISTINE_DEMO_LEAVE_REQUESTS = copy.deepcopy(app_module.DEMO_DASHBOARD_SOURCE._leave_requests)


@pytest.fixture(scope="session")
def admin_sqlite_template():
    """admin_db 的 SQLite 結構 + 種子資料只需要跑一次 (~0.3 秒)；每個測試都重跑的話，
    乘上三千多個測試會拖到十幾分鐘。整個測試階段 (session) 先建一份範本，每個測試再複製一份快照用。"""
    real_path = admin_db.SQLITE_DB_PATH
    tmp_dir = tempfile.mkdtemp(prefix="admin_sqlite_template_")
    template_path = os.path.join(tmp_dir, "admin_template.sqlite3")
    admin_db.SQLITE_DB_PATH = template_path
    admin_db.init_sqlite_schema()
    admin_db.SQLITE_DB_PATH = real_path
    yield template_path
    shutil.rmtree(tmp_dir, ignore_errors=True)


@pytest.fixture(autouse=True)
def offline_db(monkeypatch, tmp_path, admin_sqlite_template):
    monkeypatch.setattr(app_module.app,"instance_path",str(tmp_path))
    monkeypatch.setattr(app_module, "get_db_connection", lambda *a, **k: None)
    # admin_db 自己有一份獨立的 MySQL 連線 (不透過 app_module.get_db_connection，避免循環 import)，
    # 上面那行擋不到它，要另外擋，不然測試會在本機剛好有開 MySQL 時真的連上去、把測試資料寫進正式資料庫。
    monkeypatch.setattr(admin_db, "_get_mysql_conn", lambda: None)
    admin_path = str(tmp_path / "admin_default.sqlite3")
    shutil.copyfile(admin_sqlite_template, admin_path)  # 從範本複製一份，不用每個測試都重跑一次完整初始化
    monkeypatch.setattr(admin_db, "SQLITE_DB_PATH", admin_path)
    # campus 資料改寫到暫存檔，不動 data/campus_store.json
    from campus.common import store
    # 從空白資料開始 (班級由示範學生自動產生)，結果不受每個人電腦裡的 campus_store.json 影響
    monkeypatch.setattr(store, "data", {})
    monkeypatch.setattr(store, "path", str(tmp_path / "campus_store.json"))
    # 上傳證件 (secure_docs)：原件與遮蔽版寫到暫存資料夾；測試固定不用 OCR、驗證碼走展示模式
    monkeypatch.setenv("SECURE_DOC_DIR", str(tmp_path / "secure_docs"))
    monkeypatch.setenv("SECURE_DOC_KEY", "test-only-key")
    monkeypatch.setenv("SECURE_DOC_DISABLE_OCR", "1")
    monkeypatch.setenv("SECURE_DOC_OTP_DEMO", "1")
    # 資管科專題上傳的檔案寫到暫存資料夾
    import im_projects
    monkeypatch.setattr(im_projects.deps, "upload_dir", str(tmp_path / "project_uploads"))
    # 12/27：線上申請附件、電子印章、報表上傳原本會寫進真正的 data/application_uploads、data/seals、static/uploads
    # (每跑一次完整測試就多幾個假 PDF／假印章)，一律改寫到暫存資料夾
    import applications
    real = tmp_path / "_real_folders"  # 用獨立子資料夾，不跟各測試自己建的 uploads 等資料夾撞名
    for folder in ("application_uploads", "seals", "uploads"):
        os.makedirs(real / folder, exist_ok=True)
    if getattr(applications, "deps", None) is not None:
        monkeypatch.setattr(applications.deps, "upload_dir", str(real / "application_uploads"), raising=False)
        monkeypatch.setattr(applications.deps, "seal_dir", str(real / "seals"), raising=False)
    monkeypatch.setattr(app_module, "UPLOAD_FOLDER", str(real / "uploads"))
    monkeypatch.setattr(app_module, "SEALS_FOLDER", str(real / "seals"))
    from campus import reports as _reports
    monkeypatch.setattr(_reports, "UPLOAD_DIR", str(real / "uploads"))

    def no_network(*a, **k):
        raise OSError("測試中不連外網")
    monkeypatch.setattr(urllib.request, "urlopen", no_network)
    # 通知信不寄出也不印在終端機
    sent = []

    class FakeMailer:
        mode = "test"

        def send(self, to_addr, subject, body):
            sent.append((to_addr, subject, body))

    monkeypatch.setattr(app_module, "get_mailer", lambda: FakeMailer())
    # campus/reports.py、campus/events.py 是直接 from attendance.notify import get_mailer，
    # 是各自模組自己的一份參照，patch app_module.get_mailer 影響不到它們，要分別補上，
    # 否則測試觸發到寄信邏輯時會呼叫到真正的 SMTP (若本機 .env 設定了真實帳密)
    from campus import reports as reports_module, events as events_module
    monkeypatch.setattr(reports_module, "get_mailer", lambda: FakeMailer())
    monkeypatch.setattr(events_module, "get_mailer", lambda: FakeMailer())
    # 登入失敗次數限制是模組層級的全域字典，每個測試開始前清空，避免測試之間互相鎖死
    app_module._login_failures.clear()
    from campus import messaging as messaging_module
    messaging_module._join_class_attempts.clear()
    # 示範模式的請假清單同樣是全域記憶體，每個測試開始前重設回原始快照 (見檔案開頭的說明)
    monkeypatch.setattr(app_module.DEMO_DASHBOARD_SOURCE, "_leave_requests",
                         copy.deepcopy(_PRISTINE_DEMO_LEAVE_REQUESTS))
    return sent


@pytest.fixture
def client():
    app_module.app.config["TESTING"] = True
    return app_module.app.test_client()


@pytest.fixture
def login(client):
    def _login(username, password="123456"):
        res = client.post("/api/auth/login", json={"username": username, "password": password})
        assert res.status_code == 200, res.get_json()
        return client
    return _login


@pytest.fixture(autouse=True)
def all_form_departments(monkeypatch):
    """網站預設申辦清單只列資訊管理科 (applications.forms.FORM_SCOPE_DEPT)；
    舊測試用的示範申辦項目分屬各處室，這裡關掉篩選，資管科的行為由 test_im_forms.py 另外測"""
    import applications.forms as forms_module
    monkeypatch.setattr(forms_module, "FORM_SCOPE_DEPT", "")


# 12/27：「品德楷模獎學金」(id 10) 照官網改成「操行成績優良獎學金」(看班上排名，大家都要確認)，
# 申請流程測試改用這筆只在測試裡的獎學金 (條件沿用原本的操行 88、前學期無不及格)，網站資料沒有這筆
TEST_SCHOLARSHIP = {"id": 90, "name": "測試用操行獎學金", "provider": "校內", "amount": 3000, "deadline": "2099-12-31",
                    "apply_url": None, "announcement_url": None, "description": "測試用",
                    "min_grade": None, "max_grade": None, "departments": None, "min_conduct": 88, "identity_required": None,
                    "no_fail_required": 1, "min_avg": None, "min_credits": None, "no_demerit_required": 0,
                    "self_check_items": None, "self_check_private": 0, "academic_note": None}


@pytest.fixture(autouse=True)
def open_demo_scholarships(monkeypatch):
    """申請流程測試用的獎學金 (id 90)：只在測試時加進示範資料，截止日在很久以後，網站上的示範資料不受影響"""
    monkeypatch.setattr(app_module, "DEMO_SCHOLARSHIPS", app_module.DEMO_SCHOLARSHIPS + [dict(TEST_SCHOLARSHIP)])



@pytest.fixture
def no_calendar_block(monkeypatch):
    """補請 (過去 5 天內)、當天請病假這種日期一定是「今天／過去幾天」的測試：跑的那天碰到國定假日也不該失敗，
    這裡關掉「行事曆沒有課就不能請假」的檢查 (Issue #28)；要挑未來上課日的用 tests/school_days.py"""
    monkeypatch.setattr("campus.calendar_ext.is_no_class_day", lambda day: (False, None))
