# 1.14.0: what stands along the border of a zone and keeps out whoever has no tool for it (src/border.gd): brambles, wasp nests, deep mud, spore caps, a
# sandstorm's rocks, a haunted wood, lightning spires, a wall of ice. A row a kind, four looks each, three states of each look (shut, giving way, open).
#   python3 art240_borders.py            writes assets/world/borders.png and borders_air.png (clouds, wasps, ghosts, bubbles)
#   python3 art240_borders.py look       writes /tmp/bd.png, three times its size
import sys
from art171_trees import *
from art171_rocks import boulder, blades, shrooms, crystal
from PIL import Image
W, H = 48, 56; FOOT = H - 4
KINDS = ['bramble', 'wasps', 'mire', 'spores', 'sandstorm', 'ghosts', 'lightning', 'blizzard']
def done(p, d, l=None): p.outline(d, l); return p.a

def cane(p, pts, w, c, r, thorns=True, part=1):
    """One arching cane through three points, thorns along it."""
    (x0, y0), (x1, y1), (x2, y2) = pts; n = 46
    for i in range(n + 1):
        t = i / n; x = (1 - t) ** 2 * x0 + 2 * t * (1 - t) * x1 + t * t * x2; y = (1 - t) ** 2 * y0 + 2 * t * (1 - t) * y1 + t * t * y2; k = max(1, round(w * (1 - t * .55)))
        for a in range(k):
            for b in range(k): p.px(x + a - k / 2, y + b - k / 2, c[min(len(c) - 1, 3 if (a + b) == 0 else 2 if a + b < k else 1)], part)
        if thorns and i % 6 == 3 and i < n - 3:
            s = r.choice([-1, 1]); q = k // 2 + 1; p.px(x + s * q, y - 1, c[-1], part); p.px(x + s * q, y, c[2], part); p.px(x + s * (q + 1), y - 2, c[-1], part)
def bramble(v, o):
    p = Pic(W, H); r = random.Random(40 + v); c = ramp('bark'); red = ramp('berry'); lf = ramp('leaf_dark')
    if o == 2:                                                       # cut down: stubs with pale ends, clippings on the ground
        for i in range(7):
            x = 8 + i * 5.2 + r.uniform(-1.5, 1.5); h = r.uniform(4, 9); limb(p, x, FOOT - r.randrange(3), x + r.uniform(-2, 2), FOOT - h, 2.6, 2, c); p.px(x, FOOT - h - 1, ramp('wood_light')[3], 1); p.px(x + 1, FOOT - h - 1, ramp('wood_light')[4], 1)
        for i in range(9):
            x, y = r.uniform(4, 42), FOOT - r.uniform(-1, 5); s = r.choice([-1, 1])
            for k in range(r.randrange(3, 7)): p.px(x + k * s, y - k * .4, c[2 + k % 2], 1)
        for i in range(12): x, y = r.uniform(4, 43), FOOT - r.uniform(-1, 6); p.px(x, y, lf[4], 2); p.px(x + 1, y, lf[3], 2)
        return done(p, {1: c[0], 2: lf[0]})
    top = [30, 34, 26, 38][v] if o == 0 else 20
    balls = [(24 + r.uniform(-14, 14), FOOT - r.uniform(5, top * .72), r.uniform(6, 10), r.uniform(5, 8)) for _ in range(9 if o == 0 else 6)] + [(12, FOOT - 6, 9, 6), (36, FOOT - 6, 9, 6), (24, FOOT - 7, 11, 7)]
    balls.sort(key=lambda b: b[1]); crown(p, balls, lf, 60 + v * 7, first=1, leaf=(3, 2), grain=.2, bias=-.04)
    for i in range(6 if o == 0 else 4):
        x0 = 6 + i * 36 / (5 if o == 0 else 3) + r.uniform(-2, 2); d = r.choice([-1, 1]) * r.uniform(8, 20); x2 = max(3, min(W - 4, x0 + d)); y1 = FOOT - top - r.uniform(2, 12); y2 = FOOT - r.uniform(2, top * .8)
        cane(p, [(x0, FOOT), ((x0 + x2) / 2, max(3, y1)), (x2, y2)], r.choice([2, 3, 3]), c, r)
    at = [(x, y) for y, x in zip(*np.nonzero(p.z == 2)) if 4 < x < W - 5 and y > 8]
    for x, y in r.sample(at, min(9, len(at))):                       # leaves on top of the canes, and berries
        for a, b, s in ((0, 0, 5), (1, 0, 4), (0, 1, 3), (-1, 0, 4)): p.px(x + a, y + b, lf[s], 2)
    for x, y in r.sample(at, min(7, len(at))): p.px(x, y, red[4], 3); p.px(x + 1, y, red[3], 3); p.px(x, y + 1, red[2], 3); p.px(x + 1, y + 1, red[1], 3)
    return done(p, {1: c[0], 2: lf[0], 3: red[0]}, {2: lf[1]})

