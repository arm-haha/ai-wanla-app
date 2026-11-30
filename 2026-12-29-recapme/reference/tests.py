import unittest
from recapme import *
from fixtures import *

L = clean_library(PHOTOS, YEAR)
ST = year_stats(PHOTOS, YEAR)
PE = persona(ST)
TM = top_moments(PHOTOS, YEAR)
CL = cleanup(PHOTOS, TODAY)


class T(unittest.TestCase):
    def test_tables(self):
        self.assertEqual((len(CATEGORIES), len(PERSONAS), len(SENSITIVE), len(SLIDES)), (9, 9, 6, 9))
        self.assertEqual(set(PERSONAS), set(CATEGORIES))
        self.assertAlmostEqual(sum(W.values()), 1.0)
        self.assertAlmostEqual(sum(f for _, _, f in REEL_SHOTS), 1.0)

    def test_fixture_deterministic(self):
        import fixtures
        self.assertEqual(fixtures._library(), PHOTOS)
        self.assertEqual(len(PHOTOS), 420 + 36 + 40 + 12 + 8)

    def test_clean_library(self):
        self.assertEqual((L["total"], L["kept"]), (516, 456))
        self.assertEqual(L["excluded"], {"other_year": 8, "sensitive": 12, "screenshot": 40})
        self.assertEqual(L["flag"], "sensitive_excluded")

    def test_sensitive_never_kept(self):
        self.assertFalse(any(p.get("sensitive") for p in L["items"]))
        self.assertFalse(any(p["kind"] == "screenshot" for p in L["items"]))

    def test_stats_counts(self):
        self.assertEqual((ST["total"], ST["photos"], ST["videos"], ST["be_year"]), (456, 427, 29, 2569))
        self.assertEqual(sum(ST["per_month"]), ST["total"])
        self.assertEqual((ST["busiest_month"], ST["per_month"][3], ST["quietest_month"]), (4, 63, 3))

    def test_stats_streak_and_days(self):
        self.assertEqual((ST["longest_streak"], ST["streak_start"], ST["days_with_photos"]), (18, "2026-04-11", 235))
        self.assertEqual((ST["top_day"], ST["top_day_count"]), ("2026-11-23", 8))

    def test_streak_helper(self):
        import datetime as d
        ds = [d.date(2026, 1, x) for x in (1, 2, 3, 5, 6, 7, 8, 20)]
        self.assertEqual(recapme_streak(ds), (4, d.date(2026, 1, 5)))

    def test_categories_and_provinces(self):
        self.assertEqual((ST["categories"][0]["key"], ST["categories"][0]["count"], ST["categories"][0]["share"]), ("food", 157, 0.344))
        self.assertEqual(sum(c["count"] for c in ST["categories"]), ST["total"])
        self.assertEqual((ST["provinces"], ST["top_provinces"][0]), (5, "เชียงใหม่"))

    def test_persona(self):
        self.assertEqual((PE["key"], PE["title_th"], PE["reason_th"], PE["runner_up"]), ("food", "สายกินตัวจริง", "34% ของรูปปีนี้คืออาหาร", "travel"))
        self.assertIsNone(persona(year_stats([], YEAR))["key"])

    def test_not_enough(self):
        st = year_stats(PHOTOS[:8], YEAR)
        self.assertEqual((st["enough"], st["flag"]), (False, "no_photos"))
        with self.assertRaises(ValueError):
            story_slides(st, persona(st), TM)
        self.assertTrue(safety_guard("no_photos")["block"])

    def test_moment_score_rules(self):
        p = dict(PHOTOS[0], kind="photo", sharp=0.3)
        self.assertEqual(moment_score(p), 0.0)
        self.assertEqual(moment_score(dict(p, kind="video", sharp=0.9)), 0.0)
        good = dict(p, sharp=1.0, exposure=0.55, smile=1.0, faces=4, category="travel")
        self.assertEqual(moment_score(good), 1.0)

    def test_top_moments(self):
        self.assertEqual((len(TM["picks"]), TM["filled"], TM["empty_months"]), (12, 12, []))
        ids = [p["photo_id"] for p in TM["picks"]]
        self.assertEqual(len(set(ids)), 12)
        by = {p["id"]: p for p in PHOTOS}
        for pk in TM["picks"]:
            ph = by[pk["photo_id"]]
            self.assertEqual(int(ph["taken"][5:7]), pk["month"])
            self.assertGreaterEqual(ph["sharp"], BLUR_MIN)
            self.assertIsNone(ph["sensitive"])

    def test_top_moments_best_of_month(self):
        for pk in TM["picks"]:
            m = pk["month"]
            best = max(moment_score(p) for p in L["items"] if int(p["taken"][5:7]) == m)
            self.assertEqual(pk["score"], best)

    def test_empty_month_placeholder(self):
        tm = top_moments([p for p in PHOTOS if not p["taken"].startswith("2026-03")], YEAR)
        self.assertEqual((tm["filled"], tm["empty_months"]), (11, [3]))
        c = collage(tm)
        self.assertTrue(c["slots"][2]["placeholder"])

    def test_collage_geometry(self):
        for lay, (cols, rows, w, h) in LAYOUTS.items():
            c = collage(TM, lay)
            self.assertEqual(len(c["slots"]), 12)
            for sl in c["slots"]:
                self.assertLessEqual(sl["x"] + sl["w"], w); self.assertLessEqual(sl["y"] + sl["h"], h)
        self.assertEqual(collage(TM)["title_th"], "12 โมเมนต์ปี 2569")
        with self.assertRaises(ValueError):
            collage(TM, "5x5")

    def test_story_slides(self):
        sl = story_slides(ST, PE, TM, "ฝ้าย")
        self.assertEqual((sl["count"], sl["seconds"]), (9, 24.5))
        heads = [x["headline_th"] for x in sl["slides"]]
        self.assertIn("ปีนี้เก็บโมเมนต์ไว้ 456 รูป", heads)
        self.assertIn("เดือนที่ถ่ายเยอะสุดคือ เมษายน (63 รูป)", heads)
        self.assertIn("ปีนี้คุณคือ… สายกินตัวจริง 🍜", heads)
        self.assertEqual(heads[-1], "ขอบคุณปี 2569 · สวัสดีปี 2570")

    def test_story_skips_places_without_location(self):
        st = year_stats([dict(p, province_th=None) for p in PHOTOS], YEAR)
        sl = story_slides(st, PE, TM)
        self.assertNotIn("places", [x["kind"] for x in sl["slides"]])
        self.assertEqual(sl["count"], 8)

    def test_cleanup_counts(self):
        self.assertEqual((CL["duplicates"], len(CL["duplicate_groups"]), CL["blurry"], CL["old_screenshots"], CL["big_videos"]), (36, 18, 77, 37, 16))
        self.assertEqual((CL["free_mb"], CL["free_gb"]), (433.1, 0.42))
        self.assertFalse(CL["auto_delete"]); self.assertEqual(CL["action"], "review")

    def test_cleanup_keeps_sharpest(self):
        by = {p["id"]: p for p in PHOTOS}
        for g in CL["duplicate_groups"]:
            k = by[g["keep"]]
            for r in g["remove"]:
                self.assertGreaterEqual(k["sharp"], by[r]["sharp"])
                self.assertEqual(by[r]["hash"], k["hash"])

    def test_cleanup_never_touches_sensitive_screens(self):
        # slips/chats are sensitive: excluded from recap but NOT suggested for deletion (user may need them)
        sens = {p["id"] for p in PHOTOS if p.get("sensitive")}
        allsug = {i for g in CL["duplicate_groups"] for i in g["remove"]}
        self.assertFalse(sens & allsug)

    def test_privacy_shield(self):
        ps = privacy_shield(L["items"])
        self.assertEqual((ps["faces_to_blur"], ps["strip_gps"], ps["location_level"], ps["sensitive_shared"]), (105, True, "province", 0))
        self.assertEqual(ps["flags"], ["location_precise", "others_faces"])
        ps2 = privacy_shield(L["items"], consented=FRIENDS)
        self.assertLess(ps2["faces_to_blur"], 105)
        self.assertIn("minor_in_photo", privacy_shield([], kids_present=True)["flags"])

    def test_people_card(self):
        c = people_card("แก๊งเพื่อน", FRIENDS, PHOTOS)
        self.assertEqual((c["photos"], c["first"], c["last"], c["show_faces"], c["flag"]), (40, "2026-01-19", "2026-12-28", False, "no_consent_card"))
        self.assertTrue(people_card("ครอบครัว", FAMILY, PHOTOS, True)["show_faces"])
        with self.assertRaises(ValueError):
            people_card("ว่าง", ["nope"], PHOTOS)

    def test_year_vs_year(self):
        y = year_vs_year(ST, year_stats(PREV, 2025))
        self.assertEqual((y["total_delta"], y["total_pct"], y["line_th"]), (120, 36, "ถ่ายมากกว่าปีก่อน 36%"))
        self.assertIn("น้อยกว่า", year_vs_year(year_stats(PREV, 2025), ST)["line_th"])

    def test_on_this_day(self):
        o = on_this_day(PHOTOS, TODAY)
        self.assertEqual((o["target"], o["photo_ids"], o["notify"]), ("2025-12-29", ["o07"], True))
        self.assertEqual(on_this_day(PHOTOS, "2026-02-01")["notify"], False)
        self.assertEqual(on_this_day(PHOTOS, "2028-02-29")["target"], "2027-02-28")

    def test_caption_facts_only_code_numbers(self):
        f = caption_facts(ST, PE)
        self.assertEqual(f, {"be_year": 2569, "total": 456, "busiest_th": "เมษายน", "streak": 18, "provinces": 5, "persona_th": "สายกินตัวจริง", "top_th": "อาหาร"})

    def test_share_cards(self):
        self.assertEqual(share_card("summary", ST, PE)["title_th"], "ปี 2569 ของฉัน: 456 รูป 5 จังหวัด")
        self.assertEqual(share_card("persona", ST, PE)["size"], "1080x1920")
        for k in ("summary", "top12", "persona"):
            c = share_card(k, ST, PE)
            self.assertTrue(c["gps_stripped"] and c["faces_blurred"] and c["sensitive_hidden"])
        with self.assertRaises(ValueError):
            share_card("raw", ST, PE)

    def test_reel_plan(self):
        r = reel_plan(24)
        self.assertEqual((r["shots"][0]["start"], r["shots"][-1]["end"], len(r["shots"])), (0.0, 24.0, 7))
        with self.assertRaises(ValueError):
            reel_plan(10)

    def test_quota(self):
        self.assertEqual(quota(1), {"plan": "free", "recaps_per_day": 2, "used": 1, "left": 1, "blocked": False})
        self.assertTrue(quota(2)["blocked"]); self.assertFalse(quota(2, "plus")["blocked"])

    def test_privacy_check(self):
        self.assertEqual(privacy_check()["level"], "ok")
        self.assertEqual(privacy_check(("others_faces", "location_precise"))["level"], "warn")
        self.assertEqual(privacy_check(("no_photos",))["allowed"], False)
        self.assertEqual(privacy_check((), 12)["level"], "warn")

    def test_guard_all_flags(self):
        for f, (lv, msg) in GUARD.items():
            self.assertEqual(safety_guard(f)["block"], lv == "stop"); self.assertTrue(msg)


def recapme_streak(ds):
    import recapme
    return recapme._streak(ds)


if __name__ == "__main__":
    unittest.main(verbosity=1)
