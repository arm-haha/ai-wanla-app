"""LeaveHack — deterministic reference logic (ลาน้อย หยุดยาว วางแผนวันลาทั้งปี 2570).

AI only reads a photo of a company holiday notice into a draft list (A1) and polishes wording (A2–A5).
Every date, bridge, leave count, plan, balance, message template, ICS file and guard here is plain code:
same input → same output. Holiday data = Bank of Thailand notice 37/2569 (financial-institution holidays 2570),
which was the only official 2570 list at time of writing; the government list is a rule-based DRAFT until the
Cabinet announces it. Users must always confirm with their own employer's calendar.
"""
import datetime as _dt

BE_OFFSET = 543
WEEKDAYS_TH = ["จันทร์", "อังคาร", "พุธ", "พฤหัสบดี", "ศุกร์", "เสาร์", "อาทิตย์"]
WD_SHORT = ["จ.", "อ.", "พ.", "พฤ.", "ศ.", "ส.", "อา."]
MONTHS_TH = ["ม.ค.", "ก.พ.", "มี.ค.", "เม.ย.", "พ.ค.", "มิ.ย.", "ก.ค.", "ส.ค.", "ก.ย.", "ต.ค.", "พ.ย.", "ธ.ค."]
MONTHS_EN = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

# date, name_th, name_en  — Bank of Thailand notice 37/2569 (Royal Gazette 25 Aug 2569) + the weekend originals they replace
BOT_2570 = [
    ("2027-01-01", "วันขึ้นปีใหม่", "New Year's Day"),
    ("2027-02-21", "วันมาฆบูชา", "Makha Bucha"),
    ("2027-02-22", "ชดเชยวันมาฆบูชา", "Makha Bucha (substitute)"),
    ("2027-04-06", "วันจักรี", "Chakri Day"),
    ("2027-04-13", "วันสงกรานต์", "Songkran"),
    ("2027-04-14", "วันสงกรานต์", "Songkran"),
    ("2027-04-15", "วันสงกรานต์", "Songkran"),
    ("2027-05-01", "วันแรงงานแห่งชาติ", "Labour Day"),
    ("2027-05-03", "ชดเชยวันแรงงานแห่งชาติ", "Labour Day (substitute)"),
    ("2027-05-04", "วันฉัตรมงคล", "Coronation Day"),
    ("2027-05-20", "วันวิสาขบูชา", "Visakha Bucha"),
    ("2027-06-03", "วันเฉลิมพระชนมพรรษา สมเด็จพระราชินี", "H.M. the Queen's Birthday"),
    ("2027-07-18", "วันอาสาฬหบูชา", "Asahna Bucha"),
    ("2027-07-19", "ชดเชยวันอาสาฬหบูชา", "Asahna Bucha (substitute)"),
    ("2027-07-28", "วันเฉลิมพระชนมพรรษา พระบาทสมเด็จพระเจ้าอยู่หัว", "H.M. the King's Birthday"),
    ("2027-08-12", "วันแม่แห่งชาติ", "Mother's Day"),
    ("2027-10-13", "วันนวมินทรมหาราช", "King Bhumibol Memorial Day"),
    ("2027-10-23", "วันปิยมหาราช", "Chulalongkorn Day"),
    ("2027-10-25", "ชดเชยวันปิยมหาราช", "Chulalongkorn Day (substitute)"),
    ("2027-12-05", "วันพ่อแห่งชาติ", "Father's Day"),
    ("2027-12-06", "ชดเชยวันพ่อแห่งชาติ", "Father's Day (substitute)"),
    ("2027-12-10", "วันรัฐธรรมนูญ", "Constitution Day"),
    ("2027-12-31", "วันสิ้นปี", "New Year's Eve"),
]
# rule-based government DRAFT: no Labour-Day substitute (not a government holiday), Asahna substitute becomes
# Khao Phansa (same date). Royal Ploughing Day is set each year by the Bureau of the Royal Household → pending.
GOV_DRAFT_REMOVE = {"2027-05-03"}
GOV_PENDING = ["วันพืชมงคล (รอประกาศสำนักพระราชวัง)", "วันหยุดพิเศษ (ถ้ามี) รอมติ ครม."]
SOURCES = {
    "bank": ("official", "ประกาศ ธปท. ที่ 37/2569 (วันหยุดสถาบันการเงิน 2570)"),
    "gov_draft": ("draft", "ร่างตามหลักเกณฑ์ รอมติ ครม. วันหยุดราชการ 2570"),
    "custom": ("custom", "ปฏิทินบริษัทของฉัน (แก้เอง/สแกนประกาศ)"),
}
PATTERNS = {"mon_fri": (5, 6), "mon_sat": (6,), "tue_sat": (6, 0)}   # weekday numbers that are off (0 = Monday)
PATTERN_TH = {"mon_fri": "จันทร์–ศุกร์", "mon_sat": "จันทร์–เสาร์", "tue_sat": "อังคาร–เสาร์"}
LAW_MIN_ANNUAL = 6          # Thai LPA s.30: ≥ 6 working days after one full year of service
LAW_MIN_HOLIDAYS = 13       # Thai LPA s.29: ≥ 13 traditional holidays incl. Labour Day (employer picks)
MIN_BREAK = 4               # a "long break" (หยุดยาว) is ≥ 4 consecutive days off
MAX_BRIDGE_LEAVE = 6

