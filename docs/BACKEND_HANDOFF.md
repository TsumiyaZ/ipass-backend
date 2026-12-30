---
title: IPASS Backend — Handoff Guide
tags:
  - ipass
  - reference
  - handoff
updated: 2026-12-30
---

🏠 [[00-Home|หน้าหลัก]] · 📈 [[PROGRESS_LOG|ความคืบหน้า]] · 🗺️ [[IPASS-Roadmap.canvas|แผนผัง]]

# IPASS Backend — เอกสารสรุปโครงการและบริบทสำหรับพัฒนาต่อ (Handoff Guide)

> **อัปเดตล่าสุด:** 30 ธันวาคม 2569  
> **Repository นี้:** `https://github.com/TsumiyaZ/ipass-backend.git` (branch `main`)  
> **Repository ฝั่ง Frontend (แยก Repo):** `https://github.com/Tafire13/ipass.git` (Next.js 16 + React 19 + TypeScript + Monaco Editor)  
> **จุดประสงค์ของไฟล์นี้:** สรุปภาพรวมโครงการ IPASS, สถาปัตยกรรม, ไลบรารีที่ใช้, ความคืบหน้าปัจจุบัน, รายการ API ที่เหลือทั้งหมด และแนวทางการทำงานร่วมกับเจ้าของโปรเจกต์ เพื่อให้ **AI Agent ตัวถัดไป** หรือผู้พัฒนาคนใหม่เข้ามาอ่านแล้วช่วยต่อยอดได้ทันที

---

## 1. แนวทางการทำงานกับเจ้าของโปรเจกต์ (สำคัญมากสำหรับ Agent)

1. **โหมดการเรียนรู้ (Learning Mode):** เจ้าของโปรเจกต์ต้องการ **ลงมือเขียนโค้ดเองเพื่อเรียนรู้ FastAPI** → **ห้ามแก้หรือสร้างไฟล์โค้ดให้เองโดยไม่ได้ขอ** ยกเว้นเมื่อผู้ใช้สั่งตรง ๆ ให้ช่วยแก้หรือ commit/push
2. **รูปแบบการสอน/แนะนำ:**
   - แสดงเฉพาะ **โครงสร้างโฟลเดอร์** ให้ดู (ไม่ต้องให้คำสั่ง `mkdir` / `New-Item`)
   - ให้ **โค้ดพร้อมคำอธิบายคู่กันทีละไฟล์** เป็นขั้น ๆ (ทีละโมดูล ไม่โยนโค้ดเยอะเกินในครั้งเดียว)
   - เจ้าของโปรเจกต์มีพื้นฐานจาก **Go + GORM + `gorm gen`** และสถาปัตยกรรม **Controller → Service → Repository** (สามารถเปรียบเทียบกับฝั่ง Go ได้จะช่วยให้เข้าใจเร็วมาก)
   - สื่อสารด้วยภาษาไทย กระชับ เข้าใจง่าย
3. **สไตล์การตั้งชื่อที่ตกลงไว้:**
   - ใช้ **PEP 8 (`snake_case`)** สำหรับชื่อไฟล์/ฟังก์ชัน/ตัวแปร และ **`PascalCase`** สำหรับ Class/Schema
   - ใช้ **ชื่อฟังก์ชันเหมือนกันทั้ง 3 ชั้น (`router` → `service` → `repo`)** เพื่อให้ไล่ flow ง่าย เช่น `get_languages`, `get_courses`, `create_course`, `join_course`
   - ชื่อไฟล์: `schemas/<name>.py`, `repositories/<name>_repo.py`, `services/<name>_service.py`, `routers/<name>_route.py`
