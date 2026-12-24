"""db_migrations/0045：請假流程期限欄改成事後 5 日內補請；全站不再寫 3 日內請假"""
import importlib.util
import json
import os

import pytest

import app as app_module
from test_migration_0029 import ROOT, Conn


def load(tmp_path):
    spec = importlib.util.spec_from_file_location("m0045", os.path.join(ROOT, "db_migrations", "0045_leave_deadline_text.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    m.BACKUP_DIR = str(tmp_path / "bak")
    return m


def test_changes_only_the_old_text_once_and_backs_it_up(tmp_path):
    m, conn = load(tmp_path), Conn()
    conn.db.execute("CREATE TABLE checklist_items (item_id INTEGER, business_name TEXT, deadline_week_info TEXT)")
    conn.db.executemany("INSERT INTO checklist_items VALUES (?, ?, ?)", [
        (2, m.NAME, m.OLD), (3, m.NAME, "後台改過"), (4, "別的申請", m.OLD)])
    m.run(conn)
    m.run(conn)
    assert dict(conn.db.execute("SELECT item_id, deadline_week_info FROM checklist_items").fetchall()) == {2: m.NEW, 3: "後台改過", 4: m.OLD}
    files = os.listdir(tmp_path / "bak")
    assert len(files) == 1
    assert json.load(open(tmp_path / "bak" / files[0], encoding="utf-8")) == {
        "checklist_items": [{"item_id": 2, "business_name": m.NAME, "deadline_week_info": m.OLD}]}


def test_no_table_is_fine(tmp_path):
    load(tmp_path).run(Conn())


@pytest.mark.parametrize("path", ["app.py", "seed_data.py", "admin_db.py", "campus/offline_data.json", "smart_ukn.sql"])
def test_seed_and_offline_data_match(tmp_path, path):
    m = load(tmp_path)
    text = open(os.path.join(ROOT, path), encoding="utf-8").read()
    assert m.NEW in text and m.OLD not in text


@pytest.mark.parametrize("path", ["applications/forms.py", "static/js/conduct.js"])
def test_other_pages_say_five_days(path):
    text = open(os.path.join(ROOT, path), encoding="utf-8").read()
    assert "3 日內線上請假" not in text and "請假日起 3 日內" not in text and "5 日內（含假日）" in text


def test_search_answer(client):
    card = client.post("/api/assistant/ask", json={"question": "請假期限是幾天"}).get_json()["card"]
    assert card["first"].removeprefix("受理期間：") == "事假要事先請；突發或不可抗拒的情況，事後 5 日內（含假日）補請，夜間學生（含在職專班）7 日內。"
    assert app_module.LEAVE_BACKFILL_DAYS == 5  # 線上請假程式也是 5 日
