"""1.18.0: Greenmeadow's small places: see art280_wilds_a.py."""
from art280_wilds_a import *
zone('meadow')
WD, OAK, PALE, IRON = ('wood', 2), ('wood', 3), ('wood_light', 3), ('iron', 3)


# ------------------------------------------------------------------ the Kite Tree
def turn(pts, a, cx, cy): c, s = math.cos(a), math.sin(a); return [(cx + x * c - y * s, cy + x * s + y * c) for x, y in pts]
def kite(w, h, a, ramp, n=40):
    """A kite: four panes, the ones toward the light brighter, its two sticks."""
    p = Pic(n, n); m = n / 2; q = turn([(0, -.42 * h), (w / 2, -.08 * h), (0, .58 * h), (-w / 2, -.08 * h), (0, -.08 * h)], a, m, m); t, r, b, l, c = q
    for tri, k in (((t, l, c), 4), ((t, r, c), 3), ((l, b, c), 3), ((r, b, c), 2)): p.poly(tri, (ramp, k))
    p.line([t, b], (ramp, 1)); p.line([l, r], (ramp, 1)); return p.edge((ramp, 0)), (b[0] - m, b[1] - m)
def tail(p, pts, ramp, k=3, gap=9):
    """A kite's tail: a string with bows on it."""
    q = chaikin(pts, 3, False); p.line(q, 'cloth_white:1'); d = 0
    for (x0, y0), (x1, y1) in zip(q, q[1:]):
        d += math.hypot(x1 - x0, y1 - y0)
        if d >= gap: d = 0; x, y = round(x1), round(y1); p.px([(x - 2, y - 1), (x - 1, y - 1), (x - 2, y), (x + 1, y), (x + 2, y), (x + 2, y + 1), (x + 1, y + 1)], (ramp, k)); p.px([(x - 1, y)], (ramp, k - 1)); p.px([(x, y)], (ramp, 1)); p.px([(x - 2, y + 1), (x + 2, y - 1), (x - 1, y + 1), (x + 1, y - 1)], (ramp, 0))
@piece('wa_kitetree', (1, 1))
def _():
    r = random.Random(5); p = tree(118, 122, TR.ball_ring(r, 60, 44, 48, 34, 15, 14), 'leaf', 'bark', cx=59, tw=12, top=60, seed=7, limbs=((58, 92, 30, 58, 6, 3), (60, 88, 88, 56, 6, 3), (59, 80, 60, 40, 6, 4)), size=14)
    for x, y, w, h, a, c, tl in ((20, 34, 20, 27, -.5, 'cloth_red', ((22, 49), (27, 58), (20, 68), (26, 80))), (92, 26, 21, 29, .55, 'cloth_yellow', ((84, 41), (80, 52), (87, 62), (82, 74))), (56, 14, 18, 25, .12, 'cloth_blue', ((55, 28), (51, 37), (58, 45), (53, 54))),
                                 (74, 56, 18, 24, -.3, 'cloth_purple', ((78, 69), (83, 78), (76, 88), (80, 97))), (40, 62, 17, 23, .5, 'cloth_white', ((34, 74), (30, 82), (36, 91), (31, 99)))):
        k, _b = kite(w, h, a, c); tail(p, tl, c if c != 'cloth_white' else 'cloth_teal'); p.put(k, x - 20, y - 20)
    for b in ([(12, 42, 8, 6), (24, 46, 8, 6)], [(100, 36, 8, 6), (92, 42, 7, 5)], [(60, 25, 9, 6), (50, 24, 7, 5)], [(72, 68, 8, 5)], [(44, 73, 7, 5)]): leafy(p, b, 'leaf', 11, line=False)      # leaves over their lower corners: they are stuck in it, not on it
    ladder(p, 30, 117, 44, 70); p.shade(60, 117.5, 17, 3); p.shade(34, 117.5, 6, 2); return p.trim()
@move('wa_kite_fly', [[0, .3], [1, .22], [2, .3], [1, .22]])
def _():
    out = []
    for f in range(3):
        p = Pic(64, 104); ox, oy = (0, 1, 3)[f], (0, 1, 1)[f]; p.curve([(6, 101), (22, 76), (34 + ox * .5, 52), (40 + ox, 27 + oy)], 'cloth_white:2'); k, b = kite(22, 30, .38 + f * .05, 'cloth_orange')
        tail(p, [(33 + ox, 36 + oy), (30 - f, 45), (37 + f * 2, 54), (31 - f * 2, 64), (37 + f, 74), (33, 82)], 'cloth_teal'); p.put(k, 40 + ox - 20, 20 + oy - 20); out.append(p)
    return out
@piece('wa_spool', (1, 1), solid=False)
def _():
    """A peg in the ground with a spool of string on it."""
    v = Vox(1, 1, 16); v.rod((8, 10, 0), (8, 10, 12), 1.0, WD); v.xcyl(4, 12, 10, 6, 3.2, ('cloth_white', 3)); v.xcyl(3, 4, 10, 6, 4.4, OAK); v.xcyl(12, 13, 10, 6, 4.4, OAK); return done(v).trim()
@flat('wa_kite_down')
def _():
    p = Pic(44, 44); tail(p, [(24, 30), (31, 36), (27, 40), (38, 42)], 'cloth_yellow'); k, b = kite(20, 27, 2.3, 'cloth_green'); p.put(k, 0, 2); p.poly([(17, 20), (23, 17), (21, 25)], 'grass_meadow:3'); return p.trim(False)


