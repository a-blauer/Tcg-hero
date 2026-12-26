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
    on = v.m >= 0; up = np.zeros_like(on); up[:, :, :-1] = on[:, :, 1:]; f = field(v.D + 4, v.W + 4, seed, 6)[:v.D, :v.W].T; g = np.random.RandomState(seed).randint(1, 6, (v.W, v.D)); ids = [mid(c) for c in cols]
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
    x0, x1 = xs.min(), xs.max()
    for k, (dy, inn, q) in enumerate(((0, 0, 0), (1, 2, 1), (3, -3, 1), (5, 6, 2))):
        for x in range(max(0, x0 + inn), min(a.shape[1], x1 - inn + 1)):
            if y0 + dy < a.shape[0] and (k == 0 or (x * 5 + k * 7 + seed) % 11 < (8 if k == 1 else 5)): a[y0 + dy, x] = (*c[q], 255)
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
        for d, k, wd in ((-1, .92, 11), (1, .95, 11), (-1, .60, 10), (1, .62, 10), (-1, .34, 8), (1, .30, 8)): x1 = cx + d * 94 * k; curve(p, [(cx + d * 4, 10), (cx + d * 66 * k, 4), (x1 + d * 2, 62), (x1, foot - r.randrange(0, 6))], wd, 5, b[:5], 1)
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
    w, h = 164, 116; p = Pic(w, h); c = rr(['stone:0', 'stone:1', 'moss_fungal:3', 'stone:2', 'moss_fungal:5', 'stone:3', 'stone:4', 'stone:5']); mo = rr(['grass_swamp:1', 'grass_swamp:2', 'reed:1', 'reed:2', 'reed:3']); foot = h - 8; f = field(w, h, 5, 6); g = field(w, h, 8, 13); r = random.Random(4)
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
    m = rr(['ash:2', 'ash:3', 'ash:4', 'slate:3'])                             # the mud it sits in
    for x in range(4, w - 4):
        y0 = foot - 5 + 3 * math.sin(x * .11) + 2 * f[40, x]
        for y in range(int(y0), h - 3 - int(4 * abs(x - w / 2) / w)): p.px(x, y, m[3 if y == int(y0) else 1 if (x + y * 3) % 7 else 2], 4)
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


LAND = {'ferry': [ferry, 'fen_mud'], 'mother_back': [lambda: mother(False), 'fen_peat'], 'mother_front': [lambda: mother(True), 'fen_peat'], 'toad': [toad, 'fen_mud'], 'herons': [herons, 'fen_moss']}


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
