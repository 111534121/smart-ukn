// Run with: node tests/test_plan_preview_ui.js
// 一鍵選課前端：按一鍵選課 → 預覽 (推薦的課標「推薦」) → 按取消回到按之前的課；按確定才呼叫儲存
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

const elements = new Map();
const element = id => {
    if (id.startsWith('plan-off-')) return null;  // 課程卡片不在這個測試裡
    if (!elements.has(id)) elements.set(id, {
        id, innerHTML: '', textContent: '', disabled: false, className: '',
        classList: { add() {}, remove() {}, toggle() {} }, scrollIntoView() {}, remove() { elements.delete(id); },
        appendChild(child) { elements.set(child.id, child); }, querySelector: () => null,
    });
    return elements.get(id);
};
const calls = [];
const offerings = [
    { offering_id: 'R1', course_id: 'REQ', course_name: '必修課', credits: 3, weekday: 1, period_start: 1, period_end: 3, is_required: 1, course_type: '專業必修', slot: '週一 第 1-3 節' },
    { offering_id: 'E1', course_id: 'EL1', course_name: '選修一', credits: 3, weekday: 2, period_start: 1, period_end: 3, is_required: 0, course_type: '專業選修', slot: '週二 第 1-3 節' },
    { offering_id: 'E2', course_id: 'EL2', course_name: '選修二', credits: 3, weekday: 2, period_start: 2, period_end: 4, is_required: 0, course_type: '專業選修', slot: '週二 第 2-4 節' },
];
const ctx = vm.createContext({
    console, Date, Intl, setTimeout, clearTimeout,
    window: { addEventListener() {} },
    esc: s => String(s ?? ''), escapeHtml: s => String(s ?? ''),
    currentUser: { role: '學生', full_name: '測試學生' },
    isStudentLoggedIn: () => true, isLoggedIn: () => true,
    toast: (msg, kind) => calls.push(['toast', msg, kind || 'ok']),
    openModal() {}, closeModal() {}, tabLoaders: {},
    document: {
        getElementById: element, querySelectorAll: () => [],
        createElement: () => ({ id: '', className: '', innerHTML: '', remove() { elements.delete(this.id); } }),
    },
    api: async (url, opts = {}) => {
        calls.push([opts.method || (opts.json ? 'POST' : 'GET'), url, opts.json]);
        if (url === '/api/campus/course-plan/recommend') return { recommended: ['E1'], offering_ids: ['R1', 'E1'], reason: null, cap: 28 };
        if (url === '/api/campus/course-plan/check') return { issues: [], retake: [], chosen: [], timetable: [], verdict: '可以送出',
            credits: { threshold: 220, earned: 100, planned: 6, selected_total: 6, projected: 106, remaining: 114, progress_score: 48, enough: false, min: 12, max: 28 } };
        if (url === '/api/campus/course-plan/mine' && opts.method === 'PUT') return { message: '已儲存，共 2 門 6 學分', offering_ids: opts.json.offering_ids, saved_at: '2026-12-16 10:00' };  // 固定日期，跟今天無關
        throw new Error('unexpected ' + url);
    },
});
vm.runInContext(fs.readFileSync(path.join(__dirname, '../static/js/campus-features.js'), 'utf8'), ctx);
const run = code => JSON.parse(JSON.stringify(vm.runInContext(code, ctx)));

(async () => {
    run(`planOfferings = ${JSON.stringify(offerings)}; planChosen = new Set(['R1']); planSaved = null;`);
    await ctx.autoPlan();
    assert.deepEqual(run('[...planChosen]'), ['R1', 'E1']);
    assert.ok(run('planPreview !== null'));
    assert.match(element('planRecPanel').innerHTML, /推薦 1 門、共 3 學分/);
    assert.match(element('planRecPanel').innerHTML, /選修一/);
    assert.ok(elements.has('planConfirmBar'), '預覽時要出現確定／取消列');
    // 沒按確定：沒有呼叫儲存
    assert.ok(!calls.some(c => c[0] === 'PUT'));
    // 同時段換課：E1 可以換成 E2 (時間重疊、不是必修)
    assert.deepEqual(run("planSwapChoices('E1').map(o => o.offering_id)"), ['E2']);
    // 取消：回到按之前
    ctx.cancelPlanPreview();
    assert.deepEqual(run('[...planChosen]'), ['R1']);
    assert.ok(run('planPreview === null'));
    assert.ok(!calls.some(c => c[0] === 'PUT'));
    // 再按一次 → 確定：呼叫儲存，預覽結束
    await ctx.autoPlan();
    await ctx.confirmPlanPreview();
    const put = calls.find(c => c[0] === 'PUT');
    assert.deepEqual(JSON.parse(JSON.stringify(put[2].offering_ids)), ['R1', 'E1']);
    assert.ok(run('planPreview === null'));
    assert.ok(calls.some(c => c[0] === 'toast' && /已儲存，共 2 門 6 學分/.test(c[1])));
    // 12/17 下載選課單：選的課、學分、週課表、學校選課系統網址都在 CSV 裡
    const csv = run('planCsvText()');
    assert.match(csv, /智慧選課 選課單/);
    assert.match(csv, /E1,選修一,專業選修,3,週二 第 1-3 節/);
    assert.match(csv, /選課學分,6 學分，共 2 門/);
    assert.match(csv, /\n1,必修課,選修一,,,/);
    assert.match(csv, /talk\.ukn\.edu\.tw\/class_redi\/class\.php/);
    run('planChosen = new Set()');
    ctx.downloadPlan();
    assert.ok(calls.some(c => c[0] === 'toast' && /還沒有選課/.test(c[1]) && c[2] === 'error'));
    console.log('plan preview ui ok');
})().catch(e => { console.error(e); process.exit(1); });
