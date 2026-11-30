"""RecapMe — deterministic reference logic (รูปทั้งปีในมือถือ กลายเป็นสรุปปีของฉัน).

On-device first: the app reads photo METADATA (date, coarse place, size) and small thumbnails. AI (A1) only tags a
thumbnail (category, sensitive?, faces, smile, sharpness) and writes fun copy (A2–A5). Every count, streak, persona,
Top-12 pick, duplicate group, GB estimate, privacy decision and slide here is plain code: same input → same output.
Nothing is uploaded or deleted automatically.
"""
import datetime as _dt

BE_OFFSET = 543
MONTHS_TH = ["ม.ค.", "ก.พ.", "มี.ค.", "เม.ย.", "พ.ค.", "มิ.ย.", "ก.ค.", "ส.ค.", "ก.ย.", "ต.ค.", "พ.ย.", "ธ.ค."]
MONTHS_FULL_TH = ["มกราคม", "กุมภาพันธ์", "มีนาคม", "เมษายน", "พฤษภาคม", "มิถุนายน", "กรกฎาคม", "สิงหาคม", "กันยายน", "ตุลาคม", "พฤศจิกายน", "ธันวาคม"]
WEEKDAYS_TH = ["จันทร์", "อังคาร", "พุธ", "พฤหัสบดี", "ศุกร์", "เสาร์", "อาทิตย์"]
# key: (name_th, name_en, emoji)
CATEGORIES = {"food": ("อาหาร", "Food", "🍜"), "cafe": ("คาเฟ่", "Cafés", "☕"), "travel": ("เที่ยว", "Travel", "🧳"),
              "pet": ("หมาแมว", "Pets", "🐶"), "friends": ("เพื่อน", "Friends", "🫶"), "family": ("ครอบครัว", "Family", "🏡"),
              "selfie": ("เซลฟี่", "Selfies", "🤳"), "nature": ("ธรรมชาติ", "Nature", "🌿"), "sport": ("ออกกำลังกาย", "Fitness", "🏃")}
PERSONAS = {"food": ("สายกินตัวจริง", "The Foodie", "🍜"), "cafe": ("สายคาเฟ่ฮอปปิ้ง", "The Café Hopper", "☕"),
            "travel": ("นักเดินทางสายลุย", "The Explorer", "🧳"), "pet": ("ทาสหมาแมวขั้นสุด", "The Pet Parent", "🐶"),
            "friends": ("สายแก๊งเพื่อน", "The Squad Captain", "🫶"), "family": ("สายครอบครัวอบอุ่น", "The Family Keeper", "🏡"),
            "selfie": ("สายเซลฟี่มั่นใจ", "The Main Character", "🤳"), "nature": ("สายธรรมชาติบำบัด", "The Nature Healer", "🌿"),
            "sport": ("สายสุขภาพ", "The Mover", "🏃")}
SENSITIVE = {"slip": "สลิปโอนเงิน", "id_card": "บัตรประชาชน/บัตรต่าง ๆ", "document": "เอกสาร", "chat": "แคปแชต",
             "medical": "เอกสารสุขภาพ", "boarding_pass": "บอร์ดดิ้งพาส/ตั๋ว"}
KINDS = ("photo", "video", "screenshot")
W = {"sharp": 0.35, "exposure": 0.20, "smile": 0.25, "faces": 0.10, "travel": 0.10}   # moment score weights (sum 1)
BLUR_MIN = 0.35            # below → never a Top-12 pick; cleanup suggests it
DUP_SECONDS = 10           # same perceptual hash within 10 s = burst duplicate
BIG_VIDEO_MB = 200
OLD_SHOT_DAYS = 30
NIGHT_HOURS = (22, 23, 0, 1, 2, 3)
GUARD = {None: ("ok", "รูปและข้อมูลประมวลผลบนเครื่อง ไม่มีการอัปโหลดหรือลบรูปอัตโนมัติ"),
         "sensitive_excluded": ("ok", "ซ่อนสลิป บัตร เอกสาร และแคปแชตออกจากสรุปปีให้แล้ว"),
         "others_faces": ("warn", "มีหน้าคนอื่นในรูป — เบลอให้ก่อนแชร์ เว้นแต่เขายินยอม"),
         "location_precise": ("warn", "ตัดพิกัด GPS ออก แสดงแค่ระดับจังหวัด"),
         "minor_in_photo": ("warn", "มีเด็กในรูป — แนะนำให้เบลอหรือแชร์แบบเพื่อนเท่านั้น"),
         "delete_confirm": ("warn", "การล้างรูปต้องกดยืนยันเอง รูปจะไปอยู่ในถังขยะของเครื่อง 30 วัน"),
         "no_photos": ("stop", "ยังไม่มีรูปของปีนี้พอทำสรุป (ต้องมีอย่างน้อย 12 รูป)"),
         "under_age": ("warn", "อายุต่ำกว่า 13 ปี — ให้ผู้ปกครองช่วยและเปิดโหมดแชร์เฉพาะครอบครัว"),
         "no_consent_card": ("warn", "การ์ดขอบคุณจะไม่โชว์หน้าคนที่ยังไม่ยินยอม")}
