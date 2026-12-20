// 滑上去會打開的下拉選單共用這一套 (12/20 交辦四)：首頁 campus-shell.js、後台 admin-core.js 都用 setupHoverMenu()。
// - 離開按鈕或面板 300 毫秒後才關；這段時間內移進面板、回到按鈕，或還在往面板的方向移動，就不關
// - 點按鈕固定打開；再點一下、按 Esc、點外面才關
// - 鍵盤：Enter／空白鍵／↓ 打開，Tab 進到選單裡，Shift+Tab 回按鈕，焦點離開就關
const HOVER_MENU_DELAY = 300;

function setupHoverMenu({ button, panel, open, close, isOpen }) {
    if (!button || !panel) return null;
    const ctl = new AbortController();
    const on = (el, type, fn, capture = false) => el.addEventListener(type, fn, { signal: ctl.signal, capture });
    let timer = null, pinned = false, lastY = 0;

    const keep = () => { clearTimeout(timer); timer = null; };
    const closeNow = () => { keep(); pinned = false; if (isOpen()) close(); };
    const closeLater = () => {
        keep();
        if (isOpen() && !pinned) timer = setTimeout(closeNow, HOVER_MENU_DELAY);
    };
    const show = pin => {
        keep();
        if (!isOpen()) { pinned = false; open(); }
        if (pin) pinned = true;
    };
    const inside = node => !!node && (button.contains(node) || panel.contains(node));
    const links = () => [...panel.querySelectorAll('a[href], button:not([disabled])')];

    on(button, 'mouseenter', () => show(false));
    on(panel, 'mouseenter', keep);
    on(button, 'mouseleave', e => { lastY = e.clientY; closeLater(); });
    on(panel, 'mouseleave', e => { lastY = e.clientY; closeLater(); });
    // 斜著往下移時會經過旁邊的按鈕或空白處：只要還在往面板移動就重新計時
    on(document, 'mousemove', e => {
        if (!timer) return;
        if (e.clientY > lastY && e.clientY <= panel.getBoundingClientRect().top) closeLater();
        lastY = e.clientY;
    });

    on(button, 'click', () => { if (isOpen() && pinned) closeNow(); else show(true); });
    on(document, 'pointerdown', e => { if (isOpen() && !inside(e.target)) closeNow(); });

    // 用 capture：要比頁面自己的 Esc 處理早一步，才知道選單原本是開著的、焦點該回到按鈕
    on(document, 'keydown', e => {
        if (e.key !== 'Escape' || !isOpen()) return;
        const back = inside(document.activeElement);
        closeNow();
        if (back) button.focus();
    }, true);
    on(button, 'keydown', e => {
        const down = e.key === 'ArrowDown';
        if (!down && !(e.key === 'Tab' && !e.shiftKey && isOpen())) return;
        if (down) show(true);
        const first = links()[0];
        if (first) { e.preventDefault(); first.focus(); }
    });
    on(panel, 'keydown', e => {
        if (e.key === 'Tab' && e.shiftKey && document.activeElement === links()[0]) { e.preventDefault(); button.focus(); }
    });
    const focusLeft = e => { if (e.relatedTarget && !inside(e.relatedTarget)) closeNow(); };
    on(button, 'focusout', focusLeft);
    on(panel, 'focusout', focusLeft);

    button.setAttribute('aria-controls', panel.id);
    return { destroy() { keep(); ctl.abort(); } };
}
