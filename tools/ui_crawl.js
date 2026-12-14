// 瀏覽器實測：用 Chrome DevTools Protocol 開無頭 Chrome，每種身分登入後把每個頁面、每個分頁都點一次，
// 收集 JS 例外、console.error、HTTP 5xx、載入失敗。由 tools/ui_crawl.py 呼叫：node ui_crawl.js <chrome路徑> <網址>
// 另外檢查響應式版面 (12/12 硬性規定：文字絕對不能凸出去)：每個頁面在 360／390／768／1024px 寬、
// 每個分頁在 360px 寬，整頁比視窗寬就記一筆「版面凸出去」，並列出凸出去的元素。
// 結果最後一行印 JSON ({"problems":[...]}) 給 Python 解析。
const { spawn } = require('child_process');
const os = require('os'), path = require('path'), fs = require('fs');
const CHROME = process.argv[2];
const BASE = process.argv[3] || 'http://127.0.0.1:8099';
// 每次用不同的除錯 port，上一次沒關乾淨的 Chrome 不會被誤接
const PORT = 9300 + Math.floor(Math.random() * 600);
const sleep = ms => new Promise(r => setTimeout(r, ms));
const ACCOUNTS = [
  ['訪客(未登入)', null, ['/', '/login', '/announcements']],
  ['學生', 'S112001', ['/']], ['學生B', 'S112005', ['/']], ['家長', 'parent1', ['/']], ['老師', 'teacher1', ['/']],
  ['宿舍行政', 'dorm_demo', ['/']], ['行政人員', 'staff_admin', ['/', '/staff-admin', '/admin-workbench', '/announcements']],
  ['管理員', 'admin', ['/', '/admin', '/admin-core', '/staff-admin']],
];
(async () => {
  const prof = fs.mkdtempSync(path.join(os.tmpdir(), 'uichrome-'));
  const chrome = spawn(CHROME, ['--headless=new', `--remote-debugging-port=${PORT}`, '--disable-gpu', `--user-data-dir=${prof}`, '--no-first-run', '--window-size=1366,900', 'about:blank'], { stdio: 'ignore' });
  let ver; for (let i = 0; i < 40 && !ver; i++) { try { ver = await (await fetch(`http://127.0.0.1:${PORT}/json/version`)).json(); } catch { await sleep(250); } }
  const ws = new WebSocket(ver.webSocketDebuggerUrl);
  await new Promise(r => ws.onopen = r);
  let id = 0; const pending = new Map(); const listeners = [];
  ws.onmessage = ev => { const m = JSON.parse(ev.data); if (m.id && pending.has(m.id)) { pending.get(m.id)(m); pending.delete(m.id); } else listeners.forEach(f => f(m)); };
  const send = (method, params = {}, sessionId) => new Promise(r => { const i = ++id; pending.set(i, r); ws.send(JSON.stringify({ id: i, method, params, sessionId })); });
  const problems = [];
  for (const [label, user, pages] of ACCOUNTS) {
    const { result: { browserContextId } } = await send('Target.createBrowserContext');
    const { result: { targetId } } = await send('Target.createTarget', { url: 'about:blank', browserContextId });
    const { result: { sessionId } } = await send('Target.attachToTarget', { targetId, flatten: true });
    let where = '';
    const seen = new Set();
    const add = (kind, text) => { const k = `${label}|${where}|${text}`; if (!seen.has(k)) { seen.add(k); problems.push({ label, where, kind, text }); } };
    const handler = m => {
      if (m.sessionId !== sessionId) return;
      if (m.method === 'Runtime.exceptionThrown') { const d = m.params.exceptionDetails; add('例外', (d.exception?.description || d.text).split('\n').slice(0, 2).join(' ') + ` @${(d.url || '').replace(BASE, '')}:${d.lineNumber}`); }
      if (m.method === 'Runtime.consoleAPICalled' && m.params.type === 'error') add('console.error', m.params.args.map(a => a.value ?? a.description ?? '').join(' ').slice(0, 300));
      if (m.method === 'Network.responseReceived' && m.params.response.status >= 500) add('HTTP ' + m.params.response.status, m.params.response.url.replace(BASE, ''));
      if (m.method === 'Network.loadingFailed' && !m.params.canceled && !/net::ERR_ABORTED/.test(m.params.errorText)) add('載入失敗', m.params.errorText + ' ' + (m.params.type || ''));
    };
    listeners.push(handler);
    await send('Runtime.enable', {}, sessionId); await send('Network.enable', {}, sessionId); await send('Page.enable', {}, sessionId);
    const evalJs = async expr => (await send('Runtime.evaluate', { expression: expr, awaitPromise: true, returnByValue: true }, sessionId)).result?.result?.value;
    // 版面寬度檢查：整頁 scrollWidth 比視窗寬就算失敗，順便找出最外層凸出去的元素方便修
    const WIDTH_PROBE = `(()=>{const W=innerWidth,sw=document.documentElement.scrollWidth;if(sw<=W+1)return null;
      const bad=[...document.body.querySelectorAll('*')].filter(e=>{const r=e.getBoundingClientRect();return r.width>0&&r.height>0&&r.right>W+1&&getComputedStyle(e).position!=='fixed'})
        .filter((e,_,all)=>!all.some(o=>o!==e&&o.contains(e)));
      const name=e=>e.tagName.toLowerCase()+(e.id?'#'+e.id:'')+(typeof e.className==='string'&&e.className?'.'+e.className.trim().split(/\\s+/).slice(0,2).join('.'):'');
      return sw+'px：'+bad.slice(0,3).map(name).join('、');})()`;
    const setWidth = async w => { await send('Emulation.setDeviceMetricsOverride', { width: w, height: 800, deviceScaleFactor: 1, mobile: w < 768 }, sessionId); await sleep(500); };
    const checkWidth = async w => { const bad = await evalJs(WIDTH_PROBE); if (bad) add('版面凸出去', `${w}px 寬整頁變 ${bad}`); };
    const go = async url => { where = url; await send('Page.navigate', { url: BASE + url }, sessionId); await sleep(2500); };
    await go('/login');
    if (user) {
      const r = await evalJs(`fetch('/api/auth/login',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({username:'${user}',password:'123456'}),credentials:'include'}).then(r=>r.status)`);
      if (r !== 200) add('登入失敗', `${user} -> ${r}`);
    }
    let tabsClicked = 0;
    for (const p of pages) {
      await go(p);
      const tabs = await evalJs(`[...new Set([...document.querySelectorAll('[data-tab]')].map(e=>e.dataset.tab))]`) || [];
      for (const t of tabs) {
        where = `${p} → ${t}`;
        await evalJs(`(()=>{const e=[...document.querySelectorAll('[data-tab="${t}"]')].find(x=>x.onclick||x.getAttribute('onclick'));if(e){e.click();}else if(typeof switchTab==='function'){switchTab('${t}')}})()`);
        await sleep(900); tabsClicked++;
      }
      where = p;
      // 響應式：這頁在四種寬度、每個分頁在手機寬度都不能凸出去
      await go(p);
      for (const w of [360, 390, 768, 1024]) { await setWidth(w); where = `${p} @${w}px`; await checkWidth(w); }
      await setWidth(360);
      for (const t of tabs) {
        where = `${p} → ${t} @360px`;
        await evalJs(`(()=>{if(typeof switchTab==='function'){switchTab('${t}')}})()`);
        await sleep(500); await checkWidth(360);
      }
      await send('Emulation.clearDeviceMetricsOverride', {}, sessionId);
      where = p;
    }
    console.error(`   ${label}：${pages.length} 個頁面、${tabsClicked} 個分頁`);
    listeners.splice(listeners.indexOf(handler), 1);
    await send('Target.disposeBrowserContext', { browserContextId });
  }
  console.log(JSON.stringify({ problems }));
  await send('Browser.close').catch(() => {}); ws.close(); chrome.kill();
  process.exit(0);
})().catch(e => { console.error(e); process.exit(1); });
// 整支最多跑 20 分鐘，卡住就自己結束
setTimeout(() => { console.error('逾時'); process.exit(1); }, 20 * 60 * 1000).unref();
