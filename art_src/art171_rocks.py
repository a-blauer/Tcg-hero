# 1.7.0: rocks, bushes, grasses and what lies on the ground, painted again beside the trees (art171_trees.py), each with several looks.
#   python3 art171_rocks.py view        writes /tmp/r171.png
from art171_trees import *

def boulder(p, cx, foot, rw, rh, c, seed, part=1, cap=None, seams=True):
    """One stone: a rounded block cut into planes. The top catches the light, the left face half of it, the right face is in shade."""
    r = random.Random(seed); n = 9; prof = []
    for i in range(n):
        a = 6.283 * i / n + r.uniform(-.16, .16); q = r.uniform(.88, 1.06); y = math.sin(a); prof.append((cx + math.cos(a) * rw * q, foot - rh + y * rh * q if y < 0 else foot - rh + y * rh * .98))
    def inside(x, y):
        k = False
        for i in range(n):
            x1, y1 = prof[i]; x2, y2 = prof[(i + 1) % n]
            if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1: k = not k
        return k
    m = len(c) - 1; ridge = r.uniform(-.05, .25); slope = r.uniform(.12, .3); tl = r.uniform(-.38, -.2); f = leaf_field(p.w, p.h, seed + 5, (3, 2)); cr = [(r.uniform(-.7, .5), r.uniform(-.3, .3), r.uniform(.5, 1.1) * r.choice([-1, 1]), r.uniform(.4, .8)) for _ in range(2)]
    top_of = {}
    for y in range(p.h):
        for x in range(p.w):
            if not inside(x + .5, y + .5): continue
            u, v = (x + .5 - cx) / rw, (y + .5 - (foot - rh)) / rh; top_of.setdefault(x, y)
            edge_top = tl + slope * u + .10 * f[y, x]
            if v < edge_top: s = m if v < edge_top - .34 and u < .35 else m - 1
            elif u + .22 * v < ridge: s = m - 1 if v < edge_top + .16 else m - 2
            else: s = 1 if v > .1 else 2
            if abs(v - edge_top) < .09 and u < .5: s = m                      # a lit arris where top meets side
            if v > .72: s -= 1
            if f[y, x] > .82 and s > 1: s -= 1
            if seams:
                for a, b, sl, ln in cr:
                    if a < u < a + ln and abs((v - b) - sl * (u - a) * .6) < .055: s = max(0, s - 2)
            p.px(x, y, c[max(0, min(m, s))], part)
    if cap:
        k = ramp(cap[0]); hi = cap[1]
        for x, y in top_of.items():
            d = int(hi * (.55 + .45 * math.sin(x * .9 + seed) + .3 * f[y, x])) + 1; u = (x - cx) / rw
            if abs(u) > .84: d = min(d, 1)
            for j in range(-1, d): 
                s = cap[2] + (1 if j <= 0 and u < .4 else 0) - (1 if j >= d - 1 else 0) - (1 if u > .35 else 0); p.px(x, y + j, k[max(0, min(len(k) - 1, s))], 3)

def rock(seed, col, w=30, h=24, cap=None, bits=None):
    r = random.Random(seed); p = Pic(w, h); c = ramp(col); foot = h - 3; k = seed % 3
    if k == 0: boulder(p, w * .5, foot, w * .40, h * .40, c, seed, cap=cap); boulder(p, w * .82, foot + 1, 4.2, 3.2, c, seed + 3, seams=False)
    elif k == 1: boulder(p, w * .66, foot - 1, w * .25, h * .42, c, seed, cap=cap); boulder(p, w * .33, foot, w * .24, h * .28, c, seed + 1, cap=cap)
    else: boulder(p, w * .48, foot, w * .38, h * .34, c, seed, cap=cap); boulder(p, w * .16, foot + 1, 3.6, 2.8, c, seed + 7, seams=False)
    if bits: bits(p, seed)
    d = {1: c[0]}; l = {1: c[1]}
    if cap: q = ramp(cap[0]); d[3] = q[0]; l[3] = q[1]
    p.outline(d, l); return p
def glints(col):
    def f(p, seed):
        r = random.Random(seed + 40); c = ramp(col); at = [(x, y) for y, x in zip(*np.nonzero(p.z == 1)) if 4 < y < p.h - 6]
        for x, y in r.sample(at, min(5, len(at))):
            for a, b, s in ((0, 0, -1), (1, 0, -2), (0, 1, -2), (1, 1, 1)): p.px(x + a, y + b, c[s], 1)
    return f

