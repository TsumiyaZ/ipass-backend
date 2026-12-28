---
title: IPASS Backend — Progress Log
tags:
  - ipass
  - progress
  - changelog
updated: 2026-12-28
completed_endpoints: 7
total_endpoints: 29
---

🏠 [[00-Home|หน้าหลัก]] · 🗺️ [[IPASS-Roadmap.canvas|แผนผัง]] · 📊 [[Modules.base|ตารางโมดูล]] · 📘 [[BACKEND_HANDOFF|Handoff]]

# 📈 บันทึกความคืบหน้า (Progress Log)

> [!info] สรุปตอนนี้: ทำเสร็จแล้ว ==7 / 29 เส้น (~24%)==
> โมดูลถัดไปคือ **[[modules/03-Problems|03 — Problems (4 เส้น)]]**

---

## 🕒 ไทม์ไลน์การพัฒนา (ล่าสุดอยู่บน)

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

## 🔌 รายการ API ที่พร้อมใช้งานแล้ว (`7` เส้น)

| Method | Endpoint | Status | ทำอะไร | โน้ต |
| :--- | :--- | :---: | :--- | :--- |
| `GET` | `/health` | `200` | เช็กสถานะเซิร์ฟเวอร์ | [[modules/01-Setup-and-Languages\|01]] |
| `GET` | `/api/v1/languages` | `200` | ดึงภาษาที่เปิดใช้งาน | [[modules/01-Setup-and-Languages\|01]] |
| `GET` | `/api/v1/courses` | `200` | ดึงรายวิชาตาม `instructor_id` / `student_id` | [[modules/02-Courses\|02]] |
| `POST` | `/api/v1/courses` | `201` | สร้างรายวิชาใหม่ (เช็กซ้ำ `409`) | [[modules/02-Courses\|02]] |
| `POST` | `/api/v1/courses/join` | `200` | นิสิตเข้าร่วมวิชา (Idempotent) | [[modules/02-Courses\|02]] |
| `POST` | `/api/v1/courses/{id}/members` | `201` | เพิ่มนิสิตเข้าวิชาด้วยอีเมล | [[modules/02-Courses\|02]] |
| `DELETE` | `/api/v1/courses/{id}/members/{email}` | `204` | นำนิสิตออกจากรายวิชา | [[modules/02-Courses\|02]] |
