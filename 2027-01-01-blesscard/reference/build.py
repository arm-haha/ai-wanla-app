"""Generate ../schemas.json + ../examples.json and validate every example."""
import json, os, jsonschema
from blesscard import *
from fixtures import *

S = "https://json-schema.org/draft/2020-12/schema"
s = {"type": "string"}; b = {"type": "boolean"}; ns = {"type": ["string", "null"]}
num = {"type": "number"}; nn = {"type": "number", "minimum": 0}
i0 = {"type": "integer", "minimum": 0}; i1 = {"type": "integer", "minimum": 1}
ts = {"type": "string", "pattern": "^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}\\+07:00$"}
day = {"type": "string", "pattern": "^[0-9]{4}-[0-9]{2}-[0-9]{2}$"}
md = {"type": "string", "pattern": "^[0-9]{2}-[0-9]{2}$"}
hexc = {"type": "string", "pattern": "^#[0-9A-F]{6}$"}
arr = lambda x, **k: dict({"type": "array", "items": x}, **k)
R = lambda n: {"$ref": "#/$defs/" + n}
sty = {"enum": list(STYLES)}; rel = {"enum": list(RECIPIENTS)}; tone = {"enum": list(TONES)}; theme = {"enum": list(THEMES)}
flags = {"enum": [k for k in GUARD if k]}
lvl = {"enum": ["ok", "warn", "stop"]}
reg = {"enum": ["polite", "formal", "casual"]}


def obj(props, req=None, extra=False):
    return {"type": "object", "required": req if req is not None else list(props), "properties": props, "additionalProperties": extra}


defs = {
    "User": obj({"id": s, "name_th": s, "name_en": s, "age": {"type": "integer", "minimum": 13, "maximum": 120}, "city_th": s, "ending": {"enum": ["ค่ะ", "ครับ"]}}),
    "Style": obj({"key": sty, "name_th": s, "name_en": s, "prompt_en": s, "text_color": hexc, "particle": {"enum": sorted({v[4] for v in STYLES.values()})}}),
    "Recipient": obj({"key": rel, "name_th": s, "name_en": s, "register": reg, "default_tone": tone, "honorific": s}),
    "Theme": obj({"key": theme, "name_th": s, "emoji": s, "wish_th": s, "wish_en": s}),
    "Contact": obj({"id": s, "name": s, "rel": rel, "honorific": s}, req=["id", "name", "rel"]),
    "PhotoMeta": obj({"faces": i0, "kids": i0, "pets": i0, "celebrity": b, "royal_symbol": b, "logo": b}),
    "PhotoCheck": obj({"faces": i0, "kids": i0, "pets": i0, "allowed": b, "flags": arr(flags)}),
    "AiBlessing": obj({"options": arr(obj({"text_th": s, "text_en": s, "themes": arr(s), "emoji": s}, req=["text_th", "themes"]), minItems=1)}),
    "Blessing": obj({"recipient": rel, "tone": tone, "register": reg, "options": arr(obj({"text_th": s, "text_en": s, "themes": arr(theme, maxItems=3),
                    "emoji": s, "cells": i0}), minItems=1, maxItems=3), "flags": arr(flags)}),
    "CardRequest": obj({"style": sty, "size": {"enum": ["1080x1350", "1080x1080", "1080x1920"]}, "use_photo": b, "prompt_en": s, "negative_en": s,
                        "overlay": arr(obj({"slot": {"enum": ["title", "name", "message", "sender"]}, "text": s, "font": s, "size": i1, "color": hexc}), minItems=1),
                        "text_by": {"const": "app_overlay"}, "label_th": s, "flags": arr(flags, minItems=1), "allowed": b}),
    "BatchCards": obj({"style": sty, "count": {"type": "integer", "minimum": 0, "maximum": BATCH_MAX},
                       "cards": arr(obj({"n": i1, "contact_id": s, "display_name": s, "rel": rel, "name_size": i1, "message_th": s, "file": s}), maxItems=BATCH_MAX),
                       "by_rel": {"type": "object", "propertyNames": rel, "additionalProperties": i1}, "sender": s, "zip_name": s, "flags": arr(flags)}),
    "Animation": obj({"style": sty, "seconds": {"type": "integer", "minimum": 3, "maximum": 10}, "fps": i1, "frames": i1, "particle": s, "loop": b,
                      "timeline": arr(obj({"layer": {"enum": ["background", "particles", "title", "name", "message"]}, "start": nn, "end": nn, "effect": s}), minItems=5),
                      "voice": {"oneOf": [{"type": "null"}, obj({"source": {"const": "own_recording"}, "seconds": {"type": "number", "minimum": 0, "maximum": 15}})]},
                      "export": arr({"enum": ["mp4", "gif"]}), "flags": arr(flags)}),
    "Tracker": obj({"total": i0, "sent": i0, "pct": {"type": "integer", "minimum": 0, "maximum": 100},
                    "pending_by_group": {"type": "object", "additionalProperties": arr(s)}, "reply_needed": arr(s), "done": b,
                    "next_reminder": {"oneOf": [{"type": "null"}, ts]}, "badge_th": s}),
    "ReplyOptions": obj({"register": {"enum": ["formal", "casual"]}, "replies": arr(s, minItems=3, maxItems=3)}),
    "DailyCard": obj({"date": day, "weekday_th": s, "color_th": s, "hex": hexc, "flower_th": s, "flower_en": s, "title_th": s, "wish_th": s,
                      "prompt_en": s, "big_text": b}),
    "Occasion": obj({"date": day, "key": {"enum": sorted({o[1] for o in OCCASIONS} | {"birthday"})}, "name_th": s, "emoji": s, "days_left": i0, "remind_at": ts}),
    "Birthday": obj({"name": s, "birthday": md}),
    "GroupCard": obj({"photos": {"type": "integer", "minimum": 1, "maximum": GROUP_MAX_PHOTOS}, "grid": arr(i1, minItems=2, maxItems=2), "signers": arr(s),
                      "signature_th": s, "size": {"const": "1080x1350"}}),
    "ShareCard": obj({"size": {"const": "1080x1350"}, "title_th": s, "sub_th": s, "shows_names": {"const": False}, "watermark": s}),
    "ReelPlan": obj({"seconds": {"type": "integer", "minimum": 15, "maximum": 30}, "ratio": {"const": "9:16"}, "bpm": i1,
                     "shots": arr(obj({"kind": {"enum": [k for k, _, _ in REEL_SHOTS]}, "start": nn, "end": num, "caption_th": s}), minItems=3), "watermark": s}),
    "Quota": obj({"plan": {"enum": ["free", "plus"]}, "ai_cards_per_day": i1, "used": i0, "left": i0, "blocked": b, "theme_cards_unlimited": b,
                  "flag": {"enum": ["daily_quota", None]}}),
    "PrivacyCheck": obj({"allowed": b, "level": lvl, "flags": arr(flags), "messages_th": arr(s, minItems=1)}),
    "SafetyGuard": obj({"flag": ns, "level": lvl, "message_th": s, "block": b}),
}
schema = {"$schema": S, "$id": "https://github.com/arm-haha/ai-wanla-app/2027-01-01-blesscard/schemas.json", "title": "BlessCard", "$defs": defs}
ref = lambda n: {"$schema": S, "$defs": defs, "$ref": "#/$defs/" + n}

