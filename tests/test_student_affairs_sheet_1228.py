"""12/28：試算表學務處分頁 3 項更新 (db_migrations/0056)：離線備用資料也要是新連結"""
import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("m0056", ROOT / "db_migrations" / "0056_student_affairs_sheet_1228.py")
m0056 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m0056)


def _offline_items():
    data = json.loads((ROOT / "campus" / "offline_data.json").read_text(encoding="utf-8"))
    return {r["business_name"]: r for r in data["checklist_items"]}


def test_offline_data_has_new_cadre_docx_links():
    items = _offline_items()
    for name, old, new in m0056.LINK_UPDATES:
        assert items[name]["form_download_url"] == new and new.endswith(".docx")
    text = (ROOT / "campus" / "offline_data.json").read_text(encoding="utf-8")
    assert not any(old in text for _, old, _ in m0056.LINK_UPDATES), "舊版 PDF 連結不能留在離線資料"


def test_new_club_plan_item_present():
    item = _offline_items()["社團活動計畫書、成果報告"]
    assert item["category_name"] == "學務處 課外活動組"
    assert item["form_download_url"] == m0056.NEW_ITEMS[0]["form_download_url"]
    assert "12/28" not in item["required_docs"]  # 試算表裡的內部備註不給學生看
