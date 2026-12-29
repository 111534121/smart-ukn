// 智慧搜尋：口語提問 → 回答卡 (search-card.js) → 相關功能與官網公告 → 詳細搜尋結果。
// 依賴 campus-shell.js (api、tabLoaders) 與 index.html (escapeHtml、jumpToChecklist)。

const ASSISTANT_HISTORY_KEY = 'ukn-assistant-history';
const ASSISTANT_HISTORY_MAX = 10;
let assistantHistory = [];
let assistantBusy = false;

function assistantWho() {
    return (typeof currentUser !== 'undefined' && currentUser && currentUser.username) || '';
}

function loadAssistantHistory() {
    // 回答卡有個人資料：換人登入 (或登出) 就不顯示上一個人的紀錄
    try {
        const saved = JSON.parse(sessionStorage.getItem(ASSISTANT_HISTORY_KEY) || 'null');
        assistantHistory = saved && saved.who === assistantWho() && Array.isArray(saved.items) ? saved.items : [];
    } catch (e) { assistantHistory = []; }
}

function saveAssistantHistory() {
    const items = assistantHistory.filter(a => !a.care && !isCareText(a.question));  // 關懷轉介的搜尋不存
    try { sessionStorage.setItem(ASSISTANT_HISTORY_KEY, JSON.stringify({ who: assistantWho(), items: items.slice(0, ASSISTANT_HISTORY_MAX) })); } catch (e) { /* 無痕模式 */ }
}

async function loadAssistant() {
    loadAssistantHistory();
    document.getElementById('assistantBody').innerHTML = `
        <form id="assistantForm" class="space-y-2">
            <label for="assistantInput" class="sr-only">你的問題</label>
            <div class="flex flex-col sm:flex-row gap-2">
                <div class="relative flex-1 min-w-0"><textarea id="assistantInput" rows="2" maxlength="200" placeholder="例如：我發燒兩天沒去上課，要怎麼請假？"
                    class="w-full border border-slate-300 rounded px-3 py-2 text-sm resize-y focus:outline-none focus:ring-2 focus:ring-ukn-500"></textarea></div>
                <button id="assistantSubmit" class="sm:self-stretch bg-ukn-800 hover:bg-ukn-900 text-white font-bold rounded px-5 py-2 text-sm whitespace-nowrap">詢問</button>
            </div>
            ${searchDisclaimerHtml()}
            <div id="assistantPopular" class="flex flex-wrap items-center gap-1.5 text-xs"></div>
        </form>
        <div id="assistantAnswers" class="space-y-4 mt-4" aria-live="polite"></div>
        <details id="assistantBrowse" class="rounded border border-slate-200">
            <summary class="cursor-pointer list-none px-4 py-3 flex items-center justify-between gap-2">
                <span class="font-semibold text-sm text-slate-800">📚 瀏覽全部規章與申辦流程</span>
                <span class="text-xs text-slate-400 transition" id="assistantBrowseArrow">▾</span>
            </summary>
            <div id="assistantBrowseBody" class="px-4 pb-4 text-sm text-slate-500">${skeletonHtml('list', 4)}</div>
        </details>`;
    const input = document.getElementById('assistantInput');
    document.getElementById('assistantForm').addEventListener('submit', e => { e.preventDefault(); askAssistant(input.value); });
    input.addEventListener('keydown', e => {
        if (e.key === 'Enter' && !e.shiftKey && !e.isComposing) { e.preventDefault(); askAssistant(input.value); }
    });
    attachSearchSuggest(input, askAssistant);
    renderPopularSearches(document.getElementById('assistantPopular'), askAssistant);
    document.getElementById('assistantBrowse').addEventListener('toggle', loadAssistantBrowseOnce);
    renderAssistantAnswers();
}

// 瀏覽全部規章與申辦流程 (併入自「AI 智慧校規」的 /api/campus/rules/tree 分類瀏覽；
// 不找也能逛，第一次展開才載入，不用先打字)
let assistantBrowseTree = null;
let assistantBrowseLoaded = false;

async function loadAssistantBrowseOnce() {
    if (!document.getElementById('assistantBrowse').open || assistantBrowseLoaded) return;
    assistantBrowseLoaded = true;
    const body = document.getElementById('assistantBrowseBody');
    try {
        assistantBrowseTree = await api('/api/campus/rules/tree');
    } catch (e) {
        body.innerHTML = '<p class="text-rose-600">載入失敗，請稍後再試。</p>';
        return;
    }
    renderAssistantBrowse();
}