def nest(p, cx, cy, rx, ry, seed, asleep):
    """A paper nest: gray-brown bands, a dark hole low on the front."""
    c = ramp('straw'); g = ramp('wood_light'); r = random.Random(seed)
    for y in range(int(cy - ry), int(cy + ry) + 1):
        for x in range(int(cx - rx), int(cx + rx) + 1):
            u, v = (x + .5 - cx) / rx, (y + .5 - cy) / ry; q = u * u + v * v * (1 + .25 * (v > 0))
            if q > 1: continue
            band = math.sin((y + 1.7 * math.cos(u * 2.4)) * 1.55 + seed); s = 3 - (u > .3) - (v > .35) + (u < -.25 and v < .1); s += (band > .55) - (band < -.6)
            p.px(x, y, (g if band > .1 else c)[max(1, min(4, s))], 2)
    hx, hy = cx - rx * .15, cy + ry * .38
    for a in range(-2, 3):
        for b in range(-1, 3):
            if a * a + (b - .5) ** 2 * 1.4 < 5: p.px(hx + a, hy + b, ramp('wood_dark')[0] if asleep else ((255, 176, 58) if abs(a) + abs(b) < 2 else (150, 70, 20)), 2)
def wasps(v, o):
    p = Pic(W, H); b = ramp('bark_dark'); lf = ramp('leaf_autumn'); r = random.Random(80 + v)
    if v == 0:                                                       # a dead tree, a nest hung from its bough
        trunk(p, 15, FOOT, 22, 7, b, 3, roots=3); limb(p, 15, 26, 9, 9, 4, 2, b); limb(p, 15, 24, 34, 13, 4, 2, b); limb(p, 27, 17, 40, 20, 2, 1, b); nest(p, 32, 27, 8, 10, 2, o == 2); limb(p, 32, 14, 32, 18, 2, 2, b)
    elif v == 1:                                                     # one built round a stump
        trunk(p, 24, FOOT, FOOT - 17, 12, b, 5, roots=4); nest(p, 24, FOOT - 21, 13, 13, 4, o == 2); nest(p, 36, FOOT - 11, 5, 6, 7, o == 2)
    elif v == 2:                                                     # a fallen log, two nests on it
        for i in range(34): limb(p, 7 + i, FOOT - 11 + i * .06, 7 + i, FOOT - 1, 1, 1, b)
        for i in range(34): p.px(7 + i, FOOT - 11, b[4], 1); p.px(7 + i, FOOT - 10, b[3], 1); p.px(7 + i, FOOT - 4, b[1], 1)
        nest(p, 17, FOOT - 17, 9, 9, 9, o == 2); nest(p, 33, FOOT - 15, 6, 6, 11, o == 2)
    else:                                                            # a mound in the ground, leaves blown against it
        nest(p, 24, FOOT - 8, 18, 11, 13, o == 2); nest(p, 24, FOOT - 19, 9, 8, 15, o == 2)
    for i in range(16):
        x, y = r.uniform(4, 43), FOOT - r.uniform(-1, 4)
        for a, s in ((0, 4), (1, 3), (2, 2)): p.px(x + a, y - (a == 1), lf[s], 3)
    return done(p, {1: b[0], 2: ramp('wood_dark')[0], 3: lf[0]})

