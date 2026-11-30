"""Cover art for RecapMe — fully procedural (PIL). No real people, photos or brands.
Left = a cluttered phone gallery: hundreds of tiny thumbnails, bursts, screenshots, a bank-slip tile (BEFORE),
right = the same year as a Wrapped-style story slide on a phone ("456 รูป", persona "สายกินตัวจริง") with
tilted polaroids of drawn moments (noodle bowl, mountains, a cat, a beach) floating around it (AFTER)."""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import random, math, os

G = '/usr/share/fonts/truetype/sand-box/google/'
K = G + 'Kanit/Kanit-'
F = lambda w, s: ImageFont.truetype(K + w + '.ttf', s, layout_engine=ImageFont.Layout.RAQM)


def thumb(sz, kind, rnd):
    """A drawn mini 'photo' (no real imagery)."""
    im = Image.new('RGBA', (sz, sz)); d = ImageDraw.Draw(im)
    if kind == 'food':
        d.rectangle([0, 0, sz, sz], fill=(240, 200, 150, 255))
        d.ellipse([sz * .12, sz * .25, sz * .88, sz * .9], fill=(255, 255, 255, 255))
        d.ellipse([sz * .2, sz * .32, sz * .8, sz * .82], fill=(232, 150, 60, 255))
        for k in range(5):
            x = sz * (.3 + .1 * k); d.arc([x - sz * .08, sz * .45, x + sz * .08, sz * .62], 180, 360, fill=(255, 236, 160, 255), width=max(2, sz // 30))
        d.ellipse([sz * .55, sz * .4, sz * .68, sz * .52], fill=(120, 190, 90, 255))
    elif kind == 'mountain':
        for y in range(sz):
            t = y / sz; d.line([(0, y), (sz, y)], fill=(int(255 - 60 * t), int(170 + 40 * t), int(120 + 100 * t), 255))
        d.ellipse([sz * .62, sz * .14, sz * .82, sz * .34], fill=(255, 240, 180, 255))
        d.polygon([(0, sz), (sz * .35, sz * .38), (sz * .7, sz)], fill=(60, 90, 120, 255))
        d.polygon([(sz * .35, sz), (sz * .72, sz * .5), (sz, sz * .8), (sz, sz)], fill=(40, 70, 100, 255))
    elif kind == 'cat':
        d.rectangle([0, 0, sz, sz], fill=(255, 224, 102, 255))
        cx, cy, r = sz / 2, sz * .58, sz * .28
        d.polygon([(cx - r, cy - r * .3), (cx - r * .7, cy - r * 1.3), (cx - r * .2, cy - r * .8)], fill=(90, 90, 100, 255))
        d.polygon([(cx + r, cy - r * .3), (cx + r * .7, cy - r * 1.3), (cx + r * .2, cy - r * .8)], fill=(90, 90, 100, 255))
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(90, 90, 100, 255))
        for sx in (-1, 1):
            d.ellipse([cx + sx * r * .4 - r * .12, cy - r * .2, cx + sx * r * .4 + r * .12, cy + r * .05], fill=(160, 230, 120, 255))
        d.polygon([(cx - r * .1, cy + r * .2), (cx + r * .1, cy + r * .2), (cx, cy + r * .32)], fill=(255, 150, 170, 255))
    elif kind == 'beach':
        d.rectangle([0, 0, sz, sz * .5], fill=(120, 210, 250, 255)); d.rectangle([0, sz * .5, sz, sz * .72], fill=(40, 150, 210, 255))
        d.rectangle([0, sz * .72, sz, sz], fill=(250, 220, 160, 255))
        d.line([(sz * .2, sz * .9), (sz * .28, sz * .35)], fill=(120, 80, 40, 255), width=max(2, sz // 22))
        for a in range(0, 360, 60):
            d.line([(sz * .28, sz * .35), (sz * .28 + sz * .16 * math.cos(math.radians(a)), sz * .35 + sz * .1 * math.sin(math.radians(a)))], fill=(40, 140, 70, 255), width=max(2, sz // 26))
    elif kind == 'cafe':
        d.rectangle([0, 0, sz, sz], fill=(214, 180, 150, 255))
        d.rounded_rectangle([sz * .28, sz * .35, sz * .68, sz * .8], sz // 10, fill=(255, 255, 255, 255))
        d.arc([sz * .6, sz * .45, sz * .8, sz * .65], 270, 90, fill=(255, 255, 255, 255), width=max(2, sz // 20))
        d.ellipse([sz * .33, sz * .38, sz * .63, sz * .5], fill=(140, 90, 50, 255))
        d.ellipse([sz * .42, sz * .41, sz * .54, sz * .47], fill=(240, 220, 200, 255))
    else:  # friends silhouette (no faces)
        d.rectangle([0, 0, sz, sz], fill=(255, 140, 180, 255))
        for k, x in enumerate((.25, .5, .75)):
            d.ellipse([sz * (x - .1), sz * .3, sz * (x + .1), sz * .5], fill=(80, 40, 90, 255))
            d.rounded_rectangle([sz * (x - .14), sz * .52, sz * (x + .14), sz], sz // 8, fill=(80, 40, 90, 255))
    return im


def polaroid(kind, sz, angle, rnd, label=None):
    p = Image.new('RGBA', (sz + 24, sz + 60), (255, 252, 245, 255))
    p.alpha_composite(thumb(sz, kind, rnd), (12, 12))
    if label:
        ImageDraw.Draw(p).text(((sz + 24) / 2, sz + 36), label, font=F('Medium', int(sz * .16)), fill=(60, 50, 70), anchor='mm')
    sh = Image.new('RGBA', (p.width + 30, p.height + 30), (0, 0, 0, 0)); ImageDraw.Draw(sh).rectangle([15, 20, p.width + 15, p.height + 22], fill=(0, 0, 0, 90))
    sh = sh.filter(ImageFilter.GaussianBlur(8)); sh.alpha_composite(p, (15, 15))
    return sh.rotate(angle, expand=True, resample=Image.BICUBIC)


def before(W, H):
    im = Image.new('RGBA', (W, H), (30, 30, 36, 255)); d = ImageDraw.Draw(im)
    rnd = random.Random(11)
    cols = 6; gap = 4; s = (W - gap * (cols + 1)) // cols
    kinds = ['food', 'mountain', 'cat', 'beach', 'cafe', 'friends']
    y = int(H * 0.09); r = 0
    while y < H:
        for c in range(cols):
            x = gap + c * (s + gap)
            roll = rnd.random()
            if roll < 0.12:            # screenshot tile
                d.rectangle([x, y, x + s, y + s], fill=(245, 245, 245, 255))
                for k in range(4): d.rectangle([x + 8, y + 10 + k * (s // 5), x + s - 8 - rnd.randint(0, 30), y + 16 + k * (s // 5)], fill=(180, 180, 190, 255))
            elif roll < 0.16:          # bank slip tile, hidden later
                d.rectangle([x, y, x + s, y + s], fill=(225, 245, 230, 255))
                d.rectangle([x + 10, y + 10, x + s - 10, y + 22], fill=(60, 160, 100, 255))
                for k in range(3): d.rectangle([x + 10, y + 32 + k * 14, x + s - 20, y + 38 + k * 14], fill=(150, 170, 160, 255))
            else:
                t = thumb(s, rnd.choice(kinds), rnd)
                if roll > 0.85: t = t.filter(ImageFilter.GaussianBlur(4))     # blurry ones
                im.alpha_composite(t, (x, y))
        y += s + gap; r += 1
    ov = Image.new('RGBA', (W, H), (20, 20, 30, 95)); im.alpha_composite(ov)
    d = ImageDraw.Draw(im)
    for (x, y, t) in ((W * .5, H * .3, '× 3 ซ้ำ'), (W * .35, H * .52, 'เบลอ'), (W * .7, H * .44, 'แคปจอ')):
        bb = d.textbbox((x, y), t, font=F('SemiBold', 26), anchor='mm')
        d.rounded_rectangle([bb[0] - 10, bb[1] - 6, bb[2] + 10, bb[3] + 6], 14, fill=(230, 60, 70, 230)); d.text((x, y), t, font=F('SemiBold', 26), fill='white', anchor='mm')
    return im.convert('RGB')


def after(W, H, tall):
    im = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(im)
    for y in range(H):
        t = y / H; d.line([(0, y), (W, y)], fill=(int(26 + 40 * t), int(16 + 10 * t), int(51 + 40 * t), 255))
    rnd = random.Random(4)
    for _ in range(60):
        x, y = rnd.uniform(0, W), rnd.uniform(0, H * .7); r = rnd.uniform(1, 3)
        d.ellipse([x - r, y - r, x + r, y + r], fill=rnd.choice([(255, 224, 102), (255, 79, 154), (92, 225, 230)]) + (200,))
    ps = int(W * 0.22)
    pol = [('mountain', -12, .02, .13, 'ต.ค.'), ('cat', 10, .70, .12, 'มิ.ย.'), ('beach', 8, -.02, .48, 'ธ.ค.'), ('cafe', -9, .72, .50, 'ก.พ.')]
    for kind, ang, fx, fy, lab in pol:
        p = polaroid(kind, ps, ang, rnd, lab); im.alpha_composite(p, (int(W * fx), int(H * fy)))
    # phone with story slide
    pw = int(W * 0.56); ph = int(pw * 1.9) if tall else int(pw * 1.55)
    px, py = (W - pw) // 2, int(H * 0.12)
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle([px + 6, py + 14, px + pw + 6, py + ph + 14], 40, fill=(0, 0, 0, 140))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([px - 8, py - 8, px + pw + 8, py + ph + 8], 44, fill=(15, 12, 24, 255))
    scr = Image.new('RGBA', (pw, ph)); sd = ImageDraw.Draw(scr)
    for y in range(ph):
        t = y / ph; sd.line([(0, y), (pw, y)], fill=(int(255 - 20 * t), int(120 - 60 * t), int(70 + 60 * t), 255))
    for k in range(9):                                                         # story progress bars
        x0 = 12 + k * (pw - 24) / 9
        sd.rounded_rectangle([x0 + 2, 14, x0 + (pw - 24) / 9 - 2, 19], 3, fill=(255, 255, 255, 255 if k < 3 else 110))
    sd.text((pw / 2, ph * .11), 'ปี 2569 ของฉัน', font=F('Medium', int(pw * .085)), fill='white', anchor='mm')
    sd.text((pw / 2, ph * .27), '456', font=F('Bold', int(pw * .36)), fill=(255, 248, 238), anchor='mm', stroke_width=3, stroke_fill=(200, 60, 90))
    sd.text((pw / 2, ph * .40), 'โมเมนต์ที่เก็บไว้', font=F('SemiBold', int(pw * .075)), fill='white', anchor='mm')
    bowl = thumb(int(pw * .34), 'food', rnd).resize((int(pw * .34), int(pw * .34)))
    m = Image.new('L', bowl.size, 0); ImageDraw.Draw(m).ellipse([0, 0, bowl.size[0], bowl.size[1]], fill=255)
    scr.paste(bowl, (int(pw * .33), int(ph * .47)), m)
    sd.rounded_rectangle([pw * .1, ph * .73, pw * .9, ph * .82], 30, fill=(255, 255, 255, 240))
    sd.text((pw / 2, ph * .775), 'ปีนี้คุณคือ สายกินตัวจริง', font=F('SemiBold', int(pw * .06)), fill=(120, 30, 70), anchor='mm')
    sd.text((pw / 2, ph * .88), 'เม.ย. ถ่ายเยอะสุด · 18 วันรวด · 5 จังหวัด', font=F('Regular', int(pw * .045)), fill='white', anchor='mm')
    mk = Image.new('L', (pw, ph), 0); ImageDraw.Draw(mk).rounded_rectangle([0, 0, pw, ph], 36, fill=255)
    im.paste(scr, (px, py), mk)
    return im.convert('RGB')


def make(W, H, name):
    m = W // 2; tall = H > W
    im = Image.new('RGB', (W, H))
    im.paste(before(m, H), (0, 0)); im.paste(after(W - m, H, tall), (m, 0))
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
    gh = int(H * 0.36)
    for i in range(gh):
        od.line([(0, H - gh + i), (W, H - gh + i)], fill=(22, 12, 40, int(250 * min(1, (i / gh) * 1.25) ** 1.2)))
    im = Image.alpha_composite(im.convert('RGBA'), ov); d = ImageDraw.Draw(im)
    cy = int(H * 0.40); d.ellipse([m - 34, cy - 34, m + 34, cy + 34], fill='white', outline=(0, 0, 0, 60), width=2)
    d.text((m - 14, cy), '◀', font=F('Regular', 26), fill=(40, 40, 40), anchor='mm'); d.text((m + 14, cy), '▶', font=F('Regular', 26), fill=(40, 40, 40), anchor='mm')

    def pill(x, y, t, bg, fg, font, anchor):
        bb = d.textbbox((x, y), t, font=font, anchor=anchor); p = 14
        d.rounded_rectangle([bb[0] - p, bb[1] - p * 0.7, bb[2] + p, bb[3] + p * 0.7], 30, fill=bg)
        d.text((x, y), t, font=font, fill=fg, anchor=anchor)
    top = int(H * 0.115) if tall else 118
    pill(m - 170, top - 50 if tall else 116, 'แกลเลอรีรก ๆ', (0, 0, 0, 190), 'white', F('SemiBold', 32), 'mm')
    pill(m + 170, top - 50 if tall else 116, 'สรุปปีของฉัน!', (255, 79, 154, 255), 'white', F('SemiBold', 32), 'mm')
    pill(W // 2, 46, 'AI วันละแอป · แจกฟรี / Free', (255, 255, 255, 235), (25, 25, 25), F('Medium', 32), 'mm')
    s = 1.0 if tall else 0.85
    chip_y = int(H * 0.62) if tall else int(H * 0.60)
    pill(int(W * 0.25), chip_y, 'ซ่อนสลิป/บัตรให้อัตโนมัติ', (255, 255, 255, 235), (40, 30, 60), F('SemiBold', int(26 * s)), 'mm')
    y = H - int(60 * s)
    d.text((W // 2, y), 'Your whole year of photos, wrapped in 30 seconds', font=F('Regular', int(38 * s)), fill=(235, 235, 235), anchor='ms'); y -= int(76 * s)
    d.text((W // 2, y), 'รูปทั้งปีในมือถือ กลายเป็นสรุปปีของฉัน', font=F('SemiBold', int(56 * s)), fill=(255, 224, 102), anchor='ms'); y -= int(100 * s)
    d.text((W // 2, y), 'RecapMe', font=F('Bold', int(120 * s)), fill='white', anchor='ms', stroke_width=2, stroke_fill=(0, 0, 0))
    im.convert('RGB').save(name)


os.chdir(os.path.dirname(os.path.abspath(__file__)))
make(1080, 1350, 'cover_1080x1350.png'); make(1080, 1080, 'cover_1080x1080.png')