SLIDES = ["intro", "total", "busiest", "streak", "top_category", "places", "persona", "top12", "outro"]
REEL_SHOTS = [("hook", "รูปเป็นพันในมือถือ ปีนี้เราทำอะไรไปบ้าง?", 0.12), ("build", "สร้างแอปด้วย AI จากแพ็กนี้", 0.12),
              ("scan", "กดสแกนรูปทั้งปี (บนเครื่อง)", 0.12), ("wow", "สไลด์สรุปปีเด้งทีละหน้า", 0.20),
              ("persona", "ปีนี้คุณคือ… สายกินตัวจริง 🍜", 0.14), ("top12", "12 โมเมนต์ประจำปีเป็นโปสเตอร์", 0.15),
              ("cta", "คอมเมนต์ RECAP รับแพ็กฟรี", 0.15)]
WATERMARK = "RecapMe · AI วันละแอป"


def dt(s):
    return _dt.datetime.fromisoformat(s)


def th_date(x, year=False):
    x = x if isinstance(x, _dt.date) else _dt.date.fromisoformat(x[:10])
    return "%d %s" % (x.day, MONTHS_TH[x.month - 1]) + (" %d" % (x.year + BE_OFFSET) if year else "")


def clean_library(photos, year):
    """Split the library: what may appear in the recap vs. what is excluded and why."""
    keep, ex = [], {"other_year": 0, "sensitive": 0, "screenshot": 0}
    for p in photos:
        if dt(p["taken"]).year != year:
            ex["other_year"] += 1
        elif p.get("sensitive"):
            ex["sensitive"] += 1
        elif p["kind"] == "screenshot":
            ex["screenshot"] += 1
        else:
            keep.append(p)
    return {"year": year, "be_year": year + BE_OFFSET, "total": len(photos), "kept": len(keep), "excluded": ex,
            "flag": "sensitive_excluded" if ex["sensitive"] else None, "items": keep}


def _streak(dates):
    ds = sorted(set(dates)); best = cur = 0; prev = None; start = best_start = None
    for x in ds:
        if prev is not None and (x - prev).days == 1:
            cur += 1
        else:
            cur = 1; start = x
        if cur > best:
            best, best_start = cur, start
        prev = x
    return best, best_start


def year_stats(photos, year):
    lib = clean_library(photos, year); items = lib["items"]
    per = [0] * 12
    for p in items:
        per[dt(p["taken"]).month - 1] += 1
    cats = {}
    for p in items:
        c = p["category"]; cats[c] = cats.get(c, 0) + 1
    n = len(items) or 1
    top = sorted(cats.items(), key=lambda kv: (-kv[1], kv[0]))
    provs = {}
    for p in items:
        if p.get("province_th"):
            provs[p["province_th"]] = provs.get(p["province_th"], 0) + 1
    days = {}
    for p in items:
        k = p["taken"][:10]; days[k] = days.get(k, 0) + 1
    top_day = min(days.items(), key=lambda kv: (-kv[1], kv[0])) if days else (None, 0)
    streak, sstart = _streak([dt(p["taken"]).date() for p in items])
    busiest = max(range(12), key=lambda i: (per[i], -i)); quiet = min(range(12), key=lambda i: (per[i], i))
    night = sum(1 for p in items if dt(p["taken"]).hour in NIGHT_HOURS)
    weekend = sum(1 for p in items if dt(p["taken"]).weekday() >= 5)
    return {"year": year, "be_year": year + BE_OFFSET, "photos": sum(1 for p in items if p["kind"] == "photo"),
            "videos": sum(1 for p in items if p["kind"] == "video"), "total": len(items), "per_month": per,
            "busiest_month": busiest + 1, "quietest_month": quiet + 1, "days_with_photos": len(days),
            "top_day": top_day[0], "top_day_count": top_day[1], "longest_streak": streak,
            "streak_start": sstart.isoformat() if sstart else None,
            "categories": [{"key": k, "name_th": CATEGORIES[k][0], "count": v, "share": round(v / n, 3)} for k, v in top],
            "provinces": len(provs), "top_provinces": [k for k, _ in sorted(provs.items(), key=lambda kv: (-kv[1], kv[0]))[:5]],
            "night_share": round(night / n, 3), "weekend_share": round(weekend / n, 3), "excluded": lib["excluded"],
            "enough": len(items) >= 12, "flag": None if len(items) >= 12 else "no_photos"}


