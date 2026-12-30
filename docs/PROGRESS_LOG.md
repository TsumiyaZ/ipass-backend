---
title: IPASS Backend — Progress Log
tags:
  - ipass
  - progress
  - changelog
updated: 2026-12-30
completed_endpoints: 16
total_endpoints: 29
---

🏠 [[00-Home|หน้าหลัก]] · 🗺️ [[IPASS-Roadmap.canvas|แผนผัง]] · 📊 [[Modules.base|ตารางโมดูล]] · 📘 [[BACKEND_HANDOFF|Handoff]]

# 📈 บันทึกความคืบหน้า (Progress Log)

> [!info] สรุปตอนนี้: ทำเสร็จแล้ว ==16 / 29 เส้น (~55%)== ทะลุครึ่งทางแล้ว!
> โมดูลถัดไปคือ **[[modules/05-Grading-Engine|05 — Grading Engine (3 เส้น)]]**

---

## 🕒 ไทม์ไลน์การพัฒนา (ล่าสุดอยู่บน)

### 🟢 30 ธ.ค. 2569 — เสร็จโมดูล Exams & Reports (`21424a4`)
- ทำครบ `exam_service.py` + `exam_route.py` และลงทะเบียนเข้า `app/main.py` (ต่อจาก `f305628`)
- ได้ API เพิ่ม `5` เส้น (ดู/สร้าง/แก้ไขรอบสอบ, ใบข้อสอบนิสิตไร้ Hidden Cases & เฉลย, รายงานการส่งของอาจารย์)
- **คีย์เวิร์ดที่ได้ใช้:** Security by Schema (`ExamPaperResponse`), ซ่อนฟิลด์ลับบน Pydantic copy (`model_validate`), Nested `selectinload` 3 ชั้น, `_ensure_utc`, เช็กสิทธิ์ 6 ด่าน, กัน CASCADE ล้างคำตอบตอนอัปเดต
- 👉 อ่านสรุปแบบละเอียด: [[modules/04-Exams-and-Reports|04 — Exams & Reports]]

---

### 🟡 29 ธ.ค. 2569 — ปูฐานโมดูล Exams & Reports (`f305628`)
- สร้าง `app/schemas/exam.py` ครบ 3 กลุ่ม และ `app/repositories/exam_repo.py`

---

### 🟢 29 ธ.ค. 2569 — เสร็จโมดูล Problems (`fcc743c`)
- ทำครบทั้ง 4 ชั้น (`problem.py` → `problem_repo.py` → `problem_service.py` → `problem_route.py`) และเชื่อม `main.py`
- ได้ API เพิ่ม `4` เส้น (ดึง/สร้าง/แก้ไข/ลบโจทย์ พร้อมภาษา กฎ Library และ Test Cases)
- **คีย์เวิร์ดที่ได้ใช้:** `selectinload` (Preload), `db.flush()` Multi-Table Transaction, ORM Model params แทน `dict`, `@dataclass` (`_PreparedProblemParts`), `ON DELETE CASCADE` vs `RESTRICT`, `Literal` + `Decimal(str(...))`
- 👉 อ่านสรุปแบบละเอียด: [[modules/03-Problems|03 — Problems]]

---

### 📘 28 ธ.ค. 2569 — ตั้งค่า Obsidian Vault ใน `docs/` (`b783c9b`)
- จัดโครงสร้าง `docs/` เป็น Obsidian Vault พร้อม `00-Home.md`, `Modules.base`, `IPASS-Roadmap.canvas`, และโน้ตแยกตามโมดูล
- เพิ่ม `docs/.obsidian/` ใน `.gitignore`

---

### 🟢 28 ธ.ค. 2569 — เสร็จโมดูล Courses (`d5bb2d8`)
- ทำครบทั้ง 4 ชั้น (`schema` → `repo` → `service` → `route`) และเชื่อม `main.py`
- ได้ API เพิ่ม `5` เส้น (ดู/สร้างวิชา, นิสิตจอยวิชา, เพิ่ม/ลบสมาชิก)
- **คีย์เวิร์ดที่ได้ใช้:** `HTTPException`, `Annotated` + `Path`/`Query`, ดัก `IntegrityError` + `db.rollback()`, Idempotent vs `409 Conflict`
- 👉 อ่านสรุปแบบละเอียด: [[modules/02-Courses|02 — Courses]]

