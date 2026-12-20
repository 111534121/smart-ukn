"""從試算表每一列的「來源頁」整理出學校官網的法規／表單頁清單 → campus/source_pages.json
(每週自動檢查用，見 campus/source_watch.py)。用法：python tools/build_source_pages.py [xlsx 路徑]"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from import_campus_data import read_workbook  # noqa: E402
from build_official_map import DEFAULT_XLSX  # noqa: E402


# 試算表沒有、但網站有用到的官方頁 (12/20 確認：忘記密碼找資訊組)
EXTRA = [("https://ils.ukn.edu.tw/p/412-1002-222-1.php", "資圖中心與圖書館", "資訊暨圖書中心資訊組")]
# 給每週自動更新 (tools/update_school_data.py) 用的頁面：不是法規／表單清單，所以標 use，站內的「官網異動」不比對
AUTOMATION = [("https://im.ukn.edu.tw/p/403-1028-16-1.php?Lang=zh-tw", "資管科", "資訊管理科", "公告"),
              ("https://ec.ukn.edu.tw/Schedule/ClassSchedule.aspx", "課表查詢", "教務處", "課表"),
              ("https://ent20.jctv.ntut.edu.tw/tapply/", "二技升學", "技專校院招生委員會聯合會", "二技")]


def main():
    xlsx = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_XLSX
    pages = {}
    for sheet, rows in read_workbook(xlsx).items():
        for r in rows:
            url = str(r.get("來源頁") or "").strip()
            if url.startswith("http") and "ptsearch" not in url:  # 全站搜尋結果頁不是固定清單，不檢查
                pages.setdefault(url, {"url": url, "sheet": sheet, "unit": str(r.get("單位") or "").strip()})
    for url, sheet, unit in EXTRA:
        pages.setdefault(url, {"url": url, "sheet": sheet, "unit": unit})
    for url, sheet, unit, use in AUTOMATION:
        pages[url] = {"url": url, "sheet": sheet, "unit": unit, "use": use}
    out = sorted(pages.values(), key=lambda p: (p["sheet"], p["url"]))
    with open(os.path.join(ROOT, "campus", "source_pages.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print(f"{len(out)} 個來源頁")


if __name__ == "__main__":
    main()
