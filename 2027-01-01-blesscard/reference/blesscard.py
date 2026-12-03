"""BlessCard — deterministic reference logic (รูปเดียว ได้การ์ดสวัสดีปีใหม่ ใส่ชื่อทุกคน ส่งไลน์ได้เลย).

AI only does three things: (A0) read a photo and return a small JSON of what is in it (faces, kids, pets, any
celebrity / royal symbol / logo), (A1) write short Thai + English New Year blessings for a given recipient type and
tone, using ONLY the personal details the user typed, and (A2) restyle the photo into greeting-card art (same faces,
no text — Thai text from image models comes out garbled). Everything else — Thai text overlay and name fitting,
politeness rules per recipient, slang / chain-letter / guarantee checks, batch cards for up to 50 names, the 6-second
animated loop plan, the send tracker, reply suggestions, weekday morning cards, the occasions calendar, group cards,
share card, Reel plan, quota and safety flags — is plain code: same input → same output.
"""
import datetime as _dt
import re
import unicodedata

TZ = _dt.timezone(_dt.timedelta(hours=7))   # Asia/Bangkok (ICT)
YEAR_CE = 2027
YEAR_BE = YEAR_CE + 543

# card styles: key → (name_th, name_en, A2 style prompt, overlay text colour hex, particle for the animated loop)
STYLES = {
    "gold_lucky": ("ทองมงคล", "Lucky gold", "elegant red-and-gold Thai New Year greeting card, gold foil sparkles, soft bokeh", "#FFD36B", "gold_sparkle"),
    "thai_flower": ("ดอกไม้ไทยพาสเทล", "Thai pastel flowers", "pastel jasmine, marigold and orchid garlands framing the photo, airy watercolour", "#7A2E4A", "petals"),
    "fireworks": ("พลุกลางคืน", "Night fireworks", "deep navy night sky full of colourful fireworks over a river city skyline, festive glow", "#FFFFFF", "fireworks"),
    "cartoon3d": ("การ์ตูน 3D", "3D cartoon", "cute glossy 3D animated-film style characters, party hats and confetti", "#FFFFFF", "confetti"),
    "watercolor": ("สีน้ำอบอุ่น", "Warm watercolour", "soft warm watercolour painting, hand-drawn paper texture, gentle light", "#5B3A29", "petals"),
    "pop_art": ("ป๊อปอาร์ตสดใส", "Bright pop art", "bold comic pop-art halftone, bright pink yellow and cyan, fun stickers", "#1B1B1B", "confetti"),
    "little_goat": ("แพะน้อยปีมะแม", "Little goat", "kawaii little goat mascot in a red scarf joining the group, lanterns and clouds", "#B3123A", "lanterns"),
    "minimal_white": ("มินิมอลขาวทอง", "Minimal white-gold", "clean minimal white card, thin gold line art, lots of empty space, editorial", "#B08A3E", "gold_sparkle"),
}
# recipient types: key → (name_th, name_en, register, default_tone, default honorific prefix)
RECIPIENTS = {
    "parent": ("พ่อแม่", "Parents", "polite", "heartfelt", "คุณ"),
    "grandparent": ("ปู่ย่าตายาย", "Grandparents", "polite", "heartfelt", "คุณ"),
    "relative": ("ญาติผู้ใหญ่", "Elder relatives", "polite", "heartfelt", "คุณ"),
    "boss": ("หัวหน้า/ผู้ใหญ่ที่ทำงาน", "Boss / senior", "formal", "formal", "คุณ"),
    "customer": ("ลูกค้า", "Customers", "formal", "formal", "คุณ"),
    "teacher": ("ครู/อาจารย์", "Teachers", "formal", "heartfelt", "อาจารย์"),
    "colleague": ("เพื่อนร่วมงาน", "Colleagues", "polite", "short", "คุณ"),
    "team": ("ลูกน้อง/ทีม", "Team", "polite", "funny", "น้อง"),
    "friend": ("เพื่อน", "Friends", "casual", "funny", ""),
    "partner": ("แฟน", "Partner", "casual", "heartfelt", ""),
}
TONES = {"heartfelt": ("ซึ้ง อบอุ่น", "Heartfelt", 220), "funny": ("ขำ ๆ น่ารัก", "Funny", 200),
         "formal": ("สุภาพทางการ", "Formal", 220), "short": ("สั้นกระชับ", "Short", 70)}
