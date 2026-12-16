// 就學貸款線上申請 (tab-studentloan)：比照低收入戶線上申請
// 學生到銀行對保後，填表並上傳「對保單（學校存執聯）」「撥款通知書」→ 課外活動組審核 → 出納組沖銷學雜費
// 附件走證件遮蔽 (後端 secure_docs)：審核只看遮蔽版，看原件要填原因＋驗證碼＋浮水印
let studentLoanConfigCache = null;

async function loadStudentLoanPage() {
    const formWrap = document.getElementById('studentLoanFormWrap');
    const appsList = document.getElementById('studentLoanAppsList');
    if (!formWrap || !appsList) return;
    let cfg;
    try {
        cfg = await api('/api/applications/student-loan/config');
    } catch (e) {
        formWrap.innerHTML = `<p class="text-xs text-rose-700">載入就學貸款申請設定失敗：${escapeHtml(e.message)}</p>`;
        return;
    }
    studentLoanConfigCache = cfg;
    const stageEl = document.getElementById('studentLoanStagePreview');
    if (stageEl) {
        stageEl.innerHTML = (cfg.stages || []).map((s, i) =>
            `${i > 0 ? '<span class="text-slate-400">→</span>' : ''}<span class="px-2 py-0.5 rounded bg-white border border-ukn-200 font-semibold">${s.icon || ''} ${escapeHtml(s.name)}</span>`).join('');
    }
    const infoEl = document.getElementById('studentLoanChecklistInfo');
    if (infoEl) infoEl.innerHTML = [...(cfg.attachments || []), ...(cfg.notes || [])].map(l => `<li>${escapeHtml(l)}</li>`).join('');

    const apps = cfg.applications || [];
    if (cfg.requires_login) {
        formWrap.innerHTML = loginPrompt('請先登入學生帳號，即可線上填寫就學貸款申請並上傳對保單。');
        appsList.innerHTML = '<div class="p-4 text-center text-xs text-slate-500 bg-slate-50 rounded border border-slate-200">登入學生或家長帳號後可檢視申請進度。</div>';
        return;
    }
    if (!cfg.can_apply) {
        formWrap.innerHTML = '<div class="rounded border border-ukn-200 bg-ukn-50 p-4 text-xs text-ukn-900">目前登入身分為家長（唯讀），以下可追蹤孩子送出的就學貸款申請進度。</div>';
    } else if (apps.some(a => a.status === '審核中')) {
        formWrap.innerHTML = '<div class="rounded border border-emerald-200 bg-emerald-50 p-4 text-xs text-emerald-900">✅ 你目前已有一筆「審核中」的就學貸款申請，可在下方追蹤進度；資料要修改請先撤回再重新送出。</div>';
    } else {
        const o = cfg.options, s = cfg.student || {};
        const opt = list => list.map(v => `<option value="${escapeHtml(v)}">${escapeHtml(v)}</option>`).join('');
        const input = 'w-full border border-slate-300 rounded px-2.5 py-2 text-sm bg-white min-w-0';
        const field = (label, html, cls = '') => `<label class="block space-y-1 min-w-0 ${cls}"><span class="text-xs font-semibold text-slate-700">${label} <span class="text-rose-600">*</span></span>${html}</label>`;
        const fileBox = (name, title, tip, required) => `<label class="block space-y-1 bg-white border border-slate-200 rounded p-3 min-w-0">
                <span class="font-semibold text-slate-800">${title} ${required ? '<span class="text-rose-600">*</span>' : '<span class="text-slate-400">(選填)</span>'}</span>
                <span class="block text-[11px] text-slate-500">${tip}</span>
                <input type="file" name="${name}" accept=".pdf,.jpg,.jpeg,.png" ${required ? 'required' : ''} class="block w-full text-xs mt-1 min-w-0"></label>`;
        formWrap.innerHTML = `
            <form id="studentLoanApplyForm" onsubmit="submitStudentLoanForm(event)" class="space-y-4 border-t border-slate-100 pt-4 text-sm">
                <div class="grid grid-cols-1 sm:grid-cols-3 gap-3 bg-slate-50 border border-slate-200 rounded p-3 text-xs">
                    <div><span class="text-slate-500">學號：</span><strong class="font-mono text-slate-900">${escapeHtml(s.student_id || '')}</strong></div>
                    <div><span class="text-slate-500">姓名：</span><strong class="text-slate-900">${escapeHtml(s.full_name || '')}</strong></div>
                    <div><span class="text-slate-500">班級：</span><strong class="text-slate-900">${escapeHtml(s.class_name || '')}</strong></div>
                </div>
                <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3">
                    ${field('申請學年度 / 學期', `<select name="semester" required class="${input}">${opt(o.semesters)}</select>`)}
                    ${field('承貸銀行', `<select name="loan_bank" required class="${input}"><option value="">請選擇</option>${opt(o.banks)}</select>`)}
                    ${field('貸款金額（元，與對保單相同）', `<input name="loan_amount" required inputmode="numeric" pattern="[0-9,]{4,7}" maxlength="7" placeholder="例：45000" class="${input}">`)}
                    ${field('家庭年所得級距', `<select name="income_level" required class="${input}"><option value="">請選擇</option>${opt(o.income_levels)}</select>`, 'sm:col-span-2 lg:col-span-3')}
                    ${field('學生聯絡電話', `<input name="phone" required maxlength="20" placeholder="例：0912-345-678" class="${input}">`)}
                    ${field('連帶保證人 / 家長姓名', `<input name="guardian_name" required minlength="2" maxlength="30" placeholder="例：王大明" class="${input}">`)}
                    ${field('與申請人關係', `<select name="guardian_relation" required class="${input}">${opt(o.relations)}</select>`)}
                    ${field('家長聯絡電話', `<input name="guardian_phone" required maxlength="20" placeholder="例：0911-222-333" class="${input}">`)}
                </div>
                <fieldset class="space-y-1.5"><legend class="text-xs font-semibold text-slate-700">貸款項目（可複選，與對保單相同） <span class="text-rose-600">*</span></legend>
                    <div class="flex flex-wrap gap-2">${o.items.map(v => `<label class="inline-flex items-center gap-1.5 text-xs border border-slate-300 rounded px-2.5 py-1.5 bg-white cursor-pointer"><input type="checkbox" name="loan_items" value="${escapeHtml(v)}" ${v === '學雜費' ? 'checked' : ''}>${escapeHtml(v)}</label>`).join('')}</div>
                </fieldset>
                <div class="rounded border border-slate-200 bg-slate-50/70 p-4 space-y-3">
                    <div class="text-xs font-bold text-slate-800">📎 上傳文件（PDF、JPG、PNG，單檔 5 MB 以內；上傳後自動遮蔽身分證字號、地址、帳號）</div>
                    <div class="grid grid-cols-1 md:grid-cols-3 gap-3 text-xs">
                        ${fileBox('loan_contract', '1. 就學貸款對保單', '銀行對保後的「學校存執聯」', true)}
                        ${fileBox('disbursement_notice', '2. 撥款通知書', '對保時銀行一併給的撥款通知書', true)}
                        ${fileBox('extra_files', '3. 補充佐證', '例如減免核定後的繳費單', false)}
                    </div>
                </div>
                <label class="block space-y-1"><span class="text-xs font-semibold text-slate-700">補充說明 <span class="font-normal text-slate-400">(選填)</span></span>
                    <textarea name="note" rows="2" maxlength="300" placeholder="例如：已申請學雜費減免，貸款金額為減免後金額" class="w-full border border-slate-300 rounded px-2.5 py-2 text-sm"></textarea></label>
                <label class="flex items-start gap-2 rounded border border-ukn-200 bg-ukn-50/50 p-3 text-xs text-slate-800 cursor-pointer">
                    <input type="checkbox" name="data_confirm" value="1" required class="mt-0.5 shrink-0">
                    <span><strong>切結聲明：</strong>本人確認本表的貸款金額、項目與對保單相同，上傳文件皆屬實，如有不實願負相關責任。</span>
                </label>
                <div class="flex justify-end"><button type="submit" id="studentLoanSubmitBtn" class="w-full sm:w-auto bg-ukn-800 hover:bg-ukn-900 text-white font-bold rounded px-6 py-2.5 text-sm">📤 送出就學貸款申請</button></div>
            </form>`;
    }
    appsList.innerHTML = apps.length
        ? apps.map(a => appCard(a)).join('')
        : '<div class="p-4 text-center text-xs text-slate-500 bg-slate-50 rounded border border-slate-200">目前沒有就學貸款申請紀錄；到銀行對保後，填上方表單並上傳對保單即可送出。</div>';
}

