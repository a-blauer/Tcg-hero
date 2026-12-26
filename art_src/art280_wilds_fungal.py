"""1.18.0: Sporehollow's small places: see art280_wilds_a.py."""
from art280_wilds_a import *
zone('fungal')
D_, W_, L_, IRON = ('wood', 2), ('wood', 3), ('wood_light', 3), ('iron', 3)
def turn(pts, a, cx, cy): c, s = math.cos(a), math.sin(a); return [(cx + x * c - y * s, cy + x * s + y * c) for x, y in pts]


# ------------------------------------------------------------------ mushrooms, large
def cap(p, cx, cy, rx, ry, ramp, gill='cloth_white', dots=(), dot='cloth_white:4', lip=.26, line=None, hue=(1, 4), wob=0.):
    """A cap seen a little from below: a dome lit from the upper left, its rim, the gills under it. cy: the row of the rim."""
    q = Pic(p.w, p.h); x, y = q.grid(); e = (x - cx) / rx; u = (y - cy) / ry; top = (y <= cy) & (e * e + u * u < 1 + wob * np.sin(x * .5)); under_ = (y > cy - 1) & (e * e + ((y - cy) / (ry * lip)) ** 2 < 1); lo, hi = hue; v = -.55 * e - .72 * u
    q.mask(under_, (gill, 1)); q.mask(under_ & (np.mod(np.floor(x + e * 5), 3) < 1), (gill, 0)); q.mask(under_ & (e < -.2) & (np.mod(np.floor(x + e * 5), 3) >= 1), (gill, 2)); n = hi - lo
    q.mask(top, (ramp, lo)); [q.mask(top & (v > t), (ramp, lo + k + 1)) for k, t in enumerate(np.linspace(.02, .78, n))]; q.mask(top & (u > -.13), (ramp, max(0, lo - 1))); q.mask(top & (u > -.2) & (u <= -.13) & (e < .3), (ramp, lo + 1))
    for a, b, r in dots:
        X, Y = cx + a * rx, cy + b * ry; sq = math.sqrt(max(.15, 1 - a * a * .8)); m = q.ell(X, Y, r * sq, r * .82) & top; q.mask(m, dot); q.mask(m & ~q.ell(X - .8, Y - .8, r * sq, r * .82), (dot.split(':')[0], 2)) if r > 1.6 else None
    q.edge(line or (ramp, 0)); return p.put(q, 0, 0)
def stalk(p, cx, foot, top, w, ramp='cloth_white', flare=1.7, lean=0, ring=None, line='moss_fungal:0'):
    q = Pic(p.w, p.h); H = foot - top
    for y in range(int(top), int(foot) + 1):
        t = (foot - y) / max(1, H); ww = w * (1 + (flare - 1) * max(0, 1 - t * 3) ** 2 - .12 * t); c = cx + lean * t * t
        for k in range(int(round(ww))): f = (k + .5) / ww; s = 3 if f < .30 else 2 if f < .66 else 1; s = max(0, s - (1 if t > .86 else 0)); q.px([(c - ww / 2 + k + .5, y)], (ramp, s))
    if ring: t = .62; y = foot - H * t; c = cx + lean * t * t; q.mask(q.ell(c, y, w * .86, 3), (ramp, 3)); q.mask(q.ell(c, y + 1.4, w * .86, 2.2) & ~q.ell(c, y, w * .86, 3), (ramp, 1))
    q.edge(line); return p.put(q, 0, 0)
def shroom(p, cx, foot, h, w, rx, ry, ramp, dots=(), **k): stalk(p, cx, foot, foot - h, w); return cap(p, cx, foot - h, rx, ry, ramp, dots=dots, **k)


