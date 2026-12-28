// -*- coding: utf-8 -*-
/**
 * Smart UKN 核心校務管理與系統稽核前端引擎 (admin-core.js)
 * 涵蓋全套 13 張核心資料表之 CRUD 維護與稽核監控
 */

let coreDataCache = {
    users: [],
    departments: [],
    courses: [],
    gradReqs: [],
    categories: [],
    synonyms: [],
    auditLogs: [],
    searchLogs: [],
    unmatched: [],
    studentCredits: [],
    attendance: [],
    studentRecords: []
};

// 輔助函式：逸出 HTML 避免 XSS
function escapeHtml(str) {
    if (str === null || str === undefined) return '';
    return String(str)
        .replace(/&/g, '&amp;')
        .replace(/</g, '&lt;')
        .replace(/>/g, '&gt;')
        .replace(/"/g, '&quot;')
        .replace(/'/g, '&#039;');
}

// 簡易 Toast 提示
function showAdminToast(msg, type = 'success') {
    let toast = document.getElementById('adminToast');
    if (!toast) {
        toast = document.createElement('div');
        toast.id = 'adminToast';
        toast.className = 'fixed bottom-5 right-5 z-50 px-4 py-3 rounded shadow-lg text-white font-medium text-xs sm:text-sm transition-opacity duration-300 pointer-events-none';
        document.body.appendChild(toast);
    }
    toast.style.backgroundColor = type === 'success' ? '#059669' : '#dc2626';
    toast.innerHTML = `<div class="flex items-center gap-2"><span>${type === 'success' ? '✅' : '⚠️'}</span><span>${escapeHtml(msg)}</span></div>`;
    toast.style.opacity = '1';
    setTimeout(() => { toast.style.opacity = '0'; }, 3200);
}

// 通用後端請求包裝（含寫入防連點鎖定）
let _adminMutatingInFlight = false;
async function adminFetch(url, options = {}) {
    const method = (options.method || 'GET').toUpperCase();
    const isMutating = ['POST', 'PUT', 'DELETE'].includes(method);
    if (isMutating) {
        if (_adminMutatingInFlight) {
            showAdminToast('系統正在處理上一筆變更，請勿重複連點', 'error');
            throw new Error('請求處理中');
        }
        _adminMutatingInFlight = true;
    }
    try {
        const res = await fetch(url, {
            ...options,
            headers: {
                'Content-Type': 'application/json',
                ...(options.headers || {})
            }
        });
        const data = await res.json().catch(() => ({}));
        if (!res.ok || data.status === 'error') {
            throw new Error(data.message || `請求失敗 (${res.status})`);
        }
        return data;
    } catch (err) {
        if (err.message !== '請求處理中') {
            showAdminToast(err.message, 'error');
        }
        throw err;
    } finally {
        if (isMutating) {
            _adminMutatingInFlight = false;
        }
    }
}

// ==========================================
// 1. 資料庫狀態與快速身分認證
// ==========================================
async function refreshDbStatus() {
    try {
        const res = await fetch('/api/admin/db-status');
        const data = await res.json();
        if (data.status === 'success') {
            const badge = document.getElementById('dbModeText');
            if (badge) {
                badge.innerHTML = `<strong>${escapeHtml(data.engine)}</strong> <span class="text-[10px] opacity-75">(${data.table_counts.users || 0}帳號 / ${data.table_counts.course_map || 0}課程 / ${data.table_counts.audit_logs || 0}日誌)</span>`;
            }
            const statUsers = document.getElementById('statUsers');
            if (statUsers) statUsers.textContent = data.table_counts.users || 0;
            const statDepts = document.getElementById('statDepts');
            if (statDepts) statDepts.textContent = data.table_counts.departments || 0;
            const statCourses = document.getElementById('statCourses');
            if (statCourses) statCourses.textContent = data.table_counts.course_map || 0;
            const statAudit = document.getElementById('statAuditCount');
            if (statAudit) statAudit.textContent = data.table_counts.audit_logs || 0;
            const statGradReqs = document.getElementById('statGradReqs');
            if (statGradReqs) statGradReqs.textContent = data.table_counts.graduation_requirements || 0;
            const statCategories = document.getElementById('statCategories');
            if (statCategories) statCategories.textContent = data.table_counts.knowledge_categories || 0;
            const statSynonyms = document.getElementById('statSynonyms');
            if (statSynonyms) statSynonyms.textContent = data.table_counts.synonym_dictionary || 0;
            const statUnmatched = document.getElementById('statUnmatched');
            if (statUnmatched) statUnmatched.textContent = data.table_counts.unmatched_queries || 0;
            const statMeetings = document.getElementById('statMeetings');
            if (statMeetings) statMeetings.textContent = data.table_counts.meetings || 0;

            const uBadge = document.getElementById('usersCountBadge');
            if (uBadge) uBadge.textContent = data.table_counts.users || 0;
            const dBadge = document.getElementById('deptCountBadge');
            if (dBadge) dBadge.textContent = data.table_counts.departments || 0;
            const cBadge = document.getElementById('courseCountBadge');
            if (cBadge) cBadge.textContent = data.table_counts.course_map || 0;
            const gBadge = document.getElementById('gradReqCountBadge');
            if (gBadge) gBadge.textContent = data.table_counts.graduation_requirements || 0;
            const catBadge = document.getElementById('catCountBadge');
            if (catBadge) catBadge.textContent = data.table_counts.knowledge_categories || 0;
            const sBadge = document.getElementById('synonymCountBadge');
            if (sBadge) sBadge.textContent = data.table_counts.synonym_dictionary || 0;
            const aBadge = document.getElementById('auditCountBadge');
            if (aBadge) aBadge.textContent = data.table_counts.audit_logs || 0;
            const umBadge = document.getElementById('unmatchedBadge');
            if (umBadge) umBadge.textContent = data.table_counts.unmatched_queries || 0;
            const mtgBadge = document.getElementById('meetingCountBadge');
            if (mtgBadge && data.table_counts.meetings !== undefined) mtgBadge.textContent = data.table_counts.meetings;
        }
    } catch (e) {
        console.warn('DB 狀態取得失敗:', e);
    }
}

let currentAdminUser = null;
const SYS_ADMIN_ROLES_JS = ['管理員', '系統管理員'];
const STAFF_ADMIN_ROLES_JS = ['行政人員', '教職員', '內容管理人員', '處室承辦', '科助'];

function isDormOnlyUser(u) {
    if (!u) return false;
    if (SYS_ADMIN_ROLES_JS.includes(u.role)) return false;
    return u.role === '住宿管理員' || Boolean(u.can_manage_dorm);
}

function getAdminPageMode() {
    return window.ADMIN_PAGE_MODE || 'legacy';
}

function isCurrentSysAdmin() {
    return SYS_ADMIN_ROLES_JS.includes(currentAdminUser?.role);
}

function isCurrentStaffAdmin() {
    return STAFF_ADMIN_ROLES_JS.includes(currentAdminUser?.role) && !isDormOnlyUser(currentAdminUser);
}

function applyRolePermissionUI() {
    const idBadge = document.getElementById('adminIdentityBadge');
    const roleTag = document.getElementById('adminRoleTag');
    const subInfo = document.getElementById('adminSubInfo');
    if (idBadge) {
        if (!currentAdminUser) {
            idBadge.textContent = getAdminPageMode() === 'staff' ? '尚未登入行政帳號' : '尚未登入管理帳號';
            if (roleTag) roleTag.textContent = '未登入';
            if (subInfo) subInfo.textContent = '';
        } else if (isCurrentSysAdmin()) {
            // 系統管理員代表全校系統總後台，不需多餘的處室或重複身分標籤 (移除多餘的「(管理員 · 圖書資訊中心)」)
            idBadge.textContent = currentAdminUser.full_name || '系統管理員';
            if (roleTag) roleTag.textContent = '系統管理員';
            if (subInfo) subInfo.textContent = currentAdminUser.username || '';
        } else {
            const roleLabel = ['行政人員', '內容管理人員'].includes(currentAdminUser.role) ? '行政人員' : currentAdminUser.role;
            const officeText = currentAdminUser.office ? ` · ${currentAdminUser.office}` : '';
            if (roleTag) {
                idBadge.textContent = currentAdminUser.full_name || '行政人員';
                roleTag.textContent = roleLabel;
                if (subInfo) subInfo.textContent = currentAdminUser.office || currentAdminUser.username || '';
            } else {
                idBadge.textContent = `${currentAdminUser.full_name} (${roleLabel}${officeText})`;
            }
        }
        idBadge.className = 'font-bold text-slate-800 truncate max-w-[9rem] sm:max-w-none';
    }
}

async function handleAdminLogout() {
    if (!confirm('確定要登出管理系統並返回登入頁面嗎？')) return;
    try {
        await fetch('/api/auth/logout', { method: 'POST' });
    } catch (e) {
        console.warn('登出 API 呼叫失敗:', e);
    }
    window.location.href = '/login';
}

async function switchAdminRoleAccount(targetRole = '系統管理員') {
    openAdminLoginModal();
}

function openAdminLoginModal() {
    const modal = document.getElementById('adminLoginModal');
    if (modal) {
        const uInput = document.getElementById('adminLoginUsername');
        if (uInput && currentAdminUser?.username) {
            uInput.value = currentAdminUser.username;
        }
        modal.classList.remove('hidden');
    }
}

function closeAdminLoginModal() {
    const modal = document.getElementById('adminLoginModal');
    if (modal) modal.classList.add('hidden');
}

async function submitAdminLoginModal(event) {
    event.preventDefault();
    const username = (document.getElementById('adminLoginUsername')?.value || '').trim();
    const password = (document.getElementById('adminLoginPassword')?.value || '').trim();
    if (!username || !password) return;
    try {
        const res = await fetch('/api/auth/login', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ username, password })
        });
        const data = await res.json();
        if (!res.ok || data.status !== 'success') {
            showAdminToast(data.message || '帳號或密碼錯誤', 'error');
            return;
        }
        const mode = getAdminPageMode();
        const role = data.user?.role;
        if (isDormOnlyUser(data.user)) {
            showAdminToast('宿舍行政人員與一般行政人員權限已區分，請由校務首頁辦理宿舍審核業務', 'error');
            return;
        }
        const allowed = mode === 'staff'
            ? [...SYS_ADMIN_ROLES_JS, ...STAFF_ADMIN_ROLES_JS]
            : (mode === 'sysadmin' ? [...SYS_ADMIN_ROLES_JS, ...STAFF_ADMIN_ROLES_JS] : [...SYS_ADMIN_ROLES_JS, '行政人員', '內容管理人員']);
        if (!allowed.includes(role)) {
            showAdminToast(mode === 'staff' ? '此帳號沒有行政人員管理後台權限' : '此帳號沒有管理後台權限', 'error');
            return;
        }
        // 若在系統管理員後台登入了行政人員帳號，自動導向專屬的行政人員後台 (/staff-admin)
        if (mode === 'sysadmin' && STAFF_ADMIN_ROLES_JS.includes(role)) {
            showAdminToast(`已登入行政身分「${data.user.full_name}」，為您導向行政人員校務管理後台…`, 'success');
            window.location.href = '/staff-admin';
            return;
        }
        currentAdminUser = data.user;
        applyRolePermissionUI();
        renderAdminNav();
        loadAdminPinned();
        closeAdminLoginModal();
        showAdminToast(`已登入：${data.user.full_name} (${data.user.role_display || data.user.role})`, 'success');
        await loadPageInitialData();
    } catch (e) {
        showAdminToast('登入失敗：' + e.message, 'error');
    }
}

// 一鍵以超級管理員身分就緒
async function quickLoginAsAdmin() {
    openAdminLoginModal();
}

// ==========================================
// 2. 系統帳號與權限 (users - 僅限系統管理員)
// ==========================================
async function loadUsers() {
    const tbody = document.getElementById('usersTableBody');
    if (!tbody) return;

    if (!isCurrentSysAdmin()) {
        tbody.innerHTML = '<tr><td colspan="9" class="p-6 text-center text-rose-600 font-semibold">🔒 權限不足：內容管理人員不能管理帳號或修改權限，此功能僅限「系統管理員」操作。</td></tr>';
        return;
    }

    const role = document.getElementById('filterUserRole')?.value || '';
    const search = document.getElementById('filterUserSearch')?.value || '';

    tbody.innerHTML = '<tr><td colspan="9" class="p-6 text-center text-slate-400">載入帳號資料中...</td></tr>';
    try {
        const params = new URLSearchParams();
        if (role) params.set('role', role);
        if (search) params.set('search', search);

        const res = await adminFetch(`/api/admin/users?${params.toString()}`);
        coreDataCache.users = res.data || [];
        const countSpan = document.getElementById('usersCountBadge');
        if (countSpan) countSpan.textContent = coreDataCache.users.length;

        if (coreDataCache.users.length === 0) {
            tbody.innerHTML = '<tr><td colspan="9" class="p-6 text-center text-slate-400">查無符合條件的使用者帳號</td></tr>';
            return;
        }

        tbody.innerHTML = coreDataCache.users.map(u => {
            const rawRole = u.role_display || u.role || '';
            const isDormAccount = !SYS_ADMIN_ROLES_JS.includes(u.role) && (u.role === '住宿管理員' || Boolean(u.can_manage_dorm));
            const roleDisp = (rawRole === '管理員' || rawRole === '系統管理員')
                ? '系統管理員'
                : (isDormAccount
                    ? '宿舍行政人員'
                    : (['行政人員', '內容管理人員'].includes(u.role) ? '行政人員' : (rawRole === '教職員' ? '行政人員' : rawRole)));
            const roleColors = {
                '系統管理員': 'bg-rose-100 text-rose-800 border-rose-300',
                '行政人員': 'bg-emerald-100 text-emerald-800 border-emerald-300',
                '宿舍行政人員': 'bg-purple-100 text-purple-800 border-purple-300',
                '處室承辦': 'bg-amber-100 text-amber-800 border-amber-300',
                '科助': 'bg-amber-100 text-amber-800 border-amber-300',
                '住宿管理員': 'bg-purple-100 text-purple-800 border-purple-300',
                '老師': 'bg-indigo-100 text-indigo-800 border-indigo-300',
                '學生': 'bg-teal-100 text-teal-800 border-teal-300',
                '家長': 'bg-sky-100 text-sky-800 border-sky-300'
            };
            const isActive = (u.is_active === undefined || u.is_active === null) ? 1 : Number(u.is_active);
            const activeBadge = isActive
                ? '<span class="bg-emerald-100 text-emerald-800 text-[10px] px-1.5 py-0.5 rounded font-bold shrink-0">啟用中</span>'
                : '<span class="bg-rose-100 text-rose-800 text-[10px] px-1.5 py-0.5 rounded font-bold shrink-0">已停用</span>';
            const roleBadge = `<span class="px-2 py-0.5 rounded text-xs border font-semibold whitespace-nowrap ${roleColors[roleDisp] || 'bg-slate-100 text-slate-700'}">${escapeHtml(roleDisp)}</span>`;
            const officeHtml = u.office ? `<span class="text-xs text-slate-500 whitespace-nowrap">· ${escapeHtml(u.office)}</span>` : '';
            const permsArr = String(u.permissions || '查看').split(',').map(s => s.trim()).filter(Boolean);
            const permsBadges = permsArr.map(p => {
                const isSysPerm = ['帳號管理', '權限設定', '系統檢測'].includes(p);
                return `<span class="inline-block px-1.5 py-0.5 rounded text-[11px] font-semibold border whitespace-nowrap ${isSysPerm ? 'bg-indigo-50 text-indigo-800 border-indigo-200' : 'bg-slate-100 text-slate-700 border-slate-200'}">${escapeHtml(p)}</span>`;
            }).join('');
            const dormBadge = u.can_manage_dorm ? '<span class="inline-block bg-purple-100 text-purple-800 text-[11px] px-1.5 py-0.5 rounded border border-purple-200 whitespace-nowrap">宿舍管理</span>' : '';
            const extraInfo = u.advised_class ? `<span class="text-indigo-700 font-medium whitespace-nowrap">導師：${escapeHtml(u.advised_class)}</span>` : (u.student_id ? `<span class="text-emerald-700 font-mono whitespace-nowrap">${escapeHtml(u.student_id)}${u.class_name ? ` (${escapeHtml(u.class_name)})` : ''}</span>` : '<span class="text-slate-300">—</span>');

            const isProtectedAdmin = u.username === 'admin' || (typeof currentAdminUser !== 'undefined' && currentAdminUser && u.username === currentAdminUser.username);
            const protectedBadge = isProtectedAdmin
                ? '<span class="bg-indigo-100 text-indigo-800 text-[10px] px-1.5 py-0.5 rounded font-bold shrink-0" title="主系統管理員與當前登入帳號受系統防呆保護">🛡️ 受保護</span>'
                : '';

            const toggleBtn = isProtectedAdmin
                ? `<button disabled title="防呆保護：不可停用主管理員或自己目前登入的帳號" class="border border-slate-200 text-slate-300 bg-slate-50 px-2 py-1 rounded text-xs font-semibold cursor-not-allowed">停用</button>`
                : (isActive
                    ? `<button onclick="toggleUserActive(${u.user_id}, '${escapeHtml(u.username)}', 0)" class="border border-amber-400 text-amber-800 hover:bg-amber-50 px-2 py-1 rounded text-xs font-semibold">停用</button>`
                    : `<button onclick="toggleUserActive(${u.user_id}, '${escapeHtml(u.username)}', 1)" class="border border-emerald-400 text-emerald-800 hover:bg-emerald-50 px-2 py-1 rounded text-xs font-semibold">啟用</button>`);

            const deleteBtn = isProtectedAdmin
                ? `<button disabled title="防呆保護：不可刪除主管理員或自己目前登入的帳號" class="border border-slate-200 text-slate-300 bg-slate-50 px-2 py-1 rounded text-xs font-semibold cursor-not-allowed">刪除</button>`
                : `<button onclick="deleteUser(${u.user_id}, '${escapeHtml(u.username)}')" class="border border-rose-300 text-rose-700 hover:bg-rose-50 px-2 py-1 rounded text-xs font-semibold">刪除</button>`;

            const sysDefPwd = u.system_default_password || '123456';
            const isAtDefault = (typeof u.is_default_password === 'boolean')
                ? u.is_default_password
                : (u.default_password === sysDefPwd);
            const pwdStatusHtml = isAtDefault
                ? `<span class="inline-flex items-center gap-1 bg-emerald-50 text-emerald-800 border border-emerald-200 px-2 py-0.5 rounded text-xs font-mono font-bold" title="目前使用系統預設密碼：${escapeHtml(sysDefPwd)}">🔑 預設 ${escapeHtml(sysDefPwd)}</span>`
                : `<span class="inline-flex items-center gap-1 bg-sky-50 text-sky-800 border border-sky-200 px-2 py-0.5 rounded text-xs font-semibold" title="使用者已自訂密碼，忘記密碼可按「恢復預設密碼」還原為 ${escapeHtml(sysDefPwd)}">🛡️ 自訂密碼</span>`;

            const resetDefBtn = isAtDefault
                ? `<button type="button" onclick="quickResetDefaultPassword(${u.user_id}, '${escapeHtml(u.username)}', '${escapeHtml(sysDefPwd)}')" class="border border-amber-400 text-amber-800 hover:bg-amber-50 px-2 py-1 rounded text-xs font-semibold" title="重新將此帳號密碼恢復為預設密碼 (${escapeHtml(sysDefPwd)})">恢復預設密碼</button>`
                : `<button type="button" onclick="quickResetDefaultPassword(${u.user_id}, '${escapeHtml(u.username)}', '${escapeHtml(sysDefPwd)}')" class="bg-amber-500 hover:bg-amber-600 text-white px-2 py-1 rounded text-xs font-semibold shadow-sm" title="忘記密碼時一鍵恢復為系統預設密碼 (${escapeHtml(sysDefPwd)})">🔑 恢復預設密碼</button>`;

            return `
                <tr class="hover:bg-slate-50 transition border-b border-slate-100 ${isActive ? '' : 'opacity-60 bg-rose-50/30'}">
                    <td class="p-2.5 font-mono text-slate-500 whitespace-nowrap">${u.user_id}</td>
                    <td class="p-2.5 whitespace-nowrap">
                        <div class="flex items-center gap-1.5">
                            <span class="font-bold text-slate-900">${escapeHtml(u.username)}</span>
                            ${activeBadge}
                            ${protectedBadge}
                        </div>
                    </td>
                    <td class="p-2.5 text-slate-800 font-medium whitespace-nowrap">${escapeHtml(u.full_name)}</td>
                    <td class="p-2.5 whitespace-nowrap">
                        <div class="flex items-center gap-1.5">
                            ${roleBadge}
                            ${officeHtml}
                        </div>
                    </td>
                    <td class="p-2.5 whitespace-nowrap">${pwdStatusHtml}</td>
                    <td class="p-2.5 text-xs whitespace-nowrap">
                        <div class="flex items-center gap-1">
                            ${permsBadges}${dormBadge}
                        </div>
                    </td>
                    <td class="p-2.5 text-xs whitespace-nowrap">${extraInfo}</td>
                    <td class="p-2.5 text-xs text-slate-400 font-mono whitespace-nowrap">${escapeHtml(String(u.created_at || '').substring(0, 16))}</td>
                    <td class="p-2.5 text-center space-x-1 whitespace-nowrap">
                        <button onclick="openUserModal('edit', ${u.user_id})" class="bg-ukn-800 hover:bg-ukn-700 text-white px-2.5 py-1 rounded text-xs font-semibold">編輯</button>
                        ${resetDefBtn}
                        ${toggleBtn}
                        ${deleteBtn}
                    </td>
                </tr>
            `;
        }).join('');
        initUsersTableTopScroll();
        requestAnimationFrame(syncUsersTableTopScroll);
    } catch (e) {
        tbody.innerHTML = `<tr><td colspan="9" class="p-4 text-center text-rose-600">載入失敗：${escapeHtml(e.message)}</td></tr>`;
    }
}

let _usersTopScrollInitialized = false;
function syncUsersTableTopScroll() {
    const topBar = document.getElementById('usersTableTopScroll');
    const topInner = document.getElementById('usersTableTopScrollInner');
    const wrap = document.getElementById('usersTableScrollWrap');
    const table = document.getElementById('usersTable');
    if (!topBar || !topInner || !wrap || !table) return;
    const needsScroll = table.scrollWidth > wrap.clientWidth + 1;
    if (needsScroll) {
        topInner.style.width = `${table.scrollWidth}px`;
        topBar.classList.remove('hidden');
        topBar.scrollLeft = wrap.scrollLeft;
    } else {
        topBar.classList.add('hidden');
    }
}

function initUsersTableTopScroll() {
    if (_usersTopScrollInitialized) return;
    const topBar = document.getElementById('usersTableTopScroll');
    const wrap = document.getElementById('usersTableScrollWrap');
    const table = document.getElementById('usersTable');
    if (!topBar || !wrap || !table) return;
    _usersTopScrollInitialized = true;

    let syncingFromTop = false;
    let syncingFromWrap = false;
    topBar.addEventListener('scroll', () => {
        if (syncingFromWrap) { syncingFromWrap = false; return; }
        syncingFromTop = true;
        wrap.scrollLeft = topBar.scrollLeft;
    });
    wrap.addEventListener('scroll', () => {
        if (syncingFromTop) { syncingFromTop = false; return; }
        syncingFromWrap = true;
        topBar.scrollLeft = wrap.scrollLeft;
    });
    if (typeof ResizeObserver !== 'undefined') {
        const ro = new ResizeObserver(() => syncUsersTableTopScroll());
        ro.observe(wrap);
        ro.observe(table);
    }
    window.addEventListener('resize', syncUsersTableTopScroll);
}

function onUserRoleSelectChange(roleVal) {
    const isSys = roleVal === '系統管理員' || roleVal === '管理員';
    const isContent = ['行政人員', '內容管理人員', '教職員', '處室承辦', '科助', '住宿管理員'].includes(roleVal);
    const sysCheckboxes = ['mPermAccount', 'mPermPermission', 'mPermSelfCheck'].map(id => document.getElementById(id)).filter(Boolean);
    sysCheckboxes.forEach(cb => {
        cb.disabled = !isSys;
        if (!isSys) cb.checked = false;
        else cb.checked = true;
    });
    const viewCb = document.getElementById('mPermView');
    const createCb = document.getElementById('mPermCreate');
    const editCb = document.getElementById('mPermEdit');
    if (viewCb) viewCb.checked = true;
    if (createCb) createCb.checked = isSys || isContent;
    if (editCb) editCb.checked = isSys || isContent || roleVal === '老師';

    const dormCb = document.getElementById('mCanManageDorm');
    if (dormCb) {
        if (roleVal === '住宿管理員') dormCb.checked = true;
        else if (!document.getElementById('mUserId')?.value) dormCb.checked = false;
    }

    // 防呆提示：當身分為學生或家長時，綁定學號為必填
    const studentIdInput = document.getElementById('mStudentId');
    if (studentIdInput) {
        if (roleVal === '學生' || roleVal === '家長') {
            studentIdInput.required = true;
            studentIdInput.placeholder = '必填：請輸入學號（如 S112001）';
            studentIdInput.classList.add('border-amber-400', 'bg-amber-50/30');
        } else {
            studentIdInput.required = false;
            studentIdInput.placeholder = '例如 S112001（非學生/家長可留空）';
            studentIdInput.classList.remove('border-amber-400', 'bg-amber-50/30');
        }
    }
}

function setModalPermissionsCheckboxes(roleVal, permsStr) {
    const isSys = roleVal === '系統管理員' || roleVal === '管理員';
    const perms = String(permsStr || '').split(',').map(s => s.trim()).filter(Boolean);
    const map = {
        '查看': 'mPermView',
        '建立': 'mPermCreate',
        '修改': 'mPermEdit',
        '帳號管理': 'mPermAccount',
        '權限設定': 'mPermPermission',
        '系統檢測': 'mPermSelfCheck'
    };
    Object.entries(map).forEach(([label, id]) => {
        const el = document.getElementById(id);
        if (!el) return;
        const isSysOnly = ['帳號管理', '權限設定', '系統檢測'].includes(label);
        el.disabled = isSysOnly && !isSys;
        el.checked = (!el.disabled) && perms.includes(label);
    });
}

function collectModalPermissions() {
    return [...document.querySelectorAll('input[name="mPermItem"]:checked')].map(el => el.value).join(',');
}

function openUserModal(mode, id = null) {
    if (!isCurrentSysAdmin()) {
        showAdminToast('權限不足：內容管理人員不能管理帳號或修改權限，此功能僅限「系統管理員」操作', 'error');
        return;
    }
    const modal = document.getElementById('userModal');
    if (!modal) return;
    const title = document.getElementById('userModalTitle');
    document.getElementById('userForm').reset();
    document.getElementById('mUserId').value = '';
    const roleSelect = document.getElementById('mRole');
    const activeSelect = document.getElementById('mIsActive');
    if (roleSelect) roleSelect.disabled = false;
    if (activeSelect) activeSelect.disabled = false;

    const resetBtn = document.getElementById('mResetDefaultPwdBtn');
    if (mode === 'add') {
        title.textContent = '新增使用者帳號';
        document.getElementById('mUsername').readOnly = false;
        document.getElementById('mUsername').classList.remove('bg-slate-100');
        document.getElementById('mPasswordHint').textContent = '請設定至少 6 字元的密碼（預設 123456）';
        document.getElementById('mRole').value = '行政人員';
        if (document.getElementById('mOffice')) document.getElementById('mOffice').value = '';
        if (activeSelect) activeSelect.value = '1';
        if (resetBtn) resetBtn.classList.add('hidden');
        onUserRoleSelectChange('行政人員');
    } else {
        const u = coreDataCache.users.find(x => x.user_id === id);
        if (!u) return;
        const isProtectedAdmin = u.username === 'admin' || (typeof currentAdminUser !== 'undefined' && currentAdminUser && u.username === currentAdminUser.username);
        const sysDefPwd = u.system_default_password || '123456';
        title.textContent = `編輯帳號與權限：${u.username}${isProtectedAdmin ? ' (🛡️ 系統保護帳號)' : ''}`;
        document.getElementById('mUserId').value = u.user_id;
        document.getElementById('mUsername').value = u.username;
        document.getElementById('mUsername').readOnly = true;
        document.getElementById('mUsername').classList.add('bg-slate-100');
        document.getElementById('mFullName').value = u.full_name;
        let roleVal = u.role;
        if (u.role === '管理員' || u.role === '系統管理員') {
            roleVal = '系統管理員';
        } else if (u.role === '住宿管理員' || (['教職員', '行政人員'].includes(u.role) && Boolean(u.can_manage_dorm))) {
            roleVal = '住宿管理員';
        } else if (['行政人員', '內容管理人員', '處室承辦', '科助', '教職員'].includes(u.role)) {
            roleVal = '行政人員';
        }
        document.getElementById('mRole').value = roleVal;
        if (document.getElementById('mOffice')) document.getElementById('mOffice').value = u.office || '';
        if (activeSelect) activeSelect.value = String((u.is_active === undefined || u.is_active === null) ? 1 : Number(u.is_active));
        if (isProtectedAdmin) {
            if (roleSelect) roleSelect.disabled = true;
            if (activeSelect) activeSelect.disabled = true;
        }
        onUserRoleSelectChange(roleVal);
        setModalPermissionsCheckboxes(roleVal, u.permissions || '查看,建立,修改');
        document.getElementById('mStudentId').value = u.student_id || '';
        document.getElementById('mAdvisedClass').value = u.advised_class || '';
        document.getElementById('mCanManageDorm').checked = Boolean(u.can_manage_dorm);
        if (resetBtn) resetBtn.classList.remove('hidden');
        const statusText = u.is_default_password ? `目前為預設密碼（${sysDefPwd}）` : `目前為自訂密碼`;
        document.getElementById('mPasswordHint').textContent = `${statusText}｜留空維持原密碼，或點「恢復預設密碼」還原為 ${sysDefPwd}`;
    }
    modal.classList.remove('hidden');
}

function closeUserModal() {
    document.getElementById('userModal')?.classList.add('hidden');
}

