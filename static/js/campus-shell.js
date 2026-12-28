// Smart UKN 版面外殼：分組大選單 (參考臺大官網)、分頁切換與網址、首頁輪播 / 常用服務置頂 / 公告 / 天氣、
// 班級通知鈴鐺與手機通知、共用小工具 (api / toast / modal)。
// 依賴 index.html 內的 currentUser、escapeHtml、isStudentLoggedIn。

// 12/14 科主任建議：依三個模組呈現 ①互動服務 (通知、溝通、回饋) ②校務管理 (統計、分析、決策) ③個人學習，其他放校園生活
// 12/14：申辦類 (智慧搜尋、申請流程、低收入戶、就學貸款…) 自成「申辦服務」；「校務管理」只放老師／行政人員的統計與決策建議 (學生看不到這一類)
const FEATURE_GROUPS = ['互動服務', '申辦服務', '個人學習', '校園生活', '校務管理'];
const STAFF_ROLE_LIST = ['老師', '教職員', '行政人員', '內容管理人員', '處室承辦', '科助', '管理員', '系統管理員'];
const STUDENT_MOODLE_URL = 'https://moodle.ukn.edu.tw/';
const FEATURES = [
    { key: 'my-schedule', tab: 'tab-myschedule', name: '我的課表', icon: '🗓️', group: '個人學習', desc: '本週授課、Office Hour 與現在狀態', onlyRoles: ['老師'] },
    { key: 'my-class', tab: 'tab-myclass', name: '我的導師班', icon: '🏫', group: '個人學習', desc: '全班出缺勤、學業預警、關懷紀錄一次看', onlyRoles: ['老師', '教職員', '行政人員', '內容管理人員', '處室承辦', '科助', '管理員', '系統管理員'] },
    // 12/16 ③個人學習：選課檢查 (含推薦選課)、學習指標、落點分析、二技升學建議、專題審查、實習 排在最前面
    { key: 'course-plan', tab: 'tab-plan', name: '選課檢查', icon: '🧮', group: '個人學習', desc: '推薦選課、學分夠不夠、有沒有撞修', staff: false },
    { key: 'indicators', tab: 'tab-indicators', name: '學習指標', icon: '📈', group: '個人學習', desc: '畢業進度、成績趨勢、擋修與扣考預警', staff: false },
    { key: 'placement', tab: 'tab-placement', name: '落點分析', icon: '🎯', group: '個人學習', desc: '在班上、科內的 PR 區間與各科落點', staff: { name: '導師班成績分布', desc: '導師班 GPA 分布，不顯示個人排名', roles: ['老師'] } },
    { key: 'twotech', tab: 'tab-twotech', name: '二技升學建議', icon: '🧭', group: '個人學習', desc: '各校看什麼、你有什麼、還缺什麼', staff: false },
    // 12/21 專題、實習分成兩個功能
    { key: 'projects', tab: 'tab-projects', name: '專題審查', icon: '🧑‍💻', group: '個人學習', desc: '資管科專題分組、指導老師、初審／期中／期末送審', onlyRoles: ['學生', ...STAFF_ROLE_LIST] },
    { key: 'internship', tab: 'tab-internship', name: '實習志願與履歷', icon: '🏢', group: '個人學習', desc: '資管科實習志願序、履歷上傳，導師審核、科助彙整', onlyRoles: ['學生', ...STAFF_ROLE_LIST] },
    // 12/16 修正：補課找時間是老師的教學工作，放「互動服務」(個人學習只放學生自己的學習功能)
    { key: 'makeup', tab: 'tab-makeup', name: '補課找時間', icon: '🧩', group: '互動服務', desc: '選班級找共同空堂，直接發停調課通知', onlyRoles: ['老師', '行政人員'] },
    // 下面四項併入「我的導師班」(上方分頁切換)，老師端選單不再個別列出 (group: '導師班' 不在 FEATURE_GROUPS 裡)
    { key: 'class-attendance', tab: 'tab-classattend', name: '班級出缺勤', icon: '🕒', group: '導師班', desc: '導師班誰曠課、誰快扣考，一鍵提醒', onlyRoles: ['老師', '教職員', '行政人員', '內容管理人員', '處室承辦', '科助', '管理員', '系統管理員'] },
    { key: 'counseling', tab: 'tab-counseling', name: '導生關懷紀錄', icon: '📝', group: '導師班', desc: '記下和學生談了什麼、要追蹤什麼', onlyRoles: ['老師', '教職員', '行政人員', '內容管理人員', '處室承辦', '科助', '管理員', '系統管理員'] },
    { key: 'course', tab: 'tab-course', name: '修業進度與擋修', icon: '📚', group: '個人學習', desc: '已修學分、未通過科目與擋修連帶影響', staff: false },
    { key: 'graduation', tab: 'tab-graduation', name: '畢業門檻', icon: '🎓', group: '個人學習', desc: '學分與證照門檻一次看', staff: { group: '導師班', name: '導師班級總表', desc: '全班學分與證照進度、依學號查詢', otherStaffName: '畢業門檻查詢' } },
    { key: 'certs', tab: 'tab-certs', name: '證照與競賽成果', icon: '🏅', group: '個人學習', desc: '上傳證照獎狀，班導確認', staff: { name: '證照審核', desc: '審核學生上傳的證照與獎狀 (班導只看導師班)' } },
    { key: 'warning', tab: 'tab-warning', name: '學業預警', icon: '⚠️', group: '個人學習', desc: '這學期不及格科目與擋修提醒', staff: { group: '導師班', desc: '導師班誰有科目沒過、誰要特別注意（行政人員可用學號查詢）' } },
    { key: 'retake', tab: 'tab-retake', name: '重補修推薦', icon: '🔁', group: '個人學習', desc: '沒過的科目哪班可以補、會不會衝堂' },
    { key: 'conduct', tab: 'tab-conduct', name: '我的操行', icon: '🎖️', group: '個人學習', desc: '操行成績、獎懲與怎麼算的', staff: { name: '導師班操行', desc: '導師班學生的操行成績、填導師評分', otherStaffName: '學生操行', otherStaffDesc: '查看學生操行成績、登錄獎懲' } },
    { key: 'assistant', tab: 'tab-assistant', name: '智慧搜尋', icon: '🔍', group: '申辦服務', desc: '一句話問要辦什麼、怎麼辦，或直接瀏覽全部規章與流程', staff: false },
    { key: 'checklist', tab: 'tab-checklist', name: '行政申請流程', icon: '📝', group: '申辦服務', desc: '要準備什麼、去哪裡辦', staff: false },
    { key: 'calendar', tab: 'tab-calendar', name: '行事曆', icon: '📅', group: '申辦服務', desc: '假日、申辦期限與我的行程' },
    { key: 'scholarship', tab: 'tab-scholarship', name: '獎助學金檢核', icon: '💰', group: '申辦服務', desc: '勾選看看自己符不符合', staff: false },
    { key: 'low-income', tab: 'tab-lowincome', name: '低收入戶線上申請', icon: '🪪', group: '申辦服務', desc: '學雜費減免暨免住宿線上填報、上傳證明與即時簽核追蹤', staff: false },
    { key: 'student-loan', tab: 'tab-studentloan', name: '就學貸款線上申請', icon: '🏦', group: '申辦服務', desc: '對保後上傳對保單、撥款通知書（自動遮蔽個資），線上追蹤審核', staff: false },
    { key: 'services', tab: 'tab-services', name: '宿舍與總務申請', icon: '🏢', group: '申辦服務', desc: '床位申請進度、報帳檢查', staff: { name: '宿舍申請審核', desc: '床位申請審核與進度', roles: ['行政人員', '教職員', '管理員'] } },
    { key: 'reports', tab: 'tab-reports', name: '報表與文件下載', icon: '📄', group: '申辦服務', desc: '公告、表單、活動資料下載' },
    { key: 'timetable', tab: 'tab-timetable', name: '課表查詢', icon: '🗓️', group: '校園生活', desc: '查任一班級、老師、教室的課表' },
    { key: 'rent', tab: 'tab-rent', name: '教室與櫃子租借', icon: '🔑', group: '校園生活', desc: '線上看空教室、點格子租櫃子', staff: { name: '教室借用', desc: '線上看空教室、借教室' } },
    { key: 'events', tab: 'tab-events', name: '活動報名', icon: '🎉', group: '校園生活', desc: '線上報名校園活動，查看我的報名與通知狀態' },
    { key: 'lostfound', tab: 'tab-lostfound', name: '遺失物招領', icon: '🧳', group: '校園生活', desc: '撿到東西登錄招領，掉了東西按「這是我的」，學務處確認領回', onlyRoles: ['學生', ...STAFF_ROLE_LIST] },
    { key: 'map', tab: 'tab-map', name: '校園地圖與老師辦公室', icon: '🗺️', group: '校園生活', desc: '找教室、看老師現在有沒有課、查教師專長與專題指導' },
    { key: 'traffic', tab: 'tab-traffic', name: '天氣與交通', icon: '🚌', group: '校園生活', desc: '目前天氣、預報與上學路線', staff: false },
    { key: 'links', tab: 'tab-links', name: '常用系統', icon: '🔗', group: '校園生活', desc: '直接連到要用的系統', staff: false },
    { key: 'notif-center', tab: 'tab-notifcenter', name: '通知中心', icon: '🔔', group: '互動服務', desc: '申請進度、留言、截止提醒，可篩選、設定要收哪些', onlyRoles: ['學生', '家長', ...STAFF_ROLE_LIST] },
    { key: 'insights', tab: 'tab-insights', name: '校務統計與決策建議', icon: '📊', group: '校務管理', desc: '申請件數、審核天數、退件原因、滿意度，附改善建議', onlyRoles: STAFF_ROLE_LIST },
    { key: 'notices', tab: 'tab-notices', name: '班級通知', icon: '📣', group: '互動服務', desc: '導師、任課老師發給你的通知', staff: { desc: '發給導師班、課程廣播；行政人員可廣播科系、年級、全校' } },
    { key: 'meetings', tab: 'tab-meetings', name: '線上會議', icon: '🎥', group: '互動服務', desc: '開視訊會議、邀請同學老師、用邀請碼加入' },
];
// staff：老師、行政人員、管理員登入時的顯示方式
//   false              → 學生專用，不顯示
//   { name, desc }     → 同一個分頁，老師看到的是老師版功能 (例如畢業門檻 → 導師班級總表)
//   { roles: [...] }   → 只有這些身分顯示 (例如宿舍審核只給行政人員)
// 線條圖示 (頁首工具列、手機 ☰ 側邊選單用；手機只顯示圖示，桌機圖示＋文字)
const LINE_ICONS = {
    compass: '<circle cx="12" cy="12" r="9"/><path d="M15.5 8.5l-2 5-5 2 2-5z"/>',
    phone: '<rect x="7" y="2.5" width="10" height="19" rx="2"/><path d="M11 18.5h2"/>',
    home: '<path d="M3 11l9-7 9 7"/><path d="M5 10v10h5v-6h4v6h5V10"/>',
    map: '<path d="M9 4L3 6v14l6-2 6 2 6-2V4l-6 2-6-2z"/><path d="M9 4v14M15 6v14"/>',
    font: '<path d="M3 19l5-14 5 14M5 14h6"/><path d="M14 19l3.5-9 3.5 9M15.2 16h4.6"/>',
    link: '<path d="M10 14a4 4 0 005.66 0l3-3a4 4 0 00-5.66-5.66l-1 1"/><path d="M14 10a4 4 0 00-5.66 0l-3 3a4 4 0 005.66 5.66l1-1"/>',
    login: '<path d="M14 4h5v16h-5"/><path d="M10 8l4 4-4 4M14 12H4"/>',
    logout: '<path d="M10 4H5v16h5"/><path d="M15 8l4 4-4 4M19 12H9"/>',
    user: '<circle cx="12" cy="8" r="4"/><path d="M4 21a8 8 0 0116 0"/>',
    report: '<path d="M4 4h16v12H9l-5 4z"/><path d="M12 7v4M12 13.5v.01"/>',
    grid: '<rect x="4" y="4" width="6" height="6" rx="1"/><rect x="14" y="4" width="6" height="6" rx="1"/><rect x="4" y="14" width="6" height="6" rx="1"/><rect x="14" y="14" width="6" height="6" rx="1"/>',
    bell: '<path d="M6 16v-5a6 6 0 0112 0v5l2 2H4z"/><path d="M10 20a2 2 0 004 0"/>',
    shield: '<path d="M12 3l8 3v6c0 5-3.5 8-8 9-4.5-1-8-4-8-9V6z"/>',
    close: '<path d="M6 6l12 12M18 6L6 18"/>',
    menu: '<path d="M4 6h16M4 12h16M4 18h16"/>',
};
function lineIcon(name, cls = 'w-4 h-4') {
    return `<svg class="${cls} shrink-0" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${LINE_ICONS[name] || ''}</svg>`;
}
// 把 HTML 裡 <span data-line-icon="home"></span> 換成線條圖示
function paintLineIcons(root = document) {
    root.querySelectorAll('[data-line-icon]').forEach(el => { if (!el.firstChild) el.innerHTML = lineIcon(el.dataset.lineIcon); });
}

