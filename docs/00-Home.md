---
title: IPASS Backend — Home
tags:
  - ipass
  - moc
  - dashboard
updated: 2026-12-28
progress: 7/29
---

# 🏠 IPASS Backend — หน้าหลัก

> [!abstract] ความคืบหน้าปัจจุบัน — ==7 / 29 Endpoints (24%)==
> `████░░░░░░░░░░░░`
> - **ล่าสุดที่เสร็จ:** [[modules/02-Courses|02 — Courses]] (`5` เส้น · commit `d5bb2d8`)
> - **งานถัดไป:** [[modules/03-Problems|03 — Problems]] (`4` เส้น · Multi-Table Transaction)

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
