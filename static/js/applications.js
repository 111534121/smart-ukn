// 線上申辦與進度追蹤：學生線上填表送出 → 依關卡逐關簽核，用圖示進度條顯示跑到哪一關；老師 / 處室在首頁審核。
// 依賴 campus-shell.js (api、toast、openModal、closeModal、isStaff) 與 index.html (currentUser、escapeHtml、checklistsCache)。

const APP_STATE_STYLE = {
    done: { circle: 'bg-emerald-600 border-emerald-600 text-white', line: 'bg-emerald-500', label: 'text-emerald-800' },
    current: { circle: 'bg-white border-ukn-600 ring-4 ring-ukn-100 app-pulse', line: 'bg-slate-200', label: 'text-ukn-800 font-bold' },
    rejected: { circle: 'bg-rose-600 border-rose-600 text-white', line: 'bg-slate-200', label: 'text-rose-700 font-bold' },
    withdrawn: { circle: 'bg-slate-300 border-slate-300', line: 'bg-slate-200', label: 'text-slate-500' },
    pending: { circle: 'bg-slate-50 border-slate-200 grayscale opacity-60', line: 'bg-slate-200', label: 'text-slate-400' },
};
const APP_STATUS_BADGE = {
    '審核中': 'bg-ukn-50 text-ukn-800 border-ukn-200',
    '已完成': 'bg-emerald-50 text-emerald-800 border-emerald-200',
    '已退回': 'bg-rose-50 text-rose-800 border-rose-200',
    '已撤回': 'bg-slate-100 text-slate-600 border-slate-200',
};
let onlineAppsCache = [];

// 圖示進度條：每一關一個圓圈，完成 ✓ 綠色、目前這關藍框閃爍、退回 ✕ 紅色、還沒到灰色
function appStepper(app, { compact = false } = {}) {
    const size = compact ? 'w-8 h-8 text-sm' : 'w-11 h-11 text-xl';
    const top = compact ? 'top-4' : 'top-[22px]';
    return `
        <ol class="flex items-start min-w-max sm:min-w-0" aria-label="申請進度">
            ${app.steps.map((s, i) => {
                const st = APP_STATE_STYLE[s.state];
                const prevDone = i > 0 && app.steps[i - 1].state === 'done' && s.state !== 'pending';
                const mark = s.state === 'done' ? '<span class="absolute -right-1 -bottom-1 w-4 h-4 rounded-full bg-white text-emerald-700 text-[10px] leading-4 text-center font-bold border border-emerald-300">✓</span>'
                    : s.state === 'rejected' ? '<span class="absolute -right-1 -bottom-1 w-4 h-4 rounded-full bg-white text-rose-700 text-[10px] leading-4 text-center font-bold border border-rose-300">✕</span>' : '';
                const stateText = { done: '完成', current: '進行中', rejected: '退回', withdrawn: '已撤回', pending: '尚未開始' }[s.state];
                return `
                <li class="relative flex-1 flex flex-col items-center text-center ${compact ? 'w-14' : 'w-20'} sm:w-auto" aria-label="${escapeHtml(s.name)}：${stateText}">
                    ${i > 0 ? `<span class="absolute ${top} right-1/2 w-full h-1 -translate-y-1/2 rounded ${prevDone ? APP_STATE_STYLE.done.line : 'bg-slate-200'}"></span>` : ''}
                    <span class="relative z-10 ${size} rounded-full border-2 flex items-center justify-center ${st.circle}" title="${escapeHtml(s.name)}：${stateText}">
                        <span aria-hidden="true">${s.icon}</span>${mark}
                    </span>
                    <span class="mt-1.5 ${compact ? 'text-[10px]' : 'text-[11px]'} leading-tight px-0.5 ${st.label}">${escapeHtml(s.name)}</span>
                    ${!compact && s.at ? `<span class="text-[10px] text-slate-400 leading-tight">${escapeHtml(s.at.slice(5))}</span>` : ''}
                    ${!compact && s.state === 'current' ? '<span class="text-[10px] text-ukn-700 leading-tight">⏳ 等待中</span>' : ''}
                </li>`;
            }).join('')}
        </ol>`;
}

// 手機版 (< 640px)：橫的關卡列 5、6 關會被切掉，改成由上往下的時間軸
function appStepperVertical(app) {
    const stateText = { done: '完成', current: '等待中', rejected: '退回', withdrawn: '已撤回', pending: '還沒到' };
    return `
        <ol class="relative space-y-2.5" aria-label="申請進度">
            ${app.steps.map((s, i) => {
                const st = APP_STATE_STYLE[s.state];
                const last = i === app.steps.length - 1;
                return `
                <li class="relative flex items-start gap-3">
                    ${last ? '' : `<span class="absolute left-[17px] top-9 -bottom-3 w-0.5 ${s.state === 'done' ? 'bg-emerald-500' : 'bg-slate-200'}" aria-hidden="true"></span>`}
                    <span class="relative z-10 shrink-0 w-9 h-9 rounded-full border-2 flex items-center justify-center text-base ${st.circle}" aria-hidden="true">${s.icon}</span>
                    <div class="min-w-0 pt-1 leading-tight">
                        <div class="text-sm font-semibold ${st.label}">${escapeHtml(s.name)}</div>
                        <div class="text-[11px] ${s.state === 'current' ? 'text-ukn-700 font-semibold' : s.state === 'rejected' ? 'text-rose-700 font-semibold' : 'text-slate-500'}">${stateText[s.state] || ''}${s.at ? ` · ${escapeHtml(s.at.slice(5))}` : ''}</div>
                    </div>
                </li>`;
            }).join('')}
        </ol>`;
}