// 「全部功能」頁的小標題 (沒列到的功能放在該大類的「其他」)
const FEATURE_SUBGROUPS = {
    'notif-center': '通知', notices: '通知', meetings: '溝通',
    insights: '統計與決策',
    assistant: '找資料、辦申請', checklist: '找資料、辦申請', scholarship: '找資料、辦申請', 'low-income': '找資料、辦申請', 'student-loan': '找資料、辦申請', services: '找資料、辦申請',
    calendar: '日程與文件', reports: '日程與文件',
    'my-schedule': '課表與導師班', 'my-class': '課表與導師班', 'class-attendance': '導師班', 'counseling': '導師班',
    // 個人學習 (12/17 重新分組：同一件事放一起)
    'course-plan': '選課與修業', course: '選課與修業', retake: '選課與修業', graduation: '選課與修業',
    indicators: '成績與預警', warning: '成績與預警', conduct: '成績與預警',
    placement: '升學規劃', twotech: '升學規劃',
    projects: '專題與成果', internship: '專題與成果', certs: '專題與成果',
    makeup: '教學',
    timetable: '空間與地圖', rent: '空間與地圖', map: '空間與地圖', events: '活動與生活', lostfound: '活動與生活', traffic: '活動與生活', links: '活動與生活',
};
// 小標題與功能的顯示順序 (沒列到的照 FEATURES 原本順序排在後面)
const FEATURE_SUBGROUP_ORDER = ['選課與修業', '成績與預警', '升學規劃', '專題與成果'];
const FEATURE_KEY_ORDER = ['course-plan', 'course', 'retake', 'graduation', 'indicators', 'warning', 'conduct', 'placement', 'twotech', 'projects', 'internship', 'certs'];
const orderIndex = (list, v) => { const i = list.indexOf(v); return i === -1 ? list.length : i; };
// 每個模組的一句話 (全部功能頁標題下方)
const FEATURE_GROUP_DESC = { '互動服務': '通知、溝通、回饋', '申辦服務': '找資料、線上申請、期限與文件', '個人學習': '修課、成績與學習進度', '校園生活': '空間、活動與交通', '校務管理': '統計、分析與決策', '導師班': '班級出缺勤、預警與關懷追蹤', '常用工具': '快速導覽、地圖、外部系統與問題回報' };
const FEATURE_GROUP_META = {
    '互動服務': { icon: '💬', badge: 'bg-sky-50 text-sky-800 border-sky-200', iconBox: 'bg-sky-50 border-sky-100 text-sky-800' },
    '申辦服務': { icon: '📝', badge: 'bg-amber-50 text-amber-800 border-amber-200', iconBox: 'bg-amber-50 border-amber-100 text-amber-800' },
    '個人學習': { icon: '🎓', badge: 'bg-indigo-50 text-indigo-800 border-indigo-200', iconBox: 'bg-indigo-50 border-indigo-100 text-indigo-800' },
    '校園生活': { icon: '🌿', badge: 'bg-emerald-50 text-emerald-800 border-emerald-200', iconBox: 'bg-emerald-50 border-emerald-100 text-emerald-800' },
    '校務管理': { icon: '📊', badge: 'bg-violet-50 text-violet-800 border-violet-200', iconBox: 'bg-violet-50 border-violet-100 text-violet-800' },
    '導師班': { icon: '🏫', badge: 'bg-teal-50 text-teal-800 border-teal-200', iconBox: 'bg-teal-50 border-teal-100 text-teal-800' },
    '常用工具': { icon: '🧰', badge: 'bg-slate-100 text-slate-800 border-slate-200', iconBox: 'bg-slate-100 border-slate-200 text-slate-800' },
};
// 口語搜尋詞對照：讓使用者在「全部功能」輸入日常用詞 (如「請假」「扣考」「學貸」「置物櫃」) 也能馬上找到對應功能卡片
const FEATURE_KEYWORDS = {
    'my-schedule': '授課 課表 Office Hour 請假審核 簽核',
    'my-class': '導師 班級 學生 名單 出缺勤 班級總覽',
    'course-plan': '智慧選課 排課 衝堂 撞課 必修 選修 推薦選課 學分',
    indicators: 'GPA 成績單 扣考 進度 趨勢 學分',
    placement: '排名 PR 班排 科排 GPA 成績分布',
    twotech: '升學 統測 書審 二技 學校 志願',
    projects: '專題 分組 指導老師 初審 期中 期末 報告',
    internship: '實習 履歷 志願 廠商 單位 媒合',
    makeup: '補課 調課 停課 空堂 共同空堂',
    'class-attendance': '點名 曠課 請假 缺席 扣考 出勤',
    counseling: '約談 輔導 關懷 紀錄 追蹤 導生',
    course: '擋修 學分 必修 選修 科目 修課進度',
    graduation: '畢業 門檻 證照點數 學分 總表',
    certs: '證照 獎狀 比賽 競賽 便利貼 證照牆 審核',
    warning: '被當 不及格 預警 缺曠 扣考 緊急聯絡人 個資授權',
    retake: '重修 補修 隨班附讀 被當 衝堂',
    conduct: '操行 記過 嘉獎 小功 大功 獎懲 幹部',
    assistant: '校規 法規 請假 退選 停修 抵免 問問題 FAQ 搜尋',
    checklist: '表單 下載 流程 處室 申辦 請假 休學 復學 抵免 紙本',
    calendar: '月曆 放假 國定假日 期中考 期末考 寒假 暑假 截止日',
    scholarship: '獎學金 助學金 補助 清寒 申請',
    'low-income': '低收 中低收 減免 學雜費 免住宿 清寒',
    'student-loan': '學貸 貸款 對保 台灣銀行 撥款 學雜費',
    services: '住宿 宿舍 床位 總務 報帳 核銷 審核',
    reports: '下載 PDF CSV 報表 文件 表單 公告',
    timetable: '課表 教室 老師 班級 空堂 節次',
    rent: '借教室 空教室 置物櫃 櫃子 租借 空間',
    events: '活動 講座 營隊 比賽 報名 簽到',
    lostfound: '失物 遺失 撿到 東西 學務處 招領',
    map: '地圖 教室在哪 辦公室 專長 老師 分機 大樓',
    traffic: '公車 捷運 YouBike 路線 停車 天氣 下雨 氣溫',
    links: 'Moodle 校務行政 圖書館 信箱 外部系統 所有系統 購書',
    'notif-center': '通知 提醒 待辦 未讀 推播 留言 進度',
    insights: '統計 圖表 報表 滿意度 審核天數 退件 決策',
    notices: '停課 調課 補課 廣播 導師通知 回條 班級',
    meetings: '視訊 會議 線上 邀請碼 直播 通話',
};

const HOME_TAB = 'tab-home';
const tabLoaders = {};          // 分頁第一次打開時要執行的載入函式 (campus-features.js 註冊)
const loadedTabs = new Set();

// 申辦項目的「申請方式」(試算表 J 欄，匯入時寫在 required_docs 第一行「申請方式：…」) 拆出來做成標籤；
// 「來源：網址」也拆出來，剩下的才是真正要準備的文件
function splitApplyInfo(text) {
    const s = String(text || '');
    const method = (s.match(/申請方式：([^\n]+)/) || [])[1] || '';
    const source = (s.match(/來源：([^\n]+)/) || [])[1] || '';
    const rest = s.replace(/申請方式：[^\n]*\n?/, '').replace(/來源：[^\n]*\n?/, '').trim();
    return { method: method.trim(), source: source.trim(), rest };
}
function applyMethodBadge(method) {
    if (!method || method.startsWith('不適用')) return '';
    const [label, cls] = /兩者/.test(method) ? ['學校有線上系統，也可紙本', 'border-sky-300 text-sky-800 bg-sky-50']
        : /線上/.test(method) ? ['學校有線上系統', 'border-emerald-300 text-emerald-800 bg-emerald-50']
        : ['學校規定紙本辦理', 'border-slate-300 text-slate-700 bg-white'];
    return `<span class="inline-block text-[11px] font-semibold border rounded px-1.5 py-0.5 ${cls}" title="學校原本的申請方式：${escapeHtml(method)}">${label}</span>`;
}

// 老師課表：第 1-9 節畫在格子裡；第 10 節以後 (夜間、在職專班，學校沒提供上課時間) 不擠進格子，
// 在那位老師的個人課表下面另外列一區。週六日有白天的課才多畫那一欄。
const LAST_DAY_PERIOD = 9;
function splitTeacherTimetable(timetable) {
    const grid = (timetable || []).filter(c => c.period_end <= LAST_DAY_PERIOD);
    const night = (timetable || []).filter(c => c.period_end > LAST_DAY_PERIOD)
        .sort((a, b) => a.weekday - b.weekday || a.period_start - b.period_start);
    const days = [1, 2, 3, 4, 5, ...[6, 7].filter(d => grid.some(c => c.weekday === d))];
    return { grid, night, days };
}
function nightClassesHtml(night) {
    if (!night.length) return '';
    const day = d => '一二三四五六日'[d - 1];
    return `
        <div class="rounded border border-slate-200 p-3 space-y-1.5">
            <div class="text-xs font-bold text-slate-800">夜間／在職專班課程（${night.length}）</div>
            <ul class="text-xs text-slate-700 space-y-1">${night.map(c => `
                <li>週${day(c.weekday)} 第 ${c.period_start}${c.period_end > c.period_start ? `-${c.period_end}` : ''} 節 · <b class="text-slate-900">${escapeHtml(c.course_name || '')}</b>${c.class_name ? ` · ${escapeHtml(c.class_name)}` : ''}${c.classroom ? ` · ${escapeHtml(c.classroom)}` : ''}</li>`).join('')}
            </ul>
        </div>`;
}

// 選單與頁尾顯示的名稱：「常用系統」在選單、頁尾叫「所有系統」(工具列、頁面標題、首頁置頂仍叫常用系統)
function menuName(f) { return f.key === 'links' ? '所有系統' : f.name; }
function featureByTab(tab) { return FEATURES.find(f => f.tab === tab); }
function featureByKey(key) { return FEATURES.find(f => f.key === key); }
function isLoggedIn() { return currentUser && currentUser.role && currentUser.role !== '訪客'; }
function isStaff() { return ['老師', '教職員', '行政人員', '內容管理人員', '處室承辦', '科助', '管理員', '系統管理員'].includes(currentUser.role); }
function isDormStaff() { return ['教職員', '行政人員'].includes(currentUser.role) && !!currentUser.can_manage_dorm; }

// ---------- 共用小工具 ----------

async function api(url, options = {}) {
    const opts = { ...options };
    if (opts.json !== undefined) {
        opts.method = opts.method || 'POST';
        opts.headers = { 'Content-Type': 'application/json', ...(opts.headers || {}) };
        opts.body = JSON.stringify(opts.json);
        delete opts.json;
    }
    const res = await fetch(url, opts);
    let data = {};
    try { data = await res.json(); } catch (e) { /* 非 JSON 回應 */ }
    if (!res.ok || data.status === 'error') {
        const err = new Error(data.message || (res.status >= 500 ? '暫時無法載入，請稍後再試' : `連線失敗 (${res.status})`));
        err.status = res.status;
        throw err;
    }
    return data;
}

let toastTimer = null;
function toast(message, tone = 'ok') {
    const el = document.getElementById('uiToast');
    el.textContent = message;
    el.className = `fixed bottom-5 left-1/2 -translate-x-1/2 z-[60] text-white text-sm px-4 py-2.5 rounded shadow-lg max-w-[90vw] ${tone === 'error' ? 'bg-rose-700' : 'bg-slate-900'}`;
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => el.classList.add('hidden'), 3200);
}

function openModal(title, html, wide = false) {
    // wide：寬版視窗 (例如嵌入學校課表)；其他視窗維持原本寬度
    const dialog = document.querySelector('#uiModal [role="dialog"]');
    dialog.classList.toggle('sm:max-w-lg', !wide);
    dialog.classList.toggle('sm:max-w-5xl', wide);
    document.getElementById('uiModalTitle').textContent = title;
    document.getElementById('uiModalBody').innerHTML = html;
    document.getElementById('uiModal').classList.remove('hidden');
    document.body.style.overflow = 'hidden';
}

function closeModal() {
    document.getElementById('uiModal').classList.add('hidden');
    document.body.style.overflow = '';
    // 關掉「綁定 LINE」視窗時順便重新整理置頂區塊的狀態，不用手動重新整理整個頁面
    if (lineBindModalOpen) {
        lineBindModalOpen = false;
        loadPinned();
    }
}
document.addEventListener('keydown', e => { if (e.key === 'Escape') { closeModal(); closeMegaPanel(); } });

function loginPrompt(text) {
    return `<div class="p-6 text-center text-sm text-slate-500 bg-slate-50 rounded border border-slate-200">${text}
        <a href="/login" class="text-ukn-700 font-bold hover:underline ml-1">前往登入 ➔</a></div>`;
}

function mmdd(iso) { return String(iso || '').slice(5, 10).replace('-', '/'); }

async function logoutUser() {
    try { await fetch('/api/auth/logout', { method: 'POST' }); } catch (e) { /* 仍導回首頁 */ }
    // 用 replace 不留登出前那個已登入畫面的歷史紀錄，按瀏覽器上一頁不會回到登出前那一步
    location.replace('/');
}

// ---------- 選單與分頁 ----------

