"""找出資料檔裡的網址：連結檢查、每週資料更新共用。

回傳每個網址出現在哪個檔案的哪一筆，出問題時組員直接知道要改哪裡。
"""
import glob
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# 會放官網連結的資料檔；課表資料沒有網址，學校資料紀錄檔 (school_data_snapshot.json) 是抓來的，不重複檢查
DATA_FILES = ["campus/source_pages.json", "campus/scholarship_offices.json", "campus/form_variants.json", "links.json", "school_calendar.json",
              "curriculum/*.json", "learning/data/*.json", "db_migrations/data/*.json"]
URL_RE = re.compile(r"https?://[^\s\"'<>（）()，。、；「」]+(?:\([^\s\"'<>()]*\)[^\s\"'<>（）()，。、；「」]*)*")
NAME_KEYS = ("title", "name", "official_term", "business_name", "名稱", "表單名稱", "法規名稱", "system_name", "label", "unit")


def _walk(node, where, name=""):
    if isinstance(node, dict):
        name = next((str(node[k]) for k in NAME_KEYS if isinstance(node.get(k), str) and node[k].strip()), name)
        for key, value in node.items():
            if not str(key).startswith("_"):  # 底線開頭的是說明文字
                yield from _walk(value, f"{where}.{key}" if where else str(key), name)
    elif isinstance(node, list):
        for i, value in enumerate(node, 1):
            yield from _walk(value, f"{where} 第 {i} 筆".strip(), name)
    elif isinstance(node, str):
        for url in URL_RE.findall(node):
            yield url.rstrip(".,;:"), where, name


def data_files(root=ROOT):
    out = []
    for pattern in DATA_FILES:
        out += sorted(glob.glob(os.path.join(root, pattern)))
    return out


def replaced_urls(root=ROOT):
    """已經用更新檔換掉的舊網址：舊更新檔裡還留著，但資料庫不再使用"""
    out = set()
    for path in glob.glob(os.path.join(root, "db_migrations/data/*_link_replacements.json")):
        with open(path, encoding="utf-8") as f:
            out |= {link["_old"] for link in json.load(f)["links"]}
    return out


def collect(root=ROOT):
    """{網址: [{"file", "where", "name"}]}，不含已經換掉的舊網址"""
    found, old = {}, replaced_urls(root)
    for path in data_files(root):
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        rel = os.path.relpath(path, root).replace("\\", "/")
        for url, where, name in _walk(data, ""):
            if url in old:
                continue
            found.setdefault(url, []).append({"file": rel, "where": where, "name": name[:60]})
    return found


def describe(use):
    return f"{use['file']}（{use['where']}{'：' + use['name'] if use['name'] else ''}）"
