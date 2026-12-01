"""ReWear — deterministic reference logic (เสื้อผ้าเก่าในตู้ ถ่ายปุ๊บ เห็นของใหม่ที่ทำเองได้).

AI only does two things: (A1) tag a garment photo (type, fiber guess, colour, condition, stains, tears, logo, person in
frame) and (A2) render an image PREVIEW of the finished upcycle. Everything else — which projects fit the fabric you
actually have, the cut layout drawn on your photo, steps, costs, savings vs buying new, keep/sell/donate/upcycle/recycle
decisions, eco estimates, challenge streaks, quotas and safety flags — is plain code: same input → same output.
"""
import datetime as _dt

# key: (name_th, name_en, emoji, panel_w_cm, panel_h_cm, panels, weight_kg)
GARMENTS = {"tshirt": ("เสื้อยืด", "T-shirt", "👕", 50, 70, 2, 0.18),
            "jeans": ("กางเกงยีนส์", "Jeans", "👖", 30, 100, 4, 0.60),
            "shirt": ("เสื้อเชิ้ต", "Shirt", "👔", 55, 75, 2, 0.25),
            "dress": ("เดรส", "Dress", "👗", 50, 100, 2, 0.35),
            "sweater": ("สเวตเตอร์/ไหมพรม", "Sweater", "🧶", 55, 65, 2, 0.50),
            "towel": ("ผ้าขนหนู", "Towel", "🧺", 70, 140, 1, 0.40),
            "sarong": ("ผ้าถุง/ผ้าซิ่น", "Sarong", "🧣", 100, 180, 1, 0.30)}
# fiber: (name_th, water_l_per_kg, co2_kg_per_kg) — rough industry averages, shown as "ค่าประมาณ"
FIBERS = {"cotton": ("ฝ้าย", 10000, 8.0), "denim": ("ยีนส์ (ฝ้าย)", 10000, 8.0), "polyester": ("โพลีเอสเตอร์", 70, 9.5),
          "wool": ("ขนสัตว์", 6000, 20.0), "blend": ("ผ้าผสม", 5000, 9.0), "silk": ("ไหม", 5000, 25.0)}
