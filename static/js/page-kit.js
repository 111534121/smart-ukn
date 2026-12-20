// 每一頁共用的小功能 (12/20 交辦五)：跳到主要內容、回到頂端、載入中骨架、資料更新日期、閒置自動登出。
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

// ---------- 閒置自動登出：15 分鐘沒操作跳提醒，再 2 分鐘沒動就登出；登入時勾了「記住我」(自己的電腦) 就不做 ----------
const IDLE_WARN_MS = 15 * 60 * 1000;
const IDLE_GRACE_MS = 2 * 60 * 1000;
const IDLE_KEY = 'ukn-last-activity';   // 同一個瀏覽器的分頁共用：任何一個分頁有在用就不算閒置
const IDLE_KEPT_KEY = 'ukn-idle-kept';  // 沒送出的內容只放在這個分頁 (sessionStorage)，不傳出去
const IDLE_KEPT_HOURS = 12;
const IDLE_PING_MS = 5 * 60 * 1000;     // 有在操作但很久沒呼叫伺服器 (例如一直在打字)：5 分鐘報到一次，伺服器才不會當成閒置

function idlePhase(now, last) {
    const idle = now - last;
    if (idle < IDLE_WARN_MS) return 'active';
    return idle < IDLE_WARN_MS + IDLE_GRACE_MS ? 'warn' : 'logout';
}