function renderAssistantBrowse() {
    const body = document.getElementById('assistantBrowseBody');
    const { categories = [], processes = [] } = assistantBrowseTree || {};
    const byOffice = {};
    processes.forEach(p => { (byOffice[p.office] = byOffice[p.office] || []).push(p); });
    body.innerHTML = `
        <div class="space-y-4">
            <div>
                <div class="text-xs font-bold text-slate-600 mb-2">依分類看規章</div>
                <div class="space-y-2">${categories.map(c => `
                    <details class="rounded border border-slate-200">
                        <summary class="cursor-pointer list-none px-3 py-2 text-sm font-semibold text-slate-800">${escapeHtml(c.icon)} ${escapeHtml(c.name)} <span class="text-[11px] text-slate-400 font-normal">${c.rules.length}</span></summary>
                        <div class="px-3 pb-3 grid grid-cols-1 sm:grid-cols-2 gap-2">${c.rules.map(r => `
                            <button type="button" data-browse-rule="${Number(r.kb_id)}" class="text-left rounded border border-slate-200 bg-white px-3 py-2 hover:border-ukn-400">
                                <div class="text-sm font-semibold text-slate-900">${escapeHtml(r.title)}</div>
                                <div class="text-[11px] text-slate-500">${escapeHtml(r.subcategory || '')}${r.checklist ? ' · 有申辦流程' : ''}</div>
                            </button>`).join('')}</div>
                    </details>`).join('') || '<p class="text-xs text-slate-500">目前沒有規章資料。</p>'}</div>
            </div>
            <div>
                <div class="text-xs font-bold text-slate-600 mb-2">依處室看申辦流程</div>
                <div class="space-y-2">${Object.entries(byOffice).map(([office, list]) => `
                    <details class="rounded border border-slate-200">
                        <summary class="cursor-pointer list-none px-3 py-2 text-sm font-semibold text-slate-800">${escapeHtml(office)} <span class="text-[11px] text-slate-400 font-normal">${list.length}</span></summary>
                        <div class="px-3 pb-3 space-y-2">${list.map(assistantBrowseFlowHtml).join('')}</div>
                    </details>`).join('') || '<p class="text-xs text-slate-500">目前沒有申辦流程資料。</p>'}</div>
            </div>
        </div>
        <div id="assistantBrowseRuleDetail" class="mt-3"></div>`;
    body.querySelectorAll('[data-browse-rule]').forEach(btn => btn.addEventListener('click', () => {
        const rule = categories.flatMap(c => c.rules).find(r => r.kb_id === Number(btn.dataset.browseRule));
        showAssistantBrowseRule(rule);
    }));
}

function showAssistantBrowseRule(rule) {
    if (!rule) return;
    const box = document.getElementById('assistantBrowseRuleDetail');
    box.innerHTML = `
        <div class="rounded border border-ukn-200 bg-ukn-50 p-4 space-y-2 text-sm">
            <div class="font-bold text-slate-900">${escapeHtml(rule.title)} <span class="text-[11px] font-normal text-slate-500">${escapeHtml(rule.category_name || '')}${rule.subcategory ? ` · ${escapeHtml(rule.subcategory)}` : ''}</span></div>
            <p class="text-slate-700 whitespace-pre-line">${escapeHtml(rule.content || '')}</p>
            <p class="text-[11px] text-slate-500">${rule.source_doc ? `出處：${escapeHtml(rule.source_doc)}${rule.source_page ? ` 第 ${escapeHtml(String(rule.source_page))} 頁` : ''}` : ''}
                ${rule.source_url ? ` <a href="${escapeHtml(rule.source_url)}" target="_blank" rel="noopener noreferrer" class="text-ukn-700 hover:underline">原文 ↗</a>` : ''}</p>
            ${rule.checklist ? assistantBrowseFlowHtml(rule.checklist) : ''}
        </div>`;
    box.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
}

