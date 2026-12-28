function projectCountdown(due) {
  if(!/^\d{4}-\d\d-\d\d$/.test(due)) return ''
  return '<time data-project-due="'+due+'">'+projectRemaining(due)+'</time>'
}
function projectRemaining(due) {
  const ms=Date.parse(due+'T00:00:00+08:00')+86400000-Date.now()
  if(ms<=0)return '已逾期'
  const minutes=Math.floor(ms/60000)
  if(!minutes)return '剩不到 1 分鐘'
  const days=Math.floor(minutes/1440),hours=Math.floor(minutes/60)%24
  return '剩餘 '+(days?days+' 天 ':'')+(hours?hours+' 小時 ':'')+(minutes%60)+' 分鐘'
}
setInterval(()=>{
  for(const el of document.querySelectorAll('time[data-project-due]')){
    const label=projectRemaining(el.dataset.projectDue)
    if(el.textContent!==label)el.textContent=label
  }
},10000)
