// Run with: node tests/test_site_prefs.js
// 12/18：黑暗模式、介面語言 (static/js/site-prefs.js + i18n-dict.js)
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

const storage = {};
const root = { dataset: {}, lang: 'zh-Hant' };   // 頁面寫死的中文
const events = [];
const ctx = vm.createContext({
    console,
    localStorage: { getItem: k => (k in storage ? storage[k] : null), setItem: (k, v) => { storage[k] = String(v); } },
    window: { addEventListener() {}, dispatchEvent: e => events.push(e), matchMedia: () => ({ matches: false, addEventListener() {} }) },
    CustomEvent: class { constructor(type, init) { this.type = type; this.detail = init && init.detail; } },
    document: { documentElement: root, readyState: 'loading', addEventListener() {}, querySelector: () => null, querySelectorAll: () => [], getElementById: () => null, body: null, title: '' },
    NodeFilter: { SHOW_TEXT: 4, SHOW_ELEMENT: 1, FILTER_ACCEPT: 1, FILTER_REJECT: 2 },
});
ctx.window.localStorage = ctx.localStorage;
vm.runInContext(fs.readFileSync(path.join(__dirname, '../static/js/i18n-dict.js'), 'utf8').replace('window.UKN_I18N', 'globalThis.UKN_I18N'), ctx);
ctx.window.UKN_I18N = ctx.UKN_I18N;
vm.runInContext(fs.readFileSync(path.join(__dirname, '../static/js/site-prefs.js'), 'utf8'), ctx);
const P = ctx.window.UKNPrefs;

// 1. 預設：淺色、中文 (系統不是深色)
assert.equal(root.dataset.theme, 'light');
assert.equal(P.lang, 'zh');
assert.equal(root.lang, 'zh-Hant');
assert.equal(root.dataset.lang, 'zh');
assert.equal(P.translate('全部功能'), null, '中文模式不換字');

// 2. 切深色會記住；再按一次回淺色
P.toggleTheme();
assert.equal(root.dataset.theme, 'dark');
assert.equal(storage['ukn-theme'], 'dark');
P.toggleTheme();
assert.equal(root.dataset.theme, 'light');

// 3. 切英文：字典完全符合才換，前後圖示、▾ 保留，全形冒號換半形
P.setLang('en');
assert.equal(storage['ukn-lang'], 'en');
assert.equal(root.lang, 'zh-Hant');   // 12/22：切語言也不改，瀏覽器才會跳翻譯提示
assert.equal(root.dataset.lang, 'en');
assert.equal(events.at(-1).detail.lang, 'en');
assert.equal(P.translate('全部功能'), 'All services');
assert.equal(P.translate('📣 證照學分抵免提醒'), null, '字典沒有的整句不換');
assert.equal(P.translate('互動服務 ▾'), 'Communication ▾');
assert.equal(P.translate('字級：'), 'Text size: ');
assert.equal(P.translate('🔗 連結 Moodle'), '🔗 Link Moodle');
// 網站名稱、校名在長句裡也換
assert.equal(P.translate('帳號登入｜康寧大學資管科智慧校園服務平台'), '帳號登入｜UKN IM Smart Campus Service Platform');
// 學生資料 (姓名、課名) 不在字典，不會被亂換
assert.equal(P.translate('王小明'), null);
assert.equal(P.translate('資料庫管理實務(SQL)'), null);
assert.equal(P.translate('S112001'), null);

// 4. 日文保留全形冒號；韓文、越南文、印尼文都有
P.setLang('ja');
assert.equal(P.translate('字級：'), '文字サイズ：');
P.setLang('ko'); assert.equal(P.translate('登出'), '로그아웃');
P.setLang('vi'); assert.equal(P.translate('登出'), 'Đăng xuất');
P.setLang('id'); assert.equal(P.translate('登出'), 'Keluar');

// 5. 不支援的語言不理會
P.setLang('xx');
assert.equal(P.lang, 'id');
P.setLang('zh');
assert.equal(P.translate('登出'), null);

// 6. 字典每列都是 5 種語言、都有字
for (const [k, row] of Object.entries(ctx.UKN_I18N)) {
    assert.equal(row.length, 5, k);
    row.forEach(t => assert.ok(typeof t === 'string' && t.trim(), k));
}
console.log('site-prefs ok');
