// 智慧搜尋「回答卡」與搜尋框 (12/19 交辦二)：回答卡、猜你想知道、👍👎、自動完成、最近搜尋、常見搜尋
// 回答內容由後端 assistant/answer_card.py 依資料庫組好，這裡只負責畫面。依賴 index.html 的 escapeHtml、campus-shell.js 的 api。

const SEARCH_DISCLAIMER = '搜尋結果整理自學校公告與規章，實際規定以各處室最新公告為準。';
const RECENT_SEARCH_KEY = 'ukn-recent-searches';
const RECENT_SEARCH_MAX = 5;
const SUGGEST_MAX = 6;
const cardPlaces = [];  // 回答卡裡「在地圖上看」的地點，按鈕只帶編號

// ---------- 最近搜尋：只存在這台瀏覽器，不傳到伺服器 ----------
// 關懷轉介的字 (assistant/care.py 同一份，tests/test_care.py 會比對)：不存最近搜尋，打字建議也不送出去
const CARE_WORDS = ['壓力很大', '壓力好大', '壓力太大', '壓力超大', '撐不下去', '撐不住', '不想活', '活不下去', '想死', '自殺', '輕生',
    '自殘', '自傷', '傷害自己', '結束生命', '想不開', '想放棄', '好難過'];
const CARE_EXCLUDES = ['減輕', '年輕', '來自'];

function isCareText(text) {
    let t = String(text || '').replace(/\s/g, '');
    CARE_EXCLUDES.forEach(w => { t = t.split(w).join('□'); });
    return CARE_WORDS.some(w => t.includes(w));
}

function recentSearches() {
    try {
        const list = JSON.parse(localStorage.getItem(RECENT_SEARCH_KEY) || '[]');
        return Array.isArray(list) ? list.filter(x => typeof x === 'string' && x.trim() && !isCareText(x)).slice(0, RECENT_SEARCH_MAX) : [];
    } catch (e) { return []; }
}

function addRecentSearch(q) {
    const text = String(q || '').trim().slice(0, 200);
    if (!text || isCareText(text)) return;
    try { localStorage.setItem(RECENT_SEARCH_KEY, JSON.stringify([text, ...recentSearches().filter(x => x !== text)].slice(0, RECENT_SEARCH_MAX))); } catch (e) { /* 無痕模式 */ }
}

function clearRecentSearches() {
    try { localStorage.removeItem(RECENT_SEARCH_KEY); } catch (e) { /* 無痕模式 */ }
}

// ---------- 回答卡 ----------
const CARD_BTN = 'inline-flex items-center rounded bg-ukn-800 hover:bg-ukn-900 text-white font-semibold px-3.5 py-2 text-sm break-words text-left';

function cardActionHtml(a) {
    const label = escapeHtml(a.label || '');
    if (a.kind === 'place' && a.place) {
        const i = cardPlaces.push(a.place) - 1;
        return `<button type="button" onclick="assistantShowPlace(cardPlaces[${i}])" class="${CARD_BTN}">${label}</button>`;
    }
    if (a.kind === 'action') {
        const fn = { leave: 'cardOpenLeave()', linebind: 'openLineBindModal()' }[a.js];
        return fn ? `<button type="button" onclick="${fn}" class="${CARD_BTN}">${label}</button>` : '';
    }
    const url = String(a.url || '');
    if (!/^(https?:\/\/|\/)/.test(url)) return '';
    const external = /^https?:/.test(url);
    return `<a href="${escapeHtml(url)}" ${external ? 'target="_blank" rel="noopener noreferrer"' : ''} class="${CARD_BTN}">${label}${external ? ' ↗' : ''}</a>`;
}

function cardOpenLeave() {
    switchTab('tab-home');
    openLeaveModal();
}

// 回答卡和追問共用：第一句、步驟、細節、出處、按鈕
function cardBodyHtml(c, big) {
    const list = (items, tag, cls) => (items || []).length
        ? `<${tag} class="${cls} pl-5 space-y-1 text-sm text-slate-700 break-words">${items.map(x => `<li>${escapeHtml(x)}</li>`).join('')}</${tag}>` : '';
    const src = c.source && c.source.title ? `<p class="text-xs text-slate-500 break-words">出處：${/^https?:/.test(c.source.url || '')
        ? `<a href="${escapeHtml(c.source.url)}" target="_blank" rel="noopener noreferrer" class="text-ukn-700 underline">${escapeHtml(c.source.title)} ↗</a>` : escapeHtml(c.source.title)}</p>` : '';
    const actions = (c.actions || []).map(cardActionHtml).join('');
    return `
        <p class="${big ? 'text-lg sm:text-xl font-bold' : 'text-sm font-semibold'} text-slate-900 leading-relaxed break-words" data-card-first>${escapeHtml(c.first)}</p>
        ${list(c.steps, 'ol', 'list-decimal')}
        ${(c.groups || []).length ? cardGroupsHtml(c.groups) : list(c.lines, 'ul', 'list-disc')}
        ${src}
        ${actions ? `<div class="flex flex-wrap gap-2">${actions}</div>` : ''}`;
}

