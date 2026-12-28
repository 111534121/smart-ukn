// 網站導覽：每個帳號第一次登入時逐步介紹主要功能，可隨時跳過；之後由上方工具列的「🧭 導覽」再看一次。
// 看過與否存在帳號 (/api/campus/prefs 的 tour_seen)，換裝置登入也不會再跳出；未登入與訪客不自動開始。
// 另外還有「這次登入不再顯示」勾選框 (session_tour_dismiss)：只存在登入 session、不寫進帳號資料，
// 登出後會重設，用途是共用的示範帳號不會因為有人暫時關掉導覽，就害別的同學登入同一帳號也看不到。
// 結束 (完成或跳過) 時發出 window 事件 'ukn-tour-finished'。
// 前台 (index.html) 與行政人員後台 (staff-admin.html) 共用；後台用短導覽。

// 每一步：target 依序找第一個「看得到」的元素，都找不到就跳過這一步，步數只算真的會顯示的。
// - 沒有 target：置中說明；optionalTarget：找不到就置中 (不跳過)
// - open：顯示這一步之前先切到那一頁 (後台分頁)；needs：這支 API 可以讀才列 (實習彙整只有資管科科助看得到)
const MENU = '#mobileMenuBtn';  // 手機版：選單與工具列都在右上角 ☰
const ALL_BTN = ['#allServicesBtn', MENU];
const TOUR = {
    welcome: { title: '歡迎 👋', text: '花 30 秒認識這個網站。隨時可以按「跳過導覽」。' },
    search: { target: ['#homeSearch'], title: '智慧搜尋', text: '用一句話問就好。會先直接回答，再列出相關功能和官網公告。' },
    plan: { target: ['#megaNav [data-tab="tab-plan"]', MENU], title: '智慧選課', text: '推薦的課會先排到課表預覽，按確定才存。最後一步連到學校選課系統。' },
    today: { target: ['#homeDashboard'], title: '今天的重點', text: '今天的課、成績預警、畢業還差幾學分，登入後先看這裡。' },
    scholarship: { optionalTarget: ['#homeDashboard [data-tour="scholarship"]'], title: '獎學金自動比對', text: '依你的成績和身分，自動列出可以申請的獎學金，還有差一點就符合的。' },
    projects: { target: ALL_BTN, title: '專題與實習線上申請', text: '在「全部功能」的「專題審查」和「實習志願與履歷」。送出後老師線上簽核，不用跑紙本。' },
    bell: { target: ['#notificationBellBtn'], title: '通知', text: '申請進度、班導審核結果、截止提醒都在這裡。綁定 LINE 後，在 LINE 按「我的通知」也看得到。' },
    favs: { target: ['#megaNav [data-favs]', MENU], title: '常用功能', text: '在「全部功能」按功能旁邊的 ☆，就會放進「常用功能」。' },
    tools: { target: ['#topToolbar', MENU], title: '工具列', text: '全部功能、校園地圖、字級、深色模式、語言都在這裡。' },
    workbench: { target: ['#staffHome'], title: '今日工作台', text: '今天要簽核的申請、導師班提醒，登入後先看這裡。' },
    sign: { target: ['#homeAppReview', '#homeLeaveReview', '#staffHome'], title: '線上簽核', text: '學生的請假和線上申請，在首頁這裡同意或退回。' },
    internReview: { target: ALL_BTN, title: '實習志願審核', text: '在「全部功能」的「實習志願與履歷」。可以同意或退回，退回要寫意見。' },
    retake: { target: ALL_BTN, title: '選課輔導', text: '在「全部功能」的「我的導師班」。幫學生跑推薦選課，只看不存。' },
    childToday: { target: ['#homeDashboard'], title: '今天的重點', text: '孩子的課表、出缺勤、成績預警都在這裡。' },
    parentBell: { target: ['#notificationBellBtn'], title: '通知', text: '需要家長線上簽名的文件會在這裡通知。' },
    parentTools: { target: ['#topToolbar', MENU], title: '工具列', text: '字級、深色模式、語言都在這裡。' },
    map: { target: ['#topToolbar [data-tour="map"]', MENU], title: '校園地圖', text: '查大樓、教室、處室的位置。' },
    visitorAll: { target: ALL_BTN, title: '全部功能', text: '可以預約參觀、報名活動。' },
    login: { target: ['#loginLink', MENU], title: '登入', text: '登入後可以看課表、選課建議，還能線上申請。' },
    sysReview: { target: ['#homeDashboard'], title: '審核案件', text: '待審的申請、請假、獎助學金件數，點卡片就能辦。' },
    sysReport: { target: ALL_BTN, title: '統計報表', text: '在「全部功能」的「校務統計與決策建議」，可以匯出 CSV。' },
    internSummary: { open: 'internship', needs: '/api/internship/summary', target: ['#panel-internship'], title: '實習志願彙整', text: '班導同意後的志願會出現在這裡，可以匯出 CSV。' },
    internSites: { open: 'internship', needs: '/api/internship/summary', target: ['#panel-internship [data-tour="intern-sites"]', '#panel-internship'], title: '實習單位維護', text: '新增、修改實習單位。已經有學生填進志願的不能刪。' },
    end: { target: ['#tourReplayBtn', MENU], title: '導覽結束 🎉', text: '想再看一次，按「導覽」就可以（手機在右上角 ☰ 裡）。' },
};
const TOUR_BY_ROLE = {
    '學生': ['search', 'plan', 'today', 'scholarship', 'projects', 'bell', 'favs', 'tools'],
    '老師': ['search', 'workbench', 'sign', 'internReview', 'retake', 'bell', 'tools'],
    '家長': ['childToday', 'parentBell', 'parentTools'],
    '訪客': ['search', 'map', 'visitorAll', 'login'],
    '行政人員': ['search', 'workbench', 'bell', 'tools'],           // 留在前台的行政人員 (宿舍)
    '後台': ['internSummary', 'internSites', 'sysReview', 'sysReport'],  // 行政人員後台 (科助等)
};

