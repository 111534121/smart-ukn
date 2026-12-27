// 全校班級課表 (115-1)：課表查詢 (校園生活) 與補課找時間 (老師)。後端 timetable 套件。

let ttOptions = null;
const TT_DAYS = [1, 2, 3, 4, 5];

async function ttLoadOptions() {
    if (!ttOptions) ttOptions = await api('/api/timetable/options');
    return ttOptions;
}

function ttPeriodTime(wd, p) {
    if (!ttOptions) return '';
    if (ttOptions.periods.unconfirmed.includes(p)) return '時間待確認';
    const t = (wd >= 6 ? ttOptions.periods.weekend : ttOptions.periods.weekday)[String(p)];
    return t ? `${t[0]}–${t[1]}` : '時間待確認';
}

// 課表格子：有週末的課才畫週六日；有晚上的課才畫到第 14 節
function ttGrid(items) {
    const days = [...TT_DAYS, ...[6, 7].filter(d => items.some(i => i.weekday === d))];
    const maxP = Math.max(10, ...items.map(i => i.period_end));
    const hasM = items.some(i => i.period_start === 0);
    const periods = [...(hasM ? [0] : []), ...Array.from({ length: maxP }, (_, i) => i + 1)];
    const cell = (d, p) => {
        const hits = items.filter(i => i.weekday === d && i.period_start <= p && p <= i.period_end);
        if (!hits.length) return '<td class="border border-slate-100 h-9"></td>';
        return `<td class="border border-slate-100 h-9 px-1 text-[10px] leading-tight ${hits[0].soft ? 'bg-slate-50 text-slate-500' : 'bg-ukn-100 text-ukn-900'}">${hits.map(h =>
            `<span class="block font-semibold">${escapeHtml(h.course_name)}</span><span class="block text-slate-500">${escapeHtml([h.classroom, h.teachers.join('、')].filter(Boolean).join(' · '))}</span>`).join('')}</td>`;
    };
    return `<div class="overflow-x-auto -mx-1 px-1"><table class="w-full min-w-[640px] table-fixed border-collapse text-center text-xs">
        <thead><tr class="text-slate-500"><th class="w-16"></th>${days.map(d => `<th class="py-1 font-semibold">週${WEEKDAY_TEXT[d]}</th>`).join('')}</tr></thead>
        <tbody>${periods.map(p => `<tr><td class="text-[10px] text-slate-500 leading-tight">${p === 0 ? 'M' : p}<br>${ttPeriodTime(1, p)}</td>${days.map(d => cell(d, p)).join('')}</tr>`).join('')}</tbody>
    </table></div>`;
}

// ---------- 課表查詢 ----------

async function loadTimetable() {
    const form = document.getElementById('timetableForm');
    form.innerHTML = skeletonHtml('text', 2);
    try { await ttLoadOptions(); } catch (e) { form.innerHTML = `<div class="text-sm text-rose-700">${escapeHtml(e.message)}</div>`; return; }
    document.getElementById('timetableNote').textContent = `${ttOptions.semester} 學期 · ${ttOptions.classes.length} 個班別 · 資料來源：官網課表查詢`;
    form.innerHTML = `
        <form onsubmit="event.preventDefault(); runTimetableQuery()" class="grid grid-cols-1 sm:grid-cols-[8rem_1fr_auto] gap-2">
            <select id="ttType" aria-label="查詢類型" onchange="ttFillList()" class="border border-slate-300 rounded px-3 py-2 bg-white text-sm">
                <option value="class">班級</option><option value="teacher">老師</option><option value="room">教室</option></select>
            <input id="ttQuery" list="ttList" maxlength="40" required placeholder="輸入或選擇，例如 資管五忠" aria-label="查詢內容" class="border border-slate-300 rounded px-3 py-2 text-sm min-w-0">
            <datalist id="ttList"></datalist>
            <button class="bg-ukn-800 hover:bg-ukn-900 text-white font-bold rounded px-5 py-2 text-sm">查詢</button>
        </form>`;
    ttFillList();
}

