"""Cover art for FutureMe — fully procedural (PIL). No real people, photos or brands.
Left = New Year's Eve 2569 night: a phone recording a voice note that turns into a letter, a midnight countdown and a
wax-sealed envelope "เปิด 31.12.2570" (BEFORE / tonight); right = one year later: fireworks and an AI-illustrated
"Hello from 2027" postcard of a drawn cartoon character (fictional) at a mountain sunrise with a cat, plus a prediction
score chip (AFTER / reveal)."""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import random, math, os

G = '/usr/share/fonts/truetype/sand-box/google/'
K = G + 'Kanit/Kanit-'
F = lambda w, s: ImageFont.truetype(K + w + '.ttf', s, layout_engine=ImageFont.Layout.RAQM)
NIGHT = (16, 20, 52); GOLD = (255, 200, 87); PINK = (255, 107, 157); LILAC = (164, 139, 255); CREAM = (255, 247, 236); WAX = (200, 40, 60)


def grad(w, h, c1, c2):
    im = Image.new('RGB', (w, h)); d = ImageDraw.Draw(im)
    for y in range(h):
        t = y / max(1, h - 1); d.line([(0, y), (w, y)], fill=tuple(int(c1[i] + (c2[i] - c1[i]) * t) for i in range(3)))
    return im


def stars(d, w, h, n, seed):
    r = random.Random(seed)
    for _ in range(n):
        x, y, s = r.randint(0, w), r.randint(0, int(h * .75)), r.choice((1, 1, 2, 3))
        d.ellipse([x - s, y - s, x + s, y + s], fill=(255, 255, 255, r.randint(90, 230)))


def firework(d, cx, cy, rad, col, seed):
    r = random.Random(seed)
    for k in range(18):
        a = 2 * math.pi * k / 18 + r.random() * .1; l = rad * (.7 + r.random() * .3)
        x2, y2 = cx + math.cos(a) * l, cy + math.sin(a) * l
        d.line([(cx + math.cos(a) * rad * .2, cy + math.sin(a) * rad * .2), (x2, y2)], fill=col + (220,), width=3)
        d.ellipse([x2 - 4, y2 - 4, x2 + 4, y2 + 4], fill=(255, 255, 255, 230))


def shadowed(layer, blur=12, off=10, alpha=120):
    w, h = layer.size; sh = Image.new('RGBA', (w + 60, h + 60), (0, 0, 0, 0))
    a = layer.split()[3].point(lambda v: alpha if v > 0 else 0)
    sh.paste((0, 0, 0, 255), (30, 30 + off), a); sh = sh.filter(ImageFilter.GaussianBlur(blur)); sh.alpha_composite(layer, (30, 30))
    return sh