4. **ลำดับการทำ Auth/JWT:** ตอนนี้ **ยังไม่ต้องทำ JWT / Auth Middleware** ให้รับ `instructor_id` หรือ `student_id` ผ่าน query/body ไปก่อนเพื่อให้โฟกัสการเขียน API + SQLAlchemy ให้คล่อง แล้วค่อยเสียบ JWT/RBAC (`Depends`) ทีหลัง
5. **อัปเดตเอกสาร Obsidian Vault (`docs/`) ทุกครั้งที่เสร็จงาน:** โฟลเดอร์ `docs/` ใช้เปิดเป็น **Obsidian Vault** ด้วย ทุกครั้งที่ผู้ใช้ทำโมดูลเสร็จหรือ commit งาน ให้ Agent อัปเดต `docs/PROGRESS_LOG.md`, อัปเดตโน้ตสรุปใน `docs/modules/<nn>-<name>.md` (YAML properties เพื่อให้ `docs/Modules.base` อัปเดตอัตโนมัติ), อัปเดต `docs/00-Home.md`, `docs/IPASS-Roadmap.canvas` และเช็กถูกใน `docs/BACKEND_HANDOFF.md` ให้ทันที เพื่อให้ผู้ใช้กลับมาอ่านทบทวนได้ง่ายตลอดเวลา

---

## 2. โปรเจกต์ IPASS คืออะไร และทำอะไรได้บ้าง

**IPASS (Intelligent Programming Assessment & Sandbox System)** คือแพลตฟอร์มจัดสอบและตรวจประเมินผลโค้ดเขียนโปรแกรมอัตโนมัติอัจฉริยะสำหรับมหาวิทยาลัย (อ้างอิงบริบทบัญชี `@msu.ac.th`)

### ความสามารถหลักของระบบทั้งหมด
1. **ระบบบทบาทผู้ใช้ 3 ระดับ (RBAC — ตาราง `roles`, `users`):**
   - **`SUPER_ADMIN`:** จัดการบัญชีผู้ใช้ทั้งหมด เปลี่ยนบทบาท ระงับ/ปลดระงับบัญชี (`ACTIVE`/`SUSPENDED`) และดูสุขภาพของ Docker Worker / คิวตรวจ / LLM Server
   - **`INSTRUCTOR` (อาจารย์ผู้สอน):** สร้างรายวิชา, เพิ่ม/ลบนิสิตในรายวิชา, สร้างคลังโจทย์ (พร้อมภาษาที่อนุญาต, กฎการใช้ Library, โค้ดเฉลยต้นแบบ `reference_solution`, Public/Hidden Test Cases), สร้างและอนุมัติรอบสอบ (`is_approved`), ตั้ง Whitelist, ดูผลคะแนนและ Export Excel (`.xlsx`)
   - **`STUDENT` (นิสิต/ผู้สอบ):** ลงทะเบียน/เข้าสู่ระบบ (รหัสผ่าน `bcrypt` หรือ Google OAuth `@msu.ac.th`), เข้าร่วมรายวิชา, เข้าห้องสอบ Split-Screen พร้อม Monaco Editor, กดรันทดสอบตัวอย่าง (Dry Run), ส่งคำตอบหลายข้อพร้อมกันได้แบบ Async, ดูผลตรวจ/คะแนน, ดู Leaderboard (`leaderboard_enabled`) และทบทวนผลพร้อมคำแนะนำ AI หลังสอบ (`allow_review`)
2. **การรันโค้ดใน Docker Sandbox แยกส่วน (`runner/Dockerfile`):**
   - รองรับ **4 ภาษา:** `Python 3` (`python3`), `C11` (`c11`), `C++17` (`cpp17`), `Java 17` (`java17`)
   - คอมไพล์ 1 ครั้งแล้วรันครบทุก Test Case ทีละเคสใน **1 Container ต่อ 1 การส่ง** (`--network=none`, `--read-only`, `--cap-drop=ALL`, `--security-opt=no-new-privileges:true`, `--user=10001:10001`, `--memory`, `--pids-limit=64`)
   - ไม่เคยส่ง Hidden Test Cases (`is_public = FALSE`) หรือ `reference_solution` ให้ฝั่งเบราว์เซอร์นิสิต