const PageKit = (() => {
    const savers = [];          // 各功能自己的草稿：登出前呼叫，回傳一句「存到哪裡」
    const typed = new Set();    // 使用者打過字的欄位
    let last = Date.now(), box = null, busy = false, timer = null;
    let known = null, remembered = false, pinged = Date.now();

    const readLast = () => { try { return Math.max(last, Number(localStorage.getItem(IDLE_KEY)) || 0); } catch (e) { return last; } };
    const touch = () => {
        const now = Date.now();
        if (now - last < 5000 && !box) return;
        last = now;
        try { localStorage.setItem(IDLE_KEY, String(now)); } catch (e) { /* 無痕模式：只算這個分頁 */ }
    };
    const who = async () => {
        const r = await (await fetch('/api/auth/me', { credentials: 'include' })).json();
        pinged = Date.now();
        remembered = !!(r.is_authenticated && r.remember);
        if (r.is_authenticated) known = r.user.username;
        return r.is_authenticated ? r.user.username : null;
    };

    const labelOf = el => (el.labels?.[0]?.textContent || el.getAttribute('aria-label') || el.placeholder || el.name || '欄位')
        .replace(/\s+/g, ' ').replace(/[*＊]/g, '').trim().slice(0, 40);
    const keepable = el => el.isConnected && !el.disabled && !el.readOnly
        && (el.tagName === 'TEXTAREA' || ['text', 'email', 'tel', 'url', 'number', 'date', 'time', 'datetime-local'].includes(el.type))
        && !/search|suggest|query|filter|otp|code/i.test(`${el.id} ${el.name}`) && el.value.trim();

    function collect() {
        return [...typed].filter(el => keepable(el) && !el.closest('[data-own-draft]'))
            .slice(0, 30).map(el => ({ label: labelOf(el), value: el.value.slice(0, 3000) }));
    }

    async function saveAll(user) {
        const notes = [];
        for (const fn of savers) {
            try { const n = await fn(); if (n) notes.push(n); } catch (e) { console.warn('草稿沒存成功', e); }
        }
        const items = collect();
        if (!notes.length && !items.length) return;
        try { sessionStorage.setItem(IDLE_KEPT_KEY, JSON.stringify({ user, at: Date.now(), notes, items })); } catch (e) { /* 存不了就算了 */ }
    }

    async function logout(user) {
        if (busy) return;
        busy = true;
        clearInterval(timer);
        await saveAll(user);
        window.idleLeaving = true;  // 讓「還沒儲存」的離開提醒不要擋住
        try { await fetch('/api/auth/logout', { method: 'POST', credentials: 'include' }); } catch (e) { /* 沒網路也要離開這一頁 */ }
        location.replace('/login?idle=1');
    }

    function hideWarning() {
        box?.el.remove();
        box?.focus?.focus?.();
        box = null;
    }

    function showWarning(user) {
        const el = document.createElement('div');
        el.id = 'idleWarning';
        el.innerHTML = `
            <div class="pk-card" role="alertdialog" aria-modal="true" aria-labelledby="idleTitle" aria-describedby="idleText">
                <h2 id="idleTitle">你還在嗎？</h2>
                <p id="idleText"><span>已經 15 分鐘沒有操作，為了保護你的資料，時間到會自動登出。</span></p>
                <p class="pk-count" aria-hidden="true"></p>
                <p class="pk-small">還沒送出的內容會先存好。</p>
                <div class="pk-actions"><button type="button" data-idle-out>現在登出</button><button type="button" data-idle-stay>繼續使用</button></div>
            </div>`;
        box = { el, user, focus: document.activeElement };
        // 有 <dialog> 開著時要放進去，不然會被蓋住、按不到
        ([...document.querySelectorAll('dialog[open]')].pop() || document.body).appendChild(el);
        const stay = () => { touch(); hideWarning(); };
        el.querySelector('[data-idle-stay]').addEventListener('click', stay);
        el.querySelector('[data-idle-out]').addEventListener('click', () => logout(user));
        el.addEventListener('keydown', e => {
            e.stopPropagation();
            if (e.key === 'Escape') { e.preventDefault(); stay(); }
            if (e.key === 'Tab') {
                e.preventDefault();
                const [a, b] = el.querySelectorAll('button');
                (document.activeElement === a ? b : a).focus();
            }
        });
        el.querySelector('[data-idle-stay]').focus();
    }

    async function check() {
        if (busy) return;
        // 開著線上會議時看別人講話不會動滑鼠，不算閒置
        if (document.querySelector('iframe[allow*="camera"]')) touch();
        const phase = idlePhase(Date.now(), readLast());
        if (phase === 'active') {
            if (box) hideWarning();
            if (known && !remembered && Date.now() - pinged > IDLE_PING_MS && readLast() > pinged) { pinged = Date.now(); who().catch(() => {}); }
            return;
        }
        if (!box) {
            busy = true;
            let user = null;
            const before = known;
            try { user = await who(); } catch (e) { busy = false; return; }  // 沒網路：下次再看
            busy = false;
            if (user && remembered) { touch(); return; }  // 勾了「記住我」：不提醒也不登出
            if (!user && before && phase === 'logout') return logout(before);  // 伺服器已經先登出 (電腦睡著)：草稿一樣要存
            if (!user) { touch(); return; }  // 沒登入不用登出，15 分鐘後再看一次
            if (idlePhase(Date.now(), readLast()) === 'active') return;
            if (phase === 'logout') return logout(user);  // 電腦睡著或手機切走太久，醒來直接登出
            showWarning(user);
        }
        if (phase === 'logout') return logout(box.user);
        const left = Math.max(0, Math.ceil((readLast() + IDLE_WARN_MS + IDLE_GRACE_MS - Date.now()) / 1000));
        box.el.querySelector('.pk-count').textContent = `${Math.floor(left / 60)}:${String(left % 60).padStart(2, '0')}`;
    }

    // 重新登入後：同一個人才把上次沒送出的內容拿出來，換人就刪掉
    async function showKept() {
        let kept = null;
        try { kept = JSON.parse(sessionStorage.getItem(IDLE_KEPT_KEY) || 'null'); } catch (e) { /* 格式壞了就當沒有 */ }
        if (!kept) return;
        let user = null;
        try { user = await who(); } catch (e) { return; }
        if (!user) return;
        sessionStorage.removeItem(IDLE_KEPT_KEY);
        if (user !== kept.user || Date.now() - kept.at > IDLE_KEPT_HOURS * 3600 * 1000) return;
        const el = document.createElement('div');
        el.id = 'idleKept';
        el.innerHTML = '<div class="pk-card" role="dialog" aria-modal="true" aria-labelledby="keptTitle"><h2 id="keptTitle">上次還沒送出的內容</h2><div class="pk-kept"></div><div class="pk-actions"><button type="button" data-idle-stay>關閉</button></div></div>';
        const list = el.querySelector('.pk-kept');
        (kept.notes || []).forEach(n => { const p = document.createElement('p'); p.textContent = n; list.append(p); });
        (kept.items || []).forEach(it => {
            const row = document.createElement('div');
            row.innerHTML = '<div class="pk-kept-head"><b></b><button type="button">複製</button></div><pre></pre>';
            row.querySelector('b').textContent = it.label;
            row.querySelector('pre').textContent = it.value;
            row.querySelector('button').addEventListener('click', async e => {
                try { await navigator.clipboard.writeText(it.value); e.target.textContent = '已複製'; }
                catch (err) { getSelection().selectAllChildren(row.querySelector('pre')); e.target.textContent = '已選取'; }
            });
            list.append(row);
        });
        const before = document.activeElement;
        const close = () => { el.remove(); before?.focus?.(); };
        el.querySelector('[data-idle-stay]').addEventListener('click', close);
        el.addEventListener('keydown', e => { if (e.key === 'Escape') { e.stopPropagation(); close(); } });
        document.body.appendChild(el);
        el.querySelector('[data-idle-stay]').focus();
    }

    function start() {
        touch();
        last = Date.now();
        try { localStorage.setItem(IDLE_KEY, String(last)); } catch (e) { /* 無痕模式 */ }
        // 提醒跳出來之後要按按鈕才算，滑鼠滑過不算
        ['pointerdown', 'pointermove', 'keydown', 'wheel', 'touchstart'].forEach(t =>
            window.addEventListener(t, () => { if (!box) touch(); }, { passive: true, capture: true }));
        document.addEventListener('input', e => { if (e.isTrusted && e.target.matches?.('input, textarea')) typed.add(e.target); }, true);
        document.addEventListener('submit', e => typed.forEach(el => { if (e.target.contains(el)) typed.delete(el); }), true);  // 送出過的不算
        timer = setInterval(check, 1000);
        document.addEventListener('visibilitychange', () => { if (!document.hidden) check(); });
        who().catch(() => {}).then(showKept);
    }

    return { start, check, collect, saveAll, showKept, onIdleSave: fn => savers.push(fn), typed };
})();

if (typeof document !== 'undefined' && document.addEventListener) {
    document.addEventListener('DOMContentLoaded', () => {
        setupSkipLink();
        setupBackToTop();
        fillDataDates();
        if (location.pathname !== '/login') PageKit.start();
    });
}
