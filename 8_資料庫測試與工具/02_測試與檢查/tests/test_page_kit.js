// Run with: node tests/test_page_kit.js
// 12/20 交辦五：骨架、回到頂端、閒置自動登出 (15 分鐘提醒、再 2 分鐘登出、草稿先存)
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
    vm.runInContext(src + '\nglobalThis.K = { skeletonHtml, backToTopState, idlePhase, PageKit };', ctx);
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

    // 時間點
    assert.equal(k.idlePhase(15 * MIN - 1, 0), 'active');
    assert.equal(k.idlePhase(15 * MIN, 0), 'warn');
    assert.equal(k.idlePhase(17 * MIN, 0), 'logout');

    // 15 分鐘跳提醒 → 沒動 → 存草稿、登出、回登入頁
    k.PageKit.start();
    k.PageKit.onIdleSave(async () => '線上申請表已存到暫存');
    k.PageKit.onIdleSave(async () => { throw new Error('存失敗不能擋住登出'); });
    k.PageKit.typed.add({ isConnected: true, tagName: 'TEXTAREA', value: '想請假回診', id: 'leaveReason', name: 'reason', labels: [{ textContent: '請假事由 *' }], getAttribute: () => null, closest: () => null });
    k.PageKit.typed.add({ isConnected: true, tagName: 'INPUT', type: 'password', value: 'secret', id: 'pw', name: 'pw', labels: [], getAttribute: () => null, closest: () => null });
    k.tick(14 * MIN); await k.PageKit.check(); assert.equal(k.added.length, 0);
    k.tick(1 * MIN); await k.PageKit.check(); assert.equal(k.added.length, 1, '跳出提醒');
    assert.equal(k.added[0].parts['.pk-count'].textContent, '2:00');
    k.act('pointermove'); k.tick(MIN); await k.PageKit.check(); assert.equal(k.added[0].parts['.pk-count'].textContent, '1:00', '提醒出現後滑過不算');
    const warn = console.warn; console.warn = () => {};
    k.tick(MIN); await k.PageKit.check(); await flush(); console.warn = warn;
    assert(k.calls.includes('/api/auth/logout')); assert.deepEqual(k.went, ['/login?idle=1']); assert.equal(k.ctx.idleLeaving, true);
    const kept = JSON.parse(k.session.getItem('ukn-idle-kept'));
    assert.equal(kept.user, 'S112001');
    assert.deepEqual(kept.notes, ['線上申請表已存到暫存']);
    assert.deepEqual(kept.items, [{ label: '請假事由', value: '想請假回診' }], '密碼欄不存');

    // 按「繼續使用」就重新計時；平常有操作也不會跳
    const s = load(); s.PageKit.start();
    s.tick(10 * MIN); s.act('keydown'); s.tick(10 * MIN); await s.PageKit.check(); assert.equal(s.added.length, 0);
    s.tick(5 * MIN); await s.PageKit.check(); assert.equal(s.added.length, 1);
    s.added[0].parts['[data-idle-stay]'].on.click(); assert(s.added[0].removed);
    s.tick(14 * MIN); await s.PageKit.check(); assert.equal(s.added.length, 1); assert.equal(s.went.length, 0);

    // 另一個分頁有在用，這個分頁不登出；開著線上會議也不算閒置
    const t = load(); t.PageKit.start(); t.tick(16 * MIN);
    t.local.setItem('ukn-last-activity', String(1_000_000_000 + 15 * MIN)); await t.PageKit.check(); assert.equal(t.added.length, 0);
    const v = load(); v.PageKit.start(); v.ctx.iframe = true; v.tick(16 * MIN); await v.PageKit.check(); assert.equal(v.added.length, 0);

    // 勾了「記住我」：閒置再久都不提醒、不登出
    const r = load({ remember: true }); r.PageKit.start(); r.tick(16 * MIN); await r.PageKit.check(); r.tick(600 * MIN); await r.PageKit.check();
    assert.equal(r.added.length + r.went.length, 0); assert(!r.calls.includes('/api/auth/logout'));

    // 沒勾、電腦睡著、伺服器已先登出：醒來一樣回登入頁，草稿有存
    const z = load(); z.PageKit.start(); await flush(); z.PageKit.onIdleSave(async () => '已存到暫存'); z.ctx.expired = true;
    z.tick(60 * MIN); await z.PageKit.check(); await flush();
    assert.deepEqual(z.went, ['/login?idle=1']); assert.equal(JSON.parse(z.session.getItem('ukn-idle-kept')).user, 'S112001');

    // 一直在打字但沒呼叫伺服器：5 分鐘報到一次，伺服器才不會當成閒置
    const w = load(); w.PageKit.start(); await flush(); const before = w.calls.length;
    w.tick(6 * MIN); w.act('keydown'); await w.PageKit.check(); await flush(); assert.equal(w.calls.length, before + 1);
    await w.PageKit.check(); assert.equal(w.calls.length, before + 1);

    // 沒登入的訪客不會被打擾
    const g = load({ me: null }); g.PageKit.start(); g.tick(20 * MIN); await g.PageKit.check(); assert.equal(g.added.length + g.went.length, 0);

    // 重新登入：同一個人看得到；換人登入就刪掉不顯示
    const mine = { notes: ['已存到暫存'], items: [{ label: '事由', value: '<b>x</b>' }] };
    const a = load({ kept: { user: 'S112001', ...mine } }); await a.PageKit.showKept(); assert.equal(a.added.length, 1); assert.equal(a.session.getItem('ukn-idle-kept'), null);
    const b = load({ me: 'S112002', kept: { user: 'S112001', ...mine } }); await b.PageKit.showKept(); assert.equal(b.added.length, 0); assert.equal(b.session.getItem('ukn-idle-kept'), null);
    console.log('page kit ok');
})().catch(e => { console.error(e); process.exit(1); });