def mire(v, o):
    p = Pic(W, H); m = ramp('mud'); w = ramp('water_swamp'); r = random.Random(120 + v); yy, xx = np.mgrid[0:H, 0:W] + .5; f = leaf_field(W, H, v + 9, (4, 2)); cx, cy, rx, ry = 24, FOOT - 9, 22, 10
    q = ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2 + .13 * f
    for y, x in zip(*np.nonzero(q < 1)):
        e = q[y, x]; s = 1 + (e < .82) + (f[y, x] > .5) - (e > .92)
        if o == 2: s = 3 + (f[y, x] > .35) - (e > .8)                # trodden firm
        p.px(x, y, m[max(0, min(7, s))], 1)
    if o < 2:
        for k in range(3 if o == 0 else 1):                          # the wet shine on it
            x, y, l = r.uniform(9, 26), cy + r.uniform(-6, 5), r.randrange(7, 14)
            for i in range(l): p.px(x + i, y, w[5] if 1 < i < l - 2 else w[3], 1)
            for i in range(2, l - 3): p.px(x + i, y + 1, w[3], 1)
    else:                                                            # the marks of wide shoes
        for k in range(4):
            x, y = 12 + k * 7, cy - 3 + (k % 2) * 6
            for a in range(6):
                for b in range(3): p.px(x + a, y + b, m[1 if b != 1 or a % 2 else 2], 1)
    wd = ramp('bark_dark')
    if v == 1:                                                       # a signpost going under
        for i in range(20): p.px(33 + i * .22, FOOT - 9 - i, wd[3], 2); p.px(34 + i * .22, FOOT - 9 - i, wd[2], 2); p.px(35 + i * .22, FOOT - 9 - i, wd[1], 2)
        for b in range(6):
            for a in range(15): p.px(30 + a, FOOT - 28 + b + a * .3, ramp('wood')[4 if b == 0 else 1 if b == 5 else 3 if (a + b) % 7 else 2], 2)
    if v == 2:                                                       # half a cart wheel
        for i in range(60):
            a = math.pi * (1 + i / 59); p.px(24 + math.cos(a) * 11, FOOT - 8 + math.sin(a) * 13, wd[4 if i < 30 else 3], 2); p.px(24 + math.cos(a) * 10, FOOT - 8 + math.sin(a) * 12, wd[2], 2)
        for a in (1.2, 1.5, 1.8):
            for k in range(10): p.px(24 + math.cos(math.pi * a) * k, FOOT - 8 + math.sin(math.pi * a) * k * 1.15, wd[3], 2)
    if v == 3:                                                       # a dead snag
        limb(p, 30, FOOT - 7, 26, FOOT - 30, 5, 2, wd, 2); limb(p, 28, FOOT - 20, 38, FOOT - 29, 3, 1, wd, 2); limb(p, 27, FOOT - 24, 18, FOOT - 33, 2, 1, wd, 2)
    rd = ramp('grass_swamp')
    for k in range(3):                                               # tufts on the bank
        bx = (4, 41, 20)[k] + r.uniform(-1, 1); by = (cy + 5, cy + 2, cy - 8)[k]
        for j in range(6):
            h = r.uniform(7, 14); d = r.uniform(-3, 3)
            for i in range(int(h)): p.px(bx + j - 2 + d * (i / h) ** 2, by - i, rd[min(7, 2 + int(i / h * 4) + (j < 2))], 3)
    return done(p, {1: m[1], 2: wd[0], 3: rd[1]}, {1: m[2]})

