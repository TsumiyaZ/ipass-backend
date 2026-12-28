---
title: 03 — Problems
order: 3
module: problems
status: next
endpoints_done: 0
endpoints_total: 4
commit: "-"
summary: "คลังโจทย์ + ภาษา + กฎ Library + Public/Hidden Test Cases"
updated: 2026-12-28
tags:
  - ipass
  - module
  - problems
---

🏠 [[00-Home|หน้าหลัก]] · ← [[modules/02-Courses|02 — Courses]] · ถัดไป: [[modules/04-Exams-and-Reports|04 — Exams →]]

# 🔜 03 — โมดูล Problems (งานถัดไป)

> [!todo] เป้าหมายของโมดูลนี้
> ฝึกเขียน **Multi-Table Transaction** ลง 4 ตารางพร้อมกัน (`problems`, `problem_languages`, `problem_libraries`, `test_cases`)

## 🔌 Endpoints ที่จะทำ (`0 / 4`)

- [ ] `GET /api/v1/problems` — ดึงคลังโจทย์ของอาจารย์
- [ ] `POST /api/v1/problems` — สร้างโจทย์ใหม่พร้อมภาษา กฎ Library และ Public/Hidden Test Cases
- [ ] `PUT /api/v1/problems/{problem_id}` — แก้ไขโจทย์ *(ห้ามแก้ถ้าอยู่ในรอบสอบที่เปิดแล้วหรือมีคนส่งแล้ว)*
- [ ] `DELETE /api/v1/problems/{problem_id}` — ลบโจทย์
