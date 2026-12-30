---
title: 05 — Grading Engine
order: 5
module: grading
status: next
endpoints_done: 0
endpoints_total: 3
commit: "-"
summary: "Docker Sandbox Runner + Async Queue + Hybrid AI Grader"
updated: 2026-12-30
tags:
  - ipass
  - module
  - docker
  - llm
---

🏠 [[00-Home|หน้าหลัก]] · ← [[modules/04-Exams-and-Reports|04 — Exams]] · ถัดไป: [[modules/06-Auth|06 — Auth →]]

# 🔜 05 — โมดูล Grading Engine (งานถัดไป)

> [!info] องค์ประกอบหลักที่จะสร้าง
> - `services/docker_runner.py` — Batch 1 Container + `ready` handshake + วัด `memory_kb`
> - `services/llm_grader.py` — `httpx.AsyncClient` + Pydantic + retry + `ai_feedback` + `code_quality_score`
> - `services/grading_queue.py` — คิวเบื้องหลัง (`asyncio.Semaphore` + `asyncio.create_task`)

> [!warning] อย่าลืมแก้ก่อนทำด่าน LLM
> ใน `app/config/config.py` บรรทัดที่ 6 แก้ `llm_mode: str = ""` → **`llm_model: str = ""`** ให้ตรงกับ `.env`

## 🔌 Endpoints ที่จะทำ (`0 / 3`)

- [ ] `POST /api/v1/exam/dry-run` — รันทดสอบโค้ดใน Docker Sandbox
- [ ] `POST /api/v1/exam/submit` — บันทึก `PENDING`, ส่งเข้าคิว, ตอบ `202 Accepted` ทันที
- [ ] `GET /api/v1/exam/status/{submission_id}` — โพลเช็กสถานะคิวและผลคะแนน
