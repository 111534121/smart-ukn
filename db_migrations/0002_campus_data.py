"""2026-12-08：匯入康寧大學各單位官網整理的校園資料 (來源 Excel：康寧大學校規與申辦表單資料.xlsx)

資料已先轉成 db_migrations/data/0002_campus_data.json 一起 commit，組員不需要有那份 Excel：
    checklist_items 311 筆 (表單 / 作業流程)、knowledge_base 436 筆 (法規 / 常見問答 / 行事曆…)、online_systems 33 筆
寫入邏輯與 tools/import_campus_data.py --apply 相同：同名同連結的已存在就更新，不會重複新增；出錯整批還原。
"""
import importlib.util
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))


def run(conn):
    spec = importlib.util.spec_from_file_location("import_campus_data", os.path.join(HERE, "..", "tools", "import_campus_data.py"))
    importer = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(importer)
    with open(os.path.join(HERE, "data", "0002_campus_data.json"), encoding="utf-8") as f:
        data = json.load(f)
    importer.apply(conn, data["checklist_items"], data["knowledge_base"], data["online_systems"])