async function saveUser(e) {
    e.preventDefault();
    if (!isCurrentSysAdmin()) {
        showAdminToast('權限不足：內容管理人員不能管理帳號或修改權限', 'error');
        return;
    }
    const id = document.getElementById('mUserId').value;
    const username = document.getElementById('mUsername').value.trim();
    const fullName = document.getElementById('mFullName').value.trim();
    const role = document.getElementById('mRole').value;
    const studentId = document.getElementById('mStudentId').value.trim().toUpperCase() || null;
    const password = document.getElementById('mPassword').value.trim();

    const validRoles = ['系統管理員', '行政人員', '住宿管理員', '老師', '學生', '家長', '內容管理人員', '處室承辦', '科助'];
    if (!role || !validRoles.includes(role)) {
        showAdminToast('防呆攔截：請選擇合法的身分角色（不可為空白或非法角色）', 'error');
        return;
    }

    if (!/^[A-Za-z0-9_.\-]{3,50}$/.test(username)) {
        showAdminToast('防呆攔截：帳號格式不正確，僅限 3~50 碼英數字、底線(_)、點(.)或連字號(-)', 'error');
        return;
    }
    if (!fullName || fullName.length > 50) {
        showAdminToast('防呆攔截：姓名不可為空且不可超過 50 個字元', 'error');
        return;
    }
    if (!/^[A-Za-z一-鿿㐀-䶿·\s]+$/.test(fullName)) {
        showAdminToast('防呆攔截：姓名只能是中文或英文字母，不可包含數字或符號', 'error');
        return;
    }
    if ((!id && !password) || (password && (password.length < 6 || password.length > 100))) {
        showAdminToast('請設定 6 ~ 100 字元的密碼', 'error');
        return;
    }
    if ((role === '學生' || role === '家長') && !studentId) {
        showAdminToast(`防呆攔截：身分為「${role}」時，必須填寫綁定學號（如 S112001）！`, 'error');
        document.getElementById('mStudentId')?.focus();
        return;
    }
    if (studentId && !/^[A-Za-z0-9_\-]{3,20}$/.test(studentId)) {
        showAdminToast('防呆攔截：學號格式不正確，僅限 3~20 碼英數字（如 S112001）', 'error');
        return;
    }

    const payload = {
        username,
        full_name: fullName,
        role,
        office: (document.getElementById('mOffice')?.value || '').trim(),
        permissions: collectModalPermissions() || '查看',
        is_active: document.getElementById('mIsActive') ? Number(document.getElementById('mIsActive').value) : 1,
        student_id: studentId,
        advised_class: (document.getElementById('mAdvisedClass')?.value || '').trim() || null,
        can_manage_dorm: Boolean(document.getElementById('mCanManageDorm')?.checked)
    };
    if (password) payload.password = password;

    try {
        if (id) {
            await adminFetch(`/api/admin/users/${id}`, { method: 'PUT', body: JSON.stringify(payload) });
            showAdminToast(`使用者「${payload.username}」角色處室與權限已更新`);
        } else {
            await adminFetch('/api/admin/users', { method: 'POST', body: JSON.stringify(payload) });
            showAdminToast(`已成功建立新使用者「${payload.username}」(${payload.role})`);
        }
        closeUserModal();
        loadUsers();
        refreshDbStatus();
    } catch (e) {
        // error handled by adminFetch
    }
}

async function toggleUserActive(id, username, nextActive) {
    if (!isCurrentSysAdmin()) {
        showAdminToast('權限不足：內容管理人員不能啟用或停用帳號', 'error');
        return;
    }
    if (!nextActive && (username === 'admin' || (currentAdminUser && username === currentAdminUser.username))) {
        showAdminToast('防呆攔截：不可停用主系統管理員或自己目前登入的帳號！', 'error');
        return;
    }
    const actionLabel = nextActive ? '啟用' : '停用';
    if (!confirm(`確定要${actionLabel}帳號「${username}」嗎？`)) return;
    try {
        await adminFetch(`/api/admin/users/${id}`, {
            method: 'PUT',
            body: JSON.stringify({ is_active: nextActive })
        });
        showAdminToast(`帳號「${username}」已${actionLabel}`);
        loadUsers();
        refreshDbStatus();
    } catch (e) { }
}

async function deleteUser(id, username) {
    if (!isCurrentSysAdmin()) {
        showAdminToast('權限不足：內容管理人員不能刪除帳號', 'error');
        return;
    }
    if (username === 'admin' || (currentAdminUser && username === currentAdminUser.username)) {
        showAdminToast('防呆攔截：不可刪除主系統管理員或自己目前登入的帳號！', 'error');
        return;
    }
    if (!confirm(`確定要刪除使用者「${username}」？\n此動作將留下不可復原的系統稽核日誌。`)) return;
    try {
        await adminFetch(`/api/admin/users/${id}`, { method: 'DELETE' });
        showAdminToast(`使用者「${username}」已刪除`);
        loadUsers();
        refreshDbStatus();
    } catch (e) { }
}

// ==========================================
// 2b. 帳密查詢與密碼管理功能 (Credentials Query & Password Reset)
// ==========================================
function openCredentialQueryModal() {
    if (!isCurrentSysAdmin()) {
        showAdminToast('權限不足：內容管理人員不能使用帳密查詢功能，此功能僅限「系統管理員」操作', 'error');
        return;
    }
    const modal = document.getElementById('credentialQueryModal');
    if (!modal) return;
    modal.classList.remove('hidden');
    searchCredentials();
}

function openCredentialQueryForUser(username) {
    if (!isCurrentSysAdmin()) {
        showAdminToast('權限不足：此功能僅限「系統管理員」操作', 'error');
        return;
    }
    const modal = document.getElementById('credentialQueryModal');
    if (!modal) return;
    modal.classList.remove('hidden');
    const kwInput = document.getElementById('credSearchKeyword');
    if (kwInput) kwInput.value = username;
    const roleSelect = document.getElementById('credFilterRole');
    if (roleSelect) roleSelect.value = '';
    searchCredentials();
}

function closeCredentialQueryModal() {
    document.getElementById('credentialQueryModal')?.classList.add('hidden');
}

async function searchCredentials() {
    const tbody = document.getElementById('credentialsTableBody');
    if (!tbody) return;

    if (!isCurrentSysAdmin()) {
        tbody.innerHTML = '<tr><td colspan="8" class="p-6 text-center text-rose-600 font-semibold">🔒 權限不足：僅限系統管理員可查詢帳密。</td></tr>';
        return;
    }

    const role = document.getElementById('credFilterRole')?.value || '';
    const search = document.getElementById('credSearchKeyword')?.value.trim() || '';

    tbody.innerHTML = '<tr><td colspan="8" class="p-6 text-center text-slate-400">正在查詢帳密資料...</td></tr>';
    try {
        const params = new URLSearchParams();
        if (role) params.set('role', role);
        if (search) params.set('search', search);

        const res = await adminFetch(`/api/admin/credentials/query?${params.toString()}`);
        const list = res.data || [];
        if (list.length === 0) {
            tbody.innerHTML = '<tr><td colspan="8" class="p-6 text-center text-slate-400">查無符合條件的帳號資料</td></tr>';
            return;
        }

        tbody.innerHTML = list.map(u => {
            const isDefault = u.is_default_password;
            const pwdBadge = isDefault
                ? `<span class="bg-emerald-100 text-emerald-800 text-[11px] px-2 py-0.5 rounded font-mono font-bold border border-emerald-300">🔑 ${escapeHtml(u.password_status)}</span>`
                : `<span class="bg-sky-100 text-sky-800 text-[11px] px-2 py-0.5 rounded font-semibold border border-sky-300">🛡️ ${escapeHtml(u.password_status)}</span>`;

            const isActive = u.is_active === 1;
            const activeBadge = isActive
                ? '<span class="text-emerald-700 font-bold">啟用中</span>'
                : '<span class="text-rose-600 font-bold">已停用</span>';

            const roleColors = {
                '系統管理員': 'bg-rose-100 text-rose-800 border-rose-300',
                '行政人員': 'bg-emerald-100 text-emerald-800 border-emerald-300',
                '宿舍行政人員': 'bg-purple-100 text-purple-800 border-purple-300',
                '處室承辦': 'bg-amber-100 text-amber-800 border-amber-300',
                '科助': 'bg-amber-100 text-amber-800 border-amber-300',
                '住宿管理員': 'bg-purple-100 text-purple-800 border-purple-300',
                '老師': 'bg-indigo-100 text-indigo-800 border-indigo-300',
                '學生': 'bg-emerald-100 text-emerald-800 border-emerald-300',
                '家長': 'bg-sky-100 text-sky-800 border-sky-300'
            };
            const roleBadge = `<span class="px-2 py-0.5 rounded text-[11px] border font-semibold ${roleColors[u.role_display] || 'bg-slate-100 text-slate-700'}">${escapeHtml(u.role_display)}</span>`;

            const extra = u.student_id
                ? `<span class="font-mono text-emerald-700">${escapeHtml(u.student_id)}${u.class_name ? ` (${escapeHtml(u.class_name)})` : ''}</span>`
                : (u.office ? `<span class="text-slate-600">${escapeHtml(u.office)}</span>` : (u.advised_class ? `導師：${escapeHtml(u.advised_class)}` : '—'));

            return `
                <tr class="hover:bg-slate-50 transition border-b border-slate-100">
                    <td class="p-2.5 font-mono text-slate-400">${u.user_id}</td>
                    <td class="p-2.5 font-bold font-mono text-slate-900">${escapeHtml(u.username)}</td>
                    <td class="p-2.5 text-slate-800 font-medium">${escapeHtml(u.full_name)}</td>
                    <td class="p-2.5">${roleBadge}</td>
                    <td class="p-2.5 text-xs">${extra}</td>
                    <td class="p-2.5">${pwdBadge}</td>
                    <td class="p-2.5 text-xs">${activeBadge}</td>
                    <td class="p-2.5 text-center space-x-1 whitespace-nowrap">
                        <button type="button" onclick="quickResetDefaultPassword(${u.user_id}, '${escapeHtml(u.username)}', '${escapeHtml(u.system_default_password || '123456')}')"
                            class="bg-amber-600 hover:bg-amber-700 text-white px-2 py-1 rounded text-[11px] font-semibold transition" title="恢復為系統預設密碼 (123456)">恢復預設密碼</button>
                        <button type="button" onclick="promptCustomPassword(${u.user_id}, '${escapeHtml(u.username)}')"
                            class="bg-indigo-700 hover:bg-indigo-800 text-white px-2 py-1 rounded text-[11px] font-semibold transition" title="管理者為該帳號指定新密碼">設新密碼</button>
                    </td>
                </tr>
            `;
        }).join('');
    } catch (e) {
        tbody.innerHTML = `<tr><td colspan="8" class="p-4 text-center text-rose-600">查詢失敗：${escapeHtml(e.message)}</td></tr>`;
    }
}

async function quickResetDefaultPassword(userId, username, expectedDefaultPwd = '') {
    if (!isCurrentSysAdmin()) {
        showAdminToast('權限不足：僅限系統管理員可恢復使用者預設密碼', 'error');
        return null;
    }
    const pwdHint = expectedDefaultPwd
        ? `（預設密碼：${expectedDefaultPwd}）`
        : '（全校帳號統一預設密碼：123456）';
    if (!confirm(`確定要將使用者「${username}」的密碼恢復為系統預設密碼嗎？\n${pwdHint}\n\n恢復後該使用者即可使用預設密碼重新登入系統。`)) return null;
    try {
        const res = await adminFetch(`/api/admin/users/${userId}/reset-password`, {
            method: 'POST',
            body: JSON.stringify({ mode: 'default' })
        });
        showAdminToast(res.message || `使用者「${username}」已恢復預設密碼：${res.new_password || expectedDefaultPwd}`, 'success');
        const credModal = document.getElementById('credentialQueryModal');
        if (credModal && !credModal.classList.contains('hidden')) {
            searchCredentials();
        }
        loadUsers();
        refreshDbStatus();
        return res;
    } catch (e) {
        return null;
    }
}

async function resetEditingUserDefaultPassword() {
    const userId = Number(document.getElementById('mUserId')?.value || 0);
    const username = (document.getElementById('mUsername')?.value || '').trim();
    if (!userId || !username) return;
    const roleVal = document.getElementById('mRole')?.value || '';
    const u = (coreDataCache.users || []).find(x => x.user_id === userId);
    const expectedPwd = u?.system_default_password || '123456';
    const res = await quickResetDefaultPassword(userId, username, expectedPwd);
    if (res && res.status === 'success') {
        const pwInput = document.getElementById('mPassword');
        if (pwInput) pwInput.value = '';
        const hint = document.getElementById('mPasswordHint');
        if (hint) hint.textContent = `已恢復為系統預設密碼（${res.new_password || expectedPwd}）｜留空維持不變更`;
    }
}

async function promptCustomPassword(userId, username) {
    const newPwd = prompt(`請輸入為使用者「${username}」設定的新密碼（長度需 6～100 字元）：`);
    if (newPwd === null) return;
    const cleanPwd = newPwd.trim();
    if (!cleanPwd || cleanPwd.length < 6 || cleanPwd.length > 100) {
        showAdminToast('防呆攔截：新密碼長度須為 6～100 個字元！', 'error');
        return;
    }
    try {
        const res = await adminFetch(`/api/admin/users/${userId}/reset-password`, {
            method: 'POST',
            body: JSON.stringify({ mode: 'custom', new_password: cleanPwd })
        });
        showAdminToast(res.message || `使用者「${username}」新密碼已設定`, 'success');
        searchCredentials();
        loadUsers();
    } catch (e) { }
}

// 忘記密碼待處理：登入頁「忘記密碼」送出的請求，列在帳號與權限管理頁最上方
async function loadForgotPasswordRequests() {
    const section = document.getElementById('forgotPwdRequestsSection');
    const list = document.getElementById('forgotPwdRequestsList');
    const countEl = document.getElementById('forgotPwdRequestsCount');
    if (!section || !list) return;
    try {
        const res = await adminFetch('/api/admin/password-reset-requests?status=pending');
        const rows = res.data || [];
        section.classList.toggle('hidden', rows.length === 0);
        countEl.textContent = rows.length;
        list.innerHTML = rows.map(r => `
            <div class="flex items-center justify-between gap-2 bg-white border border-amber-200 rounded px-2.5 py-1.5">
                <div class="min-w-0">
                    <span class="font-mono font-bold text-slate-900">${escapeHtml(r.account)}</span>
                    ${r.matched_full_name ? `<span class="text-slate-600"> · ${escapeHtml(r.matched_full_name)}（${escapeHtml(r.matched_role || '')}）</span>` : '<span class="text-rose-600"> · 查無此帳號</span>'}
                    <span class="text-slate-400 text-[11px]"> · ${escapeHtml(String(r.created_at || '').slice(0, 16))}</span>
                </div>
                ${r.matched_user_id
                    ? `<button type="button" onclick="resolveForgotPwdWithReset(${r.request_id}, ${r.matched_user_id}, '${escapeHtml(r.matched_username)}')" class="shrink-0 bg-amber-600 hover:bg-amber-700 text-white px-2.5 py-1 rounded text-[11px] font-semibold transition">重設密碼</button>`
                    : `<button type="button" onclick="resolveForgotPwdRequest(${r.request_id})" class="shrink-0 border border-slate-300 text-slate-600 hover:bg-slate-100 px-2.5 py-1 rounded text-[11px] transition">標記已處理</button>`}
            </div>
        `).join('');
    } catch (e) { section.classList.add('hidden'); }
}

async function resolveForgotPwdWithReset(requestId, userId, username) {
    const res = await quickResetDefaultPassword(userId, username);
    if (res && res.status === 'success') await resolveForgotPwdRequest(requestId);
}

async function resolveForgotPwdRequest(requestId) {
    try {
        await adminFetch(`/api/admin/password-reset-requests/${requestId}/resolve`, { method: 'POST' });
        loadForgotPasswordRequests();
    } catch (e) {}
}

// 系統維護模式：開啟後一般帳號 (不含系統管理員/管理員) 都無法登入，訪客登記也會暫停
let maintenanceModeState = null;
async function loadMaintenanceMode() {
    const card = document.getElementById('maintenanceModeCard');
    if (!card) return;
    try {
        const res = await adminFetch('/api/admin/maintenance');
        maintenanceModeState = res.data || { enabled: false, message: '' };
        renderMaintenanceMode();
    } catch (e) {}
}

function renderMaintenanceMode() {
    const info = maintenanceModeState || { enabled: false, message: '' };
    const badge = document.getElementById('maintenanceStatusBadge');
    const btn = document.getElementById('maintenanceToggleBtn');
    const infoText = document.getElementById('maintenanceInfoText');
    btn.disabled = false;
    if (info.enabled) {
        badge.textContent = '維護中，一般帳號無法登入';
        badge.className = 'text-[10px] px-1.5 py-0.5 rounded-full border font-semibold bg-rose-100 text-rose-800 border-rose-300';
        btn.textContent = '關閉維護模式';
        btn.className = 'shrink-0 bg-emerald-700 hover:bg-emerald-800 text-white px-4 py-2 rounded text-xs font-bold transition cursor-pointer';
        infoText.textContent = `${info.updated_by ? info.updated_by + '　' : ''}${info.updated_at || ''}${info.message ? '　提示訊息：' + info.message : ''}`;
    } else {
        badge.textContent = '正常運作中';
        badge.className = 'text-[10px] px-1.5 py-0.5 rounded-full border font-semibold bg-emerald-100 text-emerald-800 border-emerald-300';
        btn.textContent = '開啟維護模式';
        btn.className = 'shrink-0 bg-rose-700 hover:bg-rose-800 text-white px-4 py-2 rounded text-xs font-bold transition cursor-pointer';
        infoText.textContent = '';
    }
}

async function toggleMaintenanceMode() {
    const enabling = !(maintenanceModeState && maintenanceModeState.enabled);
    let message = '';
    if (enabling) {
        if (!confirm('確定要開啟系統維護模式嗎？開啟後除了系統管理員／管理員以外的帳號都無法登入，訪客登記也會暫停，請確認是真的要進行系統維護。')) return;
        message = prompt('要顯示給無法登入使用者看的提示訊息（選填，留空則用預設訊息）：', '') || '';
    } else if (!confirm('確定要關閉系統維護模式，恢復正常登入嗎？')) return;
    try {
        const res = await adminFetch('/api/admin/maintenance', { method: 'POST', body: JSON.stringify({ enabled: enabling, message }) });
        showAdminToast(res.message, 'success');
        loadMaintenanceMode();
    } catch (e) {}
}

// ==========================================
// 3. 科系與學院架構 (departments)
// ==========================================
async function loadDepartments() {
    const tbody = document.getElementById('deptTableBody');
    if (tbody) {
        tbody.innerHTML = '<tr><td colspan="6" class="p-6 text-center text-slate-400">載入科系架構中...</td></tr>';
    }
    try {
        const res = await adminFetch('/api/admin/departments');
        coreDataCache.departments = res.data || [];
        const countSpan = document.getElementById('deptCountBadge');
        if (countSpan) countSpan.textContent = coreDataCache.departments.length;

        // 無論頁面有沒有 deptTableBody，都要同步更新課程/畢業門檻等下拉選單的科系選項
        updateDeptDropdownOptions(coreDataCache.departments);

        if (!tbody) return;
        tbody.innerHTML = coreDataCache.departments.map(d => {
            const hasBoundData = (d.student_count || 0) > 0 || (d.course_count || 0) > 0;
            const deleteBtn = hasBoundData
                ? `<button onclick="deleteDepartment('${d.dept_id}', '${escapeHtml(d.dept_name)}')" title="此科系已有 ${d.student_count || 0} 位學生與 ${d.course_count || 0} 門課程，系統防呆將保護不可刪除" class="border border-slate-200 text-slate-400 hover:bg-slate-100 px-2.5 py-1 rounded text-xs font-semibold">刪除</button>`
                : `<button onclick="deleteDepartment('${d.dept_id}', '${escapeHtml(d.dept_name)}')" class="border border-rose-300 text-rose-700 hover:bg-rose-50 px-2.5 py-1 rounded text-xs font-semibold">刪除</button>`;
            return `
            <tr class="hover:bg-slate-50 transition border-b border-slate-100">
                <td class="p-3 font-mono font-bold text-ukn-800 text-sm">${escapeHtml(d.dept_id)}</td>
                <td class="p-3 font-bold text-slate-900">${escapeHtml(d.dept_name)}</td>
                <td class="p-3"><span class="bg-slate-100 text-slate-800 px-2 py-0.5 rounded text-xs font-semibold">${escapeHtml(d.college_name)}</span></td>
                <td class="p-3 font-mono text-emerald-700">${d.student_count || 0} 位學生</td>
                <td class="p-3 font-mono text-indigo-700">${d.course_count || 0} 門課程</td>
                <td class="p-3 text-center space-x-1 whitespace-nowrap">
                    <button onclick="openDeptModal('edit', '${d.dept_id}')" class="bg-ukn-800 hover:bg-ukn-700 text-white px-2.5 py-1 rounded text-xs font-semibold">編輯</button>
                    ${deleteBtn}
                </td>
            </tr>
        `}).join('');
    } catch (e) {
        tbody.innerHTML = `<tr><td colspan="6" class="p-4 text-center text-rose-600">載入失敗：${escapeHtml(e.message)}</td></tr>`;
    }
}

function updateDeptDropdownOptions(depts) {
    const list = (depts && depts.length > 0) ? depts : (coreDataCache.departments && coreDataCache.departments.length > 0 ? coreDataCache.departments : [
        { dept_id: 'CS', dept_name: '資訊管理科', college_name: '創新資訊學院' },
        { dept_id: 'NURS', dept_name: '護理科', college_name: '健康照顧學院' },
        { dept_id: 'EC', dept_name: '幼兒保育科', college_name: '民生與幼保學院' },
        { dept_id: 'DA', dept_name: '數位應用科', college_name: '創新資訊學院' }
    ]);
    const selectors = ['filterCourseDept', 'mCourseDept', 'mGradDept'];
    selectors.forEach(sId => {
        const el = document.getElementById(sId);
        if (!el) return;
        const currentVal = el.value;
        const isFilter = sId.startsWith('filter');
        el.innerHTML = isFilter ? '<option value="">全校所有科系</option>' : '';
        list.forEach(d => {
            const opt = document.createElement('option');
            opt.value = d.dept_id;
            opt.textContent = `${d.dept_name} (${d.dept_id}) · ${d.college_name}`;
            el.appendChild(opt);
        });
        if (currentVal) el.value = currentVal;
    });
}

function openDeptModal(mode, deptId = null) {
    const modal = document.getElementById('deptModal');
    if (!modal) return;
    const title = document.getElementById('deptModalTitle');
    document.getElementById('deptForm').reset();
    document.getElementById('mDeptIdOriginal').value = '';

    if (mode === 'add') {
        title.textContent = '新增組織科系主檔代碼';
        document.getElementById('mDeptId').readOnly = false;
        document.getElementById('mDeptId').classList.remove('bg-slate-100');
    } else {
        const d = coreDataCache.departments.find(x => x.dept_id === deptId);
        if (!d) return;
        title.textContent = `編輯科系：${d.dept_name} (${d.dept_id})`;
        document.getElementById('mDeptIdOriginal').value = d.dept_id;
        document.getElementById('mDeptId').value = d.dept_id;
        document.getElementById('mDeptId').readOnly = true;
        document.getElementById('mDeptId').classList.add('bg-slate-100');
        document.getElementById('mDeptName').value = d.dept_name;
        document.getElementById('mCollegeName').value = d.college_name;
    }
    modal.classList.remove('hidden');
}

function closeDeptModal() {
    document.getElementById('deptModal')?.classList.add('hidden');
}

async function saveDepartment(e) {
    e.preventDefault();
    const origId = document.getElementById('mDeptIdOriginal').value;
    const deptId = document.getElementById('mDeptId').value.trim().toUpperCase();
    const deptName = document.getElementById('mDeptName').value.trim();
    const collegeName = document.getElementById('mCollegeName').value.trim();

    if (!/^[A-Z0-9_]{2,10}$/.test(deptId)) {
        showAdminToast('防呆攔截：系所代碼僅限 2~10 碼英數大寫（如 CS、NURS、IM）', 'error');
        return;
    }
    if (!deptName || !collegeName) {
        showAdminToast('防呆攔截：科系名稱與所屬學院皆不可空白', 'error');
        return;
    }
    if (deptName.length > 50 || collegeName.length > 50) {
        showAdminToast('防呆攔截：科系名稱與學院名稱不可超過 50 個字元', 'error');
        return;
    }

    const payload = {
        dept_id: deptId,
        dept_name: deptName,
        college_name: collegeName
    };

    try {
        if (origId) {
            await adminFetch(`/api/admin/departments/${origId}`, { method: 'PUT', body: JSON.stringify(payload) });
            showAdminToast(`科系「${payload.dept_name}」資訊已更新`);
        } else {
            await adminFetch('/api/admin/departments', { method: 'POST', body: JSON.stringify(payload) });
            showAdminToast(`已成功新增科系「${payload.dept_name}」(${deptId})`);
        }
        closeDeptModal();
        loadDepartments();
        refreshDbStatus();
    } catch (e) { }
}

async function deleteDepartment(deptId, deptName) {
    const d = coreDataCache.departments.find(x => x.dept_id === deptId);
    if (d && ((d.student_count || 0) > 0 || (d.course_count || 0) > 0)) {
        showAdminToast(`防呆攔截：科系「${deptName}」下仍有 ${d.student_count || 0} 名學生與 ${d.course_count || 0} 門課程，不可直接刪除！`, 'error');
        return;
    }
    if (!confirm(`確定要刪除科系「${deptName}」(${deptId})？\n若有學生學籍或課程綁定此科系將被系統安全防護擋下。`)) return;
    try {
        await adminFetch(`/api/admin/departments/${deptId}`, { method: 'DELETE' });
        showAdminToast(`科系「${deptName}」已成功刪除`);
        loadDepartments();
        refreshDbStatus();
    } catch (e) { }
}

// ==========================================
// 4. 全校課程地圖與先修擋修 (course_map)
// ==========================================
// 防呆輔助：檢查將 candidatePrereqId 設為 targetCourseId 的先修課是否會形成循環擋修
function wouldCreateCircularPrerequisite(targetCourseId, candidatePrereqId) {
    if (!targetCourseId || !candidatePrereqId) return false;
    if (targetCourseId === candidatePrereqId) return true;
    const visited = new Set([targetCourseId]);
    let curr = candidatePrereqId;
    while (curr) {
        if (visited.has(curr)) return true;
        visited.add(curr);
        const found = coreDataCache.courses.find(x => x.course_id === curr);
        curr = found ? found.prerequisite_id : null;
    }
    return false;
}

// 12/24 推薦選課進度：行政人員、管理員只看每位學生「完成推薦選課了沒」，不看選了哪些課 (課程明細只有班導看得到)
let adminPlanClass = '';
async function loadAdminPlanStatus(className) {
    const box = document.getElementById('adminPlanStatus');
    if (!box) return;
    if (className !== undefined) adminPlanClass = className;
    try {
        const r = await adminFetch('/api/campus/course-plan/class-status' + (adminPlanClass ? `?class_name=${encodeURIComponent(adminPlanClass)}` : ''));
        const tone = { done: 'bg-emerald-50 border-emerald-200 text-emerald-800', pressed: 'bg-amber-50 border-amber-200 text-amber-900', manual: 'bg-sky-50 border-sky-200 text-sky-800', none: 'bg-slate-100 border-slate-200 text-slate-600' };
        const badge = st => `<span class="inline-block text-[11px] font-bold border rounded px-1.5 py-0.5 whitespace-nowrap ${tone[st.code] || tone.none}">${escapeHtml(st.label)}</span>`;
        const order = ['done', 'pressed', 'manual', 'none'];
        box.innerHTML = `<details open><summary class="cursor-pointer font-bold text-slate-900">🧮 推薦選課進度 <span class="text-xs font-normal text-slate-500">${escapeHtml(r.class_name)}</span></summary>
            <div class="mt-3 space-y-3">
                <div class="flex flex-wrap items-center gap-2 text-xs"><label class="text-slate-600">班級
                    <select onchange="loadAdminPlanStatus(this.value)" class="ml-1 border border-slate-300 rounded px-2 py-1 bg-white">${r.classes.map(c => `<option ${c === r.class_name ? 'selected' : ''}>${escapeHtml(c)}</option>`).join('')}</select></label>
                    ${order.map(k => badge({ code: k, label: `${r.labels[k]} ${r.counts[k]} 人` })).join('')}</div>
                <p class="text-xs text-slate-500">只顯示每位學生完成推薦選課了沒；選了哪些課只有班導看得到。正式選課以學校選課系統為準。</p>
                <div class="grid grid-cols-1 md:grid-cols-2 gap-1.5">${r.data.map(s => `<div class="flex flex-wrap items-center justify-between gap-2 border border-slate-200 rounded px-3 py-1.5 text-sm"><span>${escapeHtml(s.full_name)} <span class="text-[11px] text-slate-500">${escapeHtml(s.student_id)}</span></span>${badge(s.status)}</div>`).join('') || '<div class="text-sm text-slate-500">這個班沒有學生資料。</div>'}</div>
            </div></details>`;
    } catch (e) { box.innerHTML = `<div class="text-xs text-rose-700">推薦選課進度讀取失敗：${escapeHtml(e.message)}</div>`; }
}

async function loadCourseMap() {
    loadAdminPlanStatus();
    const dept = document.getElementById('filterCourseDept')?.value || '';
    const type = document.getElementById('filterCourseType')?.value || '';
    const search = document.getElementById('filterCourseSearch')?.value || '';
    const tbody = document.getElementById('courseTableBody');
    if (!tbody) return;

    tbody.innerHTML = '<tr><td colspan="8" class="p-6 text-center text-slate-400">載入全校課程地圖中...</td></tr>';
    try {
        const params = new URLSearchParams();
        if (dept) params.set('dept_id', dept);
        if (type) params.set('course_type', type);
        if (search) params.set('search', search);

        const res = await adminFetch(`/api/admin/course-map?${params.toString()}`);
        coreDataCache.courses = res.data || [];
        const countSpan = document.getElementById('courseCountBadge');
        if (countSpan) countSpan.textContent = coreDataCache.courses.length;

        if (coreDataCache.courses.length === 0) {
            tbody.innerHTML = '<tr><td colspan="8" class="p-6 text-center text-slate-400">查無符合條件的課程</td></tr>';
            return;
        }

        tbody.innerHTML = coreDataCache.courses.map(c => {
            const prereqBadge = c.prerequisite_id ? `
                <div class="flex items-center gap-1.5 whitespace-nowrap">
                    <span class="bg-rose-100 text-rose-800 text-[10px] font-bold px-1.5 py-0.5 rounded border border-rose-300 shrink-0">擋修</span>
                    <span class="font-medium text-slate-800 text-xs">${escapeHtml(c.prerequisite_name || c.prerequisite_id)} (${escapeHtml(c.prerequisite_id)})</span>
                </div>
            ` : '<span class="text-slate-300">無</span>';

            const typePill = c.is_required
                ? `<span class="bg-amber-100 text-amber-900 font-semibold px-2 py-0.5 rounded text-xs whitespace-nowrap">${escapeHtml(c.course_type)} (必修)</span>`
                : `<span class="bg-slate-100 text-slate-700 px-2 py-0.5 rounded text-xs whitespace-nowrap">${escapeHtml(c.course_type)} (選修)</span>`;

            return `
                <tr class="hover:bg-slate-50 transition border-b border-slate-100">
                    <td class="p-3 font-mono font-bold text-ukn-800 whitespace-nowrap">${escapeHtml(c.course_id)}</td>
                    <td class="p-3 cell-wrap">
                        <div class="font-bold text-slate-900">${escapeHtml(c.course_name)}</div>
                        ${c.description ? `<div class="text-[11px] text-slate-500 line-clamp-1">${escapeHtml(c.description)}</div>` : ''}
                    </td>
                    <td class="p-3 text-xs font-mono font-bold text-slate-800 whitespace-nowrap">${c.credits} 學分 / ${c.semester_hours || c.credits} 時</td>
                    <td class="p-3 text-xs whitespace-nowrap">${typePill}</td>
                    <td class="p-3 text-xs whitespace-nowrap"><span class="font-medium text-slate-700">${escapeHtml(c.dept_name || c.dept_id)}</span></td>
                    <td class="p-3 text-xs font-medium text-slate-600 whitespace-nowrap">${escapeHtml(c.semester_suggest || '—')}</td>
                    <td class="p-3 text-xs whitespace-nowrap">${prereqBadge}</td>
                    <td class="p-3 text-center space-x-1 whitespace-nowrap">
                        <button onclick="openCourseModal('edit', '${c.course_id}')" class="bg-ukn-800 hover:bg-ukn-700 text-white px-2.5 py-1 rounded text-xs font-semibold">編輯</button>
                        <button onclick="deleteCourse('${c.course_id}', '${escapeHtml(c.course_name)}')" class="border border-rose-300 text-rose-700 hover:bg-rose-50 px-2.5 py-1 rounded text-xs font-semibold">刪除</button>
                    </td>
                </tr>
            `;
        }).join('');
    } catch (e) {
        tbody.innerHTML = `<tr><td colspan="8" class="p-4 text-center text-rose-600">載入失敗：${escapeHtml(e.message)}</td></tr>`;
    }
}

