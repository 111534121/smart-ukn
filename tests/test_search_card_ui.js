// Run with: node tests/test_search_card_ui.js
// 12/19 交辦二：回答卡畫面、最近搜尋、回饋 (static/js/search-card.js)
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

const storage = {};
const ctx = vm.createContext({
    console, setTimeout, clearTimeout,
    localStorage: { getItem: k => (k in storage ? storage[k] : null), setItem: (k, v) => { storage[k] = String(v); }, removeItem: k => { delete storage[k]; } },
    escapeHtml: s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c])),
    document: { getElementById: () => null, createElement: () => null },
    api: async () => ({ data: [] }),
});
vm.runInContext(fs.readFileSync(path.join(__dirname, '../static/js/search-card.js'), 'utf8')
    + '\nglobalThis.T = { recentSearches, addRecentSearch, clearRecentSearches, answerCardHtml, cardActionHtml, attachSearchSuggest, SEARCH_DISCLAIMER };', ctx);
const { recentSearches, addRecentSearch, clearRecentSearches, answerCardHtml, cardActionHtml, SEARCH_DISCLAIMER } = ctx.T;

// 1. 最近搜尋：最多 5 筆、新的在前、不重複、空白不記、可清除、壞資料不當機
['a', 'b', 'c', 'd', 'e', 'f', 'c', '  '].forEach(addRecentSearch);
assert.deepEqual([...recentSearches()], ['c', 'f', 'e', 'd', 'b']);
clearRecentSearches();
assert.equal(recentSearches().length, 0);
storage['ukn-recent-searches'] = '{壞掉';
assert.equal(recentSearches().length, 0);

// 2. 回答卡順序：第一句 → 猜你想知道 → 承辦單位 → 👍👎
const card = {
    topic: 'leave', type: 'how', first: '可以，<b>7 天</b>內', steps: ['填假單'], lines: [], actions: [], suggest: [],
    contact: { office: '生活輔導組', location: '行政大樓', phone: '分機 464' }, source: null,
    followups: [{ label: '找誰', q: '請假找誰', card: { first: '找生輔組', steps: [], lines: [], actions: [] } }],
};
const html = answerCardHtml(card);
const at = ['可以，', '猜你想知道', '承辦單位', '這個回答有幫助嗎？'].map(x => html.indexOf(x));
assert.ok(at.every(i => i >= 0) && at.every((v, i) => !i || v > at[i - 1]), '順序不對');
assert.ok(!html.includes('<b>7 天'), '內容要跳脫');
assert.ok(!/<details[^>]*\sopen/.test(html), '追問預設收合');
assert.equal(answerCardHtml(null), '');

// 3. 按鈕：只接受站內路徑和 http(s)；功能按鈕只開白名單
assert.equal(cardActionHtml({ label: 'x', url: 'javascript:alert(1)' }), '');
assert.equal(cardActionHtml({ label: 'x', kind: 'action', js: 'evil' }), '');
assert.match(cardActionHtml({ label: '去', url: 'https://www.ukn.edu.tw/', kind: 'external' }), /noopener/);

// 4. 聲明文字
assert.equal(SEARCH_DISCLAIMER, '搜尋結果整理自學校公告與規章，實際規定以各處室最新公告為準。');

// 5. 搜尋框：打字出建議、↑↓ 選、Enter 用選到的、Esc 關；注音選字中不動作
function el(id) {
    const cls = new Set(), on = {};
    return {
        id, value: '', dataset: {}, attrs: {}, children: [], _html: '', on,
        classList: { add: c => cls.add(c), remove: c => cls.delete(c), contains: c => cls.has(c), toggle() {} },
        set className(v) { cls.clear(); v.split(' ').forEach(c => cls.add(c)); },
        set innerHTML(v) { this._html = v; }, get innerHTML() { return this._html; },
        setAttribute(k, v) { this.attrs[k] = v; }, removeAttribute(k) { delete this.attrs[k]; },
        appendChild(c) { this.children.push(c); }, addEventListener(k, f) { on[k] = f; }, querySelectorAll: () => [],
    };
}
(async () => {
    const input = el('homeSearchInput'), parent = el('p'), picked = [];
    input.parentElement = parent;
    ctx.document.createElement = () => el('');
    ctx.document.activeElement = input;
    ctx.api = async () => ({ data: ['請假', '請假找誰'] });
    clearRecentSearches();
    ctx.T.attachSearchSuggest(input, t => picked.push(t));
    const box = parent.children[0];
    const key = (k, extra = {}) => { const e = { key: k, stopped: false, preventDefault() {}, stopPropagation() {}, stopImmediatePropagation() { this.stopped = true; }, ...extra }; input.on.keydown(e); return e; };
    input.value = '請'; input.on.input();
    await new Promise(r => setTimeout(r, 260));
    assert.equal(input.attrs['aria-expanded'], 'true');
    assert.ok(box.innerHTML.includes('請假找誰'));
    key('ArrowDown', { isComposing: true });
    assert.equal(input.attrs['aria-activedescendant'], undefined);
    key('ArrowDown'); key('ArrowDown');
    assert.equal(input.attrs['aria-activedescendant'], 'homeSearchInputSuggest-1');
    assert.equal(key('Enter').stopped, true);
    assert.deepEqual(picked, ['請假找誰']);
    input.on.input(); await new Promise(r => setTimeout(r, 260));
    key('Escape');
    assert.equal(input.attrs['aria-expanded'], 'false');
    // 沒打字：列最近搜尋
    addRecentSearch('獎學金'); input.value = ''; input.on.focus();
    assert.ok(box.innerHTML.includes('獎學金') && box.innerHTML.includes('清除'));
    console.log('search card ui ok');
})().catch(e => { console.error(e); process.exit(1); });