CONDITIONS = ("good", "worn", "stained", "torn")
SEW = ("none", "hand", "machine")           # none = no-sew (scissors / knots only)
TOOLS = ("scissors", "needle", "machine", "chalk", "pins", "iron", "glue_gun")
SEW_TOOL = {"none": "scissors", "hand": "needle", "machine": "machine"}
# key: (th, en, emoji, garments, sew, skill 1-3, minutes, extra_cost_thb, buy_new_thb, pieces[(name_th, w, h, qty)], tools, steps_th)
PROJECTS = {
    "tote_bag": ("ถุงผ้าเสื้อยืด ไม่ต้องเย็บ", "No-sew T-shirt tote", "🛍️", ("tshirt",), "none", 1, 15, 0, 199,
                 [("หน้า-หลังถุง", 48, 60, 2)], ("scissors",),
                 ["ตัดแขนและคอเสื้อออกตามเส้นชอล์ก", "พลิกกลับด้าน ตัดชายเสื้อเป็นริ้วยาว 8 ซม.", "มัดริ้วหน้า-หลังเป็นคู่ ๆ ให้แน่น", "พลิกกลับ ได้ถุงผ้าพร้อมใช้"]),
    "crop_top": ("เสื้อครอปทรงใหม่", "Crop top", "✂️", ("tshirt",), "none", 1, 10, 0, 199,
                 [("หน้า-หลัง", 50, 45, 2)], ("scissors", "chalk"),
                 ["ใส่เสื้อแล้วทำเครื่องหมายความยาวที่ชอบ", "ถอดออก วางเรียบ ตัดตามเส้นโค้ง", "ดึงขอบผ้าเบา ๆ ให้ม้วนเป็นขอบสวย"]),
    "scrunchie": ("ยางรัดผมผ้า", "Scrunchie", "🎀", ("tshirt", "shirt", "dress", "sarong"), "hand", 1, 20, 10, 59,
                  [("แถบผ้า", 50, 10, 1)], ("scissors", "needle"),
                  ["ตัดแถบผ้า 50×10 ซม.", "พับครึ่งเย็บด้านยาว แล้วกลับด้าน", "ร้อยยางยืด มัดปม แล้วเย็บปิดปลาย"]),
    "pillow_cover": ("ปลอกหมอนอิง", "Cushion cover", "🛋️", ("tshirt", "shirt", "sweater", "sarong", "dress"), "hand", 1, 40, 20, 250,
                     [("หน้า-หลัง", 45, 45, 2)], ("scissors", "needle", "pins"),
                     ["ตัดผ้า 45×45 ซม. 2 ชิ้น (ใช้กระดุมเสื้อเชิ้ตเป็นช่องเปิดได้)", "กลัดเข็มหมุดรอบด้าน ด้านถูกเข้าหากัน", "เย็บรอบ เว้นช่องหรือใช้แนวกระดุม", "กลับด้าน ใส่ไส้หมอน"]),
    "denim_shorts": ("ยีนส์ขาสั้น", "Cut-off shorts", "🩳", ("jeans",), "none", 1, 15, 0, 450,
                     [("ขากางเกง", 30, 45, 4)], ("scissors", "chalk"),
                     ["ใส่แล้ววัดความยาว + เผื่อ 3 ซม.", "ตัดขาแรก แล้วพับเทียบตัดขาที่สองให้เท่ากัน", "ซักหนึ่งรอบให้ขอบลุ่ยสวย"]),
    "jeans_tote": ("กระเป๋ายีนส์", "Denim tote", "👜", ("jeans",), "machine", 2, 60, 40, 390,
                   [("ตัวกระเป๋า", 30, 40, 4), ("สายสะพาย", 8, 60, 2)], ("scissors", "machine", "pins"),
                   ["ตัดขากางเกงเป็นแผง 30×40 ซม. 4 แผง", "เย็บต่อแผงเป็นหน้า-หลัง แล้วเย็บก้น", "เย็บสายจากตะเข็บข้างขา", "เย็บสายติดปากกระเป๋า + กระเป๋าหลังยีนส์เป็นช่องใส่ของ"]),
    "apron": ("ผ้ากันเปื้อน", "Apron", "🍳", ("jeans", "shirt"), "machine", 2, 50, 30, 290,
              [("ตัวผ้า", 30, 60, 2), ("สายผูก", 6, 80, 1)], ("scissors", "machine"),
              ["ตัดแผงหน้า 2 ชิ้น เย็บต่อกลาง", "พับขอบเย็บรอบ", "เย็บสายผูกเอวและคล้องคอ"]),
    "pet_toy": ("เชือกถักของเล่นน้องหมาแมว", "Braided pet toy", "🐾", ("tshirt", "towel", "sweater"), "none", 1, 15, 0, 89,
                [("เส้นผ้า", 5, 40, 6)], ("scissors",),
                ["ตัดเส้นผ้ากว้าง 5 ซม. 6 เส้น", "มัดปมหัว ถักเปีย 3 เกลียว", "มัดปมท้ายให้แน่น ตรวจไม่มีเศษหลุด"]),
    "rag_set": ("ผ้าเช็ดอเนกประสงค์", "Cleaning rags", "🧽", ("towel", "tshirt", "shirt"), "none", 1, 5, 0, 60,
                [("ผ้าเช็ด", 25, 25, 4)], ("scissors",),
                ["ตัดเป็นสี่เหลี่ยม 25×25 ซม.", "แยกเก็บใส่กล่องข้างอ่างล้างจาน"]),
    "headband": ("ที่คาดผมผ้า", "Twist headband", "🌸", ("tshirt", "sarong", "dress", "shirt"), "hand", 1, 20, 0, 79,
                 [("แถบผ้า", 12, 45, 2)], ("scissors", "needle"),
                 ["ตัดแถบ 12×45 ซม. 2 เส้น", "ไขว้กันตรงกลางเป็นปมบิด", "เย็บปลายเข้าหากันเป็นวง"]),
    "plant_hanger": ("ที่แขวนกระถางต้นไม้", "Plant hanger", "🪴", ("tshirt",), "none", 1, 20, 0, 159,
                     [("เส้นผ้า", 4, 60, 8)], ("scissors",),
                     ["ตัดเส้นผ้า 4 ซม. 8 เส้น ดึงให้ม้วน", "มัดรวมปลายบน แบ่ง 4 คู่", "ผูกปมตาข่าย 2 ชั้น", "รวบปลายล่าง ใส่กระถาง"]),
    "coaster_set": ("ที่รองแก้ว 4 ชิ้น", "Coaster set", "☕", ("jeans", "sweater"), "hand", 1, 30, 0, 120,
                    [("แผ่นรอง", 12, 12, 8)], ("scissors", "needle"),
                    ["ตัด 12×12 ซม. 8 ชิ้น (ซ้อน 2 ชั้น)", "เย็บรอบขอบด้วยด้นถอยหลัง", "ตัดขอบให้ลุ่ยนิด ๆ"]),
    "kid_dress": ("เดรสเด็กจากเชิ้ตพ่อ", "Kid's dress from a shirt", "👧", ("shirt",), "machine", 3, 120, 30, 390,
                  [("ตัวเดรส", 40, 55, 2), ("แขน", 20, 20, 2)], ("scissors", "machine", "pins", "iron"),
                  ["วางแพทเทิร์นเดรสเด็กบนตัวเสื้อ ให้แนวกระดุมอยู่ด้านหลัง", "ตัดตัวเดรสและแขน", "เย็บไหล่ ข้าง แขน", "พับชายเย็บ รีดให้เรียบ"]),
    "bucket_hat": ("หมวกบักเก็ต", "Bucket hat", "🧢", ("jeans", "shirt", "sarong"), "machine", 3, 90, 0, 350,
                   [("ยอดหมวก", 20, 20, 2), ("ข้างหมวก", 10, 30, 4), ("ปีกหมวก", 15, 30, 4)], ("scissors", "machine", "pins", "iron"),
                   ["ตัดชิ้นส่วนตามแพทเทิร์น (ชั้นนอก + ซับใน)", "เย็บข้างเป็นวง แล้วเย็บติดยอด", "เย็บปีกเป็นวง ติดกับตัวหมวก", "เย็บทับรอบปีกหลายแถวให้อยู่ทรง"]),
    "cup_sleeve": ("ปลอกแก้วกาแฟ", "Cup sleeve", "🥤", ("sweater", "jeans"), "none", 1, 10, 0, 69,
                   [("ปลอก", 8, 28, 1)], ("scissors",),
                   ["ตัดแถบ 8×28 ซม. (ใช้ขอบจั๊มแขนเสื้อได้เลย)", "สวมแก้ววัดความพอดี ตัดส่วนเกิน"]),
    "phone_pouch": ("ซองใส่มือถือ", "Phone pouch", "📱", ("jeans", "sarong", "dress"), "hand", 2, 40, 15, 150,
                    [("ตัวซอง", 12, 20, 2)], ("scissors", "needle"),
                    ["ตัด 12×20 ซม. 2 ชิ้น", "เย็บ 3 ด้าน ด้านถูกเข้าหากัน", "กลับด้าน พับขอบปาก ติดกระดุมแป๊ก"]),
    "bandana": ("ผ้าพันคอ/ผ้าโพกหัว", "Bandana", "🧣", ("sarong", "dress", "shirt"), "none", 1, 10, 0, 129,
                [("ผืนผ้า", 50, 50, 1)], ("scissors",),
                ["ตัดสี่เหลี่ยม 50×50 ซม.", "ดึงเส้นด้ายขอบออกเป็นชายครุยสั้น ๆ"]),
    "pet_bed": ("ที่นอนน้องหมาแมว", "Pet bed", "🐱", ("sweater", "towel"), "hand", 2, 60, 0, 590,
                [("ตัวที่นอน", 50, 60, 2)], ("scissors", "needle"),
                ["เย็บปิดคอและแขนเสื้อ", "ยัดเศษผ้าเก่า/ไส้หมอนเข้าไปในแขนให้เป็นขอบ", "ม้วนแขนมาเย็บติดกันเป็นวง", "วางหมอนกลางเป็นเบาะนอน"]),
}
DECISIONS = {"keep": ("เก็บไว้ใช้", "Keep"), "sell": ("ขายต่อ", "Sell"), "donate": ("บริจาค/ส่งต่อ", "Donate"),
             "upcycle": ("ดัดแปลงใหม่", "Upcycle"), "recycle": ("รีไซเคิล/ผ้าเช็ด", "Recycle")}