3. **การตรวจประเมินแบบผสมผสาน (Hybrid Evaluation: Docker Exact Match + AI Semantic & Logic):**
   - **ด่านที่ 1 (Docker Execution):** รันทุก Test Case จริง เก็บผลลัพธ์, `runtime_ms`, `memory_kb` และแยกสถานะ `AC`, `WA`, `RE`, `CE`, `TLE` (หากเป็น `CE` บันทึก 0 คะแนนพร้อม stderr ทันทีโดยไม่ส่งไปเปลืองคิว LLM)
   - **ด่านที่ 2 (LLM Evaluation):** ส่งโค้ด + โจทย์ + กฎ Library + ผลรันไปให้ OpenAI-compatible LLM (`spark-llm.csmsu.net` โมเดล `qwen3.6-35b-a3b` หรือ Ollama/DeepSeek) ประเมิน:
     - `semantic_similarity` (0–100): รองรับกรณีค่าคำตอบถูกครบแต่รูปแบบต่างเล็กน้อย เช่น ช่องว่างหรือจุลภาคปิดท้าย (`10, 20, 30,` vs `10, 20, 30` → ~`95%` ผ่านเกณฑ์ `>= 95%`) แต่ถ้าตัวเลขผิดจริงต้องปัดตก
     - `logic_similarity` (0–100): ความถูกต้องของอัลกอริทึมเทียบกับโจทย์/เฉลย (ให้ 0 ทันทีหาก hardcode หรือผิดกฎ Library)
     - `library_compliant` (boolean): ตรวจโหมด `UNRESTRICTED`, `NO_LIBRARY`, `STANDARD_ONLY` และรายการ `problem_libraries` (เช่น จับ `<sys/queue.h>` ได้แม้ output ถูก 100%)
     - เป้าหมายเพิ่มเติมฝั่ง FastAPI: เก็บ `ai_feedback`, `code_quality_score` และส่ง `reference_solution` เข้าประเมินด้วย
4. **ฐานข้อมูล PostgreSQL / Supabase ครบ 15 ตาราง (เชื่อมตรงจาก `app/models/tables.py`):**
   - `roles`, `languages`, `users`, `courses`, `user_courses`, `exams`, `exam_whitelists`, `problems`, `problem_languages`, `problem_libraries`, `exam_problems`, `test_cases`, `submissions`, `submission_test_results`, `evaluation_results`
   - *(ปัจจุบัน Frontend ใน repo `ipass` ยังรันสมบูรณ์บน Next.js Route Handlers + Supabase RPC อยู่ เป้าหมายของ repo `ipass-backend` นี้คือสร้าง FastAPI Backend ให้ครบตามเอกสารโครงการแล้วค่อยสลับ Frontend มาเรียก FastAPI แทน)*

---

## 3. Architecture ที่ใช้

- **ระดับทั้งระบบ:** **Decoupled Frontend–Backend (แยก 2 Repo)**
  - `ipass` (Next.js Frontend + NextAuth Google SSO) เรียก REST API ไปที่ `ipass-backend` (FastAPI)
- **ระดับภายใน `ipass-backend`:** **Layered Architecture (Router → Service → Repository)** + **Asynchronous Grading Queue**

```mermaid
flowchart TD
  CLIENT["HTTP Request (Swagger / Next.js Frontend)"]
  ROUTER["1. Router Layer — app/routers/ (เทียบเท่า Controller)"]
  SCHEMA["Pydantic DTO — app/schemas/ (Validate Input & Filter Output)"]
  SERVICE["2. Service Layer — app/services/ (Business Logic, Queue, Docker, LLM)"]
  REPO["3. Repository Layer — app/repositories/ (SQLAlchemy 2.0 Queries)"]
  MODEL["ORM Models — app/models/tables.py (15 Tables จาก sqlacodegen)"]
  DB[("Supabase PostgreSQL (Session Pooler :5432)")]

  CLIENT --> ROUTER
  ROUTER <--> SCHEMA
  ROUTER --> SERVICE --> REPO --> MODEL --> DB
```

