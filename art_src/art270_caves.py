#!/usr/bin/env python3
"""1.17.0: the mouths of the small caves, one for each zone, in its own rock: a heap of boulders round a hole, with what grows or gathers on them there.
There was one gray dome for all twelve.   python3 art270_caves.py [look]   writes assets/world/caves.png, a cell of 72 x 58 for each zone in ZONES' order"""
import sys
from art171_rocks import *
W, H = 72, 58
ZONES = ['meadow', 'forest', 'autumn', 'coast', 'swamp', 'fungal', 'steppe', 'desert', 'barrens', 'volcanic', 'crystal', 'tundra']      # DB.ZONE_ORDER
def tufts(p, col, xs, seed, foot, tall=1.):
    r = random.Random(seed); c = ramp(col)
    for x in xs:
        for i in range(5):
            h = int(r.uniform(4, 8) * tall); a = r.uniform(-.35, .35)
            for k in range(h): p.px(x + i * 1.4 - 3 + a * k * k * .18, foot - k, c[min(len(c) - 1, 2 + k // 2)], 3)
def ledge(p, seed, col, n):
    """What hangs over the top of the hole: roots, moss, or ice."""
    r = random.Random(seed); c = ramp(col); cx = W / 2
    for i in range(n):
        x = cx - 9 + 18 * i / max(1, n - 1) + r.uniform(-.6, .6); top = 29 + abs(x - cx) * .34; l = r.randrange(3, 9)
        for k in range(l): p.px(x + (0 if col == 'ice' else math.sin(k * .8 + i) * .8), top + k, c[max(1, len(c) - 1 - k // 2)], 4); col == 'ice' and k < l - 3 and p.px(x + 1, top + k, c[max(1, len(c) - 3)], 4)
def leaves(p, col, n, seed, y0, y1):
    r = random.Random(seed); c = ramp(col)
    for _ in range(n):
        x, y = r.randrange(6, W - 6), r.randrange(y0, y1)
        if p.a[y, x, 3] and p.z[y, x] != 9: s = r.randrange(2, len(c)); p.px(x, y, c[s], 3); p.px(x + 1, y, c[max(1, s - 1)], 3)
def shard(p, x, foot, l, wd, a, col):
    c = ramp(col); m = len(c) - 1
    for i in range(int(l * 3)):
        t = i / (l * 3); ww = wd if t < .7 else wd * (1 - t) / .3
        for k in np.arange(-ww, ww + .01, .5): p.px(x + math.sin(a) * l * t + k, foot - math.cos(a) * l * t, c[m if k < -ww * .4 else m - 1 if k < ww * .2 else max(1, m - 3)], 2)
def cap_(p, x, foot, h, rx, ry, col):
    s = ramp('cloth_white'); c = ramp(col)
    for y in range(h): [p.px(x + k, foot - y, s[3 if k < 0 else 1], 4) for k in (-1, 0, 1)]
    for y in range(int(-ry), 2):
        for k in range(int(-rx), int(rx) + 1):
            if (k / rx) ** 2 + (y / ry) ** 2 <= 1: v = -.5 * k / rx - .7 * y / ry; p.px(x + k, foot - h + y, c[4 if v > .7 else 3 if v > .3 else 2 if v > 0 else 1], 2)
    p.px(x - rx * .3, foot - h - ry * .5, s[4], 2); p.px(x + rx * .4, foot - h - ry * .4, s[4], 2)
def rib(p, x, foot, d):
    b = ramp('bark_pale')
    for k in range(60): t = k / 59; a = 1.5 * t; q = (x + d * (12 * math.sin(a) ** 1.6), foot - 26 * math.sin(t * 1.62)); [p.px(q[0] + j, q[1], b[-1 if j == 0 else -3], 5) for j in (0, 1)]
def mouth(z):
    col, cap = {'meadow': ('stone_warm', ('grass_meadow', 4, 5)), 'forest': ('stone', ('leaf_dark', 5, 4)), 'autumn': ('stone_warm', ('grass_autumn', 3, 4)), 'coast': ('stone', None), 'swamp': ('stone_warm', ('grass_swamp', 5, 4)), 'fungal': ('slate', ('moss_fungal', 4, 4)),
                'steppe': ('clay', ('grass_steppe', 3, 4)), 'desert': ('sandstone', None), 'barrens': ('bark_pale', None), 'volcanic': ('basalt', None), 'crystal': ('slate', None), 'tundra': ('slate', S)}[z]
    seed = 100 + ZONES.index(z) * 7; r = random.Random(seed); p = Pic(W, H); c = ramp(col); foot = H - 4; cx = W / 2; c = c if len(c) >= 5 else c + [c[-1]]
    j = lambda a: r.uniform(-a, a)
    boulder(p, cx, foot, 21, 18, c, seed + 6, seams=False)      # what fills the gaps between the rest
    boulder(p, cx + j(2), foot - 12, 23 + j(1.5), 15 + j(1), c, seed, cap=cap); boulder(p, cx - 13 + j(1.5), foot - 15 + j(2), 12, 10 + j(1), c, seed + 1, cap=cap); boulder(p, cx + 14 + j(1.5), foot - 13 + j(2), 11.5, 9.5 + j(1), c, seed + 2, cap=cap)
    boulder(p, cx + j(3), foot - 24 + j(1), 13, 8.4, c, seed + 3, cap=cap)      # the stone over the hole
    boulder(p, cx - 21 + j(1), foot, 11, 9.5 + j(1), c, seed + 4, cap=cap); boulder(p, cx + 21 + j(1), foot + 1, 11.5, 8.6 + j(1), c, seed + 5, cap=cap)
    # the hole: an arch, black at its heart, with the first yard of floor and wall still in the light
    ink = ramp('ink'); wall = ramp(col)
    for y in range(26, H - 2):
        for x in range(int(cx - 13), int(cx + 14)):
            u = (x + .5 - cx) / 10.6; v = (y - (foot + 1)) / 24.0; e = u * u + (v * v if v < 0 else 0) + .05 * math.sin(x * 1.7 + seed) + .04 * math.sin(y * 2.1)
            if e > 1 or y > foot + 1: continue
            q = 0 if e < .52 else 1 if e < .78 else 2; s = ink[q] if q < 2 else wall[0]
            if y > foot - 3 and q == 0: s = ink[1] if y == foot - 2 else wall[0]      # a lip of floor
            p.px(x, y, s, 9)
    boulder(p, cx - 13 + j(1), foot + 2, 4.4, 3.4, c, seed + 8, seams=False); boulder(p, cx + 12.5 + j(1), foot + 2, 5, 3.8, c, seed + 9, seams=False)
    if z == 'meadow': tufts(p, 'leaf', (8, 62), seed, foot + 1); leaves(p, 'petal_yellow', 5, seed, 8, 26)
    if z == 'forest': ledge(p, seed, 'bark', 7); tufts(p, 'leaf_dark', (7, 64), seed, foot + 1, 1.2)
    if z == 'autumn': ledge(p, seed, 'leaf_autumn', 6); leaves(p, 'leaf_autumn', 26, seed, 6, H - 5)
    if z == 'coast': leaves(p, 'cloth_white', 14, seed, 26, H - 6); leaves(p, 'leaf_teal', 16, seed + 1, 40, H - 4); tufts(p, 'leaf_teal', (63,), seed, foot + 1, .8)
    if z == 'swamp': ledge(p, seed, 'grass_swamp', 9); tufts(p, 'reed', (6, 60, 65), seed, foot + 1, 1.7)
    if z == 'fungal': cap_(p, 9, foot + 1, 11, 7, 5, 'crystal_violet'); cap_(p, 63, foot + 1, 7, 5, 4, 'magic_teal'); cap_(p, 45, 20, 5, 5, 4, 'crystal_violet'); ledge(p, seed, 'magic_teal', 4)
    if z == 'steppe': tufts(p, 'wheat', (7, 13, 62), seed, foot + 1, 1.4)
    if z == 'desert':
        sd = ramp('sand')
        for x in range(2, W - 2):
            t = 3.2 * math.exp(-((x - 8) / 9) ** 2) + 4.6 * math.exp(-((x - 64) / 10) ** 2)
            for k in range(int(t)): p.px(x, foot + 1 - k, sd[5 if k == int(t) - 1 else 4], 3)
    if z == 'barrens': rib(p, 10, foot + 1, 1); rib(p, 62, foot + 1, -1); leaves(p, 'clay', 12, seed, 14, H - 6)
    if z == 'volcanic':
        fi = ramp('fire'); rr = random.Random(seed)
        for _ in range(7):
            x, y = rr.randrange(10, W - 10), rr.randrange(14, 34)
            for k in range(rr.randrange(6, 13)):
                if 0 <= y + k < H and p.a[y + k, x, 3] and p.z[y + k, x] != 9: p.px(x, y + k, fi[4 if k % 4 == 1 else 3 if k % 2 else 2], 1)
                x += rr.choice([-1, 0, 0, 1]); x = min(W - 3, max(2, x))
        for x in range(int(cx - 6), int(cx + 7)): p.px(x, foot, fi[2], 9); abs(x - cx) < 5 and p.px(x, foot - 1, fi[1], 9)
    if z == 'crystal': [shard(p, *q) for q in ((9, foot + 1, 16, 2.6, -.25, 'crystal_blue'), (14, foot + 1, 11, 2.2, .3, 'crystal_pink'), (63, foot + 1, 19, 3, .2, 'crystal_violet'), (58, foot + 1, 10, 2, -.35, 'crystal_blue'), (40, 14, 11, 2.2, .15, 'crystal_pink'), (30, 17, 8, 1.8, -.3, 'crystal_violet'))]
    if z == 'tundra': ledge(p, seed, 'ice', 8)
    d = {1: c[0], 2: ramp('crystal_violet')[0], 3: ramp(cap[0])[0] if cap else c[0], 4: ink[1], 5: ramp('bark_pale')[0], 9: ink[0]}; p.outline(d, {**d, 1: c[1], 3: ramp(cap[0])[1] if cap else c[1]}); return p
if __name__ == '__main__':
    im = Image.new('RGBA', (W * 12, H)); [im.paste(Image.fromarray(mouth(z).a), (i * W, 0)) for i, z in enumerate(ZONES)]
    if 'look' in sys.argv:
        bg = Image.new('RGB', (W * 6 * 4, H * 2 * 4), (104, 146, 92)); big = im.resize((im.width * 4, im.height * 4), 0); bg.paste(big.crop((0, 0, W * 24, H * 4)), (0, 0), big.crop((0, 0, W * 24, H * 4))); bg.paste(big.crop((W * 24, 0, W * 48, H * 4)), (0, H * 4), big.crop((W * 24, 0, W * 48, H * 4))); bg.save('/tmp/caves.png')
    else: im.save(os.path.join(R, 'assets/world/caves.png'))
