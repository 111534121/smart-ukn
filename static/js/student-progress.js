function showProgress(student, tab='project',query='') {
  const esc = value => {
    const el = document.createElement('span')
    el.textContent = value
    return el.innerHTML.replaceAll('"','&quot;')
  }
  const dialog = document.createElement('dialog')
  dialog.className = 'student-progress'
  dialog.setAttribute('aria-labelledby','progress-title')
  dialog.innerHTML = `<div class="sp-head">
    <div class="sp-line"><strong id="progress-title">線上申請進度</strong>
      <button data-refresh>重新整理</button><button data-close aria-label="關閉">✕</button></div>
    <p>${esc(student.room)}　${esc(student.name)} · ${esc(student.id)}</p>
    <button data-tab="project">專題</button> <button data-tab="internship">實習</button>
    </div><div class="sp-body" aria-live="polite"></div>`
  document.body.append(dialog)
  const body = dialog.querySelector('.sp-body')
  const refresh = dialog.querySelector('[data-refresh]')
  const tabs = dialog.querySelectorAll('[data-tab]')
  let data, active = tab
  function card(item) {
    const kind = item.workflow_stage ? 'internship' : item.title==='期中進度審查申請表' ? 'project' : null
    if(kind && window.directorSteps){
      const status=item.workflow_stage||item.status
      return `<div class="sp-line"><strong>${esc(item.title)}</strong><b>${esc(status)}</b></div>
        ${directorSteps(kind,status)}${item.note?'<p>'+esc(item.note)+'</p>':''}`
    }
    const steps = item.steps.map((step,i) => {
      const icon = {done:'✓',current:'●',rejected:'!',withdrawn:'−'}[step.state] || i+1
      return `<li class="${esc(step.state)}"><span>${icon}</span>${esc(step.name)}
        <small>${esc((step.at || '').slice(5,16))}</small></li>`
    }).join('')
    return `<div class="sp-card"><div class="sp-line"><strong>${esc(item.title)}</strong>
      <b>${esc(item.status)}</b></div>${steps ? '<ol>'+steps+'</ol>' : ''}
      ${item.note ? '<p>'+esc(item.note)+'</p>' : ''}</div>`
  }
  function render() {
    tabs.forEach(b=>b.setAttribute('aria-pressed', String(b.dataset.tab===active)))
    if (!data) return
    let html = ''
    if (active==='project') {
      html = data.teams.map(t=>{
        const mid = t.cards.find(c=>c.title==='期中進度審查申請表')
        return `<div class="sp-group">${esc(t.name)} · ${esc(t.topic || '題目未定')}</div>
          ${card(mid)}<details><summary>指導申請、初審與期末審查</summary>
          ${t.cards.filter(c=>c!==mid).map(card).join('')}</details>`
      }).join('') || '<p>尚無專題分組紀錄</p>'
    }
    const items = data[active]
    body.innerHTML = html + items.filter(c=>c.steps.length).map(card).join('') +
      items.filter(c=>!c.steps.length).map(card).join('')
    body.scrollTop = 0
    body.querySelectorAll('ol:not(.ds)').forEach(row=>{
      const focus = row.querySelector('.current,.rejected,.withdrawn') || row.lastElementChild
      row.scrollLeft = focus.getBoundingClientRect().left - row.getBoundingClientRect().left -
        (row.clientWidth - focus.clientWidth)/2
    })
  }
  async function load() {
    refresh.disabled = true
    data = null
    body.textContent = '正在讀取申請進度…'
    render()
    try {
      const response = await fetch('/api/im-office/students/'+encodeURIComponent(student.id)+'/progress'+query,{cache:'no-store'})
      if (!response.ok) throw Error()
      data = await response.json()
      render()
    } catch {
      data = null
      body.textContent = '無法讀取進度，請確認登入狀態後重新整理。'
    } finally { refresh.disabled = false }
  }
  tabs.forEach(b=>b.onclick=()=>{active=b.dataset.tab;render()})
  refresh.onclick = load
  dialog.querySelector('[data-close]').onclick=()=>dialog.close()
  dialog.onclose=()=>dialog.remove()
  dialog.showModal()
  load()
}