// 12/27 獎學金精簡版：依狀態分組、可以展開收起 (符合、差一點預設展開)；每項一行「簡稱 — 還差什麼」＋「去申請」，
// 點開看完整名稱和原因；看身分那組只列名稱，隱私說明放最後一行、字小一點
const CARD_SMALL_BTN = 'shrink-0 inline-flex items-center rounded bg-ukn-800 hover:bg-ukn-900 text-white font-semibold px-2 py-1 text-[11px] leading-none';

function cardApplyLink(a) {
    const url = String((a && a.url) || '');
    if (!/^(https?:\/\/|\/)/.test(url)) return '';
    const external = /^https?:/.test(url);
    return `<a href="${escapeHtml(url)}" ${external ? 'target="_blank" rel="noopener noreferrer"' : ''} class="${CARD_SMALL_BTN}" data-apply>${escapeHtml(a.label || '去申請')}${external ? ' ↗' : ''}</a>`;
}

function cardGroupsHtml(groups) {
    const arrow = cls => `<span class="shrink-0 text-slate-500 transition ${cls}" aria-hidden="true">▾</span>`;
    const item = x => `<li class="min-w-0" data-group-item>
        <details class="group/item">
            <summary class="cursor-pointer list-none flex items-center gap-1.5 px-2.5 py-2 text-[13px] text-slate-800">
                <span class="flex-1 min-w-0 truncate underline decoration-dotted decoration-slate-300 underline-offset-4" title="點開看完整名稱和原因"><span class="font-semibold">${escapeHtml(x.name)}</span>：${escapeHtml(x.why)}</span>
                ${cardApplyLink(x.apply)}</summary>
            <div class="px-2.5 pb-2.5 space-y-1 text-xs text-slate-600 break-words" data-item-detail>
                <p class="font-semibold text-slate-800">${escapeHtml(x.full)}</p>
                ${(x.details || []).map(d => `<p>${escapeHtml(d)}</p>`).join('')}
                ${(x.links || []).map(l => /^https?:/.test(l.url || '') ? `<a href="${escapeHtml(l.url)}" target="_blank" rel="noopener noreferrer" class="text-ukn-700 underline">${escapeHtml(l.label)} ↗</a>` : '').join('')}
            </div>
        </details></li>`;
    return `<div class="space-y-2 min-w-0" data-card-groups>${groups.map(g => `
        <details class="rounded border border-slate-200 min-w-0 group/grp" data-group="${escapeHtml(g.key)}" ${g.open ? 'open' : ''}>
            <summary class="cursor-pointer list-none px-3 py-2 flex items-center justify-between gap-2 text-sm font-bold text-slate-800 bg-slate-50 rounded">
                <span>${escapeHtml(g.title)} <span class="font-normal text-slate-500">${Number(g.count) || 0} 項</span></span>${arrow('group-open/grp:rotate-180')}</summary>
            ${g.names ? `<div class="px-3 py-2 space-y-1.5">
                    <p class="text-sm text-slate-800 leading-8 break-words" data-ident-links>${(g.links || g.names.map(n => ({ name: n }))).map(l =>
                        /^\/#scholarship-\d+$/.test(l.url || '') ? `<a href="${escapeHtml(l.url)}" class="inline-block py-0.5 text-ukn-700 underline underline-offset-4 decoration-ukn-300 hover:text-ukn-900">${escapeHtml(l.name)}</a>`
                            : escapeHtml(l.name)).join('<span class="text-slate-400">、</span>')}</p>
                    ${g.note ? `<p class="text-xs text-slate-500 break-words" data-privacy-note>${escapeHtml(g.note)}</p>` : ''}</div>`
                : `<ul class="divide-y divide-slate-100">${(g.items || []).map(item).join('')}</ul>`}
        </details>`).join('')}</div>`;
}

// 關懷轉介：放在最上面，語氣放軟；沒有 👍👎、不追問
function careCardHtml(care) {
    if (!care || !care.center) return '';
    const c = care.center, h = care.hotline;
    return `
        <section class="rounded-lg border border-emerald-300 bg-emerald-50 p-4 sm:p-5 space-y-3 min-w-0" data-care-card aria-label="可以找人聊聊">
            <p class="text-lg sm:text-xl font-bold text-slate-900 leading-relaxed break-words">${escapeHtml(care.first)}</p>
            <ul class="space-y-2 text-sm sm:text-base text-slate-800 leading-relaxed break-words">
                <li><span class="font-semibold">${escapeHtml(c.office)}</span>：${escapeHtml(c.location)}，<a href="tel:${escapeHtml(c.tel)}" class="text-ukn-800 underline font-semibold">${escapeHtml(c.phone)}</a></li>
                <li><span class="font-semibold">預約</span>：${escapeHtml(c.booking)}</li>
                <li><span class="font-semibold">緊急時</span>：${escapeHtml(h.name)} <a href="tel:${escapeHtml(h.phone)}" class="text-ukn-800 underline font-semibold">${escapeHtml(h.phone)}</a>（${escapeHtml(h.hours)}）</li>
            </ul>
        </section>`;
}

