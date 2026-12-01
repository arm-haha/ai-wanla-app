"""Generate ../schemas.json + ../examples.json and validate every example."""
import json, os, jsonschema
from rewear import *
from fixtures import *

S = "https://json-schema.org/draft/2020-12/schema"
s = {"type": "string"}; b = {"type": "boolean"}; ns = {"type": ["string", "null"]}
u = {"type": "number", "minimum": 0, "maximum": 1}; num = {"type": "number"}; nn = {"type": "number", "minimum": 0}
i0 = {"type": "integer", "minimum": 0}; i1 = {"type": "integer", "minimum": 1}
date = {"type": "string", "pattern": "^[0-9]{4}-[0-9]{2}-[0-9]{2}$"}
arr = lambda x, **k: dict({"type": "array", "items": x}, **k)
R = lambda n: {"$ref": "#/$defs/" + n}
gar = {"enum": list(GARMENTS)}; fib = {"enum": list(FIBERS)}; cond = {"enum": list(CONDITIONS)}
proj = {"enum": list(PROJECTS)}; tool = {"enum": list(TOOLS)}; sew = {"enum": list(SEW)}
flags = {"enum": [k for k in GUARD if k]}
lvl = {"enum": ["ok", "warn", "stop"]}
dec = {"enum": list(DECISIONS)}


def obj(props, req=None, extra=False):
    return {"type": "object", "required": req if req is not None else list(props), "properties": props, "additionalProperties": extra}


defs = {
    "User": obj({"id": s, "name_th": s, "name_en": s, "age": {"type": "integer", "minimum": 8, "maximum": 120}, "city_th": s,
                 "skill": {"type": "integer", "minimum": 1, "maximum": 3}, "tools": arr(tool)}),
    "Garment": obj({"key": gar, "name_th": s, "name_en": s, "emoji": s, "panel_w_cm": i1, "panel_h_cm": i1, "panels": i1, "weight_kg": nn}),
    "Project": obj({"key": proj, "name_th": s, "name_en": s, "emoji": s, "garments": arr(gar, minItems=1), "sew": sew,
                    "skill": {"type": "integer", "minimum": 1, "maximum": 3}, "minutes": i1, "extra_cost_thb": i0, "buy_new_thb": i1,
                    "pieces": arr(obj({"name_th": s, "w_cm": i1, "h_cm": i1, "qty": i1}), minItems=1), "tools": arr(tool, minItems=1),
                    "steps_th": arr(s, minItems=2)}),
    "AiGarmentTag": obj({"garment": gar, "fiber": fib, "color_en": s, "pattern": s, "condition": cond, "stain": b,
                         "tear_pct": u, "logo": b, "kids_size": b, "person_in_photo": b, "confidence": u}),
    "ClosetItem": obj({"id": s, "label_th": s, "garment": gar, "fiber": fib, "color_en": s, "pattern": s, "condition": cond, "usable": u,
                       "fits": b, "last_worn_months": i0, "resale_thb": i0, "sentimental": b, "logo": b, "person_in_photo": b}),
    "ProjectMatch": obj({"project": proj, "name_th": s, "emoji": s, "score": u, "minutes": i1, "sew": sew, "skill": i1,
                         "cost_thb": i0, "buy_new_thb": i1, "save_thb": i0}),
    "MatchResult": obj({"item_id": s, "matches": arr(R("ProjectMatch"), maxItems=20), "total_fit": i0,
                        "skipped": obj({"garment": i0, "skill": i0, "tools": i0, "fabric": i0}), "flags": arr(flags)}),
    "CutPlan": obj({"item_id": s, "project": proj, "panel_cm": arr(i0, minItems=2, maxItems=2), "panels": i1,
                    "pieces": arr(obj({"piece_th": s, "panel": i0, "x": i0, "y": i0, "w": i1, "h": i1, "nx": u, "ny": u, "nw": u, "nh": u})),
                    "fits": b, "fabric_cm2": i0, "used_cm2": i0, "waste_pct": {"type": "number", "minimum": 0, "maximum": 100}}),
    "StepGuide": obj({"project": proj, "name_th": s, "steps": arr(obj({"index": i1, "text_th": s, "minutes": i0}), minItems=2),
                      "total_minutes": i1, "tools": arr(tool), "sew": sew, "flags": arr(flags)}),
    "RenderRequest": obj({"item_id": s, "project": proj, "prompt_en": s, "keep": obj({"color": s, "pattern": s}), "negative_en": s,
                          "size": {"const": "1080x1350"}, "crop_person": b, "label_th": s, "flags": arr(flags, minItems=1)}),
    "ClosetSort": obj({"items": arr(obj({"item_id": s, "label_th": s, "decision": dec, "reason_th": s})),
                       "counts": obj({k: i0 for k in DECISIONS}), "total": i0, "leaving_closet": i0,
                       "space_freed_pct": {"type": "integer", "minimum": 0, "maximum": 100}, "sell_value_thb": i0}),
    "Savings": obj({"projects": i0, "spent_thb": i0, "buy_new_thb": i0, "saved_thb": i0, "minutes": i0}),
    "EcoImpact": obj({"items": i0, "kg_diverted": nn, "water_l": i0, "co2_kg": nn, "showers_equiv": i0, "estimate": {"const": True}, "line_th": s}),
    "ProjectLog": obj({"date": date, "project": proj}),
    "Challenge": obj({"projects": i0, "week_streak": i0, "best_streak": i0, "this_week_done": b,
                      "badges": arr(obj({"key": {"enum": [k for _, k, _ in BADGES]}, "name_th": s})), "next_badge_th": ns, "to_next": i0, "nudge_th": s}),
    "ShareCard": obj({"kind": {"enum": ["before_after", "closet_clear", "eco"]}, "size": {"const": "1080x1350"}, "title_th": s, "sub_th": s,
                      "faces_blurred": {"const": True}, "ai_preview_label": b, "watermark": s}),
    "ReelPlan": obj({"seconds": {"type": "integer", "minimum": 15, "maximum": 30}, "ratio": {"const": "9:16"}, "bpm": i1,
                     "shots": arr(obj({"kind": {"enum": [k for k, _, _ in REEL_SHOTS]}, "start": nn, "end": num, "caption_th": s}), minItems=3), "watermark": s}),
    "Quota": obj({"plan": {"enum": ["free", "plus"]}, "renders_per_day": i1, "used": i0, "left": i0, "blocked": b}),
    "PrivacyCheck": obj({"allowed": b, "level": lvl, "flags": arr(flags), "messages_th": arr(s, minItems=1), "share_allowed": b}),
    "SafetyGuard": obj({"flag": {"type": ["string", "null"]}, "level": lvl, "message_th": s, "block": b}),
}
schema = {"$schema": S, "$id": "https://github.com/arm-haha/ai-wanla-app/2026-12-30-rewear/schemas.json", "title": "ReWear", "$defs": defs}
ref = lambda n: {"$schema": S, "$defs": defs, "$ref": "#/$defs/" + n}