let favMenu = null;
function renderNav() {
    const nav = document.getElementById('megaNav');
    // 12/14：電腦版上方選單只留「首頁」「智慧搜尋」(12/16 加「智慧選課」)(學習、校務、校園生活、社群的下拉選單拿掉)；
    // 全部功能從頁尾「全部功能」、上方「常用功能」選單、手機 ☰ 進去，功能本身都還在
    nav.innerHTML = `<button type="button" class="mega-btn" data-home onclick="switchTab('${HOME_TAB}')">首頁</button>`
        + `<button type="button" class="mega-btn" data-tab="tab-assistant" onclick="switchTab('tab-assistant')">智慧搜尋</button>`
        // 12/16：智慧選課 (含推薦選課) 放在智慧搜尋右邊；老師、行政人員沒有選課檢查就不顯示
        + (featureByKey('course-plan') ? `<button type="button" class="mega-btn" data-tab="tab-plan" onclick="switchTab('tab-plan')">智慧選課</button>` : '')
        + `<button type="button" class="mega-btn" data-favs aria-haspopup="true" aria-expanded="false">常用功能 ▾</button>`
        + `<button type="button" class="mega-btn" data-tab="tab-allservices" onclick="switchTab('tab-allservices')">全部功能</button>`;
    favMenu?.destroy();  // 換身分會重畫選單，舊按鈕的監聽先拿掉
    favMenu = setupHoverMenu({
        button: nav.querySelector('[data-favs]'), panel: document.getElementById('megaPanel'),
        open: openFavPanel, close: closeMegaPanel, isOpen: () => megaOpenGroup === 'favs',
    });

    // 手機 ☰ 側邊選單：帳號、常用工具、各分類功能、全部功能、問題反映 (手機頁首只留校徽、通知、☰)
    const loggedIn = isLoggedIn();
    const toolRow = (icon, label, onclick, tab = '') => `<button type="button" onclick="${onclick}"${tab ? ` data-top-tab="${tab}"` : ''} class="flex items-center gap-3 w-full px-3 py-2.5 rounded text-sm text-slate-800 hover:bg-slate-100">${lineIcon(icon, 'w-5 h-5 text-ukn-800')}<span>${label}</span></button>`;
    document.getElementById('mobileMenu').innerHTML = `
        <div class="flex items-center justify-between gap-2 px-4 py-3 border-b border-slate-200 sticky top-0 bg-white z-10">
            <div class="min-w-0">
                <div class="font-bold text-slate-900 truncate">${escapeHtml(loggedIn ? (currentUser.full_name || currentUser.username || '') : '訪客')}</div>
                <div class="text-xs text-slate-600">${escapeHtml(loggedIn ? currentUser.role : '未登入')}</div>
            </div>
            <button type="button" onclick="toggleMobileMenu(false)" class="p-2 rounded text-slate-700 hover:bg-slate-100" aria-label="關閉選單">${lineIcon('close', 'w-5 h-5')}</button>
        </div>
        <div class="px-3 py-2 space-y-0.5 border-b border-slate-100">
            ${toolRow('home', '回主頁', `switchTab('${HOME_TAB}')`)}
            ${toolRow('menu', '全部功能', "switchTab('tab-allservices')")}
            ${toolRow('map', '校園地圖', "switchTab('tab-map')", 'tab-map')}
            ${toolRow('link', '所有系統', "switchTab('tab-links')", 'tab-links')}
            ${toolRow('compass', '網站導覽', 'toggleMobileMenu(false); startSiteTour()')}
            ${toolRow('font', `字級：<span class="mobile-font-size">${escapeHtml(document.getElementById('fontSizeText')?.textContent || '標準')}</span>`, 'cycleFontSize(); document.querySelectorAll(\'.mobile-font-size\').forEach(e => e.textContent = document.getElementById(\'fontSizeText\')?.textContent || \'\')')}
            ${toolRow('phone', '加入手機主畫面', 'toggleMobileMenu(false); toolbarInstall()')}
            ${isStaff() ? `<button type="button" onclick="toggleMobileMenu(false); switchTab('tab-notifcenter')" class="sm:hidden flex items-center gap-3 w-full px-3 py-2.5 rounded text-sm text-slate-800 hover:bg-slate-100">${lineIcon('bell', 'w-5 h-5 text-ukn-800')}<span class="flex-1 text-left">通知與待辦</span><span class="mobile-notif-count hidden shrink-0 min-w-5 h-5 px-1.5 rounded-full bg-rose-600 text-white text-[11px] font-bold leading-5 text-center"></span></button>` : ''}
            ${document.getElementById('adminEntryLink')?.getAttribute('href') && !document.getElementById('adminEntryLink').classList.contains('hidden') ? `<a href="${escapeHtml(document.getElementById('adminEntryLink').getAttribute('href'))}" target="_blank" class="flex items-center gap-3 w-full px-3 py-2.5 rounded text-sm text-slate-800 hover:bg-slate-100">${lineIcon('shield', 'w-5 h-5 text-ukn-800')}<span>管理後台 ↗</span></a>` : ''}
        </div>
        <div id="mobileFavs" class="px-3 py-2 border-b border-slate-100"></div>
        <div class="px-4 py-2 space-y-1">
            ${FEATURE_GROUPS.map(g => `
                <div class="border-b border-slate-100 last:border-0">
                    <button type="button" data-group="${g}" onclick="toggleMobileGroup('${g}')" aria-expanded="false"
                        class="mobile-group-toggle w-full flex items-center justify-between px-2 py-2.5 text-left">
                        <span class="text-sm font-bold text-slate-900">${g}${FEATURE_GROUP_DESC[g] ? `<span class="ml-2 text-xs font-normal text-slate-500">${FEATURE_GROUP_DESC[g]}</span>` : ''}</span>
                        <span class="mobile-group-chevron text-slate-600 transition-transform">▾</span>
                    </button>
                    <div class="mobile-group-body hidden grid grid-cols-1 gap-0.5 pb-2">
                        ${FEATURES.filter(f => f.group === g).map(f => `<button type="button" class="mega-link text-sm" data-tab="${f.tab}" onclick="switchTab('${f.tab}')">${f.icon} ${escapeHtml(menuName(f))}</button>`).join('')}
                        ${g === '個人學習' && currentUser.role === '學生' ? `<a class="mega-link text-sm" href="${STUDENT_MOODLE_URL}" target="_blank" rel="noopener noreferrer">💻 Moodle 數位學習 ↗</a>` : ''}
                    </div>
                </div>`).join('')}
        </div>
        <div class="px-3 py-2 border-t border-slate-200 space-y-0.5">
            ${toolRow('report', '問題反映', 'toggleMobileMenu(false); openIssueReport()')}
            ${loggedIn
                ? `<a href="/login" class="flex items-center gap-3 w-full px-3 py-2.5 rounded text-sm text-slate-800 hover:bg-slate-100">${lineIcon('user', 'w-5 h-5 text-ukn-800')}<span>切換帳號</span></a>
                   ${toolRow('logout', '登出', 'logoutUser()')}`
                : `<a href="/login" class="flex items-center gap-3 w-full px-3 py-2.5 rounded text-sm font-bold text-ukn-800 hover:bg-slate-100">${lineIcon('login', 'w-5 h-5')}<span>登入</span></a>`}
        </div>`;
    renderAllServices();
    paintLineIcons();

    const cols = [['互動服務', '申辦服務'], ['個人學習'], ['校園生活', '校務管理']];
    cols.forEach((groups, i) => {
        document.getElementById(`footerCol${i + 1}`).innerHTML = groups.filter(g => FEATURES.some(f => f.group === g)).map(g => `
            <div class="font-bold mb-1">${g}</div>
            ${FEATURES.filter(f => f.group === g).map(f => `<button type="button" onclick="switchTab('${f.tab}')" class="block text-white/75 hover:text-white text-xs py-0.5">${escapeHtml(menuName(f))}</button>`).join('')}`).join('<div class="h-3"></div>');
    });
}

// 12/27 手機 ☰ 選單去重複：上方「常用工具」與「★ 常用功能」已經有的功能，下面分類清單就不再列一次
// (規則一致：上面有，下面就藏起來；取消釘選後會回到分類裡)。整類都在上面時，分類裡寫一行說明，不會變成空的
function dedupeMobileMenu() {
    const menu = document.getElementById('mobileMenu');
    if (!menu) return;
    const top = new Set([...menu.querySelectorAll('#mobileFavs [data-tab], [data-top-tab]')].map(b => b.dataset.tab || b.dataset.topTab));
    menu.querySelectorAll('.mobile-group-body').forEach(body => {
        let shown = 0;
        body.querySelectorAll('[data-tab]').forEach(b => {
            const dup = top.has(b.dataset.tab);
            b.classList.toggle('hidden', dup);
            if (!dup) shown++;
        });
        body.querySelector('.mobile-group-note')?.remove();
        if (!shown && !body.querySelector('a')) body.insertAdjacentHTML('beforeend', '<p class="mobile-group-note px-2 py-1 text-xs text-slate-500">這一類的功能都在上面「常用功能」裡</p>');
    });
}

let megaOpenGroup = null;
function openMegaPanel(group) {
    const panel = document.getElementById('megaPanel');
    megaOpenGroup = group;
    const items = FEATURES.filter(f => f.group === group);
    panel.innerHTML = `
        <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-5 grid grid-cols-2 lg:grid-cols-4 gap-2">
            ${items.map(f => `
                <button type="button" class="mega-link text-left" data-tab="${f.tab}" onclick="switchTab('${f.tab}')">
                    <span class="text-2xl">${f.icon}</span>
                    <span><span class="block font-semibold text-sm">${escapeHtml(menuName(f))}</span><span class="block text-[11px] text-slate-500">${escapeHtml(f.desc)}</span></span>
                </button>`).join('')}
            ${group === '個人學習' && currentUser.role === '學生' ? `<a class="mega-link text-left" href="${STUDENT_MOODLE_URL}" target="_blank" rel="noopener noreferrer"><span class="text-2xl">💻</span><span><span class="block font-semibold text-sm">Moodle 數位學習 ↗</span><span class="block text-[11px] text-slate-500">前往課程教材與線上作業</span></span></a>` : ''}
        </div>`;
    panel.classList.remove('hidden');
    document.querySelectorAll('#megaNav [data-group]').forEach(b => {
        b.classList.toggle('open', b.dataset.group === group);
        b.setAttribute('aria-expanded', b.dataset.group === group ? 'true' : 'false');
    });
    highlightNav(currentTabId);
}

function closeMegaPanel() {
    megaOpenGroup = null;
    document.getElementById('megaPanel').classList.add('hidden');
    document.querySelectorAll('#megaNav [data-group], #megaNav [data-favs]').forEach(b => { b.classList.remove('open'); b.setAttribute('aria-expanded', 'false'); });
}

function toggleMegaPanel(group) {
    if (megaOpenGroup === group) closeMegaPanel(); else openMegaPanel(group);
}

function toggleMobileMenu(force) {
    const menu = document.getElementById('mobileMenu');
    const open = force !== undefined ? force : menu.classList.contains('hidden');
    if (open && typeof renderNotifications === 'function') renderNotifications();  // ☰ 裡的未讀數保持最新
    const wasOpen = !menu.classList.contains('hidden');
    menu.classList.toggle('hidden', !open);
    document.getElementById('mobileMenuBackdrop')?.classList.toggle('hidden', !open);
    document.getElementById('mobileMenuBtn').setAttribute('aria-expanded', open ? 'true' : 'false');
    // 側邊選單開著時後面的頁面不捲動
    if (open !== wasOpen && document.getElementById('uiModal')?.classList.contains('hidden') !== false) document.body.style.overflow = open ? 'hidden' : '';
}

// 「全部功能」頁 (tab-allservices)：依身分把全部功能分大類列出，大類是卡片、卡片裡分小標題、兩欄連結
// ---------- 常用功能：上方選單的「常用功能 ▾」與手機 ☰ 裡的那一區 (清單就是 pinnedKeys) ----------
function favItems() { return pinnedKeys.map(featureByKey).filter(Boolean); }
const FAV_EMPTY = '還沒有常用功能。到「全部功能」在想要的功能旁邊按 ☆ 就會放到這裡。';

function renderFavorites() {
    const box = document.getElementById('mobileFavs');
    if (box) {
        const items = favItems();
        box.innerHTML = `<div class="px-2 pb-1 text-xs font-bold text-accent-500">★ 常用功能</div>` + (items.length
            ? `<div class="grid grid-cols-1 gap-0.5">${items.map(f => `<button type="button" class="mega-link text-sm" data-tab="${f.tab}" onclick="switchTab('${f.tab}')">${f.icon} ${escapeHtml(menuName(f))}</button>`).join('')}</div>`
            : `<p class="px-2 text-xs text-slate-600">${FAV_EMPTY}</p>`);
    }
    dedupeMobileMenu();
    if (megaOpenGroup === 'favs') openFavPanel();
}

function openFavPanel() {
    const panel = document.getElementById('megaPanel');
    megaOpenGroup = 'favs';
    const items = favItems();
    panel.innerHTML = `
        <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-5">
            ${items.length ? `<div class="grid grid-cols-2 lg:grid-cols-4 gap-2">${items.map(f => `
                <button type="button" class="mega-link text-left" data-tab="${f.tab}" onclick="switchTab('${f.tab}')">
                    <span class="text-2xl">${f.icon}</span>
                    <span><span class="block font-semibold text-sm">${escapeHtml(menuName(f))}</span><span class="block text-[11px] text-slate-500">${escapeHtml(f.desc)}</span></span>
                </button>`).join('')}</div>` : `<p class="text-sm text-slate-600">${FAV_EMPTY}</p>`}
            <div class="mt-3 flex flex-wrap items-center justify-end gap-x-4 gap-y-1">
                ${canBindLine() ? `<button type="button" data-line-bind onclick="openLineBindModal()" class="text-xs text-ukn-700 hover:underline">🔗 綁定 LINE</button>
                    <span class="text-[11px] text-slate-500">${lineBindHint()}</span>` : ''}
                <button type="button" onclick="switchTab('tab-allservices')" class="text-xs text-ukn-700 hover:underline">到全部功能設定 →</button>
            </div>
        </div>`;
    panel.classList.remove('hidden');
    const btn = document.querySelector('#megaNav [data-favs]');
    btn?.classList.add('open');
    btn?.setAttribute('aria-expanded', 'true');
}

let allServicesQuery = '';
let allServicesActiveGroup = 'all';

function normalizeAllServicesText(s) {
    return String(s || '').normalize('NFKC').toLowerCase().trim();
}

function filterAllServices(val) {
    allServicesQuery = String(val || '');
    const clearBtn = document.getElementById('allServicesClearBtn');
    if (clearBtn) clearBtn.classList.toggle('hidden', !allServicesQuery.trim());
    renderAllServices();
}

function setAllServicesGroup(group) {
    allServicesActiveGroup = group || 'all';
    renderAllServices();
}

function clearAllServicesFilter() {
    allServicesQuery = '';
    allServicesActiveGroup = 'all';
    const input = document.getElementById('allServicesSearch');
    if (input) input.value = '';
    const clearBtn = document.getElementById('allServicesClearBtn');
    if (clearBtn) clearBtn.classList.add('hidden');
    renderAllServices();
}