function ttFillList() {
    const type = document.getElementById('ttType').value;
    const list = type === 'class' ? ttOptions.classes.map(c => c.class_name || c.label) : type === 'teacher' ? ttOptions.teachers : ttOptions.rooms;
    document.getElementById('ttList').innerHTML = [...new Set(list)].map(x => `<option value="${escapeHtml(x)}">`).join('');
    document.getElementById('ttQuery').placeholder = type === 'class' ? '例如 資管五忠' : type === 'teacher' ? '例如 彭賓鈺' : '例如 C4100';
}

async function runTimetableQuery() {
    const out = document.getElementById('timetableResult');
    const type = document.getElementById('ttType').value, q = document.getElementById('ttQuery').value.trim();
    if (!q) { toast('請輸入要查的班級、老師或教室', 'error'); return; }
    let r;
    try { r = await api(`/api/timetable/query?type=${type}&q=${encodeURIComponent(q)}`); }
    catch (e) { out.innerHTML = `<div class="text-sm text-rose-700">${escapeHtml(e.message)}</div>`; return; }
    const hints = r.target.hints || [];
    out.innerHTML = `
        <div class="space-y-2">
            <div class="font-bold text-slate-900">${escapeHtml(r.target.label)}${r.target.class_name && r.target.class_name !== r.target.label ? `<span class="text-sm font-normal text-slate-500">（${escapeHtml(r.target.class_name)}）</span>` : ''}</div>
            ${hints.map(h => `<div class="text-xs text-amber-900 bg-amber-50 border border-amber-200 rounded px-2.5 py-1.5">${escapeHtml(h)}</div>`).join('')}
            ${ttGrid(r.data)}
        </div>`;
}

// ---------- 補課找時間 (老師) ----------

let makeupPicked = new Set(), makeupLast = null;

async function loadMakeup() {
    const form = document.getElementById('makeupForm');
    const intro = document.querySelector('#tab-makeup .border-b p');
    if (!isLoggedIn() || !['老師', '行政人員'].includes(currentUser.role)) {
        // 12/27：學生、家長、訪客直接打網址進來 → 說明這是老師功能 (選單和全部功能本來就不顯示)
        if (intro) intro.classList.add('hidden');
        document.getElementById('makeupResult').innerHTML = '';
        form.innerHTML = `<div role="status" class="rounded border border-amber-300 bg-amber-50 px-4 py-3 text-sm text-amber-900 space-y-1">
            <div class="font-bold">這是老師使用的功能</div>
            <div>「補課找時間」給老師找補課的共同空堂並發停調課通知${isLoggedIn() ? '，學生和家長不需要使用。要看自己的課表請到「課表查詢」或首頁的本週課表。' : '；老師請先登入。'}</div>
            <div class="flex flex-wrap gap-2 pt-1">${isLoggedIn() ? `<button type="button" onclick="switchTab('${HOME_TAB}')" class="border border-amber-400 bg-white rounded px-3 py-1.5 text-sm font-semibold">回首頁</button>` : '<a href="/login" class="border border-amber-400 bg-white rounded px-3 py-1.5 text-sm font-semibold">老師登入</a>'}</div></div>`;
        return;
    }
    if (intro) intro.classList.remove('hidden');
    try { await ttLoadOptions(); } catch (e) { form.innerHTML = `<div class="text-sm text-rose-700">${escapeHtml(e.message)}</div>`; return; }
    const groups = {};
    ttOptions.classes.forEach(c => (groups[c.program] = groups[c.program] || []).push(c));
    const programs = Object.keys(groups).sort((a, b) => (groups[b][0].day - groups[a][0].day) || a.localeCompare(b));
    form.innerHTML = `
        <div class="space-y-2">
            <div class="text-xs font-semibold text-slate-600">要補課的班級（可多選、可跨科系跨年級）</div>
            <div id="makeupChips" class="flex flex-wrap gap-1.5"></div>
            <div class="max-h-72 overflow-y-auto border border-slate-200 rounded divide-y divide-slate-100">${programs.map(p => `
                <details ${p.includes('資管') ? 'open' : ''}><summary class="cursor-pointer px-3 py-2 text-sm font-semibold text-slate-800">${escapeHtml(p.replace(/^\w\d+|^\d+/, ''))}${groups[p][0].day ? '' : '<span class="text-[11px] font-normal text-slate-500">（夜間／在職）</span>'}</summary>
                    <div class="px-3 pb-2 grid grid-cols-2 sm:grid-cols-4 gap-1">${groups[p].map(c => `<label class="text-xs flex items-center gap-1.5 min-w-0"><input type="checkbox" value="${escapeHtml(c.label)}" onchange="toggleMakeupClass(this)" ${makeupPicked.has(c.label) ? 'checked' : ''}><span class="truncate">${escapeHtml(c.class_name || `${c.grade}年級${c.section}班`)}</span>${c.hints.length ? '<span class="text-amber-700" title="' + escapeHtml(c.hints.join('；')) + '">*</span>' : ''}</label>`).join('')}</div></details>`).join('')}
            </div>
            <div class="flex flex-wrap items-center justify-between gap-2">
                <span class="flex flex-col gap-1">
                    <label class="text-sm flex items-center gap-2"><input type="checkbox" id="makeupOnlyFree"> 只看完全空堂</label>
                    <label class="text-sm flex items-center gap-2"><input type="checkbox" id="makeupNeedRoom"> 只看有空教室的時段</label>
                </span>
                <button type="button" onclick="runMakeupSearch()" class="bg-ukn-800 hover:bg-ukn-900 text-white font-bold rounded px-5 py-2 text-sm">找共同空堂</button>
            </div>
            <p class="text-[11px] text-slate-500">* 分組／選修用的班別或開課單位。自習、班週會、教師諮詢時間另外標出，要跟導師確認才能用。</p>
        </div>`;
    renderMakeupChips();
}

