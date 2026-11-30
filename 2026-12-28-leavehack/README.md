# LeaveHack — ลาน้อย หยุดยาว วางแผนวันลาทั้งปี 2570 (AI วันละแอป · 2026-12-28)

เลือกปฏิทินวันหยุด (**ประกาศ ธปท. 37/2569** ที่เป็นทางการแล้ว · ร่างวันหยุดราชการรอ ครม. · หรือ **ถ่ายประกาศวันหยุดบริษัท** ให้ AI อ่าน แล้วโค้ดตรวจวันที่ทีละบรรทัด) + ใส่ **วันลาพักร้อนที่มี** (เช่น 10 วัน) + รูปแบบงาน (จ.–ศ. / จ.–ส. / อ.–ส.) → ⭐ **ปฏิทินทั้งปีสว่างวาบเป็นช่วงหยุดยาว** "ลา 10 วัน หยุดยาวรวม 40 วัน (8 ช่วง)" → **Bridge Finder** จัดอันดับช่วงที่คุ้มสุด ("ลา 1 วัน หยุด 6 วัน 10–15 เม.ย.") → **Mega Break** หาช่วงยาวที่สุดช่วงเดียว ("ลา 6 วัน หยุด 16 วัน 3–18 เม.ย.") → ล็อกวันที่ต้องลาแน่ ๆ (งานแต่ง สอบ) + เดือนห้ามลา (ปิดงบ) แล้วคำนวณใหม่ → **วอลเปเปอร์ปฏิทินปี 2570** ไม่ทับนาฬิกา (iPhone/Android/คอม) → **ข้อความขอลาสุภาพ** 3 โทน (เรียนหัวหน้า / เป็นกันเอง / สั้น) + เช็กว่ายื่นล่วงหน้าทันกติกาบริษัทไหม + **ไฟล์ .ics ใส่ปฏิทินมือถือ** → **กระเป๋าวันลา** (สิทธิ์ ใช้ไป วางแผน วันลายกมาใกล้หมดอายุ) → **เช็กวันลาชนกันในทีม** (เห็นแค่ชื่อเล่น + วันที่ ไม่เห็นเหตุผล) → นับถอยหลังวันหยุดยาวถัดไป + วันเงินเดือนออก (เลื่อนตามวันหยุด) → การ์ดแชร์ "ปี 2570 ลา 10 วัน หยุดยาว 40 วัน" + Reel พร้อม Guard (ลาป่วยวางแผนล่วงหน้าไม่ได้ ไม่แต่งเหตุผลป่วย, ปฏิทินร่างต้องรอประกาศ, สิทธิ์ต่ำกว่ากฎหมาย, ทีมคนไม่พอ)

**EN:** Pick a holiday calendar (the official **Bank of Thailand notice 37/2569**, the government DRAFT that still waits for the Cabinet, or **snap your company's holiday notice** and let AI read it while code checks every date) + enter your **annual leave** (e.g. 10 days) + work pattern (Mon–Fri / Mon–Sat / Tue–Sat) → ⭐ **the whole-year calendar lights up with long breaks**: "10 leave days → 40 days in long breaks (8 breaks)" → a **Bridge Finder** ranks the best-value breaks ("1 leave day → 6 days off, 10–15 Apr") → **Mega Break** finds the single longest break ("6 leave days → 16 days off, 3–18 Apr") → lock dates you must take (wedding, exam) and blackout months (closing) and re-plan → a **2570 calendar wallpaper** kept clear of the clock (iPhone/Android/desktop) → a **polite leave request** in 3 tones + a notice-period check + an **.ics file** for your phone calendar → a **leave wallet** (entitled, used, planned, carried-over days about to expire) → a **team clash check** (nicknames + dates only, never reasons) → countdown to the next long break + paydays moved for holidays → a share card "2570: 10 leave days, 40 days of long breaks" + Reel, with a Guard (sick leave can't be planned and the app never writes fake sick excuses, draft calendars must be confirmed, entitlements below the legal minimum, team under-staffed).

## ในแพ็ก / Pack contents
- `prd.md` — ปัญหา, must-have / nice-to-have (10 ฟีเจอร์), หน้าจอ, demo fixture, design tokens, Reel shot list, build plan, risks / traps, guardrails, metrics
- `prompts.md` — work-order prompts P0–P12 + AI prompts A1–A5
- `schemas.json` — JSON Schema 2020-12 (24 defs)
- `examples.json` — 115 ตัวอย่าง (ข้อมูลสมมติ) validate ผ่านหมด
- `reference/` — `leavehack.py` logic deterministic (ปฏิทิน ธปท./ร่างราชการ/บริษัท, ตรวจผลสแกนประกาศ, วันหยุดตามรูปแบบงาน, Bridge Finder, Mega Break, แผนทั้งปีแบบ DP ภายใต้งบวันลา + เดือนห้ามลา + วันที่ล็อก, heatmap 12 เดือน, วอลเปเปอร์, กระเป๋าวันลา, เช็กแจ้งล่วงหน้า, ข้อความขอลา, .ics, ทีมชนกัน, นับถอยหลัง, วันเงินเดือนออก, การ์ดแชร์, Reel, quota, guard), `fixtures.py` (พี่มายด์ 29 ปี พนักงานออฟฟิศ กรุงเทพฯ ทำงาน จ.–ศ. พักร้อน 10 วัน + ยกมา 2 วันหมดอายุ 31 มี.ค. 2570), `tests.py` (34 tests), `build.py`
- `social/` — `make_cover.py`, ปก 1080×1350 / 1080×1080, `fb_post.md`, `caption_fb.txt`

## รัน / Run
```
cd reference && python3 tests.py && python3 build.py   # ต้องมี jsonschema
```

## หมายเหตุ / Notes
- ข้อมูลวันหยุดตั้งต้นคือ **วันหยุดสถาบันการเงิน 2570 ตามประกาศ ธปท. ที่ 37/2569** (ลงราชกิจจานุเบกษา 25 ส.ค. 2569) ซึ่งเป็นรายการปี 2570 ชุดเดียวที่ประกาศทางการ ณ วันที่ทำแพ็ก — วันหยุดราชการ 2570 ยังรอมติ ครม. (โหมด `gov_draft` เป็นร่างตามหลักเกณฑ์ ขึ้นป้ายเตือนเสมอ) บริษัทเอกชนกำหนดวันหยุดเอง (กฎหมายกำหนดขั้นต่ำ 13 วันรวมวันแรงงาน) จึงควรใช้โหมดสแกนประกาศบริษัท
- AI ทำแค่ "อ่านรูปประกาศวันหยุดเป็นร่าง + เกลาถ้อยคำข้อความขอลา/แคปชัน" ส่วนวันที่ ช่วงหยุดยาว จำนวนวันลา แผนทั้งปี ยอดคงเหลือ และไฟล์ปฏิทินเป็นโค้ด deterministic ทดสอบได้
- ไม่ใช่คำปรึกษากฎหมายแรงงาน สิทธิ์ลาจริงดูจากสัญญา/ระเบียบบริษัท ลาป่วยใช้เมื่อป่วยจริงเท่านั้น
- ข้อมูลวันลาเก็บบนเครื่อง การ์ดแชร์ไม่โชว์ชื่อบริษัท/เหตุผลการลา ทุกตัวอย่างเป็นบุคคลสมมติ ภาพปกสร้างด้วยโค้ดล้วน
