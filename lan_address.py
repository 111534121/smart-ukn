"""找出這台電腦在區網 (熱點、Wi-Fi) 的 IP，給手機掃 QR code 用。

原本只靠「假裝連 8.8.8.8」讓系統挑對外網卡；完全斷網 (離線展示、只開熱點) 時沒有預設路由會失敗，
QR code 就變成手機打不開的 127.0.0.1。這裡改成：
  1. 環境變數 SHARE_HOST (離線展示腳本 start_offline.bat 會自動填熱點 IP)
  2. 系統挑的對外網卡 (有網路時)
  3. 本機所有網卡裡的私有 IP，熱點常用的網段優先 (Windows 行動熱點 192.168.137.x、iPhone 172.20.10.x、Android 192.168.43.x)
"""
import ipaddress
import os
import socket

# 熱點常用網段：越前面越優先
HOTSPOT_PREFIXES = ("192.168.137.", "172.20.10.", "192.168.43.", "192.168.49.")


def valid_share_host(host):
    """SHARE_HOST 只接受區網 IPv4 (不能是 127.x、0.0.0.0 或亂打的字)，避免 QR code 指到奇怪的地方"""
    try:
        ip = ipaddress.IPv4Address(str(host or "").strip())
    except ValueError:
        return False
    return ip.is_private and not ip.is_loopback and not ip.is_unspecified and not ip.is_link_local


def local_ipv4s():
    """本機所有網卡的 IPv4 (不含 127.x)"""
    found = []
    try:
        infos = socket.getaddrinfo(socket.gethostname(), None, socket.AF_INET)
    except OSError:
        infos = []
    for info in infos:
        ip = info[4][0]
        if valid_share_host(ip) and ip not in found:
            found.append(ip)
    return found


def rank(ip):
    for i, prefix in enumerate(HOTSPOT_PREFIXES):
        if ip.startswith(prefix):
            return i
    return len(HOTSPOT_PREFIXES)


def pick_lan_ip(candidates=None):
    """從網卡清單挑一個：熱點網段優先，其次一般區網 (192.168 → 10 → 172.16-31)"""
    ips = list(candidates if candidates is not None else local_ipv4s())
    ips = [ip for ip in ips if valid_share_host(ip)]
    if not ips:
        return None
    order = {"192": 0, "10": 1, "172": 2}
    return sorted(ips, key=lambda ip: (rank(ip), order.get(ip.split(".")[0], 3)))[0]


def outbound_ip():
    """有網路時系統選的對外網卡 IP；斷網時回傳 None"""
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.connect(("8.8.8.8", 80))  # UDP 不會真的送封包，只是讓系統選出對外的網卡
            ip = s.getsockname()[0]
            return ip if valid_share_host(ip) else None
    except OSError:
        return None


def lan_host():
    """手機要連的這台電腦 IP；都找不到回傳 None"""
    forced = os.getenv("SHARE_HOST", "").strip()
    if forced and valid_share_host(forced):
        return forced
    return outbound_ip() or pick_lan_ip()
