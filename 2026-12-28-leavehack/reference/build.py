"""Generate ../schemas.json + ../examples.json and validate every example."""
import json, os, jsonschema
from leavehack import *
from fixtures import *

S = "https://json-schema.org/draft/2020-12/schema"
s = {"type": "string"}; b = {"type": "boolean"}; ns = {"type": ["string", "null"]}
u = {"type": "number", "minimum": 0, "maximum": 1}; num = {"type": "number"}; nn = {"type": "number", "minimum": 0}
i0 = {"type": "integer", "minimum": 0}; i1 = {"type": "integer", "minimum": 1}; it = {"type": "integer"}
date = {"type": "string", "pattern": "^[0-9]{4}-[0-9]{2}-[0-9]{2}$"}
arr = lambda x, **k: dict({"type": "array", "items": x}, **k)
R = lambda n: {"$ref": "#/$defs/" + n}
flags = {"enum": [k for k in GUARD if k]}
fl = {"enum": [None] + [k for k in GUARD if k]}
lvl = {"enum": ["ok", "warn", "stop"]}
pattern = {"enum": list(PATTERNS)}


def obj(props, req=None, extra=False):
    return {"type": "object", "required": req if req is not None else list(props), "properties": props, "additionalProperties": extra}


defs = {
    "User": obj({"id": s, "name_th": s, "name_en": s, "age": {"type": "integer", "minimum": 10, "maximum": 100}, "job_th": s, "city_th": s}),
    "Holiday": obj({"date": date, "name_th": s, "name_en": s, "weekday_th": {"enum": WEEKDAYS_TH}, "on_weekend": b}),
    "HolidayCalendar": obj({"source": {"enum": list(SOURCES)}, "status": {"enum": ["official", "draft", "custom"]}, "year": {"type": "integer", "minimum": 2020, "maximum": 2100},
                            "be_year": {"type": "integer", "minimum": 2563}, "note_th": s, "holidays": arr(R("Holiday")), "weekday_count": i0,
                            "pending_th": arr(s), "flag": {"enum": [None, "draft_calendar"]}}),
    "AiHolidayScan": obj({"source_th": s, "confidence": u, "rows": arr(obj({"date": s, "name_th": s}), minItems=1)}),
    "ScanResult": obj({"rows": arr(obj({"date": date, "name_th": s, "on_weekend": b})), "rejected": arr(obj({"raw": s, "reason": {"enum": ["bad_date", "wrong_year", "duplicate"]}})),
                       "count": i0, "weekday_count": i0, "meets_law_13": b, "needs_review": b, "flag": {"enum": [None, "low_confidence_scan", "below_law_minimum"]}}),
    "WorkPattern": obj({"key": pattern, "name_th": s, "off_weekdays": arr({"type": "integer", "minimum": 0, "maximum": 6}, minItems=1)}),
    "Break": obj({"start": date, "end": date, "days_off": i1, "leave_count": i0, "leave_dates": arr(date), "ratio": nn, "holidays_th": arr(s), "label_th": s}),
    "BridgeList": obj({"pattern": pattern, "max_leave": i1, "bridges": arr(R("Break"))}),
    "MegaBreak": obj({"leave": i0, "break": R("Break")}),
    "YearPlan": obj({"budget": i0, "used": i0, "left": it, "breaks": arr(R("Break")), "total_break_days": i0, "long_breaks": i0, "free_breaks": i0,
                     "efficiency": nn, "must_dates": arr(date), "headline_th": s, "flag": {"enum": [None, "over_budget"]}}, req=["budget", "used", "left", "breaks", "total_break_days", "long_breaks", "free_breaks", "efficiency", "headline_th", "flag"]),
    "Heatmap": obj({"year": i1, "be_year": i1, "legend_th": obj({"L": s, "H": s, "W": s, ".": s}),
                    "months": arr(obj({"month": {"type": "integer", "minimum": 1, "maximum": 12}, "name_th": {"enum": MONTHS_TH}, "first_weekday": {"type": "integer", "minimum": 0, "maximum": 6},
                                       "codes": {"type": "string", "pattern": "^[LHW.]{28,31}$"}, "glow_days": i0}), minItems=12, maxItems=12),
                    "days_off_total": i0, "work_days": i0}),
    "Wallpaper": obj({"device": {"enum": list(WALL)}, "size": {"type": "string", "pattern": "^[0-9]+x[0-9]+$"}, "clock_safe_top_px": i0, "grid": s, "theme": s, "year_label": s, "glow_days": i0, "watermark": s}),
    "LeaveBalance": obj({"entitled": i0, "carried": i0, "total": i0, "used": i0, "planned": i0, "left": it, "carry_left": i0, "carry_expiry": {"type": ["string", "null"]},
                         "expiring_soon": b, "flag": {"enum": [None, "over_budget", "expiring_leave", "below_law_minimum"]}}),
    "NoticeCheck": obj({"submit": date, "start": date, "notice_days": i0, "gap_days": it, "ok": b, "flag": {"enum": [None, "late_notice"]}}),
    "LeaveRequest": obj({"kind": {"enum": list(KINDS)}, "tone": {"enum": list(TONES)}, "text_th": s, "blocked": b, "flag": {"enum": [None, "planned_sick"]}, "days": i0}),
    "IcsExport": obj({"events": i0, "filename": {"type": "string", "pattern": "\\.ics$"}, "text": {"type": "string", "pattern": "^BEGIN:VCALENDAR"}}),
    "TeamClash": obj({"team_size": i1, "min_on_duty": i0, "members": i0, "clashes": arr(obj({"date": date, "away": arr(s), "on_duty": it})), "ok": b,
                      "flag": {"enum": [None, "team_clash"]}, "reasons_shared": {"const": False}}),
    "NextBreak": obj({"today": date, "start": date, "end": date, "days_off": i1, "days_until": i0, "label_th": s}),
    "Paydays": obj({"day": {"type": "integer", "minimum": 1, "maximum": 31}, "rule": {"enum": ["prev_workday", "next_workday"]}, "dates": arr(date, minItems=12, maxItems=12), "moved": i0}),
    "ShareCard": obj({"size": {"const": "1080x1350"}, "title_th": s, "best_th": s, "breaks": i0, "show_name": b, "company_hidden": {"const": True}, "reasons_hidden": {"const": True}, "watermark": s}),
    "ReelPlan": obj({"seconds": {"type": "integer", "minimum": 15, "maximum": 30}, "ratio": {"const": "9:16"}, "bpm": i1,
                     "shots": arr(obj({"kind": {"enum": [k for k, _, _ in REEL_SHOTS]}, "start": nn, "end": num, "caption_th": s}), minItems=3), "watermark": s}),
    "Quota": obj({"plan": {"enum": ["free", "plus"]}, "scans_per_day": i1, "used": i0, "left": i0, "blocked": b}),
    "PrivacyCheck": obj({"allowed": b, "level": lvl, "flags": arr(flags), "messages_th": arr(s, minItems=1), "share_allowed": b}),
    "SafetyGuard": obj({"flag": {"type": ["string", "null"]}, "level": lvl, "message_th": s, "block": b}),
}
schema = {"$schema": S, "$id": "https://github.com/arm-haha/ai-wanla-app/2026-12-28-leavehack/schemas.json", "title": "LeaveHack", "$defs": defs}
ref = lambda n: {"$schema": S, "$defs": defs, "$ref": "#/$defs/" + n}

