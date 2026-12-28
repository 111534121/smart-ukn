"""12/27 省 ngrok 流量：HTML／JS／CSS／JSON gzip 壓縮、靜態檔快取標頭"""
import gzip
import os

import http_compression as compression

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GZ = {"Accept-Encoding": "gzip, deflate, br"}


def test_static_js_gzipped_and_cached_long_when_versioned(client):
    raw = open(os.path.join(ROOT, "static", "js", "campus-features.js"), "rb").read()
    res = client.get("/js/campus-features.js?v=test", headers=GZ)
    assert res.status_code == 200 and res.headers["Content-Encoding"] == "gzip"
    assert "Accept-Encoding" in res.headers["Vary"]
    body = gzip.decompress(res.data)
    assert body == raw and len(res.data) < len(raw) / 3
    assert int(res.headers["Content-Length"]) == len(res.data)
    assert "immutable" in res.headers["Cache-Control"] and "max-age=2592000" in res.headers["Cache-Control"]
    again = client.get("/js/campus-features.js?v=test", headers=GZ)  # 第二次走記憶體快取，內容一樣
    assert again.data == res.data


def test_no_gzip_when_browser_does_not_ask(client):
    res = client.get("/js/campus-features.js?v=test")
    assert "Content-Encoding" not in res.headers
    assert res.data == open(os.path.join(ROOT, "static", "js", "campus-features.js"), "rb").read()


def test_unversioned_and_html_revalidate_images_week(client):
    assert client.get("/js/campus-features.js", headers=GZ).headers["Cache-Control"] == "no-cache"
    assert client.get("/feature-guide.html", headers=GZ).headers["Cache-Control"] == "no-cache"
    assert client.get("/img/icon-512.png").headers["Cache-Control"] == "public, max-age=604800"
    png = client.get("/img/icon-512.png", headers=GZ)
    assert "Content-Encoding" not in png.headers  # 圖片本來就壓縮過


def test_homepage_and_json_gzipped(client):
    home = client.get("/", headers=GZ)
    assert home.status_code == 200 and home.headers["Content-Encoding"] == "gzip"
    assert b"<html" in gzip.decompress(home.data).lower()
    api = client.get("/api/school-calendar", headers=GZ)
    if api.status_code == 200 and len(gzip.decompress(api.data) if api.headers.get("Content-Encoding") else api.data) > 1024:
        assert api.headers["Content-Encoding"] == "gzip"


def test_conditional_request_still_304(client):
    first = client.get("/js/campus-features.js", headers=GZ)
    etag = first.headers.get("ETag")
    assert etag
    again = client.get("/js/campus-features.js", headers={**GZ, "If-None-Match": etag})
    assert again.status_code == 304 and not again.data


def test_small_and_head_not_compressed(client):
    assert "Content-Encoding" not in client.get("/healthz", headers=GZ).headers
    head = client.head("/js/campus-features.js?v=test", headers=GZ)
    assert "Content-Encoding" not in head.headers


def test_cache_control_rules():
    assert compression.cache_control_for("/js/a.js", True).endswith("immutable")
    assert compression.cache_control_for("/css/a.css", True).endswith("immutable")
    assert compression.cache_control_for("/js/a.js", False) == "no-cache"
    assert compression.cache_control_for("/vendor/tailwindcss-3.4.17.js", False) == "public, max-age=604800"
    assert compression.cache_control_for("/img/x.JPG", False) == "public, max-age=604800"
    assert compression.cache_control_for("/feature-guide-data.js", False) == "no-cache"
