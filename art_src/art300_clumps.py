"""1.20.0: the small plants of the open country. They used to be single tufts and flowers twelve pixels wide, eighty thousand of them, spread evenly over
everything, and the ground read as noise. Now each is a clump you can see is a clump (a tussock, a bed of daisies, a fern, a ring of mushrooms), two or three
tiles of one, in a few looks, and they stand together in patches with open ground between (art283_strew.py sows them). A clump gives what the single ones
that stood there gave ("picks" in its entry in data/props.json).
    python3 art300_clumps.py look [grounds]    draws them to /tmp/country/clumps.png on the ground they stand on, and the flat ones to /tmp/country/flat300.png
    python3 art300_clumps.py                   writes assets/world/clumps.png and their entries in data/props.json
What lies flat (beds of flowers and leaves painted into the ground, the deeper grass under a patch) is art283_country.py's to install; it is painted here."""
import json, math, os, random, sys
import numpy as np
from PIL import Image
from art171_trees import Pic, ramp, crown, leaf_field, RAMP, R
def rr(*spec): return [tuple(int(RAMP[c.split(':')[0]][int(c.split(':')[1])][i:i + 2], 16) for i in (1, 3, 5)) for c in spec]
def fld(w, h, seed, cell=11):
    r = np.random.RandomState(seed); a = r.rand(h // cell + 3, w // cell + 3); ys = np.arange(h) / cell; xs = np.arange(w) / cell; i, j = ys.astype(int), xs.astype(int); f, g = ys - i, xs - j; f = f * f * (3 - 2 * f); g = g * g * (3 - 2 * g)
    return (a[np.ix_(i, j)] * (1 - g) + a[np.ix_(i, j + 1)] * g) * (1 - f)[:, None] + (a[np.ix_(i + 1, j)] * (1 - g) + a[np.ix_(i + 1, j + 1)] * g) * f[:, None]
def lim(a, lo, hi): return max(lo, min(hi, a))
W_, H_ = 42, 30                                                        # every clump's cell
FOOT = H_ - 4

# ---------------------------------------------------------------- the pieces
def done(p, d, l, more=None):
    D = {1: d}; L_ = {1: l}
    for k, (a, b) in (more or {}).items(): D[k] = a; L_[k] = b
    p.outline(D, L_); return p
def hem(p, g, seed, n=6, hi=4.5, lo=1, x0=6, x1=None):
    """Short grass in front of a clump's foot, so it grows out of the ground and does not stand on it."""
    r = random.Random(seed); x1 = x1 or p.w - 6
    for i in range(n):
        x = x0 + (x1 - x0) * (i + .5) / n + r.uniform(-1.6, 1.6); edge = abs(x - p.w / 2) / (p.w / 2); y = FOOT + 1.4 - edge * edge * 2.2; H = r.uniform(.55, 1.) * hi
        for b in (-1, 0, 1):
            for k in range(int(H) - abs(b)): p.px(x + b * (1 + .5 * k / H), y - k, g[lim(lo + int(k > H * .35) + int(k > H * .7), 0, len(g) - 1)], 9)
def tussock(seed, g, tip=None, hi=18., wide=.20, open_=1.12, base=1):
    """Grass out of one root: three rows of blades, the far ones dark, the near ones over them and lit, all leaning out from the middle and hanging over at the ends."""
    r = random.Random(seed * 7 + 3); p = Pic(W_, H_); cx = W_ / 2 - .5; m = len(g) - 1; sway = r.uniform(-.10, .10); one = (seed * 5) % 7
    for row, (n, tall_, tone) in enumerate(((9, 1.0, base), (9, .86, base + 1), (8, .62, base + 2))):
        us = [-1 + 2 * (i + .5) / n + r.uniform(-.10, .10) for i in range(n)]
        for i in sorted(range(n), key=lambda i: -abs(us[i])):             # the outer ones first: those in the middle stand before them
            u = us[i]; L = hi * tall_ * (.98 - .18 * abs(u) ** 1.6 - .12 * (abs(u) < .16)) * r.uniform(.82, 1.05) * (.80 if (i + one) % 4 == 0 else 1); a = u * open_ + sway + r.uniform(-.05, .05); x0 = cx + u * W_ * wide; y0 = FOOT - 2.6 + row * 1.5 - abs(u) * 1.4
            for k in range(int(L) + 1):
                t = k / L; X = x0 + math.sin(a) * k * (.74 + .40 * t); Y = y0 - math.cos(a) * k + abs(math.sin(a)) * t * t * L * .44; s_ = tone + int(t > .36) + int(t > .70) - int(u > .46) + int(u < -.52 and t > .5)
                p.px(X, Y, g[lim(s_, 0, m)], 1)
                if t < .60: p.px(X + 1, Y, g[lim(s_ - 1, 0, m)], 1)
            if tip is not None and row == 0 and i % 2 == 0:
                for k in range(5): p.px(X + math.sin(a) * k * .8 + (k % 2) * .7, Y - (1 - abs(a) * .5) * k, tip[lim(4 - (k < 2) - int(u > .4), 0, len(tip) - 1)], 2)
    return p
def cushion(seed, c, k=0, lift=0., leaf=(3, 2)):
    """A low mass of leaves, lump by lump, with leaves standing out of its edge: three shapes of it."""
    r = random.Random(seed * 3 + 11); p = Pic(W_, H_); f = FOOT + .5; m = len(c) - 1
    B = [[(21, 8.6, 7.5, 5.4), (12, 6.8, 6.6, 4.6), (30, 7.0, 6.6, 4.6), (6.5, 4.0, 4.2, 3.4), (36, 4.0, 4.2, 3.4), (16.5, 4.6, 6.4, 4.2), (26, 4.4, 6.4, 4.2)], [(16, 8.4, 7.2, 5.4), (26, 7.0, 7, 4.8), (8, 5.4, 5.2, 4.2), (34, 4.6, 5.2, 3.8), (13, 4.2, 6, 4), (22, 4.4, 6.4, 4.2), (30, 3.8, 5.4, 3.6)],
         [(27, 8.6, 7.2, 5.4), (16, 7.0, 7, 4.8), (35, 5.2, 5.2, 4.2), (8, 4.6, 5.2, 3.8), (29, 4.2, 6, 4), (20, 4.4, 6.4, 4.2), (12, 3.8, 5.4, 3.6)]][k % 3]
    crown(p, [(x, f - y - lift, a, b) for x, y, a, b in B], c, seed + 40, 0, 1, leaf=leaf, rough=.34, grain=.30, whole=.30, bias=-.02); body = p.z == 1
    for x in range(3, W_ - 3):                                             # leaves that stand clear of the edge
        ys = np.nonzero(body[:, x])[0]
        if len(ys) and r.random() < .46:
            s_ = -1 if x < W_ / 2 else 1; y = ys[0]; t = 4 if x < W_ * .55 else 3; p.px(x, y - 1, c[lim(t, 0, m)], 1); r.random() < .5 and p.px(x + s_, y - 1 - int(r.random() < .5), c[lim(t + 1, 0, m)], 1)
    return p
# blossoms, a pixel at a time: 1 to 5 the petal's shades (5 the lightest), y the eye, d a dark throat
BLOOM = {
    'daisy': ('.5.4.', '55453', '.4y4.', '45343', '.3.2.'), 'small': ('.5.', '5y3', '.3.'), 'puff': ('.554.', '55443', '54432', '.432.'), 'cup': ('5.5.3', '55443', '54432', '.432.', '..s..'), 'poppy': ('.554.', '55443', '54d32', '.432.'), 'star': ('..5..', '.554.', '55y43', '.443.', '..3..'),
    'bell': ('.54.', '5443', '5432', '4.3.'), 'plate': ('.55454.', '5445343', '.s.s.s.', '..sss..'), 'cross': ('.55.', '5y43', '5443', '.32.'), 'drop': ('.s.', '55.', '554', '543', '.3.')}
def bloom(p, x, y, kind, c, eye, stem, part=3):
    B = BLOOM[kind]; m = len(c) - 1; x0 = int(round(x - len(B[0]) / 2)); y0 = int(round(y - len(B) / 2))
    for j, row in enumerate(B):
        for i, q in enumerate(row):
            if q == '.': continue
            if q == 'y': p.px(x0 + i, y0 + j, eye, part)
            elif q == 'd': p.px(x0 + i, y0 + j, c[0], part)
            elif q == 's': p.px(x0 + i, y0 + j, stem, 1)
            else: p.px(x0 + i, y0 + j, c[lim(m - (5 - int(q)), 0, m)], part)
def bed(seed, leaf, petals, kind, n=11, eye=None, lift=3., gap=5.2, leafy=(3, 2), bank=0., bud=.34):
    """Flowers grown together: one mass of leaves, the blossoms over it at different heights and some of them only half open."""
    r = random.Random(seed * 13 + 5); c = petals; eye = eye or ramp('petal_yellow')[2]; p = cushion(seed, leaf, seed % 3, bank, leafy); body = p.z == 1; at = []; m = len(leaf) - 1
    top = [int(np.argmax(body[:, x])) if body[:, x].any() else H_ for x in range(W_)]
    for _ in range(1400):
        if len(at) >= n: break
        x = r.uniform(4, W_ - 4)
        if top[int(x)] >= H_ - 6: continue
        y = r.uniform(top[int(x)] - lift, FOOT - 4.)
        if all(((x - a) / 1.10) ** 2 + ((y - b) * 1.30) ** 2 > gap * gap for a, b, _k in at): at.append((x, y, 'small' if r.random() < bud and kind not in ('bell', 'drop', 'plate') else kind))
    for x, y, k in sorted(at, key=lambda t: t[1]):
        if y < top[int(x)]: [p.px(x, yy, leaf[lim(2 + int(yy < top[int(x)]), 0, m)], 1) for yy in range(int(y) + 2, top[int(x)] + 3)]
        else: [p.px(x + d, y + 2.8 - abs(d) * .4, leaf[1], 1) for d in (-1.5, -.5, .5, 1.5, 2.2)]      # and a little shade under those that lie on the leaves
        bloom(p, x, y, k, c, eye, leaf[lim(4, 0, m)])
    return p
def fern(seed, g, L0=19.):
    """Five fronds out of one crown, arching up and over, each cut like a saw along both edges and drawn to a point, with ground to be seen between their ends."""
    r = random.Random(seed * 17 + 1); p = Pic(W_, H_); m = len(g) - 1; cx = W_ / 2 - .5; fy = FOOT - 1.; k = seed % 4
    A = [[(-.30, 0), (.30, 0), (-.08, 1), (-.60, 1), (.56, 1), (-1.0, 2), (1.0, 2)], [(-.36, 0), (.24, 0), (.14, 1), (-.52, 1), (.68, 1), (-1.0, 2), (1.04, 2)], [(-.24, 0), (.40, 0), (-.18, 1), (.42, 1), (-.72, 1), (.94, 2), (-1.06, 2)], [(-.32, 0), (.32, 0), (.02, 1), (-.62, 1), (.62, 1), (1.02, 2), (-.98, 2)]][k]
    for u, near in A:
        u += r.uniform(-.04, .04); a = abs(u); L = L0 * r.uniform(.94, 1.04) * (.62 if near == 0 else .90 if a < .2 else 1); tone = 0 if near == 0 else 2; x0, y0 = cx + u * 2., fy + near * .4; P = {}; last = None; walk = r.uniform(0, 3)
        x1, y1 = cx + u * L * .40, fy - L * (1.10 - .36 * a); x2, y2 = cx + u * L * (1.02 if a > .8 else 1.10), fy - L * (1.02 - .92 * a ** 1.7)
        for q_ in range(121):
            t = q_ / 120; X = (1 - t) ** 2 * x0 + 2 * t * (1 - t) * x1 + t * t * x2; Y = (1 - t) ** 2 * y0 + 2 * t * (1 - t) * y1 + t * t * y2
            if last is None: last = (X, Y); continue
            dx, dy = X - last[0], Y - last[1]; q = math.hypot(dx, dy); walk += q; last = (X, Y)
            if q < .001: continue
            dx, dy = dx / q, dy / q; f_ = (t - .16) / .26 if t < .42 else (1 - t) / .58 if t > .42 else 1; w = max(0., 2.9 * max(0, f_) ** .7) * (1.18 - .95 * ((walk / 3.) % 1.)) if t > .16 else .4
            for s_ in (-1, 1):
                nx, ny = -dy * s_, dx * s_; up = ny < -.12 or (abs(ny) <= .12 and nx < 0)
                for e in np.arange(0, w + .01, .5):
                    if e < .5: P[(int(X), int(Y))] = tone + 1
                    else: P.setdefault((int(X + nx * e + dx * e * .8), int(Y + ny * e + dy * e * .8)), tone + (2 if up else 0))
        for (x, y) in P:
            for d, e in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                if (x + d, y + e) not in P and 0 <= x + d < W_ and 0 <= y + e < H_ and p.z[y + e, x + d]: p.px(x + d, y + e, g[0], 1)
        for (x, y), s_ in P.items(): p.px(x, y, g[lim(s_, 0, m)], 1)
    return p
def shrooms(seed, cap, stem, spots=None, glow=None, tall=1., bell=False):
    """Mushrooms come up together: big ones and small, the near ones in front."""
    r = random.Random(seed * 19 + 2); p = Pic(W_, H_); S = [[(13, -3, 5.2, 9), (27, -4, 6.4, 12), (20, 0, 4.0, 5), (34, -1, 3.8, 6), (7, 0, 3.0, 4)], [(20, -4, 6.6, 13), (31, -2, 4.6, 8), (10, -2, 4.4, 7), (26, 1, 3.4, 4), (15, 1, 2.8, 3)], [(12, -4, 5.8, 11), (29, -3, 5.4, 10), (21, -1, 4.2, 6), (35, 0, 2.9, 4), (6, 0, 2.8, 3)]][seed % 3]; m = len(cap) - 1; ms = len(stem) - 1
    for x, dy, R_, H in S:
        f = FOOT + dy; H = H * tall; w = max(1, int(R_ * .42))
        for k in range(int(H) + 1):
            for d in range(-w, w + 1): p.px(x + d * (1 + .16 * (k < 2)), f - k, stem[lim(ms - 1 - (d > 0) - int(d == w) + int(d == -w), 0, ms)], 2)
        cy = f - H; ry = R_ * (.74 if not bell else 1.05)
        for yy in range(int(cy - ry - 1), int(cy + 3)):
            for xx in range(int(x - R_ - 1), int(x + R_ + 2)):
                u, v = (xx + .5 - x) / R_, (yy + .5 - cy) / ry
                if v <= 0 and u * u + v * v < 1.04: d = -.50 * u - .62 * v; p.px(xx, yy, cap[lim(int(1.2 + d * 3.6 + .5), 1, m)], 3)
                elif 0 < v < .30 and abs(u) < .94: p.px(xx, yy, (glow or stem)[lim((2 if glow else 1) - int(u > .4), 0, 9)] if abs(u) < .80 else cap[1], 3)
        if spots:
            for a, b in ((-.42, -.55), (.18, -.72), (.52, -.34), (-.08, -.24)):
                if R_ > 3.6 or a < 0: p.px(x + a * R_, cy + b * ry, spots[-1], 3); R_ > 4.4 and p.px(x + a * R_ + 1, cy + b * ry, spots[-2], 3)
    return p
def heap(seed, cols, dark):
    """Leaves blown together against nothing in particular: each a leaf of its own, the light ones on top."""
    r = random.Random(seed * 23 + 9); p = Pic(W_, H_); f = FOOT + 1; k = seed % 3; C = [[(21, 14, 9)], [(17, 12, 8), (29, 9, 6)], [(25, 12, 9), (12, 8, 5)]][k]; L_ = []
    for cx, rx, ry in C:
        for _ in range(int(rx * ry * 1.7)): a = r.uniform(0, math.pi); d = r.random() ** .55; L_.append((cx + math.cos(a) * rx * d, f - math.sin(a) * ry * d - .4, d))
        for x in range(int(cx - rx), int(cx + rx) + 1):
            for y in range(int(f - ry * math.sqrt(max(0, 1 - ((x - cx) / rx) ** 2))), int(f) + 1): p.px(x, y, dark[1 + int((x + y * 2) % 5 == 0)], 1)
    for x, y, d in sorted(L_, key=lambda t: t[1] * .6 - t[2] * -2 + r.uniform(-3, 3)):
        c = r.choice(cols); m = len(c) - 1; lit = 1 if x < W_ / 2 + 3 else 0; t = lim(m - 2 + lit + int(y < f - 6) - int(y > f - 2), 1, m); s = r.choice((-1, 1))
        for a, b, q in ((-1, 0, 0), (0, 0, 0), (1, 0, -1), (0, -1, 1), (s, -1, 0), (0, 1, -1), (2 * s, 0, -1)): p.px(x + a, y + b, c[lim(t + q, 0, m)], 1)
    for i in range(4): x = r.choice((r.uniform(3, 9), r.uniform(33, 39))); y = f + r.uniform(-1, 1.6); c = r.choice(cols); [p.px(x + a, y + b, c[lim(len(c) - 2 + q, 0, len(c) - 1)], 1) for a, b, q in ((0, 0, 0), (1, 0, -1), (0, -1, 1), (-1, 0, 0))]
    return p
def cacti(seed):
    """Round cactus, three or four together, ribbed, a flower on the biggest."""
    r = random.Random(seed * 29); p = Pic(W_, H_); c = rr('leaf_teal:0', 'grass_swamp:2', 'grass_swamp:3', 'leaf_dark:4', 'leaf_dark:5', 'reed:4'); q = ramp('cloth_pink'); S = [[(15, -2, 8, 8.5), (28, -3, 6.6, 7), (22, 1, 4.6, 4.6)], [(25, -3, 8.4, 9), (12, -1, 6.4, 6.4), (34, 0, 4.2, 4.2)], [(20, -4, 7.6, 8.4), (10, 0, 5, 5), (31, -1, 6.4, 6.6), (24, 1, 3.6, 3.6)]][seed % 3]
    for x, dy, a, b in S:
        cy = FOOT + dy - b * .86
        for yy in range(H_):
            for xx in range(W_):
                u, v = (xx + .5 - x) / a, (yy + .5 - cy) / b
                if u * u + v * v < 1 and yy <= FOOT + dy + 1: d = -.55 * u - .60 * v; rib = int((math.asin(lim(u / max(.2, math.sqrt(max(.04, 1 - v * v))), -1, 1)) + 2) * 3.1) ; z_ = (math.asin(lim(u / max(.2, math.sqrt(max(.04, 1 - v * v))), -1, 1)) + 2) * 3.1 - rib; p.px(xx, yy, c[lim(int(2.7 + d * 2.3) - int(z_ < .30), 0, 5)], 1); (z_ >= .55 and z_ < .75 and yy % 3 == int(x) % 3 and a > 4) and p.px(xx, yy, ramp('sand')[7], 1)
        if a > 6: bloom(p, x - 1, cy - b + .5, 'poppy', q, ramp('petal_yellow')[3], c[3])
    return p
def thorn(seed, c, tip):
    """A low bush with no leaf on it: twigs out of one root, each forked."""
    r = random.Random(seed * 31 + 4); p = Pic(W_, H_); m = len(c) - 1
    def twig(x, y, a, L, t):
        for k in range(int(L)): x += math.sin(a) * .9; y -= math.cos(a) * .8; a += r.uniform(-.10, .10); p.px(x, y, c[lim(t + int(k > L * .6), 0, m)], 1); t > 1 and k < L * .5 and p.px(x + 1, y, c[lim(t - 1, 0, m)], 1)
        return x, y, a
    for i in range(11):
        a = -1.15 + 2.3 * i / 10 + r.uniform(-.1, .1); t = 1 + int(i % 3 > 0) + int(i % 3 > 1); x, y, a2 = twig(W_ / 2 + a * 5, FOOT, a, r.uniform(8, 13) * (1 - .1 * abs(a)), t)
        for s in (-1, 1): X, Y, _ = twig(x, y, a2 + s * r.uniform(.4, .75), r.uniform(4, 7), t); (r.random() < .6 and tip is not None) and [p.px(X + d, Y - e, tip[lim(len(tip) - 1 - d - e, 0, 9)], 3) for d in (0, 1) for e in (0, 1)]
    return p
def snowed(p, part=1, reach=12):
    """Snow lying on the top of whatever it is."""
    s = ramp('snow')
    for x in range(p.w):
        ys = np.nonzero(p.z[:, x] == part)[0]
        if len(ys) and ys[0] < FOOT - reach + 6: [p.px(x, ys[0] + j, s[7 - j - int(x > p.w * .62)], 5) for j in range(1 + (x * 7 % 5 > 1) + (x * 3 % 7 > 4)) if ys[0] + j in ys]
    return p

# ---------------------------------------------------------------- what grows where: ground -> {name: (painter of one look, how many looks, what it gives)}
G_ = lambda *s: rr(*s)
LEAF = {'meadow': G_('grass_meadow:0', 'grass_meadow:1', 'grass_meadow:2', 'leaf:3', 'leaf:4', 'leaf:5'), 'forest': G_('grass_forest:0', 'leaf_dark:0', 'leaf_dark:1', 'leaf_dark:2', 'leaf_dark:3', 'leaf_dark:5'), 'autumn': G_('grass_autumn:0', 'grass_autumn:1', 'grass_autumn:2', 'grass_autumn:4', 'grass_autumn:5', 'reed:4'),
        'coast': G_('leaf_teal:0', 'leaf_teal:0', 'leaf_teal:1', 'leaf_teal:2', 'leaf_teal:3', 'leaf_teal:4'), 'swamp': G_('grass_swamp:0', 'grass_swamp:1', 'grass_swamp:2', 'reed:1', 'reed:2', 'reed:3'), 'fungal': G_('moss_fungal:0', 'moss_fungal:1', 'moss_fungal:2', 'cloth_teal:2', 'cloth_teal:3', 'cloth_teal:4'),
        'steppe': G_('grass_steppe:0', 'grass_steppe:0', 'grass_steppe:1', 'grass_steppe:3', 'grass_steppe:4', 'grass_steppe:6'), 'desert': G_('grass_steppe:0', 'grass_swamp:3', 'grass_swamp:4', 'grass_swamp:5', 'reed:3', 'reed:4'), 'barrens': G_('bark_dark:0', 'bark_dark:1', 'grass_steppe:0', 'grass_steppe:1', 'grass_steppe:3', 'grass_steppe:4'),
        'crystal': G_('cloth_purple:0', 'cloth_purple:0', 'crystal_violet:0', 'cloth_purple:2', 'crystal_violet:2', 'crystal_violet:3'), 'tundra': G_('leaf_teal:0', 'leaf_teal:0', 'leaf_teal:1', 'leaf_teal:2', 'leaf_teal:3', 'ice:3')}
Y_ = ramp('petal_yellow'); WH = ramp('petal_white')
def frost(p, s): return snowed(p)
GROW = {
    'meadow': {'grass': (lambda s: tussock(s, G_('grass_meadow:0', 'grass_meadow:1', 'leaf:1', 'leaf:2', 'leaf:3', 'leaf:4', 'leaf:5')), 4, 'fiber'), 'daisy': (lambda s: bed(s, LEAF['meadow'], WH, 'daisy', 10), 3, 'fiber'), 'gold': (lambda s: bed(s, LEAF['meadow'], Y_, 'puff', 11), 3, 'fiber'),
               'poppy': (lambda s: bed(s, LEAF['meadow'], ramp('petal_red'), 'poppy', 10, lift=4), 3, 'fiber'), 'corn': (lambda s: bed(s, LEAF['meadow'], ramp('petal_blue'), 'star', 10), 3, 'fiber')},
    'forest': {'fern': (lambda s: fern(s, G_('grass_forest:0', 'leaf_dark:1', 'leaf_dark:2', 'cloth_green:2', 'cloth_green:3', 'cloth_green:4')), 4, 'fiber'), 'bell': (lambda s: bed(s, LEAF['forest'], ramp('petal_blue'), 'bell', 11, lift=4, gap=4.9), 3, 'fiber'), 'anemone': (lambda s: bed(s, LEAF['forest'], WH, 'cross', 11, lift=3), 3, 'fiber'),
               'cap': (lambda s: shrooms(s, G_('cloth_red:0', 'cloth_red:1', 'petal_red:2', 'cloth_red:3', 'petal_red:4'), ramp('cloth_white'), WH), 3, 'mushroom')},
    'autumn': {'grass': (lambda s: tussock(s, G_('rust:0', 'rust:1', 'leaf_autumn:2', 'leaf_autumn:3', 'leaf_autumn:4', 'leaf_autumn:5'), base=0), 4, 'fiber'), 'heap': (lambda s: heap(s, [ramp('leaf_autumn'), ramp('leaf_red'), ramp('leaf_gold')], ramp('rust')), 3, 'fiber'), 'aster': (lambda s: bed(s, LEAF['autumn'], ramp('petal_violet'), 'daisy', 10, lift=3), 3, 'fiber'),
               'gold': (lambda s: bed(s, LEAF['autumn'], ramp('leaf_gold'), 'puff', 11, lift=3), 3, 'fiber')},
    'coast': {'grass': (lambda s: tussock(s, G_('leaf_teal:0', 'leaf_teal:0', 'leaf_teal:1', 'leaf_teal:2', 'leaf_teal:3', 'sand:6'), rr('sand:3', 'sand:4', 'sand:5', 'sand:6', 'sand:7')), 4, 'fiber'), 'pink': (lambda s: bed(s, LEAF['coast'], ramp('cloth_pink'), 'puff', 11, lift=3), 3, 'fiber'), 'gold': (lambda s: bed(s, LEAF['coast'], Y_, 'cross', 11, lift=3, eye=ramp('petal_yellow')[0]), 3, 'fiber')},
    'swamp': {'fern': (lambda s: fern(s, G_('grass_swamp:0', 'grass_swamp:1', 'reed:0', 'reed:1', 'reed:2', 'reed:3')), 4, 'fiber'), 'white': (lambda s: bed(s, LEAF['swamp'], WH, 'cross', 11, lift=3), 3, 'fiber'), 'cap': (lambda s: shrooms(s, G_('cloth_red:0', 'cloth_red:1', 'petal_red:2', 'cloth_red:3', 'petal_red:4'), ramp('cloth_white'), WH), 3, 'mushroom')},
    'fungal': {'fern': (lambda s: fern(s, G_('moss_fungal:0', 'moss_fungal:1', 'cloth_teal:1', 'cloth_teal:2', 'cloth_teal:3', 'cloth_teal:4')), 4, 'fiber'), 'glow': (lambda s: bed(s, LEAF['fungal'], ramp('magic_blue'), 'bell', 11, lift=4, gap=4.9), 3, 'fiber'), 'lamp': (lambda s: bed(s, LEAF['fungal'], ramp('crystal_violet'), 'drop', 10, lift=4, gap=5.), 3, 'fiber'),
               'glowcap': (lambda s: shrooms(s, ramp('magic_teal'), ramp('cloth_white'), None, ramp('magic_green')[2:] + ramp('magic_green')[4:]), 3, 'glowcap')},
    'steppe': {'grass': (lambda s: tussock(s, G_('grass_steppe:0', 'grass_steppe:1', 'wheat:1', 'grass_steppe:4', 'wheat:3', 'wheat:4', 'wheat:5'), ramp('wheat')[1:]), 4, 'fiber'), 'gold': (lambda s: bed(s, LEAF['steppe'], Y_, 'daisy', 10, eye=ramp('bark')[2], lift=4), 3, 'fiber'), 'yarrow': (lambda s: bed(s, LEAF['steppe'], WH, 'plate', 7, lift=5, gap=6.6), 3, 'fiber')},
    'desert': {'grass': (lambda s: tussock(s, G_('grass_steppe:0', 'grass_steppe:1', 'grass_steppe:2', 'grass_steppe:4', 'grass_steppe:6', 'sand:7'), hi=15.), 4, 'fiber'), 'cactus': (cacti, 3, 'fiber'), 'gold': (lambda s: bed(s, LEAF['desert'], G_('cloth_orange:0', 'cloth_orange:1', 'cloth_orange:2', 'petal_yellow:2', 'petal_yellow:3'), 'daisy', 9, eye=ramp('bark')[1], lift=3), 3, 'fiber')},
    'barrens': {'grass': (lambda s: tussock(s, G_('bark_dark:0', 'bark_dark:1', 'bark_pale:0', 'bark_pale:1', 'bark_pale:2', 'bark_pale:3', 'sand:6'), hi=15.), 4, 'fiber'), 'thorn': (lambda s: thorn(s, G_('bark_dark:0', 'bark_dark:1', 'bark:2', 'bark_pale:1', 'bark_pale:2'), ramp('sand')[3:]), 3, 'fiber'), 'star': (lambda s: bed(s, LEAF['barrens'], ramp('petal_red'), 'star', 9, lift=3), 3, 'fiber')},
    'crystal': {'grass': (lambda s: tussock(s, G_('cloth_navy:0', 'cloth_navy:1', 'cloth_navy:3', 'cloth_navy:4', 'silver:2', 'silver:3', 'silver:4')), 4, 'fiber'), 'glow': (lambda s: bed(s, LEAF['crystal'], ramp('magic_teal'), 'star', 10, eye=ramp('petal_white')[4], lift=4), 3, 'fiber'), 'pink': (lambda s: bed(s, LEAF['crystal'], ramp('crystal_pink'), 'cup', 10, lift=4), 3, 'fiber'),
                'glowcap': (lambda s: shrooms(s, ramp('magic_teal'), ramp('silver'), None, ramp('magic_green')[2:] + ramp('magic_green')[4:]), 3, 'glowcap')},
    'tundra': {'grass': (lambda s: snowed(tussock(s, G_('leaf_teal:0', 'leaf_teal:0', 'leaf_teal:1', 'leaf_teal:2', 'leaf_teal:3', 'ice:3', 'snow:7'), hi=16.)), 4, 'fiber'), 'drop': (lambda s: bed(s, LEAF['tundra'], G_('ice:0', 'ice:1', 'ice:2', 'snow:7', 'petal_white:4'), 'drop', 12, lift=4, gap=4.8), 3, 'fiber'), 'blue': (lambda s: bed(s, LEAF['tundra'], ramp('petal_blue'), 'cross', 11, lift=3), 3, 'fiber')}}
EDGE = {'meadow': ('grass_meadow', 1), 'forest': ('grass_forest', 1), 'autumn': ('grass_autumn', 1), 'coast': ('grass_steppe', 2), 'swamp': ('grass_swamp', 1), 'fungal': ('moss_fungal', 1), 'steppe': ('grass_steppe', 1), 'desert': ('grass_steppe', 1), 'barrens': ('grass_steppe', 0), 'crystal': ('ground_crystal', 1), 'tundra': ('snow', 3)}
PICKS = {'fern': 3, 'grass': 3, 'cap': 3, 'glowcap': 3}                   # and 2 of everything else: a bed of flowers is mostly flowers
KIN = {'meadow': ['daisy', 'gold', 'poppy', 'corn'], 'forest': ['bell', 'anemone', 'bell'], 'autumn': ['aster', 'gold'], 'coast': ['pink', 'gold'], 'fungal': ['glow', 'lamp'], 'steppe': ['gold', 'yarrow'], 'desert': ['gold', 'gold'], 'barrens': ['star', 'star'], 'crystal': ['glow', 'pink'], 'tundra': ['drop', 'blue'], 'swamp': ['white']}      # the clump that goes with each bed of flowers painted on the ground (FLORA, in its order)
def paint(g, k, s):
    """One look of one clump, whole: the plant, its outline and the grass at its foot."""
    p = GROW[g][k][0](s * 3 + sum(map(ord, k)) % 3 * 0 + s); c = LEAF[g]; petal = p.z == 3
    q = {3: tuple(int(v * .52) for v in np.median(p.a[petal][:, :3], axis=0)) if petal.any() else c[0]}
    done(p, c[0], c[1], {2: (tuple(int(v * .55) for v in np.median(p.a[p.z == 2][:, :3], axis=0)),) * 2 if (p.z == 2).any() else (c[0], c[1]), 3: (q[3], q[3]), 5: (ramp('snow')[3], ramp('snow')[4])})
    e, lo = EDGE[g]; hem(p, ramp(e), s * 41 + len(k), 6 if g != 'tundra' else 4, lo=lo); return p
def all_(): return {'clump_%s_%s' % (g, k): [paint(g, k, s) for s in range(n)] for g, D in GROW.items() for k, (_, n, _g) in D.items()}
# which clump each of the old single plants is, by zone: for the plans drawn by hand ("grows" in props.json, read by IslePlan._put_at) and the small places (art300_scenes.py)
ANY = {'grass': 'meadow_grass', 'fern': 'forest_fern', 'drygrass': 'steppe_grass', 'flower_w': 'meadow_daisy', 'flower_y': 'meadow_gold', 'flower_r': 'meadow_poppy', 'flower_b': 'meadow_corn', 'flower_glow': 'fungal_glow', 'seagrass': 'coast_grass', 'frostgrass': 'tundra_grass', 'grass_russet': 'autumn_grass', 'mushrooms': 'forest_cap', 'glowshrooms': 'fungal_glowcap'}
OWN = {'forest': {'flower_w': 'forest_anemone', 'flower_b': 'forest_bell'}, 'fungal': {'fern': 'fungal_fern', 'flower_w': 'forest_anemone', 'flower_b': 'fungal_lamp'}, 'autumn': {'flower_y': 'autumn_gold', 'flower_r': 'autumn_aster', 'flower_b': 'autumn_aster'}, 'coast': {'drygrass': 'desert_grass', 'flower_y': 'coast_gold', 'flower_r': 'coast_pink'}, 'steppe': {'flower_y': 'steppe_gold', 'flower_w': 'steppe_yarrow'},
       'desert': {'drygrass': 'desert_grass', 'flower_y': 'desert_gold'}, 'barrens': {'drygrass': 'barrens_grass', 'flower_r': 'barrens_star'}, 'crystal': {'flower_glow': 'crystal_glow', 'flower_b': 'crystal_glow', 'flower_w': 'crystal_pink', 'glowshrooms': 'crystal_glowcap', 'grass': 'crystal_grass'}, 'tundra': {'flower_w': 'tundra_drop', 'flower_b': 'tundra_blue', 'grass': 'tundra_grass'}, 'swamp': {'fern': 'swamp_fern', 'flower_w': 'swamp_white', 'mushrooms': 'swamp_cap'}}
def img(p): return Image.fromarray(p.a, 'RGBA')

# ---------------------------------------------------------------- what lies flat: painted into the ground (art283_country.py puts these on its sheet)
UNDER = {'meadow': ('grass_meadow', 3), 'forest': ('grass_forest', 3), 'autumn': ('grass_autumn', 3), 'coast': ('sand', 3.5), 'swamp': ('grass_swamp', 3), 'fungal': ('moss_fungal', 3), 'steppe': ('grass_steppe', 3), 'desert': ('desert', 3), 'barrens': ('barrens', 3), 'tundra': ('snow', 5), 'crystal': ('ground_crystal', 2)}      # the ground's own ramp, and the shade just under the darkest the bare ground has
def shade(g, k):
    """A ramp by half steps."""
    k = round(k * 2) / 2; i = int(k); n = len(RAMP[g]) - 1; return ramp(g)[lim(i, 0, n)] if k == i else ramp(g + '_h')[lim(i, 0, len(RAMP[g + '_h']) - 1)]
def shape(w, h, seed, rough=.55, cell=13):
    """How far inside a loose patch each pixel is: 1 in the middle, 0 at a wandering edge."""
    yy, xx = np.mgrid[0:h, 0:w]; u, v = (xx + .5 - w / 2) / (w * .5), (yy + .5 - h / 2) / (h * .5); f = fld(w, h, seed, cell); f2 = fld(w, h, seed + 1, cell * 2); return np.minimum(1 - np.hypot(u, v) + (f - .5) * rough + (f2 - .5) * rough * .8, np.minimum.reduce([xx, yy, w - 1 - xx, h - 1 - yy]) / 9. - .1)
GRASSY = ('meadow', 'forest', 'autumn', 'swamp', 'fungal', 'steppe')      # where there is grass to be deeper: on sand, rock and snow a darker patch only looks like a stain
def under(p, z, S, seed, at=.20):
    """Deeper grass: one quiet shade, an edge of blades standing out of it all the way round, a line of shade under its near side, a few tufts within."""
    if z not in GRASSY: return S > at
    g, k = UNDER[z]; w, h = p.w, p.h; r = random.Random(seed * 3 + 7); f = fld(w, h, seed + 21, 6); on = S + (f - .5) * .16 > at
    for y in range(h):
        for x in range(w):
            if on[y, x]: p.px(x, y, shade(g, k))
    def blade(x, y, s_, H, d=0): [p.px(x + (d if j > H * .5 else 0), y - j, shade(g, s_)) for j in range(H)]
    x = 2
    while x < w - 2:                                                      # the far edge: tufts of three, close together; the near one: shade, and blades hanging over it
        ys = np.nonzero(on[:, x])[0]
        if len(ys):
            y0 = ys[0]; blade(x, y0, k, 3, -1); blade(x + 1, y0, k, 4); blade(x + 2, y0, k, 3, 1); y1 = ys[-1]
            for d in range(3): yy = np.nonzero(on[:, min(w - 1, x + d)])[0]; len(yy) and p.px(x + d, yy[-1] + 1, shade(g, k - .5 if d != 1 else k - 1))
        x += r.choice((3, 4, 4, 5))
    for y in range(3, h - 3):                                             # and out of its two ends
        xs = np.nonzero(on[y])[0]
        if len(xs) and r.random() < .30: blade(xs[0] - 1, y, k, 3, -1); blade(xs[-1] + 1, y, k, 3, 1)
    at_ = []
    for _ in range(w * h // 50):
        x, y = r.randrange(4, w - 4), r.randrange(6, h - 2)
        if S[y, x] > at + .10 and all(abs(x - a) + 1.6 * abs(y - b) > 13 for a, b in at_):
            at_.append((x, y)); q = k + 1 if r.random() < .5 else k - .5; blade(x - 2, y, q, 2, -1); blade(x, y, q, 4); blade(x + 2, y, q, 3, 1)
    return on
def lush(z, seed, size=(112, 62)):
    """Where things grow well: laid under a patch, so it stands in a place of its own."""
    p = Pic(*size); under(p, z, shape(*size, seed, .50, 14), seed, .16); return p
FLORA = {'meadow': [('petal_white', 'daisy'), ('petal_yellow', 'puff'), ('petal_red', 'poppy'), ('petal_blue', 'star')], 'forest': [('petal_blue', 'bell'), ('petal_white', 'cross'), ('petal_violet', 'cross')], 'autumn': [('petal_violet', 'daisy'), ('leaf_gold', 'puff')], 'coast': [('cloth_pink', 'puff'), ('petal_yellow', 'cross')],
         'fungal': [('magic_blue', 'cross'), ('crystal_violet', 'cross')], 'steppe': [('petal_yellow', 'daisy'), ('petal_white', 'cross')], 'desert': [('petal_yellow', 'daisy'), ('cloth_pink', 'cross')], 'barrens': [('petal_red', 'star'), ('sand', 'cross')], 'crystal': [('magic_teal', 'star'), ('crystal_pink', 'star')], 'tundra': [('petal_white', 'cross'), ('petal_blue', 'cross')], 'swamp': [('petal_white', 'cross')]}
def carpet(z, seed, size=(112, 64), kind=None):
    """Low flowers in the grass: a few together on their own leaves, then ground, then a few more. One sort to a picture, and here and there one of the next."""
    w, h = size; p = Pic(w, h); S = shape(w, h, seed, .52, 14); under(p, z, S, seed); r = random.Random(seed * 5 + 1); F_ = FLORA[z]; i = seed // 3 if kind is None else kind; c, b = F_[i % len(F_)]; c2, b2 = F_[(i + 1) % len(F_)]; L = LEAF[z]; at = []
    for _ in range(700):
        x, y = r.uniform(9, w - 9), r.uniform(9, h - 7)
        if S[int(y), int(x)] > .24 + r.random() * .16 and all(((x - a) / 1.7) ** 2 + (y - e) ** 2 > 175 for a, e in at): at.append((x, y))
    for x, y in sorted(at, key=lambda t: t[1]):
        n = r.choice((4, 5, 5, 6, 7)) if S[int(y), int(x)] > .40 else r.choice((2, 3, 3, 4)); pos = []; C, B = (c2, b2) if r.random() < .16 else (c, b)
        for _ in range(60):
            if len(pos) >= n: break
            a, e = x + r.gauss(0, 4.2), y + r.gauss(0, 2.6)
            if all(((a - q) / 1.1) ** 2 + ((e - t) * 1.25) ** 2 > 19 for q, t in pos): pos.append((a, e))
        for a, e in pos:                                                  # their leaves first, all of them, then the flowers
            for q in range(-4, 5):
                for t in range(-1, 3): (abs(q) + abs(t) < 5 and (q * 3 + t * 5 + int(a)) % 5) and p.px(a + q, e + 1 + t, L[lim(3 - max(0, t) + int(q < 0), 1, len(L) - 1)])
        for a, e in sorted(pos, key=lambda t: t[1]): bloom(p, a, e, B if r.random() < .72 else 'small', ramp(C), ramp('petal_yellow')[2] if C not in ('petal_yellow', 'leaf_gold') else ramp('bark')[2], L[4], 1)
    return p
def litter(z, seed, size=(112, 62), cols=('leaf_autumn', 'leaf_red', 'leaf_gold')):
    """Fallen leaves blown into a drift: each one a leaf, close together in the middle, a few that got away round it."""
    w, h = size; p = Pic(w, h); S = shape(w, h, seed, .5, 14); r = random.Random(seed * 7 + 2); C = [ramp(c) for c in cols]; mix = fld(w, h, seed + 4, 17); dk = ramp('grass_autumn')[2]; at = []
    for _ in range(w * h // 5):
        x, y = r.uniform(4, w - 5), r.uniform(4, h - 4); s_ = S[int(y), int(x)]
        if s_ < .20 + (r.random() ** 3 * .30 - .06): continue
        gap = 1.9 if s_ > .50 else 2.6 if s_ > .36 else 6.5
        if all((x - a) ** 2 + ((y - b) * 1.3) ** 2 > gap * gap for a, b in at): at.append((x, y))
    P = (((0, 0, 0), (1, 0, -1), (-1, 0, 1), (0, -1, 1), (1, -1, 0), (2, -1, 0), (-1, 1, -1), (-2, 1, -2)), ((0, 0, 0), (1, 0, 0), (-1, 0, 1), (0, 1, -1), (-1, -1, 1), (-2, -1, 0), (1, 1, -1), (2, 1, -2)), ((0, 0, 0), (0, -1, 1), (0, 1, -1), (1, 0, -1), (-1, 0, 1), (0, 2, -2)))
    for x, y in sorted(at, key=lambda t: t[1]):
        c = C[int(lim(mix[int(y), int(x)] * 3 + r.uniform(-.7, .7), 0, 2.99))]; m = len(c) - 1; t = lim(m - 2 + r.choice((0, 0, 1)), 1, m); q = r.choice(P); [p.px(x + a, y + b + 1, dk) for a, b, _ in q[:5]]; [p.px(x + a, y + b, c[lim(t + k, 0, m)]) for a, b, k in q]
    return p
def sprays(z, seed, size=(128, 70)):
    """Heath over the violet rock: low round cushions of it, close together in the middle, in flower on the side the light comes from."""
    w, h = size; p = Pic(w, h); S = shape(w, h, seed, .52, 14); r = random.Random(seed * 11 + 3); c = LEAF['crystal']; b = ramp(('crystal_pink', 'silver', 'crystal_blue')[(seed // 3) % 3]); at = []
    for _ in range(600):
        x, y = r.uniform(8, w - 9), r.uniform(8, h - 6); s_ = S[int(y), int(x)]
        if s_ > .20 + r.random() * .20 and all(((x - a) / 1.35) ** 2 + (y - e) ** 2 > (48 if s_ > .4 else 80) for a, e, _ in at): at.append((x, y, 3.2 + 4.2 * min(1, s_ + .25) * r.uniform(.75, 1.1)))
    f = leaf_field(w, h, seed + 5, (2, 1))
    for x, y, R_ in sorted(at, key=lambda t: t[1]):
        for yy in range(int(y - R_), int(y + R_ * .6) + 2):
            for xx in range(int(x - R_ - 1), int(x + R_ + 2)):
                if not (0 <= xx < w and 0 <= yy < h): continue
                u, v = (xx + .5 - x) / R_, (yy + .5 - y) / (R_ * .62); q = u * u + v * v + .22 * f[yy, xx]
                if q < 1: d = -.55 * u - .70 * v; p.px(xx, yy, c[lim(int(2.4 + d * 1.9 + f[yy, xx] * .5), 1, 4)])
                elif q < 1.45 and v > 0: p.px(xx, yy, ramp('ground_crystal')[1])
        for _ in range(int(R_ * .9)): a, e = x + r.uniform(-.75, .35) * R_, y - r.uniform(-.05, .5) * R_; p.px(a, e, b[4]); p.px(a + 1, e, b[3]); p.px(a, e + 1, b[2])
    return p
def lights(z, seed, size=(112, 64)):
    """A bed of small caps with a light in them, a few to a clump."""
    w, h = size; p = Pic(w, h); S = shape(w, h, seed, .52, 14); under(p, z, S, seed); r = random.Random(seed * 9 + 4); C = [ramp('magic_teal'), ramp('crystal_violet'), ramp('magic_blue')]; c = C[(seed // 3) % 3]; st = ramp('cloth_white'); at = []
    for _ in range(600):
        x, y = r.uniform(9, w - 9), r.uniform(9, h - 7)
        if S[int(y), int(x)] > .26 + r.random() * .2 and all(((x - a) / 1.6) ** 2 + (y - e) ** 2 > 110 for a, e in at): at.append((x, y))
    for x, y in sorted(at, key=lambda t: t[1]):
        for dx, dy, big in sorted([(0, 0, 1), (r.choice((-6, 6)), r.uniform(-1, 2), 1), (r.uniform(-3, 3), 4, 0), (r.choice((-9, 9)), r.uniform(-2, 1), 0)][:r.choice((2, 3, 4))], key=lambda t: t[1]):
            X, Y = int(x + dx), int(y + dy); [p.px(X + e, Y + 1 + j, st[3 - j - e]) for j in range(2 + big) for e in (0, 1)]; [p.px(X + e, Y + 3 + big, shade('moss_fungal', 2)) for e in (-1, 0, 1, 2)]      # (a stem two wide, and a little shade at its foot)
            for row, (w0, w1) in enumerate(((-1, 2), (-2, 3), (-3, 4)) if big else ((0, 1), (-1, 2), (-2, 3))): [p.px(X + a, Y - 2 + row + (not big), c[4 if a < 0 and row < 2 else 3 if a < 2 else 2]) for a in range(w0, w1 + 1)]
            p.px(X - 1, Y - 1, ramp('petal_white')[4])
    return p
def look_flat(k=2):
    T = json.load(open(os.path.join(R, 'data/turf.json'))); turf = Image.open(os.path.join(R, 'assets/world/turf.png')).convert('RGBA'); S = T['size']; zs = [z for z in UNDER]; W = Image.new('RGBA', (900, 74 * len(zs)), (0, 0, 0, 255)); y = 0
    for z in zs:
        t = 'sand' if z == 'coast' else 'fen_moss' if z == 'swamp' else z; cx, cy = T['at'][t]; tile = turf.crop((cx * S, cy * S, cx * S + S, cy * S + 74)); W.paste(tile, (0, y)); W.paste(tile, (S, y)); L = [lush(z, 1), lush(z, 4, (80, 46)), carpet(z, 1, (128, 70)), carpet(z, 4, (92, 54)), carpet(z, 7, (120, 62))]
        if z == 'autumn': L += [litter(z, 1), litter(z, 4, (140, 70)), litter(z, 7, (84, 50))]
        if z == 'crystal': L += [sprays(z, 1), sprays(z, 4, (150, 72)), sprays(z, 7, (104, 60))]
        if z == 'fungal': L += [lights(z, 1), lights(z, 4, (128, 66))]
        x = 4
        for p in L: W.alpha_composite(img(p), (x, y + (74 - p.h) // 2)) if x + p.w < 900 else None; x += p.w + 4
        y += 74
    W = W.convert('RGB'); W.resize((W.width * k, W.height * k), Image.NEAREST).save('/tmp/country/flat300.png'); print(W.size)

def look(only=None, k=3):
    T = json.load(open(os.path.join(R, 'data/turf.json'))); turf = Image.open(os.path.join(R, 'assets/world/turf.png')).convert('RGBA'); S = T['size']; zs = [g for g in GROW if not only or g in only]; W = Image.new('RGBA', (640, 40 * len(zs)), (0, 0, 0, 255)); y = 0
    for g in zs:
        cx, cy = T['at']['sand' if g == 'coast' else 'fen_moss' if g == 'swamp' else g]; tile = turf.crop((cx * S, cy * S, cx * S + S, cy * S + 40)); W.paste(tile, (0, y)); W.paste(tile, (S, y)); x = 4
        for n, (_, looks, _g) in GROW[g].items():
            for s in range(looks):
                if x + W_ > 640: break
                W.alpha_composite(img(paint(g, n, s)), (x, y + 6)); x += W_ - 2
            x += 4
        y += 40
    W = W.convert('RGB'); W.resize((W.width * k, W.height * k), Image.NEAREST).save('/tmp/country/clumps.png'); print(W.size)
def install():
    P = all_(); n = sum(len(v) for v in P.values()); cols = 12; W = Image.new('RGBA', (cols * W_, (n + cols - 1) // cols * H_), (0, 0, 0, 0)); f = os.path.join(R, 'data/props.json'); props = json.load(open(f)); i = 0
    for name, L in P.items():
        _, g, k = name.split('_'); at = []
        for p in L: at.append([i % cols * W_, i // cols * H_]); W.paste(img(p), tuple(at[-1])); i += 1
        what = GROW[g][k][2]; props[name] = {'x': at[0][0], 'y': at[0][1], 'w': W_, 'h': H_, 'solid': 0, 'harvest': what, 'hp': 1, 'sway': k not in ('cap', 'glowcap', 'heap', 'cactus', 'thorn'), 'glow': k in ('glow', 'glowcap', 'lamp') and g in ('fungal', 'crystal'), 'foot': None, 'sheet': 'world/clumps', 'looks': at, 'picks': PICKS.get(k, 2)}
    for k, v in ANY.items(): props[k]['grows'] = {'': v, **{z: m[k] for z, m in OWN.items() if k in m}}
    W.save(os.path.join(R, 'assets/world/clumps.png')); json.dump(props, open(f, 'w')); print(len(P), 'clumps,', n, 'pictures', W.size)
if __name__ == '__main__':
    os.makedirs('/tmp/country', exist_ok=True); (look(sys.argv[2:]), look_flat()) if len(sys.argv) > 1 and sys.argv[1] == 'look' else install()