def bush(seed, col, w=28, h=22, fruit=None, first=1, twig='bark', bias=-.02, frost=False):
    r = random.Random(seed); p = Pic(w, h); c = ramp(col); foot = h - 3; b = ramp(twig)
    for x in (w / 2 - 3, w / 2, w / 2 + 3): limb(p, x, foot, x + (x - w / 2), foot - 6, 1.6, 1, b)
    k = seed % 3; balls = [(w * .5, h * .52, w * .30, h * .32), (w * .26, h * .62, w * .19, h * .22), (w * .75, h * .60, w * .20, h * .24), (w * .42, h * .36, w * .20, h * .22), (w * .62, h * .38, w * .19, h * .21), (w * .5, h * .68, w * .22, h * .18)]
    if k == 1: balls = [(w * .40, h * .48, w * .28, h * .34), (w * .72, h * .60, w * .22, h * .24), (w * .24, h * .64, w * .17, h * .20), (w * .36, h * .32, w * .19, h * .20), (w * .52, h * .66, w * .22, h * .19)]
    if k == 2: balls = [(w * .60, h * .46, w * .27, h * .34), (w * .28, h * .60, w * .21, h * .24), (w * .80, h * .64, w * .15, h * .19), (w * .62, h * .31, w * .18, h * .19), (w * .48, h * .67, w * .23, h * .19)]
    crown(p, balls, c, seed, first, leaf=(2, 2), rough=.24, grain=.22, bias=bias)
    if frost:
        sn = ramp('snow')
        for x in range(w):
            ys = [y for y in range(h) if p.z[y, x] == 2]
            if ys:
                for j in range(1 + (x * 7 + seed) % 3): p.px(x, ys[0] + j, sn[6 if x < w * .55 else 4], 2)
    if fruit:
        f = ramp(fruit)
        def one(q, x, y, rr):
            for a, d, s in ((0, 0, 4), (1, 0, 3), (0, 1, 2), (1, 1, 1)): q.px(x + a, y + d, f[min(s, len(f) - 1)], 2)
        sprinkle(p, 2, 6, seed, one, .15, .85)
    p.outline({1: b[0], 2: c[0]}, {1: b[1], 2: c[1]}); return p

def blades(seed, col, w=16, h=14, n=9, tall=1., droop=.6, tip=None, thick=2, root=None):
    """A clump of grass: curved blades from one root, the ones behind darker."""
    r = random.Random(seed); p = Pic(w, h); c = ramp(col); foot = h - 2; m = len(c) - 1; bl = []
    for i in range(n): a = (i - (n - 1) / 2) / ((n - 1) / 2); bl.append((a + r.uniform(-.12, .12), r.uniform(.62, 1.) * (1 - .30 * abs(a)), i % 2))
    bl.sort(key=lambda q: -q[2])
    for a, l, back in bl:
        H = (h - 4) * l * tall; x0 = w / 2 + a * w * .20
        for k in range(int(H * 2) + 1):
            t = k / (H * 2 + .01); x = x0 + a * w * .27 * t + a * w * droop * .16 * t * t; y = foot - H * t + (abs(a) * droop * 3 * t * t); s = (1 if back else 2) + int(t > .3) + int(t > .62 and a < .45)
            for q in range(thick if t < .62 else 1): p.px(x + q, y, c[max(0, min(m, s - q))], 2)
        if tip:
            tc = ramp(tip); X, Y = x0 + a * w * .27 + a * w * droop * .16, foot - H + abs(a) * droop * 3
            for q in range(3): p.px(X, Y + q - 1, tc[-1 - q if q < len(tc) else 0], 2)
    p.outline({2: c[0]}, {2: c[0]}); return p

def fern(seed, col='leaf_dark', w=18, h=14):
    r = random.Random(seed); p = Pic(w, h); c = ramp(col); foot = h - 3; cx = w / 2
    for a, l in ((-1.0, 1.), (1.0, 1.), (-.62, .95), (.62, .95), (-.15, .9), (.25, .85)):
        for k in range(17):
            t = k / 16; x = cx + a * (w * .44) * t * l; y = foot - (h * .92) * l * (t - .62 * abs(a) * t * t) * (1.05 - .45 * abs(a)); s = 4 if a < .3 else 3
            p.px(x, y, c[min(len(c) - 1, s + int(t > .7))], 2)
            if k % 3 == 1 and t < .9: p.px(x, y + 1, c[s - 1], 2); p.px(x + (1 if a > 0 else -1) * .6, y - 1, c[s], 2)
    p.outline({2: c[0]}, {2: c[0]}); return p