### หน้าที่ของแต่ละชั้น
- **`app/routers/`** *(เทียบเท่า `controllers/`)*: รับ HTTP Request, รับ `db: Session = Depends(get_db)`, เรียก `service`, คืน JSON ตาม `response_model` (ไม่เขียน SQL หรือ Business Logic ยาว ๆ ใน Router)
- **`app/schemas/`**: นิยาม Pydantic `BaseModel` ขาเข้า (`*Create`, `*Update`, `*Request`) และขาออก (`*Response` ที่ตั้ง `ConfigDict(from_attributes=True)`) เพื่อตรวจ input และกันฟิลด์ลับหลุดออกไป
- **`app/services/`**: Business Logic ทั้งหมด, โยน `HTTPException` (`404`, `409`, `400`, `403`), และเป็นที่อยู่ของ `docker_runner.py`, `llm_grader.py`, `grading_queue.py`
- **`app/repositories/`**: คำสั่ง SQLAlchemy 2.0 (`select(...)`, `db.get(...)`, `db.add(...)`, `db.commit()`) คุยกับฐานข้อมูลอย่างเดียว
- **`app/models/tables.py`**: ORM Model ทั้ง 15 ตารางที่เจนอัตโนมัติจาก Supabase ด้วย `sqlacodegen`

---

## 4. ไลบรารีที่ใช้ทั้งหมด และหน้าที่ของแต่ละตัว (`requirements.txt`)

| ไลบรารี | เวอร์ชันในโปรเจกต์ | หน้าที่การใช้งาน | เทียบฝั่ง Go |
| :--- | :---: | :--- | :--- |
| **`fastapi`** | `0.168.4` | Web Framework สร้าง REST API, Dependency Injection (`Depends`), และสร้าง Swagger UI (`/docs`) อัตโนมัติ | Gin / Fiber |
| **`uvicorn`** | `0.58.0` | ASGI Server สำหรับรันแอป FastAPI (`python -m app.main`) | `net/http` server |
| **`SQLAlchemy`** | `2.x` | ORM หลัก จัดการ Connection Pool, `Session`, Transaction และ Query ฐานข้อมูลแบบมี Type Hint (`Mapped[...]`) | GORM |
| **`sqlacodegen`** | ล่าสุด | เครื่องมืออ่าน Schema 15 ตารางจาก Supabase แล้วเจนไฟล์ `app/models/tables.py` อัตโนมัติ | `gorm gen` |
| **`psycopg` + `psycopg-binary` + `psycopg-pool`** | `3.3.10` / `3.3.4` | PostgreSQL Driver (v3) เชื่อมต่อ Supabase ผ่าน `postgresql+psycopg://...` | `pgx` |
| **`pydantic` + `pydantic-settings`** | `2.14.4` / `2.16.4` | ตรวจ Validation ของ Request/Response DTO (`schemas/`) และโหลด `.env` แบบมี Type Checking (`config.py`) | Struct + Validator + Viper |
| **`httpx`** | `0.29.0` | Async HTTP Client (`httpx.AsyncClient`) สำหรับยิงไปเรียก LLM Server (`/chat/completions`) แบบไม่บล็อก Event Loop | `net/http` client |
| **`PyJWT`** | `2.15.1` | เซ็นและตรวจสอบ JWT Token (เตรียมไว้ใช้ตอนเปิดระบบ Auth/RBAC ภายหลัง) | `golang-jwt` |
| **`bcrypt`** | `5.1.0` | แฮชและตรวจสอบรหัสผ่านผู้ใช้ในตาราง `users.password_hash` | `x/crypto/bcrypt` |
| **`pytest` + `pytest-asyncio`** | `9.2.0` / `1.5.0` | รัน Unit / Integration / Async Load Test ฝั่ง Backend | `go test` |

---

## 5. สิ่งที่ทำเสร็จแล้วใน `ipass-backend` ตอนนี้

