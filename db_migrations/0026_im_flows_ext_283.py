"""把 0024 改錯的電話改回來：資管科申辦項目 (checklist_items) 的聯絡電話「分機 282」→「分機 283」

12/20 定的規則：一般聯絡打科辦 282；實習、表單送件、科內獎學金找科助 283 (科助蘇渝婷)。
申辦項目是表單送件，所以應該是 283。0024 誤以為 283 是周建羽老師的分機 (周建羽主任是 280)，把 17 筆改成 282。
只改地點是資管科辦公室、電話還是 0024 改成的「02-2632-1181 分機 282」的列；後台改過的不動，重跑不會再變。
「資管科辦公室在哪」(處室清單) 維持 282，不在這裡。
"""

IM_LOCATION = "第一教學大樓 3 樓 資管科辦公室（科辦）"
WRONG_PHONE = "02-2632-1181 分機 282"
ASSISTANT_PHONE = "02-2632-1181 分機 283"


def run(conn):
    cur = conn.cursor()
    cur.execute("SHOW TABLES LIKE 'checklist_items'")
    fixed = 0
    if cur.fetchone():
        cur.execute("UPDATE checklist_items SET contact_phone = %s WHERE office_location = %s AND contact_phone = %s",
                    (ASSISTANT_PHONE, IM_LOCATION, WRONG_PHONE))
        fixed = cur.rowcount
    conn.commit()
    print(f"   資管科申辦項目電話改回科助分機 283：{fixed} 筆")