ex = []
add = lambda dd, v, note="": ex.append({"def": dd, "note": note, "value": v})
add("User", USER, "hero")
for k, v in STYLES.items(): add("Style", {"key": k, "name_th": v[0], "name_en": v[1], "prompt_en": v[2], "text_color": v[3], "particle": v[4]}, k)
for k, v in RECIPIENTS.items(): add("Recipient", {"key": k, "name_th": v[0], "name_en": v[1], "register": v[2], "default_tone": v[3], "honorific": v[4]}, k)
for k, v in THEMES.items(): add("Theme", {"key": k, "name_th": v[0], "emoji": v[1], "wish_th": v[2], "wish_en": v[3]}, k)
for c in CONTACTS[:6] + [CONTACTS[13], CONTACTS[22]]: add("Contact", c, c["id"])
for n, p in (("family", PHOTO_FAMILY), ("selfie", PHOTO_SELFIE), ("celebrity", PHOTO_CELEB), ("logo", PHOTO_LOGO)):
    add("PhotoMeta", p, n); add("PhotoCheck", photo_check(p), n)
add("PhotoCheck", photo_check(PHOTO_FAMILY, consent_others=True), "family consented"); add("PhotoCheck", photo_check(None), "no photo")
AIS = (("parent", AI_PARENT, "parent", None), ("boss", AI_BOSS, "boss", None), ("friend", AI_FRIEND, "friend", None),
       ("chain", AI_CHAIN, "relative", None), ("long", AI_LONG, "friend", "short"))
for n, a, r, t in AIS: add("AiBlessing", a, n)
BL = {}
for n, a, r, t in AIS: BL[n] = build_blessing(a, r, t); add("Blessing", BL[n], n)
add("Blessing", build_blessing(AI_BOSS, "boss", sender_ending="ครับ"), "boss, male sender")
for r, t, th, nm in (("parent", "heartfelt", ["health", "family"], "คุณแม่จันทร์"), ("customer", "formal", [], "ทีมร้านกาแฟบ้านสวน"),
                     ("friend", "funny", ["travel", "love"], "จอย"), ("colleague", "short", ["work"], "")):
    add("Blessing", fallback_blessing(r, t, th, nm), "fallback " + r)