function openCourseModal(mode, courseId = null) {
    const modal = document.getElementById('courseModal');
    if (!modal) return;
    const title = document.getElementById('courseModalTitle');
    document.getElementById('courseForm').reset();
    document.getElementById('mCourseIdOriginal').value = '';

    // 更新開課系所下拉選單
    const deptSelect = document.getElementById('mCourseDept');
    if (deptSelect && deptSelect.children.length === 0) {
        updateDeptDropdownOptions(coreDataCache.departments);
    }

    // 更新先修課程下拉選單（防呆：排除自身以及會造成循環擋修的下游課程）
    const prereqSelect = document.getElementById('mCoursePrereq');
    prereqSelect.innerHTML = '<option value="">(無先修科目，不設擋修限制)</option>';
    coreDataCache.courses.forEach(c => {
        if (mode === 'edit' && wouldCreateCircularPrerequisite(courseId, c.course_id)) return;
        const opt = document.createElement('option');
        opt.value = c.course_id;
        opt.textContent = `${c.course_name} (${c.course_id}) · ${c.credits}學分`;
        prereqSelect.appendChild(opt);
    });

    if (mode === 'add') {
        title.textContent = '新增全校課程與擋修機制';
        document.getElementById('mCourseId').readOnly = false;
        document.getElementById('mCourseId').classList.remove('bg-slate-100');
    } else {
        const c = coreDataCache.courses.find(x => x.course_id === courseId);
        if (!c) return;
        title.textContent = `編輯課程：${c.course_name} (${c.course_id})`;
        document.getElementById('mCourseIdOriginal').value = c.course_id;
        document.getElementById('mCourseId').value = c.course_id;
        document.getElementById('mCourseId').readOnly = true;
        document.getElementById('mCourseId').classList.add('bg-slate-100');
        document.getElementById('mCourseName').value = c.course_name;
        document.getElementById('mCourseCredits').value = c.credits;
        document.getElementById('mCourseHours').value = c.semester_hours || c.credits;
        document.getElementById('mCourseDept').value = c.dept_id;
        document.getElementById('mCourseType').value = c.course_type;
        document.getElementById('mCourseIsRequired').value = c.is_required ? '1' : '0';
        document.getElementById('mCourseSemester').value = c.semester_suggest || '大一上';
        document.getElementById('mCoursePrereq').value = c.prerequisite_id || '';
        document.getElementById('mCourseDesc').value = c.description || '';
    }
    modal.classList.remove('hidden');
}

function closeCourseModal() {
    document.getElementById('courseModal')?.classList.add('hidden');
}

async function saveCourse(e) {
    e.preventDefault();
    const origId = document.getElementById('mCourseIdOriginal').value;
    const courseId = document.getElementById('mCourseId').value.trim().toUpperCase();
    const courseName = document.getElementById('mCourseName').value.trim();
    const credits = parseInt(document.getElementById('mCourseCredits').value, 10);
    const hours = parseFloat(document.getElementById('mCourseHours').value);
    const prereqId = document.getElementById('mCoursePrereq').value.trim() || null;

    if (!/^[A-Z0-9_\-]{2,20}$/.test(courseId)) {
        showAdminToast('防呆攔截：課程代碼格式不正確，僅限 2~20 碼英數大寫（如 CS101、NURS201）', 'error');
        return;
    }
    if (!courseName || courseName.length > 80) {
        showAdminToast('防呆攔截：課程名稱不可為空且不可超過 80 個字元', 'error');
        return;
    }
    if (isNaN(credits) || credits < 0 || credits > 15) {
        showAdminToast('防呆攔截：學分數必須介於 0 ~ 15 學分之間', 'error');
        return;
    }
    if (isNaN(hours) || hours < 0 || hours > 20) {
        showAdminToast('防呆攔截：每週授課時數必須介於 0 ~ 20 小時之間', 'error');
        return;
    }
    if (prereqId && wouldCreateCircularPrerequisite(origId || courseId, prereqId)) {
        showAdminToast('防呆攔截：先修課程不可設定為自己或會造成循環擋修（A ↔ B）的科目！', 'error');
        return;
    }

    const payload = {
        course_id: courseId,
        course_name: courseName,
        credits,
        semester_hours: hours,
        dept_id: document.getElementById('mCourseDept').value,
        course_type: document.getElementById('mCourseType').value,
        is_required: document.getElementById('mCourseIsRequired').value === '1',
        semester_suggest: document.getElementById('mCourseSemester').value.trim(),
        prerequisite_id: prereqId,
        description: document.getElementById('mCourseDesc').value.trim() || null
    };

    try {
        if (origId) {
            await adminFetch(`/api/admin/course-map/${origId}`, { method: 'PUT', body: JSON.stringify(payload) });
            showAdminToast(`課程「${payload.course_name}」已更新`);
        } else {
            await adminFetch('/api/admin/course-map', { method: 'POST', body: JSON.stringify(payload) });
            showAdminToast(`已成功新增課程「${payload.course_name}」(${courseId})`);
        }
        closeCourseModal();
        loadCourseMap();
        refreshDbStatus();
    } catch (e) { }
}

async function deleteCourse(courseId, courseName) {
    const dependentCourses = coreDataCache.courses.filter(x => x.prerequisite_id === courseId);
    if (dependentCourses.length > 0) {
        const names = dependentCourses.map(x => `${x.course_name}(${x.course_id})`).join('、');
        showAdminToast(`防呆攔截：課程「${courseName}」目前被設為【${names}】的先修擋修科目，請先解除擋修關聯後再刪除！`, 'error');
        return;
    }
    if (!confirm(`確定要刪除課程「${courseName}」(${courseId})？\n若有學生歷年成績綁定此課程，將被系統安全防護擋下。`)) return;
    try {
        await adminFetch(`/api/admin/course-map/${courseId}`, { method: 'DELETE' });
        showAdminToast(`課程「${courseName}」已成功刪除`);
        loadCourseMap();
        refreshDbStatus();
    } catch (e) { }
}

// ==========================================
// 5. 各系畢業門檻 (graduation_requirements)
// ==========================================
async function loadGraduationRequirements() {
    const tbody = document.getElementById('gradReqTableBody');
    if (!tbody) return;
    tbody.innerHTML = '<tr><td colspan="9" class="p-6 text-center text-slate-400">載入各系畢業門檻中...</td></tr>';
    try {
        const res = await adminFetch('/api/admin/graduation-requirements');
        coreDataCache.gradReqs = res.data || [];
        const countSpan = document.getElementById('gradReqCountBadge');
        if (countSpan) countSpan.textContent = coreDataCache.gradReqs.length;

        tbody.innerHTML = coreDataCache.gradReqs.map(g => `
            <tr class="hover:bg-slate-50 transition border-b border-slate-100">
                <td class="p-3 whitespace-nowrap">
                    <div class="flex items-center gap-2">
                        <span class="font-bold text-slate-900">${escapeHtml(g.dept_name || g.dept_id)}</span>
                        <span class="text-xs font-mono text-slate-400">(${escapeHtml(g.dept_id)})</span>
                    </div>
                </td>
                <td class="p-3 font-mono font-bold text-emerald-800 text-sm whitespace-nowrap">${g.total_credits_req} 學分</td>
                <td class="p-3 font-mono text-slate-700 text-xs whitespace-nowrap">${g.major_required_req} 學分</td>
                <td class="p-3 font-mono text-slate-700 text-xs whitespace-nowrap">${g.major_elective_req} 學分</td>
                <td class="p-3 font-mono text-slate-700 text-xs whitespace-nowrap">${g.general_req} 學分</td>
                <td class="p-3 text-xs whitespace-nowrap">
                    <span class="bg-amber-50 text-amber-900 border border-amber-200 px-2 py-0.5 rounded font-medium">${escapeHtml(g.english_threshold_name)}</span>
                </td>
                <td class="p-3 font-mono text-xs text-slate-600 whitespace-nowrap">${g.ethics_req} 學分</td>
                <td class="p-3 font-mono text-xs text-slate-600 whitespace-nowrap">${g.project_req} 學分</td>
                <td class="p-3 text-center space-x-1 whitespace-nowrap">
                    <button onclick="openGradReqModal('edit', ${g.req_id})" class="bg-ukn-800 hover:bg-ukn-700 text-white px-2.5 py-1 rounded text-xs font-semibold">編輯</button>
                    <button onclick="deleteGradReq(${g.req_id}, '${escapeHtml(g.dept_id)}')" class="border border-rose-300 text-rose-700 hover:bg-rose-50 px-2.5 py-1 rounded text-xs font-semibold">刪除</button>
                </td>
            </tr>
        `).join('');
    } catch (e) {
        tbody.innerHTML = `<tr><td colspan="9" class="p-4 text-center text-rose-600">載入失敗：${escapeHtml(e.message)}</td></tr>`;
    }
}

function openGradReqModal(mode, reqId = null) {
    const modal = document.getElementById('gradReqModal');
    if (!modal) return;
    const title = document.getElementById('gradReqModalTitle');
    document.getElementById('gradReqForm').reset();
    document.getElementById('mReqId').value = '';

    if (mode === 'add') {
        title.textContent = '設定系所畢業學分與證照門檻';
        document.getElementById('mGradDept').disabled = false;
    } else {
        const g = coreDataCache.gradReqs.find(x => x.req_id === reqId);
        if (!g) return;
        title.textContent = `編輯畢業門檻：${g.dept_name || g.dept_id}`;
        document.getElementById('mReqId').value = g.req_id;
        document.getElementById('mGradDept').value = g.dept_id;
        document.getElementById('mGradDept').disabled = true;
        document.getElementById('mTotalCreditsReq').value = g.total_credits_req;
        document.getElementById('mMajorReq').value = g.major_required_req;
        document.getElementById('mMajorElec').value = g.major_elective_req;
        document.getElementById('mGeneralReq').value = g.general_req;
        document.getElementById('mEnglishThreshold').value = g.english_threshold_name;
        document.getElementById('mEthicsReq').value = g.ethics_req;
        document.getElementById('mProjectReq').value = g.project_req;
    }
    modal.classList.remove('hidden');
}

function closeGradReqModal() {
    document.getElementById('gradReqModal')?.classList.add('hidden');
}

async function saveGradReq(e) {
    e.preventDefault();
    const id = document.getElementById('mReqId').value;
    const totalCredits = parseInt(document.getElementById('mTotalCreditsReq').value, 10);
    const majorReq = parseInt(document.getElementById('mMajorReq').value, 10);
    const majorElec = parseInt(document.getElementById('mMajorElec').value, 10);
    const generalReq = parseInt(document.getElementById('mGeneralReq').value, 10);
    const ethicsReq = parseInt(document.getElementById('mEthicsReq').value, 10);
    const projectReq = parseInt(document.getElementById('mProjectReq').value, 10);

    if (isNaN(totalCredits) || totalCredits < 50 || totalCredits > 300) {
        showAdminToast('防呆攔截：畢業總學分門檻須介於 50 ~ 300 學分之間', 'error');
        return;
    }
    if ([majorReq, majorElec, generalReq, ethicsReq, projectReq].some(v => isNaN(v) || v < 0 || v > 250)) {
        showAdminToast('防呆攔截：各分項學分不可為負數或超過 250 學分', 'error');
        return;
    }
    const subSum = majorReq + majorElec + generalReq;
    if (subSum > totalCredits) {
        showAdminToast(`防呆攔截：專業必修(${majorReq}) + 專業選修(${majorElec}) + 通識(${generalReq}) = ${subSum} 學分，不可超過畢業總學分 (${totalCredits})！`, 'error');
        return;
    }

    const payload = {
        dept_id: document.getElementById('mGradDept').value,
        total_credits_req: totalCredits,
        major_required_req: majorReq,
        major_elective_req: majorElec,
        general_req: generalReq,
        english_threshold_name: document.getElementById('mEnglishThreshold').value.trim(),
        ethics_req: ethicsReq,
        project_req: projectReq
    };

    try {
        if (id) {
            await adminFetch(`/api/admin/graduation-requirements/${id}`, { method: 'PUT', body: JSON.stringify(payload) });
            showAdminToast(`科系「${payload.dept_id}」畢業門檻已更新`);
        } else {
            await adminFetch('/api/admin/graduation-requirements', { method: 'POST', body: JSON.stringify(payload) });
            showAdminToast(`已成功設定科系「${payload.dept_id}」畢業門檻`);
        }
        closeGradReqModal();
        loadGraduationRequirements();
        refreshDbStatus();
    } catch (e) { }
}

async function deleteGradReq(reqId, deptId) {
    if (!confirm(`確定要刪除科系「${deptId}」的畢業門檻標準？`)) return;
    try {
        await adminFetch(`/api/admin/graduation-requirements/${reqId}`, { method: 'DELETE' });
        showAdminToast(`科系「${deptId}」畢業門檻已刪除`);
        loadGraduationRequirements();
        refreshDbStatus();
    } catch (e) { }
}

// ==========================================
// 6. 知識庫主分類、總目錄 (knowledge_categories)
// ==========================================
async function loadKnowledgeCategories() {
    const tbody = document.getElementById('catTableBody');
    if (!tbody) return;
    tbody.innerHTML = '<tr><td colspan="6" class="p-6 text-center text-slate-400">載入知識庫大類中...</td></tr>';
    try {
        const res = await adminFetch('/api/admin/knowledge-categories');
        coreDataCache.categories = res.data || [];
        const countSpan = document.getElementById('catCountBadge');
        if (countSpan) countSpan.textContent = coreDataCache.categories.length;

        // 同步更新同義詞與規章的新增下拉選單
        updateCategoryDropdowns(coreDataCache.categories);

        tbody.innerHTML = coreDataCache.categories.map(c => {
            const hasBoundItems = (c.article_count || 0) > 0 || (c.synonym_count || 0) > 0;
            const deleteBtn = hasBoundItems
                ? `<button onclick="deleteCategory(${c.category_id}, '${escapeHtml(c.category_name)}')" title="此分類下有 ${c.article_count || 0} 篇規章與 ${c.synonym_count || 0} 筆同義詞，系統防呆保護中" class="border border-slate-200 text-slate-400 hover:bg-slate-100 px-2.5 py-1 rounded text-xs font-semibold">刪除</button>`
                : `<button onclick="deleteCategory(${c.category_id}, '${escapeHtml(c.category_name)}')" class="border border-rose-300 text-rose-700 hover:bg-rose-50 px-2.5 py-1 rounded text-xs font-semibold">刪除</button>`;
            return `
            <tr class="hover:bg-slate-50 transition border-b border-slate-100">
                <td class="p-3 font-mono text-slate-500">${c.category_id}</td>
                <td class="p-3 text-2xl text-center w-12">${escapeHtml(c.icon || '📖')}</td>
                <td class="p-3 font-bold text-slate-900">${escapeHtml(c.category_name)}</td>
                <td class="p-3 font-mono font-semibold text-slate-700">${c.sort_order}</td>
                <td class="p-3 text-xs">
                    <span class="bg-indigo-50 text-indigo-800 px-2 py-0.5 rounded font-mono font-medium">${c.article_count || 0} 篇規章</span>
                    <span class="text-slate-400 text-[10px] ml-1">(${c.synonym_count || 0} 同義詞)</span>
                </td>
                <td class="p-3 text-center space-x-1 whitespace-nowrap">
                    <button onclick="openCategoryModal('edit', ${c.category_id})" class="bg-ukn-800 hover:bg-ukn-700 text-white px-2.5 py-1 rounded text-xs font-semibold">編輯</button>
                    ${deleteBtn}
                </td>
            </tr>
        `}).join('');
    } catch (e) {
        tbody.innerHTML = `<tr><td colspan="6" class="p-4 text-center text-rose-600">載入失敗：${escapeHtml(e.message)}</td></tr>`;
    }
}

function updateCategoryDropdowns(cats) {
    const selects = ['mCategory', 'mSynCategory', 'convCategory'];
    selects.forEach(sId => {
        const el = document.getElementById(sId);
        if (!el) return;
        const currentVal = el.value;
        el.innerHTML = sId === 'mSynCategory' ? '<option value="">(全站通用 / 未分類)</option>' : '';
        cats.forEach(c => {
            const opt = document.createElement('option');
            opt.value = c.category_id;
            opt.textContent = `${c.icon || '📖'} ${c.category_name}`;
            el.appendChild(opt);
        });
        if (currentVal && [...el.options].some(o => o.value === currentVal)) {
            el.value = currentVal;
        } else if (sId !== 'mSynCategory' && cats.length > 0) {
            el.value = String(cats[0].category_id);
        }
    });
}

function openCategoryModal(mode, catId = null) {
    const modal = document.getElementById('categoryModal');
    if (!modal) return;
    const title = document.getElementById('categoryModalTitle');
    document.getElementById('categoryForm').reset();
    document.getElementById('mCategoryId').value = '';

    if (mode === 'add') {
        title.textContent = '新增知識庫最頂層主分類';
        document.getElementById('mCatSort').value = coreDataCache.categories.length + 1;
    } else {
        const c = coreDataCache.categories.find(x => x.category_id === catId);
        if (!c) return;
        title.textContent = `編輯主分類：${c.category_name}`;
        document.getElementById('mCategoryId').value = c.category_id;
        document.getElementById('mCatName').value = c.category_name;
        document.getElementById('mCatIcon').value = c.icon || '📖';
        document.getElementById('mCatSort').value = c.sort_order;
    }
    modal.classList.remove('hidden');
}

function closeCategoryModal() {
    document.getElementById('categoryModal')?.classList.add('hidden');
}

async function saveCategory(e) {
    e.preventDefault();
    const id = document.getElementById('mCategoryId').value;
    const catName = document.getElementById('mCatName').value.trim();
    const sortOrder = parseInt(document.getElementById('mCatSort').value, 10);

    if (!catName || catName.length > 50) {
        showAdminToast('防呆攔截：主分類名稱不可為空且不可超過 50 個字元', 'error');
        return;
    }
    if (isNaN(sortOrder) || sortOrder < 0 || sortOrder > 999) {
        showAdminToast('防呆攔截：排序權重須為 0 ~ 999 之間的整數', 'error');
        return;
    }

    const payload = {
        category_name: catName,
        icon: document.getElementById('mCatIcon').value.trim() || '📖',
        sort_order: sortOrder
    };

    try {
        if (id) {
            await adminFetch(`/api/admin/knowledge-categories/${id}`, { method: 'PUT', body: JSON.stringify(payload) });
            showAdminToast(`主分類「${payload.category_name}」已更新`);
        } else {
            await adminFetch('/api/admin/knowledge-categories', { method: 'POST', body: JSON.stringify(payload) });
            showAdminToast(`已成功新增主分類「${payload.category_name}」`);
        }
        closeCategoryModal();
        loadKnowledgeCategories();
        refreshDbStatus();
    } catch (e) { }
}

async function deleteCategory(catId, catName) {
    const c = coreDataCache.categories.find(x => x.category_id === catId);
    if (c && ((c.article_count || 0) > 0 || (c.synonym_count || 0) > 0)) {
        showAdminToast(`防呆攔截：分類「${catName}」下仍有 ${c.article_count || 0} 篇規章與 ${c.synonym_count || 0} 筆同義詞，不可直接刪除！`, 'error');
        return;
    }
    if (!confirm(`確定要刪除主分類「${catName}」？\n若分類下仍有條文將無法刪除。`)) return;
    try {
        await adminFetch(`/api/admin/knowledge-categories/${catId}`, { method: 'DELETE' });
        showAdminToast(`主分類「${catName}」已刪除`);
        loadKnowledgeCategories();
        refreshDbStatus();
    } catch (e) { }
}

// ==========================================
// 7. 搜尋同義詞字典 (synonym_dictionary)
// ==========================================
async function loadAdminSynonyms() {
    const search = document.getElementById('filterSynonymSearch')?.value || '';
    const tbody = document.getElementById('synonymTableBody');
    if (!tbody) return;

    tbody.innerHTML = '<tr><td colspan="5" class="p-6 text-center text-slate-400">載入同義詞對照庫中...</td></tr>';
    try {
        const params = new URLSearchParams();
        if (search) params.set('search', search);

        const res = await adminFetch(`/api/admin/synonyms?${params.toString()}`);
        coreDataCache.synonyms = res.data || [];
        const countSpan = document.getElementById('synonymCountBadge');
        if (countSpan) countSpan.textContent = coreDataCache.synonyms.length;

        tbody.innerHTML = coreDataCache.synonyms.map(s => `
            <tr class="hover:bg-slate-50 transition border-b border-slate-100">
                <td class="p-3 font-mono text-slate-500">${s.synonym_id}</td>
                <td class="p-3 font-bold text-slate-900">
                    <span class="bg-amber-50 text-amber-900 border border-amber-200 px-2 py-0.5 rounded">${escapeHtml(s.user_keyword)}</span>
                </td>
                <td class="p-3 font-bold text-ukn-800 flex items-center gap-1.5">
                    <span class="text-slate-400 font-normal">→</span>
                    <span class="bg-emerald-50 text-emerald-800 border border-emerald-200 px-2 py-0.5 rounded">${escapeHtml(s.official_term)}</span>
                </td>
                <td class="p-3 text-xs text-slate-600">
                    ${s.category_name ? `<span class="bg-slate-100 text-slate-700 px-2 py-0.5 rounded">${escapeHtml(s.icon || '')} ${escapeHtml(s.category_name)}</span>` : '<span class="text-slate-400">全站通用</span>'}
                </td>
                <td class="p-3 text-center space-x-1 whitespace-nowrap">
                    <button onclick="openSynonymModal('edit', ${s.synonym_id})" class="bg-ukn-800 hover:bg-ukn-700 text-white px-2.5 py-1 rounded text-xs font-semibold">編輯</button>
                    <button onclick="deleteSynonym(${s.synonym_id}, '${escapeHtml(s.user_keyword)}')" class="border border-rose-300 text-rose-700 hover:bg-rose-50 px-2.5 py-1 rounded text-xs font-semibold">刪除</button>
                </td>
            </tr>
        `).join('');
    } catch (e) {
        tbody.innerHTML = `<tr><td colspan="5" class="p-4 text-center text-rose-600">載入失敗：${escapeHtml(e.message)}</td></tr>`;
    }
}

function openSynonymModal(mode = 'add', synId = null) {
    const modal = document.getElementById('synonymModal');
    if (!modal) return;
    const title = document.getElementById('synonymModalTitle');
    document.getElementById('synonymForm').reset();
    document.getElementById('mSynId').value = '';

    if (mode === 'add') {
        title.textContent = '新增學生日常俗稱與法規條文同義詞對照';
    } else {
        const s = coreDataCache.synonyms.find(x => x.synonym_id === synId);
        if (!s) return;
        title.textContent = `編輯同義詞：${s.user_keyword} → ${s.official_term}`;
        document.getElementById('mSynId').value = s.synonym_id;
        document.getElementById('mSynUserKeyword').value = s.user_keyword;
        document.getElementById('mSynOfficialTerm').value = s.official_term;
        document.getElementById('mSynCategory').value = s.category_id || '';
    }
    modal.classList.remove('hidden');
}

function closeSynonymModal() {
    document.getElementById('synonymModal')?.classList.add('hidden');
}

async function saveSynonym(e) {
    e.preventDefault();
    const id = document.getElementById('mSynId')?.value;
    const userKeyword = (document.getElementById('mSynUserKeyword')?.value || document.getElementById('sKeyword')?.value || '').trim();
    const officialTerm = (document.getElementById('mSynOfficialTerm')?.value || document.getElementById('sOfficial')?.value || '').trim();
    const categoryId = document.getElementById('mSynCategory')?.value || document.getElementById('sCategory')?.value || null;

    if (!userKeyword || !officialTerm) {
        showAdminToast('日常俗稱與官方標準名稱為必填', 'error');
        return;
    }
    if (userKeyword.length > 50 || officialTerm.length > 50) {
        showAdminToast('防呆攔截：俗稱關鍵字與正式條文名稱不可超過 50 個字元', 'error');
        return;
    }
    if (userKeyword.toLowerCase() === officialTerm.toLowerCase()) {
        showAdminToast('防呆攔截：俗稱關鍵字與正式條文名稱不可完全相同（避免自我映射）', 'error');
        return;
    }

    const payload = {
        user_keyword: userKeyword,
        official_term: officialTerm,
        category_id: categoryId
    };

    try {
        if (id) {
            await adminFetch(`/api/admin/synonyms/${id}`, { method: 'PUT', body: JSON.stringify(payload) });
            showAdminToast(`同義詞「${payload.user_keyword}」已更新`);
        } else {
            await adminFetch('/api/admin/synonyms', { method: 'POST', body: JSON.stringify(payload) });
            showAdminToast(`已成功新增同義詞「${payload.user_keyword}」→「${payload.official_term}」`);
        }
        closeSynonymModal();
        if (typeof loadAdminSynonyms === 'function') await loadAdminSynonyms();
        refreshDbStatus();
    } catch (e) { }
}

async function deleteSynonym(synId, keyword) {
    if (!confirm(`確定要刪除同義詞「${keyword}」？`)) return;
    try {
        await adminFetch(`/api/admin/synonyms/${synId}`, { method: 'DELETE' });
        showAdminToast(`同義詞「${keyword}」已刪除`);
        loadAdminSynonyms();
        refreshDbStatus();
    } catch (e) { }
}

// ==========================================
// 8. 系統稽核日誌 (audit_logs - 檢視異動與防竄改 Diff)
// ==========================================
async function loadAuditLogs() {
    const tableFilter = document.getElementById('filterAuditTable')?.value || '';
    const actionFilter = document.getElementById('filterAuditAction')?.value || '';
    const changedBy = document.getElementById('filterAuditUser')?.value || '';
    const tbody = document.getElementById('auditTableBody');
    if (!tbody) return;

    tbody.innerHTML = '<tr><td colspan="8" class="p-6 text-center text-slate-400">載入系統稽核異動紀錄中...</td></tr>';
    try {
        const params = new URLSearchParams();
        if (tableFilter) params.set('table_name', tableFilter);
        if (actionFilter) params.set('action', actionFilter);
        if (changedBy) params.set('changed_by', changedBy);

        const res = await adminFetch(`/api/admin/core/audit-logs?${params.toString()}`);
        coreDataCache.auditLogs = res.data || [];
        const countSpan = document.getElementById('auditCountBadge');
        if (countSpan) countSpan.textContent = coreDataCache.auditLogs.length;

        if (coreDataCache.auditLogs.length === 0) {
            tbody.innerHTML = '<tr><td colspan="8" class="p-6 text-center text-slate-400">目前尚無符合條件的稽核紀錄</td></tr>';
            return;
        }

        const tableLabelMap = {
            users: '帳號與權限',
            departments: '科系與學院',
            course_map: '課程與擋修',
            graduation_requirements: '畢業門檻',
            knowledge_categories: '知識庫分類',
            synonym_dictionary: '同義詞對照',
            knowledge_base: '校規條文',
            student_credits: '學生修課成績',
            attendance_records: '出缺勤紀錄',
            student_records: '獎懲與幹部紀錄',
            visitor_logs: '訪客登記',
            checklist_items: '申辦流程',
            deadlines: '重要期限',
            academic_calendar: '校曆事項',
            links: '學生專區連結',
            faculty_profiles: '教師專長',
            conduct_settings: '操行計分規則',
            anniversary_events: '校慶設定',
            anniversary_wishes: '校慶祝福'
        };

        tbody.innerHTML = coreDataCache.auditLogs.map(log => {
            const actionColors = {
                'INSERT': 'bg-emerald-100 text-emerald-800 border-emerald-300',
                'UPDATE': 'bg-sky-100 text-sky-800 border-sky-300',
                'DELETE': 'bg-rose-100 text-rose-800 border-rose-300',
                '新增': 'bg-emerald-100 text-emerald-800 border-emerald-300',
                '修改': 'bg-sky-100 text-sky-800 border-sky-300',
                '刪除': 'bg-rose-100 text-rose-800 border-rose-300'
            };
            const actionLabel = { 'INSERT': '新增', 'UPDATE': '修改', 'DELETE': '刪除' }[log.action] || log.action;
            const actionBadge = `<span class="px-2 py-0.5 rounded text-xs border font-bold whitespace-nowrap ${actionColors[log.action] || 'bg-slate-100 text-slate-700'}">${escapeHtml(actionLabel)}</span>`;
            const tableDisp = tableLabelMap[log.table_name] || log.table_name;

            return `
                <tr class="hover:bg-slate-50 transition border-b border-slate-100">
                    <td class="p-3 font-mono text-slate-500 text-xs whitespace-nowrap">${log.log_id}</td>
                    <td class="p-3 font-bold text-slate-900 text-xs whitespace-nowrap">${escapeHtml(tableDisp)}</td>
                    <td class="p-3 font-mono text-xs text-indigo-700 whitespace-nowrap">${escapeHtml(log.record_id)}</td>
                    <td class="p-3 whitespace-nowrap">${actionBadge}</td>
                    <td class="p-3 text-xs whitespace-nowrap">
                        <div class="flex items-center gap-1.5">
                            <span class="font-bold text-slate-900">${escapeHtml(log.changed_by)}</span>
                            ${log.changed_by_role ? `<span class="text-slate-400">(${escapeHtml(log.changed_by_role)})</span>` : ''}
                        </div>
                    </td>
                    <td class="p-3 font-mono text-xs text-slate-500 whitespace-nowrap">${escapeHtml(log.ip_address || '127.0.0.1')}</td>
                    <td class="p-3 font-mono text-xs text-slate-400 whitespace-nowrap">${escapeHtml(String(log.changed_at || ''))}</td>
                    <td class="p-3 text-center whitespace-nowrap">
                        <button onclick="showAuditDiffModal(${log.log_id})" class="bg-slate-800 hover:bg-slate-900 text-white text-xs px-2.5 py-1 rounded font-semibold whitespace-nowrap">
                            查看內容
                        </button>
                    </td>
                </tr>
            `;
        }).join('');
    } catch (e) {
        tbody.innerHTML = `<tr><td colspan="8" class="p-4 text-center text-rose-600">載入失敗：${escapeHtml(e.message)}</td></tr>`;
    }
}

