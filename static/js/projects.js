// 資管科「專題審查申請系統」(展示版) ＋ 實習志願序、履歷上傳 (後端 im_projects 套件)
// 12/21 專題、實習分成兩個分頁：專題畫在 #projectsBody (tab-projects)，實習畫在 #internshipBody (tab-internship)，資料一起載入
// 學生：送分組名單 → 等指導老師確認 → 題目初審 (申請單) → [初審未通過：初審複評 (修正申請單＋回覆表)] → 期中審查 (PPT＋Word) → 期末審查 (報告、簡報、海報、程式、授權書)
// 老師：只看自己指導的組別，線上看檔案、寫評語、通過或退回 (退回走①互動服務的退件原因與留言串)
// 行政人員：看全部組別 (唯讀)、公告結果；完成率也在「校務統計與決策建議」
(function () {
    const esc = s => escapeHtml(String(s ?? ''));
    const STATUS_TONE = {
        '未開放': 'border-slate-200 bg-slate-50 text-slate-500',
        '待送件': 'border-sky-300 bg-sky-50 text-sky-800',
        '審查中': 'border-amber-300 bg-amber-50 text-amber-900',
        '已通過': 'border-emerald-300 bg-emerald-50 text-emerald-800',
        '已退回': 'border-rose-300 bg-rose-50 text-rose-800',
        '未通過': 'border-rose-400 bg-rose-100 text-rose-900',
        '不需複評': 'border-slate-200 bg-white text-slate-400',
        '待確認': 'border-amber-300 bg-amber-50 text-amber-900',
        '已確認': 'border-emerald-300 bg-emerald-50 text-emerald-800',
        '已婉拒': 'border-rose-300 bg-rose-50 text-rose-800',
    };
    const badge = s => `<span class="inline-block text-xs border rounded px-1.5 py-0.5 whitespace-nowrap ${STATUS_TONE[s] || ''}">${esc(s)}</span>`;
    const box = (title, inner, extra = '') => `<section class="bg-white rounded border border-slate-200 p-4 sm:p-5 space-y-3 min-w-0 ${extra}">
        <h3 class="font-bold text-slate-900 text-base">${title}</h3>${inner}</section>`;
    const inputCls = 'w-full border border-slate-300 rounded px-2.5 py-2 text-sm min-w-0';
    const btn = 'bg-ukn-700 hover:bg-ukn-800 text-white text-sm font-bold rounded px-4 py-2 disabled:opacity-50';
    const btnGhost = 'border border-slate-300 hover:border-ukn-500 text-slate-700 text-sm rounded px-3 py-2';
    let state = {};

    function root() { return document.getElementById('projectsBody'); }
    function internRoot() { return document.getElementById('internshipBody'); }
    // 兩個分頁共用同一份資料，各自畫在自己的區塊 (區塊不存在就略過)
    function paint(el, html) { if (el) el.innerHTML = html; }

    let sampleId=0;
    async function loadProjects() {
        const el = root(), elIntern = internRoot();
        if (!el && !elIntern) return;
        document.querySelectorAll('#student-project-steps,#student-internship-steps').forEach(node=>{
            node.hidden=true;
            node.replaceChildren();
        });
        if (currentUser.role === '老師') window.loadProgressDirectory?.(currentUser.advised_class);
        else document.querySelectorAll('[data-progress-directory]').forEach(node=>node.replaceChildren());
        [el, elIntern].forEach(x => paint(x, '<p class="text-sm text-slate-500">載入中…</p>'));
        try {
            if (currentUser && currentUser.role === '學生') {
                const [mine, intern, results, official] = await Promise.all([api('/api/projects/mine'+(sampleId?'?sample='+sampleId:'')), api('/api/internship/mine'), api('/api/projects/results'),
                    api('/api/projects/official-reviews').catch(() => ({ data: null }))]);
                state = { mine: mine.data, intern: intern.data, results: results.data, official: official.data, offKind: state.offKind || '初審' };
                // 12/27：學生自己的組是真實組別時，不要再寫「組別是虛構資料」(展示真實專題時會誤會)
                const note = document.getElementById('projDemoNote'), team = mine.data && mine.data.team;
                if (note) note.hidden = !!(team && !team.demo);
                renderStudent();
                if (loadProjects.ran) window.loadImFormsHub?.('專題');  // 12/28 送分組、送審後上方「資管科專題表單」進度跟著更新
                loadProjects.ran = true;
            } else if (currentUser && currentUser.role === '家長') {
                // 家長看不到組別資料 (後端只開放學生本人、老師、行政)：不顯示虛構組別說明，改給家長版說明
                const note = document.getElementById('projDemoNote');
                if (note) note.hidden = true;
                paint(el, '<p class="text-sm text-slate-600">專題組別與審查進度只開放學生本人和老師查看；想了解孩子的專題進度，可以請孩子用學生帳號登入一起看，或洽詢導師。</p>');
                if (elIntern) paint(elIntern, '<p class="text-sm text-slate-600">實習志願只開放學生本人和老師查看；想了解孩子的實習志願，可以請孩子用學生帳號登入一起看，或洽詢導師。</p>');
            } else {
                const isHomeroom = currentUser.role === '老師' && currentUser.advised_class;
                const [adv, results, intern, advisees, summary, sites, official] = await Promise.all([api('/api/projects/advising'), api('/api/projects/results'),
                    api('/api/internship/overview').catch(() => ({ data: null })),
                    isHomeroom ? api('/api/internship/advisees').catch(() => ({ data: null })) : Promise.resolve({ data: null }),
                    currentUser.role !== '老師' && currentUser.im_staff ? api('/api/internship/summary').catch(() => ({ data: null })) : Promise.resolve({ data: null }),  // 12/27 只有資管科科助 (其他處室打會 403)
                    api('/api/internship/sites').catch(() => ({ data: null })),
                    api('/api/projects/official-reviews').catch(() => ({ data: null }))]);
                state = { adv: adv.data, results: results.data, intern: intern.data, advisees: advisees.data, summary: summary.data,
                    sites: sites.data, official: official.data, filter: state.filter || 'todo', offKind: state.offKind || '初審' };
                // 12/27：老師／行政看得到真實組別 (例 #24) 時，不再寫「組別是虛構資料」(展示組別卡片上各自標「展示」)
                const staffNote = document.getElementById('projDemoNote');
                if (staffNote) staffNote.hidden = ((adv.data && adv.data.teams) || []).some(t => !t.demo);
                renderStaff();
            }
        } catch (e) {
            [el, elIntern].forEach(x => paint(x, `<p class="text-sm text-rose-700">${esc(e.message)}</p>`));
        }
    }

    // ---------- 共用：階段卡片 ----------
    function fileLinks(files) {
        if (!files.length) return '';
        return `<ul class="flex flex-wrap gap-1.5">${files.map(f => `<li class="min-w-0 max-w-full"><a href="${esc(f.url)}" target="_blank" rel="noopener noreferrer"
            class="inline-flex items-center gap-1 max-w-full text-xs border border-slate-300 rounded px-2 py-1 hover:border-ukn-500 text-ukn-700">
            <span class="shrink-0">📄</span><span class="truncate"><span class="text-slate-500">${esc(f.label)}：</span>${esc(f.name)}</span></a></li>`).join('')}</ul>`;
    }
    function midtermDetails(s,id) {
        if (s.key !== 'midterm' || !s.submitted_at) return '';
        const status = s.paper ? '紙本已收件 · '+s.paper.by+' · '+s.paper.at :
            s.office_approved ? '審查通過 · 待繳紙本' :
            s.status === '審查中' ? '待指導老師審查' :
            s.status === '已退回' ? '請依退件原因補件，重新上傳簡報和報告，再送指導老師確認' : s.status;
        return `${MidtermForm.links(id,s)}<div class="text-sm rounded bg-ukn-50 p-3 text-ukn-800">第 ${s.versions.length+1} 版 · ${esc(status)}</div>
            ${s.versions.length ? `<details><summary class="text-xs cursor-pointer">歷次送件附件</summary>
            ${s.versions.map((v,i)=>`<p class="text-xs my-2">第 ${i+1} 版 · ${esc(v.at)}</p>${fileLinks(v.files)}`).join('')}</details>` : ''}`;
    }
    function reviewsHtml(reviews) {
        if (!reviews.length) return '';
        return `<ul class="space-y-1">${reviews.slice().reverse().map(r => `<li class="text-xs rounded px-2 py-1.5 break-words ${r.action === '通過' ? 'bg-emerald-50 text-emerald-800' : 'bg-rose-50 text-rose-800'}">
            <b>${esc(r.action)}</b>${r.tag ? `（${esc(r.tag)}）` : ''} · ${esc(r.by)} · ${esc(r.at)}${r.comment ? `<div class="text-slate-700 mt-0.5">${esc(r.comment)}</div>` : ''}</li>`).join('')}</ul>`;
    }
    function stepper(team) {
        // 初審直接通過的組不顯示複評那格 (不需複評)，進度條維持三格
        const shown = team.stages.filter(s => s.status !== '不需複評');
        return `<ol class="grid gap-1.5 text-center" style="grid-template-columns:repeat(${shown.length},minmax(0,1fr))">${shown.map(s => `<li class="rounded border px-1 py-1.5 min-w-0 ${STATUS_TONE[s.status] || ''}">
            <div class="text-xs sm:text-sm font-bold truncate">${esc(s.name)}</div><div class="text-[11px]">${esc(s.status)}</div></li>`).join('')}</ol>`;
    }
    function teamHeader(team) {
        return `<div class="flex flex-wrap items-start justify-between gap-2">
                <div class="min-w-0">
                    <div class="text-lg font-bold text-slate-900 break-words">${esc(team.name)}${team.demo ? ' <span class="align-middle text-[10px] rounded bg-amber-100 text-amber-900 font-bold px-1.5 py-0.5">展示</span>' : ''}</div>
                    <div class="text-sm text-slate-700 break-words">${team.topic ? `題目：${esc(team.topic)}` : '<span class="text-slate-400">題目：初審送件時填</span>'}</div>
                </div>
                ${team.viewer === 'staff' ? '' : `<div class="flex flex-wrap items-center gap-1.5">${Interaction.threadButton('project', team.id, team.thread, `專題：${team.name}`)}</div>`}
            </div>
            <div class="text-sm text-slate-600 break-words">指導老師：${esc(team.advisor)} 老師 ${badge(team.advisor_status)}${team.advisor_note ? `<span class="block text-xs text-rose-700 mt-0.5">老師說明：${esc(team.advisor_note)}</span>` : ''}</div>
            <div class="text-xs text-slate-500 break-words">組員：${team.members.map(m => `${esc(m.name)}（${esc(m.student_id)}）`).join('、')}${team.class ? ` · ${esc(team.class)}` : ''}</div>`;
    }

    // ---------- 學生 ----------
    function studentProgress(kind, title, status, detail) {
        const node=document.getElementById('student-'+kind+'-steps');
        if(!node || !window.directorSteps) return;
        node.hidden=false;
        node.innerHTML=box(title,`<div class="flex items-center justify-between flex-wrap gap-2 text-sm">
            <strong>${esc(detail)}　·　${esc(status)}</strong>
            <button type="button" class="${btnGhost}" onclick="Projects.load()">重新整理</button>
            </div>${window.directorSteps(kind,status)}`);
    }

    function renderStudent() {
        const { mine, intern, results } = state;
        if(mine.eligible){
            const mid=mine.team?.stages.find(s=>s.key==='midterm');
            if(mid) studentProgress('project','專題期中簽核進度',mid.status,mine.team.topic||mine.team.name);
            studentProgress('internship','實習申請進度',intern.workflow.stage,'我的實習志願');
        }
        const parts = [];
        const notIm = what => `<p class="rounded border border-amber-300 bg-amber-50 text-amber-900 text-sm p-3">這是資管科的${what}，只有資管科學生可以使用。</p>`;
        if (!mine.eligible) {
            parts.push(notIm('專題審查系統'));
        } else if (!mine.team) {
            parts.push(box('① 送分組名單', createForm(mine)));
        } else {
            if(mine.samples?.length){
                parts.push(box('切換期中審查示範案件',`<select id="sampleCase" aria-label="示範案件" class="${inputCls}">${mine.samples.map(t=>
                    `<option value="${Number(t.id)}" ${t.id===mine.team.id?'selected':''}>${esc(t.name)} · ${esc(t.status)}</option>`).join('')}</select>`));
            }
            parts.push(box('我的專題' , teamHeader(mine.team) + stepper(mine.team) + advisorChange(mine) + mine.team.stages.map(s => stageCard(mine.team, s)).join('')));
        }
        parts.push(resultsBox(results, false));
        parts.push(officialBox(state.official));
        paint(root(), parts.join(''));
        const select=document.getElementById('sampleCase');
        if(select)select.onchange=()=>{sampleId=Number(select.value);loadProjects()};
        paint(internRoot(), mine.eligible ? internshipBox(intern) : notIm('實習志願系統'));
        if(mine.eligible && internRoot()) InternFlow.bind(internRoot(),[intern],loadProjects);
    }

    function createForm(mine) {
        const extra = mine.members_max - 1;
        return `<p class="text-sm text-slate-600">一組 ${mine.members_min}～${mine.members_max} 人 (含自己)，只能找資管科同學；送出後等指導老師確認，確認後才能送「題目初審」。</p>
            <form onsubmit="Projects.createTeam(event)" class="space-y-3">
                <label class="block text-sm font-semibold text-slate-700">組名（2～30 字）<input name="name" maxlength="30" required class="${inputCls} mt-1" placeholder="例如：校園小幫手組"></label>
                <fieldset class="space-y-1.5"><legend class="text-sm font-semibold text-slate-700">其他組員學號（自己不用填）</legend>
                    <div class="grid grid-cols-1 sm:grid-cols-2 gap-2">${Array.from({ length: extra }, (_, i) => `<input name="member" maxlength="10" class="${inputCls} uppercase" placeholder="組員 ${i + 1} 學號，9 碼學號或 S112002" ${i === 0 ? 'required' : ''}>`).join('')}</div></fieldset>
                <label class="block text-sm font-semibold text-slate-700">指導老師<select name="advisor" required class="${inputCls} mt-1">
                    <option value="">請選擇已有帳號的指導老師</option>${mine.advisors.filter(a => a.active).map(a => `<option value="${esc(a.name)}">${esc(a.name)} ${esc(a.title)}</option>`).join('')}</select></label>
                <button class="${btn} w-full sm:w-auto">送出分組名單</button>
            </form>`;
    }

    function advisorChange(mine) {
        const t = mine.team;
        if (t.advisor_status !== '已婉拒') return '';
        return `<form onsubmit="Projects.changeAdvisor(event, ${Number(t.id)})" class="rounded border border-rose-200 bg-rose-50 p-3 space-y-2">
            <div class="text-sm text-rose-800 font-semibold">指導老師婉拒了，請改選其他老師</div>
            <div class="flex flex-col sm:flex-row gap-2"><select name="advisor" required class="${inputCls}"><option value="">請選擇已有帳號的指導老師</option>
                ${mine.advisors.filter(a => a.active && a.name !== t.advisor).map(a => `<option value="${esc(a.name)}">${esc(a.name)} ${esc(a.title)}</option>`).join('')}</select>
            <button class="${btn} shrink-0">改請這位老師</button></div></form>`;
    }

    function stageCard(team, s) {
        if (s.status === '不需複評') return '';  // 初審已通過，複評不用出現
        const open = !s.window?.reason && team.can_submit && ['待送件', '已退回'].includes(s.status) && team.current_stage === s.key;
        const form = open ? `<form onsubmit="Projects.submitStage(event, ${Number(team.id)}, '${esc(s.key)}')" class="space-y-2 rounded border border-sky-200 bg-sky-50/50 p-3">
                ${s.key === 'recheck' ? `<p class="text-xs text-rose-800 rounded bg-rose-50 border border-rose-200 px-2 py-1.5">初審未通過：請照老師的審查意見修正題目申請單，並填「審查意見回覆表」逐條說明怎麼改，再送複評。</p>` : ''}
                ${['proposal', 'recheck'].includes(s.key) ? `<label class="block text-sm font-semibold text-slate-700">${s.key === 'recheck' ? '修正後的' : ''}專題題目（4～60 字）<input name="topic" maxlength="60" required value="${esc(s.topic || team.topic)}" class="${inputCls} mt-1"></label>` : ''}
                ${s.key==='midterm'?MidtermForm.form(team,s):''}
                ${s.spec.map(f => `<label class="block text-sm font-semibold text-slate-700 min-w-0">${esc(f.label)} <span class="font-normal text-xs text-slate-500">(${f.ext.map(e => e.toUpperCase()).join('、')}，20 MB 內)</span>
                    <input type="file" name="${esc(f.slot)}" required accept="${f.ext.map(e => '.' + e).join(',')}" data-ext="${esc(f.ext.join(','))}" onchange="Projects.checkFile(this)" class="mt-1 block w-full text-sm min-w-0"></label>`).join('')}
                <button class="${btn} w-full sm:w-auto">${s.status === '已退回' ? '修改後重新送審' : '送出' + esc(s.name)}</button>
            </form>` : '';
        return `<div class="rounded border border-slate-200 p-3 space-y-2 min-w-0">
            <div class="flex flex-wrap items-center justify-between gap-2"><span class="font-bold text-slate-900">${esc(s.name)}</span>
                <span class="flex items-center gap-2 text-xs text-slate-500">${s.due ? (s.window?.returned?'補件截止 ':'截止 ')+esc(s.due) + ' 23:59' : '未設定截止日'} ${badge(s.status)}</span></div>
            ${s.due && ['待送件','已退回'].includes(s.status) ? projectCountdown(s.due) : ''}
            ${s.window && ['待送件','已退回'].includes(s.status) ? `<p class="text-sm text-amber-800">${esc(s.window.reason || (s.window.late?'已逾期，仍可送件':''))}</p>`:''}
            ${s.status === '未開放' ? `<p class="text-xs text-slate-500">${s.key === 'recheck' ? '初審被判定「未通過」才需要複評' : '前一階段通過後開放'}。要交：${s.spec.map(f => esc(f.label)).join('、')}</p>` : ''}
            ${s.status === '未通過' ? `<p class="text-xs text-rose-800">初審未通過，請看下面老師的審查意見，到「初審複評」送件。</p>` : ''}
            ${s.submitted_at ? `<div class="text-xs text-slate-500">送件時間 ${esc(s.submitted_at)}</div>` : ''}
            ${midtermDetails(s,team.id)}${fileLinks(s.files)}${reviewsHtml(s.reviews)}${form}</div>`;
    }

    function resultsBox(results, canAnnounce) {
        const rows = results.stages.map(r => `<li class="rounded border border-slate-200 p-3 min-w-0">
            <div class="flex flex-wrap items-center justify-between gap-2"><span class="font-bold text-slate-900">${esc(r.stage)}</span>
                <span class="text-sm text-slate-700">${r.passed}／${r.total} 組通過 · <b>${r.rate}%</b>${r.reviewing ? ` · 審查中 ${r.reviewing}` : ''}</span></div>
            ${r.key === 'recheck' && !r.total ? '<div class="text-xs text-slate-500">目前沒有要複評的組別</div>' : ''}
            ${r.failed ? `<div class="text-xs text-rose-800">未通過、要送複評：${r.failed} 組</div>` : ''}
            <div class="h-2 rounded bg-slate-100 mt-1.5 overflow-hidden"><div class="h-full bg-emerald-600" style="width:${Math.min(100, Number(r.rate) || 0)}%"></div></div>
            ${r.passed_teams.length ? `<details class="mt-1.5"><summary class="text-xs text-ukn-700 cursor-pointer">看通過名單（${r.passed_teams.length} 組）</summary>
                <ul class="mt-1 text-xs text-slate-700 space-y-0.5">${r.passed_teams.map(t => `<li class="break-words">${esc(t.name)} · ${esc(t.topic)} <span class="text-slate-400">${esc(t.class)}</span></li>`).join('')}</ul></details>` : ''}
            ${canAnnounce ? `<button type="button" onclick="Projects.announce('${esc(r.key)}', '${esc(r.stage)}')" class="${btnGhost} mt-2 text-xs">公告${esc(r.stage)}結果</button>` : ''}</li>`).join('');
        const anns = results.announcements.length ? `<div class="text-sm font-semibold text-slate-700">最新公告</div><ul class="space-y-1">${results.announcements.map(a =>
            `<li class="text-sm rounded bg-slate-50 px-2 py-1.5 break-words">📢 ${esc(a.text)} <span class="text-xs text-slate-500">${esc(a.at)} ${esc(a.by)}</span></li>`).join('')}</ul>` : '';
        return box('各階段結果與完成率', `${anns}<ul class="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-4 gap-2">${rows}</ul>`);
    }

    // ---------- 科網公告：專題初審、複評結果 (後端從公告 PDF 整理，組員只有遮蔽後姓名) ----------
    const RESULT_TONE = { '通過': 'border-emerald-300 bg-emerald-50 text-emerald-800', '修改後通過': 'border-teal-300 bg-teal-50 text-teal-800',
        '不通過': 'border-rose-300 bg-rose-50 text-rose-800' };
    function officialBox(off) {
        if (!off) return '';
        const kinds = ['初審', '複評'];
        const kind = kinds.includes(state.offKind) ? state.offKind : '初審';
        const count = k => (off[k] || []).reduce((n, a) => n + a.teams.length, 0);
        const chips = kinds.map(k => `<button type="button" onclick="Projects.setOffKind('${k}')" aria-pressed="${k === kind}"
            class="shrink-0 text-sm rounded-full border px-3 py-1 ${k === kind ? 'border-ukn-700 bg-ukn-700 text-white font-bold' : 'border-slate-300 text-slate-700'}">${k}結果 ${count(k)} 組</button>`).join('');
        const sections = (off[kind] || []).map(a => {
            const pass = a.teams.filter(t => t.result.includes('通過') && t.result !== '不通過').length;
            const fail = a.teams.filter(t => t.result === '不通過').length;
            return `<div class="space-y-2 min-w-0">
                <div class="flex flex-wrap items-baseline justify-between gap-2">
                    <span class="font-bold text-slate-900">${esc(a.group)} <span class="text-xs font-normal text-slate-500">${esc(a.term)} 學期 · 通過 ${pass} 組${fail ? ` · 不通過 ${fail} 組` : ''}</span></span>
                    <a href="${esc(a.url)}" target="_blank" rel="noopener noreferrer" class="text-xs text-ukn-700 hover:underline">科網原公告 ↗</a></div>
                ${a.notice ? `<p class="text-xs rounded border border-amber-200 bg-amber-50 text-amber-900 px-2 py-1.5">📌 ${esc(a.notice)}</p>` : ''}
                <ul class="space-y-1.5">${a.teams.map(t => `<li class="rounded border border-slate-200 px-2.5 py-2 min-w-0">
                    <div class="flex flex-wrap items-center justify-between gap-2">
                        <span class="text-sm font-semibold text-slate-900 break-words min-w-0">${Number(t.no)}. ${esc(t.title)}</span>
                        <span class="inline-block text-xs border rounded px-1.5 py-0.5 whitespace-nowrap ${RESULT_TONE[t.result] || 'border-slate-300'}">${t.result === '不通過' ? '✕ ' : '✓ '}${esc(t.result || '—')}</span></div>
                    <div class="text-xs text-slate-500 break-words">組員：${t.members.map(esc).join('、')}</div>
                    ${t.comment ? `<details class="mt-1"><summary class="text-xs text-ukn-700 cursor-pointer">${kind === '初審' ? '初審意見' : '評審意見'}</summary>
                        <p class="mt-1 text-xs text-slate-700 whitespace-pre-line break-words">${esc(t.comment)}</p></details>` : ''}</li>`).join('')}</ul></div>`;
        }).join('<hr class="border-slate-200">');
        return box('科網公告：專題初審、複評結果', `
            <p class="text-xs text-slate-600">資管科網站公告的審查結果，分「初審」「複評」兩份；組員姓名已遮蔽，完整內容看科網原公告。</p>
            <div class="flex gap-1.5 overflow-x-auto pb-1" role="group" aria-label="切換初審、複評結果">${chips}</div>
            ${sections || `<p class="text-sm text-slate-500">還沒有${kind}結果公告。</p>`}`);
    }
    function setOffKind(k) { state.offKind = k; (currentUser && currentUser.role === '學生' ? renderStudent : renderStaff)(); }

    // 實習流程 (12/17)：草稿 → 送出 (直接到科助)。12/28 起簽核不經過導師，導師只收到「已繳交」提醒、看得到內容；
    // 「待導師審核／導師退回」只剩舊資料會出現
    const FLOW_TONE = {
        '待補履歷':'border-rose-300 text-rose-800',
        '待修改志願':'border-rose-300 text-rose-800',
        '待學生確認':'border-amber-300 text-amber-900',
        '已完成':'border-emerald-300 text-emerald-800',
        '草稿': 'border-slate-300 bg-slate-50 text-slate-700',
        '待導師審核': 'border-amber-300 bg-amber-50 text-amber-900',
        '導師退回': 'border-rose-300 bg-rose-50 text-rose-800',
        '已送科助': 'border-emerald-300 bg-emerald-50 text-emerald-800',
    };
    const flowBadge = st => st ? `<span class="inline-block text-xs border rounded px-1.5 py-0.5 whitespace-nowrap ${FLOW_TONE[st] || ''}">${esc(st)}</span>` : '<span class="text-xs text-slate-500">還沒填</span>';
    // 實習單位：資管科官網「實習合作單位一覽表」；官網沒寫的欄位 (名額、地區、期間、工作內容) 一律顯示「依科辦公告」
    const TBA = '依科辦公告';
    const slotsText = s => (s.slots ? `${Number(s.slots)} 名` : TBA);
    const sourceLink = (src, cls = '') => src && src.url ? `<a href="${esc(src.url)}" target="_blank" rel="noopener" class="text-ukn-700 underline break-words ${cls}">${esc(src.name)}</a>` : '';
    function siteDetail(s) {
        const row = (k, v) => `<div class="flex gap-2"><dt class="shrink-0 w-14 text-slate-500">${k}</dt><dd class="min-w-0 break-words">${esc(v)}</dd></div>`;
        const fields = [['名額', s.slots ? `${Number(s.slots)} 名` : ''], ['地區', s.city], ['期間', s.period], ['時間', s.hours], ['工作內容', s.description], ['條件', s.requirements], ['地址', s.address], ['窗口', s.contact]];
        const filled = fields.filter(([, v]) => v), empty = fields.filter(([, v]) => !v).map(([k]) => k);
        const text = `${s.name} ${s.role}`.toLowerCase();
        return `<details class="intern-site rounded border border-slate-200 p-2.5 text-sm min-w-0 bg-white" data-text="${esc(text)}" data-cats="${esc((s.categories || []).join('|'))}">
            <summary class="cursor-pointer list-none min-w-0"><span class="font-semibold text-slate-900 break-words">${esc(s.name)}</span>
                <span class="block text-xs text-slate-700 break-words">職務：${esc(s.role)}</span>
                <span class="flex flex-wrap items-center gap-1 mt-1">${(s.categories || []).map(c => `<span class="text-[11px] rounded bg-slate-100 text-slate-700 px-1.5 py-0.5 whitespace-nowrap">${esc(c)}</span>`).join('')}
                    <span class="text-[11px] text-slate-500">名額、地區、期間${TBA}${Number(s.first_choice_count) ? ` · ${Number(s.first_choice_count)} 人填第一志願` : ''}</span></span>
                ${s.source && s.source.url !== (state.intern?.source?.url || state.sites?.source?.url) ?`<span class="block text-[11px] text-slate-500 mt-0.5">來源：${sourceLink(s.source)}</span>` : ''}</summary>
            <dl class="mt-2 space-y-1 text-xs text-slate-700 border-t border-slate-100 pt-2">${row('單位', s.name)}${row('職務', s.role)}${filled.map(([k, v]) => row(k, v)).join('')}
                ${empty.length ? `<p class="break-words text-slate-600">${empty.join('、')}：官網沒寫，${TBA}。</p>` : ''}
                ${s.source ? `<div class="flex gap-2"><dt class="shrink-0 w-14 text-slate-500">資料來源</dt><dd class="min-w-0">${sourceLink(s.source)}（實習合作單位一覽表）</dd></div>` : ''}</dl></details>`;
    }
    // 志願下拉：某個單位在任一志願選了，其他志願就不出現 (直接重畫選項，手機 Safari 的 option.hidden 沒用)
    function choiceOptions(sites, cats, own, taken) {
        const byId = Object.fromEntries(sites.map(s => [s.id, s]));
        const groups = cats.map(c => [c, sites.filter(s => !s.retired && (s.categories || [])[0] === c && (s.id === own || !taken.has(s.id)))]).filter(([, l]) => l.length);
        const ownSite = byId[own];
        const lost = own && (!ownSite || ownSite.retired) ? `<option value="${esc(own)}" selected>${esc(ownSite ? ownSite.name + '（已下架，請改選）' : '（已刪除的單位，請改選）')}</option>` : '';
        return `<option value="">（不選／清空）</option>${lost}${groups.map(([c, l]) => `<optgroup label="${esc(c)}">${l.map(s => `<option value="${esc(s.id)}" ${s.id === own ? 'selected' : ''}>${esc(s.name)}｜${esc(s.role)}</option>`).join('')}</optgroup>`).join('')}`;
    }
    function duplicateText(values) {
        const seen = {};
        for (let i = 0; i < values.length; i++) {
            const v = values[i];
            if (!v) continue;
            if (v in seen) return `第 ${seen[v] + 1} 志願和第 ${i + 1} 志願重複`;
            seen[v] = i;
        }
        return '';
    }
    function refreshChoices(form) {
        form = form || document.getElementById('internChoiceForm');
        if (!form || !state.intern) return;
        const sels = [...form.querySelectorAll('select[name=choice]')];
        const values = sels.map(x => x.value);
        sels.forEach((sel, i) => {
            const taken = new Set(values.filter((v, j) => v && j !== i));
            sel.innerHTML = choiceOptions(state.intern.sites, state.intern.categories || [], values[i], taken);
            sel.value = values[i];
        });
        const warn = form.querySelector('#internDupWarn');
        const dup = duplicateText(values);
        if (warn) {
            warn.textContent = dup ? `${dup}：同一個單位只能填一次，請改掉其中一個再儲存。` : '';
            warn.classList.toggle('hidden', !dup);
        }
    }
    function filterSites() {
        const wrap = document.getElementById('internSiteList');
        if (!wrap) return;
        const q = (document.getElementById('internSiteSearch')?.value || '').trim().toLowerCase();
        const cat = state.internCat || '';
        let n = 0;
        wrap.querySelectorAll('.intern-site').forEach(el => {
            const ok = (!q || el.dataset.text.includes(q)) && (!cat || el.dataset.cats.split('|').includes(cat));
            el.classList.toggle('hidden', !ok);
            if (ok) n++;
        });
        const cnt = document.getElementById('internSiteCount');
        if (cnt) cnt.textContent = `顯示 ${n} 個`;
        const none = document.getElementById('internSiteNone');
        if (none) none.classList.toggle('hidden', n > 0);
        document.querySelectorAll('[data-intern-cat]').forEach(b => {
            const on = b.dataset.internCat === cat;
            b.className = `intern-cat text-xs rounded-full border px-2.5 py-1 whitespace-nowrap ${on ? 'border-ukn-700 bg-ukn-700 text-white font-bold' : 'border-slate-300 bg-white text-slate-700'}`;
            b.setAttribute('aria-pressed', on ? 'true' : 'false');
        });
    }
    function setInternCat(cat) { state.internCat = cat; filterSites(); }

    function internshipBox(intern) {
        state.intern = intern;
        const n = intern.max, st = intern.status, locked = st === '待導師審核' || st === '已送科助';
        const sites = intern.sites.filter(s => !s.retired);
        const cats = intern.categories || [];
        const count = c => sites.filter(s => (s.categories || []).includes(c)).length;
        const values = Array.from({ length: n }, (_, i) => intern.choices[i] || '');
        const pick = i => {
            const taken = new Set(values.filter((v, j) => v && j !== i));
            return `<label class="flex items-center gap-2 text-sm min-w-0"><span class="shrink-0 whitespace-nowrap font-semibold text-slate-700">第 ${i + 1} 志願</span>
            <select name="choice" data-idx="${i}" ${locked ? 'disabled' : ''} onchange="Projects.refreshChoices(this.form)" class="${inputCls}">${choiceOptions(intern.sites, cats, values[i], taken)}</select></label>`;
        };
        const dup = duplicateText(values);
        const lost = values.filter(v => v && !sites.some(s => s.id === v));
        const resume = intern.resume
            ? `<div class="flex flex-wrap items-center gap-2 text-sm">${SecureDocs.fileChip({ ...intern.resume, name: intern.resume.name }, '履歷')}
                <span class="text-xs text-slate-500">${esc(intern.resume.at)}</span>
                <button ${intern.resume_locked?"hidden":""} type="button" onclick="Projects.deleteResume()" class="text-xs text-rose-700 hover:underline">刪除</button></div>`
            : '<p class="text-sm text-slate-500">還沒上傳履歷。</p>';
        const comment = intern.advisor_comment ? `<div class="rounded border ${st === '導師退回' ? 'border-rose-200 bg-rose-50 text-rose-900' : 'border-emerald-200 bg-emerald-50 text-emerald-900'} px-3 py-2 text-sm break-words">
            <b>${esc(intern.advisor_name || '導師')} 的意見</b>（${esc(intern.reviewed_at)}）：${esc(intern.advisor_comment)}</div>` : '';
        const actions = st === '草稿' || st === '導師退回' || st === '待修改志願'
            ? `<button type="button" onclick="Projects.submitInternship()" class="${btn} w-full sm:w-auto">送出給科助</button>`
            : st === '待導師審核' ? `<button type="button" onclick="Projects.withdrawInternship()" class="${btnGhost} w-full sm:w-auto">撤回（要改志願）</button>` : '';
        const hint = { '草稿': '志願已存好，按「送出給科助」才算繳交；不用等導師簽核，導師會收到你已繳交的提醒。', '導師退回': '導師退回了，照意見改好、儲存後再送出。',
            '待導師審核': '已送出，等導師看；要改請先撤回。', '已送科助': '已繳交，志願已傳給科助彙整；要改請洽資管科科辦。' }[st] || '先看下面的實習單位，選好志願後儲存。';
        const chip = (c, label) => `<button type="button" data-intern-cat="${esc(c)}" onclick="Projects.setInternCat('${esc(c)}')" class="intern-cat text-xs rounded-full border px-2.5 py-1 whitespace-nowrap">${esc(label)}</button>`;
        setTimeout(filterSites, 0);
        return box('實習志願序與履歷', `
            <div class="flex flex-wrap items-center justify-between gap-2"><span class="text-sm text-slate-700">目前狀態：${flowBadge(intern.workflow.stage)} <button type="button" class="${btnGhost}" onclick="Projects.load()">重新整理</button></span>
                ${intern.submitted_at ? `<span class="text-xs text-slate-500">送出 ${esc(intern.submitted_at)}</span>` : ''}</div>
            ${InternFlow.panel(intern,"學生")}
            <p class="text-xs text-slate-600">${st==="已送科助"||st==="待修改志願"?"":esc(hint)}</p>
            ${comment}
            <div class="space-y-2 min-w-0">
                <div class="text-sm font-semibold text-slate-700">實習合作單位（共 ${sites.length} 個）</div>
                <p class="text-xs text-slate-600 break-words">資料來源：${sourceLink(intern.source)}「實習合作單位一覽表」，單位名稱和職務照官網原文。名額、地區、期間、工作內容官網沒寫，${TBA}。</p>
                <input id="internSiteSearch" type="search" oninput="Projects.filterSites()" placeholder="搜尋單位或職務，例：會計、測試、醫院" aria-label="搜尋實習單位或職務" class="${inputCls}">
                <div class="flex flex-wrap gap-1.5" role="group" aria-label="依職務分類">${chip('', `全部 ${sites.length}`)}${cats.filter(count).map(c => chip(c, `${c} ${count(c)}`)).join('')}</div>
                <div class="flex items-center justify-between text-xs text-slate-500"><span id="internSiteCount"></span><span>點單位看詳細</span></div>
                <div id="internSiteList" class="max-h-[26rem] overflow-y-auto overscroll-contain rounded border border-slate-200 bg-slate-50 p-1.5 grid grid-cols-1 sm:grid-cols-2 gap-1.5 content-start">${sites.map(siteDetail).join('')}
                    <p id="internSiteNone" class="hidden text-sm text-slate-500 p-2 sm:col-span-2">找不到符合的單位，換個關鍵字或分類。</p></div>
            </div>
            <form id="internChoiceForm" onsubmit="Projects.saveChoices(event)" class="space-y-2">
                <div class="text-sm font-semibold text-slate-700">志願序（最多 ${n} 個，同一個單位只能填一次）${intern.updated_at ? `<span class="font-normal text-xs text-slate-500"> 上次儲存 ${esc(intern.updated_at)}</span>` : ''}</div>
                <p class="text-xs text-slate-500">選過的單位不會出現在其他志願；改成別的或選「不選／清空」，原本的單位就會回到其他志願的選單。</p>
                <p class="text-xs text-slate-500">中間空白的志願，存檔時後面的會自動往前補。</p>
                <p id="internDupWarn" role="alert" class="${dup ? '' : 'hidden'} rounded border border-rose-300 bg-rose-50 px-3 py-2 text-sm font-semibold text-rose-800 break-words">${dup ? `${esc(dup)}：同一個單位只能填一次，請改掉其中一個再儲存。` : ''}</p>
                ${lost.length ? `<p class="rounded border border-amber-300 bg-amber-50 px-3 py-2 text-sm text-amber-900 break-words">你原本選的單位有 ${lost.length} 個已經不在官網合作單位清單裡，請改選其他單位後儲存。</p>` : ''}
                ${Array.from({ length: n }, (_, i) => pick(i)).join('')}
                <div class="flex flex-col sm:flex-row gap-2">${locked ? '' : `<button class="${btnGhost} w-full sm:w-auto">儲存志願序</button>`}${actions}</div></form>
            <div class="border-t border-slate-200 pt-3 space-y-2">
                <div class="text-sm font-semibold text-slate-700">履歷（PDF、JPG、PNG）</div>
                <p class="text-xs text-slate-500">履歷上有電話、地址、生日：上傳後會自動遮蔽，你可以再框選要遮的地方；老師看的是遮蔽版，要看原件須輸入驗證碼並加浮水印。</p>
                ${resume}
                <label class="${btnGhost} ${intern.resume_locked?"hidden":"inline-block"} cursor-pointer">${intern.resume ? '換一份履歷' : '上傳履歷'}<input type="file" accept=".pdf,.jpg,.jpeg,.png" class="hidden" onchange="Projects.uploadResume(this)"></label>
            </div>`);
    }

    async function submitInternship() {
        if (!state.intern?.resume) { toast('請先上傳履歷', 'error'); return; }  // 12/29 沒上傳履歷不能送出 (後端也會擋)
        if (!confirm('送出後直接傳給科助彙整 (不用導師簽核)，導師會收到你已繳交的提醒；送出後就不能自己改。確定送出？')) return;
        try { const res = await api('/api/internship/submit', { method: 'POST', json: {} }); toast(res.message); loadProjects(); }
        catch (e) { toast(e.message, 'error'); }
    }
    async function withdrawInternship() {
        try { const res = await api('/api/internship/withdraw', { method: 'POST', json: {} }); toast(res.message); loadProjects(); }
        catch (e) { toast(e.message, 'error'); }
    }

    async function createTeam(ev) {
        ev.preventDefault();
        const f = ev.target;
        const members = [...f.querySelectorAll('[name=member]')].map(i => i.value.trim().toUpperCase()).filter(Boolean);
        await send(f, () => api('/api/projects/teams', { json: { name: f.name.value, members, advisor: f.advisor.value } }));
    }
    async function changeAdvisor(ev, id) {
        ev.preventDefault();
        await send(ev.target, () => api(`/api/projects/teams/${Number(id)}/advisor`, { method: 'PUT', json: { advisor: ev.target.advisor.value } }));
    }
    // 12/29 選檔當下就檢查格式和大小 (accept 只是選檔視窗的預設篩選，切「所有檔案」還是選得到)；不符就提示並清掉，必填欄位空著送不出去
    function checkFile(input) {
        const file = input.files[0];
        if (!file) return true;
        const exts = (input.dataset.ext || '').split(',').filter(Boolean);
        const ext = file.name.includes('.') ? file.name.split('.').pop().toLowerCase() : '';
        const msg = exts.length && !exts.includes(ext) ? `「${file.name}」格式不對，只收 ${exts.map(e => e.toUpperCase()).join('、')}`
            : file.size > 20 * 1024 * 1024 ? `「${file.name}」超過 20 MB，請壓縮後再上傳`
            : !file.size ? `「${file.name}」是空的檔案` : '';
        if (!msg) return true;
        toast(msg, 'error');
        input.value = '';
        return false;
    }
    async function submitStage(ev, id, stage) {
        ev.preventDefault();
        const f = ev.target;
        for (const input of f.querySelectorAll('input[type=file]')) {
            if (!checkFile(input)) return;
        }
        await send(f, () => api(`/api/projects/teams/${Number(id)}/stages/${encodeURIComponent(stage)}/submit`, { method: 'POST', body: new FormData(f) }));
    }
    async function saveChoices(ev) {
        ev.preventDefault();
        const choices = [...ev.target.querySelectorAll('[name=choice]')].map(s => s.value);
        if (!choices.some(Boolean)) { toast('至少選 1 個志願', 'error'); return; }
        const dup = duplicateText(choices);
        if (dup) { toast(`${dup}，同一個單位只能填一次`, 'error'); refreshChoices(ev.target); return; }
        await send(ev.target, () => api('/api/internship/choices', { method: 'PUT', json: { choices } }));
    }
    async function uploadResume(input) {
        const file = input.files[0];
        input.value = '';
        if (!file) return;
        const doc = await SecureDocs.edit(file, 'internship');
        if (!doc) return;
        try {
            const res = await api('/api/internship/resume', { json: { doc_id: doc.id } });
            toast(res.message || '已上傳');
            loadProjects();
        } catch (e) { toast(e.message, 'error'); }
    }
    async function deleteResume() {
        if (!confirm('確定要刪除履歷嗎？')) return;
        try { const res = await api('/api/internship/resume', { method: 'DELETE' }); toast(res.message || '已刪除'); loadProjects(); }
        catch (e) { toast(e.message, 'error'); }
    }

    // 送出共用：按鈕先停用，避免連點
    async function send(form, fn) {
        const b = form && form.querySelector('button:not([type=button])');
        if (b) b.disabled = true;
        try {
            const res = await fn();
            toast(res.message || '已送出');
            loadProjects();
        } catch (e) {
            toast(e.message, 'error');
        } finally {
            if (b) b.disabled = false;
        }
    }

    // ---------- 老師／行政人員 ----------
    const FILTERS = [['todo', '待我處理'], ['all', '全部'], ['done', '全部通過']];
    function needsMe(t) { return t.can_review && (t.advisor_status === '待確認' || t.stages.some(s => s.status === '審查中')); }

    function renderStaff() {
        const { adv, results, intern } = state;
        const isAdvisor = currentUser.role === '老師';
        const progress = document.getElementById('student-project-steps');
        if (isAdvisor && progress && window.directorSteps) {
            const cards = adv.teams.filter(t => t.can_review && t.advisor_status === '已確認')
                .map(t => ({team:t, mid:t.stages.find(s => s.key==='midterm')}))
                .filter(({mid}) => mid && mid.status!=='未開放')
                .sort((a,b) => Number(b.mid.status==='審查中')-Number(a.mid.status==='審查中'));
            progress.hidden = !cards.length;
            progress.innerHTML = cards.length ? box('我指導的專題 · 期中簽核進度',
                cards.map(({team,mid}) => `<div class="flex flex-wrap items-center justify-between gap-2">
                    <strong>${esc(team.name)} · ${esc(team.topic || '題目未定')}</strong>
                    <span>${mid.status==='審查中'?'待我簽核':esc(mid.status)}</span>
                    <button type="button" data-team="${Number(team.id)}" class="${btnGhost}">${mid.status==='審查中'?'前往簽核':'查看明細'}</button>
                </div>${window.directorSteps('project',mid.status)}`).join('')) : '';
            progress.querySelectorAll('[data-team]').forEach(button => button.onclick=()=>{
                state.filter='all';
                renderStaff();
                document.getElementById('advisor-midterm-'+button.dataset.team)?.scrollIntoView({block:'center'});
            });
        }
        const teams = adv.teams.filter(t => state.filter === 'all' ? true : state.filter === 'done' ? t.current_stage === null : (isAdvisor ? needsMe(t) : t.current_stage !== null));
        const todo = adv.teams.filter(needsMe).length;
        const chips = FILTERS.map(([k, n]) => `<button type="button" onclick="Projects.setFilter('${k}')" class="shrink-0 text-sm rounded-full border px-3 py-1 ${state.filter === k ? 'border-ukn-700 bg-ukn-700 text-white font-bold' : 'border-slate-300 text-slate-700'}">${n}${k === 'todo' && isAdvisor && todo ? ` ${todo}` : ''}</button>`).join('');
        paint(root(), [
            box(esc(adv.scope), `<div class="flex gap-1.5 overflow-x-auto pb-1">${chips}</div>
                ${teams.length ? `<div class="space-y-3">${teams.map(staffTeam).join('')}</div>` : '<p class="text-sm text-slate-500">沒有符合的組別。</p>'}`),
            resultsBox(results, results.can_announce),
            officialBox(state.official),
        ].join(''));
        const internParts = [
            state.advisees ? adviseesBox(state.advisees) : '',
            state.summary ? summaryBox(state.summary) : '',
            state.sites && state.sites.can_edit ? sitesAdminBox(state.sites.sites) : '',
            intern ? internshipOverview(intern) : '',
        ].join('');
        paint(internRoot(), internParts || '<p class="text-sm text-slate-500">目前沒有要你處理的實習志願。</p>');
    }

    function staffTeam(t) {
        const decide = t.can_review && t.advisor_status === '待確認' ? `<div class="flex flex-wrap gap-2">
                <button type="button" onclick="Projects.decide(${Number(t.id)}, 'accept')" class="${btn}">同意指導</button>
                <button type="button" onclick="Projects.decide(${Number(t.id)}, 'decline')" class="${btnGhost}">婉拒</button></div>` : '';
        const stages = t.stages.filter(s => !['未開放', '不需複評'].includes(s.status)).map(s => {
            const review = t.can_review && s.status === '審查中' ? `<div class="space-y-2 rounded border border-amber-200 bg-amber-50/50 p-2.5">
                    ${s.key==='midterm'&&!t.demo?MidtermForm.panel(t.id,s.versions.length+1):''}
                    <label class="block text-sm font-semibold text-slate-700">評語（通過可不寫，最多 500 字）
                        <textarea id="projComment-${Number(t.id)}-${esc(s.key)}" rows="2" maxlength="500" class="${inputCls} mt-1 font-normal"></textarea></label>
                    <div class="flex flex-wrap gap-2"><button type="button" onclick="Projects.review(${Number(t.id)}, '${esc(s.key)}', 'approve')" class="${btn}">${s.key==='midterm'&&!t.demo?'簽核通過':'通過'}</button>
                    <button type="button" onclick="Projects.review(${Number(t.id)}, '${esc(s.key)}', 'reject')" class="border border-rose-300 text-rose-700 hover:bg-rose-50 text-sm font-bold rounded px-4 py-2">退回修改</button>
                    ${s.key === 'proposal' ? `<button type="button" onclick="Projects.review(${Number(t.id)}, 'proposal', 'fail')" class="border border-rose-500 bg-rose-50 text-rose-800 hover:bg-rose-100 text-sm font-bold rounded px-4 py-2">未通過，送複評</button>` : ''}</div>
                    ${s.key === 'proposal' ? '<p class="text-[11px] text-slate-500">退回修改：改完重送初審；未通過：要照審查意見修正，送「初審複評」</p>' : ''}</div>` : '';
            return `<div ${s.key==='midterm'?'id="advisor-midterm-'+Number(t.id)+'"':''} class="rounded border border-slate-200 p-2.5 space-y-2 min-w-0">
                <div class="flex flex-wrap items-center justify-between gap-2"><span class="font-semibold text-slate-900">${esc(s.name)}</span>
                    <span class="flex items-center gap-2 text-xs text-slate-500">${s.submitted_at ? `送件 ${esc(s.submitted_at)}` : ''} ${badge(s.status)}</span></div>
                ${midtermDetails(s,t.id)}${fileLinks(s.files)}${reviewsHtml(s.reviews)}${review}</div>`;
        }).join('');
        return `<article class="rounded border border-slate-300 p-3 sm:p-4 space-y-2 min-w-0">${teamHeader(t)}${stepper(t)}${decide}${stages}</article>`;
    }

    function internshipOverview(intern) {
        const rows = intern.students;
        return box('實習志願與履歷', `
            <p class="text-xs text-slate-600 break-words">實習合作單位 ${intern.sites.filter(s => !s.retired).length} 個（來源：${sourceLink(intern.source)}）${intern.sites.some(s => Number(s.first_choice_count)) ? '，有人填第一志願的：' : '，目前還沒有人填第一志願。'}</p>
            <div class="flex flex-wrap gap-1.5">${intern.sites.filter(s => Number(s.first_choice_count)).map(s => `<span class="text-xs rounded border border-slate-200 px-2 py-1 break-words">${esc(s.name)}：第一志願 ${Number(s.first_choice_count)} 人／名額 ${slotsText(s)}</span>`).join('')}</div>
            ${rows.length ? `<ul class="space-y-2">${rows.map(r => `<li class="rounded border border-slate-200 p-2.5 text-sm min-w-0">
                <div class="flex flex-wrap items-center justify-between gap-2"><span class="font-semibold text-slate-900 break-words">${esc(r.name)} <span class="font-mono text-xs text-slate-500">${esc(r.student_id)}</span> <span class="text-xs text-slate-500">${esc(r.class)}</span></span>${flowBadge(r.status)}</div>
                <ol class="list-decimal list-inside text-xs text-slate-700 break-words">${r.choices.map(c => `<li>${esc(c)}</li>`).join('') || '<li class="list-none text-slate-400">還沒填志願</li>'}</ol>
                <div class="mt-1 text-xs">${r.resume ? SecureDocs.fileChip(r.resume, '履歷') : '<span class="text-slate-400">沒有履歷</span>'}</div></li>`).join('')}</ul>`
                : '<p class="text-sm text-slate-500">還沒有學生填志願或上傳履歷。</p>'}`);
    }

    // ---------- 實習：班導看導師班志願 (12/28 起不用簽核，只看、收已繳交提醒) ----------
    function adviseesBox(d) {
        const rows = d.students.filter(r => r.status);
        const sent = d.students.filter(r => r.status === '已送科助').length;
        const notSent = d.students.length - sent - (d.pending || 0);
        return box(`導師班實習志願（${esc(d.class_name)}）<span class="text-sm font-normal text-emerald-800">已繳交 ${sent}／${d.students.length} 位</span>${d.pending ? ` <span class="text-sm font-normal text-amber-800">舊案件待你看 ${Number(d.pending)} 位</span>` : ''}`, `
            <p class="text-xs text-slate-600">學生送出後直接傳給科助彙整，不用你簽核；有學生繳交時你會收到提醒，可以在這裡看志願和履歷。${notSent > 0 ? `還有 ${notSent} 位沒繳交。` : ''}</p>
            ${rows.length ? `<ul class="space-y-2">${rows.map(r => `<li class="rounded border border-slate-200 p-2.5 text-sm min-w-0 space-y-1.5">
                <div class="flex flex-wrap items-center justify-between gap-2"><span class="font-semibold text-slate-900 break-words">${esc(r.name)} <span class="font-mono text-xs text-slate-500">${esc(r.student_id)}</span></span>${flowBadge(r.status)}</div>
                <ol class="list-decimal list-inside text-xs text-slate-700 break-words">${r.choices.map(c => `<li>${esc(c.name)}${c.role ? `｜${esc(c.role)}` : ''}</li>`).join('')}</ol>
                <div class="text-xs">${r.resume ? SecureDocs.fileChip(r.resume, '履歷') : '<span class="text-slate-400">沒有履歷</span>'}</div>
                ${r.advisor_comment ? `<div class="text-xs text-slate-600 break-words">你的意見：${esc(r.advisor_comment)}</div>` : ''}
            </li>`).join('')}</ul>` : '<p class="text-sm text-slate-500">導師班還沒有學生填實習志願。</p>'}`);
    }
    // ---------- 實習：科助彙整與實習單位管理 ----------
    function summaryBox(d) {
        const head = Array.from({ length: 5 }, (_, i) => `<th class="p-1.5 font-semibold whitespace-nowrap">第${i + 1}</th>`).join('');
        return box('實習志願彙整（學生已送出）', `
            <div class="flex flex-wrap items-center justify-between gap-2 text-sm"><span class="text-slate-700">已收到 <b>${d.students.length}</b> 位${d.waiting_advisor ? `，另有 ${Number(d.waiting_advisor)} 位是舊案件還在等導師看` : ''}</span>
                <a href="/api/internship/summary.csv" class="${btnGhost} text-xs">下載彙整表 (CSV)</a></div>
            <div class="overflow-x-auto"><table class="w-full min-w-[480px] text-xs border-collapse">
                <thead><tr class="bg-slate-50 text-slate-600"><th class="p-1.5 text-left">實習單位｜職缺</th><th class="p-1.5">名額</th>${head}</tr></thead>
                <tbody>${d.sites.map(x => `<tr class="border-t border-slate-100"><td class="p-1.5 break-words">${esc(x.name)}<span class="text-slate-500">｜${esc(x.role)}</span>${x.retired ? '<span class="text-amber-800">（已下架）</span>' : ''}</td>
                    <td class="p-1 text-center">${slotInput(x)}</td>${x.ranks.map(n => `<td class="p-1.5 text-center tabular-nums ${n ? 'font-bold text-slate-900' : 'text-slate-300'}">${n}</td>`).join('')}</tr>`).join('')}</tbody></table></div>
            <p class="text-[11px] text-slate-500">名額可以直接在表格裡填 (1–50，改完離開欄位就存)；留空是「未設定」，學生那邊顯示「依科辦公告」。</p>
            ${d.students.length ? `<ul class="space-y-1.5">${d.students.map(r => `<li class="rounded border border-slate-200 px-2.5 py-2 text-xs min-w-0 break-words">
                <b class="text-slate-900">${esc(r.name)}</b> <span class="font-mono text-slate-500">${esc(r.student_id)}</span> ${esc(r.class)} · ${r.choices.map((c, i) => `${i + 1}.${esc(c)}`).join('　')}
                <span class="block text-slate-500">${r.advisor_name ? `導師 ${esc(r.advisor_name)} 同意` : '送出'} ${esc(r.forwarded_at)}${r.advisor_comment ? `：${esc(r.advisor_comment)}` : ''}${r.has_resume ? '' : ' · 還沒上傳履歷'}</span></li>`).join('')}</ul>` : ''}`);
    }

    // 12/27：科辦端名額可以直接填；沒填顯示「未設定」(學生端維持「依科辦公告」)
    const STAFF_UNSET = '未設定';
    const staffSlotsText = s => (s.slots ? `${Number(s.slots)} 名` : STAFF_UNSET);
    function slotInput(x) {
        if (x.retired) return `<span class="text-slate-500 text-[11px]">${x.slots ? Number(x.slots) : STAFF_UNSET}</span>`;
        return `<input type="number" min="1" max="50" inputmode="numeric" value="${x.slots ? Number(x.slots) : ''}" placeholder="${STAFF_UNSET}" aria-label="${esc(x.name)} 名額"
            data-old="${x.slots ? Number(x.slots) : ''}" onchange="Projects.saveSlots('${esc(x.id)}', this)" class="w-16 border border-slate-300 rounded px-1.5 py-1 text-center text-xs tabular-nums placeholder:text-slate-400 placeholder:text-[11px]">`;
    }
    async function saveSlots(id, el) {
        const raw = el.value.trim(), slots = raw ? Number(raw) : null;
        if (slots !== null && (!Number.isInteger(slots) || slots < 1 || slots > 50)) { toast('名額要在 1–50 之間，沒公告就留空', 'error'); el.value = el.dataset.old; return; }
        try {
            const res = await api(`/api/internship/sites/${encodeURIComponent(id)}`, { method: 'PUT', json: { slots } });
            el.dataset.old = raw; toast(slots ? `名額已更新為 ${slots} 名` : '名額已清空 (未設定)');
            const site = (state.sites?.sites || []).find(s => s.id === id); if (site) site.slots = slots;
            const row = (state.summary?.sites || []).find(s => s.id === id); if (row) row.slots = slots;
        } catch (e) { toast(e.message, 'error'); el.value = el.dataset.old; }
    }

    const SITE_FORM = [['name', '單位名稱', 60, true], ['role', '實習職缺', 40, true], ['city', '地區', 40], ['slots', '名額', 2],
        ['period', '實習期間', 40], ['hours', '上班時間', 40], ['address', '地址', 80], ['contact', '聯絡窗口', 60], ['requirements', '條件', 200], ['description', '工作內容', 300]];
    function sitesAdminBox(sites) {
        return box('實習單位管理（科助）', `
            <p class="text-xs text-slate-600">學生在「實習志願序」看到的就是這份 (預設是${sourceLink(state.sites?.source)}的實習合作單位一覽表)；名額、地區留空時科辦這邊顯示「未設定」，學生看到「依科辦公告」。已經有學生填進志願的單位不能刪。</p>
            <button type="button" onclick="Projects.editSite('')" class="${btn} w-full sm:w-auto">新增實習單位</button>
            <ul class="space-y-1.5">${sites.map(x => `<li class="flex flex-wrap items-center justify-between gap-2 rounded border border-slate-200 px-2.5 py-2 text-sm min-w-0">
                <span class="min-w-0 break-words"><b>${esc(x.name)}</b> <span class="text-xs text-slate-500">${esc(x.role)} · 名額 ${staffSlotsText(x)}${x.retired ? ' · 已下架' : ''}</span></span>
                <span class="flex gap-1.5 shrink-0"><button type="button" onclick="Projects.editSite('${esc(x.id)}')" class="${btnGhost} text-xs py-1">修改</button>
                <button type="button" onclick="Projects.deleteSite('${esc(x.id)}')" class="border border-rose-300 text-rose-700 hover:bg-rose-50 text-xs rounded px-3 py-1">刪除</button></span></li>`).join('')}</ul>`);
    }
    function editSite(id) {
        const x = (state.sites?.sites || []).find(s => s.id === id) || {};
        openModal(id ? `修改實習單位：${x.name}` : '新增實習單位', `<form id="siteForm" class="space-y-2.5" onsubmit="Projects.saveSite(event, '${esc(id)}')">
            ${SITE_FORM.map(([k, label, max, req]) => `<label class="block text-sm font-semibold text-slate-700">${label}${req ? ' <span class="text-rose-700">*</span>' : ''}
                ${k === 'requirements' || k === 'description' ? `<textarea name="${k}" rows="2" maxlength="${max}" class="${inputCls} mt-1 font-normal">${esc(x[k] || '')}</textarea>`
                : `<input name="${k}" ${k === 'slots' ? 'type="number" min="1" max="50"' : `maxlength="${max}"`} ${req ? 'required' : ''} value="${esc(x[k] ?? '')}" class="${inputCls} mt-1 font-normal">`}</label>`).join('')}
            <div class="flex justify-end gap-2 pt-1"><button type="button" onclick="closeModal()" class="${btnGhost}">取消</button><button class="${btn}">儲存</button></div></form>`);
    }
    async function saveSite(ev, id) {
        ev.preventDefault();
        const f = ev.target, body = {};
        SITE_FORM.forEach(([k]) => { body[k] = k === 'slots' ? (f[k].value.trim() ? Number(f[k].value) : null) : f[k].value.trim(); });
        if (body.slots !== null && (!Number.isInteger(body.slots) || body.slots < 1 || body.slots > 50)) { toast('名額要在 1–50 之間，沒公告就留空', 'error'); return; }
        try {
            const res = await api(id ? `/api/internship/sites/${encodeURIComponent(id)}` : '/api/internship/sites', { method: id ? 'PUT' : 'POST', json: body });
            toast(res.message); closeModal(); loadProjects();
        } catch (e) { toast(e.message, 'error'); }
    }
    async function deleteSite(id) {
        const x = (state.sites?.sites || []).find(s => s.id === id);
        if (!x || !confirm(`確定要刪除「${x.name}」嗎？`)) return;
        try { const res = await api(`/api/internship/sites/${encodeURIComponent(id)}`, { method: 'DELETE' }); toast(res.message); loadProjects(); }
        catch (e) { toast(e.message, 'error'); }
    }

    async function decide(id, action) {
        let note = '';
        if (action === 'decline') {
            note = (prompt('婉拒原因（學生會看到，最多 500 字）') || '').trim();
            if (!note) { toast('婉拒請寫原因', 'error'); return; }
        }
        try { const res = await api(`/api/projects/teams/${Number(id)}/advisor-decision`, { json: { action, note } }); toast(res.message); loadProjects(); if (typeof pollStaffAlerts === 'function') pollStaffAlerts(); }
        catch (e) { toast(e.message, 'error'); }
    }
    async function review(id, stage, action) {
        const comment = (document.getElementById(`projComment-${Number(id)}-${stage}`)?.value || '').trim();
        let body = { action, comment };
        if (action === 'fail') {
            if (!comment) { toast('未通過請在評語寫審查意見，學生要照著寫回覆表送複評', 'error'); return; }
            if (!confirm('確定判定題目初審「未通過」？組員會被通知送初審複評。')) return;
        } else if (action === 'reject') {
            const r = await Interaction.askReject('專題審查', comment);
            if (!r) return;
            body = { action, comment: r.note, tag: r.tag };
        }
        if (stage==='midterm' && action==='approve' && document.getElementById('signBox'+id)) {
            body.signature_token=document.getElementById('signBox'+id).dataset.token;
            body.score=document.getElementById('score'+id).value;
            if(!body.signature_token)return toast('請先填分數並完成手寫簽名','error');
        }
        if (stage === 'midterm') body.version = state.adv.teams.find(t=>t.id===Number(id)).stages.find(s=>s.key===stage).versions.length+1;
        try { const res = await api(`/api/projects/teams/${Number(id)}/stages/${encodeURIComponent(stage)}/review`, { json: body }); toast(res.message); loadProjects(); if (typeof pollStaffAlerts === 'function') pollStaffAlerts(); }
        catch (e) { toast(e.message, 'error'); }
    }
    async function announce(stage, name) {
        if (!confirm(`要公告「${name}」結果，通知全部組員嗎？`)) return;
        try { const res = await api('/api/projects/results/announce', { json: { stage } }); toast(res.message); loadProjects(); }
        catch (e) { toast(e.message, 'error'); }
    }
    function setFilter(k) { state.filter = k; renderStaff(); }

    window.Projects = { load: loadProjects, createTeam, changeAdvisor, submitStage, checkFile, saveChoices, refreshChoices, filterSites, setInternCat, uploadResume, deleteResume, decide, review, announce, setFilter, setOffKind,
        submitInternship, withdrawInternship, editSite, saveSite, deleteSite, saveSlots };
    tabLoaders['tab-projects'] = loadProjects;
    tabLoaders['tab-internship'] = loadProjects;
    // 留言、退件後回來重新整理
    const prevChanged = window.onInteractionChanged;
    window.onInteractionChanged = function (kind, id) {
        if (typeof prevChanged === 'function') prevChanged(kind, id);
        const shown = id => document.getElementById(id) && !document.getElementById(id).classList.contains('hidden');
        if (kind === 'project' && (shown('tab-projects') || shown('tab-internship'))) loadProjects();
    };
})();
