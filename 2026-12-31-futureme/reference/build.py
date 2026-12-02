"""Generate ../schemas.json + ../examples.json and validate every example."""
import json, os, jsonschema
from futureme import *
from fixtures import *

S = "https://json-schema.org/draft/2020-12/schema"
s = {"type": "string"}; b = {"type": "boolean"}; ns = {"type": ["string", "null"]}
u = {"type": "number", "minimum": 0, "maximum": 1}; num = {"type": "number"}; nn = {"type": "number", "minimum": 0}
i0 = {"type": "integer", "minimum": 0}; i1 = {"type": "integer", "minimum": 1}
ts = {"type": "string", "pattern": "^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}\\+07:00$"}
md = {"type": "string", "pattern": "^[0-9]{2}-[0-9]{2}$"}
arr = lambda x, **k: dict({"type": "array", "items": x}, **k)
R = lambda n: {"$ref": "#/$defs/" + n}
hope = {"enum": list(HOPES)}; pk = {"enum": list(PREDICTIONS)}; sk = {"enum": list(SNAPSHOT)}; sty = {"enum": list(STYLES)}
flags = {"enum": [k for k in GUARD if k]}
lvl = {"enum": ["ok", "warn", "stop"]}
pii = {"enum": [k for k, _ in PII]}
val = {"type": ["number", "boolean", "string"]}
strs = arr(s, maxItems=5)


def obj(props, req=None, extra=False):
    return {"type": "object", "required": req if req is not None else list(props), "properties": props, "additionalProperties": extra}


defs = {
    "User": obj({"id": s, "name_th": s, "name_en": s, "age": {"type": "integer", "minimum": 3, "maximum": 120}, "city_th": s, "birthday": md}),
    "Hope": obj({"key": hope, "name_th": s, "name_en": s, "emoji": s, "scene_en": s}),
    "PredictionQuestion": obj({"key": pk, "q_th": s, "q_en": s, "kind": {"enum": ["number", "yesno", "choice", "text"]}, "unit": ns,
                               "tolerance": {"type": ["number", "null"]}, "choices": {"type": ["array", "null"], "items": s}}),
    "SnapshotItem": obj({"key": sk, "name_th": s, "name_en": s, "emoji": s, "unit": s}),
    "AiLetter": obj({"body_th": s, "highlights": arr(s), "proud": arr(s), "worries": arr(s), "hopes": arr(s), "questions": arr(s),
                     "hope_tags": arr(s), "tone": {"enum": ["warm", "playful", "gentle", "neutral"]}}),
    "Letter": obj({"highlights": strs, "proud": strs, "worries": strs, "hopes": strs, "questions": strs, "body_th": s, "chars": i0,
                   "read_minutes": i1, "hope_tags": arr(hope, maxItems=3), "pii_found": arr(pii), "flags": arr(flags)}),
    "Hint": obj({"index": {"type": "integer", "minimum": 1, "maximum": 3}, "at": ts, "hope": {"enum": list(HOPES) + [None]}, "text_th": s,
                 "pct": {"enum": [25, 50, 75]}}),
    "Capsule": obj({"id": s, "owner_id": s, "sealed_at": ts, "open_at": ts, "days_locked": {"type": "integer", "minimum": 30}, "status": {"enum": ["sealed", "opened"]},
                    "chars": i0, "hope_tags": arr(hope), "predictions": i0, "snapshot_items": i0, "members": i1,
                    "hints": arr(R("Hint"), minItems=3, maxItems=3), "lock": {"const": "server_key_release"}, "backup": {"const": "encrypted_export_pdf"},
                    "patient_badge": b}),
    "Countdown": obj({"target": ts, "seconds_left": i0, "d": i0, "h": i0, "m": i0, "s": i0,
                      "phase": {"enum": ["counting", "last_hour", "final_minute", "final_ten", "celebrate"]}, "label_th": s}),
    "OpenGate": obj({"open": b, "reason": {"enum": ["time", "early", "cooldown", "locked"]}, "wait_minutes": i0, "flag": {"enum": ["early_open", "locked", None]}}),
    "PredictionScore": obj({"answered": i0, "points": nn, "pct": {"type": "integer", "minimum": 0, "maximum": 100}, "title_th": s, "title_en": s,
                            "rows": arr(obj({"key": pk, "q_th": s, "predicted": val, "actual": val, "points": {"enum": [0, 0.5, 1]}}))}),
    "SnapshotCompare": obj({"rows": arr(obj({"key": sk, "name_th": s, "emoji": s, "then": nn, "now": nn, "change_pct": num})),
                            "went_up": i0, "same": i0, "biggest_th": s, "note_th": s}),
    "PostcardRequest": obj({"style": sty, "hopes": arr(hope, minItems=1, maxItems=3), "prompt_en": s, "use_selfie": b, "negative_en": s,
                            "size": {"const": "1080x1350"}, "label_th": s, "claims_removed": arr({"enum": list(CLAIM_WORDS)}), "flags": arr(flags, minItems=1)}),
    "GroupCapsule": obj({"members": arr(obj({"member_id": s, "name_th": s, "written": b, "chars": i0, "needs_guardian": b}), minItems=1, maxItems=12),
                         "count": {"type": "integer", "minimum": 1, "maximum": 12}, "written": i0, "waiting_th": arr(s), "seal_at": ts, "invite_code": s,
                         "status": {"enum": ["collecting", "ready"]}, "flags": arr(flags)}),
    "Chain": obj({"capsules": i0, "streak": i0, "best_streak": i0, "badges": arr(obj({"key": {"enum": [k for _, k, _ in BADGES]}, "name_th": s})),
                  "next_badge_th": ns, "to_next": i0}),
    "Reveal": obj({"opened": b, "gate": R("OpenGate"), "days_waited": i0, "letter_chars": i0, "read_minutes": i1, "hopes": arr(s), "questions_th": arr(s),
                   "score": R("PredictionScore"), "snapshot": R("SnapshotCompare"), "patient_badge": b, "write_back_th": s}, req=["opened", "gate"]),
    "ShareCard": obj({"kind": {"enum": ["sealed", "reveal_score", "group"]}, "size": {"const": "1080x1350"}, "title_th": s, "sub_th": s,
                      "content_shown": {"const": False}, "watermark": s}),
    "ReelPlan": obj({"seconds": {"type": "integer", "minimum": 15, "maximum": 30}, "ratio": {"const": "9:16"}, "bpm": i1,
                     "shots": arr(obj({"kind": {"enum": [k for k, _, _ in REEL_SHOTS]}, "start": nn, "end": num, "caption_th": s}), minItems=3), "watermark": s}),
    "Quota": obj({"plan": {"enum": ["free", "plus"]}, "renders_per_day": i1, "used": i0, "left": i0, "blocked": b, "capsules_per_year": i1, "capsule_blocked": b}),
    "PrivacyCheck": obj({"allowed": b, "level": lvl, "flags": arr(flags), "messages_th": arr(s, minItems=1), "share_allowed": b}),
    "SafetyGuard": obj({"flag": ns, "level": lvl, "message_th": s, "block": b}),
}
schema = {"$schema": S, "$id": "https://github.com/arm-haha/ai-wanla-app/2026-12-31-futureme/schemas.json", "title": "FutureMe", "$defs": defs}
ref = lambda n: {"$schema": S, "$defs": defs, "$ref": "#/$defs/" + n}