# wish themes: key → (name_th, emoji, Thai wish phrase, English phrase) for the offline fallback
THEMES = {
    "health": ("สุขภาพ", "💪", "สุขภาพแข็งแรง", "good health"),
    "happy": ("ความสุข", "😊", "มีความสุขทุกวัน", "happiness every day"),
    "work": ("งาน", "💼", "งานราบรื่น", "smooth work"),
    "money": ("การเงิน", "💰", "การเงินคล่องมือ", "easy finances"),
    "family": ("ครอบครัว", "🏡", "ครอบครัวอบอุ่น", "a warm family"),
    "travel": ("เที่ยว", "🧳", "ได้เที่ยวที่อยากไป", "the trips you dream of"),
    "love": ("ความรัก", "💞", "ความรักสดใส", "bright love"),
    "study": ("การเรียน", "📚", "เรียนเก่งสอบผ่าน", "passing every exam"),
}
# traditional Thai weekday colours (Monday = 0) → (day_th, colour_th, hex, flower_th, flower_en, colour_en)
WEEKDAY = (("จันทร์", "เหลือง", "#F7C948", "ดาวเรือง", "marigold", "yellow"), ("อังคาร", "ชมพู", "#F48FB1", "กุหลาบชมพู", "pink rose", "pink"),
           ("พุธ", "เขียว", "#5DBB63", "มะลิกับใบเตย", "jasmine & pandan", "green"), ("พฤหัสบดี", "ส้ม", "#FF9F43", "บานชื่นส้ม", "orange zinnia", "orange"),
           ("ศุกร์", "ฟ้า", "#6EC6FF", "อัญชัน", "butterfly pea", "light blue"), ("เสาร์", "ม่วง", "#9B6BDF", "กล้วยไม้ม่วง", "purple orchid", "purple"),
           ("อาทิตย์", "แดง", "#E53945", "กุหลาบแดง", "red rose", "red"))
# fixed / published occasions for 2027 (lunar-calendar ones must be re-checked against the official calendar each year)
OCCASIONS = (("2027-01-01", "new_year", "สวัสดีปีใหม่ 2570", "🎆"), ("2027-01-09", "children", "วันเด็กแห่งชาติ", "🧒"),
             ("2027-01-16", "teacher", "วันครู", "🍎"), ("2027-02-06", "chinese_new_year", "ตรุษจีน", "🧧"),
             ("2027-02-14", "valentine", "วันวาเลนไทน์", "💘"), ("2027-04-13", "songkran", "สงกรานต์", "💦"),
             ("2027-08-12", "mother", "วันแม่", "🌼"), ("2027-12-05", "father", "วันพ่อ", "💛"),
             ("2027-12-25", "christmas", "คริสต์มาส", "🎄"), ("2028-01-01", "new_year", "สวัสดีปีใหม่ 2571", "🎆"))
SLANG = ("555", "มึง", "กู", "แก", "เว้ย", "วะ", "จุ้บ", "ตะมุตะมิ", "ปังปุริเย่", "แม่ง", "เด้อ")
CHAIN = ("ส่งต่อ", "แชร์ต่อ", "ภายใน 9 นาที", "ไม่ส่งจะ", "ห้ามหยุดที่คุณ", "forward this", "send to 10")
GUARANTEE = ("ถูกหวยแน่นอน", "รวยแน่นอน", "รับรองรวย", "หายป่วยแน่นอน", "100%", "เลขเด็ด", "guaranteed")
BATCH_MAX = 50
GROUP_MAX_PHOTOS = 6
REEL_SHOTS = (("hook", "ปีใหม่ต้องส่งการ์ดให้ 25 คน ทำไงดี?", .12), ("build", "สร้างแอปด้วย AI จากแพ็กนี้", .1),
              ("photo", "อัปรูปครอบครัว 1 รูป", .12), ("style", "เลือกสไตล์ ทอง / ดอกไม้ / พลุ / 3D ✨", .2),
              ("batch", "ใส่ชื่อ 25 คน ได้ 25 การ์ด คำอวยพรไม่ซ้ำ", .2), ("send", "ส่งไลน์ ติ๊กครบ 25/25 🎉", .14),
              ("cta", "คอมเมนต์ BLESS รับแพ็กฟรี", .12))
