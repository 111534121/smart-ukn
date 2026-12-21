// Run with: node tests/test_hover_menu.js
// 12/20 交辦四：滑上去打開的下拉選單：延遲 300 毫秒才關、斜著移不關、點一下固定、Esc／點外面／Tab
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const read = p => fs.readFileSync(path.join(__dirname, '..', p), 'utf8');

function make() {
    let now = 0, seq = 0, timers = [], opened = false, opens = 0;
    const doc = { on: {}, activeElement: null };
    const el = kids => ({
        id: 'megaPanel', on: {}, attrs: {}, kids: kids || [],
        contains(n) { return n === this || this.kids.includes(n); },
        focus() { doc.activeElement = this; }, setAttribute(k, v) { this.attrs[k] = v; },
        querySelectorAll() { return this.kids; }, getBoundingClientRect: () => ({ top: 100 }),
    });
    [doc].forEach(d => { d.addEventListener = listen; });
    function listen(type, fn, { signal }) { (this.on[type] ||= []).push(h => signal.aborted || fn(h)); }
    const a = el(), b = el(), button = el(), panel = el([a, b]), outside = el();
    button.addEventListener = panel.addEventListener = listen;
    const ctx = vm.createContext({
        document: doc, AbortController,
        setTimeout: (f, ms) => { timers.push({ id: ++seq, at: now + ms, f }); return seq; },
        clearTimeout: id => { timers = timers.filter(t => t.id !== id); },
    });
    vm.runInContext(read('static/js/hover-menu.js'), ctx);
    const menu = ctx.setupHoverMenu({ button, panel, open: () => { opened = true; opens++; }, close: () => { opened = false; }, isOpen: () => opened });
    const fire = (t, type, e = {}) => {
        const ev = { target: t, clientY: 0, preventDefault() { this.prevented = true; }, ...e };
        (t.on[type] || []).forEach(f => f(ev));
        return ev;
    };
    const wait = ms => { now += ms; const due = timers.filter(t => t.at <= now); timers = timers.filter(t => t.at > now); due.forEach(t => t.f()); };
    return { doc, button, panel, outside, a, b, menu, fire, wait, open: () => opened, opens: () => opens, externalClose: () => { opened = false; } };
}

// 1. 離開後 300 毫秒才關；期間移進面板或回到按鈕就取消
let m = make();
m.fire(m.button, 'mouseenter'); assert(m.open());
m.fire(m.button, 'mouseleave', { clientY: 50 }); m.wait(299); assert(m.open(), '299 毫秒還開著');
m.wait(1); assert(!m.open(), '300 毫秒關掉');
m.fire(m.button, 'mouseenter'); m.fire(m.button, 'mouseleave'); m.wait(200);
m.fire(m.panel, 'mouseenter'); m.wait(5000); assert(m.open(), '移進面板就不關');
m.fire(m.panel, 'mouseleave'); m.wait(200); m.fire(m.button, 'mouseenter'); m.wait(5000); assert(m.open(), '回到按鈕就不關');

// 2. 斜著慢慢往下移：一直有往面板靠近就不關；停下來或往上就照樣關
m.fire(m.button, 'mouseleave', { clientY: 60 });
for (let y = 62; y < 100; y += 4) { m.wait(250); m.fire(m.doc, 'mousemove', { clientY: y }); }
assert(m.open(), '往面板移動中不關');
m.wait(300); assert(!m.open(), '停下來就關');
m.fire(m.button, 'mouseenter'); m.fire(m.button, 'mouseleave', { clientY: 60 });
m.wait(200); m.fire(m.doc, 'mousemove', { clientY: 40 }); m.wait(100); assert(!m.open(), '往上離開照樣關');

// 3. 點一下固定 (滑上去已經打開時，點一下不可以變成關掉)；再點一下才關
m = make();
m.fire(m.button, 'mouseenter'); m.fire(m.button, 'click'); assert(m.open(), '滑開後點一下是固定');
m.fire(m.button, 'mouseleave'); m.wait(5000); assert(m.open(), '固定後離開不關');
m.fire(m.button, 'click'); assert(!m.open(), '再點一下關掉');
m.fire(m.button, 'click'); m.fire(m.doc, 'pointerdown', { target: m.a }); assert(m.open(), '點面板裡面不關');
m.fire(m.doc, 'pointerdown', { target: m.outside }); assert(!m.open(), '點外面關掉');
// 切換分頁時頁面自己關掉：固定狀態要跟著清掉
m.fire(m.button, 'click'); m.externalClose(); m.fire(m.button, 'mouseenter'); m.fire(m.button, 'mouseleave'); m.wait(300); assert(!m.open());

// 4. 鍵盤：Tab 進選單、Shift+Tab 回按鈕、Esc 關掉並回按鈕、焦點離開就關
m.button.focus(); assert(!m.fire(m.button, 'keydown', { key: 'Tab' }).prevented, '沒打開時 Tab 照平常走');
m.fire(m.button, 'click');
assert(m.fire(m.button, 'keydown', { key: 'Tab' }).prevented); assert.equal(m.doc.activeElement, m.a);
m.fire(m.panel, 'keydown', { key: 'Tab', shiftKey: true }); assert.equal(m.doc.activeElement, m.button);
m.b.focus(); m.fire(m.doc, 'keydown', { key: 'Escape' }); assert(!m.open()); assert.equal(m.doc.activeElement, m.button);
m.fire(m.button, 'keydown', { key: 'ArrowDown' }); assert(m.open()); assert.equal(m.doc.activeElement, m.a);
m.fire(m.panel, 'focusout', { relatedTarget: m.b }); assert(m.open());
m.fire(m.panel, 'focusout', { relatedTarget: null }); assert(m.open(), '選單重畫時焦點消失不算離開');
m.fire(m.panel, 'focusout', { relatedTarget: m.outside }); assert(!m.open());

// 5. destroy 後舊監聽不再作用
m.menu.destroy(); const n = m.opens(); m.fire(m.button, 'mouseenter'); assert.equal(m.opens(), n);

// 6. 每個有這種選單的頁面都走同一套：先載入 hover-menu.js，程式裡不再自己寫 onmouseenter 開選單
for (const [page, js] of [['index.html', 'campus-shell.js'], ['admin.html', 'admin-core.js'], ['staff-admin.html', 'admin-core.js'], ['admin-core.html', 'admin-core.js']]) {
    const html = read('static/' + page);
    const at = html.indexOf('/js/hover-menu.js');
    assert(at > 0 && at < html.indexOf(`src="/js/${js}`), page + ' 要先載入 hover-menu.js');
    const code = read('static/js/' + js);
    assert(code.includes('setupHoverMenu({'), js);
    assert(!/onmouseenter="open/.test(code), js + ' 不可以自己開選單');
}
console.log('hover menu ok');