function showAuditDiffModal(logId) {
    const log = coreDataCache.auditLogs.find(x => x.log_id === logId);
    if (!log) return;
    const modal = document.getElementById('auditDiffModal');
    if (!modal) return;

    document.getElementById('diffModalTitle').textContent = `稽核紀錄 #${log.log_id} · 表：${log.table_name} (鍵：${log.record_id})`;
    document.getElementById('diffMetaInfo').innerHTML = `
        <strong>動作：</strong>${escapeHtml(log.action)} ·
        <strong>操作者：</strong>${escapeHtml(log.changed_by)} (${escapeHtml(log.changed_by_role)}) ·
        <strong>時間：</strong>${escapeHtml(log.changed_at)} ·
        <strong>來源 IP：</strong>${escapeHtml(log.ip_address || '127.0.0.1')}
    `;

    const beforeBox = document.getElementById('diffBeforeJson');
    const afterBox = document.getElementById('diffAfterJson');
    beforeBox.textContent = log.before_json ? JSON.stringify(log.before_json, null, 2) : '(無前版資料 / 新增建置)';
    afterBox.textContent = log.after_json ? JSON.stringify(log.after_json, null, 2) : '(已被永久刪除)';

    modal.classList.remove('hidden');
}

function closeAuditDiffModal() {
    document.getElementById('auditDiffModal')?.classList.add('hidden');
}

// ==========================================
// 9. 全校搜尋日誌與效能 (search_logs)
// ==========================================
async function loadSearchLogs() {
    const search = document.getElementById('filterSearchLogsText')?.value || '';
    const tbody = document.getElementById('searchLogsTableBody');
    if (!tbody) return;

    tbody.innerHTML = '<tr><td colspan="4" class="p-6 text-center text-slate-400">載入全校搜尋日誌中...</td></tr>';
    try {
        const params = new URLSearchParams();
        if (search) params.set('search', search);

        const res = await adminFetch(`/api/admin/search-logs?${params.toString()}`);
        coreDataCache.searchLogs = res.data || [];
        const stats = res.stats || {};

        document.getElementById('statSearchTotal').textContent = stats.total_searches || 0;
        document.getElementById('statSearchMatched').textContent = stats.matched_count || 0;
        document.getElementById('statSearchUnmatched').textContent = stats.unmatched_count || 0;
        document.getElementById('statSearchMatchRate').textContent = `${stats.match_rate || 0}%`;

        // 熱搜榜
        const topBox = document.getElementById('topSearchQueriesBox');
        if (topBox && stats.top_queries) {
            topBox.innerHTML = stats.top_queries.map((q, idx) => `
                <div class="flex items-center justify-between text-xs py-1 border-b border-slate-100">
                    <span class="flex items-center gap-1.5 font-medium text-slate-800">
                        <span class="w-4 h-4 rounded-full ${idx < 3 ? 'bg-amber-500 text-white' : 'bg-slate-200 text-slate-700'} text-[10px] flex items-center justify-center font-bold">${idx + 1}</span>
                        ${escapeHtml(q.query)}
                    </span>
                    <span class="font-mono text-slate-500">${q.count} 次</span>
                </div>
            `).join('') || '<div class="text-xs text-slate-400">暫無資料</div>';
        }

        tbody.innerHTML = coreDataCache.searchLogs.map(l => `
            <tr class="hover:bg-slate-50 transition border-b border-slate-100">
                <td class="p-3 font-mono text-slate-500 text-xs">${l.id}</td>
                <td class="p-3 font-bold text-slate-900">${escapeHtml(l.query)}</td>
                <td class="p-3">
                    ${l.matched
                ? '<span class="bg-emerald-100 text-emerald-800 text-xs font-semibold px-2 py-0.5 rounded border border-emerald-300">成功命中</span>'
                : '<span class="bg-rose-100 text-rose-800 text-xs font-semibold px-2 py-0.5 rounded border border-rose-300">查無結果 (未命中)</span>'}
                </td>
                <td class="p-3 font-mono text-xs text-slate-400">${escapeHtml(String(l.created_at || ''))}</td>
            </tr>
        `).join('');
    } catch (e) {
        tbody.innerHTML = `<tr><td colspan="4" class="p-4 text-center text-rose-600">載入失敗：${escapeHtml(e.message)}</td></tr>`;
    }
}

// ==========================================
// 10. 學生歷年成績歷史 (student_credits - 具佐證效力)
// ==========================================
async function loadStudentCredits() {
    const sid = document.getElementById('filterCreditStudentId')?.value || '';
    const sem = document.getElementById('filterCreditSemester')?.value || '';
    const isPassed = document.getElementById('filterCreditPassed')?.value || '';
    const search = document.getElementById('filterCreditSearch')?.value || '';
    const tbody = document.getElementById('creditsTableBody');
    if (!tbody) return;

    tbody.innerHTML = '<tr><td colspan="8" class="p-6 text-center text-slate-400">載入學生歷年成績紀錄中...</td></tr>';
    try {
        const params = new URLSearchParams();
        if (sid) params.set('student_id', sid);
        if (sem) params.set('semester', sem);
        if (isPassed !== '') params.set('is_passed', isPassed);
        if (search) params.set('search', search);

        const res = await adminFetch(`/api/admin/student-credits?${params.toString()}`);
        coreDataCache.studentCredits = res.data || [];
        const stats = res.stats || {};

        document.getElementById('statCreditTotal').textContent = stats.total_courses || 0;
        document.getElementById('statCreditPassed').textContent = stats.passed_courses || 0;
        document.getElementById('statCreditFailed').textContent = stats.failed_courses || 0;
        document.getElementById('statCreditPassRate').textContent = `${stats.pass_rate || 0}%`;

        if (coreDataCache.studentCredits.length === 0) {
            tbody.innerHTML = '<tr><td colspan="8" class="p-6 text-center text-slate-400">目前尚無符合條件的學生成績檔案</td></tr>';
            return;
        }

        tbody.innerHTML = coreDataCache.studentCredits.map(c => `
            <tr class="hover:bg-slate-50 transition border-b border-slate-100">
                <td class="p-3 font-mono font-bold text-ukn-800">${escapeHtml(c.student_id)}</td>
                <td class="p-3">
                    <span class="font-bold text-slate-900">${escapeHtml(c.student_name || '')}</span>
                    <span class="text-xs text-slate-400 ml-1">(${escapeHtml(c.class_name || '')})</span>
                </td>
                <td class="p-3 font-mono text-xs text-slate-600">${escapeHtml(c.course_id)}</td>
                <td class="p-3 font-medium text-slate-900">${escapeHtml(c.course_name || c.course_id)}</td>
                <td class="p-3 font-mono text-xs">${c.credits || 0} 學分</td>
                <td class="p-3 font-mono text-xs text-indigo-700">${escapeHtml(c.semester)}</td>
                <td class="p-3 font-mono font-bold ${c.score >= 60 ? 'text-emerald-700' : 'text-rose-700'}">${c.score !== null ? c.score : '—'}</td>
                <td class="p-3">
                    ${c.is_passed
                ? '<span class="bg-emerald-100 text-emerald-800 text-xs font-semibold px-2 py-0.5 rounded border border-emerald-300">修畢通過</span>'
                : '<span class="bg-rose-100 text-rose-800 text-xs font-semibold px-2 py-0.5 rounded border border-rose-300">未達標當掉</span>'}
                </td>
            </tr>
        `).join('');
    } catch (e) {
        tbody.innerHTML = `<tr><td colspan="8" class="p-4 text-center text-rose-600">載入失敗：${escapeHtml(e.message)}</td></tr>`;
    }
}

// ==========================================
// 11. 學生出缺勤歷史紀錄 (attendance_records - 具佐證效力)
// ==========================================
async function loadAttendanceRecordsAudit() {
    const sid = document.getElementById('filterAttStudentId')?.value || '';
    const type = document.getElementById('filterAttType')?.value || '';
    const search = document.getElementById('filterAttSearch')?.value || '';
    const tbody = document.getElementById('attTableBody');
    if (!tbody) return;

    tbody.innerHTML = '<tr><td colspan="8" class="p-6 text-center text-slate-400">載入出缺勤紀錄中...</td></tr>';
    try {
        const params = new URLSearchParams();
        if (sid) params.set('student_id', sid);
        if (type) params.set('type', type);
        if (search) params.set('search', search);

        const res = await adminFetch(`/api/admin/attendance-records?${params.toString()}`);
        coreDataCache.attendance = res.data || [];

        const tc = res.type_counts || {};
        document.getElementById('attStatAbsent').textContent = tc['曠課'] || 0;
        document.getElementById('attStatTardy').textContent = tc['遲到'] || 0;
        document.getElementById('attStatSick').textContent = tc['病假'] || 0;
        document.getElementById('attStatOther').textContent = (tc['事假'] || 0) + (tc['公假'] || 0) + (tc['重大傷病假'] || 0) + (tc['產假'] || 0);

        tbody.innerHTML = coreDataCache.attendance.map(a => {
            const typeColor = a.type === '曠課' ? 'bg-rose-100 text-rose-800 border-rose-300 font-bold'
                : (a.type === '遲到' ? 'bg-amber-100 text-amber-800 border-amber-300' : 'bg-slate-100 text-slate-800 border-slate-300');
            return `
                <tr class="hover:bg-slate-50 transition border-b border-slate-100">
                    <td class="p-3 font-mono text-slate-500 text-xs">${a.id}</td>
                    <td class="p-3 font-mono font-bold text-ukn-800">${escapeHtml(a.student_id)}</td>
                    <td class="p-3 text-slate-900 font-medium">${escapeHtml(a.student_name || '')} (${escapeHtml(a.class_name || '')})</td>
                    <td class="p-3 font-mono text-xs text-slate-600">${escapeHtml(a.date)}</td>
                    <td class="p-3 font-medium text-slate-900">${escapeHtml(a.course_name)}</td>
                    <td class="p-3"><span class="px-2 py-0.5 rounded text-xs border ${typeColor}">${escapeHtml(a.type)}</span></td>
                    <td class="p-3 font-mono text-xs">${a.hours || 1} 節</td>
                    <td class="p-3 text-xs text-slate-500">${a.notified ? '✅ 已寄發預警通知' : '未通知'}</td>
                </tr>
            `;
        }).join('');
    } catch (e) {
        tbody.innerHTML = `<tr><td colspan="8" class="p-4 text-center text-rose-600">載入失敗：${escapeHtml(e.message)}</td></tr>`;
    }
}

// ==========================================
// 12. 學生獎懲與幹部履歷 (student_records - 具佐證效力)
// ==========================================
async function loadStudentRecordsAudit() {
    const sid = document.getElementById('filterRecStudentId')?.value || '';
    const kind = document.getElementById('filterRecKind')?.value || '';
    const sem = document.getElementById('filterRecSemester')?.value || '';
    const tbody = document.getElementById('recordsTableBody');
    if (!tbody) return;

    tbody.innerHTML = '<tr><td colspan="8" class="p-6 text-center text-slate-400">載入學生獎懲與幹部檔案中...</td></tr>';
    try {
        const params = new URLSearchParams();
        if (sid) params.set('student_id', sid);
        if (kind) params.set('kind', kind);
        if (sem) params.set('semester', sem);

        const res = await adminFetch(`/api/admin/student-records?${params.toString()}`);
        coreDataCache.studentRecords = res.data || [];
        const stats = res.stats || {};

        document.getElementById('statRecMerits').textContent = stats.merit_count || 0;
        document.getElementById('statRecDemerits').textContent = stats.demerit_count || 0;
        document.getElementById('statRecCadres').textContent = stats.cadre_count || 0;

        tbody.innerHTML = coreDataCache.studentRecords.map(r => {
            const kindBadge = r.kind === '獎懲'
                ? '<span class="bg-amber-100 text-amber-900 text-xs px-2 py-0.5 rounded font-semibold border border-amber-300">學生獎懲</span>'
                : '<span class="bg-indigo-100 text-indigo-900 text-xs px-2 py-0.5 rounded font-semibold border border-indigo-300">班級幹部</span>';

            const itemColor = ['嘉獎', '小功', '大功'].includes(r.item) ? 'text-emerald-700 font-bold'
                : (['申誡', '小過', '大過'].includes(r.item) ? 'text-rose-700 font-bold' : 'text-indigo-800 font-bold');

            return `
                <tr class="hover:bg-slate-50 transition border-b border-slate-100">
                    <td class="p-3 font-mono text-slate-500 text-xs">${r.record_id}</td>
                    <td class="p-3 font-mono font-bold text-ukn-800">${escapeHtml(r.student_id)}</td>
                    <td class="p-3 text-slate-900 font-medium">${escapeHtml(r.student_name || '')} (${escapeHtml(r.class_name || '')})</td>
                    <td class="p-3">${kindBadge}</td>
                    <td class="p-3 ${itemColor}">${escapeHtml(r.item)} ${r.count > 1 ? `× ${r.count}` : ''}</td>
                    <td class="p-3 text-xs text-slate-700">${escapeHtml(r.reason || '—')}</td>
                    <td class="p-3 font-mono text-xs text-indigo-700">${escapeHtml(r.semester)}</td>
                    <td class="p-3 font-mono text-xs text-slate-400">${escapeHtml(r.record_date || '—')}</td>
                </tr>
            `;
        }).join('');
    } catch (e) {
        tbody.innerHTML = `<tr><td colspan="8" class="p-4 text-center text-rose-600">載入失敗：${escapeHtml(e.message)}</td></tr>`;
    }
}

// ==========================================
// 13. 全校線上會議與歷史紀錄 (meetings)
// ==========================================
async function loadAdminMeetings() {
    const tbody = document.getElementById('adminMeetingsTableBody');
    if (!tbody) return;

    const statusFilter = document.getElementById('adminMtgStatusFilter')?.value || 'all';
    const search = document.getElementById('adminMtgSearch')?.value || '';

    tbody.innerHTML = '<tr><td colspan="7" class="p-6 text-center text-slate-400">載入全校會議歷史與審查資料中...</td></tr>';

    try {
        const queryParams = new URLSearchParams();
        if (statusFilter && statusFilter !== 'all') queryParams.append('status', statusFilter);
        if (search.trim()) queryParams.append('search', search.trim());

        const res = await fetch(`/api/admin/meetings?${queryParams.toString()}`);
        const data = await res.json().catch(() => ({}));
        if (!res.ok || data.status === 'error') {
            throw new Error(data.message || '無法取得會議資料');
        }

        const stats = data.stats || {};
        if (document.getElementById('adminMtgTotal')) document.getElementById('adminMtgTotal').textContent = stats.total_meetings ?? 0;
        if (document.getElementById('adminMtgUpcoming')) document.getElementById('adminMtgUpcoming').textContent = stats.upcoming_count ?? 0;
        if (document.getElementById('adminMtgOngoing')) document.getElementById('adminMtgOngoing').textContent = stats.ongoing_count ?? 0;
        if (document.getElementById('adminMtgPast')) document.getElementById('adminMtgPast').textContent = stats.past_count ?? 0;
        if (document.getElementById('adminMtgConflict')) document.getElementById('adminMtgConflict').textContent = stats.conflict_count ?? 0;
        if (document.getElementById('adminMtgParticipants')) document.getElementById('adminMtgParticipants').textContent = stats.total_participants ?? 0;

        const meetings = data.data || [];
        if (meetings.length === 0) {
            tbody.innerHTML = '<tr><td colspan="7" class="p-6 text-center text-slate-400">目前沒有符合條件的會議紀錄。</td></tr>';
            return;
        }

        tbody.innerHTML = meetings.map(raw => {
            // 後端欄位：id、state_label、start_time_display、end_time_display、duration_min、has_conflict、room_name
            const m = { ...raw, meeting_id: raw.id ?? raw.meeting_id, status: raw.state_label || raw.status,
                start_time: raw.start_time_display || raw.start_time, end_time: raw.end_time_display || raw.end_time,
                duration: raw.duration_min ?? raw.duration, conflict_detected: raw.has_conflict ?? raw.conflict_detected,
                room_code: raw.room_name || raw.room_code };
            const statusColors = {
                '即將開始': 'bg-emerald-100 text-emerald-800 border-emerald-300',
                '進行中': 'bg-blue-100 text-blue-800 border-blue-300',
                '已結束': 'bg-slate-100 text-slate-700 border-slate-300',
                '已取消': 'bg-rose-100 text-rose-800 border-rose-300'
            };
            const statusBadge = `<span class="px-2 py-0.5 rounded text-[11px] font-semibold border ${statusColors[m.status] || 'bg-slate-100 text-slate-700'}">${escapeHtml(m.status)}</span>`;

            let conflictBadge = '';
            if (m.conflict_detected && m.conflicts && m.conflicts.length > 0) {
                const confNames = m.conflicts.map(c => `與 ID:${c.id ?? c.meeting_id}「${escapeHtml(c.title)}」時段衝突`).join('；');
                conflictBadge = `<div class="mt-1 inline-flex items-center gap-1 bg-amber-50 text-amber-800 border border-amber-300 px-1.5 py-0.5 rounded text-[10px] font-semibold" title="${confNames}">⚠️ 時段衝突 (${m.conflicts.length}場)</div>`;
            }

            const membersList = (m.members || []).map(mem => {
                const roleBadge = mem.role ? `<span class="text-[10px] text-slate-400 font-normal">(${escapeHtml(mem.role)})</span>` : '';
                return `<span class="inline-block bg-slate-50 border border-slate-200 text-slate-700 px-1.5 py-0.5 rounded text-[11px] mr-1 mb-1">${escapeHtml(mem.display_name || mem.full_name || mem.username || '')} ${roleBadge}</span>`;
            }).join('');

            const timeStr = `${escapeHtml(m.start_time || '—')} ~ ${escapeHtml((m.end_time || '').slice(-5)) || ''}`;
            const durationBadge = m.duration ? `<span class="text-[10px] text-slate-400 font-mono">(${m.duration} 分鐘)</span>` : '';

            const cancelBtn = (m.status !== '已取消' && m.status !== '已結束')
                ? `<button onclick="adminCancelMeeting(${m.meeting_id}, '${escapeHtml(m.title)}')" class="px-2 py-1 bg-rose-50 text-rose-700 hover:bg-rose-100 border border-rose-200 rounded text-xs font-semibold transition">取消會議</button>`
                : `<span class="text-slate-400 text-xs">—</span>`;

            return `
                <tr class="hover:bg-slate-50 transition border-b border-slate-100">
                    <td class="p-3 font-mono font-bold text-slate-800">#${m.meeting_id}</td>
                    <td class="p-3">
                        <div class="font-bold text-slate-900 text-xs sm:text-sm">${escapeHtml(m.title)}</div>
                        <div class="text-[11px] text-slate-500 mt-0.5">${escapeHtml(m.description || '無詳細說明')}</div>
                        <div class="mt-1 flex items-center gap-2">
                            <span class="inline-block bg-indigo-50 text-indigo-700 border border-indigo-200 text-[10px] px-1.5 py-0.2 rounded font-medium">${escapeHtml(m.type || '視訊會議')}</span>
                            ${m.room_code ? `<span class="text-[10px] text-slate-400 font-mono">房號：${escapeHtml(m.room_code)}</span>` : ''}
                        </div>
                    </td>
                    <td class="p-3">
                        <div class="font-medium text-slate-900">${escapeHtml(m.host_name || m.host_username)}</div>
                        <div class="text-[10px] text-slate-400">${escapeHtml(m.host_role || '')} ${escapeHtml(m.host_dept ? '· ' + m.host_dept : '')}</div>
                    </td>
                    <td class="p-3">
                        <div class="font-mono text-xs text-slate-700 font-medium">${timeStr}</div>
                        <div class="mt-0.5">${durationBadge}</div>
                    </td>
                    <td class="p-3">
                        <div>${statusBadge}</div>
                        ${conflictBadge}
                    </td>
                    <td class="p-3 max-w-xs">
                        <div class="text-[11px] font-semibold text-slate-500 mb-1">出席者 (${(m.members || []).length}人)：</div>
                        <div class="flex flex-wrap">${membersList || '<span class="text-slate-300">尚未登記名冊</span>'}</div>
                    </td>
                    <td class="p-3 text-center whitespace-nowrap">
                        ${cancelBtn}
                    </td>
                </tr>
            `;
        }).join('');

    } catch (e) {
        tbody.innerHTML = `<tr><td colspan="7" class="p-4 text-center text-rose-600">載入失敗：${escapeHtml(e.message)}</td></tr>`;
    }
}

async function adminCancelMeeting(meetingId, title) {
    if (!confirm(`確定要以管理員身分強制取消會議「${title}」嗎？\n此操作將同步記錄於系統稽核日誌。`)) return;
    try {
        await adminFetch(`/api/admin/meetings/${meetingId}/cancel`, {
            method: 'POST'
        });
        showAdminToast(`已成功取消會議「${title}」`, 'success');
        loadAdminMeetings();
    } catch (e) {
        // error handled by adminFetch
    }
}

// ==========================================
// 字級縮放（與主站 index.html 共用 localStorage ukn-font-size）
// ==========================================
const ADMIN_FONT_SIZES = [['normal', '標準'], ['large', '大'], ['xlarge', '特大']];
function showFontSize() {
    const cur = document.documentElement.dataset.font || 'normal';
    const el = document.getElementById('fontSizeText');
    if (el) el.textContent = (ADMIN_FONT_SIZES.find(f => f[0] === cur) || ADMIN_FONT_SIZES[0])[1];
}
function cycleFontSize() {
    const cur = document.documentElement.dataset.font || 'normal';
    const i = ADMIN_FONT_SIZES.findIndex(f => f[0] === cur);
    const next = ADMIN_FONT_SIZES[(i + 1) % ADMIN_FONT_SIZES.length][0];
    document.documentElement.dataset.font = next;
    try { localStorage.setItem('ukn-font-size', next); } catch (e) { /* 無痕模式 */ }
    showFontSize();
}

// ==========================================
// 頂部精簡選單、常用功能置頂、全部功能與手機側邊選單（比照學生主頁 campus-shell.js）
// ==========================================
const ADMIN_MAX_PINNED = 12;
const ADMIN_FAV_EMPTY = '還沒有常用功能。到「全部功能」在想要的功能旁邊按 ☆ 就會放到這裡。';

const SYSADMIN_FEATURES = [
    // 系統治理與帳號權限（僅系統管理員，不與行政人員日常業務編修重疊）
    { key: 'users', tab: 'users', group: '系統治理', icon: '👤', name: '帳號與權限管理', desc: '建立、編輯或停用帳號、處室分派與密碼重設' },
    { key: 'departments', tab: 'departments', group: '系統治理', icon: '🏛️', name: '科系與學院主檔', desc: '維護全校學院與科系組織架構主檔' },
    { key: 'meetings', tab: 'meetings', group: '系統治理', icon: '📅', name: '全校會議中控台', desc: '檢視與管理全校線上會議與歷史紀錄' },
    { key: 'audit', tab: 'audit', group: '系統治理', icon: '🔍', name: '操作紀錄（稽核日誌）', desc: '查詢各處室與管理員完整異動稽核紀錄' },
    { key: 'selfcheck', tab: 'selfcheck', group: '系統治理', icon: '🧪', name: '系統檢測與維護', desc: '檢查資料庫連線、正規化與全站服務健康狀態' },
    { key: 'faculty', tab: 'faculty', group: '系統治理', icon: '👨‍🏫', name: '老師名錄審核與課表', desc: '核准行政人員送審之老師辦公室名錄異動' },
    { key: 'issues', tab: 'issues', group: '系統治理', icon: '📝', name: '問題反映與官網異動', desc: '監控系統問題回報與官網檔案異動' },
    // 全校唯讀稽核與統計
    { key: 'insights', tab: 'insights', group: '稽核與統計', icon: '📊', name: '校務統計與決策建議', desc: '全校申請量、審核天數、退件原因與滿意度' },
    { key: 'searchlogs', tab: 'searchlogs', group: '稽核與統計', icon: '📈', name: '全校搜尋紀錄', desc: '稽核檢視全校智慧搜尋查詢紀錄' },
    { key: 'credits', tab: 'credits', group: '稽核與統計', icon: '📚', name: '學生歷年成績查詢', desc: '唯讀查詢學生修課與歷年學分成績' },
    { key: 'attendance_audit', tab: 'attendance_audit', group: '稽核與統計', icon: '⏱️', name: '出缺勤紀錄查詢', desc: '唯讀查詢全校學生出缺勤明細' },
    { key: 'records', tab: 'records', group: '稽核與統計', icon: '🎖️', name: '獎懲與幹部查詢', desc: '唯讀查核學生獎懲與幹部經歷' }
];

const STAFF_FEATURES = [
    // ① 互動服務：審核、公告、廣播、問題反映
    { key: 'approvals', tab: 'approvals', group: '互動服務', icon: '📝', name: '審核簽核中心', desc: '蓋章、獎助學金、假單與證照審核，可和學生留言' },
    { key: 'announcements', tab: 'announcements', group: '互動服務', icon: '📰', name: '學校公告管理', desc: '新增、修改與下架最新消息與全校／班級公告' },
    { key: 'comms', tab: 'comms', group: '互動服務', icon: '💬', name: '廣播與家長留言', desc: '發布廣播、停調課與回覆家長留言' },
    { key: 'issues', tab: 'issues', group: '互動服務', icon: '📮', name: '問題反映', desc: '處理使用者回報並回覆，回覆會通知反映者' },
    { key: 'ext-workbench', href: '/admin-workbench', group: '互動服務', icon: '📋', name: '行政案件工作台 ↗', desc: '15 處室跨單位行政案件處理' },
    // ② 校務管理：統計、申辦、獎助學金、日程、學務
    { key: 'insights', tab: 'insights', group: '校務管理', icon: '📊', name: '校務統計與決策建議', desc: '申請量、審核天數、退件原因、滿意度與建議' },
    { key: 'reports', tab: 'reports', group: '校務管理', icon: '📄', name: '報表與文件庫', desc: '管理並下載各處室常用報表與文件' },
    { key: 'internship', tab: 'internship', group: '校務管理', icon: '🏢', name: '實習與專題總覽（資管科）', desc: '實習志願彙整、單位維護與專題審查進度公告' },
    { key: 'checklists', tab: 'checklists', group: '校務管理', icon: '🗂️', name: '申辦資訊管理', desc: '維護各處室申辦流程與表單' },
    { key: 'scholarships', tab: 'scholarships', group: '校務管理', icon: '💰', name: '獎助學金項目管理', desc: '新增、編輯與維護校內外獎助學金與資格條件' },
    { key: 'deadlines', tab: 'deadlines', group: '校務管理', icon: '⏳', name: '重要期限管理', desc: '管理各項申請與繳費截止日' },
    { key: 'calendar', tab: 'calendar', group: '校務管理', icon: '📅', name: '行事曆管理', desc: '同步與維護學期重要校曆' },
    { key: 'scholarwarn', tab: 'scholarwarn', group: '校務管理', icon: '⚠️', name: '學業與獎助通知', desc: '比對並推播學業預警與獎助學金' },
    { key: 'attendance', tab: 'attendance', group: '校務管理', icon: '📢', name: '缺曠通知', desc: '登記缺曠並發送預警通知' },
    { key: 'conduct', tab: 'conduct', group: '校務管理', icon: '⚖️', name: '操行／獎懲幹部', desc: '維護操行規則、獎懲與幹部' },
    // 個人學習：課程、畢業門檻、師資
    { key: 'coursemap', tab: 'coursemap', group: '個人學習', icon: '🗺️', name: '課程與擋修', desc: '維護各系課程地圖與擋修規則' },
    { key: 'gradreqs', tab: 'gradreqs', group: '個人學習', icon: '🎓', name: '畢業門檻', desc: '維護各系學分與證照畢業門檻' },
    { key: 'faculty', tab: 'faculty', group: '個人學習', icon: '👨‍🏫', name: '教師專長與辦公室', desc: '維護教師專長與辦公室名錄（送審）' },
    // 校規與搜尋
    { key: 'rules', tab: 'rules', group: '校規與搜尋', icon: '📜', name: '校規條文', desc: '維護校規與行政規章條文' },
    { key: 'categories', tab: 'categories', group: '校規與搜尋', icon: '📑', name: '規章分類', desc: '管理規章知識庫分類架構' },
    { key: 'synonyms', tab: 'synonyms', group: '校規與搜尋', icon: '🔤', name: '同義詞設定', desc: '設定學生口語搜尋對應詞庫' },
    { key: 'unmatched', tab: 'unmatched', group: '校規與搜尋', icon: '❓', name: '搜尋未命中問題', desc: '檢視學生查無結果的關鍵字' },
    { key: 'missed', tab: 'missed', group: '校規與搜尋', icon: '🎯', name: '未命中統計', desc: '分析常見未命中搜尋趨勢' },
    { key: 'feedback', tab: 'feedback', group: '校規與搜尋', icon: '💬', name: '搜尋回饋', desc: '查看使用者對搜尋結果的回饋' },
    // 總務與服務
    { key: 'campus', tab: 'campus', group: '總務與服務', icon: '🏫', name: '空間與置物櫃', desc: '維護教室借用與置物櫃管理' },
    { key: 'visitors', tab: 'visitors', group: '總務與服務', icon: '🚶', name: '訪客紀錄', desc: '檢視校外訪客登記與預約' },
    { key: 'anniversary', tab: 'anniversary', group: '總務與服務', icon: '🎊', name: '校慶跑馬燈', desc: '管理首頁跑馬燈與校慶祝福' },
    { key: 'links', tab: 'links', group: '總務與服務', icon: '🔗', name: '學生專區連結', desc: '維護常用系統與外部連結' },
    { key: 'ext-events', href: '/admin/events', group: '總務與服務', icon: '🎟️', name: '活動報名管理 ↗', desc: '管理校園活動與報名名單' }
];

const ADMIN_DEFAULT_PINNED = {
    sysadmin: ['users', 'departments', 'audit', 'selfcheck'],
    staff: ['approvals', 'announcements', 'synonyms', 'scholarships']
};

let adminPinnedKeys = [];
let adminMegaPanelOpen = false;
let currentAdminTabName = 'dashboard';

function getAdminFeatures() {
    return getAdminPageMode() === 'staff' ? STAFF_FEATURES : SYSADMIN_FEATURES;
}

function getAdminFeatureGroups() {
    const groups = [];
    getAdminFeatures().forEach(f => {
        if (!groups.includes(f.group)) groups.push(f.group);
    });
    return groups;
}

function adminFeatureByKey(key) {
    return getAdminFeatures().find(f => f.key === key) || null;
}

function adminPinStorageKey() {
    const mode = getAdminPageMode();
    const user = currentAdminUser?.username || 'default';
    return `ukn_admin_pinned_${mode}_${user}`;
}

function loadAdminPinned() {
    const mode = getAdminPageMode();
    const fallback = ADMIN_DEFAULT_PINNED[mode] || ADMIN_DEFAULT_PINNED.sysadmin;
    let loaded = null;
    try {
        const raw = localStorage.getItem(adminPinStorageKey());
        if (raw !== null) loaded = JSON.parse(raw);
    } catch (e) { /* 無痕模式 */ }
    adminPinnedKeys = Array.isArray(loaded)
        ? loaded.filter(k => adminFeatureByKey(k)).slice(0, ADMIN_MAX_PINNED)
        : fallback.filter(k => adminFeatureByKey(k));
    renderAdminServices();
    renderAdminAllServices();
    renderAdminFavorites();
    updateCurrentTabPinBtn();
}

function saveAdminPinned() {
    try {
        localStorage.setItem(adminPinStorageKey(), JSON.stringify(adminPinnedKeys));
    } catch (e) { /* 無痕模式 */ }
}

function adminFavItems() {
    return adminPinnedKeys.map(adminFeatureByKey).filter(Boolean);
}

function openAdminFeature(key) {
    const f = adminFeatureByKey(key);
    if (!f) return;
    closeAdminMegaPanel();
    toggleMobileMenu(false);
    if (f.href) {
        window.location.href = f.href;
        return;
    }
    if (f.tab) switchAdminCoreTab(f.tab);
}

