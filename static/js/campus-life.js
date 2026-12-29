// Smart UKN 新功能畫面 (校務申請、校園生活與社群)：獎助學金檢核、宿舍與總務、教室 / 櫃子租借、
// 校園地圖與老師辦公室、天氣交通、班級通知。
// 依賴 campus-shell.js 與 campus-features.js 的共用函式 (api、toast、esc、statusBadge…)。

// =====================================================================
// 獎助學金資格自我檢核
// =====================================================================

let scholarshipData = [];
let scholarshipAuto = null;
let scholarshipCategory = '';

// 12/27：從智慧搜尋「看身分」點名稱進來 (#scholarship-11) → 捲到那一項並標出來；在「不符合」裡就先展開。
// 比對結果還沒載完就先記著，載完再捲；家長看不到要看身分的項目，捲到「另有 N 項要看身分別」那段
let schFocusPending = null;
let schMatchLoaded = false;
function focusScholarshipItem(id) {
    const el = document.getElementById(`sch-match-${Number(id)}`) || (schMatchLoaded
        ? document.getElementById('sch-identity-hidden') || document.getElementById('scholarshipMatchSection') : null);
    if (!el) { schFocusPending = Number(id); return false; }
    schFocusPending = null;
    const box = el.closest('details');
    if (box) box.open = true;
    setTimeout(() => {
        el.scrollIntoView({ behavior: 'smooth', block: 'center' });
        el.classList.add('ring-2', 'ring-amber-400');
        setTimeout(() => el.classList.remove('ring-2', 'ring-amber-400'), 2500);
    }, 50);
    return true;
}

// 系統自動比對 (/api/scholarships/match)：獎助學金符合資格 Email 推播依這份結果判斷
async function loadScholarshipMatch() {
    const section = document.getElementById('scholarshipMatchSection');
    const body = document.getElementById('scholarshipMatchBody');
    if (!isLoggedIn() || !['學生', '家長'].includes(currentUser.role)) { section.classList.add('hidden'); return; }
    if (!body.children.length) { body.innerHTML = skeletonHtml('list', 4); section.classList.remove('hidden'); }
    try {
        const [r, drafts] = await Promise.all([api('/api/scholarships/match'),
            currentUser.role === '學生' ? api('/api/scholarships/drafts').then(x => x.data || []).catch(() => []) : []]);
        schDrafts = Object.fromEntries(drafts.map(d => [d.scholarship_id, d]));
        section.classList.remove('hidden');
        document.getElementById('scholarshipMatchParentNote').classList.toggle('hidden', currentUser.role !== '家長');

        const row = (s) => `
            <div id="sch-match-${Number(s.id)}" class="rounded border ${s.is_urgent ? 'border-rose-300 bg-rose-50/40' : 'border-slate-200'} p-3 space-y-1.5 scroll-mt-20">
                <div class="flex items-start justify-between gap-2">
                    <div class="font-bold text-slate-900 text-sm">${esc(s.name)}</div>
                    ${s.rolling ? statusBadge('長期受理', 'green') : statusBadge(s.is_urgent ? `${mmdd(s.deadline)} 截止 (剩 ${s.days_left} 天)` : `${mmdd(s.deadline)} 截止`, s.is_urgent ? 'red' : 'amber')}
                </div>
                <div class="text-xs text-slate-500">${esc(s.provider || '')} ${s.amount ? '· ' + esc(s.amount) : ''}</div>
                ${s.missing && s.missing.length ? `<div class="text-xs text-slate-600">${s.missing.map(esc).join('、')}</div>` : ''}
                ${schSysChecks(s).length && s.status !== '不符合' ? `<div class="text-[11px] text-emerald-800">系統已判斷：${schSysChecks(s).map(c => `${esc(c.item)} ${c.passed ? '✓' : '✗'}`).join('・')}</div>` : ''}
                ${r.can_apply && s.status !== '不符合' ? schSelfTickHtml(s) : ''}
                ${schOtherChecks(s, r.can_apply).length ? `<div class="text-[11px] text-amber-800 bg-amber-50 border border-amber-100 rounded px-2 py-1">要先確認：${schOtherChecks(s, r.can_apply).map(c => esc(c.reason) + (c.url ? ` <a href="${esc(c.url)}" target="_blank" rel="noopener" class="underline text-blue-700">學校公告</a>` : '')).join('、')}${(s.notes || []).length ? '' : [...new Set(schOtherChecks(s, r.can_apply).map(c => c.ref).filter(Boolean))].map(t => `<div class="text-slate-600">參考：${esc(t)}</div>`).join('')}</div>` : ''}
                ${(s.notes || []).length ? `<div class="text-[11px] text-slate-600">${s.notes.map(esc).join('；')}</div>` : ''}
                ${schApplyChannel(s, r.can_apply)}
                ${s.status !== '不符合' ? `<div class="flex flex-wrap gap-x-3 text-xs">
                    <a href="/scholarship/${Number(s.id)}/form-template" target="_blank" rel="noopener" class="text-ukn-700 hover:underline">📄 下載申請表範本</a>
                    <a href="/scholarship/${Number(s.id)}/form-template?mode=sample" target="_blank" rel="noopener" class="text-ukn-700 hover:underline">看填寫範例（含示範印章）</a>
                </div>` : ''}
                ${r.can_apply && s.status !== '不符合' ? schApplyForm(s) : ''}
            </div>`;

        const section_html = (title, items, emptyText) => `
            <div>
                <div class="text-xs font-bold text-slate-500 mb-1.5">${esc(title)}（${items.length}）</div>
                ${items.length ? `<div class="grid grid-cols-1 md:grid-cols-2 gap-2">${items.map(row).join('')}</div>`
                    : `<div class="text-xs text-slate-400">${esc(emptyText)}</div>`}
            </div>`;

        // 12/17：依登入者的基本資料與成績篩選，先列能申請的；不符合的收起來 (看得到原因)
        // 12/24：分成確定符合／要確認／不符合；差一點的放在不符合最前面並標出來
        const no = [...(r.partial || []), ...(r.ineligible || [])];
        // 12/29：要看身分的 (清寒、弱勢、原住民、身障…) 放最上面一區，學生一進來就看得到、自己勾選；勾了會移到「確定符合」
        const identityRows = (r.confirm || []).filter(s => (s.tick_items || []).length && (s.self_checks || []).some(c => c.identity));
        const otherConfirm = (r.confirm || []).filter(s => !identityRows.includes(s));
        body.innerHTML = '<p class="text-[11px] text-slate-500">🔒 家庭經濟與身分資料屬個資，平台不讀取，由學生自行勾選。</p>' +
            (identityRows.length ? section_html('🙋 看身分（符合的話請自己勾選，勾了會移到確定符合；正式資格由承辦單位審查）', identityRows, '') : '') +
            section_html('✅ 確定符合', r.eligible, '目前沒有確定符合的項目') +
            section_html('🟡 要確認（系統判斷不了的條件，或系統沒有成績紀錄）', otherConfirm, '沒有要確認的項目') +
            (no.length ? `<details class="rounded border border-slate-200 bg-slate-50 p-3"><summary class="cursor-pointer text-xs font-bold text-slate-600">不符合（${no.length}）</summary>
                <ul class="mt-2 space-y-1.5">${no.map(x => `<li id="sch-match-${Number(x.id)}" class="text-xs text-slate-600 break-words scroll-mt-20"><b class="text-slate-800">${esc(x.name)}</b>${x.near ? '<span class="text-amber-700">（差一點）</span>' : ''}：${(x.missing || []).map(esc).join('、')}</li>`).join('')}</ul></details>` : '') +
            ((r.identity_hidden || []).length ? `<div id="sch-identity-hidden" class="text-xs text-slate-500 rounded border border-slate-200 px-3 py-2 scroll-mt-20">另有 ${r.identity_hidden.length} 項要看身分別（${r.identity_hidden.map(x => esc(x.name)).join('、')}），身分別只有學生本人看得到，請學生本人登入查看。</div>` : '');
        schMatchLoaded = true;
        if (schFocusPending) focusScholarshipItem(schFocusPending);
    } catch (e) {
        section.classList.add('hidden');
        console.error(e);
    }
}

// 12/29 個資：身分／家庭經濟條件平台不讀，學生在每一項旁自己勾選；勾選只存學生自己的帳號 (老師、家長看不到)
const schSysChecks = s => (s.checks || []).filter(c => !c.self);
const schOtherChecks = (s, canTick) => (s.self_checks || []).filter(c => !(canTick && c.identity && (s.tick_items || []).length));
function schSelfTickHtml(s) {
    const items = s.tick_items || [];
    if (!items.length) return '';
    return `<label class="flex items-start gap-2 text-xs rounded border px-2 py-1.5 cursor-pointer ${s.self_ticked ? 'border-emerald-200 bg-emerald-50 text-emerald-900' : 'border-amber-200 bg-amber-50 text-amber-900'}">
        <input type="checkbox" class="mt-0.5 h-4 w-4 shrink-0" ${s.self_ticked ? 'checked' : ''} onchange="toggleScholarshipSelfTick(${Number(s.id)}, this)">
        <span class="min-w-0 break-words">${s.self_ticked ? '你已勾選' : '我符合'}：${items.map(esc).join('、')}<span class="block text-[11px] ${s.self_ticked ? 'text-emerald-700' : 'text-amber-700'}">身分條件請自己勾選，正式資格由承辦單位審查（勾選只有你自己看得到）</span></span>
    </label>`;
}
async function toggleScholarshipSelfTick(id, box) {
    box.disabled = true;
    try {
        toast((await api(`/api/scholarships/${id}/self-tick`, { method: 'PUT', json: { checked: box.checked } })).message);
        await loadScholarshipMatch();
        focusScholarshipItem(id);
    } catch (e) {
        box.checked = !box.checked;
        box.disabled = false;
        toast(e.message || '勾選沒有存到，請再試一次', 'error');
    }
}

// 申請管道 (12/17)：線上 → 連到學校申請系統；紙本 → 列辦理程序 (哪裡拿表、準備什麼、送到哪、截止日)
function schApplyChannel(s, canApply) {
    const a = s.apply;
    if (!a || s.status === '不符合') return '';
    const steps = `<ol class="list-decimal pl-5 space-y-0.5 text-slate-700">${a.steps.map(t => `<li class="break-words">${esc(t)}</li>`).join('')}</ol>`;
    if (a.mode === '本系統') {
        return `<div class="space-y-1.5 text-xs">
            <div><span class="inline-block border border-emerald-300 bg-emerald-50 text-emerald-800 rounded px-1.5 py-0.5 font-semibold">本系統線上送件</span> <span class="text-slate-600">${esc(a.office)}審核</span></div>
            ${steps}</div>`;
    }
    if (a.mode === '線上') {
        return `<div class="space-y-1.5 text-xs">
            <div><span class="inline-block border border-emerald-300 bg-emerald-50 text-emerald-800 rounded px-1.5 py-0.5 font-semibold">線上申請</span> <span class="text-slate-600">${esc(a.label)}</span></div>
            ${canApply ? `<a href="${esc(a.url)}" target="_blank" rel="noopener noreferrer" class="inline-block bg-ukn-800 hover:bg-ukn-900 text-white font-bold rounded px-3 py-1.5">到${esc(a.label)} ↗</a>` : ''}
            <details><summary class="cursor-pointer text-ukn-700">怎麼申請</summary><div class="mt-1">${steps}</div></details></div>`;
    }
    return `<details class="rounded border border-amber-200 bg-amber-50/50 p-2 text-xs" ${s.status === '確定符合' ? 'open' : ''}>
        <summary class="cursor-pointer font-semibold text-amber-900"><span class="inline-block border border-amber-300 bg-white rounded px-1.5 py-0.5 mr-1">紙本申請</span>辦理程序</summary>
        <div class="mt-1.5 space-y-1.5">${steps}
            <div class="text-slate-600 break-words">送件地點：${esc(a.office)}・${esc(a.location)}・${esc(a.phone)}</div>
            ${a.url ? `<a href="${esc(a.url)}" target="_blank" rel="noopener noreferrer" class="inline-block border border-slate-300 bg-white hover:border-ukn-500 rounded px-2.5 py-1">${esc(a.label)} ↗</a>` : ''}
        </div></details>`;
}

// ---------- 線上申請：上傳文件 → 審核 → 電子章核定通知 (scholarship_apply 套件) ----------

const SCH_MAX_MB = 5, SCH_MAX_FILES = 5, SCH_MAX_TOTAL_MB = 15;
const SCH_STATUS_TONE = { '審核中': 'blue', '已核准': 'green', '已退回': 'red', '已撤回': 'gray' };
const schSize = b => b >= 1048576 ? `${(b / 1048576).toFixed(1)} MB` : `${Math.max(1, Math.round(b / 1024))} KB`;

// 自動暫存：選好檔案就上傳存進帳號、備註打完就存；下次 (換台電腦也可以) 打開還在，送出後清掉
let schDrafts = {};
const schNoteTimers = {}, schNotePending = {};

function schDraftFilesHtml(schId) {
    const d = schDrafts[schId];
    if (!d || !d.files.length) return '';
    return `<div class="rounded bg-white border border-slate-200 p-2 space-y-1">
        <div class="font-bold text-slate-700">已暫存的文件（還沒送出）</div>
        ${d.files.map((f, i) => `<div class="flex items-center justify-between gap-2 min-w-0">
            ${f.secure_doc ? SecureDocs.fileChip(f) : `<a href="${esc(f.url)}" target="_blank" rel="noopener" class="text-ukn-700 hover:underline truncate">📄 ${esc(f.name)} <span class="text-slate-400">${schSize(f.size)}</span></a>`}
            <button type="button" onclick="removeScholarshipDraftFile(${Number(schId)}, ${i})" class="shrink-0 text-rose-700 hover:underline">移除</button>
        </div>`).join('')}
    </div>`;
}

function schDraftStatus(schId) {
    const d = schDrafts[schId];
    return d && d.saved_at ? `💾 已自動暫存（${esc(d.saved_at.slice(5, 16))}），下次打開會接著填` : '選好檔案、打完備註都會自動暫存，文件還沒備齊可以先離開';
}

function schRefreshDraft(schId) {
    const form = document.querySelector(`form[data-sch-form="${Number(schId)}"]`);
    if (!form) return;
    form.querySelector('[data-sch-draft-files]').innerHTML = schDraftFilesHtml(schId);
    form.querySelector('[data-sch-draft-status]').textContent = schDraftStatus(schId);
    const tag = form.closest('details').querySelector('[data-sch-draft-tag]');
    const d = schDrafts[schId];
    tag.textContent = d ? `（已暫存${d.files.length ? ` ${d.files.length} 個文件` : ''}）` : '';
}

function schApplyForm(s) {
    const id = Number(s.id), d = schDrafts[id];
    return `
        <details class="rounded border border-ukn-200 bg-ukn-50/40" ${d ? 'open' : ''}>
            <summary class="cursor-pointer select-none px-3 py-1.5 text-xs font-bold text-ukn-800">📎 ${s.apply && s.apply.mode === '本系統' ? '線上送件' : '也可以在本系統線上送件'}（上傳證明文件）<span data-sch-draft-tag class="text-amber-700">${d ? `（已暫存${d.files.length ? ` ${d.files.length} 個文件` : ''}）` : ''}</span></summary>
            <form data-sch-form="${id}" onsubmit="submitScholarshipApply(event, ${id})" class="p-3 space-y-2 text-xs">
                <div class="text-slate-600">需要檢附：${(s.required_docs || []).map(esc).join('、')}</div>
                <div data-sch-draft-files>${schDraftFilesHtml(id)}</div>
                <input type="file" name="files" multiple onchange="uploadScholarshipDraftFiles(this, ${id})" accept=".pdf,.jpg,.jpeg,.png,application/pdf,image/jpeg,image/png" class="block w-full text-xs">
                <div class="text-[11px] text-slate-500">PDF、JPG、PNG，每個檔案 ${SCH_MAX_MB} MB 以內，最多 ${SCH_MAX_FILES} 個；上傳後自動遮蔽個資</div>
                ${SecureDocs.demoLinks()}
                <input name="note" maxlength="300" placeholder="備註（選填）" value="${esc(d ? d.note : '')}" oninput="queueScholarshipDraftNote(this, ${id})" class="w-full border border-slate-300 rounded px-2 py-1.5">
                ${schOtherChecks(s, true).length ? `<label class="flex items-start gap-2 text-xs text-amber-900 bg-amber-50 border border-amber-200 rounded px-2 py-1.5"><input type="checkbox" name="self_confirm" value="1" required class="mt-0.5">
                    <span>我確認：${schOtherChecks(s, true).map(c => esc(c.reason.replace(/：[^：]*自己勾選$/, ''))).join('、')}（系統查不到，請自己勾選，並上傳證明文件）</span></label>` : ''}
                ${(s.tick_items || []).length && !s.self_ticked ? '<div class="text-[11px] text-amber-800">送出前請先在上方勾選身分條件</div>' : ''}
                <div data-sch-draft-status class="text-[11px] text-emerald-700">${schDraftStatus(id)}</div>
                <div class="flex flex-wrap gap-2">
                    <button class="bg-ukn-800 hover:bg-ukn-900 text-white font-bold rounded px-3 py-1.5">送出申請</button>
                    ${d ? `<button type="button" onclick="discardScholarshipDraft(${id})" class="border border-slate-300 hover:bg-slate-50 rounded px-3 py-1.5">清除暫存</button>` : ''}
                </div>
            </form>
        </details>`;
}

function schLocalCheck(files, kept) {
    if (files.length + kept.length > SCH_MAX_FILES) return `最多上傳 ${SCH_MAX_FILES} 個檔案${kept.length ? `（暫存裡已經有 ${kept.length} 個）` : ''}`;
    const big = files.find(f => f.size > SCH_MAX_MB * 1048576);
    if (big) return `「${big.name}」超過 ${SCH_MAX_MB} MB（目前 ${schSize(big.size)}），請壓縮後再上傳`;
    const total = files.reduce((n, f) => n + f.size, 0) + kept.reduce((n, f) => n + f.size, 0);
    if (total > SCH_MAX_TOTAL_MB * 1048576) return `檔案合計超過 ${SCH_MAX_TOTAL_MB} MB（目前 ${schSize(total)}），請壓縮或分開送件`;
    return '';
}

// 證明文件：每個檔案先上傳到 secure_docs 自動遮蔽個資 → 學生確認遮蔽範圍 → 加進暫存 (存的是遮蔽版 + 加密原件)
async function uploadScholarshipDraftFiles(input, schId) {
    const files = [...input.files];
    input.value = '';
    if (!files.length) return;
    // 先在瀏覽器擋一次，免得等上傳完才知道太大；後端還會再檢查
    const bad = schLocalCheck(files, (schDrafts[schId] || { files: [] }).files);
    if (bad) return toast(bad, 'error');
    for (const file of files) {
        const doc = await SecureDocs.edit(file, 'scholarship');
        if (!doc) continue;
        try {
            const r = await api(`/api/scholarships/${schId}/draft/secure-docs`, { json: { doc_id: doc.id } });
            schDrafts[schId] = r.data;
            toast(r.message);
        } catch (err) { toast(err.message, 'error'); }
        schRefreshDraft(schId);
    }
}

function queueScholarshipDraftNote(input, schId) {
    clearTimeout(schNoteTimers[schId]);
    input.form.querySelector('[data-sch-draft-status]').textContent = '輸入中…';
    schNotePending[schId] = input.value;
    schNoteTimers[schId] = setTimeout(async () => {
        delete schNotePending[schId];
        try {
            const r = await api(`/api/scholarships/${schId}/draft`, { method: 'PUT', json: { note: input.value } });
            if (r.data.files.length || r.data.note) schDrafts[schId] = r.data; else delete schDrafts[schId];
        } catch (err) { toast(err.message, 'error'); }
        schRefreshDraft(schId);
    }, 800);
}

async function removeScholarshipDraftFile(schId, index) {
    try {
        const r = await api(`/api/scholarships/${schId}/draft/files/${index}`, { method: 'DELETE' });
        if (r.data.files.length || r.data.note) schDrafts[schId] = r.data; else delete schDrafts[schId];
        toast(r.message);
    } catch (err) { toast(err.message, 'error'); }
    schRefreshDraft(schId);
}

async function discardScholarshipDraft(schId) {
    if (!confirm('要清除這份暫存嗎？已上傳的文件也會一起刪掉。')) return;
    try {
        toast((await api(`/api/scholarships/${schId}/draft`, { method: 'DELETE' })).message);
        delete schDrafts[schId];
        loadScholarshipMatch();
    } catch (err) { toast(err.message, 'error'); }
}

async function submitScholarshipApply(e, schId) {
    e.preventDefault();
    const form = e.target;
    clearTimeout(schNoteTimers[schId]);
    const kept = (schDrafts[schId] || { files: [] }).files;
    const files = [...form.files.files];
    if (!kept.length && !files.length) return toast('請至少上傳 1 個證明文件', 'error');
    const bad = schLocalCheck(files, kept);
    if (bad) return toast(bad, 'error');
    const btn = form.querySelector('button:not([type="button"])');
    btn.disabled = true;
    btn.textContent = '送出中…';
    try {
        const r = await api(`/api/scholarships/${schId}/apply`, { method: 'POST', body: new FormData(form) });
        toast(r.message);
        delete schDrafts[schId];
        form.closest('details').open = false;
        form.reset();
        schRefreshDraft(schId);
        loadScholarshipApps();
    } catch (err) { toast(err.message, 'error'); }
    btn.disabled = false;
    btn.textContent = '送出申請';
}

function schAppCard(a, staff) {
    const files = a.files.map(f => f.secure_doc ? `<div>${SecureDocs.fileChip(f)}</div>`
        : `<a href="${esc(f.url)}" target="_blank" rel="noopener" class="block text-ukn-700 hover:underline">📄 ${esc(f.name)} <span class="text-slate-400">${schSize(f.size)}</span></a>`).join('');
    const stamp = a.stamp ? `<div class="text-xs text-emerald-800 bg-emerald-50 border border-emerald-200 rounded px-2.5 py-1.5">🔴 已蓋電子章：${esc(a.stamp.no)} · 驗證碼 <span class="font-mono">${esc(a.stamp.code)}</span></div>` : '';
    const actions = staff && a.status === '審核中' ? `
        <div class="flex flex-wrap gap-2 pt-1">
            <input id="schReviewNote${a.id}" maxlength="200" placeholder="審核意見（退回必填）" class="flex-1 min-w-[12rem] border border-slate-300 rounded px-2 py-1.5 text-xs">
            <button onclick="reviewScholarshipApp(${a.id}, 'approve')" class="text-xs bg-emerald-700 hover:bg-emerald-800 text-white font-bold rounded px-3 py-1.5">核准並蓋章</button>
            <button onclick="reviewScholarshipApp(${a.id}, 'reject')" class="text-xs bg-rose-700 hover:bg-rose-800 text-white font-bold rounded px-3 py-1.5">退回</button>
        </div>` : '';
    return `
        <div class="rounded border border-slate-200 p-3 space-y-2">
            <div class="flex flex-wrap items-start justify-between gap-2">
                <div>
                    <div class="font-bold text-sm text-slate-900">${esc(a.scholarship_name)}</div>
                    ${staff && a.identity ? `<div class="text-[11px] text-slate-600">身分條件：${esc(a.identity)}</div>` : ''}
                    <div class="text-[11px] text-slate-500">${staff ? `${esc(a.student_id)} ${esc(a.student_name)} ${esc(a.class_name)} · ` : ''}送出 ${esc(a.submitted_at.slice(0, 16))}</div>
                </div>
                ${statusBadge(a.status, SCH_STATUS_TONE[a.status] || 'gray')}
            </div>
            <div class="text-xs space-y-0.5">${files}</div>
            ${a.note ? `<div class="text-xs text-slate-600">學生備註：${esc(a.note)}</div>` : ''}
            ${a.review_note ? `<div class="text-xs ${a.status === '已退回' ? 'text-rose-700' : 'text-slate-600'}">審核意見：${esc(a.review_note)}（${esc(a.reviewer)}）</div>` : ''}
            ${stamp}
            <div class="flex flex-wrap items-center gap-2">
                ${a.thread && typeof Interaction !== 'undefined' && (staff || currentUser.role === '學生') ? Interaction.threadButton('scholarship', a.id, a.thread, a.scholarship_name) : ''}
                ${a.thread && typeof Interaction !== 'undefined' && !staff && currentUser.role === '學生' && ['已核准', '已退回'].includes(a.status) ? Interaction.rateButton('scholarship', a.id, a.thread, a.scholarship_name) : ''}
                ${a.certificate_url ? `<a href="${esc(a.certificate_url)}" target="_blank" rel="noopener" class="text-xs bg-ukn-800 hover:bg-ukn-900 text-white rounded px-3 py-1.5">下載核定通知（電子章）</a>` : ''}
                ${!staff && a.status === '審核中' && currentUser.role === '學生' ? `<button onclick="withdrawScholarshipApp(${a.id})" class="text-xs border border-slate-300 hover:bg-slate-50 rounded px-3 py-1.5">撤回</button>` : ''}
            </div>
            ${actions}
        </div>`;
}

// 學生/家長：自己的申請；教職員/管理員：待審核清單
async function loadScholarshipApps() {
    const section = document.getElementById('scholarshipAppsSection');
    const body = document.getElementById('scholarshipAppsBody');
    const staff = isStaff();
    if (!isLoggedIn() || !(staff || ['學生', '家長'].includes(currentUser.role))) { section.classList.add('hidden'); return; }
    section.classList.remove('hidden');
    section.querySelector('[data-secure-log]')?.classList.toggle('hidden', currentUser.role !== '學生');
    if (staff) {
        document.getElementById('scholarshipAppsTitle').textContent = '📎 獎助學金送件審核';
        document.getElementById('scholarshipAppsHint').textContent = '確認文件無誤後按「核准並蓋章」，系統會產生核定字號與電子章驗證碼並通知學生；退回請寫原因。';
    }
    try {
        const r = await api(staff ? '/api/admin/scholarship-applications' : '/api/scholarships/applications/mine');
        body.innerHTML = r.data.length ? r.data.map(a => schAppCard(a, staff)).join('')
            : `<div class="text-xs text-slate-400">${staff ? '目前沒有待審核的申請' : '還沒有送出申請；在上方「符合資格」的項目可以直接線上申請。'}</div>`;
    } catch (e) { body.innerHTML = `<div class="text-sm text-rose-700">${esc(e.message)}</div>`; }
}

async function reviewScholarshipApp(id, action) {
    let note = document.getElementById(`schReviewNote${id}`)?.value || '';
    let tag = null;
    if (action === 'approve' && !confirm('確定核准並蓋上電子章？核准後無法撤銷。')) return;
    if (action === 'reject') {
        const picked = await Interaction.askReject(`獎助學金申請 #${id}`, note.trim());
        if (!picked) return;
        ({ note, tag } = picked);
    }
    try { toast((await api(`/api/admin/scholarship-applications/${id}/review`, { json: { action, note, tag } })).message); loadScholarshipApps(); }
    catch (e) { toast(e.message, 'error'); }
}

async function withdrawScholarshipApp(id) {
    if (!confirm('確定撤回這張申請？')) return;
    try { toast((await api(`/api/scholarships/applications/${id}/withdraw`, { json: {} })).message); loadScholarshipApps(); }
    catch (e) { toast(e.message, 'error'); }
}

async function loadScholarships() {
    const body = document.getElementById('scholarshipBody');
    if (!body.children.length) body.innerHTML = skeletonHtml('cards', 2);
    try {
        const r = await api('/api/campus/scholarships');
        scholarshipData = r.data;
        scholarshipAuto = r.auto;
        renderScholarships();
    } catch (e) { body.innerHTML = `<div class="text-sm text-rose-700">${esc(e.message)}</div>`; }
}

function filterScholarshipCategory(cat) {
    scholarshipCategory = cat;
    renderScholarships();
}

