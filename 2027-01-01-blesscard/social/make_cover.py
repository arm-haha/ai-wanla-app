"""Cover art for BlessCard — fully procedural (PIL). No real people, photos or brands.
Left = New Year's morning BEFORE: a plain family snapshot of drawn cartoon characters (fictional) and a chat-style
"to send" checklist with 25 names still waiting; right = AFTER: a fan of three AI-styled greeting cards (gold, Thai
flowers, fireworks) each with a different name, plus a "sent 25/25" chip."""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import random, math, os

G = '/usr/share/fonts/truetype/sand-box/google/'
K = G + 'Kanit/Kanit-'
F = lambda w, s: ImageFont.truetype(K + w + '.ttf', s, layout_engine=ImageFont.Layout.RAQM)
RED = (178, 18, 48); GOLD = (255, 211, 107); PINK = (255, 107, 157); CREAM = (255, 247, 236); NAVY = (16, 22, 58); GREEN = (6, 199, 85)


def grad(w, h, c1, c2):
    im = Image.new('RGB', (w, h)); d = ImageDraw.Draw(im)
    for y in range(h):
        t = y / max(1, h - 1); d.line([(0, y), (w, y)], fill=tuple(int(c1[i] + (c2[i] - c1[i]) * t) for i in range(3)))
    return im


def sparkles(d, w, h, n, seed, col=(255, 255, 255)):
    r = random.Random(seed)
    for _ in range(n):
        x, y, s = r.randint(0, w), r.randint(0, h), r.choice((1, 2, 2, 3))
        d.ellipse([x - s, y - s, x + s, y + s], fill=col + (r.randint(90, 230),))


def firework(d, cx, cy, rad, col, seed):
    r = random.Random(seed)
    for k in range(16):
        a = 2 * math.pi * k / 16 + r.random() * .1; l = rad * (.7 + r.random() * .3)
        x2, y2 = cx + math.cos(a) * l, cy + math.sin(a) * l
        d.line([(cx + math.cos(a) * rad * .2, cy + math.sin(a) * rad * .2), (x2, y2)], fill=col + (230,), width=3)
        d.ellipse([x2 - 3, y2 - 3, x2 + 3, y2 + 3], fill=(255, 255, 255, 230))


def shadowed(layer, blur=12, off=10, alpha=120):
    w, h = layer.size; sh = Image.new('RGBA', (w + 60, h + 60), (0, 0, 0, 0))
    a = layer.split()[3].point(lambda v: alpha if v > 0 else 0)
    sh.paste((0, 0, 0, 255), (30, 30 + off), a); sh = sh.filter(ImageFilter.GaussianBlur(blur)); sh.alpha_composite(layer, (30, 30))
    return sh


def person(d, x, y, s, shirt, hair=(50, 35, 30), long_hair=False, grey=False):
    """Simple fictional cartoon character (no real person)."""
    if grey: hair = (205, 205, 210)
    d.rounded_rectangle([x - s * .32, y + s * .3, x + s * .32, y + s * 1.05], int(s * .2), fill=shirt)
    if long_hair: d.rounded_rectangle([x - s * .31, y - s * .1, x + s * .31, y + s * .45], int(s * .15), fill=hair)
    d.ellipse([x - s * .27, y - s * .25, x + s * .27, y + s * .3], fill=(244, 200, 165))
    d.chord([x - s * .3, y - s * .32, x + s * .3, y + s * .2], 180, 360, fill=hair)
    d.ellipse([x - s * .12, y + s * .02, x - s * .05, y + s * .09], fill=(40, 30, 30)); d.ellipse([x + s * .05, y + s * .02, x + s * .12, y + s * .09], fill=(40, 30, 30))
    d.arc([x - s * .1, y + s * .08, x + s * .1, y + s * .2], 10, 170, fill=(190, 70, 80), width=max(2, int(s * .03)))
    d.ellipse([x - s * .2, y + s * .1, x - s * .12, y + s * .16], fill=(255, 150, 150)); d.ellipse([x + s * .12, y + s * .1, x + s * .2, y + s * .16], fill=(255, 150, 150))