TONES = {"polite": "สุภาพทางการ", "friendly": "เป็นกันเอง", "short": "สั้น กระชับ"}
KINDS = {"annual": "ลาพักร้อน", "personal": "ลากิจ", "sick": "ลาป่วย"}
GUARD = {None: ("ok", "ข้อมูลวันลาเก็บบนเครื่อง การ์ดแชร์ไม่โชว์ชื่อบริษัทหรือเหตุผลการลา วันหยุดต้องเช็กกับปฏิทินบริษัทอีกครั้ง"),
         "draft_calendar": ("warn", "ปฏิทินนี้เป็นร่าง วันหยุดราชการ 2570 ยังรอ ครม. — อย่าเพิ่งจองตั๋วที่คืนเงินไม่ได้"),
         "planned_sick": ("stop", "ลาป่วยวางแผนล่วงหน้าไม่ได้ ถ้าอยากหยุดให้ใช้ลาพักร้อน/ลากิจ แอปไม่ช่วยแต่งเหตุผลป่วย"),
         "late_notice": ("warn", "ยื่นช้ากว่ากติกาบริษัท — แจ้งหัวหน้าก่อนจองตั๋ว"),
         "over_budget": ("stop", "วันลาที่วางไว้เกินสิทธิ์ที่เหลือ ลดบางช่วงหรือใช้ลาไม่รับค่าจ้างตามนโยบายบริษัท"),
         "expiring_leave": ("warn", "มีวันลายกมาที่ใกล้หมดอายุ รีบใช้ก่อนวันตัด"),
         "team_clash": ("warn", "วันนี้คนในทีมลาเยอะเกิน คนอยู่เวรไม่พอ คุยกันในทีมก่อน"),
         "low_confidence_scan": ("warn", "อ่านประกาศได้ไม่ชัด ตรวจวันที่ทีละบรรทัดก่อนใช้"),
         "below_law_minimum": ("warn", "สิทธิ์ที่กรอกน้อยกว่าขั้นต่ำตามกฎหมาย (พักร้อน ≥ 6 วัน/ปี หลังทำงานครบ 1 ปี) ลองเช็กกับ HR — ไม่ใช่คำปรึกษากฎหมาย"),
         "shared_reason": ("warn", "การ์ดแชร์ตัดเหตุผลการลาและชื่อบริษัทออกให้แล้ว")}
REEL_SHOTS = [("hook", "ปีหน้าลากี่วันดี ให้ได้หยุดยาวที่สุด?", 0.12), ("build", "สร้างแอปด้วย AI จากแพ็กนี้", 0.12),
              ("input", "ใส่วันลา 10 วัน + ทำงาน จ.–ศ.", 0.13), ("wow", "ปฏิทินทั้งปีสว่างวาบเป็นช่วงหยุดยาว", 0.18),
              ("bridge", "ลา 6 วัน หยุด 16 วัน ช่วงสงกรานต์", 0.15), ("message", "ข้อความขอลาสุภาพ + ใส่ปฏิทินในคลิกเดียว", 0.15),
              ("cta", "คอมเมนต์ LEAVE รับแพ็กฟรี", 0.15)]
