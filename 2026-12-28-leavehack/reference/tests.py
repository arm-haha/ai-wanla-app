import unittest, datetime
from leavehack import *
from fixtures import *

BANK = holiday_calendar("bank")
GOV = holiday_calendar("gov_draft")
SC = parse_scan(SCAN)
CUSTOM = holiday_calendar("custom", custom=SC["rows"])
PLAN = plan_year(BANK, PATTERN, BUDGET)
LD = [x for br in PLAN["breaks"] for x in br["leave_dates"]]


class T(unittest.TestCase):
    def test_tables(self):
        self.assertEqual((len(BOT_2570), len(PATTERNS), len(TONES), len(KINDS)), (23, 3, 3, 3))
        self.assertEqual(set(PATTERN_TH), set(PATTERNS))
        self.assertAlmostEqual(sum(f for _, _, f in REEL_SHOTS), 1.0)
        for ds, th, en in BOT_2570:
            datetime.date.fromisoformat(ds)

    def test_bank_calendar_matches_bot_notice(self):
        # ธปท. 37/2569 = 18 weekday holidays; + 5 weekend originals shown for context
        self.assertEqual((BANK["status"], BANK["be_year"], BANK["weekday_count"], len(BANK["holidays"])), ("official", 2570, 18, 23))
        self.assertEqual(sum(h["on_weekend"] for h in BANK["holidays"]), 5)
        self.assertIsNone(BANK["flag"])

    def test_substitute_days_are_mondays(self):
        for ds in ("2027-02-22", "2027-05-03", "2027-07-19", "2027-10-25", "2027-12-06"):
            self.assertEqual(datetime.date.fromisoformat(ds).weekday(), 0)

    def test_gov_draft_flagged(self):
        self.assertEqual((GOV["status"], GOV["flag"], GOV["weekday_count"]), ("draft", "draft_calendar", 17))
        self.assertNotIn("2027-05-03", [h["date"] for h in GOV["holidays"]])
        self.assertTrue(any("พืชมงคล" in p for p in GOV["pending_th"]))

    def test_scan_cleans_rows(self):
        self.assertEqual((SC["count"], SC["weekday_count"], SC["meets_law_13"], SC["needs_review"]), (14, 14, True, True))
        self.assertEqual([r["reason"] for r in SC["rejected"]], ["duplicate", "bad_date"])

    def test_scan_low_confidence_and_wrong_year(self):
        r = parse_scan(SCAN_BLURRY)
        self.assertEqual((r["count"], r["flag"], r["rejected"][0]["reason"]), (1, "low_confidence_scan", "wrong_year"))
        short = parse_scan({"source_th": "x", "confidence": 0.9, "rows": SCAN["rows"][:6]})
        self.assertEqual(short["flag"], "below_law_minimum")

    def test_off_days_counts(self):
        off = off_days(BANK, "mon_fri")
        self.assertEqual(len(off), 104 + 18)        # 2027: 52 Sat + 52 Sun, 18 weekday holidays
        self.assertEqual(len(off_days(BANK, "mon_sat")), 52 + 18 + 2)   # + Sat 1 May Labour Day, Sat 23 Oct Chulalongkorn
        with self.assertRaises(ValueError):
            off_days(BANK, "four_day_week")

    def test_bridges_top(self):
        br = bridges(BANK, "mon_fri", 4)
        self.assertEqual(br[0]["label_th"], "ลา 1 วัน หยุด 6 วัน (10–15 เม.ย.)")
        self.assertEqual(br[0]["leave_dates"], ["2027-04-12"])
        self.assertTrue(all(b["leave_count"] >= 1 and b["holidays_th"] for b in br))
        ratios = [b["ratio"] for b in br]
        self.assertEqual(ratios, sorted(ratios, reverse=True))

    def test_bridges_disjoint(self):
        br = bridges(BANK, "mon_fri", 4, top=10)
        spans = sorted((b["start"], b["end"]) for b in br)
        for (a1, b1), (a2, b2) in zip(spans, spans[1:]):
            self.assertLess(b1, a2)
        with self.assertRaises(ValueError):
            bridges(BANK, max_leave=9)

    def test_mega_break_songkran(self):
        m = mega_break(BANK, "mon_fri", 6)
        self.assertEqual((m["start"], m["end"], m["days_off"], m["leave_count"]), ("2027-04-03", "2027-04-18", 16, 6))
        self.assertEqual(mega_break(BANK, "mon_fri", 2)["label_th"], "ลา 2 วัน หยุด 9 วัน (10–18 เม.ย.)")
        self.assertEqual(mega_break(BANK, "mon_fri", 8)["days_off"], 16)   # extra leave can't beat it → uses only 6

    def test_plan_fixture(self):
        self.assertEqual((PLAN["used"], PLAN["left"], PLAN["total_break_days"], PLAN["long_breaks"], PLAN["free_breaks"]), (10, 0, 40, 8, 1))
        self.assertEqual(PLAN["headline_th"], "ลา 10 วัน หยุดยาวรวม 40 วัน (8 ช่วง)")
        self.assertEqual(PLAN["efficiency"], 4.0)

    def test_plan_breaks_valid(self):
        off = off_days(BANK, PATTERN)
        for br in PLAN["breaks"]:
            ds = days(br["start"], br["end"])
            self.assertGreaterEqual(len(ds), MIN_BREAK)
            for x in ds:
                self.assertTrue(x in off or iso(x) in br["leave_dates"])
            for x in br["leave_dates"]:
                self.assertNotIn(d(x), off)
        sp = [(b["start"], b["end"]) for b in PLAN["breaks"]]
        self.assertEqual(sp, sorted(sp))
        for (a1, b1), (a2, b2) in zip(sp, sp[1:]):
            self.assertLess(b1, a2)

    def test_plan_monotonic_in_budget(self):
        last = -1
        for bud in range(0, 16):
            p = plan_year(BANK, PATTERN, bud)
            self.assertLessEqual(p["used"], bud)
            self.assertGreaterEqual(p["total_break_days"], last)
            last = p["total_break_days"]
        self.assertEqual(plan_year(BANK, PATTERN, 0)["breaks"][0]["label_th"], "ไม่ต้องลา หยุด 4 วัน (1–4 พ.ค.)")

    def test_plan_blackout(self):
        p = plan_year(BANK, PATTERN, 10, blackout=(12,))
        self.assertFalse(any(d(x).month == 12 for b in p["breaks"] for x in b["leave_dates"]))
        self.assertEqual(p["total_break_days"], 39)

    def test_plan_must_dates(self):
        p = plan_year(BANK, PATTERN, 10, must=["2027-03-08", "2027-03-09"])
        self.assertEqual((p["used"], p["must_dates"]), (10, ["2027-03-08", "2027-03-09"]))
        over = plan_year(BANK, PATTERN, 1, must=["2027-03-08", "2027-03-09"])
        self.assertEqual((over["flag"], over["left"]), ("over_budget", -1))

    def test_plan_mon_sat(self):
        p = plan_year(BANK, "mon_sat", 10)
        self.assertEqual((p["used"], p["total_break_days"], p["long_breaks"]), (10, 27, 6))

    def test_heatmap(self):
        hm = heatmap(BANK, PATTERN, PLAN)
        self.assertEqual([len(m["codes"]) for m in hm["months"]], [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31])
        self.assertEqual(hm["days_off_total"] + hm["work_days"], 365)
        self.assertEqual(sum(m["codes"].count("L") for m in hm["months"]), 10)
        self.assertEqual(sum(m["glow_days"] for m in hm["months"]), 40)
        self.assertEqual(hm["months"][3]["codes"][:6], "..WWLH")   # 1–6 Apr: Thu Fri Sat Sun leave Chakri

    def test_wallpaper_clock_zone(self):
        hm = heatmap(BANK, PATTERN, PLAN)
        w = wallpaper(hm, "iphone")
        self.assertEqual((w["size"], w["clock_safe_top_px"], w["grid"]), ("1179x2556", 766, "3x4"))
        self.assertEqual(wallpaper(hm, "desktop")["grid"], "6x2")
        with self.assertRaises(ValueError):
            wallpaper(hm, "watch")

    def test_balance(self):
        b = leave_balance(BUDGET, CARRIED, [], LD, CARRY_EXPIRY, TODAY)
        self.assertEqual((b["total"], b["planned"], b["left"], b["expiring_soon"], b["flag"]), (12, 10, 2, False, None))
        b2 = leave_balance(BUDGET, CARRIED, [], LD, CARRY_EXPIRY, "2027-02-20")
        self.assertEqual((b2["carry_left"], b2["flag"]), (2, "expiring_leave"))
        self.assertEqual(leave_balance(6, 0, ["2027-02-01"], LD, None, TODAY)["flag"], "over_budget")
        self.assertEqual(leave_balance(4, 0, [], [], None, TODAY)["flag"], "below_law_minimum")

    def test_notice(self):
        self.assertTrue(notice_check("2027-03-20", "2027-04-05")["ok"])
        n = notice_check("2027-04-01", "2027-04-05")
        self.assertEqual((n["gap_days"], n["flag"]), (4, "late_notice"))

    def test_leave_request_text(self):
        r = leave_request("2027-04-05", "2027-04-16", "annual", "polite", "คุณหน่อย", "", TODAY, ["2027-04-05", "2027-04-07", "2027-04-08", "2027-04-09", "2027-04-12", "2027-04-16"])
        self.assertIn("ลาพักร้อน 6 วัน วันที่ 5, 7, 8, 9, 12 และ 16 เม.ย.", r["text_th"])
        self.assertTrue(r["text_th"].startswith("เรียน คุณหน่อย"))
        self.assertIn("นะครับ", leave_request("2027-02-12", "2027-02-12", "personal", "friendly", "พี่โจ้", ender="ครับ")["text_th"])

    def test_planned_sick_blocked(self):
        r = leave_request("2027-04-16", "2027-04-16", "sick", today=TODAY)
        self.assertEqual((r["blocked"], r["flag"], r["text_th"]), (True, "planned_sick", ""))
        self.assertFalse(leave_request(TODAY, TODAY, "sick", today=TODAY)["blocked"])
        self.assertTrue(safety_guard("planned_sick")["block"])

    def test_th_dates(self):
        self.assertEqual(th_range("2027-12-04", "2027-12-12"), "4–12 ธ.ค.")
        self.assertEqual(th_range("2027-07-31", "2027-08-02"), "31 ก.ค. – 2 ส.ค.")
        self.assertEqual(th_date("2027-01-01", True), "1 ม.ค. 2570")
        self.assertEqual(th_list(["2027-04-12"]), "12 เม.ย.")

    def test_ics(self):
        x = ics([("2027-04-03", "2027-04-18", "หยุดยาว")])
        self.assertIn("DTSTART;VALUE=DATE:20270403", x["text"])
        self.assertIn("DTEND;VALUE=DATE:20270419", x["text"])          # DTEND is exclusive
        self.assertTrue(x["text"].endswith("END:VCALENDAR\r\n"))
        self.assertEqual(ics([])["events"], 0)

    def test_team_clash(self):
        t = team_clash(TEAM, 6, 4)
        self.assertEqual((t["ok"], len(t["clashes"]), t["clashes"][0]["date"], t["clashes"][0]["on_duty"]), (False, 1, "2027-04-16", 3))
        self.assertFalse(t["reasons_shared"])
        self.assertTrue(team_clash(TEAM, 6, 3)["ok"])

    def test_next_break(self):
        n = next_break(BANK, PATTERN, TODAY, PLAN)
        self.assertEqual((n["start"], n["days_until"], n["days_off"]), ("2027-02-20", 47, 3))
        self.assertTrue(next_break(BANK, PATTERN, "2027-04-12", PLAN)["label_th"].startswith("กำลังหยุดยาวอยู่"))

    def test_paydays(self):
        p = paydays(BANK)
        self.assertEqual((p["dates"][3], p["dates"][6], p["moved"]), ("2027-04-23", "2027-07-23", 5))
        self.assertEqual(paydays(BANK, day=31)["dates"][1], "2027-02-26")
        self.assertEqual(paydays(BANK, "mon_sat", 1, "next_workday")["dates"][0], "2027-01-02")

    def test_share_card_hides(self):
        c = share_card(PLAN)
        self.assertEqual(c["title_th"], "ปี 2570 ลา 10 วัน หยุดยาว 40 วัน")
        self.assertTrue(c["company_hidden"] and c["reasons_hidden"])
        self.assertFalse(c["show_name"])

    def test_reel_plan(self):
        r = reel_plan(24)
        self.assertEqual((r["shots"][0]["start"], r["shots"][-1]["end"], len(r["shots"])), (0.0, 24.0, 7))
        with self.assertRaises(ValueError):
            reel_plan(40)

    def test_quota(self):
        self.assertEqual(quota(2), {"plan": "free", "scans_per_day": 3, "used": 2, "left": 1, "blocked": False})
        self.assertTrue(quota(3)["blocked"]); self.assertFalse(quota(3, "plus")["blocked"])

    def test_privacy(self):
        self.assertEqual(privacy_check()["level"], "ok")
        self.assertEqual(privacy_check(("draft_calendar",))["level"], "warn")
        p = privacy_check(("over_budget", "late_notice"))
        self.assertEqual((p["level"], p["allowed"]), ("stop", False))
        self.assertEqual(privacy_check((), 13)["level"], "warn")

    def test_guard_all_flags(self):
        for f, (lv, msg) in GUARD.items():
            g = safety_guard(f)
            self.assertEqual(g["block"], lv == "stop"); self.assertTrue(msg)

    def test_no_fake_sick_helpers(self):
        txt = " ".join(str(v) for v in list(GUARD.values()) + [r[1] for r in REEL_SHOTS] + list(KINDS.values()))
        for bad in ("แกล้งป่วย", "ป่วยปลอม", "ใบรับรองแพทย์ปลอม", "fake sick"):
            self.assertNotIn(bad, txt)

    def test_custom_calendar_plan(self):
        p = plan_year(CUSTOM, PATTERN, 10)
        self.assertEqual((CUSTOM["status"], CUSTOM["weekday_count"], p["total_break_days"]), ("custom", 14, 37))


if __name__ == "__main__":
    unittest.main(verbosity=1)
