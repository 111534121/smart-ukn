"""沒有 MySQL 時 (Render、離線展示) 的校規與表單資料、展示當天叫醒網站"""
import json
import os
import re
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))

import export_offline_data  # noqa: E402
from campus import offline_data  # noqa: E402

DATA = offline_data.load()


# 12/22、12/29 展示的 5 題：測試環境就是沒有 MySQL 的模式
@pytest.mark.parametrize("user", [None, "S112001"])
@pytest.mark.parametrize("q,expected", [
    ("獎學金", "項"), ("請假可以事後補嗎", "5 日內"), ("實習志願送出後可以改嗎", "導師審核前"),
    ("學生證掉了怎麼辦", "註冊組"), ("兵役緩徵怎麼辦", "兵役業務作業程序")])
def test_demo_questions_are_answered_without_mysql(client, user, q, expected):
    if user:
        client.post("/api/auth/login", json={"username": user, "password": "123456"})
    card = client.post("/api/assistant/ask", json={"question": q}).get_json()["card"]
    assert expected in card["first"] and card["contact"]["office"]


def test_snapshot_is_up_to_date_with_migrations():
    assert DATA["migrations"] == export_offline_data.related_migrations(), "改過校規或表單的更新檔後，請執行 python tools/export_offline_data.py"
    with open(os.path.join(ROOT, "db_migrations/data/0018_link_replacements.json"), encoding="utf-8") as f:
        old = [x["_old"] for x in json.load(f)["links"]]
    text = json.dumps(DATA, ensure_ascii=False)
    assert not [u for u in old if u in text]


def test_snapshot_has_only_public_tables():
    assert set(DATA) == {"_comment", "migrations", *export_offline_data.TABLES}
    text = re.sub(r"https?://\S+", "", json.dumps(DATA, ensure_ascii=False))  # 網址裡的檔名也是 9 位數
    assert not re.findall(r"(?<!\d)11[0-9]5341\d\d(?!\d)|(?<![A-Z])[A-Z][12]\d{8}(?!\d)", text)


def test_extend_keeps_demo_rows_and_gives_unique_ids():
    import app as app_module
    out = offline_data.extend([{"id": 1, "n": "甲"}], [{"id": 1, "n": "乙"}, {"id": 2, "n": "甲"}, {"id": 3, "n": "丙"}], "id", lambda r: r["n"])
    assert [(r["id"], r["n"]) for r in out] == [(1, "甲"), (4, "乙"), (3, "丙")]
    for rows, key in ((app_module.DEMO_CHECKLISTS, "item_id"), (app_module.DEMO_KNOWLEDGE_BASE, "id"), (app_module.DEMO_SYNONYMS, "synonym_id")):
        ids = [r[key] for r in rows]
        assert len(ids) == len(set(ids))
    assert len(app_module.DEMO_CHECKLISTS) > 450 and len(app_module.DEMO_KNOWLEDGE_BASE) > 600


def test_broken_snapshot_does_not_stop_the_site(tmp_path):
    bad = tmp_path / "x.json"
    bad.write_text("{壞掉", encoding="utf-8")
    assert offline_data.load(str(bad)) == {} and offline_data.load(str(tmp_path / "none.json")) == {}


def test_keep_awake_only_runs_by_hand():
    yaml = pytest.importorskip("yaml")
    with open(os.path.join(ROOT, ".github", "workflows", "keep-awake.yml"), encoding="utf-8") as f:
        data = yaml.safe_load(f)
    assert list(data[True]) == ["workflow_dispatch"]  # YAML 把 on 讀成 True；不能有排程
    job = data["jobs"]["ping"]
    assert job["timeout-minutes"] < 360 and "sleep 600" in job["steps"][0]["run"]
    # 12/27：A、B 兩台都叫醒，沒回應的寫出是哪一台；只打 Render，不打 ngrok 公開網址 (流量留給展示)
    sites = job["steps"][0]["env"]["SITES"]
    assert "A https://smart-ukn-1210.onrender.com" in sites and "B https://smart-ukn-b.onrender.com" in sites
    assert "$site/healthz" in job["steps"][0]["run"] and "::warning::$name 台" in job["steps"][0]["run"]
    assert "ngrok" not in sites
