"""2026-12-21：資管科「實習週記」的「開啟」改連學校的實習週記管理系統

原本連到資管科網站的公告頁 (im.ukn.edu.tw … 2629)，學生點了還要再找；週記實際上是在
學校的實習週記管理系統 (https://oes3.ukn.edu.tw/~intern/) 填寫繳交，所以 form_download_url 改成系統網址。
只改網址還是原本那個的列 (後台改過的不覆蓋)；重跑不會再變。
"""

OLD_URL = "https://im.ukn.edu.tw/p/405-1028-2629,c1193.php?Lang=zh-tw"
NEW_URL = "https://oes3.ukn.edu.tw/~intern/"


def run(conn):
    cur = conn.cursor()
    try:
        cur.execute("UPDATE checklist_items SET form_download_url = %s "
                    "WHERE business_name LIKE %s AND category_name LIKE %s AND form_download_url = %s",
                    (NEW_URL, "%實習週記", "%資訊管理%", OLD_URL))
        n = cur.rowcount
        conn.commit()
        print(f"   實習週記連結改成實習週記管理系統 {n} 筆")
    except Exception:
        conn.rollback()
        raise
