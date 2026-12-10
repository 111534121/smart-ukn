"""db_sync / db_migrations：組員 pull 下來的資料庫更新檔要能被正確找到、拆開、套用 (不需要 MySQL)"""
import json
import os

import db_sync

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def test_migration_files_are_numbered_and_unique():
    files = db_sync.migration_files()
    assert files[:2] == ["0001_online_systems_and_categories.sql", "0002_campus_data.py"]
    numbers = [f[:4] for f in files]
    assert len(numbers) == len(set(numbers)), "更新檔編號重複，請換一個沒用過的編號"
    assert numbers == sorted(numbers)


def test_every_file_in_migrations_dir_follows_naming_rule():
    """檔名打錯 (例如少了編號) 會被 db_sync 默默略過，組員就拿不到，所以這裡擋下來"""
    for name in os.listdir(db_sync.MIGRATIONS_DIR):
        path = os.path.join(db_sync.MIGRATIONS_DIR, name)
        if os.path.isfile(path):
            assert db_sync.NAME_RE.match(name), f"{name} 不符合「4 位數編號_說明.sql/.py」，不會被套用"


def test_split_sql_handles_comments_and_multiline_statements():
    sql = "-- 註解\nCREATE TABLE a (\n  x int\n);\n\nINSERT IGNORE INTO a VALUES (1), (2);\n"
    assert db_sync.split_sql(sql) == ["CREATE TABLE a (\n  x int\n)", "INSERT IGNORE INTO a VALUES (1), (2)"]


def test_0001_is_rerunnable():
    with open(os.path.join(db_sync.MIGRATIONS_DIR, "0001_online_systems_and_categories.sql"), encoding="utf-8") as f:
        stmts = db_sync.split_sql(f.read())
    assert len(stmts) == 2
    assert "CREATE TABLE IF NOT EXISTS `online_systems`" in stmts[0]
    assert stmts[1].startswith("INSERT IGNORE INTO `knowledge_categories`")


def test_0002_campus_data_is_complete():
    with open(os.path.join(db_sync.MIGRATIONS_DIR, "data", "0002_campus_data.json"), encoding="utf-8") as f:
        data = json.load(f)
    assert (len(data["checklist_items"]), len(data["knowledge_base"]), len(data["online_systems"])) == (311, 436, 33)
    assert all(r["business_name"] and json.loads(r["steps_json"]) for r in data["checklist_items"])
    assert {r["category_id"] for r in data["knowledge_base"]} <= set(range(1, 8))
    assert all(len(r["audience"]) <= 20 and len(r["business_name"]) <= 100 for r in data["checklist_items"])


def test_sync_skips_quietly_when_mysql_is_down(monkeypatch):
    def refuse():
        raise ConnectionError("down")
    monkeypatch.setattr(db_sync, "connect", refuse)
    logs = []
    assert db_sync.sync(log=logs.append) is None
    assert "MySQL 沒開" in logs[0]


def _importer():
    import importlib.util
    spec = importlib.util.spec_from_file_location("import_campus_data", os.path.join(ROOT, "tools", "import_campus_data.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def test_kb_prose_reads_like_a_sentence():
    """匯入的規章內容要是一句人話，不能出現「對應功能：knowledge_base」這種內部欄位"""
    m = _importer()
    text = m.prose_from_old("單位：學務處\n類型：專區頁面\n適用對象：在校生\n對應功能：knowledge_base", "就學貸款")
    assert text.startswith("「就學貸款」由學務處負責") and "knowledge_base" not in text and "對應功能" not in text
    # 只給教職員的規章不提示學生用的本站功能；Excel 內部備註拿掉
    staff = m.prose_from_old("單位：人事室\n類型：法規\n適用對象：教職員\n教職員請假，可參考做老師／行政人員請假功能\n對應功能：knowledge_base／leave_requests", "教職員工請假辦法")
    assert "線上請假" not in staff and "可參考做" not in staff
    student = m.prose_from_old("單位：學務處\n類型：法規\n適用對象：學生\n生輔-07｜115.01.08\n對應功能：knowledge_base／leave_requests", "學生請假辦法")
    assert "編號 生輔-07，115.01.08 版" in student and "線上請假" in student
    assert "見本頁下方" not in m.prose_from_old("單位：人事室\n類型：專區頁面\n適用對象：教職員\n已逐筆展開，見本頁下方", "保險表單")
    # 不是舊格式的內容原樣保留
    assert m.prose_from_old("一般的規章內容", "x") == "一般的規章內容"


def test_migration_data_files_are_consistent():
    """0002 的資料檔已經是最新格式；0004 要改的每一筆，改完的內容都在 0002 資料檔裡"""
    with open(os.path.join(ROOT, "db_migrations", "data", "0002_campus_data.json"), encoding="utf-8") as f:
        kb = json.load(f)["knowledge_base"]
    with open(os.path.join(ROOT, "db_migrations", "data", "0004_kb_content_cleanup.json"), encoding="utf-8") as f:
        changes = json.load(f)["changes"]
    contents = {(k["keyword"], k["url"]): k["content"] for k in kb}
    assert not any("對應功能：" in k["content"] for k in kb)
    assert all(contents[(c["keyword"], c["url"])] == c["to"] for c in changes)