WATERMARK = "LeaveHack · AI วันละแอป"


def d(s):
    return s if isinstance(s, _dt.date) else _dt.date.fromisoformat(s)


def iso(x):
    return x.isoformat()


def th_date(x, year=False):
    x = d(x)
    return "%d %s" % (x.day, MONTHS_TH[x.month - 1]) + (" %d" % (x.year + BE_OFFSET) if year else "")


def th_range(a, b):
    a, b = d(a), d(b)
    if a == b:
        return th_date(a)
    if a.month == b.month:
        return "%d–%d %s" % (a.day, b.day, MONTHS_TH[a.month - 1])
    return "%s – %s" % (th_date(a), th_date(b))


def th_list(ds):
    ds = sorted(d(x) for x in ds)
    if len(ds) == 1:
        return th_date(ds[0])
    if all((ds[i + 1] - ds[i]).days == 1 for i in range(len(ds) - 1)):
        return th_range(ds[0], ds[-1])
    return ", ".join(str(x.day) if x.month == ds[-1].month and x != ds[-1] else th_date(x) for x in ds[:-1]) + " และ " + th_date(ds[-1])


def days(a, b):
    a, b = d(a), d(b)
    return [a + _dt.timedelta(n) for n in range((b - a).days + 1)]


def holiday_calendar(source="bank", year=2027, custom=()):
    if source not in SOURCES:
        raise ValueError("unknown source")
    status, note = SOURCES[source]
    if source == "custom":
        rows = [(r["date"], r["name_th"], r.get("name_en", r["name_th"])) for r in custom]
    else:
        rows = [r for r in BOT_2570 if not (source == "gov_draft" and r[0] in GOV_DRAFT_REMOVE)]
    out, seen = [], set()
    for ds, th, en in sorted(rows):
        x = d(ds)
        if x.year != year or ds in seen:
            continue
        seen.add(ds)
        out.append({"date": ds, "name_th": th, "name_en": en, "weekday_th": WEEKDAYS_TH[x.weekday()], "on_weekend": x.weekday() >= 5})
    return {"source": source, "status": status, "year": year, "be_year": year + BE_OFFSET, "note_th": note,
            "holidays": out, "weekday_count": sum(1 for h in out if not h["on_weekend"]),
            "pending_th": GOV_PENDING if source == "gov_draft" else [],
            "flag": "draft_calendar" if status == "draft" else None}


def parse_scan(scan, year=2027):
    """AiHolidayScan (draft from A1) → cleaned custom holiday rows. Code validates every date."""
    rows, rejected, seen = [], [], set()
    for r in scan["rows"]:
        try:
            x = d(r["date"])
        except ValueError:
            rejected.append({"raw": r["date"], "reason": "bad_date"}); continue
        if x.year != year:
            rejected.append({"raw": r["date"], "reason": "wrong_year"}); continue
        if r["date"] in seen:
            rejected.append({"raw": r["date"], "reason": "duplicate"}); continue
        seen.add(r["date"])
        rows.append({"date": r["date"], "name_th": r["name_th"].strip() or "วันหยุดบริษัท", "on_weekend": x.weekday() >= 5})
    low = scan["confidence"] < 0.75
    weekday = sum(1 for r in rows if not r["on_weekend"])
    flag = "low_confidence_scan" if low else ("below_law_minimum" if len(rows) < LAW_MIN_HOLIDAYS else None)
    return {"rows": rows, "rejected": rejected, "count": len(rows), "weekday_count": weekday,
            "meets_law_13": len(rows) >= LAW_MIN_HOLIDAYS, "needs_review": low or bool(rejected), "flag": flag}


