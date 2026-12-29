---
title: 04 — Exams & Reports
order: 4
module: exams
status: next
endpoints_done: 0
endpoints_total: 5
commit: "f305628"
summary: "กำลังทำ: เสร็จ schema + repo แล้ว (เหลือ exam_service + exam_route)"
updated: 2026-12-29
tags:
  - ipass
  - module
  - exams
  - wip
---

🏠 [[00-Home|หน้าหลัก]] · ← [[modules/03-Problems|03 — Problems]] · ถัดไป: [[modules/05-Grading-Engine|05 — Grading →]]

# 🔜 04 — โมดูล Exams & Reports (กำลังทำอยู่ — `f305628`)

> [!warning] จุดเน้นด้านความปลอดภัย
> ฝั่งนิสิตห้ามส่ง `test_cases` ที่ `is_public = FALSE` และห้ามส่ง `reference_solution` ออกไปเด็ดขาด

## 🧩 ความคืบหน้าแต่ละชั้น

- [x] `app/schemas/exam.py` — ครบทั้ง 3 กลุ่ม (`ExamCreate/Update/Response`, `ExamPaperResponse`, `ExamSubmissionResponse`)
- [x] `app/repositories/exam_repo.py` — Nested `selectinload` 3 ชั้น, `EXISTS` + `or_` เช็ก Whitelist, Multi-Table Transaction (`exam_problems`, `exam_whitelists`) และป้องกัน CASCADE ล้าง `submissions`
- [ ] `app/services/exam_service.py` — **ทำต่อจุดนี้**
- [ ] `app/routers/exam_route.py` + ลงทะเบียนใน `app/main.py`

## 🔌 Endpoints ที่จะทำ (`0 / 5`)

- [ ] `GET /api/v1/exams` — ดึงรายการรอบสอบ (นิสิตเห็นเฉพาะ `is_approved = TRUE` และ `status = 'OPEN'`)
- [ ] `POST /api/v1/exams` — สร้างรอบสอบ + จัดชุดโจทย์ (`exam_problems`) + Whitelist (`exam_whitelists`)
- [ ] `PUT /api/v1/exams/{exam_id}` — แก้ไข / อนุมัติ (`is_approved`) / เปลี่ยนสถานะ `DRAFT`/`OPEN`/`CLOSED`
- [ ] `GET /api/v1/exams/{exam_id}/paper` — นิสิตดึงโจทย์เข้าห้องสอบ (เช็กเวลา + ส่งเฉพาะ Public Cases)
- [ ] `GET /api/v1/exams/{exam_id}/submissions` — อาจารย์ดูประวัติการส่งและคะแนนทั้งหมด
