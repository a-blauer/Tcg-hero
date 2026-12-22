# 1.7.0: the open ground, painted. Each natural ground was one flat colour; now it is turf, sand, clay, snow and packed earth with a grain of
# its own, kept quiet so that people and props still stand out on it. Everything lies on the master palette's ramps and the half steps
# between them (palette.json "<ramp>_h"), and every tile wraps on all four sides. Built floors, walls and water are not touched.
#   python3 art171_ground.py            paints assets/world/ground.png and data/palette.json
#   python3 art171_ground.py view       also writes /tmp/g171.png, each ground laid 3 by 2
import json, os, sys, random
import numpy as np
from PIL import Image
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); S = 512; K = S // 128      # a piece this wide never shows its repeat on a 640 by 360 screen
PJ = os.path.join(R, 'data/palette.json'); pal = json.load(open(PJ))
hexc = lambda h: tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))
GROUND = ["grass_meadow", "grass_forest", "dirt", "sand", "grass_autumn", "grass_swamp", "grass_steppe", "desert", "barrens", "snow", "ash", "mud", "soil", "moss_fungal", "ground_crystal"]
for k in GROUND:
    r = [hexc(c) for c in pal['ramps'][k]]
    pal['ramps'][k + '_h'] = ['#%02x%02x%02x' % tuple((a + b) // 2 for a, b in zip(r[i], r[i + 1])) for i in range(len(r) - 1)]

def full(k):
    a = [hexc(c) for c in pal['ramps'][k]]; h = [hexc(c) for c in pal['ramps'][k + '_h']]; o = []
    for i in range(len(a)): o += [a[i]] + ([h[i]] if i < len(h) else [])
    return np.array(o, np.uint8)

def noise(cells, seed, octaves=2, pers=.5, cy=None):
    """Smooth value noise that wraps, 0..1 with an even spread."""
    out = np.zeros((S, S)); amp = 1.; rng = np.random.RandomState(seed); cy = (cy or cells) * K; cells *= K
    for o in range(octaves):
        nx, ny = cells * 2 ** o, cy * 2 ** o; g = rng.rand(ny, nx)
        def ax(n):
            t = np.arange(S) * n / S; i = np.floor(t).astype(int); f = t - i; return i % n, (i + 1) % n, f * f * (3 - 2 * f)
        x0, x1, fx = ax(nx); y0, y1, fy = ax(ny); fy = fy[:, None]
        out += amp * ((g[np.ix_(y0, x0)] * (1 - fx) + g[np.ix_(y0, x1)] * fx) * (1 - fy) + (g[np.ix_(y1, x0)] * (1 - fx) + g[np.ix_(y1, x1)] * fx) * fy); amp *= pers
    return np.argsort(np.argsort(out.ravel())).reshape(S, S) / (S * S - 1.)

class Tile:
    def __init__(s, base): s.a = np.full((S, S), base, int)
    def put(s, x, y, v): s.a[int(y) % S, int(x) % S] = v
    def add(s, x, y, d): s.a[int(y) % S, int(x) % S] += d
    def get(s, x, y): return s.a[int(y) % S, int(x) % S]

def spots(n, gap, seed, where=None):
    """Up to n places at least gap apart (measured round the edges), where the mask allows it."""
    r = random.Random(seed); o = []; n *= K * K; grid = {}; c = S // max(1, S // gap); m = S // c
    for _ in range(n * 30):
        if len(o) >= n: break
        x, y = r.randrange(S), r.randrange(S)
        if where is not None and not where[y, x]: continue
        near = [q for j in range(-1, 2) for i in range(-1, 2) for q in grid.get(((x // c + i) % m, (y // c + j) % m), ())]
        if all(min(abs(x - a), S - abs(x - a)) ** 2 + (1.4 * min(abs(y - b), S - abs(y - b))) ** 2 >= gap * gap for a, b in near): o.append((x, y)); grid.setdefault(((x // c) % m, (y // c) % m), []).append((x, y))
    return sorted(o, key=lambda q: q[1])

def turf(t, seed, base, share=(.34, .3), cells=4, blade=4, step=1):
    """Mats of longer and shorter grass. The edge of each mat is a row of blade tips, so it reads as grass and not as a stain."""
    n = noise(cells, seed); r = random.Random(seed); edge = np.zeros(S, int); x = 0
    while x < S:
        w = r.choice([2, 2, 3]); h = r.randrange(blade + 1)
        for i in range(w): edge[(x + i) % S] = max(0, h - (1 if i == w - 1 else 0))
        x += w
    yy = np.arange(S)[:, None]; xx = np.arange(S)[None, :]
    # each band of rows has its own comb of tips
    lift = np.stack([np.roll(edge, int(k * 37)) for k in range(64)])[(yy // 8) % 64, xx]
    m = n[(yy + lift) % S, np.broadcast_to(xx, (S, S))]
    lo, hi = share
    t.a[m > 1 - hi] = base + step; t.a[m < lo] = base - step
    # a line of shade at the foot of the taller mats
    top = m > 1 - hi; foot = np.roll(top, 1, 0) & ~top; comb = (np.broadcast_to(xx, (S, S)) * 7 + yy * 3) % 5 < 3
    t.a[foot & comb] = base - step
    return m

def tuft(t, x, y, base, r, big=False, lit=2, dark=2):
    """A few blades from one root: dark at the root, lit at the tip, the left ones catching the sun."""
    bl = [(-2, 3, -1), (0, 5, 0), (2, 4, 1)] if not big else [(-4, 3, -1), (-2, 5, -1), (0, 7, 0), (2, 6, 0), (4, 4, 1)]
    if r.random() < .5: bl = [(-a, b, -c) for a, b, c in bl]
    for dx, h, lean in bl:
        h = max(2, h + r.choice([-1, 0, 0]))
        for i in range(h):
            xx = x + dx + (lean if i > h * .55 else 0); v = base - dark if i == 0 else (base + lit if i >= h - 2 and dx <= 1 else base + max(1, lit - 1) if i >= h - 2 else base - 1 if i == 1 else base)
            t.put(xx, y - i, v)
    for dx in range(-2 if not big else -4, 4 if not big else 6): 
        if t.get(x + dx, y + 1) >= base - 1: t.put(x + dx, y + 1, base - 1)

def nicks(t, n, seed, base, d, shape=((0, 0), (1, 0), (2, -1)), gap=9, where=None):
    r = random.Random(seed)
    for x, y in spots(n, gap, seed, where):
        f = r.choice([-1, 1])
        for a, b in shape: t.put(x + a * f, y + b, base + d)

def pebble(t, x, y, w, base, lit=3, dark=3):
    h = max(2, w * 2 // 3)
    for j in range(h):
        for i in range(w):
            if (i in (0, w - 1)) and (j in (0, h - 1)) and w > 2: continue
            t.put(x + i, y + j, base + (lit if j == 0 or (i == 0 and j < h - 1) else lit - 2 if j < h - 1 else 0))
    for i in range(1, w + 1): t.put(x + i, y + h, base - dark)

# ------------------------------------------------------------------ the grounds
def meadow():
    b = 8; t = Tile(b); m = turf(t, 11, b); r = random.Random(3)
    for x, y in spots(17, 17, 5, m > .55): tuft(t, x, y, b + 1, r, r.random() < .4)
    for x, y in spots(9, 20, 6, m < .5): tuft(t, x, y, b, r, False, 1, 1)
    nicks(t, 26, 8, b, 1, ((0, 0), (1, -1), (3, -1), (4, 0)), 12, (m > .36) & (m < .68)); return t
def forest():
    b = 8; t = Tile(b); m = turf(t, 21, b, (.4, .26)); r = random.Random(9)
    for x, y in spots(14, 17, 25, m > .6): tuft(t, x, y, b + 1, r, r.random() < .3, 2, 2)
    # needles and twigs lie on the short grass
    for x, y in spots(30, 11, 27, m < .55):
        f = r.choice([-1, 1]); l = r.choice([3, 4, 5])
        for i in range(l): t.put(x + i, y + f * (i // 2), b - 3)
        if l > 3: t.put(x + 1, y - f, b - 2)
    # cushions of moss
    for x, y in spots(8, 30, 29): moss(t, x, y, r.choice([4, 5, 6]), b, r)
    return t
def moss(t, x, y, w, b, r):
    for j in range(-w // 2, w // 2 + 1):
        for i in range(-w, w + 1):
            q = (i / w) ** 2 + (j / (w * .55)) ** 2
            if q < 1: t.put(x + i, y + j, b + 2 if q < .55 and j < 0 and i < w * .35 else b + 1 if j < w * .2 else b - 1)
    for k in range(w): t.put(x + r.randrange(-w + 2, w - 1), y + r.randrange(-w // 3, w // 3 + 1), b + 3 if k % 3 == 0 else b)
def autumn():
    b = 8; t = Tile(b); m = turf(t, 31, b, (.36, .3)); r = random.Random(4)
    for x, y in spots(12, 19, 35, m > .6): tuft(t, x, y, b + 1, r)
    leaf = (((0, 0, 2), (1, 0, 3), (2, 0, 2), (1, -1, 3), (1, 1, -2)), ((0, 0, 3), (1, 0, 2), (0, 1, -2), (1, 1, -1)), ((0, 1, -2), (1, 0, 3), (2, 0, 2), (2, 1, -1)))
    for x, y in spots(34, 10, 37, noise(3, 38) > .42):
        for a, c, d in r.choice(leaf): t.put(x + a, y + c, b + d)
    return t
def swamp():
    b = 8; t = Tile(b); n = noise(4, 41); m = turf(t, 42, b, (.3, .24))
    wet = n < .26; t.a[wet] = b - 2; t.a[wet & ~np.roll(wet, 1, 0)] = b - 3; t.a[wet & ~np.roll(wet, -1, 0)] = b - 1; r = random.Random(6)
    deep = n < .12; t.a[deep] = b - 3
    for x, y in spots(12, 9, 44, n < .15):
        for i in range(r.choice([3, 4, 5])): t.put(x + i, y, b)
    for x, y in spots(20, 14, 45, (n > .28) & (m > .4)): tuft(t, x, y, b, r, r.random() < .5)
    return t
def steppe():
    b = 8; t = Tile(b); n = noise(3, 51, 2, .5, 7); t.a[n > .7] = b + 1; t.a[n < .28] = b - 1; r = random.Random(7)
    # combed over by the wind: long low strokes, all one way
    for x, y in spots(60, 9, 53):
        l = r.randrange(5, 12); hi = r.random() < .55
        for i in range(l): t.put(x + i, y - (i * 3 // l) + (1 if i > l * .8 else 0), b + (2 if hi and i > l // 2 else 1 if hi else -1))
    for x, y in spots(12, 22, 57, n > .5):
        for k, h in enumerate((4, 6, 7, 6, 4)):
            for i in range(h): t.put(x + k * 2 - 4 + i * 2 // 3, y - i, b - 2 if i == 0 else b + 3 if i >= h - 2 else b + 1)
    return t
def fungal():
    b = 8; t = Tile(b); r = random.Random(8); n = noise(4, 61); t.a[n > .68] = b + 1; t.a[n < .3] = b - 1
    for x, y in spots(16, 22, 63): moss(t, x, y, r.choice([5, 6, 8]), b, r)
    for x, y in spots(34, 10, 64):
        w = r.choice([2, 3])
        for i in range(w): t.put(x + i, y, b + 3); t.put(x + i, y + 1, b - 2)
    return t
def ripples(b, seed, period, amp, dark=1, lit=1, gapn=.4):
    t = Tile(b); n = noise(3, seed); g = noise(4, seed + 1); k = S // period
    for y in range(S):
        for x in range(S):
            wave = (y + amp * np.sin(2 * np.pi * (x / S * 2 * K + n[y, x] * .8)) + 9 * n[y, x]) % period
            if g[y, x] < gapn: continue
            if wave < 1: t.a[y, x] = b + lit
            elif wave < 2 and g[y, x] > gapn + .12: t.a[y, x] = b - dark
    return t
def sand():
    b = 8; t = ripples(b, 71, 16, 4, 1, 1, .52); r = random.Random(2); n = noise(4, 73); t.a[(n > .74) & (t.a == b)] = b + 1
    for x, y in spots(16, 20, 75): pebble(t, x, y, r.choice([2, 2, 3]), b, 3, 2)
    return t
def desert():
    b = 8; t = ripples(b, 81, 16, 6, 1, 2, .36); n = noise(3, 83); t.a[(n < .3) & (t.a == b)] = b - 1; t.a[(n > .72) & (t.a == b)] = b + 1; return t
def crackle(cells, seed):
    """Plates: for every pixel, which plate it is on and how far it is from the crack."""
    r = random.Random(seed); pts = []; c = S / cells
    for j in range(cells):
        for i in range(cells): pts.append((i * c + r.uniform(.12, .88) * c, j * c + r.uniform(.12, .88) * c))
    yy, xx = np.mgrid[0:S, 0:S].astype(np.float32); warp = (5 * (noise(8, seed + 5) - .5)).astype(np.float32); d1 = np.full((S, S), 1e9, np.float32); d2 = d1.copy(); who = np.zeros((S, S), int)
    for k, (px_, py) in enumerate(pts):
        dx = np.abs(xx + warp - px_) % S; dy = np.abs(yy + warp[::-1] - py) % S; d = np.sqrt(np.minimum(dx, S - dx) ** 2 + (1.25 * np.minimum(dy, S - dy)) ** 2)
        new = d < d1; d2 = np.where(new, d1, np.minimum(d2, d)); who[new] = k; d1 = np.minimum(d1, d)
    return who, d2 - d1
def plates(b, seed, cells, gone=.4, lit=1, dark=3, vary=True):
    cells *= K; t = Tile(b); who, e = crackle(cells, seed); r = random.Random(seed); g = noise(4, seed + 2)
    if vary:
        lv = [r.choice([-1, 0, 0, 0, 1]) for _ in range(cells * cells)]; t.a += np.array(lv)[who]
    crack = (e < 1.5) & (g > gone); t.a[np.roll(crack, 1, 0) & ~crack] = b + lit + 1; t.a[crack] = b - dark; return t
def barrens():
    b = 8; t = plates(b, 91, 6, .4, 1, 3); r = random.Random(5)
    for x, y in spots(12, 24, 93): pebble(t, x, y, r.choice([2, 3, 4]), b, 3, 2)
    return t
def tundra():
    b = 12; t = Tile(b); n = noise(3, 101, 2, .4, 5); r = random.Random(1); t.a[n < .3] = b - 1; t.a[n > .66] = b + 1
    lip = (n > .66) & ~(np.roll(n, -1, 0) > .66); t.a[lip] = b - 2
    for x, y in spots(20, 14, 103): 
        for a, c in ((0, 0), (1, 0)): t.put(x + a, y + c, b + 2)
    for x, y in spots(12, 20, 105):
        l = r.randrange(5, 10)
        for i in range(l): t.put(x + i, y + (1 if 1 < i < l - 2 else 0), b - 2)
    return t
def volcanic():
    b = 6; t = plates(b, 111, 5, .3, 1, 3); r = random.Random(5)
    for x, y in spots(16, 20, 113): pebble(t, x, y, r.choice([2, 3, 3]), b, 3, 3)
    return t
def crystal():
    b = 6; t = plates(b, 121, 5, .45, 1, 2); r = random.Random(3)
    for x, y in spots(12, 24, 123):
        for i, w in enumerate((1, 2, 3, 2)):
            for k in range(w): t.put(x + k - w // 2, y + i, b + (4 if k == 0 else 2))
        for k in range(-1, 3): t.put(x + k, y + 4, b - 3)
    return t
def path():
    b = 8; t = Tile(b); n = noise(4, 131); r = random.Random(12); t.a[n > .7] = b + 1; t.a[n < .3] = b - 1
    for x, y in spots(30, 12, 133):                                        # scuffs
        l = r.randrange(3, 8)
        for i in range(l): t.put(x + i, y + (i // 4), b - 2 if i < l - 1 else b - 1)
    for x, y in spots(26, 14, 135): pebble(t, x, y, r.choice([2, 2, 3, 4]), b, 3, 3)
    nicks(t, 22, 137, b, 2, ((0, 0), (1, 0)), 12); return t
def soil():
    b = 6; t = Tile(b); n = noise(4, 141); r = random.Random(13); t.a[n > .7] = b + 1; t.a[n < .3] = b - 1
    for x, y in spots(44, 11, 143): pebble(t, x, y, r.choice([2, 3, 3]), b - 1, 2, 2)
    return t
ALL = {'meadow': (meadow, 'grass_meadow'), 'forest': (forest, 'grass_forest'), 'autumn': (autumn, 'grass_autumn'), 'swamp': (swamp, 'grass_swamp'), 'steppe': (steppe, 'grass_steppe'), 'fungal': (fungal, 'moss_fungal'),
       'sand': (sand, 'sand'), 'desert': (desert, 'desert'), 'barrens': (barrens, 'barrens'), 'tundra': (tundra, 'snow'), 'volcanic': (volcanic, 'ash'), 'crystal': (crystal, 'ground_crystal'), 'path': (path, 'dirt'), 'soil': (soil, 'soil')}

def main():
    view = []; W = Image.new('RGB', (S * 4, S * 4)); at = {}
    for i, (k, (f, ramp)) in enumerate(ALL.items()):
        c = full(ramp); q = Image.fromarray(c[np.clip(f().a, 0, len(c) - 1)], 'RGB'); W.paste(q, (i % 4 * S, i // 4 * S)); at[k] = [i % 4, i // 4]; view.append(q)
    W.save(os.path.join(R, 'assets/world/turf.png')); json.dump({"size": S, "at": at}, open(os.path.join(R, 'data/turf.json'), 'w')); json.dump(pal, open(PJ, 'w'), indent=1)
    if 'view' in sys.argv:
        V = Image.new('RGB', (4 * 480, 4 * 330))
        for i, q in enumerate(view): V.paste(q.crop((60, 60, 296, 221)).resize((472, 322), 0), (i % 4 * 480, i // 4 * 330))
        V.save('/tmp/g171.png')
main()