GUARD = {
    None: ("ok", "พร้อมส่งการ์ด"),
    "ai_image": ("ok", "ภาพการ์ดสร้าง/ตกแต่งด้วย AI จากรูปของคุณ"),
    "others_consent": ("warn", "รูปมีคนอื่นด้วย ส่งเฉพาะคนที่ยินดี และอย่าโพสต์สาธารณะถ้าเขาไม่สะดวก"),
    "kid_in_photo": ("warn", "มีเด็กในรูป ส่งเฉพาะครอบครัว/คนใกล้ชิด และไม่ใส่ชื่อจริงนามสกุลหรือโรงเรียนบนการ์ด"),
    "celebrity_or_royal": ("stop", "ไม่ทำการ์ดจากรูปคนดัง นักการเมือง หรือภาพ/สัญลักษณ์ที่เกี่ยวกับสถาบัน ใช้รูปของคุณเองหรือธีมไม่มีรูปแทน"),
    "logo_in_photo": ("warn", "มีโลโก้/แบรนด์ในรูป แนะนำครอปออกก่อนทำการ์ดแจก"),
    "slang_to_elder": ("warn", "คำนี้อาจไม่เหมาะกับผู้ใหญ่ เราปรับเป็นคำสุภาพให้แล้ว"),
    "chain_letter": ("stop", "ไม่ทำข้อความลูกโซ่แบบ 'ส่งต่อแล้วจะโชคดี' ตัดส่วนนั้นออกแล้ว"),
    "guarantee_claim": ("warn", "คำอวยพรเป็นคำอวยพร ไม่รับประกันโชค หวย หรือผลสุขภาพ เราปรับคำให้แล้ว"),
    "too_long": ("warn", "คำอวยพรยาวเกินการ์ด ตัดให้พอดีแล้ว"),
    "name_too_long": ("warn", "ชื่อยาวมาก ย่อขนาดตัวอักษรให้พอดีการ์ดแล้ว"),
    "batch_full": ("stop", "ทำการ์ดใส่ชื่อได้ครั้งละไม่เกิน 50 คน"),
    "duplicate_name": ("warn", "มีชื่อซ้ำ รวมเหลือใบเดียวแล้ว"),
    "voice_clone": ("stop", "ใช้ได้แค่เสียงที่อัดเองหรือเสียงอ่านมาตรฐาน ไม่เลียนเสียงคนอื่น"),
    "daily_quota": ("stop", "วันนี้ใช้ภาพ AI ครบโควตาแล้ว พรุ่งนี้มาใหม่ หรือใช้ธีมไม่มีรูปได้ไม่จำกัด"),
    "no_photo": ("ok", "ไม่มีรูปก็ได้ ใช้ภาพธีมสวย ๆ แทน"),
}


def parse(ts):
    d = _dt.datetime.fromisoformat(ts)
    return d if d.tzinfo else d.replace(tzinfo=TZ)


def iso(d):
    return d.astimezone(TZ).isoformat(timespec="minutes")


def thai_len(text):
    """Display width in 'cells': Thai above/below vowels and tone marks (Mn) take no horizontal space."""
    return sum(1 for ch in text if unicodedata.category(ch) != "Mn")


def norm_name(name):
    name = re.sub(r"\s+", " ", re.sub(r"[\U0001F000-\U0001FAFF\u2600-\u27BF]", "", name)).strip()
    return name


def display_name(name, rel, honorific=None):
    """'จันทร์' + parent → 'คุณจันทร์'; keeps a prefix the user already typed (คุณแม่, พี่, น้อง, ป้า …)."""
    n = norm_name(name)
    if not n: return ""
    if re.match(r"^(คุณ|พี่|น้อง|ป้า|ลุง|น้า|อา|ยาย|ตา|ปู่|ย่า|อาจารย์|ครู|แม่|พ่อ|เฮีย|เจ๊|ดร\.)", n): return n
    pre = RECIPIENTS[rel][4] if honorific is None else honorific
    return pre + n