function toggleAdminPin(key, event) {
    if (event) event.stopPropagation();
    if (!adminFeatureByKey(key)) return;
    if (!adminPinnedKeys.includes(key) && adminPinnedKeys.length >= ADMIN_MAX_PINNED) {
        showAdminToast(`常用功能最多 ${ADMIN_MAX_PINNED} 個，請先取消一個再加`, 'error');
        return;
    }
    adminPinnedKeys = adminPinnedKeys.includes(key)
        ? adminPinnedKeys.filter(k => k !== key)
        : [...adminPinnedKeys, key];
    saveAdminPinned();
    renderAdminServices();
    renderAdminAllServices();
    renderAdminFavorites();
    updateCurrentTabPinBtn();
}

function adminServiceTile(f) {
    const on = adminPinnedKeys.includes(f.key);
    return `
        <div class="relative">
            <button type="button" class="service-tile w-full h-full cursor-pointer" onclick="openAdminFeature('${f.key}')" title="${escapeHtml(f.desc)}">
                <span class="text-2xl">${f.icon}</span>
                <span class="leading-tight">${escapeHtml(f.name)}</span>
            </button>
            <button type="button" class="service-pin cursor-pointer ${on ? 'on' : ''}" onclick="toggleAdminPin('${f.key}', event)"
                aria-pressed="${on}" aria-label="${on ? '取消置頂' : '置頂'}：${escapeHtml(f.name)}" title="${on ? '從常用功能移除' : '加入常用功能'}">${on ? '★' : '☆'}</button>
        </div>`;
}

function renderAdminServices() {
    const pinnedBox = document.getElementById('pinnedServices');
    if (pinnedBox) {
        const pinned = adminFavItems();
        pinnedBox.innerHTML = pinned.length
            ? pinned.map(adminServiceTile).join('')
            : '<div class="col-span-full text-xs text-slate-500 py-2">還沒有置頂的功能，按「顯示全部服務」或到「全部功能」點 ☆ 就能加入。</div>';
    }
    const allWrap = document.getElementById('allServicesWrap');
    if (allWrap) {
        const groups = getAdminFeatureGroups();
        const unpinned = g => getAdminFeatures().filter(f => f.group === g && !adminPinnedKeys.includes(f.key));
        allWrap.innerHTML = groups.filter(g => unpinned(g).length).map(g => `
            <div>
                <div class="text-xs font-bold text-slate-600 mb-2">${escapeHtml(g)}</div>
                <div class="grid grid-cols-3 sm:grid-cols-4 lg:grid-cols-6 gap-2.5">${unpinned(g).map(adminServiceTile).join('')}</div>
            </div>`).join('') || '<div class="text-xs text-slate-600">全部功能都已經置頂了。</div>';
    }
}

function toggleAllServices() {
    const wrap = document.getElementById('allServicesWrap');
    const btn = document.getElementById('toggleServicesBtn');
    if (!wrap || !btn) return;
    const show = wrap.classList.contains('hidden');
    wrap.classList.toggle('hidden', !show);
    btn.textContent = show ? '收合全部服務 ▴' : '顯示全部服務 ▾';
}

const ADMIN_GROUP_DESC = {
    '系統治理': '帳號權限、組織主檔、全校會議與系統健康維護',
    '稽核與統計': '全校統計決策、搜尋紀錄與學生資料唯讀稽核',
    '互動服務': '簽核審核、公告發布、廣播留言與跨處室案件',
    '校務管理': '統計分析、申辦表單、獎助學金、校曆與預警通知',
    '個人學習': '課程地圖、擋修規則、畢業門檻與師資名錄維護',
    '校規與搜尋': '規章條文、分類架構、口語同義詞與未命中分析',
    '總務與服務': '空間教室、置物櫃、訪客預約、跑馬燈與活動管理',
};

const ADMIN_GROUP_META = {
    '系統治理': { icon: '🛡️', badge: 'bg-indigo-50 text-indigo-800 border-indigo-200', iconBox: 'bg-indigo-50 border-indigo-100 text-indigo-800' },
    '稽核與統計': { icon: '📊', badge: 'bg-violet-50 text-violet-800 border-violet-200', iconBox: 'bg-violet-50 border-violet-100 text-violet-800' },
    '互動服務': { icon: '💬', badge: 'bg-sky-50 text-sky-800 border-sky-200', iconBox: 'bg-sky-50 border-sky-100 text-sky-800' },
    '校務管理': { icon: '🗂️', badge: 'bg-amber-50 text-amber-800 border-amber-200', iconBox: 'bg-amber-50 border-amber-100 text-amber-800' },
    '個人學習': { icon: '🎓', badge: 'bg-indigo-50 text-indigo-800 border-indigo-200', iconBox: 'bg-indigo-50 border-indigo-100 text-indigo-800' },
    '校規與搜尋': { icon: '🔍', badge: 'bg-teal-50 text-teal-800 border-teal-200', iconBox: 'bg-teal-50 border-teal-100 text-teal-800' },
    '總務與服務': { icon: '🌿', badge: 'bg-emerald-50 text-emerald-800 border-emerald-200', iconBox: 'bg-emerald-50 border-emerald-100 text-emerald-800' },
};

const ADMIN_SUBGROUPS = {
    users: '帳號與組織架構', departments: '帳號與組織架構', faculty: '帳號與組織架構',
    meetings: '系統監控與維護', audit: '系統監控與維護', selfcheck: '系統監控與維護', issues: '系統監控與維護',
    insights: '統計與搜尋稽核', searchlogs: '統計與搜尋稽核',
    credits: '學生紀錄唯讀查核', attendance_audit: '學生紀錄唯讀查核', records: '學生紀錄唯讀查核',
    approvals: '簽核與案件處理', 'ext-workbench': '簽核與案件處理',
    announcements: '公告、廣播與回饋', comms: '公告、廣播與回饋',
    reports: '統計、報表與專題實習', internship: '統計、報表與專題實習',
    checklists: '申辦、獎助與重要日程', scholarships: '申辦、獎助與重要日程', deadlines: '申辦、獎助與重要日程', calendar: '申辦、獎助與重要日程',
    scholarwarn: '學務預警與獎懲', attendance: '學務預警與獎懲', conduct: '學務預警與獎懲',
    rules: '規章與同義詞庫', categories: '規章與同義詞庫', synonyms: '規章與同義詞庫',
    unmatched: '搜尋品質與回饋分析', missed: '搜尋品質與回饋分析', feedback: '搜尋品質與回饋分析',
    campus: '空間、訪客與校園活動', visitors: '空間、訪客與校園活動', 'ext-events': '空間、訪客與校園活動',
    anniversary: '首頁與常用連結', links: '首頁與常用連結',
};

const ADMIN_FEATURE_KEYWORDS = {
    users: '使用者 新增帳號 停用 角色 密碼 重設 處室',
    departments: '系所 科系 學院 組織',
    meetings: '視訊 線上會議 紀錄',
    audit: '日誌 操作紀錄 異動 稽核 log',
    selfcheck: '健康檢查 資料庫 測試 維護 正規化',
    faculty: '教師 老師 辦公室 專長 課表 審核',
    issues: '回報 錯誤 建議 客服 官網異動',
    insights: '統計 圖表 決策 審核天數 退件 滿意度',
    searchlogs: '智慧搜尋 查詢紀錄 關鍵字',
    credits: '學分 成績單 修課 歷年成績',
    attendance_audit: '曠課 請假 缺席 出勤',
    records: '記過 嘉獎 獎懲 幹部 操行',
    approvals: '請假 假單 蓋章 簽核 證照 低收 學貸 獎學金',
    announcements: '最新消息 公告 置頂 下架',
    comms: '通知 停課 調課 廣播 家長 留言',
    'ext-workbench': '跨處室 案件 工作台 申辦流程',
    reports: '下載 PDF CSV 文件 表單 檔案',
    internship: '資管科 實習 專題 志願 廠商 審查',
    checklists: '申辦 流程 表單 應備文件 步驟',
    scholarships: '獎學金 助學金 補助 資格 金額',
    deadlines: '截止日 期限 繳費 申請時間',
    calendar: '校曆 月曆 假日 放假 學期',
    scholarwarn: '學業預警 不及格 推播 通知',
    attendance: '曠課 缺席 扣考 點名 通知',
    conduct: '操行 獎懲 記過 嘉獎 幹部',
    coursemap: '選課 必修 選修 擋修 課程地圖 先修',
    gradreqs: '畢業 學分 證照 門檻',
    rules: '法規 辦法 規定 校規 學則',
    categories: '知識庫 分類 目錄',
    synonyms: '口語 俗稱 對照 關鍵字',
    unmatched: '查無結果 找不到 未命中',
    missed: '熱門未命中 趨勢 統計',
    feedback: '按讚 滿意 回饋 評價',
    campus: '借教室 空教室 租借 櫃子 置物櫃',
    visitors: '來賓 預約 校園參觀 登記',
    anniversary: '校慶 祝福 跑馬燈 首頁橫幅',
    links: '常用系統 外部網站 入口 連結',
    'ext-events': '講座 營隊 比賽 活動 報名 簽到',
};

let adminAllServicesQuery = '';
let adminAllServicesGroup = 'all';

function normalizeAdminSearchText(s) {
    return String(s || '').normalize('NFKC').toLowerCase().trim();
}

function filterAdminAllServices(val) {
    adminAllServicesQuery = String(val || '');
    const clearBtn = document.getElementById('allServicesClearBtn');
    if (clearBtn) clearBtn.classList.toggle('hidden', !adminAllServicesQuery.trim());
    renderAdminAllServices();
}

function setAdminAllServicesGroup(group) {
    adminAllServicesGroup = group || 'all';
    renderAdminAllServices();
}

function clearAdminAllServicesFilter() {
    adminAllServicesQuery = '';
    adminAllServicesGroup = 'all';
    const input = document.getElementById('allServicesSearch');
    if (input) input.value = '';
    const clearBtn = document.getElementById('allServicesClearBtn');
    if (clearBtn) clearBtn.classList.add('hidden');
    renderAdminAllServices();
}

function renderAdminAllServices() {
    const box = document.getElementById('allServicesGrid');
    if (!box) return;
    const allFeatures = getAdminFeatures();
    const groups = getAdminFeatureGroups();
    const validGroups = new Set(['all', 'favs', ...groups]);
    if (!validGroups.has(adminAllServicesGroup)) adminAllServicesGroup = 'all';

    const totalBadge = document.getElementById('allServicesTotalBadge');
    if (totalBadge) totalBadge.textContent = `共 ${allFeatures.length} 項功能`;

    const qTokens = normalizeAdminSearchText(adminAllServicesQuery).split(/\s+/).filter(Boolean);
    const matchesQuery = f => {
        if (!qTokens.length) return true;
        const sub = ADMIN_SUBGROUPS[f.key] || '';
        const kw = ADMIN_FEATURE_KEYWORDS[f.key] || '';
        const hay = normalizeAdminSearchText(`${f.name} ${f.desc || ''} ${f.group} ${sub} ${kw}`);
        return qTokens.every(tok => hay.includes(tok));
    };

    const filterBar = document.getElementById('allServicesFilterBar');
    if (filterBar) {
        const favCount = adminFavItems().length;
        const pill = (id, label, count, icon = '') => {
            const active = adminAllServicesGroup === id;
            const cls = active
                ? 'bg-ukn-800 text-white border-ukn-800 shadow-sm'
                : 'bg-white text-slate-700 border-slate-200 hover:border-ukn-300 hover:bg-ukn-50 hover:text-ukn-800';
            return `<button type="button" onclick="setAdminAllServicesGroup('${escapeHtml(id)}')" aria-pressed="${active}"
                class="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-full border text-xs font-semibold transition cursor-pointer ${cls}">
                ${icon ? `<span aria-hidden="true">${icon}</span>` : ''}
                <span>${escapeHtml(label)}</span>
                <span class="text-[11px] px-1.5 py-0.2 rounded-full ${active ? 'bg-white/20 text-white' : 'bg-slate-100 text-slate-600'}">${count}</span>
            </button>`;
        };
        filterBar.innerHTML = [
            pill('all', '全部', allFeatures.length),
            pill('favs', '常用功能', favCount, '★'),
            ...groups.map(g => pill(g, g, allFeatures.filter(f => f.group === g).length, ADMIN_GROUP_META[g]?.icon || '📁')),
        ].join('');
    }

    const pinnedBar = document.getElementById('allServicesPinnedBar');
    if (pinnedBar) {
        const favs = adminFavItems();
        const showPinnedBar = adminAllServicesGroup === 'all' && !qTokens.length;
        pinnedBar.classList.toggle('hidden', !showPinnedBar);
        if (showPinnedBar) {
            pinnedBar.innerHTML = `
                <section class="bg-white rounded-xl border border-slate-200 px-4 py-3.5 shadow-sm space-y-2.5">
                    <div class="flex flex-wrap items-center justify-between gap-2">
                        <div class="flex items-center gap-2">
                            <span class="text-accent-500 text-base leading-none" aria-hidden="true">★</span>
                            <h3 class="text-sm font-bold text-slate-900">我的常用功能</h3>
                            <span class="text-xs text-slate-500">（已釘選 ${favs.length} / ${ADMIN_MAX_PINNED}）</span>
                        </div>
                        ${favs.length ? `<span class="text-[11px] text-slate-500">點名稱直接開啟，點 ★ 可取消釘選</span>` : ''}
                    </div>
                    ${favs.length
                        ? `<div class="flex flex-wrap gap-2">${favs.map(f => `
                            <div class="inline-flex items-center rounded-lg border border-ukn-200 bg-ukn-50 hover:bg-ukn-100 transition overflow-hidden">
                                <button type="button" onclick="openAdminFeature('${f.key}')"
                                    class="inline-flex items-center gap-1.5 pl-3 pr-2 py-1.5 text-xs font-semibold text-ukn-900 hover:text-ukn-700 cursor-pointer">
                                    <span aria-hidden="true">${f.icon}</span>
                                    <span>${escapeHtml(f.name)}</span>
                                </button>
                                <button type="button" onclick="toggleAdminPin('${f.key}', event)"
                                    aria-label="從常用功能移除：${escapeHtml(f.name)}" title="從常用功能移除"
                                    class="px-2 py-1.5 text-xs text-accent-500 hover:bg-amber-100 border-l border-ukn-200 cursor-pointer">★</button>
                            </div>`).join('')}</div>`
                        : `<p class="text-xs text-slate-500">${ADMIN_FAV_EMPTY}</p>`}
                </section>`;
        }
    }

    const defaultMeta = { icon: '📁', badge: 'bg-slate-100 text-slate-800 border-slate-200', iconBox: 'bg-slate-100 border-slate-200 text-slate-800' };
    const renderCard = (f, meta) => {
        const on = adminPinnedKeys.includes(f.key);
        return `
            <div class="group relative flex items-stretch rounded-xl border ${on ? 'border-ukn-200 bg-ukn-50' : 'border-slate-200 bg-slate-50/50'} hover:bg-ukn-50 hover:border-ukn-300 p-3.5 transition">
                <button type="button" onclick="openAdminFeature('${f.key}')" class="flex items-start gap-3 text-left flex-1 min-w-0 pr-8 cursor-pointer">
                    <span class="w-10 h-10 rounded-lg border flex items-center justify-center text-xl shrink-0 ${meta.iconBox}" aria-hidden="true">${f.icon}</span>
                    <span class="min-w-0 flex-1">
                        <span class="block text-sm font-bold text-slate-900 group-hover:text-ukn-800 leading-snug">${escapeHtml(f.name)}</span>
                        ${f.desc ? `<span class="block text-xs text-slate-600 mt-1 leading-relaxed">${escapeHtml(f.desc)}</span>` : ''}
                    </span>
                </button>
                <button type="button" onclick="toggleAdminPin('${f.key}', event)" aria-pressed="${on}"
                    aria-label="${on ? '從常用功能移除' : '加入常用功能'}：${escapeHtml(f.name)}"
                    title="${on ? '從常用功能移除' : '加入常用功能'}"
                    class="absolute top-2.5 right-2.5 w-8 h-8 rounded-full flex items-center justify-center text-base leading-none transition cursor-pointer ${on ? 'text-accent-500 bg-accent-50 hover:bg-amber-100' : 'text-slate-400 hover:text-accent-500 hover:bg-slate-100'}">${on ? '★' : '☆'}</button>
            </div>`;
    };

    if (adminAllServicesGroup === 'favs') {
        const favCards = adminFavItems().filter(matchesQuery);
        box.innerHTML = favCards.length
            ? `<section class="bg-white rounded-xl border border-slate-200 p-4 sm:p-5 shadow-sm space-y-4">
                <div class="flex flex-wrap items-center justify-between gap-2 border-b border-slate-100 pb-3">
                    <div class="flex items-center gap-2.5">
                        <span class="w-9 h-9 rounded-lg border bg-amber-50 border-amber-200 text-accent-500 flex items-center justify-center text-lg" aria-hidden="true">★</span>
                        <div>
                            <h3 class="font-bold text-base text-slate-900">我的常用功能</h3>
                            <p class="text-xs text-slate-500">已釘選 ${adminFavItems().length} / ${ADMIN_MAX_PINNED} 項，會同步顯示在上方「常用功能 ▾」與首頁置頂區塊</p>
                        </div>
                    </div>
                </div>
                <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3">
                    ${favCards.map(f => renderCard(f, ADMIN_GROUP_META[f.group] || defaultMeta)).join('')}
                </div>
            </section>`
            : `<section class="bg-white rounded-xl border border-slate-200 p-8 text-center space-y-3">
                <div class="text-3xl" aria-hidden="true">☆</div>
                <p class="text-sm font-bold text-slate-800">${qTokens.length ? '常用功能中沒有符合關鍵字的項目' : '還沒有釘選任何常用功能'}</p>
                <p class="text-xs text-slate-500">${ADMIN_FAV_EMPTY}</p>
                <button type="button" onclick="clearAdminAllServicesFilter()" class="inline-flex items-center gap-1 rounded-lg bg-ukn-800 hover:bg-ukn-900 text-white text-xs font-semibold px-4 py-2 transition cursor-pointer">瀏覽全部功能</button>
            </section>`;
        return;
    }

    const sectionsHtml = groups
        .filter(g => adminAllServicesGroup === 'all' || g === adminAllServicesGroup)
        .map(g => {
            const matched = allFeatures.filter(f => f.group === g && matchesQuery(f));
            if (!matched.length) return '';
            const meta = ADMIN_GROUP_META[g] || defaultMeta;
            const subs = [...new Set(matched.map(f => ADMIN_SUBGROUPS[f.key] || g))];
            const showSubHeader = subs.length > 1;
            return `
                <section class="bg-white rounded-xl border border-slate-200 p-4 sm:p-5 shadow-sm space-y-4">
                    <div class="flex flex-wrap items-center justify-between gap-2 border-b border-slate-100 pb-3">
                        <div class="flex items-center gap-3 min-w-0">
                            <span class="w-9 h-9 rounded-lg border flex items-center justify-center text-lg shrink-0 ${meta.iconBox}" aria-hidden="true">${meta.icon}</span>
                            <div class="min-w-0">
                                <div class="flex flex-wrap items-center gap-2">
                                    <h3 class="font-bold text-base text-slate-900">${escapeHtml(g)}</h3>
                                    <span class="text-[11px] font-semibold px-2 py-0.5 rounded-full border ${meta.badge}">${matched.length} 項</span>
                                </div>
                                ${ADMIN_GROUP_DESC[g] ? `<p class="text-xs text-slate-500 mt-0.5">${escapeHtml(ADMIN_GROUP_DESC[g])}</p>` : ''}
                            </div>
                        </div>
                    </div>
                    <div class="space-y-4">
                        ${subs.map(sub => `
                            <div class="space-y-2.5">
                                ${showSubHeader ? `<h4 class="flex items-center gap-2 text-xs font-bold text-slate-700">
                                    <span class="w-1 h-3.5 rounded-full bg-ukn-600" aria-hidden="true"></span>
                                    <span>${escapeHtml(sub)}</span>
                                </h4>` : ''}
                                <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3">
                                    ${matched.filter(f => (ADMIN_SUBGROUPS[f.key] || g) === sub).map(f => renderCard(f, meta)).join('')}
                                </div>
                            </div>`).join('')}
                    </div>
                </section>`;
        })
        .filter(Boolean);

    if (!sectionsHtml.length) {
        const safeQ = escapeHtml(adminAllServicesQuery.trim());
        box.innerHTML = `
            <section class="bg-white rounded-xl border border-slate-200 p-8 text-center space-y-3">
                <div class="text-3xl" aria-hidden="true">🔍</div>
                <p class="text-sm font-bold text-slate-900">找不到符合「${safeQ}」的管理功能</p>
                <p class="text-xs text-slate-500">請換個關鍵字試試看，或清除篩選瀏覽完整目錄。</p>
                <div class="pt-1">
                    <button type="button" onclick="clearAdminAllServicesFilter()"
                        class="rounded-lg bg-ukn-800 hover:bg-ukn-900 text-white text-xs font-semibold px-4 py-2 transition cursor-pointer">清除篩選條件</button>
                </div>
            </section>`;
        return;
    }

    box.innerHTML = sectionsHtml.join('');
}

function renderAdminFavorites() {
    const box = document.getElementById('mobileFavs');
    if (box) {
        const items = adminFavItems();
        box.innerHTML = `<div class="px-2 pb-1 text-xs font-bold text-accent-500">★ 常用功能</div>` + (items.length
            ? `<div class="grid grid-cols-1 gap-0.5">${items.map(f => `<button type="button" class="mega-link text-sm cursor-pointer" data-tab="${f.tab || ''}" data-key="${f.key}" onclick="openAdminFeature('${f.key}')"><span class="flex items-center gap-2"><span>${f.icon}</span><span>${escapeHtml(f.name)}</span></span></button>`).join('')}</div>`
            : `<p class="px-2 text-xs text-slate-600">${ADMIN_FAV_EMPTY}</p>`);
        // 12/27 手機 ☰ 選單去重複：已在「★ 常用功能」的，下面分類清單不再列 (取消釘選後會回到分類裡)
        const pinned = new Set(items.map(f => f.key));
        document.querySelectorAll('#mobileMenu .mobile-group-body').forEach(body => {
            let shown = 0;
            body.querySelectorAll('[data-key]').forEach(b => { const dup = pinned.has(b.dataset.key); b.classList.toggle('hidden', dup); if (!dup) shown++; });
            body.querySelector('.mobile-group-note')?.remove();
            if (!shown) body.insertAdjacentHTML('beforeend', '<p class="mobile-group-note px-2 py-1 text-xs text-slate-500">這一類的功能都在上面「常用功能」裡</p>');
        });
    }
    if (adminMegaPanelOpen) openAdminFavPanel();
}

function openAdminFavPanel() {
    const panel = document.getElementById('megaPanel');
    if (!panel) return;
    adminMegaPanelOpen = true;
    const items = adminFavItems();
    panel.innerHTML = `
        <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-5">
            ${items.length ? `<div class="grid grid-cols-2 lg:grid-cols-4 gap-2">${items.map(f => `
                <button type="button" class="mega-link text-left cursor-pointer" data-tab="${f.tab || ''}" onclick="openAdminFeature('${f.key}')">
                    <span class="flex items-center gap-2.5 min-w-0">
                        <span class="text-2xl shrink-0">${f.icon}</span>
                        <span class="min-w-0"><span class="block font-semibold text-sm truncate">${escapeHtml(f.name)}</span><span class="block text-[11px] text-slate-500 truncate">${escapeHtml(f.desc)}</span></span>
                    </span>
                </button>`).join('')}</div>` : `<p class="text-sm text-slate-600">${ADMIN_FAV_EMPTY}</p>`}
            <div class="mt-3 text-right"><button type="button" onclick="switchAdminCoreTab('allservices')" class="text-xs text-ukn-700 hover:underline cursor-pointer">到全部功能設定 →</button></div>
        </div>`;
    panel.classList.remove('hidden');
    const btn = document.querySelector('#megaNav [data-favs]');
    if (btn) {
        btn.classList.add('open');
        btn.setAttribute('aria-expanded', 'true');
    }
}

function closeAdminMegaPanel() {
    adminMegaPanelOpen = false;
    const panel = document.getElementById('megaPanel');
    if (panel) panel.classList.add('hidden');
    const btn = document.querySelector('#megaNav [data-favs]');
    if (btn) {
        btn.classList.remove('open');
        btn.setAttribute('aria-expanded', 'false');
    }
}

function renderAdminNav() {
    const nav = document.getElementById('megaNav');
    if (nav && !nav.dataset.customNavInit) {
        nav.dataset.customNavInit = '1';
        nav.innerHTML =
            `<button type="button" class="mega-btn active cursor-pointer" id="tabBtn-dashboard" data-home data-tab="dashboard" onclick="switchAdminCoreTab('dashboard')">首頁</button>` +
            `<button type="button" class="mega-btn cursor-pointer" data-favs aria-haspopup="true" aria-expanded="false">常用功能 ▾</button>` +
            `<button type="button" class="mega-btn cursor-pointer" id="tabBtn-allservices" data-tab="allservices" onclick="switchAdminCoreTab('allservices')">全部功能</button>`;
        setupHoverMenu({
            button: nav.querySelector('[data-favs]'), panel: document.getElementById('megaPanel'),
            open: openAdminFavPanel, close: closeAdminMegaPanel, isOpen: () => adminMegaPanelOpen,
        });
    }

    const mobile = document.getElementById('mobileMenu');
    if (mobile) {
        const displayName = currentAdminUser?.full_name || (getAdminPageMode() === 'staff' ? '行政人員' : '系統管理員');
        const displayRole = currentAdminUser?.role || (getAdminPageMode() === 'staff' ? '行政人員' : '系統管理員');
        const fontLabel = document.getElementById('fontSizeText')?.textContent || '標準';
        mobile.innerHTML = `
            <div class="flex items-center justify-between gap-2 px-4 py-3 border-b border-slate-200 sticky top-0 bg-white z-10">
                <div class="min-w-0">
                    <div class="font-bold text-slate-900 truncate">${escapeHtml(displayName)}</div>
                    <div class="text-xs text-slate-600">${escapeHtml(displayRole)}</div>
                </div>
                <button type="button" onclick="toggleMobileMenu(false)" class="p-2 rounded text-slate-700 hover:bg-slate-100 cursor-pointer" aria-label="關閉選單">✕</button>
            </div>
            <div class="px-3 py-2 space-y-0.5 border-b border-slate-100">
                <button type="button" onclick="switchAdminCoreTab('dashboard')" class="flex items-center gap-3 w-full px-3 py-2 rounded text-sm text-slate-800 hover:bg-slate-100 cursor-pointer"><span>🏠</span><span>回主頁</span></button>
                <button type="button" onclick="switchAdminCoreTab('allservices')" class="flex items-center gap-3 w-full px-3 py-2 rounded text-sm text-slate-800 hover:bg-slate-100 cursor-pointer"><span>☰</span><span>全部功能</span></button>
                ${typeof startSiteTour === 'function' ? `<button type="button" onclick="toggleMobileMenu(false); startSiteTour()" class="flex items-center gap-3 w-full px-3 py-2 rounded text-sm text-slate-800 hover:bg-slate-100 cursor-pointer"><span>🧭</span><span>網站導覽</span></button>` : ''}
                <button type="button" onclick="cycleFontSize(); document.querySelectorAll('.mobile-font-size').forEach(e => e.textContent = document.getElementById('fontSizeText')?.textContent || '標準')" class="flex items-center gap-3 w-full px-3 py-2 rounded text-sm text-slate-800 hover:bg-slate-100 cursor-pointer"><span>Aa</span><span>字級：<span class="mobile-font-size">${escapeHtml(fontLabel)}</span></span></button>
                <button type="button" onclick="toggleMobileMenu(false); openAdminLoginModal()" class="flex items-center gap-3 w-full px-3 py-2 rounded text-sm text-slate-800 hover:bg-slate-100 cursor-pointer"><span>🔄</span><span>切換帳號</span></button>
            </div>
            <div id="mobileFavs" class="px-3 py-2 border-b border-slate-100"></div>
            <div class="px-4 py-2 space-y-1">
                ${getAdminFeatureGroups().map(g => `
                    <div class="border-b border-slate-100 last:border-0">
                        <button type="button" data-group="${escapeHtml(g)}" onclick="toggleMobileGroup('${escapeHtml(g)}')" aria-expanded="false"
                            class="mobile-group-toggle w-full flex items-center justify-between px-2 py-2.5 text-left cursor-pointer">
                            <span class="text-sm font-bold text-slate-900">${escapeHtml(g)}</span>
                            <span class="mobile-group-chevron text-slate-600 transition-transform">▾</span>
                        </button>
                        <div class="mobile-group-body hidden grid grid-cols-1 gap-0.5 pb-2">
                            ${getAdminFeatures().filter(f => f.group === g).map(f => `<button type="button" class="mega-link text-sm cursor-pointer" data-tab="${f.tab || ''}" data-key="${f.key}" onclick="openAdminFeature('${f.key}')"><span class="flex items-center gap-2"><span>${f.icon}</span><span>${escapeHtml(f.name)}</span></span></button>`).join('')}
                        </div>
                    </div>`).join('')}
            </div>
            <div class="px-3 py-2 border-t border-slate-200 space-y-0.5">
                <button type="button" onclick="handleAdminLogout()" class="flex items-center gap-3 w-full px-3 py-2 rounded text-sm text-rose-700 hover:bg-rose-50 cursor-pointer"><span>🚪</span><span>登出系統</span></button>
            </div>`;
        renderAdminFavorites();
    }
}

function updateCurrentTabPinBtn() {
    const btn = document.getElementById('currentTabPinBtn');
    if (!btn) return;
    const f = getAdminFeatures().find(item => item.tab === currentAdminTabName);
    if (!f) {
        btn.classList.add('hidden');
        return;
    }
    const on = adminPinnedKeys.includes(f.key);
    btn.classList.remove('hidden');
    btn.dataset.pinKey = f.key;
    btn.setAttribute('aria-pressed', on ? 'true' : 'false');
    btn.className = on
        ? 'text-xs font-semibold px-2.5 py-1 rounded border border-accent-500 bg-accent-50 text-accent-500 hover:bg-orange-100 transition cursor-pointer whitespace-nowrap'
        : 'text-xs font-semibold px-2.5 py-1 rounded border border-slate-300 text-slate-600 hover:border-accent-500 hover:text-accent-500 transition cursor-pointer whitespace-nowrap';
    btn.textContent = on ? '★ 已加入常用' : '☆ 加入常用';
}

function toggleCurrentTabPin() {
    const btn = document.getElementById('currentTabPinBtn');
    if (btn && btn.dataset.pinKey) toggleAdminPin(btn.dataset.pinKey);
}

function closeAllAdminDropdowns() {
    closeAdminMegaPanel();
    document.querySelectorAll('.nav-dropdown-group.is-open').forEach(g => {
        g.classList.remove('is-open');
        const trigger = g.querySelector('.mega-btn');
        if (trigger) {
            trigger.classList.remove('open');
            trigger.setAttribute('aria-expanded', 'false');
        }
    });
}

