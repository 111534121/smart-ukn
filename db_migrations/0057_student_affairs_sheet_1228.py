"""2026-12-28：試算表「學務處」分頁本週更新的 3 項 (康寧大學校規與申辦表單資料.xlsx，12/28 版)；可重跑

1. 班級學生幹部名單表格(專科)：舊 PDF → 新版 docx
2. 班級學生幹部名單表格(大學)：舊 PDF → 新版 docx
3. 新增「社團活動計畫書、成果報告」(學務處 課外活動組，連到官網「社團活動核銷」表單頁)

只做這 3 項，沒有整個分頁重新匯入：分頁裡展翅計畫等 16 個連結還是舊網站 sa.ukn.edu.tw 的網址 (已經 404)，
0018 已經換成 ukn05 新位置，整頁重匯會把失效連結蓋回去。
換連結用 UPDATE (同一筆、item_id 不變)，不會像匯入程式那樣因為「名稱 + 連結」不同而多出一筆重複的申辦項目；
說明文字與流程沿用原本的，管理員改過的內容不動。新的一筆用 only_new 新增，已經有就跳過。
12/28 用 User-Agent smart-ukn-check 測過 3 個新連結都回 200 (兩個 docx、一個表單頁)。
"""
import importlib.util
import os

HERE = os.path.dirname(os.path.abspath(__file__))

LINK_UPDATES = [  # (申辦項目名稱, 舊連結, 新連結)
    ("班級學生幹部名單表格(專科)",
     "https://ukn05.ukn.edu.tw/var/file/3/1003/img/341/278521721.pdf",
     "https://ukn05.ukn.edu.tw/var/file/3/1003/img/353821687.docx"),
    ("班級學生幹部名單表格(大學)",
     "https://ukn05.ukn.edu.tw/var/file/3/1003/img/341/492029604.pdf",
     "https://ukn05.ukn.edu.tw/var/file/3/1003/img/523295281.docx"),
]

NEW_ITEMS = [{
    "category_id": 2,
    "category_name": "學務處 課外活動組",
    "business_name": "社團活動計畫書、成果報告",
    "steps_json": "[\"參閱連結中的作業流程說明\"]",
    "required_docs": "申請方式：待確認\n來源：https://ukn05.ukn.edu.tw/p/450-1003-38640,c0.php?Lang=zh-tw",
    "form_download_url": "https://ukn05.ukn.edu.tw/p/405-1003-40744,c1190.php?Lang=zh-tw",
    "system_url": None,
    "audience": "社團",
}]


def run(conn):
    cur = conn.cursor()
    cur.execute("SHOW TABLES LIKE 'checklist_items'")
    if not cur.fetchone():
        print("   沒有 checklist_items 表，略過")
        return
    for name, old, new in LINK_UPDATES:
        cur.execute("UPDATE checklist_items SET form_download_url = %s WHERE business_name = %s AND form_download_url = %s",
                    (new, name, old))
        print(f"   {name}：換成新版 docx {cur.rowcount} 筆")
    conn.commit()
    spec = importlib.util.spec_from_file_location("import_campus_data", os.path.join(HERE, "..", "tools", "import_campus_data.py"))
    importer = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(importer)
    inserted, _, _ = importer.apply(conn, NEW_ITEMS, [], [], only_new=True)
    print(f"   新增「社團活動計畫書、成果報告」{len(inserted['checklist_items'])} 筆 (已經有就跳過)")
