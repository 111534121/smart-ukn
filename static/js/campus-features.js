// Smart UKN 新功能畫面：行事曆月曆、AI 智慧校規、選課檢查、證照審核、獎助學金、宿舍與總務、
// 教室 / 櫃子租借、校園地圖與老師辦公室、天氣交通、班級通知。
// 依賴 campus-shell.js (api、toast、openModal、tabLoaders…) 與 index.html (currentUser、escapeHtml…)。

const WEEKDAY_TEXT = ['', '一', '二', '三', '四', '五', '六', '日'];
const esc = s => escapeHtml(s);

function campusFeaturesInit() {
    Object.assign(tabLoaders, {
        'tab-home': () => { if (isStaff()) { loadStaffHome(); loadLeaveReview(); if (typeof loadAppReview === 'function') loadAppReview(); } },
        'tab-calendar': () => calendarShift(0),
        'tab-plan': loadPlan,
        'tab-graduation': () => loadCurriculumMap(),
        'tab-certs': loadCerts,
        'tab-scholarship': () => { loadScholarshipMatch(); loadScholarships(); loadScholarshipApps(); },
        'tab-services': () => { loadDorm(); loadDormLeaves(); loadAffairs(); },
        'tab-rent': () => {
            loadRooms();
            // 櫃子是學生用的，老師 / 行政人員只看教室借用 (櫃子繳費在後台處理)
            if (isStaff()) document.getElementById('lockersBody').closest('section').classList.add('hidden');
            else loadLockers();
        },
        'tab-events': () => loadEvents(),
        'tab-lostfound': () => loadLostFound(),
        'tab-map': () => { loadMap(); loadTeachers(); loadOfficeHourBooking(); },
        'tab-traffic': () => { loadWeatherDetail(); loadTransport(); },
        'tab-notices': loadNotices,
        'tab-myschedule': loadMySchedule,
        'tab-classattend': () => loadClassAttendance(),
        'tab-counseling': () => loadCounseling(),
        'tab-myclass': () => loadClassOverview(),
    });
    const roomDate = document.getElementById('roomDate');
    roomDate.value = nextWeekday();
    roomDate.addEventListener('change', loadRooms);
    document.getElementById('mapSearch').addEventListener('keydown', e => { if (e.key === 'Enter') findOnMap(); });
    document.getElementById('eventsSearch').addEventListener('keydown', e => { if (e.key === 'Enter') loadEvents(); });
    document.getElementById('eventsOpenOnly').addEventListener('change', loadEvents);
    loadChecklistDocState();
}

function nextWeekday() {
    const d = new Date();
    d.setDate(d.getDate() + 1);
    while (d.getDay() === 0 || d.getDay() === 6) d.setDate(d.getDate() + 1);
    return isoDate(d);
}

function isoDate(d) {
    return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
}

function statusBadge(text, tone) {
    const tones = { green: 'bg-emerald-50 border-emerald-200 text-emerald-800', amber: 'bg-amber-50 border-amber-200 text-amber-900',
        red: 'bg-rose-50 border-rose-200 text-rose-800', blue: 'bg-ukn-50 border-ukn-200 text-ukn-800', gray: 'bg-slate-100 border-slate-200 text-slate-600' };
    return `<span class="inline-block text-[11px] font-bold border rounded px-1.5 py-0.5 whitespace-nowrap ${tones[tone] || tones.gray}">${esc(text)}</span>`;
}

function fileLinks(files) {
    return (files || []).map(f => f.type === 'image'
        ? `<a href="${esc(f.url)}" target="_blank" rel="noopener"><img src="${esc(f.url)}" alt="${esc(f.name)}" class="w-16 h-16 object-cover rounded border border-slate-200"></a>`
        : `<a href="${esc(f.url)}" target="_blank" rel="noopener" class="inline-flex items-center gap-1 text-xs border border-slate-300 rounded px-2 py-1 hover:border-ukn-500">📄 ${esc(f.name)}</a>`).join('');
}

// =====================================================================
// 行事曆：月曆
// =====================================================================

let calYear = null, calMonth = null, calData = null;
const CAL_KNOWN = ['申辦', '考試', '繳費', '放假', '活動', '教務', '獎助', '個人', '班務', '會議', '通知'];

function calendarShift(step) {
    if (step === 0 || calYear === null) {
        const n = new Date();
        calYear = n.getFullYear();
        calMonth = n.getMonth() + 1;
    } else {
        calMonth += step;
        if (calMonth < 1) { calMonth = 12; calYear--; }
        if (calMonth > 12) { calMonth = 1; calYear++; }
    }
    refreshCalendar();
}

function setupCalendarLegend() {
    if (!isStaff()) return;
    document.querySelectorAll('[data-cal-student]').forEach(el => el.classList.add('hidden'));
    document.querySelectorAll('[data-cal-staff]').forEach(el => { el.classList.remove('hidden'); el.classList.add('flex'); });
}

async function refreshCalendar() {
    setupCalendarLegend();
    if (calYear === null) return;
    document.getElementById('calMonthTitle').textContent = `${calYear} 年 ${calMonth} 月`;
    try {
        calData = await api(`/api/campus/calendar/month?year=${calYear}&month=${calMonth}`);
        renderCalendar();
    } catch (e) {
        document.getElementById('calGrid').innerHTML = `<div class="col-span-7 bg-white p-6 text-center text-sm text-rose-700">${esc(e.message)}</div>`;
    }
}

function eventsOn(day) {
    return calData.events.filter(e => e.start_date <= day && e.end_date >= day);
}

function isLongEvent(e) {
    return e.end_date && e.end_date !== e.start_date && (new Date(e.end_date) - new Date(e.start_date)) / 86400000 > 3;
}

function eventStatus(e) {
    const today = calData.today;
    // 會議、班級通知是「某一天的事」，不是有截止日的期間
    if (e.type === 'meeting' || e.type === 'notice') {
        if (e.type === 'meeting' && e.title.endsWith('（已取消）')) return { text: '已取消', tone: 'gray' };
        if (e.start_date < today) return { text: '已過', tone: 'gray' };
        if (e.start_date === today) return { text: '今天', tone: 'red' };
        return { text: `${Math.round((new Date(e.start_date) - new Date(today)) / 86400000)} 天後`, tone: 'blue' };
    }
    if (e.expired) return { text: '已截止', tone: 'gray' };
    if (e.start_date > today) {
        const days = Math.round((new Date(e.start_date) - new Date(today)) / 86400000);
        return { text: `${days} 天後開始`, tone: 'blue' };
    }
    const left = Math.round((new Date(e.end_date) - new Date(today)) / 86400000);
    return left === 0 ? { text: '今天截止', tone: 'red' } : { text: `進行中 · 剩 ${left} 天`, tone: left <= 3 ? 'red' : 'green' };
}

function renderCalendar() {
    const start = new Date(calData.grid_start + 'T00:00:00');
    const cells = [];
    for (let i = 0; i < 42; i++) {
        const d = new Date(start);
        d.setDate(start.getDate() + i);
        const iso = isoDate(d);
        const inMonth = d.getMonth() + 1 === calMonth;
        const weekend = d.getDay() === 0 || d.getDay() === 6;
        const holiday = calData.holidays[iso];
        const isOff = holiday ? holiday.is_holiday : weekend;
        // 12/27 超過 3 天的期間 (例「申請轉系…」整個月) 不再每一格都寫一次：只在開始日、結束日、每週第一格顯示，
        // 其他天不佔格子 (點那天的詳細仍列得到)，不然整月重複幾十次、把當天其他事項擠掉
        const evs = eventsOn(iso).filter(e => !isLongEvent(e) || e.start_date === iso || e.end_date === iso || i % 7 === 0);
        const chips = evs.slice(0, 3).map(e => {
            const cat = CAL_KNOWN.includes(e.category) ? e.category : '活動';
            const mark = isLongEvent(e) && e.start_date !== iso ? (e.end_date === iso ? '截止｜' : '⋯') : '';
            return `<button type="button" onclick="event.stopPropagation(); openEventDetail('${esc(e.key)}')"
                class="cal-ev cal-cat-${cat} ${e.expired ? 'expired' : ''} block w-full text-left truncate text-[11px] leading-5 px-1 rounded-sm" title="${esc(e.title)}">${mark}${esc(e.title)}</button>`;
        }).join('');
        cells.push(`
            <div role="button" tabindex="0" onclick="openDayDetail('${iso}')" onkeydown="if(event.key==='Enter')openDayDetail('${iso}')"
                class="min-h-[5.5rem] sm:min-h-[7rem] p-1 sm:p-1.5 space-y-0.5 cursor-pointer ${isOff ? 'bg-rose-50/70' : 'bg-white'} ${inMonth ? '' : 'opacity-45'} hover:bg-ukn-50">
                <div class="flex items-center justify-between gap-1">
                    <span class="text-xs font-bold ${iso === calData.today ? 'bg-ukn-800 text-white rounded-full w-6 h-6 flex items-center justify-center' : isOff ? 'text-rose-600' : 'text-slate-700'}">${d.getDate()}</span>
                    ${holiday ? `<span class="text-[10px] truncate ${holiday.is_holiday ? 'text-rose-600 font-semibold' : 'text-slate-500'}" title="${esc(holiday.name)}">${holiday.is_holiday ? esc(holiday.name) : '補班'}</span>` : ''}
                </div>
                <div class="hidden sm:block space-y-0.5">${chips}${evs.length > 3 ? `<div class="text-[10px] text-slate-500 px-1">+${evs.length - 3} 項</div>` : ''}</div>
                <div class="sm:hidden flex flex-wrap gap-0.5">${evs.slice(0, 4).map(e => `<span class="w-1.5 h-1.5 rounded-full ${e.expired ? 'bg-slate-300' : 'bg-accent-500'}"></span>`).join('')}</div>
            </div>`);
    }
    document.getElementById('calGrid').innerHTML = cells.join('');
    document.getElementById('calSourceNote').textContent = '國定假日：行政院人事行政總處辦公日曆表（自動抓取）· 學校事項：' + (isStaff() ? '校曆 · 班務：導師班請假與我發的通知期限 · 我的線上會議' : '校曆、申辦期限、線上會議與班級通知')
        + (calData.ukn_synced_at ? `，康寧官網行事曆 ${calData.ukn_synced_at.slice(0, 10)} 同步` : '');
}

function openDayDetail(iso) {
    const evs = eventsOn(iso);
    const holiday = calData.holidays[iso];
    const d = new Date(iso + 'T00:00:00');
    openModal(`${d.getMonth() + 1} 月 ${d.getDate()} 日（${WEEKDAY_TEXT[d.getDay() || 7]}）`, `
        ${holiday ? `<div class="rounded border px-3 py-2 ${holiday.is_holiday ? 'bg-rose-50 border-rose-200 text-rose-800' : 'bg-slate-50 border-slate-200'}">${holiday.is_holiday ? '🎌 放假：' : '🏢 補行上班：'}${esc(holiday.name)}</div>` : ''}
        ${evs.length ? evs.map(e => `
            <button type="button" onclick="openEventDetail('${esc(e.key)}')" class="w-full text-left rounded border border-slate-200 px-3 py-2 hover:border-ukn-400 ${e.expired ? 'opacity-60' : ''}">
                <div class="flex items-center justify-between gap-2"><span class="font-semibold ${e.expired ? 'line-through text-slate-500' : 'text-slate-900'}">${esc(e.title)}</span>${statusBadge(eventStatus(e).text, eventStatus(e).tone)}</div>
                <div class="text-[11px] text-slate-500">${mmdd(e.start_date)}${e.end_date !== e.start_date ? ` – ${mmdd(e.end_date)}` : ''} · ${esc(e.category)}</div>
            </button>`).join('') : '<p class="text-slate-500">這天沒有事項。</p>'}
        ${isLoggedIn() ? `<button type="button" onclick="openAddEventModal('${iso}')" class="w-full border border-dashed border-ukn-300 text-ukn-800 rounded py-2 hover:bg-ukn-50">＋ 在這天新增我的行程</button>` : ''}`);
}

function openEventDetail(key) {
    const e = calData.events.find(x => x.key === key);
    if (!e) return;
    const st = eventStatus(e);
    const chk = e.detail?.checklist;
    const range = `${e.start_date.replace(/-/g, '/')}${e.end_date !== e.start_date ? ` – ${e.end_date.replace(/-/g, '/')}` : ''}`;
    let body = `
        <div class="flex flex-wrap items-center gap-2">${statusBadge(st.text, st.tone)} ${statusBadge(e.category, 'blue')} ${e.source ? statusBadge(e.source, 'gray') : ''}</div>
        <div class="text-slate-600">📆 ${range}</div>
        ${e.expired ? '<div class="rounded bg-slate-100 border border-slate-200 px-3 py-2 text-slate-600">此事項已截止。若錯過期限，請直接洽承辦單位詢問補救方式。</div>' : ''}
        ${e.detail?.description ? `<p class="leading-relaxed">${esc(e.detail.description)}</p>` : ''}
        ${e.detail?.note ? `<p class="leading-relaxed whitespace-pre-line">${esc(e.detail.note)}</p>` : ''}`;
    if (chk) {
        body += `
            <div class="rounded border border-ukn-200 bg-ukn-50/50 p-3 space-y-2">
                <div class="font-bold text-ukn-900">📋 申請需要的東西：${esc(chk.business_name)}</div>
                ${chk.required_docs.length ? `<div><div class="text-xs font-semibold text-slate-600">要準備的資料</div><ul class="list-disc pl-5 text-sm">${chk.required_docs.map(d => `<li>${esc(d)}</li>`).join('')}</ul></div>` : ''}
                ${chk.steps.length ? `<div><div class="text-xs font-semibold text-slate-600">辦理步驟</div><ol class="list-decimal pl-5 text-sm space-y-0.5">${chk.steps.map(s => `<li>${esc(s)}</li>`).join('')}</ol></div>` : ''}
                <div class="text-xs text-slate-600">📍 ${esc(chk.office)}：${esc(chk.office_location)} · ${esc(chk.contact_phone)}${chk.office_hours ? ` · ${esc(chk.office_hours)}` : ''}</div>
                <div class="flex flex-wrap gap-2 pt-1">
                    ${chk.form_download_url ? `<a href="${esc(chk.form_download_url)}" class="text-xs border border-slate-300 bg-white rounded px-2 py-1 hover:border-ukn-500">下載申請表</a>` : ''}
                    ${chk.system_url ? `<a href="${esc(chk.system_url)}" target="_blank" rel="noopener noreferrer" class="text-xs border border-slate-300 bg-white rounded px-2 py-1 hover:border-ukn-500">線上系統 ↗</a>` : ''}
                    <button type="button" onclick="closeModal(); jumpToChecklist(${Number(chk.item_id)})" class="text-xs bg-ukn-800 text-white rounded px-2 py-1">開始辦理並追蹤進度 ➔</button>
                </div>
            </div>`;
    } else if (e.detail?.system_url) {
        body += `<a href="${esc(e.detail.system_url)}" target="_blank" rel="noopener noreferrer" class="inline-block text-xs border border-slate-300 rounded px-2 py-1">前往線上系統 ↗</a>`;
    }
    if (e.detail?.goto) {
        body += `<button type="button" onclick="closeModal(); switchTab('${esc(e.detail.goto.tab)}')" class="text-xs bg-ukn-800 text-white rounded px-2 py-1">${esc(e.detail.goto.label)} ➔</button>`;
    }
    if (e.type === 'personal') {
        body += `<button type="button" onclick="deleteMyEvent(${Number(e.id)})" class="text-xs text-rose-700 border border-rose-200 rounded px-2 py-1 hover:bg-rose-50">從我的月曆刪除</button>`;
    }
    openModal(e.title, body);
}

function openAddEventModal(date) {
    if (!isLoggedIn()) { openModal('新增行程', loginPrompt('登入後就能新增自己的行程。')); return; }
    const d = date || calData?.today || isoDate(new Date());
    openModal('新增我的行程', `
        <form onsubmit="submitMyEvent(event)" class="space-y-3">
            <div><label class="block text-xs font-semibold text-slate-600 mb-1">行程名稱</label><input name="title" required maxlength="80" class="w-full border border-slate-300 rounded px-3 py-2"></div>
            <div class="grid grid-cols-2 gap-2">
                <div><label class="block text-xs font-semibold text-slate-600 mb-1">開始</label><input type="date" name="start_date" value="${d}" required class="w-full border border-slate-300 rounded px-3 py-2"></div>
                <div><label class="block text-xs font-semibold text-slate-600 mb-1">結束 (選填)</label><input type="date" name="end_date" class="w-full border border-slate-300 rounded px-3 py-2"></div>
            </div>
            <div><label class="block text-xs font-semibold text-slate-600 mb-1">備註</label><textarea name="note" rows="2" maxlength="300" class="w-full border border-slate-300 rounded px-3 py-2"></textarea></div>
            <button class="w-full bg-ukn-800 hover:bg-ukn-900 text-white font-bold rounded py-2">新增</button>
        </form>`);
}

async function submitMyEvent(event) {
    event.preventDefault();
    const f = new FormData(event.target);
    const btn = event.target.querySelector('button:not([type="button"])');
    if (btn) btn.disabled = true;
    try {
        await api('/api/campus/my-events', { json: { title: f.get('title'), start_date: f.get('start_date'), end_date: f.get('end_date') || f.get('start_date'), note: f.get('note') } });
        closeModal();
        toast('已新增到你的月曆');
        refreshCalendar();
        loadHomeUpcoming();
    } catch (e) { toast(e.message, 'error'); }
    finally { if (btn) btn.disabled = false; }
}

async function deleteMyEvent(id) {
    if (!confirm('確定要刪除這個行程？')) return;
    try {
        await api(`/api/campus/my-events/${id}`, { method: 'DELETE' });
        closeModal();
        toast('已刪除');
        refreshCalendar();
    } catch (e) { toast(e.message, 'error'); }
}

// 申辦資料自評表 (index.html 的申辦卡片)
let checklistDocState = {};
async function loadChecklistDocState() {
    if (!isLoggedIn()) return;
    try { checklistDocState = (await api('/api/campus/checklist-docs')).data; } catch (e) { checklistDocState = {}; }
    applyChecklistDocState();
}

function applyChecklistDocState() {
    document.querySelectorAll('[data-doc-item]').forEach(el => {
        el.checked = (checklistDocState[el.dataset.docItem] || []).includes(Number(el.dataset.docIndex));
    });
    document.querySelectorAll('[data-doc-summary]').forEach(el => {
        const boxes = document.querySelectorAll(`[data-doc-item="${el.dataset.docSummary}"]`);
        const done = [...boxes].filter(b => b.checked).length;
        el.textContent = boxes.length ? (done === boxes.length ? '✓ 資料都準備好了，可以去辦理了！' : `已準備 ${done} / ${boxes.length} 項`) : '';
        el.className = `text-[11px] ${done === boxes.length && boxes.length ? 'text-emerald-700 font-semibold' : 'text-slate-500'}`;
    });
}

async function toggleDocCheck(el) {
    if (!isLoggedIn()) { el.checked = !el.checked; toast('登入後才能保存準備進度', 'error'); return; }
    try {
        checklistDocState = (await api('/api/campus/checklist-docs', { json: { item_id: Number(el.dataset.docItem), doc_index: Number(el.dataset.docIndex), done: el.checked } })).data;
        applyChecklistDocState();
    } catch (e) { el.checked = !el.checked; toast(e.message, 'error'); }
}

// =====================================================================
// 選課檢查：220 學分與撞修
// =====================================================================

let planOfferings = [], planChosen = new Set(), planManualPassed = new Set(), planCourses = [], planTimer = null;
let planSaved = null;          // 學生存過的選課 {offering_ids, saved_at, synced_by}；沒存過為 null
let planAdvisory = null;       // 導師選課建議 {offering_ids, note, teacher_name, updated_at}
let planLastCheck = null;      // 最近一次 /check 的結果 (儲存按鈕要知道有沒有錯誤)
let planClassRows = [];        // 12/22 班級課表 (跟「課表」頁一樣)：kind = flexible 可排課 / event 全校固定活動 / course 正式課程
const PLAN_AUTO_TYPE = '專業必修';
const PLAN_PASSED = '已經及格，不用再修';  // 跟後端 campus/courses_ext.py 的 block_reason() 同一句  // 這類課一進來自動排進課表；共同必修 (英文等) 由行政人員安排，不自動加

async function loadPlan() {
    const body = document.getElementById('planBody');
    planPreview = null;
    document.getElementById('planConfirmBar')?.remove();
    body.innerHTML = `<div class="lg:col-span-3">${skeletonHtml('list', 6)}</div><div class="lg:col-span-2">${skeletonHtml('cards', 2)}</div>`;
    let mine = null;
    try {
        const [off, courses, mineRes] = await Promise.all([api('/api/campus/course-plan/offerings'), api('/api/courses'),
            isStudentLoggedIn() ? api('/api/campus/course-plan/mine').catch(() => null) : Promise.resolve(null)]);
        planOfferings = off.data;
        planClassRows = off.class_schedule || [];
        planCourses = courses.data;
        mine = mineRes;
        planSaved = mine && mine.offering_ids ? { offering_ids: mine.offering_ids, saved_at: mine.saved_at, synced_by: mine.synced_by, from_recommend: mine.from_recommend } : null;
        planAdvisory = mine && mine.advisory ? mine.advisory : null;
        planDeferredRequired = new Set((mine && mine.deferred_required) || []);
    } catch (e) { body.innerHTML = `<div class="text-rose-700 text-sm">${esc(e.message)}</div>`; return; }
    // 使用與老師端同一份後端解析出的 effective_offering_ids（確保課表 100% 同步）
    const initIds = mine && Array.isArray(mine.effective_offering_ids)
        ? mine.effective_offering_ids
        : (planSaved ? planSaved.offering_ids : []);
    planChosen = new Set(initIds.filter(id => planOfferings.some(o => o.offering_id === id)));
    // 12/22：訪客、未登入沒有課，一打開是空的 (自己勾才會排進去)；只有學生／家長讀不到後端清單時才自己補必修
    if (isStudentLoggedIn() && (!mine || !Array.isArray(mine.effective_offering_ids))) {
        planOfferings.filter(o => planIsRequired(o)).forEach(o => {
            const has = [...planChosen].some(id => planOfferings.find(x => x.offering_id === id)?.course_id === o.course_id);
            if (!has && !planBlockReason(o)) planChosen.add(o.offering_id);
        });
    }
    const groups = {};
    planOfferings.forEach(o => { (groups[o.course_type || '其他'] = groups[o.course_type || '其他'] || []).push(o); });
    body.innerHTML = `
        <div class="lg:col-span-3 space-y-4">
            ${isStudentLoggedIn() ? `<div class="text-xs text-slate-600 bg-ukn-50 border border-ukn-100 rounded px-3 py-2">已自動帶入 ${esc(currentUser.full_name)} 的歷年成績：已及格、擋修、衝堂的課會標紅色不能選。${planSaved ? `已帶入${planSaved.synced_by ? ` ${esc(planSaved.synced_by)} 於 ${esc(planSaved.saved_at)} 協助同步的` : `你 ${esc(planSaved.saved_at)} 儲存的`}選課。` : '必修課已自動排進課表（標「必修・推薦」，不能取消），選好後按右邊的「儲存選課」。'}</div>`
                : `<details class="rounded border border-slate-200 bg-slate-50 p-3"><summary class="cursor-pointer text-xs font-semibold text-slate-700">未登入：先勾選你已經通過的課（登入學生帳號會自動帶入）</summary>
                    <div class="grid grid-cols-2 sm:grid-cols-3 gap-1.5 mt-2">${planCourses.map(c => `<label class="text-xs flex items-center gap-1.5"><input type="checkbox" onchange="togglePlanPassed('${esc(c.course_id)}', this.checked)"> ${esc(c.course_name)}</label>`).join('')}</div></details>`}
            <div id="planAdvisoryBanner"></div>
            ${!planOfferings.length ? '<div class="rounded border border-emerald-200 bg-emerald-50 px-4 py-3 text-sm text-emerald-800">下學期開的課你都已經修過了 👍</div>' : ''}
            ${Object.entries(groups).map(([type, list]) => `
                <div data-plan-group>
                    <div class="text-xs font-bold text-slate-600 mb-1.5">${esc(type)}</div>
                    <div class="grid grid-cols-1 sm:grid-cols-2 gap-2">
                        ${list.map(o => `
                            <label id="plan-off-${esc(o.offering_id)}" class="flex items-start gap-2.5 rounded border border-slate-200 bg-white px-3 py-2 cursor-pointer hover:border-ukn-400">
                                <input type="checkbox" class="mt-1" ${planChosen.has(o.offering_id) ? 'checked' : ''} onchange="togglePlanOffering('${esc(o.offering_id)}', this.checked)">
                                <span class="min-w-0">
                                    <span class="block text-sm font-semibold text-slate-900">${esc(o.course_name)} <span class="text-[11px] font-normal text-slate-500">${esc(o.offering_id)} · ${o.credits} 學分</span>${planIsRequired(o) ? ' <span class="text-[10px] font-bold text-ukn-700 border border-ukn-200 rounded px-1">必修・推薦</span>' : ''}</span>
                                    ${o.moved_from ? `<span class="block text-[11px] font-bold text-amber-800">🕑 科助已調整上課時間（原 ${esc(o.moved_from)}）</span>` : ''}<span class="block text-[11px] text-slate-500">${esc(o.slot)} · ${esc(o.classroom)} · ${esc(o.teacher)}${o.prerequisite_name ? ` · 先修：${esc(o.prerequisite_name)}` : ''} · <button type="button" data-name="${esc(o.course_name)}" data-cid="${esc(o.course_id || '')}" onclick="openSyllabus(event, this)" class="text-ukn-700 font-semibold hover:underline">看大綱</button></span>
                                    <span data-plan-block class="block"></span>
                                    <span data-plan-flag class="block"></span>
                                </span>
                            </label>`).join('')}
                    </div>
                </div>`).join('')}
            <div><div class="flex items-center justify-between gap-2 mb-1.5"><span class="text-xs font-bold text-slate-600">我的課表預覽</span><span class="flex gap-2 shrink-0">${currentUser?.role !== '家長' ? `<button type="button" id="planClearBtn" onclick="clearPlanChoices()" class="text-xs font-bold rounded px-3 py-1.5 border border-slate-300 bg-white text-slate-700 hover:border-rose-400 hover:text-rose-700 disabled:opacity-40 disabled:cursor-not-allowed" title="一鍵取消勾選的課（必修不能取消，會保留）">全部取消</button>` : ''}${currentUser?.role === '學生' ? `<button type="button" id="planAutoBtn" onclick="autoPlan()" class="text-xs font-bold rounded px-3 py-1.5 bg-ukn-800 hover:bg-ukn-900 text-white" title="系統推薦這學期可以修的課，先預覽，按「確定」才會儲存">推薦選課</button>` : ''}</span></div>
                <div id="planRecPanel"></div>
                <div id="planTimetable" class="overflow-x-auto"></div></div>
        </div>
        <div class="lg:col-span-2"><div class="lg:sticky lg:top-40 space-y-4"><div id="planSaveBar"></div><div id="planResult" class="space-y-4">${planEmptyResult()}</div></div></div>`;
    renderPlanTimetable([]);
    refreshPlanBlocks();
    renderPlanAdvisoryBanner();
    renderPlanSaveBar();
    loadPlanTermCredits();
    if (planChosen.size) runPlanCheck();
}

