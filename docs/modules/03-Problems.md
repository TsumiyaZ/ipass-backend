---
title: 03 — Problems
order: 3
module: problems
status: done
endpoints_done: 4
endpoints_total: 4
commit: "fcc743c"
summary: "คลังโจทย์ + ภาษา + กฎ Library + Test Cases (Multi-Table Transaction)"
updated: 2026-12-29
tags:
  - ipass
  - module
  - problems
  - fastapi
  - transaction
---

🏠 [[00-Home|หน้าหลัก]] · ← [[modules/02-Courses|02 — Courses]] · ถัดไป: [[modules/04-Exams-and-Reports|04 — Exams →]]

# ✅ 03 — โมดูล Problems

> [!success] สรุปสั้น ๆ (`commit fcc743c`)
> ครบทั้ง 4 ชั้น (`schema` → `repo` → `service` → `route`) รองรับการสร้าง/แก้ไข 4 ตารางพร้อมกันใน Transaction เดียว (`problems`, `problem_languages`, `problem_libraries`, `test_cases`)

---

## 🔌 Endpoints (`4 / 4`)

| Method & Path | Status | หน้าที่ |
| :--- | :---: | :--- |
| `GET /api/v1/problems` | `200` | ดึงคลังโจทย์ทั้งหมด หรือกรองตาม `?instructor_id=` (Preload ลูกครบ 3 ตาราง) |
| `POST /api/v1/problems` | `201` | สร้างโจทย์ใหม่พร้อมภาษา กฎ Library และ Public/Hidden Test Cases (เช็ก `problem_code` ซ้ำ → `409`) |
| `PUT /api/v1/problems/{problem_id}` | `200` | แก้ไขโจทย์ + แทนที่ตารางลูกทั้งหมด *(ห้ามแก้ถ้าอยู่ในรอบสอบที่เปิด/ปิดแล้วหรือมีคนส่ง → `409`)* |
| `DELETE /api/v1/problems/{problem_id}` | `204` | ลบโจทย์ด้วย `?instructor_id=` *(ห้ามลบถ้าผูกกับรอบสอบใด ๆ อยู่ → `409`)* |

---

## 💡 สิ่งที่ได้เรียนรู้ (เทียบฝั่ง Go + GORM)

- **`selectinload(...)` ≈ `db.Preload(...)`:** โหลดตารางลูกทั้ง 3 ตารางล่วงหน้าใน 3 queries กันปัญหา N+1 Query
- **`db.flush()` vs `db.commit()` (Multi-Table Transaction):** สั่ง `flush()` เพื่อให้ Postgres เจน `problem.problem_id` มาก่อนโดยยังไม่ commit ถ้า insert ตารางลูกพังจะได้ `rollback()` ย้อนกลับหมดทุกตาราง
- **รับ ORM Model แทน `dict` ใน Repo:** ส่ง `Problems`, `list[ProblemLibraries]`, `list[TestCases]` ตรง ๆ (เหมือน `*models.Problem` ใน Go) ได้ Type-safe + Autocomplete ครบ และ Repo ยังแยกขาดจาก Pydantic Schema
- **`@dataclass` ≈ Go `struct` ภายในโปรแกรม:** ใช้ `_PreparedProblemParts` เป็นกล่องรวมข้อมูลที่ตรวจ+ล้างแล้วจาก `_prepare_problem_parts` เพื่อใช้ร่วมกันระหว่าง `create_problem` และ `update_problem` โดยไม่ต้องคืน `tuple` 7 ตัว
- **`delete(Problems).where(...)` + `ON DELETE CASCADE`:** ยิง `DELETE` ตรง ๆ ให้ PostgreSQL ลบ `problem_languages`, `problem_libraries`, `test_cases` อัตโนมัติ (เลี่ยงบั๊ก `db.delete(problem)` พยายามตั้ง `problem_id = NULL` เมื่อไม่มี `passive_deletes=True`)
- **`Literal[...]` + `Decimal(str(...))`:** ใช้ `Literal` คุม enum ตรง `CHECK` constraint ของ DB และแปลง `float` → `Decimal(str(...))` ก่อนเก็บลงคอลัมน์ `Numeric(5, 2)` เพื่อไม่ให้ Pylance เตือนและกันเลขทศนิยมคลาดเคลื่อน

> [!example]- 📂 รายการไฟล์ในโมดูลนี้ (คลิกเพื่อเปิด)
> - `app/schemas/problem.py` — `ProblemBase`, `ProblemCreate`, `ProblemUpdate`, `ProblemResponse` + Nested Schemas
> - `app/repositories/problem_repo.py` — `selectinload`, `db.flush()` Multi-Table Transaction, ฟังก์ชันเช็ก lock (`has_open_or_closed_exam`, `has_submissions`, `is_used_in_any_exam`)
> - `app/services/problem_service.py` — `_PreparedProblemParts` (`@dataclass`), ตรวจภาษา/Library ซ้ำ, เช็กสิทธิ์ `403`, เช็กล็อก `409`
> - `app/routers/problem_route.py` — 4 Endpoints (`/api/v1/problems`)
> - `app/main.py` — `app.include_router(problem_route.router)`
