// ②校務管理：統計儀表板 + 每張圖一句決策建議 + CSV 匯出 (後端：insights 套件)
// 學生頁 (老師、行政人員看到「校務統計與決策建議」分頁) 和後台 staff-admin.html 共用：Insights.mount(el)
// 圖表用 HTML 長條 (百分比寬度) 和 SVG viewBox 畫，跟著容器縮放，手機不會凸出去。
(function () {
    const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
    const ICON = {
        chart: '<path d="M4 20V4M4 20h16"/><path d="M8 16v-5M12 16V8M16 16v-3"/>',
        download: '<path d="M12 4v11M7 10l5 5 5-5"/><path d="M5 20h14"/>',
        bulb: '<path d="M9 18h6M10 21h4"/><path d="M12 3a6 6 0 00-3.5 10.9c.6.5 1 1.2 1 2.1h5c0-.9.4-1.6 1-2.1A6 6 0 0012 3z"/>',
        alert: '<path d="M12 4l9 16H3z"/><path d="M12 10v4M12 17v.5"/>',
        check: '<path d="M5 12l5 5 9-10"/>',
        minus: '<path d="M6 12h12"/>',
    };
    const icon = (name, cls = 'w-4 h-4') => `<svg class="${cls} shrink-0" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${ICON[name] || ''}</svg>`;
    const fmt = (v, unit = '') => (v === null || v === undefined ? '—' : `${v}${unit}`);

    const ADVICE_TONE = {
        warn: ['border-amber-300 bg-amber-50 text-amber-900', 'alert'],
        good: ['border-emerald-300 bg-emerald-50 text-emerald-900', 'check'],
        info: ['border-sky-200 bg-sky-50 text-sky-900', 'bulb'],
        insufficient: ['border-slate-200 bg-slate-50 text-slate-500', 'minus'],
    };
    function adviceLine(a) {
        if (!a) return '';
        const [cls, ic] = ADVICE_TONE[a.level] || ADVICE_TONE.info;
        return `<p class="flex items-start gap-1.5 text-xs sm:text-sm rounded border px-2.5 py-2 ${cls}" data-advice="${esc(a.chart)}">${icon(ic, 'w-4 h-4 mt-0.5')}<span class="break-words min-w-0">${esc(a.text)}</span></p>`;
    }
    function card(title, body, advice) {
        return `<section class="rounded border border-slate-200 bg-white p-3 sm:p-4 space-y-3 min-w-0">
            <h3 class="font-bold text-slate-900 text-sm">${esc(title)}</h3>${body}${adviceLine(advice)}</section>`;
    }
    // 橫向長條：[{label, value, note}]
    function hbars(rows, { max, unit = '', tone = 'bg-ukn-700', mark } = {}) {
        if (!rows.length) return '<p class="text-xs text-slate-500">沒有資料</p>';
        const top = max || Math.max(...rows.map(r => r.value || 0), 1);
        return `<div class="space-y-1.5">${rows.map(r => `
            <div class="text-xs min-w-0">
                <div class="flex justify-between gap-2"><span class="text-slate-700 truncate min-w-0">${esc(r.label)}</span><span class="text-slate-900 font-semibold whitespace-nowrap">${fmt(r.value, unit)}${r.note ? `<span class="text-slate-400 font-normal"> ${esc(r.note)}</span>` : ''}</span></div>
                <div class="relative h-2 rounded bg-slate-100 mt-0.5">
                    <div class="h-2 rounded ${r.tone || tone}" style="width:${Math.min(100, ((r.value || 0) / top) * 100).toFixed(1)}%"></div>
                    ${mark !== undefined ? `<div class="absolute -top-0.5 h-3 w-0.5 bg-rose-500" style="left:${Math.min(100, (mark / top) * 100).toFixed(1)}%" title="全部平均"></div>` : ''}
                </div>
            </div>`).join('')}</div>`;
    }
    // 直條 (每週件數)
    function vbars(points) {
        const top = Math.max(...points.map(p => p.value), 1);
        return `<div class="flex items-end gap-1 h-28 border-b border-slate-200">${points.map((p, i) => `
            <div class="flex-1 min-w-0 flex flex-col items-center justify-end h-full" title="${esc(p.label)}：${p.value} 件">
                <span class="text-[10px] text-slate-600">${p.value}</span>
                <div class="w-full rounded-t ${i === points.length - 1 ? 'bg-accent-500' : 'bg-ukn-600'}" style="height:${(p.value / top * 85).toFixed(1)}%"></div>
            </div>`).join('')}</div>
            <div class="flex gap-1 mt-1">${points.map((p, i) => `<span class="flex-1 min-w-0 text-center text-[10px] text-slate-500 whitespace-nowrap ${(points.length - 1 - i) % 2 ? 'max-sm:invisible' : ''}">${esc(p.label)}</span>`).join('')}</div>`;
    }
    // 折線 (滿意度趨勢)，SVG viewBox 跟著寬度縮放
    function line(points, { min = 1, max = 5, width = 320 } = {}) {
        const pts = points.map((p, i) => ({ ...p, i })).filter(p => p.value !== null && p.value !== undefined);
        if (pts.length < 2) return '<p class="text-xs text-slate-500">評分太少，還畫不出趨勢</p>';
        const W = Math.max(260, Math.min(560, Math.round(width))), H = 130, pad = 20, n = points.length;
        const every = W < 420 ? 2 : 1;
        const x = i => pad + (W - pad * 2) * (n === 1 ? 0.5 : i / (n - 1));
        const y = v => H - pad - (H - pad * 2) * ((v - min) / (max - min));
        const path = pts.map((p, k) => `${k ? 'L' : 'M'}${x(p.i).toFixed(1)},${y(p.value).toFixed(1)}`).join(' ');
        return `<svg viewBox="0 0 ${W} ${H}" class="w-full h-auto" role="img" aria-label="每週滿意度">
            ${[1, 3, 5].map(v => `<line x1="${pad}" x2="${W - pad}" y1="${y(v)}" y2="${y(v)}" stroke="#e2e8f0"/><text x="2" y="${y(v) + 4}" font-size="11" fill="#64748b">${v}</text>`).join('')}
            <path d="${path}" fill="none" stroke="#1d4f91" stroke-width="2"/>
            ${pts.map(p => `<circle cx="${x(p.i).toFixed(1)}" cy="${y(p.value).toFixed(1)}" r="3" fill="#1d4f91"><title>${esc(p.label)}：${p.value} 分（${p.n} 筆）</title></circle>`).join('')}
            ${points.map((p, i) => (n - 1 - i) % every ? '' : `<text x="${x(i).toFixed(1)}" y="${H - 3}" font-size="11" text-anchor="middle" fill="#64748b">${esc(p.label)}</text>`).join('')}
        </svg>`;
    }

    const state = { period: 'month', office: '', type: '' };
    async function mount(el) {
        if (!el) return;
        el.innerHTML = '<p class="text-xs text-slate-500">載入統計中…</p>';
        const q = new URLSearchParams({ period: state.period, office: state.office, type: state.type });
        let data;
        try {
            const res = await fetch(`/api/insights/summary?${q}`, { credentials: 'same-origin' });
            const body = await res.json().catch(() => ({}));
            if (!res.ok) throw new Error(body.message || '暫時無法載入統計');
            data = body.data;
        } catch (e) { el.innerHTML = `<p class="text-sm text-rose-700">${esc(e.message)}</p>`; return; }
        const s = data.stats, k = s.kpi, adv = data.advice;
        const seg = (v, label) => `<button type="button" data-period="${v}" class="px-3 py-1.5 text-xs font-semibold ${state.period === v ? 'bg-ukn-800 text-white' : 'bg-white text-slate-700 hover:bg-slate-50'}">${label}</button>`;
        const select = (name, items, value, all) => `<select data-filter="${name}" class="border border-slate-300 rounded px-2 py-1.5 text-xs bg-white max-w-full min-w-0">
            <option value="">${all}</option>${items.map(o => `<option ${o === value ? 'selected' : ''}>${esc(o)}</option>`).join('')}</select>`;
        const kpi = (label, value, sub, tone = '') => `<div class="rounded border border-slate-200 bg-white p-3 min-w-0">
            <div class="text-[11px] text-slate-500">${esc(label)}</div><div class="text-xl font-bold ${tone || 'text-slate-900'}">${value}</div>
            <div class="text-[11px] text-slate-500 truncate">${sub}</div></div>`;
        const typeRows = s.by_type.filter(r => r.submitted || r.pending);

        el.innerHTML = `
            <div class="space-y-4 min-w-0">
                <div class="flex flex-wrap items-center gap-2">
                    <div class="inline-flex rounded border border-slate-300 overflow-hidden">${seg('week', '本週')}${seg('month', '本月')}${seg('semester', '本學期')}</div>
                    ${select('office', data.options.offices, state.office, '全部單位')}
                    ${select('type', data.options.types, state.type, '全部申請')}
                    <a href="/api/insights/export.csv?${q}" class="inline-flex items-center gap-1 text-xs border border-slate-300 rounded px-2.5 py-1.5 hover:border-ukn-500 bg-white">${icon('download', 'w-3.5 h-3.5')}匯出 CSV</a>
                </div>
                <div class="flex flex-wrap items-center gap-2 text-[11px] text-slate-500">
                    <span>範圍：${esc(data.scope)}</span><span>${esc(s.start)} ～ ${esc(s.today)}</span>
                    ${data.demo ? '<span class="rounded border border-amber-300 bg-amber-50 text-amber-800 px-1.5">含展示資料</span>' : ''}
                </div>
                <div class="grid grid-cols-2 lg:grid-cols-3 xl:grid-cols-6 gap-2">
                    ${kpi(`${s.period_label}申請`, fmt(k.submitted), `審完 ${k.finished_n} 件`)}
                    ${kpi('目前待審', fmt(k.pending), `逾 7 天 ${k.overdue} 件`, k.overdue ? 'text-rose-700' : '')}
                    ${kpi('平均審核', fmt(k.avg_days, ' 天'), '送出到審完')}
                    ${kpi('退件率', fmt(k.reject_rate, '%'), `${k.rejected} 件退件`)}
                    ${kpi('滿意度', fmt(k.rating_avg), `${k.rating_n} 筆評分`)}
                    ${kpi('問題反映處理率', fmt(k.issues_handled_rate, '%'), `${k.issues} 件反映`)}
                </div>
                <div class="grid grid-cols-1 lg:grid-cols-2 gap-3">
                    ${card('每週申請件數（近 8 週）', vbars(s.weekly.map(w => ({ label: w.label, value: w.submitted }))), adv.volume)}
                    ${card('平均審核天數', hbars(typeRows.filter(r => r.avg_days !== null).sort((a, b) => b.avg_days - a.avg_days).slice(0, 8)
                        .map(r => ({ label: r.type, value: r.avg_days, note: `${r.finished_n} 件`, tone: k.avg_days !== null && r.avg_days - k.avg_days >= 3 ? 'bg-rose-500' : '' })), { unit: ' 天', mark: k.avg_days ?? undefined }), adv.speed)}
                    ${card('待審與逾期', hbars([{ label: '上週', value: s.backlog.week_ago, tone: 'bg-slate-400' }, { label: '本週', value: s.backlog.now }], { unit: ' 件' })
                        + hbars(typeRows.filter(r => r.overdue).map(r => ({ label: `逾 7 天：${r.type}`, value: r.overdue, tone: 'bg-rose-500' })), { unit: ' 件' }).replace('<p class="text-xs text-slate-500">沒有資料</p>', ''), adv.backlog)}
                    ${card('退件原因前 5 名', hbars(s.reject_reasons.map(r => ({ label: r.tag, value: r.count, note: `${r.pct}%`, tone: 'bg-rose-500' })), { unit: ' 件' }), adv.reject)}
                    ${card('滿意度趨勢（每週平均）', line(s.weekly.map(w => ({ label: w.label, value: w.rating_avg, n: w.rating_n })), { width: el.clientWidth < 1024 ? el.clientWidth - 40 : (el.clientWidth - 12) / 2 - 40 }), adv.satisfaction)}
                    ${card('問題反映處理狀況', hbars(Object.entries(s.issues.by_status).map(([st, n]) => ({ label: st, value: n, tone: st === '已處理' ? 'bg-emerald-600' : st === '處理中' ? 'bg-sky-500' : 'bg-amber-500' })), { unit: ' 件', max: Math.max(s.issues.total, 1) }), adv.issues)}
                    ${card('專題審查完成率（資管科專題審查系統）', hbars(s.projects.map(p => ({ label: `${p.stage}${p.is_due ? '' : '（未到期）'}`, value: p.rate, note: `${p.done}/${p.total} 組`, tone: p.is_due ? (p.rate < 80 ? 'bg-amber-500' : 'bg-emerald-600') : 'bg-slate-400' })), { unit: '%', max: 100 })
                        + `<div class="flex flex-wrap items-center gap-1.5 text-xs"><span class="text-slate-500">公告結果給全部組員：</span>${[['proposal', '初審'], ['recheck', '複評'], ['midterm', '期中'], ['final', '期末']].map(([k, n]) => `<button type="button" onclick="Insights.announceProject('${k}', '${n}')" class="border border-ukn-700 text-ukn-700 hover:bg-ukn-50 rounded px-2 py-1 font-semibold">公告${n}</button>`).join('')}</div>`, adv.projects)}
                </div>
                <section class="rounded border border-slate-200 bg-white p-3 sm:p-4 space-y-2 min-w-0">
                    <h3 class="font-bold text-slate-900 text-sm">各類申請統計（${esc(s.period_label)}）</h3>
                    <ul class="sm:hidden space-y-2">${typeRows.map(r => `
                        <li class="rounded border border-slate-200 p-2.5">
                            <div class="text-sm font-semibold text-slate-900 break-words">${esc(r.type)}</div>
                            <div class="text-[11px] text-slate-500 break-words">${esc(r.office)}</div>
                            <dl class="grid grid-cols-3 gap-x-2 gap-y-1.5 mt-2 text-xs">
                                ${[['件數', r.submitted], ['退件率', fmt(r.reject_rate, '%')], ['平均天數', fmt(r.avg_days)], ['待審', r.pending], ['逾 7 天', r.overdue, r.overdue ? 'text-rose-700' : ''], ['滿意度', fmt(r.rating_avg)]]
                                    .map(([t, v, c]) => `<div><dt class="text-[10px] text-slate-500">${t}</dt><dd class="font-semibold ${c || 'text-slate-900'}">${v}</dd></div>`).join('')}
                            </dl>
                        </li>`).join('') || '<li class="py-4 text-center text-xs text-slate-500">沒有資料</li>'}</ul>
                    <div class="hidden sm:block overflow-x-auto">
                        <table class="min-w-[40rem] w-full text-xs">
                            <thead><tr class="text-left text-slate-500 border-b border-slate-200">
                                <th class="py-1.5 pr-2 font-semibold">申請類型</th><th class="py-1.5 pr-2 font-semibold">單位</th>
                                <th class="py-1.5 pr-2 font-semibold text-right">件數</th><th class="py-1.5 pr-2 font-semibold text-right">退件率</th>
                                <th class="py-1.5 pr-2 font-semibold text-right">平均天數</th><th class="py-1.5 pr-2 font-semibold text-right">待審</th>
                                <th class="py-1.5 pr-2 font-semibold text-right">逾 7 天</th><th class="py-1.5 font-semibold text-right">滿意度</th></tr></thead>
                            <tbody>${typeRows.map(r => `<tr class="border-b border-slate-100">
                                <td class="py-1.5 pr-2 text-slate-800">${esc(r.type)}</td><td class="py-1.5 pr-2 text-slate-500">${esc(r.office)}</td>
                                <td class="py-1.5 pr-2 text-right">${r.submitted}</td><td class="py-1.5 pr-2 text-right">${fmt(r.reject_rate, '%')}</td>
                                <td class="py-1.5 pr-2 text-right">${fmt(r.avg_days)}</td><td class="py-1.5 pr-2 text-right">${r.pending}</td>
                                <td class="py-1.5 pr-2 text-right ${r.overdue ? 'text-rose-700 font-semibold' : ''}">${r.overdue}</td>
                                <td class="py-1.5 text-right">${fmt(r.rating_avg)}</td></tr>`).join('') || '<tr><td colspan="8" class="py-4 text-center text-slate-500">沒有資料</td></tr>'}</tbody>
                        </table>
                    </div>
                </section>
            </div>`;
        el.querySelectorAll('[data-period]').forEach(b => b.onclick = () => { state.period = b.dataset.period; mount(el); });
        el.querySelectorAll('[data-filter]').forEach(sel => sel.onchange = () => { state[sel.dataset.filter] = sel.value; mount(el); });
    }

    // 專題各階段結果公告 (通知全部組員；通過名單在「專題審查與實習」頁)
    async function announceProject(stage, name) {
        if (!confirm(`要公告專題「${name}」結果，通知全部組員嗎？`)) return;
        // 行政後台 (staff-admin.html) 沒有 campus-shell.js 的 api／toast，這裡自己 fetch
        const say = (msg, bad) => (typeof toast === 'function' ? toast(msg, bad ? 'error' : 'ok') : alert(msg));
        try {
            const r = await fetch('/api/projects/results/announce', { method: 'POST', credentials: 'same-origin', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ stage }) });
            const data = await r.json().catch(() => ({}));
            say(data.message || (r.ok ? '已公告' : '公告失敗'), !r.ok);
        } catch (e) { say('公告失敗，請稍後再試', true); }
    }

    window.Insights = { mount, announceProject };
    if (typeof tabLoaders !== 'undefined') tabLoaders['tab-insights'] = () => mount(document.getElementById('insightsBody'));
})();
