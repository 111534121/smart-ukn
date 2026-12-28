"""把 0027 改回來：資五忠導師姓名是「彭賓鈺」沒錯 (使用者 12/22 確認：五忠班導就是彭賓鈺)

0027 依學術單位分機表把名字改成「彭賞鈺」，但分機表那個字是錯的。這裡用跟 0027 一樣的範圍與規則改回：
只換整格就是這個名字的值 (「彭賞鈺」「彭賞鈺 老師」→「彭賓鈺」「彭賓鈺 老師」)，其他欄位不動，重跑不會再變。
資料庫：帳號、教師名錄、教師專長、課表、會議成員／出席、證照審核人、輔導紀錄；data/campus_store.json 一樣整格換回。
0027 沒動的操作紀錄、簽核歷程、搜尋紀錄本來就還是「彭賓鈺」。
"""
import importlib.util
import os

HERE = os.path.dirname(os.path.abspath(__file__))


def _base():
    spec = importlib.util.spec_from_file_location("m0027", os.path.join(HERE, "0027_rename_peng_shangyu.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def run(conn, store=None):
    m = _base()
    m.OLD, m.NEW = "彭賞鈺", "彭賓鈺"
    m.RENAMES = {"彭賞鈺": "彭賓鈺", "彭賞鈺 老師": "彭賓鈺 老師", "彭賞鈺老師": "彭賓鈺老師"}
    cur = conn.cursor()
    db_rows = 0
    for table, column in m.DB_FIELDS:
        if not m._has_column(cur, table, column):
            continue
        for old, new in m.RENAMES.items():
            cur.execute(f"UPDATE `{table}` SET `{column}` = %s WHERE `{column}` = %s", (new, old))
            db_rows += cur.rowcount
    conn.commit()
    if store is None:
        try:
            from campus.common import store as campus_store
            store = campus_store
        except Exception:
            store = None
    store_cells = m.rename_store(store) if store is not None else 0
    print(f"   導師姓名改回 彭賞鈺→彭賓鈺：資料庫 {db_rows} 筆、campus_store {store_cells} 格")