---

### 📘 28 ธ.ค. 2569 — เอกสาร Handoff + ปูฐาน Courses (`6e62dad`)
- เขียน [[BACKEND_HANDOFF]] เพื่อสรุปบริบททั้งหมดสำหรับทำต่อ
- เตรียม `schemas/course.py` และ `repositories/course_repo.py` ล่วงหน้า

---

### 🟢 27 ธ.ค. 2569 — ตั้งต้นโปรเจกต์ + Languages (`76a2d48`)
- วางโครงสร้าง Layered Architecture + เชื่อม Supabase PostgreSQL (`psycopg` v3)
- เจน ORM ครบ 15 ตารางด้วย `sqlacodegen` + สร้าง `runner/Dockerfile`
- ได้ API ชุดแรก `2` เส้น (`GET /health`, `GET /api/v1/languages`)
- 👉 อ่านสรุปแบบละเอียด: [[modules/01-Setup-and-Languages|01 — Setup & Languages]]

---

## 🔌 รายการ API ที่พร้อมใช้งานแล้ว (`16` เส้น)

| Method | Endpoint | Status | ทำอะไร | โน้ต |
| :--- | :--- | :---: | :--- | :--- |
| `GET` | `/health` | `200` | เช็กสถานะเซิร์ฟเวอร์ | [[modules/01-Setup-and-Languages\|01]] |
| `GET` | `/api/v1/languages` | `200` | ดึงภาษาที่เปิดใช้งาน | [[modules/01-Setup-and-Languages\|01]] |
| `GET` | `/api/v1/courses` | `200` | ดึงรายวิชาตาม `instructor_id` / `student_id` | [[modules/02-Courses\|02]] |
| `POST` | `/api/v1/courses` | `201` | สร้างรายวิชาใหม่ (เช็กซ้ำ `409`) | [[modules/02-Courses\|02]] |
| `POST` | `/api/v1/courses/join` | `200` | นิสิตเข้าร่วมวิชา (Idempotent) | [[modules/02-Courses\|02]] |
| `POST` | `/api/v1/courses/{id}/members` | `201` | เพิ่มนิสิตเข้าวิชาด้วยอีเมล | [[modules/02-Courses\|02]] |
| `DELETE` | `/api/v1/courses/{id}/members/{email}` | `204` | นำนิสิตออกจากรายวิชา | [[modules/02-Courses\|02]] |
| `GET` | `/api/v1/problems` | `200` | ดึงคลังโจทย์พร้อมภาษา/Library/Test Cases | [[modules/03-Problems\|03]] |
| `POST` | `/api/v1/problems` | `201` | สร้างโจทย์ใหม่แบบ Multi-Table Transaction | [[modules/03-Problems\|03]] |
| `PUT` | `/api/v1/problems/{problem_id}` | `200` | แก้ไขโจทย์ (ล็อกถ้าสอบเปิด/มีคนส่งแล้ว) | [[modules/03-Problems\|03]] |
| `DELETE` | `/api/v1/problems/{problem_id}` | `204` | ลบโจทย์ + CASCADE ลูก 3 ตาราง | [[modules/03-Problems\|03]] |
| `GET` | `/api/v1/exams` | `200` | ดึงรอบสอบ (นิสิตเห็นเฉพาะอนุมัติ+เปิดสอบ, ซ่อน `room_code`) | [[modules/04-Exams-and-Reports\|04]] |
| `POST` | `/api/v1/exams` | `201` | สร้างรอบสอบ + ชุดโจทย์ + Whitelist | [[modules/04-Exams-and-Reports\|04]] |
| `PUT` | `/api/v1/exams/{exam_id}` | `200` | แก้ไข/อนุมัติ/เปิด-ปิดรอบสอบ (กัน CASCADE ล้างคำตอบ) | [[modules/04-Exams-and-Reports\|04]] |
| `GET` | `/api/v1/exams/{exam_id}/paper` | `200` | นิสิตดึงใบข้อสอบ (เช็ก 6 ด่าน, ส่งเฉพาะ Public Cases) | [[modules/04-Exams-and-Reports\|04]] |
| `GET` | `/api/v1/exams/{exam_id}/submissions` | `200` | อาจารย์ดูประวัติการส่ง ผลรายเคส และคะแนนทั้งหมด | [[modules/04-Exams-and-Reports\|04]] |
