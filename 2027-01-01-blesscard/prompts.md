# Work-order prompts — BlessCard

> ให้ AI codegen (Cursor / Claude / v0 / Lovable / FlutterFlow ฯลฯ) ทำทีละ prompt ตามลำดับ ใช้ `schemas.json` เป็นสัญญาข้อมูล และ `reference/blesscard.py` เป็นตรรกะต้นแบบ (port เป็น TypeScript/Dart ได้ แต่ต้องผ่าน `reference/tests.py` ทุกข้อ ผลลัพธ์ต้องตรงกัน) ทุกเวลาใช้โซน Asia/Bangkok

**P0 — Scaffold**: สร้างแอปมือถือ (PWA / Flutter / React Native) ภาษาไทยเป็นหลัก สลับ EN ได้ ใช้ design tokens ใน prd.md (แดงมงคล #B2122F ทอง #FFD36B ชมพู #FF6B9D ครีม #FFF7EC กรมท่า #10163A เขียว #06C755, Kanit + Sarabun) พื้นแดงประกายทอง; port `blesscard.py` + `fixtures.py` + รัน tests ให้ผ่าน 36 ข้อ

**P1 — Onboarding**: ชื่อเล่น, ลงท้าย ค่ะ/ครับ (`USER.ending`), โหมดตัวหนังสือใหญ่, อนุญาตรูป/รายชื่อ (ไม่บังคับ) + อธิบาย 3 บรรทัด "อัปรูป → ใส่ชื่อ → ส่งครบ"

**P2 — Photo & check (A0)**: เลือกรูป 1 รูป หรือกด "ไม่ใช้รูป" → A0 → `PhotoMeta` → `photo_check(meta, consent_others)`; `celebrity_or_royal` → หยุด + เสนอธีมไม่มีรูป; `others_consent` → ช่องติ๊ก "คนในรูปยินดี"; `kid_in_photo` / `logo_in_photo` → การ์ดเตือนสั้น ๆ (ไม่บล็อก). Output `PhotoCheck`.

**P3 — Card art (A2) + Thai overlay** ⭐: แถบสไตล์ 8 แบบ (`STYLES`) แตะแล้วภาพเปลี่ยน → `card_request(style, photo, name, blessing, size, sender)` → โมเดลภาพ (image edit ใช้รูปเป็น reference) ขนาด 1080×1350 / 1080×1080 / 1080×1920 → วาด `overlay` ทุกช่องด้วย canvas (Kanit/Sarabun, สี `STYLES[k][3]`, ขนาดจาก `fit_name`) → ป้าย `label_th` มุมล่าง; เก็บภาพ AI ไว้ใช้ซ้ำทุกชื่อ (1 ภาพ ต่อ สไตล์). Output `CardRequest`.

**P4 — Blessing writer (A1)**: เลือกคนรับ (`RECIPIENTS`) + โทน (`TONES`, ค่าเริ่มต้นตามคนรับ) + หมวด (`THEMES`) + ช่องรายละเอียด "แม่ชอบรำวง เข่าไม่ค่อยดี" → A1 → `AiBlessing` → `build_blessing(ai, rel, tone, USER.ending)` → 3 การ์ดคำอวยพร แก้ได้ แสดงชิป flag (`slang_to_elder` / `chain_letter` / `guarantee_claim` / `too_long`); A1 ล้มเหลว/ออฟไลน์ → `fallback_blessing()`. Output `Blessing`.

**P5 — Batch cards**: วางรายชื่อ (บรรทัดละ 1 ชื่อ, เลือกความสัมพันธ์ต่อชื่อ หรือทั้งกลุ่ม) → `batch_cards(contacts, style, blessings_by_rel, sender)` → ตารางการ์ด (ภาพเดียวกัน + overlay ต่างกัน) แตะเพื่อแก้ทีละใบ → ส่งออก zip `zip_name` / แชร์ทีละใบผ่าน share sheet (LINE, Messenger) → ติ๊กว่าส่งแล้ว. Output `BatchCards`.

**P6 — Animated card**: `animate_plan(style, 6, voice)` → เรนเดอร์ canvas 30 fps ตาม `timeline` (particles ตาม `particle`) → MP4 (MediaRecorder/FFmpeg) + GIF; ปุ่มอัดเสียง ≤ 15 วิ (`own_recording` เท่านั้น ไม่มีปุ่มเลียนเสียง). Output `Animation`.

**P7 — Send tracker**: หน้า "ส่งครบยัง" จาก `tracker(contacts, sent, received, now)` แถบความคืบหน้า + กลุ่มที่ยังไม่ส่ง + ส่วน "ต้องตอบกลับ" + แจ้งเตือน `next_reminder`; เมื่อ `done` → พลุ + ป้าย `badge_th`. Output `Tracker`.

**P8 — Reply kit (A3)**: วาง/แชร์ข้อความที่ได้รับเข้าแอป → `reply_options(text, rel)` 3 ปุ่มคัดลอก → (ทางเลือก) A3 ปรับให้มีรายละเอียดของคนนั้น. Output `ReplyOptions`.

**P9 — Daily & occasions**: วิดเจ็ต/หน้าแรก "สวัสดีวัน…" จาก `daily_card(today)` (ภาพดอกไม้จาก `prompt_en` หรือคลังภาพในแอป + ตัวหนังสือใหญ่) แตะเดียวส่ง; การ์ด "วันสำคัญถัดไป" จาก `next_occasions(today, birthdays)` + แจ้งเตือน `remind_at` → กดแล้วเข้า P3 พร้อมธีมเทศกาล; `group_card(photos, signers, family_name)` สำหรับส่งในนามครอบครัว/ทีม. Output `DailyCard`, `Occasion`, `GroupCard`.

**P10 — Share & Reel**: `share_card(batch, tracker)` 1080×1350 ไม่มีรายชื่อ → `reel_plan()` canvas 1080×1920 7 ช็อต 118 BPM → MediaRecorder/FFmpeg. Output `ShareCard`, `ReelPlan`.

**P11 — Quota / Guard**: `quota(used, plan)` ฟรี 10 ภาพ AI/วัน (การ์ดธีมไม่มีรูปไม่จำกัด); `safety_guard()` ทุก flag; `privacy_check(flags)` ก่อนส่งรูปให้โมเดลและก่อนแชร์

**P12 — QA**: รัน `reference/tests.py` (36 tests) และ validate output ทุกตัวกับ `schemas.json`; ทดสอบ: ชื่อยาว 30 ตัวอักษร, ชื่อมีอีโมจิ, ชื่อซ้ำ, 60 ชื่อ (ต้องตัดที่ 50), คำว่า "แก่/กูเกิล" กับผู้ใหญ่ (ต้องไม่โดนตัด), ข้อความลูกโซ่, "ถูกหวยแน่นอน", รูปคนดัง (ต้องบล็อก), รูปมีเด็ก, ไม่มีรูป, เลียนเสียง (ต้องบล็อก), ออฟไลน์ (fallback), เช็กลิสต์หลัง 08:00, วันที่ 27 ธ.ค. (วันเกิดข้ามปี)

## AI prompts

**A0 — Photo reader (vision, JSON only)**
```
ดูรูปนี้แล้วตอบ JSON ตาม schema PhotoMeta เท่านั้น: {faces: จำนวนใบหน้าคน, kids: จำนวนเด็กที่ดูอายุต่ำกว่า 13, pets: จำนวนสัตว์เลี้ยง,
celebrity: true ถ้าดูเหมือนเป็นคนดัง/นักการเมือง/รูปจากสื่อ, royal_symbol: true ถ้ามีพระบรมฉายาลักษณ์ ตราสัญลักษณ์ หรือสิ่งที่เกี่ยวกับสถาบัน, logo: true ถ้ามีโลโก้แบรนด์ชัดเจน}
ห้ามระบุตัวตนหรือชื่อใคร ห้ามเดาเชื้อชาติ ศาสนา หรืออายุเป็นตัวเลข ถ้าไม่แน่ใจเรื่อง celebrity/royal_symbol ให้ตอบ true
```

**A1 — Blessing writer (JSON only)**
```
คุณคือผู้ช่วยเขียนคำอวยพรปีใหม่ 2570 ของแอป BlessCard ตอบ JSON ตาม schema AiBlessing เท่านั้น:
{options: [3 ตัวเลือก {text_th, text_en, themes (เลือกจาก health|happy|work|money|family|travel|love|study ไม่เกิน 3), emoji}]}
อินพุต: คนรับ={recipient} โทน={tone} หมวด={themes} รายละเอียดที่ผู้ใช้พิมพ์={details} ชื่อคนรับ={name} ผู้ส่งลงท้าย={ending}
กฎ: ใช้เฉพาะรายละเอียดที่ผู้ใช้ให้ ห้ามแต่งเหตุการณ์ ชื่อ หรือตัวเลขเพิ่ม; ผู้ใหญ่/หัวหน้า/ลูกค้า/ครู ใช้ภาษาสุภาพ ลงท้าย {ending} ไม่มีคำแสลง;
เพื่อน/แฟน กันเองได้; โทน short ≤ 60 ตัวอักษร อื่น ๆ ≤ 200 ตัวอักษร; ห้ามข้อความลูกโซ่ "ส่งต่อ…" ห้ามรับประกันโชค หวย รวย หรือหายป่วย (อวยพรได้แต่ไม่รับประกัน);
ห้ามอ้างสิ่งศักดิ์สิทธิ์เฉพาะเจาะจงถ้าผู้ใช้ไม่ได้ขอ; 3 ตัวเลือกต้องต่างกันจริง (ยาว/สั้น/มีมุก)
```

**A2 — Card art (image edit)**: ใช้ `prompt_en` และ `negative_en` จาก `CardRequest` + รูปผู้ใช้เป็น reference: "Keep every person's and pet's exact face, age, skin tone and body shape. No text, no letters, no logos. Leave empty bands top and bottom." ขนาดตาม `size`; ไม่มีรูป → text-to-image จาก `prompt_en` ตรง ๆ; แอปวาง `overlay` ทับเองทุกครั้ง

**A3 — Reply polisher** (optional): "จาก `ReplyOptions.replies[i]` และข้อความที่ได้รับ ปรับคำตอบให้เป็นธรรมชาติ ≤ 2 บรรทัด คงระดับภาษา (`register`) ใช้เฉพาะชื่อ/เรื่องที่มีในข้อความที่ได้รับ ห้ามแต่งเพิ่ม ห้ามข้อความลูกโซ่"

**A4 — Share caption**: "จาก ShareCard เขียนแคปชันสั้น 2 โทน (อบอุ่น / ขำ) ภาษาไทย ≤ 2 บรรทัด + อังกฤษ ชวนเพื่อนทำการ์ดปีใหม่ใส่ชื่อทุกคน ห้ามใส่รายชื่อหรือรูปคนอื่น"