function getAllServicesCatalog() {
    const groups = [...FEATURE_GROUPS, ...(FEATURES.some(f => f.group === '導師班') && !FEATURE_GROUPS.includes('導師班') ? ['導師班'] : [])];
    const sections = [];
    groups.forEach(g => {
        const items = FEATURES.filter(f => f.group === g)
            .map((f, i) => [f, i])
            .sort((a, b) => (orderIndex(FEATURE_KEY_ORDER, a[0].key) - orderIndex(FEATURE_KEY_ORDER, b[0].key)) || (a[1] - b[1]))
            .map(([f]) => ({
                key: f.key,
                name: f.name,
                icon: f.icon || '📌',
                desc: f.desc || '',
                group: g,
                subgroup: FEATURE_SUBGROUPS[f.key] || '其他',
                keywords: FEATURE_KEYWORDS[f.key] || '',
                pinnable: true,
                action: `switchTab('${f.tab}')`,
            }));
        if (g === '個人學習' && currentUser?.role === '學生') {
            items.push({
                key: 'ext-moodle',
                name: 'Moodle 數位學習 ↗',
                icon: '💻',
                desc: '前往學校 Moodle 平台查看課程教材與繳交線上作業',
                group: g,
                subgroup: '選課與修業',
                keywords: 'Moodle 數位學習 教材 作業 遠距 線上課程',
                pinnable: false,
                href: STUDENT_MOODLE_URL,
            });
        }
        if (g === '互動服務') {
            items.push({
                key: 'tool-issue-feedback',
                name: '問題反映',
                icon: '📮',
                desc: '回報系統問題、資料異常或提供改善建議',
                group: g,
                subgroup: '回饋',
                keywords: '回報 客服 錯誤 建議 意見 回饋 報修',
                pinnable: false,
                action: 'openIssueReport()',
            });
        }
        if (items.length) sections.push({ group: g, items });
    });

    const toolItems = [
        ...(featureByKey('links') ? [{
            key: 'tool-links',
            name: '常用系統',
            icon: '🔗',
            desc: '快速連結校務行政、Moodle、圖書館等校內外常用網站',
            group: '常用工具',
            subgroup: '快速捷徑',
            keywords: '所有系統 外部連結 校務系統 入口',
            pinnable: false,
            action: "switchTab('tab-links')",
        }] : []),
        ...(featureByKey('map') ? [{
            key: 'tool-map',
            name: '校園地圖',
            icon: '🗺️',
            desc: '查詢各棟大樓教室位置、老師辦公室與即時授課狀態',
            group: '常用工具',
            subgroup: '快速捷徑',
            keywords: '大樓 位置 教室 老師辦公室 導航',
            pinnable: false,
            action: "switchTab('tab-map')",
        }] : []),
        {
            key: 'tool-tour',
            name: '網站導覽',
            icon: '🧭',
            desc: '重新開啟互動式導覽，一步一步認識本身分常用功能',
            group: '常用工具',
            subgroup: '快速捷徑',
            keywords: '新手 教學 指引 說明 操作導覽',
            pinnable: false,
            action: 'startSiteTour()',
        },
        {
            key: 'tool-report',
            name: '問題反映',
            icon: '📮',
            desc: '遇到操作問題或想提供建議，直接送出給管理團隊',
            group: '常用工具',
            subgroup: '快速捷徑',
            keywords: '回報 錯誤 建議 客服 意見',
            pinnable: false,
            action: 'openIssueReport()',
        },
    ];
    sections.push({ group: '常用工具', items: toolItems });
    return sections;
}

function renderAllServices() {
    const box = document.getElementById('allServicesGrid');
    if (!box) return;
    const sections = getAllServicesCatalog();
    const validGroups = new Set(['all', 'favs', ...sections.map(s => s.group)]);
    if (!validGroups.has(allServicesActiveGroup)) allServicesActiveGroup = 'all';

    const qTokens = normalizeAllServicesText(allServicesQuery).split(/\s+/).filter(Boolean);
    const matchesQuery = item => {
        if (!qTokens.length) return true;
        const hay = normalizeAllServicesText(`${item.name} ${item.desc} ${item.group} ${item.subgroup} ${item.keywords}`);
        return qTokens.every(tok => hay.includes(tok));
    };

    const uniqueFeatureCount = sections
        .filter(s => s.group !== '常用工具')
        .reduce((sum, s) => sum + s.items.length, 0);
    const totalBadge = document.getElementById('allServicesTotalBadge');
    if (totalBadge) totalBadge.textContent = `共 ${uniqueFeatureCount} 項服務`;
    // 12/27：訪客沒有帳號可以存常用功能，不顯示 ☆、已釘選幾項，改寫「登入後可釘選」
    const canPin = isLoggedIn();
    const hint = document.getElementById('allServicesHint');
    if (hint) {
        hint.innerHTML = canPin
            ? '點選功能卡片即可前往；按卡片右上角 <span class="text-accent-500 font-bold">☆</span> 可加入上方「常用功能」（最多 12 個，存在帳號裡）。'
            : '點選功能卡片即可前往；登入後可按 <span class="text-accent-500 font-bold">☆</span> 釘選自己的常用功能。';
    }

    const filterBar = document.getElementById('allServicesFilterBar');
    if (filterBar) {
        const favCount = favItems().length;
        const pill = (id, label, count, icon = '') => {
            const active = allServicesActiveGroup === id;
            const cls = active
                ? 'bg-ukn-800 text-white border-ukn-800 shadow-sm'
                : 'bg-white text-slate-700 border-slate-200 hover:border-ukn-300 hover:bg-ukn-50 hover:text-ukn-800';
            return `<button type="button" onclick="setAllServicesGroup('${escapeHtml(id)}')" aria-pressed="${active}"
                class="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-full border text-xs font-semibold transition cursor-pointer ${cls}">
                ${icon ? `<span aria-hidden="true">${icon}</span>` : ''}
                <span>${escapeHtml(label)}</span>
                <span class="text-[11px] px-1.5 py-0.2 rounded-full ${active ? 'bg-white/20 text-white' : 'bg-slate-100 text-slate-600'}">${count}</span>
            </button>`;
        };
        filterBar.innerHTML = [
            pill('all', '全部', uniqueFeatureCount),
            pill('favs', '常用功能', favCount, '★'),
            ...sections.map(s => pill(s.group, s.group, s.items.length, FEATURE_GROUP_META[s.group]?.icon || '📁')),
        ].join('');
    }

    const pinnedBar = document.getElementById('allServicesPinnedBar');
    if (pinnedBar) {
        const favs = favItems();
        const showPinnedBar = allServicesActiveGroup === 'all' && !qTokens.length;
        pinnedBar.classList.toggle('hidden', !showPinnedBar);
        if (showPinnedBar) {
            pinnedBar.innerHTML = `
                <section class="bg-white rounded-xl border border-slate-200 px-4 py-3.5 shadow-sm space-y-2.5">
                    <div class="flex flex-wrap items-center justify-between gap-2">
                        <div class="flex items-center gap-2">
                            <span class="text-accent-500 text-base leading-none" aria-hidden="true">★</span>
                            <h3 class="text-sm font-bold text-slate-900">${canPin ? '我的常用功能' : '常用功能'}</h3>
                            ${canPin ? `<span class="text-xs text-slate-500">（已釘選 ${favs.length} / ${MAX_PINNED}）</span>` : ''}
                        </div>
                        ${!canPin ? `<span class="text-[11px] text-slate-500">登入後可釘選自己的常用功能</span>`
                            : favs.length ? `<span class="text-[11px] text-slate-500">點名稱直接開啟，點 ★ 可取消釘選</span>` : ''}
                    </div>
                    ${favs.length
                        ? `<div class="flex flex-wrap gap-2">${favs.map(f => `
                            <div class="inline-flex items-center rounded-lg border border-ukn-200 bg-ukn-50 hover:bg-ukn-100 transition overflow-hidden">
                                <button type="button" onclick="switchTab('${f.tab}')"
                                    class="inline-flex items-center gap-1.5 pl-3 pr-2 py-1.5 text-xs font-semibold text-ukn-900 hover:text-ukn-700 cursor-pointer">
                                    <span aria-hidden="true">${f.icon}</span>
                                    <span>${escapeHtml(f.name)}</span>
                                </button>
                                ${canPin ? `<button type="button" onclick="togglePin('${f.key}', event)"
                                    aria-label="從常用功能移除：${escapeHtml(f.name)}" title="從常用功能移除"
                                    class="px-2 py-1.5 text-xs text-accent-500 hover:bg-amber-100 border-l border-ukn-200 cursor-pointer">★</button>` : ''}
                            </div>`).join('')}</div>`
                        : `<p class="text-xs text-slate-500">${canPin ? FAV_EMPTY : '登入後可釘選常用功能'}</p>`}
                </section>`;
        }
    }

    const renderCard = (item, meta) => {
        const pinnable = item.pinnable && canPin;
        const on = pinnable && pinnedKeys.includes(item.key);
        const bodyInner = `
            <span class="w-10 h-10 rounded-lg border flex items-center justify-center text-xl shrink-0 ${meta.iconBox}" aria-hidden="true">${item.icon}</span>
            <span class="min-w-0 flex-1">
                <span class="block text-sm font-bold text-slate-900 group-hover:text-ukn-800 leading-snug">${escapeHtml(item.name)}</span>
                ${item.desc ? `<span class="block text-xs text-slate-600 mt-1 leading-relaxed">${escapeHtml(item.desc)}</span>` : ''}
            </span>`;
        const mainAction = item.href
            ? `<a href="${escapeHtml(item.href)}" target="_blank" rel="noopener noreferrer" class="flex items-start gap-3 text-left flex-1 min-w-0 ${pinnable ? 'pr-8' : ''}">${bodyInner}</a>`
            : `<button type="button" onclick="${item.action}" class="flex items-start gap-3 text-left flex-1 min-w-0 ${pinnable ? 'pr-8' : ''} cursor-pointer">${bodyInner}</button>`;
        const pinBtn = pinnable
            ? `<button type="button" onclick="togglePin('${item.key}', event)" aria-pressed="${on}"
                aria-label="${on ? '從常用功能移除' : '加入常用功能'}：${escapeHtml(item.name)}"
                title="${on ? '從常用功能移除' : '加入常用功能'}"
                class="absolute top-2.5 right-2.5 w-8 h-8 rounded-full flex items-center justify-center text-base leading-none transition cursor-pointer ${on ? 'text-accent-500 bg-accent-50 hover:bg-amber-100' : 'text-slate-400 hover:text-accent-500 hover:bg-slate-100'}">${on ? '★' : '☆'}</button>`
            : '';
        return `<div class="group relative flex items-stretch rounded-xl border ${on ? 'border-ukn-200 bg-ukn-50' : 'border-slate-200 bg-slate-50/50'} hover:bg-ukn-50 hover:border-ukn-300 p-3.5 transition">${mainAction}${pinBtn}</div>`;
    };

    if (allServicesActiveGroup === 'favs') {
        const favCards = favItems().map(f => ({
            key: f.key,
            name: f.name,
            icon: f.icon || '📌',
            desc: f.desc || '',
            group: f.group,
            subgroup: FEATURE_SUBGROUPS[f.key] || '其他',
            keywords: FEATURE_KEYWORDS[f.key] || '',
            pinnable: true,
            action: `switchTab('${f.tab}')`,
        })).filter(matchesQuery);

        box.innerHTML = favCards.length
            ? `<section class="bg-white rounded-xl border border-slate-200 p-4 sm:p-5 shadow-sm space-y-4">
                <div class="flex flex-wrap items-center justify-between gap-2 border-b border-slate-100 pb-3">
                    <div class="flex items-center gap-2.5">
                        <span class="w-9 h-9 rounded-lg border bg-amber-50 border-amber-200 text-accent-500 flex items-center justify-center text-lg" aria-hidden="true">★</span>
                        <div>
                            <h3 class="font-bold text-base text-slate-900">${canPin ? '我的常用功能' : '常用功能'}</h3>
                            <p class="text-xs text-slate-500">${canPin ? `已釘選 ${favItems().length} / ${MAX_PINNED} 項，會同步顯示在上方「常用功能 ▾」與 LINE 選單` : '登入後可釘選常用功能'}</p>
                        </div>
                    </div>
                </div>
                <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3">
                    ${favCards.map(item => renderCard(item, FEATURE_GROUP_META[item.group] || FEATURE_GROUP_META['常用工具'])).join('')}
                </div>
            </section>`
            : `<section class="bg-white rounded-xl border border-slate-200 p-8 text-center space-y-3">
                <div class="text-3xl" aria-hidden="true">☆</div>
                <p class="text-sm font-bold text-slate-800">${qTokens.length ? '常用功能中沒有符合關鍵字的項目' : '還沒有釘選任何常用功能'}</p>
                <p class="text-xs text-slate-500">${canPin ? FAV_EMPTY : '登入後可釘選常用功能'}</p>
                <button type="button" onclick="clearAllServicesFilter()" class="inline-flex items-center gap-1 rounded-lg bg-ukn-800 hover:bg-ukn-900 text-white text-xs font-semibold px-4 py-2 transition cursor-pointer">瀏覽全部功能</button>
            </section>`;
        return;
    }

    const renderedSections = sections
        .filter(sec => allServicesActiveGroup === 'all' || sec.group === allServicesActiveGroup)
        .map(sec => {
            const matched = sec.items.filter(matchesQuery);
            if (!matched.length) return '';
            const meta = FEATURE_GROUP_META[sec.group] || FEATURE_GROUP_META['常用工具'];
            const subs = [...new Set(matched.map(item => item.subgroup || '其他'))]
                .map((sub, i) => [sub, i])
                .sort((a, b) => (orderIndex(FEATURE_SUBGROUP_ORDER, a[0]) - orderIndex(FEATURE_SUBGROUP_ORDER, b[0])) || (a[1] - b[1]))
                .map(([sub]) => sub);
            const showSubHeader = subs.length > 1;
            return `
                <section class="bg-white rounded-xl border border-slate-200 p-4 sm:p-5 shadow-sm space-y-4">
                    <div class="flex flex-wrap items-center justify-between gap-2 border-b border-slate-100 pb-3">
                        <div class="flex items-center gap-3 min-w-0">
                            <span class="w-9 h-9 rounded-lg border flex items-center justify-center text-lg shrink-0 ${meta.iconBox}" aria-hidden="true">${meta.icon}</span>
                            <div class="min-w-0">
                                <div class="flex flex-wrap items-center gap-2">
                                    <h3 class="font-bold text-base text-slate-900">${escapeHtml(sec.group)}</h3>
                                    <span class="text-[11px] font-semibold px-2 py-0.5 rounded-full border ${meta.badge}">${matched.length} 項</span>
                                </div>
                                ${FEATURE_GROUP_DESC[sec.group] ? `<p class="text-xs text-slate-500 mt-0.5">${escapeHtml(FEATURE_GROUP_DESC[sec.group])}</p>` : ''}
                            </div>
                        </div>
                    </div>
                    <div class="space-y-4">
                        ${subs.map(sub => `
                            <div class="space-y-2.5">
                                ${showSubHeader ? `<h4 class="flex items-center gap-2 text-xs font-bold text-slate-700">
                                    <span class="w-1 h-3.5 rounded-full bg-ukn-600" aria-hidden="true"></span>
                                    <span>${escapeHtml(sub)}</span>
                                </h4>` : ''}
                                <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3">
                                    ${matched.filter(item => (item.subgroup || '其他') === sub).map(item => renderCard(item, meta)).join('')}
                                </div>
                            </div>`).join('')}
                    </div>
                </section>`;
        })
        .filter(Boolean);

    if (!renderedSections.length) {
        const safeQ = escapeHtml(allServicesQuery.trim());
        box.innerHTML = `
            <section class="bg-white rounded-xl border border-slate-200 p-8 text-center space-y-3">
                <div class="text-3xl" aria-hidden="true">🔍</div>
                <p class="text-sm font-bold text-slate-900">找不到符合「${safeQ}」的功能</p>
                <p class="text-xs text-slate-500">試試看換個關鍵字，或前往「智慧搜尋」查詢全校規章與行政申辦流程。</p>
                <div class="flex flex-wrap items-center justify-center gap-2 pt-1">
                    <button type="button" onclick="clearAllServicesFilter()"
                        class="rounded-lg border border-slate-300 bg-white hover:bg-slate-50 text-slate-700 text-xs font-semibold px-4 py-2 transition cursor-pointer">清除篩選條件</button>
                    ${typeof homeAsk === 'function' && featureByKey('assistant') && allServicesQuery.trim()
                        ? `<button type="button" onclick="homeAsk(document.getElementById('allServicesSearch')?.value || '')"
                            class="rounded-lg bg-ukn-800 hover:bg-ukn-900 text-white text-xs font-semibold px-4 py-2 transition cursor-pointer">用「智慧搜尋」查「${safeQ}」➔</button>`
                        : ''}
                </div>
            </section>`;
        return;
    }

    box.innerHTML = renderedSections.join('');
}