hero = BL["parent"]["options"][0]["text_th"]
add("CardRequest", card_request("gold_lucky", PHOTO_FAMILY, "คุณแม่จันทร์", hero, sender="มายด์"), "hero gold family")
for st in ("thai_flower", "fireworks", "cartoon3d", "little_goat"):
    add("CardRequest", card_request(st, PHOTO_SELFIE, "พี่เอก", BL["boss"]["options"][0]["text_th"], "1080x1080"), st)
add("CardRequest", card_request("minimal_white", None, "", "สวัสดีปีใหม่ 2570 ขอให้มีความสุขทุกวันค่ะ", "1080x1920"), "no photo story")
add("CardRequest", card_request("pop_art", PHOTO_CELEB, "จอย", "สวัสดีปีใหม่"), "celebrity blocked")
add("CardRequest", card_request("watercolor", PHOTO_LOGO, "คุณสมศักดิ์ศรีวิไลวรรณประเสริฐกุลชัย", "ก" * 120), "long name + logo")
BATCH = batch_cards(CONTACTS, "gold_lucky", {"parent": BL["parent"], "boss": BL["boss"], "friend": BL["friend"]}, "มายด์")
add("BatchCards", BATCH, "hero 25 names")
add("BatchCards", batch_cards([{"id": "a", "name": "จอย", "rel": "friend"}, {"id": "b", "name": "จอย 🎉", "rel": "friend"}], "pop_art", {}), "duplicate")
add("BatchCards", batch_cards([{"id": str(i), "name": f"เพื่อน{i}", "rel": "friend"} for i in range(60)], "cartoon3d", {}), "over 50")
add("BatchCards", batch_cards([], "fireworks", {}), "empty")
add("Animation", animate_plan("fireworks"), "fireworks 6s")
add("Animation", animate_plan("thai_flower", 8, {"source": "own_recording", "seconds": 12}), "own voice")
add("Animation", animate_plan("gold_lucky", 6, {"source": "clone_of_mom", "seconds": 10}), "voice clone blocked")
add("Animation", animate_plan("little_goat", 4), "4s")
TR = tracker(CONTACTS, SENT, RECEIVED, NOW); add("Tracker", TR, "hero 18/25")
add("Tracker", tracker(CONTACTS, {c["id"] for c in CONTACTS}, set(), NOW), "done")
add("Tracker", tracker(CONTACTS, SENT, set(), "2027-01-01T09:30+07:00"), "after 8:00")
add("Tracker", tracker([], set(), set(), NOW), "empty")
add("ReplyOptions", reply_options(INCOMING_FORMAL, "friend"), "formal incoming"); add("ReplyOptions", reply_options(INCOMING_CASUAL, "friend"), "casual")
add("ReplyOptions", reply_options("แฮปปี้นิวเยียร์", "boss"), "boss")
for i in range(7):
    dd = f"2027-01-0{i + 1}"; add("DailyCard", daily_card(dd), dd)
for o in next_occasions(TODAY, BIRTHDAYS, 10): add("Occasion", o, o["key"] + " " + o["date"])
for o in next_occasions("2027-12-27", BIRTHDAYS, 3): add("Occasion", o, "rollover " + o["date"])
for x in BIRTHDAYS: add("Birthday", x, x["name"])
add("GroupCard", group_card(["a", "b", "c", "d"], ["มายด์", "ภูมิ", " ", "แม่จันทร์"]), "4 photos")
add("GroupCard", group_card(["a"], [], "ครอบครัวใจดี"), "family name")
add("GroupCard", group_card(list("abcdef"), ["ทีมบัญชี"]), "6 photos")
add("ShareCard", share_card(BATCH, TR), "hero")
for sec in (15, 20, 24, 30): add("ReelPlan", reel_plan(sec), str(sec))
for a in ((0,), (3,), (10,), (10, "plus"), (100, "plus")): add("Quota", quota(*a), str(a))
for fl in ([], ["ai_image"], ["ai_image", "kid_in_photo"], ["others_consent", "celebrity_or_royal"], ["chain_letter"], ["daily_quota"]):
    add("PrivacyCheck", privacy_check(fl), ",".join(fl) or "none")
for f in GUARD: add("SafetyGuard", safety_guard(f), str(f))

for x in ex: jsonschema.validate(x["value"], ref(x["def"]))
dd = os.path.dirname(os.path.abspath(__file__)) + "/.."
json.dump(schema, open(dd + "/schemas.json", "w"), ensure_ascii=False, indent=1)
json.dump({"examples": ex}, open(dd + "/examples.json", "w"), ensure_ascii=False, indent=1)
print(len(defs), "defs,", len(ex), "examples, all valid")