function toggleAdminMegaMenu(btn, event) {
    if (event) event.stopPropagation();
    const group = btn.closest('.nav-dropdown-group');
    if (!group) return;
    const wasOpen = group.classList.contains('is-open');
    closeAllAdminDropdowns();
    if (!wasOpen) {
        group.classList.add('is-open');
        btn.classList.add('open');
        btn.setAttribute('aria-expanded', 'true');
    }
}

function toggleMobileMenu(force) {
    const menu = document.getElementById('mobileMenu');
    if (!menu) return;
    const open = force !== undefined ? force : menu.classList.contains('hidden');
    menu.classList.toggle('hidden', !open);
    const backdrop = document.getElementById('mobileMenuBackdrop');
    if (backdrop) backdrop.classList.toggle('hidden', !open);
    const btn = document.getElementById('mobileMenuBtn');
    if (btn) btn.setAttribute('aria-expanded', open ? 'true' : 'false');
    document.body.style.overflow = open ? 'hidden' : '';
}

function toggleMobileGroup(groupKey) {
    document.querySelectorAll('#mobileMenu .mobile-group-toggle').forEach(btn => {
        const body = btn.nextElementSibling;
        const isThis = btn.dataset.group === groupKey;
        const willOpen = isThis && body && body.classList.contains('hidden');
        if (body) body.classList.toggle('hidden', !willOpen);
        btn.setAttribute('aria-expanded', willOpen ? 'true' : 'false');
        const chev = btn.querySelector('.mobile-group-chevron');
        if (chev) chev.style.transform = willOpen ? 'rotate(180deg)' : '';
    });
}

document.addEventListener('click', e => {
    if (!e.target.closest('.nav-dropdown-group') && !e.target.closest('#megaNav') && !e.target.closest('#megaPanel')) {
        closeAllAdminDropdowns();
    }
    const sr = document.getElementById('adminNavSearchResults');
    if (sr && !e.target.closest('#adminNavSearchWrap')) sr.classList.add('hidden');
});
document.addEventListener('keydown', e => {
    if (e.key === 'Escape') {
        closeAllAdminDropdowns();
        toggleMobileMenu(false);
        const sr = document.getElementById('adminNavSearchResults');
        if (sr) sr.classList.add('hidden');
    }
});

function toggleSidebar() {
    if (document.getElementById('mobileMenu')) {
        toggleMobileMenu();
        return;
    }
    const sidebar = document.getElementById('adminSidebar');
    const backdrop = document.getElementById('sidebarBackdrop');
    if (!sidebar) return;
    const isClosed = sidebar.classList.contains('-translate-x-full');
    if (isClosed) {
        sidebar.classList.remove('-translate-x-full');
        if (backdrop) backdrop.classList.remove('hidden');
    } else {
        sidebar.classList.add('-translate-x-full');
        if (backdrop) backdrop.classList.add('hidden');
    }
}

function filterNavItems(query) {
    const q = (query || '').trim().toLowerCase();
    const sr = document.getElementById('adminNavSearchResults');
    if (sr) {
        if (!q) {
            sr.classList.add('hidden');
            sr.innerHTML = '';
            return;
        }
        const items = getAdminFeatures().filter(f =>
            f.name.toLowerCase().includes(q) ||
            f.desc.toLowerCase().includes(q) ||
            f.group.toLowerCase().includes(q) ||
            f.key.toLowerCase().includes(q)
        );
        sr.classList.remove('hidden');
        sr.innerHTML = items.length
            ? items.map(f => `<button type="button" onclick="openAdminFeature('${f.key}'); const inp = document.getElementById('adminNavSearch'); if (inp) inp.value=''; document.getElementById('adminNavSearchResults').classList.add('hidden');" class="w-full text-left px-4 py-2.5 hover:bg-ukn-50 flex items-center justify-between gap-2 text-xs sm:text-sm transition cursor-pointer"><span class="flex items-center gap-2 min-w-0"><span>${f.icon}</span><span class="font-semibold text-slate-800 truncate">${escapeHtml(f.name)}</span><span class="hidden sm:inline text-xs text-slate-500 truncate">${escapeHtml(f.desc)}</span></span><span class="text-[11px] text-slate-400 shrink-0">${escapeHtml(f.group)}</span></button>`).join('')
            : '<div class="px-4 py-3 text-xs text-slate-500">找不到符合的功能，請換個關鍵字。</div>';
        return;
    }

    // 舊側邊欄版面相容 (admin-core.html)
    const groups = document.querySelectorAll('.nav-group');
    groups.forEach(group => {
        const buttons = group.querySelectorAll('.nav-btn');
        let visibleCount = 0;
        buttons.forEach(btn => {
            const text = (btn.textContent || '').toLowerCase();
            if (!q || text.includes(q)) {
                btn.classList.remove('hidden');
                visibleCount++;
            } else {
                btn.classList.add('hidden');
            }
        });
        if (visibleCount === 0 && q) {
            group.classList.add('hidden');
        } else {
            group.classList.remove('hidden');
        }
    });
}

function switchAdminCoreTab(tabName) {
    // 權限攔截：一般行政人員不能管理帳號或修改權限，亦不可執行系統管理員專屬功能
    if ((tabName === 'users' || tabName === 'selfcheck') && !isCurrentSysAdmin()) {
        showAdminToast('權限不足：行政人員不能管理帳號或修改權限，此功能僅限「系統管理員」操作', 'error');
        return;
    }

    currentAdminTabName = tabName;

    const allPanels = [
        'dashboard', 'allservices', 'approvals', 'announcements', 'scholarships', 'comms', 'reports',
        'users', 'departments', 'coursemap', 'gradreqs', 'categories', 'synonyms', 'rules',
        'audit', 'searchlogs', 'unmatched', 'visitors', 'credits', 'attendance_audit', 'records',
        'missed', 'checklists', 'deadlines', 'feedback', 'links', 'calendar', 'attendance', 'scholarwarn', 'campus', 'faculty', 'conduct', 'anniversary', 'selfcheck',
        'meetings', 'issues', 'insights', 'internship'
    ];

    const isMegaLayout = !!document.getElementById('megaNav');

    allPanels.forEach(p => {
        const panelEl = document.getElementById(`panel-${p}`);
        if (panelEl) panelEl.classList.add('hidden');
        const btnEl = document.getElementById(`tabBtn-${p}`);
        if (btnEl) {
            if (isMegaLayout) {
                btnEl.classList.remove('active');
            } else {
                btnEl.className = 'nav-btn w-full flex items-center justify-between px-3 py-2 text-xs font-medium rounded-lg text-slate-700 hover:bg-slate-100 hover:text-ukn-800 transition';
            }
        }
    });

    const activePanel = document.getElementById(`panel-${tabName}`);
    if (activePanel) activePanel.classList.remove('hidden');

    // 主面板白卡容器：首頁與全部功能各自有獨立白卡區塊（比照學生主頁），其餘功能面板共用 #adminPanelCard
    const panelCard = document.getElementById('adminPanelCard');
    if (panelCard) {
        const isStandalone = (tabName === 'dashboard' || tabName === 'allservices');
        panelCard.classList.toggle('hidden', isStandalone);
    }

    const subBreadcrumb = document.getElementById('adminSubBreadcrumb');
    if (subBreadcrumb) {
        subBreadcrumb.classList.toggle('hidden', tabName === 'dashboard' || tabName === 'allservices');
    }

    const activeBtn = document.getElementById(`tabBtn-${tabName}`);
    if (activeBtn) {
        if (isMegaLayout) {
            activeBtn.classList.add('active');
        } else {
            activeBtn.className = 'nav-btn w-full flex items-center justify-between px-3 py-2 text-xs font-semibold rounded-lg bg-ukn-800 text-white shadow-xs transition';
        }
    }

    if (isMegaLayout) {
        document.querySelectorAll('#megaNav .mega-btn').forEach(b => b.classList.remove('active'));
        document.querySelectorAll('#mobileMenu [data-tab]').forEach(el => el.classList.toggle('active', el.dataset.tab === tabName));
        if (tabName === 'dashboard') {
            document.querySelector('#megaNav [data-home]')?.classList.add('active');
        } else if (tabName === 'allservices') {
            document.querySelector('#megaNav [data-tab="allservices"]')?.classList.add('active');
        } else if (activeBtn && activeBtn.classList.contains('mega-btn')) {
            activeBtn.classList.add('active');
        }
        closeAllAdminDropdowns();
        toggleMobileMenu(false);
        const backHomeBtn = document.getElementById('backToDashboardBtn');
        if (backHomeBtn) backHomeBtn.classList.toggle('hidden', tabName === 'dashboard');
        window.scrollTo({ top: 0, behavior: 'smooth' });
    }
    applyRolePermissionUI();
    updateCurrentTabPinBtn();

    const breadcrumbs = {
        'dashboard': ['總覽中心', '系統數據總覽'],
        'allservices': ['功能目錄', '全部功能'],
        'approvals': ['互動服務', '審核簽核中心'],
        'announcements': ['互動服務', '學校公告管理'],
        'scholarships': ['校務管理', '獎助學金項目管理'],
        'comms': ['互動服務', '廣播、停調課與家長留言'],
        'reports': ['校務管理', '報表與文件庫'],
        'insights': ['校務管理', '校務統計與決策建議'],
        'internship': ['校務管理', '實習志願彙整（資管科）'],
        // 一、校規與搜尋
        'rules': ['校規與搜尋', '校規法規條文'],
        'categories': ['校規與搜尋', '知識庫分類'],
        'synonyms': ['校規與搜尋', '同義詞對照'],
        'unmatched': ['校規與搜尋', '搜尋未命中問題'],
        'missed': ['校規與搜尋', '未命中統計分析'],
        'feedback': ['校規與搜尋', '搜尋回饋'],
        'issues': ['互動服務', '問題反映與官網異動'],
        'searchlogs': ['校規與搜尋', '全校搜尋紀錄'],
        // 二、申辦與日程
        'checklists': ['申辦與日程', '申辦資訊與流程'],
        'calendar': ['申辦與日程', '校曆管理'],
        'deadlines': ['申辦與日程', '重要期限管理'],
        'anniversary': ['申辦與日程', '跑馬燈與校慶公告'],
        // 三、公開資訊
        'links': ['公開資訊', '學生專區連結'],
        'departments': ['公開資訊', '科系與學院'],
        'coursemap': ['公開資訊', '全校課程與擋修'],
        'gradreqs': ['公開資訊', '各系畢業門檻'],
        'faculty': ['公開資訊', '教師專長、辦公室與授課課表'],
        'campus': ['公開資訊', '校園地圖、空間與置物櫃'],
        'visitors': ['公開資訊', '校外訪客登記'],
        'conduct': ['公開資訊', '操行規則、獎懲與幹部'],
        'credits': ['公開資訊', '學生歷年成績'],
        'attendance_audit': ['公開資訊', '出缺勤紀錄查詢'],
        'attendance': ['公開資訊', '缺曠登記與通知'],
        'records': ['公開資訊', '學生獎懲與幹部'],
        'scholarwarn': ['公開資訊', '學業、獎助與重補修推播'],
        // 四、系統管理
        'users': ['系統管理', '帳號與權限管理'],
        'audit': ['系統管理', '修改紀錄'],
        'selfcheck': ['系統管理', '系統檢測'],
        // 五、會議中控
        'meetings': ['校園與行政', '全校線上會議歷史紀錄']
    };
    if (breadcrumbs[tabName]) {
        const catEl = document.getElementById('breadcrumbCategory');
        const pageEl = document.getElementById('breadcrumbPage');
        if (catEl) catEl.textContent = breadcrumbs[tabName][0];
        if (pageEl) pageEl.textContent = breadcrumbs[tabName][1];
    }

    // 行動裝置點選後自動收合選單
    if (window.innerWidth < 1024) {
        const sb = document.getElementById('adminSidebar');
        const bd = document.getElementById('sidebarBackdrop');
        if (sb && !sb.classList.contains('-translate-x-full')) {
            sb.classList.add('-translate-x-full');
            if (bd) bd.classList.add('hidden');
        }
    }

    // 依所切換之分頁即時載入最新資料
    if (tabName === 'dashboard') {
        refreshDbStatus();
        if (getAdminPageMode() === 'staff' && typeof refreshStaffPendingSummary === 'function') refreshStaffPendingSummary();
        if (getAdminPageMode() === 'sysadmin') loadSysAdminTeacherReviews();
    }
    else if (tabName === 'approvals') { if (typeof loadStaffApprovals === 'function') loadStaffApprovals(); }
    else if (tabName === 'announcements') { if (typeof loadStaffAnnouncements === 'function') loadStaffAnnouncements(); }
    else if (tabName === 'scholarships') { if (typeof loadStaffScholarshipsCatalog === 'function') loadStaffScholarshipsCatalog(); }
    else if (tabName === 'comms') { if (typeof loadStaffComms === 'function') loadStaffComms(); }
    else if (tabName === 'insights') { const box = document.getElementById('adminInsightsBody'); if (box && window.Insights) Insights.mount(box); }
    else if (tabName === 'internship') { if (window.InternshipAdmin) InternshipAdmin.load(); }
    else if (tabName === 'reports') { if (typeof loadStaffReports === 'function') loadStaffReports(); }
    else if (tabName === 'users') { loadUsers(); if (typeof loadForgotPasswordRequests === 'function') loadForgotPasswordRequests(); }
    else if (tabName === 'departments') loadDepartments();
    else if (tabName === 'coursemap') loadCourseMap();
    else if (tabName === 'gradreqs') loadGraduationRequirements();
    else if (tabName === 'categories') loadKnowledgeCategories();
    else if (tabName === 'synonyms') loadAdminSynonyms();
    else if (tabName === 'audit') loadAuditLogs();
    else if (tabName === 'searchlogs') loadSearchLogs();
    else if (tabName === 'unmatched') { if (typeof loadUnmatchedQueries === 'function') loadUnmatchedQueries(); }
    else if (tabName === 'visitors') { if (typeof loadVisitorLogs === 'function') loadVisitorLogs(); }
    else if (tabName === 'credits') loadStudentCredits();
    else if (tabName === 'attendance_audit') loadAttendanceRecordsAudit();
    else if (tabName === 'records') loadStudentRecordsAudit();
    else if (tabName === 'rules') { if (typeof loadRules === 'function') loadRules(); }
    else if (tabName === 'anniversary') { if (typeof loadAnniversary === 'function') loadAnniversary(); }
    else if (tabName === 'faculty') {
        if (typeof loadFacultyAdmin === 'function') loadFacultyAdmin();
        if (typeof loadTeacherDirectoryStaff === 'function') loadTeacherDirectoryStaff();
        if (typeof loadAdminTeacherDir === 'function') loadAdminTeacherDir();
        if (typeof loadAdminSchedules === 'function') loadAdminSchedules();
    }
    else if (tabName === 'conduct') {
        if (typeof loadConductRules === 'function') loadConductRules();
        if (typeof loadConductRecordsStaff === 'function') loadConductRecordsStaff();
    }
    else if (tabName === 'campus') {
        if (typeof loadCampusAdmin === 'function') loadCampusAdmin();
        if (typeof loadAdminCampusMap === 'function') loadAdminCampusMap();
    }
    else if (tabName === 'checklists') { if (typeof loadChecklists === 'function') loadChecklists(); }
    else if (tabName === 'deadlines') { if (typeof loadDeadlines === 'function') loadDeadlines(); }
    else if (tabName === 'links') { if (typeof loadLinks === 'function') loadLinks(); }
    else if (tabName === 'calendar') {
        if (typeof loadCalendarEvents === 'function') loadCalendarEvents();
        if (typeof loadSchoolCalendarInfo === 'function') loadSchoolCalendarInfo();
    }
    else if (tabName === 'feedback') { if (typeof loadFeedbackStats === 'function') loadFeedbackStats(); }
    else if (tabName === 'issues') {
        if (typeof loadAdminIssueReports === 'function') loadAdminIssueReports();
        if (typeof loadSourceWatch === 'function') loadSourceWatch();
    }
    else if (tabName === 'meetings') { loadAdminMeetings(); }
}

function applyStaffHashNavigation() {
    if (getAdminPageMode() !== 'staff') return;
    const raw = (window.location.hash || '').replace(/^#/, '').trim();
    if (!raw) return;
    const [tab, sub] = raw.split(':');
    if (tab === 'approvals' && typeof openStaffApprovals === 'function') {
        openStaffApprovals(sub || 'all');
    } else if (document.getElementById(`panel-${tab}`)) {
        switchAdminCoreTab(tab);
    }
}

async function loadSysAdminTeacherReviews() {
    const box = document.getElementById('adminPendingTeachersList');
    const badge = document.getElementById('adminPendingTeachersCount');
    if (!box) return;
    try {
        const res = await fetch('/api/admin/teachers');
        const data = await res.json().catch(() => ({}));
        if (!res.ok || data.status !== 'success') return;
        const pending = (data.data || []).filter(t => t.status === '待審核' && t.pending_action);
        if (badge) {
            badge.textContent = String(pending.length);
            badge.classList.toggle('bg-rose-600', pending.length > 0);
            badge.classList.toggle('text-white', pending.length > 0);
            badge.classList.toggle('bg-slate-200', pending.length === 0);
            badge.classList.toggle('text-slate-600', pending.length === 0);
        }
        if (!pending.length) {
            box.innerHTML = '<div class="text-xs text-slate-500">目前沒有行政人員送審的老師辦公室異動申請。</div>';
            return;
        }
        box.innerHTML = pending.map(t => {
            const nextData = t.pending_action === '修改' && t.pending_data ? t.pending_data : t;
            const detail = `${nextData.dept || nextData.unit || ''} · ${nextData.building || ''} ${nextData.office || ''} ${nextData.ext ? '分機 ' + nextData.ext : ''}`.trim();
            return `
                <div class="flex flex-wrap items-center justify-between gap-2 border border-amber-200 bg-amber-50/40 rounded-lg px-3 py-2.5 text-xs">
                    <div class="space-y-0.5">
                        <div class="flex items-center gap-2">
                            <span class="px-1.5 py-0.5 rounded bg-amber-100 text-amber-900 font-bold">${escapeHtml(t.pending_action)}</span>
                            <strong class="text-slate-900 text-sm">${escapeHtml(nextData.name || t.name)}</strong>
                            <span class="text-slate-500">${escapeHtml(nextData.title || t.title || '')}</span>
                        </div>
                        <div class="text-slate-600">${escapeHtml(detail)} · 送審人：${escapeHtml(t.submitted_by || '行政人員')}</div>
                    </div>
                    <div class="flex items-center gap-2">
                        <button type="button" onclick="reviewSysAdminTeacher(${t.id}, '核准')" class="bg-emerald-700 hover:bg-emerald-800 text-white px-3 py-1.5 rounded font-bold transition">✅ 核准上架</button>
                        <button type="button" onclick="reviewSysAdminTeacher(${t.id}, '退回')" class="border border-rose-300 text-rose-700 hover:bg-rose-50 px-3 py-1.5 rounded font-semibold transition">✕ 退回</button>
                    </div>
                </div>`;
        }).join('');
    } catch (e) {
        box.innerHTML = `<div class="text-xs text-rose-600">載入失敗：${escapeHtml(e.message)}</div>`;
    }
}

async function reviewSysAdminTeacher(teacherId, decision) {
    let note = '';
    if (decision === '退回') {
        const input = prompt('請填寫退回原因（將回饋給送審的行政人員）：');
        if (input === null) return;
        note = input.trim();
        if (!note) { showAdminToast('退回請填寫原因', 'error'); return; }
    }
    try {
        const res = await adminFetch(`/api/admin/teachers/${teacherId}/review`, {
            method: 'POST',
            body: JSON.stringify({ decision, note })
        });
        showAdminToast(res.message || `已${decision}`);
        await loadSysAdminTeacherReviews();
    } catch (e) {
        // adminFetch already displays toast
    }
}

async function loadPageInitialData() {
    const mode = getAdminPageMode();
    await refreshDbStatus();
    if (mode === 'staff') {
        // 行政人員校務管理後台：僅載入各處室行政業務資料，不呼叫系統管理員專屬 API
        await loadDepartments();
        loadCourseMap();
        loadGraduationRequirements();
        loadKnowledgeCategories();
        loadAdminSynonyms();
        if (typeof loadAllData === 'function') {
            loadAllData();
        }
        if (typeof refreshStaffPendingSummary === 'function') {
            refreshStaffPendingSummary();
        }
        applyStaffHashNavigation();
    } else if (mode === 'sysadmin') {
        // 系統管理員後台：專注於帳號治理、科系主檔、稽核日誌、全校會議紀錄與老師辦公室異動審核
        loadUsers();
        loadDepartments();
        loadAuditLogs();
        loadAdminMeetings();
        loadSysAdminTeacherReviews();
        loadMaintenanceMode();
    } else {
        // 既有 admin-core.html 相容模式
        if (isCurrentSysAdmin()) {
            loadUsers();
            loadMaintenanceMode();
        }
        loadDepartments();
        loadCourseMap();
        loadGraduationRequirements();
        loadKnowledgeCategories();
        loadAdminSynonyms();
        loadAuditLogs();
    }
}

window.addEventListener('hashchange', applyStaffHashNavigation);

// 啟動時自動載入核心資料與狀態
async function loadAllCoreAdminData() {
    const mode = getAdminPageMode();
    const allowedRoles = mode === 'staff'
        ? [...SYS_ADMIN_ROLES_JS, ...STAFF_ADMIN_ROLES_JS]
        : (mode === 'sysadmin' ? SYS_ADMIN_ROLES_JS : [...SYS_ADMIN_ROLES_JS, '行政人員', '內容管理人員']);
    try {
        const meRes = await fetch('/api/auth/me');
        const meData = await meRes.json().catch(() => ({}));
        const role = meData.user?.role;
        const isDormStaff = isDormOnlyUser(meData.user);
        // 宿舍行政人員獨立辦理住宿審核，不得進入一般行政人員後台或系統管理員後台
        if ((meData.is_authenticated || meData.authenticated) && isDormStaff) {
            currentAdminUser = null;
            applyRolePermissionUI();
            showAdminToast('宿舍行政人員僅限於宿舍專區辦理住宿審核，正為您返回首頁…', 'error');
            setTimeout(() => { window.location.replace('/'); }, 900);
            return;
        }
        // 行政人員誤進系統管理員後台 (/admin) 時，友善導流至行政人員後台 (/staff-admin)
        if ((meData.is_authenticated || meData.authenticated) && mode === 'sysadmin' && STAFF_ADMIN_ROLES_JS.includes(role)) {
            window.location.replace('/staff-admin');
            return;
        }
        if (!(meData.is_authenticated || meData.authenticated) || !allowedRoles.includes(role)) {
            currentAdminUser = null;
            applyRolePermissionUI();
            openAdminLoginModal();
            return;
        } else {
            currentAdminUser = meData.user;
            applyRolePermissionUI();
            renderAdminNav();
            loadAdminPinned();
        }
    } catch (e) {
        currentAdminUser = null;
        applyRolePermissionUI();
        showAdminToast('無法確認登入狀態，請重新整理後登入', 'error');
        return;
    }
    await loadPageInitialData();
    // 第一次登入後台：短導覽 (tour.js，只有行政人員後台載入)；網址直接指定分頁時不打斷
    if (typeof maybeStartSiteTour === 'function' && (!location.hash || location.hash === '#dashboard')) maybeStartSiteTour();
}

document.addEventListener('DOMContentLoaded', () => {
    showFontSize();
    renderAdminNav();
    loadAdminPinned();
    loadAllCoreAdminData();
    document.addEventListener('keydown', (e) => {
        if (e.key === 'Escape') {
            [
                'userModal', 'deptModal', 'courseModal', 'gradReqModal',
                'categoryModal', 'synonymModal', 'auditDiffModal', 'adminLoginModal',
                'ruleModal', 'checklistModal', 'deadlineModal', 'linkModal',
                'calendarModal', 'facultyModal', 'annivModal', 'convertSynonymModal'
            ].forEach(id => {
                const el = document.getElementById(id);
                if (el && !el.classList.contains('hidden')) {
                    el.classList.add('hidden');
                }
            });
        }
    });
});

// 重補修推薦推播：dry_run=true 只列出會通知誰；寄送前再確認一次
async function sendRetakeNotifications(dryRun) {
    if (!dryRun && !confirm('確定寄送重補修推薦通知？已通知過的同一科同一狀態不會重複寄。')) return;
    const box = document.getElementById('retakeNotifyResult');
    const btns = ['btnRetakePreview', 'btnRetakeSend'].map(id => document.getElementById(id));
    btns.forEach(b => { b.disabled = true; });
    box.textContent = '比對中…';
    box.classList.remove('hidden');
    try {
        const res = await fetch('/api/admin/notify/retake', {
            method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ dry_run: dryRun })
        });
        const data = await res.json();
        let text = data.message || '';
        const label = { prereq_blocked: '擋修', available: '有班可選', all_conflict: '全部衝堂', not_offered: '未開課' };
        (data.students || []).forEach(s => {
            text += `
・${s.student_id} ${s.full_name || ''}（${s.class_name || ''}）：`
                + s.items.map(i => `${i.course_name}[${label[i.status] || i.status}]${i.is_new ? '' : '(已通知過)'}`).join('、');
        });
        (data.failed || []).forEach(f => {
            text += `
寄送失敗 ${f.student_id}：${f.error}`;
        });
        box.textContent = text;
    } catch (e) {
        console.error(e);
        box.textContent = '連線失敗，請稍後再試。';
    } finally {
        btns.forEach(b => { b.disabled = false; });
    }
}

// =========================================================================
// 動態維護：老師辦公室名錄 (teacher_directory)、授課班級與教室課表 (class_schedule)、校園地圖配置
// =========================================================================

const ADMIN_WD_LABEL = { 1: '週一', 2: '週二', 3: '週三', 4: '週四', 5: '週五', 6: '週六', 7: '週日' };
const ADMIN_WD_PARSE = { '一': 1, '二': 2, '三': 3, '四': 4, '五': 5, '六': 6, '日': 7, '天': 7, '1': 1, '2': 2, '3': 3, '4': 4, '5': 5, '6': 6, '7': 7 };

let _adminTeacherDirCache = [];
let _adminTeacherDirBuildings = [];
let _adminSchedulesCache = [];
let _adminCampusMapCache = {
    buildings: [],
    rooms: [],
    offices: [],
    spaces: [],
    gate: { name: '校門口', x: 50, y: 61 },
    teachers: [],
    unlisted_teachers: []
};
let _adminMapHighlight = null;
let _adminMapFloor = null;
let _adminMapSearchTerm = '';

function formatOfficeHoursInput(list) {
    return (list || []).map(o => `${ADMIN_WD_LABEL[o.weekday] || ('週' + o.weekday)} ${o.start}-${o.end}`).join(', ');
}

function parseOfficeHoursInput(text) {
    const raw = String(text || '').trim();
    if (!raw) return { hours: [], error: null };
    const out = [];
    for (const part of raw.split(/[,，、;；\n]+/)) {
        const seg = part.trim();
        if (!seg) continue;
        const m = seg.match(/(?:週|周|星期)?([一二三四五六日天1-7])\s*(\d{1,2}:\d{2})\s*[-–~至]\s*(\d{1,2}:\d{2})/);
        if (!m) return { hours: [], error: `可找時間格式錯誤：「${seg}」（範例：週二 13:20-15:10, 週三 10:30-12:20）` };
        const wd = ADMIN_WD_PARSE[m[1]];
        const pad = t => t.length === 4 ? ('0' + t) : t;
        const start = pad(m[2]);
        const end = pad(m[3]);
        if (start >= end) return { hours: [], error: `結束時間必須晚於開始時間：「${seg}」` };
        out.push({ weekday: wd, start, end });
    }
    return { hours: out, error: null };
}

// ---------- A. 系統管理員：老師辦公室與地圖名錄 (即時生效) ----------

async function loadAdminTeacherDir() {
    const tbody = document.getElementById('adminTeacherDirTableBody');
    if (!tbody) return;
    tbody.innerHTML = '<tr><td colspan="6" class="p-4 text-center text-slate-400">載入老師辦公室名錄中...</td></tr>';
    try {
        const res = await adminFetch('/api/admin/teachers');
        _adminTeacherDirCache = res.data || [];
        _adminTeacherDirBuildings = res.buildings || [];
        const sel = document.getElementById('atdBuilding');
        if (sel) {
            const prev = sel.value;
            sel.innerHTML = '<option value="">請選擇大樓</option>' + _adminTeacherDirBuildings.map(b =>
                `<option value="${escapeHtml(b.code)}">${escapeHtml(b.code)} · ${escapeHtml(b.name)}</option>`
            ).join('');
            if (prev) sel.value = prev;
        }
        const fbSel = document.getElementById('atdFilterBuilding');
        if (fbSel) {
            const prev = fbSel.value;
            fbSel.innerHTML = '<option value="">全部大樓</option>' + _adminTeacherDirBuildings.map(b =>
                `<option value="${escapeHtml(b.code)}">${escapeHtml(b.code)} · ${escapeHtml(b.name)}</option>`
            ).join('');
            if (prev) fbSel.value = prev;
        }
        const fdSel = document.getElementById('atdFilterDept');
        if (fdSel) {
            const prev = fdSel.value;
            const depts = [...new Set(_adminTeacherDirCache.map(t => (t.dept || t.unit || '').trim()).filter(Boolean))].sort();
            fdSel.innerHTML = '<option value="">全部科系／單位</option>' + depts.map(d =>
                `<option value="${escapeHtml(d)}">${escapeHtml(d)}</option>`
            ).join('');
            if (prev) fdSel.value = prev;
        }
        renderAdminTeacherDir();
    } catch (e) {
        tbody.innerHTML = `<tr><td colspan="6" class="p-4 text-center text-rose-600">載入失敗：${escapeHtml(e.message)}</td></tr>`;
    }
}

