"""1.18.0: what lies about in Mirefen and in Emberfall: vents and hot pools (props), and the pictures that lie flat and are painted into the ground
itself (marks: rafts of lily pads, logs laid across a soft road, puddles, cracks with fire in them, sulfur, the tops of sunken posts), and the puffs
the landmarks' smoke is made of.
    python3 art280_land_bits.py look [names]     draws them to /tmp/lands/bits.png on the ground they lie on
    python3 art280_land_bits.py                  writes assets/world/marks280.png, data/marks280.json and assets/world/puffs280.png"""
import json, math, os, random, sys
import numpy as np
from PIL import Image
from art171_trees import Pic, ramp, RAMP, R, leaf_field
from art171_rocks import boulder
from art280_land_trees import rr, curve


def disc(p, cx, cy, rx, ry, f, part=1):
    """An oval: f(u, v) gives the color of each pixel (u, v from -1 to 1 across it), or None for none."""
    for y in range(int(cy - ry - 1), int(cy + ry + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            u, v = (x + .5 - cx) / rx, (y + .5 - cy) / ry
            if u * u + v * v <= 1:
                c = f(u, v)
                if c is not None: p.px(x, y, c, part)


def field(w, h, seed, cell=9):
    r = np.random.RandomState(seed); a = r.rand(h // cell + 3, w // cell + 3); ys = np.arange(h) / cell; xs = np.arange(w) / cell; i, j = ys.astype(int), xs.astype(int); f, g = ys - i, xs - j; f = f * f * (3 - 2 * f); g = g * g * (3 - 2 * g)
    return (a[np.ix_(i, j)] * (1 - g) + a[np.ix_(i, j + 1)] * g) * (1 - f)[:, None] + (a[np.ix_(i + 1, j)] * (1 - g) + a[np.ix_(i + 1, j + 1)] * g) * f[:, None]


# ==================================================================== props that stand (or lie) and give off heat
def cone(seed, w=44, h=36):
    """A spatter cone: gobs of slag thrown up one on another round a hole that is still lit."""
    r = random.Random(seed); p = Pic(w, h); c = rr(['basalt:0', 'basalt:1', 'basalt:2', 'slate:1', 'basalt:3', 'slate:2', 'basalt:4', 'slate:4']); fi = ramp('fire'); foot = h - 4; cx = w / 2; H = h - 12
    for k in range(26):
        t = k / 25; y = foot - 2 - H * .80 * t; ww = (w * .40) * (1 - t * .66)
        for i in range(3): x = cx + (r.uniform(-1, 1)) * ww * (1 if i else .3); rx = r.uniform(4, 7) * (1 - .4 * t); disc(p, x, y + abs(x - cx) * .14, rx, rx * .74, lambda u, v: c[max(1, min(6, int(3.4 - 2.2 * u * .7 - 2.6 * v * .8)))])
    top = foot - int(H * .86); disc(p, cx, top + 2, 8.5, 4.6, lambda u, v: c[5 if v < -.5 else 1]); disc(p, cx, top + 2.4, 6.6, 3.1, lambda u, v: fi[1 if v < -.35 else 2 if u * u + v * v > .55 else 3 if v < .3 else 4], 7)
    x, y = cx + r.choice([-3, 3]), top + 5                                  # what has run over
    for k in range(int(H * .62)):
        x += r.choice([-1, 0, 0, 1]) * .8; ww = 1 if k > H * .42 else 2; [p.px(x + q, y + k, fi[(4 if q == 0 else 3) if k < H * .2 else 3 if q == 0 else 2], 7) for q in range(ww + (k < 4))]
    for x in range(w):                                                       # ash on its shoulders
        ys = [y for y in range(h) if p.a[y, x, 3] and p.z[y, x] == 1]
        if ys and ys[0] > top + 3 and (x * 5 + seed) % 7 < 5: p.px(x, ys[0], ramp('ash')[6 if x < cx else 5], 1)
    p.outline({1: c[0], 7: fi[0]}, {1: c[1], 7: fi[0]}); return p


def fumarole(seed, w=44, h=26):
    """A low hump of rock with a few holes in it that steam, no two of a size, and a stain of sulfur down the side the wind takes it."""
    r = random.Random(seed); p = Pic(w, h); g = rr(['basalt:0', 'basalt:1', 'basalt:2', 'slate:1', 'basalt:3', 'slate:2', 'basalt:4', 'slate:4']); y_ = rr(['mud:4', 'cloth_yellow:0', 'cloth_yellow:1', 'cloth_yellow:2', 'cloth_yellow:3']); f = field(w, h, seed, 6); f2 = field(w, h, seed + 5, 4); cx, cy = w * .48, h * .60; side = r.choice([-1, 1])
    for y in range(h):
        for x in range(w):
            u, v = (x + .5 - cx) / (w * .45), (y + .5 - cy) / (h * .38); q = u * u + v * v + (f[y, x] - .5) * .8
            if q < .80:
                d = -.55 * u - .8 * v + (f2[y, x] - .5) * .7; c = g[6 if d > .62 else 5 if d > .30 else 4 if d > .0 else 3 if d > -.36 else 2]; st = side * u * .9 + v * .5 + (f2[y, x] - .5) * 1.1
                if st > .34 and q < .70: c = y_[3 if st > .80 and d > -.2 else 2 if st > .54 else 1]
                p.px(x, y, c, 1)
    at = [(cx + r.uniform(-9, -4), cy - r.uniform(1, 3), r.uniform(4, 6)), (cx + r.uniform(3, 8), cy + r.uniform(0, 3), r.uniform(2.6, 4))] + ([(cx + r.uniform(8, 13), cy - r.uniform(2, 4), 1.9)] if seed % 2 else [(cx - r.uniform(12, 14), cy + 2, 1.7)])
    for x, y, a in at: disc(p, x, y - .8, a + 1.5, a * .56 + 1.4, lambda u, v: g[7 if v < -.2 and u < .3 else 5]); disc(p, x, y, a, a * .56 + .3, lambda u, v: g[0]); a > 2.4 and disc(p, x + .4, y + a * .22, a * .58, a * .26 + .2, lambda u, v: ramp('fire')[1 if v < 0 else 2], 7)
    p.outline({1: g[0], 7: g[0]}, {1: g[1], 7: g[0]}); return p


def pillow(seed, w=42, h=26):
    """Pillow lava: fat toes that pushed out one over the other, still red in the creases."""
    r = random.Random(seed); p = Pic(w, h); c = rr(['basalt:0', 'basalt:1', 'basalt:2', 'slate:1', 'basalt:3', 'slate:2', 'basalt:4', 'slate:4']); fi = ramp('fire'); foot = h - 4; toes = []
    for i in range(7): a = r.uniform(-1, 1); toes.append((w / 2 + a * w * .30, foot - 4 - (1 - abs(a)) * r.uniform(2, h * .44), r.uniform(6, 9.5)))
    toes.sort(key=lambda q: q[1])
    for x, y, rx in toes:
        ry = rx * .66; disc(p, x, y + 1.2, rx + 1, ry + .8, lambda u, v: fi[2 if v > .3 else 1] if v > -.2 else None, 7)
        disc(p, x, y, rx, ry, lambda u, v: c[max(1, min(7, int(3.6 - 2.4 * u * .6 - 3.0 * v * .8 + (.8 if abs((u * 2.2 + v * .6) % .7 - .35) < .09 else 0))))])
    p.outline({1: c[0], 7: c[0]}, {1: c[1], 7: c[0]}); return p


def hotpool(seed, w=84, h=52):
    """A hot spring: blue where it is deepest, then the colors of what can live in such heat, ring by ring, out to a crust of white."""
    r = random.Random(seed); p = Pic(w, h); f = field(w, h, seed, 9); g = field(w, h, seed + 1, 5); cx, cy = w / 2, h / 2; rings = [(.16, 'water_teal:3'), (.30, 'water_teal:4'), (.42, 'water_teal:6'), (.50, 'magic_teal:3'), (.58, 'leaf_gold:3'), (.68, 'cloth_yellow:2'), (.78, 'cloth_orange:2'), (.87, 'rust:1'), (.95, 'stone_warm:4'), (1.04, 'marble:2'), (1.12, 'stone_warm:3')]; cols = [(t, rr([s])[0]) for t, s in rings]
    for y in range(h):
        for x in range(w):
            u, v = (x + .5 - cx) / (w * .45), (y + .5 - cy) / (h * .43); q = math.hypot(u, v) + (f[y, x] - .5) * .34 + (g[y, x] - .5) * .10
            for t, c in cols:
                if q < t: p.px(x, y, c, 1); break
    lit = rr(['foam:1', 'magic_teal:4'])
    for _ in range(9): x, y = cx + r.gauss(0, w * .11), cy + r.gauss(0, h * .09); [p.px(x + k, y, lit[0 if k < 2 else 1], 1) for k in range(r.randrange(2, 6))]
    for k in range(90): a = k / 90 * 6.283; x, y = cx + math.cos(a) * w * .40, cy + math.sin(a) * h * .375; (int(k * 7 + seed) % 5 == 0) and p.px(x, y, rr(['marble:4'])[0], 1)
    p.outline({1: rr(['basalt:1'])[0]}, {1: rr(['basalt:2'])[0]}); return p


# ==================================================================== marks: flat, painted into the ground
def pads(seed, w, h, n, bloom=.18):
    """A raft of lily pads: each a disc with a notch, its rim lit, a few in flower, all floating a little apart."""
    r = random.Random(seed); p = Pic(w, h); c = rr(['grass_swamp:0', 'grass_forest:2', 'grass_meadow:3', 'grass_meadow:4', 'reed:2', 'reed:3']); wa = rr(['water_swamp:0', 'water_swamp:1']); fl = [rr(['leaf_blossom:2', 'leaf_blossom:4', 'marble:4']), rr(['stone:3', 'marble:3', 'marble:4']), rr(['petal_yellow:1', 'petal_yellow:2', 'petal_yellow:4'])]; at = []
    for _ in range(n * 40):
        if len(at) >= n: break
        rx = r.choice([3, 3.6, 4.2, 5, 5.6]); a, q = r.uniform(0, 6.28), math.sqrt(r.random()); x, y = w / 2 + math.cos(a) * q * (w / 2 - rx - 2), h / 2 + math.sin(a) * q * (h / 2 - rx * .62 - 3)
        if all(((x - X) / (rx + RX + .6)) ** 2 + ((y - Y) / ((rx + RX) * .62 + .6)) ** 2 > 1 for X, Y, RX in at): at.append((x, y, rx))
    at.sort(key=lambda q: q[1])
    for i, (x, y, rx) in enumerate(at):
        ry = rx * .62; no = r.uniform(0, 6.28); disc(p, x + .6, y + 1.4, rx + .4, ry + .3, lambda u, v: wa[0]); k = r.choice([0, 0, 1])
        def leaf(u, v):
            a = math.atan2(v, u); d = abs((a - no + math.pi) % (2 * math.pi) - math.pi); q = math.hypot(u, v)
            if d < .30 and q > .22: return None
            return c[max(1, min(5, 2 + k + (1 if u * .5 + v * .8 < -.12 else 0) + (1 if q > .72 and u * .5 + v * .8 < -.3 else 0) - (1 if u * .5 + v * .8 > .5 else 0)))]
        disc(p, x, y, rx, ry, leaf)
        if r.random() < bloom:
            f = r.choice(fl[:2] if i % 4 else fl)
            for a, b, s in ((-2, 0, 0), (2, 0, 0), (-1, -1, 1), (0, -2, 2), (1, -1, 1), (0, -1, 2), (-1, 0, 2), (1, 0, 1), (0, 0, 1), (0, 1, 0), (-2, -1, 1), (2, -1, 0)): p.px(x + a, y - 1 + b, f[s], 2)
            p.px(x, y - 1, rr(['petal_yellow:2'])[0], 2)
    return p


def logroad(k, seed=0, n=5, L=46):
    """Logs laid side by side across a soft road. k: which way the road runs, in eighths of a half turn (0 along the screen, 4 up it)."""
    ang = k * math.pi / 8; w = h = 60; r = random.Random(seed + k); p = Pic(w, h); b = rr(['bark_dark:0', 'bark_dark:1', 'bark_dark:2', 'bark_dark:3', 'bark_pale:1', 'bark_pale:2']); mud = rr(['mud:2', 'mud:3']); ux, uy = math.cos(ang), math.sin(ang) * .86; ax, ay = -math.sin(ang), math.cos(ang) * .80; step = 7.0; lays = []
    for i in range(n): d = (i - (n - 1) / 2) * step + r.uniform(-.6, .6); lays.append((w / 2 + ux * d, h / 2 + uy * d, L * r.uniform(.86, 1.04) * .5, r.uniform(-.05, .05), r.uniform(-3, 3)))
    lays.sort(key=lambda q: q[1] + q[0] * .01)
    for x, y, half, tw, sl in lays:
        cx, cy = ax * math.cos(tw) - ay * math.sin(tw), ax * math.sin(tw) + ay * math.cos(tw); nx, ny = -cy, cx
        if nx * -.6 + ny * -.7 < 0: nx, ny = -nx, -ny
        for q in np.arange(-half + sl, half + sl, .5):
            for j in np.arange(-3.4, 3.41, .5):
                X, Y = x + cx * q + nx * j, y + cy * q + ny * j; f = j / 3.4
                if j < -2.6: 
                    if 0 <= int(X) < w and 0 <= int(Y) < h and not p.a[int(Y), int(X), 3]: p.px(X, Y, mud[0], 1)
                    continue
                end = abs(q - sl) > half - 1.5; s = 5 if f > .62 else 4 if f > .22 else 3 if f > -.3 else 1
                if int(q * .8 + j * 3 + seed) % 7 == 0 and s > 1: s -= 1
                if end: s = 2 if s > 3 else 1
                p.px(X, Y, b[s], 1)
        for _ in range(2): q = r.uniform(-half * .7, half * .7); p.px(x + cx * q + nx, y + cy * q + ny, b[1], 1); p.px(x + cx * q + nx + 1, y + cy * q + ny, b[1], 1)
    return p


def puddle(seed, w=40, h=16):
    r = random.Random(seed); p = Pic(w, h); f = field(w, h, seed, 7); s = rr(['mud:2', 'slate:2', 'slate:3', 'slate:4', 'slate:5']); m = np.zeros((h, w), bool)
    for y in range(h):
        for x in range(w): u, v = (x + .5 - w / 2) / (w * .47), (y + .5 - h / 2) / (h * .44); m[y, x] = u * u + v * v + (f[y, x] - .5) * 1.1 < .86
    for y, x in zip(*np.nonzero(m)):
        up = y and m[y - 1, x]; dn = y < h - 1 and m[y + 1, x]; p.px(x, y, s[0] if not up else s[3] if not dn else s[2 if f[y, x] < .55 else 3], 1)
    for _ in range(2): x, y = r.randrange(int(w * .3), int(w * .6)), r.randrange(int(h * .4), int(h * .7)); [m[y, min(w - 1, x + k)] and p.px(x + k, y, s[4], 1) for k in range(5)]
    return p


def stones(seed, w=64, h=30, n=7):
    """Flat stones somebody set in the mud to step on."""
    r = random.Random(seed); p = Pic(w, h); c = rr(['stone:0', 'stone:1', 'stone:2', 'stone:3', 'stone:4']); mo = rr(['reed:1', 'reed:2']); d = r.choice([-1, 1])
    for i in range(n):
        t = i / (n - 1); x, y = 7 + (w - 14) * t, h / 2 + d * (t - .5) * h * .5 + r.uniform(-2, 2); rx, ry = r.uniform(4, 6), r.uniform(2.4, 3.2); disc(p, x + .5, y + 1.6, rx + .4, ry, lambda u, v: rr(['mud:1'])[0]); disc(p, x, y, rx, ry, lambda u, v: c[4 if v < -.55 and u < .4 else 3 if u < .2 else 2])
        if r.random() < .6: [p.px(x + r.uniform(-rx, rx) * .7, y + r.uniform(-ry, ry) * .5, mo[k % 2], 1) for k in range(4)]
    return p


def floatlog(seed, turtle=True, w=54, h=20):
    """A log adrift among the pads, and a turtle taking the sun on it."""
    r = random.Random(seed); p = Pic(w, h); b = rr(['bark_dark:0', 'bark_dark:1', 'bark_dark:2', 'bark_dark:3', 'bark_pale:1', 'bark_pale:2']); y0 = 12
    for x in range(4, w - 4):
        for q in range(-3, 4):
            y = y0 + q + (x - w / 2) * .04; s = 5 if q == -3 else 4 if q < -1 else 3 if q < 1 else 2 if q < 3 else 1
            if (x + q * 5 + seed) % 11 == 0: s -= 1
            p.px(x, y, b[s], 1)
    for x in range(5, w - 3): p.px(x, y0 + 4 + (x - w / 2) * .04, rr(['water_swamp:0'])[0], 1); (x % 7 < 4) and p.px(x, y0 + 5 + (x - w / 2) * .04, rr(['water_swamp:3'])[0], 1)
    disc(p, w - 6, y0 + .6, 1.8, 3, lambda u, v: rr(['wood_light:2', 'wood_light:1'])[0 if u * u + v * v > .4 else 1])
    if turtle:
        s = rr(['leaf_dark:0', 'grass_swamp:2', 'grass_swamp:4', 'reed:2', 'reed:3']); disc(p, 23, y0 - 4, 6.4, 4, lambda u, v: s[4 if v < -.5 and u < 0 else 3 if u < .1 and v < .2 else 2 if v < .5 else 1]); [p.px(23 + a, y0 - 4 + q, s[1], 1) for a, q in ((-3, -1), (-2, 0), (0, -2), (0, -1), (3, -1), (2, 0), (-1, 1), (1, 1))]; hd = rr(['skin_goblin:1', 'skin_goblin:2', 'skin_goblin:3']); [p.px(30 + a, y0 - 5 + q, hd[2 if q == 0 else 1], 1) for a in range(3) for q in range(3)]; p.px(31, y0 - 4, rr(['ink:0'])[0], 1); [p.px(18 + a, y0 - 1, hd[0], 1) for a in (0, 1, 8, 9)]
    return p


def sprawl(seed, w=70, h=34):
    """Roots that run out over wet ground."""
    r = random.Random(seed); p = Pic(w, h); b = rr(['bark_dark:0', 'bark_dark:1', 'bark_dark:2', 'bark_dark:3', 'bark_dark:4']); cx, cy = w / 2, h * .32
    for i in range(7):
        a = .2 + i / 6 * 2.75; l = r.uniform(.75, 1.) * w * .46; x1, y1 = cx + math.cos(a) * l, cy + math.sin(a) * l * .60; mx, my = cx + math.cos(a + r.uniform(-.5, .5)) * l * .5, cy + math.sin(a) * l * .30; P = curve(p, [(cx, cy), (mx, my), (x1, y1)], 3.6, 1., b, 1)
        for x, y in P[6:]:
            if 0 <= int(y + 2) < h and 0 <= int(x) < w and not p.a[int(y + 2), int(x), 3]: p.px(x, y + 2, rr(['mud:1'])[0], 1)
        q = P[34]; curve(p, [tuple(q), (q[0] + math.cos(a + .7) * 7, q[1] + math.sin(a + .7) * 4), (q[0] + math.cos(a + .5) * 13, q[1] + math.sin(a + .5) * 7)], 2, 1, b, 1)
    return p


def slide(seed, w=76, h=26):
    """Where something heavy went into the water on its belly, a clawed foot on either side."""
    r = random.Random(seed); p = Pic(w, h); m = rr(['ash:1', 'ash:2', 'ash:3', 'ash:6']); bow = r.uniform(-5, 5)
    for x in range(4, w - 4):
        y = h / 2 + bow * math.sin(x / w * 3.1); ww = 3.4 + .7 * math.sin(x * .5)
        for q in range(-int(ww), int(ww) + 1): (x + q * 3 + seed) % 13 and p.px(x, y + q, m[0 if q < -1 else 1 if q < 2 else 2], 1)
        (x % 5) and p.px(x, y + ww + 1, m[3], 1)
        if x % 13 == 3:
            for s in (-1, 1): X, Y = x + (5 if s > 0 else 0), y + s * 8.5; [p.px(X + a, Y + b * s, m[1], 1) for a, b in ((0, 0), (1, 0), (2, 0), (3, -1), (3, 0), (3, 1), (4, -1), (4, 1))]
    return p


def crack(seed, w=76, h=46, heat=1.):
    """A split in cold rock with the fire showing at the bottom of it."""
    r = random.Random(seed); p = Pic(w, h); k = rr(['coal:0', 'ember:0', 'ember:1', 'lava:2', 'lava:3', 'fire:3', 'fire:4']); lit = rr(['basalt:3', 'slate:2']); core = np.full((h, w), -9.); 
    def run(x, y, a, l, wd, dep):
        for i in range(int(l)):
            t = i / l; a += r.uniform(-.34, .34); x += math.cos(a); y += math.sin(a) * .74; ww = wd * (1 - t) ** .7 * (.7 + .5 * abs(math.sin(i * .37 + seed)))
            for dy in range(-5, 6):
                for dx in range(-5, 6):
                    X, Y = int(x + dx), int(y + dy)
                    if 0 <= X < w and 0 <= Y < h: core[Y, X] = max(core[Y, X], ww + 1 - math.hypot(dx, dy * 1.2))
            if dep and i % 11 == 7 and r.random() < .75: run(x, y, a + r.choice([-1, 1]) * r.uniform(.6, 1.2), l * r.uniform(.25, .5), wd * .6, dep - 1)
    run(5, h / 2 + r.uniform(-8, 8), r.uniform(-.25, .25), w - 12, 2.0, 2)
    for y, x in zip(*np.nonzero(core > -.7)):
        v = core[y, x] * (1 if heat > .5 else 1); s = 0 if v < .3 else 1 if v < .9 else 2 if v < 1.4 else 3 if v < 1.9 else 4 if v < 2.4 else 5 if v < 2.75 else 6
        if v < -.05: continue
        p.px(x, y, k[int(s * heat) if heat < 1 else s], 1)
    a = p.a[..., 3] > 0
    for y, x in zip(*np.nonzero(np.roll(a, 1, 0) & ~a)): (x + y) % 5 and 0 < y < h - 1 and p.px(x, y, lit[x // 9 % 2], 2)
    return p


def sulfur(seed, w=64, h=36):
    """Yellow crust that has flowered on the rock."""
    p = Pic(w, h); f = field(w, h, seed, 8); g = field(w, h, seed + 3, 4); c = rr(['mud:3', 'mud:4', 'cloth_yellow:0', 'cloth_yellow:1', 'cloth_yellow:2'])
    for y in range(h):
        for x in range(w):
            u, v = (x + .5 - w / 2) / (w * .46), (y + .5 - h / 2) / (h * .44); q = math.hypot(u, v) + (f[y, x] - .5) * 1.25 + (g[y, x] - .5) * .5
            if q < .84: s = 1 if q > .70 else 2 if q > .46 else 3; s += 1 if g[y, x] > .70 and s > 1 else -1 if g[y, x] < .24 else 0; g[y, x] > .10 and p.px(x, y, c[max(0, min(4, s))], 1)
    a = p.a[..., 3] > 0
    for y, x in zip(*np.nonzero(a & ~np.roll(a, -1, 0))): p.px(x, y, c[0], 1)
    return p


def posts(seed, w=70, h=44, n=15):
    """The tops of posts that stand apart from the rest, level with the ground or nearly."""
    r = random.Random(seed); p = Pic(w, h); c = rr(['basalt:0', 'basalt:1', 'basalt:2', 'slate:1', 'basalt:3', 'slate:2', 'basalt:4', 'slate:4']); cw, ch = 11.6, 10.0; at = []
    for j in range(5):
        for i in range(7):
            x, y = 7 + (i + (j % 2) * .5) * cw, 7 + j * ch * .96; q = math.hypot((x - w / 2) / (w * .5), (y - h / 2) / (h * .5)) + r.uniform(-.3, .3)
            if q < .78 and x < w - 6 and y < h - 5: at.append((x, y, r.choice([0, 0, 1, 1, 2])))
    for x, y, up in at:
        t = r.choice([3, 4, 5, 6]); t = 5 if t == 6 and r.random() < .5 else t; y -= up
        for q in range(-5, 6 + up):
            ww = 5 if -2 <= q <= 2 + up else 4 if q in (-3, 3 + up) else 3 if q in (-4, 4 + up) else 1
            for a in range(-ww, ww + 1):
                side = q > 2 and up; s = 0 if (abs(a) == ww or q in (-5, 5 + up)) else (1 if side else min(7, t + 1) if (a < -ww + 3 and q < 1) or q == -4 else t - 1 if q == 2 or a > ww - 2 else t); ww and p.px(x + a, y + q, c[s], 1)
    return p


def glass(seed, w=40, h=22, n=9):
    """Flakes of black glass."""
    r = random.Random(seed); p = Pic(w, h); c = rr(['obsidian:0', 'obsidian:1', 'obsidian:2', 'obsidian:3', 'petal_violet:1', 'petal_violet:4'])
    for _ in range(n):
        x, y = w / 2 + r.gauss(0, w * .20), h / 2 + r.gauss(0, h * .20); a = r.uniform(-.9, .9); l = r.randrange(4, 9)
        for k in range(l):
            t = k / l; ww = 2.2 * math.sin(t * 3.1)
            for q in range(-int(ww), int(ww) + 1): p.px(x + math.cos(a) * k - q * .3, y + math.sin(a) * k * .7 + q, c[3 if q < 0 else 2 if q == 0 else 1], 1)
        p.px(x + math.cos(a) * l * .4, y + math.sin(a) * l * .28 - 1, c[5 if r.random() < .4 else 4], 1); p.px(x + l * .3, y + l * .2 + 2, c[0], 1)
    return p


def dune(seed, w=78, h=24):
    """A low ridge of ash."""
    r = random.Random(seed); p = Pic(w, h); c = rr(['ash:4', 'ash:5', 'ash:6', 'ash:7', 'stone:3', 'neutral:5']); ph = r.uniform(0, 6)
    for x in range(w):
        t = x / (w - 1); H = (h - 6) * math.sin(t * math.pi) ** .8 * (.86 + .14 * math.sin(x * .21 + ph)); y1 = h - 3 - 3 * math.sin(t * 3.1 + 1); crest = y1 - H * .62
        for y in range(int(y1 - H * .62), int(y1 + H * .16) + 1): u = (y - crest) / max(1, H * .78); s = 5 if u < .08 else 4 if u < .22 else 3 if u < .46 else 2 if u < .72 else 1; p.px(x, y, c[max(0, s)], 1) if H > 1.5 else None
    return p


def scorch(seed, w=58, h=34):
    """Where something burned right down to the rock."""
    p = Pic(w, h); f = field(w, h, seed, 7); k = rr(['coal:0', 'coal:1', 'basalt:1', 'ash:6', 'ember:1']); r = random.Random(seed)
    for y in range(h):
        for x in range(w):
            u, v = (x + .5 - w / 2) / (w * .46), (y + .5 - h / 2) / (h * .45); a = math.atan2(v, u); q = math.hypot(u, v) + .16 * math.sin(a * 9 + seed) + (f[y, x] - .5) * .5
            if q < .84: p.px(x, y, k[2 if q > .66 else 1 if q > .34 else 0], 1)
    for _ in range(16): p.px(w / 2 + r.gauss(0, w * .13), h / 2 + r.gauss(0, h * .13), k[3 if r.random() < .7 else 4], 1)
    return p


MARKS = {      # name: [the picture, the ground it is looked at on]
    'pads0': [lambda: pads(1, 58, 34, 13), 'w'], 'pads1': [lambda: pads(2, 46, 28, 9), 'w'], 'pads2': [lambda: pads(3, 34, 22, 6), 'w'], 'pads3': [lambda: pads(4, 24, 16, 3, .3), 'w'], 'pads4': [lambda: pads(5, 70, 30, 14, .1), 'w'], 'pads5': [lambda: pads(9, 16, 12, 1, .6), 'w'], 'pads6': [lambda: pads(12, 28, 20, 5, 0), 'w'],
    'floatlog0': [lambda: floatlog(1), 'w'], 'floatlog1': [lambda: floatlog(2, False), 'w'],
    'puddle0': [lambda: puddle(1), 'fen_path'], 'puddle1': [lambda: puddle(2, 30, 12), 'fen_path'], 'puddle2': [lambda: puddle(4, 52, 20), 'fen_mud'], 'puddle3': [lambda: puddle(6, 24, 10), 'fen_moss'],
    'stones0': [lambda: stones(1), 'fen_mud'], 'stones1': [lambda: stones(2, 54, 34, 6), 'fen_mud'], 'sprawl0': [lambda: sprawl(1), 'fen_mud'], 'sprawl1': [lambda: sprawl(2), 'fen_peat'], 'sprawl2': [lambda: sprawl(4, 56, 28), 'fen_peat'], 'slide0': [lambda: slide(1), 'fen_mud'], 'slide1': [lambda: slide(2, 60, 24), 'fen_mud'],
    'crack0': [lambda: crack(1), 'basalt'], 'crack1': [lambda: crack(2, 90, 40), 'basalt'], 'crack2': [lambda: crack(3, 58, 40), 'basalt'], 'crack3': [lambda: crack(5, 44, 30), 'basalt'], 'crack4': [lambda: crack(8, 70, 54), 'basalt'],
    'sulfur0': [lambda: sulfur(1), 'basalt'], 'sulfur1': [lambda: sulfur(2, 48, 28), 'basalt'], 'sulfur2': [lambda: sulfur(4, 80, 44), 'basalt'], 'sulfur3': [lambda: sulfur(6, 30, 18), 'basalt'],
    'posts0': [lambda: posts(1), 'basalt'], 'posts1': [lambda: posts(2, 54, 36), 'basalt'], 'posts2': [lambda: posts(3, 84, 44), 'ashfall'], 'posts3': [lambda: posts(4, 40, 30), 'ashfall'],
    'glass0': [lambda: glass(1), 'basalt'], 'glass1': [lambda: glass(2, 28, 16, 5), 'ashfall'], 'dune0': [lambda: dune(1), 'ashfall'], 'dune1': [lambda: dune(2, 54, 18), 'basalt'], 'dune2': [lambda: dune(3, 100, 26), 'ashfall'], 'scorch0': [lambda: scorch(1), 'ashfall'], 'scorch1': [lambda: scorch(3, 42, 26), 'ashfall'],
    **{'logs%d' % k: [lambda k=k: logroad(k, 3), 'fen_path'] for k in range(8)}, **{'logsb%d' % k: [lambda k=k: logroad(k, 41, 4, 40), 'fen_path'] for k in range(8)}}
BITS = {      # props: name: [looks, (solid, harvest, hp, sway), ground, more of its entry]
    'vent_cone0': [[lambda: cone(1), lambda: cone(2), lambda: cone(4)], (1, None, 0, False), 'basalt', {'foot': [2, 1], 'light': 'heat', 'glow': True, 'lit': [0, 25, 1.15], 'fume': ['smoke', 0, 27, 1.7], 'hot': True}],
    'vent_fume0': [[lambda: fumarole(1), lambda: fumarole(2), lambda: fumarole(3), lambda: fumarole(6)], (0, None, 0, False), 'basalt', {'light': 'heat', 'glow': True, 'lit': [0, 11, .7], 'fume': ['steam', 0, 10, 1.3], 'lies': True}],
    'lava_pillow0': [[lambda: pillow(1), lambda: pillow(2), lambda: pillow(4)], (1, 'stone', 4, False), 'crust', {'light': 'heat', 'glow': True, 'lit': [0, 8, .8]}],
    'hot_pool0': [[lambda: hotpool(1), lambda: hotpool(3)], (1, None, 0, False), 'basalt', {'foot': [4, 2], 'fume': ['steam', 0, 26, 1.2], 'lies': True}]}


def puffs():
    """Five sizes of a puff, lit from above and to the left: dark smoke in the first row, steam in the second. Drawn in lumps, never blurred."""
    W = Image.new('RGBA', (160, 64))
    for row, c in enumerate((rr(['basalt:2', 'basalt:3', 'ash:5', 'ash:6', 'stone:3']), rr(['slate:4', 'slate:5', 'neutral:6', 'marble:3', 'foam:1']))):
        for i, rad in enumerate((3.4, 5.4, 8., 11., 13.6)):
            r = random.Random(20 + i + row * 9); p = Pic(32, 32); lumps = [(16, 16, rad * .72)] + [(16 + math.cos(a) * rad * .52, 16 + math.sin(a) * rad * .44, rad * r.uniform(.40, .56)) for a in [k * 6.283 / 7 + r.uniform(-.3, .3) for k in range(7)]]; lumps.sort(key=lambda q: q[1] * .3 + q[0] * .3)
            for x, y, q in reversed(lumps): disc(p, x, y, q, q * .9, lambda u, v: c[max(0, min(4, int(2.5 - 1.5 * (u * .6 + v * .85) + (.3 if u * u + v * v < .3 else 0))))])
            W.paste(Image.fromarray(p.a), (i * 32, row * 32))
    return W


def install_marks():
    at = {}; x = y = rowh = 0; W = Image.new('RGBA', (512, 1024))
    for n, (f, _) in sorted(MARKS.items(), key=lambda q: q[0]):
        p = f()
        if x + p.w > 512: x = 0; y += rowh + 1; rowh = 0
        W.paste(Image.fromarray(p.a), (x, y)); at[n] = [x, y, p.w, p.h]; x += p.w + 1; rowh = max(rowh, p.h)
    W.crop((0, 0, 512, y + rowh + 1)).save(os.path.join(R, 'assets/world/marks280.png')); json.dump(at, open(os.path.join(R, 'data/marks280.json'), 'w')); puffs().save(os.path.join(R, 'assets/world/puffs280.png')); print(len(at), 'marks,', y + rowh + 1, 'rows')


def look(names, path, k=3, per=7):
    ti = Image.open(os.path.join(R, 'assets/world/turf.png')).convert('RGB'); at = json.load(open(os.path.join(R, 'data/turf.json')))['at']; cells = []
    for n in names:
        fs, g = ([MARKS[n][0]], MARKS[n][1]) if n in MARKS else (BITS[n][0], BITS[n][2])
        for f in fs:
            p = f(); w, h = p.w + 16, p.h + 12; q = Image.new('RGB', (w, h), (20, 39, 44))
            if g != 'w': gx, gy = at[g]; q.paste(ti.crop((gx * 512 + 60, gy * 512 + 60, gx * 512 + 60 + w, gy * 512 + 60 + h)), (0, 0))
            im = Image.fromarray(p.a); q.paste(im, (8, 6), im); cells.append(q)
    rows = [cells[i:i + per] for i in range(0, len(cells), per)]; W = Image.new('RGB', (max(sum(c.width + 2 for c in r) for r in rows), sum(max(c.height for c in r) + 2 for r in rows)), (60, 60, 66)); y = 0
    for r in rows:
        x = 0
        for c in r: W.paste(c, (x, y)); x += c.width + 2
        y += max(c.height for c in r) + 2
    W.resize((W.width * k, W.height * k), 0).save(path); print(W.size)


if __name__ == '__main__':
    a = sys.argv[1:]
    if a and a[0] == 'look': look(a[1:] or list(BITS) + list(MARKS), '/tmp/lands/bits.png')
    else: install_marks()
