# Mekân dokuları (karo, mermer, panel): PIL ile çizilir, yalnız pişirmede kullanılır
import math, os, random
from PIL import Image, ImageDraw
T = '/tmp/tabak-doku'; os.makedirs(T, exist_ok=True); A = 4
def sheet(n, bg): im = Image.new('RGB', (n * A, n * A), bg); return im, ImageDraw.Draw(im)
def done(im, name): im = im.resize((im.width // A, im.height // A), Image.LANCZOS); p = f'{T}/{name}.png'; im.save(p); return p
def poly(d, cx, cy, r1, r2, n, c, a0=0): d.polygon([(cx + math.cos(a0 + i * math.pi / n) * (r1 if i % 2 == 0 else r2), cy + math.sin(a0 + i * math.pi / n) * (r1 if i % 2 == 0 else r2)) for i in range(2 * n)], fill=c)
def petal(d, cx, cy, a, r0, r1, w, c):
    p = []
    for s in (1, -1):
        rng = range(0, 13) if s == 1 else range(12, -1, -1)
        for i in rng: t = i / 12; r = r0 + (r1 - r0) * t; q = s * w * math.sin(math.pi * t) ** .8; p.append((cx + math.cos(a) * r - math.sin(a) * q, cy + math.sin(a) * r + math.cos(a) * q))
    d.polygon(p, fill=c)
def iznik():
    n = 512 * A; im, d = sheet(512, (244, 243, 236)); B, Q, R = (24, 62, 150), (22, 138, 150), (196, 52, 36)
    for cx, cy in ((n / 2, n / 2),):
        poly(d, cx, cy, n * .47, n * .37, 8, B); poly(d, cx, cy, n * .435, n * .345, 8, (240, 243, 240))
        for i in range(8): petal(d, cx, cy, i * math.pi / 4, n * .07, n * .33, n * .062, Q); petal(d, cx, cy, i * math.pi / 4, n * .13, n * .27, n * .028, (236, 242, 240)); petal(d, cx, cy, (i + .5) * math.pi / 4, n * .1, n * .3, n * .035, B); x, y = cx + math.cos((i + .5) * math.pi / 4) * n * .325, cy + math.sin((i + .5) * math.pi / 4) * n * .325; d.ellipse([x - n * .02, y - n * .02, x + n * .02, y + n * .02], fill=R)
        poly(d, cx, cy, n * .085, n * .05, 8, R); d.ellipse([cx - n * .025, cy - n * .025, cx + n * .025, cy + n * .025], fill=(244, 243, 236))
    for cx in (0, n):
        for cy in (0, n): poly(d, cx, cy, n * .19, n * .14, 8, Q); poly(d, cx, cy, n * .13, n * .08, 8, (244, 243, 236)); poly(d, cx, cy, n * .07, n * .04, 8, R)
    for k in (0, n): d.line([(k, 0), (k, n)], fill=(196, 190, 176), width=10); d.line([(0, k), (n, k)], fill=(196, 190, 176), width=10)
    return done(im, 'iznik')
def marble():
    n = 1024 * A // 2; im = Image.new('RGB', (n, n), (232, 225, 212)); d = ImageDraw.Draw(im); R = random.Random(4); G, K, Q = (196, 158, 92), (120, 46, 40), (28, 96, 104)
    for k in range(60):
        x, y, a = R.random() * n, R.random() * n, .6 + R.random() * .5; p = [(x, y)]
        for i in range(16): a += (R.random() - .5) * .7; x += math.cos(a) * n * .03; y += math.sin(a) * n * .03; p.append((x, y))
        c = 205 + R.randrange(22); d.line(p, fill=(c, c - 5, c - 16), width=R.choice([3, 5, 8]))
    c = n / 2; poly(d, c, c, n * .4, n * .3, 8, G); poly(d, c, c, n * .385, n * .288, 8, Q); poly(d, c, c, n * .3, n * .21, 8, (232, 225, 212)); poly(d, c, c, n * .2, n * .13, 8, K); poly(d, c, c, n * .1, n * .06, 8, G)
    for x in (0, n):
        for y in (0, n): poly(d, x, y, n * .15, n * .11, 4, K, 0); poly(d, x, y, n * .1, n * .07, 4, G, 0)
    w = 14
    for k in (0, n): d.line([(k, 0), (k, n)], fill=G, width=w); d.line([(0, k), (n, k)], fill=G, width=w)
    im = im.resize((1024, 1024), Image.LANCZOS); p = f'{T}/marble.png'; im.save(p); return p
def vault():
    n = 1024 * A // 2; im = Image.new('RGB', (n, n), (18, 74, 88)); d = ImageDraw.Draw(im); G, D, R = (226, 180, 88), (12, 52, 66), (150, 44, 36); c = n / 2
    for x, y, k in ((c, c, 1), (0, 0, .62), (n, 0, .62), (0, n, .62), (n, n, .62)):
        poly(d, x, y, n * .44 * k, n * .37 * k, 12, G); poly(d, x, y, n * .425 * k, n * .357 * k, 12, D)
        for i in range(12): petal(d, x, y, i * math.pi / 6, n * .1 * k, n * .34 * k, n * .038 * k, G); petal(d, x, y, i * math.pi / 6, n * .14 * k, n * .3 * k, n * .022 * k, R if i % 2 else (18, 74, 88))
        poly(d, x, y, n * .1 * k, n * .07 * k, 12, G); poly(d, x, y, n * .06 * k, n * .03 * k, 8, R)
    im = im.resize((1024, 1024), Image.LANCZOS); p = f'{T}/vault.png'; im.save(p); return p
def panel(dark=False):
    n = 1024; im = Image.new('RGB', (n * 2, n * 2), (52, 58, 68) if dark else (224, 228, 232)); d = ImageDraw.Draw(im); R = random.Random(9 if dark else 3); N = 2 * n; q = 8 if dark else 4; s = N // q
    for i in range(q):
        for j in range(q):
            k = R.randrange(-9, 10); b = (52, 58, 68) if dark else (224, 228, 232); x, y = i * s, j * s; d.rounded_rectangle([x + 7, y + 7, x + s - 7, y + s - 7], 26, fill=tuple(v + k for v in b), outline=(24, 28, 34) if dark else (150, 158, 168), width=7)
            for a in (26, s - 34):
                for e in (26, s - 34): d.ellipse([x + a, y + e, x + a + 9, y + e + 9], fill=(30, 34, 40) if dark else (140, 148, 158))
            t = R.random()
            if not dark and t < .3: [d.rounded_rectangle([x + 90, y + 120 + m * 46, x + s - 90, y + 142 + m * 46], 10, fill=(92, 102, 116)) for m in range(6)]
            elif not dark and t < .5: d.rectangle([x + 60, y + s - 130, x + s - 60, y + s - 92], fill=(236, 122, 34)); d.rounded_rectangle([x + 70, y + 70, x + 200, y + 150], 14, fill=(36, 44, 58))
            elif dark and t < .16: [d.line([(x + 40 + m * 30, y + 40), (x + 40 + m * 30, y + s - 40)], fill=(28, 32, 38), width=12) for m in range(6)]
    im = im.resize((n, n), Image.LANCZOS); p = f'{T}/{"dark" if dark else "panel"}.png'; im.save(p); return p