async function showHomeroom(node,room) {
  const kind=node.dataset.progressDirectory
  node.innerHTML=`<section class="sp-class"><div class="sp-line"><strong></strong>
    <span>僅供查看</span><select aria-label="選擇導師班學生"></select>
    <button type="button">重新整理</button></div><div aria-live="polite"></div></section>`
  const select=node.querySelector('select'), body=node.querySelector('[aria-live]')
  node.querySelector('strong').textContent='我的導師班 · '+room+' ｜ '+(kind==='project'?'專題':'實習')+'進度'
  const get=async path=>{
    const res=await fetch('/api/im-office/'+path+'?scope=homeroom',{cache:'no-store'})
    if(!res.ok)throw Error()
    return res.json()
  }
  let seq=0
  async function draw(){
    const id=++seq
    body.textContent='讀取中…'
    try{
      const data=await get('students/'+encodeURIComponent(select.value)+'/progress')
      if(seq!==id)return
      body.replaceChildren()
      function add(label,status,note){
        const title=document.createElement('p')
        title.textContent=label+'　·　'+status
        body.append(title)
        title.insertAdjacentHTML('afterend',window.directorSteps(kind,status))
        if(note){const p=document.createElement('p');p.textContent=note;body.append(p)}
      }
      if(kind==='project'){
        for(const team of data.teams){
          const mid=team.cards.find(c=>c.title==='期中進度審查申請表')
          if(mid)add(team.name+' ｜ '+(team.topic||'題目未定'),mid.status,mid.note)
        }
        if(!body.children.length)body.textContent='尚無專題期中審查紀錄'
      }else{
        const flow=data.internship.find(c=>c.workflow_stage)
        add(flow.title,flow.workflow_stage,flow.note)
      }
      const details=document.createElement('button')
      details.textContent='查看完整進度'
      details.onclick=()=>showProgress(students.find(s=>s.id===select.value),kind,'?scope=homeroom')
      body.append(details)
    }catch{if(id===seq)body.textContent='無法讀取學生進度，請重新整理。'}
  }
  let students=[]
  try{
    students=(await get('progress-roster')).students
    for(const s of students)select.add(new Option(s.name+' · '+s.id,s.id))
    if(!students.length){body.textContent='目前沒有可查詢的導師班學生';return}
    select.onchange=node.querySelector('button').onclick=draw
    await draw()
  }catch{body.textContent='無法讀取導師班名冊'}
}

function loadProgressDirectory(room) {
  document.querySelectorAll('[data-progress-directory]').forEach(node=>{
    if(room && window.directorSteps)return showHomeroom(node,room)
    node.innerHTML = `<details class="sp-directory">
      <summary>學生申請進度 · 專題與實習</summary>
      <div class="sp-line"><select aria-label="班級"><option value="">全部班級</option></select>
      <input type="search" placeholder="搜尋姓名或學號" aria-label="搜尋姓名或學號"></div>
      <div class="sp-list" aria-live="polite"></div></details>`
    const list = node.querySelector('.sp-list')
    const input = node.querySelector('input')
    const select = node.querySelector('select')
    const details = node.querySelector('details')
    details.ontoggle = async () => {
      if (!details.open) return
      list.textContent = '讀取名冊中…'
      try {
        const response = await fetch('/api/im-office/progress-roster',{cache:'no-store'})
        if (!response.ok) throw Error()
        const {students} = await response.json()
        select.options.length = 1
        for (const room of new Set(students.map(s=>s.room))) select.add(new Option(room, room))
        function render() {
          list.replaceChildren()
          const query = input.value.trim().toLowerCase()
          for (const student of students) {
            if (select.value && select.value!==student.room) continue
            if (!(student.name+student.id).toLowerCase().includes(query)) continue
            const row = document.createElement('div')
            row.className = 'sp-line'
            const name = document.createElement('strong')
            name.textContent = [student.room,student.name,student.id].join('　')
            const button = document.createElement('button')
            button.type = 'button'
            button.textContent = '申請進度'
            button.onclick = ()=>showProgress(student,node.dataset.progressDirectory)
            row.append(name,student.relation,button)
            list.append(row)
          }
          if (!list.childElementCount) list.textContent = students.length ? '查無符合的學生' : '目前沒有可查詢的學生'
        }
        input.oninput = select.onchange = render
        render()
      } catch {
        list.textContent = '無法讀取名冊，請重新登入後再試。'
      }
    }
  })
}