SELL_MIN_THB = 150          # good condition + resale ≥ 150 → sell, else donate
UNWORN_MONTHS = 12          # not worn for 12+ months → not "keep"
RECYCLE_BELOW = 0.2         # usable fabric < 20% → recycle
DISPLACE = 0.5              # assume each reused item replaces half a new purchase (conservative)
W = {"save": 0.40, "time": 0.25, "use": 0.20, "skill": 0.15}   # project score weights (sum 1)
BADGES = [(1, "first_cut", "ชิ้นแรกสำเร็จ ✂️"), (3, "trio", "ครบ 3 ชิ้น 🎉"), (5, "maker", "สายดัดแปลง 🧵"),
          (10, "zero_waste", "ตู้เสื้อผ้า Zero-Waste 🌏")]
REEL_SHOTS = [("hook", "ตู้เสื้อผ้าแน่น เสื้อเก่าเต็มไปหมด", 0.12), ("build", "สร้างแอปด้วย AI จากแพ็กนี้", 0.12),
              ("scan", "ถ่ายเสื้อยืดเก่า 1 ตัว", 0.12), ("reveal", "AI โชว์ 3 ของใหม่ที่ทำได้", 0.20),
              ("cut", "เส้นตัดขึ้นบนรูปจริง + ตัดตาม", 0.18), ("result", "ถุงผ้าเสร็จใน 15 นาที ประหยัด 199 บาท", 0.14),
              ("cta", "คอมเมนต์ REWEAR รับแพ็กฟรี", 0.12)]
