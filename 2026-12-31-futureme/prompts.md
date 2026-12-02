# Work-order prompts — FutureMe

> ให้ AI codegen (Cursor / Claude / v0 / Lovable / FlutterFlow ฯลฯ) ทำทีละ prompt ตามลำดับ ใช้ `schemas.json` เป็นสัญญาข้อมูล และ `reference/futureme.py` เป็นตรรกะต้นแบบ (port เป็น TypeScript/Dart ได้ แต่ต้องผ่าน `reference/tests.py` ทุกข้อ ผลลัพธ์ต้องตรงกัน) ทุกเวลาใช้โซน Asia/Bangkok

**P0 — Scaffold**: สร้างแอปมือถือ (PWA / Flutter / React Native) ภาษาไทยเป็นหลัก สลับ EN ได้ ใช้ design tokens ใน prd.md (กรมท่า #10143A ทอง #FFC857 ชมพู #FF6B9D ไลแลค #A48BFF ครีม #FFF7EC แดงครั่ง #C8283C, Kanit + Sarabun) พื้นดาว + พลุจาง ๆ; port `futureme.py` + `fixtures.py` + รัน tests ให้ผ่าน 33 ข้อ

**P1 — Onboarding**: ชื่อเล่น อายุ (< 8 → ให้ผู้ปกครองสร้าง, < 13 → อวาตาร์), วันเกิด (MM-DD), ตั้ง biometrics lock, อธิบาย 3 บรรทัด "พูด → ปิดผนึก → เปิดปีหน้า" + ปุ่มอนุญาตไมค์/แจ้งเตือน

**P2 — Talk → Letter (A1)**: ปุ่มไมค์ใหญ่ อัดได้ 10–120 วิ (หรือพิมพ์) → STT ภาษาไทย → A1 → `AiLetter` → `build_letter(ai, age)` → แสดงจดหมายพิมพ์ขึ้นทีละบรรทัด ไฮไลต์ `[ซ่อน]` แก้ได้ทุกบรรทัด; flags: `too_short` ชวนเล่าเพิ่ม, `crisis_support` แสดงการ์ดอ่อนโยน + 1323 (ไม่บล็อก) Output `Letter`.

**P3 — Postcard (A2)** ⭐: เลือกสไตล์ 4 แบบ + เซลฟี่ (ถ้า ≥ 13 ปี) → `postcard_request(letter.hope_tags, style, hopes_text, age)` → โมเดลภาพ (image edit โดยใช้เซลฟี่เป็น reference) 1080×1350 → อนิเมชันพลิกโปสการ์ด + ป้าย `label_th`; `claim_in_hope` แสดงหมายเหตุสั้น ๆ; นับ `quota()`. Output `PostcardRequest`.

**P4 — Predictions & prices**: การ์ดปัด 12 ข้อจาก `PREDICTIONS` (ตัวเลข = สไลเดอร์+หน่วย, ใช่/ไม่ใช่, เลือกเดือน, ข้อความสั้น) ข้ามได้; จดราคา 6 อย่างจาก `SNAPSHOT` (ข้ามได้) เก็บในแคปซูล

**P5 — Countdown & seal**: `countdown(now, midnight_of(now))` อัปเดตทุกวินาที เฟส last_hour (ปุ่ม "ชวนครอบครัว") → final_minute → final_ten (ตัวเลขยักษ์ + haptic) → celebrate (พลุ + เสียง) → `default_open_at()` + `seal_capsule()` เข้ารหัส AES-GCM ฝั่งเครื่อง ส่ง ciphertext + `open_at` ขึ้นเซิร์ฟเวอร์ กุญแจเก็บแยก ปล่อยเมื่อถึงเวลาเซิร์ฟเวอร์ Output `Capsule`.

**P6 — Group capsule**: สร้างกลุ่ม → `group_capsule()` รหัสเชิญ + QR + ลิงก์ LINE → สมาชิกเขียนของตัวเอง (P2) → กระดานสถานะ "เขียนแล้ว 3/4 · รอ มิว" + ปุ่มสะกิด → ปิดผนึกพร้อมกันเที่ยงคืน; เด็กต้องมีผู้ปกครอง. Output `GroupCapsule`.

**P7 — Hints & lock screen**: หน้าแคปซูล: ซอง + ตราครั่ง + `countdown(now, open_at)`; แจ้งเตือนตาม `capsule.hints` (19:00) แสดง `text_th` เท่านั้น; ปุ่ม "ขอเปิดก่อน" → ยืนยัน 2 ชั้น → `can_open(capsule, now, early_request_at)` รอ 24 ชม. Output `OpenGate`.

**P8 — Reveal ceremony**: เมื่อ `can_open().open` → อนิเมชันซองแตก → TTS อ่าน `body_th` (เลือกเสียงได้) → คำถามถึงตัวเอง → กรอกคำตอบจริง 12 ข้อ + ตัดสินข้อความเอง → `reveal()` → คะแนน + ฉายา + เทียบราคา → ปุ่ม "เขียนตอบปีหน้า" (กลับ P2). Output `Reveal`.

**P9 — Chain & backup**: `capsule_chain(years)` สตรีค + เหรียญ; Export PDF เข้ารหัส + ตั้งอีเมลถึงตัวเองตามวันเปิด (opt-in); ลบแคปซูลได้ทุกเมื่อ. Output `Chain`.

**P10 — Share & Reel**: `share_card(kind)` sealed / reveal_score / group 1080×1350 (ไม่มีช่องเนื้อหาเลย) → `reel_plan()` canvas 1080×1920 7 ช็อต 120 BPM → MediaRecorder/FFmpeg. Output `ShareCard`, `ReelPlan`.

**P11 — Quota / Guard**: `quota()` ฟรี 1 แคปซูล/ปี + โปสการ์ด 3 ภาพ/วัน; `safety_guard()` ทุก flag; `privacy_check(flags, age, sharing, include_content)` ก่อนส่งภาพให้โมเดลและก่อนแชร์

**P12 — QA**: รัน `reference/tests.py` (33 tests) และ validate output ทุกตัวกับ `schemas.json`; ทดสอบ: เปลี่ยนเวลาเครื่องไปปีหน้า (ต้องยังเปิดไม่ได้), เวลาไม่มีโซน = ICT, จดหมายสั้น, จดหมายใจหนัก, เด็ก 11 ปี, เด็ก 6 ปี, กลุ่ม 13 คน (ต้องปฏิเสธ), แชร์พร้อมเนื้อหา (ต้องบล็อก), offline ตอนเที่ยงคืน (ปิดผนึกในเครื่องก่อน แล้ว sync)

## AI prompts

**A1 — Letter writer (JSON only)**
```
คุณคือผู้ช่วยเรียบเรียงจดหมายของแอป FutureMe รับข้อความถอดเสียงภาษาไทยที่ผู้ใช้พูดถึงตัวเอง แล้วตอบ JSON ตาม schema AiLetter เท่านั้น:
{body_th: จดหมายถึงตัวเองปีหน้า ขึ้นต้น "ถึง<ชื่อ>ปี <ปีหน้า พ.ศ.>" ใช้สรรพนามและสำนวนของผู้ใช้ 300–900 ตัวอักษร,
 highlights[], proud[], worries[], hopes[], questions[] (อย่างละไม่เกิน 5 ข้อ สั้น ๆ),
 hope_tags: เลือกจาก travel|learn|family|friends|pet|home|create|career|hobby|garden|kindness ไม่เกิน 3,
 tone: warm|playful|gentle|neutral}
กฎ: ใช้เฉพาะสิ่งที่ผู้ใช้พูด ห้ามเพิ่มเหตุการณ์ ชื่อคน ตัวเลข หรือคำสัญญาที่ไม่ได้พูด; ห้ามทำนายอนาคต ห้ามให้คำแนะนำทางการแพทย์หรือการเงิน;
ถ้าผู้ใช้พูดเรื่องเศร้าหรือหนักใจ ให้เรียบเรียงอย่างอ่อนโยน ไม่ตัดสิน ไม่วินิจฉัย; ห้ามคัดลอกเลขบัตร เลขบัญชี หรือรหัสผ่าน (โค้ดจะซ่อนซ้ำอีกชั้น)
```

**A2 — Postcard (image edit)**: ใช้ `prompt_en` และ `negative_en` จาก `PostcardRequest` + เซลฟี่ (หรืออวาตาร์) เป็น reference: "Keep the exact same face, age, skin tone, hairstyle and body shape. Stylised illustration only, not photorealistic. No text other than 'Hello from 2027'." 1080×1350 แล้ววางป้าย `label_th` มุมล่าง

**A3 — Reveal narrator**: "อ่านจดหมาย `body_th` ด้วยน้ำเสียงอบอุ่น ช้า ๆ ห้ามแก้ไข ห้ามเพิ่มคำ" (TTS) แล้ว "จาก `Reveal.score` และ `Reveal.snapshot` พูดสรุป 2 ประโยคแบบเพื่อนแซวเบา ๆ ใช้ตัวเลขจากข้อมูลเท่านั้น ห้ามทำนายปีถัดไป"

**A4 — Hint polisher** (optional): "ปรับ `Hint.text_th` ให้สั้นสนุก ≤ 70 ตัวอักษร คงชื่อหมวดและ emoji ห้ามเดาหรือเปิดเผยเนื้อหาจดหมาย"

**A5 — Share caption**: "จาก ShareCard เขียนแคปชันสั้น 2 โทน (ซึ้ง / ขำ) ภาษาไทย ≤ 2 บรรทัด + อังกฤษ ชวนเพื่อนเขียนถึงตัวเองปีหน้า ห้ามใส่เนื้อหาจดหมาย ห้ามทำนาย"