function appCard(app, { compact = false, review = false } = {}) {
    const fields = Object.entries(app.fields || {}).filter(([, v]) => v);
    return `
        <article class="bg-white rounded border ${app.status === '已退回' ? 'border-rose-300' : 'border-slate-200'} p-3.5 sm:p-4 space-y-3" id="online-app-${Number(app.id)}">
            <div class="flex flex-wrap items-start justify-between gap-2">
                <div>
                    <div class="font-bold text-slate-900 text-sm">${escapeHtml(app.business_name)}</div>
                    <div class="text-[11px] text-slate-500">${review ? `${escapeHtml(app.student_name)} <span class="font-mono">${escapeHtml(app.student_id)}</span> · ${escapeHtml(app.class_name)} · ` : ''}申請編號 #${Number(app.id)} · ${escapeHtml(app.submitted_at)} 送出</div>
                </div>
                <span class="text-[11px] border rounded px-2 py-0.5 font-semibold ${APP_STATUS_BADGE[app.status] || ''}">${escapeHtml(app.status)} · ${app.progress_percent}%</span>
            </div>
            ${compact ? `<div class="overflow-x-auto pb-1">${appStepper(app, { compact })}</div>`
                : `<div class="sm:hidden">${appStepperVertical(app)}</div><div class="hidden sm:block overflow-x-auto pb-1">${appStepper(app, { compact })}</div>`}
            <p class="text-xs ${app.status === '已退回' ? 'text-rose-700 font-semibold' : 'text-slate-600'}">${escapeHtml(app.summary)}</p>
            ${app.keep_until ? `<p class="text-[11px] ${app.keep_days_left <= 14 ? 'text-amber-700 font-semibold' : 'text-slate-500'}">📦 保存到 ${escapeHtml(app.keep_until)}（還有 ${Number(app.keep_days_left)} 天）${app.keep_days_left <= 14 ? '，快到期了，記得先列印或存成 PDF' : ''}</p>` : ''}
            ${compact ? '' : `
            <details class="text-xs text-slate-600">
                <summary class="cursor-pointer text-ukn-700 font-semibold">申請內容與簽核紀錄</summary>
                <dl class="grid grid-cols-[auto,1fr] gap-x-3 gap-y-1 mt-2">
                    ${fields.map(([k, v]) => `<dt class="text-slate-500">${escapeHtml(appFieldLabel(app, k))}</dt><dd class="text-slate-800 break-words">${escapeHtml(v)}</dd>`).join('')}
                </dl>
                <ol class="mt-3 border-l-2 border-slate-200 pl-3 space-y-1.5">
                    ${app.history.map(h => `<li><span class="text-slate-400">${escapeHtml(h.at)}</span> ${escapeHtml(app.stages[h.stage]?.name || '')} · <b>${escapeHtml(h.action)}</b> · ${escapeHtml(h.by)}${h.note ? `：${escapeHtml(h.note)}` : ''}${h.stamp ? ` <span class="text-rose-700">🔴 已蓋章 <span class="font-mono">${escapeHtml(h.stamp.code)}</span></span>` : ''}</li>`).join('')}
                </ol>
            </details>`}
            ${(app.files || []).length ? `<div class="flex flex-wrap gap-2 text-xs min-w-0">${app.files.map(f => f.secure_doc ? SecureDocs.fileChip(f, f.label || '檔案')
                : `<a href="${escapeHtml(f.url)}" target="_blank" rel="noopener" class="border border-slate-300 rounded px-2 py-1 hover:border-ukn-500 max-w-full truncate">📎 <span class="text-slate-500">${escapeHtml(f.label || '檔案')}：</span>${escapeHtml(f.name)}</a>`).join('')}</div>` : ''}
            <div class="flex flex-wrap items-center gap-2">
                ${app.thread && typeof Interaction !== 'undefined' && (review || currentUser.role === '學生') ? Interaction.threadButton('application', app.id, app.thread, app.business_name) : ''}
                ${app.thread && typeof Interaction !== 'undefined' && !review && currentUser.role === '學生' && ['已完成', '已退回'].includes(app.status) ? Interaction.rateButton('application', app.id, app.thread, app.business_name) : ''}
                ${app.can_withdraw && !review ? `<button type="button" onclick="withdrawOnlineApp(${Number(app.id)})" class="text-xs border border-slate-300 rounded px-2.5 py-1 hover:border-rose-400 text-slate-600">撤回申請</button>` : ''}
                ${app.status === '已退回' && currentUser.role === '學生' && !review ? `<button type="button" onclick="${app.form_code === 'low_income_waiver_form' ? `prefillLowIncomeFromApp(${Number(app.id)})` : app.form_code === 'student_loan_form' ? `prefillStudentLoanFromApp(${Number(app.id)})` : (app.is_upload ? `openUploadModal(${Number(app.id)})` : `openApplyModal(${Number(app.item_id)}, ${Number(app.id)})`)}" class="text-xs bg-ukn-800 text-white rounded px-2.5 py-1">修改後重新送出</button>` : ''}
                ${app.stamped_pdf_url ? `<a href="${escapeHtml(app.stamped_pdf_url)}" download class="text-xs bg-ukn-800 text-white rounded px-3 py-2">下載已蓋章 PDF</a>` : ''}
                ${compact ? '' : `<a href="${escapeHtml(app.signed_url)}" target="_blank" rel="noopener" class="text-xs border border-rose-300 text-rose-800 rounded px-2.5 py-1 hover:bg-rose-50">📄 蓋章申請表${app.stamp_count ? `（已蓋 ${Number(app.stamp_count)} 個章）` : ''}</a>`}
                ${app.form_code && !review ? `<a href="/forms/${encodeURIComponent(app.form_code)}" target="_blank" class="text-xs border border-slate-300 rounded px-2.5 py-1 hover:border-ukn-500">紙本表單</a>` : ''}
            </div>
            ${(review || currentUser.role === '家長') && app.can_review ? `
                <div class="flex flex-col sm:flex-row gap-2 border-t border-slate-100 pt-3">
                    <input id="appNote-${Number(app.id)}" maxlength="200" placeholder="意見 / 交辦下一關的話 (退回時必填)" class="flex-1 text-xs border border-slate-300 rounded px-2 py-1.5">
                    <div class="flex gap-2">
                        <button type="button" onclick="reviewOnlineApp(${Number(app.id)}, 'approve', ${escapeHtml(JSON.stringify(app.next_stage || ''))})" class="text-xs font-bold px-3 py-1.5 rounded bg-rose-700 hover:bg-rose-800 text-white">🔴 ${app.next_stage && app.next_stage !== '完成' ? `蓋章並送交「${escapeHtml(app.next_stage)}」` : '蓋章核准（最後一關）'}</button>
                        <button type="button" onclick="reviewOnlineApp(${Number(app.id)}, 'reject')" class="text-xs font-bold px-3 py-1.5 rounded border border-rose-300 text-rose-700 hover:bg-rose-50">退回</button>
                    </div>
                </div>` : ''}
        </article>`;
}

const appFieldLabels = {};
function appFieldLabel(app, key) {
    return (app.field_labels && app.field_labels[key])
        || appFieldLabels[`${app.item_id}:${key}`]
        || { phone: '聯絡電話', title: '申請表名稱', reason: '申請事項說明' }[key]
        || key;
}
function rememberFieldLabels(itemId, fields) {
    fields.forEach(f => { appFieldLabels[`${itemId}:${f.key}`] = f.label; });
}

// ---------- 學生 / 家長：我的線上申請 ----------

async function loadOnlineApps() {
    const box = document.getElementById('onlineAppsList');
    if (!box) return;
    let data;
    try { data = await api('/api/applications/mine'); } catch (e) { box.innerHTML = `<p class="text-xs text-rose-700">${escapeHtml(e.message)}</p>`; return; }
    onlineAppsCache = data.data;
    document.querySelector('[data-secure-log="apps"]')?.classList.toggle('hidden', !isLoggedIn() || currentUser.role !== '學生');
    loadApplyDrafts();
    // 通知中心 (index.html 的 buildNotifications)：申請全部蓋完章或被退回時提醒
    if (typeof notifSources !== 'undefined') {
        notifSources.applications = onlineAppsCache;
        if (typeof renderNotifications === 'function') renderNotifications();
    }
    // 申請內容的欄位名稱 (只在詳細內容展開時用)
    // item_id 0 是學生自己上傳的申請表，沒有欄位定義
    await Promise.all([...new Set(onlineAppsCache.map(a => a.item_id))].filter(Boolean).map(id =>
        api(`/api/applications/form/${id}`).then(f => rememberFieldLabels(id, [...f.common_fields, ...f.fields])).catch(() => {})));

    if (data.requires_login) {
        box.innerHTML = loginPrompt('登入學生帳號後，可以直接線上送出申請，並隨時看到跑到哪一關。');
    } else if (!onlineAppsCache.length) {
        box.innerHTML = '<div class="p-4 text-center text-xs text-slate-500 bg-slate-50 rounded border border-slate-200">還沒有線上申請。在下方任一申辦項目按「📤 線上申請」就能送出，不用再跑紙本。</div>';
    } else {
        box.innerHTML = onlineAppsCache.map(a => appCard(a)).join('');
    }

    const home = document.getElementById('homeOnlineApps');
    if (home) {
        const active = onlineAppsCache.filter(a => a.status === '審核中' || a.status === '已退回');
        document.getElementById('homeOnlineAppsList').innerHTML = active.map(a => appCard(a, { compact: true })).join('');
        home.classList.toggle('hidden', active.length === 0);
    }
}

