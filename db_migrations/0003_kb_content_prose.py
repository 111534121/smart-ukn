"""2026-12-10：0002 匯入的規章內容改寫成一句話。

0002 匯入時把 Excel 欄位直接串成「單位：學務處\n類型：專區頁面\n適用對象：在校生\n對應功能：knowledge_base」，
智慧搜尋把這段原封不動念給使用者，看起來像資料庫內部格式 (「對應功能：knowledge_base」使用者看不懂)。
這裡把這種舊格式改寫成「「就學貸款」由學務處負責，適用在校生。詳細內容請點下方「原文」…」。
只改符合舊格式的列 (有「單位：」或「對應功能：」那幾行)，其他規章不動；重跑也不會重複改。
"""
import importlib.util
import os

HERE = os.path.dirname(os.path.abspath(__file__))


def run(conn):
    spec = importlib.util.spec_from_file_location("import_campus_data", os.path.join(HERE, "..", "tools", "import_campus_data.py"))
    importer = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(importer)
    cur = conn.cursor(dictionary=True)
    cur.execute("SELECT id, keyword, content FROM knowledge_base WHERE content LIKE %s OR content LIKE %s",
                ("%單位：%", "%對應功能：%"))
    changed = 0
    for row in cur.fetchall():
        new = importer.prose_from_old(row["content"], row["keyword"])
        if new and new != row["content"]:
            cur.execute("UPDATE knowledge_base SET content = %s WHERE id = %s", (new, row["id"]))
            changed += 1
    conn.commit()
    print(f"   規章內容改寫成一句話：{changed} 筆")