ex = []
add = lambda dd, v, note="": ex.append({"def": dd, "note": note, "value": v})
for x in (USER, MOM, KID): add("User", x, x["name_en"])
for k, g in GARMENTS.items():
    add("Garment", {"key": k, "name_th": g[0], "name_en": g[1], "emoji": g[2], "panel_w_cm": g[3], "panel_h_cm": g[4], "panels": g[5], "weight_kg": g[6]}, k)
for k, p in PROJECTS.items():
    add("Project", {"key": k, "name_th": p[0], "name_en": p[1], "emoji": p[2], "garments": list(p[3]), "sew": p[4], "skill": p[5], "minutes": p[6],
                    "extra_cost_thb": p[7], "buy_new_thb": p[8], "pieces": [{"name_th": n, "w_cm": w, "h_cm": h, "qty": q} for n, w, h, q in p[9]],
                    "tools": list(p[10]), "steps_th": p[11]}, k)
for t in TAGS: add("AiGarmentTag", t, t["garment"] + " " + t["condition"])
for c in CLOSET: add("ClosetItem", c, c["id"])
for c in CLOSET: add("MatchResult", match_projects(c, USER["skill"], USER["tools"]), c["id"] + " มายด์")
add("MatchResult", match_projects(BY["i14"], 3, MOM["tools"]), "i14 แม่น้อย (จักร)")
add("MatchResult", match_projects(BY["i01"], 1, USER["tools"], no_sew=True), "i01 no-sew")
add("MatchResult", match_projects(dict(BY["i12"], usable=0.05), 1, USER["tools"]), "no match")
for pm in match_projects(BY["i01"], 1, USER["tools"], top=10)["matches"]: add("ProjectMatch", pm, "i01 " + pm["project"])
for it, k in (("i01", "tote_bag"), ("i01", "crop_top"), ("i14", "jeans_tote"), ("i03", "jeans_tote"), ("i05", "pillow_cover"), ("i06", "rag_set"), ("i09", "bucket_hat")):
    add("CutPlan", cut_plan(BY[it], k), it + " " + k)
for k in ("tote_bag", "denim_shorts", "pillow_cover", "pet_toy", "bucket_hat"): add("StepGuide", step_guide(k), k)
add("StepGuide", step_guide("crop_top", age=KID["age"]), "kid")
for it, k in (("i01", "tote_bag"), ("i14", "denim_shorts"), ("i05", "pillow_cover")): add("RenderRequest", render_request(BY[it], k), it + " " + k)
CS = closet_sort(CLOSET); add("ClosetSort", CS, "fixture")
add("ClosetSort", closet_sort([BY["i07"], BY["i08"]]), "keep only")
add("Savings", savings([e["project"] for e in LOG]), "log"); add("Savings", savings([]), "empty")
ECO = eco_impact(CLOSET, CS); add("EcoImpact", ECO, "fixture"); add("EcoImpact", eco_impact(CLOSET, closet_sort([BY["i07"]])), "none")
for e in LOG: add("ProjectLog", e, e["date"])
add("Challenge", challenge(LOG, TODAY), "fixture"); add("Challenge", challenge(LOG[:3], "2027-01-06"), "broken"); add("Challenge", challenge([], TODAY), "new")
add("ShareCard", share_card("before_after", item=BY["i01"], project="tote_bag"), "before_after")
add("ShareCard", share_card("closet_clear", sort=CS), "closet_clear"); add("ShareCard", share_card("eco", eco=ECO), "eco")
for sec in (15, 20, 24, 30): add("ReelPlan", reel_plan(sec), str(sec))
for a in ((0,), (2,), (3,), (5, "plus")): add("Quota", quota(*a), str(a))
for a in (((),), (("render_preview",),), (("face_in_photo",),), (("sentimental_item", "brand_logo_resale"),), ((), 11), ((), 7)):
    add("PrivacyCheck", privacy_check(*a), str(a))
for f in GUARD: add("SafetyGuard", safety_guard(f), str(f))

for x in ex: jsonschema.validate(x["value"], ref(x["def"]))
dd = os.path.dirname(os.path.abspath(__file__)) + "/.."
json.dump(schema, open(dd + "/schemas.json", "w"), ensure_ascii=False, indent=1)
json.dump({"examples": ex}, open(dd + "/examples.json", "w"), ensure_ascii=False, indent=1)
print(len(defs), "defs,", len(ex), "examples, all valid")