window.siteTourActive = false;
let tourIndex = 0;
let tourSteps = [];
let tourEls = null;

function isTourBackend() { return typeof switchAdminCoreTab === 'function'; }

function tourUser() {
    if (isTourBackend()) return (typeof currentAdminUser !== 'undefined' && currentAdminUser) || {};
    return (typeof currentUser !== 'undefined' && currentUser) || {};
}

function isTourLoggedIn() {
    const role = tourUser().role;
    return !!role && role !== '訪客';
}

// 這個身分的全部步驟 (第一步歡迎、最後一步指「導覽」按鈕)
function tourStepsFor(role) {
    const keys = TOUR_BY_ROLE[role] || (['教職員', '管理員', '系統管理員', '內容管理人員', '處室承辦', '科助', '住宿管理員'].includes(role) ? TOUR_BY_ROLE['行政人員'] : TOUR_BY_ROLE['訪客']);
    return ['welcome', ...keys, 'end'].map(k => ({ key: k, ...TOUR[k] }));
}

function isVisible(el) {
    if (!el) return false;
    const r = el.getBoundingClientRect();
    return r.width > 0 && r.height > 0 && getComputedStyle(el).visibility !== 'hidden';
}

function findTourTarget(step) {
    const list = step.target || step.optionalTarget;
    if (!list) return null;
    for (const sel of list) {
        const el = document.querySelector(sel);
        if (isVisible(el)) return el;
    }
    return step.optionalTarget ? null : undefined; // 指定的目標看不到：略過這一步
}

// 步驟能不能顯示：要先切頁的 (open) 只要那一頁存在就算
function canShowStep(step) {
    if (step.open) return step.target.some(sel => document.querySelector(sel));
    return findTourTarget(step) !== undefined;
}

