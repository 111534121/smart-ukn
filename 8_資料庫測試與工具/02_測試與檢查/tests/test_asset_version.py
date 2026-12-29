"""12/27 改版自動換網址：HTML 裡的 /js、/css 網址自動帶檔案內容雜湊，HTML 不長時間快取"""
import os
import re

import asset_version

PAGE = {"Accept": "text/html"}


def test_login_page_assets_use_content_hash(client):
    res = client.get("/login", headers=PAGE)
    text = res.get_data(as_text=True)
    refs = re.findall(r'(?:src|href)="(/(?:js|css)/[^"?]+)\?v=([0-9a-f]{10})"', text)
    assert refs, "登入頁應該有帶雜湊版本號的 JS／CSS"
    static = client.application.static_folder
    for path, version in refs:
        assert version == asset_version.file_version(static, path)
    assert res.headers["Cache-Control"] == "no-cache" and "Last-Modified" not in res.headers


def test_page_revalidates_with_etag_and_ignores_html_mtime(client):
    first = client.get("/login", headers=PAGE)
    etag = first.headers["ETag"]
    assert client.get("/login", headers={**PAGE, "If-None-Match": etag}).status_code == 304
    # 舊的 Last-Modified 不算數：HTML 檔沒改但 JS 改了，ETag 會不同，要拿到新頁面
    stale = client.get("/login", headers={**PAGE, "If-None-Match": '"old"', "If-Modified-Since": "Wed, 01 Jan 2031 00:00:00 GMT"})
    assert stale.status_code == 200 and stale.get_data()


def test_index_is_not_cached_and_unversioned_scripts_get_hash(client):
    res = client.get("/", headers=PAGE)
    text = res.get_data(as_text=True)
    assert res.headers["Cache-Control"] == "no-store"
    assert re.search(r'/js/reports\.js\?v=[0-9a-f]{10}"', text)          # 原本 HTML 沒寫版本號的也會加
    assert re.search(r'/js/projects\.js\?v=[0-9a-f]{10}"', text)         # 原本手寫的 ?v= 會被換掉


def test_hash_changes_when_file_changes(tmp_path):
    js = tmp_path / "js"
    js.mkdir()
    f = js / "a.js"
    f.write_text("var a = 1;", encoding="utf-8")
    html = '<script src="/js/a.js?v=old"></script><link href="/css/none.css" rel="stylesheet">'
    v1 = asset_version.rewrite_html(str(tmp_path), html)
    f.write_text("var a = 2; // changed", encoding="utf-8")
    os.utime(f, ns=(1, 2))
    v2 = asset_version.rewrite_html(str(tmp_path), html)
    assert v1 != v2 and "?v=old" not in v1
    assert 'href="/css/none.css"' in v1   # 檔案不存在就不動
    assert asset_version.file_version(str(tmp_path), "/../secret.js") is None
