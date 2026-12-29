const MidtermReview=(()=>{
    const esc=x=>String(x??'').replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
    async function api(url,data){
        const res=await fetch(url,data?{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(data)}:{cache:'no-store'});
        const json=await res.json();
        if(!res.ok||json.status!=='success')throw Error(json.message||'請重新登入');
        return json;
    }
    function open(team,director,refresh,reject=false){
        const id=team.id,version=team.stage.versions.length+1,base='/api/projects/teams/'+id+'/midterm/';
        const d=document.createElement('dialog');
        d.style.cssText='padding:24px;border:1px solid #ced9e8;border-radius:10px;width:min(520px,92vw);margin:auto;max-height:90dvh;overflow:auto;color:#153058;background:white';
        const proxy=director==='proxy';  // 科主任沒有帳號：科辦代簽主任關卡
        const label=reject?'退回補件':proxy?'代科主任簽核（科辦代簽）':director?'科主任複審':'科助初審';
        d.innerHTML=`<button style="float:right" aria-label="關閉">關閉</button><strong>${label} · 第 ${version} 版</strong>
            <p style="margin:14px 0">${esc(team.name)} · ${esc(team.topic)}</p>
            <a style="color:#004998;text-decoration:underline" target="_blank" rel="noopener" href="/projects/${id}/midterm/${version}">查看本版申請表 ↗</a>
            <form><label style="display:block;margin:16px 0">${reject?'退件原因（必填）':'審核評語（選填）'}
            <textarea rows="4" style="width:100%;display:block;border:1px solid #bac8dc;border-radius:5px;padding:8px" maxlength="500"></textarea></label>
            ${reject?'':'<button type="button" data-start>開啟手寫簽名</button><div data-pad></div>'}
            <p role="alert" style="color:#b02332"></p>
            <button type="submit" style="background:#00377d;color:white;padding:10px 16px;border-radius:6px;margin-top:12px" ${reject?'':'disabled'}>${reject?'確認退回':proxy?'代簽並核准':director?'確認簽核通過':'簽核並送主任複審'}</button></form>`;
        document.body.append(d);d.showModal();
        const find=s=>d.querySelector(s),submit=find('[type=submit]'),err=find('[role=alert]'),start=find('[data-start]');
        let token,timer;
        find('button').onclick=()=>d.close();
        d.onclose=()=>{clearInterval(timer);d.remove()};
        if(start)start.onclick=async()=>{
            clearInterval(timer);start.disabled=true;submit.disabled=true;err.textContent='';
            const pad=find('[data-pad]');
            try{
                const {data}=await api(base+'sign-link',{version});
                if(!d.open)return;
                pad.innerHTML=`${data.qr?`<img width="184" style="display:block;margin:8px auto" src="data:image/svg+xml;charset=utf-8,${encodeURIComponent(data.qr)}" alt="手寫簽名 QR Code">`:'<p>手機通道未連線，請使用此裝置簽名。</p>'}
                <a style="color:#004998;text-decoration:underline" target="_blank" rel="noopener" href="${esc(data.path)}">在此裝置簽名 ↗</a><p>等待簽名中，5 分鐘內有效。請勿轉傳。</p>`;
                timer=setInterval(async()=>{
                    try{
                        const r=await api(base+'sign-status/'+data.token);
                        if(!r.data)return;
                        clearInterval(timer);token=data.token;submit.disabled=false;
                        pad.textContent='已收到本版簽名，請確認評語後送出。';
                        start.textContent='重新簽名';start.disabled=false;
                    }catch(e){clearInterval(timer);err.textContent=e.message;start.disabled=false}
                },1600);
            }catch(e){start.disabled=false;err.textContent=e.message}
        };
        find('form').onsubmit=async e=>{
            e.preventDefault();
            const comment=find('textarea').value.trim();
            if(reject&&!comment){err.textContent='請填寫退件原因';return}
            if(!reject&&!token)return;
            submit.disabled=true;
            try{
                await api(base+'office',{version,action:reject?'reject':'approve',comment,signature_token:token});
                d.close();refresh();
            }catch(e){err.textContent=e.message;submit.disabled=false}
        };
    }
    async function load(){
        const box=document.querySelector('#midtermQueue');
        if(!box)return;
        // 12/27 不是資管科科助／科主任就不打 API (其他處室的行政人員每次都 403)，佇列維持隱藏
        const me=await fetch('/api/auth/me').then(r=>r.json()).catch(()=>({}));
        if(!me.user?.im_midterm){box.hidden=true;return;}
        try{
            const {data,director,proxy}=await api('/api/projects/midterms');
            box.hidden=false;
            if(director && !document.getElementById('internDesk') && !document.getElementById('directorInternLink')){
                const link=document.createElement('a');
                link.id='directorInternLink';
                link.href='/im-director.html#internships';
                link.textContent='實習志願與履歷 →';
                box.before(link);
            }
            const pending=director?'待科主任複審':'待科助審查';
            const mine=t=>t.stage.status===pending||(proxy&&t.stage.status==='待科主任複審');
            const rows=data.filter(t=>t.submitted).sort((a,b)=>Number(mine(b))-Number(mine(a)));
            box.innerHTML=`<h2>專題期中審查 · ${director?'科主任複審':'科助初審'}（${rows.filter(mine).length}）</h2>`+
                (rows.map((t,i)=>`<article style="border-top:1px solid #d4dfeb;padding:16px 0">
                <strong>${esc(t.name)} · ${esc(t.topic)}</strong>　${esc(t.stage.status)}
                <p>${t.members.map(m=>esc(m.name)+' '+esc(m.student_id)).join('、')}</p>
                ${window.directorSteps?.('project',t.stage.status)||''}
                ${MidtermForm.links(t.id,t.stage)}
                <p>${t.stage.files.map(f=>`<a href="${esc(f.url)}" target="_blank" rel="noopener">${esc(f.label)} ↗</a>`).join('　')}</p>
                ${mine(t)?`<button class="aqPrimary" data-i="${i}">簽名與評語</button> <button class="aqReturn" data-i="${i}" data-reject>退回補件</button>`:''}
                </article>`).join('')||'<p>目前沒有送達的案件。</p>');
            box.querySelectorAll('[data-i]').forEach(b=>b.onclick=()=>open(rows[b.dataset.i],rows[b.dataset.i].stage.status===pending?director:'proxy',load,b.hasAttribute('data-reject')));
        }catch(e){box.textContent=e.message}
    }
    return {load,open};
})();
