"""把 LINE 官方帳號切到筆電 (ngrok)、A 台或 B 台 Render (12/21 備援)。

    python tools/switch_server.py                 # 只看目前指向哪台
    python tools/switch_server.py --to local      # 預覽切到筆電 ngrok (筆電要開著網站和 ngrok)
    python tools/switch_server.py --to local --yes
    python tools/switch_server.py --to b          # 預覽：列出要改的內容、檢查 B 台準備好了沒，不改任何設定
    python tools/switch_server.py --to b --yes    # 真的切換

LOCAL = https://collected-bottle-citric.ngrok-free.dev (12/21 起為主)、A = https://smart-ukn-1210.onrender.com、B = https://smart-ukn-b.onrender.com (備援)

--yes 會依序改三件事，任何一步失敗就停下來，已改的照印出來；修好後再執行同一行即可 (重複執行沒關係)：
  1. 5 個 LIFF 的 Endpoint URL (LIFF API，用 LINE Login 頻道的 token)
  2. Messaging API 的 Webhook URL，改完請 LINE 送一次測試
  3. 重建圖文選單 (PUBLIC_SITE_URL 用該台網址)

選單和機器人回覆裡的網站連結都是 liff.line.me 固定連結 (campus/line_links.py)，跟著 LIFF Endpoint 走，
所以切換後舊訊息裡的連結也會開到新的那台。歡迎訊息也請用固定連結，例如
https://liff.line.me/{LINE_LIFF_ID}/go/ (首頁)。

.env 要有 (只讀，不會印出)：
  LINE_CHANNEL_ACCESS_TOKEN      Messaging API 頻道
  LINE_LOGIN_CHANNEL_SECRET      LINE Login 頻道 (LIFF 所在的頻道) → Basic settings → Channel secret
  LINE_LOGIN_CHANNEL_ID          可不填，預設用 LIFF ID 前面的數字 (2012863681)
  (或直接給 LINE_LOGIN_CHANNEL_ACCESS_TOKEN，就不用上面兩個)
  LINE_LIFF_ID、LINE_LIFF_ID_SCHEDULE、LINE_LIFF_ID_FAVORITES、LINE_LIFF_ID_NOTICES、LINE_LIFF_ID_TODO
"""
import argparse
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import setup_richmenu  # noqa: E402  (匯入時會讀 .env，並把主控台編碼設成 UTF-8)
from setup_richmenu import _request  # noqa: E402

SERVERS = {
    "a": "https://smart-ukn-1210.onrender.com",
    "b": "https://smart-ukn-b.onrender.com",
    "local": "https://collected-bottle-citric.ngrok-free.dev",  # 12/21 起以筆電為主：筆電開著網站 (port 8080) 和 ngrok
}
WEBHOOK_PATH = "/api/line/webhook"
WEBHOOK_ENDPOINT = "/v2/bot/channel/webhook/endpoint"
LIFF_PAGES = [  # (環境變數, 名稱, Endpoint 結尾)
    ("LINE_LIFF_ID", "設定常用功能", "/liff/menu"),
    ("LINE_LIFF_ID_SCHEDULE", "我的課表", "/liff/schedule"),
    ("LINE_LIFF_ID_FAVORITES", "我的常用功能", "/liff/favorites"),
    ("LINE_LIFF_ID_NOTICES", "我的公告", "/liff/notices"),
    ("LINE_LIFF_ID_TODO", "待辦通知", "/liff/todo"),
]


def which(url):
    """網址屬於哪台：a / b / 其他"""
    for key, base in SERVERS.items():
        if (url or "").startswith(base):
            return key.upper()
    return "其他"


def http(url, data=None, timeout=90):
    """回傳 (狀態碼, 內容前 2000 字, 轉址目標)；不跟著轉址"""
    class NoRedirect(urllib.request.HTTPRedirectHandler):
        def redirect_request(self, *a, **k):
            return None
    req = urllib.request.Request(url, data=data, headers={"User-Agent": "smart-ukn-switch"})
    try:
        with urllib.request.build_opener(NoRedirect).open(req, timeout=timeout) as r:
            return r.status, r.read(2000).decode("utf-8", "replace"), ""
    except urllib.error.HTTPError as e:
        location = e.headers.get("Location", "")
        e.close()
        return e.code, "", location
    except Exception as e:
        return 0, type(e).__name__, ""