def spores(v, o):
    p = Pic(W, H); r = random.Random(160 + v); cap = ramp(['cloth_purple', 'magic_teal', 'cloth_pink', 'cloth_purple'][v]); st = ramp('bark_pale'); gl = ramp('magic_green')
    def puff(cx, foot, rw, rh, shut):
        for i in range(int(rh * .9)): limb(p, cx, foot - i, cx, foot - i - 1, max(3, rw * .5 - i * .06), max(3, rw * .5), st, 1)
        cy = foot - rh * (.95 if not shut else .72); ry = rh * (.62 if not shut else .42); f = leaf_field(W, H, int(cx) + v, (2, 2))
        for y in range(max(0, int(cy - ry) - 1), int(cy + ry) + 2):
            for x in range(int(cx - rw) - 1, int(cx + rw) + 2):
                if not (0 <= x < W and 0 <= y < H): continue
                a, b = (x + .5 - cx) / rw, (y + .5 - cy) / ry; q = a * a + b * b
                if q > 1 or b > .72: continue
                d = -a * .52 - b * .70 + math.sqrt(1 - q) * .49 + .10 * f[y, x]; s = 1 + (d > .05) + (d > .38) + (d > .78); p.px(x, y, cap[min(len(cap) - 1, s)], 2)
        for k in range(int(rw * .7)):                                # the pores it breathes through
            a, b = r.uniform(-.7, .7), r.uniform(-.65, .4)
            if a * a + b * b < .7:
                x, y = cx + a * rw, cy + b * ry; p.px(x, y, cap[1] if shut else gl[3], 2)
                if not shut: p.px(x + 1, y, gl[4], 2); p.px(x, y - 1, gl[2], 2)
    sh = o == 2; q = 1 if o < 2 else .8
    [lambda: (puff(24, FOOT, 17 * q, 26 * q, sh), puff(40, FOOT, 6, 10, sh)), lambda: (puff(14, FOOT - 1, 10 * q, 29 * q, sh), puff(33, FOOT, 12 * q, 20 * q, sh)), lambda: (puff(26, FOOT - 2, 9 * q, 31 * q, sh), puff(11, FOOT, 8 * q, 18 * q, sh), puff(39, FOOT, 7 * q, 13 * q, sh)), lambda: (puff(33, FOOT - 1, 12 * q, 30 * q, sh), puff(13, FOOT, 10 * q, 14 * q, sh))][v]()
    return done(p, {1: st[0], 2: cap[0]}, {2: cap[1]})

def sandstorm(v, o):
    p = Pic(W, H); c = ramp('sandstone'); s = ramp('desert'); r = random.Random(200 + v)
    if v == 0: boulder(p, 20, FOOT - 2, 14, 17, c, 5); boulder(p, 38, FOOT, 7, 6, c, 8, seams=False)
    elif v == 1: boulder(p, 26, FOOT - 2, 8, 24, c, 12); boulder(p, 13, FOOT, 8, 9, c, 14)
    elif v == 2:                                                     # a pillar worn thin at the waist
        for i in range(40):
            t = i / 39; w = 9 + 6 * abs(t - .45) * 2; 
            for k in range(int(w * 1.3)): p.px(24 - w * .65 + k, FOOT - i, c[max(1, min(5, (5 if k < 3 else 4 if k < w * .55 else 2) - (i % 7 == 3)))], 1)
    else: boulder(p, 15, FOOT - 1, 11, 11, c, 21); boulder(p, 34, FOOT, 11, 14, c, 23)
    f = leaf_field(W, H, v, (5, 1)); 
    for x in range(W):                                               # sand blown up against them
        h = 5 + 4 * math.sin(x * .13 + v * 2) + 2 * math.sin(x * .31 + v)
        if x < 3 or x > W - 4: h -= 3
        for i in range(int(max(0, h))): y = FOOT + 1 - i; p.px(x, y, s[max(2, min(7, 6 - (i < 2) + (f[y, x] > .5) - (f[y, x] < -.7)))], 2)
    return done(p, {1: c[0], 2: s[4]}, {1: c[1], 2: s[5]})

