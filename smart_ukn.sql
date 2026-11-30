-- phpMyAdmin SQL Dump
-- version 5.2.1
-- https://www.phpmyadmin.net/
--
-- 主機： 127.0.0.1
-- 產生時間： 2026-11-04 05:11:23
-- 伺服器版本： 10.4.32-MariaDB
-- PHP 版本： 8.2.12

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
START TRANSACTION;
SET time_zone = "+00:00";


/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;

--
-- 資料庫： `smart_ukn`
--

-- --------------------------------------------------------

--
-- 資料表結構 `academic_calendar`
--

CREATE TABLE `academic_calendar` (
  `id` int(11) NOT NULL,
  `event_name` varchar(100) NOT NULL,
  `start_date` date NOT NULL,
  `end_date` date NOT NULL,
  `category` varchar(50) NOT NULL DEFAULT '教務',
  `related_checklist_id` int(11) DEFAULT NULL,
  `owner_key` varchar(50) DEFAULT NULL,
  `note` varchar(300) DEFAULT NULL,
  `source` varchar(60) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- 傾印資料表的資料 `academic_calendar`
--

INSERT INTO `academic_calendar` (`id`, `event_name`, `start_date`, `end_date`, `category`, `related_checklist_id`, `owner_key`, `note`, `source`) VALUES
(1, '加退選', '2026-09-14', '2026-09-25', '教務', NULL, NULL, NULL, NULL),
(2, '學雜費繳費期限', '2026-09-01', '2026-09-30', '繳費', NULL, NULL, NULL, NULL),
(3, '獎助學金申請期限', '2026-09-21', '2026-10-16', '獎助', NULL, NULL, NULL, NULL),
(4, '停修申請', '2026-10-01', '2026-10-16', '教務', 1, NULL, NULL, NULL),
(5, '教學意見調查開放期間', '2026-12-14', '2027-01-15', '教務', NULL, NULL, NULL, NULL);

-- --------------------------------------------------------

--
-- 資料表結構 `admin_cases`
--

CREATE TABLE `admin_cases` (
  `id` int(11) NOT NULL,
  `revision` int(11) NOT NULL DEFAULT 1,
  `office` varchar(80) NOT NULL,
  `applicant_username` varchar(64) NOT NULL,
  `status` varchar(20) NOT NULL DEFAULT 'draft',
  `payload_json` longtext NOT NULL,
  `created_at` datetime NOT NULL DEFAULT current_timestamp(),
  `updated_at` datetime NOT NULL DEFAULT current_timestamp() ON UPDATE current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- 傾印資料表的資料 `admin_cases`
--

INSERT INTO `admin_cases` (`id`, `revision`, `office`, `applicant_username`, `status`, `payload_json`) VALUES
(1, 1, '教務處', 'student2', '待受理', '{\"id\": 1, \"student_id\": \"S112002\", \"student_name\": \"李美華\", \"title\": \"【處室示範】教務處｜待受理：可練習分派\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"學籍證明申請\", \"office\": \"教務處\", \"assignee\": \"\", \"applicant_username\": \"student2\", \"applicant_role\": \"學生\", \"answers\": {\"證明用途\": \"【示範】證明用途：操作練習用\", \"申請份數\": \"【示範】申請份數：操作練習用\"}, \"workflow\": [{\"name\": \"學籍資料核對\", \"office\": \"教務處\", \"checks\": [\"核對在學身分\", \"確認申請用途\"]}, {\"name\": \"證明製發\", \"office\": \"教務處\", \"checks\": [\"確認證明內容\", \"記錄交付方式\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"身分驗證資料\"], \"status\": \"待受理\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:36:14\", \"updated_at\": \"2026-10-21 09:36:14\", \"revision\": 1, \"requirements\": [], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:14\", \"actor\": \"李美華\", \"username\": \"student2\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"教務處\", \"assignee\": \"\"}], \"files\": []}'),
(2, 2, '教務處', 'student1', '處理中', '{\"id\": 2, \"student_id\": \"S112001\", \"student_name\": \"王小明\", \"title\": \"【處室示範】教務處｜處理中：可逐關檢核\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"學籍證明申請\", \"office\": \"教務處\", \"assignee\": \"demo_office_academic\", \"applicant_username\": \"student1\", \"applicant_role\": \"學生\", \"answers\": {\"證明用途\": \"【示範】證明用途：操作練習用\", \"申請份數\": \"【示範】申請份數：操作練習用\"}, \"workflow\": [{\"name\": \"學籍資料核對\", \"office\": \"教務處\", \"checks\": [\"核對在學身分\", \"確認申請用途\"]}, {\"name\": \"證明製發\", \"office\": \"教務處\", \"checks\": [\"確認證明內容\", \"記錄交付方式\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"身分驗證資料\"], \"status\": \"處理中\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:36:14\", \"updated_at\": \"2026-10-21 09:36:15\", \"revision\": 2, \"requirements\": [], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:14\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"教務處\", \"assignee\": \"\"}, {\"at\": \"2026-10-21 09:36:15\", \"actor\": \"教務處示範承辦人\", \"username\": \"demo_office_academic\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"教務處\", \"assignee\": \"demo_office_academic\"}], \"files\": []}'),
(3, 6, '教務處', 'student1', '待受理', '{\"id\": 3, \"student_id\": \"S112001\", \"student_name\": \"王小明\", \"title\": \"【處室示範】教務處｜待補件：可用申請帳號補交\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"學籍證明申請\", \"office\": \"教務處\", \"assignee\": \"\", \"applicant_username\": \"student1\", \"applicant_role\": \"學生\", \"answers\": {\"證明用途\": \"【示範】證明用途：操作練習用\", \"申請份數\": \"【示範】申請份數：操作練習用\"}, \"workflow\": [{\"name\": \"學籍資料核對\", \"office\": \"教務處\", \"checks\": [\"核對在學身分\", \"確認申請用途\"]}, {\"name\": \"證明製發\", \"office\": \"教務處\", \"checks\": [\"確認證明內容\", \"記錄交付方式\"]}], \"workflow_index\": 1, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"身分驗證資料\"], \"status\": \"待受理\", \"due_date\": \"2026-10-29\", \"created_at\": \"2026-10-21 09:36:15\", \"updated_at\": \"2026-10-22 14:12:11\", \"revision\": 6, \"requirements\": [\"請補充證明用途\", \"請確認聯絡與交付方式\"], \"supplements\": [{\"at\": \"2026-10-22 14:10:25\", \"note\": \"【流程驗收示範】證明用途：申請校內獎學金；聯絡方式：校內站內訊息；交付方式：教務處櫃檯領取。\", \"checked\": [\"請補充證明用途\", \"請確認聯絡與交付方式\"], \"files\": []}], \"history\": [{\"at\": \"2026-10-21 09:36:15\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"教務處\", \"assignee\": \"\"}, {\"at\": \"2026-10-21 09:36:15\", \"actor\": \"教務處示範承辦人\", \"username\": \"demo_office_academic\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"教務處\", \"assignee\": \"demo_office_academic\"}, {\"at\": \"2026-10-21 09:36:15\", \"actor\": \"教務處示範承辦人\", \"username\": \"demo_office_academic\", \"action\": \"要求補件\", \"note\": \"【示範】資料尚待補充，可用申請帳號練習補件。\\n應補資料：請補充證明用途、請確認聯絡與交付方式\\n期限：2026-10-26\", \"status\": \"待補件\", \"office\": \"教務處\", \"assignee\": \"demo_office_academic\"}, {\"at\": \"2026-10-22 14:10:25\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"補件重新送審\", \"note\": \"【流程驗收示範】證明用途：申請校內獎學金；聯絡方式：校內站內訊息；交付方式：教務處櫃檯領取。\", \"status\": \"重新送審\", \"office\": \"教務處\", \"assignee\": \"demo_office_academic\"}, {\"at\": \"2026-10-22 14:11:47\", \"actor\": \"教務處示範承辦人\", \"username\": \"demo_office_academic\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"教務處\", \"assignee\": \"demo_office_academic\"}, {\"at\": \"2026-10-22 14:12:11\", \"actor\": \"教務處示範承辦人\", \"username\": \"demo_office_academic\", \"action\": \"完成步驟：學籍資料核對\", \"note\": \"【流程驗收示範】補件資訊已齊全，學籍與用途核對完成，送證明製發。\\n下一步：證明製發（教務處）\", \"status\": \"待受理\", \"office\": \"教務處\", \"assignee\": \"\"}], \"files\": []}'),
(4, 1, '學生事務處', 'student2', '待受理', '{\"id\": 4, \"student_id\": \"S112002\", \"student_name\": \"李美華\", \"title\": \"【處室示範】學生事務處｜待受理：可練習分派\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"獎助資料審查\", \"office\": \"學生事務處\", \"assignee\": \"\", \"applicant_username\": \"student2\", \"applicant_role\": \"學生\", \"answers\": {\"申請項目\": \"【示範】申請項目：操作練習用\", \"資格說明\": \"【示範】資格說明：操作練習用\"}, \"workflow\": [{\"name\": \"資格初審\", \"office\": \"學生事務處\", \"checks\": [\"核對申請資格\", \"核對佐證資料\"]}, {\"name\": \"審查結果確認\", \"office\": \"學生事務處\", \"checks\": [\"確認審查意見\", \"登錄辦理結果\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"申請表\", \"資格佐證\"], \"status\": \"待受理\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:36:15\", \"updated_at\": \"2026-10-21 09:36:15\", \"revision\": 1, \"requirements\": [], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:15\", \"actor\": \"李美華\", \"username\": \"student2\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"學生事務處\", \"assignee\": \"\"}], \"files\": []}'),
(5, 2, '學生事務處', 'student1', '處理中', '{\"id\": 5, \"student_id\": \"S112001\", \"student_name\": \"王小明\", \"title\": \"【處室示範】學生事務處｜處理中：可逐關檢核\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"獎助資料審查\", \"office\": \"學生事務處\", \"assignee\": \"demo_office_student\", \"applicant_username\": \"student1\", \"applicant_role\": \"學生\", \"answers\": {\"申請項目\": \"【示範】申請項目：操作練習用\", \"資格說明\": \"【示範】資格說明：操作練習用\"}, \"workflow\": [{\"name\": \"資格初審\", \"office\": \"學生事務處\", \"checks\": [\"核對申請資格\", \"核對佐證資料\"]}, {\"name\": \"審查結果確認\", \"office\": \"學生事務處\", \"checks\": [\"確認審查意見\", \"登錄辦理結果\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"申請表\", \"資格佐證\"], \"status\": \"處理中\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:36:15\", \"updated_at\": \"2026-10-21 09:36:15\", \"revision\": 2, \"requirements\": [], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:15\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"學生事務處\", \"assignee\": \"\"}, {\"at\": \"2026-10-21 09:36:15\", \"actor\": \"學生事務處示範承辦人\", \"username\": \"demo_office_student\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"學生事務處\", \"assignee\": \"demo_office_student\"}], \"files\": []}'),
(6, 3, '學生事務處', 'student1', '待補件', '{\"id\": 6, \"student_id\": \"S112001\", \"student_name\": \"王小明\", \"title\": \"【處室示範】學生事務處｜待補件：可用申請帳號補交\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"獎助資料審查\", \"office\": \"學生事務處\", \"assignee\": \"demo_office_student\", \"applicant_username\": \"student1\", \"applicant_role\": \"學生\", \"answers\": {\"申請項目\": \"【示範】申請項目：操作練習用\", \"資格說明\": \"【示範】資格說明：操作練習用\"}, \"workflow\": [{\"name\": \"資格初審\", \"office\": \"學生事務處\", \"checks\": [\"核對申請資格\", \"核對佐證資料\"]}, {\"name\": \"審查結果確認\", \"office\": \"學生事務處\", \"checks\": [\"確認審查意見\", \"登錄辦理結果\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"申請表\", \"資格佐證\"], \"status\": \"待補件\", \"due_date\": \"2026-10-26\", \"created_at\": \"2026-10-21 09:36:15\", \"updated_at\": \"2026-10-21 09:36:15\", \"revision\": 3, \"requirements\": [\"請補充申請項目\", \"請確認聯絡與交付方式\"], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:15\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"學生事務處\", \"assignee\": \"\"}, {\"at\": \"2026-10-21 09:36:15\", \"actor\": \"學生事務處示範承辦人\", \"username\": \"demo_office_student\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"學生事務處\", \"assignee\": \"demo_office_student\"}, {\"at\": \"2026-10-21 09:36:15\", \"actor\": \"學生事務處示範承辦人\", \"username\": \"demo_office_student\", \"action\": \"要求補件\", \"note\": \"【示範】資料尚待補充，可用申請帳號練習補件。\\n應補資料：請補充申請項目、請確認聯絡與交付方式\\n期限：2026-10-26\", \"status\": \"待補件\", \"office\": \"學生事務處\", \"assignee\": \"demo_office_student\"}], \"files\": []}'),
(7, 1, '總務處', 'student2', '待受理', '{\"id\": 7, \"student_id\": \"S112002\", \"student_name\": \"李美華\", \"title\": \"【處室示範】總務處｜待受理：可練習分派\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"設備報修申請\", \"office\": \"總務處\", \"assignee\": \"\", \"applicant_username\": \"student2\", \"applicant_role\": \"學生\", \"answers\": {\"設備位置\": \"【示範】設備位置：操作練習用\", \"故障情形\": \"【示範】故障情形：操作練習用\"}, \"workflow\": [{\"name\": \"報修受理與派工\", \"office\": \"總務處\", \"checks\": [\"確認故障位置\", \"安排處理人員\"]}, {\"name\": \"修繕與驗收\", \"office\": \"總務處\", \"checks\": [\"記錄處理情形\", \"確認設備恢復狀態\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"故障照片（可於補件時補交）\"], \"status\": \"待受理\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:36:15\", \"updated_at\": \"2026-10-21 09:36:15\", \"revision\": 1, \"requirements\": [], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:15\", \"actor\": \"李美華\", \"username\": \"student2\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"總務處\", \"assignee\": \"\"}], \"files\": []}'),
(8, 2, '總務處', 'student1', '處理中', '{\"id\": 8, \"student_id\": \"S112001\", \"student_name\": \"王小明\", \"title\": \"【處室示範】總務處｜處理中：可逐關檢核\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"設備報修申請\", \"office\": \"總務處\", \"assignee\": \"demo_office_general\", \"applicant_username\": \"student1\", \"applicant_role\": \"學生\", \"answers\": {\"設備位置\": \"【示範】設備位置：操作練習用\", \"故障情形\": \"【示範】故障情形：操作練習用\"}, \"workflow\": [{\"name\": \"報修受理與派工\", \"office\": \"總務處\", \"checks\": [\"確認故障位置\", \"安排處理人員\"]}, {\"name\": \"修繕與驗收\", \"office\": \"總務處\", \"checks\": [\"記錄處理情形\", \"確認設備恢復狀態\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"故障照片（可於補件時補交）\"], \"status\": \"處理中\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:36:15\", \"updated_at\": \"2026-10-21 09:36:16\", \"revision\": 2, \"requirements\": [], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:15\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"總務處\", \"assignee\": \"\"}, {\"at\": \"2026-10-21 09:36:16\", \"actor\": \"總務處示範承辦人\", \"username\": \"demo_office_general\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"總務處\", \"assignee\": \"demo_office_general\"}], \"files\": []}'),
(9, 3, '總務處', 'student1', '待補件', '{\"id\": 9, \"student_id\": \"S112001\", \"student_name\": \"王小明\", \"title\": \"【處室示範】總務處｜待補件：可用申請帳號補交\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"設備報修申請\", \"office\": \"總務處\", \"assignee\": \"demo_office_general\", \"applicant_username\": \"student1\", \"applicant_role\": \"學生\", \"answers\": {\"設備位置\": \"【示範】設備位置：操作練習用\", \"故障情形\": \"【示範】故障情形：操作練習用\"}, \"workflow\": [{\"name\": \"報修受理與派工\", \"office\": \"總務處\", \"checks\": [\"確認故障位置\", \"安排處理人員\"]}, {\"name\": \"修繕與驗收\", \"office\": \"總務處\", \"checks\": [\"記錄處理情形\", \"確認設備恢復狀態\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"故障照片（可於補件時補交）\"], \"status\": \"待補件\", \"due_date\": \"2026-10-26\", \"created_at\": \"2026-10-21 09:36:16\", \"updated_at\": \"2026-10-21 09:36:16\", \"revision\": 3, \"requirements\": [\"請補充設備位置\", \"請確認聯絡與交付方式\"], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:16\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"總務處\", \"assignee\": \"\"}, {\"at\": \"2026-10-21 09:36:16\", \"actor\": \"總務處示範承辦人\", \"username\": \"demo_office_general\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"總務處\", \"assignee\": \"demo_office_general\"}, {\"at\": \"2026-10-21 09:36:16\", \"actor\": \"總務處示範承辦人\", \"username\": \"demo_office_general\", \"action\": \"要求補件\", \"note\": \"【示範】資料尚待補充，可用申請帳號練習補件。\\n應補資料：請補充設備位置、請確認聯絡與交付方式\\n期限：2026-10-26\", \"status\": \"待補件\", \"office\": \"總務處\", \"assignee\": \"demo_office_general\"}], \"files\": []}'),
(10, 1, '研究發展處', 'student2', '待受理', '{\"id\": 10, \"student_id\": \"S112002\", \"student_name\": \"李美華\", \"title\": \"【處室示範】研究發展處｜待受理：可練習分派\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"實習文件審查\", \"office\": \"研究發展處\", \"assignee\": \"\", \"applicant_username\": \"student2\", \"applicant_role\": \"學生\", \"answers\": {\"實習單位\": \"【示範】實習單位：操作練習用\", \"預計實習期間\": \"【示範】預計實習期間：操作練習用\"}, \"workflow\": [{\"name\": \"實習資料檢核\", \"office\": \"研究發展處\", \"checks\": [\"確認實習資料\", \"確認聯繫窗口\"]}, {\"name\": \"實習安排確認\", \"office\": \"研究發展處\", \"checks\": [\"確認安排與申請一致\", \"記錄後續聯繫事項\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"實習計畫\", \"單位聯繫資料\"], \"status\": \"待受理\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:36:16\", \"updated_at\": \"2026-10-21 09:36:16\", \"revision\": 1, \"requirements\": [], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:16\", \"actor\": \"李美華\", \"username\": \"student2\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"研究發展處\", \"assignee\": \"\"}], \"files\": []}'),
(11, 2, '研究發展處', 'student1', '處理中', '{\"id\": 11, \"student_id\": \"S112001\", \"student_name\": \"王小明\", \"title\": \"【處室示範】研究發展處｜處理中：可逐關檢核\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"實習文件審查\", \"office\": \"研究發展處\", \"assignee\": \"demo_office_research\", \"applicant_username\": \"student1\", \"applicant_role\": \"學生\", \"answers\": {\"實習單位\": \"【示範】實習單位：操作練習用\", \"預計實習期間\": \"【示範】預計實習期間：操作練習用\"}, \"workflow\": [{\"name\": \"實習資料檢核\", \"office\": \"研究發展處\", \"checks\": [\"確認實習資料\", \"確認聯繫窗口\"]}, {\"name\": \"實習安排確認\", \"office\": \"研究發展處\", \"checks\": [\"確認安排與申請一致\", \"記錄後續聯繫事項\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"實習計畫\", \"單位聯繫資料\"], \"status\": \"處理中\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:36:16\", \"updated_at\": \"2026-10-21 09:36:16\", \"revision\": 2, \"requirements\": [], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:16\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"研究發展處\", \"assignee\": \"\"}, {\"at\": \"2026-10-21 09:36:16\", \"actor\": \"研究發展處示範承辦人\", \"username\": \"demo_office_research\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"研究發展處\", \"assignee\": \"demo_office_research\"}], \"files\": []}'),
(12, 3, '研究發展處', 'student1', '待補件', '{\"id\": 12, \"student_id\": \"S112001\", \"student_name\": \"王小明\", \"title\": \"【處室示範】研究發展處｜待補件：可用申請帳號補交\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"實習文件審查\", \"office\": \"研究發展處\", \"assignee\": \"demo_office_research\", \"applicant_username\": \"student1\", \"applicant_role\": \"學生\", \"answers\": {\"實習單位\": \"【示範】實習單位：操作練習用\", \"預計實習期間\": \"【示範】預計實習期間：操作練習用\"}, \"workflow\": [{\"name\": \"實習資料檢核\", \"office\": \"研究發展處\", \"checks\": [\"確認實習資料\", \"確認聯繫窗口\"]}, {\"name\": \"實習安排確認\", \"office\": \"研究發展處\", \"checks\": [\"確認安排與申請一致\", \"記錄後續聯繫事項\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"實習計畫\", \"單位聯繫資料\"], \"status\": \"待補件\", \"due_date\": \"2026-10-26\", \"created_at\": \"2026-10-21 09:36:16\", \"updated_at\": \"2026-10-21 09:36:16\", \"revision\": 3, \"requirements\": [\"請補充實習單位\", \"請確認聯絡與交付方式\"], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:16\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"研究發展處\", \"assignee\": \"\"}, {\"at\": \"2026-10-21 09:36:16\", \"actor\": \"研究發展處示範承辦人\", \"username\": \"demo_office_research\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"研究發展處\", \"assignee\": \"demo_office_research\"}, {\"at\": \"2026-10-21 09:36:16\", \"actor\": \"研究發展處示範承辦人\", \"username\": \"demo_office_research\", \"action\": \"要求補件\", \"note\": \"【示範】資料尚待補充，可用申請帳號練習補件。\\n應補資料：請補充實習單位、請確認聯絡與交付方式\\n期限：2026-10-26\", \"status\": \"待補件\", \"office\": \"研究發展處\", \"assignee\": \"demo_office_research\"}], \"files\": []}'),
(13, 1, '秘書室', 'student2', '待受理', '{\"id\": 13, \"student_id\": \"S112002\", \"student_name\": \"李美華\", \"title\": \"【處室示範】秘書室｜待受理：可練習分派\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"校務公文諮詢\", \"office\": \"秘書室\", \"assignee\": \"\", \"applicant_username\": \"student2\", \"applicant_role\": \"學生\", \"answers\": {\"來文主旨\": \"【示範】來文主旨：操作練習用\", \"洽詢事項\": \"【示範】洽詢事項：操作練習用\"}, \"workflow\": [{\"name\": \"收件與業務判別\", \"office\": \"秘書室\", \"checks\": [\"確認洽詢內容\", \"確認承辦窗口\"]}, {\"name\": \"回覆與歸檔\", \"office\": \"秘書室\", \"checks\": [\"確認回覆內容\", \"保留辦理紀錄\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"相關來文或說明\"], \"status\": \"待受理\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:36:16\", \"updated_at\": \"2026-10-21 09:36:16\", \"revision\": 1, \"requirements\": [], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:16\", \"actor\": \"李美華\", \"username\": \"student2\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"秘書室\", \"assignee\": \"\"}], \"files\": []}'),
(14, 2, '秘書室', 'student1', '處理中', '{\"id\": 14, \"student_id\": \"S112001\", \"student_name\": \"王小明\", \"title\": \"【處室示範】秘書室｜處理中：可逐關檢核\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"校務公文諮詢\", \"office\": \"秘書室\", \"assignee\": \"demo_office_secretary\", \"applicant_username\": \"student1\", \"applicant_role\": \"學生\", \"answers\": {\"來文主旨\": \"【示範】來文主旨：操作練習用\", \"洽詢事項\": \"【示範】洽詢事項：操作練習用\"}, \"workflow\": [{\"name\": \"收件與業務判別\", \"office\": \"秘書室\", \"checks\": [\"確認洽詢內容\", \"確認承辦窗口\"]}, {\"name\": \"回覆與歸檔\", \"office\": \"秘書室\", \"checks\": [\"確認回覆內容\", \"保留辦理紀錄\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"相關來文或說明\"], \"status\": \"處理中\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:36:16\", \"updated_at\": \"2026-10-21 09:36:17\", \"revision\": 2, \"requirements\": [], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:16\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"秘書室\", \"assignee\": \"\"}, {\"at\": \"2026-10-21 09:36:17\", \"actor\": \"秘書室示範承辦人\", \"username\": \"demo_office_secretary\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"秘書室\", \"assignee\": \"demo_office_secretary\"}], \"files\": []}'),
(15, 3, '秘書室', 'student1', '待補件', '{\"id\": 15, \"student_id\": \"S112001\", \"student_name\": \"王小明\", \"title\": \"【處室示範】秘書室｜待補件：可用申請帳號補交\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"校務公文諮詢\", \"office\": \"秘書室\", \"assignee\": \"demo_office_secretary\", \"applicant_username\": \"student1\", \"applicant_role\": \"學生\", \"answers\": {\"來文主旨\": \"【示範】來文主旨：操作練習用\", \"洽詢事項\": \"【示範】洽詢事項：操作練習用\"}, \"workflow\": [{\"name\": \"收件與業務判別\", \"office\": \"秘書室\", \"checks\": [\"確認洽詢內容\", \"確認承辦窗口\"]}, {\"name\": \"回覆與歸檔\", \"office\": \"秘書室\", \"checks\": [\"確認回覆內容\", \"保留辦理紀錄\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"相關來文或說明\"], \"status\": \"待補件\", \"due_date\": \"2026-10-26\", \"created_at\": \"2026-10-21 09:36:17\", \"updated_at\": \"2026-10-21 09:36:17\", \"revision\": 3, \"requirements\": [\"請補充來文主旨\", \"請確認聯絡與交付方式\"], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:17\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"秘書室\", \"assignee\": \"\"}, {\"at\": \"2026-10-21 09:36:17\", \"actor\": \"秘書室示範承辦人\", \"username\": \"demo_office_secretary\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"秘書室\", \"assignee\": \"demo_office_secretary\"}, {\"at\": \"2026-10-21 09:36:17\", \"actor\": \"秘書室示範承辦人\", \"username\": \"demo_office_secretary\", \"action\": \"要求補件\", \"note\": \"【示範】資料尚待補充，可用申請帳號練習補件。\\n應補資料：請補充來文主旨、請確認聯絡與交付方式\\n期限：2026-10-26\", \"status\": \"待補件\", \"office\": \"秘書室\", \"assignee\": \"demo_office_secretary\"}], \"files\": []}'),
(16, 1, '資訊暨圖書中心', 'student2', '待受理', '{\"id\": 16, \"student_id\": \"S112002\", \"student_name\": \"李美華\", \"title\": \"【處室示範】資訊暨圖書中心｜待受理：可練習分派\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"校園帳號與資源服務\", \"office\": \"資訊暨圖書中心\", \"assignee\": \"\", \"applicant_username\": \"student2\", \"applicant_role\": \"學生\", \"answers\": {\"服務項目\": \"【示範】服務項目：操作練習用\", \"使用情境\": \"【示範】使用情境：操作練習用\"}, \"workflow\": [{\"name\": \"問題分類與身分確認\", \"office\": \"資訊暨圖書中心\", \"checks\": [\"核對申請人身分\", \"確認服務項目\"]}, {\"name\": \"服務處理\", \"office\": \"資訊暨圖書中心\", \"checks\": [\"記錄處理步驟\", \"確認服務可使用\"]}, {\"name\": \"回覆與追蹤\", \"office\": \"資訊暨圖書中心\", \"checks\": [\"回覆使用方式\", \"記錄確認結果\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"問題畫面或說明\"], \"status\": \"待受理\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:36:17\", \"updated_at\": \"2026-10-21 09:36:17\", \"revision\": 1, \"requirements\": [], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:17\", \"actor\": \"李美華\", \"username\": \"student2\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"資訊暨圖書中心\", \"assignee\": \"\"}], \"files\": []}'),
(17, 2, '資訊暨圖書中心', 'student1', '處理中', '{\"id\": 17, \"student_id\": \"S112001\", \"student_name\": \"王小明\", \"title\": \"【處室示範】資訊暨圖書中心｜處理中：可逐關檢核\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"校園帳號與資源服務\", \"office\": \"資訊暨圖書中心\", \"assignee\": \"demo_office_library\", \"applicant_username\": \"student1\", \"applicant_role\": \"學生\", \"answers\": {\"服務項目\": \"【示範】服務項目：操作練習用\", \"使用情境\": \"【示範】使用情境：操作練習用\"}, \"workflow\": [{\"name\": \"問題分類與身分確認\", \"office\": \"資訊暨圖書中心\", \"checks\": [\"核對申請人身分\", \"確認服務項目\"]}, {\"name\": \"服務處理\", \"office\": \"資訊暨圖書中心\", \"checks\": [\"記錄處理步驟\", \"確認服務可使用\"]}, {\"name\": \"回覆與追蹤\", \"office\": \"資訊暨圖書中心\", \"checks\": [\"回覆使用方式\", \"記錄確認結果\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"問題畫面或說明\"], \"status\": \"處理中\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:36:17\", \"updated_at\": \"2026-10-21 09:36:17\", \"revision\": 2, \"requirements\": [], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:17\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"資訊暨圖書中心\", \"assignee\": \"\"}, {\"at\": \"2026-10-21 09:36:17\", \"actor\": \"資訊暨圖書中心示範承辦人\", \"username\": \"demo_office_library\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"資訊暨圖書中心\", \"assignee\": \"demo_office_library\"}], \"files\": []}'),
(18, 3, '資訊暨圖書中心', 'student1', '待補件', '{\"id\": 18, \"student_id\": \"S112001\", \"student_name\": \"王小明\", \"title\": \"【處室示範】資訊暨圖書中心｜待補件：可用申請帳號補交\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"校園帳號與資源服務\", \"office\": \"資訊暨圖書中心\", \"assignee\": \"demo_office_library\", \"applicant_username\": \"student1\", \"applicant_role\": \"學生\", \"answers\": {\"服務項目\": \"【示範】服務項目：操作練習用\", \"使用情境\": \"【示範】使用情境：操作練習用\"}, \"workflow\": [{\"name\": \"問題分類與身分確認\", \"office\": \"資訊暨圖書中心\", \"checks\": [\"核對申請人身分\", \"確認服務項目\"]}, {\"name\": \"服務處理\", \"office\": \"資訊暨圖書中心\", \"checks\": [\"記錄處理步驟\", \"確認服務可使用\"]}, {\"name\": \"回覆與追蹤\", \"office\": \"資訊暨圖書中心\", \"checks\": [\"回覆使用方式\", \"記錄確認結果\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"問題畫面或說明\"], \"status\": \"待補件\", \"due_date\": \"2026-10-26\", \"created_at\": \"2026-10-21 09:36:17\", \"updated_at\": \"2026-10-21 09:36:17\", \"revision\": 3, \"requirements\": [\"請補充服務項目\", \"請確認聯絡與交付方式\"], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:17\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"資訊暨圖書中心\", \"assignee\": \"\"}, {\"at\": \"2026-10-21 09:36:17\", \"actor\": \"資訊暨圖書中心示範承辦人\", \"username\": \"demo_office_library\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"資訊暨圖書中心\", \"assignee\": \"demo_office_library\"}, {\"at\": \"2026-10-21 09:36:17\", \"actor\": \"資訊暨圖書中心示範承辦人\", \"username\": \"demo_office_library\", \"action\": \"要求補件\", \"note\": \"【示範】資料尚待補充，可用申請帳號練習補件。\\n應補資料：請補充服務項目、請確認聯絡與交付方式\\n期限：2026-10-26\", \"status\": \"待補件\", \"office\": \"資訊暨圖書中心\", \"assignee\": \"demo_office_library\"}], \"files\": []}'),
(19, 1, '會計室', 'staff1', '待受理', '{\"id\": 19, \"student_id\": null, \"student_name\": \"周立威 (教務處職員)\", \"title\": \"【處室示範】會計室｜待受理：可練習分派\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"經費核銷資料檢核\", \"office\": \"會計室\", \"assignee\": \"\", \"applicant_username\": \"staff1\", \"applicant_role\": \"教職員\", \"answers\": {\"經費來源\": \"【示範】經費來源：操作練習用\", \"金額與用途\": \"【示範】金額與用途：操作練習用\"}, \"workflow\": [{\"name\": \"憑證初核\", \"office\": \"會計室\", \"checks\": [\"確認支出用途\", \"確認憑證完整\"]}, {\"name\": \"預算與科目核對\", \"office\": \"會計室\", \"checks\": [\"核對經費來源\", \"確認會計科目\"]}, {\"name\": \"核對結果登錄\", \"office\": \"會計室\", \"checks\": [\"登錄檢核結果\", \"交付後續辦理事項\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"支出說明\", \"收據或發票影本\"], \"status\": \"待受理\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:36:18\", \"updated_at\": \"2026-10-21 09:36:18\", \"revision\": 1, \"requirements\": [], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:18\", \"actor\": \"周立威 (教務處職員)\", \"username\": \"staff1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"會計室\", \"assignee\": \"\"}], \"files\": []}'),
(20, 2, '會計室', 'staff1', '處理中', '{\"id\": 20, \"student_id\": null, \"student_name\": \"周立威 (教務處職員)\", \"title\": \"【處室示範】會計室｜處理中：可逐關檢核\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"經費核銷資料檢核\", \"office\": \"會計室\", \"assignee\": \"demo_office_accounting\", \"applicant_username\": \"staff1\", \"applicant_role\": \"教職員\", \"answers\": {\"經費來源\": \"【示範】經費來源：操作練習用\", \"金額與用途\": \"【示範】金額與用途：操作練習用\"}, \"workflow\": [{\"name\": \"憑證初核\", \"office\": \"會計室\", \"checks\": [\"確認支出用途\", \"確認憑證完整\"]}, {\"name\": \"預算與科目核對\", \"office\": \"會計室\", \"checks\": [\"核對經費來源\", \"確認會計科目\"]}, {\"name\": \"核對結果登錄\", \"office\": \"會計室\", \"checks\": [\"登錄檢核結果\", \"交付後續辦理事項\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"支出說明\", \"收據或發票影本\"], \"status\": \"處理中\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:36:18\", \"updated_at\": \"2026-10-21 09:36:18\", \"revision\": 2, \"requirements\": [], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:18\", \"actor\": \"周立威 (教務處職員)\", \"username\": \"staff1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"會計室\", \"assignee\": \"\"}, {\"at\": \"2026-10-21 09:36:18\", \"actor\": \"會計室示範承辦人\", \"username\": \"demo_office_accounting\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"會計室\", \"assignee\": \"demo_office_accounting\"}], \"files\": []}'),
(21, 3, '會計室', 'staff1', '待補件', '{\"id\": 21, \"student_id\": null, \"student_name\": \"周立威 (教務處職員)\", \"title\": \"【處室示範】會計室｜待補件：可用申請帳號補交\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"經費核銷資料檢核\", \"office\": \"會計室\", \"assignee\": \"demo_office_accounting\", \"applicant_username\": \"staff1\", \"applicant_role\": \"教職員\", \"answers\": {\"經費來源\": \"【示範】經費來源：操作練習用\", \"金額與用途\": \"【示範】金額與用途：操作練習用\"}, \"workflow\": [{\"name\": \"憑證初核\", \"office\": \"會計室\", \"checks\": [\"確認支出用途\", \"確認憑證完整\"]}, {\"name\": \"預算與科目核對\", \"office\": \"會計室\", \"checks\": [\"核對經費來源\", \"確認會計科目\"]}, {\"name\": \"核對結果登錄\", \"office\": \"會計室\", \"checks\": [\"登錄檢核結果\", \"交付後續辦理事項\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"支出說明\", \"收據或發票影本\"], \"status\": \"待補件\", \"due_date\": \"2026-10-26\", \"created_at\": \"2026-10-21 09:36:18\", \"updated_at\": \"2026-10-21 09:36:18\", \"revision\": 3, \"requirements\": [\"請補充經費來源\", \"請確認聯絡與交付方式\"], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:18\", \"actor\": \"周立威 (教務處職員)\", \"username\": \"staff1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"會計室\", \"assignee\": \"\"}, {\"at\": \"2026-10-21 09:36:18\", \"actor\": \"會計室示範承辦人\", \"username\": \"demo_office_accounting\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"會計室\", \"assignee\": \"demo_office_accounting\"}, {\"at\": \"2026-10-21 09:36:18\", \"actor\": \"會計室示範承辦人\", \"username\": \"demo_office_accounting\", \"action\": \"要求補件\", \"note\": \"【示範】資料尚待補充，可用申請帳號練習補件。\\n應補資料：請補充經費來源、請確認聯絡與交付方式\\n期限：2026-10-26\", \"status\": \"待補件\", \"office\": \"會計室\", \"assignee\": \"demo_office_accounting\"}], \"files\": []}'),
(22, 1, '人事室', 'staff1', '待受理', '{\"id\": 22, \"student_id\": null, \"student_name\": \"周立威 (教務處職員)\", \"title\": \"【處室示範】人事室｜待受理：可練習分派\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"教職員在職證明申請\", \"office\": \"人事室\", \"assignee\": \"\", \"applicant_username\": \"staff1\", \"applicant_role\": \"教職員\", \"answers\": {\"申請用途\": \"【示範】申請用途：操作練習用\", \"領取方式\": \"【示範】領取方式：操作練習用\"}, \"workflow\": [{\"name\": \"人員資料確認\", \"office\": \"人事室\", \"checks\": [\"核對教職員身分\", \"確認用途\"]}, {\"name\": \"證明製發與交付\", \"office\": \"人事室\", \"checks\": [\"核對證明內容\", \"登錄交付結果\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"身分確認資料\"], \"status\": \"待受理\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:36:18\", \"updated_at\": \"2026-10-21 09:36:18\", \"revision\": 1, \"requirements\": [], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:18\", \"actor\": \"周立威 (教務處職員)\", \"username\": \"staff1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"人事室\", \"assignee\": \"\"}], \"files\": []}'),
(23, 2, '人事室', 'staff1', '處理中', '{\"id\": 23, \"student_id\": null, \"student_name\": \"周立威 (教務處職員)\", \"title\": \"【處室示範】人事室｜處理中：可逐關檢核\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"教職員在職證明申請\", \"office\": \"人事室\", \"assignee\": \"demo_office_personnel\", \"applicant_username\": \"staff1\", \"applicant_role\": \"教職員\", \"answers\": {\"申請用途\": \"【示範】申請用途：操作練習用\", \"領取方式\": \"【示範】領取方式：操作練習用\"}, \"workflow\": [{\"name\": \"人員資料確認\", \"office\": \"人事室\", \"checks\": [\"核對教職員身分\", \"確認用途\"]}, {\"name\": \"證明製發與交付\", \"office\": \"人事室\", \"checks\": [\"核對證明內容\", \"登錄交付結果\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"身分確認資料\"], \"status\": \"處理中\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:36:18\", \"updated_at\": \"2026-10-21 09:36:19\", \"revision\": 2, \"requirements\": [], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:18\", \"actor\": \"周立威 (教務處職員)\", \"username\": \"staff1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"人事室\", \"assignee\": \"\"}, {\"at\": \"2026-10-21 09:36:19\", \"actor\": \"人事室示範承辦人\", \"username\": \"demo_office_personnel\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"人事室\", \"assignee\": \"demo_office_personnel\"}], \"files\": []}'),
(24, 3, '人事室', 'staff1', '待補件', '{\"id\": 24, \"student_id\": null, \"student_name\": \"周立威 (教務處職員)\", \"title\": \"【處室示範】人事室｜待補件：可用申請帳號補交\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"教職員在職證明申請\", \"office\": \"人事室\", \"assignee\": \"demo_office_personnel\", \"applicant_username\": \"staff1\", \"applicant_role\": \"教職員\", \"answers\": {\"申請用途\": \"【示範】申請用途：操作練習用\", \"領取方式\": \"【示範】領取方式：操作練習用\"}, \"workflow\": [{\"name\": \"人員資料確認\", \"office\": \"人事室\", \"checks\": [\"核對教職員身分\", \"確認用途\"]}, {\"name\": \"證明製發與交付\", \"office\": \"人事室\", \"checks\": [\"核對證明內容\", \"登錄交付結果\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"身分確認資料\"], \"status\": \"待補件\", \"due_date\": \"2026-10-26\", \"created_at\": \"2026-10-21 09:36:19\", \"updated_at\": \"2026-10-21 09:36:19\", \"revision\": 3, \"requirements\": [\"請補充申請用途\", \"請確認聯絡與交付方式\"], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:19\", \"actor\": \"周立威 (教務處職員)\", \"username\": \"staff1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"人事室\", \"assignee\": \"\"}, {\"at\": \"2026-10-21 09:36:19\", \"actor\": \"人事室示範承辦人\", \"username\": \"demo_office_personnel\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"人事室\", \"assignee\": \"demo_office_personnel\"}, {\"at\": \"2026-10-21 09:36:19\", \"actor\": \"人事室示範承辦人\", \"username\": \"demo_office_personnel\", \"action\": \"要求補件\", \"note\": \"【示範】資料尚待補充，可用申請帳號練習補件。\\n應補資料：請補充申請用途、請確認聯絡與交付方式\\n期限：2026-10-26\", \"status\": \"待補件\", \"office\": \"人事室\", \"assignee\": \"demo_office_personnel\"}], \"files\": []}'),
(25, 1, '教學發展暨資源中心', 'student2', '待受理', '{\"id\": 25, \"student_id\": \"S112002\", \"student_name\": \"李美華\", \"title\": \"【處室示範】教學發展暨資源中心｜待受理：可練習分派\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"學習資源支援申請\", \"office\": \"教學發展暨資源中心\", \"assignee\": \"\", \"applicant_username\": \"student2\", \"applicant_role\": \"學生\", \"answers\": {\"資源需求\": \"【示範】資源需求：操作練習用\", \"使用期間\": \"【示範】使用期間：操作練習用\"}, \"workflow\": [{\"name\": \"需求確認\", \"office\": \"教學發展暨資源中心\", \"checks\": [\"確認需求與使用對象\", \"確認使用期間\"]}, {\"name\": \"資源安排\", \"office\": \"教學發展暨資源中心\", \"checks\": [\"確認可提供資源\", \"記錄安排內容\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"需求說明\"], \"status\": \"待受理\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:36:19\", \"updated_at\": \"2026-10-21 09:36:19\", \"revision\": 1, \"requirements\": [], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:19\", \"actor\": \"李美華\", \"username\": \"student2\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"教學發展暨資源中心\", \"assignee\": \"\"}], \"files\": []}'),
(26, 2, '教學發展暨資源中心', 'student1', '處理中', '{\"id\": 26, \"student_id\": \"S112001\", \"student_name\": \"王小明\", \"title\": \"【處室示範】教學發展暨資源中心｜處理中：可逐關檢核\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"學習資源支援申請\", \"office\": \"教學發展暨資源中心\", \"assignee\": \"demo_office_teaching\", \"applicant_username\": \"student1\", \"applicant_role\": \"學生\", \"answers\": {\"資源需求\": \"【示範】資源需求：操作練習用\", \"使用期間\": \"【示範】使用期間：操作練習用\"}, \"workflow\": [{\"name\": \"需求確認\", \"office\": \"教學發展暨資源中心\", \"checks\": [\"確認需求與使用對象\", \"確認使用期間\"]}, {\"name\": \"資源安排\", \"office\": \"教學發展暨資源中心\", \"checks\": [\"確認可提供資源\", \"記錄安排內容\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"需求說明\"], \"status\": \"處理中\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:36:19\", \"updated_at\": \"2026-10-21 09:36:20\", \"revision\": 2, \"requirements\": [], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:19\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"教學發展暨資源中心\", \"assignee\": \"\"}, {\"at\": \"2026-10-21 09:36:20\", \"actor\": \"教學發展暨資源中心示範承辦人\", \"username\": \"demo_office_teaching\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"教學發展暨資源中心\", \"assignee\": \"demo_office_teaching\"}], \"files\": []}'),
(27, 3, '教學發展暨資源中心', 'student1', '待補件', '{\"id\": 27, \"student_id\": \"S112001\", \"student_name\": \"王小明\", \"title\": \"【處室示範】教學發展暨資源中心｜待補件：可用申請帳號補交\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"學習資源支援申請\", \"office\": \"教學發展暨資源中心\", \"assignee\": \"demo_office_teaching\", \"applicant_username\": \"student1\", \"applicant_role\": \"學生\", \"answers\": {\"資源需求\": \"【示範】資源需求：操作練習用\", \"使用期間\": \"【示範】使用期間：操作練習用\"}, \"workflow\": [{\"name\": \"需求確認\", \"office\": \"教學發展暨資源中心\", \"checks\": [\"確認需求與使用對象\", \"確認使用期間\"]}, {\"name\": \"資源安排\", \"office\": \"教學發展暨資源中心\", \"checks\": [\"確認可提供資源\", \"記錄安排內容\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"需求說明\"], \"status\": \"待補件\", \"due_date\": \"2026-10-26\", \"created_at\": \"2026-10-21 09:36:20\", \"updated_at\": \"2026-10-21 09:36:20\", \"revision\": 3, \"requirements\": [\"請補充資源需求\", \"請確認聯絡與交付方式\"], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:20\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"教學發展暨資源中心\", \"assignee\": \"\"}, {\"at\": \"2026-10-21 09:36:20\", \"actor\": \"教學發展暨資源中心示範承辦人\", \"username\": \"demo_office_teaching\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"教學發展暨資源中心\", \"assignee\": \"demo_office_teaching\"}, {\"at\": \"2026-10-21 09:36:20\", \"actor\": \"教學發展暨資源中心示範承辦人\", \"username\": \"demo_office_teaching\", \"action\": \"要求補件\", \"note\": \"【示範】資料尚待補充，可用申請帳號練習補件。\\n應補資料：請補充資源需求、請確認聯絡與交付方式\\n期限：2026-10-26\", \"status\": \"待補件\", \"office\": \"教學發展暨資源中心\", \"assignee\": \"demo_office_teaching\"}], \"files\": []}'),
(28, 1, '招生中心', 'student2', '待受理', '{\"id\": 28, \"student_id\": \"S112002\", \"student_name\": \"李美華\", \"title\": \"【處室示範】招生中心｜待受理：可練習分派\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"招生諮詢轉介\", \"office\": \"招生中心\", \"assignee\": \"\", \"applicant_username\": \"student2\", \"applicant_role\": \"學生\", \"answers\": {\"諮詢管道\": \"【示範】諮詢管道：操作練習用\", \"想了解的入學項目\": \"【示範】想了解的入學項目：操作練習用\"}, \"workflow\": [{\"name\": \"諮詢分類\", \"office\": \"招生中心\", \"checks\": [\"確認諮詢項目\", \"確認回覆窗口\"]}, {\"name\": \"回覆與追蹤\", \"office\": \"招生中心\", \"checks\": [\"提供資訊來源\", \"記錄後續追蹤\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"諮詢內容摘要\"], \"status\": \"待受理\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:36:20\", \"updated_at\": \"2026-10-21 09:36:20\", \"revision\": 1, \"requirements\": [], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:20\", \"actor\": \"李美華\", \"username\": \"student2\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"招生中心\", \"assignee\": \"\"}], \"files\": []}'),
(29, 2, '招生中心', 'student1', '處理中', '{\"id\": 29, \"student_id\": \"S112001\", \"student_name\": \"王小明\", \"title\": \"【處室示範】招生中心｜處理中：可逐關檢核\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"招生諮詢轉介\", \"office\": \"招生中心\", \"assignee\": \"demo_office_admissions\", \"applicant_username\": \"student1\", \"applicant_role\": \"學生\", \"answers\": {\"諮詢管道\": \"【示範】諮詢管道：操作練習用\", \"想了解的入學項目\": \"【示範】想了解的入學項目：操作練習用\"}, \"workflow\": [{\"name\": \"諮詢分類\", \"office\": \"招生中心\", \"checks\": [\"確認諮詢項目\", \"確認回覆窗口\"]}, {\"name\": \"回覆與追蹤\", \"office\": \"招生中心\", \"checks\": [\"提供資訊來源\", \"記錄後續追蹤\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"諮詢內容摘要\"], \"status\": \"處理中\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:36:20\", \"updated_at\": \"2026-10-21 09:36:21\", \"revision\": 2, \"requirements\": [], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:20\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"招生中心\", \"assignee\": \"\"}, {\"at\": \"2026-10-21 09:36:21\", \"actor\": \"招生中心示範承辦人\", \"username\": \"demo_office_admissions\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"招生中心\", \"assignee\": \"demo_office_admissions\"}], \"files\": []}'),
(30, 3, '招生中心', 'student1', '待補件', '{\"id\": 30, \"student_id\": \"S112001\", \"student_name\": \"王小明\", \"title\": \"【處室示範】招生中心｜待補件：可用申請帳號補交\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"招生諮詢轉介\", \"office\": \"招生中心\", \"assignee\": \"demo_office_admissions\", \"applicant_username\": \"student1\", \"applicant_role\": \"學生\", \"answers\": {\"諮詢管道\": \"【示範】諮詢管道：操作練習用\", \"想了解的入學項目\": \"【示範】想了解的入學項目：操作練習用\"}, \"workflow\": [{\"name\": \"諮詢分類\", \"office\": \"招生中心\", \"checks\": [\"確認諮詢項目\", \"確認回覆窗口\"]}, {\"name\": \"回覆與追蹤\", \"office\": \"招生中心\", \"checks\": [\"提供資訊來源\", \"記錄後續追蹤\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"諮詢內容摘要\"], \"status\": \"待補件\", \"due_date\": \"2026-10-26\", \"created_at\": \"2026-10-21 09:36:21\", \"updated_at\": \"2026-10-21 09:36:21\", \"revision\": 3, \"requirements\": [\"請補充諮詢管道\", \"請確認聯絡與交付方式\"], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:21\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"招生中心\", \"assignee\": \"\"}, {\"at\": \"2026-10-21 09:36:21\", \"actor\": \"招生中心示範承辦人\", \"username\": \"demo_office_admissions\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"招生中心\", \"assignee\": \"demo_office_admissions\"}, {\"at\": \"2026-10-21 09:36:21\", \"actor\": \"招生中心示範承辦人\", \"username\": \"demo_office_admissions\", \"action\": \"要求補件\", \"note\": \"【示範】資料尚待補充，可用申請帳號練習補件。\\n應補資料：請補充諮詢管道、請確認聯絡與交付方式\\n期限：2026-10-26\", \"status\": \"待補件\", \"office\": \"招生中心\", \"assignee\": \"demo_office_admissions\"}], \"files\": []}'),
(31, 1, '體育室', 'student2', '待受理', '{\"id\": 31, \"student_id\": \"S112002\", \"student_name\": \"李美華\", \"title\": \"【處室示範】體育室｜待受理：可練習分派\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"運動場地使用申請\", \"office\": \"體育室\", \"assignee\": \"\", \"applicant_username\": \"student2\", \"applicant_role\": \"學生\", \"answers\": {\"使用場地\": \"【示範】使用場地：操作練習用\", \"日期與時段\": \"【示範】日期與時段：操作練習用\", \"活動內容\": \"【示範】活動內容：操作練習用\"}, \"workflow\": [{\"name\": \"場地與時段確認\", \"office\": \"體育室\", \"checks\": [\"確認場地時段\", \"確認使用內容\"]}, {\"name\": \"使用安排確認\", \"office\": \"體育室\", \"checks\": [\"告知使用須知\", \"登錄使用安排\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"活動說明\"], \"status\": \"待受理\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:36:21\", \"updated_at\": \"2026-10-21 09:36:21\", \"revision\": 1, \"requirements\": [], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:21\", \"actor\": \"李美華\", \"username\": \"student2\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"體育室\", \"assignee\": \"\"}], \"files\": []}'),
(32, 2, '體育室', 'student1', '處理中', '{\"id\": 32, \"student_id\": \"S112001\", \"student_name\": \"王小明\", \"title\": \"【處室示範】體育室｜處理中：可逐關檢核\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"運動場地使用申請\", \"office\": \"體育室\", \"assignee\": \"demo_office_sports\", \"applicant_username\": \"student1\", \"applicant_role\": \"學生\", \"answers\": {\"使用場地\": \"【示範】使用場地：操作練習用\", \"日期與時段\": \"【示範】日期與時段：操作練習用\", \"活動內容\": \"【示範】活動內容：操作練習用\"}, \"workflow\": [{\"name\": \"場地與時段確認\", \"office\": \"體育室\", \"checks\": [\"確認場地時段\", \"確認使用內容\"]}, {\"name\": \"使用安排確認\", \"office\": \"體育室\", \"checks\": [\"告知使用須知\", \"登錄使用安排\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"活動說明\"], \"status\": \"處理中\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:36:21\", \"updated_at\": \"2026-10-21 09:36:21\", \"revision\": 2, \"requirements\": [], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:21\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"體育室\", \"assignee\": \"\"}, {\"at\": \"2026-10-21 09:36:21\", \"actor\": \"體育室示範承辦人\", \"username\": \"demo_office_sports\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"體育室\", \"assignee\": \"demo_office_sports\"}], \"files\": []}'),
(33, 3, '體育室', 'student1', '待補件', '{\"id\": 33, \"student_id\": \"S112001\", \"student_name\": \"王小明\", \"title\": \"【處室示範】體育室｜待補件：可用申請帳號補交\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"運動場地使用申請\", \"office\": \"體育室\", \"assignee\": \"demo_office_sports\", \"applicant_username\": \"student1\", \"applicant_role\": \"學生\", \"answers\": {\"使用場地\": \"【示範】使用場地：操作練習用\", \"日期與時段\": \"【示範】日期與時段：操作練習用\", \"活動內容\": \"【示範】活動內容：操作練習用\"}, \"workflow\": [{\"name\": \"場地與時段確認\", \"office\": \"體育室\", \"checks\": [\"確認場地時段\", \"確認使用內容\"]}, {\"name\": \"使用安排確認\", \"office\": \"體育室\", \"checks\": [\"告知使用須知\", \"登錄使用安排\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"活動說明\"], \"status\": \"待補件\", \"due_date\": \"2026-10-26\", \"created_at\": \"2026-10-21 09:36:21\", \"updated_at\": \"2026-10-21 09:36:21\", \"revision\": 3, \"requirements\": [\"請補充使用場地\", \"請確認聯絡與交付方式\"], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:21\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"體育室\", \"assignee\": \"\"}, {\"at\": \"2026-10-21 09:36:21\", \"actor\": \"體育室示範承辦人\", \"username\": \"demo_office_sports\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"體育室\", \"assignee\": \"demo_office_sports\"}, {\"at\": \"2026-10-21 09:36:21\", \"actor\": \"體育室示範承辦人\", \"username\": \"demo_office_sports\", \"action\": \"要求補件\", \"note\": \"【示範】資料尚待補充，可用申請帳號練習補件。\\n應補資料：請補充使用場地、請確認聯絡與交付方式\\n期限：2026-10-26\", \"status\": \"待補件\", \"office\": \"體育室\", \"assignee\": \"demo_office_sports\"}], \"files\": []}'),
(34, 1, '校務研究辦公室', 'staff1', '待受理', '{\"id\": 34, \"student_id\": null, \"student_name\": \"周立威 (教務處職員)\", \"title\": \"【處室示範】校務研究辦公室｜待受理：可練習分派\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"校務統計資料需求\", \"office\": \"校務研究辦公室\", \"assignee\": \"\", \"applicant_username\": \"staff1\", \"applicant_role\": \"教職員\", \"answers\": {\"資料用途\": \"【示範】資料用途：操作練習用\", \"統計範圍\": \"【示範】統計範圍：操作練習用\"}, \"workflow\": [{\"name\": \"需求與範圍確認\", \"office\": \"校務研究辦公室\", \"checks\": [\"確認資料用途\", \"確認可提供範圍\"]}, {\"name\": \"資料彙整\", \"office\": \"校務研究辦公室\", \"checks\": [\"檢查統計口徑\", \"移除可識別資料\"]}, {\"name\": \"結果交付\", \"office\": \"校務研究辦公室\", \"checks\": [\"確認提供內容\", \"登錄交付紀錄\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"需求與使用範圍說明\"], \"status\": \"待受理\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:36:21\", \"updated_at\": \"2026-10-21 09:36:21\", \"revision\": 1, \"requirements\": [], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:21\", \"actor\": \"周立威 (教務處職員)\", \"username\": \"staff1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"校務研究辦公室\", \"assignee\": \"\"}], \"files\": []}'),
(35, 2, '校務研究辦公室', 'staff1', '處理中', '{\"id\": 35, \"student_id\": null, \"student_name\": \"周立威 (教務處職員)\", \"title\": \"【處室示範】校務研究辦公室｜處理中：可逐關檢核\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"校務統計資料需求\", \"office\": \"校務研究辦公室\", \"assignee\": \"demo_office_institutional\", \"applicant_username\": \"staff1\", \"applicant_role\": \"教職員\", \"answers\": {\"資料用途\": \"【示範】資料用途：操作練習用\", \"統計範圍\": \"【示範】統計範圍：操作練習用\"}, \"workflow\": [{\"name\": \"需求與範圍確認\", \"office\": \"校務研究辦公室\", \"checks\": [\"確認資料用途\", \"確認可提供範圍\"]}, {\"name\": \"資料彙整\", \"office\": \"校務研究辦公室\", \"checks\": [\"檢查統計口徑\", \"移除可識別資料\"]}, {\"name\": \"結果交付\", \"office\": \"校務研究辦公室\", \"checks\": [\"確認提供內容\", \"登錄交付紀錄\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"需求與使用範圍說明\"], \"status\": \"處理中\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:36:21\", \"updated_at\": \"2026-10-21 09:36:22\", \"revision\": 2, \"requirements\": [], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:21\", \"actor\": \"周立威 (教務處職員)\", \"username\": \"staff1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"校務研究辦公室\", \"assignee\": \"\"}, {\"at\": \"2026-10-21 09:36:22\", \"actor\": \"校務研究辦公室示範承辦人\", \"username\": \"demo_office_institutional\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"校務研究辦公室\", \"assignee\": \"demo_office_institutional\"}], \"files\": []}');
INSERT INTO `admin_cases` (`id`, `revision`, `office`, `applicant_username`, `status`, `payload_json`) VALUES
(36, 3, '校務研究辦公室', 'staff1', '待補件', '{\"id\": 36, \"student_id\": null, \"student_name\": \"周立威 (教務處職員)\", \"title\": \"【處室示範】校務研究辦公室｜待補件：可用申請帳號補交\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"校務統計資料需求\", \"office\": \"校務研究辦公室\", \"assignee\": \"demo_office_institutional\", \"applicant_username\": \"staff1\", \"applicant_role\": \"教職員\", \"answers\": {\"資料用途\": \"【示範】資料用途：操作練習用\", \"統計範圍\": \"【示範】統計範圍：操作練習用\"}, \"workflow\": [{\"name\": \"需求與範圍確認\", \"office\": \"校務研究辦公室\", \"checks\": [\"確認資料用途\", \"確認可提供範圍\"]}, {\"name\": \"資料彙整\", \"office\": \"校務研究辦公室\", \"checks\": [\"檢查統計口徑\", \"移除可識別資料\"]}, {\"name\": \"結果交付\", \"office\": \"校務研究辦公室\", \"checks\": [\"確認提供內容\", \"登錄交付紀錄\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"需求與使用範圍說明\"], \"status\": \"待補件\", \"due_date\": \"2026-10-26\", \"created_at\": \"2026-10-21 09:36:22\", \"updated_at\": \"2026-10-21 09:36:22\", \"revision\": 3, \"requirements\": [\"請補充資料用途\", \"請確認聯絡與交付方式\"], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:22\", \"actor\": \"周立威 (教務處職員)\", \"username\": \"staff1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"校務研究辦公室\", \"assignee\": \"\"}, {\"at\": \"2026-10-21 09:36:22\", \"actor\": \"校務研究辦公室示範承辦人\", \"username\": \"demo_office_institutional\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"校務研究辦公室\", \"assignee\": \"demo_office_institutional\"}, {\"at\": \"2026-10-21 09:36:22\", \"actor\": \"校務研究辦公室示範承辦人\", \"username\": \"demo_office_institutional\", \"action\": \"要求補件\", \"note\": \"【示範】資料尚待補充，可用申請帳號練習補件。\\n應補資料：請補充資料用途、請確認聯絡與交付方式\\n期限：2026-10-26\", \"status\": \"待補件\", \"office\": \"校務研究辦公室\", \"assignee\": \"demo_office_institutional\"}], \"files\": []}'),
(37, 1, '國際暨兩岸事務處', 'student2', '待受理', '{\"id\": 37, \"student_id\": \"S112002\", \"student_name\": \"李美華\", \"title\": \"【處室示範】國際暨兩岸事務處｜待受理：可練習分派\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"交流活動諮詢申請\", \"office\": \"國際暨兩岸事務處\", \"assignee\": \"\", \"applicant_username\": \"student2\", \"applicant_role\": \"學生\", \"answers\": {\"交流項目\": \"【示範】交流項目：操作練習用\", \"預計參與期間\": \"【示範】預計參與期間：操作練習用\"}, \"workflow\": [{\"name\": \"交流需求確認\", \"office\": \"國際暨兩岸事務處\", \"checks\": [\"確認交流項目\", \"確認參與條件\"]}, {\"name\": \"文件檢核\", \"office\": \"國際暨兩岸事務處\", \"checks\": [\"確認所需資料\", \"整理補充事項\"]}, {\"name\": \"回覆與安排\", \"office\": \"國際暨兩岸事務處\", \"checks\": [\"提供安排說明\", \"記錄回覆結果\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"參與規劃\"], \"status\": \"待受理\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:36:22\", \"updated_at\": \"2026-10-21 09:36:22\", \"revision\": 1, \"requirements\": [], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:22\", \"actor\": \"李美華\", \"username\": \"student2\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"國際暨兩岸事務處\", \"assignee\": \"\"}], \"files\": []}'),
(38, 2, '國際暨兩岸事務處', 'student1', '處理中', '{\"id\": 38, \"student_id\": \"S112001\", \"student_name\": \"王小明\", \"title\": \"【處室示範】國際暨兩岸事務處｜處理中：可逐關檢核\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"交流活動諮詢申請\", \"office\": \"國際暨兩岸事務處\", \"assignee\": \"demo_office_international\", \"applicant_username\": \"student1\", \"applicant_role\": \"學生\", \"answers\": {\"交流項目\": \"【示範】交流項目：操作練習用\", \"預計參與期間\": \"【示範】預計參與期間：操作練習用\"}, \"workflow\": [{\"name\": \"交流需求確認\", \"office\": \"國際暨兩岸事務處\", \"checks\": [\"確認交流項目\", \"確認參與條件\"]}, {\"name\": \"文件檢核\", \"office\": \"國際暨兩岸事務處\", \"checks\": [\"確認所需資料\", \"整理補充事項\"]}, {\"name\": \"回覆與安排\", \"office\": \"國際暨兩岸事務處\", \"checks\": [\"提供安排說明\", \"記錄回覆結果\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"參與規劃\"], \"status\": \"處理中\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:36:22\", \"updated_at\": \"2026-10-21 09:36:22\", \"revision\": 2, \"requirements\": [], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:22\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"國際暨兩岸事務處\", \"assignee\": \"\"}, {\"at\": \"2026-10-21 09:36:22\", \"actor\": \"國際暨兩岸事務處示範承辦人\", \"username\": \"demo_office_international\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"國際暨兩岸事務處\", \"assignee\": \"demo_office_international\"}], \"files\": []}'),
(39, 3, '國際暨兩岸事務處', 'student1', '待補件', '{\"id\": 39, \"student_id\": \"S112001\", \"student_name\": \"王小明\", \"title\": \"【處室示範】國際暨兩岸事務處｜待補件：可用申請帳號補交\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"交流活動諮詢申請\", \"office\": \"國際暨兩岸事務處\", \"assignee\": \"demo_office_international\", \"applicant_username\": \"student1\", \"applicant_role\": \"學生\", \"answers\": {\"交流項目\": \"【示範】交流項目：操作練習用\", \"預計參與期間\": \"【示範】預計參與期間：操作練習用\"}, \"workflow\": [{\"name\": \"交流需求確認\", \"office\": \"國際暨兩岸事務處\", \"checks\": [\"確認交流項目\", \"確認參與條件\"]}, {\"name\": \"文件檢核\", \"office\": \"國際暨兩岸事務處\", \"checks\": [\"確認所需資料\", \"整理補充事項\"]}, {\"name\": \"回覆與安排\", \"office\": \"國際暨兩岸事務處\", \"checks\": [\"提供安排說明\", \"記錄回覆結果\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"參與規劃\"], \"status\": \"待補件\", \"due_date\": \"2026-10-26\", \"created_at\": \"2026-10-21 09:36:22\", \"updated_at\": \"2026-10-21 09:36:22\", \"revision\": 3, \"requirements\": [\"請補充交流項目\", \"請確認聯絡與交付方式\"], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:22\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"國際暨兩岸事務處\", \"assignee\": \"\"}, {\"at\": \"2026-10-21 09:36:22\", \"actor\": \"國際暨兩岸事務處示範承辦人\", \"username\": \"demo_office_international\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"國際暨兩岸事務處\", \"assignee\": \"demo_office_international\"}, {\"at\": \"2026-10-21 09:36:22\", \"actor\": \"國際暨兩岸事務處示範承辦人\", \"username\": \"demo_office_international\", \"action\": \"要求補件\", \"note\": \"【示範】資料尚待補充，可用申請帳號練習補件。\\n應補資料：請補充交流項目、請確認聯絡與交付方式\\n期限：2026-10-26\", \"status\": \"待補件\", \"office\": \"國際暨兩岸事務處\", \"assignee\": \"demo_office_international\"}], \"files\": []}'),
(40, 1, '高教深耕辦公室', 'staff1', '待受理', '{\"id\": 40, \"student_id\": null, \"student_name\": \"周立威 (教務處職員)\", \"title\": \"【處室示範】高教深耕辦公室｜待受理：可練習分派\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"計畫活動資料檢核\", \"office\": \"高教深耕辦公室\", \"assignee\": \"\", \"applicant_username\": \"staff1\", \"applicant_role\": \"教職員\", \"answers\": {\"計畫名稱\": \"【示範】計畫名稱：操作練習用\", \"活動內容\": \"【示範】活動內容：操作練習用\"}, \"workflow\": [{\"name\": \"計畫對應確認\", \"office\": \"高教深耕辦公室\", \"checks\": [\"確認計畫項目\", \"確認活動目標\"]}, {\"name\": \"成果資料檢核\", \"office\": \"高教深耕辦公室\", \"checks\": [\"核對成果資料\", \"記錄待補事項\"]}, {\"name\": \"結果彙整\", \"office\": \"高教深耕辦公室\", \"checks\": [\"確認資料完整\", \"登錄彙整結果\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"活動計畫\", \"預期成果說明\"], \"status\": \"待受理\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:36:22\", \"updated_at\": \"2026-10-21 09:36:22\", \"revision\": 1, \"requirements\": [], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:22\", \"actor\": \"周立威 (教務處職員)\", \"username\": \"staff1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"高教深耕辦公室\", \"assignee\": \"\"}], \"files\": []}'),
(41, 2, '高教深耕辦公室', 'staff1', '處理中', '{\"id\": 41, \"student_id\": null, \"student_name\": \"周立威 (教務處職員)\", \"title\": \"【處室示範】高教深耕辦公室｜處理中：可逐關檢核\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"計畫活動資料檢核\", \"office\": \"高教深耕辦公室\", \"assignee\": \"demo_office_highered\", \"applicant_username\": \"staff1\", \"applicant_role\": \"教職員\", \"answers\": {\"計畫名稱\": \"【示範】計畫名稱：操作練習用\", \"活動內容\": \"【示範】活動內容：操作練習用\"}, \"workflow\": [{\"name\": \"計畫對應確認\", \"office\": \"高教深耕辦公室\", \"checks\": [\"確認計畫項目\", \"確認活動目標\"]}, {\"name\": \"成果資料檢核\", \"office\": \"高教深耕辦公室\", \"checks\": [\"核對成果資料\", \"記錄待補事項\"]}, {\"name\": \"結果彙整\", \"office\": \"高教深耕辦公室\", \"checks\": [\"確認資料完整\", \"登錄彙整結果\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"活動計畫\", \"預期成果說明\"], \"status\": \"處理中\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:36:22\", \"updated_at\": \"2026-10-21 09:36:23\", \"revision\": 2, \"requirements\": [], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:22\", \"actor\": \"周立威 (教務處職員)\", \"username\": \"staff1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"高教深耕辦公室\", \"assignee\": \"\"}, {\"at\": \"2026-10-21 09:36:23\", \"actor\": \"高教深耕辦公室示範承辦人\", \"username\": \"demo_office_highered\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"高教深耕辦公室\", \"assignee\": \"demo_office_highered\"}], \"files\": []}'),
(42, 3, '高教深耕辦公室', 'staff1', '待補件', '{\"id\": 42, \"student_id\": null, \"student_name\": \"周立威 (教務處職員)\", \"title\": \"【處室示範】高教深耕辦公室｜待補件：可用申請帳號補交\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"計畫活動資料檢核\", \"office\": \"高教深耕辦公室\", \"assignee\": \"demo_office_highered\", \"applicant_username\": \"staff1\", \"applicant_role\": \"教職員\", \"answers\": {\"計畫名稱\": \"【示範】計畫名稱：操作練習用\", \"活動內容\": \"【示範】活動內容：操作練習用\"}, \"workflow\": [{\"name\": \"計畫對應確認\", \"office\": \"高教深耕辦公室\", \"checks\": [\"確認計畫項目\", \"確認活動目標\"]}, {\"name\": \"成果資料檢核\", \"office\": \"高教深耕辦公室\", \"checks\": [\"核對成果資料\", \"記錄待補事項\"]}, {\"name\": \"結果彙整\", \"office\": \"高教深耕辦公室\", \"checks\": [\"確認資料完整\", \"登錄彙整結果\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"活動計畫\", \"預期成果說明\"], \"status\": \"待補件\", \"due_date\": \"2026-10-26\", \"created_at\": \"2026-10-21 09:36:23\", \"updated_at\": \"2026-10-21 09:36:23\", \"revision\": 3, \"requirements\": [\"請補充計畫名稱\", \"請確認聯絡與交付方式\"], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:23\", \"actor\": \"周立威 (教務處職員)\", \"username\": \"staff1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"高教深耕辦公室\", \"assignee\": \"\"}, {\"at\": \"2026-10-21 09:36:23\", \"actor\": \"高教深耕辦公室示範承辦人\", \"username\": \"demo_office_highered\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"高教深耕辦公室\", \"assignee\": \"demo_office_highered\"}, {\"at\": \"2026-10-21 09:36:23\", \"actor\": \"高教深耕辦公室示範承辦人\", \"username\": \"demo_office_highered\", \"action\": \"要求補件\", \"note\": \"【示範】資料尚待補充，可用申請帳號練習補件。\\n應補資料：請補充計畫名稱、請確認聯絡與交付方式\\n期限：2026-10-26\", \"status\": \"待補件\", \"office\": \"高教深耕辦公室\", \"assignee\": \"demo_office_highered\"}], \"files\": []}'),
(43, 1, '推廣教育中心', 'student2', '待受理', '{\"id\": 43, \"student_id\": \"S112002\", \"student_name\": \"李美華\", \"title\": \"【處室示範】推廣教育中心｜待受理：可練習分派\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"推廣課程諮詢\", \"office\": \"推廣教育中心\", \"assignee\": \"\", \"applicant_username\": \"student2\", \"applicant_role\": \"學生\", \"answers\": {\"課程主題\": \"【示範】課程主題：操作練習用\", \"預計參加時段\": \"【示範】預計參加時段：操作練習用\"}, \"workflow\": [{\"name\": \"課程需求確認\", \"office\": \"推廣教育中心\", \"checks\": [\"確認課程主題\", \"確認參與時段\"]}, {\"name\": \"開課資訊回覆\", \"office\": \"推廣教育中心\", \"checks\": [\"確認可提供資訊\", \"登錄回覆結果\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"課程需求說明\"], \"status\": \"待受理\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:36:23\", \"updated_at\": \"2026-10-21 09:36:23\", \"revision\": 1, \"requirements\": [], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:23\", \"actor\": \"李美華\", \"username\": \"student2\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"推廣教育中心\", \"assignee\": \"\"}], \"files\": []}'),
(44, 2, '推廣教育中心', 'student1', '處理中', '{\"id\": 44, \"student_id\": \"S112001\", \"student_name\": \"王小明\", \"title\": \"【處室示範】推廣教育中心｜處理中：可逐關檢核\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"推廣課程諮詢\", \"office\": \"推廣教育中心\", \"assignee\": \"demo_office_extension\", \"applicant_username\": \"student1\", \"applicant_role\": \"學生\", \"answers\": {\"課程主題\": \"【示範】課程主題：操作練習用\", \"預計參加時段\": \"【示範】預計參加時段：操作練習用\"}, \"workflow\": [{\"name\": \"課程需求確認\", \"office\": \"推廣教育中心\", \"checks\": [\"確認課程主題\", \"確認參與時段\"]}, {\"name\": \"開課資訊回覆\", \"office\": \"推廣教育中心\", \"checks\": [\"確認可提供資訊\", \"登錄回覆結果\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"課程需求說明\"], \"status\": \"處理中\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:36:23\", \"updated_at\": \"2026-10-21 09:36:23\", \"revision\": 2, \"requirements\": [], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:23\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"推廣教育中心\", \"assignee\": \"\"}, {\"at\": \"2026-10-21 09:36:23\", \"actor\": \"推廣教育中心示範承辦人\", \"username\": \"demo_office_extension\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"推廣教育中心\", \"assignee\": \"demo_office_extension\"}], \"files\": []}'),
(45, 3, '推廣教育中心', 'student1', '待補件', '{\"id\": 45, \"student_id\": \"S112001\", \"student_name\": \"王小明\", \"title\": \"【處室示範】推廣教育中心｜待補件：可用申請帳號補交\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"推廣課程諮詢\", \"office\": \"推廣教育中心\", \"assignee\": \"demo_office_extension\", \"applicant_username\": \"student1\", \"applicant_role\": \"學生\", \"answers\": {\"課程主題\": \"【示範】課程主題：操作練習用\", \"預計參加時段\": \"【示範】預計參加時段：操作練習用\"}, \"workflow\": [{\"name\": \"課程需求確認\", \"office\": \"推廣教育中心\", \"checks\": [\"確認課程主題\", \"確認參與時段\"]}, {\"name\": \"開課資訊回覆\", \"office\": \"推廣教育中心\", \"checks\": [\"確認可提供資訊\", \"登錄回覆結果\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"課程需求說明\"], \"status\": \"待補件\", \"due_date\": \"2026-10-26\", \"created_at\": \"2026-10-21 09:36:23\", \"updated_at\": \"2026-10-21 09:36:23\", \"revision\": 3, \"requirements\": [\"請補充課程主題\", \"請確認聯絡與交付方式\"], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:23\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"推廣教育中心\", \"assignee\": \"\"}, {\"at\": \"2026-10-21 09:36:23\", \"actor\": \"推廣教育中心示範承辦人\", \"username\": \"demo_office_extension\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"推廣教育中心\", \"assignee\": \"demo_office_extension\"}, {\"at\": \"2026-10-21 09:36:23\", \"actor\": \"推廣教育中心示範承辦人\", \"username\": \"demo_office_extension\", \"action\": \"要求補件\", \"note\": \"【示範】資料尚待補充，可用申請帳號練習補件。\\n應補資料：請補充課程主題、請確認聯絡與交付方式\\n期限：2026-10-26\", \"status\": \"待補件\", \"office\": \"推廣教育中心\", \"assignee\": \"demo_office_extension\"}], \"files\": []}'),
(46, 4, '教務處', 'student1', '重新送審', '{\"id\": 46, \"student_id\": \"S112001\", \"student_name\": \"王小明\", \"title\": \"【處室示範】教務處｜重新送審：可再次受理\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"學籍證明申請\", \"office\": \"教務處\", \"assignee\": \"demo_office_academic\", \"applicant_username\": \"student1\", \"applicant_role\": \"學生\", \"answers\": {\"證明用途\": \"【示範】證明用途：操作練習用\", \"申請份數\": \"【示範】申請份數：操作練習用\"}, \"workflow\": [{\"name\": \"學籍資料核對\", \"office\": \"教務處\", \"checks\": [\"核對在學身分\", \"確認申請用途\"]}, {\"name\": \"證明製發\", \"office\": \"教務處\", \"checks\": [\"確認證明內容\", \"記錄交付方式\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"身分驗證資料\"], \"status\": \"重新送審\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:36:23\", \"updated_at\": \"2026-10-21 09:36:23\", \"revision\": 4, \"requirements\": [\"請補充證明用途\", \"請確認聯絡與交付方式\"], \"supplements\": [{\"at\": \"2026-10-21 09:36:23\", \"note\": \"【示範】已補充申請用途與聯絡方式，請重新審查。\", \"checked\": [\"請補充證明用途\", \"請確認聯絡與交付方式\"], \"files\": []}], \"history\": [{\"at\": \"2026-10-21 09:36:23\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"教務處\", \"assignee\": \"\"}, {\"at\": \"2026-10-21 09:36:23\", \"actor\": \"教務處示範承辦人\", \"username\": \"demo_office_academic\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"教務處\", \"assignee\": \"demo_office_academic\"}, {\"at\": \"2026-10-21 09:36:23\", \"actor\": \"教務處示範承辦人\", \"username\": \"demo_office_academic\", \"action\": \"要求補件\", \"note\": \"【示範】資料尚待補充，可用申請帳號練習補件。\\n應補資料：請補充證明用途、請確認聯絡與交付方式\\n期限：2026-10-26\", \"status\": \"待補件\", \"office\": \"教務處\", \"assignee\": \"demo_office_academic\"}, {\"at\": \"2026-10-21 09:36:23\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"補件重新送審\", \"note\": \"【示範】已補充申請用途與聯絡方式，請重新審查。\", \"status\": \"重新送審\", \"office\": \"教務處\", \"assignee\": \"demo_office_academic\"}], \"files\": []}'),
(47, 5, '教務處', 'student1', '已完成', '{\"id\": 47, \"student_id\": \"S112001\", \"student_name\": \"王小明\", \"title\": \"【處室示範】教務處｜已完成：可查看全程紀錄\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"學籍證明申請\", \"office\": \"教務處\", \"assignee\": \"demo_office_academic\", \"applicant_username\": \"student1\", \"applicant_role\": \"學生\", \"answers\": {\"證明用途\": \"【示範】證明用途：操作練習用\", \"申請份數\": \"【示範】申請份數：操作練習用\"}, \"workflow\": [{\"name\": \"學籍資料核對\", \"office\": \"教務處\", \"checks\": [\"核對在學身分\", \"確認申請用途\"]}, {\"name\": \"證明製發\", \"office\": \"教務處\", \"checks\": [\"確認證明內容\", \"記錄交付方式\"]}], \"workflow_index\": 1, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"身分驗證資料\"], \"status\": \"已完成\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:36:23\", \"updated_at\": \"2026-10-21 09:36:24\", \"revision\": 5, \"requirements\": [], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:23\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"教務處\", \"assignee\": \"\"}, {\"at\": \"2026-10-21 09:36:23\", \"actor\": \"教務處示範承辦人\", \"username\": \"demo_office_academic\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"教務處\", \"assignee\": \"demo_office_academic\"}, {\"at\": \"2026-10-21 09:36:24\", \"actor\": \"教務處示範承辦人\", \"username\": \"demo_office_academic\", \"action\": \"完成步驟：學籍資料核對\", \"note\": \"【示範】本步驟檢核完成。\\n下一步：證明製發（教務處）\", \"status\": \"待受理\", \"office\": \"教務處\", \"assignee\": \"\"}, {\"at\": \"2026-10-21 09:36:24\", \"actor\": \"教務處示範承辦人\", \"username\": \"demo_office_academic\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"教務處\", \"assignee\": \"demo_office_academic\"}, {\"at\": \"2026-10-21 09:36:24\", \"actor\": \"教務處示範承辦人\", \"username\": \"demo_office_academic\", \"action\": \"完成案件\", \"note\": \"【示範】全部步驟已完成，展示結案與完整紀錄。\", \"status\": \"已完成\", \"office\": \"教務處\", \"assignee\": \"demo_office_academic\"}], \"files\": []}'),
(48, 3, '教務處', 'student1', '已退件', '{\"id\": 48, \"student_id\": \"S112001\", \"student_name\": \"王小明\", \"title\": \"【處室示範】教務處｜已退件：可查看原因\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"學籍證明申請\", \"office\": \"教務處\", \"assignee\": \"demo_office_academic\", \"applicant_username\": \"student1\", \"applicant_role\": \"學生\", \"answers\": {\"證明用途\": \"【示範】證明用途：操作練習用\", \"申請份數\": \"【示範】申請份數：操作練習用\"}, \"workflow\": [{\"name\": \"學籍資料核對\", \"office\": \"教務處\", \"checks\": [\"核對在學身分\", \"確認申請用途\"]}, {\"name\": \"證明製發\", \"office\": \"教務處\", \"checks\": [\"確認證明內容\", \"記錄交付方式\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"身分驗證資料\"], \"status\": \"已退件\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:36:24\", \"updated_at\": \"2026-10-21 09:36:24\", \"revision\": 3, \"requirements\": [], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:24\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"教務處\", \"assignee\": \"\"}, {\"at\": \"2026-10-21 09:36:24\", \"actor\": \"教務處示範承辦人\", \"username\": \"demo_office_academic\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"教務處\", \"assignee\": \"demo_office_academic\"}, {\"at\": \"2026-10-21 09:36:24\", \"actor\": \"教務處示範承辦人\", \"username\": \"demo_office_academic\", \"action\": \"退件結案\", \"note\": \"【示範】展示資料不適用時的退件結案，不代表真實資格判斷。\", \"status\": \"已退件\", \"office\": \"教務處\", \"assignee\": \"demo_office_academic\"}], \"files\": []}'),
(49, 2, '資訊暨圖書中心', 'student1', '待受理', '{\"id\": 49, \"student_id\": \"S112001\", \"student_name\": \"王小明\", \"title\": \"【處室示範】資訊暨圖書中心｜已逾期：可練習催辦篩選\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"校園帳號與資源服務\", \"office\": \"資訊暨圖書中心\", \"assignee\": \"\", \"applicant_username\": \"student1\", \"applicant_role\": \"學生\", \"answers\": {\"服務項目\": \"【示範】服務項目：操作練習用\", \"使用情境\": \"【示範】使用情境：操作練習用\"}, \"workflow\": [{\"name\": \"問題分類與身分確認\", \"office\": \"資訊暨圖書中心\", \"checks\": [\"核對申請人身分\", \"確認服務項目\"]}, {\"name\": \"服務處理\", \"office\": \"資訊暨圖書中心\", \"checks\": [\"記錄處理步驟\", \"確認服務可使用\"]}, {\"name\": \"回覆與追蹤\", \"office\": \"資訊暨圖書中心\", \"checks\": [\"回覆使用方式\", \"記錄確認結果\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"問題畫面或說明\"], \"status\": \"待受理\", \"due_date\": \"2026-10-20\", \"created_at\": \"2026-10-21 09:36:24\", \"updated_at\": \"2026-10-21 09:36:24\", \"revision\": 2, \"requirements\": [], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:24\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"資訊暨圖書中心\", \"assignee\": \"\"}, {\"at\": \"2026-10-21 09:36:24\", \"actor\": \"處室示範建立工具\", \"username\": \"admin\", \"action\": \"設定示範逾期日期\", \"note\": \"僅此新建示範案件設定為昨天到期，供篩選練習。\", \"status\": \"待受理\", \"office\": \"資訊暨圖書中心\", \"assignee\": \"\"}], \"files\": []}'),
(50, 8, '總務處', 'student1', '已完成', '{\"id\": 50, \"student_id\": \"S112001\", \"student_name\": \"王小明\", \"title\": \"【瀏覽器驗收】總務處逐關辦理與補件\", \"detail\": \"虛構測試，驗證總務處獨立流程與學生補件。\", \"kind\": \"設備報修申請\", \"office\": \"總務處\", \"assignee\": \"demo_office_general\", \"applicant_username\": \"student1\", \"applicant_role\": \"學生\", \"answers\": {\"設備位置\": \"示範教室 A301\", \"故障情形\": \"虛構投影設備問題，供操作驗收\"}, \"workflow\": [{\"name\": \"報修受理與派工\", \"office\": \"總務處\", \"checks\": [\"確認故障位置\", \"安排處理人員\"]}, {\"name\": \"修繕與驗收\", \"office\": \"總務處\", \"checks\": [\"記錄處理情形\", \"確認設備恢復狀態\"]}], \"workflow_index\": 1, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"故障照片（可於補件時補交）\"], \"status\": \"已完成\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:37:29\", \"updated_at\": \"2026-10-21 09:38:11\", \"revision\": 8, \"requirements\": [\"請補充故障發生時間\"], \"supplements\": [{\"at\": \"2026-10-21 09:37:59\", \"note\": \"【瀏覽器驗收】故障發生於示範日期上午，已補充。\", \"checked\": [\"請補充故障發生時間\"], \"files\": []}], \"history\": [{\"at\": \"2026-10-21 09:37:29\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"總務處\", \"assignee\": \"\"}, {\"at\": \"2026-10-21 09:37:45\", \"actor\": \"總務處示範承辦人\", \"username\": \"demo_office_general\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"總務處\", \"assignee\": \"demo_office_general\"}, {\"at\": \"2026-10-21 09:37:46\", \"actor\": \"總務處示範承辦人\", \"username\": \"demo_office_general\", \"action\": \"要求補件\", \"note\": \"【瀏覽器驗收】請補充問題發生時間，便於派工。\\n應補資料：請補充故障發生時間\\n期限：2026-10-28\", \"status\": \"待補件\", \"office\": \"總務處\", \"assignee\": \"demo_office_general\"}, {\"at\": \"2026-10-21 09:37:59\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"補件重新送審\", \"note\": \"【瀏覽器驗收】故障發生於示範日期上午，已補充。\", \"status\": \"重新送審\", \"office\": \"總務處\", \"assignee\": \"demo_office_general\"}, {\"at\": \"2026-10-21 09:38:01\", \"actor\": \"總務處示範承辦人\", \"username\": \"demo_office_general\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"總務處\", \"assignee\": \"demo_office_general\"}, {\"at\": \"2026-10-21 09:38:09\", \"actor\": \"總務處示範承辦人\", \"username\": \"demo_office_general\", \"action\": \"完成步驟：報修受理與派工\", \"note\": \"【瀏覽器驗收】第一階段派工資料確認。\\n下一步：修繕與驗收（總務處）\", \"status\": \"待受理\", \"office\": \"總務處\", \"assignee\": \"\"}, {\"at\": \"2026-10-21 09:38:10\", \"actor\": \"總務處示範承辦人\", \"username\": \"demo_office_general\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"總務處\", \"assignee\": \"demo_office_general\"}, {\"at\": \"2026-10-21 09:38:11\", \"actor\": \"總務處示範承辦人\", \"username\": \"demo_office_general\", \"action\": \"完成案件\", \"note\": \"【瀏覽器驗收】修繕與驗收檢核完成，示範全流程結案。\", \"status\": \"已完成\", \"office\": \"總務處\", \"assignee\": \"demo_office_general\"}], \"files\": []}'),
(51, 1, '學生事務處／住宿管理', 'student1', '待受理', '{\"id\": 51, \"student_id\": \"S112001\", \"student_name\": \"王小明\", \"title\": \"【宿舍示範】換房申請｜待受理\", \"detail\": \"虛構資料，供宿舍行政人員練習受理、補件與結案。\", \"kind\": \"住宿異動申請\", \"office\": \"學生事務處／住宿管理\", \"assignee\": \"\", \"applicant_username\": \"student1\", \"applicant_role\": \"學生\", \"answers\": {\"目前宿舍與房號\": \"示範 S305\", \"申請事項（入住／換房／退宿）\": \"換房\", \"希望生效日期\": \"115 學年度第 2 學期\", \"異動原因\": \"示範：生活作息調整\"}, \"workflow\": [{\"name\": \"住宿身分與空床確認\", \"office\": \"學生事務處／住宿管理\", \"checks\": [\"核對住宿身分\", \"確認床位或退宿條件\"]}, {\"name\": \"異動登記與通知\", \"office\": \"學生事務處／住宿管理\", \"checks\": [\"登記異動結果與日期\", \"通知學生辦理後續事項\"]}], \"workflow_index\": 0, \"workflow_days\": 5, \"is_demo_workflow\": true, \"documents\": [\"相關佐證（依住宿管理單位要求）\"], \"status\": \"待受理\", \"due_date\": \"2026-10-27\", \"created_at\": \"2026-10-22 08:50:10\", \"updated_at\": \"2026-10-22 08:50:10\", \"revision\": 1, \"requirements\": [], \"supplements\": [], \"history\": [{\"at\": \"2026-10-22 08:50:10\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"學生事務處／住宿管理\", \"assignee\": \"\"}], \"files\": []}'),
(52, 2, '學生事務處／住宿管理', 'student2', '處理中', '{\"id\": 52, \"student_id\": \"S112002\", \"student_name\": \"李美華\", \"title\": \"【宿舍示範】房間冷氣報修｜處理中\", \"detail\": \"虛構資料，供宿舍行政人員練習受理、補件與結案。\", \"kind\": \"住宿設備報修\", \"office\": \"學生事務處／住宿管理\", \"assignee\": \"dorm_demo\", \"applicant_username\": \"student2\", \"applicant_role\": \"學生\", \"answers\": {\"宿舍與房號\": \"示範 S308\", \"設備種類\": \"冷氣\", \"故障情形\": \"示範：無法啟動\", \"可進入維修時段\": \"平日 14:00–17:00\"}, \"workflow\": [{\"name\": \"宿舍報修受理\", \"office\": \"學生事務處／住宿管理\", \"checks\": [\"確認房號與故障描述\", \"安排維修處理\"]}, {\"name\": \"修繕確認與回覆\", \"office\": \"學生事務處／住宿管理\", \"checks\": [\"記錄修繕結果\", \"通知住宿學生確認\"]}], \"workflow_index\": 0, \"workflow_days\": 3, \"is_demo_workflow\": true, \"documents\": [\"故障照片（可於補件時補交）\"], \"status\": \"處理中\", \"due_date\": \"2026-10-25\", \"created_at\": \"2026-10-22 08:50:10\", \"updated_at\": \"2026-10-22 08:50:10\", \"revision\": 2, \"requirements\": [], \"supplements\": [], \"history\": [{\"at\": \"2026-10-22 08:50:10\", \"actor\": \"李美華\", \"username\": \"student2\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"學生事務處／住宿管理\", \"assignee\": \"\"}, {\"at\": \"2026-10-22 08:50:10\", \"actor\": \"宿舍管理示範員\", \"username\": \"dorm_demo\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"學生事務處／住宿管理\", \"assignee\": \"dorm_demo\"}], \"files\": []}'),
(53, 3, '學生事務處／住宿管理', 'student1', '待補件', '{\"id\": 53, \"student_id\": \"S112001\", \"student_name\": \"王小明\", \"title\": \"【宿舍示範】退宿申請｜待補件\", \"detail\": \"虛構資料，供宿舍行政人員練習受理、補件與結案。\", \"kind\": \"住宿異動申請\", \"office\": \"學生事務處／住宿管理\", \"assignee\": \"dorm_demo\", \"applicant_username\": \"student1\", \"applicant_role\": \"學生\", \"answers\": {\"目前宿舍與房號\": \"示範 S305\", \"申請事項（入住／換房／退宿）\": \"退宿\", \"希望生效日期\": \"115 學年度第 2 學期末\", \"異動原因\": \"示範：學期末退宿\"}, \"workflow\": [{\"name\": \"住宿身分與空床確認\", \"office\": \"學生事務處／住宿管理\", \"checks\": [\"核對住宿身分\", \"確認床位或退宿條件\"]}, {\"name\": \"異動登記與通知\", \"office\": \"學生事務處／住宿管理\", \"checks\": [\"登記異動結果與日期\", \"通知學生辦理後續事項\"]}], \"workflow_index\": 0, \"workflow_days\": 5, \"is_demo_workflow\": true, \"documents\": [\"相關佐證（依住宿管理單位要求）\"], \"status\": \"待補件\", \"due_date\": \"2026-10-27\", \"created_at\": \"2026-10-22 08:50:10\", \"updated_at\": \"2026-10-22 08:50:10\", \"revision\": 3, \"requirements\": [\"請補充預計退宿日期與鑰匙繳回方式\"], \"supplements\": [], \"history\": [{\"at\": \"2026-10-22 08:50:10\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"學生事務處／住宿管理\", \"assignee\": \"\"}, {\"at\": \"2026-10-22 08:50:10\", \"actor\": \"宿舍管理示範員\", \"username\": \"dorm_demo\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"學生事務處／住宿管理\", \"assignee\": \"dorm_demo\"}, {\"at\": \"2026-10-22 08:50:10\", \"actor\": \"宿舍管理示範員\", \"username\": \"dorm_demo\", \"action\": \"要求補件\", \"note\": \"【宿舍示範】請補齊退宿資訊\\n應補資料：請補充預計退宿日期與鑰匙繳回方式\\n期限：2026-10-27\", \"status\": \"待補件\", \"office\": \"學生事務處／住宿管理\", \"assignee\": \"dorm_demo\"}], \"files\": []}');

-- --------------------------------------------------------

--
-- 資料表結構 `advisor_messages`
--

CREATE TABLE `advisor_messages` (
  `id` int(11) NOT NULL,
  `student_id` varchar(20) NOT NULL COMMENT '子女學號',
  `student_name` varchar(50) DEFAULT NULL,
  `class_name` varchar(50) DEFAULT NULL,
  `parent_username` varchar(50) NOT NULL,
  `parent_name` varchar(50) DEFAULT NULL,
  `subject` varchar(60) NOT NULL,
  `content` varchar(1000) NOT NULL,
  `status` varchar(10) NOT NULL DEFAULT '待回覆',
  `reply` varchar(1000) DEFAULT NULL,
  `replied_by` varchar(50) DEFAULT NULL,
  `replied_at` timestamp NULL DEFAULT NULL,
  `created_at` timestamp NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='家長留言給導師';

--
-- 傾印資料表的資料 `advisor_messages`
--

INSERT INTO `advisor_messages` (`id`, `student_id`, `student_name`, `class_name`, `parent_username`, `parent_name`, `subject`, `content`, `status`, `reply`, `replied_by`, `replied_at`, `created_at`) VALUES
(1, 'S112001', '王小明', '資管四忠', 'parent1', '王大明 (小明家長)', 'live 測試', '測試內容', '已回覆', '教職員回覆內容', '周立威 (教務處職員)', '2026-10-22 03:27:58', '2026-10-22 03:27:56');

-- --------------------------------------------------------

--
-- 資料表結構 `anniversary_events`
--

CREATE TABLE `anniversary_events` (
  `id` int(11) NOT NULL,
  `name_zh` varchar(100) NOT NULL,
  `name_en` varchar(150) DEFAULT NULL,
  `name_ja` varchar(100) DEFAULT NULL,
  `start_date` date NOT NULL COMMENT '校慶當天 (多天活動為第一天)',
  `end_date` date NOT NULL COMMENT '最後一天，隔天起不再顯示',
  `announce_days` int(11) NOT NULL DEFAULT 30 COMMENT '提前幾天開始顯示',
  `require_approval` tinyint(1) NOT NULL DEFAULT 1 COMMENT '匿名祝福是否需審核後才顯示',
  `is_enabled` tinyint(1) NOT NULL DEFAULT 1
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- 傾印資料表的資料 `anniversary_events`
--

INSERT INTO `anniversary_events` (`id`, `name_zh`, `name_en`, `name_ja`, `start_date`, `end_date`, `announce_days`, `require_approval`, `is_enabled`) VALUES
(1, '康寧大學校慶', 'UKN Anniversary Celebration', '康寧大学 創立記念祭', '2026-11-01', '2026-11-01', 30, 1, 1);

-- --------------------------------------------------------

--
-- 資料表結構 `anniversary_wishes`
--

CREATE TABLE `anniversary_wishes` (
  `id` int(11) NOT NULL,
  `event_id` int(11) NOT NULL,
  `message` varchar(100) NOT NULL,
  `lang` varchar(5) NOT NULL DEFAULT 'zh',
  `status` enum('待審核','顯示中','已隱藏') NOT NULL DEFAULT '待審核',
  `created_at` timestamp NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- --------------------------------------------------------

--
-- 資料表結構 `announcements`
--

CREATE TABLE `announcements` (
  `id` int(11) NOT NULL,
  `title` varchar(200) NOT NULL,
  `content` text DEFAULT NULL,
  `office` varchar(50) NOT NULL,
  `publish_date` date NOT NULL,
  `target_class` varchar(50) DEFAULT NULL COMMENT 'NULL = 全校公告',
  `url` varchar(500) NOT NULL DEFAULT '#'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- 傾印資料表的資料 `announcements`
--

INSERT INTO `announcements` (`id`, `title`, `content`, `office`, `publish_date`, `target_class`, `url`) VALUES
(1, '本學期加退選將於 9/25 (五) 17:00 截止', '請同學於截止前至學生教務系統確認選課結果，逾期不再受理加退選。', '註冊組', '2026-09-22', NULL, '#'),
(2, '獎助學金申請開始受理（至 10/16）', '校內外獎助學金即日起開放線上申請，請備妥清寒證明或成績單等相關文件。', '生輔組', '2026-09-21', NULL, '#'),
(3, '9/25 班會地點改至 A402', '因 A301 投影設備維修，本週五班會改於 A402 舉行，請準時出席。', '資管科辦', '2026-09-23', '資管四忠', '#'),
(4, '圖書館利用講習開放報名', '介紹電子資料庫查詢與館際合作服務，參加可認證學習時數 2 小時。', '圖書館', '2026-09-15', NULL, '#'),
(5, '台北校區 A 棟電梯 9/24 停機保養', '9/24 (四) 08:00-12:00 A 棟電梯停機保養，行動不便同學請洽總務處協助。', '總務處', '2026-09-23', NULL, '#'),
(6, '宿舍晚歸登記改為線上辦理', '即日起晚歸、外宿請於學生專區「宿舍晚歸／外宿請假」線上登記，不再受理紙本。', '學務處', '2026-09-10', NULL, '#'),
(7, '實習前健康檢查 10/2 截止繳交', '請於 10/2 前將健康檢查報告繳交至科辦，未繳交者不得參加下學期臨床實習。', '護理科辦', '2026-09-20', '護理四忠', '#');

-- --------------------------------------------------------

--
-- 資料表結構 `announcement_reads`
--

CREATE TABLE `announcement_reads` (
  `student_id` varchar(20) NOT NULL,
  `announcement_id` int(11) NOT NULL,
  `read_at` timestamp NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- 傾印資料表的資料 `announcement_reads`
--

INSERT INTO `announcement_reads` (`student_id`, `announcement_id`, `read_at`) VALUES
('111534117', 6, '2026-10-08 04:17:18'),
('S112001', 4, '2026-09-24 04:10:29'),
('S112001', 6, '2026-09-24 04:10:29'),
('S112002', 1, '2026-09-24 04:10:29'),
('S112002', 2, '2026-09-24 04:10:29'),
('S112002', 4, '2026-09-24 04:10:29');

-- --------------------------------------------------------

--
-- 資料表結構 `assignments`
--

CREATE TABLE `assignments` (
  `id` int(11) NOT NULL,
  `class_name` varchar(50) DEFAULT NULL,
  `student_id` varchar(20) DEFAULT NULL,
  `course_name` varchar(100) NOT NULL,
  `title` varchar(200) NOT NULL,
  `due_at` datetime NOT NULL,
  `url` varchar(500) NOT NULL DEFAULT '#'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- 傾印資料表的資料 `assignments`
--

INSERT INTO `assignments` (`id`, `class_name`, `student_id`, `course_name`, `title`, `due_at`, `url`) VALUES
(1, '資管四忠', NULL, '資料結構', '作業一：鏈結串列實作', '2026-09-25 23:59:00', '#'),
(2, '資管四忠', NULL, '資料庫系統概論', 'ER 圖設計報告', '2026-09-30 23:59:00', '#'),
(3, '資管四忠', NULL, '物件導向程式設計', 'Lab 2：類別與封裝', '2026-09-24 12:00:00', '#'),
(4, '資管四忠', NULL, '基礎英文(二)', 'Reading Journal Week 3', '2026-09-22 23:59:00', '#'),
(5, NULL, 'S112001', '程式設計(一)', '重修班：迴圈練習題', '2026-09-28 23:59:00', '#'),
(6, '資管四孝', NULL, '資料結構', '作業一：鏈結串列實作', '2026-09-26 23:59:00', '#'),
(7, '護理四忠', NULL, '藥理學', '常用藥物分類表', '2026-09-29 23:59:00', '#');

-- --------------------------------------------------------

--
-- 資料表結構 `assignment_submissions`
--

CREATE TABLE `assignment_submissions` (
  `student_id` varchar(20) NOT NULL,
  `assignment_id` int(11) NOT NULL,
  `submitted_at` timestamp NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- 傾印資料表的資料 `assignment_submissions`
--

INSERT INTO `assignment_submissions` (`student_id`, `assignment_id`, `submitted_at`) VALUES
('S112001', 3, '2026-10-05 03:54:00'),
('S112002', 1, '2026-10-05 03:54:00'),
('S112002', 3, '2026-10-05 03:54:00'),
('S112002', 4, '2026-10-05 03:54:00'),
('S112005', 4, '2026-10-05 03:54:00');

-- --------------------------------------------------------

--
-- 資料表結構 `attendance_records`
--

CREATE TABLE `attendance_records` (
  `id` int(11) NOT NULL,
  `student_id` varchar(20) NOT NULL,
  `date` date NOT NULL,
  `course_name` varchar(100) NOT NULL,
  `type` enum('曠課','遲到','病假','事假','公假','重大傷病假','產假') NOT NULL,
  `notified` tinyint(1) NOT NULL DEFAULT 0,
  `hours` decimal(7,2) DEFAULT NULL,
  `exam_policy` varchar(20) NOT NULL DEFAULT 'ordinary'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- 傾印資料表的資料 `attendance_records`
--

INSERT INTO `attendance_records` (`id`, `student_id`, `date`, `course_name`, `type`, `notified`, `hours`, `exam_policy`) VALUES
(1, 'S112001', '2026-09-14', '程式設計(一)', '曠課', 1, NULL, 'ordinary'),
(2, 'S112001', '2026-09-15', '基礎英文(二)', '遲到', 1, NULL, 'ordinary'),
(3, 'S112001', '2026-09-16', '程式設計(一)', '曠課', 1, NULL, 'ordinary'),
(4, 'S112001', '2026-09-18', '跨領域思維與創新科技', '病假', 1, NULL, 'ordinary'),
(5, 'S112001', '2026-09-21', '程式設計(一)', '曠課', 0, NULL, 'ordinary'),
(6, 'S112001', '2026-09-23', '程式設計(一)', '曠課', 0, NULL, 'ordinary'),
(7, 'S112002', '2026-09-16', '資料庫系統概論', '病假', 1, NULL, 'ordinary'),
(8, 'S112005', '2026-09-15', '資料結構', '曠課', 0, NULL, 'ordinary'),
(9, 'S112005', '2026-09-17', '物件導向程式設計', '遲到', 0, NULL, 'ordinary'),
(157, '115534101', '2026-09-30', '基礎英文(一)', '遲到', 1, NULL, 'ordinary'),
(158, '115534101', '2026-10-05', '基礎英文(一)', '遲到', 1, NULL, 'ordinary'),
(159, '115534102', '2026-09-22', '計算機概論', '曠課', 1, NULL, 'ordinary'),
(160, '115534102', '2026-09-23', '計算機概論', '曠課', 1, NULL, 'ordinary'),
(161, '115534102', '2026-10-01', '計算機概論', '曠課', 1, NULL, 'ordinary'),
(162, '115534102', '2026-10-02', '計算機概論', '曠課', 1, NULL, 'ordinary'),
(163, '115534102', '2026-09-24', '大學之道與校園倫理', '遲到', 1, NULL, 'ordinary'),
(164, '115534102', '2026-10-09', '大學之道與校園倫理', '遲到', 1, NULL, 'ordinary'),
(165, '115534107', '2026-09-17', '計算機概論', '遲到', 1, NULL, 'ordinary'),
(166, '115534107', '2026-09-21', '大學之道與校園倫理', '遲到', 1, NULL, 'ordinary'),
(167, '115534107', '2026-10-08', '大學之道與校園倫理', '遲到', 1, NULL, 'ordinary'),
(168, '115534108', '2026-09-23', '基礎英文(一)', '曠課', 1, NULL, 'ordinary'),
(169, '115534108', '2026-10-06', '基礎英文(一)', '遲到', 1, NULL, 'ordinary'),
(170, '114534101', '2026-09-17', '資料結構', '遲到', 1, NULL, 'ordinary'),
(171, '114534101', '2026-09-21', '跨領域思維與創新科技', '遲到', 1, NULL, 'ordinary'),
(172, '114534101', '2026-09-25', '跨領域思維與創新科技', '病假', 1, NULL, 'ordinary'),
(173, '114534102', '2026-09-15', '資料結構', '曠課', 1, NULL, 'ordinary'),
(174, '114534102', '2026-09-24', '資料結構', '曠課', 1, NULL, 'ordinary'),
(175, '114534102', '2026-09-28', '資料結構', '曠課', 1, NULL, 'ordinary'),
(176, '114534102', '2026-09-30', '資料結構', '曠課', 1, NULL, 'ordinary'),
(177, '114534102', '2026-10-02', '跨領域思維與創新科技', '遲到', 1, NULL, 'ordinary'),
(178, '114534102', '2026-10-09', '跨領域思維與創新科技', '遲到', 1, NULL, 'ordinary'),
(179, '114534105', '2026-09-22', '資料結構', '遲到', 1, NULL, 'ordinary'),
(180, '114534105', '2026-09-23', '跨領域思維與創新科技', '曠課', 1, NULL, 'ordinary'),
(181, '114534105', '2026-09-30', '跨領域思維與創新科技', '病假', 1, NULL, 'ordinary'),
(182, '114534106', '2026-09-15', '資料結構', '曠課', 1, NULL, 'ordinary'),
(183, '114534106', '2026-09-29', '資料結構', '曠課', 1, NULL, 'ordinary'),
(184, '114534106', '2026-10-07', '資料結構', '病假', 1, NULL, 'ordinary'),
(185, '114534107', '2026-09-15', '跨領域思維與創新科技', '病假', 1, NULL, 'ordinary'),
(186, '114534107', '2026-09-28', '跨領域思維與創新科技', '遲到', 1, NULL, 'ordinary'),
(187, '114534108', '2026-09-30', '資料結構', '曠課', 1, NULL, 'ordinary'),
(188, '114534109', '2026-09-23', '資料結構', '病假', 1, NULL, 'ordinary'),
(189, '114534109', '2026-09-25', '跨領域思維與創新科技', '曠課', 1, NULL, 'ordinary'),
(190, '114534109', '2026-09-29', '資料結構', '病假', 1, NULL, 'ordinary'),
(191, '113534101', '2026-09-30', '演算法分析', '遲到', 1, NULL, 'ordinary'),
(192, '113534101', '2026-10-05', '網頁前後端開發實務', '病假', 1, NULL, 'ordinary'),
(193, '113534101', '2026-10-06', '網頁前後端開發實務', '病假', 1, NULL, 'ordinary'),
(194, '113534102', '2026-09-16', '演算法分析', '曠課', 1, NULL, 'ordinary'),
(195, '113534102', '2026-10-02', '演算法分析', '曠課', 1, NULL, 'ordinary'),
(196, '113534102', '2026-10-08', '演算法分析', '曠課', 1, NULL, 'ordinary'),
(197, '113534102', '2026-10-09', '演算法分析', '曠課', 1, NULL, 'ordinary'),
(198, '113534102', '2026-10-05', '網頁前後端開發實務', '遲到', 1, NULL, 'ordinary'),
(199, '113534102', '2026-10-09', '網頁前後端開發實務', '遲到', 1, NULL, 'ordinary'),
(200, '113534105', '2026-10-06', '網頁前後端開發實務', '曠課', 1, NULL, 'ordinary'),
(201, '113534106', '2026-09-14', '網頁前後端開發實務', '曠課', 1, NULL, 'ordinary'),
(202, '113534106', '2026-10-06', '演算法分析', '遲到', 1, NULL, 'ordinary'),
(203, '113534107', '2026-10-02', '演算法分析', '病假', 1, NULL, 'ordinary'),
(204, '113534109', '2026-09-25', '網頁前後端開發實務', '曠課', 1, NULL, 'ordinary'),
(205, '113534109', '2026-10-09', '網頁前後端開發實務', '病假', 1, NULL, 'ordinary'),
(206, '112534101', '2026-10-01', '資料庫系統概論', '病假', 1, NULL, 'ordinary'),
(207, '112534102', '2026-09-17', '資料庫系統概論', '曠課', 1, NULL, 'ordinary'),
(208, '112534102', '2026-09-23', '資料庫系統概論', '曠課', 1, NULL, 'ordinary'),
(209, '112534102', '2026-10-01', '資料庫系統概論', '曠課', 1, NULL, 'ordinary'),
(210, '112534102', '2026-10-09', '資料庫系統概論', '曠課', 1, NULL, 'ordinary'),
(211, '112534102', '2026-09-23', '雲端運算與虛擬化', '遲到', 1, NULL, 'ordinary'),
(212, '112534102', '2026-10-02', '雲端運算與虛擬化', '遲到', 1, NULL, 'ordinary'),
(213, '112534105', '2026-09-22', '雲端運算與虛擬化', '曠課', 1, NULL, 'ordinary'),
(214, '112534108', '2026-09-17', '雲端運算與虛擬化', '病假', 1, NULL, 'ordinary'),
(215, '112534108', '2026-09-18', '資料庫系統概論', '遲到', 1, NULL, 'ordinary'),
(216, '112534108', '2026-09-28', '資料庫系統概論', '遲到', 1, NULL, 'ordinary'),
(217, '112534109', '2026-09-15', '資料庫系統概論', '病假', 1, NULL, 'ordinary'),
(218, '112534109', '2026-09-22', '資料庫系統概論', '病假', 1, NULL, 'ordinary'),
(219, '112534109', '2026-09-30', '資料庫系統概論', '遲到', 1, NULL, 'ordinary'),
(220, '111534101', '2026-09-29', '跨領域思維與創新科技', '遲到', 1, NULL, 'ordinary'),
(221, '111534101', '2026-10-01', '資料庫系統概論', '曠課', 1, NULL, 'ordinary'),
(222, '111534101', '2026-10-09', '基礎英文(二)', '曠課', 1, NULL, 'ordinary'),
(223, '111534102', '2026-10-05', '跨領域思維與創新科技', '遲到', 1, NULL, 'ordinary'),
(224, '111534102', '2026-10-06', '跨領域思維與創新科技', '遲到', 1, NULL, 'ordinary'),
(225, '111534107', '2026-09-16', '資料庫系統概論', '曠課', 1, NULL, 'ordinary'),
(226, '111534107', '2026-10-05', '資料庫系統概論', '曠課', 1, NULL, 'ordinary'),
(227, '111534107', '2026-10-06', '資料庫系統概論', '曠課', 1, NULL, 'ordinary'),
(228, '111534107', '2026-10-07', '資料庫系統概論', '曠課', 1, NULL, 'ordinary'),
(229, '111534107', '2026-09-17', '跨領域思維與創新科技', '遲到', 1, NULL, 'ordinary'),
(230, '111534107', '2026-09-28', '跨領域思維與創新科技', '遲到', 1, NULL, 'ordinary'),
(231, '111534108', '2026-09-29', '物件導向程式設計', '遲到', 1, NULL, 'ordinary'),
(232, '111534108', '2026-10-06', '資料庫系統概論', '遲到', 1, NULL, 'ordinary'),
(233, '111534110', '2026-09-16', '資料庫系統概論', '曠課', 1, NULL, 'ordinary'),
(234, '111534110', '2026-09-21', '資料庫系統概論', '曠課', 1, NULL, 'ordinary'),
(235, '111534110', '2026-10-02', '資料庫系統概論', '曠課', 1, NULL, 'ordinary'),
(236, '111534110', '2026-10-05', '資料庫系統概論', '曠課', 1, NULL, 'ordinary'),
(237, '111534110', '2026-10-07', '資料庫系統概論', '曠課', 1, NULL, 'ordinary'),
(238, '111534110', '2026-10-09', '資料庫系統概論', '曠課', 1, NULL, 'ordinary'),
(239, '111534110', '2026-09-18', '物件導向程式設計', '曠課', 1, NULL, 'ordinary'),
(240, '111534110', '2026-10-07', '物件導向程式設計', '曠課', 1, NULL, 'ordinary'),
(241, '111534111', '2026-09-14', '資料庫系統概論', '曠課', 1, NULL, 'ordinary'),
(242, '111534111', '2026-09-17', '資料庫系統概論', '曠課', 1, NULL, 'ordinary'),
(243, '111534111', '2026-09-22', '資料庫系統概論', '曠課', 1, NULL, 'ordinary'),
(244, '111534111', '2026-09-23', '資料庫系統概論', '曠課', 1, NULL, 'ordinary'),
(245, '111534111', '2026-09-17', '跨領域思維與創新科技', '遲到', 1, NULL, 'ordinary'),
(246, '111534111', '2026-09-18', '跨領域思維與創新科技', '遲到', 1, NULL, 'ordinary'),
(247, '111534112', '2026-09-15', '資料庫系統概論', '曠課', 1, NULL, 'ordinary'),
(248, '111534112', '2026-09-24', '資料庫系統概論', '曠課', 1, NULL, 'ordinary'),
(249, '111534112', '2026-09-25', '資料庫系統概論', '曠課', 1, NULL, 'ordinary'),
(250, '111534112', '2026-09-29', '資料庫系統概論', '曠課', 1, NULL, 'ordinary'),
(251, '111534112', '2026-10-01', '資料庫系統概論', '曠課', 1, NULL, 'ordinary'),
(252, '111534112', '2026-10-06', '資料庫系統概論', '曠課', 1, NULL, 'ordinary'),
(253, '111534112', '2026-10-09', '資料庫系統概論', '曠課', 1, NULL, 'ordinary'),
(254, '111534112', '2026-09-14', '物件導向程式設計', '曠課', 1, NULL, 'ordinary'),
(255, '111534112', '2026-09-15', '物件導向程式設計', '曠課', 1, NULL, 'ordinary'),
(256, '111534112', '2026-09-22', '物件導向程式設計', '曠課', 1, NULL, 'ordinary'),
(257, '111534112', '2026-09-23', '物件導向程式設計', '曠課', 1, NULL, 'ordinary'),
(258, '111534112', '2026-09-25', '物件導向程式設計', '曠課', 1, NULL, 'ordinary'),
(259, '111534112', '2026-10-06', '物件導向程式設計', '曠課', 1, NULL, 'ordinary'),
(260, '111534112', '2026-10-07', '物件導向程式設計', '曠課', 1, NULL, 'ordinary'),
(261, '111534112', '2026-09-14', '基礎英文(二)', '曠課', 1, NULL, 'ordinary'),
(262, '111534112', '2026-09-16', '基礎英文(二)', '曠課', 1, NULL, 'ordinary'),
(263, '111534112', '2026-09-22', '基礎英文(二)', '曠課', 1, NULL, 'ordinary'),
(264, '111534112', '2026-09-24', '基礎英文(二)', '曠課', 1, NULL, 'ordinary'),
(265, '111534112', '2026-10-05', '基礎英文(二)', '曠課', 1, NULL, 'ordinary'),
(266, '111534112', '2026-10-06', '基礎英文(二)', '曠課', 1, NULL, 'ordinary'),
(267, '111534112', '2026-10-08', '基礎英文(二)', '曠課', 1, NULL, 'ordinary'),
(268, '111534112', '2026-09-21', '跨領域思維與創新科技', '曠課', 1, NULL, 'ordinary'),
(269, '111534112', '2026-09-28', '跨領域思維與創新科技', '曠課', 1, NULL, 'ordinary'),
(270, '111534112', '2026-09-29', '跨領域思維與創新科技', '曠課', 1, NULL, 'ordinary'),
(271, '111534112', '2026-10-05', '跨領域思維與創新科技', '曠課', 1, NULL, 'ordinary'),
(272, '111534112', '2026-10-06', '跨領域思維與創新科技', '曠課', 1, NULL, 'ordinary'),
(273, '111534112', '2026-10-08', '跨領域思維與創新科技', '曠課', 1, NULL, 'ordinary'),
(274, '111534112', '2026-10-09', '跨領域思維與創新科技', '曠課', 1, NULL, 'ordinary'),
(275, '111534119', '2026-09-18', '跨領域思維與創新科技', '遲到', 1, NULL, 'ordinary'),
(276, '111534119', '2026-09-21', '物件導向程式設計', '病假', 1, NULL, 'ordinary'),
(277, '111534119', '2026-10-02', '物件導向程式設計', '遲到', 1, NULL, 'ordinary'),
(278, '111534122', '2026-09-17', '資料庫系統概論', '遲到', 1, NULL, 'ordinary'),
(279, '111534122', '2026-09-29', '跨領域思維與創新科技', '病假', 1, NULL, 'ordinary'),
(280, '111534122', '2026-10-07', '基礎英文(二)', '病假', 1, NULL, 'ordinary'),
(281, '111534123', '2026-09-21', '資料庫系統概論', '遲到', 1, NULL, 'ordinary'),
(282, '111534123', '2026-10-01', '資料庫系統概論', '病假', 1, NULL, 'ordinary'),
(283, '111534124', '2026-09-16', '跨領域思維與創新科技', '遲到', 1, NULL, 'ordinary'),
(284, '111534124', '2026-10-08', '資料庫系統概論', '遲到', 1, NULL, 'ordinary'),
(285, '111534125', '2026-09-14', '資料庫系統概論', '遲到', 1, NULL, 'ordinary'),
(286, '111534125', '2026-09-17', '跨領域思維與創新科技', '遲到', 1, NULL, 'ordinary'),
(287, '111534125', '2026-10-06', '跨領域思維與創新科技', '曠課', 1, NULL, 'ordinary'),
(288, '111534201', '2026-09-15', '基礎英文(二)', '病假', 1, NULL, 'ordinary'),
(289, '111534202', '2026-09-17', '資料庫系統概論', '曠課', 1, NULL, 'ordinary'),
(290, '111534202', '2026-09-23', '資料庫系統概論', '曠課', 1, NULL, 'ordinary'),
(291, '111534202', '2026-10-01', '資料庫系統概論', '曠課', 1, NULL, 'ordinary'),
(292, '111534202', '2026-10-09', '資料庫系統概論', '曠課', 1, NULL, 'ordinary'),
(293, '111534202', '2026-09-22', '跨領域思維與創新科技', '遲到', 1, NULL, 'ordinary'),
(294, '111534202', '2026-10-08', '跨領域思維與創新科技', '遲到', 1, NULL, 'ordinary'),
(295, '111534205', '2026-09-17', '基礎英文(二)', '病假', 1, NULL, 'ordinary'),
(296, '111534205', '2026-09-21', '跨領域思維與創新科技', '曠課', 1, NULL, 'ordinary'),
(297, '111534205', '2026-09-25', '物件導向程式設計', '病假', 1, NULL, 'ordinary'),
(298, '111534206', '2026-09-17', '資料庫系統概論', '遲到', 1, NULL, 'ordinary'),
(299, '111534206', '2026-09-28', '跨領域思維與創新科技', '曠課', 1, NULL, 'ordinary'),
(300, '111534207', '2026-09-17', '基礎英文(二)', '遲到', 1, NULL, 'ordinary'),
(301, '111534207', '2026-09-18', '物件導向程式設計', '病假', 1, NULL, 'ordinary'),
(302, '111534208', '2026-09-30', '資料庫系統概論', '遲到', 1, NULL, 'ordinary'),
(303, '111534209', '2026-10-07', '資料庫系統概論', '遲到', 1, NULL, 'ordinary'),
(304, 'S112001', '2026-10-20', '【示範】門檻前17小時', '曠課', 0, 17.00, 'ordinary'),
(305, 'S112001', '2026-10-20', '【示範】達門檻18小時', '曠課', 0, 18.00, 'ordinary'),
(306, 'S112001', '2026-10-20', '【示範】門檻後19小時', '曠課', 0, 19.00, 'ordinary'),
(307, 'S112001', '2026-10-20', '【示範】普通病假18小時', '病假', 0, 18.00, 'ordinary');

-- --------------------------------------------------------

--
-- 資料表結構 `audit_logs`
--

CREATE TABLE `audit_logs` (
  `log_id` int(11) NOT NULL,
  `table_name` varchar(50) NOT NULL,
  `record_id` varchar(50) NOT NULL,
  `action` varchar(20) NOT NULL,
  `changed_by` varchar(50) NOT NULL,
  `changed_by_role` varchar(20) DEFAULT NULL,
  `ip_address` varchar(45) DEFAULT NULL,
  `before_json` longtext DEFAULT NULL,
  `after_json` longtext DEFAULT NULL,
  `changed_at` timestamp NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- 傾印資料表的資料 `audit_logs`
--

INSERT INTO `audit_logs` (`log_id`, `table_name`, `record_id`, `action`, `changed_by`, `changed_by_role`, `ip_address`, `before_json`, `after_json`, `changed_at`) VALUES
(1, 'notices', '1', '新增', '彭賓鈺 老師', '老師', NULL, NULL, '{\"class_name\": \"資管五忠\", \"title\": \"10/11 開班會\", \"priority\": \"緊急\", \"whole_class\": true, \"recipients\": [\"111534117\"], \"due_date\": \"2026-10-11\", \"content\": \"請帶筆記本 跟筆\"}', '2026-10-09 17:04:08'),
(2, 'counseling_records', '1', '新增', '彭賓鈺 老師', '老師', '127.0.0.1', NULL, '{\"student_id\": \"S112001\", \"talk_date\": \"2026-10-20\", \"method\": \"面談\", \"topic\": \"學業\", \"follow_up\": true, \"follow_up_done\": false}', '2026-10-20 01:46:16'),
(3, 'counseling_records', '2', '新增', '彭賓鈺 老師', '老師', '127.0.0.1', NULL, '{\"student_id\": \"S112002\", \"talk_date\": \"2026-10-20\", \"method\": \"面談\", \"topic\": \"學業\", \"follow_up\": true, \"follow_up_done\": false}', '2026-10-20 01:46:16'),
(4, 'counseling_records', '3', '新增', '彭賓鈺 老師', '老師', '127.0.0.1', NULL, '{\"student_id\": \"S112001\", \"talk_date\": \"2026-10-20\", \"method\": \"面談\", \"topic\": \"學業\", \"follow_up\": true, \"follow_up_done\": false}', '2026-10-20 01:46:16'),
(5, 'counseling_records', '4', '新增', '彭賓鈺 老師', '老師', '127.0.0.1', NULL, '{\"student_id\": \"S112002\", \"talk_date\": \"2026-10-20\", \"method\": \"面談\", \"topic\": \"生涯\", \"follow_up\": true, \"follow_up_done\": true}', '2026-10-20 01:46:16'),
(6, 'notices', '3', '新增', '彭賓鈺 老師', '老師', '127.0.0.1', NULL, '{\"class_name\": \"資管五忠\", \"title\": \"【示範流程】專題討論時間確認（待回覆）\", \"priority\": \"一般\", \"whole_class\": false, \"recipients\": [\"S112001\", \"S112002\"], \"due_date\": \"2026-10-27\", \"content\": \"僅供老師與學生操作展示，並非正式活動或行政通知。請展開本通知，選擇回條後送出；期限前可更新回覆。\"}', '2026-10-20 01:46:16'),
(7, 'notices', '4', '新增', '彭賓鈺 老師', '老師', '127.0.0.1', NULL, '{\"class_name\": \"資管五忠\", \"title\": \"【示範流程】校園活動參加意願（部分回覆）\", \"priority\": \"一般\", \"whole_class\": false, \"recipients\": [\"S112001\", \"S112002\"], \"due_date\": \"2026-10-27\", \"content\": \"僅供老師與學生操作展示，並非正式活動或行政通知。請展開本通知，選擇回條後送出；期限前可更新回覆。\"}', '2026-10-20 01:46:16'),
(8, 'notices', '5', '新增', '彭賓鈺 老師', '老師', '127.0.0.1', NULL, '{\"class_name\": \"資管五忠\", \"title\": \"【示範流程】學習資源收件確認（已收齊）\", \"priority\": \"一般\", \"whole_class\": false, \"recipients\": [\"S112001\", \"S112002\"], \"due_date\": \"2026-10-27\", \"content\": \"僅供老師與學生操作展示，並非正式活動或行政通知。請展開本通知，選擇回條後送出；期限前可更新回覆。\"}', '2026-10-20 01:46:16'),
(9, 'counseling_records', '2', '修改', '彭賓鈺 老師', '老師', '127.0.0.1', '{\"student_id\": \"S112002\", \"talk_date\": \"2026-10-20\", \"method\": \"面談\", \"topic\": \"學業\", \"follow_up\": true, \"follow_up_done\": false}', '{\"student_id\": \"S112002\", \"talk_date\": \"2026-10-20\", \"method\": \"面談\", \"topic\": \"學業\", \"follow_up\": true, \"follow_up_done\": true}', '2026-10-20 01:47:48'),
(10, 'notices', '6', '提醒', '彭賓鈺 老師', '老師', '127.0.0.1', NULL, '{\"original_notice_id\": 4, \"count\": 1}', '2026-10-20 01:48:12'),
(11, 'attendance_records', '304', '新增', '系統超級管理員', '管理員', '127.0.0.1', NULL, '{\"id\": 304, \"student_id\": \"S112001\", \"date\": \"2026-10-20\", \"course_name\": \"【示範】門檻前17小時\", \"type\": \"曠課\", \"notified\": false, \"hours\": 17.0, \"exam_policy\": \"ordinary\"}', '2026-10-20 02:08:56'),
(12, 'attendance_records', '305', '新增', '系統超級管理員', '管理員', '127.0.0.1', NULL, '{\"id\": 305, \"student_id\": \"S112001\", \"date\": \"2026-10-20\", \"course_name\": \"【示範】達門檻18小時\", \"type\": \"曠課\", \"notified\": false, \"hours\": 18.0, \"exam_policy\": \"ordinary\"}', '2026-10-20 02:08:56'),
(13, 'attendance_records', '306', '新增', '系統超級管理員', '管理員', '127.0.0.1', NULL, '{\"id\": 306, \"student_id\": \"S112001\", \"date\": \"2026-10-20\", \"course_name\": \"【示範】門檻後19小時\", \"type\": \"曠課\", \"notified\": false, \"hours\": 19.0, \"exam_policy\": \"ordinary\"}', '2026-10-20 02:08:56'),
(14, 'attendance_records', '307', '新增', '系統超級管理員', '管理員', '127.0.0.1', NULL, '{\"id\": 307, \"student_id\": \"S112001\", \"date\": \"2026-10-20\", \"course_name\": \"【示範】普通病假18小時\", \"type\": \"病假\", \"notified\": false, \"hours\": 18.0, \"exam_policy\": \"ordinary\"}', '2026-10-20 02:08:56'),
(15, 'leave_requests', '6', '修改', '彭賓鈺 老師', '老師', '127.0.0.1', '{\"status\": \"待審核\"}', '{\"status\": \"已核准\", \"review_note\": \"【示範】假單資料讀取驗證\"}', '2026-10-20 02:08:56'),
(16, 'dorm_applications', '6', '新增', '王小明', '學生', '127.0.0.1', NULL, '{\"student_id\": \"S112001\", \"semester\": \"示範115-1\", \"stage\": 0}', '2026-10-20 02:08:56'),
(17, 'dorm_applications', '6', '修改', '宿舍管理示範員', '教職員', '127.0.0.1', '{\"name\": \"王小明\", \"student_id\": \"S112001\", \"status\": \"進行中\", \"stage\": \"已送件\", \"bed\": \"\"}', '{\"name\": \"王小明\", \"student_id\": \"S112001\", \"status\": \"進行中\", \"stage\": \"資格審查\", \"bed\": \"DEMO-S305-2\", \"note\": \"【示範】審核與床位分配\"}', '2026-10-20 02:08:57'),
(18, 'dorm_applications', '6', '修改', '宿舍管理示範員', '教職員', '127.0.0.1', '{\"name\": \"王小明\", \"student_id\": \"S112001\", \"status\": \"進行中\", \"stage\": \"資格審查\", \"bed\": \"DEMO-S305-2\"}', '{\"name\": \"王小明\", \"student_id\": \"S112001\", \"status\": \"進行中\", \"stage\": \"床位排序\", \"bed\": \"DEMO-S305-2\", \"note\": \"【示範】審核與床位分配\"}', '2026-10-20 02:08:57'),
(19, 'dorm_applications', '6', '修改', '宿舍管理示範員', '教職員', '127.0.0.1', '{\"name\": \"王小明\", \"student_id\": \"S112001\", \"status\": \"進行中\", \"stage\": \"床位排序\", \"bed\": \"DEMO-S305-2\"}', '{\"name\": \"王小明\", \"student_id\": \"S112001\", \"status\": \"進行中\", \"stage\": \"床位分配\", \"bed\": \"DEMO-S305-2\", \"note\": \"【示範】審核與床位分配\"}', '2026-10-20 02:08:57'),
(20, 'dorm_applications', '7', '新增', '李美華', '學生', '127.0.0.1', NULL, '{\"student_id\": \"S112002\", \"semester\": \"示範115-1\", \"stage\": 0}', '2026-10-20 02:08:57'),
(21, 'dorm_applications', '7', '修改', '宿舍管理示範員', '教職員', '127.0.0.1', '{\"name\": \"李美華\", \"student_id\": \"S112002\", \"status\": \"進行中\", \"stage\": \"已送件\", \"bed\": \"\"}', '{\"name\": \"李美華\", \"student_id\": \"S112002\", \"status\": \"未通過\", \"stage\": \"已送件\", \"bed\": \"\", \"note\": \"【示範】文件未齊，展示不通過結果\"}', '2026-10-20 02:08:58'),
(22, 'notices', '7', '新增', '彭賓鈺 老師', '老師', '127.0.0.1', NULL, '{\"class_name\": \"資管五忠\", \"title\": \"出缺勤提醒\", \"priority\": \"緊急\", \"whole_class\": false, \"recipients\": [\"S112001\"], \"due_date\": \"\", \"content\": \"王小明 同學您好：\\n「【示範】門檻後19小時」缺曠課 19 小時，達到扣考門檻，須由任課教師確認；\\n「【示範】普通病假18小時」缺曠課 18 小時，達到扣考門檻，須由任課教師確認；\\n「【示範】達門檻18小時」缺曠課 18 小時，達到扣考門檻，須由任課教師確認；\\n「【示範】門檻前17小時」缺曠課 17 小時，距門檻 1 小時，請核對；\\n「程式設計(一)」缺曠課 12 小時，距門檻 6 小時，請核對。\\n此為缺曠課預警；未提供實際時數的紀錄屬估算，特殊假別及正式扣考須另行確認。\\n請注意出席；如果是請假，記得盡快補辦假單。有困難可以來找導師談。\"}', '2026-10-21 01:29:25'),
(23, 'dorm_applications', '6', '修改', '宿舍管理示範員', '教職員', '127.0.0.1', '{\"name\": \"王小明\", \"student_id\": \"S112001\", \"status\": \"進行中\", \"stage\": \"床位分配\", \"bed\": \"DEMO-S305-2\"}', '{\"name\": \"王小明\", \"student_id\": \"S112001\", \"status\": \"進行中\", \"stage\": \"繳交住宿費\", \"bed\": \"DEMO-S305-2\", \"note\": \"【操作示範】確認床位，請依通知辦理繳費。\"}', '2026-10-21 01:30:43'),
(24, 'admin_offices', 'configuration', '修改', '系統超級管理員', '管理員', '127.0.0.1', '{\"members\": {}, \"offices\": [\"教務處\", \"學生事務處\", \"總務處\", \"研究發展處\", \"秘書室\", \"資訊暨圖書中心\", \"會計室\", \"人事室\", \"教學發展暨資源中心\", \"招生中心\", \"體育室\", \"校務研究辦公室\", \"國際暨兩岸事務處\", \"高教深耕辦公室\", \"推廣教育中心\"]}', '{\"members\": {\"demo_office_academic\": \"教務處\", \"demo_office_accounting\": \"會計室\", \"demo_office_admissions\": \"招生中心\", \"demo_office_extension\": \"推廣教育中心\", \"demo_office_general\": \"總務處\", \"demo_office_highered\": \"高教深耕辦公室\", \"demo_office_institutional\": \"校務研究辦公室\", \"demo_office_international\": \"國際暨兩岸事務處\", \"demo_office_library\": \"資訊暨圖書中心\", \"demo_office_personnel\": \"人事室\", \"demo_office_research\": \"研究發展處\", \"demo_office_secretary\": \"秘書室\", \"demo_office_sports\": \"體育室\", \"demo_office_student\": \"學生事務處\", \"demo_office_teaching\": \"教學發展暨資源中心\", \"dorm_demo\": \"學生事務處\", \"staff1\": \"教務處\"}}', '2026-10-21 01:36:14'),
(25, 'admin_cases', '2', '受理案件', '教務處示範承辦人', '教職員', '127.0.0.1', '{\"id\": 2, \"student_id\": \"S112001\", \"student_name\": \"王小明\", \"title\": \"【處室示範】教務處｜處理中：可逐關檢核\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"學籍證明申請\", \"office\": \"教務處\", \"assignee\": \"\", \"applicant_username\": \"student1\", \"applicant_role\": \"學生\", \"answers\": {\"證明用途\": \"【示範】證明用途：操作練習用\", \"申請份數\": \"【示範】申請份數：操作練習用\"}, \"workflow\": [{\"name\": \"學籍資料核對\", \"office\": \"教務處\", \"checks\": [\"核對在學身分\", \"確認申請用途\"]}, {\"name\": \"證明製發\", \"office\": \"教務處\", \"checks\": [\"確認證明內容\", \"記錄交付方式\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"身分驗證資料\"], \"status\": \"待受理\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:36:14\", \"updated_at\": \"2026-10-21 09:36:14\", \"revision\": 1, \"requirements\": [], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:14\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"教務處\", \"assignee\": \"\"}], \"files\": []}', '{\"id\": 2, \"student_id\": \"S112001\", \"student_name\": \"王小明\", \"title\": \"【處室示範】教務處｜處理中：可逐關檢核\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"學籍證明申請\", \"office\": \"教務處\", \"assignee\": \"demo_office_academic\", \"applicant_username\": \"student1\", \"applicant_role\": \"學生\", \"answers\": {\"證明用途\": \"【示範】證明用途：操作練習用\", \"申請份數\": \"【示範】申請份數：操作練習用\"}, \"workflow\": [{\"name\": \"學籍資料核對\", \"office\": \"教務處\", \"checks\": [\"核對在學身分\", \"確認申請用途\"]}, {\"name\": \"證明製發\", \"office\": \"教務處\", \"checks\": [\"確認證明內容\", \"記錄交付方式\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"身分驗證資料\"], \"status\": \"處理中\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:36:14\", \"updated_at\": \"2026-10-21 09:36:15\", \"revision\": 2, \"requirements\": [], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:14\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"教務處\", \"assignee\": \"\"}, {\"at\": \"2026-10-21 09:36:15\", \"actor\": \"教務處示範承辦人\", \"username\": \"demo_office_academic\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"教務處\", \"assignee\": \"demo_office_academic\"}], \"files\": []}', '2026-10-21 01:36:15'),
(26, 'admin_cases', '3', '受理案件', '教務處示範承辦人', '教職員', '127.0.0.1', '{\"id\": 3, \"student_id\": \"S112001\", \"student_name\": \"王小明\", \"title\": \"【處室示範】教務處｜待補件：可用申請帳號補交\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"學籍證明申請\", \"office\": \"教務處\", \"assignee\": \"\", \"applicant_username\": \"student1\", \"applicant_role\": \"學生\", \"answers\": {\"證明用途\": \"【示範】證明用途：操作練習用\", \"申請份數\": \"【示範】申請份數：操作練習用\"}, \"workflow\": [{\"name\": \"學籍資料核對\", \"office\": \"教務處\", \"checks\": [\"核對在學身分\", \"確認申請用途\"]}, {\"name\": \"證明製發\", \"office\": \"教務處\", \"checks\": [\"確認證明內容\", \"記錄交付方式\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"身分驗證資料\"], \"status\": \"待受理\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:36:15\", \"updated_at\": \"2026-10-21 09:36:15\", \"revision\": 1, \"requirements\": [], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:15\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"教務處\", \"assignee\": \"\"}], \"files\": []}', '{\"id\": 3, \"student_id\": \"S112001\", \"student_name\": \"王小明\", \"title\": \"【處室示範】教務處｜待補件：可用申請帳號補交\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"學籍證明申請\", \"office\": \"教務處\", \"assignee\": \"demo_office_academic\", \"applicant_username\": \"student1\", \"applicant_role\": \"學生\", \"answers\": {\"證明用途\": \"【示範】證明用途：操作練習用\", \"申請份數\": \"【示範】申請份數：操作練習用\"}, \"workflow\": [{\"name\": \"學籍資料核對\", \"office\": \"教務處\", \"checks\": [\"核對在學身分\", \"確認申請用途\"]}, {\"name\": \"證明製發\", \"office\": \"教務處\", \"checks\": [\"確認證明內容\", \"記錄交付方式\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"身分驗證資料\"], \"status\": \"處理中\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:36:15\", \"updated_at\": \"2026-10-21 09:36:15\", \"revision\": 2, \"requirements\": [], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:15\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"教務處\", \"assignee\": \"\"}, {\"at\": \"2026-10-21 09:36:15\", \"actor\": \"教務處示範承辦人\", \"username\": \"demo_office_academic\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"教務處\", \"assignee\": \"demo_office_academic\"}], \"files\": []}', '2026-10-21 01:36:15'),
(27, 'admin_cases', '3', '要求補件', '教務處示範承辦人', '教職員', '127.0.0.1', '{\"id\": 3, \"student_id\": \"S112001\", \"student_name\": \"王小明\", \"title\": \"【處室示範】教務處｜待補件：可用申請帳號補交\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"學籍證明申請\", \"office\": \"教務處\", \"assignee\": \"demo_office_academic\", \"applicant_username\": \"student1\", \"applicant_role\": \"學生\", \"answers\": {\"證明用途\": \"【示範】證明用途：操作練習用\", \"申請份數\": \"【示範】申請份數：操作練習用\"}, \"workflow\": [{\"name\": \"學籍資料核對\", \"office\": \"教務處\", \"checks\": [\"核對在學身分\", \"確認申請用途\"]}, {\"name\": \"證明製發\", \"office\": \"教務處\", \"checks\": [\"確認證明內容\", \"記錄交付方式\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"身分驗證資料\"], \"status\": \"處理中\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:36:15\", \"updated_at\": \"2026-10-21 09:36:15\", \"revision\": 2, \"requirements\": [], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:15\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"教務處\", \"assignee\": \"\"}, {\"at\": \"2026-10-21 09:36:15\", \"actor\": \"教務處示範承辦人\", \"username\": \"demo_office_academic\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"教務處\", \"assignee\": \"demo_office_academic\"}], \"files\": []}', '{\"id\": 3, \"student_id\": \"S112001\", \"student_name\": \"王小明\", \"title\": \"【處室示範】教務處｜待補件：可用申請帳號補交\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"學籍證明申請\", \"office\": \"教務處\", \"assignee\": \"demo_office_academic\", \"applicant_username\": \"student1\", \"applicant_role\": \"學生\", \"answers\": {\"證明用途\": \"【示範】證明用途：操作練習用\", \"申請份數\": \"【示範】申請份數：操作練習用\"}, \"workflow\": [{\"name\": \"學籍資料核對\", \"office\": \"教務處\", \"checks\": [\"核對在學身分\", \"確認申請用途\"]}, {\"name\": \"證明製發\", \"office\": \"教務處\", \"checks\": [\"確認證明內容\", \"記錄交付方式\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"身分驗證資料\"], \"status\": \"待補件\", \"due_date\": \"2026-10-26\", \"created_at\": \"2026-10-21 09:36:15\", \"updated_at\": \"2026-10-21 09:36:15\", \"revision\": 3, \"requirements\": [\"請補充證明用途\", \"請確認聯絡與交付方式\"], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:15\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"教務處\", \"assignee\": \"\"}, {\"at\": \"2026-10-21 09:36:15\", \"actor\": \"教務處示範承辦人\", \"username\": \"demo_office_academic\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"教務處\", \"assignee\": \"demo_office_academic\"}, {\"at\": \"2026-10-21 09:36:15\", \"actor\": \"教務處示範承辦人\", \"username\": \"demo_office_academic\", \"action\": \"要求補件\", \"note\": \"【示範】資料尚待補充，可用申請帳號練習補件。\\n應補資料：請補充證明用途、請確認聯絡與交付方式\\n期限：2026-10-26\", \"status\": \"待補件\", \"office\": \"教務處\", \"assignee\": \"demo_office_academic\"}], \"files\": []}', '2026-10-21 01:36:15'),
(28, 'admin_cases', '5', '受理案件', '學生事務處示範承辦人', '教職員', '127.0.0.1', '{\"id\": 5, \"student_id\": \"S112001\", \"student_name\": \"王小明\", \"title\": \"【處室示範】學生事務處｜處理中：可逐關檢核\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"獎助資料審查\", \"office\": \"學生事務處\", \"assignee\": \"\", \"applicant_username\": \"student1\", \"applicant_role\": \"學生\", \"answers\": {\"申請項目\": \"【示範】申請項目：操作練習用\", \"資格說明\": \"【示範】資格說明：操作練習用\"}, \"workflow\": [{\"name\": \"資格初審\", \"office\": \"學生事務處\", \"checks\": [\"核對申請資格\", \"核對佐證資料\"]}, {\"name\": \"審查結果確認\", \"office\": \"學生事務處\", \"checks\": [\"確認審查意見\", \"登錄辦理結果\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"申請表\", \"資格佐證\"], \"status\": \"待受理\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:36:15\", \"updated_at\": \"2026-10-21 09:36:15\", \"revision\": 1, \"requirements\": [], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:15\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"學生事務處\", \"assignee\": \"\"}], \"files\": []}', '{\"id\": 5, \"student_id\": \"S112001\", \"student_name\": \"王小明\", \"title\": \"【處室示範】學生事務處｜處理中：可逐關檢核\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"獎助資料審查\", \"office\": \"學生事務處\", \"assignee\": \"demo_office_student\", \"applicant_username\": \"student1\", \"applicant_role\": \"學生\", \"answers\": {\"申請項目\": \"【示範】申請項目：操作練習用\", \"資格說明\": \"【示範】資格說明：操作練習用\"}, \"workflow\": [{\"name\": \"資格初審\", \"office\": \"學生事務處\", \"checks\": [\"核對申請資格\", \"核對佐證資料\"]}, {\"name\": \"審查結果確認\", \"office\": \"學生事務處\", \"checks\": [\"確認審查意見\", \"登錄辦理結果\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"申請表\", \"資格佐證\"], \"status\": \"處理中\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:36:15\", \"updated_at\": \"2026-10-21 09:36:15\", \"revision\": 2, \"requirements\": [], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:15\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"學生事務處\", \"assignee\": \"\"}, {\"at\": \"2026-10-21 09:36:15\", \"actor\": \"學生事務處示範承辦人\", \"username\": \"demo_office_student\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"學生事務處\", \"assignee\": \"demo_office_student\"}], \"files\": []}', '2026-10-21 01:36:15'),
(29, 'admin_cases', '6', '受理案件', '學生事務處示範承辦人', '教職員', '127.0.0.1', '{\"id\": 6, \"student_id\": \"S112001\", \"student_name\": \"王小明\", \"title\": \"【處室示範】學生事務處｜待補件：可用申請帳號補交\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"獎助資料審查\", \"office\": \"學生事務處\", \"assignee\": \"\", \"applicant_username\": \"student1\", \"applicant_role\": \"學生\", \"answers\": {\"申請項目\": \"【示範】申請項目：操作練習用\", \"資格說明\": \"【示範】資格說明：操作練習用\"}, \"workflow\": [{\"name\": \"資格初審\", \"office\": \"學生事務處\", \"checks\": [\"核對申請資格\", \"核對佐證資料\"]}, {\"name\": \"審查結果確認\", \"office\": \"學生事務處\", \"checks\": [\"確認審查意見\", \"登錄辦理結果\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"申請表\", \"資格佐證\"], \"status\": \"待受理\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:36:15\", \"updated_at\": \"2026-10-21 09:36:15\", \"revision\": 1, \"requirements\": [], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:15\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"學生事務處\", \"assignee\": \"\"}], \"files\": []}', '{\"id\": 6, \"student_id\": \"S112001\", \"student_name\": \"王小明\", \"title\": \"【處室示範】學生事務處｜待補件：可用申請帳號補交\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"獎助資料審查\", \"office\": \"學生事務處\", \"assignee\": \"demo_office_student\", \"applicant_username\": \"student1\", \"applicant_role\": \"學生\", \"answers\": {\"申請項目\": \"【示範】申請項目：操作練習用\", \"資格說明\": \"【示範】資格說明：操作練習用\"}, \"workflow\": [{\"name\": \"資格初審\", \"office\": \"學生事務處\", \"checks\": [\"核對申請資格\", \"核對佐證資料\"]}, {\"name\": \"審查結果確認\", \"office\": \"學生事務處\", \"checks\": [\"確認審查意見\", \"登錄辦理結果\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"申請表\", \"資格佐證\"], \"status\": \"處理中\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:36:15\", \"updated_at\": \"2026-10-21 09:36:15\", \"revision\": 2, \"requirements\": [], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:15\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"學生事務處\", \"assignee\": \"\"}, {\"at\": \"2026-10-21 09:36:15\", \"actor\": \"學生事務處示範承辦人\", \"username\": \"demo_office_student\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"學生事務處\", \"assignee\": \"demo_office_student\"}], \"files\": []}', '2026-10-21 01:36:15'),
(30, 'admin_cases', '6', '要求補件', '學生事務處示範承辦人', '教職員', '127.0.0.1', '{\"id\": 6, \"student_id\": \"S112001\", \"student_name\": \"王小明\", \"title\": \"【處室示範】學生事務處｜待補件：可用申請帳號補交\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"獎助資料審查\", \"office\": \"學生事務處\", \"assignee\": \"demo_office_student\", \"applicant_username\": \"student1\", \"applicant_role\": \"學生\", \"answers\": {\"申請項目\": \"【示範】申請項目：操作練習用\", \"資格說明\": \"【示範】資格說明：操作練習用\"}, \"workflow\": [{\"name\": \"資格初審\", \"office\": \"學生事務處\", \"checks\": [\"核對申請資格\", \"核對佐證資料\"]}, {\"name\": \"審查結果確認\", \"office\": \"學生事務處\", \"checks\": [\"確認審查意見\", \"登錄辦理結果\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"申請表\", \"資格佐證\"], \"status\": \"處理中\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:36:15\", \"updated_at\": \"2026-10-21 09:36:15\", \"revision\": 2, \"requirements\": [], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:15\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"學生事務處\", \"assignee\": \"\"}, {\"at\": \"2026-10-21 09:36:15\", \"actor\": \"學生事務處示範承辦人\", \"username\": \"demo_office_student\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"學生事務處\", \"assignee\": \"demo_office_student\"}], \"files\": []}', '{\"id\": 6, \"student_id\": \"S112001\", \"student_name\": \"王小明\", \"title\": \"【處室示範】學生事務處｜待補件：可用申請帳號補交\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"獎助資料審查\", \"office\": \"學生事務處\", \"assignee\": \"demo_office_student\", \"applicant_username\": \"student1\", \"applicant_role\": \"學生\", \"answers\": {\"申請項目\": \"【示範】申請項目：操作練習用\", \"資格說明\": \"【示範】資格說明：操作練習用\"}, \"workflow\": [{\"name\": \"資格初審\", \"office\": \"學生事務處\", \"checks\": [\"核對申請資格\", \"核對佐證資料\"]}, {\"name\": \"審查結果確認\", \"office\": \"學生事務處\", \"checks\": [\"確認審查意見\", \"登錄辦理結果\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"申請表\", \"資格佐證\"], \"status\": \"待補件\", \"due_date\": \"2026-10-26\", \"created_at\": \"2026-10-21 09:36:15\", \"updated_at\": \"2026-10-21 09:36:15\", \"revision\": 3, \"requirements\": [\"請補充申請項目\", \"請確認聯絡與交付方式\"], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:15\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"學生事務處\", \"assignee\": \"\"}, {\"at\": \"2026-10-21 09:36:15\", \"actor\": \"學生事務處示範承辦人\", \"username\": \"demo_office_student\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"學生事務處\", \"assignee\": \"demo_office_student\"}, {\"at\": \"2026-10-21 09:36:15\", \"actor\": \"學生事務處示範承辦人\", \"username\": \"demo_office_student\", \"action\": \"要求補件\", \"note\": \"【示範】資料尚待補充，可用申請帳號練習補件。\\n應補資料：請補充申請項目、請確認聯絡與交付方式\\n期限：2026-10-26\", \"status\": \"待補件\", \"office\": \"學生事務處\", \"assignee\": \"demo_office_student\"}], \"files\": []}', '2026-10-21 01:36:15'),
(31, 'admin_cases', '8', '受理案件', '總務處示範承辦人', '教職員', '127.0.0.1', '{\"id\": 8, \"student_id\": \"S112001\", \"student_name\": \"王小明\", \"title\": \"【處室示範】總務處｜處理中：可逐關檢核\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"設備報修申請\", \"office\": \"總務處\", \"assignee\": \"\", \"applicant_username\": \"student1\", \"applicant_role\": \"學生\", \"answers\": {\"設備位置\": \"【示範】設備位置：操作練習用\", \"故障情形\": \"【示範】故障情形：操作練習用\"}, \"workflow\": [{\"name\": \"報修受理與派工\", \"office\": \"總務處\", \"checks\": [\"確認故障位置\", \"安排處理人員\"]}, {\"name\": \"修繕與驗收\", \"office\": \"總務處\", \"checks\": [\"記錄處理情形\", \"確認設備恢復狀態\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"故障照片（可於補件時補交）\"], \"status\": \"待受理\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:36:15\", \"updated_at\": \"2026-10-21 09:36:15\", \"revision\": 1, \"requirements\": [], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:15\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"總務處\", \"assignee\": \"\"}], \"files\": []}', '{\"id\": 8, \"student_id\": \"S112001\", \"student_name\": \"王小明\", \"title\": \"【處室示範】總務處｜處理中：可逐關檢核\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"設備報修申請\", \"office\": \"總務處\", \"assignee\": \"demo_office_general\", \"applicant_username\": \"student1\", \"applicant_role\": \"學生\", \"answers\": {\"設備位置\": \"【示範】設備位置：操作練習用\", \"故障情形\": \"【示範】故障情形：操作練習用\"}, \"workflow\": [{\"name\": \"報修受理與派工\", \"office\": \"總務處\", \"checks\": [\"確認故障位置\", \"安排處理人員\"]}, {\"name\": \"修繕與驗收\", \"office\": \"總務處\", \"checks\": [\"記錄處理情形\", \"確認設備恢復狀態\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"故障照片（可於補件時補交）\"], \"status\": \"處理中\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:36:15\", \"updated_at\": \"2026-10-21 09:36:16\", \"revision\": 2, \"requirements\": [], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:15\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"總務處\", \"assignee\": \"\"}, {\"at\": \"2026-10-21 09:36:16\", \"actor\": \"總務處示範承辦人\", \"username\": \"demo_office_general\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"總務處\", \"assignee\": \"demo_office_general\"}], \"files\": []}', '2026-10-21 01:36:16'),
(32, 'admin_cases', '9', '受理案件', '總務處示範承辦人', '教職員', '127.0.0.1', '{\"id\": 9, \"student_id\": \"S112001\", \"student_name\": \"王小明\", \"title\": \"【處室示範】總務處｜待補件：可用申請帳號補交\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"設備報修申請\", \"office\": \"總務處\", \"assignee\": \"\", \"applicant_username\": \"student1\", \"applicant_role\": \"學生\", \"answers\": {\"設備位置\": \"【示範】設備位置：操作練習用\", \"故障情形\": \"【示範】故障情形：操作練習用\"}, \"workflow\": [{\"name\": \"報修受理與派工\", \"office\": \"總務處\", \"checks\": [\"確認故障位置\", \"安排處理人員\"]}, {\"name\": \"修繕與驗收\", \"office\": \"總務處\", \"checks\": [\"記錄處理情形\", \"確認設備恢復狀態\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"故障照片（可於補件時補交）\"], \"status\": \"待受理\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:36:16\", \"updated_at\": \"2026-10-21 09:36:16\", \"revision\": 1, \"requirements\": [], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:16\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"總務處\", \"assignee\": \"\"}], \"files\": []}', '{\"id\": 9, \"student_id\": \"S112001\", \"student_name\": \"王小明\", \"title\": \"【處室示範】總務處｜待補件：可用申請帳號補交\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"設備報修申請\", \"office\": \"總務處\", \"assignee\": \"demo_office_general\", \"applicant_username\": \"student1\", \"applicant_role\": \"學生\", \"answers\": {\"設備位置\": \"【示範】設備位置：操作練習用\", \"故障情形\": \"【示範】故障情形：操作練習用\"}, \"workflow\": [{\"name\": \"報修受理與派工\", \"office\": \"總務處\", \"checks\": [\"確認故障位置\", \"安排處理人員\"]}, {\"name\": \"修繕與驗收\", \"office\": \"總務處\", \"checks\": [\"記錄處理情形\", \"確認設備恢復狀態\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"故障照片（可於補件時補交）\"], \"status\": \"處理中\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:36:16\", \"updated_at\": \"2026-10-21 09:36:16\", \"revision\": 2, \"requirements\": [], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:16\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"總務處\", \"assignee\": \"\"}, {\"at\": \"2026-10-21 09:36:16\", \"actor\": \"總務處示範承辦人\", \"username\": \"demo_office_general\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"總務處\", \"assignee\": \"demo_office_general\"}], \"files\": []}', '2026-10-21 01:36:16'),
(33, 'admin_cases', '9', '要求補件', '總務處示範承辦人', '教職員', '127.0.0.1', '{\"id\": 9, \"student_id\": \"S112001\", \"student_name\": \"王小明\", \"title\": \"【處室示範】總務處｜待補件：可用申請帳號補交\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"設備報修申請\", \"office\": \"總務處\", \"assignee\": \"demo_office_general\", \"applicant_username\": \"student1\", \"applicant_role\": \"學生\", \"answers\": {\"設備位置\": \"【示範】設備位置：操作練習用\", \"故障情形\": \"【示範】故障情形：操作練習用\"}, \"workflow\": [{\"name\": \"報修受理與派工\", \"office\": \"總務處\", \"checks\": [\"確認故障位置\", \"安排處理人員\"]}, {\"name\": \"修繕與驗收\", \"office\": \"總務處\", \"checks\": [\"記錄處理情形\", \"確認設備恢復狀態\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"故障照片（可於補件時補交）\"], \"status\": \"處理中\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:36:16\", \"updated_at\": \"2026-10-21 09:36:16\", \"revision\": 2, \"requirements\": [], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:16\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"總務處\", \"assignee\": \"\"}, {\"at\": \"2026-10-21 09:36:16\", \"actor\": \"總務處示範承辦人\", \"username\": \"demo_office_general\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"總務處\", \"assignee\": \"demo_office_general\"}], \"files\": []}', '{\"id\": 9, \"student_id\": \"S112001\", \"student_name\": \"王小明\", \"title\": \"【處室示範】總務處｜待補件：可用申請帳號補交\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"設備報修申請\", \"office\": \"總務處\", \"assignee\": \"demo_office_general\", \"applicant_username\": \"student1\", \"applicant_role\": \"學生\", \"answers\": {\"設備位置\": \"【示範】設備位置：操作練習用\", \"故障情形\": \"【示範】故障情形：操作練習用\"}, \"workflow\": [{\"name\": \"報修受理與派工\", \"office\": \"總務處\", \"checks\": [\"確認故障位置\", \"安排處理人員\"]}, {\"name\": \"修繕與驗收\", \"office\": \"總務處\", \"checks\": [\"記錄處理情形\", \"確認設備恢復狀態\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"故障照片（可於補件時補交）\"], \"status\": \"待補件\", \"due_date\": \"2026-10-26\", \"created_at\": \"2026-10-21 09:36:16\", \"updated_at\": \"2026-10-21 09:36:16\", \"revision\": 3, \"requirements\": [\"請補充設備位置\", \"請確認聯絡與交付方式\"], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:16\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"總務處\", \"assignee\": \"\"}, {\"at\": \"2026-10-21 09:36:16\", \"actor\": \"總務處示範承辦人\", \"username\": \"demo_office_general\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"總務處\", \"assignee\": \"demo_office_general\"}, {\"at\": \"2026-10-21 09:36:16\", \"actor\": \"總務處示範承辦人\", \"username\": \"demo_office_general\", \"action\": \"要求補件\", \"note\": \"【示範】資料尚待補充，可用申請帳號練習補件。\\n應補資料：請補充設備位置、請確認聯絡與交付方式\\n期限：2026-10-26\", \"status\": \"待補件\", \"office\": \"總務處\", \"assignee\": \"demo_office_general\"}], \"files\": []}', '2026-10-21 01:36:16'),
(34, 'admin_cases', '11', '受理案件', '研究發展處示範承辦人', '教職員', '127.0.0.1', '{\"id\": 11, \"student_id\": \"S112001\", \"student_name\": \"王小明\", \"title\": \"【處室示範】研究發展處｜處理中：可逐關檢核\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"實習文件審查\", \"office\": \"研究發展處\", \"assignee\": \"\", \"applicant_username\": \"student1\", \"applicant_role\": \"學生\", \"answers\": {\"實習單位\": \"【示範】實習單位：操作練習用\", \"預計實習期間\": \"【示範】預計實習期間：操作練習用\"}, \"workflow\": [{\"name\": \"實習資料檢核\", \"office\": \"研究發展處\", \"checks\": [\"確認實習資料\", \"確認聯繫窗口\"]}, {\"name\": \"實習安排確認\", \"office\": \"研究發展處\", \"checks\": [\"確認安排與申請一致\", \"記錄後續聯繫事項\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"實習計畫\", \"單位聯繫資料\"], \"status\": \"待受理\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:36:16\", \"updated_at\": \"2026-10-21 09:36:16\", \"revision\": 1, \"requirements\": [], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:16\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"研究發展處\", \"assignee\": \"\"}], \"files\": []}', '{\"id\": 11, \"student_id\": \"S112001\", \"student_name\": \"王小明\", \"title\": \"【處室示範】研究發展處｜處理中：可逐關檢核\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"實習文件審查\", \"office\": \"研究發展處\", \"assignee\": \"demo_office_research\", \"applicant_username\": \"student1\", \"applicant_role\": \"學生\", \"answers\": {\"實習單位\": \"【示範】實習單位：操作練習用\", \"預計實習期間\": \"【示範】預計實習期間：操作練習用\"}, \"workflow\": [{\"name\": \"實習資料檢核\", \"office\": \"研究發展處\", \"checks\": [\"確認實習資料\", \"確認聯繫窗口\"]}, {\"name\": \"實習安排確認\", \"office\": \"研究發展處\", \"checks\": [\"確認安排與申請一致\", \"記錄後續聯繫事項\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"實習計畫\", \"單位聯繫資料\"], \"status\": \"處理中\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:36:16\", \"updated_at\": \"2026-10-21 09:36:16\", \"revision\": 2, \"requirements\": [], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:16\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"研究發展處\", \"assignee\": \"\"}, {\"at\": \"2026-10-21 09:36:16\", \"actor\": \"研究發展處示範承辦人\", \"username\": \"demo_office_research\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"研究發展處\", \"assignee\": \"demo_office_research\"}], \"files\": []}', '2026-10-21 01:36:16'),
(35, 'admin_cases', '12', '受理案件', '研究發展處示範承辦人', '教職員', '127.0.0.1', '{\"id\": 12, \"student_id\": \"S112001\", \"student_name\": \"王小明\", \"title\": \"【處室示範】研究發展處｜待補件：可用申請帳號補交\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"實習文件審查\", \"office\": \"研究發展處\", \"assignee\": \"\", \"applicant_username\": \"student1\", \"applicant_role\": \"學生\", \"answers\": {\"實習單位\": \"【示範】實習單位：操作練習用\", \"預計實習期間\": \"【示範】預計實習期間：操作練習用\"}, \"workflow\": [{\"name\": \"實習資料檢核\", \"office\": \"研究發展處\", \"checks\": [\"確認實習資料\", \"確認聯繫窗口\"]}, {\"name\": \"實習安排確認\", \"office\": \"研究發展處\", \"checks\": [\"確認安排與申請一致\", \"記錄後續聯繫事項\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"實習計畫\", \"單位聯繫資料\"], \"status\": \"待受理\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:36:16\", \"updated_at\": \"2026-10-21 09:36:16\", \"revision\": 1, \"requirements\": [], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:16\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"研究發展處\", \"assignee\": \"\"}], \"files\": []}', '{\"id\": 12, \"student_id\": \"S112001\", \"student_name\": \"王小明\", \"title\": \"【處室示範】研究發展處｜待補件：可用申請帳號補交\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"實習文件審查\", \"office\": \"研究發展處\", \"assignee\": \"demo_office_research\", \"applicant_username\": \"student1\", \"applicant_role\": \"學生\", \"answers\": {\"實習單位\": \"【示範】實習單位：操作練習用\", \"預計實習期間\": \"【示範】預計實習期間：操作練習用\"}, \"workflow\": [{\"name\": \"實習資料檢核\", \"office\": \"研究發展處\", \"checks\": [\"確認實習資料\", \"確認聯繫窗口\"]}, {\"name\": \"實習安排確認\", \"office\": \"研究發展處\", \"checks\": [\"確認安排與申請一致\", \"記錄後續聯繫事項\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"實習計畫\", \"單位聯繫資料\"], \"status\": \"處理中\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:36:16\", \"updated_at\": \"2026-10-21 09:36:16\", \"revision\": 2, \"requirements\": [], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:16\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"研究發展處\", \"assignee\": \"\"}, {\"at\": \"2026-10-21 09:36:16\", \"actor\": \"研究發展處示範承辦人\", \"username\": \"demo_office_research\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"研究發展處\", \"assignee\": \"demo_office_research\"}], \"files\": []}', '2026-10-21 01:36:16'),
(36, 'admin_cases', '12', '要求補件', '研究發展處示範承辦人', '教職員', '127.0.0.1', '{\"id\": 12, \"student_id\": \"S112001\", \"student_name\": \"王小明\", \"title\": \"【處室示範】研究發展處｜待補件：可用申請帳號補交\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"實習文件審查\", \"office\": \"研究發展處\", \"assignee\": \"demo_office_research\", \"applicant_username\": \"student1\", \"applicant_role\": \"學生\", \"answers\": {\"實習單位\": \"【示範】實習單位：操作練習用\", \"預計實習期間\": \"【示範】預計實習期間：操作練習用\"}, \"workflow\": [{\"name\": \"實習資料檢核\", \"office\": \"研究發展處\", \"checks\": [\"確認實習資料\", \"確認聯繫窗口\"]}, {\"name\": \"實習安排確認\", \"office\": \"研究發展處\", \"checks\": [\"確認安排與申請一致\", \"記錄後續聯繫事項\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"實習計畫\", \"單位聯繫資料\"], \"status\": \"處理中\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:36:16\", \"updated_at\": \"2026-10-21 09:36:16\", \"revision\": 2, \"requirements\": [], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:16\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"研究發展處\", \"assignee\": \"\"}, {\"at\": \"2026-10-21 09:36:16\", \"actor\": \"研究發展處示範承辦人\", \"username\": \"demo_office_research\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"研究發展處\", \"assignee\": \"demo_office_research\"}], \"files\": []}', '{\"id\": 12, \"student_id\": \"S112001\", \"student_name\": \"王小明\", \"title\": \"【處室示範】研究發展處｜待補件：可用申請帳號補交\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"實習文件審查\", \"office\": \"研究發展處\", \"assignee\": \"demo_office_research\", \"applicant_username\": \"student1\", \"applicant_role\": \"學生\", \"answers\": {\"實習單位\": \"【示範】實習單位：操作練習用\", \"預計實習期間\": \"【示範】預計實習期間：操作練習用\"}, \"workflow\": [{\"name\": \"實習資料檢核\", \"office\": \"研究發展處\", \"checks\": [\"確認實習資料\", \"確認聯繫窗口\"]}, {\"name\": \"實習安排確認\", \"office\": \"研究發展處\", \"checks\": [\"確認安排與申請一致\", \"記錄後續聯繫事項\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"實習計畫\", \"單位聯繫資料\"], \"status\": \"待補件\", \"due_date\": \"2026-10-26\", \"created_at\": \"2026-10-21 09:36:16\", \"updated_at\": \"2026-10-21 09:36:16\", \"revision\": 3, \"requirements\": [\"請補充實習單位\", \"請確認聯絡與交付方式\"], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:16\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"研究發展處\", \"assignee\": \"\"}, {\"at\": \"2026-10-21 09:36:16\", \"actor\": \"研究發展處示範承辦人\", \"username\": \"demo_office_research\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"研究發展處\", \"assignee\": \"demo_office_research\"}, {\"at\": \"2026-10-21 09:36:16\", \"actor\": \"研究發展處示範承辦人\", \"username\": \"demo_office_research\", \"action\": \"要求補件\", \"note\": \"【示範】資料尚待補充，可用申請帳號練習補件。\\n應補資料：請補充實習單位、請確認聯絡與交付方式\\n期限：2026-10-26\", \"status\": \"待補件\", \"office\": \"研究發展處\", \"assignee\": \"demo_office_research\"}], \"files\": []}', '2026-10-21 01:36:16'),
(37, 'admin_cases', '14', '受理案件', '秘書室示範承辦人', '教職員', '127.0.0.1', '{\"id\": 14, \"student_id\": \"S112001\", \"student_name\": \"王小明\", \"title\": \"【處室示範】秘書室｜處理中：可逐關檢核\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"校務公文諮詢\", \"office\": \"秘書室\", \"assignee\": \"\", \"applicant_username\": \"student1\", \"applicant_role\": \"學生\", \"answers\": {\"來文主旨\": \"【示範】來文主旨：操作練習用\", \"洽詢事項\": \"【示範】洽詢事項：操作練習用\"}, \"workflow\": [{\"name\": \"收件與業務判別\", \"office\": \"秘書室\", \"checks\": [\"確認洽詢內容\", \"確認承辦窗口\"]}, {\"name\": \"回覆與歸檔\", \"office\": \"秘書室\", \"checks\": [\"確認回覆內容\", \"保留辦理紀錄\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"相關來文或說明\"], \"status\": \"待受理\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:36:16\", \"updated_at\": \"2026-10-21 09:36:16\", \"revision\": 1, \"requirements\": [], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:16\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"秘書室\", \"assignee\": \"\"}], \"files\": []}', '{\"id\": 14, \"student_id\": \"S112001\", \"student_name\": \"王小明\", \"title\": \"【處室示範】秘書室｜處理中：可逐關檢核\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"校務公文諮詢\", \"office\": \"秘書室\", \"assignee\": \"demo_office_secretary\", \"applicant_username\": \"student1\", \"applicant_role\": \"學生\", \"answers\": {\"來文主旨\": \"【示範】來文主旨：操作練習用\", \"洽詢事項\": \"【示範】洽詢事項：操作練習用\"}, \"workflow\": [{\"name\": \"收件與業務判別\", \"office\": \"秘書室\", \"checks\": [\"確認洽詢內容\", \"確認承辦窗口\"]}, {\"name\": \"回覆與歸檔\", \"office\": \"秘書室\", \"checks\": [\"確認回覆內容\", \"保留辦理紀錄\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"相關來文或說明\"], \"status\": \"處理中\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:36:16\", \"updated_at\": \"2026-10-21 09:36:17\", \"revision\": 2, \"requirements\": [], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:16\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"秘書室\", \"assignee\": \"\"}, {\"at\": \"2026-10-21 09:36:17\", \"actor\": \"秘書室示範承辦人\", \"username\": \"demo_office_secretary\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"秘書室\", \"assignee\": \"demo_office_secretary\"}], \"files\": []}', '2026-10-21 01:36:17'),
(38, 'admin_cases', '15', '受理案件', '秘書室示範承辦人', '教職員', '127.0.0.1', '{\"id\": 15, \"student_id\": \"S112001\", \"student_name\": \"王小明\", \"title\": \"【處室示範】秘書室｜待補件：可用申請帳號補交\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"校務公文諮詢\", \"office\": \"秘書室\", \"assignee\": \"\", \"applicant_username\": \"student1\", \"applicant_role\": \"學生\", \"answers\": {\"來文主旨\": \"【示範】來文主旨：操作練習用\", \"洽詢事項\": \"【示範】洽詢事項：操作練習用\"}, \"workflow\": [{\"name\": \"收件與業務判別\", \"office\": \"秘書室\", \"checks\": [\"確認洽詢內容\", \"確認承辦窗口\"]}, {\"name\": \"回覆與歸檔\", \"office\": \"秘書室\", \"checks\": [\"確認回覆內容\", \"保留辦理紀錄\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"相關來文或說明\"], \"status\": \"待受理\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:36:17\", \"updated_at\": \"2026-10-21 09:36:17\", \"revision\": 1, \"requirements\": [], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:17\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"秘書室\", \"assignee\": \"\"}], \"files\": []}', '{\"id\": 15, \"student_id\": \"S112001\", \"student_name\": \"王小明\", \"title\": \"【處室示範】秘書室｜待補件：可用申請帳號補交\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"校務公文諮詢\", \"office\": \"秘書室\", \"assignee\": \"demo_office_secretary\", \"applicant_username\": \"student1\", \"applicant_role\": \"學生\", \"answers\": {\"來文主旨\": \"【示範】來文主旨：操作練習用\", \"洽詢事項\": \"【示範】洽詢事項：操作練習用\"}, \"workflow\": [{\"name\": \"收件與業務判別\", \"office\": \"秘書室\", \"checks\": [\"確認洽詢內容\", \"確認承辦窗口\"]}, {\"name\": \"回覆與歸檔\", \"office\": \"秘書室\", \"checks\": [\"確認回覆內容\", \"保留辦理紀錄\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"相關來文或說明\"], \"status\": \"處理中\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:36:17\", \"updated_at\": \"2026-10-21 09:36:17\", \"revision\": 2, \"requirements\": [], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:17\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"秘書室\", \"assignee\": \"\"}, {\"at\": \"2026-10-21 09:36:17\", \"actor\": \"秘書室示範承辦人\", \"username\": \"demo_office_secretary\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"秘書室\", \"assignee\": \"demo_office_secretary\"}], \"files\": []}', '2026-10-21 01:36:17'),
(39, 'admin_cases', '15', '要求補件', '秘書室示範承辦人', '教職員', '127.0.0.1', '{\"id\": 15, \"student_id\": \"S112001\", \"student_name\": \"王小明\", \"title\": \"【處室示範】秘書室｜待補件：可用申請帳號補交\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"校務公文諮詢\", \"office\": \"秘書室\", \"assignee\": \"demo_office_secretary\", \"applicant_username\": \"student1\", \"applicant_role\": \"學生\", \"answers\": {\"來文主旨\": \"【示範】來文主旨：操作練習用\", \"洽詢事項\": \"【示範】洽詢事項：操作練習用\"}, \"workflow\": [{\"name\": \"收件與業務判別\", \"office\": \"秘書室\", \"checks\": [\"確認洽詢內容\", \"確認承辦窗口\"]}, {\"name\": \"回覆與歸檔\", \"office\": \"秘書室\", \"checks\": [\"確認回覆內容\", \"保留辦理紀錄\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"相關來文或說明\"], \"status\": \"處理中\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:36:17\", \"updated_at\": \"2026-10-21 09:36:17\", \"revision\": 2, \"requirements\": [], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:17\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"秘書室\", \"assignee\": \"\"}, {\"at\": \"2026-10-21 09:36:17\", \"actor\": \"秘書室示範承辦人\", \"username\": \"demo_office_secretary\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"秘書室\", \"assignee\": \"demo_office_secretary\"}], \"files\": []}', '{\"id\": 15, \"student_id\": \"S112001\", \"student_name\": \"王小明\", \"title\": \"【處室示範】秘書室｜待補件：可用申請帳號補交\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"校務公文諮詢\", \"office\": \"秘書室\", \"assignee\": \"demo_office_secretary\", \"applicant_username\": \"student1\", \"applicant_role\": \"學生\", \"answers\": {\"來文主旨\": \"【示範】來文主旨：操作練習用\", \"洽詢事項\": \"【示範】洽詢事項：操作練習用\"}, \"workflow\": [{\"name\": \"收件與業務判別\", \"office\": \"秘書室\", \"checks\": [\"確認洽詢內容\", \"確認承辦窗口\"]}, {\"name\": \"回覆與歸檔\", \"office\": \"秘書室\", \"checks\": [\"確認回覆內容\", \"保留辦理紀錄\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"相關來文或說明\"], \"status\": \"待補件\", \"due_date\": \"2026-10-26\", \"created_at\": \"2026-10-21 09:36:17\", \"updated_at\": \"2026-10-21 09:36:17\", \"revision\": 3, \"requirements\": [\"請補充來文主旨\", \"請確認聯絡與交付方式\"], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:17\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"秘書室\", \"assignee\": \"\"}, {\"at\": \"2026-10-21 09:36:17\", \"actor\": \"秘書室示範承辦人\", \"username\": \"demo_office_secretary\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"秘書室\", \"assignee\": \"demo_office_secretary\"}, {\"at\": \"2026-10-21 09:36:17\", \"actor\": \"秘書室示範承辦人\", \"username\": \"demo_office_secretary\", \"action\": \"要求補件\", \"note\": \"【示範】資料尚待補充，可用申請帳號練習補件。\\n應補資料：請補充來文主旨、請確認聯絡與交付方式\\n期限：2026-10-26\", \"status\": \"待補件\", \"office\": \"秘書室\", \"assignee\": \"demo_office_secretary\"}], \"files\": []}', '2026-10-21 01:36:17'),
(40, 'admin_cases', '17', '受理案件', '資訊暨圖書中心示範承辦人', '教職員', '127.0.0.1', '{\"id\": 17, \"student_id\": \"S112001\", \"student_name\": \"王小明\", \"title\": \"【處室示範】資訊暨圖書中心｜處理中：可逐關檢核\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"校園帳號與資源服務\", \"office\": \"資訊暨圖書中心\", \"assignee\": \"\", \"applicant_username\": \"student1\", \"applicant_role\": \"學生\", \"answers\": {\"服務項目\": \"【示範】服務項目：操作練習用\", \"使用情境\": \"【示範】使用情境：操作練習用\"}, \"workflow\": [{\"name\": \"問題分類與身分確認\", \"office\": \"資訊暨圖書中心\", \"checks\": [\"核對申請人身分\", \"確認服務項目\"]}, {\"name\": \"服務處理\", \"office\": \"資訊暨圖書中心\", \"checks\": [\"記錄處理步驟\", \"確認服務可使用\"]}, {\"name\": \"回覆與追蹤\", \"office\": \"資訊暨圖書中心\", \"checks\": [\"回覆使用方式\", \"記錄確認結果\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"問題畫面或說明\"], \"status\": \"待受理\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:36:17\", \"updated_at\": \"2026-10-21 09:36:17\", \"revision\": 1, \"requirements\": [], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:17\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"資訊暨圖書中心\", \"assignee\": \"\"}], \"files\": []}', '{\"id\": 17, \"student_id\": \"S112001\", \"student_name\": \"王小明\", \"title\": \"【處室示範】資訊暨圖書中心｜處理中：可逐關檢核\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"校園帳號與資源服務\", \"office\": \"資訊暨圖書中心\", \"assignee\": \"demo_office_library\", \"applicant_username\": \"student1\", \"applicant_role\": \"學生\", \"answers\": {\"服務項目\": \"【示範】服務項目：操作練習用\", \"使用情境\": \"【示範】使用情境：操作練習用\"}, \"workflow\": [{\"name\": \"問題分類與身分確認\", \"office\": \"資訊暨圖書中心\", \"checks\": [\"核對申請人身分\", \"確認服務項目\"]}, {\"name\": \"服務處理\", \"office\": \"資訊暨圖書中心\", \"checks\": [\"記錄處理步驟\", \"確認服務可使用\"]}, {\"name\": \"回覆與追蹤\", \"office\": \"資訊暨圖書中心\", \"checks\": [\"回覆使用方式\", \"記錄確認結果\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"問題畫面或說明\"], \"status\": \"處理中\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:36:17\", \"updated_at\": \"2026-10-21 09:36:17\", \"revision\": 2, \"requirements\": [], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:17\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"資訊暨圖書中心\", \"assignee\": \"\"}, {\"at\": \"2026-10-21 09:36:17\", \"actor\": \"資訊暨圖書中心示範承辦人\", \"username\": \"demo_office_library\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"資訊暨圖書中心\", \"assignee\": \"demo_office_library\"}], \"files\": []}', '2026-10-21 01:36:17'),
(41, 'admin_cases', '18', '受理案件', '資訊暨圖書中心示範承辦人', '教職員', '127.0.0.1', '{\"id\": 18, \"student_id\": \"S112001\", \"student_name\": \"王小明\", \"title\": \"【處室示範】資訊暨圖書中心｜待補件：可用申請帳號補交\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"校園帳號與資源服務\", \"office\": \"資訊暨圖書中心\", \"assignee\": \"\", \"applicant_username\": \"student1\", \"applicant_role\": \"學生\", \"answers\": {\"服務項目\": \"【示範】服務項目：操作練習用\", \"使用情境\": \"【示範】使用情境：操作練習用\"}, \"workflow\": [{\"name\": \"問題分類與身分確認\", \"office\": \"資訊暨圖書中心\", \"checks\": [\"核對申請人身分\", \"確認服務項目\"]}, {\"name\": \"服務處理\", \"office\": \"資訊暨圖書中心\", \"checks\": [\"記錄處理步驟\", \"確認服務可使用\"]}, {\"name\": \"回覆與追蹤\", \"office\": \"資訊暨圖書中心\", \"checks\": [\"回覆使用方式\", \"記錄確認結果\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"問題畫面或說明\"], \"status\": \"待受理\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:36:17\", \"updated_at\": \"2026-10-21 09:36:17\", \"revision\": 1, \"requirements\": [], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:17\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"資訊暨圖書中心\", \"assignee\": \"\"}], \"files\": []}', '{\"id\": 18, \"student_id\": \"S112001\", \"student_name\": \"王小明\", \"title\": \"【處室示範】資訊暨圖書中心｜待補件：可用申請帳號補交\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"校園帳號與資源服務\", \"office\": \"資訊暨圖書中心\", \"assignee\": \"demo_office_library\", \"applicant_username\": \"student1\", \"applicant_role\": \"學生\", \"answers\": {\"服務項目\": \"【示範】服務項目：操作練習用\", \"使用情境\": \"【示範】使用情境：操作練習用\"}, \"workflow\": [{\"name\": \"問題分類與身分確認\", \"office\": \"資訊暨圖書中心\", \"checks\": [\"核對申請人身分\", \"確認服務項目\"]}, {\"name\": \"服務處理\", \"office\": \"資訊暨圖書中心\", \"checks\": [\"記錄處理步驟\", \"確認服務可使用\"]}, {\"name\": \"回覆與追蹤\", \"office\": \"資訊暨圖書中心\", \"checks\": [\"回覆使用方式\", \"記錄確認結果\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"問題畫面或說明\"], \"status\": \"處理中\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:36:17\", \"updated_at\": \"2026-10-21 09:36:17\", \"revision\": 2, \"requirements\": [], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:17\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"資訊暨圖書中心\", \"assignee\": \"\"}, {\"at\": \"2026-10-21 09:36:17\", \"actor\": \"資訊暨圖書中心示範承辦人\", \"username\": \"demo_office_library\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"資訊暨圖書中心\", \"assignee\": \"demo_office_library\"}], \"files\": []}', '2026-10-21 01:36:17'),
(42, 'admin_cases', '18', '要求補件', '資訊暨圖書中心示範承辦人', '教職員', '127.0.0.1', '{\"id\": 18, \"student_id\": \"S112001\", \"student_name\": \"王小明\", \"title\": \"【處室示範】資訊暨圖書中心｜待補件：可用申請帳號補交\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"校園帳號與資源服務\", \"office\": \"資訊暨圖書中心\", \"assignee\": \"demo_office_library\", \"applicant_username\": \"student1\", \"applicant_role\": \"學生\", \"answers\": {\"服務項目\": \"【示範】服務項目：操作練習用\", \"使用情境\": \"【示範】使用情境：操作練習用\"}, \"workflow\": [{\"name\": \"問題分類與身分確認\", \"office\": \"資訊暨圖書中心\", \"checks\": [\"核對申請人身分\", \"確認服務項目\"]}, {\"name\": \"服務處理\", \"office\": \"資訊暨圖書中心\", \"checks\": [\"記錄處理步驟\", \"確認服務可使用\"]}, {\"name\": \"回覆與追蹤\", \"office\": \"資訊暨圖書中心\", \"checks\": [\"回覆使用方式\", \"記錄確認結果\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"問題畫面或說明\"], \"status\": \"處理中\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:36:17\", \"updated_at\": \"2026-10-21 09:36:17\", \"revision\": 2, \"requirements\": [], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:17\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"資訊暨圖書中心\", \"assignee\": \"\"}, {\"at\": \"2026-10-21 09:36:17\", \"actor\": \"資訊暨圖書中心示範承辦人\", \"username\": \"demo_office_library\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"資訊暨圖書中心\", \"assignee\": \"demo_office_library\"}], \"files\": []}', '{\"id\": 18, \"student_id\": \"S112001\", \"student_name\": \"王小明\", \"title\": \"【處室示範】資訊暨圖書中心｜待補件：可用申請帳號補交\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"校園帳號與資源服務\", \"office\": \"資訊暨圖書中心\", \"assignee\": \"demo_office_library\", \"applicant_username\": \"student1\", \"applicant_role\": \"學生\", \"answers\": {\"服務項目\": \"【示範】服務項目：操作練習用\", \"使用情境\": \"【示範】使用情境：操作練習用\"}, \"workflow\": [{\"name\": \"問題分類與身分確認\", \"office\": \"資訊暨圖書中心\", \"checks\": [\"核對申請人身分\", \"確認服務項目\"]}, {\"name\": \"服務處理\", \"office\": \"資訊暨圖書中心\", \"checks\": [\"記錄處理步驟\", \"確認服務可使用\"]}, {\"name\": \"回覆與追蹤\", \"office\": \"資訊暨圖書中心\", \"checks\": [\"回覆使用方式\", \"記錄確認結果\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"問題畫面或說明\"], \"status\": \"待補件\", \"due_date\": \"2026-10-26\", \"created_at\": \"2026-10-21 09:36:17\", \"updated_at\": \"2026-10-21 09:36:17\", \"revision\": 3, \"requirements\": [\"請補充服務項目\", \"請確認聯絡與交付方式\"], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:17\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"資訊暨圖書中心\", \"assignee\": \"\"}, {\"at\": \"2026-10-21 09:36:17\", \"actor\": \"資訊暨圖書中心示範承辦人\", \"username\": \"demo_office_library\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"資訊暨圖書中心\", \"assignee\": \"demo_office_library\"}, {\"at\": \"2026-10-21 09:36:17\", \"actor\": \"資訊暨圖書中心示範承辦人\", \"username\": \"demo_office_library\", \"action\": \"要求補件\", \"note\": \"【示範】資料尚待補充，可用申請帳號練習補件。\\n應補資料：請補充服務項目、請確認聯絡與交付方式\\n期限：2026-10-26\", \"status\": \"待補件\", \"office\": \"資訊暨圖書中心\", \"assignee\": \"demo_office_library\"}], \"files\": []}', '2026-10-21 01:36:17'),
(43, 'admin_cases', '20', '受理案件', '會計室示範承辦人', '教職員', '127.0.0.1', '{\"id\": 20, \"student_id\": null, \"student_name\": \"周立威 (教務處職員)\", \"title\": \"【處室示範】會計室｜處理中：可逐關檢核\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"經費核銷資料檢核\", \"office\": \"會計室\", \"assignee\": \"\", \"applicant_username\": \"staff1\", \"applicant_role\": \"教職員\", \"answers\": {\"經費來源\": \"【示範】經費來源：操作練習用\", \"金額與用途\": \"【示範】金額與用途：操作練習用\"}, \"workflow\": [{\"name\": \"憑證初核\", \"office\": \"會計室\", \"checks\": [\"確認支出用途\", \"確認憑證完整\"]}, {\"name\": \"預算與科目核對\", \"office\": \"會計室\", \"checks\": [\"核對經費來源\", \"確認會計科目\"]}, {\"name\": \"核對結果登錄\", \"office\": \"會計室\", \"checks\": [\"登錄檢核結果\", \"交付後續辦理事項\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"支出說明\", \"收據或發票影本\"], \"status\": \"待受理\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:36:18\", \"updated_at\": \"2026-10-21 09:36:18\", \"revision\": 1, \"requirements\": [], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:18\", \"actor\": \"周立威 (教務處職員)\", \"username\": \"staff1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"會計室\", \"assignee\": \"\"}], \"files\": []}', '{\"id\": 20, \"student_id\": null, \"student_name\": \"周立威 (教務處職員)\", \"title\": \"【處室示範】會計室｜處理中：可逐關檢核\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"經費核銷資料檢核\", \"office\": \"會計室\", \"assignee\": \"demo_office_accounting\", \"applicant_username\": \"staff1\", \"applicant_role\": \"教職員\", \"answers\": {\"經費來源\": \"【示範】經費來源：操作練習用\", \"金額與用途\": \"【示範】金額與用途：操作練習用\"}, \"workflow\": [{\"name\": \"憑證初核\", \"office\": \"會計室\", \"checks\": [\"確認支出用途\", \"確認憑證完整\"]}, {\"name\": \"預算與科目核對\", \"office\": \"會計室\", \"checks\": [\"核對經費來源\", \"確認會計科目\"]}, {\"name\": \"核對結果登錄\", \"office\": \"會計室\", \"checks\": [\"登錄檢核結果\", \"交付後續辦理事項\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"支出說明\", \"收據或發票影本\"], \"status\": \"處理中\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:36:18\", \"updated_at\": \"2026-10-21 09:36:18\", \"revision\": 2, \"requirements\": [], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:18\", \"actor\": \"周立威 (教務處職員)\", \"username\": \"staff1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"會計室\", \"assignee\": \"\"}, {\"at\": \"2026-10-21 09:36:18\", \"actor\": \"會計室示範承辦人\", \"username\": \"demo_office_accounting\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"會計室\", \"assignee\": \"demo_office_accounting\"}], \"files\": []}', '2026-10-21 01:36:18'),
(44, 'admin_cases', '21', '受理案件', '會計室示範承辦人', '教職員', '127.0.0.1', '{\"id\": 21, \"student_id\": null, \"student_name\": \"周立威 (教務處職員)\", \"title\": \"【處室示範】會計室｜待補件：可用申請帳號補交\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"經費核銷資料檢核\", \"office\": \"會計室\", \"assignee\": \"\", \"applicant_username\": \"staff1\", \"applicant_role\": \"教職員\", \"answers\": {\"經費來源\": \"【示範】經費來源：操作練習用\", \"金額與用途\": \"【示範】金額與用途：操作練習用\"}, \"workflow\": [{\"name\": \"憑證初核\", \"office\": \"會計室\", \"checks\": [\"確認支出用途\", \"確認憑證完整\"]}, {\"name\": \"預算與科目核對\", \"office\": \"會計室\", \"checks\": [\"核對經費來源\", \"確認會計科目\"]}, {\"name\": \"核對結果登錄\", \"office\": \"會計室\", \"checks\": [\"登錄檢核結果\", \"交付後續辦理事項\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"支出說明\", \"收據或發票影本\"], \"status\": \"待受理\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:36:18\", \"updated_at\": \"2026-10-21 09:36:18\", \"revision\": 1, \"requirements\": [], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:18\", \"actor\": \"周立威 (教務處職員)\", \"username\": \"staff1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"會計室\", \"assignee\": \"\"}], \"files\": []}', '{\"id\": 21, \"student_id\": null, \"student_name\": \"周立威 (教務處職員)\", \"title\": \"【處室示範】會計室｜待補件：可用申請帳號補交\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"經費核銷資料檢核\", \"office\": \"會計室\", \"assignee\": \"demo_office_accounting\", \"applicant_username\": \"staff1\", \"applicant_role\": \"教職員\", \"answers\": {\"經費來源\": \"【示範】經費來源：操作練習用\", \"金額與用途\": \"【示範】金額與用途：操作練習用\"}, \"workflow\": [{\"name\": \"憑證初核\", \"office\": \"會計室\", \"checks\": [\"確認支出用途\", \"確認憑證完整\"]}, {\"name\": \"預算與科目核對\", \"office\": \"會計室\", \"checks\": [\"核對經費來源\", \"確認會計科目\"]}, {\"name\": \"核對結果登錄\", \"office\": \"會計室\", \"checks\": [\"登錄檢核結果\", \"交付後續辦理事項\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"支出說明\", \"收據或發票影本\"], \"status\": \"處理中\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:36:18\", \"updated_at\": \"2026-10-21 09:36:18\", \"revision\": 2, \"requirements\": [], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:18\", \"actor\": \"周立威 (教務處職員)\", \"username\": \"staff1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"會計室\", \"assignee\": \"\"}, {\"at\": \"2026-10-21 09:36:18\", \"actor\": \"會計室示範承辦人\", \"username\": \"demo_office_accounting\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"會計室\", \"assignee\": \"demo_office_accounting\"}], \"files\": []}', '2026-10-21 01:36:18'),
(45, 'admin_cases', '21', '要求補件', '會計室示範承辦人', '教職員', '127.0.0.1', '{\"id\": 21, \"student_id\": null, \"student_name\": \"周立威 (教務處職員)\", \"title\": \"【處室示範】會計室｜待補件：可用申請帳號補交\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"經費核銷資料檢核\", \"office\": \"會計室\", \"assignee\": \"demo_office_accounting\", \"applicant_username\": \"staff1\", \"applicant_role\": \"教職員\", \"answers\": {\"經費來源\": \"【示範】經費來源：操作練習用\", \"金額與用途\": \"【示範】金額與用途：操作練習用\"}, \"workflow\": [{\"name\": \"憑證初核\", \"office\": \"會計室\", \"checks\": [\"確認支出用途\", \"確認憑證完整\"]}, {\"name\": \"預算與科目核對\", \"office\": \"會計室\", \"checks\": [\"核對經費來源\", \"確認會計科目\"]}, {\"name\": \"核對結果登錄\", \"office\": \"會計室\", \"checks\": [\"登錄檢核結果\", \"交付後續辦理事項\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"支出說明\", \"收據或發票影本\"], \"status\": \"處理中\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:36:18\", \"updated_at\": \"2026-10-21 09:36:18\", \"revision\": 2, \"requirements\": [], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:18\", \"actor\": \"周立威 (教務處職員)\", \"username\": \"staff1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"會計室\", \"assignee\": \"\"}, {\"at\": \"2026-10-21 09:36:18\", \"actor\": \"會計室示範承辦人\", \"username\": \"demo_office_accounting\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"會計室\", \"assignee\": \"demo_office_accounting\"}], \"files\": []}', '{\"id\": 21, \"student_id\": null, \"student_name\": \"周立威 (教務處職員)\", \"title\": \"【處室示範】會計室｜待補件：可用申請帳號補交\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"經費核銷資料檢核\", \"office\": \"會計室\", \"assignee\": \"demo_office_accounting\", \"applicant_username\": \"staff1\", \"applicant_role\": \"教職員\", \"answers\": {\"經費來源\": \"【示範】經費來源：操作練習用\", \"金額與用途\": \"【示範】金額與用途：操作練習用\"}, \"workflow\": [{\"name\": \"憑證初核\", \"office\": \"會計室\", \"checks\": [\"確認支出用途\", \"確認憑證完整\"]}, {\"name\": \"預算與科目核對\", \"office\": \"會計室\", \"checks\": [\"核對經費來源\", \"確認會計科目\"]}, {\"name\": \"核對結果登錄\", \"office\": \"會計室\", \"checks\": [\"登錄檢核結果\", \"交付後續辦理事項\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"支出說明\", \"收據或發票影本\"], \"status\": \"待補件\", \"due_date\": \"2026-10-26\", \"created_at\": \"2026-10-21 09:36:18\", \"updated_at\": \"2026-10-21 09:36:18\", \"revision\": 3, \"requirements\": [\"請補充經費來源\", \"請確認聯絡與交付方式\"], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:18\", \"actor\": \"周立威 (教務處職員)\", \"username\": \"staff1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"會計室\", \"assignee\": \"\"}, {\"at\": \"2026-10-21 09:36:18\", \"actor\": \"會計室示範承辦人\", \"username\": \"demo_office_accounting\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"會計室\", \"assignee\": \"demo_office_accounting\"}, {\"at\": \"2026-10-21 09:36:18\", \"actor\": \"會計室示範承辦人\", \"username\": \"demo_office_accounting\", \"action\": \"要求補件\", \"note\": \"【示範】資料尚待補充，可用申請帳號練習補件。\\n應補資料：請補充經費來源、請確認聯絡與交付方式\\n期限：2026-10-26\", \"status\": \"待補件\", \"office\": \"會計室\", \"assignee\": \"demo_office_accounting\"}], \"files\": []}', '2026-10-21 01:36:18'),
(46, 'admin_cases', '23', '受理案件', '人事室示範承辦人', '教職員', '127.0.0.1', '{\"id\": 23, \"student_id\": null, \"student_name\": \"周立威 (教務處職員)\", \"title\": \"【處室示範】人事室｜處理中：可逐關檢核\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"教職員在職證明申請\", \"office\": \"人事室\", \"assignee\": \"\", \"applicant_username\": \"staff1\", \"applicant_role\": \"教職員\", \"answers\": {\"申請用途\": \"【示範】申請用途：操作練習用\", \"領取方式\": \"【示範】領取方式：操作練習用\"}, \"workflow\": [{\"name\": \"人員資料確認\", \"office\": \"人事室\", \"checks\": [\"核對教職員身分\", \"確認用途\"]}, {\"name\": \"證明製發與交付\", \"office\": \"人事室\", \"checks\": [\"核對證明內容\", \"登錄交付結果\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"身分確認資料\"], \"status\": \"待受理\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:36:18\", \"updated_at\": \"2026-10-21 09:36:18\", \"revision\": 1, \"requirements\": [], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:18\", \"actor\": \"周立威 (教務處職員)\", \"username\": \"staff1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"人事室\", \"assignee\": \"\"}], \"files\": []}', '{\"id\": 23, \"student_id\": null, \"student_name\": \"周立威 (教務處職員)\", \"title\": \"【處室示範】人事室｜處理中：可逐關檢核\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"教職員在職證明申請\", \"office\": \"人事室\", \"assignee\": \"demo_office_personnel\", \"applicant_username\": \"staff1\", \"applicant_role\": \"教職員\", \"answers\": {\"申請用途\": \"【示範】申請用途：操作練習用\", \"領取方式\": \"【示範】領取方式：操作練習用\"}, \"workflow\": [{\"name\": \"人員資料確認\", \"office\": \"人事室\", \"checks\": [\"核對教職員身分\", \"確認用途\"]}, {\"name\": \"證明製發與交付\", \"office\": \"人事室\", \"checks\": [\"核對證明內容\", \"登錄交付結果\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"身分確認資料\"], \"status\": \"處理中\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:36:18\", \"updated_at\": \"2026-10-21 09:36:19\", \"revision\": 2, \"requirements\": [], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:18\", \"actor\": \"周立威 (教務處職員)\", \"username\": \"staff1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"人事室\", \"assignee\": \"\"}, {\"at\": \"2026-10-21 09:36:19\", \"actor\": \"人事室示範承辦人\", \"username\": \"demo_office_personnel\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"人事室\", \"assignee\": \"demo_office_personnel\"}], \"files\": []}', '2026-10-21 01:36:19'),
(47, 'admin_cases', '24', '受理案件', '人事室示範承辦人', '教職員', '127.0.0.1', '{\"id\": 24, \"student_id\": null, \"student_name\": \"周立威 (教務處職員)\", \"title\": \"【處室示範】人事室｜待補件：可用申請帳號補交\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"教職員在職證明申請\", \"office\": \"人事室\", \"assignee\": \"\", \"applicant_username\": \"staff1\", \"applicant_role\": \"教職員\", \"answers\": {\"申請用途\": \"【示範】申請用途：操作練習用\", \"領取方式\": \"【示範】領取方式：操作練習用\"}, \"workflow\": [{\"name\": \"人員資料確認\", \"office\": \"人事室\", \"checks\": [\"核對教職員身分\", \"確認用途\"]}, {\"name\": \"證明製發與交付\", \"office\": \"人事室\", \"checks\": [\"核對證明內容\", \"登錄交付結果\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"身分確認資料\"], \"status\": \"待受理\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:36:19\", \"updated_at\": \"2026-10-21 09:36:19\", \"revision\": 1, \"requirements\": [], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:19\", \"actor\": \"周立威 (教務處職員)\", \"username\": \"staff1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"人事室\", \"assignee\": \"\"}], \"files\": []}', '{\"id\": 24, \"student_id\": null, \"student_name\": \"周立威 (教務處職員)\", \"title\": \"【處室示範】人事室｜待補件：可用申請帳號補交\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"教職員在職證明申請\", \"office\": \"人事室\", \"assignee\": \"demo_office_personnel\", \"applicant_username\": \"staff1\", \"applicant_role\": \"教職員\", \"answers\": {\"申請用途\": \"【示範】申請用途：操作練習用\", \"領取方式\": \"【示範】領取方式：操作練習用\"}, \"workflow\": [{\"name\": \"人員資料確認\", \"office\": \"人事室\", \"checks\": [\"核對教職員身分\", \"確認用途\"]}, {\"name\": \"證明製發與交付\", \"office\": \"人事室\", \"checks\": [\"核對證明內容\", \"登錄交付結果\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"身分確認資料\"], \"status\": \"處理中\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:36:19\", \"updated_at\": \"2026-10-21 09:36:19\", \"revision\": 2, \"requirements\": [], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:19\", \"actor\": \"周立威 (教務處職員)\", \"username\": \"staff1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"人事室\", \"assignee\": \"\"}, {\"at\": \"2026-10-21 09:36:19\", \"actor\": \"人事室示範承辦人\", \"username\": \"demo_office_personnel\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"人事室\", \"assignee\": \"demo_office_personnel\"}], \"files\": []}', '2026-10-21 01:36:19'),
(48, 'admin_cases', '24', '要求補件', '人事室示範承辦人', '教職員', '127.0.0.1', '{\"id\": 24, \"student_id\": null, \"student_name\": \"周立威 (教務處職員)\", \"title\": \"【處室示範】人事室｜待補件：可用申請帳號補交\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"教職員在職證明申請\", \"office\": \"人事室\", \"assignee\": \"demo_office_personnel\", \"applicant_username\": \"staff1\", \"applicant_role\": \"教職員\", \"answers\": {\"申請用途\": \"【示範】申請用途：操作練習用\", \"領取方式\": \"【示範】領取方式：操作練習用\"}, \"workflow\": [{\"name\": \"人員資料確認\", \"office\": \"人事室\", \"checks\": [\"核對教職員身分\", \"確認用途\"]}, {\"name\": \"證明製發與交付\", \"office\": \"人事室\", \"checks\": [\"核對證明內容\", \"登錄交付結果\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"身分確認資料\"], \"status\": \"處理中\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:36:19\", \"updated_at\": \"2026-10-21 09:36:19\", \"revision\": 2, \"requirements\": [], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:19\", \"actor\": \"周立威 (教務處職員)\", \"username\": \"staff1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"人事室\", \"assignee\": \"\"}, {\"at\": \"2026-10-21 09:36:19\", \"actor\": \"人事室示範承辦人\", \"username\": \"demo_office_personnel\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"人事室\", \"assignee\": \"demo_office_personnel\"}], \"files\": []}', '{\"id\": 24, \"student_id\": null, \"student_name\": \"周立威 (教務處職員)\", \"title\": \"【處室示範】人事室｜待補件：可用申請帳號補交\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"教職員在職證明申請\", \"office\": \"人事室\", \"assignee\": \"demo_office_personnel\", \"applicant_username\": \"staff1\", \"applicant_role\": \"教職員\", \"answers\": {\"申請用途\": \"【示範】申請用途：操作練習用\", \"領取方式\": \"【示範】領取方式：操作練習用\"}, \"workflow\": [{\"name\": \"人員資料確認\", \"office\": \"人事室\", \"checks\": [\"核對教職員身分\", \"確認用途\"]}, {\"name\": \"證明製發與交付\", \"office\": \"人事室\", \"checks\": [\"核對證明內容\", \"登錄交付結果\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"身分確認資料\"], \"status\": \"待補件\", \"due_date\": \"2026-10-26\", \"created_at\": \"2026-10-21 09:36:19\", \"updated_at\": \"2026-10-21 09:36:19\", \"revision\": 3, \"requirements\": [\"請補充申請用途\", \"請確認聯絡與交付方式\"], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:19\", \"actor\": \"周立威 (教務處職員)\", \"username\": \"staff1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"人事室\", \"assignee\": \"\"}, {\"at\": \"2026-10-21 09:36:19\", \"actor\": \"人事室示範承辦人\", \"username\": \"demo_office_personnel\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"人事室\", \"assignee\": \"demo_office_personnel\"}, {\"at\": \"2026-10-21 09:36:19\", \"actor\": \"人事室示範承辦人\", \"username\": \"demo_office_personnel\", \"action\": \"要求補件\", \"note\": \"【示範】資料尚待補充，可用申請帳號練習補件。\\n應補資料：請補充申請用途、請確認聯絡與交付方式\\n期限：2026-10-26\", \"status\": \"待補件\", \"office\": \"人事室\", \"assignee\": \"demo_office_personnel\"}], \"files\": []}', '2026-10-21 01:36:19'),
(49, 'admin_cases', '26', '受理案件', '教學發展暨資源中心示範承辦人', '教職員', '127.0.0.1', '{\"id\": 26, \"student_id\": \"S112001\", \"student_name\": \"王小明\", \"title\": \"【處室示範】教學發展暨資源中心｜處理中：可逐關檢核\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"學習資源支援申請\", \"office\": \"教學發展暨資源中心\", \"assignee\": \"\", \"applicant_username\": \"student1\", \"applicant_role\": \"學生\", \"answers\": {\"資源需求\": \"【示範】資源需求：操作練習用\", \"使用期間\": \"【示範】使用期間：操作練習用\"}, \"workflow\": [{\"name\": \"需求確認\", \"office\": \"教學發展暨資源中心\", \"checks\": [\"確認需求與使用對象\", \"確認使用期間\"]}, {\"name\": \"資源安排\", \"office\": \"教學發展暨資源中心\", \"checks\": [\"確認可提供資源\", \"記錄安排內容\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"需求說明\"], \"status\": \"待受理\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:36:19\", \"updated_at\": \"2026-10-21 09:36:19\", \"revision\": 1, \"requirements\": [], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:19\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"教學發展暨資源中心\", \"assignee\": \"\"}], \"files\": []}', '{\"id\": 26, \"student_id\": \"S112001\", \"student_name\": \"王小明\", \"title\": \"【處室示範】教學發展暨資源中心｜處理中：可逐關檢核\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"學習資源支援申請\", \"office\": \"教學發展暨資源中心\", \"assignee\": \"demo_office_teaching\", \"applicant_username\": \"student1\", \"applicant_role\": \"學生\", \"answers\": {\"資源需求\": \"【示範】資源需求：操作練習用\", \"使用期間\": \"【示範】使用期間：操作練習用\"}, \"workflow\": [{\"name\": \"需求確認\", \"office\": \"教學發展暨資源中心\", \"checks\": [\"確認需求與使用對象\", \"確認使用期間\"]}, {\"name\": \"資源安排\", \"office\": \"教學發展暨資源中心\", \"checks\": [\"確認可提供資源\", \"記錄安排內容\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"需求說明\"], \"status\": \"處理中\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:36:19\", \"updated_at\": \"2026-10-21 09:36:20\", \"revision\": 2, \"requirements\": [], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:19\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"教學發展暨資源中心\", \"assignee\": \"\"}, {\"at\": \"2026-10-21 09:36:20\", \"actor\": \"教學發展暨資源中心示範承辦人\", \"username\": \"demo_office_teaching\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"教學發展暨資源中心\", \"assignee\": \"demo_office_teaching\"}], \"files\": []}', '2026-10-21 01:36:20'),
(50, 'admin_cases', '27', '受理案件', '教學發展暨資源中心示範承辦人', '教職員', '127.0.0.1', '{\"id\": 27, \"student_id\": \"S112001\", \"student_name\": \"王小明\", \"title\": \"【處室示範】教學發展暨資源中心｜待補件：可用申請帳號補交\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"學習資源支援申請\", \"office\": \"教學發展暨資源中心\", \"assignee\": \"\", \"applicant_username\": \"student1\", \"applicant_role\": \"學生\", \"answers\": {\"資源需求\": \"【示範】資源需求：操作練習用\", \"使用期間\": \"【示範】使用期間：操作練習用\"}, \"workflow\": [{\"name\": \"需求確認\", \"office\": \"教學發展暨資源中心\", \"checks\": [\"確認需求與使用對象\", \"確認使用期間\"]}, {\"name\": \"資源安排\", \"office\": \"教學發展暨資源中心\", \"checks\": [\"確認可提供資源\", \"記錄安排內容\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"需求說明\"], \"status\": \"待受理\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:36:20\", \"updated_at\": \"2026-10-21 09:36:20\", \"revision\": 1, \"requirements\": [], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:20\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"教學發展暨資源中心\", \"assignee\": \"\"}], \"files\": []}', '{\"id\": 27, \"student_id\": \"S112001\", \"student_name\": \"王小明\", \"title\": \"【處室示範】教學發展暨資源中心｜待補件：可用申請帳號補交\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"學習資源支援申請\", \"office\": \"教學發展暨資源中心\", \"assignee\": \"demo_office_teaching\", \"applicant_username\": \"student1\", \"applicant_role\": \"學生\", \"answers\": {\"資源需求\": \"【示範】資源需求：操作練習用\", \"使用期間\": \"【示範】使用期間：操作練習用\"}, \"workflow\": [{\"name\": \"需求確認\", \"office\": \"教學發展暨資源中心\", \"checks\": [\"確認需求與使用對象\", \"確認使用期間\"]}, {\"name\": \"資源安排\", \"office\": \"教學發展暨資源中心\", \"checks\": [\"確認可提供資源\", \"記錄安排內容\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"需求說明\"], \"status\": \"處理中\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:36:20\", \"updated_at\": \"2026-10-21 09:36:20\", \"revision\": 2, \"requirements\": [], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:20\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"教學發展暨資源中心\", \"assignee\": \"\"}, {\"at\": \"2026-10-21 09:36:20\", \"actor\": \"教學發展暨資源中心示範承辦人\", \"username\": \"demo_office_teaching\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"教學發展暨資源中心\", \"assignee\": \"demo_office_teaching\"}], \"files\": []}', '2026-10-21 01:36:20'),
(51, 'admin_cases', '27', '要求補件', '教學發展暨資源中心示範承辦人', '教職員', '127.0.0.1', '{\"id\": 27, \"student_id\": \"S112001\", \"student_name\": \"王小明\", \"title\": \"【處室示範】教學發展暨資源中心｜待補件：可用申請帳號補交\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"學習資源支援申請\", \"office\": \"教學發展暨資源中心\", \"assignee\": \"demo_office_teaching\", \"applicant_username\": \"student1\", \"applicant_role\": \"學生\", \"answers\": {\"資源需求\": \"【示範】資源需求：操作練習用\", \"使用期間\": \"【示範】使用期間：操作練習用\"}, \"workflow\": [{\"name\": \"需求確認\", \"office\": \"教學發展暨資源中心\", \"checks\": [\"確認需求與使用對象\", \"確認使用期間\"]}, {\"name\": \"資源安排\", \"office\": \"教學發展暨資源中心\", \"checks\": [\"確認可提供資源\", \"記錄安排內容\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"需求說明\"], \"status\": \"處理中\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:36:20\", \"updated_at\": \"2026-10-21 09:36:20\", \"revision\": 2, \"requirements\": [], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:20\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"教學發展暨資源中心\", \"assignee\": \"\"}, {\"at\": \"2026-10-21 09:36:20\", \"actor\": \"教學發展暨資源中心示範承辦人\", \"username\": \"demo_office_teaching\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"教學發展暨資源中心\", \"assignee\": \"demo_office_teaching\"}], \"files\": []}', '{\"id\": 27, \"student_id\": \"S112001\", \"student_name\": \"王小明\", \"title\": \"【處室示範】教學發展暨資源中心｜待補件：可用申請帳號補交\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"學習資源支援申請\", \"office\": \"教學發展暨資源中心\", \"assignee\": \"demo_office_teaching\", \"applicant_username\": \"student1\", \"applicant_role\": \"學生\", \"answers\": {\"資源需求\": \"【示範】資源需求：操作練習用\", \"使用期間\": \"【示範】使用期間：操作練習用\"}, \"workflow\": [{\"name\": \"需求確認\", \"office\": \"教學發展暨資源中心\", \"checks\": [\"確認需求與使用對象\", \"確認使用期間\"]}, {\"name\": \"資源安排\", \"office\": \"教學發展暨資源中心\", \"checks\": [\"確認可提供資源\", \"記錄安排內容\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"需求說明\"], \"status\": \"待補件\", \"due_date\": \"2026-10-26\", \"created_at\": \"2026-10-21 09:36:20\", \"updated_at\": \"2026-10-21 09:36:20\", \"revision\": 3, \"requirements\": [\"請補充資源需求\", \"請確認聯絡與交付方式\"], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:20\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"教學發展暨資源中心\", \"assignee\": \"\"}, {\"at\": \"2026-10-21 09:36:20\", \"actor\": \"教學發展暨資源中心示範承辦人\", \"username\": \"demo_office_teaching\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"教學發展暨資源中心\", \"assignee\": \"demo_office_teaching\"}, {\"at\": \"2026-10-21 09:36:20\", \"actor\": \"教學發展暨資源中心示範承辦人\", \"username\": \"demo_office_teaching\", \"action\": \"要求補件\", \"note\": \"【示範】資料尚待補充，可用申請帳號練習補件。\\n應補資料：請補充資源需求、請確認聯絡與交付方式\\n期限：2026-10-26\", \"status\": \"待補件\", \"office\": \"教學發展暨資源中心\", \"assignee\": \"demo_office_teaching\"}], \"files\": []}', '2026-10-21 01:36:20'),
(52, 'admin_cases', '29', '受理案件', '招生中心示範承辦人', '教職員', '127.0.0.1', '{\"id\": 29, \"student_id\": \"S112001\", \"student_name\": \"王小明\", \"title\": \"【處室示範】招生中心｜處理中：可逐關檢核\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"招生諮詢轉介\", \"office\": \"招生中心\", \"assignee\": \"\", \"applicant_username\": \"student1\", \"applicant_role\": \"學生\", \"answers\": {\"諮詢管道\": \"【示範】諮詢管道：操作練習用\", \"想了解的入學項目\": \"【示範】想了解的入學項目：操作練習用\"}, \"workflow\": [{\"name\": \"諮詢分類\", \"office\": \"招生中心\", \"checks\": [\"確認諮詢項目\", \"確認回覆窗口\"]}, {\"name\": \"回覆與追蹤\", \"office\": \"招生中心\", \"checks\": [\"提供資訊來源\", \"記錄後續追蹤\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"諮詢內容摘要\"], \"status\": \"待受理\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:36:20\", \"updated_at\": \"2026-10-21 09:36:20\", \"revision\": 1, \"requirements\": [], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:20\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"招生中心\", \"assignee\": \"\"}], \"files\": []}', '{\"id\": 29, \"student_id\": \"S112001\", \"student_name\": \"王小明\", \"title\": \"【處室示範】招生中心｜處理中：可逐關檢核\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"招生諮詢轉介\", \"office\": \"招生中心\", \"assignee\": \"demo_office_admissions\", \"applicant_username\": \"student1\", \"applicant_role\": \"學生\", \"answers\": {\"諮詢管道\": \"【示範】諮詢管道：操作練習用\", \"想了解的入學項目\": \"【示範】想了解的入學項目：操作練習用\"}, \"workflow\": [{\"name\": \"諮詢分類\", \"office\": \"招生中心\", \"checks\": [\"確認諮詢項目\", \"確認回覆窗口\"]}, {\"name\": \"回覆與追蹤\", \"office\": \"招生中心\", \"checks\": [\"提供資訊來源\", \"記錄後續追蹤\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"諮詢內容摘要\"], \"status\": \"處理中\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:36:20\", \"updated_at\": \"2026-10-21 09:36:21\", \"revision\": 2, \"requirements\": [], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:20\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"招生中心\", \"assignee\": \"\"}, {\"at\": \"2026-10-21 09:36:21\", \"actor\": \"招生中心示範承辦人\", \"username\": \"demo_office_admissions\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"招生中心\", \"assignee\": \"demo_office_admissions\"}], \"files\": []}', '2026-10-21 01:36:21'),
(53, 'admin_cases', '30', '受理案件', '招生中心示範承辦人', '教職員', '127.0.0.1', '{\"id\": 30, \"student_id\": \"S112001\", \"student_name\": \"王小明\", \"title\": \"【處室示範】招生中心｜待補件：可用申請帳號補交\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"招生諮詢轉介\", \"office\": \"招生中心\", \"assignee\": \"\", \"applicant_username\": \"student1\", \"applicant_role\": \"學生\", \"answers\": {\"諮詢管道\": \"【示範】諮詢管道：操作練習用\", \"想了解的入學項目\": \"【示範】想了解的入學項目：操作練習用\"}, \"workflow\": [{\"name\": \"諮詢分類\", \"office\": \"招生中心\", \"checks\": [\"確認諮詢項目\", \"確認回覆窗口\"]}, {\"name\": \"回覆與追蹤\", \"office\": \"招生中心\", \"checks\": [\"提供資訊來源\", \"記錄後續追蹤\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"諮詢內容摘要\"], \"status\": \"待受理\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:36:21\", \"updated_at\": \"2026-10-21 09:36:21\", \"revision\": 1, \"requirements\": [], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:21\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"招生中心\", \"assignee\": \"\"}], \"files\": []}', '{\"id\": 30, \"student_id\": \"S112001\", \"student_name\": \"王小明\", \"title\": \"【處室示範】招生中心｜待補件：可用申請帳號補交\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"招生諮詢轉介\", \"office\": \"招生中心\", \"assignee\": \"demo_office_admissions\", \"applicant_username\": \"student1\", \"applicant_role\": \"學生\", \"answers\": {\"諮詢管道\": \"【示範】諮詢管道：操作練習用\", \"想了解的入學項目\": \"【示範】想了解的入學項目：操作練習用\"}, \"workflow\": [{\"name\": \"諮詢分類\", \"office\": \"招生中心\", \"checks\": [\"確認諮詢項目\", \"確認回覆窗口\"]}, {\"name\": \"回覆與追蹤\", \"office\": \"招生中心\", \"checks\": [\"提供資訊來源\", \"記錄後續追蹤\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"諮詢內容摘要\"], \"status\": \"處理中\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:36:21\", \"updated_at\": \"2026-10-21 09:36:21\", \"revision\": 2, \"requirements\": [], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:21\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"招生中心\", \"assignee\": \"\"}, {\"at\": \"2026-10-21 09:36:21\", \"actor\": \"招生中心示範承辦人\", \"username\": \"demo_office_admissions\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"招生中心\", \"assignee\": \"demo_office_admissions\"}], \"files\": []}', '2026-10-21 01:36:21'),
(54, 'admin_cases', '30', '要求補件', '招生中心示範承辦人', '教職員', '127.0.0.1', '{\"id\": 30, \"student_id\": \"S112001\", \"student_name\": \"王小明\", \"title\": \"【處室示範】招生中心｜待補件：可用申請帳號補交\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"招生諮詢轉介\", \"office\": \"招生中心\", \"assignee\": \"demo_office_admissions\", \"applicant_username\": \"student1\", \"applicant_role\": \"學生\", \"answers\": {\"諮詢管道\": \"【示範】諮詢管道：操作練習用\", \"想了解的入學項目\": \"【示範】想了解的入學項目：操作練習用\"}, \"workflow\": [{\"name\": \"諮詢分類\", \"office\": \"招生中心\", \"checks\": [\"確認諮詢項目\", \"確認回覆窗口\"]}, {\"name\": \"回覆與追蹤\", \"office\": \"招生中心\", \"checks\": [\"提供資訊來源\", \"記錄後續追蹤\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"諮詢內容摘要\"], \"status\": \"處理中\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:36:21\", \"updated_at\": \"2026-10-21 09:36:21\", \"revision\": 2, \"requirements\": [], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:21\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"招生中心\", \"assignee\": \"\"}, {\"at\": \"2026-10-21 09:36:21\", \"actor\": \"招生中心示範承辦人\", \"username\": \"demo_office_admissions\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"招生中心\", \"assignee\": \"demo_office_admissions\"}], \"files\": []}', '{\"id\": 30, \"student_id\": \"S112001\", \"student_name\": \"王小明\", \"title\": \"【處室示範】招生中心｜待補件：可用申請帳號補交\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"招生諮詢轉介\", \"office\": \"招生中心\", \"assignee\": \"demo_office_admissions\", \"applicant_username\": \"student1\", \"applicant_role\": \"學生\", \"answers\": {\"諮詢管道\": \"【示範】諮詢管道：操作練習用\", \"想了解的入學項目\": \"【示範】想了解的入學項目：操作練習用\"}, \"workflow\": [{\"name\": \"諮詢分類\", \"office\": \"招生中心\", \"checks\": [\"確認諮詢項目\", \"確認回覆窗口\"]}, {\"name\": \"回覆與追蹤\", \"office\": \"招生中心\", \"checks\": [\"提供資訊來源\", \"記錄後續追蹤\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"諮詢內容摘要\"], \"status\": \"待補件\", \"due_date\": \"2026-10-26\", \"created_at\": \"2026-10-21 09:36:21\", \"updated_at\": \"2026-10-21 09:36:21\", \"revision\": 3, \"requirements\": [\"請補充諮詢管道\", \"請確認聯絡與交付方式\"], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:21\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"招生中心\", \"assignee\": \"\"}, {\"at\": \"2026-10-21 09:36:21\", \"actor\": \"招生中心示範承辦人\", \"username\": \"demo_office_admissions\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"招生中心\", \"assignee\": \"demo_office_admissions\"}, {\"at\": \"2026-10-21 09:36:21\", \"actor\": \"招生中心示範承辦人\", \"username\": \"demo_office_admissions\", \"action\": \"要求補件\", \"note\": \"【示範】資料尚待補充，可用申請帳號練習補件。\\n應補資料：請補充諮詢管道、請確認聯絡與交付方式\\n期限：2026-10-26\", \"status\": \"待補件\", \"office\": \"招生中心\", \"assignee\": \"demo_office_admissions\"}], \"files\": []}', '2026-10-21 01:36:21'),
(55, 'admin_cases', '32', '受理案件', '體育室示範承辦人', '教職員', '127.0.0.1', '{\"id\": 32, \"student_id\": \"S112001\", \"student_name\": \"王小明\", \"title\": \"【處室示範】體育室｜處理中：可逐關檢核\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"運動場地使用申請\", \"office\": \"體育室\", \"assignee\": \"\", \"applicant_username\": \"student1\", \"applicant_role\": \"學生\", \"answers\": {\"使用場地\": \"【示範】使用場地：操作練習用\", \"日期與時段\": \"【示範】日期與時段：操作練習用\", \"活動內容\": \"【示範】活動內容：操作練習用\"}, \"workflow\": [{\"name\": \"場地與時段確認\", \"office\": \"體育室\", \"checks\": [\"確認場地時段\", \"確認使用內容\"]}, {\"name\": \"使用安排確認\", \"office\": \"體育室\", \"checks\": [\"告知使用須知\", \"登錄使用安排\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"活動說明\"], \"status\": \"待受理\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:36:21\", \"updated_at\": \"2026-10-21 09:36:21\", \"revision\": 1, \"requirements\": [], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:21\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"體育室\", \"assignee\": \"\"}], \"files\": []}', '{\"id\": 32, \"student_id\": \"S112001\", \"student_name\": \"王小明\", \"title\": \"【處室示範】體育室｜處理中：可逐關檢核\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"運動場地使用申請\", \"office\": \"體育室\", \"assignee\": \"demo_office_sports\", \"applicant_username\": \"student1\", \"applicant_role\": \"學生\", \"answers\": {\"使用場地\": \"【示範】使用場地：操作練習用\", \"日期與時段\": \"【示範】日期與時段：操作練習用\", \"活動內容\": \"【示範】活動內容：操作練習用\"}, \"workflow\": [{\"name\": \"場地與時段確認\", \"office\": \"體育室\", \"checks\": [\"確認場地時段\", \"確認使用內容\"]}, {\"name\": \"使用安排確認\", \"office\": \"體育室\", \"checks\": [\"告知使用須知\", \"登錄使用安排\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"活動說明\"], \"status\": \"處理中\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:36:21\", \"updated_at\": \"2026-10-21 09:36:21\", \"revision\": 2, \"requirements\": [], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:21\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"體育室\", \"assignee\": \"\"}, {\"at\": \"2026-10-21 09:36:21\", \"actor\": \"體育室示範承辦人\", \"username\": \"demo_office_sports\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"體育室\", \"assignee\": \"demo_office_sports\"}], \"files\": []}', '2026-10-21 01:36:21'),
(56, 'admin_cases', '33', '受理案件', '體育室示範承辦人', '教職員', '127.0.0.1', '{\"id\": 33, \"student_id\": \"S112001\", \"student_name\": \"王小明\", \"title\": \"【處室示範】體育室｜待補件：可用申請帳號補交\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"運動場地使用申請\", \"office\": \"體育室\", \"assignee\": \"\", \"applicant_username\": \"student1\", \"applicant_role\": \"學生\", \"answers\": {\"使用場地\": \"【示範】使用場地：操作練習用\", \"日期與時段\": \"【示範】日期與時段：操作練習用\", \"活動內容\": \"【示範】活動內容：操作練習用\"}, \"workflow\": [{\"name\": \"場地與時段確認\", \"office\": \"體育室\", \"checks\": [\"確認場地時段\", \"確認使用內容\"]}, {\"name\": \"使用安排確認\", \"office\": \"體育室\", \"checks\": [\"告知使用須知\", \"登錄使用安排\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"活動說明\"], \"status\": \"待受理\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:36:21\", \"updated_at\": \"2026-10-21 09:36:21\", \"revision\": 1, \"requirements\": [], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:21\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"體育室\", \"assignee\": \"\"}], \"files\": []}', '{\"id\": 33, \"student_id\": \"S112001\", \"student_name\": \"王小明\", \"title\": \"【處室示範】體育室｜待補件：可用申請帳號補交\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"運動場地使用申請\", \"office\": \"體育室\", \"assignee\": \"demo_office_sports\", \"applicant_username\": \"student1\", \"applicant_role\": \"學生\", \"answers\": {\"使用場地\": \"【示範】使用場地：操作練習用\", \"日期與時段\": \"【示範】日期與時段：操作練習用\", \"活動內容\": \"【示範】活動內容：操作練習用\"}, \"workflow\": [{\"name\": \"場地與時段確認\", \"office\": \"體育室\", \"checks\": [\"確認場地時段\", \"確認使用內容\"]}, {\"name\": \"使用安排確認\", \"office\": \"體育室\", \"checks\": [\"告知使用須知\", \"登錄使用安排\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"活動說明\"], \"status\": \"處理中\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:36:21\", \"updated_at\": \"2026-10-21 09:36:21\", \"revision\": 2, \"requirements\": [], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:21\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"體育室\", \"assignee\": \"\"}, {\"at\": \"2026-10-21 09:36:21\", \"actor\": \"體育室示範承辦人\", \"username\": \"demo_office_sports\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"體育室\", \"assignee\": \"demo_office_sports\"}], \"files\": []}', '2026-10-21 01:36:21'),
(57, 'admin_cases', '33', '要求補件', '體育室示範承辦人', '教職員', '127.0.0.1', '{\"id\": 33, \"student_id\": \"S112001\", \"student_name\": \"王小明\", \"title\": \"【處室示範】體育室｜待補件：可用申請帳號補交\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"運動場地使用申請\", \"office\": \"體育室\", \"assignee\": \"demo_office_sports\", \"applicant_username\": \"student1\", \"applicant_role\": \"學生\", \"answers\": {\"使用場地\": \"【示範】使用場地：操作練習用\", \"日期與時段\": \"【示範】日期與時段：操作練習用\", \"活動內容\": \"【示範】活動內容：操作練習用\"}, \"workflow\": [{\"name\": \"場地與時段確認\", \"office\": \"體育室\", \"checks\": [\"確認場地時段\", \"確認使用內容\"]}, {\"name\": \"使用安排確認\", \"office\": \"體育室\", \"checks\": [\"告知使用須知\", \"登錄使用安排\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"活動說明\"], \"status\": \"處理中\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:36:21\", \"updated_at\": \"2026-10-21 09:36:21\", \"revision\": 2, \"requirements\": [], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:21\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"體育室\", \"assignee\": \"\"}, {\"at\": \"2026-10-21 09:36:21\", \"actor\": \"體育室示範承辦人\", \"username\": \"demo_office_sports\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"體育室\", \"assignee\": \"demo_office_sports\"}], \"files\": []}', '{\"id\": 33, \"student_id\": \"S112001\", \"student_name\": \"王小明\", \"title\": \"【處室示範】體育室｜待補件：可用申請帳號補交\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"運動場地使用申請\", \"office\": \"體育室\", \"assignee\": \"demo_office_sports\", \"applicant_username\": \"student1\", \"applicant_role\": \"學生\", \"answers\": {\"使用場地\": \"【示範】使用場地：操作練習用\", \"日期與時段\": \"【示範】日期與時段：操作練習用\", \"活動內容\": \"【示範】活動內容：操作練習用\"}, \"workflow\": [{\"name\": \"場地與時段確認\", \"office\": \"體育室\", \"checks\": [\"確認場地時段\", \"確認使用內容\"]}, {\"name\": \"使用安排確認\", \"office\": \"體育室\", \"checks\": [\"告知使用須知\", \"登錄使用安排\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"活動說明\"], \"status\": \"待補件\", \"due_date\": \"2026-10-26\", \"created_at\": \"2026-10-21 09:36:21\", \"updated_at\": \"2026-10-21 09:36:21\", \"revision\": 3, \"requirements\": [\"請補充使用場地\", \"請確認聯絡與交付方式\"], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:21\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"體育室\", \"assignee\": \"\"}, {\"at\": \"2026-10-21 09:36:21\", \"actor\": \"體育室示範承辦人\", \"username\": \"demo_office_sports\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"體育室\", \"assignee\": \"demo_office_sports\"}, {\"at\": \"2026-10-21 09:36:21\", \"actor\": \"體育室示範承辦人\", \"username\": \"demo_office_sports\", \"action\": \"要求補件\", \"note\": \"【示範】資料尚待補充，可用申請帳號練習補件。\\n應補資料：請補充使用場地、請確認聯絡與交付方式\\n期限：2026-10-26\", \"status\": \"待補件\", \"office\": \"體育室\", \"assignee\": \"demo_office_sports\"}], \"files\": []}', '2026-10-21 01:36:21'),
(58, 'admin_cases', '35', '受理案件', '校務研究辦公室示範承辦人', '教職員', '127.0.0.1', '{\"id\": 35, \"student_id\": null, \"student_name\": \"周立威 (教務處職員)\", \"title\": \"【處室示範】校務研究辦公室｜處理中：可逐關檢核\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"校務統計資料需求\", \"office\": \"校務研究辦公室\", \"assignee\": \"\", \"applicant_username\": \"staff1\", \"applicant_role\": \"教職員\", \"answers\": {\"資料用途\": \"【示範】資料用途：操作練習用\", \"統計範圍\": \"【示範】統計範圍：操作練習用\"}, \"workflow\": [{\"name\": \"需求與範圍確認\", \"office\": \"校務研究辦公室\", \"checks\": [\"確認資料用途\", \"確認可提供範圍\"]}, {\"name\": \"資料彙整\", \"office\": \"校務研究辦公室\", \"checks\": [\"檢查統計口徑\", \"移除可識別資料\"]}, {\"name\": \"結果交付\", \"office\": \"校務研究辦公室\", \"checks\": [\"確認提供內容\", \"登錄交付紀錄\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"需求與使用範圍說明\"], \"status\": \"待受理\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:36:21\", \"updated_at\": \"2026-10-21 09:36:21\", \"revision\": 1, \"requirements\": [], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:21\", \"actor\": \"周立威 (教務處職員)\", \"username\": \"staff1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"校務研究辦公室\", \"assignee\": \"\"}], \"files\": []}', '{\"id\": 35, \"student_id\": null, \"student_name\": \"周立威 (教務處職員)\", \"title\": \"【處室示範】校務研究辦公室｜處理中：可逐關檢核\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"校務統計資料需求\", \"office\": \"校務研究辦公室\", \"assignee\": \"demo_office_institutional\", \"applicant_username\": \"staff1\", \"applicant_role\": \"教職員\", \"answers\": {\"資料用途\": \"【示範】資料用途：操作練習用\", \"統計範圍\": \"【示範】統計範圍：操作練習用\"}, \"workflow\": [{\"name\": \"需求與範圍確認\", \"office\": \"校務研究辦公室\", \"checks\": [\"確認資料用途\", \"確認可提供範圍\"]}, {\"name\": \"資料彙整\", \"office\": \"校務研究辦公室\", \"checks\": [\"檢查統計口徑\", \"移除可識別資料\"]}, {\"name\": \"結果交付\", \"office\": \"校務研究辦公室\", \"checks\": [\"確認提供內容\", \"登錄交付紀錄\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"需求與使用範圍說明\"], \"status\": \"處理中\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:36:21\", \"updated_at\": \"2026-10-21 09:36:22\", \"revision\": 2, \"requirements\": [], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:21\", \"actor\": \"周立威 (教務處職員)\", \"username\": \"staff1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"校務研究辦公室\", \"assignee\": \"\"}, {\"at\": \"2026-10-21 09:36:22\", \"actor\": \"校務研究辦公室示範承辦人\", \"username\": \"demo_office_institutional\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"校務研究辦公室\", \"assignee\": \"demo_office_institutional\"}], \"files\": []}', '2026-10-21 01:36:22'),
(59, 'admin_cases', '36', '受理案件', '校務研究辦公室示範承辦人', '教職員', '127.0.0.1', '{\"id\": 36, \"student_id\": null, \"student_name\": \"周立威 (教務處職員)\", \"title\": \"【處室示範】校務研究辦公室｜待補件：可用申請帳號補交\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"校務統計資料需求\", \"office\": \"校務研究辦公室\", \"assignee\": \"\", \"applicant_username\": \"staff1\", \"applicant_role\": \"教職員\", \"answers\": {\"資料用途\": \"【示範】資料用途：操作練習用\", \"統計範圍\": \"【示範】統計範圍：操作練習用\"}, \"workflow\": [{\"name\": \"需求與範圍確認\", \"office\": \"校務研究辦公室\", \"checks\": [\"確認資料用途\", \"確認可提供範圍\"]}, {\"name\": \"資料彙整\", \"office\": \"校務研究辦公室\", \"checks\": [\"檢查統計口徑\", \"移除可識別資料\"]}, {\"name\": \"結果交付\", \"office\": \"校務研究辦公室\", \"checks\": [\"確認提供內容\", \"登錄交付紀錄\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"需求與使用範圍說明\"], \"status\": \"待受理\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:36:22\", \"updated_at\": \"2026-10-21 09:36:22\", \"revision\": 1, \"requirements\": [], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:22\", \"actor\": \"周立威 (教務處職員)\", \"username\": \"staff1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"校務研究辦公室\", \"assignee\": \"\"}], \"files\": []}', '{\"id\": 36, \"student_id\": null, \"student_name\": \"周立威 (教務處職員)\", \"title\": \"【處室示範】校務研究辦公室｜待補件：可用申請帳號補交\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"校務統計資料需求\", \"office\": \"校務研究辦公室\", \"assignee\": \"demo_office_institutional\", \"applicant_username\": \"staff1\", \"applicant_role\": \"教職員\", \"answers\": {\"資料用途\": \"【示範】資料用途：操作練習用\", \"統計範圍\": \"【示範】統計範圍：操作練習用\"}, \"workflow\": [{\"name\": \"需求與範圍確認\", \"office\": \"校務研究辦公室\", \"checks\": [\"確認資料用途\", \"確認可提供範圍\"]}, {\"name\": \"資料彙整\", \"office\": \"校務研究辦公室\", \"checks\": [\"檢查統計口徑\", \"移除可識別資料\"]}, {\"name\": \"結果交付\", \"office\": \"校務研究辦公室\", \"checks\": [\"確認提供內容\", \"登錄交付紀錄\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"需求與使用範圍說明\"], \"status\": \"處理中\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:36:22\", \"updated_at\": \"2026-10-21 09:36:22\", \"revision\": 2, \"requirements\": [], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:22\", \"actor\": \"周立威 (教務處職員)\", \"username\": \"staff1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"校務研究辦公室\", \"assignee\": \"\"}, {\"at\": \"2026-10-21 09:36:22\", \"actor\": \"校務研究辦公室示範承辦人\", \"username\": \"demo_office_institutional\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"校務研究辦公室\", \"assignee\": \"demo_office_institutional\"}], \"files\": []}', '2026-10-21 01:36:22'),
(60, 'admin_cases', '36', '要求補件', '校務研究辦公室示範承辦人', '教職員', '127.0.0.1', '{\"id\": 36, \"student_id\": null, \"student_name\": \"周立威 (教務處職員)\", \"title\": \"【處室示範】校務研究辦公室｜待補件：可用申請帳號補交\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"校務統計資料需求\", \"office\": \"校務研究辦公室\", \"assignee\": \"demo_office_institutional\", \"applicant_username\": \"staff1\", \"applicant_role\": \"教職員\", \"answers\": {\"資料用途\": \"【示範】資料用途：操作練習用\", \"統計範圍\": \"【示範】統計範圍：操作練習用\"}, \"workflow\": [{\"name\": \"需求與範圍確認\", \"office\": \"校務研究辦公室\", \"checks\": [\"確認資料用途\", \"確認可提供範圍\"]}, {\"name\": \"資料彙整\", \"office\": \"校務研究辦公室\", \"checks\": [\"檢查統計口徑\", \"移除可識別資料\"]}, {\"name\": \"結果交付\", \"office\": \"校務研究辦公室\", \"checks\": [\"確認提供內容\", \"登錄交付紀錄\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"需求與使用範圍說明\"], \"status\": \"處理中\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:36:22\", \"updated_at\": \"2026-10-21 09:36:22\", \"revision\": 2, \"requirements\": [], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:22\", \"actor\": \"周立威 (教務處職員)\", \"username\": \"staff1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"校務研究辦公室\", \"assignee\": \"\"}, {\"at\": \"2026-10-21 09:36:22\", \"actor\": \"校務研究辦公室示範承辦人\", \"username\": \"demo_office_institutional\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"校務研究辦公室\", \"assignee\": \"demo_office_institutional\"}], \"files\": []}', '{\"id\": 36, \"student_id\": null, \"student_name\": \"周立威 (教務處職員)\", \"title\": \"【處室示範】校務研究辦公室｜待補件：可用申請帳號補交\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"校務統計資料需求\", \"office\": \"校務研究辦公室\", \"assignee\": \"demo_office_institutional\", \"applicant_username\": \"staff1\", \"applicant_role\": \"教職員\", \"answers\": {\"資料用途\": \"【示範】資料用途：操作練習用\", \"統計範圍\": \"【示範】統計範圍：操作練習用\"}, \"workflow\": [{\"name\": \"需求與範圍確認\", \"office\": \"校務研究辦公室\", \"checks\": [\"確認資料用途\", \"確認可提供範圍\"]}, {\"name\": \"資料彙整\", \"office\": \"校務研究辦公室\", \"checks\": [\"檢查統計口徑\", \"移除可識別資料\"]}, {\"name\": \"結果交付\", \"office\": \"校務研究辦公室\", \"checks\": [\"確認提供內容\", \"登錄交付紀錄\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"需求與使用範圍說明\"], \"status\": \"待補件\", \"due_date\": \"2026-10-26\", \"created_at\": \"2026-10-21 09:36:22\", \"updated_at\": \"2026-10-21 09:36:22\", \"revision\": 3, \"requirements\": [\"請補充資料用途\", \"請確認聯絡與交付方式\"], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:22\", \"actor\": \"周立威 (教務處職員)\", \"username\": \"staff1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"校務研究辦公室\", \"assignee\": \"\"}, {\"at\": \"2026-10-21 09:36:22\", \"actor\": \"校務研究辦公室示範承辦人\", \"username\": \"demo_office_institutional\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"校務研究辦公室\", \"assignee\": \"demo_office_institutional\"}, {\"at\": \"2026-10-21 09:36:22\", \"actor\": \"校務研究辦公室示範承辦人\", \"username\": \"demo_office_institutional\", \"action\": \"要求補件\", \"note\": \"【示範】資料尚待補充，可用申請帳號練習補件。\\n應補資料：請補充資料用途、請確認聯絡與交付方式\\n期限：2026-10-26\", \"status\": \"待補件\", \"office\": \"校務研究辦公室\", \"assignee\": \"demo_office_institutional\"}], \"files\": []}', '2026-10-21 01:36:22'),
(61, 'admin_cases', '38', '受理案件', '國際暨兩岸事務處示範承辦人', '教職員', '127.0.0.1', '{\"id\": 38, \"student_id\": \"S112001\", \"student_name\": \"王小明\", \"title\": \"【處室示範】國際暨兩岸事務處｜處理中：可逐關檢核\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"交流活動諮詢申請\", \"office\": \"國際暨兩岸事務處\", \"assignee\": \"\", \"applicant_username\": \"student1\", \"applicant_role\": \"學生\", \"answers\": {\"交流項目\": \"【示範】交流項目：操作練習用\", \"預計參與期間\": \"【示範】預計參與期間：操作練習用\"}, \"workflow\": [{\"name\": \"交流需求確認\", \"office\": \"國際暨兩岸事務處\", \"checks\": [\"確認交流項目\", \"確認參與條件\"]}, {\"name\": \"文件檢核\", \"office\": \"國際暨兩岸事務處\", \"checks\": [\"確認所需資料\", \"整理補充事項\"]}, {\"name\": \"回覆與安排\", \"office\": \"國際暨兩岸事務處\", \"checks\": [\"提供安排說明\", \"記錄回覆結果\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"參與規劃\"], \"status\": \"待受理\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:36:22\", \"updated_at\": \"2026-10-21 09:36:22\", \"revision\": 1, \"requirements\": [], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:22\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"國際暨兩岸事務處\", \"assignee\": \"\"}], \"files\": []}', '{\"id\": 38, \"student_id\": \"S112001\", \"student_name\": \"王小明\", \"title\": \"【處室示範】國際暨兩岸事務處｜處理中：可逐關檢核\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"交流活動諮詢申請\", \"office\": \"國際暨兩岸事務處\", \"assignee\": \"demo_office_international\", \"applicant_username\": \"student1\", \"applicant_role\": \"學生\", \"answers\": {\"交流項目\": \"【示範】交流項目：操作練習用\", \"預計參與期間\": \"【示範】預計參與期間：操作練習用\"}, \"workflow\": [{\"name\": \"交流需求確認\", \"office\": \"國際暨兩岸事務處\", \"checks\": [\"確認交流項目\", \"確認參與條件\"]}, {\"name\": \"文件檢核\", \"office\": \"國際暨兩岸事務處\", \"checks\": [\"確認所需資料\", \"整理補充事項\"]}, {\"name\": \"回覆與安排\", \"office\": \"國際暨兩岸事務處\", \"checks\": [\"提供安排說明\", \"記錄回覆結果\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"參與規劃\"], \"status\": \"處理中\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:36:22\", \"updated_at\": \"2026-10-21 09:36:22\", \"revision\": 2, \"requirements\": [], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:22\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"國際暨兩岸事務處\", \"assignee\": \"\"}, {\"at\": \"2026-10-21 09:36:22\", \"actor\": \"國際暨兩岸事務處示範承辦人\", \"username\": \"demo_office_international\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"國際暨兩岸事務處\", \"assignee\": \"demo_office_international\"}], \"files\": []}', '2026-10-21 01:36:22'),
(62, 'admin_cases', '39', '受理案件', '國際暨兩岸事務處示範承辦人', '教職員', '127.0.0.1', '{\"id\": 39, \"student_id\": \"S112001\", \"student_name\": \"王小明\", \"title\": \"【處室示範】國際暨兩岸事務處｜待補件：可用申請帳號補交\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"交流活動諮詢申請\", \"office\": \"國際暨兩岸事務處\", \"assignee\": \"\", \"applicant_username\": \"student1\", \"applicant_role\": \"學生\", \"answers\": {\"交流項目\": \"【示範】交流項目：操作練習用\", \"預計參與期間\": \"【示範】預計參與期間：操作練習用\"}, \"workflow\": [{\"name\": \"交流需求確認\", \"office\": \"國際暨兩岸事務處\", \"checks\": [\"確認交流項目\", \"確認參與條件\"]}, {\"name\": \"文件檢核\", \"office\": \"國際暨兩岸事務處\", \"checks\": [\"確認所需資料\", \"整理補充事項\"]}, {\"name\": \"回覆與安排\", \"office\": \"國際暨兩岸事務處\", \"checks\": [\"提供安排說明\", \"記錄回覆結果\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"參與規劃\"], \"status\": \"待受理\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:36:22\", \"updated_at\": \"2026-10-21 09:36:22\", \"revision\": 1, \"requirements\": [], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:22\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"國際暨兩岸事務處\", \"assignee\": \"\"}], \"files\": []}', '{\"id\": 39, \"student_id\": \"S112001\", \"student_name\": \"王小明\", \"title\": \"【處室示範】國際暨兩岸事務處｜待補件：可用申請帳號補交\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"交流活動諮詢申請\", \"office\": \"國際暨兩岸事務處\", \"assignee\": \"demo_office_international\", \"applicant_username\": \"student1\", \"applicant_role\": \"學生\", \"answers\": {\"交流項目\": \"【示範】交流項目：操作練習用\", \"預計參與期間\": \"【示範】預計參與期間：操作練習用\"}, \"workflow\": [{\"name\": \"交流需求確認\", \"office\": \"國際暨兩岸事務處\", \"checks\": [\"確認交流項目\", \"確認參與條件\"]}, {\"name\": \"文件檢核\", \"office\": \"國際暨兩岸事務處\", \"checks\": [\"確認所需資料\", \"整理補充事項\"]}, {\"name\": \"回覆與安排\", \"office\": \"國際暨兩岸事務處\", \"checks\": [\"提供安排說明\", \"記錄回覆結果\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"參與規劃\"], \"status\": \"處理中\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:36:22\", \"updated_at\": \"2026-10-21 09:36:22\", \"revision\": 2, \"requirements\": [], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:22\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"國際暨兩岸事務處\", \"assignee\": \"\"}, {\"at\": \"2026-10-21 09:36:22\", \"actor\": \"國際暨兩岸事務處示範承辦人\", \"username\": \"demo_office_international\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"國際暨兩岸事務處\", \"assignee\": \"demo_office_international\"}], \"files\": []}', '2026-10-21 01:36:22'),
(63, 'admin_cases', '39', '要求補件', '國際暨兩岸事務處示範承辦人', '教職員', '127.0.0.1', '{\"id\": 39, \"student_id\": \"S112001\", \"student_name\": \"王小明\", \"title\": \"【處室示範】國際暨兩岸事務處｜待補件：可用申請帳號補交\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"交流活動諮詢申請\", \"office\": \"國際暨兩岸事務處\", \"assignee\": \"demo_office_international\", \"applicant_username\": \"student1\", \"applicant_role\": \"學生\", \"answers\": {\"交流項目\": \"【示範】交流項目：操作練習用\", \"預計參與期間\": \"【示範】預計參與期間：操作練習用\"}, \"workflow\": [{\"name\": \"交流需求確認\", \"office\": \"國際暨兩岸事務處\", \"checks\": [\"確認交流項目\", \"確認參與條件\"]}, {\"name\": \"文件檢核\", \"office\": \"國際暨兩岸事務處\", \"checks\": [\"確認所需資料\", \"整理補充事項\"]}, {\"name\": \"回覆與安排\", \"office\": \"國際暨兩岸事務處\", \"checks\": [\"提供安排說明\", \"記錄回覆結果\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"參與規劃\"], \"status\": \"處理中\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:36:22\", \"updated_at\": \"2026-10-21 09:36:22\", \"revision\": 2, \"requirements\": [], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:22\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"國際暨兩岸事務處\", \"assignee\": \"\"}, {\"at\": \"2026-10-21 09:36:22\", \"actor\": \"國際暨兩岸事務處示範承辦人\", \"username\": \"demo_office_international\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"國際暨兩岸事務處\", \"assignee\": \"demo_office_international\"}], \"files\": []}', '{\"id\": 39, \"student_id\": \"S112001\", \"student_name\": \"王小明\", \"title\": \"【處室示範】國際暨兩岸事務處｜待補件：可用申請帳號補交\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"交流活動諮詢申請\", \"office\": \"國際暨兩岸事務處\", \"assignee\": \"demo_office_international\", \"applicant_username\": \"student1\", \"applicant_role\": \"學生\", \"answers\": {\"交流項目\": \"【示範】交流項目：操作練習用\", \"預計參與期間\": \"【示範】預計參與期間：操作練習用\"}, \"workflow\": [{\"name\": \"交流需求確認\", \"office\": \"國際暨兩岸事務處\", \"checks\": [\"確認交流項目\", \"確認參與條件\"]}, {\"name\": \"文件檢核\", \"office\": \"國際暨兩岸事務處\", \"checks\": [\"確認所需資料\", \"整理補充事項\"]}, {\"name\": \"回覆與安排\", \"office\": \"國際暨兩岸事務處\", \"checks\": [\"提供安排說明\", \"記錄回覆結果\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"參與規劃\"], \"status\": \"待補件\", \"due_date\": \"2026-10-26\", \"created_at\": \"2026-10-21 09:36:22\", \"updated_at\": \"2026-10-21 09:36:22\", \"revision\": 3, \"requirements\": [\"請補充交流項目\", \"請確認聯絡與交付方式\"], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:22\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"國際暨兩岸事務處\", \"assignee\": \"\"}, {\"at\": \"2026-10-21 09:36:22\", \"actor\": \"國際暨兩岸事務處示範承辦人\", \"username\": \"demo_office_international\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"國際暨兩岸事務處\", \"assignee\": \"demo_office_international\"}, {\"at\": \"2026-10-21 09:36:22\", \"actor\": \"國際暨兩岸事務處示範承辦人\", \"username\": \"demo_office_international\", \"action\": \"要求補件\", \"note\": \"【示範】資料尚待補充，可用申請帳號練習補件。\\n應補資料：請補充交流項目、請確認聯絡與交付方式\\n期限：2026-10-26\", \"status\": \"待補件\", \"office\": \"國際暨兩岸事務處\", \"assignee\": \"demo_office_international\"}], \"files\": []}', '2026-10-21 01:36:22'),
(64, 'admin_cases', '41', '受理案件', '高教深耕辦公室示範承辦人', '教職員', '127.0.0.1', '{\"id\": 41, \"student_id\": null, \"student_name\": \"周立威 (教務處職員)\", \"title\": \"【處室示範】高教深耕辦公室｜處理中：可逐關檢核\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"計畫活動資料檢核\", \"office\": \"高教深耕辦公室\", \"assignee\": \"\", \"applicant_username\": \"staff1\", \"applicant_role\": \"教職員\", \"answers\": {\"計畫名稱\": \"【示範】計畫名稱：操作練習用\", \"活動內容\": \"【示範】活動內容：操作練習用\"}, \"workflow\": [{\"name\": \"計畫對應確認\", \"office\": \"高教深耕辦公室\", \"checks\": [\"確認計畫項目\", \"確認活動目標\"]}, {\"name\": \"成果資料檢核\", \"office\": \"高教深耕辦公室\", \"checks\": [\"核對成果資料\", \"記錄待補事項\"]}, {\"name\": \"結果彙整\", \"office\": \"高教深耕辦公室\", \"checks\": [\"確認資料完整\", \"登錄彙整結果\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"活動計畫\", \"預期成果說明\"], \"status\": \"待受理\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:36:22\", \"updated_at\": \"2026-10-21 09:36:22\", \"revision\": 1, \"requirements\": [], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:22\", \"actor\": \"周立威 (教務處職員)\", \"username\": \"staff1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"高教深耕辦公室\", \"assignee\": \"\"}], \"files\": []}', '{\"id\": 41, \"student_id\": null, \"student_name\": \"周立威 (教務處職員)\", \"title\": \"【處室示範】高教深耕辦公室｜處理中：可逐關檢核\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"計畫活動資料檢核\", \"office\": \"高教深耕辦公室\", \"assignee\": \"demo_office_highered\", \"applicant_username\": \"staff1\", \"applicant_role\": \"教職員\", \"answers\": {\"計畫名稱\": \"【示範】計畫名稱：操作練習用\", \"活動內容\": \"【示範】活動內容：操作練習用\"}, \"workflow\": [{\"name\": \"計畫對應確認\", \"office\": \"高教深耕辦公室\", \"checks\": [\"確認計畫項目\", \"確認活動目標\"]}, {\"name\": \"成果資料檢核\", \"office\": \"高教深耕辦公室\", \"checks\": [\"核對成果資料\", \"記錄待補事項\"]}, {\"name\": \"結果彙整\", \"office\": \"高教深耕辦公室\", \"checks\": [\"確認資料完整\", \"登錄彙整結果\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"活動計畫\", \"預期成果說明\"], \"status\": \"處理中\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:36:22\", \"updated_at\": \"2026-10-21 09:36:23\", \"revision\": 2, \"requirements\": [], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:22\", \"actor\": \"周立威 (教務處職員)\", \"username\": \"staff1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"高教深耕辦公室\", \"assignee\": \"\"}, {\"at\": \"2026-10-21 09:36:23\", \"actor\": \"高教深耕辦公室示範承辦人\", \"username\": \"demo_office_highered\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"高教深耕辦公室\", \"assignee\": \"demo_office_highered\"}], \"files\": []}', '2026-10-21 01:36:23'),
(65, 'admin_cases', '42', '受理案件', '高教深耕辦公室示範承辦人', '教職員', '127.0.0.1', '{\"id\": 42, \"student_id\": null, \"student_name\": \"周立威 (教務處職員)\", \"title\": \"【處室示範】高教深耕辦公室｜待補件：可用申請帳號補交\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"計畫活動資料檢核\", \"office\": \"高教深耕辦公室\", \"assignee\": \"\", \"applicant_username\": \"staff1\", \"applicant_role\": \"教職員\", \"answers\": {\"計畫名稱\": \"【示範】計畫名稱：操作練習用\", \"活動內容\": \"【示範】活動內容：操作練習用\"}, \"workflow\": [{\"name\": \"計畫對應確認\", \"office\": \"高教深耕辦公室\", \"checks\": [\"確認計畫項目\", \"確認活動目標\"]}, {\"name\": \"成果資料檢核\", \"office\": \"高教深耕辦公室\", \"checks\": [\"核對成果資料\", \"記錄待補事項\"]}, {\"name\": \"結果彙整\", \"office\": \"高教深耕辦公室\", \"checks\": [\"確認資料完整\", \"登錄彙整結果\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"活動計畫\", \"預期成果說明\"], \"status\": \"待受理\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:36:23\", \"updated_at\": \"2026-10-21 09:36:23\", \"revision\": 1, \"requirements\": [], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:23\", \"actor\": \"周立威 (教務處職員)\", \"username\": \"staff1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"高教深耕辦公室\", \"assignee\": \"\"}], \"files\": []}', '{\"id\": 42, \"student_id\": null, \"student_name\": \"周立威 (教務處職員)\", \"title\": \"【處室示範】高教深耕辦公室｜待補件：可用申請帳號補交\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"計畫活動資料檢核\", \"office\": \"高教深耕辦公室\", \"assignee\": \"demo_office_highered\", \"applicant_username\": \"staff1\", \"applicant_role\": \"教職員\", \"answers\": {\"計畫名稱\": \"【示範】計畫名稱：操作練習用\", \"活動內容\": \"【示範】活動內容：操作練習用\"}, \"workflow\": [{\"name\": \"計畫對應確認\", \"office\": \"高教深耕辦公室\", \"checks\": [\"確認計畫項目\", \"確認活動目標\"]}, {\"name\": \"成果資料檢核\", \"office\": \"高教深耕辦公室\", \"checks\": [\"核對成果資料\", \"記錄待補事項\"]}, {\"name\": \"結果彙整\", \"office\": \"高教深耕辦公室\", \"checks\": [\"確認資料完整\", \"登錄彙整結果\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"活動計畫\", \"預期成果說明\"], \"status\": \"處理中\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:36:23\", \"updated_at\": \"2026-10-21 09:36:23\", \"revision\": 2, \"requirements\": [], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:23\", \"actor\": \"周立威 (教務處職員)\", \"username\": \"staff1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"高教深耕辦公室\", \"assignee\": \"\"}, {\"at\": \"2026-10-21 09:36:23\", \"actor\": \"高教深耕辦公室示範承辦人\", \"username\": \"demo_office_highered\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"高教深耕辦公室\", \"assignee\": \"demo_office_highered\"}], \"files\": []}', '2026-10-21 01:36:23'),
(66, 'admin_cases', '42', '要求補件', '高教深耕辦公室示範承辦人', '教職員', '127.0.0.1', '{\"id\": 42, \"student_id\": null, \"student_name\": \"周立威 (教務處職員)\", \"title\": \"【處室示範】高教深耕辦公室｜待補件：可用申請帳號補交\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"計畫活動資料檢核\", \"office\": \"高教深耕辦公室\", \"assignee\": \"demo_office_highered\", \"applicant_username\": \"staff1\", \"applicant_role\": \"教職員\", \"answers\": {\"計畫名稱\": \"【示範】計畫名稱：操作練習用\", \"活動內容\": \"【示範】活動內容：操作練習用\"}, \"workflow\": [{\"name\": \"計畫對應確認\", \"office\": \"高教深耕辦公室\", \"checks\": [\"確認計畫項目\", \"確認活動目標\"]}, {\"name\": \"成果資料檢核\", \"office\": \"高教深耕辦公室\", \"checks\": [\"核對成果資料\", \"記錄待補事項\"]}, {\"name\": \"結果彙整\", \"office\": \"高教深耕辦公室\", \"checks\": [\"確認資料完整\", \"登錄彙整結果\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"活動計畫\", \"預期成果說明\"], \"status\": \"處理中\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:36:23\", \"updated_at\": \"2026-10-21 09:36:23\", \"revision\": 2, \"requirements\": [], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:23\", \"actor\": \"周立威 (教務處職員)\", \"username\": \"staff1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"高教深耕辦公室\", \"assignee\": \"\"}, {\"at\": \"2026-10-21 09:36:23\", \"actor\": \"高教深耕辦公室示範承辦人\", \"username\": \"demo_office_highered\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"高教深耕辦公室\", \"assignee\": \"demo_office_highered\"}], \"files\": []}', '{\"id\": 42, \"student_id\": null, \"student_name\": \"周立威 (教務處職員)\", \"title\": \"【處室示範】高教深耕辦公室｜待補件：可用申請帳號補交\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"計畫活動資料檢核\", \"office\": \"高教深耕辦公室\", \"assignee\": \"demo_office_highered\", \"applicant_username\": \"staff1\", \"applicant_role\": \"教職員\", \"answers\": {\"計畫名稱\": \"【示範】計畫名稱：操作練習用\", \"活動內容\": \"【示範】活動內容：操作練習用\"}, \"workflow\": [{\"name\": \"計畫對應確認\", \"office\": \"高教深耕辦公室\", \"checks\": [\"確認計畫項目\", \"確認活動目標\"]}, {\"name\": \"成果資料檢核\", \"office\": \"高教深耕辦公室\", \"checks\": [\"核對成果資料\", \"記錄待補事項\"]}, {\"name\": \"結果彙整\", \"office\": \"高教深耕辦公室\", \"checks\": [\"確認資料完整\", \"登錄彙整結果\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"活動計畫\", \"預期成果說明\"], \"status\": \"待補件\", \"due_date\": \"2026-10-26\", \"created_at\": \"2026-10-21 09:36:23\", \"updated_at\": \"2026-10-21 09:36:23\", \"revision\": 3, \"requirements\": [\"請補充計畫名稱\", \"請確認聯絡與交付方式\"], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:23\", \"actor\": \"周立威 (教務處職員)\", \"username\": \"staff1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"高教深耕辦公室\", \"assignee\": \"\"}, {\"at\": \"2026-10-21 09:36:23\", \"actor\": \"高教深耕辦公室示範承辦人\", \"username\": \"demo_office_highered\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"高教深耕辦公室\", \"assignee\": \"demo_office_highered\"}, {\"at\": \"2026-10-21 09:36:23\", \"actor\": \"高教深耕辦公室示範承辦人\", \"username\": \"demo_office_highered\", \"action\": \"要求補件\", \"note\": \"【示範】資料尚待補充，可用申請帳號練習補件。\\n應補資料：請補充計畫名稱、請確認聯絡與交付方式\\n期限：2026-10-26\", \"status\": \"待補件\", \"office\": \"高教深耕辦公室\", \"assignee\": \"demo_office_highered\"}], \"files\": []}', '2026-10-21 01:36:23'),
(67, 'admin_cases', '44', '受理案件', '推廣教育中心示範承辦人', '教職員', '127.0.0.1', '{\"id\": 44, \"student_id\": \"S112001\", \"student_name\": \"王小明\", \"title\": \"【處室示範】推廣教育中心｜處理中：可逐關檢核\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"推廣課程諮詢\", \"office\": \"推廣教育中心\", \"assignee\": \"\", \"applicant_username\": \"student1\", \"applicant_role\": \"學生\", \"answers\": {\"課程主題\": \"【示範】課程主題：操作練習用\", \"預計參加時段\": \"【示範】預計參加時段：操作練習用\"}, \"workflow\": [{\"name\": \"課程需求確認\", \"office\": \"推廣教育中心\", \"checks\": [\"確認課程主題\", \"確認參與時段\"]}, {\"name\": \"開課資訊回覆\", \"office\": \"推廣教育中心\", \"checks\": [\"確認可提供資訊\", \"登錄回覆結果\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"課程需求說明\"], \"status\": \"待受理\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:36:23\", \"updated_at\": \"2026-10-21 09:36:23\", \"revision\": 1, \"requirements\": [], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:23\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"推廣教育中心\", \"assignee\": \"\"}], \"files\": []}', '{\"id\": 44, \"student_id\": \"S112001\", \"student_name\": \"王小明\", \"title\": \"【處室示範】推廣教育中心｜處理中：可逐關檢核\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"推廣課程諮詢\", \"office\": \"推廣教育中心\", \"assignee\": \"demo_office_extension\", \"applicant_username\": \"student1\", \"applicant_role\": \"學生\", \"answers\": {\"課程主題\": \"【示範】課程主題：操作練習用\", \"預計參加時段\": \"【示範】預計參加時段：操作練習用\"}, \"workflow\": [{\"name\": \"課程需求確認\", \"office\": \"推廣教育中心\", \"checks\": [\"確認課程主題\", \"確認參與時段\"]}, {\"name\": \"開課資訊回覆\", \"office\": \"推廣教育中心\", \"checks\": [\"確認可提供資訊\", \"登錄回覆結果\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"課程需求說明\"], \"status\": \"處理中\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:36:23\", \"updated_at\": \"2026-10-21 09:36:23\", \"revision\": 2, \"requirements\": [], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:23\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"推廣教育中心\", \"assignee\": \"\"}, {\"at\": \"2026-10-21 09:36:23\", \"actor\": \"推廣教育中心示範承辦人\", \"username\": \"demo_office_extension\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"推廣教育中心\", \"assignee\": \"demo_office_extension\"}], \"files\": []}', '2026-10-21 01:36:23'),
(68, 'admin_cases', '45', '受理案件', '推廣教育中心示範承辦人', '教職員', '127.0.0.1', '{\"id\": 45, \"student_id\": \"S112001\", \"student_name\": \"王小明\", \"title\": \"【處室示範】推廣教育中心｜待補件：可用申請帳號補交\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"推廣課程諮詢\", \"office\": \"推廣教育中心\", \"assignee\": \"\", \"applicant_username\": \"student1\", \"applicant_role\": \"學生\", \"answers\": {\"課程主題\": \"【示範】課程主題：操作練習用\", \"預計參加時段\": \"【示範】預計參加時段：操作練習用\"}, \"workflow\": [{\"name\": \"課程需求確認\", \"office\": \"推廣教育中心\", \"checks\": [\"確認課程主題\", \"確認參與時段\"]}, {\"name\": \"開課資訊回覆\", \"office\": \"推廣教育中心\", \"checks\": [\"確認可提供資訊\", \"登錄回覆結果\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"課程需求說明\"], \"status\": \"待受理\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:36:23\", \"updated_at\": \"2026-10-21 09:36:23\", \"revision\": 1, \"requirements\": [], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:23\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"推廣教育中心\", \"assignee\": \"\"}], \"files\": []}', '{\"id\": 45, \"student_id\": \"S112001\", \"student_name\": \"王小明\", \"title\": \"【處室示範】推廣教育中心｜待補件：可用申請帳號補交\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"推廣課程諮詢\", \"office\": \"推廣教育中心\", \"assignee\": \"demo_office_extension\", \"applicant_username\": \"student1\", \"applicant_role\": \"學生\", \"answers\": {\"課程主題\": \"【示範】課程主題：操作練習用\", \"預計參加時段\": \"【示範】預計參加時段：操作練習用\"}, \"workflow\": [{\"name\": \"課程需求確認\", \"office\": \"推廣教育中心\", \"checks\": [\"確認課程主題\", \"確認參與時段\"]}, {\"name\": \"開課資訊回覆\", \"office\": \"推廣教育中心\", \"checks\": [\"確認可提供資訊\", \"登錄回覆結果\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"課程需求說明\"], \"status\": \"處理中\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:36:23\", \"updated_at\": \"2026-10-21 09:36:23\", \"revision\": 2, \"requirements\": [], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:23\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"推廣教育中心\", \"assignee\": \"\"}, {\"at\": \"2026-10-21 09:36:23\", \"actor\": \"推廣教育中心示範承辦人\", \"username\": \"demo_office_extension\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"推廣教育中心\", \"assignee\": \"demo_office_extension\"}], \"files\": []}', '2026-10-21 01:36:23'),
(69, 'admin_cases', '45', '要求補件', '推廣教育中心示範承辦人', '教職員', '127.0.0.1', '{\"id\": 45, \"student_id\": \"S112001\", \"student_name\": \"王小明\", \"title\": \"【處室示範】推廣教育中心｜待補件：可用申請帳號補交\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"推廣課程諮詢\", \"office\": \"推廣教育中心\", \"assignee\": \"demo_office_extension\", \"applicant_username\": \"student1\", \"applicant_role\": \"學生\", \"answers\": {\"課程主題\": \"【示範】課程主題：操作練習用\", \"預計參加時段\": \"【示範】預計參加時段：操作練習用\"}, \"workflow\": [{\"name\": \"課程需求確認\", \"office\": \"推廣教育中心\", \"checks\": [\"確認課程主題\", \"確認參與時段\"]}, {\"name\": \"開課資訊回覆\", \"office\": \"推廣教育中心\", \"checks\": [\"確認可提供資訊\", \"登錄回覆結果\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"課程需求說明\"], \"status\": \"處理中\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:36:23\", \"updated_at\": \"2026-10-21 09:36:23\", \"revision\": 2, \"requirements\": [], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:23\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"推廣教育中心\", \"assignee\": \"\"}, {\"at\": \"2026-10-21 09:36:23\", \"actor\": \"推廣教育中心示範承辦人\", \"username\": \"demo_office_extension\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"推廣教育中心\", \"assignee\": \"demo_office_extension\"}], \"files\": []}', '{\"id\": 45, \"student_id\": \"S112001\", \"student_name\": \"王小明\", \"title\": \"【處室示範】推廣教育中心｜待補件：可用申請帳號補交\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"推廣課程諮詢\", \"office\": \"推廣教育中心\", \"assignee\": \"demo_office_extension\", \"applicant_username\": \"student1\", \"applicant_role\": \"學生\", \"answers\": {\"課程主題\": \"【示範】課程主題：操作練習用\", \"預計參加時段\": \"【示範】預計參加時段：操作練習用\"}, \"workflow\": [{\"name\": \"課程需求確認\", \"office\": \"推廣教育中心\", \"checks\": [\"確認課程主題\", \"確認參與時段\"]}, {\"name\": \"開課資訊回覆\", \"office\": \"推廣教育中心\", \"checks\": [\"確認可提供資訊\", \"登錄回覆結果\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"課程需求說明\"], \"status\": \"待補件\", \"due_date\": \"2026-10-26\", \"created_at\": \"2026-10-21 09:36:23\", \"updated_at\": \"2026-10-21 09:36:23\", \"revision\": 3, \"requirements\": [\"請補充課程主題\", \"請確認聯絡與交付方式\"], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:23\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"推廣教育中心\", \"assignee\": \"\"}, {\"at\": \"2026-10-21 09:36:23\", \"actor\": \"推廣教育中心示範承辦人\", \"username\": \"demo_office_extension\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"推廣教育中心\", \"assignee\": \"demo_office_extension\"}, {\"at\": \"2026-10-21 09:36:23\", \"actor\": \"推廣教育中心示範承辦人\", \"username\": \"demo_office_extension\", \"action\": \"要求補件\", \"note\": \"【示範】資料尚待補充，可用申請帳號練習補件。\\n應補資料：請補充課程主題、請確認聯絡與交付方式\\n期限：2026-10-26\", \"status\": \"待補件\", \"office\": \"推廣教育中心\", \"assignee\": \"demo_office_extension\"}], \"files\": []}', '2026-10-21 01:36:23'),
(70, 'admin_cases', '46', '受理案件', '教務處示範承辦人', '教職員', '127.0.0.1', '{\"id\": 46, \"student_id\": \"S112001\", \"student_name\": \"王小明\", \"title\": \"【處室示範】教務處｜重新送審：可再次受理\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"學籍證明申請\", \"office\": \"教務處\", \"assignee\": \"\", \"applicant_username\": \"student1\", \"applicant_role\": \"學生\", \"answers\": {\"證明用途\": \"【示範】證明用途：操作練習用\", \"申請份數\": \"【示範】申請份數：操作練習用\"}, \"workflow\": [{\"name\": \"學籍資料核對\", \"office\": \"教務處\", \"checks\": [\"核對在學身分\", \"確認申請用途\"]}, {\"name\": \"證明製發\", \"office\": \"教務處\", \"checks\": [\"確認證明內容\", \"記錄交付方式\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"身分驗證資料\"], \"status\": \"待受理\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:36:23\", \"updated_at\": \"2026-10-21 09:36:23\", \"revision\": 1, \"requirements\": [], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:23\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"教務處\", \"assignee\": \"\"}], \"files\": []}', '{\"id\": 46, \"student_id\": \"S112001\", \"student_name\": \"王小明\", \"title\": \"【處室示範】教務處｜重新送審：可再次受理\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"學籍證明申請\", \"office\": \"教務處\", \"assignee\": \"demo_office_academic\", \"applicant_username\": \"student1\", \"applicant_role\": \"學生\", \"answers\": {\"證明用途\": \"【示範】證明用途：操作練習用\", \"申請份數\": \"【示範】申請份數：操作練習用\"}, \"workflow\": [{\"name\": \"學籍資料核對\", \"office\": \"教務處\", \"checks\": [\"核對在學身分\", \"確認申請用途\"]}, {\"name\": \"證明製發\", \"office\": \"教務處\", \"checks\": [\"確認證明內容\", \"記錄交付方式\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"身分驗證資料\"], \"status\": \"處理中\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:36:23\", \"updated_at\": \"2026-10-21 09:36:23\", \"revision\": 2, \"requirements\": [], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:23\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"教務處\", \"assignee\": \"\"}, {\"at\": \"2026-10-21 09:36:23\", \"actor\": \"教務處示範承辦人\", \"username\": \"demo_office_academic\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"教務處\", \"assignee\": \"demo_office_academic\"}], \"files\": []}', '2026-10-21 01:36:23'),
(71, 'admin_cases', '46', '要求補件', '教務處示範承辦人', '教職員', '127.0.0.1', '{\"id\": 46, \"student_id\": \"S112001\", \"student_name\": \"王小明\", \"title\": \"【處室示範】教務處｜重新送審：可再次受理\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"學籍證明申請\", \"office\": \"教務處\", \"assignee\": \"demo_office_academic\", \"applicant_username\": \"student1\", \"applicant_role\": \"學生\", \"answers\": {\"證明用途\": \"【示範】證明用途：操作練習用\", \"申請份數\": \"【示範】申請份數：操作練習用\"}, \"workflow\": [{\"name\": \"學籍資料核對\", \"office\": \"教務處\", \"checks\": [\"核對在學身分\", \"確認申請用途\"]}, {\"name\": \"證明製發\", \"office\": \"教務處\", \"checks\": [\"確認證明內容\", \"記錄交付方式\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"身分驗證資料\"], \"status\": \"處理中\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:36:23\", \"updated_at\": \"2026-10-21 09:36:23\", \"revision\": 2, \"requirements\": [], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:23\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"教務處\", \"assignee\": \"\"}, {\"at\": \"2026-10-21 09:36:23\", \"actor\": \"教務處示範承辦人\", \"username\": \"demo_office_academic\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"教務處\", \"assignee\": \"demo_office_academic\"}], \"files\": []}', '{\"id\": 46, \"student_id\": \"S112001\", \"student_name\": \"王小明\", \"title\": \"【處室示範】教務處｜重新送審：可再次受理\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"學籍證明申請\", \"office\": \"教務處\", \"assignee\": \"demo_office_academic\", \"applicant_username\": \"student1\", \"applicant_role\": \"學生\", \"answers\": {\"證明用途\": \"【示範】證明用途：操作練習用\", \"申請份數\": \"【示範】申請份數：操作練習用\"}, \"workflow\": [{\"name\": \"學籍資料核對\", \"office\": \"教務處\", \"checks\": [\"核對在學身分\", \"確認申請用途\"]}, {\"name\": \"證明製發\", \"office\": \"教務處\", \"checks\": [\"確認證明內容\", \"記錄交付方式\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"身分驗證資料\"], \"status\": \"待補件\", \"due_date\": \"2026-10-26\", \"created_at\": \"2026-10-21 09:36:23\", \"updated_at\": \"2026-10-21 09:36:23\", \"revision\": 3, \"requirements\": [\"請補充證明用途\", \"請確認聯絡與交付方式\"], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:23\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"教務處\", \"assignee\": \"\"}, {\"at\": \"2026-10-21 09:36:23\", \"actor\": \"教務處示範承辦人\", \"username\": \"demo_office_academic\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"教務處\", \"assignee\": \"demo_office_academic\"}, {\"at\": \"2026-10-21 09:36:23\", \"actor\": \"教務處示範承辦人\", \"username\": \"demo_office_academic\", \"action\": \"要求補件\", \"note\": \"【示範】資料尚待補充，可用申請帳號練習補件。\\n應補資料：請補充證明用途、請確認聯絡與交付方式\\n期限：2026-10-26\", \"status\": \"待補件\", \"office\": \"教務處\", \"assignee\": \"demo_office_academic\"}], \"files\": []}', '2026-10-21 01:36:23'),
(72, 'admin_cases', '46', '補件重新送審', '王小明', '學生', '127.0.0.1', '{\"id\": 46, \"student_id\": \"S112001\", \"student_name\": \"王小明\", \"title\": \"【處室示範】教務處｜重新送審：可再次受理\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"學籍證明申請\", \"office\": \"教務處\", \"assignee\": \"demo_office_academic\", \"applicant_username\": \"student1\", \"applicant_role\": \"學生\", \"answers\": {\"證明用途\": \"【示範】證明用途：操作練習用\", \"申請份數\": \"【示範】申請份數：操作練習用\"}, \"workflow\": [{\"name\": \"學籍資料核對\", \"office\": \"教務處\", \"checks\": [\"核對在學身分\", \"確認申請用途\"]}, {\"name\": \"證明製發\", \"office\": \"教務處\", \"checks\": [\"確認證明內容\", \"記錄交付方式\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"身分驗證資料\"], \"status\": \"待補件\", \"due_date\": \"2026-10-26\", \"created_at\": \"2026-10-21 09:36:23\", \"updated_at\": \"2026-10-21 09:36:23\", \"revision\": 3, \"requirements\": [\"請補充證明用途\", \"請確認聯絡與交付方式\"], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:23\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"教務處\", \"assignee\": \"\"}, {\"at\": \"2026-10-21 09:36:23\", \"actor\": \"教務處示範承辦人\", \"username\": \"demo_office_academic\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"教務處\", \"assignee\": \"demo_office_academic\"}, {\"at\": \"2026-10-21 09:36:23\", \"actor\": \"教務處示範承辦人\", \"username\": \"demo_office_academic\", \"action\": \"要求補件\", \"note\": \"【示範】資料尚待補充，可用申請帳號練習補件。\\n應補資料：請補充證明用途、請確認聯絡與交付方式\\n期限：2026-10-26\", \"status\": \"待補件\", \"office\": \"教務處\", \"assignee\": \"demo_office_academic\"}], \"files\": []}', '{\"id\": 46, \"student_id\": \"S112001\", \"student_name\": \"王小明\", \"title\": \"【處室示範】教務處｜重新送審：可再次受理\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"學籍證明申請\", \"office\": \"教務處\", \"assignee\": \"demo_office_academic\", \"applicant_username\": \"student1\", \"applicant_role\": \"學生\", \"answers\": {\"證明用途\": \"【示範】證明用途：操作練習用\", \"申請份數\": \"【示範】申請份數：操作練習用\"}, \"workflow\": [{\"name\": \"學籍資料核對\", \"office\": \"教務處\", \"checks\": [\"核對在學身分\", \"確認申請用途\"]}, {\"name\": \"證明製發\", \"office\": \"教務處\", \"checks\": [\"確認證明內容\", \"記錄交付方式\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"身分驗證資料\"], \"status\": \"重新送審\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:36:23\", \"updated_at\": \"2026-10-21 09:36:23\", \"revision\": 4, \"requirements\": [\"請補充證明用途\", \"請確認聯絡與交付方式\"], \"supplements\": [{\"at\": \"2026-10-21 09:36:23\", \"note\": \"【示範】已補充申請用途與聯絡方式，請重新審查。\", \"checked\": [\"請補充證明用途\", \"請確認聯絡與交付方式\"], \"files\": []}], \"history\": [{\"at\": \"2026-10-21 09:36:23\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"教務處\", \"assignee\": \"\"}, {\"at\": \"2026-10-21 09:36:23\", \"actor\": \"教務處示範承辦人\", \"username\": \"demo_office_academic\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"教務處\", \"assignee\": \"demo_office_academic\"}, {\"at\": \"2026-10-21 09:36:23\", \"actor\": \"教務處示範承辦人\", \"username\": \"demo_office_academic\", \"action\": \"要求補件\", \"note\": \"【示範】資料尚待補充，可用申請帳號練習補件。\\n應補資料：請補充證明用途、請確認聯絡與交付方式\\n期限：2026-10-26\", \"status\": \"待補件\", \"office\": \"教務處\", \"assignee\": \"demo_office_academic\"}, {\"at\": \"2026-10-21 09:36:23\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"補件重新送審\", \"note\": \"【示範】已補充申請用途與聯絡方式，請重新審查。\", \"status\": \"重新送審\", \"office\": \"教務處\", \"assignee\": \"demo_office_academic\"}], \"files\": []}', '2026-10-21 01:36:23'),
(73, 'admin_cases', '47', '受理案件', '教務處示範承辦人', '教職員', '127.0.0.1', '{\"id\": 47, \"student_id\": \"S112001\", \"student_name\": \"王小明\", \"title\": \"【處室示範】教務處｜已完成：可查看全程紀錄\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"學籍證明申請\", \"office\": \"教務處\", \"assignee\": \"\", \"applicant_username\": \"student1\", \"applicant_role\": \"學生\", \"answers\": {\"證明用途\": \"【示範】證明用途：操作練習用\", \"申請份數\": \"【示範】申請份數：操作練習用\"}, \"workflow\": [{\"name\": \"學籍資料核對\", \"office\": \"教務處\", \"checks\": [\"核對在學身分\", \"確認申請用途\"]}, {\"name\": \"證明製發\", \"office\": \"教務處\", \"checks\": [\"確認證明內容\", \"記錄交付方式\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"身分驗證資料\"], \"status\": \"待受理\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:36:23\", \"updated_at\": \"2026-10-21 09:36:23\", \"revision\": 1, \"requirements\": [], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:23\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"教務處\", \"assignee\": \"\"}], \"files\": []}', '{\"id\": 47, \"student_id\": \"S112001\", \"student_name\": \"王小明\", \"title\": \"【處室示範】教務處｜已完成：可查看全程紀錄\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"學籍證明申請\", \"office\": \"教務處\", \"assignee\": \"demo_office_academic\", \"applicant_username\": \"student1\", \"applicant_role\": \"學生\", \"answers\": {\"證明用途\": \"【示範】證明用途：操作練習用\", \"申請份數\": \"【示範】申請份數：操作練習用\"}, \"workflow\": [{\"name\": \"學籍資料核對\", \"office\": \"教務處\", \"checks\": [\"核對在學身分\", \"確認申請用途\"]}, {\"name\": \"證明製發\", \"office\": \"教務處\", \"checks\": [\"確認證明內容\", \"記錄交付方式\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"身分驗證資料\"], \"status\": \"處理中\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:36:23\", \"updated_at\": \"2026-10-21 09:36:23\", \"revision\": 2, \"requirements\": [], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:23\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"教務處\", \"assignee\": \"\"}, {\"at\": \"2026-10-21 09:36:23\", \"actor\": \"教務處示範承辦人\", \"username\": \"demo_office_academic\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"教務處\", \"assignee\": \"demo_office_academic\"}], \"files\": []}', '2026-10-21 01:36:24'),
(74, 'admin_cases', '47', '完成步驟：學籍資料核對', '教務處示範承辦人', '教職員', '127.0.0.1', '{\"id\": 47, \"student_id\": \"S112001\", \"student_name\": \"王小明\", \"title\": \"【處室示範】教務處｜已完成：可查看全程紀錄\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"學籍證明申請\", \"office\": \"教務處\", \"assignee\": \"demo_office_academic\", \"applicant_username\": \"student1\", \"applicant_role\": \"學生\", \"answers\": {\"證明用途\": \"【示範】證明用途：操作練習用\", \"申請份數\": \"【示範】申請份數：操作練習用\"}, \"workflow\": [{\"name\": \"學籍資料核對\", \"office\": \"教務處\", \"checks\": [\"核對在學身分\", \"確認申請用途\"]}, {\"name\": \"證明製發\", \"office\": \"教務處\", \"checks\": [\"確認證明內容\", \"記錄交付方式\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"身分驗證資料\"], \"status\": \"處理中\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:36:23\", \"updated_at\": \"2026-10-21 09:36:23\", \"revision\": 2, \"requirements\": [], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:23\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"教務處\", \"assignee\": \"\"}, {\"at\": \"2026-10-21 09:36:23\", \"actor\": \"教務處示範承辦人\", \"username\": \"demo_office_academic\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"教務處\", \"assignee\": \"demo_office_academic\"}], \"files\": []}', '{\"id\": 47, \"student_id\": \"S112001\", \"student_name\": \"王小明\", \"title\": \"【處室示範】教務處｜已完成：可查看全程紀錄\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"學籍證明申請\", \"office\": \"教務處\", \"assignee\": \"\", \"applicant_username\": \"student1\", \"applicant_role\": \"學生\", \"answers\": {\"證明用途\": \"【示範】證明用途：操作練習用\", \"申請份數\": \"【示範】申請份數：操作練習用\"}, \"workflow\": [{\"name\": \"學籍資料核對\", \"office\": \"教務處\", \"checks\": [\"核對在學身分\", \"確認申請用途\"]}, {\"name\": \"證明製發\", \"office\": \"教務處\", \"checks\": [\"確認證明內容\", \"記錄交付方式\"]}], \"workflow_index\": 1, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"身分驗證資料\"], \"status\": \"待受理\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:36:23\", \"updated_at\": \"2026-10-21 09:36:24\", \"revision\": 3, \"requirements\": [], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:23\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"教務處\", \"assignee\": \"\"}, {\"at\": \"2026-10-21 09:36:23\", \"actor\": \"教務處示範承辦人\", \"username\": \"demo_office_academic\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"教務處\", \"assignee\": \"demo_office_academic\"}, {\"at\": \"2026-10-21 09:36:24\", \"actor\": \"教務處示範承辦人\", \"username\": \"demo_office_academic\", \"action\": \"完成步驟：學籍資料核對\", \"note\": \"【示範】本步驟檢核完成。\\n下一步：證明製發（教務處）\", \"status\": \"待受理\", \"office\": \"教務處\", \"assignee\": \"\"}], \"files\": []}', '2026-10-21 01:36:24'),
(75, 'admin_cases', '47', '受理案件', '教務處示範承辦人', '教職員', '127.0.0.1', '{\"id\": 47, \"student_id\": \"S112001\", \"student_name\": \"王小明\", \"title\": \"【處室示範】教務處｜已完成：可查看全程紀錄\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"學籍證明申請\", \"office\": \"教務處\", \"assignee\": \"\", \"applicant_username\": \"student1\", \"applicant_role\": \"學生\", \"answers\": {\"證明用途\": \"【示範】證明用途：操作練習用\", \"申請份數\": \"【示範】申請份數：操作練習用\"}, \"workflow\": [{\"name\": \"學籍資料核對\", \"office\": \"教務處\", \"checks\": [\"核對在學身分\", \"確認申請用途\"]}, {\"name\": \"證明製發\", \"office\": \"教務處\", \"checks\": [\"確認證明內容\", \"記錄交付方式\"]}], \"workflow_index\": 1, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"身分驗證資料\"], \"status\": \"待受理\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:36:23\", \"updated_at\": \"2026-10-21 09:36:24\", \"revision\": 3, \"requirements\": [], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:23\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"教務處\", \"assignee\": \"\"}, {\"at\": \"2026-10-21 09:36:23\", \"actor\": \"教務處示範承辦人\", \"username\": \"demo_office_academic\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"教務處\", \"assignee\": \"demo_office_academic\"}, {\"at\": \"2026-10-21 09:36:24\", \"actor\": \"教務處示範承辦人\", \"username\": \"demo_office_academic\", \"action\": \"完成步驟：學籍資料核對\", \"note\": \"【示範】本步驟檢核完成。\\n下一步：證明製發（教務處）\", \"status\": \"待受理\", \"office\": \"教務處\", \"assignee\": \"\"}], \"files\": []}', '{\"id\": 47, \"student_id\": \"S112001\", \"student_name\": \"王小明\", \"title\": \"【處室示範】教務處｜已完成：可查看全程紀錄\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"學籍證明申請\", \"office\": \"教務處\", \"assignee\": \"demo_office_academic\", \"applicant_username\": \"student1\", \"applicant_role\": \"學生\", \"answers\": {\"證明用途\": \"【示範】證明用途：操作練習用\", \"申請份數\": \"【示範】申請份數：操作練習用\"}, \"workflow\": [{\"name\": \"學籍資料核對\", \"office\": \"教務處\", \"checks\": [\"核對在學身分\", \"確認申請用途\"]}, {\"name\": \"證明製發\", \"office\": \"教務處\", \"checks\": [\"確認證明內容\", \"記錄交付方式\"]}], \"workflow_index\": 1, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"身分驗證資料\"], \"status\": \"處理中\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:36:23\", \"updated_at\": \"2026-10-21 09:36:24\", \"revision\": 4, \"requirements\": [], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:23\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"教務處\", \"assignee\": \"\"}, {\"at\": \"2026-10-21 09:36:23\", \"actor\": \"教務處示範承辦人\", \"username\": \"demo_office_academic\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"教務處\", \"assignee\": \"demo_office_academic\"}, {\"at\": \"2026-10-21 09:36:24\", \"actor\": \"教務處示範承辦人\", \"username\": \"demo_office_academic\", \"action\": \"完成步驟：學籍資料核對\", \"note\": \"【示範】本步驟檢核完成。\\n下一步：證明製發（教務處）\", \"status\": \"待受理\", \"office\": \"教務處\", \"assignee\": \"\"}, {\"at\": \"2026-10-21 09:36:24\", \"actor\": \"教務處示範承辦人\", \"username\": \"demo_office_academic\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"教務處\", \"assignee\": \"demo_office_academic\"}], \"files\": []}', '2026-10-21 01:36:24'),
(76, 'admin_cases', '47', '完成案件', '教務處示範承辦人', '教職員', '127.0.0.1', '{\"id\": 47, \"student_id\": \"S112001\", \"student_name\": \"王小明\", \"title\": \"【處室示範】教務處｜已完成：可查看全程紀錄\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"學籍證明申請\", \"office\": \"教務處\", \"assignee\": \"demo_office_academic\", \"applicant_username\": \"student1\", \"applicant_role\": \"學生\", \"answers\": {\"證明用途\": \"【示範】證明用途：操作練習用\", \"申請份數\": \"【示範】申請份數：操作練習用\"}, \"workflow\": [{\"name\": \"學籍資料核對\", \"office\": \"教務處\", \"checks\": [\"核對在學身分\", \"確認申請用途\"]}, {\"name\": \"證明製發\", \"office\": \"教務處\", \"checks\": [\"確認證明內容\", \"記錄交付方式\"]}], \"workflow_index\": 1, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"身分驗證資料\"], \"status\": \"處理中\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:36:23\", \"updated_at\": \"2026-10-21 09:36:24\", \"revision\": 4, \"requirements\": [], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:23\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"教務處\", \"assignee\": \"\"}, {\"at\": \"2026-10-21 09:36:23\", \"actor\": \"教務處示範承辦人\", \"username\": \"demo_office_academic\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"教務處\", \"assignee\": \"demo_office_academic\"}, {\"at\": \"2026-10-21 09:36:24\", \"actor\": \"教務處示範承辦人\", \"username\": \"demo_office_academic\", \"action\": \"完成步驟：學籍資料核對\", \"note\": \"【示範】本步驟檢核完成。\\n下一步：證明製發（教務處）\", \"status\": \"待受理\", \"office\": \"教務處\", \"assignee\": \"\"}, {\"at\": \"2026-10-21 09:36:24\", \"actor\": \"教務處示範承辦人\", \"username\": \"demo_office_academic\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"教務處\", \"assignee\": \"demo_office_academic\"}], \"files\": []}', '{\"id\": 47, \"student_id\": \"S112001\", \"student_name\": \"王小明\", \"title\": \"【處室示範】教務處｜已完成：可查看全程紀錄\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"學籍證明申請\", \"office\": \"教務處\", \"assignee\": \"demo_office_academic\", \"applicant_username\": \"student1\", \"applicant_role\": \"學生\", \"answers\": {\"證明用途\": \"【示範】證明用途：操作練習用\", \"申請份數\": \"【示範】申請份數：操作練習用\"}, \"workflow\": [{\"name\": \"學籍資料核對\", \"office\": \"教務處\", \"checks\": [\"核對在學身分\", \"確認申請用途\"]}, {\"name\": \"證明製發\", \"office\": \"教務處\", \"checks\": [\"確認證明內容\", \"記錄交付方式\"]}], \"workflow_index\": 1, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"身分驗證資料\"], \"status\": \"已完成\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:36:23\", \"updated_at\": \"2026-10-21 09:36:24\", \"revision\": 5, \"requirements\": [], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:23\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"教務處\", \"assignee\": \"\"}, {\"at\": \"2026-10-21 09:36:23\", \"actor\": \"教務處示範承辦人\", \"username\": \"demo_office_academic\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"教務處\", \"assignee\": \"demo_office_academic\"}, {\"at\": \"2026-10-21 09:36:24\", \"actor\": \"教務處示範承辦人\", \"username\": \"demo_office_academic\", \"action\": \"完成步驟：學籍資料核對\", \"note\": \"【示範】本步驟檢核完成。\\n下一步：證明製發（教務處）\", \"status\": \"待受理\", \"office\": \"教務處\", \"assignee\": \"\"}, {\"at\": \"2026-10-21 09:36:24\", \"actor\": \"教務處示範承辦人\", \"username\": \"demo_office_academic\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"教務處\", \"assignee\": \"demo_office_academic\"}, {\"at\": \"2026-10-21 09:36:24\", \"actor\": \"教務處示範承辦人\", \"username\": \"demo_office_academic\", \"action\": \"完成案件\", \"note\": \"【示範】全部步驟已完成，展示結案與完整紀錄。\", \"status\": \"已完成\", \"office\": \"教務處\", \"assignee\": \"demo_office_academic\"}], \"files\": []}', '2026-10-21 01:36:24'),
(77, 'admin_cases', '48', '受理案件', '教務處示範承辦人', '教職員', '127.0.0.1', '{\"id\": 48, \"student_id\": \"S112001\", \"student_name\": \"王小明\", \"title\": \"【處室示範】教務處｜已退件：可查看原因\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"學籍證明申請\", \"office\": \"教務處\", \"assignee\": \"\", \"applicant_username\": \"student1\", \"applicant_role\": \"學生\", \"answers\": {\"證明用途\": \"【示範】證明用途：操作練習用\", \"申請份數\": \"【示範】申請份數：操作練習用\"}, \"workflow\": [{\"name\": \"學籍資料核對\", \"office\": \"教務處\", \"checks\": [\"核對在學身分\", \"確認申請用途\"]}, {\"name\": \"證明製發\", \"office\": \"教務處\", \"checks\": [\"確認證明內容\", \"記錄交付方式\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"身分驗證資料\"], \"status\": \"待受理\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:36:24\", \"updated_at\": \"2026-10-21 09:36:24\", \"revision\": 1, \"requirements\": [], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:24\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"教務處\", \"assignee\": \"\"}], \"files\": []}', '{\"id\": 48, \"student_id\": \"S112001\", \"student_name\": \"王小明\", \"title\": \"【處室示範】教務處｜已退件：可查看原因\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"學籍證明申請\", \"office\": \"教務處\", \"assignee\": \"demo_office_academic\", \"applicant_username\": \"student1\", \"applicant_role\": \"學生\", \"answers\": {\"證明用途\": \"【示範】證明用途：操作練習用\", \"申請份數\": \"【示範】申請份數：操作練習用\"}, \"workflow\": [{\"name\": \"學籍資料核對\", \"office\": \"教務處\", \"checks\": [\"核對在學身分\", \"確認申請用途\"]}, {\"name\": \"證明製發\", \"office\": \"教務處\", \"checks\": [\"確認證明內容\", \"記錄交付方式\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"身分驗證資料\"], \"status\": \"處理中\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:36:24\", \"updated_at\": \"2026-10-21 09:36:24\", \"revision\": 2, \"requirements\": [], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:24\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"教務處\", \"assignee\": \"\"}, {\"at\": \"2026-10-21 09:36:24\", \"actor\": \"教務處示範承辦人\", \"username\": \"demo_office_academic\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"教務處\", \"assignee\": \"demo_office_academic\"}], \"files\": []}', '2026-10-21 01:36:24'),
(78, 'admin_cases', '48', '退件結案', '教務處示範承辦人', '教職員', '127.0.0.1', '{\"id\": 48, \"student_id\": \"S112001\", \"student_name\": \"王小明\", \"title\": \"【處室示範】教務處｜已退件：可查看原因\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"學籍證明申請\", \"office\": \"教務處\", \"assignee\": \"demo_office_academic\", \"applicant_username\": \"student1\", \"applicant_role\": \"學生\", \"answers\": {\"證明用途\": \"【示範】證明用途：操作練習用\", \"申請份數\": \"【示範】申請份數：操作練習用\"}, \"workflow\": [{\"name\": \"學籍資料核對\", \"office\": \"教務處\", \"checks\": [\"核對在學身分\", \"確認申請用途\"]}, {\"name\": \"證明製發\", \"office\": \"教務處\", \"checks\": [\"確認證明內容\", \"記錄交付方式\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"身分驗證資料\"], \"status\": \"處理中\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:36:24\", \"updated_at\": \"2026-10-21 09:36:24\", \"revision\": 2, \"requirements\": [], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:24\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"教務處\", \"assignee\": \"\"}, {\"at\": \"2026-10-21 09:36:24\", \"actor\": \"教務處示範承辦人\", \"username\": \"demo_office_academic\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"教務處\", \"assignee\": \"demo_office_academic\"}], \"files\": []}', '{\"id\": 48, \"student_id\": \"S112001\", \"student_name\": \"王小明\", \"title\": \"【處室示範】教務處｜已退件：可查看原因\", \"detail\": \"虛構示範資料，僅供切換處室、分派、逐關檢核與補件操作，不代表正式申請。\", \"kind\": \"學籍證明申請\", \"office\": \"教務處\", \"assignee\": \"demo_office_academic\", \"applicant_username\": \"student1\", \"applicant_role\": \"學生\", \"answers\": {\"證明用途\": \"【示範】證明用途：操作練習用\", \"申請份數\": \"【示範】申請份數：操作練習用\"}, \"workflow\": [{\"name\": \"學籍資料核對\", \"office\": \"教務處\", \"checks\": [\"核對在學身分\", \"確認申請用途\"]}, {\"name\": \"證明製發\", \"office\": \"教務處\", \"checks\": [\"確認證明內容\", \"記錄交付方式\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"身分驗證資料\"], \"status\": \"已退件\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:36:24\", \"updated_at\": \"2026-10-21 09:36:24\", \"revision\": 3, \"requirements\": [], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:36:24\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"教務處\", \"assignee\": \"\"}, {\"at\": \"2026-10-21 09:36:24\", \"actor\": \"教務處示範承辦人\", \"username\": \"demo_office_academic\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"教務處\", \"assignee\": \"demo_office_academic\"}, {\"at\": \"2026-10-21 09:36:24\", \"actor\": \"教務處示範承辦人\", \"username\": \"demo_office_academic\", \"action\": \"退件結案\", \"note\": \"【示範】展示資料不適用時的退件結案，不代表真實資格判斷。\", \"status\": \"已退件\", \"office\": \"教務處\", \"assignee\": \"demo_office_academic\"}], \"files\": []}', '2026-10-21 01:36:24'),
(79, 'admin_cases', '50', '受理案件', '總務處示範承辦人', '教職員', '127.0.0.1', '{\"id\": 50, \"student_id\": \"S112001\", \"student_name\": \"王小明\", \"title\": \"【瀏覽器驗收】總務處逐關辦理與補件\", \"detail\": \"虛構測試，驗證總務處獨立流程與學生補件。\", \"kind\": \"設備報修申請\", \"office\": \"總務處\", \"assignee\": \"\", \"applicant_username\": \"student1\", \"applicant_role\": \"學生\", \"answers\": {\"設備位置\": \"示範教室 A301\", \"故障情形\": \"虛構投影設備問題，供操作驗收\"}, \"workflow\": [{\"name\": \"報修受理與派工\", \"office\": \"總務處\", \"checks\": [\"確認故障位置\", \"安排處理人員\"]}, {\"name\": \"修繕與驗收\", \"office\": \"總務處\", \"checks\": [\"記錄處理情形\", \"確認設備恢復狀態\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"故障照片（可於補件時補交）\"], \"status\": \"待受理\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:37:29\", \"updated_at\": \"2026-10-21 09:37:29\", \"revision\": 1, \"requirements\": [], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:37:29\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"總務處\", \"assignee\": \"\"}], \"files\": []}', '{\"id\": 50, \"student_id\": \"S112001\", \"student_name\": \"王小明\", \"title\": \"【瀏覽器驗收】總務處逐關辦理與補件\", \"detail\": \"虛構測試，驗證總務處獨立流程與學生補件。\", \"kind\": \"設備報修申請\", \"office\": \"總務處\", \"assignee\": \"demo_office_general\", \"applicant_username\": \"student1\", \"applicant_role\": \"學生\", \"answers\": {\"設備位置\": \"示範教室 A301\", \"故障情形\": \"虛構投影設備問題，供操作驗收\"}, \"workflow\": [{\"name\": \"報修受理與派工\", \"office\": \"總務處\", \"checks\": [\"確認故障位置\", \"安排處理人員\"]}, {\"name\": \"修繕與驗收\", \"office\": \"總務處\", \"checks\": [\"記錄處理情形\", \"確認設備恢復狀態\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"故障照片（可於補件時補交）\"], \"status\": \"處理中\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:37:29\", \"updated_at\": \"2026-10-21 09:37:45\", \"revision\": 2, \"requirements\": [], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:37:29\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"總務處\", \"assignee\": \"\"}, {\"at\": \"2026-10-21 09:37:45\", \"actor\": \"總務處示範承辦人\", \"username\": \"demo_office_general\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"總務處\", \"assignee\": \"demo_office_general\"}], \"files\": []}', '2026-10-21 01:37:45'),
(80, 'admin_cases', '50', '要求補件', '總務處示範承辦人', '教職員', '127.0.0.1', '{\"id\": 50, \"student_id\": \"S112001\", \"student_name\": \"王小明\", \"title\": \"【瀏覽器驗收】總務處逐關辦理與補件\", \"detail\": \"虛構測試，驗證總務處獨立流程與學生補件。\", \"kind\": \"設備報修申請\", \"office\": \"總務處\", \"assignee\": \"demo_office_general\", \"applicant_username\": \"student1\", \"applicant_role\": \"學生\", \"answers\": {\"設備位置\": \"示範教室 A301\", \"故障情形\": \"虛構投影設備問題，供操作驗收\"}, \"workflow\": [{\"name\": \"報修受理與派工\", \"office\": \"總務處\", \"checks\": [\"確認故障位置\", \"安排處理人員\"]}, {\"name\": \"修繕與驗收\", \"office\": \"總務處\", \"checks\": [\"記錄處理情形\", \"確認設備恢復狀態\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"故障照片（可於補件時補交）\"], \"status\": \"處理中\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:37:29\", \"updated_at\": \"2026-10-21 09:37:45\", \"revision\": 2, \"requirements\": [], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:37:29\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"總務處\", \"assignee\": \"\"}, {\"at\": \"2026-10-21 09:37:45\", \"actor\": \"總務處示範承辦人\", \"username\": \"demo_office_general\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"總務處\", \"assignee\": \"demo_office_general\"}], \"files\": []}', '{\"id\": 50, \"student_id\": \"S112001\", \"student_name\": \"王小明\", \"title\": \"【瀏覽器驗收】總務處逐關辦理與補件\", \"detail\": \"虛構測試，驗證總務處獨立流程與學生補件。\", \"kind\": \"設備報修申請\", \"office\": \"總務處\", \"assignee\": \"demo_office_general\", \"applicant_username\": \"student1\", \"applicant_role\": \"學生\", \"answers\": {\"設備位置\": \"示範教室 A301\", \"故障情形\": \"虛構投影設備問題，供操作驗收\"}, \"workflow\": [{\"name\": \"報修受理與派工\", \"office\": \"總務處\", \"checks\": [\"確認故障位置\", \"安排處理人員\"]}, {\"name\": \"修繕與驗收\", \"office\": \"總務處\", \"checks\": [\"記錄處理情形\", \"確認設備恢復狀態\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"故障照片（可於補件時補交）\"], \"status\": \"待補件\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:37:29\", \"updated_at\": \"2026-10-21 09:37:46\", \"revision\": 3, \"requirements\": [\"請補充故障發生時間\"], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:37:29\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"總務處\", \"assignee\": \"\"}, {\"at\": \"2026-10-21 09:37:45\", \"actor\": \"總務處示範承辦人\", \"username\": \"demo_office_general\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"總務處\", \"assignee\": \"demo_office_general\"}, {\"at\": \"2026-10-21 09:37:46\", \"actor\": \"總務處示範承辦人\", \"username\": \"demo_office_general\", \"action\": \"要求補件\", \"note\": \"【瀏覽器驗收】請補充問題發生時間，便於派工。\\n應補資料：請補充故障發生時間\\n期限：2026-10-28\", \"status\": \"待補件\", \"office\": \"總務處\", \"assignee\": \"demo_office_general\"}], \"files\": []}', '2026-10-21 01:37:46'),
(81, 'admin_cases', '50', '補件重新送審', '王小明', '學生', '127.0.0.1', '{\"id\": 50, \"student_id\": \"S112001\", \"student_name\": \"王小明\", \"title\": \"【瀏覽器驗收】總務處逐關辦理與補件\", \"detail\": \"虛構測試，驗證總務處獨立流程與學生補件。\", \"kind\": \"設備報修申請\", \"office\": \"總務處\", \"assignee\": \"demo_office_general\", \"applicant_username\": \"student1\", \"applicant_role\": \"學生\", \"answers\": {\"設備位置\": \"示範教室 A301\", \"故障情形\": \"虛構投影設備問題，供操作驗收\"}, \"workflow\": [{\"name\": \"報修受理與派工\", \"office\": \"總務處\", \"checks\": [\"確認故障位置\", \"安排處理人員\"]}, {\"name\": \"修繕與驗收\", \"office\": \"總務處\", \"checks\": [\"記錄處理情形\", \"確認設備恢復狀態\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"故障照片（可於補件時補交）\"], \"status\": \"待補件\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:37:29\", \"updated_at\": \"2026-10-21 09:37:46\", \"revision\": 3, \"requirements\": [\"請補充故障發生時間\"], \"supplements\": [], \"history\": [{\"at\": \"2026-10-21 09:37:29\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"總務處\", \"assignee\": \"\"}, {\"at\": \"2026-10-21 09:37:45\", \"actor\": \"總務處示範承辦人\", \"username\": \"demo_office_general\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"總務處\", \"assignee\": \"demo_office_general\"}, {\"at\": \"2026-10-21 09:37:46\", \"actor\": \"總務處示範承辦人\", \"username\": \"demo_office_general\", \"action\": \"要求補件\", \"note\": \"【瀏覽器驗收】請補充問題發生時間，便於派工。\\n應補資料：請補充故障發生時間\\n期限：2026-10-28\", \"status\": \"待補件\", \"office\": \"總務處\", \"assignee\": \"demo_office_general\"}], \"files\": []}', '{\"id\": 50, \"student_id\": \"S112001\", \"student_name\": \"王小明\", \"title\": \"【瀏覽器驗收】總務處逐關辦理與補件\", \"detail\": \"虛構測試，驗證總務處獨立流程與學生補件。\", \"kind\": \"設備報修申請\", \"office\": \"總務處\", \"assignee\": \"demo_office_general\", \"applicant_username\": \"student1\", \"applicant_role\": \"學生\", \"answers\": {\"設備位置\": \"示範教室 A301\", \"故障情形\": \"虛構投影設備問題，供操作驗收\"}, \"workflow\": [{\"name\": \"報修受理與派工\", \"office\": \"總務處\", \"checks\": [\"確認故障位置\", \"安排處理人員\"]}, {\"name\": \"修繕與驗收\", \"office\": \"總務處\", \"checks\": [\"記錄處理情形\", \"確認設備恢復狀態\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"故障照片（可於補件時補交）\"], \"status\": \"重新送審\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:37:29\", \"updated_at\": \"2026-10-21 09:37:59\", \"revision\": 4, \"requirements\": [\"請補充故障發生時間\"], \"supplements\": [{\"at\": \"2026-10-21 09:37:59\", \"note\": \"【瀏覽器驗收】故障發生於示範日期上午，已補充。\", \"checked\": [\"請補充故障發生時間\"], \"files\": []}], \"history\": [{\"at\": \"2026-10-21 09:37:29\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"總務處\", \"assignee\": \"\"}, {\"at\": \"2026-10-21 09:37:45\", \"actor\": \"總務處示範承辦人\", \"username\": \"demo_office_general\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"總務處\", \"assignee\": \"demo_office_general\"}, {\"at\": \"2026-10-21 09:37:46\", \"actor\": \"總務處示範承辦人\", \"username\": \"demo_office_general\", \"action\": \"要求補件\", \"note\": \"【瀏覽器驗收】請補充問題發生時間，便於派工。\\n應補資料：請補充故障發生時間\\n期限：2026-10-28\", \"status\": \"待補件\", \"office\": \"總務處\", \"assignee\": \"demo_office_general\"}, {\"at\": \"2026-10-21 09:37:59\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"補件重新送審\", \"note\": \"【瀏覽器驗收】故障發生於示範日期上午，已補充。\", \"status\": \"重新送審\", \"office\": \"總務處\", \"assignee\": \"demo_office_general\"}], \"files\": []}', '2026-10-21 01:37:59'),
(82, 'admin_cases', '50', '受理案件', '總務處示範承辦人', '教職員', '127.0.0.1', '{\"id\": 50, \"student_id\": \"S112001\", \"student_name\": \"王小明\", \"title\": \"【瀏覽器驗收】總務處逐關辦理與補件\", \"detail\": \"虛構測試，驗證總務處獨立流程與學生補件。\", \"kind\": \"設備報修申請\", \"office\": \"總務處\", \"assignee\": \"demo_office_general\", \"applicant_username\": \"student1\", \"applicant_role\": \"學生\", \"answers\": {\"設備位置\": \"示範教室 A301\", \"故障情形\": \"虛構投影設備問題，供操作驗收\"}, \"workflow\": [{\"name\": \"報修受理與派工\", \"office\": \"總務處\", \"checks\": [\"確認故障位置\", \"安排處理人員\"]}, {\"name\": \"修繕與驗收\", \"office\": \"總務處\", \"checks\": [\"記錄處理情形\", \"確認設備恢復狀態\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"故障照片（可於補件時補交）\"], \"status\": \"重新送審\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:37:29\", \"updated_at\": \"2026-10-21 09:37:59\", \"revision\": 4, \"requirements\": [\"請補充故障發生時間\"], \"supplements\": [{\"at\": \"2026-10-21 09:37:59\", \"note\": \"【瀏覽器驗收】故障發生於示範日期上午，已補充。\", \"checked\": [\"請補充故障發生時間\"], \"files\": []}], \"history\": [{\"at\": \"2026-10-21 09:37:29\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"總務處\", \"assignee\": \"\"}, {\"at\": \"2026-10-21 09:37:45\", \"actor\": \"總務處示範承辦人\", \"username\": \"demo_office_general\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"總務處\", \"assignee\": \"demo_office_general\"}, {\"at\": \"2026-10-21 09:37:46\", \"actor\": \"總務處示範承辦人\", \"username\": \"demo_office_general\", \"action\": \"要求補件\", \"note\": \"【瀏覽器驗收】請補充問題發生時間，便於派工。\\n應補資料：請補充故障發生時間\\n期限：2026-10-28\", \"status\": \"待補件\", \"office\": \"總務處\", \"assignee\": \"demo_office_general\"}, {\"at\": \"2026-10-21 09:37:59\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"補件重新送審\", \"note\": \"【瀏覽器驗收】故障發生於示範日期上午，已補充。\", \"status\": \"重新送審\", \"office\": \"總務處\", \"assignee\": \"demo_office_general\"}], \"files\": []}', '{\"id\": 50, \"student_id\": \"S112001\", \"student_name\": \"王小明\", \"title\": \"【瀏覽器驗收】總務處逐關辦理與補件\", \"detail\": \"虛構測試，驗證總務處獨立流程與學生補件。\", \"kind\": \"設備報修申請\", \"office\": \"總務處\", \"assignee\": \"demo_office_general\", \"applicant_username\": \"student1\", \"applicant_role\": \"學生\", \"answers\": {\"設備位置\": \"示範教室 A301\", \"故障情形\": \"虛構投影設備問題，供操作驗收\"}, \"workflow\": [{\"name\": \"報修受理與派工\", \"office\": \"總務處\", \"checks\": [\"確認故障位置\", \"安排處理人員\"]}, {\"name\": \"修繕與驗收\", \"office\": \"總務處\", \"checks\": [\"記錄處理情形\", \"確認設備恢復狀態\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"故障照片（可於補件時補交）\"], \"status\": \"處理中\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:37:29\", \"updated_at\": \"2026-10-21 09:38:01\", \"revision\": 5, \"requirements\": [\"請補充故障發生時間\"], \"supplements\": [{\"at\": \"2026-10-21 09:37:59\", \"note\": \"【瀏覽器驗收】故障發生於示範日期上午，已補充。\", \"checked\": [\"請補充故障發生時間\"], \"files\": []}], \"history\": [{\"at\": \"2026-10-21 09:37:29\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"總務處\", \"assignee\": \"\"}, {\"at\": \"2026-10-21 09:37:45\", \"actor\": \"總務處示範承辦人\", \"username\": \"demo_office_general\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"總務處\", \"assignee\": \"demo_office_general\"}, {\"at\": \"2026-10-21 09:37:46\", \"actor\": \"總務處示範承辦人\", \"username\": \"demo_office_general\", \"action\": \"要求補件\", \"note\": \"【瀏覽器驗收】請補充問題發生時間，便於派工。\\n應補資料：請補充故障發生時間\\n期限：2026-10-28\", \"status\": \"待補件\", \"office\": \"總務處\", \"assignee\": \"demo_office_general\"}, {\"at\": \"2026-10-21 09:37:59\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"補件重新送審\", \"note\": \"【瀏覽器驗收】故障發生於示範日期上午，已補充。\", \"status\": \"重新送審\", \"office\": \"總務處\", \"assignee\": \"demo_office_general\"}, {\"at\": \"2026-10-21 09:38:01\", \"actor\": \"總務處示範承辦人\", \"username\": \"demo_office_general\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"總務處\", \"assignee\": \"demo_office_general\"}], \"files\": []}', '2026-10-21 01:38:01'),
(83, 'admin_cases', '50', '完成步驟：報修受理與派工', '總務處示範承辦人', '教職員', '127.0.0.1', '{\"id\": 50, \"student_id\": \"S112001\", \"student_name\": \"王小明\", \"title\": \"【瀏覽器驗收】總務處逐關辦理與補件\", \"detail\": \"虛構測試，驗證總務處獨立流程與學生補件。\", \"kind\": \"設備報修申請\", \"office\": \"總務處\", \"assignee\": \"demo_office_general\", \"applicant_username\": \"student1\", \"applicant_role\": \"學生\", \"answers\": {\"設備位置\": \"示範教室 A301\", \"故障情形\": \"虛構投影設備問題，供操作驗收\"}, \"workflow\": [{\"name\": \"報修受理與派工\", \"office\": \"總務處\", \"checks\": [\"確認故障位置\", \"安排處理人員\"]}, {\"name\": \"修繕與驗收\", \"office\": \"總務處\", \"checks\": [\"記錄處理情形\", \"確認設備恢復狀態\"]}], \"workflow_index\": 0, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"故障照片（可於補件時補交）\"], \"status\": \"處理中\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:37:29\", \"updated_at\": \"2026-10-21 09:38:01\", \"revision\": 5, \"requirements\": [\"請補充故障發生時間\"], \"supplements\": [{\"at\": \"2026-10-21 09:37:59\", \"note\": \"【瀏覽器驗收】故障發生於示範日期上午，已補充。\", \"checked\": [\"請補充故障發生時間\"], \"files\": []}], \"history\": [{\"at\": \"2026-10-21 09:37:29\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"總務處\", \"assignee\": \"\"}, {\"at\": \"2026-10-21 09:37:45\", \"actor\": \"總務處示範承辦人\", \"username\": \"demo_office_general\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"總務處\", \"assignee\": \"demo_office_general\"}, {\"at\": \"2026-10-21 09:37:46\", \"actor\": \"總務處示範承辦人\", \"username\": \"demo_office_general\", \"action\": \"要求補件\", \"note\": \"【瀏覽器驗收】請補充問題發生時間，便於派工。\\n應補資料：請補充故障發生時間\\n期限：2026-10-28\", \"status\": \"待補件\", \"office\": \"總務處\", \"assignee\": \"demo_office_general\"}, {\"at\": \"2026-10-21 09:37:59\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"補件重新送審\", \"note\": \"【瀏覽器驗收】故障發生於示範日期上午，已補充。\", \"status\": \"重新送審\", \"office\": \"總務處\", \"assignee\": \"demo_office_general\"}, {\"at\": \"2026-10-21 09:38:01\", \"actor\": \"總務處示範承辦人\", \"username\": \"demo_office_general\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"總務處\", \"assignee\": \"demo_office_general\"}], \"files\": []}', '{\"id\": 50, \"student_id\": \"S112001\", \"student_name\": \"王小明\", \"title\": \"【瀏覽器驗收】總務處逐關辦理與補件\", \"detail\": \"虛構測試，驗證總務處獨立流程與學生補件。\", \"kind\": \"設備報修申請\", \"office\": \"總務處\", \"assignee\": \"\", \"applicant_username\": \"student1\", \"applicant_role\": \"學生\", \"answers\": {\"設備位置\": \"示範教室 A301\", \"故障情形\": \"虛構投影設備問題，供操作驗收\"}, \"workflow\": [{\"name\": \"報修受理與派工\", \"office\": \"總務處\", \"checks\": [\"確認故障位置\", \"安排處理人員\"]}, {\"name\": \"修繕與驗收\", \"office\": \"總務處\", \"checks\": [\"記錄處理情形\", \"確認設備恢復狀態\"]}], \"workflow_index\": 1, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"故障照片（可於補件時補交）\"], \"status\": \"待受理\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:37:29\", \"updated_at\": \"2026-10-21 09:38:09\", \"revision\": 6, \"requirements\": [\"請補充故障發生時間\"], \"supplements\": [{\"at\": \"2026-10-21 09:37:59\", \"note\": \"【瀏覽器驗收】故障發生於示範日期上午，已補充。\", \"checked\": [\"請補充故障發生時間\"], \"files\": []}], \"history\": [{\"at\": \"2026-10-21 09:37:29\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"總務處\", \"assignee\": \"\"}, {\"at\": \"2026-10-21 09:37:45\", \"actor\": \"總務處示範承辦人\", \"username\": \"demo_office_general\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"總務處\", \"assignee\": \"demo_office_general\"}, {\"at\": \"2026-10-21 09:37:46\", \"actor\": \"總務處示範承辦人\", \"username\": \"demo_office_general\", \"action\": \"要求補件\", \"note\": \"【瀏覽器驗收】請補充問題發生時間，便於派工。\\n應補資料：請補充故障發生時間\\n期限：2026-10-28\", \"status\": \"待補件\", \"office\": \"總務處\", \"assignee\": \"demo_office_general\"}, {\"at\": \"2026-10-21 09:37:59\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"補件重新送審\", \"note\": \"【瀏覽器驗收】故障發生於示範日期上午，已補充。\", \"status\": \"重新送審\", \"office\": \"總務處\", \"assignee\": \"demo_office_general\"}, {\"at\": \"2026-10-21 09:38:01\", \"actor\": \"總務處示範承辦人\", \"username\": \"demo_office_general\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"總務處\", \"assignee\": \"demo_office_general\"}, {\"at\": \"2026-10-21 09:38:09\", \"actor\": \"總務處示範承辦人\", \"username\": \"demo_office_general\", \"action\": \"完成步驟：報修受理與派工\", \"note\": \"【瀏覽器驗收】第一階段派工資料確認。\\n下一步：修繕與驗收（總務處）\", \"status\": \"待受理\", \"office\": \"總務處\", \"assignee\": \"\"}], \"files\": []}', '2026-10-21 01:38:09'),
(84, 'admin_cases', '50', '受理案件', '總務處示範承辦人', '教職員', '127.0.0.1', '{\"id\": 50, \"student_id\": \"S112001\", \"student_name\": \"王小明\", \"title\": \"【瀏覽器驗收】總務處逐關辦理與補件\", \"detail\": \"虛構測試，驗證總務處獨立流程與學生補件。\", \"kind\": \"設備報修申請\", \"office\": \"總務處\", \"assignee\": \"\", \"applicant_username\": \"student1\", \"applicant_role\": \"學生\", \"answers\": {\"設備位置\": \"示範教室 A301\", \"故障情形\": \"虛構投影設備問題，供操作驗收\"}, \"workflow\": [{\"name\": \"報修受理與派工\", \"office\": \"總務處\", \"checks\": [\"確認故障位置\", \"安排處理人員\"]}, {\"name\": \"修繕與驗收\", \"office\": \"總務處\", \"checks\": [\"記錄處理情形\", \"確認設備恢復狀態\"]}], \"workflow_index\": 1, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"故障照片（可於補件時補交）\"], \"status\": \"待受理\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:37:29\", \"updated_at\": \"2026-10-21 09:38:09\", \"revision\": 6, \"requirements\": [\"請補充故障發生時間\"], \"supplements\": [{\"at\": \"2026-10-21 09:37:59\", \"note\": \"【瀏覽器驗收】故障發生於示範日期上午，已補充。\", \"checked\": [\"請補充故障發生時間\"], \"files\": []}], \"history\": [{\"at\": \"2026-10-21 09:37:29\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"總務處\", \"assignee\": \"\"}, {\"at\": \"2026-10-21 09:37:45\", \"actor\": \"總務處示範承辦人\", \"username\": \"demo_office_general\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"總務處\", \"assignee\": \"demo_office_general\"}, {\"at\": \"2026-10-21 09:37:46\", \"actor\": \"總務處示範承辦人\", \"username\": \"demo_office_general\", \"action\": \"要求補件\", \"note\": \"【瀏覽器驗收】請補充問題發生時間，便於派工。\\n應補資料：請補充故障發生時間\\n期限：2026-10-28\", \"status\": \"待補件\", \"office\": \"總務處\", \"assignee\": \"demo_office_general\"}, {\"at\": \"2026-10-21 09:37:59\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"補件重新送審\", \"note\": \"【瀏覽器驗收】故障發生於示範日期上午，已補充。\", \"status\": \"重新送審\", \"office\": \"總務處\", \"assignee\": \"demo_office_general\"}, {\"at\": \"2026-10-21 09:38:01\", \"actor\": \"總務處示範承辦人\", \"username\": \"demo_office_general\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"總務處\", \"assignee\": \"demo_office_general\"}, {\"at\": \"2026-10-21 09:38:09\", \"actor\": \"總務處示範承辦人\", \"username\": \"demo_office_general\", \"action\": \"完成步驟：報修受理與派工\", \"note\": \"【瀏覽器驗收】第一階段派工資料確認。\\n下一步：修繕與驗收（總務處）\", \"status\": \"待受理\", \"office\": \"總務處\", \"assignee\": \"\"}], \"files\": []}', '{\"id\": 50, \"student_id\": \"S112001\", \"student_name\": \"王小明\", \"title\": \"【瀏覽器驗收】總務處逐關辦理與補件\", \"detail\": \"虛構測試，驗證總務處獨立流程與學生補件。\", \"kind\": \"設備報修申請\", \"office\": \"總務處\", \"assignee\": \"demo_office_general\", \"applicant_username\": \"student1\", \"applicant_role\": \"學生\", \"answers\": {\"設備位置\": \"示範教室 A301\", \"故障情形\": \"虛構投影設備問題，供操作驗收\"}, \"workflow\": [{\"name\": \"報修受理與派工\", \"office\": \"總務處\", \"checks\": [\"確認故障位置\", \"安排處理人員\"]}, {\"name\": \"修繕與驗收\", \"office\": \"總務處\", \"checks\": [\"記錄處理情形\", \"確認設備恢復狀態\"]}], \"workflow_index\": 1, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"故障照片（可於補件時補交）\"], \"status\": \"處理中\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:37:29\", \"updated_at\": \"2026-10-21 09:38:10\", \"revision\": 7, \"requirements\": [\"請補充故障發生時間\"], \"supplements\": [{\"at\": \"2026-10-21 09:37:59\", \"note\": \"【瀏覽器驗收】故障發生於示範日期上午，已補充。\", \"checked\": [\"請補充故障發生時間\"], \"files\": []}], \"history\": [{\"at\": \"2026-10-21 09:37:29\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"總務處\", \"assignee\": \"\"}, {\"at\": \"2026-10-21 09:37:45\", \"actor\": \"總務處示範承辦人\", \"username\": \"demo_office_general\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"總務處\", \"assignee\": \"demo_office_general\"}, {\"at\": \"2026-10-21 09:37:46\", \"actor\": \"總務處示範承辦人\", \"username\": \"demo_office_general\", \"action\": \"要求補件\", \"note\": \"【瀏覽器驗收】請補充問題發生時間，便於派工。\\n應補資料：請補充故障發生時間\\n期限：2026-10-28\", \"status\": \"待補件\", \"office\": \"總務處\", \"assignee\": \"demo_office_general\"}, {\"at\": \"2026-10-21 09:37:59\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"補件重新送審\", \"note\": \"【瀏覽器驗收】故障發生於示範日期上午，已補充。\", \"status\": \"重新送審\", \"office\": \"總務處\", \"assignee\": \"demo_office_general\"}, {\"at\": \"2026-10-21 09:38:01\", \"actor\": \"總務處示範承辦人\", \"username\": \"demo_office_general\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"總務處\", \"assignee\": \"demo_office_general\"}, {\"at\": \"2026-10-21 09:38:09\", \"actor\": \"總務處示範承辦人\", \"username\": \"demo_office_general\", \"action\": \"完成步驟：報修受理與派工\", \"note\": \"【瀏覽器驗收】第一階段派工資料確認。\\n下一步：修繕與驗收（總務處）\", \"status\": \"待受理\", \"office\": \"總務處\", \"assignee\": \"\"}, {\"at\": \"2026-10-21 09:38:10\", \"actor\": \"總務處示範承辦人\", \"username\": \"demo_office_general\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"總務處\", \"assignee\": \"demo_office_general\"}], \"files\": []}', '2026-10-21 01:38:10'),
(85, 'admin_cases', '50', '完成案件', '總務處示範承辦人', '教職員', '127.0.0.1', '{\"id\": 50, \"student_id\": \"S112001\", \"student_name\": \"王小明\", \"title\": \"【瀏覽器驗收】總務處逐關辦理與補件\", \"detail\": \"虛構測試，驗證總務處獨立流程與學生補件。\", \"kind\": \"設備報修申請\", \"office\": \"總務處\", \"assignee\": \"demo_office_general\", \"applicant_username\": \"student1\", \"applicant_role\": \"學生\", \"answers\": {\"設備位置\": \"示範教室 A301\", \"故障情形\": \"虛構投影設備問題，供操作驗收\"}, \"workflow\": [{\"name\": \"報修受理與派工\", \"office\": \"總務處\", \"checks\": [\"確認故障位置\", \"安排處理人員\"]}, {\"name\": \"修繕與驗收\", \"office\": \"總務處\", \"checks\": [\"記錄處理情形\", \"確認設備恢復狀態\"]}], \"workflow_index\": 1, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"故障照片（可於補件時補交）\"], \"status\": \"處理中\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:37:29\", \"updated_at\": \"2026-10-21 09:38:10\", \"revision\": 7, \"requirements\": [\"請補充故障發生時間\"], \"supplements\": [{\"at\": \"2026-10-21 09:37:59\", \"note\": \"【瀏覽器驗收】故障發生於示範日期上午，已補充。\", \"checked\": [\"請補充故障發生時間\"], \"files\": []}], \"history\": [{\"at\": \"2026-10-21 09:37:29\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"總務處\", \"assignee\": \"\"}, {\"at\": \"2026-10-21 09:37:45\", \"actor\": \"總務處示範承辦人\", \"username\": \"demo_office_general\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"總務處\", \"assignee\": \"demo_office_general\"}, {\"at\": \"2026-10-21 09:37:46\", \"actor\": \"總務處示範承辦人\", \"username\": \"demo_office_general\", \"action\": \"要求補件\", \"note\": \"【瀏覽器驗收】請補充問題發生時間，便於派工。\\n應補資料：請補充故障發生時間\\n期限：2026-10-28\", \"status\": \"待補件\", \"office\": \"總務處\", \"assignee\": \"demo_office_general\"}, {\"at\": \"2026-10-21 09:37:59\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"補件重新送審\", \"note\": \"【瀏覽器驗收】故障發生於示範日期上午，已補充。\", \"status\": \"重新送審\", \"office\": \"總務處\", \"assignee\": \"demo_office_general\"}, {\"at\": \"2026-10-21 09:38:01\", \"actor\": \"總務處示範承辦人\", \"username\": \"demo_office_general\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"總務處\", \"assignee\": \"demo_office_general\"}, {\"at\": \"2026-10-21 09:38:09\", \"actor\": \"總務處示範承辦人\", \"username\": \"demo_office_general\", \"action\": \"完成步驟：報修受理與派工\", \"note\": \"【瀏覽器驗收】第一階段派工資料確認。\\n下一步：修繕與驗收（總務處）\", \"status\": \"待受理\", \"office\": \"總務處\", \"assignee\": \"\"}, {\"at\": \"2026-10-21 09:38:10\", \"actor\": \"總務處示範承辦人\", \"username\": \"demo_office_general\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"總務處\", \"assignee\": \"demo_office_general\"}], \"files\": []}', '{\"id\": 50, \"student_id\": \"S112001\", \"student_name\": \"王小明\", \"title\": \"【瀏覽器驗收】總務處逐關辦理與補件\", \"detail\": \"虛構測試，驗證總務處獨立流程與學生補件。\", \"kind\": \"設備報修申請\", \"office\": \"總務處\", \"assignee\": \"demo_office_general\", \"applicant_username\": \"student1\", \"applicant_role\": \"學生\", \"answers\": {\"設備位置\": \"示範教室 A301\", \"故障情形\": \"虛構投影設備問題，供操作驗收\"}, \"workflow\": [{\"name\": \"報修受理與派工\", \"office\": \"總務處\", \"checks\": [\"確認故障位置\", \"安排處理人員\"]}, {\"name\": \"修繕與驗收\", \"office\": \"總務處\", \"checks\": [\"記錄處理情形\", \"確認設備恢復狀態\"]}], \"workflow_index\": 1, \"workflow_days\": 7, \"is_demo_workflow\": true, \"documents\": [\"故障照片（可於補件時補交）\"], \"status\": \"已完成\", \"due_date\": \"2026-10-28\", \"created_at\": \"2026-10-21 09:37:29\", \"updated_at\": \"2026-10-21 09:38:11\", \"revision\": 8, \"requirements\": [\"請補充故障發生時間\"], \"supplements\": [{\"at\": \"2026-10-21 09:37:59\", \"note\": \"【瀏覽器驗收】故障發生於示範日期上午，已補充。\", \"checked\": [\"請補充故障發生時間\"], \"files\": []}], \"history\": [{\"at\": \"2026-10-21 09:37:29\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"送出申請\", \"note\": \"\", \"status\": \"待受理\", \"office\": \"總務處\", \"assignee\": \"\"}, {\"at\": \"2026-10-21 09:37:45\", \"actor\": \"總務處示範承辦人\", \"username\": \"demo_office_general\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"總務處\", \"assignee\": \"demo_office_general\"}, {\"at\": \"2026-10-21 09:37:46\", \"actor\": \"總務處示範承辦人\", \"username\": \"demo_office_general\", \"action\": \"要求補件\", \"note\": \"【瀏覽器驗收】請補充問題發生時間，便於派工。\\n應補資料：請補充故障發生時間\\n期限：2026-10-28\", \"status\": \"待補件\", \"office\": \"總務處\", \"assignee\": \"demo_office_general\"}, {\"at\": \"2026-10-21 09:37:59\", \"actor\": \"王小明\", \"username\": \"student1\", \"action\": \"補件重新送審\", \"note\": \"【瀏覽器驗收】故障發生於示範日期上午，已補充。\", \"status\": \"重新送審\", \"office\": \"總務處\", \"assignee\": \"demo_office_general\"}, {\"at\": \"2026-10-21 09:38:01\", \"actor\": \"總務處示範承辦人\", \"username\": \"demo_office_general\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"總務處\", \"assignee\": \"demo_office_general\"}, {\"at\": \"2026-10-21 09:38:09\", \"actor\": \"總務處示範承辦人\", \"username\": \"demo_office_general\", \"action\": \"完成步驟：報修受理與派工\", \"note\": \"【瀏覽器驗收】第一階段派工資料確認。\\n下一步：修繕與驗收（總務處）\", \"status\": \"待受理\", \"office\": \"總務處\", \"assignee\": \"\"}, {\"at\": \"2026-10-21 09:38:10\", \"actor\": \"總務處示範承辦人\", \"username\": \"demo_office_general\", \"action\": \"受理案件\", \"note\": \"\", \"status\": \"處理中\", \"office\": \"總務處\", \"assignee\": \"demo_office_general\"}, {\"at\": \"2026-10-21 09:38:11\", \"actor\": \"總務處示範承辦人\", \"username\": \"demo_office_general\", \"action\": \"完成案件\", \"note\": \"【瀏覽器驗收】修繕與驗收檢核完成，示範全流程結案。\", \"status\": \"已完成\", \"office\": \"總務處\", \"assignee\": \"demo_office_general\"}], \"files\": []}', '2026-10-21 01:38:11'),
(86, 'admin_offices', 'configuration', '修改', '系統超級管理員', '管理員', '127.0.0.1', '{\"members\": {\"demo_office_academic\": \"教務處\", \"demo_office_accounting\": \"會計室\", \"demo_office_admissions\": \"招生中心\", \"demo_office_extension\": \"推廣教育中心\", \"demo_office_general\": \"總務處\", \"demo_office_highered\": \"高教深耕辦公室\", \"demo_office_institutional\": \"校務研究辦公室\", \"demo_office_international\": \"國際暨兩岸事務處\", \"demo_office_library\": \"資訊暨圖書中心\", \"demo_office_personnel\": \"人事室\", \"demo_office_research\": \"研究發展處\", \"demo_office_secretary\": \"秘書室\", \"demo_office_sports\": \"體育室\", \"demo_office_student\": \"學生事務處\", \"demo_office_teaching\": \"教學發展暨資源中心\", \"dorm_demo\": \"學生事務處\", \"staff1\": \"教務處\"}, \"offices\": [\"教務處\", \"學生事務處\", \"總務處\", \"研究發展處\", \"秘書室\", \"資訊暨圖書中心\", \"會計室\", \"人事室\", \"教學發展暨資源中心\", \"招生中心\", \"體育室\", \"校務研究辦公室\", \"國際暨兩岸事務處\", \"高教深耕辦公室\", \"推廣教育中心\"]}', '{\"workflow_name\": \"經費核銷資料檢核\", \"workflow\": {\"office\": \"會計室\", \"fields\": [\"經費來源\", \"金額與用途\"], \"documents\": [\"支出說明\", \"收據或發票影本\"], \"days\": 7, \"steps\": [{\"name\": \"憑證初核\", \"office\": \"會計室\", \"checks\": [\"確認支出用途\", \"確認憑證完整\"]}, {\"name\": \"預算與科目核對\", \"office\": \"會計室\", \"checks\": [\"核對經費來源\", \"確認會計科目\"]}, {\"name\": \"核對結果登錄\", \"office\": \"會計室\", \"checks\": [\"登錄檢核結果\", \"交付後續辦理事項\"]}], \"roles\": [\"教職員\", \"管理員\"]}}', '2026-10-21 01:39:37'),
(87, 'activity_campaigns', '4', '新增', '資訊管理科（五專）科助', '科助', '127.0.0.1', NULL, '{\"title\": \"【流程示範】資管科機器人體驗賽\", \"target\": \"資管五忠\", \"reply_deadline\": \"2026-11-05\"}', '2026-10-29 06:55:18'),
(88, 'meetings', '1', '新增', '王小明', '學生', '127.0.0.1', NULL, '{\"title\": \"開會\", \"start_at\": \"2026-11-04 09:18\", \"invited\": 1}', '2026-11-04 01:17:25'),
(89, 'knowledge_base', '6', '新增', '系統超級管理員', '管理員', NULL, NULL, '{\"id\": 6, \"category_id\": 1, \"category_name\": \"教務學則與選課\", \"subcategory\": \"測試\", \"keyword\": \"QA稽核測試\", \"official_term\": \"QA稽核測試\", \"content\": \"驗證修改紀錄功能\", \"doc_name\": \"QA.pdf\", \"page\": 1, \"url\": \"https://www.ukn.edu.tw/\", \"updated_at\": \"2026-10-05\"}', '2026-10-05 03:55:20'),
(90, 'knowledge_base', '6', '刪除', '系統超級管理員', '管理員', NULL, '{\"id\": 6, \"category_id\": 1, \"category_name\": \"教務學則與選課\", \"subcategory\": \"測試\", \"keyword\": \"QA稽核測試\", \"official_term\": \"QA稽核測試\", \"content\": \"驗證修改紀錄功能\", \"doc_name\": \"QA.pdf\", \"page\": 1, \"url\": \"https://www.ukn.edu.tw/\", \"updated_at\": \"2026-10-05\"}', NULL, '2026-10-05 03:55:20'),
(91, 'knowledge_base', '6', '新增', '系統超級管理員', '管理員', NULL, NULL, '{\"id\": 6, \"category_id\": 1, \"category_name\": \"教務學則與選課\", \"subcategory\": \"複測\", \"keyword\": \"QA複測條文\", \"official_term\": \"QA複測條文\", \"content\": \"複測用\", \"doc_name\": \"QA.pdf\", \"page\": 1, \"url\": \"https://www.ukn.edu.tw/\", \"updated_at\": \"2026-10-05\"}', '2026-10-05 04:05:02'),
(92, 'knowledge_base', '6', '刪除', '系統超級管理員', '管理員', NULL, '{\"id\": 6, \"category_id\": 1, \"category_name\": \"教務學則與選課\", \"subcategory\": \"複測\", \"keyword\": \"QA複測條文\", \"official_term\": \"QA複測條文\", \"content\": \"複測用\", \"doc_name\": \"QA.pdf\", \"page\": 1, \"url\": \"https://www.ukn.edu.tw/\", \"updated_at\": \"2026-10-05\"}', NULL, '2026-10-05 04:05:02'),
(93, 'report_files', '1', '新增', '系統超級管理員', '管理員', NULL, NULL, '{\"id\": 1, \"title\": \"校慶專刊 2026\", \"category\": \"校慶\", \"description\": \"校慶活動專刊報表檔案\", \"file_url\": \"/uploads/report_20261008_104515_10c53b.pdf\", \"file_name\": \"qa_report_test.pdf\", \"file_type\": \"pdf\", \"allowed_roles\": [\"all\"], \"uploaded_by\": \"系統超級管理員\", \"uploaded_by_username\": \"admin\", \"uploaded_at\": \"2026-10-08 10:45:15\", \"download_count\": 0}', '2026-10-08 02:45:15'),
(94, 'report_files', '1', '刪除', '系統超級管理員', '管理員', NULL, '{\"id\": 1, \"title\": \"校慶專刊 2026\", \"category\": \"校慶\", \"description\": \"校慶活動專刊報表檔案\", \"file_url\": \"/uploads/report_20261008_104515_10c53b.pdf\", \"file_name\": \"qa_report_test.pdf\", \"file_type\": \"pdf\", \"allowed_roles\": [\"all\"], \"uploaded_by\": \"系統超級管理員\", \"uploaded_by_username\": \"admin\", \"uploaded_at\": \"2026-10-08 10:45:15\", \"download_count\": 0}', NULL, '2026-10-08 02:45:25'),
(95, 'report_files', '1', '新增', '系統超級管理員', '管理員', NULL, NULL, '{\"id\": 1, \"title\": \"測試公告2026\", \"category\": \"校慶\", \"description\": \"驗證報表上傳下載功能\", \"file_url\": \"/uploads/report_20261008_104538_02011d.pdf\", \"file_name\": \"qa_report_test.pdf\", \"file_type\": \"pdf\", \"allowed_roles\": [\"all\"], \"uploaded_by\": \"系統超級管理員\", \"uploaded_by_username\": \"admin\", \"uploaded_at\": \"2026-10-08 10:45:38\", \"download_count\": 0}', '2026-10-08 02:45:38'),
(96, 'report_files', '2', '新增', '系統超級管理員', '管理員', NULL, NULL, '{\"id\": 2, \"title\": \"校慶第二波公告\", \"category\": \"校慶\", \"description\": \"測試同分類通知\", \"file_url\": \"/uploads/report_20261008_104603_539031.pdf\", \"file_name\": \"qa_report_test2.pdf\", \"file_type\": \"pdf\", \"allowed_roles\": [\"all\"], \"uploaded_by\": \"系統超級管理員\", \"uploaded_by_username\": \"admin\", \"uploaded_at\": \"2026-10-08 10:46:03\", \"download_count\": 0}', '2026-10-08 02:46:03'),
(97, 'report_files', '3', '新增', '系統超級管理員', '管理員', NULL, NULL, '{\"id\": 3, \"title\": \"教師專屬會議資料\", \"category\": \"教務\", \"description\": \"僅限老師下載\", \"file_url\": \"/uploads/report_20261008_104628_edd2a9.pdf\", \"file_name\": \"qa_report_test3.pdf\", \"file_type\": \"pdf\", \"allowed_roles\": [\"老師\", \"教職員\"], \"uploaded_by\": \"系統超級管理員\", \"uploaded_by_username\": \"admin\", \"uploaded_at\": \"2026-10-08 10:46:28\", \"download_count\": 0}', '2026-10-08 02:46:28'),
(98, 'report_files', '1', '刪除', '系統超級管理員', '管理員', NULL, '{\"id\": 1, \"title\": \"測試公告2026\", \"category\": \"校慶\", \"description\": \"驗證報表上傳下載功能\", \"file_url\": \"/uploads/report_20261008_104538_02011d.pdf\", \"file_name\": \"qa_report_test.pdf\", \"file_type\": \"pdf\", \"allowed_roles\": [\"all\"], \"uploaded_by\": \"系統超級管理員\", \"uploaded_by_username\": \"admin\", \"uploaded_at\": \"2026-10-08 10:45:38\", \"download_count\": 1}', NULL, '2026-10-08 02:46:45'),
(99, 'report_files', '2', '刪除', '系統超級管理員', '管理員', NULL, '{\"id\": 2, \"title\": \"校慶第二波公告\", \"category\": \"校慶\", \"description\": \"測試同分類通知\", \"file_url\": \"/uploads/report_20261008_104603_539031.pdf\", \"file_name\": \"qa_report_test2.pdf\", \"file_type\": \"pdf\", \"allowed_roles\": [\"all\"], \"uploaded_by\": \"系統超級管理員\", \"uploaded_by_username\": \"admin\", \"uploaded_at\": \"2026-10-08 10:46:03\", \"download_count\": 0}', NULL, '2026-10-08 02:46:45'),
(100, 'report_files', '3', '刪除', '系統超級管理員', '管理員', NULL, '{\"id\": 3, \"title\": \"教師專屬會議資料\", \"category\": \"教務\", \"description\": \"僅限老師下載\", \"file_url\": \"/uploads/report_20261008_104628_edd2a9.pdf\", \"file_name\": \"qa_report_test3.pdf\", \"file_type\": \"pdf\", \"allowed_roles\": [\"老師\", \"教職員\"], \"uploaded_by\": \"系統超級管理員\", \"uploaded_by_username\": \"admin\", \"uploaded_at\": \"2026-10-08 10:46:28\", \"download_count\": 1}', NULL, '2026-10-08 02:46:45'),
(101, 'report_files', '1', '新增', '系統超級管理員', '管理員', NULL, NULL, '{\"id\": 1, \"title\": \"最終驗收測試檔案\", \"category\": \"測試\", \"description\": \"確認前後端連動\", \"file_url\": \"/uploads/report_20261008_105517_9b1082.pdf\", \"file_name\": \"qa_final_test.pdf\", \"file_type\": \"pdf\", \"allowed_roles\": [\"all\"], \"uploaded_by\": \"系統超級管理員\", \"uploaded_by_username\": \"admin\", \"uploaded_at\": \"2026-10-08 10:55:17\", \"download_count\": 0}', '2026-10-08 02:55:17'),
(102, 'report_files', '1', '刪除', '系統超級管理員', '管理員', NULL, '{\"id\": 1, \"title\": \"最終驗收測試檔案\", \"category\": \"測試\", \"description\": \"確認前後端連動\", \"file_url\": \"/uploads/report_20261008_105517_9b1082.pdf\", \"file_name\": \"qa_final_test.pdf\", \"file_type\": \"pdf\", \"allowed_roles\": [\"all\"], \"uploaded_by\": \"系統超級管理員\", \"uploaded_by_username\": \"admin\", \"uploaded_at\": \"2026-10-08 10:55:17\", \"download_count\": 0}', NULL, '2026-10-08 02:55:17'),
(103, 'classes', '資管五忠', '新增', '彭賓鈺 老師', '老師', NULL, NULL, '{\"class_name\": \"資管五忠\", \"created_by\": \"彭賓鈺 老師\"}', '2026-10-15 02:44:23'),
(104, 'events', '1', '新增', '周立威 (教務處職員)', '教職員', NULL, NULL, '{\"id\": 1, \"title\": \"現場測試活動\", \"description\": \"smoke test\", \"image_url\": \"\", \"location\": \"測試地點\", \"event_date\": \"2026-10-22\", \"event_time\": \"\", \"registration_deadline\": \"2026-10-21\", \"capacity\": 1, \"cancelled\": false, \"created_by\": \"staff1\", \"created_at\": \"2026-10-21 09:35:57\"}', '2026-10-21 01:35:57'),
(105, 'events', '2', '新增', '周立威 (教務處職員)', '教職員', NULL, NULL, '{\"id\": 2, \"title\": \"現場測試活動\", \"description\": \"smoke test\", \"image_url\": \"\", \"location\": \"測試地點\", \"event_date\": \"2026-10-22\", \"event_time\": \"\", \"registration_deadline\": \"2026-10-21\", \"capacity\": 1, \"cancelled\": false, \"created_by\": \"staff1\", \"created_at\": \"2026-10-21 09:36:26\"}', '2026-10-21 01:36:26'),
(106, 'events', '3', '新增', '周立威 (教務處職員)', '教職員', NULL, NULL, '{\"id\": 3, \"title\": \"現場測試活動\", \"description\": \"smoke test\", \"image_url\": \"\", \"location\": \"測試地點\", \"event_date\": \"2026-10-22\", \"event_time\": \"\", \"registration_deadline\": \"2026-10-21\", \"capacity\": 1, \"cancelled\": false, \"created_by\": \"staff1\", \"created_at\": \"2026-10-21 09:36:51\"}', '2026-10-21 01:36:51'),
(107, 'events', '4', '新增', '周立威 (教務處職員)', '教職員', NULL, NULL, '{\"id\": 4, \"title\": \"報名者管理介面測試活動\", \"description\": \"\", \"image_url\": \"\", \"location\": \"測試地點\", \"event_date\": \"2026-10-23\", \"event_time\": \"\", \"registration_deadline\": \"2026-10-22\", \"capacity\": 1, \"cancelled\": false, \"created_by\": \"staff1\", \"created_at\": \"2026-10-22 10:51:42\"}', '2026-10-22 02:51:42'),
(108, 'event_registrations', '7', '修改', '周立威 (教務處職員)', '教職員', NULL, '{\"id\": 7, \"event_id\": 4, \"student_id\": \"S112001\", \"full_name\": \"王小明\", \"email\": \"liule4854@gmail.com\", \"phone\": \"\", \"note\": \"\", \"age\": 20, \"status\": \"已報名\", \"checkin_code\": \"e914b6ad91dd425b84304823c7b07ac3\", \"registered_by_key\": \"staff:staff1\", \"registered_by_role\": \"教職員\", \"created_at\": \"2026-10-22 10:51:42\", \"cancelled_at\": null, \"checked_in\": false, \"checked_in_at\": null, \"reminded\": false, \"rating\": null, \"feedback_comment\": null, \"feedback_at\": null}', '{\"id\": 7, \"event_id\": 4, \"student_id\": \"S112001\", \"full_name\": \"王小明\", \"email\": \"liule4854@gmail.com\", \"phone\": \"0912345678\", \"note\": \"\", \"age\": 21, \"status\": \"已報名\", \"checkin_code\": \"e914b6ad91dd425b84304823c7b07ac3\", \"registered_by_key\": \"staff:staff1\", \"registered_by_role\": \"教職員\", \"created_at\": \"2026-10-22 10:51:42\", \"cancelled_at\": null, \"checked_in\": false, \"checked_in_at\": null, \"reminded\": false, \"rating\": null, \"feedback_comment\": null, \"feedback_at\": null}', '2026-10-22 02:51:51'),
(109, 'event_registrations', '7', '刪除', '周立威 (教務處職員)', '教職員', NULL, '{\"id\": 7, \"event_id\": 4, \"student_id\": \"S112001\", \"full_name\": \"王小明\", \"email\": \"liule4854@gmail.com\", \"phone\": \"0912345678\", \"note\": \"\", \"age\": 21, \"status\": \"已報名\", \"checkin_code\": \"e914b6ad91dd425b84304823c7b07ac3\", \"registered_by_key\": \"staff:staff1\", \"registered_by_role\": \"教職員\", \"created_at\": \"2026-10-22 10:51:42\", \"cancelled_at\": null, \"checked_in\": true, \"checked_in_at\": \"2026-10-22 10:51:56\", \"reminded\": false, \"rating\": null, \"feedback_comment\": null, \"feedback_at\": null}', NULL, '2026-10-22 02:51:56'),
(110, 'events', '1', '新增', '周立威 (教務處職員)', '教職員', '127.0.0.1', NULL, '{\"title\": \"報名者管理介面測試活動\", \"description\": \"\", \"image_url\": \"\", \"location\": \"測試地點\", \"event_date\": \"2026-10-23\", \"event_time\": \"\", \"registration_deadline\": \"2026-10-22\", \"capacity\": 1, \"cancelled\": 0, \"created_by\": \"staff1\", \"created_at\": \"2026-10-22 11:05:25\", \"id\": 1}', '2026-10-22 03:05:25'),
(111, 'event_registrations', '1', '修改', '周立威 (教務處職員)', '教職員', '127.0.0.1', '{\"id\": 1, \"event_id\": 1, \"student_id\": \"S112001\", \"full_name\": \"王小明\", \"email\": \"liule4854@gmail.com\", \"phone\": \"\", \"age\": 20, \"note\": \"\", \"status\": \"已報名\", \"checkin_code\": \"b5731f11e99146fea962fba4bf5b6ac7\", \"registered_by_key\": \"staff:staff1\", \"registered_by_role\": \"教職員\", \"created_at\": \"2026-10-22 11:05:25\", \"cancelled_at\": null, \"checked_in\": false, \"checked_in_at\": null, \"reminded\": false, \"rating\": null, \"feedback_comment\": null, \"feedback_at\": null}', '{\"id\": 1, \"event_id\": 1, \"student_id\": \"S112001\", \"full_name\": \"王小明\", \"email\": \"liule4854@gmail.com\", \"phone\": \"0912345678\", \"age\": 21, \"note\": \"\", \"status\": \"已報名\", \"checkin_code\": \"b5731f11e99146fea962fba4bf5b6ac7\", \"registered_by_key\": \"staff:staff1\", \"registered_by_role\": \"教職員\", \"created_at\": \"2026-10-22 11:05:25\", \"cancelled_at\": null, \"checked_in\": false, \"checked_in_at\": null, \"reminded\": false, \"rating\": null, \"feedback_comment\": null, \"feedback_at\": null}', '2026-10-22 03:05:34'),
(112, 'event_registrations', '1', '刪除', '周立威 (教務處職員)', '教職員', '127.0.0.1', '{\"id\": 1, \"event_id\": 1, \"student_id\": \"S112001\", \"full_name\": \"王小明\", \"email\": \"liule4854@gmail.com\", \"phone\": \"0912345678\", \"age\": 21, \"note\": \"\", \"status\": \"已報名\", \"checkin_code\": \"b5731f11e99146fea962fba4bf5b6ac7\", \"registered_by_key\": \"staff:staff1\", \"registered_by_role\": \"教職員\", \"created_at\": \"2026-10-22 11:05:25\", \"cancelled_at\": null, \"checked_in\": true, \"checked_in_at\": \"2026-10-22 11:05:39\", \"reminded\": false, \"rating\": null, \"feedback_comment\": null, \"feedback_at\": null}', NULL, '2026-10-22 03:05:39'),
(113, 'room_bookings', '1', '修改', '周立威 (教務處職員)', '教職員', '127.0.0.1', '{\"room_name\": \"資圖 D201 討論室\", \"date\": \"2026-10-29\", \"applicant\": \"王小明\", \"status\": \"審核中\"}', '{\"room_name\": \"資圖 D201 討論室\", \"date\": \"2026-10-29\", \"applicant\": \"王小明\", \"status\": \"已核准\", \"review_note\": \"\"}', '2026-10-22 03:27:55'),
(114, 'lockers', 'A001', '修改', '周立威 (教務處職員)', '教職員', '127.0.0.1', '{\"locker_id\": \"A001\", \"holder\": \"S112001\", \"status\": \"保留中\"}', '{\"locker_id\": \"A001\", \"holder\": \"S112001\", \"status\": \"已租用\"}', '2026-10-22 03:27:56'),
(115, 'report_files', '1', '新增', '周立威 (教務處職員)', '教職員', '127.0.0.1', NULL, '{\"title\": \"live 測試檔\", \"category\": \"live測試\", \"description\": \"desc\", \"file_url\": \"/uploads/report_20261022_112758_fa916c.pdf\", \"file_name\": \"demo.pdf\", \"file_type\": \"pdf\", \"allowed_roles\": [\"all\"], \"uploaded_by\": \"周立威 (教務處職員)\", \"uploaded_by_username\": \"staff1\", \"uploaded_at\": \"2026-10-22 11:27:58\", \"download_count\": 0, \"id\": 1}', '2026-10-22 03:27:58'),
(116, 'dorm_applications', '1', '新增', '王小明', '學生', '127.0.0.1', NULL, '{\"student_id\": \"S112001\", \"semester\": \"115-2(live)\", \"stage\": 0}', '2026-10-28 01:00:36'),
(117, 'dorm_applications', '2', '新增', '王小明', '學生', '127.0.0.1', NULL, '{\"student_id\": \"S112001\", \"semester\": \"115-2(confirm)\", \"stage\": 0}', '2026-10-28 01:27:15'),
(118, 'dorm_applications', '1', '修改', '宿舍管理示範員', '教職員', '127.0.0.1', '{\"name\": \"王小明\", \"student_id\": \"S112001\", \"status\": \"進行中\", \"stage\": \"已送件\", \"bed\": \"\"}', '{\"name\": \"王小明\", \"student_id\": \"S112001\", \"status\": \"進行中\", \"stage\": \"資格審查\", \"bed\": \"\", \"note\": \"\"}', '2026-10-28 01:27:16'),
(119, 'dorm_applications', '2', '修改', '宿舍管理示範員', '教職員', '127.0.0.1', '{\"name\": \"王小明\", \"student_id\": \"S112001\", \"status\": \"進行中\", \"stage\": \"已送件\", \"bed\": \"\"}', '{\"name\": \"王小明\", \"student_id\": \"S112001\", \"status\": \"進行中\", \"stage\": \"資格審查\", \"bed\": \"\", \"note\": \"確認流程\"}', '2026-10-28 01:27:16'),
(120, 'dorm_applications', '2', '修改', '宿舍管理示範員', '教職員', '127.0.0.1', '{\"name\": \"王小明\", \"student_id\": \"S112001\", \"status\": \"進行中\", \"stage\": \"資格審查\", \"bed\": \"\"}', '{\"name\": \"王小明\", \"student_id\": \"S112001\", \"status\": \"進行中\", \"stage\": \"床位排序\", \"bed\": \"S306-1\", \"note\": \"床號S306-1\"}', '2026-10-28 01:27:34'),
(121, 'dorm_applications', '2', '修改', '宿舍管理示範員', '教職員', '127.0.0.1', '{\"name\": \"王小明\", \"student_id\": \"S112001\", \"status\": \"進行中\", \"stage\": \"床位排序\", \"bed\": \"S306-1\"}', '{\"name\": \"王小明\", \"student_id\": \"S112001\", \"status\": \"進行中\", \"stage\": \"床位分配\", \"bed\": \"S306-1\", \"note\": \"\"}', '2026-10-28 01:27:41'),
(122, 'dorm_applications', '1', '修改', '宿舍管理示範員', '教職員', '127.0.0.1', '{\"name\": \"王小明\", \"student_id\": \"S112001\", \"status\": \"進行中\", \"stage\": \"資格審查\", \"bed\": \"\"}', '{\"name\": \"王小明\", \"student_id\": \"S112001\", \"status\": \"進行中\", \"stage\": \"床位排序\", \"bed\": \"\", \"note\": \"\"}', '2026-10-28 01:27:45'),
(123, 'dorm_applications', '2', '修改', '宿舍管理示範員', '教職員', '127.0.0.1', '{\"name\": \"王小明\", \"student_id\": \"S112001\", \"status\": \"進行中\", \"stage\": \"床位分配\", \"bed\": \"S306-1\"}', '{\"name\": \"王小明\", \"student_id\": \"S112001\", \"status\": \"進行中\", \"stage\": \"繳交住宿費\", \"bed\": \"S306-1\", \"note\": \"\"}', '2026-10-28 01:27:59'),
(124, 'dorm_applications', '3', '新增', '李美華', '學生', '127.0.0.1', NULL, '{\"student_id\": \"S112002\", \"semester\": \"115-2(ui-check)\", \"stage\": 0}', '2026-10-28 01:34:01'),
(125, 'dorm_applications', '3', '修改', '宿舍管理示範員', '教職員', '127.0.0.1', '{\"name\": \"李美華\", \"student_id\": \"S112002\", \"status\": \"進行中\", \"stage\": \"已送件\", \"bed\": \"\"}', '{\"name\": \"李美華\", \"student_id\": \"S112002\", \"status\": \"進行中\", \"stage\": \"資格審查\", \"bed\": \"\", \"note\": \"\"}', '2026-10-28 01:34:01'),
(126, 'dorm_applications', '3', '修改', '宿舍管理示範員', '教職員', '127.0.0.1', '{\"name\": \"李美華\", \"student_id\": \"S112002\", \"status\": \"進行中\", \"stage\": \"資格審查\", \"bed\": \"\"}', '{\"name\": \"李美華\", \"student_id\": \"S112002\", \"status\": \"進行中\", \"stage\": \"床位排序\", \"bed\": \"\", \"note\": \"\"}', '2026-10-28 01:34:01'),
(127, 'dorm_applications', '3', '修改', '宿舍管理示範員', '教職員', '127.0.0.1', '{\"name\": \"李美華\", \"student_id\": \"S112002\", \"status\": \"進行中\", \"stage\": \"床位排序\", \"bed\": \"\"}', '{\"name\": \"李美華\", \"student_id\": \"S112002\", \"status\": \"進行中\", \"stage\": \"床位分配\", \"bed\": \"S305-2\", \"note\": \"\"}', '2026-10-28 01:34:01'),
(128, 'dorm_applications', '4', '新增', '王小明', '學生', '127.0.0.1', NULL, '{\"student_id\": \"S112001\", \"semester\": \"115-2(reject-chk)\", \"stage\": 0}', '2026-10-28 01:34:41'),
(129, 'dorm_applications', '4', '修改', '宿舍管理示範員', '教職員', '127.0.0.1', '{\"name\": \"王小明\", \"student_id\": \"S112001\", \"status\": \"進行中\", \"stage\": \"已送件\", \"bed\": \"\"}', '{\"name\": \"王小明\", \"student_id\": \"S112001\", \"status\": \"未通過\", \"stage\": \"已送件\", \"bed\": \"\", \"note\": \"資格不符合申請條件\"}', '2026-10-28 01:34:42'),
(130, 'leave_requests', '2', '修改', '宿舍管理示範員', '教職員', '127.0.0.1', '{\"status\": \"待審核\"}', '{\"status\": \"已核准\", \"review_note\": \"\"}', '2026-10-28 01:44:48'),
(131, 'dorm_applications', '5', '新增', '李美華', '學生', '127.0.0.1', NULL, '{\"student_id\": \"S112002\", \"semester\": \"115-2(bedpick)\", \"stage\": 0}', '2026-10-28 01:53:57'),
(132, 'dorm_applications', '5', '修改', '宿舍管理示範員', '教職員', '127.0.0.1', '{\"name\": \"李美華\", \"student_id\": \"S112002\", \"status\": \"進行中\", \"stage\": \"已送件\", \"bed\": \"\"}', '{\"name\": \"李美華\", \"student_id\": \"S112002\", \"status\": \"進行中\", \"stage\": \"資格審查\", \"bed\": \"\", \"note\": \"\"}', '2026-10-28 01:53:58'),
(133, 'dorm_applications', '5', '修改', '宿舍管理示範員', '教職員', '127.0.0.1', '{\"name\": \"李美華\", \"student_id\": \"S112002\", \"status\": \"進行中\", \"stage\": \"資格審查\", \"bed\": \"\"}', '{\"name\": \"李美華\", \"student_id\": \"S112002\", \"status\": \"進行中\", \"stage\": \"床位排序\", \"bed\": \"\", \"note\": \"\"}', '2026-10-28 01:53:58'),
(134, 'dorm_applications', '5', '修改', '宿舍管理示範員', '教職員', '127.0.0.1', '{\"name\": \"李美華\", \"student_id\": \"S112002\", \"status\": \"進行中\", \"stage\": \"床位排序\", \"bed\": \"\"}', '{\"name\": \"李美華\", \"student_id\": \"S112002\", \"status\": \"進行中\", \"stage\": \"床位分配\", \"bed\": \"S307-1\", \"note\": \"\"}', '2026-10-28 01:53:58'),
(135, 'events', '2', '新增', '周立威 (教務處職員)', '教職員', '127.0.0.1', NULL, '{\"title\": \"前端驗證測試活動-請忽略\", \"description\": \"自動化驗證用，驗證完畢會刪除\", \"image_url\": \"\", \"location\": \"測試地點\", \"event_date\": \"2026-11-07\", \"event_time\": \"10:00\", \"registration_deadline\": \"2026-11-06\", \"capacity\": 5, \"cancelled\": 0, \"created_by\": \"staff1\", \"created_at\": \"2026-10-28 11:01:42\", \"id\": 2}', '2026-10-28 03:01:42'),
(136, 'events', '2', '刪除', '周立威 (教務處職員)', '教職員', '127.0.0.1', '{\"cancelled\": false}', '{\"cancelled\": true}', '2026-10-28 03:01:48'),
(137, 'events', '3', '新增', '周立威 (教務處職員)', '教職員', '127.0.0.1', NULL, '{\"title\": \"QR與回饋驗證測試活動-請忽略\", \"description\": \"\", \"image_url\": \"\", \"location\": \"測試地點\", \"event_date\": \"2026-11-07\", \"event_time\": \"\", \"registration_deadline\": \"2026-11-06\", \"capacity\": 5, \"cancelled\": 0, \"created_by\": \"staff1\", \"created_at\": \"2026-10-28 11:26:14\", \"id\": 3}', '2026-10-28 03:26:14'),
(138, 'events', '3', '刪除', '周立威 (教務處職員)', '教職員', '127.0.0.1', '{\"cancelled\": false}', '{\"cancelled\": true}', '2026-10-28 03:26:17'),
(139, 'events', '4', '新增', '周立威 (教務處職員)', '教職員', '127.0.0.1', NULL, '{\"title\": \"自訂通知驗證測試活動-請忽略\", \"description\": \"\", \"image_url\": \"\", \"location\": \"測試地點\", \"event_date\": \"2026-11-07\", \"event_time\": \"\", \"registration_deadline\": \"2026-11-06\", \"capacity\": 5, \"cancelled\": 0, \"created_by\": \"staff1\", \"created_at\": \"2026-10-28 12:13:27\", \"id\": 4}', '2026-10-28 04:13:27'),
(140, 'event_registrations', '4', '自訂通知', '周立威 (教務處職員)', '教職員', '127.0.0.1', NULL, '{\"subject\": \"活動異動\", \"target\": 5, \"sent\": 0, \"failed\": 1}', '2026-10-28 04:13:30'),
(141, 'event_registrations', '4', '自訂通知', '周立威 (教務處職員)', '教職員', '127.0.0.1', NULL, '{\"subject\": \"活動公告\", \"target\": \"all\", \"sent\": 0, \"failed\": 2}', '2026-10-28 04:13:35'),
(142, 'events', '4', '刪除', '周立威 (教務處職員)', '教職員', '127.0.0.1', '{\"cancelled\": false}', '{\"cancelled\": true}', '2026-10-28 04:13:35'),
(143, 'events', '5', '新增', '周立威 (教務處職員)', '教職員', '127.0.0.1', NULL, '{\"title\": \"自訂通知驗證測試活動-請忽略\", \"description\": \"\", \"image_url\": \"\", \"location\": \"測試地點\", \"event_date\": \"2026-11-07\", \"event_time\": \"\", \"registration_deadline\": \"2026-11-06\", \"capacity\": 5, \"cancelled\": 0, \"created_by\": \"staff1\", \"created_at\": \"2026-10-28 12:14:22\", \"id\": 5}', '2026-10-28 04:14:22'),
(144, 'event_registrations', '5', '自訂通知', '周立威 (教務處職員)', '教職員', '127.0.0.1', NULL, '{\"subject\": \"活動異動\", \"target\": 7, \"sent\": 0, \"failed\": 1}', '2026-10-28 04:14:30'),
(145, 'event_registrations', '5', '自訂通知', '周立威 (教務處職員)', '教職員', '127.0.0.1', NULL, '{\"subject\": \"活動公告\", \"target\": \"all\", \"sent\": 0, \"failed\": 2}', '2026-10-28 04:14:34'),
(146, 'events', '5', '刪除', '周立威 (教務處職員)', '教職員', '127.0.0.1', '{\"cancelled\": false}', '{\"cancelled\": true}', '2026-10-28 04:14:34'),
(147, 'events', '6', '新增', '周立威 (教務處職員)', '教職員', '127.0.0.1', NULL, '{\"title\": \"CRUD驗證測試活動-請忽略\", \"description\": \"測試說明\", \"image_url\": \"\", \"location\": \"測試地點\", \"event_date\": \"2026-11-07\", \"event_time\": \"\", \"registration_deadline\": \"2026-11-06\", \"capacity\": 3, \"cancelled\": 0, \"created_by\": \"staff1\", \"created_at\": \"2026-10-28 20:40:14\", \"id\": 6}', '2026-10-28 12:40:14'),
(148, 'events', '6', '修改', '周立威 (教務處職員)', '教職員', '127.0.0.1', '{\"id\": 6, \"title\": \"CRUD驗證測試活動-請忽略\", \"description\": \"測試說明\", \"image_url\": \"\", \"location\": \"測試地點\", \"event_date\": \"2026-11-07\", \"event_time\": \"\", \"registration_deadline\": \"2026-11-06\", \"capacity\": 3, \"cancelled\": false, \"created_by\": \"staff1\", \"created_at\": \"2026-10-28 20:40:14\"}', '{\"id\": 6, \"title\": \"CRUD驗證測試活動-已改名\", \"description\": \"測試說明\", \"image_url\": \"\", \"location\": \"測試地點\", \"event_date\": \"2026-11-07\", \"event_time\": \"\", \"registration_deadline\": \"2026-11-06\", \"capacity\": 8, \"cancelled\": false, \"created_by\": \"staff1\", \"created_at\": \"2026-10-28 20:40:14\"}', '2026-10-28 12:40:16'),
(149, 'events', '6', '刪除', '周立威 (教務處職員)', '教職員', '127.0.0.1', '{\"cancelled\": false}', '{\"cancelled\": true}', '2026-10-28 12:40:16'),
(150, 'deadlines', '6', '新增', '周立威 (教務處職員)', '教職員', '127.0.0.1', NULL, '{\"deadline_id\": 6, \"title\": \"期限新增UI驗證-請忽略\", \"category\": \"測試單位\", \"semester_week\": 11, \"start_date\": \"2026-10-28\", \"end_date\": \"2026-12-31\", \"applies_to_role\": \"學生\", \"applies_to_dept\": null, \"related_system_url\": \"\", \"description\": \"驗證新增表單\", \"status_badge\": \"進行中\"}', '2026-10-28 13:02:49'),
(151, 'events', '7', '新增', '周立威 (教務處職員)', '教職員', '127.0.0.1', NULL, '{\"title\": \"加分說明驗證測試活動-請忽略\", \"description\": \"\", \"image_url\": \"\", \"benefit\": \"完成並簽到可登記為 CCAC 證照加分項目\", \"location\": \"測試地點\", \"event_date\": \"2026-11-07\", \"event_time\": \"\", \"registration_deadline\": \"2026-11-06\", \"capacity\": 3, \"cancelled\": 0, \"created_by\": \"staff1\", \"created_at\": \"2026-10-28 21:15:33\", \"id\": 7}', '2026-10-28 13:15:33'),
(152, 'events', '7', '刪除', '周立威 (教務處職員)', '教職員', '127.0.0.1', '{\"cancelled\": false}', '{\"cancelled\": true}', '2026-10-28 13:15:35'),
(153, 'events', '8', '新增', '周立威 (教務處職員)', '教職員', '127.0.0.1', NULL, '{\"title\": \"最終驗證測試活動-請忽略\", \"description\": \"\", \"image_url\": \"\", \"benefit\": \"筆試 70 分以上可登記為 CCAC 證照加分項目\", \"eligibility\": \"限資訊管理科學生\", \"location\": \"測試地點\", \"event_date\": \"2026-11-07\", \"event_time\": \"14:00\", \"registration_deadline\": \"2026-11-06\", \"capacity\": 3, \"cancelled\": 0, \"created_by\": \"staff1\", \"created_at\": \"2026-10-28 21:49:36\", \"id\": 8}', '2026-10-28 13:49:36'),
(154, 'events', '8', '修改', '周立威 (教務處職員)', '教職員', '127.0.0.1', '{\"id\": 8, \"title\": \"最終驗證測試活動-請忽略\", \"description\": \"\", \"image_url\": \"\", \"benefit\": \"筆試 70 分以上可登記為 CCAC 證照加分項目\", \"eligibility\": \"限資訊管理科學生\", \"location\": \"測試地點\", \"event_date\": \"2026-11-07\", \"event_time\": \"14:00\", \"registration_deadline\": \"2026-11-06\", \"capacity\": 3, \"cancelled\": false, \"created_by\": \"staff1\", \"created_at\": \"2026-10-28 21:49:36\"}', '{\"id\": 8, \"title\": \"最終驗證測試活動-請忽略\", \"description\": \"\", \"image_url\": \"\", \"benefit\": \"筆試 70 分以上可登記為 CCAC 證照加分項目\", \"eligibility\": \"全校學生皆可報名\", \"location\": \"測試地點\", \"event_date\": \"2026-11-07\", \"event_time\": \"14:00\", \"registration_deadline\": \"2026-11-06\", \"capacity\": 3, \"cancelled\": false, \"created_by\": \"staff1\", \"created_at\": \"2026-10-28 21:49:36\"}', '2026-10-28 13:49:36'),
(155, 'events', '8', '刪除', '周立威 (教務處職員)', '教職員', '127.0.0.1', '{\"cancelled\": false}', '{\"cancelled\": true}', '2026-10-28 13:49:36'),
(156, 'events', '9', '新增', '系統超級管理員', '管理員', '127.0.0.1', NULL, '{\"title\": \"中文打字\", \"description\": \"\", \"image_url\": \"\", \"benefit\": \"30字以上有丙級證照\", \"eligibility\": \"資訊管理科學生\", \"location\": \"C2060\", \"event_date\": \"2026-11-27\", \"event_time\": \"03:00\", \"registration_deadline\": \"2026-11-27\", \"capacity\": 30, \"cancelled\": 0, \"created_by\": \"admin\", \"created_at\": \"2026-10-29 09:36:32\", \"id\": 9}', '2026-10-29 01:36:32'),
(157, 'events', '10', '新增', '彭賓鈺 老師', '老師', '127.0.0.1', NULL, '{\"title\": \"英文打字\", \"description\": \"\", \"image_url\": \"\", \"benefit\": \"30字以上有丙級證照\", \"eligibility\": \"資訊管理科學生\", \"location\": \"A\", \"event_date\": \"2026-11-27\", \"event_time\": \"16:10\", \"registration_deadline\": \"2026-11-27\", \"capacity\": 1, \"cancelled\": 0, \"created_by\": \"teacher1\", \"created_at\": \"2026-10-29 10:16:23\", \"id\": 10}', '2026-10-29 02:16:23');

-- --------------------------------------------------------

--
-- 資料表結構 `certificates`
--

CREATE TABLE `certificates` (
  `cert_id` int(11) NOT NULL,
  `student_id` varchar(20) NOT NULL,
  `cert_name` varchar(100) NOT NULL,
  `issuing_org` varchar(100) NOT NULL DEFAULT '勞動部勞動力發展署技能檢定中心',
  `cert_number` varchar(50) DEFAULT NULL,
  `theory_score` decimal(5,2) DEFAULT NULL,
  `practical_score` decimal(5,2) DEFAULT NULL,
  `cert_status` varchar(50) DEFAULT '及格發證',
  `verify_url` varchar(255) DEFAULT NULL,
  `file_path` varchar(255) DEFAULT NULL,
  `file_name` varchar(255) DEFAULT NULL,
  `file_type` varchar(20) DEFAULT NULL,
  `issue_date` date DEFAULT NULL,
  `kind` enum('證照','競賽','作品') NOT NULL DEFAULT '證照',
  `review_status` enum('待審核','已通過','已退回') NOT NULL DEFAULT '已通過',
  `reviewer` varchar(50) DEFAULT NULL,
  `review_note` varchar(200) DEFAULT NULL,
  `reviewed_at` timestamp NULL DEFAULT NULL,
  `award` varchar(60) DEFAULT NULL,
  `description` varchar(500) DEFAULT NULL,
  `attachments` text DEFAULT NULL,
  `created_at` timestamp NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- 傾印資料表的資料 `certificates`
--

INSERT INTO `certificates` (`cert_id`, `student_id`, `cert_name`, `issuing_org`, `cert_number`, `theory_score`, `practical_score`, `cert_status`, `verify_url`, `file_path`, `file_name`, `file_type`, `issue_date`, `kind`, `review_status`, `reviewer`, `review_note`, `reviewed_at`, `award`, `description`, `attachments`, `created_at`) VALUES
(1, 'S112001', '丙級電腦硬體裝修技術士', '勞動部勞動力發展署', '113-CS-004521', 82.00, 88.00, '及格發證', NULL, NULL, NULL, NULL, '2026-06-20', '證照', '已通過', NULL, NULL, NULL, NULL, NULL, NULL, '2026-09-24 04:10:29'),
(2, 'S112001', '乙級電腦軟體應用技術士', '勞動部勞動力發展署', '114-CS-008912', 86.50, 92.00, '及格發證', NULL, NULL, NULL, NULL, '2026-08-15', '證照', '已通過', NULL, NULL, NULL, NULL, NULL, NULL, '2026-09-24 04:10:29'),
(3, 'S112002', 'TQC+ 網頁設計工程師', '財團法人中華民國電腦技能基金會', 'TQC-WD-22310', 78.00, 85.00, '及格發證', NULL, NULL, NULL, NULL, '2026-07-05', '證照', '已通過', NULL, NULL, NULL, NULL, NULL, NULL, '2026-09-24 04:10:29'),
(4, 'S112004', '丙級電腦硬體裝修技術士', '勞動部勞動力發展署', '113-CS-004588', 90.00, 86.00, '及格發證', NULL, NULL, NULL, NULL, '2026-06-20', '證照', '已通過', NULL, NULL, NULL, NULL, NULL, NULL, '2026-09-24 04:10:29'),
(5, 'S112004', '乙級電腦軟體應用技術士', '勞動部勞動力發展署', '114-CS-009010', 88.00, 90.00, '及格發證', NULL, NULL, NULL, NULL, '2026-08-15', '證照', '已通過', NULL, NULL, NULL, NULL, NULL, NULL, '2026-09-24 04:10:29'),
(6, '115534102', 'TQC 電子試算表（Excel）', '財團法人中華民國電腦技能基金會', '115-343530', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2026-09-15', '證照', '已通過', '示範資料', NULL, '2026-09-14 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(7, '115534102', '校內程式設計競賽', '康寧大學資訊管理科', NULL, NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2026-09-15', '競賽', '已通過', '示範資料', NULL, '2026-09-14 16:00:00', '入圍決賽', NULL, '[]', '2026-10-14 06:27:40'),
(8, '115534103', '丙級電腦軟體應用技術士', '勞動部勞動力發展署技能檢定中心', '115-621826', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2026-09-17', '證照', '已通過', '示範資料', NULL, '2026-09-16 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(9, '115534103', '校內程式設計競賽', '康寧大學資訊管理科', NULL, NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2026-09-19', '競賽', '已通過', '示範資料', NULL, '2026-09-18 16:00:00', '第三名', NULL, '[]', '2026-10-14 06:27:40'),
(10, '115534104', '丙級電腦軟體應用技術士', '勞動部勞動力發展署技能檢定中心', '115-751184', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2026-09-17', '證照', '已通過', '示範資料', NULL, '2026-09-16 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(11, '115534104', '校內程式設計競賽', '康寧大學資訊管理科', NULL, NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2026-09-24', '競賽', '已通過', '示範資料', NULL, '2026-09-23 16:00:00', '佳作', NULL, '[]', '2026-10-14 06:27:40'),
(12, '115534104', '校內英文單字比賽', '康寧大學語言中心', NULL, NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2026-10-05', '競賽', '已通過', '示範資料', NULL, '2026-10-04 16:00:00', '佳作', NULL, '[]', '2026-10-14 06:27:40'),
(13, '115534106', '丙級電腦軟體應用技術士', '勞動部勞動力發展署技能檢定中心', '115-205721', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2026-09-28', '證照', '已通過', '示範資料', NULL, '2026-09-27 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(14, '115534107', 'TQC 文書處理（Word）', '財團法人中華民國電腦技能基金會', '115-173870', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2026-09-19', '證照', '已通過', '示範資料', NULL, '2026-09-18 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(15, '115534107', '校內程式設計競賽', '康寧大學資訊管理科', NULL, NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2026-09-26', '競賽', '已通過', '示範資料', NULL, '2026-09-25 16:00:00', '第三名', NULL, '[]', '2026-10-14 06:27:40'),
(16, '115534109', '丙級電腦軟體應用技術士', '勞動部勞動力發展署技能檢定中心', '115-688834', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2026-09-25', '證照', '已通過', '示範資料', NULL, '2026-09-24 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(17, '115534109', '校內程式設計競賽', '康寧大學資訊管理科', NULL, NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2026-10-04', '競賽', '已通過', '示範資料', NULL, '2026-10-03 16:00:00', '第三名', NULL, '[]', '2026-10-14 06:27:40'),
(18, '114534101', '全民英檢初級', '財團法人語言訓練測驗中心', '114-833453', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2025-10-19', '證照', '已通過', '示範資料', NULL, '2025-10-18 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(19, '114534101', '校內程式設計競賽', '康寧大學資訊管理科', NULL, NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2026-04-12', '競賽', '已通過', '示範資料', NULL, '2026-04-11 16:00:00', '第三名', NULL, '[]', '2026-10-14 06:27:40'),
(20, '114534102', 'TQC 電子試算表（Excel）', '財團法人中華民國電腦技能基金會', '114-738847', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2026-04-06', '證照', '已通過', '示範資料', NULL, '2026-04-05 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(21, '114534103', 'TQC 文書處理（Word）', '財團法人中華民國電腦技能基金會', '114-994088', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2026-03-23', '證照', '已通過', '示範資料', NULL, '2026-03-22 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(22, '114534103', 'TQC 電子試算表（Excel）', '財團法人中華民國電腦技能基金會', '114-786198', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2026-04-11', '證照', '已通過', '示範資料', NULL, '2026-04-10 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(23, '114534103', '全民英檢初級', '財團法人語言訓練測驗中心', '114-144311', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2025-10-28', '證照', '已通過', '示範資料', NULL, '2025-10-27 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(24, '114534104', 'TQC 電子試算表（Excel）', '財團法人中華民國電腦技能基金會', '114-192438', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2025-10-18', '證照', '已通過', '示範資料', NULL, '2025-10-17 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(25, '114534104', '丙級電腦硬體裝修技術士', '勞動部勞動力發展署技能檢定中心', '114-707230', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2025-12-12', '證照', '已通過', '示範資料', NULL, '2025-12-11 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(26, '114534104', '校內英文單字比賽', '康寧大學語言中心', NULL, NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2025-12-08', '競賽', '已通過', '示範資料', NULL, '2025-12-07 16:00:00', '佳作', NULL, '[]', '2026-10-14 06:27:40'),
(27, '114534105', '全國技藝競賽 資訊技術類', '教育部國民及學前教育署', NULL, NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2026-04-04', '競賽', '已通過', '示範資料', NULL, '2026-04-03 16:00:00', '第一名', NULL, '[]', '2026-10-14 06:27:40'),
(28, '114534105', '校內英文單字比賽', '康寧大學語言中心', NULL, NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2026-04-04', '競賽', '已通過', '示範資料', NULL, '2026-04-03 16:00:00', '參賽', NULL, '[]', '2026-10-14 06:27:40'),
(29, '114534106', '丙級網頁設計技術士', '勞動部勞動力發展署技能檢定中心', '114-588835', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2025-11-07', '證照', '已通過', '示範資料', NULL, '2025-11-06 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(30, '114534106', '全國技藝競賽 資訊技術類', '教育部國民及學前教育署', NULL, NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2025-10-30', '競賽', '已通過', '示範資料', NULL, '2025-10-29 16:00:00', '參賽', NULL, '[]', '2026-10-14 06:27:40'),
(31, '114534107', '丙級電腦硬體裝修技術士', '勞動部勞動力發展署技能檢定中心', '114-636004', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2026-05-03', '證照', '已通過', '示範資料', NULL, '2026-05-02 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(32, '114534107', '校內程式設計競賽', '康寧大學資訊管理科', NULL, NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2026-06-09', '競賽', '已通過', '示範資料', NULL, '2026-06-08 16:00:00', '參賽', NULL, '[]', '2026-10-14 06:27:40'),
(33, '114534107', '全國技藝競賽 資訊技術類', '教育部國民及學前教育署', NULL, NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2025-10-10', '競賽', '已通過', '示範資料', NULL, '2025-10-09 16:00:00', '參賽', NULL, '[]', '2026-10-14 06:27:40'),
(34, '114534107', '丙級電腦軟體應用技術士', '勞動部勞動力發展署技能檢定中心', '115-859849', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2026-10-03', '證照', '待審核', NULL, NULL, NULL, NULL, NULL, '[]', '2026-10-14 06:27:40'),
(35, '114534108', 'TQC 文書處理（Word）', '財團法人中華民國電腦技能基金會', '114-384940', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2025-11-18', '證照', '已通過', '示範資料', NULL, '2025-11-17 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(36, '114534109', 'TQC 文書處理（Word）', '財團法人中華民國電腦技能基金會', '114-599166', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2026-04-13', '證照', '已通過', '示範資料', NULL, '2026-04-12 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(37, '114534109', 'TQC 電子試算表（Excel）', '財團法人中華民國電腦技能基金會', '115-775984', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2026-10-03', '證照', '待審核', NULL, NULL, NULL, NULL, NULL, '[]', '2026-10-14 06:27:40'),
(38, '113534101', '丙級電腦硬體裝修技術士', '勞動部勞動力發展署技能檢定中心', '113-553475', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2024-11-22', '證照', '已通過', '示範資料', NULL, '2024-11-21 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(39, '113534101', 'TQC 電子試算表（Excel）', '財團法人中華民國電腦技能基金會', '115-531583', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2026-10-03', '證照', '待審核', NULL, NULL, NULL, NULL, NULL, '[]', '2026-10-14 06:27:40'),
(40, '113534102', 'TQC 文書處理（Word）', '財團法人中華民國電腦技能基金會', '113-289442', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2025-04-27', '證照', '已通過', '示範資料', NULL, '2025-04-26 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(41, '113534102', '丙級網頁設計技術士', '勞動部勞動力發展署技能檢定中心', '114-216483', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2026-02-28', '證照', '已通過', '示範資料', NULL, '2026-02-27 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(42, '113534102', '校內英文單字比賽', '康寧大學語言中心', NULL, NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2026-04-11', '競賽', '已通過', '示範資料', NULL, '2026-04-10 16:00:00', '第二名', NULL, '[]', '2026-10-14 06:27:40'),
(43, '113534102', '校內簡報競賽', '康寧大學學務處', NULL, NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2024-10-08', '競賽', '已通過', '示範資料', NULL, '2024-10-07 16:00:00', '參賽', NULL, '[]', '2026-10-14 06:27:40'),
(44, '113534102', '班級網站製作', '', NULL, NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2026-04-16', '作品', '已通過', '示範資料', NULL, '2026-04-15 16:00:00', NULL, '用 HTML、CSS 做的班級介紹網站', '[]', '2026-10-14 06:27:40'),
(45, '113534103', '丙級網頁設計技術士', '勞動部勞動力發展署技能檢定中心', '114-618490', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2025-09-15', '證照', '已通過', '示範資料', NULL, '2025-09-14 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(46, '113534103', '丙級電腦硬體裝修技術士', '勞動部勞動力發展署技能檢定中心', '113-968530', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2025-02-24', '證照', '已通過', '示範資料', NULL, '2025-02-23 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(47, '113534103', 'TQC 程式語言（Python）', '財團法人中華民國電腦技能基金會', '113-309792', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2025-04-14', '證照', '已通過', '示範資料', NULL, '2025-04-13 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(48, '113534103', '校內程式設計競賽', '康寧大學資訊管理科', NULL, NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2024-09-22', '競賽', '已通過', '示範資料', NULL, '2024-09-21 16:00:00', '第二名', NULL, '[]', '2026-10-14 06:27:40'),
(49, '113534103', 'TQC 電子試算表（Excel）', '財團法人中華民國電腦技能基金會', '115-824193', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2026-10-03', '證照', '待審核', NULL, NULL, NULL, NULL, NULL, '[]', '2026-10-14 06:27:40'),
(50, '113534104', '丙級電腦硬體裝修技術士', '勞動部勞動力發展署技能檢定中心', '114-925960', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2026-02-20', '證照', '已通過', '示範資料', NULL, '2026-02-19 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(51, '113534104', '丙級網頁設計技術士', '勞動部勞動力發展署技能檢定中心', '114-598539', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2025-11-02', '證照', '已通過', '示範資料', NULL, '2025-11-01 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(52, '113534104', 'TQC 程式語言（Python）', '財團法人中華民國電腦技能基金會', '114-190700', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2026-05-30', '證照', '已通過', '示範資料', NULL, '2026-05-29 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(53, '113534104', '校園失物招領 App', '', NULL, NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2024-12-19', '作品', '已通過', '示範資料', NULL, '2024-12-18 16:00:00', NULL, '課堂期末專案，可以拍照登記失物', '[]', '2026-10-14 06:27:40'),
(54, '113534105', '丙級網頁設計技術士', '勞動部勞動力發展署技能檢定中心', '113-631180', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2024-10-02', '證照', '已通過', '示範資料', NULL, '2024-10-01 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(55, '113534106', '丙級電腦軟體應用技術士', '勞動部勞動力發展署技能檢定中心', '113-837591', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2025-03-06', '證照', '已通過', '示範資料', NULL, '2025-03-05 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(56, '113534106', '全國技藝競賽 資訊技術類', '教育部國民及學前教育署', NULL, NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2025-05-13', '競賽', '已通過', '示範資料', NULL, '2025-05-12 16:00:00', '第一名', NULL, '[]', '2026-10-14 06:27:40'),
(57, '113534106', '校內英文單字比賽', '康寧大學語言中心', NULL, NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2025-04-17', '競賽', '已通過', '示範資料', NULL, '2025-04-16 16:00:00', '第二名', NULL, '[]', '2026-10-14 06:27:40'),
(58, '113534107', '丙級電腦硬體裝修技術士', '勞動部勞動力發展署技能檢定中心', '113-261854', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2024-11-23', '證照', '已通過', '示範資料', NULL, '2024-11-22 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(59, '113534107', '丙級網頁設計技術士', '勞動部勞動力發展署技能檢定中心', '114-819516', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2026-05-29', '證照', '已通過', '示範資料', NULL, '2026-05-28 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(60, '113534108', '全民英檢初級', '財團法人語言訓練測驗中心', '114-763638', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2025-12-18', '證照', '已通過', '示範資料', NULL, '2025-12-17 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(61, '113534108', 'TQC 文書處理（Word）', '財團法人中華民國電腦技能基金會', '113-511795', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2024-11-11', '證照', '已通過', '示範資料', NULL, '2024-11-10 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(62, '113534109', '丙級電腦硬體裝修技術士', '勞動部勞動力發展署技能檢定中心', '113-356961', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2024-11-28', '證照', '已通過', '示範資料', NULL, '2024-11-27 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(63, '113534109', 'TQC 程式語言（Python）', '財團法人中華民國電腦技能基金會', '113-678314', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2025-05-20', '證照', '已通過', '示範資料', NULL, '2025-05-19 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(64, '112534101', 'TQC 電子試算表（Excel）', '財團法人中華民國電腦技能基金會', '114-761012', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2025-10-27', '證照', '已通過', '示範資料', NULL, '2025-10-26 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(65, '112534101', 'TQC 程式語言（Python）', '財團法人中華民國電腦技能基金會', '112-674781', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2024-05-03', '證照', '已通過', '示範資料', NULL, '2024-05-02 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(66, '112534102', '全民英檢初級', '財團法人語言訓練測驗中心', '113-449778', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2025-04-25', '證照', '已通過', '示範資料', NULL, '2025-04-24 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(67, '112534102', '多益測驗 600 分', '忠欣股份有限公司', '114-802877', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2026-06-02', '證照', '已通過', '示範資料', NULL, '2026-06-01 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(68, '112534102', 'TQC 程式語言（Python）', '財團法人中華民國電腦技能基金會', '114-704380', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2025-11-18', '證照', '已通過', '示範資料', NULL, '2025-11-17 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(69, '112534103', '丙級電腦硬體裝修技術士', '勞動部勞動力發展署技能檢定中心', '113-527379', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2024-09-17', '證照', '已通過', '示範資料', NULL, '2024-09-16 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(70, '112534103', '全民英檢初級', '財團法人語言訓練測驗中心', '112-744866', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2024-06-04', '證照', '已通過', '示範資料', NULL, '2024-06-03 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(71, '112534103', '丙級網頁設計技術士', '勞動部勞動力發展署技能檢定中心', '112-385365', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2024-05-19', '證照', '已通過', '示範資料', NULL, '2024-05-18 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(72, '112534103', 'TQC 電子試算表（Excel）', '財團法人中華民國電腦技能基金會', '112-179948', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2023-12-20', '證照', '已通過', '示範資料', NULL, '2023-12-19 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(73, '112534103', '全民英檢初級', '財團法人語言訓練測驗中心', '115-678564', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2026-10-03', '證照', '待審核', NULL, NULL, NULL, NULL, NULL, '[]', '2026-10-14 06:27:40'),
(74, '112534104', '丙級電腦軟體應用技術士', '勞動部勞動力發展署技能檢定中心', '114-818873', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2026-05-07', '證照', '已通過', '示範資料', NULL, '2026-05-06 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(75, '112534104', '多益測驗 600 分', '忠欣股份有限公司', '112-584956', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2023-09-27', '證照', '已通過', '示範資料', NULL, '2023-09-26 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(76, '112534104', '乙級電腦軟體應用技術士', '勞動部勞動力發展署技能檢定中心', '114-565945', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2026-05-02', '證照', '已通過', '示範資料', NULL, '2026-05-01 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(77, '112534104', '丙級網頁設計技術士', '勞動部勞動力發展署技能檢定中心', '112-546277', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2023-12-19', '證照', '已通過', '示範資料', NULL, '2023-12-18 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(78, '112534104', '校內簡報競賽', '康寧大學學務處', NULL, NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2024-05-24', '競賽', '已通過', '示範資料', NULL, '2024-05-23 16:00:00', '佳作', NULL, '[]', '2026-10-14 06:27:40'),
(79, '112534104', '班級網站製作', '', NULL, NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2023-10-07', '作品', '已通過', '示範資料', NULL, '2023-10-06 16:00:00', NULL, '用 HTML、CSS 做的班級介紹網站', '[]', '2026-10-14 06:27:40'),
(80, '112534105', '丙級電腦硬體裝修技術士', '勞動部勞動力發展署技能檢定中心', '114-356062', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2026-04-09', '證照', '已通過', '示範資料', NULL, '2026-04-08 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(81, '112534105', '丙級電腦硬體裝修技術士', '勞動部勞動力發展署技能檢定中心', '115-226249', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2026-10-03', '證照', '待審核', NULL, NULL, NULL, NULL, NULL, '[]', '2026-10-14 06:27:40'),
(82, '112534106', 'TQC 程式語言（Python）', '財團法人中華民國電腦技能基金會', '114-374836', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2026-03-18', '證照', '已通過', '示範資料', NULL, '2026-03-17 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(83, '112534106', '多益測驗 600 分', '忠欣股份有限公司', '114-140399', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2026-03-24', '證照', '已通過', '示範資料', NULL, '2026-03-23 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(84, '112534106', '丙級電腦硬體裝修技術士', '勞動部勞動力發展署技能檢定中心', '114-408574', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2026-05-23', '證照', '已通過', '示範資料', NULL, '2026-05-22 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(85, '112534106', '全國大專校院資訊應用服務創新競賽', '教育部', NULL, NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2026-03-31', '競賽', '已通過', '示範資料', NULL, '2026-03-30 16:00:00', '第三名', NULL, '[]', '2026-10-14 06:27:40'),
(86, '112534106', '班級網站製作', '', NULL, NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2023-11-22', '作品', '已通過', '示範資料', NULL, '2023-11-21 16:00:00', NULL, '用 HTML、CSS 做的班級介紹網站', '[]', '2026-10-14 06:27:40'),
(87, '112534107', '全民英檢初級', '財團法人語言訓練測驗中心', '113-145011', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2025-04-05', '證照', '已通過', '示範資料', NULL, '2025-04-04 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(88, '112534107', '丙級電腦軟體應用技術士', '勞動部勞動力發展署技能檢定中心', '113-465900', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2024-10-09', '證照', '已通過', '示範資料', NULL, '2024-10-08 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(89, '112534108', '丙級電腦軟體應用技術士', '勞動部勞動力發展署技能檢定中心', '113-375388', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2025-04-26', '證照', '已通過', '示範資料', NULL, '2025-04-25 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(90, '112534108', '多益測驗 600 分', '忠欣股份有限公司', '112-132435', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2024-05-10', '證照', '已通過', '示範資料', NULL, '2024-05-09 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(91, '112534108', '全民英檢初級', '財團法人語言訓練測驗中心', '113-596096', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2025-04-19', '證照', '已通過', '示範資料', NULL, '2025-04-18 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(92, '112534108', '全國大專校院資訊應用服務創新競賽', '教育部', NULL, NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2025-03-12', '競賽', '已通過', '示範資料', NULL, '2025-03-11 16:00:00', '入圍決賽', NULL, '[]', '2026-10-14 06:27:40'),
(93, '112534109', '丙級電腦硬體裝修技術士', '勞動部勞動力發展署技能檢定中心', '112-458269', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2024-04-13', '證照', '已通過', '示範資料', NULL, '2024-04-12 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(94, '112534109', '丙級電腦軟體應用技術士', '勞動部勞動力發展署技能檢定中心', '112-342082', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2023-12-25', '證照', '已通過', '示範資料', NULL, '2023-12-24 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(95, '111534101', '多益測驗 600 分', '忠欣股份有限公司', '114-759556', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2025-11-23', '證照', '已通過', '示範資料', NULL, '2025-11-22 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(96, '111534101', 'TQC 電子試算表（Excel）', '財團法人中華民國電腦技能基金會', '111-661384', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2023-03-05', '證照', '已通過', '示範資料', NULL, '2023-03-04 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(97, '111534101', '班級網站製作', '', NULL, NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2024-09-24', '作品', '已通過', '示範資料', NULL, '2024-09-23 16:00:00', NULL, '用 HTML、CSS 做的班級介紹網站', '[]', '2026-10-14 06:27:40'),
(98, '111534102', 'TQC 電子試算表（Excel）', '財團法人中華民國電腦技能基金會', '111-141371', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2023-04-14', '證照', '已通過', '示範資料', NULL, '2023-04-13 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(99, '111534102', '丙級電腦軟體應用技術士', '勞動部勞動力發展署技能檢定中心', '111-404188', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2023-03-12', '證照', '已通過', '示範資料', NULL, '2023-03-11 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(100, '111534102', 'TQC 程式語言（Python）', '財團法人中華民國電腦技能基金會', '112-343799', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2023-10-29', '證照', '已通過', '示範資料', NULL, '2023-10-28 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(101, '111534103', 'TQC 文書處理（Word）', '財團法人中華民國電腦技能基金會', '111-997065', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2022-12-08', '證照', '已通過', '示範資料', NULL, '2022-12-07 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(102, '111534103', '乙級電腦軟體應用技術士', '勞動部勞動力發展署技能檢定中心', '112-971982', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2023-10-01', '證照', '已通過', '示範資料', NULL, '2023-09-30 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(103, '111534103', 'TQC 電子試算表（Excel）', '財團法人中華民國電腦技能基金會', '111-166517', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2022-10-30', '證照', '已通過', '示範資料', NULL, '2022-10-29 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(104, '111534103', '丙級電腦硬體裝修技術士', '勞動部勞動力發展署技能檢定中心', '111-768791', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2023-04-27', '證照', '已通過', '示範資料', NULL, '2023-04-26 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(105, '111534103', '全國大專校院資訊應用服務創新競賽', '教育部', NULL, NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2023-12-31', '競賽', '已通過', '示範資料', NULL, '2023-12-30 16:00:00', '第一名', NULL, '[]', '2026-10-14 06:27:40'),
(106, '111534103', '校內英文單字比賽', '康寧大學語言中心', NULL, NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2024-11-26', '競賽', '已通過', '示範資料', NULL, '2024-11-25 16:00:00', '第三名', NULL, '[]', '2026-10-14 06:27:40'),
(107, '111534103', '班級網站製作', '', NULL, NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2024-02-26', '作品', '已通過', '示範資料', NULL, '2024-02-25 16:00:00', NULL, '用 HTML、CSS 做的班級介紹網站', '[]', '2026-10-14 06:27:40'),
(108, '111534104', 'TQC 電子試算表（Excel）', '財團法人中華民國電腦技能基金會', '112-876535', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2024-03-22', '證照', '已通過', '示範資料', NULL, '2024-03-21 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(109, '111534104', '丙級電腦軟體應用技術士', '勞動部勞動力發展署技能檢定中心', '114-535432', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2026-03-18', '證照', '已通過', '示範資料', NULL, '2026-03-17 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(110, '111534104', '丙級網頁設計技術士', '勞動部勞動力發展署技能檢定中心', '111-953098', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2023-03-19', '證照', '已通過', '示範資料', NULL, '2023-03-18 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(111, '111534104', '校內程式設計競賽', '康寧大學資訊管理科', NULL, NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2022-09-30', '競賽', '已通過', '示範資料', NULL, '2022-09-29 16:00:00', '佳作', NULL, '[]', '2026-10-14 06:27:40'),
(112, '111534104', 'TQC 程式語言（Python）', '財團法人中華民國電腦技能基金會', '115-731180', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2026-10-03', '證照', '待審核', NULL, NULL, NULL, NULL, NULL, '[]', '2026-10-14 06:27:40'),
(113, '111534105', '丙級網頁設計技術士', '勞動部勞動力發展署技能檢定中心', '112-697673', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2024-03-07', '證照', '已通過', '示範資料', NULL, '2024-03-06 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(114, '111534105', '多益測驗 600 分', '忠欣股份有限公司', '111-877438', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2023-04-20', '證照', '已通過', '示範資料', NULL, '2023-04-19 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(115, '111534105', 'TQC 文書處理（Word）', '財團法人中華民國電腦技能基金會', '114-784059', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2025-12-04', '證照', '已通過', '示範資料', NULL, '2025-12-03 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(116, '111534105', '乙級電腦軟體應用技術士', '勞動部勞動力發展署技能檢定中心', '113-591621', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2025-04-15', '證照', '已通過', '示範資料', NULL, '2025-04-14 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(117, '111534105', '校內英文單字比賽', '康寧大學語言中心', NULL, NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2023-03-22', '競賽', '已通過', '示範資料', NULL, '2023-03-21 16:00:00', '第一名', NULL, '[]', '2026-10-14 06:27:40'),
(118, '111534105', '全國技藝競賽 資訊技術類', '教育部國民及學前教育署', NULL, NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2025-10-25', '競賽', '已通過', '示範資料', NULL, '2025-10-24 16:00:00', '佳作', NULL, '[]', '2026-10-14 06:27:40'),
(119, '111534106', '乙級電腦軟體應用技術士', '勞動部勞動力發展署技能檢定中心', '111-824161', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2022-11-05', '證照', '已通過', '示範資料', NULL, '2022-11-04 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(120, '111534106', '丙級網頁設計技術士', '勞動部勞動力發展署技能檢定中心', '113-930790', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2025-02-25', '證照', '已通過', '示範資料', NULL, '2025-02-24 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(121, '111534106', 'TQC 文書處理（Word）', '財團法人中華民國電腦技能基金會', '114-970298', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2026-05-15', '證照', '已通過', '示範資料', NULL, '2026-05-14 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(122, '111534106', '全國大專校院資訊應用服務創新競賽', '教育部', NULL, NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2022-11-04', '競賽', '已通過', '示範資料', NULL, '2022-11-03 16:00:00', '第一名', NULL, '[]', '2026-10-14 06:27:40'),
(123, '111534107', 'TQC 程式語言（Python）', '財團法人中華民國電腦技能基金會', '112-822935', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2024-02-27', '證照', '已通過', '示範資料', NULL, '2024-02-26 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(124, '111534107', '丙級網頁設計技術士', '勞動部勞動力發展署技能檢定中心', '114-439387', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2026-04-27', '證照', '已通過', '示範資料', NULL, '2026-04-26 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(125, '111534107', '全國大專校院資訊應用服務創新競賽', '教育部', NULL, NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2026-04-19', '競賽', '已通過', '示範資料', NULL, '2026-04-18 16:00:00', '入圍決賽', NULL, '[]', '2026-10-14 06:27:40'),
(126, '111534107', '校內英文單字比賽', '康寧大學語言中心', NULL, NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2026-05-13', '競賽', '已通過', '示範資料', NULL, '2026-05-12 16:00:00', '第二名', NULL, '[]', '2026-10-14 06:27:40'),
(127, '111534108', '丙級電腦軟體應用技術士', '勞動部勞動力發展署技能檢定中心', '113-404196', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2025-05-22', '證照', '已通過', '示範資料', NULL, '2025-05-21 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(128, '111534108', '丙級電腦硬體裝修技術士', '勞動部勞動力發展署技能檢定中心', '113-809305', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2025-04-02', '證照', '已通過', '示範資料', NULL, '2025-04-01 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(129, '111534108', '丙級網頁設計技術士', '勞動部勞動力發展署技能檢定中心', '112-392119', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2024-06-03', '證照', '已通過', '示範資料', NULL, '2024-06-02 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(130, '111534109', '丙級電腦硬體裝修技術士', '勞動部勞動力發展署技能檢定中心', '112-498879', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2024-03-25', '證照', '已通過', '示範資料', NULL, '2024-03-24 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(131, '111534109', 'TQC 程式語言（Python）', '財團法人中華民國電腦技能基金會', '112-756818', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2024-03-31', '證照', '已通過', '示範資料', NULL, '2024-03-30 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(132, '111534109', '丙級電腦軟體應用技術士', '勞動部勞動力發展署技能檢定中心', '111-604909', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2022-11-21', '證照', '已通過', '示範資料', NULL, '2022-11-20 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(133, '111534109', '全國技藝競賽 資訊技術類', '教育部國民及學前教育署', NULL, NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2025-11-10', '競賽', '已通過', '示範資料', NULL, '2025-11-09 16:00:00', '佳作', NULL, '[]', '2026-10-14 06:27:40'),
(134, '111534110', 'TQC 程式語言（Python）', '財團法人中華民國電腦技能基金會', '112-973573', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2024-05-10', '證照', '已通過', '示範資料', NULL, '2024-05-09 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(135, '111534110', 'TQC 電子試算表（Excel）', '財團法人中華民國電腦技能基金會', '112-281614', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2023-10-02', '證照', '已通過', '示範資料', NULL, '2023-10-01 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(136, '111534111', '丙級電腦軟體應用技術士', '勞動部勞動力發展署技能檢定中心', '114-955311', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2025-09-30', '證照', '已通過', '示範資料', NULL, '2025-09-29 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(137, '111534111', '乙級電腦軟體應用技術士', '勞動部勞動力發展署技能檢定中心', '113-911982', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2025-05-25', '證照', '已通過', '示範資料', NULL, '2025-05-24 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(138, '111534112', 'TQC 程式語言（Python）', '財團法人中華民國電腦技能基金會', '112-878309', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2024-02-28', '證照', '已通過', '示範資料', NULL, '2024-02-27 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(139, '111534112', '多益測驗 600 分', '忠欣股份有限公司', '111-412003', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2022-11-30', '證照', '已通過', '示範資料', NULL, '2022-11-29 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(140, '111534113', '丙級網頁設計技術士', '勞動部勞動力發展署技能檢定中心', '112-300458', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2023-11-06', '證照', '已通過', '示範資料', NULL, '2023-11-05 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(141, '111534113', '多益測驗 600 分', '忠欣股份有限公司', '111-436587', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2023-03-25', '證照', '已通過', '示範資料', NULL, '2023-03-24 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(142, '111534113', 'TQC 文書處理（Word）', '財團法人中華民國電腦技能基金會', '111-270711', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2022-12-06', '證照', '已通過', '示範資料', NULL, '2022-12-05 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(143, '111534113', '校內簡報競賽', '康寧大學學務處', NULL, NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2024-03-11', '競賽', '已通過', '示範資料', NULL, '2024-03-10 16:00:00', '第二名', NULL, '[]', '2026-10-14 06:27:40'),
(144, '111534113', '校園失物招領 App', '', NULL, NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2024-06-08', '作品', '已通過', '示範資料', NULL, '2024-06-07 16:00:00', NULL, '課堂期末專案，可以拍照登記失物', '[]', '2026-10-14 06:27:40'),
(145, '111534114', '全民英檢初級', '財團法人語言訓練測驗中心', '111-405283', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2023-03-30', '證照', '已通過', '示範資料', NULL, '2023-03-29 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(146, '111534114', 'TQC 文書處理（Word）', '財團法人中華民國電腦技能基金會', '112-986199', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2024-04-29', '證照', '已通過', '示範資料', NULL, '2024-04-28 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(147, '111534114', 'TQC 程式語言（Python）', '財團法人中華民國電腦技能基金會', '112-407577', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2023-10-05', '證照', '已通過', '示範資料', NULL, '2023-10-04 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(148, '111534114', '丙級電腦軟體應用技術士', '勞動部勞動力發展署技能檢定中心', '114-658804', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2026-03-20', '證照', '已通過', '示範資料', NULL, '2026-03-19 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(149, '111534114', '校內簡報競賽', '康寧大學學務處', NULL, NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2022-09-18', '競賽', '已通過', '示範資料', NULL, '2022-09-17 16:00:00', '第二名', NULL, '[]', '2026-10-14 06:27:40'),
(150, '111534114', '畢業專題：校園選課小幫手', '', NULL, NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2023-05-04', '作品', '已通過', '示範資料', NULL, '2023-05-03 16:00:00', NULL, '畢業專題，幫同學檢查衝堂與擋修', '[]', '2026-10-14 06:27:40'),
(151, '111534115', 'TQC 文書處理（Word）', '財團法人中華民國電腦技能基金會', '113-548797', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2025-05-12', '證照', '已通過', '示範資料', NULL, '2025-05-11 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(152, '111534115', '丙級電腦硬體裝修技術士', '勞動部勞動力發展署技能檢定中心', '114-101751', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2026-05-14', '證照', '已通過', '示範資料', NULL, '2026-05-13 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(153, '111534115', 'TQC 電子試算表（Excel）', '財團法人中華民國電腦技能基金會', '113-634759', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2025-03-19', '證照', '已通過', '示範資料', NULL, '2025-03-18 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(154, '111534115', 'TQC 程式語言（Python）', '財團法人中華民國電腦技能基金會', '112-191032', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2023-10-26', '證照', '已通過', '示範資料', NULL, '2023-10-25 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(155, '111534115', '校內簡報競賽', '康寧大學學務處', NULL, NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2025-12-03', '競賽', '已通過', '示範資料', NULL, '2025-12-02 16:00:00', '第三名', NULL, '[]', '2026-10-14 06:27:40'),
(156, '111534115', '全國大專校院資訊應用服務創新競賽', '教育部', NULL, NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2024-11-17', '競賽', '已通過', '示範資料', NULL, '2024-11-16 16:00:00', '第一名', NULL, '[]', '2026-10-14 06:27:40'),
(157, '111534116', '丙級電腦軟體應用技術士', '勞動部勞動力發展署技能檢定中心', '113-887809', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2025-06-10', '證照', '已通過', '示範資料', NULL, '2025-06-09 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(158, '111534116', '全民英檢初級', '財團法人語言訓練測驗中心', '114-217962', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2026-03-14', '證照', '已通過', '示範資料', NULL, '2026-03-13 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(159, '111534116', 'TQC 文書處理（Word）', '財團法人中華民國電腦技能基金會', '113-856278', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2025-03-26', '證照', '已通過', '示範資料', NULL, '2025-03-25 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(160, '111534116', '校內英文單字比賽', '康寧大學語言中心', NULL, NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2024-10-24', '競賽', '已通過', '示範資料', NULL, '2024-10-23 16:00:00', '佳作', NULL, '[]', '2026-10-14 06:27:40'),
(161, '111534116', '全國大專校院資訊應用服務創新競賽', '教育部', NULL, NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2026-03-14', '競賽', '已通過', '示範資料', NULL, '2026-03-13 16:00:00', '第二名', NULL, '[]', '2026-10-14 06:27:40'),
(162, '111534118', 'TQC 電子試算表（Excel）', '財團法人中華民國電腦技能基金會', '112-700600', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2024-01-03', '證照', '已通過', '示範資料', NULL, '2024-01-02 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(163, '111534118', 'TQC 程式語言（Python）', '財團法人中華民國電腦技能基金會', '114-687585', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2025-12-09', '證照', '已通過', '示範資料', NULL, '2025-12-08 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(164, '111534119', '丙級電腦硬體裝修技術士', '勞動部勞動力發展署技能檢定中心', '111-321814', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2022-10-23', '證照', '已通過', '示範資料', NULL, '2022-10-22 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(165, '111534119', '多益測驗 600 分', '忠欣股份有限公司', '113-820648', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2024-09-30', '證照', '已通過', '示範資料', NULL, '2024-09-29 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(166, '111534119', 'TQC 文書處理（Word）', '財團法人中華民國電腦技能基金會', '112-633898', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2023-12-20', '證照', '已通過', '示範資料', NULL, '2023-12-19 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(167, '111534119', '校內簡報競賽', '康寧大學學務處', NULL, NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2024-03-15', '競賽', '已通過', '示範資料', NULL, '2024-03-14 16:00:00', '參賽', NULL, '[]', '2026-10-14 06:27:40'),
(168, '111534120', 'TQC 文書處理（Word）', '財團法人中華民國電腦技能基金會', '112-785235', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2023-11-22', '證照', '已通過', '示範資料', NULL, '2023-11-21 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(169, '111534120', 'TQC 程式語言（Python）', '財團法人中華民國電腦技能基金會', '111-202918', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2022-10-26', '證照', '已通過', '示範資料', NULL, '2022-10-25 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(170, '111534120', '班級網站製作', '', NULL, NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2026-01-01', '作品', '已通過', '示範資料', NULL, '2025-12-31 16:00:00', NULL, '用 HTML、CSS 做的班級介紹網站', '[]', '2026-10-14 06:27:40'),
(171, '111534121', '乙級電腦軟體應用技術士', '勞動部勞動力發展署技能檢定中心', '112-138558', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2024-06-06', '證照', '已通過', '示範資料', NULL, '2024-06-05 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(172, '111534121', '丙級網頁設計技術士', '勞動部勞動力發展署技能檢定中心', '112-783102', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2023-09-19', '證照', '已通過', '示範資料', NULL, '2023-09-18 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(173, '111534121', '校內簡報競賽', '康寧大學學務處', NULL, NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2023-03-25', '競賽', '已通過', '示範資料', NULL, '2023-03-24 16:00:00', '第二名', NULL, '[]', '2026-10-14 06:27:40'),
(174, '111534121', '班級網站製作', '', NULL, NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2024-02-20', '作品', '已通過', '示範資料', NULL, '2024-02-19 16:00:00', NULL, '用 HTML、CSS 做的班級介紹網站', '[]', '2026-10-14 06:27:40'),
(175, '111534122', '乙級電腦軟體應用技術士', '勞動部勞動力發展署技能檢定中心', '112-333675', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2023-10-09', '證照', '已通過', '示範資料', NULL, '2023-10-08 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(176, '111534122', '丙級電腦軟體應用技術士', '勞動部勞動力發展署技能檢定中心', '114-296845', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2025-09-17', '證照', '已通過', '示範資料', NULL, '2025-09-16 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(177, '111534122', 'TQC 程式語言（Python）', '財團法人中華民國電腦技能基金會', '113-424813', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2024-09-25', '證照', '已通過', '示範資料', NULL, '2024-09-24 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(178, '111534123', '丙級電腦硬體裝修技術士', '勞動部勞動力發展署技能檢定中心', '113-150375', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2025-05-13', '證照', '已通過', '示範資料', NULL, '2025-05-12 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(179, '111534123', '丙級電腦軟體應用技術士', '勞動部勞動力發展署技能檢定中心', '112-517888', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2024-03-23', '證照', '已通過', '示範資料', NULL, '2024-03-22 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(180, '111534123', '乙級電腦軟體應用技術士', '勞動部勞動力發展署技能檢定中心', '112-278896', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2023-09-21', '證照', '已通過', '示範資料', NULL, '2023-09-20 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(181, '111534123', '畢業專題：校園選課小幫手', '', NULL, NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2026-04-04', '作品', '已通過', '示範資料', NULL, '2026-04-03 16:00:00', NULL, '畢業專題，幫同學檢查衝堂與擋修', '[]', '2026-10-14 06:27:40'),
(182, '111534124', 'TQC 電子試算表（Excel）', '財團法人中華民國電腦技能基金會', '112-930685', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2024-02-29', '證照', '已通過', '示範資料', NULL, '2024-02-28 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(183, '111534124', '全民英檢初級', '財團法人語言訓練測驗中心', '113-262811', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2024-10-24', '證照', '已通過', '示範資料', NULL, '2024-10-23 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(184, '111534124', '班級網站製作', '', NULL, NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2025-03-05', '作品', '已通過', '示範資料', NULL, '2025-03-04 16:00:00', NULL, '用 HTML、CSS 做的班級介紹網站', '[]', '2026-10-14 06:27:40'),
(185, '111534125', '丙級電腦軟體應用技術士', '勞動部勞動力發展署技能檢定中心', '112-663775', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2024-03-21', '證照', '已通過', '示範資料', NULL, '2024-03-20 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(186, '111534125', 'TQC 電子試算表（Excel）', '財團法人中華民國電腦技能基金會', '114-255952', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2026-03-17', '證照', '已通過', '示範資料', NULL, '2026-03-16 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(187, '111534201', '丙級網頁設計技術士', '勞動部勞動力發展署技能檢定中心', '112-768588', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2024-03-24', '證照', '已通過', '示範資料', NULL, '2024-03-23 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(188, '111534201', '多益測驗 600 分', '忠欣股份有限公司', '111-344346', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2023-04-19', '證照', '已通過', '示範資料', NULL, '2023-04-18 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(189, '111534201', '全國專科學校專題實作競賽', '教育部技術及職業教育司', NULL, NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2026-03-09', '競賽', '已通過', '示範資料', NULL, '2026-03-08 16:00:00', '第二名', NULL, '[]', '2026-10-14 06:27:40'),
(190, '111534202', '全民英檢初級', '財團法人語言訓練測驗中心', '114-681231', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2026-05-11', '證照', '已通過', '示範資料', NULL, '2026-05-10 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(191, '111534202', 'TQC 電子試算表（Excel）', '財團法人中華民國電腦技能基金會', '114-844175', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2026-05-21', '證照', '已通過', '示範資料', NULL, '2026-05-20 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(192, '111534202', '全國技藝競賽 資訊技術類', '教育部國民及學前教育署', NULL, NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2023-02-23', '競賽', '已通過', '示範資料', NULL, '2023-02-22 16:00:00', '第二名', NULL, '[]', '2026-10-14 06:27:40'),
(193, '111534203', '丙級電腦軟體應用技術士', '勞動部勞動力發展署技能檢定中心', '113-255834', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2025-03-30', '證照', '已通過', '示範資料', NULL, '2025-03-29 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(194, '111534203', 'TQC 文書處理（Word）', '財團法人中華民國電腦技能基金會', '113-777307', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2024-12-04', '證照', '已通過', '示範資料', NULL, '2024-12-03 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(195, '111534203', '多益測驗 600 分', '忠欣股份有限公司', '112-915139', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2023-12-07', '證照', '已通過', '示範資料', NULL, '2023-12-06 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(196, '111534203', '全民英檢初級', '財團法人語言訓練測驗中心', '113-390130', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2025-04-10', '證照', '已通過', '示範資料', NULL, '2025-04-09 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(197, '111534203', '全國專科學校專題實作競賽', '教育部技術及職業教育司', NULL, NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2023-03-03', '競賽', '已通過', '示範資料', NULL, '2023-03-02 16:00:00', '第二名', NULL, '[]', '2026-10-14 06:27:40'),
(198, '111534203', '丙級電腦軟體應用技術士', '勞動部勞動力發展署技能檢定中心', '115-635160', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2026-10-03', '證照', '待審核', NULL, NULL, NULL, NULL, NULL, '[]', '2026-10-14 06:27:40'),
(199, '111534204', 'TQC 程式語言（Python）', '財團法人中華民國電腦技能基金會', '114-675188', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2026-06-10', '證照', '已通過', '示範資料', NULL, '2026-06-09 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(200, '111534204', '丙級電腦軟體應用技術士', '勞動部勞動力發展署技能檢定中心', '114-425536', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2025-10-15', '證照', '已通過', '示範資料', NULL, '2025-10-14 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(201, '111534204', 'TQC 文書處理（Word）', '財團法人中華民國電腦技能基金會', '112-698322', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2024-04-10', '證照', '已通過', '示範資料', NULL, '2024-04-09 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(202, '111534204', '校內程式設計競賽', '康寧大學資訊管理科', NULL, NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2024-10-15', '競賽', '已通過', '示範資料', NULL, '2024-10-14 16:00:00', '第一名', NULL, '[]', '2026-10-14 06:27:40'),
(203, '111534205', 'TQC 文書處理（Word）', '財團法人中華民國電腦技能基金會', '112-128170', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2024-05-26', '證照', '已通過', '示範資料', NULL, '2024-05-25 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(204, '111534206', '全民英檢初級', '財團法人語言訓練測驗中心', '111-840481', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2022-11-25', '證照', '已通過', '示範資料', NULL, '2022-11-24 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(205, '111534206', '丙級電腦硬體裝修技術士', '勞動部勞動力發展署技能檢定中心', '112-534484', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2024-05-28', '證照', '已通過', '示範資料', NULL, '2024-05-27 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(206, '111534206', '多益測驗 600 分', '忠欣股份有限公司', '114-176320', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2025-09-18', '證照', '已通過', '示範資料', NULL, '2025-09-17 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(207, '111534206', '全國技藝競賽 資訊技術類', '教育部國民及學前教育署', NULL, NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2026-04-09', '競賽', '已通過', '示範資料', NULL, '2026-04-08 16:00:00', '入圍決賽', NULL, '[]', '2026-10-14 06:27:40'),
(208, '111534206', '全民英檢初級', '財團法人語言訓練測驗中心', '115-697057', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2026-10-03', '證照', '待審核', NULL, NULL, NULL, NULL, NULL, '[]', '2026-10-14 06:27:40'),
(209, '111534207', '多益測驗 600 分', '忠欣股份有限公司', '112-511934', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2023-11-01', '證照', '已通過', '示範資料', NULL, '2023-10-31 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(210, '111534207', '丙級電腦軟體應用技術士', '勞動部勞動力發展署技能檢定中心', '114-768795', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2026-05-14', '證照', '已通過', '示範資料', NULL, '2026-05-13 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(211, '111534207', '全民英檢初級', '財團法人語言訓練測驗中心', '113-889910', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2024-11-06', '證照', '已通過', '示範資料', NULL, '2024-11-05 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(212, '111534208', 'TQC 電子試算表（Excel）', '財團法人中華民國電腦技能基金會', '113-623779', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2025-06-01', '證照', '已通過', '示範資料', NULL, '2025-05-31 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(213, '111534208', '乙級電腦軟體應用技術士', '勞動部勞動力發展署技能檢定中心', '112-399827', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2023-11-20', '證照', '已通過', '示範資料', NULL, '2023-11-19 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(214, '111534208', '丙級網頁設計技術士', '勞動部勞動力發展署技能檢定中心', '113-605262', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2024-11-07', '證照', '已通過', '示範資料', NULL, '2024-11-06 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(215, '111534209', '乙級電腦軟體應用技術士', '勞動部勞動力發展署技能檢定中心', '113-338892', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2025-06-06', '證照', '已通過', '示範資料', NULL, '2025-06-05 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(216, '111534209', 'TQC 電子試算表（Excel）', '財團法人中華民國電腦技能基金會', '113-141310', NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2025-01-01', '證照', '已通過', '示範資料', NULL, '2024-12-31 16:00:00', NULL, NULL, '[]', '2026-10-14 06:27:40'),
(217, '111534209', '畢業專題：校園選課小幫手', '', NULL, NULL, NULL, '及格發證', NULL, NULL, 'seed_classes.py', NULL, '2025-05-19', '作品', '已通過', '示範資料', NULL, '2025-05-18 16:00:00', NULL, '畢業專題，幫同學檢查衝堂與擋修', '[]', '2026-10-14 06:27:40');

-- --------------------------------------------------------

--
-- 資料表結構 `checklist_items`
--

CREATE TABLE `checklist_items` (
  `item_id` int(11) NOT NULL,
  `category_id` int(11) DEFAULT NULL,
  `category_name` varchar(50) NOT NULL DEFAULT '課務組',
  `business_name` varchar(100) NOT NULL,
  `steps_json` longtext CHARACTER SET utf8mb4 COLLATE utf8mb4_bin NOT NULL,
  `required_docs` text DEFAULT NULL,
  `office_hours` varchar(100) DEFAULT '週一至週五 08:30 - 17:00',
  `office_location` varchar(100) DEFAULT '康寧樓 2 樓 A201 (教務處)',
  `contact_phone` varchar(50) DEFAULT '02-2632-1181 分機 310',
  `form_download_url` varchar(300) DEFAULT NULL,
  `system_url` varchar(300) DEFAULT NULL,
  `deadline_week_info` varchar(100) DEFAULT NULL,
  `related_kb_id` int(11) DEFAULT NULL,
  `audience` varchar(20) NOT NULL DEFAULT '學生'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- 傾印資料表的資料 `checklist_items`
--

INSERT INTO `checklist_items` (`item_id`, `category_id`, `category_name`, `business_name`, `steps_json`, `required_docs`, `office_hours`, `office_location`, `contact_phone`, `form_download_url`, `system_url`, `deadline_week_info`, `related_kb_id`, `audience`) VALUES
(0, NULL, '通用申辦', '自行上傳之申請表件', '["線上下載或填寫申請表件", "上傳文件並填寫申辦資訊", "送出由承辦單位審核"]', '自行上傳之申請表及附件', '週一至週五 08:30 - 17:00', '各承辦單位辦公室', '02-2632-1181', '#upload', '', '全學期受理', NULL, '學生'),
(1, 1, '課務組', '課程停修申請', '[\"至校務資訊系統登入『停修申請表』\", \"列印紙本停修申請單\", \"親自送請任課教師簽章同意\", \"送請班級導師及科主任簽章\", \"於第12週五前送交教務處課務組核備\"]', '停修申請單紙本、歷年成績單正本', '週一至週五 08:30 - 17:00', '康寧樓 2 樓 A201 (課務組)', '02-2632-1181 分機 310, 312', '/forms/course_withdraw_form', 'http://talk.ukn.edu.tw/class_redi/class.php', '第 10-12 週 (本週受理中)', 1, '學生'),
(2, 2, '生輔組', '學生請假申請 (病假/事假)', '[\"登入學生資訊系統填寫請假單\", \"上傳就醫證明或相關佐證文件圖檔\", \"送出後通知導師進行線上簽核\", \"請假超過3日由生輔組組長複核\", \"系統顯示審核通過即完成登錄\"]', '健保特約就醫證明、就診收據影本', '週一至週五 08:00 - 17:30', '行政大樓 1 樓 學務處生輔組', '02-2632-1181 分機 211', '/forms/leave_application_form', 'https://ec.ukn.edu.tw/AskLeave/login.aspx', '請假日當日起 3 日內', 2, '學生'),
(3, 3, '通識中心', '外語證照免修與學分抵免', '[\"填寫通識外語抵免申請表\", \"備妥多益/英檢/雅思成績單正本及影本各一份\", \"送交通識教育中心辦公室查驗正本\", \"教務處課務組複審學分折抵\", \"次學期初於歷年成績單確認抵免註記\"]', '外語檢定成績單正本、影本、抵免申請書', '週一至週五 09:00 - 16:30', '卓越樓 3 樓 C305 (通識教育中心)', '02-2632-1181 分機 520, 521', '/forms/english_waiver_form', 'http://203.71.63.13/academic/', '開學前至加退選截止 (已截止)', 3, '學生'),
(4, 1, '註冊組', '學士班畢業學分資格預審', '[\"登入畢業審查系統列印學分檢核表\", \"核對科專業必修、選修與通識學分缺口\", \"確認英文畢業門檻與專題通過證明\", \"至科辦公室請科主任初審簽章\", \"送交教務處註冊組進行畢業資格決審\"]', '歷年成績單正本、畢業學分預審表、外語通過證明', '週一至週五 08:30 - 17:00', '康寧樓 2 樓 A202 (註冊組)', '02-2632-1181 分機 321, 322', '/forms/graduation_audit_form', 'http://203.71.63.13/academic/', '大四第 8-16 週 (進行中)', 4, '學生'),
(5, 3, '研發處', '專業證照與競賽獲獎獎勵金申請', '[\"登入研發處證照獎勵申請平台\", \"填寫證照/競賽名稱、證書字號與發證單位\", \"上傳證書正反面與郵局存摺封面圖檔\", \"列印紙本印領清冊並親筆簽名\", \"送交研發處實習就業組審核並撥款\"]', '證照證書影本、郵局存摺封面影本、印領清冊', '週一至週五 09:00 - 17:00', '圖資大樓 2 樓 研發處實習就業組', '02-2632-1181 分機 612', '/forms/certificate_reward_form', 'https://oes3.ukn.edu.tw/~license/', '每學期第 1-5 週', 5, '學生');

-- --------------------------------------------------------

--
-- 資料表結構 `checklist_progress`
--

CREATE TABLE `checklist_progress` (
  `student_id` varchar(20) NOT NULL,
  `item_id` int(11) NOT NULL,
  `step_index` int(11) NOT NULL,
  `done` tinyint(1) NOT NULL DEFAULT 0
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- 傾印資料表的資料 `checklist_progress`
--

INSERT INTO `checklist_progress` (`student_id`, `item_id`, `step_index`, `done`) VALUES
('S112001', 1, 0, 1),
('S112001', 1, 1, 1),
('S112001', 3, 0, 1),
('S112005', 1, 0, 1);

-- --------------------------------------------------------

--
-- 資料表結構 `class_groups`
--

CREATE TABLE `class_groups` (
  `class_name` varchar(50) NOT NULL COMMENT '班級 / 群組名稱 (PK)',
  `password_hash` varchar(255) NOT NULL COMMENT '加入密碼雜湊',
  `created_by` varchar(50) NOT NULL COMMENT '建立者姓名',
  `created_by_username` varchar(50) DEFAULT NULL COMMENT '建立者帳號 (系統自動建立時為 NULL)',
  `created_at` timestamp NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='科上通知：班級 / 群組';

--
-- 傾印資料表的資料 `class_groups`
--

INSERT INTO `class_groups` (`class_name`, `password_hash`, `created_by`, `created_by_username`, `created_at`) VALUES
('護理四忠', '123456', '系統', NULL, '2026-10-12 01:56:18'),
('資管一忠', '123456', '系統', NULL, '2026-10-12 02:23:50'),
('資管二忠', '123456', '系統', NULL, '2026-10-12 02:23:50'),
('資管三忠', '123456', '系統', NULL, '2026-10-12 02:23:50'),
('資管四孝', '123456', '系統', NULL, '2026-10-22 03:27:57'),
('資管四忠', '123456', '系統', NULL, '2026-10-12 01:56:18'),
('資管五孝', '123456', '系統', NULL, '2026-10-12 01:56:18'),
('資管五忠', '123456', '彭賓鈺 老師', 'teacher1', '2026-10-22 03:27:57');

-- --------------------------------------------------------

--
-- 資料表結構 `class_group_members`
--

CREATE TABLE `class_group_members` (
  `class_name` varchar(50) NOT NULL,
  `student_id` varchar(20) NOT NULL,
  `joined_at` timestamp NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='科上通知：班級成員';

--
-- 傾印資料表的資料 `class_group_members`
--

INSERT INTO `class_group_members` (`class_name`, `student_id`, `joined_at`) VALUES
('護理四忠', 'S112003', '2026-10-12 01:56:18'),
('資管五孝', 'S112004', '2026-10-12 01:56:18'),
('資管五忠', '111534117', '2026-10-12 01:56:18'),
('資管四忠', 'S112001', '2026-10-12 01:56:18'),
('資管四忠', 'S112002', '2026-10-12 01:56:18'),
('資管四忠', 'S112005', '2026-10-12 01:56:18'),
('資管四孝', 'S112004', '2026-10-22 03:27:57');

-- --------------------------------------------------------

--
-- 資料表結構 `class_notices`
--

CREATE TABLE `class_notices` (
  `id` int(11) NOT NULL,
  `class_name` varchar(50) DEFAULT NULL COMMENT '班級通知的班級；課程 / 科系 / 年級 / 全校廣播為 NULL',
  `target_type` enum('班級','課程','科系','年級','全校') NOT NULL DEFAULT '班級' COMMENT '通知對象類型',
  `target_label` varchar(100) DEFAULT NULL COMMENT '對象說明，例：資料庫系統概論（資管五忠）、資訊管理科（五專）、全校',
  `whole_class` tinyint(1) NOT NULL DEFAULT 1 COMMENT '1 = 整班；0 = 只發給個別學生',
  `title` varchar(80) NOT NULL,
  `content` text NOT NULL,
  `priority` enum('一般','重要','緊急') NOT NULL DEFAULT '一般',
  `sender` varchar(50) NOT NULL COMMENT '發送者姓名',
  `sender_username` varchar(50) DEFAULT NULL COMMENT '發送者帳號',
  `due_date` date DEFAULT NULL,
  `created_at` timestamp NOT NULL DEFAULT current_timestamp(),
  `reply_required` tinyint(1) NOT NULL DEFAULT 0
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='科上通知：通知內容';

--
-- 傾印資料表的資料 `class_notices`
--

INSERT INTO `class_notices` (`id`, `class_name`, `target_type`, `target_label`, `whole_class`, `title`, `content`, `priority`, `sender`, `sender_username`, `due_date`, `created_at`, `reply_required`) VALUES
(1, '資管四忠', '班級', NULL, 1, '期中考公告', '下週三考期中考', '一般', '彭賓鈺 老師', 'teacher1', NULL, '2026-10-14 07:59:26', 0),
(2, '護理四忠', '班級', NULL, 1, '全校公告', '教職員可以通知任何班級', '一般', '周立威 (教務處職員)', 'staff1', NULL, '2026-10-14 07:59:27', 0),
(3, '資管四忠', '班級', NULL, 1, '期中考公告', '下週三考期中考', '一般', '彭賓鈺 老師', 'teacher1', NULL, '2026-10-14 08:00:43', 0),
(4, '護理四忠', '班級', NULL, 1, '全校公告', '教職員可以通知任何班級', '一般', '周立威 (教務處職員)', 'staff1', NULL, '2026-10-14 08:00:44', 0),
(5, '資管四忠', '班級', NULL, 1, '期中考公告', '下週三考期中考', '一般', '彭賓鈺 老師', 'teacher1', NULL, '2026-10-14 08:01:24', 0),
(6, '護理四忠', '班級', NULL, 1, '全校公告', '教職員可以通知任何班級', '一般', '周立威 (教務處職員)', 'staff1', NULL, '2026-10-14 08:01:25', 0),
(7, '資管四忠', '班級', NULL, 1, '期中考公告', '下週三考期中考', '一般', '彭賓鈺 老師', 'teacher1', NULL, '2026-10-14 08:38:35', 0),
(8, '護理四忠', '班級', NULL, 1, '全校公告', '教職員可以通知任何班級', '一般', '周立威 (教務處職員)', 'staff1', NULL, '2026-10-14 08:38:36', 0),
(9, '資管四忠', '班級', NULL, 1, '期中考公告', '下週三考期中考', '一般', '彭賓鈺 老師', 'teacher1', NULL, '2026-10-14 08:40:21', 0),
(10, '護理四忠', '班級', NULL, 1, '全校公告', '教職員可以通知任何班級', '一般', '周立威 (教務處職員)', 'staff1', NULL, '2026-10-14 08:40:22', 0),
(11, '資管四忠', '班級', NULL, 1, '期中考公告', '下週三考期中考', '一般', '彭賓鈺 老師', 'teacher1', NULL, '2026-10-14 08:43:35', 0),
(12, '護理四忠', '班級', NULL, 1, '全校公告', '教職員可以通知任何班級', '一般', '周立威 (教務處職員)', 'staff1', NULL, '2026-10-14 08:43:36', 0),
(13, '資管四忠', '班級', NULL, 1, '期中考公告', '下週三考期中考', '一般', '彭賓鈺 老師', 'teacher1', NULL, '2026-10-14 08:44:22', 0),
(14, '護理四忠', '班級', NULL, 1, '全校公告', '教職員可以通知任何班級', '一般', '周立威 (教務處職員)', 'staff1', NULL, '2026-10-14 08:44:23', 0),
(15, '資管四忠', '班級', NULL, 1, '期中考公告', '下週三考期中考', '一般', '彭賓鈺 老師', 'teacher1', NULL, '2026-10-14 09:51:36', 0),
(16, '護理四忠', '班級', NULL, 1, '全校公告', '教職員可以通知任何班級', '一般', '周立威 (教務處職員)', 'staff1', NULL, '2026-10-14 09:51:37', 0),
(17, '資管四忠', '班級', NULL, 1, '期中考公告', '下週三考期中考', '一般', '彭賓鈺 老師', 'teacher1', NULL, '2026-10-14 09:53:46', 0),
(18, '護理四忠', '班級', NULL, 1, '全校公告', '教職員可以通知任何班級', '一般', '周立威 (教務處職員)', 'staff1', NULL, '2026-10-14 09:53:47', 0),
(19, '資管四忠', '班級', NULL, 1, '期中考公告', '下週三考期中考', '一般', '彭賓鈺 老師', 'teacher1', NULL, '2026-10-14 09:55:53', 0),
(20, '護理四忠', '班級', NULL, 1, '全校公告', '教職員可以通知任何班級', '一般', '周立威 (教務處職員)', 'staff1', NULL, '2026-10-14 09:55:53', 0),
(21, '資管四忠', '班級', NULL, 1, '期中考公告', '下週三考期中考', '一般', '彭賓鈺 老師', 'teacher1', NULL, '2026-10-14 09:57:21', 0),
(22, '護理四忠', '班級', NULL, 1, '全校公告', '教職員可以通知任何班級', '一般', '周立威 (教務處職員)', 'staff1', NULL, '2026-10-14 09:57:22', 0),
(23, '資管四忠', '班級', NULL, 1, '期中考', '下週考試', '一般', '彭賓鈺 老師', 'teacher1', NULL, '2026-10-14 09:57:22', 0),
(24, '資管四忠', '班級', NULL, 1, '期中考公告', '下週三考期中考', '一般', '彭賓鈺 老師', 'teacher1', NULL, '2026-10-14 15:46:06', 0),
(25, '護理四忠', '班級', NULL, 1, '全校公告', '教職員可以通知任何班級', '一般', '周立威 (教務處職員)', 'staff1', NULL, '2026-10-14 15:46:08', 0),
(26, '資管四忠', '班級', NULL, 1, '期中考', '下週考試', '一般', '彭賓鈺 老師', 'teacher1', NULL, '2026-10-14 15:46:08', 0),
(27, '資管四忠', '班級', NULL, 1, '期中考公告', '下週三考期中考', '一般', '彭賓鈺 老師', 'teacher1', NULL, '2026-10-14 15:47:39', 0),
(28, '護理四忠', '班級', NULL, 1, '全校公告', '教職員可以通知任何班級', '一般', '周立威 (教務處職員)', 'staff1', NULL, '2026-10-14 15:47:40', 0),
(29, '資管四忠', '班級', NULL, 1, '期中考', '下週考試', '一般', '彭賓鈺 老師', 'teacher1', NULL, '2026-10-14 15:47:40', 0),
(30, '資管四忠', '班級', NULL, 1, '期中考公告', '下週三考期中考', '一般', '彭賓鈺 老師', 'teacher1', NULL, '2026-10-14 15:50:20', 0),
(31, '護理四忠', '班級', NULL, 1, '全校公告', '教職員可以通知任何班級', '一般', '周立威 (教務處職員)', 'staff1', NULL, '2026-10-14 15:50:20', 0),
(32, '資管四忠', '班級', NULL, 1, '期中考', '下週考試', '一般', '彭賓鈺 老師', 'teacher1', NULL, '2026-10-14 15:50:21', 0);

-- --------------------------------------------------------

--
-- 資料表結構 `class_notice_recipients`
--

CREATE TABLE `class_notice_recipients` (
  `notice_id` int(11) NOT NULL,
  `student_id` varchar(20) NOT NULL,
  `read_at` timestamp NULL DEFAULT NULL COMMENT 'NULL = 尚未讀',
  `reply` varchar(20) DEFAULT NULL,
  `reply_at` datetime DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='科上通知：收件人與已讀時間';

--
-- 傾印資料表的資料 `class_notice_recipients`
--

INSERT INTO `class_notice_recipients` (`notice_id`, `student_id`, `read_at`, `reply`, `reply_at`) VALUES
(1, 'S112001', NULL, NULL, NULL),
(1, 'S112002', NULL, NULL, NULL),
(1, 'S112005', NULL, NULL, NULL),
(2, 'S112003', NULL, NULL, NULL),
(3, 'S112001', NULL, NULL, NULL),
(3, 'S112002', NULL, NULL, NULL),
(3, 'S112005', NULL, NULL, NULL),
(4, 'S112003', NULL, NULL, NULL),
(5, 'S112001', NULL, NULL, NULL),
(5, 'S112002', NULL, NULL, NULL),
(5, 'S112005', NULL, NULL, NULL),
(6, 'S112003', NULL, NULL, NULL),
(7, 'S112001', NULL, NULL, NULL),
(7, 'S112002', NULL, NULL, NULL),
(7, 'S112005', NULL, NULL, NULL),
(8, 'S112003', NULL, NULL, NULL),
(9, 'S112001', NULL, NULL, NULL),
(9, 'S112002', NULL, NULL, NULL),
(9, 'S112005', NULL, NULL, NULL),
(10, 'S112003', NULL, NULL, NULL),
(11, 'S112001', NULL, NULL, NULL),
(11, 'S112002', NULL, NULL, NULL),
(11, 'S112005', NULL, NULL, NULL),
(12, 'S112003', NULL, NULL, NULL),
(13, 'S112001', NULL, NULL, NULL),
(13, 'S112002', NULL, NULL, NULL),
(13, 'S112005', NULL, NULL, NULL),
(14, 'S112003', NULL, NULL, NULL),
(15, 'S112001', NULL, NULL, NULL),
(15, 'S112002', NULL, NULL, NULL),
(15, 'S112005', NULL, NULL, NULL),
(16, 'S112003', NULL, NULL, NULL),
(17, 'S112001', NULL, NULL, NULL),
(17, 'S112002', NULL, NULL, NULL),
(17, 'S112005', NULL, NULL, NULL),
(18, 'S112003', NULL, NULL, NULL),
(19, 'S112001', NULL, NULL, NULL),
(19, 'S112002', NULL, NULL, NULL),
(19, 'S112005', NULL, NULL, NULL),
(20, 'S112003', NULL, NULL, NULL),
(21, 'S112001', NULL, NULL, NULL),
(21, 'S112002', NULL, NULL, NULL),
(21, 'S112005', NULL, NULL, NULL),
(22, 'S112003', NULL, NULL, NULL),
(23, 'S112001', NULL, NULL, NULL),
(23, 'S112002', NULL, NULL, NULL),
(23, 'S112005', NULL, NULL, NULL),
(24, 'S112001', NULL, NULL, NULL),
(24, 'S112002', NULL, NULL, NULL),
(24, 'S112005', NULL, NULL, NULL),
(25, 'S112003', NULL, NULL, NULL),
(26, 'S112001', NULL, NULL, NULL),
(26, 'S112002', NULL, NULL, NULL),
(26, 'S112005', NULL, NULL, NULL),
(27, 'S112001', NULL, NULL, NULL),
(27, 'S112002', NULL, NULL, NULL),
(27, 'S112005', NULL, NULL, NULL),
(28, 'S112003', NULL, NULL, NULL),
(29, 'S112001', NULL, NULL, NULL),
(29, 'S112002', NULL, NULL, NULL),
(29, 'S112005', NULL, NULL, NULL),
(30, 'S112001', NULL, NULL, NULL),
(30, 'S112002', NULL, NULL, NULL),
(30, 'S112005', NULL, NULL, NULL),
(31, 'S112003', NULL, NULL, NULL),
(32, 'S112001', NULL, NULL, NULL),
(32, 'S112002', NULL, NULL, NULL),
(32, 'S112005', NULL, NULL, NULL);

-- --------------------------------------------------------

--
-- 資料表結構 `class_schedule`
--

CREATE TABLE `class_schedule` (
  `id` int(11) NOT NULL,
  `class_name` varchar(50) DEFAULT NULL,
  `student_id` varchar(20) DEFAULT NULL,
  `weekday` tinyint(4) NOT NULL COMMENT '1=週一 … 7=週日',
  `period_start` tinyint(4) NOT NULL,
  `period_end` tinyint(4) NOT NULL,
  `course_name` varchar(100) NOT NULL,
  `classroom` varchar(50) DEFAULT NULL,
  `teacher` varchar(50) DEFAULT NULL,
  `activity_type` varchar(20) NOT NULL DEFAULT 'class',
  `allow_retake_overlap` tinyint(1) NOT NULL DEFAULT 0
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- 傾印資料表的資料 `class_schedule`
--

INSERT INTO `class_schedule` (`id`, `class_name`, `student_id`, `weekday`, `period_start`, `period_end`, `course_name`, `classroom`, `teacher`) VALUES
(1, '資管五忠', NULL, 1, 3, 4, '環境永續與社會責任', 'G203', '傅木龍'),
(2, '資管五忠', NULL, 2, 1, 2, '基礎英文(二)', 'L201', '李智偉'),
(3, '資管五忠', NULL, 2, 3, 5, '資料結構', 'A301', '謝樹明'),
(4, '資管五忠', NULL, 3, 3, 5, '資料庫系統概論', 'A402', '彭賓鈺'),
(5, '資管五忠', NULL, 4, 2, 4, '物件導向程式設計', 'A305 電腦教室', '嚴竹華'),
(6, '資管五忠', NULL, 5, 3, 4, '跨領域思維與創新科技', 'G101', '陳乃禎'),
(7, '資管五忠', NULL, 5, 6, 7, '班會 / 導師時間', 'A301', '彭賓鈺'),
(8, NULL, 'S112001', 1, 6, 7, '程式設計(一)', 'A303', '朱錦文'),
(9, NULL, 'S112001', 3, 6, 6, '程式設計(一)', 'A303', '朱錦文'),
(10, '資管五孝', NULL, 1, 1, 3, '資料結構', 'A301', '謝樹明'),
(11, '資管五孝', NULL, 2, 3, 4, '基礎英文(二)', 'L203', '李智偉'),
(12, '資管五孝', NULL, 3, 2, 4, '物件導向程式設計', 'A305 電腦教室', '嚴竹華'),
(13, '資管五孝', NULL, 4, 3, 5, '資料庫系統概論', 'A402', '彭賓鈺'),
(14, '資管五孝', NULL, 5, 6, 7, '班會 / 導師時間', 'A302', '謝樹明'),
(15, '護理四忠', NULL, 1, 1, 3, '內外科護理學', 'N201', '嚴惠宇'),
(16, '護理四忠', NULL, 2, 1, 2, '藥理學', 'N203', '王凱立'),
(17, '護理四忠', NULL, 3, 3, 4, '基礎英文(二)', 'L202', '李智偉'),
(18, '護理四忠', NULL, 4, 1, 4, '基本護理學實驗', 'N105 技術教室', '呂莉婷'),
(19, '護理四忠', NULL, 5, 3, 4, '護理倫理', 'N201', '葉美玉'),
(80, '資管五忠', NULL, 1, 1, 2, '自習/班週會', 'C4060', '彭賓鈺'),
(81, '資管五忠', NULL, 1, 3, 8, '自習/班週會', 'C4110', '彭賓鈺'),
(82, '資管五忠', NULL, 2, 3, 4, '統計學', 'C4070', '彭賓鈺'),
(83, '資管五忠', NULL, 2, 6, 8, 'AI應用精準管理', 'C3060', '謝樹明'),
(84, '資管五忠', NULL, 3, 1, 2, '進階分類通識外語類(英文)', 'A201', '蔡維岳'),
(85, '資管五忠', NULL, 3, 5, 6, '校部週會', 'C4110', '彭賓鈺'),
(86, '資管五忠', NULL, 3, 7, 8, '社團活動', 'C4110', '彭賓鈺'),
(87, '資管五忠', NULL, 4, 5, 6, '資訊安全與智慧財產保護', 'C4110', '張丕白'),
(88, '資管五忠', NULL, 4, 8, 8, '統計學', 'C4070', '彭賓鈺'),
(89, '資管五忠', NULL, 5, 2, 4, '投資管理', 'C4110', '益西曲珍'),
(90, '資管五忠', NULL, 5, 5, 7, '商務智慧數據分析', 'C3050', '彭賓鈺'),
(91, '資管五忠', NULL, 6, 1, 1, '實務專題', 'C2060', '周建羽');

-- --------------------------------------------------------

--
-- 資料表結構 `conduct_evaluations`
--

CREATE TABLE `conduct_evaluations` (
  `student_id` varchar(20) NOT NULL,
  `semester` varchar(10) NOT NULL,
  `advisor_adjust` decimal(3,1) NOT NULL DEFAULT 0.0 COMMENT '導師加減分 (-5 ~ +5)',
  `comment` varchar(255) DEFAULT NULL COMMENT '導師評語',
  `evaluated_by` varchar(100) DEFAULT NULL,
  `updated_at` timestamp NOT NULL DEFAULT current_timestamp() ON UPDATE current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- --------------------------------------------------------

--
-- 資料表結構 `conduct_records`
--

CREATE TABLE `conduct_records` (
  `id` int(11) NOT NULL,
  `student_id` varchar(20) NOT NULL,
  `semester` varchar(10) NOT NULL COMMENT '學年-學期，依 record_date 計算',
  `record_date` date NOT NULL,
  `type` enum('大功','小功','嘉獎','警告','小過','大過') NOT NULL,
  `count` tinyint(4) NOT NULL DEFAULT 1,
  `reason` varchar(200) NOT NULL,
  `recorded_by` varchar(100) DEFAULT NULL,
  `created_at` timestamp NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- --------------------------------------------------------

--
-- 資料表結構 `conduct_settings`
--

CREATE TABLE `conduct_settings` (
  `id` tinyint(4) NOT NULL DEFAULT 1,
  `settings_json` text NOT NULL COMMENT '基本分、獎懲配分、缺曠扣分、導師評分範圍、及格分數、等第門檻',
  `updated_by` varchar(100) DEFAULT NULL,
  `updated_at` timestamp NOT NULL DEFAULT current_timestamp() ON UPDATE current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- --------------------------------------------------------

--
-- 資料表結構 `counseling_records`
--

CREATE TABLE `counseling_records` (
  `id` int(11) NOT NULL,
  `student_id` varchar(20) NOT NULL,
  `class_name` varchar(50) DEFAULT NULL COMMENT '記錄當時學生的班級',
  `talk_date` date NOT NULL COMMENT '晤談日期',
  `method` enum('面談','電話','線上','家長聯繫') NOT NULL DEFAULT '面談',
  `topic` enum('學業','出缺勤','生活','生涯','家庭','身心','其他') NOT NULL DEFAULT '其他',
  `content` text NOT NULL COMMENT '晤談內容 (個人隱私，學生與家長看不到)',
  `follow_up` tinyint(1) NOT NULL DEFAULT 0 COMMENT '1 = 需要追蹤',
  `follow_up_note` varchar(200) DEFAULT NULL COMMENT '要追蹤什麼',
  `follow_up_done` tinyint(1) NOT NULL DEFAULT 0 COMMENT '1 = 已追蹤完成',
  `counselor_username` varchar(50) NOT NULL COMMENT '記錄人帳號',
  `counselor_name` varchar(50) NOT NULL COMMENT '記錄人姓名',
  `created_at` timestamp NOT NULL DEFAULT current_timestamp(),
  `updated_at` timestamp NOT NULL DEFAULT current_timestamp() ON UPDATE current_timestamp(),
  `follow_up_date` date DEFAULT NULL,
  `tracking_status` varchar(20) NOT NULL DEFAULT '待聯繫',
  `tracking_result` text DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='導生關懷紀錄 (T14)';

--
-- 傾印資料表的資料 `counseling_records`
--

INSERT INTO `counseling_records` (`id`, `student_id`, `class_name`, `talk_date`, `method`, `topic`, `content`, `follow_up`, `follow_up_note`, `follow_up_done`, `counselor_username`, `counselor_name`, `created_at`, `updated_at`, `follow_up_date`, `tracking_status`, `tracking_result`) VALUES
(1, 'S112001', '資管五忠', '2026-10-20', '面談', '學業', '【示範流程】待聯繫：學習計畫確認。此為虛構操作情境，不代表學生真實狀況。', 1, '確認學生是否需要課程學習資源。', 0, 'teacher1', '彭賓鈺 老師', '2026-10-20 01:46:16', '2026-10-20 01:46:16', '2026-10-19', '待聯繫', ''),
(2, 'S112002', '資管五忠', '2026-10-20', '面談', '學業', '【示範流程】今日到期：專題進度確認。此為虛構操作情境，不代表學生真實狀況。', 1, '確認專題進度與下一次討論時間。', 1, 'teacher1', '彭賓鈺 老師', '2026-10-20 01:46:16', '2026-10-20 01:47:48', '2026-10-20', '已結案', '【示範操作】已確認專題討論時間並完成資源說明，本次追蹤結案。'),
(3, 'S112001', '資管五忠', '2026-10-20', '面談', '學業', '【示範流程】追蹤中：課程資源使用。此為虛構操作情境，不代表學生真實狀況。', 1, '下次確認課程資源是否合用。', 0, 'teacher1', '彭賓鈺 老師', '2026-10-20 01:46:16', '2026-10-20 01:46:16', '2026-10-23', '追蹤中', '已提供教材連結，預定再次確認。'),
(4, 'S112002', '資管五忠', '2026-10-20', '面談', '生涯', '【示範流程】已結案：生涯活動諮詢。此為虛構操作情境，不代表學生真實狀況。', 1, '確認活動資訊已收到。', 1, 'teacher1', '彭賓鈺 老師', '2026-10-20 01:46:16', '2026-10-20 01:46:16', '2026-10-18', '已結案', '已確認資訊收到，本筆展示結案。');

-- --------------------------------------------------------

--
-- 資料表結構 `course_changes`
--

CREATE TABLE `course_changes` (
  `id` int(11) NOT NULL,
  `kind` varchar(4) NOT NULL COMMENT '停課 / 調課',
  `class_name` varchar(50) NOT NULL,
  `course_name` varchar(100) NOT NULL,
  `teacher` varchar(50) DEFAULT NULL,
  `orig_date` date NOT NULL,
  `orig_periods` varchar(10) NOT NULL COMMENT '節次，例如 3-4',
  `orig_room` varchar(20) DEFAULT NULL,
  `new_date` date DEFAULT NULL COMMENT '調課後 / 補課日期；停課沒有補課時為 NULL',
  `new_periods` varchar(10) DEFAULT NULL,
  `new_room` varchar(20) DEFAULT NULL,
  `reason` varchar(200) DEFAULT NULL,
  `created_by` varchar(50) NOT NULL,
  `created_by_username` varchar(50) DEFAULT NULL,
  `created_at` datetime NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='臨時停課／調課通知';

--
-- 傾印資料表的資料 `course_changes`
--

INSERT INTO `course_changes` (`id`, `kind`, `class_name`, `course_name`, `teacher`, `orig_date`, `orig_periods`, `orig_room`, `new_date`, `new_periods`, `new_room`, `reason`, `created_by`, `created_by_username`, `created_at`) VALUES
(1, '調課', '資管五忠', '雲端運算架構與實務', '彭賓鈺', '2026-11-20', '3-4', 'A402', '2026-11-27', '5-6', 'A405', '教師公假研習調課', '彭賓鈺 老師', 'teacher1', '2026-11-18 10:00:00');

-- --------------------------------------------------------

--
-- 資料表結構 `course_map`
--

CREATE TABLE `course_map` (
  `course_id` varchar(20) NOT NULL,
  `course_name` varchar(100) NOT NULL,
  `credits` int(11) NOT NULL,
  `prerequisite_id` varchar(20) DEFAULT NULL,
  `is_required` tinyint(1) NOT NULL DEFAULT 1,
  `course_type` enum('專業必修','專業選修','通識教育','共同必修') NOT NULL DEFAULT '專業必修',
  `dept_id` varchar(20) NOT NULL DEFAULT 'CS',
  `semester_suggest` varchar(20) DEFAULT '大一上',
  `description` text DEFAULT NULL,
  `semester_hours` decimal(8,2) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- 傾印資料表的資料 `course_map`
--

INSERT INTO `course_map` (`course_id`, `course_name`, `credits`, `prerequisite_id`, `is_required`, `course_type`, `dept_id`, `semester_suggest`, `description`, `semester_hours`) VALUES
('5110311', '進階分類通識數學類', 2, NULL, 1, '通識教育', 'CS', NULL, NULL, NULL),
('5121124', '化學', 2, NULL, 1, '共同必修', 'CS', NULL, NULL, NULL),
('5125974', '臨床檢查報告判讀與應用', 2, NULL, 0, '專業選修', 'CS', NULL, NULL, NULL),
('5340249', '中英文輸入', 1, NULL, 1, '專業必修', 'CS', NULL, NULL, NULL),
('5340249B', '中英文輸入', 1, NULL, 1, '專業必修', 'CS', NULL, NULL, NULL),
('5340310', '進階分類通識課程-國文藝術類(文學與人生)', 2, NULL, 1, '通識教育', 'CS', NULL, NULL, NULL),
('5340311', '進階分類通識數學類', 2, NULL, 1, '通識教育', 'CS', NULL, NULL, NULL),
('5340312', '進階分類通識課程-自然健康類(創意與創造)', 2, NULL, 1, '通識教育', 'CS', NULL, NULL, NULL),
('5341000', '服務學習與實踐', 0, NULL, 1, '共同必修', 'CS', NULL, NULL, NULL),
('5341000B', '服務學習與實踐', 0, NULL, 1, '共同必修', 'CS', NULL, NULL, NULL),
('5341030', '生涯規劃', 2, NULL, 1, '共同必修', 'CS', NULL, NULL, NULL),
('5341045', '辦公室自動化', 2, NULL, 1, '專業必修', 'CS', NULL, NULL, NULL),
('5341045B', '辦公室自動化', 2, NULL, 1, '專業必修', 'CS', NULL, NULL, NULL),
('5341046', '資訊科技進階', 2, NULL, 1, '專業必修', 'CS', NULL, NULL, NULL),
('5341093', '管理學', 2, NULL, 1, '共同必修', 'CS', NULL, NULL, NULL),
('5341093B', '管理學', 2, NULL, 1, '專業必修', 'CS', NULL, NULL, NULL),
('5341117', '會計學', 3, NULL, 1, '專業必修', 'CS', NULL, NULL, NULL),
('5341117B', '會計學', 3, NULL, 1, '專業必修', 'CS', NULL, NULL, NULL),
('5341259', '物理', 2, NULL, 1, '共同必修', 'CS', NULL, NULL, NULL),
('5341320', '電腦繪圖與動畫', 3, NULL, 1, '專業必修', 'CS', NULL, NULL, NULL),
('5341322', '商品攝影與後製', 2, NULL, 1, '專業必修', 'CS', NULL, NULL, NULL),
('5341332', 'JAVA程式語言', 3, NULL, 1, '專業必修', 'CS', NULL, NULL, NULL),
('5341332B', 'JAVA程式語言', 3, NULL, 1, '專業必修', 'CS', NULL, NULL, NULL),
('5341393', '藝術生活', 2, NULL, 1, '共同必修', 'CS', NULL, NULL, NULL),
('5341501', '康寧全人教育', 2, NULL, 1, '共同必修', 'CS', NULL, NULL, NULL),
('5341506', '公民與社會', 2, NULL, 1, '共同必修', 'CS', NULL, NULL, NULL),
('5341510', '音樂', 2, NULL, 1, '共同必修', 'CS', NULL, NULL, NULL),
('5341514', '一年全民國防教育', 1, NULL, 1, '共同必修', 'CS', NULL, NULL, NULL),
('5341514B', '一年全民國防教育', 1, NULL, 1, '共同必修', 'CS', NULL, NULL, NULL),
('5341515', '一年體育', 1, NULL, 1, '共同必修', 'CS', NULL, NULL, NULL),
('5341515B', '一年體育', 1, NULL, 1, '共同必修', 'CS', NULL, NULL, NULL),
('5341518', '一年國文', 2, NULL, 1, '共同必修', 'CS', NULL, NULL, NULL),
('5341518B', '一年國文', 2, NULL, 1, '共同必修', 'CS', NULL, NULL, NULL),
('5341519', '一年英文', 2, NULL, 1, '共同必修', 'CS', NULL, NULL, NULL),
('5341519B', '一年英文', 2, NULL, 1, '共同必修', 'CS', NULL, NULL, NULL),
('5341521', '資訊科技', 2, NULL, 1, '共同必修', 'CS', NULL, NULL, NULL),
('5341524', '一年數學', 2, NULL, 1, '共同必修', 'CS', NULL, NULL, NULL),
('5341524B', '一年數學', 2, NULL, 1, '共同必修', 'CS', NULL, NULL, NULL),
('5341602', '會計概論', 3, NULL, 1, '專業必修', 'CS', NULL, NULL, NULL),
('5341602B', '會計概論', 3, NULL, 1, '專業必修', 'CS', NULL, NULL, NULL),
('5341605', '數位化資料處理', 2, NULL, 1, '專業必修', 'CS', NULL, NULL, NULL),
('5341605B', '數位化資料處理', 2, NULL, 1, '專業必修', 'CS', NULL, NULL, NULL),
('5341901', '一年康寧勞作教育', 0, NULL, 1, '共同必修', 'CS', NULL, NULL, NULL),
('5341901B', '一年康寧勞作教育', 0, NULL, 1, '共同必修', 'CS', NULL, NULL, NULL),
('5342090', '經濟學', 3, NULL, 1, '專業必修', 'CS', NULL, NULL, NULL),
('5342090B', '經濟學', 3, NULL, 1, '專業必修', 'CS', NULL, NULL, NULL),
('5342110', '微積分', 3, NULL, 1, '專業必修', 'CS', NULL, NULL, NULL),
('5342508', '化學', 2, NULL, 1, '共同必修', 'CS', NULL, NULL, NULL),
('5342515', '二年體育', 1, NULL, 1, '共同必修', 'CS', NULL, NULL, NULL),
('5342515B', '二年體育', 1, NULL, 1, '共同必修', 'CS', NULL, NULL, NULL),
('5342520', '健康與護理', 2, NULL, 1, '共同必修', 'CS', NULL, NULL, NULL),
('5342528', '二年國文', 2, NULL, 1, '共同必修', 'CS', NULL, NULL, NULL),
('5342528B', '二年國文', 2, NULL, 1, '共同必修', 'CS', NULL, NULL, NULL),
('5342807', '商業套裝軟體', 2, NULL, 1, '專業必修', 'CS', NULL, NULL, NULL),
('5342807B', '商業套裝軟體', 2, NULL, 1, '專業必修', 'CS', NULL, NULL, NULL),
('5342808', '行動網頁程式開發', 3, NULL, 1, '專業必修', 'CS', NULL, NULL, NULL),
('5342808B', '行動網頁程式開發', 3, NULL, 1, '專業必修', 'CS', NULL, NULL, NULL),
('5342809', '微電影製作', 2, NULL, 1, '專業必修', 'CS', NULL, NULL, NULL),
('5342829', '程式設計', 3, NULL, 1, '專業必修', 'CS', NULL, NULL, NULL),
('5342829B', '程式設計', 3, NULL, 1, '專業必修', 'CS', NULL, NULL, NULL),
('5342831', '作業系統', 2, NULL, 1, '專業必修', 'CS', NULL, NULL, NULL),
('5342833', '網頁設計', 2, NULL, 1, '專業必修', 'CS', NULL, NULL, NULL),
('5342833B', '網頁設計', 2, NULL, 1, '專業必修', 'CS', NULL, NULL, NULL),
('5342901', '二年康寧勞作教育', 0, NULL, 1, '共同必修', 'CS', NULL, NULL, NULL),
('5342901B', '二年康寧勞作教育', 0, NULL, 1, '共同必修', 'CS', NULL, NULL, NULL),
('5343093', '統計學', 3, NULL, 1, '專業必修', 'CS', NULL, NULL, NULL),
('5343096', '行銷管理', 2, NULL, 1, '專業必修', 'CS', NULL, NULL, NULL),
('5343096B', '行銷管理', 2, NULL, 1, '專業必修', 'CS', NULL, NULL, NULL),
('5343097H', '財務管理', 3, NULL, 0, '專業選修', 'CS', NULL, NULL, NULL),
('5343113', '資料結構', 3, NULL, 1, '專業必修', 'CS', NULL, NULL, NULL),
('5343117', '系統分析與設計', 3, NULL, 1, '專業必修', 'CS', NULL, NULL, NULL),
('5343211H', '創意發明實務', 3, NULL, 0, '專業選修', 'CS', NULL, NULL, NULL),
('5343346', '硬體裝修', 2, NULL, 1, '專業必修', 'CS', NULL, NULL, NULL),
('5343346B', '硬體裝修', 2, NULL, 1, '專業必修', 'CS', NULL, NULL, NULL),
('5343607', '行動應用服務開發', 3, NULL, 1, '專業必修', 'CS', NULL, NULL, NULL),
('5343829', '計算機網路', 2, NULL, 1, '專業必修', 'CS', NULL, NULL, NULL),
('5343901', '三年康寧勞作教育', 0, NULL, 1, '共同必修', 'CS', NULL, NULL, NULL),
('5344100', '溝通與簡報實務', 3, NULL, 1, '專業必修', 'CS', NULL, NULL, NULL),
('5344103H', '顧客關係管理', 3, NULL, 0, '專業選修', 'CS', NULL, NULL, NULL),
('5344108', 'PYTHON程式語言', 3, NULL, 1, '專業必修', 'CS', NULL, NULL, NULL),
('5344109', '資料庫管理實務(SQL)', 2, NULL, 1, '專業必修', 'CS', NULL, NULL, NULL),
('5344110', '資料庫伺服器管理與實作', 2, NULL, 1, '專業必修', 'CS', NULL, NULL, NULL),
('5344123', '商務網站經營', 3, NULL, 1, '專業必修', 'CS', NULL, NULL, NULL),
('5344219', '行銷企劃書撰寫', 2, NULL, 1, '專業必修', 'CS', NULL, NULL, NULL),
('5344220H', '多媒體設計', 3, NULL, 0, '專業選修', 'CS', NULL, NULL, NULL),
('5344353H', 'Windows伺服器管理', 3, NULL, 0, '專業選修', 'CS', NULL, NULL, NULL),
('5344356H', '響應式網頁設計', 3, NULL, 0, '專業選修', 'CS', NULL, NULL, NULL),
('5344487H', '資訊管理企業實習', 9, NULL, 0, '專業選修', 'CS', NULL, NULL, NULL),
('5345617', '創意機器人', 2, NULL, 1, '專業必修', 'CS', NULL, NULL, NULL),
('5912222', '二年英文', 2, NULL, 1, '共同必修', 'CS', NULL, NULL, NULL),
('5912222B', '二年英文', 2, NULL, 1, '共同必修', 'CS', NULL, NULL, NULL),
('5915191', '歷史', 2, NULL, 1, '共同必修', 'CS', NULL, NULL, NULL),
('5915424', '台灣手語', 2, NULL, 1, '共同必修', 'CS', NULL, NULL, NULL),
('5920088', '體育─健康體適能', 1, NULL, 1, '共同必修', 'CS', NULL, NULL, NULL),
('5920088B', '體育─健康體適能', 1, NULL, 1, '共同必修', 'CS', NULL, NULL, NULL),
('CS101', '計算機概論', 3, NULL, 1, '專業必修', 'CS', '大一上', '計算機科學基礎、電腦架構、二進位運算、作業系統與網路概論。', NULL),
('CS102', '程式設計(一)', 3, 'CS101', 1, '專業必修', 'CS', '大一下', 'Python 與 C 語言基礎邏輯、變數、迴圈、陣列與函式設計。', NULL),
('CS201', '資料結構', 3, 'CS102', 1, '專業必修', 'CS', '大二上', '陣列、鏈結串列、堆疊、佇列、二元樹、圖形演算法與搜尋排序。', NULL),
('CS202', '物件導向程式設計', 3, 'CS102', 1, '專業必修', 'CS', '大二下', '類別、封裝、繼承、多型、Java/C++ 實作與 GUI 設計。', NULL),
('CS301', '演算法分析', 3, 'CS201', 1, '專業必修', 'CS', '大三上', '時間複雜度、分治演算法、貪婪演算法、動態規劃與 NP 問題。', NULL),
('CS302', '資料庫系統概論', 3, 'CS201', 1, '專業必修', 'CS', '大三上', '關聯式資料庫、SQL 查詢最佳化、3NF 正規化與 MySQL/PostgreSQL 實務。', NULL),
('CS303', '網頁前後端開發實務', 3, 'CS102', 0, '專業選修', 'CS', '大三上', 'HTML5/Tailwind/FastAPI/Flask 全端系統整合與 REST API。', NULL),
('CS304', '雲端運算與虛擬化', 3, 'CS101', 0, '專業選修', 'CS', '大三下', 'Docker 容器化、Kubernetes、AWS 與微服務架構實戰。', NULL),
('CS305', '系統分析與設計', 3, 'CS201', 0, '專業選修', 'CS', '大四上', '需求訪談、UML、系統規格書撰寫。', NULL),
('CS306', '行動應用程式開發', 3, 'CS102', 0, '專業選修', 'CS', '大四下', 'Android / Flutter 行動 App 開發與上架。', NULL),
('CS401', '畢業專題研討(一)', 3, 'CS302', 1, '專業必修', 'CS', '大四上', '綜合資訊系統開發、專題實作、系統架構設計與成果展覽。', NULL),
('CS402', '畢業專題研討(二)', 3, 'CS401', 1, '專業必修', 'CS', '大四下', '畢業專題成果報告撰寫、系統部署與校外競賽發表。', NULL),
('DEMO_RISK_AFTER', '【示範】門檻後19小時', 3, NULL, 0, '專業必修', 'CS', '示範', '【示範】假設全學期54小時，僅供扣考門檻展示。', 54.00),
('DEMO_RISK_AT', '【示範】達門檻18小時', 3, NULL, 0, '專業必修', 'CS', '示範', '【示範】假設全學期54小時，僅供扣考門檻展示。', 54.00),
('DEMO_RISK_BEFORE', '【示範】門檻前17小時', 3, NULL, 0, '專業必修', 'CS', '示範', '【示範】假設全學期54小時，僅供扣考門檻展示。', 54.00),
('DEMO_RISK_SICK', '【示範】普通病假18小時', 3, NULL, 0, '專業必修', 'CS', '示範', '【示範】假設全學期54小時，僅供扣考門檻展示。', 54.00),
('EN101', '基礎英文(一)', 2, NULL, 1, '共同必修', 'CS', '大一上', '大一基礎外語聽說讀寫與實用生活英語。', NULL),
('EN102', '基礎英文(二)', 2, 'EN101', 1, '共同必修', 'CS', '大一下', '進階商用英文與學術閱讀報告寫作。', NULL),
('GE101', '大學之道與校園倫理', 2, NULL, 0, '通識教育', 'CS', '大一上', '校園生活適應、生命教育、學術誠信與職場倫理。', NULL),
('GE102', '跨領域思維與創新科技', 2, NULL, 0, '通識教育', 'CS', '大二上', '人工智慧生活應用、設計思考與數位轉型思維。', NULL),
('GE103', '環境永續與社會責任', 2, NULL, 0, '通識教育', 'CS', '大二下', 'ESG 永續發展目標、生態保育與社會公益實踐。', NULL);

-- --------------------------------------------------------

--
-- 資料表結構 `deadlines`
--

CREATE TABLE `deadlines` (
  `deadline_id` int(11) NOT NULL,
  `title` varchar(100) NOT NULL,
  `category` varchar(50) NOT NULL,
  `semester_week` int(11) DEFAULT 11,
  `start_date` date DEFAULT NULL,
  `end_date` date NOT NULL,
  `applies_to_role` varchar(20) NOT NULL DEFAULT 'all',
  `applies_to_dept` varchar(20) DEFAULT NULL,
  `related_system_url` varchar(300) DEFAULT NULL,
  `description` text DEFAULT NULL,
  `status_badge` varchar(50) DEFAULT '進行中'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- 傾印資料表的資料 `deadlines`
--

INSERT INTO `deadlines` (`deadline_id`, `title`, `category`, `semester_week`, `start_date`, `end_date`, `applies_to_role`, `applies_to_dept`, `related_system_url`, `description`, `status_badge`) VALUES
(1, '115-1 學期課程停修申請', '教務處課務組', 11, '2026-10-01', '2026-10-18', '學生', 'CS', 'http://talk.ukn.edu.tw/class_redi/class.php', '學期第 10-12 週開放停修申請，每人以 2 科為限，須完成導師與主任簽章。', '進行中 (剩 3 天)'),
(2, '期中預警評量與導師學習輔導訪談', '學務處/教務處', 11, '2026-10-05', '2026-10-20', '學生,老師,家長', 'CS', 'http://203.71.63.13/academic/', '期中成績不及格達 1/2 者列入預警，導師將安排個別學習輔導與座談。', '進行中 (剩 5 天)'),
(3, '大四應屆畢業生學分資格預審', '教務處註冊組', 11, '2026-09-15', '2026-11-30', '學生', 'CS', 'http://203.71.63.13/academic/', '大四學生請至註冊組核對必選修、通識與外語門檻缺口。', '進行中 (剩 35 天)'),
(4, '共同外語與證照學分抵免申請', '通識教育中心', 3, '2026-09-01', '2026-09-15', '學生', NULL, 'http://203.71.63.13/academic/', '大一共同外語抵免申請已截止，逾期者請於下學期初辦理。', '已截止'),
(5, '暑期重補修意願登記與開班調查', '教務處課務組', 14, '2026-11-01', '2026-11-20', '學生', 'CS', 'http://talk.ukn.edu.tw/class_redi/class.php', '先修科目不及格需重修者，可預先登記暑期課程開班意願。', '尚未開放');

-- --------------------------------------------------------

--
-- 資料表結構 `departments`
--

CREATE TABLE `departments` (
  `dept_id` varchar(20) NOT NULL,
  `dept_name` varchar(100) NOT NULL,
  `college_name` varchar(100) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- 傾印資料表的資料 `departments`
--

INSERT INTO `departments` (`dept_id`, `dept_name`, `college_name`) VALUES
('ANI', '數位影視動畫科（五專）', '商業資訊學院'),
('BA', '企業管理學系（科）', '商業資訊學院'),
('CS', '資訊管理科（五專）', '商業資訊學院'),
('ECE', '嬰幼兒保育學系', '護理健康學院'),
('ENG', '應用外語科（五專）', '商業資訊學院'),
('LTC', '長期照護學系', '護理健康學院'),
('NUR', '護理科（五專）', '護理健康學院'),
('OPT', '視光科（五專）', '護理健康學院');

-- --------------------------------------------------------

--
-- 資料表結構 `dorm_applications`
--

CREATE TABLE `dorm_applications` (
  `id` int(11) NOT NULL,
  `student_id` varchar(20) NOT NULL,
  `student_name` varchar(50) NOT NULL,
  `semester` varchar(20) NOT NULL,
  `room_type` varchar(20) NOT NULL,
  `commute_minutes` int(11) NOT NULL,
  `special_needs` varchar(200) NOT NULL DEFAULT '',
  `emergency_phone` varchar(20) NOT NULL,
  `stage` int(11) NOT NULL DEFAULT 0,
  `status` varchar(20) NOT NULL DEFAULT '進行中',
  `bed` varchar(20) NOT NULL DEFAULT '',
  `note` varchar(200) NOT NULL DEFAULT '',
  `history_json` longtext NOT NULL,
  `created_at` datetime NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- 傾印資料表的資料 `dorm_applications`
--

INSERT INTO `dorm_applications` (`id`, `student_id`, `student_name`, `semester`, `room_type`, `commute_minutes`, `special_needs`, `emergency_phone`, `stage`, `status`, `bed`, `note`, `history_json`, `created_at`) VALUES
(1, 'S112001', '王小明', '115-2(live)', '四人房', 30, '', '0912345678', 2, '進行中', '', '', '[{\"stage\": 0, \"at\": \"2026-10-28 09:00:36\", \"note\": \"線上送件\"}, {\"stage\": 1, \"at\": \"2026-10-28 09:27:16\", \"note\": \"\", \"status\": \"進行中\", \"reviewed_by\": \"dorm_demo\"}, {\"stage\": 2, \"at\": \"2026-10-28 09:27:45\", \"note\": \"\", \"status\": \"進行中\", \"reviewed_by\": \"dorm_demo\"}]', '2026-10-28 09:00:36'),
(2, 'S112001', '王小明', '115-2(confirm)', '六人房', 45, '', '0911222333', 4, '進行中', 'S306-1', '', '[{\"stage\": 0, \"at\": \"2026-10-28 09:27:15\", \"note\": \"線上送件\"}, {\"stage\": 1, \"at\": \"2026-10-28 09:27:16\", \"note\": \"確認流程\", \"status\": \"進行中\", \"reviewed_by\": \"dorm_demo\"}, {\"stage\": 2, \"at\": \"2026-10-28 09:27:34\", \"note\": \"床號S306-1\", \"status\": \"進行中\", \"reviewed_by\": \"dorm_demo\"}, {\"stage\": 3, \"at\": \"2026-10-28 09:27:41\", \"note\": \"\", \"status\": \"進行中\", \"reviewed_by\": \"dorm_demo\"}, {\"stage\": 4, \"at\": \"2026-10-28 09:27:59\", \"note\": \"\", \"status\": \"進行中\", \"reviewed_by\": \"dorm_demo\"}]', '2026-10-28 09:27:15'),
(3, 'S112002', '李美華', '115-2(ui-check)', '四人房', 20, '', '0922333444', 3, '進行中', 'S305-2', '', '[{\"stage\": 0, \"at\": \"2026-10-28 09:34:01\", \"note\": \"線上送件\"}, {\"stage\": 1, \"at\": \"2026-10-28 09:34:01\", \"note\": \"\", \"status\": \"進行中\", \"reviewed_by\": \"dorm_demo\"}, {\"stage\": 2, \"at\": \"2026-10-28 09:34:01\", \"note\": \"\", \"status\": \"進行中\", \"reviewed_by\": \"dorm_demo\"}, {\"stage\": 3, \"at\": \"2026-10-28 09:34:01\", \"note\": \"\", \"status\": \"進行中\", \"reviewed_by\": \"dorm_demo\"}]', '2026-10-28 09:34:01'),
(4, 'S112001', '王小明', '115-2(reject-chk)', '六人房', 5, '', '0900000000', 0, '未通過', '', '資格不符合申請條件', '[{\"stage\": 0, \"at\": \"2026-10-28 09:34:41\", \"note\": \"線上送件\"}, {\"stage\": 0, \"at\": \"2026-10-28 09:34:42\", \"note\": \"資格不符合申請條件\", \"status\": \"未通過\", \"reviewed_by\": \"dorm_demo\"}]', '2026-10-28 09:34:41'),
(5, 'S112002', '李美華', '115-2(bedpick)', '六人房', 15, '', '0933000111', 3, '進行中', 'S307-1', '', '[{\"stage\": 0, \"at\": \"2026-10-28 09:53:57\", \"note\": \"線上送件\"}, {\"stage\": 1, \"at\": \"2026-10-28 09:53:58\", \"note\": \"\", \"status\": \"進行中\", \"reviewed_by\": \"dorm_demo\"}, {\"stage\": 2, \"at\": \"2026-10-28 09:53:58\", \"note\": \"\", \"status\": \"進行中\", \"reviewed_by\": \"dorm_demo\"}, {\"stage\": 3, \"at\": \"2026-10-28 09:53:58\", \"note\": \"\", \"status\": \"進行中\", \"reviewed_by\": \"dorm_demo\"}]', '2026-10-28 09:53:57'),
(6, 'S112001', '王小明', '示範115-1', '四人房', 60, '【示範】虛構申請，供學生與家長同步展示', '0000000000', 4, '進行中', 'DEMO-S305-2', '', '[{\"stage\": 0, \"at\": \"2026-10-20 10:08:56\", \"note\": \"線上送件\"}, {\"stage\": 1, \"at\": \"2026-10-20 10:08:57\", \"note\": \"【示範】審核與床位分配\", \"status\": \"進行中\", \"reviewed_by\": \"dorm_demo\"}, {\"stage\": 2, \"at\": \"2026-10-20 10:08:57\", \"note\": \"【示範】審核與床位分配\", \"status\": \"進行中\", \"reviewed_by\": \"dorm_demo\"}, {\"stage\": 3, \"at\": \"2026-10-20 10:08:57\", \"note\": \"【示範】審核與床位分配\", \"status\": \"進行中\", \"reviewed_by\": \"dorm_demo\"}, {\"stage\": 4, \"at\": \"2026-10-21 09:30:43\", \"note\": \"【操作示範】確認床位，請依通知辦理繳費。\", \"status\": \"進行中\", \"reviewed_by\": \"dorm_demo\"}]', '2026-10-20 10:08:56'),
(7, 'S112002', '李美華', '示範115-1', '四人房', 60, '【示範】虛構申請，供學生與家長同步展示', '0000000000', 0, '未通過', '', '【示範】文件未齊，展示不通過結果', '[{\"stage\": 0, \"at\": \"2026-10-20 10:08:57\", \"note\": \"線上送件\"}, {\"stage\": 0, \"at\": \"2026-10-20 10:08:58\", \"note\": \"【示範】文件未齊，展示不通過結果\", \"status\": \"未通過\", \"reviewed_by\": \"dorm_demo\"}]', '2026-10-20 10:08:57'),
(8, 'S112001', '王小明', '宿舍示範115-2', '四人房', 75, '【宿舍示範】通勤較遠，待審核資格', '0000000000', 0, '進行中', '', '', '[{\"stage\": 0, \"at\": \"2026-10-22 08:50:09\", \"note\": \"線上送件\"}]', '2026-10-22 08:50:09'),
(9, 'S112002', '李美華', '宿舍示範115-2', '六人房', 50, '【宿舍示範】資料已核對，待後續床位排序', '0000000000', 1, '進行中', '', '', '[{\"stage\": 0, \"at\": \"2026-10-22 08:50:10\", \"note\": \"線上送件\"}, {\"stage\": 1, \"at\": \"2026-10-22 08:50:10\", \"note\": \"【宿舍示範】資格資料已核對\", \"status\": \"進行中\", \"reviewed_by\": \"dorm_demo\"}]', '2026-10-22 08:50:10');

-- --------------------------------------------------------

--
-- 資料表結構 `events`
--

CREATE TABLE `events` (
  `id` int(11) NOT NULL,
  `title` varchar(100) NOT NULL,
  `description` text DEFAULT NULL,
  `image_url` varchar(500) DEFAULT NULL,
  `benefit` varchar(200) DEFAULT NULL,
  `eligibility` varchar(200) DEFAULT NULL,
  `location` varchar(100) NOT NULL,
  `event_date` date NOT NULL,
  `event_time` varchar(5) DEFAULT NULL,
  `registration_deadline` date NOT NULL,
  `capacity` int(11) NOT NULL,
  `cancelled` tinyint(1) NOT NULL DEFAULT 0,
  `created_by` varchar(50) DEFAULT NULL,
  `created_at` datetime NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='活動報名：活動本身';

--
-- 傾印資料表的資料 `events`
--

INSERT INTO `events` (`id`, `title`, `description`, `image_url`, `benefit`, `eligibility`, `location`, `event_date`, `event_time`, `registration_deadline`, `capacity`, `cancelled`, `created_by`, `created_at`) VALUES
(9, '中文打字', '', '', '30字以上有丙級證照', '資訊管理科學生', 'C2060', '2026-11-27', '03:00', '2026-11-27', 30, 0, 'admin', '2026-10-29 09:36:32'),
(10, '英文打字', '', '', '30字以上有丙級證照', '資訊管理科學生', 'A', '2026-11-27', '16:10', '2026-11-27', 1, 0, 'teacher1', '2026-10-29 10:16:23');

-- --------------------------------------------------------

--
-- 資料表結構 `event_registrations`
--

CREATE TABLE `event_registrations` (
  `id` int(11) NOT NULL,
  `event_id` int(11) NOT NULL,
  `student_id` varchar(20) NOT NULL,
  `full_name` varchar(50) NOT NULL,
  `email` varchar(100) NOT NULL,
  `phone` varchar(30) DEFAULT NULL,
  `age` int(11) NOT NULL,
  `note` varchar(200) DEFAULT NULL,
  `school_from` varchar(100) DEFAULT NULL COMMENT '生源學校 (訪客報名時帶入，供招生端統計用)',
  `status` varchar(10) NOT NULL DEFAULT '已報名',
  `checkin_code` varchar(64) NOT NULL,
  `registered_by_key` varchar(100) DEFAULT NULL,
  `registered_by_role` varchar(10) DEFAULT NULL,
  `created_at` datetime NOT NULL,
  `cancelled_at` datetime DEFAULT NULL,
  `checked_in` tinyint(1) NOT NULL DEFAULT 0,
  `checked_in_at` datetime DEFAULT NULL,
  `reminded` tinyint(1) NOT NULL DEFAULT 0,
  `notified` tinyint(1) NOT NULL DEFAULT 0,
  `notified_at` datetime DEFAULT NULL,
  `rating` int(11) DEFAULT NULL,
  `feedback_comment` varchar(500) DEFAULT NULL,
  `feedback_at` datetime DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='活動報名：報名紀錄';

--
-- 傾印資料表的資料 `event_registrations`
--

INSERT INTO `event_registrations` (`id`, `event_id`, `student_id`, `full_name`, `email`, `phone`, `age`, `note`, `status`, `checkin_code`, `registered_by_key`, `registered_by_role`, `created_at`, `cancelled_at`, `checked_in`, `checked_in_at`, `reminded`, `notified`, `notified_at`, `rating`, `feedback_comment`, `feedback_at`) VALUES
(11, 9, 'S112001', '王小明', '111534130@stu.ukn.edu.tw', '0956875214', 18, '22', '已取消', 'a37e5c844ffb41a0bc48e8fb8cfd3aea', 'S112001', '學生', '2026-10-29 09:37:41', '2026-10-29 10:02:30', 0, NULL, 0, 0, NULL, NULL, NULL, NULL),
(12, 9, 'S112001', '王小明', '111534130@stu.ukn.edu.tw', '0955587565', 18, '22', '已報名', '3d5ee4ef4dd642b7a70d59e0f9b19149', 'S112001', '學生', '2026-10-29 10:02:58', NULL, 0, NULL, 0, 1, '2026-10-29 10:03:04', NULL, NULL, NULL),
(13, 10, 'S112001', '王小明', '111534130@stu.ukn.edu.tw', '0955587565', 18, '22', '已報名', '6cbb5cd2e9ff49bdb4f1848d148f0ae4', 'S112001', '學生', '2026-10-29 10:16:35', NULL, 0, NULL, 0, 1, '2026-10-29 10:16:40', NULL, NULL, NULL);

-- --------------------------------------------------------

--
-- 資料表結構 `faculty_profiles`
--

CREATE TABLE `faculty_profiles` (
  `id` int(11) NOT NULL,
  `name` varchar(50) NOT NULL,
  `title` varchar(50) DEFAULT NULL,
  `dept_name` varchar(100) NOT NULL,
  `email` varchar(100) DEFAULT NULL,
  `fields` varchar(200) NOT NULL DEFAULT '' COMMENT '領域分類，逗號分隔',
  `expertise` varchar(400) NOT NULL COMMENT '專長關鍵字，逗號分隔',
  `research_summary` text DEFAULT NULL,
  `accepts_projects` tinyint(1) NOT NULL DEFAULT 1 COMMENT '是否可指導專題',
  `is_public` tinyint(1) NOT NULL DEFAULT 1,
  `updated_at` timestamp NOT NULL DEFAULT current_timestamp() ON UPDATE current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- 傾印資料表的資料 `faculty_profiles`
--

INSERT INTO `faculty_profiles` (`id`, `name`, `title`, `dept_name`, `email`, `fields`, `expertise`, `research_summary`, `accepts_projects`, `is_public`, `updated_at`) VALUES
(1, '彭賓鈺', '專任教師', '資訊管理科', 'mis@g.ukn.edu.tw', '資訊科技,人工智慧與資料分析', '應用數學,統計分析,統計學,資料結構,演算法,微積分,資料分析', '專長於應用數學、統計分析、資料結構與演算法，教授統計學與商務智慧數據分析。', 1, 1, '2026-11-26 13:45:00'),
(2, '周建羽', '講師兼代理主任', '資訊管理科', 'beckchou@ukn.edu.tw', '資訊科技,人工智慧與資料分析', '數據分析,資料分析,實務專題,商務智慧', '資訊管理科代理主任，專長於數據分析與實務專題指導。', 1, 1, '2026-11-26 13:45:00'),
(3, '謝樹明', '專任教師', '資訊管理科', 'stanleyh@ukn.edu.tw', '資訊科技,人工智慧與資料分析', '機器學習,資料探勘,資訊檢索,演算法,資料結構,離散數學', '專長於資料探勘、資訊檢索、演算法與機器學習，教授 AI 應用精準管理等課程。', 1, 1, '2026-11-26 13:45:00'),
(4, '嚴竹華', '專任教師', '資訊管理科', 'echoyan@ukn.edu.tw', '資訊科技,企業管理與行銷', '網頁應用程式應用,網頁開發,企業管理,行銷管理,人際溝通,財務,經濟', '專長於網頁應用程式應用、企業管理、行銷管理與財務經濟分析。', 1, 1, '2026-11-26 13:45:00'),
(5, '朱錦文', '專任教師', '資訊管理科', 'winnie@ukn.edu.tw', '資訊科技,企業管理與行銷', '資訊管理,網路行銷,電子商務,資料庫設計,財務會計', '專長於資訊管理、網路行銷、電子商務與財務會計應用。', 1, 1, '2026-11-26 13:45:00'),
(6, '益西曲珍', '專任教師', '資訊管理科', 'amy0718@ukn.edu.tw', '企業管理與行銷,資訊科技', '人力資源,行銷及產業分析,投資管理', '專長於人力資源、行銷及產業分析，教授投資管理等商管實務課程。', 1, 1, '2026-11-26 13:45:00'),
(7, '李栢松', '專任教師兼資訊組組長', '資訊管理科', 'jacklee521@ukn.edu.tw', '通識與人文社會,資訊安全與網路', '資訊安全,網路安全,國際關係,國際事務,全球化趨勢與發展', '兼任資訊組組長，專長於國際事務、全球化趨勢與校園資訊安全網路架構。', 1, 1, '2026-11-26 13:45:00'),
(8, '楊景琦', '專任教師', '資訊管理科', 'mis@g.ukn.edu.tw', '通識與人文社會', '中國文學,唐宋詩詞,實用中文,現代小說', '專長於中國文學、唐宋詩詞、實用中文與現代小說賞析。', 0, 1, '2026-11-26 13:45:00'),
(9, '葉美玉', '教授兼學院院長、科主任', '護理科', 'yehdiana@g.ukn.edu.tw', '護理與健康照護', '護理人文教育,護病溝通,病人教育,精神心理衛生護理,成癮醫學', '護理健康學院院長兼護理科主任，專長於護理人文教育、賦能護病溝通與精神心理衛生護理。', 1, 1, '2026-11-26 13:45:00'),
(10, '劉璧瑜', '副教授兼副主任', '護理科', 'n4889159@g.ukn.edu.tw', '護理與健康照護', '解剖生理學,微生物學,神經科學', '護理科副主任，專長於解剖生理學、微生物學與神經科學教學。', 1, 1, '2026-11-26 13:45:00'),
(11, '呂莉婷', '副教授', '護理科', 'ltlu@ukn.edu.tw', '護理與健康照護,長期照護', '基本護理學,社區護理學,長期照護,老人護理學,失智症照護', '專長於基本護理學、社區護理學、長期照護、老人護理與失智症照護。', 1, 1, '2026-11-26 13:45:00'),
(12, '嚴惠宇', '副教授', '護理科', 'hyan@ukn.edu.tw', '護理與健康照護', '內外科護理,神經外科護理,護理教育,課程發展與設計', '專長於內外科護理、神經外科護理、飲食障礙照護與護理課程設計。', 1, 1, '2026-11-26 13:45:00'),
(13, '林宛萱', '助理教授兼實習組長', '護理科', 'manyaaqq@g.ukn.edu.tw', '護理與健康照護', '社區護理學,綜合護理學,臨床實習指導', '兼任護理科實習組長，專長於社區護理學與綜合護理學。', 0, 1, '2026-11-26 13:45:00'),
(14, '王凱立', '副教授', '護理科', 'kellywang@ukn.edu.tw', '護理與健康照護', '解剖生理學,微生物免疫學,病理學,內分泌學,醫學檢驗', '專長於解剖生理學、微生物免疫學、病理學與醫學檢驗。', 1, 1, '2026-11-26 13:45:00'),
(15, '李惠瀅', '助理教授兼主任', '應用外語科', 'hylee@ukn.edu.tw', '語言與外語教學', '語言學,翻譯學,英語閱讀與寫作,外語教學', '應用外語科暨外語中心主任，專長於語言學、翻譯學與外語教學。', 1, 1, '2026-11-26 13:45:00'),
(16, '李智偉', '講師兼副主任', '應用外語科', 'albert@ukn.edu.tw', '語言與外語教學', '英語文教學,多益,英語字彙與閱讀,基礎英文法', '應用外語科副主任，美國南加州大學英語教學碩士，專長於英語文教學與閱讀寫作。', 1, 1, '2026-11-26 13:45:00'),
(17, '蔡明杰', '助理教授兼海外實習組組長', '應用外語科', 'jasonakira@ukn.edu.tw', '語言與外語教學', '日本語教育,日語語法,日語談話分析', '日本東北大學博士，專長於日本語教育、日語語法與海外實習輔導。', 1, 1, '2026-11-26 13:45:00'),
(18, '陳琇娟', '副教授', '應用外語科', 'hcchen@ukn.edu.tw', '語言與外語教學', '英語教學,英語字彙與閱讀,英文文法與習作', '專長於英語教學、英語字彙閱讀與文法寫作指導。', 1, 1, '2026-11-26 13:45:00'),
(19, '洪信惠', '助理教授', '應用外語科', 'shinhye@g.ukn.edu.tw', '語言與外語教學', '韓語教學,韓國大眾文化研究', '專長於韓語教學與韓國大眾文化研究。', 1, 1, '2026-11-26 13:45:00'),
(20, '李金瑛', '副教授兼通識中心主任', '通識教育中心', 'cylee@ukn.edu.tw', '語言與外語教學,通識與人文社會', '英語教學,英語閱讀與指導,英文寫作,新聞英文,跨文化研究', '通識教育中心主任，專長於英語教學、新聞英文與跨文化研究。', 1, 1, '2026-11-26 13:45:00'),
(21, '傅木龍', '助理教授兼主任秘書', '通識教育中心', '', '通識與人文社會', '生命教育,教育心理學,正向心理學,品德教育,班級經營,公民教育', '專長於教育心理學、正向心理學、生命教育、品德與公民教育。', 1, 1, '2026-11-26 13:45:00'),
(22, '蔡維岳', '專任教師', '通識教育中心', '', '語言與外語教學,通識與人文社會', '英文教學,通識外語,實用英文', '通識教育中心外語教師，教授進階分類通識外語類（英文）課程。', 0, 1, '2026-11-26 13:45:00'),
(23, '鍾珮珊', '副教授兼主任', '企業管理學系', 'coral@ukn.edu.tw', '企業管理與行銷', '人力資源管理,教育訓練,組織行為', '企業管理科主任，專長於人力資源管理、教育訓練與組織行為。', 1, 1, '2026-11-26 13:45:00'),
(24, '連章宸', '副教授', '企業管理學系', '', '企業管理與行銷', '行銷管理,電子商務,顧客關係管理,健康產業管理', '專長於行銷管理、電子商務、顧客關係管理與健康產業管理。', 1, 1, '2026-11-26 13:45:00'),
(25, '陳乃禎', '助理教授', '企業管理學系', '', '企業管理與行銷,人工智慧與資料分析,資訊科技', '量化分析與研究,AI應用,數位學習,電腦軟體應用,組織理論', '專長於量化分析、數位學習、AI 應用與組織理論研究。', 1, 1, '2026-11-26 13:45:00'),
(26, '藍靜義', '助理教授兼科主任', '數位影視動畫科', 'chingyi@ukn.edu.tw', '數位媒體與動畫', '視覺設計,繪畫,攝影,品牌形象包裝設計', '數位影視動畫科主任，專長於設計、繪畫、攝影與品牌形象包裝設計。', 1, 1, '2026-11-26 13:45:00'),
(27, '楊士央', '副教授', '數位影視動畫科', 'shihyang@ukn.edu.tw', '數位媒體與動畫,資訊科技', '動畫教育,Web技術,網頁開發,媒體與互動設計', '專長於動畫教育、Web 網頁技術與數位媒體互動設計。', 1, 1, '2026-11-26 13:45:00'),
(28, '王英龢', '助理教授兼副主任', '數位影視動畫科', '', '數位媒體與動畫', '3D動畫製作,2D電腦動畫,分鏡設計,角色造型設計,影視特效,AR情境製作', '數位影視動畫科副主任，專長於 2D/3D 電腦動畫、分鏡角色設計與 AR 情境製作。', 1, 1, '2026-11-26 13:45:00'),
(29, '陳慧玲', '副教授兼系主任', '嬰幼兒保育學系', 'hlchen@ukn.edu.tw', '幼兒教育與保育', '幼兒教育,幼兒發展,幼兒健康與安全,嬰兒托育實務', '嬰幼兒保育學系主任，專長於幼兒教育、幼兒發展與嬰兒托育實務。', 1, 1, '2026-11-26 13:45:00'),
(30, '武藍蕙', '副教授', '嬰幼兒保育學系', 'nicolewu@ukn.edu.tw', '幼兒教育與保育', '幼兒教育,課程與教學,教保環境規劃,幼兒園教材教法', '專長於幼兒教育課程教學、師資培育倫理與教保環境規劃。', 1, 1, '2026-11-26 13:45:00'),
(31, '林蔚荏', '助理教授級專技兼科主任', '視光科', 'opt@ukn.edu.tw', '視光與眼科保健', '配鏡學,低視力學,視覺光學,視光學', '視光科主任，專長於配鏡學、低視力學與視覺光學。', 1, 1, '2026-11-26 13:45:00'),
(32, '江彥穎', '助理教授', '視光科', 'opt@ukn.edu.tw', '視光與眼科保健', '雙眼視覺,臨床視光,隱形眼鏡,近視控制,乾眼症', '國防醫學院生命科學博士，專長於雙眼視覺、臨床視光、隱形眼鏡與近視控制研究。', 1, 1, '2026-11-26 13:45:00'),
(33, '陳秀珍', '教授兼系主任、商資學院院長', '長期照護學系', 'sjchen@ukn.edu.tw', '長期照護,護理與健康照護', '長期照護,應用醫學研究,健康促進,另類輔療', '長期照護學系主任兼商業資訊學院院長，專長於長期照護、健康促進與應用醫學研究。', 1, 1, '2026-11-26 13:45:00'),
(34, '李劭懷', '助理教授', '長期照護學系', 'ltc@ukn.edu.tw', '長期照護', '長期照護,失智症照顧,銀髮產業,長照保險,長照科技', '專長於長期照護、失智症照顧、銀髮產業與長照科技創新應用。', 1, 1, '2026-11-26 13:45:00');

-- --------------------------------------------------------

--
-- 資料表結構 `graduation_requirements`
--

CREATE TABLE `graduation_requirements` (
  `req_id` int(11) NOT NULL,
  `dept_id` varchar(20) NOT NULL,
  `total_credits_req` int(11) NOT NULL DEFAULT 128,
  `major_required_req` int(11) NOT NULL DEFAULT 60,
  `major_elective_req` int(11) NOT NULL DEFAULT 30,
  `general_req` int(11) NOT NULL DEFAULT 28,
  `english_threshold_name` varchar(100) NOT NULL DEFAULT '多益 550 分或通過進階英文檢定',
  `ethics_req` int(11) NOT NULL DEFAULT 2,
  `project_req` int(11) NOT NULL DEFAULT 3
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- 傾印資料表的資料 `graduation_requirements`
--

INSERT INTO `graduation_requirements` (`req_id`, `dept_id`, `total_credits_req`, `major_required_req`, `major_elective_req`, `general_req`, `english_threshold_name`, `ethics_req`, `project_req`) VALUES
(1, 'CS', 220, 60, 30, 28, '多益測驗 550 分以上 或 通過進階實用英語檢定', 2, 6),
(2, 'NUR', 220, 75, 25, 28, '通過護理師國家考試門檻檢定', 2, 4),
(3, 'ENG', 220, 55, 35, 28, '多益測驗 750 分以上 或 雅思 6.0 以上', 2, 6);

-- --------------------------------------------------------

--
-- 資料表結構 `knowledge_base`
--

CREATE TABLE `knowledge_base` (
  `id` int(11) NOT NULL,
  `category_id` int(11) NOT NULL,
  `subcategory` varchar(50) NOT NULL,
  `keyword` varchar(255) NOT NULL,
  `official_term` varchar(255) DEFAULT '',
  `content` text NOT NULL,
  `doc_name` varchar(255) NOT NULL,
  `page` int(11) DEFAULT 1,
  `url` varchar(500) NOT NULL,
  `updated_at` timestamp NOT NULL DEFAULT current_timestamp() ON UPDATE current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- 傾印資料表的資料 `knowledge_base`
--

INSERT INTO `knowledge_base` (`id`, `category_id`, `subcategory`, `keyword`, `official_term`, `content`, `doc_name`, `page`, `url`, `updated_at`) VALUES
(1, 1, '選課與停修', '棄修', '停修', '學生於加退選截止後，因特殊原因無法繼續修習某門課程，得於學期第 10-12 週申請停修（每學期以 2 科為限）。停修課程仍須登記於歷年成績單，但成績欄註記「停修」，不計入該學期學分數計算，且停修後學分數不得低於該學期最低應修學分。', '康寧大學學生學則.pdf', 12, 'https://www.ukn.edu.tw/p/412-1000-381.php?Lang=zh-tw', '2026-10-05 03:54:00'),
(2, 2, '出缺勤請假', '病假', '學生請假規定', '學生因病無法到校上課，應於請假日當日起 3 日內（含例假日）登入校務系統提出線上請假申請，並檢附健保特約醫療院所開立之就醫證明或診斷書，經導師核准後始完成請假手續。', '康寧大學學生請假規則.pdf', 5, 'https://www.ukn.edu.tw/p/412-1000-382.php?Lang=zh-tw', '2026-10-05 03:54:00'),
(3, 3, '語言證照抵免', '英文抵免', '語言證照抵免', '學生取得多益測驗 (TOEIC) 550 分以上、全民英檢 (GEPT) 中級複試通過或同等級國際外語證照者，得於每學期開學後至加退選截止前，檢附成績單正本與影本至通識教育中心申請抵免大一共同外語「基礎英文(一)」及「基礎英文(二)」共 4 學分。', '康寧大學共同外語學分抵免辦法.pdf', 3, 'https://www.ukn.edu.tw/p/412-1000-383.php?Lang=zh-tw', '2026-10-05 03:54:00'),
(4, 1, '擋修與先修', '擋修', '先修科目未通過', '本校各科系必修課程若訂有先修科目限制（例如：程式設計(一) 為 資料結構 之先修科目），學生該先修科目未達及格標準（60 分）者，電腦選課系統將自動擋修，不得修習後續先修關聯課程，需待先修科目重修及格後始得修習。', '康寧大學課程選修要點.pdf', 8, 'https://www.ukn.edu.tw/p/412-1000-384.php?Lang=zh-tw', '2026-10-05 03:54:00'),
(5, 3, '專業證照獎勵', '證照補助', '學生取得專業證照獎勵辦法', '學生在學期間取得教育部認可之乙級以上技術士證照或國際專業原廠認證，每張最高可申請新台幣 3,000 至 10,000 元獎勵金。申請期間為每學期第 1 至 5 週，請至研發處實習就業組辦理。', '康寧大學學生專業證照獎勵要點.pdf', 2, 'https://www.ukn.edu.tw/p/412-1000-385.php?Lang=zh-tw', '2026-10-05 03:54:00');

-- --------------------------------------------------------

--
-- 資料表結構 `knowledge_categories`
--

CREATE TABLE `knowledge_categories` (
  `category_id` int(11) NOT NULL,
  `category_name` varchar(50) NOT NULL,
  `icon` varchar(20) DEFAULT '?',
  `sort_order` int(11) DEFAULT 1
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- 傾印資料表的資料 `knowledge_categories`
--

INSERT INTO `knowledge_categories` (`category_id`, `category_name`, `icon`, `sort_order`) VALUES
(1, '教務學則與選課', '📖', 1),
(2, '學務生輔與請假', '📝', 2),
(3, '證照抵免與獎助', '🏆', 3),
(4, '總務校園與設施', '🏢', 4);

-- --------------------------------------------------------

--
-- 資料表結構 `leave_requests`
--

CREATE TABLE `leave_requests` (
  `id` int(11) NOT NULL,
  `student_id` varchar(20) NOT NULL,
  `leave_type` enum('病假','事假','公假','喪假','生理假') NOT NULL,
  `start_date` date NOT NULL,
  `end_date` date NOT NULL,
  `periods` varchar(50) DEFAULT NULL COMMENT '節次，例如 3-4',
  `reason` varchar(255) DEFAULT NULL,
  `status` enum('待審核','已核准','已退回') NOT NULL DEFAULT '待審核',
  `review_note` varchar(255) NOT NULL DEFAULT '',
  `submitted_at` datetime NOT NULL,
  `out_time` time DEFAULT NULL,
  `return_time` time DEFAULT NULL,
  `attachment_url` varchar(255) DEFAULT NULL,
  `attachment_name` varchar(255) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- 傾印資料表的資料 `leave_requests`
--

INSERT INTO `leave_requests` (`id`, `student_id`, `leave_type`, `start_date`, `end_date`, `periods`, `reason`, `status`, `review_note`, `submitted_at`) VALUES
(1, 'S112001', '病假', '2026-09-18', '2026-09-18', '3-4', '發燒就醫', '已核准', '', '2026-09-18 08:30:00'),
(2, 'S112001', '事假', '2026-09-30', '2026-09-30', '3-5', '家中有事需返鄉', '已核准', '', '2026-09-22 21:10:00'),
(3, 'S112002', '病假', '2026-09-16', '2026-09-16', '3-5', '腸胃炎', '已核准', '', '2026-09-16 07:45:00'),
(4, 'S112005', '事假', '2026-09-22', '2026-09-22', '1-2', '機車故障', '已退回', '請補附相關證明後重新申請', '2026-09-22 09:20:00'),
(5, 'S112001', '事假', '2026-10-20', '2026-10-20', '3-4', '【模擬串接】待審事假展示', '待審核', '', '2026-10-20 10:08:56'),
(6, 'S112002', '事假', '2026-10-20', '2026-10-20', '3-4', '【模擬串接】已核准事假展示', '已核准', '【示範】假單資料讀取驗證', '2026-10-20 10:08:56');

-- --------------------------------------------------------

--
-- 資料表結構 `lockers`
--

CREATE TABLE `lockers` (
  `locker_id` varchar(20) NOT NULL,
  `area` varchar(50) NOT NULL,
  `row_no` int(11) NOT NULL,
  `col_no` int(11) NOT NULL,
  `fee` int(11) NOT NULL,
  `status` varchar(10) NOT NULL DEFAULT '可租借',
  `holder_key` varchar(100) DEFAULT NULL,
  `reserved_at` datetime DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='櫃子租借';

--
-- 傾印資料表的資料 `lockers`
--

INSERT INTO `lockers` (`locker_id`, `area`, `row_no`, `col_no`, `fee`, `status`, `holder_key`, `reserved_at`) VALUES
('A001', '康寧樓 1F 走廊', 0, 0, 300, '已租用', 'S112001', NULL),
('A002', '康寧樓 1F 走廊', 0, 1, 300, '已租用', NULL, NULL),
('A003', '康寧樓 1F 走廊', 0, 2, 300, '已租用', NULL, NULL),
('A004', '康寧樓 1F 走廊', 0, 3, 300, '已租用', NULL, NULL),
('A005', '康寧樓 1F 走廊', 0, 4, 300, '可租借', NULL, NULL),
('A006', '康寧樓 1F 走廊', 0, 5, 300, '可租借', NULL, NULL),
('A007', '康寧樓 1F 走廊', 0, 6, 300, '可租借', NULL, NULL),
('A008', '康寧樓 1F 走廊', 0, 7, 300, '已租用', NULL, NULL),
('A009', '康寧樓 1F 走廊', 0, 8, 300, '可租借', NULL, NULL),
('A010', '康寧樓 1F 走廊', 0, 9, 300, '已租用', NULL, NULL),
('A011', '康寧樓 1F 走廊', 1, 0, 300, '已租用', NULL, NULL),
('A012', '康寧樓 1F 走廊', 1, 1, 300, '可租借', NULL, NULL),
('A013', '康寧樓 1F 走廊', 1, 2, 300, '已租用', NULL, NULL),
('A014', '康寧樓 1F 走廊', 1, 3, 300, '已租用', NULL, NULL),
('A015', '康寧樓 1F 走廊', 1, 4, 300, '可租借', NULL, NULL),
('A016', '康寧樓 1F 走廊', 1, 5, 300, '可租借', NULL, NULL),
('A017', '康寧樓 1F 走廊', 1, 6, 300, '已租用', NULL, NULL),
('A018', '康寧樓 1F 走廊', 1, 7, 300, '可租借', NULL, NULL),
('A019', '康寧樓 1F 走廊', 1, 8, 300, '可租借', NULL, NULL),
('A020', '康寧樓 1F 走廊', 1, 9, 300, '已租用', NULL, NULL),
('A021', '康寧樓 1F 走廊', 2, 0, 300, '可租借', NULL, NULL),
('A022', '康寧樓 1F 走廊', 2, 1, 300, '可租借', NULL, NULL),
('A023', '康寧樓 1F 走廊', 2, 2, 300, '已租用', NULL, NULL),
('A024', '康寧樓 1F 走廊', 2, 3, 300, '已租用', NULL, NULL),
('A025', '康寧樓 1F 走廊', 2, 4, 300, '可租借', NULL, NULL),
('A026', '康寧樓 1F 走廊', 2, 5, 300, '已租用', NULL, NULL),
('A027', '康寧樓 1F 走廊', 2, 6, 300, '已租用', NULL, NULL),
('A028', '康寧樓 1F 走廊', 2, 7, 300, '已租用', NULL, NULL),
('A029', '康寧樓 1F 走廊', 2, 8, 300, '可租借', NULL, NULL),
('A030', '康寧樓 1F 走廊', 2, 9, 300, '可租借', NULL, NULL),
('A031', '康寧樓 1F 走廊', 3, 0, 300, '可租借', NULL, NULL),
('A032', '康寧樓 1F 走廊', 3, 1, 300, '可租借', NULL, NULL),
('A033', '康寧樓 1F 走廊', 3, 2, 300, '可租借', NULL, NULL),
('A034', '康寧樓 1F 走廊', 3, 3, 300, '可租借', NULL, NULL),
('A035', '康寧樓 1F 走廊', 3, 4, 300, '可租借', NULL, NULL),
('A036', '康寧樓 1F 走廊', 3, 5, 300, '可租借', NULL, NULL),
('A037', '康寧樓 1F 走廊', 3, 6, 300, '可租借', NULL, NULL),
('A038', '康寧樓 1F 走廊', 3, 7, 300, '可租借', NULL, NULL),
('A039', '康寧樓 1F 走廊', 3, 8, 300, '可租借', NULL, NULL),
('A040', '康寧樓 1F 走廊', 3, 9, 300, '可租借', NULL, NULL),
('D041', '圖資大樓 B1', 0, 0, 200, '可租借', NULL, NULL),
('D042', '圖資大樓 B1', 0, 1, 200, '已租用', NULL, NULL),
('D043', '圖資大樓 B1', 0, 2, 200, '已租用', NULL, NULL),
('D044', '圖資大樓 B1', 0, 3, 200, '已租用', NULL, NULL),
('D045', '圖資大樓 B1', 0, 4, 200, '已租用', NULL, NULL),
('D046', '圖資大樓 B1', 0, 5, 200, '已租用', NULL, NULL),
('D047', '圖資大樓 B1', 0, 6, 200, '已租用', NULL, NULL),
('D048', '圖資大樓 B1', 0, 7, 200, '已租用', NULL, NULL),
('D049', '圖資大樓 B1', 1, 0, 200, '可租借', NULL, NULL),
('D050', '圖資大樓 B1', 1, 1, 200, '可租借', NULL, NULL),
('D051', '圖資大樓 B1', 1, 2, 200, '可租借', NULL, NULL),
('D052', '圖資大樓 B1', 1, 3, 200, '已租用', NULL, NULL),
('D053', '圖資大樓 B1', 1, 4, 200, '已租用', NULL, NULL),
('D054', '圖資大樓 B1', 1, 5, 200, '可租借', NULL, NULL),
('D055', '圖資大樓 B1', 1, 6, 200, '可租借', NULL, NULL),
('D056', '圖資大樓 B1', 1, 7, 200, '可租借', NULL, NULL),
('D057', '圖資大樓 B1', 2, 0, 200, '已租用', NULL, NULL),
('D058', '圖資大樓 B1', 2, 1, 200, '可租借', NULL, NULL),
('D059', '圖資大樓 B1', 2, 2, 200, '已租用', NULL, NULL),
('D060', '圖資大樓 B1', 2, 3, 200, '可租借', NULL, NULL),
('D061', '圖資大樓 B1', 2, 4, 200, '可租借', NULL, NULL),
('D062', '圖資大樓 B1', 2, 5, 200, '可租借', NULL, NULL),
('D063', '圖資大樓 B1', 2, 6, 200, '可租借', NULL, NULL),
('D064', '圖資大樓 B1', 2, 7, 200, '可租借', NULL, NULL);

-- --------------------------------------------------------

--
-- 資料表結構 `meetings`
--

CREATE TABLE `meetings` (
  `id` int(11) NOT NULL,
  `title` varchar(80) NOT NULL,
  `description` varchar(500) DEFAULT NULL,
  `host_key` varchar(100) NOT NULL,
  `host_name` varchar(50) NOT NULL,
  `host_role` varchar(10) NOT NULL,
  `start_at` datetime NOT NULL,
  `duration_min` int(11) NOT NULL DEFAULT 60,
  `room_name` varchar(80) NOT NULL,
  `invite_code` varchar(20) NOT NULL,
  `allow_code_join` tinyint(1) NOT NULL DEFAULT 1,
  `status` varchar(10) NOT NULL DEFAULT '排定' COMMENT '排定 / 已取消',
  `created_at` datetime NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='線上會議';

--
-- 傾印資料表的資料 `meetings`
--

INSERT INTO `meetings` (`id`, `title`, `description`, `host_key`, `host_name`, `host_role`, `start_at`, `duration_min`, `room_name`, `invite_code`, `allow_code_join`, `status`, `created_at`) VALUES
(1, '115-1 第 1 次導師輔導工作會報', '研商資管科各班學習預警、缺曠輔導與五專生活常規叮嚀事項', 'teacher:teacher1', '彭賓鈺 老師', '老師', '2026-10-15 14:00:00', 60, '導師工作會報', 'UKN-ADV-1015', 1, '已結束', '2026-10-10 09:00:00'),
(2, '期中學生選課與擋修先修協調會', '針對先修科目不及格衍生之下學期選課擋修因應方案與暑期重補修排課規劃', 'staff:staff1', '周立威 (教務處課務組)', '教職員', '2026-10-28 10:30:00', 90, '選課與擋修協調', 'UKN-CURR-1028', 1, '已結束', '2026-10-20 14:00:00'),
(3, '資管科五專專題進度與競賽線上指導', '五專畢業專題各組進度審查、系統原型展示與全國大專資訊競賽報名輔導', 'teacher:teacher1', '彭賓鈺 老師', '老師', '2026-11-10 15:30:00', 60, '資管專題線上指導', 'UKN-PRJ-1110', 1, '已結束', '2026-11-01 10:00:00'),
(4, '校園生活輔導、宿舍門禁與安全座談會', '住宿生門禁請假規範宣導、夜間點名與自習室資源優化線上諮詢', 'staff:dorm_demo', '宿舍管理員 (生輔組)', '教職員', '2026-11-20 19:00:00', 60, '宿舍生活輔導會', 'UKN-DORM-1120', 1, '排定', '2026-11-12 11:00:00'),
(5, '全校各系數位教材與跨領域教學協調線上會', '討論 Moodle 數位教學平台教材上傳規範與遠距教學評鑑標準', 'admin:admin', '系統總管理員', '管理員', '2026-11-20 19:30:00', 60, '數位教材教學協調', 'UKN-EDU-1120', 1, '排定', '2026-11-15 16:00:00');

-- --------------------------------------------------------

--
-- 資料表結構 `meeting_members`
--

CREATE TABLE `meeting_members` (
  `id` int(11) NOT NULL,
  `meeting_id` int(11) NOT NULL,
  `member_key` varchar(100) NOT NULL,
  `display_name` varchar(50) NOT NULL,
  `source` varchar(10) NOT NULL COMMENT '邀請 / 班級 / 邀請碼',
  `invited_by` varchar(50) DEFAULT NULL,
  `created_at` datetime NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='線上會議成員';

--
-- 傾印資料表的資料 `meeting_members`
--

INSERT INTO `meeting_members` (`id`, `meeting_id`, `member_key`, `display_name`, `source`, `invited_by`, `created_at`) VALUES
(1, 1, 'teacher:teacher1', '彭賓鈺 老師', '邀請', 'teacher1', '2026-10-10 09:00:00'),
(2, 1, 'staff:staff1', '周立威 (教務處)', '邀請', 'teacher1', '2026-10-10 09:05:00'),
(3, 1, 'student:S112001', '王小明 (班代)', '邀請', 'teacher1', '2026-10-10 09:10:00'),
(4, 2, 'staff:staff1', '周立威 (教務處課務組)', '邀請', 'staff1', '2026-10-20 14:00:00'),
(5, 2, 'teacher:teacher1', '彭賓鈺 老師', '邀請', 'staff1', '2026-10-20 14:05:00'),
(6, 2, 'student:S112001', '王小明 (學生代表)', '邀請', 'staff1', '2026-10-20 14:10:00'),
(7, 3, 'teacher:teacher1', '彭賓鈺 老師', '邀請', 'teacher1', '2026-11-01 10:00:00'),
(8, 3, 'student:S112001', '王小明', '邀請', 'teacher1', '2026-11-01 10:05:00'),
(9, 3, 'student:S112002', '李美華', '邀請', 'teacher1', '2026-11-01 10:05:00'),
(10, 4, 'staff:dorm_demo', '宿舍管理員 (生輔組)', '邀請', 'dorm_demo', '2026-11-12 11:00:00'),
(11, 4, 'student:S112001', '王小明 (舍生幹部)', '邀請', 'dorm_demo', '2026-11-12 11:05:00'),
(12, 5, 'admin:admin', '系統總管理員', '邀請', 'admin', '2026-11-15 16:00:00'),
(13, 5, 'teacher:teacher1', '彭賓鈺 老師', '邀請', 'admin', '2026-11-15 16:05:00');

-- --------------------------------------------------------

--
-- 資料表結構 `moodle_links`
--

CREATE TABLE `moodle_links` (
  `student_id` varchar(20) NOT NULL,
  `moodle_username` varchar(100) NOT NULL,
  `moodle_fullname` varchar(100) DEFAULT NULL,
  `token` varchar(255) NOT NULL,
  `linked_at` datetime NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- 傾印資料表的資料 `moodle_links`
--

INSERT INTO `moodle_links` (`student_id`, `moodle_username`, `moodle_fullname`, `token`, `linked_at`) VALUES
('111534117', '111534117', '111534117 張晴茹', '72d61efdbb246f0d7cb7245c7d7bae9e', '2026-09-24 13:03:00');

-- --------------------------------------------------------

--
-- 資料表結構 `notification_log`
--

CREATE TABLE `notification_log` (
  `id` int(11) NOT NULL,
  `student_id` varchar(20) NOT NULL,
  `notify_type` varchar(20) NOT NULL COMMENT 'scholarship 或 early_warning',
  `ref_key` varchar(50) NOT NULL COMMENT '獎學金 id，或 early_warning 的 "等級:學期"',
  `recipient_role` varchar(10) NOT NULL COMMENT 'student 或 parent',
  `sent_at` timestamp NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- 傾印資料表的資料 `notification_log`
--

INSERT INTO `notification_log` (`id`, `student_id`, `notify_type`, `ref_key`, `recipient_role`, `sent_at`) VALUES
(1, 'S112001', 'scholarship', '7', 'student', '2026-10-14 07:41:55'),
(2, 'S112001', 'scholarship', '7', 'parent', '2026-10-14 07:41:55'),
(3, 'S112001', 'early_warning', 'critical:112-2', 'student', '2026-10-14 07:41:55'),
(4, 'S112001', 'early_warning', 'critical:112-2', 'parent', '2026-10-14 07:41:55'),
(5, 'S112002', 'scholarship', '1', 'student', '2026-10-14 07:41:55'),
(6, 'S112002', 'scholarship', '10', 'student', '2026-10-14 07:41:55'),
(7, 'S112003', 'scholarship', '7', 'student', '2026-10-14 07:41:55'),
(8, 'S112003', 'scholarship', '3', 'student', '2026-10-14 07:41:55'),
(9, 'S112004', 'scholarship', '1', 'student', '2026-10-14 07:41:55'),
(10, 'S112004', 'scholarship', '10', 'student', '2026-10-14 07:41:55'),
(11, 'S112005', 'scholarship', '7', 'student', '2026-10-14 07:41:55'),
(12, 'S112005', 'early_warning', 'critical:113-1', 'student', '2026-10-14 07:41:56');

-- --------------------------------------------------------

--
-- 資料表結構 `online_applications`
--

CREATE TABLE `online_applications` (
  `id` int(11) NOT NULL,
  `student_id` varchar(20) NOT NULL,
  `item_id` int(11) NOT NULL COMMENT '對應 checklist_items.item_id',
  `form_code` varchar(60) DEFAULT NULL COMMENT '表單範本代碼，例如 course_withdraw_form',
  `business_name` varchar(200) NOT NULL,
  `fields_json` text NOT NULL COMMENT '學生填的欄位',
  `stages_json` text NOT NULL COMMENT '關卡：送出 → 各簽核 → 完成',
  `current_stage` tinyint(4) NOT NULL DEFAULT 1 COMMENT '目前停在第幾關 (0 = 送出)',
  `status` enum('審核中','已完成','已退回','已撤回') NOT NULL DEFAULT '審核中',
  `history_json` text NOT NULL COMMENT '每一關誰、何時、核准或退回、意見',
  `submitted_at` datetime NOT NULL,
  `updated_at` timestamp NOT NULL DEFAULT current_timestamp() ON UPDATE current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- --------------------------------------------------------

--
-- 資料表結構 `user_seals`
--

CREATE TABLE `user_seals` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `username` varchar(50) NOT NULL COMMENT '對應 users.username',
  `seal_filename` varchar(255) NOT NULL COMMENT '儲存於 data/seals/ 的檔名或路徑',
  `original_filename` varchar(255) DEFAULT '' COMMENT '原始上傳檔名',
  `file_size` int(11) DEFAULT 0 COMMENT '圖檔大小 (bytes)',
  `mime_type` varchar(50) DEFAULT 'image/png' COMMENT '圖檔 MIME 類型',
  `is_active` tinyint(1) NOT NULL DEFAULT 1 COMMENT '是否啟用中 (0=停用, 1=啟用)',
  `created_at` timestamp NOT NULL DEFAULT current_timestamp(),
  `updated_at` timestamp NOT NULL DEFAULT current_timestamp() ON UPDATE current_timestamp(),
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_teacher_seal` (`username`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='教師電子印章與職章檔案對照表';

-- --------------------------------------------------------

--
-- 資料表結構 `report_download_logs`
--

CREATE TABLE `report_download_logs` (
  `id` int(11) NOT NULL,
  `file_id` int(11) NOT NULL,
  `username` varchar(50) DEFAULT NULL,
  `student_id` varchar(20) DEFAULT NULL,
  `role` varchar(10) NOT NULL,
  `result` varchar(10) NOT NULL,
  `downloaded_at` datetime NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='報表與文件庫：下載稽核紀錄';

--
-- 傾印資料表的資料 `report_download_logs`
--

INSERT INTO `report_download_logs` (`id`, `file_id`, `username`, `student_id`, `role`, `result`, `downloaded_at`) VALUES
(1, 1, 'student1', 'S112001', '學生', 'success', '2026-10-22 11:27:58');

-- --------------------------------------------------------

--
-- 資料表結構 `report_favorites`
--

CREATE TABLE `report_favorites` (
  `id` int(11) NOT NULL,
  `file_id` int(11) NOT NULL,
  `user_key` varchar(100) NOT NULL,
  `username` varchar(50) DEFAULT NULL,
  `student_id` varchar(20) DEFAULT NULL,
  `created_at` datetime NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='報表與文件庫：收藏';

--
-- 傾印資料表的資料 `report_favorites`
--

INSERT INTO `report_favorites` (`id`, `file_id`, `user_key`, `username`, `student_id`, `created_at`) VALUES
(1, 1, 'S112001', 'student1', 'S112001', '2026-10-22 11:27:58');

-- --------------------------------------------------------

--
-- 資料表結構 `report_files`
--

CREATE TABLE `report_files` (
  `id` int(11) NOT NULL,
  `title` varchar(100) NOT NULL,
  `category` varchar(50) NOT NULL,
  `description` varchar(500) DEFAULT NULL,
  `file_url` varchar(255) NOT NULL,
  `file_name` varchar(255) NOT NULL,
  `file_type` varchar(20) DEFAULT NULL,
  `allowed_roles` varchar(100) NOT NULL,
  `uploaded_by` varchar(50) NOT NULL,
  `uploaded_by_username` varchar(50) NOT NULL,
  `uploaded_at` datetime NOT NULL,
  `download_count` int(11) NOT NULL DEFAULT 0
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='報表與文件庫：檔案';

--
-- 傾印資料表的資料 `report_files`
--

INSERT INTO `report_files` (`id`, `title`, `category`, `description`, `file_url`, `file_name`, `file_type`, `allowed_roles`, `uploaded_by`, `uploaded_by_username`, `uploaded_at`, `download_count`) VALUES
(1, 'live 測試檔', 'live測試', 'desc', '/uploads/report_20261022_112758_fa916c.pdf', 'demo.pdf', 'pdf', 'all', '周立威 (教務處職員)', 'staff1', '2026-10-22 11:27:58', 1);

-- --------------------------------------------------------

--
-- 資料表結構 `report_view_logs`
--

CREATE TABLE `report_view_logs` (
  `id` int(11) NOT NULL,
  `file_id` int(11) NOT NULL,
  `role` varchar(10) NOT NULL,
  `viewed_at` datetime NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='報表與文件庫：瀏覽紀錄 (不存帳號)';

-- --------------------------------------------------------

--
-- 資料表結構 `room_bookings`
--

CREATE TABLE `room_bookings` (
  `id` int(11) NOT NULL,
  `room_id` varchar(20) NOT NULL,
  `room_name` varchar(50) NOT NULL,
  `date` date NOT NULL,
  `period_start` int(11) NOT NULL,
  `period_end` int(11) NOT NULL,
  `purpose` varchar(80) NOT NULL,
  `people` int(11) NOT NULL DEFAULT 1,
  `applicant` varchar(50) NOT NULL,
  `applicant_key` varchar(100) DEFAULT NULL,
  `contact` varchar(60) DEFAULT NULL,
  `status` varchar(10) NOT NULL DEFAULT '審核中',
  `managed_by` varchar(50) DEFAULT NULL,
  `review_note` varchar(100) DEFAULT NULL,
  `created_at` datetime NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='教室租借';

--
-- 傾印資料表的資料 `room_bookings`
--

INSERT INTO `room_bookings` (`id`, `room_id`, `room_name`, `date`, `period_start`, `period_end`, `purpose`, `people`, `applicant`, `applicant_key`, `contact`, `status`, `managed_by`, `review_note`, `created_at`) VALUES
(1, 'D201', '資圖 D201 討論室', '2026-10-29', 1, 1, 'live 測試', 2, '王小明', 'S112001', '', '已核准', '圖資中心', '', '2026-10-22 11:27:55');

-- --------------------------------------------------------

--
-- 資料表結構 `scholarships`
--

CREATE TABLE `scholarships` (
  `id` int(11) NOT NULL,
  `name` varchar(100) NOT NULL,
  `provider` enum('校內','校外') NOT NULL DEFAULT '校內',
  `amount` int(11) DEFAULT NULL,
  `deadline` date NOT NULL,
  `apply_url` varchar(300) DEFAULT NULL,
  `announcement_url` varchar(300) DEFAULT NULL,
  `description` text DEFAULT NULL,
  `min_grade` tinyint(4) DEFAULT NULL,
  `max_grade` tinyint(4) DEFAULT NULL,
  `departments` varchar(200) DEFAULT NULL COMMENT '適用科系代碼，逗號分隔；NULL 代表全校',
  `min_gpa` decimal(3,2) DEFAULT NULL,
  `min_conduct` decimal(5,2) DEFAULT NULL,
  `identity_required` varchar(100) DEFAULT NULL COMMENT '符合任一身分即可，逗號分隔；NULL 代表不限',
  `no_fail_required` tinyint(1) NOT NULL DEFAULT 0 COMMENT '是否要求前學期無不及格'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- 傾印資料表的資料 `scholarships`
--

INSERT INTO `scholarships` (`id`, `name`, `provider`, `amount`, `deadline`, `apply_url`, `announcement_url`, `description`, `min_grade`, `max_grade`, `departments`, `min_gpa`, `min_conduct`, `identity_required`, `no_fail_required`) VALUES
(1, '書卷獎（學業優異獎學金）', '校內', 5000, '2026-10-15', NULL, 'https://sa.ukn.edu.tw/p/412-1003-4377.php?Lang=zh-tw', '各班前學期學業成績優異者，依排名核發。', 2, 5, NULL, 3.50, 80.00, NULL, 1),
(2, '清寒助學金', '校內', 10000, '2026-09-28', 'https://ec2.ukn.edu.tw/WebRemit/login.aspx', 'https://sa.ukn.edu.tw/p/412-1003-4377.php?Lang=zh-tw', '協助家境清寒學生安心就學，需檢附低收入戶或中低收入戶證明。', NULL, NULL, NULL, NULL, 70.00, '低收入戶,中低收入戶', 0),
(3, '原住民族學生獎助學金', '校外', 15000, '2026-10-31', NULL, 'https://sa.ukn.edu.tw/p/412-1003-4377.php?Lang=zh-tw', '原住民族委員會補助原住民族學生就學。', NULL, NULL, NULL, 2.50, NULL, '原住民', 0),
(4, '身心障礙學生獎助學金', '校外', 12000, '2026-11-15', NULL, 'https://sa.ukn.edu.tw/p/412-1003-4377.php?Lang=zh-tw', '教育部補助持有身心障礙證明之學生。', NULL, NULL, NULL, NULL, NULL, '身心障礙', 0),
(5, '資訊管理科專題研究獎學金', '校內', 8000, '2026-10-05', NULL, 'https://sa.ukn.edu.tw/p/412-1003-4377.php?Lang=zh-tw', '鼓勵高年級學生投入專題研究，需檢附專題計畫書。', 3, 5, 'CS', 3.00, NULL, NULL, 0),
(6, '產學合作企業獎學金', '校外', 20000, '2026-09-30', NULL, 'https://sa.ukn.edu.tw/p/412-1003-4377.php?Lang=zh-tw', '產學合作企業提供資訊管理科學生申請，錄取者可優先參加企業實習。', 1, 5, 'CS', 3.30, 85.00, NULL, 1),
(7, '弱勢學生助學金', '校外', 8000, '2026-10-20', 'https://ec2.ukn.edu.tw/WebRemit/login.aspx', 'https://sa.ukn.edu.tw/p/412-1003-4377.php?Lang=zh-tw', '教育部大專校院弱勢學生助學計畫，符合任一身分即可申請。', NULL, NULL, NULL, NULL, NULL, '低收入戶,中低收入戶,原住民,身心障礙', 0),
(8, '護理科實習獎學金', '校內', 5000, '2026-10-10', NULL, 'https://sa.ukn.edu.tw/p/412-1003-4377.php?Lang=zh-tw', '補助護理科學生臨床實習期間交通與生活支出。', 2, 5, 'NUR', NULL, 80.00, NULL, 0),
(9, '學海飛颺（出國研修）', '校外', 50000, '2026-09-15', NULL, 'https://sa.ukn.edu.tw/p/412-1003-4377.php?Lang=zh-tw', '教育部補助學生赴國外研修一學期。', 2, 5, NULL, 3.00, NULL, NULL, 0),
(10, '品德楷模獎學金', '校內', 3000, '2026-11-30', NULL, 'https://sa.ukn.edu.tw/p/412-1003-4377.php?Lang=zh-tw', '表揚操行表現優良、熱心服務的學生。', NULL, NULL, NULL, 3.00, 88.00, NULL, 1);

-- --------------------------------------------------------

--
-- 資料表結構 `search_feedback`
--

CREATE TABLE `search_feedback` (
  `feedback_id` int(11) NOT NULL,
  `kb_id` int(11) DEFAULT NULL,
  `query_text` varchar(255) NOT NULL,
  `is_helpful` tinyint(1) NOT NULL,
  `comment` text DEFAULT NULL,
  `created_at` timestamp NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- 傾印資料表的資料 `search_feedback`
--

INSERT INTO `search_feedback` (`feedback_id`, `kb_id`, `query_text`, `is_helpful`, `comment`, `created_at`) VALUES
(1, 1, '棄修', 1, '流程很清楚，知道要去課務組了！', '2026-10-05 03:54:00'),
(2, 4, '擋修', 1, '終於知道為什麼不能選資料結構了', '2026-10-05 03:54:00'),
(3, 3, '英文抵免', 1, '感謝提供多益 550 分門檻資訊', '2026-10-05 03:54:00'),
(4, 2, '病假', 0, '希望能直接線上送假單，不想跑流程', '2026-10-05 03:54:00');

-- --------------------------------------------------------

--
-- 資料表結構 `search_logs`
--

CREATE TABLE `search_logs` (
  `id` int(11) NOT NULL,
  `query` varchar(255) NOT NULL,
  `matched` tinyint(1) NOT NULL,
  `created_at` timestamp NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- 傾印資料表的資料 `search_logs`
--

INSERT INTO `search_logs` (`id`, `query`, `matched`, `created_at`) VALUES
(1, '棄修', 1, '2026-10-15 01:22:15'),
(2, '請假', 1, '2026-10-21 14:51:58'),
(3, '12333', 0, '2026-11-03 08:41:45'),
(4, '請假', 1, '2026-11-03 08:42:06'),
(5, '122333', 0, '2026-11-03 08:42:13'),
(6, '獎學金', 0, '2026-11-04 01:14:09'),
(7, '獎學金', 0, '2026-11-04 01:14:10'),
(8, '獎學金', 0, '2026-11-04 01:14:10'),
(9, '獎學金', 0, '2026-11-04 01:14:10'),
(10, '校園地圖', 0, '2026-11-04 01:14:42');

-- --------------------------------------------------------

--
-- 資料表結構 `self_reviews`
--

CREATE TABLE `self_reviews` (
  `id` int(11) NOT NULL,
  `student_id` varchar(20) NOT NULL,
  `semester` varchar(10) NOT NULL COMMENT '學年-學期，例如 115-1',
  `ratings_json` text NOT NULL COMMENT '各項 1-5 分',
  `reflections_json` text NOT NULL COMMENT '文字反思',
  `status` enum('草稿','已完成') NOT NULL DEFAULT '草稿',
  `created_at` timestamp NOT NULL DEFAULT current_timestamp(),
  `updated_at` timestamp NOT NULL DEFAULT current_timestamp() ON UPDATE current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- --------------------------------------------------------

--
-- 資料表結構 `students`
--

CREATE TABLE `students` (
  `student_id` varchar(20) NOT NULL,
  `full_name` varchar(50) NOT NULL,
  `dept_id` varchar(20) NOT NULL,
  `admission_year` int(11) NOT NULL,
  `class_name` varchar(50) NOT NULL,
  `parent_phone` varchar(30) DEFAULT NULL,
  `grade_level` tinyint(4) DEFAULT NULL,
  `gpa` decimal(3,2) DEFAULT NULL,
  `conduct_score` decimal(5,2) DEFAULT NULL,
  `identity_type` varchar(100) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- 傾印資料表的資料 `students`
--

INSERT INTO `students` (`student_id`, `full_name`, `dept_id`, `admission_year`, `class_name`, `parent_phone`, `grade_level`, `gpa`, `conduct_score`, `identity_type`) VALUES
('111534101', '許浩宥', 'CS', 111, '資管五忠', '0968-429-350', 5, 2.14, 91.00, '低收入戶'),
('111534102', '羅宥萱', 'CS', 111, '資管五忠', '0995-670-649', 5, 1.40, 92.00, '中低收入戶'),
('111534103', '楊欣傑', 'CS', 111, '資管五忠', '0928-468-574', 5, 3.30, 83.00, '中低收入戶'),
('111534104', '陳豪思', 'CS', 111, '資管五忠', '0944-296-455', 5, 2.03, 86.00, '身心障礙'),
('111534105', '朱芷冠', 'CS', 111, '資管五忠', '0979-712-969', 5, 3.12, 91.00, '原住民'),
('111534106', '蕭亭均', 'CS', 111, '資管五忠', '0992-785-573', 5, 2.03, 91.00, '新住民子女'),
('111534107', '梁涵妍', 'CS', 111, '資管五忠', '0999-275-477', 5, 1.37, 91.00, NULL),
('111534108', '廖郁建', 'CS', 111, '資管五忠', '0953-599-606', 5, 1.44, 91.00, NULL),
('111534109', '陳瑄穎', 'CS', 111, '資管五忠', '0960-529-876', 5, 1.12, 86.00, NULL),
('111534110', '曾睿浩', 'CS', 111, '資管五忠', '0912-695-384', 5, 0.95, 78.00, NULL),
('111534111', '翁雅豪', 'CS', 111, '資管五忠', '0956-210-533', 5, 1.04, 86.00, NULL),
('111534112', '游宏翰', 'CS', 111, '資管五忠', '0935-659-653', 5, 0.95, 72.00, NULL),
('111534113', '吳詠翰', 'CS', 111, '資管五忠', '0943-627-791', 5, 3.31, 83.00, NULL),
('111534114', '彭建妍', 'CS', 111, '資管五忠', '0932-541-230', 5, 3.47, 85.00, NULL),
('111534115', '魏宇君', 'CS', 111, '資管五忠', '0920-245-899', 5, 3.38, 86.00, NULL),
('111534116', '盧彥穎', 'CS', 111, '資管五忠', '0951-699-364', 5, 3.05, 89.00, NULL),
('111534117', '張晴茹', 'CS', 111, '資管五忠', NULL, 5, 3.50, 85.00, NULL),
('111534118', '吳詠浩', 'CS', 111, '資管五忠', '0955-810-371', 5, 2.01, 92.00, NULL),
('111534119', '邱彤子', 'CS', 111, '資管五忠', '0952-849-663', 5, 1.88, 88.00, NULL),
('111534120', '何品嘉', 'CS', 111, '資管五忠', '0950-594-972', 5, 2.32, 83.00, NULL),
('111534121', '高涵晴', 'CS', 111, '資管五忠', '0981-967-268', 5, 2.21, 90.00, NULL),
('111534122', '徐翔婷', 'CS', 111, '資管五忠', '0987-327-800', 5, 2.20, 84.00, NULL),
('111534123', '魏欣思', 'CS', 111, '資管五忠', '0937-994-430', 5, 2.00, 92.00, NULL),
('111534124', '何涵傑', 'CS', 111, '資管五忠', '0940-855-633', 5, 2.11, 89.00, NULL),
('111534125', '周承妍', 'CS', 111, '資管五忠', '0968-289-957', 5, 2.07, 91.00, NULL),
('111534201', '鄭柏瑄', 'CS', 111, '資管五孝', '0934-374-432', 5, 2.39, 91.00, '中低收入戶'),
('111534202', '羅欣育', 'CS', 111, '資管五孝', '0926-333-876', 5, 1.27, 84.00, NULL),
('111534203', '游瑄語', 'CS', 111, '資管五孝', '0910-929-375', 5, 3.32, 82.00, NULL),
('111534204', '詹翰婷', 'CS', 111, '資管五孝', '0975-877-833', 5, 3.31, 90.00, NULL),
('111534205', '游明宏', 'CS', 111, '資管五孝', '0995-789-214', 5, 1.30, 85.00, NULL),
('111534206', '盧家秉', 'CS', 111, '資管五孝', '0988-772-518', 5, 2.07, 86.00, NULL),
('111534207', '游筱宇', 'CS', 111, '資管五孝', '0969-927-851', 5, 2.01, 89.00, NULL),
('111534208', '魏妤明', 'CS', 111, '資管五孝', '0930-347-849', 5, 2.13, 86.00, NULL),
('111534209', '高詠恩', 'CS', 111, '資管五孝', '0997-801-554', 5, 2.20, 82.00, NULL),
('112534101', '施晴欣', 'CS', 112, '資管四忠', '0971-562-808', 4, 2.14, 85.00, '中低收入戶'),
('112534102', '葉彤婷', 'CS', 112, '資管四忠', '0956-703-842', 4, 1.18, 91.00, NULL),
('112534103', '彭子浩', 'CS', 112, '資管四忠', '0911-789-475', 4, 3.52, 87.00, NULL),
('112534104', '盧誠涵', 'CS', 112, '資管四忠', '0947-533-195', 4, 3.24, 85.00, NULL),
('112534105', '陳建翰', 'CS', 112, '資管四忠', '0968-594-616', 4, 1.12, 87.00, NULL),
('112534106', '簡家傑', 'CS', 112, '資管四忠', '0952-924-290', 4, 1.90, 84.00, NULL),
('112534107', '謝誠晴', 'CS', 112, '資管四忠', '0919-179-691', 4, 1.98, 88.00, NULL),
('112534108', '洪家誠', 'CS', 112, '資管四忠', '0995-399-584', 4, 1.89, 85.00, NULL),
('112534109', '孫嘉傑', 'CS', 112, '資管四忠', '0989-554-151', 4, 2.18, 86.00, NULL),
('113534101', '吳廷萱', 'CS', 113, '資管三忠', '0976-408-626', 3, 2.53, 87.00, '中低收入戶'),
('113534102', '邱均宗', 'CS', 113, '資管三忠', '0923-724-347', 3, 1.01, 91.00, NULL),
('113534103', '吳萱瑄', 'CS', 113, '資管三忠', '0975-943-657', 3, 3.28, 89.00, NULL),
('113534104', '施婷彤', 'CS', 113, '資管三忠', '0934-644-490', 3, 3.62, 86.00, NULL),
('113534105', '葉涵廷', 'CS', 113, '資管三忠', '0948-916-427', 3, 1.13, 84.00, NULL),
('113534106', '王志君', 'CS', 113, '資管三忠', '0911-429-576', 3, 2.10, 84.00, NULL),
('113534107', '孫芷宇', 'CS', 113, '資管三忠', '0987-815-756', 3, 2.24, 90.00, NULL),
('113534108', '盧晴欣', 'CS', 113, '資管三忠', '0983-404-677', 3, 1.79, 91.00, NULL),
('113534109', '顏彥雅', 'CS', 113, '資管三忠', '0915-824-100', 3, 2.35, 82.00, NULL),
('114534101', '戴佳郁', 'CS', 114, '資管二忠', '0956-540-694', 2, 2.57, 92.00, '中低收入戶'),
('114534102', '許語育', 'CS', 114, '資管二忠', '0995-256-544', 2, 0.95, 82.00, NULL),
('114534103', '魏詠涵', 'CS', 114, '資管二忠', '0921-817-118', 2, 3.32, 90.00, NULL),
('114534104', '高涵佳', 'CS', 114, '資管二忠', '0919-823-979', 2, 3.47, 86.00, NULL),
('114534105', '趙誠建', 'CS', 114, '資管二忠', '0972-353-305', 2, 1.08, 88.00, NULL),
('114534106', '周均庭', 'CS', 114, '資管二忠', '0944-331-309', 2, 1.85, 83.00, NULL),
('114534107', '葉宏芷', 'CS', 114, '資管二忠', '0961-977-141', 2, 2.04, 91.00, NULL),
('114534108', '趙承涵', 'CS', 114, '資管二忠', '0930-319-905', 2, 2.14, 89.00, NULL),
('114534109', '蕭品建', 'CS', 114, '資管二忠', '0916-269-484', 2, 2.07, 92.00, NULL),
('115534101', '何宇秉', 'CS', 115, '資管一忠', '0986-956-822', 1, NULL, 84.00, '中低收入戶'),
('115534102', '張宇庭', 'CS', 115, '資管一忠', '0969-801-224', 1, NULL, 92.00, NULL),
('115534103', '游郁浩', 'CS', 115, '資管一忠', '0999-285-842', 1, NULL, 92.00, NULL),
('115534104', '鍾志嘉', 'CS', 115, '資管一忠', '0966-944-710', 1, NULL, 87.00, NULL),
('115534105', '郭均瑄', 'CS', 115, '資管一忠', '0927-887-397', 1, NULL, 86.00, NULL),
('115534106', '許俊豪', 'CS', 115, '資管一忠', '0999-916-348', 1, NULL, 82.00, NULL),
('115534107', '游俊嘉', 'CS', 115, '資管一忠', '0971-872-104', 1, NULL, 87.00, NULL),
('115534108', '施家涵', 'CS', 115, '資管一忠', '0971-715-127', 1, NULL, 87.00, NULL),
('115534109', '盧語晨', 'CS', 115, '資管一忠', '0976-744-832', 1, NULL, 83.00, NULL),
('S112001', '王小明', 'CS', 112, '資管五忠', '0912-345-678', 4, 3.35, 86.00, '中低收入戶'),
('S112002', '李美華', 'CS', 112, '資管五忠', '0922-333-444', 4, 3.62, 88.00, NULL),
('S112003', '張建華', 'NUR', 112, '護理四忠', '0933-555-666', 4, 3.10, 85.00, '原住民'),
('S112004', '陳冠宇', 'CS', 112, '資管五孝', '0955-222-111', 4, 3.85, 90.00, NULL),
('S112005', '林雨潔', 'CS', 112, '資管五忠', '0966-777-888', 4, 3.20, 86.00, '低收入戶');

-- --------------------------------------------------------

--
-- 資料表結構 `student_credits`
--

CREATE TABLE `student_credits` (
  `credit_id` int(11) NOT NULL,
  `student_id` varchar(20) NOT NULL,
  `course_id` varchar(20) NOT NULL,
  `semester` varchar(20) NOT NULL,
  `score` decimal(5,2) DEFAULT NULL,
  `is_passed` tinyint(1) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- 傾印資料表的資料 `student_credits`
--

INSERT INTO `student_credits` (`credit_id`, `student_id`, `course_id`, `semester`, `score`, `is_passed`) VALUES
(1, 'S112001', 'CS101', '112-1', 85.00, 1),
(2, 'S112001', 'CS102', '112-2', 55.00, 0),
(3, 'S112001', 'EN101', '112-1', 78.00, 1),
(4, 'S112001', 'GE101', '112-1', 82.00, 1),
(5, 'S112002', 'CS101', '112-1', 92.50, 1),
(6, 'S112002', 'CS102', '112-2', 88.00, 1),
(7, 'S112002', 'CS201', '113-1', 85.00, 1),
(8, 'S112002', 'EN101', '112-1', 80.00, 1),
(9, 'S112002', 'GE101', '112-1', 90.00, 1),
(10, 'S112004', 'CS101', '112-1', 88.00, 1),
(11, 'S112004', 'CS102', '112-2', 91.00, 1),
(12, 'S112004', 'CS201', '113-1', 84.00, 1),
(13, 'S112004', 'EN101', '112-1', 80.00, 1),
(14, 'S112004', 'CS202', '113-2', 79.00, 1),
(15, 'S112004', 'GE101', '112-1', 86.00, 1),
(16, 'S112005', 'CS101', '112-1', 76.00, 1),
(17, 'S112005', 'CS102', '112-2', 68.00, 1),
(18, 'S112005', 'CS201', '113-1', 48.00, 0),
(19, 'S112005', 'EN101', '112-1', 81.00, 1),
(20, 'S112005', 'GE101', '112-1', 88.00, 1),
(411, '111534117', '5341501', '111-1', 80.00, 1),
(412, '111534117', '5341514', '111-1', 77.00, 1),
(413, '111534117', '5341901', '111-1', 91.00, 1),
(414, '111534117', '5341510', '111-1', 80.00, 1),
(415, '111534117', '5341515', '111-1', 82.00, 1),
(416, '111534117', '5341518', '111-1', 87.00, 1),
(417, '111534117', '5341519', '111-1', 66.00, 1),
(418, '111534117', '5341521', '111-1', 85.00, 1),
(419, '111534117', '5341524', '111-1', 92.00, 1),
(420, '111534117', '5340249', '111-1', 70.00, 1),
(421, '111534117', '5341093', '111-1', 81.00, 1),
(422, '111534117', '5341602', '111-1', 70.00, 1),
(423, '111534117', '5341605', '111-1', 74.00, 1),
(424, '111534117', '5342829', '111-1', 60.00, 1),
(425, '111534117', '5343346', '111-1', 64.00, 1),
(426, '111534117', '5345617', '111-1', 95.00, 1),
(427, '111534117', '5341514B', '111-2', 71.00, 1),
(428, '111534117', '5341901B', '111-2', 76.00, 1),
(429, '111534117', '5341515B', '111-2', 88.00, 1),
(430, '111534117', '5341518B', '111-2', 76.00, 1),
(431, '111534117', '5341519B', '111-2', 60.00, 1),
(432, '111534117', '5341524B', '111-2', 70.00, 1),
(433, '111534117', '5340249B', '111-2', 68.00, 1),
(434, '111534117', '5341046', '111-2', 68.00, 1),
(435, '111534117', '5341093B', '111-2', 61.00, 1),
(436, '111534117', '5341320', '111-2', 60.00, 1),
(437, '111534117', '5341322', '111-2', 81.00, 1),
(438, '111534117', '5341602B', '111-2', 71.00, 1),
(439, '111534117', '5341605B', '111-2', 87.00, 1),
(440, '111534117', '5342829B', '111-2', 60.00, 1),
(441, '111534117', '5343346B', '111-2', 63.00, 1),
(442, '111534117', '5341000', '112-1', 80.00, 1),
(443, '111534117', '5342901', '112-1', 65.00, 1),
(444, '111534117', '5341259', '112-1', 68.00, 1),
(445, '111534117', '5342515', '112-1', 60.00, 1),
(446, '111534117', '5342520', '112-1', 68.00, 1),
(447, '111534117', '5342528', '112-1', 60.00, 1),
(448, '111534117', '5912222', '112-1', 60.00, 1),
(449, '111534117', '5341117', '112-1', 60.00, 1),
(450, '111534117', '5342807', '112-1', 23.00, 0),
(451, '111534117', '5342808', '112-1', 60.00, 1),
(452, '111534117', '5342809', '112-1', 70.00, 1),
(453, '111534117', '5342833', '112-1', 68.00, 1),
(454, '111534117', '5343093', '112-1', 30.00, 0),
(455, '111534117', '5343096', '112-1', 55.00, 0),
(456, '111534117', '5341000B', '112-2', 85.00, 1),
(457, '111534117', '5342901B', '112-2', 82.00, 1),
(458, '111534117', '5342508', '112-2', 55.00, 0),
(459, '111534117', '5342515B', '112-2', 61.00, 1),
(460, '111534117', '5342528B', '112-2', 60.00, 1),
(461, '111534117', '5912222B', '112-2', 60.00, 1),
(462, '111534117', '5915191', '112-2', 65.00, 1),
(463, '111534117', '5341117B', '112-2', 60.00, 1),
(464, '111534117', '5342110', '112-2', 48.00, 0),
(465, '111534117', '5342807B', '112-2', 60.00, 1),
(466, '111534117', '5342808B', '112-2', 50.00, 0),
(467, '111534117', '5342833B', '112-2', 60.00, 1),
(468, '111534117', '5343096B', '112-2', 65.00, 1),
(469, '111534117', '5343901', '113-1', 85.00, 1),
(470, '111534117', '5341393', '113-1', 83.00, 1),
(471, '111534117', '5341506', '113-1', 83.00, 1),
(472, '111534117', '5920088', '113-1', 76.00, 1),
(473, '111534117', '5341045', '113-1', 82.00, 1),
(474, '111534117', '5341332', '113-1', 73.00, 1),
(475, '111534117', '5342090', '113-1', 71.00, 1),
(476, '111534117', '5342831', '113-1', 69.00, 1),
(477, '111534117', '5343113', '113-1', 71.00, 1),
(478, '111534117', '5344110', '113-1', 66.00, 1),
(479, '111534117', '5344219', '113-1', 89.00, 1),
(480, '111534117', '5341030', '113-2', 70.00, 1),
(481, '111534117', '5915424', '113-2', 65.00, 1),
(482, '111534117', '5920088B', '113-2', 80.00, 1),
(483, '111534117', '5341045B', '113-2', 75.00, 1),
(484, '111534117', '5341332B', '113-2', 63.00, 1),
(485, '111534117', '5342090B', '113-2', 87.00, 1),
(486, '111534117', '5343117', '113-2', 80.00, 1),
(487, '111534117', '5343829', '113-2', 86.00, 1),
(488, '111534117', '5344109', '113-2', 83.00, 1),
(489, '111534117', '5344123', '113-2', 75.00, 1),
(490, '111534117', '5343607', '114-1', 77.00, 1),
(491, '111534117', '5344100', '114-1', 86.00, 1),
(492, '111534117', '5344108', '114-1', 72.00, 1),
(493, '111534117', '5125974', '112-2', 81.00, 1),
(494, '111534117', '5344220H', '112-2', 67.00, 1),
(495, '111534117', '5344103H', '113-1', 62.00, 1),
(496, '111534117', '5343211H', '113-2', 92.00, 1),
(497, '111534117', '5343097H', '114-1', 89.00, 1),
(498, '111534117', '5344353H', '114-1', 84.00, 1),
(499, '111534117', '5344356H', '114-1', 84.00, 1),
(500, '111534117', '5344487H', '114-2', 82.00, 1),
(501, '111534117', '5340311', '112-1', 45.00, 0),
(502, '111534117', '5110311', '113-1', 79.00, 1),
(503, '111534117', '5343096', '113-1', 62.00, 1),
(504, '111534117', '5121124', '113-2', 60.00, 1),
(505, '111534117', '5342808B', '113-2', 63.00, 1),
(506, '111534117', '5340310', '114-1', 73.00, 1),
(507, '111534117', '5340312', '114-1', 93.00, 1),
(508, '111534117', '5342807', '114-1', 60.00, 1),
(1313, '114534101', 'CS101', '114-1', 74.80, 1),
(1314, '114534101', 'EN101', '114-1', 85.80, 1),
(1315, '114534101', 'GE101', '114-1', 80.60, 1),
(1316, '114534101', 'CS102', '114-2', 89.50, 1),
(1317, '114534101', 'EN102', '114-2', 72.90, 1),
(1318, '114534102', 'CS101', '114-1', 47.20, 0),
(1319, '114534102', 'EN101', '114-1', 69.70, 1),
(1320, '114534102', 'GE101', '114-1', 64.20, 1),
(1321, '114534102', 'CS102', '114-2', 75.00, 1),
(1322, '114534102', 'EN102', '114-2', 66.60, 1),
(1323, '114534103', 'CS101', '114-1', 95.50, 1),
(1324, '114534103', 'EN101', '114-1', 80.20, 1),
(1325, '114534103', 'GE101', '114-1', 89.20, 1),
(1326, '114534103', 'CS102', '114-2', 85.50, 1),
(1327, '114534103', 'EN102', '114-2', 90.60, 1),
(1328, '114534104', 'CS101', '114-1', 97.20, 1),
(1329, '114534104', 'EN101', '114-1', 87.10, 1),
(1330, '114534104', 'GE101', '114-1', 80.40, 1),
(1331, '114534104', 'CS102', '114-2', 93.20, 1),
(1332, '114534104', 'EN102', '114-2', 90.40, 1),
(1333, '114534105', 'CS101', '114-1', 76.60, 1),
(1334, '114534105', 'EN101', '114-1', 64.10, 1),
(1335, '114534105', 'GE101', '114-1', 71.10, 1),
(1336, '114534105', 'CS102', '114-2', 50.10, 0),
(1337, '114534105', 'EN102', '114-2', 67.10, 1),
(1338, '114534106', 'CS101', '114-1', 81.00, 1),
(1339, '114534106', 'EN101', '114-1', 73.80, 1),
(1340, '114534106', 'GE101', '114-1', 77.70, 1),
(1341, '114534106', 'CS102', '114-2', 63.90, 1),
(1342, '114534106', 'EN102', '114-2', 71.00, 1),
(1343, '114534107', 'CS101', '114-1', 73.10, 1),
(1344, '114534107', 'EN101', '114-1', 73.20, 1),
(1345, '114534107', 'GE101', '114-1', 81.30, 1),
(1346, '114534107', 'CS102', '114-2', 77.90, 1),
(1347, '114534107', 'EN102', '114-2', 71.40, 1),
(1348, '114534108', 'CS101', '114-1', 76.40, 1),
(1349, '114534108', 'EN101', '114-1', 69.50, 1),
(1350, '114534108', 'GE101', '114-1', 82.70, 1),
(1351, '114534108', 'CS102', '114-2', 76.40, 1),
(1352, '114534108', 'EN102', '114-2', 76.80, 1),
(1353, '114534109', 'CS101', '114-1', 74.90, 1),
(1354, '114534109', 'EN101', '114-1', 70.50, 1),
(1355, '114534109', 'GE101', '114-1', 86.10, 1),
(1356, '114534109', 'CS102', '114-2', 77.20, 1),
(1357, '114534109', 'EN102', '114-2', 69.60, 1),
(1358, '113534101', 'CS101', '113-1', 77.40, 1),
(1359, '113534101', 'EN101', '113-1', 84.50, 1),
(1360, '113534101', 'GE101', '113-1', 79.70, 1),
(1361, '113534101', 'CS102', '113-2', 76.70, 1),
(1362, '113534101', 'EN102', '113-2', 74.60, 1),
(1363, '113534101', 'CS201', '114-1', 79.50, 1),
(1364, '113534101', 'GE102', '114-1', 80.50, 1),
(1365, '113534101', 'CS202', '114-2', 81.10, 1),
(1366, '113534101', 'GE103', '114-2', 88.30, 1),
(1367, '113534102', 'CS101', '113-1', 60.30, 1),
(1368, '113534102', 'EN101', '113-1', 73.60, 1),
(1369, '113534102', 'GE101', '113-1', 74.60, 1),
(1370, '113534102', 'CS102', '113-2', 62.30, 1),
(1371, '113534102', 'EN102', '113-2', 63.40, 1),
(1372, '113534102', 'CS201', '114-1', 49.60, 0),
(1373, '113534102', 'GE102', '114-1', 66.20, 1),
(1374, '113534102', 'CS202', '114-2', 70.00, 1),
(1375, '113534102', 'GE103', '114-2', 65.80, 1),
(1376, '113534103', 'CS101', '113-1', 85.40, 1),
(1377, '113534103', 'EN101', '113-1', 88.00, 1),
(1378, '113534103', 'GE101', '113-1', 91.90, 1),
(1379, '113534103', 'CS102', '113-2', 90.40, 1),
(1380, '113534103', 'EN102', '113-2', 90.30, 1),
(1381, '113534103', 'CS201', '114-1', 74.60, 1),
(1382, '113534103', 'GE102', '114-1', 92.40, 1),
(1383, '113534103', 'CS202', '114-2', 86.70, 1),
(1384, '113534103', 'GE103', '114-2', 90.50, 1),
(1385, '113534104', 'CS101', '113-1', 95.40, 1),
(1386, '113534104', 'EN101', '113-1', 91.40, 1),
(1387, '113534104', 'GE101', '113-1', 89.50, 1),
(1388, '113534104', 'CS102', '113-2', 84.30, 1),
(1389, '113534104', 'EN102', '113-2', 86.10, 1),
(1390, '113534104', 'CS201', '114-1', 86.50, 1),
(1391, '113534104', 'GE102', '114-1', 98.10, 1),
(1392, '113534104', 'CS202', '114-2', 99.00, 1),
(1393, '113534104', 'GE103', '114-2', 90.30, 1),
(1394, '113534105', 'CS101', '113-1', 66.00, 1),
(1395, '113534105', 'EN101', '113-1', 63.90, 1),
(1396, '113534105', 'GE101', '113-1', 64.50, 1),
(1397, '113534105', 'CS102', '113-2', 73.80, 1),
(1398, '113534105', 'EN102', '113-2', 74.30, 1),
(1399, '113534105', 'CS201', '114-1', 68.80, 1),
(1400, '113534105', 'GE102', '114-1', 74.30, 1),
(1401, '113534105', 'CS202', '114-2', 38.50, 0),
(1402, '113534105', 'GE103', '114-2', 73.00, 1),
(1403, '113534106', 'CS101', '113-1', 71.20, 1),
(1404, '113534106', 'EN101', '113-1', 79.00, 1),
(1405, '113534106', 'GE101', '113-1', 75.10, 1),
(1406, '113534106', 'CS102', '113-2', 75.60, 1),
(1407, '113534106', 'EN102', '113-2', 82.10, 1),
(1408, '113534106', 'CS201', '114-1', 70.10, 1),
(1409, '113534106', 'GE102', '114-1', 82.80, 1),
(1410, '113534106', 'CS202', '114-2', 76.70, 1),
(1411, '113534106', 'GE103', '114-2', 71.00, 1),
(1412, '113534107', 'CS101', '113-1', 88.10, 1),
(1413, '113534107', 'EN101', '113-1', 80.50, 1),
(1414, '113534107', 'GE101', '113-1', 81.80, 1),
(1415, '113534107', 'CS102', '113-2', 78.90, 1),
(1416, '113534107', 'EN102', '113-2', 78.00, 1),
(1417, '113534107', 'CS201', '114-1', 70.20, 1),
(1418, '113534107', 'GE102', '114-1', 64.50, 1),
(1419, '113534107', 'CS202', '114-2', 74.80, 1),
(1420, '113534107', 'GE103', '114-2', 80.00, 1),
(1421, '113534108', 'CS101', '113-1', 62.20, 1),
(1422, '113534108', 'EN101', '113-1', 75.20, 1),
(1423, '113534108', 'GE101', '113-1', 70.10, 1),
(1424, '113534108', 'CS102', '113-2', 75.30, 1),
(1425, '113534108', 'EN102', '113-2', 71.70, 1),
(1426, '113534108', 'CS201', '114-1', 77.00, 1),
(1427, '113534108', 'GE102', '114-1', 71.00, 1),
(1428, '113534108', 'CS202', '114-2', 77.50, 1),
(1429, '113534108', 'GE103', '114-2', 76.10, 1),
(1430, '113534109', 'CS101', '113-1', 67.00, 1),
(1431, '113534109', 'EN101', '113-1', 88.10, 1),
(1432, '113534109', 'GE101', '113-1', 74.70, 1),
(1433, '113534109', 'CS102', '113-2', 77.30, 1),
(1434, '113534109', 'EN102', '113-2', 71.90, 1),
(1435, '113534109', 'CS201', '114-1', 85.70, 1),
(1436, '113534109', 'GE102', '114-1', 79.40, 1),
(1437, '113534109', 'CS202', '114-2', 83.80, 1),
(1438, '113534109', 'GE103', '114-2', 79.00, 1),
(1439, '112534101', 'CS101', '112-1', 70.30, 1),
(1440, '112534101', 'EN101', '112-1', 65.60, 1),
(1441, '112534101', 'GE101', '112-1', 77.10, 1),
(1442, '112534101', 'CS102', '112-2', 79.90, 1),
(1443, '112534101', 'EN102', '112-2', 77.60, 1),
(1444, '112534101', 'CS201', '113-1', 77.40, 1),
(1445, '112534101', 'GE102', '113-1', 67.30, 1),
(1446, '112534101', 'CS202', '113-2', 75.90, 1),
(1447, '112534101', 'GE103', '113-2', 88.40, 1),
(1448, '112534101', 'CS301', '114-1', 84.40, 1),
(1449, '112534101', 'CS303', '114-1', 81.00, 1),
(1450, '112534101', 'CS302', '114-2', 80.60, 1),
(1451, '112534101', 'CS304', '114-2', 68.10, 1),
(1452, '112534102', 'CS101', '112-1', 63.60, 1),
(1453, '112534102', 'EN101', '112-1', 67.00, 1),
(1454, '112534102', 'GE101', '112-1', 67.10, 1),
(1455, '112534102', 'CS102', '112-2', 75.80, 1),
(1456, '112534102', 'EN102', '112-2', 65.00, 1),
(1457, '112534102', 'CS201', '113-1', 38.80, 0),
(1458, '112534102', 'GE102', '113-1', 66.90, 1),
(1459, '112534102', 'CS202', '113-2', 68.10, 1),
(1460, '112534102', 'GE103', '113-2', 64.00, 1),
(1461, '112534102', 'CS301', '114-1', 74.00, 1),
(1462, '112534102', 'CS303', '114-1', 65.00, 1),
(1463, '112534102', 'CS302', '114-2', 81.40, 1),
(1464, '112534102', 'CS304', '114-2', 71.10, 1),
(1465, '112534103', 'CS101', '112-1', 93.30, 1),
(1466, '112534103', 'EN101', '112-1', 98.00, 1),
(1467, '112534103', 'GE101', '112-1', 99.00, 1),
(1468, '112534103', 'CS102', '112-2', 90.50, 1),
(1469, '112534103', 'EN102', '112-2', 77.70, 1),
(1470, '112534103', 'CS201', '113-1', 81.40, 1),
(1471, '112534103', 'GE102', '113-1', 88.30, 1),
(1472, '112534103', 'CS202', '113-2', 89.10, 1),
(1473, '112534103', 'GE103', '113-2', 94.30, 1),
(1474, '112534103', 'CS301', '114-1', 89.60, 1),
(1475, '112534103', 'CS303', '114-1', 99.00, 1),
(1476, '112534103', 'CS302', '114-2', 91.60, 1),
(1477, '112534103', 'CS304', '114-2', 80.50, 1),
(1478, '112534104', 'CS101', '112-1', 88.50, 1),
(1479, '112534104', 'EN101', '112-1', 83.60, 1),
(1480, '112534104', 'GE101', '112-1', 91.20, 1),
(1481, '112534104', 'CS102', '112-2', 88.00, 1),
(1482, '112534104', 'EN102', '112-2', 81.50, 1),
(1483, '112534104', 'CS201', '113-1', 79.90, 1),
(1484, '112534104', 'GE102', '113-1', 95.00, 1),
(1485, '112534104', 'CS202', '113-2', 85.30, 1),
(1486, '112534104', 'GE103', '113-2', 90.10, 1),
(1487, '112534104', 'CS301', '114-1', 93.80, 1),
(1488, '112534104', 'CS303', '114-1', 81.70, 1),
(1489, '112534104', 'CS302', '114-2', 84.40, 1),
(1490, '112534104', 'CS304', '114-2', 92.90, 1),
(1491, '112534105', 'CS101', '112-1', 67.90, 1),
(1492, '112534105', 'EN101', '112-1', 67.00, 1),
(1493, '112534105', 'GE101', '112-1', 61.80, 1),
(1494, '112534105', 'CS102', '112-2', 64.00, 1),
(1495, '112534105', 'EN102', '112-2', 67.40, 1),
(1496, '112534105', 'CS201', '113-1', 60.00, 1),
(1497, '112534105', 'GE102', '113-1', 76.60, 1),
(1498, '112534105', 'CS202', '113-2', 65.90, 1),
(1499, '112534105', 'GE103', '113-2', 72.10, 1),
(1500, '112534105', 'CS301', '114-1', 66.40, 1),
(1501, '112534105', 'CS303', '114-1', 74.90, 1),
(1502, '112534105', 'CS302', '114-2', 41.20, 0),
(1503, '112534105', 'CS304', '114-2', 75.70, 1),
(1504, '112534106', 'CS101', '112-1', 73.10, 1),
(1505, '112534106', 'EN101', '112-1', 76.80, 1),
(1506, '112534106', 'GE101', '112-1', 67.40, 1),
(1507, '112534106', 'CS102', '112-2', 80.00, 1),
(1508, '112534106', 'EN102', '112-2', 69.90, 1),
(1509, '112534106', 'CS201', '113-1', 80.60, 1),
(1510, '112534106', 'GE102', '113-1', 74.10, 1),
(1511, '112534106', 'CS202', '113-2', 70.50, 1),
(1512, '112534106', 'GE103', '113-2', 77.00, 1),
(1513, '112534106', 'CS301', '114-1', 79.30, 1),
(1514, '112534106', 'CS303', '114-1', 70.90, 1),
(1515, '112534106', 'CS302', '114-2', 61.10, 1),
(1516, '112534106', 'CS304', '114-2', 81.10, 1),
(1517, '112534107', 'CS101', '112-1', 68.50, 1),
(1518, '112534107', 'EN101', '112-1', 79.50, 1),
(1519, '112534107', 'GE101', '112-1', 72.00, 1),
(1520, '112534107', 'CS102', '112-2', 69.80, 1),
(1521, '112534107', 'EN102', '112-2', 74.00, 1),
(1522, '112534107', 'CS201', '113-1', 77.80, 1),
(1523, '112534107', 'GE102', '113-1', 74.90, 1),
(1524, '112534107', 'CS202', '113-2', 66.80, 1),
(1525, '112534107', 'GE103', '113-2', 68.60, 1),
(1526, '112534107', 'CS301', '114-1', 78.30, 1),
(1527, '112534107', 'CS303', '114-1', 75.20, 1),
(1528, '112534107', 'CS302', '114-2', 85.90, 1),
(1529, '112534107', 'CS304', '114-2', 81.20, 1),
(1530, '112534108', 'CS101', '112-1', 73.50, 1),
(1531, '112534108', 'EN101', '112-1', 69.20, 1),
(1532, '112534108', 'GE101', '112-1', 79.80, 1),
(1533, '112534108', 'CS102', '112-2', 77.10, 1),
(1534, '112534108', 'EN102', '112-2', 71.40, 1),
(1535, '112534108', 'CS201', '113-1', 61.00, 1),
(1536, '112534108', 'GE102', '113-1', 71.00, 1),
(1537, '112534108', 'CS202', '113-2', 67.40, 1),
(1538, '112534108', 'GE103', '113-2', 80.40, 1),
(1539, '112534108', 'CS301', '114-1', 76.90, 1),
(1540, '112534108', 'CS303', '114-1', 70.40, 1),
(1541, '112534108', 'CS302', '114-2', 87.00, 1),
(1542, '112534108', 'CS304', '114-2', 75.60, 1),
(1543, '112534109', 'CS101', '112-1', 80.50, 1),
(1544, '112534109', 'EN101', '112-1', 77.70, 1),
(1545, '112534109', 'GE101', '112-1', 78.30, 1),
(1546, '112534109', 'CS102', '112-2', 77.20, 1),
(1547, '112534109', 'EN102', '112-2', 86.00, 1),
(1548, '112534109', 'CS201', '113-1', 85.30, 1),
(1549, '112534109', 'GE102', '113-1', 64.00, 1),
(1550, '112534109', 'CS202', '113-2', 64.80, 1),
(1551, '112534109', 'GE103', '113-2', 72.30, 1),
(1552, '112534109', 'CS301', '114-1', 75.20, 1),
(1553, '112534109', 'CS303', '114-1', 82.80, 1),
(1554, '112534109', 'CS302', '114-2', 77.60, 1),
(1555, '112534109', 'CS304', '114-2', 77.00, 1),
(1556, '111534101', 'CS101', '111-1', 80.00, 1),
(1557, '111534101', 'EN101', '111-1', 71.50, 1),
(1558, '111534101', 'GE101', '111-1', 80.20, 1),
(1559, '111534101', 'CS102', '111-2', 76.20, 1),
(1560, '111534101', 'EN102', '111-2', 75.10, 1),
(1561, '111534101', 'CS201', '112-1', 77.90, 1),
(1562, '111534101', 'GE102', '112-1', 77.60, 1),
(1563, '111534101', 'CS202', '112-2', 73.90, 1),
(1564, '111534101', 'GE103', '112-2', 72.90, 1),
(1565, '111534101', 'CS301', '113-1', 85.10, 1),
(1566, '111534101', 'CS303', '113-1', 66.40, 1),
(1567, '111534101', 'CS302', '113-2', 80.40, 1),
(1568, '111534101', 'CS304', '113-2', 75.80, 1),
(1569, '111534101', 'CS401', '114-1', 76.90, 1),
(1570, '111534101', 'CS305', '114-1', 75.60, 1),
(1571, '111534101', 'CS402', '114-2', 73.40, 1),
(1572, '111534101', 'CS306', '114-2', 80.40, 1),
(1573, '111534102', 'CS101', '111-1', 73.60, 1),
(1574, '111534102', 'EN101', '111-1', 63.10, 1),
(1575, '111534102', 'GE101', '111-1', 70.30, 1),
(1576, '111534102', 'CS102', '111-2', 73.90, 1),
(1577, '111534102', 'EN102', '111-2', 73.80, 1),
(1578, '111534102', 'CS201', '112-1', 67.90, 1),
(1579, '111534102', 'GE102', '112-1', 62.20, 1),
(1580, '111534102', 'CS202', '112-2', 76.80, 1),
(1581, '111534102', 'GE103', '112-2', 63.30, 1),
(1582, '111534102', 'CS301', '113-1', 73.30, 1),
(1583, '111534102', 'CS303', '113-1', 86.50, 1),
(1584, '111534102', 'CS302', '113-2', 64.80, 1),
(1585, '111534102', 'CS304', '113-2', 73.60, 1),
(1586, '111534102', 'CS401', '114-1', 52.30, 0),
(1587, '111534102', 'CS305', '114-1', 65.00, 1),
(1588, '111534102', 'CS402', '114-2', 61.10, 1),
(1589, '111534102', 'CS306', '114-2', 72.10, 1),
(1590, '111534103', 'CS101', '111-1', 95.70, 1),
(1591, '111534103', 'EN101', '111-1', 79.50, 1),
(1592, '111534103', 'GE101', '111-1', 82.70, 1),
(1593, '111534103', 'CS102', '111-2', 86.70, 1),
(1594, '111534103', 'EN102', '111-2', 83.10, 1),
(1595, '111534103', 'CS201', '112-1', 85.70, 1),
(1596, '111534103', 'GE102', '112-1', 86.40, 1),
(1597, '111534103', 'CS202', '112-2', 90.10, 1),
(1598, '111534103', 'GE103', '112-2', 86.90, 1),
(1599, '111534103', 'CS301', '113-1', 87.20, 1),
(1600, '111534103', 'CS303', '113-1', 93.80, 1),
(1601, '111534103', 'CS302', '113-2', 98.70, 1),
(1602, '111534103', 'CS304', '113-2', 82.80, 1),
(1603, '111534103', 'CS401', '114-1', 86.30, 1),
(1604, '111534103', 'CS305', '114-1', 89.30, 1),
(1605, '111534103', 'CS402', '114-2', 86.80, 1),
(1606, '111534103', 'CS306', '114-2', 95.00, 1),
(1607, '111534104', 'CS101', '111-1', 68.90, 1),
(1608, '111534104', 'EN101', '111-1', 77.30, 1),
(1609, '111534104', 'GE101', '111-1', 69.80, 1),
(1610, '111534104', 'CS102', '111-2', 80.40, 1),
(1611, '111534104', 'EN102', '111-2', 72.80, 1),
(1612, '111534104', 'CS201', '112-1', 66.00, 1),
(1613, '111534104', 'GE102', '112-1', 70.90, 1),
(1614, '111534104', 'CS202', '112-2', 65.30, 1),
(1615, '111534104', 'GE103', '112-2', 80.00, 1),
(1616, '111534104', 'CS301', '113-1', 73.80, 1),
(1617, '111534104', 'CS303', '113-1', 72.80, 1),
(1618, '111534104', 'CS302', '113-2', 77.90, 1),
(1619, '111534104', 'CS304', '113-2', 79.80, 1),
(1620, '111534104', 'CS401', '114-1', 83.50, 1),
(1621, '111534104', 'CS305', '114-1', 88.20, 1),
(1622, '111534104', 'CS402', '114-2', 82.90, 1),
(1623, '111534104', 'CS306', '114-2', 70.20, 1),
(1624, '111534105', 'CS101', '111-1', 80.20, 1),
(1625, '111534105', 'EN101', '111-1', 80.20, 1),
(1626, '111534105', 'GE101', '111-1', 84.00, 1),
(1627, '111534105', 'CS102', '111-2', 82.20, 1),
(1628, '111534105', 'EN102', '111-2', 86.20, 1),
(1629, '111534105', 'CS201', '112-1', 89.60, 1),
(1630, '111534105', 'GE102', '112-1', 81.70, 1),
(1631, '111534105', 'CS202', '112-2', 90.60, 1),
(1632, '111534105', 'GE103', '112-2', 84.60, 1),
(1633, '111534105', 'CS301', '113-1', 91.20, 1),
(1634, '111534105', 'CS303', '113-1', 86.20, 1),
(1635, '111534105', 'CS302', '113-2', 79.90, 1),
(1636, '111534105', 'CS304', '113-2', 82.80, 1),
(1637, '111534105', 'CS401', '114-1', 86.80, 1),
(1638, '111534105', 'CS305', '114-1', 91.70, 1),
(1639, '111534105', 'CS402', '114-2', 88.80, 1),
(1640, '111534105', 'CS306', '114-2', 99.00, 1),
(1641, '111534106', 'CS101', '111-1', 65.30, 1),
(1642, '111534106', 'EN101', '111-1', 85.50, 1),
(1643, '111534106', 'GE101', '111-1', 71.50, 1),
(1644, '111534106', 'CS102', '111-2', 82.10, 1),
(1645, '111534106', 'EN102', '111-2', 65.40, 1),
(1646, '111534106', 'CS201', '112-1', 81.10, 1),
(1647, '111534106', 'GE102', '112-1', 70.60, 1),
(1648, '111534106', 'CS202', '112-2', 86.60, 1),
(1649, '111534106', 'GE103', '112-2', 71.00, 1),
(1650, '111534106', 'CS301', '113-1', 80.70, 1),
(1651, '111534106', 'CS303', '113-1', 78.60, 1),
(1652, '111534106', 'CS302', '113-2', 69.40, 1),
(1653, '111534106', 'CS304', '113-2', 66.40, 1),
(1654, '111534106', 'CS401', '114-1', 88.30, 1),
(1655, '111534106', 'CS305', '114-1', 75.40, 1),
(1656, '111534106', 'CS402', '114-2', 74.50, 1),
(1657, '111534106', 'CS306', '114-2', 67.20, 1),
(1658, '111534107', 'CS101', '111-1', 38.70, 0),
(1659, '111534107', 'EN101', '111-1', 71.40, 1),
(1660, '111534107', 'GE101', '111-1', 73.60, 1),
(1661, '111534107', 'CS102', '111-2', 69.10, 1),
(1662, '111534107', 'EN102', '111-2', 68.80, 1),
(1663, '111534107', 'CS201', '112-1', 77.30, 1),
(1664, '111534107', 'GE102', '112-1', 72.80, 1),
(1665, '111534107', 'CS202', '112-2', 66.10, 1),
(1666, '111534107', 'GE103', '112-2', 81.30, 1),
(1667, '111534107', 'CS301', '113-1', 66.20, 1),
(1668, '111534107', 'CS303', '113-1', 76.30, 1),
(1669, '111534107', 'CS302', '113-2', 75.40, 1),
(1670, '111534107', 'CS304', '113-2', 74.70, 1),
(1671, '111534107', 'CS401', '114-1', 61.30, 1),
(1672, '111534107', 'CS305', '114-1', 64.90, 1),
(1673, '111534107', 'CS402', '114-2', 61.00, 1),
(1674, '111534107', 'CS306', '114-2', 68.80, 1),
(1675, '111534108', 'CS101', '111-1', 63.00, 1),
(1676, '111534108', 'EN101', '111-1', 60.30, 1),
(1677, '111534108', 'GE101', '111-1', 65.40, 1),
(1678, '111534108', 'CS102', '111-2', 79.90, 1),
(1679, '111534108', 'EN102', '111-2', 75.10, 1),
(1680, '111534108', 'CS201', '112-1', 69.30, 1),
(1681, '111534108', 'GE102', '112-1', 78.50, 1),
(1682, '111534108', 'CS202', '112-2', 64.10, 1),
(1683, '111534108', 'GE103', '112-2', 68.50, 1),
(1684, '111534108', 'CS301', '113-1', 42.20, 0),
(1685, '111534108', 'CS303', '113-1', 76.60, 1),
(1686, '111534108', 'CS302', '113-2', 74.30, 1),
(1687, '111534108', 'CS304', '113-2', 77.00, 1),
(1688, '111534108', 'CS401', '114-1', 80.70, 1),
(1689, '111534108', 'CS305', '114-1', 68.80, 1),
(1690, '111534108', 'CS402', '114-2', 73.70, 1),
(1691, '111534108', 'CS306', '114-2', 62.10, 1),
(1692, '111534109', 'CS101', '111-1', 67.10, 1),
(1693, '111534109', 'EN101', '111-1', 67.00, 1),
(1694, '111534109', 'GE101', '111-1', 68.70, 1),
(1695, '111534109', 'CS102', '111-2', 36.10, 0),
(1696, '111534109', 'EN102', '111-2', 73.60, 1),
(1697, '111534109', 'CS201', '112-1', 69.90, 1),
(1698, '111534109', 'GE102', '112-1', 66.20, 1),
(1699, '111534109', 'CS202', '112-2', 76.90, 1),
(1700, '111534109', 'GE103', '112-2', 61.30, 1),
(1701, '111534109', 'CS301', '113-1', 61.90, 1),
(1702, '111534109', 'CS303', '113-1', 72.60, 1),
(1703, '111534109', 'CS302', '113-2', 60.30, 1),
(1704, '111534109', 'CS304', '113-2', 68.60, 1),
(1705, '111534109', 'CS401', '114-1', 69.00, 1),
(1706, '111534109', 'CS305', '114-1', 65.70, 1),
(1707, '111534109', 'CS402', '114-2', 67.80, 1),
(1708, '111534109', 'CS306', '114-2', 73.00, 1),
(1709, '111534110', 'CS101', '111-1', 67.20, 1),
(1710, '111534110', 'EN101', '111-1', 72.00, 1),
(1711, '111534110', 'GE101', '111-1', 65.70, 1),
(1712, '111534110', 'CS102', '111-2', 75.20, 1),
(1713, '111534110', 'EN102', '111-2', 73.40, 1),
(1714, '111534110', 'CS201', '112-1', 66.10, 1),
(1715, '111534110', 'GE102', '112-1', 66.80, 1),
(1716, '111534110', 'CS202', '112-2', 63.00, 1),
(1717, '111534110', 'GE103', '112-2', 65.00, 1),
(1718, '111534110', 'CS301', '113-1', 61.10, 1),
(1719, '111534110', 'CS303', '113-1', 60.00, 1),
(1720, '111534110', 'CS302', '113-2', 63.00, 1),
(1721, '111534110', 'CS304', '113-2', 62.00, 1),
(1722, '111534110', 'CS401', '114-1', 64.40, 1),
(1723, '111534110', 'CS305', '114-1', 62.20, 1),
(1724, '111534110', 'CS402', '114-2', 37.00, 0),
(1725, '111534110', 'CS306', '114-2', 72.10, 1),
(1726, '111534111', 'CS101', '111-1', 67.80, 1),
(1727, '111534111', 'EN101', '111-1', 68.70, 1),
(1728, '111534111', 'GE101', '111-1', 66.60, 1),
(1729, '111534111', 'CS102', '111-2', 70.50, 1),
(1730, '111534111', 'EN102', '111-2', 68.80, 1),
(1731, '111534111', 'CS201', '112-1', 62.00, 1),
(1732, '111534111', 'GE102', '112-1', 62.20, 1),
(1733, '111534111', 'CS202', '112-2', 60.00, 1),
(1734, '111534111', 'GE103', '112-2', 71.40, 1),
(1735, '111534111', 'CS301', '113-1', 61.00, 1),
(1736, '111534111', 'CS303', '113-1', 64.50, 1),
(1737, '111534111', 'CS302', '113-2', 77.60, 1),
(1738, '111534111', 'CS304', '113-2', 61.00, 1),
(1739, '111534111', 'CS401', '114-1', 72.30, 1),
(1740, '111534111', 'CS305', '114-1', 68.00, 1),
(1741, '111534111', 'CS402', '114-2', 42.90, 0),
(1742, '111534111', 'CS306', '114-2', 67.10, 1),
(1743, '111534112', 'CS101', '111-1', 65.00, 1),
(1744, '111534112', 'EN101', '111-1', 64.70, 1),
(1745, '111534112', 'GE101', '111-1', 62.00, 1),
(1746, '111534112', 'CS102', '111-2', 70.40, 1),
(1747, '111534112', 'EN102', '111-2', 67.30, 1),
(1748, '111534112', 'CS201', '112-1', 64.70, 1),
(1749, '111534112', 'GE102', '112-1', 69.30, 1),
(1750, '111534112', 'CS202', '112-2', 65.60, 1),
(1751, '111534112', 'GE103', '112-2', 65.80, 1),
(1752, '111534112', 'CS301', '113-1', 74.60, 1),
(1753, '111534112', 'CS303', '113-1', 69.80, 1),
(1754, '111534112', 'CS302', '113-2', 62.00, 1),
(1755, '111534112', 'CS304', '113-2', 62.00, 1),
(1756, '111534112', 'CS401', '114-1', 62.30, 1),
(1757, '111534112', 'CS305', '114-1', 63.00, 1),
(1758, '111534112', 'CS402', '114-2', 45.10, 0),
(1759, '111534112', 'CS306', '114-2', 63.00, 1),
(1760, '111534113', 'CS101', '111-1', 96.70, 1),
(1761, '111534113', 'EN101', '111-1', 91.50, 1),
(1762, '111534113', 'GE101', '111-1', 86.40, 1),
(1763, '111534113', 'CS102', '111-2', 82.20, 1),
(1764, '111534113', 'EN102', '111-2', 93.60, 1),
(1765, '111534113', 'CS201', '112-1', 85.70, 1),
(1766, '111534113', 'GE102', '112-1', 82.30, 1),
(1767, '111534113', 'CS202', '112-2', 88.10, 1),
(1768, '111534113', 'GE103', '112-2', 90.40, 1),
(1769, '111534113', 'CS301', '113-1', 89.90, 1),
(1770, '111534113', 'CS303', '113-1', 90.60, 1),
(1771, '111534113', 'CS302', '113-2', 86.10, 1),
(1772, '111534113', 'CS304', '113-2', 86.20, 1),
(1773, '111534113', 'CS401', '114-1', 89.70, 1),
(1774, '111534113', 'CS305', '114-1', 81.20, 1),
(1775, '111534113', 'CS402', '114-2', 95.90, 1),
(1776, '111534113', 'CS306', '114-2', 82.00, 1),
(1777, '111534114', 'CS101', '111-1', 90.30, 1),
(1778, '111534114', 'EN101', '111-1', 93.40, 1),
(1779, '111534114', 'GE101', '111-1', 96.20, 1),
(1780, '111534114', 'CS102', '111-2', 95.50, 1),
(1781, '111534114', 'EN102', '111-2', 81.00, 1),
(1782, '111534114', 'CS201', '112-1', 93.90, 1),
(1783, '111534114', 'GE102', '112-1', 91.90, 1),
(1784, '111534114', 'CS202', '112-2', 91.10, 1),
(1785, '111534114', 'GE103', '112-2', 85.20, 1),
(1786, '111534114', 'CS301', '113-1', 89.30, 1),
(1787, '111534114', 'CS303', '113-1', 75.50, 1),
(1788, '111534114', 'CS302', '113-2', 90.70, 1),
(1789, '111534114', 'CS304', '113-2', 90.30, 1),
(1790, '111534114', 'CS401', '114-1', 99.00, 1),
(1791, '111534114', 'CS305', '114-1', 87.70, 1),
(1792, '111534114', 'CS402', '114-2', 84.10, 1),
(1793, '111534114', 'CS306', '114-2', 89.10, 1),
(1794, '111534115', 'CS101', '111-1', 94.60, 1),
(1795, '111534115', 'EN101', '111-1', 95.30, 1),
(1796, '111534115', 'GE101', '111-1', 94.90, 1),
(1797, '111534115', 'CS102', '111-2', 88.90, 1),
(1798, '111534115', 'EN102', '111-2', 83.10, 1),
(1799, '111534115', 'CS201', '112-1', 84.80, 1),
(1800, '111534115', 'GE102', '112-1', 88.60, 1),
(1801, '111534115', 'CS202', '112-2', 78.80, 1),
(1802, '111534115', 'GE103', '112-2', 87.40, 1),
(1803, '111534115', 'CS301', '113-1', 90.70, 1),
(1804, '111534115', 'CS303', '113-1', 86.00, 1),
(1805, '111534115', 'CS302', '113-2', 99.00, 1),
(1806, '111534115', 'CS304', '113-2', 86.90, 1),
(1807, '111534115', 'CS401', '114-1', 85.50, 1),
(1808, '111534115', 'CS305', '114-1', 84.70, 1),
(1809, '111534115', 'CS402', '114-2', 83.40, 1),
(1810, '111534115', 'CS306', '114-2', 97.10, 1),
(1811, '111534116', 'CS101', '111-1', 86.20, 1),
(1812, '111534116', 'EN101', '111-1', 87.50, 1),
(1813, '111534116', 'GE101', '111-1', 75.30, 1),
(1814, '111534116', 'CS102', '111-2', 83.50, 1),
(1815, '111534116', 'EN102', '111-2', 84.50, 1),
(1816, '111534116', 'CS201', '112-1', 89.60, 1),
(1817, '111534116', 'GE102', '112-1', 78.80, 1),
(1818, '111534116', 'CS202', '112-2', 85.40, 1),
(1819, '111534116', 'GE103', '112-2', 97.80, 1),
(1820, '111534116', 'CS301', '113-1', 91.60, 1),
(1821, '111534116', 'CS303', '113-1', 81.00, 1),
(1822, '111534116', 'CS302', '113-2', 86.90, 1),
(1823, '111534116', 'CS304', '113-2', 76.70, 1),
(1824, '111534116', 'CS401', '114-1', 89.20, 1),
(1825, '111534116', 'CS305', '114-1', 87.40, 1),
(1826, '111534116', 'CS402', '114-2', 89.90, 1),
(1827, '111534116', 'CS306', '114-2', 81.90, 1),
(1828, '111534118', 'CS101', '111-1', 76.20, 1),
(1829, '111534118', 'EN101', '111-1', 75.60, 1),
(1830, '111534118', 'GE101', '111-1', 78.10, 1),
(1831, '111534118', 'CS102', '111-2', 71.30, 1),
(1832, '111534118', 'EN102', '111-2', 83.20, 1),
(1833, '111534118', 'CS201', '112-1', 78.90, 1),
(1834, '111534118', 'GE102', '112-1', 76.00, 1),
(1835, '111534118', 'CS202', '112-2', 74.70, 1),
(1836, '111534118', 'GE103', '112-2', 71.20, 1),
(1837, '111534118', 'CS301', '113-1', 70.70, 1),
(1838, '111534118', 'CS303', '113-1', 67.20, 1),
(1839, '111534118', 'CS302', '113-2', 84.50, 1),
(1840, '111534118', 'CS304', '113-2', 74.70, 1),
(1841, '111534118', 'CS401', '114-1', 69.20, 1),
(1842, '111534118', 'CS305', '114-1', 65.80, 1),
(1843, '111534118', 'CS402', '114-2', 76.80, 1),
(1844, '111534118', 'CS306', '114-2', 82.40, 1),
(1845, '111534119', 'CS101', '111-1', 77.40, 1),
(1846, '111534119', 'EN101', '111-1', 75.50, 1),
(1847, '111534119', 'GE101', '111-1', 82.70, 1),
(1848, '111534119', 'CS102', '111-2', 67.40, 1),
(1849, '111534119', 'EN102', '111-2', 72.90, 1),
(1850, '111534119', 'CS201', '112-1', 62.70, 1),
(1851, '111534119', 'GE102', '112-1', 72.70, 1),
(1852, '111534119', 'CS202', '112-2', 72.80, 1),
(1853, '111534119', 'GE103', '112-2', 82.20, 1),
(1854, '111534119', 'CS301', '113-1', 77.60, 1),
(1855, '111534119', 'CS303', '113-1', 71.70, 1),
(1856, '111534119', 'CS302', '113-2', 77.60, 1),
(1857, '111534119', 'CS304', '113-2', 75.80, 1),
(1858, '111534119', 'CS401', '114-1', 79.30, 1),
(1859, '111534119', 'CS305', '114-1', 65.70, 1),
(1860, '111534119', 'CS402', '114-2', 69.40, 1),
(1861, '111534119', 'CS306', '114-2', 71.10, 1),
(1862, '111534120', 'CS101', '111-1', 86.30, 1),
(1863, '111534120', 'EN101', '111-1', 83.50, 1),
(1864, '111534120', 'GE101', '111-1', 79.60, 1),
(1865, '111534120', 'CS102', '111-2', 76.10, 1),
(1866, '111534120', 'EN102', '111-2', 79.50, 1),
(1867, '111534120', 'CS201', '112-1', 77.50, 1),
(1868, '111534120', 'GE102', '112-1', 74.60, 1),
(1869, '111534120', 'CS202', '112-2', 83.30, 1),
(1870, '111534120', 'GE103', '112-2', 81.60, 1),
(1871, '111534120', 'CS301', '113-1', 81.50, 1),
(1872, '111534120', 'CS303', '113-1', 70.00, 1),
(1873, '111534120', 'CS302', '113-2', 82.00, 1),
(1874, '111534120', 'CS304', '113-2', 63.70, 1),
(1875, '111534120', 'CS401', '114-1', 77.50, 1),
(1876, '111534120', 'CS305', '114-1', 76.70, 1),
(1877, '111534120', 'CS402', '114-2', 75.90, 1),
(1878, '111534120', 'CS306', '114-2', 79.50, 1),
(1879, '111534121', 'CS101', '111-1', 76.10, 1),
(1880, '111534121', 'EN101', '111-1', 73.30, 1),
(1881, '111534121', 'GE101', '111-1', 86.50, 1),
(1882, '111534121', 'CS102', '111-2', 76.60, 1),
(1883, '111534121', 'EN102', '111-2', 68.60, 1),
(1884, '111534121', 'CS201', '112-1', 83.20, 1),
(1885, '111534121', 'GE102', '112-1', 79.10, 1),
(1886, '111534121', 'CS202', '112-2', 73.00, 1),
(1887, '111534121', 'GE103', '112-2', 71.60, 1),
(1888, '111534121', 'CS301', '113-1', 67.20, 1),
(1889, '111534121', 'CS303', '113-1', 87.40, 1),
(1890, '111534121', 'CS302', '113-2', 69.40, 1),
(1891, '111534121', 'CS304', '113-2', 88.00, 1),
(1892, '111534121', 'CS401', '114-1', 79.30, 1),
(1893, '111534121', 'CS305', '114-1', 76.80, 1),
(1894, '111534121', 'CS402', '114-2', 77.20, 1),
(1895, '111534121', 'CS306', '114-2', 76.70, 1),
(1896, '111534122', 'CS101', '111-1', 80.70, 1),
(1897, '111534122', 'EN101', '111-1', 78.30, 1),
(1898, '111534122', 'GE101', '111-1', 74.70, 1),
(1899, '111534122', 'CS102', '111-2', 75.70, 1),
(1900, '111534122', 'EN102', '111-2', 80.30, 1),
(1901, '111534122', 'CS201', '112-1', 74.60, 1),
(1902, '111534122', 'GE102', '112-1', 71.80, 1),
(1903, '111534122', 'CS202', '112-2', 75.40, 1),
(1904, '111534122', 'GE103', '112-2', 74.90, 1),
(1905, '111534122', 'CS301', '113-1', 82.00, 1),
(1906, '111534122', 'CS303', '113-1', 89.60, 1),
(1907, '111534122', 'CS302', '113-2', 83.60, 1),
(1908, '111534122', 'CS304', '113-2', 81.40, 1),
(1909, '111534122', 'CS401', '114-1', 63.80, 1),
(1910, '111534122', 'CS305', '114-1', 75.70, 1),
(1911, '111534122', 'CS402', '114-2', 63.60, 1),
(1912, '111534122', 'CS306', '114-2', 83.10, 1),
(1913, '111534123', 'CS101', '111-1', 72.70, 1),
(1914, '111534123', 'EN101', '111-1', 80.10, 1),
(1915, '111534123', 'GE101', '111-1', 76.10, 1),
(1916, '111534123', 'CS102', '111-2', 78.90, 1),
(1917, '111534123', 'EN102', '111-2', 70.90, 1),
(1918, '111534123', 'CS201', '112-1', 61.60, 1),
(1919, '111534123', 'GE102', '112-1', 83.30, 1),
(1920, '111534123', 'CS202', '112-2', 81.20, 1),
(1921, '111534123', 'GE103', '112-2', 78.40, 1),
(1922, '111534123', 'CS301', '113-1', 81.30, 1),
(1923, '111534123', 'CS303', '113-1', 74.70, 1),
(1924, '111534123', 'CS302', '113-2', 65.70, 1),
(1925, '111534123', 'CS304', '113-2', 72.80, 1),
(1926, '111534123', 'CS401', '114-1', 76.90, 1),
(1927, '111534123', 'CS305', '114-1', 78.60, 1),
(1928, '111534123', 'CS402', '114-2', 70.30, 1),
(1929, '111534123', 'CS306', '114-2', 71.50, 1),
(1930, '111534124', 'CS101', '111-1', 79.50, 1),
(1931, '111534124', 'EN101', '111-1', 76.90, 1),
(1932, '111534124', 'GE101', '111-1', 83.80, 1),
(1933, '111534124', 'CS102', '111-2', 88.50, 1),
(1934, '111534124', 'EN102', '111-2', 67.50, 1),
(1935, '111534124', 'CS201', '112-1', 78.30, 1),
(1936, '111534124', 'GE102', '112-1', 70.90, 1),
(1937, '111534124', 'CS202', '112-2', 78.50, 1),
(1938, '111534124', 'GE103', '112-2', 75.20, 1),
(1939, '111534124', 'CS301', '113-1', 78.80, 1),
(1940, '111534124', 'CS303', '113-1', 74.80, 1),
(1941, '111534124', 'CS302', '113-2', 76.50, 1),
(1942, '111534124', 'CS304', '113-2', 72.20, 1),
(1943, '111534124', 'CS401', '114-1', 76.70, 1),
(1944, '111534124', 'CS305', '114-1', 74.90, 1),
(1945, '111534124', 'CS402', '114-2', 70.50, 1),
(1946, '111534124', 'CS306', '114-2', 70.70, 1),
(1947, '111534125', 'CS101', '111-1', 86.70, 1),
(1948, '111534125', 'EN101', '111-1', 77.60, 1),
(1949, '111534125', 'GE101', '111-1', 78.90, 1),
(1950, '111534125', 'CS102', '111-2', 73.40, 1),
(1951, '111534125', 'EN102', '111-2', 81.70, 1),
(1952, '111534125', 'CS201', '112-1', 69.80, 1),
(1953, '111534125', 'GE102', '112-1', 80.50, 1),
(1954, '111534125', 'CS202', '112-2', 74.90, 1),
(1955, '111534125', 'GE103', '112-2', 74.10, 1),
(1956, '111534125', 'CS301', '113-1', 83.10, 1),
(1957, '111534125', 'CS303', '113-1', 79.40, 1),
(1958, '111534125', 'CS302', '113-2', 81.70, 1),
(1959, '111534125', 'CS304', '113-2', 71.30, 1),
(1960, '111534125', 'CS401', '114-1', 68.30, 1),
(1961, '111534125', 'CS305', '114-1', 62.00, 1),
(1962, '111534125', 'CS402', '114-2', 70.80, 1),
(1963, '111534125', 'CS306', '114-2', 73.50, 1),
(1964, '111534201', 'CS101', '111-1', 71.30, 1),
(1965, '111534201', 'EN101', '111-1', 81.80, 1),
(1966, '111534201', 'GE101', '111-1', 81.60, 1),
(1967, '111534201', 'CS102', '111-2', 80.40, 1),
(1968, '111534201', 'EN102', '111-2', 81.20, 1),
(1969, '111534201', 'CS201', '112-1', 85.60, 1),
(1970, '111534201', 'GE102', '112-1', 74.20, 1),
(1971, '111534201', 'CS202', '112-2', 78.90, 1),
(1972, '111534201', 'GE103', '112-2', 76.20, 1),
(1973, '111534201', 'CS301', '113-1', 82.30, 1),
(1974, '111534201', 'CS303', '113-1', 82.90, 1),
(1975, '111534201', 'CS302', '113-2', 74.10, 1),
(1976, '111534201', 'CS304', '113-2', 79.10, 1),
(1977, '111534201', 'CS401', '114-1', 74.60, 1),
(1978, '111534201', 'CS305', '114-1', 73.00, 1),
(1979, '111534201', 'CS402', '114-2', 80.40, 1),
(1980, '111534201', 'CS306', '114-2', 83.50, 1),
(1981, '111534202', 'CS101', '111-1', 61.00, 1),
(1982, '111534202', 'EN101', '111-1', 74.20, 1),
(1983, '111534202', 'GE101', '111-1', 61.50, 1),
(1984, '111534202', 'CS102', '111-2', 69.00, 1),
(1985, '111534202', 'EN102', '111-2', 67.60, 1),
(1986, '111534202', 'CS201', '112-1', 76.00, 1),
(1987, '111534202', 'GE102', '112-1', 72.50, 1),
(1988, '111534202', 'CS202', '112-2', 71.40, 1),
(1989, '111534202', 'GE103', '112-2', 63.30, 1),
(1990, '111534202', 'CS301', '113-1', 62.00, 1),
(1991, '111534202', 'CS303', '113-1', 73.90, 1),
(1992, '111534202', 'CS302', '113-2', 73.10, 1),
(1993, '111534202', 'CS304', '113-2', 71.00, 1),
(1994, '111534202', 'CS401', '114-1', 55.30, 0),
(1995, '111534202', 'CS305', '114-1', 65.40, 1),
(1996, '111534202', 'CS402', '114-2', 66.10, 1),
(1997, '111534202', 'CS306', '114-2', 67.90, 1),
(1998, '111534203', 'CS101', '111-1', 90.70, 1),
(1999, '111534203', 'EN101', '111-1', 79.60, 1),
(2000, '111534203', 'GE101', '111-1', 92.60, 1),
(2001, '111534203', 'CS102', '111-2', 84.80, 1),
(2002, '111534203', 'EN102', '111-2', 83.90, 1),
(2003, '111534203', 'CS201', '112-1', 88.00, 1),
(2004, '111534203', 'GE102', '112-1', 86.20, 1),
(2005, '111534203', 'CS202', '112-2', 86.90, 1),
(2006, '111534203', 'GE103', '112-2', 80.40, 1),
(2007, '111534203', 'CS301', '113-1', 86.90, 1),
(2008, '111534203', 'CS303', '113-1', 84.30, 1),
(2009, '111534203', 'CS302', '113-2', 89.80, 1),
(2010, '111534203', 'CS304', '113-2', 84.30, 1),
(2011, '111534203', 'CS401', '114-1', 97.30, 1),
(2012, '111534203', 'CS305', '114-1', 92.90, 1),
(2013, '111534203', 'CS402', '114-2', 99.00, 1),
(2014, '111534203', 'CS306', '114-2', 91.50, 1),
(2015, '111534204', 'CS101', '111-1', 94.90, 1),
(2016, '111534204', 'EN101', '111-1', 92.30, 1),
(2017, '111534204', 'GE101', '111-1', 90.10, 1),
(2018, '111534204', 'CS102', '111-2', 84.60, 1),
(2019, '111534204', 'EN102', '111-2', 90.60, 1),
(2020, '111534204', 'CS201', '112-1', 93.10, 1),
(2021, '111534204', 'GE102', '112-1', 99.00, 1),
(2022, '111534204', 'CS202', '112-2', 84.80, 1),
(2023, '111534204', 'GE103', '112-2', 89.90, 1),
(2024, '111534204', 'CS301', '113-1', 87.10, 1),
(2025, '111534204', 'CS303', '113-1', 79.90, 1),
(2026, '111534204', 'CS302', '113-2', 83.20, 1),
(2027, '111534204', 'CS304', '113-2', 79.60, 1),
(2028, '111534204', 'CS401', '114-1', 92.30, 1),
(2029, '111534204', 'CS305', '114-1', 90.40, 1),
(2030, '111534204', 'CS402', '114-2', 88.40, 1),
(2031, '111534204', 'CS306', '114-2', 77.30, 1),
(2032, '111534205', 'CS101', '111-1', 78.90, 1),
(2033, '111534205', 'EN101', '111-1', 60.50, 1),
(2034, '111534205', 'GE101', '111-1', 73.20, 1),
(2035, '111534205', 'CS102', '111-2', 66.10, 1),
(2036, '111534205', 'EN102', '111-2', 74.30, 1),
(2037, '111534205', 'CS201', '112-1', 72.40, 1),
(2038, '111534205', 'GE102', '112-1', 65.00, 1),
(2039, '111534205', 'CS202', '112-2', 64.00, 1),
(2040, '111534205', 'GE103', '112-2', 72.70, 1),
(2041, '111534205', 'CS301', '113-1', 64.60, 1),
(2042, '111534205', 'CS303', '113-1', 68.20, 1),
(2043, '111534205', 'CS302', '113-2', 67.60, 1),
(2044, '111534205', 'CS304', '113-2', 79.20, 1),
(2045, '111534205', 'CS401', '114-1', 70.00, 1),
(2046, '111534205', 'CS305', '114-1', 67.70, 1),
(2047, '111534205', 'CS402', '114-2', 42.10, 0),
(2048, '111534205', 'CS306', '114-2', 69.30, 1),
(2049, '111534206', 'CS101', '111-1', 81.10, 1),
(2050, '111534206', 'EN101', '111-1', 81.90, 1),
(2051, '111534206', 'GE101', '111-1', 73.70, 1),
(2052, '111534206', 'CS102', '111-2', 69.80, 1),
(2053, '111534206', 'EN102', '111-2', 76.10, 1),
(2054, '111534206', 'CS201', '112-1', 74.20, 1),
(2055, '111534206', 'GE102', '112-1', 74.10, 1),
(2056, '111534206', 'CS202', '112-2', 71.90, 1),
(2057, '111534206', 'GE103', '112-2', 80.30, 1),
(2058, '111534206', 'CS301', '113-1', 72.20, 1),
(2059, '111534206', 'CS303', '113-1', 78.50, 1),
(2060, '111534206', 'CS302', '113-2', 78.60, 1),
(2061, '111534206', 'CS304', '113-2', 71.30, 1),
(2062, '111534206', 'CS401', '114-1', 80.50, 1),
(2063, '111534206', 'CS305', '114-1', 77.90, 1),
(2064, '111534206', 'CS402', '114-2', 76.00, 1),
(2065, '111534206', 'CS306', '114-2', 68.70, 1),
(2066, '111534207', 'CS101', '111-1', 62.80, 1),
(2067, '111534207', 'EN101', '111-1', 73.20, 1),
(2068, '111534207', 'GE101', '111-1', 77.70, 1),
(2069, '111534207', 'CS102', '111-2', 70.20, 1),
(2070, '111534207', 'EN102', '111-2', 85.10, 1),
(2071, '111534207', 'CS201', '112-1', 74.80, 1),
(2072, '111534207', 'GE102', '112-1', 81.30, 1),
(2073, '111534207', 'CS202', '112-2', 76.10, 1),
(2074, '111534207', 'GE103', '112-2', 87.80, 1),
(2075, '111534207', 'CS301', '113-1', 73.70, 1),
(2076, '111534207', 'CS303', '113-1', 73.30, 1),
(2077, '111534207', 'CS302', '113-2', 82.70, 1),
(2078, '111534207', 'CS304', '113-2', 74.80, 1),
(2079, '111534207', 'CS401', '114-1', 73.00, 1),
(2080, '111534207', 'CS305', '114-1', 67.30, 1),
(2081, '111534207', 'CS402', '114-2', 78.70, 1),
(2082, '111534207', 'CS306', '114-2', 63.70, 1),
(2083, '111534208', 'CS101', '111-1', 81.90, 1),
(2084, '111534208', 'EN101', '111-1', 79.70, 1),
(2085, '111534208', 'GE101', '111-1', 86.10, 1),
(2086, '111534208', 'CS102', '111-2', 75.20, 1),
(2087, '111534208', 'EN102', '111-2', 81.80, 1),
(2088, '111534208', 'CS201', '112-1', 67.20, 1),
(2089, '111534208', 'GE102', '112-1', 70.10, 1),
(2090, '111534208', 'CS202', '112-2', 72.30, 1),
(2091, '111534208', 'GE103', '112-2', 68.10, 1),
(2092, '111534208', 'CS301', '113-1', 74.20, 1),
(2093, '111534208', 'CS303', '113-1', 84.80, 1),
(2094, '111534208', 'CS302', '113-2', 80.60, 1),
(2095, '111534208', 'CS304', '113-2', 77.70, 1),
(2096, '111534208', 'CS401', '114-1', 79.30, 1),
(2097, '111534208', 'CS305', '114-1', 71.20, 1),
(2098, '111534208', 'CS402', '114-2', 71.70, 1),
(2099, '111534208', 'CS306', '114-2', 74.50, 1),
(2100, '111534209', 'CS101', '111-1', 69.40, 1),
(2101, '111534209', 'EN101', '111-1', 78.20, 1),
(2102, '111534209', 'GE101', '111-1', 83.20, 1),
(2103, '111534209', 'CS102', '111-2', 82.10, 1),
(2104, '111534209', 'EN102', '111-2', 86.40, 1),
(2105, '111534209', 'CS201', '112-1', 81.10, 1),
(2106, '111534209', 'GE102', '112-1', 77.70, 1),
(2107, '111534209', 'CS202', '112-2', 66.00, 1),
(2108, '111534209', 'GE103', '112-2', 77.00, 1),
(2109, '111534209', 'CS301', '113-1', 74.10, 1),
(2110, '111534209', 'CS303', '113-1', 71.90, 1),
(2111, '111534209', 'CS302', '113-2', 86.70, 1),
(2112, '111534209', 'CS304', '113-2', 73.50, 1),
(2113, '111534209', 'CS401', '114-1', 78.40, 1),
(2114, '111534209', 'CS305', '114-1', 73.00, 1),
(2115, '111534209', 'CS402', '114-2', 66.80, 1),
(2116, '111534209', 'CS306', '114-2', 83.70, 1);

-- --------------------------------------------------------

--
-- 資料表結構 `student_privacy_settings`
--

CREATE TABLE `student_privacy_settings` (
  `setting_id` int(11) NOT NULL,
  `student_id` varchar(20) NOT NULL,
  `parent_alert_consent` tinyint(1) NOT NULL DEFAULT 1,
  `advisor_alert_consent` tinyint(1) NOT NULL DEFAULT 1,
  `updated_at` timestamp NOT NULL DEFAULT current_timestamp() ON UPDATE current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- 傾印資料表的資料 `student_privacy_settings`
--

INSERT INTO `student_privacy_settings` (`setting_id`, `student_id`, `parent_alert_consent`, `advisor_alert_consent`, `updated_at`) VALUES
(1, 'S112001', 1, 1, '2026-10-05 03:54:00'),
(2, 'S112002', 0, 1, '2026-10-05 03:54:00'),
(3, 'S112004', 1, 1, '2026-10-05 03:54:00');

-- --------------------------------------------------------

--
-- 資料表結構 `student_records`
--

CREATE TABLE `student_records` (
  `record_id` int(11) NOT NULL,
  `student_id` varchar(20) NOT NULL,
  `kind` enum('獎懲','幹部') NOT NULL COMMENT '獎懲 或 幹部',
  `item` varchar(20) NOT NULL COMMENT '獎懲：嘉獎、小功、大功、申誡、小過、大過；幹部：班長、課程小老師…',
  `count` tinyint(4) NOT NULL DEFAULT 1 COMMENT '獎懲次數，例如嘉獎 2 次；幹部固定 1',
  `reason` varchar(200) DEFAULT NULL COMMENT '獎懲事由；小老師填負責的科目',
  `semester` varchar(10) NOT NULL COMMENT '學期，例如 115-1',
  `record_date` date DEFAULT NULL COMMENT '核定或擔任日期',
  `created_at` timestamp NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='學生表現紀錄：獎懲與幹部 (T18)';

--
-- 傾印資料表的資料 `student_records`
--

INSERT INTO `student_records` (`record_id`, `student_id`, `kind`, `item`, `count`, `reason`, `semester`, `record_date`, `created_at`) VALUES
(1, '115534103', '獎懲', '嘉獎', 1, '參加校內程式設計競賽獲得第三名，為校爭光', '115-1', '2026-09-19', '2026-10-14 06:27:40'),
(2, '115534104', '獎懲', '嘉獎', 1, '協助校慶活動', '115-1', '2026-10-05', '2026-10-14 06:27:40'),
(3, '115534107', '獎懲', '嘉獎', 1, '參加校內程式設計競賽獲得第三名，為校爭光', '115-1', '2026-09-26', '2026-10-14 06:27:40'),
(4, '115534109', '獎懲', '嘉獎', 1, '參加校內程式設計競賽獲得第三名，為校爭光', '115-1', '2026-10-04', '2026-10-14 06:27:40'),
(5, '115534104', '幹部', '班長', 1, NULL, '115-1', '2026-09-14', '2026-10-14 06:27:40'),
(6, '115534103', '幹部', '副班長', 1, NULL, '115-1', '2026-09-14', '2026-10-14 06:27:40'),
(7, '115534107', '幹部', '學藝股長', 1, NULL, '115-1', '2026-09-14', '2026-10-14 06:27:40'),
(8, '115534108', '幹部', '總務股長', 1, NULL, '115-1', '2026-09-14', '2026-10-14 06:27:40'),
(9, '115534101', '幹部', '風紀股長', 1, NULL, '115-1', '2026-09-14', '2026-10-14 06:27:40'),
(10, '115534106', '幹部', '衛生股長', 1, NULL, '115-1', '2026-09-14', '2026-10-14 06:27:40'),
(11, '115534105', '幹部', '康樂股長', 1, NULL, '115-1', '2026-09-14', '2026-10-14 06:27:40'),
(12, '115534109', '幹部', '資訊股長', 1, NULL, '115-1', '2026-09-14', '2026-10-14 06:27:40'),
(13, '115534104', '幹部', '課程小老師', 1, '計算機概論', '115-1', '2026-09-14', '2026-10-14 06:27:40'),
(14, '115534101', '幹部', '課程小老師', 1, '基礎英文(一)', '115-1', '2026-09-14', '2026-10-14 06:27:40'),
(15, '115534107', '幹部', '課程小老師', 1, '大學之道與校園倫理', '115-1', '2026-09-14', '2026-10-14 06:27:40'),
(16, '114534101', '獎懲', '嘉獎', 1, '參加校內程式設計競賽獲得第三名，為校爭光', '114-2', '2026-04-12', '2026-10-14 06:27:40'),
(17, '114534103', '獎懲', '嘉獎', 1, '熱心公務', '114-2', '2026-06-03', '2026-10-14 06:27:40'),
(18, '114534104', '獎懲', '嘉獎', 1, '熱心公務', '114-2', '2026-03-01', '2026-10-14 06:27:40'),
(19, '114534105', '獎懲', '小功', 1, '參加全國技藝競賽 資訊技術類獲得第一名，為校爭光', '114-2', '2026-04-04', '2026-10-14 06:27:40'),
(20, '114534106', '獎懲', '嘉獎', 1, '拾金不昧', '114-2', '2026-03-23', '2026-10-14 06:27:40'),
(21, '114534101', '幹部', '班長', 1, NULL, '115-1', '2026-09-14', '2026-10-14 06:27:40'),
(22, '114534105', '幹部', '副班長', 1, NULL, '115-1', '2026-09-14', '2026-10-14 06:27:40'),
(23, '114534107', '幹部', '學藝股長', 1, NULL, '115-1', '2026-09-14', '2026-10-14 06:27:40'),
(24, '114534109', '幹部', '總務股長', 1, NULL, '115-1', '2026-09-14', '2026-10-14 06:27:40'),
(25, '114534106', '幹部', '風紀股長', 1, NULL, '115-1', '2026-09-14', '2026-10-14 06:27:40'),
(26, '114534103', '幹部', '衛生股長', 1, NULL, '115-1', '2026-09-14', '2026-10-14 06:27:40'),
(27, '114534104', '幹部', '康樂股長', 1, NULL, '115-1', '2026-09-14', '2026-10-14 06:27:40'),
(28, '114534108', '幹部', '資訊股長', 1, NULL, '115-1', '2026-09-14', '2026-10-14 06:27:40'),
(29, '114534103', '幹部', '課程小老師', 1, '資料結構', '115-1', '2026-09-14', '2026-10-14 06:27:40'),
(30, '114534101', '幹部', '課程小老師', 1, '跨領域思維與創新科技', '115-1', '2026-09-14', '2026-10-14 06:27:40'),
(31, '114534103', '幹部', '班長', 1, NULL, '114-2', '2026-02-23', '2026-10-14 06:27:40'),
(32, '114534103', '獎懲', '嘉獎', 1, '擔任班長認真負責', '114-2', '2026-06-19', '2026-10-14 06:27:40'),
(33, '114534105', '幹部', '副班長', 1, NULL, '114-2', '2026-02-23', '2026-10-14 06:27:40'),
(34, '114534105', '獎懲', '嘉獎', 2, '擔任副班長認真負責', '114-2', '2026-06-19', '2026-10-14 06:27:40'),
(35, '114534107', '幹部', '學藝股長', 1, NULL, '114-2', '2026-02-23', '2026-10-14 06:27:40'),
(36, '114534107', '獎懲', '嘉獎', 2, '擔任學藝股長認真負責', '114-2', '2026-06-19', '2026-10-14 06:27:40'),
(37, '114534106', '幹部', '總務股長', 1, NULL, '114-2', '2026-02-23', '2026-10-14 06:27:40'),
(38, '114534106', '獎懲', '嘉獎', 1, '擔任總務股長認真負責', '114-2', '2026-06-19', '2026-10-14 06:27:40'),
(39, '113534102', '獎懲', '嘉獎', 1, '參加校內英文單字比賽獲得第二名，為校爭光', '114-2', '2026-04-11', '2026-10-14 06:27:40'),
(40, '113534103', '獎懲', '嘉獎', 1, '參加校內程式設計競賽獲得第二名，為校爭光', '113-1', '2024-09-22', '2026-10-14 06:27:40'),
(41, '113534103', '獎懲', '嘉獎', 1, '擔任志工服務認真', '113-1', '2024-10-16', '2026-10-14 06:27:40'),
(42, '113534106', '獎懲', '小功', 1, '參加全國技藝競賽 資訊技術類獲得第一名，為校爭光', '113-2', '2025-05-13', '2026-10-14 06:27:40'),
(43, '113534106', '獎懲', '嘉獎', 1, '參加校內英文單字比賽獲得第二名，為校爭光', '113-2', '2025-04-17', '2026-10-14 06:27:40'),
(44, '113534107', '獎懲', '嘉獎', 1, '拾金不昧', '114-2', '2026-04-12', '2026-10-14 06:27:40'),
(45, '113534107', '獎懲', '申誡', 1, '未依規定時間繳交班級資料', '113-2', '2025-06-04', '2026-10-14 06:27:40'),
(46, '113534108', '獎懲', '嘉獎', 1, '拾金不昧', '113-1', '2024-10-10', '2026-10-14 06:27:40'),
(47, '113534109', '獎懲', '嘉獎', 1, '拾金不昧', '113-2', '2025-05-05', '2026-10-14 06:27:40'),
(48, '113534107', '幹部', '班長', 1, NULL, '115-1', '2026-09-14', '2026-10-14 06:27:40'),
(49, '113534106', '幹部', '副班長', 1, NULL, '115-1', '2026-09-14', '2026-10-14 06:27:40'),
(50, '113534101', '幹部', '學藝股長', 1, NULL, '115-1', '2026-09-14', '2026-10-14 06:27:40'),
(51, '113534105', '幹部', '總務股長', 1, NULL, '115-1', '2026-09-14', '2026-10-14 06:27:40'),
(52, '113534108', '幹部', '風紀股長', 1, NULL, '115-1', '2026-09-14', '2026-10-14 06:27:40'),
(53, '113534104', '幹部', '衛生股長', 1, NULL, '115-1', '2026-09-14', '2026-10-14 06:27:40'),
(54, '113534109', '幹部', '康樂股長', 1, NULL, '115-1', '2026-09-14', '2026-10-14 06:27:40'),
(55, '113534103', '幹部', '資訊股長', 1, NULL, '115-1', '2026-09-14', '2026-10-14 06:27:40'),
(56, '113534103', '幹部', '課程小老師', 1, '演算法分析', '115-1', '2026-09-14', '2026-10-14 06:27:40'),
(57, '113534109', '幹部', '課程小老師', 1, '網頁前後端開發實務', '115-1', '2026-09-14', '2026-10-14 06:27:40'),
(58, '113534105', '幹部', '班長', 1, NULL, '114-2', '2026-02-23', '2026-10-14 06:27:40'),
(59, '113534105', '獎懲', '嘉獎', 2, '擔任班長認真負責', '114-2', '2026-06-19', '2026-10-14 06:27:40'),
(60, '113534103', '幹部', '副班長', 1, NULL, '114-2', '2026-02-23', '2026-10-14 06:27:40'),
(61, '113534103', '獎懲', '嘉獎', 1, '擔任副班長認真負責', '114-2', '2026-06-19', '2026-10-14 06:27:40'),
(62, '113534107', '幹部', '學藝股長', 1, NULL, '114-2', '2026-02-23', '2026-10-14 06:27:40'),
(63, '113534107', '獎懲', '嘉獎', 1, '擔任學藝股長認真負責', '114-2', '2026-06-19', '2026-10-14 06:27:40'),
(64, '113534109', '幹部', '總務股長', 1, NULL, '114-2', '2026-02-23', '2026-10-14 06:27:40'),
(65, '113534109', '獎懲', '嘉獎', 1, '擔任總務股長認真負責', '114-2', '2026-06-19', '2026-10-14 06:27:40'),
(66, '112534102', '獎懲', '嘉獎', 1, '擔任志工服務認真', '113-2', '2025-05-26', '2026-10-14 06:27:40'),
(67, '112534103', '獎懲', '嘉獎', 1, '拾金不昧', '113-2', '2025-06-02', '2026-10-14 06:27:40'),
(68, '112534104', '獎懲', '申誡', 1, '服儀不整經勸導未改善', '114-1', '2025-12-28', '2026-10-14 06:27:40'),
(69, '112534105', '獎懲', '申誡', 1, '未依規定時間繳交班級資料', '114-1', '2025-11-01', '2026-10-14 06:27:40'),
(70, '112534106', '獎懲', '小功', 1, '參加全國大專校院資訊應用服務創新競賽獲得第三名，為校爭光', '114-2', '2026-03-31', '2026-10-14 06:27:40'),
(71, '112534106', '獎懲', '嘉獎', 1, '拾金不昧', '112-2', '2024-05-12', '2026-10-14 06:27:40'),
(72, '112534104', '幹部', '班長', 1, NULL, '115-1', '2026-09-14', '2026-10-14 06:27:40'),
(73, '112534108', '幹部', '副班長', 1, NULL, '115-1', '2026-09-14', '2026-10-14 06:27:40'),
(74, '112534106', '幹部', '學藝股長', 1, NULL, '115-1', '2026-09-14', '2026-10-14 06:27:40'),
(75, '112534109', '幹部', '總務股長', 1, NULL, '115-1', '2026-09-14', '2026-10-14 06:27:40'),
(76, '112534103', '幹部', '風紀股長', 1, NULL, '115-1', '2026-09-14', '2026-10-14 06:27:40'),
(77, '112534101', '幹部', '衛生股長', 1, NULL, '115-1', '2026-09-14', '2026-10-14 06:27:40'),
(78, '112534107', '幹部', '康樂股長', 1, NULL, '115-1', '2026-09-14', '2026-10-14 06:27:40'),
(79, '112534105', '幹部', '資訊股長', 1, NULL, '115-1', '2026-09-14', '2026-10-14 06:27:40'),
(80, '112534101', '幹部', '課程小老師', 1, '資料庫系統概論', '115-1', '2026-09-14', '2026-10-14 06:27:40'),
(81, '112534103', '幹部', '課程小老師', 1, '雲端運算與虛擬化', '115-1', '2026-09-14', '2026-10-14 06:27:40'),
(82, '112534103', '幹部', '班長', 1, NULL, '114-2', '2026-02-23', '2026-10-14 06:27:40'),
(83, '112534103', '獎懲', '嘉獎', 1, '擔任班長認真負責', '114-2', '2026-06-19', '2026-10-14 06:27:40'),
(84, '112534101', '幹部', '副班長', 1, NULL, '114-2', '2026-02-23', '2026-10-14 06:27:40'),
(85, '112534101', '獎懲', '嘉獎', 1, '擔任副班長認真負責', '114-2', '2026-06-19', '2026-10-14 06:27:40'),
(86, '112534106', '幹部', '學藝股長', 1, NULL, '114-2', '2026-02-23', '2026-10-14 06:27:40'),
(87, '112534106', '獎懲', '嘉獎', 2, '擔任學藝股長認真負責', '114-2', '2026-06-19', '2026-10-14 06:27:40'),
(88, '112534107', '幹部', '總務股長', 1, NULL, '114-2', '2026-02-23', '2026-10-14 06:27:40'),
(89, '112534107', '獎懲', '嘉獎', 1, '擔任總務股長認真負責', '114-2', '2026-06-19', '2026-10-14 06:27:40'),
(90, '111534101', '獎懲', '嘉獎', 1, '熱心公務', '114-1', '2025-10-27', '2026-10-14 06:27:40'),
(91, '111534103', '獎懲', '小功', 1, '參加全國大專校院資訊應用服務創新競賽獲得第一名，為校爭光', '112-1', '2023-12-31', '2026-10-14 06:27:40'),
(92, '111534103', '獎懲', '嘉獎', 1, '參加校內英文單字比賽獲得第三名，為校爭光', '113-1', '2024-11-26', '2026-10-14 06:27:40'),
(93, '111534105', '獎懲', '嘉獎', 2, '參加校內英文單字比賽獲得第一名，為校爭光', '111-2', '2023-03-22', '2026-10-14 06:27:40'),
(94, '111534106', '獎懲', '小功', 1, '參加全國大專校院資訊應用服務創新競賽獲得第一名，為校爭光', '111-1', '2022-11-04', '2026-10-14 06:27:40'),
(95, '111534107', '獎懲', '嘉獎', 1, '參加校內英文單字比賽獲得第二名，為校爭光', '114-2', '2026-05-13', '2026-10-14 06:27:40'),
(96, '111534110', '獎懲', '申誡', 1, '無故曠課累計達規定節數', '115-1', '2026-10-08', '2026-10-14 06:27:40'),
(97, '111534112', '獎懲', '小過', 2, '無故曠課累計達規定節數', '115-1', '2026-10-08', '2026-10-14 06:27:40'),
(98, '111534113', '獎懲', '嘉獎', 1, '參加校內簡報競賽獲得第二名，為校爭光', '112-2', '2024-03-11', '2026-10-14 06:27:40'),
(99, '111534114', '獎懲', '嘉獎', 1, '參加校內簡報競賽獲得第二名，為校爭光', '111-1', '2022-09-18', '2026-10-14 06:27:40'),
(100, '111534114', '獎懲', '嘉獎', 1, '協助新生訓練', '111-2', '2023-03-27', '2026-10-14 06:27:40'),
(101, '111534115', '獎懲', '嘉獎', 1, '參加校內簡報競賽獲得第三名，為校爭光', '114-1', '2025-12-03', '2026-10-14 06:27:40'),
(102, '111534115', '獎懲', '小功', 1, '參加全國大專校院資訊應用服務創新競賽獲得第一名，為校爭光', '113-1', '2024-11-17', '2026-10-14 06:27:40'),
(103, '111534115', '獎懲', '申誡', 1, '服儀不整經勸導未改善', '112-2', '2024-03-15', '2026-10-14 06:27:40'),
(104, '111534116', '獎懲', '小功', 1, '參加全國大專校院資訊應用服務創新競賽獲得第二名，為校爭光', '114-2', '2026-03-14', '2026-10-14 06:27:40'),
(105, '111534120', '獎懲', '嘉獎', 1, '擔任志工服務認真', '114-1', '2025-11-17', '2026-10-14 06:27:40'),
(106, '111534121', '獎懲', '嘉獎', 1, '參加校內簡報競賽獲得第二名，為校爭光', '111-2', '2023-03-25', '2026-10-14 06:27:40'),
(107, '111534121', '獎懲', '嘉獎', 1, '熱心公務', '114-2', '2026-04-25', '2026-10-14 06:27:40'),
(108, '111534122', '獎懲', '嘉獎', 1, '熱心公務', '112-2', '2024-04-03', '2026-10-14 06:27:40'),
(109, '111534109', '幹部', '班長', 1, NULL, '115-1', '2026-09-14', '2026-10-14 06:27:40'),
(110, '111534124', '幹部', '副班長', 1, NULL, '115-1', '2026-09-14', '2026-10-14 06:27:40'),
(111, '111534122', '幹部', '學藝股長', 1, NULL, '115-1', '2026-09-14', '2026-10-14 06:27:40'),
(112, '111534118', '幹部', '總務股長', 1, NULL, '115-1', '2026-09-14', '2026-10-14 06:27:40'),
(113, '111534116', '幹部', '風紀股長', 1, NULL, '115-1', '2026-09-14', '2026-10-14 06:27:40'),
(114, '111534121', '幹部', '衛生股長', 1, NULL, '115-1', '2026-09-14', '2026-10-14 06:27:40'),
(115, '111534106', '幹部', '康樂股長', 1, NULL, '115-1', '2026-09-14', '2026-10-14 06:27:40'),
(116, '111534123', '幹部', '資訊股長', 1, NULL, '115-1', '2026-09-14', '2026-10-14 06:27:40'),
(117, '111534122', '幹部', '課程小老師', 1, '資料庫系統概論', '115-1', '2026-09-14', '2026-10-14 06:27:40'),
(118, '111534106', '幹部', '課程小老師', 1, '物件導向程式設計', '115-1', '2026-09-14', '2026-10-14 06:27:40'),
(119, '111534123', '幹部', '課程小老師', 1, '基礎英文(二)', '115-1', '2026-09-14', '2026-10-14 06:27:40'),
(120, '111534119', '幹部', '課程小老師', 1, '跨領域思維與創新科技', '115-1', '2026-09-14', '2026-10-14 06:27:40'),
(121, '111534106', '幹部', '班長', 1, NULL, '114-2', '2026-02-23', '2026-10-14 06:27:40'),
(122, '111534106', '獎懲', '嘉獎', 1, '擔任班長認真負責', '114-2', '2026-06-19', '2026-10-14 06:27:40'),
(123, '111534124', '幹部', '副班長', 1, NULL, '114-2', '2026-02-23', '2026-10-14 06:27:40'),
(124, '111534124', '獎懲', '嘉獎', 1, '擔任副班長認真負責', '114-2', '2026-06-19', '2026-10-14 06:27:40'),
(125, '111534115', '幹部', '學藝股長', 1, NULL, '114-2', '2026-02-23', '2026-10-14 06:27:40'),
(126, '111534115', '獎懲', '嘉獎', 1, '擔任學藝股長認真負責', '114-2', '2026-06-19', '2026-10-14 06:27:40'),
(127, '111534116', '幹部', '總務股長', 1, NULL, '114-2', '2026-02-23', '2026-10-14 06:27:40'),
(128, '111534116', '獎懲', '嘉獎', 1, '擔任總務股長認真負責', '114-2', '2026-06-19', '2026-10-14 06:27:40'),
(129, '111534201', '獎懲', '小功', 1, '參加全國專科學校專題實作競賽獲得第二名，為校爭光', '114-2', '2026-03-09', '2026-10-14 06:27:40'),
(130, '111534201', '獎懲', '嘉獎', 1, '擔任志工服務認真', '111-2', '2023-05-11', '2026-10-14 06:27:40'),
(131, '111534202', '獎懲', '小功', 1, '參加全國技藝競賽 資訊技術類獲得第二名，為校爭光', '111-2', '2023-02-23', '2026-10-14 06:27:40'),
(132, '111534202', '獎懲', '嘉獎', 1, '協助校慶活動', '113-2', '2025-02-24', '2026-10-14 06:27:40'),
(133, '111534203', '獎懲', '小功', 1, '參加全國專科學校專題實作競賽獲得第二名，為校爭光', '111-2', '2023-03-03', '2026-10-14 06:27:40'),
(134, '111534203', '獎懲', '嘉獎', 1, '拾金不昧', '111-1', '2022-10-23', '2026-10-14 06:27:40'),
(135, '111534204', '獎懲', '嘉獎', 2, '參加校內程式設計競賽獲得第一名，為校爭光', '113-1', '2024-10-15', '2026-10-14 06:27:40'),
(136, '111534204', '獎懲', '申誡', 1, '上課使用手機經勸導未改善', '112-1', '2023-09-28', '2026-10-14 06:27:40'),
(137, '111534205', '獎懲', '嘉獎', 1, '熱心公務', '112-1', '2023-12-25', '2026-10-14 06:27:40'),
(138, '111534205', '獎懲', '申誡', 1, '服儀不整經勸導未改善', '113-1', '2024-11-24', '2026-10-14 06:27:40'),
(139, '111534206', '獎懲', '嘉獎', 1, '擔任志工服務認真', '111-1', '2022-11-27', '2026-10-14 06:27:40'),
(140, '111534209', '獎懲', '嘉獎', 1, '拾金不昧', '111-1', '2022-10-28', '2026-10-14 06:27:40'),
(141, '111534209', '獎懲', '申誡', 1, '未依規定時間繳交班級資料', '111-1', '2022-12-12', '2026-10-14 06:27:40'),
(142, '111534209', '幹部', '班長', 1, NULL, '115-1', '2026-09-14', '2026-10-14 06:27:40'),
(143, '111534208', '幹部', '副班長', 1, NULL, '115-1', '2026-09-14', '2026-10-14 06:27:40'),
(144, '111534204', '幹部', '學藝股長', 1, NULL, '115-1', '2026-09-14', '2026-10-14 06:27:40'),
(145, '111534205', '幹部', '總務股長', 1, NULL, '115-1', '2026-09-14', '2026-10-14 06:27:40'),
(146, '111534206', '幹部', '風紀股長', 1, NULL, '115-1', '2026-09-14', '2026-10-14 06:27:40'),
(147, '111534203', '幹部', '衛生股長', 1, NULL, '115-1', '2026-09-14', '2026-10-14 06:27:40'),
(148, '111534201', '幹部', '康樂股長', 1, NULL, '115-1', '2026-09-14', '2026-10-14 06:27:40'),
(149, '111534207', '幹部', '資訊股長', 1, NULL, '115-1', '2026-09-14', '2026-10-14 06:27:40'),
(150, '111534204', '幹部', '課程小老師', 1, '資料庫系統概論', '115-1', '2026-09-14', '2026-10-14 06:27:40'),
(151, '111534208', '幹部', '課程小老師', 1, '物件導向程式設計', '115-1', '2026-09-14', '2026-10-14 06:27:40'),
(152, '111534201', '幹部', '課程小老師', 1, '基礎英文(二)', '115-1', '2026-09-14', '2026-10-14 06:27:40'),
(153, '111534207', '幹部', '課程小老師', 1, '跨領域思維與創新科技', '115-1', '2026-09-14', '2026-10-14 06:27:40'),
(154, '111534207', '幹部', '班長', 1, NULL, '114-2', '2026-02-23', '2026-10-14 06:27:40'),
(155, '111534207', '獎懲', '嘉獎', 2, '擔任班長認真負責', '114-2', '2026-06-19', '2026-10-14 06:27:40'),
(156, '111534204', '幹部', '副班長', 1, NULL, '114-2', '2026-02-23', '2026-10-14 06:27:40'),
(157, '111534204', '獎懲', '嘉獎', 2, '擔任副班長認真負責', '114-2', '2026-06-19', '2026-10-14 06:27:40'),
(158, '111534205', '幹部', '學藝股長', 1, NULL, '114-2', '2026-02-23', '2026-10-14 06:27:40'),
(159, '111534205', '獎懲', '嘉獎', 1, '擔任學藝股長認真負責', '114-2', '2026-06-19', '2026-10-14 06:27:40'),
(160, '111534208', '幹部', '總務股長', 1, NULL, '114-2', '2026-02-23', '2026-10-14 06:27:40'),
(161, '111534208', '獎懲', '嘉獎', 2, '擔任總務股長認真負責', '114-2', '2026-06-19', '2026-10-14 06:27:40');

-- --------------------------------------------------------

--
-- 資料表結構 `synonym_dictionary`
--

CREATE TABLE `synonym_dictionary` (
  `synonym_id` int(11) NOT NULL,
  `category_id` int(11) DEFAULT NULL,
  `user_keyword` varchar(50) NOT NULL,
  `official_term` varchar(50) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- 傾印資料表的資料 `synonym_dictionary`
--

INSERT INTO `synonym_dictionary` (`synonym_id`, `category_id`, `user_keyword`, `official_term`) VALUES
(1, 1, '棄修', '停修'),
(2, 1, '退選', '停修'),
(3, 1, '不要修了', '停修'),
(4, 1, '擋修', '先修科目未通過'),
(5, 1, '先修沒過', '先修科目未通過'),
(6, 3, '英文抵免', '語言證照抵免'),
(7, 3, '英檢抵免', '語言證照抵免'),
(8, 3, '多益抵免', '語言證照抵免'),
(9, 2, '事假', '學生請假規定'),
(10, 2, '公假', '學生請假規定'),
(11, 2, '喪假', '學生請假規定'),
(12, 3, '證照錢', '學生取得專業證照獎勵辦法'),
(13, 1, '二一', '學業成績退學規定'),
(14, 1, '暑修', '暑期開班授課規定');

-- --------------------------------------------------------

--
-- 資料表結構 `teacher_directory`
--

CREATE TABLE `teacher_directory` (
  `id` int(11) NOT NULL,
  `name` varchar(50) NOT NULL,
  `title` varchar(50) DEFAULT NULL,
  `dept` varchar(100) DEFAULT NULL COMMENT '所屬科系',
  `unit` varchar(100) DEFAULT NULL COMMENT '服務單位',
  `office` varchar(20) DEFAULT NULL,
  `building` varchar(10) DEFAULT NULL,
  `floor` int(11) DEFAULT NULL,
  `ext` varchar(30) DEFAULT NULL,
  `email` varchar(100) DEFAULT NULL,
  `office_hours` text DEFAULT NULL COMMENT 'JSON：[{weekday,start,end}]',
  `photo_url` varchar(255) DEFAULT NULL,
  `is_published` tinyint(1) NOT NULL DEFAULT 0,
  `status` varchar(10) NOT NULL DEFAULT '待審核' COMMENT '已核准 / 待審核 / 退回',
  `pending_action` varchar(10) DEFAULT NULL,
  `pending_data` text DEFAULT NULL,
  `submitted_by` varchar(50) DEFAULT NULL,
  `review_note` varchar(200) DEFAULT NULL,
  `reviewed_by` varchar(50) DEFAULT NULL,
  `reviewed_at` datetime DEFAULT NULL,
  `created_at` datetime NOT NULL,
  `updated_at` datetime NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='老師辦公室名錄';

--
-- 傾印資料表的資料 `teacher_directory`
--

INSERT INTO `teacher_directory` (`id`, `name`, `title`, `dept`, `unit`, `office`, `building`, `floor`, `ext`, `email`, `office_hours`, `photo_url`, `is_published`, `status`, `pending_action`, `pending_data`, `submitted_by`, `review_note`, `reviewed_by`, `reviewed_at`, `created_at`, `updated_at`) VALUES
(1, '彭賓鈺', '專任教師 / 資管五忠導師', '資訊管理科', '資訊管理科', '資管科教師研究室', 'A', 4, '分機 284', 'mis@g.ukn.edu.tw', '[{"weekday": 2, "start": "13:20", "end": "15:10"}, {"weekday": 3, "start": "10:30", "end": "12:20"}]', '', 1, '已核准', NULL, NULL, '康寧大學官網師資同步', NULL, NULL, NULL, '2026-11-26 13:45:00', '2026-11-26 13:45:00'),
(2, '周建羽', '講師兼資管科代理主任', '資訊管理科', '資訊管理科', '資管科辦公室', 'A', 3, '分機 280 / 283', 'beckchou@ukn.edu.tw', '[{"weekday": 2, "start": "10:30", "end": "12:20"}, {"weekday": 4, "start": "13:20", "end": "15:10"}]', '', 1, '已核准', NULL, NULL, '康寧大學官網師資同步', NULL, NULL, NULL, '2026-11-26 13:45:00', '2026-11-26 13:45:00'),
(3, '謝樹明', '專任教師 / 資管五孝導師', '資訊管理科', '資訊管理科', '資管科教師研究室', 'A', 4, '分機 289', 'stanleyh@ukn.edu.tw', '[{"weekday": 3, "start": "13:20", "end": "15:10"}, {"weekday": 5, "start": "10:30", "end": "12:20"}]', '', 1, '已核准', NULL, NULL, '康寧大學官網師資同步', NULL, NULL, NULL, '2026-11-26 13:45:00', '2026-11-26 13:45:00'),
(4, '嚴竹華', '專任教師', '資訊管理科', '資訊管理科', '資管科教師研究室', 'A', 4, '分機 286', 'echoyan@ukn.edu.tw', '[{"weekday": 1, "start": "13:20", "end": "15:10"}]', '', 1, '已核准', NULL, NULL, '康寧大學官網師資同步', NULL, NULL, NULL, '2026-11-26 13:45:00', '2026-11-26 13:45:00'),
(5, '朱錦文', '專任教師', '資訊管理科', '資訊管理科', '資管科教師研究室', 'A', 4, '分機 294', 'winnie@ukn.edu.tw', '[{"weekday": 5, "start": "10:30", "end": "12:20"}]', '', 1, '已核准', NULL, NULL, '康寧大學官網師資同步', NULL, NULL, NULL, '2026-11-26 13:45:00', '2026-11-26 13:45:00'),
(6, '益西曲珍', '專任教師', '資訊管理科', '資訊管理科', '資管科教師研究室', 'A', 4, '分機 289', 'amy0718@ukn.edu.tw', '[{"weekday": 3, "start": "10:30", "end": "12:20"}]', '', 1, '已核准', NULL, NULL, '康寧大學官網師資同步', NULL, NULL, NULL, '2026-11-26 13:45:00', '2026-11-26 13:45:00'),
(7, '李栢松', '專任教師兼資訊組組長', '資訊管理科', '資訊暨圖書中心', '圖書館資訊組', 'D', 1, '分機 375', 'jacklee521@ukn.edu.tw', '[{"weekday": 4, "start": "10:30", "end": "12:20"}]', '', 1, '已核准', NULL, NULL, '康寧大學官網師資同步', NULL, NULL, NULL, '2026-11-26 13:45:00', '2026-11-26 13:45:00'),
(8, '楊景琦', '專任教師', '資訊管理科', '資訊管理科', '資管科教師研究室', 'A', 4, '分機 289', 'mis@g.ukn.edu.tw', '[{"weekday": 2, "start": "10:30", "end": "12:20"}]', '', 1, '已核准', NULL, NULL, '康寧大學官網師資同步', NULL, NULL, NULL, '2026-11-26 13:45:00', '2026-11-26 13:45:00'),
(9, '葉美玉', '教授兼護理健康學院院長、護理科主任', '護理科', '護理科', 'B3 護理科主任室', 'B', 3, '分機 200', 'yehdiana@g.ukn.edu.tw', '[{"weekday": 2, "start": "13:20", "end": "15:10"}]', '', 1, '已核准', NULL, NULL, '康寧大學官網師資同步', NULL, NULL, NULL, '2026-11-26 13:45:00', '2026-11-26 13:45:00'),
(10, '劉璧瑜', '副教授兼護理科副主任', '護理科', '護理科', 'B3 護理科辦公室', 'B', 3, '分機 211', 'n4889159@g.ukn.edu.tw', '[{"weekday": 3, "start": "13:20", "end": "15:10"}]', '', 1, '已核准', NULL, NULL, '康寧大學官網師資同步', NULL, NULL, NULL, '2026-11-26 13:45:00', '2026-11-26 13:45:00'),
(11, '呂莉婷', '副教授', '護理科', '護理科', 'B3 護理科研究室', 'B', 3, '分機 206', 'ltlu@ukn.edu.tw', '[{"weekday": 5, "start": "13:20", "end": "15:10"}]', '', 1, '已核准', NULL, NULL, '康寧大學官網師資同步', NULL, NULL, NULL, '2026-11-26 13:45:00', '2026-11-26 13:45:00'),
(12, '嚴惠宇', '副教授', '護理科', '護理科', 'B3 護理科研究室', 'B', 3, '分機 207', 'hyan@ukn.edu.tw', '[{"weekday": 4, "start": "13:20", "end": "15:10"}]', '', 1, '已核准', NULL, NULL, '康寧大學官網師資同步', NULL, NULL, NULL, '2026-11-26 13:45:00', '2026-11-26 13:45:00'),
(13, '林宛萱', '助理教授兼護理科實習組長', '護理科', '護理科', 'B3 護理科實習組', 'B', 3, '分機 201 / 205', 'manyaaqq@g.ukn.edu.tw', '[{"weekday": 2, "start": "10:30", "end": "12:20"}]', '', 1, '已核准', NULL, NULL, '康寧大學官網師資同步', NULL, NULL, NULL, '2026-11-26 13:45:00', '2026-11-26 13:45:00'),
(14, '王凱立', '副教授', '護理科', '護理科', 'B3 護理科研究室', 'B', 3, '分機 215', 'kellywang@ukn.edu.tw', '[{"weekday": 3, "start": "10:30", "end": "12:20"}]', '', 1, '已核准', NULL, NULL, '康寧大學官網師資同步', NULL, NULL, NULL, '2026-11-26 13:45:00', '2026-11-26 13:45:00'),
(15, '李惠瀅', '助理教授兼應外科主任、外語中心主任', '應用外語科', '應用外語科', 'B1 應外科辦公室', 'B', 1, '分機 560 / 595', 'hylee@ukn.edu.tw', '[{"weekday": 2, "start": "10:30", "end": "12:20"}]', '', 1, '已核准', NULL, NULL, '康寧大學官網師資同步', NULL, NULL, NULL, '2026-11-26 13:45:00', '2026-11-26 13:45:00'),
(16, '李智偉', '講師兼應外科副主任', '應用外語科', '應用外語科', 'B1 應外科辦公室', 'B', 1, '分機 569', 'albert@ukn.edu.tw', '[{"weekday": 1, "start": "10:30", "end": "12:20"}]', '', 1, '已核准', NULL, NULL, '康寧大學官網師資同步', NULL, NULL, NULL, '2026-11-26 13:45:00', '2026-11-26 13:45:00'),
(17, '蔡明杰', '助理教授兼海外實習組組長', '應用外語科', '應用外語科', 'B1 應外科研究室', 'B', 1, '分機 565', 'jasonakira@ukn.edu.tw', '[{"weekday": 4, "start": "10:30", "end": "12:20"}]', '', 1, '已核准', NULL, NULL, '康寧大學官網師資同步', NULL, NULL, NULL, '2026-11-26 13:45:00', '2026-11-26 13:45:00'),
(18, '陳琇娟', '副教授', '應用外語科', '應用外語科', 'B1 應外科研究室', 'B', 1, '分機 116', 'hcchen@ukn.edu.tw', '[{"weekday": 3, "start": "13:20", "end": "15:10"}]', '', 1, '已核准', NULL, NULL, '康寧大學官網師資同步', NULL, NULL, NULL, '2026-11-26 13:45:00', '2026-11-26 13:45:00'),
(19, '洪信惠', '助理教授', '應用外語科', '應用外語科', 'B1 應外科研究室', 'B', 1, '分機 260', 'shinhye@g.ukn.edu.tw', '[{"weekday": 5, "start": "10:30", "end": "12:20"}]', '', 1, '已核准', NULL, NULL, '康寧大學官網師資同步', NULL, NULL, NULL, '2026-11-26 13:45:00', '2026-11-26 13:45:00'),
(20, '李金瑛', '副教授兼通識教育中心主任', '應用外語科', '通識教育中心', 'B3 通識教育中心', 'B', 3, '分機 593 / 567', 'cylee@ukn.edu.tw', '[{"weekday": 2, "start": "13:20", "end": "15:10"}]', '', 1, '已核准', NULL, NULL, '康寧大學官網師資同步', NULL, NULL, NULL, '2026-11-26 13:45:00', '2026-11-26 13:45:00'),
(21, '傅木龍', '助理教授兼主任秘書', '', '通識教育中心', '行政大樓秘書室', 'G', 2, '分機 103', '', '[{"weekday": 4, "start": "13:20", "end": "15:10"}]', '', 1, '已核准', NULL, NULL, '康寧大學官網師資同步', NULL, NULL, NULL, '2026-11-26 13:45:00', '2026-11-26 13:45:00'),
(22, '蔡維岳', '專任教師', '', '通識教育中心', 'B3 通識教育中心', 'B', 3, '分機 593', '', '[{"weekday": 3, "start": "13:20", "end": "15:10"}]', '', 1, '已核准', NULL, NULL, '康寧大學官網師資同步', NULL, NULL, NULL, '2026-11-26 13:45:00', '2026-11-26 13:45:00'),
(23, '鍾珮珊', '副教授兼企業管理科主任', '企業管理學系', '企業管理學系', '企管科辦公室', 'A', 2, '分機 270', 'coral@ukn.edu.tw', '[{"weekday": 2, "start": "10:30", "end": "12:20"}]', '', 1, '已核准', NULL, NULL, '康寧大學官網師資同步', NULL, NULL, NULL, '2026-11-26 13:45:00', '2026-11-26 13:45:00'),
(24, '連章宸', '副教授', '企業管理學系', '企業管理學系', '企管科教師研究室', 'A', 2, '分機 279', '', '[{"weekday": 4, "start": "10:30", "end": "12:20"}]', '', 1, '已核准', NULL, NULL, '康寧大學官網師資同步', NULL, NULL, NULL, '2026-11-26 13:45:00', '2026-11-26 13:45:00'),
(25, '陳乃禎', '助理教授', '企業管理學系', '企業管理學系', '企管科教師研究室', 'A', 2, '分機 104', '', '[{"weekday": 3, "start": "13:20", "end": "15:10"}]', '', 1, '已核准', NULL, NULL, '康寧大學官網師資同步', NULL, NULL, NULL, '2026-11-26 13:45:00', '2026-11-26 13:45:00'),
(26, '藍靜義', '助理教授兼數位影視動畫科主任', '數位影視動畫科', '數位影視動畫科', '動畫科辦公室', 'A', 2, '分機 240', 'chingyi@ukn.edu.tw', '[{"weekday": 1, "start": "13:20", "end": "15:10"}]', '', 1, '已核准', NULL, NULL, '康寧大學官網師資同步', NULL, NULL, NULL, '2026-11-26 13:45:00', '2026-11-26 13:45:00'),
(27, '楊士央', '副教授', '數位影視動畫科', '數位影視動畫科', '動畫科教師研究室', 'A', 2, '分機 292', 'shihyang@ukn.edu.tw', '[{"weekday": 4, "start": "13:20", "end": "15:10"}]', '', 1, '已核准', NULL, NULL, '康寧大學官網師資同步', NULL, NULL, NULL, '2026-11-26 13:45:00', '2026-11-26 13:45:00'),
(28, '王英龢', '助理教授兼數位影視動畫科副主任', '數位影視動畫科', '數位影視動畫科', '動畫科教師研究室', 'A', 2, '分機 243', '', '[{"weekday": 5, "start": "13:20", "end": "15:10"}]', '', 1, '已核准', NULL, NULL, '康寧大學官網師資同步', NULL, NULL, NULL, '2026-11-26 13:45:00', '2026-11-26 13:45:00'),
(29, '陳慧玲', '副教授兼嬰幼兒保育學系主任', '嬰幼兒保育學系', '嬰幼兒保育學系', 'B2 幼保系辦公室', 'B', 2, '分機 220 / 230', 'hlchen@ukn.edu.tw', '[{"weekday": 2, "start": "10:30", "end": "12:20"}]', '', 1, '已核准', NULL, NULL, '康寧大學官網師資同步', NULL, NULL, NULL, '2026-11-26 13:45:00', '2026-11-26 13:45:00'),
(30, '武藍蕙', '副教授', '嬰幼兒保育學系', '嬰幼兒保育學系', 'B2 幼保系研究室', 'B', 2, '分機 226', 'nicolewu@ukn.edu.tw', '[{"weekday": 3, "start": "10:30", "end": "12:20"}]', '', 1, '已核准', NULL, NULL, '康寧大學官網師資同步', NULL, NULL, NULL, '2026-11-26 13:45:00', '2026-11-26 13:45:00'),
(31, '林蔚荏', '助理教授級專技兼視光科主任', '視光科', '視光科', 'B2 視光科辦公室', 'B', 2, '分機 585', 'opt@ukn.edu.tw', '[{"weekday": 2, "start": "13:20", "end": "15:10"}]', '', 1, '已核准', NULL, NULL, '康寧大學官網師資同步', NULL, NULL, NULL, '2026-11-26 13:45:00', '2026-11-26 13:45:00'),
(32, '江彥穎', '助理教授', '視光科', '視光科', 'B2 視光科研究室', 'B', 2, '分機 587', 'opt@ukn.edu.tw', '[{"weekday": 4, "start": "10:30", "end": "12:20"}]', '', 1, '已核准', NULL, NULL, '康寧大學官網師資同步', NULL, NULL, NULL, '2026-11-26 13:45:00', '2026-11-26 13:45:00'),
(33, '陳秀珍', '教授兼長照系主任、商業資訊學院院長', '長期照護學系', '長期照護學系', 'B3 長照系辦公室', 'B', 3, '分機 683', 'sjchen@ukn.edu.tw', '[{"weekday": 1, "start": "10:30", "end": "12:20"}]', '', 1, '已核准', NULL, NULL, '康寧大學官網師資同步', NULL, NULL, NULL, '2026-11-26 13:45:00', '2026-11-26 13:45:00'),
(34, '李劭懷', '助理教授', '長期照護學系', '長期照護學系', 'B3 長照系研究室', 'B', 3, '分機 685', 'ltc@ukn.edu.tw', '[{"weekday": 5, "start": "10:30", "end": "12:20"}]', '', 1, '已核准', NULL, NULL, '康寧大學官網師資同步', NULL, NULL, NULL, '2026-11-26 13:45:00', '2026-11-26 13:45:00');

-- --------------------------------------------------------

--
-- 資料表結構 `unmatched_queries`
--

CREATE TABLE `unmatched_queries` (
  `query_id` int(11) NOT NULL,
  `query_text` varchar(255) NOT NULL,
  `search_count` int(11) NOT NULL DEFAULT 1,
  `status` enum('待處理','已轉同義詞','已建條文','已忽略') NOT NULL DEFAULT '待處理',
  `resolved_term` varchar(100) DEFAULT NULL,
  `first_searched_at` timestamp NOT NULL DEFAULT current_timestamp(),
  `last_searched_at` timestamp NOT NULL DEFAULT current_timestamp() ON UPDATE current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- 傾印資料表的資料 `unmatched_queries`
--

INSERT INTO `unmatched_queries` (`query_id`, `query_text`, `search_count`, `status`, `resolved_term`, `first_searched_at`, `last_searched_at`) VALUES
(1, '退費手續', 14, '待處理', NULL, '2026-09-24 04:10:29', '2026-09-24 04:10:29'),
(2, '兵役緩徵', 9, '待處理', NULL, '2026-09-24 04:10:29', '2026-09-24 04:10:29'),
(3, '宿舍門禁時間', 18, '待處理', NULL, '2026-09-24 04:10:29', '2026-09-24 04:10:29'),
(4, '機車通行證申請', 22, '待處理', NULL, '2026-09-24 04:10:29', '2026-09-24 04:10:29'),
(5, '轉系規定', 7, '待處理', NULL, '2026-09-24 04:10:29', '2026-09-24 04:10:29'),
(6, '12333', 1, '待處理', NULL, '2026-11-03 08:41:45', '2026-11-03 08:41:45'),
(7, '122333', 1, '待處理', NULL, '2026-11-03 08:42:13', '2026-11-03 08:42:13'),
(8, '獎學金', 4, '待處理', NULL, '2026-11-04 01:14:09', '2026-11-04 01:14:10'),
(12, '校園地圖', 1, '待處理', NULL, '2026-11-04 01:14:42', '2026-11-04 01:14:42');

-- --------------------------------------------------------

--
-- 資料表結構 `users`
--

CREATE TABLE `users` (
  `user_id` int(11) NOT NULL,
  `username` varchar(50) NOT NULL,
  `password_hash` varchar(255) NOT NULL COMMENT '密碼(純數字或雜湊)',
  `role` enum('學生','家長','教職員','老師','管理員','系統管理員','內容管理人員','處室承辦','科助','住宿管理員','訪客') NOT NULL,
  `student_id` varchar(20) DEFAULT NULL,
  `full_name` varchar(50) NOT NULL,
  `advised_class` varchar(50) DEFAULT NULL,
  `created_at` timestamp NOT NULL DEFAULT current_timestamp(),
  `can_manage_dorm` tinyint(1) NOT NULL DEFAULT 0,
  `office` varchar(100) NOT NULL DEFAULT '',
  `permissions` varchar(255) NOT NULL DEFAULT '查看,建立,修改',
  `is_active` tinyint(1) NOT NULL DEFAULT 1,
  `default_password` varchar(50) NOT NULL DEFAULT '123456' COMMENT '預設初始密碼(明文對照便於管理查閱)'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- 傾印資料表的資料 `users`
--

INSERT INTO `users` (`user_id`, `username`, `password_hash`, `role`, `student_id`, `full_name`, `advised_class`, `created_at`, `can_manage_dorm`, `permissions`, `office`, `default_password`) VALUES
(1, 'student1', '123456', '學生', 'S112001', '王小明', NULL, '2026-09-24 04:10:29', 0, '', '', '123456'),
(2, 'student2', '123456', '學生', 'S112002', '李美華', NULL, '2026-09-24 04:10:29', 0, '', '', '123456'),
(3, 'parent1', '123456', '家長', 'S112001', '王大明 (小明家長)', NULL, '2026-09-24 04:10:29', 0, '', '', '123456'),
(4, 'staff1', '123456', '教職員', NULL, '周立威 (教務處職員)', NULL, '2026-09-24 04:10:29', 0, '課程管理,成績輸入,出缺席登錄,數位教材,學生輔導', '教務處', '123456'),
(5, 'admin', '12345678', '系統管理員', NULL, '系統管理員', NULL, '2026-09-24 04:10:29', 0, '查看,查詢,建立,修改,密碼管理,帳號管理,權限設定,系統檢測', '', '12345678'),
(6, 'teacher1', '123456', '老師', NULL, '彭賓鈺 老師', '資管五忠', '2026-09-24 04:10:29', 0, '', '', '123456'),
(7, 'S112004', '123456', '學生', 'S112004', '陳冠宇', NULL, '2026-09-24 04:10:29', 0, '', '', '123456'),
(8, 'S112005', '123456', '學生', 'S112005', '林雨潔', NULL, '2026-09-24 04:10:29', 0, '', '', '123456'),
(9, '111534117', '123456', '學生', '111534117', '張晴茹', NULL, '2026-09-24 04:39:04', 0, '', '', '123456'),
(10, '115534101', '123456', '學生', '115534101', '何宇秉', NULL, '2026-10-12 02:23:50', 0, '', '', '123456'),
(11, '115534102', '123456', '學生', '115534102', '張宇庭', NULL, '2026-10-12 02:23:50', 0, '', '', '123456'),
(12, '115534103', '123456', '學生', '115534103', '游郁浩', NULL, '2026-10-12 02:23:50', 0, '', '', '123456'),
(13, '115534104', '123456', '學生', '115534104', '鍾志嘉', NULL, '2026-10-12 02:23:50', 0, '', '', '123456'),
(14, '115534105', '123456', '學生', '115534105', '郭均瑄', NULL, '2026-10-12 02:23:50', 0, '', '', '123456'),
(15, '115534106', '123456', '學生', '115534106', '許俊豪', NULL, '2026-10-12 02:23:50', 0, '', '', '123456'),
(16, '115534107', '123456', '學生', '115534107', '游俊嘉', NULL, '2026-10-12 02:23:50', 0, '', '', '123456'),
(17, '115534108', '123456', '學生', '115534108', '施家涵', NULL, '2026-10-12 02:23:50', 0, '', '', '123456'),
(18, '115534109', '123456', '學生', '115534109', '盧語晨', NULL, '2026-10-12 02:23:50', 0, '', '', '123456'),
(19, '114534101', '123456', '學生', '114534101', '戴佳郁', NULL, '2026-10-12 02:23:50', 0, '', '', '123456'),
(20, '114534102', '123456', '學生', '114534102', '許語育', NULL, '2026-10-12 02:23:50', 0, '', '', '123456'),
(21, '114534103', '123456', '學生', '114534103', '魏詠涵', NULL, '2026-10-12 02:23:50', 0, '', '', '123456'),
(22, '114534104', '123456', '學生', '114534104', '高涵佳', NULL, '2026-10-12 02:23:50', 0, '', '', '123456'),
(23, '114534105', '123456', '學生', '114534105', '趙誠建', NULL, '2026-10-12 02:23:50', 0, '', '', '123456'),
(24, '114534106', '123456', '學生', '114534106', '周均庭', NULL, '2026-10-12 02:23:50', 0, '', '', '123456'),
(25, '114534107', '123456', '學生', '114534107', '葉宏芷', NULL, '2026-10-12 02:23:50', 0, '', '', '123456'),
(26, '114534108', '123456', '學生', '114534108', '趙承涵', NULL, '2026-10-12 02:23:50', 0, '', '', '123456'),
(27, '114534109', '123456', '學生', '114534109', '蕭品建', NULL, '2026-10-12 02:23:50', 0, '', '', '123456'),
(28, '113534101', '123456', '學生', '113534101', '吳廷萱', NULL, '2026-10-12 02:23:50', 0, '', '', '123456'),
(29, '113534102', '123456', '學生', '113534102', '邱均宗', NULL, '2026-10-12 02:23:50', 0, '', '', '123456'),
(30, '113534103', '123456', '學生', '113534103', '吳萱瑄', NULL, '2026-10-12 02:23:50', 0, '', '', '123456'),
(31, '113534104', '123456', '學生', '113534104', '施婷彤', NULL, '2026-10-12 02:23:50', 0, '', '', '123456'),
(32, '113534105', '123456', '學生', '113534105', '葉涵廷', NULL, '2026-10-12 02:23:50', 0, '', '', '123456'),
(33, '113534106', '123456', '學生', '113534106', '王志君', NULL, '2026-10-12 02:23:50', 0, '', '', '123456'),
(34, '113534107', '123456', '學生', '113534107', '孫芷宇', NULL, '2026-10-12 02:23:50', 0, '', '', '123456'),
(35, '113534108', '123456', '學生', '113534108', '盧晴欣', NULL, '2026-10-12 02:23:50', 0, '', '', '123456'),
(36, '113534109', '123456', '學生', '113534109', '顏彥雅', NULL, '2026-10-12 02:23:50', 0, '', '', '123456'),
(37, '112534101', '123456', '學生', '112534101', '施晴欣', NULL, '2026-10-12 02:23:50', 0, '', '', '123456'),
(38, '112534102', '123456', '學生', '112534102', '葉彤婷', NULL, '2026-10-12 02:23:50', 0, '', '', '123456'),
(39, '112534103', '123456', '學生', '112534103', '彭子浩', NULL, '2026-10-12 02:23:50', 0, '', '', '123456'),
(40, '112534104', '123456', '學生', '112534104', '盧誠涵', NULL, '2026-10-12 02:23:50', 0, '', '', '123456'),
(41, '112534105', '123456', '學生', '112534105', '陳建翰', NULL, '2026-10-12 02:23:50', 0, '', '', '123456'),
(42, '112534106', '123456', '學生', '112534106', '簡家傑', NULL, '2026-10-12 02:23:50', 0, '', '', '123456'),
(43, '112534107', '123456', '學生', '112534107', '謝誠晴', NULL, '2026-10-12 02:23:50', 0, '', '', '123456'),
(44, '112534108', '123456', '學生', '112534108', '洪家誠', NULL, '2026-10-12 02:23:50', 0, '', '', '123456'),
(45, '112534109', '123456', '學生', '112534109', '孫嘉傑', NULL, '2026-10-12 02:23:50', 0, '', '', '123456'),
(46, '111534101', '123456', '學生', '111534101', '許浩宥', NULL, '2026-10-12 02:23:50', 0, '', '', '123456'),
(47, '111534102', '123456', '學生', '111534102', '羅宥萱', NULL, '2026-10-12 02:23:50', 0, '', '', '123456'),
(48, '111534103', '123456', '學生', '111534103', '楊欣傑', NULL, '2026-10-12 02:23:50', 0, '', '', '123456'),
(49, '111534104', '123456', '學生', '111534104', '陳豪思', NULL, '2026-10-12 02:23:50', 0, '', '', '123456'),
(50, '111534105', '123456', '學生', '111534105', '朱芷冠', NULL, '2026-10-12 02:23:50', 0, '', '', '123456'),
(51, '111534106', '123456', '學生', '111534106', '蕭亭均', NULL, '2026-10-12 02:23:50', 0, '', '', '123456'),
(52, '111534107', '123456', '學生', '111534107', '梁涵妍', NULL, '2026-10-12 02:23:50', 0, '', '', '123456'),
(53, '111534108', '123456', '學生', '111534108', '廖郁建', NULL, '2026-10-12 02:23:50', 0, '', '', '123456'),
(54, '111534109', '123456', '學生', '111534109', '陳瑄穎', NULL, '2026-10-12 02:23:50', 0, '', '', '123456'),
(55, '111534110', '123456', '學生', '111534110', '曾睿浩', NULL, '2026-10-12 02:23:50', 0, '', '', '123456'),
(56, '111534111', '123456', '學生', '111534111', '翁雅豪', NULL, '2026-10-12 02:23:50', 0, '', '', '123456'),
(57, '111534112', '123456', '學生', '111534112', '游宏翰', NULL, '2026-10-12 02:23:50', 0, '', '', '123456'),
(58, '111534113', '123456', '學生', '111534113', '吳詠翰', NULL, '2026-10-12 02:23:50', 0, '', '', '123456'),
(59, '111534114', '123456', '學生', '111534114', '彭建妍', NULL, '2026-10-12 02:23:50', 0, '', '', '123456'),
(60, '111534115', '123456', '學生', '111534115', '魏宇君', NULL, '2026-10-12 02:23:50', 0, '', '', '123456'),
(61, '111534116', '123456', '學生', '111534116', '盧彥穎', NULL, '2026-10-12 02:23:50', 0, '', '', '123456'),
(62, '111534118', '123456', '學生', '111534118', '吳詠浩', NULL, '2026-10-12 02:23:50', 0, '', '', '123456'),
(63, '111534119', '123456', '學生', '111534119', '邱彤子', NULL, '2026-10-12 02:23:50', 0, '', '', '123456'),
(64, '111534120', '123456', '學生', '111534120', '何品嘉', NULL, '2026-10-12 02:23:50', 0, '', '', '123456'),
(65, '111534121', '123456', '學生', '111534121', '高涵晴', NULL, '2026-10-12 02:23:50', 0, '', '', '123456'),
(66, '111534122', '123456', '學生', '111534122', '徐翔婷', NULL, '2026-10-12 02:23:50', 0, '', '', '123456'),
(67, '111534123', '123456', '學生', '111534123', '魏欣思', NULL, '2026-10-12 02:23:50', 0, '', '', '123456'),
(68, '111534124', '123456', '學生', '111534124', '何涵傑', NULL, '2026-10-12 02:23:50', 0, '', '', '123456'),
(69, '111534125', '123456', '學生', '111534125', '周承妍', NULL, '2026-10-12 02:23:50', 0, '', '', '123456'),
(70, '111534201', '123456', '學生', '111534201', '鄭柏瑄', NULL, '2026-10-12 02:23:50', 0, '', '', '123456'),
(71, '111534202', '123456', '學生', '111534202', '羅欣育', NULL, '2026-10-12 02:23:50', 0, '', '', '123456'),
(72, '111534203', '123456', '學生', '111534203', '游瑄語', NULL, '2026-10-12 02:23:50', 0, '', '', '123456'),
(73, '111534204', '123456', '學生', '111534204', '詹翰婷', NULL, '2026-10-12 02:23:50', 0, '', '', '123456'),
(74, '111534205', '123456', '學生', '111534205', '游明宏', NULL, '2026-10-12 02:23:50', 0, '', '', '123456'),
(75, '111534206', '123456', '學生', '111534206', '盧家秉', NULL, '2026-10-12 02:23:50', 0, '', '', '123456'),
(76, '111534207', '123456', '學生', '111534207', '游筱宇', NULL, '2026-10-12 02:23:50', 0, '', '', '123456'),
(77, '111534208', '123456', '學生', '111534208', '魏妤明', NULL, '2026-10-12 02:23:50', 0, '', '', '123456'),
(78, '111534209', '123456', '學生', '111534209', '高詠恩', NULL, '2026-10-12 02:23:50', 0, '', '', '123456'),
(79, 'teacher2', '123456', '老師', NULL, '謝樹明 老師', '資管五孝', '2026-10-12 02:23:50', 0, '', '', '123456'),
(150, 'dorm_demo', '123456', '教職員', NULL, '宿舍管理示範員', NULL, '2026-10-20 02:04:33', 1, '查看,建立,修改', '學生事務處／住宿管理', '123456'),
(151, 'demo_office_academic', '123456', '教職員', NULL, '教務處示範承辦人', NULL, '2026-10-21 01:36:14', 0, '課程管理,成績輸入,出缺席登錄,數位教材,學生輔導', '教務處', '123456'),
(152, 'demo_office_student', '123456', '教職員', NULL, '學生事務處示範承辦人', NULL, '2026-10-21 01:36:14', 0, '課程管理,成績輸入,出缺席登錄,數位教材,學生輔導', '教務處', '123456'),
(153, 'demo_office_general', '123456', '教職員', NULL, '總務處示範承辦人', NULL, '2026-10-21 01:36:14', 0, '課程管理,成績輸入,出缺席登錄,數位教材,學生輔導', '教務處', '123456'),
(154, 'demo_office_research', '123456', '教職員', NULL, '研究發展處示範承辦人', NULL, '2026-10-21 01:36:14', 0, '課程管理,成績輸入,出缺席登錄,數位教材,學生輔導', '教務處', '123456'),
(155, 'demo_office_secretary', '123456', '教職員', NULL, '秘書室示範承辦人', NULL, '2026-10-21 01:36:14', 0, '課程管理,成績輸入,出缺席登錄,數位教材,學生輔導', '教務處', '123456'),
(156, 'demo_office_library', '123456', '教職員', NULL, '資訊暨圖書中心示範承辦人', NULL, '2026-10-21 01:36:14', 0, '課程管理,成績輸入,出缺席登錄,數位教材,學生輔導', '教務處', '123456'),
(157, 'demo_office_accounting', '123456', '教職員', NULL, '會計室示範承辦人', NULL, '2026-10-21 01:36:14', 0, '課程管理,成績輸入,出缺席登錄,數位教材,學生輔導', '教務處', '123456'),
(158, 'demo_office_personnel', '123456', '教職員', NULL, '人事室示範承辦人', NULL, '2026-10-21 01:36:14', 0, '課程管理,成績輸入,出缺席登錄,數位教材,學生輔導', '教務處', '123456'),
(159, 'demo_office_teaching', '123456', '教職員', NULL, '教學發展暨資源中心示範承辦人', NULL, '2026-10-21 01:36:14', 0, '課程管理,成績輸入,出缺席登錄,數位教材,學生輔導', '教務處', '123456'),
(160, 'demo_office_admissions', '123456', '教職員', NULL, '招生中心示範承辦人', NULL, '2026-10-21 01:36:14', 0, '課程管理,成績輸入,出缺席登錄,數位教材,學生輔導', '教務處', '123456'),
(161, 'demo_office_sports', '123456', '教職員', NULL, '體育室示範承辦人', NULL, '2026-10-21 01:36:14', 0, '課程管理,成績輸入,出缺席登錄,數位教材,學生輔導', '教務處', '123456'),
(162, 'demo_office_institutional', '123456', '教職員', NULL, '校務研究辦公室示範承辦人', NULL, '2026-10-21 01:36:14', 0, '課程管理,成績輸入,出缺席登錄,數位教材,學生輔導', '教務處', '123456'),
(163, 'demo_office_international', '123456', '教職員', NULL, '國際暨兩岸事務處示範承辦人', NULL, '2026-10-21 01:36:14', 0, '課程管理,成績輸入,出缺席登錄,數位教材,學生輔導', '教務處', '123456'),
(164, 'demo_office_highered', '123456', '教職員', NULL, '高教深耕辦公室示範承辦人', NULL, '2026-10-21 01:36:14', 0, '課程管理,成績輸入,出缺席登錄,數位教材,學生輔導', '教務處', '123456'),
(165, 'demo_office_extension', '123456', '教職員', NULL, '推廣教育中心示範承辦人', NULL, '2026-10-21 01:36:14', 0, '課程管理,成績輸入,出缺席登錄,數位教材,學生輔導', '教務處', '123456'),
(166, 'demo_assistant_cs', '123456', '科助', NULL, '資訊管理科（五專）科助', NULL, '2026-10-29 02:07:10', 0, '', '', '123456'),
(167, 'parent2', '123456', '家長', 'S112002', '李美華家長', NULL, '2026-10-22 03:27:57', 0, '', '', '123456'),
(168, 'staff_admin', '123456', '內容管理人員', NULL, '林怡君 (校務行政人員)', NULL, '2026-11-27 07:15:00', 0, '查看,建立,修改', '教務處', '123456');

-- --------------------------------------------------------

--
-- 資料表結構 `user_preferences`
--

CREATE TABLE `user_preferences` (
  `username` varchar(50) NOT NULL,
  `dept_id` varchar(20) DEFAULT NULL,
  `content_scope` enum('all','mine') NOT NULL DEFAULT 'all' COMMENT 'mine = 只看全校公開與本科資訊',
  `pinned_features` varchar(500) DEFAULT NULL,
  `tour_seen` tinyint(1) NOT NULL DEFAULT 0,
  `favorite_forms` varchar(500) DEFAULT NULL COMMENT '常用表單代碼，逗號分隔',
  `updated_at` timestamp NOT NULL DEFAULT current_timestamp() ON UPDATE current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- 傾印資料表的資料 `user_preferences`
--

INSERT INTO `user_preferences` (`username`, `dept_id`, `content_scope`, `pinned_features`, `tour_seen`, `favorite_forms`, `updated_at`) VALUES
('admin', NULL, 'all', '', 1, NULL, '2026-10-29 02:14:49'),
('dorm_demo', 'CS', 'all', '', 1, NULL, '2026-10-28 13:06:36'),
('parent1', NULL, 'all', '', 1, NULL, '2026-11-04 05:35:14'),
('S112004', NULL, 'all', NULL, 1, NULL, '2026-10-29 02:58:18'),
('S112005', NULL, 'all', NULL, 1, NULL, '2026-11-04 05:34:53'),
('student1', NULL, 'all', 'calendar,course-plan,warning,my-schedule', 1, NULL, '2026-11-04 05:15:43'),
('student2', NULL, 'all', NULL, 0, NULL, '2026-10-28 12:53:02'),
('teacher1', NULL, 'all', '', 1, NULL, '2026-10-29 02:15:30'),
('111534117', 'CS', 'all', '', 0, NULL, '2026-10-29 00:54:39'),
('demo_assistant_cs', NULL, 'all', '', 0, NULL, '2026-10-29 02:10:36'),
('parent2', NULL, 'all', '', 0, NULL, '2026-10-22 03:27:57');

-- --------------------------------------------------------

--
-- 資料表結構 `visitor_logs`
--

CREATE TABLE `visitor_logs` (
  `log_id` int(11) NOT NULL,
  `visitor_name` varchar(50) NOT NULL,
  `phone` varchar(30) NOT NULL,
  `school_from` varchar(100) NOT NULL,
  `purpose` varchar(100) NOT NULL,
  `target_dept` varchar(100) DEFAULT '資訊管理科（五專）',
  `visited_at` timestamp NOT NULL DEFAULT current_timestamp(),
  `ip_address` varchar(50) DEFAULT '127.0.0.1',
  `visitor_type` varchar(20) NOT NULL DEFAULT '未來學生' COMMENT '未來學生 或 未來家長'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- 傾印資料表的資料 `visitor_logs`
--

INSERT INTO `visitor_logs` (`log_id`, `visitor_name`, `phone`, `school_from`, `purpose`, `target_dept`, `visited_at`, `ip_address`, `visitor_type`) VALUES
(1, '陳太太', '0911222333', '康寧國小', '參觀校園', '護理科（五專）', '2026-10-14 07:41:43', '127.0.0.1', '未來家長'),
(2, '小明', '0922333444', '大安高工', '了解資管科', '資訊管理科（五專）', '2026-10-14 07:45:35', '127.0.0.1', '未來學生'),
(3, '測試訪客', '0911000111', '測試高中', '了解科系', '資訊管理科（五專）', '2026-10-14 09:54:30', '127.0.0.1', '未來學生'),
(4, '測試訪客2', '0911000222', '測試高中', '了解科系', '資訊管理科（五專）', '2026-10-14 09:55:01', '127.0.0.1', '未來學生');

-- --------------------------------------------------------

--
-- 資料表結構 `visit_bookings`
--

CREATE TABLE `visit_bookings` (
  `id` int(11) NOT NULL,
  `date` date NOT NULL,
  `slot` varchar(30) NOT NULL,
  `party_size` int(11) NOT NULL DEFAULT 1,
  `contact_name` varchar(50) NOT NULL,
  `contact_phone` varchar(30) NOT NULL,
  `note` varchar(300) DEFAULT NULL,
  `booked_by_key` varchar(100) DEFAULT NULL,
  `booked_by_role` varchar(10) DEFAULT NULL,
  `status` varchar(10) NOT NULL DEFAULT '待確認',
  `created_at` datetime NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='校園參觀預約';

--
-- 傾印資料表的資料 `visit_bookings`
--

INSERT INTO `visit_bookings` (`id`, `date`, `slot`, `party_size`, `contact_name`, `contact_phone`, `note`, `booked_by_key`, `booked_by_role`, `status`, `created_at`) VALUES
(1, '2026-10-29', '上午 09:30-11:00', 2, '王小明', '0911000111', '', 'S112001', '學生', '已確認', '2026-10-22 11:27:55');

--
-- 已傾印資料表的索引
--

--
-- 資料表索引 `academic_calendar`
--
ALTER TABLE `academic_calendar`
  ADD PRIMARY KEY (`id`),
  ADD KEY `idx_cal_dates` (`start_date`,`end_date`),
  ADD KEY `fk_cal_checklist` (`related_checklist_id`);

--
-- 資料表的一般索引 `admin_cases`
--
ALTER TABLE `admin_cases`
  ADD PRIMARY KEY (`id`),
  ADD KEY `idx_admin_cases_office_status` (`office`,`status`),
  ADD KEY `idx_admin_cases_applicant` (`applicant_username`);

--
-- 資料表索引 `advisor_messages`
--
ALTER TABLE `advisor_messages`
  ADD PRIMARY KEY (`id`),
  ADD KEY `idx_am_student` (`student_id`),
  ADD KEY `idx_am_class` (`class_name`);

--
-- 資料表索引 `anniversary_events`
--
ALTER TABLE `anniversary_events`
  ADD PRIMARY KEY (`id`),
  ADD KEY `idx_anniv_dates` (`start_date`,`end_date`);

--
-- 資料表索引 `anniversary_wishes`
--
ALTER TABLE `anniversary_wishes`
  ADD PRIMARY KEY (`id`),
  ADD KEY `idx_wish_event_status` (`event_id`,`status`,`created_at`);

--
-- 資料表索引 `announcements`
--
ALTER TABLE `announcements`
  ADD PRIMARY KEY (`id`),
  ADD KEY `idx_ann_date` (`publish_date`);

--
-- 資料表索引 `announcement_reads`
--
ALTER TABLE `announcement_reads`
  ADD PRIMARY KEY (`student_id`,`announcement_id`),
  ADD KEY `fk_ar_ann` (`announcement_id`);

--
-- 資料表索引 `assignments`
--
ALTER TABLE `assignments`
  ADD PRIMARY KEY (`id`),
  ADD KEY `idx_asg_class` (`class_name`),
  ADD KEY `idx_asg_student` (`student_id`);

--
-- 資料表索引 `assignment_submissions`
--
ALTER TABLE `assignment_submissions`
  ADD PRIMARY KEY (`student_id`,`assignment_id`),
  ADD KEY `fk_sub_asg` (`assignment_id`);

--
-- 資料表索引 `attendance_records`
--
ALTER TABLE `attendance_records`
  ADD PRIMARY KEY (`id`),
  ADD KEY `idx_att_student_date` (`student_id`,`date`),
  ADD KEY `idx_att_notified` (`notified`);

--
-- 資料表索引 `audit_logs`
--
ALTER TABLE `audit_logs`
  ADD PRIMARY KEY (`log_id`),
  ADD KEY `idx_audit_table_record` (`table_name`,`record_id`);

--
-- 資料表索引 `certificates`
--
ALTER TABLE `certificates`
  ADD PRIMARY KEY (`cert_id`),
  ADD KEY `fk_cert_student` (`student_id`);

--
-- 資料表索引 `checklist_items`
--
ALTER TABLE `checklist_items`
  ADD PRIMARY KEY (`item_id`),
  ADD KEY `fk_chk_cat` (`category_id`);

--
-- 資料表索引 `checklist_progress`
--
ALTER TABLE `checklist_progress`
  ADD PRIMARY KEY (`student_id`,`item_id`,`step_index`),
  ADD KEY `fk_cp_item` (`item_id`);

--
-- 資料表索引 `class_groups`
--
ALTER TABLE `class_groups`
  ADD PRIMARY KEY (`class_name`);

--
-- 資料表索引 `class_group_members`
--
ALTER TABLE `class_group_members`
  ADD PRIMARY KEY (`class_name`,`student_id`),
  ADD KEY `fk_cgm_student` (`student_id`);

--
-- 資料表索引 `class_notices`
--
ALTER TABLE `class_notices`
  ADD PRIMARY KEY (`id`),
  ADD KEY `idx_cn_class` (`class_name`),
  ADD KEY `idx_cn_sender` (`sender_username`);

--
-- 資料表索引 `class_notice_recipients`
--
ALTER TABLE `class_notice_recipients`
  ADD PRIMARY KEY (`notice_id`,`student_id`),
  ADD KEY `fk_cnr_student` (`student_id`);

--
-- 資料表索引 `class_schedule`
--
ALTER TABLE `class_schedule`
  ADD PRIMARY KEY (`id`),
  ADD KEY `idx_sched_class` (`class_name`,`weekday`),
  ADD KEY `idx_sched_student` (`student_id`,`weekday`);

--
-- 資料表索引 `conduct_evaluations`
--
ALTER TABLE `conduct_evaluations`
  ADD PRIMARY KEY (`student_id`,`semester`);

--
-- 資料表索引 `conduct_records`
--
ALTER TABLE `conduct_records`
  ADD PRIMARY KEY (`id`),
  ADD KEY `idx_conduct_student` (`student_id`,`semester`);

--
-- 資料表索引 `conduct_settings`
--
ALTER TABLE `conduct_settings`
  ADD PRIMARY KEY (`id`);

--
-- 資料表索引 `counseling_records`
--
ALTER TABLE `counseling_records`
  ADD PRIMARY KEY (`id`),
  ADD KEY `idx_counsel_student` (`student_id`,`talk_date`),
  ADD KEY `idx_counsel_class` (`class_name`);

--
-- 資料表索引 `course_changes`
--
ALTER TABLE `course_changes`
  ADD PRIMARY KEY (`id`),
  ADD KEY `idx_class` (`class_name`),
  ADD KEY `idx_orig_date` (`orig_date`);

--
-- 資料表索引 `course_map`
--
ALTER TABLE `course_map`
  ADD PRIMARY KEY (`course_id`),
  ADD KEY `fk_course_prereq` (`prerequisite_id`),
  ADD KEY `fk_course_dept` (`dept_id`);

--
-- 資料表索引 `deadlines`
--
ALTER TABLE `deadlines`
  ADD PRIMARY KEY (`deadline_id`),
  ADD KEY `fk_deadline_dept` (`applies_to_dept`);

--
-- 資料表索引 `departments`
--
ALTER TABLE `departments`
  ADD PRIMARY KEY (`dept_id`);

--
-- 資料表索引 `dorm_applications`
--
ALTER TABLE `dorm_applications`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `uq_dorm_student_semester` (`student_id`,`semester`);

--
-- 資料表索引 `events`
--
ALTER TABLE `events`
  ADD PRIMARY KEY (`id`);

--
-- 資料表索引 `event_registrations`
--
ALTER TABLE `event_registrations`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `uq_checkin_code` (`checkin_code`),
  ADD KEY `idx_event_status` (`event_id`,`status`);

--
-- 資料表索引 `faculty_profiles`
--
ALTER TABLE `faculty_profiles`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `uk_faculty_name` (`name`);

--
-- 資料表索引 `graduation_requirements`
--
ALTER TABLE `graduation_requirements`
  ADD PRIMARY KEY (`req_id`),
  ADD UNIQUE KEY `uk_grad_dept` (`dept_id`);

--
-- 資料表索引 `knowledge_base`
--
ALTER TABLE `knowledge_base`
  ADD PRIMARY KEY (`id`),
  ADD KEY `fk_kb_category` (`category_id`);

--
-- 資料表索引 `knowledge_categories`
--
ALTER TABLE `knowledge_categories`
  ADD PRIMARY KEY (`category_id`);

--
-- 資料表索引 `leave_requests`
--
ALTER TABLE `leave_requests`
  ADD PRIMARY KEY (`id`),
  ADD KEY `idx_leave_student` (`student_id`,`submitted_at`);

--
-- 資料表索引 `lockers`
--
ALTER TABLE `lockers`
  ADD PRIMARY KEY (`locker_id`);

--
-- 資料表索引 `meetings`
--
ALTER TABLE `meetings`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `uq_invite_code` (`invite_code`),
  ADD KEY `idx_start` (`start_at`);

--
-- 資料表索引 `meeting_members`
--
ALTER TABLE `meeting_members`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `uq_meeting_member` (`meeting_id`,`member_key`),
  ADD KEY `idx_member` (`member_key`);

--
-- 資料表索引 `moodle_links`
--
ALTER TABLE `moodle_links`
  ADD PRIMARY KEY (`student_id`);

--
-- 資料表索引 `notification_log`
--
ALTER TABLE `notification_log`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `uk_notify` (`student_id`,`notify_type`,`ref_key`,`recipient_role`);

--
-- 資料表索引 `online_applications`
--
ALTER TABLE `online_applications`
  ADD PRIMARY KEY (`id`),
  ADD KEY `idx_app_student` (`student_id`,`submitted_at`),
  ADD KEY `idx_app_status` (`status`,`current_stage`);

--
-- 資料表索引 `report_download_logs`
--
ALTER TABLE `report_download_logs`
  ADD PRIMARY KEY (`id`),
  ADD KEY `idx_rdl_file` (`file_id`);

--
-- 資料表索引 `report_favorites`
--
ALTER TABLE `report_favorites`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `uq_file_user` (`file_id`,`user_key`);

--
-- 資料表索引 `report_files`
--
ALTER TABLE `report_files`
  ADD PRIMARY KEY (`id`),
  ADD KEY `idx_category` (`category`);

--
-- 資料表索引 `report_view_logs`
--
ALTER TABLE `report_view_logs`
  ADD PRIMARY KEY (`id`),
  ADD KEY `idx_rvl_file` (`file_id`);

--
-- 資料表索引 `room_bookings`
--
ALTER TABLE `room_bookings`
  ADD PRIMARY KEY (`id`),
  ADD KEY `idx_room_date` (`room_id`,`date`);

--
-- 資料表索引 `scholarships`
--
ALTER TABLE `scholarships`
  ADD PRIMARY KEY (`id`),
  ADD KEY `idx_scholarship_deadline` (`deadline`);

--
-- 資料表索引 `search_feedback`
--
ALTER TABLE `search_feedback`
  ADD PRIMARY KEY (`feedback_id`),
  ADD KEY `fk_fb_kb` (`kb_id`);

--
-- 資料表索引 `search_logs`
--
ALTER TABLE `search_logs`
  ADD PRIMARY KEY (`id`),
  ADD KEY `idx_search_created` (`created_at`),
  ADD KEY `idx_search_matched_query` (`matched`,`query`);

--
-- 資料表索引 `self_reviews`
--
ALTER TABLE `self_reviews`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `uk_review_student_semester` (`student_id`,`semester`);

--
-- 資料表索引 `students`
--
ALTER TABLE `students`
  ADD PRIMARY KEY (`student_id`),
  ADD KEY `fk_students_dept` (`dept_id`);

--
-- 資料表索引 `student_credits`
--
ALTER TABLE `student_credits`
  ADD PRIMARY KEY (`credit_id`),
  ADD KEY `fk_credits_student` (`student_id`),
  ADD KEY `fk_credits_course` (`course_id`);

--
-- 資料表索引 `student_privacy_settings`
--
ALTER TABLE `student_privacy_settings`
  ADD PRIMARY KEY (`setting_id`),
  ADD UNIQUE KEY `uk_privacy_student` (`student_id`);

--
-- 資料表索引 `student_records`
--
ALTER TABLE `student_records`
  ADD PRIMARY KEY (`record_id`),
  ADD KEY `idx_records_student` (`student_id`,`record_date`);

--
-- 資料表索引 `synonym_dictionary`
--
ALTER TABLE `synonym_dictionary`
  ADD PRIMARY KEY (`synonym_id`),
  ADD KEY `fk_synonym_cat` (`category_id`);

--
-- 資料表索引 `teacher_directory`
--
ALTER TABLE `teacher_directory`
  ADD PRIMARY KEY (`id`),
  ADD KEY `idx_name` (`name`);

--
-- 資料表索引 `unmatched_queries`
--
ALTER TABLE `unmatched_queries`
  ADD PRIMARY KEY (`query_id`),
  ADD UNIQUE KEY `uk_query_text` (`query_text`);

--
-- 資料表索引 `users`
--
ALTER TABLE `users`
  ADD PRIMARY KEY (`user_id`),
  ADD UNIQUE KEY `uk_username` (`username`),
  ADD KEY `fk_users_student` (`student_id`);

--
-- 資料表索引 `user_preferences`
--
ALTER TABLE `user_preferences`
  ADD PRIMARY KEY (`username`),
  ADD KEY `fk_pref_dept` (`dept_id`);

--
-- 資料表索引 `visitor_logs`
--
ALTER TABLE `visitor_logs`
  ADD PRIMARY KEY (`log_id`);

--
-- 資料表索引 `visit_bookings`
--
ALTER TABLE `visit_bookings`
  ADD PRIMARY KEY (`id`),
  ADD KEY `idx_date_slot` (`date`,`slot`);

--
-- 在傾印的資料表使用自動遞增(AUTO_INCREMENT)
--

--
-- 使用資料表自動遞增(AUTO_INCREMENT) `academic_calendar`
--
ALTER TABLE `academic_calendar`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=6;

--
-- 使用資料表自動遞增(AUTO_INCREMENT) `advisor_messages`
--
ALTER TABLE `advisor_messages`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=2;

--
-- 使用資料表自動遞增(AUTO_INCREMENT) `admin_cases`
--
ALTER TABLE `admin_cases`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=54;

--
-- 使用資料表自動遞增(AUTO_INCREMENT) `anniversary_events`
--
ALTER TABLE `anniversary_events`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=2;

--
-- 使用資料表自動遞增(AUTO_INCREMENT) `anniversary_wishes`
--
ALTER TABLE `anniversary_wishes`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT;

--
-- 使用資料表自動遞增(AUTO_INCREMENT) `announcements`
--
ALTER TABLE `announcements`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=8;

--
-- 使用資料表自動遞增(AUTO_INCREMENT) `assignments`
--
ALTER TABLE `assignments`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=8;

--
-- 使用資料表自動遞增(AUTO_INCREMENT) `attendance_records`
--
ALTER TABLE `attendance_records`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=308;

--
-- 使用資料表自動遞增(AUTO_INCREMENT) `audit_logs`
--
ALTER TABLE `audit_logs`
  MODIFY `log_id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=158;

--
-- 使用資料表自動遞增(AUTO_INCREMENT) `certificates`
--
ALTER TABLE `certificates`
  MODIFY `cert_id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=218;

--
-- 使用資料表自動遞增(AUTO_INCREMENT) `checklist_items`
--
ALTER TABLE `checklist_items`
  MODIFY `item_id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=6;

--
-- 使用資料表自動遞增(AUTO_INCREMENT) `class_notices`
--
ALTER TABLE `class_notices`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=33;

--
-- 使用資料表自動遞增(AUTO_INCREMENT) `class_schedule`
--
ALTER TABLE `class_schedule`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=92;

--
-- 使用資料表自動遞增(AUTO_INCREMENT) `conduct_records`
--
ALTER TABLE `conduct_records`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT;

--
-- 使用資料表自動遞增(AUTO_INCREMENT) `counseling_records`
--
ALTER TABLE `counseling_records`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT;

--
-- 使用資料表自動遞增(AUTO_INCREMENT) `course_changes`
--
ALTER TABLE `course_changes`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=2;

--
-- 使用資料表自動遞增(AUTO_INCREMENT) `deadlines`
--
ALTER TABLE `deadlines`
  MODIFY `deadline_id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=7;

--
-- 使用資料表自動遞增(AUTO_INCREMENT) `dorm_applications`
--
ALTER TABLE `dorm_applications`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=10;

--
-- 使用資料表自動遞增(AUTO_INCREMENT) `events`
--
ALTER TABLE `events`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=11;

--
-- 使用資料表自動遞增(AUTO_INCREMENT) `event_registrations`
--
ALTER TABLE `event_registrations`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=14;

--
-- 使用資料表自動遞增(AUTO_INCREMENT) `faculty_profiles`
--
ALTER TABLE `faculty_profiles`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=35;

--
-- 使用資料表自動遞增(AUTO_INCREMENT) `graduation_requirements`
--
ALTER TABLE `graduation_requirements`
  MODIFY `req_id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=4;

--
-- 使用資料表自動遞增(AUTO_INCREMENT) `knowledge_base`
--
ALTER TABLE `knowledge_base`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=6;

--
-- 使用資料表自動遞增(AUTO_INCREMENT) `knowledge_categories`
--
ALTER TABLE `knowledge_categories`
  MODIFY `category_id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=5;

--
-- 使用資料表自動遞增(AUTO_INCREMENT) `leave_requests`
--
ALTER TABLE `leave_requests`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=7;

--
-- 使用資料表自動遞增(AUTO_INCREMENT) `meetings`
--
ALTER TABLE `meetings`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT;

--
-- 使用資料表自動遞增(AUTO_INCREMENT) `meeting_members`
--
ALTER TABLE `meeting_members`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT;

--
-- 使用資料表自動遞增(AUTO_INCREMENT) `notification_log`
--
ALTER TABLE `notification_log`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=13;

--
-- 使用資料表自動遞增(AUTO_INCREMENT) `online_applications`
--
ALTER TABLE `online_applications`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT;

--
-- 使用資料表自動遞增(AUTO_INCREMENT) `report_download_logs`
--
ALTER TABLE `report_download_logs`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=2;

--
-- 使用資料表自動遞增(AUTO_INCREMENT) `report_favorites`
--
ALTER TABLE `report_favorites`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=2;

--
-- 使用資料表自動遞增(AUTO_INCREMENT) `report_files`
--
ALTER TABLE `report_files`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=2;

--
-- 使用資料表自動遞增(AUTO_INCREMENT) `report_view_logs`
--
ALTER TABLE `report_view_logs`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT;

--
-- 使用資料表自動遞增(AUTO_INCREMENT) `room_bookings`
--
ALTER TABLE `room_bookings`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=2;

--
-- 使用資料表自動遞增(AUTO_INCREMENT) `scholarships`
--
ALTER TABLE `scholarships`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=11;

--
-- 使用資料表自動遞增(AUTO_INCREMENT) `search_feedback`
--
ALTER TABLE `search_feedback`
  MODIFY `feedback_id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=5;

--
-- 使用資料表自動遞增(AUTO_INCREMENT) `search_logs`
--
ALTER TABLE `search_logs`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=11;

--
-- 使用資料表自動遞增(AUTO_INCREMENT) `self_reviews`
--
ALTER TABLE `self_reviews`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT;

--
-- 使用資料表自動遞增(AUTO_INCREMENT) `student_credits`
--
ALTER TABLE `student_credits`
  MODIFY `credit_id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=2117;

--
-- 使用資料表自動遞增(AUTO_INCREMENT) `student_privacy_settings`
--
ALTER TABLE `student_privacy_settings`
  MODIFY `setting_id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=4;

--
-- 使用資料表自動遞增(AUTO_INCREMENT) `student_records`
--
ALTER TABLE `student_records`
  MODIFY `record_id` int(11) NOT NULL AUTO_INCREMENT;

--
-- 使用資料表自動遞增(AUTO_INCREMENT) `synonym_dictionary`
--
ALTER TABLE `synonym_dictionary`
  MODIFY `synonym_id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=15;

--
-- 使用資料表自動遞增(AUTO_INCREMENT) `teacher_directory`
--
ALTER TABLE `teacher_directory`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=35;

--
-- 使用資料表自動遞增(AUTO_INCREMENT) `unmatched_queries`
--
ALTER TABLE `unmatched_queries`
  MODIFY `query_id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=13;

--
-- 使用資料表自動遞增(AUTO_INCREMENT) `users`
--
ALTER TABLE `users`
  MODIFY `user_id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=169;

--
-- 使用資料表自動遞增(AUTO_INCREMENT) `visitor_logs`
--
ALTER TABLE `visitor_logs`
  MODIFY `log_id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=5;

--
-- 使用資料表自動遞增(AUTO_INCREMENT) `visit_bookings`
--
ALTER TABLE `visit_bookings`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=2;

--
-- 已傾印資料表的限制式
--

--
-- 使用資料表自動遞增(AUTO_INCREMENT) `counseling_records`
--
ALTER TABLE `counseling_records`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=5;

--
-- 使用資料表自動遞增(AUTO_INCREMENT) `student_records`
--
ALTER TABLE `student_records`
  MODIFY `record_id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=162;

--
-- 資料表的限制式 `academic_calendar`
--
ALTER TABLE `academic_calendar`
  ADD CONSTRAINT `fk_cal_checklist` FOREIGN KEY (`related_checklist_id`) REFERENCES `checklist_items` (`item_id`) ON DELETE SET NULL;

--
-- 資料表的限制式 `anniversary_wishes`
--
ALTER TABLE `anniversary_wishes`
  ADD CONSTRAINT `fk_wish_event` FOREIGN KEY (`event_id`) REFERENCES `anniversary_events` (`id`) ON DELETE CASCADE;

--
-- 資料表的限制式 `announcement_reads`
--
ALTER TABLE `announcement_reads`
  ADD CONSTRAINT `fk_ar_ann` FOREIGN KEY (`announcement_id`) REFERENCES `announcements` (`id`) ON DELETE CASCADE,
  ADD CONSTRAINT `fk_ar_student` FOREIGN KEY (`student_id`) REFERENCES `students` (`student_id`) ON DELETE CASCADE;

--
-- 資料表的限制式 `assignments`
--
ALTER TABLE `assignments`
  ADD CONSTRAINT `fk_asg_student` FOREIGN KEY (`student_id`) REFERENCES `students` (`student_id`) ON DELETE CASCADE;

--
-- 資料表的限制式 `assignment_submissions`
--
ALTER TABLE `assignment_submissions`
  ADD CONSTRAINT `fk_sub_asg` FOREIGN KEY (`assignment_id`) REFERENCES `assignments` (`id`) ON DELETE CASCADE,
  ADD CONSTRAINT `fk_sub_student` FOREIGN KEY (`student_id`) REFERENCES `students` (`student_id`) ON DELETE CASCADE;

--
-- 資料表的限制式 `attendance_records`
--
ALTER TABLE `attendance_records`
  ADD CONSTRAINT `fk_att_student` FOREIGN KEY (`student_id`) REFERENCES `students` (`student_id`) ON DELETE CASCADE;

--
-- 資料表的限制式 `certificates`
--
ALTER TABLE `certificates`
  ADD CONSTRAINT `fk_cert_student` FOREIGN KEY (`student_id`) REFERENCES `students` (`student_id`) ON DELETE CASCADE;

--
-- 資料表的限制式 `checklist_items`
--
ALTER TABLE `checklist_items`
  ADD CONSTRAINT `fk_chk_cat` FOREIGN KEY (`category_id`) REFERENCES `knowledge_categories` (`category_id`) ON DELETE SET NULL;

--
-- 資料表的限制式 `checklist_progress`
--
ALTER TABLE `checklist_progress`
  ADD CONSTRAINT `fk_cp_item` FOREIGN KEY (`item_id`) REFERENCES `checklist_items` (`item_id`) ON DELETE CASCADE,
  ADD CONSTRAINT `fk_cp_student` FOREIGN KEY (`student_id`) REFERENCES `students` (`student_id`) ON DELETE CASCADE;

--
-- 資料表的限制式 `class_group_members`
--
ALTER TABLE `class_group_members`
  ADD CONSTRAINT `fk_cgm_class` FOREIGN KEY (`class_name`) REFERENCES `class_groups` (`class_name`) ON DELETE CASCADE ON UPDATE CASCADE,
  ADD CONSTRAINT `fk_cgm_student` FOREIGN KEY (`student_id`) REFERENCES `students` (`student_id`) ON DELETE CASCADE ON UPDATE CASCADE;

--
-- 資料表的限制式 `class_notices`
--
ALTER TABLE `class_notices`
  ADD CONSTRAINT `fk_cn_class` FOREIGN KEY (`class_name`) REFERENCES `class_groups` (`class_name`) ON UPDATE CASCADE;

--
-- 資料表的限制式 `class_notice_recipients`
--
ALTER TABLE `class_notice_recipients`
  ADD CONSTRAINT `fk_cnr_notice` FOREIGN KEY (`notice_id`) REFERENCES `class_notices` (`id`) ON DELETE CASCADE,
  ADD CONSTRAINT `fk_cnr_student` FOREIGN KEY (`student_id`) REFERENCES `students` (`student_id`) ON DELETE CASCADE ON UPDATE CASCADE;

--
-- 資料表的限制式 `class_schedule`
--
ALTER TABLE `class_schedule`
  ADD CONSTRAINT `fk_sched_student` FOREIGN KEY (`student_id`) REFERENCES `students` (`student_id`) ON DELETE CASCADE;

--
-- 資料表的限制式 `conduct_evaluations`
--
ALTER TABLE `conduct_evaluations`
  ADD CONSTRAINT `fk_conduct_eval_student` FOREIGN KEY (`student_id`) REFERENCES `students` (`student_id`) ON DELETE CASCADE;

--
-- 資料表的限制式 `conduct_records`
--
ALTER TABLE `conduct_records`
  ADD CONSTRAINT `fk_conduct_student` FOREIGN KEY (`student_id`) REFERENCES `students` (`student_id`) ON DELETE CASCADE;

--
-- 資料表的限制式 `counseling_records`
--
ALTER TABLE `counseling_records`
  ADD CONSTRAINT `fk_counsel_student` FOREIGN KEY (`student_id`) REFERENCES `students` (`student_id`) ON DELETE CASCADE ON UPDATE CASCADE;

--
-- 資料表的限制式 `course_map`
--
ALTER TABLE `course_map`
  ADD CONSTRAINT `fk_course_dept` FOREIGN KEY (`dept_id`) REFERENCES `departments` (`dept_id`) ON UPDATE CASCADE,
  ADD CONSTRAINT `fk_course_prereq` FOREIGN KEY (`prerequisite_id`) REFERENCES `course_map` (`course_id`) ON DELETE SET NULL;

--
-- 資料表的限制式 `deadlines`
--
ALTER TABLE `deadlines`
  ADD CONSTRAINT `fk_deadline_dept` FOREIGN KEY (`applies_to_dept`) REFERENCES `departments` (`dept_id`) ON DELETE SET NULL;

--
-- 資料表的限制式 `dorm_applications`
--
ALTER TABLE `dorm_applications`
  ADD CONSTRAINT `fk_dorm_student` FOREIGN KEY (`student_id`) REFERENCES `students` (`student_id`) ON UPDATE CASCADE;

--
-- 資料表的限制式 `event_registrations`
--
ALTER TABLE `event_registrations`
  ADD CONSTRAINT `fk_reg_event` FOREIGN KEY (`event_id`) REFERENCES `events` (`id`) ON DELETE CASCADE;

--
-- 資料表的限制式 `graduation_requirements`
--
ALTER TABLE `graduation_requirements`
  ADD CONSTRAINT `fk_grad_dept` FOREIGN KEY (`dept_id`) REFERENCES `departments` (`dept_id`) ON UPDATE CASCADE;

--
-- 資料表的限制式 `knowledge_base`
--
ALTER TABLE `knowledge_base`
  ADD CONSTRAINT `fk_kb_category` FOREIGN KEY (`category_id`) REFERENCES `knowledge_categories` (`category_id`) ON UPDATE CASCADE;

--
-- 資料表的限制式 `leave_requests`
--
ALTER TABLE `leave_requests`
  ADD CONSTRAINT `fk_leave_student` FOREIGN KEY (`student_id`) REFERENCES `students` (`student_id`) ON DELETE CASCADE;

--
-- 資料表的限制式 `meeting_members`
--
ALTER TABLE `meeting_members`
  ADD CONSTRAINT `fk_meeting_member` FOREIGN KEY (`meeting_id`) REFERENCES `meetings` (`id`) ON DELETE CASCADE;

--
-- 資料表的限制式 `moodle_links`
--
ALTER TABLE `moodle_links`
  ADD CONSTRAINT `fk_moodle_links_student` FOREIGN KEY (`student_id`) REFERENCES `students` (`student_id`) ON DELETE CASCADE;

--
-- 資料表的限制式 `notification_log`
--
ALTER TABLE `notification_log`
  ADD CONSTRAINT `fk_notify_student` FOREIGN KEY (`student_id`) REFERENCES `students` (`student_id`) ON DELETE CASCADE;

--
-- 資料表的限制式 `online_applications`
--
ALTER TABLE `online_applications`
  ADD CONSTRAINT `fk_app_student` FOREIGN KEY (`student_id`) REFERENCES `students` (`student_id`) ON DELETE CASCADE;

--
-- 資料表的限制式 `search_feedback`
--
ALTER TABLE `search_feedback`
  ADD CONSTRAINT `fk_fb_kb` FOREIGN KEY (`kb_id`) REFERENCES `knowledge_base` (`id`) ON DELETE SET NULL;

--
-- 資料表的限制式 `self_reviews`
--
ALTER TABLE `self_reviews`
  ADD CONSTRAINT `fk_review_student` FOREIGN KEY (`student_id`) REFERENCES `students` (`student_id`) ON DELETE CASCADE;

--
-- 資料表的限制式 `students`
--
ALTER TABLE `students`
  ADD CONSTRAINT `fk_students_dept` FOREIGN KEY (`dept_id`) REFERENCES `departments` (`dept_id`) ON UPDATE CASCADE;

--
-- 資料表的限制式 `student_credits`
--
ALTER TABLE `student_credits`
  ADD CONSTRAINT `fk_credits_course` FOREIGN KEY (`course_id`) REFERENCES `course_map` (`course_id`) ON DELETE CASCADE,
  ADD CONSTRAINT `fk_credits_student` FOREIGN KEY (`student_id`) REFERENCES `students` (`student_id`) ON DELETE CASCADE;

--
-- 資料表的限制式 `student_privacy_settings`
--
ALTER TABLE `student_privacy_settings`
  ADD CONSTRAINT `fk_privacy_student` FOREIGN KEY (`student_id`) REFERENCES `students` (`student_id`) ON DELETE CASCADE;

--
-- 資料表的限制式 `student_records`
--
ALTER TABLE `student_records`
  ADD CONSTRAINT `fk_records_student` FOREIGN KEY (`student_id`) REFERENCES `students` (`student_id`) ON DELETE CASCADE ON UPDATE CASCADE;

--
-- 資料表的限制式 `synonym_dictionary`
--
ALTER TABLE `synonym_dictionary`
  ADD CONSTRAINT `fk_synonym_cat` FOREIGN KEY (`category_id`) REFERENCES `knowledge_categories` (`category_id`) ON DELETE SET NULL;

--
-- 資料表的限制式 `users`
--
ALTER TABLE `users`
  ADD CONSTRAINT `fk_users_student` FOREIGN KEY (`student_id`) REFERENCES `students` (`student_id`) ON DELETE SET NULL ON UPDATE CASCADE;

--
-- 資料表的限制式 `user_preferences`
--
ALTER TABLE `user_preferences`
  ADD CONSTRAINT `fk_pref_dept` FOREIGN KEY (`dept_id`) REFERENCES `departments` (`dept_id`) ON DELETE SET NULL ON UPDATE CASCADE;
COMMIT;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;

-- =====================================================================
-- 陳奕臻 (111534121) 真實資料：使用者本人提供 (2026-11-30)，取代 seed_classes.py 產生的同學號假資料
-- 重複匯入結果一樣 (先刪後寫)；資管五忠的課表換成 1151 學期正式課表
-- =====================================================================
SET FOREIGN_KEY_CHECKS = 0;
START TRANSACTION;
DELETE FROM `course_map` WHERE `course_id` IN ('5920085', '5343397H', '5341336H', '5344124H');
INSERT INTO `course_map` (`course_id`, `course_name`, `credits`, `prerequisite_id`, `is_required`, `course_type`, `dept_id`) VALUES
('5920085', '體育─球類運動', 1, NULL, 1, '共同必修', 'CS'),
('5343397H', '多媒體製作與應用', 3, NULL, 0, '專業選修', 'CS'),
('5341336H', '生成式人工智慧之應用', 3, NULL, 0, '專業選修', 'CS'),
('5344124H', '作業系統與網路安全實務', 3, NULL, 0, '專業選修', 'CS');
UPDATE `students` SET `full_name` = '陳奕臻', `dept_id` = 'CS', `admission_year` = 111, `class_name` = '資管五忠', `parent_phone` = NULL, `grade_level` = 5, `gpa` = NULL, `conduct_score` = 88, `identity_type` = NULL WHERE `student_id` = '111534121';
INSERT INTO `students` (`student_id`, `full_name`, `dept_id`, `admission_year`, `class_name`, `grade_level`, `conduct_score`) SELECT '111534121', '陳奕臻', 'CS', 111, '資管五忠', 5, 88 FROM DUAL WHERE NOT EXISTS (SELECT 1 FROM `students` WHERE `student_id` = '111534121');
UPDATE `users` SET `full_name` = '陳奕臻' WHERE `student_id` = '111534121' AND `role` = '學生';
INSERT INTO `users` (`username`, `password_hash`, `role`, `student_id`, `full_name`) SELECT '111534121', '123456', '學生', '111534121', '陳奕臻' FROM DUAL WHERE NOT EXISTS (SELECT 1 FROM `users` WHERE `username` = '111534121');
DELETE FROM `student_credits` WHERE `student_id` = '111534121';
INSERT INTO `student_credits` (`student_id`, `course_id`, `semester`, `score`, `is_passed`) VALUES
('111534121', '5341501', '111-1', 91, 1),
('111534121', '5341514', '111-1', 78, 1),
('111534121', '5341901', '111-1', 93, 1),
('111534121', '5341510', '111-1', 90, 1),
('111534121', '5341515', '111-1', 81, 1),
('111534121', '5341518', '111-1', 91, 1),
('111534121', '5341519', '111-1', 74, 1),
('111534121', '5341521', '111-1', 85, 1),
('111534121', '5341524', '111-1', 91, 1),
('111534121', '5340249', '111-1', 64, 1),
('111534121', '5341093', '111-1', 71, 1),
('111534121', '5341602', '111-1', 80, 1),
('111534121', '5341605', '111-1', 70, 1),
('111534121', '5342829', '111-1', 82, 1),
('111534121', '5343346', '111-1', 79, 1),
('111534121', '5345617', '111-1', 93, 1),
('111534121', '5341514B', '111-2', 78, 1),
('111534121', '5341901B', '111-2', 76, 1),
('111534121', '5341515B', '111-2', 76, 1),
('111534121', '5341518B', '111-2', 93, 1),
('111534121', '5341519B', '111-2', 78, 1),
('111534121', '5341524B', '111-2', 81, 1),
('111534121', '5340249B', '111-2', 67, 1),
('111534121', '5341046', '111-2', 96, 1),
('111534121', '5341093B', '111-2', 70, 1),
('111534121', '5341320', '111-2', 70, 1),
('111534121', '5341322', '111-2', 85, 1),
('111534121', '5341602B', '111-2', 75, 1),
('111534121', '5341605B', '111-2', 84, 1),
('111534121', '5342829B', '111-2', 75, 1),
('111534121', '5343346B', '111-2', 95, 1),
('111534121', '5341000', '112-1', 85, 1),
('111534121', '5342901', '112-1', 87, 1),
('111534121', '5341259', '112-1', 89, 1),
('111534121', '5342515', '112-1', 78, 1),
('111534121', '5342520', '112-1', 74, 1),
('111534121', '5342528', '112-1', 75, 1),
('111534121', '5912222', '112-1', 80, 1),
('111534121', '5341117', '112-1', 76, 1),
('111534121', '5342807', '112-1', 97, 1),
('111534121', '5342808', '112-1', 79, 1),
('111534121', '5342809', '112-1', 85, 1),
('111534121', '5342833', '112-1', 88, 1),
('111534121', '5343093', '112-1', 88, 1),
('111534121', '5343096', '112-1', 88, 1),
('111534121', '5340311', '112-1', 76, 1),
('111534121', '5341000B', '112-2', 85, 1),
('111534121', '5342901B', '112-2', 90, 1),
('111534121', '5342508', '112-2', 70, 1),
('111534121', '5342515B', '112-2', 84, 1),
('111534121', '5342528B', '112-2', 89, 1),
('111534121', '5912222B', '112-2', 71, 1),
('111534121', '5915191', '112-2', 96, 1),
('111534121', '5341117B', '112-2', 80, 1),
('111534121', '5342110', '112-2', 84, 1),
('111534121', '5342807B', '112-2', 98, 1),
('111534121', '5342808B', '112-2', 94, 1),
('111534121', '5342833B', '112-2', 95, 1),
('111534121', '5343096B', '112-2', 85, 1),
('111534121', '5125974', '112-2', 95, 1),
('111534121', '5344220H', '112-2', 86, 1),
('111534121', '5343901', '113-1', 85, 1),
('111534121', '5341393', '113-1', 87, 1),
('111534121', '5341506', '113-1', 88, 1),
('111534121', '5920085', '113-1', 70, 1),
('111534121', '5341045', '113-1', 87, 1),
('111534121', '5341332', '113-1', 94, 1),
('111534121', '5342090', '113-1', 81, 1),
('111534121', '5342831', '113-1', 84, 1),
('111534121', '5343113', '113-1', 88, 1),
('111534121', '5344110', '113-1', 82, 1),
('111534121', '5344219', '113-1', 92, 1),
('111534121', '5343397H', '113-1', 80, 1),
('111534121', '5341030', '113-2', 81, 1),
('111534121', '5915424', '113-2', 85, 1),
('111534121', '5920088B', '113-2', 83, 1),
('111534121', '5341045B', '113-2', 91, 1),
('111534121', '5341332B', '113-2', 57, 0),
('111534121', '5342090B', '113-2', 88, 1),
('111534121', '5343117', '113-2', 83, 1),
('111534121', '5343829', '113-2', 86, 1),
('111534121', '5344109', '113-2', 66, 1),
('111534121', '5344123', '113-2', 78, 1),
('111534121', '5343211H', '113-2', 92, 1),
('111534121', '5341332B', '113-3', 85, 1),
('111534121', '5343607', '114-1', 80, 1),
('111534121', '5344100', '114-1', 90, 1),
('111534121', '5344108', '114-1', 68, 1),
('111534121', '5341336H', '114-1', 91, 1),
('111534121', '5343097H', '114-1', 99, 1),
('111534121', '5344124H', '114-1', 88, 1),
('111534121', '5340310', '114-1', 84, 1),
('111534121', '5340312', '114-1', 89, 1),
('111534121', '5344487H', '114-2', 88, 1);
DELETE FROM `student_records` WHERE `student_id` = '111534121';
INSERT INTO `student_records` (`student_id`, `kind`, `item`, `count`, `reason`, `semester`, `record_date`) VALUES
('111534121', '獎懲', '小功', 1, '1142學期擔任資訊管理科學會副會長', '114-2', '2026-06-12'),
('111534121', '獎懲', '嘉獎', 1, '1141學期協助資管科麗山國中社團活動共1次', '114-1', '2025-12-30'),
('111534121', '獎懲', '小功', 1, '1141學期擔任科學會副會長認真負責', '114-1', '2025-12-24'),
('111534121', '獎懲', '嘉獎', 2, '1141學期協助辦理資管科聖誕節、萬聖節、校友回娘家、教師節、迎新活動', '114-1', '2025-12-24'),
('111534121', '獎懲', '小功', 1, '1141學期參加2025年第16屆IIIC國際創新發明競賽獲得銀牌', '114-1', '2025-12-23'),
('111534121', '獎懲', '嘉獎', 2, '1141學期擔總務股長熱心，熱心班級事務', '114-1', '2025-12-22'),
('111534121', '獎懲', '嘉獎', 1, '1141學期參加2025第36屆AERC亞洲智慧型機器人大賽B05機器人向前衝高中高職A組獲得佳作', '114-1', '2025-12-22'),
('111534121', '獎懲', '嘉獎', 2, '1132學期協助辦理資管科聖誕節、證照達人、競賽達人、電競、520活動、大會考活動', '113-2', '2025-06-13'),
('111534121', '獎懲', '嘉獎', 1, '1132學期擔任科學會活動組組員認真負責', '113-2', '2025-06-13'),
('111534121', '獎懲', '嘉獎', 1, '1132學期參加2025第36屆AERC亞洲智慧機器人向前衝獲得佳作', '113-2', '2025-06-13'),
('111534121', '獎懲', '嘉獎', 1, '1132學期JAVA程式語言小老師表現優異', '113-2', '2025-06-10'),
('111534121', '獎懲', '嘉獎', 1, '1131學期協助辦理資管科校友回娘家,萬聖節,教師節活動', '113-1', '2024-12-25'),
('111534121', '獎懲', '嘉獎', 2, '1131擔任總務股長，熱心班級事務。', '113-1', '2024-12-23'),
('111534121', '獎懲', '嘉獎', 1, '1131學期協助資管科11月12日國中技藝班體驗活動', '113-1', '2024-12-16'),
('111534121', '獎懲', '嘉獎', 1, '1131學期參加AERC亞洲機器人運動競技大賽B05 輪型機器人橫衝直撞戰高中高職A組獲得佳作', '113-1', '2024-12-13'),
('111534121', '獎懲', '嘉獎', 2, '1122學期協助資管科永吉國中社團共5次', '112-2', '2024-06-12'),
('111534121', '獎懲', '小功', 1, '1122 學期 擔任班長 確實執行任務 認真負責', '112-2', '2024-06-10'),
('111534121', '獎懲', '嘉獎', 2, '擔任1121新生定向帶班幹部負責盡職、表現良好。', '112-1', '2024-01-02'),
('111534121', '獎懲', '嘉獎', 2, '1121學期協助資管科永吉/南港國中社團課程共6次', '112-1', '2023-12-31'),
('111534121', '獎懲', '嘉獎', 2, '1121學期 擔任班長 認真負責', '112-1', '2023-12-24'),
('111534121', '獎懲', '嘉獎', 2, '1112學期協助資管科永吉國中社團課程5次/國中體驗課程1次', '111-2', '2023-06-08'),
('111534121', '獎懲', '嘉獎', 1, '1112 擔任班長 服務班級', '111-2', '2023-05-31'),
('111534121', '獎懲', '小功', 1, '1112學期升旗全勤(一年級非護理科組團體第一名)', '111-2', '2023-05-30'),
('111534121', '獎懲', '小功', 1, '1112學期升旗全勤(個人)', '111-2', '2023-05-30'),
('111534121', '獎懲', '嘉獎', 2, '1111學期升旗全勤(一年級非護理科組團體第二名)', '111-1', '2022-12-23'),
('111534121', '獎懲', '小功', 1, '1111學期升旗全勤(個人)', '111-1', '2022-12-22');
DELETE FROM `certificates` WHERE `student_id` = '111534121' AND (`file_path` = 'seed_classes.py' OR `file_name` = 'seed_classes.py');
DELETE FROM `attendance_records` WHERE `student_id` = '111534121';
INSERT INTO `attendance_records` (`student_id`, `date`, `course_name`, `type`, `notified`, `hours`) VALUES
('111534121', '2022-12-09', '第1-8節（疫苗假）', '公假', 1, 8),
('111534121', '2023-02-21', '第7-8節', '病假', 1, 2),
('111534121', '2023-03-29', '第5-6節', '公假', 1, 2),
('111534121', '2023-05-29', '第1-8節', '公假', 1, 8),
('111534121', '2023-05-30', '第1-8節', '公假', 1, 8),
('111534121', '2023-05-31', '第1-8節', '公假', 1, 8),
('111534121', '2023-06-01', '第1-8節', '公假', 1, 8),
('111534121', '2023-06-02', '第1-8節', '公假', 1, 8),
('111534121', '2023-12-28', '第1節', '遲到', 1, NULL),
('111534121', '2023-12-29', '第1-8節', '事假', 1, 8),
('111534121', '2024-03-22', '第4-8節', '病假', 1, 5),
('111534121', '2024-03-25', '第7-8節', '公假', 1, 2),
('111534121', '2024-05-23', '第5-8節（生理假）', '病假', 1, 4),
('111534121', '2024-06-20', '第1-7節', '公假', 1, 7),
('111534121', '2024-10-28', '第1節', '病假', 1, 1),
('111534121', '2024-10-28', '第5-8節', '病假', 1, 4),
('111534121', '2024-11-12', '第5-8節', '公假', 1, 4),
('111534121', '2024-11-13', '第1-8節', '公假', 1, 8),
('111534121', '2024-12-02', '第1節', '事假', 1, 1),
('111534121', '2024-12-02', '第5-8節', '事假', 1, 4),
('111534121', '2025-02-18', '第5-7節', '公假', 1, 3),
('111534121', '2025-12-10', '第1-3節', '病假', 1, 3),
('111534121', '2025-12-22', '第5-8節', '公假', 1, 4),
('111534121', '2025-12-26', '第4-7節', '事假', 1, 4),
('111534121', '2025-12-31', '第1-3節', '事假', 1, 3),
('111534121', '2026-09-30', '校部週會', '公假', 1, 2),
('111534121', '2026-09-30', '社團活動', '公假', 1, 2),
('111534121', '2026-10-19', '自習/班週會/教師諮詢時間/證照輔導', '病假', 1, 2),
('111534121', '2026-11-25', '自習/班週會/教師諮詢時間/證照輔導', '公假', 1, 4),
('111534121', '2026-11-25', '校部週會', '公假', 1, 2),
('111534121', '2026-11-25', '社團活動', '公假', 1, 2);
DELETE FROM `class_schedule` WHERE `class_name` = '資管五忠' AND `student_id` IS NULL;
INSERT INTO `class_schedule` (`class_name`, `student_id`, `weekday`, `period_start`, `period_end`, `course_name`, `classroom`, `teacher`) VALUES
('資管五忠', NULL, 1, 1, 2, '自習/班週會/教師諮詢時間/證照輔導', 'C4060', '彭賓鈺'),
('資管五忠', NULL, 1, 3, 8, '自習/班週會/教師諮詢時間/證照輔導', 'C4110', '彭賓鈺'),
('資管五忠', NULL, 2, 1, 2, '自習/班週會/教師諮詢時間/證照輔導', 'C4110', '彭賓鈺'),
('資管五忠', NULL, 2, 3, 4, '進階分類通識外語類(英文)', 'C4110', '歐良秀'),
('資管五忠', NULL, 2, 5, 5, '自習/班週會/教師諮詢時間/證照輔導', 'C4070', '彭賓鈺'),
('資管五忠', NULL, 2, 6, 8, 'AI應用精準管理', 'C3060', '謝樹明'),
('資管五忠', NULL, 3, 1, 4, '自習/班週會/教師諮詢時間/證照輔導', 'C4070', '彭賓鈺'),
('資管五忠', NULL, 3, 5, 6, '校部週會', 'C4110', '彭賓鈺'),
('資管五忠', NULL, 3, 7, 8, '社團活動', 'C4110', '彭賓鈺'),
('資管五忠', NULL, 4, 1, 2, '自習/班週會/教師諮詢時間/證照輔導', 'C4100', '彭賓鈺'),
('資管五忠', NULL, 4, 3, 4, '自習/班週會/教師諮詢時間/證照輔導', NULL, '彭賓鈺'),
('資管五忠', NULL, 4, 5, 6, '自習/班週會/教師諮詢時間/證照輔導', 'C4100', '彭賓鈺'),
('資管五忠', NULL, 4, 7, 8, '資訊安全與智慧財產保護', 'C4110', '張丕白'),
('資管五忠', NULL, 5, 1, 1, '自習/班週會/教師諮詢時間/證照輔導', 'C4110', '彭賓鈺'),
('資管五忠', NULL, 5, 2, 4, '投資管理', 'C4110', '益西曲珍'),
('資管五忠', NULL, 5, 5, 7, '商務智慧數據分析', 'C3050', '彭賓鈺'),
('資管五忠', NULL, 5, 8, 8, '自習/班週會/教師諮詢時間/證照輔導', NULL, '彭賓鈺'),
('資管五忠', NULL, 6, 1, 1, '實務專題', 'C2060', '周建羽');
COMMIT;
SET FOREIGN_KEY_CHECKS = 1;


SET FOREIGN_KEY_CHECKS = 0;
START TRANSACTION;
INSERT IGNORE INTO `course_map` (`course_id`, `course_name`, `credits`, `prerequisite_id`, `is_required`, `course_type`, `dept_id`) VALUES
('5920085', '體育─球類運動', 1, NULL, 1, '共同必修', 'CS'),
('5343397H', '多媒體製作與應用', 3, NULL, 0, '專業選修', 'CS'),
('5341336H', '生成式人工智慧之應用', 3, NULL, 0, '專業選修', 'CS'),
('5344124H', '作業系統與網路安全實務', 3, NULL, 0, '專業選修', 'CS');
UPDATE `students` SET `full_name` = '陳奕臻', `dept_id` = 'CS', `admission_year` = 111, `class_name` = '資管五忠', `parent_phone` = NULL, `grade_level` = 5, `gpa` = NULL, `conduct_score` = 88, `identity_type` = NULL WHERE `student_id` = '111534121';
INSERT INTO `students` (`student_id`, `full_name`, `dept_id`, `admission_year`, `class_name`, `grade_level`, `conduct_score`) SELECT '111534121', '陳奕臻', 'CS', 111, '資管五忠', 5, 88 FROM DUAL WHERE NOT EXISTS (SELECT 1 FROM `students` WHERE `student_id` = '111534121');
UPDATE `users` SET `full_name` = '陳奕臻' WHERE `student_id` = '111534121' AND `role` = '學生';
INSERT INTO `users` (`username`, `password_hash`, `role`, `student_id`, `full_name`) SELECT '111534121', '123456', '學生', '111534121', '陳奕臻' FROM DUAL WHERE NOT EXISTS (SELECT 1 FROM `users` WHERE `username` = '111534121');
DELETE FROM `student_credits` WHERE `student_id` = '111534121';
INSERT INTO `student_credits` (`student_id`, `course_id`, `semester`, `score`, `is_passed`) VALUES
('111534121', '5341501', '111-1', 91, 1),
('111534121', '5341514', '111-1', 78, 1),
('111534121', '5341901', '111-1', 93, 1),
('111534121', '5341510', '111-1', 90, 1),
('111534121', '5341515', '111-1', 81, 1),
('111534121', '5341518', '111-1', 91, 1),
('111534121', '5341519', '111-1', 74, 1),
('111534121', '5341521', '111-1', 85, 1),
('111534121', '5341524', '111-1', 91, 1),
('111534121', '5340249', '111-1', 64, 1),
('111534121', '5341093', '111-1', 71, 1),
('111534121', '5341602', '111-1', 80, 1),
('111534121', '5341605', '111-1', 70, 1),
('111534121', '5342829', '111-1', 82, 1),
('111534121', '5343346', '111-1', 79, 1),
('111534121', '5345617', '111-1', 93, 1),
('111534121', '5341514B', '111-2', 78, 1),
('111534121', '5341901B', '111-2', 76, 1),
('111534121', '5341515B', '111-2', 76, 1),
('111534121', '5341518B', '111-2', 93, 1),
('111534121', '5341519B', '111-2', 78, 1),
('111534121', '5341524B', '111-2', 81, 1),
('111534121', '5340249B', '111-2', 67, 1),
('111534121', '5341046', '111-2', 96, 1),
('111534121', '5341093B', '111-2', 70, 1),
('111534121', '5341320', '111-2', 70, 1),
('111534121', '5341322', '111-2', 85, 1),
('111534121', '5341602B', '111-2', 75, 1),
('111534121', '5341605B', '111-2', 84, 1),
('111534121', '5342829B', '111-2', 75, 1),
('111534121', '5343346B', '111-2', 95, 1),
('111534121', '5341000', '112-1', 85, 1),
('111534121', '5342901', '112-1', 87, 1),
('111534121', '5341259', '112-1', 89, 1),
('111534121', '5342515', '112-1', 78, 1),
('111534121', '5342520', '112-1', 74, 1),
('111534121', '5342528', '112-1', 75, 1),
('111534121', '5912222', '112-1', 80, 1),
('111534121', '5341117', '112-1', 76, 1),
('111534121', '5342807', '112-1', 97, 1),
('111534121', '5342808', '112-1', 79, 1),
('111534121', '5342809', '112-1', 85, 1),
('111534121', '5342833', '112-1', 88, 1),
('111534121', '5343093', '112-1', 88, 1),
('111534121', '5343096', '112-1', 88, 1),
('111534121', '5340311', '112-1', 76, 1),
('111534121', '5341000B', '112-2', 85, 1),
('111534121', '5342901B', '112-2', 90, 1),
('111534121', '5342508', '112-2', 70, 1),
('111534121', '5342515B', '112-2', 84, 1),
('111534121', '5342528B', '112-2', 89, 1),
('111534121', '5912222B', '112-2', 71, 1),
('111534121', '5915191', '112-2', 96, 1),
('111534121', '5341117B', '112-2', 80, 1),
('111534121', '5342110', '112-2', 84, 1),
('111534121', '5342807B', '112-2', 98, 1),
('111534121', '5342808B', '112-2', 94, 1),
('111534121', '5342833B', '112-2', 95, 1),
('111534121', '5343096B', '112-2', 85, 1),
('111534121', '5125974', '112-2', 95, 1),
('111534121', '5344220H', '112-2', 86, 1),
('111534121', '5343901', '113-1', 85, 1),
('111534121', '5341393', '113-1', 87, 1),
('111534121', '5341506', '113-1', 88, 1),
('111534121', '5920085', '113-1', 70, 1),
('111534121', '5341045', '113-1', 87, 1),
('111534121', '5341332', '113-1', 94, 1),
('111534121', '5342090', '113-1', 81, 1),
('111534121', '5342831', '113-1', 84, 1),
('111534121', '5343113', '113-1', 88, 1),
('111534121', '5344110', '113-1', 82, 1),
('111534121', '5344219', '113-1', 92, 1),
('111534121', '5343397H', '113-1', 80, 1),
('111534121', '5341030', '113-2', 81, 1),
('111534121', '5915424', '113-2', 85, 1),
('111534121', '5920088B', '113-2', 83, 1),
('111534121', '5341045B', '113-2', 91, 1),
('111534121', '5341332B', '113-2', 57, 0),
('111534121', '5342090B', '113-2', 88, 1),
('111534121', '5343117', '113-2', 83, 1),
('111534121', '5343829', '113-2', 86, 1),
('111534121', '5344109', '113-2', 66, 1),
('111534121', '5344123', '113-2', 78, 1),
('111534121', '5343211H', '113-2', 92, 1),
('111534121', '5341332B', '113-3', 85, 1),
('111534121', '5343607', '114-1', 80, 1),
('111534121', '5344100', '114-1', 90, 1),
('111534121', '5344108', '114-1', 68, 1),
('111534121', '5341336H', '114-1', 91, 1),
('111534121', '5343097H', '114-1', 99, 1),
('111534121', '5344124H', '114-1', 88, 1),
('111534121', '5340310', '114-1', 84, 1),
('111534121', '5340312', '114-1', 89, 1),
('111534121', '5344487H', '114-2', 88, 1);
DELETE FROM `student_records` WHERE `student_id` = '111534121';
INSERT INTO `student_records` (`student_id`, `kind`, `item`, `count`, `reason`, `semester`, `record_date`) VALUES
('111534121', '獎懲', '小功', 1, '1142學期擔任資訊管理科學會副會長', '114-2', '2026-06-12'),
('111534121', '獎懲', '嘉獎', 1, '1141學期協助資管科麗山國中社團活動共1次', '114-1', '2025-12-30'),
('111534121', '獎懲', '小功', 1, '1141學期擔任科學會副會長認真負責', '114-1', '2025-12-24'),
('111534121', '獎懲', '嘉獎', 2, '1141學期協助辦理資管科聖誕節、萬聖節、校友回娘家、教師節、迎新活動', '114-1', '2025-12-24'),
('111534121', '獎懲', '小功', 1, '1141學期參加2025年第16屆IIIC國際創新發明競賽獲得銀牌', '114-1', '2025-12-23'),
('111534121', '獎懲', '嘉獎', 2, '1141學期擔總務股長熱心，熱心班級事務', '114-1', '2025-12-22'),
('111534121', '獎懲', '嘉獎', 1, '1141學期參加2025第36屆AERC亞洲智慧型機器人大賽B05機器人向前衝高中高職A組獲得佳作', '114-1', '2025-12-22'),
('111534121', '獎懲', '嘉獎', 2, '1132學期協助辦理資管科聖誕節、證照達人、競賽達人、電競、520活動、大會考活動', '113-2', '2025-06-13'),
('111534121', '獎懲', '嘉獎', 1, '1132學期擔任科學會活動組組員認真負責', '113-2', '2025-06-13'),
('111534121', '獎懲', '嘉獎', 1, '1132學期參加2025第36屆AERC亞洲智慧機器人向前衝獲得佳作', '113-2', '2025-06-13'),
('111534121', '獎懲', '嘉獎', 1, '1132學期JAVA程式語言小老師表現優異', '113-2', '2025-06-10'),
('111534121', '獎懲', '嘉獎', 1, '1131學期協助辦理資管科校友回娘家,萬聖節,教師節活動', '113-1', '2024-12-25'),
('111534121', '獎懲', '嘉獎', 2, '1131擔任總務股長，熱心班級事務。', '113-1', '2024-12-23'),
('111534121', '獎懲', '嘉獎', 1, '1131學期協助資管科11月12日國中技藝班體驗活動', '113-1', '2024-12-16'),
('111534121', '獎懲', '嘉獎', 1, '1131學期參加AERC亞洲機器人運動競技大賽B05 輪型機器人橫衝直撞戰高中高職A組獲得佳作', '113-1', '2024-12-13'),
('111534121', '獎懲', '嘉獎', 2, '1122學期協助資管科永吉國中社團共5次', '112-2', '2024-06-12'),
('111534121', '獎懲', '小功', 1, '1122 學期 擔任班長 確實執行任務 認真負責', '112-2', '2024-06-10'),
('111534121', '獎懲', '嘉獎', 2, '擔任1121新生定向帶班幹部負責盡職、表現良好。', '112-1', '2024-01-02'),
('111534121', '獎懲', '嘉獎', 2, '1121學期協助資管科永吉/南港國中社團課程共6次', '112-1', '2023-12-31'),
('111534121', '獎懲', '嘉獎', 2, '1121學期 擔任班長 認真負責', '112-1', '2023-12-24'),
('111534121', '獎懲', '嘉獎', 2, '1112學期協助資管科永吉國中社團課程5次/國中體驗課程1次', '111-2', '2023-06-08'),
('111534121', '獎懲', '嘉獎', 1, '1112 擔任班長 服務班級', '111-2', '2023-05-31'),
('111534121', '獎懲', '小功', 1, '1112學期升旗全勤(一年級非護理科組團體第一名)', '111-2', '2023-05-30'),
('111534121', '獎懲', '小功', 1, '1112學期升旗全勤(個人)', '111-2', '2023-05-30'),
('111534121', '獎懲', '嘉獎', 2, '1111學期升旗全勤(一年級非護理科組團體第二名)', '111-1', '2022-12-23'),
('111534121', '獎懲', '小功', 1, '1111學期升旗全勤(個人)', '111-1', '2022-12-22');
DELETE FROM `certificates` WHERE `student_id` = '111534121' AND (`file_path` = 'seed_classes.py' OR `file_name` = 'seed_classes.py');
DELETE FROM `attendance_records` WHERE `student_id` = '111534121';
INSERT INTO `attendance_records` (`id`, `student_id`, `date`, `course_name`, `type`, `notified`, `hours`) VALUES
(308, '111534121', '2022-12-09', '第1-8節（疫苗假）', '公假', 1, 8),
(309, '111534121', '2023-02-21', '第7-8節', '病假', 1, 2),
(310, '111534121', '2023-03-29', '第5-6節', '公假', 1, 2),
(311, '111534121', '2023-05-29', '第1-8節', '公假', 1, 8),
(312, '111534121', '2023-05-30', '第1-8節', '公假', 1, 8),
(313, '111534121', '2023-05-31', '第1-8節', '公假', 1, 8),
(314, '111534121', '2023-06-01', '第1-8節', '公假', 1, 8),
(315, '111534121', '2023-06-02', '第1-8節', '公假', 1, 8),
(316, '111534121', '2023-12-28', '第1節', '遲到', 1, NULL),
(317, '111534121', '2023-12-29', '第1-8節', '事假', 1, 8),
(318, '111534121', '2024-03-22', '第4-8節', '病假', 1, 5),
(319, '111534121', '2024-03-25', '第7-8節', '公假', 1, 2),
(320, '111534121', '2024-05-23', '第5-8節（生理假）', '病假', 1, 4),
(321, '111534121', '2024-06-20', '第1-7節', '公假', 1, 7),
(322, '111534121', '2024-10-28', '第1節', '病假', 1, 1),
(323, '111534121', '2024-10-28', '第5-8節', '病假', 1, 4),
(324, '111534121', '2024-11-12', '第5-8節', '公假', 1, 4),
(325, '111534121', '2024-11-13', '第1-8節', '公假', 1, 8),
(326, '111534121', '2024-12-02', '第1節', '事假', 1, 1),
(327, '111534121', '2024-12-02', '第5-8節', '事假', 1, 4),
(328, '111534121', '2025-02-18', '第5-7節', '公假', 1, 3),
(329, '111534121', '2025-12-10', '第1-3節', '病假', 1, 3),
(330, '111534121', '2025-12-22', '第5-8節', '公假', 1, 4),
(331, '111534121', '2025-12-26', '第4-7節', '事假', 1, 4),
(332, '111534121', '2025-12-31', '第1-3節', '事假', 1, 3),
(333, '111534121', '2026-09-30', '校部週會', '公假', 1, 2),
(334, '111534121', '2026-09-30', '社團活動', '公假', 1, 2),
(335, '111534121', '2026-10-19', '自習/班週會/教師諮詢時間/證照輔導', '病假', 1, 2),
(336, '111534121', '2026-11-25', '自習/班週會/教師諮詢時間/證照輔導', '公假', 1, 4),
(337, '111534121', '2026-11-25', '校部週會', '公假', 1, 2),
(338, '111534121', '2026-11-25', '社團活動', '公假', 1, 2);
DELETE FROM `class_schedule` WHERE `class_name` = '資管五忠' AND `student_id` IS NULL;
INSERT INTO `class_schedule` (`id`, `class_name`, `student_id`, `weekday`, `period_start`, `period_end`, `course_name`, `classroom`, `teacher`) VALUES
(92, '資管五忠', NULL, 1, 1, 2, '自習/班週會/教師諮詢時間/證照輔導', 'C4060', '彭賓鈺'),
(93, '資管五忠', NULL, 1, 3, 8, '自習/班週會/教師諮詢時間/證照輔導', 'C4110', '彭賓鈺'),
(94, '資管五忠', NULL, 2, 1, 2, '自習/班週會/教師諮詢時間/證照輔導', 'C4110', '彭賓鈺'),
(95, '資管五忠', NULL, 2, 3, 4, '進階分類通識外語類(英文)', 'C4110', '歐良秀'),
(96, '資管五忠', NULL, 2, 5, 5, '自習/班週會/教師諮詢時間/證照輔導', 'C4070', '彭賓鈺'),
(97, '資管五忠', NULL, 2, 6, 8, 'AI應用精準管理', 'C3060', '謝樹明'),
(98, '資管五忠', NULL, 3, 1, 4, '自習/班週會/教師諮詢時間/證照輔導', 'C4070', '彭賓鈺'),
(99, '資管五忠', NULL, 3, 5, 6, '校部週會', 'C4110', '彭賓鈺'),
(100, '資管五忠', NULL, 3, 7, 8, '社團活動', 'C4110', '彭賓鈺'),
(101, '資管五忠', NULL, 4, 1, 2, '自習/班週會/教師諮詢時間/證照輔導', 'C4100', '彭賓鈺'),
(102, '資管五忠', NULL, 4, 3, 4, '自習/班週會/教師諮詢時間/證照輔導', NULL, '彭賓鈺'),
(103, '資管五忠', NULL, 4, 5, 6, '自習/班週會/教師諮詢時間/證照輔導', 'C4100', '彭賓鈺'),
(104, '資管五忠', NULL, 4, 7, 8, '資訊安全與智慧財產保護', 'C4110', '張丕白'),
(105, '資管五忠', NULL, 5, 1, 1, '自習/班週會/教師諮詢時間/證照輔導', 'C4110', '彭賓鈺'),
(106, '資管五忠', NULL, 5, 2, 4, '投資管理', 'C4110', '益西曲珍'),
(107, '資管五忠', NULL, 5, 5, 7, '商務智慧數據分析', 'C3050', '彭賓鈺'),
(108, '資管五忠', NULL, 5, 8, 8, '自習/班週會/教師諮詢時間/證照輔導', NULL, '彭賓鈺'),
(109, '資管五忠', NULL, 6, 1, 1, '實務專題', 'C2060', '周建羽');
COMMIT;
SET FOREIGN_KEY_CHECKS = 1;

-- =====================================================================
-- 呂泑禎 (111534130) 真實資料：使用者本人提供 (2026-11-30)
-- 新帳號 (原本不存在)；缺曠記錄因截圖是逐節格子不易正確判讀，先不匯入
-- =====================================================================
SET FOREIGN_KEY_CHECKS = 0;
START TRANSACTION;
INSERT IGNORE INTO `course_map` (`course_id`, `course_name`, `credits`, `prerequisite_id`, `is_required`, `course_type`, `dept_id`) VALUES
('5915125', '一年英文', 2, NULL, 1, '共同必修', 'CS');
INSERT INTO `students` (`student_id`, `full_name`, `dept_id`, `admission_year`, `class_name`, `parent_phone`, `grade_level`, `gpa`, `conduct_score`, `identity_type`) SELECT '111534130', '呂泑禎', 'CS', 111, '資管五忠', NULL, 5, NULL, 87, NULL FROM DUAL WHERE NOT EXISTS (SELECT 1 FROM `students` WHERE `student_id` = '111534130');
INSERT INTO `users` (`username`, `password_hash`, `role`, `student_id`, `full_name`) SELECT '111534130', '123456', '學生', '111534130', '呂泑禎' FROM DUAL WHERE NOT EXISTS (SELECT 1 FROM `users` WHERE `username` = '111534130');
DELETE FROM `student_credits` WHERE `student_id` = '111534130';
INSERT INTO `student_credits` (`student_id`, `course_id`, `semester`, `score`, `is_passed`) VALUES
('111534130', '5341501', '111-1', 90, 1),
('111534130', '5341514', '111-1', 75, 1),
('111534130', '5341901', '111-1', 84, 1),
('111534130', '5341510', '111-1', 85, 1),
('111534130', '5341515', '111-1', 76, 1),
('111534130', '5341518', '111-1', 80, 1),
('111534130', '5341519', '111-1', 35, 0),
('111534130', '5341521', '111-1', 83, 1),
('111534130', '5341524', '111-1', 71, 1),
('111534130', '5340249', '111-1', 62, 1),
('111534130', '5341093', '111-1', 68, 1),
('111534130', '5341602', '111-1', 70, 1),
('111534130', '5341605', '111-1', 81, 1),
('111534130', '5342829', '111-1', 72, 1),
('111534130', '5343346', '111-1', 63, 1),
('111534130', '5345617', '111-1', 95, 1),
('111534130', '5341514B', '111-2', 71, 1),
('111534130', '5341901B', '111-2', 87, 1),
('111534130', '5341515B', '111-2', 71, 1),
('111534130', '5341518B', '111-2', 82, 1),
('111534130', '5341519B', '111-2', 43, 0),
('111534130', '5341524B', '111-2', 66, 1),
('111534130', '5340249B', '111-2', 71, 1),
('111534130', '5341046', '111-2', 60, 1),
('111534130', '5341093B', '111-2', 50, 0),
('111534130', '5341320', '111-2', 90, 1),
('111534130', '5341322', '111-2', 83, 1),
('111534130', '5341602B', '111-2', 60, 1),
('111534130', '5341605B', '111-2', 100, 1),
('111534130', '5342829B', '111-2', 60, 1),
('111534130', '5343346B', '111-2', 60, 1),
('111534130', '5341000', '112-1', 85, 1),
('111534130', '5342901', '112-1', 84, 1),
('111534130', '5341259', '112-1', 84, 1),
('111534130', '5342515', '112-1', 81, 1),
('111534130', '5342520', '112-1', 75, 1),
('111534130', '5342528', '112-1', 69, 1),
('111534130', '5912222', '112-1', 64, 1),
('111534130', '5341117', '112-1', 85, 1),
('111534130', '5342807', '112-1', 98, 1),
('111534130', '5342808', '112-1', 81, 1),
('111534130', '5342809', '112-1', 85, 1),
('111534130', '5342833', '112-1', 95, 1),
('111534130', '5343093', '112-1', 63, 1),
('111534130', '5343096', '112-1', 89, 1),
('111534130', '5341000B', '112-2', 85, 1),
('111534130', '5342901B', '112-2', 87, 1),
('111534130', '5342508', '112-2', 55, 0),
('111534130', '5342515B', '112-2', 70, 1),
('111534130', '5342528B', '112-2', 72, 1),
('111534130', '5912222B', '112-2', 62, 1),
('111534130', '5915191', '112-2', 64, 1),
('111534130', '5341117B', '112-2', 60, 1),
('111534130', '5342110', '112-2', 66, 1),
('111534130', '5342807B', '112-2', 69, 1),
('111534130', '5342808B', '112-2', 84, 1),
('111534130', '5342833B', '112-2', 60, 1),
('111534130', '5343096B', '112-2', 60, 1),
('111534130', '5343901', '113-1', 85, 1),
('111534130', '5341393', '113-1', 90, 1),
('111534130', '5341506', '113-1', 93, 1),
('111534130', '5920085', '113-1', 77, 1),
('111534130', '5341045', '113-1', 81, 1),
('111534130', '5341332', '113-1', 62, 1),
('111534130', '5342090', '113-1', 75, 1),
('111534130', '5342831', '113-1', 82, 1),
('111534130', '5343113', '113-1', 64, 1),
('111534130', '5344110', '113-1', 72, 1),
('111534130', '5344219', '113-1', 93, 1),
('111534130', '5341030', '113-2', 82, 1),
('111534130', '5915424', '113-2', 90, 1),
('111534130', '5920088B', '113-2', 81, 1),
('111534130', '5341045B', '113-2', 88, 1),
('111534130', '5341332B', '113-2', 53, 0),
('111534130', '5342090B', '113-2', 88, 1),
('111534130', '5343117', '113-2', 89, 1),
('111534130', '5343829', '113-2', 87, 1),
('111534130', '5344109', '113-2', 69, 1),
('111534130', '5344123', '113-2', 74, 1),
('111534130', '5343607', '114-1', 77, 1),
('111534130', '5344100', '114-1', 88, 1),
('111534130', '5344108', '114-1', 71, 1),
('111534130', '5125974', '112-2', 93, 1),
('111534130', '5344220H', '112-2', 70, 1),
('111534130', '5343397H', '113-1', 75, 1),
('111534130', '5341336H', '114-1', 86, 1),
('111534130', '5343097H', '114-1', 78, 1),
('111534130', '5344124H', '114-1', 88, 1),
('111534130', '5344487H', '114-2', 88, 1),
('111534130', '5340311', '112-1', 61, 1),
('111534130', '5121124', '113-2', 67, 1),
('111534130', '5341093B', '113-2', 86, 1),
('111534130', '5341332B', '113-3', 85, 1),
('111534130', '5340310', '114-1', 84, 1),
('111534130', '5340312', '114-1', 92, 1),
('111534130', '5915125', '114-1', 80, 1);
DELETE FROM `student_records` WHERE `student_id` = '111534130';
INSERT INTO `student_records` (`student_id`, `kind`, `item`, `count`, `reason`, `semester`, `record_date`) VALUES
('111534130', '獎懲', '嘉獎', 2, '1142學期擔任資訊管理科學會美宣組組長', '114-2', '2026-06-12'),
('111534130', '獎懲', '嘉獎', 2, '參與學會舉辦活動次數*5、成員表現好', '114-1', '2025-12-26'),
('111534130', '獎懲', '嘉獎', 2, '1141學期協助辦理資管科聖誕節、萬聖節、校友回娘家、教師節、迎新活動', '114-1', '2025-12-24'),
('111534130', '獎懲', '嘉獎', 1, '1141學期擔任科學會美宣組組長認真負責', '114-1', '2025-12-24'),
('111534130', '獎懲', '小功', 1, '1141學期參加2025年第16屆IIIC國際創新發明競賽獲得銀牌', '114-1', '2025-12-23'),
('111534130', '獎懲', '嘉獎', 1, '1141學期擔任副學藝股長熱心班級事務', '114-1', '2025-12-22'),
('111534130', '獎懲', '嘉獎', 1, '1141學期參加2025第36屆AERC亞洲智慧型機器人大賽B05機器人向前衝高中高職A組獲得佳作', '114-1', '2025-12-22'),
('111534130', '獎懲', '嘉獎', 1, '1141學期協助資管科11月08日漳和國中升學博覽會活動', '114-1', '2025-12-22'),
('111534130', '獎懲', '嘉獎', 2, '1132學期協助辦理資管科聖誕節、證照達人、競賽達人、電競、大會考活動', '113-2', '2025-06-13'),
('111534130', '獎懲', '嘉獎', 1, '1132學期擔任科學會美宣組組員認真負責', '113-2', '2025-06-13'),
('111534130', '獎懲', '嘉獎', 1, '1132學期參加2025第36屆AERC亞洲智慧機器人向前衝獲得佳作', '113-2', '2025-06-13'),
('111534130', '獎懲', '嘉獎', 2, '1131學期協助辦理資管科校友回娘家,萬聖節,教師節,迎新活動', '113-1', '2024-12-25'),
('111534130', '獎懲', '嘉獎', 1, '1131學期擔任科學會美宣組組員認真負責', '113-1', '2024-12-25'),
('111534130', '獎懲', '嘉獎', 1, '1131學期協助資管科11月12日國中技藝班體驗活動', '113-1', '2024-12-16'),
('111534130', '獎懲', '嘉獎', 1, '1131學期參加AERC亞洲機器人運動競技大賽B05 輪型機器人橫衝直撞戰高中高職A組獲得佳作', '113-1', '2024-12-13'),
('111534130', '獎懲', '嘉獎', 2, '1122學期協助資管科永吉國中社團共5次', '112-2', '2024-06-12'),
('111534130', '獎懲', '嘉獎', 2, '1121學期協助資管科永吉國中社團課程共5次', '112-1', '2023-12-31'),
('111534130', '獎懲', '嘉獎', 2, '1112學期協助資管科永吉國中社團課程5次/國中體驗課程1次', '111-2', '2023-06-08'),
('111534130', '獎懲', '小功', 1, '1112學期升旗全勤(一年級非護理科組團體第一名)', '111-2', '2023-05-30'),
('111534130', '獎懲', '小功', 1, '1112學期升旗全勤(個人)', '111-2', '2023-05-30'),
('111534130', '獎懲', '嘉獎', 1, '參加111(1)通識中心健康人文書院-詩與畫的依戀創作競賽-榮獲佳作', '111-1', '2022-12-25'),
('111534130', '獎懲', '嘉獎', 2, '1111學期升旗全勤(一年級非護理科組團體第二名)', '111-1', '2022-12-23'),
('111534130', '獎懲', '小功', 1, '1111學期升旗全勤(個人)', '111-1', '2022-12-22'),
('111534130', '獎懲', '嘉獎', 1, '1111學期協助資管科10月01日(六)親師座談會活動,熱心服務。', '111-1', '2022-10-03');
COMMIT;
SET FOREIGN_KEY_CHECKS = 1;

