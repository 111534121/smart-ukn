// ③個人學習：學習指標、落點分析、二技升學建議 (後端 learning 套件)
// 學生看自己的，家長看綁定的孩子；老師在「落點分析」看導師班的分布 (只有人數與區間)

const LEARN_NO_DATA = '資料不足';

function learnCard(title, inner, advice) {
    return `<div class="rounded border border-slate-200 p-4 space-y-3 min-w-0">
        <h3 class="font-bold text-slate-900">${escapeHtml(title)}</h3>
        ${inner}
        ${advice ? `<p class="text-sm text-ukn-900 bg-ukn-50 border border-ukn-100 rounded px-3 py-2">${escapeHtml(advice)}</p>` : ''}
    </div>`;
}

function learnLoginGate(body) {
    if (!isLoggedIn()) { body.innerHTML = loginPrompt('登入學生或家長帳號即可查看。'); return false; }
    if (!['學生', '家長'].includes(currentUser.role)) { body.innerHTML = '<div class="text-sm text-slate-500">這一頁給學生和家長看。</div>'; return false; }
    return true;
}

// 進度條：已修 / 要求 (單一色相，圓角端點)
function learnBar(earned, required) {
    const pct = required ? Math.min(100, earned / required * 100) : 0;
    return `<div class="h-2 rounded bg-slate-100 overflow-hidden" role="img" aria-label="${earned} / ${required} 學分"><div class="h-full rounded bg-ukn-700" style="width:${pct}%"></div></div>`;
}

// 各學期平均趨勢：單一數列的折線 (2px 線、8px 點)，滑過或點一下顯示數值；下方可展開表格
function learnTrendChart(points) {
    // 手機窄螢幕用較小的畫布 (字才不會被縮到看不清楚)；學期多時 x 軸隔一個標一次
    const narrow = (document.getElementById('indicatorsBody')?.clientWidth || 600) < 480;
    const W = narrow ? 340 : 560, H = narrow ? 190 : 200, L = 30, R = 22, T = 18, B = 30;
    const every = points.length > (narrow ? 5 : 8) ? 2 : 1;
    const vals = points.map(p => p.average);
    const lo = Math.max(0, Math.floor((Math.min(...vals) - 5) / 10) * 10), hi = Math.min(100, Math.ceil((Math.max(...vals) + 5) / 10) * 10);
    const x = i => L + (points.length === 1 ? (W - L - R) / 2 : i * (W - L - R) / (points.length - 1));
    const y = v => T + (hi - v) / (hi - lo || 1) * (H - T - B);
    const ticks = [];
    for (let v = lo; v <= hi; v += 10) ticks.push(v);
    const path = points.map((p, i) => `${i ? 'L' : 'M'}${x(i).toFixed(1)},${y(p.average).toFixed(1)}`).join(' ');
    return `<div class="relative" data-trend>
        <svg viewBox="0 0 ${W} ${H}" class="w-full h-auto" role="img" aria-label="各學期平均成績趨勢">
            ${ticks.map(v => `<line x1="${L}" x2="${W - R}" y1="${y(v)}" y2="${y(v)}" stroke="#e2e8f0" stroke-width="1"/><text x="${L - 6}" y="${y(v) + 4}" text-anchor="end" font-size="11" fill="#64748b">${v}</text>`).join('')}
            <path d="${path}" fill="none" stroke="#003c9d" stroke-width="2" stroke-linejoin="round" stroke-linecap="round"/>
            ${points.map((p, i) => `<g><circle cx="${x(i)}" cy="${y(p.average)}" r="4" fill="#003c9d" stroke="#fff" stroke-width="2"/>
                <rect x="${x(i) - 16}" y="${T}" width="32" height="${H - T - B}" fill="transparent" tabindex="0" aria-label="${escapeHtml(p.label || p.semester)} 平均 ${p.average} 分"
                    onmouseenter="learnTip(this, '${escapeHtml(p.label || p.semester)}', ${p.average}, ${p.credits})" onfocus="learnTip(this, '${escapeHtml(p.label || p.semester)}', ${p.average}, ${p.credits})" onclick="learnTip(this, '${escapeHtml(p.label || p.semester)}', ${p.average}, ${p.credits})" onmouseleave="learnTip(null)"/>
                ${(points.length - 1 - i) % every === 0 ? `<text x="${x(i)}" y="${H - 10}" text-anchor="middle" font-size="11" fill="#64748b">${escapeHtml(p.label || p.semester)}</text>` : ''}</g>`).join('')}
            ${(() => { const i = points.length - 1, p = points[i]; return `<text x="${Math.min(x(i), W - R - 4)}" y="${y(p.average) - 10}" text-anchor="end" font-size="12" font-weight="700" fill="#0f172a">${p.average}</text>`; })()}
        </svg>
        <div data-tip class="hidden absolute pointer-events-none bg-slate-900 text-white text-xs rounded px-2 py-1 whitespace-nowrap"></div>
    </div>
    <details class="text-xs"><summary class="cursor-pointer text-slate-600">用表格看</summary>
        <table class="mt-2 w-full text-left"><thead><tr class="text-slate-500"><th class="py-1">學期</th><th>平均</th><th>採計學分</th></tr></thead>
        <tbody>${points.map(p => `<tr class="border-t border-slate-100"><td class="py-1">${escapeHtml(p.label || p.semester)}</td><td>${p.average}</td><td>${p.credits}</td></tr>`).join('')}</tbody></table></details>`;
}