ex = []
add = lambda dd, v, note="": ex.append({"def": dd, "note": note, "value": v})
for x in (USER, MOM, BRO, FRIEND, TINY): add("User", x, x["name_en"])
for k, h in HOPES.items(): add("Hope", {"key": k, "name_th": h[0], "name_en": h[1], "emoji": h[2], "scene_en": h[3]}, k)
for k, q in PREDICTIONS.items():
    add("PredictionQuestion", {"key": k, "q_th": q[0], "q_en": q[1], "kind": q[2], "unit": q[3], "tolerance": q[4], "choices": list(q[5]) if q[5] else None}, k)
for k, v in SNAPSHOT.items(): add("SnapshotItem", {"key": k, "name_th": v[0], "name_en": v[1], "emoji": v[2], "unit": v[3]}, k)
LETTERS = (("hero", AI_LETTER, 27), ("short", AI_LETTER_SHORT, 27), ("heavy", AI_LETTER_HEAVY, 27), ("kid", AI_LETTER_KID, 11))
for n, a, _ in LETTERS: add("AiLetter", a, n)
for n, a, g in LETTERS: add("Letter", build_letter(a, g), n)
L = build_letter(AI_LETTER); OPEN = default_open_at(SEALED_AT)
CAP = seal_capsule("cap_praew_2569", USER["id"], L, SEALED_AT, OPEN, PREDS, SNAP_2569)
for h in CAP["hints"]: add("Hint", h, "hero " + str(h["index"]))
for h in hint_schedule(SEALED_AT, OPEN, []): add("Hint", h, "no hopes " + str(h["index"]))
add("Capsule", CAP, "hero")
add("Capsule", seal_capsule("cap_praew_bday", USER["id"], L, NOW, default_open_at(NOW, "birthday", USER["birthday"])), "birthday")
add("Capsule", seal_capsule("cap_praew_5y", USER["id"], L, NOW, default_open_at(NOW, "custom", custom="2031-12-31T20:00+07:00")), "5 years")
add("Capsule", seal_capsule("cap_family", USER["id"], L, SEALED_AT, OPEN, members=4), "family")
M = midnight_of(NOW)
for t in (NOW, "2026-12-31T23:10+07:00", "2026-12-31T23:59:30+07:00", "2026-12-31T23:59:53+07:00", "2027-01-01T00:00:05+07:00"): add("Countdown", countdown(t, M), t)
add("Countdown", countdown(NOW, OPEN), "to open")
for args, n in (((CAP, "2027-06-01T10:00+07:00"), "locked"), ((CAP, "2027-06-02T09:00+07:00", "2027-06-01T10:00+07:00"), "cooldown"),
                ((CAP, "2027-06-02T10:00+07:00", "2027-06-01T10:00+07:00"), "early"), ((CAP, REVEAL_NOW), "time")):
    add("OpenGate", can_open(*args), n)
