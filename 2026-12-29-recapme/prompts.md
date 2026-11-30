# Work-order prompts — RecapMe

> ให้ AI codegen (Cursor / Claude / v0 / Lovable / FlutterFlow ฯลฯ) ทำทีละ prompt ตามลำดับ ใช้ `schemas.json` เป็นสัญญาข้อมูล และ `reference/recapme.py` เป็นตรรกะต้นแบบ (port เป็น TypeScript/Dart ให้ผลเท่ากับ `tests.py`)

**P0 — Scaffold**: สร้างแอปมือถือ (React Native/Expo หรือ Flutter เพื่ออ่านคลังรูปได้; PWA ใช้ได้กับการเลือกรูปหลายรูป) ภาษาไทยเป็นหลัก สลับ EN ได้ ใช้ design tokens ใน prd.md (ม่วง #1A1033 ชมพู #FF4F9A ส้ม #FF9F43 เหลือง #FFE066 มิ้นต์ #5CE1E6, Kanit + Sarabun) port `recapme.py` → `logic/recapme.ts` พร้อม unit test เทียบ `tests.py` ทั้ง 30 ข้อ (fixture คลังรูปสังเคราะห์ของฝ้ายจาก `fixtures.py`) เก็บผลใน SQLite/IndexedDB บนเครื่อง

**P1 — Permission & onboarding**: หน้าอธิบาย "ประมวลผลบนเครื่อง ไม่อัปโหลด ไม่ลบเอง" → ขอสิทธิ์คลังรูป (ทั้งหมด/เลือกอัลบั้ม) + อายุ (< 13 → `privacy_check(age=…)`) + ชื่อที่แสดงบนสไลด์. Output `User`.

**P2 — Library scan (A1)**: อ่าน metadata ทีละชุด 200 รูป (วันที่, ชนิด, ขนาด, GPS → reverse geocode บนเครื่องเป็นจังหวัด แล้วทิ้งพิกัด) + perceptual hash จากรูปย่อ 64 px → รูปย่อ ≤ 384 px ส่ง A1 (on-device model ก่อน, cloud เมื่อผู้ใช้อนุญาต) → `AiPhotoTag` → รวมเป็น `PhotoMeta` → `clean_library(photos, year)` แถบความคืบหน้า "ซ่อนของส่วนตัว n รายการ 🔒". Output `PhotoMeta`, `LibraryScan`.

**P3 — Year stats & persona**: `year_stats()` → หน้าแดชบอร์ด (กราฟแท่ง 12 เดือน, สตรีค, หมวดโดนัท, แผนที่ประเทศไทยระบายจังหวัดที่ไป — ไม่มีหมุดพิกัด) → `persona(stats)`; `enough == false` → การ์ด "ยังมีรูปไม่พอ" แทนสไลด์. Output `YearStats`, `Persona`.

**P4 — Wrapped story** ⭐: `story_slides(stats, persona, moments, name)` → เครื่องเล่นแบบสตอรี่ (แตะซ้าย/ขวา, กดค้างหยุด) ตัวเลขนับขึ้น 0.9 วิ พื้นหลังไล่สีตามหมวด สติกเกอร์ persona เด้งพร้อมเสียงกลองสั้น ๆ; แต่ละสไลด์ export เป็น PNG 1080×1920 ได้. Output `StorySlides`.

**P5 — Top 12 & poster**: `top_moments()` → กริด 12 ช่องกดเปลี่ยนรูปได้ (เสนอ 5 อันดับถัดไปของเดือนนั้น) → `collage(layout)` canvas วาดรูปในกรอบโพลารอยด์ + ป้ายเดือน + หัวข้อ "12 โมเมนต์ปี 2569" + ลายน้ำ → ก่อน export เรียก Privacy Shield เบลอหน้าคนอื่น. Output `TopMoments`, `MomentPick`, `Collage`.

**P6 — Privacy Shield**: `privacy_shield(items, consented, kids_present)` ก่อนทุกการแชร์: ลบ EXIF/GPS, เบลอหน้าที่ไม่ใช่ผู้ใช้และไม่อยู่ใน consented (face detection บนเครื่อง), ป้ายเตือนเด็ก; หน้าตั้งค่า "คนที่ยินยอมให้โชว์หน้า". Output `PrivacyShield`.

**P7 — Cleanup**: `cleanup(photos, today)` → การ์ด "ได้คืน 0.42 GB" + แท็บ รูปรัว (โชว์กลุ่ม รูปที่เก็บมีดาว) / เบลอ / แคปจอเก่า / วิดีโอใหญ่ → ติ๊กเลือก → ยืนยัน (`delete_confirm`) → ย้ายไปถังขยะของระบบ. ห้ามมีปุ่ม "ลบทั้งหมดทันที". Output `Cleanup`.

**P8 — People cards**: สร้างกลุ่มเอง (เลือกรูป) หรือใช้ face grouping บนเครื่อง → `people_card(label, ids, photos, consent)` การ์ด 1080×1350 + ข้อความจาก A4; consent=false → ใช้รูปที่ไม่เห็นหน้า/ไอคอนแทน. Output `PeopleCard`.

**P9 — Year vs year & On this day**: เก็บ `YearStats` ทุกปี → `year_vs_year(now, prev)`; ตั้งแจ้งเตือนรายวัน 19:00 → `on_this_day(today)` ถ้า notify. Output `YearVsYear`, `OnThisDay`.

**P10 — Captions, share & Reel**: `caption_facts()` → A3 แคปชันไทย/อังกฤษ 3 โทน → ตรวจว่าตัวเลขในข้อความตรงกับ facts (ถ้าไม่ตรง ใช้เทมเพลต) → `share_card(kind)`; `reel_plan()` → canvas 1080×1920 7 ช็อต 124 BPM → MediaRecorder/FFmpeg. Output `CaptionFacts`, `ShareCard`, `ReelPlan`.

**P11 — Quota / Guard**: `quota()` ฟรีสร้างสรุป 2 ครั้ง/วัน (สแกนซ้ำใช้ cache); `safety_guard()` ทุก flag; `privacy_check(flags, age)` ก่อนแชร์.

**P12 — QA**: รัน `reference/tests.py` (30 tests) และ validate output ทุกตัวกับ `schemas.json`; ทดสอบ: คลัง 0/8/50,000 รูป, ไม่มี GPS เลย (ข้ามหน้า places), เดือนที่ไม่มีรูป (ช่องว่าง), รูปถ่ายรัว 20 รูป, สลิป/บัตรต้องไม่โผล่ทุกหน้าจอ, ปีอธิกสุรทิน (29 ก.พ.), ผู้ใช้ < 13 ปี, ปิดเน็ตแล้วยังทำงานได้.

## AI prompts

**A1 — Thumbnail tagger (vision, JSON only)**
```
คุณคือตัวแท็กรูปของแอป RecapMe ดูรูปย่อ 1 รูป แล้วตอบ JSON ตาม schema AiPhotoTag เท่านั้น:
{category: food|cafe|travel|pet|friends|family|selfie|nature|sport,
 sensitive: null|slip|id_card|document|chat|medical|boarding_pass (สลิปโอนเงิน บัตรทุกชนิด เอกสาร แคปแชต เอกสารสุขภาพ ตั๋ว/บอร์ดดิ้งพาส),
 faces: จำนวนหน้าคน, others_faces: หน้าที่ไม่ใช่เจ้าของเครื่อง (ถ้าไม่แน่ใจนับเป็นคนอื่น), smile 0..1, sharp 0..1, exposure 0..1,
 kid_present: มีเด็กในรูปไหม, confidence 0..1}
ห้ามอ่าน/คัดลอกตัวเลขบัญชี ชื่อ เลขบัตร หรือข้อความในเอกสาร แค่บอกว่าเป็น sensitive ประเภทไหน
ห้ามเดาอายุ เชื้อชาติ ศาสนา หรือตัวตนของคนในรูป ห้ามให้คะแนนหน้าตา/รูปร่าง
```

**A2 — Slide copy**: "เขียนข้อความรองใต้ตัวเลขแต่ละสไลด์ใน StorySlides ≤ 40 ตัวอักษร โทนสนุก อบอุ่น แบบเพื่อนแซวเบา ๆ ใช้ตัวเลขจาก StorySlides เท่านั้น ห้ามพูดถึงน้ำหนัก รูปร่าง การกินเยอะในเชิงตำหนิ เงิน หรือความสัมพันธ์ที่ไม่ได้บอก"

**A3 — Caption writer**: "จาก CaptionFacts เขียนแคปชันสรุปปีสำหรับลงโซเชียล 3 โทน (ซึ้ง / ขำ / สั้นเท่) ภาษาไทย ≤ 3 บรรทัด + แปลอังกฤษ ใช้ตัวเลขจาก CaptionFacts เท่านั้นห้ามเพิ่มตัวเลขใหม่ ห้ามใส่ชื่อสถานที่ที่ละเอียดกว่าจังหวัด ห้ามใส่ชื่อคนอื่น ปิดท้ายด้วยคำอวยพรปีใหม่ 1 ประโยค"

**A4 — Thank-you line**: "จาก PeopleCard เขียนข้อความขอบคุณ 2 บรรทัดถึง <label_th> อบอุ่น ไม่เลี่ยน ใช้จำนวนรูปและช่วงวันที่จาก PeopleCard เท่านั้น ห้ามอ้างเหตุการณ์ที่ไม่มีในข้อมูล"

**A5 — Persona flavor**: "เขียนคำอธิบาย persona '<title_th>' 2 บรรทัดเชิงชม + คำทำนายขำ ๆ สำหรับปีหน้า 1 บรรทัด (ไม่ใช่ดูดวงจริง) ห้ามล้อรูปร่าง การกิน ฐานะ หรือสถานะความสัมพันธ์"
