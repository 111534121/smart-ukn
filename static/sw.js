// Smart UKN Service Worker：讓網站可加到手機桌面，並在斷線時仍能開啟首頁外殼
// 12/27 起 HTML 裡的 /js、/css 網址由伺服器自動加 ?v=檔案內容雜湊 (asset_version.py)，改 JS／CSS 不用再手動改版本號；
// 改 sw.js 本身或 APP_SHELL 時再遞增 CACHE_VERSION，舊快取會在 activate 時清除
const CACHE_VERSION = 'smart-ukn-v264';
const APP_SHELL = [
    '/',
    '/login',
    '/manifest.json',
    '/vendor/tailwindcss-3.4.17.js',
    '/css/theme-dark.css?v=20261220-a',
    '/js/site-prefs.js?v=20261228-light',
    '/js/page-kit.js?v=20261224-merge',
    '/css/page-kit.css?v=20261224',
    '/js/i18n-dict.js?v=20261224-merge',
    '/js/campus-access.js?v=54',
    '/css/campus-access.css?v=49',
    '/img/ukn-logo.png',
    '/img/icon-192.png',
    '/img/icon-512.png',
    '/img/hero/campus-gate-2017.jpg',
    '/js/hover-menu.js?v=20261220',
    '/js/campus-shell.js?v=20261227-d',
    '/js/home-portal.js?v=55',
    '/css/home-portal.css?v=50',
    '/js/campus-features.js?v=20261227-b',
    '/js/learning.js?v=20261227-a',
    '/js/timetable.js?v=20261227-a',
    '/js/secure-docs.js?v=20261214-3',
    '/js/campus-life.js?v=20261229-idtop',
    '/js/anniversary.js',
    '/js/faculty.js',
    '/js/applications.js?v=20261224-merge',
    '/js/student-loan.js?v=20261214-sl',
    '/js/conduct.js',
    '/js/retake.js',
    '/js/search-card.js?v=20261227-b',
    '/js/assistant.js?v=20261224-care',
    '/js/tour.js?v=20261221-split',
    '/js/interaction.js?v=20261224-priority',
    '/js/insights.js?v=20261221-m',
    '/js/projects.js?v=20261229-filecheck',
    '/js/im-forms-hub.js?v=20261221-split'
];

// 點系統通知 (班級通知)：切到已開啟的分頁，沒有就開新視窗
self.addEventListener('notificationclick', (event) => {
    event.notification.close();
    const url = (event.notification.data && event.notification.data.url) || '/';
    event.waitUntil(
        self.clients.matchAll({ type: 'window', includeUncontrolled: true }).then(list => {
            const open = list.find(c => new URL(c.url).origin === self.location.origin);
            if (open) return open.navigate(url).then(c => c && c.focus());
            return self.clients.openWindow(url);
        })
    );
});
// 跨網域的字型：先用快取、背景更新 (Tailwind 已改成本機 /vendor，不再靠外部 CDN)
const CDN_HOSTS = ['fonts.googleapis.com', 'fonts.gstatic.com'];

self.addEventListener('install', (event) => {
    event.waitUntil(caches.open(CACHE_VERSION).then(cache => cache.addAll(APP_SHELL)));
    self.skipWaiting();
});

self.addEventListener('activate', (event) => {
    event.waitUntil(
        caches.keys()
            .then(keys => Promise.all(keys.filter(k => k !== CACHE_VERSION).map(k => caches.delete(k))))
            .then(() => self.clients.claim())
    );
});

self.addEventListener('fetch', (event) => {
    const req = event.request;
    if (req.method !== 'GET') return;
    const url = new URL(req.url);

    if (url.pathname.startsWith('/demo-midterm/') || url.pathname.startsWith('/projects/sign/')) return;

    // API 含個人資料 (缺曠、成績等)，一律不快取，避免共用裝置上被他人看到
    if (url.origin === self.location.origin && (url.pathname.startsWith('/api/') || url.pathname.startsWith('/uploads/'))) return;

    // 頁面：網路優先，離線時退回快取的首頁
    if (req.mode === 'navigate') {
        event.respondWith(
            fetch(req)
                .then(res => {
                    if (res.ok) {  // 錯誤頁不存，離線時才不會拿到「找不到這一頁」
                        const copy = res.clone();
                        caches.open(CACHE_VERSION).then(cache => cache.put(req, copy));
                    }
                    return res;
                })
                .catch(() => caches.match(req).then(hit => hit || caches.match('/')))
        );
        return;
    }

    // 本站靜態檔與 CDN：先回快取，同時背景更新
    if (url.origin === self.location.origin || CDN_HOSTS.includes(url.hostname)) {
        event.respondWith(
            caches.open(CACHE_VERSION).then(async cache => {
                const cached = await cache.match(req);
                const network = fetch(req)
                    .then(res => {
                        if (res.ok || res.type === 'opaque') cache.put(req, res.clone());
                        return res;
                    })
                    .catch(() => cached);
                return cached || network;
            })
        );
    }
});