// tree()/rule_card() 回傳的流程資料形狀 (item_id/business_name/office/office_location/office_hours/
// contact_phone/required_docs[]/steps[]/form_download_url/system_url[/deadline])，跟 /api/assistant/ask
// 回傳給 renderAssistantFlow() 的形狀不同 (那邊是 category_name/deadline_week_info/required_docs 字串)，所以另外寫一個。
function assistantBrowseFlowHtml(p) {
    const links = [
        p.form_download_url ? `<a href="${escapeHtml(p.form_download_url)}" class="text-ukn-700 hover:underline">⬇️ 下載表單</a>` : '',
        p.system_url ? `<a href="${escapeHtml(p.system_url)}" target="_blank" rel="noopener noreferrer" class="text-ukn-700 hover:underline">🔗 線上系統 ↗</a>` : '',
        p.item_id ? `<button type="button" onclick="jumpToChecklist(${Number(p.item_id)})" class="text-ukn-700 hover:underline">📝 開啟流程卡 (可勾選進度)</button>` : ''
    ].filter(Boolean).join('');
    return `
        <details class="rounded border border-slate-200 group">
            <summary class="cursor-pointer list-none px-3 py-2 flex items-center justify-between gap-2">
                <span class="font-semibold text-sm text-slate-900">${escapeHtml(p.business_name)} <span class="text-xs font-normal text-slate-500">${escapeHtml(p.office || '')}</span></span>
                <span class="text-xs text-slate-400 group-open:rotate-180 transition">▾</span>
            </summary>
            <div class="px-3 pb-3 space-y-2 text-sm">
                <ol class="list-decimal pl-5 space-y-1 text-slate-700">${(p.steps || []).map(s => `<li>${escapeHtml(s)}</li>`).join('')}</ol>
                ${p.required_docs && p.required_docs.length ? `<p class="text-xs"><span class="font-semibold text-slate-700">要準備：</span>${p.required_docs.map(escapeHtml).join('、')}</p>` : ''}
                <p class="text-xs text-slate-600">📍 ${escapeHtml(p.office_location || '')}　☎️ ${escapeHtml(p.contact_phone || '')}${p.office_hours ? `　🕘 ${escapeHtml(p.office_hours)}` : ''}</p>
                ${p.deadline ? `<p class="text-xs text-amber-800">⏰ 受理期間：${escapeHtml(p.deadline)}</p>` : ''}
                ${links ? `<div class="flex flex-wrap gap-x-4 gap-y-1 text-xs pt-1">${links}</div>` : ''}
            </div>
        </details>`;
}

async function askAssistant(question) {
    question = String(question || '').trim();
    if (!question || assistantBusy) return;
    assistantBusy = true;
    addRecentSearch(question);
    const btn = document.getElementById('assistantSubmit');
    btn.disabled = true;
    btn.textContent = '查詢中…';
    document.getElementById('assistantAnswers').insertAdjacentHTML('afterbegin',
        `<div id="assistantPending" class="rounded border border-slate-200 p-4">${skeletonHtml('text', 4)}</div>`);
    try {
        const data = await api('/api/assistant/ask', { json: { question } });
        assistantHistory.unshift(data);
        saveAssistantHistory();
        document.getElementById('assistantInput').value = '';
    } catch (e) {
        assistantHistory.unshift({ question, error: e.message });
    } finally {
        assistantBusy = false;
        btn.disabled = false;
        btn.textContent = '詢問';
        renderAssistantAnswers();
    }
}

// ---------- 搜尋字標亮：回答、流程、規章、期限、地點裡出現搜尋的字就用黃底標出來 ----------
// 標「自己打的字」(去掉怎麼、申請…這類贅字) 與系統理解到的短關鍵詞 (例：獎金 → 獎勵)；太長的正式名稱不標，整段變黃反而看不出重點
const HL_FILLER = /請問|我要|我想|想要|如何|怎麼辦|怎麼|怎樣|要怎|哪裡|在哪|可以|需要|什麼|申請|辦理|[的了嗎呢吧要辦去找？?！!，,。.\s]/g;
let assistantHlTerms = [];

function assistantHighlightTerms(a) {
    const core = String(a.question || '').replace(HL_FILLER, '');
    const terms = [core, ...(a.understood_as || [])]
        .map(t => String(t || '').trim())
        // 只打一個中文字 (例如找老師打「謝」) 也標；其他關鍵詞要 2 個字以上，避免整段都是黃的
        .filter((t, i) => (t.length >= 2 || (i === 0 && /^[\u4e00-\u9fff]$/.test(t))) && t.length <= 6 && !/^(amp|lt|gt|quot)$/i.test(t));
    // 長的先比，「學生獎勵」不會先被「獎勵」切開
    return [...new Set(terms)].sort((x, y) => y.length - x.length);
}

