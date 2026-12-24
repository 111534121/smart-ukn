// Run with: node tests/test_page_kit.js
// 12/20 交辦五：骨架、回到頂端 (閒置自動登出 12/24 拿掉)
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const src = fs.readFileSync(path.join(__dirname, '..', 'static/js/page-kit.js'), 'utf8');
const MIN = 60 * 1000;

function load({ remember = false, me = 'S112001', kept = null } = {}) {
    let now = 1_000_000_000;
    const store = () => { const m = new Map(); return { getItem: k => m.has(k) ? m.get(k) : null, setItem: (k, v) => m.set(k, String(v)), removeItem: k => m.delete(k) }; };
    const local = store(), session = store();
    if (kept) session.setItem('ukn-idle-kept', JSON.stringify({ at: now, ...kept }));
    const wins = {}, added = [], calls = [], went = [];
    const node = () => {
        const parts = {}, on = {};
        return {
            parts, on, removed: false, children: [], remove() { this.removed = true; }, focus() {}, setAttribute() {}, append(x) { this.children.push(x); },
            addEventListener: (t, f) => { on[t] = f; }, querySelector: s => parts[s] || (parts[s] = node()), querySelectorAll: () => [node(), node()],
        };
    };
    class FakeDate extends Date { static now() { return now; } }
    const ctx = vm.createContext({
        console, Date: FakeDate, localStorage: local, sessionStorage: session, setInterval: () => 1, clearInterval() {}, requestAnimationFrame: f => f(),
        location: { pathname: '/', replace: u => went.push(u) }, getSelection: () => ({ selectAllChildren() {} }), navigator: {},
        fetch: async url => { calls.push(url); return { json: async () => (me && !ctx.expired ? { is_authenticated: true, user: { username: me }, remember } : { is_authenticated: false }) }; },
        document: { hidden: false, activeElement: null, addEventListener() {}, createElement: node, body: { appendChild: e => added.push(e) }, querySelector: s => ctx.iframe && s.startsWith('iframe') ? {} : null, querySelectorAll: () => [] },
    });
    ctx.window = ctx;
    ctx.addEventListener = (t, f) => { (wins[t] ||= []).push(f); };
    vm.runInContext(src + '\nglobalThis.K = { skeletonHtml, backToTopState, PageKit: typeof PageKit === "undefined" ? undefined : PageKit };', ctx);
    return { ...ctx.K, ctx, local, session, calls, went, added, tick: ms => { now += ms; }, act: t => wins[t].forEach(f => f()) };
}
const flush = async () => { for (let i = 0; i < 20; i++) await null; };

(async () => {
    const k = load();
    // 骨架：報讀軟體聽得到「載入中」，數量照給的
    const html = k.skeletonHtml('cards', 3);
    assert(html.includes('aria-busy="true"') && html.includes('載入中…'));
    assert.equal(html.split('"pk-skel-card"').length - 1, 3);

    // 回到頂端：超過一個畫面才出現；看得到頁尾時往上讓
    assert.equal(k.backToTopState(700, 800, 5000).show, false);
    assert.deepEqual({ ...k.backToTopState(900, 800, 5000) }, { show: true, bottom: 20 });
    assert.equal(k.backToTopState(900, 800, 700).bottom, 120);
    assert.equal(k.backToTopState(900, 800, undefined).bottom, 20);

    // 12/24 拿掉閒置自動登出：不會再跳「你還在嗎」、也不會自動登出
    assert.equal(typeof k.PageKit, 'undefined');
    assert(!src.includes('/login?idle=1') && !src.includes('idleWarning'));
    console.log('page kit ok');
})().catch(e => { console.error(e); process.exit(1); });
