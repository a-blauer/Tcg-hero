"""1.8.0: the walls underground. One strip a kind of rock, 128 wide and 40 tall: the lip along the top of the rock (rows 0-4), the face (5-35) and its
foot (36-39). The ground's RELIEF shader lays them on the front of the rock, so a wall stands two tiles high.
    python3 art180_walls.py            writes assets/world/wall_faces.png and data/wall_faces.json (which strip is whose)
"""
import json, math, random, os, sys
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
RAMPS = json.load(open(ROOT + '/data/palette.json'))['ramps']
W, H, LIP, FOOT = 128, 40, 5, 4

def ramp(n):
    out = []
    for c in RAMPS[n]:
        c = c if isinstance(c, str) else c[0]; c = c.lstrip('#'); out.append(tuple(int(c[i:i + 2], 16) for i in (0, 2, 4)))
    return out

class Face:
    def __init__(self, name, r, base):
        self.r = ramp(r); self.n = len(self.r); self.a = np.zeros((H, W, 3), np.uint8); self.s = np.full((H, W), base, int); self.over = {}; self.rng = random.Random(name); self.base = base
    def step(self, x, y, s):
        if 0 <= y < H: self.s[y, x % W] = s
    def px(self, x, y, c):
        if 0 <= y < H: self.over[(y, x % W)] = c
    def rect(self, x, y, w, h, c):
        for yy in range(y, y + h):
            for xx in range(x, x + w): self.px(xx, yy, c)
    def done(self, lip=None, hang=True):
        """The shading every face shares: lit under the lip, dark toward its foot; then the lip itself, a ledge catching the light with a ragged underside."""
        for y in range(LIP, H):
            t = (y - LIP) / float(H - LIP); d = 1 if t < .22 else (0 if t < .62 else (-1 if t < .88 else -2))
            self.s[y] = np.clip(self.s[y] + d, 0, self.n - 1)
        L = ramp(lip) if lip else self.r; m = len(L)
        for y in range(H):
            for x in range(W): self.a[y, x] = self.r[int(np.clip(self.s[y, x], 0, self.n - 1))]
        for (y, x), c in self.over.items():
            t = (y - LIP) / float(H - LIP); k = 1.0 if t < .62 else (.86 if t < .88 else .7); self.a[y, x] = [int(v * k) for v in c]
        drip = [0] * W; x = 0
        while x < W:
            w = self.rng.randrange(4, 11); d = self.rng.choice([0, 0, 1, 1, 2, 3 if hang else 1])
            for i in range(w): drip[(x + i) % W] = d
            x += w
        for x in range(W):
            hi = m - 1 if self.rng.random() < .8 else m - 2
            for y in range(LIP + drip[x]):
                s = hi if y == 0 else (m - 2 if y < 3 else m - 3)
                self.a[y, x] = L[max(0, s)]
            self.a[LIP + drip[x], x] = self.r[0]; self.a[LIP + drip[x] + 1, x] = [int(v * .8) for v in self.a[LIP + drip[x] + 1, x]]
        for x in range(W): self.a[H - 1, x] = self.r[0]
        return self.a

def cells(f, n, sx=1.0, sy=1.0, seed=0, gap=1.3, rows=None):
    """Stones packed together (a Voronoi of n points, wrapping round): each lit from the top left, dark in the joints."""
    r = random.Random(seed); pts = [(r.uniform(0, W), r.uniform(LIP - 4, H + 4), r.choice([-1, 0, 0, 0, 1])) for _ in range(n)]
    for _ in range(3):                                        # spread them out evenly
        acc = [[0, 0, 0] for _ in pts]
        for y in range(0, H, 2):
            for x in range(0, W, 2):
                b = min(range(len(pts)), key=lambda i: (((x - pts[i][0] + W / 2) % W - W / 2) * sx) ** 2 + ((y - pts[i][1]) * sy) ** 2)
                acc[b][0] += (x - pts[b][0] + W / 2) % W - W / 2; acc[b][1] += y - pts[b][1]; acc[b][2] += 1
        pts = [((p[0] + a[0] / max(1, a[2])) % W, p[1] + a[1] / max(1, a[2]), p[2]) for p, a in zip(pts, acc)]
    own = np.zeros((H, W), int); edge = np.zeros((H, W))
    for y in range(H):
        for x in range(W):
            d = sorted((math.hypot(((x - p[0] + W / 2) % W - W / 2) * sx, (y - p[1]) * sy), i) for i, p in enumerate(pts)); own[y, x] = d[0][1]; edge[y, x] = d[1][0] - d[0][0]
    for y in range(LIP, H):
        for x in range(W):
            i = own[y, x]
            if edge[y, x] < gap: f.step(x, y, 0 if edge[y, x] < gap * .6 else 1); continue
            up = own[max(0, y - 2), x] != i or own[y, (x - 2) % W] != i or edge[max(0, y - 1), x] < gap; dn = own[min(H - 1, y + 2), x] != i or edge[min(H - 1, y + 1), x] < gap
            f.step(x, y, f.base + pts[i][2] + (1 if up and not dn else (-1 if dn else 0)))
    return own

