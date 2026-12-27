// 12/17：智慧選課存好的課 (planned) 也排進課表，旁邊標「智慧選課」，看得出是自己選的
function weekPlannedTag(r) {
    return r && r.planned ? ' <span class="inline-block align-middle text-[10px] font-bold text-amber-800 bg-amber-100 border border-amber-300 rounded px-1 py-px whitespace-nowrap">智慧選課</span>' : '';
}

// 首頁儀表板的「本週課表」：學生／家長一眼看整週，資料來自 /api/student/week-schedule (跟今日課表同一份)。
// 可以收合，收合狀態記在 localStorage (weekScheduleCollapsed)，下次打開維持一樣。
// 由 index.html 的 loadDashboard 呼叫 loadWeekSchedule()。

const WEEK_NAMES = ['一', '二', '三', '四', '五', '六', '日'];
// 手機版 (寬度 < 640px) 不畫整週表格 (390px 塞 5 天，課名會斷成 3、4 行)，改成「選星期 → 當天課程清單」
// 12/27：「我的課表」(學生、家長) 也用同一個畫法，所以手機版選星期的狀態依區塊分開記 (boxId → {day, data})
const weekMobileState = {};

function renderWeekMobile(boxId = 'dashWeekMobile') {
    const box = document.getElementById(boxId);
    const st = weekMobileState[boxId];
    if (!box || !st || !st.data) return;
    const { rows, periods, lastDay, today } = st.data;
    const day = st.day;
    const list = rows.filter(r => r.weekday === day).sort((a, b) => a.period_start - b.period_start);
    const time = r => {
        const s = (periods[r.period_start] || [])[0] || '';
        const e = (periods[r.period_end] || [])[1] || '';
        return s && e ? `${s}–${e}` : s;
    };
    box.innerHTML = `
        <div class="grid gap-1" style="grid-template-columns: repeat(${lastDay}, minmax(0, 1fr))" role="tablist" aria-label="選星期">
            ${WEEK_NAMES.slice(0, lastDay).map((n, i) => {
                const d = i + 1, on = d === day, cnt = rows.filter(r => r.weekday === d).length;
                return `<button type="button" role="tab" aria-selected="${on}" onclick="weekMobileState['${boxId}'].day=${d}; renderWeekMobile('${boxId}')"
                    class="min-h-11 rounded border text-sm font-semibold leading-tight ${on ? 'bg-ukn-800 border-ukn-800 text-white' : 'bg-white border-slate-200 text-slate-700'}">
                    ${n}${d === today ? `<span class="block text-[10px] font-normal ${on ? 'text-white/80' : 'text-accent-500'}">今天</span>` : `<span class="block text-[10px] font-normal ${on ? 'text-white/80' : 'text-slate-500'}">${cnt ? `${cnt} 堂` : '—'}</span>`}
                </button>`;
            }).join('')}
        </div>
        ${list.length ? `<ol class="mt-2.5 space-y-2">${list.map((r, i) => `
            <li class="flex gap-3 rounded border ${day === today ? 'border-amber-300 bg-amber-50' : 'border-slate-200 bg-white'} px-3 py-2.5">
                <div class="w-14 shrink-0 text-center">
                    <div class="text-sm font-bold text-ukn-900">${r.period_start}${r.period_end > r.period_start ? `–${r.period_end}` : ''}</div>
                    <div class="text-[11px] text-slate-500">節</div>
                </div>
                <div class="min-w-0 flex-1">
                    <div class="font-semibold text-slate-900 break-words">${escapeHtml(r.course_name || '')}${weekPlannedTag(r)}</div>
                    <div class="text-xs text-slate-600 break-words">${escapeHtml(time(r))}${r.classroom ? ` · ${escapeHtml(r.classroom)}` : ''}${r.teacher ? ` · ${escapeHtml(r.teacher)}` : ''}</div>
                    ${list.some((o, j) => j !== i && o.period_start <= r.period_end && r.period_start <= o.period_end) ? '<div class="text-[11px] text-rose-700 mt-0.5">時段重疊，請核對課表</div>' : ''}
                </div>
            </li>`).join('')}</ol>`
        : `<p class="mt-3 text-sm text-slate-600 text-center py-3">週${WEEK_NAMES[day - 1]}沒有課</p>`}`;
}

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
    if (!(res.data || []).length) {
        body.innerHTML = '<p class="text-xs text-slate-600">這學期還沒有課表資料。</p>';
        applyWeekScheduleCollapsed();
        return;
    }
    renderWeekScheduleInto(body, res, 'dashWeekMobile');
    applyWeekScheduleCollapsed();
}

// 整週課表畫進 body：電腦是表格，手機 (sm 以下) 是「選星期 → 當天清單」(mobileId 是手機區塊的 id)
function renderWeekScheduleInto(body, res, mobileId) {
    const rows = res.data || [];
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
            // 連堂 (例如 3-8 節) 卡片要撐滿合併後的每一節：td 給 height:1px，裡面的 h-full 才算得出高度 (不然只有文字那麼高，下面幾節看起來像空堂)
            html += `<td rowspan="${span}" style="height:1px" class="p-1 align-top ${today === d ? TODAY_CELL : ''}">
                <div class="h-full box-border rounded border ${today === d ? 'border-amber-300' : 'border-ukn-100'} bg-white px-1.5 py-1 leading-snug space-y-1">
                    ${c.courses.map(x => `<div>
                        <div class="font-semibold text-slate-900 break-words">${escapeHtml(x.course_name || '')}${weekPlannedTag(x)}</div>
                        <div class="text-[11px] text-slate-600">${overlap ? `第 ${x.period_start}${x.period_end > x.period_start ? `-${x.period_end}` : ''} 節 · ` : ''}${escapeHtml(x.classroom || '')}${x.teacher ? ` · ${escapeHtml(x.teacher)}` : ''}</div>
                    </div>`).join('')}
                    ${overlap ? '<div class="text-[11px] text-rose-700">時段重疊，請核對課表</div>' : ''}
                </div></td>`;
        }
        html += '</tr>';
    }
    const weekend = today > lastDay ? `<p class="text-xs text-slate-600 mb-2">今天週${today === 6 ? '六' : '日'}，沒有課。</p>` : '';
    const st = weekMobileState[mobileId] || (weekMobileState[mobileId] = { day: null });
    st.data = { rows, periods: res.periods || {}, lastDay, today };
    if (!st.day || st.day > lastDay) st.day = today <= lastDay ? today : 1;
    body.innerHTML = `${weekend}<div id="${mobileId}" class="sm:hidden"></div><div class="hidden sm:block overflow-x-auto">${html}</tbody></table></div>`;
    renderWeekMobile(mobileId);
}