function hl(text) {
    const safe = escapeHtml(text);
    if (!assistantHlTerms.length || !safe) return safe;
    const re = new RegExp(assistantHlTerms.map(t => escapeHtml(t).replace(/[.*+?^${}()|[\]\\]/g, '\\$&')).join('|'), 'gi');
    return safe.replace(re, m => `<mark class="search-hit">${m}</mark>`);
}

function renderAssistantFlow(f, open) {
    const links = [
        f.form_download_url ? `<a href="${escapeHtml(f.form_download_url)}" class="text-ukn-700 hover:underline">⬇️ 下載表單</a>` : '',
        f.system_url ? `<a href="${escapeHtml(f.system_url)}" target="_blank" rel="noopener noreferrer" class="text-ukn-700 hover:underline">🔗 線上系統 ↗</a>` : '',
        f.item_id ? `<button type="button" onclick="jumpToChecklist(${Number(f.item_id)})" class="text-ukn-700 hover:underline">📝 開啟流程卡 (可勾選進度)</button>` : ''
    ].filter(Boolean).join('');
    return `
        <details class="rounded border border-slate-200 group" ${open ? 'open' : ''}>
            <summary class="cursor-pointer list-none px-3 py-2 flex items-center justify-between gap-2">
                <span class="font-semibold text-sm text-slate-900">${hl(f.business_name)} <span class="text-xs font-normal text-slate-500">${escapeHtml(f.category_name || '')}</span> ${applyMethodBadge(splitApplyInfo(f.required_docs).method)}</span>
                <span class="text-xs text-slate-400 group-open:rotate-180 transition">▾</span>
            </summary>
            <div class="px-3 pb-3 space-y-2 text-sm">
                <ol class="list-decimal pl-5 space-y-1 text-slate-700">${f.steps.map(s => `<li>${hl(s)}</li>`).join('')}</ol>
                ${splitApplyInfo(f.required_docs).rest ? `<p class="text-xs whitespace-pre-line"><span class="font-semibold text-slate-700">要準備：</span>${hl(splitApplyInfo(f.required_docs).rest)}</p>` : ''}
                <p class="text-xs text-slate-600">📍 ${escapeHtml(f.office_location || '')}　☎️ ${escapeHtml(f.contact_phone || '')}${f.office_hours ? `　🕘 ${escapeHtml(f.office_hours)}` : ''}</p>
                ${f.deadline_week_info ? `<p class="text-xs text-amber-800">⏰ 受理期間：${escapeHtml(f.deadline_week_info)}</p>` : ''}
                ${links ? `<div class="flex flex-wrap gap-x-4 gap-y-1 text-xs pt-1">${links}</div>` : ''}
            </div>
        </details>`;
}

// ---------- 整理頁：搜尋後先列出分好類的相關項目 (每項是連結，字放大)，詳細搜尋結果收在下面 ----------
const DIGEST_KIND_TONE = { '本站': 'border-ukn-300 text-ukn-800 bg-ukn-50', '官網': 'border-slate-300 text-slate-600 bg-white', '處室': 'border-amber-300 text-amber-900 bg-amber-50' };