def flowers(seed, pet, stem='leaf', w=14, h=14, n=4, glow=False):
    r = random.Random(seed); p = Pic(w, h); c = ramp(pet); g = ramp(stem); foot = h - 2; xs = [w * (.2 + .6 * i / (n - 1)) + r.uniform(-1, 1) for i in range(n)]; r.shuffle(xs)
    for i, x in enumerate(xs):
        H = r.randrange(5, h - 5); lean = r.uniform(-1.2, 1.2); y0 = foot - (i % 2)
        for k in range(H): p.px(x + lean * k / H, y0 - k, g[3 if k > 1 else 2], 2)
        p.px(x - 1, y0 - 1, g[4], 2); p.px(x + 1, y0 - 2, g[3], 2); X, Y = int(x + lean), int(y0 - H); m = len(c) - 1
        for a, b, s in ((0, -1, m), (-1, 0, m), (1, 0, m - 1), (0, 1, m - 2), (0, 0, None)): p.px(X + a, Y + b, ramp('petal_yellow')[3] if s is None and pet != 'petal_yellow' else c[1] if s is None else c[max(0, s)], 4)
    p.outline({2: g[0], 4: c[0]}, {2: g[0], 4: c[0]}); return p

def shrooms(seed, cap, w=16, h=14, spots_=True, n=3):
    r = random.Random(seed); p = Pic(w, h); c = ramp(cap); s = ramp('cloth_white'); foot = h - 2; spec = [(w * .40, 7, 4.6, 3.6), (w * .78, 4, 3., 2.5), (w * .14, 3, 2.3, 2.)][:n]
    for i, (x, H, rx, ry) in sorted(enumerate(spec), key=lambda q: q[1][1], reverse=False):
        H += r.choice([-1, 0]); y0 = foot - (0 if i else 1)
        for k in range(H):
            for q in range(2 if rx < 4 else 3): p.px(x - (1 if rx < 4 else 1.5) + q, y0 - k, s[3 if q == 0 else 2 if q == 1 else 1], 1)
        for y in range(h):
            for q in range(w):
                e, u = (q + .5 - x) / rx, (y + .5 - (y0 - H)) / ry
                if u <= .12 and e * e + u * u < 1: v = -.5 * e - .7 * u; p.px(q, y, c[min(len(c) - 1, 1 + int(v > .1) + int(v > .5))], 2)
        if spots_ and rx > 3: p.px(x - 2, y0 - H - 2, s[4], 2); p.px(x - 1, y0 - H - 2, s[4], 2); p.px(x + 1, y0 - H - 1, s[3], 2)
    p.outline({1: s[0], 2: c[0]}, {1: s[0], 2: c[0]}); return p

def stump(seed, w=16, h=14, bark='bark', moss=False):
    p = Pic(w, h); b = ramp(bark); g = ramp('wood_light'); foot = h - 3; cx = w / 2
    for y in range(5, foot + 1):
        wl = 5 + max(0, (y - foot + 3)) * .7
        for x in range(int(cx - wl), int(cx + wl)):
            f = (x + .5 - cx + wl) / (2 * wl); s = 4 if f < .25 else 3 if f < .6 else 2; s -= int((x * 5 + seed) % 4 == 0); p.px(x, y, b[max(1, s)], 1)
    for y in range(2, 9):
        for x in range(w):
            q = ((x + .5 - cx) / 5.2) ** 2 + ((y + .5 - 5.2) / 2.9) ** 2
            if q < 1: p.px(x, y, g[4 if q < .10 else 3 if q < .32 else 2 if q < .42 else 4 if q < .78 and x < cx + 1 else 3 if q < .8 else 1], 3)
    if moss:
        m = ramp('leaf_dark')
        for x in range(2, 9):
            for k in range(1 + (x * 3 + seed) % 3): p.px(x, foot - k, m[4 if k else 3], 1)
    p.outline({1: b[0], 3: g[0]}, {1: b[0], 3: g[0]}); return p

def crystal(seed, col, w, h, base='slate'):
    r = random.Random(seed); p = Pic(w, h); c = ramp(col); b = ramp(base); foot = h - 3; cx = w / 2; n = 5; m = len(c) - 1; sp = []
    for i in range(n): a = (i - 2) / 2; sp.append((cx + a * w * .26, foot - abs(a) * .5, a * .42 + r.uniform(-.08, .08), (h - 6) * (1 - .42 * abs(a)) * r.uniform(.8, 1.), max(1.6, w * .10 * (1.25 - .45 * abs(a)))))
    sp.sort(key=lambda q: -q[3]); sp = sp[:1] + sp[1:]
    for x, y, a, l, wd in sp:
        for i in range(int(l * 3)):
            t = i / (l * 3); ww = wd if t < .74 else wd * (1 - t) / .26
            for k in np.arange(-ww, ww + .01, .5):
                s = m if k < -ww * .5 else m - 1 if k < ww * .1 else m - 2 if k < ww * .65 else 1
                if t > .74 and k < 0: s = m
                p.px(x + math.sin(a) * l * t + k, y - math.cos(a) * l * t, c[max(0, s - (1 if t < .15 else 0))], 2)
    for x in range(int(cx - w * .34), int(cx + w * .34)):
        for j in range(1 + (x * 5 + seed) % 2): p.px(x, foot + 1 - j, b[3 if x < cx else 2], 1)
    p.outline({1: b[0], 2: c[0]}, {1: b[1], 2: c[0] if len(c) < 5 else c[1]}); return p