function renderScholarships() {
    const body = document.getElementById('scholarshipBody');
    const cats = [...new Set(scholarshipData.map(s => s.category).filter(Boolean))];
    const inCat = scholarshipCategory ? scholarshipData.filter(s => s.category === scholarshipCategory) : scholarshipData;
    // 12/17：登入學生依成績、證照自動判斷，系統判斷不符合的先收起來，只列可能可以申請的
    const autoNo = s => s.criteria.some(c => c.auto_value === false);
    const shown = scholarshipAuto ? inCat.filter(s => !autoNo(s)) : inCat;
    const hidden = scholarshipAuto ? inCat.filter(autoNo) : [];
    // 手機：分類一排橫向捲動 (不會只剩一個掉到第二行)，按鈕加高好點
    const catBar = cats.length ? `<div class="md:col-span-2 flex items-center gap-1.5 mb-1 overflow-x-auto -mx-1 px-1 pb-1 sm:flex-wrap sm:overflow-visible sm:pb-0">
        <button type="button" onclick="filterScholarshipCategory('')" class="shrink-0 text-xs font-bold px-3.5 py-2 sm:px-3 sm:py-1.5 rounded-full ${!scholarshipCategory ? 'bg-ukn-800 text-white' : 'bg-slate-100 text-slate-600 hover:bg-slate-200'}">全部</button>
        ${cats.map(c => `<button type="button" onclick="filterScholarshipCategory('${esc(c)}')" class="shrink-0 text-xs font-bold px-3.5 py-2 sm:px-3 sm:py-1.5 rounded-full ${scholarshipCategory === c ? 'bg-ukn-800 text-white' : 'bg-slate-100 text-slate-600 hover:bg-slate-200'}">${esc(c)}</button>`).join('')}
        </div>` : '';
    body.innerHTML = catBar + (scholarshipAuto?.avg != null ? `<div class="md:col-span-2 text-xs text-slate-600 bg-ukn-50 border border-ukn-100 rounded px-3 py-2">已依你的成績自動判斷部分條件（${esc(scholarshipAuto.term || '上')} 學期平均 ${scholarshipAuto.avg} 分，依學分加權${scholarshipAuto.credits != null ? `、修 ${scholarshipAuto.credits} 學分` : ''}${scholarshipAuto.year_conduct != null ? `、操行 ${scholarshipAuto.year_conduct} 分` : ''}），其他請自己勾選。</div>` : '') +
        shown.map(s => `
        <div class="rounded border ${s.expired ? 'border-slate-200 bg-slate-50 opacity-70' : 'border-slate-200 bg-white'} p-3.5 sm:p-4 space-y-3" data-sch="${s.id}" id="sch-card-${esc(s.id)}">
            <div class="flex flex-col sm:flex-row sm:items-start sm:justify-between gap-2">
                <div class="min-w-0"><div class="font-bold text-slate-900">${esc(s.name)}${s.category ? ` <span class="inline-block whitespace-nowrap text-[10px] font-normal text-ukn-700 border border-ukn-200 rounded-full px-2 py-0.5 ml-1 align-middle">${esc(s.category)}</span>` : ''}</div><div class="text-xs text-slate-500">${esc(s.office)} · ${esc(s.amount)}</div></div>
                <div class="flex flex-row-reverse sm:flex-col items-center sm:items-end justify-between sm:justify-start gap-1.5 shrink-0">
                    ${s.expired ? statusBadge('已截止', 'gray') : s.deadline ? statusBadge(`${mmdd(s.deadline)} 截止`, 'amber') : statusBadge('長期受理', 'green')}
                    <span data-sch-fav>${scholarshipFavButton(s)}</span>
                </div>
            </div>
            ${schCriteriaHtml(s)}
            <div data-sch-result class="text-sm font-semibold"></div>
            ${s.can_check ? '' : `<div class="text-[11px] text-slate-500">🔒 ${s.expired ? '已截止，條件不能再勾選' : (isLoggedIn() ? '只有學生本人可以勾選條件' : '登入學生帳號才能勾選條件，勾過的會幫你保存')}</div>`}
            ${(s.prepare || []).length ? `<div class="text-xs text-slate-600"><span class="font-semibold text-slate-700">📋 要準備：</span>${s.prepare.map(esc).join('、')}</div>` : ''}
            ${!s.expired && (s.apply_url || s.internal_id) ? `<div class="text-[11px] text-slate-500">申請管道：${s.internal_id ? '本系統線上申請（上傳證明文件）' : esc(s.apply_label || '官方申請頁')}</div>` : ''}
        </div>`).join('') +
        (hidden.length ? `<details class="md:col-span-2 rounded border border-slate-200 bg-slate-50 p-3"><summary class="cursor-pointer text-xs font-bold text-slate-600">依你的成績目前不符合（${hidden.length}）</summary>
            <ul class="mt-2 space-y-1">${hidden.map(s => `<li class="text-xs text-slate-600 break-words"><b class="text-slate-800">${esc(s.name)}</b>：${s.criteria.filter(c => c.auto_value === false).map(c => esc(c.text)).join('、')}</li>`).join('')}</ul></details>` : '') +
        '<p class="md:col-span-2 text-[11px] text-slate-400">獎助學金項目為示範資料，實際條件與金額以學務處課外活動組或各主辦機關最新公告為準。</p>';
    shown.forEach(s => updateScholarship(s.id));
}

// 12/24：系統已判斷的條件 (成績、證照、有登記的身分別) 和要自己勾的條件分開顯示；系統判斷的不能改
function schCriteriaHtml(s) {
    const rows = s.criteria.map((c, ci) => ({ c, ci }));
    const sys = rows.filter(r => r.c.source === 'system'), self = rows.filter(r => r.c.source !== 'system');
    const sysHtml = sys.map(({ c, ci }) => `
        <label class="flex items-start gap-2 text-sm text-slate-700">
            <input type="checkbox" data-crit="${ci}" ${c.auto_value ? 'checked' : ''} disabled class="mt-1 h-4 w-4">
            <span>${esc(c.text)} <span class="text-[11px] font-semibold ${c.auto_value ? 'text-emerald-700' : 'text-rose-700'}">（系統判斷：${c.auto_value ? '符合' : '不符合'}）</span></span>
        </label>`).join('');
    const selfHtml = self.map(({ c, ci }) => `
        <label class="flex items-start gap-2 text-sm ${s.can_check ? 'cursor-pointer' : 'cursor-not-allowed text-slate-500'}">
            <input type="checkbox" data-crit="${ci}" onchange="updateScholarship('${s.id}', true)" ${c.checked ? 'checked' : ''} ${s.can_check ? '' : 'disabled'} class="mt-1 h-4 w-4">
            <span>${esc(c.text)}${c.hint && s.can_check ? ` <span class="text-[11px] text-amber-700">（${esc(c.hint)}）</span>` : ''}</span>
        </label>`).join('');
    return `<div class="space-y-2">
        ${sys.length ? `<div class="rounded border border-emerald-100 bg-emerald-50/40 px-2.5 py-2 space-y-1"><div class="text-[11px] font-bold text-emerald-800">系統已判斷</div>${sysHtml}</div>` : ''}
        ${self.length ? `<div class="rounded border border-amber-100 bg-amber-50/30 px-2.5 py-2 space-y-1"><div class="text-[11px] font-bold text-amber-800">要自己勾的條件</div>${selfHtml}</div>` : ''}
    </div>`;
}

// 收藏 (只有學生本人)：收藏後貼在證照牆，通知中心提醒要準備的文件；已截止的只能取消、不能新收藏
function scholarshipFavButton(s) {
    if (currentUser?.role !== '學生' || (s.expired && !s.favorited)) return '';
    return s.favorited
        ? `<button type="button" onclick="toggleScholarshipFav('${esc(s.id)}', false)" aria-pressed="true" class="text-xs font-bold text-amber-800 bg-amber-100 border border-amber-300 rounded px-2 py-1 hover:bg-amber-200">★ 已收藏</button>`
        : `<button type="button" onclick="toggleScholarshipFav('${esc(s.id)}', true)" aria-pressed="false" class="text-xs font-bold text-slate-600 border border-slate-300 rounded px-2 py-1 hover:border-amber-400 hover:text-amber-800">☆ 收藏</button>`;
}

async function toggleScholarshipFav(id, on) {
    try {
        const r = await api(`/api/campus/scholarships/${encodeURIComponent(id)}/favorite`, { json: { on } });
        toast(r.message);
    } catch (e) { toast(e.message, 'error'); return; }
    if (!on && typeof closeModal === 'function') closeModal();
    // 三個地方一起更新：獎助學金檢核卡片、證照牆、通知中心
    // 只換收藏按鈕，不重畫整張卡片，學生已經勾的條件不會被清掉
    const s = scholarshipData.find(x => x.id === id);
    if (s) {
        s.favorited = on;
        const slot = document.querySelector(`[data-sch="${CSS.escape(id)}"] [data-sch-fav]`);
        if (slot) slot.innerHTML = scholarshipFavButton(s);
    }
    if (document.getElementById('certBoard') && typeof renderCertBoard === 'function')
        renderCertBoard(certBoardItems.filter(it => !it.sch));
    if (typeof loadScholarshipFavsForHome === 'function') loadScholarshipFavsForHome();
}

function scholarshipApplyButton(s) {
    const cls = 'ml-2 inline-flex items-center gap-1 align-middle text-xs font-bold bg-ukn-800 hover:bg-ukn-900 text-white rounded px-3 py-1.5';
    if (s.internal_id) return `<button type="button" onclick="openInternalScholarshipApply(${Number(s.internal_id)})" class="${cls}">📎 線上申請</button>`;
    if (s.apply_url) return `<a href="${esc(s.apply_url)}" target="_blank" rel="noopener noreferrer" class="${cls}" title="${esc(s.apply_label || '')}">前往申請 ↗</a>`;
    return '';
}

// 本系統可線上申請的獎學金：申請表在本頁上方「系統自動比對」區 (要先通過系統的資格比對才能送件)
function openInternalScholarshipApply(internalId) {
    if (!isLoggedIn() || currentUser.role !== '學生') return toast('請先用學生帳號登入，才能線上申請', 'error');
    const form = document.querySelector(`#scholarshipMatchBody form[onsubmit*="submitScholarshipApply(event, ${internalId})"]`);
    if (!form) return toast('系統比對你目前還不符合這項獎學金的送件資格 (或已截止)，請看上方「系統自動比對」的說明', 'error');
    const box = form.closest('details');
    box.open = true;
    box.scrollIntoView({ behavior: 'smooth', block: 'center' });
}

function updateScholarship(id, save) {
    const card = document.querySelector(`[data-sch="${id}"]`);
    const boxes = [...card.querySelectorAll('[data-crit]')];
    const miss = boxes.filter(b => !b.checked).length;
    const el = card.querySelector('[data-sch-result]');
    const s = scholarshipData.find(x => String(x.id) === String(id));
    el.className = `text-sm font-semibold ${s && s.expired ? 'text-slate-500' : miss ? 'text-amber-800' : 'text-emerald-700'}`;
    el.textContent = s && s.expired ? (miss ? `已截止（當時還有 ${miss} 項沒勾）` : '已截止') : miss ? `還有 ${miss} 項條件不符合或還沒確認` : '✓ 條件都符合，可以申請！';
    // 條件都符合：旁邊直接放「前往申請」，不用自己再去找申請入口
    if (s && !s.expired && !miss) el.insertAdjacentHTML('beforeend', scholarshipApplyButton(s));
    if (!save || !s || !s.can_check) return;
    // 保存勾選：重新整理或重新登入後還在
    const checks = boxes.map(b => b.checked);
    s.criteria.forEach((c, i) => { c.checked = checks[i]; });
    api(`/api/campus/scholarships/${encodeURIComponent(id)}/checks`, { method: 'PUT', json: { checks } })
        .catch(e => toast(e.message, 'error'));
}

// =====================================================================
// 宿舍床位申請與進度
// =====================================================================

async function loadDorm() {
    const body = document.getElementById('dormBody');
    if (!isLoggedIn()) { body.innerHTML = loginPrompt('登入學生帳號即可線上申請宿舍床位。'); return; }
    if (isStaff()) {
        if (currentUser.role === '管理員' || (['教職員', '行政人員'].includes(currentUser.role) && currentUser.can_manage_dorm)) loadDormAdmin();
        else body.innerHTML = '<div class="text-sm text-slate-500">宿舍管理僅限行政人員與管理員。</div>';
        return;
    }
    if (!['學生', '家長'].includes(currentUser.role)) { body.innerHTML = '<div class="text-sm text-slate-500">僅學生本人與家長可以查看。</div>'; return; }
    const isParent = currentUser.role === '家長';
    try {
        const apps = (await api('/api/campus/dorm/mine')).data;
        const active = apps.find(a => a.status !== '已取消');
        const applyForm = isParent ? '' : `
            <details ${active ? '' : 'open'} class="rounded border border-slate-200 bg-slate-50 p-4 mt-4">
                <summary class="cursor-pointer font-semibold text-sm text-slate-800">${active ? '申請其他學期' : '線上申請宿舍床位'}</summary>
                <form onsubmit="submitDorm(event)" class="grid grid-cols-1 sm:grid-cols-2 gap-3 text-sm mt-3">
                    <div><label class="block text-xs font-semibold text-slate-600 mb-1">申請學期</label><input name="semester" value="115-2" class="w-full border border-slate-300 rounded px-3 py-2"></div>
                    <div><label class="block text-xs font-semibold text-slate-600 mb-1">房型 *</label><select name="room_type" class="w-full border border-slate-300 rounded px-3 py-2 bg-white"><option>四人房</option><option>六人房</option><option>不限</option></select></div>
                    <div><label class="block text-xs font-semibold text-slate-600 mb-1">單程通勤時間（分鐘）*</label><input type="number" name="commute_minutes" min="1" required class="w-full border border-slate-300 rounded px-3 py-2"></div>
                    <div><label class="block text-xs font-semibold text-slate-600 mb-1">緊急聯絡人電話 *</label><input name="emergency_phone" required class="w-full border border-slate-300 rounded px-3 py-2"></div>
                    <div class="sm:col-span-2"><label class="block text-xs font-semibold text-slate-600 mb-1">特殊需求（身心障礙、低收入戶等優先資格）</label><textarea name="special_needs" rows="2" class="w-full border border-slate-300 rounded px-3 py-2"></textarea></div>
                    <div class="sm:col-span-2 text-right"><button class="bg-ukn-800 hover:bg-ukn-900 text-white font-bold rounded px-5 py-2">送出申請</button></div>
                </form>
            </details>`;
        body.innerHTML = (active ? dormProgressHtml(active) : (isParent ? '<div class="text-sm text-slate-500">子女目前沒有進行中的宿舍申請。</div>' : '')) + applyForm;
    } catch (e) { body.innerHTML = `<div class="text-sm text-rose-700">${esc(e.message)}</div>`; }
}

function dormProgressHtml(a) {
    return `
        <div class="rounded border border-slate-200 p-4 space-y-4">
            <div class="flex flex-wrap items-center justify-between gap-2">
                <div class="font-bold text-slate-900">${esc(a.semester)} 學期 · ${esc(a.room_type)}</div>
                ${statusBadge(a.status, a.status === '未通過' ? 'red' : a.status === '已完成' ? 'green' : 'blue')}
            </div>
            <ol class="grid grid-cols-3 sm:grid-cols-6 gap-2">${a.stages.map((s, i) => `
                <li class="text-center space-y-1">
                    <div class="mx-auto w-8 h-8 rounded-full flex items-center justify-center text-xs font-bold ${i < a.stage || a.status === '已完成' ? 'bg-emerald-600 text-white' : i === a.stage && a.status === '進行中' ? 'bg-ukn-800 text-white ring-4 ring-ukn-100' : 'bg-slate-200 text-slate-500'}">${i < a.stage || a.status === '已完成' ? '✓' : i + 1}</div>
                    <div class="text-[11px] ${i === a.stage ? 'font-bold text-ukn-800' : 'text-slate-500'}">${esc(s)}</div>
                </li>`).join('')}</ol>
            <div class="text-sm bg-ukn-50 border border-ukn-100 rounded px-3 py-2">👉 ${esc(a.next_action)}${a.bed ? `（床位：${esc(a.bed)}）` : ''}</div>
            <details class="text-xs text-slate-500"><summary class="cursor-pointer">處理紀錄</summary>
                <ul class="mt-1 space-y-0.5">${a.history.map(h => `<li>${esc(h.at.slice(0, 16))} · ${esc(h.status === '未通過' ? h.status : a.stages[h.stage])}${h.reviewed_by ? ' · ' + esc(h.reviewed_by) : ''}${h.note ? ` · ${esc(h.note)}` : ''}</li>`).join('')}</ul></details>
        </div>`;
}

async function submitDorm(event) {
    event.preventDefault();
    const f = Object.fromEntries(new FormData(event.target));
    const btn = event.target.querySelector('button:not([type="button"])');
    if (btn) btn.disabled = true;
    try { const r = await api('/api/campus/dorm/apply', { json: f }); toast(r.message); loadDorm(); }
    catch (e) { toast(e.message, 'error'); }
    finally { if (btn) btn.disabled = false; }
}

let dormApps = [];
let dormStages = [];
let dormOpenId = null;
let dormOpenKind = null; // 'detail' | 'advance' | 'reject'
const DORM_REJECT_REASONS = ['資格不符合申請條件', '緊急聯絡人資料不齊全', '本學期名額已滿', '文件需要補件'];

async function loadDormAdmin() {
    const body = document.getElementById('dormBody');
    try {
        const r = await api('/api/campus/dorm/applications');
        dormApps = r.data; dormStages = r.stages;
        dormOpenId = null; dormOpenKind = null; dormSelectedBed = '';
        const canEdit = currentUser.role === '管理員' || (['教職員', '行政人員'].includes(currentUser.role) && currentUser.can_manage_dorm);
        body.innerHTML = r.data.length ? `<div class="overflow-x-auto"><table class="w-full text-sm text-left">
            <thead><tr class="text-xs text-slate-500 bg-slate-50"><th class="p-2">學生</th><th class="p-2">學期 / 房型</th><th class="p-2">通勤</th><th class="p-2">目前進度</th><th class="p-2"></th></tr></thead>
            <tbody class="divide-y divide-slate-100">${r.data.map(a => `<tr>
                <td class="p-2">${esc(a.student_name)}<div class="text-[11px] text-slate-500">${esc(a.student_id)}</div></td>
                <td class="p-2">${esc(a.semester)} · ${esc(a.room_type)}</td><td class="p-2">${a.commute_minutes} 分</td>
                <td class="p-2">${statusBadge(a.status === '進行中' ? r.stages[a.stage] : a.status, a.status === '進行中' ? 'blue' : a.status === '已完成' ? 'green' : 'red')}</td>
                <td class="p-2 text-right whitespace-nowrap space-x-1">
                    <button type="button" onclick="toggleDormExtra(${a.id}, 'detail')" class="text-xs border border-slate-300 text-slate-700 rounded px-2 py-1">詳情</button>
                    ${canEdit && a.status === '進行中' ? `<button type="button" onclick="toggleDormExtra(${a.id}, 'advance')" class="text-xs bg-ukn-800 text-white rounded px-2 py-1">推進到下一步</button>
                    <button type="button" onclick="toggleDormExtra(${a.id}, 'reject')" class="text-xs border border-rose-300 text-rose-700 rounded px-2 py-1">不通過</button>` : ''}
                </td></tr>
                <tr id="dormExtra-${a.id}"></tr>`).join('')}</tbody></table></div>`
            : '<div class="text-sm text-slate-500">目前沒有宿舍申請。</div>';
    } catch (e) { body.innerHTML = `<div class="text-sm text-rose-700">${esc(e.message)}</div>`; }
}

let dormSelectedBed = '';
let dormBedCatalog = null; // 第一次點「推進」才抓，之後快取

// 詳情／推進／不通過 共用一個展開列，點同一顆按鈕關閉、點別顆換內容，同時間只開一個
async function toggleDormExtra(id, kind) {
    const wasOpenSame = dormOpenId === id && dormOpenKind === kind;
    document.querySelectorAll('[id^="dormExtra-"]').forEach(tr => { tr.innerHTML = ''; });
    dormOpenId = null; dormOpenKind = null;
    if (wasOpenSame) return;
    const a = dormApps.find(x => x.id === id);
    const tr = document.getElementById(`dormExtra-${id}`);
    if (!a || !tr) return;
    dormOpenId = id; dormOpenKind = kind;
    if (kind === 'detail') {
        tr.innerHTML = `<td colspan="5" class="bg-slate-50 p-3 text-xs text-slate-600 space-y-1.5">
            <div><strong>緊急聯絡電話：</strong>${esc(a.emergency_phone || '未填寫')}</div>
            <div><strong>特殊需求：</strong>${esc(a.special_needs || '無')}</div>
            ${a.bed ? `<div><strong>已分配床位：</strong>${esc(a.bed)}</div>` : ''}
            <div><strong>處理紀錄：</strong>
                <ul class="mt-1 space-y-0.5">${(a.history || []).map(h => `<li>${esc((h.at || '').slice(0, 16))} · ${esc(h.status === '未通過' ? h.status : (dormStages[h.stage] || ''))}${h.reviewed_by ? ' · ' + esc(h.reviewed_by) : ''}${h.note ? ' · ' + esc(h.note) : ''}</li>`).join('') || '<li>尚無紀錄</li>'}</ul>
            </div></td>`;
        return;
    }
    const reject = kind === 'reject';
    if (reject) {
        tr.innerHTML = `<td colspan="5" class="bg-rose-50 p-3">
            <form onsubmit="submitDormAction(event, ${id}, true)" class="space-y-2 text-sm">
                <div class="flex flex-wrap gap-1.5">${DORM_REJECT_REASONS.map(r => `<button type="button" onclick="this.closest('form').note.value='${esc(r)}'" class="text-xs border border-rose-300 bg-white text-rose-700 rounded-full px-2.5 py-1 hover:bg-rose-100">點選帶入：${esc(r)}</button>`).join('')}</div>
                <textarea name="note" required rows="2" placeholder="不通過原因（可點上面快速帶入，或自己輸入）" class="w-full border border-rose-300 rounded px-2 py-1.5"></textarea>
                <div class="text-right space-x-2">
                    <button type="button" onclick="toggleDormExtra(${id}, 'reject')" class="text-xs text-slate-500">取消</button>
                    <button class="text-xs bg-rose-700 text-white rounded px-3 py-1.5">確定不通過</button>
                </div>
            </form></td>`;
        return;
    }
    dormSelectedBed = a.bed || '';
    tr.innerHTML = `<td colspan="5" class="bg-ukn-50 p-3 text-sm">讀取床位總表…</td>`;
    if (!dormBedCatalog) {
        try { dormBedCatalog = (await api('/api/campus/dorm/beds')).data; }
        catch (e) { tr.innerHTML = `<td colspan="5" class="bg-ukn-50 p-3 text-xs text-rose-700">${esc(e.message)}</td>`; return; }
    }
    if (dormOpenId !== id || dormOpenKind !== 'advance') return; // 讀取時使用者點了別的
    renderDormAdvanceForm(id, a);
}

function renderDormAdvanceForm(id, a) {
    const tr = document.getElementById(`dormExtra-${id}`);
    if (!tr) return;
    const byRoom = {};
    dormBedCatalog.forEach(b => (byRoom[b.room] = byRoom[b.room] || []).push(b));
    const bedGrid = Object.entries(byRoom).map(([room, beds]) => `
        <div class="mb-2">
            <div class="text-[11px] text-slate-500 mb-1">${esc(room)}（${esc(beds[0].room_type)}）${beds[0].room_type === a.room_type ? ' <span class="text-ukn-700 font-semibold">· 符合申請房型</span>' : ''}</div>
            <div class="flex flex-wrap gap-1.5">${beds.map(b => {
                const selected = b.bed === dormSelectedBed;
                const disabled = b.occupied && !selected;
                return `<button type="button" ${disabled ? 'disabled' : ''} onclick="selectDormBed(${id}, '${b.bed}')"
                    title="${b.occupied ? '已住：' + esc(b.occupied_by?.student_name || '') : '可分配'}"
                    class="text-xs rounded px-2.5 py-1.5 border ${selected ? 'bg-ukn-800 text-white border-ukn-800' : disabled ? 'bg-slate-100 text-slate-400 border-slate-200 cursor-not-allowed' : 'bg-white text-slate-700 border-slate-300 hover:border-ukn-500 hover:text-ukn-800'}">${esc(b.bed)}</button>`;
            }).join('')}</div>
        </div>`).join('');
    tr.innerHTML = `<td colspan="5" class="bg-ukn-50 p-3">
        <form onsubmit="submitDormAction(event, ${id}, false)" class="space-y-2 text-sm">
            <div class="text-xs text-slate-600 mb-1">床位號碼（選填，分配床位時點選即可，不用自己打字）</div>
            ${bedGrid}
            <div class="text-xs text-slate-600">已選床位：<span class="font-semibold text-ukn-800">${dormSelectedBed ? esc(dormSelectedBed) : '尚未選擇'}</span>
                ${dormSelectedBed ? `<button type="button" onclick="selectDormBed(${id}, '')" class="text-slate-400 hover:text-slate-600 ml-1">清除</button>` : ''}</div>
            <label class="block"><span class="text-xs text-slate-600">備註（選填）</span>
                <textarea name="note" rows="2" class="w-full border border-ukn-200 rounded px-2 py-1.5 mt-0.5"></textarea></label>
            <div class="text-right space-x-2">
                <button type="button" onclick="toggleDormExtra(${id}, 'advance')" class="text-xs text-slate-500">取消</button>
                <button class="text-xs bg-ukn-800 text-white rounded px-3 py-1.5">確定推進</button>
            </div>
        </form></td>`;
}

function selectDormBed(id, bed) {
    dormSelectedBed = bed;
    const a = dormApps.find(x => x.id === id);
    renderDormAdvanceForm(id, a);
}

async function submitDormAction(event, id, reject) {
    event.preventDefault();
    const f = Object.fromEntries(new FormData(event.target));
    const note = (f.note || '').trim();
    if (reject && !note) { toast('不通過請填寫原因', 'error'); return; }
    const btn = event.target.querySelector('button:not([type="button"])');
    if (btn) btn.disabled = true;
    try {
        await api(`/api/campus/dorm/applications/${id}`, { json: { action: reject ? 'reject' : 'advance', note, bed: reject ? '' : dormSelectedBed } });
        dormBedCatalog = null; // 占用狀態變了，下次打開重新抓
        loadDormAdmin();
    } catch (e) { toast(e.message, 'error'); }
    finally { if (btn) btn.disabled = false; }
}

// =====================================================================
// 宿舍外宿／晚歸請假 (住宿生申請 → 宿舍管理員審核；家長看得到子女的紀錄)
// =====================================================================

const DORM_LEAVE_COLOR = { '待審核': 'amber', '已核准': 'green', '未核准': 'red', '已取消': 'gray' };

function dormLeaveWhen(a) {
    return a.kind === '外宿' ? `${esc(a.date)} 晚上 → ${esc(a.return_date)} 回宿舍` : `${esc(a.date)} 預計 ${esc(a.return_time)} 回宿舍${a.curfew ? `（門禁 ${esc(a.curfew)}）` : ''}`;
}

function dormLeaveCard(a, opts = {}) {
    const canCancel = opts.owner && ['待審核', '已核准'].includes(a.status) && a.date >= new Date().toLocaleDateString('sv');
    return `<li class="rounded border border-slate-200 p-3 space-y-1 text-sm">
        <div class="flex flex-wrap items-center justify-between gap-2">
            <div class="font-semibold text-slate-900 break-words">${opts.staff ? `${esc(a.student_name)} <span class="text-[11px] text-slate-500">${esc(a.student_id)}</span> · ` : ''}${esc(a.kind)}</div>
            ${statusBadge(a.status, DORM_LEAVE_COLOR[a.status] || 'gray')}
        </div>
        <div class="text-slate-700">${dormLeaveWhen(a)}</div>
        <div class="text-xs text-slate-500 break-words">去處：${esc(a.destination)} · 原因：${esc(a.reason)}${opts.staff ? ` · 電話：${esc(a.phone)}` : ''}</div>
        ${a.review_note || a.reviewed_by ? `<div class="text-xs text-slate-600 break-words">宿舍回覆：${esc(a.review_note || '—')}${a.reviewed_by ? `（${esc(a.reviewed_by)}）` : ''}</div>` : ''}
        ${canCancel ? `<div class="text-right"><button type="button" onclick="cancelDormLeave(${a.id})" class="text-xs border border-slate-300 text-slate-600 rounded px-2 py-1">取消這筆</button></div>` : ''}
        ${opts.staff && a.status === '待審核' ? `<form onsubmit="reviewDormLeave(event, ${a.id})" class="flex flex-wrap gap-2 items-center pt-1">
            <input name="note" maxlength="200" placeholder="回覆 (不核准必填)" class="flex-1 min-w-0 border border-slate-300 rounded px-2 py-1 text-xs">
            <button name="act" value="approve" class="text-xs bg-emerald-700 text-white rounded px-3 py-1">核准</button>
            <button name="act" value="reject" class="text-xs border border-rose-300 text-rose-700 rounded px-3 py-1">不核准</button>
        </form>` : ''}
    </li>`;
}

async function loadDormLeaves() {
    const body = document.getElementById('dormLeaveBody');
    if (!body) return;
    if (!isLoggedIn()) { body.innerHTML = loginPrompt('登入學生帳號即可申請外宿或晚歸。'); return; }
    const manager = currentUser.role === '管理員' || (['教職員', '行政人員'].includes(currentUser.role) && currentUser.can_manage_dorm);
    try {
        if (isStaff()) {
            if (!manager) { body.innerHTML = '<div class="text-sm text-slate-500">外宿／晚歸審核僅限宿舍管理員。</div>'; return; }
            const r = await api('/api/campus/dorm/leaves');
            const pending = r.data.filter(a => a.status === '待審核').length;
            body.innerHTML = `<div class="text-sm text-slate-600 mb-2 break-words">門禁：${esc(r.curfew)}；待審核 <strong>${pending}</strong> 筆</div>`
                + (r.data.length ? `<ul class="space-y-2">${r.data.map(a => dormLeaveCard(a, { staff: true })).join('')}</ul>` : '<div class="text-sm text-slate-500">目前沒有外宿或晚歸申請。</div>');
            return;
        }
        if (!['學生', '家長'].includes(currentUser.role)) { body.innerHTML = '<div class="text-sm text-slate-500">僅學生本人與家長可以查看。</div>'; return; }
        const isParent = currentUser.role === '家長';
        const r = await api('/api/campus/dorm/leaves/mine');
        const today = new Date().toLocaleDateString('sv');
        const form = isParent ? '' : `
            <details class="rounded border border-slate-200 bg-slate-50 p-4">
                <summary class="cursor-pointer font-semibold text-sm text-slate-800">＋ 申請外宿或晚歸</summary>
                <div class="text-xs text-slate-500 mt-2 break-words">門禁：${esc(r.curfew)}。${esc(r.same_day_note)}。</div>
                <form onsubmit="submitDormLeave(event)" class="grid grid-cols-1 sm:grid-cols-2 gap-3 text-sm mt-3">
                    <div><label class="block text-xs font-semibold text-slate-600 mb-1">類型 *</label>
                        <select name="kind" onchange="dormLeaveKindChanged(this.form)" class="w-full border border-slate-300 rounded px-3 py-2 bg-white"><option value="外宿">外宿（晚上不回宿舍）</option><option value="晚歸">晚歸（超過門禁才回來）</option></select></div>
                    <div><label class="block text-xs font-semibold text-slate-600 mb-1">日期 *</label><input type="date" name="date" required min="${today}" class="w-full border border-slate-300 rounded px-3 py-2"></div>
                    <div data-for="外宿"><label class="block text-xs font-semibold text-slate-600 mb-1">回宿舍日期 *（最多 ${r.max_nights} 晚）</label><input type="date" name="return_date" min="${today}" class="w-full border border-slate-300 rounded px-3 py-2"></div>
                    <div data-for="晚歸" class="hidden"><label class="block text-xs font-semibold text-slate-600 mb-1">預計回宿舍時間 *</label><input type="time" name="return_time" class="w-full border border-slate-300 rounded px-3 py-2"></div>
                    <div><label class="block text-xs font-semibold text-slate-600 mb-1">去處 *</label><input name="destination" maxlength="50" required placeholder="例：回家 (新北市板橋區)" class="w-full border border-slate-300 rounded px-3 py-2"></div>
                    <div><label class="block text-xs font-semibold text-slate-600 mb-1">聯絡電話 *</label><input name="phone" maxlength="20" required inputmode="tel" class="w-full border border-slate-300 rounded px-3 py-2"></div>
                    <div class="sm:col-span-2"><label class="block text-xs font-semibold text-slate-600 mb-1">原因 *</label><input name="reason" maxlength="200" required class="w-full border border-slate-300 rounded px-3 py-2"></div>
                    <div class="sm:col-span-2 text-right"><button class="bg-ukn-800 hover:bg-ukn-900 text-white font-bold rounded px-5 py-2">送出申請</button></div>
                </form>
            </details>`;
        body.innerHTML = form + (r.data.length ? `<ul class="space-y-2 mt-3">${r.data.map(a => dormLeaveCard(a, { owner: !isParent })).join('')}</ul>`
            : `<div class="text-sm text-slate-500 mt-3">${isParent ? '子女目前沒有外宿或晚歸紀錄。' : '還沒有外宿或晚歸紀錄。'}</div>`);
    } catch (e) { body.innerHTML = `<div class="text-sm text-rose-700">${esc(e.message)}</div>`; }
}