def check_server(base):
    """檢查那台準備好了沒；回傳問題清單 (空的 = 可以切)。免費主機睡著時第一次要等約 30 秒"""
    problems = []
    status, _, _ = http(base + "/healthz")
    if status != 200:
        return [f"/healthz 回 {status or '連不上'}，網站沒開或還在部署"]
    for _env, name, path in LIFF_PAGES:
        status, _, _ = http(base + path)
        if status != 200:
            problems.append(f"{path}（{name}）回 {status}，不是新版")
    status, _, location = http(base + "/liff/menu/go/announcements")
    if status != 302 or not location.endswith("/announcements"):
        problems.append("/liff/menu/go/ 固定連結轉址沒有作用，要部署 12/21 以後的 main")
    status, _, _ = http(base + WEBHOOK_PATH, data=b"{}")
    if status == 503:
        problems.append("LINE_CHANNEL_SECRET 或 LINE_CHANNEL_ACCESS_TOKEN 沒填 (Webhook 回 503)")
    elif status != 401:
        problems.append(f"Webhook 回 {status or '連不上'}，應該是 401 (沒簽章被擋 = 正常)")
    return problems


def login_token():
    """LIFF API 要用 LINE Login 頻道的 token：有現成的就用，沒有就用頻道密鑰換一個 15 分鐘的"""
    token = (os.getenv("LINE_LOGIN_CHANNEL_ACCESS_TOKEN") or "").strip()
    if token:
        return token
    secret = (os.getenv("LINE_LOGIN_CHANNEL_SECRET") or "").strip()
    if not secret:
        return ""
    channel = (os.getenv("LINE_LOGIN_CHANNEL_ID") or os.getenv("LINE_LIFF_ID", "").split("-")[0]).strip()
    body = urllib.parse.urlencode({"grant_type": "client_credentials", "client_id": channel,
                                   "client_secret": secret}).encode()
    req = urllib.request.Request("https://api.line.me/oauth2/v3/token", data=body,
                                 headers={"Content-Type": "application/x-www-form-urlencoded"})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            return json.loads(r.read()).get("access_token", "")
    except urllib.error.HTTPError as e:
        print(f"⚠ LINE Login 頻道換 token 失敗 ({e.code})：LIFF 看不到也改不了，請確認 .env 的 LINE_LOGIN_CHANNEL_SECRET "
              "是 LINE Login 頻道 (不是 Messaging API) 的 Channel secret；Webhook 和圖文選單照常處理\n")
        return ""


def liff_apps(token):
    """{liffId: app}；token 是 LINE Login 頻道的"""
    data = _request(token, "GET", "/liff/v1/apps")
    return {a["liffId"]: a for a in data.get("apps", [])}


def liff_plan(apps, base):
    """回傳 [(環境變數, 名稱, liffId, 現在的 Endpoint, 要改成)]"""
    plan = []
    for env, name, path in LIFF_PAGES:
        liff_id = (os.getenv(env) or "").strip()
        app = apps.get(liff_id) if apps is not None else None
        now = ((app or {}).get("view") or {}).get("url", "") if app else ("(找不到這個 LIFF)" if apps is not None else "?")
        plan.append((env, name, liff_id, now, base + path if base else ""))
    return plan


