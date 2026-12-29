let midtermDates = {};
let midtermAuto = {}, midtermResubmitDays = 7;  // 12/29：系統依學期週次自動算的截止日；退回後自動給幾天補件
let midtermProxy = false;  // 科主任沒有帳號時，科辦可代簽主任關卡 (後端 /api/projects/midterms 回 proxy)
function midtermStatus(s) {
    if(s.paper) return '紙本已收件';
    if(s.office_approved) return '待收紙本';
    return ({'未開放':'前置未完成','待送件':'尚未送件','審查中':'待老師簽核','已退回':'待補件'})[s.status] || s.status;
}
async function officeRequest(path,body,method='POST'){
    const response=await fetch('/api/projects/midterms'+path,{
        method,headers:{'Content-Type':'application/json'},body:JSON.stringify(body),cache:'no-store'
    });
    const result=await response.json();
    if(!response.ok)throw Error(result.message||'請重新登入');
    return result;
}
function saveDialog(task) {
    const button=$('#save');
    button.disabled=true;
    task().then(r=>go(6,r.message||'已儲存專題期限')).catch(e=>{
        if($('#trackingError'))$('#trackingError').textContent=e.message;
    }).finally(()=>{button.disabled=false});
    return false;
}
function editMidtermDates(){
    const cfg=midtermDates;
    const dates=[['opens','開放送件'],['due','申請截止'],['correction','補件截止']];
    const toggles=[['allow_resubmit','允許退件後補件重送'],['allow_late','允許逾期送件（含補件）'],['three_days','截止前 3 天提醒'],['one_day','截止前 1 天提醒']];
    const extra=[['proposal','題目初審'],['recheck','初審複評'],['final','期末審查']];
    popup('專題繳交期限設定',`
        <p class="rounded bg-emerald-50 p-3 text-sm text-emerald-900">✅ 期限已由系統自動排定，不用手動上傳日期：各階段截止日依學期週次自動計算；老師或科助退回時，系統自動給組員 ${midtermResubmitDays} 天補件並提醒。只有要改日期時才需要在下面填，留空＝系統自動。</p>
        <strong>各階段繳交截止日</strong>
        <small>截止時間為台灣時間 23:59，系統自動的期限逾期仍可繳交 (會標逾期)。</small>
        ${extra.map(([key,label])=>`<label>${label}　<small>系統自動：${esc(midtermAuto[key]||'—')}</small><input type="date" name="${key}" value="${esc(cfg[key]||'')}"></label>`).join('')}
        <strong>期中審查</strong>
        <small>套用全部期中組別，截止日當天仍可送件。補件截止留空＝退回後自動 ${midtermResubmitDays} 天。</small>
        ${dates.map(([key,label])=>`<label>${label}　<small>系統自動：${esc(key==='due'?(midtermAuto.midterm||'—'):key==='correction'?'退回後 '+midtermResubmitDays+' 天':'不限')}</small><input type="date" name="${key}" value="${esc(cfg[key])}"></label>`).join('')}
        ${toggles.map(([key,label])=>`<label><input style="display:inline;width:auto" type="checkbox" name="${key}" ${cfg[key]?'checked':''}> ${label}</label>`).join('')}
        <small>提醒只在未繳或待補件組員的站內通知中心顯示。</small>
        <p id="trackingError" role="alert" class="text-rose-700"></p>`,()=>{
        const fields=$('dialog form').elements;
        const body={revision:cfg.revision};
        for(const [key] of [...dates,...extra])body[key]=fields[key].value;
        for(const [key] of toggles)body[key]=fields[key].checked;
        return saveDialog(()=>officeRequest('/settings',body,'PUT'));
    },'儲存設定');
}
async function previewReminders(ids,stage){
    try{
        const {data}=await officeRequest('/reminders',{action:'preview',ids,stage});
        if(page!==6||modal.open)return;
        popup('確認催繳對象',`<p>共 ${data.items.length} 組，依各組進度發送站內通知。</p>
          ${data.items.map(r=>`<div class="my-3 border rounded p-3"><strong>${esc(r.name)}</strong>
          <p>收件人　${esc(r.people.join('、'))}</p><p class="mt-2 text-slate-600">${esc(r.text)}</p>
          ${r.last?`<small>上次提醒　${esc(r.last.at)}</small>`:''}</div>`).join('')}
          <p id="trackingError" role="alert" class="text-rose-700"></p>`,
          ()=>saveDialog(()=>officeRequest('/reminders',{action:'send',ids,stage,key:data.key})),'確認發送');
    }catch(e){$('#msg').textContent=e.message}
}
function progressNote(t){
    const s=t.stage;
    if(s.status==='未開放')return t.advisor_status==='已確認'?'題目初審 · '+t.proposal_status:'指導邀請 · '+t.advisor_status;
    if(['待送件','已退回'].includes(s.status)){
        return s.window.reason || (s.window.late?'逾期可補交':s.window.due?'截止 '+s.window.due:'未設截止日');
    }
    return s.submitted_at?'第 '+(s.versions.length+1)+' 版 · '+s.submitted_at:'';
}
async function loadMidterms(initial=false){
    const box=initial?null:document.querySelector('#view section');
    if(box)box.textContent='正在取得專題案件…';
    try{
        const result=await officeRequest('',undefined,'GET');
        if(box&&!box.isConnected)return;
        midtermDates=result.settings;
        midtermAuto=result.auto_dates||{};
        midtermResubmitDays=result.resubmit_days||7;
        midtermProxy=!!result.proxy;
        projects.splice(0,projects.length,...result.data);
        if(!box)return;
        const cfg=midtermDates;
        const statuses=['全部','前置未完成','尚未送件','待老師簽核','待科助審查','待科主任複審','待補件','已核准','待收紙本','紙本已收件'];
        const match=(t,label)=>label==='全部'||(label==='已核准'?t.stage.status==='已通過':midtermStatus(t.stage)===label);
        const count=label=>projects.filter(t=>match(t,label)).length;
        box.innerHTML=`<div id="groupTracking"></div><div class="row"><h2 class="ukn-title">專題期中審查</h2>
          <button class="ml-auto" onclick="go(6)">重新整理</button><button onclick="editMidtermDates()">期限設定（已自動排定）</button></div>
          <div class="my-4 rounded bg-slate-50 p-3 text-sm text-slate-700">
             開放　${cfg.opens||'不限'}　｜　申請截止　${cfg.due||(midtermAuto.midterm||'—')+'（系統自動）'}　｜　補件截止　${cfg.allow_resubmit?(cfg.correction||'退回後自動 '+midtermResubmitDays+' 天'):'未開放'}
             ${cfg.allow_late?'　· 允許逾期':''}
          </div>
          <div class="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-5 gap-2 mb-3" id="projectStats">
           ${statuses.map(label=>`<button class="text-left text-sm" data-stage="${label}">${label}<strong class="block text-xl">${count(label)} 組</strong></button>`).join('')}
          </div>
          <small>統計可操作的期中案件。已核准包含待收紙本及紙本已收件。</small>
          <div class="row my-4">${select('midtermFilter',statuses)}
            <input type="search" placeholder="組名、題目、學號、組員或老師" class="flex-1 min-w-0" aria-label="搜尋期中案件">
            <button class="primary" id="bulkReminder">一鍵催繳</button>
          </div>
          <small id="batchHint" class="mb-3"></small>
          <div id="midtermRows" class="space-y-3"></div>`;
        const filter=box.querySelector('select'),search=box.querySelector('input');
        filter.setAttribute('aria-label','篩選期中階段');
        const stats=box.querySelectorAll('[data-stage]');
        for(const el of stats)el.onclick=()=>{filter.value=el.dataset.stage;draw()};
        function draw(){
            for(const el of stats)el.setAttribute('aria-pressed',String(el.dataset.stage===filter.value));
            const matches=projects.filter(t=>match(t,filter.value)
                && [t.topic,t.name,t.advisor,...t.members.flatMap(m=>[m.name,m.student_id])].join(' ').toLowerCase().includes(search.value.trim().toLowerCase()));
            matches.sort((a,b)=>Number(b.stage.status==='待科助審查')-Number(a.stage.status==='待科助審查') || b.stage.submitted_at.localeCompare(a.stage.submitted_at));
            const ids=matches.filter(t=>t.remindable).map(t=>t.id);
            const batch=box.querySelector('#bulkReminder');
            batch.disabled=!ids.length;
            batch.textContent='一鍵催繳（'+ids.length+' 組）';
            batch.onclick=()=>previewReminders(ids);
            box.querySelector('#batchHint').textContent='顯示 '+matches.length+' 組 · 催繳僅針對篩選結果，發送前可確認收件人。';
            box.querySelector('#midtermRows').innerHTML=matches.map(t=>`<article class="rounded border">
              <div class="row p-3 bg-slate-50"><span class="font-bold text-ukn-800">${esc(t.name)} · ${esc(t.topic||'尚未定題')}</span>
              <em>${esc(midtermStatus(t.stage))}</em><span>${esc(t.advisor)} 老師</span>
              ${t.remindable?btn('提醒','previewReminders(['+Number(t.id)+'])','ml-auto'):''}</div>
              <div class="px-3">${window.directorSteps?.('project',t.stage.status)||''}</div>
              <div class="px-3 py-2 text-sm">${esc(progressNote(t))}　${t.last_notice.at?'上次提醒 '+esc(t.last_notice.at):''}</div>
              <details class="px-3 pb-3" ${matches.length===1?'open':''}><summary class="cursor-pointer text-ukn-800">查看組員與審查明細</summary>${midtermCard(t)}</details>
            </article>`).join('')||'<p class="py-5 text-center text-slate-500">目前沒有符合的專題組別</p>';
        }
        groupTracking(box.querySelector('#groupTracking'),result);
        filter.onchange=search.oninput=draw;
        draw();
    }catch(e){
        if(box)box.textContent='無法取得案件，請重新整理。'+e.message;
        else throw e;
    }
}
function midtermCard(t){
    const s=t.stage, version=s.versions.length+1;
    const links=files=>files.map(f=>`<a class="block text-ukn-800 underline break-all" href="${esc(f.url)}" target="_blank" rel="noopener">${esc(f.label)} · ${esc(f.name)} ↗</a>`).join('');
    let actions=s.status==='待科助審查'
        ?btn('退回補件',`officeAction(${t.id},'reject')`)+btn('簽名送主任複審',`officeAction(${t.id},'approve')`,'primary')
        :s.status==='待科主任複審'&&midtermProxy  // 科主任沒有帳號 → 科辦代簽主任關卡
        ?btn('退回補件',`officeAction(${t.id},'reject')`)+btn('代科主任簽核',`officeAction(${t.id},'proxy')`,'primary')
        :s.office_approved&&!s.paper?btn('登記紙本收件',`officeAction(${t.id},'receive')`,'primary'):'';
    return `<article class="rounded border p-4 space-y-3 break-words">
      <div class="row"><h3 class="font-bold text-base text-ukn-800">#${t.id}　${esc(t.name)} · ${esc(t.topic||'尚未定題')}</h3><em>${esc(midtermStatus(s))}</em></div>
      <p>指導老師　${esc(t.advisor)}　｜　${t.members.map(m=>esc(m.name)+'（'+esc(m.student_id)+'）').join('、')}</p>
      ${t.submitted?`${MidtermForm.links(t.id,s)}<div class="bg-slate-50 rounded p-3"><small>第 ${version} 版 · ${esc(s.submitted_at)}</small>${links(s.files)}</div>
      <details><summary class="cursor-pointer text-ukn-800">送審歷程與舊版附件</summary>
      ${s.reviews.map(r=>`<p class="py-2 border-b"><small>${esc(r.at)} · ${esc(r.by)}</small>${esc(r.action)}　${esc(r.comment||'')}</p>`).join('')}
      ${s.versions.map((v,i)=>`<div class="my-2">第 ${i+1} 版 · ${esc(v.at)}${links(v.files)}</div>`).join('')}</details>
      ${s.paper?`<p>紙本收件人　${esc(s.paper.by)} · ${esc(s.paper.at)}　${esc(s.paper.note)}</p>`:''}
      <div class="row">${Interaction.threadButton('project',t.id,t.thread,t.name)}${actions}</div>`:'<small>尚未收到期中送件</small>'}
    </article>`;
}
function officeAction(id,action){
    const t=projects.find(x=>x.id===id);
    if(action==='approve')return MidtermReview.open(t,false,()=>go(6,midtermProxy?'已送主任關卡（主任沒有帳號，請接著代簽）':'已送主任複審'));
    if(action==='proxy')return MidtermReview.open(t,'proxy',()=>go(6,'已代科主任簽核，待繳紙本'));
    const label={approve:'核准期中審查',reject:'退回補件',receive:'確認現場紙本收件'}[action];
    const required=action==='reject';
    popup(label,`<p>${esc(t.name)} · ${esc(t.topic)}（第 ${t.stage.versions.length+1} 版）</p>
        ${action==='receive'?'<label><input style="display:inline;width:auto" type="checkbox" required> 已確認簡報紙本 3 份</label><label><input style="display:inline;width:auto" type="checkbox" required> 已確認書面報告 1 份</label>':''}
        <label>${required?'退件原因（必填）':'備註（選填）'}<textarea id="officeNote" maxlength="500" ${required?'required':''}></textarea></label>
        <p role="alert" id="officeError" class="text-rose-700"></p>`,()=>{
        const comment=$('#officeNote').value.trim();
        if(required&&!comment){$('#officeError').textContent='請填寫退件原因';return false}
        const save=$('#save');
        save.disabled=true;
        fetch('/api/projects/teams/'+id+'/midterm/office',{
            method:'POST',headers:{'Content-Type':'application/json'},
            body:JSON.stringify({action,comment,...(action==='receive'?{slides:3,reports:1}:{}),version:t.stage.versions.length+1})
        }).then(r=>r.json()).then(result=>{
            if(result.status!=='success')throw Error(result.message);
            go(6,result.message);
        }).catch(e=>{if($('#officeError'))$('#officeError').textContent=e.message})
          .finally(()=>{save.disabled=false});
        return false;
    },label);
}
window.onInteractionChanged=kind=>{if(kind==='project'&&page===6)loadMidterms()};