function renderAdminTeacherDir() {
    const tbody = document.getElementById('adminTeacherDirTableBody');
    if (!tbody) return;
    const fb = (document.getElementById('atdFilterBuilding')?.value || '').trim();
    const fd = (document.getElementById('atdFilterDept')?.value || '').trim();
    const kw = (document.getElementById('atdSearch')?.value || '').trim().toLowerCase();
    const list = _adminTeacherDirCache.filter(t => {
        if (fb && (t.building || '') !== fb) return false;
        if (fd && (t.dept || t.unit || '').trim() !== fd) return false;
        if (!kw) return true;
        const hay = `${t.name || ''} ${t.title || ''} ${t.dept || ''} ${t.unit || ''} ${t.building || ''} ${t.office || ''} ${t.ext || ''} ${t.email || ''}`.toLowerCase();
        return hay.includes(kw);
    });
    const badgeMap = {
        '已核准': 'bg-emerald-100 text-emerald-800',
        '待審核': 'bg-amber-100 text-amber-800',
        '退回': 'bg-rose-100 text-rose-800'
    };
    tbody.innerHTML = list.length ? list.map(t => `
        <tr class="hover:bg-slate-50 transition">
            <td class="p-2.5">
                <div class="font-bold text-slate-900">${escapeHtml(t.name)}</div>
                <div class="text-[11px] text-slate-500">${escapeHtml(t.title || '—')}</div>
            </td>
            <td class="p-2.5 text-xs text-slate-700">
                <div>${escapeHtml(t.dept || '—')}</div>
                ${t.unit && t.unit !== t.dept ? `<div class="text-[11px] text-slate-400">${escapeHtml(t.unit)}</div>` : ''}
            </td>
            <td class="p-2.5 text-xs">
                <span class="font-mono font-semibold text-ukn-800">${escapeHtml(t.building || '—')}</span>
                <span>${escapeHtml(t.office || '未填')}</span>
                ${t.floor ? `<span class="text-slate-400">(${t.floor}F)</span>` : ''}
            </td>
            <td class="p-2.5 text-xs text-slate-600">
                <div>${escapeHtml(t.ext || '—')}</div>
                ${t.email ? `<div class="text-[11px] text-slate-400">${escapeHtml(t.email)}</div>` : ''}
                ${(t.office_hours && t.office_hours.length) ? `<div class="text-[11px] text-emerald-700 mt-0.5">🕒 ${escapeHtml(formatOfficeHoursInput(t.office_hours))}</div>` : ''}
            </td>
            <td class="p-2.5 text-xs">
                <span class="px-2 py-0.5 rounded font-bold ${badgeMap[t.status] || 'bg-slate-100 text-slate-700'}">${escapeHtml(t.status || '已核准')}${t.pending_action ? `（${escapeHtml(t.pending_action)}）` : ''}</span>
            </td>
            <td class="p-2.5 text-center space-x-1.5 whitespace-nowrap">
                ${t.status === '待審核' && t.pending_action ? `<button type="button" onclick="reviewAdminTeacherDir(${t.id}, '核准')" class="bg-emerald-700 hover:bg-emerald-800 text-white px-2 py-0.5 rounded text-[11px] font-bold">核准</button>` : ''}
                <button type="button" onclick="editAdminTeacherDir(${t.id})" class="text-ukn-700 hover:underline text-xs font-semibold">編輯</button>
                <button type="button" onclick="deleteAdminTeacherDir(${t.id})" class="text-rose-600 hover:underline text-xs font-semibold">刪除</button>
            </td>
        </tr>`).join('') : '<tr><td colspan="6" class="p-4 text-center text-slate-400">查無符合條件的老師辦公室資料</td></tr>';
}

function resetAdminTeacherDirForm() {
    document.getElementById('adminTeacherDirForm')?.reset();
    const idEl = document.getElementById('atdId');
    if (idEl) idEl.value = '';
    const titleEl = document.getElementById('atdFormTitle');
    if (titleEl) titleEl.textContent = '新增老師辦公室與地圖資料（管理員儲存立即同步至前台）';
}

function editAdminTeacherDir(id) {
    const t = _adminTeacherDirCache.find(x => x.id === id);
    if (!t) return;
    document.getElementById('atdId').value = t.id;
    document.getElementById('atdName').value = t.name || '';
    document.getElementById('atdTitle').value = t.title || '';
    document.getElementById('atdDept').value = t.dept || '';
    document.getElementById('atdUnit').value = t.unit || '';
    document.getElementById('atdBuilding').value = t.building || '';
    document.getElementById('atdOffice').value = t.office || '';
    document.getElementById('atdFloor').value = t.floor != null ? t.floor : '';
    document.getElementById('atdExt').value = t.ext || '';
    document.getElementById('atdEmail').value = t.email || '';
    document.getElementById('atdOfficeHours').value = formatOfficeHoursInput(t.office_hours);
    const titleEl = document.getElementById('atdFormTitle');
    if (titleEl) titleEl.textContent = `編輯「${t.name}」老師辦公室資料（儲存後立即生效）`;
    document.getElementById('adminTeacherDirForm')?.scrollIntoView({ behavior: 'smooth', block: 'center' });
}

async function saveAdminTeacherDir(e) {
    e.preventDefault();
    const id = document.getElementById('atdId')?.value;
    const ohParsed = parseOfficeHoursInput(document.getElementById('atdOfficeHours')?.value || '');
    if (ohParsed.error) {
        showAdminToast(ohParsed.error, 'error');
        return;
    }
    const floorRaw = (document.getElementById('atdFloor')?.value || '').trim();
    const payload = {
        name: (document.getElementById('atdName')?.value || '').trim(),
        title: (document.getElementById('atdTitle')?.value || '').trim(),
        dept: (document.getElementById('atdDept')?.value || '').trim(),
        unit: (document.getElementById('atdUnit')?.value || '').trim(),
        building: document.getElementById('atdBuilding')?.value || '',
        office: (document.getElementById('atdOffice')?.value || '').trim(),
        floor: floorRaw === '' ? null : Number(floorRaw),
        ext: (document.getElementById('atdExt')?.value || '').trim(),
        email: (document.getElementById('atdEmail')?.value || '').trim(),
        office_hours: ohParsed.hours
    };
    try {
        const res = await adminFetch(id ? `/api/admin/teachers/${id}` : '/api/admin/teachers', {
            method: id ? 'PUT' : 'POST',
            body: JSON.stringify(payload)
        });
        showAdminToast(res.message || '老師辦公室資料已更新', 'success');
        resetAdminTeacherDirForm();
        await loadAdminTeacherDir();
        loadSysAdminTeacherReviews();
        if (document.getElementById('adminMapPane-visual')) loadAdminCampusMap();
    } catch (err) { }
}

async function deleteAdminTeacherDir(id) {
    const t = _adminTeacherDirCache.find(x => x.id === id);
    if (!confirm(`確定要刪除「${t?.name || id}」的老師辦公室名錄資料嗎？`)) return;
    try {
        const res = await adminFetch(`/api/admin/teachers/${id}`, { method: 'DELETE' });
        showAdminToast(res.message || '已刪除', 'success');
        await loadAdminTeacherDir();
        loadSysAdminTeacherReviews();
        if (document.getElementById('adminMapPane-visual')) loadAdminCampusMap();
    } catch (err) { }
}

async function reviewAdminTeacherDir(id, decision) {
    await reviewSysAdminTeacher(id, decision);
    await loadAdminTeacherDir();
    if (document.getElementById('adminMapPane-visual')) loadAdminCampusMap();
}

// ---------- B. 老師授課班級與教室課表管理 (class_schedule，管理員與行政共用) ----------

async function loadAdminSchedules() {
    const tbody = document.getElementById('adminScheduleTableBody');
    if (!tbody) return;
    tbody.innerHTML = '<tr><td colspan="6" class="p-4 text-center text-slate-400">載入老師授課班級與教室課表中...</td></tr>';
    try {
        const res = await adminFetch('/api/admin/schedules');
        _adminSchedulesCache = res.data || [];

        const tFilter = document.getElementById('schedFilterTeacher');
        const cFilter = document.getElementById('schedFilterClass');
        if (tFilter) {
            const prev = tFilter.value;
            tFilter.innerHTML = '<option value="">全部老師</option>' + (res.teachers || []).map(t => `<option value="${escapeHtml(t)}">${escapeHtml(t)}</option>`).join('');
            if (prev) tFilter.value = prev;
        }
        if (cFilter) {
            const prev = cFilter.value;
            cFilter.innerHTML = '<option value="">全部班級</option>' + (res.classes || []).map(c => `<option value="${escapeHtml(c)}">${escapeHtml(c)}</option>`).join('');
            if (prev) cFilter.value = prev;
        }
        const tDl = document.getElementById('schedTeacherList');
        if (tDl) tDl.innerHTML = (res.teachers || []).map(t => `<option value="${escapeHtml(t)}">`).join('');
        const cDl = document.getElementById('schedClassList');
        if (cDl) cDl.innerHTML = (res.classes || []).map(c => `<option value="${escapeHtml(c)}">`).join('');
        const rDl = document.getElementById('schedRoomList');
        if (rDl) rDl.innerHTML = (res.rooms || []).map(r => `<option value="${escapeHtml(r.room_id)}">${escapeHtml(r.name)}</option>`).join('');

        renderAdminSchedules();
    } catch (e) {
        tbody.innerHTML = `<tr><td colspan="6" class="p-4 text-center text-rose-600">載入失敗：${escapeHtml(e.message)}</td></tr>`;
    }
}

function renderAdminSchedules() {
    const tbody = document.getElementById('adminScheduleTableBody');
    if (!tbody) return;
    const tf = document.getElementById('schedFilterTeacher')?.value || '';
    const cf = document.getElementById('schedFilterClass')?.value || '';
    const kw = (document.getElementById('schedFilterSearch')?.value || '').trim().toLowerCase();
    const list = _adminSchedulesCache.filter(s => {
        if (tf && s.teacher !== tf) return false;
        if (cf && s.class_name !== cf) return false;
        if (kw) {
            const hay = `${s.teacher || ''} ${s.class_name || ''} ${s.course_name || ''} ${s.classroom || ''}`.toLowerCase();
            if (!hay.includes(kw)) return false;
        }
        return true;
    });
    const countEl = document.getElementById('schedTotalBadge');
    if (countEl) countEl.textContent = String(list.length);
    tbody.innerHTML = list.length ? list.map(s => `
        <tr class="hover:bg-slate-50 transition">
            <td class="p-2.5 font-bold text-slate-900">${escapeHtml(s.teacher || '—')}</td>
            <td class="p-2.5"><span class="px-2 py-0.5 rounded bg-ukn-50 text-ukn-800 border border-ukn-100 text-xs font-semibold">${escapeHtml(s.class_name || '重補修')}</span></td>
            <td class="p-2.5 font-medium text-slate-800">${escapeHtml(s.course_name || '')}</td>
            <td class="p-2.5 font-mono text-xs font-bold text-emerald-800">${escapeHtml(s.classroom || '—')}</td>
            <td class="p-2.5 text-xs text-slate-600 whitespace-nowrap">${ADMIN_WD_LABEL[s.weekday] || ('週' + s.weekday)} 第 ${s.period_start}${s.period_end > s.period_start ? `～${s.period_end}` : ''} 節</td>
            <td class="p-2.5 text-center space-x-2 whitespace-nowrap">
                <button type="button" onclick="editAdminSchedule(${s.id})" class="text-ukn-700 hover:underline text-xs font-semibold">改班級／教室</button>
                <button type="button" onclick="deleteAdminSchedule(${s.id})" class="text-rose-600 hover:underline text-xs font-semibold">刪除</button>
            </td>
        </tr>`).join('') : '<tr><td colspan="6" class="p-4 text-center text-slate-400">查無符合條件的課表排課紀錄</td></tr>';
}

function resetAdminScheduleForm() {
    document.getElementById('adminScheduleForm')?.reset();
    const idEl = document.getElementById('schedId');
    if (idEl) idEl.value = '';
    const titleEl = document.getElementById('schedFormTitle');
    if (titleEl) titleEl.textContent = '新增老師授課班級與教室課表（即時同步校園地圖與老師即時狀態）';
}

function editAdminSchedule(id) {
    const s = _adminSchedulesCache.find(x => Number(x.id) === Number(id));
    if (!s) return;
    document.getElementById('schedId').value = s.id;
    document.getElementById('schedTeacher').value = s.teacher || '';
    document.getElementById('schedClassName').value = s.class_name || '';
    document.getElementById('schedCourseName').value = s.course_name || '';
    document.getElementById('schedClassroom').value = s.classroom || '';
    document.getElementById('schedWeekday').value = String(s.weekday || 1);
    document.getElementById('schedPeriodStart').value = String(s.period_start || 1);
    document.getElementById('schedPeriodEnd').value = String(s.period_end || s.period_start || 1);
    const titleEl = document.getElementById('schedFormTitle');
    if (titleEl) titleEl.textContent = `編輯課表 #${s.id}：${s.teacher}（可直接改班級、改教室或調節次）`;
    document.getElementById('adminScheduleForm')?.scrollIntoView({ behavior: 'smooth', block: 'center' });
}

async function saveAdminSchedule(e) {
    e.preventDefault();
    const id = document.getElementById('schedId')?.value;
    const ps = Number(document.getElementById('schedPeriodStart')?.value || 1);
    const pe = Number(document.getElementById('schedPeriodEnd')?.value || ps);
    if (pe < ps) {
        showAdminToast('防呆攔截：結束節次不可小於開始節次', 'error');
        return;
    }
    const payload = {
        teacher: (document.getElementById('schedTeacher')?.value || '').trim(),
        class_name: (document.getElementById('schedClassName')?.value || '').trim(),
        course_name: (document.getElementById('schedCourseName')?.value || '').trim(),
        classroom: (document.getElementById('schedClassroom')?.value || '').trim(),
        weekday: Number(document.getElementById('schedWeekday')?.value || 1),
        period_start: ps,
        period_end: pe
    };
    try {
        const res = await adminFetch(id ? `/api/admin/schedules/${id}` : '/api/admin/schedules', {
            method: id ? 'PUT' : 'POST',
            body: JSON.stringify(payload)
        });
        showAdminToast(res.message || '課表已更新並同步至前台', 'success');
        resetAdminScheduleForm();
        await loadAdminSchedules();
    } catch (err) { }
}

async function deleteAdminSchedule(id) {
    const s = _adminSchedulesCache.find(x => Number(x.id) === Number(id));
    if (!confirm(`確定要刪除「${s ? `${s.teacher} / ${s.class_name} / ${s.course_name}` : id}」這筆課表嗎？`)) return;
    try {
        const res = await adminFetch(`/api/admin/schedules/${id}`, { method: 'DELETE' });
        showAdminToast(res.message || '已刪除課表', 'success');
        await loadAdminSchedules();
    } catch (err) { }
}

// ---------- C. 校園地圖大樓、教室、樓層空間與處室維護 ----------

const ADMIN_MAP_UNKNOWN_FLOOR = 'x';
const _adminMapFloorLabel = f => (f < 0 ? `B${-f}` : `${f}F`);
function _adminMapFloorFromText(text) {
    const t = String(text || '');
    const b = /\bB(\d)\b/i.exec(t);
    if (b) return -Number(b[1]);
    if (/\d+\s*[～~\-–至到]\s*\d+\s*(?:樓|F)/i.test(t)) return null;
    const m = /(\d+)\s*(?:樓|F)/i.exec(t);
    if (m) return Number(m[1]);
    const zh = /(?:^|[^一二三四五六七八九十])([一二三四五六七八九])\s*樓/.exec(t);
    return zh ? '一二三四五六七八九'.indexOf(zh[1]) + 1 : null;
}

function jumpToVisualCampusMap(buildingCode = null) {
    if (typeof window.switchStaffTab === 'function' && document.getElementById('tab-campus') && !document.getElementById('adminTeacherDirTableBody')) {
        window.switchStaffTab('campus');
    } else if (typeof switchAdminCoreTab === 'function' && document.getElementById('panel-campus')) {
        switchAdminCoreTab('campus');
    }
    switchAdminMapSubTab('visual');
    if (buildingCode) {
        _adminMapHighlight = buildingCode;
        _adminMapFloor = null;
        renderAdminVisualMap();
    }
}

function switchAdminMapSubTab(sub = 'visual') {
    const valid = ['visual', 'rooms', 'spaces', 'offices', 'buildings'];
    const target = valid.includes(sub) ? sub : 'visual';
    valid.forEach(k => {
        const panel = document.getElementById(`adminMapPane-${k}`);
        const btn = document.getElementById(`adminMapBtn-${k}`);
        if (panel) panel.classList.toggle('hidden', k !== target);
        if (btn) {
            btn.className = k === target
                ? 'px-3 py-1.5 rounded text-xs font-bold bg-ukn-800 text-white transition cursor-pointer'
                : 'px-3 py-1.5 rounded text-xs font-semibold bg-slate-100 text-slate-700 hover:bg-slate-200 transition cursor-pointer';
        }
    });
}

async function loadAdminCampusMap() {
    if (!document.getElementById('adminMapPane-visual') && !document.getElementById('adminMapRoomsBody')) return;
    try {
        const res = await adminFetch('/api/admin/campus-map');
        _adminCampusMapCache = {
            buildings: res.buildings || [],
            rooms: res.rooms || [],
            offices: res.offices || [],
            spaces: res.spaces || res.all_spaces || [],
            gate: res.gate || { name: '校門口', x: 50, y: 61 },
            teachers: res.teachers || [],
            unlisted_teachers: res.unlisted_teachers || []
        };
        const bOpts = _adminCampusMapCache.buildings.map(b =>
            `<option value="${escapeHtml(b.code)}">${escapeHtml(b.code)} · ${escapeHtml(b.name)}</option>`
        ).join('');
        ['mapRoomBuilding', 'mapOfficeBuilding', 'mapSpaceBuilding'].forEach(selId => {
            const sel = document.getElementById(selId);
            if (sel) {
                const prev = sel.value;
                sel.innerHTML = '<option value="">請選擇大樓</option>' + bOpts;
                if (prev) sel.value = prev;
            }
        });
        ['mapRoomFilterBuilding', 'mapSpaceFilterBuilding', 'mapOfficeFilterBuilding'].forEach(selId => {
            const sel = document.getElementById(selId);
            if (sel) {
                const prev = sel.value;
                sel.innerHTML = '<option value="">全部大樓</option>' + bOpts;
                if (prev) sel.value = prev;
            }
        });
        const gName = document.getElementById('mapGateName');
        const gX = document.getElementById('mapGateX');
        const gY = document.getElementById('mapGateY');
        if (gName) gName.value = _adminCampusMapCache.gate.name || '校門口';
        if (gX) gX.value = _adminCampusMapCache.gate.x ?? 50;
        if (gY) gY.value = _adminCampusMapCache.gate.y ?? 61;

        renderAdminVisualMap();
        renderAdminMapRooms();
        renderAdminMapSpaces();
        renderAdminMapBuildings();
        renderAdminMapOffices();
    } catch (e) {
        const vp = document.getElementById('adminMapPane-visual');
        if (vp) vp.innerHTML = `<div class="p-4 text-center text-rose-600 text-xs">載入互動地圖失敗：${escapeHtml(e.message)}</div>`;
        const rb = document.getElementById('adminMapRoomsBody');
        if (rb) rb.innerHTML = `<tr><td colspan="6" class="p-4 text-center text-rose-600">載入地圖資料失敗：${escapeHtml(e.message)}</td></tr>`;
    }
}

function selectAdminVisualBuilding(code, floor = null) {
    if (code !== _adminMapHighlight) _adminMapFloor = null;
    _adminMapHighlight = code;
    if (floor !== null) _adminMapFloor = (_adminMapFloor === floor ? null : floor);
    renderAdminVisualMap();
}

function _adminMapOnSearchInput(val) {
    _adminMapSearchTerm = String(val || '');
    renderAdminVisualMap();
    const inp = document.getElementById('adminVisualMapSearch');
    if (inp) {
        inp.focus();
        inp.setSelectionRange(inp.value.length, inp.value.length);
    }
}

function _adminMapJumpGate() {
    switchAdminMapSubTab('buildings');
    document.getElementById('mapGateForm')?.scrollIntoView({ behavior: 'smooth', block: 'center' });
}

function _adminMapQuickAdd(kind, buildingCode, floorVal) {
    const numFloor = (floorVal !== null && floorVal !== undefined && floorVal !== ADMIN_MAP_UNKNOWN_FLOOR) ? Number(floorVal) : null;
    if (kind === 'teacher') {
        const isAdminForm = Boolean(document.getElementById('adminTeacherDirForm'));
        if (isAdminForm) {
            if (typeof switchAdminCoreTab === 'function') switchAdminCoreTab('faculty');
            resetAdminTeacherDirForm();
            const b = document.getElementById('atdBuilding');
            const f = document.getElementById('atdFloor');
            if (b) b.value = buildingCode || '';
            if (f && numFloor !== null) f.value = String(numFloor);
            document.getElementById('adminTeacherDirForm')?.scrollIntoView({ behavior: 'smooth', block: 'center' });
        } else if (document.getElementById('teacherDirForm')) {
            if (typeof window.switchStaffTab === 'function') window.switchStaffTab('faculty');
            if (typeof window.resetTeacherDirForm === 'function') window.resetTeacherDirForm();
            const b = document.getElementById('tdBuilding');
            const f = document.getElementById('tdFloor');
            if (b) b.value = buildingCode || '';
            if (f && numFloor !== null) f.value = String(numFloor);
            document.getElementById('teacherDirForm')?.scrollIntoView({ behavior: 'smooth', block: 'center' });
        }
        return;
    }
    if (kind === 'room') {
        switchAdminMapSubTab('rooms');
        resetAdminMapRoomForm();
        const b = document.getElementById('mapRoomBuilding');
        const f = document.getElementById('mapRoomFloor');
        if (b) b.value = buildingCode || '';
        if (f && numFloor !== null) f.value = String(numFloor);
        document.getElementById('mapRoomForm')?.scrollIntoView({ behavior: 'smooth', block: 'center' });
    } else if (kind === 'space') {
        switchAdminMapSubTab('spaces');
        resetAdminMapSpaceForm();
        const b = document.getElementById('mapSpaceBuilding');
        const f = document.getElementById('mapSpaceFloor');
        if (b) b.value = buildingCode || '';
        if (f) f.value = numFloor !== null ? String(numFloor) : '';
        document.getElementById('mapSpaceForm')?.scrollIntoView({ behavior: 'smooth', block: 'center' });
    } else if (kind === 'office') {
        switchAdminMapSubTab('offices');
        resetAdminMapOfficeForm();
        const b = document.getElementById('mapOfficeBuilding');
        const f = document.getElementById('mapOfficeFloor');
        const loc = document.getElementById('mapOfficeLocation');
        const bObj = _adminCampusMapCache.buildings.find(x => x.code === buildingCode);
        if (b) b.value = buildingCode || '';
        if (f) f.value = numFloor !== null ? String(numFloor) : '';
        if (loc && bObj && numFloor !== null) loc.value = `${bObj.name} ${_adminMapFloorLabel(numFloor)}`;
        document.getElementById('mapOfficeForm')?.scrollIntoView({ behavior: 'smooth', block: 'center' });
    }
}

function _adminMapEditTeacher(teacherId) {
    if (document.getElementById('adminTeacherDirForm')) {
        if (typeof switchAdminCoreTab === 'function') switchAdminCoreTab('faculty');
        editAdminTeacherDir(teacherId);
    } else if (typeof window.editTeacherDirectoryStaff === 'function') {
        if (typeof window.switchStaffTab === 'function') window.switchStaffTab('faculty');
        window.editTeacherDirectoryStaff(teacherId);
    }
}

async function _adminMapDeleteTeacher(teacherId) {
    if (document.getElementById('adminTeacherDirForm')) {
        await deleteAdminTeacherDir(teacherId);
    } else if (typeof window.deleteTeacherDirectoryStaff === 'function') {
        await window.deleteTeacherDirectoryStaff(teacherId);
    }
}

