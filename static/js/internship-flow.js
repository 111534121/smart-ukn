window.InternFlow = (() => {
  const esc = v => String(v ?? '').replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;')
  const labels = {comment:'留言',supplement:'通知補件（履歷）',revise:'退回修改志願',back:'退回科助',
    approve:'手機掃碼簽名',resubmit:'補件重送',assign:'分發並公布',confirm:'確認實習單位'}
  // 12/29 流程：學生送出 → 科助初審 → 科主任核准 → 科助分發 → 學生確認 (不經過導師)
  const phases = ['學生送出','科助初審','科主任核准','科助分發','學生確認','完成']
  const index = {'待科助審查':1,'待科主任複審':2,'待分發':3,'待學生確認':4,'已完成':5}
  function panel(r,role) {
    const w=r.workflow, s=w.stage, a=w.allocation
    const tasks=[]
    const reviewer=(role==='科助'&&s==='待科助審查')||(role==='科主任'&&s==='待科主任複審')
    if(reviewer){
      if(r.preview) tasks.push('approve')
      tasks.push('supplement','revise')
      if(role==='科主任')tasks.push('back')
    }
    if(role==='科助'&&s==='待分發')tasks.push('assign','revise')
    if(role==='學生'&&s==='待補履歷')tasks.push('resubmit')
    if(role==='學生'&&s==='待學生確認')tasks.push('confirm')
    if(r.forwarded)tasks.push('comment')
    const pos=s==='待補履歷'?1:index[s]||0
    return `<div class="iflow" data-sid="${esc(r.id)}">
      <div class="if-track">${phases.map((name,i)=>`<span class="${i<pos||pos===5?'past':i===pos?'now':''}">${i<pos||pos===5?'✓':i+1} ${name}</span>`).join('')}</div>
      ${s==='待補履歷'?'<p>請上傳新版履歷，再按「補件重送」，會直接回到科助初審。</p>':''}
      ${s==='待修改志願'?'<p>請修改並儲存志願，再送給科助審核。</p>':''}
      ${a?`<p class="if-result">第 ${a.rank} 志願 · ${esc(a.name)} ｜ ${esc(a.role)} · ${esc(s)}</p>`:''}
      ${w.events.length?`<details><summary>留言與簽核紀錄（${w.events.length}）</summary>${w.events.map(event).join('')}</details>${event(w.events.at(-1))}`:''}
      <div class="if-actions">${tasks.map(t=>`<button type="button" data-act="${t}">${labels[t]}</button>`).join('')}</div></div>`
  }
  function event(e){
    return `<p><strong>${esc(e.role)} · ${esc(e.action)}</strong>　${esc(e.by)}　${esc(e.at)}<br>${esc(e.note)}</p>`
  }
  function edit(r,action,refresh){
    const d=document.createElement('dialog'),w=r.workflow
    const signing=action==='approve',assign=action==='assign'
    const memo=['comment','supplement','revise','back'].includes(action)
    d.className='if-modal'
    d.innerHTML=`<form><h2>${labels[action]} · ${esc(r.name||r.id)}</h2>
      <p>${esc(w.stage)} · 第 ${w.version} 版</p>
      ${action==='confirm'?`<p>確認後即完成分發。<br>${esc(w.allocation.name)} ｜ ${esc(w.allocation.role)}</p>`:''}
      ${assign?`<label>分發單位<select required><option value="">請選擇志願</option>${r.choices.map((c,i)=>`<option value="${esc(c.id)}" ${c.retired||c.slots!=null&&c.used>=c.slots?'disabled':''}>第 ${i+1} 志願 · ${esc(c.name)} ｜ ${esc(c.role)}（${c.retired?'已下架':c.slots==null?'名額未公告':'剩 '+(c.slots-c.used)+' 名'}）</option>`).join('')}</select></label><p>公布後會通知學生確認。</p>`:''}
      ${action==='supplement'?'<p>學生需重新上傳履歷，補件後由科助重新審核。</p>':''}
      ${action==='revise'?'<p>這會取消本版簽核，學生修改後重新送出給科助。</p>':''}
      <label>${memo?'留言或退回原因（必填）':'評語或備註（選填）'}<textarea maxlength="500" ${memo?'required':''}></textarea></label>
      <div data-pad></div><p role="alert"></p>
      <div class="if-actions"><button type="submit" ${signing?'disabled':''}>${signing?'確認簽核通過':'確認送出'}</button><button type="button">取消</button></div></form>`
    document.body.append(d)
    const find=q=>d.querySelector(q),submit=find('[type=submit]'),err=find('[role=alert]'),pad=find('[data-pad]')
    let timer, token
    async function send(op,lan=false){
      const response=await fetch('/api/internship/process/'+encodeURIComponent(r.id),{method:'POST',
        headers:{'Content-Type':'application/json'},body:JSON.stringify({lan,action:op,stage:w.stage,version:w.version,
        comment:find('textarea').value.trim(),site:find('select')?.value,signature_token:token})})
      const result=await response.json()
      if(!response.ok)throw Error(result.message||'操作失敗')
      return result.data
    }
    d.onclose=()=>{clearTimeout(timer);d.remove()}
    find('[type=button]').onclick=()=>d.close()
    find('form').onsubmit=async e=>{
      e.preventDefault()
      if(signing&&(!token||submit.disabled))return
      submit.disabled=true
      try{await send(action);d.close();refresh()}catch(ex){err.textContent=ex.message;submit.disabled=false}
    }
    d.showModal()
    if(!signing)return
    async function poll(){
      if(!d.open)return
      try{
        const current=token
        const ready=await send('poll')
        if(!d.open||token!==current)return
        if(ready){
          pad.textContent='已收到簽名，請確認評語並送出。'
          submit.disabled=false
        }else if(d.open)timer=setTimeout(poll,1600)
      }catch(ex){err.textContent=ex.message+'，請關閉後重新簽名。'}
    }
    pad.textContent='建立一次性連結中…'
    function start(lan=false){
      clearTimeout(timer)
      token=null;submit.disabled=true;err.textContent='';pad.textContent='產生連結中…'
      send('sign-link',lan).then(data=>{
      if(!d.open)return
      token=data.token
      pad.innerHTML=`${data.qr?`<img width="205" alt="簽名 QR Code" src="data:image/svg+xml;charset=utf-8,${encodeURIComponent(data.qr)}">`:'手機通道未連線。'}<a target="_blank" rel="noopener" href="${esc(data.path)}">在此裝置手寫簽名 ↗</a><p>等待簽名回傳，連結 5 分鐘內有效。</p>`
      if(data.lan){
        const b=document.createElement('button')
        b.type='button'
        b.textContent=lan?'未取得區網位址，重新嘗試':'使用同一 Wi-Fi 掃碼簽名'
        b.onclick=()=>{if(confirm('將在此電腦開放五分鐘的簽名頁，僅限可信任的私人 Wi-Fi。區網使用 HTTP，正式簽核請使用 HTTPS。'))start(true)}
        pad.append(b)
      }
      poll()
      }).catch(ex=>err.textContent=ex.message)
    }
    start()
  }
  function bind(box,rows,refresh){
    box.querySelectorAll('.iflow').forEach(el=>{
      const row=rows.find(r=>String(r.id)===el.dataset.sid)
      el.querySelectorAll('[data-act]').forEach(b=>b.onclick=()=>edit(row,b.dataset.act,refresh))
    })
  }
  return {panel,bind}
})()
