-- 2026-12-14：重要期限「就學貸款申請、學雜費減免收件截止」原本沒有連結。
-- 智慧搜尋問「就學貸款」時會列出這筆期限，加上學務處就學貸款專區，查完就能點過去辦理 (1210 指導老師：實用性)。
-- 只補空白的連結，管理員自己填過的不覆蓋。
UPDATE deadlines SET related_system_url = 'https://ukn05.ukn.edu.tw/p/412-1003-858.php?Lang=zh-tw'
WHERE title = '就學貸款申請、學雜費減免收件截止' AND (related_system_url IS NULL OR related_system_url = '');
