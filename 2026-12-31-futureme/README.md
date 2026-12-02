# FutureMe — ฝากข้อความถึงตัวเองปีหน้า ล็อกไว้ เปิดอีกทีคืนข้ามปี (AI วันละแอป · 2026-12-31)

คืนข้ามปี กดไมค์แล้ว **พูดบ่น ๆ ถึงตัวเองสัก 30–60 วินาที** → AI (A1) เรียบเรียงเป็น **จดหมายถึงตัวเองปีหน้า** ด้วยภาษาของคุณเอง (เรื่องที่ภูมิใจ เรื่องที่กังวล สิ่งที่อยากทำ คำถามถึงตัวเอง) โดยไม่แต่งเรื่องเพิ่ม → โค้ด **ซ่อนเบอร์โทร/เลขบัตร/เลขบัญชี/รหัสผ่าน** ให้อัตโนมัติ → ⭐ **AI วาดโปสการ์ด "Hello from 2027"** เป็นภาพตัวคุณ (หน้าเดิม อายุเดิม หุ่นเดิม) กำลังทำสิ่งที่หวังไว้ เช่น เที่ยวภูเขา วาดสีน้ำ กอดแมว — ภาพจินตนาการ ไม่ใช่คำทำนาย → **ทายปีหน้า 12 ข้อ** (กะเพราจะกี่บาท จะยังใช้มือถือเครื่องนี้ไหม อ่านหนังสือกี่เล่ม …) → **นับถอยหลังเที่ยงคืน** แล้ว **ปิดผนึกตอน 00:00** 🎆 → ล็อกจริงจนถึง **31 ธ.ค. 2570 20:00 น.** (เปิดก่อนต้องรอ 24 ชม.) → ระหว่างปีมี **คำใบ้ 3 ครั้ง** (แค่หมวด ไม่เปิดเนื้อหา) → **แคปซูลครอบครัว/แก๊งเพื่อน** สูงสุด 12 คน → **ราคาปีนี้ในความทรงจำ** (กะเพรา ชานม ตั๋วหนัง ที่คุณจดเอง) → **พิธีเปิดแคปซูล**: อ่านจดหมาย + คะแนนทายถูก "75% เดาใกล้มาก 👏" + ราคาเมื่อก่อน vs ตอนนี้ + เขียนตอบต่อปีหน้า (สตรีคหลายปี) → การ์ดแชร์ที่โชว์ **แค่ซองกับเวลานับถอยหลัง** ไม่เคยโชว์เนื้อหา

**EN:** On New Year's Eve, tap the mic and **ramble to yourself for 30–60 s** → AI (A1) tidies it into a **letter to next-year you** in your own words (proud moments, worries, hopes, questions) without inventing anything → code **redacts phone, ID-card, bank and password strings** → ⭐ **AI paints a "Hello from 2027" postcard** of you (same face, same age, same body) doing what you hoped — a mountain trip, watercolour painting, cuddling a cat — an imagination, not a prediction → **12 fun predictions** (price of basil rice, still on this phone?, books read …) → **midnight countdown** and the capsule **seals at 00:00** 🎆 → truly locked until **31 Dec 2027 20:00** (early open = 24 h cooldown) → **3 peek hints** during the year (category only, never content) → **family / friends group capsule** up to 12 people → **this year's prices, from memory** (your own numbers) → **reveal ceremony**: read the letter + prediction score ("75% — so close") + then-vs-now prices + write back to next year (multi-year streak) → share cards that show **only the envelope and countdown**, never the content.

## ในแพ็ก / Pack contents
- `prd.md` — ปัญหา, must-have / nice-to-have (10 ฟีเจอร์), หน้าจอ, demo fixture, design tokens, Reel shot list, build plan, risks / traps, guardrails, metrics
- `prompts.md` — work-order prompts P0–P12 + AI prompts A1–A5
- `schemas.json` — JSON Schema 2020-12 (21 defs)
- `examples.json` — 113 ตัวอย่าง (ข้อมูลสมมติ) validate ผ่านหมด
- `reference/` — `futureme.py` logic deterministic (11 หมวดความหวัง / 12 คำถามทายปีหน้า / 6 ราคาความทรงจำ, ซ่อนข้อมูลส่วนตัว, ตรวจคำเสี่ยง (หุ่น/สุขภาพ/เงิน) และสัญญาณใจหนัก, วันเปิด (คืนข้ามปี/วันเกิด/กำหนดเอง), ปิดผนึก+ล็อก, คำใบ้ 3 ครั้ง, นับถอยหลังเที่ยงคืน, เปิดก่อน+รอ 24 ชม., คะแนนทาย, เทียบราคา, prompt โปสการ์ด, แคปซูลกลุ่ม, สตรีคหลายปี, พิธีเปิด, การ์ดแชร์, Reel, quota, guard), `fixtures.py` (แพรว 27 ปี เชียงใหม่ — ข้อมูลสมมติ), `tests.py` (33 tests), `build.py`
- `social/` — `make_cover.py`, ปก 1080×1350 / 1080×1080, `fb_post.md`, `caption_fb.txt`

## รัน / Run
```
cd reference && python3 tests.py && python3 build.py   # ต้องมี jsonschema
```

## หมายเหตุ / Notes
- AI ทำแค่ 2 อย่าง: เรียบเรียงจดหมายจากเสียง/ข้อความ (A1) และวาดโปสการ์ด (A2) ส่วนการซ่อนข้อมูล ล็อกเวลา นับถอยหลัง คำใบ้ คะแนนทาย เทียบราคา กลุ่ม และสตรีค เป็นโค้ด deterministic ทดสอบได้
- ไม่ใช่แอปดูดวง: โปสการ์ดติดป้าย "ภาพจินตนาการจาก AI · ไม่ใช่คำทำนาย" เสมอ ไม่วาดภาพหุ่น/ผิว/เงิน/หวยแบบ "ก่อน-หลัง" ราคาที่จดเป็นตัวเลขของผู้ใช้เองเพื่อความทรงจำ ไม่ใช่ข้อมูลเศรษฐกิจ
- เนื้อหาแคปซูลเข้ารหัส เปิดด้วยกุญแจที่เซิร์ฟเวอร์ปล่อยตามเวลา + สำรองเป็น PDF เข้ารหัสได้ ถ้าจดหมายมีสัญญาณใจหนัก แอปยังบันทึกได้ตามปกติและโชว์ช่องทางคุยกับคนที่ไว้ใจ / สายด่วนสุขภาพจิต 1323
