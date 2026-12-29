window.directorSteps = (kind, status) => {
  const project = kind === 'project'
  const labels = project
    ? ['指導老師簽核','科助初審','科主任核准']
    : ['學生送出','科助初審','科主任核准','科助分發','學生確認']
  const icons = project ? ['👨‍🏫','💻','🧑‍💼'] : ['🧑‍🎓','💻','🧑‍💼','📋','✅']
  const back = ['已退回','未通過','待補履歷','待修改志願','導師退回'].includes(status)
  const index = project
    ? ({審查中:0,待科助審查:1,待科主任複審:2,已通過:3,已完成:3,'已簽核，待收紙本':3}[status] ?? -1)
    : ({草稿:0,尚未填寫:0,未送件:0,待科助審查:1,待科主任複審:2,待分發:3,待學生確認:4,已完成:5}[status] ?? -1)
  return '<ol class="ds" aria-label="辦理步驟">'+labels.map((label,i)=>{
    const state = back && i===0 ? 'back' : i<index ? 'done' : i===index ? 'now' : 'later'
    const tip = {done:'✓ 已完成',now:'⏳ 辦理中',later:'還沒到',back:'退回補件'}[state]
    return `<li class="${state}" ${state==='now'?'aria-current="step"':''}><span aria-hidden="true">${icons[i]}</span><b>步驟 ${i+1}</b>${label}<small>${tip}</small></li>`
  }).join('')+'</ol>'
}