function assistantDigestHtml(d, underCard = false) {
    const safeUrl = u => /^(https?:\/\/|\/)/.test(String(u || '')) ? u : '';
    return `
        <section class="space-y-4" aria-label="整理好的相關項目">
            <div>
                ${underCard ? '' : `<h3 class="text-sm sm:text-base font-bold text-slate-800 break-words">${escapeHtml(d.title)}</h3>`}
                ${d.note ? `<p class="mt-1 text-sm sm:text-base text-slate-700 leading-relaxed break-words">${escapeHtml(d.note)}</p>` : ''}
            </div>
            ${d.groups.map(g => `
                <details class="digest-group group rounded border border-slate-200 bg-slate-50/60">
                    <summary class="cursor-pointer list-none flex items-center justify-between gap-3 px-3.5 py-3 hover:bg-ukn-50 rounded">
                        <h4 class="text-sm sm:text-base font-bold text-ukn-900 break-words">${escapeHtml(g.name)}
                            <span class="text-xs font-normal text-slate-500">${g.items.length} 項</span></h4>
                        <span class="shrink-0 w-7 h-7 rounded-full border border-slate-300 bg-white flex items-center justify-center text-slate-600 transition-transform group-open:rotate-180" aria-hidden="true">▾</span>
                    </summary>
                    <div class="space-y-2 px-3.5 pb-3.5">
                    ${g.desc ? `<p class="text-sm text-slate-600 break-words">${escapeHtml(g.desc)}</p>` : ''}
                    <ul class="grid grid-cols-1 md:grid-cols-2 gap-2">${g.items.map(it => {
                        const url = safeUrl(it.url);
                        const external = /^https?:/.test(url);
                        return `<li class="min-w-0"><a href="${escapeHtml(url)}" ${external ? 'target="_blank" rel="noopener noreferrer"' : ''}
                            class="flex items-start gap-3 rounded border border-slate-200 bg-white px-3.5 py-3 min-h-12 hover:border-ukn-400 hover:bg-ukn-50 transition">
                            <span class="min-w-0 flex-1">
                                <span class="block text-base font-semibold text-ukn-900 break-words">${hl(it.title)}${external ? ' <span class="text-xs font-normal text-slate-500">↗</span>' : ''}</span>
                                ${it.desc ? `<span class="block text-sm text-slate-600 leading-relaxed break-words">${hl(it.desc)}</span>` : ''}
                            </span>
                            <span class="shrink-0 text-[11px] font-semibold border rounded px-1.5 py-0.5 ${DIGEST_KIND_TONE[it.kind] || DIGEST_KIND_TONE['官網']}">${escapeHtml(it.kind)}</span>
                        </a></li>`;
                    }).join('')}</ul>
                    </div>
                </details>`).join('')}
            ${(d.related || []).length ? `<div class="flex flex-wrap items-center gap-2 text-sm">
                <span class="text-slate-600">也可能要找：</span>
                ${d.related.map(r => `<button type="button" data-q="${escapeHtml(r.q)}" onclick="askAssistant(this.dataset.q)"
                    class="rounded-full border border-ukn-300 text-ukn-800 px-3 py-1.5 hover:bg-ukn-50 break-words">${escapeHtml(r.label)} →</button>`).join('')}
            </div>` : ''}
        </section>`;
}