// 12/29 每學期學分進度：上／下學期分開，對照正常進度 (220 ÷ 10 學期 = 每學期 22 學分)
async function loadPlanTermCredits() {
    const box = document.getElementById('planTermCredits');
    if (!box) return;
    if (!isStudentLoggedIn()) { box.innerHTML = ''; return; }
    let d;
    try { d = await api('/api/campus/course-plan/term-credits'); } catch (e) { box.innerHTML = ''; return; }
    const tone = { '超前': 'text-emerald-700', '正常': 'text-ukn-800', '落後': 'text-rose-700 font-bold' };
    const rows = d.rows.map(r => {
        const now = r.state === 'current', plan = r.term === d.plan_term;
        const got = r.state === 'done' ? `${r.earned}${r.summer ? `<span class="text-[10px] text-slate-500">（含暑修 ${r.summer}）</span>` : ''}`
            : now ? '<span class="text-slate-500">修課中</span>'
            : r.planned ? `<span class="text-ukn-700">已排 ${r.planned}</span>` : '—';
        const status = r.state === 'done'
            ? `<span class="${tone[r.status]}">${r.status}${r.diff ? `（${r.diff > 0 ? '+' : ''}${r.diff}）` : ''}</span>`
            : `<span class="text-slate-600">建議修 <b>${r.suggested}</b> 學分</span>`;
        return `<tr class="${now || plan ? 'bg-ukn-50' : ''} border-t border-slate-100">
            <td class="py-1.5 pr-2 whitespace-nowrap">${esc(r.label)}<div class="text-[10px] text-slate-400">${esc(r.term)}${now ? ' · 本學期' : plan ? ' · 選課中' : ''}</div></td>
            <td class="py-1.5 pr-2 text-center">${got}</td>
            <td class="py-1.5 pr-2 text-center text-slate-500">${r.min}～${r.max}</td>
            <td class="py-1.5 pr-2 text-center">${r.cumulative ?? '—'} <span class="text-slate-400">/ ${r.normal_cumulative}</span></td>
            <td class="py-1.5 text-center">${status}</td></tr>`;
    }).join('');
    const next = d.rows.filter(r => r.state !== 'done');
    box.innerHTML = `<details open class="rounded border border-slate-200 bg-white p-4">
        <summary class="cursor-pointer font-bold text-slate-800">📅 每學期學分進度（上／下學期）　<span class="text-xs font-normal text-slate-500">已修 ${d.earned_total} / ${d.threshold} 學分，還差 ${d.remaining}</span></summary>
        <div class="mt-3 grid sm:grid-cols-3 gap-2 text-xs">
            <div class="rounded bg-slate-50 border border-slate-200 p-2.5"><div class="text-slate-500">正常進度</div><b class="text-lg text-ukn-800">每學期 ${d.normal_per_semester} 學分</b><div class="text-[11px] text-slate-500">${esc(d.note)}</div></div>
            ${next.slice(0, 2).map(r => `<div class="rounded bg-ukn-50 border border-ukn-100 p-2.5"><div class="text-slate-500">${esc(r.label)}（${esc(r.term)}）</div><b class="text-lg text-ukn-800">建議修 ${r.suggested} 學分</b><div class="text-[11px] text-slate-500">學校規定 ${r.min}～${r.max} 學分${r.planned ? `，目前已排 ${r.planned}` : ''}</div></div>`).join('')}
        </div>
        <div class="overflow-x-auto mt-3"><table class="w-full text-xs"><thead><tr class="text-slate-500 text-left">
            <th class="pb-1">學期</th><th class="pb-1 text-center">修到的學分</th><th class="pb-1 text-center">學校上下限</th><th class="pb-1 text-center">累計 / 正常累計</th><th class="pb-1 text-center">進度</th></tr></thead>
            <tbody>${rows}</tbody></table></div>
        <p class="text-[11px] text-slate-400 mt-2">累計比正常進度多或少 4 學分以內都算正常；建議學分＝還差的學分平均分到剩下的學期，不低於下限、不超過上限。</p>
    </details>`;
}

function renderPlanAdvisoryBanner() {
    const box = document.getElementById('planAdvisoryBanner');
    if (!box) return;
    if (!planAdvisory) { box.innerHTML = ''; return; }
    const recIds = planAdvisory.offering_ids || [];
    const recCourses = recIds.map(id => planOfferings.find(o => o.offering_id === id)).filter(Boolean);
    const inSync = recIds.length > 0 && recIds.length === planChosen.size && recIds.every(id => planChosen.has(id)) && !planIsDirty();
    const matchesChosen = recIds.length > 0 && recIds.length === planChosen.size && recIds.every(id => planChosen.has(id));
    box.innerHTML = `
        <div class="rounded border border-amber-300 bg-amber-50 p-3 space-y-2 text-xs">
            <div class="flex flex-wrap items-center justify-between gap-2">
                <span class="font-bold text-amber-950 text-sm">👩‍🏫 ${esc(planAdvisory.teacher_name || '導師')} 的選課建議（${esc(planAdvisory.updated_at)}）</span>
                ${recIds.length ? (inSync
                    ? '<span class="rounded bg-emerald-100 text-emerald-800 font-bold px-2 py-0.5">✓ 已與老師推薦課表同步</span>'
                    : '<span class="rounded bg-white border border-amber-300 text-amber-900 font-semibold px-2 py-0.5">尚未與老師推薦同步</span>') : ''}
            </div>
            ${planAdvisory.note ? `<div class="text-slate-800 bg-white/80 rounded border border-amber-200 px-2.5 py-1.5 whitespace-pre-line">${esc(planAdvisory.note)}</div>` : ''}
            ${recCourses.length ? `<div class="flex flex-wrap items-center gap-1.5">
                <span class="font-semibold text-amber-900">推薦課程：</span>
                ${recCourses.map(o => `<span class="rounded bg-white border border-amber-200 px-2 py-0.5 text-slate-800">${esc(o.course_name)} (${esc(o.slot)})</span>`).join('')}
            </div>` : ''}
            ${recIds.length && currentUser?.role === '學生' && !inSync ? `<div class="flex flex-wrap gap-2 pt-1">
                ${!matchesChosen ? `<button type="button" onclick="applyAdvisorPlan(false)" class="rounded border border-amber-400 bg-white hover:bg-amber-100 text-amber-950 font-bold px-3 py-1">先帶入預覽</button>` : ''}
                <button type="button" onclick="applyAdvisorPlan(true)" class="rounded bg-ukn-800 hover:bg-ukn-900 text-white font-bold px-3 py-1">🔄 套用老師推薦並儲存同步</button>
            </div>` : ''}
        </div>`;
}

async function applyAdvisorPlan(andSave) {
    if (!planAdvisory?.offering_ids?.length) return;
    planPreview = null;
    planChosen = new Set(planAdvisory.offering_ids.filter(id => planOfferings.some(o => o.offering_id === id)));
    refreshPlanBlocks();
    renderPlanSaveBar();
    await runPlanCheck();
    renderPlanAdvisoryBanner();
    if (andSave) await savePlan();
}

function planEmptyResult() {
    return '<div class="rounded border border-dashed border-slate-300 p-6 text-center text-sm text-slate-500">勾選左邊想修的課，這裡會即時顯示學分評分與撞修檢查。</div>';
}

// 這門課現在能不能選。固定的：已及格、擋修 (登入學生由後端算好 o.blocked；未登入用自己勾的「已通過」判斷)；
// 跟已選的課有關的：同一門課已選了另一班、跟已選的課衝堂
function planIsRequired(o) { return Number(o.is_required) === 1 || o.course_type === PLAN_AUTO_TYPE || o.course_type === '共同必修'; }

function planBlockReason(o) {
    if (o.blocked) return o.blocked;
    if (o.off_term) return o.off_term;  // 12/17：這學期沒開 (上學期才開的課)
    if (!isStudentLoggedIn()) {
        if (planManualPassed.has(o.course_id)) return PLAN_PASSED;
        if (o.prerequisite_id && !planManualPassed.has(o.prerequisite_id)) return `擋修：需先通過「${o.prerequisite_name || o.prerequisite_id}」`;
    }
    for (const id of planChosen) {
        if (id === o.offering_id) continue;
        const c = planOfferings.find(x => x.offering_id === id);
        if (!c) continue;
        if (c.course_id === o.course_id) {
            if (planIsRequired(o)) continue;  // 必修換班：直接勾另一班就會換過去
            return `已選了 ${c.offering_id}，要換班請先取消那一班`;
        }
        if (c.weekday === o.weekday && c.period_start <= o.period_end && o.period_start <= c.period_end) return `跟「${c.course_name}」（${c.slot}）衝堂`;
    }
    return null;
}

// 會擋的課：紅框、紅字寫原因、不能勾 (已經勾著的還是可以取消)
function refreshPlanBlocks() {
    planOfferings.forEach(o => {
        const card = document.getElementById(`plan-off-${o.offering_id}`);
        if (!card) return;
        const input = card.querySelector('input[type=checkbox]');
        const chosen = planChosen.has(o.offering_id);
        const reason = planBlockReason(o);
        // 已經修過 (及格) 的課不顯示：登入學生由後端直接不給；未登入時依勾選的「已通過的課」藏起來
        const passed = reason === PLAN_PASSED;
        card.classList.toggle('hidden', passed && !chosen);
        const blocked = !!reason && !chosen;
        const lockedRequired = chosen && !reason && planIsRequired(o) && isStudentLoggedIn() && !planInRequiredConflict(o.offering_id);  // 學生的必修不能取消，只能換班；訪客試排可以取消
        input.checked = chosen;
        input.disabled = blocked || lockedRequired;
        card.classList.toggle('border-rose-400', !!reason);
        card.classList.toggle('bg-rose-50', blocked);
        card.classList.toggle('cursor-not-allowed', blocked);
        card.classList.toggle('cursor-pointer', !blocked);
        const sections = planOfferings.filter(x => x.course_id === o.course_id).length;
        card.querySelector('[data-plan-block]').innerHTML = reason
            ? `<span class="block text-[11px] font-bold text-rose-700 mt-0.5">🚫 ${esc(reason)}${chosen ? '（請取消）' : ''}</span>`
            : lockedRequired ? `<span class="block text-[11px] font-bold text-ukn-700 mt-0.5">🔒 必修，系統已幫你排入，不能取消${sections > 1 ? '；要換班直接勾另一班' : ''}</span>` : '';
    });
    // 一個類別 (專業必修、專業選修…) 的課都藏起來了，標題也一起藏
    document.querySelectorAll('[data-plan-group]').forEach(g =>
        g.classList.toggle('hidden', !g.querySelector('[id^="plan-off-"]:not(.hidden)')));
    const clearBtn = document.getElementById('planClearBtn');
    if (clearBtn) clearBtn.disabled = !planCancellable().length;
}

// 12/24 一鍵取消選課：學生的必修 (鎖住的) 保留，其他勾選的課全部取消；訪客試排全部清空。還沒按「儲存選課」前都不會存
function planCancellable() {
    return [...planChosen].filter(id => {
        const o = planOfferings.find(x => x.offering_id === id);
        return !(o && isStudentLoggedIn() && planIsRequired(o));  // 跟 togglePlanOffering 一樣：學生的必修不能取消
    });
}

function clearPlanChoices() {
    const ids = planCancellable();
    if (!ids.length) { toast('沒有可以取消的課（必修不能取消）', 'error'); return; }
    if (!confirm(`取消 ${ids.length} 門課？${isStudentLoggedIn() ? '必修會保留。' : ''}還沒按「儲存選課」前都不會存。`)) return;
    ids.forEach(id => planChosen.delete(id));
    refreshPlanBlocks();
    renderPlanAdvisoryBanner();
    renderPlanSaveBar();
    if (planPreview) renderPlanPreview();
    schedulePlanCheck();
    toast(`已取消 ${ids.length} 門課`);
}

// 12/29 必修撞必修：學生選「這學期先不排」的必修 (課號)，儲存時一起送，下次打開不會又自動排回去
let planDeferredRequired = new Set();
function planInRequiredConflict(id) {
    return (planLastCheck?.issues || []).some(i => i.type === 'required_conflict' && i.offering_ids.includes(id));
}
function togglePlanOffering(id, on) {
    const o = planOfferings.find(x => x.offering_id === id);
    if (!on && o && planIsRequired(o) && isStudentLoggedIn() && !planInRequiredConflict(id)) { refreshPlanBlocks(); toast('必修課不能取消', 'error'); return; }
    if (!on && o && planIsRequired(o)) planDeferredRequired.add(o.course_id);
    if (on && o) planDeferredRequired.delete(o.course_id);
    if (on && o && planBlockReason(o)) { refreshPlanBlocks(); toast(planBlockReason(o), 'error'); return; }
    if (on && o && planIsRequired(o)) {  // 必修換班：取消同一門課的另一班
        planOfferings.filter(x => x.course_id === o.course_id && x.offering_id !== id).forEach(x => planChosen.delete(x.offering_id));
    }
    on ? planChosen.add(id) : planChosen.delete(id);
    refreshPlanBlocks();
    renderPlanAdvisoryBanner();
    renderPlanSaveBar();
    schedulePlanCheck();
}
function togglePlanPassed(id, on) { on ? planManualPassed.add(id) : planManualPassed.delete(id); refreshPlanBlocks(); schedulePlanCheck(); }

// 儲存列：只有學生本人能存；有錯誤 (衝堂、擋修…) 時不能存；改過沒存會提醒
function planIsDirty() {
    const saved = new Set(planSaved?.offering_ids || []);
    return saved.size !== planChosen.size || [...planChosen].some(id => !saved.has(id));
}
function renderPlanSaveBar() {
    const bar = document.getElementById('planSaveBar');
    if (!bar) return;
    if (currentUser?.role !== '學生') {
        bar.innerHTML = currentUser?.role === '家長' && planSaved
            ? `<div class="rounded border border-emerald-200 bg-emerald-50 px-4 py-3 text-sm text-emerald-800">✓ 子女已於 ${esc(planSaved.saved_at)} 選填完成（下方為子女選的課）</div>`
            : '<div class="rounded border border-slate-200 bg-slate-50 px-4 py-3 text-xs text-slate-600">登入學生帳號就能儲存選課。</div>';
        return;
    }
    if (planPreview) {  // 推薦選課預覽中：用畫面下方的「確定／取消」
        bar.innerHTML = '<div class="rounded border border-amber-300 bg-amber-50 px-4 py-3 text-sm font-semibold text-amber-900">推薦的課還沒儲存：看完按畫面下方的「確定」才會存</div>';
        return;
    }
    const errors = (planLastCheck?.issues || []).filter(i => i.level === 'error');
    const dirty = planIsDirty();
    const canSave = planChosen.size > 0 && !errors.length && dirty;
    const status = !planChosen.size ? '還沒有選課'
        : errors.length ? `還有 ${errors.length} 個問題要先解決才能儲存`
        : !dirty ? `✓ ${planSaved.from_recommend ? '推薦選課已儲存' : '已儲存'}（${esc(planSaved.saved_at)}）`
        : planSaved ? '有修改還沒儲存' : '還沒儲存';
    bar.innerHTML = `
        <div class="rounded border ${!dirty && planSaved ? 'border-emerald-300 bg-emerald-50' : errors.length ? 'border-rose-300 bg-rose-50' : 'border-amber-300 bg-amber-50'} px-4 py-3 flex items-center justify-between gap-3">
            <span class="text-sm font-semibold ${!dirty && planSaved ? 'text-emerald-800' : errors.length ? 'text-rose-800' : 'text-amber-900'}">${status}</span>
            <button type="button" onclick="savePlan()" ${canSave ? '' : 'disabled'}
                class="shrink-0 text-sm font-bold rounded px-4 py-2 ${canSave ? 'bg-ukn-800 hover:bg-ukn-900 text-white' : 'bg-slate-200 text-slate-500 cursor-not-allowed'}">💾 儲存選課</button>
        </div>`;
}

async function savePlan() {
    let r;
    try {
        r = await api('/api/campus/course-plan/mine', { method: 'PUT', json: { offering_ids: [...planChosen], from_recommend: false, deferred_required: [...planDeferredRequired] } });
    } catch (e) { toast(e.message, 'error'); return; }
    planSaved = { offering_ids: r.offering_ids, saved_at: r.saved_at, from_recommend: r.from_recommend };
    renderPlanAdvisoryBanner();
    renderPlanSaveBar();
    toast(r.message + '，首頁課表已更新');
    planRefreshHome();
    const chosen = planOfferings.filter(o => planChosen.has(o.offering_id));
    // 12/22：學分超過上限或低於下限只提醒，不擋儲存
    const warnHtml = (r.warnings || []).length ? `<div class="rounded border border-amber-300 bg-amber-50 px-3 py-2 text-amber-900 space-y-1" role="alert">
            <div class="font-bold">⚠ 學分數提醒（已照樣儲存）</div>${r.warnings.map(w => `<div class="text-xs break-words">${esc(w)}</div>`).join('')}
            <div class="text-[11px] text-amber-800">需要超修或低於下限，請先跟導師、課務組確認。</div></div>` : '';
    openModal((r.warnings || []).length ? '✅ 已儲存（有學分數提醒）' : r.from_recommend ? '✅ 推薦選課已儲存' : '✅ 已儲存', `
        <div class="space-y-3 text-sm">
            ${warnHtml}
            <p>${esc(r.message)}（${esc(r.saved_at)} 儲存）。選好的課已排進首頁課表 (標「智慧選課」，跟自習同一節時以選好的課為準)；之後回來這一頁會自動帶入，想改可以重新勾選再儲存。這是推薦試排，正式選課請到學校選課系統。</p>
            <ul class="divide-y divide-slate-100 border border-slate-200 rounded">${chosen.map(o => `
                <li class="px-3 py-2 flex justify-between gap-2"><span class="font-semibold">${esc(o.course_name)} <span class="text-[11px] font-normal text-slate-500">${esc(o.offering_id)}</span></span><span class="text-xs text-slate-500">${esc(o.slot)} · ${o.credits} 學分</span></li>`).join('')}</ul>
            <div class="text-right"><button type="button" onclick="closeModal()" class="bg-ukn-800 hover:bg-ukn-900 text-white font-bold rounded px-4 py-2 text-sm">好</button></div>
        </div>`);
}
function schedulePlanCheck() { clearTimeout(planTimer); planTimer = setTimeout(runPlanCheck, 200); }

async function runPlanCheck() {
    document.querySelectorAll('[data-plan-flag]').forEach(el => el.innerHTML = '');
    document.querySelectorAll('[id^="plan-off-"]').forEach(el => el.classList.remove('bg-rose-50/50'));
    refreshPlanBlocks();  // 紅框先照「能不能選」重畫，下面再加上檢查結果的錯誤
    if (!planChosen.size) {
        planLastCheck = null;
        document.getElementById('planResult').innerHTML = planEmptyResult();
        renderPlanTimetable([]);
        renderPlanSaveBar();
        return;
    }
    let r;
    try {
        r = await api('/api/campus/course-plan/check', { json: { offering_ids: [...planChosen], passed_course_ids: [...planManualPassed] } });
    } catch (e) { toast(e.message, 'error'); return; }
    planLastCheck = r;
    refreshPlanBlocks();  // 12/29：必修撞必修的課要解鎖 (可以取消)，所以拿到檢查結果後再畫一次
    renderPlanSaveBar();
    r.issues.forEach(i => i.offering_ids.forEach(id => {
        const card = document.getElementById(`plan-off-${id}`);
        if (!card) return;
        if (i.level === 'error') card.classList.add('border-rose-400', 'bg-rose-50/50');
        card.querySelector('[data-plan-flag]').insertAdjacentHTML('beforeend', `<span class="block text-[11px] ${i.level === 'error' ? 'text-rose-700' : 'text-amber-700'} mt-0.5">⚠ ${esc(i.message.split('：')[0])}</span>`);
    }));
    renderPlanResult(r);
    renderPlanTimetable(r.timetable);
    if (planPreview) renderPlanPreview();
}

// 右邊的檢查結果 (圓餅圖、撞修)；點圓餅圖只重畫這裡，不重新呼叫後端
function renderPlanResult(r) {
    const c = r.credits;
    const errors = r.issues.filter(i => i.level === 'error'), warns = r.issues.filter(i => i.level === 'warn');
    document.getElementById('planResult').innerHTML = `
        <div class="rounded border ${errors.length ? 'border-rose-300 bg-rose-50' : 'border-emerald-300 bg-emerald-50'} px-4 py-3 flex items-center justify-between gap-2">
            <span class="font-bold ${errors.length ? 'text-rose-800' : 'text-emerald-800'}">${errors.length ? `✕ ${r.verdict}：${errors.length} 個問題` : '✓ ' + r.verdict}</span>
            <span class="text-xs text-slate-600">選了 ${r.chosen.length} 門 · ${c.selected_total} 學分</span>
        </div>
        <div class="rounded border border-slate-200 bg-white p-4 flex items-center gap-4">
            ${planDonutSvg(c)}
            <div class="space-y-1 text-sm">
                <div class="text-xs text-slate-500">修完後的畢業學分比例</div>
                <div class="text-3xl font-bold text-ukn-800 leading-none">${c.progress_score}%</div>
                <div data-plan-pct-note class="text-[11px] text-slate-500 leading-snug break-words">以上推薦的課都修過後會達到的比例：（已修 ${c.earned} ＋ 這學期 ${c.planned}）÷ 畢業 ${c.threshold} 學分</div>
                <button type="button" onclick="pickPlanDonut('earned')" aria-expanded="${planDonutPick === 'earned'}" class="block text-left text-xs rounded px-1 -mx-1 hover:bg-slate-100 ${planDonutPick === 'earned' ? 'font-bold text-ukn-800 bg-slate-100' : 'text-slate-600'}"><span class="inline-block w-2 h-2 rounded-full bg-ukn-700 mr-1"></span>已修及格 ${c.earned} 學分 <span class="text-[10px] text-slate-400">${planDonutPick === 'earned' ? '▲' : '▼'}</span></button>
                <button type="button" onclick="pickPlanDonut('planned')" aria-expanded="${planDonutPick === 'planned'}" class="block text-left text-xs rounded px-1 -mx-1 hover:bg-slate-100 ${planDonutPick === 'planned' ? 'font-bold text-ukn-800 bg-slate-100' : 'text-slate-600'}"><span class="inline-block w-2 h-2 rounded-full bg-ukn-300 mr-1"></span>本學期可採計 +${c.planned} 學分 <span class="text-[10px] text-slate-400">${planDonutPick === 'planned' ? '▲' : '▼'}</span></button>
                <div class="text-xs font-semibold ${c.enough ? 'text-emerald-700' : 'text-slate-800'}">${c.enough ? '✓ 修完就夠畢業學分了' : `還差 ${c.remaining} 學分${c.semesters_needed ? `，照這樣修約需 ${c.semesters_needed} 學期` : ''}`}</div>
            </div>
        </div>
        ${planDonutDetailHtml(c)}
        <div class="rounded border border-slate-200 bg-white p-4 space-y-2">
            <div class="text-xs font-bold text-slate-600">撞修與規定檢查</div>
            ${errors.map(i => i.type === 'required_conflict' ? planRequiredConflictHtml(i) : `<div class="text-xs text-rose-800 bg-rose-50 border border-rose-200 rounded px-2.5 py-1.5">✕ ${esc(i.message)}</div>`).join('')}
            ${warns.map(i => `<div class="text-xs text-amber-900 bg-amber-50 border border-amber-200 rounded px-2.5 py-1.5">! ${esc(i.message)}</div>`).join('')}
            ${r.retake.map(o => `<div class="text-xs text-emerald-800 bg-emerald-50 border border-emerald-200 rounded px-2.5 py-1.5">✓ 有安排重修：${esc(o.course_name)}</div>`).join('')}
            ${!r.issues.length ? '<div class="text-xs text-emerald-700">沒有衝堂、重複修習或擋修問題 👍</div>' : ''}
            <div class="text-[11px] text-slate-400 pt-1">學分上下限：${esc(c.limit_basis || `每學期 ${c.min}–${c.max} 學分`)}；超過或不足只提醒，仍可儲存</div>
        </div>`;
}

// 12/29 必修撞必修：列出解法，換班／先不排可以直接按
function planRequiredConflictHtml(i) {
    const btns = (i.solutions || []).map((s, n) => s.action === 'advice'
        ? `<div class="text-[11px] text-slate-700 bg-white border border-slate-200 rounded px-2 py-1.5">📝 <b>${esc(s.label)}</b><div class="text-slate-500">${esc(s.note || '')}</div></div>`
        : `<button type="button" onclick='planApplyConflictFix(${JSON.stringify(s).replace(/'/g, "&#39;")})' class="w-full text-left text-[11px] font-bold rounded border ${s.action === 'switch' ? 'border-emerald-400 bg-emerald-50 text-emerald-900 hover:bg-emerald-100' : 'border-amber-400 bg-amber-50 text-amber-950 hover:bg-amber-100'} px-2 py-1.5">${s.action === 'switch' ? '🔁' : '⏸'} ${esc(s.label)}${s.note ? `<div class="font-normal text-slate-600">${esc(s.note)}</div>` : ''}</button>`).join('');
    return `<div class="rounded border-2 border-rose-400 bg-rose-50 p-2.5 space-y-1.5">
        <div class="text-xs font-bold text-rose-800">⚠ ${esc(i.message)}</div>
        <div class="text-[11px] text-rose-900">兩門都是必修，系統不能幫你擅自拿掉一門。請選一個解法：</div>
        ${btns}</div>`;
}
function planApplyConflictFix(s) {
    if (s.action === 'switch') {
        planChosen.delete(s.from);
        togglePlanOffering(s.to, true);
        toast('已換班，記得按「儲存選課」');
    } else if (s.action === 'defer') {
        if (!confirm(s.label + '？\n' + (s.note || ''))) return;
        planChosen.delete(s.drop);
        planDeferredRequired.add(s.course_id);
        refreshPlanBlocks(); renderPlanSaveBar(); schedulePlanCheck();
        toast('這學期先不排，記得按「儲存選課」');
    }
}