function toggleMakeupClass(el) {
    if (el.checked && makeupPicked.size >= 12) { el.checked = false; toast('一次最多選 12 個班級', 'error'); return; }
    el.checked ? makeupPicked.add(el.value) : makeupPicked.delete(el.value);
    renderMakeupChips();
}

function renderMakeupChips() {
    const box = document.getElementById('makeupChips');
    if (!box) return;
    const name = l => ttOptions.classes.find(c => c.label === l)?.class_name || l;
    box.innerHTML = makeupPicked.size ? [...makeupPicked].map(l => `<span class="text-xs bg-ukn-50 border border-ukn-200 text-ukn-900 rounded px-2 py-0.5">${escapeHtml(name(l))}</span>`).join('') : '<span class="text-xs text-slate-400">還沒選班級</span>';
}

async function runMakeupSearch() {
    const out = document.getElementById('makeupResult');
    if (!makeupPicked.size) { toast('請至少選一個要補課的班級', 'error'); return; }
    let r;
    try { r = await api('/api/timetable/makeup-slots', { json: { classes: [...makeupPicked], need_room: document.getElementById('makeupNeedRoom').checked, only_free: document.getElementById('makeupOnlyFree').checked } }); }
    catch (e) { out.innerHTML = `<div class="text-sm text-rose-700">${escapeHtml(e.message)}</div>`; return; }
    makeupLast = r;
    const periods = Array.from({ length: 10 }, (_, i) => i + 1);
    const slot = (d, p) => r.slots.find(s => s.weekday === d && s.period === p);
    out.innerHTML = `
        <div class="space-y-2 pt-2">
            <div class="text-sm font-bold text-slate-900">${escapeHtml(r.message)}${r.teacher ? `<span class="text-xs font-normal text-slate-500">（已排除 ${escapeHtml(r.teacher)} 老師自己的課）</span>` : ''}</div>
            <div class="overflow-x-auto -mx-1 px-1"><table class="w-full min-w-[520px] table-fixed border-collapse text-center text-xs">
                <thead><tr class="text-slate-500"><th class="w-16"></th>${TT_DAYS.map(d => `<th class="py-1 font-semibold">週${WEEKDAY_TEXT[d]}</th>`).join('')}</tr></thead>
                <tbody>${periods.map(p => `<tr><td class="text-[10px] text-slate-500 leading-tight">${p}<br>${ttPeriodTime(1, p)}</td>${TT_DAYS.map(d => {
                    const s = slot(d, p);
                    if (!s) return '<td class="border border-slate-100 h-9 bg-slate-100"></td>';
                    const soft = s.kind === 'soft';
                    return `<td class="border border-slate-100 h-9 p-0"><button type="button" onclick="openMakeupNotice(${d}, ${p})" title="${soft ? '原本是班週會／自習，需跟導師確認' : '完全空堂'}" class="w-full h-full text-[11px] font-semibold ${soft ? 'bg-violet-50 text-violet-900 border border-dashed border-violet-300' : 'bg-emerald-50 text-emerald-800'} hover:ring-2 hover:ring-inset hover:ring-ukn-600">${soft ? '週會／自習' : '空堂'}</button></td>`;
                }).join('')}</tr>`).join('')}</tbody></table></div>
            <div class="flex flex-wrap gap-x-4 gap-y-1 text-[11px] text-slate-600">
                <span><span class="inline-block w-3 h-3 align-middle rounded-sm bg-emerald-100 border border-emerald-300 mr-1"></span>空堂：都沒課</span>
                <span><span class="inline-block w-3 h-3 align-middle rounded-sm bg-violet-100 border border-dashed border-violet-400 mr-1"></span>週會／自習：原本是班週會、自習或教師諮詢時間，需跟導師確認</span>
            </div>
            <p class="text-[11px] text-slate-500">點格子發停調課通知。</p>
        </div>`;
}