def show_status(token, ltoken):
    webhook = _request(token, "GET", WEBHOOK_ENDPOINT)
    url = webhook.get("endpoint") or ""
    print(f"Webhook：{url or '(沒有設定)'}　{'使用中' if webhook.get('active') else '停用'}　→ {which(url)}")
    sides = [which(url)]
    if ltoken:
        for _env, name, liff_id, now, _ in liff_plan(liff_apps(ltoken), ""):
            print(f"LIFF {name}（{liff_id}）：{now}　→ {which(now)}")
            sides.append(which(now))
    else:
        print("LIFF：.env 沒有 LINE Login 頻道的密鑰，看不到 (見檔案開頭說明)")
    menus = _request(token, "GET", "/v2/bot/richmenu/list").get("richmenus", [])
    links = sorted({a["action"].get("uri", "") for m in menus for a in m.get("areas", []) if a["action"].get("uri")})
    direct = sorted({which(u) for u in links if any(u.startswith(b) for b in SERVERS.values())})
    print(f"圖文選單：{len(menus)} 個，連結 {len(links)} 個" + (f"，直接連到 {'、'.join(direct)} 台" if direct else "，網站連結都是固定連結"))
    sides += direct
    known = set(sides)
    if len(known) == 1 and "其他" not in known:
        side = known.pop()
        print(f"\n目前指向：{side} 台 ({SERVERS[side.lower()]})" + ("" if ltoken else "，LIFF 沒檢查"))
    else:
        print("\n目前指向：沒有全部在同一台，請用 --to local、--to a 或 --to b 再切一次")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--to", choices=sorted(SERVERS), help="要切到哪台 (local = 筆電 ngrok、a、b)；不加就只看目前狀態")
    parser.add_argument("--yes", action="store_true", help="真的改設定 (預設只預覽)")
    args = parser.parse_args()

    token = (os.getenv("LINE_CHANNEL_ACCESS_TOKEN") or "").strip()
    if not token:
        sys.exit("請先在 .env 設定 LINE_CHANNEL_ACCESS_TOKEN")
    ltoken = login_token()
    if not args.to:
        show_status(token, ltoken)
        return

    base = SERVERS[args.to]
    print(f"要切到：{args.to.upper()} 台 {base}\n")

    print("1. LIFF Endpoint")
    apps = liff_apps(ltoken) if ltoken else None
    plan = liff_plan(apps, base)
    for _env, name, liff_id, now, new in plan:
        print(f"   {name}（{liff_id or '沒設定'}）：{now}\n      → {new}{'　(已經是)' if now == new else ''}")
    if not ltoken:
        print("   ⚠ .env 沒有 LINE_LOGIN_CHANNEL_SECRET (或 LINE_LOGIN_CHANNEL_ACCESS_TOKEN)，LIFF 改不了")

    now_hook = _request(token, "GET", WEBHOOK_ENDPOINT).get("endpoint") or "(沒有設定)"
    print(f"\n2. Webhook：{now_hook}\n      → {base}{WEBHOOK_PATH}")

    os.environ["PUBLIC_SITE_URL"] = base
    menus = setup_richmenu.build_menus()
    links = sorted({a["action"]["uri"] for m in menus for a in m["areas"] if a["action"].get("uri")})
    print(f"\n3. 重建圖文選單 {len(menus)} 個 (PUBLIC_SITE_URL={base})，連結：")
    for u in links:
        print(f"      {u}")

    print(f"\n檢查 {args.to.upper()} 台 (睡著的話第一次要等約 30 秒)…")
    problems = check_server(base)
    for p in problems:
        print(f"   ✗ {p}")
    if not problems:
        print("   ✓ 新版、LINE 密鑰都有、固定連結轉址正常")

    missing = [name for env, name, liff_id, now, _ in plan if not liff_id or (apps is not None and liff_id not in apps)]
    if missing:
        problems.append(f"找不到 LIFF：{'、'.join(missing)}")
    if not args.yes:
        print("\n這只是預覽，沒有改任何設定。" + ("確認後加 --yes 才會切換。" if not problems and ltoken else "上面的問題修好後再加 --yes。"))
        return
    if problems or not ltoken:
        sys.exit("\n有問題沒解決，沒有改任何設定。")

    print("\n開始切換…")
    for env, name, liff_id, now, new in plan:
        if now != new:
            view_type = (apps[liff_id].get("view") or {}).get("type") or "full"  # 只改網址，畫面大小照舊
            _request(ltoken, "PUT", f"/liff/v1/apps/{liff_id}", body={"view": {"type": view_type, "url": new}})
        print(f"   ✓ LIFF {name}")
    target = base + WEBHOOK_PATH
    _request(token, "PUT", WEBHOOK_ENDPOINT, body={"endpoint": target})
    result = _request(token, "POST", "/v2/bot/channel/webhook/test", body={"endpoint": target})
    if not result.get("success"):
        sys.exit(f"   ✗ Webhook 已改，但 LINE 測試失敗（{result.get('statusCode')} {result.get('reason', '')}）。"
                 "請打開網站叫醒它、確認密鑰後再執行一次；選單還沒重建。")
    print("   ✓ Webhook (LINE 測試連線成功)")
    setup_richmenu.apply_menus(token, menus)
    print("   ✓ 圖文選單\n")
    show_status(token, ltoken)


if __name__ == "__main__":
    main()