# ------------------------------------------------------------------ the Snail Coach
@piece('wa_snailcoach', (5, 1), 'lantern', (92, 30), .5)
def _():
    """A snail as big as a cart, a bench and a striped awning on its shell, everybody's bags tied on behind."""
    p = Pic(128, 112); BD = rr('fur_cream', 0, 4)
    def body(c):
        m = c.blob([(4, 106), (14, 98), (40, 94), (70, 94), (90, 92), (96, 80), (100, 68), (110, 63), (120, 67), (122, 78), (118, 90), (112, 101), (100, 108), (60, 110), (20, 110)], 3) & (c.yy < 107.5); c.paint(m, BD, steps=[1, 2, 3], flat=.2, k=1.2); w = (np.mod(c.xx + c.yy * .4, 7) < 1.1) & (c.yy > 98) & m; c.step(w, -1, BD); c.step(m & (c.yy > 105), -1, BD); c.set(c.limb([(112, 80), (116, 82), (120, 80)], [.7, .8, .7]), 0, BD)
        for x0, x1, y1 in ((108, 105, 47), (116, 120, 50)): s = c.limb([(x0, 68), ((x0 + x1) / 2 + 1, 58), (x1, y1)], [2.4, 1.9, 1.8]); c.paint(s, BD, steps=[2, 3], mix=0.)
    b = grown(128, 112, body); p.put(b, 0, 0)
    for X, Y in ((105, 45), (120, 48)): q = Pic(128, 112); q.mask(q.ell(X, Y, 4.2, 4.2), 'cloth_white:4'); q.mask(q.ell(X, Y - 1.8, 4.2, 2.8) & (q.grid()[1] < Y - .4), 'fur_cream:2'); q.box(X - 0, Y, X + 3, Y + 2, 'ink:0'); q.edge('ink:1'); p.put(q, 0, 0)      # its eyes, half shut: it is not in a hurry
    q = Pic(128, 112); x, y = q.grid(); cx, cy = 52, 72; d = np.hypot((x - cx) / 39, (y - cy) / 33); th = np.arctan2((y - cy) / 33, (x - cx) / 39); m = d < 1; k = np.mod(d * 2.6 - th / (2 * math.pi) + .1, 1); lit = -(x - cx) / 39 * .5 - (y - cy) / 33 * .62; v = lit + np.sin(k * math.pi) * .5 - .26; S_ = 'leaf_autumn'
    q.mask(m, (S_, 2)); q.mask(m & (v > .02), (S_, 3)); q.mask(m & (v > .42), (S_, 4)); q.mask(m & (v < -.4), (S_, 1)); b_ = m & (np.mod(th * 13 / (2 * math.pi) + k * .4, 1) < .3) & (k > .25) & (k < .88) & (d > .2); q.mask(b_, 'wheat:4'); q.mask(b_ & (v < .05), 'wheat:3'); q.mask(m & (k < .12) & (d > .1), (S_, 0)); q.edge('ink:1'); p.put(q, 0, 0)
    v_ = Vox(4, 1, 48); v_.box(2, 2, 0, 58, 15, 4, W_, seam=('x', 8)); [v_.box(x, y_, 4, x + 2, y_ + 2, 34, L_) for x in (3, 55) for y_ in (2, 13)]; v_.box(4, 3, 4, 56, 12, 11, ('cloth_teal', 3)); v_.box(4, 2, 10, 56, 5, 20, ('cloth_teal', 2)); v_.box(2, 13, 12, 58, 15, 14, L_); [v_.box(x, 14, 4, x + 1, 15, 13, L_) for x in range(9, 54, 7)]
    for i in range(10): c_ = ('cloth_red', 3) if i % 2 else ('cloth_white', 4); v_.box(i * 6, 1, 34, i * 6 + 6, 16, 37, c_); v_.box(i * 6, 15, 30, i * 6 + 6, 16, 34, (c_[0], c_[1])); v_.box(i * 6 + 1, 15, 28, i * 6 + 5, 16, 30, (c_[0], c_[1]))
    h = done(v_, shadow=False); out = Pic(128, 132); out.put(p, 0, 20); out.put(h, 22, 63 - h.h + 6); s = Pic(128, 132); s.line([(26, 60), (34, 66), (52, 70), (72, 67), (80, 60)], 'leather:3', w=2); s.line([(24, 62), (18, 84), (20, 108)], 'leather:3', w=2); s.line([(80, 62), (87, 84), (84, 108)], 'leather:3', w=2); s.edge('ink:1'); out.put(s, 0, 0)
    for X, Y, w, h_, c_ in ((3, 107, 15, 11, 'leather'), (5, 97, 12, 9, 'cloth_blue'), (8, 89, 8, 7, 'cloth_yellow')): t = Pic(128, 132); t.box(X, Y, X + w, Y + h_, (c_, 3)); t.box(X, Y, X + w, Y + 2, (c_, 4)); t.box(X + w // 2 - 1, Y, X + w // 2 + 1, Y + h_, (c_, 1)); t.edge('ink:1'); out.put(t, 0, 0)
    t = Pic(128, 132); t.line([(82, 24), (92, 24), (92, 30)], 'iron:4', w=1); t.box(89, 30, 96, 38, 'light_warm:2'); t.box(88, 29, 97, 31, 'iron:3'); t.box(88, 38, 97, 40, 'iron:3'); t.edge('ink:1'); out.put(t, 0, 0); ladder(out, 60, 124, 56, 72, w=7, c='wood_light', gap=6); out.shade(60, 127, 54, 3); return out.trim()
@flat('wa_slime')
def _():
    p = Pic(190, 18); x, y = p.grid(); m = np.abs(y - 9 - np.sin(x * .05) * 2.4) < (4.4 + np.sin(x * .21) * .9) * np.clip((188 - x) / 34, 0, 1) ** .6; m &= (x > 3) & ~((x < 24) & (np.sin(x * 1.9 + y * 2.3) > (x - 6) / 16)); p.mask(m, 'water_teal:4'); lf = TR.leaf_field(190, 18, 3, (6, 1), 200); p.mask(m & (lf > .2), 'water_teal:5'); p.mask(m & (lf > .66), 'foam:0'); return p.trim(False)
@piece('wa_snailstop', (3, 1), 'candle', (46, 24), .9)
def _():
    """The stop: a bench under a cap, a sign with a snail on it, a timetable nobody has believed in years."""
    p = Pic(78, 78); v = Vox(3, 1, 20); v.box(3, 4, 7, 45, 14, 9, L_); v.box(3, 3, 9, 45, 5, 17, ('wood_light', 2)); [v.box(x, 5, 0, x + 3, 12, 7, D_) for x in (6, 39)]; b = done(v, shadow=False); stalk(p, 12, 74, 28, 7, flare=1.5); stalk(p, 52, 74, 28, 7, flare=1.5); p.put(b, 8, 76 - b.h); cap(p, 33, 30, 32, 21, 'crystal_violet', dots=((-.55, -.35, 3.4), (-.1, -.7, 4), (.35, -.45, 3.2), (.68, -.25, 2.4), (-.2, -.25, 2.2)))
    q = Pic(78, 78); q.box(66, 16, 69, 74, 'wood:3'); q.box(66, 16, 67, 74, 'wood:4'); q.box(59, 6, 74, 21, 'gold:3'); q.box(59, 6, 74, 7, 'gold:5'); q.edge('ink:1'); p.put(q, 0, 0); p.put(asc("""
...##....##
..####..#.#
.#.##.#.##.
.#.#..#.##.
.#..##.###.
..#########
..########.
""", {'#': 'ink:2'}), 61, 10); q = Pic(78, 78); q.box(24, 40, 41, 54, 'ui_paper:4'); [q.box(26, 42 + k * 3, 34, 43 + k * 3, 'ui_paper:1') for k in range(4)]; [q.box(36, 42 + k * 3, 39, 43 + k * 3, 'cloth_red:3') for k in range(4)]; q.edge('ink:1'); p.put(q, 0, 0); q = Pic(78, 78); q.box(44, 34, 45, 38, 'iron:3'); q.box(42, 38, 47, 45, 'light_warm:2'); q.box(41, 37, 48, 39, 'iron:3'); q.edge('ink:1'); p.put(q, 0, 0); p.shade(34, 74.5, 30, 2.6); return p.trim()


# ------------------------------------------------------------------ the Rain Cap
@piece('wa_raincap', (1, 1), 'glowshroom', (54, 76), .9)
def _():
    """A cap that has been raining for as long as anybody can remember. Only under itself."""
    p = Pic(110, 116); stalk(p, 54, 112, 42, 15, flare=1.8, lean=2, ring=True); cap(p, 55, 46, 50, 38, 'cloth_teal', dots=((-.62, -.3, 4.4), (-.32, -.66, 5.6), (.08, -.82, 4.4), (.4, -.5, 5.4), (.7, -.26, 3.6), (-.06, -.36, 3.4), (-.84, -.14, 2.4)), dot='magic_teal:4', hue=(1, 4)); q = Pic(110, 116)
    for X, l in ((9, 5), (18, 9), (29, 6), (40, 8), (70, 7), (81, 9), (92, 6), (101, 4)): y0 = 46 + 9 * math.sqrt(max(0, 1 - ((X - 55) / 50) ** 2)); q.box(X, y0, X + 2, y0 + l, 'water:5'); q.box(X, y0 + l - 2, X + 2, y0 + l, 'foam:0'); q.px([(X, y0 + l), (X + 1, y0 + l)], 'foam:1')
    p.put(q, 0, 0); shroom(p, 22, 113, 14, 5, 9, 7, 'cloth_teal', ((-.3, -.5, 2), (.4, -.4, 1.6)), dot='magic_teal:4'); shroom(p, 82, 114, 9, 4, 7, 5, 'cloth_teal', ((0, -.5, 1.6),), dot='magic_teal:4'); p.shade(54, 112.5, 14, 2.6); return p.trim()
@move('wa_rain', .085)
def _():
    """The rain itself, seen from the front: threads of water and where they land."""
    out = []; r = random.Random(4); D = [(4 + k * 3.6 + r.uniform(-1, 1), r.randrange(0, 24), r.randrange(4, 8), r.uniform(-9, 9)) for k in range(24)]
    for f in range(6):
        p = Pic(92, 74)
        for X, o, l, z in D:
            ground = 62 + z * .8
            for j in range(3): y = (o + f * 4 + j * 24) % 72; (p.box(X, y, X + 1, min(ground, y + l), 'water:6') if y < ground else None); (p.px([(X, min(ground, y + l) - 1)], 'foam:1') if y < ground else None)
        for i, (X, o, l, z) in enumerate(D[::2]):
            ph = (f + i * 2) % 6; Y = 63 + z * .8
            if ph == 0: p.px([(X - 1, Y), (X, Y), (X + 1, Y)], 'foam:0')
            elif ph == 1: p.px([(X - 2, Y), (X + 2, Y), (X, Y - 2)], 'foam:1')
            elif ph == 2: p.px([(X - 3, Y), (X + 3, Y)], 'water:7')
        out.append(p)
    return out
@flat('wa_rainpool')
def _():
    p = Pic(128, 52); x, y = p.grid(); d = np.hypot((x - 64) / 60, (y - 26) / 23) + np.sin(np.arctan2(y - 26, x - 64) * 5 + 2) * .05; p.mask(d < 1.05, 'moss_fungal:1'); p.mask(d < 1, 'water_teal:2'); p.mask(d < .8, 'water_teal:3'); p.mask((d < 1) & (d > .94), 'water_teal:5')
    for a, b, r in ((34, 22, 7), (58, 34, 9), (88, 20, 8), (98, 32, 5), (70, 14, 5), (24, 32, 4)): e = np.hypot((x - a) / r, (y - b) / (r * .5)); p.mask((e < 1) & (e > .74) & (d < .95), 'water_teal:6'); p.mask((e < .45) & (e > .2) & (d < .95), 'water_teal:7')
    return p.trim(False)
def toad(ramp, flip=False):
    """A toad under a leaf, or under something that was a flower."""
    b = Pic(0, 0, beast('rot_toad', 0, flip=flip)); p = Pic(b.w + 16, b.h + 32); X = 8; hx = X + b.w * (.30 if not flip else .70); q = Pic(p.w, p.h); q.line([(hx, p.h - 6), (hx - (1 if not flip else -1), 11)], 'leaf:3', w=2); q.edge('leaf:0'); p.put(q, 0, 0); p.put(b, X, p.h - b.h - 2); u = Pic(p.w, p.h); x, y = u.grid(); cx = p.w / 2; m = (((x - cx) / 20) ** 2 + ((y - 14) / 11) ** 2 < 1) & (y < 14 + 2 * np.cos((x - cx) * .62)); u.mask(m, (ramp, 3)); u.mask(m & (x < cx - 3) & (y < 9), (ramp, 4)); u.mask(m & (x > cx + 7), (ramp, 2)); [u.line([(cx, 4), (cx + k * 8, 15)], (ramp, 2)) for k in (-2, -1, 1, 2)]; u.edge((ramp, 0)); p.put(u, 0, 0); p.shade(X + b.w / 2, p.h - 3, b.w / 2, 2); return p.trim()
@piece('wa_toad_a', (1, 1))
def _(): return toad('leaf')
@piece('wa_toad_b', (1, 1))
def _(): return toad('petal_pink' if 'petal_pink' in RAMPS else 'cloth_pink', flip=True)


# ------------------------------------------------------------------ the First Balloon
@piece('wa_balloon', (3, 1), 'glowshroom', (54, 44), 1.5)
def _():
    """A puffball as big as a house, a net over it, a basket under it, and four ropes that are not sure about any of this."""
    p = Pic(112, 142); PB = rr('fur_cream', 0, 4)
    def ball(c):
        m = c.blob([(54, 4), (82, 10), (100, 32), (100, 58), (84, 78), (66, 90), (54, 93), (42, 90), (24, 78), (8, 58), (8, 32), (26, 10)], 3); c.paint(m, PB, steps=[1, 2, 3, 4], k=1.25, flat=.1); r = random.Random(3)
        for k in range(44):
            a, q = r.uniform(0, 6.28), r.random() ** .5; X, Y = 54 + math.cos(a) * 42 * q, 44 + math.sin(a) * 38 * q; s = r.uniform(1.4, 3.0) * (1 - q * .4); w = c.ell(X, Y, s, s * .8) & m; c.step(w, -1, PB); c.step(c.ell(X - .6, Y - .7, s * .7, s * .5) & m, 1, PB)
        c.set(c.ell(54, 8, 8, 2.8), 0, PB); c.set(c.ell(54, 8.4, 6, 1.8), 1, PB)
    b = grown(142, 142, ball); p.put(b.im.crop((0, 0, 112, 142)), 0, 0); n = Pic(112, 142)
    for k in range(-4, 5): n.curve([(54 + k * 1.4, 9), (54 + k * 12.4, 40), (54 + k * 9.4, 72), (54 + k * 3.6, 98)], 'straw:2')
    for Y, w in ((24, 38), (44, 45), (62, 41), (78, 28)): n.curve([(54 - w, Y), (54 - w * .5, Y + 6), (54, Y + 8), (54 + w * .5, Y + 6), (54 + w, Y)], 'straw:2')
    a = np.array(n.im); a[~p.solid()] = 0; n.im = Image.fromarray(a); p.put(n, 0, 0)
    v = Vox(3, 1, 26); v.box(8, 2, 3, 40, 15, 21, ('straw', 2)); [v.box(x, 14, 3, x + 2, 15, 21, ('straw', 3), flat=True) for x in range(9, 40, 4)]; [v.box(8, 14, z, 40, 15, z + 1, ('straw', 1), flat=True) for z in range(6, 20, 4)]; v.box(7, 1, 20, 41, 16, 23, L_); v.box(10, 4, 21, 38, 13, 23, ('ink', 1), flat=True); [v.ell(x, 15.5, 11, 2.6, 2, 3.6, ('cloth_brown', 3)) for x in (13, 24, 35)]; k = done(v, shadow=False); bx, by = 54 - k.w // 2, 141 - k.h; p.put(k, bx, by)
    hole = np.zeros((142, 112), bool); K = np.array(k.im); dark = (K[..., 3] > 0) & (K[..., :3] == col('ink:1')[:3]).all(-1); yy, xx = np.nonzero(dark); core = (xx > 6) & (xx < k.w - 7) & (yy < 16); x0, x1, y0, y1 = bx + xx[core].min(), bx + xx[core].max(), by + yy[core].min(), by + yy[core].max()
    q = Pic(112, 142); q.box(x0, y0, x1 + 1, y0 + 6, 'straw:1'); [q.box(X, y0, X + 1, y0 + 6, 'straw:0') for X in range(int(x0) + 2, int(x1), 4)]; q.box(x0, y0 + 3, x1 + 1, y0 + 4, 'straw:0'); q.box(x0, y0 + 6, x1 + 1, y1 + 1, 'wood:0'); p.put(q, 0, 0)
    for X0, Y0, X1 in ((22, 77, x0 - 2), (40, 91, x0 + 4), (68, 91, x1 - 4), (86, 77, x1 + 2)): r_ = Pic(112, 142); r_.line([(X0, Y0), (X1, y0 - 1 if X1 in (x0 + 4, x1 - 4) else y0 + 1)], 'straw:3'); r_.edge('wood:0'); p.put(r_, 0, 0) if X1 in (x0 - 2, x1 + 2) else p.under(r_.im, 0, 0)
    t = beast('rot_toad', 11); T = Pic(0, 0, t); T = Pic(T.w, 13, T.im.crop((0, 0, T.w, 13))); q = Pic(112, 142); q.put(T, 54 - T.w // 2, y1 - 12); p.put(q, 0, 0)
    q = Pic(112, 142); [q.line([(X0, Y0), (X1, 138)], 'straw:2') for X0, Y0, X1 in ((40, 122, 12), (68, 122, 98))]; [q.box(X - 1, 133, X + 2, 140, 'wood:3') for X in (12, 98)]; q.edge('wood:0'); p.put(q, 0, 0); p.shade(54, 139, 22, 2.6); return p.trim()
@piece('wa_balloonkit', (1, 1), solid=False)
def _():
    """A bellows, a coil of rope, a list of what went wrong last time."""
    v = Vox(2, 1, 20); v.cyl(9, 9, 6, 0, 3, ('straw', 3)); v.cyl(9, 9, 3, 2, 3, ('ink', 2)); v.cyl(9, 9, 5.4, 3, 5, ('straw', 2)); v.cyl(9, 9, 2.8, 4, 5, ('ink', 2)); v.box(18, 6, 0, 30, 14, 2, W_); v.box(19, 6, 2, 29, 13, 6, ('leather', 2)); v.box(18, 6, 6, 30, 14, 8, W_); v.box(22, 14, 3, 26, 16, 5, IRON); p = done(v); q = Pic(p.w, p.h + 5); q.put(p, 0, 5); s = Pic(q.w, q.h); s.poly([(19, 3), (28, 1), (30, 10), (21, 12)], 'ui_paper:4'); [s.line([(21.4, 4 + k * 2), (27, 3 + k * 2)], 'ui_paper:0') for k in range(4)]; s.edge('ink:1'); q.put(s, 0, 0); return q.trim()


# ------------------------------------------------------------------ the Dot Painter
@piece('wa_dotcap', (3, 1))
def _():
    """A red cap with half its dots done. The next one is still wet."""
    p = Pic(112, 104); stalk(p, 56, 100, 44, 17, flare=1.6, ring=True); cap(p, 56, 48, 50, 42, 'petal_red', dots=((-.80, -.22, 4.4), (-.62, -.52, 5.6), (-.36, -.30, 4.6), (-.30, -.80, 5.4), (-.05, -.55, 6), (.02, -.92, 3.4), (-.12, -.18, 3)), hue=(0, 3), line='petal_red:0'); q = Pic(112, 104)
    q.mask(q.ell(74, 22, 6, 5), 'cloth_white:4'); [q.box(X, 24, X + 1, 24 + l, 'cloth_white:4') for X, l in ((70, 6), (71, 9), (75, 11), (76, 7), (78, 5))]; [q.px([(X, Y) for a in np.arange(0, 6.28, .5) for X, Y in ((cx + math.cos(a) * r, cy + math.sin(a) * r * .8),)], 'petal_red:1') for cx, cy, r in ((90, 32, 4.6), (84, 40, 3.4), (98, 42, 3))]; p.put(q, 0, 0); ladder(p, 88, 100, 74, 34, w=9, c='wood_light', gap=6); b = Pic(112, 104); b.box(83, 40, 92, 48, 'iron:4'); b.box(83, 40, 92, 42, 'cloth_white:4'); b.box(84, 42, 86, 46, 'cloth_white:4'); b.line([(82, 41), (87, 34), (92, 41)], 'iron:5'); b.edge('ink:1'); p.put(b, 0, 0); p.shade(60, 100.5, 34, 2.8); return p.trim()
@piece('wa_paintpots', (1, 1), solid=False)
def _():
    """White paint, a lot of it, and the brushes."""
    p = Pic(44, 36)
    for X, Y, w, h, br in ((25, 26, 11, 11, 1), (4, 28, 11, 11, 2), (14, 33, 12, 12, 0)):
        for k in range(br): q = Pic(44, 36); q.line([(X + 4 + k * 4, Y - h + 2), (X + 2 + k * 7, Y - h - 10)], 'wood_light:4', w=2); q.edge('wood:0'); p.put(q, 0, 0)
        q = Pic(44, 36); q.box(X, Y - h, X + w, Y, 'iron:4'); q.box(X, Y - h, X + 2, Y, 'iron:5'); q.box(X + w - 3, Y - h, X + w, Y, 'iron:2'); q.mask(q.ell(X + w / 2, Y - h, w / 2, 2.4), 'cloth_white:4'); q.box(X + 2, Y - h, X + 5, Y - h + 6, 'cloth_white:4'); q.box(X + 7, Y - h, X + 9, Y - h + 4, 'cloth_white:4'); q.box(X, Y - 3, X + w, Y - 2, 'iron:2'); q.edge('ink:1'); p.put(q, 0, 0)
    p.shade(20, 33.5, 17, 1.8); return p.trim()
@flat('wa_paintdrips')
def _():
    p = Pic(60, 24); [p.mask(p.ell(X, Y, r, r * .6), 'cloth_white:4') for X, Y, r in ((14, 10, 6), (24, 13, 3.4), (36, 8, 2.4), (44, 16, 4.4), (8, 17, 1.8), (52, 9, 1.8), (31, 18, 1.6))]; p.mask(p.solid() & shift(~p.solid(), -1, 0), 'cloth_white:2'); return p.trim(False)


# ------------------------------------------------------------------ the Professor's Camp
@piece('wa_proftent', (3, 1))
def _():
    """His tent. It has been lived in since, by other things."""
    p = Pic(96, 76); q = Pic(96, 76); q.poly([(6, 70), (34, 12), (64, 12), (90, 70)], 'cloth_white:2'); q.poly([(6, 70), (34, 12), (46, 12), (40, 70)], 'cloth_white:3'); q.poly([(40, 70), (47, 20), (62, 70)], 'ink:1'); q.poly([(40, 70), (47, 20), (43, 70)], 'cloth_white:1'); q.line([(34, 12), (64, 12)], 'cloth_white:4', w=2); [q.line([(X0, 13), (X1, 69)], 'cloth_white:1') for X0, X1 in ((38, 20), (57, 78))]; q.poly([(66, 40), (76, 40), (78, 50), (67, 50)], 'cloth_brown:3'); q.edge('ink:1'); p.put(q, 0, 0)
    for X, Y, l in ((49, 6, 12), ): s = Pic(96, 76); s.box(48, 4, 50, 14, 'wood:3'); s.edge('ink:1'); p.under(s.im, 0, 0)
    shroom(p, 24, 40, 18, 5, 11, 9, 'crystal_violet', ((-.3, -.5, 2.2), (.4, -.4, 1.8))); shroom(p, 72, 30, 14, 4, 9, 7, 'crystal_blue', ((0, -.55, 2),), dot='magic_teal:4'); shroom(p, 14, 70, 15, 5, 9, 7, 'crystal_blue', ((-.2, -.5, 2),), dot='magic_teal:4'); shroom(p, 82, 71, 22, 6, 12, 10, 'crystal_violet', ((-.4, -.4, 2.4), (.2, -.66, 2.4), (.5, -.3, 1.6))); shroom(p, 54, 71, 9, 3, 6, 5, 'crystal_pink', ((0, -.5, 1.4),))
    p.shade(48, 71.5, 42, 2.8); return p.trim()
@piece('wa_profdesk', (3, 1), 'lamp', (12, 34), .8)
def _():
    """A folding desk with the work laid out on it, and somebody sitting at it, in his hat and his glasses. It is not him."""
    p = Pic(74, 74); m = Pic(0, 0, beast('mycelid', 11)); a = np.array(m.im); capc = {col(('crystal_violet', i)) for i in range(5)}; p.put(m, 37 - m.w / 2, 64 - m.h - 4); top = 64 - m.h - 4
    h = Pic(74, 74); h.mask(h.ell(37, top + 7, 17, 4), 'straw:3'); h.mask(h.ell(37, top + 6, 17, 3), 'straw:4'); h.mask(h.ell(37, top + 2, 10, 7), 'straw:4'); h.mask(h.ell(41, top + 3, 6, 6) & h.ell(37, top + 2, 10, 7), 'straw:3'); h.box(27, top + 3, 48, top + 6, 'leather:3'); h.edge('ink:1'); p.put(h, 0, 0); gy = top + 15
    for sx in (-1, 1): g = Pic(74, 74); g.mask(g.ell(37 + sx * 4.4, gy, 3.4, 3.2), 'gold:4'); g.mask(g.ell(37 + sx * 4.4, gy, 2.3, 2.1), 'ice:4'); p.put(g, 0, 0); p.px([(37 + sx * 4.4, gy)], 'ink:0')
    p.px([(37, gy)], 'gold:4'); v = Vox(4, 1, 34); [v.rod((x, y, 0), (x + dx, y, 16), 1.0, W_) for x, dx in ((10, 6), (54, -6)) for y in (3, 13)]; v.box(4, 2, 16, 60, 16, 18, L_); v.box(9, 6, 18, 23, 14, 19, ('ui_paper', 4), flat=True); v.box(27, 7, 18, 39, 14, 19, ('ui_paper', 3), flat=True); v.box(28, 5, 18, 40, 12, 20, ('leather', 3)); v.box(29, 5, 19, 39, 12, 20, ('ui_paper', 4), flat=True); v.box(34, 5, 19, 35, 12, 20, ('ui_paper', 1), flat=True); [v.box(11 + (k % 2), 7 + k * 2, 18, 20, 8 + k * 2, 19, ('ui_paper', 1), flat=True) for k in range(3)]; v.cyl(46, 9, 2.2, 18, 24, ('magic_teal', 2), glow=True); v.cyl(46, 9, 2.4, 24, 26, L_); v.cyl(53, 10, 2, 18, 22, ('ink', 2)); v.rod((53, 10, 21), (56, 9, 29), .6, ('cloth_white', 4)); d = done(v, shadow=False); p.put(d, 37 - d.w / 2, 72 - d.h + 1)
    l = Pic(74, 74); l.box(9, 36, 16, 45, 'light_warm:2'); l.box(8, 34, 17, 36, 'iron:4'); l.box(8, 45, 17, 47, 'iron:3'); l.px([(11, 33), (12, 32), (13, 33)], 'iron:4'); l.edge('ink:1'); p.put(l, 0, 2); p.shade(37, 70, 28, 2.6); return p.trim()
@piece('wa_specimens', (1, 1), 'candle', (12, 12), solid=False)
def _():
    """A crate of specimen jars. Something in one of them has grown a face."""
    v = Vox(2, 1, 24); v.box(3, 4, 0, 29, 14, 8, W_, seam=('x', 7)); v.box(3, 13, 4, 29, 15, 5, D_)
    for x, c in ((8, 'magic_teal'), (16, 'magic_pink'), (24, 'magic_green')): v.cyl(x, 9, 3.3, 8, 17, ('ice', 3)); v.cyl(x, 9, 3.4, 17, 19, L_); v.box(x - 2, 11, 9, x + 2, 13, 14, (c, 3), glow=True)
    p = done(v); x, y = spot(v, p, 15, 12, 12); p.px([(x, y), (x + 2, y), (x + 1, y + 1)], 'ink:0'); return p.trim()


# ------------------------------------------------------------------ the Honesty Market
def stall(ramp, dot, goods, cloth):
    p = Pic(80, 88); v = Vox(4, 1, 30); v.box(4, 3, 0, 60, 14, 13, W_, seam=('x', 7)); v.box(2, 2, 13, 62, 16, 16, L_); v.box(4, 13, 4, 60, 15, 13, cloth); [v.box(x, 14, 4, x + 3, 15, 13, ('cloth_white', 4), flat=True) for x in range(8, 60, 8)]; goods(v); b = done(v, shadow=False); stalk(p, 12, 84, 34, 7, flare=1.4); stalk(p, 68, 84, 34, 7, flare=1.4); p.put(b, 40 - b.w / 2, 86 - b.h); cap(p, 40, 36, 38, 27, ramp, dots=((-.66, -.28, 3.4), (-.36, -.62, 4.4), (.02, -.36, 3.4), (.2, -.8, 3.6), (.52, -.48, 4), (.8, -.18, 2.2)), dot=dot)
    for X, l, c in ((20, 8, 'magic_teal'), (40, 11, 'magic_gold'), (58, 7, 'magic_pink')): q = Pic(80, 88); y0 = 42; q.box(X, y0, X + 1, y0 + l, 'straw:2'); q.mask(q.ell(X + .5, y0 + l + 4, 4, 4.6), (c, 2)); q.mask(q.ell(X, y0 + l + 3.4, 2.6, 3), (c, 4)); q.edge((c, 0)); p.put(q, 0, 0)      # spore lanterns
    p.shade(40, 84.5, 34, 2.8); return p.trim()
@piece('wa_stall_a', (3, 1), 'glowshroom', (39, 50), 1.2)
def _():
    def goods(v):
        for x, h, c in ((9, 6, 'magic_green'), (16, 8, 'cloth_blue'), (23, 5, 'cloth_red')): v.cyl(x, 8, 2.8, 16, 16 + h, (c, 3)); v.cyl(x, 8, 1.6, 16 + h, 18 + h, L_)
        v.box(30, 5, 16, 46, 14, 18, ('straw', 3)); [v.ell(x, 9, 19.5, 2.8, 2.6, 2.4, ('petal_red', 3)) or v.box(x - 1, 9, 16, x + 1, 11, 18, ('fur_cream', 4)) for x in (33, 38, 43)]; v.box(50, 6, 16, 58, 13, 20, ('cloth_yellow', 3)); v.box(50, 6, 20, 58, 13, 21, ('cloth_yellow', 4))
    return stall('crystal_violet', 'cloth_white:4', goods, ('cloth_purple', 2))
@piece('wa_stall_b', (3, 1), 'glowshroom', (39, 50), 1.2)
def _():
    def goods(v):
        v.box(7, 5, 16, 24, 14, 18, ('straw', 3)); [v.ell(x, y, 19.4, 2.4, 2.2, 2.6, ('wheat', 4)) for x, y in ((10, 9), (15, 8), (20, 10), (13, 11))]; [v.box(29 + k, 6, 16 + k * 3, 43 - k, 13, 19 + k * 3, ((('cloth_teal', 3), ('cloth_orange', 3), ('cloth_white', 3))[k])) for k in range(3)]; v.cyl(52, 9, 4.6, 16, 19, ('clay', 3)); [v.rod((52, 9, 18), (52 + a, 9 + b, 27), .7, ('leaf', 3)) for a, b in ((-3, 0), (0, 1), (3, 0))]; [v.ell(52 + a, 9 + b, 28, 2, 1.8, 1.8, ('petal_violet', 4)) for a, b in ((-3, 0), (0, 1), (3, 0))]
    return stall('crystal_blue', 'magic_teal:4', goods, ('cloth_teal', 2))
@piece('wa_honestjar', (1, 1), 'candle', (15, 12), solid=False)
def _():
    """A jar half full of coins on a stool, and a card with a drawing: a coin, an arrow, a jar."""
    v = Vox(2, 1, 30); [v.box(x, y, 0, x + 2, y + 2, 9, D_) for x in (4, 18) for y in (4, 12)]; v.box(2, 3, 9, 22, 15, 11, L_); v.cyl(12, 9, 5, 11, 22, ('ice', 3)); v.cyl(12, 9, 5.2, 12, 17, ('gold', 4)); v.cyl(12, 9, 4.2, 22, 24, ('ice', 4)); p = done(v); q = Pic(p.w + 4, p.h); q.put(p, 0, 0); s = Pic(q.w, q.h); s.box(24, q.h - 30, 26, q.h - 3, 'wood:3'); s.box(17, q.h - 34, 34, q.h - 22, 'ui_paper:4'); s.edge('ink:1'); s.mask(s.ell(21, q.h - 28, 2.2, 2.2), 'gold:3'); s.px([(23, q.h - 28), (24, q.h - 28), (25, q.h - 28), (26, q.h - 28), (25, q.h - 29), (25, q.h - 27), (24, q.h - 30), (24, q.h - 26)], 'ink:2'); s.box(28, q.h - 30, 32, q.h - 25, 'cloth_blue:3'); q.put(s, 0, 0); x, y = spot(v, p, 9, 13, 15); q.px([(x, y), (x + 3, y - 1), (x + 5, y + 1), (x + 2, y + 2)], 'gold:5'); return q.trim()


# ------------------------------------------------------------------ the Moth Lamp
@piece('wa_mothlamp', (1, 1), 'lamp', (39, 28), 1.6)
def _():
    """A tall stalk with one round light at the top. Every moth in the zone knows it."""
    p = Pic(80, 122); stalk(p, 40, 118, 44, 9, flare=2.4, lean=0, ring=True); q = Pic(80, 122); x, y = q.grid(); d = np.hypot((x - 40) / 21, (y - 30) / 21); q.mask(d < 1, 'gold:4'); q.mask(d < .92, 'light_warm:2'); q.mask((np.hypot((x - 36) / 21, (y - 25) / 21) < .62), 'fire:5'); q.mask((d < 1) & (x + y > 90), 'gold:4'); q.mask((d < 1) & (x + y > 97), 'gold:3'); [q.mask((d < .96) & (np.abs(x - 40 - k * 9 * np.sqrt(np.clip(1 - ((y - 30) / 21) ** 2, 0, 1))) < .6), 'gold:4') for k in (-2, -1, 0, 1, 2)]; q.edge('gold:0'); p.put(q, 0, 0); cap(p, 40, 15, 20, 13, 'leaf_autumn', dots=((-.4, -.4, 2.6), (.3, -.55, 2.4)), lip=.2); shroom(p, 24, 118, 16, 4, 8, 6, 'leaf_autumn', ((0, -.5, 1.6),)); shroom(p, 57, 119, 10, 4, 7, 5, 'leaf_autumn', ((-.2, -.5, 1.4),)); p.shade(40, 118.5, 15, 2.6); return p.trim()
@move('wa_moth', .11)
def _(): return moths(11, 12)
def moths(a, b, look_=0):
    im = [beast('puff_moth', k, look_, crop=False) for k in (a, b)]; bx = [i.getbbox() for i in im]; x0, y0, x1, y1 = min(q[0] for q in bx), min(q[1] for q in bx), max(q[2] for q in bx), max(q[3] for q in bx); return [Pic(0, 0, i.crop((x0, y0, x1, y1 + 1))) for i in im]
@move('wa_moth_side', .12)
def _(): return moths(0, 1)


# ------------------------------------------------------------------ Off Duty
@piece('wa_guard', (3, 1), 'glowshroom', (40, 60), .8)
def _():
    """A suit of armor sitting against a stalk where it sat down, a very long time ago. Small lights grow out of it."""
    p = Pic(92, 118); stalk(p, 46, 112, 40, 20, flare=1.7, ring=True); cap(p, 46, 44, 44, 34, 'crystal_blue', dots=((-.6, -.3, 4), (-.3, -.68, 5), (.12, -.8, 4), (.42, -.44, 4.6), (.76, -.2, 3), (-.02, -.3, 3)), dot='magic_teal:4'); s = Pic(92, 118); x, y = s.grid(); S_ = 'steel'
    s.poly(chaikin([(32, 74), (54, 74), (58, 86), (54, 102), (34, 102), (30, 86)], 2), (S_, 2)); m = s.solid(); s.mask(m & (x < 42), (S_, 3)); s.mask(m & (x < 37), (S_, 4)); s.mask(m & (x > 52), (S_, 1)); s.line([(43, 76), (43, 100)], (S_, 1)); s.box(32, 96, 56, 99, 'leather:2'); s.box(41, 95, 46, 100, 'brass:3'); s.edge('ink:1'); p.put(s, 0, 0)
    for sx in (-1, 1):
        q = Pic(92, 118); X = 43 + sx * 13; q.line([(X - 2, 80), (X + sx * 4 - 2, 90), (X - sx * 1 - 2, 98)], (S_, 3 if sx < 0 else 2), w=6); q.mask(q.ell(X, 78, 6, 5.4), (S_, 3)); q.mask(q.ell(X - 1, 76.6, 4, 3), (S_, 4)); q.edge('ink:1'); p.put(q, 0, 0); q = Pic(92, 118); q.line([(43 + sx * 6 - 3, 102), (43 + sx * 15 - 3, 99), (43 + sx * 21 - 3, 107)], (S_, 3 if sx < 0 else 2), w=7); q.mask(q.ell(43 + sx * 15, 100, 4.6, 4.4), (S_, 4)); q.box(43 + sx * 22 - 5, 107, 43 + sx * 22 + 5 + (2 if sx > 0 else 0), 113, (S_, 2)); q.box(43 + sx * 22 - 5, 107, 43 + sx * 22 + 5, 109, (S_, 4)); q.edge('ink:1'); p.put(q, 0, 0)
    h = Pic(92, 118); a = .22; h.poly(turn([(-9, 8), (-9, -4), (-5, -10), (5, -10), (9, -4), (9, 8), (4, 11), (-4, 11)], a, 45, 64), (S_, 3)); h.poly(turn([(-9, 8), (-9, -4), (-5, -10), (-2, -10), (-4, 11)], a, 45, 64), (S_, 4)); h.poly(turn([(5, -10), (9, -4), (9, 8), (6, 10)], a, 45, 64), (S_, 1)); h.poly(turn([(-7, -2), (7, -2), (7, 1), (-7, 1)], a, 45, 64), 'ink:0'); [h.px(turn([(k, 5), (k, 7)], a, 45, 64), 'ink:1') for k in (-4, -1, 2, 5)]; h.poly(turn([(-1, -10), (1, -10), (6, -15), (-1, -17), (-9, -13)], a, 45, 64), 'cloth_red:2'); h.edge('ink:1'); p.put(h, 0, 0)
    w = Pic(92, 118); w.line([(20, 108), (70, 100)], (S_, 4), w=2); w.line([(20, 110), (70, 102)], (S_, 2)); w.line([(70, 96), (72, 107)], 'brass:3', w=2); w.line([(72, 101), (80, 100)], 'leather:3', w=2); w.edge('ink:1'); p.put(w, 0, 0)
    for X, F, hh, r, c in ((36, 77, 6, 4, 'magic_teal'), (54, 82, 5, 3.4, 'magic_teal'), (31, 95, 4, 3, 'magic_green'), (50, 58, 5, 3.4, 'magic_teal'), (24, 112, 8, 4, 'magic_green'), (66, 113, 10, 5, 'magic_teal'), (72, 113, 5, 3, 'magic_green')): q = Pic(92, 118); q.box(X - 1, F - hh, X + 1, F, 'cloth_white:3'); q.mask(q.ell(X, F - hh, r, r * .8) & (q.grid()[1] < F - hh + 1), (c, 3)); q.mask(q.ell(X - .8, F - hh - .8, r * .5, r * .36), (c, 4)); q.edge((c, 0)); p.put(q, 0, 0)
    p.shade(44, 112.5, 34, 2.8); return p.trim()


# ------------------------------------------------------------------ the Fish Bowl
@piece('wa_fishbowl', (5, 2), 'glowshroom', (58, 24), 1.6)
def _():
    """A great cap that grew the wrong way up, filled with rain, and somebody put fish in it."""
    p = Pic(120, 84); x, y = p.grid(); C_ = 'crystal_pink'; q = Pic(120, 84); m = (y > 26) & (np.abs((x - 60) / 56) ** 2.3 + ((y - 26) / 45) ** 2 < 1); u = (x - 60) / 56; w = (y - 26) / 45; v = -.62 * u - .62 * (w - .35) + .28 * np.sqrt(np.clip(1 - u * u - w * w * .8, 0, 1)); q.mask(m, (C_, 1)); q.mask(m & (v > -.12), (C_, 2)); q.mask(m & (v > .26), (C_, 3)); q.mask(m & (v > .62), (C_, 4)); q.mask(m & (v < -.5), (C_, 0))
    for a, b, r in ((-.74, .34, 3.4), (-.44, .56, 5), (-.12, .42, 4.6), (.2, .68, 4.8), (.46, .40, 4.6), (.76, .32, 3), (-.2, .84, 3), (.56, .72, 2.6)): X, Y = 60 + a * 56, 26 + b * 45; q.mask(q.ell(X, Y, r, r * .8) & m, 'cloth_white:4'); q.mask(q.ell(X, Y, r, r * .8) & ~q.ell(X - .8, Y - .8, r, r * .8) & m, 'cloth_white:2')
    q.mask(q.ell(60, 25, 57, 17), 'cloth_white:3'); q.mask(q.ell(60, 25, 57, 17) & (y > 34), 'cloth_white:4'); g = q.ell(60, 24.6, 53.4, 14.8); q.mask(g, 'cloth_white:1'); q.mask(g & (np.mod(np.floor(np.arctan2((y - 24.6) / 14.8, (x - 60) / 53.4) * 26), 2) < 1), 'cloth_white:2'); q.edge((C_, 0)); q.mask(q.ell(60, 26, 50, 12.6), 'water_teal:1'); q.mask(q.ell(60, 27, 49, 11.8), 'water_teal:3'); q.mask(q.ell(60, 27.6, 42, 9.4), 'magic_teal:0'); q.mask(q.ell(60, 28, 28, 5.8), 'magic_teal:1'); p.put(q, 0, 0); f = Pic(120, 84)
    f.px([(X + i, Y) for X, Y, l in ((22, 25, 7), (84, 21, 9), (40, 34, 6), (92, 31, 5), (54, 19, 6)) for i in range(l)], 'water_teal:6'); p.put(f, 0, 0); b = Pic(120, 84); b.poly(chaikin([(36, 79), (45, 64), (75, 64), (84, 79), (60, 82)], 2), 'cloth_white:2'); b.poly(chaikin([(36, 79), (45, 64), (56, 64), (50, 81)], 2), 'cloth_white:3'); b.edge('moss_fungal:0'); p.under(b.im, 0, 0); ladder(p, 104, 80, 98, 34, w=8, c='wood_light', gap=6); p.shade(60, 80, 38, 3); return p.trim()
KOI = """
o............
oo..ooowwoo..
.ooowwoooooo.
.ooowwooowooo
oo..ooowwoo..
o............
"""
@move('wa_koi', .17)
def _():
    """Three fish going round, one of them the other way."""
    out = []; n = 10; P1 = {'o': 'cloth_orange:3', 'w': 'cloth_white:4'}; P2 = {'o': 'cloth_white:4', 'w': 'cloth_red:3'}; P3 = {'o': 'gold:4', 'w': 'fire:3'}
    def fish(p, a, rx, ry, cw, pal):
        X, Y = 50 + math.cos(a) * rx, 13 + math.sin(a) * ry; dx = -math.sin(a) * cw; q = asc(KOI, pal); f = abs(dx); w = max(5, int(round(13 * max(.42, f)))); im = q.im.resize((w, 6), Image.NEAREST); im = im.transpose(Image.FLIP_LEFT_RIGHT) if dx < 0 else im; s = Pic(0, 0, im); d = Pic(p.w, p.h); d.mask(d.ell(X, Y + 3, w * .42, 1.8), 'water_teal:1'); p.put(d, 0, 0); p.put(s, X - w / 2, Y - 3)
    for f in range(n):
        p = Pic(100, 28); t = f / n * 2 * math.pi
        for a, r in sorted((((t, 38, 7.6, 1, P1), 0), ((t + 2.6, 34, 6.6, 1, P2), 0), ((-t + 1, 19, 3.6, -1, P3), 0)), key=lambda q: math.sin(q[0][0]) * q[0][2]): fish(p, *a)
        out.append(p)
    return out


# ------------------------------------------------------------------ the Carousel
@piece('wa_carousel', (5, 2), 'lamp', (57, 40), 1.35)
def _():
    """A merry-go-round under a cap: a round floor, a painted middle, bulbs round the rim. The animals are its own (wa_carousel_ride)."""
    p = Pic(116, 126); f = Pic(116, 126); x, y = f.grid(); f.mask(f.ell(58, 110, 50, 12.6), 'wood:1'); f.mask(f.ell(58, 106, 50, 12.6), 'wood_light:3'); f.mask(f.ell(58, 106, 50, 12.6) & (np.mod(np.arctan2((y - 106) / 12.6, (x - 58) / 50) * 28 / (2 * math.pi), 1) < .5), 'wood_light:4'); f.mask(f.ell(58, 106, 50, 12.6) & ~f.ell(58, 106, 47, 11.4), 'cloth_red:3'); f.edge('ink:1')
    for k in range(13): a = math.pi * (k + .5) / 13; X, Y = 58 + math.cos(a) * 49, 111 + math.sin(a) * 12; f.poly([(X - 3, Y - 3), (X + 3, Y - 3), (X, Y + 2)], ('cloth_yellow:3', 'cloth_teal:3')[k % 2])
    p.put(f, 0, 0); m = Pic(116, 126); m.box(47, 46, 69, 104, 'cloth_white:4'); m.mask(m.ell(58, 104, 11, 3), 'cloth_white:4'); [m.box(47 + k * 5.5, 46, 47 + k * 5.5 + 2.6, 106, ('cloth_red:3', 'cloth_teal:3')[k % 2]) for k in range(4)]; m.box(64, 46, 69, 105, 'cloth_white:2'); m.mask(m.ell(58, 72, 6.6, 8), 'gold:3'); m.mask(m.ell(58, 72, 5, 6.4), 'ice:4'); m.px([(55, 69), (56, 68), (57, 67), (56, 70)], 'cloth_white:4'); m.box(46, 88, 70, 91, 'gold:3'); m.box(46, 88, 70, 89, 'gold:5'); m.edge('ink:1'); p.put(m, 0, 0)
    cap(p, 58, 44, 55, 40, 'petal_red', dots=((-.8, -.2, 4), (-.6, -.52, 5.4), (-.3, -.3, 4.4), (-.24, -.76, 5.4), (.08, -.5, 5), (.3, -.84, 3.6), (.42, -.28, 4.6), (.6, -.56, 4.6), (.82, -.2, 3.4)), hue=(0, 3), line='petal_red:0'); s = Pic(116, 126)
    for k in range(15): a = math.pi * (k + .5) / 15; X, Y = 58 + math.cos(a) * 52.6, 46 + math.sin(a) * 9.6; c = ('gold:4', 'cloth_red:3')[k % 2]; s.poly([(X - 4, Y - 3), (X + 4, Y - 3), (X + 3, Y + 3), (X, Y + 6), (X - 3, Y + 3)], c)
    s.edge('ink:1'); p.put(s, 0, 0); q = Pic(116, 126)
    for k in range(14): a = math.pi * (k + 1) / 15; X, Y = 58 + math.cos(a) * 53, 44 + math.sin(a) * 9.6; q.box(X - 1, Y - 1, X + 2, Y + 2, 'light_warm:2' if k % 2 else 'fire:5')
    q.edge('gold:0'); p.put(q, 0, 0); t = Pic(116, 126); t.box(57, 1, 59, 9, 'gold:3'); t.poly([(59, 1), (70, 4), (59, 7)], 'cloth_teal:3'); t.edge('ink:1'); r = Pic(116, 130); r.put(p, 0, 4); r.put(t, 0, 0); r.shade(58, 121, 48, 4); return r.trim()
def mount(kind, bob):
    """One of the animals, on its pole, facing right."""
    p = Pic(30, 60)
    if kind == 'snail': b = beast('tidepool_snail', 0)
    elif kind == 'beetle': b = beast('honey_beetle', 0)
    else: b = beast('rot_toad', 0)
    b = Pic(0, 0, b); k = Pic(30, 60); k.box(14, 0, 16, 58, 'gold:3'); k.box(14, 0, 15, 58, 'gold:5'); p.put(k, 0, 0); s = Pic(max(30, b.w), b.h); s.put(b, (s.w - b.w) / 2, 0); im = s.im if s.w <= 30 else s.im.crop(((s.w - 30) // 2, 0, (s.w - 30) // 2 + 30, s.h)); p.put(im, 0, 52 - b.h - bob); q = Pic(30, 60); Y = 52 - bob - b.h * .52; q.box(10, Y - 4, 20, Y - 1, 'cloth_red:3'); q.box(10, Y - 4, 20, Y - 3, 'cloth_red:4'); q.edge('gold:1'); p.put(q, 0, 0) if False else None; return p
@move('wa_carousel_ride', .22)
def _():
    """The animals going round, those behind the painted middle hidden by it: eight steps of half a turn, and there are two of each."""
    kinds = ('snail', 'beetle', 'snail', 'beetle'); out = []; n = 8; F_ = Pic(116, 70); xx, yy = F_.grid(); hem = yy + 51 < 57 + 9.6 * np.sqrt(np.clip(1 - ((xx - 58) / 54) ** 2, 0, 1))
    for f in range(n):
        p = Pic(116, 70); L = []
        for i, k in enumerate(kinds): a = i * math.pi / 2 + f / n * math.pi + .2; L.append((math.sin(a), 58 - math.cos(a) * 37, k, int(round(2 + 2 * math.sin(a * 2 + i)))))
        for s, X, k, bob in sorted(L):
            m = mount(k, bob); y0 = int(round(1 + s * 9)); a = np.array(m.im)
            if s < 0: xs = np.arange(30) + int(round(X - 15)); a[:, (xs >= 46) & (xs <= 70)] = 0      # behind the middle
            p.put(Image.fromarray(a), X - 15, y0)
        a = np.array(p.im); a[hem] = 0; p.im = Image.fromarray(a); out.append(p)
    return out
