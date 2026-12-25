# 1.7.0: trees, painted again. A crown is built of leaf clusters, back to front; each cluster is a ball of leaves lit from the top left, with
# a leafy edge, shade where the one above hangs over it, and gaps where a branch shows. A trunk has roots, bark and forks that go up into the
# crown. Each kind has several shapes ("looks" in data/props.json), picked by where it stands, so a wood is never one picture over and over.
#   python3 art171_trees.py             paints the looks into assets/world/props.png and data/props.json
#   python3 art171_trees.py view        only writes /tmp/t171.png
import json, math, os, random, sys
import numpy as np
from PIL import Image
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAMP = json.load(open(os.path.join(R, 'data/palette.json')))['ramps']
def ramp(k): return [tuple(int(h[i:i + 2], 16) for i in (1, 3, 5)) for h in (RAMP[k] if isinstance(k, str) else k)]
L = np.array([-.52, -.70, .49])

class Pic:
    def __init__(s, w, h): s.w, s.h = w, h; s.a = np.zeros((h, w, 4), np.uint8); s.z = np.zeros((h, w), int)      # z: which part a pixel is of
    def px(s, x, y, c, part=1):
        x, y = int(x), int(y)
        if 0 <= x < s.w and 0 <= y < s.h: s.a[y, x] = (*c, 255); s.z[y, x] = part
    def outline(s, dark, lit=None):
        """One pixel round everything: dark, and one step lighter on the side the sun is on."""
        o = s.a[..., 3] > 0; p = np.pad(o, 1); up, dn, lf, rt = p[:-2, 1:-1], p[2:, 1:-1], p[1:-1, :-2], p[1:-1, 2:]
        ring = ~o & (up | dn | lf | rt); z = np.pad(s.z, 1); lab = np.maximum.reduce([z[:-2, 1:-1], z[2:, 1:-1], z[1:-1, :-2], z[1:-1, 2:]])
        for y, x in zip(*np.nonzero(ring)):
            d = dark[lab[y, x]] if lab[y, x] in dark else dark[1]; l = (lit or {}).get(lab[y, x], d); sun = (dn[y, x] or rt[y, x]) and not (up[y, x] or lf[y, x]); s.a[y, x] = (*(l if sun else d), 255)

