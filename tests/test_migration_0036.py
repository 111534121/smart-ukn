"""db_migrations/0036：請假規定改成事後 5 日內（含假日），只改舊值、先備份、可重跑"""
import importlib.util
import json
import os

from test_migration_0029 import ROOT, Conn


def load(tmp_path):
    spec = importlib.util.spec_from_file_location("m0036", os.path.join(ROOT, "db_migrations", "0036_sick_leave_five_days.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    m.BACKUP_DIR = str(tmp_path / "bak")
    return m


def test_changes_only_the_old_text_once_and_backs_it_up(tmp_path):
    m, conn = load(tmp_path), Conn()
    conn.db.execute("CREATE TABLE knowledge_base (id INTEGER, keyword TEXT, official_term TEXT, content TEXT)")
    conn.db.executemany("INSERT INTO knowledge_base VALUES (?, ?, ?, ?)", [
        (2, "病假", m.TERM, m.OLD), (3, "病假", m.TERM, "後台改過：3 日內"), (4, "事假", "學生請假辦法", m.OLD)])
    m.run(conn)
    m.run(conn)
    assert dict(conn.db.execute("SELECT id, content FROM knowledge_base").fetchall()) == {2: m.NEW, 3: "後台改過：3 日內", 4: m.OLD}
    assert "應於事後 5 日內（含假日）登入校務系統" in m.NEW and "3 日" not in m.NEW
    files = os.listdir(tmp_path / "bak")
    assert len(files) == 1  # 第二次沒有要改的，不再備份
    saved = json.load(open(tmp_path / "bak" / files[0], encoding="utf-8"))["knowledge_base"]
    assert saved == [{"id": 2, "keyword": "病假", "official_term": m.TERM, "content": m.OLD}]


def test_no_table_is_fine(tmp_path):
    load(tmp_path).run(Conn())


def test_seed_and_offline_data_match(tmp_path):
    m = load(tmp_path)
    for path in ("seed_data.py", "admin_db.py", "campus/offline_data.json", "smart_ukn.sql"):
        text = open(os.path.join(ROOT, path), encoding="utf-8").read()
        assert m.NEW in text and m.OLD not in text, path
