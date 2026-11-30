"""Generate ../schemas.json + ../examples.json and validate every example."""
import json, os, jsonschema
from recapme import *
from fixtures import *

S = "https://json-schema.org/draft/2020-12/schema"
s = {"type": "string"}; b = {"type": "boolean"}; ns = {"type": ["string", "null"]}
u = {"type": "number", "minimum": 0, "maximum": 1}; num = {"type": "number"}; nn = {"type": "number", "minimum": 0}
i0 = {"type": "integer", "minimum": 0}; i1 = {"type": "integer", "minimum": 1}; it = {"type": "integer"}
date = {"type": "string", "pattern": "^[0-9]{4}-[0-9]{2}-[0-9]{2}$"}
dts = {"type": "string", "pattern": "^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}(:[0-9]{2})?$"}
arr = lambda x, **k: dict({"type": "array", "items": x}, **k)
R = lambda n: {"$ref": "#/$defs/" + n}
cat = {"enum": list(CATEGORIES)}; catn = {"enum": [None] + list(CATEGORIES)}
flags = {"enum": [k for k in GUARD if k]}
lvl = {"enum": ["ok", "warn", "stop"]}
month = {"type": "integer", "minimum": 1, "maximum": 12}


def obj(props, req=None, extra=False):
    return {"type": "object", "required": req if req is not None else list(props), "properties": props, "additionalProperties": extra}


