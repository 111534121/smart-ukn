"""db_sync / db_migrations：組員 pull 下來的資料庫更新檔要能被正確找到、拆開、套用 (不需要 MySQL)"""
import json
import os

import db_sync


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