// 學生、家長每 2 分鐘重抓一次，老師蓋完最後一關後不用重新整理就會收到通知
setInterval(() => {
    if (['學生', '家長'].includes(currentUser?.role) && document.visibilityState === 'visible') loadOnlineApps();
}, 120000);

async function openApplyModal(itemId, retryOf = null) {
    if (currentUser.role !== '學生') {
        openModal('線上申請', loginPrompt(currentUser.role === '訪客' ? '線上申請需要登入學生帳號。' : '線上申請僅限學生本人送出。'));
        return;
    }
    let f;
    try { f = await api(`/api/applications/form/${itemId}`); } catch (e) { toast(e.message, 'error'); return; }
    rememberFieldLabels(itemId, [...f.common_fields, ...f.fields]);
    // 退件重送帶原本內容；不然有暫存就帶暫存
    let previous = retryOf ? (onlineAppsCache.find(a => a.id === retryOf)?.fields || {}) : {};
    let draftNote = '';
    if (!retryOf) {
        try {
            const d = (await api(`/api/applications/drafts/${itemId}`)).data;
            if (d && d.fields) { previous = d.fields; draftNote = `已帶入你 ${String(d.saved_at || '').slice(0, 16)} 暫存的內容`; }
        } catch (e) { /* 沒有暫存就從空白開始 */ }
    }
    const input = field => {
        const value = escapeHtml(previous[field.key] || '');
        const common = `name="${escapeHtml(field.key)}" maxlength="300" placeholder="例：${escapeHtml(field.example)}" class="w-full border border-slate-300 rounded px-2 py-1.5 text-sm"`;
        return `
            <label class="block space-y-1">
                <span class="text-xs font-semibold text-slate-700">${escapeHtml(field.label)}${field.optional ? ' <span class="font-normal text-slate-400">(選填)</span>' : ' <span class="text-rose-600">*</span>'}</span>
                ${field.long ? `<textarea rows="3" ${common}>${value}</textarea>` : `<input ${common} value="${value}">`}
                ${field.tip ? `<span class="block text-[11px] text-slate-500">💡 ${escapeHtml(field.tip)}</span>` : ''}
            </label>`;
    };
    const flowPreview = { steps: f.stages.map((s, i) => ({ ...s, state: i === 0 ? 'current' : 'pending' })) };
    openModal(`線上申請：${f.business_name}`, `
        <form id="applyForm" data-own-draft data-item="${Number(itemId)}" class="space-y-4">
            <div class="rounded bg-ukn-50/60 border border-ukn-100 p-3 space-y-2">
                <div class="text-xs font-bold text-ukn-900">送出後會依序經過這些關卡</div>
                <div class="overflow-x-auto">${appStepper(flowPreview, { compact: true })}</div>
            </div>
            ${f.intro ? `<p class="text-xs text-slate-600">${escapeHtml(f.intro)}</p>` : ''}
            ${draftNote ? `<p class="text-xs text-emerald-800 bg-emerald-50 border border-emerald-200 rounded px-2 py-1.5">💾 ${escapeHtml(draftNote)} <button type="button" onclick="deleteApplyDraft(${Number(itemId)}, true)" class="underline ml-1">清掉重填</button></p>` : ''}
            <div class="grid grid-cols-3 gap-2 text-xs">
                ${f.common_fields.filter(c => c.auto).map(c => `<div class="rounded bg-slate-50 border border-slate-200 px-2 py-1.5"><div class="text-slate-500">${escapeHtml(c.label)}</div><div class="font-semibold text-slate-900">${escapeHtml(f.prefill[c.key] || '—')}</div></div>`).join('')}
            </div>
            ${f.common_fields.filter(c => !c.auto).map(input).join('')}
            ${f.fields.map(input).join('')}
            ${f.attachments.length ? `<div class="text-xs text-slate-600"><b>紙本 / 正本仍需送到承辦單位：</b>${f.attachments.map(escapeHtml).join('、')}</div>` : ''}
            <p id="applyError" class="hidden text-xs text-rose-700"></p>
            <div class="flex flex-wrap items-center gap-2">
                <button type="submit" class="bg-ukn-800 hover:bg-ukn-900 text-white font-bold rounded px-4 py-2 text-sm">📤 送出申請</button>
                <button type="button" onclick="saveApplyDraft(${Number(itemId)})" class="border border-slate-300 rounded px-3 py-2 text-sm hover:border-ukn-500">💾 暫存</button>
                <button type="button" onclick="fillApplyExample()" class="border border-slate-300 rounded px-3 py-2 text-sm hover:border-ukn-500">帶入範例看看</button>
                ${f.form_url ? `<a href="${escapeHtml(f.form_url)}?example=1" target="_blank" class="ml-auto text-xs text-ukn-700 hover:underline">看紙本填寫範例 ↗</a>` : ''}
            </div>
        </form>`);
    const form = document.getElementById('applyForm');
    form.dataset.example = JSON.stringify(Object.fromEntries([...f.common_fields, ...f.fields].map(x => [x.key, x.example])));
    form.addEventListener('submit', async e => {
        e.preventDefault();
        const fields = Object.fromEntries(new FormData(form).entries());
        const err = document.getElementById('applyError');
        try {
            const res = await api('/api/applications', { json: { item_id: itemId, fields } });
            closeModal();
            toast(res.message);
            await loadOnlineApps();
            document.getElementById(`online-app-${res.data.id}`)?.scrollIntoView({ behavior: 'smooth', block: 'center' });
        } catch (ex) {
            err.textContent = ex.message;
            err.classList.remove('hidden');
        }
    });
}

// 閒置自動登出前：填到一半的申請表存成暫存 (跟按「暫存」一樣)
if (typeof PageKit !== 'undefined') PageKit.onIdleSave(async () => {
    const form = document.getElementById('applyForm');
    if (!form) return null;
    const fields = Object.fromEntries(new FormData(form).entries());
    if (!Object.values(fields).some(v => String(v).trim())) return null;
    await api(`/api/applications/drafts/${form.dataset.item}`, { method: 'PUT', json: { fields } });
    return '線上申請表已存到暫存，在「我的申請」上方可以接著填';
});