function dormLeaveKindChanged(form) {
    const kind = form.kind.value;
    form.querySelectorAll('[data-for]').forEach(el => el.classList.toggle('hidden', el.dataset.for !== kind));
}

async function submitDormLeave(event) {
    event.preventDefault();
    const f = Object.fromEntries(new FormData(event.target));
    const btn = event.target.querySelector('button:not([type="button"])');
    if (btn) btn.disabled = true;
    try { const r = await api('/api/campus/dorm/leaves', { json: f }); toast(r.message); loadDormLeaves(); }
    catch (e) { toast(e.message, 'error'); }
    finally { if (btn) btn.disabled = false; }
}

async function cancelDormLeave(id) {
    if (!confirm('確定取消這筆申請？')) return;
    try { await api(`/api/campus/dorm/leaves/${id}/cancel`, { method: 'POST' }); toast('已取消'); loadDormLeaves(); }
    catch (e) { toast(e.message, 'error'); }
}

async function reviewDormLeave(event, id) {
    event.preventDefault();
    const action = event.submitter?.value || 'approve';
    const note = event.target.note.value.trim();
    if (action === 'reject' && !note) { toast('不核准請填寫原因', 'error'); return; }
    try { await api(`/api/campus/dorm/leaves/${id}/review`, { json: { action, note } }); toast(action === 'approve' ? '已核准' : '已不核准'); loadDormLeaves(); }
    catch (e) { toast(e.message, 'error'); }
}

// =====================================================================
// 總務處：報帳與成果報告
// =====================================================================

let affairsData = null;

async function loadAffairs() {
    const body = document.getElementById('affairsBody');
    if (currentUser.role !== '學生') { body.innerHTML = isLoggedIn() ? '<div class="text-sm text-slate-500">此功能提供負責社團或計畫經費的學生使用。</div>' : loginPrompt('登入學生帳號即可線上繳交報帳與成果報告。'); return; }
    try {
        affairsData = await api('/api/campus/affairs/mine');
        if (!affairsData.projects.length) { body.innerHTML = '<div class="text-sm text-slate-500">你目前沒有負責的社團活動或計畫經費。</div>'; return; }
        body.innerHTML = `
            <div class="grid grid-cols-1 md:grid-cols-2 gap-4">${affairsData.projects.map(p => `
                <div class="rounded border border-slate-200 p-4 space-y-2">
                    <div class="font-bold text-slate-900">${esc(p.name)}</div>
                    <div class="flex flex-wrap gap-2">
                        ${statusBadge(p.days_left < 0 ? '報帳已截止' : `報帳截止 ${mmdd(p.reimburse_deadline)}（剩 ${p.days_left} 天）`, p.days_left < 0 ? 'gray' : p.days_left <= 14 ? 'red' : 'blue')}
                        ${statusBadge(`成果報告 ${p.reports_submitted} / ${p.reports_required} 次`, p.reports_met ? 'green' : 'amber')}
                    </div>
                    <div class="text-xs text-slate-600">已報帳 ${p.spent.toLocaleString()} / 核定 ${p.budget.toLocaleString()} 元</div>
                    <div class="w-full h-2 rounded-full bg-slate-100 overflow-hidden"><div class="h-full ${p.spent > p.budget ? 'bg-rose-600' : 'bg-ukn-600'}" style="width:${Math.min(100, p.spent / p.budget * 100)}%"></div></div>
                    ${p.submissions.length ? `<ul class="text-xs text-slate-600 space-y-0.5 pt-1">${p.submissions.map(s => `<li>${esc(s.created_at.slice(0, 10))} · ${esc(s.kind)} · ${esc(s.status)}</li>`).join('')}</ul>` : ''}
                </div>`).join('')}</div>
            <form id="affairsForm" onsubmit="submitAffairs(event)" class="rounded border border-slate-200 bg-slate-50 p-4 space-y-3 mt-4 text-sm">
                <div class="grid grid-cols-1 sm:grid-cols-2 gap-3">
                    <div><label class="block text-xs font-semibold text-slate-600 mb-1">計畫 / 活動</label><select name="project_id" class="w-full border border-slate-300 rounded px-3 py-2 bg-white">${affairsData.projects.map(p => `<option value="${p.project_id}">${esc(p.name)}</option>`).join('')}</select></div>
                    <div><label class="block text-xs font-semibold text-slate-600 mb-1">要繳交</label><select name="kind" onchange="renderAffairsFields(this.value)" class="w-full border border-slate-300 rounded px-3 py-2 bg-white"><option>報帳</option><option>成果報告</option></select></div>
                </div>
                <div id="affairsFields" class="grid grid-cols-1 sm:grid-cols-2 gap-3"></div>
                <div id="affairsCheck"></div>
                <div class="flex flex-wrap justify-end gap-2">
                    <button type="button" onclick="checkAffairs()" class="border border-ukn-300 text-ukn-800 rounded px-4 py-2 font-semibold hover:bg-ukn-50">先幫我檢查有沒有漏填</button>
                    <button class="bg-ukn-800 hover:bg-ukn-900 text-white font-bold rounded px-5 py-2">線上送出</button>
                </div>
            </form>`;
        renderAffairsFields('報帳');
    } catch (e) { body.innerHTML = `<div class="text-sm text-rose-700">${esc(e.message)}</div>`; }
}

function renderAffairsFields(kind) {
    const types = { amount: 'number', invoice_count: 'number', participants: 'number', invoice_date: 'date', held_date: 'date' };
    document.getElementById('affairsFields').innerHTML = affairsData.fields[kind].map(f => f.key === 'attachments'
        ? `<div class="sm:col-span-2"><label class="block text-xs font-semibold text-slate-600 mb-1">${esc(f.label)}</label><input type="file" name="files" multiple accept=".pdf,.png,.jpg,.jpeg,.webp" class="text-sm"></div>`
        : f.key === 'summary'
            ? `<div class="sm:col-span-2"><label class="block text-xs font-semibold text-slate-600 mb-1">${esc(f.label)}</label><textarea name="${f.key}" rows="3" class="w-full border border-slate-300 rounded px-3 py-2"></textarea></div>`
            : `<div><label class="block text-xs font-semibold text-slate-600 mb-1">${esc(f.label)}</label><input type="${types[f.key] || 'text'}" name="${f.key}" class="w-full border border-slate-300 rounded px-3 py-2"></div>`).join('');
    document.getElementById('affairsCheck').innerHTML = '';
}

async function checkAffairs() {
    const form = document.getElementById('affairsForm');
    const fd = new FormData(form);
    const fields = {};
    for (const [k, v] of fd.entries()) if (k !== 'files' && k !== 'kind' && k !== 'project_id') fields[k] = v;
    fields.attachments = fd.getAll('files').filter(f => f && f.name).length;
    try {
        const r = await api('/api/campus/affairs/check', { json: { kind: fd.get('kind'), project_id: fd.get('project_id'), fields } });
        document.getElementById('affairsCheck').innerHTML = `
            ${r.complete ? '<div class="text-sm text-emerald-800 bg-emerald-50 border border-emerald-200 rounded px-3 py-2">✓ 資料都填齊了，可以送出</div>'
                : `<div class="text-sm text-rose-800 bg-rose-50 border border-rose-200 rounded px-3 py-2">還沒填：${r.missing.map(esc).join('、')}</div>`}
            ${r.warnings.map(w => `<div class="text-sm text-amber-900 bg-amber-50 border border-amber-200 rounded px-3 py-2 mt-2">! ${esc(w)}</div>`).join('')}`;
    } catch (e) { toast(e.message, 'error'); }
}

async function submitAffairs(event) {
    event.preventDefault();
    const btn = event.target.querySelector('button:not([type="button"])');
    if (btn) btn.disabled = true;
    try {
        const res = await fetch('/api/campus/affairs/submit', { method: 'POST', body: new FormData(event.target) });
        const data = await res.json();
        if (!res.ok) throw new Error(data.message);
        toast(data.message);
        loadAffairs();
    } catch (e) { toast(e.message, 'error'); checkAffairs(); }
    finally { if (btn) btn.disabled = false; }
}

// =====================================================================
// 教室租借
// =====================================================================

let roomsData = null;
const SLOT_STYLE = {
    free: 'bg-white hover:bg-emerald-50 text-emerald-700 cursor-pointer', class: 'bg-slate-100 text-slate-500',
    booked: 'bg-rose-50 text-rose-700', pending: 'bg-amber-50 text-amber-800', closed: 'bg-slate-100 text-slate-400',
};

async function loadRooms() {
    const body = document.getElementById('roomsBody');
    try {
        roomsData = await api(`/api/campus/rooms?date=${document.getElementById('roomDate').value}`);
        const periods = Object.keys(roomsData.periods);
        body.innerHTML = `
            <div class="flex flex-wrap gap-3 text-[11px] text-slate-600">
                <span><span class="inline-block w-3 h-3 border border-slate-300 bg-white align-middle mr-1"></span>空的（點一下就能借）</span>
                <span><span class="inline-block w-3 h-3 bg-slate-200 align-middle mr-1"></span>有課</span>
                <span><span class="inline-block w-3 h-3 bg-amber-100 align-middle mr-1"></span>審核中</span>
                <span><span class="inline-block w-3 h-3 bg-rose-100 align-middle mr-1"></span>已借出</span>
            </div>
            <div class="overflow-x-auto border border-slate-200 rounded">
                <table class="w-full min-w-[760px] table-fixed text-xs border-collapse">
                    <thead><tr class="bg-slate-50 text-slate-500"><th class="text-left p-2 w-44">教室</th>${periods.map(p => `<th class="p-1 font-semibold">第${p}節<div class="font-normal text-[10px]">${roomsData.periods[p][0]}</div></th>`).join('')}</tr></thead>
                    <tbody>${roomsData.data.map(r => `<tr class="border-t border-slate-100">
                        <td class="p-2 align-top"><div class="font-semibold text-slate-900">${esc(r.name)}</div>
                            <div class="text-[10px] text-slate-500">${r.capacity} 人 · ${r.equipment.map(esc).join('、')}</div>
                            <div class="text-[10px] ${r.rentable ? 'text-slate-500' : 'text-amber-700'}">${r.rentable ? `管理：${esc(r.managed_by)}` : `不開放線上借用，洽 ${esc(r.managed_by)}（${esc(r.apply_at)}）`}</div></td>
                        ${periods.map(p => {
                            const s = r.slots[p];
                            const clickable = s.state === 'free' && r.rentable;
                            return `<td class="border-l border-slate-100 p-0.5 text-center"><button type="button" ${clickable ? `onclick="openBookRoom('${esc(r.room_id)}', ${p})"` : 'disabled'}
                                class="w-full h-11 rounded-sm text-[10px] leading-tight px-0.5 ${SLOT_STYLE[s.state]} ${!r.rentable && s.state === 'free' ? 'cursor-not-allowed opacity-60' : ''}" title="${esc(s.label || '')}">${s.state === 'free' ? (r.rentable ? '＋' : '') : esc((s.label || (s.state === 'closed' ? '週末' : '')).slice(0, 8))}</button></td>`;
                        }).join('')}</tr>`).join('')}</tbody>
                </table>
            </div>`;
        loadMyBookings();
    } catch (e) { body.innerHTML = `<div class="text-sm text-rose-700">${esc(e.message)}</div>`; }
}

function openBookRoom(roomId, period) {
    if (!isLoggedIn()) { openModal('借用教室', loginPrompt('登入後就能線上借用教室。')); return; }
    const r = roomsData.data.find(x => x.room_id === roomId);
    const periods = Object.keys(roomsData.periods).map(Number).filter(p => p >= period);
    let maxEnd = period;
    for (const p of periods) { if (r.slots[p].state === 'free') maxEnd = p; else break; }
    openModal(`借用 ${r.name}`, `
        <form onsubmit="submitBookRoom(event, '${esc(roomId)}')" class="space-y-3">
            <div class="text-slate-600">${esc(roomsData.date)}（週${WEEKDAY_TEXT[roomsData.weekday]}）· 容量 ${r.capacity} 人 · 審核單位：${esc(r.managed_by)}</div>
            <div class="grid grid-cols-2 gap-2">
                <div><label class="block text-xs font-semibold text-slate-600 mb-1">從</label><select name="period_start" class="w-full border border-slate-300 rounded px-2 py-2"><option value="${period}">第 ${period} 節 ${roomsData.periods[period][0]}</option></select></div>
                <div><label class="block text-xs font-semibold text-slate-600 mb-1">到</label><select name="period_end" class="w-full border border-slate-300 rounded px-2 py-2">${periods.filter(p => p <= maxEnd).map(p => `<option value="${p}">第 ${p} 節 ${roomsData.periods[p][1]}</option>`).join('')}</select></div>
            </div>
            <div><label class="block text-xs font-semibold text-slate-600 mb-1">用途 *</label><input name="purpose" required maxlength="80" placeholder="例如：專題小組討論" class="w-full border border-slate-300 rounded px-3 py-2"></div>
            <div class="grid grid-cols-2 gap-2">
                <div><label class="block text-xs font-semibold text-slate-600 mb-1">人數</label><input type="number" name="people" min="1" max="${r.capacity}" value="5" class="w-full border border-slate-300 rounded px-3 py-2"></div>
                <div><label class="block text-xs font-semibold text-slate-600 mb-1">聯絡電話</label><input name="contact" class="w-full border border-slate-300 rounded px-3 py-2"></div>
            </div>
            <p class="text-[11px] text-slate-500">送出後由${esc(r.managed_by)}審核；也可以到 ${esc(r.apply_at)} 詢問。</p>
            <button class="w-full bg-ukn-800 hover:bg-ukn-900 text-white font-bold rounded py-2">送出借用申請</button>
        </form>`);
}

async function submitBookRoom(event, roomId) {
    event.preventDefault();
    const f = Object.fromEntries(new FormData(event.target));
    const btn = event.target.querySelector('button:not([type="button"])');
    if (btn) btn.disabled = true;
    try {
        const r = await api('/api/campus/rooms/book', { json: { ...f, room_id: roomId, date: roomsData.date } });
        closeModal(); toast(r.message); loadRooms();
    } catch (e) { toast(e.message, 'error'); }
    finally { if (btn) btn.disabled = false; }
}

async function loadMyBookings() {
    const box = document.getElementById('myBookingsBody');
    if (!isLoggedIn()) { box.innerHTML = ''; return; }
    const admin = ['管理員', '系統管理員', '教職員', '行政人員', '內容管理人員', '處室承辦', '科助'].includes(currentUser.role);
    try {
        const items = (await api(`/api/campus/rooms/bookings${admin ? '?scope=all' : ''}`)).data;
        const tone = { '審核中': 'amber', '已核准': 'green', '未核准': 'red', '已取消': 'gray' };
        box.innerHTML = `<h3 class="font-bold text-slate-900 mb-2 mt-2">${admin ? '所有借用申請' : '我的借用申請'}</h3>` + (items.length ? `<div class="space-y-2">${items.map(b => `
            <div class="rounded border border-slate-200 px-3 py-2 flex flex-wrap items-center justify-between gap-2 text-sm">
                <div><span class="font-semibold">${esc(b.room_name)}</span> · ${esc(b.date)} 第 ${b.period_start}${b.period_end !== b.period_start ? `-${b.period_end}` : ''} 節 · ${esc(b.purpose)}
                    <div class="text-[11px] text-slate-500">${admin ? `申請人：${esc(b.applicant)} · ` : ''}審核：${esc(b.managed_by)}${b.review_note ? ` · ${esc(b.review_note)}` : ''}</div></div>
                <div class="flex items-center gap-2">${statusBadge(b.status, tone[b.status])}
                    ${b.status === '審核中' && admin ? `<button type="button" onclick="updateBooking(${b.id}, 'approve')" class="text-xs bg-emerald-700 text-white rounded px-2 py-1">核准</button><button type="button" onclick="updateBooking(${b.id}, 'reject')" class="text-xs border border-rose-300 text-rose-700 rounded px-2 py-1">不核准</button>` : ''}
                    ${b.status === '審核中' && !admin ? `<button type="button" onclick="updateBooking(${b.id}, 'cancel')" class="text-xs border border-slate-300 rounded px-2 py-1">取消</button>` : ''}</div>
            </div>`).join('')}</div>` : '<div class="text-xs text-slate-500">還沒有借用紀錄。</div>');
    } catch (e) { box.innerHTML = ''; }
}

async function updateBooking(id, action) {
    try { await api(`/api/campus/rooms/bookings/${id}`, { json: { action } }); loadRooms(); }
    catch (e) { toast(e.message, 'error'); }
}

// =====================================================================
// 櫃子租借
// =====================================================================

async function loadLockers() {
    const body = document.getElementById('lockersBody');
    try {
        const r = await api('/api/campus/lockers');
        const colors = { '可租借': 'bg-white border-emerald-300 text-emerald-700 hover:bg-emerald-50 cursor-pointer', '保留中': 'bg-amber-100 border-amber-300 text-amber-800',
            '已租用': 'bg-slate-200 border-slate-300 text-slate-400', '我的': 'bg-ukn-800 border-ukn-800 text-white font-bold' };
        body.innerHTML = (r.mine ? `
            <div class="rounded border border-ukn-200 bg-ukn-50 px-4 py-3 text-sm flex flex-wrap items-center justify-between gap-2">
                <div>🔑 我的櫃子：<strong>${esc(r.mine.locker_id)}</strong>（${esc(r.mine.area)}）· ${esc(r.mine.status)}
                    ${r.mine.status === '保留中' ? `<div class="text-xs text-slate-600 mt-0.5">請在 <strong>${esc(r.mine.pay_deadline)}</strong> 前到${esc(r.mine.pay_at)}繳費 ${r.mine.fee} 元，超過期限沒繳費，櫃子會自動取消。</div>` : ''}</div>
                ${r.mine.status === '保留中' ? `<button type="button" onclick="cancelLocker('${esc(r.mine.locker_id)}')" class="text-xs border border-slate-300 bg-white rounded px-2 py-1">取消保留</button>` : ''}
            </div>` : '') + `
            <div class="flex flex-wrap gap-3 text-[11px] text-slate-600 my-3">
                <span><span class="inline-block w-3 h-3 border border-emerald-300 bg-white align-middle mr-1"></span>可租借</span>
                <span><span class="inline-block w-3 h-3 bg-amber-100 align-middle mr-1"></span>保留中（待繳費）</span>
                <span><span class="inline-block w-3 h-3 bg-slate-200 align-middle mr-1"></span>已租用</span>
                <span><span class="inline-block w-3 h-3 bg-ukn-800 align-middle mr-1"></span>我的</span>
            </div>
            <div class="grid grid-cols-1 xl:grid-cols-2 gap-6">${r.areas.map(a => `
                <div>
                    <div class="flex items-center justify-between flex-wrap gap-x-3 gap-y-0.5 text-sm mb-2"><span class="font-bold text-slate-900">${esc(a.area)}</span><span class="text-xs text-slate-500 shrink-0">剩 ${a.free} 格 · 每學期 ${a.fee} 元</span></div>
                    <div class="grid gap-1" style="grid-template-columns: repeat(${a.cols}, minmax(0, 1fr))">
                        ${a.cells.map(c => `<button type="button" ${c.status === '可租借' ? `onclick="reserveLocker('${esc(c.locker_id)}', ${a.fee})"` : 'disabled'}
                            class="aspect-square rounded-sm border text-[9px] sm:text-[10px] ${colors[c.status]}" title="${esc(c.locker_id)} ${esc(c.status)}">${esc(c.locker_id.slice(1))}</button>`).join('')}
                    </div>
                </div>`).join('')}</div>`;
    } catch (e) { body.innerHTML = `<div class="text-sm text-rose-700">${esc(e.message)}</div>`; }
}

async function reserveLocker(id, fee) {
    if (currentUser.role !== '學生') { openModal('租借櫃子', loginPrompt('請用學生帳號登入後再選格子。')); return; }
    if (!confirm(`要保留 ${id} 嗎？保留後請在期限內到現場繳費 ${fee} 元。`)) return;
    try { const r = await api(`/api/campus/lockers/${id}/reserve`, { method: 'POST' }); toast(r.message); loadLockers(); }
    catch (e) { toast(e.message, 'error'); loadLockers(); }
}

async function cancelLocker(id) {
    if (!confirm('確定取消保留？格子會釋出給其他同學。')) return;
    try { await api(`/api/campus/lockers/${id}/cancel`, { method: 'POST' }); toast('已取消保留'); loadLockers(); }
    catch (e) { toast(e.message, 'error'); }
}

// =====================================================================
// 校園地圖、老師辦公室
// =====================================================================

let mapData = null, mapHighlight = null;

async function loadMap() {
    try {
        mapData = await api('/api/campus/map');
        await uknMapLoad().catch(() => {});
        if (mapHighlight && mapData.buildings.some(b => b.code === mapHighlight)) {
            selectBuilding(mapHighlight, mapFloor, { keep: true, focus: !!mapOnlyTeacher });
        } else {
            mapHighlight = null;
            renderMap();
        }
    } catch (e) {
        document.getElementById('mapBody').innerHTML = `<div class="text-sm text-rose-700">${esc(e.message)}</div>`;
    }
}

// 手動按「重新整理地圖」：資料沒變時畫面可能看起來一模一樣，加個提示讓使用者確定有按到、有重新抓資料
async function refreshMap() {
    await loadMap();
    toast('地圖已重新整理');
}

function renderMap(infoHtml) {
    if (!/data-spot-info/.test(infoHtml || '')) uknMapSpotSel = null;
    const b = mapData.buildings;
    const sf = mapData.safety || null;
    const safe = !!sf && mapSafetyOn();
    document.getElementById('mapBody').innerHTML = `
        <div class="lg:col-span-2">
            <div class="flex flex-wrap items-center gap-1.5 mb-1 text-xs" data-ukn-map-tools>
                <button type="button" onclick="uknMapZoom(0.8)" class="px-2 py-0.5 rounded border border-slate-300 bg-white" aria-label="縮小地圖">－</button>
                <span class="w-12 text-center text-slate-600" data-ukn-map-zoom>100%</span>
                <button type="button" onclick="uknMapZoom(1.25)" class="px-2 py-0.5 rounded border border-slate-300 bg-white" aria-label="放大地圖">＋</button>
                <button type="button" onclick="uknMapReset()" class="px-2 py-0.5 rounded border border-slate-300 bg-white">重設</button>
                <span class="text-[11px] text-slate-500">放大後可拖曳移動；北方朝右</span>
            </div>
            <p class="sm:hidden text-[11px] text-slate-500 mb-1" data-map-swipe>← 地圖可以左右滑動 →</p>
            <div class="overflow-x-auto -mx-1 px-1 sm:mx-0 sm:px-0" data-map-scroll>
            <div class="ukn-map-viewport min-w-[720px] sm:min-w-0 rounded border border-slate-200 bg-[#F5F8FA]" data-ukn-map>${uknMapSvg || '<div class="p-6 text-sm text-slate-500">地圖載入中…</div>'}</div>
            </div>
            <div class="flex items-center justify-between gap-2 mt-1">
                <p class="text-[11px] text-slate-400">依校方「校園安全及危險區域緊急疏散圖」重描的近似圖 (非測量圖)，點建築物可查看教室、處室與老師資料。</p>
                <button type="button" onclick="refreshMap()" class="text-[11px] text-ukn-700 hover:underline font-semibold shrink-0">↻ 重新整理地圖</button>
            </div>
            ${sf ? `<div class="mt-2 rounded border border-slate-200 bg-white px-3 py-2 space-y-1.5" data-map-legend>
                ${uknMapExtrasHtml()}
                <label class="inline-flex items-center gap-1.5 text-xs font-semibold text-slate-800"><input type="checkbox" ${safe ? 'checked' : ''} onchange="toggleMapSafety(this.checked)"> 顯示安全與疏散資訊</label>
                ${safe ? `<div class="flex flex-wrap items-center gap-x-4 gap-y-1 text-[11px] text-slate-600"><span><span class="inline-block w-3 h-3 align-middle mr-1 border border-[#d2a49b] bg-[#f9e8e2]"></span>斜線＝原圖危險區域 (不是通道，也不能當捷徑)</span>
                <span>戶外緊急按鈕、AED、巡邏點與疏散箭頭還沒依新圖核對座標，暫不畫在地圖上</span></div>
                ${(sf.danger || []).length ? `<div class="pt-1 border-t border-slate-100" data-danger-notes>
                    <div class="text-xs font-bold text-red-800 mb-0.5">校園有安全顧慮地點說明</div>
                    <ol class="space-y-0.5 text-[11px] text-slate-700">${sf.danger.map(z => `<li class="flex gap-1.5"><button type="button" onclick="showMapDanger(${Number(z.id)})" class="shrink-0 rounded-full bg-red-600 text-white font-bold w-4 h-4 leading-4 text-center text-[10px]" aria-label="在地圖上看危險區域 ${Number(z.id)}">${Number(z.id)}</button><span>${esc(z.note)}</span></li>`).join('')}</ol></div>` : ''}
                ${sf.source ? `<p class="text-[11px] text-slate-400">安全資訊依「${esc(sf.source)}」。</p>` : ''}` : ''}
            </div>` : ''}
        </div>
        <div id="mapInfo" class="space-y-3">${infoHtml || `<div class="text-sm text-slate-500">點地圖上的建築物，或在上方搜尋教室代碼、班級、處室、老師。</div>
            <div class="text-xs text-slate-600 space-y-1"><div class="font-bold">教室代碼怎麼看？</div><div>第一個字母是大樓，第一個數字是樓層：C402 = 第一教學大樓 (C) 4 樓。</div></div>`}</div>`;
    uknMapWire();
}

// ---------- 12/28 新版校園地圖：static/img/ukn-campus-map.svg (依校方疏散圖重描、北方朝右，viewBox -28 -45 1750 1080) ----------
// SVG 的地點 id → 原本的建築代碼 (後端 campus/facilities.py)；建築資料、樓層、教室查詢都沿用原本的代碼
const UKN_MAP_SVG_URL = '/img/ukn-campus-map.svg?v=20261228c';
const UKN_MAP_IDS = { 'building-admin': 'A', 'building-cih': 'CIH', 'building-first': 'C', 'building-e': 'E', 'building-sac': 'SAC',
    'sports-field': 'BBC', 'parking': 'PRK', 'guardhouse': 'GRD', 'plaza-kangning': 'KNP', 'plaza-angel': 'AGP', 'plaza-east': 'YSP' };
const UKN_MAP_NOTES = {
    'passage-ce': 'C 棟（第一教學大樓）和 E 棟（第二教學大樓）1 樓相連的通道，靠康寧路側的圍欄。寬度為示意。',
    'parking': '停車場在地下室 (B1)。',
    'gate-main': '依原圖入口標示近似定位。',
    'gate-back': '依原圖後門出口標示近似定位。',
    'gate-side': '依原圖側門出口標示近似定位。',
};
// 生活點在新圖上的位置 (12/28 依使用者說明)：外送都在圍欄外，外送員不進校園
// familymart = 第二教學大樓 (E) 和第一教學大樓 (C) 中間；delivery = 第二教學大樓 (E) 和第一教學大樓 (C) 中間那條路走到底的圍欄外；delivery_gate = 大門旁、警衛室外的圍欄外
const UKN_MAP_SPOTS = { delivery: { x: 655, y: 792, label: 'right' }, delivery_gate: { x: 250, y: 582, label: 'right' },
    familymart: { x: 622, y: 600, label: 'below', color: '#0EA5E9', text: '#0369A1' } };  // 全家：C棟和E棟中間 (圍欄內)
