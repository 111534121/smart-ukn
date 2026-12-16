// 後台「問題反映與官網異動」分頁：admin.html / staff-admin.html / admin-core.html 共用。
// 1. 使用者在前台頁尾按「問題反映」送來的回報 (/api/admin/issue-reports)：改狀態、寫回覆 (回覆會出現在對方的通知中心)
// 2. 每週自動比對學校官網的規章 / 表單頁 (/api/admin/source-watch)：有新增或下架的檔案就列出來，處理完按「已處理」
// 載入時把分頁按鈕插在「搜尋回饋」後面、面板插在 panel-feedback 後面，三個頁面不用各複製一份 HTML。
// 依賴 admin-core.js 的 escapeHtml、showAdminToast、switchAdminCoreTab (要在 admin-core.js 之前載入)。

(function injectIssuesTab() {
    const feedbackBtn = document.getElementById('tabBtn-feedback');
    const feedbackPanel = document.getElementById('panel-feedback');
    if (!feedbackPanel || document.getElementById('panel-issues')) return;
    if (feedbackBtn && !document.getElementById('tabBtn-issues')) {
        const btn = feedbackBtn.cloneNode(true);
        btn.id = 'tabBtn-issues';
        btn.setAttribute('onclick', "switchAdminCoreTab('issues')");
        if (btn.dataset.tab) btn.dataset.tab = 'issues';
        if (btn.dataset.label) btn.dataset.label = '問題反映與官網異動';
        btn.classList.remove('col-span-2');
        const spans = btn.querySelectorAll('span span');
        if (spans.length >= 2) { spans[0].textContent = '📝'; spans[1].textContent = '問題反映與官網異動'; }
        else btn.textContent = '📝 問題反映與官網異動';
        feedbackBtn.after(btn);
    }

    const panel = document.createElement('div');
    panel.id = 'panel-issues';
    panel.className = 'hidden space-y-6';
    panel.innerHTML = `
        <section class="space-y-3">
            <div class="flex flex-wrap items-center justify-between gap-2">
                <div>
                    <h3 class="font-bold text-slate-900">使用者問題反映</h3>
                    <p class="text-xs text-slate-600">前台頁尾「📝 問題反映」送來的。改成「已處理」後，對方登入會在通知中心看到你的回覆。</p>
                </div>
                <select id="issueStatusFilter" onchange="loadAdminIssueReports()" class="border border-slate-300 rounded px-2 py-1.5 text-sm">
                    <option value="">全部狀態</option><option>待處理</option><option>處理中</option><option>已處理</option>
                </select>
            </div>
            <p id="issueCounts" class="text-xs text-slate-700"></p>
            <div class="overflow-x-auto rounded border border-slate-200">
                <table class="w-full text-left border-collapse text-xs sm:text-sm">
                    <thead><tr class="bg-slate-50 text-slate-700 border-b border-slate-200">
                        <th class="p-3">時間</th><th class="p-3">類型</th><th class="p-3">說明</th><th class="p-3">頁面 / 回報人</th><th class="p-3">狀態與回覆</th>
                    </tr></thead>
                    <tbody id="issueAdminTableBody" class="divide-y divide-slate-100 text-slate-800"></tbody>
                </table>
            </div>
        </section>
        <section class="space-y-3">
            <div class="flex flex-wrap items-center justify-between gap-2">
                <div>
                    <h3 class="font-bold text-slate-900">官網規章／表單異動</h3>
                    <p class="text-xs text-slate-600">每週自動比對學校官網上的規章與表單頁，有新增或下架的檔案會列在這裡，請確認本站資料要不要跟著改。</p>
                </div>
                <button type="button" onclick="runSourceWatchNow()" class="border border-slate-300 rounded px-3 py-1.5 text-sm hover:border-ukn-600">立刻檢查一次</button>
            </div>
            <p id="sourceWatchInfo" class="text-xs text-slate-700"></p>
            <div id="sourceWatchList" class="space-y-2"></div>
        </section>`;
    feedbackPanel.after(panel);
})();

async function adminIssuesFetch(url, opts = {}) {
    const res = await fetch(url, { credentials: 'include', ...opts });
    const data = await res.json().catch(() => ({}));
    if (!res.ok || data.status === 'error') throw new Error(data.message || '暫時無法載入，請稍後再試');
    return data;
}

const ISSUE_STATUS_STYLE = { '待處理': 'bg-rose-50 text-rose-800 border-rose-200', '處理中': 'bg-amber-50 text-amber-800 border-amber-200', '已處理': 'bg-emerald-50 text-emerald-800 border-emerald-200' };