async function saveApplyDraft(itemId) {
    const form = document.getElementById('applyForm');
    if (!form) return;
    try {
        const res = await api(`/api/applications/drafts/${itemId}`, { method: 'PUT', json: { fields: Object.fromEntries(new FormData(form).entries()) } });
        toast(res.message);
        loadApplyDrafts();
    } catch (e) { toast(e.message, 'error'); }
}

async function deleteApplyDraft(itemId, reopen = false) {
    if (!confirm('確定要刪掉這份暫存嗎？')) return;
    try {
        const res = await api(`/api/applications/drafts/${itemId}`, { method: 'DELETE' });
        toast(res.message);
        await loadApplyDrafts();
        if (reopen) { closeModal(); openApplyModal(itemId); }
    } catch (e) { toast(e.message, 'error'); }
}

// 我的申請上方：還沒送出的暫存
async function loadApplyDrafts() {
    const box = document.getElementById('applyDraftsList');
    if (!box) return;
    if (currentUser?.role !== '學生') { box.innerHTML = ''; return; }
    let drafts = [];
    try { drafts = (await api('/api/applications/drafts')).data || []; } catch (e) { drafts = []; }
    box.innerHTML = drafts.length ? `
        <div class="rounded border border-amber-200 bg-amber-50 p-3 space-y-2">
            <div class="text-xs font-bold text-amber-900">💾 還沒送出的暫存（${drafts.length}）</div>
            ${drafts.map(d => `
                <div class="flex flex-wrap items-center gap-2 text-sm">
                    <span class="font-semibold text-slate-900">${escapeHtml(d.business_name || '')}</span>
                    <span class="text-xs text-slate-600">${escapeHtml(String(d.saved_at || '').slice(0, 16))} 暫存</span>
                    <span class="ml-auto flex gap-2">
                        <button type="button" onclick="openApplyModal(${Number(d.item_id)})" class="text-xs bg-ukn-800 text-white rounded px-3 py-1">繼續填寫</button>
                        <button type="button" onclick="deleteApplyDraft(${Number(d.item_id)})" class="text-xs border border-slate-300 rounded px-3 py-1">刪除</button>
                    </span>
                </div>`).join('')}
        </div>` : '';
}

function fillApplyExample() {
    const form = document.getElementById('applyForm');
    const example = JSON.parse(form.dataset.example || '{}');
    form.querySelectorAll('input[name], textarea[name]').forEach(el => { if (!el.value) el.value = example[el.name] || ''; });
    toast('已帶入範例，記得改成你自己的資料再送出');
}

async function withdrawOnlineApp(id) {
    if (!confirm('確定要撤回這張申請嗎？撤回後要重新送出。')) return;
    try { toast((await api(`/api/applications/${id}/withdraw`, { method: 'POST' })).message); } catch (e) { toast(e.message, 'error'); }
    loadOnlineApps();
    if (typeof loadLowIncomePage === 'function' && document.getElementById('tab-lowincome') && !document.getElementById('tab-lowincome').classList.contains('hidden')) {
        loadLowIncomePage();
    }
}

// ---------- 老師 / 處室：審核 ----------

async function loadAppReview() {
    const section = document.getElementById('homeAppReview');
    if (!section || !isStaff()) return;
    const status = document.getElementById('appReviewFilter').value;
    try {
        const data = await api(`/api/applications/review?status=${status}`);
        section.classList.remove('hidden');
        document.getElementById('appReviewScope').textContent = `審核範圍：${data.scope || '—'}${status === 'pending' ? `，${data.data.length} 張輪到你審` : ''}`;
        document.getElementById('appReviewList').innerHTML = data.data.length
            ? data.data.map(a => appCard(a, { review: true })).join('')
            : '<p class="text-xs text-slate-400">目前沒有符合條件的申請。</p>';
    } catch (e) {
        console.error(e);
    }
}

async function reviewOnlineApp(id, action, nextStage = '') {
    let note = document.getElementById(`appNote-${id}`).value.trim();
    let tag = null;
    if (action === 'approve' && !confirm(nextStage && nextStage !== '完成'
        ? `確定用你的印章蓋章，並送交下一關「${nextStage}」？蓋章後無法撤銷。`
        : '確定用你的印章蓋章？這是最後一關，蓋完整張申請就完成了，無法撤銷。')) return;
    if (action === 'reject') {
        // 退件：選原因分類＋寫原因 (必填)，原因會自動成為留言串的一則留言
        const picked = await Interaction.askReject(`申請 #${id}`, note);
        if (!picked) return;
        ({ note, tag } = picked);
    }
    try {
        const res = await api(`/api/applications/${id}/review`, { json: { action, note, tag } });
        toast(res.message);
        loadAppReview();
        if (typeof loadStaffHome === 'function' && isStaff()) loadStaffHome();
        if (typeof pollStaffAlerts === 'function' && isStaff()) pollStaffAlerts();
        if (currentUser.role === '家長') loadOnlineApps();  // 家長在「我的線上申請」裡簽 (例如實習家長同意書)
    } catch (e) { toast(e.message, 'error'); }
}

// ---------- 學生：上傳自己的申請表，選申請種類，關卡由系統排好 ----------

let uploadOptions = null;