function learnTip(el, sem, avg, credits) {
    document.querySelectorAll('[data-trend] [data-tip]').forEach(t => t.classList.add('hidden'));
    if (!el) return;
    const wrap = el.closest('[data-trend]'), tip = wrap.querySelector('[data-tip]');
    const box = wrap.getBoundingClientRect(), r = el.getBoundingClientRect();
    tip.textContent = `${sem}：平均 ${avg} 分（${credits} 學分）`;
    tip.classList.remove('hidden');
    const left = Math.max(0, Math.min(box.width - tip.offsetWidth, r.left - box.left + r.width / 2 - tip.offsetWidth / 2));
    tip.style.left = `${left}px`;
    tip.style.top = '0px';
}

// ---------- 學習指標 ----------

async function loadIndicators() {
    const body = document.getElementById('indicatorsBody');
    if (!learnLoginGate(body)) return;
    body.innerHTML = skeletonHtml('cards', 3);
    let r;
    try { r = await api('/api/learning/indicators'); } catch (e) { body.innerHTML = `<div class="text-sm text-rose-700">${escapeHtml(e.message)}</div>`; return; }
    document.getElementById('indicatorsWho').textContent = `${r.student.full_name}（${r.student.class_name || ''}）`;
    const g = r.graduation, t = r.trend, w = r.warnings;
    const grad = !g.available ? `<div class="text-sm text-slate-500">${LEARN_NO_DATA}</div>` : `
        <div class="flex items-end gap-2"><span class="text-3xl font-bold text-ukn-800">${g.earned}</span><span class="text-sm text-slate-500 pb-1">/ ${g.threshold} 學分${g.remaining ? `，還差 ${g.remaining}` : ''}</span></div>
        ${learnBar(g.earned, g.threshold)}
        ${g.categories.length ? `<ul class="space-y-2.5">${g.categories.map(c => `<li class="space-y-1">
            <div class="flex justify-between gap-2 text-xs"><span class="font-semibold text-slate-800">${escapeHtml(c.category)}</span><span class="text-slate-600 shrink-0">${c.earned} / ${c.required}${c.remaining ? `<b class="text-amber-800">（差 ${c.remaining}）</b>` : ' ✓'}</span></div>
            ${learnBar(c.earned, c.required)}</li>`).join('')}</ul>` : `<div class="text-xs text-slate-500">${escapeHtml(g.category_note || '')}</div>`}`;
    const trend = !t.available ? `<div class="text-sm text-slate-500">${LEARN_NO_DATA}（至少要有兩個學期的成績）</div>` : learnTrendChart(t.points);
    // 暑修／重補修不是一個學期，不算進學期平均，另外列在趨勢圖下面
    const summer = (t.summer || []).length ? `<div class="mt-3 rounded border border-slate-200 bg-slate-50 px-3 py-2 text-xs text-slate-700" data-summer-terms>
        <div class="font-semibold text-slate-800">暑修／重補修成績（不算進學期平均）</div>
        <ul class="mt-1 space-y-0.5">${t.summer.map(s => s.courses.map(c => `<li class="flex justify-between gap-2"><span>${escapeHtml(s.label)}　${escapeHtml(c.course_name)}</span><span class="shrink-0 font-semibold">${c.score} 分</span></li>`).join('')).join('')}</ul>
        <div class="mt-1 text-slate-500">暑修是在暑假補修的課，不是一個學期，所以上面的學期平均只算上、下學期。</div></div>` : '';
    const warn = !w.available ? `<div class="text-sm text-slate-500">${LEARN_NO_DATA}</div>` : w.items.length ? `<ul class="space-y-2">${w.items.map(i => `
        <li class="rounded border ${i.kind === '缺曠' ? 'border-amber-300 bg-amber-50' : 'border-rose-200 bg-rose-50'} px-3 py-2 text-sm">
            <div class="font-semibold text-slate-900"><span class="text-[11px] font-bold border rounded px-1 mr-1">${escapeHtml(i.kind)}</span>${escapeHtml(i.title)}</div>
            <div class="text-xs text-slate-700 mt-0.5">${escapeHtml(i.advice)}</div></li>`).join('')}</ul>` : '<div class="text-sm text-emerald-700">沒有擋修或扣考風險。</div>';
    body.innerHTML = `<div class="grid grid-cols-1 lg:grid-cols-2 gap-4">
        ${learnCard('畢業進度', grad, g.advice !== LEARN_NO_DATA ? g.advice : '')}
        ${learnCard('各學期平均成績', trend + summer, t.available ? t.advice : '')}
    </div>
    ${learnCard('預警', warn, w.available ? w.advice : '')}`;
}