function nextDateFor(weekday) {
    const d = new Date();
    d.setDate(d.getDate() + ((weekday - (d.getDay() || 7) + 7) % 7 || 7));
    return d.toISOString().slice(0, 10);
}

async function openMakeupNotice(weekday, period) {
    const s = makeupLast?.slots.find(x => x.weekday === weekday && x.period === period);
    if (!s) return;
    let allowed = [];
    try { allowed = (await api('/api/campus/course-changes/classes')).data || []; } catch (e) { allowed = []; }
    const classes = makeupLast.classes.map(c => ({ ...c, ok: !!c.class_name && allowed.includes(c.class_name) }));
    // 同一天往後連續的空堂：可以一次補 1～3 節
    let maxLen = 1;
    while (maxLen < 3 && makeupLast.slots.some(x => x.weekday === weekday && x.period === period + maxLen && x.kind === s.kind)) maxLen++;
    openModal('發停調課通知（補課）', `
        <form onsubmit="submitMakeupNotice(event, ${weekday}, ${period})" class="space-y-3 text-sm">
            <div class="rounded bg-slate-50 border border-slate-200 px-3 py-2">補課時段：週${WEEKDAY_TEXT[weekday]} 第 ${period} 節起（${ttPeriodTime(weekday, period)}）</div>
            ${s.kind === 'soft' ? `<div class="rounded bg-violet-50 border border-violet-300 text-violet-900 px-3 py-2 text-xs">這個時段原本是${escapeHtml(s.soft_courses.join('、'))}${s.soft_classes.length ? `（${escapeHtml(s.soft_classes.map(l => ttOptions.classes.find(c => c.label === l)?.class_name || l).join('、'))}）` : ''}，不是完全空堂，請先跟導師確認再發通知。</div>` : ''}
            <div class="space-y-1">${classes.map(c => `<div class="text-xs ${c.ok ? 'text-slate-700' : 'text-rose-700'}">${c.ok ? '✓' : '✕'} ${escapeHtml(c.class_name || c.label)}${c.ok ? '' : '：不是你任教或導師班，不能發通知'}</div>`).join('')}</div>
            <label class="block"><span class="text-xs font-semibold text-slate-600">課程名稱 *</span><input name="course_name" required maxlength="100" class="mt-1 w-full border border-slate-300 rounded px-3 py-2"></label>
            <div class="grid grid-cols-2 gap-2">
                <label class="block"><span class="text-xs font-semibold text-slate-600">原上課日期 *</span><input type="date" name="orig_date" required class="mt-1 w-full border border-slate-300 rounded px-2 py-2"></label>
                <label class="block"><span class="text-xs font-semibold text-slate-600">原節次 *</span><input name="orig_periods" required maxlength="5" placeholder="例如 3-4" class="mt-1 w-full border border-slate-300 rounded px-2 py-2"></label>
                <label class="block"><span class="text-xs font-semibold text-slate-600">補課日期 *</span><input type="date" name="new_date" required value="${nextDateFor(weekday)}" class="mt-1 w-full border border-slate-300 rounded px-2 py-2"></label>
                <label class="block"><span class="text-xs font-semibold text-slate-600">補幾節</span><select name="len" class="mt-1 w-full border border-slate-300 rounded px-2 py-2 bg-white">${Array.from({ length: maxLen }, (_, i) => `<option value="${i + 1}">${i + 1} 節</option>`).join('')}</select></label>
            </div>
            <label class="block"><span class="text-xs font-semibold text-slate-600">補課教室</span>${s.free_rooms ? `<select name="new_room" class="mt-1 w-full border border-slate-300 rounded px-2 py-2 bg-white"><option value="">（原教室）</option>${s.free_rooms.map(x => `<option>${escapeHtml(x)}</option>`).join('')}</select>` : '<input name="new_room" maxlength="20" class="mt-1 w-full border border-slate-300 rounded px-3 py-2">'}</label>
            <label class="block"><span class="text-xs font-semibold text-slate-600">原因</span><input name="reason" maxlength="200" class="mt-1 w-full border border-slate-300 rounded px-3 py-2"></label>
            <div class="flex justify-end gap-2"><button type="button" onclick="closeModal()" class="border border-slate-300 rounded px-4 py-2 font-semibold">取消</button>
                <button class="bg-ukn-800 hover:bg-ukn-900 text-white font-bold rounded px-4 py-2" ${classes.some(c => c.ok) ? '' : 'disabled'}>發布通知</button></div>
        </form>`);
}

