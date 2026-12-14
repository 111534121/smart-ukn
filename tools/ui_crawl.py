"""瀏覽器實測：真的開一個 Chrome，用每種身分登入，把每個頁面、每個分頁都點過一次，抓畫面上的程式錯誤。

用法：
    python tools/ui_crawl.py          單獨跑 (約 4～5 分鐘)
    python check_all.py --ui          一鍵檢查時順便跑

pytest 測的是後端 API；這支補上 pytest 測不到的「前端畫面」：
    - JS 例外 (例如程式要寫進一個已經被刪掉的格子 → 整個載入流程中斷，後面的列表畫不出來)
    - console.error、API 回 5xx、檔案載入失敗
    - 響應式版面：360／390／768／1024px 寬時整頁比視窗寬 (文字凸出去) 就算失敗

安全：會另外開一個「隔離的」測試伺服器 (tools/ui_test_server.py，port 8099)，示範模式、資料寫到暫存資料夾，
不連 MySQL、不連外網、不寄信，跟你正在開的網站 (8080) 互不影響。
需要：Google Chrome 或 Microsoft Edge，加上 Node.js 或 VS Code (見 js_runtime.py)。
"""
import json
import os
import subprocess
import sys
import time
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from js_runtime import find_node  # noqa: E402

PORT = 8099
# 測試時本來就斷網，天氣 API 連不上回 502 是正常的
EXPECTED_OFFLINE = ("/api/campus/weather",)
BROWSERS = [
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    os.path.expandvars(r"%LOCALAPPDATA%\Google\Chrome\Application\chrome.exe"),
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/usr/bin/google-chrome",
]


def find_browser():
    return next((p for p in BROWSERS if os.path.isfile(p)), None)


def run(log=print):
    """回傳 (ok, 摘要, 問題清單)；ok=None 表示這台電腦沒辦法跑 (略過)"""
    node, browser = find_node(), find_browser()
    if not node or not browser:
        return None, "找不到 Chrome/Edge 或 Node.js/VS Code，略過", []
    server = subprocess.Popen([sys.executable, "-I", os.path.join(ROOT, "tools", "ui_test_server.py"), str(PORT)],
                              cwd=ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        for _ in range(60):
            try:
                urllib.request.urlopen(f"http://127.0.0.1:{PORT}/healthz", timeout=1)
                break
            except OSError:
                time.sleep(0.5)
        else:
            return False, f"測試伺服器 (port {PORT}) 開不起來，可能被別的程式佔用", []
        p = subprocess.run([node, os.path.join(ROOT, "tools", "ui_crawl.js"), browser, f"http://127.0.0.1:{PORT}"],
                           cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=1300)
        for line in (p.stderr or "").splitlines():
            if line.strip():
                log(line)
        last = (p.stdout or "").strip().splitlines()[-1:] or [""]
        try:
            problems = json.loads(last[0])["problems"]
        except (ValueError, KeyError):
            return False, "瀏覽器實測執行失敗", [(p.stdout + p.stderr)[-500:]]
    finally:
        server.terminate()
    problems = [x for x in problems if not any(u in x["text"] for u in EXPECTED_OFFLINE)]
    details = [f"[{x['label']}] {x['where']}：{x['kind']} {x['text']}" for x in problems]
    return not problems, ("每種身分的每個頁面都沒有錯誤" if not problems else f"{len(problems)} 個畫面錯誤"), details


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    print("🌐 瀏覽器實測 (約 8～10 分鐘)…")
    ok, summary, details = run()
    print(("✅ " if ok else "⏭️ " if ok is None else "❌ ") + summary)
    for d in details:
        print("   · " + d)
    sys.exit(0 if ok is not False else 1)
