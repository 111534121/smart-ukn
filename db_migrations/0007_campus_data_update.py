"""2026-12-12：重新匯入一次試算表 (康寧大學校規與申辦表單資料.xlsx，12/12 版)。

待辦「重新下載試算表 xlsx，讓程式端再匯入一次」：12/8 匯入 (0002) 之後組員又補了
「各系科與中心」分頁 (15 個系科／中心的表單與法規)、秘書室、其他行政單位 (國際處、多益、教學評量…)。
這裡只放 0002 還沒有的列，資料在 db_migrations/data/0007_campus_data_update.json：
    checklist_items 174 筆 (各系科與中心 152、秘書室 15、其他行政單位 7)
    knowledge_base  249 筆 (各系科與中心 223、其他行政單位 21、教務處表單流程 3、秘書室 2)
只新增、不更新 (only_new)：同名同連結已經有的就跳過，管理員在後台改過的內容不會被蓋掉；重跑也不會重複新增。
申辦流程的地點依承辦單位自動帶 (campus/official_map.py)，規章內容已經是一句話的寫法 (跟 0003/0004 一致)。
"""
import importlib.util
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))


def run(conn):
    spec = importlib.util.spec_from_file_location("import_campus_data", os.path.join(HERE, "..", "tools", "import_campus_data.py"))
    importer = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(importer)
    with open(os.path.join(HERE, "data", "0007_campus_data_update.json"), encoding="utf-8") as f:
        data = json.load(f)
    importer.apply(conn, data["checklist_items"], data["knowledge_base"], data["online_systems"], only_new=True)
    print(f"   試算表補匯入：申辦流程 {len(data['checklist_items'])} 筆、規章 {len(data['knowledge_base'])} 筆 (已有的跳過)")
