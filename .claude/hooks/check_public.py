"""UserPromptSubmit hook：每次送出訊息前檢查網站有沒有公開 (ngrok 通道指向固定網址 → 本機 8080 → 各頁打得開)，
把結果塞給 Claude，讓它在每則回覆開頭寫「公開狀態」。
12/27 省 ngrok 流量 (免費帳號每月 1 GB)：不再從公開網址打，ngrok 看本機管理介面 (127.0.0.1:4040)，
各頁改打本機 http://127.0.0.1:8080，完全不經過 ngrok。"""
import json
import sys
import urllib.request

sys.stdout.reconfigure(encoding="utf-8")  # Windows 預設 cp950 印不出 emoji

PUBLIC = "https://cupped-friday-overdue.ngrok-free.dev"
PORT = "8080"
LOCAL = f"http://127.0.0.1:{PORT}"


def get(url, headers=None, timeout=4):
    req = urllib.request.Request(url, headers=headers or {})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, r.read()
    except urllib.error.HTTPError as e:
        return e.code, b""
    except Exception:
        return None, b""


problems = []
status, body = get("http://127.0.0.1:4040/api/tunnels", timeout=2)
tunnel = None
if status == 200:
    for t in json.loads(body or b"{}").get("tunnels", []):
        if t.get("public_url", "").startswith("https://"):
            tunnel = t
if not tunnel:
    problems.append("ngrok 沒在跑")
else:
    if tunnel["public_url"].rstrip("/") != PUBLIC:
        problems.append(f"ngrok 網址不是固定網址 ({tunnel['public_url']})")
    fwd = str(tunnel.get("config", {}).get("addr", "")).rsplit(":", 1)[-1]
    if fwd != PORT:
        problems.append(f"ngrok 轉到 port {fwd}，不是 {PORT}")

local, _ = get(f"http://127.0.0.1:{PORT}/healthz", timeout=2)
if local != 200:
    problems.append(f"本機網站 port {PORT} 沒回應")
elif tunnel:
    # 所有要從外面 (手機 / LINE / 訪客) 打開的功能都在本機測一次 (不打公開網址，省 ngrok 流量)
    checks = {
        "首頁": "/",
        "公告頁": "/announcements",
        "網站分享 QR": "/api/public-site/qr.svg",
        "電子章查驗": "/verify/stamp/TEST",
        "手機簽名頁": "/seal/sign/test",
    }
    ok, bad = [], []
    for name, path in checks.items():
        code, _ = get(LOCAL + path, timeout=6)
        (ok if code == 200 else bad).append(name if code == 200 else f"{name}(HTTP {code})")
    if bad:
        problems.append("打不開：" + "、".join(bad))
    detail = "、".join(ok)

line = (f"🌍 公開狀態：已公開 {PUBLIC} → 本機 {PORT}（{detail} 都打得開）" if not problems
        else "🔒 公開狀態：未全部公開 — " + "；".join(problems))
print(json.dumps({"hookSpecificOutput": {
    "hookEventName": "UserPromptSubmit",
    "additionalContext": f"[自動檢查] {line}。請在這次回覆最開頭原樣寫出這一行公開狀態；"
                         "若未公開，先修好 (開 ngrok --url 固定網址、用 PORT=8080 開網站) 再處理使用者的要求。"}},
    ensure_ascii=False))
