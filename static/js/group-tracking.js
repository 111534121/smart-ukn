let groupStage=''
function groupTracking(root,result){
  const real=result.data, examples=result.examples||[]
  const stages={proposal:'題目初審',recheck:'初審複評',midterm:'期中審查',final:'期末審查'}
  if(!groupStage)groupStage=real.some(t=>t.stage.status!=='未開放')?'midterm':'proposal'
  root.innerHTML=`<div class="row"><h2 class="ukn-title">分組繳交進度</h2>
    <button class="ml-auto" onclick="go(6)">重新整理</button><button onclick="editMidtermDates()">期限設定</button></div>
    <div class="row gt-tabs">${Object.entries(stages).map(([k,n])=>`<button data-key="${k}">${n}</button>`).join('')}</div>
    <div class="gt-deadline"></div>
    <div class="row"><select aria-label="繳交狀態"><option>全部</option><option>已繳交</option><option>未繳交</option><option>待補件</option><option>未開放</option></select>
    <input type="search" placeholder="搜尋組名、組員、學號或題目" aria-label="搜尋專題分組">
    <button class="primary gt-send">傳送剩餘時間</button></div>
    <p class="gt-summary"></p>
    <div class="gt-scroll"><table><thead><tr><th>組別與組員</th><th>題目與指導老師</th><th>繳交狀態</th><th>表單與附件</th><th>提醒組員</th></tr></thead><tbody></tbody></table></div>`
  const find=q=>root.querySelector(q)
  const filter=find('select'),search=find('input'),send=find('.gt-send')
  const sample=!real.length&&examples.length>0
  const teams=sample?examples:real
  function draw(){
    const key=groupStage, cfg=result.settings
    for(const b of root.querySelectorAll('[data-key]'))b.setAttribute('aria-pressed',String(b.dataset.key===key))
    const due=key==='midterm'?cfg.due:result.stage_dates[key]
    const deadline=d=>d?esc(d)+' 23:59　'+projectCountdown(d):'未設定截止日'
    find('.gt-deadline').innerHTML=`<div>${stages[key]}截止　${deadline(due)}</div>
      ${key==='midterm'?`<div>補件截止　${cfg.allow_resubmit?deadline(cfg.correction||due):'未開放'}</div>`:''}
      <small>台灣時間 · ${sample?'目前沒有正式分組，以下為唯讀範例，不發送通知。':due?'送出前會先列出收件人和提醒內容。':'設定期限後可傳送剩餘時間。'}</small>`
    const rows=[]
    for(const t of teams){
      const s=t.submissions[key]
      if(!s||s.status==='不需複評'||key==='recheck'&&s.status==='未開放')continue
      const topic=s.topic||t.topic||'尚未定題'
      const state=s.status==='已退回'?'待補件':s.status==='未開放'?'未開放':s.submitted_at?'已繳交':'未繳交'
      if(filter.value!=='全部'&&filter.value!==state)continue
      if(![t.name,topic,t.advisor,...t.members.flatMap(m=>[m.name,m.student_id])].join(' ').toLowerCase().includes(search.value.trim().toLowerCase()))continue
      rows.push({t,s,state,topic})
    }
    const ids=rows.filter(r=>r.s.can_notify).map(r=>r.t.id)
    send.disabled=!ids.length
    send.textContent='傳送剩餘時間（'+ids.length+' 組）'
    send.onclick=()=>previewReminders(ids,key)
    find('.gt-summary').textContent=(sample?'範例 · ':'')+'共 '+rows.length+' 組　'+['已繳交','未繳交','待補件','未開放'].map(v=>v+' '+rows.filter(r=>r.state===v).length).join('　')
    find('tbody').innerHTML=rows.map(({t,s,state,topic})=>{
      const form=key==='midterm'&&t.stage?.form?`<a target="_blank" rel="noopener" href="/projects/${Number(t.id)}/midterm/${t.stage.versions.length+1}">開啟申請表 ↗</a>`:''
      const files=s.files.map(f=>`<a href="${esc(f.url)}" target="_blank" rel="noopener">${esc(f.label)} ↗</a>`).join('')
      return `<tr><td><strong>${esc(t.name)}</strong>${t.members.map(m=>`<small>${esc(m.name)} · ${esc(m.student_id)}</small>`).join('')}</td>
        <td>${esc(topic)}<small>${esc(t.advisor)} 老師</small></td>
        <td><span data-state="${state}">${state}</span><small>${esc(s.status)}</small><small>${esc(s.submitted_at||'')}</small></td>
        <td>${form||files?form+files:'尚無表單'}</td>
        <td>${s.can_notify?`<button data-notice="${Number(t.id)}">${projectRemaining(s.due)==='已逾期'?'提醒逾期':'提醒組員'}</button>`:esc(s.reason||'—')}${s.last?.at?'<small>上次 '+esc(s.last.at)+'</small>':''}</td></tr>`
    }).join('')||'<tr><td colspan="5">目前沒有符合的組別。</td></tr>'
    for(const b of root.querySelectorAll('[data-notice]'))b.onclick=()=>previewReminders([Number(b.dataset.notice)],key)
  }
  for(const b of root.querySelectorAll('[data-key]'))b.onclick=()=>{groupStage=b.dataset.key;filter.value='全部';draw()}
  filter.onchange=search.oninput=draw
  draw()
}
