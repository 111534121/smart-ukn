"""產生 static/css/theme-dark.css：黑暗模式 (html[data-theme="dark"]) 把常用的 Tailwind 顏色 class 換成深色版

網站畫面大多由 JS 動態產生，逐一加 dark: class 改不完，所以集中在這裡覆寫：
  白底 / 淺灰底 → 深灰藍；深色字 → 淺色字；淺色標籤 (amber-50 等) → 半透明深色；深色字標籤 → 淺色字
用法：python tools/build_dark_theme.py (改了下面的對照表再跑一次)
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "static" / "css" / "theme-dark.css"
D = 'html[data-theme="dark"]'

# 中性色 (slate / white / black)
NEUTRAL = {
    "bg": {
        "white": "#1b2536", "slate-50": "#18212f", "slate-100": "#243041", "slate-200": "#2e3b4f",
        "slate-300": "#3b4a60", "black": "#000",
    },
    "text": {
        "slate-950": "#f1f5f9", "slate-900": "#e8edf4", "slate-800": "#dde4ee", "slate-700": "#cdd6e2",
        "slate-600": "#b4c0cf", "slate-500": "#9aa7b8", "slate-400": "#7f8da0", "slate-300": "#7a889b",
        "black": "#f1f5f9",
    },
    "border": {
        "slate-100": "#2a3647", "slate-200": "#334155", "slate-300": "#405069", "slate-400": "#55657c",
        "white": "#334155",
    },
}

# 主色 ukn (深藍)：淺底變深藍底、深藍字變淺藍字；實心按鈕 (bg-ukn-700/800) 稍微調亮
UKN = {
    "bg": {"ukn-50": "#142340", "ukn-100": "#1a2d50", "ukn-200": "#22396a", "ukn-600": "#2f64ad",
           "ukn-700": "#285aa6", "ukn-800": "#1f4f99", "ukn-900": "#1a447f", "ukn-950": "#14345f"},
    "text": {"ukn-500": "#7ea3d6", "ukn-600": "#8fb0dc", "ukn-700": "#9dbce4", "ukn-800": "#b1cbeb",
             "ukn-900": "#c6d8f0", "ukn-950": "#d8e5f6"},
    "border": {"ukn-100": "#22396a", "ukn-200": "#2a4676", "ukn-300": "#36598f", "ukn-400": "#4a70a8",
               "ukn-500": "#5b86c0"},
}

# 彩色標籤：(色名, 200, 300, 400, 500)
HUES = {
    "amber": ("#fde68a", "#fcd34d", "#fbbf24", "245,158,11"),
    "rose": ("#fecdd3", "#fda4af", "#fb7185", "244,63,94"),
    "emerald": ("#a7f3d0", "#6ee7b7", "#34d399", "16,185,129"),
    "sky": ("#bae6fd", "#7dd3fc", "#38bdf8", "14,165,233"),
    "teal": ("#99f6e4", "#5eead4", "#2dd4bf", "20,184,166"),
    "violet": ("#ddd6fe", "#c4b5fd", "#a78bfa", "139,92,246"),
    "indigo": ("#c7d2fe", "#a5b4fc", "#818cf8", "99,102,241"),
    "orange": ("#fed7aa", "#fdba74", "#fb923c", "249,115,22"),
    "red": ("#fecaca", "#fca5a5", "#f87171", "239,68,68"),
    "green": ("#bbf7d0", "#86efac", "#4ade80", "34,197,94"),
    "yellow": ("#fef08a", "#fde047", "#facc15", "234,179,8"),
    "blue": ("#bfdbfe", "#93c5fd", "#60a5fa", "59,130,246"),
    "cyan": ("#a5f3fc", "#67e8f9", "#22d3ee", "6,182,212"),
    "purple": ("#e9d5ff", "#d8b4fe", "#c084fc", "168,85,247"),
    "pink": ("#fbcfe8", "#f9a8d4", "#f472b6", "236,72,153"),
    "fuchsia": ("#f5d0fe", "#f0abfc", "#e879f9", "217,70,239"),
    "lime": ("#d9f99d", "#bef264", "#a3e635", "132,204,22"),
}

PROP = {"bg": "background-color", "text": "color", "border": "border-color"}


def esc(cls):
    return cls.replace(":", "\\:").replace("/", "\\/").replace(".", "\\.")


def rule(selectors, decl):
    return ",\n".join(f"{D} {s}" for s in selectors) + " { " + decl + " }"


def build():
    out = [
        "/* 由 tools/build_dark_theme.py 產生，不要直接改這個檔 */",
        f"{D} {{ color-scheme: dark; }}",
        f"{D} body {{ background-color: #0f1722 !important; color: #dde4ee; }}",
    ]
    table = {}
    for kind, m in (("bg", NEUTRAL["bg"]), ("text", NEUTRAL["text"]), ("border", NEUTRAL["border"]),
                    ("bg", UKN["bg"]), ("text", UKN["text"]), ("border", UKN["border"])):
        for name, val in m.items():
            table[f"{kind}-{name}"] = (PROP[kind], val)
    for hue, (c200, c300, c400, rgb) in HUES.items():
        table[f"bg-{hue}-50"] = ("background-color", f"rgba({rgb},.12)")
        table[f"bg-{hue}-100"] = ("background-color", f"rgba({rgb},.2)")
        table[f"bg-{hue}-200"] = ("background-color", f"rgba({rgb},.3)")
        table[f"text-{hue}-600"] = ("color", c400)
        table[f"text-{hue}-700"] = ("color", c300)
        table[f"text-{hue}-800"] = ("color", c300)
        table[f"text-{hue}-900"] = ("color", c200)
        table[f"text-{hue}-950"] = ("color", c200)
        table[f"border-{hue}-100"] = ("border-color", f"rgba({rgb},.25)")
        table[f"border-{hue}-200"] = ("border-color", f"rgba({rgb},.35)")
        table[f"border-{hue}-300"] = ("border-color", f"rgba({rgb},.5)")
    table["bg-accent-50"] = ("background-color", "rgba(255,85,17,.14)")

    for cls, (prop, val) in table.items():
        sels = [f".{esc(cls)}"]
        # 半透明版本 (bg-white/80、bg-slate-50/60…) 一樣換掉
        if cls in ("bg-white", "bg-slate-50", "bg-slate-100"):
            sels += [f".{esc(cls + '/' + str(a))}" for a in (40, 50, 60, 70, 80, 90, 95)]
        # 12/27：彩色淺底與 ukn 淺底的半透明版 (bg-amber-50/60、bg-ukn-50/50…) 以前漏掉，深色下變成灰白底
        elif cls.startswith("bg-") and cls.endswith(("-50", "-100")):
            sels += [f".{esc(cls + '/' + str(a))}" for a in (20, 30, 40, 50, 60, 70, 80, 90)]
        out.append(rule(sels, f"{prop}: {val};"))
        # 滑鼠移過去的 hover: 版本
        out.append(rule([f".{esc('hover:' + cls)}:hover"], f"{prop}: {val};"))

    out += [
        "/* 表單欄位 */",
        rule(["input:not([type=checkbox]):not([type=radio]):not([type=range]):not([type=color])", "select", "textarea"],
             "background-color: #111a27; color: #e8edf4; border-color: #405069;"),
        rule(["input::placeholder", "textarea::placeholder"], "color: #7f8da0;"),
        rule(["option"], "background-color: #1b2536; color: #e8edf4;"),
        "/* 頁首、彈窗、校徽 (校徽是深藍字，墊白底才看得清楚) */",
        rule([".ukn-header"], "background-color: #121c2b !important; border-color: #334155 !important;"),
        rule(['img[src*="ukn-logo"]'], "background: #fff; border-radius: 6px; padding: 2px 6px;"),
        rule(["dialog"], "background-color: #1b2536; color: #dde4ee;"),
        # 選擇器和 Tailwind 產生的一樣強，不然深色模式分隔線會變成亮白色
        rule([f".{c} > :not([hidden]) ~ :not([hidden])" for c in ("divide-slate-100", "divide-slate-200", "divide-slate-200\\/70")], "border-color: #334155;"),
        rule([".shadow", ".shadow-sm", ".shadow-md", ".shadow-lg", ".shadow-xl"], "--tw-shadow-color: rgba(0,0,0,.5);"),
        "/* 首頁入口 (home-portal.css)、帶著走區塊 (campus-access.css) 寫死的淺色 */",
        rule([".portal-audiences", ".portal-recommended button", ".portal-results", ".campus-access",
              ".campus-access-button", ".campus-access-actions button:not(#campusInstall)",
              ".campus-access-actions a:not(.campus-line)", "#campusAccessDialog", ".portal-audience-links button",
              ".portal-audience-links a"],
             "background-color: #1b2536; border-color: #334155; color: #cdd6e2;"),
        rule([".portal-audience-detail"], "background-color: #18212f;"),
        rule([".portal-section-heading h2", ".portal-audience-buttons button", ".portal-audience-detail h3",
              ".portal-audience-links", ".portal-recommended button", ".portal-result-heading h2", ".portal-results h3",
              ".campus-access h2", ".campus-access-dialog-heading h2", ".campus-access-button",
              ".campus-access-actions button:not(#campusInstall)", ".campus-access-actions a:not(.campus-line)",
              "#campusAccessRetry"], "color: #b1cbeb;"),
        rule([".portal-audience-buttons button"], "border-color: #334155;"),
        rule([".portal-recommended button:hover", ".portal-audience-buttons button:hover"],
             "background-color: #243041; color: #c6d8f0;"),
        rule([".portal-news-filters button"], "border-color: #334155; color: #b4c0cf;"),
        rule([".campus-qr"], "background: #fff;"),
        "/* index.html <style> 裡寫死的顏色：上方選單、大選單、首頁功能磚、月曆類別 */",
        rule([".mega-btn", ".tab-btn", ".news-tab"], "color: #cdd6e2;"),
        rule([".mega-btn:hover", ".mega-btn.open", ".mega-btn.active", ".tab-btn:hover", ".tab-btn.active",
              ".news-tab.active"], "color: #b1cbeb;"),
        rule([".mega-link", ".service-tile"], "color: #cdd6e2;"),
        rule([".service-tile"], "background: #1b2536; border-color: #334155;"),
        rule([".mega-link:hover", ".service-tile:hover", ".dropdown-item.active"],
             "background: #243041; color: #c6d8f0;"),
        rule([".mega-link.active"], "background: #1a2d50; color: #c6d8f0;"),
        rule([".service-pin"], "color: #7a889b;"),
        rule(["body .text-slate-400"], "color: #8a97a9;"),
        rule(["mark.search-hit"], "background: rgba(245,158,11,.35); color: inherit;"),
        rule(['[class*="cal-cat-"]'], "background: rgba(91,134,192,.18) !important; color: #cdd6e2 !important;"),
        rule([".cal-ev.expired"], "background: #243041 !important; border-left-color: #405069 !important; color: #7f8da0 !important;"),
        "/* 12/27 深色模式補強：康寧深藍字、寫死的淺色底、審核中心、證照牆、表格下載鈕 */",
        rule([".ukn-title", '[class*="text-[#003377]"]', '[class*="text-[#003"]', '[class*="text-[#00295f]"]',
              '[style*="color:#003377"]', '[style*="color: #003377"]', '[style*="color:#037"]', '[style*="color: rgb(0, 51, 119)"]'],
             "color: #b1cbeb !important;"),
        rule(['[class*="bg-[#f"]:not(body)', '[class*="bg-[#e"]:not(body)', '[class*="bg-[#F"]:not(body)', '[class*="bg-[#E"]:not(body)'],
             "background-color: rgba(148,163,184,.12) !important;"),
        rule(['[style*="background:#e2e8f0"]', '[style*="background: #e2e8f0"]', '[style*="background:#f1f5f9"]',
              '[style*="background-color:#fff"]', '[style*="background:#fff"]', '[style*="background: #fff"]', '[style*="background:white"]'],
             "background: #334155 !important;"),
        rule([".bg-amber-500.text-white", ".bg-amber-400.text-white", ".bg-yellow-400.text-white"], "color: #1f2937;"),  # 黃底白字對比太低
        rule([".table-download-btn"], "background: #1b2536; color: #9dbce4; border-color: #405069;"),
        rule([".table-download-btn:hover"], "background: #243041; border-color: #5b86c0;"),
        rule([".cert-board"], "background-color: #3a2c1f; border-color: #5c4330;"),
        rule([".cert-note-證照"], "background: #4a4320;"),
        rule([".cert-note-競賽"], "background: #4d2a3a;"),
        rule([".cert-note-作品"], "background: #23432e;"),
        rule([".cert-note-獎學金"], "background: #23394f;"),
        rule(['[class*="cert-note-"]', '[class*="cert-note-"] *'], "color: #e8edf4;"),
        rule(["#aqTabs"], "border-color: #334155;"),
        rule(["#aqTabs button"], "color: #b4c0cf;"),
        rule(["#aqTabs button[aria-pressed=true]", "#aqTabs button:hover"], "background: #1a2d50; color: #c6d8f0; border-color: #5b86c0;"),
        rule(["#aqList", "#aqHistory", ".aqDialog"], "background: #1b2536; border-color: #334155; color: #dde4ee;"),
        rule(["#aqList small", ".aqDialog small"], "color: #9aa7b8;"),
        rule(["#aqList :is(th,td)", "#aqHistory p", ".aqDialog h2"], "border-color: #334155;"),
        rule(["#aqList th"], "background: #18212f; color: #cdd6e2;"),
        rule(["#aqList tbody tr:hover"], "background: #243041;"),
        rule([".aqTag.apps"], "background: rgba(59,130,246,.2); color: #93c5fd;"),
        rule([".aqTag.leaves"], "background: rgba(245,158,11,.2); color: #fcd34d;"),
        rule([".aqTag.certs"], "background: rgba(16,185,129,.2); color: #6ee7b7;"),
        rule([".aqTag.scholarships"], "background: rgba(139,92,246,.2); color: #c4b5fd;"),
        rule([".aqLink"], "color: #8fb0dc;"),
        rule(["button.aqPrimary"], "background: #285aa6;"),
        rule(["button.aqReturn"], "background: #1b2536; color: #fda4af; border-color: rgba(244,63,94,.5);"),
        rule([".aqDialog section"], "background: #18212f; border-color: #405069;"),
        rule([".aqDialog textarea"], "border-color: #405069;"),
        rule([".aqDialog [role=alert]", "#aqList [role=alert]"], "color: #fda4af;"),
        "/* 活動報名管理 (events-admin.css) */",
        rule([".reg-row"], "background: #18212f;"),
        rule([".reg-row strong", "#feedbackSummary .avg b", ".feedback-item strong"], "color: #e8edf4;"),
        rule([".reg-row small", "#feedbackSummary .avg"], "color: #9aa7b8;"),
        rule([".reg-row small.feedback"], "color: #6ee7b7;"),
        rule([".badge.status-已報名"], "background: rgba(16,185,129,.2); color: #6ee7b7;"),
        rule([".badge.status-候補中"], "background: rgba(245,158,11,.2); color: #fcd34d;"),
        rule([".badge.status-已取消"], "background: #243041; color: #9aa7b8;"),
        rule([".badge.checked-in"], "background: rgba(14,165,233,.2); color: #7dd3fc;"),
        rule([".badge.notify-fail", ".confirm-box"], "background: rgba(244,63,94,.14); color: #fda4af; border-color: rgba(244,63,94,.4);"),
        rule(["#feedbackSummary", ".feedback-item"], "border-color: #334155;"),
        rule([".custom-notify-form input", ".custom-notify-form textarea"], "border-color: #405069;"),
        rule(["::-webkit-scrollbar-track"], "background: #18212f;"),
        rule(["::-webkit-scrollbar-thumb"], "background: #405069;"),
        "",
    ]
    OUT.write_text("\n".join(out), encoding="utf-8")
    return OUT


if __name__ == "__main__":
    print(build())