// ---------- 落點分析 ----------

function placementTile(p) {
    if (!p.available) return `<div class="rounded border border-slate-200 p-4"><div class="text-xs text-slate-500">${escapeHtml(p.scope || '')}</div><div class="text-lg font-bold text-slate-500 mt-1">${escapeHtml(p.status)}</div>${p.count != null ? `<div class="text-[11px] text-slate-400">有成績的 ${p.count} 人，少於 5 人不計算</div>` : ''}</div>`;
    return `<div class="rounded border border-slate-200 p-4"><div class="text-xs text-slate-500">${escapeHtml(p.scope)}</div>
        <div class="flex items-baseline gap-2 mt-1"><span class="text-3xl font-bold text-ukn-800">${escapeHtml(p.band)}</span><span class="text-sm text-slate-600">PR ${p.pr}</span></div>
        ${p.pr_note ? `<div class="text-xs text-slate-700 mt-0.5" data-pr-note>${escapeHtml(p.pr_note)}</div>` : ''}
        <div class="text-[11px] text-slate-400">共 ${p.count} 人比較</div></div>`;
}

// 錄音17 老師意見：各科分「高於班平均 (綠)」「低於班平均 (紅)」兩塊，上面可切「全部」/ 只看一塊
let placementView = 'all';
let placementLast = null;
const PLACEMENT_GROUPS = [
    ['above', '高於班平均', 'border-emerald-300 bg-emerald-50', 'text-emerald-800', 'bg-emerald-600'],
    ['below', '低於班平均', 'border-rose-300 bg-rose-50', 'text-rose-800', 'bg-rose-600'],
];

function placementCourseFilter(avail) {
    const n = key => avail.filter(c => c.group === key).length;
    const chip = (key, label, count, dot) => `<button type="button" data-placement-view="${key}" aria-pressed="${placementView === key}" onclick="setPlacementView('${key}')"
        class="inline-flex items-center gap-1.5 rounded-full border px-3 py-1.5 text-xs font-semibold ${placementView === key ? 'border-ukn-700 bg-ukn-800 text-white' : 'border-slate-300 text-slate-700 hover:border-ukn-500'}">
        ${dot ? `<span class="w-2 h-2 rounded-full ${dot}" aria-hidden="true"></span>` : ''}${label}<span class="opacity-80">${count}</span></button>`;
    return `<div class="flex flex-wrap gap-2" role="group" aria-label="篩選各科落點">
        ${chip('all', '全部', avail.length, '')}
        ${PLACEMENT_GROUPS.map(([key, label, , , dot]) => chip(key, label, n(key), dot)).join('')}</div>`;
}

