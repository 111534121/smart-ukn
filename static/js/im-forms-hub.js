// 資管科表單總覽：科網 17 張表單 (實習 8、專題 9)。12/21 專題、實習分開：
//   「專題審查」分頁 #imFormsHub (data-group="專題") 只放專題 9 張，「實習志願與履歷」分頁 #imFormsHubIntern 只放實習 8 張
//   - 甜甜圈圖：17 張各用哪種方式辦 (線上填寫簽核／專題實習系統／參考文件)
//   - 長條圖：我 (學生、家長) 7 張線上表單的申請進度
//   - 兩條時間軸：實習、專題照科網編號排，每張一個圖示＋按鈕
// 資料：/api/checklists (前台清單，已去掉「01.」並帶 online.mode / online.group)、/api/applications/mine
// 依賴 campus-shell.js (api、escapeHtml、tabLoaders、currentUser)、applications.js (openApplyModal)
(function () {
    const esc = s => escapeHtml(String(s ?? ''));
    // 處理方式：圖示、名稱、顏色 (顏色一律搭配文字與數字，不靠顏色辨識)
    const MODES = {
        form: { icon: '📝', name: '線上填寫・逐關簽核', short: '線上填寫', color: '#1d4ed8' },
        projects: { icon: '🧑‍💻', name: '在下方系統辦', short: '本頁系統', color: '#0f766e' },
        reference: { icon: '📘', name: '參考文件，下載照做', short: '參考文件', color: '#94a3b8' },
    };
    // 申請狀態 (狀態色只用在進度，搭配文字)
    const STATES = [
        { key: '已完成', color: '#15803d' },
        { key: '審核中', color: '#d97706' },
        { key: '已退回', color: '#be123c' },
        { key: '還沒申請', color: '#e2e8f0' },
    ];
    const STATE_CHIP = {
        '已完成': 'bg-emerald-50 text-emerald-800 border-emerald-300',
        '審核中': 'bg-amber-50 text-amber-900 border-amber-300',
        '已退回': 'bg-rose-50 text-rose-800 border-rose-300',
    };

    // 分頁 → 表單總覽區塊、下方系統區塊
    const HOSTS = {
        '專題': { hub: 'imFormsHub', body: 'projectsBody', icon: '🎓', system: '專題系統' },
        '實習': { hub: 'imFormsHubIntern', body: 'internshipBody', icon: '🏢', system: '實習系統' },
    };

    async function loadImFormsHub(group = '專題') {
        const conf = HOSTS[group];
        const el = conf && document.getElementById(conf.hub);
        if (!el) return;
        try {
            const student = typeof currentUser !== 'undefined' && currentUser && currentUser.role === '學生';
            const [list, mine, proj] = await Promise.all([
                api('/api/checklists'),
                api('/api/applications/mine').catch(() => ({ data: [] })),
                group === '專題' && student ? api('/api/projects/mine').catch(() => null) : null,
            ]);
            const items = (list.data || []).filter(c => c.online && c.online.group === group);
            if (!items.length) { el.innerHTML = ''; return; }
            render(el, items, mine.data || [], group, student && group === '專題' ? (proj?.data?.team || null) : undefined);
        } catch (e) {
            el.innerHTML = `<p class="text-sm text-rose-700">${esc(e.message)}</p>`;
        }
    }

    // 每張表單我最新一筆申請的狀態 (撤回的不算)
    function latestStatus(apps) {
        const map = {};
        for (const a of apps) {
            if (a.status === '已撤回') continue;
            const id = Number(a.item_id);
            if (!map[id] || Number(a.id) > Number(map[id].id)) map[id] = a;
        }
        return map;
    }

    // 12/28「進度不會跑」：在下方專題系統辦的 4 張 (指導、初審、期中、期末) 也算進度，依我這組在專題系統的狀態
    function stageState(st) {
        if (!st || ['未開放', '待送件', '草稿', ''].includes(st)) return '還沒申請';
        if (['已通過', '不需複評'].includes(st)) return '已完成';
        if (st.includes('退回') || st === '未通過') return '已退回';
        return '審核中';
    }
    function projectStatus(items, team) {
        const map = {};
        if (!team) return map;
        const stage = k => (team.stages || []).find(s => s.key === k)?.status || '';
        for (const c of items) {
            if (c.online.mode !== 'projects') continue;
            const t = `${c.business_name} ${c.online.label || ''}`;
            let st;
            if (/指導/.test(t)) st = team.advisor_status === '已確認' ? '已完成' : /退回|拒絕/.test(team.advisor_status || '') ? '已退回' : '審核中';
            else if (/初審/.test(t)) st = stage('proposal') === '未通過' ? stageState(stage('recheck')) : stageState(stage('proposal'));
            else if (/期中/.test(t)) st = stageState(stage('midterm'));
            else if (/期末/.test(t)) st = stageState(stage('final'));
            if (st && st !== '還沒申請') map[Number(c.item_id)] = { status: st };
        }
        return map;
    }

    // ---------- 圖表 ----------
    function donut(counts, total, group) {
        const R = 42, C = 2 * Math.PI * R, gap = 2;
        let offset = 0;
        const arcs = Object.entries(MODES).map(([k, m]) => {
            const n = counts[k] || 0;
            if (!n) return '';
            const len = (n / total) * C;
            const seg = `<circle cx="60" cy="60" r="${R}" fill="none" stroke="${m.color}" stroke-width="16"
                stroke-dasharray="${Math.max(len - gap, 0)} ${C}" stroke-dashoffset="${-offset}" transform="rotate(-90 60 60)">
                <title>${m.short}：${n} 張</title></circle>`;
            offset += len;
            return seg;
        }).join('');
        return `<svg viewBox="0 0 120 120" class="w-28 h-28 shrink-0" role="img" aria-label="${group} ${total} 張表單的辦理方式">
            <circle cx="60" cy="60" r="${R}" fill="none" stroke="#f1f5f9" stroke-width="16"/>${arcs}
            <text x="60" y="58" text-anchor="middle" class="fill-slate-900" style="font-size:22px;font-weight:700">${total}</text>
            <text x="60" y="76" text-anchor="middle" class="fill-slate-500" style="font-size:10px">張表單</text></svg>`;
    }

    function legend(counts, group) {
        return `<ul class="space-y-1.5 text-sm min-w-0">${Object.entries(MODES).map(([k, m]) => `
            <li class="flex items-center gap-2"><span class="inline-block w-3 h-3 rounded-sm shrink-0" style="background:${m.color}"></span>
                <span class="text-slate-700">${m.icon} ${k === 'projects' ? HOSTS[group].system : m.short}</span><b class="ml-auto text-slate-900 tabular-nums">${counts[k] || 0}</b></li>`).join('')}</ul>`;
    }

    function progressBar(stateCounts, total) {
        const segs = STATES.filter(s => stateCounts[s.key]).map(s => `<div title="${s.key}：${stateCounts[s.key]} 張"
            style="width:${(stateCounts[s.key] / total) * 100}%;background:${s.color}" class="h-full first:rounded-l last:rounded-r"></div>`).join('');
        return `<div class="flex h-4 gap-[2px] rounded overflow-hidden bg-slate-100" role="img"
                aria-label="${STATES.map(s => `${s.key} ${stateCounts[s.key] || 0} 張`).join('、')}">${segs}</div>
            <ul class="flex flex-wrap gap-x-4 gap-y-1 text-xs text-slate-600 mt-2">${STATES.map(s => `
                <li class="flex items-center gap-1.5"><span class="inline-block w-2.5 h-2.5 rounded-sm border border-slate-300" style="background:${s.color}"></span>${s.key}
                <b class="text-slate-900 tabular-nums">${stateCounts[s.key] || 0}</b></li>`).join('')}</ul>`;
    }

    // ---------- 時間軸 ----------
    function actionBtn(c) {
        const m = c.online.mode;
        const body = (HOSTS[c.online.group] || HOSTS['專題']).body;
        if (m === 'form') {
            return `<button type="button" onclick="openApplyModal(${Number(c.item_id)})"
                class="bg-ukn-800 hover:bg-ukn-900 text-white text-xs font-bold px-3 py-1.5 rounded whitespace-nowrap">線上申請</button>`;
        }
        if (m === 'projects') {
            return `<button type="button" onclick="document.getElementById('${body}')?.scrollIntoView({behavior:'smooth'})"
                class="border border-teal-600 text-teal-800 hover:bg-teal-50 text-xs font-bold px-3 py-1.5 rounded whitespace-nowrap">到下方辦理 ↓</button>`;
        }
        return c.form_download_url
            ? `<a href="${esc(c.form_download_url)}" target="_blank" rel="noopener"
                class="border border-slate-300 hover:border-ukn-500 text-slate-700 text-xs font-semibold px-3 py-1.5 rounded whitespace-nowrap">下載範本</a>`
            : '';
    }

    function timeline(title, icon, rows, status) {
        return `<section class="bg-white rounded border border-slate-200 p-4 sm:p-5 min-w-0">
            <h3 class="font-bold text-slate-900 text-base mb-3">${icon} ${title} <span class="text-xs font-normal text-slate-500">${rows.length} 張</span></h3>
            <ol class="relative border-l-2 border-slate-200 ml-3 space-y-3">${rows.map((c, i) => {
                const m = MODES[c.online.mode];
                const st = status[Number(c.item_id)];
                const chip = st ? `<span class="text-[11px] border rounded px-1.5 py-0.5 ${STATE_CHIP[st.status] || ''}">${esc(st.status)}</span>` : '';
                return `<li class="pl-5 relative">
                    <span class="absolute -left-[15px] top-0.5 w-7 h-7 rounded-full bg-white border-2 flex items-center justify-center text-sm"
                        style="border-color:${m.color}" title="${m.name}">${m.icon}</span>
                    <div class="flex flex-wrap items-center gap-2 justify-between">
                        <div class="min-w-0">
                            <div class="text-sm font-semibold text-slate-900"><span class="text-slate-400 tabular-nums mr-1">${i + 1}</span>${esc(c.business_name)} ${chip}</div>
                            <div class="text-[11px] text-slate-500">${c.online.mode === 'projects' ? (HOSTS[c.online.group] || HOSTS['專題']).system : m.short} · ${esc(c.online.mode === 'form' ? '線上逐關簽核' : c.online.label)}</div>
                        </div>
                        ${actionBtn(c)}
                    </div></li>`;
            }).join('')}</ol></section>`;
    }

    function render(el, items, apps, group, team) {
        const counts = {};
        items.forEach(c => { counts[c.online.mode] = (counts[c.online.mode] || 0) + 1; });
        const status = { ...latestStatus(apps), ...projectStatus(items, team) };
        // 學生的進度：線上填寫 + 專題系統辦的那幾張 (都要辦)；參考文件不用繳，不算
        const onlineForms = items.filter(c => c.online.mode === 'form' || (team !== undefined && c.online.mode === 'projects'));
        const stateCounts = {};
        onlineForms.forEach(c => {
            const k = status[Number(c.item_id)]?.status || '還沒申請';
            stateCounts[k] = (stateCounts[k] || 0) + 1;
        });
        const isStudentSide = currentUser && ['學生', '家長'].includes(currentUser.role);
        const done = stateCounts['已完成'] || 0;

        el.innerHTML = `
            <section class="bg-white rounded border border-slate-200 p-4 sm:p-5 min-w-0">
                <div class="flex flex-wrap items-end justify-between gap-2 mb-4">
                    <div>
                        <h3 class="font-bold text-slate-900 text-base">📂 資管科${group}表單</h3>
                        <p class="text-xs text-slate-500">科網的${group}表單都集中在這裡，不用再印出來跑簽名。</p>
                    </div>
                </div>
                <div class="grid gap-5 md:grid-cols-2">
                    <div class="flex items-center gap-4 min-w-0">
                        ${donut(counts, items.length, group)}
                        <div class="flex-1 min-w-0">
                            <div class="text-xs font-bold text-slate-600 mb-2">辦理方式</div>
                            ${legend(counts, group)}
                        </div>
                    </div>
                    <div class="min-w-0">
                        <div class="flex items-baseline justify-between mb-2">
                            <div class="text-xs font-bold text-slate-600">${isStudentSide ? '我的表單進度' : '線上表單'}</div>
                            ${isStudentSide ? `<div class="text-sm"><b class="text-2xl text-slate-900 tabular-nums">${done}</b><span class="text-slate-500"> / ${onlineForms.length} 已完成</span></div>` : ''}
                        </div>
                        ${!onlineForms.length ? `<p class="text-sm text-slate-600">${group}表單都在下方${HOSTS[group].system}辦，沒有另外要線上簽核的。</p>`
                            : isStudentSide ? progressBar(stateCounts, onlineForms.length)
                            : `<p class="text-sm text-slate-600">學生送出後，老師與行政人員在「線上申辦審核」蓋章；家長同意書由家長登入簽。</p>`}
                    </div>
                </div>
            </section>
            ${timeline(group + '表單', HOSTS[group].icon, items, status)}`;
    }

    window.loadImFormsHub = loadImFormsHub;
    for (const [tab, group] of [['tab-projects', '專題'], ['tab-internship', '實習']]) {
        const prev = tabLoaders[tab];
        tabLoaders[tab] = (...args) => { loadImFormsHub(group); return prev && prev(...args); };
    }
})();
