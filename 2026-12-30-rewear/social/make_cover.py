"""Cover art for ReWear — fully procedural (PIL). No real people, photos or brands.
Left = an overflowing closet pile of drawn old clothes (fun-run tee, ripped jeans, ink-stained shirt, pilled sweater)
with red tags "ขาด / เปื้อน / ไม่ได้ใส่ 2 ปี" (BEFORE); right = a phone showing the same tee with pink dashed cut
lines, plus three AI-preview cards floating around it: a no-sew tote, a crop top and a cushion (AFTER)."""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import random, os

G = '/usr/share/fonts/truetype/sand-box/google/'
K = G + 'Kanit/Kanit-'
F = lambda w, s: ImageFont.truetype(K + w + '.ttf', s, layout_engine=ImageFont.Layout.RAQM)
PINK = (255, 92, 138); MUST = (255, 201, 60); MINT = (61, 220, 151); CREAM = (255, 246, 233); DENIM = (31, 42, 68)


def tee(sz, col, print_col=None, fringe=False, crop=False):
    im = Image.new('RGBA', (sz, sz)); d = ImageDraw.Draw(im); s = sz
    bottom = .62 if crop else .95
    body = [(s * .3, s * .1), (s * .42, s * .1), (s * .5, s * .17), (s * .58, s * .1), (s * .7, s * .1), (s * .95, s * .28), (s * .84, s * .42),
            (s * .76, s * .36), (s * .76, s * bottom), (s * .24, s * bottom), (s * .24, s * .36), (s * .16, s * .42), (s * .05, s * .28)]
    d.polygon(body, fill=col, outline=tuple(max(0, c - 40) for c in col[:3]))
    if print_col:
        d.text((s * .5, s * .3), 'RUN', font=F('Bold', int(s * .1)), fill=print_col, anchor='mm')
        d.text((s * .5, s * .41), '10K', font=F('Bold', int(s * .13)), fill=print_col, anchor='mm')
    return im