def cat(d, x, y, s, col=(235, 160, 80)):
    d.ellipse([x - s * .5, y, x + s * .5, y + s * .6], fill=col)
    d.ellipse([x - s * .32, y - s * .45, x + s * .32, y + s * .12], fill=col)
    d.polygon([(x - s * .3, y - s * .25), (x - s * .25, y - s * .6), (x - s * .08, y - s * .38)], fill=col)
    d.polygon([(x + s * .3, y - s * .25), (x + s * .25, y - s * .6), (x + s * .08, y - s * .38)], fill=col)
    d.ellipse([x - s * .16, y - s * .22, x - s * .06, y - s * .12], fill=(40, 40, 40)); d.ellipse([x + s * .06, y - s * .22, x + s * .16, y - s * .12], fill=(40, 40, 40))


def family(d, x0, y0, w, h):
    """Four fictional cartoon people + a cat, sized to the box."""
    s = w * .2
    person(d, x0 + w * .16, y0 + h * .3, s, (90, 140, 210), grey=True)                 # dad
    person(d, x0 + w * .39, y0 + h * .28, s, (230, 120, 150), long_hair=True)          # mom
    person(d, x0 + w * .62, y0 + h * .3, s, (255, 180, 60), long_hair=True)            # Mind
    person(d, x0 + w * .84, y0 + h * .45, s * .72, (110, 200, 140))                     # nephew
    cat(d, x0 + w * .5, y0 + h * .8, s * .55)


