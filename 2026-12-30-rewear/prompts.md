# Work-order prompts — ReWear

> ให้ AI codegen (Cursor / Claude / v0 / Lovable / FlutterFlow ฯลฯ) ทำทีละ prompt ตามลำดับ ใช้ `schemas.json` เป็นสัญญาข้อมูล และ `reference/rewear.py` เป็นตรรกะต้นแบบ (port เป็น TypeScript/Dart ให้ผลเท่ากับ `tests.py`)

**P0 — Scaffold**: สร้างแอปมือถือ (PWA / Flutter / React Native) ภาษาไทยเป็นหลัก สลับ EN ได้ ใช้ design tokens ใน prd.md (เดนิม #1F2A44 ชมพูเส้นตัด #FF5C8A มัสตาร์ด #FFC93C มิ้นต์ #3DDC97 ครีม #FFF6E9, Kanit + Sarabun) port `rewear.py` → `logic/rewear.ts` พร้อม unit test เทียบ `tests.py` ทั้ง 33 ข้อ (fixture ตู้เสื้อผ้าของมายด์จาก `fixtures.py`) เก็บข้อมูลบนเครื่อง (SQLite/IndexedDB)

**P1 — Onboarding**: ถามฝีมือ (1 มือใหม่ / 2 เย็บมือได้ / 3 ใช้จักรเป็น), เครื่องมือที่มี (กรรไกร เข็ม จักร ชอล์ก เข็มหมุด เตารีด ปืนกาว), โหมดไม่ต้องเย็บ, อายุ (< 13 → `privacy_check(age=…)`). Output `User`.

**P2 — Snap & tag (A1)**: กล้องพร้อมกรอบไกด์ "วางเสื้อราบ" → ถ้าเห็นคนในรูปให้ครอปเฉพาะเสื้อผ้า → A1 → `AiGarmentTag` → คำถาม 3 ข้อ (ยังใส่ได้ไหม / ใส่ล่าสุดกี่เดือน / มีความทรงจำไหม / ราคาขายต่อโดยประมาณ ถ้าสภาพดี) → `tag_to_item()`. Output `ClosetItem`.

**P3 — Project match**: `match_projects(item, skill, tools, no_sew)` → การ์ด 3 ใบเลื่อนได้ (ชื่อ emoji เวลา ประหยัดกี่บาท ป้าย ไม่ต้องเย็บ/เย็บมือ/จักร) + ลิงก์ "ดูทั้งหมด (8)" + บรรทัดเล็ก "กรองออก: ต้องใช้จักร 4 แบบ"; `flags` → แบนเนอร์เตือน. Output `MatchResult`, `ProjectMatch`.

**P4 — AI preview render (A2)** ⭐: ต่อการ์ดแต่ละใบเรียก `render_request(item, project)` → โมเดลภาพ (image edit โดยใช้รูปเสื้อที่ครอปแล้วเป็น reference) → แสดงภาพ 1080×1350 พร้อมป้าย "ภาพตัวอย่างจาก AI" + แอนิเมชันเสื้อ "แปลงร่าง" (morph 0.8 วิ) → นับ `quota()`. Output `RenderRequest`.

**P5 — Cut lines**: `cut_plan(item, project)` → วาดเส้นประชมพูทับรูปเสื้อจริงด้วยพิกัด nx/ny/nw/nh (แผงหน้า/หลังสลับด้วยแท็บ) + ชื่อชิ้น + ขนาด ซม. + "เศษผ้า 8.6%"; `fits=false` → ไม่ให้เลือกโปรเจกต์นั้น. Output `CutPlan`.

**P6 — Make mode**: `step_guide(project, age)` → หน้าทำตามทีละขั้น ตัวอักษรใหญ่ ปุ่มจับเวลาแต่ละขั้น เสียงเตือน รายการเครื่องมือ; flags แสดงเป็นการ์ดเตือนก่อนเริ่ม; `sentimental_item` → ยืนยัน 2 ครั้ง; จบแล้วถ่ายผลงาน → บันทึก `ProjectLog`. Output `StepGuide`.

**P7 — Closet clear-out**: ถ่ายทีละชิ้นต่อเนื่อง (โหมดรัว) → `closet_sort(items)` → กระดาน 5 คอลัมน์ ลากย้ายได้ (ผู้ใช้แก้คำตัดสินได้) → ปุ่มต่อ: ขาย (ส่งต่อไปทำโพสต์ขาย), บริจาค (เช็กลิสต์ ซัก-พับ-ใส่ถุง), รีไซเคิล. Output `ClosetSort`.

**P8 — Savings & Eco**: `savings(done)` + `eco_impact(items, sort)` → แดชบอร์ด "ประหยัด 856 บาท · น้ำราว 16,430 ลิตร (≈ อาบน้ำ 252 ครั้ง)" + ปุ่ม "ตัวเลขนี้มาจากไหน" อธิบายสูตร. Output `Savings`, `EcoImpact`.

**P9 — Challenge**: `challenge(log, today)` → การ์ดสตรีครายสัปดาห์ + เหรียญ + แจ้งเตือนวันเสาร์ 10:00 ถ้า `this_week_done=false`. Output `Challenge`.

**P10 — Share & Reel**: `share_card(kind)` before_after (รูปเสื้อเดิม | ผลงานจริงหรือภาพตัวอย่าง + ป้าย) / closet_clear / eco → `reel_plan()` canvas 1080×1920 7 ช็อต 118 BPM → MediaRecorder/FFmpeg. Output `ShareCard`, `ReelPlan`.

**P11 — Quota / Guard**: `quota()` ฟรีเรนเดอร์ 3 ครั้ง/วัน (จับคู่โปรเจกต์ไม่จำกัด); `safety_guard()` ทุก flag; `privacy_check(flags, age)` ก่อนแชร์และก่อนส่งรูปเรนเดอร์.

**P12 — QA**: รัน `reference/tests.py` (33 tests) และ validate output ทุกตัวกับ `schemas.json`; ทดสอบ: เสื้อขาดเกือบหมด (no_match), ไม่มีจักร, โหมดไม่ต้องเย็บ, เด็ก 11 ปี, รูปมีคน (ต้องครอปก่อนเรนเดอร์), เสื้อมีโลโก้แล้วกดขาย, ของมีความทรงจำ, ปิดเน็ต (จับคู่/เส้นตัดยังทำงาน เรนเดอร์ขึ้นคิว).

## AI prompts

**A1 — Garment tagger (vision, JSON only)**
```
คุณคือตัวแท็กเสื้อผ้าของแอป ReWear ดูรูป 1 รูปแล้วตอบ JSON ตาม schema AiGarmentTag เท่านั้น:
{garment: tshirt|jeans|shirt|dress|sweater|towel|sarong, fiber: cotton|denim|polyester|wool|blend|silk (เดาจากลักษณะผ้า),
 color_en, pattern (เช่น plain, floral, tartan, band print), condition: good|worn|stained|torn,
 stain: bool, tear_pct 0..1 (สัดส่วนผ้าที่ขาด/ใช้ไม่ได้), logo: มีโลโก้แบรนด์/ลายลิขสิทธิ์ไหม, kids_size: bool,
 person_in_photo: มีคนหรือหน้าคนในรูปไหม, confidence 0..1}
ถ้ามีเสื้อผ้าหลายชิ้นให้เลือกชิ้นที่ใหญ่ที่สุดตรงกลาง ห้ามบอกชื่อแบรนด์ ห้ามบรรยายรูปร่างหรือหน้าตาของคนในรูป
```

**A2 — Preview render (image edit)**: ใช้ `prompt_en` และ `negative_en` จาก `RenderRequest` + รูปเสื้อที่ครอปแล้วเป็น reference: "Transform this exact garment into <project>. Keep the same fabric colour, texture and print. Handmade look, visible seams, natural daylight, wooden table, no people, no text, no brand logos." ขนาด 1080×1350 แล้ววางป้าย "ภาพตัวอย่างจาก AI" ด้วยโค้ด (ไม่ให้โมเดลเขียนตัวหนังสือเอง)

**A3 — Step coach**: "อธิบายขั้นตอนที่ <index> ของ <name_th> ให้มือใหม่เข้าใจใน 2 บรรทัด ใช้ขนาด ซม. จาก CutPlan เท่านั้น ห้ามเพิ่มขั้นตอน ห้ามแนะนำเครื่องมือที่ไม่อยู่ใน tools ถ้ามี flag heat_tool/pet_safety/kid_with_tools ให้ใส่คำเตือนสั้น ๆ 1 บรรทัด"

**A4 — Pass-on caption**: "จาก ClosetItem ที่ decision = sell หรือ donate เขียนข้อความโพสต์ขาย/ส่งต่อสั้น ๆ ภาษาไทย 3 บรรทัด (ชนิด สี สภาพตามจริง ไซซ์ถ้ามี) ห้ามบอกว่าใหม่ถ้าสภาพไม่ใช่ good ห้ามใส่ชื่อแบรนด์ถ้าไม่ได้ระบุ ราคาใช้ resale_thb เท่านั้น"

**A5 — Share caption**: "จาก ShareCard + Savings + EcoImpact เขียนแคปชัน Before/After 2 โทน (สนุก / รักษ์โลก) ภาษาไทย ≤ 3 บรรทัด + อังกฤษ ใช้ตัวเลขจากข้อมูลเท่านั้น ตัวเลขน้ำ/CO₂ ต้องมีคำว่า 'ราว' หรือ 'ประมาณ' ห้ามตำหนิคนที่ซื้อเสื้อผ้าใหม่"