def ghosts(v, o):
    p = Pic(W, H); b = [(34, 30, 46), (52, 48, 68), (78, 74, 98), (110, 108, 134), (150, 150, 174)]; g = ramp('slate'); r = random.Random(240 + v)
    if v == 0:                                                       # bare trees, bent like hands
        trunk(p, 22, FOOT, 26, 7, b, 7, roots=3, lean=3)
        for x, y, e, f, w in ((24, 28, 38, 12, 4), (24, 30, 9, 16, 4), (35, 16, 44, 17, 2), (35, 16, 36, 4, 2), (12, 18, 4, 20, 2), (12, 18, 13, 6, 2), (24, 27, 25, 8, 3)): limb(p, x, y, e, f, w, 1, b)
    elif v == 1:                                                     # a leaning gravestone and a smaller one
        for i in range(24):
            for k in range(16):
                if i > 19 and abs(k - 7.5) > 7.5 - (i - 19) * 1.7: continue
                p.px(12 + k + i * .16, FOOT - i, g[max(1, min(5, (5 if k < 2 else 4 if k < 10 else 2) - ((k * 7 + i * 3) % 23 == 0)))], 2)
        for i in range(9):
            if i != 5: p.px(17 + i * .16 + 3, FOOT - 8 - i, g[1], 2); p.px(18 + i * .16 + 3, FOOT - 8 - i, g[1], 2)
        for k in range(8): p.px(17 + 2 + k, FOOT - 14, g[1], 2)
        for i in range(13):
            for k in range(10): p.px(34 + k - i * .1, FOOT - i, g[max(1, 4 - (k > 5) - (k > 8) + (k < 1))], 2)
    elif v == 2:                                                     # a crooked post with a dead lantern
        limb(p, 20, FOOT, 23, 14, 4, 3, b); limb(p, 23, 14, 36, 11, 2, 2, b); limb(p, 35, 11, 35, 16, 1, 1, b)
        for y in range(9):
            for x in range(7): p.px(32 + x, 16 + y, (90, 200, 190) if o < 2 and 1 < x < 5 and 2 < y < 7 else b[1 if x > 4 else 3 if x else 2], 2)
    else:
        trunk(p, 30, FOOT, 34, 6, b, 11, roots=2, lean=-4)
        for x, y, e, f, w in ((27, 34, 14, 22, 3), (27, 34, 40, 20, 3), (16, 24, 8, 26, 2), (16, 24, 12, 14, 2), (38, 22, 44, 25, 1), (27, 33, 29, 16, 3)): limb(p, x, y, e, f, w, 1, b)
    for i in range(20):
        x = r.uniform(3, 44); h = r.uniform(2, 6)
        for k in range(int(h)): p.px(x + k * .3, FOOT + 1 - k, b[2 + (k > 2)], 1)
    return done(p, {1: b[0], 2: g[0]}, {1: b[1]})

def lightning(v, o):
    p = Pic(W, H); r = random.Random(280 + v); on = o < 2; c = ramp(['crystal_violet', 'crystal_blue', 'crystal_violet', 'crystal_pink'][v]); st = ramp('slate')
    def spire(cx, foot, w, h, lean):
        for i in range(h):
            t = i / h; k = w * (1 - max(0, t - .62) / .38 * .96) * (.8 + .2 * min(1, t * 3)); x = cx + lean * t
            for a in range(int(-k), int(k) + 1):
                u = a / max(1, k); s = 4 if u < -.55 else 3 if u < -.05 else 1 if u < .6 else 2
                if abs((i * .8 + a * 1.5) % 19) < 1 and s > 1: s -= 1
                p.px(x + a, foot - i, c[s], 1)
        if on:
            for i in range(int(h * .35), h - 3): p.px(cx + lean * i / h - .6 * w * .3, foot - i, (255, 255, 255) if i % 3 else c[4], 1)
    [lambda: (spire(24, FOOT - 1, 6, 47, 2), spire(13, FOOT, 4, 22, -3), spire(36, FOOT, 4, 17, 4)), lambda: (spire(16, FOOT - 1, 5, 40, -2), spire(32, FOOT, 5, 30, 3)), lambda: (spire(28, FOOT - 1, 7, 38, -3), spire(14, FOOT, 4, 26, -4), spire(40, FOOT, 3, 13, 2)), lambda: (spire(22, FOOT - 1, 5, 45, 1), spire(35, FOOT, 5, 24, 5), spire(10, FOOT, 3, 14, -2))][v]()
    for x, w, h in ((8, 6, 4), (22, 8, 5), (38, 6, 4)): boulder(p, x, FOOT + 1, w, h * .6, st, v * 5 + x, part=2, seams=False)
    return done(p, {1: c[0], 2: st[0]})

