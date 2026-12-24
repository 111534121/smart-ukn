// 表單下載：隨時查詢 (上方工具列「📄 表單」開視窗) + 常用表單 (登入後加星號，常用的排最前面)。
// 同一套畫面也放在「行政申辦」分頁的 #formsFinder。依賴 campus-shell.js (api、openModal、toast、esc)。

const formsFinder = { q: '', timer: null };

function formsFinderShell(prefix) {
    return `
        <div class="space-y-3">
            <label class="block relative">
                <span class="sr-only">搜尋表單</span>
                <input id="${prefix}FormsQuery" type="search" maxlength="30" value="${esc(formsFinder.q)}" placeholder="例如：請假、停修、證照、畢業、英文"
                    oninput="queueFormsSearch('${prefix}', this.value)"
                    class="w-full border border-slate-300 rounded px-3 py-2 pl-9 text-sm focus:outline-none focus:ring-2 focus:ring-ukn-500">
                <span class="absolute left-3 top-1/2 -translate-y-1/2 text-slate-400">🔍</span>
            </label>
            <div id="${prefix}FormsList" class="space-y-2" aria-live="polite"><div class="text-xs text-slate-400">載入中…</div></div>
        </div>`;
}

function queueFormsSearch(prefix, value) {
    clearTimeout(formsFinder.timer);
    formsFinder.timer = setTimeout(() => { formsFinder.q = value.trim(); loadFormsList(prefix); }, 250);
}

// 【功能：表單下載】畫面：工具列「📄 表單」視窗與申辦分頁共用，☆ 呼叫 /api/campus/forms/favorites
async function loadFormsList(prefix) {
    const box = document.getElementById(`${prefix}FormsList`);
    if (!box) return;
    try {
        const r = await api(`/api/campus/forms?q=${encodeURIComponent(formsFinder.q)}`);
        box.innerHTML = renderFormsList(r, prefix);
    } catch (e) { box.innerHTML = `<div class="text-sm text-rose-700">${esc(e.message)}</div>`; }
}

function renderFormsList(r, prefix) {
    if (!r.data.length) {
        return `<div class="text-sm text-slate-500 bg-slate-50 border border-slate-200 rounded p-4 text-center">找不到「${esc(formsFinder.q)}」相關的表單，換個說法試試，或到「智慧搜尋」描述你要辦的事。</div>`;
    }
    const favCount = r.data.filter(f => f.is_favorite).length;
    const head = r.logged_in
        ? (favCount ? `<div class="text-xs font-bold text-slate-600">⭐ 我的常用表單（${favCount}）</div>` : '<div class="text-[11px] text-slate-500">按 ☆ 可以把常用的表單加到最上面，下次直接下載。</div>')
        : '<div class="text-[11px] text-slate-500"><a href="/login" class="text-ukn-700 hover:underline">登入</a>後可以把常用的表單加星號，放在最上面。</div>';
    let dividerShown = false;
    return head + r.data.map(f => {
        const divider = r.logged_in && favCount && !f.is_favorite && !dividerShown
            ? (dividerShown = true, '<div class="text-xs font-bold text-slate-600 pt-2">其他表單</div>') : '';
        return `${divider}
            <div class="rounded border ${f.is_favorite ? 'border-amber-300 bg-amber-50/40' : 'border-slate-200'} p-3 flex items-start gap-3">
                ${r.logged_in ? `<button type="button" onclick="toggleFavoriteForm('${prefix}', '${esc(f.code)}', ${!f.is_favorite})"
                    class="text-lg leading-none ${f.is_favorite ? 'text-amber-500' : 'text-slate-300 hover:text-amber-500'}"
                    aria-pressed="${f.is_favorite}" aria-label="${f.is_favorite ? '從常用表單移除' : '加入常用表單'}：${esc(f.title)}" title="${f.is_favorite ? '從常用移除' : '加入常用'}">${f.is_favorite ? '★' : '☆'}</button>` : ''}
                <div class="flex-1 min-w-0">
                    <div class="text-sm font-semibold text-slate-900">${esc(f.title)}${f.sign ? ' <span class="inline-block align-middle text-[11px] font-semibold border border-emerald-300 bg-emerald-50 text-emerald-800 rounded px-1.5">✍️ 可線上簽核</span>' : ''}${f.other_office ? ' <span class="inline-block align-middle text-[11px] font-normal border border-amber-300 bg-amber-50 text-amber-900 rounded px-1.5" title="不在本科申請與表單清單，搜尋才會出現">其他處室</span>' : ''}</div>
                    <div class="text-[11px] text-slate-500">${esc(f.business_name)}${f.office ? ` · ${esc(f.office)}` : ''}${f.deadline ? ` · ${esc(f.deadline)}` : ''}</div>
                    <div class="grid grid-cols-3 gap-1.5 sm:flex sm:flex-wrap sm:gap-2 mt-2 text-xs text-center">
                        <a href="${esc(f.url)}" target="_blank" rel="noopener" class="bg-ukn-800 hover:bg-ukn-900 text-white font-semibold rounded px-1.5 sm:px-2.5 py-2 sm:py-1 whitespace-nowrap">開啟<span class="hidden sm:inline"> / 列印</span></a>
                        ${f.word_url ? `<a href="${esc(f.word_url)}" class="border border-slate-300 rounded px-1.5 sm:px-2.5 py-2 sm:py-1 hover:border-ukn-500 whitespace-nowrap"><span class="hidden sm:inline">下載 </span>Word</a>` : ''}
                        ${f.example_url ? `<a href="${esc(f.example_url)}" target="_blank" rel="noopener" class="border border-slate-300 rounded px-1.5 sm:px-2.5 py-2 sm:py-1 hover:border-ukn-500 whitespace-nowrap"><span class="hidden sm:inline">看填寫</span>範例</a>` : ''}
                        ${formSignButton(f, prefix)}
                    </div>
                    ${renderFormFiles(f)}
                    ${(f.variants || []).length ? `<div class="mt-2 rounded border border-sky-200 bg-sky-50/60 px-2.5 py-2">
                        <div class="text-[11px] font-bold text-sky-900 mb-1">分組版本（科網公告附的空白範本，選自己的組別下載）</div>
                        <div class="flex flex-wrap gap-1.5 text-xs">${f.variants.map(v => `<a href="${esc(v.url)}" target="_blank" rel="noopener" class="border border-sky-300 bg-white text-sky-900 hover:border-sky-500 rounded px-2 py-1 whitespace-nowrap" title="下載 ${esc(v.label)} 版（${esc(v.format || 'Word')}）">⬇ ${esc(v.label)}<span class="text-[10px] text-slate-500"> ${esc(v.format || 'Word')}</span></a>`).join('')}</div>
                    </div>` : ''}
                    ${f.sign ? `<div class="text-[11px] text-emerald-800 mt-1.5">簽核：${f.sign.signers.map(esc).join(' → ')}${f.sign.mode === 'system' ? `（在${esc(f.sign.label)}：${esc(f.sign.task)}）` : ''}</div>` : ''}
                </div>
            </div>`;
    }).join('');
}

