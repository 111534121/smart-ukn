"""2026-12-22：學生輔導中心分機更新 (學務處查證)

學輔中心 4 筆申辦表單 (checklist_items) 的聯絡電話原本寫「分機 432, 442」，
改成「分機 440～443（主任 440、心理師 432／442）」。只改還是舊寫法的列，後台改過的不覆蓋；重跑不會再變。
"""
OLD = "02-2632-1181 分機 432, 442"
NEW = "02-2632-1181 分機 440～443（主任 440、心理師 432／442）"


def run(conn):
    cur = conn.cursor()
    try:
        cur.execute("UPDATE checklist_items SET contact_phone = %s WHERE contact_phone = %s", (NEW, OLD))
        conn.commit()
        print(f"   學生輔導中心分機更新：{cur.rowcount} 筆")
    except Exception:
        conn.rollback()
        raise
    finally:
        cur.close()