async function submitMakeupNotice(e, weekday, period) {
    e.preventDefault();
    const f = new FormData(e.target);
    const newDate = f.get('new_date');
    if (new Date(newDate + 'T00:00:00').getDay() !== weekday % 7) { toast(`補課日期要選星期${WEEKDAY_TEXT[weekday]}`, 'error'); return; }
    const len = Number(f.get('len') || 1);
    const body = { kind: '停課', course_name: String(f.get('course_name')).trim(), orig_date: f.get('orig_date'), orig_periods: String(f.get('orig_periods')).trim(),
        new_date: newDate, new_periods: len > 1 ? `${period}-${period + len - 1}` : String(period), new_room: f.get('new_room') || '', reason: String(f.get('reason') || '').trim() };
    const allowed = (await api('/api/campus/course-changes/classes').catch(() => ({ data: [] }))).data || [];
    const targets = makeupLast.classes.filter(c => c.class_name && allowed.includes(c.class_name));
    const done = [], failed = [];
    for (const c of targets) {
        try { await api('/api/campus/course-changes', { json: { ...body, class_name: c.class_name } }); done.push(c.class_name); }
        catch (err) { failed.push(`${c.class_name}：${err.message}`); }
    }
    if (done.length) { closeModal(); toast(`已通知 ${done.join('、')}`); }
    if (failed.length) toast(failed.join('；'), 'error');
}

tabLoaders['tab-timetable'] = loadTimetable;
tabLoaders['tab-makeup'] = loadMakeup;