function uknMapSpotsSvg() {
    return uknMapSpotsSvgFor(mapData?.spots || [], uknMapSpotSel, esc);
}
// 後台地圖 (admin-core.js) 也用同一套畫法；位置存在資料 (map_x/map_y，後台可改)，舊資料沒有才用預設
function uknMapSpotsSvgFor(spots, selected, escFn) {
    const esc = escFn;
    return spots.map(sp => {
        const d = UKN_MAP_SPOTS[sp.id] || {};
        const at = { x: sp.map_x ?? d.x, y: sp.map_y ?? d.y, label: sp.map_label || d.label, color: d.color, text: d.text };
        if (at.x === undefined || at.y === undefined) return '';
        const on = selected === sp.id;
        return `<g class="ukn-spot" data-map-spot="${esc(sp.id)}" role="button" tabindex="0" aria-label="${esc(sp.name)}" style="cursor:pointer">
            <title>${esc(sp.name)}：${esc(sp.detail || '')}</title>
            <circle cx="${at.x}" cy="${at.y}" r="24" fill="${on ? '#FF8A45' : '#fff'}" stroke="${on ? '#D65A20' : (at.color || '#E11D48')}" stroke-width="4"/>
            <text x="${at.x}" y="${at.y + 10}" text-anchor="middle" font-size="27" pointer-events="none">${esc(sp.icon || '🛵')}</text>
            <text x="${at.label === 'below' ? at.x : at.x + 32}" y="${at.label === 'below' ? at.y + 52 : at.y + 9}"${at.label === 'below' ? ' text-anchor="middle"' : ''} font-size="25" font-weight="700" fill="${at.text || '#BE123C'}" pointer-events="none" style="paint-order:stroke;stroke:#fff;stroke-width:5px;stroke-linejoin:round">${esc(sp.name)}</text></g>`;
    }).join('');
}
const UKN_MAP_BASE = { x: -28, y: -45, w: 1750, h: 1080 };
let uknMapSpotSel = null, uknMapSvg = null, uknMapView = { ...UKN_MAP_BASE }, uknMapSel = null, uknMapDrag = null, uknMapSuppress = false;
async function uknMapLoad() {
    if (uknMapSvg) return;
    const r = await fetch(UKN_MAP_SVG_URL);
    if (!r.ok) throw new Error('校園地圖載入失敗');
    uknMapSvg = await r.text();
}
// 12/28：對應改存在後台資料 (大樓的 map_id)，後台改了學生端、行政人員、管理員看到的都一樣；舊資料沒有 map_id 才用預設
function uknMapIds() {
    const m = {};
    (mapData?.buildings || []).forEach(b => { if (b.map_id) m[b.map_id] = b.code; });
    return Object.keys(m).length ? m : UKN_MAP_IDS;
}
const uknMapCodeToId = code => Object.keys(uknMapIds()).find(k => uknMapIds()[k] === code) || null;
// 下拉選單選地點 (12/28)：地圖上的建築／戶外空間、出入口與通道、新圖沒畫出位置的建築 (例：克明樓)、生活點 (外送取餐…)
const UKN_MAP_OTHERS = [['passage-ce', 'C棟–E棟 1F 通道'], ['gate-main', '大門'], ['gate-side', '側門出口'], ['gate-back', '後門出口']];
function uknMapExtrasHtml() {
    const onMap = new Set(Object.values(uknMapIds()));
    const all = mapData?.buildings || [];
    const opt = (v, t) => `<option value="${esc(v)}">${esc(t)}</option>`;
    const mapped = Object.entries(uknMapIds()).map(([, code]) => all.find(x => x.code === code)).filter(Boolean);
    const others = all.filter(x => !onMap.has(x.code));
    const spots = mapData?.spots || [];
    const cur = mapHighlight ? 'b:' + mapHighlight : uknMapSel ? 'f:' + uknMapSel : uknMapSpotSel ? 's:' + uknMapSpotSel : '';
    const html = `<label class="flex flex-wrap items-center gap-1.5 text-xs text-slate-700" data-ukn-map-extra>
        <span class="font-semibold">選擇地點</span>
        <select onchange="uknMapPick(this.value)" class="border border-slate-300 rounded px-2 py-1 text-xs bg-white max-w-full" data-ukn-map-select>
            <option value="">— 請選擇建築、出入口或生活點 —</option>
            <optgroup label="建築與戶外空間">${mapped.map(x => opt('b:' + x.code, x.name)).join('')}</optgroup>
            <optgroup label="出入口與通道">${UKN_MAP_OTHERS.map(([id, n]) => opt('f:' + id, n)).join('')}</optgroup>
            ${others.length ? `<optgroup label="新圖未標出位置的建築">${others.map(x => opt('b:' + x.code, x.name)).join('')}</optgroup>` : ''}
            ${spots.length ? `<optgroup label="生活點">${spots.map(sp => opt('s:' + sp.id, `${sp.icon || '📍'} ${sp.name}`)).join('')}</optgroup>` : ''}
        </select></label>
        <div class="flex flex-wrap items-center gap-x-4 gap-y-1 text-[11px] text-slate-600 mt-1"><span><span class="inline-block w-3 h-2 rounded-sm align-middle mr-1 bg-purple-500"></span>C棟–E棟 1F 通道 (靠圍欄)</span><span><span class="inline-block w-3 h-3 rounded-sm align-middle mr-1 bg-yellow-400 border border-yellow-700"></span>樓梯</span><span><span class="inline-block w-3 h-3 rounded-sm align-middle mr-1 bg-blue-500 border border-blue-700"></span>電梯</span><span><span class="font-bold text-violet-700">B1</span> 停車場在地下室</span><span><span class="inline-block w-2.5 h-2.5 rounded-full align-middle mr-1 border-2 border-rose-600"></span>🛵 外送取餐 (圍欄外)</span><span><span class="inline-block w-2.5 h-2.5 rounded-full align-middle mr-1 border-2 border-sky-500"></span>🏪 全家</span></div>`;
    return cur ? html.replace(`value="${esc(cur)}"`, `value="${esc(cur)}" selected`) : html;
}
function uknMapPick(v) {
    if (!v) return;
    const [kind, id] = [v.slice(0, 1), v.slice(2)];
    if (kind === 'b') { uknMapSel = null; selectBuilding(id); }
    else if (kind === 's') showMapSpot(id);
    else { const el = document.querySelector(`[data-ukn-map] svg #${CSS.escape(id)}`); if (el) uknMapChoose(el); }
}
function uknMapApply() {
    const svg = document.querySelector('[data-ukn-map] svg');
    if (!svg) return;
    const B = UKN_MAP_BASE, v = uknMapView;
    v.x = Math.max(B.x, Math.min(B.x + B.w - v.w, v.x));
    v.y = Math.max(B.y, Math.min(B.y + B.h - v.h, v.y));
    svg.setAttribute('viewBox', [v.x, v.y, v.w, v.h].join(' '));
    const z = document.querySelector('[data-ukn-map-zoom]');
    if (z) z.textContent = Math.round(B.w / v.w * 100) + '%';
    const box = document.querySelector('[data-ukn-map]');
    if (box) { box.classList.toggle('cursor-grab', v.w < B.w); box.style.touchAction = v.w < B.w ? 'none' : ''; }  // 放大後手指拖曳移動地圖；沒放大時照常捲動頁面
}
function uknMapZoom(factor) {
    const B = UKN_MAP_BASE, v = uknMapView, oldW = v.w, oldH = v.h;
    v.w = Math.max(B.w / 4, Math.min(B.w, v.w / factor));
    v.h = v.w * B.h / B.w;
    v.x += (oldW - v.w) / 2; v.y += (oldH - v.h) / 2;
    uknMapApply();
}
function uknMapReset() { uknMapView = { ...UKN_MAP_BASE }; uknMapApply(); }
function uknMapChoose(el) {
    const code = uknMapIds()[el.id];
    if (code && (mapData?.buildings || []).some(x => x.code === code)) { uknMapSel = null; selectBuilding(code); return; }
    mapHighlight = null;
    uknMapSel = el.id;
    const pending = el.dataset.status === 'verify-name' ? '名稱沿用原程式，官方圖字樣待確認。' : '';
    renderMap(`<div class="rounded border border-slate-200 bg-white p-3 space-y-1" data-ukn-map-info>
        <div class="font-bold text-slate-900">${esc(el.dataset.name || '')}</div>
        <p class="text-sm text-slate-700">${esc(UKN_MAP_NOTES[el.id] || pending || '依官方疏散圖近似描繪，詳細資料請洽校方。')}</p></div>`);
}
function uknMapWire() {
    const box = document.querySelector('[data-ukn-map]');
    const svg = box?.querySelector('svg');
    if (!svg) {
        if (!uknMapSvg) uknMapLoad().then(() => renderMap(document.getElementById('mapInfo')?.innerHTML)).catch(() => {});
        return;
    }
    svg.setAttribute('preserveAspectRatio', 'xMidYMid meet');
    svg.setAttribute('role', 'group');
    svg.style.width = '100%'; svg.style.height = 'auto'; svg.style.display = 'block';
    const selId = mapHighlight ? uknMapCodeToId(mapHighlight) : uknMapSel;
    svg.querySelectorAll('.feature').forEach(f => {
        const on = f.id === selId;
        f.classList.toggle('is-selected', on);
        f.setAttribute('aria-pressed', String(on));
        if (on) {  // 📍 標出選到的地點在哪 (後台地圖也一樣)
            const r = f.getBBox(), cx = r.x + r.width / 2, top = Math.max(r.y - 8, -30);
            f.parentNode.insertAdjacentHTML('beforeend', `<g pointer-events="none" data-map-pin><text x="${cx}" y="${top}" text-anchor="middle" font-size="46">📍</text>
                <text x="${cx}" y="${top - 50}" text-anchor="middle" font-size="26" font-weight="700" fill="#C2410C" style="paint-order:stroke;stroke:#fff;stroke-width:6px">${esc(f.dataset.name || '')}</text></g>`);
        }
    });
    const fac = svg.querySelector('#layer-facilities');
    if (fac) fac.innerHTML = uknMapSpotsSvg();
    const hz = svg.querySelector('#layer-hazards');
    if (hz) hz.style.display = mapData?.safety && mapSafetyOn() ? '' : 'none';
    svg.addEventListener('click', e => {
        if (uknMapSuppress) { uknMapSuppress = false; return; }
        const sp = e.target.closest('.ukn-spot');
        if (sp) { showMapSpot(sp.dataset.mapSpot); return; }
        const v = e.target.closest('.stair, .elevator');  // 點樓梯／電梯 = 看所在的那棟
        if (v && v.dataset.building) { uknMapSel = null; selectBuilding(v.dataset.building); return; }
        const f = e.target.closest('.feature');
        if (f && svg.contains(f)) uknMapChoose(f);
    });
    svg.addEventListener('keydown', e => {
        if (e.key !== 'Enter' && e.key !== ' ') return;
        const sp = e.target.closest('.ukn-spot');
        if (sp) { e.preventDefault(); showMapSpot(sp.dataset.mapSpot); return; }
        const f = e.target.closest('.feature');
        if (f) { e.preventDefault(); uknMapChoose(f); }
    });
    box.addEventListener('pointerdown', e => {
        uknMapSuppress = false;
        if (e.button !== 0 || uknMapView.w >= UKN_MAP_BASE.w) return;
        uknMapDrag = { id: e.pointerId, x: e.clientX, y: e.clientY, vx: uknMapView.x, vy: uknMapView.y, moved: false };
    });
    box.addEventListener('pointermove', e => {
        const d = uknMapDrag;
        if (!d || d.id !== e.pointerId) return;
        const dx = e.clientX - d.x, dy = e.clientY - d.y;
        if (!d.moved && Math.hypot(dx, dy) > 5) { d.moved = true; box.setPointerCapture(e.pointerId); }
        if (d.moved) { const k = svg.getScreenCTM().a; uknMapView.x = d.vx - dx / k; uknMapView.y = d.vy - dy / k; uknMapApply(); }
    });
    const finish = e => { if (!uknMapDrag || uknMapDrag.id !== e.pointerId) return; uknMapSuppress = uknMapDrag.moved; uknMapDrag = null; };
    box.addEventListener('pointerup', finish);
    box.addEventListener('pointercancel', finish);
    uknMapApply();
}

// ---------- 地圖外形 (依學校「校園安全及危險區域緊急疏散圖」描的，後端 campus/facilities.py MAP_LAYOUT) ----------
// 斜的康寧路三段七十五巷、校內道路、步道、校園外圍虛線
function mapLayoutHtml(L) {
    if (!L) return '';
    const line = pts => pts.map((p, i) => `${i ? 'L' : 'M'}${p[0]} ${p[1]}`).join(' ');
    const [sx, sy, rot] = L.street_label || [6, 34.6, 32.7];
    return `<polygon points="${L.street.map(p => p.join(',')).join(' ')}" fill="#e2e8f0" data-map-street/>
        <text x="0" y="0" font-size="2.2" fill="#64748b" transform="translate(${sx} ${sy}) rotate(${rot})">${esc(mapStreetName())}</text>
        ${L.trail ? `<path d="${line(L.trail.points)}" stroke="#e7e5e4" stroke-width="1.8" fill="none" stroke-linecap="round" data-map-trail/>` : ''}
        ${(L.roads || []).map(r => `<path d="${line(r.points)}" stroke="#e5e7eb" stroke-width="2" fill="none" stroke-linejoin="round" data-map-road/>`).join('')}
        <path d="${L.fence}" fill="none" stroke="#1d4ed8" stroke-width="0.35" stroke-dasharray="1.2 0.8" data-map-fence><title>校園外圍</title></path>`;
}
function mapRoadLabelsHtml(L) {
    if (!L) return '';
    const roads = (L.roads || []).filter(r => r.label && r.label_at).map(r => `<text x="${r.label_at[0]}" y="${r.label_at[1]}" text-anchor="middle" font-size="1.6" font-weight="700" fill="#64748b">${esc(r.label)}</text>`);
    const t = L.trail;
    if (t && t.label) {
        const [a, c] = [t.points[0], t.points[t.points.length - 1]];
        const ang = Math.atan2(c[1] - a[1], c[0] - a[0]) * 180 / Math.PI;
        roads.push(`<text x="0" y="0" text-anchor="middle" font-size="1.5" fill="#78716c" transform="translate(${(a[0] + c[0]) / 2 - 0.9} ${(a[1] + c[1]) / 2}) rotate(${ang + 180})">${esc(t.label)}</text>`);
    }
    (L.labels || []).forEach(t => roads.push(`<text x="${t.x}" y="${t.y}" text-anchor="middle" font-size="1.6" fill="#475569" pointer-events="none">${esc(t.text)}</text>`));
    return roads.join('');
}
// 大樓附屬的形狀 (第一教學大樓上面的樓梯) 與邊線：點了看所屬大樓
function mapShapesHtml(L) {
    if (!L) return '';
    const lines = (L.lines || []).map(pts => `<path d="${pts.map((p, i) => `${i ? 'L' : 'M'}${p[0]} ${p[1]}`).join(' ')}" fill="none" stroke="#003c9d" stroke-width="0.3" stroke-linejoin="round" data-map-line/>`);
    const shapes = (L.shapes || []).map(sh => {
        const xs = sh.points.map(p => p[0]), ys = sh.points.map(p => p[1]);
        const [cx, cy] = sh.label_at || [(Math.min(...xs) + Math.max(...xs)) / 2, (Math.min(...ys) + Math.max(...ys)) / 2];
        const on = mapHighlight === sh.code;
        return `<g role="button" tabindex="0" aria-label="${esc(sh.label || '')}" onclick="selectBuilding('${esc(sh.code)}')" style="cursor:pointer" data-map-shape>
            <polygon points="${sh.points.map(p => p.join(',')).join(' ')}" fill="${on ? '#ff5511' : (sh.fill || '#003c9d')}" fill-opacity="${on ? 0.9 : (sh.fill ? 0.55 : 0.14)}" stroke="${on ? '#c2410c' : (sh.stroke || '#003c9d')}" stroke-width="0.3" stroke-linejoin="round"/>
            ${sh.label ? `<text x="${cx}" y="${cy + 0.6}" text-anchor="middle" font-size="${sh.font || 1.7}" font-weight="700" fill="${on ? '#fff' : (sh.text || '#00295f')}"${sh.angle ? ` transform="rotate(${sh.angle} ${cx} ${cy})"` : ''}>${esc(sh.label)}</text>` : ''}</g>`;
    });
    return lines.join('') + shapes.join('');
}

// 大樓：方框、斜的或 L 形 (poly)、疏散空地圓形 (circle)、學生運動場三角形 (tri)；窄高的名字直排 (vertical)
function mapBuildingHtml(x, on, evac) {
    const fill = on ? '#ff5511' : '#003c9d', op = on ? 0.9 : 0.14;
    const stroke = on ? '#c2410c' : (evac ? '#dc2626' : '#003c9d'), sw = on ? 0.6 : 0.3;
    const dash = evac && !on ? 'stroke-dasharray="0.9 0.6"' : '';
    const attrs = `fill="${fill}" fill-opacity="${op}" stroke="${stroke}" stroke-width="${sw}" ${dash} stroke-linejoin="round"`;
    let shape, cx = x.label_at ? x.label_at[0] : x.x + x.w / 2, cy = x.label_at ? x.label_at[1] : x.y + x.h / 2;
    if (x.shape === 'circle') {
        shape = `<ellipse cx="${cx}" cy="${cy}" rx="${x.w / 2}" ry="${x.h / 2}" ${attrs} ${evac ? 'data-map-evac' : ''}/>`;
    } else if (x.shape === 'ring') {  // 「口」字型：外框 + 中間的天井
        const t = Math.min(x.w, x.h) * 0.2;
        shape = `<rect x="${x.x}" y="${x.y}" width="${x.w}" height="${x.h}" rx="0.5" ${attrs}/>
            <rect x="${x.x + t}" y="${x.y + t}" width="${x.w - 2 * t}" height="${x.h - 2 * t}" rx="0.3" fill="#fff" fill-opacity="${on ? 0.25 : 0.75}" stroke="${stroke}" stroke-width="0.2"/>`;
    } else if (x.shape === 'tri') {  // 學生運動場：左下直角三角形，斜邊貼校園外圍
        shape = `<polygon points="${x.x},${x.y} ${x.x},${x.y + x.h} ${x.x + x.w},${x.y + x.h}" ${attrs}/>`;
        cx = x.x + x.w * 0.32; cy = x.y + x.h * 0.72;
    } else if (Array.isArray(x.poly) && x.poly.length >= 3) {
        shape = `<polygon points="${x.poly.map(p => p.join(',')).join(' ')}" ${attrs}/>`;
    } else {
        shape = `<rect x="${x.x}" y="${x.y}" width="${x.w}" height="${x.h}" rx="0.8" ${attrs}/>`;
    }
    let sub = evac ? '疏散空地' : x.sub ? x.sub : x.floors < 2 ? '戶外空間' : (x.hide_code ? `${x.floors}F` : `${x.code} 棟 · ${x.floors}F`);
    const nameFill = on ? '#fff' : '#00295f', subFill = on ? '#fff' : '#475569';
    const shown = x.label || x.name;  // 地圖上空間小時顯示的短名 (例：克明樓 → 圖書館)；完整名稱在 title
    const chars = [...shown];
    let label;
    if (x.vertical) {  // 直排：一個字一行；括號裡的 (圖書館) 另外用小字接在下面，不直排括號
        const m = /^(.*?)[（(](.+?)[）)]\s*$/.exec(shown);
        const main = [...(m ? m[1] : shown)], extra = m ? [...m[2]] : [];
        const fs = Math.min(2.1, (x.h - 1.2) / (main.length + extra.length * 0.72 + (extra.length ? 0.4 : 0)), x.w - 1);
        const fe = fs * 0.72, total = main.length * fs + (extra.length ? 0.4 * fs + extra.length * fe : 0);
        let y = cy - total / 2;
        const spans = main.map(ch => { y += fs; return `<tspan x="${cx}" y="${(y - fs * 0.15).toFixed(2)}" font-size="${fs.toFixed(2)}" font-weight="700" fill="${nameFill}">${esc(ch)}</tspan>`; });
        if (extra.length) y += 0.4 * fs;
        extra.forEach(ch => { y += fe; spans.push(`<tspan x="${cx}" y="${(y - fe * 0.15).toFixed(2)}" font-size="${fe.toFixed(2)}" fill="${subFill}">${esc(ch)}</tspan>`); });
        label = `<text text-anchor="middle">${spans.join('')}</text>`;
    } else {
        const inner = x.shape === 'circle' ? x.w * 0.82 : x.shape === 'tri' ? x.w * 0.5 : x.w;
        let nameText = shown;
        const paren = /^(.*?)[（(](.+?)[）)]\s*$/.exec(shown);
        if (paren && (inner - 0.8) / chars.length < 1.6) {  // 放不下「克明樓（圖書館）」：名字放「克明樓」，括號裡的接到第二行
            nameText = paren[1];
            sub = `${paren[2]} · ${sub}`;
        }
        const fs = Math.min(2.3, (inner - 0.8) / Math.max(1, [...nameText].length), x.h * 0.36);
        const ss = Math.min(1.8, (inner - 0.8) / Math.max(1, [...sub].length * 0.75), x.h * 0.3);
        label = `<text x="${cx}" y="${cy - 0.3}" text-anchor="middle" font-size="${fs.toFixed(2)}" font-weight="700" fill="${nameFill}">${esc(nameText)}</text>
            <text x="${cx}" y="${cy + ss + 0.6}" text-anchor="middle" font-size="${ss.toFixed(2)}" fill="${subFill}">${sub}</text>`;
    }
    return `<g role="button" tabindex="0" aria-label="${esc(x.name)}" onclick="selectBuilding('${esc(x.code)}')" onkeydown="if(event.key==='Enter')selectBuilding('${esc(x.code)}')" style="cursor:pointer">
        <title>${esc(x.name)}（${esc(sub)}）</title>${shape}${label}
        ${on ? `<text x="${cx}" y="${x.shape === 'tri' ? cy - 3 : x.y - 0.6}" text-anchor="middle" font-size="4">📍</text>` : ''}</g>`;
}

// ---------- 安全圖層 (依學校「校園安全及危險區域緊急疏散圖」，後端 campus/facilities.py SAFETY) ----------
const MAP_SAFETY_KEY = 'ukn-map-safety';
function mapSafetyOn() {
    try { return localStorage.getItem(MAP_SAFETY_KEY) !== 'off'; } catch (e) { return true; }
}
function toggleMapSafety(on) {
    try { localStorage.setItem(MAP_SAFETY_KEY, on ? 'on' : 'off'); } catch (e) { /* 無痕模式 */ }
    renderMap(document.getElementById('mapInfo')?.innerHTML);
}
function mapStreetName() {
    const m = /\(([^)]+)\)/.exec(mapData?.gate?.name || '');
    return m ? m[1] : '康寧路三段七十五巷';
}
function mapDangerHtml(sf) {
    return (sf.danger || []).map(z => `<g role="button" tabindex="0" aria-label="危險區域 ${z.id}" data-map-danger="${z.id}" onclick="showMapDanger(${Number(z.id)})" onkeydown="if(event.key==='Enter')showMapDanger(${Number(z.id)})" style="cursor:pointer">
        <polygon points="${z.points.map(p => p.join(',')).join(' ')}" fill="#dc2626" fill-opacity="0.8"/>
        <text x="${z.label_at[0]}" y="${z.label_at[1]}" text-anchor="middle" font-size="1.7" font-weight="700" fill="#fff">${Math.max(...z.points.map(p => p[0])) - Math.min(...z.points.map(p => p[0])) < 7 ? `⚠${z.id}` : `⚠ 危險 ${z.id}`}</text></g>`).join('');
}
function mapSafetyMarksHtml(sf) {
    const btn = (sf.buttons || []).map(([x, y]) => `<circle cx="${x}" cy="${y}" r="0.85" fill="#16a34a" stroke="#fff" stroke-width="0.25" data-map-button><title>戶外緊急按鈕</title></circle>`).join('');
    const aed = (sf.aed || []).map(([x, y]) => `<g data-map-aed><title>AED 放置處</title><rect x="${x - 1.9}" y="${y - 1.1}" width="3.8" height="2.2" rx="0.3" fill="#fff" stroke="#dc2626" stroke-width="0.3"/>
        <text x="${x}" y="${y + 0.6}" text-anchor="middle" font-size="1.5" font-weight="700" fill="#dc2626">AED</text></g>`).join('');
    const phones = (sf.phones || []).map(t => `<g data-map-phone><title>${esc(t.name)}</title><rect x="${t.x - 1.3}" y="${t.y - 1.3}" width="2.6" height="2.6" rx="0.4" fill="#fff" stroke="#475569" stroke-width="0.25"/>
        <text x="${t.x}" y="${t.y + 0.7}" text-anchor="middle" font-size="1.8">📞</text>
        <text x="${t.x + 2}" y="${t.y + 0.7}" font-size="1.8" font-weight="700" fill="#334155">${esc(t.name)}</text></g>`).join('');
    return btn + aed + phones;
}
// 出入口 (大門以外的後門、側門)：不管有沒有勾安全資訊都顯示，圍欄的開口才看得懂
function mapExitsHtml(sf) {
    return (sf.exits || []).map(e => `<g data-map-exit><circle cx="${e.x}" cy="${e.y}" r="1" fill="#ea580c"/>
        ${e.label === 'above' ? `<text x="${e.x}" y="${e.y - 1.6}" text-anchor="middle" font-size="1.8" font-weight="700" fill="#9a3412">${esc(e.name)}</text>`
            : `<text x="${e.label === 'left' ? e.x - 1.6 : e.x + 1.6}" y="${e.y + 0.7}" ${e.label === 'left' ? 'text-anchor="end"' : ''} font-size="1.8" font-weight="700" fill="#9a3412">${esc(e.name)}</text>`}</g>`).join('');
}
// 電梯：一直顯示 (行動不便、搬東西的同學要找)
function mapElevatorsHtml(L) {
    return ((L && L.elevators) || []).map(e => { const z = Number(e.s) || 2.3; return `<g data-map-elevator><title>電梯</title>
        <rect x="${e.x - z / 2}" y="${e.y - z / 2}" width="${z}" height="${z}" rx="0.4" fill="#fff" stroke="#7c3aed" stroke-width="0.25"/>
        <text x="${e.x}" y="${e.y + z * 0.33}" text-anchor="middle" font-size="${(z * 0.87).toFixed(2)}">🛗</text></g>`; }).join('');
}

function showMapDanger(id) {
    uknMapSel = null;
    const z = (mapData?.safety?.danger || []).find(x => Number(x.id) === Number(id));
    if (!z) return;
    mapHighlight = null;
    renderMap(`<div class="rounded border border-red-300 bg-red-50 p-3 space-y-1" data-danger-info>
        <div class="font-bold text-red-800">⚠️ 小心危險：危險區域 ${Number(z.id)}</div>
        <p class="text-sm text-slate-800">${esc(z.note)}</p>
        <p class="text-xs text-slate-600">晚上盡量結伴、走有燈的主要道路；遇到緊急狀況可以按附近的戶外緊急按鈕 (綠點) 或打給警衛室。</p></div>`);
}

// 生活點 (外送取餐…)：點了在右邊顯示說明
function showMapSpot(id) {
    uknMapSel = null;
    const sp = (mapData?.spots || []).find(x => x.id === id);
    if (!sp) return;
    mapHighlight = null;
    uknMapSpotSel = id;
    renderMap(`<div class="rounded border border-emerald-200 bg-emerald-50 p-3 space-y-1" data-spot-info>
        <div class="font-bold text-slate-900">${esc(sp.icon || '📍')} ${esc(sp.name)}</div>
        <p class="text-sm text-slate-700">${esc(sp.detail || '')}</p></div>`);
}

// 處室只有位置文字 (例如「行政大樓 2 樓 教務處」)，從文字抓樓層；抓不到回傳 null
// 「B1」→ -1 (地下室)；「1～5 樓」這種跨好幾層的不算單一樓層，回傳 null (以前會被當成 5 樓)
function floorFromText(text) {
    const t = String(text || '');
    const b = /\bB(\d)\b/i.exec(t);
    if (b) return -Number(b[1]);
    if (/\d+\s*[～~\-–至到]\s*\d+\s*(?:樓|F)/i.test(t)) return null;
    const m = /(\d+)\s*(?:樓|F)/i.exec(t);
    if (m) return Number(m[1]);
    const zh = /(?:^|[^一二三四五六七八九十])([一二三四五六七八九])\s*樓/.exec(t);  // 「五樓」
    return zh ? '一二三四五六七八九'.indexOf(zh[1]) + 1 : null;
}
const floorLabel = f => (f < 0 ? `B${-f}` : `${f}F`);
const UNKNOWN_FLOOR = 'x';  // 「樓層待確認」那一格

let mapFloor = null;  // 目前展開的是哪一層 (null = 還沒點樓層)
// 螢光筆 (12/17)：{term: 使用者打的字, target: 搜到的老師名字／教室代碼／處室名稱}；地圖右邊的清單把 term 標黃、target 整列標出來
let mapMark = null;
function mapMarkHtml(text) {
    const safe = esc(text);
    const term = String(mapMark?.term || '').trim();
    if (!term || !safe) return safe;
    const re = new RegExp(esc(term).replace(/[.*+?^${}()|[\]\\]/g, '\\$&'), 'gi');
    return safe.replace(re, m => `<mark class="search-hit">${m}</mark>`);
}
// 搜到的那一筆：名字裡有使用者打的字就標那幾個字，沒有 (例如打教室代碼、名字顯示的是廳名) 就整個名字標起來
function mapMarkName(text, isTarget) {
    const html = mapMarkHtml(text);
    return isTarget && !html.includes('<mark') ? `<mark class="search-hit">${esc(text)}</mark>` : html;
}
// 代碼欄可能是一串 (「C6010/C6020/…/C6100」)：拆開比對，才標得到那一間
const mapIsTarget = (...names) => !!mapMark?.target && names.some(n => n && (String(n) === String(mapMark.target) || String(n).split('/').includes(String(mapMark.target))));
// 12/17 老師意見：用人名搜老師 → 地圖只顯示那位老師 (不列整層)；查某棟某樓 (或按「看這層全部」) 才列出全部老師
let mapOnlyTeacher = null;
function mapShowWholeFloor(code, floor) {
    mapOnlyTeacher = null;
    selectBuilding(code, floor, { keep: true });
}

