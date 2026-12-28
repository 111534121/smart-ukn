"""2026-12-22：徐鵬翔 (企管系副教授兼研發長) 的位置改成行政大樓 6F 研究發展處

0029 新增時座位還沒確認，放「研發處（待核對）」、樓層空白；使用者確認：位置寫「行政大樓 6F 研究發展處」，
樓層填 6，備註「研究室位置待核對」(研究室本身在哪還沒確認)。
只改還是 0029 寫的那個位置的列；後台改過或有人送出修改在等審核的不動，重跑不會再變。
"""

NAME = "徐鵬翔"
OLD_OFFICE = "研發處（待核對）"
NEW = {"building": "A", "floor": 6, "office": "研究發展處（研究室位置待核對）", "unit": "研究發展處"}


def run(conn):
    cur = conn.cursor()
    cur.execute("SHOW TABLES LIKE 'teacher_directory'")
    fixed = 0
    if cur.fetchone():
        cur.execute("UPDATE teacher_directory SET building = %s, floor = %s, office = %s, unit = %s, updated_at = NOW() "
                    "WHERE name = %s AND office = %s AND pending_action IS NULL",
                    (NEW["building"], NEW["floor"], NEW["office"], NEW["unit"], NAME, OLD_OFFICE))
        fixed = cur.rowcount
    conn.commit()
    print(f"   徐鵬翔位置改成行政大樓 6F 研究發展處：{fixed} 筆")
