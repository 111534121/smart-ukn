// ①互動服務 (後端：interaction 套件)：申請內留言串、滿意度、退件原因、通知中心頁
// 學生頁 (index.html) 和後台 (staff-admin.html) 都會載入，所以自己帶跳脫、API、視窗，不依賴其他檔案。
//   Interaction.threadButton(kind, id, thread, title)  申請卡片上的「留言」按鈕 (含待補件、可評分標示)
//   Interaction.openThread(kind, id, title)            留言串視窗；申請完成後學生可在這裡評分 (只能一次)
//   Interaction.askReject(title)                       退件視窗：點選原因分類＋寫原因 (必填) → {tag, note} 或 null
//   Interaction.renderCenter(el)                       通知中心頁：依類型篩選、全部已讀、設定要收哪些、我的問題反映
//   Interaction.server / Interaction.loadServer()      伺服器端通知 (頁首鈴鐺合併用)
(function () {
    const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
    const say = (msg, tone) => (window.toast || window.showAdminToast || window._toast || (m => alert(m)))(msg, tone === 'error' ? 'error' : 'ok');

    async function call(url, opts = {}) {
        const o = { credentials: 'same-origin', ...opts };
        if (o.json !== undefined) {
            o.method = o.method || 'POST';
            o.headers = { 'Content-Type': 'application/json' };
            o.body = JSON.stringify(o.json);
            delete o.json;
        }
        const res = await fetch(url, o);
        let data = {};
        try { data = await res.json(); } catch (e) { /* 不是 JSON */ }
        if (!res.ok || data.status === 'error') {
            const err = new Error(data.message || `連線失敗 (${res.status})`);
            err.status = res.status;
            throw err;
        }
        return data;
    }

    const ICON = {
        chat: '<path d="M4 5h16v11H9l-5 4z"/><path d="M8 9h8M8 12h5"/>',
        star: '<path d="M12 3.5l2.6 5.3 5.9.9-4.3 4.1 1 5.8L12 16.9l-5.2 2.7 1-5.8-4.3-4.1 5.9-.9z"/>',
        x: '<path d="M6 6l12 12M18 6L6 18"/>',
        send: '<path d="M4 12l16-8-6 16-3-6z"/><path d="M11 14l9-10"/>',
        clip: '<path d="M8 12l6-6a3 3 0 014 4l-8 8a5 5 0 01-7-7l7-7"/>',
        bell: '<path d="M6 16v-5a6 6 0 0112 0v5l2 2H4z"/><path d="M10 20a2 2 0 004 0"/>',
        check: '<path d="M5 12l5 5 9-10"/>',
        flag: '<path d="M5 21V4"/><path d="M5 4h11l-2 4 2 4H5"/>',
        gear: '<circle cx="12" cy="12" r="3"/><path d="M12 2v3M12 19v3M2 12h3M19 12h3M4.9 4.9l2.1 2.1M17 17l2.1 2.1M4.9 19.1L7 17M17 7l2.1-2.1"/>',
    };
    const icon = (name, cls = 'w-4 h-4') => `<svg class="${cls} shrink-0" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${ICON[name] || ''}</svg>`;

    // ---------- 視窗 ----------
    let shell = null;
    function openShell(title, iconName = 'chat') {
        closeShell();
        shell = document.createElement('div');
        shell.id = 'interactionModal';
        shell.className = 'fixed inset-0 z-[80] bg-slate-900/60 flex items-end sm:items-center justify-center p-0 sm:p-4';
        shell.innerHTML = `
            <div role="dialog" aria-modal="true" class="bg-white w-full sm:max-w-lg max-h-[92vh] sm:rounded rounded-t-lg shadow-xl flex flex-col min-w-0">
                <div class="flex items-center gap-2 px-4 py-3 border-b border-slate-200">
                    ${icon(iconName, 'w-5 h-5 text-ukn-800')}
                    <h2 class="font-bold text-slate-900 text-sm sm:text-base truncate flex-1 min-w-0">${esc(title)}</h2>
                    <button type="button" data-close class="p-1.5 rounded hover:bg-slate-100 text-slate-500" aria-label="關閉">${icon('x', 'w-5 h-5')}</button>
                </div>
                <div data-body class="flex-1 overflow-y-auto p-4 space-y-3 min-w-0"></div>
            </div>`;
        document.body.appendChild(shell);
        shell.querySelector('[data-close]').onclick = () => closeShell(true);
        shell.addEventListener('click', e => { if (e.target === shell) closeShell(true); });
        document.body.style.overflow = 'hidden';
        return shell.querySelector('[data-body]');
    }
    function closeShell(byUser) {
        if (!shell) return;
        const el = shell, cb = el._onClose;
        shell = null;
        el.remove();
        if (!document.querySelector('#uiModal:not(.hidden)') && !document.getElementById('secureDocModal')) document.body.style.overflow = '';
        if (byUser && cb) cb();
    }
    document.addEventListener('keydown', e => { if (e.key === 'Escape' && shell) { e.stopImmediatePropagation(); closeShell(true); } }, true);

    // ---------- 申請卡片上的按鈕 ----------
    function threadButton(kind, id, thread = {}, title = '') {
        const n = Number(thread.comment_count || 0);
        const args = `'${esc(kind)}', ${Number(id)}, ${esc(JSON.stringify(String(title || '')))}`;
        return `<button type="button" onclick="Interaction.openThread(${args})" class="inline-flex items-center gap-1 text-xs border border-slate-300 rounded px-2.5 py-1 hover:border-ukn-500 text-slate-700 whitespace-nowrap">
                ${icon('chat', 'w-3.5 h-3.5')}留言${n ? ` <span class="font-bold">${n}</span>` : ''}</button>
            ${thread.need_more ? `<span class="inline-flex items-center gap-1 text-[11px] font-bold rounded border border-amber-300 bg-amber-50 text-amber-800 px-2 py-0.5 whitespace-nowrap">${icon('clip', 'w-3.5 h-3.5')}待補件</span>` : ''}`;
    }
    function rateButton(kind, id, thread = {}, title = '') {
        if (thread.rated) return `<span class="inline-flex items-center gap-1 text-[11px] text-slate-500 whitespace-nowrap">${icon('check', 'w-3.5 h-3.5')}已評分</span>`;
        const args = `'${esc(kind)}', ${Number(id)}, ${esc(JSON.stringify(String(title || '')))}`;
        return `<button type="button" onclick="Interaction.openThread(${args})" class="inline-flex items-center gap-1 text-xs border border-amber-300 bg-amber-50 text-amber-900 rounded px-2.5 py-1 hover:bg-amber-100 whitespace-nowrap">${icon('star', 'w-3.5 h-3.5')}給評分</button>`;
    }

    // ---------- 留言串 ----------
    async function openThread(kind, id, title = '') {
        const body = openShell(title ? `留言：${title}` : '留言');
        let data;
        const load = async () => { data = (await call(`/api/threads/${encodeURIComponent(kind)}/${Number(id)}`)).data; };
        try { await load(); } catch (e) { closeShell(); say(e.message, 'error'); return; }
        let stars = 0;
        let changed = false;
        shell._onClose = () => { if (changed && typeof window.onInteractionChanged === 'function') window.onInteractionChanged(kind, id); };

        const paint = () => {
            const comments = data.comments.map(c => {
                const mine = c.side === data.side;
                return `<li class="flex ${mine ? 'justify-end' : 'justify-start'}">
                    <div class="max-w-[85%] min-w-0 rounded px-3 py-2 text-sm ${c.system ? 'bg-rose-50 border border-rose-200' : mine ? 'bg-ukn-50 border border-ukn-100' : 'bg-slate-50 border border-slate-200'}">
                        <div class="text-[11px] text-slate-500 flex flex-wrap gap-x-2">
                            <span class="font-semibold text-slate-700">${esc(c.by)}</span><span>${esc(c.role)}</span><span>${esc(c.at)}</span>
                            ${c.need_more ? '<span class="text-amber-700 font-bold">待補件</span>' : ''}
                        </div>
                        <div class="text-slate-800 break-words mt-0.5">${c.text_html}</div>
                    </div></li>`;
            }).join('');
            body.innerHTML = `
                <div class="flex flex-wrap items-center gap-2 text-xs">
                    <span class="rounded border border-slate-200 bg-slate-50 px-2 py-0.5">${esc(data.status)}</span>
                    ${data.need_more ? `<span class="rounded border border-amber-300 bg-amber-50 text-amber-800 font-bold px-2 py-0.5">待補件</span>` : ''}
                </div>
                ${data.rating ? `<div class="flex items-center gap-1 text-xs text-slate-600">${stars5(data.rating.stars)}<span>${esc(data.rating.comment || '')}</span></div>` : ''}
                ${data.can_rate ? `
                    <div class="rounded border border-amber-200 bg-amber-50 p-3 space-y-2">
                        <div class="text-sm font-bold text-slate-900">這次申請滿意嗎？</div>
                        <div class="flex gap-1" role="radiogroup" aria-label="滿意度">${[1, 2, 3, 4, 5].map(i => `
                            <button type="button" data-star="${i}" role="radio" aria-checked="${i === stars}" aria-label="${i} 顆星" class="p-1 ${i <= stars ? 'text-amber-500' : 'text-slate-300'}">
                                <svg class="w-7 h-7" viewBox="0 0 24 24" fill="${i <= stars ? 'currentColor' : 'none'}" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round">${ICON.star}</svg></button>`).join('')}</div>
                        <textarea data-rate-text maxlength="300" rows="2" placeholder="想說的話（選填）" class="w-full border border-slate-300 rounded px-2 py-1.5 text-sm"></textarea>
                        <button type="button" data-rate class="bg-ukn-800 hover:bg-ukn-900 text-white text-xs font-bold rounded px-3 py-1.5 disabled:opacity-50" ${stars ? '' : 'disabled'}>送出評分</button>
                        <p class="text-[11px] text-slate-500">每張申請只能評一次</p>
                    </div>` : ''}
                <ul class="space-y-2">${comments || '<li class="text-xs text-slate-500 text-center py-4">還沒有留言</li>'}</ul>
                <form data-form class="space-y-2 border-t border-slate-100 pt-3">
                    <textarea data-text rows="2" maxlength="${data.max_length}" required placeholder="${data.side === 'reviewer' ? '例如：請補附件' : '例如：已補上'}" class="w-full border border-slate-300 rounded px-2 py-1.5 text-sm"></textarea>
                    <div class="flex flex-wrap items-center gap-2">
                        ${data.can_mark_need_more ? `<label class="inline-flex items-center gap-1.5 text-xs text-slate-700"><input type="checkbox" data-need-more class="accent-amber-600">標記待補件</label>` : ''}
                        <span data-count class="text-[11px] text-slate-400 ml-auto">0/${data.max_length}</span>
                        <button class="inline-flex items-center gap-1 bg-ukn-800 hover:bg-ukn-900 text-white text-xs font-bold rounded px-3 py-1.5">${icon('send', 'w-3.5 h-3.5')}送出</button>
                    </div>
                </form>`;
            const list = body.querySelector('ul');
            list.lastElementChild?.scrollIntoView({ block: 'nearest' });
            const text = body.querySelector('[data-text]');
            text.oninput = () => { body.querySelector('[data-count]').textContent = `${text.value.length}/${data.max_length}`; };
            body.querySelector('[data-form]').onsubmit = async e => {
                e.preventDefault();
                const value = text.value.trim();
                if (!value) { say('留言不能是空白', 'error'); return; }
                try {
                    const res = await call(`/api/threads/${encodeURIComponent(kind)}/${Number(id)}/comments`,
                        { json: { text: value, need_more: !!body.querySelector('[data-need-more]')?.checked } });
                    changed = true;
                    say(res.message);
                    await load();
                    paint();
                } catch (err) { say(err.message, 'error'); }
            };
            body.querySelectorAll('[data-star]').forEach(b => b.onclick = () => { stars = Number(b.dataset.star); const t = body.querySelector('[data-rate-text]').value; paint(); body.querySelector('[data-rate-text]').value = t; });
            const rate = body.querySelector('[data-rate]');
            if (rate) rate.onclick = async () => {
                try {
                    const res = await call(`/api/threads/${encodeURIComponent(kind)}/${Number(id)}/rating`,
                        { json: { stars, comment: body.querySelector('[data-rate-text]').value.trim() } });
                    changed = true;
                    say(res.message);
                    await load();
                    paint();
                } catch (err) { say(err.message, 'error'); }
            };
        };
        paint();
    }
    const stars5 = n => `<span class="inline-flex text-amber-500" aria-label="${Number(n)} 顆星">${[1, 2, 3, 4, 5].map(i =>
        `<svg class="w-4 h-4" viewBox="0 0 24 24" fill="${i <= n ? 'currentColor' : 'none'}" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round">${ICON.star}</svg>`).join('')}</span>`;

    // ---------- 退件原因 ----------
    const REJECT_TAGS = ['缺少附件', '資料填寫錯誤', '不符申請資格', '文件不清楚', '逾期申請', '其他'];
    function askReject(title = '', preset = '') {
        return new Promise(resolve => {
            const body = openShell(title ? `退件：${title}` : '退件', 'flag');
            let tag = '';
            let done = false;
            const finish = v => { if (done) return; done = true; closeShell(); resolve(v); };
            shell._onClose = () => { if (!done) { done = true; resolve(null); } };
            body.innerHTML = `
                <div class="text-xs font-semibold text-slate-700">原因分類</div>
                <div class="flex flex-wrap gap-1.5" data-tags>${REJECT_TAGS.map(t => `<button type="button" data-tag="${esc(t)}" class="text-xs border border-slate-300 rounded-full px-2.5 py-1">${esc(t)}</button>`).join('')}</div>
                <label class="block text-xs font-semibold text-slate-700">退件原因（學生會在留言串看到）
                    <textarea data-note rows="3" maxlength="200" class="mt-1 w-full border border-slate-300 rounded px-2 py-1.5 text-sm font-normal" placeholder="例如：缺少低收入戶證明，請補上後重新送出">${esc(preset)}</textarea></label>
                <p data-err class="text-xs text-rose-700"></p>
                <div class="flex justify-end gap-2">
                    <button type="button" data-cancel class="text-xs border border-slate-300 rounded px-3 py-1.5">取消</button>
                    <button type="button" data-ok class="text-xs bg-rose-700 hover:bg-rose-800 text-white font-bold rounded px-3 py-1.5">確定退件</button>
                </div>`;
            const paintTags = () => body.querySelectorAll('[data-tag]').forEach(b => {
                const on = b.dataset.tag === tag;
                b.className = `text-xs border rounded-full px-2.5 py-1 ${on ? 'border-rose-500 bg-rose-50 text-rose-800 font-bold' : 'border-slate-300 text-slate-700'}`;
                b.setAttribute('aria-pressed', on);
            });
            body.querySelectorAll('[data-tag]').forEach(b => b.onclick = () => { tag = b.dataset.tag; paintTags(); });
            body.querySelector('[data-cancel]').onclick = () => finish(null);
            body.querySelector('[data-ok]').onclick = () => {
                const note = body.querySelector('[data-note]').value.trim();
                if (!note) { body.querySelector('[data-err]').textContent = '請寫退件原因'; return; }
                finish({ note, tag: tag || null });
            };
            body.querySelector('[data-note]').focus();
        });
    }

    // ---------- 伺服器端通知 ----------
    const server = { items: [], readIds: new Set(), prefs: {}, types: {}, loaded: false };
    async function loadServer() {
        try {
            const r = await call('/api/notifications');
            server.items = r.data;
            server.readIds = new Set(r.read_ids);
            server.prefs = r.prefs;
            server.types = r.types;
            server.loaded = true;
        } catch (e) { server.loaded = false; }
        return server;
    }
    async function markRead(ids) {
        ids.forEach(i => server.readIds.add(i));
        try { await call('/api/notifications/read', { json: { ids } }); } catch (e) { /* 下次再同步 */ }
    }
    async function markAll(ids = []) {
        ids.forEach(i => server.readIds.add(i));
        server.items.forEach(n => server.readIds.add(n.id));
        try { await call('/api/notifications/read', { json: { all: true, ids } }); } catch (e) { /* 下次再同步 */ }
    }

    // ---------- 通知中心頁 ----------
    let centerType = '';

    // 12/24：重要或剩下時間短的排前面並標註。剩幾天從右邊的時間文字讀 (剩 N 天、剩 N 小時、逾期、今天截止)
    function daysLeftOf(n) {
        const t = String(n.time || '');
        if (/逾期/.test(t)) return -1;
        if (/剩 \d+ 小時/.test(t)) return 0;
        const m = t.match(/剩 (\d+) 天/);
        if (m) return Number(m[1]);
        if (/今天截止/.test(n.title || '') || (t === '今天' && (n.type === 'deadline' || n.level === 'urgent'))) return 0;
        if (/明天截止/.test(n.title || '')) return 1;
        return null;
    }
    // 0 = 緊急 (逾期、今天／明天截止、系統標緊急)；1 = 重要 (一週內截止、被退件／待補件、申請留言)；2 = 一般
    function priorityOf(n) {
        const d = daysLeftOf(n);
        if ((d !== null && d <= 1) || n.level === 'urgent') return 0;
        if ((d !== null && d <= 7) || n.level === 'warning' || n.pin === 'application') return 1;
        return 2;
    }
    const PRIORITY_TAG = [
        '<span class="shrink-0 text-[10px] font-bold text-white bg-rose-600 rounded px-1.5 py-0.5">緊急</span>',
        '<span class="shrink-0 text-[10px] font-bold text-amber-900 bg-amber-100 border border-amber-300 rounded px-1.5 py-0.5">重要</span>',
        ''];
    function sortByPriority(items) {
        const seen = new Set();
        return items
            .filter(n => { const k = `${n.title}\u0000${n.desc || ''}`; if (seen.has(k)) return false; seen.add(k); return true; })  // 同標題同內容只留一則
            .map((n, i) => ({ n, i, p: priorityOf(n), d: daysLeftOf(n) }))
            .sort((a, b) => a.p - b.p || (a.d ?? 999) - (b.d ?? 999) || Number(!!a.n.isRead) - Number(!!b.n.isRead) || a.i - b.i)
            .map(x => ({ ...x.n, priority: x.p }));
    }
    async function renderCenter(el) {
        if (!el) return;
        await loadServer();
        if (!server.loaded) {
            el.innerHTML = '<p class="text-sm text-slate-500">登入後可以在這裡看到申請進度、留言、截止提醒與問題反映的回覆。</p>';
            return;
        }
        // 頁首鈴鐺的通知 (前端算的公告、作業…) + 伺服器的通知，同一份已讀狀態
        const all = (typeof window.collectAllNotifications === 'function' ? window.collectAllNotifications() : server.items)
            .filter(n => server.prefs[n.type] !== false);
        const list = sortByPriority(all.filter(n => !centerType || n.type === centerType));
        const urgentCount = list.filter(n => n.priority === 0 && !n.isRead).length;
        const count = t => all.filter(n => (!t || n.type === t) && !n.isRead).length;
        const chip = (t, label) => `<button type="button" data-type="${esc(t)}" class="shrink-0 text-xs rounded-full border px-3 py-2 sm:px-2.5 sm:py-1 whitespace-nowrap ${centerType === t ? 'border-ukn-700 bg-ukn-800 text-white' : 'border-slate-300 text-slate-700 hover:border-ukn-500'}">${esc(label)}${count(t) ? ` <b>${count(t)}</b>` : ''}</button>`;
        el.innerHTML = `
            <div class="flex items-center gap-1.5 overflow-x-auto -mx-1 px-1 pb-1 sm:flex-wrap sm:overflow-visible sm:pb-0" role="tablist" aria-label="通知類型">${chip('', '全部')}${Object.entries(server.types).filter(([t]) => server.prefs[t] !== false && (t === centerType || all.some(n => n.type === t))).map(([t, l]) => chip(t, l)).join('')}</div>
            <div class="flex flex-wrap items-center justify-between gap-2">
                <span class="text-xs text-slate-500">${count(centerType) ? `${count(centerType)} 則未讀` : '沒有未讀'}${urgentCount ? `<span class="ml-2 font-bold text-rose-700">${urgentCount} 則緊急</span>` : ''}<span class="ml-2 text-slate-400">緊急、重要、快截止的排在最前面</span></span>
                <div class="flex gap-2">
                    <button type="button" data-all class="inline-flex items-center gap-1 text-xs border border-slate-300 rounded px-2.5 py-2 sm:py-1 hover:border-ukn-500">${icon('check', 'w-3.5 h-3.5')}全部標為已讀</button>
                    <button type="button" data-prefs class="inline-flex items-center gap-1 text-xs border border-slate-300 rounded px-2.5 py-2 sm:py-1 hover:border-ukn-500">${icon('gear', 'w-3.5 h-3.5')}要收哪些</button>
                </div>
            </div>
            <div data-prefs-box class="hidden rounded border border-slate-200 bg-slate-50 p-3">
                <div class="grid grid-cols-2 sm:grid-cols-4 gap-2">${Object.entries(server.types).map(([t, l]) => `
                    <label class="inline-flex items-center gap-1.5 text-xs text-slate-700"><input type="checkbox" data-pref="${esc(t)}" ${server.prefs[t] !== false ? 'checked' : ''} class="accent-ukn-700">${esc(l)}</label>`).join('')}</div>
            </div>
            <ul class="divide-y divide-slate-100 border border-slate-200 rounded bg-white">${list.length ? list.map(n => `
                <li data-priority="${n.priority}" class="${n.priority === 0 ? 'border-l-4 border-rose-500 bg-rose-50/40' : n.priority === 1 ? 'border-l-4 border-amber-400' : 'border-l-4 border-transparent'}"><button type="button" data-open="${esc(n.id)}" class="w-full text-left px-3 py-2.5 flex items-start gap-2 hover:bg-slate-50 ${n.isRead ? 'opacity-70' : ''}">
                    <span class="mt-1.5 w-2 h-2 rounded-full shrink-0 ${n.isRead ? 'bg-transparent' : 'bg-rose-500'}"></span>
                    <span class="flex-1 min-w-0">
                        <span class="flex items-start justify-between gap-2">
                            <span class="flex items-start gap-1.5 min-w-0">${PRIORITY_TAG[n.priority]}<span class="text-sm ${n.isRead ? 'text-slate-700' : 'font-bold text-slate-900'} break-words min-w-0">${esc(n.title)}</span></span>
                            <span class="hidden sm:inline text-[11px] whitespace-nowrap shrink-0 ${n.priority === 0 ? 'text-rose-600 font-bold' : n.priority === 1 ? 'text-amber-700 font-semibold' : 'text-slate-400'}">${esc(n.time || '')}</span>
                        </span>
                        <span class="block text-xs text-slate-600 break-words">${esc(n.desc || '')}</span>
                        <span class="flex items-center gap-2 mt-0.5">
                            <span class="text-[10px] text-slate-500 border border-slate-200 rounded px-1">${esc(server.types[n.type] || '其他')}</span>
                            <span class="sm:hidden text-[11px] ${n.priority === 0 ? 'text-rose-600 font-semibold' : n.priority === 1 ? 'text-amber-700' : 'text-slate-500'}">${esc(n.time || '')}</span>
                        </span>
                    </span></button></li>`).join('') : '<li class="p-6 text-center text-sm text-slate-500">沒有通知</li>'}</ul>
            <div class="flex flex-wrap items-center justify-between gap-2 pt-2">
                <h3 class="font-bold text-slate-900 text-sm inline-flex items-center gap-1.5">${icon('flag', 'w-4 h-4 text-ukn-800')}我的問題反映</h3>
                <button type="button" onclick="openIssueReport()" class="text-xs bg-ukn-800 hover:bg-ukn-900 text-white font-bold rounded px-3 py-1.5">問題反映</button>
            </div>
            <div data-issues class="text-xs text-slate-500">載入中…</div>`;
        el.querySelectorAll('[data-type]').forEach(b => b.onclick = () => { centerType = b.dataset.type; renderCenter(el); });
        el.querySelector('[data-all]').onclick = async () => {
            if (typeof window.markAllNotificationsRead === 'function') await window.markAllNotificationsRead();
            else await markAll(all.map(n => n.id));
            renderCenter(el);
        };
        el.querySelector('[data-prefs]').onclick = () => el.querySelector('[data-prefs-box]').classList.toggle('hidden');
        el.querySelectorAll('[data-pref]').forEach(cb => cb.onchange = async () => {
            try {
                const r = await call('/api/notifications/prefs', { method: 'PUT', json: { prefs: { [cb.dataset.pref]: cb.checked } } });
                server.prefs = r.prefs;
                say('已更新通知設定');
                if (typeof window.renderNotifications === 'function') window.renderNotifications();
                renderCenter(el).then(() => el.querySelector('[data-prefs-box]')?.classList.remove('hidden'));
            } catch (e) { say(e.message, 'error'); }
        });
        el.querySelectorAll('[data-open]').forEach(b => b.onclick = () => {
            if (typeof window.handleNotificationClick === 'function') window.handleNotificationClick(b.dataset.open);
        });
        try {
            const mine = (await call('/api/campus/issue-reports/mine')).data;
            el.querySelector('[data-issues]').innerHTML = mine.length ? `<ul class="space-y-1.5">${mine.map(r => `
                <li class="rounded border border-slate-200 bg-white px-3 py-2">
                    <div class="flex flex-wrap items-center gap-2"><span class="font-semibold text-slate-800">${esc(r.kind)}</span>
                        <span class="rounded px-1.5 py-0.5 border ${r.status === '已處理' ? 'border-emerald-300 text-emerald-800' : r.status === '處理中' ? 'border-sky-300 text-sky-800' : 'border-amber-300 text-amber-800'}">${esc(r.status)}</span>
                        <span class="text-slate-400">${esc(String(r.created_at || '').slice(0, 16))}</span></div>
                    <div class="text-slate-700 break-words">${esc(r.description)}</div>
                    ${r.admin_note ? `<div class="text-slate-600 break-words">回覆：${esc(r.admin_note)}</div>` : ''}
                </li>`).join('')}</ul>` : '還沒有反映過問題';
        } catch (e) { el.querySelector('[data-issues]').textContent = '登入後才看得到自己的問題反映'; }
    }

    // 留言或評分後重新整理畫面上的申請清單 (學生端、老師端、行政後台都適用)
    if (typeof window.onInteractionChanged !== 'function') {
        window.onInteractionChanged = (kind) => {
            const run = name => { if (typeof window[name] === 'function') window[name](); };
            if (kind === 'application') { run('loadOnlineApps'); run('loadAppReview'); run('loadStaffApps'); }
            if (kind === 'scholarship') { run('loadScholarshipApps'); run('loadStaffScholarships'); }
        };
    }
    window.Interaction = { threadButton, rateButton, openThread, askReject, renderCenter, loadServer, markRead, markAll, server, icon, REJECT_TAGS };
    if (typeof tabLoaders !== 'undefined') tabLoaders['tab-notifcenter'] = () => renderCenter(document.getElementById('notifCenterBody'));
})();
