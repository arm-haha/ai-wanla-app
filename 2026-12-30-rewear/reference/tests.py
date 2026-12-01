import unittest
from rewear import *
from fixtures import *

TOOLS_U = USER["tools"]
CS = closet_sort(CLOSET)
ECO = eco_impact(CLOSET, CS)


class T(unittest.TestCase):
    def test_tables(self):
        self.assertEqual((len(GARMENTS), len(FIBERS), len(PROJECTS), len(DECISIONS)), (7, 6, 18, 5))
        self.assertAlmostEqual(sum(W.values()), 1.0)
        self.assertAlmostEqual(sum(f for _, _, f in REEL_SHOTS), 1.0)
        for k, p in PROJECTS.items():
            self.assertTrue(set(p[3]) <= set(GARMENTS), k); self.assertIn(p[4], SEW); self.assertTrue(set(p[10]) <= set(TOOLS), k)
            self.assertIn(SEW_TOOL[p[4]], p[10], k); self.assertGreaterEqual(len(p[11]), 2, k); self.assertGreater(p[8], p[7], k)

    def test_every_garment_has_projects(self):
        for g in GARMENTS:
            self.assertGreaterEqual(sum(1 for p in PROJECTS.values() if g in p[3]), 3, g)

    def test_hero_match_tshirt(self):
        m = match_projects(BY["i01"], 1, TOOLS_U)
        self.assertEqual([x["project"] for x in m["matches"]], ["tote_bag", "crop_top", "pillow_cover"])
        self.assertEqual((m["matches"][0]["score"], m["matches"][0]["save_thb"], m["total_fit"]), (0.684, 199, 8))
        self.assertEqual(m["flags"], ["brand_logo_resale"])

    def test_match_sorted_and_top(self):
        m = match_projects(BY["i08"], 1, TOOLS_U, top=10)
        sc = [x["score"] for x in m["matches"]]
        self.assertEqual(sc, sorted(sc, reverse=True)); self.assertEqual(len(m["matches"]), m["total_fit"])

    def test_skill_filter(self):
        m = match_projects(BY["i14"], 1, TOOLS_U)
        self.assertEqual(m["skipped"]["skill"], 4)
        self.assertFalse(any(x["skill"] > 1 for x in m["matches"]))
        pro = match_projects(BY["i14"], 3, MOM["tools"])
        self.assertEqual([x["project"] for x in pro["matches"]], ["denim_shorts", "jeans_tote", "bucket_hat"])

    def test_tools_filter_no_machine(self):
        m = match_projects(BY["i14"], 3, ("scissors", "needle"), top=20)
        self.assertFalse(any(x["sew"] == "machine" for x in m["matches"]))
        self.assertGreater(m["skipped"]["tools"], 0)

    def test_no_sew_mode(self):
        m = match_projects(BY["i01"], 1, TOOLS_U, no_sew=True)
        self.assertEqual([x["project"] for x in m["matches"]], ["tote_bag", "crop_top", "plant_hanger"])
        self.assertTrue(all(x["sew"] == "none" for x in m["matches"]))

    def test_fabric_limits(self):
        self.assertFalse(cut_plan(BY["i03"], "jeans_tote")["fits"])      # torn jeans: 50% usable → tote doesn't fit
        self.assertTrue(cut_plan(BY["i14"], "jeans_tote")["fits"])
        self.assertEqual(match_projects(BY["i12"], 1, TOOLS_U)["skipped"]["fabric"], 7)

    def test_no_match_flag(self):
        tiny = dict(BY["i12"], usable=0.05)
        m = match_projects(tiny, 1, TOOLS_U)
        self.assertEqual((m["matches"], m["flags"]), ([], ["no_match"]))

    def test_cut_plan_tote(self):
        cp = cut_plan(BY["i01"], "tote_bag")
        self.assertEqual((cp["panel_cm"], cp["panels"], len(cp["pieces"]), cp["waste_pct"]), ([50, 63], 2, 2, 8.6))
        self.assertEqual([p["panel"] for p in cp["pieces"]], [0, 1])

    def test_cut_plan_inside_panels(self):
        for it in CLOSET:
            for k, p in PROJECTS.items():
                if it["garment"] not in p[3]:
                    continue
                cp = cut_plan(it, k)
                for pc in cp["pieces"]:
                    self.assertLessEqual(pc["x"] + pc["w"], cp["panel_cm"][0]); self.assertLessEqual(pc["y"] + pc["h"], cp["panel_cm"][1])
                    self.assertLess(pc["panel"], cp["panels"]); self.assertLessEqual(pc["nx"] + pc["nw"], 1.0001)
                if cp["fits"]:
                    self.assertEqual(len(cp["pieces"]), sum(q for *_, q in p[9]))

    def test_cut_plan_no_overlap(self):
        cp = cut_plan(BY["i14"], "jeans_tote")
        ps = cp["pieces"]
        for i in range(len(ps)):
            for j in range(i + 1, len(ps)):
                a, b = ps[i], ps[j]
                if a["panel"] != b["panel"]:
                    continue
                self.assertTrue(a["x"] + a["w"] <= b["x"] or b["x"] + b["w"] <= a["x"] or a["y"] + a["h"] <= b["y"] or b["y"] + b["h"] <= a["y"])

    def test_rotation(self):
        it = dict(BY["i01"], garment="towel")                            # 70x126 panel
        cp = cut_plan(it, "rag_set")
        self.assertTrue(cp["fits"]); self.assertEqual(len(cp["pieces"]), 4)

    def test_step_guide(self):
        g = step_guide("tote_bag")
        self.assertEqual((len(g["steps"]), g["total_minutes"], g["flags"]), (4, 15, []))
        for k in PROJECTS:
            self.assertEqual(step_guide(k)["total_minutes"], PROJECTS[k][6], k)

    def test_step_flags(self):
        self.assertIn("heat_tool", step_guide("bucket_hat")["flags"])
        self.assertIn("pet_safety", step_guide("pet_toy")["flags"])
        self.assertIn("kid_with_tools", step_guide("tote_bag", age=KID["age"])["flags"])
        self.assertNotIn("kid_with_tools", step_guide("tote_bag", age=USER["age"])["flags"])

    def test_render_request(self):
        r = render_request(BY["i01"], "tote_bag")
        self.assertIn("white", r["prompt_en"]); self.assertIn("event print", r["prompt_en"])
        self.assertEqual((r["size"], r["crop_person"], r["flags"]), ("1080x1350", False, ["render_preview"]))
        self.assertIn("faces", r["negative_en"])
        r2 = render_request(BY["i14"], "denim_shorts")
        self.assertEqual((r2["crop_person"], r2["flags"]), (True, ["render_preview", "face_in_photo"]))

    def test_decisions(self):
        d = {r["item_id"]: r["decision"] for r in CS["items"]}
        self.assertEqual([d[k] for k in ("i01", "i02", "i04", "i07", "i09", "i12", "i13")],
                         ["upcycle", "sell", "keep", "keep", "donate", "recycle", "sell"])

    def test_closet_counts(self):
        self.assertEqual(CS["counts"], {"keep": 3, "sell": 2, "donate": 2, "upcycle": 6, "recycle": 1})
        self.assertEqual((CS["total"], CS["leaving_closet"], CS["space_freed_pct"], CS["sell_value_thb"]), (14, 11, 79, 1150))
        self.assertEqual(sum(CS["counts"].values()), CS["total"])

    def test_sentimental_never_cut_by_default(self):
        self.assertEqual(decide(BY["i04"])[0], "keep")
        self.assertIn("sentimental_item", match_projects(BY["i04"], 1, TOOLS_U)["flags"])

    def test_stain_flag(self):
        self.assertIn("stain_unknown", match_projects(BY["i11"], 1, TOOLS_U)["flags"])

    def test_sell_threshold(self):
        it = dict(BY["i02"], resale_thb=SELL_MIN_THB - 1)
        self.assertEqual(decide(it)[0], "donate")
        self.assertEqual(decide(dict(it, resale_thb=SELL_MIN_THB))[0], "sell")

    def test_eco(self):
        self.assertEqual((ECO["items"], ECO["kg_diverted"], ECO["water_l"], ECO["co2_kg"], ECO["showers_equiv"]), (10, 4.14, 16430, 19.3, 252))
        self.assertTrue(ECO["estimate"]); self.assertIn("16,430", ECO["line_th"])

    def test_eco_keep_all_zero(self):
        cs = closet_sort([BY["i07"], BY["i08"]])
        e = eco_impact(CLOSET, cs)
        self.assertEqual((e["items"], e["kg_diverted"], e["water_l"]), (0, 0.0, 0))

    def test_savings(self):
        s = savings([e["project"] for e in LOG])
        self.assertEqual((s["projects"], s["spent_thb"], s["buy_new_thb"], s["saved_thb"], s["minutes"]), (5, 10, 866, 856, 75))

    def test_challenge(self):
        c = challenge(LOG, TODAY)
        self.assertEqual((c["projects"], c["week_streak"], c["best_streak"], c["this_week_done"]), (5, 5, 5, True))
        self.assertEqual([b["key"] for b in c["badges"]], ["first_cut", "trio", "maker"])
        self.assertEqual((c["next_badge_th"], c["to_next"]), ("ตู้เสื้อผ้า Zero-Waste 🌏", 5))

    def test_challenge_broken_streak(self):
        c = challenge(LOG[:3], "2027-01-06")
        self.assertEqual((c["week_streak"], c["best_streak"], c["this_week_done"]), (0, 3, False))
        e = challenge([], TODAY)
        self.assertEqual((e["projects"], e["week_streak"], e["badges"]), (0, 0, []))

    def test_share_cards(self):
        a = share_card("before_after", item=BY["i01"], project="tote_bag")
        self.assertEqual(a["title_th"], "จากเสื้อยืดเก่า → ถุงผ้าเสื้อยืด ไม่ต้องเย็บ 🛍️"); self.assertTrue(a["ai_preview_label"])
        b = share_card("closet_clear", sort=CS)
        self.assertEqual(b["title_th"], "เคลียร์ตู้รับปีใหม่: ออกจากตู้ 11 จาก 14 ชิ้น")
        c = share_card("eco", eco=ECO); self.assertIn("16,430", c["title_th"])
        with self.assertRaises(ValueError):
            share_card("x")

    def test_reel(self):
        for s in (15, 24, 30):
            r = reel_plan(s)
            self.assertEqual((r["shots"][0]["start"], r["shots"][-1]["end"], len(r["shots"])), (0.0, float(s), 7))
        with self.assertRaises(ValueError):
            reel_plan(40)

    def test_quota(self):
        self.assertEqual((quota(2)["left"], quota(3)["blocked"], quota(5, "plus")["left"]), (1, True, 25))

    def test_privacy(self):
        self.assertEqual(privacy_check()["level"], "ok")
        self.assertEqual(privacy_check(("face_in_photo",))["share_allowed"], False)
        self.assertEqual(privacy_check((), KID["age"])["flags"], ["kid_with_tools"])
        self.assertEqual(privacy_check((), 7)["allowed"], False)

    def test_guard_all_flags(self):
        for f, (lv, msg) in GUARD.items():
            self.assertEqual(safety_guard(f)["block"], lv == "stop"); self.assertTrue(msg)

    def test_tag_to_item(self):
        it = tag_to_item(TAGS[0], "n1", "เสื้อวิ่ง")
        self.assertEqual((it["usable"], it["garment"], it["logo"]), (0.9, "tshirt", True))
        self.assertEqual(tag_to_item(TAGS[3], "n2", "เสื้อขาด")["usable"], 0.15)
        self.assertEqual(decide(tag_to_item(TAGS[3], "n2", "เสื้อขาด"))[0], "recycle")

    def test_deterministic(self):
        self.assertEqual(closet_sort(CLOSET), CS)
        self.assertEqual(match_projects(BY["i01"], 1, TOOLS_U), match_projects(BY["i01"], 1, TOOLS_U))


if __name__ == "__main__":
    unittest.main(verbosity=1)