### โครงสร้างไฟล์ที่มีอยู่จริงใน Repo
```text
ipass-backend/
├── .env                        # (gitignored) ตั้งค่า DATABASE_URL, LLM_*, RUNNER_* ครบแล้ว
├── .env.example                # ตัวอย่างตัวแปร .env (ไม่มี secret)
├── .gitignore                  # ignore .venv/, __pycache__/, .env*
├── requirements.txt            # แพ็กเกจ Python ทั้งหมด (.venv สร้างและลงครบแล้ว)
├── docs/                       # เปิดเป็น Obsidian Vault ได้เลย
│   ├── 00-Home.md              # หน้าหลัก (MOC / Dashboard) ฝังตาราง Modules.base
│   ├── Modules.base            # Obsidian Base (Table + Cards view ของทุกโมดูล)
│   ├── IPASS-Roadmap.canvas    # แผนผังภาพรวมสถาปัตยกรรม + โมดูล (Obsidian Canvas)
│   ├── PROGRESS_LOG.md         # ไทม์ไลน์ความคืบหน้า & ตาราง API ที่พร้อมใช้
│   ├── BACKEND_HANDOFF.md      # ไฟล์นี้
│   ├── backend-docs.md         # เอกสารสรุปโครงสร้างเริ่มต้น
│   └── modules/                # โน้ตสรุปแยกทีละโมดูล (01-Setup-and-Languages.md .. 07-Extra-and-Admin.md)
├── runner/
│   ├── Dockerfile              # Docker sandbox image (eclipse-temurin:21 + python3 + gcc + g++, user 10001)
│   └── README.md
└── app/
    ├── __init__.py
    ├── main.py                 # FastAPI app, GET /health, include languages_route, รันด้วย python -m app.main
    ├── config/
    │   ├── __init__.py
    │   └── config.py           # Settings(BaseSettings) อ่าน .env
    ├── database/
    │   ├── __init__.py
    │   └── dbconnect.py        # create_engine (postgresql+psycopg://), SessionLocal, get_db()
    ├── models/
    │   ├── __init__.py
    │   └── tables.py           # ORM Models ครบทั้ง 15 ตาราง (เจนจาก Supabase ด้วย sqlacodegen)
    ├── schemas/
    │   ├── __init__.py
    │   ├── language.py         # LanguageResponse (เสร็จแล้ว)
    │   ├── course.py           # CourseCreate/Response/Join/Member (เสร็จแล้ว)
    │   ├── problem.py          # ProblemBase/Create/Update/Response + Nested Schemas (เสร็จแล้ว)
    │   └── exam.py             # ExamCreate/Update/Response + ExamPaper + ExamSubmission (เสร็จแล้ว)
    ├── repositories/
    │   ├── __init__.py
    │   ├── langauge_repo.py    # get_languages() (เสร็จแล้ว)
    │   ├── course_repo.py      # ครบทุก query ของ courses + user_courses (เสร็จแล้ว)
    │   ├── problem_repo.py     # Multi-Table Transaction + selectinload ของ problems (เสร็จแล้ว)
    │   └── exam_repo.py        # Nested selectinload + EXISTS whitelist + Multi-Table ของ exams (เสร็จแล้ว)
    ├── services/
    │   ├── __init__.py
    │   ├── language_service.py # get_languages() (เสร็จแล้ว)
    │   ├── course_service.py   # ครบทั้ง 5 ฟังก์ชันของ courses (เสร็จแล้ว)
    │   ├── problem_service.py  # ครบทั้ง 4 ฟังก์ชันของ problems + @dataclass helper (เสร็จแล้ว)
    │   └── exam_service.py     # ครบทั้ง 5 ฟังก์ชันของ exams + กรอง Hidden Cases (เสร็จแล้ว)
    └── routers/
        ├── __init__.py
        ├── languages_route.py  # GET /api/v1/languages (เสร็จแล้ว + เทสผ่าน /docs แล้ว)
        ├── course_route.py     # ครบทั้ง 5 endpoints ของ courses (เสร็จแล้ว)
        ├── problem_route.py    # ครบทั้ง 4 endpoints ของ problems (เสร็จแล้ว)
        └── exam_route.py       # ครบทั้ง 5 endpoints ของ exams (เสร็จแล้ว)
```

