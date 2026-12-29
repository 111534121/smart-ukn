"""錄音17 老師意見 4：離線展示版 (筆電本機啟動、手機連熱點掃 QR code 完成線上簽名)"""
import io
import os
import socket
from contextlib import redirect_stdout

import pytest

import app as app_module
import lan_address
import public_portal
from tools import offline_demo

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


@pytest.fixture(autouse=True)
def no_public_url(monkeypatch):
    for k in ("PUBLIC_SITE_URL", "RENDER_EXTERNAL_URL", "SHARE_HOST", "OFFLINE_DEMO"):
        monkeypatch.delenv(k, raising=False)


# ---------- 找熱點 IP ----------

@pytest.mark.parametrize("host,ok", [
    ("192.168.137.1", True), ("172.20.10.2", True), ("10.0.0.5", True),
    ("127.0.0.1", False), ("0.0.0.0", False), ("8.8.8.8", False), ("169.254.1.1", False),
    ("", False), ("abc", False), ("192.168.137.1:8080", False), ("http://192.168.137.1", False),
])
def test_valid_share_host(host, ok):
    assert lan_address.valid_share_host(host) is ok


def test_pick_lan_ip_prefers_hotspot():
    assert lan_address.pick_lan_ip(["10.1.2.3", "192.168.1.20", "192.168.137.1"]) == "192.168.137.1"
    assert lan_address.pick_lan_ip(["10.1.2.3", "172.20.10.4"]) == "172.20.10.4"
    assert lan_address.pick_lan_ip(["10.1.2.3", "192.168.1.20"]) == "192.168.1.20"
    assert lan_address.pick_lan_ip(["127.0.0.1"]) is None
    assert lan_address.pick_lan_ip([]) is None


def test_lan_host_works_offline(monkeypatch):
    """斷網 (連 8.8.8.8 失敗) 也要從網卡挑出熱點 IP"""
    monkeypatch.setattr(lan_address, "outbound_ip", lambda: None)
    monkeypatch.setattr(lan_address, "local_ipv4s", lambda: ["10.9.8.7", "192.168.137.1"])
    assert lan_address.lan_host() == "192.168.137.1"
    monkeypatch.setenv("SHARE_HOST", "172.20.10.3")
    assert lan_address.lan_host() == "172.20.10.3"
    monkeypatch.setenv("SHARE_HOST", "127.0.0.1")  # 亂填的不理
    assert lan_address.lan_host() == "192.168.137.1"


# ---------- 啟動腳本 ----------

def test_offline_env_disables_ngrok_and_public_url():
    env = offline_demo.offline_env("192.168.137.1", 8080, base={"PUBLIC_SITE_URL": "https://x.ngrok-free.dev", "KEEP": "1"})
    assert env["PUBLIC_SITE_URL"] == "" and env["DISABLE_AUTO_NGROK"] == "1"
    assert env["OFFLINE_DEMO"] == "1" and env["SHARE_HOST"] == "192.168.137.1" and env["PORT"] == "8080"
    assert env["HOST"] == "0.0.0.0" and env["KEEP"] == "1"


def test_plan_reports_missing_ip_and_busy_port(monkeypatch):
    monkeypatch.setattr(offline_demo, "local_ipv4s", lambda: [])
    monkeypatch.setattr(offline_demo, "mysql_up", lambda: False)
    ok, ip, lines = offline_demo.plan(65000)
    assert not ok and ip is None and any("找不到區網 IP" in l for l in lines)
    assert any("示範資料" in l for l in lines)

    monkeypatch.setattr(offline_demo, "local_ipv4s", lambda: ["192.168.137.1"])
    with socket.socket() as s:
        s.bind(("0.0.0.0", 0))
        s.listen(1)
        busy = s.getsockname()[1]
        ok, ip, lines = offline_demo.plan(busy)
    assert not ok and ip == "192.168.137.1" and any("已經有程式在用" in l for l in lines)


