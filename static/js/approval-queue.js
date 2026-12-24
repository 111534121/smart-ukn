window.ApprovalQueue = (() => {
    const types = {
        apps: ['綜合申請表','/api/applications','pending'],
        scholarships: ['獎助學金','/api/admin/scholarship-applications','審核中'],
        leaves: ['學生請假','/api/leave-requests','待審核'],
        certs: ['證照與競賽','/api/campus/certs','待審核']
    };
    const byId = id => document.getElementById(id);
    const esc = v => String(v ?? '').replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
    const post = body => ({method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)});
    let generation = 0;
    function normalize(key,a) {
        const time = a.submitted_at || a.created_at || '';
        const stage = a.steps?.find(s=>s.state==='current')?.name || a.stage_label || '行政審核';
        const title = a.business_name || a.scholarship_name || (a.leave_type && [a.leave_type,a.start_date,a.end_date].join(' ')) || a.name;
        const files = [...(a.files || [])];
        if (a.attachment_url) files.push({url:a.attachment_url,name:a.attachment_name});
        if (a.certificate_url && !files.length) files.push({url:a.certificate_url});
        return {key,a,title,time,stage,files};
    }
    function fileLinks({files},i) {
        return files.map((f,j)=>{
            const url = typeof f==='string'?f:f.url || f.file_url;
            if (f.secure_doc) return SecureDocs.fileChip(f,f.label);
            if (url?.startsWith('/api/secure-docs/')) return SecureDocs.attachmentLink(url,f.name || '調閱證明','aqLink');
            return url ? `<button class="aqLink" data-i="${i}" data-file="${j}">📎 ${esc(f.name || f.label || '檢視附件 '+(j+1))}</button>` : '';
        }).join('');
    }
    function thread(r) {
        if (!r.a.thread || !window.Interaction || !['apps','scholarships'].includes(r.key)) return '';
        return Interaction.threadButton(r.key==='apps'?'application':'scholarship',r.a.id,r.a.thread,r.title);
    }
    function row(r,i) {
        const {key,a,title,time,stage}=r;
        return `<tr><td>#${esc(a.id)}<small>${esc(time.replace('T',' ').slice(0,16))}</small></td>
        <td><span class="aqTag ${key}">${types[key][0]}</span></td>
        <td>${esc(a.class_name || '未提供班級')}<small>${esc(a.student_name || a.full_name)}（${esc(a.student_id)}）</small></td>
        <td>${esc(title)}${a.is_backfill?'<small>事後補請'+(a.backfill_reason?'：'+esc(a.backfill_reason):'')+'</small>':''}${a.signing?.recheck?'<small>主任退回重審 · '+esc(a.signing.recheck.note)+'</small>':''}${fileLinks(r,i)}${thread(r)}</td>
        <td>${esc(stage)}<small>${a.signing?'初審後送科主任':a.next_stage?'下一關 · '+esc(a.next_stage):'核准後結案'}</small></td>
        <td><button class="aqPrimary" data-i="${i}">預覽並蓋章</button> <button data-i="${i}" class="aqReturn" data-return>退回</button></td></tr>`;
    }
    function modal(title,html) {
        const el=document.createElement('dialog');
        el.className='aqDialog';
        el.setAttribute('aria-label',title);
        el.innerHTML=`<button class="aqClose" aria-label="關閉">×</button><h2>${esc(title)}</h2>${html}`;
        document.body.append(el);
        el.querySelector('.aqClose').onclick=()=>el.close();
        el.onclose=()=>el.remove();
        el.showModal();
        return el;
    }
    async function attachment(r,j,api) {
        const f=r.files[j];
        const d=modal(f.name || '附件預覽','<div>正在讀取附件…</div>');
        const body=d.querySelector('div');
        try {
            const url=new URL(typeof f==='string'?f:f.url || f.file_url,location.href);
            if(url.origin!==location.origin) throw Error('僅可預覽校內附件');
            const res=await fetch(url,{redirect:'error'});
            if(!res.ok) throw Error('無法讀取附件');
            const blob=await res.blob();
            const pdf=blob.type==='application/pdf';
            if(!pdf && !/^image\/(png|jpeg|webp|gif)$/.test(blob.type)) throw Error('此格式無法預覽');
            if(!d.open) return;
            const src=URL.createObjectURL(blob);
            d.addEventListener('close',()=>URL.revokeObjectURL(src));
            body.innerHTML=pdf?`<iframe title="PDF 附件" src="${src}"></iframe>`:`<img alt="附件" src="${src}">`;
            await api('/api/admin/approval-view',post({category:r.key,id:r.a.id,index:j}));
        } catch(e) {body.textContent=e.message;}
    }
    function paperLines(r){
        const {key,a,title}=r;
        const fields={...a.fields,'事由':a.reason,'事後補請':a.is_backfill?(a.backfill_reason||'是'):'','節次':a.periods,'說明':a.description || a.note,'發證單位':a.issuer,'日期':a.issue_date,'編號':a.number,'獎項':a.award};
        const who=[a.class_name,a.student_name || a.full_name,a.student_id].filter(Boolean).join('　');
        return [['申請類別',types[key][0]],['單號 / 時間','#'+a.id+'　'+r.time],['申請人',who],['申請事項',title],
                ...Object.entries(fields).map(([k,v])=>[a.field_labels?.[k] || k,v]),
                ['附件',r.files.map((f,i)=>f.name || f.label || '附件 '+(i+1)).join('、')]];
    }
    function directorRow(r,i){
        const {key,a,title}=r, staff=a.signing.staff;
        const flow=key==='apps' && a.current_stage<a.steps.length-2?'轉呈 '+a.next_stage:'結案（通知學生）';
        return `<tr><td><input type="checkbox" data-pick="${i}" aria-label="勾選 ${esc(title)} #${esc(a.id)}"></td>
        <td><span class="aqTag ${key}">${types[key][0]}</span><small>#${esc(a.id)}</small></td>
        <td>${esc(a.class_name||'未提供班級')}<small>${esc(a.student_name||a.full_name)}（${esc(a.student_id)}）</small></td>
        <td>${esc(title)}<small class="aqChecked">${staff?'✓ 科助 '+esc(staff.name)+' 已初審（'+esc(staff.at)+'）':'免初審直達主任'}</small>
        ${staff?.note?'<small>科助備註 · '+esc(staff.note)+'</small>':''}${fileLinks(r,i)}${thread(r)}</td>
        <td>${esc(flow)}</td><td><button class="aqPrimary" data-i="${i}">預覽並蓋章</button>
        <button data-i="${i}" data-return class="aqReturn">退回</button></td></tr>`;
    }
    function setupBatch(list,visible,api,toast,refresh){
        const all=list.querySelector('[data-all]'), boxes=[...list.querySelectorAll('[data-pick]')];
        const batch=list.querySelector('[data-batch]');
        const selected=()=>boxes.filter(b=>b.checked).map(b=>visible[b.dataset.pick]);
        all.disabled=!boxes.length;
        list.onchange=e=>{
            if(e.target===all)boxes.forEach(b=>b.checked=all.checked);
            const n=selected().length;
            all.indeterminate=n>0&&n<boxes.length;
            all.checked=n>0&&n===boxes.length;
            batch.hidden=!n;
            batch.textContent='批次核准並蓋章（已選 '+n+' 筆）';
        };
        batch.onclick=async()=>{
            const rows=selected();
            if(!rows.length||!confirm('確定使用目前印章核准這 '+rows.length+' 筆申請？'))return;
            list.inert=true;
            const failures=[],links=[];
            try{
                const seal=await api('/api/seals/mine');
                for(const r of rows){
                    const {key,a}=r;
                    batch.textContent='簽核中 '+(links.length+failures.length+1)+' / '+rows.length;
                    try{
                        const p=a.signing.staff?.position;
                        const pos={page:p?.page||1,x:p&&Math.abs(p.x-896)<248&&Math.abs(p.y-1492)<158?p.x-268:896,
                            y:1492,width:248,height:158,pageWidth:1240,pageHeight:1754};
                        const payload={revision:a.signing.revision,stamp_position:pos,...(key==='leaves'?{status:'已核准'}:{action:'approve'})};
                        if(!p&&!a.original_pdf){
                            const root=document.createElement('div');
                            root.innerHTML='<div class="paperPad"><button class="paperStamp"></button></div><button data-reset></button><output></output><button data-prev></button><button data-next></button>';
                            payload.pages=(await approvalPaper(root,paperLines(r),r.stage,seal,null,0,a)).pages();
                        }
                        const result=await api(types[key][1]+'/'+encodeURIComponent(a.id)+'/review',post(payload));
                        links.push(`<p><a class="aqLink" href="${esc(result.pdf_url)}" download>${types[key][0]} #${esc(a.id)} · 下載 PDF</a></p>`);
                    }catch(err){failures.push('<p>'+types[key][0]+' #'+esc(a.id)+' · '+esc(err.message)+'</p>');}
                }
                modal('已核准 '+links.length+' 筆，失敗 '+failures.length+' 筆',failures.join('')+links.join(''));
                refresh();
            }catch(err){toast(err.message,'error');}
            finally{list.inert=false;}
        };
    }
    function review(r,reject,api,toast,refresh) {
        const {a,title,key,stage}=r;
        const reasons=['附件不齊','文件模糊','缺少簽名','資料不符','逾期申請','類別錯誤'];
        const who=[a.class_name,a.student_name || a.full_name,a.student_id].filter(Boolean).join('　');
        const d=modal(reject?'退回申請':'預覽並蓋章',`
            <div class="paperLayout">
            ${reject?'':`<div class="paperViewer">
                <div class="paperTools"><strong>申請表 PDF 預覽</strong><button data-prev disabled>上一頁</button><output></output><button data-next disabled>下一頁</button></div>
                <div class="paperPad"><button class="paperStamp" aria-label="拖曳印章或按方向鍵微調"></button></div>
            </div>`}
            <div class="paperSide"><small>${types[key][0]}　#${esc(a.id)}　${esc(r.time)}</small>
            <h3>${esc(title)}</h3><p>${esc(who)}</p>
            ${reject?`<h3>常見退件理由</h3><div class="aqReasons">${reasons.map(t=>'<button>'+t+'</button>').join('')}</div>`:
                `<section><div>${a.signing?.state==='pending_director'?'科主任二審':esc(stage)}<small>${a.signing?.state==='pending_staff'?'初審後送科主任':a.signing&&key!=='apps'?'核准後結案':a.next_stage?'下一關 · '+esc(a.next_stage):'核准後結案'}</small></div></section>
                <p>拖曳印章或用方向鍵微調。蓋章頁為目前顯示的頁面。</p>
                <button class="aqLink" data-reset>重設印章位置</button>
                ${a.signed_url?'<button class="aqLink" data-original>查看申請表原件</button>':''}`}
            <form>${reject&&a.signing?.state==='pending_director'?`<fieldset><legend>退回對象</legend>
            <label><input type="radio" name="target" value="staff" checked> 退回給科助重審</label>
            <label><input type="radio" name="target" value="student"> 直接退回給學生補件</label></fieldset>`:''}<label>${reject?'退回原因（必填）':'審核意見（選填）'}<textarea rows="4" maxlength="255" placeholder="${reject?'點選上方理由或輸入補件說明':'請輸入審核意見'}"></textarea></label>
            <p role="alert"></p><button class="aqPrimary">${reject?'確認退回':'確認核准並蓋章'}</button></form></div></div>`);
        const form=d.querySelector('form'),button=form.querySelector('button'),error=form.querySelector('p');
        let paper;
        if(reject){
            const note=form.querySelector('textarea');
            d.querySelectorAll('.aqReasons button').forEach(b=>b.onclick=()=>{
                const items=note.value.trim().split('、').filter(Boolean);
                if(!items.includes(b.textContent) && [...items,b.textContent].join('、').length<=255)
                    note.value=[...items,b.textContent].join('、');
                error.textContent='';note.focus();
            });
        } else {
            d.classList.add('paperDialog');
            const original=d.querySelector('[data-original]');
            if(original) original.onclick=()=>modal('申請表原件',`<iframe title="申請表原件" src="${esc(a.signed_url)}"></iframe>`);
            button.disabled=true;
            const lines=paperLines(r);
            const source=key==='apps' && a.original_pdf ? '/api/applications/'+a.id+'/stamped.pdf' : null;
            if(source) {
                d.querySelector('.paperTools strong').textContent='原始 PDF 預覽';
                original?.remove();
            }
            const sealRequest=source ? Promise.resolve({image_url:source+'?seal=1&'}) : api('/api/seals/mine');
            sealRequest.then(seal=>approvalPaper(d,lines,stage,seal,source,source?a.stamp_count:0,a)).then(result=>{
                paper=result;button.disabled=false;
            }).catch(e=>error.textContent='無法載入印章或文件，請重新開啟。'+e.message);
        }
        form.onsubmit=async ev=>{
            ev.preventDefault();
            const note=form.querySelector('textarea').value.trim();
            if(reject && !note) {error.textContent='請填寫退回原因';return;}
            button.disabled=true;
            try {
                const payload=key==='leaves'?{review_note:note,status:reject?'已退回':'已核准'}:{action:reject?'reject':'approve',note};
                if(a.signing){
                    payload.revision=a.signing.revision;
                    if(reject)payload.target=form.querySelector('input[name=target]:checked')?.value;

                }
                if(!reject){
                    payload.pages=paper.pages();
                    payload.stamp_position=paper.position();
                    d.querySelector('.paperViewer').inert=true;
                    d.querySelector('[data-reset]').disabled=true;
                    d.querySelector('.aqClose').disabled=true;
                    d.oncancel=e=>e.preventDefault();
                }
                const result=await api(types[key][1]+'/'+encodeURIComponent(a.id)+'/review',post(payload));
                if(!reject){
                    d.querySelector('.paperViewer').inert=false;
                    d.querySelector('.aqClose').disabled=false;
                    d.oncancel=null;
                }
                toast(result.message || '已完成審核');refresh();
                if(reject){d.close();return;}
                form.onsubmit=null;
                form.innerHTML='<h3>已核准蓋章</h3><a class="aqLink">下載已蓋章 PDF</a>';
                d.querySelector('h2').textContent='簽核完成';
                if(result.signature_code){
                    const code=document.createElement('p');
                    code.textContent='驗證碼 '+result.signature_code;
                    form.append(code);
                }
                const url=result.pdf_url;
                if(!url)throw Error('未取得伺服器簽核檔');
                const frame=document.createElement('iframe');
                frame.title='已蓋章 PDF';
                frame.src=url;
                d.querySelector('.paperViewer').replaceChildren(frame);
                d.querySelector('[data-reset]')?.remove();
                const link=form.querySelector('a');
                link.href=url;link.download=key+'-'+a.id+'.pdf';


            } catch(e) {
                if(!reject){
                    d.querySelector('.paperViewer').inert=false;
                    d.querySelector('.aqClose').disabled=false;
                    d.oncancel=null;
                    const reset=d.querySelector('[data-reset]');
                    if(reset)reset.disabled=false;
                }
                error.textContent=e.message;button.disabled=false;
            }
        };
    }
    async function show(active,api,toast,summary) {
        const seq=++generation,list=byId('aqList'),history=byId('aqHistory'),log=active==='doclog';
        byId('approvalSub-doclog').classList.toggle('hidden',!log);
        list.hidden=log;history.hidden=!log;
        list.textContent='正在讀取待簽案件…';
        const counts={},rows=[];
        const tabs=()=> {
            byId('aqTabs').innerHTML=['all',...Object.keys(types),'doclog'].map(k=>
                `<button aria-pressed="${k===active}" onclick="switchApprovalSubTab('${k}')">${k==='doclog'?'歷史與調閱紀錄':(k==='all'?'全部待簽核':types[k][0])+' ('+(counts[k]??'…')+')'}</button>`).join('');
        };
        tabs();
        if(log) {
            history.textContent='正在讀取簽核紀錄…';
            api('/api/admin/audit-logs?table_name=approval').then(({data})=>{
                history.innerHTML='<h3>簽核與原件調閱紀錄</h3>'+ (data.map(x=>`<p>${esc(x.changed_at)}　${esc(x.record_id.replace(/^([a-z]+)-/,(_,k)=>(types[k]?.[0] || k)+' #'))}　${esc(x.action)}　${esc(x.changed_by)}（${esc(x.after_json?.account)}）　${esc(x.ip_address)}
                ${x.signature_code?'<br>驗證碼 '+esc(x.signature_code):''}
                ${x.file_hash_sha256?'<br><code style="overflow-wrap:anywhere">SHA-256 '+esc(x.file_hash_sha256)+'</code>':''}</p>`).join('') || '暫無紀錄');
            }).catch(e=>history.textContent=e.message);
        }
        const failed=[];let director=false;
        await Promise.all(Object.entries(types).map(async ([key,[label,path,status]])=>{
            try {
                const res=await api(path+(key==='scholarships'?'':'/review')+'?status='+encodeURIComponent(status)+'&paper=1');
                director ||= res.director;
                const items=res.data.filter(a=>a.can_review!==false).map(a=>normalize(key,a));
                rows.push(...items);counts[key]=items.length;
            } catch(e) {counts[key]='—';failed.push(label);}
        }));
        if(seq!==generation)return;
        counts.all=failed.length?'—':rows.length;tabs();
        if(log)return;
        const visible=rows.filter(r=>active==='all'||r.key===active).sort((x,y)=>Date.parse(x.time.replace(' ','T'))-Date.parse(y.time.replace(' ','T')));
        list.innerHTML=(failed.length?`<p role="alert">${failed.join('、')}讀取失敗，請重新整理</p>`:'')+
            (director?`<h3>科主任二審簽核中心 <small>待簽 ${visible.length} 筆</small> <button class="aqPrimary" data-batch hidden></button></h3>
            <div class="aqScroll"><table><thead><tr><th><input type="checkbox" data-all aria-label="全選本分類"></th>
            <th>申請類別 / 單號</th><th>申請人資訊</th><th>申請摘要與初審紀錄</th><th>後續流向</th><th>操作</th>
            </tr></thead><tbody>${visible.map(directorRow).join('')||'<tr><td colspan="6">目前沒有待二審案件</td></tr>'}</tbody></table></div>`:
            `<h3>待簽核申請列表 <small>依申請時間由舊到新</small></h3><div class="aqScroll"><table><thead><tr>
            <th>申請單號 / 時間 ↑</th><th>申請類別</th><th>申請人資訊</th><th>申請摘要 / 附件</th><th>目前關卡</th><th>操作</th>
            </tr></thead><tbody>${visible.map(row).join('') || '<tr><td colspan="6">目前無可顯示案件</td></tr>'}</tbody></table></div>`);
        list.onchange=null;
        if(director)setupBatch(list,visible,api,toast,()=>{switchApprovalSubTab(active);summary();});
        list.onclick=e=>{
            const b=e.target.closest('button[data-i]');
            if(!b)return;
            const r=visible[b.dataset.i];
            if(b.hasAttribute('data-file'))attachment(r,b.dataset.file,api);
            else review(r,b.hasAttribute('data-return'),api,toast,()=>{switchApprovalSubTab(active);summary();});
        };
    }
    return {show};
})();