function answerCardHtml(c, feedback = true) {
    if (!c || !c.first) return '';
    const contact = c.contact && c.contact.office ? `<p class="border-t border-slate-200 pt-3 text-sm text-slate-600 break-words" data-card-contact>
            <span class="font-semibold text-slate-800">承辦單位</span> ${[c.contact.office, c.contact.location, c.contact.phone].filter(Boolean).map(escapeHtml).join('　')}</p>` : '';
    return `
        <section class="sm:rounded-lg sm:border border-ukn-300 sm:bg-white sm:p-5 space-y-3 min-w-0" data-answer-card="${escapeHtml(c.topic || '')}|${escapeHtml(c.type || '')}" aria-label="回答">
            ${c.comfort ? `<p class="rounded-lg bg-emerald-50 border border-emerald-200 px-3.5 py-2.5 text-sm sm:text-base text-emerald-900 leading-relaxed break-words" data-card-comfort>💚 ${escapeHtml(c.comfort)}</p>` : ''}
            ${cardBodyHtml(c, true)}
            ${(c.suggest || []).length ? `<div class="flex flex-wrap gap-2">${c.suggest.map(s => `<button type="button" data-q="${escapeHtml(s.q)}" onclick="askAssistant(this.dataset.q)"
                class="rounded-full border border-ukn-300 text-ukn-800 px-3 py-1.5 text-sm hover:bg-ukn-50 break-words text-left">${escapeHtml(s.label)}</button>`).join('')}</div>` : ''}
            ${(c.followups || []).length ? `<div class="space-y-1.5">
                <h3 class="text-sm font-bold text-slate-700">猜你想知道</h3>
                ${c.followups.map(f => `<details class="rounded border border-slate-200 group" data-followup>
                    <summary class="cursor-pointer list-none px-3 py-2.5 flex items-center justify-between gap-2 text-sm text-slate-800">
                        <span class="min-w-0 break-words">${escapeHtml(f.label)}</span><span class="shrink-0 text-slate-500 transition group-open:rotate-180" aria-hidden="true">▾</span></summary>
                    <div class="px-3 pb-3 space-y-2">${cardBodyHtml(f.card, false)}</div></details>`).join('')}</div>` : ''}
            ${contact}
        </section>
        ${!feedback ? '' : `<div class="flex flex-wrap items-center gap-2 text-sm text-slate-600" data-card-feedback>
            <span>這個回答有幫助嗎？</span>
            ${[['up', '👍', '有幫助'], ['down', '👎', '沒幫助']].map(([v, icon, name]) => `<button type="button" aria-label="${name}"
                data-topic="${escapeHtml(c.topic || '')}" data-type="${escapeHtml(c.type || '')}" onclick="sendCardFeedback(this, '${v}')"
                class="rounded border border-slate-300 bg-white px-3 py-1.5 hover:bg-slate-50">${icon}</button>`).join('')}
        </div>`}`;
}

async function sendCardFeedback(btn, vote) {
    const box = btn.closest('[data-card-feedback]');
    box.querySelectorAll('button').forEach(b => { b.disabled = true; });
    try {
        await api('/api/assistant/card-feedback', { json: { topic: btn.dataset.topic, type: btn.dataset.type, vote } });
        box.innerHTML = '<span role="status">謝謝回饋</span>';
    } catch (e) {
        box.querySelectorAll('button').forEach(b => { b.disabled = false; });
        if (typeof toast === 'function') toast(e.message, 'error');
    }
}

function searchDisclaimerHtml() {
    return `<p class="search-disclaimer text-slate-500" data-search-disclaimer>${SEARCH_DISCLAIMER}</p>`;
}

