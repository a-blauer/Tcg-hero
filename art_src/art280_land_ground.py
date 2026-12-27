"""1.18.0: the ground of Mirefen and Emberfall. Each was one color from shore to shore; now each is made of several kinds of ground that have a reason
to be where they are (art280_lands.py lays them): in the fen firm moss, bare peat under the trees, wet mud round the water and a track strewn with
rushes; in Emberfall cooled lava, a causeway of stone posts, the crust that is still hot near the fire, drifts of ash and a road of clinker.
All of it is painted like the open ground of the other zones (art171_ground.py): 512 px pieces that wrap, only palette colors, quiet enough to stand on.
    python3 art280_land_ground.py look [names]     draws them to /tmp/lands/turf.png
    python3 art280_land_ground.py                  puts them into ground.json, ground.png, turf.json and turf.png (again and again with the same result)
The names go into ground.json's order where they lie: what stands later lies over what stands before it."""
import json, math, os, random, sys
import numpy as np
from PIL import Image
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); S = 512
PAL = json.load(open(os.path.join(R, 'data/palette.json')))['ramps']
hexc = lambda h: tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))
def C(n, i): return hexc(PAL[n][i])


def noise(cells, seed, octaves=2, pers=.5, cy=None):
    """Smooth value noise that wraps, 0 to 1 with an even spread: cells across the whole piece."""
    out = np.zeros((S, S)); amp = 1.; rng = np.random.RandomState(seed); cy = cy or cells
    for o in range(octaves):
        nx, ny = cells * 2 ** o, cy * 2 ** o; g = rng.rand(ny, nx)
        def ax(n):
            t = np.arange(S) * n / S; i = np.floor(t).astype(int); f = t - i; return i % n, (i + 1) % n, f * f * (3 - 2 * f)
        x0, x1, fx = ax(nx); y0, y1, fy = ax(ny); fy = fy[:, None]
        out += amp * ((g[np.ix_(y0, x0)] * (1 - fx) + g[np.ix_(y0, x1)] * fx) * (1 - fy) + (g[np.ix_(y1, x0)] * (1 - fx) + g[np.ix_(y1, x1)] * fx) * fy); amp *= pers
    return np.argsort(np.argsort(out.ravel())).reshape(S, S) / (S * S - 1.)


class Tile:
    """A piece of ground. cols: the colors it is painted with; a: which of them each pixel is."""
    def __init__(s, cols, base): s.cols = [C(*c.split(':')[:1], int(c.split(':')[1])) for c in cols]; s.a = np.full((S, S), base, int); s.names = cols
    def i(s, c): return s.names.index(c)
    def put(s, x, y, v): s.a[int(y) % S, int(x) % S] = v
    def get(s, x, y): return s.a[int(y) % S, int(x) % S]
    def rgb(s): return np.array(s.cols, np.uint8)[np.clip(s.a, 0, len(s.cols) - 1)]


