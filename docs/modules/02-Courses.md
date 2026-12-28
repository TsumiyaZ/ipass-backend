---
title: 02 — Courses
order: 2
module: courses
status: done
endpoints_done: 5
endpoints_total: 5
commit: "d5bb2d8"
summary: "จัดการรายวิชา, จอยวิชา (Idempotent), เพิ่ม/ลบนิสิตในวิชา"
updated: 2026-12-28
tags:
  - ipass
  - module
  - courses
  - fastapi
---

🏠 [[00-Home|หน้าหลัก]] · ← [[modules/01-Setup-and-Languages|01 — Setup]] · ถัดไป: [[modules/03-Problems|03 — Problems →]]

# ✅ 02 — โมดูล Courses

> [!success] สรุปสั้น ๆ (`commit d5bb2d8`)
> เขียนครบทั้ง 4 ชั้น (`schema` → `repo` → `service` → `route`) ครบ 5 เส้น และลงทะเบียนเข้า `app/main.py` แล้ว

---

## 🔌 Endpoints (`5 / 5`)

| Method & Path | Status | หน้าที่ |
| :--- | :---: | :--- |
| `GET /api/v1/courses` | `200` | ดึงรายวิชา กรองตาม `instructor_id` หรือ `student_id` |
| `POST /api/v1/courses` | `201` | สร้างรายวิชาใหม่ (ซ้ำคืน `409`) |
| `POST /api/v1/courses/join` | `200` | นิสิตจอยวิชาแบบ **Idempotent** (`already_enrolled`) |
| `POST /api/v1/courses/{course_id}/members` | `201` | อาจารย์เพิ่มนิสิตด้วยอีเมล (ซ้ำคืน `409`) |
| `DELETE /api/v1/courses/{course_id}/members/{email}` | `204` | อาจารย์นำนิสิตออกจากวิชา |

---

## 💡 สิ่งที่ได้เรียนรู้ (เทียบฝั่ง Go)

- **`raise HTTPException(...)`:** โยนจาก Service ได้เลย FastAPI แปลงเป็น JSON + HTTP Status ให้อัตโนมัติ (ไม่ต้อง `return nil, Err` ไป map ใน Controller)
- **`Annotated[int, Path(gt=0)]` / `Query(gt=0)`:** แปะกฎ validate บน parameter คล้าย `binding:"gt=0"` ใน Gin (ผิดเงื่อนไขตอบ `422` ทันที)
- **ดัก `IntegrityError` + `db.rollback()`:**
  - ใช้ใน `create_course` กัน `instructor_id` ที่ไม่มีจริงใน DB
  - ใช้ใน `join_course` กัน **Race Condition** ตอนนิสิตกดส่งซ้ำพร้อมกัน
- **Idempotent vs Conflict:** `join_course` กดซ้ำคืน `already_enrolled=True` ไม่พัง ส่วน `add_course_member` ซ้ำโยน `409`
- **Auto Swagger `/docs`:** FastAPI เจน `/docs`, `/redoc`, `/openapi.json` จาก Type Hints ให้เอง (ไม่ต้อง `swag init` เหมือน Go)

> [!example]- 📂 รายการไฟล์ในโมดูลนี้ (คลิกเพื่อเปิด)
> - `app/schemas/course.py` — DTO ขาเข้า/ขาออก (`CourseJoinResponse` มี `message`)
> - `app/repositories/course_repo.py` — Query ตาราง `courses` และ `user_courses`
> - `app/services/course_service.py` — Business Logic + `IntegrityError` guard
> - `app/routers/course_route.py` — 5 Endpoints (`/api/v1/courses`)
> - `app/main.py` — `app.include_router(course_route.router)`

> [!note]- 📝 หมายเหตุเล็กน้อย (คลิกเพื่อเปิด)
> ใน `course_service.py` ฟังก์ชันแรกชื่อ `get_course` (ไม่มี `s`) ส่วน `course_repo.py` และ `course_route.py` ชื่อ `get_courses` — ปัจจุบันเรียกตรงกันและรันได้ปกติ
