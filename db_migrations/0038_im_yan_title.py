"""2026-12-24：資管科主任資料更正 (依資管科官網首頁 im.ukn.edu.tw 聯絡人) 之二：嚴竹華

嚴竹華：職稱「副教授兼科主任」→「副教授」(現在資管科代理主任是周建羽，見 0037)
- teacher_directory：職稱 (只改還是舊值、沒有人送出修改在等審核的那一筆)
- faculty_profiles：職稱；簡介拿掉「現任資管科主任，」
分機照舊 (分機 286)。重跑不會再變。
"""
NAME = "嚴竹華"
OLD_TITLE, NEW_TITLE = "副教授兼科主任", "副教授"
OLD_SUMMARY = "現任資管科主任，"


def _has_table(cur, table):
    cur.execute(f"SHOW TABLES LIKE '{table}'")
    return cur.fetchone() is not None


def run(conn):
    cur = conn.cursor()
    directory = profiles = 0
    if _has_table(cur, "teacher_directory"):
        cur.execute("UPDATE teacher_directory SET title = %s, updated_at = NOW() "
                    "WHERE name = %s AND title = %s AND pending_action IS NULL", (NEW_TITLE, NAME, OLD_TITLE))
        directory = cur.rowcount
    if _has_table(cur, "faculty_profiles"):
        cur.execute("UPDATE faculty_profiles SET title = %s WHERE name = %s AND title = %s", (NEW_TITLE, NAME, OLD_TITLE))
        profiles += cur.rowcount
        cur.execute("UPDATE faculty_profiles SET research_summary = REPLACE(research_summary, %s, '') "
                    "WHERE name = %s AND research_summary LIKE %s", (OLD_SUMMARY, NAME, f"%{OLD_SUMMARY}%"))
        profiles += cur.rowcount
    conn.commit()
    print(f"   嚴竹華職稱改副教授：教師名錄 {directory} 處、教師專長 {profiles} 處")
