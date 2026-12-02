import unittest
from futureme import *
from fixtures import *

L = build_letter(AI_LETTER)
OPEN = default_open_at(SEALED_AT)
CAP = seal_capsule("cap_praew_2569", USER["id"], L, SEALED_AT, OPEN, PREDS, SNAP_2569)
SC = score_predictions(PREDS, ACTUAL, TEXT_MATCH)


class T(unittest.TestCase):
    def test_tables(self):
        self.assertEqual((len(HOPES), len(PREDICTIONS), len(SNAPSHOT), len(STYLES)), (11, 12, 6, 4))
        self.assertAlmostEqual(sum(f for _, _, f in REEL_SHOTS), 1.0)
        for k, q in PREDICTIONS.items():
            self.assertIn(q[2], ("number", "yesno", "choice", "text"), k)
            if q[2] == "number": self.assertTrue(q[3] and q[4] > 0, k)
            if q[2] == "choice": self.assertEqual(len(q[5]), 12)
        for f, (lv, msg) in GUARD.items(): self.assertIn(lv, ("ok", "warn", "stop")); self.assertTrue(msg)

    def test_redact_phone_id_bank_email_password(self):
        t, k = redact("โทร 081-234-5678 บัตร 1-2345-67890-12-3 บัญชี 123-4-56789-0 mail a.b@x.co รหัสผ่าน: abc123 จบ")
        self.assertEqual(k, ["phone", "id_card", "bank", "email", "password"])
        self.assertNotIn("5678", t); self.assertNotIn("abc123", t); self.assertTrue(t.endswith("จบ"))
        self.assertEqual(redact("ปีหน้าอยากไปญี่ปุ่น 3 ทริป ราคา 65 บาท"), ("ปีหน้าอยากไปญี่ปุ่น 3 ทริป ราคา 65 บาท", []))
        self.assertEqual(redact("ร้าน 02 123 4567")[1], ["phone"])

    def test_hero_letter(self):
        self.assertEqual((L["flags"], L["pii_found"], L["chars"], L["read_minutes"]), (["pii_redacted"], ["phone"], 377, 1))
        self.assertNotIn("081-234-5678", L["body_th"]); self.assertIn("[ซ่อน]", L["body_th"])
        self.assertEqual(L["hope_tags"], ["travel", "create", "pet"])

    def test_letter_lists_capped_and_hopes_filtered(self):
        x = dict(AI_LETTER, hopes=[str(i) for i in range(9)], hope_tags=["travel", "rocket", "pet", "home", "learn"])
        b = build_letter(x)
        self.assertEqual((len(b["hopes"]), b["hope_tags"]), (5, ["travel", "pet", "home"]))

    def test_short_letter(self):
        self.assertEqual(build_letter(AI_LETTER_SHORT)["flags"], ["too_short"])

    def test_crisis_letter_still_saves_with_support(self):
        b = build_letter(AI_LETTER_HEAVY)
        self.assertEqual(b["flags"], ["crisis_support"])
        self.assertIn("1323", safety_guard("crisis_support")["message_th"]); self.assertFalse(safety_guard("crisis_support")["block"])
        seal_capsule("c", "u", b, SEALED_AT, OPEN)   # does not raise

    def test_kid_letter(self):
        b = build_letter(AI_LETTER_KID, BRO["age"])
        self.assertEqual(b["flags"], ["pii_redacted", "kid_no_selfie"]); self.assertEqual(b["pii_found"], ["password"])
        self.assertNotIn("tonkla1234", b["body_th"])

    def test_open_new_year_eve(self):
        self.assertEqual(OPEN, "2027-12-31T20:00+07:00")
        self.assertEqual(default_open_at("2026-12-15T10:00+07:00"), "2027-12-31T20:00+07:00")
        self.assertEqual(default_open_at("2027-03-01T10:00+07:00"), "2027-12-31T20:00+07:00")

    def test_open_birthday_and_custom(self):
        self.assertEqual(default_open_at(NOW, "birthday", "05-14"), "2027-05-14T09:00+07:00")
        self.assertEqual(default_open_at(NOW, "birthday", "01-10"), "2028-01-10T09:00+07:00")   # < 30 days → next year
        self.assertEqual(default_open_at(NOW, "custom", custom="2031-12-31T20:00+07:00"), "2031-12-31T20:00+07:00")
        for bad in ("2027-01-10T10:00+07:00", "2040-01-01T10:00+07:00"):
            with self.assertRaises(ValueError): default_open_at(NOW, "custom", custom=bad)

    def test_seal(self):
        self.assertEqual((CAP["days_locked"], CAP["status"], CAP["predictions"], CAP["snapshot_items"], CAP["sealed_at"]),
                         (364, "sealed", 12, 6, "2027-01-01T00:00+07:00"))
        self.assertEqual(CAP["lock"], "server_key_release"); self.assertTrue(CAP["patient_badge"])
        with self.assertRaises(ValueError): seal_capsule("c", "u", L, SEALED_AT, "2027-01-15T10:00+07:00")

    def test_hints_tease_only(self):
        h = CAP["hints"]
        self.assertEqual([x["at"] for x in h], ["2027-04-02T19:00+07:00", "2027-07-02T19:00+07:00", "2027-10-01T19:00+07:00"])
        self.assertEqual([x["hope"] for x in h], ["travel", "create", "pet"])
        for x in h: self.assertNotIn("ญี่ปุ่น", x["text_th"])          # never leaks letter content
        self.assertIsNone(hint_schedule(SEALED_AT, OPEN, [])[0]["hope"])

    def test_countdown_phases(self):
        self.assertEqual(midnight_of(NOW), "2027-01-01T00:00+07:00")
        c = countdown(NOW, midnight_of(NOW))
        self.assertEqual((c["seconds_left"], c["h"], c["m"], c["phase"], c["label_th"]), (4800, 1, 20, "counting", "อีก 1 ชม. 20 นาที"))
        self.assertEqual(countdown("2026-12-31T23:10+07:00", midnight_of(NOW))["phase"], "last_hour")
        self.assertEqual(countdown("2026-12-31T23:59:30+07:00", midnight_of(NOW))["phase"], "final_minute")
        self.assertEqual(countdown("2026-12-31T23:59:53+07:00", midnight_of(NOW))["label_th"], "7!")
        self.assertEqual(countdown("2027-01-01T00:00:01+07:00", midnight_of(NOW))["phase"], "celebrate")

    def test_countdown_days(self):
        c = countdown(NOW, OPEN)
        self.assertEqual((c["d"], c["label_th"]), (364, "อีก 364 วัน 21 ชม. 20 นาที"))

    def test_lock(self):
        g = can_open(CAP, "2027-06-01T10:00+07:00")
        self.assertEqual((g["open"], g["reason"], g["flag"]), (False, "locked", "locked"))
        self.assertTrue(can_open(CAP, "2027-12-31T20:00+07:00")["open"])

    def test_early_open_cooldown(self):
        req = "2027-06-01T10:00+07:00"
        self.assertEqual(can_open(CAP, "2027-06-02T09:00+07:00", req)["wait_minutes"], 60)
        g = can_open(CAP, "2027-06-02T10:00+07:00", req)
        self.assertEqual((g["open"], g["reason"]), (True, "early"))

    def test_prediction_score(self):
        self.assertEqual((SC["answered"], SC["points"], SC["pct"], SC["title_th"]), (12, 9.0, 75, "เดาใกล้มาก 👏"))
        pts = {r["key"]: r["points"] for r in SC["rows"]}
        self.assertEqual((pts["kaprao_price"], pts["milk_tea_price"], pts["books"], pts["trips"]), (1.0, 0.5, 0.5, 1.0))
        self.assertEqual((pts["top_song"], pts["new_skill"], pts["happiest_month"]), (0.0, 1.0, 0.0))

    def test_score_titles_and_partial(self):
        self.assertEqual(score_predictions(PREDS, PREDS, {"top_song": True, "new_skill": True})["title_en"], "Knows-myself pro")
        self.assertEqual(score_predictions(PREDS, {})["answered"], 0)
        self.assertEqual(score_predictions({"same_phone": True}, {"same_phone": False})["title_th"], "ปีนี้เซอร์ไพรส์ตัวเอง 🎁")

    def test_snapshot_compare(self):
        s = snapshot_compare(SNAP_2569, SNAP_2570)
        self.assertEqual((s["went_up"], s["same"], s["biggest_th"]), (4, 2, "🧋 ชานมไข่มุก 50→55 บาท"))
        self.assertIn("ไม่ใช่ข้อมูลเศรษฐกิจ", s["note_th"])
        self.assertEqual(snapshot_compare({}, {})["rows"], [])

    def test_postcard_hero(self):
        p = postcard_request(L["hope_tags"], "watercolor", " ".join(AI_LETTER["hopes"]))
        self.assertEqual((p["claims_removed"], p["flags"], p["use_selfie"]), (["body"], ["ai_postcard", "claim_in_hope"], True))
        self.assertIn("same body", p["prompt_en"]); self.assertIn("weight change", p["negative_en"]); self.assertIn("money", p["negative_en"])
        self.assertNotIn("slim", p["prompt_en"].lower())
        self.assertIn("ไม่ใช่คำทำนาย", p["label_th"])

    def test_postcard_money_health_kid_and_default(self):
        p = postcard_request(["career"], "clay3d", "อยากรวย ถูกหวย หายป่วย", age=11)
        self.assertEqual(p["claims_removed"], ["health", "money"]); self.assertFalse(p["use_selfie"]); self.assertIn("kid_no_selfie", p["flags"])
        self.assertEqual(postcard_request([], "anime_soft")["hopes"], ["friends"])
        with self.assertRaises(ValueError): postcard_request(["travel"], "photoreal")

    def test_claim_words_no_false_positive(self):
        self.assertEqual(claim_kinds("อยากกินข้าวกับแม่ทุกเย็น รักษาสัญญากับตัวเอง"), [])

    def test_group(self):
        g = group_capsule(USER, [MOM, BRO, FRIEND], {"u_praew": 377, "u_jan": 210, "u_tonkla": 165}, NOW)
        self.assertEqual((g["count"], g["written"], g["waiting_th"], g["status"], g["seal_at"]), (4, 3, ["มิว"], "collecting", "2027-01-01T00:00+07:00"))
        self.assertEqual([m["needs_guardian"] for m in g["members"]], [False, False, True, False]); self.assertEqual(g["flags"], ["kid_no_selfie"])
        self.assertEqual(group_capsule(USER, [MOM], {"u_praew": 1, "u_jan": 1}, NOW)["status"], "ready")

    def test_group_full(self):
        many = [dict(FRIEND, id=f"u_{i}") for i in range(12)]
        with self.assertRaises(ValueError): group_capsule(USER, many, {}, NOW)
        self.assertEqual(group_capsule(USER, many[:11], {}, NOW)["count"], 12)

    def test_chain(self):
        c = capsule_chain(CHAIN_YEARS)
        self.assertEqual((c["streak"], c["best_streak"], len(c["badges"]), c["next_badge_th"], c["to_next"]), (3, 3, 3, "ห้าปีไม่ขาด 🌟", 2))
        b = capsule_chain([2020, 2022, 2023])
        self.assertEqual((b["streak"], b["best_streak"], [x["key"] for x in b["badges"]]), (2, 2, ["first_capsule", "two_years"]))
        self.assertEqual(capsule_chain([])["capsules"], 0)

    def test_reveal_on_time(self):
        r = reveal(CAP, L, REVEAL_NOW, PREDS, ACTUAL, TEXT_MATCH, SNAP_2569, SNAP_2570)
        self.assertEqual((r["opened"], r["days_waited"], r["score"]["pct"], r["patient_badge"]), (True, 364, 75, True))
        self.assertEqual(r["hopes"], ["เที่ยว", "งานสร้างสรรค์", "สัตว์เลี้ยง"]); self.assertIn("2028", r["write_back_th"])

    def test_reveal_locked_and_early(self):
        self.assertFalse(reveal(CAP, L, "2027-08-01T10:00+07:00", PREDS, ACTUAL)["opened"])
        r = reveal(CAP, L, "2027-08-02T10:00+07:00", PREDS, ACTUAL, early_request_at="2027-08-01T10:00+07:00")
        self.assertEqual((r["opened"], r["patient_badge"]), (True, False))

    def test_share_never_shows_content(self):
        s = share_card("sealed", capsule=CAP, now=NOW)
        self.assertEqual((s["title_th"], s["content_shown"]), ("ปิดผนึกแล้ว ⏳ เปิดอีกที 31 ธ.ค. 2570", False))
        self.assertIn("364", s["sub_th"])
        self.assertEqual(share_card("reveal_score", score=SC)["title_th"], "ทายตัวเองถูก 75%")
        with self.assertRaises(ValueError): share_card("sealed", capsule=CAP, now=NOW, include_content=True)
        with self.assertRaises(ValueError): share_card("letter")

    def test_reel(self):
        for s in (15, 24, 30):
            r = reel_plan(s)
            self.assertEqual((r["shots"][0]["start"], r["shots"][-1]["end"], len(r["shots"])), (0.0, float(s), 7))
        with self.assertRaises(ValueError): reel_plan(45)

    def test_quota(self):
        self.assertEqual((quota(2)["left"], quota(3)["blocked"], quota(5, "plus")["left"]), (1, True, 15))
        self.assertEqual((quota(0, capsules=1)["capsule_blocked"], quota(0, "plus", 3)["capsule_blocked"]), (True, False))

    def test_privacy(self):
        self.assertEqual(privacy_check()["level"], "ok")
        self.assertEqual(privacy_check((), 11)["flags"], ["kid_no_selfie"])
        self.assertFalse(privacy_check((), 6)["allowed"])
        p = privacy_check((), 27, sharing=True, include_content=True)
        self.assertEqual((p["allowed"], p["share_allowed"]), (False, False))
        self.assertEqual(privacy_check(("pii_redacted",))["level"], "warn")

    def test_guard_all_flags(self):
        for f, (lv, msg) in GUARD.items():
            self.assertEqual(safety_guard(f)["block"], lv == "stop")

    def test_timezone_naive_is_ict(self):
        self.assertEqual(countdown("2026-12-31T23:00", "2027-01-01T00:00")["seconds_left"], 3600)
        self.assertEqual(iso(parse("2026-12-31T16:00+00:00")), "2026-12-31T23:00+07:00")

    def test_deterministic(self):
        self.assertEqual(build_letter(AI_LETTER), L)
        self.assertEqual(seal_capsule("cap_praew_2569", USER["id"], L, SEALED_AT, OPEN, PREDS, SNAP_2569), CAP)


if __name__ == "__main__":
    unittest.main(verbosity=1)
