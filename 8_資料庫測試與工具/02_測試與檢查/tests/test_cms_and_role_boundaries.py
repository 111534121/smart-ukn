# -*- coding: utf-8 -*-
"""驗證：
1. 資料庫結構正規化與完整性檢查（唯讀，不修改既有資料）。
2. 行政人員可直接於後台新增／編輯／刪除學校公告與獎助學金項目，學生端即時同步，不需改程式碼。
3. 系統管理員與行政人員權限與功能選單明確分離，不互相越權或重疊日常處室編修。
"""
import copy
import pathlib
import re
import sqlite3
from datetime import date, timedelta

import pytest

import admin_db
import app as app_module
from dashboard import demo_data as demo_dash


@pytest.fixture(autouse=True)
def isolate_demo_lists(monkeypatch):
    monkeypatch.setattr(demo_dash, "DEMO_ANNOUNCEMENTS", copy.deepcopy(demo_dash.DEMO_ANNOUNCEMENTS))
    monkeypatch.setattr(app_module, "DEMO_SCHOLARSHIPS", copy.deepcopy(app_module.DEMO_SCHOLARSHIPS))
    # 同步更新 DEMO_DASHBOARD_SOURCE 指向的清單
    monkeypatch.setattr(app_module.DEMO_DASHBOARD_SOURCE, "_announcements", demo_dash.DEMO_ANNOUNCEMENTS)


def test_smart_ukn_sql_schema_normalization_readonly():
    """唯讀檢查 smart_ukn.sql：所有資料表皆有主鍵、統一 InnoDB 與 utf8mb4、無亂碼字元"""
    sql = pathlib.Path("smart_ukn.sql").read_text(encoding="utf-8")
    assert "\ufffd" not in sql
    tables = re.findall(r"CREATE TABLE (?:IF NOT EXISTS )?`([^`]+)` \((.*?)\) ENGINE=", sql, re.S)
    assert len(tables) >= 60
    pks = set(re.findall(r"ALTER TABLE `([^`]+)`[\s\S]*?ADD PRIMARY KEY", sql))
    missing_pk = [name for name, body in tables if "PRIMARY KEY" not in body and name not in pks]
    assert missing_pk == [], f"缺少 PRIMARY KEY 的資料表：{missing_pk}"
    assert set(re.findall(r"ENGINE=(\w+)", sql)) == {"InnoDB"}
    assert set(re.findall(r"DEFAULT CHARSET=(\w+)", sql)) == {"utf8mb4"}


def test_sqlite_integrity_and_normalization_readonly():
    """唯讀檢查本機 SQLite 完整性與外鍵一致性，不修改任何資料"""
    con = sqlite3.connect(f"file:{admin_db.SQLITE_DB_PATH}?mode=ro", uri=True)
    try:
        assert [r[0] for r in con.execute("PRAGMA integrity_check")] == ["ok"]
        assert con.execute("PRAGMA foreign_key_check").fetchall() == []
        # 確認沒有重複帳號
        dups = con.execute("SELECT username FROM users GROUP BY username HAVING COUNT(*) > 1").fetchall()
        assert dups == []
    finally:
        con.close()


def test_staff_crud_announcements_syncs_to_students_and_blocks_sysadmin(client, login):
    # 系統管理員、老師、學生不可編修日常處室公告
    for user, pw in (("admin", "123456"), ("teacher1", None), ("student1", None)):
        login(user, pw) if pw else login(user)
        assert client.post("/api/admin/announcements", json={"title": "越權測試", "office": "教務處"}).status_code == 403

    # 行政人員可新增、編輯、刪除公告
    login("staff1")
    today = date.today().isoformat()
    r = client.post("/api/admin/announcements", json={
        "title": "115-2 線上選課新公告",
        "office": "教務處課務組",
        "publish_date": today,
        "content": "請於期限內完成選課確認。",
        "url": "https://www.ukn.edu.tw/",
    })
    assert r.status_code == 201, r.get_json()
    ann_id = r.get_json()["data"]["id"]

    # 學生端即時看到新公告
    login("student1")
    items = client.get("/api/campus/announcements").get_json()["data"]
    assert any(a["id"] == ann_id and a["title"] == "115-2 線上選課新公告" for a in items)

    # 行政人員修改並刪除
    login("staff1")
    assert client.put(f"/api/admin/announcements/{ann_id}", json={"title": "115-2 線上選課新公告（更新）"}).status_code == 200
    assert client.delete(f"/api/admin/announcements/{ann_id}").status_code == 200

    login("student1")
    items_after = client.get("/api/campus/announcements").get_json()["data"]
    assert all(a["id"] != ann_id for a in items_after)


