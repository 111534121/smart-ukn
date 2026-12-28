// 行政人員後台 (staff-admin、admin)：資管科科助的「實習志願彙整」與「實習單位管理」
// 科助登入後直接到後台、進不了前台「專題審查與實習」，所以後台也放一份。API 見 im_projects (/api/internship/summary、/sites)
// 依賴 admin-core.js 的 escapeHtml、showAdminToast
(function () {
    const esc = s => escapeHtml(String(s ?? ''));
    const toastMsg = (m, t) => (typeof showAdminToast === 'function' ? showAdminToast(m, t) : alert(m));
    const btn = 'bg-ukn-800 hover:bg-ukn-900 text-white text-sm font-bold rounded px-4 py-2';
    const ghost = 'border border-slate-300 hover:border-ukn-500 text-slate-700 text-sm rounded px-3 py-1.5';
    const input = 'w-full border border-slate-300 rounded px-2.5 py-2 text-sm min-w-0';
    const FIELDS = [['name', '單位名稱', 60, true], ['role', '實習職缺', 40, true], ['city', '地區', 40], ['slots', '名額', 2],
        ['period', '實習期間', 40], ['hours', '上班時間', 40], ['address', '地址', 80], ['contact', '聯絡窗口', 60], ['requirements', '條件', 200], ['description', '工作內容', 300]];
    let sites = [], editing = null, source = null;
    const TBA = '依科辦公告';  // 官網一覽表沒寫名額、地區 → 留空就顯示這句
    // 12/27：科辦端名額沒填顯示「未設定」(學生端維持「依科辦公告」)，彙整表裡可以直接填
    const UNSET = '未設定';
    const slotsText = s => (s.slots ? `${Number(s.slots)} 名` : UNSET);
    function slotInput(x) {
        if (x.retired) return `<span class="text-slate-500 text-[11px]">${x.slots ? Number(x.slots) : UNSET}</span>`;
        return `<input type="number" min="1" max="50" inputmode="numeric" value="${x.slots ? Number(x.slots) : ''}" placeholder="${UNSET}" aria-label="${esc(x.name)} 名額"
            data-old="${x.slots ? Number(x.slots) : ''}" onchange="InternshipAdmin.saveSlots('${esc(x.id)}', this)" class="w-16 border border-slate-300 rounded px-1.5 py-1 text-center text-xs tabular-nums placeholder:text-slate-400 placeholder:text-[11px]">`;
    }
    async function saveSlots(id, el) {
        const raw = el.value.trim(), slots = raw ? Number(raw) : null;
        if (slots !== null && (!Number.isInteger(slots) || slots < 1 || slots > 50)) { toastMsg('名額要在 1–50 之間，沒公告就留空', 'error'); el.value = el.dataset.old; return; }
        try {
            await call(`/api/internship/sites/${encodeURIComponent(id)}`, { method: 'PUT', body: { slots } });
            el.dataset.old = raw; toastMsg(slots ? `名額已更新為 ${slots} 名` : '名額已清空 (未設定)', 'success');
            const site = sites.find(s => s.id === id); if (site) site.slots = slots;
        } catch (e) { toastMsg(e.message, 'error'); el.value = el.dataset.old; }
    }

    async function call(url, opts = {}) {
        const res = await fetch(url, { method: opts.method || 'GET', headers: opts.body ? { 'Content-Type': 'application/json' } : {},
            body: opts.body ? JSON.stringify(opts.body) : undefined, credentials: 'same-origin' });
        const data = await res.json().catch(() => ({}));
        if (!res.ok) throw new Error(data.message || `操作失敗 (${res.status})`);
        return data;
    }

    async function load() {
        const box = document.getElementById('adminInternshipBody');
        if (!box) return;
        box.innerHTML = '<p class="text-sm text-slate-500">載入中…</p>';
        try {
            // 12/27 實習志願彙整只有資管科科助看得到：其他處室的行政人員不打 API (不然 403)，改顯示說明
            const me = await fetch('/api/auth/me').then(r => r.json()).catch(() => ({}));
            const imStaff = !!me.user?.im_staff;
            const [sum, st, projAdv, projRes] = await Promise.all([
                imStaff ? call('/api/internship/summary') : Promise.resolve(null),
                call('/api/internship/sites'),
                call('/api/projects/advising').catch(() => ({ data: null })),
                call('/api/projects/results').catch(() => ({ data: null })),
            ]);
            sites = st.data.sites; source = st.data.source || null;
            box.innerHTML = (sum ? summaryHtml(sum.data)
                : '<div class="rounded border border-slate-200 bg-slate-50 px-4 py-3 text-sm text-slate-600 mb-4">實習志願彙整只開放資管科科辦查看；下面可以看實習單位清單與專題進度。</div>')
                + sitesHtml() + projectsOverviewHtml(projAdv.data, projRes.data);
        } catch (e) {
            box.innerHTML = `<p class="text-sm text-rose-700">${esc(e.message)}</p>`;
        }
    }

    function projectsOverviewHtml(adv, res) {
        if (!adv && !res) return '';
        const tone = { '未開放': 'bg-slate-50 text-slate-500 border-slate-200', '待送件': 'bg-sky-50 text-sky-800 border-sky-200',
            '審查中': 'bg-amber-50 text-amber-900 border-amber-300', '已通過': 'bg-emerald-50 text-emerald-800 border-emerald-300',
            '已退回': 'bg-rose-50 text-rose-800 border-rose-300', '待確認': 'bg-amber-50 text-amber-900 border-amber-300',
            '已確認': 'bg-emerald-50 text-emerald-800 border-emerald-300', '已婉拒': 'bg-rose-50 text-rose-800 border-rose-300' };
        const chip = s => `<span class="inline-block text-[11px] border rounded px-1.5 py-0.5 ${tone[s] || ''}">${esc(s)}</span>`;
        const stagesHtml = res ? `<div class="grid grid-cols-1 md:grid-cols-3 gap-2">${res.stages.map(r => `
            <div class="rounded border border-slate-200 p-3 space-y-1.5">
                <div class="flex items-center justify-between gap-2 text-sm"><b class="text-slate-900">${esc(r.stage)}</b>
                    <span class="text-xs text-slate-700">${r.passed}／${r.total} 組通過（${r.rate}%）${r.reviewing ? ` · 審查中 ${r.reviewing}` : ''}</span></div>
                <div class="h-1.5 rounded bg-slate-100 overflow-hidden"><div class="h-full bg-emerald-600" style="width:${Math.min(100, Number(r.rate) || 0)}%"></div></div>
                ${res.can_announce ? `<button type="button" onclick="InternshipAdmin.announceProject('${esc(r.key)}', '${esc(r.stage)}')" class="${ghost} text-xs py-1">公告${esc(r.stage)}結果</button>` : ''}
            </div>`).join('')}</div>` : '';
        const teams = (adv && adv.teams) || [];
        const teamsHtml = teams.length ? `<div class="overflow-x-auto"><table class="w-full min-w-[540px] text-xs border-collapse">
            <thead><tr class="bg-slate-50 text-slate-600"><th class="p-1.5 text-left">組別 / 題目</th><th class="p-1.5 text-left">指導老師</th>
                <th class="p-1.5">題目初審</th><th class="p-1.5">期中審查</th><th class="p-1.5">期末審查</th></tr></thead>
            <tbody>${teams.map(t => `<tr class="border-t border-slate-100">
                <td class="p-1.5"><b class="text-slate-900">${esc(t.name)}</b>${t.topic ? `<div class="text-slate-600">${esc(t.topic)}</div>` : ''}
                    <div class="text-[11px] text-slate-400">${(t.members || []).map(m => esc(m.name)).join('、')}</div></td>
                <td class="p-1.5 whitespace-nowrap">${esc(t.advisor)} ${chip(t.advisor_status)}</td>
                ${(t.stages || []).map(s => `<td class="p-1.5 text-center whitespace-nowrap">${chip(s.status)}</td>`).join('')}
            </tr>`).join('')}</tbody></table></div>` : '<p class="text-xs text-slate-500">目前還沒有專題組別。</p>';
        return `<section class="bg-white rounded border border-slate-200 p-4 space-y-3 min-w-0 mt-4">
            <div class="flex flex-wrap items-center justify-between gap-2">
                <h3 class="font-bold text-slate-900">資管科專題審查進度總覽（與老師端即時同步）</h3>
                <span class="text-xs text-slate-500">共 ${teams.length} 組 · 審查由各組指導老師處理</span>
            </div>
            ${stagesHtml}${teamsHtml}
        </section>`;
    }

    async function announceProject(stage, name) {
        if (!confirm(`確定公告「${name}」結果並通知全部專題組員嗎？`)) return;
        try { const r = await call('/api/projects/results/announce', { method: 'POST', body: { stage } }); toastMsg(r.message); load(); }
        catch (e) { toastMsg(e.message, 'error'); }
    }

    function summaryHtml(d) {
        const head = Array.from({ length: 5 }, (_, i) => `<th class="p-1.5 font-semibold whitespace-nowrap">第${i + 1}</th>`).join('');
        return `<section class="bg-white rounded border border-slate-200 p-4 space-y-3 min-w-0">
            <div class="flex flex-wrap items-center justify-between gap-2">
                <h3 class="font-bold text-slate-900">實習志願彙整（導師已同意）</h3>
                <a href="/api/internship/summary.csv" class="${ghost} text-xs">下載彙整表 (CSV)</a></div>
            <p class="text-sm text-slate-700">已收到 <b>${d.students.length}</b> 位${d.waiting_advisor ? `，另有 ${Number(d.waiting_advisor)} 位還在等導師看` : ''}。流程：學生送出志願 → 班導同意 → 進到這裡。</p>
            <div class="overflow-x-auto"><table class="w-full min-w-[480px] text-xs border-collapse">
                <thead><tr class="bg-slate-50 text-slate-600"><th class="p-1.5 text-left">實習單位｜職缺</th><th class="p-1.5">名額</th>${head}</tr></thead>
                <tbody>${d.sites.map(x => `<tr class="border-t border-slate-100"><td class="p-1.5 break-words">${esc(x.name)}<span class="text-slate-500">｜${esc(x.role)}</span>${x.retired ? '<span class="text-amber-800">（已下架）</span>' : ''}</td>
                    <td class="p-1 text-center">${slotInput(x)}</td>${x.ranks.map(n => `<td class="p-1.5 text-center tabular-nums ${n ? 'font-bold text-slate-900' : 'text-slate-300'}">${n}</td>`).join('')}</tr>`).join('')}</tbody></table></div>
            ${d.students.length ? `<ul class="space-y-1.5">${d.students.map(r => `<li class="rounded border border-slate-200 px-2.5 py-2 text-xs min-w-0 break-words">
                <b class="text-slate-900">${esc(r.name)}</b> <span class="font-mono text-slate-500">${esc(r.student_id)}</span> ${esc(r.class)} · ${r.choices.map((c, i) => `${i + 1}.${esc(c)}`).join('　')}
                <span class="block text-slate-500">導師 ${esc(r.advisor_name)} 同意 ${esc(r.forwarded_at)}${r.advisor_comment ? `：${esc(r.advisor_comment)}` : ''}${r.has_resume ? '' : ' · 還沒上傳履歷'}</span></li>`).join('')}</ul>`
                : '<p class="text-sm text-slate-500">還沒有導師同意的志願。</p>'}
        </section>`;
    }

    function sitesHtml() {
        const x = editing === null ? null : (sites.find(s => s.id === editing) || {});
        const form = x === null ? '' : `<form onsubmit="InternshipAdmin.save(event)" class="rounded border border-ukn-200 bg-ukn-50/40 p-3 grid grid-cols-1 sm:grid-cols-2 gap-2.5">
            <div class="sm:col-span-2 font-semibold text-slate-900">${editing ? `修改：${esc(x.name)}` : '新增實習單位'}</div>
            ${FIELDS.map(([k, label, max, req]) => `<label class="block text-sm font-semibold text-slate-700 min-w-0 ${k === 'requirements' || k === 'description' ? 'sm:col-span-2' : ''}">${label}${req ? ' <span class="text-rose-700">*</span>' : ''}
                ${k === 'requirements' || k === 'description' ? `<textarea name="${k}" rows="2" maxlength="${max}" class="${input} mt-1 font-normal">${esc(x[k] || '')}</textarea>`
                : `<input name="${k}" ${k === 'slots' ? 'type="number" min="1" max="50"' : `maxlength="${max}"`} ${req ? 'required' : ''} value="${esc(x[k] ?? '')}" class="${input} mt-1 font-normal">`}</label>`).join('')}
            <div class="sm:col-span-2 flex justify-end gap-2"><button type="button" onclick="InternshipAdmin.edit(null)" class="${ghost}">取消</button><button class="${btn}">儲存</button></div></form>`;
        return `<section data-tour="intern-sites" class="bg-white rounded border border-slate-200 p-4 space-y-3 min-w-0 mt-4">
            <div class="flex flex-wrap items-center justify-between gap-2"><h3 class="font-bold text-slate-900">實習單位管理</h3>
                <button type="button" onclick="InternshipAdmin.edit('')" class="${btn}">新增實習單位</button></div>
            <p class="text-xs text-slate-600 break-words">學生在「實習志願序」看到的就是這份；預設是${source && source.url ? `<a href="${esc(source.url)}" target="_blank" rel="noopener" class="text-ukn-700 underline">${esc(source.name)}</a>` : '資管科官網'}「實習合作單位一覽表」的單位。名額可以直接在上面彙整表裡填 (改完離開欄位就存)；名額、地區沒公告就留空，這裡顯示「未設定」，學生看到「依科辦公告」。已經有學生填進志願的單位不能刪，可以改內容。</p>
            ${form}
            <ul class="space-y-1.5">${sites.map(s => `<li class="flex flex-wrap items-center justify-between gap-2 rounded border border-slate-200 px-2.5 py-2 text-sm min-w-0">
                <span class="min-w-0 break-words"><b>${esc(s.name)}</b> <span class="text-xs text-slate-500">${esc(s.role)} · ${esc(s.city || TBA)} · 名額 ${slotsText(s)} · ${Number(s.first_choice_count || 0)} 人填第一志願${s.retired ? ' · 已下架' : ''}</span></span>
                <span class="flex gap-1.5 shrink-0"><button type="button" onclick="InternshipAdmin.edit('${esc(s.id)}')" class="${ghost} text-xs">修改</button>
                <button type="button" onclick="InternshipAdmin.remove('${esc(s.id)}')" class="border border-rose-300 text-rose-700 hover:bg-rose-50 text-xs rounded px-3 py-1.5">刪除</button></span></li>`).join('')}</ul>
        </section>`;
    }

    function rerenderSites() {
        const box = document.getElementById('adminInternshipBody');
        const old = box && box.querySelectorAll('section')[1];
        if (old) old.outerHTML = sitesHtml();
    }
    function edit(id) { editing = id; rerenderSites(); }
    async function save(ev) {
        ev.preventDefault();
        const f = ev.target, body = {};
        FIELDS.forEach(([k]) => { body[k] = k === 'slots' ? (f[k].value.trim() ? Number(f[k].value) : null) : f[k].value.trim(); });
        if (body.slots !== null && (!Number.isInteger(body.slots) || body.slots < 1 || body.slots > 50)) { toastMsg('名額要在 1–50 之間，沒公告就留空', 'error'); return; }
        try {
            const r = await call(editing ? `/api/internship/sites/${encodeURIComponent(editing)}` : '/api/internship/sites', { method: editing ? 'PUT' : 'POST', body });
            toastMsg(r.message); editing = null; load();
        } catch (e) { toastMsg(e.message, 'error'); }
    }
    async function remove(id) {
        const s = sites.find(x => x.id === id);
        if (!s || !confirm(`確定要刪除「${s.name}」嗎？`)) return;
        try { const r = await call(`/api/internship/sites/${encodeURIComponent(id)}`, { method: 'DELETE' }); toastMsg(r.message); load(); }
        catch (e) { toastMsg(e.message, 'error'); }
    }

    window.InternshipAdmin = { load, edit, save, remove, announceProject, saveSlots };
})();