def off_days(cal, pattern="mon_fri", extra=()):
    if pattern not in PATTERNS:
        raise ValueError("unknown pattern")
    y = cal["year"]
    hol = {h["date"] for h in cal["holidays"]} | {iso(d(e)) for e in extra}
    return {x for x in days("%d-01-01" % y, "%d-12-31" % y) if x.weekday() in PATTERNS[pattern] or iso(x) in hol}


def blocks(off):
    out, cur = [], []
    for x in sorted(off):
        if cur and (x - cur[-1]).days == 1:
            cur.append(x)
        else:
            if cur: out.append(cur)
            cur = [x]
    if cur: out.append(cur)
    return [(b[0], b[-1]) for b in out]


def _windows(cal, off, max_cost, min_len=MIN_BREAK, blackout=()):
    hol = {h["date"] for h in cal["holidays"]}
    bl = blocks(off)
    out = []
    for i in range(len(bl)):
        for j in range(i, len(bl)):
            a, b = bl[i][0], bl[j][1]
            leave = [x for x in days(a, b) if x not in off]
            if len(leave) > max_cost:
                break
            if any(x.month in blackout for x in leave):
                continue
            n = (b - a).days + 1
            if n < min_len:
                continue
            names = []
            for x in days(a, b):
                if iso(x) in hol:
                    nm = next(h["name_th"] for h in cal["holidays"] if h["date"] == iso(x))
                    if nm not in names: names.append(nm)
            out.append({"start": a, "end": b, "len": n, "leave": leave, "names": names})
    return out


def _fmt(w):
    c = len(w["leave"])
    lab = ("ไม่ต้องลา หยุด %d วัน" % w["len"]) if c == 0 else ("ลา %d วัน หยุด %d วัน" % (c, w["len"]))
    return {"start": iso(w["start"]), "end": iso(w["end"]), "days_off": w["len"], "leave_count": c,
            "leave_dates": [iso(x) for x in w["leave"]], "ratio": round(w["len"] / max(c, 1), 2),
            "holidays_th": w["names"], "label_th": "%s (%s)" % (lab, th_range(w["start"], w["end"]))}


def bridges(cal, pattern="mon_fri", max_leave=4, top=8):
    """Best 'bridge' breaks that contain a public holiday and need 1..max_leave leave days."""
    if not 1 <= max_leave <= MAX_BRIDGE_LEAVE:
        raise ValueError("max_leave 1..%d" % MAX_BRIDGE_LEAVE)
    off = off_days(cal, pattern)
    ws = [w for w in _windows(cal, off, max_leave) if w["leave"] and w["names"]]
    ws.sort(key=lambda w: (-w["len"] / len(w["leave"]), -w["len"], w["start"]))
    picked = []
    for w in ws:   # drop windows that overlap a better-ranked one (keeps the list varied)
        if any(not (w["end"] < p["start"] or w["start"] > p["end"]) for p in picked):
            continue
        picked.append(w)
        if len(picked) == top:
            break
    return [_fmt(w) for w in picked]


def mega_break(cal, pattern="mon_fri", leave=6, blackout=()):
    """The single longest break you can make with ≤ leave days (the 'ลา 6 วัน หยุด 16 วัน' style)."""
    off = off_days(cal, pattern)
    ws = [w for w in _windows(cal, off, leave, 1, blackout) if w["names"]]
    if not ws:
        return None
    w = max(ws, key=lambda w: (w["len"], -len(w["leave"]), -w["start"].toordinal()))
    return _fmt(w)


