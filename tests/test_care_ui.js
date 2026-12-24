// Run with: node tests/test_care_ui.js
// 關懷轉介畫面：放在回答最上面、不存最近搜尋與分頁紀錄、打字建議不送出、沒有「已記錄下來」
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

const local = {}, session = {}, els = {}, calls = [];
const storage = o => ({ getItem: k => (k in o ? o[k] : null), setItem: (k, v) => { o[k] = String(v); }, removeItem: k => { delete o[k]; } });
const el = () => ({ value: '', innerHTML: '', dataset: {}, on: {}, classList: { add() {}, remove() {}, contains: () => true, toggle() {} },
    setAttribute() {}, removeAttribute() {}, appendChild() {}, insertAdjacentHTML() {}, querySelectorAll: () => [],
    addEventListener(k, f) { this.on[k] = f; } });
['assistantAnswers', 'assistantSubmit', 'assistantInput'].forEach(id => { els[id] = el(); });
let reply;
const ctx = vm.createContext({
    console, setTimeout, clearTimeout, tabLoaders: {}, localStorage: storage(local), sessionStorage: storage(session),
    escapeHtml: s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c])),
    document: { getElementById: id => els[id] || null, createElement: el, addEventListener() {} },
    skeletonHtml: () => '', splitApplyInfo: () => ({}), applyMethodBadge: () => '',
    api: async url => { calls.push(url); return reply; },
});
const read = f => fs.readFileSync(path.join(__dirname, '../static/js', f), 'utf8');
vm.runInContext(read('search-card.js') + read('assistant.js') + '\nglobalThis.T = { askAssistant, attachSearchSuggest, recentSearches, isCareText };', ctx);

const care = { first: '辛苦了。', center: { office: '學生輔導中心', location: '行政大樓 1 樓', phone: '(02)2632-1181 轉 440～443', tel: '0226321181', booking: '諮商申請系統' },
    hotline: { name: '衛福部安心專線', phone: '1925', hours: '24 小時' } };
const base = { answer: '', mode: 'local', understood_as: [], flows: [], rules: [], contacts: [], places: [], dates: [], digest: null, card: null };
const card = { topic: 'leave', type: 'how', first: '共 5 步', steps: [], lines: [], actions: [], suggest: [], followups: [], contact: null, source: null };

(async () => {
    // 只有關懷轉介
    reply = { ...base, question: '好難過', care };
    await ctx.T.askAssistant('好難過');
    let html = els.assistantAnswers.innerHTML;
    assert.ok(html.includes('data-care-card') && html.includes('440～443') && html.includes('tel:1925') && html.includes('諮商申請系統'));
    assert.ok(!html.includes('記錄下來') && !html.includes('這個回答有幫助嗎') && !html.includes('看詳細搜尋結果'));
    // 有對到主題：輔導資訊在上，原本的回答在下，不問有沒有幫助
    reply = { ...base, question: '壓力很大，請假怎麼申請', care, card };
    await ctx.T.askAssistant('壓力很大，請假怎麼申請');
    html = els.assistantAnswers.innerHTML;
    assert.ok(html.indexOf('data-care-card') >= 0 && html.indexOf('data-care-card') < html.indexOf('共 5 步'));
    assert.ok(!html.includes('這個回答有幫助嗎'));
    // 接著搜一般問題：只有這一題會存
    reply = { ...base, question: '請假', card };
    await ctx.T.askAssistant('請假');
    assert.ok(els.assistantAnswers.innerHTML.includes('這個回答有幫助嗎'));
    assert.deepEqual([...ctx.T.recentSearches()], ['請假']);
    const saved = JSON.stringify([local, session]);
    assert.ok(saved.includes('請假') && !saved.includes('難過') && !saved.includes('壓力'));
    // 連線失敗也不存
    ctx.api = async () => { throw new Error('連線失敗'); };
    await ctx.T.askAssistant('不想活了');
    ctx.api = async url => { calls.push(url); return reply; };
    await ctx.T.askAssistant('請假');
    assert.ok(!JSON.stringify([local, session]).includes('不想活'));
    // 以前存下來的也不再顯示；打字建議不送出去
    local['ukn-recent-searches'] = JSON.stringify(['想死', '獎學金']);
    assert.deepEqual([...ctx.T.recentSearches()], ['獎學金']);
    const input = el();
    input.id = 'x'; input.parentElement = el();
    ctx.document.activeElement = input;
    ctx.T.attachSearchSuggest(input, () => {});
    calls.length = 0;
    input.value = '壓力很大'; input.on.input();
    await new Promise(r => setTimeout(r, 260));
    assert.equal(calls.length, 0);
    assert.equal(ctx.T.isCareText('心理學幾學分'), false);
    console.log('care ui ok');
})().catch(e => { console.error(e); process.exit(1); });
