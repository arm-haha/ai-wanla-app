"""FutureMe — deterministic reference logic (ฝากข้อความถึงตัวเองปีหน้า ล็อกไว้ เปิดอีกทีคืนข้ามปี).

AI only does two things: (A1) turn a rambling Thai voice/text note into a tidy letter-to-future-self JSON (highlights,
proud moments, worries, hopes, questions) WITHOUT inventing facts, and (A2) render an illustrated "postcard from future
me" (stylised art, no ageing, no body change). Everything else — redacting phone/ID/bank numbers, sealing and the time
lock, midnight countdown, early-open cooldown, peek hints, the prediction game and its score, the price snapshot,
group capsules, the reveal ceremony, the yearly chain, share cards, Reel plan, quota and safety flags — is plain code:
same input → same output.
"""
import datetime as _dt
import re

TZ = _dt.timezone(_dt.timedelta(hours=7))   # Asia/Bangkok (ICT)

# hope categories → (name_th, name_en, emoji, postcard scene for A2)
HOPES = {
    "travel": ("เที่ยว", "Travel", "🧳", "standing at a misty mountain viewpoint at sunrise with a small backpack"),
    "learn": ("เรียนรู้สิ่งใหม่", "Learn", "📚", "proudly holding a hand-made certificate in a cosy study corner with books"),
    "family": ("ครอบครัว", "Family", "👨‍👩‍👧", "sharing a big home-cooked dinner table with family under warm string lights"),
    "friends": ("เพื่อน", "Friends", "🫶", "laughing with friends on a picnic mat in a park"),
    "pet": ("สัตว์เลี้ยง", "Pet", "🐾", "sitting on a sofa cuddling a happy cat and a puppy"),
    "home": ("บ้าน/ห้อง", "Home", "🏡", "relaxing in a tidy bright room full of plants"),
    "create": ("งานสร้างสรรค์", "Create", "🎨", "painting at an easel with finished artworks on the wall"),
    "career": ("งาน/อาชีพ", "Work", "💼", "presenting confidently to a small smiling team in a bright office"),
    "hobby": ("งานอดิเรก", "Hobby", "🎸", "playing guitar on a small stage at a cafe open-mic night"),
    "garden": ("ปลูกต้นไม้", "Garden", "🌱", "watering a lush balcony vegetable garden"),
    "kindness": ("ทำดีกับคนอื่น", "Kindness", "💛", "volunteering at a community book-sharing stall"),
}
# words that must not become a "transformation" image or claim (body, health, money/luck)
CLAIM_WORDS = {
    "body": ("ผอม", "ลดน้ำหนัก", "หุ่น", "ซิกแพ็ก", "น้ำหนัก", "ผิวขาว", "lose weight", "slim", "six-pack"),
    "health": ("หายป่วย", "หายขาด", "ไม่ป่วย", "รักษาหาย", "cure"),
    "money": ("รวย", "ล้าน", "ถูกหวย", "หวย", "เงินเดือน", "หุ้น", "คริปโต", "rich", "lottery", "million"),
}
STYLES = {"watercolor": "soft watercolour illustration", "anime_soft": "gentle anime-style illustration",
          "clay3d": "cute 3D clay render", "retro_postcard": "1970s retro travel-postcard illustration"}