def spots(n, gap, seed, where=None, flat=1.4):
    """Up to n places at least gap apart, measured round the edges, where the mask allows it, from the top down."""
    r = random.Random(seed); o = []; grid = {}; c = S / max(1, S // gap); m = max(1, S // gap)
    for _ in range(n * 30):
        if len(o) >= n: break
        x, y = r.randrange(S), r.randrange(S)
        if where is not None and not where[y, x]: continue
        near = [q for j in range(-2, 3) for i in range(-1, 2) for q in grid.get((int(x / c + i) % m, int(y / c + j) % m), ())]
        if all(min(abs(x - a), S - abs(x - a)) ** 2 + (flat * min(abs(y - b), S - abs(y - b))) ** 2 >= gap * gap for a, b in near): o.append((x, y)); grid.setdefault((int(x / c) % m, int(y / c) % m), []).append((x, y))
    return sorted(o, key=lambda q: q[1])


def rag(n, amp, cx, cy, seed):
    """The same field with a torn edge: small clumps (cx by cy to the piece) push its contours in and out, so no patch of a tone ends in a clean curve."""
    return n + amp * (noise(cx, seed, 1, .5, cy) - .5)
YY, XX = np.mgrid[0:S, 0:S]


def box(x, y, rx, ry):
    """The pixels round a place, wrapped: their rows and columns, and how far each is from it."""
    ys = np.arange(int(y - ry - 1), int(y + ry + 2)); xs = np.arange(int(x - rx - 1), int(x + rx + 2)); return ys % S, xs % S, (ys + .5 - y)[:, None], (xs + .5 - x)[None, :]


def stroke(t, x, y, ang, l, v, bend=0., wide=1, under=None):
    """A thin line that bends: a rush, a twig, a root."""
    for k in range(int(l)):
        a = ang + bend * k / l; x += math.cos(a); y += math.sin(a) * .8
        for q in range(wide): t.put(x, y + q, v)
        if under is not None: t.put(x, y + wide, under)


def crackle(n, seed, warp=6, squash=1.25, jit=.38):
    """Plates: for every pixel which plate it is on, how far it is from the crack, and which way its plate's middle lies."""
    r = random.Random(seed); c = S / n; pts = [(i * c + (.5 + r.uniform(-jit, jit)) * c, j * c + (.5 + r.uniform(-jit, jit)) * c) for j in range(n) for i in range(n)]
    wx = warp * (noise(14, seed + 5) - .5) * 2; wy = warp * (noise(14, seed + 6) - .5) * 2; d1 = np.full((S, S), 1e9); d2 = d1.copy(); who = np.zeros((S, S), int); ox = np.zeros((S, S)); oy = np.zeros((S, S))
    for k, (px, py) in enumerate(pts):
        dx = (XX + wx - px + S / 2) % S - S / 2; dy = (YY + wy - py + S / 2) % S - S / 2; d = np.sqrt(dx ** 2 + (squash * dy) ** 2); new = d < d1
        d2 = np.where(new, d1, np.minimum(d2, d)); who[new] = k; ox = np.where(new, dx, ox); oy = np.where(new, dy, oy); d1 = np.minimum(d1, d)
    return who, d2 - d1, ox, oy


# ==================================================================== Mirefen
def fen_moss():
    """Firm ground: moss in deep soft mats that run together, short sedge where they part."""
    t = Tile(['grass_swamp:1', 'grass_swamp:2', 'grass_swamp:3', 'grass_swamp:4', 'grass_swamp:5', 'reed:1', 'reed:2', 'reed:3', 'mud:3', 'mud:2'], 3); G1, G2, G3, G4, G5, R1, R2, R3, M3, M2 = range(10); r = random.Random(5)
    n = rag(noise(5, 11), .20, 110, 150, 13); g = rag(noise(6, 12), .24, 100, 140, 14); t.a[n < .30] = G3; t.a[g > .56] = G5; t.a[g > .78] = R1; t.a[(g > .56) & (n < .30)] = G3; t.a[(n > .80) & (g < .5)] = G5
    foot = (t.a == R1) & (np.roll(t.a, -1, 0) == G4); t.a[np.roll(foot, 1, 0) & ((XX * 7 + YY * 3) % 5 < 3)] = G3                                            # the lower hem of each mat, in shade
    # the mats: cushions packed side by side, thick in some places and none in others
    where = rag(noise(5, 21), .10, 40, 60, 23) > .655
    for x, y in spots(980, 9, 22, where):
        rx = r.choice([4, 5, 5, 6, 7, 8, 10]); ry = rx * r.uniform(.46, .58); ys, xs, dy, dx = box(x, y, rx, ry + 2); q = (dx / rx) ** 2 + (dy / ry) ** 2 + .20 * np.sin(np.arctan2(dy, dx) * 5 + x); lit = -.62 * dx / rx - .78 * dy / ry; m = np.where(lit > .74, R2, np.where(lit > -.42, R1, G3))
        sub = t.a[np.ix_(ys, xs)]; sh = ((dx - 1) / rx) ** 2 + ((dy - 1.4) / ry) ** 2 < 1.02; sub = np.where(sh & (q >= 1), G3, sub); sub = np.where(q < 1, m, sub); t.a[np.ix_(ys, xs)] = sub
        if rx > 5:
            for _ in range(2): a, b = r.uniform(-.6, .4) * rx, r.uniform(-.6, .2) * ry; t.put(x + a, y + b, R2); t.put(x + a + 1, y + b, R2)
    # sedge: a few pale blades from one root
    for x, y in spots(150, 24, 31, ~where):
        for d, h in ((-2, 4), (0, 6), (2, 5), (3, 3)) if r.random() < .6 else ((-1, 3), (0, 4), (2, 3)):
            for k in range(h): t.put(x + d + (k > h * .6) * (1 if d > 0 else -1 if d < 0 else 0), y - k, G2 if k == 0 else R1 if k < h - 2 else R3 if d <= 0 else R2)
        for d in range(-2, 5): t.put(x + d, y + 1, G3)
    for x, y in spots(420, 12, 33, ~where): c = R1 if t.get(x, y) in (G3, G4) else G4; t.put(x, y, c); t.put(x + 1, y - 1, c); t.put(x + 3, y - 1, c); t.put(x + 4, y, c)      # and the short turf
    # a little bare ground shows through
    for x, y in spots(40, 40, 41, ~where):
        w = r.randrange(5, 12)
        for k in range(w): t.put(x + k, y, M3); t.put(x + k, y + 1, M2 if 0 < k < w - 1 else M3)
        for k in range(1, w - 1): t.put(x + k, y - 1, G2)
    return t


def fen_peat():
    """Bare dark peat under the trees: old leaves, twigs, a root now and then."""
    t = Tile(['soil:0', 'soil:1', 'bark_dark:1', 'soil:2', 'soil:3', 'bark_dark:2', 'mud:3', 'mud:4', 'rust:1', 'grass_swamp:3', 'reed:1', 'soil:4', 'mud:2'], 3); S0, S1, B1, S2, S3, B2, M3, M4, RU, G3, R1, S4, M2 = range(13); r = random.Random(8)
    n = rag(noise(6, 51), .26, 120, 170, 52); m = rag(noise(5, 58), .22, 110, 160, 60); t.a[n > .60] = S3; t.a[n < .30] = B1; t.a[m > .74] = M2; t.a[(m > .74) & (n > .60)] = M3
    for x, y in spots(24, 66, 53):                                       # roots that come up and go under again
        a = r.uniform(-.5, .5) + (math.pi if r.random() < .5 else 0); l = r.randrange(26, 60); bend = r.uniform(-1.3, 1.3); X, Y = x, y
        for k in range(l):
            q = a + bend * k / l; X += math.cos(q); Y += math.sin(q) * .75; w = 2 if 4 < k < l - 8 else 1
            for j in range(w): t.put(X, Y + j, B2 if j == 0 else B1)
            t.put(X, Y + w, S0)
            if k % 13 == 6: stroke(t, X, Y, q + r.choice([-.9, .9]), r.randrange(5, 10), B1, 0, 1, S0)
    leaf = (((0, 0), (1, 0), (2, 0), (1, 1)), ((0, 0), (1, 0), (0, 1), (1, 1)), ((0, 1), (1, 0), (1, 1), (2, 0)), ((0, 0), (1, 0), (1, 1), (2, 1)), ((1, 0), (0, 1), (1, 1), (2, 1), (1, 2)))
    for i, (x, y) in enumerate(spots(1500, 7, 55, rag(noise(7, 56), .15, 60, 80, 61) > .42)):      # the litter, thick in drifts
        c = [M3, S4, M4, S4, M3, S3, B2, M4][i * 7 % 8] if i % 13 else RU; at = r.choice(leaf)
        for a, b in at: t.put(x + a + 1, y + b + 1, S1)
        for j, (a, b) in enumerate(at): t.put(x + a, y + b, c)
    for x, y in spots(90, 26, 57): stroke(t, x, y, r.uniform(0, 6.3), r.randrange(5, 11), B2, r.uniform(-.4, .4), 1, S1)
    for x, y in spots(50, 34, 59):
        for k in range(r.randrange(6, 14)): a, b = r.gauss(0, 3.4), r.gauss(0, 1.6); t.put(x + a, y + b, R1 if b < 0 else G3); t.put(x + a + 1, y + b, G3)
    return t


def fen_mud():
    """Wet mud, violet gray and brown, darker and shining where it lies lowest. (1.18.1: its hollows were pools of pale blue, which looked like water you could not cross.)"""
    t = Tile(['ash:2', 'ash:3', 'mud:2', 'ash:4', 'mud:3', 'ash:5', 'mud:4', 'ash:6', 'slate:2', 'slate:3', 'slate:4', 'water_swamp:2', 'slate:5'], 3); A2, A3, M2, A4, M3, A5, M4, A6, L2, L3, L4, W2, L5 = range(13); r = random.Random(9)
    n = rag(noise(5, 61), .16, 40, 150, 68); br = rag(noise(4, 62), .20, 44, 160, 69); wet = rag(noise(9, 63, 2, .5, 15), .05, 40, 120, 70); t.a[n > .64] = A5; t.a[n < .28] = A3; b = br > .66; t.a[b] = np.where(n > .64, M4, np.where(n < .28, M2, M3))[b]
    # the wet hollows: a dark lip above, soaked mud in them, and the light lying on it in short flat strokes
    w = wet > .84; core = w & np.roll(w, 3, 0) & np.roll(w, -2, 0) & np.roll(w, 2, 1) & np.roll(w, -2, 1); t.a[w] = A3
    t.a[w & ~np.roll(w, 1, 0)] = A2; t.a[w & ~np.roll(w, -1, 0)] = A5; t.a[~w & np.roll(w, 1, 0)] = A5; t.a[~w & np.roll(w, 2, 0) & ~np.roll(w, 1, 0)] = A6
    for i, (x, y) in enumerate(spots(210, 7, 64, wet > .89)):
        for k in range(r.randrange(3, 10)): t.put(x + k, y, L4 if i % 5 == 0 else L3 if i % 2 else L2)
        if i % 3 == 1:
            for k in range(r.randrange(2, 5)): t.put(x + 2 + k, y + 2, L2)
    # ridges the water left
    for x, y in spots(460, 13, 65, wet < .80):
        l = r.randrange(5, 14); a = r.uniform(-.12, .12); on = t.get(x, y); li = {A4: A5, A5: A6, A3: A4, M3: M4, M4: A6, M2: M3}.get(int(on), A5); dk = {A4: A3, A5: A4, A3: A2, M3: M2, M4: M3, M2: A2}.get(int(on), A3)
        for k in range(l):
            h = 1 if l * .25 < k < l * .8 else 0; t.put(x + k, y + a * k - h, li); t.put(x + k, y + a * k + 1 - h, dk)
    for x, y in spots(22, 50, 66, wet < .7):                              # where a heron walked
        d = r.uniform(-.5, .5)
        for s in range(r.randrange(3, 6)):
            X, Y = x + s * 9 * math.cos(d), y + s * 9 * math.sin(d) + (s % 2) * 3
            for a, bb in ((0, 0), (1, 0), (2, 0), (1, -1), (2, -2), (1, 1), (2, 2)): t.put(X + a, Y + bb, A2)
    for x, y in spots(70, 24, 67, wet < .78): t.put(x, y, A2); t.put(x + 1, y, A2); t.put(x, y - 1, A6)                             # holes something breathes through
    return t


def fen_path():
    """The way through: trodden clay strewn with cut rushes so that carts do not sink."""
    t = Tile(['mud:3', 'mud:4', 'mud:5', 'mud:6', 'mud:7', 'straw:1', 'straw:2', 'wheat:2', 'bark_dark:2', 'bark_dark:3', 'stone_warm:3', 'mud:2'], 2); M3, M4, M5, M6, M7, S1, S2, W2, B2, B3, ST, M2 = range(12); r = random.Random(12)
    n = rag(noise(6, 71), .26, 90, 150, 77); t.a[n > .62] = M6; t.a[n < .32] = M4; t.a[n > .94] = M7
    for x, y in spots(110, 24, 72, n < .62):                               # hollows pressed by feet
        rx = r.uniform(3, 6); ys, xs, dy, dx = box(x, y, rx, rx * .55); q = (dx / rx) ** 2 + (dy / (rx * .5)) ** 2; sub = t.a[np.ix_(ys, xs)]; sub = np.where((q < 1) & (dy > -.5), M4, np.where(q < 1, M3, sub)); t.a[np.ix_(ys, xs)] = sub
    where = rag(noise(7, 73), .1, 40, 60, 78) > .34
    for i, (x, y) in enumerate(spots(760, 9, 74, where)):                 # the rushes, thrown down in handfuls that lie nearly one way
        a = math.sin(x * 2 * math.pi / S) * .5 + math.cos(y * 4 * math.pi / S) * .4 + r.uniform(-.5, .5); l = r.randrange(6, 15); c = [S1, M7, W2, M7, S1, S2][i % 6]; stroke(t, x, y, a, l, c, r.uniform(-.3, .3), 1, M4 if i % 3 else None)
    for x, y in spots(50, 44, 75):                                          # bits of a pole laid across, long since trodden in
        l = r.randrange(9, 17); a = r.uniform(-.25, .25)
        for k in range(l): t.put(x + k, y + a * k, B3); t.put(x + k, y + a * k + 1, B2); t.put(x + k, y + a * k + 2, M3)
    for x, y in spots(70, 32, 76): w = r.choice([2, 3]); [t.put(x + k, y, ST) for k in range(w)]; [t.put(x + k, y + 1, M4) for k in range(w)]
    return t


# ==================================================================== Emberfall
def basalt():
    """Lava long cold: broad plates, black and slate, wrinkled like cloth where it last moved. (1.20.0: quieter: larger plates, most cracks closed, one plate in six
    wrinkled where it was one in two, the wrinkles only in shade, and no more flecks: it fought with everything that stood on it.)"""
    t = Tile(['basalt:0', 'slate:0', 'basalt:1', 'basalt:2', 'slate:1', 'basalt:3', 'slate:2', 'basalt:4', 'coal:2'], 3); B0, L0, B1, B2, L1, B3, L2, B4, K2 = range(9); r = random.Random(15); who, e, ox, oy = crackle(7, 81, 10); k = who.max() + 1; cn = noise(3, 82)
    kind = [r.random() for _ in range(k)]; mid = {int(w): float(cn[who == w].mean()) for w in range(k)}; cool = np.array([mid[w] + r.uniform(-.10, .10) > .58 for w in range(k)])[who]; base = np.where(cool, L1, B2); lv = np.array([r.choice([0, 0, 0, 0, 0, 0, 1, -1]) for _ in range(k)])[who]
    U = np.where(cool, L2, B3); D = np.where(cool, L0, B1); wear = rag(noise(5, 88), .10, 60, 90, 89); t.a = np.where(lv == 1, U, np.where(lv == -1, D, base)); t.a = np.where((lv == 0) & (wear < .16), D, t.a); t.a = np.where((lv != 0) & (wear > .30) & (wear < .62), base, t.a)
    # wrinkles: bows that follow the way each plate flowed
    ang = np.array([r.uniform(0, 6.283) for _ in range(k)])[who]; rope = np.array([q < .17 for q in kind])[who]; u = ox * np.cos(ang) + oy * 1.3 * np.sin(ang); v = -ox * np.sin(ang) + oy * 1.3 * np.cos(ang); w = u + .012 * v * v * np.sign(np.sin(ang * 3)) + 3 * noise(20, 83)
    ring = np.mod(w, 9.0); fade = (np.abs(v) < 17 + 6 * noise(12, 84)) & (e > 9) & rope; t.a = np.where(fade & (ring < 1.3), D, t.a)
    gone = noise(5, 85); crack = (e < 1.5) & (gone > .50); deep = (e < 1.0) & (gone > .80); lip = np.roll(crack, 1, 0) & ~crack & (gone > .66); t.a[lip] = U[lip]; t.a[crack] = D[crack]; t.a[deep] = B0
    for x, y in spots(26, 60, 86, e > 6):                                   # gas holes
        for a, b in r.choice((((0, 0), (1, 0)), ((0, 0), (1, 0), (0, 1), (1, 1)), ((0, 0),))): t.put(x + a, y + b, B0)
        t.put(x, y + 2, B3)
    for x, y in spots(18, 70, 87):                                          # chips
        w_ = r.choice([2, 3, 4]); [t.put(x + a, y, B4 if a < w_ - 1 else B3) for a in range(w_)]; [t.put(x + a, y + 1, B1) for a in range(w_ + 1)]
    return t


def causeway():
    """The tops of stone posts packed side by side, six-sided, no two quite level."""
    t = Tile(['basalt:0', 'basalt:1', 'basalt:2', 'slate:1', 'basalt:3', 'slate:2', 'basalt:4', 'slate:3', 'slate:0'], 2); r = random.Random(17); cw, ch = 512 / 26, 512 / 34; pts = []; cn = noise(4, 92); big = noise(5, 91)
    for j in range(34):
        for i in range(26): x, y = (i + (j % 2) * .5) * cw + r.uniform(-1.6, 1.6), j * ch + r.uniform(-1.2, 1.2); pts.append((x, y, r.random() * .5 + big[int(y) % S, int(x) % S] * .62, cn[int(y) % S, int(x) % S] + r.uniform(-.15, .15) > .56))
    d1 = np.full((S, S), 1e9); d2 = d1.copy(); who = np.zeros((S, S), int); oy = np.zeros((S, S)); ox = oy.copy()
    for k, (px, py, _, _) in enumerate(pts):
        dx = (XX + .5 - px + S / 2) % S - S / 2; dy = (YY + .5 - py + S / 2) % S - S / 2; near = (np.abs(dx) < 30) & (np.abs(dy) < 28); d = np.where(near, np.sqrt(dx ** 2 + (1.12 * dy) ** 2), 1e8); new = d < d1; d2 = np.where(new, d1, np.minimum(d2, d)); who[new] = k; ox = np.where(new, dx, ox); oy = np.where(new, dy, oy); d1 = np.minimum(d1, d)
    e = d2 - d1; h = np.array([p[2] for p in pts])[who]; cool = np.array([p[3] for p in pts])[who]; st = np.where(h > .88, 6, np.where(h > .60, 4, np.where(h > .30, 2, 1))); swap = {6: 7, 4: 5, 2: 3, 1: 8}; t.a = st.copy()
    for a, b in swap.items(): t.a[(st == a) & cool] = b
    up = {1: 2, 2: 4, 4: 6, 6: 7, 8: 3, 3: 5, 5: 7, 7: 7}; lit = (e > 1.4) & (e < 3.4) & (oy < 0) & (ox < 3); a0 = t.a.copy()
    for a, b in up.items(): t.a[lit & (a0 == a)] = b
    dn = {1: 0, 2: 1, 4: 2, 6: 4, 8: 0, 3: 8, 5: 3, 7: 5}; dk = (e > 1.4) & (e < 2.8) & (oy > 1)
    for a, b in dn.items(): t.a[dk & (a0 == a)] = b
    t.a[e <= 1.4] = 0; return t


def crust():
    """The skin on what is still hot: black plates, and the fire showing between them (1.20.0: larger plates, and fire in four cracks of ten, not six)."""
    t = Tile(['coal:0', 'basalt:0', 'basalt:1', 'basalt:2', 'ember:0', 'ember:1', 'lava:2', 'lava:3', 'fire:3', 'fire:4', 'basalt:3', 'obsidian:2'], 2); K0, B0, B1, B2, E0, E1, V2, V3, F3, F4, B3, O2 = range(12); r = random.Random(19); who, e, ox, oy = crackle(10, 101, 8, 1.3, .42); k = who.max() + 1; lv = np.array([r.choice([-1, 0, 0, 0, 1]) for _ in range(k)])[who]; t.a = np.where(lv == 1, B2, np.where(lv == -1, B0, B1))
    heat = noise(4, 102); wide = .7 + 2.3 * np.clip((heat - .60) / .4, 0, 1); hot = heat > .58
    t.a[(e < wide + 3.6) & hot] = E0; t.a[(e < wide + 1.8) & hot] = E1; t.a[(e < wide + .5) & hot] = V2; t.a[(e < wide * .62) & hot] = V3; t.a[(e < wide * .34) & hot & (heat > .56)] = F3; t.a[(e < wide * .17) & hot & (heat > .78)] = F4; cold = (e < 1.4) & ~hot; t.a[cold] = B0
    lit = (e > wide + 3.6) & (e < wide + 5.4) & (oy < 0) & (ox < 4); t.a[lit & (lv >= 0)] = np.where(lv == 1, B3, B2)[lit & (lv >= 0)]
    for x, y in spots(34, 54, 103, e > 10):
        for a, b in ((0, 0), (1, 0), (2, 0)): t.put(x + a, y, O2)
        t.put(x + 1, y + 1, K0)
    return t


def ashfall():
    """Drifts of ash, pale and soft, combed by the wind, with cinders lying on them."""
    t = Tile(['ash:4', 'ash:5', 'ash:6', 'ash:7', 'stone:3', 'neutral:5', 'coal:2', 'coal:1', 'stone:2'], 2); A4, A5, A6, A7, S3, N5, K2, K1, S2 = range(9); r = random.Random(21); n0 = noise(4, 111, 2, .4, 6); n = rag(n0, .16, 24, 190, 116); t.a[n > .56] = A7; t.a[n < .26] = A5; t.a[n > .88] = S3
    lip = (n0 > .56) & ~(np.roll(n0, -1, 0) > .56); t.a[lip & (noise(20, 117) > .35)] = A5                              # each drift ends in a soft edge, its lee in shade
    wave = (YY + 5 * np.sin(2 * np.pi * (XX / S * 5 + noise(4, 112) * .9)) + 11 * noise(5, 113)) % 13; g = noise(7, 114); on = g > .52; a0 = t.a.copy(); up = {A5: A6, A6: A7, A7: S3, S3: N5, A4: A5}
    for a, b in up.items(): t.a[(wave < 1) & on & (a0 == a)] = b
    dn = {A5: A4, A6: A5, A7: A6, S3: A7}
    for a, b in dn.items(): t.a[(wave >= 1) & (wave < 2) & on & (g > .62) & (a0 == a)] = b
    for i, (x, y) in enumerate(spots(54, 34, 115, noise(6, 118) > .55)):
        w = r.choice([1, 2, 2, 3]); [t.put(x + q, y, K2 if q else A4) for q in range(w)]; [t.put(x + q, y + 1, K1) for q in range(w)]; [t.put(x + q + 1, y + 2, A5) for q in range(w)]
    return t


def cinder():
    """The road: clinker raked level, pale enough to follow at night."""
    t = Tile(['basalt:2', 'basalt:3', 'stone:1', 'stone:2', 'stone:3', 'ash:6', 'basalt:4', 'rust:0', 'stone:4', 'basalt:1', 'ash:5'], 6); B2, B3, S1, S2, S3, A6, B4, RU, S4, B1, A5 = range(11); r = random.Random(23); n = rag(noise(6, 121), .34, 130, 180, 125); t.a[n > .58] = A6; t.a[n < .30] = A5
    thick = rag(noise(7, 123), .12, 40, 60, 126)
    for i, (x, y) in enumerate(spots(820, 7, 122, thick > .64)):           # stones, thick at the sides of old ruts and thin where wheels went
        w = r.choice([1, 2, 2, 3, 3, 4, 5]); h = 1 if w <= 2 else 2 if w < 5 else 3; c = r.choice([S2, A6, S2, B4, S3, S2, S3, S1, S3, S2, S4]) if i % 23 else RU; d = {S4: S2, S3: S1, S2: S1, A6: A5, B4: B3, S1: B2, RU: B1}[c]
        for b in range(h):
            for a in range(w):
                if w > 2 and (a, b) in ((0, h - 1), (w - 1, 0)): continue
                t.put(x + a, y + b, d if (b == h - 1 and h > 1) or (a == w - 1 and w > 2) else c)
        for a in range(w): t.put(x + a + (1 if w > 2 else 0), y + h, B3)
    for x, y in spots(26, 60, 124, thick < .40):
        l = r.randrange(10, 26)
        for k in range(l): t.put(x + k, y + math.sin(k * .3) * .8, A5 if t.get(x + k, y) != A5 else B3)
    return t


def flags():
    """The old floor of dressed stone on the Cinder Tyrant's ground, cut from the same black rock as all the rest."""
    ti = np.array(Image.open(os.path.join(R, 'assets/world/turf.png')).convert('RGB')); at = json.load(open(os.path.join(R, 'data/turf.json')))['at']['ruin_floor']; a = ti[at[1] * S:at[1] * S + S, at[0] * S:at[0] * S + S].astype(int); l = a @ np.array([.299, .587, .114]); cols = ['basalt:0', 'basalt:1', 'basalt:2', 'basalt:3', 'ash:5', 'basalt:4', 'ash:6']
    t = Tile(cols, 0); lo, hi = np.percentile(l, 1), np.percentile(l, 99); t.a = np.clip(((l - lo) / (hi - lo) * (len(cols) - 1.4) + .4), 0, len(cols) - 1).astype(int); return t


# name: [painter, what it lies before in ground.json's order, its edge, the 2 px band outside its edge, the color it has on a map, the plain color of its tile in ground.png]
NEW = {
    'fen_mud': [fen_mud, 'steppe', 'ash:2', None, '5a5058'], 'fen_peat': [fen_peat, 'steppe', 'soil:0', None, '4a3426'], 'fen_moss': [fen_moss, 'steppe', 'grass_swamp:1', 'mud:1', '5f7a3a'],
    'basalt': [basalt, 'crystal', 'basalt:0', None, '4a4658'], 'causeway': [causeway, 'crystal', 'basalt:0', 'basalt:1', '5a5a6c'], 'crust': [crust, 'crystal', 'ember:0', 'basalt:0', '7a3a2c'], 'ashfall': [ashfall, 'crystal', 'ash:4', None, '8a838a'],
    'fen_path': [fen_path, 'lava', 'mud:1', None, '9a8c62'], 'cinder': [cinder, 'lava', 'basalt:1', None, '8c8e96'], 'black_flags': [flags, 'ruin_wall', 'basalt:0', None, '495162']}


def install():
    J = json.load(open(os.path.join(R, 'data/ground.json'))); G = Image.open(os.path.join(R, 'assets/world/ground.png')).convert('RGBA'); was = J['order']; pics = {n: G.crop((i * 128, 0, i * 128 + 128, 128)) for i, n in enumerate(was)}; order = [n for n in was if n not in NEW]; T = json.load(open(os.path.join(R, 'data/turf.json')))
    W0 = Image.open(os.path.join(R, 'assets/world/turf.png')).convert('RGB'); keep = {k: v for k, v in T['at'].items() if k not in NEW}; rows = max(v[1] for v in keep.values()) + 1; n = len(NEW); W = Image.new('RGB', (S * 4, S * (rows + (n + 3) // 4))); W.paste(W0.crop((0, 0, S * 4, S * rows)), (0, 0)); at = dict(keep)
    for i, (k, v) in enumerate(NEW.items()):
        im = Image.fromarray(v[0]().rgb(), 'RGB'); at[k] = [i % 4, rows + i // 4]; W.paste(im, (at[k][0] * S, at[k][1] * S)); order.insert(order.index(v[1]), k); J['rim'][k] = PAL[v[2].split(':')[0]][int(v[2].split(':')[1])]
        if v[3]: J['apron'][k] = PAL[v[3].split(':')[0]][int(v[3].split(':')[1])]
        else: J['apron'].pop(k, None)
        a = np.array(im.crop((0, 0, 128, 128))); c, m = np.unique(a.reshape(-1, 3), axis=0, return_counts=True); pics[k] = Image.new('RGBA', (128, 128), tuple(int(q) for q in c[m.argmax()]) + (255,))      # the plain color of it, for what does not know the painted ground
    J['order'] = order; O = Image.new('RGBA', (128 * len(order), 128))
    for i, k in enumerate(order): O.paste(pics[k], (i * 128, 0))
    O.save(os.path.join(R, 'assets/world/ground.png')); W.save(os.path.join(R, 'assets/world/turf.png')); json.dump(J, open(os.path.join(R, 'data/ground.json'), 'w')); json.dump({"size": S, "at": at}, open(os.path.join(R, 'data/turf.json'), 'w')); print(len(order), 'grounds', W.size, O.size); print('map colors, in order:', {k: v[4] for k, v in NEW.items()}); print(order)


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'look':
        ks = sys.argv[2:] or list(NEW); per = 2; W = Image.new('RGB', (per * 640, (len(ks) + per - 1) // per * 420))
        for i, k in enumerate(ks): im = Image.fromarray(NEW[k][0]().rgb(), 'RGB'); W.paste(im.crop((40, 40, 253, 180)).resize((639, 420), 0), (i % per * 640, i // per * 420))
        W.save('/tmp/lands/turf.png'); print(ks)
    else: install()