excl = obj({"other_year": i0, "sensitive": i0, "screenshot": i0})
defs = {
    "User": obj({"id": s, "name_th": s, "name_en": s, "age": {"type": "integer", "minimum": 8, "maximum": 120}, "city_th": s}),
    "Category": obj({"key": cat, "name_th": s, "name_en": s, "emoji": s}),
    "AiPhotoTag": obj({"category": cat, "sensitive": {"enum": [None] + list(SENSITIVE)}, "faces": i0, "others_faces": i0, "smile": u, "sharp": u, "exposure": u,
                       "kid_present": b, "confidence": u}),
    "PhotoMeta": obj({"id": s, "taken": dts, "kind": {"enum": list(KINDS)}, "category": cat, "province_th": ns, "gps": b,
                      "sensitive": {"enum": [None] + list(SENSITIVE)}, "faces": i0, "others_faces": i0, "sharp": u, "exposure": u, "smile": u,
                      "size_mb": nn, "hash": s}),
    "LibraryScan": obj({"year": i1, "be_year": i1, "total": i0, "kept": i0, "excluded": excl, "flag": {"enum": [None, "sensitive_excluded"]}}),
    "YearStats": obj({"year": i1, "be_year": i1, "photos": i0, "videos": i0, "total": i0, "per_month": arr(i0, minItems=12, maxItems=12),
                      "busiest_month": month, "quietest_month": month, "days_with_photos": i0, "top_day": {"type": ["string", "null"]}, "top_day_count": i0,
                      "longest_streak": i0, "streak_start": {"type": ["string", "null"]},
                      "categories": arr(obj({"key": cat, "name_th": s, "count": i1, "share": u})), "provinces": i0, "top_provinces": arr(s, maxItems=5),
                      "night_share": u, "weekend_share": u, "excluded": excl, "enough": b, "flag": {"enum": [None, "no_photos"]}}),
    "Persona": obj({"key": catn, "title_th": s, "title_en": s, "emoji": s, "reason_th": s, "runner_up": catn}),
    "MomentPick": obj({"month": month, "month_th": {"enum": MONTHS_TH}, "photo_id": ns, "score": nn, "category": catn, "date": {"type": ["string", "null"]},
                       "faces_to_blur": i0, "empty": b}),
    "TopMoments": obj({"year": i1, "picks": arr(R("MomentPick"), minItems=12), "filled": i0, "empty_months": arr(month)}),
    "Collage": obj({"layout": {"enum": list(LAYOUTS)}, "size": s, "slots": arr(obj({"month": month, "photo_id": ns, "x": i0, "y": i0, "w": i1, "h": i1,
                                                                                    "label_th": s, "placeholder": b}), minItems=12, maxItems=12),
                    "title_th": s, "watermark": s}),
    "StorySlides": obj({"slides": arr(obj({"index": i1, "kind": {"enum": SLIDES}, "headline_th": s, "number": {"type": ["integer", "null"]}, "seconds": nn,
                                           "size": {"const": "1080x1920"}}), minItems=5), "count": i1, "seconds": nn, "watermark": s}),
    "Cleanup": obj({"duplicate_groups": arr(obj({"keep": s, "remove": arr(s, minItems=1)})), "duplicates": i0, "blurry": i0, "old_screenshots": i0,
                    "big_videos": i0, "free_mb": nn, "free_gb": nn, "big_video_mb": nn, "auto_delete": {"const": False}, "action": {"const": "review"},
                    "flag": {"const": "delete_confirm"}}),
    "PrivacyShield": obj({"items": i0, "strip_gps": {"const": True}, "location_level": {"const": "province"}, "faces_to_blur": i0,
                          "sensitive_shared": {"const": 0}, "flags": arr(flags), "share_ready": b}),
    "PeopleCard": obj({"label_th": s, "photos": i1, "first": date, "last": date, "line_th": s, "show_faces": b, "flag": {"enum": [None, "no_consent_card"]}, "watermark": s}),
    "YearVsYear": obj({"year": i1, "prev_year": i1, "total_delta": it, "total_pct": {"type": ["integer", "null"]}, "provinces_delta": it, "streak_delta": it,
                       "top_changed": b, "line_th": s}),
    "OnThisDay": obj({"today": date, "target": date, "photo_ids": arr(s, maxItems=3), "count": i0, "notify": b, "line_th": s}),
    "CaptionFacts": obj({"be_year": i1, "total": i0, "busiest_th": {"enum": MONTHS_FULL_TH}, "streak": i0, "provinces": i0, "persona_th": s, "top_th": ns}),
    "ShareCard": obj({"kind": {"enum": ["summary", "top12", "persona"]}, "size": {"enum": ["1080x1350", "1080x1920"]}, "title_th": s, "gps_stripped": {"const": True},
                      "faces_blurred": {"const": True}, "sensitive_hidden": {"const": True}, "watermark": s}),
    "ReelPlan": obj({"seconds": {"type": "integer", "minimum": 15, "maximum": 30}, "ratio": {"const": "9:16"}, "bpm": i1,
                     "shots": arr(obj({"kind": {"enum": [k for k, _, _ in REEL_SHOTS]}, "start": nn, "end": num, "caption_th": s}), minItems=3), "watermark": s}),
    "Quota": obj({"plan": {"enum": ["free", "plus"]}, "recaps_per_day": i1, "used": i0, "left": i0, "blocked": b}),
    "PrivacyCheck": obj({"allowed": b, "level": lvl, "flags": arr(flags), "messages_th": arr(s, minItems=1), "share_allowed": b}),
    "SafetyGuard": obj({"flag": {"type": ["string", "null"]}, "level": lvl, "message_th": s, "block": b}),
}
schema = {"$schema": S, "$id": "https://github.com/arm-haha/ai-wanla-app/2026-12-29-recapme/schemas.json", "title": "RecapMe", "$defs": defs}
ref = lambda n: {"$schema": S, "$defs": defs, "$ref": "#/$defs/" + n}

ex = []
add = lambda dd, v, note="": ex.append({"def": dd, "note": note, "value": v})
for x in (USER, DAD, TEEN): add("User", x, x["name_en"])
for k, (th, en, emo) in CATEGORIES.items(): add("Category", {"key": k, "name_th": th, "name_en": en, "emoji": emo}, k)
TAGS = [({"category": "food", "sensitive": None, "faces": 0, "others_faces": 0, "smile": 0.0, "sharp": 0.91, "exposure": 0.6, "kid_present": False, "confidence": 0.93}, "khao soi"),
        ({"category": "friends", "sensitive": None, "faces": 4, "others_faces": 3, "smile": 0.88, "sharp": 0.8, "exposure": 0.5, "kid_present": False, "confidence": 0.9}, "group"),
        ({"category": "nature", "sensitive": "slip", "faces": 0, "others_faces": 0, "smile": 0.0, "sharp": 0.95, "exposure": 0.5, "kid_present": False, "confidence": 0.97}, "slip"),
        ({"category": "family", "sensitive": None, "faces": 3, "others_faces": 2, "smile": 0.7, "sharp": 0.6, "exposure": 0.45, "kid_present": True, "confidence": 0.84}, "kid"),
        ({"category": "pet", "sensitive": None, "faces": 0, "others_faces": 0, "smile": 0.0, "sharp": 0.28, "exposure": 0.3, "kid_present": False, "confidence": 0.7}, "blurry cat")]