def test_check_mode_prints_url_and_qr(monkeypatch):
    monkeypatch.setattr(offline_demo, "local_ipv4s", lambda: ["192.168.137.1"])
    monkeypatch.setattr(offline_demo, "mysql_up", lambda: True)
    monkeypatch.setattr(offline_demo, "port_free", lambda port, host="0.0.0.0": True)
    called = []
    monkeypatch.setattr(offline_demo.subprocess, "call", lambda *a, **k: called.append(1) or 0)
    out = io.StringIO()
    with redirect_stdout(out):
        assert offline_demo.main(["--check", "--port", "8080"]) == 0
    text = out.getvalue()
    assert "http://192.168.137.1:8080/" in text and "本機資料庫" in text and "█" in text
    assert not called, "--check 不能真的開網站"


@pytest.mark.parametrize("args", [["--host", "8.8.8.8", "--check"], ["--host", "abc", "--check"], ["--port", "0", "--check"], ["--port", "70000", "--check"]])
def test_bad_arguments_rejected(args):
    with redirect_stdout(io.StringIO()):
        assert offline_demo.main(args) == 2


def test_launcher_and_docs_exist():
    bat = open(os.path.join(ROOT, "start_offline.bat"), encoding="utf-8").read()
    assert "tools\\offline_demo.py" in bat and "chcp 65001" in bat
    doc = open(os.path.join(ROOT, "docs", "離線展示版_筆電本機啟動.md"), encoding="utf-8").read()
    for words in ("start_offline.bat", "行動熱點", "192.168.137.1", "手機簽名", "防火牆", "全部虛構"):
        assert words in doc, words


# ---------- 網站：離線時 QR code 指到熱點 ----------

def test_share_qr_uses_hotspot_only_in_offline_mode(client, monkeypatch):
    r = client.get("/api/public-site").get_json()
    assert r["ready"] is False and client.get("/api/public-site/qr.svg").status_code == 409
    monkeypatch.setenv("OFFLINE_DEMO", "1")
    monkeypatch.setenv("SHARE_HOST", "192.168.137.1")
    monkeypatch.setenv("PORT", "8080")
    r = client.get("/api/public-site").get_json()
    assert r["ready"] is True and r["public_url"] == "http://192.168.137.1:8080/"
    assert client.get("/api/public-site/qr.svg").status_code == 200
    # 有正式公開網址時還是用公開網址
    monkeypatch.setenv("PUBLIC_SITE_URL", "https://campus.example.edu")
    assert client.get("/api/public-site").get_json()["public_url"] == "https://campus.example.edu/"


def test_offline_site_url_validates_port(monkeypatch):
    monkeypatch.setenv("OFFLINE_DEMO", "1")
    monkeypatch.setenv("SHARE_HOST", "192.168.137.1")
    monkeypatch.setenv("PORT", "abc")
    assert public_portal.offline_site_url() is None
    monkeypatch.setenv("PORT", "80")
    assert public_portal.offline_site_url() == "http://192.168.137.1/"


def test_phone_sign_flow_offline(client, login, monkeypatch, tmp_path):
    """筆電用 127.0.0.1 開也一樣：手機簽名 QR code 指到熱點 IP；手機不用登入就能簽，簽完電腦端看到已簽"""
    import applications
    monkeypatch.setattr(applications.deps, "seal_dir", str(tmp_path / "seals"))
    monkeypatch.setenv("SHARE_HOST", "192.168.137.1")
    login("teacher1")
    link = client.post("/api/seals/sign-link", json={}).get_json()
    assert link["url"].startswith("http://192.168.137.1") and "/seal/sign/" in link["url"]
    token = link["url"].rsplit("/", 1)[-1]
    phone = app_module.app.test_client()
    assert phone.get(f"/seal/sign/{token}").status_code == 200
    png = bytes.fromhex("89504e470d0a1a0a0000000d49484452000000010000000108060000001f15c4890000000d49444154789c6360f8cfc0f01f0005000201a5f3b39b0000000049454e44ae426082")
    r = phone.post(f"/seal/sign/{token}", data={"signature": (io.BytesIO(png), "signature.png")}, content_type="multipart/form-data")
    assert r.status_code == 200, r.get_json()
    assert client.get(f"/api/seals/sign-link/{token}/status").get_json()["signed"] is True
    again = phone.post(f"/seal/sign/{token}", data={"signature": (io.BytesIO(png), "signature.png")}, content_type="multipart/form-data")
    assert again.status_code == 410
