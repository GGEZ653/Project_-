-- ==================================================================
-- ไฟล์อัปเดตโครงสร้างฐานข้อมูลเดิม (รันครั้งเดียวใน phpMyAdmin > แท็บ SQL)
-- ใช้กับฐานข้อมูล pet_adoption ที่มีอยู่แล้ว ข้อมูลเดิมไม่หาย
-- (ถ้า import pet_adoption.sql ใหม่ทั้งไฟล์ ไม่ต้องรันไฟล์นี้)
-- ==================================================================
USE `pet_adoption`;

-- รองรับภาษาไทย + อิโมจิ ให้เหมือนตาราง users
ALTER TABLE `pets` CONVERT TO CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci;

-- เพิ่มค่า "ไม่ทราบเพศ"
ALTER TABLE `pets` MODIFY `gender` ENUM('male','female','unknown') NOT NULL;

-- เพิ่มสถานะ "ระงับ" สำหรับผู้ดูแลระบบ
ALTER TABLE `pets` MODIFY `status` ENUM('open','closed','suspended') DEFAULT 'open';

-- รองรับรูปหลายรูป (เดิม varchar(255) เก็บได้ไม่ครบ 5 รูป)
ALTER TABLE `pets` MODIFY `image_url` TEXT DEFAULT NULL;

-- ซ่อมข้อมูลที่เคยถูกบันทึกเป็นค่าว่างเพราะ ENUM เดิมไม่รองรับ
UPDATE `pets` SET `status` = 'suspended' WHERE `status` = '';
UPDATE `pets` SET `gender` = 'unknown'   WHERE `gender` = '';