def blizzard(v, o):
    p = Pic(W, H); r = random.Random(320 + v); c = ramp('ice'); s = ramp('snow')
    def spike(cx, foot, w, h, lean):
        for i in range(h):
            t = i / h; k = w * (1 - t) ** .75
            for a in range(int(-k), int(k) + 1):
                u = a / max(1, k); q = 4 if u < -.4 else 3 if u < .1 else 1 if u < .65 else 2; p.px(cx + lean * t * t * 8 + a, foot - i, c[q], 1)
    [lambda: (spike(22, FOOT, 11, 44, .6), spike(36, FOOT, 7, 26, 1.)), lambda: (spike(14, FOOT, 8, 34, -.5), spike(31, FOOT, 10, 40, .8)), lambda: (boulder(p, 24, FOOT - 1, 18, 14, c, 7, cap=('snow', 7, 6)),), lambda: (spike(27, FOOT, 9, 36, .4), boulder(p, 13, FOOT, 10, 9, c, 9, cap=('snow', 5, 6)), spike(39, FOOT, 5, 18, .8))][v]()
    f = leaf_field(W, H, v, (4, 2))
    for x in range(W):
        h = 7 + 4 * math.sin(x * .15 + v * 1.7) + 2 * math.sin(x * .37 + v)
        if x < 3 or x > W - 4: h -= 4
        for i in range(int(max(0, h))): y = FOOT + 1 - i; p.px(x, y, s[max(3, min(7, 6 + (i > h - 3) - (i < 2) + (f[y, x] > .6)))], 3)
    return done(p, {1: c[0], 3: s[4]}, {3: s[5]})

FN = {k: globals()[k] for k in KINDS}
def sheet():
    im = Image.new('RGBA', (W * 12, H * len(KINDS)))
    for j, k in enumerate(KINDS):
        for v in range(4):
            for o in range(3): im.paste(Image.fromarray(FN[k](v, o)), ((v * 3 + o) * W, j * H))
    return im
