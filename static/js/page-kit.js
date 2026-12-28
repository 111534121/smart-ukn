// 每一頁共用的小功能 (12/20 交辦五)：跳到主要內容、回到頂端、載入中骨架、資料更新日期。
// 放在 <head> (不加 defer)：各功能的程式要用 skeletonHtml()；畫面上的東西等 DOM 好了才加。樣式在 /css/page-kit.css。

// ---------- 載入中骨架 ----------
// kind：list (一列一列)、cards (卡片)、stats (數字方塊)、text (幾行字)
function skeletonHtml(kind = 'list', count = 3) {
    const block = (w, h) => `<span class="pk-skel" style="width:${w};height:${h}"></span>`;
    const one = {
        list: i => `<div class="pk-skel-row">${block(`${70 - (i % 3) * 12}%`, '14px')}${block(`${45 + (i % 2) * 15}%`, '10px')}</div>`,
        cards: () => `<div class="pk-skel-card">${block('60%', '16px')}${block('90%', '10px')}${block('75%', '10px')}</div>`,
        stats: () => `<div class="pk-skel-card">${block('50%', '10px')}${block('35%', '22px')}${block('70%', '10px')}</div>`,
        text: i => block(`${95 - i * 12}%`, '12px'),
    }[kind] || (() => '');
    return `<div class="pk-skel-box pk-skel-${kind}" role="status" aria-busy="true"><span class="pk-sr">載入中…</span>${Array.from({ length: count }, (_, i) => one(i)).join('')}</div>`;
}

// ---------- 跳到主要內容 ----------
function setupSkipLink(doc = document) {
    const main = doc.querySelector('main');
    if (!main || doc.getElementById('skipToMain')) return;
    const a = doc.createElement('a');
    a.id = 'skipToMain';
    a.href = '#main';
    a.textContent = '跳到主要內容';
    // 首頁用 #xxx 切分頁，這裡不能真的改網址
    a.addEventListener('click', e => {
        e.preventDefault();
        main.setAttribute('tabindex', '-1');
        main.focus({ preventScroll: true });
        main.scrollIntoView({ block: 'start' });
    });
    doc.body.prepend(a);
}

// ---------- 回到頂端：捲超過一個畫面才出現；捲到頁尾時往上讓，不蓋住頁尾連結 ----------
function backToTopState(scrollY, viewH, footerTop) {
    const overlap = Math.max(0, viewH - (footerTop ?? Infinity));
    return { show: scrollY > viewH, bottom: Math.min(20 + overlap, Math.max(20, viewH - 140)) };
}

function setupBackToTop() {
    const btn = document.createElement('button');
    btn.type = 'button';
    btn.id = 'backToTop';
    btn.hidden = true;
    btn.setAttribute('aria-label', '回到頂端');
    btn.title = '回到頂端';
    btn.innerHTML = '<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 19V5M6 11l6-6 6 6"/></svg>';
    btn.addEventListener('click', () => {
        const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
        window.scrollTo({ top: 0, behavior: calm ? 'auto' : 'smooth' });
        document.getElementById('skipToMain')?.focus({ preventScroll: true });
        document.activeElement?.blur();  // 鍵盤下一個 Tab 從頁首開始，不會掉回頁尾
    });
    document.body.appendChild(btn);
    let queued = false;
    const update = () => {
        queued = false;
        const footer = document.querySelector('footer');
        const s = backToTopState(window.scrollY, window.innerHeight, footer ? footer.getBoundingClientRect().top : undefined);
        const bar = document.getElementById('planConfirmBar');  // 推薦選課的「確定／取消」列固定在最下面
        btn.hidden = !s.show;
        btn.style.bottom = `${s.bottom + (bar ? bar.offsetHeight : 0)}px`;
    };
    const queue = () => { if (!queued) { queued = true; requestAnimationFrame(update); } };
    window.addEventListener('scroll', queue, { passive: true });
    window.addEventListener('resize', queue);
}

// ---------- 資料更新日期：<span data-updated="rules"></span>，日期由 /api/data-dates 從資料庫或資料檔讀 ----------
async function fillDataDates() {
    const spots = [...document.querySelectorAll('[data-updated]')];
    if (!spots.length) return;
    let dates = {};
    try { dates = (await (await fetch('/api/data-dates')).json()).data || {}; } catch (e) { return; }
    spots.forEach(el => {
        const d = dates[el.dataset.updated];
        if (!d) return;  // 查不到日期就不顯示，不猜
        el.className = 'pk-updated';
        el.innerHTML = '<span>資料更新：</span><time></time>';
        el.querySelector('time').textContent = d.replace(/-/g, '/');
    });
}

if (typeof document !== 'undefined' && document.addEventListener) {
    document.addEventListener('DOMContentLoaded', () => {
        setupSkipLink();
        setupBackToTop();
        fillDataDates();
    });
}