def courses(f, h=8, w=16, seed=0, jit=3):
    r = random.Random(seed); y = LIP
    row = 0
    while y < H:
        x = -(row % 2) * (w // 2); edges = []
        while x < W - (row % 2) * (w // 2): ww = w + r.randint(-jit, jit); edges.append((x, ww, r.choice([-1, 0, 0, 1]))); x += ww
        last = edges[-1]; edges[-1] = (last[0], W - (row % 2) * (w // 2) - last[0], last[2])
        for (x0, ww, t) in edges:
            for yy in range(h):
                for xx in range(ww):
                    s = f.base + t
                    if yy == h - 1 or xx == ww - 1: s = 0 if yy == h - 1 else 1
                    elif yy == 0 or xx == 0: s += 1
                    elif yy == h - 2: s -= 1
                    f.step(x0 + xx, y + yy, s)
        y += h; row += 1

def strata(f, seed, bands=6, amp=2.0, stones='stone_warm', nst=16):
    r = random.Random(seed); ph = [r.uniform(0, 6.28) for _ in range(4)]
    for y in range(LIP, H):
        for x in range(W):
            wob = amp * math.sin(x * math.tau / W * 2 + ph[0]) + amp * .6 * math.sin(x * math.tau / W * 5 + ph[1] + y * .1); v = (y + wob) / (H / float(bands)); k = v - math.floor(v)
            f.step(x, y, f.base + (1 if k < .18 else (-1 if k > .82 else 0)) - (int(v) % 2))
    st = ramp(stones)
    for _ in range(nst):
        x, y, w, h = r.randrange(W), r.randrange(LIP + 6, H - 6), r.choice([3, 4, 5, 6]), r.choice([2, 3, 4])
        for yy in range(h):
            for xx in range(w):
                if (yy in (0, h - 1)) and (xx in (0, w - 1)): continue
                f.px(x + xx, y + yy, st[len(st) - 2 if yy == 0 else (1 if yy == h - 1 else len(st) // 2)])

def roots(f, seed, n, r='bark', deep=(10, 26)):
    q = random.Random(seed); c = ramp(r)
    for _ in range(n):
        x = q.uniform(0, W); y = LIP + 1; ln = q.randrange(*deep); th = q.choice([1, 2, 2, 3])
        for i in range(ln):
            t = max(1, int(round(th * (1 - i / float(ln)) + .3)))
            for k in range(t): f.px(int(x) + k, int(y) + i, c[-2] if k == 0 else (c[1] if k == t - 1 and t > 1 else c[-3]))
            x += q.uniform(-.7, .7)

def posts(f, every=32, r='wood_dark', at=6, w=6, beam=True):
    c = ramp(r)
    for x in range(at, W, every):
        for yy in range(LIP, H):
            for k in range(w): f.px(x + k, yy, c[-1] if k == 0 else (c[0] if k == w - 1 else (c[-2] if k < w // 2 else c[-3])))
        f.px(x + 2, 14, c[0]); f.px(x + 3, 24, c[0])
    if beam:
        for x in range(W):
            for k in range(5): f.px(x, LIP + 1 + k, c[-1] if k == 0 else (c[0] if k == 4 else (c[-2] if k < 3 else c[-3])))

def make():
    out = {}
    f = Face('earth', 'dirt', 3); strata(f, 11, 5, 2.4); roots(f, 12, 9); out['wall_earth'] = f.done('dirt')
    f = Face('root', 'soil', 3); strata(f, 21, 5, 2.0, 'stone', 9); roots(f, 22, 22, 'bark', (14, 32)); 
    g = ramp('leaf_dark'); q = random.Random(23)
    for _ in range(26):
        x, y = q.randrange(W), q.randrange(LIP, 18)
        for k in range(q.randrange(3, 8)): f.px(x + (k % 2), y + k, g[-2 if k == 0 else 2])
    out['wall_root'] = f.done('grass_forest')
    f = Face('sand', 'sandstone', 3); courses(f, 8, 21, 31, 5); out['wall_sandstone'] = f.done('sandstone', hang=False)
    f = Face('ice', 'crystal_blue', 2); f.r = [ramp('slate')[1], ramp('ice')[0], ramp('ice')[1], ramp('ice')[2], ramp('ice')[3], ramp('ice')[4]]; f.n = 6; f.base = 2; cells(f, 26, 1.0, .5, 41, 1.0); q = random.Random(42)
    for _ in range(26):                                       # icicles from the lip
        x, ln = q.randrange(W), q.randrange(5, 17)
        for i in range(ln):
            ww = 2 if i < ln * .5 else 1
            for k in range(ww): f.px(x + k, LIP + 1 + i, f.r[5] if k == 0 else f.r[3])
    out['wall_ice'] = f.done('snow')
    f = Face('mud', 'mud', 3); strata(f, 51, 4, 3.0, 'stone', 8); g = ramp('grass_swamp'); q = random.Random(52)
    for _ in range(30):
        x, ln = q.randrange(W), q.randrange(3, 14)
        for i in range(ln): f.px(x, LIP + 1 + i, g[5 if i < 2 else (3 if i < ln - 2 else 4)])
    out['wall_mud'] = f.done('grass_swamp')
    f = Face('basalt', 'basalt', 2); q = random.Random(61); x = 0      # columns, each lit down its left side, broken off at different heights; fire in some of the joints
    while x < W:
        w = min(q.choice([7, 8, 9, 10]), W - x); top = q.randrange(0, 7); em = ramp('ember'); lava = q.random() < .3
        for i in range(w):
            for y in range(LIP, H):
                s = f.base + (1 if i in (1, 2) else 0) - (1 if i > w * .6 else 0)
                if i == w - 1: s = 0
                if (y + top) % 14 == 0: s = 0
                elif (y + top) % 14 == 1: s += 1
                f.step(x + i, y, s)
                if lava and i == w - 1 and y > 20 + top: f.px(x + i, y, em[-1] if (y * 7 + x) % 5 else em[1])
        x += w
    out['wall_basalt'] = f.done('stone', hang=False)
    f = Face('shard', 'ground_crystal', 2); cells(f, 24, 1.0, .8, 71, 1.2); q = random.Random(72)
    for _ in range(12):                                      # crystals growing out of it
        c = ramp(q.choice(['crystal_blue', 'crystal_violet', 'crystal_pink'])); x, y, ln = q.randrange(W), q.randrange(16, H - 5), q.randrange(5, 11); lean = q.choice([-1, 0, 1])
        for i in range(ln):
            for k in range(3 if i < ln * .7 else (2 if i < ln - 1 else 1)): f.px(x + k + lean * i // 3, y - i, c[-1] if k == 0 else (c[2] if k == 1 else c[1]))
    out['wall_shard'] = f.done('ground_crystal', hang=False)
    f = Face('grotto', 'slate', 3); strata(f, 81, 7, 1.6, 'stone', 6); q = random.Random(82); s = ramp('salt'); t = ramp('water_teal')
    for x in range(W):                                        # a tide line, barnacles and weed under it
        yy = 25 + int(1.6 * math.sin(x * math.tau / W * 3)); f.px(x, yy, s[2] if x % 7 else s[3])
        if x % 9 == 4:
            for i in range(q.randrange(3, 8)): f.px(x + i % 2, yy + 1 + i, t[3 if i % 2 else 4])
    for _ in range(22): x, y = q.randrange(W), q.randrange(27, H - 4); f.px(x, y, s[-1]); f.px(x + 1, y, s[2]); f.px(x, y + 1, s[1])
    out['wall_grotto'] = f.done('slate')
    f = Face('fungus', 'basalt', 2); cells(f, 20, .8, 1.0, 91, 1.2); q = random.Random(92); m = ramp('moss_fungal'); c = ramp('magic_teal'); v = ramp('petal_violet')
    for _ in range(40):
        x, ln = q.randrange(W), q.randrange(2, 12)
        for i in range(ln): f.px(x, LIP + 1 + i, m[6 if i < 2 else 4])
    for _ in range(15):                                       # shelf mushrooms, their undersides glowing
        x, y, w = q.randrange(W), q.randrange(14, H - 7), q.choice([6, 7, 9, 11]); k_ = c if q.random() < .65 else v
        for i in range(w):
            hh = 2 if 0 < i < w - 1 else 1
            for j in range(hh + 1): f.px(x + i, y - j, k_[3] if j == hh else k_[2])
            f.px(x + i, y + 1, k_[4] if 0 < i < w - 1 else k_[1]); 
            if i % 2 and 0 < i < w - 1: f.px(x + i, y + 2, k_[1])
    out['wall_fungus'] = f.done('moss_fungal')
    f = Face('bone', 'barrens', 2); strata(f, 101, 5, 1.6, 'salt', 0); bones(f, 102, 14); out['wall_bone'] = f.done('barrens')
    f = Face('ruin', 'stone', 3); courses(f, 8, 17, 111, 4); moss(f, 112, 14); out['ruin_wall'] = f.done('stone', hang=False)
    f = Face('cave', 'slate', 3); cells(f, 26, .9, 1.0, 121, 1.3); out['cave_wall'] = f.done('slate')
    # the two that somebody built
    f = Face('barrow', 'stone_warm', 3); courses(f, 6, 13, 131, 5); posts(f, 64, 'wood_dark', 4, 7); roots(f, 132, 5, 'bark', (8, 18)); niches(f, [44, 108], 'fire'); out['built_autumn'] = f.done('grass_autumn', hang=True)
    f = Face('ossuary', 'sandstone', 2); courses(f, 10, 24, 141, 2); skulls(f); pilasters(f); out['built_barrens'] = f.done('sandstone', hang=False)
    return out

def bones(f, seed, n):
    q = random.Random(seed); c = ramp('salt')
    for _ in range(n):
        x, y = q.randrange(W), q.randrange(12, H - 7)
        if q.random() < .3: skull(f, x, y, c); continue
        ln = q.randrange(7, 13)
        for i in range(ln): f.px(x + i, y, c[4 if 0 < i < ln - 1 else 3]); f.px(x + i, y + 1, c[2])
        for ex in (x, x + ln - 1): f.px(ex, y - 1, c[4]); f.px(ex, y + 2, c[1])
def skull(f, x, y, c):
    rows = [' 444 ', '44443', '40403', '43433', ' 232 ']
    for j, r in enumerate(rows):
        for i, ch in enumerate(r):
            if ch != ' ': f.px(x + i, y + j, c[int(ch)])
def skulls(f):
    c = ramp('salt'); k = ramp('soil')
    for x in range(W):
        for y in range(15, 28): f.px(x, y, k[1])
    for row, y in enumerate((16, 22)):
        for i in range(W // 6 + 1):
            if i * 6 + (row * 3) < W: skull(f, i * 6 + row * 3, y, c)
def pilasters(f):
    c = ramp('sandstone')
    for x in range(0, W, 32):
        for y in range(LIP, H):
            for i in range(9): f.px(x + i, y, c[5] if i == 0 else (c[0] if i == 8 else (c[4] if i < 3 else (c[3] if i < 6 else c[2]))))
        for i in range(-1, 10): f.px(x + i, 9, c[5]); f.px(x + i, 10, c[1]); f.px(x + i, H - 6, c[5]); f.px(x + i, H - 5, c[2])
def moss(f, seed, n):
    q = random.Random(seed); g = ramp('grass_forest')
    for _ in range(n):
        x, y, w = q.randrange(W), q.randrange(LIP + 1, H - 5), q.randrange(3, 9)
        for i in range(w):
            for j in range(q.randrange(1, 4)): f.px(x + i, y + j, g[5 if j == 0 else 3])
def niches(f, xs, glow):
    k = ramp('soil'); s = ramp('stone_warm'); g = ramp(glow)
    for x in xs:
        for y in range(15, 30):
            for i in range(12):
                if y < 18 and (i < 18 - y or i > 11 - (18 - y)): continue
                f.px(x + i, y, k[0] if i > 1 else k[1])
        for i in range(-1, 13): f.px(x + i, 30, s[5]); f.px(x + i, 31, s[2])
        for i in (4, 7):
            for y in (27, 28, 29): f.px(x + i, y, ramp('cloth_white')[3])
            f.px(x + i, 26, g[-1]); f.px(x + i, 25, g[-2])

if __name__ == '__main__':
    out = make(); names = sorted(out); im = np.zeros((H * len(names), W, 3), np.uint8)
    for i, n in enumerate(names): im[i * H:(i + 1) * H] = out[n]
    Image.fromarray(im).convert('RGBA').save(ROOT + '/assets/world/wall_faces.png'); json.dump({'h': H, 'order': names}, open(ROOT + '/data/wall_faces.json', 'w'))
    big = Image.new('RGB', (W * 3 * 2 + 12, (H * 3 + 10) * ((len(names) + 1) // 2)))
    for i, n in enumerate(names): big.paste(Image.fromarray(out[n]).resize((W * 3, H * 3), 0), ((i % 2) * (W * 3 + 12), (i // 2) * (H * 3 + 10)))
    big.save('/tmp/dg/faces.png'); print(names)