// 點建築物：旁邊展開「樓層剖面圖」，每一層顯示有幾間教室 / 處室 / 老師，點某一層再列出那一層的內容
function selectBuilding(code, floor = null, opts = {}) {
    if (!opts.focus) mapOnlyTeacher = null;  // 自己點大樓、點樓層 = 看全部
    if (code !== mapHighlight) mapFloor = null;
    mapHighlight = code;
    if (opts.keep) mapFloor = floor;
    else if (floor !== null) mapFloor = (mapFloor === floor ? null : floor);  // 再點同一層 = 收起
    const x = mapData.buildings.find(b => b.code === code);
    if (!x) return;
    const allRooms = mapData.rooms.filter(r => r.building === code);
    const allOffices = mapData.offices.filter(o => o.building === code).map(o => ({ ...o, floor: o.floor ?? floorFromText(o.location) }));
    const allTeachers = mapData.teachers.filter(t => t.building === code);
    // 12/22 試算表「校園地圖樓層」的其他空間 (教室、實驗室、會談室…)：處室清單、可借用教室沒有的才列
    const allSpaces = (mapData.spaces || []).filter(s => s.building === code);
    const bName = mapMarkHtml(x.name);  // 搜尋大樓時把打的字標黃
    const buildingLabel = x.hide_code ? `${bName}（${x.floors} 層）` : `${bName}（${esc(x.code)} 棟，${x.floors} 層）`;

    // 樓層：地下室 (B1…) ~ 建築物樓高，再加上資料裡出現、但超出樓高的樓層；由高往低排，看起來像大樓剖面
    const floorSet = new Set(Array.from({ length: Math.max(x.floors || 1, 1) }, (_, i) => i + 1));
    for (let i = 1; i <= (x.basements || 0); i++) floorSet.add(-i);
    [...allRooms, ...allOffices, ...allTeachers, ...allSpaces].forEach(i => { if (Number.isFinite(Number(i.floor)) && i.floor !== null) floorSet.add(Number(i.floor)); });
    // 還沒確認在幾樓的老師、處室 (試算表寫「樓層待核對」)：不屬於任何一層，另外放在剖面圖最下面一格
    const noFloor = i => i.floor === null || i.floor === undefined || i.floor === '' || !Number.isFinite(Number(i.floor));
    const hasUnknown = [...allRooms, ...allOffices, ...allTeachers, ...allSpaces].some(noFloor);
    const floors = [...[...floorSet].sort((a, b) => b - a), ...(hasUnknown ? [UNKNOWN_FLOOR] : [])];
    const onFloor = (list, f) => list.filter(i => (f === UNKNOWN_FLOOR ? noFloor(i) : !noFloor(i) && Number(i.floor) === f));
    const isOutdoor = (x.floors || 1) < 2 && !allRooms.length && !allOffices.length && !allTeachers.length && !allSpaces.length;
    if (mapFloor !== null && !floors.includes(mapFloor)) mapFloor = null;

    const chip = (n, label, tone) => n ? `<span class="text-[10px] font-semibold px-1.5 py-0.5 rounded ${tone}">${label} ${n}</span>` : '';
    const floorStack = isOutdoor ? '' : `
        <div>
            <div class="text-xs font-bold text-slate-600 mb-1">樓層（點一層看裡面有什麼）</div>
            <div class="border-2 border-ukn-700/60 rounded-t-lg overflow-hidden bg-white" role="list" aria-label="${esc(x.name)} 樓層">
                ${floors.map(f => {
                    const r = onFloor(allRooms, f).length, o = onFloor(allOffices, f).length, t = onFloor(allTeachers, f).length, s = onFloor(allSpaces, f).length;
                    const on = mapFloor === f, empty = !r && !o && !t && !s;
                    const arg = f === UNKNOWN_FLOOR ? `'${UNKNOWN_FLOOR}'` : f;
                    return `<button type="button" role="listitem" onclick="selectBuilding('${esc(code)}', ${arg})" aria-pressed="${on}"
                        class="w-full flex items-center gap-2 px-2 py-2 border-b last:border-b-0 border-slate-200 text-left transition
                               ${on ? 'bg-accent-500 text-white' : empty ? 'bg-slate-50 hover:bg-slate-100' : 'hover:bg-ukn-50'}">
                        <span class="${f === UNKNOWN_FLOOR ? 'w-auto text-xs px-1' : 'w-9 text-sm'} shrink-0 text-center font-black ${on ? 'text-white' : 'text-ukn-800'}">${f === UNKNOWN_FLOOR ? '樓層待確認' : floorLabel(f)}</span>
                        <span class="flex flex-wrap gap-1 flex-1">
                            ${empty ? `<span class="text-[11px] ${on ? 'text-white/90' : 'text-slate-400'}">沒有登錄的教室或辦公室</span>` :
                                chip(o, '處室', on ? 'bg-white/25 text-white' : 'bg-amber-100 text-amber-800') +
                                chip(r, '教室', on ? 'bg-white/25 text-white' : 'bg-sky-100 text-sky-800') +
                                chip(t, '老師', on ? 'bg-white/25 text-white' : 'bg-emerald-100 text-emerald-800') +
                                chip(s, '空間', on ? 'bg-white/25 text-white' : 'bg-violet-100 text-violet-800')}
                        </span>
                        <span class="text-xs ${on ? 'text-white' : 'text-slate-400'}">${on ? '▾' : '▸'}</span>
                    </button>`;
                }).join('')}
            </div>
            <div class="h-1.5 bg-slate-300 rounded-b"></div>
        </div>`;

    // 點了某一層就只列那一層；還沒點就列整棟 (跟以前一樣)
    const focusT = mapOnlyTeacher && allTeachers.find(t => t.name === mapOnlyTeacher);
    const rooms = focusT ? [] : mapFloor === null ? allRooms : onFloor(allRooms, mapFloor);
    const offices = focusT ? [] : mapFloor === null ? allOffices : onFloor(allOffices, mapFloor);
    const teachers = focusT ? [focusT] : mapFloor === null ? allTeachers : onFloor(allTeachers, mapFloor);
    const spaces = focusT ? [] : mapFloor === null ? allSpaces : onFloor(allSpaces, mapFloor);
    const scopeName = mapFloor === UNKNOWN_FLOOR ? '樓層待確認的' : `${floorLabel(mapFloor)} 有什麼`;
    const floorArg = mapFloor === UNKNOWN_FLOOR ? `'${UNKNOWN_FLOOR}'` : mapFloor;
    const scope = focusT ? `<div class="flex flex-wrap items-center justify-between gap-2"><div class="text-sm font-bold text-accent-500">只顯示你搜尋的老師</div>
            <button type="button" onclick="mapShowWholeFloor('${esc(code)}', ${floorArg})" class="text-[11px] text-ukn-700 hover:underline">看${mapFloor === null ? '整棟' : '這層'}全部</button></div>`
        : mapFloor === null ? '' : `<div class="flex items-center justify-between"><div class="text-sm font-bold text-accent-500">${scopeName}</div><button type="button" onclick="selectBuilding('${esc(code)}', ${mapFloor === UNKNOWN_FLOOR ? `'${UNKNOWN_FLOOR}'` : mapFloor})" class="text-[11px] text-ukn-700 hover:underline">看整棟</button></div>`;
    const nothing = mapFloor !== null && !rooms.length && !offices.length && !teachers.length && !spaces.length
        ? `<div class="text-sm text-slate-500">${floorLabel(mapFloor)} 目前沒有登錄的教室、處室或老師研究室。</div>` : '';
    renderMap(`
        <div class="rounded border border-accent-500/40 bg-accent-50 p-3"><div class="font-bold text-slate-900">${buildingLabel}</div><div class="text-xs text-slate-600 mt-1">${esc(x.desc)}</div></div>
        ${floorStack}
        ${scope}${nothing}
        ${offices.length ? `<div><div class="text-xs font-bold text-slate-600 mb-1">處室</div>${offices.map(o => `<div class="text-sm ${mapIsTarget(o.name) ? 'map-target bg-yellow-100 ring-1 ring-yellow-300 rounded px-1' : ''}">${mapMarkName(o.name, mapIsTarget(o.name))}<span class="text-xs text-slate-500"> · ${esc(o.location)}${o.phone ? ` · ${esc(o.phone)}` : ''}</span></div>`).join('')}</div>` : ''}
        ${rooms.length ? `<div><div class="text-xs font-bold text-slate-600 mb-1">教室（${rooms.length}）</div>${rooms.map(r => `<div class="text-sm ${mapIsTarget(r.room_id, r.name) ? 'map-target bg-yellow-100 ring-1 ring-yellow-300 rounded px-1' : ''}">${mapMarkName(r.name, mapIsTarget(r.room_id, r.name))}<span class="text-xs text-slate-500"> · ${floorLabel(r.floor)} · ${r.capacity || 0}人${r.desc ? ` · ${esc(r.desc)}` : ''}</span></div>`).join('')}</div>` : ''}
        ${spaces.length ? `<div><div class="text-xs font-bold text-slate-600 mb-1">其他空間（${spaces.length}）</div><div class="space-y-0.5 max-h-56 overflow-y-auto pr-1">${spaces.map(s => `<div class="text-sm break-words ${mapIsTarget(s.code, s.name) ? 'map-target bg-yellow-100 ring-1 ring-yellow-300 rounded px-1' : ''}">${s.code ? `<span class="font-semibold text-slate-900">${esc(s.code.split('/').join('、'))}</span> ` : ''}${mapMarkName(s.name, mapIsTarget(s.code, s.name))}<span class="text-xs text-slate-500">${mapFloor === null && !noFloor(s) ? ` · ${floorLabel(Number(s.floor))}` : ''}${s.note ? ` · ${esc(s.note)}` : ''}</span></div>`).join('')}</div></div>` : ''}
        ${teachers.length ? `<div><div class="text-xs font-bold text-slate-600 mb-1">老師研究室${focusT ? '' : `（${teachers.length}）`}</div><div class="space-y-1.5 max-h-64 overflow-y-auto pr-1">${teachers.map(t => {
            const safeName = JSON.stringify(t.name).replace(/"/g, '&quot;');
            const roomInfo = (t.classrooms && t.classrooms.length) ? `<span class="text-[11px] bg-slate-100 text-slate-700 px-1.5 py-0.5 rounded">教室：${esc(t.classrooms.join('、'))}</span>` : '';
            return `<div class="text-sm border-b border-slate-100 pb-1 last:border-0 ${mapIsTarget(t.name) ? 'map-target bg-yellow-100 ring-1 ring-yellow-300 rounded px-1' : ''}">
                <div class="flex items-center justify-between gap-2">
                    <div><span class="font-semibold text-slate-900">${mapMarkName(t.name, mapIsTarget(t.name))} 老師</span><span class="text-xs text-slate-500"> · ${esc(t.office)}${t.ext ? ` · ${esc(t.ext)}` : ''}</span></div>
                    <button type="button" onclick="showTeacherTimetable(${safeName})" class="text-[11px] text-ukn-700 hover:underline shrink-0">課表</button>
                </div>
                ${roomInfo ? `<div class="flex flex-wrap gap-1 mt-0.5">${roomInfo}</div>` : ''}
            </div>`;
        }).join('')}</div></div>` : ''}`);
    // 搜到的那一位老師在可捲動的清單裡：捲到看得到
    document.querySelector('#mapBody .map-target')?.scrollIntoView({ block: 'nearest' });
}

// 搜到的那一筆在幾樓：位置文字有寫就用；沒寫 (老師研究室常這樣) 改用老師、教室、處室資料裡的樓層
function mapTargetFloor(r, target) {
    const num = v => (v !== null && v !== undefined && v !== '' && Number.isFinite(Number(v)) ? Number(v) : null);
    const fromText = floorFromText(r.where);
    if (fromText !== null && fromText !== undefined) return fromText;
    const t = mapData.teachers.find(x => x.name === target && x.building === r.building);
    const room = mapData.rooms.find(x => (x.room_id === target || x.name === r.name) && x.building === r.building);
    const office = mapData.offices.find(x => x.name === target && x.building === r.building);
    return num(t?.floor) ?? num(room?.floor) ?? num(office?.floor ?? (office ? floorFromText(office.location) : null));
}

// opts (智慧搜尋帶過來)：term = 使用者打的字、target = 搜到的那一筆、auto = 只有一筆時直接打開那棟那一層
async function findOnMap(text, opts = {}) {
    const q = (text ?? document.getElementById('mapSearch').value).trim();
    if (!q) return;
    if (!mapData) await loadMap();
    mapMark = { term: opts.term || q, target: opts.target || null };
    try {
        const results = (await api(`/api/campus/map/find?q=${encodeURIComponent(q)}`)).data;
        if (!results.length) { renderMap(`<div class="text-sm text-slate-500">找不到「${esc(q)}」，試試教室代碼（例如 C402）或處室名稱。</div>`); mapHighlight = null; return; }
        mapHighlight = results[0].building;
        // 智慧搜尋帶過來的：找到「就是那一筆」(老師、處室、教室) 就直接打開那棟那一層，不用再點一次
        const tgt = String(opts.target || '');
        const pick = opts.auto && (results.find(r => tgt && (r.name === tgt || r.name === `${tgt} 老師` || r.name.split(' ')[0] === tgt))
            || (results.length === 1 ? results[0] : null));
        if (pick) {
            mapFloor = null;
            const isTeacher = pick.type === '老師' && mapData.teachers.some(t => t.name === tgt && t.building === pick.building);
            mapOnlyTeacher = isTeacher ? tgt : null;
            selectBuilding(pick.building, mapTargetFloor(pick, tgt), { focus: isTeacher });
            return;
        }
        // 地圖自己的搜尋框：點某位老師也是只顯示那位老師
        renderMap(`<div class="text-xs font-bold text-slate-600">搜尋「${esc(q)}」</div>` + results.map(r => {
            const tName = r.type === '老師' ? r.name.replace(/\s*老師$/, '') : '';
            const focus = tName && mapData.teachers.some(t => t.name === tName && t.building === r.building);
            return `
            <button type="button" onclick="mapFloor = null; ${focus ? `mapOnlyTeacher = ${JSON.stringify(tName).replace(/"/g, '&quot;')}; mapMark = { ...(mapMark || {}), target: mapOnlyTeacher }; ` : ''}selectBuilding('${esc(r.building)}', ${focus ? `mapTargetFloor(${JSON.stringify(r).replace(/"/g, '&quot;')}, mapOnlyTeacher)` : (floorFromText(r.where) ?? 'null')}${focus ? ', { focus: true }' : ''})" class="w-full text-left rounded border border-slate-200 px-3 py-2 hover:border-ukn-400">
                <div class="text-sm font-semibold text-slate-900">${mapMarkHtml(r.name)} <span class="text-[10px] text-slate-500 border border-slate-200 rounded px-1">${esc(r.type)}</span></div>
                <div class="text-xs text-slate-600">📍 ${esc(r.where)}</div></button>`;
        }).join(''));
    } catch (e) { toast(e.message, 'error'); }
}

// 其他頁面「在地圖上看」：傳入辦公室位置文字，例如「第一教學大樓 C6100 企管科教師研究室」「行政大樓 2 樓 教務處」
// 12/27：直接定位，不再退回搜尋 —— ① 老師卡片帶老師名字：用地圖的老師資料 (哪棟、幾樓) ② 建築名稱或別名
// ③ 房號字首 (C、E、A…) 對到建築代碼，房號第一個數字當樓層。對到就 selectBuilding 到那一層並標出那間；真的找不到才搜尋，並提示
const MAP_BUILDING_ALIASES = [['第一教學大樓', 'C'], ['一教', 'C'], ['第二教學大樓', 'E'], ['二教', 'E'], ['行政大樓', 'A'],
    ['克明樓', 'D'], ['圖書館', 'D'], ['慈暉樓', 'CIH'], ['慈暉', 'CIH'], ['野聲館', 'SAC'], ['體育館', 'SAC']];
function mapLocate(locationText, teacher) {
    const text = String(locationText || '');
    const has = code => mapData.buildings.some(b => b.code === code);
    const room = /(?:^|[^A-Za-z0-9])([A-Z])(\d)(\d*)(?:-\d+)?(?![A-Za-z0-9])/.exec(text);  // C504、C6100、A506-1、E1
    const roomCode = room ? room[0].replace(/^[^A-Z]/, '') : '';
    const t = teacher && mapData.teachers.find(x => x.name === teacher && has(x.building));
    if (t) {
        const f = t.floor === null || t.floor === undefined || t.floor === '' ? UNKNOWN_FLOOR : Number(t.floor);
        return { code: t.building, floor: f, target: t.name, teacher: t.name, roomCode, how: 'teacher' };
    }
    const byName = mapData.buildings.find(b => text.includes(b.name))
        || mapData.buildings.find(b => b.name.includes('（') && text.includes(b.name.split('（')[0]));
    const alias = MAP_BUILDING_ALIASES.find(([w, c]) => text.includes(w) && has(c));
    const code = byName?.code || alias?.[1] || (room && has(room[1]) ? room[1] : null);
    if (!code) return null;
    let floor = floorFromText(text);
    if ((floor === null || floor === undefined) && room && room[1] === code) floor = Number(room[2]);
    // 標哪一間：房號 (教室、其他空間的代碼) → 處室名稱 → 老師
    // 處室名稱跟位置文字常差一點 (「教務處 (課程與教學組)」↔「教務處課程與教學組 (課務組)」)：去掉空白、括號再比；同一層只對到一個才標
    const norm = v => String(v || '').replace(/[\s()（）]/g, '');
    const rest = norm(text.replace(byName?.name || alias?.[0] || '', '').replace(/(?:B?\d+|[一二三四五六七八九])\s*(?:樓|F)/gi, '').replace(roomCode, ''));
    const sameFloor = o => floor === null || floor === undefined || (o.floor ?? floorFromText(o.location)) === floor;
    const offices = rest.length >= 2 ? mapData.offices.filter(o => o.building === code && sameFloor(o) && (norm(o.name).startsWith(rest) || rest.startsWith(norm(o.name)))) : [];
    const office = mapData.offices.find(o => o.building === code && text.includes(o.name)) || (offices.length === 1 ? offices[0] : null);
    // 房號在教室或其他空間的代碼裡 → 標那一格；只寫在處室位置裡 (「行政大樓 6 樓 A605」) → 標那個處室
    const codeIn = v => String(v || '').split('/').includes(roomCode);
    const roomListed = roomCode && room[1] === code && (mapData.rooms.some(r => r.building === code && codeIn(r.room_id))
        || (mapData.spaces || []).some(x => x.building === code && codeIn(x.code)));
    const officeByCode = roomCode && mapData.offices.find(o => o.building === code && new RegExp(`(^|[^A-Za-z0-9])${roomCode}(?![0-9])`).test(o.location || ''));
    const target = roomListed ? roomCode : officeByCode ? officeByCode.name : office ? office.name : (roomCode && room[1] === code ? roomCode : null);
    return { code, floor: floor ?? null, target, roomCode, how: byName || alias ? 'name' : 'room' };
}
async function showOnMap(locationText, opts = {}) {
    closeModal();
    switchTab('tab-map');
    if (!mapData) await loadMap();
    if (!mapData) return;
    const text = String(locationText || '').trim();
    const hit = mapLocate(text, opts.teacher);
    document.getElementById('mapSearch').value = opts.teacher || text;
    if (hit) {
        mapFloor = null;
        mapMark = { term: '', target: hit.target };
        mapOnlyTeacher = hit.teacher || null;
        selectBuilding(hit.code, hit.floor, { keep: true, focus: !!hit.teacher });
        const b = mapData.buildings.find(x => x.code === hit.code);
        const where = hit.floor === UNKNOWN_FLOOR ? '樓層待確認' : hit.floor === null ? '' : floorLabel(hit.floor);
        const note = `<div data-map-located class="rounded border border-emerald-300 bg-emerald-50 px-3 py-2 text-sm text-emerald-900 break-words">📍 已定位：${esc(b?.name || hit.code)}${where ? ` ${esc(where)}` : ''}${hit.teacher ? ` · ${esc(hit.teacher)} 老師` : ''}${text ? `<span class="block text-xs text-emerald-800">${esc(text)}</span>` : ''}${hit.floor === UNKNOWN_FLOOR ? '<span class="block text-xs text-amber-800">這個位置的樓層還在核對，先列在「樓層待確認」。</span>' : ''}</div>`;
        document.getElementById('mapInfo')?.insertAdjacentHTML('afterbegin', note);
        scrollToMapTop();
        return;
    }
    await findOnMap(opts.teacher || text);
    document.getElementById('mapInfo')?.insertAdjacentHTML('afterbegin',
        `<div data-map-notfound role="status" class="rounded border border-amber-300 bg-amber-50 px-3 py-2 text-sm text-amber-900 break-words">找不到這間辦公室的位置${text ? `（${esc(text)}）` : ''}，下面是用文字搜尋的結果。</div>`);
    scrollToMapTop();
}

// 12/28：從下方老師卡片按「在地圖上看」要滑回上面的地圖 (扣掉固定在上方的選單列高度)
function scrollToMapTop() {
    const map = document.getElementById('mapBody');
    if (!map) return;
    requestAnimationFrame(() => {
        const bar = [...document.querySelectorAll('header, nav')].find(el => ['sticky', 'fixed'].includes(getComputedStyle(el).position) && el.getBoundingClientRect().top <= 0 + 1);
        const offset = (bar ? bar.getBoundingClientRect().bottom : 0) + 12;
        window.scrollTo({ top: Math.max(0, map.getBoundingClientRect().top + window.scrollY - offset), behavior: 'smooth' });
    });
}

const TEACHER_TONE = { '上課中': 'red', '可以找老師': 'green', '沒有課': 'blue', '非上班時間': 'gray' };

function teacherAvatar(t) {
    return t.photo_url
        ? `<img src="${esc(t.photo_url)}" alt="${esc(t.name)} 老師的照片" loading="lazy" class="w-14 h-14 rounded-full object-cover border border-slate-200 shrink-0">`
        : `<div class="w-14 h-14 rounded-full bg-ukn-50 border border-ukn-100 text-ukn-800 font-bold text-lg flex items-center justify-center shrink-0" aria-hidden="true">${esc(t.name.slice(0, 1))}</div>`;
}

// 【功能：老師辦公室與目前狀態（整合教師專長查詢）】同時載入 /api/campus/teachers（課表、即時狀態、服務單位、可找時間）與 /api/faculty（專長、領域、可指導專題）
async function loadTeachers() {
    const body = document.getElementById('teachersBody');
    if (!body) return;
    try {
        window._teachers = await api('/api/campus/teachers');
    } catch (e) {
        if (!window._teachers) window._teachers = null;
    }
    if (typeof loadFaculty === 'function') {
        await loadFaculty();
    } else if (!window._teachers) {
        body.innerHTML = '<div class="text-sm text-rose-700">老師資料載入失敗，請稍後再試。</div>';
    }
}

function showTeacherTimetable(name) {
    const t = window._teachers?.data?.find(x => x.name === name);
    if (!t) { toast('尚無該老師的課表資料', 'error'); return; }
    const periods = window._teachers.periods;
    // 格子只畫第 1-9 節；夜間第 10 節以後的課在下面另外列 (splitTeacherTimetable，campus-shell.js)
    const { grid, night, days } = splitTeacherTimetable(t.timetable);
    const rows = Object.keys(periods).map(Number);
    const cell = (wd, p) => {
        const c = grid.find(s => s.weekday === wd && s.period_start <= p && s.period_end >= p);
        const oh = periods[p] && t.office_hours.find(o => o.weekday === wd && o.start <= periods[p][0] && o.end >= periods[p][1]);
        return c ? `<td class="border border-slate-100 bg-ukn-100 text-ukn-900 text-[10px] leading-tight p-0.5"><div class="font-semibold">${esc(c.course_name)}</div>${c.class_name ? `<div class="text-ukn-700">${esc(c.class_name)}</div>` : ''}<div class="text-slate-500">${esc(c.classroom)}</div></td>`
            : oh ? '<td class="border border-slate-100 bg-emerald-50 text-emerald-700 text-[10px]">可找</td>' : '<td class="border border-slate-100"></td>';
    };
    openModal(`${t.name} 老師的課表`, `
        <div class="overflow-x-auto"><table class="w-full min-w-[420px] table-fixed text-center text-xs border-collapse">
            <thead><tr class="text-slate-500"><th></th>${days.map(d => `<th class="py-1">週${WEEKDAY_TEXT[d]}</th>`).join('')}</tr></thead>
            <tbody>${rows.map(p => `<tr><td class="text-[10px] text-slate-400 w-12">${p}<div>${periods[p] ? periods[p][0] : ''}</div></td>${days.map(d => cell(d, p)).join('')}</tr>`).join('')}</tbody>
        </table></div>
        ${nightClassesHtml(night)}
        <p class="text-xs text-slate-500">藍色是上課時段（顯示課程、授課班級與教室），綠色是可以找老師的時間，空白代表沒有排課（可能在${t.office ? `辦公室 ${esc(t.office)}` : '辦公室'}）。</p>`);
}

// =====================================================================
// 天氣與交通
// =====================================================================

async function loadWeatherDetail() {
    const body = document.getElementById('weatherBody');
    try {
        const w = weatherCache || (await api('/api/campus/weather')).data;
        const c = w.current;
        body.innerHTML = `
            <div class="grid grid-cols-1 lg:grid-cols-3 gap-4">
                <div class="rounded bg-gradient-to-br from-ukn-800 to-ukn-600 text-white p-5 space-y-2">
                    <div class="text-xs opacity-80">${esc(w.location)} · ${esc(w.updated_at.slice(5).replace('-', '/'))}</div>
                    <div class="flex items-center gap-3"><span class="text-6xl">${c.icon}</span><div><div class="text-5xl font-bold">${Math.round(c.temp)}°</div><div>${esc(c.text)}</div></div></div>
                    <div class="text-xs opacity-90 grid grid-cols-3 gap-1"><span>體感 ${Math.round(c.feels_like)}°</span><span>濕度 ${c.humidity}%</span><span>風速 ${Math.round(c.wind)} km/h</span></div>
                    <div class="text-xs bg-white/15 rounded px-2 py-1.5">💡 ${esc(w.advice)}</div>
                </div>
                <div class="lg:col-span-2 space-y-4">
                    <div><div class="text-xs font-bold text-slate-600 mb-2">接下來 12 小時</div>
                        <div class="grid grid-cols-6 gap-2">${w.hourly.map(h => `<div class="rounded border border-slate-200 text-center py-2"><div class="text-[11px] text-slate-500">${esc(h.time)}</div><div class="text-xl">${h.icon}</div><div class="text-sm font-bold">${Math.round(h.temp)}°</div><div class="text-[10px] text-ukn-700">☔ ${h.rain_prob ?? '-'}%</div></div>`).join('')}</div></div>
                    <div><div class="text-xs font-bold text-slate-600 mb-2">未來 3 天</div>
                        <div class="grid grid-cols-3 gap-2">${w.daily.map((d, i) => `<div class="rounded border border-slate-200 p-3 text-center"><div class="text-xs text-slate-500">${i === 0 ? '今天' : i === 1 ? '明天' : mmdd(d.date)}</div><div class="text-2xl">${d.icon}</div><div class="text-xs">${esc(d.text)}</div><div class="text-sm font-bold">${Math.round(d.min)}–${Math.round(d.max)}°</div><div class="text-[11px] text-ukn-700">降雨 ${d.rain_prob ?? '-'}%</div></div>`).join('')}</div></div>
                </div>
            </div>
            ${w.cwa ? `<div class="mt-4 text-xs text-slate-600"><div class="font-bold mb-1">中央氣象署 臺北市 36 小時預報</div>${w.cwa.periods.map(p => `<div>${esc(p.start.slice(5, 16))}–${esc(p.end.slice(11, 16))}：${esc(p.text)}，${p.min}–${p.max}°C，降雨 ${p.rain_prob}%，${esc(p.comfort)}</div>`).join('')}</div>` : ''}
            <p class="text-[11px] text-slate-400 mt-3">資料來源：${esc(w.source)}${w.cwa ? '、中央氣象署' : ''}</p>`;
    } catch (e) { body.innerHTML = `<div class="text-sm text-rose-700">${esc(e.message)}</div>`; }
}

async function loadTransport() {
    const body = document.getElementById('transportBody');
    try {
        const r = await api('/api/campus/transport');
        body.innerHTML = `
            <div class="text-sm text-slate-700">📍 ${esc(r.address)}</div>
            <div class="grid grid-cols-1 sm:grid-cols-2 gap-2 mt-3">${r.links.map(l => `<a href="${esc(l.url)}" target="_blank" rel="noopener noreferrer" class="rounded border border-slate-200 px-3 py-2.5 text-sm hover:border-ukn-400 hover:bg-ukn-50 flex justify-between"><span>${esc(l.title)}</span><span class="text-ukn-600">↗</span></a>`).join('')}</div>
            <div class="mt-4">${r.bus ? `
                <div class="text-xs font-bold text-slate-600 mb-2">學校附近公車站即時到站</div>
                <div class="grid grid-cols-1 md:grid-cols-2 gap-3">${r.bus.map(s => `
                    <div class="rounded border border-slate-200 p-3"><div class="font-semibold text-sm">🚏 ${esc(s.stop)}</div>
                        <ul class="mt-1 space-y-0.5 text-xs">${s.arrivals.length ? s.arrivals.map(a => `<li class="flex justify-between"><span>${esc(a.route)}</span><span class="${a.minutes != null && a.minutes <= 3 ? 'text-rose-700 font-bold' : 'text-slate-600'}">${a.minutes != null ? (a.minutes <= 1 ? '即將進站' : `${a.minutes} 分`) : esc(a.status || '—')}</span></li>`).join('') : `<li class="text-slate-500">行經：${s.routes.map(esc).join('、')}</li>`}</ul></div>`).join('')}</div>`
                : `<div class="text-xs text-slate-500 bg-slate-50 border border-slate-200 rounded px-3 py-2">${r.bus_configured ? `公車即時資訊暫時無法取得${r.bus_error ? `（${esc(r.bus_error)}）` : ''}。` : '尚未設定交通部 TDX 帳號，暫時只提供路線查詢連結。管理員申請 TDX 帳號後，設定環境變數 TDX_CLIENT_ID / TDX_CLIENT_SECRET 即可顯示學校附近公車站的即時到站時間。'}</div>`}</div>`;
    } catch (e) { body.innerHTML = `<div class="text-sm text-rose-700">${esc(e.message)}</div>`; }
}

// =====================================================================
// 班級通知
// =====================================================================

let noticeClasses = [];

function noticeListHtml(inbox, readonly) {
    return `
        <h3 class="font-bold text-slate-900">${readonly ? '子女收到的通知' : '收到的通知'} ${inbox.unread_count ? `<span class="text-xs text-accent-500">(${inbox.unread_count} 則未讀)</span>` : ''}</h3>
        ${inbox.data.length ? inbox.data.map(n => `
            <details id="notice-item-${Number(n.id)}" class="rounded border ${PRIORITY_STYLE[n.priority]?.bar || ''} ${n.is_read ? 'border-slate-200' : 'border-accent-500/50 bg-accent-50/40'}" ${readonly ? '' : `ontoggle="if(this.open) readNotice(${n.id}, this)"`}>
                <summary class="cursor-pointer list-none px-4 py-3">
                    <div class="flex items-center gap-2 flex-wrap">${n.is_read ? '' : '<span data-dot class="w-2 h-2 rounded-full bg-accent-500"></span>'}
                        ${priorityBadge(n.priority)}
                        <span class="font-semibold text-slate-900">${esc(n.title)}</span></div>
                    <div class="text-[11px] text-slate-500 mt-0.5">${noticeTargetText(n)} · ${esc(n.sender)} · ${esc(n.created_at.slice(5, 16).replace('-', '/'))}${n.whole_class ? '' : ' · 個別通知'}${n.due_date ? ` · 期限 ${mmdd(n.due_date)}` : ''}</div>
                </summary>
                <div class="px-4 pb-4 text-sm text-slate-700 whitespace-pre-line">${esc(n.content)}</div>${noticeReplyHtml(n, readonly)}
            </details>`).join('') : '<div class="text-sm text-slate-500">目前沒有通知。</div>'}`;
}