# key: (q_th, q_en, kind, unit, tolerance, choices)
PREDICTIONS = {
    "kaprao_price": ("กะเพราไข่ดาวร้านประจำจะราคาเท่าไร", "Price of your usual basil-pork rice with egg", "number", "บาท", 5, None),
    "milk_tea_price": ("ชานมไข่มุกแก้วโปรดจะราคาเท่าไร", "Price of your favourite bubble tea", "number", "บาท", 5, None),
    "same_phone": ("จะยังใช้มือถือเครื่องนี้อยู่ไหม", "Still using this phone?", "yesno", None, None, None),
    "same_hair": ("ทรงผมจะเหมือนวันนี้ไหม", "Same hairstyle as today?", "yesno", None, None, None),
    "same_home": ("จะยังอยู่บ้าน/ห้องเดิมไหม", "Still living in the same place?", "yesno", None, None, None),
    "new_pet": ("จะมีสัตว์เลี้ยงตัวใหม่ไหม", "Will you have a new pet?", "yesno", None, None, None),
    "trips": ("จะไปเที่ยวต่างจังหวัดกี่ทริป", "How many out-of-town trips?", "number", "ทริป", 1, None),
    "books": ("จะอ่านหนังสือจบกี่เล่ม", "How many books finished?", "number", "เล่ม", 2, None),
    "screen_hours": ("เวลาหน้าจอเฉลี่ยต่อวัน (ชั่วโมง)", "Average daily screen time (hours)", "number", "ชม.", 1, None),
    "happiest_month": ("เดือนไหนจะสนุกที่สุด", "Which month will be the most fun?", "choice", None, None,
                       ("ม.ค.", "ก.พ.", "มี.ค.", "เม.ย.", "พ.ค.", "มิ.ย.", "ก.ค.", "ส.ค.", "ก.ย.", "ต.ค.", "พ.ย.", "ธ.ค.")),
    "top_song": ("เพลงที่จะฟังวนบ่อยสุด", "Song you'll play on repeat", "text", None, None, None),
    "new_skill": ("ทักษะใหม่ที่จะทำได้", "A new skill you'll have", "text", None, None, None),
}
# snapshot items: key: (name_th, name_en, emoji, unit)
SNAPSHOT = {"kaprao": ("กะเพราไข่ดาว", "Basil rice + egg", "🍳", "บาท"), "milk_tea": ("ชานมไข่มุก", "Bubble tea", "🧋", "บาท"),
            "bts": ("รถไฟฟ้าเที่ยวที่นั่งประจำ", "Usual train fare", "🚆", "บาท"), "movie": ("ตั๋วหนัง", "Movie ticket", "🎬", "บาท"),
            "haircut": ("ตัดผม", "Haircut", "💇", "บาท"), "coffee": ("กาแฟเย็น", "Iced coffee", "☕", "บาท")}
OPEN_MODES = ("new_year_eve", "birthday", "custom")
SCORE_TITLES = ((80, "รู้ใจตัวเองสุด ๆ 🎯", "Knows-myself pro"), (60, "เดาใกล้มาก 👏", "So close"),
                (40, "ครึ่ง ๆ กลาง ๆ 😄", "Half right"), (0, "ปีนี้เซอร์ไพรส์ตัวเอง 🎁", "Surprised myself"))
BADGES = ((1, "first_capsule", "แคปซูลแรก ⏳"), (2, "two_years", "เขียนถึงตัวเอง 2 ปีติด 💌"),
          (3, "three_years", "นักเดินทางข้ามเวลา 🚀"), (5, "five_years", "ห้าปีไม่ขาด 🌟"))
REEL_SHOTS = (("hook", "เขียนถึงตัวเองปีหน้า ถ้าเปิดอ่านจะเป็นยังไง?", .13), ("build", "สร้างแอปด้วย AI จากแพ็กนี้", .12),
              ("talk", "พูด 30 วิ AI เรียบเรียงเป็นจดหมาย", .17), ("postcard", "โปสการ์ดจากตัวฉันปี 2027 ✨", .18),
              ("predict", "ทายปีหน้า 5 ข้อ", .12), ("seal", "ปิดผนึกตอนเที่ยงคืน 🎆", .16), ("cta", "คอมเมนต์ FUTURE รับแพ็กฟรี", .12))
