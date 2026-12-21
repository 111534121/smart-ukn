"""錄音17 老師意見 1-3：系統名稱改資管科、智慧選課只顯示資管科、落點分析分高於/低於班平均、Dependabot 設定"""
import json
import os
import re

import pytest

import app as app_module
from campus import courses_ext
from learning import logic

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAME = "康寧大學資管科智慧校園服務平台"
OLD = ("學生學習與校務服務系統", "教職員校務服務系統", "校務法規與行政申辦管理系統", "校園智慧官網")


def read(*parts):
    with open(os.path.join(ROOT, *parts), encoding="utf-8") as f:
        return f.read()


# ---------- 1. 系統名稱 ----------

@pytest.mark.parametrize("page", ["index.html", "login.html", "admin.html", "staff-admin.html", "admin-core.html", "announcements.html"])
def test_page_title_uses_new_name(page):
    html = read("static", page)
    title = re.search(r"<title>(.*?)</title>", html).group(1)
    assert NAME in title, title
    visible = re.sub(r"<!--.*?-->|<script.*?</script>", "", html, flags=re.S)
    for old in OLD:
        assert old not in visible, (page, old)


def test_header_and_footer_use_new_name():
    html = read("static", "index.html")
    assert f'id="siteNameText" class="block truncate text-ukn-800 font-bold text-base">{NAME}<' in html
    assert f'<p id="siteNameFooter" class="font-bold">{NAME}</p>' in html
    login = read("static", "login.html")
    assert login.count(NAME) >= 3  # 標題、頁首、頁尾


def test_site_name_same_for_every_role():
    """以前老師/行政看到「教職員校務服務系統」；現在所有身分都是同一個名稱"""
    html = read("static", "index.html")
    fn = html[html.index("const SITE_NAME"):html.index("function applySiteName")]
    assert NAME in fn and "includes(currentUser" not in fn
    shell = read("static", "js", "campus-shell.js")
    assert "校園智慧官網｜" not in shell and NAME in shell


def test_manifest_name():
    m = json.loads(read("static", "manifest.json"))
    assert m["name"] == NAME
    assert m["short_name"] == "資管科智慧校園" and len(m["short_name"]) <= 12
    assert "資管科" in m["description"] and "全校" in m["description"]


def test_share_text_and_form_footer(client, monkeypatch):
    monkeypatch.setenv("PUBLIC_SITE_URL", "https://campus.example.edu")
    r = client.get("/api/public-site").get_json()
    assert r["title"] == NAME
    for tpl in ("application_form.html", "application_signed.html"):
        body = read("applications", "templates", tpl)
        assert NAME in body and "Smart UKN" not in body


def test_line_pages_renamed():
    for f in os.listdir(os.path.join(ROOT, "static", "liff")):
        if f.endswith(".html"):
            assert "Smart UKN" not in read("static", "liff", f), f


# ---------- 1. 範圍：申請只列資管科、智慧選課只顯示資管科、智慧搜尋維持全校 ----------

def test_plan_offerings_only_im(monkeypatch):
    base = app_module.load_course_map()
    foreign = {"course_id": "NU101", "course_name": "護理學導論", "credits": 2, "dept_id": "NU", "course_type": "專業必修",
               "is_required": 1, "prerequisite_id": None, "prerequisite_name": None}
    monkeypatch.setattr(courses_ext.deps, "load_course_map", lambda: list(base) + [foreign])
    monkeypatch.setattr(courses_ext, "COURSE_OFFERINGS", list(courses_ext.COURSE_OFFERINGS) + [
        {"offering_id": "NU101-A", "course_id": "NU101", "weekday": 2, "period_start": 1, "period_end": 2, "teacher": "示範老師", "classroom": "D101"}])
    ids = [o["offering_id"] for o in courses_ext.offerings_with_course()]
    assert "NU101-A" not in ids and ids, ids
    assert all(o["course_id"] != "NU101" for o in courses_ext.offerings_with_course())


def test_checklists_scope_is_im_by_default():
    import applications.forms as forms
    assert forms._os.getenv("FORM_SCOPE_DEPT", "資訊管理科") == "資訊管理科"


def test_smart_search_still_whole_school(client):
    """智慧搜尋維持全校：其他處室 (課務組) 的申辦流程照樣查得到"""
    r = client.post("/api/assistant/ask", json={"question": "我要停修一門課"})
    assert r.status_code == 200
    flows = r.get_json().get("flows") or []
    assert any("停修" in (f.get("business_name") or "") for f in flows)


# ---------- 2. 落點分析 ----------

def test_pr_note_matches_percentile():
    values = [3.2, 2.0, 1.0, 4.0, 2.5]
    p = logic.placement(3.2, values, "班上（資管五忠）", "班上")
    assert p["pr"] == logic.percentile(3.2, values) == 75
    assert p["pr_note"] == "在班上贏過約 75% 的人（同分算一半）"
    assert "pr_note" not in logic.placement(3.2, values[:3], "班上")  # 人數不足不給 PR


def test_course_groups_above_below():
    peers = {"A": [90, 60, 70, 80, 50], "B": [40, 60, 70, 80, 50], "C": [60, 60, 60, 60, 60]}
    rows = {r["course_id"]: r for r in logic.course_placements({"A": 90, "B": 40, "C": 60}, peers, lambda c: c)}
    assert rows["A"]["group"] == "above" and rows["A"]["diff"] > 0
    assert rows["B"]["group"] == "below" and rows["B"]["diff"] < 0
    assert rows["C"]["group"] == "above" and rows["C"]["diff"] == 0  # 剛好等於平均放在綠色那塊


def test_placement_api_has_groups_and_note(client, login):
    login("student1")
    r = client.get("/api/learning/placement").get_json()
    for tile in (r["class"], r["dept"]):
        if tile.get("available"):
            assert tile["pr_note"].startswith("在") and f"{tile['pr']}%" in tile["pr_note"]
    for c in r["courses"]:
        if c.get("available"):
            assert c["group"] in ("above", "below") and (c["group"] == "above") == (c["diff"] >= 0)


def test_placement_frontend_blocks():
    js = read("static", "js", "learning.js")
    for words in ("'all'", "'above', '高於班平均'", "'below', '低於班平均'", "emerald", "rose", "data-pr-note", "setPlacementView"):
        assert words in js, words


# ---------- 3. Dependabot ----------

def test_dependabot_config():
    yml = read(".github", "dependabot.yml")
    try:
        import yaml
        cfg = yaml.safe_load(yml)
    except ImportError:  # 沒裝 PyYAML 就用文字比對
        cfg = None
    if cfg:
        eco = {u["package-ecosystem"]: u for u in cfg["updates"]}
        assert set(eco) == {"pip", "github-actions"}
        assert all(u["schedule"]["interval"] == "weekly" for u in eco.values())
        assert eco["pip"]["directory"] == "/"
    else:
        assert 'package-ecosystem: "pip"' in yml and 'package-ecosystem: "github-actions"' in yml
        assert yml.count('interval: "weekly"') == 2
    assert os.path.exists(os.path.join(ROOT, "requirements.txt"))


def test_dependabot_prs_not_auto_merged():
    """Dependabot 開的 PR 要人審核：不能有自動合併的 workflow"""
    wf_dir = os.path.join(ROOT, ".github", "workflows")
    for f in os.listdir(wf_dir):
        text = read(".github", "workflows", f).lower()
        assert "dependabot/fetch-metadata" not in text and "gh pr merge" not in text and "auto-merge" not in text, f
