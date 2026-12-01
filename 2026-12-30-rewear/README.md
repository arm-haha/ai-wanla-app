# ReWear — เสื้อผ้าเก่าในตู้ ถ่ายปุ๊บ เห็นของใหม่ที่ทำเองได้ (AI วันละแอป · 2026-12-30)

ถ่ายเสื้อผ้าเก่า 1 ตัว → AI (A1) บอกว่าเป็น **เสื้อยืด/ยีนส์/เชิ้ต/เดรส/สเวตเตอร์/ผ้าขนหนู/ผ้าถุง** ผ้าอะไร สีอะไร สภาพแค่ไหน (เก่า มีคราบ ขาด) มีโลโก้หรือมีคนในรูปไหม → โค้ดคำนวณ **ผ้าที่ใช้ได้จริง** แล้วจับคู่กับ **18 โปรเจกต์ดัดแปลง** ที่เข้ากับฝีมือและเครื่องมือที่คุณมี (มีโหมด **ไม่ต้องเย็บ** ใช้แค่กรรไกร) → ⭐ **AI เรนเดอร์ภาพตัวอย่าง 3 ของใหม่** จากผ้าตัวเดิม สีเดิม ลายเดิม (ถุงผ้า เสื้อครอป ปลอกหมอน ยีนส์ขาสั้น กระเป๋ายีนส์ ที่นอนน้องแมว …) → **เส้นตัดขึ้นบนรูปเสื้อของคุณ** (จัดวางชิ้นผ้าอัตโนมัติ บอก % เศษผ้า) → **ขั้นตอนทีละสเต็ปพร้อมจับเวลา** → **ประหยัดไปกี่บาท** เทียบซื้อใหม่ → **เคลียร์ตู้รับปีใหม่**: ถ่ายทั้งกองแล้วแอปแยกให้ว่า เก็บ / ขาย / บริจาค / ดัดแปลง / รีไซเคิล พร้อมเหตุผล → **Eco Impact** "ช่วยประหยัดน้ำราว 16,430 ลิตร" (ค่าประมาณ) → **Upcycle Challenge สัปดาห์ละชิ้น** + เหรียญ → การ์ด Before/After + Reel พร้อมป้าย "ภาพตัวอย่างจาก AI"

**EN:** Snap one old piece of clothing → AI (A1) tags it (T-shirt, jeans, shirt, dress, sweater, towel or sarong; fiber, colour, condition, stains, tears, logo, person in frame) → code works out the **fabric you can actually use** and matches it against **18 upcycle projects** that fit your skill and tools (with a **no-sew** mode, scissors only) → ⭐ **AI renders previews of 3 new things** made from the same fabric, colour and pattern (tote bag, crop top, cushion cover, cut-off shorts, denim tote, pet bed …) → **cut lines drawn on your own photo** (automatic piece layout + waste %) → **step-by-step guide with timers** → **money saved** vs buying new → **New-Year closet clear-out**: snap the pile and get keep / sell / donate / upcycle / recycle with a reason → **Eco Impact** ("about 16,430 L of water saved", estimate) → **weekly Upcycle Challenge** + badges → Before/After cards + a Reel, always labelled "AI preview".

## ในแพ็ก / Pack contents
- `prd.md` — ปัญหา, must-have / nice-to-have (10 ฟีเจอร์), หน้าจอ, demo fixture, design tokens, Reel shot list, build plan, risks / traps, guardrails, metrics
- `prompts.md` — work-order prompts P0–P12 + AI prompts A1–A5
- `schemas.json` — JSON Schema 2020-12 (20 defs)
- `examples.json` — 130 ตัวอย่าง (ข้อมูลสมมติ) validate ผ่านหมด
- `reference/` — `rewear.py` logic deterministic (ตารางเสื้อผ้า 7 แบบ / ผ้า 6 ชนิด / 18 โปรเจกต์, ผ้าที่ใช้ได้, จัดวางชิ้นผ้า+เส้นตัด, คะแนนจับคู่โปรเจกต์, กรองตามฝีมือ/เครื่องมือ/ไม่ต้องเย็บ, ขั้นตอน+เวลา, prompt เรนเดอร์, เก็บ/ขาย/บริจาค/ดัดแปลง/รีไซเคิล, เงินที่ประหยัด, eco impact, challenge รายสัปดาห์, การ์ดแชร์, Reel, quota, guard), `fixtures.py` (มายด์ 24 ปี นนทบุรี — ตู้เสื้อผ้าสมมติ 14 ชิ้น), `tests.py` (33 tests), `build.py`
- `social/` — `make_cover.py`, ปก 1080×1350 / 1080×1080, `fb_post.md`, `caption_fb.txt`

## รัน / Run
```
cd reference && python3 tests.py && python3 build.py   # ต้องมี jsonschema
```

## หมายเหตุ / Notes
- AI ทำแค่ 2 อย่าง: แท็กรูปเสื้อผ้า (A1) และเรนเดอร์ภาพตัวอย่างของที่ดัดแปลงแล้ว (A2) ส่วนการจับคู่โปรเจกต์ ขนาดชิ้นผ้า เส้นตัด เวลา ราคา การตัดสินใจเก็บ/ขาย/บริจาค และตัวเลข eco เป็นโค้ด deterministic ทดสอบได้
- ภาพเรนเดอร์ติดป้าย "ภาพตัวอย่างจาก AI" เสมอ ไม่ส่งหน้าคนไปให้โมเดล (ครอปเฉพาะเสื้อผ้า) ตัวเลข eco เป็นค่าประมาณจากค่าเฉลี่ยอุตสาหกรรม
