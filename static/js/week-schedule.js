// 首頁儀表板的「本週課表」：學生／家長一眼看整週，資料來自 /api/student/week-schedule (跟今日課表同一份)。
// 可以收合，收合狀態記在 localStorage (weekScheduleCollapsed)，下次打開維持一樣。
// 由 index.html 的 loadDashboard 呼叫 loadWeekSchedule()。

const WEEK_NAMES = ['一', '二', '三', '四', '五'];

function weekScheduleCollapsed() {
    try { return localStorage.getItem('weekScheduleCollapsed') === '1'; } catch (e) { return false; }
}

function toggleWeekSchedule() {
    const collapsed = !weekScheduleCollapsed();
    try { localStorage.setItem('weekScheduleCollapsed', collapsed ? '1' : '0'); } catch (e) { /* 無痕模式存不了就算了 */ }
    applyWeekScheduleCollapsed();
}

function applyWeekScheduleCollapsed() {
    const collapsed = weekScheduleCollapsed();
    document.getElementById('dashWeekBody')?.classList.toggle('hidden', collapsed);
    const btn = document.getElementById('dashWeekToggle');
    if (btn) {
        btn.setAttribute('aria-expanded', collapsed ? 'false' : 'true');
        btn.querySelector('.week-chevron').textContent = collapsed ? '展開 ▾' : '收合 ▴';
    }
}

async function loadWeekSchedule() {
    const card = document.getElementById('dashWeekCard');
    const body = document.getElementById('dashWeekBody');
    if (!card || !body) return;
    if (!['學生', '家長'].includes(currentUser?.role)) { card.classList.add('hidden'); return; }
    let res;
    try {
        const r = await fetch('/api/student/week-schedule', { credentials: 'include' });
        res = await r.json();
        if (!r.ok || res.status !== 'success') throw new Error(res.message || '暫時無法載入，請稍後再試');
    } catch (e) {
        card.classList.remove('hidden');
        body.innerHTML = `<p class="text-xs text-slate-600">${escapeHtml(e.message || '暫時無法載入，請稍後再試')}</p>`;
        applyWeekScheduleCollapsed();
        return;
    }
    card.classList.remove('hidden');
    const rows = res.data || [];
    if (!rows.length) {
        body.innerHTML = '<p class="text-xs text-slate-600">這學期還沒有課表資料。</p>';
        applyWeekScheduleCollapsed();
        return;
    }
    const lastPeriod = Math.max(8, ...rows.map(r => r.period_end));
    // 每格：[星期][節次] → 課 (連堂的課只在第一節顯示，後面用 rowspan 合併)
    const grid = {};
    rows.forEach(r => {
        if (r.weekday < 1 || r.weekday > 5) return;
        grid[`${r.weekday}-${r.period_start}`] = r;
        for (let p = r.period_start + 1; p <= r.period_end; p++) grid[`${r.weekday}-${p}`] = 'covered';
    });
    const today = res.today;
    let html = `<table class="w-full min-w-[34rem] text-xs border-collapse table-fixed">
        <thead><tr><th class="w-14 p-1.5 text-slate-600 font-semibold">節次</th>
        ${WEEK_NAMES.map((n, i) => `<th class="p-1.5 font-semibold ${today === i + 1 ? 'text-ukn-800 bg-ukn-50' : 'text-slate-700'}">週${n}${today === i + 1 ? '（今天）' : ''}</th>`).join('')}
        </tr></thead><tbody>`;
    for (let p = 1; p <= lastPeriod; p++) {
        const t = (res.periods || {})[p] || [];
        html += `<tr class="border-t border-slate-100"><td class="p-1.5 text-center text-slate-700 align-top"><div class="font-semibold">${p}</div><div class="text-[10px] text-slate-500">${escapeHtml(t[0] || '')}</div></td>`;
        for (let d = 1; d <= 5; d++) {
            const c = grid[`${d}-${p}`];
            if (c === 'covered') continue;
            if (!c) { html += `<td class="p-1 ${today === d ? 'bg-ukn-50/40' : ''}"></td>`; continue; }
            const span = c.period_end - c.period_start + 1;
            html += `<td rowspan="${span}" class="p-1 align-top ${today === d ? 'bg-ukn-50/40' : ''}">
                <div class="h-full rounded border border-ukn-100 bg-white px-1.5 py-1 leading-snug">
                    <div class="font-semibold text-slate-900 break-words">${escapeHtml(c.course_name || '')}</div>
                    <div class="text-[11px] text-slate-600">${escapeHtml(c.classroom || '')}${c.teacher ? ` · ${escapeHtml(c.teacher)}` : ''}</div>
                </div></td>`;
        }
        html += '</tr>';
    }
    body.innerHTML = `<div class="overflow-x-auto">${html}</tbody></table></div>`;
    applyWeekScheduleCollapsed();
}
