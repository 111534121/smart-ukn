// 全站表格下載：每個 <table> 旁邊自動加一顆「⬇ 下載 CSV」，下載的是畫面上看到的內容 (Excel 可直接開)。
// - 表格是動態產生的也會自動補上按鈕 (MutationObserver)
// - 不想給下載的表格加 data-no-download；檔名用 data-download-name，沒有就用最近的標題
// - 圖表背後的資料表 (class="sr-only") 也能下載，按鈕放在圖表的容器上
(function () {
    function cellText(cell) {
        return (cell.innerText || cell.textContent || '').replace(/\s+/g, ' ').trim();
    }

    function tableToCsv(table) {
        const rows = [...table.querySelectorAll('tr')].filter(tr => tr.closest('table') === table);
        return rows.map(tr => [...tr.children]
            .filter(c => c.tagName === 'TD' || c.tagName === 'TH')
            .map(c => {
                const t = c.classList.contains('sr-only') || table.classList.contains('sr-only') ? (c.textContent || '').replace(/\s+/g, ' ').trim() : cellText(c);
                return /[",\n]/.test(t) ? `"${t.replace(/"/g, '""')}"` : t;
            }).join(',')).join('\r\n');
    }

    function tableName(table) {
        if (table.dataset.downloadName) return table.dataset.downloadName;
        let el = table;
        while (el && el !== document.body) {
            const h = el.querySelector?.('h1, h2, h3, h4');
            if (h && cellText(h)) return cellText(h).replace(/[\\/:*?"<>|]/g, '').slice(0, 40);
            el = el.parentElement;
        }
        return (document.title || '表格').split('|')[0].trim();
    }

    function downloadTable(table) {
        const blob = new Blob(['﻿' + tableToCsv(table)], { type: 'text/csv;charset=utf-8' });
        const a = document.createElement('a');
        const today = new Date().toLocaleDateString('sv-SE');
        a.href = URL.createObjectURL(blob);
        a.download = `${tableName(table)}_${today}.csv`;
        document.body.appendChild(a);
        a.click();
        setTimeout(() => { URL.revokeObjectURL(a.href); a.remove(); }, 1000);
    }

    function addButtons(root) {
        (root || document).querySelectorAll('table:not([data-no-download]):not([data-dl-ready])').forEach(table => {
            if (!table.querySelector('td')) return; // 還沒有資料的空表格先不加，有資料後再補
            table.dataset.dlReady = '1';
            const btn = document.createElement('button');
            btn.type = 'button';
            btn.className = 'table-download-btn';
            btn.textContent = '⬇ 下載 CSV';
            btn.title = `下載「${tableName(table)}」為 CSV (可用 Excel 開啟)`;
            btn.addEventListener('click', e => { e.preventDefault(); e.stopPropagation(); downloadTable(table); });
            const bar = document.createElement('div');
            bar.className = 'table-download-bar';
            bar.appendChild(btn);
            if (table.classList.contains('sr-only')) table.parentElement.appendChild(bar); // 圖表背後的資料表：按鈕放在圖表下方
            else table.parentElement.insertBefore(bar, table);
        });
    }

    const style = document.createElement('style');
    style.textContent = `.table-download-bar{display:flex;justify-content:flex-end;margin:4px 0}
        .table-download-btn{font-size:11px;line-height:1;padding:5px 9px;border:1px solid #cbd5e1;border-radius:6px;background:#fff;color:#003c9d;font-weight:600;cursor:pointer}
        .table-download-btn:hover{background:#eef4ff;border-color:#003c9d}
        @media print{.table-download-bar{display:none}}`;
    document.head.appendChild(style);

    let timer = null;
    const schedule = () => { clearTimeout(timer); timer = setTimeout(() => addButtons(document), 250); };
    document.addEventListener('DOMContentLoaded', () => {
        addButtons(document);
        new MutationObserver(schedule).observe(document.body, { childList: true, subtree: true });
    });
    window.downloadTableCsv = downloadTable;
    window.tableToCsv = tableToCsv;
})();
