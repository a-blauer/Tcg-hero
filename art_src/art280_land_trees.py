"""1.18.0: what grows in Mirefen and in Emberfall, several looks of each (assets/world/lands280.png; art280_lands.py lays them down and writes
their entries). Painted with the tools of art171_trees.py and art171_rocks.py, so they stand beside the older trees as if they always had.
    python3 art280_land_trees.py look [names]     draws them to /tmp/lands/trees.png on the ground they stand on"""
import math, os, random, sys
import numpy as np
from PIL import Image
from art171_trees import Pic, ramp, crown, limb, trunk, ball_ring, leaf_field, sprinkle, bare, willow, RAMP, R
from art171_rocks import boulder, blades, rock, glints


def curve(p, pts, w0, w1, bark, part=1, seed=0, lit=None):
    """A bough or a root along a smooth line through three or four points, w0 thick where it begins and w1 where it ends; lit along its upper left."""
    m = len(bark) - 1; P = np.array(pts, float); k = len(P) - 1; out = []; n = max(60, int(np.hypot(*(P[1:] - P[:-1]).T).sum() * 2.2))
    for i in range(n + 1):
        t = i / n; q = P.copy()
        for r in range(k): q = q[:-1] * (1 - t) + q[1:] * t
        out.append(q[0])
    for i, (x, y) in enumerate(out):
        t = i / n; w = w0 + (w1 - w0) * t; a, b = out[max(0, i - 1)], out[min(n, i + 1)]; dx, dy = b[0] - a[0], b[1] - a[1]; L = math.hypot(dx, dy) or 1; nx, ny = -dy / L, dx / L
        if nx * -.6 + ny * -.7 < 0: nx, ny = -nx, -ny                          # toward the light
        for j in np.arange(-w / 2, w / 2 + .01, .5):
            f = j / max(.6, w / 2); s = m if f > .55 and w > 2 else m - 1 if f > .05 else m - 2 if f > -.5 else 1
            if w <= 2: s = m - 1 if f > 0 else max(1, m - 2)
            p.px(x + nx * j, y + ny * j, bark[max(1, min(m, s))], part)
    return [out[int(round(i * n / 60))] for i in range(61)]


def strands(p, part, col, seed, n, lo, hi, x0=0, x1=999, thin=1):
    """Moss that hangs: from the under edge of whatever is painted as `part`, straight down, broken at the tip."""
    r = random.Random(seed); c = ramp(col) if isinstance(col, str) else col; z = p.z == part; edge = [(x, y) for y, x in zip(*np.nonzero(z & ~np.roll(z, -1, 0))) if x0 <= x <= x1 and y < p.h * .74]
    r.shuffle(edge); used = []
    for x, y in edge:
        if len(used) >= n: break
        if any(abs(x - a) < 2 and abs(y - b) < 14 for a, b in used): continue
        used.append((x, y)); l = r.randrange(lo, hi + 1)
        for k in range(l):
            if y + 1 + k >= p.h - 6: break
            s = 3 if k < l * .35 else 2 if k < l * .75 else 1
            if k > l * .6 and k % 3 == 2: continue
            p.px(x, y + 1 + k, c[min(len(c) - 1, s)], 5)
            if thin > 1 and k < l * .4: p.px(x + 1, y + 1 + k, c[min(len(c) - 1, s - 1)], 5)


# ==================================================================== Mirefen
CY = ['bark_dark:1', 'ash:4', 'ash:5', 'bark_pale:1', 'bark_pale:2', 'bark_pale:3']
def rr(spec): return [tuple(int(RAMP[c.split(':')[0]][int(c.split(':')[1])][i:i + 2], 16) for i in (1, 3, 5)) for c in spec]


