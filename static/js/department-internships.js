async function loadDepartmentInternships(box) {
  const esc = v => String(v ?? '').replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;')
  box.className = 'intern-desk'
  box.innerHTML = '<p>讀取實習志願中…</p>'
  try {
    const res = await fetch('/api/im-office/internships',{cache:'no-store'})
    if (!res.ok) throw Error()
    const {students,sites,reviewer} = await res.json()
    const filters = {
      '全部':()=>true, '待科助審核':r=>r.workflow.stage==='待科助審查',
      '待補件':r=>['待補履歷','待修改志願','導師退回'].includes(r.workflow.stage),
      '待主任核准':r=>r.workflow.stage==='待科主任複審',
      '待分發':r=>r.workflow.stage==='待分發','已分發':r=>r.workflow.stage==='待學生確認',
      '已完成':r=>r.workflow.stage==='已完成',
      '未送出':r=>['草稿','尚未填寫'].includes(r.status),'缺履歷':r=>!r.uploaded
    }
    const priority=r=>filters[reviewer==='科助'?'待科助審核':'待主任核准'](r)?0:r.forwarded?1:2
    students.sort((a,b)=>priority(a)-priority(b))
    box.innerHTML = `<div class="di-row"><h2>實習志願與履歷</h2><button data-refresh>重新整理</button></div>
      <p>學生送出 → 科助初審 → 科主任核准 → 科助分發 → 學生確認</p>
      <div class="di-row di-tabs"></div>
      <div class="di-row"><select aria-label="篩選班級"><option value="">全部班級</option><option>資五忠</option><option>資五孝</option></select>
      <input type="search" aria-label="搜尋學生或志願" placeholder="姓名、學號、實習單位或職務"></div>
      <div class="di-list" aria-live="polite"></div>
      <details><summary>實習合作單位（${sites.length}）</summary>${sites.map(s=>`<p>${esc(s.name)} ｜ ${esc(s.role)}</p>`).join('')}</details>`
    const input=box.querySelector('input'), room=box.querySelector('select'), tabs=box.querySelector('.di-tabs')
    let active='全部'
    function render(){
      const group=students.filter(r=>(!room.value||r.room===room.value)&&
        [r.id,r.name,...r.choices.flatMap(c=>[c.name,c.role])].join(' ').toLowerCase().includes(input.value.trim().toLowerCase()))
      for(const b of tabs.children){
        b.setAttribute('aria-pressed',String(b.value===active))
        b.textContent=b.value+' '+group.filter(filters[b.value]).length
      }
      box.querySelector('.di-list').innerHTML=group.filter(filters[active]).map(r=>`
        <article><div class="di-row"><strong>${esc(r.room)}　${esc(r.name)}　${esc(r.id)}</strong>
        <span class="${r.status==='已送科助'?'di-ok':''}">${esc(r.workflow.stage)}</span>
        ${r.preview?`<a href="/api/im-office/internships/${encodeURIComponent(r.id)}/resume" target="_blank" rel="noopener">查看遮蔽版履歷 ↗</a>`:r.uploaded?'履歷已上傳':'履歷未上傳'}</div>
        ${window.directorSteps?.('internship',r.workflow.stage)||''}
        ${r.submitted_at?'<p>送出 '+esc(r.submitted_at)+'</p>':''}
        ${r.choices.map((c,i)=>`<div>第 ${i+1} 志願　${esc(c.name)} ｜ ${esc(c.role)}</div>`).join('')}
        ${r.advisor?`<p>導師 ${esc(r.advisor)} 同意　${esc(r.forwarded_at)}　${esc(r.comment)}</p>`:''}${r.forwarded?InternFlow.panel(r,reviewer):''}</article>`).join('')||'<p>目前沒有符合條件的學生。</p>'
      InternFlow.bind(box,students,()=>loadDepartmentInternships(box))
    }
    for(const key of Object.keys(filters)){
      const b=document.createElement('button')
      b.value=key
      b.onclick=()=>{active=key;render()}
      tabs.append(b)
    }
    input.oninput=room.onchange=render
    box.querySelector('[data-refresh]').onclick=()=>loadDepartmentInternships(box)
    render()
  } catch {
    box.innerHTML='<p>無法讀取實習資料，請確認登入權限。</p><button>重試</button>'
    box.querySelector('button').onclick=()=>loadDepartmentInternships(box)
  }
}