function buildTourElements() {
    const style = document.createElement('style');
    style.textContent = `
        .tour-root { position: fixed; inset: 0; z-index: 80; }
        .tour-dim { position: absolute; inset: 0; background: rgba(15,23,42,.6); }
        .tour-spot { position: absolute; border-radius: 6px; box-shadow: 0 0 0 9999px rgba(15,23,42,.6); outline: 3px solid #f97316; transition: all .25s ease; pointer-events: none; }
        .tour-card { position: absolute; width: min(22rem, calc(100vw - 2rem)); background: #fff; color: #0f172a; border-radius: 8px; padding: 1rem 1.1rem; box-shadow: 0 20px 40px rgba(0,0,0,.3); font-size: .875rem; }
        .tour-card h2 { font-weight: 700; font-size: 1rem; margin-bottom: .35rem; }
        .tour-card p { color: #475569; line-height: 1.6; }
        .tour-actions { display: flex; flex-wrap: wrap; align-items: center; gap: .5rem; margin-top: .9rem; }
        .tour-actions .tour-count { font-size: .75rem; color: #94a3b8; margin-right: auto; }
        .tour-btn { white-space: nowrap; border-radius: 4px; padding: .35rem .8rem; font-size: .8rem; font-weight: 600; }
        .tour-skip { color: #64748b; } .tour-skip:hover { color: #0f172a; text-decoration: underline; }
        .tour-prev { border: 1px solid #cbd5e1; } .tour-next { background: #003c9d; color: #fff; } .tour-next:hover { background: #002a6e; }
        .tour-nomore { display: flex; align-items: center; gap: .3rem; font-size: .75rem; color: #64748b; cursor: pointer; flex-basis: 100%; }
        .tour-nomore input { margin: 0; }
        html[data-theme="dark"] .tour-card { background: #1b2536; color: #f1f5f9; outline: 1px solid #405069; }
        html[data-theme="dark"] .tour-card p { color: #cbd5e1; }
        html[data-theme="dark"] .tour-card .tour-skip, html[data-theme="dark"] .tour-card .tour-nomore { color: #b6c2d2; }
        html[data-theme="dark"] .tour-card .tour-prev { border-color: #405069; color: #e2e8f0; }
        @media (prefers-reduced-motion: reduce) { .tour-spot { transition: none; } }
    `;
    const root = document.createElement('div');
    root.className = 'tour-root';
    root.innerHTML = `
        <div class="tour-dim"></div>
        <div class="tour-spot hidden"></div>
        <div class="tour-card" role="dialog" aria-modal="true" aria-labelledby="tourTitle" tabindex="-1">
            <h2 id="tourTitle"></h2>
            <p id="tourText" style="white-space: pre-line"></p>
            <div class="tour-actions">
                <label class="tour-nomore"><input type="checkbox" class="tour-nomore-check"> 這次登入不再顯示</label>
                <span class="tour-count"></span>
                <button type="button" class="tour-btn tour-skip">跳過導覽</button>
                <button type="button" class="tour-btn tour-prev">上一步</button>
                <button type="button" class="tour-btn tour-next">下一步</button>
            </div>
        </div>`;
    document.head.appendChild(style);
    document.body.appendChild(root);
    root.querySelector('.tour-skip').addEventListener('click', () => endSiteTour('skipped'));
    root.querySelector('.tour-prev').addEventListener('click', () => showTourStep(tourIndex - 1));
    root.querySelector('.tour-next').addEventListener('click', () => showTourStep(tourIndex + 1));
    root.querySelector('.tour-nomore-check').addEventListener('change', e => {
        // 勾選就立刻關掉，不用等按下其他按鈕；只存在這次登入 session，登出後重設 (不是永久跳過)
        if (e.target.checked) endSiteTour('dismissed-session');
    });
    return { root, style, dim: root.querySelector('.tour-dim'), spot: root.querySelector('.tour-spot'), card: root.querySelector('.tour-card') };
}

function positionTour() {
    const step = tourSteps[tourIndex];
    if (!step || !tourEls) return;
    const { spot, dim, card } = tourEls;
    const target = step.el && step.el.isConnected !== false && isVisible(step.el) ? step.el : findTourTarget(step);
    step.el = target;
    const vw = window.innerWidth, vh = window.innerHeight;
    if (!target) {
        spot.classList.add('hidden');
        dim.classList.remove('hidden');
        card.style.left = `${Math.max(16, (vw - card.offsetWidth) / 2)}px`;
        card.style.top = `${Math.max(16, (vh - card.offsetHeight) / 2)}px`;
        return;
    }
    const r = target.getBoundingClientRect();
    const pad = 6;
    dim.classList.add('hidden'); // 改由聚光框的陰影把其他地方變暗
    spot.classList.remove('hidden');
    Object.assign(spot.style, { left: `${r.left - pad}px`, top: `${r.top - pad}px`, width: `${r.width + pad * 2}px`, height: `${r.height + pad * 2}px` });
    // 卡片優先放在目標下方，空間不夠就放上方，再不夠就貼底
    const below = r.bottom + pad + 12, above = r.top - pad - 12 - card.offsetHeight;
    const top = below + card.offsetHeight <= vh - 8 ? below : above >= 8 ? above : vh - card.offsetHeight - 16;
    const left = Math.min(Math.max(16, r.left), vw - card.offsetWidth - 16);
    card.style.top = `${Math.max(8, Math.min(top, vh - card.offsetHeight - 8))}px`; // 再怎樣都不超出畫面
    card.style.left = `${left}px`;
}