def plan_year(cal, pattern="mon_fri", budget=10, blackout=(), must=(), min_len=MIN_BREAK):
    """Choose disjoint breaks (≥ min_len days) that maximise total days inside long breaks within the leave budget.
    must = dates you already know you'll take (wedding, exam): taken first, then optimise the rest."""
    if budget < 0:
        raise ValueError("budget")
    must = sorted({d(m) for m in must})
    off0 = off_days(cal, pattern)
    must_leave = [m for m in must if m not in off0]
    if len(must_leave) > budget:
        return {"budget": budget, "used": len(must_leave), "left": budget - len(must_leave), "breaks": [], "total_break_days": 0,
                "long_breaks": 0, "free_breaks": 0, "efficiency": 0.0, "headline_th": "วันลาที่ล็อกไว้เกินสิทธิ์", "flag": "over_budget"}
    off = off0 | set(must_leave)
    rem = budget - len(must_leave)
    ws = _windows(cal, off, rem, min_len, blackout)
    ws.sort(key=lambda w: (w["end"], w["start"]))
    n = len(ws)
    prev = []
    for k, w in enumerate(ws):
        p = -1
        for q in range(k - 1, -1, -1):
            if ws[q]["end"] < w["start"]:
                p = q; break
        prev.append(p)
    # dp[k][b] = (score, -leave_used) using windows[0..k-1] with ≤ b leave days
    NEG = (-1, 0)
    dp = [[(0, 0)] * (rem + 1) for _ in range(n + 1)]
    for k in range(1, n + 1):
        w = ws[k - 1]; c = len(w["leave"])
        for b in range(rem + 1):
            best = dp[k - 1][b]
            if c <= b:
                base = dp[prev[k - 1] + 1][b - c]
                cand = (base[0] + w["len"], base[1] - c)
                if cand > best:
                    best = cand
            dp[k][b] = best
    chosen, k, b = [], n, rem
    while k > 0:
        w = ws[k - 1]; c = len(w["leave"])
        if dp[k][b] != dp[k - 1][b] and c <= b:
            chosen.append(w); b -= c; k = prev[k - 1] + 1
        else:
            k -= 1
    chosen.reverse()
    br = [_fmt(w) for w in chosen]
    used = len(must_leave) + sum(x["leave_count"] for x in br)
    total = sum(x["days_off"] for x in br)
    free = sum(1 for x in br if x["leave_count"] == 0)
    return {"budget": budget, "used": used, "left": budget - used, "breaks": br, "total_break_days": total,
            "long_breaks": len(br), "free_breaks": free, "efficiency": round(total / max(used, 1), 2),
            "must_dates": [iso(m) for m in must_leave],
            "headline_th": "ลา %d วัน หยุดยาวรวม %d วัน (%d ช่วง)" % (used, total, len(br)), "flag": None}


def heatmap(cal, pattern, plan):
    off = off_days(cal, pattern)
    hol = {h["date"] for h in cal["holidays"]}
    leave = {d(x) for b in plan["breaks"] for x in b["leave_dates"]} | {d(x) for x in plan.get("must_dates", [])}
    inbreak = {x for b in plan["breaks"] for x in days(b["start"], b["end"])}
    y = cal["year"]; months = []
    for m in range(1, 13):
        first = _dt.date(y, m, 1)
        last = (_dt.date(y + (m == 12), m % 12 + 1, 1) - _dt.timedelta(1))
        code = ""
        for x in days(first, last):
            code += "L" if x in leave else ("H" if iso(x) in hol else ("W" if x in off else "."))
        months.append({"month": m, "name_th": MONTHS_TH[m - 1], "first_weekday": first.weekday(), "codes": code,
                       "glow_days": sum(1 for x in days(first, last) if x in inbreak)})
    tot = lambda ch: sum(mm["codes"].count(ch) for mm in months)
    return {"year": y, "be_year": y + BE_OFFSET, "legend_th": {"L": "วันลา", "H": "วันหยุดนักขัตฤกษ์", "W": "วันหยุดประจำสัปดาห์", ".": "วันทำงาน"},
            "months": months, "days_off_total": tot("L") + tot("H") + tot("W"), "work_days": tot(".")}


WALL = {"iphone": (1179, 2556, 0.30), "android": (1080, 2400, 0.28), "desktop": (2560, 1440, 0.0)}


