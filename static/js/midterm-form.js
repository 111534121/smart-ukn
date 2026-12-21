const MidtermForm = (() => {
    const escape = value => String(value??'').replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
    const fields = {
        software:[['progress','分工及進度','列出已完成及進行中的工作'],['dictionary','資料字典','列出所有資料表、欄位與用途'],['repository','Repository 更新紀錄','日期、版本或提交連結及變更內容']],
        business:[['progress','本學期執行進度','採用方法、預計困難與解決途徑'],['outputs','預期完成工作項目及成果','列出工作與時程，請在書面報告附甘特圖'],['references','參考文獻','書籍、期刊及資料來源']]
    };
    const input='block w-full mt-1 border border-slate-300 bg-white rounded p-2 text-sm font-normal';
    function area(key,label,hint,value){
        return `<label class="block font-semibold text-sm">${escape(label)}
            <textarea class="${input}" rows="${key==='overview'?8:3}" name="${escape(key)}" required maxlength="20000" placeholder="${escape(hint)}">${escape(value)}</textarea></label>`;
    }
    function toggle(form){
        for(const f of form.querySelectorAll('[data-track]')){
            f.hidden=f.disabled=f.dataset.track!==form.elements.track.value;
            f.style.display=f.hidden?'none':'block';
        }
        const field=form.elements.overview;
        const count=Array.from(field.value.replace(/\s/g,'')).length;
        field.setCustomValidity(count<600?'請至少填寫 600 字（不含空白）':'');
        form.querySelector('output').textContent=count+' 字 · 最少 600 字（不含空白）';
    }
    function form(t,s){
        const v=s.form||{};
        const now=new Date();
        return `<div class="space-y-3" oninput="MidtermForm.toggle(this.closest('form'))">
          <div class="flex justify-between gap-2 flex-wrap"><strong>期中進度審查申請表</strong>
          <a class="underline text-ukn-800 text-sm" target="_blank" rel="noopener" href="https://im.ukn.edu.tw/p/405-1028-2630,c1194.php?Lang=zh-tw">科網原表 ↗</a></div>
          <div class="text-sm bg-white border p-3 rounded space-y-1">
          <div>專題題目　${escape(t.topic)}</div>
          <div>專題生　${t.members.map(m=>escape(m.student_id)+' '+escape(m.name)).join('、')}</div>
          <div>指導老師　${escape(t.advisor)} 老師</div>
          <div>申請日期　依本次送件日自動填入</div></div>
          <div class="grid grid-cols-1 sm:grid-cols-2 gap-3">
          <label>畢業級別（民國年）<input class="${input}" name="year" value="${escape(v.year||now.getFullYear()-1911+(now.getMonth()>=7?1:0))}" required pattern="[0-9]{3}" inputmode="numeric"></label>
          <label>申請類別<select class="${input}" name="track"><option value="software">資訊軟體開發</option><option value="business" ${v.track==='business'?'selected':''}>商務網站經營</option></select></label></div>
          ${area('overview','一、專題概述與架構','說明要解決的問題、架構、功能與作法',v.overview)}
          <output class="text-xs text-slate-600">至少 600 字（不含空白）</output>
          ${Object.entries(fields).map(([track,list])=>{
              const personal=t.members.map(m=>area('member_'+m.student_id,m.name,track==='software'?'GitHub 帳號、提交紀錄或活動連結':'負責的工作項目',v['member_'+m.student_id])).join('');
              const rows=list.map(([key,label,hint],i)=>area(key,(track==='software'?'二三四':'二三五')[i]+'、'+label,hint,v[key]));
              rows.splice(track==='software'?3:2,0,`<h4 class="font-semibold">${track==='software'?'五、組員 GitHub 活動紀錄':'四、工作分配'}</h4>${personal}`);
              return `<fieldset data-track="${track}" class="space-y-3 min-w-0" ${(v.track||'software')===track?'':'hidden disabled style="display:none"'}>${rows.join('')}</fieldset>`;
          }).join('')}
          <p class="text-xs text-slate-600">115 學年現場請備妥簡報紙本 3 份、書面報告 1 份，並將簡報存入隨身碟。<a class="underline" href="https://im.ukn.edu.tw/p/406-1028-43408,r16.php?Lang=zh-tw" target="_blank" rel="noopener">查看科網公告</a></p>
        </div>`;
    }
    function links(id,s){
        if(!s.form)return '';
        const version=s.versions.length+1;
        return `<div class="flex flex-wrap items-center gap-3 text-sm text-ukn-800">
        ${[...s.versions,s].map((v,i)=>v.has_form===false?'':`<a class="underline" href="/projects/${Number(id)}/midterm/${i+1}" target="_blank" rel="noopener">${i+1===version?'查看／列印申請表':'舊表'} · 第 ${i+1} 版 ↗</a>`).join('')}
        ${s.signoffs?.length===3&&s.office_approved?`<a class="underline font-bold" download href="/projects/${Number(id)}/midterm/${version}?pdf=1">下載完整簽核 PDF</a>`:''}
        </div><div style="display:flex;gap:8px;flex-wrap:wrap;margin:12px 0">
        ${['指導老師','科助','科主任'].map((role,i)=>{
            const signed=s.signoffs?.find(x=>x.role===role);
            const state=signed?'已簽核':s.status==='已退回'?'待補件':s.office_approved?'舊版流程':i===(s.signoffs?.length||0)?'待審查':'尚未送達';
            return `<div style="flex:1 1 155px;background:#f5f8fc;padding:12px;border:1px solid #dce5ef;border-radius:6px;overflow-wrap:anywhere"><strong>${role} · ${state}</strong>${signed?`<div>${escape(signed.by)}　${escape(signed.at)}</div><p>${escape(signed.comment||'未填評語')}</p>`:''}</div>`;
        }).join('')}</div><div>
        ${s.signed?'指導老師已簽名 · '+Number(s.score)+' 分':'待指導老師簽名'}
        ${s.committee?' · 審查小組 '+Number(s.committee.score)+' 分':''}</div>`;
    }
    function panel(id,version){
        return `<div class="p-3 bg-white border rounded space-y-2" id="signBox${id}">
          <label class="text-sm">指導老師評分（0–100）<input id="score${id}" type="number" class="${input}" min="0" max="100" step="0.01" required></label>
          <button type="button" class="border rounded p-2 text-sm text-ukn-800" onclick="MidtermForm.start(${id},${version})">手寫簽名／手機掃碼</button>
          <div data-pad class="text-sm" role="status">請先閱讀申請表。簽名後再按「簽核通過」。</div></div>`;
    }
    async function start(id,version){
        const box=document.querySelector('#signBox'+id),pad=box.querySelector('[data-pad]');
        const score=box.querySelector('input');
        if(!score.reportValidity())return;
        box.dataset.token='';
        try{
            const {data}=await api('/api/projects/teams/'+id+'/midterm/sign-link',{json:{score:score.value,version}});
            const token=data.token;
            box.dataset.pending=token;
            pad.innerHTML=`<a class="underline text-ukn-800" target="_blank" rel="noopener" href="${escape(data.path)}">在此裝置開啟簽名板 ↗</a>
                ${data.qr?`<img class="my-2 w-40 h-40" alt="本次手寫簽名 QR Code" src="data:image/svg+xml;charset=utf-8,${encodeURIComponent(data.qr)}">`:'<p>手機通道未連線，請使用此裝置簽名。</p>'}
                <small>第 ${version} 版 · ${data.score} 分 · 5 分鐘內有效。請勿轉傳。手機無法連線時請用上方連結。</small>`;
            const timer=setInterval(async()=>{
                if(!box.isConnected||box.dataset.pending!==token)return clearInterval(timer);
                try{
                    const r=await api('/api/projects/teams/'+id+'/midterm/sign-status/'+token);
                    if(!r.data||box.dataset.pending!==token)return;
                    clearInterval(timer);
                    box.dataset.token=token;
                    pad.textContent='已收到簽名 · '+data.score+' 分，請按「簽核通過」送出。';
                }catch(e){clearInterval(timer);pad.textContent=e.message}
            },1800);
        }catch(e){pad.textContent=e.message}
    }
    return {form,toggle,links,panel,start};
})();