function showTourStep(index) {
    if (!tourEls || index < 0) return;
    if (index >= tourSteps.length) return endSiteTour('done');
    tourIndex = index;
    const step = tourSteps[index];
    if (isTourBackend()) switchAdminCoreTab(step.open || 'dashboard');
    step.el = findTourTarget(step) || null;
    if (step.el) scrollToTourTarget(step.el);

    const { card } = tourEls;
    card.querySelector('#tourTitle').textContent = step.title;
    card.querySelector('#tourText').textContent = step.text;
    card.querySelector('.tour-count').textContent = `${index + 1} / ${tourSteps.length}`;
    card.querySelector('.tour-prev').classList.toggle('hidden', index === 0);
    const isLast = index === tourSteps.length - 1;
    card.querySelector('.tour-next').textContent = isLast ? '完成' : '下一步';
    card.querySelector('.tour-skip').classList.toggle('hidden', isLast);
    positionTour();
    card.focus({ preventScroll: true });
    // 切頁後內容是後來才載入的：載好再對準一次
    if (step.open) setTimeout(() => {
        if (!tourEls || tourSteps[tourIndex] !== step) return;
        step.el = findTourTarget(step) || null;
        if (step.el) scrollToTourTarget(step.el);
        positionTour();
    }, 900);
}

// 比畫面高的區塊對齊上緣 (扣掉固定頁首)，其他置中
function scrollToTourTarget(el) {
    if (el.getBoundingClientRect().height > window.innerHeight * 0.6) {
        const header = document.querySelector('.ukn-header')?.offsetHeight || 0;
        window.scrollTo({ top: Math.max(0, el.getBoundingClientRect().top + window.scrollY - header - 16) });
    } else el.scrollIntoView({ block: 'center', behavior: 'auto' });
}

function onTourKey(e) {
    if (e.key === 'Escape') endSiteTour('skipped');
    else if (e.key === 'ArrowRight') showTourStep(tourIndex + 1);
    else if (e.key === 'ArrowLeft') showTourStep(tourIndex - 1);
}

async function startSiteTour() {
    if (window.siteTourActive) return;
    window.siteTourActive = true;
    if (isTourBackend()) switchAdminCoreTab('dashboard');
    else if (typeof switchTab === 'function') switchTab('tab-home');
    let steps = tourStepsFor(isTourBackend() ? '後台' : tourUser().role || '訪客');
    const ok = {};
    for (const url of new Set(steps.map(s => s.needs).filter(Boolean))) ok[url] = await fetch(url).then(r => r.ok, () => false);
    steps = steps.filter(s => !s.needs || ok[s.needs]);
    // 剛登入時「今天的重點」「今日工作台」還在載入：最多等 3 秒，等到了才算步數
    for (let i = 0; i < 15 && !steps.every(canShowStep); i++) await new Promise(res => setTimeout(res, 200));
    tourSteps = steps.filter(canShowStep);
    tourEls = buildTourElements();
    document.addEventListener('keydown', onTourKey);
    window.addEventListener('resize', positionTour);
    window.addEventListener('scroll', positionTour, true);
    showTourStep(0);
}

function endSiteTour(result) {
    if (!window.siteTourActive) return;
    window.siteTourActive = false;
    if (isTourLoggedIn()) {
        // 'dismissed-session'：只關掉這次登入 (勾了「這次登入不再顯示」)，不寫永久的 tour_seen，
        // 這樣共用的示範帳號不會因為有人暫時關掉，就害別的同學登入同一帳號也看不到導覽
        const json = result === 'dismissed-session' ? { session_tour_dismiss: true } : { tour_seen: true };
        fetch('/api/campus/prefs', { method: 'PUT', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(json) }).catch(() => { /* 存不到就下次登入再出現一次 */ });
    }
    document.removeEventListener('keydown', onTourKey);
    window.removeEventListener('resize', positionTour);
    window.removeEventListener('scroll', positionTour, true);
    tourEls.root.remove();
    tourEls.style.remove();
    tourEls = null;
    if (isTourBackend()) switchAdminCoreTab('dashboard');
    window.scrollTo({ top: 0 });
    window.dispatchEvent(new Event('ukn-tour-finished'));
}

// 帳號第一次登入才自動開始；回傳 Promise<是否已開始>
async function maybeStartSiteTour() {
    if (!isTourLoggedIn()) return false;
    try {
        const res = await fetch('/api/campus/prefs');
        if (!res.ok) return false;
        const prefs = (await res.json()).data;
        if (prefs.tour_seen || prefs.session_tour_dismissed) return false;
    } catch (e) {
        return false; // 查不到是否看過時不自動跳出，避免每次都出現
    }
    startSiteTour();
    return true;
}