ex = []
add = lambda dd, v, note="": ex.append({"def": dd, "note": note, "value": v})
for x in (USER, SHIFT, NEWBIE): add("User", x, x["name_en"])
BANK, GOV = holiday_calendar("bank"), holiday_calendar("gov_draft")
sc = parse_scan(SCAN); CUSTOM = holiday_calendar("custom", custom=sc["rows"])
for c in (BANK, GOV, CUSTOM): add("HolidayCalendar", c, c["source"])
for h in BANK["holidays"]: add("Holiday", h, h["date"])
add("AiHolidayScan", SCAN, "company notice"); add("AiHolidayScan", SCAN_BLURRY, "blurry")
add("ScanResult", sc, "company notice"); add("ScanResult", parse_scan(SCAN_BLURRY), "blurry")
add("ScanResult", parse_scan({"source_th": "สั้น", "confidence": 0.9, "rows": SCAN["rows"][:6]}), "only 6 rows")
for k, v in PATTERNS.items(): add("WorkPattern", {"key": k, "name_th": PATTERN_TH[k], "off_weekdays": list(v)}, k)
for pat, ml in (("mon_fri", 4), ("mon_fri", 2), ("mon_sat", 3)): add("BridgeList", {"pattern": pat, "max_leave": ml, "bridges": bridges(BANK, pat, ml)}, "%s ≤%d" % (pat, ml))
for br in bridges(BANK, "mon_fri", 4): add("Break", br, br["label_th"])
for L in (2, 4, 6): add("MegaBreak", {"leave": L, "break": mega_break(BANK, "mon_fri", L)}, str(L))
PLAN = plan_year(BANK, PATTERN, BUDGET)
for args, note in (((BANK, PATTERN, 10), "fixture 10"), ((BANK, PATTERN, 0), "0 days"), ((BANK, PATTERN, 5), "5 days"), ((BANK, PATTERN, 15), "15 days"),
                   ((BANK, "mon_sat", 10), "mon-sat 10"), ((CUSTOM, PATTERN, 10), "company calendar 10"), ((GOV, PATTERN, 10), "gov draft 10")):
    add("YearPlan", plan_year(*args), note)
