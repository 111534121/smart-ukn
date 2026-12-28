// 12/27：班級名稱顯示全名，跟其他頁一致 (後端回傳的是內部代碼「資五忠／資五孝」，篩選仍用代碼)
const classRegRoomLabel = r => ({'資五忠': '資管五忠', '資五孝': '資管五孝'})[r] || r;

async function showClassRegistrations(root) {
    root.innerHTML = '<p role="status">讀取報名紀錄中…</p>';
    try {
        const res = await fetch('/api/campus/class-registrations', {cache:'no-store'});
        if (!res.ok) throw new Error(res.status);
        const {rooms, data} = await res.json();
        root.innerHTML = `
          <div class="flex flex-wrap gap-2 items-center mb-4">
            <h3 class="ukn-title text-lg font-bold mr-auto">活動與比賽報名</h3>
            <button type="button" class="border rounded px-3 py-2 text-sm text-ukn-800">重新整理</button>
          </div>
          <div class="flex flex-wrap gap-2 text-sm">
            <select aria-label="班級" class="border rounded p-2"></select>
            <select aria-label="類別" class="border rounded p-2"><option value="">全部類別</option><option>活動</option><option>比賽</option></select>
            <select aria-label="報名狀態" class="border rounded p-2"><option value="">全部狀態</option></select>
            <input type="search" aria-label="搜尋報名" placeholder="姓名、學號或活動名稱" class="min-w-0 flex-1 border rounded p-2">
          </div>
          <p class="my-3 text-sm text-slate-600" role="status"></p>
          <div class="overflow-x-auto"><table class="text-sm w-full text-left whitespace-nowrap">
            <thead class="bg-slate-50"><tr></tr></thead><tbody></tbody>
          </table></div>
          <p class="text-xs mt-3 text-slate-500">依報名學號比對班級，活動與比賽依標題分類。僅列出校務系統內的報名紀錄。</p>`;
        root.querySelector('button').onclick = () => showClassRegistrations(root);
        const [room,kind,status] = root.querySelectorAll('select');
        if (rooms.length>1) room.add(new Option('全部班級',''));
        rooms.forEach(x=>room.add(new Option(classRegRoomLabel(x),x)));
        room.disabled=rooms.length===1;
        for(const s of new Set(data.map(x=>x.status))) status.add(new Option(s,s));
        const query=root.querySelector('input');
        const body=root.querySelector('tbody');
        for(const label of ['班級','學號','姓名','類別','活動名稱','活動日期','報名時間','狀態','簽到']){
            const cell=document.createElement('th');
            cell.textContent=label;
            cell.className='p-3';
            root.querySelector('thead tr').append(cell);
        }
        function draw(){
            const q=query.value.trim().toLowerCase();
            const rows=data.filter(r=>(!room.value||room.value===r.room)&&(!kind.value||kind.value===r.kind)
              &&(!status.value||status.value===r.status)&&[r.student_id,r.name,r.title].some(x=>x.toLowerCase().includes(q)));
            body.replaceChildren();
            root.querySelector('[role=status]').textContent=rows.length
              ? '共 '+rows.length+' 筆紀錄 · '+new Set(rows.map(r=>r.student_id)).size+' 位學生'
              : '目前沒有符合條件的報名紀錄';
            for(const r of rows){
                const tr=body.insertRow();
                for(const v of [classRegRoomLabel(r.room),r.student_id,r.name,r.kind,r.title,r.date,r.registered,r.status,r.attended?'已簽到':'未簽到']){
                    const td=tr.insertCell();
                    td.textContent=v;
                    td.className='p-3 border-b';
                }
            }
        }
        for(const field of [room,kind,status,query]) field.oninput=draw;
        draw();
    } catch(e) {
        root.textContent=e.message==='403'?'目前帳號沒有導師班或科助查詢權限。':'報名紀錄讀取失敗，請重新登入或稍後再試。';
    }
}
