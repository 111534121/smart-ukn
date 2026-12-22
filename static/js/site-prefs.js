// 網站偏好：黑暗模式、介面語言 (中文 / English / 日本語 / 한국어 / Tiếng Việt / Bahasa Indonesia)
// - 放在 <head> 越早載入越好：先套用深色，畫面才不會先白一下再變黑
// - 存在這台電腦的瀏覽器 (localStorage)；無痕模式存不了就只在這次有效
// - 翻譯只翻選單、頁首、按鈕、標題等常用字 (字典在 i18n-dict.js)；各功能頁的內容、資料維持中文
//   做法：整頁掃一次文字，和字典「完全一樣」的才換；之後畫面有新內容 (MutationObserver) 也照樣換
//   換掉前記住原本的中文，切回中文時還原，不會把資料改掉
// - 12/22：公告、規章等內容交給瀏覽器翻譯 (Chrome、Edge 的翻譯提示)
//   <html lang> 一律維持中文 (改掉的話瀏覽器以為整頁已經是那個語言，就不會跳翻譯提示)；我們翻好的元素各自標 lang
//   系統名稱、學號、分機、電話、單號、網址標 translate="no"，瀏覽器翻譯時不會亂改
//   選了非中文時，內容區上方提示「公告與規章為中文，可以使用瀏覽器的翻譯功能」，按 ✕ 關掉並記住
(function () {
    'use strict';
    const THEME_KEY = 'ukn-theme';
    const LANG_KEY = 'ukn-lang';   // 校慶跑馬燈 (anniversary.js) 也用這個，選一次兩邊一致
    const LANGS = [['zh', '中文'], ['en', 'English'], ['ja', '日本語'], ['ko', '한국어'], ['vi', 'Tiếng Việt'], ['id', 'Indonesia']];
    const HTML_LANG = { zh: 'zh-Hant', en: 'en', ja: 'ja', ko: 'ko', vi: 'vi', id: 'id' };
    const DICT_INDEX = { en: 0, ja: 1, ko: 2, vi: 3, id: 4 };   // 字典每列的順序

    const store = {
        get(k) { try { return localStorage.getItem(k); } catch (e) { return null; } },
        set(k, v) { try { localStorage.setItem(k, v); } catch (e) { /* 無痕模式：這次有效 */ } },
    };
    const root = document.documentElement;

    // ---------- 黑暗模式 ----------
    // 沒選過就跟著手機／電腦的系統設定；按過一次就記住自己選的
    function systemDark() {
        try { return window.matchMedia('(prefers-color-scheme: dark)').matches; } catch (e) { return false; }
    }
    function currentTheme() {
        const saved = store.get(THEME_KEY);
        return saved === 'dark' || saved === 'light' ? saved : (systemDark() ? 'dark' : 'light');
    }
    function applyTheme(theme) {
        root.dataset.theme = theme === 'dark' ? 'dark' : 'light';
        const meta = document.querySelector('meta[name="theme-color"]');
        if (meta) {
            if (!meta.dataset.light) meta.dataset.light = meta.getAttribute('content') || '#003377';
            meta.setAttribute('content', theme === 'dark' ? '#0f1722' : meta.dataset.light);
        }
        refreshControls();
    }
    function toggleTheme() {
        const next = currentTheme() === 'dark' ? 'light' : 'dark';
        store.set(THEME_KEY, next);
        applyTheme(next);
    }
    applyTheme(currentTheme());
    try {
        window.matchMedia('(prefers-color-scheme: dark)').addEventListener('change', () => {
            if (!store.get(THEME_KEY)) applyTheme(currentTheme());
        });
    } catch (e) { /* 舊瀏覽器 */ }

    // ---------- 語言 ----------
    let lang = LANGS.some(l => l[0] === store.get(LANG_KEY)) ? store.get(LANG_KEY) : 'zh';
    root.dataset.lang = lang;   // <html lang> 不動 (見檔案開頭)

    const SKIP = new Set(['SCRIPT', 'STYLE', 'TEXTAREA', 'CODE', 'PRE', 'NOSCRIPT', 'TEMPLATE']);
    const ATTRS = ['placeholder', 'title', 'aria-label'];
    const textOrig = new WeakMap();   // 文字節點 → 原本的中文
    const textMine = new WeakMap();   // 文字節點 → 我們換上去的譯文 (程式之後自己改了字就以新的為準)
    const attrOrig = new WeakMap();   // 元素 → { 屬性: [原文, 譯文] }
    // 字典查不到整句時，句子裡這些名稱還是換掉 (網站名稱、校名)
    const PHRASES = ['康寧大學資管科智慧校園服務平台', '資管科智慧校園服務平台', '資管科智慧校園', '康寧大學'];

    function dict() { return window.UKN_I18N || {}; }
    function word(key) {
        const row = dict()[key];
        return row ? row[DICT_INDEX[lang]] || null : null;
    }
    // 前後的圖示、箭頭、冒號不算在字典裡：「📣 證照學分抵免提醒」「互動服務 ▾」「字級：」都查得到
    const EDGE = /^([^\p{L}\p{N}]*)(.*?)([\s▾▸↗➔›…：:]*)$/su;
    function translate(text) {
        if (!text || !/[一-鿿]/.test(text)) return null;
        const m = text.match(EDGE);
        if (!m || !m[2]) return null;
        const hit = word(m[2]);
        if (hit) {
            // 全形冒號只有日文照用，其他語言換成半形「: 」
            return m[1] + hit + (lang === 'ja' ? m[3] : m[3].replace(/：/g, ': '));
        }
        let out = text, changed = false;
        PHRASES.forEach(p => {
            const t = out.includes(p) && word(p);
            if (t) { out = out.split(p).join(t); changed = true; }
        });
        return changed ? out : null;
    }

    // 頁面本來就標了不要翻的 (語言選單等)；我們為了瀏覽器翻譯加的 (data-ukn-keep) 不算
    function foreignKeep(el) {
        return (el.getAttribute('translate') === 'no' && !el.hasAttribute('data-ukn-keep')) || el.classList.contains('notranslate');
    }

    // 我們翻好的字：所在元素標上那個語言 (只有這段字是元素裡唯一的字時才標，避免把旁邊的中文也標錯)
    const langMarked = new WeakSet();
    function markLang(el, text) {
        if (!el || el === document.body) return;
        if (lang === 'zh') {
            if (langMarked.has(el)) { el.removeAttribute('lang'); langMarked.delete(el); }
            return;
        }
        if (text != null && el.textContent.trim() !== text.trim()) return;
        if (el.hasAttribute('lang') && !langMarked.has(el)) return;   // 頁面自己標的不動
        el.setAttribute('lang', HTML_LANG[lang]);
        langMarked.add(el);
    }

    function skipElement(el) {
        for (let e = el; e && e !== document.body; e = e.parentElement) {
            if (SKIP.has(e.tagName) || e.isContentEditable || foreignKeep(e)) return true;
        }
        return false;
    }

    function doText(node) {
        let orig = textOrig.get(node);
        if (orig !== undefined && textMine.get(node) !== node.nodeValue) {
            // 畫面程式自己改過這段字：新的字才是原文
            orig = undefined;
            textOrig.delete(node);
        }
        if (lang === 'zh') {
            if (orig !== undefined) { node.nodeValue = orig; textOrig.delete(node); textMine.delete(node); markLang(node.parentElement); }
            return;
        }
        const base = orig !== undefined ? orig : node.nodeValue;
        const t = translate(base);
        if (t == null) return;
        if (orig === undefined) textOrig.set(node, base);
        textMine.set(node, t);
        if (node.nodeValue !== t) node.nodeValue = t;
        markLang(node.parentElement, t);
    }

    function doAttrs(el) {
        let saved = attrOrig.get(el);
        ATTRS.forEach(a => {
            const cur = el.getAttribute(a);
            if (cur == null) return;
            let pair = saved && saved[a];
            if (pair && pair[1] !== cur) pair = null;   // 程式改過屬性
            if (lang === 'zh') {
                if (pair) { el.setAttribute(a, pair[0]); delete saved[a]; markLang(el); }
                return;
            }
            const base = pair ? pair[0] : cur;
            const t = translate(base);
            if (t == null) return;
            if (!saved) { saved = {}; attrOrig.set(el, saved); }
            saved[a] = [base, t];
            if (cur !== t) el.setAttribute(a, t);
            if (!/[一-鿿]/.test(el.textContent || '')) markLang(el);   // 輸入框、圖示按鈕這種沒有中文字的元素
        });
    }

    function walk(start) {
        if (!start) return;
        if (start.nodeType === 3) {
            if (start.parentElement && !skipElement(start.parentElement)) doText(start);
            return;
        }
        if (start.nodeType !== 1 || skipElement(start)) return;
        doAttrs(start);
        const tw = document.createTreeWalker(start, NodeFilter.SHOW_TEXT | NodeFilter.SHOW_ELEMENT, {
            acceptNode(n) {
                if (n.nodeType === 1) {
                    if (SKIP.has(n.tagName) || foreignKeep(n) || n.isContentEditable) return NodeFilter.FILTER_REJECT;
                    return NodeFilter.FILTER_ACCEPT;
                }
                return NodeFilter.FILTER_ACCEPT;
            },
        });
        let n = tw.nextNode();
        while (n) {
            if (n.nodeType === 3) doText(n); else doAttrs(n);
            n = tw.nextNode();
        }
    }

    let titleOrig = null, titleMine = null;
    function doTitle() {
        if (titleMine !== document.title) titleOrig = document.title;
        const t = lang === 'zh' ? titleOrig : (translate(titleOrig) || titleOrig);
        titleMine = t;
        if (document.title !== t) document.title = t;
    }

    let observer = null;
    function startObserver() {
        if (observer || !document.body) return;
        observer = new MutationObserver(records => {
            records.forEach(r => { if (r.type === 'childList') r.addedNodes.forEach(protect); });
            if (lang === 'zh' && !records.some(r => r.type === 'characterData')) return;
            records.forEach(r => {
                if (r.type === 'childList') r.addedNodes.forEach(walk);
                else if (r.type === 'characterData') {
                    if (textMine.get(r.target) !== r.target.nodeValue && r.target.parentElement && !skipElement(r.target.parentElement)) doText(r.target);
                } else if (r.type === 'attributes') {
                    if (!skipElement(r.target)) doAttrs(r.target);
                }
            });
            if (document.title !== titleMine) doTitle();
        });
        observer.observe(document.body, { childList: true, characterData: true, subtree: true, attributes: true, attributeFilter: ATTRS });
    }

    function translatePage() {
        if (!document.body) return;
        walk(document.body);
        doTitle();
        showTip();
    }

    // ---------- 瀏覽器翻譯：不該被翻的字 ----------
    // 系統名稱 (整個元素就是這個名稱時)；學號、分機、電話、單號、網址 (句子裡的也會包起來)
    const SYSTEM_NAMES = ['康寧大學資管科智慧校園服務平台', '資管科智慧校園服務平台', '資管科智慧校園', '學生學習與校務服務系統',
        '學生資訊系統', '學務系統', '諮商申請系統', 'Moodle', 'LINE', 'Smart UKN'];
    const KEEP_PATTERNS = [
        /https?:\/\/[^\s<>"'，。、）)]+/g,                       // 網址
        /\bwww\.[^\s<>"'，。、）)]+/g,
        /\b0\d{1,2}-\d{3,4}-\d{4}\b/g,                          // 電話 02-2632-1181
        /分機\s*(\d+(?:\s*(?:[,，、／/]|～|~|-)\s*\d+)*)/g,       // 分機 440～443 (只保護號碼，「分機」照樣翻)
        /\b[A-Z]\d{6}\b|\b1\d{8}\b/g,                            // 學號 S112001、111534130
        /#\d+\b|\bUKN-[0-9A-F]{8}\b/g,                            // 單號 #123、簽章碼
    ];
    function keepEl(el) {
        el.setAttribute('translate', 'no');
        el.setAttribute('data-ukn-keep', '');
    }
    function protectText(node) {
        const text = node.nodeValue;
        if (!text || text.length < 3 || !/\d|http|www/i.test(text)) return;
        const parent = node.parentElement;
        if (!parent || parent.closest('[translate="no"],.notranslate,script,style,textarea,code,pre') || parent.isContentEditable) return;
        const hits = [];
        KEEP_PATTERNS.forEach(re => {
            re.lastIndex = 0;
            let m;
            while ((m = re.exec(text))) {
                const part = m[1] || m[0];
                const start = m.index + m[0].indexOf(part);
                hits.push([start, start + part.length]);
                if (!m[0]) re.lastIndex++;
            }
        });
        if (!hits.length) return;
        hits.sort((a, b) => a[0] - b[0]);
        // 整段字都是要保護的 (例如只有學號的格子)：直接標在元素上，不拆字
        if (hits.length === 1 && text.trim() === text.slice(hits[0][0], hits[0][1]) && parent.childNodes.length === 1) { keepEl(parent); return; }
        const frag = document.createDocumentFragment();
        let at = 0;
        hits.forEach(([a, b]) => {
            if (a < at) return;   // 重疊 (網址裡的數字)
            if (a > at) frag.appendChild(document.createTextNode(text.slice(at, a)));
            const span = document.createElement('span');
            keepEl(span);
            span.textContent = text.slice(a, b);
            frag.appendChild(span);
            at = b;
        });
        if (at < text.length) frag.appendChild(document.createTextNode(text.slice(at)));
        parent.replaceChild(frag, node);
    }
    function protect(start) {
        if (!start || !document.body) return;
        if (start.nodeType === 3) {
            if (!textOrig.has(start)) protectText(start);   // 我們翻過的字不拆 (切回中文要還原)
            return;
        }
        if (start.nodeType !== 1 || start.closest('[translate="no"]')) return;
        const els = [start, ...start.querySelectorAll('*')];
        els.forEach(el => {
            if (el.children.length || el.closest('[translate="no"]')) return;
            const own = (textOrig.has(el.firstChild) ? textOrig.get(el.firstChild) : el.textContent || '').trim();
            if (SYSTEM_NAMES.includes(own) || el.classList.contains('font-mono')) keepEl(el);
        });
        const tw = document.createTreeWalker(start, NodeFilter.SHOW_TEXT);
        const nodes = [];
        for (let n = tw.nextNode(); n; n = tw.nextNode()) nodes.push(n);
        nodes.forEach(n => { if (!textOrig.has(n)) protectText(n); });
    }

    // ---------- 提示：內容可以用瀏覽器翻譯 ----------
    const TIP_KEY = 'ukn-translate-tip-closed';
    const TIP = {
        en: ['Announcements and regulations are in Chinese. You can use your browser\'s translate feature.', 'Close'],
        ja: ['お知らせと規則は中国語です。ブラウザの翻訳機能をご利用いただけます。', '閉じる'],
        ko: ['공지사항과 규정은 중국어로 되어 있습니다. 브라우저의 번역 기능을 이용할 수 있습니다.', '닫기'],
        vi: ['Thông báo và quy định được viết bằng tiếng Trung. Bạn có thể dùng tính năng dịch của trình duyệt.', 'Đóng'],
        id: ['Pengumuman dan peraturan ditulis dalam bahasa Mandarin. Anda dapat menggunakan fitur terjemahan browser.', 'Tutup'],
    };
    function showTip() {
        const old = document.getElementById('ukn-translate-tip');
        if (lang === 'zh' || store.get(TIP_KEY) === '1') { if (old) old.remove(); return; }
        const main = document.querySelector('main');
        if (!main) return;
        const [text, close] = TIP[lang];
        const tip = old || document.createElement('div');
        tip.id = 'ukn-translate-tip';
        tip.setAttribute('role', 'note');
        tip.setAttribute('translate', 'no');   // 已經是選的語言，瀏覽器不要再翻
        tip.setAttribute('lang', HTML_LANG[lang]);
        tip.className = 'ukn-translate-tip';
        if (!document.getElementById('ukn-translate-tip-style')) {   // 沒有 Tailwind 的頁面也一樣
            const st = document.createElement('style');
            st.id = 'ukn-translate-tip-style';
            st.textContent = '.ukn-translate-tip{display:flex;align-items:flex-start;gap:8px;margin:0 0 12px;border:1px solid #bae6fd;border-radius:8px;background:#f0f9ff;padding:8px 12px;font-size:14px;line-height:1.5;color:#0c4a6e;width:100%;box-sizing:border-box}'
                + '.ukn-translate-tip>span:nth-child(2){flex:1;min-width:0;overflow-wrap:anywhere}'
                + '.ukn-translate-tip button{border:0;background:transparent;color:inherit;font-size:16px;line-height:1;padding:2px 6px;cursor:pointer;border-radius:4px}'
                + '.ukn-translate-tip button:focus-visible{outline:2px solid currentColor}'
                + 'html[data-theme="dark"] .ukn-translate-tip{background:rgba(14,165,233,.12);border-color:rgba(56,189,248,.35);color:#e0f2fe}';
            document.head.appendChild(st);
        }
        tip.innerHTML = '<span aria-hidden="true">🌐</span><span></span><button type="button">✕</button>';
        tip.children[1].textContent = text;
        const btn = tip.querySelector('button');
        btn.setAttribute('aria-label', close);
        btn.title = close;
        btn.onclick = () => { store.set(TIP_KEY, '1'); tip.remove(); };
        if (!old) main.prepend(tip);
    }

    function setLang(next) {
        if (!LANGS.some(l => l[0] === next) || next === lang) return;
        lang = next;
        store.set(LANG_KEY, next);
        root.dataset.lang = next;
        translatePage();
        refreshControls();
        try { window.dispatchEvent(new CustomEvent('ukn:langchange', { detail: { lang: next } })); } catch (e) { /* 舊瀏覽器 */ }
    }

    // ---------- 開關按鈕 ----------
    const ICON = {
        moon: '<path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8Z"/>',
        sun: '<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/>',
        globe: '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3a14 14 0 0 1 0 18M12 3a14 14 0 0 0 0 18"/>',
    };
    const svg = (name, cls) => `<svg class="${cls} shrink-0" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${ICON[name]}</svg>`;
    // 按鈕上的字照目前語言顯示 (按鈕本身不走字典，避免切換時被翻兩次)
    const LABEL = {
        dark: { zh: '深色', en: 'Dark', ja: 'ダーク', ko: '다크', vi: 'Tối', id: 'Gelap' },
        light: { zh: '淺色', en: 'Light', ja: 'ライト', ko: '라이트', vi: 'Sáng', id: 'Terang' },
        toDark: { zh: '切換成深色 (黑暗模式)', en: 'Switch to dark mode', ja: 'ダークモードに切り替え', ko: '다크 모드로 전환', vi: 'Chuyển sang chế độ tối', id: 'Beralih ke mode gelap' },
        toLight: { zh: '切換成淺色', en: 'Switch to light mode', ja: 'ライトモードに切り替え', ko: '라이트 모드로 전환', vi: 'Chuyển sang chế độ sáng', id: 'Beralih ke mode terang' },
        lang: { zh: '語言', en: 'Language', ja: '言語', ko: '언어', vi: 'Ngôn ngữ', id: 'Bahasa' },
        langNote: { zh: '選單和按鈕會換成選的語言；公告與規章維持中文，可用瀏覽器翻譯', en: 'Menus and buttons switch language; announcements and regulations stay in Chinese (use your browser to translate)', ja: 'メニューとボタンのみ翻訳されます。お知らせと規則は中国語のままです（ブラウザで翻訳できます）', ko: '메뉴와 버튼만 번역됩니다. 공지와 규정은 중국어로 유지됩니다 (브라우저 번역 이용 가능)', vi: 'Chỉ menu và nút được dịch; thông báo và quy định vẫn bằng tiếng Trung (có thể dùng trình duyệt để dịch)', id: 'Hanya menu dan tombol yang diterjemahkan; pengumuman dan peraturan tetap berbahasa Mandarin (gunakan browser untuk menerjemahkan)' },
    };
    const L = key => LABEL[key][lang] || LABEL[key].zh;
    const langOptions = () => LANGS.map(([v, n]) => `<option value="${v}"${v === lang ? ' selected' : ''}>${n}</option>`).join('');

    function refreshControls() {
        const dark = root.dataset.theme === 'dark';
        document.querySelectorAll('[data-ukn-theme-btn]').forEach(b => {
            b.setAttribute('aria-pressed', String(dark));
            b.title = dark ? L('toLight') : L('toDark');
            b.setAttribute('aria-label', b.title);
            const icon = b.querySelector('[data-icon]');
            if (icon) icon.innerHTML = svg(dark ? 'sun' : 'moon', icon.dataset.icon);
            const text = b.querySelector('[data-text]');
            if (text) text.textContent = dark ? L('light') : L('dark');
        });
        document.querySelectorAll('[data-ukn-lang-select]').forEach(s => {
            if (s.value !== lang) s.value = lang;
            s.title = L('langNote');
            s.setAttribute('aria-label', L('lang'));
        });
        document.querySelectorAll('[data-ukn-lang-text]').forEach(t => { t.textContent = L('lang'); });
    }

    function bindSelect(scope) {
        scope.querySelectorAll('[data-ukn-lang-select]').forEach(s => {
            if (s.dataset.bound) return;
            s.dataset.bound = '1';
            s.addEventListener('change', () => setLang(s.value));
        });
        scope.querySelectorAll('[data-ukn-theme-btn]').forEach(b => {
            if (b.dataset.bound) return;
            b.dataset.bound = '1';
            b.addEventListener('click', toggleTheme);
        });
    }

    // 電腦版上方工具列：放在「字級」按鈕右邊
    function mountToolbar() {
        document.querySelectorAll('#fontSizeBtn').forEach(font => {
            if (font.parentElement.querySelector('[data-ukn-theme-btn]')) return;
            const cls = font.className;
            const wrap = document.createElement('span');
            wrap.className = 'contents';
            wrap.setAttribute('translate', 'no');
            wrap.innerHTML = `
                <button type="button" data-ukn-theme-btn class="${cls}"><span data-icon="w-4 h-4"></span><span class="hidden sm:inline" data-text></span></button>
                <label class="${cls} cursor-pointer">${svg('globe', 'w-4 h-4')}<select data-ukn-lang-select class="bg-transparent border-0 p-0 pr-1 text-xs focus:ring-0 cursor-pointer max-w-[7.5rem]">${langOptions()}</select></label>`;
            font.after(...wrap.childNodes);
        });
    }

    // 手機 ☰ 選單：放在「字級」那一列下面 (選單每次重畫都補回來)
    function mountMobile() {
        document.querySelectorAll('.mobile-font-size').forEach(span => {
            const row = span.closest('button');
            if (!row || row.parentElement.querySelector('[data-ukn-theme-btn]')) return;
            const cls = row.className;
            const box = document.createElement('div');
            box.setAttribute('translate', 'no');
            box.innerHTML = `
                <button type="button" data-ukn-theme-btn class="${cls}"><span data-icon="w-5 h-5 text-ukn-800"></span><span data-text></span></button>
                <label class="${cls}">${svg('globe', 'w-5 h-5 text-ukn-800')}<span data-ukn-lang-text class="shrink-0"></span><select data-ukn-lang-select class="ml-auto min-w-0 max-w-[60%] text-sm rounded border border-slate-300 px-2 py-1">${langOptions()}</select></label>`;
            row.after(...box.childNodes);
        });
    }

    // 其他頁面 (登入頁等) 沒有工具列：右上角放一個小按鈕列
    function mountFloating() {
        if (document.getElementById('fontSizeBtn') || document.getElementById('mobileMenu') || document.querySelector('[data-ukn-prefs-floating]')) return;
        const box = document.createElement('div');
        box.dataset.uknPrefsFloating = '1';
        box.setAttribute('translate', 'no');
        // 頁面有留位置 (data-ukn-prefs-slot) 就嵌進去，不浮在畫面上蓋到 logo 或標題
        const slot = document.querySelector('[data-ukn-prefs-slot]');
        box.className = slot
            ? 'ukn-prefs-float is-inline flex items-center gap-1 rounded-full border border-slate-200 bg-white/90 px-1.5 py-1 text-xs text-slate-700'
            : 'ukn-prefs-float fixed top-2 right-2 z-[70] flex items-center gap-1 rounded-full border border-slate-200 bg-white/90 px-1.5 py-1 text-xs text-slate-700 shadow-sm';
        // 沒有 Tailwind 的頁面 (隱私權政策、無障礙聲明等) 也要長得對：自帶最基本的樣式
        if (!document.getElementById('ukn-prefs-float-style')) {
            const st = document.createElement('style');
            st.id = 'ukn-prefs-float-style';
            st.textContent = '.ukn-prefs-float{position:fixed;top:8px;right:8px;z-index:70;display:flex;align-items:center;gap:4px;border:1px solid #e2e8f0;border-radius:9999px;background:rgba(255,255,255,.92);padding:4px 6px;font-size:12px;line-height:1.2;color:#334155;box-shadow:0 1px 2px rgba(0,0,0,.08)}'
                + '.ukn-prefs-float button,.ukn-prefs-float label{display:flex;align-items:center;gap:4px;border:0;border-radius:9999px;background:transparent;padding:4px 8px;color:inherit;font:inherit;cursor:pointer}'
                + '.ukn-prefs-float.is-inline{position:static;box-shadow:none}'
                + '.ukn-prefs-float svg{width:16px;height:16px;flex-shrink:0}'
                + '.ukn-prefs-float select{border:0;background:transparent;padding:0;color:inherit;font:inherit;max-width:7rem;cursor:pointer}'
                + 'html[data-theme="dark"] .ukn-prefs-float{background:rgba(30,41,59,.92);border-color:#334155;color:#e2e8f0}'
                + 'html[data-theme="dark"] .ukn-prefs-float select{color-scheme:dark}';
            document.head.appendChild(st);
        }
        box.innerHTML = `
            <button type="button" data-ukn-theme-btn class="flex items-center gap-1 rounded-full px-2 py-1 hover:bg-slate-100"><span data-icon="w-4 h-4"></span><span data-text></span></button>
            <label class="flex items-center gap-1 rounded-full px-2 py-1 hover:bg-slate-100 cursor-pointer">${svg('globe', 'w-4 h-4')}<select data-ukn-lang-select class="bg-transparent border-0 p-0 text-xs cursor-pointer max-w-[7rem]">${langOptions()}</select></label>`;
        (slot || document.body).appendChild(box);
    }

    function mountAll() {
        mountToolbar();
        mountMobile();
        bindSelect(document);
        refreshControls();
    }

    function init() {
        mountAll();
        mountFloating();
        bindSelect(document);
        refreshControls();
        if (lang !== 'zh') translatePage();
        protect(document.body);
        startObserver();
        // 手機選單是 JS 重畫的，重畫後再補按鈕
        const menu = document.getElementById('mobileMenu');
        if (menu) new MutationObserver(() => { mountMobile(); bindSelect(menu); refreshControls(); }).observe(menu, { childList: true });
    }

    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
    else init();
    // 字典比這支程式晚載入 (defer)：載完再翻一次
    window.addEventListener('load', () => { if (lang !== 'zh') translatePage(); });

    window.UKNPrefs = { setLang, toggleTheme, get lang() { return lang; }, get theme() { return root.dataset.theme; }, translate, translatePage };
})();