GUARD = {
    None: ("ok", "พร้อมปิดผนึก"),
    "pii_redacted": ("warn", "เราซ่อนเบอร์โทร/เลขบัตร/เลขบัญชีในจดหมายให้แล้ว ไม่ควรเก็บข้อมูลแบบนี้ไว้ในแคปซูล"),
    "claim_in_hope": ("warn", "เรื่องหุ่น สุขภาพ หรือเงิน เราไม่วาดเป็นภาพ 'ก่อน-หลัง' แต่เปลี่ยนเป็นฉากความสุขแทน"),
    "crisis_support": ("warn", "ถ้าตอนนี้รู้สึกหนักใจ คุยกับคนที่ไว้ใจได้ หรือโทรสายด่วนสุขภาพจิต 1323 ได้ตลอด 24 ชม. จดหมายของคุณยังบันทึกไว้ได้ตามปกติ"),
    "kid_no_selfie": ("warn", "อายุต่ำกว่า 13 ปี ใช้อวาตาร์แทนรูปจริง และให้ผู้ปกครองเป็นคนส่งคำเชิญกลุ่ม"),
    "under_age": ("stop", "อายุต่ำกว่า 8 ปี ให้ผู้ปกครองสร้างแคปซูลแทน"),
    "early_open": ("warn", "เปิดก่อนกำหนดต้องรอ 24 ชม. และเหรียญ 'อดใจได้' จะหายไป"),
    "locked": ("stop", "ยังไม่ถึงเวลาเปิดแคปซูล"),
    "content_in_share": ("stop", "การ์ดแชร์โชว์ได้แค่ซองและเวลานับถอยหลัง ห้ามมีเนื้อหาจดหมาย"),
    "ai_postcard": ("ok", "โปสการ์ดเป็นภาพจินตนาการจาก AI ไม่ใช่คำทำนาย"),
    "group_full": ("stop", "แคปซูลกลุ่มรับได้สูงสุด 12 คน"),
    "too_short": ("warn", "จดหมายสั้นไปนิด ลองเล่าเพิ่มอีกสักเรื่องไหม?"),
}
CRISIS = ("อยากตาย", "ไม่อยากอยู่", "ฆ่าตัวตาย", "ทำร้ายตัวเอง", "จบชีวิต", "kill myself", "suicide")
PII = (("phone", r"(?<!\d)0[689]\d[- ]?\d{3}[- ]?\d{4}(?!\d)|(?<!\d)02[- ]?\d{3}[- ]?\d{4}(?!\d)"),
       ("id_card", r"(?<!\d)\d[- ]?\d{4}[- ]?\d{5}[- ]?\d{2}[- ]?\d(?!\d)"),
       ("bank", r"(?<!\d)\d{3}-\d-\d{5}-\d(?!\d)"),
       ("email", r"[\w.+-]+@[\w-]+\.[\w.]+"),
       ("password", r"(?:รหัสผ่าน|password|pin)\s*[:=]?\s*\S+"))


def parse(ts):
    d = _dt.datetime.fromisoformat(ts)
    return d if d.tzinfo else d.replace(tzinfo=TZ)


def iso(d):
    return d.astimezone(TZ).isoformat(timespec="minutes")


def redact(text):
    """Hide phone / Thai ID / bank / email / password. Returns (clean_text, kinds found)."""
    found = []
    for kind, rx in PII:
        text, n = re.subn(rx, "[ซ่อน]", text, flags=re.I)
        if n: found.append(kind)
    return text, found


def has_crisis(text):
    t = text.lower()
    return any(w in t for w in CRISIS)


def claim_kinds(text):
    t = text.lower()
    return [k for k, ws in CLAIM_WORDS.items() if any(w in t for w in ws)]