def jeans(sz, col, rip=False):
    im = Image.new('RGBA', (sz, sz)); d = ImageDraw.Draw(im); s = sz
    d.polygon([(s * .25, s * .05), (s * .75, s * .05), (s * .82, s * .95), (s * .56, s * .95), (s * .5, s * .35), (s * .44, s * .95), (s * .18, s * .95)],
              fill=col, outline=tuple(max(0, c - 40) for c in col[:3]))
    d.rectangle([s * .25, s * .05, s * .75, s * .1], fill=tuple(max(0, c - 25) for c in col[:3]))
    d.line([(s * .5, s * .1), (s * .5, s * .32)], fill=(230, 180, 90), width=max(2, s // 60))
    if rip:
        for x in (.3, .68):
            d.ellipse([s * (x - .06), s * .6, s * (x + .06), s * .67], fill=(250, 235, 220))
            for k in range(4): d.line([(s * (x - .06), s * (.61 + k * .015)), (s * (x + .06), s * (.61 + k * .015))], fill=(235, 235, 245), width=1)
    return im


def shirt(sz, col, stain=False):
    im = tee(sz, col); d = ImageDraw.Draw(im); s = sz
    d.polygon([(s * .42, s * .1), (s * .5, s * .2), (s * .58, s * .1), (s * .52, s * .1), (s * .5, s * .14), (s * .48, s * .1)], fill=(255, 255, 255))
    for k in range(5): d.ellipse([s * .49, s * (.25 + k * .13), s * .51, s * (.27 + k * .13)], fill=(120, 120, 130))
    d.line([(s * .5, s * .2), (s * .5, s * .95)], fill=(200, 200, 210), width=1)
    if stain:
        d.ellipse([s * .58, s * .5, s * .7, s * .6], fill=(60, 80, 170, 200)); d.ellipse([s * .64, s * .58, s * .69, s * .63], fill=(60, 80, 170, 170))
    return im


def tote(sz, col, print_col):
    im = Image.new('RGBA', (sz, sz)); d = ImageDraw.Draw(im); s = sz
    d.arc([s * .3, s * .05, s * .7, s * .5], 180, 360, fill=col, width=max(4, s // 14))
    d.rounded_rectangle([s * .18, s * .28, s * .82, s * .82], s // 18, fill=col, outline=(200, 195, 185), width=2)
    for k in range(9):
        x = s * (.22 + k * .07); d.line([(x, s * .82), (x, s * .95)], fill=col, width=max(3, s // 30))
    d.text((s * .5, s * .47), 'RUN', font=F('Bold', int(s * .1)), fill=print_col, anchor='mm')
    d.text((s * .5, s * .6), '10K', font=F('Bold', int(s * .13)), fill=print_col, anchor='mm')
    return im


def pillow(sz, col):
    im = Image.new('RGBA', (sz, sz)); d = ImageDraw.Draw(im); s = sz
    d.rounded_rectangle([s * .12, s * .2, s * .88, s * .82], s // 6, fill=col, outline=tuple(max(0, c - 40) for c in col[:3]), width=2)
    for k in range(-3, 5):
        d.line([(s * (.12 + k * .12), s * .2), (s * (.4 + k * .12), s * .82)], fill=(200, 40, 50, 120), width=max(2, s // 40))
        d.line([(s * .12, s * (.28 + k * .1)), (s * .88, s * (.28 + k * .1))], fill=(40, 40, 60, 90), width=max(1, s // 70))
    return im


def card(art, title, sub, w, ang):
    h = int(w * 1.28)
    c = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(c)
    d.rounded_rectangle([0, 0, w - 1, h - 1], 22, fill=CREAM + (255,))
    d.rounded_rectangle([10, 10, w - 11, int(w * .9)], 16, fill=(232, 226, 214, 255))
    a = art.resize((int(w * .78), int(w * .78))); c.alpha_composite(a, ((w - a.width) // 2, int(w * .08)))
    d.rounded_rectangle([w - 96, int(w * .9) - 30, w - 16, int(w * .9) - 8], 8, fill=(0, 0, 0, 150))
    d.text((w - 56, int(w * .9) - 19), 'AI preview', font=F('Regular', 13), fill='white', anchor='mm')
    d.text((w / 2, int(w * 1.02)), title, font=F('SemiBold', int(w * .1)), fill=DENIM, anchor='mm')
    d.text((w / 2, int(w * 1.15)), sub, font=F('Medium', int(w * .075)), fill=(220, 60, 100), anchor='mm')
    sh = Image.new('RGBA', (w + 40, h + 40), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle([20, 26, w + 20, h + 26], 22, fill=(0, 0, 0, 110))
    sh = sh.filter(ImageFilter.GaussianBlur(10)); sh.alpha_composite(c, (20, 20))
    return sh.rotate(ang, expand=True, resample=Image.BICUBIC)


def dashed_rect(d, box, col, dash=12, gap=8, width=4):
    x0, y0, x1, y1 = box
    for (ax, ay, bx, by) in ((x0, y0, x1, y0), (x1, y0, x1, y1), (x1, y1, x0, y1), (x0, y1, x0, y0)):
        L = abs(bx - ax) + abs(by - ay); t = 0
        while t < L:
            e = min(L, t + dash); f0, f1 = t / L, e / L
            d.line([(ax + (bx - ax) * f0, ay + (by - ay) * f0), (ax + (bx - ax) * f1, ay + (by - ay) * f1)], fill=col, width=width); t += dash + gap


def before(W, H):
    im = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(im)
    for y in range(H):
        t = y / H; d.line([(0, y), (W, y)], fill=(int(70 - 25 * t), int(58 - 20 * t), int(52 - 15 * t), 255))
    d.rectangle([0, int(H * .1), W, int(H * .115)], fill=(120, 100, 80, 255))           # closet rail
    rnd = random.Random(7)
    for k in range(7):                                                                   # hangers
        x = int(W * (.08 + k * .13)); d.line([(x, int(H * .115)), (x, int(H * .14))], fill=(180, 180, 190), width=3)
        im.alpha_composite(tee(int(W * .26), rnd.choice([(150, 160, 175), (190, 120, 110), (110, 140, 120), (210, 200, 170)]) + (255,)).rotate(rnd.uniform(-6, 6)), (x - int(W * .13), int(H * .12)))
    pile = [(jeans, ((60, 80, 120, 255),), {'rip': True}, .55, -.08, .34, -14), (shirt, ((245, 245, 250, 255),), {'stain': True}, .5, .45, .3, 12),
            (tee, ((240, 240, 235, 255), (230, 80, 60)), {}, .55, .12, .46, 6), (tee, ((140, 140, 150, 255),), {}, .5, .5, .5, -10),
            (jeans, ((160, 190, 220, 255),), {}, .5, -.05, .6, 20), (tee, ((200, 60, 70, 255),), {}, .45, .55, .66, -4),
            (shirt, ((200, 70, 60, 255),), {}, .5, .15, .7, 8)]
    for fn, a, kw, sc, fx, fy, ang in pile:
        g = fn(int(W * sc), *a, **kw).rotate(ang, expand=True, resample=Image.BICUBIC)
        sh = Image.new('RGBA', g.size, (0, 0, 0, 0)); sh.putalpha(g.getchannel('A').point(lambda v: int(v * .45)))
        im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6)), (int(W * fx) + 6, int(H * fy) + 10)); im.alpha_composite(g, (int(W * fx), int(H * fy)))
    d = ImageDraw.Draw(im)
    for (x, y, t) in ((W * .3, H * .44, 'ขาด'), (W * .78, H * .4, 'เปื้อน'), (W * .62, H * .52, 'ไม่ได้ใส่ 2 ปี')):
        bb = d.textbbox((x, y), t, font=F('SemiBold', 26), anchor='mm')
        d.rounded_rectangle([bb[0] - 10, bb[1] - 6, bb[2] + 10, bb[3] + 6], 14, fill=(230, 60, 70, 235)); d.text((x, y), t, font=F('SemiBold', 26), fill='white', anchor='mm')
    return im.convert('RGB')


def after(W, H, tall):
    im = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(im)
    for y in range(H):
        t = y / H; d.line([(0, y), (W, y)], fill=(int(31 + 15 * t), int(42 + 20 * t), int(68 + 40 * t), 255))
    tw = Image.new('RGBA', (W, H), (0, 0, 0, 0)); td = ImageDraw.Draw(tw)
    for y in range(-int(W * .3), H, 7):                                                  # faint denim twill
        td.line([(0, y), (W, y + W * .3)], fill=(255, 255, 255, 14), width=1)
    im.alpha_composite(tw); d = ImageDraw.Draw(im)
    rnd = random.Random(4)
    for _ in range(40):
        x, y = rnd.uniform(0, W), rnd.uniform(0, H * .7); r = rnd.uniform(1, 3)
        d.ellipse([x - r, y - r, x + r, y + r], fill=rnd.choice([MUST, PINK, MINT]) + (200,))
    pw = int(W * 0.48); ph = int(pw * 1.8) if tall else int(pw * 1.45)
    px, py = int(W * .27), int(H * .13)
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle([px + 6, py + 14, px + pw + 6, py + ph + 14], 40, fill=(0, 0, 0, 150))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14))); d = ImageDraw.Draw(im)
    d.rounded_rectangle([px - 8, py - 8, px + pw + 8, py + ph + 8], 44, fill=(15, 15, 24, 255))
    scr = Image.new('RGBA', (pw, ph), (232, 226, 214, 255)); sd = ImageDraw.Draw(scr)
    sd.text((pw / 2, ph * .06), 'เสื้อยืดงานวิ่ง · ผ้าพอ', font=F('SemiBold', int(pw * .065)), fill=DENIM, anchor='mm')
    ts = int(pw * .92); scr.alpha_composite(tee(ts, (250, 250, 246, 255), (230, 80, 60)), ((pw - ts) // 2, int(ph * .1)))
    dashed_rect(sd, (pw * .27, ph * .1 + ts * .2, pw * .73, ph * .1 + ts * .93), PINK, width=max(3, pw // 90))
    sd.line([(pw * .2, ph * .1 + ts * .36), (pw * .8, ph * .1 + ts * .36)], fill=PINK, width=2)
    sd.text((pw * .78, ph * .1 + ts * .2), '✂', font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', int(pw * .09)), fill=PINK, anchor='mm')
    sd.rounded_rectangle([pw * .08, ph * .7, pw * .92, ph * .8], 26, fill=PINK)
    sd.text((pw / 2, ph * .75), 'ถุงผ้า ไม่ต้องเย็บ · 15 นาที', font=F('SemiBold', int(pw * .062)), fill='white', anchor='mm')
    sd.text((pw / 2, ph * .86), 'ประหยัด 199 บาท · เศษผ้า 8.6%', font=F('Medium', int(pw * .055)), fill=DENIM, anchor='mm')
    mk = Image.new('L', (pw, ph), 0); ImageDraw.Draw(mk).rounded_rectangle([0, 0, pw, ph], 36, fill=255)
    im.paste(scr, (px, py), mk)
    cw = int(W * .34)
    for art, t, s, fx, fy, ang in ((tee(200, (250, 250, 246, 255), (230, 80, 60), crop=True), 'เสื้อครอป', 'ประหยัด 199฿', .63, .1 if tall else .08, 7),
                                   (pillow(200, (205, 70, 70, 255)), 'ปลอกหมอน', 'ประหยัด 230฿', .62, .42 if tall else .46, -6),
                                   (tote(200, (250, 250, 246, 255), (230, 80, 60)), 'ถุงผ้า', 'ประหยัด 199฿', -.05, .45 if tall else .42, -8)):
        im.alpha_composite(card(art, t, s, cw, ang), (int(W * fx), int(H * fy)))
    return im.convert('RGB')


def make(W, H, name):
    m = W // 2; tall = H > W
    im = Image.new('RGB', (W, H))
    im.paste(before(m, H), (0, 0)); im.paste(after(W - m, H, tall), (m, 0))
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
    gh = int(H * 0.36)
    for i in range(gh):
        od.line([(0, H - gh + i), (W, H - gh + i)], fill=(18, 24, 42, int(250 * min(1, (i / gh) * 1.25) ** 1.2)))
    im = Image.alpha_composite(im.convert('RGBA'), ov); d = ImageDraw.Draw(im)
    cy = int(H * 0.40); d.ellipse([m - 34, cy - 34, m + 34, cy + 34], fill='white', outline=(0, 0, 0, 60), width=2)
    d.text((m - 14, cy), '◀', font=F('Regular', 26), fill=(40, 40, 40), anchor='mm'); d.text((m + 14, cy), '▶', font=F('Regular', 26), fill=(40, 40, 40), anchor='mm')

    def pill(x, y, t, bg, fg, font, anchor):
        bb = d.textbbox((x, y), t, font=font, anchor=anchor); p = 14
        d.rounded_rectangle([bb[0] - p, bb[1] - p * 0.7, bb[2] + p, bb[3] + p * 0.7], 30, fill=bg)
        d.text((x, y), t, font=font, fill=fg, anchor=anchor)
    top = int(H * 0.115) if tall else 118
    pill(m - 170, top - 50 if tall else 116, 'ทิ้งก็เสียดาย', (0, 0, 0, 190), 'white', F('SemiBold', 32), 'mm')
    pill(m + 170, top - 50 if tall else 116, 'ทำใหม่เองได้!', PINK + (255,), 'white', F('SemiBold', 32), 'mm')
    pill(W // 2, 46, 'AI วันละแอป · แจกฟรี / Free', (255, 255, 255, 235), (25, 25, 25), F('Medium', 32), 'mm')
    s = 1.0 if tall else 0.85
    chip_y = int(H * 0.62) if tall else int(H * 0.60)
    pill(int(W * 0.25), chip_y, 'ไม่ต้องเย็บ ใช้แค่กรรไกร', (255, 255, 255, 235), DENIM, F('SemiBold', int(26 * s)), 'mm')
    y = H - int(60 * s)
    d.text((W // 2, y), 'Snap an old shirt, see what you can make from it', font=F('Regular', int(38 * s)), fill=(235, 235, 235), anchor='ms'); y -= int(76 * s)
    d.text((W // 2, y), 'เสื้อผ้าเก่าในตู้ ถ่ายปุ๊บ เห็นของใหม่ที่ทำเองได้', font=F('SemiBold', int(50 * s)), fill=MUST, anchor='ms'); y -= int(100 * s)
    d.text((W // 2, y), 'ReWear', font=F('Bold', int(120 * s)), fill='white', anchor='ms', stroke_width=2, stroke_fill=(0, 0, 0))
    im.convert('RGB').save(name)


os.chdir(os.path.dirname(os.path.abspath(__file__)))
make(1080, 1350, 'cover_1080x1350.png'); make(1080, 1080, 'cover_1080x1080.png')
