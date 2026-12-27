"""2026-12-27：資管專題獎學金照官網辦法改成「資管科專題競賽獎學金」；可重跑

出處：試算表「獎助學金」分頁「資管科專題競賽獎學金辦法」官網連結 (12/27 下載原文核對)
https://ukn05.ukn.edu.tw/var/file/3/1003/img/1391/653212101.pdf
原文：本科在學學生參加本科指導辦理之「資管科專題競賽」並獲得優勝之隊伍；軟體開發組、軟體應用組各
第一名 900 元、第二名 800 元、第三名 600 元、佳作 300 元 → 拿掉沒有出處的 3～5 年級 (限資管科保留)，
得獎系統沒有資料，由學生自己勾選；金額寫最高 900 元
"""
IM_CONTEST_URL = "https://ukn05.ukn.edu.tw/var/file/3/1003/img/1391/653212101.pdf"
IM_CONTEST_SELF = "參加資管科專題競賽並獲優勝（第一～三名或佳作）"
IM_CONTEST_DESC = ("資管科在學學生參加本科指導辦理之「資管科專題競賽」並獲優勝的隊伍：軟體開發組、軟體應用組各頒"
                   "第一名 900 元、第二名 800 元、第三名 600 元、佳作 300 元，依資管科公告由得獎學生領取。")

UPDATES = [
    ("UPDATE scholarships SET name = %s, description = %s, amount = 900, min_grade = NULL, max_grade = NULL, "
     "self_check_items = %s, announcement_url = %s WHERE name = %s",
     ("資管科專題競賽獎學金", IM_CONTEST_DESC, IM_CONTEST_SELF, IM_CONTEST_URL, "資訊管理科專題研究獎學金"),
     "資訊管理科專題研究獎學金 → 資管科專題競賽獎學金"),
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