# ------------------------------------------------------------------ the Ram on the Roof
@piece('wa_sodhouse', (5, 2), 'window', (47, 82), 1.6)
def _():
    """A low stone cottage under a roof of living turf."""
    v = Vox(6, 2, 40); ST = ('stone_warm', 3); v.box(12, 8, 0, 84, 27, 34, ST); r = random.Random(4)
    for z in range(0, 34, 5):                                             # courses of stone, their joints never one over the other
        v.box(12, 26, z + 4, 84, 27, z + 5, ('stone_warm', 1)); x = 12 + r.randrange(3, 9)
        while x < 84: v.box(x, 26, z, x + 1, 27, z + 4, ('stone_warm', 1)); v.box(x + 1, 26, z + 3, min(84, x + 4), 27, z + 4, ('stone_warm', 5)); x += r.randrange(7, 13)
    v.box(39, 24, 0, 57, 29, 26, ('wood', 2)); v.box(41, 28, 0, 55, 30, 23, ('cloth_teal', 2), seam=('x', 4)); v.box(52, 30, 10, 54, 31, 12, ('brass', 4)); v.box(45, 29, 14, 51, 31, 19, ('light_warm', 2), glow=True); v.box(48, 30, 14, 49, 31, 19, ('wood', 1), flat=True)
    v.box(37, 27, 0, 59, 32, 2, ('stone', 3))
    for x in (20, 66): v.box(x - 2, 26, 9, x + 12, 29, 22, ('wood', 2)); v.box(x, 28, 11, x + 10, 30, 20, ('light_warm', 2), glow=True); v.box(x + 4, 29, 11, x + 6, 30, 20, ('wood', 1), flat=True); v.box(x, 29, 15, x + 10, 30, 16, ('wood', 1), flat=True); v.box(x - 3, 27, 6, x + 13, 31, 9, ('wood', 3))
    for x, c in ((18, 'petal_red'), (21, 'petal_yellow'), (24, 'petal_red'), (28, 'petal_white'), (65, 'petal_white'), (69, 'petal_red'), (73, 'petal_yellow'), (76, 'petal_red')): v.ell(x, 30, 11, 1.8, 1.6, 1.8, ('leaf', 3)); v.box(x, 30, 12, x + 1, 31, 13, (c, 3), flat=True)
    w = done(v, shadow=False)
    def roof(c):                                                          # a hill of turf, its back sunk a little in the middle
        m = c.blob([(4, 47), (7, 34), (15, 14), (24, 7), (50, 10), (76, 7), (85, 14), (93, 34), (96, 47), (90, 51), (50, 50), (10, 51)], 3)
        c.paint(m & (c.yy > 6), rr('soil', 0, 4), steps=[1, 2], mix=0.); g = c.blob([(4, 43), (7, 32), (15, 12), (24, 5), (50, 8), (76, 5), (85, 12), (93, 32), (96, 43), (90, 47), (50, 46), (10, 47)], 3)
        c.paint(g, rr('grass_meadow', 0, 7), steps=[3, 4, 5, 6], edge=False, flat=.45, k=1.3, cast=False); lf = TR.leaf_field(100, 100, 9, (4, 2), 900); c.step(g & (lf > .6), 1, rr('grass_meadow', 0, 7)); c.step(g & (lf < -.62), -1, rr('grass_meadow', 0, 7))
    q = grown(100, 56, roof); p = Pic(100, 92); ch = Vox(1, 1, 30); ch.box(3, 4, 0, 13, 14, 22, ST); ch.box(3, 13, 6, 13, 14, 7, ('stone_warm', 1)); ch.box(3, 13, 13, 13, 14, 14, ('stone_warm', 1)); ch.box(2, 3, 20, 14, 15, 23, ('stone_warm', 4)); ch.box(5, 6, 22, 11, 12, 23, ('ink', 1), flat=True); ch = done(ch, shadow=False)
    p.put(w, 1, 91 - w.h + 1); p.put(q, 0, 6); p.put(ch, 68, 0); m = np.zeros((92, 100), bool); m[8:51] = np.array(q.im)[2:45, :, 3] > 200; m[:32, 66:84] = False; turf(p, m, lo=4, seed=6, n=30)
    for xx in range(5, 96):                                               # its grass hangs over the edge of the soil
        col_ = np.array(p.im)[:, xx]; g = [y for y in range(40, 58) if tuple(int(q) for q in col_[y][:3]) in {col('grass_meadow:%d' % i) for i in range(2, 8)}]
        if g: k = (0, 2, 1, 3, 1, 0, 2, 3, 1, 2)[(xx * 7 + xx // 5) % 10]; p.px([(xx, max(g) + j) for j in range(1, k + 1)], 'grass_meadow:%d' % (3 if xx % 3 else 4)); p.px([(xx, max(g) + k + 1)], 'soil:0')
    p.shade(49, 88, 42, 3); return p.trim()
@move('wa_roofram', [[0, 1.6], [1, .3], [0, .9], [2, .25], [3, 1.4], [2, .25], [3, .8], [2, .25]])
def _():
    im = [beast('pasture_ram', k, crop=False) for k in (0, 1, 8, 9)]; b = [i.getbbox() for i in im]; x0, y0, x1, y1 = min(q[0] for q in b), min(q[1] for q in b), max(q[2] for q in b), max(q[3] for q in b)
    return [Pic(0, 0, i.crop((x0, y0, x1, y1 + 1))) for i in im]


# ------------------------------------------------------------------ the Runaway Cheese
@piece('wa_cheese', (3, 1))
def _():
    """A wheel of cheese as tall as you are, a wedge gone from it, stood on its rim."""
    v = Vox(4, 1, 60); X, Y, Z = v._grid(); v.ycyl(1, 15, 32, 27, 26.4, ('straw', 3)); d = np.hypot(X - 32, Z - 27); th = np.arctan2(Z - 27, X - 32); inn = (d < 24.4) & (v.m >= 0); v._set(inn, ('petal_yellow', 3))
    v.m[(th > .30) & (th < 1.12) & (d < 40)] = -1; p = done(v); x, y = p.grid(); cx, cy = spot(v, p, 32, 14, 26.5); cx += .5; d = np.hypot(x - cx, y - cy); th = -np.arctan2(y - cy, x - cx); on = p.solid() & ~((th > .28) & (th < 1.14))
    p.mask(on & (d < 24.6), 'petal_yellow:3'); p.mask(on & (d < 26) & (d > 21.6), 'straw:3'); p.mask(on & (d > 21.4) & (d < 22.4), 'straw:2'); p.mask(on & (d < 21.4) & (x + y > cx + cy + 15), 'petal_yellow:2'); p.mask(on & (d < 21.4) & (d > 18.8) & (x + y < cx + cy - 12), 'petal_yellow:4')
    for a, b, q in ((-11, -6, 3.4), (-3, 9, 4.4), (9, 12, 2.6), (-14, 6, 2.4), (-5, -14, 2.2), (6, 2, 2.0), (-9, 15, 1.7)):      # holes, lit at their lower right edge
        h = p.ell(cx + a, cy + b, q, q) & on; p.mask(h, 'straw:1'); p.mask(p.ell(cx + a + .9, cy + b + .9, q - .5, q - .5) & h, 'straw:2'); p.px([(cx + a + q * .7, cy + b + q * .7)], 'petal_yellow:4')
    for a0, c0 in ((1.13, 'petal_yellow:4'), (.29, 'straw:1')): p.line([(cx, cy - 1), (cx + math.cos(a0) * 26, cy - math.sin(a0) * 26)], c0)
    return p.trim()
@piece('wa_cheesewedge', (1, 1), solid=False)
def _():
    p = Pic(34, 24); p.poly([(3, 12), (30, 8), (30, 11), (18, 16), (3, 15)], 'petal_yellow:4'); p.poly([(3, 12), (30, 8), (22, 4)], 'petal_yellow:4'); p.poly([(3, 12), (30, 9), (30, 19), (3, 21)], 'petal_yellow:3'); p.poly([(26, 9), (30, 8), (30, 19), (26, 19)], 'straw:3'); p.poly([(22, 4), (30, 8), (28, 9), (20, 5)], 'straw:4')
    for x, y, q in ((9, 16, 2), (17, 14, 2.4), (22, 18, 1.4)): p.mask(p.ell(x, y, q, q), 'straw:1'); p.mask(p.ell(x + .7, y + .7, q - .5, q - .5), 'straw:2')
    p.edge('straw:0'); p.shade(17, 21.5, 15, 2); return p.trim()
@piece('wa_fencegap', None, legs=(-2, 2))
def _():
    """A fence something large went through."""
    v = Vox(4, 1, 26); A, B = ('wood_light', 3), ('wood', 3)
    for x in (3, 57): v.box(x, 8, 0, x + 4, 12, 21, A); v.box(x, 8, 20, x + 4, 12, 21, ('wood_light', 4))
    for z in (5, 13): v.box(0, 11, z, 15 - (z // 4), 13, z + 4, B); v.box(50 + z // 5, 11, z, 64, 13, z + 4, B)
    p = done(v); s = lambda x, z: spot(v, p, x, 12, z)
    for x0, z0, dx in ((15, 6, 1), (12, 14, 1), (50, 6, -1), (51, 14, -1)):      # splintered ends
        x, y = s(x0, z0); p.px([(x + dx * k, y - j) for j, k in ((0, 0), (1, 1), (1, 0), (2, 0), (-1, 0), (-1, 1), (-1, 2))], 'wood_light:4')
    def bit(x, y, l, a, c): q = turn([(-l / 2, -1.6), (l / 2, -1.6), (l / 2 + 2, 0), (l / 2, 1.8), (-l / 2, 1.8), (-l / 2 - 1.5, .4)], a, x, y); t = Pic(p.w, p.h); t.poly(q, (c, 3)); t.line([q[0], q[1]], (c, 4)); t.edge((c, 0)); p.put(t, 0, 0)
    bit(27, p.h - 7, 15, .25, 'wood'); bit(40, p.h - 4, 12, -.5, 'wood'); bit(33, p.h - 12, 9, -.15, 'wood_light'); return p.trim()
@flat('wa_rut')
def _():
    """The way it came: a track pressed into the grass, wide as a wheel, down through the fence."""
    p = Pic(150, 132); x, y = p.grid(); q = chaikin([(140, 2), (128, 30), (110, 58), (84, 86), (52, 108), (12, 122)], 4, False); d = np.full(x.shape, 99.); s_ = np.zeros(x.shape); L = 0
    for (x0, y0), (x1, y1) in zip(q, q[1:]):
        vx, vy = x1 - x0, y1 - y0; l = math.hypot(vx, vy); t = np.clip(((x - x0) * vx + (y - y0) * vy) / (l * l), 0, 1); e = (x - x0 - t * vx) * -vy + (y - y0 - t * vy) * vx; e = e / l; n = np.hypot(x - x0 - t * vx, y - y0 - t * vy); near = n < np.abs(d); d = np.where(near, np.sign(e) * n, d); s_ = np.where(near, L + t * l, s_); L += l
    w = 9.2 + np.sin(s_ * .3) * .7 + np.sin(s_ * .13) * .8; lf = TR.leaf_field(150, 132, 5, (4, 2), 150 * 132 // 14); torn = (s_ < 16) & (np.sin(x * 1.9 + y * 1.1) > s_ / 8 - 1)
    m = (np.abs(d) < w) & ~torn & (s_ > 1) & (s_ < L - 1); p.mask(m, 'grass_meadow:3'); p.mask(m & (lf > .4), 'grass_meadow:4'); p.mask(m & (lf < -.5), 'grass_meadow:2'); p.mask(m & (d < -w + 2.2), 'grass_meadow:6'); p.mask(m & (d > w - 2.6), 'grass_meadow:2'); p.mask(m & (d > w - 1.3), 'grass_meadow:1'); r = random.Random(3)
    for k in range(4, len(q) - 4, 6): (x0, y0), g = q[k], r.choice((-1, 1)); X, Y = x0 + g * 8 + r.randrange(-2, 3), y0 + g * 7; p.px([(X, Y), (X + 1, Y), (X + 2, Y), (X + 1, Y - 1)], 'dirt:4'); p.px([(X, Y + 1), (X + 1, Y + 1), (X + 2, Y + 1)], 'dirt:2')      # turned-up sods beside it
    return p.trim(False)


# ------------------------------------------------------------------ Hiveton: a street of beehives
def mini(v, x0, x1, z, h, wall, roof, rise, y0=6, y1=15, door='hole', trim_=None):
    """A beehive painted as a house: its front, its roof, the slot the bees use with a ledge under it."""
    v.box(x0, y0, z, x1, y1, z + h, wall); m = (x0 + x1) // 2; w = (x1 - x0) / 2
    for k in range(rise): t = 1 - k / rise; v.box(m - w * t, y0, z + h + k, m + w * t, y1, z + h + k + 1, wall)
    slant(v, x0 - 2, z + h - 1, m, z + h + rise + 2, y0 - 1, y1 + 1, 2.6, roof); slant(v, m, z + h + rise + 2, x1 + 2, z + h - 1, y0 - 1, y1 + 1, 2.6, shade(roof, -1))
    if trim_: v.box(x0, y1 - 1, z, x0 + 1, y1, z + h, trim_); v.box(x1 - 1, y1 - 1, z, x1, y1, z + h, trim_)
    if door: v.box(m - 2, y1 - 1, z + 2, m + 2, y1, z + 5, ('ink', 0), flat=True); v.box(m - 3, y1 - 1, z + 1, m + 3, y1 + 2, z + 2, ('wood_light', 4))
@piece('wa_hivetown', (7, 1))
def _():
    v = Vox(8, 1, 64); g = lambda *a, c, **k: v.box(*a, c, flat=True, **k)
    v.box(2, 5, 9, 126, 16, 12, ('wood', 3)); v.box(2, 15, 9, 126, 16, 11, ('wood', 2)); [v.box(x, y, 0, x + 3, y + 3, 9, ('wood', 2)) for x in (6, 44, 80, 118) for y in (6, 12)]; v.box(4, 5, 12, 124, 15, 13, ('grass_meadow', 5)); Z = 13
    mini(v, 7, 23, Z, 11, ('cloth_white', 3), ('cloth_red', 3), 8, trim_=('cloth_white', 4)); g(10, 14, Z + 7, 13, 15, Z + 10, c=('cloth_blue', 2)); g(17, 14, Z + 7, 20, 15, Z + 10, c=('cloth_blue', 2)); v.box(18, 7, Z + 14, 21, 10, Z + 22, ('clay', 3))      # a cottage
    v.box(29, 6, Z, 45, 15, Z + 15, ('cloth_teal', 4)); v.box(28, 5, Z + 15, 46, 16, Z + 17, ('cloth_white', 4)); v.box(29, 14, Z + 11, 45, 15, Z + 14, ('cloth_white', 4)); g(31, 14, Z + 12, 43, 15, Z + 13, c=('cloth_teal', 1))      # a shop with a striped awning
    for k in range(8): c = ('cloth_orange', 3) if k % 2 else ('cloth_white', 4); v.box(29 + k * 2, 14, Z + 9, 31 + k * 2, 17, Z + 11, c); v.box(29 + k * 2, 16, Z + 7, 31 + k * 2, 18, Z + 9, c)
    v.box(35, 14, Z + 2, 39, 15, Z + 5, ('ink', 0), flat=True); v.box(34, 14, Z + 1, 40, 17, Z + 2, ('wood_light', 4))
    mini(v, 51, 73, Z, 18, ('cloth_yellow', 4), ('cloth_navy', 3), 9, trim_=('cloth_white', 4)); [g(x, 14, Z + 9, x + 3, 15, Z + 13, c=('cloth_navy', 2)) for x in (54, 67)]; v.ycyl(14, 16, 62, Z + 17, 3.6, ('cloth_white', 4)); g(61.6, 15, Z + 17, 62.6, 16, Z + 20, c=('ink', 1)); g(62, 15, Z + 16.6, 64, 16, Z + 17.6, c=('ink', 1))      # the town hall and its clock
    v.box(59, 8, Z + 25, 65, 13, Z + 33, ('cloth_yellow', 4)); g(61, 12, Z + 27, 63, 13, Z + 31, c=('ink', 1)); g(61, 12, Z + 28, 63, 13, Z + 30, c=('brass', 4)); [v.box(58 + k, 7 + k, Z + 33 + k * 2, 66 - k, 14 - k, Z + 35 + k * 2, ('cloth_navy', 3)) for k in range(4)]; v.box(61, 10, Z + 40, 63, 11, Z + 44, ('gold', 4))
    mini(v, 80, 94, Z, 13, ('cloth_pink', 3), ('cloth_purple', 3), 7); g(82, 14, Z + 8, 85, 15, Z + 11, c=('cloth_yellow', 4)); g(89, 14, Z + 8, 92, 15, Z + 11, c=('cloth_yellow', 4))
    mini(v, 101, 119, Z, 9, ('cloth_blue', 4), ('cloth_green', 3), 9, trim_=('cloth_white', 4)); g(104, 14, Z + 6, 107, 15, Z + 9, c=('cloth_white', 4)); g(113, 14, Z + 6, 116, 15, Z + 9, c=('cloth_white', 4)); v.box(112, 7, Z + 12, 115, 10, Z + 21, ('clay', 3))
    for x, c in ((25, 'leaf'), (47, 'leaf'), (76, 'leaf'), (97, 'leaf'), (122, 'leaf')): v.box(x, 11, Z, x + 1, 12, Z + 4, ('bark', 3)); v.ell(x + .5, 11.5, Z + 6, 2.6, 2.4, 2.8, (c, 4))      # trees between them, as big as the houses
    p = done(v)
    for x, y in ((14, 30), (30, 20), (60, 22), (88, 24), (104, 34), (41, 12), (76, 8)): p.px([(x, y), (x + 1, y)], 'petal_yellow:3'); p.px([(x + 1, y)], 'ink:1'); p.px([(x, y - 1)], 'cloth_white:4')
    return p.trim()
@piece('wa_honeytable', (1, 1))
def _():
    v = Vox(2, 1, 28); v.box(2, 4, 11, 30, 15, 13, ('wood', 4)); [v.box(x, y, 0, x + 2, y + 2, 11, ('wood', 2)) for x in (3, 27) for y in (5, 12)]; v.box(2, 14, 7, 30, 15, 13, ('cloth_white', 4)); [v.box(x, 14, 7, x + 2, 15, 13, ('cloth_yellow', 3), flat=True) for x in range(4, 30, 5)]
    for x, y, h, c in ((7, 10, 7, 'gold'), (13, 8, 9, 'gold'), (18, 11, 6, 'fire'), (24, 9, 8, 'gold')): v.cyl(x, y, 2.7, 13, 13 + h, (c, 3)); v.box(x - 1, y + 2, 14, x + 1, y + 3, 14 + h - 3, (c, 4), flat=True); v.cyl(x, y, 2.2, 13 + h, 15 + h, ('cloth_white', 4) if c == 'gold' else ('cloth_red', 3))
    return done(v).trim()
@piece('wa_hivesign', (1, 1))
def _():
    """The town's sign: a painted bee, and nothing else."""
    v = Vox(2, 1, 34); v.box(6, 8, 0, 9, 11, 28, ('wood', 2)); v.box(23, 8, 0, 26, 11, 28, ('wood', 2)); v.box(3, 9, 12, 29, 12, 27, ('wood_light', 3)); v.box(3, 9, 26, 29, 13, 28, ('wood', 4)); p = done(v); x, y = spot(v, p, 6, 11, 25)
    p.put(asc("""
......ww.ww......
.....wWWwWWw.....
......wWwWw......
...#yy##yy##yy...
..yyyy##yy##yyy##
..yyyy##yy##yyy#w
...yyy##yy##yy#..
""", {'w': 'ice:3', 'W': 'cloth_white:4', 'y': 'gold:4', '#': 'ink:1'}), x + 1, y + 1); return p.trim()


# ------------------------------------------------------------------ the Wind Garden
def blades(p, cx, cy, r, n, cols, a0, w=.5, hub=1.6, sweep=.0):
    """The head of a pinwheel: n folded sails, each lit on one side."""
    for k in range(n):
        a = a0 + k * 2 * math.pi / n; b = a + 2 * math.pi / n * w; c = cols[k % len(cols)]; m = (cx + math.cos((a + b) / 2) * r * .62, cy + math.sin((a + b) / 2) * r * .62); tip = (cx + math.cos(a) * r, cy + math.sin(a) * r); tip2 = (cx + math.cos(b) * r * .8, cy + math.sin(b) * r * .8)
        l = math.cos(a + .4) * -.55 + math.sin(a + .4) * -.7; s = 3 if l > -.2 else 2; p.poly([(cx, cy), tip, tip2], (c, s)); p.poly([(cx, cy), m, tip2], (c, s + 1 if l > .2 else s - 1))
    return p
def pinwheel(cols, h):
    out = []
    for f in range(4):
        p = Pic(24, h + 14); blades(p, 12, 11, 9.6, 4, cols, f * math.pi / 8); p.edge((cols[0], 0)); p.px([(11, 10), (12, 10), (11, 11), (12, 11)], 'gold:4'); q = Pic(24, h + 14); q.box(11, 12, 13, h + 10, 'wood_light:3'); q.box(12, 12, 13, h + 10, 'wood:3'); q.edge('wood:0'); q.put(p, 0, 0); q.shade(12, h + 11, 4, 1.4); out.append(q)
    return out
@move('wa_pin_r', .11)
def _(): return pinwheel(('cloth_red', 'cloth_white'), 22)
@move('wa_pin_b', .13)
def _(): return pinwheel(('cloth_blue', 'cloth_yellow'), 26)
@move('wa_pin_g', .12)
def _(): return pinwheel(('cloth_pink', 'cloth_teal'), 18)
@piece('wa_windmast', (1, 1))
def _():
    """The mast the great wheel turns on: four legs, a box for its works, a vane behind."""
    v = Vox(2, 1, 74); L = ('wood', 2)
    for x0, x1 in ((4, 13), (28, 19)): v.rod((x0, 13, 0), (x1, 12, 60), 1.3, ('wood', 3)); v.rod((x0, 4, 0), (x1, 5, 60), 1.2, L)
    for z in (14, 32): a = 4 + 9 * z / 60; v.box(a, 12, z, 32 - a, 14, z + 2, ('wood', 4))
    v.rod((6, 13, 15), (25, 13, 32), .9, L); v.rod((26, 13, 15), (9, 13, 32), .9, L); v.box(11, 3, 56, 21, 14, 66, ('wood_light', 3)); v.box(10, 2, 66, 22, 15, 68, ('cloth_teal', 2)); return done(v).trim()
@move('wa_windwheel', .12)
def _():
    out = []
    for f in range(4):
        p = Pic(66, 66); x, y = p.grid(); d = np.hypot(x - 33, y - 33); blades(p, 33, 33, 30, 8, ('cloth_red', 'cloth_white'), f * math.pi / 8, .62); p.edge('ink:2'); p.mask((d > 18.4) & (d < 19.8), 'wood:3'); p.mask(d < 5.4, 'wood:1'); p.mask(d < 4.4, 'gold:3'); p.mask((d < 4.4) & (x + y < 64.5), 'gold:4'); p.mask(d < 1.6, 'wood:1'); out.append(p)
    return out


# ------------------------------------------------------------------ a Portrait of the Duchess
@piece('wa_sofa', (5, 1))
def _():
    """A red velvet sofa in the grass, and a boar on it, in pearls."""
    v = Vox(5, 1, 46); V_, G_ = ('cloth_red', 3), ('gold', 3); [v.box(x, y, 0, x + 4, y + 3, 5, G_) for x in (4, 72) for y in (2, 12)]
    v.box(2, 1, 5, 78, 15, 10, G_); v.box(4, 2, 9, 76, 15, 16, V_, seam=('x', 24)); v.box(4, 1, 14, 76, 5, 30, ('cloth_red', 2)); v.ell(40, 3, 30, 36, 3, 8, ('cloth_red', 3)); v.box(4, 1, 14, 76, 4, 28, ('cloth_red', 3))
    for x in range(12, 72, 9):
        for z in (19, 26): v.box(x + (4 if z > 20 else 0), 4, z, x + 1 + (4 if z > 20 else 0), 6, z + 1, ('gold', 4), flat=True)
    for x in (2, 70): v.box(x, 1, 8, x + 8, 15, 22, V_); v.xcyl(x, x + 8, 8, 22, 4.4, V_); v.ycyl(14, 16, x + 4, 22, 3.6, G_)
    p = done(v); b = Pic(0, 0, beast('thistle_boar', 9)); q = Pic(b.w + 4, b.h + 14); q.put(b, 2, 14)                                      # the sitter
    for dx, dy in ((28, 9), (27, 12), (27, 15), (28, 18), (30, 20)): q.box(2 + dx, 14 + dy, 4 + dx, 16 + dy, 'petal_white:4'); q.px([(3 + dx, 15 + dy)], 'petal_white:1')
    q.put(asc("""
y..y..y
yy.y.yy
yyyyyyy
yryyyry
""", {'y': 'gold:4', 'r': 'petal_red:3'}, 'gold:0'), 32, 18); p.put(q, 14, p.h - 24 - q.h + 6); p.put(cushion(), 6, p.h - 38); return p.trim()
def cushion(): p = Pic(16, 14); p.poly([(2, 3), (8, 1), (14, 4), (13, 11), (7, 12), (2, 10)], 'cloth_navy:3'); p.poly([(8, 1), (14, 4), (13, 11), (9, 11)], 'cloth_navy:2'); p.px([(2, 3), (14, 4), (13, 11), (2, 10)], 'gold:4'); p.px([(5, 5), (6, 5), (5, 6)], 'cloth_navy:4'); return p.edge('ink:1')
@piece('wa_drape', (3, 1))
def _():
    """A painter's backdrop: blue velvet on a frame, caught up at one side."""
    v = Vox(5, 1, 70); [v.box(x, 6, 0, x + 3, 9, 66, ('wood', 3)) for x in (3, 74)]; [v.box(x - 2, 3, 0, x + 5, 13, 2, ('wood', 2)) for x in (3, 74)]; v.xcyl(1, 79, 7.5, 65, 1.6, ('gold', 3)); p = done(v); q = Pic(p.w, p.h); x, y = q.grid(); w = np.sin(x * .72 + np.sin(y * .05) * 2.0); top = p.h - 74; low = p.h - 12 + np.sin(x * .36) * 1.4
    m = (x > 6) & (x < 76) & (y > top) & (y < low); q.mask(m, 'cloth_blue:2'); q.mask(m & (w > .45), 'cloth_blue:3'); q.mask(m & (w > .88), 'cloth_blue:4'); q.mask(m & (w < -.5), 'cloth_blue:1'); q.mask(m & (y > low - 3), 'gold:3'); q.mask(m & (y > low - 3) & (w > .2), 'gold:4'); q.mask(m & (y < top + 2), 'cloth_blue:1')
    s = (y > top) & (y < top + 13 + 6 * np.sin((x - 6) / 70 * math.pi * 3) ** 2) & (x > 6) & (x < 76); q.mask(s, 'cloth_blue:3'); q.mask(s & (np.sin(y * 1.1 + np.sin((x - 6) / 70 * math.pi * 3) * 3) > .3), 'cloth_blue:2'); q.mask(s & shift(~s, -1, 0), 'gold:4'); q.edge('cloth_blue:0'); p.put(q, 0, 0); return p.trim()
@piece('wa_easel', (1, 1))
def _():
    """The portrait so far: a boar with a halo, a castle behind her."""
    p = Pic(40, 58); [p.line([(20, 4), (x, 54)], 'wood:3', w=2) for x in (8, 31)]; p.line([(20, 6), (20, 50)], 'wood:1', w=2); p.box(6, 40, 35, 43, 'wood:4'); p.box(6, 42, 35, 43, 'wood:2'); p.edge('wood:0'); c = Pic(32, 30); c.box(1, 1, 31, 29, 'gold:3'); c.box(1, 1, 31, 2, 'gold:5'); c.box(1, 1, 2, 29, 'gold:4'); c.box(3, 3, 29, 27, 'cloth_blue:4'); c.box(3, 19, 29, 27, 'grass_meadow:4'); c.box(3, 18, 29, 19, 'grass_meadow:6')
    c.box(21, 9, 27, 18, 'marble:3'); c.box(20, 7, 22, 18, 'marble:4'); c.box(26, 6, 28, 18, 'marble:2'); c.px([(20, 6), (26, 5), (24, 8)], 'cloth_red:3'); c.px([(24, 14), (24, 15), (24, 16)], 'ink:1')
    c.mask(c.ell(11, 11, 6.4, 6.4) & ~c.ell(11, 11, 5.2, 5.2), 'gold:5'); c.mask(c.ell(11.5, 22, 8, 5), 'cloth_red:2'); c.mask(c.ell(11, 13, 5, 4.6), 'bark:3'); c.mask(c.ell(11, 15.5, 2.6, 1.8), 'petal_red:4'); c.px([(10, 15), (12, 15)], 'ink:1'); c.px([(8, 12), (13, 12)], 'ink:0'); c.px([(6, 8), (7, 8), (7, 9), (14, 8), (15, 8), (14, 9)], 'bark:2'); c.px([(8, 18), (10, 19), (12, 19), (14, 18)], 'petal_white:4'); c.edge('gold:0')
    p.put(c, 4, 11); p.shade(20, 55, 15, 2.4); return p.trim()
@piece('wa_paints', (1, 1))
def _():
    v = Vox(1, 1, 26); [v.box(x, y, 0, x + 1, y + 1, 11, ('wood', 2)) for x in (2, 13) for y in (4, 13)]; v.box(1, 3, 11, 15, 15, 13, ('wood_light', 3)); [v.cyl(x, y, 1.7, 13, 16, ('cloth_white', 3)) or v.cyl(x, y, 1.2, 15, 16, (c, 3)) for x, y, c in ((4, 6, 'cloth_red'), (8, 5, 'cloth_blue'), (12, 7, 'cloth_yellow'), (11, 12, 'leaf'))]
    v.cyl(5, 11, 2, 13, 18, ('clay', 3)); v.rod((5, 11, 18), (3, 11, 24), .5, ('wood', 4)); v.rod((5, 11, 18), (7, 11, 25), .5, ('wood', 4)); v.box(2, 10, 24, 4, 12, 26, ('cloth_red', 3)); v.box(7, 10, 25, 8, 12, 26, ('cloth_teal', 3)); return done(v).trim()


# ------------------------------------------------------------------ the Open-Air Bedroom
@piece('wa_bedtower', (3, 1), 'lamp', (58, 20), 1.15)
def _():
    """A bed on a tower, a lamp by it, somebody in it."""
    v = Vox(4, 2, 104); W_ = ('wood', 3); D_ = ('wood', 2); H = 58
    for x in (7, 52):
        for y in (6, 24): v.box(x, y, 0, x + 4, y + 4, H, W_ if y > 10 else D_)
    for z in (18, 38): v.box(7, 26, z, 56, 29, z + 3, D_)
    v.rod((10, 28, 20), (53, 28, 38), 1.2, W_); v.rod((53, 28, 1), (10, 28, 18), 1.2, W_); v.box(3, 2, H, 61, 31, H + 3, ('wood_light', 3), seam=('x', 6)); v.box(3, 30, H - 2, 61, 32, H + 3, W_); Z = H + 3
    v.box(8, 3, Z, 12, 7, Z + 18, D_); v.box(8, 21, Z, 11, 25, Z + 9, D_); v.box(46, 21, Z, 49, 25, Z + 9, D_); v.box(8, 3, Z + 4, 49, 25, Z + 7, W_); v.box(8, 3, Z, 10, 25, Z + 18, W_); v.ell(9, 14, Z + 18, 1.4, 9, 3.4, ('wood', 4)); v.box(47, 3, Z, 49, 25, Z + 12, W_)      # the bed, its head at the left
    v.box(10, 4, Z + 7, 47, 24, Z + 10, ('cloth_white', 4)); v.ell(15, 14, Z + 12, 4.6, 8, 3, ('cloth_white', 4)); v.box(22, 3, Z + 9, 47, 25, Z + 13, ('cloth_blue', 3)); v.ell(33, 13, Z + 13, 12, 7, 3, ('cloth_blue', 3))
    Q = [('cloth_red', 3), ('cloth_yellow', 3), ('cloth_blue', 4), ('cloth_teal', 3), ('cloth_white', 3), ('cloth_orange', 3)]
    for i, x in enumerate(range(22, 47, 5)):                              # the quilt, square by square, over the top and down the side
        for j, y in enumerate(range(3, 25, 5)):
            c = mid(Q[(i * 2 + j * 3) % 6]); sub = v.m[x:min(47, x + 5), y:min(25, y + 5), Z + 9:Z + 18]; sub[sub >= 0] = c
        c = mid(Q[(i * 2 + 5) % 6]); v.box(x, 24, Z + 5, min(47, x + 5), 26, Z + 11, Q[(i * 2 + 4) % 6])
    v.box(54, 22, Z, 56, 24, Z + 27, ('iron', 3)); v.box(54, 22, Z + 26, 60, 24, Z + 28, ('iron', 3)); v.box(56, 20, Z + 17, 61, 25, Z + 18, ('iron', 3)); v.box(57, 21, Z + 18, 60, 24, Z + 23, ('light_warm', 2), glow=True); v.box(56, 20, Z + 23, 61, 25, Z + 25, ('iron', 4)); v.box(58, 22, Z + 25, 59, 23, Z + 27, ('iron', 3))
    for z in (4, 14): v.box(3, 29, Z + z - 4, 5, 31, Z + 12, ('wood', 3)) if z == 4 else None
    p = done(v); x, y = spot(v, p, 15, 20, Z + 13)                        # a head on the pillow in a nightcap, its tassel over the side
    p.put(asc("""
.....nnnnn....
...nnNNNNnn...
..nNNNNNnnnn..
.wwwwwwwwwnnn.
.wssssssw..nn.
.shshshss...nn
.sssSssss...ww
..ssSSss....ww
...ssss.......
""", {'n': 'cloth_red:2', 'N': 'cloth_red:3', 'w': 'cloth_white:4', 's': 'skin_2:3', 'S': 'skin_2:2', 'h': 'hair_brown:0'}, 'ink:1'), x - 6, y - 9); ladder(p, 26, p.h - 4, 26, p.h - 4 - 60, w=8); return p.trim()
@flat('wa_slippers')
def _():
    p = Pic(18, 12)
    for x, y in ((2, 3), (10, 2)): p.mask(p.ell(x + 2.5, y + 4, 2.6, 4), 'cloth_red:3'); p.mask(p.ell(x + 2.5, y + 5.4, 1.7, 2.4), 'cloth_red:1'); p.px([(x + 1, y + 1), (x + 2, y + 1), (x + 3, y + 1)], 'cloth_white:4')
    return p.edge('cloth_red:0').trim(False)
@piece('wa_rooster', (1, 1))
def _():
    """The alarm clock: a hen on a post."""
    v = Vox(1, 1, 20); v.box(6, 6, 0, 10, 10, 15, ('wood', 3)); v.box(2, 7, 15, 14, 10, 17, ('wood_light', 3)); p = done(v); h = Pic(0, 0, beast('bramble_hen', 0)); q = Pic(max(p.w, h.w) + 2, p.h + h.h); q.put(p, (q.w - p.w) / 2, h.h); q.stand(h, q.w / 2, h.h + 3); return q.trim()


# ------------------------------------------------------------------ Good Boy
@piece('wa_dogstone', (1, 1))
def _():
    v = Vox(2, 1, 26); v.ell(15, 8, 0, 13, 7, 4, ('soil', 3)); v.ell(15, 8, 0, 14, 7.6, 2.6, ('grass_meadow', 4)); v.box(7, 5, 0, 24, 9, 14, ('stone', 4)); v.ycyl(5, 9, 15.5, 14, 8.4, ('stone', 4)); p = done(v); x, y = spot(v, p, 15, 8, 14)
    p.put(asc("""
..kk.kk..
..kk.kk..
kk.....kk
kk.kkk.kk
..kkkkk..
.kkkkkkk.
.kkk.kkk.
""", {'k': 'stone:1'}), x - 4, y - 3); p.px([(x + 5, y + 9), (x + 6, y + 8), (x + 6, y + 9), (x + 6, y + 7)], 'leaf:3'); return p.trim()
@flat('wa_ball')
def _(): p = Pic(10, 10); p.mask(p.ell(5, 5, 3.6, 3.6), 'cloth_red:2'); p.mask(p.ell(4.4, 4.2, 2.6, 2.6), 'cloth_red:3'); p.px([(3, 3), (4, 3)], 'cloth_red:4'); p.px([(2, 6), (3, 6), (4, 6), (5, 6), (6, 6), (7, 6)], 'cloth_white:3'); p.edge('cloth_red:0'); return p.trim(False)
@flat('wa_bowl')
def _(): p = Pic(16, 11); p.mask(p.ell(8, 6.5, 6.4, 3.6), 'cloth_blue:2'); p.mask(p.ell(8, 5, 6.4, 3), 'cloth_blue:4'); p.mask(p.ell(8, 5.2, 4.8, 2), 'cloth_navy:1'); p.mask(p.ell(8, 5.6, 4, 1.4), 'water:5'); p.edge('cloth_navy:0'); return p.trim(False)
@flat('wa_dighole')
def _():
    """Where he used to dig: a hole, the earth he threw out behind him, and one bone he meant to come back for."""
    p = Pic(44, 24); p.mask(p.ell(31, 9, 9.4, 5.2), 'dirt:2'); p.mask(p.ell(30, 7.6, 7, 3.6), 'dirt:3'); p.mask(p.ell(28.6, 6.6, 3.6, 1.8), 'dirt:4'); p.px([(38, 4), (41, 8), (36, 14), (24, 3), (40, 12), (22, 16)], 'dirt:2'); p.px([(26, 9), (33, 11), (35, 8), (30, 12)], 'dirt:1')
    h = Pic(44, 24); h.mask(h.ell(14, 14, 10.6, 6), 'dirt:3'); h.mask(h.ell(14, 14.4, 9, 4.8), 'dirt:1'); h.mask(h.ell(14.4, 15.4, 7.2, 3.4), 'dirt:0'); h.edge('dirt:1'); p.put(h, 0, 0); b = Pic(44, 24); b.line([(9, 17), (18, 11)], 'fur_cream:4', w=2); [b.mask(b.ell(X, Y, 1.7, 1.5), 'fur_cream:4') for X, Y in ((8, 16), (9.4, 18.6), (17.4, 9.6), (19.4, 11.6))]; b.edge('ink:1'); p.put(b, 0, 0); return p.trim(False)
@flat('wa_sticks')
def _():
    p = Pic(30, 16); [p.line(q, 'bark:%d' % c, w=2) for q, c in ((((3, 11), (22, 8)), 3), (((5, 6), (26, 12)), 4), (((8, 13), (24, 4)), 2), (((17, 7), (20, 2)), 4))]; return p.edge('bark:0').trim(False)


# ------------------------------------------------------------------ Somebody's Hedge: a serpent clipped out of a hedge
def hedge(w, h, path, r, seed, n=None, extra=None):
    """A body of clipped leaves along a line: smooth, as shears leave it."""
    q = chaikin(path, 3, False); L = [0]
    for a, b in zip(q, q[1:]): L.append(L[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    n = n or int(L[-1] / 4.5); balls = []
    for i in range(n + 1):
        d = L[-1] * i / n; k = max(j for j in range(len(L)) if L[j] <= d + 1e-6); k = min(k, len(q) - 2); t = (d - L[k]) / max(1e-6, L[k + 1] - L[k]); rr_ = r(i / n) if callable(r) else r; balls.append((q[k][0] + (q[k + 1][0] - q[k][0]) * t, q[k][1] + (q[k + 1][1] - q[k][1]) * t, rr_, rr_ * .92))
    p = Pic(w, h); leafy(p, sorted(balls, key=lambda b: b[1] + (0 if b[2] else 0)), 'leaf', seed, rough=.10, grain=.13); return p
def blooms(p, pts, c='petal_white'):
    for x, y in pts: p.px([(x, y), (x + 1, y), (x, y + 1), (x + 1, y + 1)], (c, 3)); p.px([(x, y)], (c, 4)); p.px([(x + 1, y + 1)], (c, 1))
    return p
@piece('wa_topiary_head', (3, 1))
def _():
    p = hedge(76, 76, [(60, 74), (58, 60), (50, 48), (50, 34), (44, 22), (30, 20)], lambda t: 13 - 1.6 * math.sin(t * 3.1), 5)
    leafy(p, [(24, 21, 12, 9), (15, 24, 10, 7), (9, 26, 6, 5), (32, 14, 9, 7)], 'leaf', 6, rough=.10, grain=.13)      # the snout, looking left
    for x, y, a in ((33, 8, -.3), (41, 7, -.1), (49, 11, .25), (56, 19, .6), (60, 29, .8), (62, 40, .9)): q = Pic(76, 76); q.poly(turn([(-4, 4), (0, -8), (4, 4)], a, x, y), 'leaf:5'); q.poly(turn([(0, 4), (0, -8), (4, 4)], a, x, y), 'leaf:3'); q.edge('leaf:0'); p.im = q.put(p, 0, 0).im      # a crest down its neck
    p.mask(p.ell(24, 17, 3.6, 3.2), 'leaf:0'); p.mask(p.ell(24, 17, 2.6, 2.4), 'petal_yellow:3'); p.px([(23, 16), (23, 17), (23, 18)], 'ink:0'); p.px([(24, 15)], 'petal_yellow:4'); p.line([(4, 28), (12, 30), (22, 30), (28, 27)], 'leaf:0'); p.px([(7, 24), (8, 24)], 'leaf:0')
    p.line([(4, 29), (0, 33), (-1, 33)], 'petal_red:3'); p.line([(4, 29), (4, 35)], 'petal_red:3'); blooms(p, ((44, 40), (52, 52), (56, 64), (47, 28))); p.shade(60, 73.5, 14, 2.6); return p.trim()
@piece('wa_topiary_hump', None, legs=(-2, 2))
def _(): p = hedge(92, 70, [(14, 68), (12, 50), (20, 26), (46, 14), (72, 26), (80, 50), (78, 68)], 12, 8); blooms(p, ((20, 32), (34, 14), (50, 9), (66, 18), (77, 36), (12, 52))); p.shade(14, 67.5, 13, 2.6); p.shade(78, 67.5, 13, 2.6); return p.trim()
@piece('wa_topiary_hump2', None, legs=(-1, 1))
def _(): p = hedge(66, 50, [(12, 48), (11, 34), (18, 17), (33, 11), (48, 17), (55, 34), (54, 48)], 10, 9); blooms(p, ((16, 24), (32, 7), (48, 15), (55, 33))); p.shade(12, 47.5, 11, 2.4); p.shade(54, 47.5, 11, 2.4); return p.trim()
@piece('wa_topiary_tail', (1, 1))
def _(): p = hedge(44, 50, [(12, 48), (12, 36), (18, 26), (28, 20), (33, 10), (27, 5)], lambda t: 9.6 - 6.6 * t, 10, n=16); blooms(p, ((12, 34), (24, 20))); p.shade(12, 47.5, 10, 2.4); return p.trim()
@piece('wa_shears', (1, 1), solid=False)
def _():
    """A stepladder, shears hung on it, clippings about it."""
    p = Pic(44, 48); [p.line([(x, 44), (18 + (x - 18) * .3, 8)], 'wood:%d' % c, w=2) for x, c in ((33, 2), (27, 2))]; ladder(p, 6, 44, 13, 8, w=8); p.box(10, 5, 27, 8, 'wood:4'); p.box(10, 7, 27, 9, 'wood:2'); s = Pic(44, 48); s.line([(29, 17), (24, 32)], 'steel:4', w=2); s.line([(25, 17), (31, 32)], 'steel:3', w=2); s.line([(29, 12), (28, 17)], 'cloth_red:3', w=2); s.line([(25, 12), (26, 17)], 'cloth_red:2', w=2); s.edge('ink:1'); p.put(s, 0, 0); p.edge('wood:0')
    for x, y, k in ((4, 45, 3), (9, 46, 4), (22, 45, 3), (36, 44, 4), (40, 46, 3), (16, 46, 5)): p.px([(x, y), (x + 1, y), (x + 2, y), (x + 1, y - 1)], 'leaf:%d' % k)
    return p.trim()


# ------------------------------------------------------------------ the Sleeper
@piece('wa_sleeper', (5, 2))
def _():
    """A giant asleep with his face out of the turf, grass for hair, moss for a beard, a sapling growing over his ear."""
    ST, GR, MO = rr('stone_warm', 0, 5), rr('grass_meadow', 0, 7), rr('leaf_dark', 0, 6)
    def f(c):
        h = c.blob([(4, 74), (4, 50), (12, 28), (32, 10), (56, 5), (82, 11), (101, 29), (109, 52), (109, 74)], 3); c.paint(h, GR, steps=[2, 3, 4, 5, 6], flat=.4, k=1.2)
        for x, s in ((18, 1), (95, -1)): e = c.ell(x, 50, 9, 12); c.paint(e, ST, steps=[1, 2, 3], mix=0.); c.set(c.ell(x + s * 1, 51, 4, 6.6), 1, ST)
        fc = c.blob([(20, 74), (18, 48), (24, 30), (40, 22), (56, 20), (72, 22), (89, 30), (95, 48), (92, 74)], 3); c.paint(fc, ST, steps=[2, 3, 3, 4], flat=.5, k=1.2)
        fr = c.blob([(17, 44), (20, 28), (38, 17), (56, 14), (76, 17), (93, 28), (96, 44), (88, 36), (80, 27), (70, 32), (62, 24), (50, 31), (40, 25), (31, 33), (24, 33)], 2); c.paint(fr, GR, steps=[2, 3, 4, 5], mix=0., cast=True)      # hair over the forehead
        for x, s in ((38, 1), (75, -1)):
            c.paint(c.ell(x, 50, 11, 7), ST, steps=[2, 3, 4], mix=0., edge=False, cast=False); lid = c.limb([(x - 9, 50), (x - 4, 53), (x + 4, 53), (x + 9, 50)], [.9, 1.1, 1.1, .9]); c.set(lid, 0, ST); [c.set(c.cap((x + d * 4, 53), (x + d * 5.4, 56), .6), 0, ST) for d in (-1.6, -.6, .6, 1.6)]
            br = c.limb([(x - 11, 42 + (2 if s > 0 else 0)), (x, 38), (x + 11, 42 + (0 if s > 0 else 2))], [2.2, 3.4, 2.2]); c.paint(br, MO, steps=[2, 3, 4], mix=0.)
        n = c.blob([(50, 44), (57, 42), (63, 44), (67, 60), (62, 67), (51, 67), (46, 60)], 3); c.paint(n, ST, steps=[1, 3, 4, 5], mix=0., k=1.5); c.set(c.ell(51.5, 65, 1.8, 1.3), 0, ST); c.set(c.ell(61.5, 65, 1.8, 1.3), 0, ST); [c.paint(c.ell(x, 62, 7, 4.6), ST, steps=[3, 4], mix=0., edge=False, cast=False) for x in (32, 81)]
        b = c.blob([(12, 84), (17, 66), (26, 66), (38, 72), (50, 68), (56, 71), (63, 68), (75, 72), (87, 66), (96, 66), (102, 84), (84, 88), (70, 85), (57, 90), (44, 85), (30, 88)], 3); c.paint(b, MO, steps=[1, 2, 3, 4], mix=0., k=1.2); lf = TR.leaf_field(c.S, c.S, 4, (3, 2), 1400); c.step(b & (lf > .55), 1, MO); c.step(b & (lf < -.6), -1, MO); m = c.limb([(49, 77), (54, 80), (60, 80), (65, 77)], [.8, 1.0, 1.0, .8]); c.set(m, 0, MO)
    p = grown(114, 94, f); m = p.solid(); turf(p, m, seed=4, n=26, keep=lambda x, y: y < 40 or x < 16 or x > 98); t = tree(34, 40, [(17, 13, 10, 9), (11, 17, 6, 5), (23, 16, 6, 5), (16, 9, 6, 5)], 'leaf', 'bark', tw=3, top=18, seed=3); p2 = Pic(114, 112); p2.put(p, 0, 18); p2.put(t, 74, 4); turf(p2, p2.ell(91, 42, 9, 3), seed=5, n=4, flowers=None); h = beast('meadow_hopper', 9); p2.put(h, 20, 22 + 18 - h.height + 6)
    r = random.Random(2)
    for k in range(9): x = 10 + k * 12 + r.randrange(5); p2.px([(x, 107), (x + 1, 105), (x + 2, 107), (x + 1, 106), (x + 1, 107)], 'grass_meadow:%d' % (4 + k % 3))
    return p2.trim()
@piece('wa_toes', (3, 1))
def _():
    """And his toes, a long way off."""
    ST, GR = rr('stone_warm', 0, 5), rr('grass_meadow', 0, 7)
    def f(c):
        for x0, s in ((4, 1), (38, -1)):
            g = c.blob([(x0, 40), (x0 + 1, 24), (x0 + 8, 15), (x0 + 20, 14), (x0 + 28, 23), (x0 + 30, 40)], 3); c.paint(g, GR, steps=[2, 3, 4, 5], flat=.3)
            for k, (dx, r_, y) in enumerate(((23, 6.6, 15), (14.6, 4.9, 13), (8.6, 4.2, 16), (4, 3.6, 20)) if s > 0 else ((7, 6.6, 15), (15.6, 4.9, 13), (21.6, 4.2, 16), (26, 3.6, 20))): t = c.ell(x0 + dx, y, r_, r_ * 1.25); c.paint(t, ST, steps=[2, 3, 4, 5], mix=0.); c.set(c.ell(x0 + dx - .4, y - r_ * .55, r_ * .5, r_ * .42), 5, ST); c.step(c.ell(x0 + dx, y - r_ * .1, r_ * .5, .6), -1, ST)
            c.paint(c.blob([(x0 - 1, 40), (x0 + 1, 30), (x0 + 10, 25), (x0 + 20, 24), (x0 + 29, 30), (x0 + 31, 40)], 3), GR, steps=[3, 4, 5, 6], mix=0.)
    p = grown(74, 44, f); turf(p, p.solid(), seed=9, n=9, keep=lambda x, y: y > 26); return p.trim()
@flat('wa_blanket')
def _():
    """The rest of him, tucked in under the meadow: a turned-down edge of daisies, the shape of him, two long legs."""
    p = Pic(140, 142); x, y = p.grid(); c = x - 70; hw = 58 + np.sin(y * .09) * 2 + np.sin(y * .23 + 1) * .8 - np.clip((y - 112) / 5, 0, 9) ** 1.5; top = 4 + np.sin(x * .1) * 1.2; bot = 138 + np.sin(x * .19) * 1.2; lf = TR.leaf_field(140, 142, 8, (5, 2), 140 * 142 // 16); G = 'grass_meadow:%d'
    m = (np.abs(c) < hw) & (y > top) & (y < bot) & (np.abs(c) + np.clip(18 - y, 0, 99) * .5 < 62); p.mask(m, G % 4); body = np.cos(np.clip(c / 58, -1, 1) * 1.5 + .5) * .8 - .12; legs = body * 0
    for side in (-1, 1): legs = np.where(c * side > 0, np.cos((c - side * 27) / 27 * 1.45 + .55) * .75 - .12, legs)      # his legs: each lit along its left
    k = np.clip((y - 46 - np.abs(c) * .35) / 34, 0, 1); k = k * k * (3 - 2 * k); v = body * (1 - k) + legs * k + lf * .17
    p.mask(m & (v > .52), G % 5); p.mask(m & (v > .80), G % 6); p.mask(m & (v < .10), G % 3); p.mask(m & (v < -.16), G % 2)
    f = m & (y < 21 + np.sin(x * .12) * 1.4); p.mask(f, G % 6); p.mask(f & (lf > .35), G % 7); p.mask(f & (lf < -.5), G % 5); e = shift(~f, -1, 0) & f; p.mask(e, G % 2); p.mask(shift(e, 1, 0) & m, G % 1); p.mask(shift(shift(e, 1, 0), 1, 0) & m, G % 2)
    for k in range(9): X = 18 + k * 13; Y = 12 + (k % 2) * 2; p.px([(X, Y - 1), (X - 1, Y), (X + 1, Y), (X, Y + 1)], 'petal_white:4'); p.px([(X, Y)], 'petal_yellow:3'); p.px([(X, Y + 2), (X + 1, Y + 2)], G % 4)
    rim = m & (shift(~m, -1, 0) | shift(~m, 0, -1)); p.mask(rim, G % 1); rim2 = m & (shift(~m, 1, 0) | shift(~m, 0, 1)) & ~rim; p.mask(rim2, G % 7); return p.trim(False)
@flat('wa_rug_duchess')
def _():
    p = Pic(112, 50); x, y = p.grid()
    for x0, y0, x1, y1, c in ((3, 1, 109, 49, 'cloth_navy:1'), (4, 2, 108, 48, 'cloth_navy:2'), (6, 4, 106, 46, 'gold:3'), (7, 5, 105, 45, 'cloth_red:1'), (11, 8, 101, 42, 'gold:2'), (12, 9, 100, 41, 'cloth_navy:2')): p.box(x0, y0, x1, y1, c)
    for k in range(9): cx = 9 + k * 11.7; p.px([(cx, 6), (cx + 1, 6), (cx, 43), (cx + 1, 43)], 'gold:4')
    for k in range(5): cx = 24 + k * 16; m = np.abs(x - cx) / 7 + np.abs(y - 25) / 10; p.mask(m < 1, 'gold:2'); p.mask(m < .78, 'cloth_red:2'); p.mask(m < .4, 'gold:3'); p.mask(m < .2, 'cloth_navy:1')
    for yy in range(3, 48, 2): p.px([(1, yy), (2, yy), (109, yy), (110, yy)], 'cloth_white:2')
    return p.trim(False)
