"""2026-12-24：資管科主任資料更正 (依資管科官網首頁 im.ukn.edu.tw 聯絡人) 之一：周建羽

周建羽：職稱「講師兼科副主任」→「講師兼資管科代理主任」，分機「分機 283」→「分機 280」
- teacher_directory：職稱、分機 (只改還是舊值、沒有人送出修改在等審核的那一筆)
- faculty_profiles：職稱；簡介「現任資管科副主任」→「現任資管科代理主任」
程式裡的備援資料 (faculty/__init__.py、campus/facilities.py)、地圖資料 (campus/official_map.json、
db_migrations/data/0006_official_campus_map.json、tools/build_official_map.py) 同一個 commit 一起改。
重跑不會再變 (已經是新值就不動)。
"""
NAME = "周建羽"
OLD_TITLE, NEW_TITLE = "講師兼科副主任", "講師兼資管科代理主任"
OLD_EXT, NEW_EXT = "分機 283", "分機 280"
OLD_SUMMARY, NEW_SUMMARY = "現任資管科副主任", "現任資管科代理主任"


def _has_table(cur, table):
    cur.execute(f"SHOW TABLES LIKE '{table}'")
    return cur.fetchone() is not None


def run(conn):
    cur = conn.cursor()
    directory = profiles = 0
    if _has_table(cur, "teacher_directory"):
        cur.execute("UPDATE teacher_directory SET title = %s, updated_at = NOW() "
                    "WHERE name = %s AND title = %s AND pending_action IS NULL", (NEW_TITLE, NAME, OLD_TITLE))
        directory += cur.rowcount
        cur.execute("UPDATE teacher_directory SET ext = %s, updated_at = NOW() "
                    "WHERE name = %s AND ext = %s AND pending_action IS NULL", (NEW_EXT, NAME, OLD_EXT))
        directory += cur.rowcount
    if _has_table(cur, "faculty_profiles"):
        cur.execute("UPDATE faculty_profiles SET title = %s WHERE name = %s AND title = %s", (NEW_TITLE, NAME, OLD_TITLE))
        profiles += cur.rowcount
        cur.execute("UPDATE faculty_profiles SET research_summary = REPLACE(research_summary, %s, %s) "
                    "WHERE name = %s AND research_summary LIKE %s", (OLD_SUMMARY, NEW_SUMMARY, NAME, f"%{OLD_SUMMARY}%"))
        profiles += cur.rowcount
    conn.commit()
    print(f"   周建羽改資管科代理主任、分機 280：教師名錄 {directory} 處、教師專長 {profiles} 處")
