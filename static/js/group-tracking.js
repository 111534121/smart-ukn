let groupStage='', trackedGroup=''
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
    <div class="gt-progress"></div>
    <p class="gt-summary"></p>
    <div class="gt-scroll"><table><thead><tr><th>組別與組員</th><th>題目與指導老師</th><th>繳交狀態</th><th>表單與附件</th><th>提醒組員</th></tr></thead><tbody></tbody></table></div>`
  const find=q=>root.querySelector(q)
  const filter=find('select[aria-label="繳交狀態"]'),search=find('input'),send=find('.gt-send')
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
      return `<tr data-team="${Number(t.id)}"><td><button class="gt-choose" title="查看辦理步驟">${esc(t.name)} ›</button>${t.members.map(m=>`<small>${esc(m.name)} · ${esc(m.student_id)}</small>`).join('')}</td>
        <td>${esc(topic)}<small>${esc(t.advisor)} 老師</small></td>
        <td><span data-state="${state}">${state}</span><small>${esc(s.status)}</small><small>${esc(s.submitted_at||'')}</small></td>
        <td>${form||files?form+files:'尚無表單'}</td>
        <td>${s.can_notify?`<button data-notice="${Number(t.id)}">${projectRemaining(s.due)==='已逾期'?'提醒逾期':'提醒組員'}</button>`:esc(s.reason||'—')}${s.last?.at?'<small>上次 '+esc(s.last.at)+'</small>':''}</td></tr>`
    }).join('')||'<tr><td colspan="5">目前沒有符合的組別。</td></tr>'
    const progress=find('.gt-progress')
    progress.hidden=!rows.length
    function choose(id){
      if(!rows.length)return
      const {t,s,topic}=rows.find(r=>String(r.t.id)===id)||rows[0]
      trackedGroup=String(t.id)
      progress.innerHTML=`<div class="row"><strong>辦理步驟</strong>
        <select aria-label="查看組別進度">${rows.map(r=>`<option value="${Number(r.t.id)}" ${r.t===t?'selected':''}>${esc(r.t.name)}</option>`).join('')}</select>
        <span>${esc(topic)}</span></div>
        ${groupSteps(t,s,key)}
        <div class="gt-foot"><span>${t.members.map(m=>esc(m.name)).join('、')}</span>
        <span>${esc(s.reason||'')}</span></div>`
      const track=progress.querySelector('.gt-track')
      const focus=track.querySelector('[aria-current]')||track.lastElementChild
      track.scrollLeft=focus.getBoundingClientRect().left-track.getBoundingClientRect().left-(track.clientWidth-focus.clientWidth)/2
      progress.querySelector('select').onchange=e=>choose(e.target.value)
      for(const row of root.querySelectorAll('[data-team]')){
        const chosen=row.dataset.team===trackedGroup
        row.classList.toggle('gt-selected',chosen)
        row.querySelector('button').setAttribute('aria-pressed',String(chosen))
      }
    }
    choose(trackedGroup)
    for(const row of root.querySelectorAll('[data-team]'))row.querySelector('.gt-choose').onclick=()=>{
      choose(row.dataset.team)
      progress.scrollIntoView({block:'nearest'})
    }
    for(const b of root.querySelectorAll('[data-notice]'))b.onclick=()=>previewReminders([Number(b.dataset.notice)],key)
  }
  for(const b of root.querySelectorAll('[data-key]'))b.onclick=()=>{groupStage=b.dataset.key;filter.value='全部';draw()}
  filter.onchange=search.oninput=draw
  draw()
}

function groupSteps(team,stage,key){
  const mid=key==='midterm', status=stage.status
  const steps=[['👥','組成專題小組'],['📤','組員繳交表單'],['👩‍🏫','指導老師審查']]
  if(mid&&(status!=='已通過'||team.stage?.office_approved))steps.push(['📝','科助初審'],['🏫','科主任複審'],['📚','紙本收件'])
  const returned=status==='已退回', failed=status==='未通過'
  const blocked=status==='未開放'
  let current={'未開放':1,'待送件':1,'已退回':1,'審查中':2,'未通過':2,'待科助審查':3,'待科主任複審':4}[status]
  if(status==='已通過')current=mid&&team.stage?.office_approved&&!team.stage.paper?5:steps.length
  if(current==null)current=stage.submitted_at?2:1
  const next=returned?'請補件重送':failed?'請送初審複評':blocked?(team.advisor_status&&team.advisor_status!=='已確認'?'待老師確認指導':'前置階段未完成'):stage.reason&&current===1?'暫停收件':current===1?'下一步 · 待繳交':current===5?'待繳紙本':'審查中'
  return `<ol class="gt-track" aria-label="專題辦理步驟">${steps.map(([icon,name],i)=>{
    const state=i<current?'done':i>current?'later':returned||failed?'back':'current'
    const label=i<current?'已完成':i>current?'還沒到':next
    return `<li class="${state}" ${i===current?'aria-current="step"':''}><span class="gt-icon" aria-hidden="true">${state==='done'?'✓':icon}</span>
       <span>步驟 ${i+1}</span><strong>${name}</strong><span>${i===current&&!failed&&!returned?'⏳ ':''}${label}</span></li>`
  }).join('')}</ol>`
}
