"""用 Lighthouse 量四個主要頁面的分數 (.github/workflows/lighthouse.yml)。

網站要先用示範資料開著。智慧選課要登入，用示範學生帳號登入後把 cookie 帶給 Lighthouse。
用法：python tools/lighthouse_report.py --site http://127.0.0.1:8080 --out lighthouse-report
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import notify  # noqa: E402

PAGES = [("首頁", "home", "/", False), ("智慧搜尋", "search", "/#assistant", False),
         ("智慧選課", "course-plan", "/#course-plan", True), ("登入頁", "login", "/login", False)]
CATEGORIES = [("performance", "效能"), ("accessibility", "無障礙"), ("best-practices", "最佳做法"), ("seo", "SEO")]
MIN_ACCESSIBILITY = 90


def login_cookie(site, username="student1", password="123456"):
    """示範帳號；只能用在示範資料的網站"""
    body = json.dumps({"username": username, "password": password}).encode()
    req = urllib.request.Request(site + "/api/auth/login", body, {"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=20) as res:
        cookies = res.headers.get_all("Set-Cookie") or []
    return "; ".join(c.split(";")[0] for c in cookies)


def measure(site, name, path, cookie, out):
    exe = shutil.which("lighthouse") or shutil.which("lighthouse.cmd")
    if not exe:
        raise SystemExit("找不到 lighthouse，請先 npm install --global lighthouse")
    base = os.path.join(out, name)
    cmd = [exe, site + path, "--quiet", "--output=json", "--output=html", f"--output-path={base}", "--locale=zh-TW",
           "--only-categories=" + ",".join(c for c, _ in CATEGORIES), "--chrome-flags=--headless=new --no-sandbox"]
    if cookie:
        cmd.append("--extra-headers=" + json.dumps({"Cookie": cookie}))
    subprocess.run(cmd, check=False, timeout=240)
    with open(base + ".report.json", encoding="utf-8") as f:
        return json.load(f)


def scores(report):
    return {c: (None if report["categories"][c]["score"] is None else round(report["categories"][c]["score"] * 100)) for c, _ in CATEGORIES}


def failed_audits(report, category="accessibility"):
    refs = [r["id"] for r in report["categories"][category]["auditRefs"] if r["weight"]]
    audits = (report["audits"][i] for i in refs)
    return [f"{a['title']}（{len((a.get('details') or {}).get('items') or [])} 處）" for a in audits if a["score"] is not None and a["score"] < 0.9]


def to_markdown(results):
    """results：[(頁面名稱, 報告)]"""
    lines = ["### Lighthouse 分數（手機版，滿分 100）", "", "| 頁面 | " + " | ".join(t for _, t in CATEGORIES) + " |", "| --- |" + " ---: |" * len(CATEGORIES)]
    warnings = []
    for name, report in results:
        s = scores(report)
        low = s["accessibility"] is not None and s["accessibility"] < MIN_ACCESSIBILITY
        lines.append(f"| {name} | " + " | ".join(("—" if s[c] is None else str(s[c])) + (" ⚠️" if c == "accessibility" and low else "") for c, _ in CATEGORIES) + " |")
        if low:
            warnings.append(f"- **{name}**：" + "、".join(failed_audits(report)))
    if warnings:
        lines += ["", f"⚠️ 無障礙低於 {MIN_ACCESSIBILITY}，請修正（不影響合併）："] + warnings
    return "\n".join(lines + ["", "完整報告在這次執行的 Artifacts：lighthouse-report。效能分數每次會差幾分，屬正常。"])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--site", default="http://127.0.0.1:8080")
    ap.add_argument("--out", default="lighthouse-report")
    args = ap.parse_args()
    site = args.site.rstrip("/")
    os.makedirs(args.out, exist_ok=True)
    cookie = login_cookie(site)
    results = []
    for title, name, path, needs_login in PAGES:
        print(f"量 {title}…", flush=True)
        results.append((title, measure(site, name, path, cookie if needs_login else "", args.out)))
    text = to_markdown(results)
    print(text)
    notify.write_summary(text)
    notify.comment_pull(os.getenv("PR_NUMBER"), "lighthouse", text)
    for title, report in results:
        value = scores(report)["accessibility"]
        if value is not None and value < MIN_ACCESSIBILITY:
            print(f"::warning::{title} 無障礙 {value} 分，低於 {MIN_ACCESSIBILITY}")
    return 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
