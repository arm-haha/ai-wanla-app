"""Demo fixture — fictional user มายด์ (24, นนทบุรี) clearing her closet before New Year 2570. No real people or photos."""
TODAY = "2026-12-30"
USER = {"id": "u_mind", "name_th": "มายด์", "name_en": "Mind", "age": 24, "city_th": "นนทบุรี", "skill": 1, "tools": ["scissors", "needle", "chalk"]}
MOM = {"id": "u_noi", "name_th": "แม่น้อย", "name_en": "Noi", "age": 46, "city_th": "ขอนแก่น", "skill": 3, "tools": ["scissors", "needle", "machine", "pins", "iron"]}
KID = {"id": "u_pun", "name_th": "ปั้น", "name_en": "Pun", "age": 11, "city_th": "นนทบุรี", "skill": 1, "tools": ["scissors"]}


def _i(id, label, garment, fiber, color, pattern, condition, usable, fits, worn, resale, sentimental=False, logo=False, person=False):
    return {"id": id, "label_th": label, "garment": garment, "fiber": fiber, "color_en": color, "pattern": pattern, "condition": condition,
            "usable": usable, "fits": fits, "last_worn_months": worn, "resale_thb": resale, "sentimental": sentimental, "logo": logo,
            "person_in_photo": person}


CLOSET = [
    _i("i01", "เสื้อยืดงานวิ่งปี 65", "tshirt", "cotton", "white", "event print", "worn", 0.9, True, 14, 0, logo=True),
    _i("i02", "ยีนส์ขาม้าตัวเล็กไป", "jeans", "denim", "mid blue", "plain", "good", 1.0, False, 20, 350),
    _i("i03", "ยีนส์ดำเข่าขาด", "jeans", "denim", "black", "plain", "torn", 0.5, True, 6, 0),
    _i("i04", "เชิ้ตลายสก๊อตของพ่อ", "shirt", "cotton", "red plaid", "tartan", "good", 1.0, False, 30, 0, sentimental=True),
    _i("i05", "สเวตเตอร์เทาขุย", "sweater", "blend", "heather grey", "cable knit", "worn", 0.9, True, 13, 0),
    _i("i06", "ผ้าขนหนูเก่าสีฟ้า", "towel", "cotton", "sky blue", "plain", "worn", 0.9, True, 2, 0),
    _i("i07", "เดรสลายดอกใส่ทำงาน", "dress", "polyester", "navy floral", "floral", "good", 1.0, True, 3, 0),
    _i("i08", "เสื้อยืดวงดนตรีสีดำ", "tshirt", "cotton", "black", "band print", "good", 1.0, True, 2, 0, logo=True),
    _i("i09", "ผ้าถุงลายไทยของยาย", "sarong", "cotton", "indigo", "Thai ikat", "good", 1.0, False, 36, 120),
    _i("i10", "เสื้อยืดตอนเด็กไซซ์ S", "tshirt", "cotton", "yellow", "plain", "good", 1.0, False, 40, 60),
    _i("i11", "เชิ้ตขาวทำงานเปื้อนหมึก", "shirt", "polyester", "white", "plain", "stained", 0.6, True, 8, 0),
    _i("i12", "เสื้อยืดเทาขาดยับ", "tshirt", "cotton", "grey", "plain", "torn", 0.15, True, 10, 0),
    _i("i13", "เดรสผ้าไหมป้ายแบรนด์", "dress", "silk", "emerald", "plain", "good", 1.0, False, 18, 800, logo=True),
    _i("i14", "ยีนส์สีอ่อนซีด", "jeans", "denim", "light wash", "plain", "worn", 0.9, True, 15, 0, person=True),
]
BY = {c["id"]: c for c in CLOSET}
TAGS = [  # A1 outputs (vision), fictional
    {"garment": "tshirt", "fiber": "cotton", "color_en": "white", "pattern": "event print", "condition": "worn", "stain": False, "tear_pct": 0.0, "logo": True, "kids_size": False, "person_in_photo": False, "confidence": 0.92},
    {"garment": "jeans", "fiber": "denim", "color_en": "black", "pattern": "plain", "condition": "torn", "stain": False, "tear_pct": 0.2, "logo": False, "kids_size": False, "person_in_photo": False, "confidence": 0.95},
    {"garment": "shirt", "fiber": "polyester", "color_en": "white", "pattern": "plain", "condition": "stained", "stain": True, "tear_pct": 0.0, "logo": False, "kids_size": False, "person_in_photo": False, "confidence": 0.81},
    {"garment": "tshirt", "fiber": "cotton", "color_en": "grey", "pattern": "plain", "condition": "torn", "stain": True, "tear_pct": 0.7, "logo": False, "kids_size": False, "person_in_photo": False, "confidence": 0.77},
    {"garment": "jeans", "fiber": "denim", "color_en": "light wash", "pattern": "plain", "condition": "worn", "stain": False, "tear_pct": 0.05, "logo": False, "kids_size": False, "person_in_photo": True, "confidence": 0.88},
]
LOG = [{"date": "2026-12-02", "project": "tote_bag"}, {"date": "2026-12-09", "project": "pet_toy"}, {"date": "2026-12-16", "project": "denim_shorts"},
       {"date": "2026-12-24", "project": "scrunchie"}, {"date": "2026-12-29", "project": "cup_sleeve"}]
