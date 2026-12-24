/**
 * 學校信箱公告轉送 (Google Apps Script)
 * ------------------------------------------------------------
 * 每 10 分鐘搜尋學生信箱裡「學校公告系統」(bbs3@g.ukn.edu.tw) 寄來、還沒匯入的信 (往回找 30 天)，
 * 一封一封送到 Smart UKN 的 POST /api/campus/announcements/ingest，
 * 送成功 (或伺服器回「已經匯入過」) 就加上 Gmail 標籤「已匯入」，下次不會再送。
 * 只處理這個寄件者的信，其他信完全不讀。
 *
 * 安裝步驟
 * 1. 用要轉送的學校信箱帳號登入，打開 https://script.google.com → 新專案，
 *    把這個檔案全部貼到 Code.gs (取代原本內容)，存檔，專案名稱例如「Smart UKN 公告轉送」。
 * 2. 設定網址與密鑰：
 *    - INGEST_URL (下面的常數)：網站網址 + /api/campus/announcements/ingest
 *    - 密鑰放在「專案設定 → 指令碼屬性」，屬性名稱 INGEST_TOKEN，值跟網站 .env 的 ANNOUNCE_INGEST_TOKEN 一樣
 *      (在電腦上執行 tools/copy_ingest_token.bat 會把密鑰複製到剪貼簿，再貼進指令碼屬性)。
 *      不要寫進程式，也不要貼到聊天或 commit 進 GitHub；下面的 INGEST_TOKEN 常數保持空白。
 * 3. 上方函式選單選 testOnce → 執行，第一次會要求授權 Gmail 與外部連線，按允許。
 *    看「執行記錄」：會列出送了幾封、每封的結果。
 * 4. 選 installTrigger → 執行一次，建立「每 10 分鐘」自動執行的觸發條件
 *    (左側「觸發條件」看得到；要停用就執行 removeTriggers 或在那裡刪掉)。
 * 5. Gmail 會出現標籤「已匯入」；要重送某封就把標籤拿掉，下次就會再送 (伺服器會依 newsid 去重，不會重複上架)。
 */

// ===== 設定常數 =====
var INGEST_URL = 'https://collected-bottle-citric.ngrok-free.dev/api/campus/announcements/ingest';
var INGEST_TOKEN = '';                 // 保持空白：密鑰放在專案設定 → 指令碼屬性 INGEST_TOKEN，不要寫進程式
var SENDER = 'bbs3@g.ukn.edu.tw';
var DONE_LABEL = '已匯入';
var SEARCH_DAYS = 30;                  // 往回找 30 天 (跟 111534130 學校信箱實際裝的一致)；太舊的不送
var MAX_PER_RUN = 30;                  // 每次最多送幾封 (Apps Script 單次執行有時間上限)

function token_() {
  return INGEST_TOKEN || PropertiesService.getScriptProperties().getProperty('INGEST_TOKEN') || '';
}

function forwardAnnouncements() {
  var token = token_();
  if (!token) throw new Error('還沒設定 INGEST_TOKEN');
  var label = GmailApp.getUserLabelByName(DONE_LABEL) || GmailApp.createLabel(DONE_LABEL);
  var query = 'from:' + SENDER + ' -label:' + DONE_LABEL + ' newer_than:' + SEARCH_DAYS + 'd';
  var threads = GmailApp.search(query, 0, MAX_PER_RUN);
  var sent = 0, skipped = 0, failed = 0;
  threads.forEach(function (thread) {
    var allOk = true;
    thread.getMessages().forEach(function (msg) {
      var from = String(msg.getFrom() || '').toLowerCase();
      if (from.indexOf(SENDER) === -1) { skipped++; return; }   // 對話串裡別人的回信不送
      var payload = {
        message_id: msg.getId(),
        from: from,
        subject: msg.getSubject(),
        date: Utilities.formatDate(msg.getDate(), 'Asia/Taipei', "yyyy-MM-dd'T'HH:mm:ss"),
        body: msg.getPlainBody()
      };
      var res = UrlFetchApp.fetch(INGEST_URL, {
        method: 'post',
        contentType: 'application/json',
        headers: { 'X-Ingest-Token': token, 'ngrok-skip-browser-warning': '1' },
        payload: JSON.stringify(payload),
        muteHttpExceptions: true
      });
      var code = res.getResponseCode();
      if (code === 200 || code === 201) { sent++; }
      else { failed++; allOk = false; console.warn('送出失敗 ' + code + '：' + msg.getSubject() + ' → ' + res.getContentText().slice(0, 200)); }
    });
    if (allOk) thread.addLabel(label);   // 整串都送成功才加標籤，失敗的下次再試
  });
  console.log('送出 ' + sent + ' 封，略過 ' + skipped + ' 封，失敗 ' + failed + ' 封');
}

function testOnce() { forwardAnnouncements(); }

function installTrigger() {
  removeTriggers();
  ScriptApp.newTrigger('forwardAnnouncements').timeBased().everyMinutes(10).create();
  console.log('已建立每 10 分鐘自動執行');
}

function removeTriggers() {
  ScriptApp.getProjectTriggers().forEach(function (t) {
    if (t.getHandlerFunction() === 'forwardAnnouncements') ScriptApp.deleteTrigger(t);
  });
}
