"""網站上線檢查 (GitHub Actions：.github/workflows/uptime.yml，每天 07:30、18:30)。

檢查部署網址的首頁與 /api/assistant/status：要回應 200，而且 3 秒內。
免費主機閒置後第一次打開要等它啟動，所以沒過會等 30 秒再試，最多試 3 次，都沒過才算連不上。
首頁被 Cloudflare 的真人驗證頁擋住、但 /api/assistant/status 正常時，代表網站有開著，只記錄、不通報。
全部都是 429 或真人驗證頁 (主機防護擋下自動檢查) 時，改等 2 分鐘再試；還是一樣就通報，但寫明「網站不一定有掛」。
連不上開 issue「網站連不上 YYYY/MM/DD」；恢復後留言並關閉。

網址放在 repo 的 Variables：SITE_URL (例如 https://smart-ukn.onrender.com)。沒設定就略過。
"""
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))

import notify  # noqa: E402

PATHS = ["/", "/api/assistant/status"]
MAX_SECONDS = 3.0
TRIES = 3
WAIT = 30
BLOCKED_WAIT = 120  # 12/27 (#38)：被主機防護擋下 (429／真人驗證) 時，30 秒後再試通常還是被擋，等久一點
PREFIX = "網站連不上"
CHALLENGE = "真人驗證頁"  # 主機前面的 Cloudflare 擋下自動檢查，不是網站回的


def get(url):
    """回傳 (狀態碼, 秒數)；連不上時狀態碼是 0，被 Cloudflare 驗證頁擋下時是 CHALLENGE"""
    start = time.monotonic()
    req = urllib.request.Request(url, headers={"User-Agent": "smart-ukn-uptime", "ngrok-skip-browser-warning": "1"})
    try:
        with urllib.request.urlopen(req, timeout=60) as res:
            res.read()
            return res.status, time.monotonic() - start
    except urllib.error.HTTPError as e:
        seconds = time.monotonic() - start
        try:
            page = e.read(3000)
        except Exception:
            page = b""
        e.close()
        blocked = e.headers.get("cf-mitigated") == "challenge" or (
            e.code in (403, 429, 503) and "cloudflare" in (e.headers.get("Server") or "").lower() and b"<title>Just a moment" in page)
        return (CHALLENGE if blocked else e.code), seconds
    except Exception:
        return 0, time.monotonic() - start


def check(site, fetch=get, sleep=time.sleep):
    """回傳問題清單 (空的 = 正常)"""
    problems, was_blocked = [], False
    for attempt in range(TRIES):
        if attempt:
            sleep(BLOCKED_WAIT if was_blocked else WAIT)
        problems, blocked = [], []
        for path in PATHS:
            status, seconds = fetch(site.rstrip("/") + path)
            print(f"第 {attempt + 1} 次 {path}：{status or '連不上'}，{seconds:.1f} 秒")
            if status == CHALLENGE:
                blocked.append(path)
            elif status != 200:
                problems.append(f"{path}：{'連不上' if not status else f'回應 {status}'}")
            elif seconds > MAX_SECONDS:
                problems.append(f"{path}：花了 {seconds:.1f} 秒（超過 {MAX_SECONDS:.0f} 秒）")
        if PATHS[1] in blocked:  # 連狀態 API 都看不到，就不能確定網站有開著
            problems += [f"{path}：被{CHALLENGE}擋住" for path in blocked]
        elif blocked and not problems:
            print(f"{'、'.join(blocked)} 被{CHALLENGE}擋住，但狀態 API 正常，當作網站有開著")
        was_blocked = any(p.endswith(f"被{CHALLENGE}擋住") or p.endswith("回應 429") for p in problems)
        if not problems:
            break
    return problems


def only_blocked(problems):
    """全部都是 429 或真人驗證頁：多半是主機前面的防護擋下 GitHub 的檢查，不一定是網站掛了"""
    return bool(problems) and all(p.endswith(f"被{CHALLENGE}擋住") or p.endswith("回應 429") for p in problems)


def main():
    site = os.getenv("SITE_URL", "").strip()
    parts = urllib.parse.urlsplit(site)
    if parts.scheme not in ("http", "https") or not parts.hostname:
        print("沒有設定 SITE_URL（Settings → Secrets and variables → Actions → Variables），略過檢查")
        return 0
    problems = check(site)
    now = notify.taipei_now()
    if problems:
        body = "\n".join([f"{notify.time_text(now)} 檢查 {site}，試了 {TRIES} 次都沒過：", ""] + [f"- {p}" for p in problems]
                         + ["", ("這次都是 429（太多次）或真人驗證頁：多半是主機前面的防護擋下 GitHub 的自動檢查，網站不一定有掛，"
                                 "請自己打開網址確認；擋下的情況通常幾小時內會自己解除。" if only_blocked(problems)
                                 else "請看主機是否停止、資料庫是否連得上。") + "恢復後下一次檢查會自動留言並關閉。",
                            "", f"執行紀錄：{notify.run_link()}"])
        summary = ("自動檢查被主機防護擋下（網站不一定有掛）：" if only_blocked(problems) else "網站連不上：") + "；".join(problems)
        notify.report_issue(f"{PREFIX} {now:%Y/%m/%d}", body, "網站上線檢查", summary,
                            fingerprint=f"{now:%Y%m%d%H}", prefix=PREFIX)
    else:
        print("網站正常")
        notify.resolve_issue(PREFIX, f"{notify.time_text(now)} 檢查已恢復正常，自動關閉。", "網站上線檢查", "網站已恢復正常。", prefix=True)
    return 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