for t, n in TAGS: add("AiPhotoTag", t, n)
SAMPLE = [p for p in PHOTOS if p["id"] in ("p000", "p001", "p014", "p000b1", "s00", "x00", "x06", "o00")] + [p for p in PHOTOS if p["kind"] == "video"][:2]
for p in SAMPLE: add("PhotoMeta", p, p["id"])
L = clean_library(PHOTOS, YEAR); add("LibraryScan", {k: v for k, v in L.items() if k != "items"}, "fixture")
add("LibraryScan", {k: v for k, v in clean_library(PHOTOS, 2025).items() if k != "items"}, "2025 view")
ST = year_stats(PHOTOS, YEAR); PS = year_stats(PREV, 2025); SMALL = year_stats(PHOTOS[:8], YEAR)
for st, n in ((ST, "fixture 2569"), (PS, "prev 2568"), (SMALL, "tiny library")): add("YearStats", st, n)
PE = persona(ST)
for st, n in ((ST, "foodie"), (PS, "prev"), (year_stats([], YEAR), "empty")): add("Persona", persona(st), n)
for k in ("pet", "travel", "cafe"):
    lib = [dict(p, category=k) if p["category"] == "food" else p for p in PHOTOS]
    add("Persona", persona(year_stats(lib, YEAR)), "if food → " + k)
TM = top_moments(PHOTOS, YEAR); add("TopMoments", TM, "fixture")
add("TopMoments", top_moments([p for p in PHOTOS if not p["taken"].startswith("2026-03")], YEAR), "no March photos")
for pk in TM["picks"]: add("MomentPick", pk, pk["month_th"])
for lay in LAYOUTS: add("Collage", collage(TM, lay), lay)
add("StorySlides", story_slides(ST, PE, TM, "ฝ้าย"), "fixture")
add("StorySlides", story_slides(year_stats([dict(p, province_th=None) for p in PHOTOS], YEAR), PE, TM), "no places")
add("Cleanup", cleanup(PHOTOS, TODAY), "fixture"); add("Cleanup", cleanup(PREV, TODAY), "prev lib")
add("PrivacyShield", privacy_shield(L["items"]), "all"); add("PrivacyShield", privacy_shield(L["items"], consented=FRIENDS), "friends consented")
add("PrivacyShield", privacy_shield([p for p in L["items"] if p["category"] == "food"]), "food only")
add("PrivacyShield", privacy_shield([p for p in L["items"] if p["category"] == "family"], kids_present=True), "family with kids")
add("PeopleCard", people_card("แก๊งเพื่อน", FRIENDS, PHOTOS), "friends no consent"); add("PeopleCard", people_card("ครอบครัว", FAMILY, PHOTOS, True), "family consent")
add("YearVsYear", year_vs_year(ST, PS), "vs 2568"); add("YearVsYear", year_vs_year(PS, ST), "reverse")
for t in (TODAY, "2026-12-01", "2027-04-13"): add("OnThisDay", on_this_day(PHOTOS, t), t)
add("CaptionFacts", caption_facts(ST, PE), "fixture")
for k in ("summary", "top12", "persona"): add("ShareCard", share_card(k, ST, PE), k)
for sec in (15, 20, 24, 30): add("ReelPlan", reel_plan(sec), str(sec))
for a in ((0,), (1,), (2,), (5, "plus")): add("Quota", quota(*a), str(a))
for a in (((),), (("sensitive_excluded",),), (("others_faces", "location_precise"),), (("no_photos",),), ((), 12), (("minor_in_photo",), 12)):
    add("PrivacyCheck", privacy_check(*a), str(a))
for f in GUARD: add("SafetyGuard", safety_guard(f), str(f))

for x in ex: jsonschema.validate(x["value"], ref(x["def"]))
dd = os.path.dirname(os.path.abspath(__file__)) + "/.."
json.dump(schema, open(dd + "/schemas.json", "w"), ensure_ascii=False, indent=1)
json.dump({"examples": ex}, open(dd + "/examples.json", "w"), ensure_ascii=False, indent=1)
print(len(defs), "defs,", len(ex), "examples, all valid")
