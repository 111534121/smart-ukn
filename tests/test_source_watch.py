"""學校法規與表單頁每週自動檢查：第一次建立基準不提醒，之後有新增／移除的檔案才列給管理員確認"""
from campus import source_watch
from campus.common import store

PAGE = {"url": "https://example.ukn.edu.tw/p/412-1000-1.php", "sheet": "測試", "unit": "教務處"}
V1 = '<a href="/p/405-1000-1.php">停修申請表</a><a href="/p/412-1000-9.php">選單</a><a href="/files/a.pdf">請假規則</a>'
V2 = '<a href="/p/405-1000-1.php">停修申請表</a><a href="/p/405-1000-2.php">新的抵免申請表</a>'


def test_only_content_links_are_tracked():
    links = source_watch.extract_links(V1, PAGE["url"])
    assert set(links.values()) == {"停修申請表", "請假規則"}  # 412 選單頁不算


def test_baseline_then_changes_need_admin_confirmation(client, login):
    store.data.pop("source_watch", None)
    assert source_watch.run_check(lambda u: V1, [PAGE]) == 0          # 第一次：只建立基準
    assert source_watch.run_check(lambda u: V2, [PAGE]) == 2          # 新增 1、移除 1
    assert source_watch.run_check(lambda u: V2, [PAGE]) == 0          # 沒再變就不重複提醒

    login("admin")
    data = client.get("/api/admin/source-watch").get_json()
    kinds = {(c["kind"], c["text"]) for c in data["data"]}
    assert kinds == {("新增", "新的抵免申請表"), ("移除", "請假規則")}
    cid = data["data"][0]["id"]
    assert client.put(f"/api/admin/source-watch/{cid}", json={"status": "亂寫"}).status_code == 400
    assert client.put(f"/api/admin/source-watch/{cid}", json={"status": "已處理"}).status_code == 200
    assert client.get("/api/admin/source-watch").get_json()["pending_count"] == 1


def test_unreachable_page_is_not_treated_as_all_removed():
    store.data.pop("source_watch", None)
    source_watch.run_check(lambda u: V1, [PAGE])
    def down(u):
        raise OSError("timeout")
    assert source_watch.run_check(down, [PAGE]) == 0
    assert source_watch.state()["errors"][PAGE["url"]]


def test_students_cannot_see(client, login):
    login("student1")
    assert client.get("/api/admin/source-watch").status_code == 403


def test_extract_links_keeps_first_label_for_same_url():
    """12/21 學校網頁的「English」語言切換連結跟頁面自己同網址，不能把選單上的「校友證件請領」蓋成 English"""
    from campus.source_watch import extract_links
    base = "https://daa.ukn.edu.tw/p/405-1021-1342,c533-1.php"
    html = f'<a href="{base}">校友證件請領</a> <a href="{base}">English</a>'
    links = extract_links(html, base)
    assert links[base] == "校友證件請領"
