# -*- coding: utf-8 -*-
"""驗證全部使用者（學生、家長、老師、訪客、行政人員、系統管理員、資管科助）的「全部功能」頁面美化、即時關鍵字篩選、分類切換與常用釘選。"""
import os
import subprocess
from pathlib import Path

import pytest

from js_runtime import find_node

ROOT = Path(__file__).resolve().parent.parent


def read(*parts):
    return (ROOT.joinpath(*parts)).read_text(encoding="utf-8")


def test_all_pages_have_upgraded_allservices_controls():
    for page in ("index.html", "admin.html", "staff-admin.html"):
        html = read("static", page)
        assert 'id="allServicesSearch"' in html, page
        assert 'id="allServicesFilterBar"' in html, page
        assert 'id="allServicesPinnedBar"' in html, page
        assert 'id="allServicesGrid"' in html, page
        assert 'id="allServicesTotalBadge"' in html, page

    im_html = read("static", "im-office.html")
    assert "showOfficeAllServices()" in im_html
    assert "OFFICE_CATALOG" in im_html
    assert 'id="officeAllSearch"' in im_html


def test_sw_app_shell_matches_index_campus_shell_version():
    index_html = read("static", "index.html")
    sw_js = read("static", "sw.js")
    # 版本號會跟著改 (12/27 起是 20261227-a)，只要求兩邊一致
    import re
    version = re.search(r"/js/campus-shell\.js\?v=[\w-]+", index_html).group(0)
    assert version in sw_js