async function openUploadModal(retryOf = null) {
    if (currentUser.role !== '學生') {
        openModal('上傳申請表', loginPrompt(currentUser.role === '訪客' ? '上傳申請表需要登入學生帳號。' : '上傳申請表僅限學生本人。'));
        return;
    }
    try { uploadOptions = uploadOptions || await api('/api/applications/upload-options'); } catch (e) { toast(e.message, 'error'); return; }
    const prev = retryOf ? onlineAppsCache.find(a => a.id === retryOf) : null;
    const lim = uploadOptions.limits;
    openModal(prev ? '修改後重新送出' : '上傳自己的申請表', `
        <form id="uploadForm" class="space-y-4">
            <ol class="text-xs text-slate-600 bg-ukn-50/60 border border-ukn-100 rounded p-3 space-y-1 list-decimal list-inside">
                <li>選要申請什麼，系統會自動排好要給誰蓋章</li>
                <li>沒有紙本表單可以在下方下載空白表填寫，再用手機「掃描文件」存成 PDF 上傳</li>
                <li>送出後每一關線上蓋章，自動送到下一關，不用再拿紙本跑</li>
            </ol>
            <div class="space-y-1">
                <label for="uploadType" class="block text-xs font-semibold text-slate-700">要申請什麼 <span class="text-rose-600">*</span></label>
                <select id="uploadType" name="type" required onchange="refreshUploadRoute()" class="w-full border border-slate-300 rounded px-2 py-1.5 text-sm">
                    <option value="">請選擇申請項目</option>
                    ${uploadOptions.types.map(t => `<option value="${escapeHtml(t.key)}" ${t.key === prev?.fields.type ? 'selected' : ''}>${escapeHtml(t.name)}</option>`).join('')}
                </select>
                <div class="overflow-x-auto" id="uploadPreview"></div>
            </div>
            <label class="block space-y-1">
                <span class="text-xs font-semibold text-slate-700">聯絡電話 <span class="text-rose-600">*</span></span>
                <input name="phone" maxlength="30" required value="${escapeHtml(prev?.fields.phone || '')}" placeholder="例：0912-345-678" class="w-full border border-slate-300 rounded px-2 py-1.5 text-sm">
            </label>
            <label class="block space-y-1">
                <span class="text-xs font-semibold text-slate-700">申請事項說明 <span class="font-normal text-slate-400">(選填)</span></span>
                <textarea name="reason" rows="2" maxlength="300" placeholder="例：申請寒假到○○公司實習兩個月" class="w-full border border-slate-300 rounded px-2 py-1.5 text-sm">${escapeHtml(prev?.fields.reason || '')}</textarea>
            </label>
            <label class="block space-y-1">
                <span class="text-xs font-semibold text-slate-700">填好的申請表 <span class="text-rose-600">*</span> <span class="font-normal text-slate-400">(只收 PDF)</span></span>
                <input type="file" name="form" required accept="${escapeHtml(lim.slots.form.accept)},application/pdf" data-slot="form" onchange="checkUploadSlot(this)" class="block w-full text-xs">
                <span class="block text-[11px] text-slate-500">💡 紙本請用手機「掃描文件」存成 PDF（iPhone：檔案 App → 掃描文件；Android：Google 雲端硬碟 → 掃描），不收一般照片。每個 ${Number(lim.max_mb)} MB 以內${prev ? '；重新送出要再上傳一次' : ''}</span>
            </label>
            <div id="uploadExtraSlots" class="space-y-4"></div>
            <p id="uploadError" class="hidden text-xs text-rose-700"></p>
            <button type="submit" class="bg-ukn-800 hover:bg-ukn-900 text-white font-bold rounded px-4 py-2 text-sm">📤 上傳並送出</button>
        </form>`);
    uploadSecureDocs = { photo: [], attachment: [] };
    refreshUploadRoute();
    const form = document.getElementById('uploadForm');
    form.addEventListener('submit', async e => {
        e.preventDefault();
        const err = document.getElementById('uploadError');
        try {
            const missing = uploadPhotoLabels.find((label, i) => !uploadSecureDocs.photo[i]);
            if (missing) throw new Error(`請上傳「${missing}」`);
            const fd = new FormData(form);
            fd.delete('photo');
            fd.delete('attachments');
            fd.append('secure_docs', JSON.stringify({ photo: uploadSecureDocs.photo.filter(Boolean).map(d => d.id),
                                                      attachment: uploadSecureDocs.attachment.map(d => d.id) }));
            const res = await api('/api/applications/upload', { method: 'POST', body: fd });
            closeModal();
            toast(res.message);
            await loadOnlineApps();
            document.getElementById(`online-app-${res.data.id}`)?.scrollIntoView({ behavior: 'smooth', block: 'center' });
        } catch (ex) {
            err.textContent = ex.message;
            err.classList.remove('hidden');
        }
    });
}

function refreshUploadRoute() {
    // 選了申請項目才顯示會經過哪幾關（唯讀，學生不能改）
    const kind = uploadOptions.types.find(t => t.key === document.getElementById('uploadType').value);
    const box = document.getElementById('uploadPreview');
    renderUploadExtraSlots(kind);
    if (!kind) { box.innerHTML = ''; return; }
    const steps = [{ name: '線上送出', icon: '📤' }, ...kind.stages, { name: '完成', icon: '✅' }]
        .map((s, i) => ({ ...s, state: i === 0 ? 'current' : 'pending' }));
    const url = escapeHtml(kind.form_url);
    const link = 'inline-flex items-center gap-1 text-xs font-bold border border-ukn-300 text-ukn-800 rounded px-2.5 py-1 hover:bg-ukn-50';
    box.innerHTML = `
        <div class="flex flex-wrap items-center gap-2 mt-2 p-2 bg-amber-50 border border-amber-200 rounded">
            <span class="text-xs text-slate-700 mr-auto">📄 ${escapeHtml(kind.name)}表</span>
            <a href="${url}" target="_blank" rel="noopener" class="${link}">🖨️ 空白表 (列印 / PDF)</a>
            <a href="${url}?download=doc" class="${link}">⬇️ 下載 Word</a>
            <a href="${url}?example=1" target="_blank" rel="noopener" class="${link}">👀 填寫範例</a>
        </div>
        <div class="text-[11px] text-slate-500 mt-2">送出後會依序經過：</div>${appStepper({ steps }, { compact: true })}`;
}

// 依申請種類多出來的上傳欄：要證件照的申請才有照片欄 (必交、只收 JPG/PNG)；其他附件 (同意書、證明) 選交
function renderUploadExtraSlots(kind) {
    const box = document.getElementById('uploadExtraSlots');
    if (!box) return;
    const slots = uploadOptions.limits.slots;
    const photos = kind?.photos || [];
    const docs = kind?.attachments || [];
    uploadPhotoLabels = photos;
    // 換了申請種類：照片張數可能不一樣，多出來的照片不要
    uploadSecureDocs.photo = uploadSecureDocs.photo.slice(0, photos.length);
    box.innerHTML = photos.map((label, i) => `
        <label class="block space-y-1">
            <span class="text-xs font-semibold text-slate-700">${escapeHtml(label)} <span class="text-rose-600">*</span> <span class="font-normal text-slate-400">(只收 ${escapeHtml(slots.photo.types)} 照片)</span></span>
            <div data-secure-list="photo-${i}"></div>
            <input type="file" name="photo" accept="${escapeHtml(slots.photo.accept)}" data-slot="photo" data-photo-index="${i}" onchange="checkUploadSlot(this)" class="block w-full text-xs">
        </label>`).join('') + `
        <label class="block space-y-1">
            <span class="text-xs font-semibold text-slate-700">其他附件 <span class="font-normal text-slate-400">(選填，${escapeHtml(slots.attachment.types)}，最多 ${Number(uploadOptions.limits.max_files)} 個)</span></span>
            <div data-secure-list="attachment"></div>
            <input type="file" name="attachments" multiple accept="${escapeHtml(slots.attachment.accept)}" data-slot="attachment" onchange="checkUploadSlot(this)" class="block w-full text-xs">
            ${docs.length ? `<span class="block text-[11px] text-slate-500">📎 這項申請通常要附：${docs.map(escapeHtml).join('、')}</span>` : ''}
        </label>
        ${SecureDocs.demoLinks()}`;
    paintUploadSecureDocs();
}

// ---------- 證件照、附件：先自動遮蔽個資、學生確認後才加進申請 (secure_docs) ----------
let uploadSecureDocs = { photo: [], attachment: [] };
let uploadPhotoLabels = [];

function paintUploadSecureDocs() {
    const chip = (doc, slot, i) => `<span class="inline-flex items-center gap-1 max-w-full">${SecureDocs.fileChip({ secure_doc: doc.id, name: doc.name, masked_count: doc.masked_count })}
        <button type="button" onclick="removeUploadSecureDoc('${slot}', ${i})" class="text-rose-700 hover:underline text-xs shrink-0">移除</button></span>`;
    uploadPhotoLabels.forEach((_, i) => {
        const el = document.querySelector(`[data-secure-list="photo-${i}"]`);
        const doc = uploadSecureDocs.photo[i];
        if (el) el.innerHTML = doc ? chip(doc, 'photo', i) : '';
        const input = document.querySelector(`[data-photo-index="${i}"]`);
        if (input) input.classList.toggle('hidden', !!doc);
    });
    const list = document.querySelector('[data-secure-list="attachment"]');
    if (list) list.innerHTML = `<div class="flex flex-wrap gap-2">${uploadSecureDocs.attachment.map((d, i) => chip(d, 'attachment', i)).join('')}</div>`;
}

