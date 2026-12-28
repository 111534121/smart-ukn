'use strict';
(() => {
    const $ = id => document.getElementById(id);
    const esc = v => String(v ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
    let user, config, rows = [], selected = null;
    const active = c => ['待受理','處理中','待補件','重新送審'].includes(c.status);
    const option = (v, label = v, chosen = '') => `<option value="${esc(v)}" ${v === chosen ? 'selected' : ''}>${esc(label)}</option>`;
    const offices = chosen => config.offices.map(v => option(v, v, chosen)).join('');
    const lines = value => value.split('\n').map(s => s.trim()).filter(Boolean);
    let editSteps = [];
    async function api(url, opts = {}) {
        const response = await fetch(url, opts);
        let body;
        try { body = await response.json(); } catch { throw new Error('伺服器回應異常，請稍後重試'); }
        if (!response.ok || body.status === 'error') throw new Error(body.message || '操作失敗');
        return body;
    }
    function message(value, error = false) {
        $('message').textContent = value;
        $('message').className = value ? (error ? 'error' : 'success') : '';
    }
    async function busy(button, work) {
        button.disabled = true;
        try { await work(); } catch (e) { message(e.message, true); }
        finally { button.disabled = false; }
    }
    function renderList() {
        const search = $('search').value.trim().toLowerCase();
        const list = rows.filter(c => (!search || `${c.id} ${c.title} ${c.student_id} ${c.student_name}`.toLowerCase().includes(search))
            && (!$('status').value || c.status === $('status').value)
            && (!$('officeFilter').value || c.office === $('officeFilter').value)
            && (!$('mine').checked || c.assignee === user.username)
            && (!$('overdue').checked || c.overdue));
        $('caseList').innerHTML = list.length ? list.map(c => `<button class="case-row" type="button" data-case="${c.id}"><div><strong>#${c.id} · ${esc(c.title)}</strong><small>${esc(c.student_name)} · ${esc(c.student_id || c.applicant_username)} · ${esc(c.office)}<br>${c.workflow.length ? '目前步驟：'+esc(c.workflow[c.workflow_index].name)+' · ' : ''}承辦：${esc(c.assignee || '待分派')} · ${c.status === '待補件' ? '補件' : '辦理'}期限 ${esc(c.due_date)}</small></div><span class="badge ${c.overdue || c.status === '待補件' ? 'warn' : ''}">${esc(c.status)}${c.overdue ? ' · 逾期' : ''}</span></button>`).join('') : '<p class="muted">目前沒有符合條件的案件。</p>';
        renderOfficeInfo();
    }
    async function refresh() {
        const result = await api('/api/campus/admin-cases');
        rows = result.data;
        const stats = [['待處理', rows.filter(c => ['待受理','重新送審'].includes(c.status)).length],
            ['處理中', rows.filter(c => c.status === '處理中').length], ['待補件', rows.filter(c => c.status === '待補件').length],
            ['已逾期', rows.filter(c => c.overdue).length]];
        $('stats').innerHTML = stats.map(([name,n], i) => `<div class="stat ${i === 3 && n ? 'alert' : ''}">${name}<b>${n}<small> 件</small></b></div>`).join('');
        renderOfficeCards();
        renderList();
        if (selected) {
            if (rows.some(c => c.id === selected.id)) await openCase(selected.id, false);
            else { selected = null; $('detail').hidden = true; }
        }
    }
    async function openCase(id, focus = true) {
        selected = (await api(`/api/campus/admin-cases/${id}`)).data;
        const c = selected, staff = c.can_act;
        const step = c.workflow[c.workflow_index];
        const lastStep = !step || c.workflow_index === c.workflow.length - 1;
        const attachments = c.files.map(f => `<li><a href="/api/campus/admin-cases/${c.id}/files/${f.id}">${esc(f.name)}</a> <small>(${Math.ceil(f.size/1024)} KB)</small></li>`).join('');
        let controls = '';
        if (c.is_owner && c.status === '待補件') {
            controls = `<h3>補齊資料後重新送審</h3><form id="resubmitForm">${c.requirements.map(r => `<label class="check"><input type="checkbox" name="checked" value="${esc(r)}" required>${esc(r)}</label>`).join('')}<label>補件說明<textarea name="note" rows="3" maxlength="2000" required></textarea></label><label>補交附件<input type="file" name="files" multiple accept=".pdf,.jpg,.jpeg,.png,.docx,.xlsx,.txt"></label><p class="muted">最多 5 個，每個 10 MB。若要求補交文件，請確認已上傳再勾選完成。</p><button class="primary" type="submit">補件完成，重新送審</button></form>`;
        } else if (staff && active(c)) {
            controls = `<h3>辦理案件</h3><div class="actions">${['待受理','重新送審'].includes(c.status) ? '<button type="button" id="start" class="primary">受理並由我承辦</button>' : ''}</div>
            ${step && c.status === '處理中' ? `<div id="stepChecks" class="step-checks"><h3>本步驟檢核：${esc(step.name)}</h3>${step.checks.map(v => `<label class="check"><input type="checkbox" data-stage-check value="${esc(v)}">${esc(v)}</label>`).join('')}</div>` : ''}
            <form id="actionForm"><label>辦理動作<select name="action" id="action">${c.status !== '待補件' ? '<option value="supplement">要求補件</option>' : ''}<option value="assign">分派／轉交</option>${c.status === '處理中' ? (lastStep ? '<option value="complete">完成結案</option>' : '<option value="advance">完成本步驟，送下一關</option>') + '<option value="reject">退件結案</option>' : ''}</select></label>
            <div id="supplementFields"><label>應補資料（每行一項，最多 15 項）<textarea id="requirements" rows="3" maxlength="2264"></textarea></label><label>補件期限<input type="date" id="due" value="${esc(c.due_date)}"></label></div>
            <div id="assignFields" hidden class="formgrid"><label>承辦處室<select id="targetOffice">${offices(c.office)}</select></label><label>承辦人<select id="assignee"></select></label></div>
            <label>辦理原因／轉交說明／結案結果<textarea name="note" rows="3" maxlength="2000" required></textarea></label><button class="primary" type="submit">確認執行</button></form>`;
        }
        $('detail').hidden = false;
        $('detail').innerHTML = `<div class="sectionhead"><h2>#${c.id} · ${esc(c.title)}</h2><span class="badge">${esc(c.status)}</span></div><p class="muted">${esc(c.student_name)} · ${esc(c.student_id || c.applicant_username)}｜${esc(c.office)}｜承辦 ${esc(c.assignee || '待分派')}｜期限 ${esc(c.due_date)}</p>${step ? `<h3>${esc(c.kind)}${c.is_demo_workflow ? ' · 示範流程' : ''}</h3><ol class="workflow-track">${c.workflow.map((s,i) => `<li class="${i === c.workflow_index ? 'current' : ''}"><b>${i+1}. ${esc(s.name)}</b><small>${esc(s.office)}${i < c.workflow_index || c.status === '已完成' ? ' · 已完成' : i === c.workflow_index ? ' · 目前步驟' : ' · 待辦理'}</small></li>`).join('')}</ol>` : ''}<div class="prose">${esc(c.detail)}</div>${Object.keys(c.answers || {}).length ? '<h3>此申辦類型的必要欄位</h3><dl class="answer-list">'+Object.entries(c.answers).map(([k,v]) => `<div><dt>${esc(k)}</dt><dd>${esc(v)}</dd></div>`).join('')+'</dl>' : ''}${attachments ? `<h3>申請與補件附件</h3><ul>${attachments}</ul>` : ''}${c.requirements.length ? `<h3>最近一次應補資料</h3><ul>${c.requirements.map(r => `<li>${esc(r)}</li>`).join('')}</ul>` : ''}${controls}<h3>完整處理紀錄</h3><ol class="timeline">${[...c.history].reverse().map(h => `<li><strong>${esc(h.action)}</strong> · ${esc(h.actor)}<p class="prose">${esc(h.note || (h.action === '送出申請' ? '已送出申請' : '已更新案件狀態'))}</p><small>${esc(h.at)} · ${esc(h.office)} · ${esc(h.status)}${h.assignee ? ' · 承辦 '+esc(h.assignee) : ''}</small></li>`).join('')}</ol>`;
        $('start')?.addEventListener('click', e => busy(e.target, () => mutate({action:'start'})));
        $('action')?.addEventListener('change', updateAction);
        $('targetOffice')?.addEventListener('change', renderAssignees);
        if ($('actionForm')) { renderAssignees(); updateAction(); $('actionForm').addEventListener('submit', submitAction); }
        $('resubmitForm')?.addEventListener('submit', e => {
            e.preventDefault();
            const form = e.target;
            busy(form.querySelector('button'), async () => {
                const body = new FormData(form);
                body.set('action', 'resubmit'); body.set('revision', selected.revision);
                await mutate(body);
            });
        });
        if (focus) { $('detail').scrollIntoView({behavior:'smooth',block:'start'}); $('detail').focus({preventScroll:true}); }
    }
    function updateAction() {
        $('supplementFields').hidden = $('action').value !== 'supplement';
        $('assignFields').hidden = $('action').value !== 'assign';
        $('requirements').required = $('due').required = $('action').value === 'supplement';
    }
    function renderAssignees() {
        const names = config.accounts.filter(a => config.members[a.username] === $('targetOffice').value);
        $('assignee').innerHTML = option('', '交由該處室分派') + names.map(a => option(a.username, `${a.full_name} (${a.username})`, selected.assignee)).join('');
    }
    function submitAction(e) {
        e.preventDefault();
        const form = e.target, action = form.elements.action.value;
        const data = {action, note:form.elements.note.value};
        if (['advance', 'complete'].includes(action)) data.checked_steps = [...document.querySelectorAll('[data-stage-check]:checked')].map(el => el.value);
        if (action === 'supplement') Object.assign(data, {requirements:$('requirements').value.split('\n').map(s => s.trim()).filter(Boolean), due_date:$('due').value});
        if (action === 'assign') Object.assign(data, {office:$('targetOffice').value, assignee:$('assignee').value});
        busy(form.querySelector('button'), () => mutate(data));
    }
    async function mutate(data) {
        const opts = {method:'POST'};
        if (data instanceof FormData) opts.body = data;
        else { opts.headers = {'Content-Type':'application/json'}; opts.body = JSON.stringify({...data,revision:selected.revision}); }
        const result = await api(`/api/campus/admin-cases/${selected.id}`, opts);
        message(result.message);
        await refresh();
    }
    async function init() {
        const me = await api('/api/auth/me');
        if (!me.is_authenticated) throw new Error('請先返回校務首頁登入');
        user = me.user;
        config = await api('/api/campus/admin-cases/config');
        const teacher = user.role === '老師';  // 12/24：老師只開放設備報修，畫面比照學生只看自己的
        const student = user.role === '學生' || teacher;
        const isAdmin = ['管理員', '系統管理員'].includes(user.role);
        const dormStaff = (user.role === '住宿管理員' || (['教職員', '行政人員'].includes(user.role) && user.can_manage_dorm)) && config.office === '學生事務處／住宿管理';
        $('identity').textContent = `${user.full_name} · ${user.role}`;
        $('heading').textContent = teacher ? '我的報修' : student ? '我的行政申請' : isAdmin ? '全校處室工作台' : config.office ? config.office + '工作台' : '行政人員工作台';
        $('intro').textContent = teacher ? '教室、設備、公共空間壞了在這裡報修，總務處事務組受理、派工、驗收。' : student ? '送出申請、追蹤進度，補齊資料後直接重新送審。' : '先處理待辦，再把每一件申請穩穩往前推進。';
        $('scope').textContent = teacher ? '僅顯示自己送出的報修與處理紀錄。' : student ? '僅顯示自己的申請與處理紀錄。' : isAdmin ? '管理員可查看全處室案件。' : config.office ? `可查看 ${config.office} 案件與自己提出的申請。` : '尚未指定處室，請聯絡管理員設定後再重新整理。';
        $('newRequest').hidden = dormStaff; if (teacher && $('demoTools')) $('demoTools').hidden = true; if (teacher && $('officePortal')) $('officePortal').hidden = true; $('shortcuts').hidden = student || dormStaff; if ($('staffAdminLink')) $('staffAdminLink').hidden = student || dormStaff;
        const directStaff = ['行政人員', '內容管理人員', '處室承辦', '科助', '教職員'].includes(user.role) && !dormStaff;
        if (directStaff) {
            if ($('homeLink')) { $('homeLink').href = '/staff-admin'; $('homeLink').textContent = '返回行政人員後台'; }
            if ($('shortcutApprovals')) { $('shortcutApprovals').href = '/staff-admin#approvals'; $('shortcutApprovals').textContent = '請假、證照、申請表與獎助審核'; }
            if ($('shortcutDorm')) $('shortcutDorm').hidden = !user.can_manage_dorm;
        }
        $('mine').parentElement.hidden = student;
        $('kind').innerHTML = option('', '請選擇申請類別') + Object.entries(config.workflows).filter(([,v]) => teacher || v.roles.includes(user.role)).map(([k,v]) => option(k, `${v.office} · ${k}`)).join('');
        $('requestFields').innerHTML = ''; $('requestGuide').innerHTML = '';
        // 從校務首頁「校園報修」連過來：?kind=設備報修申請（事務組） → 直接打開新增申請並選好類別
        const presetKind = new URLSearchParams(location.search).get('kind');
        if (presetKind && config.workflows[presetKind] && !$('newRequest').hidden && [...$('kind').options].some(o => o.value === presetKind)) {
            $('kind').value = presetKind; $('newRequest').open = true; renderRequestFields();
            setTimeout(() => $('newRequest').scrollIntoView({ block: 'start' }), 0);
        }
        $('officeFilter').innerHTML = option('', '全部處室') + offices();
        if (!student && !isAdmin && config.office) $('officeFilter').value = config.office;
        $('officeSettings').hidden = !isAdmin;
        if (isAdmin) $('members').innerHTML = config.accounts.map(a => `<label>${esc(a.full_name)} (${esc(a.username)})<select data-member="${esc(a.username)}">${option('', '未指定處室')}${offices(config.members[a.username])}</select></label>`).join('');
        $('demoAccount').innerHTML = option('student1', '學生王小明：送件與補件') + option('staff1', '教務處：原有 staff1 帳號') + config.demo_accounts.map(a => option(a.username, a.office+'：'+a.username)).join('');
        updateDemoLogin();
        $('editOffice').innerHTML = offices();
        if (isAdmin) renderWorkflowChoices();
        await refresh();
    }
    function renderOfficeCards() {
        const ownOffice = user.role !== '學生' && !['管理員', '系統管理員'].includes(user.role) ? config.office : '';
        const available = ownOffice ? config.offices.filter(name => name === ownOffice) : config.offices;
        $('officeCards').innerHTML = available.map(name => {
            const pending = rows.filter(c => c.office === name && active(c)).length;
            const kinds = Object.values(config.workflows).filter(w => w.office === name).length;
            return `<button type="button" class="office-card ${$('officeFilter').value === name ? 'selected' : ''}" data-office="${esc(name)}"><b>${esc(name)}</b><small>${kinds} 種本單位申辦流程 · ${pending} 件可見待辦</small></button>`;
        }).join('');
    }
    function workflowSummary(name, w) {
        return `<article class="workflow-summary"><h3>${esc(name)} <span class="badge">示範</span></h3><p class="muted">應備資料：${w.documents.map(esc).join('、') || '依承辦說明'} · 每階段 ${w.days} 天</p><ol class="workflow-track">${w.steps.map((s,i) => `<li><b>${i+1}. ${esc(s.name)}</b><small>${esc(s.office)}</small></li>`).join('')}</ol></article>`;
    }
    function renderOfficeInfo() {
        const name = $('officeFilter').value;
        const list = Object.entries(config.workflows).filter(([,v]) => v.office === name);
        $('officeWorkflowInfo').innerHTML = name ? `<h3>${esc(name)} · 作業流程</h3>${list.length ? list.map(([k,v]) => workflowSummary(k,v)).join('') : '<p class="muted">尚無申辦流程，請由管理員新增。</p>'}` : '<p class="muted">選擇單位可查看該單位的申辦項目、應備資料與作業步驟。</p>';
    }
    // 全校報修 (12/24)：「設備位置」改成選地點類型、大樓、樓層、教室／空間 (資料來自校園地圖)，組成一行文字存進同一個欄位，流程不變
    const WHERE_FIELD = '設備位置';
    const WHERE_TYPES = ['教室', '實驗室／電腦教室', '辦公室／處室', '公共空間（走廊、廁所、樓梯、電梯）', '戶外／校園設施', '宿舍'];
    let mapInfo = null;
    async function loadMapInfo() {
        if (mapInfo) return mapInfo;
        const r = await api('/api/campus/map');
        mapInfo = { buildings: (r.buildings || []).filter(b => b.floors), spaces: [...(r.rooms || []).map(x => ({ building: x.building, floor: x.floor, name: x.room_id || x.name })), ...(r.spaces || []).map(x => ({ building: x.building, floor: x.floor, name: x.code || x.name }))] };
        return mapInfo;
    }
    function floorLabel(n) { return n < 0 ? `B${-n}` : `${n}F`; }
    function whereFieldHtml() {
        return `<fieldset class="repair-where" data-where><legend>${esc(WHERE_FIELD)}（選大樓、樓層，再填教室或位置）</legend><div class="formgrid">
            <label>地點類型<select data-where-type>${WHERE_TYPES.map(t => option(t, t)).join('')}</select></label>
            <label>大樓<select data-where-building required><option value="">讀取校園地圖…</option></select></label>
            <label>樓層<select data-where-floor required><option value="">先選大樓</option></select></label>
            <label>教室／位置<input data-where-room list="repairRoomList" maxlength="60" required placeholder="例：C3080、2 樓男廁、電梯口"></label>
            </div><datalist id="repairRoomList"></datalist><input type="hidden" data-answer="${esc(WHERE_FIELD)}">
            <p class="muted" data-where-preview>還沒選地點</p><a data-where-map href="/#map" target="_blank" rel="noopener" hidden>在校園地圖上看這個位置 ↗</a></fieldset>`;
    }
    async function setupWherePicker() {
        const box = document.querySelector('[data-where]');
        if (!box) return;
        const q = sel => box.querySelector(sel);
        try { await loadMapInfo(); } catch { q('[data-where-building]').outerHTML = '<input data-where-building required placeholder="校園地圖讀不到，請直接填大樓">'; }
        if (mapInfo && q('select[data-where-building]')) q('[data-where-building]').innerHTML = option('', '請選擇大樓') + mapInfo.buildings.map(b => option(b.code, `${b.name}（${b.code}）`)).join('');
        const refreshFloors = () => {
            const b = mapInfo?.buildings.find(x => x.code === q('[data-where-building]').value);
            const floors = b ? [...Array(b.basements || 0).keys()].map(i => -(b.basements - i)).concat([...Array(b.floors).keys()].map(i => i + 1)) : [];
            q('[data-where-floor]').innerHTML = b ? option('', '請選擇樓層') + floors.map(n => option(String(n), floorLabel(n))).join('') : option('', '先選大樓');
        };
        const compose = () => {
            const code = q('[data-where-building]').value, b = mapInfo?.buildings.find(x => x.code === code);
            const floor = q('[data-where-floor]').value, room = q('[data-where-room]').value.trim();
            const rooms = (mapInfo?.spaces || []).filter(x => x.building === code && String(x.floor) === floor && x.name);
            $('repairRoomList').innerHTML = [...new Set(rooms.map(x => x.name))].map(n => `<option value="${esc(n)}">`).join('');
            const text = code && floor && room ? `${b ? b.name + '（' + code + '）' : code} ${floorLabel(Number(floor))} ${room}｜${q('[data-where-type]').value}` : '';
            q('[data-answer]').value = text;
            q('[data-where-preview]').textContent = text ? '會送出：' + text : '還沒選完地點';
            const link = q('[data-where-map]');
            link.hidden = !code;
            link.href = '/?map=' + encodeURIComponent(/^[A-Z]+\d/.test(room) ? room : code);
        };
        q('[data-where-building]').addEventListener('change', () => { refreshFloors(); compose(); });
        box.addEventListener('input', compose); box.addEventListener('change', compose);
        compose();
    }
    function renderRequestFields() {
        const spec = config.workflows[$('kind').value];
        $('requestFields').innerHTML = spec ? spec.fields.map(f => f === WHERE_FIELD ? whereFieldHtml() : `<label>${esc(f)}<input data-answer="${esc(f)}" maxlength="1000" required></label>`).join('') : '';
        $('requestGuide').innerHTML = spec ? workflowSummary($('kind').value, spec) : '';
        setupWherePicker();
    }
    function updateDemoLogin() { $('demoLogin').href = '/login?demo=' + encodeURIComponent($('demoAccount').value); }
    function renderWorkflowChoices() {
        const list = Object.entries(config.workflows).filter(([,v]) => v.office === $('editOffice').value);
        const first = list[0]?.[0] || '';
        $('editWorkflow').innerHTML = list.map(([name]) => option(name, name, first)).join('') + option('', '＋ 新增申辦流程', first);
        loadWorkflowEditor();
    }
    function loadWorkflowEditor() {
        const w = config.workflows[$('editWorkflow').value];
        $('workflowName').value = w ? $('editWorkflow').value : '';
        $('workflowRoles').value = w ? (w.roles.includes('學生') ? ((w.roles.includes('教職員') || w.roles.includes('行政人員')) ? 'all' : 'student') : 'staff') : 'all';
        $('workflowDays').value = w?.days || 7;
        $('workflowFields').value = (w?.fields || []).join('\n');
        $('workflowDocuments').value = (w?.documents || []).join('\n');
        editSteps = w ? JSON.parse(JSON.stringify(w.steps)) : [{name:'資料檢核',office:$('editOffice').value,checks:['確認申請資料完整']}];
        renderStepsEditor();
    }
    function readStepsEditor() {
        return [...document.querySelectorAll('[data-edit-step]')].map(el => ({
            name:el.querySelector('[data-step-name]').value.trim(), office:el.querySelector('[data-step-office]').value,
            checks:lines(el.querySelector('[data-step-checks]').value)}));
    }
    function renderStepsEditor() {
        $('workflowSteps').innerHTML = editSteps.map((s,i) => `<fieldset data-edit-step="${i}"><legend>步驟 ${i+1}</legend><div class="formgrid"><label>步驟名稱<input data-step-name maxlength="80" value="${esc(s.name)}" required></label><label>此步驟承辦處室<select data-step-office>${offices(s.office)}</select></label></div><label>必須完成的檢核事項（每行一項）<textarea data-step-checks rows="2" required>${esc(s.checks.join('\n'))}</textarea></label><button type="button" data-remove-step="${i}">移除此步驟</button></fieldset>`).join('');
    }
    $('officeCards').addEventListener('click', e => {
        const button = e.target.closest('[data-office]');
        if (!button) return;
        $('officeFilter').value = button.dataset.office;
        $('status').value = ''; $('search').value = ''; $('mine').checked = false; $('overdue').checked = false;
        renderOfficeCards(); renderList();
    });
    $('kind').addEventListener('change', renderRequestFields);
    $('demoAccount').addEventListener('change', updateDemoLogin);
    $('editOffice').addEventListener('change', renderWorkflowChoices);
    $('editWorkflow').addEventListener('change', loadWorkflowEditor);
    $('addStep').addEventListener('click', () => { editSteps = readStepsEditor(); editSteps.push({name:'',office:$('editOffice').value,checks:[]}); renderStepsEditor(); });
    $('workflowSteps').addEventListener('click', e => {
        const button = e.target.closest('[data-remove-step]');
        if (!button) return;
        editSteps = readStepsEditor(); editSteps.splice(Number(button.dataset.removeStep),1); renderStepsEditor();
    });
    async function updateConfig(body) {
        await api('/api/campus/admin-cases/config', {method:'PUT',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)});
        await init();
    }
    $('addOfficeForm').addEventListener('submit', e => {
        e.preventDefault();
        busy(e.target.querySelector('button'), async () => {
            const name = $('newOfficeName').value.trim();
            if (config.offices.includes(name)) throw new Error('此處室已存在');
            await updateConfig({offices:[...config.offices,name]}); $('newOfficeName').value = ''; message('已新增處室，可接著編修該處室的流程');
        });
    });
    $('workflowForm').addEventListener('submit', e => {
        e.preventDefault();
        busy(e.target.querySelector('button[type="submit"]'), async () => {
            const role = $('workflowRoles').value;
            const office = $('editOffice').value;
            await updateConfig({workflow_name:$('workflowName').value.trim(), workflow:{office, fields:lines($('workflowFields').value),
                documents:lines($('workflowDocuments').value), days:Number($('workflowDays').value), steps:readStepsEditor(),
                roles:role === 'all' ? ['學生','行政人員','管理員','系統管理員'] : role === 'student' ? ['學生'] : ['行政人員','管理員','系統管理員']}});
            $('editOffice').value = office; renderWorkflowChoices(); message('此處室流程已儲存；已送件案件保留原有步驟');
        });
    });
    $('refresh').addEventListener('click', e => busy(e.target, async () => { message(''); await init(); }));
    $('officeFilter').addEventListener('input', renderOfficeCards);
    ['search','status','officeFilter','mine','overdue'].forEach(id => $(id).addEventListener('input', renderList));
    $('caseList').addEventListener('click', e => {
        const button = e.target.closest('[data-case]');
        if (button) busy(button, () => openCase(Number(button.dataset.case)));
    });
    $('createForm').addEventListener('submit', e => {
        e.preventDefault();
        const form = e.target;
        busy(form.querySelector('button'), async () => {
            const body = new FormData(form), answers = {};
            document.querySelectorAll('[data-answer]').forEach(el => { answers[el.dataset.answer] = el.value; });
            if (document.querySelector('[data-where]') && !answers[WHERE_FIELD]) throw new Error('請選好大樓、樓層並填教室或位置');
            body.set('answers',JSON.stringify(answers));
            const result = await api('/api/campus/admin-cases', {method:'POST', body});
            form.reset(); renderRequestFields(); message(result.message); await refresh(); await openCase(result.data.id);
        });
    });
    $('settingsForm').addEventListener('submit', e => {
        e.preventDefault();
        busy(e.target.querySelector('button'), async () => {
            const members = {};
            document.querySelectorAll('[data-member]').forEach(el => {if (el.value) members[el.dataset.member] = el.value;});
            await api('/api/campus/admin-cases/config', {method:'PUT', headers:{'Content-Type':'application/json'},body:JSON.stringify({members})});
            message('處室分工已儲存'); await init();
        });
    });
    window.workbenchLogout = async function() {
        if (!confirm('確定要登出並返回登入頁面嗎？')) return;
        try { await fetch('/api/auth/logout', { method: 'POST' }); } catch(e){}
        window.location.href = '/login';
    };
    init().catch(e => { $('caseList').textContent = '無法讀取案件，請確認登入身分後重試。'; message(e.message, true); });
})();