def leaf_field(w, h, seed, size=(3, 2), n=None):
    """A field of leaves: each leaf is a small lozenge with a shade of its own, -1..1."""
    r = random.Random(seed); f = np.zeros((h, w)); a, b = size
    for _ in range(n or w * h // 3):
        x, y, v = r.randrange(w), r.randrange(h), r.uniform(-1, 1); sl = r.choice([-1, 0, 1])
        for j in range(b):
            for i in range(a):
                if b > 1 and a > 2 and (i, j) in ((0, 0), (a - 1, b - 1)): continue
                f[(y + j) % h, (x + i + (sl if j else 0)) % w] = v
    return f

def crown(p, balls, col, seed, first=1, part=2, rough=.17, leaf=(3, 2), grain=.16, whole=.45, gap=2, bias=0.):
    """balls: (x, y, rx, ry), painted in order. col: the ramp, dark to light."""
    w, h = p.w, p.h; yy, xx = np.mgrid[0:h, 0:w] + .5; lf = leaf_field(w, h, seed, leaf); ed = leaf_field(w, h, seed + 1, leaf)
    x0 = min(b[0] - b[2] for b in balls); x1 = max(b[0] + b[2] for b in balls); y0 = min(b[1] - b[3] for b in balls); y1 = max(b[1] + b[3] for b in balls)
    gx, gy = (xx - (x0 + x1) / 2) / max(1, (x1 - x0) / 2), (yy - (y0 + y1) / 2) / max(1, (y1 - y0) / 2); light = np.full((h, w), -9.); own = np.full((h, w), -1)
    for k, (bx, by, rx, ry) in enumerate(balls):
        dx, dy = (xx - bx) / rx, (yy - by) / ry; q = dx * dx + dy * dy; inn = q < 1 + rough * ed
        # the ball above keeps the light off what lies just under its lower edge
        sh = np.zeros((h, w), bool)
        for g in range(1, gap + 1): sh |= np.roll(inn, (g, g // 2), (0, 1))
        light[(own >= 0) & sh & ~inn] -= .34
        nz = np.sqrt(np.clip(1 - q, 0, 1)); d = dx * L[0] + dy * L[1] + nz * L[2]; d2 = gx * L[0] + gy * L[1] + .35
        v = d * (1 - whole) + d2 * whole + grain * lf + bias; light = np.where(inn, v, light); own = np.where(inn, k, own)
    on = own >= 0; n = len(col) - first; cuts = np.linspace(-.06, 1.02, n)[:-1] if n > 1 else []
    st = first + sum((light > c).astype(int) for c in cuts); st = np.clip(st, first, len(col) - 1)
    # no lone pixels: one whose four neighbours all differ takes the commonest of them
    for y in range(1, h - 1):
        for x in range(1, w - 1):
            if on[y, x]:
                nb = [st[y - 1, x], st[y + 1, x], st[y, x - 1], st[y, x + 1]]
                if st[y, x] not in nb: st[y, x] = max(set(nb), key=nb.count)
    for y, x in zip(*np.nonzero(on)): p.px(x, y, col[st[y, x]], part)
    return own

def limb(p, x0, y0, x1, y1, w0, w1, bark, part=1, seed=0, lit=.0):
    """A branch or a trunk from one point to another, w0 wide at the start and w1 at the end."""
    n = int(max(abs(x1 - x0), abs(y1 - y0)) * 1.5) + 1; r = random.Random(seed); m = len(bark) - 1
    for i in range(n + 1):
        t = i / n; cx, cy = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t; w = w0 + (w1 - w0) * t; up = abs(y1 - y0) >= abs(x1 - x0)
        for k in range(int(round(w))):
            f = (k + .5) / max(1, w); s = m - 1 if f < .28 else m - 2 if f < .62 else 1
            if w < 3: s = m - 1 if k == 0 else 1
            s = max(1, min(m, s))
            if up: p.px(cx - w / 2 + k + .5, cy, bark[s], part)
            else: p.px(cx, cy - w / 2 + k + .5, bark[s], part)

def trunk(p, cx, foot, top, w, bark, seed, roots=3, lean=0, flare=1.0, knot=True, moss=None):
    r = random.Random(seed); H = foot - top; m = len(bark) - 1
    for y in range(top, foot + 1):
        t = (foot - y) / max(1, H); fl = flare * max(0, 1 - t * 4.2) ** 2 * 5; wl = w / 2 + fl + (.6 if t > .85 else 0); c = cx + lean * t + math.sin(t * 3 + seed) * .5
        x0, x1 = c - wl, c + wl
        for x in range(int(round(x0)), int(round(x1))):
            f = (x + .5 - x0) / max(1, x1 - x0); s = m - 1 if f < .30 else m - 2 if f < .66 else 1; s = max(1, s)
            # bark: broken upright lines
            g = (x * 7 + int((y + (x * 13) % 9) / 5) * 11 + seed) % 7
            if g == 0: s -= 1
            elif g == 3 and f < .5: s = min(m, s + 1)
            if t > .72: s -= 1                                              # under the crown
            p.px(x, y, bark[max(0 if g == 0 else 1, s)], 1)
    for i in range(roots):
        d = [-1, 1, -1, 1][i]; l = r.randrange(3, 6); x = cx + d * (w / 2 + 1); y = foot - (1 if i < 2 else 0)
        for k in range(l): p.px(x + d * k, y + (1 if k > l // 2 and i < 2 else 0), bark[2 if d < 0 else 1], 1); p.px(x + d * k, y - 1 if k < l // 2 else y, bark[m - 1 if d < 0 else 2], 1)
    if knot and w >= 6:
        ky = foot - int(H * r.uniform(.35, .55)); kx = cx + r.choice([-1, 1])
        for a, b, s in ((0, 0, 0), (1, 0, 0), (0, 1, 0), (1, 1, 1), (-1, 0, m - 1), (0, -1, m - 1), (1, -1, m - 2)): p.px(kx + a, ky + b, bark[max(0, s)], 1)
    if moss:
        for x in range(int(cx - w / 2 - 3), int(cx + w / 2)):
            for k in range(r.randrange(1, 5)):
                yy = foot - k
                if 0 <= x < p.w and p.a[yy, x, 3]: p.px(x, yy, moss[3 if k and x < cx else 2], 1)

def ball_ring(r, cx, cy, rx, ry, n, size, low=.55):
    """Clusters round and over an oval: the back ones first, then the sides, the front and the sunlit top."""
    o = [(cx, cy, rx * .82, ry * .82)]; a0 = r.uniform(0, 6.28)
    for i in range(n):
        a = a0 + 6.283 * i / n + r.uniform(-.18, .18); s = size * r.uniform(.85, 1.18); o.append((cx + math.cos(a) * (rx - s * .8), cy + math.sin(a) * (ry - s * .72), s, s * .84))
    o[1:] = sorted(o[1:], key=lambda b: b[1])
    for k in range(3): s = size * r.uniform(.8, 1.05); o.append((cx + (k - 1) * rx * .42 + r.uniform(-2, 2), cy + ry * r.uniform(.12, .3) * (1 if k != 1 else .4), s, s * .82))
    for k in range(2): s = size * r.uniform(.75, 1.); o.append((cx - rx * (.36 - .42 * k) + r.uniform(-1, 1), cy - ry * r.uniform(.3, .46), s, s * .8))
    return o

def sprinkle(p, part, n, seed, draw, lo=.0, hi=1.):
    r = random.Random(seed); at = [(x, y) for y, x in zip(*np.nonzero(p.z == part))]; got = []
    ys = [q[1] for q in at]; a, b = min(ys), max(ys)
    for _ in range(n * 30):
        if len(got) >= n: break
        x, y = r.choice(at)
        if not lo <= (y - a) / max(1, b - a) <= hi or any(abs(x - q) + abs(y - w) < 6 for q, w in got): continue
        got.append((x, y)); draw(p, x, y, r)

# ------------------------------------------------------------------ the kinds
def broad(seed, col, bark, w=60, h=80, shape=None, moss=None, extra=None, first=1, size=9., n=9, bias=0., tw=6):
    r = random.Random(seed); p = Pic(w, h); foot = h - 4; cx = w / 2 + r.uniform(-1, 1); rx, ry, cy = shape or (r.uniform(24, 27), r.uniform(20, 23), 26); top = int(cy + ry * .35); b = ramp(bark); c = ramp(col)
    lean = r.uniform(-2, 2); trunk(p, cx, foot, top, tw, b, seed, moss=ramp(moss) if moss else None, lean=lean)
    for d in (-1, 1): limb(p, cx + lean * .6 + d, foot - (foot - top) * .62, cx + d * rx * .5, cy + ry * .35, 3.2, 2, b, 1, seed)
    crown(p, ball_ring(r, cx + lean, cy, rx, ry, n, size), c, seed, first, bias=bias)
    if extra: extra(p, seed)
    p.outline({1: b[0], 2: c[0]}, {1: b[1], 2: c[min(first, 1)]}); return p

def tall_broad(seed, col, bark, **k): return broad(seed, col, bark, shape=(21, 26, 30), size=8.5, n=10, **k)
def wide_broad(seed, col, bark, **k): return broad(seed, col, bark, shape=(28, 18, 24), size=8.5, n=11, tw=7, **k)
def forked(seed, col, bark, w=60, h=80, moss=None, extra=None, first=1, bias=0.):
    """Two crowns on one split trunk."""
    r = random.Random(seed); p = Pic(w, h); foot = h - 4; b = ramp(bark); c = ramp(col); cx = w / 2; d = r.choice([-1, 1]); trunk(p, cx, foot, foot - 24, 7, b, seed, moss=ramp(moss) if moss else None)
    limb(p, cx - d, foot - 20, cx + d * 13, 34, 5, 3, b); limb(p, cx, foot - 20, cx - d * 10, 26, 5, 3, b)
    crown(p, ball_ring(r, cx + d * 12, 36, 16, 14, 7, 7.5), c, seed, first, bias=bias - .06); crown(p, ball_ring(r, cx - d * 6, 21, 21, 17, 8, 8), c, seed + 3, first, bias=bias)
    if extra: extra(p, seed)
    p.outline({1: b[0], 2: c[0]}, {1: b[1], 2: c[min(first, 1)]}); return p

def pine(seed, col='leaf_dark', bark='bark', w=46, h=82, tiers=5, snow=False, wide=19, bare=13, top=3):
    r = random.Random(seed); p = Pic(w, h); b = ramp(bark); c = ramp(col); foot = h - 4; cx = w / 2; trunk(p, cx, foot, foot - bare - 14, 5 if top < 20 else 3, b, seed, roots=2, knot=False); topy = top; low = foot - bare; f = leaf_field(w, h, seed, (2, 3)); sn = ramp('snow')
    # from the lowest skirt up: each is a ragged cone with boughs that dip at their tips
    for t in range(tiers):
        k = t / max(1, tiers - 1); by = low - (low - topy - 16) * k; ht = (24 - 6 * k) * (1 if top < 20 else .62); hw = wide * (1 - .70 * k) * r.uniform(.94, 1.06); off = r.uniform(-1, 1); tip = [r.uniform(0, 2.4) for _ in range(9)]
        for y in range(int(by - ht), int(by + 5)):
            u = (y - (by - ht)) / ht
            for x in range(w):
                dx = x + .5 - cx - off; e = dx / hw; bough = abs(e) ** 1.5 * 3.5; saw = tip[int((e + 1) * 4.4) % 9] + (2.4 if (x + seed) % 5 < 2 else .4)
                if abs(dx) > hw * max(0, u) ** .85 + .4 or y > by + bough * .8 + saw - 2 or u < 0: continue
                v = .52 - .62 * e - .30 * (u - .5) + .22 * f[y, x] - (.35 if y > by + bough * .8 + saw - 3 else 0)
                if t < tiers - 1: v -= .62 * max(0, 1 - u / .52)                  # in the shade of the tier above
                hem = by + bough * .8 + saw - 2 - y                               # how far above this tier's hem
                if 2 <= hem < 5 and e < .45: v += .24
                m = len(c) - 1; s = 1 + int(v > .12) + int(v > .40) + int(v > .68) + int(v > .95); s = min(m, s); col_ = c[s]
                if snow:
                    edge = (3 + 1.6 * f[y, x] < hem < 9.5 + 2.2 * f[y, x] - 2.5 * max(0, e)) and u > .2
                    if edge: col_ = sn[7 if v > .62 else 5 if v > .30 else 3]
                p.px(x, y, col_, 3 if snow and edge else 2)
    for y in range(topy - 1, topy + 5): p.px(cx, y, (sn[6] if snow else c[4]), 2)
    if snow:
        for x in range(int(cx - 9), int(cx + 10)):
            q = 1 - ((x - cx) / 10) ** 2
            for y in range(int(foot - 2 * q), foot + 2): p.px(x, y, sn[6 if x < cx else 4], 3)
    p.outline({1: b[0], 2: c[0], 3: sn[0]}, {1: b[1], 2: c[1], 3: sn[1]}); return p

def willow(seed, col='grass_swamp', bark='bark_dark', w=60, h=80):
    r = random.Random(seed); p = Pic(w, h); b = ramp(bark); c = ramp(col)[1:7]; foot = h - 4; cx = w / 2; lean = r.choice([-3, 3]); trunk(p, cx, foot, 30, 7, b, seed, roots=4, lean=lean, flare=1.4, moss=ramp('grass_swamp'))
    limb(p, cx + lean * .5, 48, cx - 15, 28, 4, 2, b); limb(p, cx + lean * .5, 46, cx + 15, 26, 4, 2, b); balls = ball_ring(r, cx, 21, 25, 15, 9, 8); f = leaf_field(w, h, seed + 9, (1, 4))
    def veil(x0, x1, front):
        x = x0
        while x < x1:
            l = r.randrange(20, 40) if front else r.randrange(26, 44); q = 1 - abs((x - cx) / 27) ** 3; y0 = 18 + 6 * (1 - q); l = int(l * (.6 + .4 * q)); sw = r.uniform(-.06, .06)
            for y in range(int(y0), min(foot - 6, int(y0 + l))):
                for k in range(3 if y < y0 + l - 5 else 2 if y < y0 + l - 2 else 1):
                    v = .55 - (x + k - cx) / 60 - (y - 24) / 90 + .2 * f[y, int(x + k) % w] - (.3 if k == 2 else 0) - (0 if front else .32); s = 1 + int(v > .22) + int(v > .42) + int(v > .64); p.px(x + k + sw * (y - y0), y, c[s], 2)
            x += r.choice([3, 3, 4]) if front else 3
    veil(5, 54, False); trunk(p, cx, foot, 40, 7, b, seed, roots=4, lean=lean, flare=1.4, moss=ramp('grass_swamp')); crown(p, balls, c, seed, 1)
    veil(4, 18, True); veil(cx + 9, 53, True)
    p.outline({1: b[0], 2: ramp('grass_swamp')[0]}, {1: b[1], 2: c[0]}); return p

def acacia(seed, col='grass_steppe', bark='bark', w=60, h=80, z=1.):
    r = random.Random(seed); p = Pic(w, h); b = ramp(bark); c = ramp(col)[0:7]; foot = h - 4; cx = w / 2
    if z < 1:      # a young one: one flat crown on a thin fork
        trunk(p, cx, foot, foot - 14, 3, b, seed, roots=2, knot=False, lean=r.choice([-2, 2])); [limb(p, cx, foot - 12, cx + a, foot - 24 * z / .62, 2.4, 1.6, b, 1, seed) for a in (-9, 0, 9)]
        x, y = cx + r.choice([-2, 2]), foot - 27 * z / .62; crown(p, [(x, y, 15, 5)] + [(x + (k - 2) * 7, y - (1.5 if k % 2 else 0), 6, 4.4) for k in range(5)], c, seed, 1, grain=.2, bias=-.02); p.outline({1: b[0], 2: c[0]}, {1: b[1], 2: c[1]}); return p
    trunk(p, cx, foot, 48, 5, b, seed, lean=r.choice([-3, 3])); d = r.choice([-1, 1])
    for tx, ty in ((-19, 27), (-7, 22), (8, 24), (20, 28)): limb(p, cx, 52, cx + tx, ty, 3.5, 2, b, 1, seed)
    decks = [(cx + d * 12, 30, 15, 6), (cx - d * 14, 25, 14, 6), (cx + d * 3, 17, 21, 8)]
    for i, (x, y, rx, ry) in enumerate(decks): crown(p, [(x, y, rx * .9, ry * .8)] + [(x + (k - 2) * rx * .42, y - (1.5 if k % 2 else 0), rx * .34, ry * .72) for k in range(5)], c, seed + i, 1, grain=.2, bias=-.02)
    p.outline({1: b[0], 2: c[0]}, {1: b[1], 2: c[1]}); return p

def palm(seed, w=60, h=78, z=1.):
    r = random.Random(seed); p = Pic(w, h); b = ramp('bark_pale'); c = ramp('leaf'); foot = h - 4; d = -1 if seed % 2 else 1; bend = r.uniform(4, 12) * d; cx = w / 2 - bend * .5; topy = r.randrange(22, 32) if z == 1 else foot - int(26 * z / .66)
    at = lambda t: (cx + bend * t ** 1.7, foot - (foot - topy) * t)
    for i in range(300):
        t = i / 299; x, y = at(t); wd = (5.5 - 2.3 * t + max(0, .12 - t) * 22) * (1 if z == 1 else .8)
        for k in range(int(round(wd))):
            f = (k + .5) / wd; ring = int(y) % 5 == 0; p.px(x - wd / 2 + k + .5, y, b[1 if ring else 4 if f < .3 else 3 if f < .62 else 2], 1)
    hx, hy = at(1.); fr = [(-1.0, .42, 25), (1.0, .42, 25), (-.95, -.05, 26), (.95, -.05, 26), (-.6, -.55, 21), (.6, -.55, 21), (0.12, -.85, 17), (-.55, .75, 17), (.55, .75, 17)]; r.shuffle(fr[4:7]); fr.sort(key=lambda q: q[1])
    for i, (ax, ay, l) in enumerate(fr):
        l *= r.uniform(.88, 1.05) * z; pts = []
        for k in range(int(l) + 1):
            t = k / l; pts.append((hx + ax * l * t, hy + ay * l * .55 * t + 13 * t * t))
        for k, (x, y) in enumerate(pts):
            t = k / len(pts); hang = int(7 * z * math.sin(math.pi * min(1, t * .9 + .12))) + 1
            for q in range(hang):
                s = 4 if ax < .2 else 3; s -= int(q > hang * .55) + int(k % 3 == 2); p.px(x - (ax > 0) * q * .3 + (ax < 0) * q * .3, y + q, c[max(1, s)], 2)
            p.px(x, y, c[5 if ax < .3 else 4], 2); 
            if t < .8 and k % 3: p.px(x, y - 1, c[4 if ax < .3 else 3], 2)
    n = ramp('bark')
    for a, q in ((-3, 2), (1, 3), (-1, 5)):
        for j in range(4):
            for i in range(4):
                if (i in (0, 3)) and (j in (0, 3)): continue
                p.px(hx + a + i, hy + q + j, n[4 if i < 2 and j < 2 else 2], 1)
    p.outline({1: b[0], 2: c[0]}, {1: b[1], 2: c[1]}); return p

def bare(seed, bark='bark_pale', w=48, h=64, ember=False, moss=None, rime=False, z=1.):
    r = random.Random(seed); p = Pic(w, h); b = ramp(bark); foot = h - 4; cx = w / 2; lean = r.uniform(-3, 3)
    def grow(x, y, ang, l, wd, dep):
        x1, y1 = x + math.cos(ang) * l, y + math.sin(ang) * l; x1 = min(w - 4, max(3, x1)); y1 = max(3, y1); limb(p, x, y, x1, y1, wd, max(1, wd * .62), b, 1, seed)
        if dep <= 0: return
        for s in ((-1, 1) if dep > 1 or r.random() < .8 else (r.choice([-1, 1]),)): grow(x1, y1, ang + s * r.uniform(.35, .75), l * r.uniform(.6, .8), max(1, wd * .62), dep - 1)
    trunk(p, cx, foot, foot - int(24 * z), 7 * (1 if z == 1 else .66), b, seed, roots=4, lean=lean, flare=1.3 * z, moss=ramp(moss) if moss else None); tx = cx + lean; ty = foot - int(23 * z)
    for a in (-2.35, -1.57 + r.uniform(-.2, .2), -.8): grow(tx, ty, a + r.uniform(-.15, .15), r.uniform(12, 15) * z, 4 if z == 1 else 3, 2 if z == 1 else 1)
    if z < 1: p.outline({1: b[0]}, {1: b[1]}); return p
    hx = cx + 1; ink = ramp('ink')
    for a in range(-2, 2):
        for q in range(-3, 3):
            if a * a * 1.8 + q * q < 8: p.px(hx + a, foot - 15 + q, ink[1], 1)
    p.px(hx - 3, foot - 15, b[-2], 1); p.px(hx - 3, foot - 16, b[-2], 1)
    if ember:
        fi = ramp('fire'); rr = random.Random(seed + 4)
        for _ in range(5):
            x, y = rr.randrange(int(cx - 4), int(cx + 4)), rr.randrange(foot - 26, foot - 1)
            for k in range(rr.randrange(3, 7)):
                if 0 <= y - k < h and 0 <= x < w and p.a[y - k, x, 3]: p.px(x, y - k, fi[3 if k % 3 == 1 else 2], 1)
                if rr.random() < .4: x += rr.choice([-1, 1])
    p.outline({1: b[0]}, {1: b[1]}); return p

def crystaltree(seed, w=48, h=64):
    r = random.Random(seed); p = Pic(w, h); b = ramp('slate'); foot = h - 4; cx = w / 2; trunk(p, cx, foot, 34, 6, b, seed, roots=4, flare=1.2)
    for tx, ty in ((-13, 28), (12, 26), (-3, 20)): limb(p, cx, 42, cx + tx, ty, 3.5, 2, b)
    cols = [ramp('crystal_blue'), ramp('crystal_violet'), ramp('crystal_pink')]; sh = []
    for hx, hy, n in ((-13, 27, 4), (12, 25, 4), (-1, 19, 6)):
        for i in range(n): a = -1.57 + (i - (n - 1) / 2) * (2.5 / n) + r.uniform(-.12, .12); sh.append((cx + hx, hy, a, r.uniform(9, 15) * (1 - .22 * abs(a + 1.57)), r.choice(cols)))
    sh.sort(key=lambda q: -abs(q[2] + 1.57))
    for x, y, a, l, c in sh:
        dx, dy = math.cos(a), math.sin(a); nx, ny = -dy, dx
        for i in range(int(l * 2)):
            t = i / (l * 2); wd = 2.6 * (min(1, t * 4 + .45) if t < .62 else (1 - t) / .38)
            for k in np.arange(-wd, wd + .01, .5): p.px(x + dx * l * t + nx * k, y + dy * l * t + ny * k, c[4 if k < -wd * .45 else 3 if k < 0 else 2 if k < wd * .6 else 1], 2)
        p.px(x + dx * l * .6 - 1, y + dy * l * .6, (255, 255, 255) if False else c[4], 2)
    p.outline({1: b[0], 2: ramp('crystal_violet')[0]}, {1: b[1], 2: ramp('crystal_blue')[0]}); return p

def shroomtree(seed, cap='crystal_violet', w=48, h=64):
    r = random.Random(seed); p = Pic(w, h); s = ramp('cloth_white'); c = ramp(cap); g = ramp('moss_fungal'); foot = h - 4; cx = w / 2; lean = r.uniform(-3, 3)
    def one(x, foot_, hgt, wd, rx, ry, ln):
        for i in range(hgt * 3):
            t = i / (hgt * 3); y = foot_ - hgt * t; ww = wd * (1 + .7 * max(0, 1 - t * 3.2) ** 2 - .12 * t)
            for k in range(int(round(ww))):
                f = (k + .5) / ww; st = 3 if f < .32 else 2 if f < .66 else 1
                if t > .78: st -= 1
                p.px(x + ln * t * t - ww / 2 + k + .5, y, s[max(0, st)], 1)
        hx, hy = x + ln, foot_ - hgt
        for y in range(int(hy - ry), int(hy + 5)):
            for q in range(int(hx - rx), int(hx + rx + 1)):
                e = (q + .5 - hx) / rx; u = (y + .5 - hy) / ry
                if y <= hy and e * e + u * u < 1:
                    v = -.55 * e - .72 * u; st = 1 + int(v > .02) + int(v > .34) + int(v > .72); st -= int(u > -.13); p.px(q, y, c[max(0, min(4, st))], 2)
                elif y > hy and e * e + (u * 3.2) ** 2 < 1: p.px(q, y, s[0 if (q + seed) % 3 == 0 else 1 if e > 0 or u > .12 else 2], 3)
        for _ in range(max(3, int(rx / 3))):
            a, u = r.uniform(-.72, .6), r.uniform(-.82, -.25)
            if a * a + u * u < .74:
                for i, j in ((0, 0), (1, 0), (0, 1), (1, 1), (2, 0), (2, 1))[: r.choice([4, 6])]: p.px(hx + a * rx + i, hy + u * ry + j, s[4 if j == 0 else 3], 2)
    d = r.choice([-1, 1])
    one(cx - d * 14, foot + 1, r.randrange(13, 18), 4, 8, 6, 0); one(cx + d * 2, foot, r.randrange(31, 36), 8, 20, 15, lean * .5); one(cx + d * 16, foot + 1, r.randrange(8, 12), 3, 5.5, 4.5, 0)
    p.outline({1: g[0], 2: c[0], 3: s[0]}, {1: g[2], 2: c[0], 3: s[0]}); return p

def petals(p, seed):
    pk = ramp('petal_white'); sprinkle(p, 2, 9, seed, lambda q, x, y, r: (q.px(x, y, pk[3], 2), q.px(x + 1, y, pk[2], 2)))
def apples(p, seed):
    c = ramp('petal_red')
    def one(q, x, y, r):
        for a, b, s in ((0, 0, 3), (1, 0, 2), (0, 1, 2), (1, 1, 1), (2, 1, 1), (1, 2, 1)): q.px(x + a, y + b, c[s], 2)
    sprinkle(p, 2, 6, seed, one, .3, .9)
A, M, G = 'leaf_autumn', 'leaf_red', 'leaf_gold'
KINDS = {
    'tree_oak0': [lambda: broad(1, 'leaf', 'bark'), lambda: tall_broad(2, 'leaf', 'bark'), lambda: forked(3, 'leaf', 'bark'), lambda: wide_broad(4, 'leaf', 'bark')],
    'tree_oak1': [lambda: broad(15, 'leaf', 'bark'), lambda: wide_broad(16, 'leaf', 'bark'), lambda: tall_broad(17, 'leaf', 'bark')],
    'tree_darkoak0': [lambda: broad(21, 'leaf_dark', 'bark_dark', moss='grass_forest'), lambda: forked(22, 'leaf_dark', 'bark_dark', moss='grass_forest'), lambda: tall_broad(23, 'leaf_dark', 'bark_dark', moss='grass_forest'), lambda: wide_broad(24, 'leaf_dark', 'bark_dark')],
    'tree_darkoak1': [lambda: wide_broad(31, 'leaf_dark', 'bark_dark', moss='grass_forest'), lambda: broad(32, 'leaf_dark', 'bark_dark'), lambda: tall_broad(33, 'leaf_dark', 'bark_dark')],
    'tree_autumn0': [lambda: broad(41, A, 'bark'), lambda: tall_broad(42, A, 'bark'), lambda: wide_broad(43, A, 'bark')],
    'tree_maple0': [lambda: broad(51, M, 'bark'), lambda: forked(52, M, 'bark'), lambda: tall_broad(53, M, 'bark')],
    'tree_maple1': [lambda: wide_broad(61, A, 'bark'), lambda: broad(62, M, 'bark'), lambda: forked(63, A, 'bark')],
    'tree_gold0': [lambda: tall_broad(71, G, 'bark_pale'), lambda: broad(72, G, 'bark_pale'), lambda: forked(73, G, 'bark_pale')],
    'tree_blossom0': [lambda: broad(81, 'leaf_blossom', 'bark_dark', extra=petals), lambda: wide_broad(82, 'leaf_blossom', 'bark_dark', extra=petals), lambda: forked(83, 'leaf_blossom', 'bark_dark', extra=petals)],
    'tree_pine0': [lambda: pine(1), lambda: pine(2, tiers=6, wide=17, bare=10), lambda: pine(3, tiers=4, wide=20, bare=16)], 'tree_pine1': [lambda: pine(4, wide=17, bare=16), lambda: pine(5, tiers=6, wide=19, bare=8), lambda: pine(6, wide=18)],
    'tree_snowpine0': [lambda: pine(11, snow=True), lambda: pine(12, snow=True, tiers=6, wide=17, bare=10), lambda: pine(13, snow=True, tiers=4, wide=20)], 'tree_snowpine1': [lambda: pine(14, snow=True, wide=17, bare=15), lambda: pine(15, snow=True, tiers=6), lambda: pine(16, snow=True, wide=19, bare=9)],
    'tree_willow0': [lambda: willow(1), lambda: willow(2)], 'tree_willow1': [lambda: willow(3), lambda: willow(4)], 'tree_acacia0': [lambda: acacia(1), lambda: acacia(2), lambda: acacia(5)],
    'tree_palm0': [lambda: palm(1), lambda: palm(2)], 'tree_palm1': [lambda: palm(3), lambda: palm(6)], 'tree_dead0': [lambda: bare(1), lambda: bare(2), lambda: bare(3)], 'tree_charred0': [lambda: bare(4, 'coal', ember=True), lambda: bare(5, 'coal', ember=True), lambda: bare(6, 'coal', ember=True)],
    'tree_snag0': [lambda: bare(7, 'bark_dark', moss='grass_swamp'), lambda: bare(8, 'bark_dark', moss='grass_swamp')], 'tree_crystaltree0': [lambda: crystaltree(1), lambda: crystaltree(2), lambda: crystaltree(3)],
    'tree_shroomtree0': [lambda: shroomtree(1), lambda: shroomtree(2)], 'tree_shroomtree1': [lambda: shroomtree(3, 'crystal_blue'), lambda: shroomtree(4, 'crystal_pink')]}
# 1.17.0: the young and the half grown among them, in the same frame: a wood where every tree is as tall as the next looks planted.
def sapling(seed, col, bark, **k): return broad(seed, col, bark, shape=(14.5, 13, 50), size=6., n=7, tw=3.4, **k)
def half(seed, col, bark, **k): return broad(seed, col, bark, shape=(19.5, 17, 40), size=7.4, n=8, tw=4.6, **k)
for k_, c_, b_, kw in (('tree_oak0', 'leaf', 'bark', {}), ('tree_oak1', 'leaf', 'bark', {}), ('tree_darkoak0', 'leaf_dark', 'bark_dark', dict(moss='grass_forest')), ('tree_darkoak1', 'leaf_dark', 'bark_dark', {}), ('tree_autumn0', A, 'bark', {}), ('tree_maple0', M, 'bark', {}),
                       ('tree_maple1', M, 'bark', {}), ('tree_gold0', G, 'bark_pale', {}), ('tree_blossom0', 'leaf_blossom', 'bark_dark', dict(extra=petals))):
    s_ = sum(map(ord, k_)); KINDS[k_] += [lambda s=s_, c=c_, b=b_, kw=kw: sapling(s + 200, c, b, **kw), lambda s=s_, c=c_, b=b_, kw=kw: half(s + 201, c, b, **kw)]
for k_, sn_ in (('tree_pine0', False), ('tree_pine1', False), ('tree_snowpine0', True), ('tree_snowpine1', True)):
    s_ = sum(map(ord, k_)); KINDS[k_] += [lambda s=s_, sn=sn_: pine(s + 210, snow=sn, tiers=4, wide=11, bare=5, top=40), lambda s=s_, sn=sn_: pine(s + 211, snow=sn, tiers=5, wide=14.5, bare=8, top=24)]
KINDS['tree_acacia0'] += [lambda: acacia(8, z=.62)]; KINDS['tree_palm0'] += [lambda: palm(8, z=.66)]; KINDS['tree_palm1'] += [lambda: palm(9, z=.72)]
KINDS['tree_dead0'] += [lambda: bare(11, z=.62)]; KINDS['tree_charred0'] += [lambda: bare(12, 'coal', ember=True), lambda: bare(13, 'coal', ember=True)]; KINDS['tree_snag0'] += [lambda: bare(14, 'bark_dark', moss='grass_swamp', z=.62)]
def view(kinds, path, per=12, bg=(74, 120, 62)):
    pics = [(k, f()) for k, l in kinds.items() for f in l]; rows = (len(pics) + per - 1) // per; W = Image.new('RGB', (per * 62, rows * 84), bg)
    for i, (k, p) in enumerate(pics): im = Image.fromarray(p.a); W.paste(im, (i % per * 62 + (62 - p.w) // 2, i // per * 84 + 82 - p.h), im)
    W.resize((W.width * 2, W.height * 2), 0).save(path)
if __name__ == '__main__' and 'view' in sys.argv: view(KINDS, '/tmp/t171.png')