// 手機選單每個分類預設收起來，點了才展開那一類 (跟首頁「常用服務」的顯示全部服務同樣邏輯)
function toggleMobileGroup(group) {
    document.querySelectorAll('#mobileMenu .mobile-group-toggle').forEach(btn => {
        const body = btn.nextElementSibling;
        const isThis = btn.dataset.group === group;
        const willOpen = isThis && body.classList.contains('hidden');
        body.classList.toggle('hidden', !willOpen);
        btn.setAttribute('aria-expanded', willOpen ? 'true' : 'false');
        btn.querySelector('.mobile-group-chevron').style.transform = willOpen ? 'rotate(180deg)' : '';
    });
}

function highlightNav(tabId) {
    const f = featureByTab(tabId);
    document.querySelectorAll('#megaNav [data-group]').forEach(b => b.classList.toggle('active', !!f && b.dataset.group === f.group));
    document.querySelector('#megaNav [data-home]')?.classList.toggle('active', tabId === HOME_TAB);
    document.querySelectorAll('[data-tab]').forEach(el => el.classList.toggle('active', el.dataset.tab === tabId));
}

let currentTabId = HOME_TAB;
// 離開分頁前的提醒 (例如推薦選課的結果還沒按「確定」)：guard() 回傳提醒文字就跳確認，回傳 null 不擋
const tabLeaveGuards = {};
function registerTabLeaveGuard(tabId, guard) { tabLeaveGuards[tabId] = guard; }

function switchTab(tabId, { updateHash = true, skipScroll = false } = {}) {
    if (tabId === 'tab-faculty') tabId = 'tab-map';
    const target = document.getElementById(tabId);
    if (!target) return;
    const leaving = typeof currentTabId !== 'undefined' ? currentTabId : null;
    if (leaving && leaving !== tabId && tabLeaveGuards[leaving]) {
        const msg = tabLeaveGuards[leaving]();
        if (msg && !confirm(msg)) return;
    }
    document.querySelectorAll('.tab-content').forEach(el => el.classList.add('hidden'));
    target.classList.remove('hidden');
    currentTabId = tabId;
    highlightNav(tabId);
    closeMegaPanel();
    toggleMobileMenu(false);
    if (updateHash) {
        const f = featureByTab(tabId);
        history.replaceState(null, '', f ? `#${f.key}` : location.pathname);
    }
    document.title = `${featureByTab(tabId)?.name || (tabId === 'tab-allservices' ? '全部功能' : '首頁')}｜${typeof siteName === 'function' ? siteName() : '康寧大學資管科智慧校園服務平台'}`;
    if (tabLoaders[tabId] && (!loadedTabs.has(tabId) || ['tab-home', 'tab-counseling', 'tab-notices', 'tab-classattend', 'tab-meetings', 'tab-lowincome', 'tab-studentloan', 'tab-notifcenter', 'tab-insights'].includes(tabId))) {
        loadedTabs.add(tabId);
        Promise.resolve(tabLoaders[tabId]()).catch(err => console.error(err));
    }
    if (!skipScroll) window.scrollTo({ top: 0, behavior: 'smooth' });
}

function tabFromHash() {
    const key = decodeURIComponent(location.hash.replace('#', ''));
    if (key === 'faculty') return 'tab-map';
    if (key === 'allservices') return 'tab-allservices';  // LINE 的「請先綁定」訊息連到這裡
    if (key === 'makeup') return 'tab-makeup';  // 12/27 老師功能：選單不給學生／家長／訪客看，但直接打網址要顯示「這是老師使用的功能」，不是默默回首頁
    if (scholarshipHashId()) return 'tab-scholarship';  // 12/27 智慧搜尋「看身分」的名稱連到某一項 (#scholarship-11)
    return featureByKey(key)?.tab || HOME_TAB;
}
function scholarshipHashId() {
    const m = decodeURIComponent(location.hash.replace('#', '')).match(/^scholarship-(\d+)$/);
    return m ? Number(m[1]) : null;
}
function isAnnouncementsHash() { return decodeURIComponent(location.hash.replace('#', '')) === 'announcements'; }
function isVisitHash() { return decodeURIComponent(location.hash.replace('#', '')) === 'visit'; }
function isScrollAnchorHash() { return isAnnouncementsHash() || isVisitHash() || !!scholarshipHashId(); }
function maybeScrollToHashTarget() {
    if (scholarshipHashId() && typeof focusScholarshipItem === 'function') focusScholarshipItem(scholarshipHashId());
    if (isAnnouncementsHash()) {
        // 學生首頁精簡版平常不顯示公告區，從 #announcements 連進來時才打開
        document.getElementById('tab-home')?.classList.add('show-news');
        setTimeout(() => document.getElementById('homeNewsSection')?.scrollIntoView({ behavior: 'auto', block: 'start' }), 0);
    }
    if (isVisitHash()) {
        // 預約參觀表單藏在首頁的 <details> 折疊區塊裡，跳過去前先展開，不然只會看到收合的標題列
        setTimeout(() => {
            const details = document.getElementById('visitBookingDetails');
            if (details) details.open = true;
            details?.scrollIntoView({ behavior: 'auto', block: 'start' });
        }, 0);
    }
}
window.addEventListener('hashchange', () => {
    switchTab(tabFromHash(), { updateHash: false, skipScroll: isScrollAnchorHash() });
    maybeScrollToHashTarget();
});

// ---------- 首頁：主視覺輪播 ----------

// 校園照片取自 Wikimedia Commons (CC 授權，依授權條款須標示作者與授權；已縮小尺寸)
const HERO_PHOTOS = {
    gate2017: { src: '/img/hero/campus-gate-2017.jpg', credit: 'Solomon203', license: 'CC BY-SA 4.0', licenseUrl: 'https://creativecommons.org/licenses/by-sa/4.0/', source: 'https://commons.wikimedia.org/wiki/File:Taipei_Campus,_University_of_Kang_Ning_20170806.jpg' },
    gate2016: { src: '/img/hero/campus-gate-2016.jpg', credit: 'Padai', license: 'CC BY-SA 4.0', licenseUrl: 'https://creativecommons.org/licenses/by-sa/4.0/', source: 'https://commons.wikimedia.org/wiki/File:Taipei_Campus,_University_of_Kang_Ning_20160925.jpg' },
    gate2012: { src: '/img/hero/campus-gate-2012.jpg', credit: '玄史生', license: 'CC0', licenseUrl: 'https://creativecommons.org/publicdomain/zero/1.0/', source: 'https://commons.wikimedia.org/wiki/File:Kang-Ning_Junior_College_of_Medical_Care_and_Management_20120929.jpg' },
};

// tint：疊在照片上的半透明色 (左深右淺)，讓白字在照片上也看得清楚；pos：照片裁切位置
const HERO_SLIDES = [
    { tab: 'tab-calendar', kicker: '行事曆', title: '假日、申辦期限、我的行程，一張月曆看完', text: '點開事項就知道要準備什麼，已截止的自動變灰。', tint: '0,51,119', photo: 'gate2017', pos: 'center 40%' },
    { tab: 'tab-plan', kicker: '選課檢查', title: '選課前先檢查：學分夠不夠、會不會撞修', text: '以畢業 220 學分試算，衝堂、重複修習、擋修一次抓出來。', tint: '0,29,68', photo: 'gate2012', pos: 'center 55%' },
    { tab: 'tab-certs', kicker: '證照與競賽', title: '證照獎狀線上上傳，班導確認就算數', text: '還能看看同年級有多少人拿到同一張證照。', tint: '124,45,18', photo: 'gate2016', pos: 'center 55%' },
    { tab: 'tab-map', kicker: '新生專區', title: '找教室、找老師，不再迷路', text: '校園地圖搜尋教室代碼，還看得到老師現在有沒有課。', tint: '6,78,59', photo: 'gate2017', pos: 'right 60%' },
];

function heroBackground(s) {
    const p = HERO_PHOTOS[s.photo];
    return `linear-gradient(90deg, rgba(${s.tint},.88) 0%, rgba(${s.tint},.55) 50%, rgba(${s.tint},.15) 100%), url('${p.src}') ${s.pos} / cover no-repeat, rgb(${s.tint})`;
}
let heroIndex = 0, heroTimer = null;

function renderHero() {
    document.getElementById('heroTrack').innerHTML = HERO_SLIDES.map((s, i) => {
        const p = HERO_PHOTOS[s.photo];
        return `
        <div class="hero-slide" style="background:${heroBackground(s)}" role="group" aria-roledescription="slide" aria-label="${i + 1} / ${HERO_SLIDES.length}">
            <div class="hero-credit">照片：<a href="${p.source}" target="_blank" rel="noopener noreferrer">${p.credit} / Wikimedia Commons</a>，<a href="${p.licenseUrl}" target="_blank" rel="noopener noreferrer">${p.license}</a></div>
            <div class="max-w-7xl mx-auto w-full px-6 sm:px-10 pb-12 sm:pb-14 space-y-2">
                <div class="inline-block text-xs font-bold bg-accent-500 px-2 py-0.5 rounded">${s.kicker}</div>
                <h2 class="text-xl sm:text-3xl font-bold leading-snug max-w-2xl">${s.title}</h2>
                <p class="text-sm sm:text-base opacity-90 max-w-2xl">${s.text}</p>
                <button type="button" onclick="switchTab('${s.tab}')" class="mt-2 inline-block border border-white/80 hover:bg-white hover:text-ukn-900 text-sm font-semibold px-4 py-1.5 rounded transition">立即使用 ➔</button>
            </div>
        </div>`;
    }).join('');
    document.getElementById('heroDots').innerHTML = HERO_SLIDES.map((_, i) =>
        `<button type="button" class="hero-dot" aria-label="第 ${i + 1} 張" onclick="heroGo(${i}, true)"></button>`).join('');
    heroGo(0, true);
    const hero = document.querySelector('.hero');
    hero.addEventListener('mouseenter', () => clearInterval(heroTimer));
    hero.addEventListener('mouseleave', startHeroTimer);
    startHeroTimer();
}

function startHeroTimer() {
    clearInterval(heroTimer);
    if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
    heroTimer = setInterval(() => heroGo(1), 6000);
}

function heroGo(step, absolute = false) {
    heroIndex = absolute ? step : (heroIndex + step + HERO_SLIDES.length) % HERO_SLIDES.length;
    document.getElementById('heroTrack').style.transform = `translateX(-${heroIndex * 100}%)`;
    document.querySelectorAll('.hero-dot').forEach((d, i) => d.classList.toggle('active', i === heroIndex));
}

// ---------- 首頁：常用服務置頂 ----------

let pinnedKeys = [];
const PIN_STORAGE = 'ukn_pinned_services';

async function loadPinned() {
    if (isLoggedIn()) {
        try {
            pinnedKeys = (await api('/api/campus/prefs')).data.pinned;
        } catch (e) { pinnedKeys = []; }
    } else {
        try { pinnedKeys = JSON.parse(localStorage.getItem(PIN_STORAGE) || 'null') || ['calendar', 'assistant', 'course-plan', 'map']; }
        catch (e) { pinnedKeys = ['calendar', 'assistant', 'course-plan', 'map']; }
    }
    pinnedKeys = pinnedKeys.filter(k => featureByKey(k));
    renderServices();
    paintLineBindButtons();
}

// 「綁定 LINE」按鈕在「全部功能」頁與「常用功能」下拉選單裡；未登入不顯示 (家長也能綁，在 LINE 看到的是孩子的資料)
function canBindLine() { return isLoggedIn(); }
// 按鈕旁的一行說明：老師、行政人員在 LINE 能查的跟學生不同
function lineBindHint() {
    if (currentUser?.role === '老師') return '綁定後，在 LINE 就能查待簽核通知、我的課表';
    if (typeof isStaff === 'function' && isStaff()) return '綁定後，在 LINE 就能查待處理的案件';
    return '綁定後，在 LINE 就能查通知、學分、課表、申請進度';
}
function paintLineBindButtons() {
    document.querySelectorAll('[data-line-bind-hint]').forEach(p => { p.textContent = lineBindHint(); p.classList.toggle('hidden', !canBindLine()); });
    document.querySelectorAll('[data-line-bind]').forEach(b => b.classList.toggle('hidden', !canBindLine()));
    paintGoogleBind();
}

// ---------- 綁定 Google 帳號 (google_login 套件)：綁好之後登入頁可以直接用 Google 登入 ----------
const GOOGLE_BIND_CLS = 'rounded border border-slate-200 bg-white px-3 py-1.5 text-xs font-semibold text-ukn-700 hover:border-ukn-300 hover:bg-ukn-50';

