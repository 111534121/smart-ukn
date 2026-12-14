// 上傳證件自動遮蔽個資 + 授權／雙重驗證看原件 (後端：secure_docs 套件)
// 學生頁 (index.html) 和後台 (staff-admin.html) 都會載入，所以不依賴其他檔案的函式，自己帶跳脫、API、提示。
//   SecureDocs.edit(file, purpose)   上傳 → 預覽自動遮蔽結果 → 學生新增 / 取消遮蔽框 → 確認；回傳文件 (取消回傳 null)
//   SecureDocs.view(docId)           看遮蔽版；有權限的人可以「查看原件」(填原因 → 驗證碼 → 10 分鐘、加浮水印)
//   SecureDocs.renderLog(el, url)    查看紀錄表 (學生：誰看過我的原件；後台：全部)
(function () {
    const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
    const say = (msg, tone) => (window.toast || window._toast || (m => alert(m)))(msg, tone === 'error' ? 'error' : 'ok');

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

    // 線條圖示 (stroke)，跟網站其他地方一致
    const ICON = {
        shield: '<path d="M12 3l7 3v6c0 4.5-3 7.5-7 9-4-1.5-7-4.5-7-9V6z"/><path d="M9 12l2 2 4-4"/>',
        pen: '<path d="M4 20h4L19 9l-4-4L4 16z"/><path d="M13 7l4 4"/>',
        eye: '<path d="M2 12s3.5-6 10-6 10 6 10 6-3.5 6-10 6S2 12 2 12z"/><circle cx="12" cy="12" r="3"/>',
        lock: '<rect x="5" y="11" width="14" height="9" rx="1.5"/><path d="M8 11V8a4 4 0 0 1 8 0v3"/>',
        key: '<circle cx="8" cy="15" r="4"/><path d="M11 12l8-8M16 7l2 2M14 9l2 2"/>',
        x: '<path d="M6 6l12 12M18 6L6 18"/>',
        alert: '<path d="M12 4l9 16H3z"/><path d="M12 10v4M12 17v.5"/>',
        clock: '<circle cx="12" cy="12" r="8"/><path d="M12 8v4l3 2"/>',
    };
    const icon = (name, cls = 'w-4 h-4') => `<svg class="${cls} shrink-0" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${ICON[name]}</svg>`;

    // ---------- 自己的視窗 (疊在網站共用視窗上面) ----------
    let shell = null;
    function openShell(title, onClose) {
        closeShell();
        shell = document.createElement('div');
        shell.id = 'secureDocModal';
        shell.className = 'fixed inset-0 z-[80] bg-slate-900/60 flex items-start sm:items-center justify-center p-0 sm:p-4';
        shell.innerHTML = `
            <div role="dialog" aria-modal="true" class="bg-white w-full sm:max-w-3xl h-full sm:h-auto sm:max-h-[92vh] sm:rounded shadow-xl flex flex-col min-w-0">
                <div class="flex items-center gap-2 px-4 py-3 border-b border-slate-200">
                    ${icon('shield', 'w-5 h-5 text-ukn-800')}
                    <h2 class="font-bold text-slate-900 text-sm sm:text-base truncate flex-1 min-w-0">${esc(title)}</h2>
                    <button type="button" data-close class="p-1.5 rounded hover:bg-slate-100 text-slate-500" aria-label="關閉">${icon('x', 'w-5 h-5')}</button>
                </div>
                <div data-body class="flex-1 overflow-y-auto p-4 space-y-3 min-w-0"></div>
            </div>`;
        document.body.appendChild(shell);
        shell._onClose = onClose;
        shell.querySelector('[data-close]').onclick = () => closeShell(true);
        document.body.style.overflow = 'hidden';
        return shell.querySelector('[data-body]');
    }
    function closeShell(byUser) {
        if (!shell) return;
        const cb = shell._onClose, el = shell;
        shell = null;
        clearInterval(el._timer);
        el.remove();
        if (!document.querySelector('#uiModal:not(.hidden)')) document.body.style.overflow = '';
        if (byUser && cb) cb();
    }
    document.addEventListener('keydown', e => { if (e.key === 'Escape' && shell) { e.stopImmediatePropagation(); closeShell(true); } }, true);

    const noSave = 'draggable="false" oncontextmenu="return false" style="-webkit-user-drag:none;user-select:none;-webkit-touch-callout:none"';

    // ---------- 上傳 + 預覽 + 調整遮蔽框 ----------
    async function edit(file, purpose) {
        const fd = new FormData();
        fd.append('file', file);
        fd.append('purpose', purpose || '');
        let body = openShell(`確認遮蔽：${file.name}`);
        body.innerHTML = `<div class="py-10 text-center text-sm text-slate-500">${icon('shield', 'w-6 h-6 mx-auto mb-2 text-ukn-700 animate-pulse')}正在找出個資並自動遮蔽…</div>`;
        let doc;
        try { doc = (await call('/api/secure-docs', { method: 'POST', body: fd })).data; }
        catch (e) { closeShell(); say(e.message, 'error'); return null; }

        return new Promise(resolve => {
            let done = false;
            const finish = async (ok, data) => {
                if (done) return;
                done = true;
                if (!ok) { try { await call(`/api/secure-docs/${doc.id}`, { method: 'DELETE' }); } catch (e) { /* 已經沒了 */ } }
                closeShell();
                resolve(ok ? data : null);
            };
            body = openShell(`確認遮蔽：${doc.name}`, () => finish(false));
            const boxes = doc.boxes.map(b => ({ ...b, on: true }));
            let drawing = !matchMedia('(pointer: coarse)').matches;  // 手機預設可以捲動，要框選再打開

            const kinds = () => {
                const c = {};
                boxes.filter(b => b.on).forEach(b => { c[b.kind] = (c[b.kind] || 0) + 1; });
                return Object.entries(c).map(([k, n]) => `<span class="inline-flex items-center rounded border border-slate-200 bg-slate-50 px-1.5 py-0.5">${esc(k)} ${n}</span>`).join('');
            };
            const paint = () => {
                const on = boxes.filter(b => b.on).length;
                body.innerHTML = `
                    <div class="flex flex-wrap items-center gap-2 text-xs">
                        <span class="inline-flex items-center gap-1 rounded bg-emerald-50 border border-emerald-200 text-emerald-800 font-bold px-2 py-1">${icon('shield')}已自動遮蔽 ${Number(doc.auto_count)} 處</span>
                        <span class="text-slate-600">目前共 ${on} 處</span>
                        <span class="flex flex-wrap gap-1 text-[11px] text-slate-600">${kinds()}</span>
                    </div>
                    ${doc.ocr_note ? `<div class="flex items-start gap-2 rounded border border-amber-300 bg-amber-50 text-amber-900 text-xs px-3 py-2">${icon('alert')}<span>${esc(doc.ocr_note)}</span></div>` : ''}
                    <div class="flex flex-wrap items-center gap-2 text-xs">
                        <button type="button" data-draw class="inline-flex items-center gap-1 rounded border px-2.5 py-1.5 font-semibold ${drawing ? 'bg-ukn-800 text-white border-ukn-800' : 'border-slate-300 text-slate-700'}">${icon('pen')}框選${drawing ? '中' : ''}</button>
                        <span class="text-slate-500">拖曳新增 · 點黑框取消</span>
                    </div>
                    ${doc.page_urls.map((u, p) => `
                        <div data-page="${p}" class="relative border border-slate-200 rounded overflow-hidden bg-slate-100 ${drawing ? 'cursor-crosshair' : ''}" style="touch-action:${drawing ? 'none' : 'auto'}">
                            <img src="${esc(u)}" alt="第 ${p + 1} 頁" class="block w-full h-auto" ${noSave}>
                            ${boxes.map((b, i) => b.page !== p ? '' : `
                                <button type="button" data-box="${i}" title="${esc(b.kind)}"
                                    class="absolute ${b.on ? 'bg-black/90 hover:bg-black/70' : 'border-2 border-dashed border-rose-500 bg-rose-500/10'}"
                                    style="left:${b.x * 100}%;top:${b.y * 100}%;width:${b.w * 100}%;height:${b.h * 100}%"></button>`).join('')}
                            <div data-temp class="hidden absolute border-2 border-ukn-500 bg-black/50"></div>
                        </div>`).join('')}
                    <div class="sticky bottom-0 -mx-4 -mb-4 px-4 py-3 bg-white border-t border-slate-200 flex flex-wrap items-center justify-end gap-2">
                        <button type="button" data-cancel class="text-sm border border-slate-300 rounded px-3 py-1.5 hover:bg-slate-50">取消上傳</button>
                        <button type="button" data-ok class="text-sm bg-ukn-800 hover:bg-ukn-900 text-white font-bold rounded px-4 py-1.5">確認遮蔽（${on} 處）</button>
                    </div>`;
                body.querySelector('[data-draw]').onclick = () => { drawing = !drawing; paint(); };
                body.querySelector('[data-cancel]').onclick = () => finish(false);
                body.querySelector('[data-ok]').onclick = async e => {
                    e.target.disabled = true;
                    e.target.textContent = '產生遮蔽版…';
                    try {
                        const r = await call(`/api/secure-docs/${doc.id}/boxes`, { method: 'PUT', json: { boxes: boxes.filter(b => b.on), confirm: true } });
                        say(r.message);
                        finish(true, r.data);
                    } catch (err) { say(err.message, 'error'); paint(); }
                };
                body.querySelectorAll('[data-box]').forEach(btn => {
                    btn.onpointerdown = ev => ev.stopPropagation();
                    btn.onclick = () => {
                        const b = boxes[Number(btn.dataset.box)];
                        if (b.kind === '手動' && b.on) boxes.splice(Number(btn.dataset.box), 1); else b.on = !b.on;
                        paint();
                    };
                });
                if (drawing) body.querySelectorAll('[data-page]').forEach(wireDraw);
            };
            const wireDraw = el => {
                const temp = el.querySelector('[data-temp]');
                let start = null;
                const pos = ev => {
                    const r = el.getBoundingClientRect();
                    return { x: Math.min(1, Math.max(0, (ev.clientX - r.left) / r.width)), y: Math.min(1, Math.max(0, (ev.clientY - r.top) / r.height)) };
                };
                el.onpointerdown = ev => { start = pos(ev); el.setPointerCapture(ev.pointerId); ev.preventDefault(); };
                el.onpointermove = ev => {
                    if (!start) return;
                    const p = pos(ev);
                    Object.assign(temp.style, { left: `${Math.min(start.x, p.x) * 100}%`, top: `${Math.min(start.y, p.y) * 100}%`,
                        width: `${Math.abs(p.x - start.x) * 100}%`, height: `${Math.abs(p.y - start.y) * 100}%` });
                    temp.classList.remove('hidden');
                };
                el.onpointerup = ev => {
                    if (!start) return;
                    const p = pos(ev), b = { page: Number(el.dataset.page), x: Math.min(start.x, p.x), y: Math.min(start.y, p.y),
                        w: Math.abs(p.x - start.x), h: Math.abs(p.y - start.y), kind: '手動', on: true };
                    start = null;
                    temp.classList.add('hidden');
                    if (b.w > 0.01 && b.h > 0.008) { boxes.push(b); paint(); }
                };
            };
            paint();
        });
    }

    // ---------- 看文件：遮蔽版 → (有權限) 查看原件 ----------
    async function view(docId) {
        const body = openShell('文件檢視');
        let doc;
        let endAt = 0;
        const load = async () => { setDoc((await call(`/api/secure-docs/${encodeURIComponent(docId)}`)).data); };
        const setDoc = d => { doc = d; endAt = Date.now() + (d.grant_left || 0) * 1000; };
        try { await load(); } catch (e) { closeShell(); say(e.message, 'error'); return; }
        let otp = null, err = '';

        const countdown = () => {
            const left = Math.max(0, Math.round((endAt - Date.now()) / 1000));
            return `${String(Math.floor(left / 60)).padStart(2, '0')}:${String(left % 60).padStart(2, '0')}`;
        };
        const paint = () => {
            const original = !!doc.original_urls;
            const urls = original ? doc.original_urls : (doc.redacted_urls || []);
            body.innerHTML = `
                <div class="flex flex-wrap items-center gap-2 text-xs">
                    <span class="font-semibold text-slate-800 break-all">${esc(doc.name)}</span>
                    ${original
                        ? `<span class="inline-flex items-center gap-1 rounded bg-rose-50 border border-rose-200 text-rose-800 font-bold px-2 py-0.5">${icon('eye')}原件 · 剩 <span data-left>${countdown()}</span></span>`
                        : `<span class="inline-flex items-center gap-1 rounded bg-emerald-50 border border-emerald-200 text-emerald-800 font-bold px-2 py-0.5">${icon('shield')}遮蔽版 · ${Number(doc.masked_count)} 處</span>`}
                </div>
                ${!original && doc.can_request_original ? requestBox() : ''}
                ${urls.map((u, p) => `<img src="${esc(u)}${original ? `?t=${Date.now()}` : ''}" alt="第 ${p + 1} 頁" class="block w-full h-auto border border-slate-200 rounded" ${noSave}>`).join('')}`;
            wireRequest();
            clearInterval(shell._timer);
            if (original) {
                shell._timer = setInterval(async () => {
                    const el = body.querySelector('[data-left]');
                    if (el) el.textContent = countdown();
                    if (countdown() === '00:00') { clearInterval(shell._timer); try { await load(); } catch (e) { /* 忽略 */ } paint(); }
                }, 1000);
            }
        };
        const requestBox = () => `
            <div class="rounded border border-slate-200 bg-slate-50 p-3 space-y-2 text-xs">
                <div class="flex items-center gap-1.5 font-bold text-slate-800">${icon('lock')}查看原件</div>
                ${!otp ? `
                    ${doc.reason_required ? `<textarea data-reason rows="2" maxlength="200" placeholder="查看原因（必填，例如：核對低收入戶證明字號）" class="w-full border border-slate-300 rounded px-2 py-1.5 text-sm"></textarea>` : ''}
                    <button type="button" data-req class="inline-flex items-center gap-1 bg-ukn-800 hover:bg-ukn-900 text-white font-bold rounded px-3 py-1.5">${icon('key')}取得驗證碼</button>`
                : `
                    ${otp.demo ? `<div class="rounded border border-amber-300 bg-amber-50 text-amber-900 px-2.5 py-1.5"><b>展示用</b>驗證碼：<span class="font-mono text-base tracking-widest">${esc(otp.demo_code)}</span><span class="block text-[11px]">正式環境會寄到 ${esc(otp.email)}</span></div>`
                               : `<div class="text-slate-600">驗證碼已寄到 ${esc(otp.email)}，5 分鐘內有效</div>`}
                    <div class="flex flex-wrap gap-2">
                        <input data-code inputmode="numeric" autocomplete="one-time-code" maxlength="6" placeholder="6 位數驗證碼" class="w-36 border border-slate-300 rounded px-2 py-1.5 text-sm font-mono tracking-widest">
                        <button type="button" data-verify class="bg-ukn-800 hover:bg-ukn-900 text-white font-bold rounded px-3 py-1.5">驗證</button>
                        <button type="button" data-req class="border border-slate-300 rounded px-3 py-1.5 hover:bg-white">重新取得</button>
                    </div>`}
                ${err ? `<div class="text-rose-700 font-semibold">${esc(err)}</div>` : ''}
                <div class="flex items-center gap-1 text-[11px] text-slate-500">${icon('clock', 'w-3.5 h-3.5')}驗證後開放 10 分鐘，會留下查看紀錄</div>
            </div>`;
        const wireRequest = () => {
            body.querySelectorAll('[data-req]').forEach(b => b.onclick = async () => {
                const reason = body.querySelector('[data-reason]')?.value?.trim() || otp?.reason || '';
                try {
                    const r = await call(`/api/secure-docs/${doc.id}/original/request`, { json: { reason } });
                    otp = { ...r.data, reason };
                    err = '';
                } catch (e) { err = e.message; }
                paint();
                body.querySelector('[data-code]')?.focus();
            });
            const verify = body.querySelector('[data-verify]');
            if (verify) {
                const go = async () => {
                    try {
                        const r = await call(`/api/secure-docs/${doc.id}/original/verify`, { json: { code: body.querySelector('[data-code]').value } });
                        setDoc(r.data);
                        otp = null;
                        err = '';
                        say(r.message);
                    } catch (e) {
                        err = e.message;
                        if (e.status === 423) otp = null;
                    }
                    paint();
                };
                verify.onclick = go;
                body.querySelector('[data-code]').onkeydown = e => { if (e.key === 'Enter') go(); };
            }
        };
        paint();
    }

    // ---------- 查看紀錄 ----------
    const RESULT_TONE = { '查看原件': 'text-rose-700 font-semibold', '寄出驗證碼': 'text-slate-600' };
    async function renderLog(el, url, { owner = false } = {}) {
        if (!el) return;
        let rows;
        try { rows = (await call(url)).data; } catch (e) { el.innerHTML = `<p class="text-xs text-rose-700">${esc(e.message)}</p>`; return; }
        if (!rows.length) { el.innerHTML = `<p class="text-xs text-slate-500">${owner ? '還沒有人看過你的原件' : '沒有紀錄'}</p>`; return; }
        const tone = r => RESULT_TONE[r.result] || 'text-amber-700';
        el.innerHTML = `
            <ul class="sm:hidden divide-y divide-slate-100 text-xs">${rows.map(r => `
                <li class="py-2 space-y-0.5">
                    <div class="flex items-center justify-between gap-2">
                        <span class="text-slate-500">${esc(r.at.slice(5, 16))}</span>
                        <span class="${tone(r)}">${esc(r.result)}</span>
                    </div>
                    <div class="break-all">${esc(r.viewer_name || r.viewer)}<span class="text-slate-400"> ${esc(r.viewer_role)}</span>${owner ? '' : `<span class="text-slate-400"> → ${esc(r.owner)}</span>`}</div>
                    <div class="text-slate-600 break-all">${esc(r.doc_name)}${r.reason ? ` · ${esc(r.reason)}` : ''}</div>
                </li>`).join('')}
            </ul>
            <div class="hidden sm:block overflow-x-auto">
                <table class="min-w-full text-xs">
                    <thead><tr class="text-left text-slate-500 border-b border-slate-200">
                        <th class="py-1.5 pr-3 font-semibold whitespace-nowrap">時間</th><th class="py-1.5 pr-3 font-semibold">查看者</th>
                        ${owner ? '' : '<th class="py-1.5 pr-3 font-semibold">上傳者</th>'}
                        <th class="py-1.5 pr-3 font-semibold">文件</th><th class="py-1.5 pr-3 font-semibold">原因</th><th class="py-1.5 font-semibold whitespace-nowrap">結果</th>
                    </tr></thead>
                    <tbody>${rows.map(r => `<tr class="border-b border-slate-100 align-top">
                        <td class="py-1.5 pr-3 whitespace-nowrap text-slate-500">${esc(r.at.slice(5, 16))}</td>
                        <td class="py-1.5 pr-3 whitespace-nowrap">${esc(r.viewer_name || r.viewer)}<span class="text-slate-400"> ${esc(r.viewer_role)}</span></td>
                        ${owner ? '' : `<td class="py-1.5 pr-3 whitespace-nowrap">${esc(r.owner)}</td>`}
                        <td class="py-1.5 pr-3 break-all min-w-[6rem]">${esc(r.doc_name)}</td>
                        <td class="py-1.5 pr-3 break-words min-w-[6rem] text-slate-600">${esc(r.reason || '—')}</td>
                        <td class="py-1.5 whitespace-nowrap ${tone(r)}">${esc(r.result)}</td>
                    </tr>`).join('')}</tbody>
                </table>
            </div>`;
    }

    // 附件連結：遮蔽版標示 + 點了開檢視器 (有權限的人在裡面才看得到「查看原件」)
    function fileChip(f, label) {
        if (!f.secure_doc) return '';
        return `<button type="button" onclick="SecureDocs.view('${esc(f.secure_doc)}')" class="inline-flex items-center gap-1 border border-emerald-300 bg-emerald-50 text-emerald-900 rounded px-2 py-1 hover:bg-emerald-100 max-w-full">
            ${icon('shield', 'w-3.5 h-3.5')}<span class="truncate">${label ? `<span class="text-emerald-700">${esc(label)}：</span>` : ''}${esc(f.name)}</span><span class="shrink-0 text-[10px] text-emerald-700">遮蔽 ${Number(f.masked_count)}</span></button>`;
    }

    // 展示用假證件 (static/demo-docs，資料全部虛構)：PDF 沒有 OCR 也能自動遮蔽；PNG 有 OCR 時才會自動辨識
    const DEMO_DOCS = [['fake_student_card', '學生證'], ['fake_passbook', '存摺封面'], ['fake_id_copy', '身分證影本']];
    function demoLinks() {
        return `<div class="flex flex-wrap items-center gap-x-2 gap-y-1 text-[11px] text-slate-500">
            <span class="inline-flex items-center rounded bg-amber-100 text-amber-900 font-bold px-1.5">展示用</span>假證件：
            ${DEMO_DOCS.map(([f, n]) => `<a href="/demo-docs/${f}.pdf" download class="text-ukn-700 hover:underline">${n} PDF</a><a href="/demo-docs/${f}.png" download class="text-ukn-700 hover:underline">PNG</a>`).join('<span class="text-slate-300">|</span>')}
        </div>`;
    }

    // 舊資料的附件是一般連結；改走證件遮蔽後 (例如請假證明) 網址是 /api/secure-docs/<id>/file，改成開遮蔽檢視器
    function attachmentLink(url, name, cls) {
        const m = /^\/api\/secure-docs\/([0-9a-f]{16})\/file$/.exec(String(url || ''));
        if (m) {
            return `<button type="button" onclick="SecureDocs.view('${m[1]}')" class="${esc(cls || '')} inline-flex items-center gap-1 max-w-full text-left">${icon('shield', 'w-3.5 h-3.5 shrink-0')}<span class="break-all">${esc(name || '附加證明')}</span><span class="shrink-0 text-[10px] text-emerald-700">已遮蔽</span></button>`;
        }
        return `<a href="${esc(url)}" target="_blank" rel="noopener noreferrer" class="${esc(cls || '')}">📎 ${esc(name || '附加證明')}</a>`;
    }

    window.SecureDocs = { edit, view, renderLog, fileChip, icon, demoLinks, attachmentLink };
})();
