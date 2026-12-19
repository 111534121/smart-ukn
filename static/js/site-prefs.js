// 網站偏好：黑暗模式、介面語言 (中文 / English / 日本語 / 한국어 / Tiếng Việt / Bahasa Indonesia)
// - 放在 <head> 越早載入越好：先套用深色，畫面才不會先白一下再變黑
// - 存在這台電腦的瀏覽器 (localStorage)；無痕模式存不了就只在這次有效
// - 翻譯只翻選單、頁首、按鈕、標題等常用字 (字典在 i18n-dict.js)；各功能頁的內容、資料維持中文
//   做法：整頁掃一次文字，和字典「完全一樣」的才換；之後畫面有新內容 (MutationObserver) 也照樣換
//   換掉前記住原本的中文，切回中文時還原，不會把資料改掉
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
    root.lang = HTML_LANG[lang];
    root.dataset.lang = lang;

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

    function skipElement(el) {
        for (let e = el; e && e !== document.body; e = e.parentElement) {
            if (SKIP.has(e.tagName) || e.isContentEditable || e.getAttribute('translate') === 'no' || e.classList.contains('notranslate')) return true;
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
            if (orig !== undefined) { node.nodeValue = orig; textOrig.delete(node); textMine.delete(node); }
            return;
        }
        const base = orig !== undefined ? orig : node.nodeValue;
        const t = translate(base);
        if (t == null) return;
        if (orig === undefined) textOrig.set(node, base);
        textMine.set(node, t);
        if (node.nodeValue !== t) node.nodeValue = t;
    }

    function doAttrs(el) {
        let saved = attrOrig.get(el);
        ATTRS.forEach(a => {
            const cur = el.getAttribute(a);
            if (cur == null) return;
            let pair = saved && saved[a];
            if (pair && pair[1] !== cur) pair = null;   // 程式改過屬性
            if (lang === 'zh') {
                if (pair) { el.setAttribute(a, pair[0]); delete saved[a]; }
                return;
            }
            const base = pair ? pair[0] : cur;
            const t = translate(base);
            if (t == null) return;
            if (!saved) { saved = {}; attrOrig.set(el, saved); }
            saved[a] = [base, t];
            if (cur !== t) el.setAttribute(a, t);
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
                    if (SKIP.has(n.tagName) || n.getAttribute('translate') === 'no' || n.classList.contains('notranslate') || n.isContentEditable) return NodeFilter.FILTER_REJECT;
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
    }

    function setLang(next) {
        if (!LANGS.some(l => l[0] === next) || next === lang) return;
        lang = next;
        store.set(LANG_KEY, next);
        root.lang = HTML_LANG[next];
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
        langNote: { zh: '選單和按鈕會換成選的語言，內容資料維持中文', en: 'Menus and buttons switch language; page content stays in Chinese', ja: 'メニューとボタンのみ翻訳され、内容は中国語のままです', ko: '메뉴와 버튼만 번역되며 내용은 중국어로 유지됩니다', vi: 'Chỉ menu và nút được dịch; nội dung vẫn bằng tiếng Trung', id: 'Hanya menu dan tombol yang diterjemahkan; konten tetap berbahasa Mandarin' },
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