def test_frontend_and_admin_allservices_js_rendering_and_filtering():
    node = find_node()
    if not node:
        pytest.skip("無 Node/Electron 執行環境")

    script = r"""
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');

function makeDom() {
  const els = {};
  const mk = (id) => ({
    id, innerHTML: '', textContent: '', value: '',
    classList: {
      _s: new Set(),
      add(c) { this._s.add(c); },
      remove(c) { this._s.delete(c); },
      toggle(c, on) { if (on === undefined) { this._s.has(c) ? this._s.delete(c) : this._s.add(c); } else if (on) this._s.add(c); else this._s.delete(c); },
      contains(c) { return this._s.has(c); }
    },
    setAttribute() {}, getAttribute() { return ''; }, prepend() {}, appendChild() {},
    querySelectorAll() { return []; }, querySelector() { return null; },
    addEventListener() {}, removeEventListener() {}
  });
  return {
    els,
    mk,
    get(id) { return els[id] || (els[id] = mk(id)); }
  };
}

// 1. 測試前台 campus-shell.js (學生 / 老師 / 訪客)
for (const role of ['學生', '老師', '家長', '訪客', '住宿管理員']) {
  const dom = makeDom();
  const ctx = vm.createContext({
    console, Set, Map, URLSearchParams,
    window: { addEventListener() {}, scrollTo() {} },
    location: { search: '', pathname: '/', hash: '' },
    history: { replaceState() {} },
    localStorage: { getItem: () => null, setItem() {} },
    currentUser: { role: role === '住宿管理員' ? '行政人員' : role, can_manage_dorm: role === '住宿管理員', full_name: '測試帳號', username: 'u1' },
    escapeHtml: s => String(s ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c])),
    isStudentLoggedIn: () => role === '學生',
    homeAsk: () => {},
    setupHoverMenu: () => ({ destroy() {} }),
    document: {
      createElement: tag => dom.mk(tag),
      getElementById: id => dom.get(id),
      querySelector: () => null,
      querySelectorAll: () => [],
      addEventListener() {},
      body: { style: {} }
    },
    fetch: async () => ({ ok: true, json: async () => ({ data: { pinned: ['course-plan', 'calendar'] } }) }),
    setTimeout: () => 0, clearTimeout() {}
  });
  vm.runInContext(fs.readFileSync('static/js/campus-shell.js', 'utf8'), ctx);
  ctx.applyStaffView();
  vm.runInContext("pinnedKeys = FEATURES.slice(0, 2).map(f => f.key);", ctx);
  ctx.renderAllServices();

  const grid = dom.get('allServicesGrid').innerHTML;
  const filterBar = dom.get('allServicesFilterBar').innerHTML;
  const pinnedBar = dom.get('allServicesPinnedBar').innerHTML;
  assert.ok(grid.includes('<section'), role + ' 應渲染分類卡片');
  assert.ok(filterBar.includes('常用功能'), role + ' 應有分類篩選按鈕');
  if (role === '訪客') {
    // 12/27：訪客沒有帳號可存常用功能，改顯示「登入後可釘選」，不顯示已釘選幾項與 ☆
    assert.ok(pinnedBar.includes('常用功能') && pinnedBar.includes('登入後可釘選'), '訪客 應顯示登入後可釘選');
    assert.ok(!pinnedBar.includes('已釘選') && !grid.includes('togglePin'), '訪客 不應顯示已釘選與 ☆');
  } else {
    assert.ok(pinnedBar.includes('我的常用功能'), role + ' 應有我的常用功能快速列');
  }

  if (role === '學生') {
    // 實習志願與履歷應歸在「專題與成果」而非「其他」，且顯示圖示與說明文字
    assert.ok(grid.includes('實習志願與履歷') && grid.includes('資管科實習志願序'));
    assert.ok(grid.includes('Moodle 數位學習'));
    // 口語關鍵字搜尋：「學貸」應找到「就學貸款線上申請」
    ctx.filterAllServices('學貸');
    assert.ok(dom.get('allServicesGrid').innerHTML.includes('就學貸款線上申請'));
    assert.ok(!dom.get('allServicesGrid').innerHTML.includes('天氣與交通'));
    // 查無結果時提供智慧搜尋引導與清除篩選按鈕
    ctx.filterAllServices('不存在的神奇功能xyz');
    assert.ok(dom.get('allServicesGrid').innerHTML.includes('清除篩選條件'));
    ctx.clearAllServicesFilter();
    assert.ok(dom.get('allServicesGrid').innerHTML.includes('天氣與交通'));
  }
}

// 2. 測試後台 admin-core.js (系統管理員 / 行政人員)
for (const mode of ['sysadmin', 'staff']) {
  const dom = makeDom();
  const ctx = vm.createContext({
    console, Set, Map, URLSearchParams,
    window: { ADMIN_PAGE_MODE: mode, location: { pathname: mode === 'staff' ? '/staff-admin' : '/admin', href: '' }, addEventListener() {} },
    location: { pathname: mode === 'staff' ? '/staff-admin' : '/admin', href: '' },
    localStorage: { getItem: () => null, setItem() {} },
    setupHoverMenu: () => ({ destroy() {} }),
    document: {
      body: { dataset: { adminMode: mode }, style: {} },
      getElementById: id => dom.get(id),
      querySelector: () => null,
      querySelectorAll: () => [],
      addEventListener() {}
    },
    fetch: async () => ({ ok: true, json: async () => ({}) }),
    setTimeout: () => 0, clearTimeout() {}
  });
  vm.runInContext(fs.readFileSync('static/js/admin-core.js', 'utf8'), ctx);
  ctx.loadAdminPinned();

  const grid = dom.get('allServicesGrid').innerHTML;
  assert.ok(grid.includes('<section'), mode + ' 應渲染後台全部功能分類區塊');
  if (mode === 'staff') {
    assert.ok(grid.includes('審核簽核中心') && grid.includes('蓋章、獎助學金'));
    ctx.filterAdminAllServices('置物櫃');
    assert.ok(dom.get('allServicesGrid').innerHTML.includes('空間與置物櫃'));
    assert.ok(!dom.get('allServicesGrid').innerHTML.includes('校慶跑馬燈'));
    ctx.setAdminAllServicesGroup('favs');
    ctx.clearAdminAllServicesFilter();
    assert.ok(dom.get('allServicesGrid').innerHTML.includes('校慶跑馬燈'));
  } else {
    assert.ok(grid.includes('帳號與權限管理') && grid.includes('系統治理'));
    ctx.filterAdminAllServices('稽核');
    assert.ok(dom.get('allServicesGrid').innerHTML.includes('操作紀錄（稽核日誌）'));
  }
}
console.log('allservices ui ok');
"""
    env = dict(os.environ, ELECTRON_RUN_AS_NODE="1")
    proc = subprocess.run([node, "-e", script], cwd=str(ROOT), env=env, capture_output=True, text=True, encoding="utf-8")
    assert proc.returncode == 0, (proc.stdout or "") + "\n" + (proc.stderr or "")
    assert "allservices ui ok" in proc.stdout
