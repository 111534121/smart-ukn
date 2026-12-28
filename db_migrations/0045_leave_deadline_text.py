"""2026-12-24：「學生請假申請 (病假/事假)」流程的期限欄改成請假辦法第二條的規定

checklist_items 還寫舊的「請假日當日起 3 日內」，搜「請假期限是幾天」會答 3 日，和 0036 改好的 5 日矛盾；使用者同意更正。
只改期限欄還是舊值的那一筆，後台改過的不動；改之前把原本內容存到 db_backups/before_0045_*.json，重跑不會再變。
"""
import json
import os
from datetime import datetime

BACKUP_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "db_backups")
NAME = "學生請假申請 (病假/事假)"
OLD = "請假日當日起 3 日內"
NEW = "事假要事先請；突發或不可抗拒的情況，事後 5 日內（含假日）補請，夜間學生（含在職專班）7 日內。"


def run(conn):
    cur = conn.cursor()
    cur.execute("SHOW TABLES LIKE 'checklist_items'")
    if not cur.fetchone():
        return
    cur.execute("SELECT item_id, business_name, deadline_week_info FROM checklist_items WHERE business_name = %s AND deadline_week_info = %s",
                (NAME, OLD))
    rows = [dict(zip(("item_id", "business_name", "deadline_week_info"), r)) for r in cur.fetchall()]
    if rows:
        os.makedirs(BACKUP_DIR, exist_ok=True)
        path = os.path.join(BACKUP_DIR, f"before_0045_{datetime.now():%Y%m%d_%H%M%S}.json")
        with open(path, "w", encoding="utf-8") as f:
            json.dump({"checklist_items": rows}, f, ensure_ascii=False, indent=1)
        for r in rows:
            cur.execute("UPDATE checklist_items SET deadline_week_info = %s WHERE item_id = %s AND deadline_week_info = %s",
                        (NEW, r["item_id"], OLD))
    conn.commit()
    print(f"   請假流程期限改成事後 5 日內（含假日）補請：{len(rows)} 筆")
