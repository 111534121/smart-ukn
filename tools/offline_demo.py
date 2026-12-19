"""離線展示版：筆電本機啟動 (不連外網)，手機連筆電熱點掃 QR code 就能用、能線上簽名。

用法：雙擊專案根目錄的 start_offline.bat，或
    python tools/offline_demo.py              # 預設 port 8080
    python tools/offline_demo.py --port 8090
    python tools/offline_demo.py --check      # 只檢查環境、印網址，不開網站

會做的事：
  1. 找熱點 IP (Windows 行動熱點 192.168.137.1 優先，見 lan_address.py)
  2. 看本機 MySQL 有沒有開：有開用本機資料庫，沒開網站會自動改用示範資料 (全部虛構)
  3. 關掉 ngrok 與公開網址 (PUBLIC_SITE_URL)，QR code 一律指到熱點 IP
  4. 印出手機要開的網址與 QR code，然後開網站；關掉視窗或按 Ctrl+C 結束
詳細步驟見 docs/離線展示版_筆電本機啟動.md
"""
import argparse
import os
import socket
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from lan_address import HOTSPOT_PREFIXES, local_ipv4s, pick_lan_ip, valid_share_host  # noqa: E402


def port_free(port, host="0.0.0.0"):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 0)
        try:
            s.bind((host, port))
            return True
        except OSError:
            return False


def mysql_up(host=None, port=None, timeout=1.0):
    """本機 MySQL (XAMPP) 有沒有在聽；只測連線，不登入"""
    host = host or os.getenv("DB_HOST", "127.0.0.1")
    port = int(port or os.getenv("DB_PORT", 3306))
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except OSError:
        return False


def offline_env(ip, port, base=None):
    """傳給網站的環境變數：關 ngrok、清公開網址、指定熱點 IP"""
    env = dict(base if base is not None else os.environ)
    env.update({
        "OFFLINE_DEMO": "1",
        "SHARE_HOST": ip,
        "PORT": str(port),
        "HOST": "0.0.0.0",
        "PUBLIC_SITE_URL": "",        # .env 裡的 ngrok 網址不要用 (python-dotenv 不會蓋掉已經有的變數)
        "RENDER_EXTERNAL_URL": "",
        "DISABLE_AUTO_NGROK": "1",
        "PYTHONIOENCODING": "utf-8",
    })
    return env


def ascii_qr(text):
    """在命令列視窗印 QR code (手機直接掃螢幕)"""
    try:
        import io
        import qrcode
        qr = qrcode.QRCode(border=1)
        qr.add_data(text)
        qr.make(fit=True)
        out = io.StringIO()
        qr.print_ascii(out=out, invert=True)
        return out.getvalue()
    except Exception:
        return ""


def plan(port, share_host=None):
    """檢查環境，回傳 (可以開嗎, 熱點 IP, 訊息列)"""
    lines, ok = [], True
    ips = local_ipv4s()
    ip = share_host if share_host and valid_share_host(share_host) else pick_lan_ip(ips)
    hotspot = bool(ip) and ip.startswith(HOTSPOT_PREFIXES)
    if not ip:
        ok = False
        lines.append("❌ 找不到區網 IP：請先開筆電的「行動熱點」(設定 → 網路和網際網路 → 行動熱點)，"
                     "或讓筆電和手機連同一個 Wi-Fi／手機熱點，再重新執行")
    else:
        lines.append(f"✅ 手機要連的 IP：{ip}" + ("（熱點）" if hotspot else "（一般區網；確認手機連的是同一個網路）"))
        if len(ips) > 1:
            lines.append(f"   這台電腦的網卡：{', '.join(ips)}；不對的話用 --host 指定，例如 --host 192.168.137.1")
    if mysql_up():
        lines.append("✅ 本機 MySQL 有開：使用本機資料庫")
    else:
        lines.append("ℹ️ 本機 MySQL 沒開：網站會改用示範資料 (全部虛構)，一樣能登入、申請、簽名")
    if not port_free(port):
        ok = False
        lines.append(f"❌ port {port} 已經有程式在用 (可能網站已經開著)。先關掉那個視窗，或用 --port 換一個，例如 --port 8090")
    else:
        lines.append(f"✅ port {port} 可以用")
    return ok, ip, lines


def main(argv=None):
    ap = argparse.ArgumentParser(description="離線展示版：筆電本機啟動")
    ap.add_argument("--port", type=int, default=int(os.getenv("PORT") or 8080))
    ap.add_argument("--host", help="手動指定手機要連的 IP (例如 192.168.137.1)")
    ap.add_argument("--check", action="store_true", help="只檢查、印網址，不開網站")
    args = ap.parse_args(argv)
    if not 0 < args.port < 65536:
        print("❌ port 要在 1–65535 之間")
        return 2
    if args.host and not valid_share_host(args.host):
        print(f"❌ --host {args.host} 不是區網 IP (例如 192.168.137.1)")
        return 2

    print("=" * 60)
    print("康寧大學資管科智慧校園服務平台：離線展示版")
    print("=" * 60)
    ok, ip, lines = plan(args.port, args.host)
    print("\n".join(lines))
    if not ok:
        return 1
    url = f"http://{ip}:{args.port}/"
    print("\n📱 手機連上同一個熱點後，用相機掃下面的 QR code 或輸入網址：")
    print(f"   {url}")
    qr = ascii_qr(url)
    if qr:
        print(qr)
    print(f"💻 筆電瀏覽器也請開 {url} (用這個網址開，電子章的手機簽名 QR code 才會指到熱點)")
    print("   示範帳號：學生 student1、老師 teacher1，密碼 123456 (資料全部虛構)")
    print("⚠️ 第一次跑如果跳出 Windows 防火牆視窗，請勾「私人網路」和「公用網路」再按允許，手機才連得進來")
    if args.check:
        return 0
    print("\n網站啟動中…關掉這個視窗或按 Ctrl+C 結束\n", flush=True)
    try:
        return subprocess.call([sys.executable, os.path.join(ROOT, "app.py")], cwd=ROOT, env=offline_env(ip, args.port))
    except KeyboardInterrupt:
        return 0


if __name__ == "__main__":
    sys.exit(main())