function renderAssistantAnswers() {
    const box = document.getElementById('assistantAnswers');
    if (!box) return;
    if (!assistantHistory.length) {
        box.innerHTML = '<div class="p-6 text-center text-sm text-slate-500 bg-slate-50 rounded border border-slate-200">輸入你的狀況，或點上方的常見搜尋。</div>';
        return;
    }
    cardPlaces.length = 0;
    box.innerHTML = assistantHistory.map((a, i) => {
        assistantHlTerms = a.error ? [] : assistantHighlightTerms(a);
        if (a.error) {
            return `<article class="rounded border border-rose-200 bg-rose-50 p-4 text-sm"><div class="font-semibold text-slate-900 mb-1">🙋 ${escapeHtml(a.question)}</div><p class="text-rose-700">${escapeHtml(a.error)}</p></article>`;
        }
        if (a.care && !a.card) {  // 關懷轉介、沒有另外問別的事：只放輔導資訊
            return `<article class="rounded border border-slate-200 p-3.5 sm:p-4 space-y-3 min-w-0"><div class="font-semibold text-slate-900 break-words">🙋 ${escapeHtml(a.question)}</div>${careCardHtml(a.care)}</article>`;
        }
        const detail = `
                <div>
                    <div class="space-y-1 min-w-0">
                        <p class="text-sm text-slate-800 leading-relaxed whitespace-pre-line">${hl(a.answer)}</p>
                        <p class="text-[11px] text-slate-400">${a.mode === 'claude' ? '由 Claude 依資料庫內容整理' : '資料庫比對結果'}${a.understood_as.length ? `・理解為：${a.understood_as.map(escapeHtml).join('、')}` : ''}</p>
                    </div>
                </div>
                ${(a.places || []).length ? `<div class="space-y-1.5"><h3 class="text-xs font-bold text-slate-600">📍 地點（${a.places.length}）</h3>${a.places.map(p => `
                    <div class="flex items-center justify-between gap-2 text-xs rounded bg-emerald-50 border border-emerald-200 px-3 py-2">
                        <div class="min-w-0"><span class="font-semibold text-slate-900">${hl(p.name)}</span>
                            <span class="text-[10px] text-slate-500 border border-slate-200 rounded px-1 ml-1">${escapeHtml(p.type)}</span>
                            <div class="text-slate-600">${escapeHtml(p.where)}</div></div>
                        <button type="button" onclick="assistantShowPlace(${escapeHtml(JSON.stringify(p))})" class="shrink-0 px-2 py-1 rounded bg-emerald-700 text-white font-semibold hover:bg-emerald-800">在地圖上看 →</button>
                    </div>`).join('')}</div>` : ''}
                ${(a.dates || []).length ? `<div class="space-y-1.5"><h3 class="text-xs font-bold text-slate-600">📅 相關期限</h3>${a.dates.map(d => `
                    <div class="flex items-center justify-between gap-2 text-xs rounded bg-amber-50 border border-amber-200 px-3 py-2">
                        <div class="min-w-0"><span class="font-semibold text-slate-900">${hl(d.title)}</span>
                            <div class="text-slate-600">${escapeHtml(d.start_date === d.end_date ? d.end_date : `${d.start_date} ～ ${d.end_date}`)}・<span class="${d.status.startsWith('進行中') || d.status === '今天截止' ? 'text-rose-700 font-semibold' : ''}">${escapeHtml(d.status)}</span>${d.office ? `・${escapeHtml(d.office)}` : ''}</div></div>
                        ${d.url ? `<a href="${escapeHtml(d.url)}" target="_blank" rel="noopener noreferrer" class="shrink-0 px-2 py-1 rounded bg-amber-600 text-white font-semibold hover:bg-amber-700">去辦理 ↗</a>` : ''}
                    </div>`).join('')}</div>` : ''}
                ${a.flows.length ? `<div class="space-y-2"><h3 class="text-xs font-bold text-slate-600">相關申請步驟</h3>${a.flows.map((f, j) => renderAssistantFlow(f, i === 0 && j === 0)).join('')}</div>` : ''}
                ${a.rules.some(r => r.feature) ? `<div class="space-y-1.5"><h3 class="text-xs font-bold text-slate-600">本站可以辦的功能</h3>${a.rules.filter(r => r.feature).map(r => `
                    <a href="${escapeHtml(r.url)}" class="block text-xs rounded bg-ukn-50 border border-ukn-200 px-3 py-2 hover:bg-ukn-100"><span class="font-semibold text-ukn-800">${hl(r.title)} →</span>
                        <p class="text-slate-600 mt-0.5">${hl(r.excerpt)}</p></a>`).join('')}</div>` : ''}
                ${a.rules.some(r => !r.feature) ? `<div class="space-y-1.5"><h3 class="text-xs font-bold text-slate-600">相關規章</h3>${a.rules.filter(r => !r.feature).map(r => `
                    <div class="flex items-center justify-between gap-2 text-xs rounded bg-slate-50 border border-slate-200 px-3 py-2">
                        <div class="min-w-0"><span class="font-semibold text-slate-900">${hl(r.title)}</span>
                            ${r.doc_name && r.doc_name !== r.title ? `<span class="text-[10px] text-slate-500 border border-slate-200 rounded px-1 ml-1">《${escapeHtml(r.doc_name)}》${r.page > 1 ? ` 第 ${escapeHtml(r.page)} 頁` : ''}</span>` : ''}
                            <div class="text-slate-600">${hl(r.excerpt)}</div></div>
                        ${r.url ? `<a href="${escapeHtml(r.url)}" target="_blank" rel="noopener noreferrer" class="shrink-0 px-2 py-1 rounded bg-ukn-800 text-white font-semibold hover:bg-ukn-900">${/\.pdf($|\?)/i.test(r.url) ? '看 PDF' : '打開原文'} ↗</a>` : ''}
                    </div>`).join('')}</div>` : ''}
                ${a.contacts.length ? `<div class="space-y-2 rounded border border-amber-200 bg-amber-50 p-3">
                    <h3 class="text-xs font-bold text-amber-900">🙋 轉交承辦處室</h3>
                    ${a.office_suggested ? `<div class="rounded bg-white border border-amber-300 px-3 py-2 text-sm">
                        <div class="font-semibold text-slate-900">建議洽詢：${escapeHtml(a.contacts[0].office)}</div>
                        <div class="text-xs text-slate-600">📍 ${escapeHtml(a.contacts[0].location)}　☎️ ${escapeHtml(a.contacts[0].phone)}</div>
                        <div class="text-[11px] text-slate-500">承辦：${escapeHtml(a.contacts[0].business)}</div></div>` : ''}
                    <details ${a.office_suggested ? '' : 'open'}><summary class="cursor-pointer text-xs text-amber-900">${a.office_suggested ? '其他處室' : '可以洽詢的處室'}</summary>
                        ${a.contacts.slice(a.office_suggested ? 1 : 0).map(c => `<div class="text-xs text-slate-600 mt-1">${escapeHtml(c.office)}：${escapeHtml(c.location)}，${escapeHtml(c.phone)}（${escapeHtml(c.business)}）</div>`).join('')}</details>
                    <div class="flex flex-wrap gap-2 text-xs">
                        <a href="#checklist" class="px-2 py-1 rounded bg-white border border-amber-300 text-amber-900 hover:bg-amber-100">看全部申辦流程 →</a>                    </div>
                    <p class="text-[11px] text-slate-500">這個問題已記錄下來，管理員會補上答案；也可以換個說法再問一次。</p></div>` : ''}`;
        return `
            <article class="rounded border ${i === 0 ? 'border-ukn-300' : 'border-slate-200'} p-3.5 sm:p-4 space-y-3 min-w-0">
                <div class="font-semibold text-slate-900 break-words">🙋 ${escapeHtml(a.question)}</div>
                ${careCardHtml(a.care)}
                ${answerCardHtml(a.card, !a.care)}
                ${a.card ? '<h2 class="pt-2 text-base font-bold text-slate-900" data-digest-heading>相關功能與官網公告</h2>' : ''}
                ${a.digest || a.card ? `${a.digest ? assistantDigestHtml(a.digest, !!a.card) : ''}
                    <details class="rounded border border-slate-200 bg-slate-50">
                        <summary class="cursor-pointer select-none px-3 py-2.5 text-sm font-semibold text-slate-700">看詳細搜尋結果（規章原文、申辦步驟、期限）</summary>
                        <div class="px-3 pb-3 space-y-3">${detail}</div>
                    </details>` : detail}
            </article>`;
    }).join('');
    assistantHlTerms = [];
}

