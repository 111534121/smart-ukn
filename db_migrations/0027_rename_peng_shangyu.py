"""資五忠導師姓名更正：「彭賓鈺」→「彭賞鈺」(學術單位分機表：C504 資管科教師研究室，分機 284)

只改名字，其他欄位不動；只換「整格就是這個名字」的值 (「彭賓鈺」或「彭賓鈺 老師」)，重跑不會再變。
1. 資料庫：帳號姓名、教師名錄、教師專長、課表授課老師、會議成員／出席名單、證照審核人、輔導紀錄的輔導老師
2. data/campus_store.json：專題組別的指導老師 (老師靠這個名字對到自己的組別，不改會看不到)、審查紀錄、課表、
   調課、公告寄件人、教師名錄等欄位
不改：操作紀錄 (audit_logs)、簽核／申請歷程 (JSON 歷程欄位)、搜尋紀錄 (使用者自己打的字)——這些是當時的紀錄，保留原樣。
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

OLD, NEW = "彭賓鈺", "彭賞鈺"
RENAMES = {OLD: NEW, f"{OLD} 老師": f"{NEW} 老師", f"{OLD}老師": f"{NEW}老師"}

# (資料表, 欄位)
DB_FIELDS = [
    ("users", "full_name"),
    ("teacher_directory", "name"),
    ("faculty_profiles", "name"),
    ("class_schedule", "teacher"),
    ("meeting_members", "display_name"),
    ("meeting_attendance", "display_name"),
    ("certificates", "reviewer"),
    ("counseling_records", "counselor_name"),
]


def _has_column(cur, table, column):
    cur.execute(f"SHOW TABLES LIKE '{table}'")
    if not cur.fetchone():
        return False
    cur.execute(f"SHOW COLUMNS FROM `{table}` LIKE '{column}'")
    return cur.fetchone() is not None


def rename_value(value):
    return RENAMES.get(value, value) if isinstance(value, str) else value


def rename_tree(node):
    """JSON 資料裡整格等於舊名字的字串換成新名字；回傳換了幾格"""
    count = 0
    if isinstance(node, dict):
        for k, v in node.items():
            if isinstance(v, str) and v in RENAMES:
                node[k] = RENAMES[v]
                count += 1
            else:
                count += rename_tree(v)
    elif isinstance(node, list):
        for i, v in enumerate(node):
            if isinstance(v, str) and v in RENAMES:
                node[i] = RENAMES[v]
                count += 1
            else:
                count += rename_tree(v)
    return count


def rename_store(store):
    with store.lock:
        n = rename_tree(store.data)
        if n:
            store.save()
    return n


def run(conn, store=None):
    cur = conn.cursor()
    db_rows = 0
    for table, column in DB_FIELDS:
        if not _has_column(cur, table, column):
            continue
        for old, new in RENAMES.items():
            cur.execute(f"UPDATE `{table}` SET `{column}` = %s WHERE `{column}` = %s", (new, old))
            db_rows += cur.rowcount
    conn.commit()
    if store is None:
        try:
            from campus.common import store as campus_store
            store = campus_store
        except Exception:  # 沒有 campus 模組 (單獨跑更新檔) 就只改資料庫
            store = None
    store_cells = rename_store(store) if store is not None else 0
    print(f"   導師姓名更正 彭賓鈺→彭賞鈺：資料庫 {db_rows} 筆、campus_store {store_cells} 格")