function removeUploadSecureDoc(slot, i) {
    const doc = uploadSecureDocs[slot][i];
    if (slot === 'photo') uploadSecureDocs.photo[i] = undefined; else uploadSecureDocs.attachment.splice(i, 1);
    // 還沒送出的文件直接刪掉 (原件不留在伺服器)
    if (doc) api(`/api/secure-docs/${doc.id}`, { method: 'DELETE' }).catch(() => {});
    paintUploadSecureDocs();
}

async function pickUploadSecureDocs(input) {
    const files = [...input.files];
    input.value = '';
    for (const file of files) {
        if (input.dataset.slot === 'attachment' && uploadSecureDocs.attachment.length >= uploadOptions.limits.max_files) {
            toast(`其他附件最多 ${uploadOptions.limits.max_files} 個`, 'error');
            break;
        }
        const doc = await SecureDocs.edit(file, 'application');
        if (!doc) continue;
        if (input.dataset.slot === 'photo') uploadSecureDocs.photo[Number(input.dataset.photoIndex)] = doc;
        else uploadSecureDocs.attachment.push(doc);
    }
    paintUploadSecureDocs();
}

// 選完檔案馬上檢查格式，不用等按送出才被後端擋 (後端一樣會再檢查)
function checkUploadSlot(input) {
    const slot = uploadOptions.limits.slots[input.dataset.slot];
    const allowed = slot.accept.split(',');
    const err = document.getElementById('uploadError');
    const bad = [...input.files].find(f => !allowed.includes('.' + (f.name.split('.').pop() || '').toLowerCase()));
    if (bad) {
        err.textContent = input.dataset.slot === 'form'
            ? `「${bad.name}」不是 PDF。申請表只收 PDF，請用手機「掃描文件」把填好的申請表存成 PDF；照片請放在下方的照片或附件欄。`
            : `「${bad.name}」格式不對，${slot.label}只收 ${slot.types}。`;
        err.classList.remove('hidden');
        input.value = '';
        return;
    }
    if (input.dataset.slot === 'attachment' && input.files.length + uploadSecureDocs.attachment.length > uploadOptions.limits.max_files) {
        err.textContent = `其他附件最多 ${uploadOptions.limits.max_files} 個。`;
        err.classList.remove('hidden');
        input.value = '';
        return;
    }
    err.classList.add('hidden');
    if (input.dataset.slot !== 'form') pickUploadSecureDocs(input);
}

// ---------- 老師 / 行政人員：我的印章 ----------

async function openSealModal() {
    let seal;
    try { seal = await api('/api/seals/mine'); } catch (e) { toast(e.message, 'error'); return; }
    const preview = seal.image_url
        ? `<img src="${escapeHtml(seal.image_url)}?t=${Date.now()}" alt="我的印章" class="w-28 h-28 object-contain mx-auto">`
        : seal.svg;  // 伺服器產生，姓名已跳脫
    openModal('我的印章', `
        <div class="space-y-4 text-sm">
            <div class="flex flex-col items-center gap-2 p-4 bg-slate-50 rounded border border-slate-200">
                ${preview}
                <div class="text-xs text-slate-600">${{ signature: '目前使用：你的手寫簽名', image: '目前使用：你上傳的印章圖' }[seal.kind] || `目前使用：系統依姓名刻的章（${escapeHtml(seal.name)}）`}</div>
                <button type="button" onclick="openPhoneSignModal()" class="text-xs font-bold border border-ukn-300 text-ukn-800 rounded px-3 py-1.5 hover:bg-ukn-50">📱 改用手機手寫簽名</button>
            </div>
            <p class="text-xs text-slate-600">在「線上申辦審核」按核准時，會在申請表上蓋這顆章，並自動送到下一關，不用再蓋實體章。換章後，之前蓋過的申請表仍保留當時的章。</p>
            <form id="sealForm" class="space-y-2">
                <label class="block text-xs font-semibold text-slate-700">換成自己的印章圖（PNG / JPG，${Math.round(seal.max_kb / 1024)} MB 以內，建議白底或去背）</label>
                <input type="file" name="seal" accept=".png,.jpg,.jpeg" required class="block w-full text-xs">
                <div class="flex flex-wrap gap-2">
                    <button type="submit" class="bg-rose-700 hover:bg-rose-800 text-white text-xs font-bold rounded px-3 py-1.5">上傳印章圖</button>
                    ${seal.type === 'image' ? `<button type="button" onclick="resetMySeal()" class="text-xs border border-slate-300 rounded px-3 py-1.5">${seal.kind === 'signature' ? '不用簽名，' : ''}改回系統刻的章</button>` : ''}
                </div>
            </form>
        </div>`);
    document.getElementById('sealForm').addEventListener('submit', async e => {
        e.preventDefault();
        try {
            toast((await api('/api/seals/mine', { method: 'POST', body: new FormData(e.target) })).message);
            openSealModal();
        } catch (ex) { toast(ex.message, 'error'); }
    });
}

// ---------- 手機簽名：顯示 QR code 與網址，手機簽完電腦自動更新 ----------

let signPollTimer = null;

async function openPhoneSignModal() {
    clearInterval(signPollTimer);
    let link;
    try { link = await api('/api/seals/sign-link', { method: 'POST' }); } catch (e) { toast(e.message, 'error'); return; }
    openModal('📱 用手機簽名', `
        <div class="space-y-3 text-sm text-center">
            <p class="text-slate-600">用手機相機掃描 QR code，或在手機上打開下面的網址，在螢幕上手寫簽名。簽好後，核准申請時就蓋這個簽名。</p>
            <img src="${escapeHtml(link.qr_url)}" alt="手機簽名 QR code" class="w-52 h-52 mx-auto border border-slate-200 rounded bg-white">
            <div class="flex items-center gap-2">
                <input id="signLinkUrl" readonly value="${escapeHtml(link.url)}" class="flex-1 min-w-0 text-xs font-mono border border-slate-300 rounded px-2 py-1.5 bg-slate-50" onclick="this.select()">
                <button type="button" onclick="navigator.clipboard?.writeText(document.getElementById('signLinkUrl').value).then(() => toast('已複製網址'))" class="shrink-0 text-xs border border-slate-300 rounded px-2.5 py-1.5 hover:border-ukn-500">複製</button>
            </div>
            <p id="signLinkStatus" class="text-xs text-ukn-800">⏳ 等待手機簽名…（${escapeHtml(link.expires_at)} 前有效，只能簽一次）</p>
            <p class="text-[11px] ${link.public ? 'text-emerald-600' : 'text-slate-400'}">${link.public
                ? '🌍 已公開：手機用行動網路也能開（第一次若出現 ngrok 提示頁，按「Visit Site」）'
                : '手機要和這台電腦連同一個 Wi-Fi；網站上線後用正式網址就沒有這個限制。'}</p>
        </div>`);
    signPollTimer = setInterval(async () => {
        const statusEl = document.getElementById('signLinkStatus');
        if (!statusEl) { clearInterval(signPollTimer); return; }  // 視窗關掉了
        try {
            const s = await api(`/api/seals/sign-link/${encodeURIComponent(link.token)}/status`);
            if (s.signed) {
                clearInterval(signPollTimer);
                toast('手機簽名已儲存，之後核准都蓋這個簽名');
                openSealModal();
            } else if (s.expired) {
                clearInterval(signPollTimer);
                statusEl.innerHTML = `⌛ 連結已過期。<button type="button" onclick="openPhoneSignModal()" class="underline font-bold">重新產生</button>`;
                statusEl.className = 'text-xs text-amber-700';
            }
        } catch (e) { /* 網路短暫斷線，下次再問 */ }
    }, 2000);
}

