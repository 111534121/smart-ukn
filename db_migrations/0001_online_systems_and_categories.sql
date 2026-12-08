-- 2026-12-08：校園資料 Excel 匯入需要的結構
-- 1. 學校線上系統清單 online_systems (33 個系統)
-- 2. knowledge_categories 新增 3 個分類，讓秘書室／人事室／資圖／研發處／各科的規章有分類可放

CREATE TABLE IF NOT EXISTS `online_systems` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `name` varchar(100) NOT NULL COMMENT '系統名稱',
  `office` varchar(100) NOT NULL DEFAULT '' COMMENT '負責單位',
  `purpose` varchar(255) NOT NULL DEFAULT '' COMMENT '用途',
  `description` text DEFAULT NULL COMMENT '說明',
  `url` varchar(500) NOT NULL DEFAULT '' COMMENT '系統網址',
  `host` varchar(255) NOT NULL DEFAULT '' COMMENT '主機（網域）',
  `related_feature` varchar(255) NOT NULL DEFAULT '' COMMENT '對應專題功能',
  `source_url` varchar(500) NOT NULL DEFAULT '' COMMENT '資料來源頁',
  `updated_at` timestamp NOT NULL DEFAULT current_timestamp() ON UPDATE current_timestamp(),
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_online_systems_name` (`name`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='學校線上系統清單 (校園資料 Excel 匯入)';

INSERT IGNORE INTO `knowledge_categories` (`category_id`, `category_name`, `icon`, `sort_order`) VALUES
(5, '行政法規與秘書', '🏛️', 5),
(6, '資訊與圖書', '💻', 6),
(7, '研發與系科', '🔬', 7);
