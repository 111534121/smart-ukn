"""2026-12-24：請假規定的補請期限改成「事後 5 日內（含假日）」

knowledge_base 的「學生請假規定」(關鍵字：病假) 還寫舊的「請假日當日起 3 日內（含例假日）」，
學生請假辦法 (115.01.08 修正) 是事後 5 日內（含假日），使用者同意更正。
只改內容和舊值完全相同的那一筆，後台改過的不動；改之前把整筆原本內容存到 db_backups/before_0036_*.json，重跑不會再變。
"""
import json
import os
from datetime import datetime

BACKUP_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "db_backups")
TERM = "學生請假規定"
OLD = ("學生因病無法到校上課，應於請假日當日起 3 日內（含例假日）登入校務系統提出線上請假申請，"
       "並檢附健保特約醫療院所開立之就醫證明或診斷書，經導師核准後始完成請假手續。")
NEW = OLD.replace("請假日當日起 3 日內（含例假日）", "事後 5 日內（含假日）")


def run(conn):
    cur = conn.cursor()
    cur.execute("SHOW TABLES LIKE 'knowledge_base'")
    if not cur.fetchone():
        return
    cur.execute("SELECT id, keyword, official_term, content FROM knowledge_base WHERE official_term = %s AND content = %s", (TERM, OLD))
    rows = [dict(zip(("id", "keyword", "official_term", "content"), r)) for r in cur.fetchall()]
    if rows:
        os.makedirs(BACKUP_DIR, exist_ok=True)
        path = os.path.join(BACKUP_DIR, f"before_0036_{datetime.now():%Y%m%d_%H%M%S}.json")
        with open(path, "w", encoding="utf-8") as f:
            json.dump({"knowledge_base": rows}, f, ensure_ascii=False, indent=1)
        for r in rows:
            cur.execute("UPDATE knowledge_base SET content = %s WHERE id = %s AND content = %s", (NEW, r["id"], OLD))
    conn.commit()
    print(f"   請假規定改成事後 5 日內（含假日）：{len(rows)} 筆")
