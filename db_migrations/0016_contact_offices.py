"""2026-12-20：承辦單位與分機依使用者確認更正 (只改示範／整理資料的文字，不動學生資料)

1. checklist_items：資管科表單的電話原本寫「分機 280, 283」→ 283 (科助，收件)；其他列寫到 280, 283 的 → 282 (科辦)
2. checklist_items：學務處課外活動組原本只有總機 → 分機 420 (試算表「獎助學金」分頁：洽課外組 #420)
3. announcements：「獎助學金申請開始受理」的單位 生輔組 → 學務處課外活動組
只改還是舊值的列，後台改過的不覆蓋；重跑不會再變。
"""


def run(conn):
    cur = conn.cursor()
    try:
        n = []
        cur.execute("UPDATE checklist_items SET contact_phone = '02-2632-1181 分機 283' "
                    "WHERE category_name LIKE '%資訊管理%' AND contact_phone IN ('02-2632-1181 分機 280, 283', '02-2632-1181 分機 280,283')")
        n.append(cur.rowcount)
        cur.execute("UPDATE checklist_items SET contact_phone = REPLACE(contact_phone, '分機 280, 283', '分機 282') "
                    "WHERE contact_phone LIKE '%分機 280, 283%'")
        n.append(cur.rowcount)
        cur.execute("UPDATE checklist_items SET contact_phone = '02-2632-1181 分機 420' "
                    "WHERE category_name LIKE '%課外活動組%' AND contact_phone = '02-2632-1181'")
        n.append(cur.rowcount)
        cur.execute("UPDATE announcements SET office = '學務處課外活動組' WHERE office IN ('生輔組', '學務處生輔組', '學務處生活輔導組') "
                    "AND title LIKE '%獎助學金申請%'")
        n.append(cur.rowcount)
        conn.commit()
        print(f"   資管科表單電話 {n[0]} 筆、其他資管科電話 {n[1]} 筆、課外活動組電話 {n[2]} 筆、獎助學金公告單位 {n[3]} 筆")
    except Exception:
        conn.rollback()
        raise