def test_staff_crud_scholarships_syncs_to_students_and_blocks_sysadmin(client, login):
    deadline = (date.today() + timedelta(days=30)).isoformat()
    # 系統管理員、老師、學生不可編修日常獎助學金項目
    for user, pw in (("admin", "123456"), ("teacher1", None), ("student1", None)):
        login(user, pw) if pw else login(user)
        assert client.post("/api/admin/scholarships", json={"name": "越權測試", "deadline": deadline}).status_code == 403

    # 行政人員新增獎助學金
    login("staff1")
    r = client.post("/api/admin/scholarships", json={
        "name": "115 學年度資管優秀獎學金",
        "provider": "校內",
        "amount": 6000,
        "deadline": deadline,
        "departments": "CS",
        "description": "動態新增測試項目",
    })
    assert r.status_code == 201, r.get_json()
    sch_id = r.get_json()["data"]["id"]

    # 學生端獎助學金比對即時出現
    login("student1")
    match_json = client.get("/api/scholarships/match").get_json()
    matched = match_json["eligible"] + match_json["partial"] + match_json["ineligible"]
    assert any(s["id"] == sch_id and s["name"] == "115 學年度資管優秀獎學金" for s in matched)

    # 行政人員更新與刪除
    login("staff1")
    assert client.put(f"/api/admin/scholarships/{sch_id}", json={"amount": 8000}).status_code == 200
    assert client.delete(f"/api/admin/scholarships/{sch_id}").status_code == 200

    login("student1")
    match_after = client.get("/api/scholarships/match").get_json()
    matched_after = match_after["eligible"] + match_after["partial"] + match_after["ineligible"]
    assert all(s["id"] != sch_id for s in matched_after)


def test_sysadmin_and_staff_feature_menus_have_clean_role_boundaries():
    """驗證 SYSADMIN_FEATURES 不再混入行政人員日常業務編修項目"""
    js = pathlib.Path("static/js/admin-core.js").read_text(encoding="utf-8")
    sys_block = re.search(r"const SYSADMIN_FEATURES = \[(.*?)\];", js, re.S).group(1)
    staff_block = re.search(r"const STAFF_FEATURES = \[(.*?)\];", js, re.S).group(1)
    sys_keys = set(re.findall(r"key:\s*'([^']+)'", sys_block))
    staff_keys = set(re.findall(r"key:\s*'([^']+)'", staff_block))

    # 行政人員專屬日常內容維護與簽核項目，不應出現在系統管理員選單
    staff_only = {"approvals", "announcements", "scholarships", "rules", "categories", "synonyms",
                  "unmatched", "checklists", "deadlines", "calendar", "coursemap", "gradreqs",
                  "links", "internship", "comms", "reports", "anniversary", "conduct", "attendance", "scholarwarn"}
    assert staff_only <= staff_keys
    assert sys_keys.isdisjoint(staff_only), f"系統管理員選單不應重疊行政人員項目：{sorted(sys_keys & staff_only)}"

    # 系統管理員專屬治理項目，不應出現在行政人員選單
    sys_only = {"users", "departments", "audit", "selfcheck", "meetings", "searchlogs", "credits", "attendance_audit", "records"}
    assert sys_only <= sys_keys
    assert staff_keys.isdisjoint(sys_only), f"行政人員選單不應包含系統管理員項目：{sorted(staff_keys & sys_only)}"