async function loadNotices() {
    const body = document.getElementById('noticesBody');
    loadClassMeetings();
    if (!isLoggedIn()) { body.innerHTML = loginPrompt('登入後即可收到或發送班級通知。'); return; }
    if (isStaff()) return loadNoticesTeacher();
    if (currentUser.role === '家長') {
        try {
            const [inbox, msgs, changes] = await Promise.all([api('/api/campus/notices/inbox'), api('/api/campus/advisor-messages'),
                api('/api/campus/course-changes').catch(() => ({ data: [] }))]);
            body.innerHTML = `
                <div class="grid grid-cols-1 lg:grid-cols-2 gap-6">
                    <div class="space-y-2">${courseChangesHtml(changes.data, false)}${noticeListHtml(inbox, true)}
                        <p class="text-xs text-slate-400 pt-2">僅能查看，標記已讀與加入／退出班級請由學生本人操作。</p></div>
                    <div class="space-y-3">
                        <h3 class="font-bold text-slate-900">留言給導師</h3>
                        <form onsubmit="sendAdvisorMessage(event)" class="rounded border border-slate-200 bg-slate-50 p-4 space-y-2 text-sm">
                            <input name="subject" required maxlength="60" placeholder="主旨" class="w-full border border-slate-300 rounded px-3 py-2">
                            <textarea name="content" required rows="3" maxlength="1000" placeholder="想跟導師說的事" class="w-full border border-slate-300 rounded px-3 py-2"></textarea>
                            <div class="text-right"><button class="bg-ukn-800 hover:bg-ukn-900 text-white font-bold rounded px-5 py-2">送出</button></div>
                        </form>
                        <h3 class="font-bold text-slate-900">留言紀錄</h3>
                        ${msgs.data.length ? msgs.data.map(m => `
                            <div class="rounded border border-slate-200 px-4 py-3 space-y-1.5">
                                <div class="flex flex-wrap items-center justify-between gap-2">
                                    <span class="font-semibold text-slate-900">${esc(m.subject)}</span>
                                    ${statusBadge(m.status, m.status === '待回覆' ? 'amber' : 'green')}
                                </div>
                                <p class="text-sm text-slate-700 whitespace-pre-line">${esc(m.content)}</p>
                                ${m.reply ? `<div class="text-sm bg-ukn-50 border border-ukn-200 rounded px-3 py-2"><span class="text-xs font-bold text-ukn-700">導師回覆：</span>${esc(m.reply)}</div>` : ''}
                            </div>`).join('') : '<div class="text-sm text-slate-500">還沒有留言紀錄。</div>'}
                    </div>
                </div>`;
        } catch (e) { body.innerHTML = `<div class="text-sm text-rose-700">${esc(e.message)}</div>`; }
        return;
    }
    if (currentUser.role !== '學生') { body.innerHTML = '<div class="text-sm text-slate-500">班級通知提供學生與老師使用。</div>'; return; }
    try {
        const [cls, inbox, changes] = await Promise.all([api('/api/campus/classes'), api('/api/campus/notices/inbox'),
            api('/api/campus/course-changes').catch(() => ({ data: [] }))]);
        noticeClasses = cls.data;
        const joined = noticeClasses.filter(c => c.joined), others = noticeClasses.filter(c => !c.joined);
        body.innerHTML = `
            <div class="grid grid-cols-1 lg:grid-cols-3 gap-6">
                <div class="lg:col-span-2 space-y-2">${courseChangesHtml(changes.data, true)}${noticeListHtml(inbox, false)}</div>
                <div class="space-y-4">
                    <div class="rounded border border-slate-200 p-4 space-y-2">
                        <h3 class="font-bold text-slate-900 text-sm">我加入的班級</h3>
                        ${joined.length ? joined.map(c => `<div class="flex items-center justify-between text-sm"><span>${esc(c.class_name)} <span class="text-[11px] text-slate-500">${c.member_count} 人</span></span>
                            ${c.is_own_class ? '<span class="text-[11px] text-slate-400">我的班級</span>' : `<button type="button" onclick="leaveClass('${esc(c.class_name)}')" class="text-[11px] text-slate-500 hover:text-rose-700">退出</button>`}</div>`).join('') : '<div class="text-xs text-slate-500">尚未加入任何班級</div>'}
                    </div>
                    <form onsubmit="joinClass(event)" class="rounded border border-slate-200 bg-slate-50 p-4 space-y-2 text-sm">
                        <h3 class="font-bold text-slate-900 text-sm">用密碼加入班級</h3>
                        <select name="class_name" class="w-full border border-slate-300 rounded px-3 py-2 bg-white">${others.map(c => `<option>${esc(c.class_name)}</option>`).join('')}</select>
                        <input name="password" type="password" required placeholder="老師給的班級密碼" class="w-full border border-slate-300 rounded px-3 py-2">
                        <button class="w-full bg-ukn-800 hover:bg-ukn-900 text-white font-bold rounded py-2" ${others.length ? '' : 'disabled'}>加入</button>
                    </form>
                </div>
            </div>`;
    } catch (e) { body.innerHTML = `<div class="text-sm text-rose-700">${esc(e.message)}</div>`; }
}

// ---------- 臨時停課／調課：原時段 → 補課 / 調課後時段，一鍵加入行事曆 ----------

function courseChangeWhen(day, periods, room) {
    const wd = '日一二三四五六'[new Date(`${day}T00:00`).getDay()];
    return `${mmdd(day)}（${wd}）第 ${esc(periods)} 節${room ? ` ${esc(room)}` : ''}`;
}

// 【功能：停調課通知】班級通知頁上方的停調課卡片；學生可一鍵加入行事曆，家長只能看
function courseChangesHtml(items, canAdd) {
    if (!items || !items.length) return '';
    const upcoming = items.filter(c => !c.is_past), past = items.filter(c => c.is_past);
    const card = c => `
        <article class="rounded border ${c.is_past ? 'border-slate-200 opacity-70' : 'border-rose-200 bg-rose-50/40'} px-4 py-3 space-y-1.5">
            <div class="flex flex-wrap items-center gap-2">
                <span class="inline-block text-[11px] font-bold rounded px-1.5 py-0.5 ${c.kind === '停課' ? 'bg-rose-600' : 'bg-amber-500'} text-white">${c.kind === '停課' ? '🚫 停課' : '🔁 調課'}</span>
                <span class="font-semibold text-slate-900">${esc(c.course_name)}</span>
                <span class="text-[11px] text-slate-500">${esc(c.class_name)}${c.teacher ? ` · ${esc(c.teacher)}` : ''}</span>
            </div>
            <div class="text-sm text-slate-700 grid grid-cols-[auto,1fr] gap-x-2 gap-y-0.5">
                <span class="text-slate-500">原本</span><span class="${c.is_past ? '' : 'line-through decoration-rose-400'}">${courseChangeWhen(c.orig_date, c.orig_periods, c.orig_room)}</span>
                ${c.new_date ? `<span class="text-slate-500">${c.kind === '停課' ? '補課' : '改到'}</span><span class="font-semibold text-slate-900">${courseChangeWhen(c.new_date, c.new_periods, c.new_room)}</span>`
                    : '<span class="text-slate-500">補課</span><span class="text-slate-500">暫無補課，老師另行通知</span>'}
            </div>
            ${c.reason ? `<p class="text-xs text-slate-600">原因：${esc(c.reason)}</p>` : ''}
            <div class="flex flex-wrap items-center justify-between gap-2 pt-1">
                <span class="text-[11px] text-slate-400">${esc(c.created_by)} · ${esc(c.created_at.slice(5, 16).replace('-', '/'))} 發布</span>
                ${!canAdd || c.is_past ? '' : c.in_calendar ? '<span class="text-xs text-emerald-700 font-semibold">✅ 已在我的行事曆</span>'
                    : `<button type="button" onclick="addCourseChangeToCalendar(${c.id}, this)" class="bg-ukn-800 hover:bg-ukn-900 text-white text-xs font-bold rounded px-3 py-1.5">📅 加入我的行事曆</button>`}
            </div>
        </article>`;
    return `
        <section class="space-y-2 mb-4">
            <h3 class="font-bold text-slate-900 text-sm">臨時停課／調課${upcoming.length ? `<span class="ml-1 text-rose-700">（${upcoming.length}）</span>` : ''}</h3>
            ${upcoming.map(card).join('') || '<div class="text-xs text-slate-500">近期沒有停課或調課。</div>'}
            ${past.length ? `<details><summary class="text-xs text-slate-500 cursor-pointer">已過的停調課（${past.length}）</summary><div class="space-y-2 mt-2">${past.map(card).join('')}</div></details>` : ''}
        </section>`;
}

// 老師／教職員／管理員發布停課或調課，同時送出一則緊急班級通知
function courseChangeComposeHtml() {
    if (!courseChangeClasses.length) return '<div class="rounded border border-slate-200 bg-slate-50 p-4 text-sm text-slate-500">課表上沒有您任教或帶班的班級，無法發布停調課。</div>';
    return `
        <form onsubmit="createCourseChange(event)" class="rounded border border-slate-200 bg-slate-50 p-4 space-y-3 text-sm">
            <div class="grid grid-cols-1 sm:grid-cols-2 gap-2">
                <select name="kind" required class="border border-slate-300 rounded px-3 py-2 bg-white">
                    <option value="">停課或調課？</option>
                    <option value="停課">🚫 停課</option>
                    <option value="調課">🔁 調課</option>
                </select>
                <select name="class_name" required class="border border-slate-300 rounded px-3 py-2 bg-white">
                    ${courseChangeClasses.map(c => `<option value="${esc(c)}">${esc(c)}</option>`).join('')}
                </select>
            </div>
            <input name="course_name" required maxlength="100" placeholder="課程名稱" class="w-full border border-slate-300 rounded px-3 py-2">
            <div class="grid grid-cols-1 sm:grid-cols-3 gap-2">
                <div class="sm:col-span-3 text-xs font-semibold text-slate-600">原本上課時段</div>
                <input type="date" name="orig_date" required class="border border-slate-300 rounded px-3 py-2">
                <input name="orig_periods" required placeholder="節次，例如 3 或 3-4" class="border border-slate-300 rounded px-3 py-2">
                <input name="orig_room" placeholder="教室（選填）" class="border border-slate-300 rounded px-3 py-2">
            </div>
            <div class="grid grid-cols-1 sm:grid-cols-3 gap-2">
                <div class="sm:col-span-3 text-xs font-semibold text-slate-600">調課／補課時段（停課沒有補課可留空）</div>
                <input type="date" name="new_date" class="border border-slate-300 rounded px-3 py-2">
                <input name="new_periods" placeholder="節次，例如 3 或 3-4" class="border border-slate-300 rounded px-3 py-2">
                <input name="new_room" placeholder="教室（選填）" class="border border-slate-300 rounded px-3 py-2">
            </div>
            <input name="reason" maxlength="200" placeholder="原因（選填，例如研習、天候）" class="w-full border border-slate-300 rounded px-3 py-2">
            <p class="text-[11px] text-slate-500">送出後會立即以「緊急」優先級通知該班全部學生，並顯示在學生「班級通知」頁的停課／調課卡片。</p>
            <div class="text-right"><button class="bg-ukn-800 hover:bg-ukn-900 text-white font-bold rounded px-5 py-2">發布</button></div>
        </form>`;
}

async function createCourseChange(event) {
    event.preventDefault();
    try {
        const r = await api('/api/campus/course-changes', { json: Object.fromEntries(new FormData(event.target)) });
        toast(r.message);
        event.target.reset();
    } catch (e) { toast(e.message, 'error'); }
}

async function addCourseChangeToCalendar(id, btn) {
    btn.disabled = true;
    try {
        const r = await api(`/api/campus/course-changes/${id}/calendar`, { json: {} });
        toast(r.message);
        btn.outerHTML = '<span class="text-xs text-emerald-700 font-semibold">✅ 已在我的行事曆</span>';
        if (typeof refreshCalendar === 'function') refreshCalendar();
    } catch (e) {
        btn.disabled = false;
        toast(e.message, e.status === 409 ? 'info' : 'error');
    }
}

async function sendAdvisorMessage(event) {
    event.preventDefault();
    try {
        const r = await api('/api/campus/advisor-messages', { json: Object.fromEntries(new FormData(event.target)) });
        toast(r.message);
        loadNotices();
    } catch (e) { toast(e.message, 'error'); }
}

async function readNotice(id, el) {
    if (!el.querySelector('[data-dot]')) return;
    el.querySelector('[data-dot]').remove();
    el.classList.remove('border-accent-500/50', 'bg-accent-50/40');
    el.classList.add('border-slate-200');
    try { await api(`/api/campus/notices/${id}/read`, { method: 'POST' }); pollNotices(false); } catch (e) { /* 下次開啟再標記 */ }
}

async function joinClass(event) {
    event.preventDefault();
    try { const r = await api('/api/campus/classes/join', { json: Object.fromEntries(new FormData(event.target)) }); toast(r.message); loadNotices(); }
    catch (e) { toast(e.message, 'error'); }
}

async function leaveClass(name) {
    if (!confirm(`確定退出「${name}」？之後不會再收到這個班級的通知。`)) return;
    try { await api('/api/campus/classes/leave', { json: { class_name: name } }); loadNotices(); } catch (e) { toast(e.message, 'error'); }
}

// 通知等級：一般 (灰)、重要 (橘)、緊急 (紅)
const PRIORITY_STYLE = {
    '一般': { hint: '一般提醒，例如帶課本、繳回條', on: 'bg-slate-600 border-slate-600 text-white', off: 'border-slate-300 text-slate-700 hover:bg-slate-100', bar: '' },
    '重要': { hint: '有期限要處理，例如繳交資料、報名', on: 'bg-amber-500 border-amber-500 text-white', off: 'border-amber-300 text-amber-800 hover:bg-amber-50', bar: 'border-l-4 !border-l-amber-500' },
    '緊急': { hint: '要馬上知道，例如停課、教室臨時異動', on: 'bg-rose-600 border-rose-600 text-white', off: 'border-rose-300 text-rose-700 hover:bg-rose-50', bar: 'border-l-4 !border-l-rose-600' },
};

function priorityBadge(priority) {
    if (priority === '緊急') return '<span class="inline-block text-[11px] font-bold rounded px-1.5 py-0.5 bg-rose-600 text-white whitespace-nowrap">🚨 緊急</span>';
    if (priority === '重要') return '<span class="inline-block text-[11px] font-bold rounded px-1.5 py-0.5 bg-amber-500 text-white whitespace-nowrap">⚠️ 重要</span>';
    return '';
}

function priorityPickerHtml() {
    return `<div class="space-y-1">
        <div class="flex flex-wrap items-center gap-2"><span class="text-xs font-semibold text-slate-600">通知等級</span>
            ${Object.keys(PRIORITY_STYLE).map(p => `
                <label class="cursor-pointer"><input type="radio" name="priority" value="${p}" class="sr-only" ${p === '一般' ? 'checked' : ''} onchange="pickPriority(this)">
                    <span data-priority="${p}" class="inline-block border rounded-full px-3 py-1 text-xs font-bold ${p === '一般' ? PRIORITY_STYLE[p].on : PRIORITY_STYLE[p].off}">${p === '緊急' ? '🚨 ' : p === '重要' ? '⚠️ ' : ''}${p}</span></label>`).join('')}
        </div>
        <p data-priority-hint class="text-[11px] text-slate-500">${PRIORITY_STYLE['一般'].hint}</p>
    </div>`;
}

function pickPriority(input) {
    const form = input.form;
    form.querySelectorAll('[data-priority]').forEach(el => {
        const st = PRIORITY_STYLE[el.dataset.priority];
        el.className = `inline-block border rounded-full px-3 py-1 text-xs font-bold ${el.dataset.priority === input.value ? st.on : st.off}`;
    });
    form.querySelector('[data-priority-hint]').textContent = PRIORITY_STYLE[input.value].hint;
}

// 通知對象說明：班級通知顯示班級；廣播顯示「課程廣播：資料庫系統概論（資管五忠）」
function noticeTargetText(n) {
    const type = n.target_type || '班級';
    const label = esc(n.target_label || n.class_name || '');
    return type === '班級' ? label : `<span class="text-ukn-800 font-semibold">${type === '全校' ? '全校廣播' : `${type}廣播：${label}`}</span>`;
}

let noticeSelectedClass = null;
let noticeMode = 'class';      // 'class' = 班級通知；'broadcast' = 課程／科系／年級／全校廣播；'course-change' = 發布停課／調課
let broadcastTargets = null;
let courseChangeClasses = [];
async function loadNoticesTeacher() {
    const body = document.getElementById('noticesBody');
    try {
        const [cls, sent, targets, advisorMsgs, changeClasses] = await Promise.all([api('/api/campus/classes'), api('/api/campus/notices/sent'), api('/api/campus/broadcast/targets'), api('/api/campus/advisor-messages'), api('/api/campus/course-changes/classes')]);
        noticeClasses = cls.data;
        broadcastTargets = targets.data;
        courseChangeClasses = changeClasses.data;
        noticeSelectedClass = noticeSelectedClass || (noticeClasses.find(c => c.is_advised) || noticeClasses[0])?.class_name;
        body.innerHTML = `
            <div class="grid grid-cols-1 lg:grid-cols-4 gap-6">
                <div class="space-y-2">
                    <h3 class="font-bold text-slate-900 text-sm">選擇班級</h3>
                    ${noticeClasses.map(c => `<button type="button" onclick="noticeSelectedClass='${esc(c.class_name)}'; loadNoticesTeacher()" class="w-full text-left rounded border px-3 py-2 text-sm ${c.class_name === noticeSelectedClass ? 'border-ukn-700 bg-ukn-50 font-bold text-ukn-900' : 'border-slate-200 hover:border-ukn-300'}">
                        ${esc(c.class_name)}${c.is_advised ? ' <span class="text-[10px] text-accent-500">導師班</span>' : ''}<span class="block text-[11px] font-normal text-slate-500">${c.members.length} 位學生</span></button>`).join('')}
                    <details class="rounded border border-dashed border-slate-300 p-3 text-sm"><summary class="cursor-pointer text-xs font-semibold text-slate-600">＋ 建立班級 / 重設密碼</summary>
                        <form onsubmit="createClass(event)" class="space-y-2 mt-2">
                            <input name="class_name" placeholder="班級名稱" class="w-full border border-slate-300 rounded px-2 py-1.5">
                            <input name="password" placeholder="加入密碼 (至少 4 碼)" class="w-full border border-slate-300 rounded px-2 py-1.5">
                            <div class="flex gap-2"><button class="flex-1 bg-ukn-800 text-white rounded py-1.5 text-xs font-bold">建立新班級</button>
                                <button type="button" onclick="resetClassPassword(this.form)" class="flex-1 border border-slate-300 rounded py-1.5 text-xs">重設所選班級密碼</button></div>
                        </form></details>
                </div>
                <div class="lg:col-span-3 space-y-4">
                    <div class="inline-flex rounded border border-slate-300 overflow-hidden text-sm" role="tablist">
                        <button type="button" onclick="noticeMode='class'; loadNoticesTeacher()" class="px-4 py-1.5 ${noticeMode === 'class' ? 'bg-ukn-800 text-white font-bold' : 'bg-white text-slate-700 hover:bg-slate-50'}">發給班級</button>
                        <button type="button" onclick="noticeMode='broadcast'; loadNoticesTeacher()" class="px-4 py-1.5 border-l border-slate-300 ${noticeMode === 'broadcast' ? 'bg-ukn-800 text-white font-bold' : 'bg-white text-slate-700 hover:bg-slate-50'}">${broadcastTargets.school !== null ? '課程／全校廣播' : '課程廣播'}</button>
                        <button type="button" onclick="noticeMode='course-change'; loadNoticesTeacher()" class="px-4 py-1.5 border-l border-slate-300 ${noticeMode === 'course-change' ? 'bg-ukn-800 text-white font-bold' : 'bg-white text-slate-700 hover:bg-slate-50'}">停課／調課</button>
                    </div>
                    ${noticeMode === 'broadcast' ? broadcastComposeHtml() : noticeMode === 'course-change' ? courseChangeComposeHtml() : noticeComposeHtml()}
                    <div><h3 class="font-bold text-slate-900 mb-2">家長留言 ${advisorMsgs.data.filter(m => m.status === '待回覆').length ? `<span class="text-xs text-accent-500">(${advisorMsgs.data.filter(m => m.status === '待回覆').length} 則待回覆)</span>` : ''}</h3>
                        ${advisorMsgs.data.length ? `<div class="space-y-2">${advisorMsgs.data.map(m => `
                            <div class="rounded border ${m.status === '待回覆' ? 'border-accent-500/50 bg-accent-50/30' : 'border-slate-200'} px-4 py-3 space-y-1.5">
                                <div class="flex flex-wrap items-center justify-between gap-2">
                                    <span class="font-semibold text-slate-900">${esc(m.subject)}</span>
                                    ${statusBadge(m.status, m.status === '待回覆' ? 'amber' : 'green')}
                                </div>
                                <div class="text-[11px] text-slate-500">${esc(m.class_name)} · ${esc(m.student_name)}同學家長 ${esc(m.parent_name)} · ${esc(m.created_at.slice(5, 16).replace('-', '/'))}</div>
                                <p class="text-sm text-slate-700 whitespace-pre-line">${esc(m.content)}</p>
                                ${m.reply ? `<div class="text-sm bg-white border border-slate-200 rounded px-3 py-2"><span class="text-xs font-bold text-ukn-700">導師回覆：</span>${esc(m.reply)}</div>`
                                    : `<form onsubmit="replyAdvisorMessage(event, ${m.id})" class="flex gap-2"><input name="reply" required placeholder="回覆家長..." class="flex-1 border border-slate-300 rounded px-3 py-1.5 text-sm"><button class="bg-ukn-800 hover:bg-ukn-900 text-white text-xs font-bold rounded px-3">回覆</button></form>`}
                            </div>`).join('')}</div>` : '<div class="text-sm text-slate-500">目前沒有家長留言。</div>'}
                    </div>
                    <div><h3 class="font-bold text-slate-900 mb-2">已發送</h3>
                        ${sent.data.length ? `<div class="space-y-2">${sent.data.map(n => `
                            <details class="rounded border border-slate-200 px-4 py-3"><summary class="cursor-pointer list-none">
                                <div class="flex flex-wrap items-center justify-between gap-2"><span class="flex items-center gap-2">${priorityBadge(n.priority)}<span class="font-semibold text-slate-900">${esc(n.title)}</span></span>
                                    ${statusBadge(`已讀 ${n.read_count} / ${n.total}`, n.read_count === n.total ? 'green' : 'blue')}</div>
                                <div class="text-[11px] text-slate-500">${noticeTargetText(n)} · ${n.target_type !== '班級' ? `${n.total} 位學生` : (n.whole_class ? '整班' : '個別通知')} · 發送：<span class="font-semibold text-slate-700">${esc(n.sender || '—')}</span> · ${esc(n.created_at.slice(5, 16).replace('-', '/'))}</div></summary>
                                <p class="text-sm text-slate-700 mt-2 whitespace-pre-line">${esc(n.content)}</p>
                                ${sentReplyHtml(n)}
                                ${n.unread_names.length ? `<p class="text-xs text-amber-800 mt-2">尚未讀：${n.unread_names.map(esc).join('、')}</p>` : ''}
                            </details>`).join('')}</div>` : '<div class="text-sm text-slate-500">還沒有發送紀錄。</div>'}</div>
                </div>
            </div>`;
    } catch (e) { body.innerHTML = `<div class="text-sm text-rose-700">${esc(e.message)}</div>`; }
}

function noticeComposeHtml() {
    const c = noticeClasses.find(x => x.class_name === noticeSelectedClass);
    if (!c) return '<div class="text-sm text-slate-500">請先建立班級。</div>';
    return `
        <form onsubmit="sendNotice(event)" class="rounded border border-slate-200 bg-slate-50 p-4 space-y-3 text-sm">
            <div class="flex flex-wrap items-center gap-4">
                <span class="font-bold text-slate-900">通知 ${esc(c.class_name)}</span>
                <label class="flex items-center gap-1.5"><input type="radio" name="scope" value="all" checked onchange="document.getElementById('noticeMembers').classList.add('hidden')"> 整班 (${c.members.length} 人)</label>
                <label class="flex items-center gap-1.5"><input type="radio" name="scope" value="some" onchange="document.getElementById('noticeMembers').classList.remove('hidden')"> 只通知個別學生</label>
            </div>
            <div id="noticeMembers" class="hidden grid grid-cols-2 sm:grid-cols-4 gap-1.5 bg-white border border-slate-200 rounded p-3">
                ${c.members.map(m => `<label class="flex items-center gap-1.5 text-xs"><input type="checkbox" name="recipients" value="${esc(m.student_id)}"> ${esc(m.full_name)}</label>`).join('') || '<span class="text-xs text-slate-500">班上還沒有學生</span>'}
            </div>
            <div class="grid grid-cols-1 sm:grid-cols-4 gap-2">
                <input name="title" required maxlength="80" placeholder="通知標題" class="sm:col-span-3 border border-slate-300 rounded px-3 py-2">
                <input type="date" name="due_date" title="期限（選填）" class="border border-slate-300 rounded px-3 py-2">
            </div>
            <textarea name="content" required rows="3" maxlength="2000" placeholder="通知內容" class="w-full border border-slate-300 rounded px-3 py-2"></textarea>
            ${priorityPickerHtml()}
            <label class="flex items-center gap-2"><input type="checkbox" name="reply_required">需要學生回條（收到／會參加／無法參加／需要協助；期限同上方日期）</label>
            <div class="text-right"><button class="bg-ukn-800 hover:bg-ukn-900 text-white font-bold rounded px-5 py-2">發送通知</button></div>
        </form>`;
}

// 廣播：班導只有自己任教的課程；教職員 (行政人員) 另有科系、年級、全校
function broadcastComposeHtml() {
    const t = broadcastTargets || { courses: [], departments: [], grades: [], school: null };
    const opt = (type, value, text, count) => `<option value="${esc(type)}|${esc(value)}">${esc(text)} (${count} 人)</option>`;
    const groups = [];
    if (t.school !== null) groups.push(`<optgroup label="全校">${opt('全校', '', '全校學生', t.school)}</optgroup>`);
    if (t.departments.length) groups.push(`<optgroup label="科系">${t.departments.map(d => opt('科系', d.dept_id, d.dept_name, d.count)).join('')}</optgroup>`);
    if (t.grades.length) groups.push(`<optgroup label="年級">${t.grades.map(g => opt('年級', g.year, g.label, g.count)).join('')}</optgroup>`);
    if (t.courses.length) groups.push(`<optgroup label="課程">${t.courses.map(c => opt('課程', c.course_name, `${c.course_name}${c.classes.length ? `（${c.classes.join('、')}）` : ''}`, c.count)).join('')}</optgroup>`);
    if (!groups.length) return '<div class="rounded border border-slate-200 bg-slate-50 p-4 text-sm text-slate-500">課表上沒有您任教的課程，目前無法使用課程廣播；導師班請用「班級通知」。</div>';
    return `
        <form onsubmit="sendBroadcast(event)" class="rounded border border-slate-200 bg-slate-50 p-4 space-y-3 text-sm">
            <div class="flex flex-wrap items-center gap-3">
                <span class="font-bold text-slate-900">廣播給</span>
                <select name="target" class="flex-1 min-w-[12rem] border border-slate-300 rounded px-3 py-2 bg-white">${groups.join('')}</select>
            </div>
            <p class="text-[11px] text-slate-500">${t.school !== null ? '可廣播給任何課程、科系、年級或全校。' : '只列出課表上您任教的課程，修課學生都會收到。'}</p>
            <div class="grid grid-cols-1 sm:grid-cols-4 gap-2">
                <input name="title" required maxlength="80" placeholder="通知標題" class="sm:col-span-3 border border-slate-300 rounded px-3 py-2">
                <input type="date" name="due_date" title="期限（選填）" class="border border-slate-300 rounded px-3 py-2">
            </div>
            <textarea name="content" required rows="3" maxlength="2000" placeholder="通知內容" class="w-full border border-slate-300 rounded px-3 py-2"></textarea>
            ${priorityPickerHtml()}
            <label class="flex items-center gap-2"><input type="checkbox" name="reply_required">需要學生回條（收到／會參加／無法參加／需要協助；期限同上方日期）</label>
            <div class="text-right"><button class="bg-ukn-800 hover:bg-ukn-900 text-white font-bold rounded px-5 py-2">發送廣播</button></div>
        </form>`;
}

// ---------- 活動報名 (學生/家長/教職員自助報名與查看；報名者管理後台在 /admin/events) ----------

let eventsList = [];
let myEventsList = [];
let eventsOpenRegisterId = null; // 目前展開「我要報名」表單的活動 id
let eventsFeedbackOpenId = null; // 目前展開「活動回饋」表單的活動 id
let eventsCancelConfirm = null;  // {eventId, regId} 目前正在確認要不要取消

async function loadEvents() {
    // 活動列表不用登入就能看 (體驗營要讓還沒登記的訪客也看得到)；只有「我的報名」跟實際送出報名才需要身分
    const body = document.getElementById('eventsBody');
    const q = document.getElementById('eventsSearch').value.trim();
    const openOnly = document.getElementById('eventsOpenOnly').checked;
    const params = new URLSearchParams();
    if (q) params.set('q', q);
    if (openOnly) params.set('open_only', '1');
    document.getElementById('eventsCreateBtn').classList.toggle('hidden', !['管理員', '系統管理員', '教職員', '行政人員', '內容管理人員', '處室承辦', '科助', '老師'].includes(currentUser.role));
    try {
        const listRes = await api(`/api/campus/events?${params.toString()}`);
        eventsList = listRes.data;
        // currentUser.username 才代表真的有 session (含訪客登記後的免密碼 session)；isLoggedIn() 會把訪客也算未登入，這裡不能用
        myEventsList = currentUser.username ? (await api('/api/campus/events/mine')).data : [];
        renderEventsList();
        renderMyEvents();
        maybeAutoOpenPendingEventRegister();
    } catch (e) { body.innerHTML = `<div class="text-sm text-rose-700">${esc(e.message)}</div>`; }
}

