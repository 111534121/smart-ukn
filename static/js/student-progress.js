function showProgress(student) {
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
  let data, active = 'project'
  function card(item) {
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
    body.querySelectorAll('ol').forEach(row=>{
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
      const response = await fetch('/api/im-office/students/'+encodeURIComponent(student.id)+'/progress',{cache:'no-store'})
      if (!response.ok) throw Error()
      data = await response.json()
      render()
    } catch {
      data = null
      body.textContent = '無法讀取進度，請確認科助登入狀態後重新整理。'
    } finally { refresh.disabled = false }
  }
  tabs.forEach(b=>b.onclick=()=>{active=b.dataset.tab;render()})
  refresh.onclick = load
  dialog.querySelector('[data-close]').onclick=()=>dialog.close()
  dialog.onclose=()=>dialog.remove()
  dialog.showModal()
  load()
}