### จุดเล็ก ๆ ในโค้ดปัจจุบันที่ควรบอกผู้ใช้ให้แก้ตอนใช้งานจริง
1. ใน `app/config/config.py` บรรทัดที่ 6 มีพิมพ์ตก: `llm_mode: str = ""` → ควรแก้เป็น **`llm_model: str = ""`** เพื่อให้ตรงกับ `LLM_MODEL` ใน `.env` ก่อนทำด่าน LLM Grader
2. ชื่อไฟล์ `app/repositories/langauge_repo.py` สะกดสลับตัว `a/u` (ปัจจุบัน `language_service.py` import ตรงกันอยู่จึงรันได้ปกติ แต่สามารถรีเนมเป็น `language_repo.py` ให้สะอาดได้ถ้าต้องการ)

---

## 6. สรุปจำนวน API ทั้งหมด: ทำแล้วกี่เส้น / เหลือกี่เส้น

- **ทำเสร็จและรันผ่านแล้ว:** **`16` เส้น**
  - `GET /health`
  - `GET /api/v1/languages`
  - Courses ทั้ง 5 เส้น (`GET /api/v1/courses`, `POST /api/v1/courses`, `POST /api/v1/courses/join`, `POST /api/v1/courses/{course_id}/members`, `DELETE /api/v1/courses/{course_id}/members/{email}`)
  - Problems ทั้ง 4 เส้น (`GET /api/v1/problems`, `POST /api/v1/problems`, `PUT /api/v1/problems/{problem_id}`, `DELETE /api/v1/problems/{problem_id}`)
  - Exams & Reports ทั้ง 5 เส้น (`GET /api/v1/exams`, `POST /api/v1/exams`, `PUT /api/v1/exams/{exam_id}`, `GET /api/v1/exams/{exam_id}/paper`, `GET /api/v1/exams/{exam_id}/submissions`)
- **เหลือกลุ่มที่ 1 (เส้นหลักเพื่อให้แทนที่ระบบเดิมใน Next.js ได้ครบ 100%):** **`6` เส้น**
- **เหลือกลุ่มที่ 2 (เส้นเสริมให้ครบทุกฟีเจอร์ในเอกสาร `ipass_docs.md`):** **`7` เส้น**
- **รวมทั้งหมดที่ยังเหลือ:** **`13` เส้น**

### รายละเอียดงานที่เหลือทีละกลุ่ม (เรียงตามลำดับที่ควรทำ)

#### 1. Courses — ✅ เสร็จครบทั้ง `5` เส้นแล้ว *(commit `d5bb2d8`)*
- [x] `GET /api/v1/courses` — ดึงรายวิชา (กรองตาม `instructor_id` หรือ `student_id`)
- [x] `POST /api/v1/courses` — อาจารย์สร้างรายวิชาใหม่ (เช็กซ้ำ `409`)
- [x] `POST /api/v1/courses/join` — นิสิตเข้าร่วมรายวิชา (idempotent คืน `already_enrolled`)
- [x] `POST /api/v1/courses/{course_id}/members` — อาจารย์เพิ่มนิสิตเข้าวิชาด้วยอีเมล
- [x] `DELETE /api/v1/courses/{course_id}/members/{email}` — อาจารย์นำนิสิตออกจากวิชา

#### 2. Problems — ✅ เสร็จครบทั้ง `4` เส้นแล้ว *(commit `fcc743c` — Multi-Table Transaction: `problems`, `problem_languages`, `problem_libraries`, `test_cases`)*
- [x] `GET /api/v1/problems` — ดึงคลังโจทย์ของอาจารย์
- [x] `POST /api/v1/problems` — สร้างโจทย์ใหม่พร้อมภาษา กฎ Library และ Public/Hidden Test Cases
- [x] `PUT /api/v1/problems/{problem_id}` — แก้ไขโจทย์ (ห้ามแก้ถ้าอยู่ในรอบสอบที่เปิดแล้วหรือมีคนส่งแล้ว)
- [x] `DELETE /api/v1/problems/{problem_id}` — ลบโจทย์