function placementCourseBlocks(avail) {
    return `<div class="grid grid-cols-1 ${placementView === 'all' ? 'md:grid-cols-2' : ''} gap-3">${PLACEMENT_GROUPS
        .filter(([key]) => placementView === 'all' || placementView === key)
        .map(([key, label, box, text]) => {
            const rows = avail.filter(c => c.group === key);
            return `<section data-placement-group="${key}" class="rounded border ${box} min-w-0">
                <h4 class="px-3 pt-2.5 pb-1 text-sm font-bold ${text}">${label}（${rows.length} 科）</h4>
                ${rows.length ? `<ul class="divide-y divide-slate-200/70">${rows.map(c => `
                    <li class="px-3 py-2 flex items-center justify-between gap-2 text-sm"><span class="min-w-0 truncate text-slate-800">${escapeHtml(c.course_name)}</span>
                    <span class="shrink-0 font-semibold ${text}">${c.diff === 0 ? '和班平均一樣' : `${c.diff > 0 ? '高' : '低'} ${Math.abs(c.diff)} 分`}</span></li>`).join('')}</ul>`
                    : `<p class="px-3 pb-3 text-xs text-slate-600">沒有${label}的科目</p>`}
            </section>`;
        }).join('')}</div>`;
}

function setPlacementView(view) {
    if (!['all', 'above', 'below'].includes(view)) return;
    placementView = view;
    if (placementLast) renderPlacement(placementLast);   // 切換篩選不用重抓資料
    else loadPlacement();
}

async function loadPlacement() {
    const body = document.getElementById('placementBody');
    if (isLoggedIn() && currentUser.role === '老師') return loadClassDistribution(body);
    if (!learnLoginGate(body)) return;
    body.innerHTML = skeletonHtml('cards', 3);
    let r;
    try { r = await api('/api/learning/placement'); } catch (e) { body.innerHTML = `<div class="text-sm text-rose-700">${escapeHtml(e.message)}</div>`; return; }
    placementLast = r;
    renderPlacement(r);
}

function renderPlacement(r) {
    const body = document.getElementById('placementBody');
    const avail = r.courses.filter(c => c.available), few = r.courses.length - avail.length;
    body.innerHTML = `
        <div class="text-xs text-slate-500">比較依據：${escapeHtml(r.metric)}${r.my_value != null ? `，你的是 ${r.my_value}` : ''}</div>
        <div class="grid grid-cols-1 sm:grid-cols-2 gap-3">${placementTile(r.class)}${placementTile(r.dept)}</div>
        <div class="space-y-2" data-course-placement>
            <h3 class="font-bold text-slate-900">各科在班上的落點</h3>
            ${avail.length ? placementCourseFilter(avail) + placementCourseBlocks(avail) : ''}
            ${few ? `<div class="text-xs text-slate-500">${few} 科班上有成績的人數少於 5 人，顯示「人數不足」不計算。</div>` : ''}
            ${!r.courses.length ? `<div class="text-sm text-slate-500">${LEARN_NO_DATA}</div>` : ''}
        </div>`;
}

async function loadClassDistribution(body) {
    document.getElementById('placementTitle').textContent = '導師班成績分布';
    let r;
    try { r = await api('/api/learning/placement/class'); } catch (e) { body.innerHTML = `<div class="text-sm text-rose-700">${escapeHtml(e.message)}</div>`; return; }
    if (!r.available) { body.innerHTML = `<div class="text-sm text-slate-500">${escapeHtml(r.class_name)}：${escapeHtml(r.state)}（有成績的 ${r.count} 人）</div>`; return; }
    const max = Math.max(...r.buckets.map(b => b.count), 1);
    body.innerHTML = `
        <div class="text-sm text-slate-700">${escapeHtml(r.class_name)}：${r.count} 人，平均 ${r.average}（${escapeHtml(r.metric)}）</div>
        <ul class="space-y-2">${r.buckets.map(b => `<li class="grid grid-cols-[4.5rem_1fr_2rem] items-center gap-2 text-xs">
            <span class="text-slate-600">${escapeHtml(b.range)}</span>
            <span class="h-4 rounded bg-slate-100 overflow-hidden" title="${b.count} 人"><span class="block h-full rounded bg-ukn-700" style="width:${b.count / max * 100}%"></span></span>
            <span class="text-right font-semibold text-slate-800">${b.count}</span></li>`).join('')}</ul>
        <p class="text-[11px] text-slate-400">只顯示人數，不顯示個人排名。</p>`;
}

