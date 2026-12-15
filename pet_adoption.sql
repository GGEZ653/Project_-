-- phpMyAdmin SQL Dump
-- version 5.2.1
-- https://www.phpmyadmin.net/
--
-- Host: 127.0.0.1
-- Generation Time: Nov 13, 2026 at 09:09 AM
-- Server version: 10.4.32-MariaDB
-- PHP Version: 8.2.12

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
START TRANSACTION;
SET time_zone = "+00:00";


/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;

--
-- Database: `pet_adoption`
--

-- --------------------------------------------------------

--
-- Table structure for table `pets`
--

CREATE TABLE `pets` (
  `id` int(11) NOT NULL,
  `pet_code` varchar(20) NOT NULL,
  `owner_username` varchar(50) DEFAULT 'user01',
  `name` varchar(100) NOT NULL,
  `type` enum('dog','cat') NOT NULL,
  `gender` enum('male','female','unknown') NOT NULL,
  `age` enum('baby','adult') NOT NULL,
  `latitude` decimal(10,7) NOT NULL,
  `longitude` decimal(10,7) NOT NULL,
  `image_url` text DEFAULT NULL,
  `description` text DEFAULT NULL,
  `conditions` text DEFAULT NULL,
  `location_name` varchar(150) DEFAULT NULL,
  `contact_info` varchar(150) DEFAULT NULL,
  `status` enum('open','closed','suspended') DEFAULT 'open',
  `created_at` timestamp NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `pets`
--

INSERT INTO `pets` (`id`, `pet_code`, `owner_username`, `name`, `type`, `gender`, `age`, `latitude`, `longitude`, `image_url`, `description`, `conditions`, `location_name`, `contact_info`, `status`, `created_at`) VALUES
(2, 'PET-002', 'user01', 'ส้มฉุนooooooooooooooo', 'cat', 'male', 'baby', 16.8236000, 100.2604000, '/static/uploads/sample_cat_orange_1.jpg,/static/uploads/sample_cat_orange_2.jpg', 'ลูกแมวส้ม พี่น้องส้มจี๊ด แต่ตัวนี้ขี้อาย', '', 'วัดพระศรีรัตนมหาธาตุ (วัดใหญ่)', 'Line: watyai_cat | โทร: 0811112222', 'open', '2026-11-07 12:29:11'),
(3, 'PET-003', 'user01', 'มณี', 'cat', 'female', 'adult', 16.8236000, 100.2604000, '/static/uploads/sample_cat_calico_1.jpg', 'แมวสามสี เป็นแม่ของเด็กๆ ทำหมันแล้ว เชื่องมาก', '', 'วัดพระศรีรัตนมหาธาตุ (วัดใหญ่)', 'Line: watyai_cat | โทร: 0811112222', 'closed', '2026-11-07 12:29:11'),
(4, 'PET-004', 'user01', 'นิล', 'cat', 'male', 'baby', 16.8236000, 100.2604000, '/static/uploads/sample_cat_black_1.jpg', 'ลูกแมวดำล้วน หลงมาอยู่ในคอกเดียวกัน', '', 'วัดพระศรีรัตนมหาธาตุ (วัดใหญ่)', 'Line: watyai_cat | โทร: 0811112222', 'open', '2026-11-07 12:29:11'),
(5, 'PET-005', 'user01', 'เต้าหู้', 'dog', 'female', 'adult', 16.8295000, 100.2401000, '/static/uploads/sample_dog_adult_1.jpg,/static/uploads/sample_dog_adult_2.jpg', 'น้องหมาขนฟูสีขาว หลงทางมา ผอมมาก ต้องการคนดูแลด่วน', '', 'หน้าห้างเซ็นทรัลพิษณุโลก', 'โทร: 0889998888 | อื่นๆ: FB ป้าสมศรี รักสัตว์', 'open', '2026-11-07 12:29:11'),
(6, 'PET-006', 'user01', 'กาแฟ', 'cat', 'male', 'adult', 16.8375000, 100.2225000, '/static/uploads/sample_cat_calico_1.jpg', 'แมววิเชียรมาศ อ้อนเก่ง ชอบเดินตามนักศึกษา', '', 'ม.ราชภัฏพิบูลสงคราม (ทะเลแก้ว)', 'Line: psu_pets | โทร: 0823334444', 'open', '2026-11-07 12:29:11'),
(7, 'PET-007', 'user01', 'ลาเต้', 'cat', 'female', 'baby', 16.8375000, 100.2225000, '/static/uploads/sample_cat_calico_1.jpg', 'ลูกแมวสีน้ำตาลอ่อน ขี้เล่นมาก', '', 'ม.ราชภัฏพิบูลสงคราม (ทะเลแก้ว)', 'Line: psu_pets | โทร: 0823334444', 'open', '2026-11-07 12:29:11'),
(8, 'PET-008', 'user01', 'นมสด', 'cat', 'female', 'baby', 16.8375000, 100.2225000, '/static/uploads/sample_cat_white_1.jpg,/static/uploads/sample_cat_white_2.jpg', 'ลูกแมวสีขาวล้วน ชอบกินขนมแมวเลีย', '', 'ม.ราชภัฏพิบูลสงคราม (ทะเลแก้ว)', 'Line: psu_pets | โทร: 0823334444', 'open', '2026-11-07 12:29:11'),
(9, 'PET-009', 'user01', 'ชาไข่มุกกกกกกกกกกกกกกกก', 'cat', 'female', 'baby', 16.8210560, 100.2618320, '/static/uploads/sample_cat_white_1.jpg,/static/uploads/sample_cat_white_2.jpg', 'ลูกแมวหลงมาอยู่ใต้หอพัก น่ารักมาก กินอาหารเม็ดได้แล้ว', '', 'หอพักหน้า ม.นเรศวร', 'โทร: 0912345678', 'open', '2026-11-07 12:29:11'),
(10, 'PET-010', 'user01', 'โชคดี', 'dog', 'male', 'baby', 16.8172000, 100.2678000, '/static/uploads/sample_dog_puppy_1.jpg,/static/uploads/sample_dog_puppy_2.jpg', 'ลูกหมาจรจัด ร่าเริง สุขภาพแข็งแรง', '', 'สถานีรถไฟพิษณุโลก', 'Facebook: ช่วยหมาแมวพิดโลก', 'open', '2026-11-07 12:29:11'),
(11, 'PET-011', 'user01', 'มีชัย', 'dog', 'male', 'baby', 16.8172000, 100.2678000, '/static/uploads/sample_dog_puppy_1.jpg,/static/uploads/sample_dog_puppy_2.jpg', 'พี่น้องกับโชคดี สีดำด่าง มีถุงเท้าขาว 4 ข้าง', '', 'สถานีรถไฟพิษณุโลก', 'Facebook: ช่วยหมาแมวพิดโลก', 'open', '2026-11-07 12:29:11'),
(12, 'PET-012', 'user01', 'บราวนี่', 'dog', 'male', 'adult', 16.7797000, 100.2783000, '/static/uploads/sample_dog_adult_1.jpg,/static/uploads/sample_dog_adult_2.jpg', 'หมาพันทางสีน้ำตาล ตัวใหญ่แต่ใจดี เป็นมิตรกับทุกคนเฝ้าบ้านได้', '', 'ใกล้สนามบินพิษณุโลก', 'โทร: 0805556666 | Line: rescue_phitsanulok', 'open', '2026-11-07 12:29:11'),
(14, 'PET-B72782', 'user01', 'อั๋น', 'dog', 'male', 'adult', 16.8273480, 100.2467150, '/static/uploads/37195124120b4eda9f3d808791a21952.png,/static/uploads/33f2cfbb7d8a45a69675a413972a3ea9.png,/static/uploads/f04506a888d54e718775db35dc8c6c8e.png,/static/uploads/a2537668f625482c89ed2e1a21a0d5a4.png', '', '', 'สี่แยก', 'โทร: 0800039799 | Line: gong653', 'closed', '2026-11-10 14:20:58'),
(101, 'PET-S001', 'user01', 'ทองหยอด', 'cat', 'female', 'baby', 16.8158000, 100.2635000, '/static/uploads/sample_cat_orange_1.jpg,/static/uploads/sample_cat_orange_2.jpg', 'ลูกแมวสีส้มอ่อน เชื่องมาก กินอาหารเม็ดได้แล้ว', '', 'ริมน้ำน่าน หน้าวัดจันทร์ตะวันออก อ.เมือง', 'โทร: 0812345101 | Line: nan_cat01', 'open', '2026-11-15 12:00:00'),
(102, 'PET-S002', 'user01', 'หมูกรอบ', 'dog', 'male', 'baby', 16.8248000, 100.2785000, '/static/uploads/sample_dog_puppy_1.jpg,/static/uploads/sample_dog_puppy_2.jpg', 'ลูกสุนัขพันธุ์ทางสีน้ำตาล ขี้เล่น แข็งแรง', '', 'ตลาดทรัพย์อนันต์ อ.เมือง', 'โทร: 0812345102', 'open', '2026-11-15 15:00:00'),
(103, 'PET-S003', 'user02', 'เฉาก๊วย', 'cat', 'male', 'adult', 16.8032000, 100.2528000, '/static/uploads/sample_cat_black_1.jpg', 'แมวดำล้วน ทำหมันแล้ว นิสัยเรียบร้อย ใช้กระบะทรายได้', '', 'บึงพระจันทร์ อ.เมือง', 'โทร: 0812345103 | Line: blackcat_plk', 'open', '2026-11-15 18:00:00'),
(104, 'PET-S004', 'user02', 'กะทิ', 'cat', 'female', 'baby', 16.7435000, 100.1955000, '/static/uploads/sample_cat_white_1.jpg,/static/uploads/sample_cat_white_2.jpg', 'ลูกแมวขาวล้วน ตาสีฟ้า หลงมาข้างหอพัก', '', 'หอพักใกล้ ม.นเรศวร ต.ท่าโพธิ์ อ.เมือง', 'โทร: 0812345104 | Line: nu_rescue', 'open', '2026-11-15 21:00:00'),
(105, 'PET-S005', 'user01', 'ลัคกี้', 'dog', 'male', 'adult', 16.7885000, 100.2145000, '/static/uploads/sample_dog_adult_1.jpg,/static/uploads/sample_dog_adult_2.jpg', 'สุนัขพันธุ์ทางขนาดกลาง เฝ้าบ้านเก่ง ไม่ดุกับคนคุ้นเคย', '', 'ต.วัดพริก อ.เมือง', 'โทร: 0812345105', 'open', '2026-11-16 00:00:00'),
(106, 'PET-S006', 'user01', 'ปุยเมฆ', 'dog', 'female', 'baby', 16.8580000, 100.2610000, '/static/uploads/sample_dog_puppy_1.jpg,/static/uploads/sample_dog_puppy_2.jpg', 'ลูกหมาสีขาวผสมน้ำตาล ร่าเริง ฉีดวัคซีนเข็มแรกแล้ว', '', 'ต.หัวรอ อ.เมือง', 'โทร: 0812345106 | Line: huaror_dog', 'open', '2026-11-16 03:00:00'),
(107, 'PET-S007', 'user02', 'ไข่ตุ๋น', 'cat', 'unknown', 'baby', 16.8420000, 100.2980000, '/static/uploads/sample_cat_calico_1.jpg', 'ลูกแมวลายสลิด อายุประมาณ 2 เดือน ยังไม่ทราบเพศชัดเจน', '', 'ต.สมอแข อ.เมือง', 'โทร: 0812345107', 'open', '2026-11-16 06:00:00'),
(108, 'PET-S008', 'user01', 'ข้าวเหนียว', 'dog', 'female', 'adult', 16.8790000, 100.2310000, '/static/uploads/sample_dog_adult_1.jpg,/static/uploads/sample_dog_adult_2.jpg', 'สุนัขเพศเมียทำหมันแล้ว นิสัยอ่อนโยน เข้ากับสุนัขตัวอื่นได้', '', 'ต.ปากโทก อ.เมือง', 'โทร: 0812345108 | Line: paktok_home', 'open', '2026-11-16 09:00:00'),
(109, 'PET-S009', 'user02', 'ถุงเงิน', 'cat', 'male', 'baby', 16.7710000, 100.2540000, '/static/uploads/sample_cat_white_1.jpg,/static/uploads/sample_cat_white_2.jpg', 'ลูกแมวสีเทาใส่ถุงเท้าขาว ขี้อ้อน ชอบนอนตัก', '', 'ต.บึงพระ อ.เมือง', 'โทร: 0812345109', 'open', '2026-11-16 12:00:00'),
(110, 'PET-S010', 'user01', 'ถุงทอง', 'cat', 'female', 'baby', 16.7980000, 100.3180000, '/static/uploads/sample_cat_orange_1.jpg,/static/uploads/sample_cat_orange_2.jpg', 'ลูกแมวสามสี สุขภาพแข็งแรง กินเก่ง', '', 'ต.ดอนทอง อ.เมือง', 'โทร: 0812345110 | Line: donthong_pet', 'open', '2026-11-16 15:00:00'),
(111, 'PET-S011', 'user01', 'ขุนเขา', 'dog', 'male', 'adult', 16.8170000, 100.4310000, '/static/uploads/sample_dog_adult_1.jpg,/static/uploads/sample_dog_adult_2.jpg', 'สุนัขพันธุ์ทางตัวผู้ ร่างกายแข็งแรง เหมาะเฝ้าสวน', '', 'ตลาดวังทอง อ.วังทอง', 'โทร: 0823456201 | Line: wangthong_dog', 'open', '2026-11-16 18:00:00'),
(112, 'PET-S012', 'user02', 'น้ำผึ้ง', 'cat', 'female', 'adult', 16.8350000, 100.4820000, '/static/uploads/sample_cat_orange_1.jpg,/static/uploads/sample_cat_orange_2.jpg', 'แมวสีส้มทอง เชื่องคน ทำหมันเรียบร้อยแล้ว', '', 'ต.ชัยนาม อ.วังทอง', 'โทร: 0823456202', 'open', '2026-11-16 21:00:00'),
(113, 'PET-S013', 'user01', 'หมอก', 'cat', 'male', 'baby', 16.8540000, 100.5620000, '/static/uploads/sample_cat_calico_1.jpg', 'ลูกแมวสีเทาควันบุหรี่ พบหลงอยู่ร้านกาแฟ', '', 'ใกล้แก่งโสภา อ.วังทอง', 'โทร: 0823456203 | Line: sopha_cat', 'open', '2026-11-17 00:00:00'),
(114, 'PET-S014', 'user02', 'จัมโบ้', 'dog', 'male', 'baby', 16.7620000, 100.4480000, '/static/uploads/sample_dog_puppy_1.jpg,/static/uploads/sample_dog_puppy_2.jpg', 'ลูกสุนัขโครงใหญ่ สีดำน้ำตาล กินเก่ง ร่าเริง', '', 'ต.ดินทอง อ.วังทอง', 'โทร: 0823456204', 'open', '2026-11-17 03:00:00'),
(115, 'PET-S015', 'user01', 'มะลิ', 'cat', 'female', 'baby', 16.7910000, 100.3820000, '/static/uploads/sample_cat_white_1.jpg,/static/uploads/sample_cat_white_2.jpg', 'ลูกแมวสีขาวสะอาด ขี้เล่น ใช้กระบะทรายเป็น', '', 'ต.สมอแข-วังทอง อ.วังทอง', 'โทร: 0823456205 | Line: mali_home', 'open', '2026-11-17 06:00:00'),
(116, 'PET-S016', 'user01', 'เสือโคร่ง', 'cat', 'male', 'adult', 16.8820000, 100.5120000, '/static/uploads/sample_cat_calico_1.jpg', 'แมวลายสลิดตัวใหญ่ สุขภาพดี ฉีดวัคซีนพิษสุนัขบ้าแล้ว', '', 'ต.บ้านกลาง อ.วังทอง', 'โทร: 0823456206', 'open', '2026-11-17 09:00:00'),
(117, 'PET-S017', 'user02', 'ใบบัว', 'dog', 'female', 'adult', 16.7150000, 100.4950000, '/static/uploads/sample_dog_adult_1.jpg,/static/uploads/sample_dog_adult_2.jpg', 'สุนัขเพศเมีย นิสัยเรียบร้อย ไม่เห่าพร่ำเพรื่อ', '', 'ต.วังนกแอ่น อ.วังทอง', 'โทร: 0823456207 | Line: nok_aen', 'open', '2026-11-17 12:00:00'),
(118, 'PET-S018', 'user01', 'ข้าวปั้น', 'cat', 'male', 'baby', 16.9880000, 100.2050000, '/static/uploads/sample_cat_white_1.jpg,/static/uploads/sample_cat_white_2.jpg', 'ลูกแมวขาวดำ ลายวัว ขี้เล่นมาก', '', 'ตัวอำเภอพรหมพิราม อ.พรหมพิราม', 'โทร: 0834567301 | Line: phrom_pet', 'open', '2026-11-17 15:00:00'),
(119, 'PET-S019', 'user02', 'แดงน้อย', 'dog', 'male', 'baby', 17.0420000, 100.1680000, '/static/uploads/sample_dog_puppy_1.jpg,/static/uploads/sample_dog_puppy_2.jpg', 'ลูกสุนัขสีน้ำตาลแดง อายุ 3 เดือน แข็งแรง', '', 'ต.มะตูม อ.พรหมพิราม', 'โทร: 0834567302', 'open', '2026-11-17 18:00:00'),
(120, 'PET-S020', 'user01', 'พลอย', 'cat', 'female', 'adult', 16.9520000, 100.2420000, '/static/uploads/sample_cat_calico_1.jpg', 'แมวสามสี ทำหมันแล้ว เลี้ยงระบบปิดได้', '', 'ต.หัวรอเหนือ อ.พรหมพิราม', 'โทร: 0834567303 | Line: ploy_cat', 'open', '2026-11-17 21:00:00'),
(121, 'PET-S021', 'user01', 'บัดดี้', 'dog', 'male', 'adult', 17.0780000, 100.2150000, '/static/uploads/sample_dog_adult_1.jpg,/static/uploads/sample_dog_adult_2.jpg', 'สุนัขพันธุ์ทางเป็นมิตร ชอบวิ่งเล่น', '', 'ต.หนองแขม อ.พรหมพิราม', 'โทร: 0834567304', 'open', '2026-11-18 00:00:00'),
(122, 'PET-S022', 'user02', 'สำลี', 'cat', 'unknown', 'baby', 16.9250000, 100.1750000, '/static/uploads/sample_cat_white_1.jpg,/static/uploads/sample_cat_white_2.jpg', 'ลูกแมวขนฟูสีขาวครีม อายุราว 1 เดือนครึ่ง', '', 'ต.ท่าช้าง อ.พรหมพิราม', 'โทร: 0834567305 | Line: thachang_cat', 'open', '2026-11-18 03:00:00'),
(123, 'PET-S023', 'user01', 'ตาล', 'dog', 'female', 'baby', 17.0120000, 100.2850000, '/static/uploads/sample_dog_puppy_1.jpg,/static/uploads/sample_dog_puppy_2.jpg', 'ลูกหมาสีน้ำตาลอ่อน เชื่องคน เรียกแล้วเดินหา', '', 'ต.ดงประคำ อ.พรหมพิราม', 'โทร: 0834567306', 'open', '2026-11-18 06:00:00'),
(124, 'PET-S024', 'user02', 'ลูกชิ้น', 'dog', 'female', 'baby', 16.7570000, 100.1180000, '/static/uploads/sample_dog_puppy_1.jpg,/static/uploads/sample_dog_puppy_2.jpg', 'ลูกสุนัขตัวกลม สีขาวด่างดำ กินอาหารเม็ดได้', '', 'ตลาดบางระกำ อ.บางระกำ', 'โทร: 0845678401 | Line: brk_pets', 'open', '2026-11-18 09:00:00'),
(125, 'PET-S025', 'user01', 'ปลาทู', 'cat', 'male', 'adult', 16.7120000, 100.0750000, '/static/uploads/sample_cat_calico_1.jpg', 'แมวสลิดเทา จับหนูเก่ง ขี้อ้อนกับเจ้าของ', '', 'ต.ท่านางงาม อ.บางระกำ', 'โทร: 0845678402', 'open', '2026-11-18 12:00:00'),
(126, 'PET-S026', 'user01', 'ทองม้วน', 'cat', 'female', 'baby', 16.7920000, 100.1450000, '/static/uploads/sample_cat_orange_1.jpg,/static/uploads/sample_cat_orange_2.jpg', 'ลูกแมวส้มเพศเมีย หายาก ร่าเริงแข็งแรง', '', 'ต.ปลักแรด อ.บางระกำ', 'โทร: 0845678403 | Line: plakraet_cat', 'open', '2026-11-18 15:00:00'),
(127, 'PET-S027', 'user02', 'สิงโต', 'dog', 'male', 'adult', 16.6650000, 100.1120000, '/static/uploads/sample_dog_adult_1.jpg,/static/uploads/sample_dog_adult_2.jpg', 'สุนัขขนยาวปานกลาง สีน้ำตาลทอง เฝ้าบ้านดี', '', 'ต.บึงกอก อ.บางระกำ', 'โทร: 0845678404', 'open', '2026-11-18 18:00:00'),
(128, 'PET-S028', 'user01', 'มุก', 'cat', 'female', 'adult', 16.8220000, 100.0950000, '/static/uploads/sample_cat_white_1.jpg,/static/uploads/sample_cat_white_2.jpg', 'แมวขาวตาสองสี ทำหมันแล้ว สุภาพเรียบร้อย', '', 'ต.ชุมแสงสงคราม อ.บางระกำ', 'โทร: 0845678405 | Line: chumsaeng_pet', 'open', '2026-11-18 21:00:00'),
(129, 'PET-S029', 'user02', 'โกโก้', 'dog', 'male', 'baby', 16.6950000, 100.1650000, '/static/uploads/sample_dog_puppy_1.jpg,/static/uploads/sample_dog_puppy_2.jpg', 'ลูกสุนัขสีช็อกโกแลต อายุ 2 เดือน ถ่ายพยาธิแล้ว', '', 'ต.คุยม่วง อ.บางระกำ', 'โทร: 0845678406', 'open', '2026-11-19 00:00:00'),
(130, 'PET-S030', 'user01', 'กล้วยตาก', 'dog', 'male', 'baby', 16.5740000, 100.3040000, '/static/uploads/sample_dog_puppy_1.jpg,/static/uploads/sample_dog_puppy_2.jpg', 'ลูกหมาสีน้ำตาลเข้ม ขี้เล่น สุขภาพดี', '', 'ตัวอำเภอบางกระทุ่ม อ.บางกระทุ่ม', 'โทร: 0856789501 | Line: bkt_adopt', 'open', '2026-11-19 03:00:00'),
(131, 'PET-S031', 'user02', 'ส้มซ่า', 'cat', 'female', 'baby', 16.6150000, 100.2850000, '/static/uploads/sample_cat_orange_1.jpg,/static/uploads/sample_cat_orange_2.jpg', 'ลูกแมวสีส้มขาว ซนและร่าเริงมาก', '', 'ต.ท่าฬ่อ อ.บางกระทุ่ม', 'โทร: 0856789502', 'open', '2026-11-19 06:00:00'),
(132, 'PET-S032', 'user01', 'นิลจินดา', 'cat', 'female', 'adult', 16.5480000, 100.3420000, '/static/uploads/sample_cat_black_1.jpg', 'แมวดำขนเงาสวย ทำหมันแล้ว ขี้อ้อน', '', 'ต.เนินกุ่ม อ.บางกระทุ่ม', 'โทร: 0856789503 | Line: noenkum_cat', 'open', '2026-11-19 09:00:00'),
(133, 'PET-S033', 'user02', 'พริกไทย', 'dog', 'female', 'adult', 16.6420000, 100.3350000, '/static/uploads/sample_dog_adult_1.jpg,/static/uploads/sample_dog_adult_2.jpg', 'สุนัขพันธุ์ทางสีเทาดำ เชื่องและฟังคำสั่งง่าย', '', 'ต.ไผ่ล้อม อ.บางกระทุ่ม', 'โทร: 0856789504', 'open', '2026-11-19 12:00:00'),
(134, 'PET-S034', 'user01', 'เต้าทึง', 'cat', 'unknown', 'baby', 16.5920000, 100.2580000, '/static/uploads/sample_cat_calico_1.jpg', 'ลูกแมวลายเปรอะ พบในสวน ต้องการบ้านดูแล', '', 'ต.โคกสลุด อ.บางกระทุ่ม', 'โทร: 0856789505', 'open', '2026-11-19 15:00:00'),
(135, 'PET-S035', 'user01', 'แควน้อย', 'dog', 'male', 'adult', 16.9760000, 100.3340000, '/static/uploads/sample_dog_adult_1.jpg,/static/uploads/sample_dog_adult_2.jpg', 'สุนัขตัวผู้สีขาวน้ำตาล แข็งแรง ฉีดวัคซีนแล้ว', '', 'ตัวอำเภอวัดโบสถ์ อ.วัดโบสถ์', 'โทร: 0867890601 | Line: watbot_dog', 'open', '2026-11-19 18:00:00'),
(136, 'PET-S036', 'user02', 'ดอกแก้ว', 'cat', 'female', 'baby', 17.0250000, 100.3650000, '/static/uploads/sample_cat_white_1.jpg,/static/uploads/sample_cat_white_2.jpg', 'ลูกแมวขาวล้วน ขี้อ้อน กินอาหารเปียกและเม็ดได้', '', 'ต.ท้อแท้ อ.วัดโบสถ์', 'โทร: 0867890602', 'open', '2026-11-19 21:00:00'),
(137, 'PET-S037', 'user01', 'ขมิ้น', 'cat', 'male', 'baby', 16.9420000, 100.3780000, '/static/uploads/sample_cat_orange_1.jpg,/static/uploads/sample_cat_orange_2.jpg', 'ลูกแมวสีเหลืองส้ม อายุ 2 เดือนครึ่ง', '', 'ต.ท่างาม อ.วัดโบสถ์', 'โทร: 0867890603 | Line: thangam_pet', 'open', '2026-11-20 00:00:00'),
(138, 'PET-S038', 'user02', 'หินผา', 'dog', 'male', 'baby', 17.0850000, 100.3950000, '/static/uploads/sample_dog_puppy_1.jpg,/static/uploads/sample_dog_puppy_2.jpg', 'ลูกสุนัขสีเทาเข้ม โครงสร้างดี ร่าเริง', '', 'ต.บ้านยาง อ.วัดโบสถ์', 'โทร: 0867890604', 'open', '2026-11-20 03:00:00'),
(139, 'PET-S039', 'user01', 'ชมพู่', 'dog', 'female', 'adult', 17.1350000, 100.4350000, '/static/uploads/sample_dog_adult_1.jpg,/static/uploads/sample_dog_adult_2.jpg', 'สุนัขเพศเมียทำหมันแล้ว นิสัยดี เข้ากับเด็กได้', '', 'ต.คันโช้ง อ.วัดโบสถ์', 'โทร: 0867890605 | Line: kanChong_home', 'open', '2026-11-20 06:00:00'),
(140, 'PET-S040', 'user01', 'ภูหิน', 'dog', 'male', 'adult', 17.1010000, 100.8380000, '/static/uploads/sample_dog_adult_1.jpg,/static/uploads/sample_dog_adult_2.jpg', 'สุนัขพันธุ์ทางคุ้นอากาศเย็น แข็งแรง เฝ้าบ้านดี', '', 'ตัวอำเภอนครไทย อ.นครไทย', 'โทร: 0878901701 | Line: nakhonthai_pet', 'open', '2026-11-20 09:00:00'),
(141, 'PET-S041', 'user02', 'สายหมอก', 'cat', 'female', 'adult', 17.0550000, 100.7850000, '/static/uploads/sample_cat_calico_1.jpg', 'แมวสีเทาอ่อน ขนหนา นิสัยสงบ', '', 'ต.หนองกะท้าว อ.นครไทย', 'โทร: 0878901702', 'open', '2026-11-20 12:00:00'),
(142, 'PET-S042', 'user01', 'ลูกสน', 'cat', 'male', 'baby', 17.0150000, 100.8850000, '/static/uploads/sample_cat_calico_1.jpg', 'ลูกแมวลายสลิดน้ำตาล ขี้เล่น สุขภาพแข็งแรง', '', 'ต.เนินเพิ่ม อ.นครไทย', 'โทร: 0878901703 | Line: noenperm_cat', 'open', '2026-11-20 15:00:00'),
(143, 'PET-S043', 'user02', 'ตะเคียน', 'dog', 'female', 'baby', 17.1650000, 100.8120000, '/static/uploads/sample_dog_puppy_1.jpg,/static/uploads/sample_dog_puppy_2.jpg', 'ลูกสุนัขเพศเมีย สีน้ำตาลด่างขาว เชื่องคน', '', 'ต.บ้านแยง อ.นครไทย', 'โทร: 0878901704', 'open', '2026-11-20 18:00:00'),
(144, 'PET-S044', 'user01', 'ป่าแดง', 'dog', 'male', 'adult', 17.2760000, 100.6010000, '/static/uploads/sample_dog_adult_1.jpg,/static/uploads/sample_dog_adult_2.jpg', 'สุนัขตัวผู้สีน้ำตาลแดง ว่องไว เฝ้าสวนเก่ง', '', 'ตัวอำเภอชาติตระการ อ.ชาติตระการ', 'โทร: 0889012801 | Line: chattrakan_dog', 'open', '2026-11-20 21:00:00'),
(145, 'PET-S045', 'user02', 'น้ำตก', 'cat', 'female', 'baby', 17.2350000, 100.6550000, '/static/uploads/sample_cat_calico_1.jpg', 'ลูกแมวสามสีตัวเล็ก กินเก่ง ใช้กระบะทรายเป็น', '', 'ต.ท่าสะแก อ.ชาติตระการ', 'โทร: 0889012802', 'open', '2026-11-21 00:00:00'),
(146, 'PET-S046', 'user01', 'เมี่ยง', 'cat', 'unknown', 'baby', 17.3150000, 100.5650000, '/static/uploads/sample_cat_white_1.jpg,/static/uploads/sample_cat_white_2.jpg', 'ลูกแมวสีดำขาว อายุประมาณ 6 สัปดาห์', '', 'ต.บ่อภาค อ.ชาติตระการ', 'โทร: 0889012803', 'open', '2026-11-21 03:00:00'),
(147, 'PET-S047', 'user02', 'ไผ่เงิน', 'dog', 'female', 'baby', 17.1950000, 100.5850000, '/static/uploads/sample_dog_puppy_1.jpg,/static/uploads/sample_dog_puppy_2.jpg', 'ลูกหมาสีขาวครีม น่ารัก ขี้อ้อน', '', 'ต.สวนเมี่ยง อ.ชาติตระการ', 'โทร: 0889012804 | Line: suanmiang_pet', 'open', '2026-11-21 06:00:00'),
(148, 'PET-S048', 'user01', 'ชมพู', 'cat', 'female', 'baby', 16.5590000, 100.6410000, '/static/uploads/sample_cat_orange_1.jpg,/static/uploads/sample_cat_orange_2.jpg', 'ลูกแมวสีขาวอมส้ม เชื่องมาก ชอบให้อุ้ม', '', 'ตัวอำเภอเนินมะปราง อ.เนินมะปราง', 'โทร: 0890123901 | Line: nmp_cat', 'open', '2026-11-21 09:00:00'),
(149, 'PET-S049', 'user02', 'ผาหิน', 'dog', 'male', 'adult', 16.5950000, 100.6950000, '/static/uploads/sample_dog_adult_1.jpg,/static/uploads/sample_dog_adult_2.jpg', 'สุนัขพันธุ์ทางเพศผู้ สุขภาพแข็งแรง คุ้นคนง่าย', '', 'ต.บ้านมุง อ.เนินมะปราง', 'โทร: 0890123902', 'open', '2026-11-21 12:00:00'),
(150, 'PET-S050', 'user01', 'มะม่วง', 'dog', 'female', 'baby', 16.6450000, 100.6120000, '/static/uploads/sample_dog_puppy_1.jpg,/static/uploads/sample_dog_puppy_2.jpg', 'ลูกสุนัขสีเหลืองนวล อายุ 2 เดือน ร่าเริง', '', 'ต.ไทรย้อย อ.เนินมะปราง', 'โทร: 0890123903 | Line: saiyoi_dog', 'open', '2026-11-21 15:00:00');

-- --------------------------------------------------------

--
-- Table structure for table `users`
--

CREATE TABLE `users` (
  `id` int(11) NOT NULL,
  `username` varchar(50) NOT NULL,
  `password` varchar(255) NOT NULL,
  `name` varchar(100) NOT NULL,
  `role` varchar(20) DEFAULT 'user',
  `created_at` timestamp NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `users`
--

INSERT INTO `users` (`id`, `username`, `password`, `name`, `role`, `created_at`) VALUES
(1, 'Chotiphong052', '123456', 'ผู้ดูแลระบบ', 'admin', '2026-11-09 07:45:01'),
(2, 'user01', '123456', 'คุณใจดี รักสัตว์', 'user', '2026-11-09 07:45:01'),
(3, 'user02', '123456', 'สมชาย คนหล่อ', 'user', '2026-11-09 07:57:41');

--
-- Indexes for dumped tables
--

--
-- Indexes for table `pets`
--
ALTER TABLE `pets`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `pet_code` (`pet_code`);

--
-- Indexes for table `users`
--
ALTER TABLE `users`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `username` (`username`);

--
-- AUTO_INCREMENT for dumped tables
--

--
-- AUTO_INCREMENT for table `pets`
--
ALTER TABLE `pets`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=151;

--
-- AUTO_INCREMENT for table `users`
--
ALTER TABLE `users`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=4;
COMMIT;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;