async function paintGoogleBind() {
    const box = document.getElementById('googleBindBox');
    if (!box) return;
    if (!isLoggedIn() || currentUser.role === '訪客') { box.classList.add('hidden'); return; }
    let st = { enabled: false, linked: null };
    try { st = await api('/api/auth/google/status'); } catch (e) { /* 讀不到就當沒設定 */ }
    box.classList.remove('hidden');
    box.innerHTML = st.linked
        ? `<span class="inline-flex items-center gap-2 rounded border border-emerald-200 bg-emerald-50 px-3 py-1.5 text-xs text-emerald-800">✅ 已綁定 Google：${escapeHtml(st.linked.email)}
               <button type="button" onclick="unlinkGoogle()" class="text-rose-700 hover:underline">解除</button></span>`
        : st.enabled
            ? `<a href="/auth/google/start?mode=link" class="${GOOGLE_BIND_CLS} inline-block">🔑 綁定 Google 帳號，之後可用 Google 登入</a>`
            : `<span class="text-[11px] text-slate-500">Google 登入尚未開放</span>`;
}

async function unlinkGoogle() {
    if (!confirm('要解除 Google 帳號綁定嗎？之後只能用學號密碼登入。')) return;
    try { toast((await api('/api/auth/google/unlink', { method: 'POST' })).message); }
    catch (e) { toast(e.message, 'error'); }
    paintGoogleBind();
}

// 從 Google 綁定頁回來：網址帶 ?google_linked= 或 ?google_error=，顯示結果後把網址清乾淨
(function showGoogleBindResult() {
    const q = new URLSearchParams(location.search);
    const linked = q.get('google_linked'), err = q.get('google_error');
    if (!linked && !err) return;
    history.replaceState(null, '', location.pathname + location.hash);
    setTimeout(() => toast(linked ? `已綁定 Google 帳號 ${linked}，下次可以在登入頁按「使用 Google 帳號登入」` : err, linked ? 'success' : 'error'), 800);
})();

// 報修表單「在校園地圖上看」：網址帶 ?map=C3080 (或大樓代碼) → 打開校園地圖並標出位置
(function openMapFromQuery() {
    const target = new URLSearchParams(location.search).get('map');
    if (!target || target.length > 40) return;
    history.replaceState(null, '', location.pathname + '#map');
    setTimeout(() => { switchTab('tab-map'); findOnMap(target, { term: target, target, auto: true }); }, 800);
})();

// ---------- 綁定 LINE：取代碼，在官方帳號聊天室輸入 (或選單「設定常用功能」) ----------

let lineBindModalOpen = false;
let lineBindPoll = 0;   // 每 3 秒問一次 LINE 那邊用掉代碼了沒；關掉視窗或重拿代碼就換新的一輪
const LINE_BIND_POLL_MS = 3000;

async function openLineBindModal() {
    lineBindModalOpen = true;
    const round = ++lineBindPoll;
    openModal('綁定 LINE', '<div class="text-sm text-slate-500">取得代碼中…</div>');
    try {
        const res = await api('/api/line/bind/start', { method: 'POST' });
        const { code, expires_in, already_bound, chat_ready, oa_url, issued_at, site, line_site } = res.data;
        const minutes = Math.round(expires_in / 60);
        openModal('綁定 LINE', `
            <div class="space-y-3 text-sm">
                ${already_bound ? '<p class="text-xs text-amber-600">你的帳號已經綁定過 LINE；再綁一次會改成綁到最新操作的那個 LINE 帳號。</p>' : ''}
                ${line_site ? `<p class="rounded border border-amber-300 bg-amber-50 px-3 py-2 text-xs text-amber-800 break-all">⚠️ LINE 官方帳號目前連到 <b>${escapeHtml(line_site)}</b>，這裡 (${escapeHtml(site)}) 拿的代碼在 LINE 會顯示「找不到」。請改到
                    <a href="${escapeHtml(line_site)}/#allservices" target="_blank" rel="noopener" class="font-bold underline">${escapeHtml(line_site)}</a> 登入後再按「綁定 LINE」。</p>` : ''}
                <p class="text-ukn-800 font-semibold">${lineBindHint()}</p>
                <p>${chat_ready ? '把這組代碼傳給 LINE 官方帳號就完成：' : '打開 LINE 官方帳號選單的「設定常用功能」，在裡面輸入這組代碼：'}</p>
                <div class="text-3xl font-black tracking-widest text-center bg-slate-50 border border-slate-200 rounded py-4">${escapeHtml(code)}</div>
                ${oa_url ? `<a href="${escapeHtml(oa_url)}" target="_blank" rel="noopener" class="block text-center rounded bg-ukn-800 hover:bg-ukn-900 text-white font-semibold px-4 py-2.5">打開 LINE 官方帳號</a>` : ''}
                <p id="lineBindWait" class="text-xs text-ukn-700" aria-live="polite">⏳ 等待 LINE 那邊輸入代碼…綁好後這個視窗會自動顯示完成。</p>
                <p class="text-xs text-slate-500 break-all">代碼只能在 ${escapeHtml(site)} 這個網站用，${minutes} 分鐘內有效，過期請重新打開這個視窗取得新代碼。</p>
            </div>`);
        setTimeout(() => pollLineBind(round, issued_at), LINE_BIND_POLL_MS);
    } catch (e) {
        openModal('綁定 LINE', `<div class="text-sm text-red-600">取得代碼失敗：${escapeHtml(e.message)}</div>`);
    }
}

async function pollLineBind(round, issuedAt) {
    const stillOpen = () => round === lineBindPoll && lineBindModalOpen && !document.getElementById('uiModal').classList.contains('hidden');
    if (!stillOpen()) return;
    let st = null;
    try { st = (await api('/api/line/bind/status')).data; } catch (e) { /* 網路斷一下就下一輪再問 */ }
    if (!stillOpen()) return;
    if (st && st.bound && st.bound_at && st.bound_at >= issuedAt) {
        lineBindPoll++;
        openModal('綁定 LINE', `
            <div class="space-y-3 text-sm text-center">
                <div class="text-4xl">✅</div>
                <p class="text-lg font-bold text-emerald-700">LINE 綁定完成！</p>
                <p class="text-slate-600">${lineBindHint().replace('綁定後，', '')}</p>
                <p class="text-xs text-slate-500">視窗 3 秒後自動關閉</p>
            </div>`);
        toast('LINE 綁定完成', 'success');
        setTimeout(() => { if (lineBindModalOpen) closeModal(); }, 3000);
        return;
    }
    if (st && !st.code_valid) {
        const wait = document.getElementById('lineBindWait');
        if (wait) wait.innerHTML = `<span class="text-red-600">代碼已過期。</span><button type="button" onclick="openLineBindModal()" class="ml-1 font-bold text-ukn-700 underline">重新取得代碼</button>`;
        return;
    }
    setTimeout(() => pollLineBind(round, issuedAt), LINE_BIND_POLL_MS);
}

const MAX_PINNED = 12;  // 伺服器 (campus/services.py set_pinned) 與 LINE 常用功能選單的上限
async function togglePin(key, event) {
    event?.stopPropagation();
    if (!pinnedKeys.includes(key) && pinnedKeys.length >= MAX_PINNED) {
        toast(`常用功能最多 ${MAX_PINNED} 個，請先取消一個再加`, 'error');
        return;
    }
    pinnedKeys = pinnedKeys.includes(key) ? pinnedKeys.filter(k => k !== key) : [...pinnedKeys, key];
    renderServices();
    if (isLoggedIn()) {
        try { await api('/api/campus/prefs', { method: 'PUT', json: { pinned: pinnedKeys } }); }
        catch (e) { toast('置頂設定儲存失敗：' + e.message, 'error'); }
    } else {
        try { localStorage.setItem(PIN_STORAGE, JSON.stringify(pinnedKeys)); } catch (e) { /* 無痕模式 */ }
    }
}

function serviceTile(f) {
    const on = pinnedKeys.includes(f.key);
    return `
        <div class="relative">
            <button type="button" class="service-tile w-full h-full" onclick="switchTab('${f.tab}')" title="${escapeHtml(f.desc)}">
                <span class="text-2xl">${f.icon}</span>
                <span class="leading-tight">${escapeHtml(f.name)}</span>
            </button>
            <button type="button" class="service-pin ${on ? 'on' : ''}" onclick="togglePin('${f.key}', event)"
                aria-pressed="${on}" aria-label="${on ? '取消置頂' : '置頂'}：${escapeHtml(f.name)}">${on ? '★' : '☆'}</button>
        </div>`;
}

// 首頁「常用服務／我的置頂」區塊已拿掉 (12/14)：置頂清單改由上方「常用功能」選單與「全部功能」頁的 ☆ 呈現。
// 保留這個函式名稱給其他地方呼叫 (置頂變動、登入切換)，只負責重畫還存在的畫面
function renderServices() {
    renderAllServices();
    renderFavorites();
}

// ---------- 首頁：最新公告 / 班級通知 ----------

let homeAnnouncements = [];
let homeNotices = [];
let newsTab = 'ann';
let homeNewsError = false;

async function loadHomeNews() {
    try { homeAnnouncements = (await api('/api/campus/announcements')).data; homeNewsError = false; } catch (e) { homeAnnouncements = []; homeNewsError = true; }
    renderHomeNews();
}

function switchNewsTab(tab) {
    newsTab = tab;
    document.getElementById('newsTabAnn').classList.toggle('active', tab === 'ann');
    document.getElementById('newsTabNotice').classList.toggle('active', tab === 'notice');
    renderHomeNews();
}

function newsDateBlock(iso) {
    const d = String(iso || '');
    return `<div class="shrink-0 w-14 text-center border-r border-slate-200 pr-3">
        <div class="text-lg font-bold text-ukn-800 leading-none">${d.slice(8, 10)}</div>
        <div class="text-[10px] text-slate-500 mt-1">${d.slice(0, 7).replace('-', '.')}</div></div>`;
}

// 12/27 首頁清單只先顯示前幾項，下面一顆「看全部…」展開 (內容沒有拿掉，只是先收起來)；再按一次收起
function limitList(list, n, moreLabel) {
    if (!list) return;
    list.querySelector(':scope > li[data-more-toggle]')?.remove();
    const rows = [...list.children].filter(li => li.tagName === 'LI');
    if (rows.length <= n) return;
    const open = list.dataset.expanded === '1';
    // 用 inline style 藏 (手機版 home-portal.css 的 #homeNewsList>li{display:grid} 會蓋過 hidden class)
    rows.forEach((li, i) => { li.style.display = !open && i >= n ? 'none' : ''; });
    const li = document.createElement('li');
    li.dataset.moreToggle = '1';
    li.className = 'list-none';
    li.innerHTML = `<button type="button" class="w-full text-center text-xs font-semibold text-ukn-700 hover:underline py-2" aria-expanded="${open}">${open ? '收起 ▴' : `${moreLabel}（共 ${rows.length} 則）▾`}</button>`;
    li.firstElementChild.addEventListener('click', () => {
        list.dataset.expanded = open ? '' : '1';
        limitList(list, n, moreLabel);
    });
    list.appendChild(li);
}

function renderHomeNews() {
    const list = document.getElementById('homeNewsList');
    if (typeof renderPortalNewsFilters === 'function') renderPortalNewsFilters();
    ['Ann', 'Notice'].forEach((name, i) => document.getElementById('newsTab' + name).setAttribute('aria-selected', String(newsTab === (i ? 'notice' : 'ann'))));
    if (newsTab === 'notice') {
        if (currentUser.role !== '學生') {
            list.innerHTML = `<li class="px-6 py-6 text-sm text-slate-500">${isStaff() ? '老師可到「班級通知」發送與查看已讀情形。' : '登入學生帳號後，這裡會顯示老師發給你的通知。'}
                <button type="button" onclick="switchTab('tab-notices')" class="text-ukn-700 font-semibold hover:underline ml-1">前往班級通知 ➔</button></li>`;
            return;
        }
        list.innerHTML = homeNotices.length ? homeNotices.slice(0, 6).map(n => `
            <li><button type="button" onclick="switchTab('tab-notices')" class="w-full text-left flex gap-4 px-5 sm:px-6 py-3.5 hover:bg-slate-50">
                ${newsDateBlock(n.created_at)}
                <div class="min-w-0">
                    <div class="text-sm ${n.is_read ? 'text-slate-600' : 'font-bold text-slate-900'}">${n.is_read ? '' : '<span class="inline-block w-2 h-2 rounded-full bg-accent-500 mr-1.5"></span>'}${n.priority !== '一般' ? `<span class="text-[10px] font-bold text-rose-700 border border-rose-300 rounded px-1 mr-1">${escapeHtml(n.priority)}</span>` : ''}${escapeHtml(n.title)}</div>
                    <div class="text-[11px] text-slate-500 mt-0.5">${escapeHtml(n.class_name)} · ${escapeHtml(n.sender)}</div>
                </div></button></li>`).join('')
            : '<li class="px-6 py-6 text-sm text-slate-500">目前沒有班級通知。</li>';
        return;
    }
    const visibleAnnouncements = typeof filterPortalNews === 'function' ? filterPortalNews(homeAnnouncements) : homeAnnouncements;
    list.innerHTML = visibleAnnouncements.length ? visibleAnnouncements.map(a => `
        <li class="flex gap-4 px-5 sm:px-6 py-3.5">
            ${newsDateBlock(a.publish_date)}
            <details class="min-w-0 flex-1 group">
                <summary class="cursor-pointer list-none">
                    <span class="text-sm font-semibold text-slate-900 group-open:text-ukn-800 hover:text-ukn-700">${escapeHtml(a.title)}</span>
                    <span class="block text-[11px] text-slate-500 mt-0.5">${typeof portalNewsCategory === 'function' ? escapeHtml(portalNewsCategory(a)) + ' · ' : ''}${escapeHtml(a.office)}${a.target_class ? ` · ${escapeHtml(a.target_class)}` : ''}</span>
                </summary>
                <p class="text-xs text-slate-700 mt-2 leading-relaxed">${escapeHtml(a.content || '')}</p>
            </details>
            <div class="shrink-0 self-center">
                ${a.in_my_calendar
                    ? '<span class="text-[11px] text-emerald-700 font-semibold">✓ 已在月曆</span>'
                    : `<button type="button" onclick="addAnnouncementToCalendar(${Number(a.id)})" class="text-[11px] border border-ukn-200 text-ukn-800 hover:bg-ukn-50 rounded px-2 py-1 whitespace-nowrap">＋ 加入月曆</button>`}
            </div>
        </li>`).join('')
        : `<li class="px-6 py-6 text-sm text-slate-500">${homeNewsError ? '公告暫時無法載入，請稍後重試。<button type="button" onclick="loadHomeNews()" class="text-ukn-700 underline ml-2">重新載入</button>' : '此分類目前沒有公告，可切換「全部」查看。'}</li>`;
    limitList(list, 3, '看全部公告');
}

