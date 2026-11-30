"""Cover art for LeaveHack — fully procedural (PIL). No real people, photos or brands.
Left = a messy paper wall calendar with red-pen circles and question marks (BEFORE),
right = the same year as a glowing 12-month heatmap where every long break lights up as a gold bridge (AFTER),
computed from the real reference logic (Bank of Thailand 2570 holidays, 10 leave days)."""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import os, sys, random, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'reference'))
from leavehack import holiday_calendar, plan_year, heatmap, MONTHS_TH

G = '/usr/share/fonts/truetype/sand-box/google/'
K = G + 'Kanit/Kanit-'
F = lambda w, s: ImageFont.truetype(K + w + '.ttf', s, layout_engine=ImageFont.Layout.RAQM)
CAL = holiday_calendar('bank'); PLAN = plan_year(CAL, 'mon_fri', 10); HM = heatmap(CAL, 'mon_fri', PLAN)
INBREAK = set()
for b in PLAN['breaks']:
    import datetime as dt
    a, e = dt.date.fromisoformat(b['start']), dt.date.fromisoformat(b['end'])
    while a <= e:
        INBREAK.add((a.month, a.day)); a += dt.timedelta(1)


def before(W, H):
    im = Image.new('RGBA', (W, H), (205, 196, 182, 255)); d = ImageDraw.Draw(im)
    for y in range(H):                                                         # office wall gradient
        t = y / H; d.line([(0, y), (W, y)], fill=(int(196 - 30 * t), int(188 - 30 * t), int(176 - 28 * t), 255))
    px0, py0, px1, py1 = int(W * 0.08), int(H * 0.14), int(W * 0.92), int(H * 0.66)
    d.rectangle([px0 + 10, py0 + 14, px1 + 10, py1 + 14], fill=(0, 0, 0, 50))   # shadow
    d.rectangle([px0, py0, px1, py1], fill=(255, 248, 232, 255))
    d.rectangle([px0, py0, px1, py0 + int(H * 0.06)], fill=(170, 60, 60, 255))
    for k in range(6):                                                         # spiral rings
        x = px0 + 30 + k * (px1 - px0 - 60) / 5
        d.ellipse([x - 8, py0 - 14, x + 8, py0 + 6], outline=(90, 90, 90, 255), width=4)
    d.text(((px0 + px1) / 2, py0 + int(H * 0.03)), 'เมษายน 2570', font=F('SemiBold', int(W * 0.065)), fill='white', anchor='mm')
    gx0, gy0 = px0 + 16, py0 + int(H * 0.08); cw = (px1 - px0 - 32) / 7; ch = (py1 - gy0 - 14) / 6
    for i, wd in enumerate(['จ', 'อ', 'พ', 'พฤ', 'ศ', 'ส', 'อา']):
        d.text((gx0 + cw * i + cw / 2, gy0 + 10), wd, font=F('Regular', int(W * 0.035)), fill=(120, 110, 100), anchor='mm')
    rnd = random.Random(5)
    for n in range(30):                                                        # April 2027 starts on Thursday
        pos = n + 3; r, c = pos // 7, pos % 7
        x, y = gx0 + cw * c + cw / 2, gy0 + 34 + ch * 0.82 * r
        col = (200, 60, 60) if c >= 5 or n + 1 in (6, 13, 14, 15) else (70, 64, 60)
        d.text((x, y), str(n + 1), font=F('Medium', int(W * 0.04)), fill=col, anchor='mm')
    for (n, rr) in ((5, 26), (12, 30), (16, 24), (9, 22), (19, 28)):          # nervous red-pen circles
        pos = n + 2; r, c = pos // 7, pos % 7
        x, y = gx0 + cw * c + cw / 2, gy0 + 34 + ch * 0.82 * r
        for k in range(2):
            o = rnd.uniform(-3, 3)
            d.arc([x - rr + o, y - rr * 0.8 + o, x + rr + o, y + rr * 0.8 + o], rnd.uniform(0, 40), 330 + rnd.uniform(0, 30), fill=(220, 40, 40, 230), width=3)
    for (x, y, s) in ((0.78, 0.30, 0.09), (0.2, 0.56, 0.07), (0.62, 0.58, 0.08)):
        d.text((W * x, H * y), '?', font=F('Bold', int(W * s)), fill=(220, 40, 40, 235), anchor='mm')
    d.line([(px0 + 40, py1 - 30), (px1 - 60, py0 + 120)], fill=(220, 40, 40, 140), width=3)   # crossed-out plan
    ov = Image.new('RGBA', (W, H), (30, 30, 50, 70)); im.alpha_composite(ov)
    return im.convert('RGB')