GUARD = {None: ("ok", "ภาพผลลัพธ์เป็นภาพตัวอย่างจาก AI ของจริงอาจต่างไปตามผ้าและฝีมือ"),
         "render_preview": ("ok", "นี่คือภาพตัวอย่างจาก AI — สี ลาย และทรงจริงอาจต่างเล็กน้อย"),
         "sentimental_item": ("warn", "ชิ้นนี้คุณบอกว่ามีความทรงจำ — ยืนยันอีกครั้งก่อนตัด (ตัดแล้วย้อนไม่ได้)"),
         "kid_with_tools": ("warn", "อายุต่ำกว่า 13 ปี: ให้ผู้ใหญ่ใช้กรรไกร/จักร/เตารีดแทน แล้วให้น้องช่วยเลือกแบบ"),
         "heat_tool": ("warn", "ใช้เตารีดหรือปืนกาว ระวังความร้อน วางบนพื้นทนไฟ และเก็บให้พ้นมือเด็ก"),
         "brand_logo_resale": ("warn", "มีโลโก้แบรนด์/ลิขสิทธิ์ ใช้เองได้ แต่ถ้าจะขายของดัดแปลง ให้ตัดโลโก้ออกก่อน"),
         "stain_unknown": ("warn", "คราบที่ไม่รู้ที่มา (เชื้อรา น้ำมันเครื่อง สารเคมี) ซักให้สะอาดก่อน ถ้าไม่ออกให้ใช้เป็นผ้าเช็ดหรือรีไซเคิล"),
         "pet_safety": ("warn", "ของเล่นสัตว์เลี้ยง: ผูกปมแน่น ไม่มีกระดุม/ด้ายหลุด และเปลี่ยนเมื่อขาด กันน้องกลืน"),
         "face_in_photo": ("warn", "มีหน้าคนในรูป — เบลอให้ก่อนแชร์ และไม่ส่งหน้าไปให้ AI เรนเดอร์"),
         "no_match": ("ok", "ผ้าเหลือน้อยเกินสำหรับโปรเจกต์ — แนะนำส่งรีไซเคิลหรือใช้เป็นผ้าเช็ด"),
         "under_age": ("stop", "อายุต่ำกว่า 8 ปีใช้แอปเองไม่ได้ ให้ผู้ปกครองใช้งานแทน")}