S = ('snow', 4, 6); MO = ('leaf', 5, 4)
ROCKS = {'rock_stone': [(1, 'stone', {}), (3, 'stone', {}), (5, 'stone', {}), (7, 'stone', {'cap': ('grass_meadow', 2, 5)})], 'rock_moss': [(12, 'stone', {'cap': MO}), (13, 'stone', {'cap': MO}), (14, 'stone', {'cap': MO}), (16, 'stone', {'cap': ('leaf_dark', 6, 4)})],
         'rock_sand': [(21, 'sandstone', {}), (22, 'sandstone', {}), (23, 'sandstone', {})], 'rock_snow': [(24, 'slate', {'cap': S}), (25, 'slate', {'cap': S}), (26, 'slate', {'cap': S})], 'rock_mud': [(31, 'stone_warm', {'cap': ('grass_swamp', 3, 5)}), (32, 'stone_warm', {}), (33, 'stone_warm', {'cap': ('grass_swamp', 4, 5)})],
         'rock_obsidian': [(41, 'obsidian', {'bits': glints('crystal_violet')}), (42, 'obsidian', {}), (43, 'obsidian', {'bits': glints('crystal_violet')})], 'rock_ash': [(44, 'basalt', {}), (45, 'basalt', {}), (46, 'basalt', {})], 'rock_glim': [(51, 'slate', {'bits': glints('crystal_blue')}), (52, 'slate', {'bits': glints('crystal_pink')}), (53, 'slate', {'bits': glints('crystal_blue')})],
         'rock_beach': [(54, 'stone_warm', {}), (55, 'stone', {'cap': ('leaf_teal', 2, 2)}), (56, 'stone_warm', {})], 'rock_red': [(61, 'clay', {}), (62, 'clay', {}), (63, 'clay', {})], 'rock_cave': [(64, 'slate', {}), (65, 'slate', {}), (66, 'slate', {})]}
LITTLE = {k: [(lambda a=a, c=c, o=o: rock(a, c, **o)) for a, c, o in v] for k, v in ROCKS.items()}
def reg(k, *f): LITTLE[k] = list(f)
for k, c, o in (('bush_green', 'leaf', {}), ('bush_berry', 'leaf', {'fruit': 'petal_red'}), ('bush_dark', 'leaf_dark', {}), ('bush_dry', 'grass_steppe', {}), ('bush_frost', 'leaf_teal', {'frost': True, 'fruit': 'petal_blue'}), ('bush_swamp', 'grass_swamp', {}), ('bush_sea', 'leaf_teal', {}), ('bush_ember', 'leaf_autumn', {})):
    reg(k, *[(lambda i=i, c=c, o=o: bush(i, c, **o)) for i in (1, 2, 3)])
for k, c, o in (('grass', 'leaf', {}), ('drygrass', 'grass_steppe', {'tip': 'wheat'}), ('seagrass', 'leaf_teal', {'n': 7, 'droop': 1.}), ('frostgrass', 'ice', {'n': 7}), ('grass_russet', 'leaf_autumn', {})):
    reg(k, *[(lambda i=i, c=c, o=o: blades(i, c, **o)) for i in (1, 2, 3)])
reg('fern', lambda: fern(1), lambda: fern(2, 'leaf')); reg('stump', lambda: stump(1), lambda: stump(2, moss=True), lambda: stump(3, bark='bark_dark', moss=True))
SIZES = None
if __name__ == '__main__' and 'view' in sys.argv:
    W = Image.new('RGB', (14 * 34, 6 * 28), (74, 120, 62)); i = 0
    for k, l in LITTLE.items():
        for f in l: p = f(); im = Image.fromarray(p.a); W.paste(im, (i % 14 * 34 + 2, i // 14 * 28 + 27 - p.h), im); i += 1
    j = 0
    for f in (lambda: crystal(1, 'crystal_violet', 24, 30), lambda: crystal(2, 'crystal_blue', 24, 30), lambda: crystal(3, 'ice', 20, 28, 'snow'), lambda: shrooms(1, 'petal_red'), lambda: shrooms(2, 'magic_teal'), lambda: flowers(1, 'petal_red'), lambda: flowers(2, 'petal_blue'), lambda: flowers(3, 'petal_yellow')):
        p = f(); im = Image.fromarray(p.a); W.paste(im, (j * 34 + 2, 6 * 28 - p.h), im); j += 1
    print(i); W.resize((W.width * 4, W.height * 4), 0).save('/tmp/r171.png')