def after(W, H, top, bottom):
    im = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(im)
    for y in range(H):
        t = y / H; d.line([(0, y), (W, y)], fill=(int(14 + 20 * t), int(26 + 24 * t), int(58 + 40 * t), 255))
    rnd = random.Random(3)
    for _ in range(70):                                                        # stars
        x, y = rnd.uniform(0, W), rnd.uniform(0, H * 0.7); r = rnd.uniform(0.6, 1.8)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255, int(rnd.uniform(80, 200))))
    glow = Image.new('RGBA', (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(glow)
    cols, rows = 3, 4
    mx0, mx1 = int(W * 0.10), int(W * 0.97)
    mw = (mx1 - mx0) / cols; mh = (bottom - top) / rows
    cell = min((mw - 14) / 7, (mh - 30) / 6.2)
    for m in HM['months']:
        i = m['month'] - 1; cx, cy = mx0 + (i % cols) * mw, top + (i // cols) * mh
        lit = m['glow_days'] > 0
        d.text((cx + 6, cy + 2), m['name_th'], font=F('SemiBold', int(cell * 1.05)), fill=(255, 194, 61) if lit else (170, 180, 210))
        for k, code in enumerate(m['codes']):
            pos = k + m['first_weekday']; r, c = pos // 7, pos % 7
            x0 = cx + 6 + c * cell; y0 = cy + cell * 1.5 + r * cell
            box = [x0 + 1, y0 + 1, x0 + cell - 2, y0 + cell - 2]
            inb = (m['month'], k + 1) in INBREAK
            if code == 'L':
                fill = (255, 138, 61)
            elif inb:
                fill = (255, 194, 61)
            elif code in 'HW':
                fill = (95, 110, 160) if code == 'W' else (230, 120, 120)
            else:
                fill = (52, 64, 104)
            d.rounded_rectangle(box, max(2, int(cell * 0.18)), fill=fill + (255,))
            if inb or code == 'L':
                gd.rounded_rectangle([box[0] - 3, box[1] - 3, box[2] + 3, box[3] + 3], 4, fill=fill + (150,))
            if code == 'L':
                d.rounded_rectangle(box, max(2, int(cell * 0.18)), outline=(255, 255, 255, 255), width=max(1, int(cell * 0.1)))
    im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(6)))
    d = ImageDraw.Draw(im)
    for m in HM['months']:                                                     # redraw lit cells crisp on top of glow
        i = m['month'] - 1; cx, cy = mx0 + (i % cols) * mw, top + (i // cols) * mh
        for k, code in enumerate(m['codes']):
            if (m['month'], k + 1) in INBREAK or code == 'L':
                pos = k + m['first_weekday']; r, c = pos // 7, pos % 7
                x0 = cx + 6 + c * cell; y0 = cy + cell * 1.5 + r * cell
                box = [x0 + 1, y0 + 1, x0 + cell - 2, y0 + cell - 2]
                fill = (255, 138, 61) if code == 'L' else (255, 194, 61)
                d.rounded_rectangle(box, max(2, int(cell * 0.18)), fill=fill + (255,), outline=(255, 255, 255) if code == 'L' else None,
                                    width=max(1, int(cell * 0.1)) if code == 'L' else 0)
    return im.convert('RGB')


def make(W, H, name):
    m = W // 2
    tall = H > W
    top, bottom = (int(H * 0.17), int(H * 0.64)) if tall else (int(H * 0.17), int(H * 0.60))
    im = Image.new('RGB', (W, H))
    im.paste(before(m, H), (0, 0)); im.paste(after(W - m, H, top, bottom), (m, 0))
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
    gh = int(H * 0.36)
    for i in range(gh):
        od.line([(0, H - gh + i), (W, H - gh + i)], fill=(10, 16, 40, int(250 * min(1, (i / gh) * 1.25) ** 1.2)))
    im = Image.alpha_composite(im.convert('RGBA'), ov); d = ImageDraw.Draw(im)
    cy = int(H * 0.40); d.ellipse([m - 34, cy - 34, m + 34, cy + 34], fill='white', outline=(0, 0, 0, 60), width=2)
    d.text((m - 14, cy), '◀', font=F('Regular', 26), fill=(40, 40, 40), anchor='mm'); d.text((m + 14, cy), '▶', font=F('Regular', 26), fill=(40, 40, 40), anchor='mm')

    def pill(x, y, t, bg, fg, font, anchor):
        bb = d.textbbox((x, y), t, font=font, anchor=anchor); p = 14
        d.rounded_rectangle([bb[0] - p, bb[1] - p * 0.7, bb[2] + p, bb[3] + p * 0.7], 30, fill=bg)
        d.text((x, y), t, font=font, fill=fg, anchor=anchor)
    ptop = int(H * 0.115) if tall else 118
    pill(m - 170, ptop, 'ลามั่ว ๆ', (0, 0, 0, 175), 'white', F('SemiBold', 32), 'mm')
    pill(m + 170, ptop, 'หยุดยาวทั้งปี!', (255, 194, 61, 255), (30, 20, 0), F('SemiBold', 32), 'mm')
    pill(W // 2, 52, 'AI วันละแอป · แจกฟรี / Free', (255, 255, 255, 235), (25, 25, 25), F('Medium', 32), 'mm')
    s = 1.0 if tall else 0.85
    chip_y = int(H * 0.60) if tall else int(H * 0.585)
    pill(W - 200, chip_y + int(30 * s), 'ลา 10 วัน · หยุดยาว 40 วัน', (255, 255, 255, 235), (20, 30, 70), F('SemiBold', int(26 * s)), 'mm')
    y = H - int(60 * s)
    d.text((W // 2, y), 'Fewer leave days, longer breaks: plan all of 2027', font=F('Regular', int(38 * s)), fill=(235, 235, 235), anchor='ms'); y -= int(76 * s)
    d.text((W // 2, y), 'ลาน้อย หยุดยาว วางแผนวันลาทั้งปี 2570', font=F('SemiBold', int(56 * s)), fill=(255, 205, 90), anchor='ms'); y -= int(100 * s)
    d.text((W // 2, y), 'LeaveHack', font=F('Bold', int(120 * s)), fill='white', anchor='ms', stroke_width=2, stroke_fill=(0, 0, 0))
    im.convert('RGB').save(name)


os.chdir(os.path.dirname(os.path.abspath(__file__)))
make(1080, 1350, 'cover_1080x1350.png'); make(1080, 1080, 'cover_1080x1080.png')
