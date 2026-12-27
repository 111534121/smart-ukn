"""2026-12-27：學業獎學金名稱照官網辦法、截止日照「獎助學金」頁清單；可重跑

出處：試算表「獎助學金」分頁的「學業成績優良獎學金頒發要點」官網連結 (12/27 下載原文核對，原文標題
「康寧大學學業成績優良獎學金獎勵作業要點」) https://ukn05.ukn.edu.tw/var/file/3/1003/img/230284974.docx
1. 校內學業優秀獎學金 → 學業成績優良獎學金；公告連結改成這份辦法；截止日照清單 2027-03-26 (條件沿用 0049，這裡不改)
2. 清寒助學金：截止日照清單 2027-03-26 (原本 3/08)
"""
ACADEMIC_URL = "https://ukn05.ukn.edu.tw/var/file/3/1003/img/230284974.docx"

UPDATES = [
    ("UPDATE scholarships SET name = %s, deadline = '2027-03-26', announcement_url = %s WHERE name = %s",
     ("學業成績優良獎學金", ACADEMIC_URL, "校內學業優秀獎學金"), "校內學業優秀獎學金 → 學業成績優良獎學金，3/26 截止"),
    ("UPDATE scholarships SET deadline = '2027-03-26' WHERE name = %s AND deadline <> '2027-03-26'",
     ("清寒助學金",), "清寒助學金 3/26 截止"),
]


def run(conn):
    cur = conn.cursor()
    cur.execute("SHOW TABLES LIKE 'scholarships'")
    if not cur.fetchone():
        print("   沒有 scholarships 表，略過")
        return
    cur.execute("SHOW COLUMNS FROM scholarships LIKE 'academic_note'")
    if not cur.fetchone():
        print("   還沒套用 0049，略過")
        return
    for sql, params, label in UPDATES:
        cur.execute(sql, params)
        print(f"   {label}：{cur.rowcount} 筆")
    conn.commit()