def wallpaper(hm, device="iphone", theme="sunrise"):
    if device not in WALL:
        raise ValueError("device")
    w, h, clock = WALL[device]
    cols = 3 if device != "desktop" else 6
    return {"device": device, "size": "%dx%d" % (w, h), "clock_safe_top_px": int(h * clock), "grid": "%dx%d" % (cols, 12 // cols),
            "theme": theme, "year_label": "ปี %d" % hm["be_year"], "glow_days": sum(m["glow_days"] for m in hm["months"]),
            "watermark": WATERMARK}


def leave_balance(entitled, carried=0, used=(), planned=(), carry_expiry=None, today="2027-01-04"):
    t = d(today)
    used_n, plan_n = len(set(used)), len(set(planned))
    total = entitled + carried
    # carried days are consumed first (FIFO)
    used_after = sorted(set(used) | set(planned))
    carry_used = sum(1 for x in used_after if carry_expiry and d(x) <= d(carry_expiry))
    carry_left = max(0, carried - carry_used)
    expiring = bool(carry_expiry and carry_left > 0 and 0 <= (d(carry_expiry) - t).days <= 45)
    left = total - used_n - plan_n
    flag = "over_budget" if left < 0 else ("expiring_leave" if expiring else ("below_law_minimum" if entitled < LAW_MIN_ANNUAL else None))
    return {"entitled": entitled, "carried": carried, "total": total, "used": used_n, "planned": plan_n, "left": left,
            "carry_left": carry_left, "carry_expiry": carry_expiry, "expiring_soon": expiring, "flag": flag}


def notice_check(submit, start, notice_days=7):
    gap = (d(start) - d(submit)).days
    return {"submit": iso(d(submit)), "start": iso(d(start)), "notice_days": notice_days, "gap_days": gap,
            "ok": gap >= notice_days, "flag": None if gap >= notice_days else "late_notice"}


def leave_request(start, end, kind="annual", tone="polite", boss_th="หัวหน้า", handover_th="", today="2027-01-04", leave_dates=None, ender="ค่ะ"):
    if kind not in KINDS or tone not in TONES:
        raise ValueError("kind/tone")
    if kind == "sick" and d(start) > d(today):
        return {"kind": kind, "tone": tone, "text_th": "", "blocked": True, "flag": "planned_sick", "days": 0}
    n = len(leave_dates) if leave_dates is not None else len(days(start, end))
    rng = th_list(leave_dates) if leave_dates else th_range(start, end)
    ho = (" ระหว่างนี้ %s" % handover_th) if handover_th else ""
    k = "ค่ะ" if ender == "ค่ะ" else "ครับ"
    na = "นะคะ" if k == "ค่ะ" else "นะครับ"
    if tone == "polite":
        txt = "เรียน %s\nขออนุญาต%s %d วัน วันที่ %s%s\nหากมีงานด่วนสามารถติดต่อทางไลน์ได้%s ขอบคุณ%s" % (boss_th, KINDS[kind], n, rng, ho, k, k)
    elif tone == "friendly":
        txt = "สวัสดี%s %s 🙏 ขอ%s %d วัน %s %s%s ขอบคุณมาก ๆ %s" % (k, boss_th, KINDS[kind], n, rng, na, ho, k)
    else:
        txt = "ขอ%s %d วัน %s%s" % (KINDS[kind], n, rng, ho)
    return {"kind": kind, "tone": tone, "text_th": txt, "blocked": False, "flag": None, "days": n}


def ics(events, cal_name="LeaveHack 2570"):
    """All-day VEVENTs; events = [(start, end_inclusive, summary)]."""
    lines = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//LeaveHack//AI wan la app//TH", "X-WR-CALNAME:" + cal_name]
    for i, (a, b, s) in enumerate(events):
        lines += ["BEGIN:VEVENT", "UID:lh-%d-%s@leavehack" % (i, iso(d(a))), "DTSTART;VALUE=DATE:" + d(a).strftime("%Y%m%d"),
                  "DTEND;VALUE=DATE:" + (d(b) + _dt.timedelta(1)).strftime("%Y%m%d"), "SUMMARY:" + s, "TRANSP:TRANSPARENT", "END:VEVENT"]
    lines.append("END:VCALENDAR")
    return {"events": len(events), "filename": "leavehack-2570.ics", "text": "\r\n".join(lines) + "\r\n"}


def team_clash(members, team_size, min_on_duty):
    """members = {initials: [dates]} → days where too many are away. Only initials + dates, never reasons."""
    count = {}
    for who, ds in members.items():
        for x in set(ds):
            count.setdefault(iso(d(x)), []).append(who)
    clashes = [{"date": k, "away": sorted(v), "on_duty": team_size - len(v)} for k, v in sorted(count.items()) if team_size - len(v) < min_on_duty]
    return {"team_size": team_size, "min_on_duty": min_on_duty, "members": len(members), "clashes": clashes,
            "ok": not clashes, "flag": None if not clashes else "team_clash", "reasons_shared": False}


def next_break(cal, pattern, today, plan=None, min_len=3):
    t = d(today)
    off = off_days(cal, pattern) | ({d(x) for b in plan["breaks"] for x in b["leave_dates"]} if plan else set())
    for a, b in blocks(off):
        n = (b - a).days + 1
        if b >= t and n >= min_len:
            start = max(a, t)
            return {"today": iso(t), "start": iso(a), "end": iso(b), "days_off": n, "days_until": max(0, (a - t).days),
                    "label_th": "อีก %d วัน หยุด %d วัน (%s)" % (max(0, (a - t).days), n, th_range(a, b)) if a > t else "กำลังหยุดยาวอยู่! ถึง %s" % th_date(b)}
    return None


def paydays(cal, pattern="mon_fri", day=25, rule="prev_workday"):
    off = off_days(cal, pattern)
    out = []
    for m in range(1, 13):
        last = (_dt.date(cal["year"] + (m == 12), m % 12 + 1, 1) - _dt.timedelta(1)).day
        x = _dt.date(cal["year"], m, min(day, last))
        while x in off:
            x += _dt.timedelta(-1 if rule == "prev_workday" else 1)
        out.append((iso(x), x.day != min(day, last)))
    return {"day": day, "rule": rule, "dates": [a for a, _ in out], "moved": sum(1 for _, m in out if m)}


def share_card(plan, be_year=2570, name_th=None):
    best = max(plan["breaks"], key=lambda b: (b["days_off"], -b["leave_count"])) if plan["breaks"] else None
    return {"size": "1080x1350", "title_th": "ปี %d ลา %d วัน หยุดยาว %d วัน" % (be_year, plan["used"], plan["total_break_days"]),
            "best_th": best["label_th"] if best else "", "breaks": plan["long_breaks"], "show_name": name_th is not None,
            "company_hidden": True, "reasons_hidden": True, "watermark": WATERMARK}


def reel_plan(seconds=24):
    if not 15 <= seconds <= 30:
        raise ValueError("15-30 s")
    t, shots = 0.0, []
    for k, cap, frac in REEL_SHOTS:
        e = round(t + frac * seconds, 1)
        shots.append({"kind": k, "start": round(t, 1), "end": e, "caption_th": cap}); t = e
    shots[-1]["end"] = float(seconds)
    return {"seconds": seconds, "ratio": "9:16", "bpm": 118, "shots": shots, "watermark": WATERMARK}


def quota(used, plan="free"):
    per = 3 if plan == "free" else 50
    return {"plan": plan, "scans_per_day": per, "used": used, "left": max(0, per - used), "blocked": used >= per}


def safety_guard(flag=None):
    lvl, msg = GUARD[flag]
    return {"flag": flag, "level": lvl, "message_th": msg, "block": lvl == "stop"}


def privacy_check(flags=(), age=25):
    lv = "ok"
    msgs = []
    for f in flags:
        l, m = GUARD[f]
        msgs.append(m)
        if l == "stop" or (l == "warn" and lv == "ok"):
            lv = l if lv != "stop" else lv
    if age < 15:
        lv = "warn" if lv == "ok" else lv
        msgs.append("ผู้ใช้อายุน้อยกว่า 15 ปี — ใช้โหมดวันหยุดโรงเรียนกับผู้ปกครอง ไม่ต้องกรอกข้อมูลที่ทำงาน")
    if not msgs:
        msgs.append(GUARD[None][1])
    return {"allowed": lv != "stop", "level": lv, "flags": list(flags), "messages_th": msgs, "share_allowed": lv != "stop"}
