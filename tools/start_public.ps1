# 筆電當公開網站：開 MySQL (XAMPP) + 網站 (port 8080) + ngrok 固定網域，掛掉自動重開，定時檢查首頁和 LINE Webhook。
# 由 start_public.bat 呼叫 (開機登入時從「啟動」資料夾執行)。視窗標題會顯示目前狀態。
# 紀錄檔在 logs\ (*.log 不會上傳 GitHub)。
# 只想檢查一次、不開任何東西：powershell -ExecutionPolicy Bypass -File tools\start_public.ps1 -Once
param([switch]$Once)

$ErrorActionPreference = 'Continue'
$Root = Split-Path -Parent $PSScriptRoot
$Domain = 'https://cupped-friday-overdue.ngrok-free.dev'
$Port = 8080
$MySqlDir = 'C:\xampp\mysql'
$MySqlPort = 3306
$CheckEvery = 60          # 幾秒檢查一次
$LogDir = Join-Path $Root 'logs'
New-Item -ItemType Directory -Force -Path $LogDir | Out-Null
Set-Location $Root
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8

if ($Once) { $created = $true }
# 同時只能有一個看守程式 (重複點兩次不會開兩份)
if (-not $Once) {
$created = $false
$mutex = New-Object System.Threading.Mutex($true, 'Global\SmartUknStartPublic', [ref]$created)
if (-not $created) {
    Write-Host '已經有一個 start_public 在跑了，這個視窗 5 秒後關閉。' -ForegroundColor Yellow
    Start-Sleep 5
    exit
}
}

function Say($text, $color = 'Gray') {
    $line = '{0}  {1}' -f (Get-Date -Format 'MM/dd HH:mm:ss'), $text
    Write-Host $line -ForegroundColor $color
    Add-Content -Path (Join-Path $LogDir 'start_public.log') -Value $line -Encoding UTF8
}

function Find-Ngrok {
    $cmd = Get-Command ngrok -ErrorAction SilentlyContinue
    if ($cmd) { return $cmd.Source }
    $found = Get-ChildItem "$env:LOCALAPPDATA\Microsoft\WinGet\Packages" -Filter ngrok.exe -Recurse -ErrorAction SilentlyContinue | Select-Object -First 1
    if ($found) { return $found.FullName }
    return $null
}

function Site-Listening {
    return [bool](Get-NetTCPConnection -LocalPort $Port -State Listen -ErrorAction SilentlyContinue)
}

function MySql-Listening {
    return [bool](Get-NetTCPConnection -LocalPort $MySqlPort -State Listen -ErrorAction SilentlyContinue)
}

# 跟 XAMPP 面板按 Start 用同一個程式和設定檔；已經開著就不會再開，面板也照樣看得到、可以停
function Start-MySql {
    $exe = Join-Path $MySqlDir 'bin\mysqld.exe'
    if (-not (Test-Path $exe)) { Say "找不到 $exe，略過 MySQL (網站會改用示範資料)" 'Yellow'; return }
    Say "啟動 MySQL (port $MySqlPort)…" 'Cyan'
    Start-Process -FilePath $exe -ArgumentList "--defaults-file=`"$(Join-Path $MySqlDir 'bin\my.ini')`"", '--standalone' `
        -WorkingDirectory (Split-Path -Parent $MySqlDir) -WindowStyle Hidden
    for ($i = 0; $i -lt 30 -and -not (MySql-Listening); $i++) { Start-Sleep 1 }
}

function Start-Site {
    Say "啟動網站 (port $Port)…" 'Cyan'
    $env:PORT = "$Port"
    $env:PYTHONIOENCODING = 'utf-8'
    Start-Process -FilePath 'python' -ArgumentList 'app.py' -WorkingDirectory $Root -WindowStyle Hidden `
        -RedirectStandardOutput (Join-Path $LogDir 'site.out.log') -RedirectStandardError (Join-Path $LogDir 'site.err.log')
}

function Tunnel-Url {
    try { return ((Invoke-RestMethod 'http://127.0.0.1:4040/api/tunnels' -TimeoutSec 5).tunnels | ForEach-Object { $_.public_url }) }
    catch { return @() }
}

function Start-Ngrok($exe) {
    Say '啟動 ngrok…' 'Cyan'
    Start-Process -FilePath $exe -ArgumentList @('http', "$Port", '--url', $Domain, '--log', (Join-Path $LogDir 'ngrok.log')) `
        -WorkingDirectory $Root -WindowStyle Hidden
}