// 12/24 圓餅圖：深色 = 已修及格；淺色 = 本學期可採計，學分少時很細不好按，所以「拉出來」：
// 往外推一點、加粗、最少畫 8% 圈長、旁邊標 +N，外面再包一圈看不見的大點擊範圍
function planDonutSvg(c) {
    const R = 42, circ = 2 * Math.PI * R;
    const earnedFrac = Math.min(1, c.earned / c.threshold);
    const plannedFrac = Math.max(0, Math.min(1 - earnedFrac, c.planned / c.threshold));
    const shownFrac = c.planned > 0 ? Math.min(1 - earnedFrac || 0.08, Math.max(plannedFrac, 0.08)) : 0;
    const start = c.planned > 0 && earnedFrac + shownFrac > 1 ? 1 - shownFrac : earnedFrac;  // 快滿時往回挪，不超過一圈
    const mid = 2 * Math.PI * (start + shownFrac / 2);  // 圖整個轉了 -90°，0 度在正上方
    const picked = planDonutPick === 'planned';
    const push = picked ? 7 : 5;
    const dx = (Math.cos(mid) * push).toFixed(2), dy = (Math.sin(mid) * push).toFixed(2);
    const lx = 50 + Math.cos(mid) * (R + push + 12), ly = 50 + Math.sin(mid) * (R + push + 12);
    const arc = (w, stroke, extra = '') => `<circle cx="50" cy="50" r="${R}" fill="none" stroke="${stroke}" stroke-width="${w}"
        stroke-dasharray="${(circ * shownFrac).toFixed(2)} ${circ.toFixed(2)}" stroke-dashoffset="${(-circ * start).toFixed(2)}" ${extra}/>`;
    const planned = shownFrac ? `
        <g transform="translate(${dx} ${dy})" class="cursor-pointer" onclick="pickPlanDonut('planned')" data-plan-donut-planned>
            <title>本學期可採計 +${c.planned} 學分（點一下看是哪些課）</title>
            ${arc(picked ? 15 : 13, '#8fb0d6', 'class="hover:opacity-80"')}
            ${arc(28, 'transparent', 'pointer-events="stroke"')}
        </g>
        <text x="${lx.toFixed(1)}" y="${ly.toFixed(1)}" transform="rotate(90 ${lx.toFixed(1)} ${ly.toFixed(1)})" text-anchor="middle" dominant-baseline="central"
            class="cursor-pointer select-none" style="font-size:10px;font-weight:700;fill:#1e4f8a" onclick="pickPlanDonut('planned')">+${c.planned}</text>` : '';
    return `<svg viewBox="-16 -16 132 132" class="w-32 h-32 shrink-0 -rotate-90 overflow-visible" role="img" aria-label="修完後的畢業學分比例 ${c.progress_score}%">
        <circle cx="50" cy="50" r="${R}" fill="none" stroke="#e2e8f0" stroke-width="10"/>
        <circle cx="50" cy="50" r="${R}" fill="none" stroke="#003c9d" stroke-width="${planDonutPick === 'earned' ? 13 : 10}" stroke-dasharray="${(circ * earnedFrac).toFixed(2)} ${circ.toFixed(2)}"
            class="cursor-pointer hover:opacity-80" onclick="pickPlanDonut('earned')"><title>已修及格 ${c.earned} 學分（點一下看是哪些課）</title></circle>
        ${planned}
    </svg>`;
}

// 12/24：圓餅圖點深色 (已修及格) 或淺色 (本學期可採計)，下面列出是哪些課；再點一次收起來
let planDonutPick = null;
function pickPlanDonut(kind) {
    planDonutPick = planDonutPick === kind ? null : kind;
    if (planLastCheck) renderPlanResult(planLastCheck);
}
function planDonutDetailHtml(c) {
    if (!planDonutPick) return '';
    const earned = planDonutPick === 'earned';
    const list = (earned ? c.earned_courses : c.planned_courses) || [];
    const total = earned ? c.earned : c.planned;
    return `<div class="rounded border ${earned ? 'border-ukn-200 bg-ukn-50' : 'border-sky-200 bg-sky-50'} p-3 text-xs space-y-1.5" data-plan-donut-detail="${planDonutPick}">
        <div class="flex items-center justify-between gap-2">
            <span class="font-bold text-slate-800"><span class="inline-block w-2 h-2 rounded-full ${earned ? 'bg-ukn-700' : 'bg-ukn-300'} mr-1"></span>${earned ? '已修及格' : '本學期可採計'}：${list.length} 門、${total} 學分</span>
            <button type="button" onclick="pickPlanDonut('${planDonutPick}')" class="text-slate-500 hover:text-slate-800" aria-label="收起">✕</button>
        </div>
        ${list.length ? `<ul class="grid grid-cols-1 sm:grid-cols-2 gap-x-3 gap-y-0.5 max-h-48 overflow-y-auto">${list.map(x =>
            `<li class="flex justify-between gap-2 border-b border-white/70 py-0.5"><span class="truncate">${esc(x.course_name)}</span><span class="shrink-0 text-slate-500">${x.credits} 學分</span></li>`).join('')}</ul>`
            : `<div class="text-slate-500">${earned ? '沒有及格紀錄（登入學生帳號會自動帶入歷年成績）' : '還沒有選到可以採計的課（已及格的重複修習不算）'}</div>`}
        ${earned && list.reduce((n, x) => n + Number(x.credits || 0), 0) !== total ? '<div class="text-[11px] text-slate-500">部分學分來自抵免或不在課程地圖的課，所以加總可能不同。</div>' : ''}
    </div>`;
}

// 12/22：班級課表的三種時段 (後端 campus/courses_ext.py 的 slot_kind)
const PLAN_SLOT_KIND = {
    flexible: { label: '可排課', tone: 'bg-white text-slate-500 border-2 border-dashed border-slate-300' },
    event: { label: '全校活動・固定', tone: 'bg-slate-300 text-slate-800' },
    course: { label: '已有課程・固定', tone: 'bg-slate-100 text-slate-500' },
};
function planShortName(name) { return String(name || '').startsWith('自習') ? '自習' : String(name || ''); }

// items = 選的課 (/check 的 timetable)；classRows = 班級課表 (沒登入或老師端舊資料就沒有)
function buildPlanTimetableHtml(items, recommendedSet = null, classRows = []) {
    const periods = [1, 2, 3, 4, 5, 6, 7, 8, 9];
    const rec = recommendedSet || new Set();
    const rows = classRows || [];
    const days = [1, 2, 3, 4, 5, ...[6, 7].filter(d => rows.some(r => r.weekday === d && r.period_start <= 9) || items.some(t => t.weekday === d))];
    const cell = (wd, p) => {
        const hits = items.filter(t => t.weekday === wd && t.period_start <= p && t.period_end >= p);
        const base = rows.find(r => r.weekday === wd && r.period_start <= p && r.period_end >= p);
        const kind = base ? PLAN_SLOT_KIND[base.kind] || PLAN_SLOT_KIND.course : null;
        if (!hits.length) {
            if (!base) return '<td class="border border-slate-100 h-8"></td>';
            // 第一節、或前一節被選的課佔掉 (自習剩下的節次) 才寫字
            const first = base.period_start === p || items.some(t => t.weekday === wd && t.period_start <= p - 1 && t.period_end >= p - 1);
            return `<td class="border border-slate-100 h-8 px-1 text-[10px] leading-tight ${kind.tone}" title="${esc(base.course_name)}（${kind.label}）">${first ? `${esc(planShortName(base.course_name))}<span class="block text-[9px] opacity-80">${kind.label}</span>` : ''}</td>`;
        }
        // 排在固定時段 (全校活動、已有課程) 算衝堂；排在可排課的自習就取代它
        const onFixed = base && base.kind !== 'flexible';
        const conflict = hits.length > 1 || hits.some(h => h.conflict) || onFixed;
        const isRec = hits.some(h => rec.has(h.offering_id));
        const tone = conflict ? 'bg-rose-100 text-rose-800 font-bold' : isRec ? 'bg-amber-100 text-amber-900 font-semibold ring-1 ring-inset ring-amber-400' : 'bg-ukn-700 text-white font-semibold';
        const first = hits.some(h => h.period_start === p);
        const replaced = base && base.kind === 'flexible' && first ? `<span class="block text-[9px] font-normal opacity-70 line-through" title="原本的${esc(planShortName(base.course_name))}，已被這門課取代">${esc(planShortName(base.course_name))}</span>` : '';
        const clashed = onFixed && first ? `<span class="block text-[9px]">撞到 ${esc(base.course_name)}</span>` : '';
        return `<td class="border border-slate-100 h-8 px-1 text-[10px] leading-tight ${tone}">${isRec && first ? '<span class="block text-[9px] font-bold text-amber-700">推薦</span>' : ''}${replaced}${hits.map(h => esc(h.course_name)).join(' / ')}${clashed}</td>`;
    };
    // 12/24 顏色說明：用縮小的課表格子當範例 (跟上面表格長得一樣)，每項寫「是什麼、能不能排」
    const sample = (tone, text) => `<span class="shrink-0 inline-flex flex-col items-center justify-center w-14 h-8 rounded-sm text-[10px] leading-tight ${tone}">${text}</span>`;
    const item = (swatch, title, note) => `<li class="flex items-center gap-2 min-w-0">${swatch}<span class="min-w-0"><span class="block font-semibold text-slate-800">${title}</span><span class="block text-slate-500">${note}</span></span></li>`;
    const legend = rows.length ? `
        <div class="mt-3 rounded border border-slate-200 bg-slate-50 p-3 text-[11px]" data-plan-legend>
            <div class="font-bold text-slate-700 mb-2">課表顏色說明</div>
            <ul class="grid grid-cols-1 sm:grid-cols-2 gap-x-4 gap-y-2">
                ${item(sample('bg-ukn-700 text-white font-semibold', '課名'), '你選的課', '有勾選、會排進課表')}
                ${rec.size ? item(sample('bg-amber-100 text-amber-900 font-semibold ring-1 ring-inset ring-amber-400', '<span class="text-[9px] font-bold text-amber-700">推薦</span>課名'), '系統推薦的課', '還沒儲存，按「確定」才算數') : ''}
                ${item(sample('bg-rose-100 text-rose-800 font-bold', '衝堂'), '衝堂', '兩門課同一時間，要取消一門')}
                ${item(sample('bg-white text-slate-500 border-2 border-dashed border-slate-300', '自習'), '可以排課的時段', '自習等空檔，排課進去會取代它')}
                ${item(sample('bg-ukn-700 text-white font-semibold', '<span class="text-[9px] font-normal opacity-70 line-through">自習</span>課名'), '已取代自習', '劃掉的字＝原本的自習被這門課取代')}
                ${item(sample('bg-slate-300 text-slate-800', '週會'), '全校固定活動', '校部週會、社團活動，不能排課')}
                ${item(sample('bg-slate-100 text-slate-500', '課名'), '班上原本的課', '固定的課，不能排課')}
                ${item(sample('bg-white border border-slate-200', ''), '空堂', '沒有安排任何課')}
            </ul>
        </div>` : '';
    return `
        <table class="w-full min-w-[520px] table-fixed text-center border-collapse text-xs">
            <thead><tr class="text-slate-500"><th class="w-10"></th>${days.map(d => `<th class="font-semibold py-1">週${WEEKDAY_TEXT[d]}</th>`).join('')}</tr></thead>
            <tbody>${periods.map(p => `<tr><td class="text-slate-400 text-[10px]">${p}</td>${days.map(d => cell(d, p)).join('')}</tr>`).join('')}</tbody>
        </table>${legend}`;
}

function renderPlanTimetable(items) {
    const el = document.getElementById('planTimetable');
    if (el) el.innerHTML = buildPlanTimetableHtml(items, planPreview ? planPreview.recommended : null, planClassRows);
}

