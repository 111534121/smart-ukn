-- 2026-12-13：老師辦公室名錄裡還有舊示範的圖書館大樓代碼「LIB」(圖書館資訊組李栢松)，現在的地圖沒有這個代碼，地圖上找不到人。
-- 圖書館在克明樓 (代碼 D)；campus/official_map.py 的 leftover_fix 也加了同樣的對應，示範模式一樣改成 D。
UPDATE teacher_directory SET building = 'D' WHERE building = 'LIB';
