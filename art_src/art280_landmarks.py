"""1.18.0: the landmarks of Mirefen and Emberfall: fourteen big things that stand by the roads, each unlike anything else in the game, so that a
player can say "left at the kettle". Trees and rock are painted as in art280_land_trees.py; what somebody built is a solid model (art92_cityin_vox.py),
some of it leaning. Where each stands is in data/scenes/swamp.json and volcanic.json.
    python3 art280_landmarks.py look [names]     draws them to /tmp/lands/marks.png on the ground they stand on"""
import json, math, os, random, sys
import numpy as np
from PIL import Image
from art171_trees import Pic, ramp, crown, ball_ring, leaf_field, limb, R
from art171_rocks import boulder
from art280_land_trees import rr, curve, strands, shelf, CY
from art280_land_bits import disc, field
from art92_cityin_vox import Vox, mid
import art92_cityin_vox as VX


# ==================================================================== tools
def poly(p, pts, f, part=1):
    """A flat shape: f(x, y) gives the color of each of its pixels."""
    from PIL import ImageDraw
    im = Image.new('L', (p.w, p.h), 0); ImageDraw.Draw(im).polygon([(float(x), float(y)) for x, y in pts], fill=255); m = np.array(im) > 0
    for y, x in zip(*np.nonzero(m)):
        c = f(x, y)
        if c is not None: p.px(x, y, c, part)
    return m


def vset(v, m, col, n=None, glow=False, flat=False): v._set(m & (np.ones_like(v.m, bool)), col, glow, n, flat=flat)


def bricks(v, x0, y0, z0, x1, y1, z1, cols, mortar, bw=9, bh=6, seed=1, where=None):
    """Courses of stone: every block of one shade, the joints dark, each course set half a block along."""
    x0, y0, z0, x1, y1, z1 = v._clip(x0, y0, z0, x1, y1, z1); X, Y, Z = np.meshgrid(np.arange(x0, x1), np.arange(y0, y1), np.arange(z0, z1), indexing='ij'); c = (Z - z0) // bh; off = (c % 2) * (bw // 2); bx, by = (X - x0 + off) // bw, (Y - y0 + off) // bw; r = np.random.RandomState(seed).randint(0, 1 << 30, 4)
    h = ((c * 7349 + bx * 911 + by * 3571 + int(r[0]) % 9973) * 2654435761 >> 7) % len(cols); joint = ((Z - z0) % bh == 0) | ((X - x0 + off) % bw == 0) & ((Y == y1 - 1) | (Y == y0)) | ((Y - y0 + off) % bw == 0) & ((X == x0) | (X == x1 - 1)); ids = np.array([mid(q) for q in cols]); m = np.where(joint, mid(mortar), ids[h]); sub = v.m[x0:x1, y0:y1, z0:z1]
    keep = np.ones(m.shape, bool) if where is None else where(X, Y, Z); sub[keep] = m[keep]; v.n[x0:x1, y0:y1, z0:z1][keep] = 0; v.glow[x0:x1, y0:y1, z0:z1][keep] = False; v.flat[x0:x1, y0:y1, z0:z1][keep] = False; v.cap[x0:x1, y0:y1, z0:z1][keep] = False


def lean(v, k, ky=0.):
    """The whole model pushed over: every layer a little further along than the one under it."""
    for z in range(v.H):
        d = int(round(k * z)); e = int(round(ky * z))
        for a in (v.m, v.n, v.cap, v.glow, v.flat):
            s = a[:, :, z]; o = np.full_like(s, -1 if a is v.m else 0)
            xs0, xs1 = max(0, d), min(v.W, v.W + d); ys0, ys1 = max(0, e), min(v.D, v.D + e); o[xs0:xs1, ys0:ys1] = s[xs0 - d:xs1 - d, ys0 - e:ys1 - e]; a[:, :, z] = o
    return v


def mossy(v, cols, seed, share=.4, zmax=999, top=True):
    """Moss on what faces up, in clumps, hanging a little way down the front."""
    on = v.m >= 0; up = np.zeros_like(on); up[:, :, :-1] = on[:, :, 1:]; f = field(v.W + 4, v.D + 4, seed, 6)[:v.D, :v.W].T; g = np.random.RandomState(seed).randint(1, 6, (v.W, v.D)); ids = [mid(c) for c in cols]
    for x, y, z in zip(*np.nonzero(on & ~up)):
        if z > zmax or v.glow[x, y, z] or f[x, y] > share: continue
        v.m[x, y, z] = ids[0]; v.n[x, y, z] = 0
        for k in range(1, g[x, y] if f[x, y] < share * .7 else 1):
            if z - k >= 0 and on[x, y, z - k] and (y + 1 >= v.D or not on[x, y + 1, z - k]): v.m[x, y, z - k] = ids[min(len(ids) - 1, k)]; v.n[x, y, z - k] = 0


def waterline(im, y0, col=('water_swamp:0', 'water_swamp:2', 'water_swamp:4'), seed=1, foot=0):
    """Where something stands in water: the rows under y0 are gone, and there are broken rings round it."""
    a = np.array(im); c = rr(col); r = random.Random(seed); xs = np.nonzero(a[y0 - 1, :, 3])[0]
    a[y0:, :, 3] = 0
    if len(xs) == 0: return Image.fromarray(a)
    x0, x1 = xs.min(), xs.max(); mid_ = (x0 + x1) / 2
    for x in range(x0, x1 + 1):                                              # the line where it goes in, and short strokes of light round that, longer toward the middle
        if a.shape[0] > y0 and x % 13 != 5: a[y0, x] = (*c[0], 255)
    for dy, inn, q in ((1, 1, 1), (2, -3, 2), (4, 7, 1), (5, 2, 2)):
        x = x0 + inn + r.randrange(0, 5)
        while x < x1 - inn:
            l = r.randrange(4, 10)
            for k in range(l):
                if x + k < x1 - inn and y0 + dy < a.shape[0]: a[y0 + dy, x + k] = (*c[q], 255)
            x += l + r.randrange(3, 9)
    return Image.fromarray(a)


def arr(p): return Image.fromarray(p.a)
WOOD = ['bark_dark:0', 'bark_dark:1', 'bark_dark:2', 'bark_dark:3', 'bark_pale:1', 'bark_pale:2']
SILVER = ['bark_dark:1', 'ash:4', 'ash:5', 'ash:6', 'bark_pale:2', 'bark_pale:3', 'bark_pale:4']