def build_letter(ai, author_age=27):
    """Validate + clean A1 output (AiLetter) into a Letter. Code-side redaction and flags."""
    parts = {k: [redact(x)[0] for x in ai.get(k, [])][:5] for k in ("highlights", "proud", "worries", "hopes", "questions")}
    body, pii = redact(ai["body_th"])
    chars = len(re.sub(r"\s", "", body))   # Thai has no spaces → count characters, not words
    flags = []
    if pii: flags.append("pii_redacted")
    if has_crisis(ai["body_th"] + " ".join(sum((ai.get(k, []) for k in parts), []))): flags.append("crisis_support")
    if chars < 80: flags.append("too_short")
    if author_age < 13: flags.append("kid_no_selfie")
    hopes = [h for h in ai.get("hope_tags", []) if h in HOPES][:3]
    return dict(parts, body_th=body, chars=chars, read_minutes=max(1, -(-chars // 600)), hope_tags=hopes, pii_found=pii, flags=flags)


def default_open_at(sealed_at, mode="new_year_eve", birthday=None, custom=None):
    s = parse(sealed_at)
    if mode == "new_year_eve":
        y = s.year + 1 if s.month == 12 else s.year   # sealed in December → next New Year's Eve
        return iso(_dt.datetime(y, 12, 31, 20, 0, tzinfo=TZ))
    if mode == "birthday":
        m, d = map(int, birthday.split("-"))
        t = _dt.datetime(s.year, m, d, 9, 0, tzinfo=TZ)
        while (t - s).days < 30: t = t.replace(year=t.year + 1)
        return iso(t)
    if mode == "custom":
        t = parse(custom); days = (t - s).days
        if days < 30 or days > 3653: raise ValueError("custom open date must be 30 days to 10 years away")
        return iso(t)
    raise ValueError(mode)


def hint_schedule(sealed_at, open_at, hope_tags):
    """3 peek hints at 25/50/75% of the lock; each teases a hope category only (never content)."""
    s, o = parse(sealed_at), parse(open_at); span = o - s
    out = []
    for i, frac in enumerate((.25, .5, .75)):
        when = (s + span * frac).replace(hour=19, minute=0, second=0, microsecond=0)
        if hope_tags:
            k = hope_tags[i % len(hope_tags)]; h = HOPES[k]
            text = f"ตัวคุณเมื่อ {s.day}/{s.month}/{s.year + 543} เคยหวังเรื่อง '{h[0]}' {h[2]} ไว้ ตอนนี้เป็นยังไงบ้าง? 🤫"
        else:
            k = None; text = "แคปซูลของคุณยังรออยู่ 🤫 อีกไม่นานแล้ว"
        out.append({"index": i + 1, "at": iso(when), "hope": k, "text_th": text, "pct": int(frac * 100)})
    return out


def seal_capsule(cid, owner_id, letter, sealed_at, open_at, predictions=(), snapshot=(), members=1):
    s, o = parse(sealed_at), parse(open_at)
    days = (o - s).days
    if days < 30: raise ValueError("lock must be at least 30 days")
    return {"id": cid, "owner_id": owner_id, "sealed_at": iso(s), "open_at": iso(o), "days_locked": days,
            "status": "sealed", "chars": letter["chars"], "hope_tags": list(letter["hope_tags"]), "predictions": len(predictions),
            "snapshot_items": len(snapshot), "members": members, "hints": hint_schedule(sealed_at, open_at, letter["hope_tags"]),
            "lock": "server_key_release", "backup": "encrypted_export_pdf", "patient_badge": True}


def countdown(now, target):
    n, t = parse(now), parse(target)
    sec = int((t - n).total_seconds())
    if sec <= 0:
        return {"target": iso(t), "seconds_left": 0, "d": 0, "h": 0, "m": 0, "s": 0, "phase": "celebrate", "label_th": "สวัสดีปีใหม่! 🎆 ปิดผนึกแล้ว"}
    d, r = divmod(sec, 86400); h, r = divmod(r, 3600); m, s = divmod(r, 60)
    phase = "final_ten" if sec <= 10 else "final_minute" if sec <= 60 else "last_hour" if sec <= 3600 else "counting"
    label = {"final_ten": f"{sec}!", "final_minute": f"อีก {sec} วินาที ⏳", "last_hour": f"อีก {m} นาที {s} วินาที จะปิดผนึก",
             "counting": (f"อีก {d} วัน " if d else "อีก ") + f"{h} ชม. {m} นาที"}[phase]
    return {"target": iso(t), "seconds_left": sec, "d": d, "h": h, "m": m, "s": s, "phase": phase, "label_th": label}


def midnight_of(now):
    n = parse(now)
    return iso(_dt.datetime(n.year, n.month, n.day, tzinfo=TZ) + _dt.timedelta(days=1))


def can_open(capsule, now, early_request_at=None):
    n, o = parse(now), parse(capsule["open_at"])
    if n >= o: return {"open": True, "reason": "time", "wait_minutes": 0, "flag": None}
    if early_request_at:
        ready = parse(early_request_at) + _dt.timedelta(hours=24)
        if n >= ready: return {"open": True, "reason": "early", "wait_minutes": 0, "flag": "early_open"}
        return {"open": False, "reason": "cooldown", "wait_minutes": int((ready - n).total_seconds() // 60), "flag": "early_open"}
    return {"open": False, "reason": "locked", "wait_minutes": int((o - n).total_seconds() // 60), "flag": "locked"}


def score_predictions(preds, actual, text_match=None):
    """preds/actual: {key: value}; text items are judged by the user at reveal (text_match {key: bool})."""
    text_match = text_match or {}
    rows, pts = [], 0.0
    for k, p in preds.items():
        q = PREDICTIONS[k]; a = actual.get(k)
        if a is None: continue
        if q[2] == "number":
            diff = abs(a - p); got = 1.0 if diff <= q[4] else 0.5 if diff <= 2 * q[4] else 0.0
        elif q[2] in ("yesno", "choice"):
            got = 1.0 if a == p else 0.0
        else:
            got = 1.0 if text_match.get(k) else 0.0
        pts += got
        rows.append({"key": k, "q_th": q[0], "predicted": p, "actual": a, "points": got})
    n = len(rows); pct = round(100 * pts / n) if n else 0
    title = next(t for t in SCORE_TITLES if pct >= t[0])
    return {"answered": n, "points": pts, "pct": pct, "title_th": title[1], "title_en": title[2], "rows": rows}


def snapshot_compare(then, now):
    rows = []
    for k, v in then.items():
        if k not in now: continue
        n = now[k]; pct = round(100 * (n - v) / v, 1) if v else 0.0
        rows.append({"key": k, "name_th": SNAPSHOT[k][0], "emoji": SNAPSHOT[k][2], "then": v, "now": n, "change_pct": pct})
    up = [r for r in rows if r["change_pct"] > 0]
    big = max(rows, key=lambda r: r["change_pct"]) if rows else None
    return {"rows": rows, "went_up": len(up), "same": sum(1 for r in rows if r["change_pct"] == 0),
            "biggest_th": f"{big['emoji']} {big['name_th']} {big['then']}→{big['now']} บาท" if big else "",
            "note_th": "ตัวเลขที่คุณจดเอง ใช้ดูเล่นเพื่อความทรงจำ ไม่ใช่ข้อมูลเศรษฐกิจ"}


def postcard_request(hope_tags, style, hope_text="", age=27, year=2027):
    """Build the A2 prompt. Body/health/money words never become a 'transformation' or wealth image."""
    if style not in STYLES: raise ValueError(style)
    flags = ["ai_postcard"]
    claims = claim_kinds(hope_text)
    if claims: flags.append("claim_in_hope")
    tags = [h for h in hope_tags if h in HOPES][:3] or ["friends"]
    scenes = [HOPES[h][3] for h in tags]
    use_selfie = age >= 13
    if not use_selfie: flags.append("kid_no_selfie")
    prompt = (f"A {STYLES[style]} postcard titled 'Hello from {year}'. The person from the reference "
              f"{'selfie' if use_selfie else 'avatar'} (same face, same age, same body) is " + "; then ".join(scenes[:1]) +
              (". Small inset vignettes: " + ", ".join(scenes[1:]) if len(scenes) > 1 else "") +
              ". Warm New-Year evening light, gentle fireworks in the sky, stamp in the corner.")
    return {"style": style, "hopes": tags, "prompt_en": prompt, "use_selfie": use_selfie,
            "negative_en": "ageing, weight change, body reshaping, skin whitening, money, cash, gold, luxury cars, lottery, hospital, text, logos, real celebrities",
            "size": "1080x1350", "label_th": "ภาพจินตนาการจาก AI · ไม่ใช่คำทำนาย", "claims_removed": claims, "flags": flags}


def group_capsule(owner, members, messages, sealed_at):
    """members: list of {id, name_th, age}; messages: {member_id: chars written}. Max 12 people incl. owner."""
    everyone = [owner] + list(members)
    if len(everyone) > 12: raise ValueError("group_full")
    rows, flags = [], []
    for m in everyone:
        kid = m["age"] < 13
        if kid and "kid_no_selfie" not in flags: flags.append("kid_no_selfie")
        rows.append({"member_id": m["id"], "name_th": m["name_th"], "written": m["id"] in messages,
                     "chars": messages.get(m["id"], 0), "needs_guardian": kid})
    waiting = [r["name_th"] for r in rows if not r["written"]]
    return {"members": rows, "count": len(rows), "written": len(rows) - len(waiting), "waiting_th": waiting,
            "seal_at": midnight_of(sealed_at), "invite_code": "FM-" + owner["id"][-4:].upper() + "-27",
            "status": "ready" if not waiting else "collecting", "flags": flags}


def capsule_chain(years):
    """years: sorted list of capsule years written. Consecutive streak + badges."""
    ys = sorted(set(years)); streak = best = 0; prev = None
    for y in ys:
        streak = streak + 1 if prev is not None and y == prev + 1 else 1
        best = max(best, streak); prev = y
    badges = [{"key": k, "name_th": n} for c, k, n in BADGES if len(ys) >= c and (k == "first_capsule" or best >= c)]
    nxt = next(((c, n) for c, k, n in BADGES if best < c), None)
    return {"capsules": len(ys), "streak": streak, "best_streak": best, "badges": badges,
            "next_badge_th": nxt[1] if nxt else None, "to_next": (nxt[0] - best) if nxt else 0}


def reveal(capsule, letter, now, preds, actual, text_match=None, snap_then=None, snap_now=None, early_request_at=None):
    gate = can_open(capsule, now, early_request_at)
    if not gate["open"]:
        return {"opened": False, "gate": gate}
    sc = score_predictions(preds, actual, text_match)
    cmp = snapshot_compare(snap_then or {}, snap_now or {})
    sealed = parse(capsule["sealed_at"])
    return {"opened": True, "gate": gate, "days_waited": (parse(now) - sealed).days, "letter_chars": letter["chars"],
            "read_minutes": letter["read_minutes"], "hopes": [HOPES[h][0] for h in letter["hope_tags"]],
            "questions_th": letter["questions"], "score": sc, "snapshot": cmp,
            "patient_badge": gate["reason"] == "time", "write_back_th": "เขียนตอบตัวเองปีหน้าต่อเลยไหม? ✍️ (เริ่มแคปซูลปี " + str(parse(now).year + 1) + ")"}


def share_card(kind, capsule=None, now=None, score=None, group=None, include_content=False):
    if include_content: raise ValueError("content_in_share")
    if kind == "sealed":
        cd = countdown(now, capsule["open_at"])
        title, sub = "ปิดผนึกแล้ว ⏳ เปิดอีกที 31 ธ.ค. 2570", f"อีก {cd['d']} วัน · คุณเขียนถึงตัวเองปีหน้าหรือยัง?"
    elif kind == "reveal_score":
        title, sub = f"ทายตัวเองถูก {score['pct']}%", score["title_th"]
    elif kind == "group":
        title, sub = f"แคปซูลครอบครัว {group['count']} คน 💌", f"เขียนแล้ว {group['written']}/{group['count']} · ปิดผนึกเที่ยงคืน"
    else:
        raise ValueError(kind)
    return {"kind": kind, "size": "1080x1350", "title_th": title, "sub_th": sub, "content_shown": False, "watermark": "FutureMe · AI วันละแอป"}


def reel_plan(seconds=24, bpm=120):
    if not 15 <= seconds <= 30: raise ValueError("15-30 s")
    t, shots = 0.0, []
    for k, cap, f in REEL_SHOTS:
        end = round(t + seconds * f, 2)
        shots.append({"kind": k, "start": round(t, 2), "end": end, "caption_th": cap}); t = end
    shots[-1]["end"] = float(seconds)
    return {"seconds": seconds, "ratio": "9:16", "bpm": bpm, "shots": shots, "watermark": "FutureMe"}


def quota(used_renders=0, plan="free", capsules=0):
    per = 3 if plan == "free" else 20; cap_max = 1 if plan == "free" else 12
    return {"plan": plan, "renders_per_day": per, "used": used_renders, "left": max(0, per - used_renders),
            "blocked": used_renders >= per, "capsules_per_year": cap_max, "capsule_blocked": capsules >= cap_max}


def privacy_check(flags=(), age=27, sharing=False, include_content=False):
    fl = list(flags)
    if age < 8: fl.append("under_age")
    elif age < 13 and "kid_no_selfie" not in fl: fl.append("kid_no_selfie")
    if sharing and include_content: fl.append("content_in_share")
    lv = "stop" if any(GUARD[f][0] == "stop" for f in fl) else "warn" if any(GUARD[f][0] == "warn" for f in fl) else "ok"
    return {"allowed": lv != "stop", "level": lv, "flags": fl, "messages_th": [GUARD[f][1] for f in fl] or [GUARD[None][1]],
            "share_allowed": lv != "stop" and not include_content}


def safety_guard(flag):
    lv, msg = GUARD[flag]
    return {"flag": flag, "level": lv, "message_th": msg, "block": lv == "stop"}
