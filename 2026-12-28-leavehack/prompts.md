# Work-order prompts — LeaveHack

> ให้ AI codegen (Cursor / Claude / v0 / Lovable ฯลฯ) ทำทีละ prompt ตามลำดับ ใช้ `schemas.json` เป็นสัญญาข้อมูล และ `reference/leavehack.py` เป็นตรรกะต้นแบบ (port เป็น TypeScript ให้ผลเท่ากับ `tests.py`)

**P0 — Scaffold**: สร้าง PWA (Next.js หรือ Vite + React + Tailwind) มือถือก่อน ภาษาไทยเป็นหลัก สลับ EN ได้ ใช้ design tokens ใน prd.md (น้ำเงิน #0E1A3A ทอง #FFC23D ส้ม #FF8A3D ฟ้า #7FD3FF ครีม #FFF6E3, Kanit + Sarabun) port `leavehack.py` → `src/logic/leavehack.ts` พร้อม unit test เทียบ `tests.py` ทั้ง 34 ข้อ (fixture พี่มายด์จาก `fixtures.py`) ใช้วันที่แบบ local date (ไม่มีเวลา/โซน) เก็บข้อมูลใน IndexedDB บนเครื่อง

**P1 — Profile**: ชื่อเล่น, อายุ (< 15 → `privacy_check(age=…)` โหมดวันหยุดโรงเรียน), รูปแบบงาน `PATTERNS` (จ.–ศ./จ.–ส./อ.–ส.), สิทธิ์พักร้อน, วันลายกมา + วันหมดอายุ, กติกาแจ้งล่วงหน้า (วัน), ค่ะ/ครับ. Output `User`, `WorkPattern`, `LeaveBalance`.

**P2 — Calendar source (A1)**: 3 การ์ด: "ธนาคาร (ทางการ ธปท. 37/2569)" / "ราชการ (ร่าง รอ ครม.)" → แบนเนอร์เหลือง `draft_calendar` / "ปฏิทินบริษัทของฉัน" → กล้อง/อัปโหลดประกาศ (ย่อ 1600 px ลบ EXIF) → A1 → `AiHolidayScan` → `parse_scan` → หน้าตรวจทีละบรรทัด (แก้วันที่/ชื่อได้ ลบ/เพิ่มได้) แถบแดงสำหรับ `rejected` + "ต้องตรวจ" ถ้า `needs_review` → `holiday_calendar("custom", custom=rows)`. Output `HolidayCalendar`, `ScanResult`.

**P3 — Year Plan** ⭐: สไลเดอร์วันลา 0–30 + ชิปเดือนห้ามลา + ปุ่ม "ล็อกวันที่ต้องลา" (ปฏิทินเลือกวัน) → `plan_year(cal, pattern, budget, blackout, must)` → ปุ่ม "หาวันหยุดยาว!" → heatmap 12 เดือนสว่างทีละเดือน (stagger 80 ms) แถบทองเชื่อมวันในช่วงเดียวกัน ตัวเลข headline นับขึ้น + การ์ดรายช่วง (วันที่ ลา n วัน หยุด m วัน วันนักขัตฤกษ์) + ปุ่ม "ขอลาช่วงนี้". `flag == over_budget` → การ์ดแดง. Output `YearPlan`, `Heatmap`.

**P4 — Bridge Finder & Mega Break**: แท็บ "ช่วงคุ้มสุด" → `bridges(cal, pattern, max_leave)` เรียงตาม ratio แสดงเป็นสะพานสีทอง + ป้าย "คุ้ม ×6"; แท็บ "หยุดยาวสุดช่วงเดียว" → สไลเดอร์ 1–10 → `mega_break()` แสดงช่วงบนปฏิทินเดือนนั้น. Output `BridgeList`, `Break`, `MegaBreak`.

**P5 — Wallpaper**: `wallpaper(heatmap, device)` → canvas วาดปฏิทิน 12 เดือนตามกริด เว้น `clock_safe_top_px` ด้านบน ธีม 4 แบบ (sunrise/night/pastel/minimal) + "ปี 2570" + ลายน้ำเล็ก → ดาวน์โหลด PNG. Output `Wallpaper`.

**P6 — Leave request + notice + ICS**: จากช่วงที่เลือก → `leave_request(..., leave_dates, ender)` 3 โทน → A2 เกลา (ต้องคงวันที่/จำนวนวันเดิม; ถ้า A2 เปลี่ยนตัวเลขให้ใช้ข้อความจากโค้ด) → ปุ่มคัดลอก/ส่ง LINE/อีเมล; `notice_check(today, start, notice_days)` ป้ายเขียว/เหลือง; `ics(events)` → ดาวน์โหลด `leavehack-2570.ics`. `planned_sick` → การ์ดแดง "ลาป่วยวางแผนล่วงหน้าไม่ได้" ไม่มีปุ่มคัดลอก. Output `LeaveRequest`, `NoticeCheck`, `IcsExport`.

**P7 — Leave wallet**: วงแหวนสิทธิ์ (ใช้แล้ว/วางแผน/เหลือ) + แถบวันลายกมา + แจ้งเตือนเมื่อ `expiring_soon` (Notification API); ติ๊ก "ลาแล้ว" ย้ายจาก planned → used. Output `LeaveBalance`.

**P8 — Team clash**: สร้างโค้ดทีม 6 ตัว (เก็บแค่ชื่อเล่น + วันที่ ไม่มีเหตุผล) หรือวาง JSON/QR แลกกันแบบออฟไลน์ → `team_clash(members, team_size, min_on_duty)` → ปฏิทินจุดแดงวันที่คนไม่พอ. Output `TeamClash`.

**P9 — Countdown & paydays**: วิดเจ็ต Home `next_break(today, plan)`; `paydays(day, rule)` ไอคอนเหรียญบนปฏิทิน. Output `NextBreak`, `Paydays`.

**P10 — Share / Reel**: `share_card(plan)` 1080×1350 "ปี 2570 ลา 10 วัน หยุดยาว 40 วัน" + มินิ heatmap (ไม่มีชื่อบริษัท/เหตุผล); `reel_plan()` → canvas 1080×1920 7 ช็อต 118 BPM → MediaRecorder. Output `ShareCard`, `ReelPlan`.

**P11 — Quota / Guard**: `quota()` สแกนประกาศฟรี 3 ครั้ง/วัน; `safety_guard()` ทุก flag; `privacy_check(flags, age)` ก่อนแชร์.

**P12 — QA**: รัน `reference/tests.py` (34 tests) และ validate output ทุกตัวกับ `schemas.json`; ทดสอบ: งบ 0 (ได้แค่ 1–4 พ.ค.), งบ 30, ทำงาน จ.–ส./อ.–ส., ห้ามลาทุกเดือน (ไม่มีช่วงที่ต้องลา), วันที่ล็อกเกินงบ (over_budget), ประกาศเบลอ/ผิดปี/ซ้ำ, ข้ามปี 31 ธ.ค., ลาป่วยวันอนาคต (blocked), .ics เปิดได้ใน Google/Apple Calendar.

## AI prompts

**A1 — Holiday notice scan (vision, JSON only)**
```
คุณคือผู้ช่วยของแอป LeaveHack ดูรูปประกาศวันหยุดประจำปีของบริษัท แล้วตอบ JSON ตาม schema AiHolidayScan เท่านั้น:
{source_th: หัวประกาศโดยย่อ (ตัดชื่อบริษัทจริงออก), confidence 0..1,
 rows: [{date: "YYYY-MM-DD" (แปลง พ.ศ. → ค.ศ. โดยลบ 543, เลขไทย → อารบิก), name_th: ชื่อวันหยุดตามประกาศ}]}
อ่านเฉพาะวันที่ที่เขียนในรูป ห้ามเติมวันหยุดเองจากความรู้ ห้ามเดา ถ้าตัวเลขไม่ชัดให้ใส่ตามที่เห็นและลด confidence
ห้ามคำนวณวันลา ช่วงหยุดยาว หรือสิทธิ์ใด ๆ
```

**A2 — Polish leave request**: "เกลาข้อความขอลานี้ให้ <tone> สุภาพ เป็นธรรมชาติแบบคนไทยในที่ทำงาน ใช้ <ค่ะ/ครับ> ห้ามเปลี่ยน/เพิ่ม/ลด วันที่ จำนวนวัน หรือชนิดการลา ห้ามแต่งเหตุผลป่วย อาการ หรือเหตุการณ์ที่ไม่มีในข้อความเดิม ห้ามเกิน 3 บรรทัด ตอบเฉพาะข้อความ"

**A3 — Break names & ideas**: "ตั้งชื่อเล่นสนุก ๆ ให้แต่ละช่วงหยุดยาวใน YearPlan (เช่น 'สงกรานต์ยาวเหยียด', 'หนีร้อนต้นพฤษภา') ≤ 18 ตัวอักษร + ไอเดียทำอะไร 1 บรรทัด (กลับบ้าน/เที่ยวใกล้/พักผ่อน) ห้ามเปลี่ยนวันที่หรือจำนวนวัน ห้ามชวนทำกิจกรรมเสี่ยง"

**A4 — Share caption**: "เขียนแคปชันแชร์ 2 บรรทัดจาก ShareCard (title_th, best_th) แบบภูมิใจนิด ๆ ขำ ๆ ใช้ตัวเลขจาก ShareCard เท่านั้น ห้ามใส่ชื่อบริษัท เหตุผลการลา หรือประชดหัวหน้า/เพื่อนร่วมงาน + เวอร์ชันอังกฤษ 1 บรรทัด"

**A5 — Team nudge**: "จาก TeamClash เขียนข้อความชวนทีมคุยเรื่องวันลาชนกัน 2 บรรทัด น้ำเสียงเป็นมิตร ไม่ชี้ตัวคนผิด ไม่ใส่เหตุผลการลาของใคร เสนอให้สลับวันหรือแบ่งเวร"