def fit_name(name, box_cells=14, base=96, min_size=44):
    """Font size so the name fits one line on the card. Returns (size, flagged_too_long)."""
    n = max(1, thai_len(name))
    size = base if n <= box_cells else max(min_size, int(base * box_cells / n))
    return size, n > box_cells * 1.5          # shrunk a lot → tell the user


def _clean(text, rel, ending):
    flags = []
    t = text
    if RECIPIENTS[rel][2] in ("polite", "formal"):
        hit = [w for w in SLANG if re.search(r"(?<![ก-๙])" + re.escape(w) + r"(?![ก-๙])", t) or (w == "555" and w in t)]
        if hit:
            flags.append("slang_to_elder")
            for w in hit: t = t.replace(w, "")
        t = re.sub(r"\s+", " ", t).strip()
        if ending and not re.search(r"(ครับ|ค่ะ|คะ|จ้ะ|จ้า)\W*$", t):
            m = re.search(r"[\s!?.~…\u2600-\u27BF\U0001F000-\U0001FAFF\uFE0F\u200D]*$", t)   # keep trailing emoji after the ending
            t = t[:m.start()] + (" " if t[:m.start()].endswith("ๆ") else "") + ending + (" " + t[m.start():].strip() if t[m.start():].strip() else "")
    if any(w.lower() in t.lower() for w in CHAIN):
        flags.append("chain_letter")
        t = re.split("|".join(re.escape(w) for w in CHAIN), t, flags=re.I)[0].strip()
    if any(w.lower() in t.lower() for w in GUARANTEE):
        flags.append("guarantee_claim")
        for w in GUARANTEE: t = re.sub(re.escape(w), {"ถูกหวยแน่นอน": "มีโชคดีเข้ามา", "รวยแน่นอน": "การเงินคล่องมือ", "รับรองรวย": "การเงินคล่องมือ",
                                                    "หายป่วยแน่นอน": "สุขภาพแข็งแรงขึ้น"}.get(w, ""), t, flags=re.I)
        t = re.sub(r"\s+", " ", t).strip()
    return t, flags


def build_blessing(ai, rel, tone=None, sender_ending="ค่ะ"):
    """Validate + clean A1 output (AiBlessing) into a Blessing: politeness, slang, chain-letter and guarantee checks, length cap."""
    tone = tone or RECIPIENTS[rel][3]
    cap = TONES[tone][2]
    opts, flags = [], []
    for o in ai["options"][:3]:
        t, f = _clean(o["text_th"], rel, sender_ending)
        if thai_len(t) > cap:
            f.append("too_long"); t = t[:cap].rstrip() + "…"
        for x in f:
            if x not in flags: flags.append(x)
        opts.append({"text_th": t, "text_en": o.get("text_en", ""), "themes": [k for k in o.get("themes", []) if k in THEMES][:3],
                     "emoji": o.get("emoji", "✨"), "cells": thai_len(t)})
    return {"recipient": rel, "tone": tone, "register": RECIPIENTS[rel][2], "options": opts, "flags": flags}


def fallback_blessing(rel, tone, themes, name="", sender_ending="ค่ะ"):
    """Offline template when the AI is unavailable — still personal (name + chosen themes), never generic chain text."""
    themes = [k for k in themes if k in THEMES][:3] or ["health", "happy"]
    wish = " ".join(THEMES[k][2] for k in themes)
    emo = "".join(THEMES[k][1] for k in themes)
    reg = RECIPIENTS[rel][2]
    if tone == "short":
        t = f"สวัสดีปีใหม่ {YEAR_BE} ขอให้{wish} {emo}"
    elif reg == "formal":
        t = f"สวัสดีปีใหม่ {YEAR_BE} ขอให้{name}{wish} ขอบคุณที่ดูแลกันตลอดปีที่ผ่านมา"
    elif reg == "polite":
        t = f"สวัสดีปีใหม่ {YEAR_BE} ขอให้{name}{wish} อยู่เป็นร่มโพธิ์ร่มไทรให้ลูกหลานไปนาน ๆ {emo}"
    else:
        t = f"Happy New Year {YEAR_BE}! ขอให้{name or 'แก'}{wish} ปีนี้ไปเที่ยวด้วยกันอีกนะ {emo}"
    ai = {"options": [{"text_th": t, "text_en": f"Happy New Year {YEAR_CE}! Wishing you " + " and ".join(THEMES[k][3] for k in themes) + ".",
                       "themes": themes, "emoji": emo}]}
    return build_blessing(ai, rel, tone, sender_ending)


