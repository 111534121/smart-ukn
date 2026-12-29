"""12/21「專題審查」「實習志願與履歷」分成兩個功能：各自的分頁、表單總覽、通知連結與辦理步驟"""
import importlib.util
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def read(*p):
    with open(os.path.join(ROOT, *p), encoding="utf-8") as f:
        return f.read()


def test_two_tabs_each_with_own_forms_and_body():
    html = read("static", "index.html")
    projects = html[html.index('id="tab-projects"'):html.index('id="tab-internship"')]
    intern = html[html.index('id="tab-internship"'):]
    intern = intern[:intern.index('<div id="tab-', 10)]
    assert "資管科專題審查</h2>" in projects and 'id="imFormsHub" data-group="專題"' in projects and 'id="projectsBody"' in projects
    assert "實習" not in re.sub(r"<!--.*?-->", "", projects.split("</h2>")[0])
    assert "資管科實習志願與履歷</h2>" in intern and 'id="imFormsHubIntern" data-group="實習"' in intern and 'id="internshipBody"' in intern


def test_feature_menu_lists_both():
    shell = read("static", "js", "campus-shell.js")
    assert "key: 'projects', tab: 'tab-projects', name: '專題審查'" in shell
    assert "key: 'internship', tab: 'tab-internship', name: '實習志願與履歷'" in shell
    assert "'projects', 'internship'" in shell  # 選單排序


def test_scripts_paint_internship_in_its_own_tab():
    js = read("static", "js", "projects.js")
    assert "tabLoaders['tab-internship'] = loadProjects" in js
    assert "paint(internRoot(), mine.eligible ? internshipBox(intern)" in js
    staff = js[js.index("function renderStaff"):js.index("function staffTeam")]
    proj, intern = staff.split("const internParts")
    assert "adviseesBox" not in proj and "summaryBox" not in proj and "internshipOverview" not in proj
    assert "adviseesBox" in intern and "summaryBox" in intern and "sitesAdminBox" in intern
    hub = read("static", "js", "im-forms-hub.js")
    assert "c.online.group === group" in hub and "['tab-internship', '實習']" in hub


def test_internship_notices_and_todos_open_the_internship_tab():
    src = read("im_projects", "__init__.py")
    assert '{"tab": "tab-internship"}, f"internship:{sid}"' in src
    assert '"type": "實習志願", "goto": "tab-internship"' in src
    assert "專題審查與實習" not in src
    assert "goto: 'tab-internship'" in read("static", "js", "campus-features.js")


def test_search_points_to_the_right_tab():
    from assistant import site_features
    pages = {row[0]: row[1] for row in site_features.SITE_FEATURES}
    text = read("assistant", "site_features.py")
    assert '("專題審查", "/#projects"' in text and '("實習志願與履歷", "/#internship"' in text
    card = read("assistant", "answer_card.py")
    internship = card[card.index("def _internship("):card.index("\ndef ", card.index("def _internship(") + 10)]
    assert "/#projects" not in internship and "專題審查與實習" not in internship
    assert pages["實習志願與履歷"] == "/#internship" and pages["專題審查"] == "/#projects"


def _migration():
    spec = importlib.util.spec_from_file_location("m0021", os.path.join(ROOT, "db_migrations", "0021_im_projects_internship_split.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def test_migration_splits_the_steps_and_keeps_admin_edits():
    m = _migration()
    old = json.dumps([m.OLD_FIRST, "在系統裡完成：實習志願序 (最多 5 個)", m.OLD_LAST], ensure_ascii=False)
    intern = json.loads(m.new_steps("01.學生實習志願序", old))
    assert intern == ["按「🧑‍💻 到實習系統辦」", "在系統裡完成：實習志願序 (最多 5 個)", "導師線上審核，同意後傳給科助彙整"]
    proj = json.loads(m.new_steps("09.專題指導申請單", old.replace("實習志願序 (最多 5 個)", "送分組名單")))
    assert proj[0] == "按「🧑‍💻 到專題系統辦」" and proj[2] == m.OLD_LAST and len(proj) == 3
    assert m.new_steps("x", json.dumps(["後台改過的步驟"], ensure_ascii=False)) is None
    assert m.new_steps("x", m.new_steps("01.學生實習志願序", old)) is None  # 重跑不會再變
    assert m.new_steps("x", "壞掉") is None

    rows = [(301, "01.學生實習志願序", old), (309, "09.專題指導申請單", old), (310, "10.後台改過", "[\"自己寫的\"]")]
    done = {}

    class Cur:
        rowcount = 0
        def execute(self, sql, args=()):
            if sql.startswith("UPDATE"):
                done[args[1]] = json.loads(args[0])
        def fetchall(self):
            return rows

    class Conn:
        def cursor(self):
            return Cur()
        def commit(self):
            pass
        def rollback(self):
            pass
    m.run(Conn())
    assert set(done) == {301, 309} and done[301][0].endswith("到實習系統辦」") and done[309][0].endswith("到專題系統辦」")