// ---------- 下載選課單 (12/17)：選的課 + 學分 + 週課表，存成 CSV (Excel 直接開)，拿去學校網路選課系統對照 ----------
function planCsvCell(v) {
    const t = String(v ?? '');
    return /[",\r\n]/.test(t) ? `"${t.replace(/"/g, '""')}"` : t;
}

function planCsvText() {
    const chosen = planOfferings.filter(o => planChosen.has(o.offering_id))
        .sort((a, b) => a.weekday - b.weekday || a.period_start - b.period_start);
    const c = planLastCheck?.credits;
    const who = currentUser ? `${currentUser.full_name || ''}${currentUser.student_id ? `（${currentUser.student_id}）` : ''}` : '未登入';
    const status = currentUser?.role !== '學生' ? '試排（未儲存）'
        : planPreview ? '推薦選課的結果（還沒按確定）' : planIsDirty() ? '有修改還沒儲存' : `已儲存 ${planSaved?.saved_at || ''}`;
    const rows = [
        ['智慧選課 選課單'],
        ['學生', who],
        ['狀態', status],
        ['下載時間', new Date().toLocaleString('zh-TW', { hour12: false })],
        ['選課學分', `${chosen.reduce((n, o) => n + Number(o.credits || 0), 0)} 學分，共 ${chosen.length} 門`],
    ];
    if (c) rows.push(['畢業學分', `已修及格 ${c.earned}，修完本學期後還差 ${c.remaining}（以 ${c.threshold} 學分計）`]);
    const issues = (planLastCheck?.issues || []).filter(i => i.level === 'error');
    if (issues.length) rows.push(['尚未解決', issues.map(i => i.message).join('；')]);
    rows.push([], ['課號', '課名', '類別', '學分', '上課時間', '教室', '老師']);
    chosen.forEach(o => rows.push([o.offering_id, o.course_name, o.course_type || '', o.credits, o.slot, o.classroom, o.teacher]));
    rows.push([], ['週課表'], ['節次', ...[1, 2, 3, 4, 5].map(d => `週${WEEKDAY_TEXT[d]}`)]);
    for (let p = 1; p <= 9; p++) {
        rows.push([p, ...[1, 2, 3, 4, 5].map(d => chosen.filter(o => o.weekday === d && o.period_start <= p && o.period_end >= p)
            .map(o => o.course_name).join(' / '))]);
    }
    rows.push([], ['正式選課請到學校網路選課系統：http://talk.ukn.edu.tw/class_redi/class.php']);
    return rows.map(r => r.map(planCsvCell).join(',')).join('\r\n');
}

function downloadPlan() {
    if (!planChosen.size) { toast('還沒有選課，先勾選想修的課再下載', 'error'); return; }
    const blob = new Blob(['\ufeff' + planCsvText()], { type: 'text/csv;charset=utf-8' });
    const a = document.createElement('a');
    a.href = URL.createObjectURL(blob);
    a.download = `智慧選課_${currentUser?.student_id || '試排'}_${new Date().toLocaleDateString('sv-SE')}.csv`;
    document.body.appendChild(a);
    a.click();
    setTimeout(() => { URL.revokeObjectURL(a.href); a.remove(); }, 1000);
    toast('已下載選課單 (可用 Excel 開啟)');
}

// ---------- 推薦選課 (12/16 一鍵選課，12/17 老師意見改名，避免以為按了就選完課)：推薦 → 課表預覽 → 調整 → 「確定」才儲存；「取消」回到按之前 ----------
let planPreview = null;  // {prev: Set (按之前的課), recommended: Set, reason, graduationRemaining}

async function autoPlan() {
    const btn = document.getElementById('planAutoBtn');
    if (btn) btn.disabled = true;
    let r;
    try {
        r = await api('/api/campus/course-plan/recommend', { json: { offering_ids: [...planChosen] } });
    } catch (e) { toast(e.message, 'error'); if (btn) btn.disabled = false; return; }
    if (btn) btn.disabled = false;
    planPreview = { prev: planPreview ? planPreview.prev : new Set(planChosen), recommended: new Set(r.recommended), reason: r.reason, cap: r.cap, retake: new Set(r.retake || []) };
    planChosen = new Set(r.offering_ids);
    if (!r.recommended.length) toast(r.reason || '沒有可以再推薦的選修', 'error');
    refreshPlanBlocks();
    renderPlanSaveBar();
    renderPlanPreview();
    await runPlanCheck();
    document.getElementById('planRecPanel')?.scrollIntoView({ behavior: 'smooth', block: 'start' });
}

// 同時段可以換的課：跟這門推薦課時間重疊、不是必修、沒選過、拿掉這門後不會擋修或衝堂
function planSwapChoices(id) {
    const o = planOfferings.find(x => x.offering_id === id);
    if (!o) return [];
    planChosen.delete(id);
    const list = planOfferings.filter(x => x.offering_id !== id && !planChosen.has(x.offering_id) && !planIsRequired(x)
        && x.weekday === o.weekday && x.period_start <= o.period_end && o.period_start <= x.period_end && !planBlockReason(x));
    planChosen.add(id);
    return list;
}

function renderPlanPreview() {
    const box = document.getElementById('planRecPanel');
    if (!box) return;
    document.getElementById('planConfirmBar')?.remove();
    if (!planPreview) { box.innerHTML = ''; document.getElementById('tab-plan')?.classList.remove('pb-20'); return; }
    const recs = planOfferings.filter(o => planPreview.recommended.has(o.offering_id) && planChosen.has(o.offering_id));
    const credits = recs.reduce((a, o) => a + o.credits, 0);
    const remaining = planLastCheck?.credits?.remaining;
    box.innerHTML = `
        <div class="rounded border border-amber-300 bg-amber-50 p-3 mb-2 space-y-2 text-xs">
            <div class="font-bold text-amber-900 text-sm">推薦 ${recs.length} 門、共 ${credits} 學分${remaining != null ? `，選完還差畢業 ${remaining} 學分` : ''}</div>
            ${(() => {  // 12/24 重修優先：排進去的重修課 (含本來就排好的必修) 列出來
                const rt = planOfferings.filter(o => planPreview.retake?.has(o.offering_id) && planChosen.has(o.offering_id));
                return rt.length ? `<div class="text-rose-800"><span class="text-[10px] font-bold text-rose-700 bg-rose-100 rounded px-1 mr-1">重修</span>已排入：${rt.map(o => `${esc(o.course_name)}（${esc(o.slot)}）`).join('、')}</div>` : '';
            })()}
            ${planPreview.reason ? `<div class="text-amber-800">${esc(planPreview.reason)}</div>` : ''}
            <ul class="space-y-1.5">${recs.map(o => {
                const alts = planSwapChoices(o.offering_id);
                return `<li class="flex flex-wrap items-center gap-2 bg-white border border-amber-200 rounded px-2 py-1.5">
                    <span class="min-w-0 break-words ${alts.length ? 'w-full sm:w-auto sm:flex-1' : 'flex-1'}">${planPreview.retake?.has(o.offering_id) ? '<span class="text-[10px] font-bold text-rose-700 bg-rose-100 rounded px-1 mr-1">重修</span>' : ''}<span class="font-semibold text-slate-900">${esc(o.course_name)}</span> <span class="text-slate-500">${esc(o.slot)} · ${o.credits} 學分</span></span>
                    ${alts.length ? `<select aria-label="換成同時段的課" onchange="swapPlanRec('${esc(o.offering_id)}', this.value)" class="min-w-0 flex-1 sm:flex-none sm:max-w-[16rem] max-w-full border border-slate-300 rounded px-1.5 py-1 bg-white"><option value="">換課…</option>${alts.map(a => `<option value="${esc(a.offering_id)}">${esc(a.course_name)}（${a.credits} 學分）</option>`).join('')}</select>` : ''}
                    <button type="button" onclick="dropPlanRec('${esc(o.offering_id)}')" aria-label="取消推薦 ${esc(o.course_name)}" class="shrink-0 w-7 h-7 rounded border border-slate-300 text-slate-600 hover:border-rose-400 hover:text-rose-700">✕</button>
                </li>`;
            }).join('') || '<li class="text-slate-600">推薦的課都取消了。</li>'}</ul>
        </div>`;
    const bar = document.createElement('div');
    bar.id = 'planConfirmBar';
    bar.className = 'fixed inset-x-0 bottom-0 z-40 border-t border-slate-200 bg-white/95 backdrop-blur px-3 py-2.5';
    bar.innerHTML = `<div class="max-w-5xl mx-auto flex items-center justify-between gap-2">
            <span class="text-xs text-slate-600 min-w-0 truncate">推薦的課還沒儲存</span>
            <span class="flex gap-2 shrink-0">
                <button type="button" onclick="cancelPlanPreview()" class="text-sm font-bold rounded px-4 py-2 border border-slate-300 text-slate-700 bg-white">取消</button>
                <button type="button" onclick="confirmPlanPreview()" class="text-sm font-bold rounded px-4 py-2 bg-ukn-800 hover:bg-ukn-900 text-white">確定</button>
            </span></div>`;
    document.getElementById('tab-plan')?.appendChild(bar);
    document.getElementById('tab-plan')?.classList.add('pb-20');
}

function dropPlanRec(id) {
    planChosen.delete(id);
    planPreview?.recommended.delete(id);
    refreshPlanBlocks(); renderPlanSaveBar(); renderPlanPreview(); schedulePlanCheck();
}

function swapPlanRec(oldId, newId) {
    if (!newId) return;
    const o = planOfferings.find(x => x.offering_id === newId);
    planChosen.delete(oldId);
    planPreview?.recommended.delete(oldId);
    if (o && planBlockReason(o)) { planChosen.add(oldId); planPreview?.recommended.add(oldId); toast(planBlockReason(o), 'error'); renderPlanPreview(); return; }
    planChosen.add(newId);
    planPreview?.recommended.add(newId);
    refreshPlanBlocks(); renderPlanSaveBar(); renderPlanPreview(); schedulePlanCheck();
}

async function confirmPlanPreview() {
    if (!planChosen.size) { toast('請至少選擇一門課', 'error'); return; }
    let r;
    try {
        r = await api('/api/campus/course-plan/mine', { method: 'PUT', json: { offering_ids: [...planChosen], from_recommend: true, deferred_required: [...planDeferredRequired] } });
    } catch (e) { toast(e.message, 'error'); return; }  // 衝堂、擋修、學分上下限沒過：留在預覽讓使用者調整
    planSaved = { offering_ids: r.offering_ids, saved_at: r.saved_at, from_recommend: r.from_recommend };
    planPreview = null;
    renderPlanPreview(); renderPlanSaveBar(); runPlanCheck();
    toast(r.message + '，首頁課表已更新');
    planRefreshHome();
    if ((r.warnings || []).length) showPlanCreditWarnings(r.warnings);
}

// 12/22：學分超過上限或低於下限 (課務組公告) 只提醒、不擋儲存
function showPlanCreditWarnings(warnings) {
    openModal('⚠ 學分數提醒（已照樣儲存）', `
        <div class="space-y-3 text-sm" role="alert">
            ${warnings.map(w => `<div class="rounded border border-amber-300 bg-amber-50 px-3 py-2 text-amber-900 text-xs break-words">${esc(w)}</div>`).join('')}
            <p class="text-xs text-slate-600">需要超修或低於下限，請先跟導師、課務組確認。</p>
            <div class="text-right"><button type="button" onclick="closeModal()" class="bg-ukn-800 hover:bg-ukn-900 text-white font-bold rounded px-4 py-2 text-sm">知道了</button></div>
        </div>`);
}

// 12/17：存好選課後，首頁的本週課表、今日課表重新載入，選好的課馬上排進去 (標「智慧選課」)
function planRefreshHome() {
    try { if (typeof loadWeekSchedule === 'function') loadWeekSchedule(); } catch (e) { /* 首頁沒開也沒關係 */ }
    try { if (typeof loadDashboard === 'function') loadDashboard(); } catch (e) { /* 同上 */ }
}

function cancelPlanPreview() {
    if (!planPreview) return;
    planChosen = new Set(planPreview.prev);
    planPreview = null;
    renderPlanPreview(); refreshPlanBlocks(); renderPlanSaveBar(); runPlanCheck();
}

// 還沒按確定就離開：切換分頁與關閉網頁都提醒
if (typeof registerTabLeaveGuard === 'function') registerTabLeaveGuard('tab-plan', () => planPreview ? '推薦的課還沒儲存，確定要離開嗎？' : null);
window.addEventListener('beforeunload', e => { if (planPreview) { e.preventDefault(); e.returnValue = '推薦的課還沒儲存'; } });

// =====================================================================
// 證照、競賽與作品集
// =====================================================================

async function loadCerts() {
    const body = document.getElementById('certsBody');
    loadCertStats();
    if (!isLoggedIn()) { body.innerHTML = loginPrompt('登入學生帳號即可上傳證照與獎狀。'); return; }
    if (isStaff()) { loadCertReview('待審核'); return; }
    if (currentUser.role === '家長') {
        body.innerHTML = `<div class="text-sm text-slate-500">家長帳號可在「畢業進度」查看子女的證照進度。</div>
            <div><h3 class="font-bold text-slate-900 mb-2">🎖️ 子女的獎懲與幹部</h3><div id="myRecordsBox"></div></div>`;
        loadMyRecords();
        return;
    }
    body.innerHTML = `
        <div id="certExemptionReminder"></div>
        <form onsubmit="submitCert(event)" class="rounded border border-slate-200 bg-slate-50 p-4 grid grid-cols-1 sm:grid-cols-2 gap-3 text-sm">
            <div><label class="block text-xs font-semibold text-slate-600 mb-1">類別</label>
                <select name="kind" onchange="document.getElementById('certAwardRow').classList.toggle('hidden', this.value !== '競賽'); renderCertNameChoices(this.value)" class="w-full border border-slate-300 rounded px-3 py-2 bg-white">
                    <option>證照</option><option>競賽</option><option>作品</option></select></div>
            <div><label for="certNameSelect" class="block text-xs font-semibold text-slate-600 mb-1">名稱 *</label>
                <select id="certNameSelect" onchange="pickCertName(this)" class="w-full border border-slate-300 rounded px-3 py-2 bg-white"></select>
                <input id="certNameInput" name="name" required maxlength="80" placeholder="輸入名稱" aria-label="名稱" class="hidden mt-2 w-full border border-slate-300 rounded px-3 py-2"></div>
            <div><label class="block text-xs font-semibold text-slate-600 mb-1">發證 / 主辦單位</label><input name="issuer" maxlength="80" class="w-full border border-slate-300 rounded px-3 py-2"></div>
            <div><label class="block text-xs font-semibold text-slate-600 mb-1">取得日期</label><input type="date" name="issue_date" class="w-full border border-slate-300 rounded px-3 py-2"></div>
            <div><label class="block text-xs font-semibold text-slate-600 mb-1">證號</label><input name="number" maxlength="60" class="w-full border border-slate-300 rounded px-3 py-2"></div>
            <div id="certAwardRow" class="hidden"><label class="block text-xs font-semibold text-slate-600 mb-1">名次 / 獎項</label><input name="award" maxlength="60" placeholder="例如：全國第二名" class="w-full border border-slate-300 rounded px-3 py-2"></div>
            <div class="sm:col-span-2"><label class="block text-xs font-semibold text-slate-600 mb-1">說明（作品集可寫作品介紹）</label><textarea name="description" rows="2" maxlength="500" class="w-full border border-slate-300 rounded px-3 py-2"></textarea></div>
            <div class="sm:col-span-2"><label class="block text-xs font-semibold text-slate-600 mb-1">證書 / 獎狀照片或 PDF（最多 4 個，證照與競賽必附）</label><input type="file" name="files" multiple accept=".pdf,.png,.jpg,.jpeg,.webp" class="w-full text-sm"></div>
            <div class="sm:col-span-2 flex items-center justify-between gap-2"><span class="text-[11px] text-slate-500">送出後由班導確認，確認通過才會列入畢業門檻。</span>
                <button class="bg-ukn-800 hover:bg-ukn-900 text-white font-bold rounded px-5 py-2">送出給班導確認</button></div>
        </form>
        <details class="rounded border border-amber-200 bg-amber-50 p-4 text-sm">
            <summary class="cursor-pointer font-bold text-amber-900">💡 小提醒：證照可以怎麼寫進自傳／履歷？</summary>
            <ul class="list-disc pl-5 mt-2 space-y-1 text-xs text-amber-900">
                <li>寫出具體分數／級別與取得日期，比只寫證照名稱更有說服力（例如「多益 650 分，2026/10 取得」）。</li>
                <li>搭配一句你實際「用這項技能做過什麼」，例如做過的作業、專題或打工經驗，讓證照跟能力連起來。</li>
                <li>想考自己想要的證照（不一定是班導要求的）也可以上傳在這裡，之後寫自傳、找實習都用得到。</li>
            </ul>
        </details>
        <div>
            <div class="flex flex-wrap items-end justify-between gap-2 mb-2">
                <div><h3 class="font-bold text-slate-900">📌 我的證照牆</h3>
                    <p class="text-[11px] text-slate-500">拖曳便利貼可以自己排位置，點一下就能看證照。在「獎助學金檢核」收藏的獎學金也會貼在這裡（藍色）。</p></div>
                <button type="button" onclick="tidyCertBoard()" class="text-xs border border-slate-300 rounded px-2.5 py-1 hover:border-ukn-500">🧹 自動排整齊</button>
            </div>
            <div id="certBoard" class="cert-board" aria-label="我的證照牆"></div>
        </div>
        <div><h3 class="font-bold text-slate-900 mb-2">我的紀錄</h3><div id="myCertList" class="space-y-2"></div></div>
        <div><h3 class="font-bold text-slate-900 mb-2">🎖️ 我的獎懲與幹部</h3><div id="myRecordsBox"></div></div>`;
    renderCertNameChoices('證照');
    loadMyCerts();
    loadMyRecords();
    loadCertExemptionReminder();
}

async function loadCertExemptionReminder() {
    const box = document.getElementById('certExemptionReminder');
    if (!box) return;
    try {
        const res = await api('/api/campus/certs/exemption-reminder');
        const items = res.data || [], ready = res.ready || [];
        if (!items.length && !ready.length) { box.innerHTML = ''; return; }
        box.innerHTML = `${ready.length ? `<div class="rounded border border-emerald-200 bg-emerald-50 p-4 text-sm space-y-2 mb-3">
            <div class="font-bold text-emerald-900">✅ 你已經有可以抵免學分的證照，可以線上申請抵免：</div>
            ${ready.map(certExemptionReadyRow).join('')}
            <div class="text-[11px] text-emerald-800">送出後依序由導師、科主任、教務處註冊組簽核，進度在「線上申請」看得到。</div>
        </div>` : ''}
        ${items.length ? `<div class="rounded border border-ukn-200 bg-ukn-50 p-4 text-sm space-y-1.5">
            <div class="font-bold text-ukn-900">📣 這些證照現在就有管道可以考，考到還能申請學分抵免：</div>
            ${items.map(r => `<div class="text-xs text-ukn-800">・<strong>${esc(r.label)}</strong> → 可抵免「${esc(r.exempts_course)}」共 ${r.credits} 學分（${esc(r.note)}申請請洽 ${esc(r.office)}）</div>`).join('')}
        </div>` : ''}`;
    } catch (e) { /* 非必要功能，失敗就不顯示 */ }
}

// 證照學分抵免：已持有可抵免證照的一列 —— 還沒申請顯示「申請抵免」(開既有線上申辦表單並帶入資料)，申請過顯示進度
function certExemptionReadyRow(r) {
    const app = r.application;
    const action = app
        ? `<button type="button" onclick="switchTab('tab-checklist')" class="text-xs rounded border border-emerald-300 bg-white px-2 py-1 text-emerald-800 hover:border-emerald-500">申請${esc(app.status)}・看進度</button>`
        : (r.apply_item_id != null
            ? `<button type="button" data-cert-exempt="${esc(JSON.stringify({ id: r.apply_item_id, prefill: r.prefill }))}" onclick="applyCertExemption(this)" class="text-xs font-bold rounded bg-emerald-700 hover:bg-emerald-800 text-white px-3 py-1.5">申請抵免</button>`
            : `<span class="text-xs text-slate-500">請洽 ${esc(r.office)}</span>`);
    return `<div class="flex flex-wrap items-center justify-between gap-2 rounded bg-white border border-emerald-100 px-3 py-2">
        <div class="text-xs text-slate-700 min-w-0"><strong>${esc(r.cert_name)}</strong> → 抵免「${esc(r.exempts_course)}」共 ${r.credits} 學分</div>
        ${action}
    </div>`;
}

function applyCertExemption(btn) {
    const d = JSON.parse(btn.dataset.certExempt);
    openApplyModal(d.id, null, d.prefill);
}

// 獎懲與幹部 (T18)：學生、家長 GET /api/campus/records/mine；班導在學生個人總覽看
async function loadMyRecords() {
    const box = document.getElementById('myRecordsBox');
    if (!box) return;
    try { box.innerHTML = renderRecords(await api('/api/campus/records/mine')); }
    catch (e) { box.innerHTML = `<div class="text-sm text-rose-700">${esc(e.message)}</div>`; }
}

const RECORD_TONE = { '嘉獎': 'bg-emerald-100 text-emerald-800', '小功': 'bg-emerald-200 text-emerald-900', '大功': 'bg-emerald-600 text-white',
    '申誡': 'bg-amber-100 text-amber-900', '小過': 'bg-rose-100 text-rose-800', '大過': 'bg-rose-600 text-white' };

function renderRecords(r) {
    if (!r.data.length) return '<div class="text-sm text-slate-500">還沒有獎懲或幹部紀錄</div>';
    const t = r.totals;
    const count = names => names.filter(n => t[n]).map(n => `${n} ${t[n]} 次`).join('、');
    const summary = `<div class="flex flex-wrap gap-2 text-sm">
        ${r.positions.length ? `<span class="rounded border border-ukn-200 bg-ukn-50 text-ukn-900 px-2.5 py-1">這學期擔任：<strong>${r.positions.map(esc).join('、')}</strong></span>` : ''}
        <span class="rounded border border-emerald-200 bg-emerald-50 text-emerald-900 px-2.5 py-1">獎勵：${r.rewards ? count(['嘉獎', '小功', '大功']) : '沒有'}</span>
        <span class="rounded border ${r.punishments ? 'border-rose-200 bg-rose-50 text-rose-800' : 'border-slate-200 text-slate-600'} px-2.5 py-1">懲處：${r.punishments ? count(['申誡', '小過', '大過']) : '沒有'}</span>
    </div>`;
    const rows = r.data.map(x => `<div class="flex flex-wrap items-center gap-2 text-sm rounded border border-slate-200 px-3 py-2">
        <span class="text-xs text-slate-500 w-12">${esc(x.semester)}</span>
        ${x.kind === '幹部'
            ? `<span class="text-xs font-bold rounded px-2 py-0.5 bg-ukn-100 text-ukn-900">幹部</span><span class="font-semibold">${esc(x.item)}</span>${x.reason ? `<span class="text-slate-600">（${esc(x.reason)}）</span>` : ''}`
            : `<span class="text-xs font-bold rounded px-2 py-0.5 ${RECORD_TONE[x.item] || ''}">${esc(x.item)}${x.count > 1 ? ` ${x.count} 次` : ''}</span><span class="text-slate-700">${esc(x.reason)}</span>`}
    </div>`).join('');
    return `<div class="space-y-2">${summary}<div class="space-y-1.5">${rows}</div></div>`;
}

const CERT_TONE = { '已通過': 'green', '待審核': 'amber', '已退回': 'red' };

async function loadMyCerts() {
    try {
        const items = (await api('/api/campus/certs/mine')).data;
        renderCertBoard(items);
        document.getElementById('myCertList').innerHTML = items.length ? items.map(i => `
            <div class="rounded border border-slate-200 p-3 flex flex-col sm:flex-row sm:items-center gap-3">
                <div class="flex-1 min-w-0">
                    <div class="flex flex-wrap items-center gap-2"><span class="text-[11px] text-slate-500 border border-slate-200 rounded px-1">${esc(i.kind)}</span><span class="font-semibold text-slate-900">${esc(i.name)}</span>${statusBadge(i.status, CERT_TONE[i.status])}</div>
                    <div class="text-[11px] text-slate-500 mt-0.5">${esc(i.issuer)}${i.issue_date ? ` · ${esc(i.issue_date)}` : ''}${i.award ? ` · ${esc(i.award)}` : ''}${i.reviewer ? ` · 確認：${esc(i.reviewer)}` : ''}</div>
                    ${i.review_note ? `<div class="text-xs text-rose-700 mt-1">班導意見：${esc(i.review_note)}</div>` : ''}
                </div>
                <div class="flex items-center gap-2 flex-wrap">${fileLinks(i.files)}
                    ${i.status !== '已通過' ? `<button type="button" onclick="deleteCert(${Number(i.id)})" class="text-xs text-rose-700 border border-rose-200 rounded px-2 py-1 hover:bg-rose-50">刪除</button>` : ''}</div>
            </div>`).join('') : '<div class="text-sm text-slate-500">還沒有上傳紀錄。</div>';
    } catch (e) { toast(e.message, 'error'); }
}

async function submitCert(event) {
    event.preventDefault();
    const btn = event.target.querySelector('button');
    btn.disabled = true;
    try {
        const res = await fetch('/api/campus/certs', { method: 'POST', body: new FormData(event.target) });
        const data = await res.json();
        if (!res.ok) throw new Error(data.message);
        toast(data.message);
        event.target.reset();
        renderCertNameChoices('證照');
        loadMyCerts();
    } catch (e) { toast(e.message, 'error'); }
    btn.disabled = false;
}

// 名稱用選的：證照、競賽列出常見的 (選了自動帶入發證 / 主辦單位)，清單沒有的選「其他」再自己打；作品每件都不同，直接打字
const CERT_NAME_CHOICES = {
    '證照': [
        ['技能檢定（勞動部）', '勞動部勞動力發展署技能檢定中心', ['乙級電腦軟體應用技術士', '丙級電腦軟體應用技術士', '乙級電腦硬體裝修技術士', '丙級電腦硬體裝修技術士',
            '乙級網頁設計技術士', '丙級網頁設計技術士', '乙級電腦軟體設計技術士', '丙級電腦軟體設計技術士']],
        ['TQC 電腦技能認證', '財團法人中華民國電腦技能基金會', ['TQC 文書處理（Word）', 'TQC 電子試算表（Excel）', 'TQC 電腦簡報（PowerPoint）',
            'TQC 程式語言（Python）', 'TQC+ 網頁設計工程師']],
        ['語言檢定', '', [['全民英檢初級', '財團法人語言訓練測驗中心'], ['全民英檢中級', '財團法人語言訓練測驗中心'], ['全民英檢中高級', '財團法人語言訓練測驗中心'],
            ['多益測驗 550 分以上', '忠欣股份有限公司'], ['多益測驗 600 分以上', '忠欣股份有限公司'], ['多益測驗 750 分以上', '忠欣股份有限公司']]],
        ['國際認證', 'Microsoft / Certiport', ['MOS Word', 'MOS Excel', 'MOS PowerPoint', 'IC3 計算機綜合能力']],
    ],
    '競賽': [
        ['校內競賽', '', [['校內程式設計競賽', '康寧大學資訊管理科'], ['校內簡報競賽', '康寧大學學務處'], ['校內英文單字比賽', '康寧大學語言中心']]],
        ['全國 / 國際競賽', '', [['全國技藝競賽 資訊技術類', '教育部國民及學前教育署'], ['全國大專校院資訊應用服務創新競賽', '教育部'],
            ['全國專科學校專題實作競賽', '教育部技術及職業教育司'], ['AERC 亞洲智慧型機器人大賽', 'AERC 亞洲機器人聯盟'], ['IIIC 國際創新發明競賽', '台灣創新發明人協會']]],
    ],
};
const CERT_OTHER = '__other__';

function renderCertNameChoices(kind) {
    const select = document.getElementById('certNameSelect');
    const input = document.getElementById('certNameInput');
    if (!select || !input) return;
    const groups = CERT_NAME_CHOICES[kind];
    input.value = '';
    // 看得到的那一格才設必填 (藏起來的必填欄位會讓瀏覽器擋下送出又不說原因)
    select.required = !!groups;
    input.required = !groups;
    if (!groups) {  // 作品：直接打字
        select.classList.add('hidden');
        input.classList.remove('hidden', 'mt-2');
        input.placeholder = '例如：班級網站製作';
        return;
    }
    select.classList.remove('hidden');
    input.classList.add('hidden', 'mt-2');
    input.placeholder = '輸入名稱';
    select.innerHTML = `<option value="">請選擇${esc(kind)}</option>` + groups.map(([label, issuer, items]) =>
        `<optgroup label="${esc(label)}">${items.map(it => {
            const [name, org] = Array.isArray(it) ? it : [it, issuer];
            return `<option value="${esc(name)}" data-issuer="${esc(org)}">${esc(name)}</option>`;
        }).join('')}</optgroup>`).join('') + `<option value="${CERT_OTHER}">其他（自行輸入）</option>`;
}

function pickCertName(select) {
    const input = document.getElementById('certNameInput');
    const other = select.value === CERT_OTHER;
    input.classList.toggle('hidden', !other);
    input.required = other;
    input.value = other ? '' : select.value;  // 真正送出的是 input (name="name")
    if (other) input.focus();
    // 發證單位：空白或是上次自動帶入的才換掉，使用者自己打的不動
    const issuer = select.selectedOptions[0]?.dataset.issuer || '';
    const issuerInput = select.form.querySelector('[name=issuer]');
    if (issuerInput && (!issuerInput.value || issuerInput.dataset.auto === '1')) {
        issuerInput.value = issuer;
        issuerInput.dataset.auto = issuer ? '1' : '';
        issuerInput.oninput = () => { issuerInput.dataset.auto = ''; };
    }
}

async function deleteCert(id) {
    if (!confirm('確定刪除這筆紀錄？')) return;
    try { await api(`/api/campus/certs/${id}`, { method: 'DELETE' }); toast('已刪除'); closeModal(); loadMyCerts(); }
    catch (e) { toast(e.message, 'error'); }
}

// ---------- 證照牆：便利貼可以拖曳排位置，點一下看證照 ----------
// 位置存比例 (0~1)：牆的寬高不同 (手機 / 電腦) 也會排在差不多的地方

let certBoardItems = [];
let certBoardLayout = {};
let certBoardSaveTimer = null;
const CERT_KIND_ICON = { '證照': '🏅', '競賽': '🏆', '作品': '🎨' };

// 牆上的每張便利貼：證照 key 是證照 id；收藏的獎學金 key 是 "sch-<獎學金 id>"
async function renderCertBoard(items) {
    const board = document.getElementById('certBoard');
    if (!board) return;
    const [layout, sch] = await Promise.all([
        api('/api/campus/certs/board').then(r => r.layout || {}).catch(() => ({})),
        api('/api/campus/scholarships').then(r => r.data.filter(s => s.favorited)).catch(() => [])]);
    certBoardLayout = layout;
    certBoardItems = [...items.map(it => ({ ...it, key: String(it.id), tiltSeed: Number(it.id) })),
        ...sch.map((s, i) => ({ ...s, key: `sch-${s.id}`, kind: '獎學金', sch: true, tiltSeed: i + 3 }))];
    if (!certBoardItems.length) {
        board.innerHTML = '<div class="absolute inset-0 flex items-center justify-center text-sm text-amber-950/70 px-6 text-center">上傳證照、獎狀或作品，或在「獎助學金檢核」收藏獎學金，就會變成一張便利貼貼在這裡。</div>';
        return;
    }
    // 還沒排過的便利貼放到空位 (依序往右、往下)
    certBoardItems.forEach((it, i) => {
        if (!certBoardLayout[it.key]) certBoardLayout[it.key] = defaultNoteSpot(i, certBoardItems.length);
    });
    board.innerHTML = certBoardItems.map(it => {
        const tilt = ((it.tiltSeed * 37) % 7) - 3;  // 每張固定歪一點點，看起來像手貼的
        if (it.sch) {
            const status = it.expired ? '已截止' : it.days_left == null ? '長期受理' : it.days_left === 0 ? '今天截止' : `剩 ${it.days_left} 天截止`;
            return `
        <button type="button" class="cert-note cert-note-獎學金" data-id="${esc(it.key)}" style="--tilt:${tilt}deg; transform: rotate(${tilt}deg)"
            aria-label="收藏的獎學金：${esc(it.name)}，${esc(status)}。點一下看要準備什麼，拖曳可移動，也可用方向鍵移動">
            <span class="pin" aria-hidden="true">📌</span>
            <span class="block text-[10px] font-bold text-slate-600">💰 收藏的獎學金</span>
            <span class="block text-sm font-bold text-slate-900 leading-snug line-clamp-2">${esc(it.name)}</span>
            <span class="block mt-1 text-[10px] font-bold ${it.expired ? 'text-slate-500' : it.days_left != null && it.days_left <= 7 ? 'text-rose-700' : 'text-amber-800'}">${esc(status)}</span>
            <span class="block text-[10px] text-slate-600">要準備 ${(it.prepare || []).length} 項文件</span>
        </button>`;
        }
        const thumb = (it.files || []).find(f => f.type === 'image');
        return `
        <button type="button" class="cert-note cert-note-${esc(it.kind)}" data-id="${esc(it.key)}" style="--tilt:${tilt}deg; transform: rotate(${tilt}deg)"
            aria-label="${esc(it.kind)}：${esc(it.name)}，${esc(it.status)}。點一下查看，拖曳可移動，也可用方向鍵移動">
            <span class="pin" aria-hidden="true">📌</span>
            <span class="block text-[10px] font-bold text-slate-600">${CERT_KIND_ICON[it.kind] || '📄'} ${esc(it.kind)}</span>
            <span class="block text-sm font-bold text-slate-900 leading-snug line-clamp-2">${esc(it.name)}</span>
            ${thumb ? `<img src="${esc(thumb.url)}" alt="" class="mt-1 w-full h-12 object-cover rounded-sm border border-black/10 pointer-events-none" loading="lazy">` : ''}
            <span class="block mt-1 text-[10px] ${it.status === '已通過' ? 'text-emerald-800' : it.status === '已退回' ? 'text-rose-700' : 'text-amber-800'} font-bold">${it.status === '已通過' ? '✓ 班導已確認' : esc(it.status)}</span>
            ${it.issue_date ? `<span class="block text-[10px] text-slate-500">${esc(it.issue_date)}</span>` : ''}
        </button>`;
    }).join('');
    board.querySelectorAll('.cert-note').forEach(bindCertNote);
    placeCertNotes();
}

function defaultNoteSpot(index, total) {
    const cols = window.innerWidth < 640 ? 2 : 5;
    const rows = Math.max(1, Math.ceil(total / cols));
    const col = index % cols, row = Math.floor(index / cols);
    return { x: cols > 1 ? col / (cols - 1) : 0, y: rows > 1 ? Math.min(1, row / Math.max(rows - 1, 2)) : 0, z: index };
}

// 比例 → 像素
function placeCertNotes() {
    const board = document.getElementById('certBoard');
    if (!board) return;
    const W = board.clientWidth, H = board.clientHeight;
    board.querySelectorAll('.cert-note').forEach(note => {
        const pos = certBoardLayout[note.dataset.id] || { x: 0, y: 0, z: 0 };
        note.style.left = `${pos.x * Math.max(0, W - note.offsetWidth)}px`;
        note.style.top = `${pos.y * Math.max(0, H - note.offsetHeight)}px`;
        note.style.zIndex = String(10 + (pos.z || 0));
    });
}
window.addEventListener('resize', () => placeCertNotes());

function bringNoteToFront(id) {
    const top = Math.max(0, ...Object.values(certBoardLayout).map(p => p.z || 0));
    certBoardLayout[id] = { ...certBoardLayout[id], z: top + 1 };
}

function bindCertNote(note) {
    const id = note.dataset.id;
    let start = null;
    note.addEventListener('pointerdown', e => {
        if (e.button !== 0) return;
        const board = document.getElementById('certBoard');
        start = { px: e.clientX, py: e.clientY, left: note.offsetLeft, top: note.offsetTop, moved: false,
                  maxX: Math.max(0, board.clientWidth - note.offsetWidth), maxY: Math.max(0, board.clientHeight - note.offsetHeight) };
        note.setPointerCapture(e.pointerId);
    });
    note.addEventListener('pointermove', e => {
        if (!start) return;
        const dx = e.clientX - start.px, dy = e.clientY - start.py;
        if (!start.moved && Math.hypot(dx, dy) < 5) return;  // 手指抖一下不算拖曳
        if (!start.moved) {
            start.moved = true;
            note.classList.add('dragging');
            bringNoteToFront(id);
            note.style.zIndex = '9999';
        }
        note.style.left = `${Math.min(start.maxX, Math.max(0, start.left + dx))}px`;
        note.style.top = `${Math.min(start.maxY, Math.max(0, start.top + dy))}px`;
    });
    const finish = () => {
        if (!start) return;
        const s = start;
        start = null;
        note.classList.remove('dragging');
        if (!s.moved) { openCertNote(id); return; }
        certBoardLayout[id] = { x: s.maxX ? note.offsetLeft / s.maxX : 0, y: s.maxY ? note.offsetTop / s.maxY : 0, z: certBoardLayout[id].z };
        placeCertNotes();
        saveCertBoard();
    };
    note.addEventListener('pointerup', finish);
    note.addEventListener('pointercancel', () => { start = null; note.classList.remove('dragging'); placeCertNotes(); });
    // 鍵盤：Enter / 空白鍵開啟 (button 預設行為會觸發 click)，方向鍵移動
    note.addEventListener('click', e => { if (e.detail === 0) openCertNote(id); });
    note.addEventListener('keydown', e => {
        const step = { ArrowLeft: [-0.05, 0], ArrowRight: [0.05, 0], ArrowUp: [0, -0.05], ArrowDown: [0, 0.05] }[e.key];
        if (!step) return;
        e.preventDefault();
        const p = certBoardLayout[id];
        certBoardLayout[id] = { ...p, x: Math.min(1, Math.max(0, p.x + step[0])), y: Math.min(1, Math.max(0, p.y + step[1])) };
        placeCertNotes();
        saveCertBoard();
    });
}

function saveCertBoard() {
    clearTimeout(certBoardSaveTimer);
    certBoardSaveTimer = setTimeout(async () => {
        try { await api('/api/campus/certs/board', { method: 'PUT', json: { positions: certBoardLayout } }); }
        catch (e) { toast(`排列位置沒存到：${e.message}`, 'error'); }
    }, 400);
}

function tidyCertBoard() {
    certBoardItems.forEach((it, i) => { certBoardLayout[it.key] = defaultNoteSpot(i, certBoardItems.length); });
    placeCertNotes();
    saveCertBoard();
    toast('已排整齊');
}

function openCertNote(key) {
    const it = certBoardItems.find(x => x.key === String(key));
    if (!it) return;
    if (it.sch) { openScholarshipNote(it); return; }
    const row = (label, value) => value ? `<div class="flex gap-3 text-sm"><span class="w-20 shrink-0 text-slate-500">${label}</span><span class="text-slate-900 break-words">${esc(value)}</span></div>` : '';
    const files = (it.files || []).map(f => f.type === 'image'
        ? `<a href="${esc(f.url)}" target="_blank" rel="noopener" class="block"><img src="${esc(f.url)}" alt="${esc(f.name)}" class="w-full max-h-[60vh] object-contain rounded border border-slate-200 bg-slate-50"></a>`
        : `<div class="space-y-1"><iframe src="${esc(f.url)}" title="${esc(f.name)}" class="w-full h-[60vh] rounded border border-slate-200"></iframe>
               <a href="${esc(f.url)}" target="_blank" rel="noopener" class="text-xs text-ukn-700 hover:underline">📄 另開視窗看「${esc(f.name)}」↗</a></div>`).join('');
    openModal(`${CERT_KIND_ICON[it.kind] || '📄'} ${it.name}`, `
        <div class="space-y-4">
            <div class="space-y-1.5">
                ${row('類別', it.kind)}${row('狀態', it.status === '已通過' ? `已通過（${it.reviewer} 確認）` : it.status)}
                ${row('發證單位', it.issuer)}${row('取得日期', it.issue_date)}${row('證號', it.number)}${row('名次', it.award)}${row('說明', it.description)}
                ${it.review_note ? `<div class="text-xs text-rose-700">班導意見：${esc(it.review_note)}</div>` : ''}
            </div>
            ${files || '<div class="text-sm text-slate-500">這筆沒有附檔案。</div>'}
            ${it.status !== '已通過' ? `<div class="text-right"><button type="button" onclick="deleteCert(${Number(it.id)})" class="text-xs text-rose-700 border border-rose-200 rounded px-2.5 py-1 hover:bg-rose-50">刪除這筆</button></div>` : ''}
        </div>`, true);
}

// 收藏的獎學金便利貼：要準備的文件、資格條件、截止日；可以取消收藏或到獎助學金檢核看完整內容
function openScholarshipNote(s) {
    const deadline = !s.deadline ? '長期受理（沒有截止日）' : s.expired ? `${s.deadline}（已截止）` : `${s.deadline}（${s.days_left === 0 ? '今天截止' : `剩 ${s.days_left} 天`}）`;
    openModal(`💰 ${s.name}`, `
        <div class="space-y-4 text-sm">
            <div class="space-y-1">
                <div class="flex gap-3"><span class="w-16 shrink-0 text-slate-500">承辦</span><span>${esc(s.office)}</span></div>
                <div class="flex gap-3"><span class="w-16 shrink-0 text-slate-500">金額</span><span>${esc(s.amount)}</span></div>
                <div class="flex gap-3"><span class="w-16 shrink-0 text-slate-500">截止</span><span class="${!s.expired && s.days_left != null && s.days_left <= 7 ? 'text-rose-700 font-bold' : ''}">${esc(deadline)}</span></div>
            </div>
            <div class="rounded border border-amber-200 bg-amber-50 p-3">
                <div class="font-bold text-amber-900 mb-1">📋 要準備的文件</div>
                <ul class="list-disc pl-5 space-y-0.5 text-amber-950">${(s.prepare || []).map(d => `<li>${esc(d)}</li>`).join('') || '<li>請洽承辦單位</li>'}</ul>
            </div>
            <div>
                <div class="font-bold text-slate-900 mb-1">申請條件</div>
                <ul class="space-y-0.5 text-slate-700">${s.criteria.map(c => `<li>・${esc(c.text)}${c.auto_value != null ? `<span class="text-[11px] ml-1 ${c.auto_value ? 'text-emerald-700' : 'text-rose-700'}">（系統判斷：${c.auto_value ? '符合' : '不符合'}）</span>` : ''}</li>`).join('')}</ul>
            </div>
            <div class="flex flex-wrap justify-end gap-2">
                <button type="button" onclick="toggleScholarshipFav('${esc(s.id)}', false)" class="text-xs text-slate-600 border border-slate-300 rounded px-3 py-1.5 hover:border-rose-400 hover:text-rose-700">取消收藏</button>
                <button type="button" onclick="closeModal(); switchTab('tab-scholarship')" class="text-xs bg-ukn-800 hover:bg-ukn-900 text-white font-bold rounded px-3 py-1.5">到獎助學金檢核 →</button>
            </div>
        </div>`);
}

async function loadCertReview(status) {
    const body = document.getElementById('certsBody');
    try {
        const r = await api(`/api/campus/certs/review?status=${encodeURIComponent(status)}`);
        body.innerHTML = `
            <div class="flex flex-wrap items-center justify-between gap-2">
                <div class="text-sm text-slate-600">確認範圍：<strong>${esc(r.scope || '—')}</strong></div>
                <div class="flex gap-1 text-xs">${['待審核', '已通過', '已退回', '全部'].map(s => `<button type="button" onclick="loadCertReview('${s}')" class="px-2.5 py-1 rounded border ${s === status ? 'bg-ukn-800 text-white border-ukn-800' : 'border-slate-300'}">${s}</button>`).join('')}</div>
            </div>
            <div class="space-y-3">${r.data.length ? r.data.map(i => `
                <div class="rounded border border-slate-200 p-4 space-y-2">
                    <div class="flex flex-wrap items-center gap-2"><span class="font-bold text-slate-900">${esc(i.student_name)}</span><span class="text-xs text-slate-500">${esc(i.student_id)} · ${esc(i.class_name)}</span>${statusBadge(i.status, CERT_TONE[i.status])}</div>
                    <div class="text-sm"><span class="text-[11px] text-slate-500 border border-slate-200 rounded px-1 mr-1">${esc(i.kind)}</span><strong>${esc(i.name)}</strong> ${esc(i.award)}</div>
                    <div class="text-xs text-slate-500">${esc(i.issuer)} ${i.number ? `· 證號 ${esc(i.number)}` : ''} ${i.issue_date ? `· ${esc(i.issue_date)}` : ''} · 送出 ${esc(i.created_at.slice(0, 16))}</div>
                    ${i.description ? `<p class="text-xs text-slate-700">${esc(i.description)}</p>` : ''}
                    <div class="flex flex-wrap gap-2">${fileLinks(i.files) || '<span class="text-xs text-slate-400">沒有附檔</span>'}</div>
                    ${i.status === '待審核' ? `
                        <div class="flex flex-col sm:flex-row gap-2 pt-1">
                            <input id="certNote-${i.id}" placeholder="退回原因（退回時必填）" class="flex-1 border border-slate-300 rounded px-3 py-1.5 text-sm">
                            <button type="button" onclick="reviewCert(${i.id}, 'approve')" class="bg-emerald-700 hover:bg-emerald-800 text-white font-bold rounded px-4 py-1.5 text-sm">✓ 確認</button>
                            <button type="button" onclick="reviewCert(${i.id}, 'reject')" class="border border-rose-300 text-rose-700 rounded px-4 py-1.5 text-sm hover:bg-rose-50">退回</button>
                        </div>` : i.review_note ? `<div class="text-xs text-slate-500">意見：${esc(i.review_note)}</div>` : ''}
                </div>`).join('') : '<div class="text-sm text-slate-500">目前沒有資料。</div>'}</div>`;
    } catch (e) { body.innerHTML = `<div class="text-sm text-rose-700">${esc(e.message)}</div>`; }
}

async function reviewCert(id, action) {
    const note = document.getElementById(`certNote-${id}`)?.value || '';
    try {
        const r = await api(`/api/campus/certs/${id}/review`, { json: { action, note } });
        toast(r.message);
        loadCertReview('待審核');
        loadCertStats();
        if (typeof pollStaffAlerts === 'function') pollStaffAlerts();
    } catch (e) { toast(e.message, 'error'); }
}

async function loadCertStats() {
    const box = document.getElementById('certStatsBody');
    try {
        const r = await api('/api/campus/certs/stats');
        const bars = (rows, label) => rows.length ? `
            <div class="space-y-2.5">${rows.map(b => `
                <div>
                    <div class="flex items-center justify-between text-xs mb-1 gap-2">
                        <span class="font-semibold text-slate-800">${esc(b.name)} ${b.mine ? '<span class="text-[10px] border border-ukn-300 text-ukn-700 px-1.5 rounded font-bold ml-1">我有</span>' : ''}</span>
                        <span class="text-slate-600 whitespace-nowrap">${b.holders} 人 · ${b.percent}%</span>
                    </div>
                    <div class="w-full h-3 rounded-full bg-slate-100 overflow-hidden" title="${esc(b.name)}：${b.holders} / ${r.cohort_size} 人">
                        <div class="h-full rounded-full ${b.mine ? 'bg-ukn-700' : 'bg-ukn-300'}" style="width:${Math.max(3, b.percent)}%"></div>
                    </div>
                </div>`).join('')}</div>` : `<div class="text-xs text-slate-500">同年級目前還沒有已確認的${label}紀錄。</div>`;
        box.innerHTML = `
            <p class="text-xs text-slate-500 mb-3">${r.admission_year ? `${r.admission_year} 學年度入學` : '全校'}共 ${r.cohort_size} 人 · 只計算班導已確認的紀錄${r.pending_count ? `（另有 ${r.pending_count} 筆待確認）` : ''}</p>
            <div class="grid grid-cols-1 lg:grid-cols-2 gap-6">
                <div><h4 class="text-xs font-bold text-slate-600 mb-2">證照</h4>${bars(r.certificates, '證照')}</div>
                <div><h4 class="text-xs font-bold text-slate-600 mb-2">競賽得獎</h4>${bars(r.competitions, '競賽')}</div>
            </div>`;
    } catch (e) { box.innerHTML = `<div class="text-sm text-rose-700">${esc(e.message)}</div>`; }
}


// =====================================================================
// 我的課表 (老師)：使用 /api/campus/teachers (課表來自 class_schedule、Office Hour 來自教師辦公室資料)
// =====================================================================

async function loadMySchedule() {
    const body = document.getElementById('myScheduleBody');
    // 12/27：學生、家長打開「我的課表」看的是自己 (子女) 班級的上課課表，跟首頁「本週課表」同一份資料
    if (['學生', '家長'].includes(currentUser?.role)) return loadStudentMySchedule(body);
    if (currentUser?.role !== '老師') { body.innerHTML = '<div class="text-sm text-slate-500">「我的課表」給學生、家長看自己的上課課表，老師看授課課表；請先用學生或老師帳號登入。</div>'; return; }
    try {
        const r = await api('/api/campus/teachers');
        const myName = currentUser.full_name.replace(/\s*老師$/, '');
        const me = r.data.find(t => t.name === myName);
        if (!me) { body.innerHTML = '<div class="text-sm text-slate-500">系統裡還沒有你的授課資料，請洽教務處建立。</div>'; return; }
        const periods = Object.entries(r.periods).map(([p, [s, e]]) => ({ p: Number(p), s, e }));
        const today = new Date().getDay() || 7;
        // 格子只畫第 1-9 節 (週六日有白天的課才加欄)；夜間第 10 節以後的課在下面另外列
        const { grid, night, days } = splitTeacherTimetable(me.timetable);
        const hours = me.timetable.reduce((n, c) => n + c.period_end - c.period_start + 1, 0);
        const classes = [...new Set(me.timetable.map(c => c.class_name))];
        const isOfficeHour = (d, per) => me.office_hours.some(o => o.weekday === d && o.start <= per.s && per.e <= o.end);
        const stateTone = { '上課中': 'bg-rose-100 text-rose-800', '可以找老師': 'bg-emerald-100 text-emerald-800' }[me.status.state] || 'bg-slate-100 text-slate-700';
        const rows = periods.map(per => `<tr>
            <th class="p-2 text-left align-top whitespace-nowrap bg-slate-50 border border-slate-200"><div class="text-xs font-bold text-slate-700">第 ${per.p} 節</div><div class="text-[10px] text-slate-500">${per.s}–${per.e}</div></th>
            ${days.map(d => {
                const c = grid.find(x => x.weekday === d && x.period_start <= per.p && per.p <= x.period_end);
                if (c && c.period_start !== per.p) return '';
                const todayCls = d === today ? ' bg-ukn-50/40' : '';
                if (c) return `<td rowspan="${c.period_end - c.period_start + 1}" class="p-2 align-top border border-slate-200 bg-ukn-50${todayCls}">
                    <div class="text-sm font-bold text-ukn-900">${esc(c.course_name)}</div>
                    <div class="text-[11px] text-slate-600 mt-0.5">${[c.class_name, c.classroom].filter(Boolean).map(esc).join(' · ')}</div></td>`;
                return `<td class="p-2 align-top border border-slate-200${todayCls}">${isOfficeHour(d, per) ? `<span class="text-[11px] text-emerald-700 font-semibold">Office Hour</span><div class="text-[10px] text-slate-500">${esc(me.office)}</div>` : ''}</td>`;
            }).join('')}</tr>`).join('');
        body.innerHTML = `
            <div class="grid grid-cols-1 sm:grid-cols-3 gap-3 text-xs">
                <div class="bg-slate-50 p-3 rounded border border-slate-200"><div class="text-slate-500">現在</div>
                    <div class="mt-1"><span class="font-bold px-2 py-0.5 rounded ${stateTone}">${esc(me.status.state)}</span></div>
                    <div class="text-slate-600 mt-1">${esc(me.status.detail)}</div></div>
                <div class="bg-slate-50 p-3 rounded border border-slate-200"><div class="text-slate-500">本週授課</div>
                    <div class="text-lg font-bold text-slate-800 mt-0.5">${hours} 節 · ${me.timetable.length} 門課</div>
                    <div class="text-slate-600">${classes.map(esc).join('、') || '—'}</div></div>
                <div class="bg-slate-50 p-3 rounded border border-slate-200"><div class="text-slate-500">Office Hour${me.office ? ` · ${esc(me.office)}` : ''}</div>
                    ${me.office_hours.map(o => `<div class="text-slate-800 mt-0.5">週${WEEKDAY_TEXT[o.weekday]} ${o.start}–${o.end}</div>`).join('') || '<div class="text-slate-500 mt-0.5">尚未設定</div>'}</div>
            </div>
            <div class="overflow-x-auto"><table class="w-full min-w-[640px] border-collapse text-left">
                <thead><tr><th class="p-2 bg-slate-50 border border-slate-200 w-20"></th>${days.map(d => `<th class="p-2 text-xs text-center border border-slate-200 ${d === today ? 'bg-ukn-800 text-white' : 'bg-slate-50 text-slate-700'}">週${WEEKDAY_TEXT[d]}${d === today ? '（今天）' : ''}</th>`).join('')}</tr></thead>
                <tbody>${rows}</tbody></table></div>
            ${nightClassesHtml(night)}`;
    } catch (e) { body.innerHTML = `<div class="text-sm text-rose-700">${esc(e.message)}</div>`; }
}

async function loadStudentMySchedule(body) {
    const who = currentUser.role === '家長' ? '孩子' : '你';
    try {
        const res = await api('/api/student/week-schedule');
        const rows = res.data || [];
        if (!rows.length) {
            body.innerHTML = `<div class="text-sm text-slate-600">這學期還沒有${who}班級的課表資料，課表公布後會自動顯示；有疑問請洽班導或教務處課務組。</div>`;
            return;
        }
        const courses = [...new Set(rows.map(r => r.course_name).filter(Boolean))];
        const hours = rows.reduce((n, r) => n + r.period_end - r.period_start + 1, 0);
        body.innerHTML = `<p class="text-xs text-slate-600 mb-3">${escapeHtml(currentUser.class_name || '')}${currentUser.class_name ? ' · ' : ''}本週 ${hours} 節 · ${courses.length} 門課${rows.some(r => r.planned) ? '（含智慧選課存好的課）' : ''}</p><div id="myScheduleWeek"></div>`;
        renderWeekScheduleInto(document.getElementById('myScheduleWeek'), res, 'myScheduleMobile');
    } catch (e) { body.innerHTML = `<div class="text-sm text-rose-700">${esc(e.message || '課表暫時無法載入，請稍後再試')}</div>`; }
}

// =====================================================================
// 班級出缺勤 (T13)：班導看導師班；教職員 / 管理員可切換班級
//   資料：GET /api/teacher/class-attendance；提醒：POST /api/campus/notices (只發給該生)
// =====================================================================

const ATTEND_LEVEL = {
    banned: { text: '達門檻（待確認）', badge: 'bg-rose-600 text-white', row: 'bg-rose-50/60' },
    warning: { text: '快扣考', badge: 'bg-amber-500 text-white', row: 'bg-amber-50/50' },
    ok: { text: '正常', badge: 'bg-emerald-100 text-emerald-800', row: '' },
};
let classAttendData = null;

async function loadClassAttendance(className) {
    const body = document.getElementById('classAttendBody');
    body.innerHTML = '<div class="text-sm text-slate-500">讀取中…</div>';
    try {
        const d = await api('/api/teacher/class-attendance' + (className ? `?class_name=${encodeURIComponent(className)}` : ''));
        classAttendData = d;
        document.getElementById('classAttendTitle').textContent = `班級出缺勤：${d.class_name}`;
        const picker = document.getElementById('classAttendPicker');
        picker.classList.toggle('hidden', d.classes.length <= 1);
        picker.innerHTML = d.classes.map(c => `<option ${c === d.class_name ? 'selected' : ''}>${esc(c)}</option>`).join('');
        renderClassAttendance();
    } catch (e) { body.innerHTML = `<div class="text-sm text-rose-700">${esc(e.message)}</div>`; }
}

// 篩選：上方四格可以點；搜尋框打名字或學號
const attendFilter = { kind: 'all', q: '' };
const ATTEND_FILTERS = {
    all: { label: '全部', test: () => true },
    banned: { label: '已達扣考', test: st => st.level === 'banned' },
    warning: { label: '快扣考', test: st => st.level === 'warning' },
    recent: { label: '近 7 天有曠課', test: st => st.recent_absent > 0 },
    absent: { label: '本學期有曠課', test: st => st.totals['曠課'] > 0 },
    full: { label: '全勤', test: st => !st.totals['曠課'] && !st.totals['遲到'] && !st.totals['病假'] },
};

function setAttendFilter(kind) {
    attendFilter.kind = attendFilter.kind === kind ? 'all' : kind;  // 再點一次取消
    renderClassAttendance();
}

function renderClassAttendance() {
    const d = classAttendData, s = d.summary;
    const counts = Object.fromEntries(Object.entries(ATTEND_FILTERS).map(([k, f]) => [k, d.students.filter(f.test).length]));
    const tile = (kind, label, value, tone) => {
        const on = attendFilter.kind === kind;
        return `<button type="button" onclick="setAttendFilter('${kind}')" aria-pressed="${on}"
            class="text-left rounded border p-4 transition ${tone} ${on ? 'ring-2 ring-ukn-700 ring-offset-1' : 'hover:shadow'}">
            <div class="text-sm font-semibold flex justify-between gap-2"><span>${label}</span><span class="text-xs font-normal opacity-70">${on ? '✓ 篩選中' : '點一下篩選'}</span></div>
            <div class="text-2xl font-bold mt-1">${value}</div></button>`;
    };
    document.getElementById('classAttendBody').innerHTML = `
        <div class="grid grid-cols-2 lg:grid-cols-4 gap-3">
            ${tile('banned', '已達扣考', `${s.banned} 人`, s.banned ? 'border-rose-300 bg-rose-50 text-rose-800' : 'border-slate-200 text-slate-700')}
            ${tile('warning', '快扣考', `${s.warning} 人`, s.warning ? 'border-amber-300 bg-amber-50 text-amber-900' : 'border-slate-200 text-slate-700')}
            ${tile('recent', '近 7 天曠課', `${s.recent_absent} 次 · ${counts.recent} 人`, 'border-slate-200 text-slate-700')}
            ${tile('absent', '本學期曠課', `${s.absent_total} 次 · ${counts.absent} 人`, 'border-slate-200 text-slate-700')}
        </div>
        <div class="flex flex-wrap items-center gap-2">
            <input id="attendSearch" type="search" value="${esc(attendFilter.q)}" placeholder="🔍 搜尋姓名或學號" oninput="attendFilter.q = this.value; renderAttendTable()"
                class="flex-1 min-w-[12rem] border border-slate-300 rounded px-3 py-2 text-sm">
            ${Object.entries(ATTEND_FILTERS).map(([k, f]) => `<button type="button" onclick="setAttendFilter('${k}')"
                class="text-sm font-semibold rounded-full border px-3 py-1.5 ${attendFilter.kind === k ? 'bg-ukn-800 border-ukn-800 text-white' : 'border-slate-300 text-slate-700 hover:bg-slate-50'}">${f.label} ${counts[k]}</button>`).join('')}
        </div>
        <div id="attendTable"></div>`;
    renderAttendTable();
}

function renderAttendTable() {
    const d = classAttendData;
    const q = attendFilter.q.trim().toLowerCase();
    const rows = d.students.map((st, i) => [st, i])
        .filter(([st]) => ATTEND_FILTERS[attendFilter.kind].test(st))
        .filter(([st]) => !q || st.full_name.toLowerCase().includes(q) || st.student_id.toLowerCase().includes(q));
    const box = document.getElementById('attendTable');
    if (!d.students.length) { box.innerHTML = '<div class="text-sm text-slate-500">這個班級目前沒有學生資料。</div>'; return; }
    box.innerHTML = `<div class="text-sm text-slate-500 mb-2">顯示 ${rows.length} / ${d.students.length} 位學生</div>` + (rows.length ? `<div class="overflow-x-auto"><table class="w-full min-w-[720px] border-collapse text-left text-sm">
        <thead><tr class="bg-slate-50 text-slate-600 text-sm">
            <th class="p-2 border border-slate-200 whitespace-nowrap">學生</th><th class="p-2 border border-slate-200 whitespace-nowrap">狀態</th>
            <th class="p-2 border border-slate-200 text-center whitespace-nowrap">曠課</th><th class="p-2 border border-slate-200 text-center whitespace-nowrap">遲到</th><th class="p-2 border border-slate-200 text-center whitespace-nowrap">病假</th>
            <th class="p-2 border border-slate-200" title="請假狀態供比對；核准不會自動改寫點名紀錄">請假串接 ⓘ</th><th class="p-2 border border-slate-200">要注意的科目</th><th class="p-2 border border-slate-200 whitespace-nowrap">最近紀錄</th><th class="p-2 border border-slate-200"></th></tr></thead>
        <tbody>${rows.map(([st, i]) => {
            const lv = ATTEND_LEVEL[st.level];
            return `<tr class="${lv.row}">
                <td class="p-2 border border-slate-200"><button type="button" onclick="openStudentCard('${esc(st.student_id)}')" class="font-semibold text-ukn-800 hover:underline text-left">${esc(st.full_name)}</button><div class="text-xs text-slate-500">${esc(st.student_id)}</div></td>
                <td class="p-2 border border-slate-200"><span class="inline-block text-sm font-bold rounded px-2 py-0.5 whitespace-nowrap ${lv.badge}">${lv.text}</span></td>
                <td class="p-2 border border-slate-200 text-center font-bold ${st.totals['曠課'] ? 'text-rose-700' : 'text-slate-400'}">${st.totals['曠課']}${st.recent_absent ? `<div class="text-xs font-normal text-rose-700 whitespace-nowrap">近 7 天 ${st.recent_absent}</div>` : ''}</td>
                <td class="p-2 border border-slate-200 text-center ${st.totals['遲到'] ? 'text-slate-800' : 'text-slate-400'}">${st.totals['遲到']}</td>
                <td class="p-2 border border-slate-200 text-center ${st.totals['病假'] ? 'text-slate-800' : 'text-slate-400'}">${st.totals['病假']}</td>
                <td class="p-2 border border-slate-200 text-xs"><button type="button" onclick="openStudentCard('${esc(st.student_id)}')" class="text-ukn-800 hover:underline">待審 ${st.leaves?.pending || 0} · 核准 ${st.leaves?.approved || 0} · 退回 ${st.leaves?.rejected || 0}<span class="block text-slate-500">查看假單與節次</span></button></td>
                <td class="p-2 border border-slate-200">${st.risk_courses.length ? st.risk_courses.map(c => `<div>${c.estimated ? '<span class="text-xs text-amber-800">估算 · </span>' : ''}${c.manual_review ? '<span class="text-xs text-amber-800">特殊假別待核對 · </span>' : ''}<span class="font-semibold">${esc(c.course_name)}</span>：缺曠 ${c.counted_hours ?? c.absent_hours} / ${c.exam_ban_threshold_hours} 小時${c.level === 'banned' ? ' <span class="text-rose-700 font-bold">達扣考門檻（待確認）</span>' : `，再 ${c.remaining_hours} 小時扣考`}</div>`).join('') : '<span class="text-slate-400">—</span>'}</td>
                <td class="p-2 border border-slate-200 text-slate-600 whitespace-nowrap">${st.last_date ? mmdd(st.last_date) : '—'}</td>
                <td class="p-2 border border-slate-200 text-right whitespace-nowrap">${st.level !== 'ok' || st.totals['曠課'] ? `<button type="button" onclick="remindAttendance(${i})" class="text-sm font-bold border border-ukn-300 text-ukn-800 hover:bg-ukn-50 rounded px-2.5 py-1">📣 提醒</button>` : ''}
                    <button type="button" onclick="counselFromAttendance(${i})" class="text-sm font-bold border border-slate-300 text-slate-700 hover:bg-slate-50 rounded px-2.5 py-1 ml-1">📝 新增關懷紀錄</button></td>
            </tr>`;
        }).join('')}</tbody></table></div>` : '<div class="text-sm text-slate-500 rounded border border-dashed border-slate-300 p-6 text-center">沒有符合的學生</div>');
}

// 用「班級通知」只發給這位學生；達扣考門檻（待確認）發緊急，其餘發重要
async function remindAttendance(index) {
    const st = classAttendData.students[index];
    const courses = st.risk_courses.map(c => c.level === 'banned'
        ? `「${c.course_name}」缺曠課 ${c.counted_hours ?? c.absent_hours} 小時，達到扣考門檻，須由任課教師確認`
        : `「${c.course_name}」缺曠課 ${c.counted_hours ?? c.absent_hours} 小時，距門檻 ${c.remaining_hours} 小時，請核對`);
    const content = `${st.full_name} 同學您好：\n${courses.length ? courses.join('；\n') + '。' : `本學期已曠課 ${st.totals['曠課']} 次。`}\n此為缺曠課預警；未提供實際時數的紀錄屬估算，特殊假別及正式扣考須另行確認。\n請注意出席；如果是請假，記得盡快補辦假單。有困難可以來找導師談。`;
    if (!confirm(`要用「班級通知」提醒 ${st.full_name} 嗎？\n\n${content}`)) return;
    try {
        const r = await api('/api/campus/notices', { json: {
            class_name: classAttendData.class_name, recipients: [st.student_id], title: '出缺勤提醒',
            content, priority: st.level === 'banned' ? '緊急' : '重要', due_date: '' } });
        toast(`已提醒 ${st.full_name}`);
        return r;
    } catch (e) { toast(e.message, 'error'); }
}

// =====================================================================
// 導生關懷紀錄 (T14)：班導記錄關懷與後續追蹤；教職員 / 管理員可切換班級
//   GET/POST /api/campus/counseling、PUT/DELETE /api/campus/counseling/<id>、匯出 /api/campus/counseling/export.csv
// =====================================================================

const counselState = { className: '', student: '', editing: null, presetTopic: '', data: null };
const TOPIC_TONE = { '學業': 'bg-sky-100 text-sky-800', '出缺勤': 'bg-amber-100 text-amber-900', '生活': 'bg-emerald-100 text-emerald-800',
    '生涯': 'bg-violet-100 text-violet-800', '家庭': 'bg-orange-100 text-orange-800', '身心': 'bg-rose-100 text-rose-800', '其他': 'bg-slate-100 text-slate-700' };

// 從「班級出缺勤」按「新增關懷紀錄」：直接帶入學生，主題預設出缺勤
function counselFromAttendance(index) {
    const st = classAttendData.students[index];
    Object.assign(counselState, { className: classAttendData.class_name, student: st.student_id, editing: null, presetTopic: '出缺勤' });
    switchTab('tab-counseling');
    loadCounseling(classAttendData.class_name);
}

async function loadCounseling(className) {
    if (className !== undefined) counselState.className = className;
    const body = document.getElementById('counselBody');
    body.innerHTML = '<div class="text-sm text-slate-500">讀取中…</div>';
    try {
        const q = counselState.className ? `?class_name=${encodeURIComponent(counselState.className)}` : '';
        const d = await api('/api/campus/counseling' + q);
        counselState.data = d;
        if (counselState.focusRecord) {
            const record = d.data.find(r => r.id === counselState.focusRecord);
            if (record) { counselState.student = record.student_id; counselState.editing = record.can_edit ? record.id : null; }
            delete counselState.focusRecord;
        }
        counselState.className = d.class_name;
        document.getElementById('counselTitle').textContent = `導生關懷紀錄：${d.class_name}`;
        const picker = document.getElementById('counselPicker');
        picker.classList.toggle('hidden', d.classes.length <= 1);
        picker.innerHTML = d.classes.map(c => `<option ${c === d.class_name ? 'selected' : ''}>${esc(c)}</option>`).join('');
        document.getElementById('counselExport').href = `/api/campus/counseling/export.csv?class_name=${encodeURIComponent(d.class_name)}`;
        renderCounseling();
    } catch (e) { body.innerHTML = `<div class="text-sm text-rose-700">${esc(e.message)}</div>`; }
}

function renderCounseling() {
    const d = counselState.data, s = d.summary;
    const records = d.data.filter(r => (!counselState.student || r.student_id === counselState.student)
        && (!counselState.filter || (counselState.filter === 'pending' ? r.follow_up && !r.follow_up_done : r.follow_up && !r.follow_up_done && r.follow_up_date && r.follow_up_date <= taipeiToday())));
    const tile = (label, value, tone) => `<div class="rounded border ${tone} p-4"><div class="text-xs font-semibold">${label}</div><div class="text-2xl font-bold mt-1">${value}</div></div>`;
    const studentBtn = st => {
        const on = st.student_id === counselState.student;
        return `<button type="button" onclick="counselState.student = '${esc(st.student_id)}'; counselState.editing = null; renderCounseling()"
            class="w-full text-left rounded border px-3 py-2 text-sm ${on ? 'border-ukn-700 bg-ukn-50' : 'border-slate-200 hover:border-ukn-300'}">
            <div class="flex items-center justify-between gap-2"><span class="font-semibold text-slate-900">${esc(st.full_name)}</span>
                ${st.pending ? `<span class="text-[11px] font-bold rounded px-1.5 py-0.5 bg-amber-500 text-white">待追蹤 ${st.pending}</span>` : ''}</div>
            <div class="text-xs ${st.count ? 'text-slate-500' : 'text-amber-800'}">${st.count ? `談過 ${st.count} 次 · 最近 ${mmdd(st.last_date)}` : '這學期還沒談過'}</div></button>`;
    };
    document.getElementById('counselBody').innerHTML = `
        <div class="grid grid-cols-1 sm:grid-cols-3 gap-3">
            ${tile('已關懷學生', `${s.cared} / ${s.student_count} 位`, s.cared < s.student_count ? 'border-amber-300 bg-amber-50 text-amber-900' : 'border-emerald-300 bg-emerald-50 text-emerald-800')}
            ${tile('本學期關懷', `${s.record_count} 次`, 'border-slate-200 text-slate-700')}
            ${tile('待追蹤', `${s.pending} 件`, s.pending ? 'border-rose-300 bg-rose-50 text-rose-800' : 'border-slate-200 text-slate-700')}
        </div>
        <div class="grid grid-cols-1 lg:grid-cols-3 gap-6">
            <div class="space-y-2">
                <h3 class="font-bold text-slate-900 text-sm">學生</h3>
                <button type="button" onclick="counselState.student = ''; counselState.editing = null; renderCounseling()" class="w-full text-left rounded border px-3 py-2 text-sm ${counselState.student ? 'border-slate-200 hover:border-ukn-300' : 'border-ukn-700 bg-ukn-50 font-semibold'}">全班</button>
                ${d.students.map(studentBtn).join('') || '<div class="text-sm text-slate-500">這個班級沒有學生資料。</div>'}
            </div>
            <div class="lg:col-span-2 space-y-4">
                <label class="text-sm">追蹤篩選 <select onchange="counselState.filter=this.value; renderCounseling()" class="border rounded px-3 py-2">
                ${[['', '全部紀錄'], ['pending', '待追蹤'], ['due', '今日到期與逾期']].map(([v, t]) => `<option value="${v}" ${counselState.filter === v ? 'selected' : ''}>${t}</option>`).join('')}</select></label>
                ${counselFormHtml()}
                <div class="space-y-2">
                    <h3 class="font-bold text-slate-900">${counselState.student ? `${esc((d.students.find(x => x.student_id === counselState.student) || {}).full_name || '')} 的紀錄` : '全班紀錄'}</h3>
                    ${records.length ? records.map(counselCardHtml).join('') : '<div class="text-sm text-slate-500">還沒有紀錄。</div>'}
                </div>
            </div>
        </div>`;
}

function counselFormHtml() {
    const d = counselState.data;
    const r = counselState.editing ? d.data.find(x => x.id === counselState.editing) : null;
    const sid = r ? r.student_id : counselState.student;
    const topic = r ? r.topic : (counselState.presetTopic || '學業');
    const method = r ? r.method : '面談';
    const today = new Date(Date.now() - new Date().getTimezoneOffset() * 60000).toISOString().slice(0, 10);
    return `
        <form onsubmit="saveCounseling(event)" class="rounded border ${r ? 'border-ukn-700' : 'border-slate-200'} bg-slate-50 p-4 space-y-3 text-sm">
            <div class="font-bold text-slate-900">${r ? '修改紀錄' : '新增關懷紀錄'}</div>
            <div class="grid grid-cols-1 sm:grid-cols-3 gap-2">
                <select name="student_id" required ${r ? 'disabled' : ''} class="border border-slate-300 rounded px-3 py-2 bg-white">
                    <option value="">選擇學生</option>${d.students.map(st => `<option value="${esc(st.student_id)}" ${st.student_id === sid ? 'selected' : ''}>${esc(st.full_name)}</option>`).join('')}</select>
                <input type="date" name="talk_date" value="${r ? r.talk_date : today}" class="border border-slate-300 rounded px-3 py-2">
                <select name="topic" class="border border-slate-300 rounded px-3 py-2 bg-white">${d.topics.map(t => `<option ${t === topic ? 'selected' : ''}>${t}</option>`).join('')}</select>
            </div>
            <div class="flex flex-wrap items-center gap-3"><span class="text-xs font-semibold text-slate-600">方式</span>
                ${d.methods.map(m => `<label class="flex items-center gap-1"><input type="radio" name="method" value="${m}" ${m === method ? 'checked' : ''}> ${m}</label>`).join('')}</div>
            <textarea name="content" required rows="3" maxlength="2000" placeholder="談了什麼、學生的狀況、給了什麼建議" class="w-full border border-slate-300 rounded px-3 py-2">${r ? esc(r.content) : ''}</textarea>
            <div class="flex flex-wrap items-center gap-2">
                <label class="flex items-center gap-1.5 font-semibold text-slate-700"><input type="checkbox" name="follow_up" ${r && r.follow_up ? 'checked' : ''}> 需要追蹤</label>
                <input name="follow_up_note" maxlength="200" value="${r ? esc(r.follow_up_note || '') : ''}" placeholder="要追蹤什麼，例如：下週確認有沒有補請假" class="flex-1 min-w-[12rem] border border-slate-300 rounded px-3 py-1.5">
            </div>
            <div class="grid sm:grid-cols-2 gap-2">
                <label>追蹤日期 <input type="date" name="follow_up_date" onchange="if(this.value) this.form.follow_up.checked=true" value="${esc(r?.follow_up_date || '')}" class="border rounded px-3 py-2 w-full"></label>
                <label>處理階段 <select name="tracking_status" onchange="if(this.value!=='待聯繫') this.form.follow_up.checked=true" class="border rounded px-3 py-2 w-full">${['待聯繫', '已聯繫', '追蹤中', '已結案'].map(v => `<option ${r?.tracking_status === v ? 'selected' : ''}>${v}</option>`).join('')}</select></label>
            </div>
            <label class="block">處理結果<textarea name="tracking_result" maxlength="1000" rows="2" class="w-full border rounded px-3 py-2" placeholder="已採取的協助與後續結果">${esc(r?.tracking_result || '')}</textarea></label>
            <div class="flex justify-end gap-2">
                ${r ? '<button type="button" onclick="counselState.editing = null; renderCounseling()" class="border border-slate-300 rounded px-4 py-2">取消</button>' : ''}
                <button class="bg-ukn-800 hover:bg-ukn-900 text-white font-bold rounded px-5 py-2">${r ? '儲存修改' : '儲存紀錄'}</button>
            </div>
        </form>`;
}

function counselCardHtml(r) {
    const follow = r.follow_up
        ? (r.follow_up_done ? `<span class="text-xs text-emerald-700 font-semibold">✓ 已追蹤：${esc(r.follow_up_note || '')}</span>`
            : `<span class="text-xs font-bold text-rose-700">待追蹤：${esc(r.follow_up_note || '（未填）')}</span>
               ${r.can_edit ? `<button type="button" onclick="counselDone(${r.id})" class="text-xs border border-emerald-300 text-emerald-800 hover:bg-emerald-50 rounded px-2 py-0.5 ml-1">標記完成</button>` : ''}`)
        : '';
    return `<div class="rounded border ${r.follow_up && !r.follow_up_done ? 'border-l-4 border-l-rose-500 border-slate-200' : 'border-slate-200'} px-4 py-3 space-y-1">
        <div class="flex flex-wrap items-center gap-2 text-xs">
            <span class="font-bold text-slate-900 text-sm">${esc(r.full_name)}</span>
            <span class="text-slate-500">${esc(r.talk_date)} · ${esc(r.method)}</span>
            <span class="font-bold rounded px-1.5 py-0.5 ${TOPIC_TONE[r.topic] || TOPIC_TONE['其他']}">${esc(r.topic)}</span>
            <span class="text-slate-400 ml-auto">${esc(r.counselor_name)}</span>
        </div>
        <p class="text-sm text-slate-700 whitespace-pre-line">${esc(r.content)}</p>
        <div class="flex flex-wrap items-center justify-between gap-2">
            <div>${follow}${r.follow_up ? `<div class="text-xs mt-1 ${!r.follow_up_done && r.follow_up_date && r.follow_up_date < taipeiToday() ? 'text-rose-700' : 'text-slate-600'}">${esc(r.tracking_status)} · ${r.follow_up_date ? '追蹤日期 ' + esc(r.follow_up_date) : '尚未設定日期'}</div>` : ''}
            ${r.tracking_result ? `<p class="text-sm whitespace-pre-line">處理結果：${esc(r.tracking_result)}</p>` : ''}</div>
            ${r.can_edit ? `<div class="text-xs"><button type="button" onclick="counselState.editing = ${r.id}; renderCounseling(); document.getElementById('counselBody').scrollIntoView({ behavior: 'smooth' })" class="text-ukn-700 hover:underline">修改</button>
                <button type="button" onclick="deleteCounseling(${r.id})" class="text-slate-500 hover:text-rose-700 ml-2">刪除</button></div>` : ''}
        </div>
    </div>`;
}

async function saveCounseling(event) {
    event.preventDefault();
    const fd = new FormData(event.target);
    const body = { talk_date: fd.get('talk_date'), method: fd.get('method'), topic: fd.get('topic'), content: fd.get('content'),
        follow_up: fd.get('follow_up') === 'on', follow_up_note: fd.get('follow_up_note'), follow_up_date: fd.get('follow_up_date'), tracking_status: fd.get('tracking_status'), tracking_result: fd.get('tracking_result') };
    try {
        let r;
        if (counselState.editing) {
            r = await api(`/api/campus/counseling/${counselState.editing}`, { method: 'PUT', json: body });
        } else {
            r = await api('/api/campus/counseling', { json: { ...body, student_id: fd.get('student_id') } });
            counselState.student = fd.get('student_id');
        }
        toast(r.message);
        Object.assign(counselState, { editing: null, presetTopic: '' });
        loadCounseling(); loadStaffHome(); pollStaffAlerts();
    } catch (e) { toast(e.message, 'error'); }
}

async function counselDone(id) {
    try { await api(`/api/campus/counseling/${id}`, { method: 'PUT', json: { follow_up_done: true } }); toast('已標記追蹤完成'); loadCounseling(); loadStaffHome(); pollStaffAlerts(); }
    catch (e) { toast(e.message, 'error'); }
}

async function deleteCounseling(id) {
    if (!confirm('確定刪除這筆紀錄？刪除後無法復原。')) return;
    try { await api(`/api/campus/counseling/${id}`, { method: 'DELETE' }); toast('已刪除'); loadCounseling(); loadStaffHome(); pollStaffAlerts(); }
    catch (e) { toast(e.message, 'error'); }
}

// =====================================================================
// T16 我的導師班 (總覽)：GET /api/teacher/class-overview
// =====================================================================

const STUDY_TONE = { '需優先關心': 'bg-rose-600 text-white', '要注意': 'bg-amber-500 text-white', '有科目沒過': 'bg-sky-100 text-sky-800',
    '正常': 'bg-emerald-100 text-emerald-800', '沒有開放查看': 'bg-slate-100 text-slate-500' };
let classOverviewData = null;
let overviewFilter = '';
let overviewSearch = '';

async function loadClassOverview(className) {
    const registrations = document.getElementById('classRegistrations');
    if (registrations) {
        registrations.classList.toggle('hidden',currentUser.role !== '老師');
        if (currentUser.role === '老師') showClassRegistrations(registrations);
        else registrations.replaceChildren();
    }
    loadClassPlanStatus(className);
    const body = document.getElementById('classOverviewBody');
    body.innerHTML = '<div class="text-sm text-slate-500">讀取中…</div>';
    try {
        const d = await api('/api/teacher/class-overview' + (className ? `?class_name=${encodeURIComponent(className)}` : ''));
        classOverviewData = d;
        overviewSearch = '';
        document.getElementById('classOverviewSearch').value = '';
        document.getElementById('classOverviewTitle').textContent = `${currentUser.role === '老師' ? '我的導師班' : '班級總覽'}：${d.class_name}`;
        const picker = document.getElementById('classOverviewPicker');
        picker.classList.toggle('hidden', d.classes.length <= 1);
        picker.innerHTML = d.classes.map(c => `<option ${c === d.class_name ? 'selected' : ''}>${esc(c)}</option>`).join('');
        renderClassOverview();
    } catch (e) { body.innerHTML = `<div class="text-sm text-rose-700">${esc(e.message)}</div>`; }
}

const OVERVIEW_FILTERS = {
    '': () => true,
    attend: x => x.attendance.level !== 'ok',
    study: x => ['warning', 'critical'].includes(x.study.level),
    talk: x => !x.counseling.count,
    pending: x => x.counseling.pending > 0,
};

function renderClassOverview() {
    const d = classOverviewData, s = d.summary;
    const tile = (key, label, value, sub, tone) => `<button type="button" onclick="overviewFilter = overviewFilter === '${key}' ? '' : '${key}'; renderClassOverview()"
        class="text-left rounded border p-4 ${tone} ${overviewFilter === key ? 'ring-2 ring-ukn-700 ring-offset-1' : 'hover:shadow'}">
        <div class="text-sm font-semibold">${label}</div><div class="text-2xl font-bold mt-1">${value}</div><div class="text-xs mt-0.5 opacity-80">${sub}</div></button>`;
    const query = overviewSearch.trim().toLocaleLowerCase();
    const rows = d.students.filter(x => OVERVIEW_FILTERS[overviewFilter](x)
        && (!query || `${x.full_name} ${x.student_id}`.toLocaleLowerCase().includes(query)));
    const attendBadge = a => a.level === 'ok'
        ? `<span class="text-slate-500">${a.absent ? `曠課 ${a.absent}` : '正常'}</span>`
        : `<span class="inline-block text-sm font-bold rounded px-2 py-0.5 ${ATTEND_LEVEL[a.level].badge}">${ATTEND_LEVEL[a.level].text}</span>`;
    document.getElementById('classOverviewBody').innerHTML = `
        <div class="grid grid-cols-2 lg:grid-cols-4 gap-3">
            ${tile('attend', '出缺勤要注意', `${s.banned + s.attendance_warning} 人`, `達扣考門檻（待確認） ${s.banned} · 快扣考 ${s.attendance_warning}`, s.banned ? 'border-rose-300 bg-rose-50 text-rose-800' : 'border-slate-200 text-slate-700')}
            ${tile('study', '學業預警', `${s.study_warning} 人`, s.restricted ? `${s.restricted} 位學生沒有開放導師查看` : '不及格學分超過一半的學生', s.study_warning ? 'border-amber-300 bg-amber-50 text-amber-900' : 'border-slate-200 text-slate-700')}
            ${tile('talk', '這學期還沒談過', `${s.not_talked} 人`, `全班 ${s.student_count} 人`, 'border-slate-200 text-slate-700')}
            ${tile('pending', '待追蹤', `${s.pending} 件`, '關懷後要追蹤的事', s.pending ? 'border-rose-300 bg-rose-50 text-rose-800' : 'border-slate-200 text-slate-700')}
        </div>
        <div class="text-sm text-slate-500">顯示 ${rows.length} / ${d.students.length} 位學生${overviewFilter ? '（再點一次上方格子取消篩選）' : ''}</div>
        ${rows.length ? `<div class="overflow-x-auto"><table class="w-full min-w-[680px] border-collapse text-left text-sm">
            <thead><tr class="bg-slate-50 text-slate-600">
                <th class="p-2 border border-slate-200">學生</th><th class="p-2 border border-slate-200 whitespace-nowrap">出缺勤</th>
                <th class="p-2 border border-slate-200 whitespace-nowrap">學業</th><th class="p-2 border border-slate-200 whitespace-nowrap">導生關懷</th><th class="p-2 border border-slate-200"></th></tr></thead>
            <tbody>${rows.map(x => `<tr>
                <td class="p-2 border border-slate-200"><button type="button" onclick="openStudentCard('${esc(x.student_id)}')" class="font-semibold text-ukn-800 hover:underline">${esc(x.full_name)}</button>
                    <div class="text-xs text-slate-500">${esc(x.student_id)}</div></td>
                <td class="p-2 border border-slate-200">${attendBadge(x.attendance)}${x.attendance.risk_courses.length ? `<div class="text-xs text-slate-500 mt-0.5">${x.attendance.risk_courses.map(esc).join('、')}</div>` : ''}</td>
                <td class="p-2 border border-slate-200"><span class="inline-block text-sm font-bold rounded px-2 py-0.5 ${STUDY_TONE[x.study.risk] || STUDY_TONE['正常']}">${esc(x.study.risk)}</span></td>
                <td class="p-2 border border-slate-200">${x.counseling.count ? `談過 ${x.counseling.count} 次 · ${mmdd(x.counseling.last_date)}` : '<span class="text-amber-800">還沒談過</span>'}
                    ${x.counseling.pending ? `<div class="text-xs font-bold text-rose-700">待追蹤 ${x.counseling.pending}</div>` : ''}</td>
                <td class="p-2 border border-slate-200 text-right whitespace-nowrap">
                    <button type="button" onclick="openStudentCard('${esc(x.student_id)}')" class="text-sm font-bold border border-ukn-300 text-ukn-800 hover:bg-ukn-50 rounded px-2.5 py-1">查看</button>
                    <button type="button" onclick="openStudentCourseAdvisor('${esc(x.student_id)}')" class="text-sm font-bold border border-amber-300 text-amber-900 hover:bg-amber-50 rounded px-2.5 py-1 ml-1">🧮 選課輔導</button>
                    <button type="button" onclick="counselFor('${esc(x.student_id)}', '${x.attendance.level !== 'ok' ? '出缺勤' : ['warning', 'critical'].includes(x.study.level) ? '學業' : ''}')" class="text-sm font-bold border border-slate-300 text-slate-700 hover:bg-slate-50 rounded px-2.5 py-1 ml-1">📝 新增關懷紀錄</button></td>
            </tr>`).join('')}</tbody></table></div>` : '<div class="text-sm text-slate-500 rounded border border-dashed border-slate-300 p-6 text-center">沒有符合的學生</div>'}`;
}

// 設定幹部與小老師 (T19)：GET / POST /api/campus/records/cadres、DELETE /api/campus/records/<id>
//   班級幹部每個職位一人 (換人自動取代)；小老師一科一位
async function openCadreEditor() {
    const className = classOverviewData?.class_name || '';
    openModal('設定幹部與小老師', '<div class="text-sm text-slate-500">讀取中…</div>', true);
    let d;
    try { d = await api('/api/campus/records/cadres' + (className ? `?class_name=${encodeURIComponent(className)}` : '')); }
    catch (e) { document.getElementById('uiModalBody').innerHTML = `<div class="text-sm text-rose-700">${esc(e.message)}</div>`; return; }
    document.getElementById('uiModalTitle').textContent = `設定幹部與小老師：${d.class_name}（${d.semester} 學期）`;
    const options = (selected) => `<option value="">（還沒選）</option>` + d.students.map(s =>
        `<option value="${esc(s.student_id)}" ${s.student_id === selected ? 'selected' : ''}>${esc(s.full_name)}（${esc(s.student_id)}）</option>`).join('');
    const holder = item => d.cadres.find(c => c.item === item);
    const tutors = d.cadres.filter(c => c.item === '課程小老師');
    const select = 'border border-slate-300 rounded px-2 py-1.5 text-sm bg-white w-full';
    document.getElementById('uiModalBody').innerHTML = `<div class="space-y-6">
        <section class="space-y-2">
            <h3 class="font-bold text-slate-900">班級幹部</h3>
            <p class="text-xs text-slate-500">選了就會自動存起來；換人時原本的人會自動卸任。</p>
            <div class="grid sm:grid-cols-2 gap-2">${d.positions.map(p => {
                const h = holder(p);
                return `<label class="flex items-center gap-2 rounded border border-slate-200 px-3 py-2">
                    <span class="w-20 shrink-0 text-sm font-semibold">${esc(p)}</span>
                    <select onchange="saveCadre(this.value, '${esc(p)}', '', ${h ? h.id : 'null'})" class="${select}">${options(h?.student_id)}</select></label>`;
            }).join('')}</div>
        </section>
        <section class="space-y-2">
            <h3 class="font-bold text-slate-900">課程小老師</h3>
            ${tutors.length ? `<div class="space-y-1.5">${tutors.map(t => `<div class="flex items-center gap-2 rounded border border-slate-200 px-3 py-2 text-sm">
                <span class="font-semibold">${esc(t.reason)}</span><span class="text-slate-600">${esc(t.full_name)}</span>
                <button type="button" onclick="removeCadre(${t.id})" class="ml-auto text-xs border border-slate-300 hover:bg-slate-50 rounded px-2 py-1">取消</button></div>`).join('')}</div>`
                : '<div class="text-sm text-slate-500">還沒有設定小老師</div>'}
            <form onsubmit="event.preventDefault(); saveCadre(this.student.value, '課程小老師', this.course.value.trim(), null)" class="grid sm:grid-cols-[1fr_1fr_auto] gap-2">
                <input name="course" required maxlength="50" placeholder="科目，例如：資料結構" class="border border-slate-300 rounded px-2 py-1.5 text-sm">
                <select name="student" required class="${select}">${options('')}</select>
                <button class="bg-ukn-800 hover:bg-ukn-900 text-white font-bold rounded px-4 py-1.5 text-sm">新增小老師</button>
            </form>
        </section></div>`;
}

async function saveCadre(studentId, item, course, currentId) {
    try {
        if (!studentId) {
            if (currentId) { await api(`/api/campus/records/${currentId}`, { method: 'DELETE' }); toast(`已取消${item}`); }
        } else {
            toast((await api('/api/campus/records/cadres', { method: 'POST', json: { student_id: studentId, item, reason: course } })).message);
        }
    } catch (e) { toast(e.message, 'error'); }
    openCadreEditor();
}

async function removeCadre(id) {
    try { await api(`/api/campus/records/${id}`, { method: 'DELETE' }); toast('已取消'); }
    catch (e) { toast(e.message, 'error'); }
    openCadreEditor();
}

// 從總覽或學生卡片新增關懷紀錄：跳到關懷紀錄並帶入學生
function counselFor(studentId, topic) {
    Object.assign(counselState, { className: (profileStudent.id === studentId && profileStudent.className) || classOverviewData?.class_name || counselState.className, student: studentId, editing: null, presetTopic: topic || '' });
    closeModal();
    switchTab('tab-counseling');
    loadCounseling(counselState.className);
}

// 學生個人總覽 (T17)：GET /api/teacher/student-profile
//   一頁看完：基本資料、出缺勤、學業預警、畢業門檻、請假、證照與競賽、獎懲與幹部、關懷紀錄；找學生談話前打開這一頁就好
const LEAVE_TONE = { '待審核': 'bg-amber-100 text-amber-900', '已核准': 'bg-emerald-100 text-emerald-800', '已退回': 'bg-rose-100 text-rose-800' };
const CERT_BADGE = { '待審核': 'bg-amber-100 text-amber-900', '已通過': 'bg-emerald-100 text-emerald-800', '已退回': 'bg-rose-100 text-rose-800' };
let profileStudent = { id: '', className: '' };

async function openStudentCard(studentId) {
    const known = classOverviewData?.students.find(s => s.student_id === studentId)
        || classAttendData?.students.find(s => s.student_id === studentId);
    openModal(known ? `${known.full_name}（${studentId}）` : studentId, '<div class="text-sm text-slate-500">讀取中…</div>', true);
    let d, cp = null;
    try {
        [d, cp] = await Promise.all([
            api(`/api/teacher/student-profile?student_id=${encodeURIComponent(studentId)}`),
            api(`/api/campus/course-plan/student/${encodeURIComponent(studentId)}`).catch(() => null),
        ]);
    }
    catch (e) { document.getElementById('uiModalBody').innerHTML = `<div class="text-sm text-rose-700">${esc(e.message)}</div>`; return; }
    const st = d.student, a = d.attendance, w = d.study, g = d.graduation, lv = d.leaves, ce = d.certificates, c = d.counseling, rec = d.records;
    profileStudent = { id: st.student_id, className: st.class_name };
    document.getElementById('uiModalTitle').textContent = `${st.full_name}（${st.student_id}）`;

    const box = 'rounded border border-slate-200 p-3';
    const section = (title, html, extra = '') => `<section class="space-y-2"><div class="flex items-center justify-between gap-2"><h3 class="font-bold text-slate-900">${title}</h3>${extra}</div>${html}</section>`;
    const empty = text => `<div class="text-sm text-slate-500">${text}</div>`;
    const chip = (label, value, tone) => `<div class="rounded border p-3 ${tone}"><div class="text-xs font-semibold opacity-80">${label}</div><div class="text-lg font-bold mt-0.5">${value}</div></div>`;
    const plain = 'border-slate-200 text-slate-700', warnTone = 'border-amber-300 bg-amber-50 text-amber-900', badTone = 'border-rose-300 bg-rose-50 text-rose-800';

    // 最上面：一眼看出要關心什麼
    const chips = `<div class="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-6 gap-2">
        ${chip('出缺勤', ATTEND_LEVEL[a.level].text, a.level === 'banned' ? badTone : a.level === 'warning' ? warnTone : plain)}
        ${chip('學業', esc(w.risk_level), w.warning_level === 'critical' ? badTone : w.warning_level === 'warning' ? warnTone : plain)}
        ${chip('畢業學分', g ? `${g.credits_earned} / ${g.credits_threshold}` : '—', plain)}
        ${chip('證照', g ? `${g.certs_owned} / ${g.certs_required} 張` : `${ce.approved} 張`, g && g.certs_owned < g.certs_required ? warnTone : plain)}
        ${chip('待審假單', `${lv.pending} 張`, lv.pending ? warnTone : plain)}
        ${chip('關懷', c.count ? `${c.count} 次` : '還沒談過', c.pending ? badTone : c.count ? plain : warnTone)}
    </div>`;

    const basic = `<div class="text-sm text-slate-600 flex flex-wrap gap-x-4 gap-y-1">
        <span>${esc(st.class_name)}</span><span>${esc(st.dept_name)}</span>${st.admission_year ? `<span>${esc(st.admission_year)} 學年度入學</span>` : ''}
        ${st.parent_phone ? `<span>家長電話：<a href="tel:${esc(st.parent_phone)}" class="text-ukn-800 font-semibold hover:underline">${esc(st.parent_phone)}</a></span>` : ''}</div>`;

    const attendHtml = `<div class="flex flex-wrap gap-2 text-sm">
            <span>曠課 ${a.totals['曠課']}</span><span>遲到 ${a.totals['遲到']}</span><span>病假 ${a.totals['病假']}</span>
            ${a.recent_absent ? `<span class="text-rose-700 font-semibold">近 7 天曠課 ${a.recent_absent}</span>` : ''}</div>
        ${a.risk_courses.map(x => `<div class="text-sm"><span class="font-semibold">${esc(x.course_name)}</span>：曠 ${x.absent_hours} / ${x.exam_ban_threshold_hours} 小時${x.level === 'banned' ? ' <span class="text-rose-700 font-bold">達扣考門檻（待確認）</span>' : `，再 ${x.remaining_hours} 小時扣考`}</div>`).join('')}
        ${a.recent_records.length ? `<details class="text-sm"><summary class="cursor-pointer text-slate-500">最近 ${a.recent_records.length} 筆紀錄</summary>
            <div class="mt-1 space-y-0.5">${a.recent_records.map(r => `<div>${mmdd(r.date)}　${esc(r.course_name)}　<span class="${r.type === '曠課' ? 'text-rose-700 font-semibold' : 'text-slate-600'}">${esc(r.type)}</span></div>`).join('')}</div></details>` : ''}`;

    const studyHtml = w.warning_level === 'restricted'
        ? empty('學生沒有授權導師查看學業預警。')
        : `<div class="text-sm">${w.semester ? `${esc(w.semester)} 學期不及格 ${w.failed_credits} / ${w.current_credits} 學分` : '沒有成績資料'}
            ${w.warning_level !== 'normal' && w.advisor_session ? `<span class="ml-1 text-amber-800 font-semibold">（${esc(w.advisor_session)}）</span>` : ''}</div>
          ${(w.warning_details || []).map(t => `<div class="text-sm text-slate-700">• ${esc(t)}</div>`).join('')}`;

    const gradHtml = g ? `<div class="space-y-1.5">
            <div class="flex items-center gap-2 text-sm"><div class="flex-1 h-2 rounded bg-slate-100 overflow-hidden"><div class="h-full ${g.overall_meets ? 'bg-emerald-500' : 'bg-ukn-700'}" style="width:${g.progress_percent}%"></div></div>
                <span class="whitespace-nowrap">${g.progress_percent}%，還差 ${g.credits_remaining} 學分</span></div>
            ${g.breakdown.map(b => `<div class="text-sm ${b.is_met ? 'text-slate-600' : 'text-slate-900'}">${esc(b.category)}：${b.earned} / ${b.required}${b.is_met ? ' ✓' : `（差 ${b.remaining}）`}</div>`).join('')}
            <div class="text-sm font-semibold ${g.overall_meets ? 'text-emerald-700' : 'text-amber-800'}">${g.overall_meets ? '已達畢業門檻' : '尚未達畢業門檻'}</div></div>` : empty('沒有學分資料');

    const leaveHtml = lv.data.length ? lv.data.map(r => `<div class="${box} text-sm">
            <div class="flex flex-wrap items-center gap-2"><span class="text-xs font-bold rounded px-2 py-0.5 ${LEAVE_TONE[r.status] || ''}">${esc(r.status)}</span>
                <span class="font-semibold">${esc(r.leave_type)}</span><span class="text-slate-600">${mmdd(r.start_date)}${r.end_date && r.end_date !== r.start_date ? `～${mmdd(r.end_date)}` : ''}${r.periods ? ` 第 ${esc(r.periods)} 節` : ''}</span></div>
            <div class="text-slate-700 mt-1">${esc(r.reason)}</div>${r.is_backfill ? `<div class="text-xs text-amber-800 mt-0.5">事後補請${r.backfill_reason ? `：${esc(r.backfill_reason)}` : ''}</div>` : ''}${r.review_note ? `<div class="text-xs text-slate-500 mt-0.5">審核備註：${esc(r.review_note)}</div>` : ''}</div>`).join('')
        : empty('沒有請假紀錄');

    const certHtml = ce.data.length ? ce.data.map(i => `<div class="${box} text-sm flex flex-wrap items-center gap-2">
            <span class="text-xs font-bold rounded px-2 py-0.5 ${CERT_BADGE[i.status] || ''}">${esc(i.status)}</span>
            <span class="text-xs text-slate-500">${esc(i.kind)}</span><span class="font-semibold">${esc(i.name)}</span>
            ${i.award ? `<span class="text-amber-800">${esc(i.award)}</span>` : ''}
            <span class="text-slate-500">${esc(i.issuer)}${i.issue_date ? `　${esc(i.issue_date)}` : ''}</span>
            ${i.files.map(f => `<a href="${esc(f.url)}" target="_blank" rel="noopener" class="text-ukn-800 hover:underline text-xs">📎 ${esc(f.name || '附件')}</a>`).join('')}</div>`).join('')
        : empty('還沒有上傳證照、競賽或作品');

    const talkHtml = c.data.length ? c.data.map(r => `<div class="${box} text-sm">
            <div class="text-xs text-slate-500">${esc(r.talk_date)} · ${esc(r.method)} · ${esc(r.topic)}${r.follow_up && !r.follow_up_done ? ' · <span class="text-rose-700 font-bold">待追蹤</span>' : ''}</div>
            <div class="text-slate-700 whitespace-pre-line">${esc(r.content)}</div></div>`).join('')
        : '<div class="text-sm text-amber-800">這學期還沒談過</div>';

    const coursePlanHtml = cp && cp.limited ? `<div class="text-sm">${planStatusBadge(cp.status)} <span class="text-xs text-slate-500 ml-1">選了哪些課只有班導看得到</span></div>`
        : cp ? (() => {
        const pl = cp.plan, ev = pl.evaluation, cr = ev.credits;
        const syncBadge = pl.is_saved
            ? `<span class="text-xs font-bold rounded px-2 py-0.5 bg-emerald-100 text-emerald-800">已儲存選課${pl.synced_by ? `（${esc(pl.synced_by)}同步）` : ''} · ${esc(pl.saved_at)}</span>`
            : `<span class="text-xs font-bold rounded px-2 py-0.5 bg-amber-100 text-amber-900">尚未儲存（同步學生預排必修）</span>`;
        const retakeHtml = cp.retake_courses.length
            ? cp.retake_courses.map(r => `<div class="text-xs flex flex-wrap items-center gap-1.5 py-0.5">
                <span class="font-semibold text-rose-800">${esc(r.course_name)}</span>
                <span class="text-slate-500">(${esc(r.failed_semester || '')}${r.score != null ? ` ${r.score}分` : ''})</span>
                ${r.in_plan ? '<span class="text-emerald-700 font-bold">✓ 已排入重修</span>'
                    : r.offered_next_term.length ? '<span class="text-amber-800 font-semibold">下學期有開課可重修</span>'
                    : '<span class="text-slate-500">下學期未開課</span>'}
            </div>`).join('')
            : '<div class="text-xs text-emerald-700">目前沒有需要重修的科目 👍</div>';
        const reqHtml = cp.courses_to_take.length
            ? cp.courses_to_take.map(r => `<span class="inline-flex items-center gap-1 text-xs rounded border px-2 py-0.5 ${r.in_plan ? 'border-emerald-200 bg-emerald-50 text-emerald-800' : r.blocked ? 'border-rose-200 bg-rose-50 text-rose-800' : 'border-slate-200 bg-slate-50 text-slate-700'}">${esc(r.course_name)}${r.in_plan ? ' ✓' : r.blocked ? ` (${planBlockShort(r.blocked)})` : ''}</span>`).join(' ')
            : '<span class="text-xs text-emerald-700">下學期必修皆已修過</span>';
        return `<div class="space-y-3">
            <div class="flex flex-wrap items-center gap-2 text-xs">${syncBadge}<span class="text-slate-600">已選 ${ev.chosen.length} 門 · ${cr.selected_total} 學分（可採計 ${cr.planned} / 上限 ${cr.max}）</span></div>
            <div class="grid sm:grid-cols-2 gap-3">
                <div class="${box} space-y-1"><div class="text-xs font-bold text-slate-600">需要重修科目（${cp.retake_courses.length}）</div>${retakeHtml}</div>
                <div class="${box} space-y-1.5"><div class="text-xs font-bold text-slate-600">下學期應修必修</div><div class="flex flex-wrap gap-1">${reqHtml}</div></div>
            </div>
            ${cp.advisory ? `<div class="rounded border border-ukn-200 bg-ukn-50 px-3 py-2 text-xs text-ukn-900">
                <span class="font-bold">導師選課建議（${esc(cp.advisory.updated_at)}）：</span>${esc(cp.advisory.note || '已推薦選課組合')}
                ${cp.in_sync ? ' <span class="ml-1 text-emerald-700 font-bold">✓ 與學生課表同步</span>' : ' <span class="ml-1 text-amber-800 font-bold">⚠ 學生尚未套用此推薦</span>'}
            </div>` : ''}
            <details class="rounded border border-slate-200 bg-white p-2.5" open>
                <summary class="cursor-pointer text-xs font-bold text-slate-700">同步課表（與學生「選課檢查」完全一致）</summary>
                <div class="mt-2 overflow-x-auto">${buildPlanTimetableHtml(ev.timetable, null, cp.class_schedule)}</div>
            </details>
        </div>`;
    })() : empty('無法讀取選課資料');

    document.getElementById('uiModalBody').innerHTML = `<div class="space-y-5">
        ${basic}
        ${chips}
        ${cp && cp.limited ? section('🧮 推薦選課進度', coursePlanHtml) : section('🧮 選課與重修狀況（同步學生端）', coursePlanHtml, `<button type="button" onclick="openStudentCourseAdvisor('${esc(st.student_id)}')" class="text-xs font-bold rounded px-3 py-1.5 bg-ukn-800 hover:bg-ukn-900 text-white">✏️ 推薦選課與給建議</button>`)}
        <div class="grid lg:grid-cols-2 gap-5">
            ${section('🕒 出缺勤', attendHtml)}
            ${section('📚 學業預警', studyHtml)}
            ${section('🎓 畢業門檻', gradHtml)}
            ${section(`📝 請假紀錄`, leaveHtml, lv.data.length ? `<span class="text-xs text-slate-500">核准 ${lv.approved} · 退回 ${lv.rejected}</span>` : '')}
        </div>
        ${section('🏅 證照與競賽', certHtml, ce.pending ? `<span class="text-xs font-bold text-amber-800">${ce.pending} 筆待審核</span>` : '')}
        ${section('🎖️ 獎懲與幹部', renderRecords(rec))}
        ${section('💬 關懷紀錄', `<div class="space-y-2 max-h-72 overflow-y-auto">${talkHtml}</div>`, c.count ? `<span class="text-xs text-slate-500">共 ${c.count} 次，最近 ${mmdd(c.last_date)}</span>` : '')}
        <div class="flex justify-end gap-2 pt-2 border-t border-slate-100">
            <button type="button" onclick="openStudentCourseAdvisor('${esc(st.student_id)}')" class="border border-ukn-300 text-ukn-800 hover:bg-ukn-50 font-bold rounded px-4 py-2 text-sm">🧮 選課輔導與同步</button>
            <button type="button" onclick="counselFor('${esc(st.student_id)}', '${a.level !== 'ok' ? '出缺勤' : ['warning', 'critical'].includes(w.warning_level) ? '學業' : ''}')" class="bg-ukn-800 hover:bg-ukn-900 text-white font-bold rounded px-4 py-2 text-sm">📝 新增關懷紀錄</button>
        </div></div>`;
}

// ---------- 老師端：學生選課輔導、推薦選課與同步課表 ----------
let advisorState = { studentId: '', data: null, chosen: new Set(), evalResult: null };

async function openStudentCourseAdvisor(studentId) {
    openModal(`選課輔導與推薦：${studentId}`, '<div class="text-sm text-slate-500">讀取中…</div>', true);
    let d;
    try { d = await api(`/api/campus/course-plan/student/${encodeURIComponent(studentId)}`); }
    catch (e) { document.getElementById('uiModalBody').innerHTML = `<div class="text-sm text-rose-700">${esc(e.message)}</div>`; return; }
    const initIds = d.advisory?.offering_ids?.length ? d.advisory.offering_ids : d.plan.effective_offering_ids;
    advisorState = { studentId: d.student.student_id, data: d, chosen: new Set(initIds), evalResult: d.plan.evaluation, rec: null };
    document.getElementById('uiModalTitle').textContent = `選課輔導與同步課表：${d.student.full_name}（${d.student.student_id}）`;
    renderStudentCourseAdvisor();
    checkAdvisorPlan();
}

function advisorBlockReason(o) {
    if (o.blocked) return o.blocked;
    for (const id of advisorState.chosen) {
        if (id === o.offering_id) continue;
        const c = advisorState.data.offerings.find(x => x.offering_id === id);
        if (!c) continue;
        if (c.course_id === o.course_id) return `已選了 ${c.offering_id}`;
        if (c.weekday === o.weekday && c.period_start <= o.period_end && o.period_start <= c.period_end) return `與「${c.course_name}」衝堂`;
    }
    return null;
}

function toggleAdvisorOffering(id, on) {
    const o = advisorState.data.offerings.find(x => x.offering_id === id);
    if (on && o && advisorBlockReason(o)) { toast(advisorBlockReason(o), 'error'); renderStudentCourseAdvisor(); return; }
    on ? advisorState.chosen.add(id) : advisorState.chosen.delete(id);
    renderStudentCourseAdvisor();
    checkAdvisorPlan();
}

function advisorLoadStudentCurrent() {
    advisorState.chosen = new Set(advisorState.data.plan.effective_offering_ids);
    renderStudentCourseAdvisor();
    checkAdvisorPlan();
}

async function checkAdvisorPlan() {
    try {
        advisorState.evalResult = await api(`/api/campus/course-plan/student/${encodeURIComponent(advisorState.studentId)}/check`, {
            json: { offering_ids: [...advisorState.chosen] },
        });
    } catch (e) { toast(e.message, 'error'); return; }
    const box = document.getElementById('advisorEvalBox');
    const tt = document.getElementById('advisorTimetableBox');
    if (!box || !tt) return;
    const r = advisorState.evalResult, cr = r.credits;
    const errors = r.issues.filter(i => i.level === 'error'), warns = r.issues.filter(i => i.level === 'warn');
    box.innerHTML = `
        <div class="rounded border ${errors.length ? 'border-rose-300 bg-rose-50' : 'border-emerald-300 bg-emerald-50'} px-3 py-2 text-xs flex items-center justify-between gap-2">
            <span class="font-bold ${errors.length ? 'text-rose-800' : 'text-emerald-800'}">${errors.length ? `✕ ${errors.length} 個問題需調整` : '✓ 課表無衝堂/擋修問題'}</span>
            <span>${r.chosen.length} 門 · ${cr.selected_total} 學分（上限 ${cr.max}）</span>
        </div>
        ${errors.map(i => `<div class="text-xs text-rose-800 bg-rose-50 border border-rose-200 rounded px-2.5 py-1">✕ ${esc(i.message)}</div>`).join('')}
        ${warns.map(i => `<div class="text-xs text-amber-900 bg-amber-50 border border-amber-200 rounded px-2.5 py-1">! ${esc(i.message)}</div>`).join('')}`;
    tt.innerHTML = buildPlanTimetableHtml(r.timetable, advisorState.rec ? new Set(advisorState.rec.recommended || []) : null, advisorState.data?.class_schedule);
}

function renderStudentCourseAdvisor() {
    const d = advisorState.data, pl = d.plan;
    const noteEl = document.getElementById('advisorNoteInput');
    const draftNote = noteEl ? noteEl.value : (d.advisory?.note || '');
    const groups = {};
    d.offerings.forEach(o => { (groups[o.course_type || '其他'] = groups[o.course_type || '其他'] || []).push(o); });
    document.getElementById('uiModalBody').innerHTML = `<div class="space-y-4">
        <div class="flex flex-wrap items-center justify-between gap-2 rounded border border-slate-200 bg-slate-50 px-3 py-2 text-xs">
            <span>${esc(d.student.class_name)}${d.student.grade_level ? ` · ${d.student.grade_level} 年級` : ''} · 學生目前狀態：${pl.is_saved ? `<strong class="text-emerald-800">已儲存選課 (${esc(pl.saved_at)})</strong>` : '<strong class="text-amber-800">尚未儲存（系統預排必修）</strong>'}</span>
            <span class="flex gap-2">
                <button type="button" id="advisorRecBtn" onclick="advisorRecommend()" class="rounded bg-ukn-800 hover:bg-ukn-900 text-white px-2.5 py-1 font-bold">推薦選課</button>
                <button type="button" onclick="advisorLoadStudentCurrent()" class="rounded border border-slate-300 bg-white hover:bg-slate-100 px-2.5 py-1 font-semibold">↺ 帶入學生目前課表</button>
                <button type="button" onclick="openStudentCard('${esc(d.student.student_id)}')" class="rounded border border-slate-300 bg-white hover:bg-slate-100 px-2.5 py-1 font-semibold">← 回學生總覽</button>
            </span>
        </div>
        <div class="grid grid-cols-1 lg:grid-cols-2 gap-3 text-xs">
            <div class="min-w-0 break-words rounded border border-rose-200 bg-rose-50/40 p-3 space-y-1">
                <div class="font-bold text-rose-900">需要重修科目（${d.retake_courses.length} 門）</div>
                ${d.retake_courses.length ? d.retake_courses.map(r => `<div>• <strong>${esc(r.course_name)}</strong> (${esc(r.failed_semester || '')}) ${r.offered_next_term.length ? `→ 下學期可選：${r.offered_next_term.map(m => `${esc(m.offering_id)} ${esc(m.slot)}`).join(' / ')}` : '→ 下學期未開課'}</div>`).join('') : '<div class="text-emerald-700">無需重修科目</div>'}
            </div>
            <div class="rounded border border-ukn-200 bg-ukn-50/40 p-3 space-y-1">
                <div class="font-bold text-ukn-900">下學期應修必修（${d.courses_to_take.length} 門）</div>
                <div class="flex flex-wrap gap-1">${d.courses_to_take.length ? d.courses_to_take.map(r => `<span class="rounded border px-1.5 py-0.5 bg-white ${r.blocked ? 'border-rose-300 text-rose-800' : 'border-slate-200'}">${esc(r.course_name)}${r.blocked ? ` (${planBlockShort(r.blocked)})` : ''}</span>`).join('') : '<span class="text-emerald-700">皆已修過</span>'}</div>
            </div>
        </div>
        <div class="grid grid-cols-1 lg:grid-cols-5 gap-4">
            <div class="lg:col-span-3 min-w-0 space-y-3 max-h-[420px] overflow-y-auto pr-1">
                ${Object.entries(groups).map(([type, list]) => `<div>
                    <div class="text-xs font-bold text-slate-600 mb-1">${esc(type)}</div>
                    <div class="grid grid-cols-1 sm:grid-cols-2 gap-1.5">${list.map(o => {
                        const checked = advisorState.chosen.has(o.offering_id);
                        const reason = advisorBlockReason(o);
                        const blocked = !!reason && !checked;
                        return `<label class="flex items-start gap-2 rounded border px-2.5 py-1.5 text-xs ${reason ? 'border-rose-300 bg-rose-50' : checked ? 'border-ukn-400 bg-ukn-50/40' : 'border-slate-200 bg-white'} ${blocked ? 'cursor-not-allowed' : 'cursor-pointer'}">
                            <input type="checkbox" class="mt-0.5" ${checked ? 'checked' : ''} ${blocked ? 'disabled' : ''} onchange="toggleAdvisorOffering('${esc(o.offering_id)}', this.checked)">
                            <span class="min-w-0">
                                <span class="block font-semibold text-slate-900">${esc(o.course_name)} <span class="text-[11px] font-normal text-slate-500">${esc(o.offering_id)} · ${o.credits}學分</span>${o.is_retake ? ' <span class="text-[10px] font-bold text-rose-700 bg-rose-100 rounded px-1">重修</span>' : ''}</span>
                                <span class="block text-[11px] text-slate-500">${esc(o.slot)} · ${esc(o.teacher)}</span>
                                ${reason ? `<span class="block text-[11px] text-rose-700 font-semibold">${esc(reason)}</span>` : ''}
                            </span></label>`;
                    }).join('')}</div>
                </div>`).join('')}
            </div>
            <div class="lg:col-span-2 min-w-0 space-y-3">
                ${advisorRecHtml()}
                <div id="advisorEvalBox" class="space-y-1.5"></div>
                <div>
                    <div class="text-xs font-bold text-slate-600 mb-1">推薦課表預覽（與學生端同步格式）</div>
                    <div id="advisorTimetableBox" class="overflow-x-auto rounded border border-slate-200 bg-white p-1.5"></div>
                </div>
                <div class="space-y-1.5">
                    <label for="advisorNoteInput" class="block text-xs font-bold text-slate-700">給學生的選課建議</label>
                    <textarea id="advisorNoteInput" rows="3" maxlength="500" placeholder="例如：建議本學期優先重修基礎科目，再選修專業選修..." class="w-full rounded border border-slate-300 px-2.5 py-1.5 text-sm">${esc(draftNote)}</textarea>
                </div>
                <div class="flex flex-col gap-2">
                    <button type="button" onclick="saveStudentAdvisory(false)" class="w-full rounded border border-ukn-700 text-ukn-800 hover:bg-ukn-50 font-bold py-2 text-xs">💬 送出選課建議與推薦（由學生確認套用）</button>
                    <button type="button" onclick="saveStudentAdvisory(true)" class="w-full rounded bg-ukn-800 hover:bg-ukn-900 text-white font-bold py-2 text-xs">🔄 直接同步套用到學生課表</button>
                </div>
            </div>
        </div>
        ${d.current_schedule.length ? `<details class="rounded border border-slate-200 bg-white p-2.5">
            <summary class="cursor-pointer text-xs font-bold text-slate-600">學生本學期現有課表（與學生首頁「本週課表」同步，共 ${d.current_schedule.length} 節段）</summary>
            <div class="mt-2 overflow-x-auto">${buildPlanTimetableHtml(d.current_schedule)}</div>
        </details>` : ''}
    </div>`;
}

// 12/17：導師幫學生跑「推薦選課」(跟學生按的是同一套推薦)，看結果；要給學生再按下面「送出選課建議」
// 不能選的原因縮成兩三個字 (標籤用)
function planBlockShort(reason) {
    const t = String(reason || '');
    return t.startsWith('擋修') ? '擋修' : t.includes('學期才開') ? '這學期沒開' : t.includes('衝堂') ? '衝堂' : t.includes('及格') ? '已及格' : '不能選';
}

function advisorRecHtml() {
    const r = advisorState.rec;
    if (!r) return '';
    const names = (r.recommended || []).map(id => advisorState.data.offerings.find(o => o.offering_id === id)).filter(Boolean);
    const gp = r.graduation_progress || {};
    return `<div class="rounded border border-amber-300 bg-amber-50 p-3 space-y-1.5 text-xs">
        <div class="font-bold text-amber-900 text-sm">推薦選課結果（${esc(r.plan_term || '')}）：${esc(r.summary)}</div>
        ${names.length ? `<div class="flex flex-wrap gap-1">${names.map(o => `<span class="rounded bg-white border border-amber-200 px-1.5 py-0.5">${(r.retake || []).includes(o.offering_id) ? '<span class="text-[10px] font-bold text-rose-700">重修</span> ' : ''}${esc(o.course_name)}（${esc(o.slot)}）</span>`).join('')}</div>` : ''}
        ${r.reason ? `<div class="text-amber-800">${esc(r.reason)}</div>` : ''}
        ${gp.percent != null ? `<div class="text-slate-700"><strong>${gp.percent}%</strong>：以上推薦的課都修過後會達到的比例（已修 ${gp.earned} ＋ 這學期 ${gp.projected - gp.earned}）÷ 畢業 ${gp.threshold} 學分</div>` : ''}
        <div class="text-slate-500">只是結果預覽，學生那邊不會變；要給學生請按下面「送出選課建議」。</div>
    </div>`;
}

async function advisorRecommend() {
    const btn = document.getElementById('advisorRecBtn');
    if (btn) btn.disabled = true;
    try {
        const r = await api(`/api/campus/course-plan/student/${encodeURIComponent(advisorState.studentId)}/recommend`, {
            json: { offering_ids: [...advisorState.chosen] },
        });
        advisorState.rec = r;
        advisorState.chosen = new Set(r.offering_ids);
    } catch (e) { toast(e.message, 'error'); if (btn) btn.disabled = false; return; }
    renderStudentCourseAdvisor();
    checkAdvisorPlan();
}

async function saveStudentAdvisory(syncToStudent) {
    const note = document.getElementById('advisorNoteInput')?.value?.trim() || '';
    try {
        const res = await api(`/api/campus/course-plan/student/${encodeURIComponent(advisorState.studentId)}/advisory`, {
            method: 'PUT',
            json: { offering_ids: [...advisorState.chosen], note, sync_to_student: syncToStudent },
        });
        advisorState.data = res;
        toast(res.message);
        renderStudentCourseAdvisor();
        checkAdvisorPlan();
    } catch (e) { toast(e.message, 'error'); }
}

// =====================================================================
// T16 老師 / 教職員首頁：今天的課、今天要處理、我的導師班 (取代學生用的輪播)
// =====================================================================

const ALERT_TILES = [
    { type: '行政案件', icon: '📋', label: '行政案件待辦', goto: '/admin-workbench' },
    { type: '線上申辦', icon: '📄', label: '待簽線上申辦', goto: 'tab-home', anchor: 'homeAppReview' },
    { type: '專題審查', icon: '🧑‍💻', label: '待審專題', goto: 'tab-projects' },
    { type: '實習志願', icon: '🏢', label: '待審實習志願', goto: 'tab-internship' },
    { type: '請假', icon: '📝', label: '待審假單', goto: 'tab-home', anchor: 'homeLeaveReview' },
    { type: '證照', icon: '🏅', label: '待審證照', goto: 'tab-certs' },
    { type: '關懷', icon: '📝', label: '追蹤到期', goto: 'tab-counseling' },
    { type: '回條', icon: '📩', label: '待收回條', goto: 'tab-notices' },
    { type: '預警', icon: '⚠️', label: '學業預警', goto: 'tab-myclass' },
    { type: '暑修未通過', icon: '📘', label: '暑修未通過', goto: 'tab-myclass' },
    { type: '教室借用', icon: '🔑', label: '待審教室借用', goto: '/admin' },
    { type: '宿舍', icon: '🏢', label: '待審宿舍申請', goto: 'tab-services' },
];
let staffTodoItems = [];

function staffTodoStatus(item, today) {
    const due = /^\d{4}-\d{2}-\d{2}$/.test(item.due_date || '') ? item.due_date : '';
    if (!due) return {rank: 3, label: '待處理', tone: 'text-slate-600'};
    if (due < today) return {rank: 0, label: `已逾期 ${due}`, tone: 'text-rose-700'};
    if (due === today) return {rank: 1, label: '今天到期', tone: 'text-rose-700'};
    return {rank: 2, label: `期限 ${due}`, tone: 'text-amber-800'};
}

function openStaffTodo(index) {
    const item = staffTodoItems[index];
    if (!item) return;
    if (item.type === '關懷' && /^care-\d+$/.test(item.key || '')) {
        openCareRecord(Number(item.key.slice(5)));
    } else if (typeof item.goto === 'string' && item.goto.startsWith('/')) {
        location.assign(item.goto);
    } else if (ALERT_TILES.some(tile => tile.type === item.type && tile.goto === item.goto)) {
        switchTab(item.goto);
        if (item.type === '請假') document.getElementById('homeLeaveReview')?.scrollIntoView({behavior: 'smooth'});
        else if (item.type === '線上申辦') document.getElementById('homeAppReview')?.scrollIntoView({behavior: 'smooth'});
    }
}

async function sendLineDemo() {
    const button = document.getElementById('lineDemoSend');
    if (button) button.disabled = true;
    try {
        const result = await api('/api/line/demo-send', {method: 'POST'});
        toast(result.message || '測試通知已送出');
    } catch (error) {
        toast(error.message || '測試通知送出失敗');
    } finally {
        if (button) button.disabled = false;
    }
}

async function loadStaffHome() {
    const box = document.getElementById('staffHome');
    document.getElementById('heroSection')?.classList.add('hidden');
    box.classList.remove('hidden');
    box.innerHTML = '<div class="text-sm text-slate-500">讀取中…</div>';
    const isTeacher = currentUser.role === '老師';
    const dormStaff = isDormStaff();
    const [teachers, alerts, overview, care, receipts, lineDemo] = await Promise.all([
        isTeacher ? api('/api/campus/teachers').catch(() => null) : Promise.resolve(null),
        api('/api/staff/alerts').catch(e => ({data: [], error: e.message})),
        dormStaff ? Promise.resolve(null) : api('/api/teacher/class-overview').catch(() => null),
        dormStaff ? Promise.resolve(null) : api('/api/campus/counseling').catch(e => ({error: e.message})),
        dormStaff ? Promise.resolve(null) : api('/api/campus/notices/sent').catch(e => ({error: e.message})),
        isTeacher ? api('/api/line/demo-status').catch(() => ({ready: false})) : Promise.resolve({ready: false}),
    ]);
    const parts = [`<section class="rounded border border-ukn-200 bg-ukn-50 p-5 flex flex-wrap justify-between gap-3"><div><h2 class="text-xl font-bold text-ukn-900">${isTeacher ? '老師今日工作台' : dormStaff ? '宿舍行政工作台' : '今日工作台'}</h2><p class="text-sm mt-1">${esc(currentUser.full_name)} · ${taipeiToday()}${currentUser.advised_class ? ' · 導師班 ' + esc(currentUser.advised_class) : dormStaff ? ' · 住宿管理' : ' · 校務與授課事項'}</p></div><div class="flex flex-wrap items-start gap-2"><p class="w-full sm:w-auto sm:self-center text-xs text-slate-600">${lineBindHint()}</p><button type="button" onclick="openLineBindModal()" class="rounded px-3 py-2 bg-[#06C755] hover:bg-[#05b34c] text-white text-sm font-bold whitespace-nowrap">🔗 綁定 LINE</button><button type="button" onclick="loadStaffHome()" class="border rounded px-3 py-2 bg-white text-sm whitespace-nowrap">重新整理</button></div></section>`];

    if (isTeacher && lineDemo?.ready) parts.push(`<section class="bg-white rounded border border-ukn-200 p-4 flex flex-wrap items-center justify-between gap-3"><div><h2 class="font-semibold text-ukn-900">LINE 專題測試</h2><p class="text-xs text-slate-600">只發送一則假資料訊息到預設的測試帳號。</p></div><button id="lineDemoSend" type="button" onclick="sendLineDemo()" class="bg-ukn-800 text-white rounded px-4 py-2 text-sm disabled:opacity-50">傳送測試通知 →</button></section>`);

    if (isTeacher) parts.push(`<section class="bg-white rounded border border-ukn-200 p-4 flex flex-wrap items-center justify-between gap-3"><div class="min-w-0"><h2 class="font-semibold text-ukn-900">🛠 校園報修</h2><p class="text-xs text-slate-600">教室投影機、冷氣、電燈或公共設備壞了，選大樓樓層教室送出，總務處事務組受理；進度在「我的報修」看得到。</p></div><a href="/admin-workbench?kind=${encodeURIComponent('設備報修申請（事務組）')}" class="inline-block bg-ukn-800 text-white rounded px-4 py-2 text-sm whitespace-nowrap">我要報修 →</a></section>`);
    if (!isTeacher) parts.push(`<section class="bg-white rounded border border-ukn-200 p-5 space-y-3"><h2 class="text-lg font-bold">${dormStaff ? '住宿行政案件' : '行政人員工作台'}</h2><p class="text-sm text-slate-600">${dormStaff ? '查看住宿異動、設備報修與補件案件。' : '查看所屬處室案件、分派承辦人、要求補件與完成結案。'}</p><a href="/admin-workbench" class="inline-block bg-ukn-800 text-white rounded px-4 py-2">${dormStaff ? '查看住宿案件' : '開啟行政案件工作台'} →</a></section>`);
    // 1. 今天的課
    if (isTeacher && teachers) {
        const me = teachers.data.find(t => t.name === currentUser.full_name.replace(/\s*老師$/, ''));
        if (me) {
            const today = new Date(taipeiToday() + 'T12:00:00Z').getUTCDay() || 7;
            const per = teachers.periods;
            const hm = new Intl.DateTimeFormat('en-GB', {timeZone: 'Asia/Taipei', hour: '2-digit', minute: '2-digit', hourCycle: 'h23'}).format(new Date());
            const list = me.timetable.filter(c => c.weekday === today).sort((a, b) => a.period_start - b.period_start);
            const start = c => per[c.period_start][0], end = c => per[c.period_end][1];
            const now = list.find(c => start(c) <= hm && hm <= end(c));
            const next = list.find(c => start(c) > hm);
            const chip = (c, tag) => `<div class="rounded border px-3 py-2 ${tag === '現在' ? 'border-rose-300 bg-rose-50' : tag === '下一堂' ? 'border-ukn-300 bg-ukn-50' : 'border-slate-200'} ${end(c) < hm ? 'opacity-50' : ''}">
                <div class="text-xs text-slate-500">${tag ? `<b class="${tag === '現在' ? 'text-rose-700' : 'text-ukn-800'}">${tag}</b> · ` : ''}${start(c)}–${end(c)}</div>
                <div class="font-bold text-slate-900">${esc(c.course_name)}</div><div class="text-sm text-slate-600">${esc(c.class_name)} · ${esc(c.classroom)}</div></div>`;
            parts.push(`<section class="bg-white rounded border border-slate-200 p-5 space-y-3">
                <div class="flex items-end justify-between gap-2"><h2 class="ukn-title text-lg font-bold text-slate-900">今天的課 · 週${WEEKDAY_TEXT[today]}</h2>
                    <button type="button" onclick="switchTab('tab-myschedule')" class="text-sm text-ukn-700 hover:underline">整週課表 ➔</button></div>
                ${list.length ? `<div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-2">${list.map(c => chip(c, c === now ? '現在' : c === next ? '下一堂' : '')).join('')}</div>`
                    : `<div class="text-sm text-slate-600">今天沒有課。${me.office_hours.length ? `Office Hour：${me.office_hours.map(o => `週${WEEKDAY_TEXT[o.weekday]} ${o.start}–${o.end}`).join('、')} · ${esc(me.office)}` : ''}</div>`}
            </section>`);
        }
    }

    // 2. 今天要處理
    const items = alerts.data || [];
    const today = taipeiToday();
    staffTodoItems = items.slice().sort((a, b) => {
        const priority = staffTodoStatus(a, today).rank - staffTodoStatus(b, today).rank;
        return priority || (a.due_date || '9999').localeCompare(b.due_date || '9999') || String(b.at || '').localeCompare(String(a.at || ''));
    });
    const tiles = ALERT_TILES.map(t => ({ ...t, n: items.filter(a => a.type === t.type).length }))
        .filter(t => dormStaff ? ['行政案件', '宿舍'].includes(t.type) : t.n || (isTeacher ? ['線上申辦', '專題審查', '實習志願', '請假', '證照', '預警', '關懷', '回條'] : ['線上申辦', '請假', '證照', '教室借用', '宿舍']).includes(t.type));
    const go = t => t.goto.startsWith('/') ? `location.assign('${t.goto}')`
        : `switchTab('${t.goto}')${t.anchor ? `; document.getElementById('${t.anchor}')?.scrollIntoView({ behavior: 'smooth' })` : ''}`;
    parts.push(`<section class="bg-white rounded border border-slate-200 p-5 space-y-3">
        ${alerts.error ? `<p class="text-sm text-rose-700">待辦讀取失敗：${esc(alerts.error)}</p>` : ''}
        <h2 class="ukn-title text-lg font-bold text-slate-900">今天要處理 ${items.length ? `<span class="text-sm text-rose-700">${items.length} 件</span>` : ''}</h2>
        ${isTeacher ? (items.length ? `<p class="text-sm text-slate-600">${tiles.filter(t => t.n).map(t => `${t.label} ${t.n}`).join(' · ')}</p>` : '') : `<div class="grid grid-cols-2 lg:grid-cols-${Math.min(tiles.length, 5)} gap-3">${tiles.map(t => `<button type="button" onclick="${go(t)}"
            class="text-left rounded border p-4 hover:shadow ${t.n ? 'border-rose-300 bg-rose-50 text-rose-800' : 'border-slate-200 text-slate-500'}">
            <div class="text-sm font-semibold">${t.icon} ${t.label}</div><div class="text-2xl font-bold mt-1">${t.n}</div></button>`).join('')}</div>`}
        ${staffTodoItems.length ? `<ul class="divide-y divide-slate-100 border rounded" aria-label="待處理事項">${staffTodoItems.slice(0, isTeacher ? 5 : undefined).map((item, index) => {
            const status = staffTodoStatus(item, today);
            return `<li class="p-3 flex flex-wrap items-center justify-between gap-3"><div class="min-w-0 flex-1"><p class="text-xs font-semibold ${status.tone}">${esc(item.type)} · ${status.label}</p><p class="font-semibold text-slate-900">${esc(item.title)}</p>${item.detail ? `<p class="text-sm text-slate-600">${esc(item.detail)}</p>` : ''}</div><button type="button" onclick="openStaffTodo(${index})" class="text-sm font-semibold text-ukn-800 border border-ukn-200 rounded px-3 py-2 hover:bg-ukn-50">前往處理 →</button></li>`;
        }).join('')}</ul>${isTeacher && staffTodoItems.length > 5 ? `<details class="group border rounded px-3 py-2"><summary class="cursor-pointer font-semibold text-ukn-800"><span class="group-open:hidden">顯示全部 ${staffTodoItems.length} 件 ▾</span><span class="hidden group-open:inline">收起 ▴</span></summary><ul class="divide-y divide-slate-100" aria-label="其餘待處理事項">${staffTodoItems.slice(5).map((item, offset) => {
            const status = staffTodoStatus(item, today);
            return `<li class="py-3 flex flex-wrap items-center justify-between gap-3"><div class="min-w-0 flex-1"><p class="text-xs font-semibold ${status.tone}">${esc(item.type)} · ${status.label}</p><p class="font-semibold text-slate-900">${esc(item.title)}</p>${item.detail ? `<p class="text-sm text-slate-600">${esc(item.detail)}</p>` : ''}</div><button type="button" onclick="openStaffTodo(${offset + 5})" class="text-sm font-semibold text-ukn-800 border border-ukn-200 rounded px-3 py-2 hover:bg-ukn-50">前往處理 →</button></li>`;
        }).join('')}</ul></details>` : ''}` : ''}
        ${items.length || alerts.error ? '' : '<div class="text-sm text-slate-500">目前沒有待處理的事項 🎉</div>'}
    </section>`);

    // 3. 我的導師班
    if (overview && overview.status === 'success' && isTeacher) {
        const s = overview.summary;
        parts.push(`<section class="bg-white rounded border border-slate-200 p-5 flex flex-col sm:flex-row sm:items-center justify-between gap-3">
            <div><h2 class="ukn-title text-lg font-bold text-slate-900">🏫 我的導師班：${esc(overview.class_name)}</h2>
                <div class="text-sm text-slate-700 mt-1">${s.student_count} 人 · 出缺勤要注意 <b class="${s.banned + s.attendance_warning ? 'text-rose-700' : ''}">${s.banned + s.attendance_warning}</b>
                    · 學業預警 <b class="${s.study_warning ? 'text-amber-800' : ''}">${s.study_warning}</b> · 待追蹤 <b>${s.pending}</b> · 這學期還沒談過 <b>${s.not_talked}</b></div></div>
            <button type="button" onclick="switchTab('tab-myclass')" class="bg-ukn-800 hover:bg-ukn-900 text-white font-bold rounded px-4 py-2 text-sm whitespace-nowrap self-start sm:self-auto">打開我的導師班 ➔</button>
        </section>`);
    }
    if ((!isTeacher || alerts.error) && !dormStaff) parts.push(staffFollowUpHtml(care), staffReceiptsHtml(receipts));
    box.innerHTML = parts.join('');
}


function taipeiToday() {
    return new Intl.DateTimeFormat('en-CA', {timeZone: 'Asia/Taipei'}).format(new Date());
}

function staffFollowUpHtml(care) {
    if (care.error) return `<section class="bg-white border rounded p-5 text-sm">關懷追蹤：${esc(care.error)}</section>`;
    const pending = care.data.filter(r => r.follow_up && !r.follow_up_done).sort((a, b) => (a.follow_up_date || '9999').localeCompare(b.follow_up_date || '9999'));
    return `<section class="bg-white border rounded p-5 space-y-3"><div class="flex flex-wrap justify-between gap-2"><h2 class="font-bold text-lg">關懷追蹤 · 待處理 ${pending.length} 件</h2><button type="button" onclick="openPendingCare()" class="text-ukn-700 text-sm">查看全部關懷紀錄 ➔</button></div>
        ${pending.length ? pending.slice(0, 8).map(r => `<div class="border rounded p-3 flex flex-wrap justify-between gap-2"><div><b>${esc(r.full_name)}</b> · ${esc(r.topic)} · ${esc(r.tracking_status)}<p class="text-sm ${r.follow_up_date && r.follow_up_date <= taipeiToday() ? 'text-rose-700 font-semibold' : 'text-slate-600'}">${r.follow_up_date ? (r.follow_up_date < taipeiToday() ? '已逾期 ' : r.follow_up_date === taipeiToday() ? '今日到期 ' : '預定 ') + esc(r.follow_up_date) : '尚未設定追蹤日期'}</p><p class="text-sm">${esc(r.follow_up_note || '')}</p></div><button type="button" onclick="openCareRecord(${r.id})" class="text-ukn-700 text-sm">查看與處理 ➔</button></div>`).join('') : '<p class="text-sm text-slate-500">目前沒有待追蹤事項。</p>'}</section>`;
}

function openCareRecord(id) {
    Object.assign(counselState, {filter: '', student: '', editing: null, focusRecord: id});
    switchTab('tab-counseling');
}

function openPendingCare() {
    Object.assign(counselState, {filter: 'pending', student: '', editing: null});
    switchTab('tab-counseling');
}

function staffReceiptsHtml(receipts) {
    if (receipts.error) return `<section class="bg-white border rounded p-5 text-sm">通知回條：${esc(receipts.error)}</section>`;
    const pending = receipts.data.filter(n => n.reply_required && n.reply_count < n.total);
    return `<section class="bg-white border rounded p-5 space-y-3"><h2 class="font-bold text-lg">通知回條 · 尚有 ${pending.length} 則未收齊</h2>
        ${pending.length ? pending.slice(0, 6).map(n => `<div class="border rounded p-3"><b>${esc(n.title)}</b><p class="text-sm mt-1">已讀 ${n.read_count} / ${n.total} · 已回覆 ${n.reply_count} / ${n.total}${n.due_date ? ' · 期限 ' + esc(n.due_date) : ''}</p></div>`).join('') : '<p class="text-sm text-slate-500">目前沒有待收回條。</p>'}
        <button type="button" onclick="switchTab('tab-notices')" class="text-ukn-700 text-sm">查看回覆與提醒學生 ➔</button></section>`;
}
// ---------- 課程大綱與課程地圖 (campus/curriculum.py；資料來源：資管科官網 111 學年度入學五專修業科目表) ----------
async function openSyllabus(ev, el) {
    if (ev) { ev.preventDefault(); ev.stopPropagation(); }
    const name = el.dataset.name, cid = el.dataset.cid || '', mid = el.dataset.mid || '';
    try {
        const d = (await api(`/api/courses/syllabus?name=${encodeURIComponent(name)}&course_id=${encodeURIComponent(cid)}&map_id=${encodeURIComponent(mid)}`)).data;
        const row = (k, v) => `<div class="grid grid-cols-[6.5rem_1fr] gap-2 py-1.5 border-b border-slate-100"><dt class="text-slate-500">${k}</dt><dd class="text-slate-900 break-words ${v === '待補' ? 'text-amber-700' : ''}">${esc(v ?? '待補')}</dd></div>`;
        openModal(`課程大綱：${d.name}`, `
            <dl class="text-sm">
                ${d.en ? row('英文名稱', d.en) : ''}
                ${row('學分', d.credits ?? '待補')}
                ${row('類別', [d.category, d.kind, d.module].filter(Boolean).join('・'))}
                ${row('建議修課', d.semesters)}
                ${d.note ? row('備註', d.note) : ''}
                ${row('課程目標', d.objectives)}${row('每週進度', d.weekly_plan)}${row('評分方式', d.grading)}${row('教科書', d.textbook)}
            </dl>
            <p class="text-xs text-slate-500 mt-3">${d.found ? `學分與學期依「${esc(d.source_name)}」。` : '這門課不在資管科 111 學年度入學的修業科目表裡，資料待補。'}學校目前沒有公開各科大綱，「待補」的欄位請看任課老師第一週發的教學計畫。</p>
            <div class="flex flex-wrap gap-3 text-xs mt-2"><a href="${esc(d.source_url)}" target="_blank" rel="noopener" class="text-ukn-700 font-semibold hover:underline">官網修業科目表 (PDF) ↗</a>
                <a href="${esc(d.open_courses_url)}" target="_blank" rel="noopener" class="text-ukn-700 font-semibold hover:underline">當學期開設課程 ↗</a></div>`);
    } catch (e) { toast(e.message, 'error'); }
}

let curriculumFilter = 'all';
async function loadCurriculumMap() {
    const body = document.getElementById('curriculumMapBody');
    if (!body) return;
    try {
        const r = await api('/api/courses/curriculum-map');
        const keep = c => curriculumFilter === 'all' || (curriculumFilter === 'required' ? c.required : curriculumFilter === 'elective' ? !c.required : c.module === curriculumFilter);
        const list = r.data.filter(keep);
        const chip = (c, sem) => `<button type="button" data-name="${esc(c.name.replace(/ \((專業|選修)\)$/, ''))}" data-mid="${esc(c.id)}" onclick="openSyllabus(event, this)" class="text-left w-full rounded border px-2.5 py-1.5 text-xs ${c.status === 'passed' ? 'border-emerald-200 bg-emerald-50' : c.status === 'failed' ? 'border-rose-300 bg-rose-50' : c.required ? 'border-slate-200 bg-white' : 'border-dashed border-slate-300 bg-slate-50'} hover:border-ukn-400">
                <span class="font-semibold text-slate-900 break-words">${c.status === 'passed' ? '✓ ' : c.status === 'failed' ? '✗ ' : ''}${esc(c.name)}</span>
                <span class="block text-[11px] text-slate-500">${sem && c.credits !== c.semesters[sem] ? `${c.semesters[sem]} 學分 (全課程 ${c.credits})` : `${c.credits} 學分`}・${c.required ? '必修' : '選修'}${c.module ? '・' + esc(c.module) : ''}${c.note ? '・' + esc(c.note) : ''}</span></button>`;
        const years = [1, 2, 3, 4, 5].map(y => {
            const cols = ['上', '下'].map(h => {
                const sem = `${y}${h}`, items = list.filter(c => sem in c.semesters);
                const cr = items.reduce((a, c) => a + (c.semesters[sem] || 0), 0);
                return `<div class="space-y-1.5"><div class="text-xs font-bold text-slate-600">${h}學期 <span class="font-normal text-slate-500">${items.length} 門・${cr} 學分</span></div>
                    ${items.length ? items.map(c => chip(c, sem)).join('') : '<div class="text-xs text-slate-400">—</div>'}</div>`;
            }).join('');
            return `<details class="rounded border border-slate-200 p-3" ${y === 1 ? 'open' : ''}><summary class="cursor-pointer font-bold text-slate-900 text-sm">${y} 年級</summary>
                <div class="grid grid-cols-1 sm:grid-cols-2 gap-3 mt-3">${cols}</div></details>`;
        }).join('');
        const micro = list.filter(c => !Object.keys(c.semesters).length);
        const btn = (k, label) => `<button type="button" onclick="curriculumFilter='${k}'; loadCurriculumMap()" class="px-3 py-1 rounded border text-xs ${curriculumFilter === k ? 'bg-ukn-800 border-ukn-800 text-white font-bold' : 'bg-white border-slate-300 text-slate-700'}">${label}</button>`;
        body.innerHTML = `
            <div class="flex flex-wrap gap-1.5">${btn('all', '全部')}${btn('required', '必修')}${btn('elective', '選修')}${btn('商務網站經營模組', '商務網站經營模組')}${btn('資訊軟體開發模組', '資訊軟體開發模組')}${btn('校外實習', '校外實習')}</div>
            <div class="text-xs text-slate-600">${r.personalized ? `已比對你的成績：<span class="text-emerald-700 font-semibold">✓ 已通過</span>・<span class="text-rose-700 font-semibold">✗ 未通過</span>・沒標記是還沒修 (分學期的課通過其中一段就會標通過，實際學分以畢業門檻為準)。` : '學生登入會標出已通過、未通過的課。'} 點課名看大綱。總畢業 ${r.totals.total} 學分 (必修 ${r.totals.required}、選修 ${r.totals.elective})。</div>
            <div class="space-y-2">${years}</div>
            ${micro.length ? `<div><div class="text-xs font-bold text-slate-600 mb-1.5">不限學期</div><div class="grid grid-cols-1 sm:grid-cols-2 gap-1.5">${micro.map(c => chip(c)).join('')}</div></div>` : ''}
            <details class="text-xs text-slate-600"><summary class="cursor-pointer font-semibold">教務規定</summary><ul class="list-disc pl-5 mt-1 space-y-0.5">${r.rules.map(x => `<li>${esc(x)}</li>`).join('')}</ul></details>
            <p class="text-[11px] text-slate-500">資料來源：<a href="${esc(r.source.url)}" target="_blank" rel="noopener" class="text-ukn-700 hover:underline">${esc(r.source.name)}</a>；其他入學年度請看 <a href="${esc(r.source.page)}" target="_blank" rel="noopener" class="text-ukn-700 hover:underline">資管科官網修業科目表</a>。</p>`;
    } catch (e) { body.innerHTML = `<div class="text-sm text-rose-700">${esc(e.message)}</div>`; }
}
// ---------- 推薦選課進度 (12/24)：班導看得到自己學生選了什麼 (可展開收起)；行政人員、管理員只看完成推薦選課了沒 ----------
const PLAN_STATUS_TONE = { done: 'green', pressed: 'amber', manual: 'blue', none: 'gray' };
function planStatusBadge(st) { return st ? statusBadge(st.label, PLAN_STATUS_TONE[st.code] || 'gray') : ''; }

async function loadClassPlanStatus(className) {
    const box = document.getElementById('classPlanStatus');
    if (!box) return;
    try {
        const r = await api('/api/campus/course-plan/class-status' + (className ? `?class_name=${encodeURIComponent(className)}` : ''));
        const row = s => r.show_courses
            ? `<details class="rounded border border-slate-200 px-3 py-2">
                <summary class="cursor-pointer flex flex-wrap items-center justify-between gap-2 text-sm"><span class="font-semibold text-slate-900">${esc(s.full_name)} <span class="text-[11px] font-normal text-slate-500">${esc(s.student_id)}</span></span>${planStatusBadge(s.status)}</summary>
                <div class="mt-2 text-xs space-y-1">${s.courses.length ? `${s.courses.map(c => `<div class="flex justify-between gap-2"><span class="break-words">${esc(c.course_name)}</span><span class="text-slate-500 shrink-0">${esc(c.slot)} · ${c.credits} 學分</span></div>`).join('')}
                    <div class="text-right font-semibold text-slate-700">共 ${s.courses.length} 門 ${s.credits} 學分${s.status.saved_at ? `・${esc(s.status.saved_at)} 儲存` : ''}</div>` : '<div class="text-slate-500">還沒有儲存的課</div>'}</div></details>`
            : `<div class="rounded border border-slate-200 px-3 py-2 flex flex-wrap items-center justify-between gap-2 text-sm"><span class="font-semibold text-slate-900">${esc(s.full_name)} <span class="text-[11px] font-normal text-slate-500">${esc(s.student_id)}</span></span>${planStatusBadge(s.status)}</div>`;
        box.classList.remove('hidden');
        box.innerHTML = `<details open><summary class="cursor-pointer ukn-title text-lg font-bold text-slate-900">推薦選課進度 <span class="text-xs font-normal text-slate-500">${esc(r.class_name)}</span></summary>
            <div class="mt-3 space-y-3">
                <div class="flex flex-wrap gap-2 text-xs">${['done', 'pressed', 'manual', 'none'].map(k => statusBadge(`${r.labels[k]} ${r.counts[k]} 人`, PLAN_STATUS_TONE[k])).join('')}</div>
                <p class="text-xs text-slate-500">${r.show_courses ? '點學生姓名可以展開看他儲存的課，再點一次收起。' : '這裡只顯示每位學生完成推薦選課了沒；選了哪些課只有班導看得到。'}這是推薦試排，正式選課以學校選課系統為準。</p>
                <div class="grid grid-cols-1 lg:grid-cols-2 gap-2">${r.data.length ? r.data.map(row).join('') : '<div class="text-sm text-slate-500">這個班沒有學生資料。</div>'}</div>
            </div></details>`;
    } catch (e) { box.classList.add('hidden'); }
}