add("YearPlan", plan_year(BANK, PATTERN, 10, blackout=(12,)), "blackout Dec")
add("YearPlan", plan_year(BANK, PATTERN, 10, must=["2027-03-08", "2027-03-09"]), "must wedding")
add("YearPlan", plan_year(BANK, PATTERN, 1, must=["2027-03-08", "2027-03-09"]), "must over budget")
HM = heatmap(BANK, PATTERN, PLAN); add("Heatmap", HM, "fixture"); add("Heatmap", heatmap(BANK, "mon_sat", plan_year(BANK, "mon_sat", 10)), "mon-sat")
for dev in WALL: add("Wallpaper", wallpaper(HM, dev), dev)
LD = [x for br in PLAN["breaks"] for x in br["leave_dates"]]
add("LeaveBalance", leave_balance(BUDGET, CARRIED, [], LD, CARRY_EXPIRY, TODAY), "fixture Jan")
add("LeaveBalance", leave_balance(BUDGET, CARRIED, [], LD, CARRY_EXPIRY, "2027-02-20"), "carry expiring")
add("LeaveBalance", leave_balance(6, 0, ["2027-02-01"], LD, None, TODAY), "over budget")
add("LeaveBalance", leave_balance(4, 0, [], [], None, TODAY), "below law")
for a in (("2027-03-20", "2027-04-05"), ("2027-04-01", "2027-04-05"), ("2027-01-04", "2027-05-21", 30)): add("NoticeCheck", notice_check(*a), str(a))
SONG = ["2027-04-05", "2027-04-07", "2027-04-08", "2027-04-09", "2027-04-12", "2027-04-16"]
for tone in TONES: add("LeaveRequest", leave_request("2027-04-05", "2027-04-16", "annual", tone, "คุณหน่อย", "ฝากงานไว้กับพี่บอยแล้ว", TODAY, SONG), tone)
add("LeaveRequest", leave_request("2027-01-04", "2027-01-04", "sick", "short", today=TODAY), "sick today")
add("LeaveRequest", leave_request("2027-04-16", "2027-04-16", "sick", "polite", today=TODAY), "planned sick → blocked")
add("LeaveRequest", leave_request("2027-02-12", "2027-02-12", "personal", "friendly", "พี่โจ้", today=TODAY), "personal")
EV = [(br["start"], br["end"], "หยุดยาว · " + br["label_th"]) for br in PLAN["breaks"]]
add("IcsExport", ics(EV), "plan"); add("IcsExport", ics([("2027-04-03", "2027-04-18", "หยุดยาวสงกรานต์ 16 วัน")]), "mega")
add("TeamClash", team_clash(TEAM, 6, 4), "clash"); add("TeamClash", team_clash(TEAM, 6, 3), "ok")
for t in (TODAY, "2027-04-12", "2027-09-01"): add("NextBreak", next_break(BANK, PATTERN, t, PLAN), t)
add("Paydays", paydays(BANK), "25th"); add("Paydays", paydays(BANK, day=31), "end of month"); add("Paydays", paydays(BANK, "mon_sat", 1, "next_workday"), "1st next")
add("ShareCard", share_card(PLAN), "fixture"); add("ShareCard", share_card(plan_year(BANK, PATTERN, 6), name_th="มายด์"), "with name")
for sec in (15, 20, 24, 30): add("ReelPlan", reel_plan(sec), str(sec))
for a in ((0,), (2,), (3,), (5, "plus")): add("Quota", quota(*a), str(a))
for a in (((),), (("draft_calendar",),), (("planned_sick",),), ((), 13), (("team_clash", "expiring_leave"),), (("over_budget", "late_notice"),)):
    add("PrivacyCheck", privacy_check(*a), str(a))
for f in GUARD: add("SafetyGuard", safety_guard(f), str(f))

for x in ex: jsonschema.validate(x["value"], ref(x["def"]))
dd = os.path.dirname(os.path.abspath(__file__)) + "/.."
json.dump(schema, open(dd + "/schemas.json", "w"), ensure_ascii=False, indent=1)
json.dump({"examples": ex}, open(dd + "/examples.json", "w"), ensure_ascii=False, indent=1)
print(len(defs), "defs,", len(ex), "examples, all valid")
