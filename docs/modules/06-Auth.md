---
title: 06 — Auth
order: 6
module: auth
status: todo
endpoints_done: 0
endpoints_total: 3
commit: "-"
summary: "สมัครสมาชิก @msu.ac.th, ล็อกอิน bcrypt, ซิงก์ Google SSO"
updated: 2026-12-28
tags:
  - ipass
  - module
  - auth
---

🏠 [[00-Home|หน้าหลัก]] · ← [[modules/05-Grading-Engine|05 — Grading]] · ถัดไป: [[modules/07-Extra-and-Admin|07 — Extra & Admin →]]

# ⬜ 06 — โมดูล Auth

## 🔌 Endpoints ที่จะทำ (`0 / 3`)

- [ ] `POST /api/v1/auth/register` — สมัครนิสิต (`@msu.ac.th`, แฮชด้วย `bcrypt`, ผูก `exam_whitelists` ย้อนหลัง)
- [ ] `POST /api/v1/auth/login` — ล็อกอิน + `bcrypt.checkpw` + อัปเดต `last_login_at`
- [ ] `POST /api/v1/auth/google` — ซิงก์บัญชี Google SSO (`google_sub`)
