import unittest
from blesscard import *
from fixtures import *

BP = build_blessing(AI_PARENT, "parent")
BB = build_blessing(AI_BOSS, "boss")
BATCH = batch_cards(CONTACTS, "gold_lucky", {"parent": BP, "boss": BB})
TR = tracker(CONTACTS, SENT, RECEIVED, NOW)


class T(unittest.TestCase):
    def test_tables(self):
        self.assertEqual((len(STYLES), len(RECIPIENTS), len(TONES), len(THEMES), len(WEEKDAY)), (8, 10, 4, 8, 7))
        self.assertAlmostEqual(sum(f for _, _, f in REEL_SHOTS), 1.0)
        for k, r in RECIPIENTS.items(): self.assertIn(r[2], ("polite", "formal", "casual"), k); self.assertIn(r[3], TONES, k)
        for f, (lv, msg) in GUARD.items(): self.assertIn(lv, ("ok", "warn", "stop")); self.assertTrue(msg)
        self.assertEqual(len({s[4] for s in STYLES.values()}), 5)

    def test_thai_len_ignores_marks(self):
        self.assertEqual(thai_len("สวัสดี"), 4)          # ส ว ส ด  (ั and ี take no width)
        self.assertEqual(thai_len("ปู่"), 1)
        self.assertEqual(thai_len("Happy"), 5)

    def test_display_name_prefix(self):
        self.assertEqual(display_name("จันทร์", "parent"), "คุณจันทร์")
        self.assertEqual(display_name("คุณแม่จันทร์", "parent"), "คุณแม่จันทร์")
        self.assertEqual(display_name(" ป้า  แดง 🎉", "relative"), "ป้า แดง")
        self.assertEqual(display_name("จอย", "friend"), "จอย")
        self.assertEqual(display_name("ปรีชา", "teacher"), "อาจารย์ปรีชา")
        self.assertEqual(display_name("ร้านกาแฟ", "customer", "ทีม"), "ทีมร้านกาแฟ")
        self.assertEqual(display_name("  ", "friend"), "")

    def test_fit_name(self):
        self.assertEqual(fit_name("คุณแม่จันทร์"), (96, False))
        size, long_ = fit_name("คุณสมศักดิ์ศรีวิไลวรรณประเสริฐกุลชัย")
        self.assertLess(size, 96); self.assertGreaterEqual(size, 44); self.assertTrue(long_)

    def test_parent_blessing_polite_and_slang_removed(self):
        self.assertEqual(BP["register"], "polite"); self.assertEqual(BP["flags"], ["slang_to_elder"])
        self.assertNotIn("555", BP["options"][1]["text_th"]); self.assertTrue(BP["options"][1]["text_th"].endswith("ค่ะ"))
        self.assertEqual(len(BP["options"]), 3)

    def test_ending_added_before_emoji_not_doubled(self):
        b = build_blessing({"options": [{"text_th": "สวัสดีปีใหม่ ขอให้สุขภาพแข็งแรง 🌼", "themes": []},
                                        {"text_th": "สวัสดีปีใหม่ค่ะ 🙏", "themes": []}]}, "grandparent")
        self.assertEqual(b["options"][0]["text_th"], "สวัสดีปีใหม่ ขอให้สุขภาพแข็งแรงค่ะ 🌼")
        self.assertEqual(b["options"][1]["text_th"], "สวัสดีปีใหม่ค่ะ 🙏")
        m = build_blessing({"options": [{"text_th": "สวัสดีปีใหม่ ขอให้สุขภาพแข็งแรง", "themes": []}]}, "boss", sender_ending="ครับ")
        self.assertTrue(m["options"][0]["text_th"].endswith("แข็งแรงครับ"))

    def test_boss_slang_and_combining_marks_safe(self):
        t = BB["options"][1]["text_th"]
        self.assertNotIn("เว้ย", t); self.assertTrue(t.endswith("สักทีค่ะ"))
        self.assertEqual(BB["tone"], "formal")

    def test_slang_not_matched_inside_words(self):
        b = build_blessing({"options": [{"text_th": "ขอให้คุณยายแก่ไปอย่างแข็งแรง ค้นกูเกิลไม่ต้องเลย", "themes": []}]}, "grandparent")
        self.assertEqual(b["flags"], [])

    def test_friend_casual_keeps_slang_but_fixes_guarantee(self):
        b = build_blessing(AI_FRIEND, "friend")
        self.assertIn("555", b["options"][0]["text_th"]); self.assertEqual(b["flags"], ["guarantee_claim"])
        self.assertNotIn("หวย", b["options"][1]["text_th"]); self.assertNotIn("100%", b["options"][1]["text_th"])
        self.assertIn("โชคดี", b["options"][1]["text_th"])

    def test_chain_letter_cut(self):
        b = build_blessing(AI_CHAIN, "relative")
        self.assertIn("chain_letter", b["flags"]); self.assertNotIn("ส่งต่อ", b["options"][0]["text_th"])
        self.assertTrue(b["options"][0]["text_th"].startswith("สวัสดีปีใหม่ ขอให้ร่ำรวยเงินทอง"))
        self.assertTrue(safety_guard("chain_letter")["block"])

    def test_too_long_capped(self):
        b = build_blessing(AI_LONG, "friend", "short")
        self.assertEqual(b["flags"], ["too_long"]); self.assertLessEqual(b["options"][0]["cells"], 71)
        self.assertTrue(b["options"][0]["text_th"].endswith("…"))

    def test_options_capped_and_themes_filtered(self):
        ai = {"options": [{"text_th": "สวัสดีปีใหม่ " + str(i), "themes": ["health", "rocket", "love", "work", "study"]} for i in range(5)]}
        b = build_blessing(ai, "friend")
        self.assertEqual(len(b["options"]), 3); self.assertEqual(b["options"][0]["themes"], ["health", "love", "work"])

    def test_fallback_personal_and_polite(self):
        f = fallback_blessing("parent", "heartfelt", ["health", "family"], "คุณแม่จันทร์")
        t = f["options"][0]["text_th"]
        self.assertIn("คุณแม่จันทร์", t); self.assertIn("สุขภาพแข็งแรง", t); self.assertIn("2570", t); self.assertIn("ค่ะ", t)
        self.assertEqual(f["options"][0]["text_en"], "Happy New Year 2027! Wishing you good health and a warm family.")
        self.assertEqual(fallback_blessing("friend", "funny", [])["options"][0]["themes"], ["health", "happy"])
        self.assertLessEqual(fallback_blessing("colleague", "short", ["work"])["options"][0]["cells"], 70)

    def test_photo_check(self):
        self.assertEqual(photo_check(PHOTO_FAMILY)["flags"], ["others_consent", "kid_in_photo"])
        self.assertEqual(photo_check(PHOTO_FAMILY, consent_others=True)["flags"], ["kid_in_photo"])
        self.assertEqual(photo_check(PHOTO_SELFIE)["flags"], [])
        self.assertFalse(photo_check(PHOTO_CELEB)["allowed"])
        self.assertEqual(photo_check(PHOTO_LOGO)["flags"], ["logo_in_photo"])
        self.assertEqual(photo_check(None)["flags"], ["no_photo"])

    def test_card_request_no_text_from_model(self):
        c = card_request("gold_lucky", PHOTO_FAMILY, "คุณแม่จันทร์", BP["options"][0]["text_th"], sender="มายด์")
        self.assertEqual(c["text_by"], "app_overlay"); self.assertIn("Do not draw any text", c["prompt_en"])
        self.assertIn("exact face", c["prompt_en"]); self.assertIn("skin whitening", c["negative_en"])
        self.assertEqual([o["slot"] for o in c["overlay"]], ["title", "name", "message", "sender"])
        self.assertEqual(c["overlay"][0]["text"], "สวัสดีปีใหม่ 2570"); self.assertEqual(c["overlay"][3]["text"], "จาก มายด์")
        self.assertEqual(c["flags"], ["ai_image", "others_consent", "kid_in_photo"])

    def test_card_request_celebrity_blocked_and_no_photo(self):
        c = card_request("fireworks", PHOTO_CELEB, "จอย", "สวัสดีปีใหม่")
        self.assertFalse(c["allowed"]); self.assertFalse(c["use_photo"]); self.assertIn("celebrity_or_royal", c["flags"])
        n = card_request("thai_flower", None, "", "สวัสดีปีใหม่")
        self.assertFalse(n["use_photo"]); self.assertIn("no people", n["prompt_en"]); self.assertEqual(len(n["overlay"]), 2)
        with self.assertRaises(ValueError): card_request("neon", None, "", "x")

    def test_long_message_smaller_font(self):
        c = card_request("watercolor", None, "จอย", "ก" * 120)
        self.assertEqual(c["overlay"][2]["size"], 32)

    def test_batch_25_cards(self):
        self.assertEqual(BATCH["count"], 25); self.assertEqual(BATCH["flags"], [])
        self.assertEqual(BATCH["by_rel"]["friend"], 8); self.assertEqual(BATCH["zip_name"], "blesscard_2570_25cards.zip")
        self.assertEqual(BATCH["cards"][0]["file"], "01_คุณแม่จันทร์.png")
        self.assertEqual(BATCH["cards"][5]["display_name"], "คุณวิภา")
        self.assertEqual(BATCH["cards"][13]["display_name"], "ทีมร้านกาแฟบ้านสวน")

    def test_batch_messages_vary_per_relationship(self):
        self.assertNotEqual(BATCH["cards"][0]["message_th"], BATCH["cards"][1]["message_th"])
        self.assertIn(BATCH["cards"][5]["message_th"], [o["text_th"] for o in BB["options"]])

    def test_batch_dedupe_and_cap(self):
        b = batch_cards([{"id": "a", "name": "จอย", "rel": "friend"}, {"id": "b", "name": "จอย 🎉", "rel": "friend"}], "pop_art", {})
        self.assertEqual((b["count"], b["flags"]), (1, ["duplicate_name"]))
        many = [{"id": str(i), "name": f"เพื่อน{i}", "rel": "friend"} for i in range(60)]
        b = batch_cards(many, "pop_art", {})
        self.assertEqual(b["count"], 50); self.assertIn("batch_full", b["flags"])

    def test_animate_plan(self):
        a = animate_plan("fireworks")
        self.assertEqual((a["frames"], a["particle"], a["loop"]), (180, "fireworks", True))
        self.assertEqual([x["layer"] for x in a["timeline"]], ["background", "particles", "title", "name", "message"])
        self.assertEqual(a["timeline"][4]["start"], 3.0)
        self.assertEqual(animate_plan("thai_flower", 6, {"source": "own_recording", "seconds": 40})["voice"]["seconds"], 15)
        with self.assertRaises(ValueError): animate_plan("fireworks", 12)

    def test_voice_clone_blocked(self):
        a = animate_plan("gold_lucky", 6, {"source": "clone_of_mom", "seconds": 10})
        self.assertEqual((a["voice"], a["flags"]), (None, ["voice_clone"])); self.assertTrue(safety_guard("voice_clone")["block"])

    def test_tracker(self):
        self.assertEqual((TR["total"], TR["sent"], TR["pct"], TR["badge_th"]), (25, 18, 72, "ส่งแล้ว 18/25"))
        self.assertEqual(TR["reply_needed"], ["ต้น", "มิ้นท์", "เบียร์"])
        self.assertEqual(TR["pending_by_group"]["ญาติผู้ใหญ่"], ["ลุงชัย"]); self.assertEqual(len(TR["pending_by_group"]["เพื่อน"]), 6)
        self.assertEqual(TR["next_reminder"], "2027-01-01T08:00+07:00")

    def test_tracker_done_and_late_reminder(self):
        d = tracker(CONTACTS, {c["id"] for c in CONTACTS}, set(), NOW)
        self.assertTrue(d["done"]); self.assertIsNone(d["next_reminder"]); self.assertEqual(d["badge_th"], "ส่งครบทุกคนแล้ว 🎉")
        self.assertEqual(tracker(CONTACTS, SENT, set(), "2027-01-01T09:30")["next_reminder"], "2027-01-02T08:00+07:00")
        self.assertEqual(tracker([], set(), set(), NOW)["pct"], 0)

    def test_reply_options(self):
        f = reply_options(INCOMING_FORMAL, "friend"); c = reply_options(INCOMING_CASUAL, "friend")
        self.assertEqual((f["register"], c["register"]), ("formal", "casual"))
        self.assertEqual(len(f["replies"]), 3); self.assertIn("ขอบพระคุณ", f["replies"][0])
        self.assertEqual(reply_options("แฮปปี้นิวเยียร์", "boss")["register"], "formal")

    def test_daily_card_weekday_colours(self):
        d = daily_card(TODAY)
        self.assertEqual((d["weekday_th"], d["color_th"], d["flower_th"], d["title_th"]), ("ศุกร์", "ฟ้า", "อัญชัน", "สวัสดีวันศุกร์"))
        self.assertEqual(daily_card("2027-01-03")["color_th"], "แดง"); self.assertEqual(daily_card("2027-01-04")["color_th"], "เหลือง")
        self.assertIn("no text", d["prompt_en"]); self.assertTrue(d["big_text"])

    def test_next_occasions(self):
        o = next_occasions(TODAY, BIRTHDAYS)
        self.assertEqual([x["key"] for x in o], ["new_year", "children", "teacher", "birthday", "chinese_new_year"])
        self.assertEqual(o[1]["date"], "2027-01-09"); self.assertEqual(o[3]["name_th"], "วันเกิดแม่จันทร์")
        self.assertEqual(o[4]["remind_at"], "2027-02-05T19:00+07:00")

    def test_occasions_birthday_rolls_over(self):
        o = next_occasions("2027-12-27", BIRTHDAYS, 3)
        self.assertEqual([x["name_th"] for x in o], ["วันเกิดภูมิ", "สวัสดีปีใหม่ 2571", "วันเกิดแม่จันทร์"])
        self.assertEqual(o[2]["date"], "2028-01-20")

    def test_children_day_is_second_saturday(self):
        import datetime
        d = datetime.date.fromisoformat([x for x in OCCASIONS if x[1] == "children"][0][0])
        self.assertEqual((d.weekday(), (d.day - 1) // 7), (5, 1))

    def test_group_card(self):
        g = group_card(["a", "b", "c", "d"], ["มายด์", "ภูมิ", " ", "แม่จันทร์"])
        self.assertEqual((g["grid"], g["signers"]), ([2, 2], ["มายด์", "ภูมิ", "แม่จันทร์"]))
        self.assertEqual(g["signature_th"], "จาก มายด์ · ภูมิ · แม่จันทร์")
        self.assertEqual(group_card(["a"], [], "ครอบครัวใจดี")["signature_th"], "จาก ครอบครัวใจดี")
        with self.assertRaises(ValueError): group_card([], [])
        with self.assertRaises(ValueError): group_card(list("abcdefg"), [])

    def test_share_card_hides_names(self):
        s = share_card(BATCH, TR)
        self.assertFalse(s["shows_names"]); self.assertEqual(s["title_th"], "ปีนี้ส่งการ์ดปีใหม่ 18 ใบ 💌")

    def test_reel_plan(self):
        r = reel_plan(24)
        self.assertEqual((r["ratio"], len(r["shots"]), r["shots"][-1]["end"]), ("9:16", 7, 24.0))
        self.assertIn("BLESS", r["shots"][-1]["caption_th"])
        for a, b in zip(r["shots"], r["shots"][1:]): self.assertEqual(a["end"], b["start"])
        with self.assertRaises(ValueError): reel_plan(40)

    def test_quota(self):
        self.assertEqual(quota(3)["left"], 7); self.assertTrue(quota(10)["blocked"]); self.assertEqual(quota(10)["flag"], "daily_quota")
        self.assertFalse(quota(10, "plus")["blocked"]); self.assertTrue(quota(10)["theme_cards_unlimited"])

    def test_privacy_levels(self):
        self.assertEqual(privacy_check([])["level"], "ok")
        self.assertEqual(privacy_check(["ai_image", "kid_in_photo"])["level"], "warn")
        p = privacy_check(["others_consent", "celebrity_or_royal"])
        self.assertEqual((p["level"], p["allowed"]), ("stop", False)); self.assertEqual(len(p["messages_th"]), 2)

    def test_safety_guard_all(self):
        for f in GUARD:
            g = safety_guard(f); self.assertEqual(g["block"], GUARD[f][0] == "stop")
        self.assertIn("สถาบัน", safety_guard("celebrity_or_royal")["message_th"])

    def test_deterministic(self):
        self.assertEqual(batch_cards(CONTACTS, "gold_lucky", {"parent": BP, "boss": BB}), BATCH)
        self.assertEqual(build_blessing(AI_PARENT, "parent"), BP)


if __name__ == "__main__":
    unittest.main(verbosity=1)
