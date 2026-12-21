// -*- coding: utf-8 -*-
/**
 * Smart UKN 行政人員跨角色審核、互動與處室連動模組 (staff-hub.js)
 * 涵蓋：
 *  1. 跨角色待辦統計總覽（線上申請表／獎助學金／請假／證照／家長留言／教室借用／校慶祝福／行政案件）
 *  2. 審核簽核中心（含電子印章與手機手寫簽名、線上申請表、獎助學金、學生請假、證照競賽）
 *  3. 廣播、停調課通知與家長留言回覆
 *  4. 學生獎懲登錄（生輔組）與班級幹部／小老師設定
 *  5. 老師辦公室名錄送審（送交系統管理員核准後上架學生端）
 *  6. 報表與文件庫（分權上傳、下載與管理）
 */

(function () {
    const _esc = (str) => {
        if (typeof escapeHtml === 'function') return escapeHtml(str);
        return String(str ?? '').replace(/[&<>"']/g, ch => ({
            '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'
        }[ch]));
    };

    const _toast = (msg, type = 'success') => {
        if (typeof showAdminToast === 'function') showAdminToast(msg, type);
        else alert(msg);
    };

    async function _jsonApi(url, options = {}) {
        const res = await fetch(url, options);
        const data = await res.json().catch(() => ({}));
        if (!res.ok || data.status === 'error') {
            throw new Error(data.message || `操作失敗 (${res.status})`);
        }
        return data;
    }

    function _setText(id, val) {
        const el = document.getElementById(id);
        if (el) el.textContent = String(val);
    }

    function _setBadge(id, count) {
        const el = document.getElementById(id);
        if (!el) return;
        const n = Number(count) || 0;
        el.textContent = String(n);
        if (n > 0) {
            el.classList.remove('hidden', 'bg-slate-100', 'text-slate-600');
            el.classList.add('bg-rose-600', 'text-white');
        } else {
            el.classList.remove('bg-rose-600', 'text-white');
            el.classList.add('bg-slate-100', 'text-slate-600');
        }
    }

    // =========================================================================
    // 1. 跨角色待辦審核即時總覽
    // =========================================================================
    let _activeApprovalSubTab = 'apps';
    let _phoneSignTimer = null;

    async function refreshStaffPendingSummary() {
        const safeGet = (url) => fetch(url).then(r => r.ok ? r.json() : null).catch(() => null);
        const [appsRes, schRes, leaveRes, certRes, msgRes, bookRes, annivRes, caseRes] = await Promise.all([
            safeGet('/api/applications/review?status=pending'),
            safeGet('/api/admin/scholarship-applications?status=' + encodeURIComponent('審核中')),
            safeGet('/api/leave-requests/review?status=' + encodeURIComponent('待審核')),
            safeGet('/api/campus/certs/review?status=' + encodeURIComponent('待審核')),
            safeGet('/api/campus/advisor-messages'),
            safeGet('/api/campus/rooms/bookings?scope=all'),
            safeGet('/api/admin/anniversary'),
            safeGet('/api/campus/admin-cases'),
        ]);

        const appsCount = (appsRes?.data || []).length;
        const schCount = (schRes?.data || []).length;
        const leaveCount = (leaveRes?.data || []).length;
        const certCount = (certRes?.data || []).length;
        const msgCount = (msgRes?.data || []).filter(m => m.status === '待回覆').length;
        const bookCount = (bookRes?.data || []).filter(b => b.status === '審核中').length;
        const wishCount = (annivRes?.wishes || []).filter(w => w.status === '待審核').length;
        const caseCount = (caseRes?.data || []).filter(c => ['待受理', '處理中', '重新送審'].includes(c.status)).length;

        _setText('pendingAppsCount', appsCount);
        _setText('pendingScholarCount', schCount);
        _setText('pendingLeavesCount', leaveCount);
        _setText('pendingCertsCount', certCount);
        _setText('pendingMsgsCount', msgCount);
        _setText('pendingBookingsCount', bookCount);
        _setText('pendingWishesCount', wishCount);
        _setText('pendingCasesCount', caseCount);

        _setBadge('subBadge-apps', appsCount);
        _setBadge('subBadge-scholarships', schCount);
        _setBadge('subBadge-leaves', leaveCount);
        _setBadge('subBadge-certs', certCount);
        _setBadge('approvalsPendingBadge', appsCount + schCount + leaveCount + certCount);
        _setBadge('commsPendingBadge', msgCount);
    }

    // =========================================================================
    // 2. 審核簽核中心（電子印章 + 線上申請表 / 獎助學金 / 請假 / 證照）
    // =========================================================================
    function openStaffApprovals(subTab = 'apps') {
        _activeApprovalSubTab = subTab || 'apps';
        if (typeof switchAdminCoreTab === 'function') {
            switchAdminCoreTab('approvals');
        }
        switchApprovalSubTab(_activeApprovalSubTab);
    }

    function switchApprovalSubTab(sub) {
        _activeApprovalSubTab = sub || 'apps';
        ['apps', 'scholarships', 'leaves', 'certs', 'doclog'].forEach(k => {
            const panel = document.getElementById(`approvalSub-${k}`);
            const btn = document.getElementById(`approvalSubBtn-${k}`);
            if (panel) panel.classList.toggle('hidden', k !== _activeApprovalSubTab);
            if (btn) {
                btn.className = k === _activeApprovalSubTab
                    ? 'px-3.5 py-2 rounded-lg text-xs font-bold bg-ukn-800 text-white shadow-xs transition flex items-center gap-1.5'
                    : 'px-3.5 py-2 rounded-lg text-xs font-semibold bg-slate-100 text-slate-700 hover:bg-slate-200 transition flex items-center gap-1.5';
            }
        });
        if (_activeApprovalSubTab === 'apps') loadStaffApps();
        else if (_activeApprovalSubTab === 'scholarships') loadStaffScholarships();
        else if (_activeApprovalSubTab === 'leaves') loadStaffLeaves();
        else if (_activeApprovalSubTab === 'certs') loadStaffCerts();
        else if (_activeApprovalSubTab === 'doclog') loadDocAccessLog();
    }

    // 原件查看紀錄 (secure_docs)：行政人員、管理員看全部
    function loadDocAccessLog() {
        const q = (document.getElementById('docLogSearch')?.value || '').trim();
        window.SecureDocs?.renderLog(document.getElementById('docLogList'), '/api/admin/secure-docs/access-log' + (q ? `?q=${encodeURIComponent(q)}` : ''));
    }
    window.loadDocAccessLog = loadDocAccessLog;

    async function loadStaffApprovals() {
        loadStaffSeal();
        switchApprovalSubTab(_activeApprovalSubTab);
        refreshStaffPendingSummary();
    }

    // ---- 2a. 我的電子印章 ----
    async function loadStaffSeal() {
        const preview = document.getElementById('staffSealPreview');
        const label = document.getElementById('staffSealLabel');
        const resetBtn = document.getElementById('staffSealResetBtn');
        if (!preview) return;
        try {
            const data = await _jsonApi('/api/seals/mine');
            if (data.type === 'image' && data.image_url) {
                preview.innerHTML = `<img src="${_esc(data.image_url)}?t=${Date.now()}" alt="我的電子印章" class="w-12 h-12 object-contain rounded border border-slate-200 bg-white p-0.5">`;
                if (label) label.textContent = data.kind === 'signature' ? '目前使用：手機手寫簽名（核准時自動蓋印）' : '目前使用：自訂印章圖檔（核准時自動蓋印）';
                if (resetBtn) resetBtn.classList.remove('hidden');
            } else {
                preview.innerHTML = `<div class="w-12 h-12 flex items-center justify-center overflow-hidden rounded border border-rose-200 bg-white p-0.5">${data.svg || ''}</div>`;
                if (label) label.textContent = `目前使用：系統姓名刻章「${data.name || ''}」（核准線上申請表時自動蓋印）`;
                if (resetBtn) resetBtn.classList.add('hidden');
            }
        } catch (e) {
            preview.innerHTML = '<span class="text-xs text-slate-400">無法載入印章</span>';
        }
    }

    async function uploadStaffSeal(input) {
        const file = input?.files?.[0];
        if (!file) return;
        const fd = new FormData();
        fd.append('seal', file);
        try {
            const data = await _jsonApi('/api/seals/mine', { method: 'POST', body: fd });
            _toast(data.message || '電子印章已更新');
            await loadStaffSeal();
        } catch (e) {
            _toast(e.message, 'error');
        } finally {
            input.value = '';
        }
    }

    async function resetStaffSeal() {
        if (!confirm('確定要恢復為系統依姓名自動刻製的電子印章嗎？')) return;
        try {
            const data = await _jsonApi('/api/seals/mine', { method: 'DELETE' });
            _toast(data.message || '已恢復預設印章');
            await loadStaffSeal();
        } catch (e) {
            _toast(e.message, 'error');
        }
    }

    async function openStaffPhoneSign() {
        const box = document.getElementById('staffPhoneSignBox');
        if (!box) return;
        if (_phoneSignTimer) { clearInterval(_phoneSignTimer); _phoneSignTimer = null; }
        box.classList.remove('hidden');
        box.innerHTML = '<div class="text-xs text-slate-500">正在產生一次性手機簽名 QR Code...</div>';
        try {
            const data = await _jsonApi('/api/seals/sign-link', { method: 'POST' });
            box.innerHTML = `
                <div class="flex flex-wrap items-center gap-4 bg-white border border-emerald-200 rounded-lg p-3">
                    <img src="${_esc(data.qr_url)}" alt="手機簽名 QR Code" class="w-28 h-28 border border-slate-200 rounded p-1 bg-white">
                    <div class="space-y-1.5 text-xs flex-1 min-w-[200px]">
                        <div class="font-bold text-slate-900">📱 請用手機掃描 QR Code 手寫簽名</div>
                        <p class="text-slate-600">有效至 <strong>${_esc(data.expires_at)}</strong>，簽完送出後電腦會自動更新印章。</p>
                        <div class="flex flex-wrap items-center gap-2 pt-1">
                            <a href="${_esc(data.url)}" target="_blank" rel="noopener" class="text-ukn-700 hover:underline font-mono break-all">${_esc(data.url)}</a>
                        </div>
                        <div class="flex items-center gap-2 pt-1">
                            <span id="staffPhoneSignStatus" class="text-amber-700 font-semibold">⏳ 等待手機簽名中...</span>
                            <button type="button" onclick="closeStaffPhoneSign()" class="ml-auto text-slate-500 hover:text-slate-800 border border-slate-200 px-2 py-0.5 rounded">關閉</button>
                        </div>
                    </div>
                </div>`;
            _phoneSignTimer = setInterval(async () => {
                try {
                    const st = await _jsonApi(`/api/seals/sign-link/${encodeURIComponent(data.token)}/status`);
                    if (st.signed) {
                        clearInterval(_phoneSignTimer); _phoneSignTimer = null;
                        _toast('手機手寫簽名已完成並套用為您的電子印章！');
                        closeStaffPhoneSign();
                        await loadStaffSeal();
                    } else if (st.expired) {
                        clearInterval(_phoneSignTimer); _phoneSignTimer = null;
                        const sEl = document.getElementById('staffPhoneSignStatus');
                        if (sEl) sEl.textContent = '⚠️ 簽名連結已過期，請重新產生';
                    }
                } catch (_) {
                    clearInterval(_phoneSignTimer); _phoneSignTimer = null;
                }
            }, 2500);
        } catch (e) {
            box.innerHTML = `<div class="text-xs text-rose-600">產生失敗：${_esc(e.message)}</div>`;
        }
    }

    function closeStaffPhoneSign() {
        if (_phoneSignTimer) { clearInterval(_phoneSignTimer); _phoneSignTimer = null; }
        const box = document.getElementById('staffPhoneSignBox');
        if (box) { box.classList.add('hidden'); box.innerHTML = ''; }
    }

    // ---- 2b. 線上申請表簽核 ----
    async function loadStaffApps() {
        const list = document.getElementById('staffAppsList');
        if (!list) return;
        const status = document.getElementById('staffAppsFilter')?.value || 'pending';
        list.innerHTML = '<div class="text-xs text-slate-400 p-4 text-center">載入線上申請表清單中...</div>';
        try {
            const res = await _jsonApi(`/api/applications/review?status=${encodeURIComponent(status)}`);
            const items = res.data || [];
            if (!items.length) {
                list.innerHTML = '<div class="text-xs text-slate-500 p-6 text-center bg-slate-50 rounded-lg border border-dashed border-slate-200">目前沒有符合條件的線上申請表。</div>';
                return;
            }
            const statusColor = (s) => ({
                '審核中': 'bg-amber-100 text-amber-800',
                '已完成': 'bg-emerald-100 text-emerald-800',
                '已退回': 'bg-rose-100 text-rose-800',
                '已撤回': 'bg-slate-200 text-slate-600'
            }[s] || 'bg-slate-100 text-slate-700');

            list.innerHTML = items.map(a => {
                const stepsHtml = (a.steps || []).map(st => {
                    const cls = st.state === 'done'
                        ? 'bg-emerald-100 text-emerald-800 border-emerald-200'
                        : st.state === 'current'
                            ? 'bg-amber-100 text-amber-900 border-amber-300 font-bold'
                            : st.state === 'rejected'
                                ? 'bg-rose-100 text-rose-800 border-rose-300 font-bold'
                                : 'bg-slate-50 text-slate-400 border-slate-200';
                    return `<span class="px-2 py-0.5 rounded border text-[11px] ${cls}">${_esc(st.icon || '')} ${_esc(st.name)}${st.by ? `（${_esc(st.by)}）` : ''}</span>`;
                }).join('<span class="text-slate-300">→</span>');

                const fieldEntries = Object.entries(a.fields || {}).filter(([k, v]) => v !== null && v !== undefined && String(v).trim() !== '');
                const fieldsHtml = fieldEntries.length
                    ? `<div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-1.5 bg-slate-50 border border-slate-200 rounded p-2.5 text-xs">${fieldEntries.map(([k, v]) => `<div><span class="text-slate-500">${_esc((a.field_labels && a.field_labels[k]) || k)}：</span><span class="font-medium text-slate-800">${_esc(v)}</span></div>`).join('')}</div>`
                    : '';

                const filesHtml = (a.files || []).length
                    ? `<div class="flex flex-wrap items-center gap-2 text-xs"><span class="text-slate-500 font-semibold">附件：</span>${a.files.map(f => f.secure_doc && window.SecureDocs ? SecureDocs.fileChip(f, f.label) : `<a href="${_esc(f.url)}" target="_blank" rel="noopener" class="inline-flex items-center gap-1 bg-sky-50 hover:bg-sky-100 text-sky-800 border border-sky-200 px-2 py-0.5 rounded">📎 ${_esc(f.label ? `[${f.label}] ` : '')}${_esc(f.name)}</a>`).join('')}</div>`
                    : '';

                const actionsHtml = a.can_review
                    ? `<div class="flex flex-wrap items-center gap-2 pt-1">
                           <input type="text" id="appNote-${a.id}" maxlength="200" placeholder="審核備註（核准選填，退回必填）"
                               class="flex-1 min-w-[180px] border border-slate-300 rounded px-2.5 py-1.5 text-xs">
                           <button type="button" onclick="reviewStaffApp(${a.id}, 'approve')"
                               class="bg-emerald-700 hover:bg-emerald-800 text-white px-3.5 py-1.5 rounded text-xs font-bold transition">✅ 核准並蓋電子章</button>
                           <button type="button" onclick="reviewStaffApp(${a.id}, 'reject')"
                               class="border border-rose-300 text-rose-700 hover:bg-rose-50 px-3 py-1.5 rounded text-xs font-semibold transition">✕ 退回補件</button>
                       </div>`
                    : '';

                return `
                    <div class="border border-slate-200 rounded-lg p-4 bg-white space-y-2.5 shadow-2xs">
                        <div class="flex flex-wrap items-start justify-between gap-2">
                            <div class="space-y-0.5">
                                <div class="flex flex-wrap items-center gap-2">
                                    <span class="font-mono text-xs text-slate-400">#${a.id}</span>
                                    <span class="font-bold text-slate-900 text-sm">${_esc(a.business_name)}</span>
                                    <span class="px-2 py-0.5 rounded text-[11px] font-bold ${statusColor(a.status)}">${_esc(a.status)}</span>
                                </div>
                                <div class="text-xs text-slate-600">
                                    申請學生：<strong>${_esc(a.student_name || a.student_id)}</strong>（<span class="font-mono">${_esc(a.student_id)}</span>${a.class_name ? ` · ${_esc(a.class_name)}` : ''}） · 送出時間：${_esc(String(a.created_at || '').slice(0, 16))}
                                </div>
                                <div class="text-xs text-amber-800 font-medium">${_esc(a.summary || '')}</div>
                            </div>
                            <a href="${_esc(a.signed_url)}" target="_blank" rel="noopener"
                                class="text-xs bg-slate-100 hover:bg-slate-200 text-slate-700 font-semibold px-2.5 py-1.5 rounded border border-slate-200 whitespace-nowrap">🖨️ 檢視簽核表 ↗</a>
                        </div>
                        <div class="flex flex-wrap items-center gap-1.5">${stepsHtml}</div>
                        ${fieldsHtml}
                        ${filesHtml}
                        ${a.thread && window.Interaction ? `<div class="flex flex-wrap items-center gap-2">${Interaction.threadButton('application', a.id, a.thread, a.business_name)}</div>` : ''}
                        ${actionsHtml}
                    </div>`;
            }).join('');
        } catch (e) {
            list.innerHTML = `<div class="text-xs text-rose-600 p-4">載入失敗：${_esc(e.message)}</div>`;
        }
    }

    async function reviewStaffApp(id, action) {
        const noteEl = document.getElementById(`appNote-${id}`);
        let note = (noteEl?.value || '').trim();
        let tag = null;
        if (action === 'reject') {
            // 退件：選原因分類＋寫原因，原因自動成為留言串的一則留言 (②統計退件原因前 5 名)
            const picked = await Interaction.askReject(`申請 #${id}`, note);
            if (!picked) return;
            ({ note, tag } = picked);
        }
        try {
            const res = await _jsonApi(`/api/applications/${id}/review`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ action, note, tag })
            });
            _toast(res.message || '已完成審核');
            await loadStaffApps();
            refreshStaffPendingSummary();
        } catch (e) {
            _toast(e.message, 'error');
        }
    }

    // ---- 2c. 獎助學金審核 ----
    async function loadStaffScholarships() {
        const list = document.getElementById('staffScholarList');
        if (!list) return;
        const status = document.getElementById('staffScholarFilter')?.value || '審核中';
        list.innerHTML = '<div class="text-xs text-slate-400 p-4 text-center">載入獎助學金申請中...</div>';
        try {
            const res = await _jsonApi(`/api/admin/scholarship-applications?status=${encodeURIComponent(status)}`);
            const items = res.data || [];
            if (!items.length) {
                list.innerHTML = '<div class="text-xs text-slate-500 p-6 text-center bg-slate-50 rounded-lg border border-dashed border-slate-200">目前沒有符合條件的獎助學金申請。</div>';
                return;
            }
            const statusColor = (s) => ({
                '審核中': 'bg-amber-100 text-amber-800',
                '已核准': 'bg-emerald-100 text-emerald-800',
                '已退回': 'bg-rose-100 text-rose-800',
                '已撤回': 'bg-slate-200 text-slate-600'
            }[s] || 'bg-slate-100 text-slate-700');

            list.innerHTML = items.map(a => {
                const filesHtml = (a.files || []).length
                    ? `<div class="flex flex-wrap items-center gap-2 text-xs"><span class="text-slate-500 font-semibold">證明文件：</span>${a.files.map(f => f.secure_doc && window.SecureDocs ? SecureDocs.fileChip(f) : `<a href="${_esc(f.url)}" target="_blank" rel="noopener" class="inline-flex items-center gap-1 bg-sky-50 hover:bg-sky-100 text-sky-800 border border-sky-200 px-2 py-0.5 rounded">📄 ${_esc(f.name)}</a>`).join('')}</div>`
                    : '';
                const certLink = a.certificate_url
                    ? `<a href="${_esc(a.certificate_url)}" target="_blank" rel="noopener" class="text-xs bg-emerald-50 hover:bg-emerald-100 text-emerald-800 border border-emerald-200 font-semibold px-2.5 py-1 rounded">🏆 核定證明 ↗</a>`
                    : '';
                const actionsHtml = a.status === '審核中'
                    ? `<div class="flex flex-wrap items-center gap-2 pt-1">
                           <input type="text" id="schNote-${a.id}" maxlength="200" placeholder="審核意見（核准選填，退回必填）"
                               class="flex-1 min-w-[180px] border border-slate-300 rounded px-2.5 py-1.5 text-xs">
                           <button type="button" onclick="reviewStaffScholarship(${a.id}, 'approve')"
                               class="bg-emerald-700 hover:bg-emerald-800 text-white px-3.5 py-1.5 rounded text-xs font-bold transition">✅ 核准並蓋電子章</button>
                           <button type="button" onclick="reviewStaffScholarship(${a.id}, 'reject')"
                               class="border border-rose-300 text-rose-700 hover:bg-rose-50 px-3 py-1.5 rounded text-xs font-semibold transition">✕ 退回</button>
                       </div>`
                    : (a.review_note ? `<div class="text-xs text-slate-600 bg-slate-50 rounded px-2.5 py-1.5">審核意見：${_esc(a.review_note)}${a.reviewer ? `（${_esc(a.reviewer)}）` : ''}</div>` : '');

                return `
                    <div class="border border-slate-200 rounded-lg p-4 bg-white space-y-2 shadow-2xs">
                        <div class="flex flex-wrap items-start justify-between gap-2">
                            <div class="space-y-0.5">
                                <div class="flex flex-wrap items-center gap-2">
                                    <span class="font-mono text-xs text-slate-400">#${a.id}</span>
                                    <span class="font-bold text-slate-900 text-sm">${_esc(a.scholarship_name)}</span>
                                    <span class="px-2 py-0.5 rounded text-[11px] font-bold ${statusColor(a.status)}">${_esc(a.status)}</span>
                                </div>
                                <div class="text-xs text-slate-600">
                                    申請學生：<strong>${_esc(a.student_name || a.student_id)}</strong>（<span class="font-mono">${_esc(a.student_id)}</span>${a.class_name ? ` · ${_esc(a.class_name)}` : ''}） · 送出時間：${_esc(String(a.submitted_at || '').slice(0, 16))}
                                </div>
                                ${a.note ? `<div class="text-xs text-slate-600">學生備註：${_esc(a.note)}</div>` : ''}
                            </div>
                            ${certLink}
                        </div>
                        ${filesHtml}
                        ${a.thread && window.Interaction ? `<div class="flex flex-wrap items-center gap-2">${Interaction.threadButton('scholarship', a.id, a.thread, a.scholarship_name)}</div>` : ''}
                        ${actionsHtml}
                    </div>`;
            }).join('');
        } catch (e) {
            list.innerHTML = `<div class="text-xs text-rose-600 p-4">載入失敗：${_esc(e.message)}</div>`;
        }
    }

    async function reviewStaffScholarship(id, action) {
        const noteEl = document.getElementById(`schNote-${id}`);
        let note = (noteEl?.value || '').trim();
        let tag = null;
        if (action === 'reject') {
            const picked = await Interaction.askReject(`獎助學金申請 #${id}`, note);
            if (!picked) return;
            ({ note, tag } = picked);
        }
        try {
            const res = await _jsonApi(`/api/admin/scholarship-applications/${id}/review`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ action, note, tag })
            });
            _toast(res.message || '獎助學金審核完成');
            await loadStaffScholarships();
            refreshStaffPendingSummary();
        } catch (e) {
            _toast(e.message, 'error');
        }
    }

    // ---- 2d. 學生請假審核 ----
    async function loadStaffLeaves() {
        const list = document.getElementById('staffLeavesList');
        if (!list) return;
        const status = document.getElementById('staffLeavesFilter')?.value || '待審核';
        list.innerHTML = '<div class="text-xs text-slate-400 p-4 text-center">載入學生請假清單中...</div>';
        try {
            const res = await _jsonApi(`/api/leave-requests/review?status=${encodeURIComponent(status)}`);
            const items = res.data || [];
            if (!items.length) {
                list.innerHTML = '<div class="text-xs text-slate-500 p-6 text-center bg-slate-50 rounded-lg border border-dashed border-slate-200">目前沒有符合條件的請假單。</div>';
                return;
            }
            const statusColor = (s) => ({
                '待審核': 'bg-amber-100 text-amber-800',
                '已核准': 'bg-emerald-100 text-emerald-800',
                '已退回': 'bg-rose-100 text-rose-800'
            }[s] || 'bg-slate-100 text-slate-700');

            list.innerHTML = items.map(r => {
                const dateRange = r.end_date && r.end_date !== r.start_date
                    ? `${r.start_date} ～ ${r.end_date}`
                    : (r.start_date || '');
                const attachCls = 'inline-flex items-center gap-1 text-xs bg-sky-50 hover:bg-sky-100 text-sky-800 border border-sky-200 px-2 py-0.5 rounded';
                const attachHtml = !r.attachment_url ? ''
                    : (window.SecureDocs ? SecureDocs.attachmentLink(r.attachment_url, r.attachment_name || '查看請假證明', attachCls)
                        : `<a href="${_esc(r.attachment_url)}" target="_blank" rel="noopener" class="${attachCls}">📎 ${_esc(r.attachment_name || '查看請假證明')}</a>`);
                const actionsHtml = r.status === '待審核'
                    ? `<div class="flex flex-wrap items-center gap-2 pt-1">
                           <input type="text" id="leaveNote-${r.id}" maxlength="255" placeholder="審核備註（核准選填，退回建議填寫原因）"
                               class="flex-1 min-w-[180px] border border-slate-300 rounded px-2.5 py-1.5 text-xs">
                           <button type="button" onclick="reviewStaffLeave(${r.id}, '已核准')"
                               class="bg-emerald-700 hover:bg-emerald-800 text-white px-3.5 py-1.5 rounded text-xs font-bold transition">✅ 核准請假</button>
                           <button type="button" onclick="reviewStaffLeave(${r.id}, '已退回')"
                               class="border border-rose-300 text-rose-700 hover:bg-rose-50 px-3 py-1.5 rounded text-xs font-semibold transition">✕ 退回</button>
                       </div>`
                    : (r.review_note ? `<div class="text-xs text-slate-600 bg-slate-50 rounded px-2.5 py-1.5">審核意見：${_esc(r.review_note)}</div>` : '');

                return `
                    <div class="border border-slate-200 rounded-lg p-4 bg-white space-y-2 shadow-2xs">
                        <div class="flex flex-wrap items-center justify-between gap-2">
                            <div class="flex flex-wrap items-center gap-2">
                                <span class="font-mono text-xs text-slate-400">#${r.id}</span>
                                <span class="px-2 py-0.5 rounded bg-indigo-50 text-indigo-800 border border-indigo-200 text-xs font-bold">${_esc(r.leave_type)}</span>
                                <strong class="text-sm text-slate-900">${_esc(r.full_name || r.student_id)}</strong>
                                <span class="font-mono text-xs text-slate-500">${_esc(r.student_id)}</span>
                                <span class="px-2 py-0.5 rounded text-[11px] font-bold ${statusColor(r.status)}">${_esc(r.status)}</span>
                            </div>
                            <div class="text-xs font-semibold text-slate-700">📅 ${_esc(dateRange)}${r.periods ? ` · 第 ${_esc(r.periods)} 節` : ' · 全天'}</div>
                        </div>
                        <div class="text-xs text-slate-700">事由：${_esc(r.reason)}</div>
                        ${attachHtml}
                        ${actionsHtml}
                    </div>`;
            }).join('');
        } catch (e) {
            list.innerHTML = `<div class="text-xs text-rose-600 p-4">載入失敗：${_esc(e.message)}</div>`;
        }
    }

    async function reviewStaffLeave(id, status) {
        const noteEl = document.getElementById(`leaveNote-${id}`);
        let note = (noteEl?.value || '').trim();
        if (status === '已退回' && !note) {
            const prompted = prompt('請輸入退回假單的原因（將通知學生）：');
            if (prompted === null) return;
            note = prompted.trim();
        }
        try {
            const res = await _jsonApi(`/api/leave-requests/${id}/review`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ status, review_note: note })
            });
            _toast(res.message || `假單已${status}`);
            await loadStaffLeaves();
            refreshStaffPendingSummary();
        } catch (e) {
            _toast(e.message, 'error');
        }
    }

    // ---- 2e. 證照與競賽審核 ----
    async function loadStaffCerts() {
        const list = document.getElementById('staffCertsList');
        if (!list) return;
        const status = document.getElementById('staffCertsFilter')?.value || '待審核';
        list.innerHTML = '<div class="text-xs text-slate-400 p-4 text-center">載入證照與競賽清單中...</div>';
        try {
            const res = await _jsonApi(`/api/campus/certs/review?status=${encodeURIComponent(status)}`);
            const items = res.data || [];
            if (!items.length) {
                list.innerHTML = '<div class="text-xs text-slate-500 p-6 text-center bg-slate-50 rounded-lg border border-dashed border-slate-200">目前沒有符合條件的證照／競賽審核案件。</div>';
                return;
            }
            const statusColor = (s) => ({
                '待審核': 'bg-amber-100 text-amber-800',
                '已通過': 'bg-emerald-100 text-emerald-800',
                '已退回': 'bg-rose-100 text-rose-800'
            }[s] || 'bg-slate-100 text-slate-700');

            list.innerHTML = items.map(c => {
                const rawFiles = Array.isArray(c.files) ? c.files : [];
                const filesHtml = rawFiles.length
                    ? `<div class="flex flex-wrap items-center gap-2 text-xs"><span class="text-slate-500 font-semibold">佐證圖檔：</span>${rawFiles.map((f, idx) => {
                        const url = typeof f === 'string' ? f : (f.url || f.file_url || '');
                        const name = typeof f === 'string' ? `附件 ${idx + 1}` : (f.name || `附件 ${idx + 1}`);
                        return url ? `<a href="${_esc(url)}" target="_blank" rel="noopener" class="inline-flex items-center gap-1 bg-sky-50 hover:bg-sky-100 text-sky-800 border border-sky-200 px-2 py-0.5 rounded">🖼️ ${_esc(name)}</a>` : '';
                    }).join('')}</div>`
                    : '';
                const actionsHtml = c.status === '待審核'
                    ? `<div class="flex flex-wrap items-center gap-2 pt-1">
                           <input type="text" id="certNote-${c.id}" maxlength="200" placeholder="審核備註（核准選填，退回必填）"
                               class="flex-1 min-w-[180px] border border-slate-300 rounded px-2.5 py-1.5 text-xs">
                           <button type="button" onclick="reviewStaffCert(${c.id}, 'approve')"
                               class="bg-emerald-700 hover:bg-emerald-800 text-white px-3.5 py-1.5 rounded text-xs font-bold transition">✅ 確認通過（同步畢業門檻）</button>
                           <button type="button" onclick="reviewStaffCert(${c.id}, 'reject')"
                               class="border border-rose-300 text-rose-700 hover:bg-rose-50 px-3 py-1.5 rounded text-xs font-semibold transition">✕ 退回</button>
                       </div>`
                    : (c.review_note ? `<div class="text-xs text-slate-600 bg-slate-50 rounded px-2.5 py-1.5">審核意見：${_esc(c.review_note)}${c.reviewer ? `（${_esc(c.reviewer)}）` : ''}</div>` : '');

                return `
                    <div class="border border-slate-200 rounded-lg p-4 bg-white space-y-2 shadow-2xs">
                        <div class="flex flex-wrap items-center justify-between gap-2">
                            <div class="flex flex-wrap items-center gap-2">
                                <span class="px-2 py-0.5 rounded bg-teal-50 text-teal-800 border border-teal-200 text-xs font-bold">${_esc(c.kind || '證照')}</span>
                                <strong class="text-sm text-slate-900">${_esc(c.name)}</strong>
                                <span class="px-2 py-0.5 rounded text-[11px] font-bold ${statusColor(c.status)}">${_esc(c.status)}</span>
                            </div>
                            <span class="text-xs text-slate-500">取得日期：${_esc(c.issue_date || '—')}</span>
                        </div>
                        <div class="text-xs text-slate-600">
                            學生：<strong>${_esc(c.student_name || c.student_id)}</strong>（<span class="font-mono">${_esc(c.student_id)}</span>${c.class_name ? ` · ${_esc(c.class_name)}` : ''}）
                            ${c.issuer ? ` · 發證／主辦單位：${_esc(c.issuer)}` : ''}
                            ${c.award ? ` · 獎項／級別：${_esc(c.award)}` : ''}
                            ${c.number ? ` · 證號：${_esc(c.number)}` : ''}
                        </div>
                        ${c.description ? `<div class="text-xs text-slate-600">說明：${_esc(c.description)}</div>` : ''}
                        ${filesHtml}
                        ${actionsHtml}
                    </div>`;
            }).join('');
        } catch (e) {
            list.innerHTML = `<div class="text-xs text-rose-600 p-4">載入失敗：${_esc(e.message)}</div>`;
        }
    }

    async function reviewStaffCert(id, action) {
        const noteEl = document.getElementById(`certNote-${id}`);
        let note = (noteEl?.value || '').trim();
        if (action === 'reject' && !note) {
            const prompted = prompt('請填寫退回原因（讓學生知道需要補充什麼）：');
            if (prompted === null) return;
            note = prompted.trim();
            if (!note) { _toast('退回請填寫原因', 'error'); return; }
        }
        try {
            const res = await _jsonApi(`/api/campus/certs/${id}/review`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ action, note })
            });
            _toast(res.message || '證照審核完成');
            await loadStaffCerts();
            refreshStaffPendingSummary();
        } catch (e) {
            _toast(e.message, 'error');
        }
    }

    // =========================================================================
    // 3. 廣播、停調課通知與家長留言回覆 (panel-comms)
    // =========================================================================
    let _broadcastTargets = null;

    async function loadStaffComms() {
        await Promise.all([
            loadParentAdvisorMessages(),
            loadBroadcastTargets(),
            loadSentNoticesStaff(),
            loadCourseChangeClassesStaff()
        ]);
        refreshStaffPendingSummary();
    }

    async function loadParentAdvisorMessages() {
        const box = document.getElementById('staffParentMsgsList');
        if (!box) return;
        const filter = document.getElementById('staffParentMsgFilter')?.value || '待回覆';
        box.innerHTML = '<div class="text-xs text-slate-400 p-4 text-center">載入家長留言中...</div>';
        try {
            const res = await _jsonApi('/api/campus/advisor-messages');
            let items = res.data || [];
            if (filter && filter !== '全部') {
                items = items.filter(m => m.status === filter);
            }
            if (!items.length) {
                box.innerHTML = '<div class="text-xs text-slate-500 p-5 text-center bg-slate-50 rounded-lg border border-dashed border-slate-200">目前沒有符合條件的家長留言。</div>';
                return;
            }
            box.innerHTML = items.map(m => `
                <div class="border ${m.status === '待回覆' ? 'border-amber-200 bg-amber-50/30' : 'border-slate-200 bg-white'} rounded-lg p-3.5 space-y-2">
                    <div class="flex flex-wrap items-center justify-between gap-2">
                        <div class="flex flex-wrap items-center gap-2">
                            <span class="px-2 py-0.5 rounded text-[11px] font-bold ${m.status === '待回覆' ? 'bg-amber-100 text-amber-800' : 'bg-emerald-100 text-emerald-800'}">${_esc(m.status)}</span>
                            <strong class="text-sm text-slate-900">${_esc(m.subject)}</strong>
                        </div>
                        <span class="text-xs text-slate-400">${_esc(String(m.created_at || '').slice(0, 16))}</span>
                    </div>
                    <div class="text-xs text-slate-600">
                        留言家長：<strong>${_esc(m.parent_name || '家長')}</strong> · 子女：${_esc(m.class_name || '')} ${_esc(m.student_name || m.student_id)}（<span class="font-mono">${_esc(m.student_id)}</span>）
                    </div>
                    <div class="text-xs sm:text-sm text-slate-800 bg-white border border-slate-200 rounded p-2.5 whitespace-pre-line">${_esc(m.content)}</div>
                    ${m.reply ? `
                        <div class="text-xs bg-emerald-50 border border-emerald-200 rounded p-2.5 space-y-1">
                            <div class="font-semibold text-emerald-900">✅ 已回覆（${_esc(m.replied_by || '')} · ${_esc(String(m.replied_at || '').slice(0, 16))}）：</div>
                            <div class="text-emerald-950 whitespace-pre-line">${_esc(m.reply)}</div>
                        </div>
                    ` : ''}
                    <div class="flex flex-wrap items-start gap-2 pt-1">
                        <textarea id="parentReplyInput-${m.id}" rows="2" maxlength="1000" placeholder="輸入給家長的回覆內容..."
                            class="flex-1 min-w-[220px] border border-slate-300 rounded px-2.5 py-1.5 text-xs bg-white">${m.reply ? _esc(m.reply) : ''}</textarea>
                        <button type="button" onclick="replyParentMessage(${m.id})"
                            class="bg-ukn-800 hover:bg-ukn-900 text-white px-3.5 py-2 rounded text-xs font-bold transition whitespace-nowrap">${m.reply ? '更新回覆' : '送出回覆'}</button>
                    </div>
                </div>
            `).join('');
        } catch (e) {
            box.innerHTML = `<div class="text-xs text-rose-600 p-4">載入失敗：${_esc(e.message)}</div>`;
        }
    }

    async function replyParentMessage(id) {
        const input = document.getElementById(`parentReplyInput-${id}`);
        const reply = (input?.value || '').trim();
        if (!reply) { _toast('請輸入回覆內容', 'error'); return; }
        try {
            const res = await _jsonApi(`/api/campus/advisor-messages/${id}/reply`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ reply })
            });
            _toast(res.message || '已回覆家長留言');
            await loadParentAdvisorMessages();
            refreshStaffPendingSummary();
        } catch (e) {
            _toast(e.message, 'error');
        }
    }

    async function loadBroadcastTargets() {
        try {
            const res = await _jsonApi('/api/campus/broadcast/targets');
            _broadcastTargets = res.data || { courses: [], departments: [], grades: [], school: 0 };
            onBroadcastTypeChange();
        } catch (e) {
            console.warn('載入廣播對象失敗:', e);
        }
    }

    function onBroadcastTypeChange() {
        const typeEl = document.getElementById('bcTargetType');
        const targetEl = document.getElementById('bcTarget');
        const targetWrap = document.getElementById('bcTargetWrap');
        if (!typeEl || !targetEl) return;
        const type = typeEl.value;
        const t = _broadcastTargets || { courses: [], departments: [], grades: [], school: 0 };
        if (type === '全校') {
            if (targetWrap) targetWrap.classList.add('hidden');
            targetEl.innerHTML = `<option value="">全校學生（共 ${t.school || 0} 位）</option>`;
            return;
        }
        if (targetWrap) targetWrap.classList.remove('hidden');
        if (type === '科系') {
            targetEl.innerHTML = (t.departments || []).map(d =>
                `<option value="${_esc(d.dept_id)}">${_esc(d.dept_name)}（${d.count} 人）</option>`
            ).join('') || '<option value="">尚無科系資料</option>';
        } else if (type === '年級') {
            targetEl.innerHTML = (t.grades || []).map(g =>
                `<option value="${_esc(g.year)}">${_esc(g.label)}（${g.count} 人）</option>`
            ).join('') || '<option value="">尚無年級資料</option>';
        } else if (type === '課程') {
            targetEl.innerHTML = (t.courses || []).map(c =>
                `<option value="${_esc(c.course_name)}">${_esc(c.course_name)}（${c.count} 人）</option>`
            ).join('') || '<option value="">尚無課程資料</option>';
        }
    }

    async function sendStaffBroadcast(e) {
        e.preventDefault();
        const target_type = document.getElementById('bcTargetType')?.value || '全校';
        const target = target_type === '全校' ? '' : (document.getElementById('bcTarget')?.value || '');
        const title = (document.getElementById('bcTitle')?.value || '').trim();
        const content = (document.getElementById('bcContent')?.value || '').trim();
        const priority = document.getElementById('bcPriority')?.value || '一般';
        const due_date = (document.getElementById('bcDueDate')?.value || '').trim();
        const reply_required = Boolean(document.getElementById('bcReplyRequired')?.checked);
        if (!title || !content) { _toast('請填寫通知標題與內容', 'error'); return; }
        try {
            const res = await _jsonApi('/api/campus/broadcast', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ target_type, target, title, content, priority, due_date, reply_required })
            });
            _toast(res.message || '廣播通知已發送');
            document.getElementById('staffBroadcastForm')?.reset();
            onBroadcastTypeChange();
            await loadSentNoticesStaff();
        } catch (err) {
            _toast(err.message, 'error');
        }
    }

    async function loadSentNoticesStaff() {
        const tbody = document.getElementById('staffSentNoticesBody');
        if (!tbody) return;
        try {
            const res = await _jsonApi('/api/campus/notices/sent');
            const items = res.data || [];
            if (!items.length) {
                tbody.innerHTML = '<tr><td colspan="6" class="p-4 text-center text-slate-400">尚未發送任何廣播或班級通知</td></tr>';
                return;
            }
            const priColor = { '緊急': 'bg-rose-100 text-rose-800', '重要': 'bg-amber-100 text-amber-800', '一般': 'bg-slate-100 text-slate-700' };
            tbody.innerHTML = items.slice(0, 30).map(n => {
                const needRemind = n.reply_required && (n.reply_count < n.total);
                return `
                    <tr class="hover:bg-slate-50 transition">
                        <td class="p-2.5 text-xs text-slate-500 font-mono">${_esc(String(n.created_at || '').slice(0, 16))}</td>
                        <td class="p-2.5 text-xs"><span class="px-1.5 py-0.5 rounded bg-emerald-50 text-emerald-800 font-semibold">${_esc(n.target_type || '班級')}</span> ${_esc(n.target_label || n.class_name || '')}</td>
                        <td class="p-2.5 font-semibold text-slate-900 cell-wrap">
                            <span class="px-1.5 py-0.5 rounded text-[10px] font-bold mr-1 ${priColor[n.priority] || ''}">${_esc(n.priority || '一般')}</span>
                            ${_esc(n.title)}
                        </td>
                        <td class="p-2.5 text-xs font-mono">${n.read_count || 0} / ${n.total || 0}</td>
                        <td class="p-2.5 text-xs font-mono">${n.reply_required ? `${n.reply_count || 0} / ${n.total || 0}` : '<span class="text-slate-400">免回條</span>'}</td>
                        <td class="p-2.5 text-center">
                            ${needRemind ? `<button type="button" onclick="remindNoticeStaff(${n.id})" class="bg-amber-600 hover:bg-amber-700 text-white px-2.5 py-1 rounded text-xs font-semibold">🔔 提醒未回覆</button>` : '<span class="text-xs text-slate-400">—</span>'}
                        </td>
                    </tr>`;
            }).join('');
        } catch (e) {
            tbody.innerHTML = `<tr><td colspan="6" class="p-4 text-center text-rose-600">載入失敗：${_esc(e.message)}</td></tr>`;
        }
    }

    async function remindNoticeStaff(id) {
        try {
            const res = await _jsonApi(`/api/campus/notices/${id}/remind`, { method: 'POST' });
            _toast(res.message || '已發送提醒');
            await loadSentNoticesStaff();
        } catch (e) {
            _toast(e.message, 'error');
        }
    }

    async function loadCourseChangeClassesStaff() {
        const sel = document.getElementById('ccClassName');
        if (!sel) return;
        try {
            const res = await _jsonApi('/api/campus/course-changes/classes');
            const classes = res.data || [];
            sel.innerHTML = classes.map(c => `<option value="${_esc(c)}">${_esc(c)}</option>`).join('') || '<option value="">尚無可選班級</option>';
            onCourseChangeKindChange();
        } catch (e) {
            console.warn('載入停調課班級失敗:', e);
        }
    }

    function onCourseChangeKindChange() {
        const kind = document.getElementById('ccKind')?.value || '停課';
        const newWrap = document.getElementById('ccNewFields');
        if (newWrap) newWrap.classList.toggle('opacity-60', kind === '停課');
        const nd = document.getElementById('ccNewDate');
        const np = document.getElementById('ccNewPeriods');
        if (nd) nd.required = (kind === '調課');
        if (np) np.required = (kind === '調課');
    }

    async function submitCourseChangeStaff(e) {
        e.preventDefault();
        const payload = {
            kind: document.getElementById('ccKind')?.value || '停課',
            class_name: document.getElementById('ccClassName')?.value || '',
            course_name: (document.getElementById('ccCourseName')?.value || '').trim(),
            teacher: (document.getElementById('ccTeacher')?.value || '').trim(),
            orig_date: document.getElementById('ccOrigDate')?.value || '',
            orig_periods: (document.getElementById('ccOrigPeriods')?.value || '').trim(),
            orig_room: (document.getElementById('ccOrigRoom')?.value || '').trim(),
            new_date: document.getElementById('ccNewDate')?.value || '',
            new_periods: (document.getElementById('ccNewPeriods')?.value || '').trim(),
            new_room: (document.getElementById('ccNewRoom')?.value || '').trim(),
            reason: (document.getElementById('ccReason')?.value || '').trim()
        };
        try {
            const res = await _jsonApi('/api/campus/course-changes', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(payload)
            });
            _toast(res.message || '已發布停／調課通知');
            document.getElementById('staffCourseChangeForm')?.reset();
            onCourseChangeKindChange();
            await loadSentNoticesStaff();
        } catch (err) {
            _toast(err.message, 'error');
        }
    }

    // =========================================================================
    // 4. 學生獎懲登錄（生輔組）與班級幹部設定 (panel-conduct)
    // =========================================================================
    async function loadConductRecordsStaff() {
        const sel = document.getElementById('conductStudentSelect');
        if (!sel) return;
        try {
            const res = await _jsonApi('/api/conduct/students');
            const students = res.data || [];
            const prev = sel.value;
            sel.innerHTML = students.map(s =>
                `<option value="${_esc(s.student_id)}">${_esc(s.student_id)} ${_esc(s.full_name || '')}${s.class_name ? ` (${_esc(s.class_name)})` : ''}</option>`
            ).join('') || '<option value="">無學生資料</option>';
            if (prev && students.some(s => s.student_id === prev)) sel.value = prev;
            const dateInput = document.getElementById('conductRecordDate');
            if (dateInput && !dateInput.value) dateInput.value = new Date().toLocaleDateString('sv-SE');
            await loadSelectedStudentConduct();
        } catch (e) {
            console.warn('載入獎懲學生名單失敗:', e);
        }
        loadCadresStaff();
    }

    async function loadSelectedStudentConduct() {
        const sid = document.getElementById('conductStudentSelect')?.value;
        const summaryBox = document.getElementById('conductStudentSummary');
        const tbody = document.getElementById('conductRecordsBody');
        if (!sid || !tbody) return;
        tbody.innerHTML = '<tr><td colspan="6" class="p-4 text-center text-slate-400">載入學生操行紀錄中...</td></tr>';
        try {
            const resp = await _jsonApi(`/api/conduct/students/${encodeURIComponent(sid)}`);
            const semesters = resp.data || [];
            const current = semesters.find(s => s.is_current) || semesters[0];
            if (summaryBox) {
                if (current) {
                    const byKey = Object.fromEntries((current.breakdown || []).map(b => [b.key, b.points]));
                    const meritPts = Number(byKey.merits || 0);
                    const attPts = Number(byKey.attendance || 0);
                    summaryBox.innerHTML = `<div class="flex flex-wrap items-center gap-3 text-xs bg-emerald-50 border border-emerald-200 rounded p-2.5 text-emerald-950">
                           <span>最新學期：<strong>${_esc(current.semester)}</strong></span>
                           <span>操行總分：<strong class="text-base">${current.score}</strong>（${_esc(current.grade)}，${current.passed ? '及格' : '<span class="text-rose-700 font-bold">不及格</span>'}）</span>
                           <span>獎懲加減：<strong>${meritPts >= 0 ? '+' : ''}${meritPts}</strong></span>
                           <span>缺曠扣分：<strong>${attPts}</strong></span>
                       </div>`;
                } else {
                    summaryBox.innerHTML = '<div class="text-xs text-slate-500">尚無學期操行成績資料</div>';
                }
            }
            const records = semesters.flatMap(sem =>
                (sem.merits || []).map(r => ({ ...r, semester: r.semester || sem.semester }))
            );
            tbody.innerHTML = records.length ? records.map(r => {
                const isMerit = ['嘉獎', '小功', '大功'].includes(r.type);
                return `
                    <tr class="hover:bg-slate-50 transition">
                        <td class="p-2.5 font-mono text-xs">${_esc(r.record_date || r.date || '')}</td>
                        <td class="p-2.5 text-xs">${_esc(r.semester || '')}</td>
                        <td class="p-2.5"><span class="px-2 py-0.5 rounded text-xs font-bold ${isMerit ? 'bg-emerald-100 text-emerald-800' : 'bg-rose-100 text-rose-800'}">${_esc(r.type)} × ${r.count}</span></td>
                        <td class="p-2.5 text-xs text-slate-700 cell-wrap">${_esc(r.reason)}</td>
                        <td class="p-2.5 text-xs text-slate-500">${_esc(r.recorded_by || '—')}</td>
                        <td class="p-2.5 text-center">
                            <button type="button" onclick="deleteConductRecordStaff(${r.id})" class="text-rose-600 hover:underline text-xs font-semibold">刪除</button>
                        </td>
                    </tr>`;
            }).join('') : '<tr><td colspan="6" class="p-4 text-center text-slate-400">此學生尚無獎懲紀錄</td></tr>';
        } catch (e) {
            tbody.innerHTML = `<tr><td colspan="6" class="p-4 text-center text-rose-600">載入失敗：${_esc(e.message)}</td></tr>`;
        }
    }

    async function addConductRecordStaff(e) {
        e.preventDefault();
        const payload = {
            student_id: document.getElementById('conductStudentSelect')?.value || '',
            type: document.getElementById('conductRecordType')?.value || '嘉獎',
            count: Number(document.getElementById('conductRecordCount')?.value || 1),
            record_date: document.getElementById('conductRecordDate')?.value || new Date().toLocaleDateString('sv-SE'),
            reason: (document.getElementById('conductRecordReason')?.value || '').trim()
        };
        if (!payload.student_id || !payload.reason) { _toast('請選擇學生並填寫獎懲事由', 'error'); return; }
        try {
            const res = await _jsonApi('/api/conduct/records', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(payload)
            });
            _toast(res.message || '獎懲紀錄已登錄');
            const reasonEl = document.getElementById('conductRecordReason');
            if (reasonEl) reasonEl.value = '';
            await loadSelectedStudentConduct();
        } catch (err) {
            _toast(err.message, 'error');
        }
    }

    async function deleteConductRecordStaff(id) {
        if (!confirm('確定要刪除這筆學生獎懲紀錄嗎？刪除後學生操行分數將即時重算。')) return;
        try {
            const res = await _jsonApi(`/api/conduct/records/${id}`, { method: 'DELETE' });
            _toast(res.message || '已刪除獎懲紀錄');
            await loadSelectedStudentConduct();
        } catch (e) {
            _toast(e.message, 'error');
        }
    }

    async function loadCadresStaff(selectedClass) {
        const clsSel = document.getElementById('cadreClassSelect');
        const stuSel = document.getElementById('cadreStudentSelect');
        const posSel = document.getElementById('cadrePositionSelect');
        const tbody = document.getElementById('cadreTableBody');
        if (!clsSel || !tbody) return;
        const targetClass = selectedClass || clsSel.value || '';
        const q = targetClass ? `?class_name=${encodeURIComponent(targetClass)}` : '';
        try {
            const res = await _jsonApi(`/api/campus/records/cadres${q}`);
            const classes = res.classes || [];
            clsSel.innerHTML = classes.map(c => `<option value="${_esc(c)}" ${c === res.class_name ? 'selected' : ''}>${_esc(c)}</option>`).join('');
            if (stuSel) {
                stuSel.innerHTML = (res.students || []).map(s => `<option value="${_esc(s.student_id)}">${_esc(s.student_id)} ${_esc(s.full_name)}</option>`).join('');
            }
            if (posSel && !posSel.options.length) {
                const positions = [...(res.positions || []), '課程小老師'];
                posSel.innerHTML = positions.map(p => `<option value="${_esc(p)}">${_esc(p)}</option>`).join('');
            }
            onCadrePositionChange();
            const cadres = res.cadres || [];
            tbody.innerHTML = cadres.length ? cadres.map(c => `
                <tr class="hover:bg-slate-50 transition">
                    <td class="p-2.5 font-semibold text-slate-900">${_esc(c.item)}${c.reason ? `（${_esc(c.reason)}）` : ''}</td>
                    <td class="p-2.5"><span class="font-mono text-xs">${_esc(c.student_id)}</span> ${_esc(c.full_name || '')}</td>
                    <td class="p-2.5 text-xs text-slate-500">${_esc(c.semester || '')}</td>
                    <td class="p-2.5 text-center">
                        <button type="button" onclick="removeCadreStaff(${c.id})" class="text-rose-600 hover:underline text-xs font-semibold">取消</button>
                    </td>
                </tr>`).join('') : '<tr><td colspan="4" class="p-4 text-center text-slate-400">本班本學期尚未指派幹部</td></tr>';
        } catch (e) {
            tbody.innerHTML = `<tr><td colspan="4" class="p-4 text-center text-rose-600">載入失敗：${_esc(e.message)}</td></tr>`;
        }
    }

    function onCadrePositionChange() {
        const pos = document.getElementById('cadrePositionSelect')?.value || '';
        const wrap = document.getElementById('cadreSubjectWrap');
        const input = document.getElementById('cadreSubjectInput');
        const isTutor = pos === '課程小老師';
        if (wrap) wrap.classList.toggle('hidden', !isTutor);
        if (input) input.required = isTutor;
    }

    async function saveCadreStaff(e) {
        e.preventDefault();
        const item = document.getElementById('cadrePositionSelect')?.value || '';
        const payload = {
            student_id: document.getElementById('cadreStudentSelect')?.value || '',
            item,
            reason: item === '課程小老師' ? (document.getElementById('cadreSubjectInput')?.value || '').trim() : ''
        };
        try {
            const res = await _jsonApi('/api/campus/records/cadres', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(payload)
            });
            _toast(res.message || '幹部指派成功');
            const subInput = document.getElementById('cadreSubjectInput');
            if (subInput) subInput.value = '';
            await loadCadresStaff(document.getElementById('cadreClassSelect')?.value);
        } catch (err) {
            _toast(err.message, 'error');
        }
    }

    async function removeCadreStaff(id) {
        if (!confirm('確定要取消這筆幹部指派嗎？')) return;
        try {
            const res = await _jsonApi(`/api/campus/records/${id}`, { method: 'DELETE' });
            _toast(res.message || '已取消幹部');
            await loadCadresStaff(document.getElementById('cadreClassSelect')?.value);
        } catch (e) {
            _toast(e.message, 'error');
        }
    }

    // =========================================================================
    // 5. 老師辦公室名錄（異動送管理員審核後上架學生端）(panel-faculty)
    // =========================================================================
    let _teacherDirCache = [];

    async function loadTeacherDirectoryStaff() {
        const tbody = document.getElementById('teacherDirTableBody');
        if (!tbody) return;
        tbody.innerHTML = '<tr><td colspan="6" class="p-4 text-center text-slate-400">載入老師辦公室名錄中...</td></tr>';
        try {
            const res = await _jsonApi('/api/admin/teachers');
            _teacherDirCache = res.data || [];
            const bSel = document.getElementById('tdBuilding');
            if (bSel && (res.buildings || []).length) {
                const prev = bSel.value;
                bSel.innerHTML = '<option value="">請選擇大樓</option>' + res.buildings.map(b =>
                    `<option value="${_esc(b.code)}">${_esc(b.code)} · ${_esc(b.name)}</option>`
                ).join('');
                if (prev) bSel.value = prev;
            }
            const statusColor = (s) => ({
                '已核准': 'bg-emerald-100 text-emerald-800',
                '待審核': 'bg-amber-100 text-amber-800',
                '退回': 'bg-rose-100 text-rose-800'
            }[s] || 'bg-slate-100 text-slate-700');

            tbody.innerHTML = _teacherDirCache.length ? _teacherDirCache.map(t => `
                <tr class="hover:bg-slate-50 transition">
                    <td class="p-2.5 font-bold text-slate-900">${_esc(t.name)} <span class="text-xs font-normal text-slate-500">${_esc(t.title || '')}</span></td>
                    <td class="p-2.5 text-xs text-slate-700">${_esc(t.dept || t.unit || '—')}</td>
                    <td class="p-2.5 text-xs font-mono">${_esc(t.building || '')} ${_esc(t.office || '—')}${t.floor ? ` (${t.floor}F)` : ''}</td>
                    <td class="p-2.5 text-xs text-slate-600">${_esc(t.ext || '—')}${t.email ? `<div class="text-[11px] text-slate-400">${_esc(t.email)}</div>` : ''}</td>
                    <td class="p-2.5 text-xs">
                        <span class="px-2 py-0.5 rounded font-bold ${statusColor(t.status)}">${_esc(t.status || '已核准')}${t.pending_action ? `（${_esc(t.pending_action)}）` : ''}</span>
                        ${t.review_note ? `<div class="text-[11px] text-rose-700 mt-0.5">${_esc(t.review_note)}</div>` : ''}
                    </td>
                    <td class="p-2.5 text-center space-x-2 whitespace-nowrap">
                        <button type="button" onclick="editTeacherDirectoryStaff(${t.id})" class="text-ukn-700 hover:underline text-xs font-semibold">編輯</button>
                        <button type="button" onclick="deleteTeacherDirectoryStaff(${t.id})" class="text-rose-600 hover:underline text-xs font-semibold">刪除</button>
                    </td>
                </tr>`).join('') : '<tr><td colspan="6" class="p-4 text-center text-slate-400">尚無老師辦公室資料</td></tr>';
        } catch (e) {
            tbody.innerHTML = `<tr><td colspan="6" class="p-4 text-center text-rose-600">載入失敗：${_esc(e.message)}</td></tr>`;
        }
    }

    function resetTeacherDirForm() {
        document.getElementById('teacherDirForm')?.reset();
        const idEl = document.getElementById('tdId');
        if (idEl) idEl.value = '';
        const titleEl = document.getElementById('tdFormTitle');
        if (titleEl) titleEl.textContent = '新增老師辦公室資料（送交系統管理員審核）';
    }

    function editTeacherDirectoryStaff(id) {
        const t = _teacherDirCache.find(x => x.id === id);
        if (!t) return;
        const src = (t.status === '待審核' && t.pending_data) ? { ...t, ...t.pending_data } : t;
        document.getElementById('tdId').value = t.id;
        document.getElementById('tdName').value = src.name || '';
        document.getElementById('tdTitle').value = src.title || '';
        document.getElementById('tdDept').value = src.dept || '';
        document.getElementById('tdUnit').value = src.unit || '';
        document.getElementById('tdBuilding').value = src.building || '';
        document.getElementById('tdOffice').value = src.office || '';
        document.getElementById('tdExt').value = src.ext || '';
        document.getElementById('tdEmail').value = src.email || '';
        const titleEl = document.getElementById('tdFormTitle');
        if (titleEl) titleEl.textContent = `編輯「${t.name}」（異動將送管理員審核）`;
        document.getElementById('teacherDirForm')?.scrollIntoView({ behavior: 'smooth', block: 'center' });
    }

    async function saveTeacherDirectoryStaff(e) {
        e.preventDefault();
        const id = document.getElementById('tdId')?.value;
        const payload = {
            name: (document.getElementById('tdName')?.value || '').trim(),
            title: (document.getElementById('tdTitle')?.value || '').trim(),
            dept: (document.getElementById('tdDept')?.value || '').trim(),
            unit: (document.getElementById('tdUnit')?.value || '').trim(),
            building: document.getElementById('tdBuilding')?.value || '',
            office: (document.getElementById('tdOffice')?.value || '').trim(),
            ext: (document.getElementById('tdExt')?.value || '').trim(),
            email: (document.getElementById('tdEmail')?.value || '').trim()
        };
        try {
            const res = await _jsonApi(id ? `/api/admin/teachers/${id}` : '/api/admin/teachers', {
                method: id ? 'PUT' : 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(payload)
            });
            _toast(res.message || '已送出老師辦公室異動');
            resetTeacherDirForm();
            await loadTeacherDirectoryStaff();
        } catch (err) {
            _toast(err.message, 'error');
        }
    }

    async function deleteTeacherDirectoryStaff(id) {
        const t = _teacherDirCache.find(x => x.id === id);
        if (!confirm(`確定要刪除／申請刪除「${t?.name || id}」的辦公室資料嗎？`)) return;
        try {
            const res = await _jsonApi(`/api/admin/teachers/${id}`, { method: 'DELETE' });
            _toast(res.message || '已送出刪除');
            await loadTeacherDirectoryStaff();
        } catch (e) {
            _toast(e.message, 'error');
        }
    }

    // =========================================================================
    // 6. 報表與文件庫 (panel-reports)
    // =========================================================================
    async function loadStaffReports() {
        const tbody = document.getElementById('staffReportsTableBody');
        if (!tbody) return;
        tbody.innerHTML = '<tr><td colspan="6" class="p-4 text-center text-slate-400">載入報表文件清單中...</td></tr>';
        try {
            const [listRes, catRes] = await Promise.all([
                _jsonApi('/api/campus/reports'),
                _jsonApi('/api/campus/reports/categories').catch(() => ({ data: [] }))
            ]);
            const dl = document.getElementById('reportCatOptions');
            if (dl) {
                const cats = (catRes.data || []).map(c => typeof c === 'string' ? c : (c.category || c.name || '')).filter(Boolean);
                const defaults = ['教務報表', '學務公告', '獎助辦法', '總務表單', '校務統計'];
                const merged = [...new Set([...cats, ...defaults])];
                dl.innerHTML = merged.map(c => `<option value="${_esc(c)}"></option>`).join('');
            }
            const items = listRes.data || [];
            tbody.innerHTML = items.length ? items.map(f => {
                const roles = Array.isArray(f.allowed_roles) ? f.allowed_roles : ['all'];
                const roleLabel = roles.includes('all') ? '全體公開' : roles.join('、');
                return `
                    <tr class="hover:bg-slate-50 transition">
                        <td class="p-3">
                            <div class="font-bold text-slate-900">${_esc(f.title)}</div>
                            ${f.description ? `<div class="text-xs text-slate-500">${_esc(f.description)}</div>` : ''}
                        </td>
                        <td class="p-3 text-xs"><span class="px-2 py-0.5 rounded bg-emerald-50 text-emerald-800 border border-emerald-200 font-semibold">${_esc(f.category)}</span></td>
                        <td class="p-3 text-xs text-slate-600">${_esc(roleLabel)}</td>
                        <td class="p-3 text-xs font-mono text-slate-600">${f.download_count || 0} 次</td>
                        <td class="p-3 text-xs text-slate-500">${_esc(f.uploaded_by || '')}<div class="font-mono text-[11px] text-slate-400">${_esc(String(f.uploaded_at || '').slice(0, 16))}</div></td>
                        <td class="p-3 text-center space-x-2 whitespace-nowrap">
                            <a href="/api/campus/reports/${f.id}/download" target="_blank" rel="noopener" class="text-ukn-700 hover:underline text-xs font-semibold">下載</a>
                            <button type="button" onclick="deleteStaffReport(${f.id})" class="text-rose-600 hover:underline text-xs font-semibold">刪除</button>
                        </td>
                    </tr>`;
            }).join('') : '<tr><td colspan="6" class="p-6 text-center text-slate-400">目前尚無上傳的報表或文件</td></tr>';
        } catch (e) {
            tbody.innerHTML = `<tr><td colspan="6" class="p-4 text-center text-rose-600">載入失敗：${_esc(e.message)}</td></tr>`;
        }
    }

    async function uploadStaffReport(e) {
        e.preventDefault();
        const form = e.target;
        const fileInput = document.getElementById('repFile');
        if (!fileInput?.files?.[0]) { _toast('請選擇要上傳的 PDF 或圖片檔案', 'error'); return; }
        const checkedRoles = [...form.querySelectorAll('input[name="repRole"]:checked')].map(el => el.value);
        const allowedRoles = (!checkedRoles.length || checkedRoles.includes('all')) ? 'all' : checkedRoles.join(',');
        const fd = new FormData();
        fd.append('title', (document.getElementById('repTitle')?.value || '').trim());
        fd.append('category', (document.getElementById('repCategory')?.value || '').trim());
        fd.append('description', (document.getElementById('repDesc')?.value || '').trim());
        fd.append('allowed_roles', allowedRoles);
        fd.append('file', fileInput.files[0]);
        try {
            const res = await _jsonApi('/api/campus/reports', { method: 'POST', body: fd });
            _toast(res.message || '報表文件上傳成功');
            form.reset();
            await loadStaffReports();
        } catch (err) {
            _toast(err.message, 'error');
        }
    }

    async function deleteStaffReport(id) {
        if (!confirm('確定要刪除這份報表文件嗎？')) return;
        try {
            const res = await _jsonApi(`/api/campus/reports/${id}`, { method: 'DELETE' });
            _toast(res.message || '已刪除文件');
            await loadStaffReports();
        } catch (e) {
            _toast(e.message, 'error');
        }
    }

    // =========================================================================
    // 7. 學校公告管理（行政人員新增／修改／下架最新消息）
    // =========================================================================
    let _announcementsCache = [];

    async function loadStaffAnnouncements() {
        const list = document.getElementById('staffAnnouncementsList');
        if (!list) return;
        list.innerHTML = '<div class="text-xs text-slate-400 p-4 text-center">載入公告清單中...</div>';
        try {
            const res = await _jsonApi('/api/admin/announcements');
            _announcementsCache = res.data || [];
            if (!_announcementsCache.length) {
                list.innerHTML = '<div class="text-xs text-slate-500 p-4 text-center bg-slate-50 rounded border border-dashed border-slate-200">目前尚無公告。</div>';
                return;
            }
            list.innerHTML = _announcementsCache.map(a => `
                <div class="bg-white border border-slate-200 rounded-lg p-3.5 flex flex-wrap items-start justify-between gap-3">
                    <div class="space-y-1 min-w-0 flex-1">
                        <div class="flex flex-wrap items-center gap-2 text-xs">
                            <span class="px-2 py-0.5 rounded bg-ukn-50 text-ukn-800 font-semibold">${_esc(a.office || '行政處室')}</span>
                            <span class="px-2 py-0.5 rounded bg-slate-100 text-slate-600">${_esc(a.target_class || '全校公告')}</span>
                            <span class="text-slate-400 font-mono">${_esc(a.publish_date || '')}</span>
                        </div>
                        <div class="font-bold text-slate-900 text-sm">${_esc(a.title)}</div>
                        ${a.content ? `<p class="text-xs text-slate-600 whitespace-pre-line">${_esc(a.content)}</p>` : ''}
                    </div>
                    <div class="flex gap-1.5 shrink-0">
                        <button type="button" onclick="editStaffAnnouncement(${Number(a.id)})" class="border border-slate-300 hover:border-ukn-500 text-slate-700 px-2.5 py-1 rounded text-xs">編輯</button>
                        <button type="button" onclick="deleteStaffAnnouncement(${Number(a.id)})" class="border border-rose-300 text-rose-700 hover:bg-rose-50 px-2.5 py-1 rounded text-xs">刪除</button>
                    </div>
                </div>`).join('');
        } catch (e) {
            list.innerHTML = `<div class="text-xs text-rose-600 p-4">${_esc(e.message)}</div>`;
        }
    }

    function resetStaffAnnouncementForm() {
        const f = document.getElementById('staffAnnouncementForm');
        if (f) f.reset();
        const idEl = document.getElementById('annEditId');
        if (idEl) idEl.value = '';
        const btn = document.getElementById('annSubmitBtn');
        if (btn) btn.textContent = '發布公告';
    }

    function editStaffAnnouncement(id) {
        const a = _announcementsCache.find(x => Number(x.id) === Number(id));
        if (!a) return;
        document.getElementById('annEditId').value = String(a.id);
        document.getElementById('annTitle').value = a.title || '';
        document.getElementById('annOffice').value = a.office || '';
        document.getElementById('annDate').value = String(a.publish_date || '').slice(0, 10);
        document.getElementById('annTargetClass').value = a.target_class || '';
        document.getElementById('annUrl').value = a.url && a.url !== '#' ? a.url : '';
        document.getElementById('annContent').value = a.content || '';
        const btn = document.getElementById('annSubmitBtn');
        if (btn) btn.textContent = '儲存修改';
        document.getElementById('staffAnnouncementForm')?.scrollIntoView({ behavior: 'smooth', block: 'center' });
    }

    async function saveStaffAnnouncement(ev) {
        ev.preventDefault();
        const id = document.getElementById('annEditId')?.value || '';
        const payload = {
            title: document.getElementById('annTitle').value.trim(),
            office: document.getElementById('annOffice').value.trim(),
            publish_date: document.getElementById('annDate').value.trim(),
            target_class: document.getElementById('annTargetClass').value.trim(),
            url: document.getElementById('annUrl').value.trim() || '#',
            content: document.getElementById('annContent').value.trim(),
        };
        try {
            const res = await _jsonApi(id ? `/api/admin/announcements/${encodeURIComponent(id)}` : '/api/admin/announcements', {
                method: id ? 'PUT' : 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(payload),
            });
            _toast(res.message || '已儲存公告');
            resetStaffAnnouncementForm();
            await loadStaffAnnouncements();
        } catch (e) {
            _toast(e.message, 'error');
        }
    }

    async function deleteStaffAnnouncement(id) {
        if (!confirm('確定要刪除這則公告嗎？')) return;
        try {
            const res = await _jsonApi(`/api/admin/announcements/${encodeURIComponent(id)}`, { method: 'DELETE' });
            _toast(res.message || '已刪除公告');
            await loadStaffAnnouncements();
        } catch (e) {
            _toast(e.message, 'error');
        }
    }

    // =========================================================================
    // 8. 獎助學金項目管理（行政人員維護獎助學金目錄）
    // =========================================================================
    let _scholarshipsCatalogCache = [];

    async function loadStaffScholarshipsCatalog() {
        const list = document.getElementById('staffScholarshipsCatalogList');
        if (!list) return;
        list.innerHTML = '<div class="text-xs text-slate-400 p-4 text-center">載入獎助學金清單中...</div>';
        try {
            const res = await _jsonApi('/api/admin/scholarships');
            _scholarshipsCatalogCache = res.data || [];
            if (!_scholarshipsCatalogCache.length) {
                list.innerHTML = '<div class="text-xs text-slate-500 p-4 text-center bg-slate-50 rounded border border-dashed border-slate-200">目前尚無獎助學金項目。</div>';
                return;
            }
            list.innerHTML = _scholarshipsCatalogCache.map(s => `
                <div class="bg-white border border-slate-200 rounded-lg p-3.5 flex flex-wrap items-start justify-between gap-3">
                    <div class="space-y-1 min-w-0 flex-1">
                        <div class="flex flex-wrap items-center gap-2 text-xs">
                            <span class="px-2 py-0.5 rounded bg-emerald-50 text-emerald-800 font-semibold">${_esc(s.provider || '校內')}</span>
                            ${s.amount ? `<span class="font-mono font-bold text-slate-800">NT$ ${Number(s.amount).toLocaleString()}</span>` : ''}
                            <span class="text-slate-500">截止 ${_esc(s.deadline || '')}</span>
                            ${s.departments ? `<span class="px-1.5 py-0.5 rounded bg-slate-100 text-slate-600">科系：${_esc(s.departments)}</span>` : '<span class="text-slate-400">全校</span>'}
                        </div>
                        <div class="font-bold text-slate-900 text-sm">${_esc(s.name)}</div>
                        ${s.description ? `<p class="text-xs text-slate-600">${_esc(s.description)}</p>` : ''}
                    </div>
                    <div class="flex gap-1.5 shrink-0">
                        <button type="button" onclick="editStaffScholarship(${Number(s.id)})" class="border border-slate-300 hover:border-ukn-500 text-slate-700 px-2.5 py-1 rounded text-xs">編輯</button>
                        <button type="button" onclick="deleteStaffScholarship(${Number(s.id)})" class="border border-rose-300 text-rose-700 hover:bg-rose-50 px-2.5 py-1 rounded text-xs">刪除</button>
                    </div>
                </div>`).join('');
        } catch (e) {
            list.innerHTML = `<div class="text-xs text-rose-600 p-4">${_esc(e.message)}</div>`;
        }
    }

    function resetStaffScholarshipForm() {
        const f = document.getElementById('staffScholarshipForm');
        if (f) f.reset();
        const idEl = document.getElementById('schEditId');
        if (idEl) idEl.value = '';
        const btn = document.getElementById('schSubmitBtn');
        if (btn) btn.textContent = '新增獎助學金';
    }

    function editStaffScholarship(id) {
        const s = _scholarshipsCatalogCache.find(x => Number(x.id) === Number(id));
        if (!s) return;
        document.getElementById('schEditId').value = String(s.id);
        document.getElementById('schName').value = s.name || '';
        document.getElementById('schProvider').value = s.provider || '校內';
        document.getElementById('schDeadline').value = String(s.deadline || '').slice(0, 10);
        document.getElementById('schAmount').value = s.amount ?? '';
        document.getElementById('schMinGrade').value = s.min_grade ?? '';
        document.getElementById('schMaxGrade').value = s.max_grade ?? '';
        document.getElementById('schMinGpa').value = s.min_gpa ?? '';
        document.getElementById('schMinConduct').value = s.min_conduct ?? '';
        document.getElementById('schNoFail').checked = !!s.no_fail_required;
        document.getElementById('schDepts').value = s.departments || '';
        document.getElementById('schIdentity').value = s.identity_required || '';
        document.getElementById('schApplyUrl').value = s.apply_url || '';
        document.getElementById('schAnnUrl').value = s.announcement_url || '';
        document.getElementById('schDesc').value = s.description || '';
        const btn = document.getElementById('schSubmitBtn');
        if (btn) btn.textContent = '儲存修改';
        document.getElementById('staffScholarshipForm')?.scrollIntoView({ behavior: 'smooth', block: 'center' });
    }

    async function saveStaffScholarship(ev) {
        ev.preventDefault();
        const id = document.getElementById('schEditId')?.value || '';
        const payload = {
            name: document.getElementById('schName').value.trim(),
            provider: document.getElementById('schProvider').value,
            deadline: document.getElementById('schDeadline').value.trim(),
            amount: document.getElementById('schAmount').value.trim(),
            min_grade: document.getElementById('schMinGrade').value.trim(),
            max_grade: document.getElementById('schMaxGrade').value.trim(),
            min_gpa: document.getElementById('schMinGpa').value.trim(),
            min_conduct: document.getElementById('schMinConduct').value.trim(),
            no_fail_required: document.getElementById('schNoFail').checked ? 1 : 0,
            departments: document.getElementById('schDepts').value.trim(),
            identity_required: document.getElementById('schIdentity').value.trim(),
            apply_url: document.getElementById('schApplyUrl').value.trim(),
            announcement_url: document.getElementById('schAnnUrl').value.trim(),
            description: document.getElementById('schDesc').value.trim(),
        };
        try {
            const res = await _jsonApi(id ? `/api/admin/scholarships/${encodeURIComponent(id)}` : '/api/admin/scholarships', {
                method: id ? 'PUT' : 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(payload),
            });
            _toast(res.message || '已儲存獎助學金');
            resetStaffScholarshipForm();
            await loadStaffScholarshipsCatalog();
        } catch (e) {
            _toast(e.message, 'error');
        }
    }

    async function deleteStaffScholarship(id) {
        if (!confirm('確定要刪除這筆獎助學金項目嗎？')) return;
        try {
            const res = await _jsonApi(`/api/admin/scholarships/${encodeURIComponent(id)}`, { method: 'DELETE' });
            _toast(res.message || '已刪除獎助學金項目');
            await loadStaffScholarshipsCatalog();
        } catch (e) {
            _toast(e.message, 'error');
        }
    }

    // 匯出至全域給 HTML onclick/onsubmit 與 admin-core.js 呼叫
    window.loadStaffAnnouncements = loadStaffAnnouncements;
    window.resetStaffAnnouncementForm = resetStaffAnnouncementForm;
    window.editStaffAnnouncement = editStaffAnnouncement;
    window.saveStaffAnnouncement = saveStaffAnnouncement;
    window.deleteStaffAnnouncement = deleteStaffAnnouncement;
    window.loadStaffScholarshipsCatalog = loadStaffScholarshipsCatalog;
    window.resetStaffScholarshipForm = resetStaffScholarshipForm;
    window.editStaffScholarship = editStaffScholarship;
    window.saveStaffScholarship = saveStaffScholarship;
    window.deleteStaffScholarship = deleteStaffScholarship;
    window.refreshStaffPendingSummary = refreshStaffPendingSummary;
    window.openStaffApprovals = openStaffApprovals;
    window.switchApprovalSubTab = switchApprovalSubTab;
    window.loadStaffApprovals = loadStaffApprovals;
    window.loadStaffSeal = loadStaffSeal;
    window.uploadStaffSeal = uploadStaffSeal;
    window.resetStaffSeal = resetStaffSeal;
    window.openStaffPhoneSign = openStaffPhoneSign;
    window.closeStaffPhoneSign = closeStaffPhoneSign;
    window.loadStaffApps = loadStaffApps;
    window.reviewStaffApp = reviewStaffApp;
    window.loadStaffScholarships = loadStaffScholarships;
    window.reviewStaffScholarship = reviewStaffScholarship;
    window.loadStaffLeaves = loadStaffLeaves;
    window.reviewStaffLeave = reviewStaffLeave;
    window.loadStaffCerts = loadStaffCerts;
    window.reviewStaffCert = reviewStaffCert;
    window.loadStaffComms = loadStaffComms;
    window.loadParentAdvisorMessages = loadParentAdvisorMessages;
    window.replyParentMessage = replyParentMessage;
    window.onBroadcastTypeChange = onBroadcastTypeChange;
    window.sendStaffBroadcast = sendStaffBroadcast;
    window.loadSentNoticesStaff = loadSentNoticesStaff;
    window.remindNoticeStaff = remindNoticeStaff;
    window.onCourseChangeKindChange = onCourseChangeKindChange;
    window.submitCourseChangeStaff = submitCourseChangeStaff;
    window.loadConductRecordsStaff = loadConductRecordsStaff;
    window.loadSelectedStudentConduct = loadSelectedStudentConduct;
    window.addConductRecordStaff = addConductRecordStaff;
    window.deleteConductRecordStaff = deleteConductRecordStaff;
    window.loadCadresStaff = loadCadresStaff;
    window.onCadrePositionChange = onCadrePositionChange;
    window.saveCadreStaff = saveCadreStaff;
    window.removeCadreStaff = removeCadreStaff;
    window.loadTeacherDirectoryStaff = loadTeacherDirectoryStaff;
    window.resetTeacherDirForm = resetTeacherDirForm;
    window.editTeacherDirectoryStaff = editTeacherDirectoryStaff;
    window.saveTeacherDirectoryStaff = saveTeacherDirectoryStaff;
    window.deleteTeacherDirectoryStaff = deleteTeacherDirectoryStaff;
    window.loadStaffReports = loadStaffReports;
    window.uploadStaffReport = uploadStaffReport;
    window.deleteStaffReport = deleteStaffReport;
})();
