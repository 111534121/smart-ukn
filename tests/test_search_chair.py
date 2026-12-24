"""12/24 智慧搜尋：「科主任是誰」「資管科主任」→ 周建羽（代理主任，分機 280）
依教師名錄職稱找主任／代理主任 (跟申辦流程的科主任關卡同一套判斷)，不寫死人名"""
import pytest

import faculty


def ask(client, q):
    return client.post("/api/assistant/ask", json={"question": q}).get_json()["card"]


@pytest.mark.parametrize("q", ["科主任是誰", "資管科主任", "資管科主任是誰", "資管科的科主任", "主任分機", "資訊管理科主任"])
def test_im_chair_is_chou(client, q):
    card = ask(client, q)
    assert card["first"] == "資管科主任是周建羽（代理主任，分機 280）。", (q, card["first"])
    assert "嚴竹華" not in str(card)
    assert card["contact"]["phone"].endswith("分機 282")  # 下面的聯絡資訊是科辦


def test_other_dept_and_not_chair_questions(client):
    assert ask(client, "護理科主任是誰")["first"].startswith("護理科主任是葉美玉")
    for q in ("學務處主任是誰", "副主任是誰", "學輔中心主任", "主任秘書"):
        assert "周建羽" not in ask(client, q)["first"], q


def test_follows_directory_not_hardcoded(client, monkeypatch):
    # 名錄換人 (有正式科主任) → 回答跟著換
    profiles = [dict(p) for p in faculty.DEMO_PROFILES]
    profiles.append({"id": 999, "name": "某主任", "title": "教授兼科主任", "dept_name": "資訊管理科"})
    monkeypatch.setattr(faculty, "load_profiles", lambda: profiles)
    assert ask(client, "資管科主任是誰")["first"].startswith("資管科主任是某主任")