// 完全沒有 session 時點「我要報名」：記住要報哪場活動，導去訪客登記 (免密碼)，登記完成會自動帶回來這裡並展開報名表單
function goRegisterEventAsVisitor(id) {
    sessionStorage.setItem('pendingEventRegisterId', String(id));
    location.href = '/login.html?returnTo=' + encodeURIComponent('/#tab-events');
}

function maybeAutoOpenPendingEventRegister() {
    const pendingId = sessionStorage.getItem('pendingEventRegisterId');
    if (!pendingId) return;
    sessionStorage.removeItem('pendingEventRegisterId');
    if (!currentUser.username) return;
    const id = Number(pendingId);
    if (eventsList.some(e => e.id === id)) {
        eventsOpenRegisterId = id;
        renderEventsList();
        restrictAccountInput('eventRegStudentId');
    }
}

function eventFormFieldsHtml(e) {
    e = e || {};
    return `
        <div class="sm:col-span-2"><label class="block text-xs font-semibold text-slate-600 mb-1">活動名稱 *</label><input name="title" required maxlength="100" value="${esc(e.title || '')}" class="w-full border border-slate-300 rounded px-3 py-2"></div>
        <div><label class="block text-xs font-semibold text-slate-600 mb-1">活動日期 *</label><input type="date" name="event_date" required value="${esc(e.event_date || '')}" class="w-full border border-slate-300 rounded px-3 py-2"></div>
        <div><label class="block text-xs font-semibold text-slate-600 mb-1">活動時間</label><input type="time" name="event_time" value="${esc(e.event_time || '')}" class="w-full border border-slate-300 rounded px-3 py-2"></div>
        <div><label class="block text-xs font-semibold text-slate-600 mb-1">報名截止日 *</label><input type="date" name="registration_deadline" required value="${esc(e.registration_deadline || '')}" class="w-full border border-slate-300 rounded px-3 py-2"></div>
        <div><label class="block text-xs font-semibold text-slate-600 mb-1">名額 *</label><input type="number" name="capacity" required min="1" value="${e.capacity || 30}" class="w-full border border-slate-300 rounded px-3 py-2"></div>
        <div class="sm:col-span-2"><label class="block text-xs font-semibold text-slate-600 mb-1">活動地點 *</label><input name="location" required maxlength="100" value="${esc(e.location || '')}" class="w-full border border-slate-300 rounded px-3 py-2"></div>
        <div class="sm:col-span-2"><label class="block text-xs font-semibold text-slate-600 mb-1">資格限定／報名對象（選填）</label><input name="eligibility" maxlength="200" placeholder="留空＝不限身分皆可報名；例如：限資訊管理科學生" value="${esc(e.eligibility || '')}" class="w-full border border-slate-300 rounded px-3 py-2"></div>
        <div class="sm:col-span-2"><label class="block text-xs font-semibold text-slate-600 mb-1">活動效益／加分說明（選填）</label><input name="benefit" maxlength="200" placeholder="例如：筆試 70 分以上可登記為 CCAC 證照加分項目" value="${esc(e.benefit || '')}" class="w-full border border-slate-300 rounded px-3 py-2"></div>
        <div class="sm:col-span-2"><label class="block text-xs font-semibold text-slate-600 mb-1">活動說明</label><textarea name="description" rows="3" maxlength="2000" class="w-full border border-slate-300 rounded px-3 py-2">${esc(e.description || '')}</textarea></div>`;
}

function openCreateEventModal() {
    openModal('新增活動', `
        <form onsubmit="submitCreateEvent(event)" class="grid grid-cols-1 sm:grid-cols-2 gap-3 text-sm">
            ${eventFormFieldsHtml()}
            <div class="sm:col-span-2 flex justify-end gap-2 pt-1">
                <button type="button" onclick="closeModal()" class="text-sm text-slate-500 px-3 py-2">取消</button>
                <button class="bg-ukn-800 hover:bg-ukn-900 text-white text-sm font-bold rounded px-4 py-2">建立活動</button>
            </div>
        </form>`);
}

function openEditEventModal(id) {
    const e = eventsList.find(x => x.id === id);
    if (!e) return;
    openModal('編輯活動', `
        <form onsubmit="submitEditEvent(event, ${id})" class="grid grid-cols-1 sm:grid-cols-2 gap-3 text-sm">
            ${eventFormFieldsHtml(e)}
            <div class="sm:col-span-2 flex justify-end gap-2 pt-1">
                <button type="button" onclick="closeModal()" class="text-sm text-slate-500 px-3 py-2">取消</button>
                <button class="bg-ukn-800 hover:bg-ukn-900 text-white text-sm font-bold rounded px-4 py-2">儲存修改</button>
            </div>
        </form>`);
}

async function submitCreateEvent(event) {
    event.preventDefault();
    const f = Object.fromEntries(new FormData(event.target));
    const btn = event.target.querySelector('button:not([type="button"])');
    if (btn) btn.disabled = true;
    try {
        await api('/api/campus/events', { method: 'POST', json: f });
        toast('活動已建立');
        closeModal();
        loadEvents();
    } catch (e) { toast(e.message, 'error'); }
    finally { if (btn) btn.disabled = false; }
}

async function submitEditEvent(event, id) {
    event.preventDefault();
    const f = Object.fromEntries(new FormData(event.target));
    const btn = event.target.querySelector('button:not([type="button"])');
    if (btn) btn.disabled = true;
    try {
        await api(`/api/campus/events/${id}`, { method: 'PUT', json: f });
        toast('活動已更新');
        closeModal();
        loadEvents();
    } catch (e) { toast(e.message, 'error'); }
    finally { if (btn) btn.disabled = false; }
}

async function openEventRegistrationsModal(id, title) {
    const statusTone = { '已報名': 'green', '候補中': 'amber', '已取消': 'gray' };
    openModal(`${title}－報名名單`, '<div class="text-sm text-slate-500">載入中…</div>', true);
    try {
        const r = await api(`/api/campus/events/${id}/registrations`);
        const items = r.data;
        const bySchool = r.by_school || [];
        const schoolStatsHtml = bySchool.length ? `
            <div class="rounded border border-slate-200 p-3 text-xs">
                <div class="font-bold text-slate-700 mb-1.5">生源學校統計</div>
                <div class="flex flex-wrap gap-1.5">${bySchool.map(([school, n]) =>
                    `<span class="inline-flex items-center gap-1 bg-slate-100 rounded px-2 py-1">${esc(school)} <b>${n}</b></span>`).join('')}</div>
            </div>` : '';
        const checkinHtml = `
            <form onsubmit="submitEventCheckin(event, ${id})" class="rounded border border-ukn-200 bg-ukn-50 p-3 flex flex-wrap items-end gap-2 text-sm">
                <div class="flex-1 min-w-[160px]"><label class="block text-xs font-semibold text-slate-600 mb-1">核票／簽到（貼上或掃描簽到代碼）</label>
                    <input id="eventCheckinCode" name="code" required placeholder="簽到代碼" class="w-full border border-slate-300 rounded px-3 py-2"></div>
                <button class="bg-ukn-800 hover:bg-ukn-900 text-white text-sm font-bold rounded px-4 py-2">核對簽到</button>
                <span id="eventCheckinResult" class="text-xs w-full"></span>
            </form>`;
        const groupImportHtml = eventGroupImportHtml(id, title);
        if (!items.length) {
            openModal(`${title}－報名名單`, `${checkinHtml}${groupImportHtml}<div class="text-sm text-slate-500">目前還沒有人報名。</div>`, true);
            return;
        }
        const rowsHtml = items.map(x => `
            <tr class="border-b border-slate-100">
                <td class="py-1.5 pr-3">${esc(x.student_id)}</td>
                <td class="py-1.5 pr-3">${esc(x.full_name)}</td>
                <td class="py-1.5 pr-3">${esc(x.email)}</td>
                <td class="py-1.5 pr-3">${esc(x.phone || '-')}</td>
                <td class="py-1.5 pr-3">${esc(x.school_from || '-')}</td>
                <td class="py-1.5 pr-3">${statusBadge(x.status, statusTone[x.status] || 'gray')}</td>
                <td class="py-1.5">${x.status === '已取消' ? '-' : (x.checked_in ? statusBadge('已簽到', 'green') : statusBadge('未簽到', 'gray'))}</td>
            </tr>`).join('');
        openModal(`${title}－報名名單（共 ${items.length} 筆）`, `
            <div class="space-y-3">
                ${schoolStatsHtml}
                ${checkinHtml}
                ${groupImportHtml}
                <div class="overflow-x-auto">
                    <table class="w-full text-sm text-left">
                        <thead><tr class="border-b border-slate-200 text-xs text-slate-500">
                            <th class="py-1.5 pr-3 font-semibold">學號</th><th class="py-1.5 pr-3 font-semibold">姓名</th>
                            <th class="py-1.5 pr-3 font-semibold">Email</th><th class="py-1.5 pr-3 font-semibold">電話</th>
                            <th class="py-1.5 pr-3 font-semibold">生源學校</th>
                            <th class="py-1.5 pr-3 font-semibold">狀態</th><th class="py-1.5 font-semibold">簽到</th>
                        </tr></thead>
                        <tbody>${rowsHtml}</tbody>
                    </table>
                </div>
            </div>`, true);
    } catch (e) {
        openModal(`${title}－報名名單`, `<div class="text-sm text-rose-700">${esc(e.message)}</div>`, true);
    }
}

async function submitEventCheckin(event, id) {
    event.preventDefault();
    const code = document.getElementById('eventCheckinCode').value.trim();
    const resultEl = document.getElementById('eventCheckinResult');
    const btn = event.target.querySelector('button:not([type="button"])');
    if (btn) btn.disabled = true;
    try {
        const r = await api(`/api/campus/events/${id}/checkin`, { method: 'POST', json: { checkin_code: code } });
        resultEl.textContent = `✅ ${r.message}`;
        resultEl.className = 'text-xs w-full text-green-700 font-semibold';
        document.getElementById('eventCheckinCode').value = '';
    } catch (e) {
        resultEl.textContent = `⚠ ${e.message}`;
        resultEl.className = 'text-xs w-full text-rose-700 font-semibold';
    } finally { if (btn) btn.disabled = false; }
}

// ---------- 團體名單匯入 (教職員/管理員)：貼上多人名單 → 預覽 → 逐筆送進既有的代登記 API，
// 容量/候補/格式驗證都沿用 /registrations 既有邏輯，不另外重寫一份 ----------
let eventGroupPreview = [];

function eventGroupImportHtml(id, title) {
    return `
        <details class="rounded border border-slate-200 p-3 text-sm">
            <summary class="font-bold text-slate-700 cursor-pointer">團體報名（貼上名單）</summary>
            <div class="mt-2 space-y-2">
                <p class="text-xs text-slate-500">每行一人，用逗號分隔：姓名,Email,電話(選填),年齡,學號(選填，沒有就自動產生)</p>
                <textarea id="eventGroupText" rows="4" placeholder="王小明,wang@example.com,0912345678,18&#10;林小美,lin@example.com,,17" class="w-full border border-slate-300 rounded px-3 py-2 text-xs font-mono"></textarea>
                <div class="flex gap-2">
                    <button type="button" onclick="previewEventGroupImport()" class="text-sm border border-ukn-700 text-ukn-700 rounded px-3 py-1.5 font-semibold">預覽</button>
                    <button type="button" id="eventGroupSubmitBtn" onclick="submitEventGroupImport(${id}, '${esc(title)}')" class="hidden text-sm bg-ukn-800 hover:bg-ukn-900 text-white rounded px-3 py-1.5 font-semibold">確認送出</button>
                </div>
                <div id="eventGroupPreviewBody"></div>
            </div>
        </details>`;
}

function parseEventGroupLines(text) {
    return text.split('\n').map(line => line.trim()).filter(Boolean).map((line, i) => {
        const [full_name = '', email = '', phone = '', age = '', student_id = ''] = line.split(',').map(s => s.trim());
        const errs = [];
        if (!full_name) errs.push('缺姓名');
        if (!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(email)) errs.push('Email 格式錯誤');
        if (phone && phone.replace(/\D/g, '').length < 7) errs.push('電話格式錯誤');
        const ageNum = Number(age);
        if (!age || !Number.isFinite(ageNum) || ageNum < 1 || ageNum > 120) errs.push('年齡需為 1-120');
        return { student_id: student_id || `GROUP-${Date.now().toString(36)}-${i}`, full_name, email, phone, age: ageNum, note: '團體報名匯入', errs };
    });
}

function previewEventGroupImport() {
    eventGroupPreview = parseEventGroupLines(document.getElementById('eventGroupText').value);
    renderEventGroupPreview();
}

function eventGroupResultLabel(p) {
    if (p.status === 'ok') return '<span class="text-green-700">✅ 成功</span>';
    if (p.status === 'waitlist') return '<span class="text-amber-700">候補</span>';
    if (p.status === 'fail') return `<span class="text-rose-700">❌ ${esc(p.failMsg || '失敗')}</span>`;
    return p.errs.length ? `<span class="text-rose-700">${esc(p.errs.join('、'))}</span>` : '待送出';
}

function renderEventGroupPreview() {
    const body = document.getElementById('eventGroupPreviewBody');
    const btn = document.getElementById('eventGroupSubmitBtn');
    if (!eventGroupPreview.length) { body.innerHTML = ''; btn.classList.add('hidden'); return; }
    body.innerHTML = `<div class="overflow-x-auto"><table class="w-full text-xs text-left">
        <thead><tr class="text-slate-500"><th class="py-1 pr-2">姓名</th><th class="py-1 pr-2">Email</th><th class="py-1 pr-2">電話</th><th class="py-1 pr-2">年齡</th><th class="py-1 pr-2">結果</th></tr></thead>
        <tbody>${eventGroupPreview.map(p => `
            <tr class="border-b border-slate-100 ${p.errs.length && !p.status ? 'bg-rose-50' : ''}">
                <td class="py-1 pr-2">${esc(p.full_name || '-')}</td>
                <td class="py-1 pr-2">${esc(p.email || '-')}</td>
                <td class="py-1 pr-2">${esc(p.phone || '-')}</td>
                <td class="py-1 pr-2">${esc(String(p.age || '-'))}</td>
                <td class="py-1 pr-2">${eventGroupResultLabel(p)}</td>
            </tr>`).join('')}</tbody></table></div>`;
    btn.classList.toggle('hidden', !eventGroupPreview.some(p => !p.errs.length && !p.status));
}

async function submitEventGroupImport(id, title) {
    const btn = document.getElementById('eventGroupSubmitBtn');
    btn.disabled = true;
    for (const p of eventGroupPreview) {
        if (p.errs.length || p.status) continue;
        try {
            const r = await api(`/api/campus/events/${id}/registrations`, { method: 'POST', json: {
                student_id: p.student_id, full_name: p.full_name, email: p.email, phone: p.phone, age: p.age, note: p.note,
            } });
            p.status = (r.data && r.data.status === '候補中') ? 'waitlist' : 'ok';
        } catch (e) {
            p.status = 'fail';
            p.failMsg = e.message;
        }
        renderEventGroupPreview();
    }
    btn.disabled = false;
    toast('團體報名已送出，請檢查每一行的結果');
    loadEvents();
    openEventRegistrationsModal(id, title);
}

function renderEventsList() {
    const body = document.getElementById('eventsBody');
    if (!eventsList.length) { body.innerHTML = '<div class="text-sm text-slate-500">目前沒有符合條件的活動。</div>'; return; }
    body.innerHTML = eventsList.map(eventCardHtml).join('');
}

function eventCardHtml(e) {
    const myReg = myEventsList.find(r => r.event_id === e.id && r.status !== '已取消');
    const isStaff = ['管理員', '系統管理員', '教職員', '行政人員', '內容管理人員', '處室承辦', '科助', '老師'].includes(currentUser.role);
    let actionHtml;
    if (e.cancelled) actionHtml = statusBadge('活動已取消', 'red');
    else if (myReg) actionHtml = statusBadge(myReg.status === '候補中' ? '已候補' : '已報名', myReg.status === '候補中' ? 'amber' : 'green');
    else if (!e.can_register) actionHtml = statusBadge(e.event_over ? '活動已結束' : '報名已截止', 'gray');
    else if (eventsOpenRegisterId !== e.id) {
        const label = e.is_full ? '我要候補' : '我要報名';
        const onclick = currentUser.username ? `toggleEventRegister(${e.id})` : `goRegisterEventAsVisitor(${e.id})`;
        actionHtml = `<button type="button" onclick="${onclick}" class="bg-ukn-800 hover:bg-ukn-900 text-white text-sm font-bold rounded px-4 py-2">${label}</button>`;
    }
    else actionHtml = '';
    return `
        <div class="rounded border border-slate-200 p-4 space-y-3">
            <div class="flex flex-wrap items-start justify-between gap-2">
                <div>
                    <div class="font-bold text-slate-900">${esc(e.title)}${isStaff ? ` <button type="button" onclick="openEditEventModal(${e.id})" class="text-xs text-ukn-700 hover:underline font-normal ml-1">編輯</button> <button type="button" onclick="openEventRegistrationsModal(${e.id}, '${esc(e.title)}')" class="text-xs text-ukn-700 hover:underline font-normal ml-1">報名名單 (${e.registered_count}${e.waitlist_count ? `+${e.waitlist_count}候補` : ''})</button>` : ''}</div>
                    <div class="flex flex-wrap gap-1 mt-1">
                        ${e.eligibility ? `<span class="inline-flex items-center gap-1 text-[11px] font-bold text-sky-800 bg-sky-50 border border-sky-200 rounded px-1.5 py-0.5">👥 ${esc(e.eligibility)}</span>` : ''}
                        ${e.benefit ? `<span class="inline-flex items-center gap-1 text-[11px] font-bold text-amber-800 bg-amber-50 border border-amber-200 rounded px-1.5 py-0.5">🏅 ${esc(e.benefit)}</span>` : ''}
                    </div>
                    <div class="text-xs text-slate-500 mt-0.5">📅 ${esc(e.event_date)} ${esc(e.event_time || '')} · 📍 ${esc(e.location)}
                        <button type="button" onclick="showOnMap('${esc(e.location)}')" class="text-ukn-700 hover:underline font-semibold ml-1">看地圖</button>
                        · <button type="button" onclick="switchTab('tab-traffic')" class="text-ukn-700 hover:underline font-semibold">交通指引</button>
                    </div>
                    ${e.description ? `<p class="text-sm text-slate-600 mt-2 whitespace-pre-line">${esc(e.description)}</p>` : ''}
                    <div class="text-[11px] text-slate-400 mt-1">報名截止 ${esc(e.registration_deadline)} · 名額 ${e.registered_count}/${e.capacity}${e.waitlist_count ? `（候補 ${e.waitlist_count} 人）` : ''}</div>
                </div>
                <div class="shrink-0">${actionHtml}</div>
            </div>
            ${eventsOpenRegisterId === e.id ? eventRegisterFormHtml(e) : ''}
        </div>`;
}

function toggleEventRegister(id) {
    eventsOpenRegisterId = eventsOpenRegisterId === id ? null : id;
    renderEventsList();
}

function eventRegisterFormHtml(e) {
    const u = currentUser;
    return `
        <form onsubmit="submitEventRegister(event, ${e.id})" class="rounded border border-ukn-200 bg-ukn-50 p-3 grid grid-cols-1 sm:grid-cols-2 gap-2 text-sm">
            <div><label class="block text-xs font-semibold text-slate-600 mb-1">學號 *</label><input name="student_id" required maxlength="20" value="${esc(u.student_id || '')}" class="w-full border border-slate-300 rounded px-3 py-2"></div>
            <div><label class="block text-xs font-semibold text-slate-600 mb-1">姓名 *</label><input name="full_name" required maxlength="50" value="${esc(u.full_name || '')}" class="w-full border border-slate-300 rounded px-3 py-2"></div>
            <div><label class="block text-xs font-semibold text-slate-600 mb-1">Email *</label><input type="email" name="email" required maxlength="100" class="w-full border border-slate-300 rounded px-3 py-2"></div>
            <div><label class="block text-xs font-semibold text-slate-600 mb-1">聯絡電話</label><input name="phone" maxlength="30" class="w-full border border-slate-300 rounded px-3 py-2"></div>
            <div><label class="block text-xs font-semibold text-slate-600 mb-1">年齡 *</label><input type="number" name="age" required min="1" max="120" class="w-full border border-slate-300 rounded px-3 py-2"></div>
            <div class="sm:col-span-2"><label class="block text-xs font-semibold text-slate-600 mb-1">備註</label><input name="note" maxlength="200" class="w-full border border-slate-300 rounded px-3 py-2"></div>
            <div class="sm:col-span-2 flex justify-end gap-2">
                <button type="button" onclick="toggleEventRegister(${e.id})" class="text-sm text-slate-500 px-3 py-2">再想想</button>
                <button class="bg-ukn-800 hover:bg-ukn-900 text-white text-sm font-bold rounded px-4 py-2">送出報名</button>
            </div>
        </form>`;
}

async function submitEventRegister(event, id) {
    event.preventDefault();
    const f = Object.fromEntries(new FormData(event.target));
    const btn = event.target.querySelector('button:not([type="button"])');
    if (btn) btn.disabled = true;
    try {
        const r = await api(`/api/campus/events/${id}/register`, { method: 'POST', json: f });
        toast(r.message, r.data.notified === false ? 'error' : 'ok');
        eventsOpenRegisterId = null;
        loadEvents();
    } catch (e) { toast(e.message, 'error'); }
    finally { if (btn) btn.disabled = false; }
}

function renderMyEvents() {
    const body = document.getElementById('myEventsBody');
    if (!myEventsList.length) { body.innerHTML = '<div class="text-sm text-slate-500">目前沒有報名紀錄。</div>'; return; }
    body.innerHTML = myEventsList.map(myEventRowHtml).join('');
}

function myEventRowHtml(r) {
    const statusTone = r.status === '已取消' ? 'gray' : r.status === '候補中' ? 'amber' : 'green';
    const notifyHtml = r.status === '已取消' ? '' :
        r.notified ? statusBadge(`✉ 通知信已寄出${r.notified_at ? ' · ' + esc(r.notified_at.slice(0, 16)) : ''}`, 'blue')
                   : statusBadge('⚠ 通知信寄送失敗，請確認信箱或聯絡承辦單位', 'red');
    const canCancel = r.status !== '已取消' && !r.event_over && !r.event_cancelled;
    const canFeedback = r.event_over && r.status !== '已取消' && !r.event_cancelled;
    const canShowQr = r.status === '已報名' && !r.event_over && !r.event_cancelled;
    const isConfirming = eventsCancelConfirm && eventsCancelConfirm.regId === r.id;
    let actionsHtml = '';
    if (isConfirming) {
        actionsHtml = `
            <span class="text-xs text-rose-700">確定要取消這筆報名嗎？</span>
            <button type="button" onclick="cancelCancelConfirm()" class="text-xs text-slate-500 px-2 py-1">再想想</button>
            <button type="button" onclick="confirmCancelEventReg(${r.event_id}, ${r.id})" class="text-xs bg-rose-600 hover:bg-rose-700 text-white font-bold rounded px-3 py-1">確定取消</button>`;
    } else {
        if (canCancel) actionsHtml += `<button type="button" onclick="startCancelEventReg(${r.event_id}, ${r.id})" class="text-xs text-rose-700 hover:underline px-2 py-1">取消報名</button>`;
        if (canFeedback) actionsHtml += r.rating ? statusBadge(`已評分 ${r.rating} ★`, 'blue') : `<button type="button" onclick="toggleEventFeedback(${r.event_id})" class="text-xs text-ukn-700 hover:underline px-2 py-1">活動回饋</button>`;
    }
    return `
        <div class="rounded border border-slate-200 p-3 space-y-2">
            <div class="flex flex-wrap items-center justify-between gap-2">
                <div>
                    <span class="font-bold text-slate-900">${esc(r.event_title)}</span>
                    <span class="text-xs text-slate-500 ml-2">📅 ${esc(r.event_date)} ${esc(r.event_time || '')} · 📍 ${esc(r.event_location)}</span>
                    <div class="flex flex-wrap gap-1 mt-1">
                        ${r.event_eligibility ? `<span class="inline-flex items-center gap-1 text-[11px] font-bold text-sky-800 bg-sky-50 border border-sky-200 rounded px-1.5 py-0.5">👥 ${esc(r.event_eligibility)}</span>` : ''}
                        ${r.event_benefit ? `<span class="inline-flex items-center gap-1 text-[11px] font-bold text-amber-800 bg-amber-50 border border-amber-200 rounded px-1.5 py-0.5">🏅 ${esc(r.event_benefit)}</span>` : ''}
                    </div>
                </div>
                <div class="flex items-center gap-1.5 flex-wrap">${statusBadge(r.event_cancelled ? '活動已取消' : r.status, r.event_cancelled ? 'red' : statusTone)}${notifyHtml}</div>
            </div>
            <div class="flex items-center justify-end gap-1 flex-wrap">${actionsHtml}</div>
            ${eventsFeedbackOpenId === r.event_id ? eventFeedbackFormHtml(r.event_id) : ''}
            ${canShowQr ? `
                <details class="rounded border border-slate-200 bg-slate-50 px-3 py-2">
                    <summary class="cursor-pointer text-xs font-semibold text-ukn-700">現場簽到 QR Code</summary>
                    <div class="mt-2 flex items-center gap-3">
                        <img loading="lazy" src="/api/campus/events/${r.event_id}/registrations/${r.id}/qr.svg" alt="簽到 QR Code" class="w-28 h-28 bg-white border border-slate-200 rounded p-1">
                        <p class="text-xs text-slate-500">活動現場出示這個 QR Code 給工作人員掃描即可完成簽到，不用再排隊找名字。</p>
                    </div>
                </details>` : ''}
        </div>`;
}

function startCancelEventReg(eventId, regId) {
    eventsCancelConfirm = { eventId, regId };
    renderMyEvents();
}

function cancelCancelConfirm() {
    eventsCancelConfirm = null;
    renderMyEvents();
}

async function confirmCancelEventReg(eventId, regId) {
    try {
        const r = await api(`/api/campus/events/${eventId}/registrations/${regId}/cancel`, { method: 'POST' });
        toast(r.message);
        eventsCancelConfirm = null;
        loadEvents();
    } catch (e) { toast(e.message, 'error'); }
}

function toggleEventFeedback(eventId) {
    eventsFeedbackOpenId = eventsFeedbackOpenId === eventId ? null : eventId;
    renderMyEvents();
}

function eventFeedbackFormHtml(eventId) {
    return `
        <form onsubmit="submitEventFeedback(event, ${eventId})" class="rounded border border-slate-200 bg-slate-50 p-3 space-y-2 text-sm">
            <div class="flex items-center gap-2">
                <label class="text-xs font-semibold text-slate-600">評分 *</label>
                <select name="rating" required class="border border-slate-300 rounded px-2 py-1 bg-white">
                    <option value="">請選擇</option>
                    ${[5, 4, 3, 2, 1].map(n => `<option value="${n}">${'★'.repeat(n)}${'☆'.repeat(5 - n)}</option>`).join('')}
                </select>
            </div>
            <textarea name="comment" rows="2" maxlength="500" placeholder="想說的話（選填）" class="w-full border border-slate-300 rounded px-3 py-2"></textarea>
            <div class="text-right"><button class="bg-ukn-800 hover:bg-ukn-900 text-white text-xs font-bold rounded px-4 py-2">送出評分</button></div>
        </form>`;
}

async function submitEventFeedback(event, eventId) {
    event.preventDefault();
    const f = Object.fromEntries(new FormData(event.target));
    const btn = event.target.querySelector('button:not([type="button"])');
    if (btn) btn.disabled = true;
    try {
        const r = await api(`/api/campus/events/${eventId}/feedback`, { method: 'POST', json: f });
        toast(r.message);
        eventsFeedbackOpenId = null;
        loadEvents();
    } catch (e) { toast(e.message, 'error'); }
    finally { if (btn) btn.disabled = false; }
}

async function sendBroadcast(event) {
    event.preventDefault();
    const fd = new FormData(event.target);
    const [target_type, ...rest] = String(fd.get('target') || '').split('|');
    const option = event.target.target.selectedOptions[0];
    if (target_type === '全校' && !confirm(`確定要發給${option ? option.textContent : '全校學生'}？`)) return;
    try {
        const r = await api('/api/campus/broadcast', { json: { target_type, target: rest.join('|'), title: fd.get('title'), content: fd.get('content'), priority: fd.get('priority'), due_date: fd.get('due_date'), reply_required: fd.get('reply_required') === 'on' } });
        toast(r.message);
        loadNoticesTeacher();
    } catch (e) { toast(e.message, 'error'); }
}

async function sendNotice(event) {
    event.preventDefault();
    const fd = new FormData(event.target);
    const recipients = fd.get('scope') === 'all' ? 'all' : fd.getAll('recipients');
    if (recipients !== 'all' && !recipients.length) { toast('請勾選要通知的學生', 'error'); return; }
    try {
        const r = await api('/api/campus/notices', { json: { class_name: noticeSelectedClass, recipients, title: fd.get('title'), content: fd.get('content'), priority: fd.get('priority'), due_date: fd.get('due_date'), reply_required: fd.get('reply_required') === 'on' } });
        toast(r.message);
        loadNoticesTeacher();
    } catch (e) { toast(e.message, 'error'); }
}

async function replyAdvisorMessage(event, id) {
    event.preventDefault();
    const reply = event.target.reply.value;
    try { await api(`/api/campus/advisor-messages/${id}/reply`, { json: { reply } }); loadNoticesTeacher(); }
    catch (e) { toast(e.message, 'error'); }
}

async function createClass(event) {
    event.preventDefault();
    try { const r = await api('/api/campus/classes', { json: Object.fromEntries(new FormData(event.target)) }); toast(r.message); loadNoticesTeacher(); }
    catch (e) { toast(e.message, 'error'); }
}