async function resetMySeal() {
    try { toast((await api('/api/seals/mine', { method: 'DELETE' })).message); openSealModal(); } catch (e) { toast(e.message, 'error'); }
}

// ---------- 低收入戶學雜費減免暨免住宿線上申請 (tab-lowincome) ----------

let lowIncomeConfigCache = null;

async function loadLowIncomePage() {
    const formWrap = document.getElementById('lowIncomeFormWrap');
    const appsList = document.getElementById('lowIncomeAppsList');
    if (!formWrap || !appsList) return;
    let cfg;
    try {
        cfg = await api('/api/applications/low-income/config');
    } catch (e) {
        formWrap.innerHTML = `<p class="text-xs text-rose-700">載入低收入戶申請設定失敗：${escapeHtml(e.message)}</p>`;
        return;
    }
    lowIncomeConfigCache = cfg;

    const stageEl = document.getElementById('lowIncomeStagePreview');
    if (stageEl) {
        stageEl.innerHTML = (cfg.stages || []).map((s, i) =>
            `${i > 0 ? '<span class="text-slate-400">→</span>' : ''}<span class="px-2 py-0.5 rounded bg-white border border-ukn-200 font-semibold">${s.icon || ''} ${escapeHtml(s.name)}</span>`
        ).join('');
    }
    const infoEl = document.getElementById('lowIncomeChecklistInfo');
    if (infoEl) {
        infoEl.innerHTML = [...(cfg.attachments || []), ...(cfg.notes || [])]
            .map(line => `<li>${escapeHtml(line)}</li>`).join('');
    }

    const apps = cfg.applications || [];
    if (cfg.requires_login) {
        formWrap.innerHTML = loginPrompt('請先登入學生帳號，即可線上填寫低收入戶學雜費減免申請並上傳證明文件。');
        appsList.innerHTML = '<div class="p-4 text-center text-xs text-slate-500 bg-slate-50 rounded border border-slate-200">登入學生或家長帳號後可檢視申請進度與蓋章結果。</div>';
        return;
    }

    const hasRunning = apps.some(a => a.status === '審核中');
    if (!cfg.can_apply) {
        formWrap.innerHTML = '<div class="rounded border border-ukn-200 bg-ukn-50 p-4 text-xs text-ukn-900">目前登入身分為家長（唯讀），以下可即時追蹤孩子送出的低收入戶學雜費減免申請進度與審核結果。</div>';
    } else if (hasRunning) {
        formWrap.innerHTML = '<div class="rounded border border-emerald-200 bg-emerald-50 p-4 text-xs text-emerald-900">✅ 你目前已有一筆「審核中」的低收入戶學雜費減免申請，可在下方即時追蹤簽核進度；若資料需修改，請先撤回申請再重新送出。</div>';
    } else {
        const s = cfg.student || {};
        formWrap.innerHTML = `
            <form id="lowIncomeApplyForm" onsubmit="submitLowIncomeForm(event)" class="space-y-4 border-t border-slate-100 pt-4 text-sm">
                <div class="grid grid-cols-1 sm:grid-cols-3 gap-3 bg-slate-50 border border-slate-200 rounded p-3 text-xs">
                    <div><span class="text-slate-500">學號：</span><strong class="font-mono text-slate-900">${escapeHtml(s.student_id || '')}</strong></div>
                    <div><span class="text-slate-500">姓名：</span><strong class="text-slate-900">${escapeHtml(s.full_name || '')}</strong></div>
                    <div><span class="text-slate-500">班級：</span><strong class="text-slate-900">${escapeHtml(s.class_name || '')}</strong></div>
                </div>

                <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3">
                    <label class="block space-y-1">
                        <span class="text-xs font-semibold text-slate-700">申請學年度 / 學期 <span class="text-rose-600">*</span></span>
                        <select name="semester" required class="w-full border border-slate-300 rounded px-2.5 py-2 text-sm bg-white">
                            <option value="115 學年度第 1 學期">115 學年度第 1 學期</option>
                            <option value="115 學年度第 2 學期">115 學年度第 2 學期</option>
                            <option value="116 學年度第 1 學期">116 學年度第 1 學期</option>
                        </select>
                    </label>
                    <label class="block space-y-1">
                        <span class="text-xs font-semibold text-slate-700">減免身分別 <span class="text-rose-600">*</span></span>
                        <select name="waiver_category" required class="w-full border border-slate-300 rounded px-2.5 py-2 text-sm bg-white">
                            <option value="低收入戶學生（全額減免學雜費）">低收入戶學生（全額減免學雜費）</option>
                            <option value="低收入戶學生（學雜費減免＋校內免住宿費）">低收入戶學生（學雜費減免＋校內免住宿費）</option>
                        </select>
                    </label>
                    <label class="block space-y-1">
                        <span class="text-xs font-semibold text-slate-700">學生聯絡電話 <span class="text-rose-600">*</span></span>
                        <input name="phone" required maxlength="30" placeholder="例：0912-345-678"
                            class="w-full border border-slate-300 rounded px-2.5 py-2 text-sm">
                    </label>
                    <label class="block space-y-1">
                        <span class="text-xs font-semibold text-slate-700">低收入戶證明核發機關 <span class="text-rose-600">*</span></span>
                        <input name="cert_issuer" required maxlength="100" placeholder="例：臺北市內湖區公所"
                            class="w-full border border-slate-300 rounded px-2.5 py-2 text-sm">
                    </label>
                    <label class="block space-y-1">
                        <span class="text-xs font-semibold text-slate-700">證明書字號 <span class="text-rose-600">*</span></span>
                        <input name="cert_no" required maxlength="100" placeholder="例：北市內社字第 1150012345 號"
                            class="w-full border border-slate-300 rounded px-2.5 py-2 text-sm">
                    </label>
                    <label class="block space-y-1">
                        <span class="text-xs font-semibold text-slate-700">證明書有效期限 <span class="text-rose-600">*</span></span>
                        <input name="cert_valid_until" type="date" required
                            class="w-full border border-slate-300 rounded px-2.5 py-2 text-sm">
                    </label>
                    <label class="block space-y-1">
                        <span class="text-xs font-semibold text-slate-700">法定代理人 / 家長姓名 <span class="text-rose-600">*</span></span>
                        <input name="guardian_name" required maxlength="50" placeholder="例：王大明"
                            class="w-full border border-slate-300 rounded px-2.5 py-2 text-sm">
                    </label>
                    <label class="block space-y-1">
                        <span class="text-xs font-semibold text-slate-700">與申請人關係 <span class="text-rose-600">*</span></span>
                        <select name="guardian_relation" required class="w-full border border-slate-300 rounded px-2.5 py-2 text-sm bg-white">
                            <option value="父親">父親</option>
                            <option value="母親">母親</option>
                            <option value="監護人">監護人</option>
                            <option value="其他法定代理人">其他法定代理人</option>
                        </select>
                    </label>
                    <label class="block space-y-1">
                        <span class="text-xs font-semibold text-slate-700">家長聯絡電話 <span class="text-rose-600">*</span></span>
                        <input name="guardian_phone" required maxlength="30" placeholder="例：0911-222-333"
                            class="w-full border border-slate-300 rounded px-2.5 py-2 text-sm">
                    </label>
                    <label class="block space-y-1 sm:col-span-2 lg:col-span-3">
                        <span class="text-xs font-semibold text-slate-700">是否同時申請校內免住宿費 <span class="text-rose-600">*</span></span>
                        <select name="dorm_waiver" required class="w-full border border-slate-300 rounded px-2.5 py-2 text-sm bg-white">
                            <option value="否（僅申請學雜費減免）">否（僅申請學雜費減免）</option>
                            <option value="是（同時申請校內免住宿費）">是（同時申請校內免住宿費）</option>
                        </select>
                    </label>
                </div>

                <!-- 證明文件上傳區 -->
                <div class="rounded border border-slate-200 bg-slate-50/70 p-4 space-y-3">
                    <div class="text-xs font-bold text-slate-800">📎 上傳證明文件（支援 PDF、JPG、PNG、WEBP，單檔 10 MB 以內）</div>
                    <div class="grid grid-cols-1 md:grid-cols-3 gap-3 text-xs">
                        <label class="block space-y-1 bg-white border border-slate-200 rounded p-3">
                            <span class="font-semibold text-slate-800">1. 低收入戶證明書 <span class="text-rose-600">*</span></span>
                            <span class="block text-[11px] text-slate-500">須在有效期限內且載明學生姓名與身分證字號</span>
                            <input type="file" name="low_income_cert" accept=".pdf,.jpg,.jpeg,.png,.webp" required class="block w-full text-xs mt-1">
                        </label>
                        <label class="block space-y-1 bg-white border border-slate-200 rounded p-3">
                            <span class="font-semibold text-slate-800">2. 戶口名簿 / 全戶戶籍謄本 <span class="text-rose-600">*</span></span>
                            <span class="block text-[11px] text-slate-500">三個月內含詳細記事，須含學生與家長資料</span>
                            <input type="file" name="household_doc" accept=".pdf,.jpg,.jpeg,.png,.webp" required class="block w-full text-xs mt-1">
                        </label>
                        <label class="block space-y-1 bg-white border border-slate-200 rounded p-3">
                            <span class="font-semibold text-slate-800">3. 免住宿切結書 / 補充文件 <span class="text-slate-400">(選填)</span></span>
                            <span class="block text-[11px] text-slate-500">申請校內免住宿費或補件時一併上傳</span>
                            <input type="file" name="dorm_waiver_doc" accept=".pdf,.jpg,.jpeg,.png,.webp" class="block w-full text-xs mt-1">
                        </label>
                    </div>
                </div>

                <label class="block space-y-1">
                    <span class="text-xs font-semibold text-slate-700">補充說明 <span class="font-normal text-slate-400">(選填)</span></span>
                    <textarea name="note" rows="2" maxlength="300" placeholder="如有校內住宿床位需求、補件說明或家庭狀況可在此補充"
                        class="w-full border border-slate-300 rounded px-2.5 py-2 text-sm"></textarea>
                </label>

                <label class="flex items-start gap-2 rounded border border-ukn-200 bg-ukn-50/50 p-3 text-xs text-slate-800 cursor-pointer">
                    <input type="checkbox" name="no_duplicate_aid_check" required class="mt-0.5 shrink-0">
                    <span><strong>切結聲明：</strong>本人與法定代理人確認本學期<strong>未重複請領</strong>行政院減免學雜費方案、弱勢學生助學計畫或其他政府公費補助，且所填資料與上傳證明皆屬實，如有不實願負相關責任並繳回減免款項。</span>
                </label>

                <div class="flex flex-wrap items-center justify-end gap-2">
                    <button type="submit" id="lowIncomeSubmitBtn"
                        class="bg-ukn-800 hover:bg-ukn-900 text-white font-bold rounded px-6 py-2.5 text-sm transition cursor-pointer">
                        📤 送出低收入戶線上申請
                    </button>
                </div>
            </form>`;
    }

    appsList.innerHTML = apps.length
        ? apps.map(a => appCard(a)).join('')
        : '<div class="p-4 text-center text-xs text-slate-500 bg-slate-50 rounded border border-slate-200">目前尚無低收入戶減免申請紀錄，填寫上方表單並上傳證明文件即可線上送出。</div>';
}