HEAT_TOOLS = ("iron", "glue_gun")


def panel_dims(item):
    """Usable flat panel size: damage shrinks usable height (usable fraction)."""
    g = GARMENTS[item["garment"]]
    return g[3], round(g[4] * item["usable"]), g[5]


def cut_plan(item, project):
    """Shelf-pack the project's pieces onto the garment's usable panels (rotate a piece if needed).
    Returns placements as cm + normalised (0..1) coords for drawing cut lines over the user's photo."""
    p = PROJECTS[project]; pw, ph, n = panel_dims(item)
    pieces = sorted([(nm, w, h) for nm, w, h, q in p[9] for _ in range(q)], key=lambda x: (-x[1] * x[2], -max(x[1], x[2]), x[0]))
    out, panel, x, y, shelf, fits = [], 0, 0, 0, 0, True
    for nm, w, h in pieces:
        placed = False
        for ww, hh in ((w, h), (h, w)):
            if ww > pw or hh > ph:
                continue
            if x + ww > pw:                              # new shelf
                x, y, shelf = 0, y + shelf, 0
            if y + hh > ph:                              # new panel
                panel, x, y, shelf = panel + 1, 0, 0, 0
            if panel >= n:
                break
            out.append({"piece_th": nm, "panel": panel, "x": x, "y": y, "w": ww, "h": hh,
                        "nx": round(x / pw, 3), "ny": round(y / ph, 3) if ph else 0.0, "nw": round(ww / pw, 3), "nh": round(hh / ph, 3) if ph else 0.0})
            x += ww; shelf = max(shelf, hh); placed = True
            break
        if not placed:
            fits = False
            break
    need = sum(w * h * q for _, w, h, q in p[9]); have = pw * ph * n
    return {"item_id": item["id"], "project": project, "panel_cm": [pw, ph], "panels": n, "pieces": out, "fits": fits,
            "fabric_cm2": have, "used_cm2": need if fits else 0, "waste_pct": round(100 * (1 - need / have), 1) if fits and have else 100.0}


def project_score(item, project, skill):
    p = PROJECTS[project]; cp = cut_plan(item, project)
    if not cp["fits"]:
        return 0.0
    save = min(1.0, (p[8] - p[7]) / 600)
    time = 1 - min(p[6], 120) / 120
    use = cp["used_cm2"] / cp["fabric_cm2"]
    sk = 1.0 if p[5] == skill else 0.6
    return round(W["save"] * save + W["time"] * time + W["use"] * use + W["skill"] * sk, 3)


