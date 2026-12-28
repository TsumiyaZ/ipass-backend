---
title: 07 — Extra & Admin
order: 7
module: admin
status: todo
endpoints_done: 0
endpoints_total: 7
commit: "-"
summary: "Room Code, Leaderboard, Review, Regrade และระบบ Super Admin"
updated: 2026-12-28
tags:
  - ipass
  - module
  - admin
---

🏠 [[00-Home|หน้าหลัก]] · ← [[modules/06-Auth|06 — Auth]] · 📈 [[PROGRESS_LOG|ความคืบหน้า]]

# ⬜ 07 — ฟีเจอร์เสริม & Super Admin

## 🔌 Endpoints ที่จะทำ (`0 / 7`)

- [ ] `POST /api/v1/exams/{exam_id}/verify-room-code` — ตรวจสอบรหัสห้องสอบ (`room_code`)
- [ ] `GET /api/v1/exams/{exam_id}/leaderboard` — ตารางอันดับคะแนน (`leaderboard_enabled = TRUE`)
- [ ] `GET /api/v1/exams/{exam_id}/review` — นิสิตดูโค้ดที่ส่งและ `ai_feedback` ย้อนหลัง (`allow_review = TRUE`)
- [ ] `POST /api/v1/submissions/{submission_id}/regrade` — อาจารย์สั่งตรวจซ้ำงานที่ค้าง `PENDING`
- [ ] `GET /api/v1/admin/users` — `SUPER_ADMIN` ดูรายชื่อผู้ใช้ทั้งหมด
- [ ] `PATCH /api/v1/admin/users/{user_id}` — `SUPER_ADMIN` เปลี่ยน Role หรือระงับ/ปลดระงับบัญชี
- [ ] `GET /api/v1/admin/health` — `SUPER_ADMIN` ดูสุขภาพ Docker Runner, คิวงาน และ LLM Server