def persona(stats):
    if not stats["categories"]:
        return {"key": None, "title_th": "ปีแห่งการเริ่มต้น", "title_en": "The Fresh Start", "emoji": "✨", "reason_th": "ยังมีรูปไม่มาก ปีหน้าเก็บโมเมนต์เพิ่มกัน", "runner_up": None}
    k = stats["categories"][0]["key"]; sh = stats["categories"][0]["share"]
    ru = stats["categories"][1]["key"] if len(stats["categories"]) > 1 else None
    th, en, emo = PERSONAS[k]
    return {"key": k, "title_th": th, "title_en": en, "emoji": emo,
            "reason_th": "%d%% ของรูปปีนี้คือ%s" % (round(sh * 100), CATEGORIES[k][0]), "runner_up": ru}


def moment_score(p):
    if p["kind"] != "photo" or p["sharp"] < BLUR_MIN:
        return 0.0
    s = W["sharp"] * p["sharp"] + W["exposure"] * (1 - abs(p["exposure"] - 0.55) / 0.55)
    s += W["smile"] * (p["smile"] if p["faces"] > 0 else 0.4) + W["faces"] * min(p["faces"], 4) / 4
    s += W["travel"] * (1.0 if p["category"] == "travel" else 0.0)
    return round(s, 4)


def top_moments(photos, year, per_month=1):
    lib = clean_library(photos, year)
    picks, used_hash = [], set()
    for m in range(1, 13):
        cands = [p for p in lib["items"] if dt(p["taken"]).month == m and moment_score(p) > 0]
        cands.sort(key=lambda p: (-moment_score(p), p["taken"], p["id"]))
        got = []
        for p in cands:
            if p["hash"] in used_hash:
                continue
            got.append(p); used_hash.add(p["hash"])
            if len(got) == per_month:
                break
        for p in got:
            picks.append({"month": m, "month_th": MONTHS_TH[m - 1], "photo_id": p["id"], "score": moment_score(p),
                          "category": p["category"], "date": p["taken"][:10], "faces_to_blur": p["others_faces"], "empty": False})
        if not got:
            picks.append({"month": m, "month_th": MONTHS_TH[m - 1], "photo_id": None, "score": 0.0, "category": None,
                          "date": None, "faces_to_blur": 0, "empty": True})
    return {"year": year, "picks": picks, "filled": sum(1 for p in picks if not p["empty"]), "empty_months": [p["month"] for p in picks if p["empty"]]}


LAYOUTS = {"3x4": (3, 4, 1080, 1350), "4x3": (4, 3, 1350, 1080), "2x6": (2, 6, 1080, 1920)}


def collage(moments, layout="3x4", gap=12, header=150):
    if layout not in LAYOUTS:
        raise ValueError("layout")
    cols, rows, w, h = LAYOUTS[layout]
    cw = (w - gap * (cols + 1)) // cols; ch = (h - header - gap * (rows + 1)) // rows
    slots = []
    for i, p in enumerate(moments["picks"]):
        r, c = divmod(i, cols)
        slots.append({"month": p["month"], "photo_id": p["photo_id"], "x": gap + c * (cw + gap), "y": header + gap + r * (ch + gap),
                      "w": cw, "h": ch, "label_th": p["month_th"], "placeholder": p["empty"]})
    return {"layout": layout, "size": "%dx%d" % (w, h), "slots": slots, "title_th": "12 โมเมนต์ปี %d" % (moments["year"] + BE_OFFSET), "watermark": WATERMARK}


