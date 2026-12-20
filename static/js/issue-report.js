// 問題反映：頁尾與手機 ☰ 選單裡的「問題反映」按鈕 → 選類型、寫說明、可附截圖，自動帶上目前頁面與功能名稱。
// 送到 /api/campus/issue-reports；登入的人處理完會在通知中心看到 (index.html 的 buildNotifications 讀 issueReportsMine)。
// 依賴 index.html 的 escapeHtml、campus-shell.js 的 FEATURES / currentTabId (沒有也能用)。

let issueReportsMine = [];

function issueCurrentFeature() {
    const tab = typeof currentTabId !== 'undefined' ? currentTabId : '';
    const f = typeof FEATURES !== 'undefined' ? FEATURES.find(x => x.tab === tab) : null;
    return f ? f.name : (tab === 'tab-home' || !tab ? '首頁' : tab);
}

function openIssueReport(feature) {
    let dlg = document.getElementById('issueReportDialog');
    if (!dlg) {
        dlg = document.createElement('dialog');
        dlg.id = 'issueReportDialog';
        dlg.className = 'rounded-lg p-0 w-[min(92vw,30rem)] shadow-2xl';
        dlg.innerHTML = `
            <form id="issueReportForm" class="p-5 space-y-3 text-sm" onsubmit="submitIssueReport(event)">
                <div class="flex items-center justify-between">
                    <h3 class="font-bold text-slate-900 text-base">問題反映</h3>
                    <button type="button" onclick="document.getElementById('issueReportDialog').close()" class="text-slate-500 text-xl leading-none px-1" aria-label="關閉">&times;</button>
                </div>
                <p id="issueReportWhere" class="text-xs text-slate-600"></p>
                <label class="block"><span class="block text-xs font-semibold text-slate-700 mb-1">問題類型 *</span>
                    <select name="kind" required class="w-full border border-slate-300 rounded px-3 py-2 bg-white">
                        <option value="">請選擇</option><option>資料有誤</option><option>資料過期</option><option>功能壞掉</option><option>建議</option>
                    </select></label>
                <label class="block"><span class="block text-xs font-semibold text-slate-700 mb-1">說明 *</span>
                    <textarea name="description" required minlength="4" maxlength="1000" rows="4" class="w-full border border-slate-300 rounded px-3 py-2"
                        placeholder="例如：獎學金的截止日期是去年的"></textarea></label>
                <label class="block"><span class="block text-xs font-semibold text-slate-700 mb-1">截圖（選填，PNG／JPG）</span>
                    <input type="file" name="screenshot" accept="image/png,image/jpeg,image/webp" class="w-full text-xs"></label>
                <p id="issueReportMsg" class="text-xs" role="status"></p>
                <div class="text-right"><button class="bg-ukn-800 hover:bg-ukn-900 text-white font-bold rounded px-5 py-2">送出</button></div>
            </form>`;
        document.body.appendChild(dlg);
    }
    const form = dlg.querySelector('form');
    form.reset();
    // 自動帶入目前頁面網址 (單頁網站另外補上目前分頁，管理端才知道是哪個畫面)
    const tabId = (typeof currentTabId !== 'undefined' && currentTabId) ? currentTabId : '';
    const url = location.href.split('#')[0] + (location.hash || (tabId ? `#${tabId}` : ''));
    form.dataset.page = url.slice(0, 200);
    form.dataset.feature = feature || issueCurrentFeature();
    dlg.querySelector('#issueReportWhere').textContent = `會一起送出：目前在「${form.dataset.feature}」`;
    dlg.querySelector('#issueReportMsg').textContent = '';
    dlg.showModal();
}

async function submitIssueReport(event) {
    event.preventDefault();
    const form = event.target;
    const msg = form.querySelector('#issueReportMsg');
    const btn = form.querySelector('button:not([type])');
    const body = new FormData(form);
    body.append('page', form.dataset.page || '');
    body.append('feature', form.dataset.feature || '');
    btn.disabled = true;
    try {
        const res = await fetch('/api/campus/issue-reports', { method: 'POST', body, credentials: 'include' });
        const data = await res.json().catch(() => ({}));
        if (!res.ok) throw new Error(data.message || '暫時無法送出，請稍後再試');
        msg.className = 'text-xs text-emerald-700';
        msg.textContent = data.message;
        setTimeout(() => document.getElementById('issueReportDialog')?.close(), 1500);
        loadMyIssueReports();
    } catch (e) {
        msg.className = 'text-xs text-rose-700';
        msg.textContent = e.message;
    } finally {
        btn.disabled = false;
    }
}

// 通知中心用：自己回報過、已經處理完的
async function loadMyIssueReports() {
    if (typeof currentUser === 'undefined' || !currentUser.role || currentUser.role === '訪客') { issueReportsMine = []; return; }
    try {
        const res = await fetch('/api/campus/issue-reports/mine', { credentials: 'include' });
        issueReportsMine = res.ok ? ((await res.json()).data || []) : [];
    } catch (e) { issueReportsMine = []; }
    if (typeof renderNotifications === 'function') renderNotifications();
}
