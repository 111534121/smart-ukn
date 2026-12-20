"""2026-12-20：更換打不開的官網連結 (學務處、教務處換網站，舊網址都變成 404)

1. checklist_items.form_download_url、system_url：表單下載連結
2. knowledge_base.url：知識庫「原文」連結
新舊對照在 data/0018_link_replacements.json。只改「網址還是舊值」的列，後台改過的不覆蓋；重跑不會再變。
"""
import json
import os

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "0018_link_replacements.json")
COLUMNS = (("checklist_items", "form_download_url"), ("checklist_items", "system_url"), ("knowledge_base", "url"))


def run(conn):
    with open(DATA, encoding="utf-8") as f:
        links = json.load(f)["links"]
    cur = conn.cursor()
    try:
        counts = []
        for table, column in COLUMNS:
            n = 0
            for link in links:
                cur.execute(f"UPDATE {table} SET {column} = %s WHERE {column} = %s", (link["new"], link["_old"]))
                n += cur.rowcount
            counts.append(n)
        conn.commit()
        print(f"   表單下載連結 {counts[0]} 筆、線上系統連結 {counts[1]} 筆、知識庫原文連結 {counts[2]} 筆")
    except Exception:
        conn.rollback()
        raise