def story_slides(stats, pers, moments, name_th="ฉัน"):
    if not stats["enough"]:
        raise ValueError("not enough photos")
    m = stats["busiest_month"]; top = stats["categories"][0]
    data = {"intro": ("ปี %d ของ%s" % (stats["be_year"], name_th), None),
            "total": ("ปีนี้เก็บโมเมนต์ไว้ %s รูป" % format(stats["total"], ","), stats["total"]),
            "busiest": ("เดือนที่ถ่ายเยอะสุดคือ %s (%d รูป)" % (MONTHS_FULL_TH[m - 1], stats["per_month"][m - 1]), stats["per_month"][m - 1]),
            "streak": ("ถ่ายรูปติดกัน %d วันรวด" % stats["longest_streak"], stats["longest_streak"]),
            "top_category": ("%s %s คือเรื่องที่ถ่ายบ่อยสุด (%d รูป)" % (CATEGORIES[top["key"]][2], top["name_th"], top["count"]), top["count"]),
            "places": ("ไปมาแล้ว %d จังหวัด" % stats["provinces"], stats["provinces"]),
            "persona": ("ปีนี้คุณคือ… %s %s" % (pers["title_th"], pers["emoji"]), None),
            "top12": ("12 โมเมนต์ประจำปี", moments["filled"]),
            "outro": ("ขอบคุณปี %d · สวัสดีปี %d" % (stats["be_year"], stats["be_year"] + 1), None)}
    out = []
    for i, k in enumerate(SLIDES):
        if k == "places" and stats["provinces"] == 0:
            continue
        head, num = data[k]
        out.append({"index": len(out) + 1, "kind": k, "headline_th": head, "number": num, "seconds": 2.5 if k not in ("persona", "top12") else 3.5,
                    "size": "1080x1920"})
    return {"slides": out, "count": len(out), "seconds": round(sum(s["seconds"] for s in out), 1), "watermark": WATERMARK}


def cleanup(photos, today):
    """Suggest (never perform) cleanup: burst duplicates, blurry shots, old screenshots, big videos."""
    t = _dt.date.fromisoformat(today)
    byhash = {}
    for p in sorted(photos, key=lambda p: (p["taken"], p["id"])):
        byhash.setdefault(p["hash"], []).append(p)
    dup_groups, dup_ids = [], []
    for h, ps in byhash.items():
        if len(ps) < 2:
            continue
        group = [ps[0]]
        for p in ps[1:]:
            if (dt(p["taken"]) - dt(group[-1]["taken"])).total_seconds() <= DUP_SECONDS:
                group.append(p)
            else:
                if len(group) > 1: dup_groups.append(group)
                group = [p]
        if len(group) > 1: dup_groups.append(group)
    groups_out = []
    for g in dup_groups:
        best = max(g, key=lambda p: (p["sharp"], p["smile"], p["id"]))
        rest = [p for p in g if p is not best]
        dup_ids += [p["id"] for p in rest]
        groups_out.append({"keep": best["id"], "remove": [p["id"] for p in rest]})
    blurry = [p["id"] for p in photos if p["kind"] == "photo" and p["sharp"] < BLUR_MIN and p["id"] not in dup_ids]
    old_ss = [p["id"] for p in photos if p["kind"] == "screenshot" and not p.get("sensitive") and (t - dt(p["taken"]).date()).days > OLD_SHOT_DAYS]
    big = [p["id"] for p in photos if p["kind"] == "video" and p["size_mb"] >= BIG_VIDEO_MB]
    size = {p["id"]: p["size_mb"] for p in photos}
    mb = lambda ids: round(sum(size[i] for i in ids), 1)
    allids = set(dup_ids) | set(blurry) | set(old_ss)
    return {"duplicate_groups": groups_out, "duplicates": len(dup_ids), "blurry": len(blurry), "old_screenshots": len(old_ss),
            "big_videos": len(big), "free_mb": mb(allids), "free_gb": round(mb(allids) / 1024, 2), "big_video_mb": mb(big),
            "auto_delete": False, "action": "review", "flag": "delete_confirm"}


def privacy_shield(items, consented=(), kids_present=False):
    blur = sum(p["others_faces"] for p in items if p["id"] not in consented)
    flags = ["location_precise"] if any(p.get("gps") for p in items) else []
    if blur: flags.append("others_faces")
    if kids_present: flags.append("minor_in_photo")
    return {"items": len(items), "strip_gps": True, "location_level": "province", "faces_to_blur": blur,
            "sensitive_shared": 0, "flags": flags, "share_ready": True}


def people_card(label_th, photo_ids, photos, consent=False):
    by = {p["id"]: p for p in photos}
    ps = sorted((by[i] for i in photo_ids if i in by), key=lambda p: p["taken"])
    if not ps:
        raise ValueError("no photos")
    return {"label_th": label_th, "photos": len(ps), "first": ps[0]["taken"][:10], "last": ps[-1]["taken"][:10],
            "line_th": "ปีนี้เรามีรูปด้วยกัน %d รูป ตั้งแต่ %s ถึง %s ขอบคุณที่อยู่ด้วยกันนะ" % (len(ps), th_date(ps[0]["taken"]), th_date(ps[-1]["taken"])),
            "show_faces": bool(consent), "flag": None if consent else "no_consent_card", "watermark": WATERMARK}


