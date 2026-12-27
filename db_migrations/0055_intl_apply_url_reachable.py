"""2026-12-27：「國際專修部線上申請報名」系統網址重新測試連得上，拿掉「系統網址目前連不上（12/11 測試）」；可重跑

12/27 用本機以 User-Agent smart-ukn-check 打 https://ec.ukn.edu.tw/international/ 兩次都回 200 (頁面標題「康寧大學網路報名」)。
只改 knowledge_base 這一筆的 content，網址不變。
"""
KEYWORD = "國際專修部線上申請報名"
OLD = "系統網址目前連不上（12/11 測試）請點下方「原文」進入系統。"
NEW = "請點下方「原文」進入系統。"


def run(conn):
    cur = conn.cursor()
    cur.execute("SHOW TABLES LIKE 'knowledge_base'")
    if not cur.fetchone():
        print("   沒有 knowledge_base 表，略過")
        return
    cur.execute("UPDATE knowledge_base SET content = REPLACE(content, %s, %s) WHERE keyword = %s AND content LIKE %s",
                (OLD, NEW, KEYWORD, "%" + OLD + "%"))
    print(f"   {KEYWORD}：拿掉「連不上」說明 {cur.rowcount} 筆")
    conn.commit()