// 資管科科網表單的附件：直接下載 PDF / Word / ODT，不用先開科網文章頁再找檔案。
// 一張表單有好幾份 (例如實習手冊＝請假單＋學生手冊、初審分兩個組別) 時逐份列出名稱。
function renderFormFiles(f) {
    const files = f.files || [];
    if (!files.length) return '';
    const showName = files.length > 1;
    const link = (href, label, name) => href
        ? `<a href="${esc(href)}" target="_blank" rel="noopener" download class="text-ukn-700 hover:underline" aria-label="下載${esc(name)}（${label}）">${label}</a>` : '';
    const rows = files.map(x => {
        const links = [link(x.pdf, 'PDF', x.name), link(x.word, 'Word', x.name), link(x.odt, 'ODT', x.name)].filter(Boolean).join('<span class="text-slate-300"> · </span>');
        return `<div class="flex flex-wrap items-baseline gap-x-2">${showName ? `<span class="text-slate-600">${esc(x.name)}</span>` : '<span class="text-slate-500">直接下載</span>'}<span>${links}</span></div>`;
    }).join('');
    return `<div class="mt-2 text-[11px] space-y-0.5 border-t border-slate-100 pt-1.5">${showName ? `<div class="text-slate-500">直接下載（${files.length} 份）</div>` : ''}${rows}</div>`;
}

// 12/24 可線上簽核的表單：學生按了直接線上填寫送出 (老師、行政人員逐關蓋電子章)；專題、實習表單到各自的系統送審；
// 老師、行政人員按了到首頁「待我審核」去簽
function formSignButton(f, prefix) {
    if (!f.sign) return '';
    const cls = 'border border-emerald-600 text-emerald-800 hover:bg-emerald-50 font-bold rounded px-1.5 sm:px-2.5 py-2 sm:py-1 whitespace-nowrap';
    const role = currentUser?.role;
    if (role && role !== '學生' && role !== '家長' && role !== '訪客') {
        return `<button type="button" onclick="goSignForms('${prefix}')" class="${cls}">✍️ 到待審核簽核</button>`;
    }
    if (f.sign.mode === 'system') {
        return `<button type="button" onclick="${prefix === 'modal' ? 'closeModal();' : ''}switchTab('${esc(f.sign.tab)}')" class="${cls}">✍️ 到${esc(f.sign.label)}送審</button>`;
    }
    const open = f.sign.item_id === 0 ? 'openUploadModal()' : `openApplyModal(${Number(f.sign.item_id)})`;
    return `<button type="button" onclick="${open}" class="${cls}">✍️ 線上填寫送簽核</button>`;
}

function goSignForms(prefix) {
    if (prefix === 'modal') closeModal();
    switchTab('tab-home');
    setTimeout(() => document.getElementById('homeAppReview')?.scrollIntoView({ behavior: 'smooth', block: 'start' }), 400);
}

async function toggleFavoriteForm(prefix, code, favorite) {
    try {
        const r = await api('/api/campus/forms/favorites', { method: 'PUT', json: { code, favorite } });
        toast(r.message);
        loadFormsList(prefix);
        if (prefix !== 'page') loadFormsList('page');  // 視窗裡改了，申辦分頁的清單也同步
    } catch (e) { toast(e.message, 'error'); }
}

function openFormsFinder() {
    openModal('📄 表單下載', formsFinderShell('modal'));
    loadFormsList('modal');
    setTimeout(() => document.getElementById('modalFormsQuery')?.focus(), 50);
}

function initPageFormsFinder() {
    const host = document.getElementById('formsFinder');
    if (!host || host.dataset.ready) return;
    host.dataset.ready = '1';
    host.innerHTML = formsFinderShell('page');
    loadFormsList('page');
}

document.addEventListener('DOMContentLoaded', initPageFormsFinder);