async function loadAdminIssueReports() {
    const body = document.getElementById('issueAdminTableBody');
    if (!body) return;
    const status = document.getElementById('issueStatusFilter')?.value || '';
    let data;
    try { data = await adminIssuesFetch(`/api/admin/issue-reports${status ? `?status=${encodeURIComponent(status)}` : ''}`); }
    catch (e) { body.innerHTML = `<tr><td colspan="5" class="p-4 text-rose-700">${escapeHtml(e.message)}</td></tr>`; return; }
    const counts = data.counts || {};
    document.getElementById('issueCounts').textContent = Object.entries(counts).map(([k, v]) => `${k} ${v} 筆`).join(' · ');
    const items = data.data || [];
    body.innerHTML = items.length ? items.map(r => `
        <tr class="align-top">
            <td class="p-3 whitespace-nowrap">${escapeHtml(String(r.created_at || '').slice(0, 16))}</td>
            <td class="p-3 whitespace-nowrap">${escapeHtml(r.kind)}</td>
            <td class="p-3 min-w-[14rem]">
                <div class="whitespace-pre-wrap">${escapeHtml(r.description)}</div>
                ${r.screenshot_url ? `<a href="${escapeHtml(r.screenshot_url)}" target="_blank" rel="noopener" class="text-xs text-ukn-700 underline">看截圖</a>` : ''}
            </td>
            <td class="p-3 text-xs">
                <div>${escapeHtml(r.feature || '')}</div>
                <div class="text-slate-600 break-all">${escapeHtml(r.page || '')}</div>
                <div class="text-slate-600">${escapeHtml(r.reporter_name || '訪客')}${r.reporter_role ? `（${escapeHtml(r.reporter_role)}）` : ''}</div>
            </td>
            <td class="p-3 min-w-[13rem] space-y-1.5">
                <span class="inline-block border rounded px-2 py-0.5 text-xs ${ISSUE_STATUS_STYLE[r.status] || ''}">${escapeHtml(r.status)}</span>
                <select id="issueStatus-${Number(r.id)}" class="w-full border border-slate-300 rounded px-2 py-1 text-xs">
                    ${['待處理', '處理中', '已處理'].map(s => `<option ${s === r.status ? 'selected' : ''}>${s}</option>`).join('')}
                </select>
                <textarea id="issueNote-${Number(r.id)}" rows="2" maxlength="300" placeholder="回覆給回報人（選填）" class="w-full border border-slate-300 rounded px-2 py-1 text-xs">${escapeHtml(r.admin_note || '')}</textarea>
                <button type="button" onclick="saveAdminIssueReport(${Number(r.id)})" class="bg-ukn-800 hover:bg-ukn-900 text-white rounded px-3 py-1 text-xs">儲存</button>
            </td>
        </tr>`).join('') : '<tr><td colspan="5" class="p-4 text-center text-slate-600">目前沒有問題反映</td></tr>';
}

async function saveAdminIssueReport(id) {
    const status = document.getElementById(`issueStatus-${id}`).value;
    const admin_note = document.getElementById(`issueNote-${id}`).value;
    try {
        const data = await adminIssuesFetch(`/api/admin/issue-reports/${id}`, {
            method: 'PUT', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ status, admin_note })
        });
        showAdminToast(data.message || '已更新');
        loadAdminIssueReports();
    } catch (e) { showAdminToast(e.message, 'error'); }
}

async function loadSourceWatch() {
    const list = document.getElementById('sourceWatchList');
    if (!list) return;
    let data;
    try { data = await adminIssuesFetch('/api/admin/source-watch'); }
    catch (e) { list.innerHTML = `<p class="text-xs text-rose-700">${escapeHtml(e.message)}</p>`; return; }
    const info = document.getElementById('sourceWatchInfo');
    const parts = [data.last_run ? `上次檢查：${String(data.last_run).slice(0, 16)}` : '還沒檢查過（第一次會先記下目前官網的樣子，下週起才比得出異動）'];
    if (data.running) parts.push('正在檢查中，幾分鐘後重新整理');
    if (data.pages) parts.push(`監看 ${data.pages} 個官網頁面`);
    if (data.error_pages) parts.push(`${data.error_pages} 個頁面上次連不上（下次再試）`);
    info.textContent = parts.join(' · ');
    const changes = data.data || [];
    list.innerHTML = changes.length ? changes.map(c => {
        const removed = c.kind === '移除';
        return `
        <div class="rounded border ${removed ? 'border-rose-200 bg-rose-50/60' : 'border-sky-200 bg-sky-50/60'} p-3 text-sm flex flex-wrap items-start gap-2">
            <span class="text-xs font-bold ${removed ? 'text-rose-800' : 'text-sky-800'}">${removed ? '官網下架' : '官網新增'}</span>
            <div class="min-w-0 flex-1">
                <div class="font-semibold text-slate-900 break-words"><a href="${escapeHtml(c.href || '#')}" target="_blank" rel="noopener" class="hover:underline">${escapeHtml(c.text || c.href || '')}</a></div>
                <div class="text-xs text-slate-600 break-all">${escapeHtml([c.unit, c.sheet].filter(Boolean).join(' · '))} · 在 <a href="${escapeHtml(c.page || '#')}" target="_blank" rel="noopener" class="underline">這個官網頁面</a></div>
                <div class="text-xs text-slate-600">${escapeHtml(String(c.found_at || '').slice(0, 16))} 發現</div>
            </div>
            <span class="flex gap-1.5">
                <button type="button" onclick="markSourceChange('${escapeHtml(String(c.id))}', '已處理')" class="bg-ukn-800 text-white rounded px-3 py-1 text-xs">已處理</button>
                <button type="button" onclick="markSourceChange('${escapeHtml(String(c.id))}', '忽略')" class="border border-slate-300 rounded px-3 py-1 text-xs">忽略</button>
            </span>
        </div>`;
    }).join('') : '<p class="text-xs text-slate-600 bg-slate-50 border border-slate-200 rounded p-3">目前沒有待確認的官網異動。</p>';
}

async function runSourceWatchNow() {
    try {
        const data = await adminIssuesFetch('/api/admin/source-watch/run', { method: 'POST' });
        showAdminToast(data.message || '已開始檢查，大約需要幾分鐘');
        setTimeout(loadSourceWatch, 1500);
    } catch (e) { showAdminToast(e.message, 'error'); }
}

async function markSourceChange(id, status) {
    try {
        const data = await adminIssuesFetch(`/api/admin/source-watch/${encodeURIComponent(id)}`, {
            method: 'PUT', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ status })
        });
        showAdminToast(data.message || '已更新');
        loadSourceWatch();
    } catch (e) { showAdminToast(e.message, 'error'); }
}