function addAnnouncementToCalendar(id) {
    const a = homeAnnouncements.find(x => x.id === id);
    if (!a) return;
    if (!isLoggedIn()) {
        openModal('加入月曆', loginPrompt('登入後就能把公告加到自己的月曆。'));
        return;
    }
    const date = a.suggested_date || new Date().toISOString().slice(0, 10);
    openModal('把公告加入我的月曆', `
        <form onsubmit="submitAnnouncementEvent(event, ${id})" class="space-y-3">
            <div><label class="block text-xs font-semibold text-slate-600 mb-1">行程名稱</label>
                <input name="title" required maxlength="80" value="${escapeHtml(a.title)}" class="w-full border border-slate-300 rounded px-3 py-2"></div>
            <div class="grid grid-cols-2 gap-2">
                <div><label class="block text-xs font-semibold text-slate-600 mb-1">日期</label>
                    <input type="date" name="start_date" required value="${date}" class="w-full border border-slate-300 rounded px-3 py-2"></div>
                <div><label class="block text-xs font-semibold text-slate-600 mb-1">結束日期 (選填)</label>
                    <input type="date" name="end_date" class="w-full border border-slate-300 rounded px-3 py-2"></div>
            </div>
            ${a.suggested_date ? `<p class="text-[11px] text-slate-500">已從公告標題抓到日期 ${mmdd(a.suggested_date)}，可自行修改。</p>` : ''}
            <button class="w-full bg-ukn-800 hover:bg-ukn-900 text-white font-bold rounded py-2">加入月曆</button>
        </form>`);
}

async function submitAnnouncementEvent(event, id) {
    event.preventDefault();
    const f = new FormData(event.target);
    const a = homeAnnouncements.find(x => x.id === id);
    try {
        await api('/api/campus/my-events', { json: {
            title: f.get('title'), start_date: f.get('start_date'), end_date: f.get('end_date') || f.get('start_date'),
            note: a?.content || '', source: `announcement-${id}` } });
        closeModal();
        toast('已加入你的月曆');
        if (a) a.in_my_calendar = true;
        renderHomeNews();
        if (typeof refreshCalendar === 'function') refreshCalendar();
    } catch (e) { toast(e.message, 'error'); }
}

// ---------- 首頁：天氣與近期行事曆 ----------

// 12/27：訪客首頁的天氣、近期行事曆預設收起 (點標題展開)，首頁不會太長；登入後維持打開
function applyHomeFolds() {
    document.querySelectorAll('#tab-home details.home-fold').forEach(d => { d.open = isLoggedIn(); });
}

let weatherCache = null;
async function loadWeatherSummary() {
    const card = document.getElementById('homeWeatherCard');
    try {
        weatherCache = (await api('/api/campus/weather')).data;
        const c = weatherCache.current, today = weatherCache.daily[0];
        card.innerHTML = `
            <div class="flex items-center justify-between text-xs opacity-80"><span>康寧大學 · 目前天氣</span><span>${escapeHtml(weatherCache.updated_at.slice(11))} 更新</span></div>
            <div class="flex items-center gap-4">
                <span class="text-5xl">${c.icon}</span>
                <div><div class="text-4xl font-bold leading-none">${Math.round(c.temp)}°</div><div class="text-sm mt-1">${escapeHtml(c.text)} · 體感 ${Math.round(c.feels_like)}°</div></div>
            </div>
            <div class="text-xs opacity-90">今天 ${Math.round(today.min)}–${Math.round(today.max)}°C · 降雨機率 ${today.rain_prob ?? '-'}%</div>
            <div class="text-xs bg-white/15 rounded px-2 py-1.5">💡 ${escapeHtml(weatherCache.advice)}</div>
            <button type="button" onclick="switchTab('tab-traffic')" class="text-xs underline opacity-90">看預報與交通 ➔</button>`;
        const top = document.getElementById('topbarWeather');
        if (top) top.innerHTML = `${c.icon} ${Math.round(c.temp)}°C ${escapeHtml(c.text)}`;
    } catch (e) {
        card.innerHTML = `<div class="text-xs opacity-80">康寧大學 · 目前天氣</div><div class="text-sm">天氣資料暫時無法取得</div>`;
    }
}

async function loadHomeUpcoming() {
    const list = document.getElementById('homeUpcomingList');
    const now = new Date();
    try {
        const results = await Promise.all([0, 1].map(k => {
            const d = new Date(now.getFullYear(), now.getMonth() + k, 1);
            return api(`/api/campus/calendar/month?year=${d.getFullYear()}&month=${d.getMonth() + 1}`);
        }));
        const today = results[0].today;
        const seen = new Set();
        const events = results.flatMap(r => r.events).filter(e => !seen.has(e.key) && seen.add(e.key) && e.end_date >= today)
            .sort((a, b) => a.start_date.localeCompare(b.start_date)).slice(0, 6);
        const holidays = Object.entries({ ...results[0].holidays, ...results[1].holidays })
            .filter(([d, h]) => d >= today && h.is_holiday).sort().slice(0, 1);
        list.innerHTML = events.map(e => `
            <li class="flex items-start gap-2.5">
                <span class="shrink-0 text-[11px] font-bold text-ukn-800 bg-ukn-50 border border-ukn-100 rounded px-1.5 py-0.5 mt-0.5">${mmdd(e.start_date)}${e.end_date !== e.start_date ? `–${mmdd(e.end_date)}` : ''}</span>
                <span class="text-slate-700 leading-snug">${escapeHtml(e.title)}${e.start_date <= today ? '<span class="text-[10px] text-accent-500 font-bold ml-1">進行中</span>' : ''}</span>
            </li>`).join('') + holidays.map(([d, h]) => `
            <li class="flex items-start gap-2.5"><span class="shrink-0 text-[11px] font-bold text-rose-700 bg-rose-50 border border-rose-200 rounded px-1.5 py-0.5 mt-0.5">${mmdd(d)}</span>
                <span class="text-rose-700">放假：${escapeHtml(h.name)}</span></li>`).join('') || '<li class="text-slate-400 text-xs">近期沒有行事曆事項。</li>';
    } catch (e) {
        list.innerHTML = '<li class="text-slate-400 text-xs">行事曆讀取失敗，請稍後再試。</li>';
    }
}

// ---------- 班級通知：鈴鐺、輪詢、手機 / 桌面通知 ----------

const NOTIFY_POLL_MS = 90 * 1000;
async function pollNotices(showSystemNotification = true) {
    if (!['學生', '家長'].includes(currentUser.role)) return;
    try {
        const data = await api('/api/campus/notices/inbox');
        const prevIds = new Set(homeNotices.map(n => n.id));
        const fresh = homeNotices.length ? data.data.filter(n => !prevIds.has(n.id) && !n.is_read) : [];
        homeNotices = data.data;
        const count = data.unread_count;
        ['notifyBellCount', 'newsNoticeCount'].forEach(id => {
            const el = document.getElementById(id);
            if (!el) return;
            el.textContent = count;
            el.classList.toggle('hidden', !count);
        });
        if (newsTab === 'notice') renderHomeNews();
        // 班級通知併入右上角的通知中心 (index.html 的 renderNotifications)
        if (typeof renderNotifications === 'function') renderNotifications();
        if (showSystemNotification && fresh.length) {
            toast(`📣 新的班級通知：${fresh[0].title}`);
            showSystemNotice(fresh[0]);
        }
    } catch (e) { /* 網路中斷時下次再試 */ }
}

async function showSystemNotice(n) {
    if (!('Notification' in window) || Notification.permission !== 'granted') return;
    const reg = await navigator.serviceWorker?.getRegistration();
    const opts = { body: `${n.class_name} · ${n.sender}\n${n.content.slice(0, 80)}`, icon: '/img/icon-192.png', tag: `notice-${n.id}`, data: { url: '/#notices' } };
    if (reg) reg.showNotification(n.title, opts); else new Notification(n.title, opts);
}

async function enablePushNotifications() {
    if (!('Notification' in window)) { toast('這個瀏覽器不支援通知，建議把網站加到手機主畫面後再試', 'error'); return; }
    const result = await Notification.requestPermission();
    if (result === 'granted') {
        toast('已開啟通知，老師發新通知時會提醒你');
        document.getElementById('enablePushBtn').classList.add('hidden');
    } else {
        toast('通知權限被拒絕，可以到瀏覽器設定重新開啟', 'error');
    }
}

// ---------- 首頁：證照可抵免學分提醒 ----------

async function loadHomeCertReminder() {
    if (currentUser.role !== '學生') return;
    try {
        const res = await api('/api/campus/certs/exemption-reminder');
        const items = res.data || [], ready = (res.ready || []).filter(r => !r.application);
        if (!items.length && !ready.length) return;
        // 已經考到、還沒申請的放最前面，按「申請抵免」直接開線上申辦 (導師 → 科主任 → 教務處)
        document.getElementById('homeCertReminderList').innerHTML = ready.map(r =>
            `<li class="flex flex-wrap items-center justify-between gap-2"><span>✅ 已有 <strong>${escapeHtml(r.cert_name)}</strong> → 可抵免「${escapeHtml(r.exempts_course)}」${r.credits} 學分</span>${r.apply_item_id != null ? `<button type="button" data-cert-exempt="${escapeHtml(JSON.stringify({ id: r.apply_item_id, prefill: r.prefill }))}" onclick="applyCertExemption(this)" class="text-xs font-bold rounded bg-emerald-700 hover:bg-emerald-800 text-white px-2.5 py-1">申請抵免</button>` : ''}</li>`).join('')
            + items.map(r =>
            `<li>・<strong>${escapeHtml(r.label)}</strong> → 可抵免「${escapeHtml(r.exempts_course)}」${r.credits} 學分</li>`).join('');
        document.getElementById('homeCertReminderCard').classList.remove('hidden');
    } catch (e) { /* 非必要功能，失敗就不顯示 */ }
}

// ---------- 老師 / 行政人員的待辦通知 (右上角鈴鐺) ----------

let staffAlerts = [];
const STAFF_ALERT_TONE = { '線上申辦': 'bg-indigo-100 text-indigo-800', '專題審查': 'bg-teal-100 text-teal-800',
    '實習志願': 'bg-cyan-100 text-cyan-800', '請假': 'bg-sky-100 text-sky-800', '證照': 'bg-emerald-100 text-emerald-800',
    '預警': 'bg-rose-100 text-rose-800', '暑修未通過': 'bg-slate-100 text-slate-700', '教室借用': 'bg-amber-100 text-amber-900', '宿舍': 'bg-violet-100 text-violet-800' };

async function pollStaffAlerts() {
    try {
        const data = await api('/api/staff/alerts');
        const prev = new Set(staffAlerts.map(a => a.key));
        const fresh = staffAlerts.length ? data.data.filter(a => !prev.has(a.key)) : [];
        staffAlerts = data.data;
        if (typeof renderNotifications === 'function') renderNotifications();
        if (fresh.length) toast(`🔔 ${fresh[0].title}`);
    } catch (e) { /* 網路中斷時下次再試 */ }
}

function goStaffAlert(goto) {
    closeModal();
    if (goto.startsWith('/')) location.href = goto; else switchTab(goto);
}

function openStaffAlerts() {
    pollStaffAlerts();
    openModal('待辦通知', staffAlerts.length ? `
        <ul class="space-y-2">${staffAlerts.map(a => `
            <li><button type="button" onclick="goStaffAlert('${escapeHtml(a.goto)}')" class="w-full text-left rounded border border-slate-200 hover:border-ukn-300 hover:bg-slate-50 px-3 py-2">
                <div class="flex items-center gap-2"><span class="shrink-0 text-[11px] font-bold px-1.5 py-0.5 rounded ${STAFF_ALERT_TONE[a.type] || 'bg-slate-100 text-slate-700'}">${escapeHtml(a.type)}</span>
                    <span class="text-sm font-semibold text-slate-900">${escapeHtml(a.title)}</span></div>
                <div class="text-[11px] text-slate-500 mt-0.5">${escapeHtml(a.detail || '')}${a.at ? ` · ${escapeHtml(a.at)}` : ''}</div>
            </button></li>`).join('')}</ul>
        <p class="text-[11px] text-slate-500 mt-3">處理完（審核、核准、約談後學生成績改善）之後，通知會自動消失。</p>`
        : '<div class="text-sm text-slate-500">目前沒有待處理的事項 🎉</div>');
}

// ---------- 啟動 ----------

function applyStaffView() {
    // onlyRoles：只有這些身分看得到 (例如「我的課表」只給老師)
    const visible = FEATURES.filter(f => !f.onlyRoles || f.onlyRoles.includes(currentUser.role));
    FEATURES.splice(0, FEATURES.length, ...visible);
    const nonEmpty = FEATURE_GROUPS.filter(g => FEATURES.some(f => f.group === g));
    FEATURE_GROUPS.splice(0, FEATURE_GROUPS.length, ...nonEmpty);
    if (!isStaff()) return;
    if (isDormStaff()) {
        const keep = FEATURES.filter(f => ['services', 'calendar', 'reports', 'map'].includes(f.key))
            .map(f => (f.staff ? { ...f, ...f.staff } : f));
        FEATURES.splice(0, FEATURES.length, ...keep);
        const groups = FEATURE_GROUPS.filter(g => FEATURES.some(f => f.group === g));
        FEATURE_GROUPS.splice(0, FEATURE_GROUPS.length, ...groups);
        document.getElementById('affairsSection')?.classList.add('hidden');
        document.querySelectorAll(".topbar-quick[onclick*='tab-traffic']").forEach(el => el.remove());
        HERO_SLIDES.splice(0, HERO_SLIDES.length, ...HERO_SLIDES.filter(s => featureByTab(s.tab)));
        return;
    }
    const keep = FEATURES.filter(f => (f.key !== 'services' || currentUser.role === '管理員' || currentUser.can_manage_dorm) && f.staff !== false && !(f.staff?.roles && !f.staff.roles.includes(currentUser.role)))
        .map(f => (f.staff ? { ...f, ...f.staff } : f))
        .map(f => (f.otherStaffName && currentUser.role !== '老師' ? { ...f, name: f.otherStaffName, desc: f.otherStaffDesc || '依學號查詢學生的學分與證照進度' } : f));
    FEATURES.splice(0, FEATURES.length, ...keep);
    // 行政人員沒有導師班：同一頁叫「班級總覽」，可切換班級
    const myClass = featureByKey('my-class');
    if (myClass && currentUser.role !== '老師') Object.assign(myClass, { name: '班級總覽', desc: '任選班級看出缺勤、學業預警、關懷紀錄' });
    renderClassSubnav();
    // 沒有功能的分組不顯示 (老師端「社群」只剩班級通知，已搬到「學習」)
    const groups = FEATURE_GROUPS.filter(g => FEATURES.some(f => f.group === g));
    FEATURE_GROUPS.splice(0, FEATURE_GROUPS.length, ...groups);
    // 上方工具列的「交通資訊」捷徑也收起來 (天氣與交通是學生用的功能)
    document.querySelectorAll(".topbar-quick[onclick*='tab-traffic']").forEach(el => el.remove());
    const slides = HERO_SLIDES.filter(s => featureByTab(s.tab));
    HERO_SLIDES.splice(0, HERO_SLIDES.length, ...slides);
}