function Http-Status($url, $method = 'GET') {
    try {
        $r = Invoke-WebRequest -Uri $url -Method $method -Body $(if ($method -eq 'POST') { '{}' } else { $null }) `
            -Headers @{ 'ngrok-skip-browser-warning' = '1' } -UseBasicParsing -TimeoutSec 20 -MaximumRedirection 0
        return [int]$r.StatusCode
    } catch {
        if ($_.Exception.Response) { return [int]$_.Exception.Response.StatusCode }
        return 0
    }
}

function Last-Error($file) {
    $path = Join-Path $LogDir $file
    if (-not (Test-Path $path)) { return '' }
    $hit = Get-Content $path -Tail 200 -Encoding UTF8 | Where-Object { $_ -match 'ERR_NGROK_\d+|Traceback|Error|錯誤' } | Select-Object -Last 1
    return $(if ($hit) { $hit.Trim() } else { '' })
}

# 回傳空字串 = 一切正常；否則是原因
function Check-All {
    if ((Http-Status "http://127.0.0.1:$Port/healthz") -ne 200) {
        $why = Last-Error 'site.err.log'
        return "本機網站沒回應 (http://127.0.0.1:$Port/healthz)" + $(if ($why) { "；網站紀錄最後的錯誤：$why" } else { '' })
    }
    $urls = @(Tunnel-Url)
    if (-not ($urls -contains $Domain)) {
        $why = Last-Error 'ngrok.log'
        if ($why -match 'ERR_NGROK_320') { $why = 'ERR_NGROK_320：這台電腦的 ngrok authtoken 不是 111534130 帳號的' }
        return 'ngrok 通道沒開在固定網域' + $(if ($why) { "；$why" } else { '' })
    }
    # 12/27 省 ngrok 流量 (免費帳號每月 1 GB)：首頁、Webhook 改打本機，不經過公開網址
    # (以前每 60 秒從公開網址抓一次首頁＋Webhook，一天 2880 次，大部分流量都是這裡用掉的)；ngrok 通道狀態上面已經從本機 4040 看過
    $homeStatus = Http-Status "http://127.0.0.1:$Port/"
    if ($homeStatus -ne 200) { return "本機首頁回 $homeStatus (應為 200)" }
    $hook = Http-Status "http://127.0.0.1:$Port/api/line/webhook" 'POST'
    if ($hook -eq 503) { return 'LINE Webhook 回 503：.env 的 LINE_CHANNEL_SECRET 或 LINE_CHANNEL_ACCESS_TOKEN 沒填，填好後網站要重開' }
    if ($hook -ne 401) { return "LINE Webhook 回 $hook (應為 401)" }
    if (-not (MySql-Listening)) { return "MySQL 沒開 (port $MySqlPort)，網站現在顯示的是示範資料；請開 XAMPP 看 MySQL 的錯誤訊息" }
    return ''
}

$ngrok = Find-Ngrok
if (-not $ngrok) { Say '找不到 ngrok.exe，請先安裝 ngrok (winget install ngrok.ngrok)' 'Red' }
if (-not (Get-Command python -ErrorAction SilentlyContinue)) { Say '找不到 python，請確認已安裝並加入 PATH' 'Red' }
if (-not $Once) { Say "開始看守：網站 port $Port + ngrok $Domain，每 $CheckEvery 秒檢查一次" 'Green' }

if ($Once) {
    $problem = Check-All
    if ($problem) { Write-Host "✗ $problem" -ForegroundColor Red; exit 1 }
    Write-Host "✓ 正常：ngrok $Domain 通道開著，本機首頁 200、LINE Webhook 401" -ForegroundColor Green
    exit 0
}

$last = $null
$mySqlTries = 0
while ($true) {
    # MySQL 要比網站先開，網站啟動時才會讀到資料庫並套用更新；連開 3 次都失敗就不再試，只回報
    if (MySql-Listening) { $mySqlTries = 0 }
    elseif ($mySqlTries -lt 3) { $mySqlTries++; Start-MySql }
    if (-not (Site-Listening)) {
        Start-Site
        for ($i = 0; $i -lt 30 -and -not (Site-Listening); $i++) { Start-Sleep 2 }
    }
    if ($ngrok -and -not (Get-Process ngrok -ErrorAction SilentlyContinue)) {
        Start-Ngrok $ngrok
        Start-Sleep 8
    }
    $problem = Check-All
    $now = Get-Date -Format 'HH:mm'
    if ($problem) {
        $Host.UI.RawUI.WindowTitle = "智慧校園公開網站：有問題 $now"
        if ($problem -ne $last) { Say "✗ $problem" 'Red' }
    } else {
        $Host.UI.RawUI.WindowTitle = "智慧校園公開網站：正常 $now"
        if ($last -ne '') { Say "✓ 正常：ngrok $Domain 通道開著，本機首頁 200、LINE Webhook 401" 'Green' }
    }
    $last = $problem
    Set-Content -Path (Join-Path $LogDir 'public_status.log') -Encoding UTF8 -Value ("{0} {1}" -f (Get-Date -Format 'yyyy/MM/dd HH:mm:ss'), $(if ($problem) { "有問題：$problem" } else { '正常' }))
    Start-Sleep $CheckEvery
}
