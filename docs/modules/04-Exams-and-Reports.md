---
title: 04 — Exams & Reports
order: 4
module: exams
status: next
endpoints_done: 0
endpoints_total: 5
commit: "-"
summary: "สร้าง/อนุมัติรอบสอบ, ใบข้อสอบ (กรอง Hidden Cases), ดูผลการส่ง"
updated: 2026-12-29
tags:
  - ipass
  - module
  - exams
---

🏠 [[00-Home|หน้าหลัก]] · ← [[modules/03-Problems|03 — Problems]] · ถัดไป: [[modules/05-Grading-Engine|05 — Grading →]]

# 🔜 04 — โมดูล Exams & Reports (งานถัดไป)

> [!warning] จุดเน้นด้านความปลอดภัย
> ฝั่งนิสิตห้ามส่ง `test_cases` ที่ `is_public = FALSE` และห้ามส่ง `reference_solution` ออกไปเด็ดขาด

## 🔌 Endpoints ที่จะทำ (`0 / 5`)

- [ ] `GET /api/v1/exams` — ดึงรายการรอบสอบ (นิสิตเห็นเฉพาะ `is_approved = TRUE` และ `status = 'OPEN'`)
- [ ] `POST /api/v1/exams` — สร้างรอบสอบ + จัดชุดโจทย์ (`exam_problems`) + Whitelist (`exam_whitelists`)
- [ ] `PUT /api/v1/exams/{exam_id}` — แก้ไข / อนุมัติ (`is_approved`) / เปลี่ยนสถานะ `DRAFT`/`OPEN`/`CLOSED`
- [ ] `GET /api/v1/exams/{exam_id}/paper` — นิสิตดึงโจทย์เข้าห้องสอบ (เช็กเวลา + ส่งเฉพาะ Public Cases)
- [ ] `GET /api/v1/exams/{exam_id}/submissions` — อาจารย์ดูประวัติการส่งและคะแนนทั้งหมด
