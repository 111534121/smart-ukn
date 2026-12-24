"""全校報修 (12/24)：沿用「設備報修申請（事務組）」同一張表、同一個流程，地點用大樓／樓層／教室組成「設備位置」，總務處事務組受理"""
import re
from pathlib import Path

BASE = '/api/campus/admin-cases'
KIND = '設備報修申請（事務組）'
ROOT = Path(__file__).resolve().parents[1]


def test_student_reports_classroom_repair_to_general_affairs(client, login):
    login('student1')
    spec = client.get(BASE + '/config').get_json()['workflows'][KIND]
    assert spec['office'] == '總務處／事務組' and '設備位置' in spec['fields']
    answers = {f: '投影機不亮' for f in spec['fields']}
    answers['設備位置'] = '第一教學大樓（C） 3F C3080｜教室'
    res = client.post(BASE, json={'kind': KIND, 'title': 'C3080 投影機不亮', 'detail': '上課時投影機打不開', 'answers': answers})
    assert res.status_code == 200, res.get_json()
    data = res.get_json()['data']
    assert data['office'] == '總務處／事務組' and data['answers']['設備位置'].startswith('第一教學大樓（C） 3F C3080')
    assert [s['name'] for s in data['workflow']] == ['報修受理與派工', '修繕與驗收']


def test_location_picker_uses_campus_map_and_deep_link():
    js = (ROOT / 'static/js/admin-workbench.js').read_text(encoding='utf-8')
    assert "const WHERE_FIELD = '設備位置'" in js and "/api/campus/map" in js and "'/?map='" in js
    shell = (ROOT / 'static/js/campus-shell.js').read_text(encoding='utf-8')
    assert "get('map')" in shell and 'findOnMap(target' in shell
    html = (ROOT / 'static/index.html').read_text(encoding='utf-8')
    assert re.search(r'/admin-workbench\?kind=%E8%A8%AD%E5%82%99%E5%A0%B1%E4%BF%AE', html) and '校園報修' in html
