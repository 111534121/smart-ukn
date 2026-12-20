"""把 LINE 官方帳號收到的訊息改送到本站 (Webhook URL)，讓 campus/line_bot.py 可以回覆。

⚠️ 會動到正式帳號的設定，而且一個官方帳號只能有一個 Webhook URL：切過來之後，原本的網站就收不到訊息。
   - 不加參數：只顯示目前指到哪裡、本站準備好了沒，不會改任何東西。
   - 加 --yes：改成本站網址，並請 LINE 送一次測試。會印出原本的網址，要換回去時用 --url 填回。

用法：
    python tools/setup_line_webhook.py                     # 只看狀態
    python tools/setup_line_webhook.py --yes               # 切到本站 (PUBLIC_SITE_URL)
    python tools/setup_line_webhook.py --yes --url 原本的網址   # 換回去

.env 要有：LINE_CHANNEL_ACCESS_TOKEN、LINE_CHANNEL_SECRET (LINE Developers Console → Messaging API 頻道 →
Basic settings → Channel secret)、PUBLIC_SITE_URL。密鑰只放 .env，不要提交到 Git。
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from setup_richmenu import _request  # noqa: E402  (匯入時會讀 .env，並把主控台編碼設成 UTF-8)

PATH = "/api/line/webhook"
ENDPOINT = "/v2/bot/channel/webhook/endpoint"


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--yes", action="store_true", help="真的改設定 (預設只看狀態)")
    parser.add_argument("--url", help="要設成的完整網址 (預設：本站)")
    args = parser.parse_args()

    token = os.getenv("LINE_CHANNEL_ACCESS_TOKEN")
    if not token:
        sys.exit("請先在 .env 設定 LINE_CHANNEL_ACCESS_TOKEN")
    site = (os.getenv("PUBLIC_SITE_URL") or os.getenv("RENDER_EXTERNAL_URL") or "").strip().rstrip("/")
    target = args.url or (site + PATH if site else "")
    if not target.startswith("https://"):
        sys.exit("網址要是 https:// 開頭，請在 .env 設定 PUBLIC_SITE_URL")

    now = _request(token, "GET", ENDPOINT)
    print(f"目前指到：{now.get('endpoint') or '(沒有設定)'}　{'使用中' if now.get('active') else '停用'}")
    print(f"要改成：　{target}")
    has_secret = bool((os.getenv("LINE_CHANNEL_SECRET") or "").strip())
    print(f"LINE_CHANNEL_SECRET：{'已設定' if has_secret else '還沒設定'}")
    if not args.yes:
        print("\n這只是查看狀態，沒有改任何設定。確認後加 --yes 才會切換。")
        return
    if not args.url and not has_secret:
        sys.exit("請先在 .env 填 LINE_CHANNEL_SECRET 並重新啟動網站，不然切過來也不會回覆")

    _request(token, "PUT", ENDPOINT, body={"endpoint": target})
    result = _request(token, "POST", "/v2/bot/channel/webhook/test", body={"endpoint": target})
    ok = result.get("success")
    print(f"\n已切換。LINE 測試連線：{'成功' if ok else '失敗'}（{result.get('statusCode')} {result.get('reason', '')}）")
    if not ok:
        print("請確認網站有開著、密鑰填對、填好後有重新啟動網站。")
    if now.get("endpoint") and now["endpoint"] != target:
        print(f"要換回原本的：python tools/setup_line_webhook.py --yes --url {now['endpoint']}")
    if not now.get("active"):
        print("Webhook 目前是停用：到 LINE Developers Console → Messaging API → Use webhook 打開。")


if __name__ == "__main__":
    main()