SC = score_predictions(PREDS, ACTUAL, TEXT_MATCH); add("PredictionScore", SC, "hero 75%")
add("PredictionScore", score_predictions(PREDS, PREDS, {"top_song": True, "new_skill": True}), "perfect")
add("PredictionScore", score_predictions({"same_phone": True}, {"same_phone": False}), "miss")
add("PredictionScore", score_predictions(PREDS, {}), "none")
add("SnapshotCompare", snapshot_compare(SNAP_2569, SNAP_2570), "2569→2570"); add("SnapshotCompare", snapshot_compare({}, {}), "empty")
add("PostcardRequest", postcard_request(L["hope_tags"], "watercolor", " ".join(AI_LETTER["hopes"])), "hero watercolor")
for st in ("anime_soft", "clay3d", "retro_postcard"): add("PostcardRequest", postcard_request(L["hope_tags"], st), st)
add("PostcardRequest", postcard_request(["career"], "clay3d", "อยากรวย ถูกหวย หายป่วย", age=11), "claims + kid")
add("PostcardRequest", postcard_request([], "anime_soft"), "default")
G = group_capsule(USER, [MOM, BRO, FRIEND], {"u_praew": 377, "u_jan": 210, "u_tonkla": 165}, NOW); add("GroupCapsule", G, "family collecting")
add("GroupCapsule", group_capsule(USER, [MOM], {"u_praew": 377, "u_jan": 210}, NOW), "ready")
for ys, n in ((CHAIN_YEARS, "3 years"), ([2020, 2022, 2023], "broken"), ([], "new"), ([2022, 2023, 2024, 2025, 2026], "5 years")): add("Chain", capsule_chain(ys), n)
add("Reveal", reveal(CAP, L, REVEAL_NOW, PREDS, ACTUAL, TEXT_MATCH, SNAP_2569, SNAP_2570), "on time")
add("Reveal", reveal(CAP, L, "2027-08-01T10:00+07:00", PREDS, ACTUAL), "locked")
add("Reveal", reveal(CAP, L, "2027-08-02T10:00+07:00", PREDS, ACTUAL, early_request_at="2027-08-01T10:00+07:00"), "early")
add("ShareCard", share_card("sealed", capsule=CAP, now=NOW), "sealed"); add("ShareCard", share_card("reveal_score", score=SC), "score")
add("ShareCard", share_card("group", group=G), "group")
for sec in (15, 20, 24, 30): add("ReelPlan", reel_plan(sec), str(sec))
for a in ((0,), (2,), (3,), (5, "plus"), (0, "free", 1)): add("Quota", quota(*a), str(a))
for a, k in ((((),), {}), ((("pii_redacted",),), {}), (((), 11), {}), (((), 6), {}), (((),), {"sharing": True, "include_content": True}),
             ((("crisis_support",),), {})):
    add("PrivacyCheck", privacy_check(*a, **k), str(a) + str(k))
for f in GUARD: add("SafetyGuard", safety_guard(f), str(f))

for x in ex: jsonschema.validate(x["value"], ref(x["def"]))
dd = os.path.dirname(os.path.abspath(__file__)) + "/.."
json.dump(schema, open(dd + "/schemas.json", "w"), ensure_ascii=False, indent=1)
json.dump({"examples": ex}, open(dd + "/examples.json", "w"), ensure_ascii=False, indent=1)
print(len(defs), "defs,", len(ex), "examples, all valid")