#### 3. Exams & Reports — ✅ เสร็จครบทั้ง `5` เส้นแล้ว *(commits `f305628`, `21424a4` — กรองไม่ส่ง Hidden Test Cases และ `reference_solution` ให้ฝั่งนิสิตเรียบร้อย)*
- [x] `GET /api/v1/exams` — ดึงรายการรอบสอบ (ฝั่งอาจารย์ดูทั้งหมด ฝั่งนิสิตเห็นเฉพาะ `is_approved = TRUE` และ `status = 'OPEN'`)
- [x] `POST /api/v1/exams` — สร้างรอบสอบ + จัดชุดโจทย์ (`exam_problems`) + Whitelist (`exam_whitelists`)
- [x] `PUT /api/v1/exams/{exam_id}` — แก้ไขรอบสอบ / กดอนุมัติ (`is_approved`) / เปลี่ยนสถานะ `DRAFT`/`OPEN`/`CLOSED`
- [x] `GET /api/v1/exams/{exam_id}/paper` — นิสิตดึงโจทย์เข้าห้องสอบ (เช็กเวลา `opens_at <= NOW() < closes_at`, ส่งเฉพาะ `is_public = TRUE`)
- [x] `GET /api/v1/exams/{exam_id}/submissions` — อาจารย์ดูประวัติการส่ง ผลรายเคส และคะแนนทั้งหมด

#### 4. Grading Engine (Docker Sandbox + Async Queue + Hybrid AI) — เหลือ `3` เส้น
- [ ] `POST /api/v1/exam/dry-run` — รันทดสอบโค้ด (Public Example หรือ Custom Input) ใน Docker Sandbox
- [ ] `POST /api/v1/exam/submit` — บันทึก `submissions` (`PENDING`), ส่งเข้าคิวเบื้องหลัง (`asyncio.Semaphore` + `asyncio.create_task`), ตอบ `202 Accepted` ทันทีพร้อม `submission_id` และ `queue_position`
- [ ] `GET /api/v1/exam/status/{submission_id}` — โพลเช็กสถานะคิว (`queued` / `running` / `grading` / `done` / `pending`) และผลคะแนน
  - *Services ที่ต้องสร้าง:* `services/docker_runner.py` (Batch 1 Container + `ready` handshake + วัด `memory_kb`), `services/llm_grader.py` (`httpx.AsyncClient` + Pydantic validation + retry 429/500/502/503/504 + `ai_feedback` + `code_quality_score` + ส่ง `reference_solution`), `services/grading_queue.py`

#### 5. Auth (ย้ายระบบบัญชีมาที่ FastAPI) — เหลือ `3` เส้น
- [ ] `POST /api/v1/auth/register` — สมัครนิสิต (`@msu.ac.th`, แฮชรหัสด้วย `bcrypt`, ผูก `exam_whitelists.student_id` ย้อนหลัง)
- [ ] `POST /api/v1/auth/login` — ล็อกอินด้วยรหัสนิสิต/อีเมล + `bcrypt.checkpw` + อัปเดต `last_login_at`
- [ ] `POST /api/v1/auth/google` — ซิงก์บัญชี Google SSO (`google_sub`)

#### 6. ฟีเจอร์เสริมตาม `ipass_docs.md` — เหลือ `7` เส้น
- [ ] `POST /api/v1/exams/{exam_id}/verify-room-code` — ตรวจสอบรหัสห้องสอบ (`room_code`)
- [ ] `GET /api/v1/exams/{exam_id}/leaderboard` — ตารางอันดับคะแนน (`leaderboard_enabled = TRUE`) เรียงตามคะแนนรวม + `runtime_ms`
- [ ] `GET /api/v1/exams/{exam_id}/review` — นิสิตดูโค้ดที่ส่ง ผลตรวจ และ `ai_feedback` ย้อนหลัง (`allow_review = TRUE`)
- [ ] `POST /api/v1/submissions/{submission_id}/regrade` — อาจารย์กดสั่งตรวจซ้ำงานที่ค้าง `PENDING`
- [ ] `GET /api/v1/admin/users` — `SUPER_ADMIN` ดูรายชื่อผู้ใช้ทั้งหมด
- [ ] `PATCH /api/v1/admin/users/{user_id}` — `SUPER_ADMIN` เปลี่ยน Role หรือระงับ/ปลดระงับบัญชี (`ACTIVE`/`SUSPENDED`)
- [ ] `GET /api/v1/admin/health` — `SUPER_ADMIN` ดูสถานะ Docker Runner, คิวงานที่กำลังรัน และสถานะ LLM Server

