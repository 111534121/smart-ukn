// Run with: node tests/test_tour.js
// 12/20 交辦三：各身分的導覽步驟、目標都存在、找不到就跳過、步數照實際顯示的算
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const read = p => fs.readFileSync(path.join(__dirname, '..', p), 'utf8');
const src = read('static/js/tour.js');

function load({ visible = () => true, globals = {} } = {}) {
    const nodes = {};
    const mk = () => ({
        classList: { add() {}, remove() {}, toggle() {}, contains: () => false }, style: {}, offsetHeight: 100, offsetWidth: 300, textContent: '', on: {},
        addEventListener(k, f) { this.on[k] = f; }, focus() {}, remove() {}, scrollIntoView() {}, parts: {},
        querySelector(s) { return this.parts[s] || (this.parts[s] = mk()); }, appendChild() {},
        getBoundingClientRect: () => ({ width: 10, height: 10, top: 0, left: 0, right: 10, bottom: 10 }),
    });
    const ctx = vm.createContext({
        console, setTimeout: f => { f(); return 0; }, Promise, Event: class { constructor(t) { this.type = t; } },
        window: { addEventListener() {}, removeEventListener() {}, dispatchEvent() {}, scrollTo() {}, innerHeight: 800, innerWidth: 360, scrollY: 0 },
        getComputedStyle: () => ({ visibility: 'visible' }), fetch: async () => ({ ok: true, json: async () => ({ data: {} }) }),
        document: {
            createElement: mk, head: mk(), body: mk(), addEventListener() {}, removeEventListener() {},
            querySelector: s => (visible(s) ? nodes[s] || (nodes[s] = mk()) : null),
        }, ...globals,
    });
    vm.runInContext(src + '\nglobalThis.T = { TOUR, TOUR_BY_ROLE, tourStepsFor, startSiteTour, showTourStep, steps: () => tourSteps, els: () => tourEls };', ctx);
    return ctx.T;
}
const T = load();

// 1. 各身分：第一步歡迎 (置中)、最後一步指「導覽」按鈕
const expected = {
    '學生': ['智慧搜尋', '智慧選課', '今天的重點', '獎學金自動比對', '專題與實習線上申請', '通知', '常用功能', '工具列'],
    '老師': ['智慧搜尋', '今日工作台', '線上簽核', '實習志願審核', '選課輔導', '通知', '工具列'],
    '家長': ['今天的重點', '通知', '工具列'],
    '訪客': ['智慧搜尋', '校園地圖', '全部功能', '登入'],
    '後台': ['實習志願彙整', '實習單位維護', '審核案件', '統計報表'],
};
for (const [role, titles] of Object.entries(expected)) {
    const steps = T.tourStepsFor(role);
    assert.equal(steps[0].key, 'welcome', role);
    assert.ok(!steps[0].target, '歡迎不指元素');
    assert.equal(steps.at(-1).target[0], '#tourReplayBtn', role);
    assert.deepEqual([...steps.slice(1, -1).map(s => s.title)], titles, role);
}
assert.equal(T.tourStepsFor('').length, T.tourStepsFor('訪客').length, '沒登入當訪客');

// 2. 目標真的在頁面上 (改版把元素拿掉時這裡會失敗)
const front = read('static/index.html') + read('static/js/campus-shell.js');
const back = read('static/staff-admin.html') + read('static/js/internship-admin.js');
const has = (html, sel) => sel.split(' ').every(part => {
    const id = part.match(/#([\w-]+)/), attr = part.match(/\[([\w-]+)(?:="([^"]+)")?\]/);
    return (!id || html.includes(`id="${id[1]}"`)) && (!attr || html.includes(attr[2] ? `${attr[1]}="${attr[2]}"` : attr[1]));
});
for (const role of Object.keys(expected)) {
    for (const s of T.tourStepsFor(role)) (s.target || []).forEach(sel =>
        assert.ok(has(role === '後台' ? back : front, sel), `${role}「${s.title}」的目標 ${sel} 不存在`));
}
// 3. 過時的內容不能再出現；文字不放「AI」
for (const old of ['annivBar', '「學習」選單', '校慶跑馬燈']) assert.ok(!src.includes(old), old);
for (const s of Object.values(T.TOUR)) assert.ok(!/AI/.test(s.title + s.text) && s.text.length <= 70, s.title);

(async () => {
    // 4. 找不到的跳過，步數用實際會顯示的算；獎學金區塊沒有時留著、置中
    const user = { globals: { currentUser: { role: '學生' }, switchTab() {} } };
    const full = load(user);
    await full.startSiteTour();
    assert.equal(full.steps().length, 10);
    const part = load({ ...user, visible: s => !s.includes('tab-plan') && s !== '#mobileMenuBtn' && !s.includes('scholarship') });
    await part.startSiteTour();
    assert.equal(part.steps().length, 9);
    assert.ok(!part.steps().some(s => s.key === 'plan') && part.steps().some(s => s.key === 'scholarship'));
    const count = () => part.els().card.querySelector('.tour-count').textContent;
    assert.equal(count(), '1 / 9');
    part.showTourStep(8);
    assert.equal(count(), '9 / 9');
    part.showTourStep(9);
    assert.equal(part.els(), null, '最後一步按完成就結束');

    // 5. 後台：實習兩步先切到那一頁，結束回首頁
    const tabs = [];
    const staff = load({ globals: { switchAdminCoreTab: t => tabs.push(t), currentAdminUser: { role: '行政人員' } } });
    await staff.startSiteTour();
    staff.showTourStep(1);
    assert.equal(tabs.at(-1), 'internship');
    staff.showTourStep(99);
    assert.equal(tabs.at(-1), 'dashboard');
    // 不是資管科科助：看不到實習彙整，就不列那兩步
    const other = load({ globals: { switchAdminCoreTab() {}, currentAdminUser: { role: '行政人員' }, fetch: async () => ({ ok: false }) } });
    await other.startSiteTour();
    assert.deepEqual([...other.steps().map(s => s.title)], ['歡迎 👋', '審核案件', '統計報表', '導覽結束 🎉']);
    console.log('tour ok');
})().catch(e => { console.error(e); process.exit(1); });