// ---------- 二技升學建議 ----------

const TWOTECH_TONE = { '已具備': 'text-emerald-700', '進行中': 'text-sky-700', '可加強': 'text-amber-800', '還缺': 'text-rose-700', '要準備': 'text-amber-800', '資料不足': 'text-slate-500', '人數不足': 'text-slate-500' };

async function loadTwotech() {
    const body = document.getElementById('twotechBody');
    if (!learnLoginGate(body)) return;
    body.innerHTML = skeletonHtml('cards', 3);
    let r;
    try { r = await api('/api/learning/twotech'); } catch (e) { body.innerHTML = `<div class="text-sm text-rose-700">${escapeHtml(e.message)}</div>`; return; }
    document.getElementById('twotechNote').textContent = r.disclaimer;
    // 12/27 每張校系卡原本都列同樣的「歷年成績／證照／競賽／專題」(6 校重複 6 次)：
    // 每一張卡都有、內容一樣的項目抽到上方「你的準備狀況」寫一次，卡片只列這間學校特有的
    const allCards = [...(r.skill_cards || []), ...(r.cards || [])];
    const checkKey = k => [k.need, k.status, k.have || '', k.todo].join('|');
    const common = allCards.length > 1
        ? (allCards[0].checks || []).filter(k => allCards.every(c => (c.checks || []).some(x => checkKey(x) === checkKey(k))))
        : [];
    const commonKeys = new Set(common.map(checkKey));
    const checkLi = k => `<li class="rounded bg-slate-50 px-2.5 py-1.5 text-xs">
                <div class="flex justify-between gap-2"><span class="font-semibold text-slate-800">${escapeHtml(k.need)}</span><span class="shrink-0 font-bold ${TWOTECH_TONE[k.status] || ''}">${escapeHtml(k.status)}</span></div>
                ${k.have ? `<div class="text-slate-600 break-words">你有：${escapeHtml(k.have)}</div>` : ''}
                <div class="text-slate-700">建議：${escapeHtml(k.todo)}</div></li>`;
    const card = c => {
        const own = (c.checks || []).filter(k => !commonKeys.has(checkKey(k)));
        return `
        <article class="rounded border ${c.backup ? 'border-dashed border-slate-300' : 'border-slate-200'} p-4 space-y-3 min-w-0">
            <div class="flex flex-wrap items-start justify-between gap-2">
                <div class="min-w-0"><h3 class="font-bold text-slate-900">${escapeHtml(c.school)}</h3><div class="text-sm text-slate-700">${escapeHtml(c.dept)}</div></div>
                <span class="shrink-0 text-[11px] font-semibold border border-slate-300 rounded px-1.5 py-0.5">${escapeHtml(c.channel)}${c.backup ? '・備案' : ''}</span>
            </div>
            <dl class="grid grid-cols-[5rem_1fr] gap-x-2 gap-y-1 text-xs">
                <dt class="text-slate-500">名額</dt><dd>${escapeHtml(c.quota)}</dd>
                ${c.category ? `<dt class="text-slate-500">招生類別</dt><dd>${escapeHtml(c.category)}</dd>` : ''}
                <dt class="text-slate-500">二技統測</dt><dd>${escapeHtml(c.exam_share)}${c.exam_weights ? `（${escapeHtml(c.exam_weights)}）` : ''}${c.exam_weights_note ? `<br><span class="text-slate-500">${escapeHtml(c.exam_weights_note)}</span>` : ''}<br><span class="text-slate-600">${escapeHtml(c.exam_required)}</span></dd>
                ${c.requirement ? `<dt class="text-slate-500">報名資格</dt><dd>${escapeHtml(c.requirement)}</dd>` : ''}
                <dt class="text-slate-500">${c.review_share ? '書審' : '甄審方式'}</dt><dd>${c.review_share ? `${escapeHtml(c.review_share)}：` : ''}${escapeHtml(c.review_focus)}</dd>
                ${c.must_submit ? `<dt class="text-slate-500">必繳資料</dt><dd>${c.must_submit.map(escapeHtml).join('、')}</dd>` : ''}
                <dt class="text-slate-500">報考限制</dt><dd>${escapeHtml(c.limits)}</dd>
            </dl>
            ${own.length ? `<ul class="space-y-1.5">${own.map(checkLi).join('')}</ul>` : ''}
            ${common.length ? `<div class="text-[11px] text-slate-500">共通準備項目見上方「你的準備狀況」。</div>` : ''}
            ${c.english_heavy ? `<span class="inline-block text-[11px] font-semibold text-amber-900 bg-amber-50 border border-amber-200 rounded px-2 py-0.5" title="英文加權高，提早準備二技統測英文或英檢">英文加權高</span>` : ''}
            <a href="${escapeHtml(c.url)}" target="_blank" rel="noopener noreferrer" class="inline-block text-xs font-semibold text-ukn-700 hover:underline">看簡章 ↗</a>
        </article>`;
    };
    const englishHeavy = allCards.some(c => c.english_heavy);
    const tl = r.timeline.map(t => `<li class="flex items-center justify-between gap-2 text-sm ${t.past ? 'text-slate-400' : ''}">
        <span class="min-w-0">${escapeHtml(t.title)}<span class="text-xs text-slate-500">（${escapeHtml(t.approx)}）</span></span>
        <span class="shrink-0 text-xs font-semibold">${t.past ? '已過' : `還有 ${t.days_left} 天`}</span></li>`).join('');
    body.innerHTML = `
        ${r.skill.text ? `<div class="rounded border ${r.skill.show ? 'border-emerald-300 bg-emerald-50 text-emerald-900' : 'border-sky-200 bg-sky-50 text-sky-900'} px-4 py-3 text-sm space-y-1">
            <div class="font-bold">${escapeHtml(r.skill.text)}</div>
            ${r.skill.show ? `<div class="text-xs">${escapeHtml(r.skill.deadline_note)}；下方有技優甄審的校系卡。</div>` : ''}</div>` : ''}
        <div class="rounded border border-slate-200 p-4 space-y-2">
            <h3 class="font-bold text-slate-900">時程</h3>
            <ul class="space-y-1.5">${tl}</ul>
            <p class="text-[11px] text-slate-500">${escapeHtml(r.timeline_note)} 時程前 2 週會出現在通知中心。</p>
        </div>
        ${common.length ? `<div class="rounded border border-slate-200 p-4 space-y-2" data-twotech-common>
            <h3 class="font-bold text-slate-900">你的準備狀況（下面各校共通）</h3>
            <ul class="grid grid-cols-1 lg:grid-cols-2 gap-1.5">${common.map(checkLi).join('')}</ul></div>` : ''}
        <div class="text-xs text-slate-700 bg-slate-50 border border-slate-200 rounded px-3 py-2">${escapeHtml(r.english_note)}${englishHeavy ? ' 卡片上標「英文加權高」的校系，請提早準備二技統測英文或英檢。' : ''}</div>
        ${r.skill_cards.length ? `<h3 class="font-bold text-slate-900">二技技優甄審（不考統測）</h3>
        <div class="grid grid-cols-1 lg:grid-cols-2 gap-4">${r.skill_cards.map(card).join('')}</div>
        <h3 class="font-bold text-slate-900">二技申請入學</h3>` : ''}
        <div class="grid grid-cols-1 lg:grid-cols-2 gap-4">${r.cards.map(card).join('')}</div>
        <div class="text-[11px] text-slate-500">${escapeHtml(r.disclaimer)} 來源：${r.sources.map(s => `<a href="${escapeHtml(s.url)}" target="_blank" rel="noopener noreferrer" class="text-ukn-700 hover:underline">${escapeHtml(s.label)}</a>`).join('、')}</div>`;
}

tabLoaders['tab-indicators'] = loadIndicators;
tabLoaders['tab-placement'] = loadPlacement;
tabLoaders['tab-twotech'] = loadTwotech;
