// 12/27 深色模式保護網：theme-dark.css 只覆寫常用的 Tailwind class，各頁自己寫死的顏色 (審核中心、科辦頁、
// 各功能的 <style>、JS 產生的 inline style) 會漏掉，深色下變成「深底深字」或「整塊亮底」。
// 這支在深色模式下檢查畫面上的元件：
//   1. 文字和底色對比不夠 (< 3:1) 而且底是深的 → 字換成同色系的淺色 (保留原本的色相，藍字變淺藍、紅字變淺紅)
//   2. 元件自己是不透明的亮底 → 換成同色系的深色半透明底 (白底變深灰藍，黃底變深黃)
// 改的地方都記在 data-dk-* 屬性，切回淺色時還原；圖片、QR code、簽名板、校徽、data-no-dark 底下的不動。
// 畫面有新內容 (MutationObserver) 時只檢查新加進來的那一塊，避免整頁重算。
(function () {
    'use strict';
    const root = document.documentElement;
    const SKIP_TAGS = /^(SCRIPT|STYLE|SVG|PATH|G|IMG|PICTURE|CANVAS|VIDEO|IFRAME|NOSCRIPT|OPTION|BR|HR|LINK|META|TEMPLATE|PROGRESS|METER)$/i;
    const SKIP_INSIDE = 'svg,canvas,[data-no-dark],.campus-qr,[class*="qr-"],[id*="qr" i],img';
    const DARK_BASE = { r: 15, g: 23, b: 34, a: 1 };   // body 深色底 #0f1722

    const parse = c => {
        const m = /rgba?\(([^)]+)\)/.exec(c || '');
        if (!m) return null;
        const p = m[1].split(/[\s,/]+/).filter(Boolean).map(Number);
        return { r: p[0], g: p[1], b: p[2], a: p.length > 3 ? p[3] : 1 };
    };
    const lin = v => { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); };
    const lum = c => 0.2126 * lin(c.r) + 0.7152 * lin(c.g) + 0.0722 * lin(c.b);
    const blend = (top, bot) => ({ r: top.r * top.a + bot.r * (1 - top.a), g: top.g * top.a + bot.g * (1 - top.a), b: top.b * top.a + bot.b * (1 - top.a), a: 1 });
    const contrast = (a, b) => { const x = lum(a), y = lum(b); return (Math.max(x, y) + 0.05) / (Math.min(x, y) + 0.05); };
    function hsl(c) {
        const r = c.r / 255, g = c.g / 255, b = c.b / 255;
        const max = Math.max(r, g, b), min = Math.min(r, g, b), l = (max + min) / 2;
        let h = 0, s = 0;
        if (max !== min) {
            const d = max - min;
            s = l > 0.5 ? d / (2 - max - min) : d / (max + min);
            h = max === r ? (g - b) / d + (g < b ? 6 : 0) : max === g ? (b - r) / d + 2 : (r - g) / d + 4;
            h *= 60;
        }
        return { h, s, l };
    }
    const css = (h, s, l, a) => `hsla(${Math.round(h)},${Math.round(s * 100)}%,${Math.round(l * 100)}%,${a == null ? 1 : a})`;

    // 元件實際看到的底色：往上找到不透明的背景為止，半透明的一層層疊上去；有背景圖就不判斷
    function effectiveBg(el) {
        const stack = [];
        for (let e = el; e && e.nodeType === 1; e = e.parentElement) {
            const cs = getComputedStyle(e);
            if (cs.backgroundImage && cs.backgroundImage.includes('url(')) return null;
            const c = parse(cs.backgroundColor);
            if (c && c.a > 0) { stack.push(c); if (c.a >= 0.95) break; }
        }
        let base = DARK_BASE;
        for (let i = stack.length - 1; i >= 0; i--) base = blend(stack[i], base);
        return base;
    }

    function ownText(el) {
        for (const n of el.childNodes) if (n.nodeType === 3 && n.textContent.trim()) return true;
        return /^(INPUT|TEXTAREA|SELECT)$/.test(el.tagName) && !!(el.value || el.placeholder);
    }

    function fixBg(el, cs) {
        if (el.dataset.dkBg != null) return;
        const c = parse(cs.backgroundColor);
        if (!c || c.a < 0.6) return;
        const solid = blend(c, DARK_BASE);
        if (lum(solid) <= 0.45) return;
        const r = el.getBoundingClientRect();
        if (r.width * r.height < 300) return;   // 小圓點、狀態燈之類不動
        const { h, s } = hsl(solid);
        el.dataset.dkBg = el.style.getPropertyValue('background-color') + '|' + el.style.getPropertyPriority('background-color');
        // 接近白色/灰色 → 卡片的深灰藍；有顏色的 (黃、綠、藍提示框) → 同色相的深色半透明
        el.style.setProperty('background-color', s < 0.15 ? '#1b2536' : css(h, Math.min(s, 0.7), 0.5, 0.16), 'important');
        const bc = parse(cs.borderTopColor);
        if (bc && parseFloat(cs.borderTopWidth) > 0 && lum(blend(bc, DARK_BASE)) > 0.45 && el.dataset.dkBd == null) {
            el.dataset.dkBd = el.style.getPropertyValue('border-color') + '|' + el.style.getPropertyPriority('border-color');
            const b = hsl(blend(bc, DARK_BASE));
            el.style.setProperty('border-color', b.s < 0.15 ? '#334155' : css(b.h, Math.min(b.s, 0.7), 0.5, 0.45), 'important');
        }
    }

    function fixText(el, cs) {
        if (el.dataset.dkC != null) return;
        const fg = parse(cs.color), bg = effectiveBg(el);
        if (!fg || !bg || lum(bg) > 0.2) return;   // 只處理深色底上的字；亮底 (例如刻意的白色按鈕) 不動
        if (contrast(blend(fg, bg), bg) >= 3) return;
        const { h, s } = hsl(fg);
        el.dataset.dkC = el.style.getPropertyValue('color') + '|' + el.style.getPropertyPriority('color');
        el.style.setProperty('color', s < 0.12 ? '#dde4ee' : css(h, Math.min(Math.max(s, 0.45), 0.9), 0.8), 'important');
    }

    function visible(el) {
        if (!el.getClientRects().length) return false;
        const cs = getComputedStyle(el);
        return cs.visibility !== 'hidden' && cs.display !== 'none';
    }

    function scan(scope) {
        if (root.dataset.theme !== 'dark' || !scope || scope.nodeType !== 1) return;
        const els = [scope, ...scope.querySelectorAll('*')];
        // 先換底色 (由外往內)，再判斷文字 (文字要用換過的底色算對比)
        const todo = [];
        for (const el of els) {
            if (SKIP_TAGS.test(el.tagName) || el.closest(SKIP_INSIDE) || !visible(el)) continue;
            todo.push(el);
            fixBg(el, getComputedStyle(el));
        }
        for (const el of todo) if (ownText(el)) fixText(el, getComputedStyle(el));
    }

    function restore() {
        document.querySelectorAll('[data-dk-bg],[data-dk-c],[data-dk-bd]').forEach(el => {
            for (const [key, prop] of [['dkBg', 'background-color'], ['dkC', 'color'], ['dkBd', 'border-color']]) {
                if (el.dataset[key] == null) continue;
                const [val, pri] = el.dataset[key].split('|');
                if (val) el.style.setProperty(prop, val, pri || ''); else el.style.removeProperty(prop);
                delete el.dataset[key];
            }
        });
    }

    // 新內容：收集起來，等畫面穩定一點再一次處理
    let pending = new Set(), timer = 0, full = false;
    function queue(node) {
        if (node === document.body) full = true; else pending.add(node);
        clearTimeout(timer);
        timer = setTimeout(flush, 120);
    }
    function flush() {
        if (root.dataset.theme !== 'dark') { pending.clear(); full = false; return; }
        if (full) { full = false; pending.clear(); scan(document.body); return; }
        const nodes = [...pending].filter(n => n.isConnected);
        pending.clear();
        // 只處理最外層 (子節點會被一起掃到)
        nodes.filter(n => !nodes.some(o => o !== n && o.contains(n))).forEach(scan);
    }

    function start() {
        // 檢測用：localStorage ukn-dark-guard=off 時不啟動 (比對「沒有保護網時」哪些地方是 CSS 本身漏掉的)
        try { if (localStorage.getItem('ukn-dark-guard') === 'off') return; } catch (e) { /* 無痕模式 */ }
        let last = root.dataset.theme;
        new MutationObserver(list => {
            for (const m of list) {
                if (m.type === 'attributes' && m.target === root) {
                    const now = root.dataset.theme;
                    if (now === last) continue;
                    last = now;
                    if (now === 'dark') queue(document.body); else restore();
                    continue;
                }
                if (m.type === 'childList') {
                    m.addedNodes.forEach(n => { if (n.nodeType === 1) queue(n); else if (n.parentElement) queue(n.parentElement); });
                } else if (m.type === 'attributes' && m.target.nodeType === 1 && !m.attributeName.startsWith('data-dk')) {
                    // 分頁切換 (hidden class 拿掉)、彈窗打開 (open) 時重新檢查那一塊
                    queue(m.target);
                }
            }
        }).observe(root, { subtree: true, childList: true, attributes: true, attributeFilter: ['class', 'hidden', 'open', 'data-theme'] });
        queue(document.body);
        window.addEventListener('load', () => queue(document.body));
    }

    window.UKNDarkGuard = { scan: () => scan(document.body), restore };
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start); else start();
})();
