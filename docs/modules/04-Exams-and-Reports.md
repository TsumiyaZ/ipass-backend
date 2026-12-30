---
title: 04 — Exams & Reports
order: 4
module: exams
status: done
endpoints_done: 5
endpoints_total: 5
commit: "21424a4"
summary: "สร้าง/อนุมัติรอบสอบ, ใบข้อสอบนิสิต (กรอง Hidden Cases), ดูผลการส่ง"
updated: 2026-12-30
tags:
  - ipass
  - module
  - exams
  - security
  - fastapi
---

🏠 [[00-Home|หน้าหลัก]] · ← [[modules/03-Problems|03 — Problems]] · ถัดไป: [[modules/05-Grading-Engine|05 — Grading →]]

# ✅ 04 — โมดูล Exams & Reports

> [!success] สรุปสั้น ๆ (`commits f305628, 21424a4`)
> ครบทั้ง 4 ชั้น (`exam.py` → `exam_repo.py` → `exam_service.py` → `exam_route.py`) พร้อมระบบกรองสิทธิ์ 6 ด่านสำหรับใบข้อสอบฝั่งนิสิต และกัน `ON DELETE CASCADE` ล้างคำตอบตอนแก้ไขรอบสอบ

---

## 🔌 Endpoints (`5 / 5`)

| Method & Path | Status | หน้าที่ |
| :--- | :---: | :--- |
| `GET /api/v1/exams` | `200` | ดึงรอบสอบ (อาจารย์ดูทั้งหมด / นิสิตเห็นเฉพาะ `is_approved=TRUE`, `status='OPEN'`, ซ่อน `room_code` + whitelist) |
| `POST /api/v1/exams` | `201` | สร้างรอบสอบ + ผูกชุดโจทย์ (`exam_problems`) + ผูก Whitelist (`exam_whitelists`) ใน Transaction เดียว |
| `PUT /api/v1/exams/{exam_id}` | `200` | แก้ไข / อนุมัติ (`is_approved`) / เปลี่ยนสถานะ `DRAFT`/`OPEN`/`CLOSED` *(ห้ามเปลี่ยนชุดโจทย์ถ้ามีคนส่งแล้ว → `409`)* |
| `GET /api/v1/exams/{exam_id}/paper` | `200` | นิสิตดึงใบข้อสอบ เช็กสิทธิ์+เวลา `opens_at <= NOW() < closes_at` ส่งเฉพาะ `is_public=TRUE` และไม่มี `reference_solution` |
| `GET /api/v1/exams/{exam_id}/submissions` | `200` | อาจารย์ดูประวัติการส่ง ผลรายเคส (`test_results`) และคะแนนประเมิน (`evaluation`) ทั้งหมด |

---

## 💡 สิ่งที่ได้เรียนรู้ (เทียบฝั่ง Go + GORM)

- **Security by Schema (`ExamPaperResponse`):** แยก Pydantic DTO สำหรับใบข้อสอบฝั่งนิสิตโดยจงใจไม่ใส่ฟิลด์ `reference_solution` และรับเฉพาะ `public_test_cases` การันตีไม่หลุดเฉลยและ Hidden Cases
- **ซ่อนข้อมูลลับบน Pydantic Copy (`model_validate`):** ใน `get_exams` ฝั่งนิสิต แปลง ORM → `ExamResponse.model_validate(exam)` ก่อนแล้วค่อยตั้ง `resp.room_code = None` เพื่อไม่ไปแก้ค่าบน ORM Object ที่ผูกกับ DB Session
- **Nested `selectinload` 3 ชั้น + SQL `EXISTS`:** โหลดลึก `Exams → ExamProblems → Problems → languages/libraries/test_cases` ทีเดียวไม่เกิด N+1 และใช้ `.exists()` + `or_()` กรอง Whitelist ใน SQL เดียว
- **กัน `ON DELETE CASCADE` ล้างคำตอบ (`update_exam`):** ถ้ารอบสอบมีนิสิตส่งแล้วส่ง `exam_problems=None` เข้า Repo เพื่อไม่ให้ลบ `exam_problems` (ซึ่งผูก CASCADE กับ `submissions`) แต่ยังปิดสอบหรือเปิด `allow_review` ได้ปกติ
- **`_ensure_utc(dt)`:** ปรับ `datetime` ให้เป็น UTC timezone-aware ทั้งหมดก่อนเทียบ `opens_at <= now < closes_at` กัน `TypeError` ระหว่าง naive vs aware datetime

> [!example]- 📂 รายการไฟล์ในโมดูลนี้ (คลิกเพื่อเปิด)
> - `app/schemas/exam.py` — 3 กลุ่ม Schema (`Exam*`, `ExamPaper*`, `ExamSubmission*`) + reuse จาก `problem.py`
> - `app/repositories/exam_repo.py` — Nested `selectinload`, `EXISTS` whitelist, `has_exam_submissions`, Multi-Table Transaction
> - `app/services/exam_service.py` — `_PreparedExamParts`, `_ensure_utc`, เช็กสิทธิ์ 6 ด่านใน `get_exam_paper`, reuse `course_repo`
> - `app/routers/exam_route.py` — 5 Endpoints (`/api/v1/exams`)
> - `app/main.py` — `app.include_router(exam_route.router)`