#### 7. งานปิดท้ายหลัง API ครบ
- [ ] เสียบระบบตรวจ JWT + RBAC (`app/security.py` ด้วย `Depends(require_student / require_instructor / require_admin)`)
- [ ] เขียนชุดทดสอบ `pytest` ใน `tests/` (รวมเทสจำลองโหลด 50 concurrent submissions และเทสความปลอดภัย Hidden Cases)
- [ ] เพิ่ม GitHub Actions CI (`.github/workflows/ci.yml`) สำหรับ `pytest` + build `runner/Dockerfile`
- [ ] เชื่อมฝั่ง Next.js (`ipass`) ให้เรียก API มาที่ `ipass-backend`

---

## 7. ข้อควรระวังทางเทคนิคสำคัญของ Repo นี้

1. **วิธีรันเซิร์ฟเวอร์ (จากโฟลเดอร์ราก `ipass-backend/`):**
   ```powershell
   .\.venv\Scripts\Activate.ps1
   python -m app.main
   ```
   - เปิด Swagger UI ที่ `http://127.0.0.1:8000/docs`
   - **ห้ามรัน** `cd app && python main.py` เพราะจะติด `ModuleNotFoundError: No module named 'app'`
2. **Windows Event Loop + SQLAlchemy + Docker:**
   - ใช้ Sync `SessionLocal` (`dbconnect.py`) + `postgresql+psycopg://` (ผ่าน Supabase **Session Pooler พอร์ต `5432`** ไม่ใช่ Transaction Pooler `6543/?pgbouncer=true`) เพื่อไม่ให้ชนบั๊ก `ProactorEventLoop` บน Windows และเพื่อให้ `asyncio.create_subprocess_exec("docker", ...)` ทำงานได้ปกติบน Windows
   - หากมีอักขระ `@` ในรหัสผ่าน DB ต้อง URL-encode เป็น `%40` ใน `DATABASE_URL`
3. **ห้ามใช้ Blocking I/O ใน `async def`:**
   - ใน route/service ที่เป็น `async def` ต้องใช้ `httpx.AsyncClient`, `asyncio.sleep`, `asyncio.create_subprocess_exec` และถ้าเรียกฟังก์ชัน DB ที่เป็น sync ให้ครอบด้วย `await asyncio.to_thread(...)`
4. **Concurrency & LLM Rate Limit:**
   - ใช้ `uvicorn` แบบ **`--workers 1`** เมื่อใช้ `asyncio.Semaphore` ในหน่วยความจำ เพื่อให้ลิมิต `RUNNER_MAX_CONCURRENT=4` และ `LLM_MAX_CONCURRENT=2` แชร์ร่วมกันจริงทั้งระบบ
   - จากการทดสอบจริงกับ `https://spark-llm.csmsu.net/v1` (`qwen3.6-35b-a3b`) เซิร์ฟเวอร์รับคำขอพร้อมกันได้ ~2–3 เส้น แนะนำคง `LLM_MAX_CONCURRENT=2` และตั้ง timeout ~`90s` พร้อม retry `2` รอบ
5. **Docker Image:**
   - Build image 1 ครั้งจากราก repo ด้วย `docker build --tag ipass-runner:local --file runner/Dockerfile runner` (ในเครื่องพัฒนาปัจจุบัน build ไว้พร้อมแล้ว)
   - ในการออกแบบ `docker_runner.py` ควรส่งสัญญาณ handshake `{"type": "ready"}` จาก Python harness ใน container ก่อนส่งคำสั่ง `compile` เพื่อป้องกัน Docker Desktop บน Windows ดรอป stdin ก่อน attach เสร็จ
