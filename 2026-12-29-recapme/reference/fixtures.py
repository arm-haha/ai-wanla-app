"""Fictional demo data only — no real people, places of residence or brands.
A synthetic, deterministic photo library (metadata + AI tags only, no pixels) for "ฝ้าย", 27, เชียงใหม่."""
import random, datetime

USER = {"id": "u01", "name_th": "ฝ้าย", "name_en": "Fai", "age": 27, "city_th": "เชียงใหม่"}
DAD = {"id": "u02", "name_th": "ลุงชาญ", "name_en": "Chan", "age": 58, "city_th": "ลำปาง"}
TEEN = {"id": "u03", "name_th": "น้องพิม", "name_en": "Pim", "age": 12, "city_th": "ภูเก็ต"}
YEAR, TODAY = 2026, "2026-12-29"
MONTH_W = [6, 4, 7, 12, 7, 6, 7, 8, 6, 11, 8, 10]          # Songkran + October trip + December are busy
CAT_W = [("food", 30), ("cafe", 12), ("travel", 15), ("pet", 12), ("friends", 10), ("family", 6), ("selfie", 5), ("nature", 7), ("sport", 3)]
TRIPS = {4: "กรุงเทพฯ", 10: "น่าน", 12: "ภูเก็ต", 7: "ลำปาง"}


def _library(seed=2569, n=420):
    r = random.Random(seed); out = []
    cats = [c for c, w in CAT_W for _ in range(w)]
    months = [m for m, w in zip(range(1, 13), MONTH_W) for _ in range(w)]
    for i in range(n):
        m = r.choice(months); dd = r.randint(1, 28); hh = r.choice([8, 9, 11, 12, 13, 15, 17, 18, 19, 20, 21, 22, 23, 0])
        t = datetime.datetime(YEAR, m, dd, hh, r.randint(0, 59), r.randint(0, 59))
        c = r.choice(cats); faces = r.choice([0, 0, 0, 1, 1, 2, 3, 5]) if c in ("friends", "family", "selfie", "travel") else 0
        prov = TRIPS.get(m) if c == "travel" else ("เชียงใหม่" if r.random() < 0.8 else None)
        out.append({"id": "p%03d" % i, "taken": t.isoformat(timespec="seconds"), "kind": "video" if r.random() < 0.08 else "photo",
                    "category": c, "province_th": prov, "gps": prov is not None, "sensitive": None, "faces": faces,
                    "others_faces": max(0, faces - 1) if c != "selfie" else 0, "sharp": round(r.uniform(0.2, 1.0), 2),
                    "exposure": round(r.uniform(0.2, 0.9), 2), "smile": round(r.uniform(0, 1), 2) if faces else 0.0,
                    "size_mb": round(r.uniform(1.5, 6.0), 1), "hash": "h%03d" % i})
    for p in out:
        if p["kind"] == "video":
            p["size_mb"] = round(r.uniform(40, 480), 1)
    # burst duplicates: 18 photos get 2 near-identical siblings 2-4 s later
    for k in range(18):
        p = out[k * 7]
        for j in (1, 2):
            q = dict(p); q["id"] = "%sb%d" % (p["id"], j); q["kind"] = "photo"
            q["taken"] = (datetime.datetime.fromisoformat(p["taken"]) + datetime.timedelta(seconds=2 * j)).isoformat(timespec="seconds")
            q["sharp"] = round(max(0.2, p["sharp"] - 0.05 * j), 2); q["size_mb"] = 3.2
            out.append(q)
    # screenshots (memes, maps) and sensitive items that must never appear in a recap
    for k in range(40):
        out.append({"id": "s%02d" % k, "taken": "2026-%02d-%02dT10:%02d:00" % (k % 12 + 1, k % 27 + 1, k), "kind": "screenshot", "category": "nature",
                    "province_th": None, "gps": False, "sensitive": None, "faces": 0, "others_faces": 0, "sharp": 0.9, "exposure": 0.5,
                    "smile": 0.0, "size_mb": 0.8, "hash": "sh%02d" % k})
    for k, tag in enumerate(["slip"] * 6 + ["id_card", "document", "document", "document", "chat", "boarding_pass"]):
        out.append({"id": "x%02d" % k, "taken": "2026-%02d-15T12:00:00" % (k + 1), "kind": "screenshot" if tag in ("slip", "chat") else "photo",
                    "category": "nature", "province_th": None, "gps": False, "sensitive": tag, "faces": 1 if tag == "id_card" else 0,
                    "others_faces": 0, "sharp": 0.95, "exposure": 0.5, "smile": 0.0, "size_mb": 1.0, "hash": "xh%02d" % k})
    for k in range(8):                                                          # last year's photos (for year-vs-year & on-this-day)
        out.append({"id": "o%02d" % k, "taken": "2025-12-%02dT18:00:00" % (22 + k), "kind": "photo", "category": "food", "province_th": "เชียงใหม่",
                    "gps": True, "sensitive": None, "faces": 0, "others_faces": 0, "sharp": 0.8, "exposure": 0.55, "smile": 0.0, "size_mb": 3.0, "hash": "oh%02d" % k})
    return out


PHOTOS = _library()
PREV = [dict(p, taken=p["taken"].replace("2026-", "2025-", 1)) for p in _library(seed=2568, n=300) if p["taken"].startswith("2026-")]   # last year (smaller)
FRIENDS = [p["id"] for p in PHOTOS if p["category"] == "friends"][:40]
FAMILY = [p["id"] for p in PHOTOS if p["category"] == "family"][:20]
