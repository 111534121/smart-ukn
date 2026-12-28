"""每天自動測試 (GitHub Actions：.github/workflows/nightly-tests.yml，每天 03:00)。

1. 跑 check_all.py (裡面已包含全部 pytest)，失敗開 issue 並附失敗的測試名稱
2. 檢查測試裡寫死的日期：寫的時候還沒到、現在已經過去的，列出來提醒改成「今天＋幾天」，不然測試會突然失敗。
   跟今天無關的日期，在那一行加註解「固定日期」就不再提醒

用法：python tools/nightly_check.py            兩項都跑
      python tools/nightly_check.py --dates    只檢查日期
"""
import glob
import os
import re
import subprocess
import sys
from datetime import date, datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [ROOT, os.path.join(ROOT, "tools")]

import notify  # noqa: E402

ISSUE_TESTS = "每天自動測試失敗"
ISSUE_DATES = "測試裡有寫死而且已經過去的日期"
DATE_RE = re.compile(r"(?<![\d-])(20\d\d)-(\d{2})-(\d{2})(?![\d-])")


def expired(lines, today):
    """lines：[(檔案, 行號, 這行寫入的日期, 內容)] → 寫的時候還在未來、現在已經過去的"""
    found = []
    for file, number, written, text in lines:
        if "固定日期" in text:
            continue
        for parts in DATE_RE.findall(text):
            try:
                day = date(*map(int, parts))
            except ValueError:
                continue  # 故意寫錯的日期 (測防呆用)
            if written < day < today:
                found.append({"file": file, "line": number, "date": day.isoformat(), "text": text.strip()[:100]})
    return found


def blame(path):
    """每一行是哪一天寫的 → [(行號, 日期, 內容)]"""
    out = subprocess.run(["git", "blame", "--line-porcelain", "--", path], cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace").stdout
    rows, written, number = [], None, 0
    for line in out.splitlines():
        head = re.match(r"^\^?[0-9a-f]{39,40} \d+ (\d+)", line)
        if head:
            number = int(head.group(1))
        elif line.startswith("author-time "):
            written = datetime.fromtimestamp(int(line.split()[1]), notify.TAIPEI).date()
        elif line.startswith("\t"):
            rows.append((number, written, line[1:]))
    return rows


def find_expired(today):
    lines = []
    for path in sorted(glob.glob(os.path.join(ROOT, "tests", "*.py")) + glob.glob(os.path.join(ROOT, "tests", "*.js"))):
        with open(path, encoding="utf-8") as f:
            if not any(date_text >= "2026-09" for date_text in re.findall(r"20\d\d-\d\d", f.read())):
                continue  # 專題開始 (2026/09) 以前的日期不可能是「寫的時候還沒到」
        rel = os.path.relpath(path, ROOT).replace("\\", "/")
        lines += [(rel, n, written, text) for n, written, text in blame(rel)]
    return expired(lines, today)


def check_dates():
    found = find_expired(notify.taipei_now().date())
    print(f"寫死而且已經過去的日期：{len(found)} 處")
    for f in found:
        print(f"  {f['file']}:{f['line']} {f['date']}")
    if found:
        body = "\n".join(["這些日期寫的時候還沒到，現在已經過去。測試現在可能還會過，但跟「今天」比較的功能會突然失敗，請改成用今天加減天數，"
                          "或確認跟今天無關，在那一行加註解「固定日期」。", "", "| 位置 | 日期 | 內容 |", "| --- | --- | --- |"]
                         + [f"| {f['file']}:{f['line']} | {f['date']} | `{f['text'].replace('|', '／').replace('`', '')}` |" for f in found[:200]])
        if notify.github_ready():
            notify.report_issue(ISSUE_DATES, body, "每天測試", f"測試裡有 {len(found)} 處寫死的日期已經過去。",
                                fingerprint=sorted(f"{f['file']}{f['date']}{f['text']}" for f in found))
    else:
        notify.resolve_issue(ISSUE_DATES, "已經沒有過期的日期，自動關閉。", "每天測試", "測試裡的過期日期已處理。")


def run_tests():
    import check_all
    results = [step() for step in (check_all.check_python_syntax, check_all.check_js_syntax, check_all.check_merge_hygiene,
                                   check_all.check_pytest, check_all.check_self_check)]
    for r in results:
        print(f"{check_all.icon(r)} {r['name']}：{r['summary']}")
        for d in r.get("details", []):
            print(f"   · {d}")
    failed = [r for r in results if r["ok"] is False]
    if failed:
        lines = [f"{notify.time_text()} 的自動測試有 {len(failed)} 項沒過：", ""]
        for r in failed:
            lines += [f"### {r['name']}（{r['summary']}）", ""] + [f"- {d}" for d in r.get("details", [])[:50]] + [""]
        lines.append(f"執行紀錄：{notify.run_link()}")
        details = [d for r in failed for d in r.get("details", [])]
        notify.report_issue(ISSUE_TESTS, "\n".join(lines), "每天測試", f"{len(failed)} 項沒過：{'；'.join(r['name'] for r in failed)}",
                            fingerprint=sorted(details))
    else:
        notify.resolve_issue(ISSUE_TESTS, f"{notify.time_text()} 全部通過，自動關閉。", "每天測試", "自動測試已恢復全部通過。")
    return 1 if failed else 0


def main():
    check_dates()
    return 0 if "--dates" in sys.argv else run_tests()


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