# ==================================================================== Mirefen
def ferry():
    """A flat ferry boat, high up in a dead cypress: the flood that put it there is not something people like to talk about."""
    w, h = 184, 196; p = Pic(w, h); r = random.Random(3); b = rr(SILVER); foot = h - 5; cx = 92
    # the far boughs
    for a in (((96, 104), (120, 74), (150, 58), (163, 30)), ((90, 100), (62, 80), (34, 70), (18, 44)), ((94, 96), (96, 60), (88, 34), (92, 8))): curve(p, a, 13, 2.4, b[:5], 1)
    for a in (((150, 58), (162, 54), (176, 58)), ((158, 42), (150, 30), (146, 18)), ((34, 68), (20, 72), (8, 84)), ((24, 54), (32, 40), (30, 26)), ((91, 34), (104, 22), (112, 10)), ((92, 26), (80, 16), (74, 6))): curve(p, a, 4.4, 1.4, b[:5], 1)
    # the trunk, all fins below
    for y in range(84, foot + 1):
        t = (foot - y) / (foot - 84); wl = 12.5 + 5 * (1 - t) + 30 * max(0, 1 - t * 2.5) ** 2.2; c = cx + 4 * math.sin(t * 2.6); x0, x1 = c - wl, c + wl
        for x in range(int(x0), int(x1) + 1):
            f = (x + .5 - x0) / (x1 - x0); fl = math.sin(f * 24 + 1.2 + t * 1.5); s = 6 if f < .10 else 5 if f < .28 else 4 if f < .5 else 3 if f < .72 else 2 if f < .9 else 1
            if t < .55: s += -2 if fl < -.62 else -1 if fl < -.2 else 1 if fl > .86 and f < .6 else 0
            elif (x * 3 + (y + (x * 7) % 9) // 8 * 5) % 9 == 0: s -= 1
            p.px(x, y, b[max(0, min(6, s))], 1)
    for i, d in enumerate((-1, 1, -1, 1, -1)): curve(p, [(cx + d * (18 + i * 2), foot - 14), (cx + d * (34 + i * 4), foot - 5), (cx + d * (50 + i * 7), foot - (i % 2) * 2)], 8 - i, 1.8, b, 1)
    for a, wd in ((((94, 100), (108, 92), (126, 90), (140, 78)), 12), (((88, 104), (70, 98), (56, 98), (42, 88)), 12)): curve(p, a, wd, 5, b, 1)      # the fork that holds it
    # the boat: a scow, its bow up on the right
    H = rr(['wood_dark:0', 'wood_dark:1', 'wood:1', 'wood:2', 'wood:3', 'wood:4']); T = rr(['cloth_red:0', 'cloth_red:1', 'cloth_red:2']); sl = lambda x: -(x - 92) * .16; y_ = lambda x: 86 + sl(x)
    poly(p, [(30, y_(30) - 15), (156, y_(156) - 17), (150, y_(150) - 9), (36, y_(36) - 8)], lambda x, y: H[1 if (x + int(y * 1.4)) % 9 else 0], 2)           # the inside of it, in shade
    def hull(x, y):
        v = y - (y_(x) - 12) - 2.6 * math.sin((x - 28) / 130 * 3.14); k = int(v // 5); s = 4 if k == 0 else 3 if k == 1 else 2
        if v % 5 < 1: s = 1
        if (x * 3 + k * 37) % 41 < 1 and v % 5 >= 1: s = 1                          # where one plank ends and the next begins
        if (x * 7 + k * 13) % 83 < 3 and 2 < v % 5 < 4: s = 5
        return H[s] if v > 0 else None
    poly(p, [(26, y_(26) - 17), (30, y_(30) - 12), (40, y_(40) + 11), (56, y_(56) + 15), (128, y_(128) + 15), (146, y_(146) + 10), (160, y_(160) - 13), (161, y_(161) - 18)], hull, 3)
    for x in range(25, 163):                                                    # the rail, and the red strake under it
        y = y_(x) - 14 + 1.6 * math.sin((x - 28) / 130 * 3.14); [p.px(x, y + k, H[5 if k == 0 else 4 if k == 1 else 1], 3) for k in range(3)]; [p.px(x, y + 6 + k, T[2 if k == 0 else 1], 3) for k in range(3) if (x * 5) % 47 > 2]
    poly(p, [(104, y_(104) + 3), (112, y_(112) + 1), (115, y_(115) + 8), (108, y_(108) + 12), (102, y_(102) + 9)], lambda x, y: H[0], 3)               # the hole
    for x0, l in ((44, 21), (146, 25)): poly(p, [(x0, y_(x0) - 12), (x0 + 3, y_(x0) - 12), (x0 + 4, y_(x0) - 12 - l), (x0 + 1, y_(x0) - 12 - l)], lambda x, y: H[4 if x <= x0 + 1 else 2], 3)
    curve(p, [(47, y_(44) - 32), (96, y_(96) - 26), (149, y_(146) - 36)], 1.4, 1.4, rr(['wood_dark:0', 'straw:0', 'straw:1', 'straw:1']), 3)               # the ferry rope, still made fast
    for k in range(5): x = 60 + k * 17; y = y_(x) - 26 + (2.4 if k in (1, 2, 3) else 0); c = [T, rr(['cloth_yellow:0', 'cloth_yellow:1', 'cloth_yellow:2']), rr(['cloth_teal:0', 'cloth_teal:1', 'cloth_teal:2'])][k % 3]; poly(p, [(x, y), (x + 8, y), (x + 4, y + 9)], lambda a, q: c[2 if a < x + 4 else 1], 3)
    # near boughs that came up round it afterwards
    curve(p, [(82, 112), (66, 112), (56, 96), (60, 66)], 7, 2, b, 4); curve(p, [(104, 110), (122, 112), (134, 96), (131, 58)], 7.4, 2, b, 4); curve(p, [(59, 78), (50, 70), (46, 58)], 3, 1.3, b, 4); curve(p, [(132, 72), (142, 62), (141, 48)], 3, 1.3, b, 4)
    # a rope ladder, and the lantern somebody keeps lit
    lx = 74; ro = rr(['wood_dark:0', 'straw:0', 'straw:1'])
    for y in range(int(y_(lx)) + 10, foot - 22):
        o = 2.5 * math.sin(y * .05); [p.px(lx + d + o, y, ro[2 if d == 0 else 1], 4) for d in (0, 8)]
        if y % 8 == 0: [p.px(lx + k + o, y, H[4], 4) for k in range(9)]; [p.px(lx + k + o, y + 1, H[1], 4) for k in range(9)]
    gx, gy = 157, int(y_(157)) - 6; g = rr(['iron:0', 'iron:2', 'light_warm:0', 'light_warm:2', 'fire:5']); [p.px(gx + 3, gy + k, g[0], 6) for k in range(6)]
    for y in range(11):
        for x in range(8): p.px(gx + x, gy + 6 + y, g[1 if y in (0, 10) or x in (0, 7) else 4 if 2 < x < 5 and 2 < y < 8 else 3 if 1 < y < 9 else 2], 6)
    strands(p, 1, rr(['grass_swamp:2', 'grass_swamp:4', 'grass_swamp:6', 'grass_swamp:7']), 9, 30, 6, 22); strands(p, 3, rr(['grass_swamp:1', 'grass_swamp:3', 'reed:1', 'reed:2']), 4, 16, 4, 14)
    shelf(p, 104, 142, 3, 1); shelf(p, 80, 128, 2, -1); shelf(p, 112, 156, 2, 1); mo = rr(['grass_swamp:2', 'grass_swamp:3', 'reed:1', 'reed:2'])
    for x in range(30, 156):
        for k in range(r.randrange(0, 7)):
            if p.a[foot - k, x, 3] and p.z[foot - k, x] == 1: p.px(x, foot - k, mo[2 if x < 90 else 1], 1)
    p.outline({1: b[0], 2: H[0], 3: H[0], 4: b[0], 5: b[0], 6: g[0]}, {1: b[1], 3: H[0], 4: b[1], 5: b[1], 6: g[0]}); return arr(p), {'glow': (gx + 4, gy + 11)}


def mother(front):
    """The oldest mangrove in the fen. Its roots stand so high that the road goes in under them. In two pictures: what is behind you and what is before you."""
    w, h = 220, 196 if front else 128; p = Pic(w, h); b = rr(['bark_dark:0', 'bark_dark:1', 'soil:3', 'bark_dark:2', 'bark_dark:3', 'bark_pale:1', 'bark_pale:2']); foot = h - 5; cx = 110; r = random.Random(5 if front else 6); c = rr(['leaf_dark:0', 'grass_forest:1', 'leaf_dark:2', 'leaf_dark:3', 'grass_meadow:3', 'grass_meadow:4', 'reed:2'])
    if not front:                                                           # the far roots, in the shade of the crown
        for d, k, wd in ((-1, .84, 11), (1, .86, 11), (-1, .66, 10), (1, .64, 10)): x1 = cx + d * 94 * k; curve(p, [(cx + d * 4, 26), (cx + d * 62 * k, 20), (x1 + d * 2, 70), (x1, foot - r.randrange(0, 6))], wd, 5, b[:5], 1)
        return arr(outl(p, {1: b[0]}, {1: b[1]})), {}
    hub = 112; low = lambda x: hub - 4 - 17 * max(0, 1 - ((x - cx) / 25) ** 2) + 1.6 * math.sin(x * .9)      # the under side of the bole: an arch
    for d, k, wd, up, q0 in ((-1, 1.02, 15, 7, 22), (1, 1., 15, 5, 22), (-1, .80, 15, 0, 18), (1, .78, 15, 2, 18)):
        x1 = cx + d * 98 * k; P = curve(p, [(cx + d * 8, 92), (cx + d * 44 * k, 86), (x1 - d * 6, 96), (x1 + d * 4, 146), (x1, foot - up)], wd + 3, 7, b, 1)
        a = P[34]; curve(p, [tuple(a), (a[0] - d * 5, a[1] + 26), (a[0] - d * 2, foot - 3 - up)], 8, 4, b, 1); a = P[46]; curve(p, [tuple(a), (a[0] + d * 9, a[1] + 10), (a[0] + d * 13, foot - 2)], 5.4, 3, b, 1); a = P[24]; curve(p, [tuple(a), (a[0] + d * 2, a[1] + 20), (a[0] + d * 1, foot - 6)], 4.6, 2.6, b, 1)
    for y in range(50, hub + 14):                                            # the bole
        t = (hub + 8 - y) / (hub - 50); wl = 19 + 13 * max(0, 1 - t * 1.3) ** 1.5 + 9 * max(0, t - .72); x0, x1 = cx - wl, cx + wl
        for x in range(int(x0), int(x1) + 1):
            if y > low(x): continue
            f = (x - x0) / (x1 - x0); s = 6 if f < .09 else 5 if f < .30 else 4 if f < .54 else 3 if f < .78 else 1; g = math.sin(f * 21 + y * .035 + 1); s += -2 if g < -.84 else -1 if g < -.5 else 0; s -= 1 if y > low(x) - 3 else 0; p.px(x, y, b[max(0, min(6, s))], 1)
    for x in range(cx - 20, cx + 21, 3):                                     # rootlets that hang in the arch
        l = r.randrange(4, 15); [p.px(x + math.sin(k * .4 + x) * .7, low(x) + k, b[4 if k < l * .4 else 2], 1) for k in range(l)]
    for a in (((102, 74), (74, 64), (44, 62)), ((118, 74), (148, 64), (178, 64)), ((104, 64), (92, 44), (78, 32)), ((116, 64), (130, 42), (146, 30))): curve(p, a, 13, 5, b, 1)
    # the crown: shelf over shelf, dark gaps between them
    tiers = [(-78, 22, 25, 10), (80, 24, 25, 10), (-46, 16, 27, 11), (48, 17, 27, 11), (-84, 6, 22, 10), (86, 7, 22, 10), (-60, -2, 30, 12), (62, -1, 30, 12), (-18, 8, 26, 10), (22, 9, 26, 10), (-34, -14, 32, 12), (36, -15, 32, 12), (0, -6, 30, 11), (-6, -24, 34, 12), (20, -26, 22, 9)]
    for i, (dx, dy, rx, ry) in enumerate(tiers): crown(p, ball_ring(r, cx + dx, 40 + dy, rx, ry, 11, 7.2), c, 30 + i * 5, 1, leaf=(3, 2), rough=.26, bias=-.10 + .012 * i)
    strands(p, 2, rr(['bark_dark:2', 'mud:4', 'mud:5', 'reed:1']), 13, 46, 7, 30); glow = []
    g = rr(['cloth_orange:0', 'cloth_orange:2', 'light_warm:0', 'light_warm:2', 'fire:5'])          # and lamps that people have hung there: the light is always on
    for x, y, l in ((56, 66, 16), (84, 62, 27), (110, 96, 12), (138, 62, 24), (166, 66, 18), (30, 60, 12), (192, 62, 10)):
        [p.px(x, y + k, b[1], 6) for k in range(l)]; disc(p, x + .5, y + l + 4, 4.4, 5, lambda u, v: g[4 if abs(u) < .35 and abs(v) < .5 else 3 if u < .4 and abs(v) < .8 else 2 if u < .8 else 1], 6); [p.px(x - 2 + k, y + l - 1, g[0], 6) for k in range(5)]; glow.append((x, y + l + 4))
    return arr(outl(p, {1: b[0], 2: c[0], 5: b[0], 6: g[0]}, {1: b[1], 2: c[1], 5: b[1], 6: g[0]})), {'glow': (110, 100)}
def outl(p, a, b): p.outline(a, b); return p


def toad():
    """A toad of stone as big as a barn, up to its chin in the mud, with moss for a coat. Somebody once gave it eyes of gold glass."""
    w, h = 164, 116; p = Pic(w, h); c = rr(['stone:0', 'stone:1', 'moss_fungal:3', 'stone:2', 'moss_fungal:5', 'stone:3', 'stone:4', 'stone:5']); mo = rr(['grass_swamp:1', 'grass_swamp:2', 'reed:1', 'reed:2', 'reed:3']); foot = h - 8; f = field(w, h, 5, 6); g = field(w, h, 8, 13); r = random.Random(4); g2 = field(w, h, 21, 4); f2_ = lambda y, x: g2[min(h - 1, y), x] > .74
    def lump(cx, cy, rx, ry, seed, bias=0., flat=.0):
        def s(u, v):
            z = math.sqrt(max(0, 1 - u * u - v * v)); d = -.52 * u - .70 * v + .46 * z + bias; x, y = int(cx + u * rx), int(cy + v * ry); d += (f[min(h - 1, max(0, y)), min(w - 1, max(0, x))] - .5) * .22; k = 1 + int(d > -.36) + int(d > -.08) + int(d > .20) + int(d > .50) + int(d > .78) + int(d > .98); return c[max(1, min(7, k))]
        disc(p, cx, cy, rx, ry, s, 1)
        for a in np.arange(.1, 3.05, .02): X, Y = cx + math.cos(a) * rx, cy + math.sin(a) * ry; (0 <= int(Y) < h and 0 <= int(X) < w and p.a[int(Y), int(X), 3]) and p.px(X, Y, c[0], 1)
    lump(98, 66, 60, 42, 1, -.10)                                           # back
    lump(142, 88, 21, 23, 2, -.14); lump(28, 92, 17, 15, 3)                   # haunch and far foot
    lump(56, 60, 45, 31, 4, .04)                                              # head
    for x in range(14, 101):                                                 # the mouth: one long line, a little open
        t = (x - 14) / 86; y = 68 + 9 * math.sin(t * 3.14) - 3 * t; [p.px(x, y + k, c[0] if k < 3 else c[1], 1) for k in range(4)]; p.px(x, y - 1, c[6 if x < 60 else 5], 1); p.px(x, y + 4, c[6 if x < 50 else 3], 1)
    lump(74, 94, 18, 12, 5, .04); [curve(p, [(70 + k * 8, 96), (66 + k * 9, 102), (62 + k * 11, 106)], 6, 3.4, c[:7], 1) for k in range(3)]; [curve(p, [(20 + k * 7, 96), (16 + k * 8, 101), (12 + k * 9, 106)], 5, 3, c[:7], 1) for k in range(3)]
    ey = rr(['ink:0', 'gold:0', 'gold:2', 'gold:3', 'petal_yellow:3', 'fire:5']); glow = []
    for ex, e in ((34, 32), (77, 30)):                                       # eyes, on their mounds
        lump(ex, e + 2, 15, 13, 7, .06); disc(p, ex - 1, e + 2, 9.4, 7.4, lambda u, v: ey[0] if u * u + v * v > .82 else ey[4 if v < -.25 and u < .2 else 3 if v < .35 else 2], 7); [p.px(ex - 7 + k, e + 2 + q, ey[0], 7) for k in range(12) for q in ((0,) if k in (0, 11) else (0, 1))]; p.px(ex - 5, e - 1, ey[5], 7); p.px(ex - 4, e - 1, ey[5], 7); glow.append((ex, e))
        for k in range(-13, 14): Y = e - 7 + k * k * .05; [p.px(ex + k, Y + q, c[6 if k < 2 and q == 0 else 3 if q == 0 else 1], 1) for q in range(3)]      # a heavy lid
    for x, y, q in ((110, 40, 5), (124, 52, 6), (102, 54, 4), (134, 66, 4.4), (92, 44, 3.4), (118, 70, 4), (142, 78, 3.4), (56, 46, 3)): disc(p, x, y, q, q * .78, lambda u, v: c[7 if v < -.35 and u < .2 else 5 if u < .3 and v < .4 else 2], 1)
    a = p.a[..., 3] > 0; up = np.zeros((h, w), int); run = np.full(w, 0)
    for y in range(h): run = np.where(a[y], run + 1, 0); up[y] = run
    for y in range(h):                                                       # moss on whatever faces up
        for x in range(w):
            if a[y, x] and p.z[y, x] == 1 and ((up[y, x] < 3 + 9 * g[y, x] and g[y, x] > .34 and y < 86) or (g[y, x] > .78 and x > 90 and y < 92)): k = 3 if up[y, x] < 3 and x < 110 else 2 if f[y, x] > .42 else 1; p.px(x, y, mo[4 if up[y, x] < 2 and f[y, x] > .5 else k], 3)
    m = rr(['ash:1', 'ash:2', 'ash:3', 'ash:4', 'slate:3'])                    # the mud it sits in, pushed up round it
    for x in range(2, w - 2):
        e = 1 - abs((x - w / 2) / (w / 2 - 2)) ** 2.2; y0 = foot - 1 - e * (3 + 4 * f[40, x] + 1.5 * math.sin(x * .16)); y1 = foot + 1 + e * (3.4 + 3 * f[60, x] - 1.2)
        for y in range(int(y0), int(y1) + 1): p.px(x, y, m[4 if y == int(y0) and f[y, x] > .35 else 1 if f2_(y, x) else 2 if (f[y % h, (x * 2) % w] < .6) else 3], 4)
    strands(p, 3, rr(['grass_swamp:1', 'grass_swamp:3', 'reed:1', 'reed:2']), 6, 16, 3, 10); p.outline({1: c[0], 3: mo[0], 4: m[0], 5: mo[0], 7: ey[0]}, {1: c[1], 3: mo[1], 4: m[0], 5: mo[0], 7: ey[0]}); return arr(p), {'glow': (55, 32), 'eyes': glow}


def herons():
    """Two herons of pale stone, one each side of the way, their beaks almost touching over it. The people who made them had taller carts."""
    w, h = 188, 164; p = Pic(w, h); c = rr(['slate:0', 'stone_warm:0', 'stone_warm:1', 'stone_warm:2', 'stone_warm:3', 'stone_warm:4', 'stone_warm:5', 'marble:3']); mo = rr(['grass_swamp:1', 'grass_swamp:2', 'reed:1', 'reed:2', 'reed:3']); foot = h - 5; f = field(w, h, 11, 7)
    def bird(x0, d, tall, broke):
        X = lambda q: x0 + d * q; lit = 1 if d > 0 else 0
        for y in range(foot - 22, foot + 1):                                 # the plinth, in two steps
            ww = 21 if y > foot - 8 else 17; [p.px(X(0) + q, y, c[5 if q < -ww + 4 else 4 if q < 3 else 3 if q < ww - 5 else 2] if (y - foot) % 8 and (q + (y // 8) * 9) % 17 else c[1], 1) for q in range(-ww, ww + 1)]
        for ww, y in ((17, foot - 22), (21, foot - 8)): [p.px(X(0) + q, y + k, c[7 if k == 0 else 6], 1) for q in range(-ww, ww + 1) for k in range(2)]
        leg = foot - 23; body = foot - 23 - tall
        for q in (-5, 5): curve(p, [(X(q), leg), (X(q - 2), leg - tall * .5), (X(q * .4 - 2), body + 4)], 4.6, 5.4, c, 1); disc(p, X(q - 1.6), leg - tall * .48, 3.6, 3.4, lambda u, v: c[6 if u + v < -.2 else 3], 1)
        def feather(u, v): s = 6 if v < -.55 and u * d > -.2 else 5 if v < -.1 else 4 if v < .42 else 2; s -= 1 if (int((u * 26 * d + v * 8)) % 7) < 1 and v > -.4 else 0; return c[max(1, s)]
        disc(p, X(-4), body - 6, 21, 15, feather, 1); curve(p, [(X(-20), body - 6), (X(-29), body + 2), (X(-34), body + 14)], 9, 2.4, c[:7], 1)         # body and tail
        for k in range(4): curve(p, [(X(4 - k * 3), body - 11 + k * 4), (X(-12 - k * 2), body - 7 + k * 5), (X(-26 - k), body + 3 + k * 4)], 4.4, 2, [c[0], c[1], c[2], c[3], c[5 - k % 2]], 1)      # the wing
        N = curve(p, [(X(12), body - 10), (X(30), body - 24), (X(2), body - 44), (X(20), body - 60)], 11, 6, c, 1); hx, hy = X(24), body - 60                         # the neck, one long S
        disc(p, hx, hy, 9.4, 7, lambda u, v: c[7 if v < -.4 and u < .4 else 5 if v < .3 else 3], 1); L = 24 if not broke else 13
        for k in range(L): ww = 3.4 * (1 - k / 27); [p.px(hx + d * (7 + k), hy + 1 + k * .20 + q, c[6 if q < 0 else 4 if q < 1 else 2], 1) for q in range(-int(round(ww)), int(round(ww)) + 1)]
        for k in range(3): curve(p, [(hx - d * 5, hy - 5), (hx - d * 14, hy - 9 + k * 3), (hx - d * (24 - k * 3), hy - 4 + k * 5)], 2.6, 1, c[:7], 1)                  # its crest
        p.px(hx + d * 3, hy - 1, c[0], 1); p.px(hx + d * 4, hy - 1, c[0], 1); p.px(hx + d * 3, hy, c[0], 1)
    bird(36, 1, 54, False); bird(152, -1, 50, True)
    a = p.a[..., 3] > 0; run = np.zeros(w, int); g = field(w, h, 3, 9)
    for y in range(h):
        run = np.where(a[y], run + 1, 0)
        for x in range(w):
            if a[y, x] and run[x] < 1 + 7 * g[y, x] and g[y, x] > .50: p.px(x, y, mo[3 if run[x] < 2 else 2 if f[y, x] > .5 else 1], 3)
            elif a[y, x] and f[y, x] > .80 and p.z[y, x] == 1 and (x + y) % 3: p.px(x, y, c[3], 1)
    strands(p, 3, rr(['grass_swamp:1', 'grass_swamp:3', 'reed:1', 'reed:2']), 8, 20, 4, 15); p.outline({1: c[0], 3: mo[0], 5: mo[0]}, {1: c[1], 3: mo[1], 5: mo[0]}); return arr(p), {}


def turned(p, cx, cy, an, f, u0, u1, v0, v1, part=1):
    """Something straight that has been pushed over: f(u, v) gives its color at u across and v up, both measured along it."""
    ca, sa = math.cos(an), math.sin(an)
    for y in range(p.h):
        for x in range(p.w):
            dx, dy = x + .5 - cx, cy - (y + .5); u, v = dx * ca - dy * sa, dx * sa + dy * ca
            if u0 <= u < u1 and v0 <= v < v1:
                c = f(u, v)
                if c is not None: p.px(x, y, c, part if not callable(part) else part(u, v))
    return lambda u, v: (cx + u * ca + v * sa, cy + u * sa - v * ca)


def belltower():
    """The bell tower of a town that is not there any more: it leans out of the water, its bell still in it, and a light that nobody lit."""
    w, h = 150, 206; p = Pic(w, h); c = rr(['slate:0', 'stone:1', 'moss_fungal:3', 'stone:2', 'stone_warm:2', 'stone:3', 'stone:4', 'stone:5']); foot = h - 26; an = .185; cx, cy = 58, foot + 14; ink = rr(['ink:0', 'ink:1', 'shadow:0']); g = rr(['grass_swamp:0', 'magic_green:0', 'magic_green:1', 'magic_green:2', 'magic_green:3', 'magic_green:4']); sl = rr(['slate:0', 'slate:1', 'cloth_teal:0', 'slate:2', 'cloth_teal:1', 'slate:3']); f = field(260, 260, 6, 7); f2 = field(260, 260, 16, 13); cor = 9
    def stone_(u, v, half, bw, bh, k):
        left = u < cor; q = u + (0 if left else 3); r_ = int(v // bh); o = (r_ % 2) * bw * .5; bx = int((q + o + 200) // (bw if left else bw * .72)); jv = v % bh < 1.05; ju = (q + o + 200) % (bw if left else bw * .72) < 1.05; tone = ((r_ * 7349 + bx * 911 + k * 57) * 2654435761 >> 9) % 7; s = (5 if tone < 4 else 6 if tone < 5 else 4) if left else (3 if tone < 4 else 2 if tone < 6 else 1)
        if u < -half + 2.2: s = 7 if left else s
        if left and u > cor - 1.2: s = 6
        if jv or ju: s = max(1, s - 3 if left else s - 2)
        if left and v % bh > bh - 1.2 and not ju and tone > 2: s = min(7, s + 1)
        return c[s]
    def arch(u, v, m, hw, v0, v1): return v0 <= v and abs(u - m) < hw and (v < v1 or ((u - m) / hw) ** 2 + ((v - v1) / hw) ** 2 < 1)
    def body(u, v):
        half = 28 if v < 24 else 24
        if v >= 142: return None
        ledge = (24 <= v < 28) or (62 <= v < 65) or (96 <= v < 100) or (137 <= v < 142)
        if abs(u) > (28.6 if ledge and v < 30 else 27 if ledge else half) or (v < 1): return None
        if ledge: top = (v % 1000 in ()) ; t = {24: 28, 62: 65, 96: 100, 137: 142}[24 if v < 30 else 62 if v < 70 else 96 if v < 110 else 137]; return c[(7 if v > t - 1.4 else 6 if v > t - 2.8 else 4) - (0 if u < cor else 2)]
        if arch(u, v, -8, 11.5, 0, 34) and not arch(u, v, -8, 8.6, 0, 34): return c[7 if int(math.atan2(v - 30, u + 8) * 5.5 + 40) % 2 else 5]
        if arch(u, v, -8, 8.6, 0, 34): return ink[0 if v > 20 else 1]
        for m, lit in ((-15, 1), (-1, 0), (17.5, 0)):                      # narrow windows
            hw = 3 if m < cor else 2.1
            if arch(u, v, m, hw + 2, 70, 84): 
                if arch(u, v, m, hw, 72, 84): return g[5 if lit and v < 78 else 4 if lit and v < 83 else 3 if lit else 0] if lit else ink[0]
                return c[7 if m < cor and v < 72 else 6 if m < cor else 3]
        if v >= 100:
            if arch(u, v, -8, 12.6, 104, 120) and not arch(u, v, -8, 10.4, 104, 120): return c[7 if int(math.atan2(v - 117, u + 8) * 5 + 40) % 2 else 6]
            if arch(u, v, -8, 10.4, 104, 120): return ink[0] if v > 113 + 4 * f[int(v), int(u + 60)] else g[1] if v > 108 + 3 * f[int(v), int(u + 60)] else g[2]
            if arch(u, v, 16.6, 4.6, 104, 122): return ink[0] if v > 112 else g[1]
        return stone_(u, v, half, 11 if v >= 24 else 15, 6.4 if v >= 24 else 8, 3)
    at = turned(p, cx, cy, an, body, -30, 30, 0, 143)
    def roof(u, v):                                                          # slates, course over course; some have gone
        t = (v - 142) / 50; hw = 29 * max(0, 1 - t) ** 1.06
        if abs(u) > hw or t < 0: return None
        e = cor * (1 - t); left = u < e; k = int((v - 142) // 5.4); q = (u - e) / max(.2, 1 - t * .9) * (1 if left else 1.6); o = (k % 2) * 3.4; n = int((q + o + 200) // 6.8); tone = ((k * 7349 + n * 911) * 2654435761 >> 9) % 5; s = (4 if tone < 2 else 3 if tone < 4 else 5) if left else (2 if tone < 2 else 1)
        if ((u + 13) / 8.5) ** 2 + ((v - 155) / 7.5) ** 2 < 1 + .5 * (f[int(v), int(u + 60)] - .5): return rr(['wood_dark:2'])[0] if abs((u + 13) - (v - 155) * .4) % 6 < 1.4 else ink[0]
        if (v - 142) % 5.4 < 1.1: s = max(0, s - 2)
        elif (q + o + 200) % 6.8 < 1: s = max(0, s - 1)
        if tone == 4 and left and (v - 142) % 5.4 > 4: s = 5
        if abs(u - e) < 1.1: s = 5
        return sl[s]
    turned(p, cx, cy, an, roof, -30, 30, 141.6, 193, 2)
    # the bell hangs plumb, whatever the tower does
    bx, by = at(-7, 125); bz = rr(['rust:0', 'brass:0', 'brass:1', 'brass:2', 'brass:3', 'brass:4', 'leaf_teal:2']); X0 = lambda y: 2.4 + 5.6 * min(1, y / 14) ** 1.5 + (1.6 if y > 14 else 0)
    [p.px(bx + q, by - 2 + k, ink[1], 4) for q in range(-1, 2) for k in range(4)]
    for y in range(17):
        hw = X0(y)
        for x in range(-int(round(hw)), int(round(hw)) + 1): e = (x + hw) / (2 * hw); s = 5 if e < .22 else 4 if e < .42 else 3 if e < .66 else 2 if e < .86 else 1; s = max(1, s - 2) if y in (4, 13) else s; col = bz[s]; col = bz[6] if f[y + 20, x + 60] > .72 and e < .8 else col; p.px(bx + x, by + 2 + y, col, 4)
    disc(p, bx, by + 20, 2.4, 2.4, lambda u, v: bz[3 if u + v < 0 else 1], 4)
    x, y = at(0, 189); o = rr(['iron:0', 'iron:2', 'rust:2', 'rust:1']); curve(p, [(x, y + 2), (x + 3, y - 8), (x + 8, y - 13)], 1.6, 1.4, o, 5)      # a weathervane, a heron, bent over
    for q in range(-9, 8): p.px(x + 8 + q, y - 13 + q * .45, o[2], 5)
    disc(p, x + 9, y - 15, 4.4, 2.6, lambda u, v: o[2 if v < 0 else 3], 5); curve(p, [(x + 12, y - 15), (x + 16, y - 16), (x + 14, y - 20)], 1.7, 1.2, o, 5); p.px(x + 16, y - 20, o[2], 5); p.px(x + 17, y - 19, o[2], 5)
    mo = rr(['grass_swamp:1', 'grass_swamp:2', 'reed:1', 'reed:2', 'reed:3']); run = np.zeros(w, int); old = p.a.copy(); lit = {tuple(q) for q in g[1:]} | {tuple(ink[0]), tuple(ink[1])}
    for x, y0 in [(x, at(0, v)[1] + (x - at(0, v)[0]) * math.tan(an)) for v in (28, 65, 100, 142) for x in range(w)]:                                      # moss on every ledge, hanging over
        n = int(11 * max(0, f2[int(y0) % 260, x] - .36) * (.6 + .8 * f[7, x]) * 2.2)
        for k in range(-1, n):
            Y = int(y0 + k)
            if 0 <= Y < h and old[Y, x, 3] and p.z[Y, x] in (1, 2) and tuple(old[Y, x, :3]) not in lit: p.px(x, Y, mo[4 if k < 0 and f[9, x] > .4 else 3 if k < 1 else 2 if k < n * .6 else 1], 3)
    for y in range(h):
        for x in range(w):
            if p.z[y, x] in (1, 2) and p.a[y, x, 3] and tuple(p.a[y, x, :3]) not in lit and y > foot - 30 + 26 * f2[5, x] and f[y, x] > .40: p.px(x, y, mo[1 if f[y, x] < .62 else 2], 3)
    strands(p, 3, rr(['grass_swamp:1', 'grass_swamp:3', 'reed:1', 'reed:2']), 9, 18, 5, 18); p.outline({1: c[0], 2: sl[0], 3: mo[0], 4: bz[0], 5: o[0]}, {1: c[1], 2: sl[1], 3: mo[1], 4: bz[0], 5: o[0]}); im = waterline(arr(p), foot, seed=3); q = at(-8, 112); n = at(-15, 76); return im, {'glow': (int(q[0]), int(q[1])), 'win': (int(n[0]), int(n[1]))}


def kettle():
    """A giant's kettle, tipped over in the mud where it was put down, still warm. What is in it is still in it."""
    w, h = 170, 156; p = Pic(w, h); foot = h - 7; c = rr(['iron:0', 'coal:1', 'iron:1', 'coal:2', 'iron:2', 'iron:3', 'iron:4', 'steel:4']); g = rr(['grass_swamp:0', 'magic_green:0', 'magic_green:1', 'magic_green:2', 'magic_green:3', 'magic_green:4']); ru = rr(['rust:0', 'rust:1', 'rust:2']); f = field(w, h, 4, 8); f2 = field(w, h, 9, 5); an = .24; ca, sa = math.cos(an), math.sin(an); cx, cy = 80, 92; W_ = rr(['wood_dark:0', 'wood_dark:1', 'wood:1', 'wood:2', 'wood:3', 'wood:4'])
    to = lambda u, v: (cx + u * ca - v * sa, cy + u * sa + v * ca)
    # the bail, hanging down behind
    B = [to(-57 * math.cos(t), -30 - 44 * math.sin(t)) for t in np.linspace(.0, 3.14, 90)]
    for i, (x, y) in enumerate(B): [p.px(x + a, y + b, c[6 if a + b < -1 else 5 if a + b < 1 else 2], 1) for a in range(-2, 3) for b in range(-2, 3) if a * a + b * b < 7]
    for y in range(h):
        for x in range(w):
            dx, dy = x + .5 - cx, y + .5 - cy; u, v = dx * ca + dy * sa, -dx * sa + dy * ca
            if v < -44 or v > 48: continue
            if v < -20: hw = 48 - 3 * math.sin((v + 32) / 12 * 1.57) if v > -32 else 48
            else: hw = 60 * math.sqrt(max(0, 1 - ((v - 4) / 44) ** 2)); hw = max(hw, 46.5) if v < -18 else hw
            if abs(u) > hw or (v < -32 and (u / 48) ** 2 + ((v + 32) / 13) ** 2 > 1): continue
            q = u / 60; r2 = (v - 4) / 46; nz = math.sqrt(max(0, 1 - min(1, q * q + r2 * r2))); d = -.60 * (q * ca - r2 * sa) - .62 * (r2 * ca + q * sa) + .46 * nz + (f[y, x] - .5) * .16; s = 1 + int(d > -.42) + int(d > -.12) + int(d > .16) + int(d > .44) + int(d > .74); s = min(6, s)
            if -24 < v < -20: s = max(1, s - 2)                                  # under the collar
            if 8 < v < 11: s = max(1, s - 1)
            col = c[s]
            if f[y, x] > .70 and v > -16 and f2[y, x] > .42: col = ru[2 if d > .3 else 1 if d > -.1 else 0]
            p.px(x, y, col, 1)
    for k in range(9):                                                       # rivets round the collar
        u = -44 + k * 11; X, Y = to(u, -15 + 2.4 * math.sin((u + 44) / 88 * 3.14)); disc(p, X, Y, 2, 1.9, lambda a, b: c[7 if a + b < 0 else 2], 1)
    for a in np.linspace(0, 6.283, 700):                                     # the rim, and what is in it
        for q in np.linspace(.86, 1.08, 9): X, Y = to(49 * q * math.cos(a), -33 + 13.5 * q * math.sin(a)); s = 7 if q > .98 and (math.cos(a) < .2 or math.sin(a) > .3) and q < 1.05 else 6 if q > .92 else 3; p.px(X, Y, c[s - (2 if math.cos(a) > .75 else 0)], 2)
    for y in range(h):
        for x in range(w):
            dx, dy = x + .5 - cx, y + .5 - cy; u, v = dx * ca + dy * sa, -dx * sa + dy * ca; e = (u / 42) ** 2 + ((v + 32.5) / 10.6) ** 2
            if e < 1: lv = (v + 32.5) + .24 * u * 0; back = (v + 32.5) < -3.6 + .20 * (0 - u) * .0; p.px(x, y, c[1] if back and e > .40 else g[5 if f2[y, x] > .74 else 4 if f2[y, x] > .5 or e > .86 else 3 if f2[y, x] > .24 else 2], 7)
    for u, v, q in ((-18, -30, 4.2), (6, -28, 5.4), (24, -31, 3.4), (-4, -34, 2.6)): X, Y = to(u, v); disc(p, X, Y, q, q * .8, lambda a, b: g[5 if a + b < -.5 else 2 if a * a + b * b > .7 else 4], 7)      # bubbles
    X, Y = to(47, -26)                                                      # what has run over the low side
    for k in range(int(foot - Y) - 2):
        ww = 4 - (k > 12) - (k > 40); [p.px(X + 1 + 8 * math.sin(min(1, k / 26) * 1.5) + a, Y + k, g[5 if a == -1 else 4 if abs(a) < 2 else 2], 7) for a in range(-ww, ww + 1) if abs(a) <= ww]
    disc(p, X + 14, foot - 3, 21, 5, lambda u, v: g[5 if u < -.1 and v < -.1 and u > -.6 else 4 if u * u + v * v < .5 else 2], 7)
    for d, u in ((-1, -55), (1, 55)):                                        # its two ears
        X, Y = to(u, -22); disc(p, X, Y, 7, 8, lambda a, b: c[6 if a + b < -.4 else 4 if a + b < .5 else 2] if a * a + b * b > .30 else None, 1)
    for u, t in ((-34, 42), (30, 44)): X, Y = to(u, t); curve(p, [(X, Y - 8), (X - 3, Y + 1), (X - 6 if u < 0 else X, Y + 9)], 11, 6, c[:7], 1)
    # the spoon: as long as a boat
    P = curve(p, [to(-10, -30), to(-26, -58), to(-46, -92)], 7, 8, W_, 3); X, Y = P[-1]; disc(p, X - 2, Y - 3, 8, 7, lambda a, b: W_[5 if a + b < -.4 else 3 if a + b < .5 else 2] if a * a + b * b > .12 else None, 3)
    for k, y in enumerate(range(foot - 4, foot - 62, -8)): x = 21 + (foot - 4 - y) * .24; [p.px(x + q, y, W_[5], 4) for q in range(13)]; [p.px(x + q, y + 1, W_[2], 4) for q in range(13)]
    for q in (0, 12): curve(p, [(20 + q, foot + 1), (36 + q, foot - 66)], 2.4, 2.4, W_, 4)      # a ladder somebody has left
    m = rr(['ash:1', 'ash:2', 'ash:3', 'ash:4', 'slate:3'])
    for x in range(14, w - 16):
        y0 = foot - 6 + 5 * math.sin(x * .07 + 1) + 3 * f[30, x]
        for y in range(int(y0), h - 3 - int(9 * abs(x - w / 2 + 4) / w)):
            if p.z[y, x] != 7 and p.z[y, x] != 4: p.px(x, y, m[4 if y == int(y0) else 2 if (x + y * 3) % 7 else 3], 5)
    p.outline({1: c[0], 2: c[0], 3: W_[0], 4: W_[0], 5: m[0], 7: g[1]}, {1: c[1], 3: W_[0], 5: m[1], 7: g[1]}); return arr(p), {'glow': (int(to(0, -32)[0]), int(to(0, -32)[1])), 'pool': (int(to(47, -26)[0] + 14), foot - 3)}


def mill(k=0, n=8):
    """A mill that was built to pump the fen dry. It has been at it for ninety years. The fen has not noticed."""
    v = Vox(6, 4, 122); X, Y, Z = v._grid(); cx, cy = 50, 34; an = np.arctan2(Y - cy, X - cx); d = np.hypot(X - cx, Y - cy); oc = np.cos((an + math.pi / 8) % (math.pi / 4) - math.pi / 8)          # eight-sided
    bricks(v, cx - 30, cy - 28, 0, cx + 30, cy + 28, 26, ['stone:2', 'stone:3', 'stone_warm:2', 'stone:3'], 'stone:1', 12, 7, 5, where=lambda x, y, z: np.hypot(x + .5 - cx, y + .5 - cy) * np.cos((np.arctan2(y + .5 - cy, x + .5 - cx) + math.pi / 8) % (math.pi / 4) - math.pi / 8) < 27)
    R_ = 26 - (Z - 26) * .125; body = (d * oc < R_) & (Z >= 26) & (Z < 92); bd = ((an * R_ / 4.2).astype(int) % 3); nrm = (np.cos(np.round(an / (math.pi / 4)) * math.pi / 4), np.sin(np.round(an / (math.pi / 4)) * math.pi / 4), np.full_like(X, .12))
    for q, col in enumerate(('wood_dark:2', 'wood_dark:3', 'cloth_brown:1')): v._set(body & (bd == q), col, False, nrm)
    for z in (46, 68): v._set((d * oc < R_ + .8) & (Z >= z) & (Z < z + 2), 'wood_dark:4', False, nrm)
    st = (d * oc < 35) & (d * oc > 20) & (Z >= 27) & (Z < 30); vset(v, st, 'wood:2')                                     # the stage round it
    for a in np.arange(0, 6.283, math.pi / 8): x, y = cx + 34 * math.cos(a), cy + 34 * math.sin(a) * .92; (y > cy - 6) and v.box(x - .5, y - .5, 30, x + 1.5, y + 1.5, 39, 'wood:3')
    v._set((d * oc < 35) & (d * oc > 33.4) & (Z >= 37) & (Z < 39) & (Y > cy - 6), 'wood:4')
    for a in (.5, 1.2, 1.9, 2.6): v.rod((cx + 25 * math.cos(a), cy + 24 * math.sin(a), 12), (cx + 32 * math.cos(a), cy + 31 * math.sin(a), 27), 1, 'wood_dark:2')
    v.box(cx - 7, cy + 22, 0, cx + 7, cy + 28, 21, 'stone:4'); v.box(cx - 5, cy + 25, 0, cx + 5, cy + 29, 18, 'cloth_teal:1', seam=('x', 3)); v.box(cx + 2, cy + 28, 8, cx + 4, cy + 30, 10, 'brass:4')
    for a, z in ((-9, 54), (8, 74)): v.box(cx + a - 4, cy + 12, z - 1, cx + a + 4, cy + 25, z + 10, 'wood_dark:1'); v.box(cx + a - 2.5, cy + 12, z + 1, cx + a + 2.5, cy + 26, z + 8, 'light_warm:1' if a < 0 else 'ink:1', glow=a < 0, flat=True)
    m = ((X - cx) / 20) ** 2 + ((Y - cy) / 22) ** 2 + ((Z - 91) / 22) ** 2 < 1; m &= Z >= 91; cols = ('straw:1', 'straw:2', 'reed:1')                          # the cap, thatched
    for q, col in enumerate(cols): v._set(m & (((Z * 1.0 + np.abs(X - cx) * .5) // 4 % 3).astype(int) == q), col, False, (X - cx, Y - cy, (Z - 88)))
    v.xcyl(cx - 21, cx + 21, cy, 91, 1.2, 'wood_dark:1'); v.ycyl(cy + 10, cy + 27, cx, 98, 3.2, 'wood_dark:3'); mossy(v, ['reed:2', 'grass_swamp:4', 'grass_swamp:3'], 9, .30, 40)
    im = v.render(shadow=False); w, h = 150, 190; p = Pic(w, h); ox, oy = 23, h - im.height - 6; p.a[oy:oy + im.height, ox:ox + im.width] = np.array(im); p.z[p.a[..., 3] > 0] = 1; hx, hy = ox + 4 + cx, oy + im.height - 5 - 98 - (64 - (cy + 27)); W_ = rr(['wood_dark:0', 'wood_dark:1', 'wood:2', 'wood:3', 'wood:4', 'wood_light:3']); Cn = rr(['cloth_white:0', 'cloth_white:1', 'cloth_white:2', 'cloth_white:3', 'cloth_white:4'])
    th = rr(['wood_dark:0', 'straw:0', 'straw:1', 'straw:2', 'straw:3', 'wheat:4']); R2 = np.random.RandomState(5).randint(0, 7, (40, w)); own = {tuple(q) for r_ in ('straw', 'reed', 'wheat') for q in rr(['%s:%d' % (r_, i) for i in range(5)])}
    for y in range(oy, oy + 52):                                             # the cap is thatch: long straws, course under course
        xs = [x for x in range(w) if p.a[y, x, 3] and tuple(p.a[y, x, :3]) in own]
        for x in xs:
            e = (x - xs[0]) / max(1, xs[-1] - xs[0]); k = int(y + abs(x - hx) * .35 + 3) // 9; d = (y + abs(x - hx) * .35 + 3) % 9; t = R2[k % 40, x]; q = 5 if e < .24 else 4 if e < .5 else 3 if e < .78 else 2; q += 1 if t == 0 else -1 if t in (5, 6) else 0; q -= 2 if d > 7.4 - (t % 2) else 1 if d > 6 else 0; p.px(x, y, th[max(1, min(5, q))], 1)
    # the wheel that lifts the water, at its side
    wx, wy = ox + 8, h - 30; N = 8; rot = k / n * 6.283 / N
    for y in range(-25, 26):
        for x in range(-25, 26):
            q = math.hypot(x, y)
            if 21 < q < 24.6 or 9 < q < 11: p.px(wx + x, wy + y, W_[4 if y < -4 and x < 8 else 3 if x < 6 else 1], 2)
    for i in range(N):
        a = i / N * 6.283 + rot
        for q in range(4, 28): x, y = wx + math.cos(a) * q, wy + math.sin(a) * q; [p.px(x - math.sin(a) * z, y + math.cos(a) * z, W_[3 if z < 0 else 1], 2) for z in ((-1, 0, 1) if q > 19 else (0,))]
    disc(p, wx, wy, 4, 4, lambda u, t: W_[4 if u + t < 0 else 1], 2)
    # the sails: a spar, a lattice, canvas on half of it, patched
    for i in range(4):
        a = i * math.pi / 2 + k / n * math.pi / 2 + .22; ux, uy = math.cos(a), math.sin(a); vx, vy = -uy, ux
        for q in np.arange(0, 66, .5):
            for z in np.arange(-3, 14, .5):
                x, y = hx + ux * q + vx * z, hy + uy * q + vy * z; s = None
                if abs(z) <= 1.2: s = W_[4 if (vx * z + vy * z) < .3 else 2]
                elif q > 14:
                    if z > 11.6 and z <= 13: s = W_[3]
                    elif 1 < z < 13 and (q - 14) % 8.4 < 1.2: s = W_[3]
                    elif 1 < z < 12 and not (i == 2 and q > 44) and not (i == 0 and 24 < q < 31) and not (i == 3 and q > 57): lit = .5 - (uy * .5 - vx * .3) + .10 * math.sin(q * .37 + i); s = Cn[max(1, min(4, int(1.4 + lit * 2.4)))] if not (30 < q < 40 and 3 < z < 9 and i == 1) else rr(['cloth_red:2'])[0]
                if s: p.px(x, y, s, 3 + i)
    disc(p, hx, hy, 5, 5, lambda u, t: W_[5 if u + t < -.5 else 3 if u + t < .5 else 1], 7); b = W_[0]; p.outline({1: b, 2: b, 3: b, 4: b, 5: b, 6: b, 7: b}, {}); a = waterline(arr(p), h - 9, seed=4); return a, {'glow': (ox + 4 + cx - 9, oy + im.height - 5 - 58 - 8)}


# ==================================================================== Emberfall
def flow(w, h, seed, P):
    """A field that comes round again after P rows, so that what is painted from it can run downhill for ever."""
    r = np.random.RandomState(seed); cx, cy = 5, 6; n = P // cy; a = r.rand(n, w // cx + 3); ys = (np.arange(h) % P) / cy; xs = np.arange(w) / cx; i, j = ys.astype(int), xs.astype(int); f, g = ys - i, xs - j; f = f * f * (3 - 2 * f); g = g * g * (3 - 2 * g); q = lambda y, x: a[np.ix_(y % n, x)]
    return (q(i, j) * (1 - g) + q(i, j + 1) * g) * (1 - f)[:, None] + (q(i + 1, j) * (1 - g) + q(i + 1, j + 1) * g) * f[:, None]


def crater(k=0, n=6):
    """A small volcano with a broken lip. It has been running down its front for as long as there have been maps."""
    w, h = 224, 160; p = Pic(w, h); c = rr(['basalt:0', 'basalt:1', 'basalt:2', 'slate:1', 'basalt:3', 'slate:2', 'basalt:4', 'slate:3', 'slate:4']); fi = rr(['lava:0', 'lava:1', 'fire:1', 'lava:2', 'fire:2', 'fire:3', 'fire:4', 'fire:5']); foot = h - 6; cx = 112; top = 44; f = field(w, h, 3, 7); f2 = field(w, h, 13, 12); r = random.Random(2); as_ = rr(['ash:4', 'ash:5', 'ash:6', 'ash:7'])
    rx = lambda y: 50 + (104 - 50) * ((y - top) / (foot - top)) ** 1.35 if y > top else 50; lip = [top - 3 + 5 * math.sin(a * .11 + 1) + 7 * (f[8, a % w] - .5) for a in range(w)]
    # inside of the crater first: its far wall, lit from below
    for y in range(top - 20, top + 14):
        for x in range(cx - 52, cx + 53):
            e = ((x - cx) / 50) ** 2 + ((y - top) / 15) ** 2
            if e > 1: continue
            hot = (y - top + 15) / 30 + (f[y, x] - .5) * .5; p.px(x, y, fi[1] if hot < .16 else fi[2] if hot < .34 else fi[3] if hot < .5 else fi[5] if hot < .78 else fi[6], 7)
    # the cone
    for y in range(top - 22, foot + 1):
        for x in range(4, w - 4):
            u = (x - cx) / rx(max(y, top)); jag = 5.5 * (f[20, x] - .5) + 2.2 * math.sin(x * .55) * (f2[30, x] > .45); Y0 = top + 15 * math.sqrt(max(0, 1 - ((x - cx) / 50) ** 2)) + jag if abs(x - cx) < 50 else top - 3 * (f[21, x])
            if y < top - 3 * f[21, x] and abs(x - cx) >= 50: continue
            back = y < Y0 and abs(x - cx) < 50
            if back:
                e = ((x - cx) / 50) ** 2 + ((y - top) / 15) ** 2; rim = ((x - cx) / 57) ** 2 + ((y - top + 2) / (20 + 13 * (f[4, x] - .4) + 2 * math.sin(x * .7))) ** 2
                if y < top and e > 1 and rim <= 1: p.px(x, y, c[6 if x < cx else 4], 1)
                continue
            yy = foot - 9 * u * u if abs(u) <= 1 else 0
            if abs(u) > 1 or y > yy: continue
            t = (y - top) / (foot - top); g = math.sin(u * 19 + 2.2 * f2[y, x] * 3 + t * 1.2) * .5 + math.sin(u * 37 + 4 * f[y, x]) * .25; d = -.62 * u + .30 - .10 * t + g * .52 + (f[y, x] - .5) * .24; s = 1 + int(d > -.62) + int(d > -.34) + int(d > -.08) + int(d > .16) + int(d > .40) + int(d > .66) + int(d > .92)
            if y - Y0 < 2.5 and abs(x - cx) < 54: s = 8 if x < cx + 14 else 6
            elif y - Y0 < 6 and abs(x - cx) < 52: s = max(1, s - 2)
            col = c[min(8, s)]
            if g > .22 and t < .62 and f2[y, x] > .42 and u < .55: col = as_[3 if d > .55 else 2 if d > .3 else 1]
            p.px(x, y, col, 1)
    # what runs down: P rows and round again
    P = 24; F = flow(w, h + P, 7, P); sh = int(k * P / n); path = lambda y: cx - 10 + 7 * math.sin((y - top) * .055) - (y - top) * .04
    for br in (0, 1):
        for y in range(top + 8, foot + 4):
            t = (y - top) / (foot - top)
            if br == 0: X = path(y); hw = 6.5 + 12 * t ** 2.0 + 1.4 * math.sin(y * .23)
            else:
                if t < .36: continue
                X = path(y) + 34 * ((t - .36) / .64) ** .8 + 4; hw = 3.4 + 3.6 * (t - .36) + .8 * math.sin(y * .31)
            for x in range(int(X - hw - 5), int(X + hw + 6)):
                e = (x + .5 - X) / hw; v = F[(y - sh) % P, (x * 1) % w]
                if abs(e) > 1:
                    if p.z[min(h - 1, y), min(w - 1, max(0, x))] == 1 and abs(x + .5 - X) - hw < 2.2 + 2 * f[min(h - 1, y), x]: p.px(x, y, fi[1 if abs(x + .5 - X) - hw < 1.6 else 0], 1)
                    continue
                s = 7 if abs(e) > .80 else 3 if v > .66 else 4 if v > .52 else 5 if v > .34 else 6
                if v > .78 and abs(e) < .62: s = 1
                p.px(x, y, fi[s], 7)
    boulder(p, 30, foot + 1, 13, 9, c[:7], 3, cap=('ash', 4, 6)); boulder(p, 188, foot + 1, 15, 11, c[:7], 5, cap=('ash', 4, 6)); boulder(p, 206, foot + 2, 7, 5, c[:7], 8)
    p.outline({1: c[0], 3: c[0], 7: fi[0]}, {1: c[1], 3: c[1], 7: fi[0]}); return arr(p), {'glow': (int(path(110)), 108), 'top': (cx, top - 2)}


def anvil():
    """An anvil as big as a barn, split through the middle by one blow too many. The split has never cooled."""
    w, h = 204, 132; p = Pic(w, h); c = rr(['coal:0', 'coal:1', 'basalt:1', 'iron:0', 'iron:1', 'basalt:4', 'iron:2', 'iron:3', 'steel:3', 'steel:4']); fi = rr(['lava:0', 'lava:1', 'fire:1', 'fire:2', 'fire:3', 'fire:4', 'fire:5']); foot = h - 8; cx = 108; f = field(260, 260, 4, 8); f2 = field(260, 260, 14, 5); r = random.Random(4); ash = rr(['ash:4', 'ash:5', 'ash:6', 'ash:7']); ru = rr(['rust:0', 'rust:1'])
    split = lambda v: 6 + 5.5 * math.sin(v * .17 + .6) + 4 * math.sin(v * .41) - v * .03                                  # where it runs, by height
    def shape(u, v):
        n = f[int(v) + 60, int(u) + 120]
        if v < 0 or v > 100: return None
        if v < 15:                                                          # the foot
            if abs(u) > 57 - v * .25 or (abs(u) < 17 and v < 6 * math.sqrt(1 - (u / 17) ** 2)): return None
            return 7 if v > 13.6 else 5 if u < -52 else 4 if v > 5 else 3
        if v < 22: return (7 if u < 10 else 6) - (1 if v > 20 else 0) if abs(u) < 53 - (v - 15) * 1.6 else None
        if v < 55:                                                          # the waist
            hw = 24 + 24 * min(1, abs(v - 37) / 17) ** 2.4
            if abs(u) > hw: return None
            e = u / hw; return 6 if e < -.78 else 5 if e < -.45 else 4 if e < .2 else 3 if e < .62 else 2
        if u < -52:                                                         # the horn
            t = (-52 - u) / 46; lo, hi = 57 + 27 * t ** .75, 93 - 3 * t
            if t > 1 or not lo < v < hi: return None
            e = (v - lo) / max(1, hi - lo); return 8 if e > .80 else 7 if e > .60 else 5 if e > .38 else 4 if e > .18 else 2
        if u > 50 and (v < 65 or u > 76 or (v > 80 and u > 74 - (v - 80) * .3)): return None         # the heel
        if v < 79 + (0 if u <= 50 else 1):
            if u > 50: return 4 if v > 67 else 3
            if abs(u + 1) > 51: return None
            return 6 if u < -49 else 5 if v > 60 and u < 0 else 4 if v > 58 else 3
        if v < 81: return 9 if u < 20 else 8
        if v > 93 or u < -52 + (v - 81) * .5 or u > (48 if u < 50 else 76) - (v - 81) * .5 * (1 if u < 50 else 1): return None if not (u >= 48 and v < 92) else 7
        if 58 < u < 67 and 84 < v < 89: return 0                              # the square hole
        return 8 if (u + v * 2) % 60 < 22 else 7
    for side, an, ox, oy in ((-1, -.020, -4, 0), (1, .075, 7, 3)):
        ca, sa = math.cos(an), math.sin(an); X0, Y0 = cx + (30 if side > 0 else -30), foot
        for y in range(h):
            for x in range(w):
                dx, dy = x + .5 - X0 - ox, Y0 + oy - (y + .5); u, v = dx * ca - dy * sa + (30 if side > 0 else -30), dx * sa + dy * ca
                if (u - split(v)) * side < 0: continue
                s = shape(u, v)
                if s is None: continue
                d = abs(u - split(v)); col = c[s]; n = f[int(v) + 60, int(u) + 120]
                if d < 2.2: col = fi[5]
                elif d < 4.2: col = fi[3]
                elif d < 6.2 + 3 * n: col = fi[1] if v < 92 else fi[2]
                elif s < 7 and n > .74 and v < 60: col = ru[1 if s > 3 else 0]
                elif v > 81 and n > .60 and u < 44: col = ash[3 if n > .72 else 2]
                elif 15 <= v < 22 and n > .42: col = ash[2 if n > .6 else 1]
                elif s < 7 and s > 1 and f2[int(v) + 60, int(u) + 120] > .84: col = c[s - 1]
                p.px(x, y, col, 1)
    gap = p.a[..., 3] > 0
    for y in range(foot - 94, foot + 1):                                       # the heart of the split
        xs = np.nonzero(gap[y])[0]
        if len(xs) < 2: continue
        k = np.nonzero(np.diff(xs) > 1)[0]
        for i in k:
            a, b = xs[i], xs[i + 1]
            if b - a > 30 or not 80 < a < 140: continue
            for x in range(a + 1, b): e = abs(x - (a + b) / 2) / max(1, (b - a) / 2); p.px(x, y, fi[6 if e < .55 and y > foot - 74 else 5 if e < .8 else 4], 7)
    for (x0, y0, a, l) in ((104, 52, 2.7, 22), (124, 47, .4, 20), (108, 76, 2.9, 14), (121, 86, .3, 15), (103, 30, 2.2, 14), (128, 66, .8, 11)):      # smaller cracks run out from it
        x, y = x0, y0
        for q in range(l):
            x += math.cos(a); y += math.sin(a) * .8; a += r.uniform(-.55, .55)
            if 0 <= int(y) < h and 0 <= int(x) < w and p.a[int(y), int(x), 3] and p.z[int(y), int(x)] == 1: p.px(x, y, fi[4 if q < l * .35 else 3 if q < l * .7 else 1], 7)
    for x, y, q in ((40, foot + 1, 6), (172, foot + 2, 8), (184, foot + 2, 4.6), (98, foot + 3, 4)): boulder(p, x, y, q, q * .7, c[:7], int(q * 7), seams=False)
    p.outline({1: c[0], 7: c[0]}, {1: c[1], 7: c[0]}); return arr(p), {'glow': (114, 72)}


def chain(p, a, b, sag, part=5, size=5., seed=0, col=('iron:0', 'iron:1', 'iron:2', 'iron:3', 'iron:4', 'steel:4')):
    """An iron chain between two points: a link seen flat, a link seen from the side, and so on."""
    c = rr(col); a, b = np.array(a, float), np.array(b, float); at = lambda t: a + (b - a) * t + np.array([0, sag * 4 * t * (1 - t)]); L_ = sum(np.linalg.norm(at((i + 1) / 60) - at(i / 60)) for i in range(60)); n = max(2, int(round(L_ / (size * 1.75))))
    for i in list(range(1, n, 2)) + list(range(0, n + 1, 2)):
        t = i / n; q = at(t); d = at(min(1, t + .01)) - at(max(0, t - .01)); an = math.atan2(d[1], d[0]); ca, sa = math.cos(an), math.sin(an)
        for y in range(int(-size * 1.6), int(size * 1.6) + 1):
            for x in range(int(-size * 1.6), int(size * 1.6) + 1):
                u, v = x * ca + y * sa, -x * sa + y * ca; e = (u / (size * 1.42)) ** 2 + (v / (size * .86)) ** 2
                if i % 2 == 0:
                    if .30 < e <= 1: p.px(q[0] + x, q[1] + y, c[5 if y < -1 and e > .6 and x < 2 else 4 if y < 1 else 2], part)
                elif abs(v) <= 1.3 and abs(u) <= size * 1.3: p.px(q[0] + x, q[1] + y, c[4 if v < 0 else 1], part)


def tower(which):
    """One of the two gate towers of the Chain Bridge: "a" still has its fire, "b" has lost its top. Their chains hold them up."""
    H, seed = {'a': (122, 3), 'b': (116, 9)}[which]; broken = which == 'b'; v = Vox(4, 4, H + 26); X, Y, Z = v._grid(); st = ['basalt:3', 'basalt:4', 'slate:2', 'basalt:3', 'slate:3']; bricks(v, 8, 10, 0, 56, 56, 18, ['basalt:2', 'basalt:3', 'slate:1'], 'basalt:0', 14, 9, seed); bricks(v, 12, 14, 18, 52, 52, H, st, 'basalt:1', 11, 7, seed + 1)
    for z in (18, H - 20): v.box(10, 12, z, 54, 54, z + 4, 'slate:3')
    for z in (40, 66): v.box(11, 13, z, 53, 53, z + 4, 'iron:2'); [v.box(q, 52, z + 1, q + 2, 54, z + 3, 'iron:4') for q in range(14, 52, 8)]              # iron bands
    for q in (12, 27, 42): v.box(q, 14, H, q + 10, 52, H + 9, 'basalt:4') if not (broken and q > 20) else None
    v.box(12, 42, H, 52, 52, H + 3, 'slate:2'); v.box(27, 50, 22, 37, 54, 38, 'ink:0', flat=True); v.box(25, 50, 38, 39, 54, 41, 'slate:4'); v.box(29.5, 50, H - 38, 34.5, 53, H - 26, 'fire:3', glow=True)
    if broken: hs = np.array([0, 0, 9, 24, 40, 33])[np.clip(((X - 8) // 9).astype(int), 0, 5)]; v.m[(Z > H + 9 - hs) & (X > 22)] = -1
    im = v.render(shadow=False); w, h = 132, 206; p = Pic(w, h); foot = h - 6; x0 = (w - im.width) // 2; yy = foot + 5 - im.height; p.a[yy:yy + im.height, x0:x0 + im.width] = np.array(im); p.z[p.a[..., 3] > 0] = 1; ax = w / 2; f = rr(['fire:1', 'fire:2', 'fire:3', 'fire:4', 'fire:5'])
    if not broken: chain(p, (ax - 20, foot - 106), (ax - 40, foot - 4), 6, size=5.); chain(p, (ax + 22, foot - 80), (ax + 24, foot - 26), 0, size=5.)
    else: chain(p, (ax + 20, foot - 86), (ax + 40, foot - 4), 5, size=5.); [boulder(p, ax + x, foot + 1, q, q * .74, rr(['basalt:0', 'basalt:1', 'slate:1', 'basalt:3', 'slate:2', 'basalt:4', 'slate:4']), int(q * 9), seams=False) for x, q in ((-34, 7), (-46, 4), (30, 5))]
    ha = rr(['ash:4', 'ash:5', 'ash:6', 'ash:7']); g = field(w, h, 6, 8); run = np.zeros(w, int)
    for y in range(h):
        for x in range(w):
            run[x] = run[x] + 1 if p.a[y, x, 3] else 0
            if 1 < run[x] < 2 + 9 * (g[y, x] - .5) and p.z[y, x] == 1 and tuple(p.a[y, x, :3]) not in {tuple(q) for q in f}: p.px(x, y, ha[2 if run[x] < 3 else 1], 1)
    fy = yy + 30
    if not broken:
        for i in range(6):                                                   # the fire on the tower that still stands
            x = ax - 8.5 + i * 3.4; L = [12, 20, 27, 22, 25, 13][i]
            for q in range(L): ww = 3.4 * (1 - q / L) ** .7; [p.px(x + a + 1.8 * math.sin(q * .34 + i * 1.3), fy + 4 - q, f[4 if abs(a) < ww * .4 and q < L * .5 else 3 if q < L * .6 else 2], 7) for a in range(-int(round(ww)), int(round(ww)) + 1)]
        ic = rr(['iron:0', 'iron:1', 'iron:3', 'iron:4'])
        for y in range(12):
            ww = 12 - y // 3
            for q in range(-ww, ww + 1): p.px(ax + q, fy + y, ic[3 if y == 0 and q < 4 else 2] if y in (0, 1, 11) or q % 4 == 0 else f[3 if y < 5 else 2 if y < 9 else 1], 6)
    k = rr(['iron:0'])[0]; p.outline({1: rr(['basalt:0'])[0], 5: k, 6: k, 7: f[0]}, {}); return arr(p), {'glow': (int(ax), fy - 4 if not broken else foot - 82), 'win': (int(ax), foot - 98)}


def tower_chain(dx=112, dy=48):
    """The chain between them, over the fire: from the near side of one to the near side of the other, whose foot is lower."""
    w, h = 226, 168; p = Pic(w, h); foot = h - 2; cx = w / 2; chain(p, (cx - dx + 20, foot - dy - 112), (cx + dx - 4, foot + dy - 92), 24, size=5.6)
    p.outline({5: rr(['iron:0'])[0]}, {}); return arr(p), {}


def wave():
    """A wave of lava that set in the moment it broke. The thin edge of it still lets the light through."""
    w, h = 206, 128; p = Pic(w, h); foot = h - 6; c = rr(['obsidian:0', 'coal:0', 'obsidian:1', 'basalt:1', 'obsidian:2', 'slate:2', 'obsidian:3', 'slate:4', 'obsidian:4', 'marble:4']); fi = rr(['lava:0', 'lava:1', 'fire:1', 'fire:2', 'fire:3', 'fire:4']); f = field(w, h, 5, 9)
    bez = lambda P, n=60: [tuple(sum(math.comb(len(P) - 1, i) * (1 - t) ** (len(P) - 1 - i) * t ** i * np.array(q, float) for i, q in enumerate(P))) for t in np.linspace(0, 1, n)]
    back = bez([(6, foot), (40, foot - 6), (64, 66), (92, 8), (136, 8)]); lipo = bez([(136, 8), (170, 9), (194, 30), (188, 64)]); lipi = bez([(188, 64), (178, 42), (160, 34), (146, 44), (128, 58), (130, 94), (164, foot)])
    from PIL import ImageDraw
    im = Image.new('L', (w, h), 0); ImageDraw.Draw(im).polygon(back + lipo + lipi + [(164, foot + 2), (6, foot + 2)], fill=255); m = np.array(im) > 0
    # how far each pixel is under the outer skin: the glass is laid in sheets along it
    sk = np.array(back + lipo); ink_ = np.array(lipi); yy, xx = np.nonzero(m); d0 = np.sqrt(((xx[:, None] - sk[None, :, 0]) ** 2 + (yy[:, None] - sk[None, :, 1]) ** 2).min(1)); d1 = np.sqrt(((xx[:, None] - ink_[None, :, 0]) ** 2 + (yy[:, None] - ink_[None, :, 1]) ** 2).min(1)); al = ((xx[:, None] - sk[None, :, 0]) ** 2 + (yy[:, None] - sk[None, :, 1]) ** 2).argmin(1)
    for x, y, a, b, q in zip(xx, yy, d0, d1, al):
        band = math.sin(a * .52 + 1.3 * f[y, x] * 2 + q * .03); s = 5 if band > .72 else 4 if band > .2 else 2 if band > -.5 else 1
        if a < 2.0: s = 9 if 20 < q < 92 and (q * 5) % 13 < 9 else 7
        elif a < 4.4 and q < 96: s = 7 if (q * 3) % 11 < 8 else 5
        elif 9 < a < 11.6 and 26 < q < 84 and (q * 7) % 17 < 11: s = 8                  # a long streak of light
        col = c[s]
        if x > 126 and b < 13 and q > 60 and (y < 70 or x < 150):                          # the hollow of the wave, and its thin edge: light comes through
            e = b / 13; col = fi[5] if e < .13 else fi[4] if e < .30 else fi[3] if e < .50 else fi[2] if e < .74 else fi[1] if f[y, x] > .35 else c[1]
        p.px(x, y, col, 1)
    for i, (x, y) in enumerate(lipi[2:26:3]):                                 # drops that never fell
        l = [13, 7, 17, 9, 14, 6, 11, 8][i % 8]
        for k in range(l): ww = 1.8 * (1 - k / l) + .4; [p.px(x + a, y + k - 1, fi[5 if k < 3 else 4 if k < l * .4 else 3 if k < l * .7 else 2], 7) for a in range(-int(round(ww)), int(round(ww)) + 1)]
    for i, (x, y) in enumerate(((150, foot - 6), (166, foot - 2), (182, foot - 4), (194, foot))): boulder(p, x, y + 3, 7 - i, 5 - i * .5, c[:7], 3 + i, seams=False)
    for (x0, y0, x1, y1) in ((66, 70, 84, 96), (84, 96, 80, 116), (84, 96, 104, 108), (40, 104, 54, 118)):   # cracks, a little light in them
        n = 26
        for k in range(n): t = k / n; x, y = x0 + (x1 - x0) * t + 2 * math.sin(k * .8), y0 + (y1 - y0) * t; p.a[int(y), int(x), 3] and p.px(x, y, fi[2 if .15 < t < .8 else 1], 1)
    ash = rr(['ash:3', 'ash:4', 'ash:5', 'ash:6'])                              # ash has drifted up against it: thick in the middle, nothing at the ends
    for x in range(3, 176):
        e = 1 - abs((x - 88) / 86) ** 2.6; y0 = foot - e * (2 + 6 * f[60, x] + 2.4 * math.sin(x * .08)); y1 = foot + e * (1 + 3.4 * f[90, x])
        for y in range(int(round(y0)), int(round(y1)) + 1): p.px(x, y, ash[3 if y == int(round(y0)) and x < 120 else 1 if (x // 3 + y * 2) % 7 == 0 else 2 if x < 120 else 1], 3)
    q = p.z == 3; p.z[q] = 3; o = p.a.copy(); p.a[q] = 0; p.outline({1: c[0], 7: fi[0]}, {1: c[2], 7: fi[1]}); p.a[q] = o[q]; return arr(p), {'glow': (150, 52)}


def firetree():
    """The biggest tree there was. It burned down three hundred years ago, everywhere but inside."""
    w, h = 196, 204; p = Pic(w, h); b = rr(['coal:0', 'coal:1', 'basalt:1', 'coal:2', 'basalt:3', 'basalt:4', 'ash:7', 'stone:4']); fi = rr(['lava:0', 'lava:1', 'fire:1', 'fire:2', 'fire:3', 'fire:4', 'fire:5']); foot = h - 6; cx = 98; r = random.Random(7); f = field(w, h, 2, 6)
    for a in (((106, 96), (134, 70), (162, 66), (180, 34)), ((92, 92), (66, 72), (34, 74), (16, 42)), ((90, 82), (76, 52), (72, 36), (54, 14))): curve(p, a, 17, 3, b[:6], 1)
    for a in (((156, 62), (170, 62), (186, 66)), ((168, 50), (164, 36), (154, 26)), ((36, 70), (22, 74), (8, 70)), ((24, 54), (32, 42), (30, 28)), ((74, 44), (84, 28), (86, 16)), ((66, 32), (52, 32), (42, 26)), ((136, 72), (142, 56), (138, 44)), ((56, 74), (52, 60), (58, 50))): curve(p, a, 5.6, 1.6, b[:6], 1)
    top = 54; edge = [top + 9 * math.sin(x * .33) + 8 * (f[10, x % w] - .5) - 13 * math.exp(-((x - 118) / 6) ** 2) - 9 * math.exp(-((x - 88) / 5) ** 2) for x in range(w)]          # broken off, splintered
    for y in range(top - 24, foot + 1):
        t = (foot - y) / (foot - top); wl = 23 + 6 * (1 - t) + 34 * max(0, 1 - t * 2.6) ** 2.1; c = cx + 5 * math.sin(t * 2.2 + .3); x0, x1 = c - wl, c + wl
        for x in range(int(x0), int(x1) + 1):
            if not 0 <= x < w or y < edge[x]: continue
            e = (x + .5 - x0) / (x1 - x0); g = math.sin(e * 30 + 1.4 * t + 2 * f[y, x]); s = 5 if e < .08 else 4 if e < .30 else 3 if e < .56 else 2 if e < .80 else 1; s += -2 if g < -.70 else -1 if g < -.3 else 1 if g > .88 and e < .5 else 0
            if (x * 3 + (y // 6) * 5 + (x // 5) * 7) % 13 == 0: s -= 1
            p.px(x, y, b[max(0, min(6, s))], 1)
    for i, d in enumerate((-1, 1, -1, 1, -1, 1)): curve(p, [(cx + d * (22 + i * 2), foot - 18), (cx + d * (42 + i * 3), foot - 8), (cx + d * (60 + i * 6), foot - (i % 3) * 2)], 11 - i, 2., b[:6], 1)
    # the hollow: a tall split, white at the heart
    hx = lambda y: cx - 2 + 5 * math.sin((foot - y) * .045)
    for y in range(82, foot + 1):
        t = (y - 82) / (foot - 82); hw = (2 + 19 * t ** 1.25) * (1 if t < .93 else 1 - (t - .93) * 2.2) + 1.6 * math.sin(y * .5) * t
        for x in range(int(hx(y) - hw - 3), int(hx(y) + hw + 4)):
            e = abs(x + .5 - hx(y)) / hw
            if e > 1: abs(x + .5 - hx(y)) - hw < 2.4 and p.px(x, y, fi[1 if (x * 3 + y) % 5 else 2], 1); continue
            v = 1.24 - .62 * e - .62 * (1 - t) + .34 * (f[(y * 2) % h, (x * 3) % w] - .5); p.px(x, y, fi[6 if v > 1.04 else 5 if v > .82 else 4 if v > .60 else 3 if v > .40 else 2 if v > .2 else 1], 7)
    for i in range(5):                                                       # tongues of flame in it
        x = hx(foot) - 12 + i * 6; H = [18, 31, 40, 27, 16][i]
        for k in range(H): ww = 3.4 * (1 - k / H) ** .7; X = x + 2.4 * math.sin(k * .22 + i); [p.px(X + a, foot - 3 - k, fi[6 if abs(a) < ww * .4 and k < H * .6 else 5], 7) for a in range(-int(round(ww)), int(round(ww)) + 1)]
    for i in range(9): boulder(p, hx(foot) - 20 + i * 5, foot + 1 + (i % 3), 4.4 - (i % 2), 3.2, rr(['coal:0', 'coal:1', 'basalt:1', 'coal:2', 'basalt:3', 'fire:1']), 5 + i, seams=False)
    for x, y, q in ((112, 70, 4.4), (82, 92, 3.4), (116, 104, 3.), (90, 62, 2.6)): disc(p, x, y, q + 1.6, q * 1.5 + 1.8, lambda u, v: b[0], 1); disc(p, x, y + .5, q, q * 1.5, lambda u, v: fi[5 if v > .1 and abs(u) < .6 else 4 if v > -.5 else 2], 7)      # knotholes
    for _ in range(26):
        x, y = r.randrange(58, 140), r.randrange(70, foot - 6)
        for k in range(r.randrange(4, 11)):
            if 0 <= y - k < h and p.z[y - k, x] == 1 and p.a[y - k, x, 3]: p.px(x, y - k, fi[4 if k % 5 == 2 else 3 if k % 2 else 2], 7)
            x += r.choice([-1, 0, 0, 1])
    a = p.a[..., 3] > 0; up = a & ~np.roll(a, 1, 0)
    for y, x in zip(*np.nonzero(up)):
        if p.z[y, x] != 1 or y > foot - 2: continue
        for k in range(1 + int((x * 13 + y * 7) % 9 < 6) + int((x * 5 + y * 3) % 7 < 3)): (p.a[min(h - 1, y + k), x, 3] and p.z[min(h - 1, y + k), x] == 1) and p.px(x, y + k, b[7 if k == 0 and x < cx + 40 else 6], 1)
    p.outline({1: b[0], 7: fi[0]}, {1: b[1], 7: fi[0]}); return arr(p), {'glow': (int(hx(foot - 30)), foot - 34)}


def furnace():
    """A furnace as big as a house, built by somebody who meant to melt a mountain, and got a good part of the way."""
    v = Vox(9, 5, 156); X, Y, Z = v._grid(); st = ['basalt:3', 'slate:2', 'basalt:4', 'basalt:3', 'slate:1']; y1 = 70; c = 70
    bricks(v, 16, 8, 0, 124, y1, 14, ['basalt:2', 'basalt:3', 'slate:1'], 'basalt:0', 16, 7, 2); bricks(v, 20, 12, 14, 120, y1 - 4, 58, st, 'basalt:1', 13, 8, 1); v.box(18, 10, 56, 122, y1 - 2, 61, 'slate:3')
    bricks(v, 20, 12, 61, 120, y1 - 4, 98, st, 'basalt:1', 13, 6, 5); t = np.clip((Z - 61) / 36, 0, 1) ** .72; hood = (np.abs(X - 70) < 47 - 28 * t) & (Y > y1 - 27 - 8 * t) & (Y < y1 - 9 - 8 * t); v.m[(Z >= 61) & (Z < 98) & ~hood] = -1; v.box(48, 30, 96, 92, 54, 100, 'slate:3')
    for a in (-1, 1): [v.box(70 + a * (47 - 28 * ((z - 61) / 36) ** .72) - 1.5, y1 - 11 - 8 * ((z - 61) / 36) ** .72, z, 70 + a * (47 - 28 * ((z - 61) / 36) ** .72) + 1.5, y1 - 8 - 8 * ((z - 61) / 36) ** .72, z + 1, 'iron:3') for z in range(61, 97)]
    bricks(v, 54, 24, 80, 86, 50, 146, st, 'basalt:1', 9, 6, 7); v.box(51, 21, 142, 89, 53, 150, 'slate:2'); v.cut(58, 27, 140, 82, 47, 156); v.box(58, 27, 138, 82, 47, 141, 'fire:3', glow=True)
    for z in (104, 124): v.box(53, 23, z, 87, 51, z + 4, 'iron:2'); [v.box(q, 50, z + 1, q + 2, 52, z + 3, 'iron:4') for q in range(56, 86, 7)]
    # the mouth
    ar = lambda k: (np.abs(X - c) < 20 + k) & ((Z < 26) | (((X - c) / (20 + k)) ** 2 + ((Z - 26) / (18 + k)) ** 2 < 1)); vset(v, ar(6) & (Y >= y1 - 5) & (Y < y1), 'slate:4'); jt = ar(6) & (Y >= y1 - 5) & (Y < y1) & ((np.arctan2(Z - 20, X - c) * 6).astype(int) % 2 == 0); vset(v, jt, 'slate:3'); v.m[ar(0) & (Y > 30) & (Z >= 4)] = -1
    G = ar(0) & (Z >= 4) & (Y > 30) & (Y < 34); vset(v, G, 'fire:3', glow=True); vset(v, G & (Z < 24 + 6 * np.sin(X * .5)), 'fire:4', glow=True); vset(v, G & (Z < 13 + 5 * np.sin(X * .7 + 1)) , 'fire:5', glow=True); vset(v, ar(0) & (Z >= 3) & (Z < 5) & (Y > 30) & (Y < y1), 'fire:3', glow=True); v.box(c - 18, 34, 5, c + 18, 52, 9, 'coal:1'); v.speck(6, ['fire:3', 'fire:4'], c - 18, 34, 5, c + 18, 52, 10, .8)
    for q in range(-16, 20, 8): v.rod((c + q, y1 - 2, 4), (c + q, y1 - 2, 11), .9, 'iron:3')
    v.box(c - 20, y1 - 3, 10, c + 20, y1 - 1, 12, 'iron:3')
    # little windows of light, a channel for the metal, a trough
    for q in (30, 42, 98, 110): v.box(q - 3, y1 - 5, 32, q + 3, y1 - 3, 46, 'slate:3'); v.box(q - 1.5, y1 - 5, 34, q + 1.5, y1 - 2.5, 44, 'fire:3', glow=True)
    v.box(c - 5, y1 - 2, 0, c + 5, 80, 5, 'basalt:3'); v.box(c - 3, y1 - 6, 4, c + 3, 80, 6, 'fire:4', glow=True)
    for i, (x, z) in enumerate(((4, 0), (4, 5), (4, 10), (10, 0))): v.box(x, 48, z, x + 12, 56, z + 4, 'brass:3' if i != 3 else 'brass:4'); 
    im = v.render(shadow=False); p = Pic(im.width + 30, im.height + 4); p.a[2:2 + im.height, 3:3 + im.width] = np.array(im); p.z[p.a[..., 3] > 0] = 1; ha = rr(['ash:4', 'ash:5', 'ash:6', 'ash:7']); f = field(p.w, p.h, 6, 8); run = np.zeros(p.w, int); at = lambda x, y, z: (3 + VX.PAD + x, 2 + im.height - v.D - VX.PAD - 1 + y - z); fi = rr(['lava:0', 'lava:1', 'fire:1', 'fire:2', 'fire:3', 'fire:4', 'fire:5']); mx, my = at(c, y1 - 4, 4)
    for y in range(int(my) - 46, int(my) + 1):                                # the fire in its mouth
        for x in range(int(mx) - 19, int(mx) + 20):
            k = my - y; u = (x + .5 - mx) / 19.5
            if not (k < 24 or u * u + ((k - 24) / 18) ** 2 < 1) or abs(u) > 1: continue
            t = k / 42; n = f[(y * 2) % p.h, (x * 3) % p.w]; v_ = 1.06 - 1.10 * t - .42 * abs(u) + .5 * (n - .5); p.px(x, y, fi[6 if v_ > .84 else 5 if v_ > .62 else 4 if v_ > .42 else 3 if v_ > .24 else 2 if v_ > .06 else 1 if v_ > -.12 else 0], 7)
    for i in range(6):
        x = mx - 15 + i * 6; H = [16, 27, 34, 29, 22, 13][i]
        for k in range(H): ww = 3.2 * (1 - k / H) ** .7; X_ = x + 2 * math.sin(k * .25 + i * 1.7); [p.px(X_ + a, my - 7 - k, fi[6 if abs(a) < ww * .4 and k < H * .6 else 5], 7) for a in range(-int(round(ww)), int(round(ww)) + 1)]
    for i in range(9): boulder(p, mx - 16 + i * 4, my - 1 - (i % 2) * 2, 3.4, 2.8, rr(['coal:0', 'coal:1', 'basalt:1', 'coal:2', 'fire:1', 'fire:2']), 3 + i, part=7, seams=False)
    Ir = rr(['iron:0', 'iron:2', 'iron:3', 'iron:4']); [p.px(x, my - 9 + q, Ir[3 if q == 0 else 1], 6) for x in range(int(mx) - 20, int(mx) + 21) for q in range(2)]; [p.px(mx + x + q, my - k, Ir[2 if q == 0 else 1], 6) for x in range(-16, 20, 8) for k in range(0, 10) for q in range(2)]
    bx, by = at(120, y1 - 6, 24); Le = rr(['leather:0', 'leather:1', 'leather:2', 'leather:3', 'leather:4']); Wd = rr(['wood_dark:0', 'wood_dark:1', 'wood:1', 'wood:2', 'wood:3', 'wood:4'])                   # the bellows
    for x in range(int(bx) - 2, int(bx) + 10): [p.px(x, by - 2 + q, Ir[3 if q < 1 else 2 if q < 3 else 1], 6) for q in range(5)]
    for x in range(26):
        hh = 5 + x * .52
        for q in range(-int(hh), int(hh) + 1): s = 1 if x % 5 == 0 else 3 if q < -hh * .3 else 2; p.px(bx + 9 + x, by + q, Le[s + (1 if x % 5 == 2 and q < 0 else 0)], 8)
        for q in range(3): p.px(bx + 8 + x, by - hh - 2 + q, Wd[5 if q == 0 else 3], 8); p.px(bx + 8 + x, by + hh + q, Wd[3 if q == 0 else 1], 8)
    curve(p, [(bx + 30, by - 20), (bx + 36, by - 30), (bx + 33, by - 42)], 2.6, 2.6, Wd, 8); [p.px(bx + 27 + q, by + 18 + k, Wd[3 if q < 2 else 1], 8) for q in range(4) for k in range(14)]
    cx_, cy_ = at(70, 37, 140); q = p.a[..., :3]
    for y in range(int(cy_) - 11, int(cy_) + 11):
        for x in range(int(cx_) - 13, int(cx_) + 14):
            if 0 <= y < p.h and tuple(q[y, x]) == fi[4]: k = (y - cy_ + 10) / 20 + .4 * (f[y, x] - .5); p.px(x, y, fi[1 if k < .2 else 2 if k < .4 else 3 if k < .62 else 4], 7)
    hot = {tuple(q) for q in rr(['fire:2', 'fire:3', 'fire:4', 'fire:5'])}
    for y in range(p.h):
        for x in range(p.w):
            run[x] = run[x] + 1 if p.a[y, x, 3] else 0
            if 1 < run[x] < 2 + 9 * (f[y, x] - .5) and tuple(p.a[y, x, :3]) not in hot and p.z[y, x] == 1: p.px(x, y, ha[2 if run[x] < 3 else 1], 1)
    p.outline({1: rr(['basalt:0'])[0], 8: Wd[0], 6: Ir[0], 7: fi[0]}, {}); return arr(p), {'glow': (int(mx), int(my) - 18), 'top': (int(cx_), int(cy_) - 8)}


def organ():
    """Pillars of basalt in rows, tall and short, hollow every one. When the ground breathes out, they sound."""
    w, h = 178, 158; p = Pic(w, h); c = rr(['basalt:0', 'basalt:1', 'basalt:2', 'slate:1', 'basalt:3', 'slate:2', 'basalt:4', 'slate:3', 'slate:4', 'stone:4']); fi = rr(['lava:1', 'fire:1', 'fire:2', 'fire:3', 'fire:4']); foot = h - 6; r = random.Random(3); pipes = []
    def col(x, y, H, pw, hole, hot):
        x, y = int(x), int(y); top = int(y - H); hw = pw // 2
        for yy in range(top, y + 1):
            low = (yy - top) / max(1, H)
            for q in range(-hw, hw + 1):
                s = 7 if q < -hw * .5 else 5 if q < hw * .38 else 2; s = 8 if q == -hw + 1 else s
                if abs(q + hw * .5) < .6 or abs(q - hw * .38) < .6: s -= 1
                if low > .72: s = max(1, s - 1)
                if (yy + x * 7) % 23 == 0 and yy > top + 6: s = max(0, s - 3)
                p.px(x + q, yy, c[max(0, s)], 1)
        e = pw / 13.
        for yy in range(-int(5 * e), int(4 * e) + 1):
            ww = hw if abs(yy) <= 2 * e else hw - int(round((abs(yy) - 2 * e) * 1.5))
            for q in range(-ww, ww + 1): p.px(x + q, top + yy, c[9 if q < -ww + 2 and yy < 1 else 8 if yy < 0 else 7], 1)
        if hole:
            for yy in range(-int(3 * e), int(2 * e) + 1):
                ww = int(round((hw - 3) * math.sqrt(max(0, 1 - (yy / (3.2 * e)) ** 2)))); [p.px(x + q, top + yy, c[0 if yy < 1 else 1], 1) for q in range(-ww, ww + 1)]
            pipes.append((x, top))
        if hot: [p.px(x + int(hw * .38), y - k, fi[4 if k % 5 == 1 else 3 if k < H * .3 else 2 if k < H * .5 else 1], 7) for k in range(int(H * .6))]
    hs = [58, 86, 112, 130, 118, 92, 104, 76, 50]
    for i, H in enumerate(hs): col(21 + i * 17, foot - 14, H, 17, True, i in (3, 6))
    for i, H in enumerate((30, 52, 70, 46, 88, 62, 40, 56, 26)): col(13 + i * 18.6, foot - 7, H, 15, i in (1, 4, 7), i in (4,))
    for i, H in enumerate((12, 22, 34, 16, 28, 44, 20, 30, 14, 9)): col(8 + i * 17.6, foot - 1, H, 13, i in (5,), False)
    p.outline({1: c[0], 7: c[0]}, {1: c[1], 7: c[0]}); return arr(p), {'pipes': pipes}


def fenlamp(k=0):
    """A lantern on a crooked pole: whoever keeps the fen roads puts one where the last cart went in."""
    w, h = 26, 50; p = Pic(w, h); b = rr(WOOD); g = rr(['iron:0', 'iron:2', 'light_warm:0', 'light_warm:2', 'fire:5']); foot = h - 4; d = -1 if k == 1 else 1; cx = 13 - d * 5; P = curve(p, [(cx, foot), (cx - d * 2, foot - 18), (cx + d * 3, foot - 34), (cx + d * 2, foot - 42)], 4, 2.6, b, 1); x, y = P[-1]; curve(p, [(x, y + 3), (x + d * 6, y - 2), (x + d * 9, y + 2)], 2.4, 1.6, b, 1); lx, ly = int(x + d * 9), int(y + 4); [p.px(lx, ly - 1 + q, g[0], 6) for q in range(3)]
    for yy in range(10):
        for xx in range(-3, 4): (yy not in (0, 9) or abs(xx) < 3) and p.px(lx + xx, ly + 2 + yy, g[1 if yy in (0, 1, 9) or abs(xx) == 3 else 4 if xx == 0 and 3 < yy < 8 else 3 if abs(xx) < 2 else 2], 6)
    boulder(p, cx - 4, foot + 1, 3.4, 2.6, rr(['stone:0', 'stone:1', 'stone:2', 'stone:3', 'stone:4']), 3 + k, seams=False); boulder(p, cx + 4, foot + 1, 2.8, 2.2, rr(['stone:0', 'stone:1', 'stone:2', 'stone:3', 'stone:4']), 5 + k, seams=False)
    if k == 2: [p.px(cx + 3 + q, foot - 24 + q // 5, b[4], 1) for q in range(-8, 6)]; [p.px(cx + 3 + q, foot - 23 + q // 5, b[1], 1) for q in range(-8, 6)]
    p.outline({1: b[0], 6: g[0]}, {1: b[1], 6: g[0]}); return arr(p), {'glow': (lx, ly + 7)}


def emberlamp(k=0):
    """An iron basket of coals on a post of basalt."""
    w, h = 26, 46; p = Pic(w, h); c = rr(['basalt:0', 'basalt:1', 'basalt:2', 'basalt:3', 'slate:2', 'basalt:4', 'slate:4']); i_ = rr(['iron:0', 'iron:1', 'iron:3', 'iron:4']); f = rr(['fire:1', 'fire:2', 'fire:3', 'fire:4', 'fire:5']); foot = h - 4; cx = 13; H = [21, 18, 23][k]
    for y in range(foot - H, foot + 1):
        for q in range(-4, 5): s = 5 if q < -1 else 4 if q < 2 else 1; s = 6 if q == -4 else s; p.px(cx + q, y, c[max(0, s - (1 if y > foot - 4 else 0) - (2 if (y + q // 3) % 9 == 0 else 0))], 1)
    for q in range(-4, 5): p.px(cx + q, foot - H, c[6], 1); p.px(cx + q, foot - H - 1, c[6 if q < 2 else 5], 1)
    y0 = foot - H - 9
    for i in range(4):                                                       # flame, then the basket in front of it
        x = cx - 4.5 + i * 3; L = [8, 13, 11, 7][(i + k) % 4]
        for q in range(L): ww = 2.4 * (1 - q / L) ** .7; [p.px(x + a + 1.2 * math.sin(q * .5 + i), y0 + 3 - q, f[4 if abs(a) < ww * .4 and q < L * .5 else 3 if q < L * .6 else 2], 7) for a in range(-int(round(ww)), int(round(ww)) + 1)]
    for yy in range(9):
        ww = 6 - (yy > 4) - (yy > 6)
        for q in range(-ww, ww + 1): p.px(cx + q, y0 + yy, i_[3 if yy == 0 and q < 2 else 2] if yy in (0, 8) or q % 3 == 0 else f[3 if yy < 4 else 2 if yy < 7 else 1], 6)
    boulder(p, cx - 6, foot + 1, 3, 2.6, c, 3 + k, seams=False); p.outline({1: c[0], 6: i_[0], 7: f[0]}, {1: c[1], 6: i_[0], 7: f[0]}); return arr(p), {'glow': (cx, y0 + 3)}


LAND = {'ferry': [ferry, 'fen_mud'], 'mother_back': [lambda: mother(False), 'fen_peat'], 'mother_front': [lambda: mother(True), 'fen_peat'], 'toad': [toad, 'fen_mud'], 'herons': [herons, 'fen_moss'], 'belltower': [belltower, 'fen_mud'], 'kettle': [kettle, 'fen_mud'], 'mill': [mill, 'fen_mud'], 'mill3': [lambda: mill(3), 'fen_mud'],
    'crater': [crater, 'basalt'], 'anvil': [anvil, 'basalt'], 'tower_a': [lambda: tower('a'), 'basalt'], 'tower_b': [lambda: tower('b'), 'basalt'], 'chain': [tower_chain, 'basalt'], 'wave': [wave, 'ashfall'], 'firetree': [firetree, 'ashfall'], 'furnace': [furnace, 'cinder'], 'organ': [organ, 'causeway'], 'lamp0': [lambda: fenlamp(0), 'fen_moss'], 'lamp1': [lambda: fenlamp(1), 'fen_moss'], 'lamp2': [lambda: fenlamp(2), 'fen_moss'], 'elamp0': [lambda: emberlamp(0), 'basalt'], 'elamp1': [lambda: emberlamp(1), 'basalt'], 'elamp2': [lambda: emberlamp(2), 'basalt']}


def row(a, b, y=0): return [[x, y] for x in range(a, b + 1)]
MARKS = {      # name in props.json: [its pictures, how many rows of tiles deep it stands, more of its entry]. "lit" and "lits" are worked out from the picture ("glow", "win", "eyes")
    'mk_ferry': [[ferry], 1, {'light': 'lamp', 'k': .9, 'legs': row(-2, 2)}],
    'mk_mother_back': [[lambda: mother(False)], 1, {'legs': row(-5, -4) + row(4, 5)}], 'mk_mother': [[lambda: mother(True)], 1, {'light': 'lamp', 'k': 1.3, 'veil': 104, 'legs': row(-6, -4) + row(4, 6), 'lits': [[-54, 106, .7], [54, 106, .7]]}],
    'mk_goldeye': [[toad], 3, {'light': 'candle', 'k': 1.2, 'eyes': True}], 'mk_herons': [[herons], 1, {}],
    'mk_bell': [[belltower], 2, {'legs': row(-3, 1, -1) + row(-3, 1, -2), 'light': 'wisp', 'k': 1.7, 'win': .9}], 'mk_supper': [[kettle], 2, {'light': 'wisp', 'k': 2.2, 'pool': 1.2}],
    'mk_mill': [[lambda k=k: mill(k) for k in range(8)], 2, {'legs': row(-2, 2) + row(-4, 2, -1), 'anim': [8, .16], 'light': 'candle', 'k': 1.1}],
    'mk_crater': [[lambda k=k: crater(k) for k in range(6)], 5, {'anim': [6, .13], 'light': 'lava', 'k': 1.5, 'top': 1.6}], 'mk_anvil': [[anvil], 2, {'light': 'lava', 'k': 1.5}],
    'mk_tower_a': [[lambda: tower('a')], 2, {'light': 'brazier', 'k': 1.5, 'win': .5}], 'mk_tower_b': [[lambda: tower('b')], 2, {'light': 'heat', 'k': .8}], 'mk_chain': [[tower_chain], 0, {'lies': True}],
    'mk_wave': [[wave], 2, {'light': 'lava', 'k': 1.2}], 'mk_firetree': [[firetree], 2, {'legs': row(-3, 3) + row(-2, 2, -1), 'light': 'brazier', 'k': 1.9, 'hot': True}],
    'mk_furnace': [[furnace], 3, {'legs': row(-1, -1) + row(-5, 4, -1) + row(-5, 3, -2) + row(-5, 3, -3), 'light': 'brazier', 'k': 1.6, 'top': .7}], 'mk_organ': [[organ], 2, {}],
}
LAMPS = {'fen_lamp0': [[lambda: fenlamp(0), lambda: fenlamp(1), lambda: fenlamp(2)], 1, {'light': 'lamp', 'k': .9}], 'ember_lamp0': [[lambda: emberlamp(0), lambda: emberlamp(1), lambda: emberlamp(2)], 1, {'light': 'brazier', 'k': .8}]}


def look(names, path, k=2, per=3):
    ti = Image.open(os.path.join(R, 'assets/world/turf.png')).convert('RGB'); at = json.load(open(os.path.join(R, 'data/turf.json')))['at']; cells = []
    for n in names:
        im, _ = LAND[n][0](); g = at[LAND[n][1]]; q = Image.new('RGB', (im.width + 20, im.height + 16)); q.paste(ti.crop((g[0] * 512, g[1] * 512, g[0] * 512 + 512, g[1] * 512 + 512)), (0, 0)); q.paste(im, (10, 8), im); cells.append(q)
    rows = [cells[i:i + per] for i in range(0, len(cells), per)]; W = Image.new('RGB', (max(sum(c.width + 2 for c in r) for r in rows), sum(max(c.height for c in r) + 2 for r in rows)), (50, 50, 56)); y = 0
    for r in rows:
        x = 0
        for c in r: W.paste(c, (x, y)); x += c.width + 2
        y += max(c.height for c in r) + 2
    W.resize((W.width * k, W.height * k), 0).save(path); print(W.size)


if __name__ == '__main__':
    a = sys.argv[1:]; look(a[1:] or list(LAND), '/tmp/lands/marks.png')