async function resetClassPassword(form) {
    try { const r = await api('/api/campus/classes/password', { json: { class_name: noticeSelectedClass, password: form.password.value } }); toast(`${noticeSelectedClass}：${r.message}`); }
    catch (e) { toast(e.message, 'error'); }
}


function noticeReplyHtml(n, readonly) {
    if (!n.reply_required) return '';
    const expired = n.due_date && n.due_date < new Intl.DateTimeFormat('en-CA', {timeZone: 'Asia/Taipei'}).format(new Date());
    return `<div class="px-4 pb-4 text-sm space-y-2"><p class="font-semibold">回條：${n.my_reply ? esc(n.my_reply.reply) + ' · ' + esc(n.my_reply.reply_at) : '尚未回覆'}</p>
        ${readonly ? '' : expired ? '<p class="text-slate-500">回條已截止</p>' : `<form onsubmit="submitNoticeReply(event, ${n.id})" class="flex flex-wrap gap-2">
        <select name="reply" aria-label="回條內容" class="border rounded px-3 py-2">${['收到', '會參加', '無法參加', '需要協助'].map(v => `<option ${n.my_reply?.reply === v ? 'selected' : ''}>${v}</option>`).join('')}</select>
        <button class="bg-ukn-800 text-white rounded px-3 py-2">${n.my_reply ? '更新回條' : '送出回條'}</button></form>`}</div>`;
}

function sentReplyHtml(n) {
    if (!n.reply_required) return '';
    return `<div class="mt-3 rounded bg-slate-50 p-3 text-sm space-y-2"><b>回條 ${n.reply_count} / ${n.total}</b>
        ${n.due_date ? `<span class="ml-2 text-xs">期限 ${esc(n.due_date)}</span>` : ''}
        <p class="text-amber-800">未回覆：${n.pending_reply_names.map(esc).join('、') || '無'}</p>
        <ul>${n.reply_details.map(r => `<li>${esc(r.full_name)}（${esc(r.student_id)}）：${esc(r.reply)} · ${esc(r.reply_at)}</li>`).join('')}</ul>
        ${n.pending_reply_names.length ? `<button type="button" onclick="remindNotice(${n.id}, this)" class="border border-ukn-300 rounded px-3 py-1 text-ukn-800">只提醒未回覆學生</button>` : ''}</div>`;
}

async function submitNoticeReply(event, id) {
    event.preventDefault();
    const button = event.target.querySelector('button');
    button.disabled = true;
    try {
        const r = await api(`/api/campus/notices/${id}/reply`, {json: {reply: new FormData(event.target).get('reply')}});
        toast(r.message); await loadNotices(); pollNotices(false);
    } catch (e) { toast(e.message, 'error'); }
    finally { button.disabled = false; }
}

async function remindNotice(id, button) {
    button.disabled = true;
    try { const r = await api(`/api/campus/notices/${id}/remind`, {method: 'POST'}); toast(r.message); await loadNoticesTeacher(); }
    catch (e) { toast(e.message, 'error'); }
    finally { button.disabled = false; }
}

// =====================================================================
// 預約 Office Hour／輔導老師 (擴充教師名錄的 Office Hour：學生預約 → 老師或學務處確認)
// =====================================================================

const OH_COLOR = { '待確認': 'amber', '已確認': 'green', '已婉拒': 'red', '已取消': 'gray' };
let ohHosts = null;

function ohBookingCard(b) {
    const host = b.host_kind === 'counselor' ? b.host_name : `${b.host_name} 老師`;
    const active = ['待確認', '已確認'].includes(b.status);
    return `<li class="rounded border border-slate-200 p-3 space-y-1 text-sm">
        <div class="flex flex-wrap items-center justify-between gap-2">
            <div class="font-semibold text-slate-900 break-words">${esc(b.date)} ${esc(b.start)}–${esc(b.end)} · ${b.can_handle ? `${esc(b.student_name)} <span class="text-[11px] text-slate-500">${esc(b.class_name || b.student_id)}</span>` : esc(host)}</div>
            ${statusBadge(b.status, OH_COLOR[b.status] || 'gray')}
        </div>
        <div class="text-xs text-slate-500 break-words">📍 ${esc(b.location || '')} · 想談：${esc(b.topic)}${b.note ? ` · ${esc(b.note)}` : ''}</div>
        ${b.reply ? `<div class="text-xs text-slate-600 break-words">回覆：${esc(b.reply)}${b.handled_by ? `（${esc(b.handled_by)}）` : ''}</div>` : ''}
        ${b.status === '已確認' && 'in_calendar' in b ? `<div class="text-right">${b.in_calendar ? '<span class="text-xs text-emerald-700">✓ 已在行事曆</span>' : `<button type="button" onclick="ohCalendar(${b.id})" class="text-xs border border-ukn-300 text-ukn-800 rounded px-2 py-1">📅 加入行事曆</button>`}</div>` : ''}
        ${active && b.is_mine ? `<div class="text-right"><button type="button" onclick="ohAction(${b.id}, 'cancel')" class="text-xs border border-slate-300 text-slate-600 rounded px-2 py-1">取消預約</button></div>` : ''}
        ${active && b.can_handle ? `<form onsubmit="ohHandle(event, ${b.id})" class="flex flex-wrap gap-2 items-center pt-1">
            <input name="reply" maxlength="200" placeholder="回覆 (婉拒必填，可寫建議時間)" class="flex-1 min-w-0 border border-slate-300 rounded px-2 py-1 text-xs">
            ${b.status === '待確認' ? '<button name="act" value="confirm" class="text-xs bg-emerald-700 text-white rounded px-3 py-1">確認</button>' : ''}
            <button name="act" value="decline" class="text-xs border border-rose-300 text-rose-700 rounded px-3 py-1">婉拒</button>
        </form>` : ''}
    </li>`;
}

async function loadOfficeHourBooking(presetHost) {
    const body = document.getElementById('officeHourBody');
    if (!body) return;
    if (!isLoggedIn()) { body.innerHTML = loginPrompt('登入學生帳號即可預約老師 Office Hour 或輔導老師。'); return; }
    try {
        const mine = await api('/api/campus/office-hours/mine');
        if (currentUser.role !== '學生') {
            const handles = currentUser.role === '老師' || mine.counseling_staff;
            body.innerHTML = handles ? (mine.data.length ? `<div class="text-sm text-slate-600">${currentUser.role === '老師' ? '學生預約你的 Office Hour' : '學生預約輔導老師'}：</div><ul class="space-y-2">${mine.data.map(ohBookingCard).join('')}</ul>`
                : '<div class="text-sm text-slate-500">目前沒有學生預約。</div>') : '<div class="text-sm text-slate-500">學生可以在這裡預約老師的 Office Hour 或學輔中心輔導老師。</div>';
            return;
        }
        if (!ohHosts) ohHosts = await api('/api/campus/office-hours/hosts');
        const counselor = ohHosts.data.filter(h => h.kind === 'counselor'), teachers = ohHosts.data.filter(h => h.kind === 'teacher');
        body.innerHTML = `
            <form id="ohForm" onsubmit="submitOfficeHour(event)" class="grid grid-cols-1 sm:grid-cols-2 gap-3 text-sm rounded border border-slate-200 bg-slate-50 p-4">
                <div class="sm:col-span-2"><label class="block text-xs font-semibold text-slate-600 mb-1">找誰 *</label>
                    <select name="host_id" onchange="ohHostChanged()" required class="w-full border border-slate-300 rounded px-3 py-2 bg-white">
                        <option value="">請選擇</option>
                        <optgroup label="學生輔導中心">${counselor.map(h => `<option value="${esc(h.id)}">${esc(h.name)}</option>`).join('')}</optgroup>
                        <optgroup label="老師 Office Hour">${teachers.map(h => `<option value="${esc(h.id)}">${esc(h.name)} 老師${h.unit ? `（${esc(h.unit)}）` : ''}</option>`).join('')}</optgroup>
                    </select>
                    <div id="ohHostInfo" class="text-xs text-slate-500 mt-1 break-words"></div></div>
                <div class="sm:col-span-2"><label class="block text-xs font-semibold text-slate-600 mb-1">時段 *（接下來 ${ohHosts.days_ahead} 天）</label>
                    <select name="slot" required class="w-full border border-slate-300 rounded px-3 py-2 bg-white"><option value="">先選老師</option></select></div>
                <div><label class="block text-xs font-semibold text-slate-600 mb-1">想談的事情 *</label><select name="topic" required class="w-full border border-slate-300 rounded px-3 py-2 bg-white"></select></div>
                <div><label class="block text-xs font-semibold text-slate-600 mb-1">備註（選填）</label><input name="note" maxlength="200" class="w-full border border-slate-300 rounded px-3 py-2"></div>
                <div class="sm:col-span-2 text-right"><button class="bg-ukn-800 hover:bg-ukn-900 text-white font-bold rounded px-5 py-2">送出預約</button></div>
            </form>
            <div class="mt-4"><div class="text-xs font-bold text-slate-500 mb-2">我的預約</div>
                ${mine.data.length ? `<ul class="space-y-2">${mine.data.map(ohBookingCard).join('')}</ul>` : '<div class="text-sm text-slate-500">還沒有預約。</div>'}</div>`;
        if (presetHost) { document.querySelector('#ohForm [name=host_id]').value = presetHost; ohHostChanged(); }
    } catch (e) { body.innerHTML = `<div class="text-sm text-rose-700">${esc(e.message)}</div>`; }
}

async function ohHostChanged() {
    const form = document.getElementById('ohForm');
    const id = form.host_id.value, host = ohHosts.data.find(h => h.id === id);
    const info = document.getElementById('ohHostInfo');
    form.topic.innerHTML = (host?.kind === 'counselor' ? ohHosts.counselor_topics : ohHosts.topics).map(t => `<option>${esc(t)}</option>`).join('');
    if (!host) { form.slot.innerHTML = '<option value="">先選老師</option>'; info.textContent = ''; return; }
    info.textContent = `📍 ${host.location || '—'}${host.ext ? ' · ☎️ ' + host.ext : ''}${host.demo_hours ? ' · 開放時段為示範，正式心理諮商也可走「學生資訊系統 → 學務系統 → 諮商申請系統」' : ''}`;
    form.slot.innerHTML = '<option value="">讀取時段…</option>';
    try {
        const r = await api(`/api/campus/office-hours/slots?host=${encodeURIComponent(id)}`);
        const free = r.data.filter(s => !s.taken);
        form.slot.innerHTML = free.length ? '<option value="">請選擇</option>' + free.map(s => `<option value="${esc(s.date + '|' + s.start)}">${esc(s.date.slice(5))}（週${WEEKDAY_TEXT[s.weekday] || ''}）${esc(s.start)}–${esc(s.end)}</option>`).join('')
            : '<option value="">接下來沒有可預約的時段</option>';
    } catch (e) { form.slot.innerHTML = `<option value="">${esc(e.message)}</option>`; }
}

function openOfficeHourBooking(hostId) {
    loadOfficeHourBooking(hostId).then(() => document.getElementById('officeHourSection')?.scrollIntoView({ behavior: 'smooth', block: 'start' }));
}

async function submitOfficeHour(event) {
    event.preventDefault();
    const f = Object.fromEntries(new FormData(event.target));
    const [day, start] = (f.slot || '').split('|');
    const btn = event.target.querySelector('button:not([type="button"])');
    if (btn) btn.disabled = true;
    try { const r = await api('/api/campus/office-hours/book', { json: { host_id: f.host_id, date: day, start, topic: f.topic, note: f.note } }); toast(r.message); loadOfficeHourBooking(); }
    catch (e) { toast(e.message, 'error'); }
    finally { if (btn) btn.disabled = false; }
}

async function ohCalendar(id) {
    try { const r = await api(`/api/campus/office-hours/${id}/calendar`, { json: {} }); toast(r.message); loadOfficeHourBooking(); }
    catch (e) { toast(e.message, 'error'); }
}

async function ohAction(id, action, reply = '') {
    if (action === 'cancel' && !confirm('確定取消這個預約？')) return;
    try { await api(`/api/campus/office-hours/${id}`, { json: { action, reply } }); toast('已更新'); loadOfficeHourBooking(); }
    catch (e) { toast(e.message, 'error'); }
}

function ohHandle(event, id) {
    event.preventDefault();
    const action = event.submitter?.value || 'confirm';
    const reply = event.target.reply.value.trim();
    if (action === 'decline' && !reply) { toast('婉拒請寫原因或建議的其他時間', 'error'); return; }
    ohAction(id, action, reply);
}

// =====================================================================
// 遺失物招領 (12/24)：登錄撿到的東西 → 失主「這是我的」→ 學務處確認領回；過期自動下架
// =====================================================================

const LF_COLOR = { '招領中': 'blue', '待確認領回': 'amber', '已領回': 'green', '已下架': 'gray' };
let lostFoundCache = null;

function lostFoundCard(it) {
    const active = ['招領中', '待確認領回'].includes(it.status);
    const claimBtn = active && !it.is_finder && !it.my_claim && lostFoundCache.can_post
        ? `<details class="mt-1"><summary class="cursor-pointer inline-block text-xs bg-ukn-800 text-white rounded px-3 py-1">🙋 這是我的</summary>
            <form onsubmit="claimLostFound(event, ${it.id})" class="flex flex-wrap gap-2 mt-2">
                <input name="note" maxlength="200" required placeholder="寫只有失主知道的特徵 (例：裡面有什麼)" class="flex-1 min-w-0 border border-slate-300 rounded px-2 py-1 text-xs">
                <button class="text-xs bg-ukn-800 text-white rounded px-3 py-1">送出認領</button></form></details>` : '';
    const claims = it.can_manage && it.claims?.length ? `<div class="mt-2 space-y-1">${it.claims.map(c => `
            <div class="text-xs bg-slate-50 border border-slate-200 rounded px-2 py-1.5 flex flex-wrap items-center justify-between gap-2">
                <span class="min-w-0 break-words">${esc(c.name)} ${esc(c.student_id || c.role)} · ${esc(c.note)} <span class="text-slate-400">${esc(c.at.slice(5, 16))}</span>${c.status !== '待確認' ? ` · ${esc(c.status)}` : ''}</span>
                ${active ? `<button type="button" onclick="returnLostFound(${it.id}, ${JSON.stringify(c.key).replace(/"/g, '&quot;')}, ${JSON.stringify(c.name).replace(/"/g, '&quot;')})" class="text-xs bg-emerald-700 text-white rounded px-2 py-1 whitespace-nowrap">確認交還</button>` : ''}
            </div>`).join('')}</div>` : '';
    return `<li class="rounded border border-slate-200 p-3 flex gap-3">
        ${it.photo ? `<a href="${esc(it.photo)}" target="_blank" rel="noopener" class="shrink-0"><img src="${esc(it.photo)}" alt="${esc(it.title)}" loading="lazy" class="w-20 h-20 object-cover rounded border border-slate-200"></a>`
            : `<div class="shrink-0 w-20 h-20 rounded bg-slate-100 flex items-center justify-center text-2xl">🧳</div>`}
        <div class="min-w-0 flex-1 space-y-1 text-sm">
            <div class="flex flex-wrap items-center justify-between gap-2"><span class="font-semibold text-slate-900 break-words">${esc(it.title)}</span>${statusBadge(it.status, LF_COLOR[it.status] || 'gray')}</div>
            <div class="text-xs text-slate-600 break-words">📍 ${esc(it.place)} · 🕒 ${esc(it.found_at)} · ${esc(it.category)}</div>
            ${it.description ? `<div class="text-xs text-slate-500 break-words">${esc(it.description)}</div>` : ''}
            <div class="text-[11px] text-slate-400">${active ? `招領到 ${esc(it.expires_on)}，過期自動下架` : esc(it.handled_by || '')}${it.claim_count ? ` · ${it.claim_count} 人認領` : ''}${it.returned_to ? ` · ${esc(it.returned_to)}` : ''}</div>
            ${it.my_claim ? `<div class="text-xs text-amber-800">你已認領 (${esc(it.my_claim.status)})：帶證件到學務處生活輔導組確認</div>` : ''}
            ${claimBtn}${claims}
            ${active && (it.is_finder || it.can_manage) ? `<div class="text-right"><button type="button" onclick="withdrawLostFound(${it.id})" class="text-xs border border-slate-300 text-slate-600 rounded px-2 py-1">下架</button></div>` : ''}
        </div></li>`;
}

async function loadLostFound() {
    const body = document.getElementById('lostFoundBody');
    if (!body) return;
    if (!isLoggedIn()) { body.innerHTML = loginPrompt('登入後可以登錄撿到的東西或認領自己的東西。'); return; }
    try {
        lostFoundCache = await api('/api/campus/lost-found');
        const r = lostFoundCache;
        const nowLocal = new Date(Date.now() - new Date().getTimezoneOffset() * 60000).toISOString().slice(0, 16);
        const form = r.can_post ? `
            <details class="rounded border border-slate-200 bg-slate-50 p-4">
                <summary class="cursor-pointer font-semibold text-sm text-slate-800">＋ 我撿到東西</summary>
                <form onsubmit="postLostFound(event)" class="grid grid-cols-1 sm:grid-cols-2 gap-3 text-sm mt-3">
                    <div><label class="block text-xs font-semibold text-slate-600 mb-1">東西名稱 *</label><input name="title" maxlength="40" required placeholder="例：藍色水壺" class="w-full border border-slate-300 rounded px-3 py-2"></div>
                    <div><label class="block text-xs font-semibold text-slate-600 mb-1">類別 *</label><select name="category" class="w-full border border-slate-300 rounded px-3 py-2 bg-white">${r.categories.map(c => `<option>${esc(c)}</option>`).join('')}</select></div>
                    <div><label class="block text-xs font-semibold text-slate-600 mb-1">撿到地點 *</label><input name="place" maxlength="60" required placeholder="例：第一教學大樓 3F C3080" class="w-full border border-slate-300 rounded px-3 py-2"></div>
                    <div><label class="block text-xs font-semibold text-slate-600 mb-1">撿到時間 *</label><input type="datetime-local" name="found_at" required max="${nowLocal}" value="${nowLocal}" class="w-full border border-slate-300 rounded px-3 py-2"></div>
                    <div class="sm:col-span-2"><label class="block text-xs font-semibold text-slate-600 mb-1">說明（選填，證件請不要拍到號碼）</label><input name="description" maxlength="300" class="w-full border border-slate-300 rounded px-3 py-2"></div>
                    <div class="sm:col-span-2"><label class="block text-xs font-semibold text-slate-600 mb-1">照片（選填，JPG／PNG）</label><input type="file" name="photo" accept="image/png,image/jpeg" class="w-full text-xs"></div>
                    <div class="sm:col-span-2 text-right"><button class="bg-ukn-800 hover:bg-ukn-900 text-white font-bold rounded px-5 py-2">登錄招領</button></div>
                </form>
            </details>` : '';
        const active = r.data.filter(it => ['招領中', '待確認領回'].includes(it.status)), closed = r.data.filter(it => !['招領中', '待確認領回'].includes(it.status));
        body.innerHTML = form + `<div class="text-xs text-slate-500 mt-3">招領期限 ${r.keep_days} 天，過期沒人領自動下架${r.is_staff ? '；你是學務處承辦人，可以看到認領人並確認交還' : ''}。</div>`
            + (active.length ? `<ul class="space-y-2 mt-2">${active.map(lostFoundCard).join('')}</ul>` : '<div class="text-sm text-slate-500 mt-2">目前沒有招領中的東西。</div>')
            + (closed.length ? `<details class="mt-4"><summary class="cursor-pointer text-xs text-slate-500">${r.is_staff ? '已結案' : '我登錄或認領過的 (已結案)'}（${closed.length}）</summary><ul class="space-y-2 mt-2">${closed.map(lostFoundCard).join('')}</ul></details>` : '');
    } catch (e) { body.innerHTML = `<div class="text-sm text-rose-700">${esc(e.message)}</div>`; }
}

async function postLostFound(event) {
    event.preventDefault();
    const btn = event.target.querySelector('button:not([type="button"])');
    if (btn) btn.disabled = true;
    try {
        const res = await fetch('/api/campus/lost-found', { method: 'POST', body: new FormData(event.target), credentials: 'same-origin' });
        const r = await res.json();
        if (!res.ok || r.status === 'error') throw new Error(r.message || '登錄失敗');
        toast(r.message); loadLostFound();
    } catch (e) { toast(e.message, 'error'); }
    finally { if (btn) btn.disabled = false; }
}

async function claimLostFound(event, id) {
    event.preventDefault();
    try { const r = await api(`/api/campus/lost-found/${id}/claim`, { json: { note: event.target.note.value } }); toast(r.message); loadLostFound(); }
    catch (e) { toast(e.message, 'error'); }
}

async function returnLostFound(id, key, name) {
    if (!confirm(`確認已核對證件，交還給 ${name}？`)) return;
    try { const r = await api(`/api/campus/lost-found/${id}/return`, { json: { claim_key: key } }); toast(r.message); loadLostFound(); }
    catch (e) { toast(e.message, 'error'); }
}

async function withdrawLostFound(id) {
    if (!confirm('確定下架這件招領？')) return;
    try { await api(`/api/campus/lost-found/${id}/withdraw`, { method: 'POST' }); toast('已下架'); loadLostFound(); }
    catch (e) { toast(e.message, 'error'); }
}
// ---------- 班會紀錄 (campus/class_meetings.py)：幹部填寫、班導核閱、學務處看全部 ----------
let classMeetingState = { data: [], filter: '' };
async function loadClassMeetings() {
    const sec = document.getElementById('classMeetingSection'), body = document.getElementById('classMeetingBody');
    if (!sec) return;
    if (!isLoggedIn() || !['學生', '老師'].concat(STAFF_ROLE_LIST || []).includes(currentUser.role)) { sec.classList.add('hidden'); return; }
    try {
        const res = await api('/api/campus/class-meetings' + (classMeetingState.filter ? `?class_name=${encodeURIComponent(classMeetingState.filter)}` : ''));
        if (!res.classes.length && !res.data.length) { sec.classList.add('hidden'); return; }
        classMeetingState = { ...classMeetingState, ...res };
        sec.classList.remove('hidden');
        const head = res.school_wide ? `<div class="flex flex-wrap items-center gap-2 text-sm"><span class="text-slate-600">班級</span>
                <select onchange="classMeetingState.filter=this.value; loadClassMeetings()" class="border border-slate-300 rounded px-2 py-1.5 bg-white max-w-full">
                <option value="">全部班級</option>${res.classes.map(c => `<option ${c === classMeetingState.filter ? 'selected' : ''}>${esc(c)}</option>`).join('')}</select>
                <span class="text-xs text-slate-500">共 ${res.data.length} 筆</span></div>`
            : res.can_write ? `<div class="flex flex-wrap items-center justify-between gap-2"><span class="text-sm text-slate-600">${esc(res.my_class)}・您是 <b>${esc(res.position)}</b>，可以填寫班會紀錄</span>
                <button type="button" onclick="openClassMeetingForm()" class="bg-ukn-800 hover:bg-ukn-900 text-white text-sm font-bold rounded px-4 py-2">＋ 填寫班會紀錄</button></div>`
            : currentUser.role === '學生' ? '<p class="text-xs text-slate-500">班會紀錄由這學期登記的班級幹部填寫 (班導在「表現紀錄」登記幹部後就能填)；導師核閱後同學都看得到。</p>'
            : `<p class="text-sm text-slate-600">導師班：${esc(res.my_class || '—')}</p>`;
        body.innerHTML = head + (res.data.length ? `<div class="space-y-3 mt-3">${res.data.map(classMeetingCard).join('')}</div>`
            : '<div class="text-sm text-slate-500 mt-3">目前還沒有班會紀錄。</div>');
    } catch (e) { body.innerHTML = `<div class="text-sm text-rose-700">${esc(e.message)}</div>`; sec.classList.remove('hidden'); }
}

function classMeetingCard(m) {
    const color = m.status === '已核閱' ? 'green' : m.status === '退回修改' ? 'red' : 'amber';
    const block = (label, text) => text ? `<div><div class="text-xs font-bold text-slate-500">${label}</div><p class="text-sm text-slate-800 whitespace-pre-line break-words">${esc(text)}</p></div>` : '';
    return `<details id="class-meeting-${m.id}" class="rounded border border-slate-200 px-4 py-3" ${m.can_review || m.status === '退回修改' && m.can_edit ? 'open' : ''}>
        <summary class="cursor-pointer flex flex-wrap items-center justify-between gap-2">
            <span class="min-w-0"><span class="font-semibold text-slate-900 break-words">${esc(m.topic)}</span>
                <span class="block text-xs text-slate-500">${esc(m.class_name)}・${esc(m.meeting_date)}・出席 ${m.attendance}${m.expected ? '／' + m.expected : ''} 人・紀錄 ${esc(m.recorder_position)} ${esc(m.recorder_name)}</span></span>
            ${statusBadge(m.status, color)}</summary>
        <div class="space-y-2 mt-3">
            ${block('主席', m.chair)}${block('討論事項', m.discussion)}${block('決議事項', m.resolutions)}${block('對學校的建議', m.suggestions)}
            ${m.teacher_comment ? `<div class="text-sm bg-ukn-50 border border-ukn-200 rounded px-3 py-2 break-words"><span class="text-xs font-bold text-ukn-700">導師意見（${esc(m.reviewer)}）：</span>${esc(m.teacher_comment)}</div>` : ''}
            ${m.can_review ? `<div class="rounded border border-slate-200 bg-slate-50 p-3 space-y-2">
                <textarea id="cmComment${m.id}" rows="2" maxlength="300" placeholder="導師意見（退回時必填）" class="w-full border border-slate-300 rounded px-3 py-2 text-sm"></textarea>
                <div class="flex flex-wrap justify-end gap-2"><button type="button" onclick="reviewClassMeeting(${m.id}, 'return')" class="border border-rose-300 text-rose-700 rounded px-4 py-1.5 text-sm">退回修改</button>
                <button type="button" onclick="reviewClassMeeting(${m.id}, 'approve')" class="bg-ukn-800 hover:bg-ukn-900 text-white font-bold rounded px-4 py-1.5 text-sm">核閱</button></div></div>` : ''}
            ${m.can_edit ? `<div class="flex flex-wrap justify-end gap-2"><button type="button" onclick="deleteClassMeeting(${m.id})" class="text-sm text-slate-500 hover:text-rose-700 px-2">刪除</button>
                <button type="button" onclick="openClassMeetingForm(${m.id})" class="border border-ukn-300 text-ukn-800 rounded px-4 py-1.5 text-sm font-semibold">${m.status === '退回修改' ? '修改後重新送出' : '修改'}</button></div>` : ''}
        </div></details>`;
}

function openClassMeetingForm(id) {
    const m = classMeetingState.data.find(x => x.id === id) || {};
    const today = new Date(Date.now() - new Date().getTimezoneOffset() * 60000).toISOString().slice(0, 10);
    const size = classMeetingState.class_size || '';
    openModal(`${id ? '修改' : '填寫'}班會紀錄`, `
        <form onsubmit="submitClassMeeting(event, ${id || 0})" class="space-y-3 text-sm">
            <div class="grid grid-cols-1 sm:grid-cols-2 gap-3">
                <label class="block">開會日期<input name="meeting_date" type="date" required max="${today}" value="${esc(m.meeting_date || today)}" class="mt-1 w-full border border-slate-300 rounded px-3 py-2"></label>
                <label class="block">出席人數${size ? `（全班 ${size} 人）` : ''}<input name="attendance" type="number" required min="1" ${size ? `max="${size}"` : ''} value="${esc(m.attendance || size)}" class="mt-1 w-full border border-slate-300 rounded px-3 py-2"></label>
            </div>
            <label class="block">班會主題<input name="topic" required maxlength="60" value="${esc(m.topic || '')}" class="mt-1 w-full border border-slate-300 rounded px-3 py-2"></label>
            <label class="block">主席<input name="chair" required maxlength="20" value="${esc(m.chair || currentUser.full_name || '')}" class="mt-1 w-full border border-slate-300 rounded px-3 py-2"></label>
            <label class="block">討論事項<textarea name="discussion" required rows="3" maxlength="1000" class="mt-1 w-full border border-slate-300 rounded px-3 py-2">${esc(m.discussion || '')}</textarea></label>
            <label class="block">決議事項<textarea name="resolutions" required rows="3" maxlength="1000" class="mt-1 w-full border border-slate-300 rounded px-3 py-2">${esc(m.resolutions || '')}</textarea></label>
            <label class="block">對學校的建議（選填，只有導師與學生事務處看得到）<textarea name="suggestions" rows="2" maxlength="500" class="mt-1 w-full border border-slate-300 rounded px-3 py-2">${esc(m.suggestions || '')}</textarea></label>
            <div class="flex justify-end gap-2"><button type="button" onclick="closeModal()" class="border border-slate-300 rounded px-4 py-2">取消</button>
                <button class="bg-ukn-800 hover:bg-ukn-900 text-white font-bold rounded px-5 py-2">送出給導師核閱</button></div>
        </form>`);
}

async function submitClassMeeting(ev, id) {
    ev.preventDefault();
    const data = Object.fromEntries(new FormData(ev.target).entries());
    try {
        await api(id ? `/api/campus/class-meetings/${id}` : '/api/campus/class-meetings', { method: id ? 'PUT' : 'POST', body: JSON.stringify(data) });
        closeModal(); toast('已送出，等待導師核閱'); loadClassMeetings();
    } catch (e) { toast(e.message, 'error'); }
}

async function deleteClassMeeting(id) {
    if (!confirm('確定要刪除這筆班會紀錄嗎？')) return;
    try { await api(`/api/campus/class-meetings/${id}`, { method: 'DELETE' }); toast('已刪除'); loadClassMeetings(); }
    catch (e) { toast(e.message, 'error'); }
}

async function reviewClassMeeting(id, action) {
    const comment = (document.getElementById(`cmComment${id}`) || {}).value || '';
    if (action === 'return' && !comment.trim()) { toast('退回請寫原因', 'error'); return; }
    try {
        await api(`/api/campus/class-meetings/${id}/review`, { method: 'POST', body: JSON.stringify({ action, comment }) });
        toast(action === 'approve' ? '已核閱' : '已退回給幹部修改'); loadClassMeetings();
    } catch (e) { toast(e.message, 'error'); }
}