def photo_check(meta, consent_others=False):
    """A0 vision JSON → privacy flags. Celebrity / politician / royal portrait or symbol = stop."""
    if meta is None: return {"faces": 0, "kids": 0, "pets": 0, "allowed": True, "flags": ["no_photo"]}
    flags = []
    if meta.get("celebrity") or meta.get("royal_symbol"): flags.append("celebrity_or_royal")
    if meta.get("faces", 0) > 1 and not consent_others: flags.append("others_consent")
    if meta.get("kids", 0) > 0: flags.append("kid_in_photo")
    if meta.get("logo"): flags.append("logo_in_photo")
    return {"faces": meta.get("faces", 0), "kids": meta.get("kids", 0), "pets": meta.get("pets", 0),
            "allowed": "celebrity_or_royal" not in flags, "flags": flags}


def card_request(style, photo, name_disp, blessing_th, size="1080x1350", sender=""):
    """A2 image prompt (art only, NO text) + the overlay text the app draws itself with Thai fonts."""
    if style not in STYLES: raise ValueError(style)
    s = STYLES[style]
    pc = photo_check(photo)
    has_photo = photo is not None and pc["allowed"]
    prompt = (f"Turn this photo into a {s[2]}. Keep every person's and pet's exact face, age, skin tone and body shape. "
              "Leave a clear empty band at the top for a title and at the bottom for a message. Do not draw any text or letters."
              if has_photo else f"A {s[2]}, no people, leave clear empty bands at top and bottom for text, no letters.")
    neg = "text, letters, watermark, logos, distorted faces, extra fingers, changed body shape, skin whitening, money, lottery tickets, flags, royal symbols"
    nsize, nflag = fit_name(name_disp) if name_disp else (0, False)
    flags = ["ai_image"] + pc["flags"] + (["name_too_long"] if nflag else [])
    overlay = [{"slot": "title", "text": f"สวัสดีปีใหม่ {YEAR_BE}", "font": "Kanit-Bold", "size": 88, "color": s[3]},
               {"slot": "name", "text": name_disp, "font": "Kanit-SemiBold", "size": nsize, "color": s[3]},
               {"slot": "message", "text": blessing_th, "font": "Sarabun-Medium", "size": 40 if thai_len(blessing_th) <= 90 else 32, "color": s[3]},
               {"slot": "sender", "text": ("จาก " + sender) if sender else "", "font": "Sarabun-Regular", "size": 30, "color": s[3]}]
    return {"style": style, "size": size, "use_photo": has_photo, "prompt_en": prompt, "negative_en": neg,
            "overlay": [o for o in overlay if o["text"]], "text_by": "app_overlay", "label_th": "ตกแต่งภาพด้วย AI",
            "flags": flags, "allowed": pc["allowed"]}


def batch_cards(contacts, style, blessings_by_rel, sender=""):
    """Up to 50 names → one card each. Dedupe by display name, pick the blessing for the contact's relationship."""
    flags, seen, cards = [], set(), []
    if len(contacts) > BATCH_MAX: flags.append("batch_full"); contacts = contacts[:BATCH_MAX]
    for c in contacts:
        dn = display_name(c["name"], c["rel"], c.get("honorific"))
        if not dn: continue
        if dn in seen:
            if "duplicate_name" not in flags: flags.append("duplicate_name")
            continue
        seen.add(dn)
        b = blessings_by_rel.get(c["rel"]) or fallback_blessing(c["rel"], RECIPIENTS[c["rel"]][3], ["health", "happy"])
        pick = b["options"][len(cards) % len(b["options"])]["text_th"]
        size, long_ = fit_name(dn)
        if long_ and "name_too_long" not in flags: flags.append("name_too_long")
        cards.append({"n": len(cards) + 1, "contact_id": c["id"], "display_name": dn, "rel": c["rel"], "name_size": size,
                      "message_th": pick, "file": f"{len(cards) + 1:02d}_{dn}.png"})
    groups = {}
    for c in cards: groups[c["rel"]] = groups.get(c["rel"], 0) + 1
    return {"style": style, "count": len(cards), "cards": cards, "by_rel": groups, "sender": sender,
            "zip_name": f"blesscard_{YEAR_BE}_{len(cards)}cards.zip", "flags": flags}