async function submitStudentLoanForm(event) {
    event.preventDefault();
    const form = event.target;
    const btn = document.getElementById('studentLoanSubmitBtn');
    if (!form.querySelectorAll('input[name="loan_items"]:checked').length) { toast('請至少勾選一個貸款項目', 'error'); return; }
    const amount = Number(String(form.loan_amount.value).replace(/,/g, ''));
    if (!Number.isInteger(amount) || amount < 1000 || amount > 300000) { toast('貸款金額要在 1,000～300,000 元之間', 'error'); return; }
    for (const input of form.querySelectorAll('input[type=file]')) {
        const f = input.files[0];
        if (f && f.size > 5 * 1024 * 1024) { toast(`「${f.name}」超過 5 MB，請壓縮後再上傳`, 'error'); return; }
    }
    if (btn) { btn.disabled = true; btn.textContent = '送出中…'; }
    try {
        const res = await api('/api/applications/student-loan', { method: 'POST', body: new FormData(form) });
        toast(res.message || '就學貸款申請已送出');
        await Promise.all([loadStudentLoanPage(), typeof loadOnlineApps === 'function' ? loadOnlineApps() : null]);
    } catch (e) {
        toast(e.message, 'error');
        if (btn) { btn.disabled = false; btn.textContent = '📤 送出就學貸款申請'; }
    }
}

// 被退回後「修改後重新送出」：帶入上次填的資料 (檔案要重新選)
async function prefillStudentLoanFromApp(appId) {
    if (typeof switchTab === 'function' && currentTabId !== 'tab-studentloan') switchTab('tab-studentloan');
    await loadStudentLoanPage();
    const prev = (studentLoanConfigCache?.applications || []).find(a => a.id === appId)
        || (typeof onlineAppsCache !== 'undefined' ? (onlineAppsCache || []) : []).find(a => a.id === appId);
    const form = document.getElementById('studentLoanApplyForm');
    if (!prev || !prev.fields || !form) return;
    Object.entries(prev.fields).forEach(([k, v]) => {
        if (k === 'loan_items') {
            const picked = String(v).split('、');
            form.querySelectorAll('input[name="loan_items"]').forEach(c => { c.checked = picked.includes(c.value); });
            return;
        }
        const el = form.elements[k];
        if (el && el.type !== 'file' && el.type !== 'checkbox') el.value = v;
    });
    toast('已帶入先前填寫的資料，請重新上傳對保單與撥款通知書後送出');
    form.scrollIntoView({ behavior: 'smooth', block: 'start' });
}

if (typeof tabLoaders !== 'undefined') tabLoaders['tab-studentloan'] = loadStudentLoanPage;