async function submitLowIncomeForm(event) {
    event.preventDefault();
    const form = event.target;
    const btn = document.getElementById('lowIncomeSubmitBtn');
    const fd = new FormData(form);
    if (!form.querySelector('input[name="no_duplicate_aid_check"]')?.checked) {
        toast('請先勾選未重複請領切結聲明', 'error');
        return;
    }
    fd.set('no_duplicate_aid', '已確認未重複請領行政院學雜費減免或其他政府公費補助');
    if (btn) { btn.disabled = true; btn.textContent = '送出中…'; }
    try {
        const res = await api('/api/applications/low-income', { method: 'POST', body: fd });
        toast(res.message || '低收入戶線上申請已送出');
        await Promise.all([loadLowIncomePage(), loadOnlineApps()]);
    } catch (e) {
        toast(e.message, 'error');
        if (btn) { btn.disabled = false; btn.textContent = '📤 送出低收入戶線上申請'; }
    }
}

async function prefillLowIncomeFromApp(appId) {
    if (typeof switchTab === 'function' && currentTabId !== 'tab-lowincome') {
        switchTab('tab-lowincome');
    }
    await loadLowIncomePage();
    const prev = (lowIncomeConfigCache?.applications || []).find(a => a.id === appId)
        || (onlineAppsCache || []).find(a => a.id === appId);
    const form = document.getElementById('lowIncomeApplyForm');
    if (prev && prev.fields && form) {
        Object.entries(prev.fields).forEach(([k, v]) => {
            const el = form.elements[k];
            if (el && el.type !== 'file' && el.type !== 'checkbox') el.value = v;
        });
        toast('已帶入先前填寫的資料，請重新檢附證明文件後送出');
        form.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }
}

if (typeof tabLoaders !== 'undefined') {
    tabLoaders['tab-lowincome'] = loadLowIncomePage;
}