def air():
    """What drifts over them. Row 0: four soft clouds, 96x48, white, as thick as their alpha. Row 1 (from y 48), 16x16 each: a wasp's four frames, six of a ghost, four of a bubble."""
    im = np.zeros((72, 384, 4), np.uint8); yy, xx = np.mgrid[0:48, 0:96] + .5
    for k in range(4):
        r = random.Random(k * 17 + 3); d = np.zeros((48, 96))
        for _ in range(16):
            x, y, a, b = r.gauss(48, 15), r.gauss(25, 5), r.uniform(11, 24), r.uniform(6, 11); d += r.uniform(.25, .5) * np.exp(-(((xx - x) / a) ** 2 + ((yy - y) / b) ** 2) * 1.6)
        ed = np.clip(np.minimum(np.minimum(xx, 96 - xx) / 20, np.minimum(yy, 48 - yy) / 12), 0, 1); d = (1 - np.exp(-d)) * ed * ed * (3 - 2 * ed); im[0:48, k * 96:k * 96 + 96, :3] = 255; im[0:48, k * 96:k * 96 + 96, 3] = (d * 255 * .95).astype(np.uint8)
    def px(cx, x, y, c):
        if 0 <= x < 16 and 0 <= y < 24: im[48 + int(y), cx * 16 + int(x)] = (*c[:3], c[3] if len(c) > 3 else 255)
    Y, K, B = (255, 201, 52), (38, 26, 24), (196, 120, 20)
    for f in range(4):                                               # a wasp: striped, its wings up and down
        for x, c in ((5, B), (6, Y), (7, K), (8, Y), (9, K), (10, B)): px(f, x, 8, c); px(f, x, 9, tuple(int(q * .75) for q in c))
        px(f, 4, 8, K); px(f, 11, 9, K); w = (235, 240, 250, 220)
        for a, b in (((7, 6), (8, 5)), ((7, 7), (8, 6)), ((6, 7), (9, 7)), ((7, 7), (8, 6)))[f]: px(f, a, b, w); px(f, a + 1, b, w)
    for f in range(6):                                               # a ghost: a hood, two eyes, a tail that waves
        for y in range(3, 22):
            for x in range(16):
                t = (y - 3) / 19; half = 5.2 * min(1, math.sqrt(max(0, (y - 2.2) / 4))) * (1 - max(0, t - .55) * 1.7); cx = 8 + math.sin(t * 4 + f * 1.047) * t * 2.2; u = (x + .5 - cx) / max(.4, half)
                if abs(u) <= 1 and half > .4: al = int(225 * (1 - max(0, t - .35) * 1.35)); im[48 + y, (4 + f) * 16 + x] = ((226, 250, 246) if u < -.2 else (170, 216, 222) if u < .5 else (118, 166, 190)) + (max(0, al),)
        for x in (6, 9):
            for y in (8, 9, 10): im[48 + y, (4 + f) * 16 + x] = (22, 34, 60, 255)
        im[48 + 12, (4 + f) * 16 + 7] = im[48 + 12, (4 + f) * 16 + 8] = im[48 + 13, (4 + f) * 16 + 7] = im[48 + 13, (4 + f) * 16 + 8] = (22, 34, 60, 255)
    m = ramp('mud')
    for f in range(4):                                               # a bubble in the mud: small, big, popping, a ring
        R = [2.2, 3.6, 4.2, 5.5][f]
        for y in range(16):
            for x in range(16):
                d = math.hypot(x + .5 - 8, (y + .5 - 10) * 1.25)
                if f < 2 and d < R: px(10 + f, x, y, m[5] if x < 8 and y < 10 else m[3])
                elif f >= 2 and R - 1.1 < d < R and (f == 2 or (x + y) % 3): px(10 + f, x, y, m[5])
        if f < 2: px(10 + f, 6 + (f == 0), 8, (236, 226, 200))
    return Image.fromarray(im)
def sign():
    """The board where a road runs into a border: the tool it takes goes on it (its 24 px picture, set down by the game)."""
    p = Pic(40, 50); w = ramp('wood'); d = ramp('wood_dark'); u = ramp('ui_paper'); r = random.Random(5)
    for x in (9, 27):
        for i in range(17): p.px(x, 48 - i, w[4], 1); p.px(x + 1, 48 - i, w[3], 1); p.px(x + 2, 48 - i, w[1], 1)
    for y in range(3, 35):
        for x in range(3, 37):
            if (x in (3, 36)) and (y in (3, 34)): continue
            e = x < 6 or x > 33 or y < 6 or y > 31; p.px(x, y, w[5 if y == 3 else 4 if y < 6 or x < 5 else 2 if e else 3] if e else u[3 if (x + y) % 11 and y < 30 else 2], 1)
    for x, y in ((5, 5), (34, 5), (5, 32), (34, 32)): p.px(x, y, ramp('iron')[4], 1)
    for x in range(-2, 20): 
        if r.random() < .8: h = r.randrange(2, 6); [p.px(9 + x, 48 - k, ramp('grass_meadow')[3 + (k > 2)], 2) for k in range(h)]
    return Image.fromarray(done(p, {1: d[0], 2: ramp('grass_meadow')[1]}))
if __name__ == '__main__':
    a, b = sheet(), air()
    if 'look' in sys.argv:
        bg = Image.new('RGBA', a.size, (92, 124, 84, 255)); bg.alpha_composite(a); o = Image.new('RGBA', (a.width, a.height + 72), (60, 74, 90, 255)); o.paste(bg, (0, 0)); o.alpha_composite(b, (0, a.height)); o.resize((o.width * 2, o.height * 2), 0).save('/tmp/bd.png')
    else: sign().save(R + '/assets/world/border_sign.png'); a.save(R + '/assets/world/borders.png'); b.save(R + '/assets/world/borders_air.png')