def year_vs_year(now, prev):
    dlt = lambda k: now[k] - prev[k]
    pct = round((now["total"] - prev["total"]) / prev["total"] * 100) if prev["total"] else None
    return {"year": now["year"], "prev_year": prev["year"], "total_delta": dlt("total"), "total_pct": pct,
            "provinces_delta": dlt("provinces"), "streak_delta": dlt("longest_streak"),
            "top_changed": (now["categories"][0]["key"] if now["categories"] else None) != (prev["categories"][0]["key"] if prev["categories"] else None),
            "line_th": "ถ่ายมากกว่าปีก่อน %d%%" % pct if pct is not None and pct >= 0 else ("ถ่ายน้อยกว่าปีก่อน %d%% ใช้ชีวิตจริงมากขึ้นนะ" % -pct if pct is not None else "ปีแรกกับ RecapMe")}


def on_this_day(photos, today, years_back=1):
    t = _dt.date.fromisoformat(today)
    try:
        tgt = t.replace(year=t.year - years_back)
    except ValueError:
        tgt = t.replace(year=t.year - years_back, day=28)
    ps = [p for p in photos if dt(p["taken"]).date() == tgt and not p.get("sensitive") and p["kind"] != "screenshot"]
    ps.sort(key=lambda p: (-moment_score(p), p["id"]))
    return {"today": today, "target": tgt.isoformat(), "photo_ids": [p["id"] for p in ps[:3]], "count": len(ps),
            "notify": bool(ps), "line_th": ("%d ปีก่อนวันนี้ คุณถ่ายไว้ %d รูป 💛" % (years_back, len(ps))) if ps else ""}


def caption_facts(stats, pers):
    """The ONLY numbers A3 may use when writing captions."""
    return {"be_year": stats["be_year"], "total": stats["total"], "busiest_th": MONTHS_FULL_TH[stats["busiest_month"] - 1],
            "streak": stats["longest_streak"], "provinces": stats["provinces"], "persona_th": pers["title_th"],
            "top_th": stats["categories"][0]["name_th"] if stats["categories"] else None}


def share_card(kind, stats, pers):
    if kind not in ("summary", "top12", "persona"):
        raise ValueError("kind")
    title = {"summary": "ปี %d ของฉัน: %s รูป %d จังหวัด" % (stats["be_year"], format(stats["total"], ","), stats["provinces"]),
             "top12": "12 โมเมนต์ปี %d" % stats["be_year"], "persona": "ปี %d ฉันคือ %s %s" % (stats["be_year"], pers["title_th"], pers["emoji"])}[kind]
    return {"kind": kind, "size": "1080x1350" if kind != "persona" else "1080x1920", "title_th": title, "gps_stripped": True,
            "faces_blurred": True, "sensitive_hidden": True, "watermark": WATERMARK}


def reel_plan(seconds=24):
    if not 15 <= seconds <= 30:
        raise ValueError("15-30 s")
    t, shots = 0.0, []
    for k, cap, frac in REEL_SHOTS:
        e = round(t + frac * seconds, 1)
        shots.append({"kind": k, "start": round(t, 1), "end": e, "caption_th": cap}); t = e
    shots[-1]["end"] = float(seconds)
    return {"seconds": seconds, "ratio": "9:16", "bpm": 124, "shots": shots, "watermark": WATERMARK}


def quota(used, plan="free"):
    per = 2 if plan == "free" else 30
    return {"plan": plan, "recaps_per_day": per, "used": used, "left": max(0, per - used), "blocked": used >= per}


def safety_guard(flag=None):
    lvl, msg = GUARD[flag]
    return {"flag": flag, "level": lvl, "message_th": msg, "block": lvl == "stop"}


def privacy_check(flags=(), age=25):
    lv, msgs = "ok", []
    for f in flags:
        l, m = GUARD[f]; msgs.append(m)
        if l == "stop": lv = "stop"
        elif l == "warn" and lv == "ok": lv = "warn"
    if age < 13:
        msgs.append(GUARD["under_age"][1]); lv = "warn" if lv == "ok" else lv
    if not msgs:
        msgs.append(GUARD[None][1])
    return {"allowed": lv != "stop", "level": lv, "flags": list(flags), "messages_th": msgs, "share_allowed": lv != "stop"}