def match_projects(item, skill=1, tools=("scissors",), no_sew=False, top=3):
    """Projects that fit this garment, the fabric you really have, your skill and your tools — best first."""
    res, skipped = [], {"garment": 0, "skill": 0, "tools": 0, "fabric": 0}
    for k, p in PROJECTS.items():
        if item["garment"] not in p[3]:
            skipped["garment"] += 1; continue
        if p[5] > skill:
            skipped["skill"] += 1; continue
        if (no_sew and p[4] != "none") or any(t not in tools for t in p[10] if t in ("scissors", "needle", "machine")):
            skipped["tools"] += 1; continue
        sc = project_score(item, k, skill)
        if sc == 0:
            skipped["fabric"] += 1; continue
        res.append({"project": k, "name_th": p[0], "emoji": p[2], "score": sc, "minutes": p[6], "sew": p[4], "skill": p[5],
                    "cost_thb": p[7], "buy_new_thb": p[8], "save_thb": p[8] - p[7]})
    res.sort(key=lambda r: (-r["score"], r["project"]))
    flags = [] if res else ["no_match"]
    if item["condition"] == "stained": flags.append("stain_unknown")
    if item.get("logo"): flags.append("brand_logo_resale")
    if item.get("sentimental"): flags.append("sentimental_item")
    return {"item_id": item["id"], "matches": res[:top], "total_fit": len(res), "skipped": skipped, "flags": flags}


def step_guide(project, age=None):
    p = PROJECTS[project]; n = len(p[11]); base = p[6] // n; extra = p[6] - base * n
    steps = [{"index": i + 1, "text_th": t, "minutes": base + (1 if i < extra else 0)} for i, t in enumerate(p[11])]
    flags = []
    if any(t in HEAT_TOOLS for t in p[10]): flags.append("heat_tool")
    if project in ("pet_toy", "pet_bed"): flags.append("pet_safety")
    if age is not None and age < 13 and any(t in ("scissors", "machine", "iron", "glue_gun") for t in p[10]): flags.append("kid_with_tools")
    return {"project": project, "name_th": p[0], "steps": steps, "total_minutes": sum(s["minutes"] for s in steps),
            "tools": list(p[10]), "sew": p[4], "flags": flags}


def render_request(item, project):
    """Prompt for the image model (A2). Keeps the user's real colour/pattern; never sends faces."""
    p = PROJECTS[project]; g = GARMENTS[item["garment"]]
    flags = ["render_preview"]
    if item.get("person_in_photo"): flags.append("face_in_photo")
    prompt = ("Photo-real product shot of a handmade %s upcycled from an old %s %s, same fabric colour (%s) and pattern (%s), "
              "visible seams, soft daylight, clean wooden table, 4:5" % (p[1].lower(), item["color_en"], g[1].lower(), item["color_en"], item["pattern"]))
    return {"item_id": item["id"], "project": project, "prompt_en": prompt, "keep": {"color": item["color_en"], "pattern": item["pattern"]},
            "negative_en": "people, faces, brand logos, text, watermark of other brands", "size": "1080x1350",
            "crop_person": bool(item.get("person_in_photo")), "label_th": "ภาพตัวอย่างจาก AI", "flags": flags}


def decide(item):
    """keep / sell / donate / upcycle / recycle with a reason (no AI)."""
    if item["usable"] < RECYCLE_BELOW:
        return "recycle", "ผ้าเหลือใช้ได้ไม่ถึง 20% ใช้เป็นผ้าเช็ดหรือส่งรีไซเคิล"
    if item.get("sentimental"):
        return "keep", "ชิ้นนี้มีความทรงจำ เก็บไว้ก่อน ค่อยดัดแปลงเป็นของที่ระลึกเมื่อพร้อม"
    if item["condition"] == "good":
        if item["fits"] and item["last_worn_months"] < UNWORN_MONTHS:
            return "keep", "ยังใส่ได้และใส่อยู่ เก็บไว้"
        if item["resale_thb"] >= SELL_MIN_THB:
            return "sell", "สภาพดี ขายต่อได้ราว %d บาท" % item["resale_thb"]
        return "donate", "สภาพดีแต่ไม่ได้ใส่ ส่งต่อให้คนที่ใช้"
    if match_projects(item, skill=3, tools=("scissors", "needle", "machine"))["matches"]:
        return "upcycle", "สภาพ%s แต่ผ้ายังพอ ดัดแปลงเป็นของใหม่ได้" % {"worn": "เก่า", "stained": "มีคราบ", "torn": "ขาด"}[item["condition"]]
    return "recycle", "ผ้าไม่พอสำหรับโปรเจกต์ ใช้เป็นผ้าเช็ดหรือส่งรีไซเคิล"


