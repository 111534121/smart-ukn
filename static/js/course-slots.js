// 12/29 科辦：開課時段調整 (展示「必修撞必修」：科助改時間 → 學生選課頁馬上出現衝堂與解法)
const COURSE_SLOT_DAYS=['','一','二','三','四','五','六'];
async function showCourseSlots(box){
  box.innerHTML='正在取得開課時段…';
  let r;
  try{
    const res=await fetch('/api/campus/course-plan/offerings/manage',{cache:'no-store'});
    r=await res.json();
    if(!res.ok)throw Error(r.message||'請重新登入');
  }catch(e){box.textContent='無法取得開課時段：'+e.message;return}
  const opt=(n,v)=>`<option value="${n}" ${n===v?'selected':''}>${n}</option>`;
  const range=(a,b)=>Array.from({length:b-a+1},(_,i)=>a+i);
  box.innerHTML=`<div class="row"><h2 class="ukn-title">開課時段調整（${esc(r.plan_term)}）</h2></div>
    <p class="my-3 rounded bg-slate-50 p-3 text-sm text-slate-700">改了時間，學生選課頁會馬上更新：兩門必修排在同一時段時，學生會看到「必修撞必修」和解法（換班、這學期先不排、申請衝堂修課）。選了這門課的學生會收到通知。按「恢復」回到原本的時間。</p>
    <div id="slotMsg" role="status" class="text-sm text-emerald-800 mb-2"></div>
    ${table('開課代碼 課程 類別 目前時間 調整為 ',r.data.map(o=>[
      esc(o.offering_id),
      esc(o.course_name)+'<br><small>'+esc(o.teacher)+' · '+o.credits+' 學分</small>',
      esc(o.course_type)+(Number(o.is_required)===1?' <small style="color:#be123c;font-weight:700;border:1px solid #fecdd3;border-radius:4px;padding:0 4px">必修</small>':''),
      esc(o.slot)+(o.moved_from?`<br><small class="text-amber-800">原 ${esc(o.moved_from)} · ${esc(o.moved_by)} ${esc(o.moved_at)}</small>`:''),
      `<span class="whitespace-nowrap">週<select data-k="weekday" aria-label="星期">${range(1,6).map(n=>`<option value="${n}" ${n===o.weekday?'selected':''}>${COURSE_SLOT_DAYS[n]}</option>`).join('')}</select>
       第<select data-k="period_start" aria-label="開始節">${range(1,14).map(n=>opt(n,o.period_start)).join('')}</select>～<select data-k="period_end" aria-label="結束節">${range(1,14).map(n=>opt(n,o.period_end)).join('')}</select>節</span>`,
      btn('儲存','saveCourseSlot(this,'+JSON.stringify(o.offering_id)+')','primary')+(o.moved_from?btn('恢復','resetCourseSlot('+JSON.stringify(o.offering_id)+')'):'')
    ]))}`;
}
async function courseSlotRequest(id,method,body){
  const res=await fetch('/api/campus/course-plan/offerings/'+encodeURIComponent(id)+'/slot',{method,headers:{'Content-Type':'application/json'},body:body?JSON.stringify(body):undefined});
  const r=await res.json();
  if(!res.ok)throw Error(r.message||'儲存失敗');
  return r;
}
async function saveCourseSlot(button,id){
  const row=button.closest('tr'),body={};
  row.querySelectorAll('select[data-k]').forEach(s=>body[s.dataset.k]=Number(s.value));
  button.disabled=true;
  try{const r=await courseSlotRequest(id,'PUT',body);go(9,r.message)}
  catch(e){alert(e.message);button.disabled=false}
}
async function resetCourseSlot(id){
  try{const r=await courseSlotRequest(id,'DELETE');go(9,r.message)}catch(e){alert(e.message)}
}
