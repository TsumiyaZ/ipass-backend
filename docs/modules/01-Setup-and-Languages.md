---
title: 01 — Setup & Languages
order: 1
module: languages
status: done
endpoints_done: 2
endpoints_total: 2
commit: "76a2d48"
summary: "โครงสร้างโปรเจกต์, เชื่อม DB 15 ตาราง, /health และ /languages"
updated: 2026-12-27
tags:
  - ipass
  - module
  - fastapi
  - sqlalchemy
---

🏠 [[00-Home|หน้าหลัก]] · 📈 [[PROGRESS_LOG|ความคืบหน้า]] · ถัดไป: [[modules/02-Courses|02 — Courses →]]

# ✅ 01 — Setup โปรเจกต์ & Languages

> [!success] สรุปสั้น ๆ (`commit 76a2d48`)
> วางโครงสร้าง **Router → Service → Repository**, เชื่อมต่อ Supabase PostgreSQL ครบ 15 ตาราง และทดสอบ API ชุดแรกผ่าน `/docs` เรียบร้อย

---

## 🔌 Endpoints (`2 / 2`)

| Method & Path | Status | หน้าที่ |
| :--- | :---: | :--- |
| `GET /health` | `200` | ตรวจสถานะเซิร์ฟเวอร์ |
| `GET /api/v1/languages` | `200` | ดึงภาษาที่เปิดใช้งาน (`is_active = TRUE`) |

---

## 💡 สิ่งที่ได้เรียนรู้ (เทียบฝั่ง Go)

- **`sqlacodegen` ≈ `gorm gen`:** อ่านตารางจริงทั้ง 15 ตารางจาก Supabase มาสร้าง `app/models/tables.py`
- **`Depends(get_db)`:** เปิด/ปิด SQLAlchemy `Session` อัตโนมัติทุก Request ด้วย Generator (`yield` + `finally: db.close()`)
- **`pydantic-settings` ≈ Viper:** โหลดค่า `.env` เข้า `Settings` class แบบมี Type Checking
- **Windows + Postgres:** แปลง URL เป็น `postgresql+psycopg://` และใช้ Session Pooler พอร์ต `5432`

> [!note]- 📐 ดูแผนผังโครงสร้างไฟล์ (คลิกเพื่อเปิด)
> ```mermaid
> flowchart LR
>   REQ["HTTP"] --> R["Router"] --> S["Service"] --> RP["Repo"] --> M["ORM (15 Tables)"] --> DB[("Supabase")]
> ```
> - `app/config/config.py` — โหลด `.env`
> - `app/database/dbconnect.py` — Engine, `SessionLocal`, `get_db()`
> - `app/models/tables.py` — 15 ตารางจาก `sqlacodegen`
> - `runner/Dockerfile` — Docker Sandbox Image

> [!warning]- ⚠️ จุดเล็ก ๆ ที่จดไว้แก้ภายหลัง (คลิกเพื่อเปิด)
> - `app/config/config.py` บรรทัด 6: `llm_mode` → แก้เป็น **`llm_model`** ก่อนเริ่มทำด่าน LLM Grader
> - `app/repositories/langauge_repo.py` สะกดสลับตัว `a/u` (ปัจจุบันรันได้ปกติเพราะ import ตรงกัน)
