"""只有紙本的表單不標成線上系統：資料庫更新 0019、匯入工具"""
import importlib.util
import json
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import import_campus_data as imp  # noqa: E402

spec = importlib.util.spec_from_file_location("m0019", os.path.join(ROOT, "db_migrations/0019_paper_forms_not_online.py"))
m0019 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m0019)


class Conn:
    """只記錄 UPDATE；查詢回傳給定的列"""
    def __init__(self, rows):
        self.rows, self.updates, self.rowcount = rows, [], 1

    def cursor(self):
        return self

    def execute(self, sql, args=()):
        if sql.startswith("UPDATE"):
            self.updates.append(args)

    def fetchall(self):
        return self.rows

    def commit(self):
        pass


def test_update_turns_imported_rows_into_paper_and_skips_edited_ones():
    imported = json.dumps(["登入線上系統申請", "或下載紙本表單填寫後送至教務處 註冊組"], ensure_ascii=False)
    docs = "申請方式：兩者（有線上系統）\n來源：https://daa.ukn.edu.tw/"
    conn = Conn([(11, imported, docs), (12, '["後台改過的步驟"]', docs), (13, "壞掉的資料", docs)])
    m0019.run(conn)
    assert len(conn.updates) == 1
    steps, new_docs, item_id = conn.updates[0]
    assert json.loads(steps) == ["下載並列印表單", "填寫後送至教務處 註冊組"] and item_id == 11
    assert new_docs == "申請方式：紙本（下載列印）\n來源：https://daa.ukn.edu.tw/"
    assert m0019.fixed_steps(steps) is None  # 重跑不會再變


@pytest.mark.parametrize("way,link,expected", [
    ("兩者（有線上系統）", "https://daa.ukn.edu.tw/var/file/21/a.pdf", "紙本（下載列印）"),
    ("兩者（有線上系統）", "https://ukn05.ukn.edu.tw/p/405-1003-43163,c1239.php", "紙本（下載列印）"),
    ("兩者（有線上系統）", "https://forms.gle/abc", "兩者（有線上系統）"),
    ("兩者（有線上系統）", None, "兩者（有線上系統）"),
    ("線上", "https://tinyurl.com/x", "線上"),
])
def test_import_only_marks_real_online_forms_as_online(way, link, expected):
    assert imp.real_way(way, link) == expected


def test_intern_weekly_opens_intern_system():
    """實習週記的「開啟」連到學校的實習週記管理系統 (0020)"""
    import json
    import os
    import importlib.util
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    spec = importlib.util.spec_from_file_location("m0020", os.path.join(root, "db_migrations", "0020_intern_weekly_system_link.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    assert mod.NEW_URL == "https://oes3.ukn.edu.tw/~intern/"
    with open(os.path.join(root, "campus", "offline_data.json"), encoding="utf-8") as fh:
        text = fh.read()
    assert mod.OLD_URL not in text and mod.NEW_URL in text  # 沒有 MySQL 的 Render 也一樣
