# RecapMe — รูปทั้งปีในมือถือ กลายเป็นสรุปปีของฉัน (AI วันละแอป · 2026-12-29)

กด "สแกนรูปปีนี้" → แอปอ่าน **ข้อมูลรูปบนเครื่อง** (วันที่ จังหวัดคร่าว ๆ ขนาดไฟล์) + ให้ AI แท็กรูปย่อ (อาหาร คาเฟ่ เที่ยว หมาแมว เพื่อน ครอบครัว เซลฟี่ ธรรมชาติ ออกกำลังกาย, หน้าคน, ยิ้ม, ความคม) → **ซ่อนของส่วนตัวอัตโนมัติ** (สลิปโอนเงิน บัตร เอกสาร แคปแชต บอร์ดดิ้งพาส และแคปจอ ไม่มีวันโผล่ในสรุป) → โค้ดนับ **สถิติปีของฉัน** (ทั้งหมดกี่รูป เดือนที่ถ่ายเยอะสุด ถ่ายติดกันกี่วันรวด ไปมากี่จังหวัด ถ่ายตอนดึกกี่ %) → ⭐ **สไลด์สรุปปีแบบสตอรี่ 9:16** เด้งทีละหน้า "ปีนี้เก็บโมเมนต์ไว้ 456 รูป" → "เดือนที่ถ่ายเยอะสุดคือ เมษายน" → "ปีนี้คุณคือ… สายกินตัวจริง 🍜" → **12 โมเมนต์ประจำปี** (เดือนละ 1 รูปที่คม สว่าง ยิ้มสวย ไม่ซ้ำ) เป็นโปสเตอร์ 3×4 / 4×3 / สตอรี่ 2×6 → **ล้างรูปขยะ** (รูปถ่ายรัวซ้ำ รูปเบลอ แคปจอเก่า วิดีโอไฟล์ใหญ่ — แค่แนะนำ ต้องกดยืนยันเอง) → **การ์ดขอบคุณคนสำคัญ** ("ปีนี้เรามีรูปด้วยกัน 40 รูป") ไม่โชว์หน้าถ้ายังไม่ยินยอม → **เทียบกับปีก่อน** + **วันนี้เมื่อปีก่อน** แจ้งเตือนตลอดปีหน้า → แคปชันไทย/อังกฤษจากตัวเลขจริง + การ์ดแชร์ + Reel พร้อม Privacy Shield (ตัด GPS เหลือแค่จังหวัด, เบลอหน้าคนอื่น, เด็กในรูป, ไม่อัปโหลด ไม่ลบเอง)

**EN:** Tap "Scan this year" → the app reads **on-device photo metadata** (date, rough province, file size) and lets AI tag small thumbnails (food, cafés, travel, pets, friends, family, selfies, nature, fitness, faces, smiles, sharpness) → **private stuff is hidden automatically** (bank slips, ID cards, documents, chat screenshots, boarding passes and screenshots never appear in the recap) → code counts **your year in numbers** (total photos, busiest month, longest daily streak, provinces visited, late-night share) → ⭐ **a 9:16 Wrapped-style story** that pops slide by slide: "You kept 456 moments this year" → "Your busiest month was April" → "This year you were… The Foodie 🍜" → **Top 12 Moments** (one sharp, bright, smiling, non-duplicate photo per month) as a 3×4 / 4×3 poster or a 2×6 story → **Cleanup** suggestions (burst duplicates, blurry shots, old screenshots, huge videos; suggestions only, you confirm) → **thank-you cards** for your people ("We have 40 photos together this year"), with no faces shown unless they agree → **year vs. last year** + **On This Day** reminders all next year → Thai/English captions written only from real numbers + share cards + Reel, with a Privacy Shield (GPS stripped to province level, other people's faces blurred, kids flagged, nothing uploaded, nothing deleted automatically).

## ในแพ็ก / Pack contents
- `prd.md` — ปัญหา, must-have / nice-to-have (10 ฟีเจอร์), หน้าจอ, demo fixture, design tokens, Reel shot list, build plan, risks / traps, guardrails, metrics
- `prompts.md` — work-order prompts P0–P12 + AI prompts A1–A5
- `schemas.json` — JSON Schema 2020-12 (22 defs)
- `examples.json` — 97 ตัวอย่าง (ข้อมูลสมมติ) validate ผ่านหมด
- `reference/` — `recapme.py` logic deterministic (แยกรูปที่ใช้ได้/ซ่อน, สถิติปี, สตรีค, persona, คะแนนโมเมนต์, Top 12 ไม่ซ้ำ, เลย์เอาต์โปสเตอร์, สไลด์สตอรี่, ล้างรูปซ้ำ/เบลอ/แคปจอ/วิดีโอใหญ่, privacy shield, การ์ดขอบคุณ, เทียบปีก่อน, วันนี้เมื่อปีก่อน, caption facts, การ์ดแชร์, Reel, quota, guard), `fixtures.py` (ฝ้าย 27 ปี เชียงใหม่ — คลังรูปสังเคราะห์ 516 รายการ สร้างจาก seed คงที่ ไม่มีรูปจริง), `tests.py` (30 tests), `build.py`
- `social/` — `make_cover.py`, ปก 1080×1350 / 1080×1080, `fb_post.md`, `caption_fb.txt`

## รัน / Run
```
cd reference && python3 tests.py && python3 build.py   # ต้องมี jsonschema
```

## หมายเหตุ / Notes
- ประมวลผลบนเครื่องเป็นหลัก: AI เห็นแค่รูปย่อ (≤ 384 px) เพื่อแท็กหมวด/หน้าคน/ความคม และเขียนข้อความสนุก ๆ ส่วนตัวเลข สถิติ persona การเลือก 12 รูป การหารูปซ้ำ และขนาดที่ล้างได้ เป็นโค้ด deterministic ทดสอบได้
- ใช้ on-device vision (เช่น Core ML / ML Kit / WebGPU model) ได้โดยไม่ต้องส่งรูปขึ้นเซิร์ฟเวอร์ ถ้าต้องใช้ cloud ให้ขออนุญาตและส่งเฉพาะรูปย่อที่ไม่ใช่ของส่วนตัว
- ไม่มีการลบรูปอัตโนมัติ ทุกอย่างเป็น "คำแนะนำ" และย้ายไปถังขยะของเครื่องเมื่อผู้ใช้กดยืนยัน
- สลิป บัตร เอกสาร แคปแชต ไม่ถูกใส่ในสรุปและไม่ถูกแนะนำให้ลบ (ผู้ใช้อาจต้องใช้)
- ทุกตัวอย่างเป็นบุคคลสมมติ ภาพปกสร้างด้วยโค้ดล้วน ไม่ใช้รูปคนจริงหรือแบรนด์จริง