def closet_sort(items):
    rows = []
    for it in items:
        d, why = decide(it)
        rows.append({"item_id": it["id"], "label_th": it["label_th"], "decision": d, "reason_th": why})
    counts = {k: sum(1 for r in rows if r["decision"] == k) for k in DECISIONS}
    sell_thb = sum(it["resale_thb"] for it, r in zip(items, rows) if r["decision"] == "sell")
    out = len(items) - counts["keep"]
    return {"items": rows, "counts": counts, "total": len(items), "leaving_closet": out,
            "space_freed_pct": round(100 * out / len(items)) if items else 0, "sell_value_thb": sell_thb}


def savings(done):
    """done = list of project keys finished."""
    spent = sum(PROJECTS[k][7] for k in done); new = sum(PROJECTS[k][8] for k in done)
    return {"projects": len(done), "spent_thb": spent, "buy_new_thb": new, "saved_thb": new - spent,
            "minutes": sum(PROJECTS[k][6] for k in done)}


def eco_impact(items, sort):
    """Estimate for items that get a second life (upcycle/sell/donate) + kg diverted from landfill (incl. recycle)."""
    by = {it["id"]: it for it in items}; water = co2 = kg = 0.0; n = 0
    for r in sort["items"]:
        if r["decision"] == "keep":
            continue
        it = by[r["item_id"]]; w = GARMENTS[it["garment"]][6]; f = FIBERS[it["fiber"]]
        kg += w
        if r["decision"] != "recycle":
            water += w * f[1] * DISPLACE; co2 += w * f[2] * DISPLACE; n += 1
    showers = int(water // 65)    # ~65 L per 5-min shower
    return {"items": n, "kg_diverted": round(kg, 2), "water_l": int(round(water, -1)), "co2_kg": round(co2, 1),
            "showers_equiv": showers, "estimate": True,
            "line_th": "ตู้เสื้อผ้าของคุณช่วยประหยัดน้ำได้ราว %s ลิตร (≈ อาบน้ำ %d ครั้ง)" % (format(int(round(water, -1)), ","), showers)}


def _weeks(dates):
    ws = sorted({(_dt.date.fromisoformat(d).isocalendar()[0], _dt.date.fromisoformat(d).isocalendar()[1]) for d in dates})
    best = cur = 0; prev = None
    for y, w in ws:
        mon = _dt.date.fromisocalendar(y, w, 1)
        cur = cur + 1 if prev and (mon - prev).days == 7 else 1
        best = max(best, cur); prev = mon
    return best, cur, prev


def challenge(log, today):
    """Weekly upcycle challenge: 1 project per week. log = [{"date", "project"}]."""
    dates = [e["date"] for e in log]
    best, cur, last = _weeks(dates) if dates else (0, 0, None)
    t = _dt.date.fromisoformat(today); this_mon = t - _dt.timedelta(days=t.weekday())
    if last is None or (this_mon - last).days > 7:
        cur = 0
    n = len(log); badges = [{"key": k, "name_th": nm} for need, k, nm in BADGES if n >= need]
    nxt = next(((need, nm) for need, k, nm in BADGES if n < need), None)
    done_week = last == this_mon
    return {"projects": n, "week_streak": cur, "best_streak": best, "this_week_done": done_week, "badges": badges,
            "next_badge_th": nxt[1] if nxt else None, "to_next": (nxt[0] - n) if nxt else 0,
            "nudge_th": "สัปดาห์นี้ทำแล้ว เก่งมาก!" if done_week else "สัปดาห์นี้ยังไม่ได้ทำ ลองโปรเจกต์ 15 นาทีไหม?"}


def share_card(kind, item=None, project=None, sort=None, eco=None, sav=None):
    if kind == "before_after":
        title = "จาก%sเก่า → %s %s" % (GARMENTS[item["garment"]][0], PROJECTS[project][0], PROJECTS[project][2])
        sub = "ประหยัด %d บาท · %d นาที" % (PROJECTS[project][8] - PROJECTS[project][7], PROJECTS[project][6])
    elif kind == "closet_clear":
        title = "เคลียร์ตู้รับปีใหม่: ออกจากตู้ %d จาก %d ชิ้น" % (sort["leaving_closet"], sort["total"])
        sub = "ดัดแปลง %d · ขาย %d · บริจาค %d" % (sort["counts"]["upcycle"], sort["counts"]["sell"], sort["counts"]["donate"])
    elif kind == "eco":
        title = "ประหยัดน้ำราว %s ลิตร 💧" % format(eco["water_l"], ",")
        sub = "ลด CO₂ ราว %s กก. · ค่าประมาณ" % eco["co2_kg"]
    else:
        raise ValueError(kind)
    return {"kind": kind, "size": "1080x1350", "title_th": title, "sub_th": sub, "faces_blurred": True, "ai_preview_label": kind == "before_after",
            "watermark": "ReWear · AI วันละแอป"}


def reel_plan(seconds=24):
    if not 15 <= seconds <= 30:
        raise ValueError("15-30s")
    t, shots = 0.0, []
    for k, cap, f in REEL_SHOTS:
        d = round(seconds * f, 2); shots.append({"kind": k, "start": round(t, 2), "end": round(t + d, 2), "caption_th": cap}); t += d
    shots[-1]["end"] = float(seconds)
    return {"seconds": seconds, "ratio": "9:16", "bpm": 118, "shots": shots, "watermark": "ReWear · AI วันละแอป"}


def quota(used, plan="free"):
    lim = {"free": 3, "plus": 30}[plan]
    return {"plan": plan, "renders_per_day": lim, "used": used, "left": max(0, lim - used), "blocked": used >= lim}


def privacy_check(flags=(), age=None):
    fl = list(flags)
    if age is not None and age < 8: fl.append("under_age")
    elif age is not None and age < 13 and "kid_with_tools" not in fl: fl.append("kid_with_tools")
    lv = "stop" if any(GUARD[f][0] == "stop" for f in fl) else "warn" if any(GUARD[f][0] == "warn" for f in fl) else "ok"
    msgs = [GUARD[f][1] for f in fl] or [GUARD[None][1]]
    return {"allowed": lv != "stop", "level": lv, "flags": fl, "messages_th": msgs, "share_allowed": lv != "stop" and "face_in_photo" not in fl}


def safety_guard(flag):
    lv, msg = GUARD[flag]
    return {"flag": flag, "level": lv, "message_th": msg, "block": lv == "stop"}


def tag_to_item(tag, item_id, label_th, fits=True, last_worn_months=0, resale_thb=0, sentimental=False):
    """Merge AI tag (A1) + user answers into a ClosetItem. Usable fabric is estimated from condition (code, not AI)."""
    usable = {"good": 1.0, "worn": 0.9, "stained": 0.6, "torn": 0.5}[tag["condition"]]
    if tag["tear_pct"] >= 0.6: usable = 0.15
    return {"id": item_id, "label_th": label_th, "garment": tag["garment"], "fiber": tag["fiber"], "color_en": tag["color_en"],
            "pattern": tag["pattern"], "condition": tag["condition"], "usable": usable, "fits": fits, "last_worn_months": last_worn_months,
            "resale_thb": resale_thb, "sentimental": sentimental, "logo": tag["logo"], "person_in_photo": tag["person_in_photo"]}