// 智慧搜尋找到的地點 → 切到校園地圖並標出那棟建築 (教室、處室、老師用地圖搜尋列出細節)
async function assistantShowPlace(place) {
    switchTab('tab-map');
    if (typeof mapData === 'undefined' || !mapData) await loadMap();
    const input = document.getElementById('mapSearch');
    if (input) input.value = place.query || place.name;
    // 螢光筆：地圖上把「使用者打的字」標黃，搜到的那一位老師／教室／處室整列標出來 (12/17)
    const term = assistantHlTerms.find(t => String(place.name || '').includes(t)) || place.query || place.name;
    // 查某棟某樓 (例如「第一教學大樓 5 樓」)：直接打開那一層，列出那層全部老師、教室、處室
    if (place.type === '建築物') {
        mapMark = { term, target: null };
        const fl = typeof floorFromText === 'function' ? floorFromText(String(place.query || '')) : null;
        mapFloor = null;
        selectBuilding(place.building, fl ?? null);
    }
    else await findOnMap(place.query || place.name, { term, target: place.query || place.name, auto: true });
    // 捲到地圖最上面 (扣掉固定在上方的頁首)，讓標出的建築物和右邊的說明都看得到
    const body = document.getElementById('mapBody');
    if (body) window.scrollTo({ top: body.getBoundingClientRect().top + window.scrollY - 180, behavior: 'smooth' });
}

tabLoaders['tab-assistant'] = loadAssistant;

// ---------- 首頁的智慧搜尋框 (index.html #homeSearch) ----------
// 打完按搜尋：切到「智慧搜尋」分頁，等那一頁畫好再送出同一個問題，結果、回饋、瀏覽規章都沿用那一頁
async function homeAsk(question) {
    const q = String(question || '').trim();
    if (!q) { document.getElementById('homeSearchInput')?.focus(); return; }
    switchTab('tab-assistant');
    for (let i = 0; i < 50 && !document.getElementById('assistantInput'); i++) await new Promise(r => setTimeout(r, 100));
    const input = document.getElementById('assistantInput');
    if (!input) return;
    input.value = q;
    askAssistant(q);
    document.getElementById('homeSearchInput').value = '';
}

function renderHomeSearchExamples() {
    const box = document.getElementById('homeSearchExamples');
    if (!box) return;
    renderPopularSearches(box, homeAsk);
    const input = document.getElementById('homeSearchInput');
    attachSearchSuggest(input, homeAsk);
    document.getElementById('homeSearchDisclaimer')?.replaceChildren(SEARCH_DISCLAIMER);
}
document.addEventListener('DOMContentLoaded', renderHomeSearchExamples);
