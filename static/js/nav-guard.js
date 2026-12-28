// 隱私防護：用瀏覽器「上一頁／前進」鍵回到這個頁面時 (不論當下 session 是否還有效)，
// 一律強制登出並導回登入頁，避免同一台裝置換下一個人使用時，按上一頁就看到前一位使用者已登入的畫面與資料。
// 只擋「瀏覽器真的重新顯示這份文件」的情況 (bfcache 還原、或瀏覽器判定本次導覽型態是 back_forward)，
// 不會誤擋網站內部切換分頁 (那些都用 history.replaceState，不會產生可被上一頁/前進鍵觸發的紀錄)。
(function () {
    function isBackForwardNav() {
        try {
            const entries = performance.getEntriesByType('navigation');
            if (entries.length) return entries[0].type === 'back_forward';
        } catch (e) { /* 忽略，退回舊版 API */ }
        return !!(performance.navigation && performance.navigation.type === 2);
    }

    function forceReLogin() {
        fetch('/api/auth/logout', { method: 'POST' }).catch(() => {}).finally(() => {
            location.replace('/login');
        });
    }

    window.addEventListener('pageshow', event => {
        if (event.persisted || isBackForwardNav()) forceReLogin();
    });
})();
