"""把 MySQL 裡整理好的校規、表單、同義詞、線上系統匯出成 campus/offline_data.json。

沒有 MySQL 的地方 (Render、離線展示) 讀這一份，智慧搜尋才答得出跟平常一樣的內容。
只匯出公開資料表，不含任何學生、帳號、申請資料；資料庫只讀不寫。
新增會改到這幾張表的更新檔 (db_migrations) 之後要重跑一次，忘了跑測試會提醒。

用法：python tools/export_offline_data.py
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
OUT = os.path.join(ROOT, "campus", "offline_data.json")
TABLES = {  # 資料表: (排序, 要匯出的欄位)
    "checklist_items": ("item_id", "item_id category_id category_name business_name steps_json required_docs office_hours office_location "
                                   "contact_phone form_download_url system_url deadline_week_info related_kb_id audience"),
    "knowledge_base": ("id", "id category_id subcategory keyword official_term content doc_name page url updated_at"),
    "knowledge_categories": ("category_id", "category_id category_name icon sort_order"),
    "synonym_dictionary": ("synonym_id", "synonym_id category_id user_keyword official_term"),
    "online_systems": ("id", "id name office purpose description url"),
}


def related_migrations():
    """會改到這幾張表的更新檔檔名"""
    folder = os.path.join(ROOT, "db_migrations")
    out = []
    for name in sorted(os.listdir(folder)):
        if re.match(r"\d{4}_.+\.(sql|py)$", name):
            with open(os.path.join(folder, name), encoding="utf-8") as f:
                text = f.read()
            if any(t in text for t in TABLES):
                out.append(name)
    return out


def main():
    import db_sync
    conn = db_sync.connect()
    try:
        waiting = db_sync.pending(conn)
        if waiting:
            sys.exit(f"資料庫還有更新沒套用，先開一次網站再匯出：{'、'.join(waiting)}")
        cur = conn.cursor(dictionary=True)
        data = {"_comment": "由 tools/export_offline_data.py 產生，不要手改。沒有 MySQL 時網站讀這份校規與表單資料", "migrations": related_migrations()}
        for table, (key, columns) in TABLES.items():
            cur.execute(f"SELECT {', '.join(columns.split())} FROM {table} ORDER BY {key}")
            rows = cur.fetchall()
            for r in rows:
                if isinstance(r.get("steps_json"), str):
                    r["steps_json"] = json.loads(r["steps_json"])
            data[table] = rows
            print(f"{table}：{len(rows)} 筆")
    finally:
        conn.close()
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        json.dump(data, f, ensure_ascii=False, indent=0, default=str)
    print(f"已寫入 {os.path.relpath(OUT, ROOT)}（{os.path.getsize(OUT) // 1024} KB）")


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    main()