def phone(w, h):
    p = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(p)
    d.rounded_rectangle([0, 0, w - 1, h - 1], 40, fill=(12, 12, 20, 255))
    d.rounded_rectangle([12, 12, w - 13, h - 13], 30, fill=CREAM + (255,))
    d.rounded_rectangle([w // 2 - 40, 22, w // 2 + 40, 36], 7, fill=(12, 12, 20, 255))
    d.text((w // 2, 70), 'ถึงแพรวปี 2570', font=F('SemiBold', int(w * .085)), fill=NIGHT, anchor='mm')
    r = random.Random(7)
    for i in range(30):                                 # voice waveform
        x = 34 + i * (w - 68) / 29; a = 6 + abs(math.sin(i * .7)) * 26 * r.random() + 4
        d.line([(x, 130 - a), (x, 130 + a)], fill=PINK + (255,), width=5)
    lines = ['ปีนี้เหนื่อยแต่ภูมิใจมาก ร้านกาแฟ', 'เล็ก ๆ ของเราเปิดมาครึ่งปีแล้ว', 'ปีหน้าอยากพาแม่ไปเที่ยว…', 'เลิกนอนตีสองได้ยัง?']
    for k, t in enumerate(lines):
        d.text((32, 185 + k * 40), t, font=F('Regular', int(w * .055)), fill=(60, 60, 80))
    y0 = 185 + 4 * 40 + 14
    d.rounded_rectangle([28, y0, w - 28, y0 + 84], 22, fill=NIGHT + (255,))
    d.text((w // 2, y0 + 24), 'ปิดผนึกตอนเที่ยงคืนใน', font=F('Medium', int(w * .05)), fill=(200, 200, 230), anchor='mm')
    d.text((w // 2, y0 + 58), '01:20:00', font=F('Bold', int(w * .085)), fill=GOLD, anchor='mm')
    return p


def envelope(w):
    h = int(w * .66); e = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(e)
    d.rounded_rectangle([0, 0, w - 1, h - 1], 14, fill=(246, 232, 210, 255), outline=(200, 180, 150, 255), width=3)
    d.polygon([(0, 0), (w / 2, h * .58), (w, 0)], fill=(236, 218, 190, 255), outline=(200, 180, 150, 255))
    cx, cy, r = w / 2, h * .58, w * .14
    for k in range(14):
        a = 2 * math.pi * k / 14; d.ellipse([cx + math.cos(a) * r * .85 - r * .3, cy + math.sin(a) * r * .85 - r * .3, cx + math.cos(a) * r * .85 + r * .3, cy + math.sin(a) * r * .85 + r * .3], fill=WAX + (255,))
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=WAX + (255,)); d.ellipse([cx - r * .72, cy - r * .72, cx + r * .72, cy + r * .72], outline=(150, 20, 40), width=3)
    d.text((cx, cy), '2570', font=F('Bold', int(r * .62)), fill=(255, 220, 220), anchor='mm')
    d.text((w / 2, h * .9), 'เปิด 31.12.2570', font=F('SemiBold', int(w * .08)), fill=(120, 80, 50), anchor='mm')
    return e


def person(d, x, y, s):
    """Simple fictional cartoon character (no real person)."""
    d.rounded_rectangle([x - s * .32, y + s * .3, x + s * .32, y + s * 1.05], int(s * .2), fill=(255, 166, 77))          # sweater
    d.rounded_rectangle([x + s * .18, y + s * .35, x + s * .42, y + s * .85], int(s * .1), fill=(70, 120, 90))            # backpack
    d.ellipse([x - s * .27, y - s * .25, x + s * .27, y + s * .3], fill=(244, 200, 165))                                   # face
    d.chord([x - s * .3, y - s * .32, x + s * .3, y + s * .2], 180, 360, fill=(50, 35, 30))                                # hair
    d.rectangle([x - s * .3, y - s * .06, x - s * .2, y + s * .34], fill=(50, 35, 30))
    d.ellipse([x - s * .12, y + s * .02, x - s * .05, y + s * .09], fill=(40, 30, 30)); d.ellipse([x + s * .05, y + s * .02, x + s * .12, y + s * .09], fill=(40, 30, 30))
    d.arc([x - s * .1, y + s * .08, x + s * .1, y + s * .2], 10, 170, fill=(190, 70, 80), width=max(2, int(s * .03)))
    d.ellipse([x - s * .2, y + s * .1, x - s * .12, y + s * .16], fill=(255, 150, 150)); d.ellipse([x + s * .12, y + s * .1, x + s * .2, y + s * .16], fill=(255, 150, 150))


def cat(d, x, y, s):
    d.ellipse([x - s * .5, y, x + s * .5, y + s * .6], fill=(120, 120, 130))
    d.ellipse([x - s * .32, y - s * .45, x + s * .32, y + s * .12], fill=(120, 120, 130))
    d.polygon([(x - s * .3, y - s * .25), (x - s * .25, y - s * .6), (x - s * .08, y - s * .38)], fill=(120, 120, 130))
    d.polygon([(x + s * .3, y - s * .25), (x + s * .25, y - s * .6), (x + s * .08, y - s * .38)], fill=(120, 120, 130))
    d.ellipse([x - s * .16, y - s * .22, x - s * .06, y - s * .12], fill=(255, 220, 90)); d.ellipse([x + s * .06, y - s * .22, x + s * .16, y - s * .12], fill=(255, 220, 90))


def postcard(w):
    h = int(w * 1.18); c = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(c)
    d.rounded_rectangle([0, 0, w - 1, h - 1], 18, fill=CREAM + (255,))
    pic = grad(w - 40, int(h * .7), (255, 170, 120), (255, 226, 170)); pd = ImageDraw.Draw(pic, 'RGBA'); pw, ph = pic.size
    pd.ellipse([pw * .55, ph * .3, pw * .85, ph * .6], fill=(255, 240, 200))                                                # sun
    pd.polygon([(0, ph * .75), (pw * .3, ph * .38), (pw * .55, ph * .7), (pw * .75, ph * .45), (pw, ph * .72), (pw, ph), (0, ph)], fill=(120, 110, 170))
    pd.polygon([(0, ph * .85), (pw * .4, ph * .6), (pw, ph * .88), (pw, ph), (0, ph)], fill=(80, 140, 120))
    for k in range(4): pd.ellipse([pw * (.1 + k * .2), ph * (.15 + (k % 2) * .06), pw * (.18 + k * .2), ph * (.19 + (k % 2) * .06)], fill=(255, 255, 255, 150))
    person(pd, pw * .36, ph * .5, pw * .3); cat(pd, pw * .7, ph * .78, pw * .14)
    c.paste(pic, (20, 20))
    d.rounded_rectangle([w - 150, 30, w - 30, 58], 8, fill=(0, 0, 0, 150)); d.text((w - 90, 44), 'AI preview', font=F('Regular', 16), fill='white', anchor='mm')
    d.rectangle([w - 110, int(h * .74), w - 30, int(h * .74) + 96], outline=WAX, width=3)                                   # stamp
    d.text((w - 70, int(h * .74) + 48), '2027', font=F('Bold', 22), fill=WAX, anchor='mm')
    d.text((30, int(h * .79)), 'Hello from 2027', font=F('Bold', int(w * .085)), fill=NIGHT)
    d.text((30, int(h * .79) + int(w * .11)), 'สวัสดีจากแพรวปีหน้า', font=F('Medium', int(w * .06)), fill=(150, 80, 100))
    return c


def before(w, h, tall=True):
    im = grad(w, h, (10, 12, 38), (34, 30, 80)).convert('RGBA'); d = ImageDraw.Draw(im, 'RGBA'); stars(d, w, h, 90, 3)
    d.ellipse([w * .7, h * .17, w * .86, h * .17 + w * .16], fill=(250, 240, 210, 255)); d.ellipse([w * .74, h * .16, w * .9, h * .16 + w * .16], fill=(18, 18, 48, 255))
    pw, ph = int(w * .74), int(h * .5)
    im.alpha_composite(shadowed(phone(pw, ph)).rotate(4, expand=True, resample=Image.BICUBIC), (int(w * .02), int(h * .17)))
    ew = int(w * (.6 if tall else .46)); en = shadowed(envelope(ew)).rotate(-8, expand=True, resample=Image.BICUBIC)
    im.alpha_composite(en, (int(w * (.3 if tall else .0)), int(h * (.53 if tall else .6))))
    return im


def after(w, h, tall):
    im = grad(w, h, (60, 30, 110), (240, 110, 150)).convert('RGBA'); d = ImageDraw.Draw(im, 'RGBA'); stars(d, w, h, 50, 9)
    for cx, cy, r, col, sd in ((.25, .16, 80, GOLD, 1), (.78, .12, 95, (120, 230, 255), 2), (.85, .5, 70, PINK, 3), (.15, .55, 60, (180, 255, 160), 4)):
        firework(d, w * cx, h * cy, r, col, sd)
    pc = shadowed(postcard(int(w * .86)), 16, 12, 140).rotate(-5, expand=True, resample=Image.BICUBIC)
    im.alpha_composite(pc, (int(w * .0), int(h * (.14 if tall else .05))))
    chip = Image.new('RGBA', (int(w * .62), 120), (0, 0, 0, 0)); cd = ImageDraw.Draw(chip)
    cd.rounded_rectangle([0, 0, chip.width - 1, 119], 26, fill=(255, 255, 255, 240))
    cd.text((chip.width // 2, 40), 'ทายตัวเองถูก 75%', font=F('Bold', 34), fill=NIGHT, anchor='mm')
    cd.text((chip.width // 2, 86), 'กะเพรา 65 → 70 บาท', font=F('Medium', 24), fill=(200, 60, 110), anchor='mm')
    im.alpha_composite(shadowed(chip, 10, 8, 110).rotate(6, expand=True, resample=Image.BICUBIC), (int(w * .3), int(h * (.58 if tall else .56))))
    return im


def make(W, H, name):
    m = W // 2; tall = H > W
    im = Image.new('RGBA', (W, H))
    im.alpha_composite(before(m, H, tall), (0, 0)); im.alpha_composite(after(W - m, H, tall), (m, 0))
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
    gh = int(H * 0.36)
    for i in range(gh):
        od.line([(0, H - gh + i), (W, H - gh + i)], fill=(14, 14, 40, int(250 * min(1, (i / gh) * 1.25) ** 1.2)))
    im = Image.alpha_composite(im, ov); d = ImageDraw.Draw(im)
    cy = int(H * 0.42); d.ellipse([m - 34, cy - 34, m + 34, cy + 34], fill='white', outline=(0, 0, 0, 60), width=2)
    d.text((m - 14, cy), '◀', font=F('Regular', 26), fill=(40, 40, 40), anchor='mm'); d.text((m + 14, cy), '▶', font=F('Regular', 26), fill=(40, 40, 40), anchor='mm')

    def pill(x, y, t, bg, fg, font):
        bb = d.textbbox((x, y), t, font=font, anchor='mm'); p = 14
        d.rounded_rectangle([bb[0] - p, bb[1] - p * 0.7, bb[2] + p, bb[3] + p * 0.7], 30, fill=bg)
        d.text((x, y), t, font=font, fill=fg, anchor='mm')
    top = int(H * 0.115) - 50 if tall else 116
    pill(m - 170, top, 'คืนนี้ 31.12.2569', (0, 0, 0, 190), 'white', F('SemiBold', 32))
    pill(m + 175, top, 'เปิดอีกที ปีหน้า!', PINK + (255,), 'white', F('SemiBold', 32))
    pill(W // 2, 46, 'AI วันละแอป · แจกฟรี / Free', (255, 255, 255, 235), (25, 25, 25), F('Medium', 32))
    s = 1.0 if tall else 0.85
    y = H - int(60 * s)
    d.text((W // 2, y), "Write to next-year you. Sealed until next New Year's Eve.", font=F('Regular', int(36 * s)), fill=(235, 235, 235), anchor='ms'); y -= int(76 * s)
    d.text((W // 2, y), 'ฝากข้อความถึงตัวเองปีหน้า ล็อกไว้ เปิดอีกทีคืนข้ามปี', font=F('SemiBold', int(48 * s)), fill=GOLD, anchor='ms'); y -= int(100 * s)
    d.text((W // 2, y), 'FutureMe', font=F('Bold', int(120 * s)), fill='white', anchor='ms', stroke_width=2, stroke_fill=(0, 0, 0))
    im.convert('RGB').save(name)


os.chdir(os.path.dirname(os.path.abspath(__file__)))
make(1080, 1350, 'cover_1080x1350.png'); make(1080, 1080, 'cover_1080x1080.png')
