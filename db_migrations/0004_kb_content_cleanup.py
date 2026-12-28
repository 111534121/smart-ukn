"""2026-12-10：規章內容再整理一次 (接在 0003 後面)。

1. 拿掉 Excel 裡給組員看的整理備註：「已逐筆展開，見本頁下方」「可能可串接或參考」「可參考做老師／行政人員請假功能」…
2. 只給教職員的規章 (人事室表單、教職員工請假辦法…) 不再提示「本站線上請假 / 行政申請流程」(那些是學生用的功能)

要改哪幾筆、改前改後的內容都在 db_migrations/data/0004_kb_content_cleanup.json。
只改「內容還跟 0003 改完一模一樣」的列：管理員在後台自己改過的不會被蓋掉；重跑也不會重複改。
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))


def run(conn):
    with open(os.path.join(HERE, "data", "0004_kb_content_cleanup.json"), encoding="utf-8") as f:
        changes = json.load(f)["changes"]
    cur = conn.cursor()
    changed = 0
    for c in changes:
        cur.execute("UPDATE knowledge_base SET content = %s WHERE keyword = %s AND url = %s AND content = %s",
                    (c["to"], c["keyword"], c["url"], c["from"]))
        changed += cur.rowcount
    conn.commit()
    print(f"   規章內容整理：{changed} 筆")