def snapshot(w):
    h = int(w * .82); p = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(p)
    d.rectangle([0, 0, w - 1, h - 1], fill=(250, 250, 250, 255))
    pic = grad(w - 30, int(h * .8), (200, 205, 210), (170, 175, 185)).convert('RGBA'); pd = ImageDraw.Draw(pic, 'RGBA')
    pd.rectangle([0, pic.height * .72, pic.width, pic.height], fill=(150, 140, 130))
    family(pd, 0, pic.height * .06, pic.width, pic.height)
    p.paste(pic, (15, 15))
    d.text((w // 2, h - 26), 'รูปครอบครัวธรรมดา', font=F('Medium', int(w * .065)), fill=(110, 110, 120), anchor='mm')
    return p


def checklist(w):
    h = int(w * 1.3); p = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(p)
    d.rounded_rectangle([0, 0, w - 1, h - 1], 36, fill=(12, 12, 20, 255))
    d.rounded_rectangle([10, 10, w - 11, h - 11], 28, fill=(244, 245, 248, 255))
    hb = int(h * .15)
    d.rounded_rectangle([10, 10, w - 11, hb], 28, fill=GREEN + (255,)); d.rectangle([10, hb - 28, w - 11, hb], fill=GREEN + (255,))
    d.text((w // 2, (10 + hb) // 2), 'ต้องส่งคำอวยพร', font=F('SemiBold', int(w * .075)), fill='white', anchor='mm')
    names = ['คุณแม่จันทร์', 'คุณพ่อสมชาย', 'ยายบุญมา', 'คุณวิภา (หัวหน้า)', 'พี่เอก']
    bx = int(w * .085)
    for k, t in enumerate(names):
        y = int(h * (.2 + k * .105))
        d.rounded_rectangle([30, y, 30 + bx, y + bx], 8, outline=(170, 170, 180), width=3)
        d.text((30 + bx + 16, y + bx // 2), t, font=F('Regular', int(w * .058)), fill=(60, 60, 75), anchor='lm')
    d.text((w // 2, int(h * .77)), '+ อีก 20 คน…', font=F('Medium', int(w * .06)), fill=(200, 60, 90), anchor='mm')
    d.rounded_rectangle([26, int(h * .83), w - 26, int(h * .95)], 20, fill=(225, 226, 232))
    d.text((w // 2, int(h * .89)), 'ส่งแล้ว 0/25', font=F('Bold', int(w * .07)), fill=(120, 120, 135), anchor='mm')
    return p


def card(w, kind, name, msg):
    h = int(w * 1.25); c = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(c, 'RGBA')
    if kind == 'gold':
        bg = grad(w, h, (196, 24, 56), (120, 8, 30)).convert('RGBA'); tc = GOLD; nc = (255, 240, 200)
    elif kind == 'flower':
        bg = grad(w, h, (255, 236, 242), (255, 214, 226)).convert('RGBA'); tc = (122, 46, 74); nc = (150, 60, 90)
    else:
        bg = grad(w, h, (14, 20, 60), (40, 30, 100)).convert('RGBA'); tc = (255, 255, 255); nc = GOLD
    m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, w - 1, h - 1], 22, fill=255)
    c.paste(bg, (0, 0), m); d = ImageDraw.Draw(c, 'RGBA')
    ph_y0, ph_y1 = int(h * .22), int(h * .66)
    if kind == 'gold':
        sparkles(d, w, h, 70, 5, GOLD)
        d.rounded_rectangle([14, 14, w - 15, h - 15], 18, outline=GOLD + (255,), width=4)
    elif kind == 'flower':
        r = random.Random(3)
        for _ in range(26):
            x, y, s = r.randint(0, w), r.choice((r.randint(0, int(h * .2)), r.randint(int(h * .82), h))), r.randint(10, 22)
            col = r.choice(((255, 255, 255), (255, 190, 60), (190, 120, 220), (255, 150, 180)))
            for k in range(5):
                a = 2 * math.pi * k / 5; d.ellipse([x + math.cos(a) * s * .6 - s * .45, y + math.sin(a) * s * .6 - s * .45, x + math.cos(a) * s * .6 + s * .45, y + math.sin(a) * s * .6 + s * .45], fill=col + (235,))
            d.ellipse([x - s * .3, y - s * .3, x + s * .3, y + s * .3], fill=(255, 210, 80, 255))
    else:
        for cx, cy, rr, col, sd in ((.2, .12, 50, GOLD, 1), (.8, .1, 60, PINK, 2), (.5, .9, 46, (120, 230, 255), 3)):
            firework(d, w * cx, h * cy, rr, col, sd)
    # stylised photo window with the same cartoon family
    win = grad(w - 60, ph_y1 - ph_y0, *(((255, 200, 120), (255, 150, 90)) if kind == 'gold' else ((255, 250, 240), (255, 228, 236)) if kind == 'flower' else ((60, 60, 140), (110, 70, 160)))).convert('RGBA')
    wd = ImageDraw.Draw(win, 'RGBA'); family(wd, 0, win.height * .04, win.width, win.height)
    wm = Image.new('L', win.size, 0); ImageDraw.Draw(wm).rounded_rectangle([0, 0, win.width - 1, win.height - 1], 18, fill=255)
    c.paste(win, (30, ph_y0), wm); d = ImageDraw.Draw(c, 'RGBA')
    d.text((w // 2, int(h * .12)), 'สวัสดีปีใหม่ 2570', font=F('Bold', int(w * .1)), fill=tc, anchor='mm')
    d.text((w // 2, int(h * .74)), name, font=F('SemiBold', int(w * .095)), fill=nc, anchor='mm')
    d.text((w // 2, int(h * .83)), msg, font=F('Regular', int(w * .052)), fill=tc, anchor='mm')
    d.rounded_rectangle([w - 120, ph_y0 + 10, w - 40, ph_y0 + 34], 8, fill=(0, 0, 0, 140)); d.text((w - 80, ph_y0 + 22), 'AI art', font=F('Regular', 14), fill='white', anchor='mm')
    return c


def before(w, h, tall=True):
    im = grad(w, h, (230, 232, 238), (196, 200, 212)).convert('RGBA')
    sw = int(w * (.78 if tall else .62))
    im.alpha_composite(shadowed(snapshot(sw), 10, 8, 90).rotate(5, expand=True, resample=Image.BICUBIC), (int(w * .06), int(h * (.13 if tall else .1))))
    cw = int(w * (.7 if tall else .5))
    im.alpha_composite(shadowed(checklist(cw), 12, 10, 120).rotate(-4, expand=True, resample=Image.BICUBIC), (int(w * (.22 if tall else .42)), int(h * (.37 if tall else .3))))
    return im


def after(w, h, tall):
    im = grad(w, h, (70, 12, 40), (200, 40, 70)).convert('RGBA'); d = ImageDraw.Draw(im, 'RGBA'); sparkles(d, w, h, 80, 9, GOLD)
    for cx, cy, r, col, sd in ((.2, .1, 70, GOLD, 4), (.85, .45, 60, PINK, 5)): firework(d, w * cx, h * cy, r, col, sd)
    cw = int(w * (.52 if tall else .44))
    specs = (('flower', 'คุณแม่จันทร์', 'สุขภาพแข็งแรงนะคะแม่', -12, .0, .28), ('fireworks', 'พี่เอก', 'งานปัง เที่ยวเยอะ', 10, .4, .3),
             ('gold', 'จอย', 'ปีนี้ไปญี่ปุ่นกัน!', 0, .22, .34))
    for kind, nm, msg, rot, fx, fy in specs:
        cd = shadowed(card(cw, kind, nm, msg), 14, 12, 140).rotate(rot, expand=True, resample=Image.BICUBIC)
        im.alpha_composite(cd, (int(w * fx) - 10, int(h * (fy - (.14 if tall else .2)))))
    chip = Image.new('RGBA', (int(w * .66), 112), (0, 0, 0, 0)); cd = ImageDraw.Draw(chip)
    cd.rounded_rectangle([0, 0, chip.width - 1, 111], 26, fill=(255, 255, 255, 245))
    cd.text((chip.width // 2, 38), 'ส่งครบ 25/25 แล้ว', font=F('Bold', 34), fill=(10, 150, 70), anchor='mm')
    cd.text((chip.width // 2, 82), '25 ชื่อ คำอวยพรไม่ซ้ำ', font=F('Medium', 24), fill=RED, anchor='mm')
    im.alpha_composite(shadowed(chip, 10, 8, 110).rotate(5, expand=True, resample=Image.BICUBIC), (int(w * .26), int(h * (.6 if tall else .55))))
    return im


def make(W, H, name):
    m = W // 2; tall = H > W
    im = Image.new('RGBA', (W, H))
    im.alpha_composite(before(m, H, tall), (0, 0)); im.alpha_composite(after(W - m, H, tall), (m, 0))
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
    gh = int(H * 0.36)
    for i in range(gh):
        od.line([(0, H - gh + i), (W, H - gh + i)], fill=(40, 6, 20, int(250 * min(1, (i / gh) * 1.25) ** 1.2)))
    im = Image.alpha_composite(im, ov); d = ImageDraw.Draw(im)
    cy = int(H * 0.42); d.ellipse([m - 34, cy - 34, m + 34, cy + 34], fill='white', outline=(0, 0, 0, 60), width=2)
    d.text((m - 14, cy), '◀', font=F('Regular', 26), fill=(40, 40, 40), anchor='mm'); d.text((m + 14, cy), '▶', font=F('Regular', 26), fill=(40, 40, 40), anchor='mm')

    def pill(x, y, t, bg, fg, font):
        bb = d.textbbox((x, y), t, font=font, anchor='mm'); p = 14
        d.rounded_rectangle([bb[0] - p, bb[1] - p * 0.7, bb[2] + p, bb[3] + p * 0.7], 30, fill=bg)
        d.text((x, y), t, font=font, fill=fg, anchor='mm')
    top = int(H * 0.115) - 50 if tall else 116
    pill(m - 170, top, 'ต้องส่ง 25 คน!', (0, 0, 0, 190), 'white', F('SemiBold', 32))
    pill(m + 175, top, 'รูปเดียว ได้ทุกใบ!', PINK + (255,), 'white', F('SemiBold', 32))
    pill(W // 2, 46, 'AI วันละแอป · แจกฟรี / Free', (255, 255, 255, 235), (25, 25, 25), F('Medium', 32))
    s = 1.0 if tall else 0.85
    y = H - int(60 * s)
    d.text((W // 2, y), "One photo → New Year cards with everyone's name.", font=F('Regular', int(36 * s)), fill=(240, 235, 235), anchor='ms'); y -= int(76 * s)
    d.text((W // 2, y), 'รูปเดียว ได้การ์ดสวัสดีปีใหม่ ใส่ชื่อทุกคน', font=F('SemiBold', int(52 * s)), fill=GOLD, anchor='ms'); y -= int(100 * s)
    d.text((W // 2, y), 'BlessCard', font=F('Bold', int(120 * s)), fill='white', anchor='ms', stroke_width=2, stroke_fill=(0, 0, 0))
    im.convert('RGB').save(name)


os.chdir(os.path.dirname(os.path.abspath(__file__)))
make(1080, 1350, 'cover_1080x1350.png'); make(1080, 1080, 'cover_1080x1080.png')
