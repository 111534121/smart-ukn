"""官網連結檢查 (GitHub Actions：.github/workflows/link-check.yml，每週二)。

檢查 campus/source_pages.json 與資料檔裡的連結，404 或連不上的列成清單開 issue (附檔案與哪一筆)。
- 暫時沒回應的重試 2 次才算失敗；401／403 是「要登入或擋機器人」，不算失效，只列數量
- 同一個網站每次間隔 1 秒以上 (學校各處室算同一個網站)，不同網站同時檢查，全部約 30 分鐘

用法：python tools/link_check.py            檢查並印出清單；有 GITHUB_TOKEN 時開 issue
"""
import os
import sys
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))

import notify  # noqa: E402
from data_links import collect, describe  # noqa: E402
from school_http import Fetcher, FetchError, site_of  # noqa: E402

ISSUE = "官網連結失效清單"
WORKERS = 6
NEEDS_LOGIN = (401, 403)
OUTAGE_SHARE = 0.2  # 超過兩成連不上 = 學校主機或網路這次有狀況，不是連結失效


def check_one(fetcher, url):
    """None = 正常；「需要登入」；其他文字 = 失效原因"""
    try:
        fetcher.raw(url, limit=2048)
        return None
    except FetchError as e:
        return "需要登入" if e.status in NEEDS_LOGIN else str(e)


def check_all(links, make_fetcher=lambda: Fetcher(timeout=20), workers=WORKERS):
    """links：{網址: [出現的地方]} → (失效清單, 需要登入的數量)"""
    by_host = {}
    for url in links:
        by_host.setdefault(site_of(url), []).append(url)

    def one_host(urls):
        fetcher = make_fetcher()  # 一個網站一個 Fetcher：自己排隊，間隔 1 秒
        out = []
        for u in urls:
            out.append((u, check_one(fetcher, u)))
            if len(out) % 100 == 0:
                print(f"  {site_of(u)} {len(out)}/{len(urls)}", flush=True)
        return out

    broken, login = [], 0
    with ThreadPoolExecutor(workers) as pool:
        for part in pool.map(one_host, sorted(by_host.values(), key=len, reverse=True)):
            for url, reason in part:
                if reason == "需要登入":
                    login += 1
                elif reason:
                    broken.append({"url": url, "reason": reason, "uses": links[url]})
    return sorted(broken, key=lambda b: (b["uses"][0]["file"], b["url"])), login


def is_outage(broken, total):
    return sum(b["reason"].startswith("連不上") for b in broken) > max(total * OUTAGE_SHARE, 5)


def report(broken, total, login):
    lines = [f"檢查 {total} 個連結，{len(broken)} 個打不開（已重試 2 次）。另有 {login} 個需要登入，不算失效。", ""]
    by_file = {}
    for b in broken:
        by_file.setdefault(b["uses"][0]["file"], []).append(b)
    for file, items in by_file.items():
        lines += [f"### {file}（{len(items)}）", "", "| 哪一筆 | 原因 | 連結 |", "| --- | --- | --- |"]
        for b in items:
            where = "；".join(describe(u) if u["file"] != file else f"{u['where']}{'：' + u['name'] if u['name'] else ''}" for u in b["uses"][:3])
            lines.append(f"| {where.replace('|', '／')} | {b['reason']} | {b['url']} |")
        lines.append("")
    lines.append("db_migrations/data 是已經套用的資料庫更新檔，不要直接改舊檔；請到後台改那一筆，或新增一個更新檔（照 0018_link_replacements.json 的寫法，舊網址就不會再被檢查）。")
    return "\n".join(lines)


def main():
    links = collect()
    print(f"檢查 {len(links)} 個連結…", flush=True)
    broken, login = check_all(links)
    text = report(broken, len(links), login)
    print(text)
    if is_outage(broken, len(links)):
        print("\n太多連結同時連不上，應該是學校主機或網路這次有狀況，不開 issue，下次再檢查")
    elif broken:
        if notify.github_ready():
            notify.report_issue(ISSUE, text, "連結檢查", f"{len(broken)} 個官網連結打不開。", fingerprint=sorted(b["url"] for b in broken))
    else:
        notify.resolve_issue(ISSUE, "這次全部連結都正常，自動關閉。", "連結檢查", "官網連結全部正常。")
    return 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
