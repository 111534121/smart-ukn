// 後台「搜尋回饋紀錄」分頁：回答卡 👎 比較多的主題、常見搜尋按鈕的釘選與隱藏 (12/19 交辦二)
// 依賴 admin-core.js 的 escapeHtml、adminFetch、showAdminToast。只有次數，沒有是誰搜的。

let searchCardAdmin = null;

async function loadSearchCardAdmin() {
    const fb = document.getElementById('cardFeedbackBody'), pop = document.getElementById('popularAdminBody');
    if (!fb || !pop) return;
    try {
        const [feedback, popular] = await Promise.all([
            adminFetch('/api/admin/search-card/feedback'), adminFetch('/api/admin/search-card/popular')]);
        renderCardFeedback(fb, feedback.data);
        searchCardAdmin = popular.data;
        renderPopularAdmin(pop);
    } catch (e) {
        fb.innerHTML = `<tr><td colspan="4" class="p-3 text-rose-700">${escapeHtml(e.message)}</td></tr>`;
        pop.innerHTML = '';
    }
}

function renderCardFeedback(body, rows) {
    body.innerHTML = rows.length ? rows.map(r => `
        <tr><td class="p-3 font-semibold text-slate-900">${escapeHtml(r.topic)}</td><td class="p-3">${escapeHtml(r.type)}</td>
            <td class="p-3">${Number(r.up)}</td>
            <td class="p-3 ${r.down > r.up ? 'font-bold text-rose-700' : ''}">${Number(r.down)}</td></tr>`).join('')
        : '<tr><td colspan="4" class="p-3 text-slate-500">最近 30 天還沒有人按</td></tr>';
}

function renderPopularAdmin(box) {
    const btn = (g, act, key, text) => `<button type="button" data-group="${g}" data-act="${act}" data-key="${escapeHtml(key)}"
        class="rounded border border-slate-300 bg-white px-2 py-1 text-xs hover:bg-slate-100 whitespace-nowrap">${text}</button>`;
    box.innerHTML = searchCardAdmin.groups.map(g => {
        const count = Object.fromEntries(g.candidates.map(c => [c.key, c.count]));
        const names = Object.fromEntries([...searchCardAdmin.pinnable, ...g.candidates, ...g.defaults].map(c => [c.key, c.label]));
        const shown = new Set(g.buttons.map(b => b.key));
        const rest = g.candidates.filter(c => !shown.has(c.key) && !g.hidden.includes(c.key));
        const row = (label, note, actions) => `<li class="flex flex-wrap items-center justify-between gap-2 py-2">
            <span class="min-w-0 break-words text-slate-900">${escapeHtml(label)} <span class="text-xs text-slate-500">${note}</span></span>
            <span class="flex gap-1.5">${actions}</span></li>`;
        return `<section class="rounded border border-slate-200 p-3 space-y-2 min-w-0" data-popular-group="${g.group}">
            <h4 class="font-bold text-slate-900">${escapeHtml(g.name)}</h4>
            <ul class="divide-y divide-slate-100">${g.buttons.map(b => {
                const key = b.key || `default|${b.label}`, pinned = g.pinned.includes(key);
                const note = pinned ? '已釘選' : b.key ? `${count[key] || 0} 次` : '預設';
                return row(b.label, note, (pinned ? btn(g.group, 'unpin', key, '取消釘選') : b.key ? btn(g.group, 'pin', key, '釘選') : '') + btn(g.group, 'hide', key, '隱藏'));
            }).join('') || '<li class="py-2 text-slate-500">沒有按鈕</li>'}</ul>
            ${rest.length ? `<details><summary class="cursor-pointer text-xs text-slate-600">其他有人搜的 (${rest.length})</summary><ul class="divide-y divide-slate-100">${rest.map(c =>
                row(c.label, `${c.count} 次`, btn(g.group, 'pin', c.key, '釘選') + btn(g.group, 'hide', c.key, '隱藏'))).join('')}</ul></details>` : ''}
            ${g.hidden.length ? `<p class="text-xs font-semibold text-slate-600">已隱藏</p><ul class="divide-y divide-slate-100">${g.hidden.map(k =>
                row(names[k] || k, '', btn(g.group, 'unhide', k, '恢復'))).join('')}</ul>` : ''}
            <label class="flex items-center gap-2 text-xs text-slate-600"><span class="shrink-0">加釘選</span>
                <select data-group="${g.group}" class="flex-1 min-w-0 border border-slate-300 rounded px-2 py-1.5 bg-white">
                    <option value="">選主題</option>${searchCardAdmin.pinnable.filter(p => !g.pinned.includes(p.key) && (g.group !== 'visitor' || p.public)).map(p =>
                        `<option value="${escapeHtml(p.key)}">${escapeHtml(p.label)}</option>`).join('')}</select></label>
        </section>`;
    }).join('');
    box.querySelectorAll('button[data-act]').forEach(b => b.addEventListener('click', () => savePopularOverride(b.dataset.group, b.dataset.act, b.dataset.key)));
    box.querySelectorAll('select[data-group]').forEach(s => s.addEventListener('change', () => { if (s.value) savePopularOverride(s.dataset.group, 'pin', s.value); }));
}

async function savePopularOverride(group, act, key) {
    const g = searchCardAdmin.groups.find(x => x.group === group);
    let pinned = g.pinned.filter(k => k !== key), hidden = g.hidden.filter(k => k !== key);
    if (act === 'pin') pinned = [...pinned, key];
    if (act === 'hide') hidden = [...hidden, key];
    try {
        const res = await adminFetch('/api/admin/search-card/popular', { method: 'PUT', body: JSON.stringify({ group, pinned, hidden }) });
        searchCardAdmin = res.data;
        renderPopularAdmin(document.getElementById('popularAdminBody'));
        showAdminToast('已儲存');
    } catch (e) { /* adminFetch 已顯示錯誤 */ }
}
