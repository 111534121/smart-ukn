"""把 pytest-cov 的 coverage.json 整理成摘要、PR 留言與徽章 (.github/workflows/coverage.yml)。

用法：python -m pytest --cov --cov-report=json
      python tools/coverage_report.py --json coverage.json --badge badge/coverage.svg
"""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import notify  # noqa: E402


def by_module(data):
    """[(模組, 已測行數, 總行數)]；資料夾算一個模組，根目錄的檔案各算一個"""
    total = {}
    for path, info in data["files"].items():
        parts = path.replace("\\", "/").split("/")
        item = total.setdefault(parts[0] + ("/" if len(parts) > 1 else ""), [0, 0])
        item[0] += info["summary"]["covered_lines"]
        item[1] += info["summary"]["num_statements"]
    return sorted(((name, c, n) for name, (c, n) in total.items() if n), key=lambda x: -x[2])


def percent(covered, count):
    return covered * 100 / count if count else 100.0


def to_markdown(data):
    rows = by_module(data)
    covered, count = sum(r[1] for r in rows), sum(r[2] for r in rows)
    lines = [f"### 測試覆蓋率：{percent(covered, count):.1f}%", "", f"{count:,} 行程式中，測試有執行到 {covered:,} 行。", "",
             "<details><summary>各模組</summary>", "", "| 模組 | 覆蓋率 | 已測／總行數 |", "| --- | ---: | ---: |"]
    lines += [f"| {name} | {percent(c, n):.0f}% | {c:,}／{n:,} |" for name, c, n in rows]
    return "\n".join(lines + ["", "</details>"]), percent(covered, count)


def badge(value):
    color = "#2e7d32" if value >= 80 else "#b26a00" if value >= 60 else "#c62828"
    text = f"{value:.0f}%"
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="104" height="20" role="img" aria-label="測試覆蓋率 {text}">'
            f'<title>測試覆蓋率 {text}</title><rect width="66" height="20" fill="#444"/><rect x="66" width="38" height="20" fill="{color}"/>'
            f'<g fill="#fff" text-anchor="middle" font-family="Verdana,sans-serif" font-size="11">'
            f'<text x="33" y="14">測試覆蓋率</text><text x="85" y="14">{text}</text></g></svg>\n')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", default="coverage.json")
    ap.add_argument("--badge", default="")
    args = ap.parse_args()
    with open(args.json, encoding="utf-8") as f:
        text, value = to_markdown(json.load(f))
    print(text)
    notify.write_summary(text)
    notify.comment_pull(os.getenv("PR_NUMBER"), "coverage", text)
    if args.badge:
        os.makedirs(os.path.dirname(args.badge) or ".", exist_ok=True)
        with open(args.badge, "w", encoding="utf-8") as f:
            f.write(badge(value))
    return 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
