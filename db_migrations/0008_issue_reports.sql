-- 2026-12-12：新增「問題反映」功能的資料表 (待辦「新增問題反映功能」)
-- 使用者在任何頁面回報「資料有誤／資料過期／功能壞掉／建議」，管理員在後台處理；處理完回報的人會在通知中心看到。
-- 程式在 campus/issue_reports.py；MySQL 連不上時改存 data/campus_store.json。
CREATE TABLE IF NOT EXISTS `issue_reports` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `kind` varchar(10) NOT NULL COMMENT '資料有誤／資料過期／功能壞掉／建議',
  `description` text NOT NULL COMMENT '回報說明 (最多 1000 字)',
  `page` varchar(200) DEFAULT NULL COMMENT '回報時所在的頁面 (網址路徑與 #分頁)',
  `feature` varchar(100) DEFAULT NULL COMMENT '回報時所在的功能名稱',
  `screenshot_url` varchar(255) DEFAULT NULL COMMENT '附的截圖 (/uploads/issue_...)',
  `reporter_key` varchar(100) DEFAULT NULL COMMENT '回報者 (學號或帳號)；未登入為 NULL',
  `reporter_name` varchar(50) DEFAULT NULL,
  `reporter_role` varchar(20) DEFAULT NULL,
  `status` varchar(10) NOT NULL DEFAULT '待處理' COMMENT '待處理／處理中／已處理',
  `admin_note` varchar(300) DEFAULT NULL COMMENT '管理員回覆 (回報者看得到)',
  `handled_by` varchar(50) DEFAULT NULL,
  `created_at` datetime NOT NULL,
  `updated_at` datetime NOT NULL,
  PRIMARY KEY (`id`),
  KEY `idx_status` (`status`),
  KEY `idx_reporter` (`reporter_key`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='問題反映';