function renderAdminVisualMap() {
    const container = document.getElementById('adminMapPane-visual');
    if (!container) return;
    const buildings = _adminCampusMapCache.buildings || [];
    const gate = _adminCampusMapCache.gate || { name: '校門口', x: 50, y: 61 };
    const kw = _adminMapSearchTerm.trim().toLowerCase();

    const matchesItem = (item) => {
        if (!kw) return false;
        const hay = Object.values(item || {}).map(v => Array.isArray(v) ? v.join(' ') : String(v || '')).join(' ').toLowerCase();
        return hay.includes(kw);
    };

    const buildingHasHit = (code) => {
        if (!kw) return false;
        const b = buildings.find(x => x.code === code);
        if (b && `${b.code} ${b.name} ${b.desc || ''}`.toLowerCase().includes(kw)) return true;
        return _adminCampusMapCache.rooms.some(r => r.building === code && matchesItem(r))
            || _adminCampusMapCache.offices.some(o => o.building === code && matchesItem(o))
            || _adminCampusMapCache.spaces.some(s => s.building === code && matchesItem(s))
            || _adminCampusMapCache.teachers.some(t => t.building === code && matchesItem(t));
    };

    let infoHtml = '';
    const selB = _adminMapHighlight ? buildings.find(b => b.code === _adminMapHighlight) : null;
    if (selB) {
        const allRooms = _adminCampusMapCache.rooms.filter(r => r.building === selB.code);
        const allOffices = _adminCampusMapCache.offices.filter(o => o.building === selB.code).map(o => ({ ...o, floor: o.floor ?? _adminMapFloorFromText(o.location) }));
        const allTeachers = _adminCampusMapCache.teachers.filter(t => t.building === selB.code);
        const allSpaces = _adminCampusMapCache.spaces.filter(s => s.building === selB.code);

        const floorSet = new Set(Array.from({ length: Math.max(selB.floors || 1, 1) }, (_, i) => i + 1));
        for (let i = 1; i <= (selB.basements || 0); i++) floorSet.add(-i);
        [...allRooms, ...allOffices, ...allTeachers, ...allSpaces].forEach(i => {
            if (i.floor !== null && i.floor !== undefined && i.floor !== '' && Number.isFinite(Number(i.floor))) {
                floorSet.add(Number(i.floor));
            }
        });
        const noFloor = i => i.floor === null || i.floor === undefined || i.floor === '' || !Number.isFinite(Number(i.floor));
        const hasUnknown = [...allRooms, ...allOffices, ...allTeachers, ...allSpaces].some(noFloor);
        const floors = [...[...floorSet].sort((a, b) => b - a), ...(hasUnknown ? [ADMIN_MAP_UNKNOWN_FLOOR] : [])];
        const onFloor = (list, f) => list.filter(i => (f === ADMIN_MAP_UNKNOWN_FLOOR ? noFloor(i) : !noFloor(i) && Number(i.floor) === f));
        if (_adminMapFloor !== null && !floors.includes(_adminMapFloor)) _adminMapFloor = null;

        const bLabel = selB.hide_code ? `${escapeHtml(selB.name)}（${selB.floors} 層）` : `${escapeHtml(selB.name)}（${escapeHtml(selB.code)} 棟，${selB.floors} 層）`;
        const bCodeArg = JSON.stringify(selB.code).replace(/"/g, '&quot;');
        const floorArg = _adminMapFloor === ADMIN_MAP_UNKNOWN_FLOOR ? `'${ADMIN_MAP_UNKNOWN_FLOOR}'` : (_adminMapFloor === null ? 'null' : _adminMapFloor);
        const chip = (n, label, tone) => n ? `<span class="text-[10px] font-semibold px-1.5 py-0.5 rounded ${tone}">${label} ${n}</span>` : '';

        const floorStack = `
            <div>
                <div class="text-xs font-bold text-slate-600 mb-1">樓層剖面（點一層展開編輯，再點一次收起看整棟）</div>
                <div class="border-2 border-ukn-700/60 rounded-t-lg overflow-hidden bg-white">
                    ${floors.map(f => {
                        const r = onFloor(allRooms, f).length, o = onFloor(allOffices, f).length, t = onFloor(allTeachers, f).length, s = onFloor(allSpaces, f).length;
                        const on = _adminMapFloor === f, empty = !r && !o && !t && !s;
                        const arg = f === ADMIN_MAP_UNKNOWN_FLOOR ? `'${ADMIN_MAP_UNKNOWN_FLOOR}'` : f;
                        return `<button type="button" onclick="selectAdminVisualBuilding(${bCodeArg}, ${arg})"
                            class="w-full flex items-center gap-2 px-2 py-1.5 border-b last:border-b-0 border-slate-200 text-left transition cursor-pointer
                                   ${on ? 'bg-accent-500 text-white' : empty ? 'bg-slate-50 hover:bg-slate-100' : 'hover:bg-ukn-50'}">
                            <span class="${f === ADMIN_MAP_UNKNOWN_FLOOR ? 'w-auto text-xs px-1' : 'w-9 text-xs'} shrink-0 text-center font-black ${on ? 'text-white' : 'text-ukn-800'}">${f === ADMIN_MAP_UNKNOWN_FLOOR ? '樓層待確認' : _adminMapFloorLabel(f)}</span>
                            <span class="flex flex-wrap gap-1 flex-1">
                                ${empty ? `<span class="text-[11px] ${on ? 'text-white/90' : 'text-slate-400'}">尚無登錄項目</span>` :
                                    chip(o, '處室', on ? 'bg-white/25 text-white' : 'bg-amber-100 text-amber-800') +
                                    chip(r, '教室', on ? 'bg-white/25 text-white' : 'bg-sky-100 text-sky-800') +
                                    chip(t, '老師', on ? 'bg-white/25 text-white' : 'bg-emerald-100 text-emerald-800') +
                                    chip(s, '空間', on ? 'bg-white/25 text-white' : 'bg-violet-100 text-violet-800')}
                            </span>
                            <span class="text-xs ${on ? 'text-white' : 'text-slate-400'}">${on ? '▾' : '▸'}</span>
                        </button>`;
                    }).join('')}
                </div>
                <div class="h-1.5 bg-slate-300 rounded-b"></div>
            </div>`;

        const filterKw = list => (kw ? list.filter(matchesItem) : list);
        const rooms = filterKw(_adminMapFloor === null ? allRooms : onFloor(allRooms, _adminMapFloor));
        const offices = filterKw(_adminMapFloor === null ? allOffices : onFloor(allOffices, _adminMapFloor));
        const teachers = filterKw(_adminMapFloor === null ? allTeachers : onFloor(allTeachers, _adminMapFloor));
        const spaces = filterKw(_adminMapFloor === null ? allSpaces : onFloor(allSpaces, _adminMapFloor));
        const scopeTitle = _adminMapFloor === null ? '整棟清單' : (_adminMapFloor === ADMIN_MAP_UNKNOWN_FLOOR ? '樓層待確認項目' : `${_adminMapFloorLabel(_adminMapFloor)} 樓層項目`);

        infoHtml = `
            <div class="rounded border border-accent-500/40 bg-accent-50 p-3 flex items-start justify-between gap-2">
                <div>
                    <div class="font-bold text-slate-900 text-sm">${bLabel}</div>
                    <div class="text-xs text-slate-600 mt-0.5">${escapeHtml(selB.desc || '尚無大樓簡介')}</div>
                </div>
                <button type="button" onclick="editAdminMapBuilding(${bCodeArg}); switchAdminMapSubTab('buildings')" class="shrink-0 text-[11px] bg-white border border-slate-300 hover:bg-slate-50 px-2 py-1 rounded font-semibold text-ukn-800 cursor-pointer">✏️ 編輯大樓</button>
            </div>
            ${floorStack}
            <div class="flex flex-wrap items-center justify-between gap-1.5 bg-slate-50 border border-slate-200 rounded p-2">
                <span class="text-xs font-bold text-slate-700">${scopeTitle}</span>
                <div class="flex flex-wrap gap-1">
                    <button type="button" onclick="_adminMapQuickAdd('office', ${bCodeArg}, ${floorArg})" class="text-[11px] px-2 py-1 rounded bg-amber-100 hover:bg-amber-200 text-amber-900 font-semibold cursor-pointer">+ 處室</button>
                    <button type="button" onclick="_adminMapQuickAdd('room', ${bCodeArg}, ${floorArg})" class="text-[11px] px-2 py-1 rounded bg-sky-100 hover:bg-sky-200 text-sky-900 font-semibold cursor-pointer">+ 可借教室</button>
                    <button type="button" onclick="_adminMapQuickAdd('space', ${bCodeArg}, ${floorArg})" class="text-[11px] px-2 py-1 rounded bg-violet-100 hover:bg-violet-200 text-violet-900 font-semibold cursor-pointer">+ 空間</button>
                    <button type="button" onclick="_adminMapQuickAdd('teacher', ${bCodeArg}, ${floorArg})" class="text-[11px] px-2 py-1 rounded bg-emerald-100 hover:bg-emerald-200 text-emerald-900 font-semibold cursor-pointer">+ 老師</button>
                </div>
            </div>
            ${offices.length ? `<div class="space-y-1">
                <div class="text-xs font-bold text-amber-900">🏢 處室（${offices.length}）</div>
                ${offices.map(o => `<div class="flex items-center justify-between gap-2 text-xs bg-white border border-slate-200 rounded px-2.5 py-1.5">
                    <div class="min-w-0"><span class="font-bold text-slate-900">${escapeHtml(o.name)}</span><span class="text-slate-500"> · ${escapeHtml(o.location || '')}${o.phone ? ` · ${escapeHtml(o.phone)}` : ''}</span></div>
                    <div class="shrink-0 space-x-1.5">
                        <button type="button" onclick="editAdminMapOffice(${o.id}); switchAdminMapSubTab('offices')" class="text-ukn-700 hover:underline font-semibold cursor-pointer">編輯</button>
                        <button type="button" onclick="deleteAdminMapOffice(${o.id})" class="text-rose-600 hover:underline font-semibold cursor-pointer">刪除</button>
                    </div>
                </div>`).join('')}
            </div>` : ''}
            ${rooms.length ? `<div class="space-y-1">
                <div class="text-xs font-bold text-sky-900">🏫 可借教室（${rooms.length}）</div>
                ${rooms.map(r => {
                    const rid = JSON.stringify(r.room_id).replace(/"/g, '&quot;');
                    return `<div class="flex items-center justify-between gap-2 text-xs bg-white border border-slate-200 rounded px-2.5 py-1.5">
                        <div class="min-w-0"><span class="font-mono font-bold text-ukn-800">${escapeHtml(r.room_id)}</span> <span class="font-semibold text-slate-900">${escapeHtml(r.name)}</span><span class="text-slate-500"> · ${_adminMapFloorLabel(r.floor)} · ${r.capacity || 0}人</span></div>
                        <div class="shrink-0 space-x-1.5">
                            <button type="button" onclick="editAdminMapRoom(${rid}); switchAdminMapSubTab('rooms')" class="text-ukn-700 hover:underline font-semibold cursor-pointer">編輯</button>
                            <button type="button" onclick="deleteAdminMapRoom(${rid})" class="text-rose-600 hover:underline font-semibold cursor-pointer">刪除</button>
                        </div>
                    </div>`;
                }).join('')}
            </div>` : ''}
            ${spaces.length ? `<div class="space-y-1">
                <div class="text-xs font-bold text-violet-900">🚪 其他空間（${spaces.length}）</div>
                <div class="space-y-1 max-h-52 overflow-y-auto pr-1">
                ${spaces.map(s => `<div class="flex items-center justify-between gap-2 text-xs bg-white border border-slate-200 rounded px-2.5 py-1.5">
                    <div class="min-w-0 break-words">${s.code ? `<span class="font-mono font-bold text-slate-800">${escapeHtml(s.code)}</span> ` : ''}<span class="font-semibold text-slate-900">${escapeHtml(s.name)}</span><span class="text-slate-500">${!noFloor(s) ? ` · ${_adminMapFloorLabel(Number(s.floor))}` : ' · 樓層待確認'}${s.note ? ` · ${escapeHtml(s.note)}` : ''}</span></div>
                    <div class="shrink-0 space-x-1.5">
                        <button type="button" onclick="editAdminMapSpace(${s.id}); switchAdminMapSubTab('spaces')" class="text-ukn-700 hover:underline font-semibold cursor-pointer">編輯</button>
                        <button type="button" onclick="deleteAdminMapSpace(${s.id})" class="text-rose-600 hover:underline font-semibold cursor-pointer">刪除</button>
                    </div>
                </div>`).join('')}
                </div>
            </div>` : ''}
            ${teachers.length ? `<div class="space-y-1">
                <div class="text-xs font-bold text-emerald-900">👩‍🏫 老師辦公室（${teachers.length}）</div>
                <div class="space-y-1 max-h-56 overflow-y-auto pr-1">
                ${teachers.map(t => `<div class="flex items-center justify-between gap-2 text-xs bg-white border border-slate-200 rounded px-2.5 py-1.5">
                    <div class="min-w-0"><span class="font-bold text-slate-900">${escapeHtml(t.name)}</span> <span class="text-slate-500">${escapeHtml(t.title || '')} · ${escapeHtml(t.office || '未填')}${!noFloor(t) ? ` (${_adminMapFloorLabel(Number(t.floor))})` : ''}${t.ext ? ` · ${escapeHtml(t.ext)}` : ''}</span></div>
                    <div class="shrink-0 space-x-1.5">
                        ${t.id ? `<button type="button" onclick="_adminMapEditTeacher(${t.id})" class="text-ukn-700 hover:underline font-semibold cursor-pointer">編輯</button>
                        <button type="button" onclick="_adminMapDeleteTeacher(${t.id})" class="text-rose-600 hover:underline font-semibold cursor-pointer">刪除</button>` : '<span class="text-[11px] text-slate-400">待建立名錄</span>'}
                    </div>
                </div>`).join('')}
                </div>
            </div>` : ''}
            ${(!offices.length && !rooms.length && !spaces.length && !teachers.length) ? '<div class="text-xs text-slate-400 py-2">此範圍尚無符合項目，可點上方「+」直接新增。</div>' : ''}
        `;
    } else {
        infoHtml = `
            <div class="rounded border border-slate-200 bg-slate-50 p-3 text-xs text-slate-600 space-y-2">
                <div class="font-bold text-slate-800 text-sm">請點擊左側校園地圖上的任一建築物</div>
                <p>點擊後會展開與師生端相同的「樓層剖面圖」，可直接按樓層檢視、編輯、刪除或新增該樓層的處室、可借教室、其他空間與老師辦公室。</p>
                <div class="flex flex-wrap gap-1.5 pt-1">
                    ${buildings.map(b => {
                        const hit = buildingHasHit(b.code);
                        const cArg = JSON.stringify(b.code).replace(/"/g, '&quot;');
                        return `<button type="button" onclick="selectAdminVisualBuilding(${cArg})" class="px-2 py-1 rounded border text-xs font-semibold cursor-pointer ${hit ? 'bg-yellow-100 border-yellow-400 text-slate-900' : 'bg-white border-slate-300 text-ukn-800 hover:bg-ukn-50'}">${escapeHtml(b.code)} · ${escapeHtml(b.name)}</button>`;
                    }).join('')}
                </div>
            </div>`;
    }

    const unlisted = _adminCampusMapCache.unlisted_teachers || [];
    const unlistedBox = unlisted.length ? `
        <div class="mt-2 rounded border border-amber-200 bg-amber-50 p-2.5 text-xs space-y-1.5">
            <div class="font-bold text-amber-900">⚠️ 尚未指派大樓的老師（${unlisted.length} 位，地圖上暫不顯示）</div>
            <div class="flex flex-wrap gap-1.5">
                ${unlisted.map(t => `<button type="button" onclick="_adminMapEditTeacher(${t.id})" class="px-2 py-0.5 rounded bg-white border border-amber-300 text-amber-900 hover:bg-amber-100 font-semibold cursor-pointer">${escapeHtml(t.name)}（點此指派大樓）</button>`).join('')}
            </div>
        </div>` : '';

    container.innerHTML = `
        <div class="flex flex-wrap items-center gap-2">
            <input id="adminVisualMapSearch" type="search" value="${escapeHtml(_adminMapSearchTerm)}" oninput="_adminMapOnSearchInput(this.value)" placeholder="搜尋大樓、教室代碼、空間、處室或老師姓名..." class="border border-slate-300 rounded px-3 py-1.5 text-xs flex-1 min-w-[220px] bg-white">
            <button type="button" onclick="loadAdminCampusMap()" class="px-2.5 py-1.5 rounded border border-slate-300 bg-white hover:bg-slate-50 text-xs font-semibold text-ukn-800 cursor-pointer">↻ 重新整理</button>
            <button type="button" onclick="switchAdminMapSubTab('buildings'); resetAdminMapBuildingForm()" class="px-2.5 py-1.5 rounded bg-ukn-800 hover:bg-ukn-900 text-white text-xs font-semibold cursor-pointer">+ 新增建築物</button>
        </div>
        <div class="grid grid-cols-1 lg:grid-cols-3 gap-4 items-start">
            <div class="lg:col-span-2">
                <svg viewBox="0 0 100 72" class="w-full h-auto rounded border border-slate-200 bg-emerald-50/40" role="img" aria-label="康寧大學校園互動地圖（後台維護）">
                    <rect x="0" y="64" width="100" height="8" fill="#e2e8f0"/><text x="3" y="69.5" font-size="2.4" fill="#64748b">康寧路三段十五巷</text>
                    <text x="43" y="24.5" font-size="2" fill="#64748b" font-weight="700">康寧大道</text>
                    <path d="M2 42 L2 64" stroke="#94a3b8" stroke-width="1.2" stroke-dasharray="1 1"/>
                    ${buildings.map(x => {
                        const on = _adminMapHighlight === x.code;
                        const hit = buildingHasHit(x.code);
                        const sub = x.floors < 2 ? '戶外空間' : (x.hide_code ? `${x.floors}F` : `${x.code} 棟 · ${x.floors}F`);
                        const cArg = JSON.stringify(x.code).replace(/"/g, '&quot;');
                        return `<g role="button" tabindex="0" onclick="selectAdminVisualBuilding(${cArg})" style="cursor:pointer">
                            <rect x="${x.x}" y="${x.y}" width="${x.w}" height="${x.h}" rx="1.2" fill="${on ? '#ff5511' : (hit ? '#eab308' : '#003c9d')}" fill-opacity="${on ? 0.9 : (hit ? 0.35 : 0.14)}" stroke="${on ? '#c2410c' : (hit ? '#a16207' : '#003c9d')}" stroke-width="${on ? 0.6 : 0.3}"/>
                            <text x="${x.x + x.w / 2}" y="${x.y + x.h / 2 - 0.5}" text-anchor="middle" font-size="2.3" font-weight="700" fill="${on ? '#fff' : '#00295f'}">${escapeHtml(x.name)}</text>
                            <text x="${x.x + x.w / 2}" y="${x.y + x.h / 2 + 2.6}" text-anchor="middle" font-size="1.9" fill="${on ? '#fff' : '#475569'}">${sub}</text>
                            ${on ? `<text x="${x.x + x.w / 2}" y="${x.y - 1}" text-anchor="middle" font-size="4">📍</text>` : ''}
                        </g>`;
                    }).join('')}
                    <g role="button" tabindex="0" onclick="_adminMapJumpGate()" style="cursor:pointer">
                        <circle cx="${gate.x}" cy="${gate.y}" r="1.7" fill="#ff5511"/>
                        <text x="${gate.x + 2.5}" y="${gate.y + 0.8}" font-size="2.3" fill="#9a3412">${escapeHtml((gate.name || '校門口').split('(')[0].trim())}</text>
                    </g>
                </svg>
                <p class="text-[11px] text-slate-400 mt-1">與師生端共用同一份動態地圖資料；點擊校門口橘點可直接修改校門座標。</p>
                ${unlistedBox}
            </div>
            <div class="space-y-3">${infoHtml}</div>
        </div>`;
}

function renderAdminMapRooms() {
    const tbody = document.getElementById('adminMapRoomsBody');
    if (!tbody) return;
    const bMap = Object.fromEntries(_adminCampusMapCache.buildings.map(b => [b.code, b.name]));
    const fb = (document.getElementById('mapRoomFilterBuilding')?.value || '').trim();
    const kw = (document.getElementById('mapRoomSearch')?.value || '').trim().toLowerCase();
    const rooms = _adminCampusMapCache.rooms.filter(r => {
        if (fb && r.building !== fb) return false;
        if (!kw) return true;
        return `${r.room_id || ''} ${r.name || ''} ${r.desc || ''} ${r.managed_by || ''}`.toLowerCase().includes(kw);
    });
    tbody.innerHTML = rooms.length ? rooms.map(r => {
        const rid = JSON.stringify(r.room_id).replace(/"/g, '&quot;');
        return `<tr class="hover:bg-slate-50 transition">
            <td class="p-2.5 font-mono font-bold text-ukn-800">${escapeHtml(r.room_id)}</td>
            <td class="p-2.5 font-semibold text-slate-900">${escapeHtml(r.name)}<div class="text-[11px] text-slate-500">${escapeHtml(r.desc || '')}</div></td>
            <td class="p-2.5 text-xs">${escapeHtml(bMap[r.building] || r.building)} · ${_adminMapFloorLabel(r.floor)}</td>
            <td class="p-2.5 text-xs">${r.capacity} 人<div class="text-[11px] text-slate-400">${escapeHtml((r.equipment || []).join('、') || '—')}</div></td>
            <td class="p-2.5 text-xs">${r.rentable ? '<span class="px-1.5 py-0.5 rounded bg-emerald-100 text-emerald-800 font-bold">可借用</span>' : '<span class="px-1.5 py-0.5 rounded bg-slate-100 text-slate-600">專用</span>'}<div class="text-[11px] text-slate-400">${escapeHtml(r.managed_by || '')}</div></td>
            <td class="p-2.5 text-center space-x-2 whitespace-nowrap">
                <button type="button" onclick="editAdminMapRoom(${rid})" class="text-ukn-700 hover:underline text-xs font-semibold">編輯</button>
                <button type="button" onclick="deleteAdminMapRoom(${rid})" class="text-rose-600 hover:underline text-xs font-semibold">刪除</button>
            </td>
        </tr>`;
    }).join('') : '<tr><td colspan="6" class="p-4 text-center text-slate-400">查無符合教室</td></tr>';
}

function renderAdminMapSpaces() {
    const tbody = document.getElementById('adminMapSpacesBody');
    if (!tbody) return;
    const bMap = Object.fromEntries(_adminCampusMapCache.buildings.map(b => [b.code, b.name]));
    const fb = (document.getElementById('mapSpaceFilterBuilding')?.value || '').trim();
    const kw = (document.getElementById('mapSpaceSearch')?.value || '').trim().toLowerCase();
    const list = (_adminCampusMapCache.spaces || []).filter(s => {
        if (fb && s.building !== fb) return false;
        if (!kw) return true;
        return `${s.code || ''} ${s.name || ''} ${s.note || ''} ${s.building || ''}`.toLowerCase().includes(kw);
    });
    tbody.innerHTML = list.length ? list.map(s => `
        <tr class="hover:bg-slate-50 transition">
            <td class="p-2.5 text-xs">${escapeHtml(bMap[s.building] || s.building)} · ${s.floor !== null && s.floor !== undefined ? _adminMapFloorLabel(Number(s.floor)) : '<span class="text-amber-700">待確認</span>'}</td>
            <td class="p-2.5 font-mono text-xs font-bold text-ukn-800">${escapeHtml(s.code || '—')}</td>
            <td class="p-2.5 font-semibold text-slate-900">${escapeHtml(s.name)}</td>
            <td class="p-2.5 text-xs text-slate-600">${escapeHtml(s.note || '—')}</td>
            <td class="p-2.5 text-center space-x-2 whitespace-nowrap">
                <button type="button" onclick="editAdminMapSpace(${s.id})" class="text-ukn-700 hover:underline text-xs font-semibold">編輯</button>
                <button type="button" onclick="deleteAdminMapSpace(${s.id})" class="text-rose-600 hover:underline text-xs font-semibold">刪除</button>
            </td>
        </tr>`).join('') : '<tr><td colspan="5" class="p-4 text-center text-slate-400">查無其他樓層空間</td></tr>';
}

function resetAdminMapSpaceForm() {
    document.getElementById('mapSpaceForm')?.reset();
    const idEl = document.getElementById('mapSpaceId');
    if (idEl) idEl.value = '';
    const title = document.getElementById('mapSpaceFormTitle');
    if (title) title.textContent = '新增其他樓層空間（一般教室、實驗室、會談室等，即時同步校園地圖）';
}

function editAdminMapSpace(id) {
    const s = (_adminCampusMapCache.spaces || []).find(x => x.id === id);
    if (!s) return;
    document.getElementById('mapSpaceId').value = String(s.id);
    document.getElementById('mapSpaceBuilding').value = s.building || '';
    document.getElementById('mapSpaceFloor').value = s.floor != null ? String(s.floor) : '';
    document.getElementById('mapSpaceCode').value = s.code || '';
    document.getElementById('mapSpaceName').value = s.name || '';
    document.getElementById('mapSpaceNote').value = s.note || '';
    const title = document.getElementById('mapSpaceFormTitle');
    if (title) title.textContent = `編輯樓層空間「${s.name}」`;
    document.getElementById('mapSpaceForm')?.scrollIntoView({ behavior: 'smooth', block: 'center' });
}

async function saveAdminMapSpace(e) {
    e.preventDefault();
    const sid = (document.getElementById('mapSpaceId')?.value || '').trim();
    const flRaw = (document.getElementById('mapSpaceFloor')?.value || '').trim();
    const payload = {
        building: document.getElementById('mapSpaceBuilding')?.value || '',
        floor: flRaw === '' ? null : Number(flRaw),
        code: (document.getElementById('mapSpaceCode')?.value || '').trim(),
        name: (document.getElementById('mapSpaceName')?.value || '').trim(),
        note: (document.getElementById('mapSpaceNote')?.value || '').trim()
    };
    try {
        const res = await adminFetch(sid ? `/api/admin/campus-map/spaces/${sid}` : '/api/admin/campus-map/spaces', {
            method: sid ? 'PUT' : 'POST',
            body: JSON.stringify(payload)
        });
        showAdminToast(res.message || '樓層空間已更新', 'success');
        resetAdminMapSpaceForm();
        await loadAdminCampusMap();
    } catch (err) { }
}

async function deleteAdminMapSpace(id) {
    const s = (_adminCampusMapCache.spaces || []).find(x => x.id === id);
    if (!confirm(`確定要刪除樓層空間「${s?.name || id}」嗎？`)) return;
    try {
        const res = await adminFetch(`/api/admin/campus-map/spaces/${id}`, { method: 'DELETE' });
        showAdminToast(res.message || '已刪除樓層空間', 'success');
        await loadAdminCampusMap();
    } catch (err) { }
}

function resetAdminMapRoomForm() {
    document.getElementById('mapRoomForm')?.reset();
    const orig = document.getElementById('mapRoomOrigId');
    if (orig) orig.value = '';
    const codeEl = document.getElementById('mapRoomId');
    if (codeEl) codeEl.readOnly = false;
    const title = document.getElementById('mapRoomFormTitle');
    if (title) title.textContent = '新增教室（即時同步校園地圖與教室借用）';
}

function editAdminMapRoom(roomId) {
    const r = _adminCampusMapCache.rooms.find(x => x.room_id === roomId);
    if (!r) return;
    document.getElementById('mapRoomOrigId').value = r.room_id;
    document.getElementById('mapRoomId').value = r.room_id;
    document.getElementById('mapRoomBuilding').value = r.building || '';
    document.getElementById('mapRoomFloor').value = r.floor ?? 1;
    document.getElementById('mapRoomName').value = r.name || '';
    document.getElementById('mapRoomCapacity').value = r.capacity ?? 40;
    document.getElementById('mapRoomEquipment').value = (r.equipment || []).join('、');
    document.getElementById('mapRoomManagedBy').value = r.managed_by || '';
    document.getElementById('mapRoomApplyAt').value = r.apply_at || '';
    document.getElementById('mapRoomDesc').value = r.desc || '';
    document.getElementById('mapRoomRentable').checked = Boolean(r.rentable);
    const title = document.getElementById('mapRoomFormTitle');
    if (title) title.textContent = `編輯教室「${r.room_id}」`;
    document.getElementById('mapRoomForm')?.scrollIntoView({ behavior: 'smooth', block: 'center' });
}

async function saveAdminMapRoom(e) {
    e.preventDefault();
    const origId = (document.getElementById('mapRoomOrigId')?.value || '').trim();
    const payload = {
        room_id: (document.getElementById('mapRoomId')?.value || '').trim().toUpperCase(),
        building: document.getElementById('mapRoomBuilding')?.value || '',
        floor: Number(document.getElementById('mapRoomFloor')?.value || 1),
        name: (document.getElementById('mapRoomName')?.value || '').trim(),
        capacity: Number(document.getElementById('mapRoomCapacity')?.value || 40),
        equipment: (document.getElementById('mapRoomEquipment')?.value || '').trim(),
        managed_by: (document.getElementById('mapRoomManagedBy')?.value || '').trim(),
        apply_at: (document.getElementById('mapRoomApplyAt')?.value || '').trim(),
        desc: (document.getElementById('mapRoomDesc')?.value || '').trim(),
        rentable: Boolean(document.getElementById('mapRoomRentable')?.checked)
    };
    try {
        const res = await adminFetch(origId ? `/api/admin/campus-map/rooms/${encodeURIComponent(origId)}` : '/api/admin/campus-map/rooms', {
            method: origId ? 'PUT' : 'POST',
            body: JSON.stringify(payload)
        });
        showAdminToast(res.message || '教室資料已更新', 'success');
        resetAdminMapRoomForm();
        await loadAdminCampusMap();
    } catch (err) { }
}

async function deleteAdminMapRoom(roomId) {
    if (!confirm(`確定要從校園地圖移除教室「${roomId}」嗎？`)) return;
    try {
        const res = await adminFetch(`/api/admin/campus-map/rooms/${encodeURIComponent(roomId)}`, { method: 'DELETE' });
        showAdminToast(res.message || '已刪除教室', 'success');
        await loadAdminCampusMap();
    } catch (err) { }
}

function renderAdminMapBuildings() {
    const tbody = document.getElementById('adminMapBuildingsBody');
    if (!tbody) return;
    const list = _adminCampusMapCache.buildings;
    tbody.innerHTML = list.length ? list.map(b => {
        const codeArg = JSON.stringify(b.code).replace(/"/g, '&quot;');
        return `<tr class="hover:bg-slate-50 transition">
            <td class="p-2.5 font-mono font-bold text-ukn-800">${escapeHtml(b.code)}</td>
            <td class="p-2.5 font-semibold text-slate-900">${escapeHtml(b.name)}${b.hide_code ? ' <span class="text-[10px] px-1 py-0.5 rounded bg-slate-100 text-slate-500">隱藏代碼</span>' : ''}</td>
            <td class="p-2.5 text-xs">${b.floors} 層${b.basements ? ` + B1~B${b.basements}` : ''}</td>
            <td class="p-2.5 text-xs text-slate-600">${escapeHtml(b.desc || '—')}</td>
            <td class="p-2.5 text-xs font-mono text-slate-400">(${b.x}, ${b.y}) ${b.w}×${b.h}</td>
            <td class="p-2.5 text-center space-x-2 whitespace-nowrap">
                <button type="button" onclick="editAdminMapBuilding(${codeArg})" class="text-ukn-700 hover:underline text-xs font-semibold">編輯</button>
                <button type="button" onclick="deleteAdminMapBuilding(${codeArg})" class="text-rose-600 hover:underline text-xs font-semibold">刪除</button>
            </td>
        </tr>`;
    }).join('') : '<tr><td colspan="6" class="p-4 text-center text-slate-400">尚無大樓資料</td></tr>';
}

function resetAdminMapBuildingForm() {
    document.getElementById('mapBuildingForm')?.reset();
    const orig = document.getElementById('mapBldOrigCode');
    if (orig) orig.value = '';
    const codeEl = document.getElementById('mapBldCode');
    if (codeEl) codeEl.readOnly = false;
    const title = document.getElementById('mapBldFormTitle');
    if (title) title.textContent = '新增大樓／區域';
}

function editAdminMapBuilding(code) {
    const b = _adminCampusMapCache.buildings.find(x => x.code === code);
    if (!b) return;
    document.getElementById('mapBldOrigCode').value = b.code;
    document.getElementById('mapBldCode').value = b.code;
    document.getElementById('mapBldCode').readOnly = true;
    document.getElementById('mapBldName').value = b.name || '';
    document.getElementById('mapBldFloors').value = b.floors ?? 1;
    const bsEl = document.getElementById('mapBldBasements');
    if (bsEl) bsEl.value = b.basements ?? 0;
    const hcEl = document.getElementById('mapBldHideCode');
    if (hcEl) hcEl.checked = Boolean(b.hide_code);
    document.getElementById('mapBldDesc').value = b.desc || '';
    document.getElementById('mapBldX').value = b.x ?? 10;
    document.getElementById('mapBldY').value = b.y ?? 10;
    document.getElementById('mapBldW').value = b.w ?? 14;
    document.getElementById('mapBldH').value = b.h ?? 14;
    const title = document.getElementById('mapBldFormTitle');
    if (title) title.textContent = `編輯大樓「${b.name} (${b.code})」`;
    document.getElementById('mapBuildingForm')?.scrollIntoView({ behavior: 'smooth', block: 'center' });
}

async function saveAdminMapBuilding(e) {
    e.preventDefault();
    const origCode = (document.getElementById('mapBldOrigCode')?.value || '').trim();
    const payload = {
        code: (document.getElementById('mapBldCode')?.value || '').trim().toUpperCase(),
        name: (document.getElementById('mapBldName')?.value || '').trim(),
        floors: Number(document.getElementById('mapBldFloors')?.value || 1),
        basements: Number(document.getElementById('mapBldBasements')?.value || 0),
        hide_code: Boolean(document.getElementById('mapBldHideCode')?.checked),
        desc: (document.getElementById('mapBldDesc')?.value || '').trim(),
        x: Number(document.getElementById('mapBldX')?.value || 10),
        y: Number(document.getElementById('mapBldY')?.value || 10),
        w: Number(document.getElementById('mapBldW')?.value || 14),
        h: Number(document.getElementById('mapBldH')?.value || 14)
    };
    try {
        const res = await adminFetch(origCode ? `/api/admin/campus-map/buildings/${encodeURIComponent(origCode)}` : '/api/admin/campus-map/buildings', {
            method: origCode ? 'PUT' : 'POST',
            body: JSON.stringify(payload)
        });
        showAdminToast(res.message || '大樓資料已更新', 'success');
        resetAdminMapBuildingForm();
        await loadAdminCampusMap();
    } catch (err) { }
}

async function saveAdminMapGate(e) {
    e.preventDefault();
    const payload = {
        name: (document.getElementById('mapGateName')?.value || '').trim(),
        x: Number(document.getElementById('mapGateX')?.value ?? 50),
        y: Number(document.getElementById('mapGateY')?.value ?? 61)
    };
    try {
        const res = await adminFetch('/api/admin/campus-map/gate', {
            method: 'PUT',
            body: JSON.stringify(payload)
        });
        showAdminToast(res.message || '校門口位置已更新', 'success');
        await loadAdminCampusMap();
    } catch (err) { }
}

async function deleteAdminMapBuilding(code) {
    if (!confirm(`確定要刪除大樓「${code}」嗎？`)) return;
    try {
        const res = await adminFetch(`/api/admin/campus-map/buildings/${encodeURIComponent(code)}`, { method: 'DELETE' });
        showAdminToast(res.message || '已刪除大樓', 'success');
        await loadAdminCampusMap();
    } catch (err) { }
}

function renderAdminMapOffices() {
    const tbody = document.getElementById('adminMapOfficesBody');
    if (!tbody) return;
    const bMap = Object.fromEntries(_adminCampusMapCache.buildings.map(b => [b.code, b.name]));
    const fb = (document.getElementById('mapOfficeFilterBuilding')?.value || '').trim();
    const kw = (document.getElementById('mapOfficeSearch')?.value || '').trim().toLowerCase();
    const list = _adminCampusMapCache.offices.filter(o => {
        if (fb && o.building !== fb) return false;
        if (!kw) return true;
        return `${o.name || ''} ${o.location || ''} ${o.phone || ''} ${o.building || ''}`.toLowerCase().includes(kw);
    });
    tbody.innerHTML = list.length ? list.map(o => `
        <tr class="hover:bg-slate-50 transition">
            <td class="p-2.5 font-semibold text-slate-900">${escapeHtml(o.name)}</td>
            <td class="p-2.5 text-xs">${escapeHtml(bMap[o.building] || o.building)} (${escapeHtml(o.building)})${o.floor != null ? ` · ${_adminMapFloorLabel(Number(o.floor))}` : ''}</td>
            <td class="p-2.5 text-xs text-slate-600">${escapeHtml(o.location || '—')}</td>
            <td class="p-2.5 text-xs text-slate-600">${escapeHtml(o.phone || '—')}</td>
            <td class="p-2.5 text-center space-x-2 whitespace-nowrap">
                <button type="button" onclick="editAdminMapOffice(${o.id})" class="text-ukn-700 hover:underline text-xs font-semibold">編輯</button>
                <button type="button" onclick="deleteAdminMapOffice(${o.id})" class="text-rose-600 hover:underline text-xs font-semibold">刪除</button>
            </td>
        </tr>`).join('') : '<tr><td colspan="5" class="p-4 text-center text-slate-400">查無地圖處室</td></tr>';
}

function resetAdminMapOfficeForm() {
    document.getElementById('mapOfficeForm')?.reset();
    const idxEl = document.getElementById('mapOfficeIdx');
    if (idxEl) idxEl.value = '';
    const title = document.getElementById('mapOfficeFormTitle');
    if (title) title.textContent = '新增地圖行政處室';
}

function editAdminMapOffice(id) {
    const o = _adminCampusMapCache.offices.find(x => x.id === id);
    if (!o) return;
    document.getElementById('mapOfficeIdx').value = String(id);
    document.getElementById('mapOfficeName').value = o.name || '';
    document.getElementById('mapOfficeBuilding').value = o.building || '';
    const flEl = document.getElementById('mapOfficeFloor');
    if (flEl) flEl.value = o.floor != null ? String(o.floor) : '';
    document.getElementById('mapOfficeLocation').value = o.location || '';
    document.getElementById('mapOfficePhone').value = o.phone || '';
    const title = document.getElementById('mapOfficeFormTitle');
    if (title) title.textContent = `編輯地圖處室「${o.name}」`;
    document.getElementById('mapOfficeForm')?.scrollIntoView({ behavior: 'smooth', block: 'center' });
}

async function saveAdminMapOffice(e) {
    e.preventDefault();
    const officeIdStr = (document.getElementById('mapOfficeIdx')?.value || '').trim();
    const flRaw = (document.getElementById('mapOfficeFloor')?.value || '').trim();
    const payload = {
        name: (document.getElementById('mapOfficeName')?.value || '').trim(),
        building: document.getElementById('mapOfficeBuilding')?.value || '',
        floor: flRaw === '' ? null : Number(flRaw),
        location: (document.getElementById('mapOfficeLocation')?.value || '').trim(),
        phone: (document.getElementById('mapOfficePhone')?.value || '').trim()
    };
    try {
        const res = await adminFetch(officeIdStr !== '' ? `/api/admin/campus-map/offices/${officeIdStr}` : '/api/admin/campus-map/offices', {
            method: officeIdStr !== '' ? 'PUT' : 'POST',
            body: JSON.stringify(payload)
        });
        showAdminToast(res.message || '地圖處室資料已更新', 'success');
        resetAdminMapOfficeForm();
        await loadAdminCampusMap();
    } catch (err) { }
}

async function deleteAdminMapOffice(id) {
    const o = _adminCampusMapCache.offices.find(x => x.id === id);
    if (!confirm(`確定要刪除地圖處室「${o?.name || id}」嗎？`)) return;
    try {
        const res = await adminFetch(`/api/admin/campus-map/offices/${id}`, { method: 'DELETE' });
        showAdminToast(res.message || '已刪除地圖處室', 'success');
        await loadAdminCampusMap();
    } catch (err) { }
}