def animate_plan(style, seconds=6, voice=None):
    """6-second looping card: background push-in, particles, title/name/message reveal. Voice = own recording only."""
    if not 3 <= seconds <= 10: raise ValueError("loop must be 3–10 s")
    flags = []
    v = None
    if voice:
        if voice.get("source") != "own_recording": flags.append("voice_clone")
        else: v = {"source": "own_recording", "seconds": min(15, voice.get("seconds", 0))}
    t = seconds
    return {"style": style, "seconds": seconds, "fps": 30, "frames": seconds * 30, "particle": STYLES[style][4], "loop": True,
            "timeline": [{"layer": "background", "start": 0, "end": t, "effect": "slow_push_in"},
                         {"layer": "particles", "start": 0, "end": t, "effect": STYLES[style][4]},
                         {"layer": "title", "start": round(t * .1, 2), "end": t, "effect": "pop_in"},
                         {"layer": "name", "start": round(t * .3, 2), "end": t, "effect": "type_on"},
                         {"layer": "message", "start": round(t * .5, 2), "end": t, "effect": "fade_up"}],
            "voice": v, "export": ["mp4", "gif"], "flags": flags}


def tracker(contacts, sent, received, now):
    """Who still needs a card. sent/received = sets of contact ids. Reply-needed = greeted me but I haven't sent."""
    n = parse(now)
    total = len(contacts)
    pend = [c for c in contacts if c["id"] not in sent]
    reply = [c["name"] for c in contacts if c["id"] in received and c["id"] not in sent]
    by = {}
    for c in pend: by.setdefault(RECIPIENTS[c["rel"]][0], []).append(c["name"])
    nxt = n.replace(hour=8, minute=0, second=0, microsecond=0)
    if nxt <= n: nxt += _dt.timedelta(days=1)
    pct = round(100 * (total - len(pend)) / total) if total else 0
    return {"total": total, "sent": total - len(pend), "pct": pct, "pending_by_group": by, "reply_needed": reply,
            "done": not pend, "next_reminder": None if not pend else iso(nxt),
            "badge_th": "ส่งครบทุกคนแล้ว 🎉" if not pend else f"ส่งแล้ว {total - len(pend)}/{total}"}


FORMAL_HINTS = ("ขอให้", "จงประสบ", "ประสบความสำเร็จ", "ครับ", "ค่ะ", "สิ่งศักดิ์สิทธิ์", "ขอบพระคุณ")


def reply_options(incoming, rel):
    """3 quick replies matching the sender's register. Deterministic fallback for A3."""
    formal = sum(1 for w in FORMAL_HINTS if w in incoming) >= 2 or RECIPIENTS[rel][2] == "formal"
    if formal:
        r = ["ขอบพระคุณมากค่ะ ขอให้ปีใหม่นี้มีความสุข สุขภาพแข็งแรง และสมหวังทุกประการเช่นกันนะคะ 🙏",
             "ขอบคุณสำหรับคำอวยพรค่ะ ขอให้ปี 2570 เป็นปีที่ดีของคุณและครอบครัวค่ะ ✨",
             "ขอบคุณค่ะ 🙏 สวัสดีปีใหม่ค่ะ"]
    else:
        r = ["ขอบคุณน้าา 🥰 ปีนี้ขอให้เธอปังทุกเรื่องเหมือนกันนะ 🎉",
             "Happy New Year! ขอให้เที่ยวเยอะ กินอร่อย ไม่ป่วยเลยทั้งปี ✨",
             "ขอบคุณจ้า 🎆 ปีนี้นัดเจอกันให้ได้นะ!"]
    return {"register": "formal" if formal else "casual", "replies": r}