def cypress(seed, w=74, h=108, tall=1., pads=6, col=('grass_swamp:0', 'grass_swamp:1', 'grass_swamp:2', 'grass_forest:4', 'grass_swamp:4', 'reed:1', 'reed:2')):
    """A bald cypress: a tall pale trunk that spreads into fins at the water, its leaves in flat clouds with gaps between, old man's beard hanging from them."""
    r = random.Random(seed); p = Pic(w, h); b = rr(CY); c = rr(col); foot = h - 4; cx = w / 2 + r.uniform(-2, 2); top = int(h * (1 - .86 * tall)); lean = r.uniform(-3, 3); m = len(b) - 1; H = foot - top
    at = lambda t: cx + lean * t + 1.6 * math.sin(t * 3.4 + seed)
    # boughs first, behind the trunk, out to each cloud of leaves
    cl = []
    for i in range(pads):
        t = .46 + .54 * (i + .35) / pads; side = (-1 if (i + seed) % 2 else 1); reach = (1 - (t - .46) / .62) * r.uniform(14, 21) * (.75 + .25 * tall) + 3; y = foot - H * t; cl.append((at(t) + side * reach, y - r.uniform(1, 5), r.uniform(12, 16) * (1.12 - .42 * (t - .46) / .54), side, t))
    for x, y, rx, side, t in cl: curve(p, [(at(t - .06), foot - H * (t - .07)), (at(t) + side * 6, foot - H * (t - .05)), (x, y + 3)], 3.2, 1.4, b, 1)
    # the trunk, fluted: fins that flare at the foot
    for y in range(top, foot + 1):
        t = (foot - y) / H; wl = 1.2 + 3.2 * (1 - t) ** .8 + 8.5 * max(0, 1 - t * 3.6) ** 2.1; x0, x1 = at(t) - wl, at(t) + wl
        for x in range(int(round(x0)), int(round(x1))):
            f = (x + .5 - x0) / max(1, x1 - x0); s = m if f < .16 else m - 1 if f < .40 else m - 2 if f < .66 else 2 if f < .84 else 1
            if t < .30: g = math.sin(f * 15.5 + seed); s += -1 if g < -.45 else 1 if g > .8 and f < .6 else 0      # the flutes
            elif (x * 5 + (y + (x * 7) % 5) // 6 * 3 + seed) % 9 == 0: s -= 1
            p.px(x, y, b[max(0, min(m, s))], 1)
    for d in (-1, 1):                                                        # fins that run out along the ground, and knees
        curve(p, [(cx + d * 6, foot - 7), (cx + d * 11, foot - 2), (cx + d * r.uniform(15, 19), foot)], 3.4, 1.2, b, 1)
    for k in range(r.choice([1, 2, 3])):
        x = cx + r.choice([-1, 1]) * r.uniform(16, 26); H2 = r.randrange(4, 9)
        for y in range(H2):
            ww = 1.2 + 2.2 * (1 - y / H2)
            for q in range(int(x - ww), int(x + ww + 1)): p.px(q, foot - y, b[4 if q < x - .4 else 2 if q < x + 1 else 1], 1)
    mo = rr(['grass_swamp:2', 'grass_swamp:3', 'reed:1', 'reed:2'])          # moss on the shaded foot
    for x in range(int(cx - 15), int(cx + 15)):
        for k in range(r.randrange(0, 5)):
            if 0 <= x < w and p.a[foot - k, x, 3]: p.px(x, foot - k, mo[2 if k and x < cx else 1], 1)
    # the leaves: flat clouds, the far ones darker
    order = sorted(cl, key=lambda q: -q[1])
    for i, (x, y, rx, side, t) in enumerate(order):
        ry = rx * .44; balls = [(x, y, rx * .86, ry * .9)] + [(x + (k - 1.5) * rx * .52, y - (2.2 if k in (1, 2) else 0) + r.uniform(-1, 1), rx * .40, ry * .82) for k in range(4)] + [(x - rx * .15, y - ry * .5, rx * .46, ry * .62)]
        crown(p, balls, c, seed + i * 3, 1, part=2, leaf=(2, 1), rough=.30, grain=.24, gap=2, bias=.02 if side < 0 else -.05)
    tx = at(1.); crown(p, [(tx, top + 5, 10 * (.7 + .3 * tall), 5.4), (tx - 5, top + 6, 5, 3.6), (tx + 5, top + 7, 5, 3.4), (tx - 1, top + 1, 5.6, 3.6)], c, seed + 40, 1, part=2, leaf=(2, 1), rough=.30, grain=.24, bias=.05)
    strands(p, 2, rr(['grass_swamp:2', 'grass_swamp:4', 'grass_swamp:6', 'grass_swamp:7']), seed + 5, int(17 * tall) + 3, 5, int(15 * tall) + 3)
    p.outline({1: b[0], 2: c[0], 5: b[0]}, {1: b[1], 2: c[1], 5: b[1]}); return p


def mangrove(seed, w=84, h=88, z=1.):
    """A mangrove: it stands on its roots like a spider on its legs, with a low wide crown in three or four shelves."""
    r = random.Random(seed); p = Pic(w, h); b = rr(['bark_dark:0', 'bark_dark:1', 'soil:3', 'bark_dark:2', 'bark_dark:3', 'bark_pale:2']); c = rr(['leaf_dark:0', 'grass_forest:1', 'leaf_dark:2', 'leaf_dark:3', 'grass_meadow:3', 'grass_meadow:4', 'reed:2']); foot = h - 4; cx = w / 2 + r.uniform(-2, 2); hub = foot - 27 * z; lean = r.uniform(-3, 3); cy = 28 + (1 - z) * 30
    legs = [(-1, .98), (1, 1.), (-1, .66), (1, .62), (-1, .36), (1, .30), (-1, .10)]; r.shuffle(legs); legs.sort(key=lambda q: -q[1])
    for i, (d, k) in enumerate(legs):                                       # the far legs first, darker
        out = d * 30 * k * z + r.uniform(-2, 2); fy = foot - (3 if i < 2 else 0) - r.choice([0, 1]); bb = b if i >= 2 else b[:1] + b[1:-1] + [b[-2]]
        curve(p, [(cx + d * 2, hub + r.uniform(-3, 2)), (cx + out * .62, hub - 6 * z * k), (cx + out * 1.02, fy - 13 * z), (cx + out, fy)], 3.4 * z + .4, 2.0, bb, 1)
        if r.random() < .5: q = r.uniform(.5, .8); curve(p, [(cx + out * q, hub + 5 * z), (cx + out * q * .7, foot - 9), (cx + out * q * .66, foot - 1)], 2.0, 1.4, bb, 1)
    limb(p, cx, hub + 3, cx + lean, cy + 4, 7 * z, 6 * z, b, 1, seed); side = r.choice([-1, 1]); shelves = [(side * 17, 9, 19, 9.5), (-side * 19, 3, 18, 9.5), (side * 8, -7, 21, 10.5), (-side * 7, -14, 16, 8.5)]
    for dx, dy, rx, ry in shelves: curve(p, [(cx + lean * .6, hub - 5 * z), (cx + dx * .4 * z, cy + (dy + 10) * z), (cx + dx * z, cy + dy * z + 3)], 3.6 * z, 1.8, b, 1)
    for i, (dx, dy, rx, ry) in enumerate(shelves): crown(p, ball_ring(r, cx + lean + dx * z, cy + dy * z, rx * z, ry * z, 9, 6.6 * z), c, seed + i * 5, 1, leaf=(3, 2), rough=.24, bias=-.05 + .03 * i)
    strands(p, 2, rr(['bark_dark:2', 'mud:4', 'mud:5', 'reed:1']), seed + 3, int(10 * z), 4, 12)
    p.outline({1: b[0], 2: c[0], 5: b[0]}, {1: b[1], 2: c[1], 5: b[1]}); return p
def shelf(p, x, y, n, d):
    """Shelf fungus: orange plates one over the other on a trunk."""
    f = rr(['rust:0', 'cloth_orange:1', 'cloth_orange:2', 'cloth_orange:3', 'leaf_gold:3'])
    for k in range(n):
        yy = y + k * 4; w = 5 - k % 2
        for i in range(w): p.px(x + d * i, yy, f[4 if i < w - 1 else 3], 6); p.px(x + d * i, yy + 1, f[2 if i else 1], 6)
        for i in range(w - 1): p.px(x + d * i, yy + 2, f[0 if i % 2 else 1], 6)


def silver(seed, w=52, h=92, z=1., fungus=False, moss=True, broken=True):
    """A drowned tree, dead so long that its bark is gone: silver wood, its top snapped off."""
    r = random.Random(seed); p = Pic(w, h); b = rr(['bark_dark:1', 'ash:5', 'ash:6', 'bark_pale:2', 'bark_pale:3', 'bark_pale:4']); foot = h - 4; cx = w / 2 + r.uniform(-3, 3); top = foot - int((h - 14) * z * r.uniform(.84, 1.)); lean = r.uniform(-6, 6); m = len(b) - 1; H = foot - top
    at = lambda t: cx + lean * t * t + math.sin(t * 5 + seed) * 1.2
    def twig(x, y, a, l, wd, dep):
        x1, y1 = x + math.cos(a) * l, y + math.sin(a) * l; x1 = min(w - 4, max(3, x1)); y1 = max(3, y1); curve(p, [(x, y), ((x + x1) / 2 + r.uniform(-2, 2), (y + y1) / 2 + 1.5), (x1, y1)], wd, max(1., wd * .5), b, 1)
        if dep > 0:
            for s in (-1, 1): twig(x + (x1 - x) * .72, y + (y1 - y) * .72, a + s * r.uniform(.5, .9), l * r.uniform(.42, .62), max(1.2, wd * .55), dep - 1)
    n = r.choice([3, 4, 5]) if z > .7 else 2
    for i in range(n): t = .40 + .52 * i / n + r.uniform(-.03, .05); s = 1 if (i + seed) % 2 else -1; twig(at(t), foot - H * t, -1.57 + s * r.uniform(.75, 1.15), r.uniform(10, 19) * (1.15 - .5 * t) * z, 2.8 * z, 1)
    for y in range(top, foot + 1):
        t = (foot - y) / H; wl = 1.1 + 2.5 * (1 - t) + 4.6 * max(0, 1 - t * 5) ** 2; x0, x1 = at(t) - wl, at(t) + wl
        for x in range(int(round(x0)), int(round(x1))):
            f = (x + .5 - x0) / max(1, x1 - x0); s = m if f < .30 else m - 1 if f < .58 else 2 if f < .82 else 1
            if (x * 3 + (y + (x * 11) % 7) // 7 * 5 + seed) % 8 == 0: s -= 1
            p.px(x, y, b[max(1, s)], 1)
    if broken:                                                              # splinters where it broke
        for k, d in enumerate((-2, -1, 0, 1)):
            for q in range(r.randrange(1, 6)): p.px(at(1) + d, top - q, b[m if d < 0 else 3], 1)
    for d in (-1, 1): curve(p, [(cx + d * 3, foot - 4), (cx + d * 7, foot - 1), (cx + d * 11, foot)], 2.6, 1.2, b, 1)
    ink = ramp('ink')
    if z > .8:
        ky = foot - int(H * r.uniform(.28, .40)); kx = at(.33)
        for a in range(-1, 2):
            for q in range(-3, 3):
                if a * a * 2.4 + q * q < 8: p.px(kx + a, ky + q, ink[1], 1)
    if moss: strands(p, 1, rr(['mud:4', 'mud:5', 'mud:6', 'mud:7']), seed + 2, r.randrange(3, 7), 4, 13)
    if fungus: shelf(p, int(at(.16) + 3), foot - int(H * .24), r.choice([2, 3]), 1); shelf(p, int(at(.4) - 3), foot - int(H * .46), 2, -1)
    p.outline({1: b[0], 5: b[0], 6: ramp('rust')[0]}, {1: b[1], 5: b[1], 6: ramp('rust')[0]}); return p


def sallow(seed, w=48, h=62, z=1.):
    """A young willow, all pale green whips."""
    r = random.Random(seed); p = Pic(w, h); b = rr(['bark_dark:0', 'bark_dark:1', 'bark_dark:2', 'bark_dark:3', 'bark_dark:4']); c = rr(['leaf:0', 'grass_meadow:2', 'reed:1', 'skin_goblin:2', 'reed:2', 'reed:3', 'reed:4']); foot = h - 4; cx = w / 2 + r.uniform(-1, 1); y0 = 9 + (1 - z) * 26; H = foot - y0; sx = [0, r.choice([-1, 1]) * 9 * z, r.choice([-1, 1]) * 5 * z]
    for i in range(3): curve(p, [(cx + (i - 1) * 1.2, foot), (cx + (i - 1) * 3, foot - 16 * z), (cx + (i - 1) * 10 * z, y0 + 12 * z)], 3.2 * z, 1.4, b, 1)
    whips = []
    for m, (hx, hy, rad, n) in enumerate(((sx[1], 7, .84, 15), (-sx[1], 9, .80, 15), (0, 0, 1., 24))):      # three heads of them, the middle one the tallest
        for i in range(int(n * z)): u = (i + .5) / int(n * z) * 2 - 1; whips.append((m, r.random(), u + r.uniform(-.06, .06), hx, hy * z, rad))
    whips.sort(key=lambda q: (q[0], q[1]))
    for m, d, u, hx, hy, rad in whips:
        top = y0 + hy + 7 * z * u * u + r.uniform(0, 2); X = cx + hx + u * w * .36 * z * rad; x0 = cx + hx + u * 5 * z; L = (H - hy) * (.80 - .22 * abs(u)) * r.uniform(.62, 1.) * rad; n = int(L * 1.6) + 6
        for k in range(n):
            t = k / n; x = x0 + (X - x0) * min(1, t * 2.4) ** .7; y = top - 2.5 * z * math.sin(min(1, t * 3) * 3.14) + L * max(0, t - .10) ** 1.15 * 1.12
            if y > foot - 2: break
            v = .66 - .40 * u * .8 - .34 * t + .36 * d - (.12 if m < 2 else 0); s = 1 + int(v > .18) + int(v > .36) + int(v > .54) + int(v > .74) + int(v > .94 and t < .5)
            for q in range(2 if t < .75 else 1): p.px(x + q, y, c[max(1, min(6, s - (q and 1)))], 2)
            if k % 4 == 1 and t > .2: p.px(x - 1, y + 1, c[max(1, min(6, s))], 2)
    p.outline({1: b[0], 2: c[0]}, {1: b[1], 2: c[1]}); return p
def bigwillow(seed, w=84, h=100):
    """An old willow: a thick split trunk and a curtain that nearly reaches the ground."""
    r = random.Random(seed); p = Pic(w, h); b = rr(['bark_dark:0', 'bark_dark:1', 'bark_dark:2', 'bark_dark:3', 'bark_dark:4']); c = rr(['grass_swamp:0', 'grass_swamp:1', 'grass_swamp:2', 'grass_swamp:3', 'grass_swamp:4', 'reed:1', 'reed:2']); foot = h - 4; cx = w / 2; d = r.choice([-1, 1]); f = leaf_field(w, h, seed + 9, (1, 4))
    def veil(lo, hi, front):
        x = lo
        while x < hi:
            q = max(0., 1 - abs((x - cx) / 38) ** 3.2); y0 = 26 + 12 * (1 - q); l = int(r.randrange(26, 50) * (.62 + .38 * q)) + (8 if not front else 0)
            for y in range(int(y0), min(foot - 5, int(y0 + l))):
                for k in range(3 if y < y0 + l - 7 else 2 if y < y0 + l - 3 else 1):
                    v = .62 - (x + k - cx) / 90 - (y - 30) / 118 + .2 * f[y, int(x + k) % w] - (.26 if k == 2 else 0) - (0 if front else .34); s = 1 + int(v > .20) + int(v > .38) + int(v > .56) + int(v > .74); p.px(x + k, y, c[min(6, s)], 2)
            x += r.choice([3, 3, 4]) if front else 3
    veil(5, w - 5, False); trunk(p, cx, foot, foot - 34, 11, b, seed, roots=4, lean=0, flare=1.8, moss=rr(['grass_swamp:1', 'grass_swamp:2', 'grass_swamp:4', 'reed:1', 'reed:2']) and 'x' and None)
    for s, l in ((-1, 24), (1, 23), (d, 8)): curve(p, [(cx + s * 2, foot - 26), (cx + s * l * .4, foot - 46), (cx + s * l, 30)], 6, 2.6, b, 1)
    crown(p, ball_ring(r, cx, 24, 37, 19, 13, 10.5), c, seed, 1); veil(4, cx - 12, True); veil(cx + 11, w - 5, True)
    p.outline({1: b[0], 2: c[0]}, {1: b[1], 2: c[1]}); return p


def tallreeds(seed, w=26, h=36, n=13, tails=3):
    """Reeds taller than a hero: pale stalks, a few brown heads."""
    r = random.Random(seed); p = Pic(w, h); c = rr(['mud:2', 'grass_swamp:3', 'reed:1', 'mud:6', 'straw:2', 'straw:3', 'straw:4']); hd = rr(['bark:0', 'bark:1', 'bark:2', 'bark:3', 'bark:4']); foot = h - 3; st = []
    for i in range(n): a = (i - (n - 1) / 2) / ((n - 1) / 2); st.append((a + r.uniform(-.1, .1), r.uniform(.62, 1.) * (1 - .22 * abs(a)), (i * 7 + seed) % 3))
    st.sort(key=lambda q: -q[2])
    for i, (a, l, back) in enumerate(st):
        H = (h - 7) * l; x0 = w / 2 + a * w * .27; bow = a * w * .17 + r.uniform(-1.5, 1.5)
        for k in range(int(H * 1.6)):
            t = k / (H * 1.6); x = x0 + bow * t * t; y = foot - H * t; s = [5, 4, 2][back] if t > .55 else [4, 3, 2][back] if t > .22 else [2, 1, 1][back]
            p.px(x, y, c[s], 2)
            if t < .5 and back < 2: p.px(x + 1, y, c[max(1, s - 1)], 2)
        if i >= n - tails:                                                   # a head
            X, Y = x0 + bow, foot - H
            for q in range(6): p.px(X, Y - 1 + q, hd[3 if q < 4 else 2], 3); p.px(X + 1, Y - 1 + q, hd[2 if q < 4 else 1], 3)
            p.px(X, Y - 3, c[5], 2); p.px(X, Y - 2, c[4], 2)
        elif r.random() < .6:                                                # a leaf that bends over
            X, Y = x0 + bow * .5, foot - H * .7; d = 1 if a > 0 else -1
            for q in range(r.randrange(4, 8)): p.px(X + d * q, Y - 2 + q * q * .16, c[4 if q < 4 else 3], 2)
    p.outline({2: c[0], 3: hd[0]}, {2: c[0], 3: hd[0]}); return p


def iris(seed, w=20, h=24):
    """Marsh iris: swords of leaf and violet flags with a gold tongue."""
    r = random.Random(seed); p = Pic(w, h); g = rr(['leaf_dark:0', 'grass_meadow:2', 'grass_meadow:3', 'grass_meadow:4', 'reed:2', 'reed:3']); v = rr(['petal_violet:0', 'petal_violet:1', 'petal_violet:2', 'petal_violet:3', 'petal_violet:4']); y_ = ramp('petal_yellow'); foot = h - 3
    for i in range(7):
        a = (i - 3) / 3; H = r.uniform(9, 15) * (1 - .25 * abs(a)); x0 = w / 2 + a * 3
        for k in range(int(H * 1.5)): t = k / (H * 1.5); x = x0 + a * 5.6 * t * t; p.px(x, foot - H * t, g[(4 if a < .1 else 3) - (t < .35)], 2)
        if abs(a) > .6: p.px(x0 + a * 7, foot - H * .9, g[2], 2)
    for i in range(r.choice([2, 3])):
        x = w * (.26 + .25 * i) + r.uniform(-1, 1); H = r.randrange(12, 18); [p.px(x, foot - k, g[3], 2) for k in range(H)]; y = foot - H
        for a, b, s in ((-1, -2, 4), (0, -3, 4), (1, -2, 3), (0, -2, 3), (0, -1, 2), (-2, 0, 3), (-1, 0, 3), (1, 0, 2), (2, 0, 2), (-2, 1, 2), (2, 1, 1), (0, 1, 1), (-1, -1, 3), (1, -1, 2)): p.px(x + a, y + b, v[s], 4)
        p.px(x, y, y_[3], 4)
    p.outline({2: g[0], 4: v[0]}, {2: g[0], 4: v[0]}); return p
def tussock(seed, w=28, h=20):
    """A cushion of sedge with its hair hanging over it."""
    r = random.Random(seed); p = Pic(w, h); c = rr(['grass_swamp:0', 'grass_swamp:1', 'grass_swamp:3', 'grass_swamp:5', 'reed:2', 'reed:3', 'straw:3']); foot = h - 3; cx = w / 2; st = []
    for i in range(46): st.append((r.random(), r.uniform(-1, 1)))
    st.sort()
    for d, u in st:                                                         # d: 0 the far side, 1 the near one
        H = (11.5 - 4.5 * d) * (1 - .30 * u * u) * r.uniform(.9, 1.06); X = cx + u * w * .42; x0 = cx + u * 2.5; n = 40
        for k in range(n):
            t = k / n; x = x0 + (X - x0) * t; y = foot - 1 - 4 * H * t * (1.06 - t) * .98 - 1.5 * (1 - d) * (1 - t)
            if y > foot or t > .97: break
            s = 1 + int(d * 2.2) + int(.18 < t < .62 and u < .25) + int(.24 < t < .5 and u < -.1 and d > .4) + int(t > .3 and u < .5 and d > .75) - int(t > .86); p.px(x, y, c[max(1, min(6, s))], 2)
    p.outline({2: c[0]}, {2: c[0]}); return p
def deadfall(seed, w=72, h=34, fungus=True):
    """A silver trunk that came down long ago: half in the ground, moss along its back, orange shelves on its side."""
    r = random.Random(seed); p = Pic(w, h); b = rr(['bark_dark:0', 'bark_dark:1', 'bark_dark:2', 'bark_pale:1', 'bark_pale:2', 'bark_pale:3']); foot = h - 5; mo = rr(['grass_swamp:1', 'grass_swamp:2', 'reed:1', 'reed:2', 'reed:3']); y0, y1 = foot - 9, foot - 5
    for i in range(4): d = [-1, 1, -1, 1][i]; curve(p, [(9, y0 + 2), (5 - (i > 1) * 2, y0 - 6 + 9 * (i % 2)), (3 + i, y0 - 13 + 21 * (i % 2))], 3, 1.2, b, 1)      # its root plate
    curve(p, [(w * .52, y0), (w * .58, y0 - 10), (w * .68, y0 - 15)], 3.4, 1.4, b, 1); curve(p, [(w * .74, y0 + 1), (w * .84, y0 - 6), (w * .88, y0 - 8)], 2.6, 1.2, b, 1)
    for x in range(8, w - 6):
        t = (x - 8) / (w - 14); wl = 7.5 - 3.6 * t; cy = y0 + (y1 - y0) * t + math.sin(x * .16 + seed) * .8
        for y in range(int(round(cy - wl)), int(round(cy + wl))):
            f = (y + .5 - cy + wl) / (2 * wl); s = 5 if f < .18 else 4 if f < .42 else 3 if f < .66 else 2 if f < .86 else 1
            if (y * 3 + ((x + y * 5) // 9) * 7 + seed) % 8 == 0: s -= 1
            p.px(x, y, b[max(0, s)], 1)
        if (x * 7 + seed) % 11 < 8 and .08 < t < .82:
            for k in range(1 + (x * 5 + seed) % 3): p.px(x, cy - wl + k - .6, mo[3 if k == 0 else 2], 4)
    for k in range(9):                                                       # the broken end
        a = k / 8 * 6.28; p.px(w - 7 + math.cos(a) * 1.6, y1 + math.sin(a) * 3.4, b[4], 1)
    if fungus:
        for i, x in enumerate((w * .28, w * .40, w * .62)): f = rr(['rust:0', 'cloth_orange:1', 'cloth_orange:2', 'cloth_orange:3', 'leaf_gold:3']); y = foot - 7 + i % 2 * 2; [p.px(x + q, y, f[4 if q < 4 else 3], 6) for q in range(6)]; [p.px(x + q, y + 1, f[2], 6) for q in range(6)]; [p.px(x + 1 + q, y + 2, f[1], 6) for q in range(4)]
    p.outline({1: b[0], 4: mo[0], 6: ramp('rust')[0]}, {1: b[1], 4: mo[1], 6: ramp('rust')[0]}); return p


def fenrock(seed, w=34, h=28):
    """A boulder the moss has got to."""
    r = random.Random(seed); p = Pic(w, h); c = ramp('stone'); foot = h - 3; k = seed % 3; cap = ('reed', 5, 2)
    if k == 0: boulder(p, w * .46, foot, w * .40, h * .42, c, seed, cap=cap); boulder(p, w * .86, foot, 4, 3.4, c, seed + 3, seams=False)
    elif k == 1: boulder(p, w * .64, foot - 1, w * .27, h * .44, c, seed, cap=cap); boulder(p, w * .28, foot, w * .24, h * .30, c, seed + 1, cap=cap)
    else: boulder(p, w * .52, foot, w * .42, h * .35, c, seed, cap=cap); boulder(p, w * .20, foot - 2, w * .16, h * .26, c, seed + 9, cap=cap)
    q = ramp('reed'); p.outline({1: c[0], 3: q[0]}, {1: c[1], 3: q[0]}); return p


# ==================================================================== Emberfall
def burnt(seed, w=56, h=98, z=1., hollow=False, kind=0):
    """What the fire left of a tree: a black spire with a pale edge of ash on everything that faces up, embers still alive in its splits."""
    r = random.Random(seed); p = Pic(w, h); b = rr(['coal:0', 'coal:1', 'basalt:1', 'coal:2', 'basalt:3', 'ash:7', 'stone:4']); fi = ramp('fire'); foot = h - 4; lean = {0: 5, 1: 4, 2: 15, 3: 5}[kind] * r.choice([-1, 1]) * r.uniform(.5, 1.); cx = w / 2 + r.uniform(-2, 2) - lean * .35; top = foot - int((h - 13) * z * r.uniform(.88, 1.)); H = foot - top
    at = lambda t: cx + lean * t ** 1.6 + math.sin(t * 4 + seed) * 1.4; fat = {0: 1., 1: 1.6, 2: 1.0, 3: 1.2}[kind]
    def stub(x, y, a, l, wd, dep):
        x1, y1 = min(w - 4, max(3, x + math.cos(a) * l)), max(3, y + math.sin(a) * l); curve(p, [(x, y), ((x + x1) / 2, (y + y1) / 2 + r.uniform(0, 3)), (x1, y1)], wd, max(1.3, wd * .55), b[:5], 1)
        if dep > 0:
            for s in ((-1, 1) if r.random() < .7 else (r.choice([-1, 1]),)): stub(x + (x1 - x) * .8, y + (y1 - y) * .8, a + s * r.uniform(.4, .8), l * r.uniform(.4, .65), max(1.4, wd * .55), dep - 1)
    n = {0: 5, 1: 2, 2: 4, 3: 2}[kind] if z > .7 else 2
    for i in range(n): t = .36 + .54 * i / n + r.uniform(-.03, .05); s = 1 if (i + seed) % 2 else -1; stub(at(t), foot - H * t, -1.57 + s * r.uniform(.6, 1.05), r.uniform(9, 19) * (1.2 - .7 * t) * z, 3.6 * z * fat ** .5, 1 if z > .7 else 0)
    if kind == 3: stub(at(.52), foot - H * .52, -1.57 + (.42 if lean < 0 else -.42), H * .46, 6.5 * z, 1)      # forked: a second top
    for y in range(top, foot + 1):
        t = (foot - y) / H; wl = (1.1 + 3.0 * (1 - t) ** .9) * fat + 6 * max(0, 1 - t * 5.2) ** 2; x0, x1 = at(t) - wl, at(t) + wl; nn = max(1, x1 - x0)
        for x in range(int(round(x0)), int(round(x1))):
            q = x + .5 - x0; f = q / nn; s = 5 if q < 1.2 and (y * 7 + seed) % 11 < 8 else 4 if f < .26 else 3 if f < .50 else 2 if f < .80 else 1
            if (x // 2 + y // 4 * 2 + seed) % 5 == 0 and .2 < f: s = max(1, s - 1)                    # burned into scales
            p.px(x, y, b[s], 1)
    for k, d in enumerate((-2, -1, 0, 1, 2)):
        for q in range(r.randrange(0, 8)): p.px(at(1) + d * fat, top - q, b[5 if d == -2 else 4 if d < 0 else 2], 1)
    for d in (-1, 1): curve(p, [(cx + d * 3 * fat, foot - 5), (cx + d * 8, foot - 2), (cx + d * r.uniform(11, 15), foot)], 3.2, 1.3, b[:5], 1)
    a = p.a[..., 3] > 0; up = a & ~np.roll(a, 1, 0)                         # ash on what faces up: it is what lets a black tree be seen on black ground
    for y, x in zip(*np.nonzero(up)):
        if (x * 13 + y * 7 + seed) % 9 < 7 and 1 < y < foot - 2: p.px(x, y, b[6 if x < cx + 8 else 5], 1)
        if (x * 13 + y * 7 + seed) % 9 < 3 and y + 1 < foot - 2 and p.a[y + 1, x, 3]: p.px(x, y + 1, b[5], 1)
    if hollow:                                                              # alight inside: a split that opens downward, brightest at the bottom
        y0 = foot - int(H * .46); y1 = foot - 6; rq = random.Random(seed + 8)
        for y in range(y0, y1):
            u = (y - y0) / (y1 - y0); ww = (.5 + 3.0 * fat ** .5 * u ** 1.2) * (1 if u < .9 else .7) + .5 * math.sin(y * .9 + seed); kx = at((foot - y) / H) + .6
            for x in range(-int(round(ww)) - 1, int(round(ww)) + 2):
                e = abs(x) / max(.6, ww); heat = u * 1.15 - e * .75 + .1 * math.sin(x * 2.1 + y * .7); p.px(kx + x, y, b[0] if e > 1.02 else fi[4 if heat > .74 else 3 if heat > .48 else 2 if heat > .20 else 1 if heat > -.05 else 0], 7 if e <= 1.02 else 1)
    q_ = random.Random(seed + 4)
    for _ in range(7 if z > .7 else 3):
        x, y = q_.randrange(int(cx - 4), int(cx + 5)), q_.randrange(foot - int(H * .7), foot - 2)
        for k in range(q_.randrange(3, 8)):
            if 0 <= y - k < h and 0 <= x < w and p.z[y - k, x] == 1 and p.a[y - k, x, 3]: p.px(x, y - k, fi[3 if k % 4 == 1 else 2 if k % 2 else 1], 7)
            if q_.random() < .4: x += q_.choice([-1, 1])
    p.outline({1: b[0], 7: fi[0]}, {1: b[1], 7: fi[0]}); return p
def ashbirch(seed, w=52, h=82, z=1.):
    """What comes up first when the ash has cooled: slim white birches with a few leaves like sparks."""
    r = random.Random(seed); p = Pic(w, h); b = rr(['stone:1', 'stone:3', 'cloth_gray:3', 'marble:2', 'marble:3', 'marble:4']); c = rr(['rust:0', 'rust:1', 'cloth_orange:1', 'leaf_gold:1', 'leaf_gold:2', 'leaf_gold:3']); ink = ramp('basalt'); foot = h - 4; n = r.choice([2, 3]) if z > .7 else 1; tops = []
    for i in range(n):
        d = (i - (n - 1) / 2); x0 = w / 2 + d * 6; H = (h - 16) * z * r.uniform(.78, 1.) * (1 - .12 * (i % 2)); x1 = w / 2 + d * 15 + r.uniform(-3, 3); mid = ((x0 + x1) / 2 - d * 2, foot - H * .5); P = curve(p, [(x0, foot), mid, (x1, foot - H)], 3.6 * z + .4, 1.1, b, 1)
        for k in range(4, 50, 5):                                          # the black marks on its bark
            x, y = P[k]; ww = 1 + k % 3 // 2; [p.px(x - 1 + q, y, ink[1 if q else 2], 1) for q in range(ww + 1)]
        for t in (.40, .52, .64, .76, .86):
            for s in (-1, 1):
                if r.random() < .8: q = P[int(t * 60)]; l = r.uniform(7, 13) * (1.25 - t) * z + 2; e = curve(p, [tuple(q), (q[0] + s * l * .5, q[1] - 4), (q[0] + s * l, q[1] - 6 - 3 * t)], 1.4, 1., b[:5], 1); tops.append(e[-1]); tops.append(e[34])
        tops.append(P[-1])
    r.shuffle(tops)
    for x, y in tops:
        for _ in range(r.randrange(2, 6)):
            a, q = x + r.gauss(0, 2.6), y + r.gauss(0, 2.0); s = 5 if a < x - .5 and q < y else 4 if q < y else 3 if a < x + 1 else 2; p.px(a, q, c[s], 2); p.px(a + 1, q, c[max(1, s - 1)], 2)
            if r.random() < .4: p.px(a, q + 1, c[max(1, s - 2)], 2)
    p.outline({1: ink[1], 2: c[0]}, {1: ink[2], 2: c[0]}); return p
def fireweed(seed, w=22, h=32, n=5):
    """Fireweed: the first color to come back, tall spires of it."""
    r = random.Random(seed); p = Pic(w, h); g = rr(['leaf_dark:0', 'leaf_dark:2', 'leaf_dark:3', 'grass_meadow:3', 'grass_meadow:5']); v = rr(['leaf_blossom:0', 'cloth_red:1', 'crystal_pink:1', 'leaf_blossom:2', 'crystal_pink:3', 'leaf_blossom:5']); foot = h - 3; xs = [(i - (n - 1) / 2) for i in range(n)]; r.shuffle(xs)
    for i, d in enumerate(xs):
        x0 = w / 2 + d * 1.8; H = r.uniform(.58, 1.) * (h - 6) * (1 - .10 * abs(d)); X = x0 + d * 1.7
        for k in range(int(H)):
            t = k / H; x = x0 + (X - x0) * t
            if t < .40:
                p.px(x, foot - k, g[2], 2)
                if k % 3 == 1: s = 1 if (k // 3 + i) % 2 else -1; [p.px(x + s * q, foot - k - q // 2, g[4 if s < 0 else 3], 2) for q in (1, 2, 3)]
            else:
                u = (t - .40) / .60; ww = 2.3 * (1 - u) ** 1.1
                for q in range(-int(round(ww)), int(round(ww)) + 1):
                    if abs(q) == int(round(ww)) and ww > 1 and (k + q + i) % 3 == 0: continue
                    s = 4 if q < 0 else 3 if q == 0 else 2; s += 1 if (k * 2 + q) % 5 == 0 and q <= 0 else 0; s -= 1 if u > .82 else 0; p.px(x + q, foot - k, v[max(1, min(5, s))], 4)
    p.outline({2: g[0], 4: v[0]}, {2: g[0], 4: v[0]}); return p
def scrub(seed, w=30, h=24):
    """Ash scrub: a gray thorn bush with rust at its tips."""
    r = random.Random(seed); p = Pic(w, h); b = rr(['basalt:0', 'ash:4', 'ash:5', 'ash:6', 'ash:7', 'stone:4']); f = rr(['rust:0', 'rust:1', 'cloth_orange:2', 'leaf_gold:3']); foot = h - 3
    for i in range(15):
        a = -1.57 + (i - 7) / 7 * 1.25 + r.uniform(-.08, .08); l = r.uniform(.72, 1.) * (h - 7) * (1 - .12 * abs(i - 7) / 7); x1, y1 = w / 2 + math.cos(a) * l * .98, foot - 1 + math.sin(a) * l; P = curve(p, [(w / 2 + (i - 7) * .5, foot), (w / 2 + (x1 - w / 2) * .4, foot - (foot - y1) * .62), (x1, y1)], 1.9, 1., b if i % 2 else b[:5], 1)
        for t in (30, 42, 52): q = P[t]; s = r.choice([-1, 1]); [p.px(q[0] + s * k, q[1] - k, b[3 if s < 0 else 2], 1) for k in (1, 2)]
        for q in (P[-1], P[46]): p.px(q[0], q[1], f[3 if a < -1.6 else 2], 3); p.px(q[0] + 1, q[1], f[1], 3); p.px(q[0], q[1] - 1, f[2], 3)
    p.outline({1: b[0], 3: f[0]}, {1: b[0], 3: f[0]}); return p


def cinderrock(seed, w=34, h=28, hot=False):
    """A lump of slag, black glass and stone together, ash on its shoulders."""
    r = random.Random(seed); p = Pic(w, h); c = rr(['basalt:0', 'basalt:1', 'slate:1', 'basalt:3', 'slate:2', 'basalt:4', 'slate:4']); foot = h - 3; k = seed % 3; cap = ('ash', 4, 6)
    if k == 0: boulder(p, w * .48, foot, w * .40, h * .42, c, seed, cap=cap); boulder(p, w * .86, foot, 4, 3.4, c, seed + 3, seams=False)
    elif k == 1: boulder(p, w * .64, foot - 1, w * .27, h * .45, c, seed, cap=cap); boulder(p, w * .28, foot, w * .24, h * .30, c, seed + 1, cap=cap)
    else: boulder(p, w * .50, foot, w * .42, h * .36, c, seed, cap=cap); boulder(p, w * .18, foot + 1, 4.2, 3.4, c, seed + 7, seams=False)
    if hot:
        fi = ramp('fire'); z = p.z == 1; rq = random.Random(seed + 2)
        for _ in range(4):
            x, y = w * rq.uniform(.25, .75), foot - h * rq.uniform(.1, .5); a = rq.uniform(-2.4, -.7)
            for q in range(rq.randrange(6, 13)):
                x += math.cos(a); y += math.sin(a) * .8; a += rq.uniform(-.5, .5)
                if 0 <= int(y) < h and 0 <= int(x) < w and z[int(y), int(x)]: p.px(x, y, fi[3 if q % 3 else 2], 7)
    q = ramp('ash'); p.outline({1: c[0], 3: q[1], 7: c[0]}, {1: c[1], 3: q[2], 7: c[0]}); return p


def columns(seed, w=50, h=56, n=6, hot=False):
    """Posts of basalt, six-sided, standing together at uneven heights with their flat tops to the light."""
    r = random.Random(seed); p = Pic(w, h); c = rr(['basalt:0', 'basalt:1', 'basalt:2', 'slate:1', 'basalt:3', 'slate:2', 'basalt:4', 'slate:4', 'stone:4']); foot = h - 4; pw = 11; rows = {6: (2, 3, 2), 5: (1, 2, 2), 4: (1, 2, 1)}[n]; cols = []; tilt = r.choice([-1, 1])
    for j, k in enumerate(rows):
        for i in range(k): d = (i - (k - 1) / 2) * pw + (0 if k % 2 else 0); e = abs(d + tilt * 6) / (w * .5); cols.append((w / 2 + d, foot - 7 + j * 3.5, (h - 17) * max(.22, 1 - .62 * e - .20 * j) * r.uniform(.74, 1.)))
    for x, y, hh in cols:
        x = int(round(x)); y = int(y); top = int(y - hh); hw = pw // 2
        for yy in range(top, y + 1):
            for q in range(-hw, hw + 1):
                s = 6 if q <= -3 else 4 if q <= 1 else 1; low = (yy - top) / max(1, hh)
                if q == -hw and s: s = 5
                if low > .75: s = max(0, s - 1)
                if (yy + x * 5) % 17 == 0 and yy > top + 4: s = max(0, s - 2)                         # a joint
                p.px(x + q, yy, c[s], 1)
            p.px(x + 2, yy, c[2 if (yy - top) < hh * .75 else 1], 1)
        for yy, ww in ((-4, hw - 3), (-3, hw - 1), (-2, hw), (-1, hw), (0, hw), (1, hw - 1), (2, hw - 3)):      # its top: a flat hexagon
            for q in range(-ww, ww + 1): p.px(x + q, top + yy, c[8 if q < -ww + 2 and yy < 1 else 7 if q < 2 else 6], 1)
        for q in range(-hw + 3, hw - 2): p.px(x + q, top + 3, c[0], 1)
        p.px(x - hw + 1, top + 2, c[0], 1); p.px(x - hw + 2, top + 2, c[0], 1); p.px(x + hw - 1, top + 2, c[0], 1); p.px(x + hw - 2, top + 2, c[0], 1)
    if hot:
        fi = ramp('fire')
        for x, y, hh in cols[-3:]: [p.px(x + 5, y - q, fi[3 if q % 4 else 2], 7) for q in range(int(hh * .5))]
    p.outline({1: c[0], 7: c[0]}, {1: c[1], 7: c[0]}); return p


def burntstump(seed, w=22, h=20):
    """The foot of a burned tree, hollow, a little life left at the bottom of it."""
    r = random.Random(seed); p = Pic(w, h); b = rr(['coal:0', 'coal:1', 'basalt:1', 'coal:2', 'basalt:3', 'ash:7']); fi = ramp('fire'); foot = h - 4; cx = w / 2; H = r.choice([7, 9, 10])
    for q in range(-6, 7):
        top = foot - H - [0, 2, 4, 1, 0, 1, 0, 2, 3, 1, 0, 2, 0][q + 6] * (1 if seed % 2 else .6) + abs(q) * .2
        for y in range(int(top), foot + 1): wide = 6 if y > foot - 3 else 5; abs(q) <= wide and p.px(cx + q, y, b[4 if q < -3 else 3 if q < 0 else 2 if q < 4 else 1], 1)
        abs(q) < 6 and p.px(cx + q, top, b[5 if q < 3 else 4], 1)
    for y in range(-1, 3):                                                   # looked into from above: it is hollow, and red at the bottom
        for q in range(-4, 5): (q / 4.6) ** 2 + ((y - .5) / 2.2) ** 2 < 1 and p.px(cx + q, foot - H + 1 + y, b[0] if y < 1 else fi[2 if abs(q + seed % 3 - 1) < 2 else 1], 7 if y > 0 else 1)
    for d in (-1, 1): curve(p, [(cx + d * 4, foot - 2), (cx + d * 8, foot)], 2.6, 1.3, b[:5], 1)
    x, y = cx - 3 + seed % 3, foot - 2; [p.px(x + k // 2, y - k, fi[2 if k % 2 else 1], 7) for k in range(4)]; p.outline({1: b[0], 7: b[0]}, {1: b[1], 7: b[0]}); return p


KINDS = {      # name: [the looks, what is kept of an ordinary prop: solid, harvest, hp, sway], the ground it is looked at on
    'tree_cypress0': [[lambda: cypress(1), lambda: cypress(2), lambda: cypress(5, pads=5), lambda: cypress(8, tall=.80, pads=5), lambda: cypress(11, tall=.62, pads=4)], (1, 'wood', 5, True), 'fen_moss'],
    'tree_mangrove0': [[lambda: mangrove(1), lambda: mangrove(2), lambda: mangrove(4), lambda: mangrove(7, z=.72), lambda: mangrove(9, z=.60)], (1, 'wood', 5, True), 'fen_mud'],
    'tree_silver0': [[lambda: silver(1, fungus=True), lambda: silver(2), lambda: silver(3, moss=False), lambda: silver(4, fungus=True), lambda: silver(6, z=.62), lambda: silver(9, z=.46, moss=False)], (1, 'wood', 4, False), 'fen_mud'],
    'tree_sallow0': [[lambda: sallow(1), lambda: sallow(2), lambda: sallow(3, z=.76), lambda: sallow(5, z=.6)], (1, 'wood', 3, True), 'fen_moss'],
    'tree_oldwillow0': [[lambda: bigwillow(1), lambda: bigwillow(2), lambda: bigwillow(3)], (1, 'wood', 6, True), 'fen_moss'],
    'reeds_tall': [[lambda: tallreeds(1), lambda: tallreeds(2, n=11, tails=2), lambda: tallreeds(3, n=15, tails=4), lambda: tallreeds(4, n=9, tails=0)], (0, 'fiber', 2, True), 'fen_mud'],
    'fen_iris': [[lambda: iris(1), lambda: iris(2), lambda: iris(3)], (0, None, 0, True), 'fen_moss'],
    'fen_tussock': [[lambda: tussock(1), lambda: tussock(2), lambda: tussock(3)], (0, 'fiber', 1, True), 'fen_moss'],
    'fen_deadfall': [[lambda: deadfall(1), lambda: deadfall(2, fungus=False), lambda: deadfall(3)], (1, 'wood', 5, False), 'fen_mud'],
    'rock_fen': [[lambda: fenrock(1), lambda: fenrock(2), lambda: fenrock(3), lambda: fenrock(4)], (1, 'stone', 4, False), 'fen_moss'],
    'tree_burnt0': [[lambda: burnt(1), lambda: burnt(2, hollow=True, kind=1), lambda: burnt(3, kind=2), lambda: burnt(4, kind=3), lambda: burnt(6), lambda: burnt(8, kind=2, z=.86), lambda: burnt(7, z=.6), lambda: burnt(9, z=.40, kind=1)], (1, 'wood', 4, False), 'basalt'],
    'tree_ashbirch0': [[lambda: ashbirch(1), lambda: ashbirch(2), lambda: ashbirch(3, z=.8), lambda: ashbirch(4, z=.6)], (1, 'wood', 3, True), 'ashfall'],
    'stump_burnt0': [[lambda: burntstump(1), lambda: burntstump(2), lambda: burntstump(4)], (0, 'wood', 2, False), 'ashfall'],
    'fireweed': [[lambda: fireweed(1), lambda: fireweed(2, n=4), lambda: fireweed(3, n=6)], (0, 'fiber', 1, True), 'ashfall'],
    'ash_scrub': [[lambda: scrub(1), lambda: scrub(2), lambda: scrub(3)], (0, 'fiber', 2, True), 'basalt'],
    'rock_cinder': [[lambda: cinderrock(1), lambda: cinderrock(2), lambda: cinderrock(3), lambda: cinderrock(5, hot=True)], (1, 'stone', 4, False), 'basalt'],
    'rock_columns': [[lambda: columns(1), lambda: columns(2), lambda: columns(3, n=5), lambda: columns(5, n=4), lambda: columns(4, n=5, hot=True)], (1, 'stone', 6, False), 'causeway'],
}


def look(names, path, k=3, per=0):
    import json
    ti = Image.open(os.path.join(R, 'assets/world/turf.png')).convert('RGB'); at = json.load(open(os.path.join(R, 'data/turf.json')))['at']; rows = []
    for n in names:
        pics = [Image.fromarray(f().a) for f in KINDS[n][0]]; w = sum(p.width + 6 for p in pics) + 6; h = max(p.height for p in pics) + 6; g = at[KINDS[n][2]]; bg = ti.crop((g[0] * 512, g[1] * 512, g[0] * 512 + 512, g[1] * 512 + 512)); W = Image.new('RGB', (w, h)); [W.paste(bg, (x, y)) for x in range(0, w, 512) for y in range(0, h, 512)]; x = 6
        for p in pics: W.paste(p, (x, h - p.height - 2), p); x += p.width + 6
        rows.append(W)
    W = Image.new('RGB', (max(r.width for r in rows), sum(r.height for r in rows)), (30, 30, 34)); y = 0
    for r in rows: W.paste(r, (0, y)); y += r.height
    W.resize((W.width * k, W.height * k), 0).save(path); print(W.size, names)


if __name__ == '__main__':
    a = sys.argv[1:]; look([n for n in (a[1:] if len(a) > 1 else KINDS)], '/tmp/lands/trees.png', 3)
