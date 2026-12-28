// The on-screen page and exported PDF use the same A4 pixel coordinates.
window.approvalPaper = async function(root, lines, stage, seal, source, offset=0, item={}) {
    const W=1240,H=1754,sw=248,sh=158;
    const pages=[];
    const fixed=item.signing?.staff?.position;
    const startX=item.signing?.state==='pending_staff'?326:896;
    const defaultX=fixed && Math.abs(fixed.x-startX)<sw && Math.abs(fixed.y-1492)<sh?fixed.x-sw-20:startX;
    let ctx,y,page=0,x=W-sw-96,top=H-sh-104;
    const pad=root.querySelector('.paperPad'), stamp=root.querySelector('.paperStamp');
    const image=new Image();
    image.src=seal.image_url ? seal.image_url+(source?'t=':'?t=')+Date.now() :
        'data:image/svg+xml;charset=utf-8,'+encodeURIComponent(seal.svg.replace('<svg ', '<svg xmlns="http://www.w3.org/2000/svg" '));
    await image.decode();
    stamp.append(image);
    function addPage(){
        const canvas=document.createElement('canvas');
        canvas.width=W;canvas.height=H;
        ctx=canvas.getContext('2d');
        ctx.fillStyle='white';ctx.fillRect(0,0,W,H);
        ctx.fillStyle='#003876';ctx.font='bold 34px sans-serif';
        ctx.fillText('康寧大學　｜　校務申請表',76,90);
        ctx.font='24px sans-serif';ctx.fillText('第 '+(pages.length+1)+' 頁',1040,90);
        ctx.fillRect(76,124,W-152,4);
        ctx.strokeStyle='#8498b0';ctx.lineWidth=2;ctx.strokeRect(76,H-292,W-152,212);
        if(item.signing){
            ctx.fillText('科助初審',106,H-235);
            ctx.fillText('科主任 / 單位主管',646,H-235);
        }else ctx.fillText(stage+' · 簽核欄',106,H-235);
        y=196;pages.push(canvas);
    }
    if(item.pages){
        for(const raw of item.pages){
            const source=new Image();
            source.src='data:image/jpeg;base64,'+raw;
            await source.decode();
            addPage();
            ctx.drawImage(source,0,0);
        }
    }else if(!source)addPage();
    for (const [label,value] of item.pages||source?[]:lines) {
        if(value==null || String(value).trim()==='')continue;
        for(const paragraph of String(value).split('\n')){
            let line='';
            function flush(){
                if(y>H-360)addPage();
                ctx.font='bold 26px sans-serif';ctx.fillStyle='#46617d';
                ctx.fillText(label,76,y,255);
                ctx.font='29px sans-serif';ctx.fillStyle='#172b45';
                ctx.fillText(line,365,y);
                y+=49;line='';
            }
            ctx.font='29px sans-serif';
            for(const ch of paragraph){
                if(ctx.measureText(line+ch).width>790)flush();
                line+=ch;
            }
            flush();
        }
        y+=18;
    }
    function move(nx,ny){
        if(fixed && fixed.page===page+1 && Math.abs(nx-fixed.x)<sw && Math.abs(ny-fixed.y)<sh)return;
        x=Math.round(Math.max(0,Math.min(nx,W-sw)));
        top=Math.round(Math.max(0,Math.min(ny,H-sh)));
        Object.assign(stamp.style,{left:x/W*100+'%',top:top/H*100+'%',width:sw/W*100+'%',height:sh/H*100+'%'});
    }
    const submit=root.querySelector('form button');
    const error=root.querySelector('[role=alert]');
    async function display(n){
        if(source){
            submit.disabled=true;
            root.querySelector('[data-prev]').disabled=true;
            root.querySelector('[data-next]').disabled=true;
            error.textContent='正在載入原始 PDF…';
            try {
                const result=await fetch(source+'?page='+(n+1),{cache:'no-store'});
                if(!result.ok)throw Error((await result.json()).message);
                const src=URL.createObjectURL(await result.blob());
                const img=new Image();
                img.alt='原始申請表第 '+(n+1)+' 頁';
                img.src=src;
                try {await img.decode();} finally {URL.revokeObjectURL(src);}
                pages.length=Number(result.headers.get('X-Page-Count'));
                pages[page]=null;
                pages[n]=img;
                img.style.width='100%';
                img.style.display='block';
                pad.style.aspectRatio=img.naturalWidth+'/'+img.naturalHeight;
                pad.style.maxWidth=(72*img.naturalWidth/img.naturalHeight)+'vh';
                error.textContent='';
                submit.disabled=false;
            } catch(e) {
                error.textContent='無法預覽原始 PDF，請重新開啟。'+e.message;
                throw e;
            }
        }
        page=n;
        if(fixed?.page===n+1)move(defaultX,1492);
        pad.replaceChildren(pages[n],stamp);
        root.querySelector('output').textContent=(n+1)+' / '+pages.length;
        root.querySelector('[data-prev]').disabled=n===0;
        root.querySelector('[data-next]').disabled=n===pages.length-1;
    }
    root.querySelector('[data-prev]').onclick=()=>display(page-1);
    root.querySelector('[data-next]').onclick=()=>display(page+1);
    root.querySelector('[data-reset]').onclick=()=>move(defaultX,1492);
    await display((fixed?.page||1)-1);if(item.signing)move(defaultX,1492);else move(x-(offset%4)*264,top-Math.floor(offset/4)*170);
    stamp.onpointerdown=e=>{
        e.preventDefault();stamp.setPointerCapture(e.pointerId);
        const rect=pad.getBoundingClientRect(),sx=x,sy=top;
        stamp.onpointermove=m=>{
            if(stamp.hasPointerCapture(m.pointerId))move(sx+(m.clientX-e.clientX)*W/rect.width,sy+(m.clientY-e.clientY)*H/rect.height);
        };
    };
    stamp.onkeydown=e=>{
        const delta={ArrowLeft:[-4,0],ArrowRight:[4,0],ArrowUp:[0,-4],ArrowDown:[0,4]}[e.key];
        if(delta){e.preventDefault();move(x+delta[0],top+delta[1]);}
    };
    return {
        pages:()=>source||item.pages?undefined:pages.map(c=>c.toDataURL('image/jpeg',.95).split(',')[1]),
        position:()=>({page:page+1,x,y:top,width:sw,height:sh,pageWidth:W,pageHeight:H}),
    };
};