def daily_card(date):
    """Morning greeting in the weekday's traditional colour (สวัสดีวันศุกร์ + อัญชัน สีฟ้า) — big-text, elder friendly."""
    d = _dt.date.fromisoformat(date)
    day, col, hx, fl, fl_en, col_en = WEEKDAY[d.weekday()]
    return {"date": date, "weekday_th": day, "color_th": col, "hex": hx, "flower_th": fl, "flower_en": fl_en,
            "title_th": f"สวัสดีวัน{day}", "wish_th": f"ขอให้วันนี้สดใสเหมือนดอก{fl} 🌸",
            "prompt_en": f"close-up of fresh {fl_en} flowers, soft morning light, {col_en} colour theme, no text", "big_text": True}


def next_occasions(today, birthdays=(), n=5):
    """Upcoming greeting days (fixed list + contacts' birthdays MM-DD), soonest first, with a reminder the day before 19:00."""
    t = _dt.date.fromisoformat(today)
    items = [(_dt.date.fromisoformat(d), k, th, e) for d, k, th, e in OCCASIONS]
    for b in birthdays:
        m, dd = map(int, b["birthday"].split("-"))
        x = _dt.date(t.year, m, dd)
        if x < t: x = _dt.date(t.year + 1, m, dd)
        items.append((x, "birthday", f"วันเกิด{b['name']}", "🎂"))
    items = sorted([i for i in items if i[0] >= t], key=lambda i: (i[0], i[1]))[:n]
    return [{"date": d.isoformat(), "key": k, "name_th": th, "emoji": e, "days_left": (d - t).days,
             "remind_at": iso(_dt.datetime(d.year, d.month, d.day, 19, 0, tzinfo=TZ) - _dt.timedelta(days=1))} for d, k, th, e in items]


def group_card(photos, signers, family_name=""):
    """Card 'from all of us': 1–6 photos in a grid + everyone's names as signatures."""
    k = len(photos)
    if not 1 <= k <= GROUP_MAX_PHOTOS: raise ValueError("1–6 photos")
    grid = {1: (1, 1), 2: (1, 2), 3: (1, 3), 4: (2, 2), 5: (2, 3), 6: (2, 3)}[k]
    names = [norm_name(s) for s in signers if norm_name(s)]
    sig = ("จาก " + family_name) if family_name else ("จาก " + " · ".join(names))
    return {"photos": k, "grid": list(grid), "signers": names, "signature_th": sig, "size": "1080x1350"}


def share_card(batch, tr):
    return {"size": "1080x1350", "title_th": f"ปีนี้ส่งการ์ดปีใหม่ {tr['sent']} ใบ 💌", "sub_th": f"{batch['count']} ชื่อ · ไม่ซ้ำสักใบ",
            "shows_names": False, "watermark": "AI วันละแอป · BlessCard"}


def reel_plan(seconds=24):
    if not 15 <= seconds <= 30: raise ValueError("15–30 s")
    t, out = 0.0, []
    for k, cap, f in REEL_SHOTS:
        e = round(t + seconds * f, 2); out.append({"kind": k, "start": round(t, 2), "end": e, "caption_th": cap}); t = e
    out[-1]["end"] = float(seconds)
    return {"seconds": seconds, "ratio": "9:16", "bpm": 118, "shots": out, "watermark": "AI วันละแอป"}


def quota(used, plan="free"):
    per = {"free": 10, "plus": 100}[plan]
    return {"plan": plan, "ai_cards_per_day": per, "used": used, "left": max(0, per - used), "blocked": used >= per,
            "theme_cards_unlimited": True, "flag": "daily_quota" if used >= per else None}


def privacy_check(flags):
    lv = "ok"
    for f in flags:
        l = GUARD[f][0]
        if l == "stop": lv = "stop"
        elif l == "warn" and lv == "ok": lv = "warn"
    msgs = [GUARD[f][1] for f in flags] or [GUARD[None][1]]
    return {"allowed": lv != "stop", "level": lv, "flags": list(flags), "messages_th": msgs}


def safety_guard(flag):
    lv, msg = GUARD[flag]
    return {"flag": flag, "level": lv, "message_th": msg, "block": lv == "stop"}
