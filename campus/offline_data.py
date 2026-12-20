"""沒有 MySQL 時的校規與表單資料 (campus/offline_data.json，由 tools/export_offline_data.py 從資料庫匯出)。

app.py 的示範資料 (DEMO_CHECKLISTS、DEMO_KNOWLEDGE_BASE、DEMO_SYNONYMS) 用 extend() 把這裡的資料接在後面：
原本的示範項目留著 (編號與內容不變)，同名的不重複加，編號撞到的換新編號。
"""
import json
import os

PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "offline_data.json")


def load(path=PATH):
    """讀不到或壞掉回空的：網站照樣用原本的示範資料開起來"""
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def extend(base, rows, id_key, name_of):
    """base + rows；name_of(列) 相同的算同一項，留 base 的"""
    out = list(base)
    names, used = {name_of(r) for r in out}, {r.get(id_key) for r in out}
    spare = max([i for i in used if isinstance(i, int)] + [r.get(id_key) or 0 for r in rows] + [0])
    for row in rows:
        if name_of(row) in names:
            continue
        row = dict(row)
        if row.get(id_key) in used:
            spare += 1
            row[id_key] = spare
        used.add(row[id_key])
        out.append(row)
    return out
