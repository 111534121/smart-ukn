// 首頁儀表板的「本週課表」：學生／家長一眼看整週，資料來自 /api/student/week-schedule (跟今日課表同一份)。
// 可以收合，收合狀態記在 localStorage (weekScheduleCollapsed)，下次打開維持一樣。
// 由 index.html 的 loadDashboard 呼叫 loadWeekSchedule()。

const WEEK_NAMES = ['一', '二', '三', '四', '五', '六', '日'];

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
    // 每格：[星期][節次] → 一個區塊 (連堂用 rowspan 合併)。同一天時間重疊的課 (例如自習 3-8 節和補修 6-7 節)
    // 合併成同一個區塊一起列出，不然重疊的那一格會多擠出一欄，整排往右歪掉
    const grid = {};
    // 週一到週五一定顯示；有週六、週日的課 (例如週六實務專題) 才多加那一欄
    const lastDay = Math.max(5, ...rows.map(r => r.weekday).filter(d => d >= 1 && d <= 7));
    for (let d = 1; d <= lastDay; d++) {
        let block = null;
        rows.filter(r => r.weekday === d).forEach(r => {
            if (block && r.period_start <= block.end) {
                block.courses.push(r);
                block.end = Math.max(block.end, r.period_end);
            } else {
                block = { start: r.period_start, end: r.period_end, courses: [r] };
                grid[`${d}-${r.period_start}`] = block;
            }
        });
    }
    Object.entries({ ...grid }).forEach(([key, b]) => {
        const d = key.split('-')[0];
        for (let p = b.start + 1; p <= b.end; p++) grid[`${d}-${p}`] = 'covered';
    });
    // 用手機／電腦自己的日期判斷今天星期幾 (頁面開著過了半夜也會跟著換)；沒有週六日的課時就不畫那一欄
    const today = ((new Date().getDay() + 6) % 7) + 1;
    const TODAY_CELL = 'bg-amber-50';
    let html = `<table class="w-full min-w-[34rem] text-xs border-collapse table-fixed">
        <thead><tr><th class="w-14 p-1.5 text-slate-600 font-semibold">節次</th>
        ${WEEK_NAMES.slice(0, lastDay).map((n, i) => today === i + 1
            ? `<th class="p-1.5 font-bold text-white bg-ukn-800 rounded-t">週${n}・今天</th>`
            : `<th class="p-1.5 font-semibold text-slate-700">週${n}</th>`).join('')}
        </tr></thead><tbody>`;
    for (let p = 1; p <= lastPeriod; p++) {
        const t = (res.periods || {})[p] || [];
        html += `<tr class="border-t border-slate-100"><td class="p-1.5 text-center text-slate-700 align-top"><div class="font-semibold">${p}</div><div class="text-[10px] text-slate-500">${escapeHtml(t[0] || '')}</div></td>`;
        for (let d = 1; d <= lastDay; d++) {
            const c = grid[`${d}-${p}`];
            if (c === 'covered') continue;
            if (!c) { html += `<td class="p-1 ${today === d ? TODAY_CELL : ''}"></td>`; continue; }
            const span = c.end - c.start + 1;
            const overlap = c.courses.length > 1;
            html += `<td rowspan="${span}" class="p-1 align-top ${today === d ? TODAY_CELL : ''}">
                <div class="h-full rounded border ${today === d ? 'border-amber-300' : 'border-ukn-100'} bg-white px-1.5 py-1 leading-snug space-y-1">
                    ${c.courses.map(x => `<div>
                        <div class="font-semibold text-slate-900 break-words">${escapeHtml(x.course_name || '')}</div>
                        <div class="text-[11px] text-slate-600">${overlap ? `第 ${x.period_start}${x.period_end > x.period_start ? `-${x.period_end}` : ''} 節 · ` : ''}${escapeHtml(x.classroom || '')}${x.teacher ? ` · ${escapeHtml(x.teacher)}` : ''}</div>
                    </div>`).join('')}
                    ${overlap ? '<div class="text-[11px] text-rose-700">時段重疊，請核對課表</div>' : ''}
                </div></td>`;
        }
        html += '</tr>';
    }
    const weekend = today > lastDay ? `<p class="text-xs text-slate-600 mb-2">今天週${today === 6 ? '六' : '日'}，沒有課。</p>` : '';
    body.innerHTML = `${weekend}<div class="overflow-x-auto">${html}</tbody></table></div>`;
    applyWeekScheduleCollapsed();
}