// ---------- 自動完成：打字出建議；沒打字時列最近搜尋。↑↓ 選、Enter 搜尋、Esc 關掉 ----------
function attachSearchSuggest(input, onPick) {
    if (!input || input.dataset.suggestReady) return;
    input.dataset.suggestReady = '1';
    const box = document.createElement('div');
    box.id = `${input.id}Suggest`;
    box.className = 'hidden absolute left-0 right-0 top-full z-30 mt-1 rounded border border-slate-300 bg-white shadow-lg overflow-hidden text-sm text-left';
    input.parentElement.appendChild(box);
    Object.entries({ role: 'combobox', 'aria-autocomplete': 'list', 'aria-expanded': 'false', 'aria-controls': box.id, autocomplete: 'off' })
        .forEach(([k, v]) => input.setAttribute(k, v));
    let items = [], active = -1, timer = null, seq = 0;

    const close = () => {
        items = []; active = -1; seq++;
        clearTimeout(timer);
        box.classList.add('hidden');
        input.setAttribute('aria-expanded', 'false');
        input.removeAttribute('aria-activedescendant');
    };
    const paint = () => {
        box.querySelectorAll('[role=option]').forEach((el, i) => {
            el.setAttribute('aria-selected', String(i === active));
            el.classList.toggle('bg-ukn-50', i === active);
        });
        if (active >= 0) input.setAttribute('aria-activedescendant', `${box.id}-${active}`);
        else input.removeAttribute('aria-activedescendant');
    };
    const pick = text => { close(); onPick(text); };
    const show = (list, recent) => {
        items = list.slice(0, SUGGEST_MAX); active = -1;
        if (!items.length) { close(); return; }
        box.innerHTML = `
            ${recent ? `<div class="flex items-center justify-between gap-2 px-3 py-1.5 text-xs text-slate-500 border-b border-slate-200"><span>最近搜尋</span>
                <button type="button" data-clear-recent class="text-ukn-700 underline py-1">清除</button></div>` : ''}
            <div role="listbox" aria-label="${recent ? '最近搜尋' : '搜尋建議'}">${items.map((t, i) =>
                `<div role="option" id="${box.id}-${i}" data-i="${i}" aria-selected="false" class="px-3 py-2.5 cursor-pointer hover:bg-ukn-50 text-slate-800 truncate">${escapeHtml(t)}</div>`).join('')}</div>`;
        box.classList.remove('hidden');
        input.setAttribute('aria-expanded', 'true');
    };
    const refresh = () => {
        clearTimeout(timer);
        const q = input.value.trim(), mine = ++seq;
        if (!q) { show(recentSearches(), true); return; }
        if (isCareText(q)) { close(); return; }  // 建議是用網址參數查的，會留在伺服器連線紀錄，所以不送
        timer = setTimeout(async () => {
            try {
                const res = await api(`/api/assistant/suggest?q=${encodeURIComponent(q)}`);
                if (mine === seq && document.activeElement === input) show((res.data || []).filter(x => x !== q), false);
            } catch (e) { if (mine === seq) close(); }
        }, 180);
    };
    input.addEventListener('focus', refresh);
    input.addEventListener('click', () => { if (box.classList.contains('hidden')) refresh(); });
    input.addEventListener('input', refresh);
    input.addEventListener('blur', () => setTimeout(close, 120));
    // capture：選了建議再按 Enter 時，先用建議的字，不要送出原本打到一半的字
    input.addEventListener('keydown', e => {
        if (e.isComposing || e.keyCode === 229) return;  // 注音選字中
        if (e.key === 'Enter') {
            if (active >= 0) { e.preventDefault(); e.stopImmediatePropagation(); pick(items[active]); } else close();
            return;
        }
        if (box.classList.contains('hidden')) return;
        if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {
            e.preventDefault();
            const n = items.length;
            active = e.key === 'ArrowDown' ? (active + 1) % n : (active <= 0 ? n : active) - 1;
            paint();
        } else if (e.key === 'Escape') {
            e.preventDefault(); e.stopPropagation(); close();
        }
    }, true);
    box.addEventListener('mousedown', e => {  // mousedown 比 blur 早，點得到
        e.preventDefault();
        if (e.target.closest('[data-clear-recent]')) { clearRecentSearches(); close(); return; }
        const el = e.target.closest('[data-i]');
        if (el) pick(items[Number(el.dataset.i)]);
    });
}

// ---------- 常見搜尋按鈕：後端依最近 30 天次數與身分排好 ----------
let popularSearches = null;
async function loadPopularSearches() {
    if (!popularSearches) {
        try { popularSearches = (await api('/api/assistant/popular')).data || []; } catch (e) { return []; }
    }
    return popularSearches;
}

async function renderPopularSearches(box, onPick) {
    if (!box) return;
    const list = await loadPopularSearches();
    if (!list.length) { box.innerHTML = ''; return; }
    box.innerHTML = '<span class="text-slate-600">常見：</span>' + list.map(p =>
        `<button type="button" data-q="${escapeHtml(p.q)}" class="border border-slate-300 rounded-full px-2.5 py-1 text-slate-700 hover:border-ukn-500 hover:text-ukn-800">${escapeHtml(p.label)}</button>`).join('');
    box.querySelectorAll('[data-q]').forEach(b => b.addEventListener('click', () => onPick(b.dataset.q)));
}
