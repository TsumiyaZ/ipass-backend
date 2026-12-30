---
title: IPASS Backend — Home
tags:
  - ipass
  - moc
  - dashboard
updated: 2026-12-30
progress: 16/29
---

# 🏠 IPASS Backend — หน้าหลัก

> [!abstract] ความคืบหน้าปัจจุบัน — ==16 / 29 Endpoints (55%)== 🎉 ทะลุครึ่งทางแล้ว!
> `█████████░░░░░░░`
> - **ล่าสุดที่เสร็จ:** [[modules/04-Exams-and-Reports|04 — Exams & Reports]] (`5` เส้น · commit `21424a4`)
> - **งานถัดไป:** [[modules/05-Grading-Engine|05 — Grading Engine]] (`3` เส้น · Docker Sandbox + Async Queue + LLM)

---

## 🧭 ทางลัด (Quick Links)

- 📈 [[PROGRESS_LOG|Progress Log]] — ไทม์ไลน์อัปเดต & รายการ API ที่พร้อมใช้
- 🗺️ [[IPASS-Roadmap.canvas|Roadmap Canvas]] — แผนผังภาพรวมสถาปัตยกรรมและทุกโมดูล
- 📊 [[Modules.base|Modules Base]] — ตาราง / การ์ดสรุปทุกโมดูล (กรองดูได้)
- 📘 [[BACKEND_HANDOFF|Backend Handoff]] — สเปกโครงการทั้งหมดและกติกาการทำงาน

---

## 📚 ภาพรวมทุกโมดูล

![[Modules.base#ภาพรวมทุกโมดูล]]

---

> [!tip]- ⚡ คำสั่งรันเซิร์ฟเวอร์ & ลิงก์เทส (คลิกเพื่อเปิด)
> รันจากโฟลเดอร์ราก `ipass-backend/`:
> ```powershell
> .\.venv\Scripts\Activate.ps1
> python -m app.main
> ```
> - **Swagger UI:** `http://127.0.0.1:8000/docs`
> - **ReDoc:** `http://127.0.0.1:8000/redoc`
> - **Health Check:** `http://127.0.0.1:8000/health`