function campusInit() {
    applyStaffView();
    if (typeof initHomePortal === 'function') initHomePortal();
    renderNav();
    renderHero();
    loadPinned();
    loadHomeNews();
    applyHomeFolds();
    loadWeatherSummary();
    loadHomeUpcoming();
    // 右上角只留一個鈴鐺：學生、家長用「通知中心」(作業、缺曠、公告、請假、獎學金、班級通知)；
    // 老師與行政人員用「待辦通知」(下方 isStaff 區塊)
    // 老師、行政人員也用同一個鈴鐺 (未讀數＋下拉清單)，待辦事項併進清單；手機版收進 ☰ 選單，頁首不放
    const bellWrap = document.getElementById('notificationDropdownContainer');
    bellWrap?.classList.toggle('hidden', !(['學生', '家長'].includes(currentUser.role) || isStaff()));
    bellWrap?.classList.toggle('max-sm:!hidden', isStaff());
    if (currentUser.role === '家長') pollNotices(false);
    if (currentUser.role === '學生') {
        pollNotices(false);
        setInterval(() => { if (document.visibilityState === 'visible') pollNotices(); }, NOTIFY_POLL_MS);
        if ('Notification' in window && Notification.permission === 'default') {
            document.getElementById('enablePushBtn').classList.remove('hidden');
        }
    }
    if (isStaff()) {
        pollStaffAlerts();
        setInterval(() => { if (document.visibilityState === 'visible') { pollStaffAlerts(); if (!document.getElementById('tab-home').classList.contains('hidden')) loadStaffHome(); } }, NOTIFY_POLL_MS);
    }
    if (isLoggedIn()) document.getElementById('calAddBtn').classList.remove('hidden');
    loadHomeCertReminder();
    renderVisitorWelcome();
    if (typeof campusFeaturesInit === 'function') campusFeaturesInit();
    switchTab(tabFromHash(), { updateHash: false, skipScroll: isScrollAnchorHash() });
    maybeScrollToHashTarget();
}

// ---------- 我的導師班：總覽、出缺勤、學業預警、關懷紀錄、學分與證照 共用上方分頁列 ----------
const CLASS_SUBTABS = [['tab-myclass', '總覽'], ['tab-classattend', '出缺勤'], ['tab-warning', '學業預警'],
    ['tab-counseling', '關懷紀錄'], ['tab-graduation', '學分與證照']];

function renderClassSubnav() {
    CLASS_SUBTABS.forEach(([tab]) => {
        const host = document.getElementById(tab);
        if (!host || host.querySelector('.class-subnav')) return;
        const nav = document.createElement('nav');
        nav.className = 'class-subnav flex flex-wrap gap-1 border-b border-slate-200';
        nav.setAttribute('aria-label', '我的導師班');
        nav.innerHTML = CLASS_SUBTABS.map(([t, label]) => `<button type="button" onclick="switchTab('${t}')"
            class="px-4 py-2 text-sm font-semibold border-b-2 -mb-px ${t === tab ? 'border-ukn-800 text-ukn-900' : 'border-transparent text-slate-500 hover:text-ukn-800'}">${label}</button>`).join('');
        host.prepend(nav);
    });
}

// ---------- 訪客(未來學生／未來家長)首頁歡迎內容 ----------

const VISITOR_WELCOME_CONTENT = {
    '未來學生': {
        subtitle: '幫你快速了解想念的科系、社團與證照機會',
        cards: [
            { title: '🏅 社團與證照', text: '入學後可以透過系統登錄考到的證照、參加比賽；校內也有多個社團與實習機會。' },
            { title: '🎓 入學方式', text: '甄選入學、申請入學等管道與名額，請以官網「招生專區」最新公告為準。' },
        ],
    },
    '未來家長': {
        subtitle: '幫你快速了解學費、宿舍與聯絡窗口',
        cards: [
            { title: '💰 學雜費與獎助學金', text: '學校提供校內獎學金、清寒助學金，以及市府/勞動部等政府補助管道；實際金額與資格請以正式公告為準。' },
            { title: '🏠 宿舍與校園安全', text: '在學學生可申請住宿，床位依通勤距離與身分排序；校內設有門禁與生活輔導組可協助處理生活問題。' },
            { title: '☎️ 聯絡窗口', text: '對入學、獎助學金或宿舍有疑問，都可以直接致電學校詢問相關承辦單位。' },
        ],
    },
    '一般訪客': {
        subtitle: '瀏覽科系介紹、常見問題，報名活動或預約參觀再留聯絡資料就好',
        cards: [
            { title: '🏫 認識康寧大學', text: '點下面「看看本校有哪些科系」瀏覽各科系簡介；想參加體驗營等校園活動可到「活動報名」分頁直接報名。' },
            { title: '📅 預約校園參觀', text: '想實際走訪校園，可以在下面填單預約，不用先註冊帳號。' },
        ],
    },
};

function deptCardHtml(d) {
    return `
        <div class="rounded border border-slate-200 p-3 space-y-1.5">
            <div class="font-bold text-slate-900">${escapeHtml(d.dept_name)}</div>
            ${d.intro ? `<div class="text-xs text-slate-600 leading-5">${escapeHtml(d.intro)}</div>` : ''}
            ${d.highlights && d.highlights.length ? `<div class="text-[11px] text-slate-500">核心課程：${d.highlights.map(escapeHtml).join('、')}</div>` : ''}
            ${d.careers && d.careers.length ? `<div class="text-[11px] text-ukn-700">可能出路：${d.careers.map(escapeHtml).join('、')}</div>` : ''}
        </div>`;
}

async function renderVisitorWelcome() {
    const section = document.getElementById('visitorWelcome');
    if (!section) return;
    // 公開資訊 (科系介紹/常見問題/預約參觀) 不需要登入就看得到：連完全沒走過訪客登記的匿名訪客 (role 一樣是 '訪客') 也顯示，
    // 只是還沒登記的人沒有 visitor_type，就用「一般訪客」這組通用文案，不用等填完表單才看得到
    if (currentUser.role !== '訪客') { section.classList.add('hidden'); return; }
    const content = VISITOR_WELCOME_CONTENT[currentUser.visitor_type] || VISITOR_WELCOME_CONTENT['一般訪客'];
    const name = currentUser.visitor_type ? (currentUser.visitor_name || currentUser.full_name || '') : '';
    document.getElementById('visitorWelcomeTitle').textContent = name
        ? `歡迎，${name}！${content.subtitle}` : `歡迎蒞臨康寧大學！${content.subtitle}`;
    document.getElementById('visitorWelcomeDept').textContent = currentUser.dept_name
        ? `您登記時填寫感興趣的科系：${currentUser.dept_name}` : '';

    let depts = [], faqs = [];
    try { depts = (await (await fetch('/api/departments')).json()).data || []; } catch (e) { /* 離線時略過科系介紹 */ }
    try { faqs = (await (await fetch('/api/faq')).json()).data || []; } catch (e) { /* 離線時略過常見問題 */ }
    const faqBox = document.getElementById('visitorFaqList');
    if (faqs.length) {
        const faqCats = [...new Set(faqs.map(f => f.category))];
        faqBox.innerHTML = faqCats.map(cat => `
            <div class="space-y-1.5">
                <div class="text-xs font-bold text-slate-500">${escapeHtml(cat)}</div>
                ${faqs.filter(f => f.category === cat).map(f => `
                    <details class="rounded border border-slate-100 bg-slate-50 px-3 py-2">
                        <summary class="cursor-pointer font-semibold text-slate-800 text-sm">${escapeHtml(f.q)}</summary>
                        <div class="text-xs text-slate-600 leading-5 mt-1.5">${escapeHtml(f.a)}</div>
                    </details>`).join('')}
            </div>`).join('');
    } else {
        faqBox.innerHTML = '<div class="text-xs text-slate-400">常見問題載入失敗，請稍後再試。</div>';
    }
    const myDept = depts.find(d => d.dept_name === currentUser.dept_name);
    const cards = (myDept ? [deptCardHtmlAsCard(myDept)] : []).concat(content.cards.map(c => `
        <div class="rounded border border-slate-200 p-3 space-y-1">
            <div class="font-bold text-slate-900">${escapeHtml(c.title)}</div>
            <div class="text-xs text-slate-600 leading-5">${escapeHtml(c.text)}</div>
        </div>`));
    document.getElementById('visitorWelcomeCards').innerHTML = cards.join('');

    const browser = document.getElementById('visitorDeptBrowser');
    if (depts.length) {
        const colleges = [...new Set(depts.map(d => d.college_name))];
        browser.innerHTML = colleges.map(c => `
            <div>
                <div class="text-xs font-bold text-slate-500 mb-1.5">${escapeHtml(c)}</div>
                <div class="grid grid-cols-1 sm:grid-cols-2 gap-2">${depts.filter(d => d.college_name === c).map(deptCardHtml).join('')}</div>
            </div>`).join('');
    } else {
        browser.innerHTML = '<div class="text-xs text-slate-400">科系資料載入失敗，請稍後再試。</div>';
    }

    document.getElementById('visitorWelcomeContact').textContent =
        '康寧大學總機 (02)2632-1181（可請總機轉接招生相關單位）｜114 臺北市內湖區康寧路三段75巷137號';
    const dateInput = document.getElementById('visitDateInput');
    if (dateInput) {
        const today = new Date();
        const max = new Date(today.getTime() + 60 * 86400000);
        dateInput.min = today.toISOString().slice(0, 10);
        dateInput.max = max.toISOString().slice(0, 10);
    }
    section.classList.remove('hidden');
    loadVisitorVisits();
}

async function loadVisitSlotOptions() {
    const dateInput = document.getElementById('visitDateInput');
    const select = document.getElementById('visitSlotSelect');
    const note = document.getElementById('visitDateNote');
    if (!dateInput || !select) return;
    const day = dateInput.value;
    if (!day) { select.innerHTML = '<option value="">請先選日期</option>'; return; }
    try {
        const r = await api(`/api/campus/visits/slots?date=${encodeURIComponent(day)}`);
        if (r.closed) {
            select.innerHTML = '<option value="">當天不開放</option>';
            select.disabled = true;
            if (note) note.textContent = '平日才開放校園參觀，請重新選擇日期';
            return;
        }
        select.disabled = false;
        if (note) note.textContent = '';
        select.innerHTML = '<option value="">請選擇</option>' + r.data.map(s =>
            `<option value="${escapeHtml(s.slot)}" ${s.full ? 'disabled' : ''}>${escapeHtml(s.slot)}（${s.full ? '已額滿' : `剩 ${s.capacity - s.booked} 組`}）</option>`
        ).join('');
    } catch (e) {
        select.innerHTML = '<option value="">請選擇</option><option>上午 09:30-11:00</option><option>下午 14:00-15:30</option>';
    }
}

async function loadVisitorVisits() {
    const box = document.getElementById('visitorVisitList');
    if (!box) return;
    if (!isLoggedIn()) { box.innerHTML = ''; return; }  // 12/27「我的預約」要登入才有，未登入不打 API (不然每次都 401)
    try {
        const mine = (await api('/api/campus/visits')).data;
        box.innerHTML = mine.length ? `<div class="text-xs font-bold text-slate-500">我的預約</div>` +
            mine.map(v => `
                <div class="flex items-center justify-between flex-wrap gap-x-3 gap-y-1 text-xs border border-slate-200 rounded px-3 py-2">
                    <span>${escapeHtml(v.date)} ${escapeHtml(v.slot)}（${v.party_size} 人）</span>
                    <span class="flex items-center gap-2 shrink-0">
                        <span class="px-1.5 py-0.5 rounded ${v.status === '已取消' ? 'bg-slate-100 text-slate-500' : v.status === '已確認' ? 'bg-emerald-50 text-emerald-700' : 'bg-amber-50 text-amber-800'}">${escapeHtml(v.status)}</span>
                        ${v.status === '待確認' ? `<button type="button" onclick="cancelVisitBooking(${v.id})" class="text-rose-600 hover:underline">取消</button>` : ''}
                    </span>
                </div>`).join('') : '';
    } catch (e) { /* 非必要功能，失敗就不顯示 */ }
}

async function submitVisitBooking(event) {
    event.preventDefault();
    try {
        const r = await api('/api/campus/visits', { json: Object.fromEntries(new FormData(event.target)) });
        toast(r.message);
        event.target.reset();
        loadVisitorVisits();
    } catch (e) { toast(e.message, 'error'); }
}

async function cancelVisitBooking(id) {
    try { await api(`/api/campus/visits/${id}`, { json: { action: 'cancel' } }); loadVisitorVisits(); }
    catch (e) { toast(e.message, 'error'); }
}

function deptCardHtmlAsCard(d) {
    return `
        <div class="rounded border border-ukn-200 bg-ukn-50/50 p-3 space-y-1">
            <div class="font-bold text-slate-900">📚 ${escapeHtml(d.dept_name)}</div>
            <div class="text-xs text-slate-600 leading-5">${escapeHtml(d.intro || '')}</div>
            ${d.highlights && d.highlights.length ? `<div class="text-[11px] text-slate-500">核心課程：${d.highlights.slice(0, 3).map(escapeHtml).join('、')}</div>` : ''}
        </div>`;
}
