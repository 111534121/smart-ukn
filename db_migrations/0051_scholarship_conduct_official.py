"""2026-12-27：品德楷模獎學金照官網辦法改成「操行成績優良獎學金」；可重跑

出處：試算表「獎助學金」分頁「學生操行成績優良獎學金頒發作業要點」官網連結 (12/27 下載原文核對，
原文標題「康寧大學操行成績優良獎學金頒發作業要點【專科部】」) https://ukn05.ukn.edu.tw/var/file/3/1003/img/615294833.docx
原文：當學年度上、下學期各班操行成績前三至五名 (51 人以上 5 名、41～50 人 4 名、41 人以下 3 名)，沒有固定分數
→ 拿掉沒有出處的操行 88、前學期無不及格；班上排名系統算不出來，寫「排名請以學校公告為準」(要確認)
"""
CONDUCT_URL = "https://ukn05.ukn.edu.tw/var/file/3/1003/img/615294833.docx"
CONDUCT_NOTE = "各班操行成績前 3～5 名（依班級人數），排名請以學校公告為準"
CONDUCT_DESC = ("當學年度上、下學期各班操行成績前三至五名（班級 51 人以上 5 名、41～50 人 4 名、41 人以下 3 名），"
                "頒發獎狀及獎學金：第 1 名 3,000 元、第 2 名 2,000 元、第 3 名 1,000 元、第 4 名 800 元、第 5 名 500 元為上限。")

UPDATES = [
    ("UPDATE scholarships SET name = %s, description = %s, min_conduct = NULL, no_fail_required = 0, min_grade = NULL, "
     "max_grade = NULL, academic_note = %s, announcement_url = %s WHERE name = %s",
     ("操行成績優良獎學金", CONDUCT_DESC, CONDUCT_NOTE, CONDUCT_URL, "品德楷模獎學金"), "品德楷模獎學金 → 操行成績優良獎學金"),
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
