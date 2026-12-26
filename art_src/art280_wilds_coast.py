"""1.18.0: the Saltwind Coast's small places: see art280_wilds_a.py."""
from art280_wilds_a import *
zone('coast')
D_, W_, L_, P_ = ('wood', 2), ('wood', 3), ('wood_light', 3), ('bark_pale', 3)
def turn(pts, a, cx, cy): c, s = math.cos(a), math.sin(a); return [(cx + x * c - y * s, cy + x * s + y * c) for x, y in pts]


# ------------------------------------------------------------------ the Bottle Post
def bottle(p, x, y, c='leaf', h=11, note=True, lean=0):
    """A corked bottle with a letter rolled up in it, its foot at y."""
    q = Pic(p.w, p.h); q.box(x, y - h + 4, x + 5, y, (c, 2)); q.box(x, y - h + 4, x + 1, y, (c, 4)); q.box(x + 1, y - h + 1, x + 4, y - h + 4, (c, 2)); q.box(x + 2, y - h, x + 3, y - h + 4, (c, 3))
    if note: q.box(x + 2, y - h + 6, x + 4, y - 1, 'ui_paper:3'); q.px([(x + 2, y - h + 7)], 'ui_paper:4'); q.px([(x + 2, y - h // 2 + 1), (x + 3, y - h // 2 + 1)], 'cloth_red:3')
    q.box(x + 1, y - h - 1, x + 4, y - h + 1, 'wood_light:3'); q.edge('ink:1'); return p.put(q, 0, 0)
@piece('wa_bottlepost', (5, 1), 'lantern', (15, 40), .5)
def _():
    """A counter built of driftwood, an old sail over it, and every message in a bottle that ever washed up here."""
    v = Vox(7, 1, 84); v.box(6, 3, 0, 106, 6, 66, ('bark_pale', 2), seam=('z', 9)); [v.box(x, 3, 0, x + 4, 8, 78, P_) for x in (4, 54, 104)]; [v.box(8, 6, z, 104, 11, z + 2, P_) for z in (26, 41, 56)]; v.box(4, 10, 0, 108, 15, 17, ('bark_pale', 2), seam=('x', 8)); v.box(2, 8, 17, 110, 16, 20, ('bark_pale', 4)); v.box(12, 14, 4, 26, 16, 14, ('cloth_red', 3)); v.box(14, 15, 9, 24, 17, 10, ('ink', 1), flat=True)
    p0 = done(v); p = Pic(p0.w, p0.h + 14); p.put(p0, 0, 14); r = random.Random(6); C_ = ('leaf', 'cloth_teal', 'leaf', 'cloth_blue', 'leaf_teal', 'cloth_yellow', 'leaf')
    for k, z in enumerate((28, 43, 58)):
        x0, y = spot(v, p0, 9, 9, z); y += 14; x = x0
        while x < 100:
            if r.random() < .14: x += 5; continue
            bottle(p, x, y + 1, r.choice(C_), 10 + r.randrange(3)); x += 7
    for x, c, h in ((34, 'leaf', 12), (43, 'cloth_blue', 11), (88, 'cloth_teal', 12)): bottle(p, x, spot(v, p0, 0, 12, 20)[1] + 14, c, h)
    x, y = spot(v, p0, 62, 14, 20); y += 14; q = Pic(p.w, p.h); q.poly([(x, y - 2), (x + 13, y - 3), (x + 14, y + 1), (x + 1, y + 2)], 'ui_paper:4'); q.line([(x + 2, y - 1), (x + 11, y - 2)], 'ui_paper:1'); q.line([(x + 3, y + 1), (x + 11, y)], 'ui_paper:1'); q.edge('ui_paper:0'); q.line([(x + 17, y + 1), (x + 21, y - 8)], 'cloth_white:4'); q.px([(x + 21, y - 9), (x + 22, y - 9), (x + 22, y - 10)], 'cloth_white:3'); q.mask(q.ell(x + 17, y, 2.4, 2), 'ink:2'); p.put(q, 0, 0)
    s = Pic(p.w, p.h); xx, yy = s.grid(); sag = 5 * np.sin((xx - 1) / (p.w - 2) * math.pi * 2) ** 2; top = 6 + sag * .5; low = 25 + sag + np.sin(xx * .5) * .8; m = (xx > 1) & (xx < p.w - 1) & (yy > top) & (yy < low); s.mask(m, 'cloth_white:3'); f = np.sin(xx * .21 + yy * .05); s.mask(m & (f > .35), 'cloth_white:4'); s.mask(m & (f < -.55), 'cloth_white:2'); s.mask(m & (yy > low - 2), 'cloth_white:1'); s.mask(m & (np.abs(np.mod(xx, 38) - 19) < .6), 'cloth_white:1')
    s.poly([(74, 14), (85, 13), (86, 23), (75, 24)], 'cloth_blue:4'); s.px([(75, 15), (78, 14), (81, 14), (84, 14), (85, 18), (85, 22), (81, 23), (77, 23), (75, 19)], 'cloth_blue:2'); s.edge('ink:1'); p.put(s, 0, 0)
    e = Pic(p.w, p.h); X = 45; e.box(X, 1, X + 24, 17, 'wood_light:3'); e.box(X, 1, X + 24, 3, 'wood_light:4'); e.box(X + 4, 5, X + 20, 14, 'ui_paper:4'); e.line([(X + 4, 5), (X + 12, 10), (X + 19, 5)], 'ui_paper:1'); e.box(X + 11, 9, X + 14, 12, 'cloth_red:3'); e.edge('ink:1'); p.put(e, 0, 0)
    l = Pic(p.w, p.h); l.box(13, 32, 18, 33, 'iron:3'); l.box(12, 35, 19, 43, 'light_warm:2'); l.box(12, 33, 19, 35, 'iron:4'); l.box(12, 43, 19, 45, 'iron:3'); l.edge('ink:1'); p.put(l, 0, 0); return p.trim()
@piece('wa_pelican', (1, 1))
def _():
    """The delivery bird, a mailbag round its neck, on its post."""
    b = Pic(0, 0, beast('harbor_pelican', 0)); p = Pic(b.w + 4, b.h + 20); v = Vox(1, 1, 18); v.cyl(8, 9, 3.4, 0, 16, ('bark_pale', 3)); v.cyl(8, 9, 3.4, 15, 16, ('bark_pale', 4)); v.cyl(8, 9, 3.7, 5, 7, ('straw', 3)); m = done(v); X = b.w * .46; p.put(m, X - m.w / 2 + 2, p.h - m.h); p.put(b, 2, p.h - 18 - b.h + 2); q = Pic(p.w, p.h); x, y = X - 3, p.h - 34; q.box(x, y, x + 10, y + 8, 'leather:3'); q.box(x, y, x + 10, y + 3, 'leather:4'); q.box(x + 4, y + 2, x + 6, y + 4, 'gold:4'); q.px([(x + 2, y - 1), (x + 3, y - 2)], 'ui_paper:4'); q.px([(x + 6, y - 1), (x + 7, y - 1), (x + 7, y - 2)], 'ui_paper:4'); q.line([(x, y + 1), (x + 4, y - 8), (x + 12, y - 10)], 'leather:2'); q.edge('leather:0'); p.put(q, 0, 0); return p.trim()


# ------------------------------------------------------------------ the Pool of Stars
def star(p, x, y, r, c, n=5, a0=-1.57, inner=.46, line=None):
    q = Pic(p.w, p.h); q.poly([(x + math.cos(a0 + k * math.pi / n) * (r if k % 2 == 0 else r * inner), y + math.sin(a0 + k * math.pi / n) * (r if k % 2 == 0 else r * inner)) for k in range(n * 2)], c)
    if line: q.edge(line)
    return p.put(q, 0, 0)
def rocks_round(p, cx, cy, rx, ry, seed, n=22, back=True, front=True, ramp='slate', size=5.5):
    """A rim of wet rocks, those at the back first."""
    r = random.Random(seed); L = []
    for k in range(n): a = k * 2 * math.pi / n + r.uniform(-.09, .09); L.append((cx + math.cos(a) * rx * r.uniform(.98, 1.05), cy + math.sin(a) * ry * r.uniform(.98, 1.07), size * r.uniform(.75, 1.25)))
    for x, y, s in sorted(L, key=lambda q: q[1]):
        if (y < cy and not back) or (y >= cy and not front): continue
        q = Pic(p.w, p.h); q.mask(q.ell(x, y, s, s * .78), (ramp, 2)); q.mask(q.ell(x - s * .15, y - s * .2, s * .76, s * .5), (ramp, 3)); q.mask(q.ell(x - s * .3, y - s * .36, s * .42, s * .24), (ramp, 4)); q.edge('ink:1')
        if r.random() < .4: q.px([(x + s * .2, y + s * .3), (x + s * .5, y + s * .2)], 'grass_swamp:4')
        p.put(q, 0, 0)
    return p
@piece('wa_starpool', (7, 3), 'crystal', (62, 38), 1.5, lies=True)
def _():
    """A pool the tide left. The sea stars in it have arranged themselves, and after dark they shine."""
    p = Pic(126, 80); x, y = p.grid(); d = np.hypot((x - 63) / 54, (y - 40) / 31) + np.sin(np.arctan2(y - 40, x - 63) * 5 + 1) * .03; p.mask(d < 1.06, 'sand:3'); p.mask(d < 1, 'water:2'); p.mask(d < .9, 'water:1'); p.mask(d < .72, 'cloth_navy:1'); p.mask(d < .5, 'cloth_navy:0'); lf = TR.leaf_field(126, 80, 3, (7, 1), 500); p.mask((d < .95) & (d > .5) & (lf > .72), 'water:3')
    C1 = ((30, 32), (41, 24), (52, 30), (64, 25), (76, 33), (72, 45), (86, 50), (97, 40)); C2 = ((38, 50), (50, 57), (62, 52)); C3 = ((88, 24), (98, 28))
    for L in (C1, C2, C3):
        for a, b in zip(L, L[1:]): n = int(math.dist(a, b) / 3); p.px([(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(1, n)], 'magic_blue:3')
    r = random.Random(9); [p.px([(X, Y)], r.choice(('foam:2', 'magic_blue:4', 'ice:4'))) for X, Y in ((r.randrange(18, 108), r.randrange(16, 64)) for _k in range(70)) if d[Y, X] < .82]
    for k, (X, Y) in enumerate(C1 + C2 + C3): c = ('magic_gold:4', 'magic_teal:4', 'magic_pink:4')[k % 3]; star(p, X, Y, (5.2, 3.8, 4.4)[k % 3], (c[:-2], 2), line=(c[:-2], 0)); star(p, X, Y, (2.8, 2.0, 2.4)[k % 3], c)
    rocks_round(p, 63, 40, 55, 32, 4, 26); q = Pic(126, 80); star(q, 24, 14, 6, 'cloth_orange:3', a0=-1.2, line='rust:0'); star(q, 104, 64, 5.4, 'petal_red:3', a0=-.8, line='petal_red:0'); q.px([(24, 14), (23, 12), (26, 15)], 'cloth_orange:4'); q.px([(104, 64), (103, 62)], 'petal_red:4'); p.put(q, 0, 0); return p.trim()


# ------------------------------------------------------------------ King Pinch's Castle
@piece('wa_sandcastle', (5, 2))
def _():
    """A sandcastle as tall as you are. The king is a crab."""
    S_ = ('sand', 5); v = Vox(7, 2, 78)
    def tower(x, y, r, h, seed): 
        v.cyl(x, y, r + 1.4, 0, 5, S_); v.cyl(x, y, r, 0, h, S_); v.cyl(x, y, r + 1.4, h - 6, h, ('sand', 6))
        for k in range(8): a = k * math.pi / 4 + .2; v.box(x + math.cos(a) * r - 1.4, y + math.sin(a) * r - 1.4, h, x + math.cos(a) * r + 1.6, y + math.sin(a) * r + 1.6, h + 3, ('sand', 6))
    tower(40, 8, 9, 44, 1); tower(72, 8, 9, 44, 2); v.box(14, 8, 0, 98, 24, 22, S_); [v.box(x, 21, 22, x + 5, 24, 26, ('sand', 6)) for x in range(24, 92, 9)]; v.box(40, 4, 22, 72, 18, 36, S_); [v.box(x, 15, 36, x + 4, 18, 40, ('sand', 6)) for x in range(42, 71, 8)]
    v.cyl(56, 9, 11, 30, 56, S_); v.cyl(56, 9, 12.4, 50, 56, ('sand', 6)); tower(15, 20, 9, 34, 3); tower(97, 20, 9, 34, 4); v.box(46, 23, 0, 66, 26, 19, S_); p = done(v, shadow=False); x, y = spot(v, p, 56, 25, 0); g = Pic(p.w, p.h); g.box(x - 6, y - 10, x + 7, y + 1, 'soil:1'); g.mask(g.ell(x + .5, y - 10, 6.5, 5), 'soil:1'); g.box(x - 5, y - 9, x + 6, y + 1, 'soil:0'); [g.box(x - 4 + k * 3, y - 13, x - 3 + k * 3, y + 1, 'bark_pale:4') for k in range(4)]; p.put(g, 0, 0)
    a = np.array(p.im); lf = TR.leaf_field(p.w, p.h, 5, (2, 1), p.w * p.h // 5); st = {col(('sand', i)): i for i in range(len(RAMPS['sand']))}
    for yy, xx in zip(*np.nonzero((np.abs(lf) > .82) & (a[..., 3] > 200))):                                                              # it is sand: grains lighter and darker
        i = st.get(tuple(int(q) for q in a[yy, xx, :3]))
        if i and 1 < i < 7: a[yy, xx, :3] = col(('sand', i + (1 if lf[yy, xx] > 0 else -1)))
    p.im = Image.fromarray(a)
    for X, Y, z in ((28, 24, 12), (38, 24, 14), (74, 24, 14), (84, 24, 12), (50, 24, 25), (62, 24, 25)): x, y = spot(v, p, X, Y - 1, z); q = Pic(p.w, p.h); q.mask(q.ell(x, y, 2.6, 2.4), ('petal_white:4', 'cloth_pink:4')[(X // 2) % 2]); q.px([(x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)], 'cloth_pink:2'); q.edge('rust:1'); p.put(q, 0, 0)
    for X, z in ((15, 22), (97, 22), (56, 42)): x, y = spot(v, p, X, 27 if X != 56 else 19, z); p.box(x - 1, y - 3, x + 2, y + 2, 'soil:1')
    out = Pic(p.w, p.h + 24); out.put(p, 0, 24)
    for X, Y, z, c in ((40, 8, 47, 'cloth_blue'), (72, 8, 47, 'cloth_blue'), (15, 20, 37, 'cloth_red'), (97, 20, 37, 'cloth_red')): x, y = spot(v, p, X, Y, z); y += 24; f = Pic(out.w, out.h); f.box(x, y - 16, x + 1, y, 'wood:3'); f.poly([(x + 1, y - 16), (x + 11, y - 13), (x + 1, y - 9)], (c, 3)); f.poly([(x + 1, y - 13), (x + 10, y - 13), (x + 1, y - 9)], (c, 2)); f.edge('ink:1'); out.put(f, 0, 0)
    k = Pic(0, 0, beast('tide_crab', 0)); x, y = spot(v, p, 56, 9, 56); y += 24; out.put(k, x - k.w / 2 + 1, y - k.h + 6); cr = asc("y..y..y\nyy.y.yy\nyyyyyyy\nyryyyry", {'y': 'gold:4', 'r': 'petal_red:3'}, 'gold:0'); out.put(cr, x - 4, y - k.h + 9)
    out.shade(57, out.h - 3, 52, 3); return out.trim()
@piece('wa_crabguard', (1, 1), solid=False)
def _():
    """One of the guard, with a toothpick."""
    p = Pic(24, 26); q = asc("""
rr......rr
.r.w..w.r.
.rr#rr#rr.
..rrrrrr..
.rrRRRRrr.
r.rrrrrr.r
.r.r..r.r.
""", {'r': 'rust:2', 'R': 'rust:3', 'w': 'cloth_white:4'}, 'rust:0'); p.put(q, 5, 14); s = Pic(24, 26); s.box(4, 3, 5, 22, 'wood_light:4'); s.px([(4, 2)], 'steel:4'); s.edge('wood:0'); p.put(s, 0, 0); return p.trim()
@flat('wa_moat')
def _():
    p = Pic(150, 62); x, y = p.grid(); d = np.hypot((x - 75) / 71, (y - 28) / 28) + np.sin(np.arctan2(y - 28, x - 75) * 9) * .012; m = (d < 1) & (d > .80) & ~((np.abs(x - 75) < 9) & (y > 28)); p.mask((d < 1.05) & (d > .75), 'sand:4'); p.mask(m, 'water_teal:4'); p.mask(m & (d > .955), 'water_teal:3'); p.mask(m & (d < .83), 'foam:0'); p.mask(m & (np.sin(x * .4 + y * .8) > .8) & (d < .94), 'water_teal:6'); p.box(66, 38, 85, 62, 'sand:4'); [p.box(67, yy, 84, yy + 3, 'bark_pale:%d' % (3 + k % 2)) or p.box(67, yy + 2, 84, yy + 3, 'bark_pale:1') for k, yy in enumerate(range(45, 58, 3))]; return p.trim(False)
@piece('wa_bucket', (1, 1), solid=False)
def _():
    v = Vox(2, 1, 20); v.cyl(9, 9, 5, 0, 10, ('cloth_red', 3), taper=-.25); v.cyl(9, 9, 5.4, 9, 10, ('cloth_red', 4)); v.cyl(9, 9, 4.2, 9, 11, ('sand', 5)); v.box(8, 13, 4, 11, 15, 7, ('cloth_yellow', 4)); p = done(v); q = Pic(p.w + 2, p.h + 6); q.put(p, 0, 6); s = Pic(q.w, q.h); y = q.h; s.line([(25, y - 4), (20, y - 18)], 'cloth_blue:3', w=2); s.poly([(16, y - 18), (24, y - 19), (24, y - 25), (17, y - 25)], 'cloth_blue:3') if False else s.box(17, y - 21, 24, y - 18, 'cloth_blue:4'); s.poly([(21, y - 3), (28, y - 3), (28, y - 8), (25, y - 10), (22, y - 8)], 'cloth_blue:3'); s.edge('cloth_blue:0'); q.put(s, 0, 0); return q.trim()


# ------------------------------------------------------------------ the Keel House
@piece('wa_keelhouse', (5, 2), 'window', (56, 76), 1.4)
def _():
    """A fishing boat turned over on low walls: keel for a ridge, portholes for windows, a stovepipe."""
    p = Pic(124, 104); v = Vox(6, 2, 34); v.box(8, 8, 0, 88, 27, 30, ('bark_pale', 3), seam=('z', 6)); r = random.Random(2)
    for z in range(0, 30, 6):
        x = 8 + r.randrange(6, 16)
        while x < 86: v.box(x, 26, z, x + 1, 27, z + 5, ('bark_pale', 1)); x += r.randrange(12, 22)
    v.box(39, 25, 0, 57, 29, 27, D_); v.box(41, 28, 0, 55, 30, 24, ('cloth_blue', 3), seam=('x', 5)); v.ycyl(29, 31, 48, 16, 4, D_); v.ycyl(30, 32, 48, 16, 2.9, ('light_warm', 2), glow=True); v.box(52, 30, 8, 54, 31, 10, ('brass', 4)); v.box(37, 27, 0, 59, 32, 2, ('stone', 3))
    for x in (21, 74): v.ycyl(25, 29, x, 15, 6.4, ('brass', 3)); v.ycyl(27, 30, x, 15, 4.8, ('light_warm', 2), glow=True); v.box(x - 5, 29, 15, x + 5, 30, 16, ('brass', 2), flat=True); v.box(x, 29, 10, x + 1, 30, 20, ('brass', 2), flat=True)
    w = done(v, shadow=False); p.put(w, 13, 103 - w.h); h = Pic(124, 104); x, y = h.grid()                                                 # the hull, upside down
    prof = lambda t: 53 - 43 * np.clip(1 - np.abs((t - 60) / 58) ** 2.3, 0, 1) ** .62; top = prof(x) ; low = 57 + 6 * ((x - 62) / 60) ** 2 * np.sign(1) - 2; m = (x > 2) & (x < 121) & (y > top) & (y < low); h.mask(m, 'cloth_blue:2'); k = (y - top) / np.maximum(low - top, 1); s_ = np.floor(k * 6)
    for i, c in enumerate(('cloth_blue:4', 'cloth_blue:3', 'cloth_blue:3', 'cloth_white:3', 'cloth_white:2', 'rust:1')): h.mask(m & (s_ == i), c)
    h.mask(m & (np.mod(k * 6, 1) < .16) & (s_ > 0), 'ink:2'); h.mask(m & (np.mod(k * 6, 1) >= .16) & (np.mod(k * 6, 1) < .34) & (s_ < 3) & (x < 70), 'cloth_blue:4'); h.mask(m & (x > 96) & (s_ < 3), 'cloth_blue:1'); h.mask(m & (x > 96) & (s_ >= 3) & (s_ < 5), 'cloth_white:1'); [h.mask(m & (np.mod(x + i * 23, 40) < 1) & (s_ == i), 'ink:2') for i in range(6)]
    h.poly([(26, 18), (38, 13), (40, 22), (28, 26)], 'wood_light:3'); h.px([(28, 19), (37, 15), (38, 20), (30, 24)], 'iron:3'); h.edge('ink:1'); p.put(h, 0, 0); q = Pic(124, 104); q.line([(12, 34), (18, 20), (34, 11), (60, 7), (86, 10), (104, 19), (112, 32)], 'wood:3', w=3); q.line([(12, 34), (18, 20), (34, 11), (60, 7), (86, 10)], 'wood:4'); q.edge('ink:1'); p.put(q, 0, 0)
    c = Pic(124, 104); c.box(88, 1, 93, 16, 'iron:3'); c.box(88, 1, 89, 16, 'iron:4'); c.box(86, 1, 95, 4, 'iron:2'); c.edge('ink:1'); p.put(c, 0, 0); n = Pic(124, 104)                                    # a net over the bow to dry, floats on it
    for i in range(7): n.line([(2 + i * 4, 42 - i * 3), (6 + i * 4.4, 66 - i)], 'straw:2'); n.line([(3 + i * 1.0, 44 + i * 4), (28 + i * 1.2, 26 + i * 6)], 'straw:2')
    a = np.array(n.im); a[~(p.solid() | (np.array(n.im)[..., 3] > 0) & (y > 52))] = 0; n.im = Image.fromarray(a); p.put(n, 0, 0); [p.put(Pic(10, 10).mask(Pic(10, 10).ell(5, 5, 2.6, 2.6), c_).edge('ink:1'), X - 5, Y - 5) for X, Y, c_ in ((8, 65, 'cloth_red:3'), (18, 65, 'cloth_yellow:3'), (29, 62, 'cloth_red:3'))]
    p.shade(61, 101, 46, 3); return p.trim()
@piece('wa_lobsterpots', (1, 1))
def _():
    v = Vox(2, 1, 30)
    for x0, y0, z0 in ((1, 4, 0), (13, 5, 9)) if False else ((3, 4, 0), (6, 4, 11)):
        v.box(x0, y0, z0, x0 + 20, y0 + 10, z0 + 2, D_); v.xcyl(x0, x0 + 20, y0 + 5, z0 + 3, 6, ('straw', 2)); v.cut(x0, y0 - 2, z0 - 9, x0 + 20, y0 + 12, z0); [v.xcyl(x, x + 2, y0 + 5, z0 + 3, 6.6, L_) for x in (x0, x0 + 9, x0 + 18)]; v.cut(x0, y0 - 2, z0 - 9, x0 + 20, y0 + 12, z0 if z0 else 0)
    p = done(v); x, y = spot(v, p, 12, 12, 5); p.px([(x + k * 3, y - j * 3 + (k % 2)) for k in range(-1, 3) for j in range(2)], 'ink:2'); p.px([(x + 2, y - 11), (x + 5, y - 13)], 'ink:2'); return p.trim()
@piece('wa_boatgarden', (3, 1))
def _():
    """A leaky rowboat, full of cabbages."""
    p = Pic(70, 42); q = Pic(70, 42); q.poly(chaikin([(2, 16), (14, 21), (35, 23), (56, 21), (68, 14), (62, 30), (50, 38), (20, 38), (8, 30)], 2), 'cloth_red:2'); x, y = q.grid(); m = q.solid(); q.mask(m & (y < 27), 'cloth_red:3'); q.mask(m & (y > 33), 'cloth_red:1'); q.mask(m & (np.abs(y - 28 + ((x - 35) / 34) ** 2 * 6) < .6), 'cloth_red:0'); q.edge('ink:1')
    t = Pic(70, 42); t.poly(chaikin([(2, 15), (14, 10), (36, 9), (56, 10), (68, 13), (56, 21), (35, 23), (14, 21)], 2), 'wood:3'); t.poly(chaikin([(7, 15), (16, 12), (36, 11), (54, 12), (63, 14), (54, 19), (35, 21), (16, 19)], 2), 'soil:1'); t.edge('ink:1'); p.put(q, 0, 0); p.put(t, 0, 0)
    for X, Y, c in ((15, 13, 'leaf'), (26, 15, 'leaf_teal'), (37, 14, 'leaf'), (48, 14, 'leaf_teal'), (57, 13, 'leaf'), (20, 17, 'leaf_teal'), (32, 18, 'leaf'), (43, 18, 'leaf')): h = Pic(70, 42); h.mask(h.ell(X, Y - 2, 5, 4.4), (c, 2)); h.mask(h.ell(X - .6, Y - 3, 3.6, 2.8), (c, 3)); h.mask(h.ell(X - .4, Y - 3.2, 1.8, 1.4), (c, 4)); h.edge((c, 0)); p.put(h, 0, 0)
    p.shade(35, 38, 24, 2.6); return p.trim()


# ------------------------------------------------------------------ the Tourist
@piece('wa_tourist', (1, 1))
def _():
    """A deck chair, and in it a diving suit full of sea water with a fish in the helmet, having a lovely time."""
    p = Pic(58, 76); f = Pic(58, 76); [f.line(q, 'wood_light:%d' % c, w=3) for q, c in ((((11, 18), (7, 68)), 3), (((45, 18), (49, 68)), 3))]; f.box(10, 16, 48, 19, 'wood_light:4'); f.edge('wood:0'); p.put(f, 0, 0); c = Pic(58, 76)
    for k in range(7): c.poly([(13 + k * 4.6, 19), (17.6 + k * 4.6, 19), (18 + k * 4.8 - 1.2, 60), (13.4 + k * 4.8 - 1.2, 60)], 'cloth_red:3' if k % 2 == 0 else 'cloth_white:4')
    c.edge('ink:1'); p.put(c, 0, 0); s = Pic(58, 76); K = 'fur_cream'
    s.poly(chaikin([(18, 34), (40, 34), (43, 44), (41, 58), (17, 58), (15, 44)], 2), (K, 2)); s.poly(chaikin([(18, 34), (25, 34), (24, 58), (17, 58), (15, 44)], 2), (K, 3)); s.poly([(36, 36), (41, 36), (42, 57), (37, 57)], (K, 1)); s.box(16, 53, 43, 56, 'leather:2'); s.box(27, 52, 32, 57, 'brass:4'); s.edge('ink:1'); p.put(s, 0, 0)
    for sx in (-1, 1):                                                    # arms along the arms of the chair, knees up, lead boots
        a = Pic(58, 76); X = 29 + sx * 13; a.line([(X - 2, 36), (X + sx * 5 - 2, 45), (X + sx * 8 - 2, 49)], (K, 2), w=6); a.line([(X - 2, 36), (X + sx * 5 - 2, 45), (X + sx * 8 - 2, 49)], (K, 3 if sx < 0 else 2), w=2); a.mask(a.ell(X + sx * 9, 52, 3.6, 3), 'leather:3'); a.edge('ink:1'); r = Pic(58, 76); r.box(min(X + sx * 5, X + sx * 15), 54, max(X + sx * 5, X + sx * 15), 57, 'wood_light:4'); r.edge('wood:0'); p.put(r, 0, 0); p.put(a, 0, 0)
        l = Pic(58, 76); X = 29 + sx * 6.4; l.mask(l.ell(X, 58, 5.6, 5), (K, 3 if sx < 0 else 2)); l.box(X - 4, 58, X + 4, 68, (K, 2)); l.box(X - 4, 58, X - 1, 68, (K, 3)); l.poly([(X - 5, 67), (X + 5, 67), (X + 6, 73), (X - 6, 73)], 'iron:3'); l.box(X - 5, 67, X + 5, 69, 'iron:5'); l.edge('ink:1'); p.put(l, 0, 0)
    h = Pic(58, 76); x, y = h.grid(); h.poly([(15, 32), (43, 32), (45, 39), (38, 42), (20, 42), (13, 39)], 'brass:3'); h.line([(15, 32), (43, 32)], 'brass:5'); [h.px([(X, 38), (X, 37)], 'brass:1') for X in (17, 23, 29, 35, 41)]; d = np.hypot((x - 29) / 14, (y - 21) / 13.6); h.mask(d < 1, 'brass:3'); h.mask((d < 1) & (x + y < 41), 'brass:4'); h.mask((d < 1) & (x + y > 60), 'brass:2'); w = np.hypot(x - 29, y - 21); h.mask(w < 9.6, 'brass:1'); g = w < 8.4; h.mask(g, 'water_teal:5'); h.mask(g & (y > 25), 'water_teal:4'); h.mask(g & (y < 15.4), 'water_teal:7'); [h.px([(29 + math.cos(k * math.pi / 4) * 9, 21 + math.sin(k * math.pi / 4) * 9)], 'brass:5') for k in range(8)]; h.edge('ink:1')
    q = asc("""
......oo.....
o....oooooo..
oo..ooooowwo.
oooooowoo#woo
oooooowoowwoo
oo..oooooooo.
o....ooooo...
......oo.....
""", {'o': 'cloth_orange:3', 'w': 'cloth_white:4', '#': 'ink:0'}); fq = Pic(58, 76); fq.put(q, 23, 17); a2 = np.array(fq.im); a2[~g] = 0; fq.im = Image.fromarray(a2); h.put(fq, 0, 0); h.px([(34, 15), (33, 13), (24, 27)], 'foam:2'); h.px([(24, 15), (23, 16), (23, 17)], 'foam:1'); p.put(h, 0, 0)
    t = Pic(58, 76); t.mask(t.ell(27, 9, 15, 3.4), 'straw:3'); t.mask(t.ell(27, 8, 15, 2.4), 'straw:4'); t.mask(t.ell(27, 5.6, 8, 4.6), 'straw:4'); t.box(19, 6, 35, 8, 'cloth_blue:3'); t.edge('ink:1'); p.put(t, 0, 0); p.shade(29, 73, 24, 2.6); return p.trim()
@piece('wa_parasol', (1, 1), solid=False)
def _():
    p = Pic(70, 76); p.box(34, 14, 37, 72, 'wood_light:3'); p.box(34, 14, 35, 72, 'wood_light:4'); p.edge('wood:0'); q = Pic(70, 76); x, y = q.grid(); m = (((x - 35) / 33) ** 2 + ((y - 24) / 21) ** 2 < 1) & (y < 24 + 3 * np.cos((x - 35) / 33 * math.pi * 3.5)); u = np.arcsin(np.clip((x - 35) / 33 / np.sqrt(np.clip(1 - ((y - 24) / 21) ** 2, .05, 1)), -1, 1)); k = np.floor((u + 1.5708) / math.pi * 7); q.mask(m & (np.mod(k, 2) == 0), 'cloth_yellow:3'); q.mask(m & (np.mod(k, 2) == 1), 'cloth_white:4'); q.mask(m & (np.mod(k, 2) == 0) & (x + y * 1.4 < 42), 'cloth_yellow:4'); q.mask(m & (np.mod(k, 2) == 0) & (x > 50), 'cloth_yellow:2'); q.mask(m & (np.mod(k, 2) == 1) & (x > 48), 'cloth_white:2'); q.box(34, 1, 37, 4, 'wood_light:4'); q.edge('ink:1'); p.put(q, 0, 0); p.shade(35, 72, 5, 1.8); return p.trim()
@piece('wa_suitcase', (1, 1), solid=False)
def _():
    """A traveler's case, stickers on it: a palm, an anchor, a snowflake, a mushroom."""
    v = Vox(2, 1, 22); v.box(4, 5, 0, 28, 13, 15, ('leather', 3)); v.box(3, 4, 6, 29, 14, 8, ('leather', 1)); v.box(12, 8, 15, 20, 10, 18, ('leather', 2)); v.box(14, 8, 15, 18, 10, 16, ('leather', 3)) if False else None; p = done(v); x, y = spot(v, p, 5, 12, 14)
    for dx, dy, c, m in ((1, 1, 'cloth_yellow:4', 'leaf:2'), (8, 9, 'cloth_white:4', 'cloth_navy:2'), (15, 2, 'cloth_blue:4', 'cloth_white:4'), (17, 10, 'cloth_white:4', 'petal_red:2')): q = Pic(p.w, p.h); q.box(x + dx, y + dy, x + dx + 5, y + dy + 4, c); q.px([(x + dx + 2, y + dy + 1), (x + dx + 1, y + dy + 2), (x + dx + 2, y + dy + 2), (x + dx + 3, y + dy + 2)], m); p.put(q, 0, 0)
    return p.trim()
@piece('wa_drink', (1, 1), solid=False)
def _():
    """A coconut with a straw and a paper umbrella, on a small table."""
    p = Pic(28, 40); p.box(13, 26, 16, 36, 'wood:3'); p.box(9, 35, 20, 37, 'wood:2'); p.mask(p.ell(14.5, 25, 11, 3.6), 'wood:3'); p.mask(p.ell(14.5, 24, 11, 3), 'wood_light:3'); p.edge('wood:0'); q = Pic(28, 40); q.mask(q.ell(13, 18, 6.4, 6), 'bark:3'); q.mask(q.ell(11.6, 17, 4, 3.6), 'bark:4'); q.mask(q.ell(13, 13.6, 5, 1.8), 'cloth_white:4'); q.edge('bark:0'); p.put(q, 0, 0); q = Pic(28, 40); q.line([(15, 13), (18, 4)], 'cloth_red:3'); q.edge('cloth_red:0') if False else None; p.put(q, 0, 0); q = Pic(28, 40); q.line([(11, 13), (8, 6)], 'wood:3'); q.poly([(1, 8), (6, 1), (14, 5)], 'cloth_pink:3'); q.poly([(6, 1), (14, 5), (8, 6)], 'cloth_pink:4'); q.edge('cloth_pink:0'); p.put(q, 0, 0); p.shade(14.5, 37, 6, 1.6); return p.trim()
@flat('wa_beachtowel')
def _():
    p = Pic(58, 28); p.poly([(8, 2), (56, 2), (50, 25), (2, 25)], 'cloth_teal:3')
    for k in range(5): t = k / 5 + .07; p.poly([(8 - 6 * t, 2 + 23 * t), (56 - 6 * t, 2 + 23 * t), (56 - 6 * (t + .08), 2 + 23 * (t + .08)), (8 - 6 * (t + .08), 2 + 23 * (t + .08))], 'cloth_white:4' if k % 2 else 'cloth_yellow:3')
    p.edge('cloth_teal:0'); return p.trim(False)


# ------------------------------------------------------------------ Little Harbor
@piece('wa_littleharbor', (7, 3), 'lamp', (106, 14), .75, sunk=True)
def _():
    """A harbor for boats as long as your hand: piers, a breakwater, a street of houses on the rocks, a lighthouse that works."""
    class S(Pic):
        def poly(s, pts, c, k=0): return Pic.poly(s, [(a + 6, b) for a, b in pts], c, k)
        def box(s, x0, y0, x1, y1, c, k=0): return Pic.box(s, x0 + 6, y0, x1 + 6, y1, c, k)
        def px(s, pts, c, k=0): return Pic.px(s, [(a + 6, b) for a, b in pts], c, k)
        def ell(s, cx, cy, rx, ry): return Pic.ell(s, cx + 6, cy, rx, ry)
    p = Pic(144, 101); x, y = p.grid(); x = x - 6; cy = 60; d = np.hypot((x - 66) / 60, (y - cy) / 32) + np.sin(np.arctan2(y - cy, x - 66) * 5) * .03; p.mask(d < 1.04, 'sand:3'); p.mask(d < 1, 'water_teal:3'); p.mask(d < .86, 'water_teal:4'); lf = TR.leaf_field(144, 101, 5, (8, 1), 760); p.mask((d < .97) & (lf > .66), 'water_teal:6'); p.mask((d < .97) & (lf < -.8), 'water_teal:2'); p.mask((d < 1) & (d > .955), 'foam:0'); rocks_round(p, 72, cy, 61, 33, 7, 28, front=False, ramp='stone_warm', size=7)
    q = S(144, 101); q.poly(chaikin([(14, 40), (24, 28), (44, 23), (70, 22), (92, 24), (110, 30), (120, 42), (104, 42), (84, 37), (60, 36), (36, 38), (24, 46)], 2), 'stone_warm:3'); m = q.solid(); q.mask(m & (y < 27), 'stone_warm:4'); q.mask(m & (y > 36), 'stone_warm:2'); q.edge('ink:1'); p.put(q, 0, 0)      # the quay
    def house(X, foot, w, h, wall, roof): k = S(144, 101); k.box(X, foot - h, X + w, foot, (wall, 3)); k.box(X, foot - h, X + 1, foot, (wall, 4)); k.poly([(X - 1, foot - h), (X + w / 2, foot - h - w * .55), (X + w, foot - h)], (roof, 3)); k.poly([(X + w / 2, foot - h), (X + w / 2, foot - h - w * .55), (X + w, foot - h)], (roof, 2)); k.box(X + w // 2 - 1, foot - 4, X + w // 2 + 1, foot, 'ink:2'); k.px([(X + 2, foot - h + 2), (X + w - 3, foot - h + 2)], 'light_warm:2'); k.edge('ink:1'); p.put(k, 0, 0)
    for a in ((26, 33, 9, 7, 'cloth_white', 'cloth_red'), (37, 30, 8, 9, 'cloth_yellow', 'cloth_navy'), (47, 29, 10, 7, 'cloth_blue', 'cloth_brown'), (59, 28, 8, 10, 'cloth_pink', 'cloth_navy'), (69, 29, 10, 7, 'cloth_white', 'cloth_green'), (81, 31, 9, 8, 'cloth_orange', 'cloth_brown')): house(*a)
    l = S(144, 101); l.poly([(100, 34), (102, 14), (108, 14), (110, 34)], 'cloth_white:4'); l.poly([(106, 34), (106, 14), (108, 14), (110, 34)], 'cloth_white:2'); [l.poly([(100.6 - .0 + k * .5, 30 - k * 8), (109.4 - k * .5, 30 - k * 8), (109 - k * .5, 26 - k * 8), (101 + k * .5, 26 - k * 8)], 'cloth_red:3') for k in range(2)]; l.box(101, 12, 109, 14, 'iron:3'); l.box(102, 7, 108, 12, 'light_warm:2'); l.poly([(101, 7), (105, 2), (109, 7)], 'cloth_red:2'); l.box(104, 30, 106, 34, 'ink:2'); l.edge('ink:1'); p.put(l, 0, 0)
    for X, Y0, Y1 in ((40, 38, 58), (72, 37, 62)): k = S(144, 101); k.box(X, Y0, X + 6, Y1, 'wood_light:3'); [k.box(X, yy, X + 6, yy + 1, 'wood:2') for yy in range(Y0 + 2, Y1, 3)]; [k.box(X + dx, yy, X + dx + 1, yy + 4, 'wood:1') for yy in (Y0 + 8, Y1 - 3) for dx in (-1, 6)]; k.edge('wood:0'); p.put(k, 0, 0)
    def boat(X, Y, hull, sail, w=13): k = S(144, 101); k.poly([(X, Y), (X + w, Y), (X + w - 3, Y + 4), (X + 2, Y + 4)], (hull, 3)); k.line([(X, Y), (X + w - 1, Y)], (hull, 4)); k.box(X + w // 2, Y - 11, X + w // 2 + 1, Y, 'wood:2'); k.poly([(X + w // 2 + 1, Y - 11), (X + w - 1, Y - 2), (X + w // 2 + 1, Y - 2)], (sail, 4)); k.poly([(X + w // 2 - 1, Y - 9), (X + 1, Y - 2), (X + w // 2 - 1, Y - 2)], (sail, 3)); k.edge('ink:1'); p.put(k, 0, 0); p.px([(X + 4, Y + 5), (X + 5, Y + 6), (X + w + 7, Y + 5), (X + 9, Y + 6), (X + 10, Y + 6)], 'foam:1')
    for a in ((22, 56, 'cloth_red', 'cloth_white'), (50, 54, 'cloth_blue', 'cloth_white'), (82, 58, 'cloth_green', 'cloth_yellow'), (56, 76, 'cloth_yellow', 'cloth_red'), (96, 72, 'cloth_white', 'cloth_teal')): boat(*a)
    b = S(144, 101); [b.mask(b.ell(X, Y, 3.6, 2.8), 'stone_warm:3') or b.mask(b.ell(X - .6, Y - .8, 2.2, 1.3), 'stone_warm:4') for X, Y in ((14, 72), (20, 76), (27, 79), (34, 80), (41, 80))]; b.edge('ink:1'); p.put(b, 0, 0); rocks_round(p, 72, cy, 61, 33, 7, 28, back=False, ramp='stone_warm', size=7); return p.trim()


# ------------------------------------------------------------------ the Shell Exchange
@piece('wa_bigshell', (3, 1))
def _():
    """A fine empty shell, four times too big for anybody here, with a sign on it: a shell."""
    p = Pic(82, 62); q = Pic(82, 62); x, y = q.grid(); cx, cy = 37, 29; d = np.hypot((x - cx) / 27, (y - cy) / 24); th = np.arctan2((y - cy) / 24, (x - cx) / 27); m = d < 1; q.mask(m, 'fur_cream:3'); turns = 2.35; pit = 1.0 / turns
    k = np.mod(d * turns + th / (2 * math.pi) + .44, 1)                    # where across its whorl a pixel is: 0 at the seam, 1 at the next
    lit = -(x - cx) / 27 * .5 - (y - cy) / 24 * .62; v = lit + np.sin(k * math.pi) * .55 - .28; q.mask(m & (v > .42), 'fur_cream:4'); q.mask(m & (v < -.02), 'fur_cream:2'); q.mask(m & (v < -.38), 'fur_cream:1')
    band = m & (d > .16) & (np.mod(th * 11 / (2 * math.pi) + k * .35, 1) < .34) & (k > .22) & (k < .86); q.mask(band, 'fur_fox:4'); q.mask(band & (v > .34), 'fur_fox:5'); q.mask(band & (v < -.05), 'fur_fox:3'); q.mask(m & (k < .13) & (d > .1), 'fur_fox:1'); q.mask(m & (k > .13) & (k < .2) & (d > .1), 'fur_cream:4')
    q.edge('bark:0'); o = Pic(82, 62); o.poly(chaikin([(5, 26), (3, 42), (10, 54), (26, 57), (38, 53), (34, 44), (22, 42), (15, 34), (12, 25)], 3), 'fur_cream:4'); o.poly(chaikin([(8, 31), (7, 42), (13, 51), (26, 54), (33, 51), (29, 46), (20, 45), (12, 38)], 3), 'cloth_pink:4'); o.poly(chaikin([(10, 38), (11, 45), (17, 51), (27, 52.6), (30, 50), (22, 47), (14, 42)], 3), 'cloth_pink:2'); o.poly(chaikin([(13, 44), (16, 49), (22, 51.4), (27, 51), (21, 48.6), (16, 45)], 2), 'ink:1'); o.edge('bark:0'); p.put(q, 0, 0); p.put(o, 0, 0)
    s = Pic(82, 62); s.box(65, 30, 68, 58, 'wood:3'); s.box(56, 18, 76, 34, 'wood_light:3'); s.box(56, 18, 76, 20, 'wood_light:4'); s.mask(s.ell(66, 27, 5, 4.4), 'cloth_blue:3'); s.px([(66, 27), (67, 27), (67, 26), (66, 25), (65, 25), (64, 26), (64, 27), (64, 28), (65, 29), (66, 29), (67, 29), (68, 28)], 'cloth_blue:1'); s.edge('wood:0'); p.put(s, 0, 0); p.shade(38, 57, 31, 3); return p.trim()
def hermit(shell, s, f=0, cup=False):
    """A hermit crab facing the shell (left), s its size: its shell on its back, one big claw, eyes on stalks. f: a step."""
    w, h = int(26 * s) + 6, int(20 * s) + 8; p = Pic(w, h); g = h - 3; bx, by = w * .60, g - 8 * s - (f == 1); R_ = 'rust'
    for k in range(3): X = w * .30 + k * 4 * s; p.line([(X + 2 * s, g - 4 * s), (X, g - 2 * s), (X - (1 if (k + f) % 2 else 0), g)], (R_, 2))
    p.mask(p.ell(w * .32, g - 4.4 * s - (f == 1), 4.6 * s, 3.4 * s), (R_, 3)); p.mask(p.ell(w * .16, g - 3.4 * s, 3.2 * s, 2.6 * s), (R_, 3)); p.mask(p.ell(w * .14, g - 4 * s, 1.8 * s, 1.2 * s), (R_, 4)); p.edge((R_, 0)); q = Pic(w, h)
    if cup: x0, y0 = bx - 6 * s, by - 6 * s; q.poly([(x0, y0), (x0 + 13 * s, y0 + 2 * s), (x0 + 11 * s, y0 + 12 * s), (x0 + 2 * s, y0 + 11 * s)], 'cloth_white:4'); q.poly([(x0 + 9 * s, y0 + 1 * s), (x0 + 13 * s, y0 + 2 * s), (x0 + 11 * s, y0 + 12 * s), (x0 + 8 * s, y0 + 12 * s)], 'cloth_white:2'); q.line([(x0 + 13 * s, y0 + 4 * s), (x0 + 16 * s, y0 + 6 * s), (x0 + 12 * s, y0 + 9 * s)], 'cloth_white:3', w=1); q.line([(x0 + 1, y0 + 4 * s), (x0 + 12 * s, y0 + 5.4 * s)], 'cloth_blue:3'); q.edge('ink:1')
    else: q.mask(q.ell(bx, by, 8 * s, 7 * s), (shell, 2)); q.mask(q.ell(bx - 1 * s, by - 1 * s, 6.6 * s, 5.4 * s), (shell, 3)); q.mask(q.ell(bx - 1.6 * s, by - 2 * s, 4 * s, 3 * s), (shell, 4)); q.curve([(bx + 6 * s, by + 3 * s), (bx + 5 * s, by - 4 * s), (bx - 2 * s, by - 4 * s), (bx - 3 * s, by + 2 * s), (bx + 2 * s, by + 2 * s)], (shell, 1)); q.edge('ink:1')
    p.put(q, 0, 0); ey = g - 9 * s - (f == 1); p.px([(w * .26, ey + 3), (w * .26, ey + 2), (w * .36, ey + 3), (w * .36, ey + 2)], (R_, 2)); p.px([(w * .26, ey + 1), (w * .36, ey + 1)], 'ink:0'); return p
HT = [[0, 1.3], [1, .22], [0, .5], [1, .22], [0, 2.2]]
for n_, sh_, s_, cup_ in (('a', 'cloth_blue', 1.25, False), ('b', 'cloth_pink', 1.05, False), ('c', 'leaf_teal', .9, False), ('d', 'cloth_yellow', .75, False), ('e', 'cloth_white', .8, True), ('f', 'cloth_purple', .55, False)): move('wa_hermit_' + n_, HT)(lambda sh=sh_, s=s_, cup=cup_: [hermit(sh, s, 0, cup), hermit(sh, s, 1, cup)])


# ------------------------------------------------------------------ the Marigold's Lady
@piece('wa_lady', (1, 1))
def _():
    """The figurehead of the Marigold, stood up in the sand by whoever found her. There are always fresh flowers."""
    p = Pic(62, 114); x, y = p.grid(); SK, HR, DR = 'wood_light', 'hair_auburn', 'cloth_teal'; b = Pic(62, 114)                              # the scrollwork that held her to the bow
    b.poly(chaikin([(24, 108), (18, 92), (17, 74), (24, 58), (40, 58), (46, 74), (43, 92), (38, 108)], 2), 'wood:2'); b.poly(chaikin([(24, 108), (18, 92), (17, 74), (24, 58), (28, 58), (25, 92), (30, 108)], 2), 'wood:3'); b.edge('ink:1'); p.put(b, 0, 0)
    for sx in (-1, 1): c = Pic(62, 114); c.curve([(31 + sx * 4, 100), (31 + sx * 16, 96), (31 + sx * 20, 84), (31 + sx * 13, 78), (31 + sx * 9, 84), (31 + sx * 13, 88)], 'gold:3', w=3); c.curve([(31 + sx * 4, 100), (31 + sx * 16, 96), (31 + sx * 20, 84), (31 + sx * 13, 78)], 'gold:4'); c.edge('gold:0'); p.put(c, 0, 0)
    d = Pic(62, 114); d.poly(chaikin([(21, 40), (41, 40), (43, 52), (47, 72), (42, 90), (31, 98), (20, 90), (15, 72), (19, 52)], 2), (DR, 3)); m = d.solid(); f = np.sin((x - 31) * .62 + (y - 60) * .05 * np.sign(x - 31)); d.mask(m & (f > .55), (DR, 4)); d.mask(m & (f < -.45), (DR, 2)); d.mask(m & (x > 40), (DR, 1)); d.poly([(21, 40), (41, 40), (40, 53), (22, 53)], (DR, 3)); d.poly([(35, 40), (41, 40), (40, 53), (35, 53)], (DR, 2)); d.box(20, 52, 42, 55, 'gold:3'); d.box(20, 52, 42, 53, 'gold:5'); d.edge('ink:1'); p.put(d, 0, 0)
    h = Pic(62, 114); h.poly(chaikin([(17, 14), (24, 4), (38, 4), (45, 14), (46, 30), (51, 46), (44, 52), (42, 38), (20, 38), (18, 52), (11, 46), (16, 30)], 2), (HR, 2)); m = h.solid(); f = np.sin(x * .9 + np.sin(y * .13) * 2.4); h.mask(m & (f > .5), (HR, 3)); h.mask(m & (f < -.7), (HR, 1)); h.edge('ink:1'); p.put(h, 0, 0)
    n = Pic(62, 114); n.box(28, 30, 35, 40, (SK, 2)); n.poly([(22, 41), (28, 37), (35, 37), (41, 41), (38, 46), (31, 50), (25, 46)], (SK, 3)); n.edge('ink:1'); p.put(n, 0, 0)
    g = Pic(62, 114); g.mask(g.ell(31, 20, 9, 11), (SK, 3)); g.mask(g.ell(29.4, 18, 6.4, 8), (SK, 4)); g.mask(g.ell(38, 22, 3, 8) & g.ell(31, 20, 9, 11), (SK, 2)); g.edge('ink:1'); [g.line([(X - 2, 20), (X + 1, 20)], 'wood:0') or g.px([(X - 2, 19), (X + 1, 19)], 'wood:1') for X in (27, 35)]; g.line([(25, 16), (28, 15)], (HR, 1)); g.line([(33, 15), (36, 16)], (HR, 1)); g.px([(31, 22), (31, 23), (32, 24)], (SK, 1)); g.line([(29, 27), (33, 27)], 'cloth_red:2'); g.px([(26, 24), (36, 24)], 'cloth_pink:3'); p.put(g, 0, 0)
    t = Pic(62, 114); t.poly(chaikin([(20, 12), (24, 5), (31, 3), (38, 5), (42, 12), (31, 9)], 2), (HR, 2)); t.poly(chaikin([(20, 12), (24, 5), (31, 3), (30, 9)], 2), (HR, 3)); p.put(t.edge('ink:1'), 0, 0)
    a = Pic(62, 114); a.line([(19, 44), (16, 56), (27, 62)], (SK, 3), w=5); a.line([(41, 44), (45, 56), (34, 63)], (SK, 2), w=5); a.line([(19, 44), (16, 56), (27, 62)], (SK, 4)); a.edge('ink:1'); p.put(a, 0, 0)
    def mari(X, Y, r=3.4): q = Pic(62, 114); q.mask(q.ell(X, Y, r, r * .9), 'fire:3'); q.mask(q.ell(X - .6, Y - .7, r * .62, r * .5), 'gold:4'); q.px([(X, Y)], 'fire:2'); q.edge('fire:1'); p.put(q, 0, 0)
    leafy(p, [(31, 64, 9, 5)], 'leaf', 3, rough=.4); [mari(*q) for q in ((25, 61), (31, 59), (37, 62), (28, 65), (34, 66))]; [mari(X, Y, 2.6) for X, Y in ((23, 9), (28, 6), (34, 6), (39, 9))]
    for X, Y, r in ((14, 104, 7), (24, 107, 6), (39, 106, 7), (49, 104, 6), (32, 109, 5)): s = Pic(62, 114); s.mask(s.ell(X, Y - 2, r, r * .7), 'stone_warm:2'); s.mask(s.ell(X - 1, Y - 3.4, r * .72, r * .42), 'stone_warm:4'); s.edge('ink:1'); p.put(s, 0, 0)
    [mari(*q) for q in ((9, 105, 2.8), (19, 109, 3), (45, 109, 3), (54, 107, 2.6), (30, 105, 2.8))]; lf = TR.leaf_field(62, 114, 5, (2, 2), 300); p.mask(p.solid() & (lf > .93) & (y > 44) & (y < 96), 'wood:3', over=True); p.shade(31, 109, 26, 3); return p.trim()


# ------------------------------------------------------------------ the Castaway
@piece('wa_leanto', (5, 1))
def _():
    """A lean-to of palm leaves, his bed of dry grass in it, his other trousers for a flag."""
    p = Pic(108, 96); q = Pic(108, 96); q.box(88, 4, 91, 88, 'bark_pale:3'); q.box(88, 4, 89, 88, 'bark_pale:4'); q.edge('bark_pale:0'); q.poly([(91, 8), (105, 9), (104, 15), (102, 31), (98, 31), (98, 18), (96, 30), (91, 29)], 'cloth_brown:3'); q.poly([(91, 8), (105, 9), (105, 12), (91, 11)], 'cloth_brown:4'); q.px([(95, 20), (96, 20), (95, 21), (101, 24), (102, 24), (101, 25)], 'cloth_red:3'); q.edge('ink:1'); p.put(q, 0, 0)
    b = Pic(108, 96); b.poly([(18, 88), (30, 34), (74, 34), (80, 88)], 'ink:1'); b.poly([(24, 84), (76, 84), (74, 78), (28, 78)], 'straw:2'); r = random.Random(4); [b.px([(X, Y), (X + 1, Y - 1), (X + 2, Y - 1)], 'straw:%d' % r.choice((3, 4, 1))) for X, Y in ((r.randrange(27, 74), r.randrange(77, 84)) for _k in range(34))]; b.box(30, 73, 44, 80, 'cloth_white:3'); b.box(30, 73, 44, 75, 'cloth_white:4'); b.edge('ink:1'); p.put(b, 0, 0)
    f = Pic(108, 96); [f.line(l, 'bark_pale:3', w=3) for l in (((14, 88), (30, 28)), ((84, 88), (72, 28)), ((24, 30), (80, 30)))]; f.line([(14, 88), (30, 28)], 'bark_pale:4'); f.edge('bark_pale:0'); p.put(f, 0, 0)
    big = Pic(124, 96); big.put(p, 8, 0); p = big                         # room at both sides for the ends of the leaves
    for row in range(4):                                                  # palm leaves laid one over the other
        y0 = 16 + row * 9; w = 62 + row * 9; x0 = 58 - w / 2
        for k in range(9 + row): X = x0 + k * w / (8 + row); s = Pic(124, 96); d = (k - (8 + row) / 2) * .9; s.poly(chaikin([(X - 4, y0 - 4), (X + 4, y0 - 4), (X + 5 + d * .6, y0 + 9), (X + d, y0 + 17), (X - 5 + d * .6, y0 + 9)], 1), 'leaf:%d' % (3 if (k + row) % 3 else 4)); s.line([(X, y0 - 3), (X + d, y0 + 15)], 'leaf:2'); s.px([(X - 3 + d * .5, y0 + 8), (X + 3 + d * .5, y0 + 9), (X - 2 + d * .5, y0 + 12)], 'leaf:1'); s.edge('leaf:0'); p.put(s, 0, 0)
    p.shade(58, 89, 44, 3); return p.trim()
@piece('wa_tally', (1, 1))
def _():
    """A plank with a mark on it for every day so far."""
    v = Vox(2, 1, 40); v.box(13, 8, 0, 17, 11, 34, P_); v.box(3, 9, 10, 29, 12, 37, ('bark_pale', 4)); v.box(3, 9, 18, 29, 12, 19, ('bark_pale', 1)); v.box(3, 9, 28, 29, 12, 29, ('bark_pale', 1)); p = done(v); x, y = spot(v, p, 5, 11, 35)
    for j in range(4):
        for i in range(3):
            if j == 3 and i == 2: continue
            X, Y = x + i * 8, y + j * 6; [p.px([(X + k * 2 // 1 - k * 0 + 0, yy) for yy in range(Y, Y + 4)], 'ink:2') for k in range(3)] if False else [p.px([(X + k * 2, yy) for yy in range(Y, Y + 4)], 'ink:2') for k in range(3)]; p.line([(X - 1, Y + 3), (X + 5, Y)], 'cloth_red:2')
    return p.trim()
@piece('wa_gerald', (1, 1))
def _():
    """Gerald. A coconut."""
    p = Pic(24, 40); p.box(11, 18, 14, 37, 'bark_pale:3'); p.box(11, 18, 12, 37, 'bark_pale:4'); p.box(4, 24, 21, 26, 'bark_pale:3'); p.edge('bark_pale:0'); q = Pic(24, 40); q.mask(q.ell(12, 14, 7.4, 7), 'bark:3'); q.mask(q.ell(10.4, 12.4, 4.6, 4), 'bark:4'); q.px([(12, 6), (10, 5), (14, 5), (12, 4), (9, 7), (15, 7)], 'bark:2'); q.edge('bark:0'); q.box(8, 12, 10, 15, 'cloth_white:4'); q.box(14, 12, 16, 15, 'cloth_white:4'); q.px([(9, 13), (14, 13), (9, 14), (14, 14)], 'ink:0'); q.px([(9, 17), (10, 18), (11, 18), (12, 18), (13, 18), (14, 17)], 'ink:0'); p.put(q, 0, 0); t = Pic(24, 40); t.poly([(8, 22), (12, 24), (16, 22), (16, 27), (12, 25), (8, 27)], 'cloth_red:3'); p.put(t.edge('ink:1'), 0, 0); p.shade(12.5, 37, 5, 1.6); return p.trim()
@flat('wa_help')
def _():
    """What he laid out in stones, big enough to read from a ship."""
    p = Pic(134, 44); r = random.Random(8); G = {'H': ((0, 0, 0, 1), (1, 0, 1, 1), (0, .5, 1, .5)), 'E': ((0, 0, 0, 1), (0, 0, 1, 0), (0, .5, .8, .5), (0, 1, 1, 1)), 'L': ((0, 0, 0, 1), (0, 1, 1, 1)), 'P': ((0, 0, 0, 1), (0, 0, 1, 0), (1, 0, 1, .5), (0, .5, 1, .5))}; S_ = []
    for k, c in enumerate('HELP'):
        X, Y = 10 + k * 32, 7
        for x0, y0, x1, y1 in G[c]:
            n = 5 if x0 == x1 else 4
            for i in range(n + 1): t = i / n; S_.append((X + (x0 + (x1 - x0) * t) * 19, Y + (y0 + (y1 - y0) * t) * 28))
    done_ = []
    for a, b in sorted(S_, key=lambda q: q[1]):
        if any(math.dist((a, b), q) < 3.6 for q in done_): continue
        done_.append((a, b)); s = r.uniform(2.7, 3.5); q = Pic(134, 44); q.mask(q.ell(a, b, s, s * .84), 'stone:3'); q.mask(q.ell(a - .7, b - .8, s * .62, s * .5), 'stone:5'); q.edge('ink:2'); p.put(q, 0, 0)
    return p.trim(False)


# ------------------------------------------------------------------ the Proposal
@flat('wa_shellheart')
def _():
    """A heart laid out in shells, as wide as a cart."""
    p = Pic(140, 104); r = random.Random(5); P0 = []
    for k in range(400): t = k / 400 * 2 * math.pi; P0.append((70 + 16 * math.sin(t) ** 3 * 4.0, 47 - (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) * 2.75))
    q = Pic(140, 104); q.poly(P0, 'sand:4'); x, y = q.grid(); p.put(q, 0, 0); last = None; n = 0
    for a, b in P0:
        if last and math.dist((a, b), last) < 6.4: continue
        last = (a, b); c = ('cloth_pink', 'petal_white', 'cloth_pink', 'cloth_orange')[n % 4]; n += 1; s = Pic(140, 104); s.mask(s.ell(a, b, 3.6, 3.0), (c, 3)); s.mask(s.ell(a - .6, b - .8, 2.2, 1.6), (c, 4)); s.px([(a - 1, b + 1), (a + 1, b + 1), (a, b + 2)], (c, 2)); s.edge((c, 0) if c != 'petal_white' else 'cloth_pink:1'); p.put(s, 0, 0)
    for k in range(26): a = r.uniform(0, 6.28); d = r.random() ** .5; X, Y = 70 + math.cos(a) * 34 * d, 42 + math.sin(a) * 20 * d; p.px([(X, Y), (X + 1, Y)], ('petal_red:3', 'petal_red:4')[k % 2]); p.px([(X + (k % 2), Y + 1)], 'petal_red:2')
    return p.trim(False)
@piece('wa_dinner', (3, 1), 'candle', (28, 12), 1.0)
def _():
    """A table for two, with candles. One of the chairs has been moved four times."""
    v = Vox(4, 1, 46)
    for x0, f in ((2, 1), (50, -1)): [v.box(x, y, 0, x + 2, y + 2, 9, W_) for x in (x0, x0 + 9) for y in (3, 12)]; v.box(x0, 3, 9, x0 + 11, 14, 11, W_); X = x0 if f > 0 else x0 + 9; v.box(X, 3, 11, X + 2, 5, 26, W_); v.box(X, 12, 11, X + 2, 14, 26, W_); v.box(X, 3, 22, X + 2, 14, 26, ('wood', 4)); v.box(X, 3, 15, X + 2, 14, 18, ('wood', 4))
    v.cyl(32, 9, 14, 0, 15, ('cloth_white', 3), ry=7); v.cyl(32, 9, 14.4, 14, 16, ('cloth_white', 4), ry=7.4); [v.box(x, 15, 1, x + 1, 17, 14, ('cloth_white', 2), flat=True) for x in range(20, 46, 4)]; v.cyl(32, 9, 4.6, 16, 17, ('silver', 3)); v.ell(32, 9, 18, 4.4, 3.8, 4.4, ('silver', 4)); v.box(31, 9, 22, 33, 10, 24, ('gold', 4)); [v.cyl(x, 11, 2.6, 16, 17, ('cloth_blue', 4)) for x in (23, 41)]; [v.cyl(x, 6, 1, 16, 23, ('cloth_red', 3)) or v.box(x - 1, 5, 23, x + 1, 7, 26, ('fire', 5), glow=True) for x in (25, 39)]; return done(v).trim()
@piece('wa_roses', (1, 1), solid=False)
def _():
    p = Pic(24, 26); q = Pic(24, 26); q.poly([(5, 10), (19, 10), (14, 23), (10, 23)], 'ui_paper:3'); q.poly([(5, 10), (10, 10), (11, 23), (10, 23)], 'ui_paper:4'); q.box(9, 16, 15, 18, 'cloth_blue:3'); q.edge('ink:1'); p.put(q, 0, 0); leafy(p, [(12, 9, 9, 4)], 'leaf', 2, rough=.3)
    for X, Y in ((6, 8), (12, 4), (17, 7), (9, 5), (14, 9), (10, 10)): s = Pic(24, 26); s.mask(s.ell(X, Y, 2.8, 2.6), 'petal_red:2'); s.mask(s.ell(X - .5, Y - .6, 1.5, 1.3), 'petal_red:3'); s.edge('petal_red:0'); p.put(s, 0, 0)
    p.shade(12, 23, 6, 1.6); return p.trim()
