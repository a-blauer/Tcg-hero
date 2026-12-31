"""The dig (the ground under the shop): what rock looks like from above and from the front, what lies in it, how it cracks, and the floors.
    python3 art500_dig.py          writes assets/dig/*.png
    python3 art500_dig.py look     the same, and a sheet to look at in /tmp/dg0/dig.png
tops.png, floors.png: one square of 256 a kind, side by side, each fitting its own edges. faces.png: 128 x 40 a kind, one under another, as wall_faces.png.
stuff.png: 16 x 16, four of each kind across. cracks.png: 16 x 16, three stages down, four of each across. The order of kinds is DigGen's.
"""
import json, math, os, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from art180_walls import Face, cells, strata, ramp, ROOT, RAMPS
OUT = ROOT + '/assets/dig/'; os.makedirs(OUT, exist_ok=True)
S = 256
def R(n): return np.array(ramp(n), float)
G = Image.open(ROOT + '/assets/world/ground.png').convert('RGB'); ORDER = json.load(open(ROOT + '/data/ground.json'))['order']
def old(n): k = ORDER.index(n); a = np.asarray(G.crop((k * 128, 0, k * 128 + 128, 128))).copy(); return np.tile(a, (2, 2, 1))

def noise(seed, cell, oct=1, s=S):
    """Smooth noise from 0 to 1 that fits its own edges."""
    out = np.zeros((s, s)); amp = 1.0; tot = 0.0; rs = np.random.RandomState(seed)
    for o in range(oct):
        n = max(1, s // max(1, cell >> o)); g = rs.rand(n, n); y, x = np.mgrid[0:s, 0:s] * (n / float(s)); x0 = np.floor(x).astype(int); y0 = np.floor(y).astype(int); fx = x - x0; fy = y - y0; fx = fx * fx * (3 - 2 * fx); fy = fy * fy * (3 - 2 * fy)
        a = g[y0 % n, x0 % n]; b = g[y0 % n, (x0 + 1) % n]; c = g[(y0 + 1) % n, x0 % n]; d = g[(y0 + 1) % n, (x0 + 1) % n]
        out += amp * ((a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy); tot += amp; amp *= .5
    return out / tot

def clods(seed, n, sx=1.0, sy=1.0, relax=2):
    """Lumps packed together, fitting their own edges: (whose pixel, how far it is from the joint, how far left and up in the lump: -1 to 1)."""
    rs = np.random.RandomState(seed); p = rs.rand(n, 2) * S; y, x = np.mgrid[0:S, 0:S]; own = None
    for k in range(relax + 1):
        best = np.full((S, S), 1e9); second = np.full((S, S), 1e9); own = np.zeros((S, S), int); dx0 = np.zeros((S, S)); dy0 = np.zeros((S, S))
        for i in range(n):
            dx = ((x - p[i, 0] + S / 2) % S - S / 2) * sx; dy = ((y - p[i, 1] + S / 2) % S - S / 2) * sy; d = np.hypot(dx, dy); near = d < best
            second = np.where(near, best, np.minimum(second, d)); own = np.where(near, i, own); dx0 = np.where(near, dx, dx0); dy0 = np.where(near, dy, dy0); best = np.where(near, d, best)
        if k < relax:
            for i in range(n):
                m = own == i
                if m.any(): p[i, 0] = (p[i, 0] + dx0[m].mean() / sx) % S; p[i, 1] = (p[i, 1] + dy0[m].mean() / sy) % S
    return own, second - best, dx0, dy0

def paint(steps, r): return r[np.clip(np.round(steps).astype(int), 0, len(r) - 1)]

def speck(a, seed, n, draw):
    rs = np.random.RandomState(seed)
    for k in range(n): draw(a, rs.randint(S), rs.randint(S), rs)
def put(a, x, y, c): a[y % S, x % S] = c

def pebble(rmp):
    r = R(rmp)
    def d(a, x, y, rs):
        w = rs.randint(2, 5); h = rs.randint(2, 4)
        for yy in range(h):
            for xx in range(w):
                if (xx in (0, w - 1)) and (yy in (0, h - 1)) and w > 2 and h > 2: continue
                put(a, x + xx, y + yy, r[4 if yy == 0 else (3 if yy < h - 1 else 1)])
        for xx in range(w): put(a, x + xx, y + h, a[(y + h) % S, (x + xx) % S] * .62)
    return d

# ------------------------------------------------------------------ rock from above
def top_soil():
    r = R('soil'); own, edge, dx, dy = clods(5, 330, 1.0, 1.15); tone = np.random.RandomState(8).choice([-.5, 0, 0, .45], 330)[own]; big = noise(3, 64, 2)
    s = 3.0 + tone + (big - .5) * 1.6; lit = (-dx - dy * 1.3); s += np.where((lit > 4.2) & (edge > 1.6), .9, 0) - np.where((lit < -5.0) & (edge > 1.6), .8, 0); s = np.where(edge < 1.5, 1.0 + (big > .55) * .5, s)
    a = paint(s, r); speck(a, 31, 46, pebble('stone_warm'))
    def hair(a, x, y, rs):
        c = R('bark_pale'); q = rs.rand() * 6.28
        for k in range(rs.randint(5, 13)): put(a, int(x), int(y), c[2] * .8); q += rs.uniform(-.5, .5); x += math.cos(q); y += math.sin(q)
    speck(a, 37, 26, hair); return a

def top_root():
    """Bark: long plates with dark seams between, bending round knots."""
    r = R('bark'); y, x = np.mgrid[0:S, 0:S]; w = noise(41, 64, 3); w2 = noise(43, 32, 2)
    u = (y * 1.0 + 26 * np.sin((x / S) * 2 * np.pi * 2 + w * 5) + w * 40) / S * 26; band = u - np.floor(u); s = 2.5 + (w2 - .5) * 2.0; s = np.where(band < .16, .6, np.where(band < .34, s + 1.1, s))
    cut = (np.floor(u) * 53 + 11) % 41; s = np.where((np.abs((x + cut * 7) % 47) < 1.5) & (band > .16), s - 1.2, s)
    a = paint(s, r)
    rs = np.random.RandomState(47)
    for k in range(9):
        cx, cy = rs.randint(S), rs.randint(S); q = np.hypot((x - cx + S / 2) % S - S / 2, ((y - cy + S / 2) % S - S / 2) * 1.5)
        for rad, st in ((7.5, 1), (6.2, 3.6), (4.4, 2.2), (3.0, 3.8), (1.6, .6)): a[q < rad] = r[int(round(st))]
    return a

def no_embers(a):
    a = a.astype(float); hot = (a[..., 0] > a[..., 2] + 40); b = R('basalt'); a[hot] = b[2]; return a

def top_bed():
    r = R('coal'); own, edge, dx, dy = clods(71, 92, 1.0, 1.05, 3); rs = np.random.RandomState(9); tone = rs.choice([0, 0, .6], 92)[own]; lit = (-dx - dy)
    s = 1.6 + tone + np.where(lit > 9, 1.1, 0) - np.where(lit < -9, .9, 0); s = np.where(edge < 2.6, 0, s); a = paint(s, r); a[..., 2] += 5; e2 = (edge > 2.6) & (edge < 4.0) & (lit > 3); a[e2] = R('basalt')[4] * .9; return a

def tops():
    return [np.zeros((S, S, 3)), top_soil(), old('cave_wall').astype(float), top_root(), no_embers(old('wall_basalt')), top_bed(), old('ruin_wall').astype(float) * .92]

# ------------------------------------------------------------------ rock from the front
def face_root():
    """Roots as thick as a leg, wound over one another, with dark earth behind them."""
    f = Face('root_front', 'bark', 1); rng = f.rng
    for k in range(26):
        x = rng.uniform(0, 128); y = rng.uniform(2, 42); q = rng.uniform(-.5, .5) + (0 if rng.random() < .72 else 1.2); w = rng.uniform(2.2, 5.2) * (.5 + k / 26.); n = rng.randrange(40, 90); t = rng.uniform(-.03, .03)
        for i in range(n):
            t += rng.uniform(-.02, .02); t = max(-.07, min(.07, t)); q += t; x += math.cos(q); y += math.sin(q); wide = w * (1 - .3 * i / n)
            for j in range(-int(wide) - 1, int(wide) + 2):
                e = j / max(.1, wide)
                if abs(e) > 1: continue
                st = 5 if e < -.62 else (4 if e < -.25 else (3 if e < .35 else (2 if e < .75 else 0)))
                if st in (3, 4) and (int(x) * 7 + j * 5) % 23 == 0: st -= 1
                f.step(int(x - math.sin(q) * j), int(y + math.cos(q) * j), st)
    return f.done('bark')

def faces():
    w = Image.open(ROOT + '/assets/world/wall_faces.png').convert('RGB'); row = json.load(open(ROOT + '/data/wall_faces.json'))['order']
    def strip(n): i = row.index(n); return np.asarray(w.crop((0, i * 40, 128, i * 40 + 40))).copy()
    b = Face('bedrock', 'coal', 2); cells(b, 13, .8, 1.0, 217, 1.8); bed = b.done('basalt', hang=False)
    return [np.zeros((40, 128, 3)), strip('wall_earth'), strip('cave_wall'), face_root(), no_embers(strip('wall_basalt')), bed, strip('ruin_wall')]

# ------------------------------------------------------------------ floors
def fl_earth():
    r = R('soil'); b = noise(101, 64, 3); f = noise(103, 16, 2); s = 3.55 + (b - .5) * 2.6 + (f > .66) * .5 - (f < .3) * .55; a = paint(s, r)
    speck(a, 105, 60, pebble('dirt')); speck(a, 107, 18, pebble('stone_warm'))
    def crumb(a, x, y, rs):
        put(a, x, y, r[2]); put(a, x + 1, y, r[2]); put(a, x, y - 1, r[5])
    speck(a, 109, 170, crumb); return a
def fl_stone():
    a = old('cave_floor').astype(float) * .86; return a
def fl_grass():
    r = R('grass_meadow'); b = noise(121, 64, 3); f = noise(123, 16, 2); s = 3.0 + (b - .5) * 3.0 + (f > .62) * .7; a = paint(s, r)
    def tuft(a, x, y, rs):
        for k in range(3): put(a, x + k * 2, y, r[2]); put(a, x + k * 2, y - 1, r[5]); put(a, x + k * 2 + (k - 1), y - 2, r[6])
    speck(a, 125, 230, tuft); return a
def fl_path():
    r = R('dirt'); b = noise(131, 64, 3); f = noise(133, 16, 2); s = 3.6 + (b - .5) * 2.0 + (f > .7) * .6 - (f < .26) * .6; a = paint(s, r); speck(a, 135, 40, pebble('stone_warm')); return a
def fl_slime():
    a = fl_earth() * .82; g = R('water_swamp'); t = R('magic_teal'); b = noise(141, 48, 3); m = b > .56; e = (b > .535) & ~m
    a[e] = a[e] * .5; hi = noise(143, 16, 2); a[m] = g[3]; a[m & (hi > .55)] = g[4]; a[m & (hi > .74)] = t[1] * .9
    up = m & ~np.roll(m, 1, 0); a[up] = t[2] * .95; dn = m & ~np.roll(m, -1, 0); a[dn] = g[1]; return a
def fl_brick():
    a = old('ruin_floor').astype(float); return a * np.array([.60, .66, .70])      # (the slime on it is the shader's: it never comes round the same)
def fl_bed():
    r = R('mud'); y, x = np.mgrid[0:S, 0:S]; f = noise(161, 16, 2); q = (y + (noise(163, 32, 2) - .5) * 4) % 8; s = np.where(q < 2, .5, np.where(q < 4, 3.0, np.where(q < 6, 2.3, 1.4))) + (f - .5) * 1.6; return paint(s, r)
def floors(): return [fl_earth(), fl_stone(), fl_grass(), fl_path(), fl_slime(), fl_brick(), old('planks').astype(float), old('workfloor').astype(float) * .93, fl_bed()]

# ------------------------------------------------------------------ what lies in the rock
# 1.29.0: set INTO the ground, not laid on it (the player: "the resources found while digging and mining seem to be floating"; they were whole nuggets with a dark line
# all round). What shows is the face of a lump that goes on under the earth: flat facets close together with dark joints, broken off at the edge by the earth lying over it. The earth's rim
# throws its shade onto the top and left of it, and the far rim catches a little light. Nothing has an outline.
class Cell:
    def __init__(s): s.a = np.zeros((16, 16, 4), np.uint8)
    def px(s, x, y, c, al=255):
        if 0 <= x < 16 and 0 <= y < 16: s.a[y, x] = [int(min(255, max(0, v))) for v in c[:3]] + [al]
def rim(c, M, dark=(16, 10, 10), lip=(255, 232, 196)):
    """The hole it lies in: shade on the ground above and to the left of it, a thread of light on the ground below and to the right."""
    f = lambda x, y: 0 <= x < 16 and 0 <= y < 16 and M[y, x]
    for y in range(16):
        for x in range(16):
            if M[y, x]: continue
            if f(x, y + 1) or f(x + 1, y): c.px(x, y, dark, 150)
            elif f(x + 1, y + 1): c.px(x, y, dark, 92)
            elif f(x, y - 1) or f(x - 1, y): c.px(x, y, lip, 38)
def sunk(seed, r, n=15, keep=6, sx=1.0, sy=1.0, bits=3, lift=0, glow=None, worn=.15):
    """A lump of something in the ground. n: how many facets the square falls into, keep: how many of them show; sx, sy: stretched one way; lift: how much lighter; glow: a color it throws on the earth round it."""
    rs = np.random.RandomState(seed); P = rs.rand(n, 2) * 18 - 1; y, x = np.mgrid[0:16, 0:16] + .5; D = np.hypot((x[None] - P[:, 0, None, None]) * sx, (y[None] - P[:, 1, None, None]) * sy); O = np.argsort(D, 0); own = O[0]; gap = np.take_along_axis(D, O[1:2], 0)[0] - np.take_along_axis(D, O[:1], 0)[0]
    far = np.hypot(P[:, 0] - 8 + rs.uniform(-1, 1), P[:, 1] - 8 + rs.uniform(-1, 1)) + rs.rand(n) * 2.4; kept = np.argsort(far)[:keep]; U = np.isin(own, kept)      # the lump: the facets nearest the middle
    E = U & ~(np.roll(U, 1, 0) & np.roll(U, -1, 0) & np.roll(U, 1, 1) & np.roll(U, -1, 1)); U &= ~(E & (rs.rand(16, 16) < worn))                             # its edge is ragged: crumbs of earth lie over it
    for k in range(bits):                                            # and a few small pieces by themselves
        q, w = rs.randint(1, 14), rs.randint(1, 14)
        if not U[max(0, w - 1):w + 3, max(0, q - 1):q + 3].any(): U[w, q] = U[w, q + 1] = True; own[w, q:q + 2] = kept[0]; gap[w, q:q + 2] = 2; U[w + 1, q + 1] = rs.rand() < .5; own[w + 1, q + 1] = kept[0]; gap[w + 1, q + 1] = 2
    c = Cell(); tone = {k: rs.choice([2, 2, 3]) for k in range(n)}; f = lambda X, Y: 0 <= X < 16 and 0 <= Y < 16 and U[Y, X]; same = lambda X, Y, k: 0 <= X < 16 and 0 <= Y < 16 and U[Y, X] and own[Y, X] == k
    if glow is not None:
        for Y in range(16):
            for X in range(16):
                near = min([math.hypot(X - u, Y - v) for v in range(16) for u in range(16) if U[v, u]] or [99])
                if 0 < near < 3.2: c.px(X, Y, glow, int(58 * (1 - near / 3.4)))
    rim(c, U)
    for Y in range(16):
        for X in range(16):
            if not U[Y, X]: continue
            k = own[Y, X]; t = tone[k] + lift
            if gap[Y, X] < .75 and (same(X, Y, k) and any(f(X + i, Y + j) and own[Y + j, X + i] != k for i, j in ((1, 0), (0, 1)))): t = 0      # the joint between two facets
            elif not f(X, Y - 1) or not f(X - 1, Y): t -= 1            # under the rim of the earth: in its shade
            elif not same(X, Y - 1, k) or not same(X - 1, Y, k): t += 1      # the lit edge of a facet
            c.px(X, Y, r[max(0, min(len(r) - 1, t))])
    return c.a
def card(v):
    """An old card, muddy, with one end out of the ground."""
    c = Cell(); a = [-.35, .28, -.1, .5][v]; cx, cy = [(8, 7), (8, 7), (7, 7), (8, 7)][v]; pp = R('ui_paper'); bk = R('cloth_red'); mud = R('soil'); M = np.zeros((16, 16), bool); col = {}; rs = np.random.RandomState(31 + v)
    for y in range(16):
        for x in range(16):
            dx, dy = x + .5 - cx, y + .5 - cy; u = dx * math.cos(a) + dy * math.sin(a); w = -dx * math.sin(a) + dy * math.cos(a)
            if abs(u) > 4.6 or abs(w) > 6.0 or w > 1.6 + 1.1 * math.sin(u * 1.5 + v) + rs.uniform(-.5, .5): continue      # (the rest of it is under the earth)
            e = min(4.6 - abs(u), 6.0 + w); q = pp[1] if e < 1.1 else (bk[1] if e < 2.0 else bk[2] * .85)
            if abs(u) + abs(w) * .8 < 1.9: q = R('gold')[3]
            if (x * 5 + y * 3 + v) % 11 == 0: q = q * .72
            M[y, x] = True; col[(x, y)] = q
    rim(c, M)
    for (x, y), q in col.items():
        low = not (y + 1 < 16 and M[y + 1, x]); c.px(x, y, q * (.78 if y == 0 or x == 0 or not M[y - 1, x] or not M[y, x - 1] else (.6 if low else 1.0)))
    for (x, y) in list(col):                                         # crumbs along the edge of the earth
        if y + 1 < 16 and not M[y + 1, x] and rs.rand() < .45: c.px(x, y, mud[3 if rs.rand() < .5 else 2])
    return c.a

def stuff():
    rows = []; pale = np.array([[70, 66, 92], [128, 124, 158], [182, 180, 210], [222, 222, 240], [255, 255, 255]], float); coal = R('coal'); ore = R('copper')
    rows.append([sunk(11 + v, coal, 14, 6, lift=0) for v in range(4)])
    rows.append([sunk(41 + v, ore, 14, 6, lift=0) for v in range(4)])
    for i, (rn, gl) in enumerate(((pale, (226, 224, 255)), (R('magic_green'), (120, 240, 140)), (R('magic_blue'), (110, 180, 255)))): rows.append([sunk(70 + 9 * i + v, rn, 20, 6 + (v % 2), sx=1.35, sy=.8, bits=2, lift=0, glow=gl, worn=.05) for v in range(4)])      # essence: long facets, and a little of its light on the earth
    rows.append([sunk(120 + v, R('magic_teal'), 11, 4, bits=2, lift=0) for v in range(4)])
    rows.append([card(v) for v in range(4)])
    row = []; rs = np.random.RandomState(77); g = R('gold')
    for v in range(4):                                               # gilt: thin bright flakes in the joints of the rock
        c = Cell()
        for k in range(6):
            x = rs.randint(2, 13); y = rs.randint(2, 13); n = rs.randint(2, 5)
            for i in range(n): c.px(x + i, y + i // 2 - 1, (16, 10, 10), 130); c.px(x + i, y + i // 2, g[5 if i == 0 else 4]); c.px(x + i, y + i // 2 + 1, g[1])
        row.append(c.a)
    rows.append(row); return rows

def cracks():
    rows = []; rs = np.random.RandomState(5)
    for st in range(3):
        row = []
        for v in range(4):
            a = np.zeros((16, 16, 4), np.uint8); r2 = np.random.RandomState(50 + v)
            for k in range(3 + st * 2):
                x = 8 + r2.uniform(-1.5, 1.5); y = 8 + r2.uniform(-1.5, 1.5); q = k * 6.28 / (3 + st * 2) + r2.uniform(-.4, .4)
                for i in range(3 + st * 2 + r2.randint(2)):
                    q += r2.uniform(-.6, .6); x += math.cos(q); y += math.sin(q); xi, yi = int(x), int(y)
                    if 0 <= xi < 16 and 0 <= yi < 16:
                        a[yi, xi] = (18, 10, 12, 235)
                        if yi + 1 < 16 and a[yi + 1, xi, 3] == 0: a[yi + 1, xi] = (255, 240, 214, 70)
            row.append(a)
        rows.append(row)
    return rows

def sheet(cells_, mode='RGB'):
    h = cells_[0].shape[0]; w = cells_[0].shape[1]; im = Image.new(mode, (w * len(cells_), h))
    for i, c in enumerate(cells_): im.paste(Image.fromarray(np.clip(c, 0, 255).astype(np.uint8), mode), (i * w, 0))
    return im
def grid(rows):
    im = Image.new('RGBA', (16 * len(rows[0]), 16 * len(rows)))
    for j, r in enumerate(rows):
        for i, c in enumerate(r): im.paste(Image.fromarray(c, 'RGBA'), (i * 16, j * 16))
    return im

if __name__ == '__main__':
    t = sheet(tops()); t.save(OUT + 'tops.png'); f = sheet(floors()); f.save(OUT + 'floors.png'); s = grid(stuff()); s.save(OUT + 'stuff.png'); c = grid(cracks()); c.save(OUT + 'cracks.png')
    fa = faces(); im = Image.new('RGB', (128, 40 * len(fa)))
    for i, a in enumerate(fa): im.paste(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGB'), (0, i * 40))
    im.save(OUT + 'faces.png')
    if 'look' in sys.argv:
        L = Image.new('RGB', (1540, 1240), (60, 46, 40)); L.paste(t.crop((256, 0, 256 * 7, 256)), (0, 0)); L.paste(f.crop((0, 0, 256 * 6, 256)), (0, 262)); L.paste(f.crop((256 * 6, 0, 256 * 9, 256)), (0, 524)); L.paste(im.resize((384, 840), Image.NEAREST).crop((0, 120, 384, 840)), (772, 524))
        q = s.resize((s.width * 5, s.height * 5), Image.NEAREST); L.paste(q, (1170, 524), q); q = c.resize((c.width * 5, c.height * 5), Image.NEAREST); L.paste(q, (4, 800), q); L.save('/tmp/dg0/dig.png')

# ------------------------------------------------------------------ the small pictures of things (assets/dig/items.png: 24 across each; 16 x 16 on top, 24 x 24 under it)
PICK = ['................', '....######......', '...#MMMMMM##....', '....##mmmmMM#...', '......###mmMM#..', '........#hdmM#..', '.......#hh#dmM#.', '......#hH#.#mM#.',
        '.....#hH#..#dmM#', '....#hH#....#mM#', '...#hH#.....#dm#', '..#hH#.......#d#', '.#hH#.........#.', '#hH#............', '#H#.............', '.#..............']
PICK24 = ['........................', '.......########.........', '.....##MMMMMMMM###......', '....#MMMMmmmmMMMMM##....', '.....####dddmmmmMMMM#...', '.........###dddmmmMMM#..', '............##ddmmmMM#..',
          '............#hhddmmmMM#.', '...........#hhHH#dmmmM#.', '..........#hhHH##ddmmMM#', '.........#hhHH#..#dmmmM#', '........#hhHH#...#ddmmM#', '.......#hhHH#.....#dmmM#', '......#hhHH#......#dmmM#', '.....#hhHH#.......#ddmM#',
          '....#hhHH#.........#dmM#', '...#hhHH#..........#dmM#', '..#hhHH#............#dM#', '.#hhHH#.............#dM#', '#hhHH#...............#M#', '#hHH#.................#.', '#HH#....................', '.##.....................', '........................']
def items():
    """0 a damaged card, 1 to 3 booster packs, 4 to 7 seeds."""
    im = Image.new('RGBA', (24 * 13, 40)); px = im.load()
    def P(x, y, c, a=255): px[int(x), int(y)] = tuple(int(v) for v in c[:3]) + (a,)
    pp, rd, gd, mud, ink = R('ui_paper'), R('cloth_red'), R('gold'), R('soil'), R('ink')
    def card(ox, oy, w, h, a):                                       # its back, muddy and torn at one corner, tilted a little
        cx, cy = ox[0], oy; n = ox[1]
        for y in range(n):
            for x in range(n):
                dx, dy = x + .5 - n / 2., y + .5 - n / 2.; u = dx * math.cos(a) + dy * math.sin(a); v = -dx * math.sin(a) + dy * math.cos(a)
                torn = (u + v * .9) > (w + h * .9) * .5 - n * .10 + (1.2 * math.sin(u * 2.1))
                if abs(u) <= w / 2. and abs(v) <= h / 2. and not torn:
                    e = min(w / 2. - abs(u), h / 2. - abs(v)); q = ink[0] if e < .9 else (pp[1] if e < 1.9 else (rd[1] if e < 2.8 else rd[2] * .86))
                    if abs(u) + abs(v) * .75 < n * .115: q = gd[3]
                    if e > .9 and (v > h * .22 + 1.3 * math.sin(u * 1.6) or (u + 2) ** 2 + (v + h * .28) ** 2 < n * .16): q = mud[3 if (x + y) % 3 else 4]
                    elif e > .9 and (x * 5 + y * 3) % 13 == 0: q = np.array(q) * .7
                    P(cx + x, cy + y, q)
    card((0, 16), 0, 10.4, 13.6, -.16); card((0, 24), 16, 15.6, 20.4, -.16)
    cols = {1: ('copper', 'bark'), 2: ('silver', 'steel'), 3: ('gold', 'magic_gold')}
    def pack(i, oy, w, h, n):                                         # a foil pack, crimped at both ends, with a window in it for the picture
        a, b = R(cols[i][0]), R(cols[i][1]); ox = i * 24 + (n - w) // 2; top = oy + (n - h) // 2
        for y in range(h):
            for x in range(w):
                edge = x in (0, w - 1) or y in (0, h - 1)
                if y in (0, h - 1) and (x % 2): continue
                q = ink[0] if edge else a[2]
                if not edge:
                    k = (x + y * .55) / (w + h * .55); q = a[4] if .20 < k < .33 else (a[3] if k < .5 else (a[2] if k < .8 else a[1]))
                    if y < 3 or y > h - 4: q = a[1] if x % 2 else a[3]
                    m = (abs(x - (w - 1) / 2.) / (w * .30)) ** 2 + (abs(y - (h - 1) / 2.) / (h * .24)) ** 2
                    if m <= 1.0: q = ink[1] if m > .72 else (rd[2] if i == 1 else (R('cloth_blue')[2] if i == 2 else R('cloth_purple')[2]))
                    if m <= .16: q = gd[4] if i < 3 else (255, 250, 220)
                P(ox + x, top + y, q)
    for i in (1, 2, 3): pack(i, 0, 11, 15, 16); pack(i, 16, 15, 22, 24)
    for i, (rn, leaf) in enumerate([('petal_blue', 0), ('hair_ginger', 1), ('berry', 2), ('straw', 3)]):      # a little paper bag of seeds with what they grow into on it
        r = R(rn); g = R('leaf'); bg = R('cloth_brown')
        for (oy, n) in ((0, 16), (16, 24)):
            w, h = (11, 13) if n == 16 else (16, 19); ox = (4 + i) * 24 + (n - w) // 2; top = oy + n - h - 1
            for y in range(h):
                for x in range(w):
                    edge = x in (0, w - 1) or y in (0, h - 1); q = ink[0] if edge else (pp[1] if x < w - 3 else pp[0]) * (1.0 if y > 3 else .82)
                    if not edge and y == 3: q = bg[2]
                    m = math.hypot(x - (w - 1) / 2., y - h * .58)
                    if m <= n * .16: q = r[3] if m < n * .10 else r[1]
                    if n == 24 and x in (w // 2 - 4, w // 2 + 3) and y in (h - 6, h - 5): q = g[2]
                    P(ox + x, top + y, q)
    for (oy, n) in ((0, 16), (16, 24)):                              # 8: an old brass key, lying on a slant: a ring, a shaft, two teeth
        s = n / 16.; b = R('gold'); hit = {}
        for y in range(n):
            for x in range(n):
                dx, dy = (x + .5) / s - 5.0, (y + .5) / s - 5.0; m = math.hypot(dx, dy); u, v = (dx + dy) * .7071, (dy - dx) * .7071
                ring = 1.7 <= m <= 3.6; shaft = 2.6 < u < 12.2 and abs(v) < .95; tooth = (9.0 < u < 10.3 or 10.9 < u < 12.2) and 0 <= v < 3.1
                if ring or shaft or tooth: hit[(x, y)] = b[4] if (dy + dx * .3 < -1.6 and ring) or (shaft and v < -.2) else (b[3] if v < .9 and not tooth else b[2])
        for (x, y) in list(hit):
            for ex, ey in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                if (x + ex, y + ey) not in hit and 0 <= x + ex < n and 0 <= y + ey < n: P(24 * 8 + x + ex, oy + y + ey, ink[0])
        for (x, y), q in hit.items(): P(24 * 8 + x, oy + y, q)
    for i, rn in enumerate(('stone_warm', 'iron', 'silver', 'mithril')):              # test 2: the pick, in the metal of each grade: what the weapon box shows with your tools out
        r = R(rn); w = R('wood')
        for (oy, n) in ((0, 16), (16, 24)):
            for y, row in enumerate(PICK if n == 16 else PICK24):
                for x, c in enumerate(row):
                    q = {'#': ink[0], 'M': r[-1], 'm': r[len(r) // 2 + 1], 'd': r[1], 'h': w[4], 'H': w[2]}.get(c)
                    if q is not None: P((9 + i) * 24 + x, oy + y, q)
    return im
if __name__ == '__main__':
    q = items(); q.save(OUT + 'items.png')
    if 'look' in sys.argv: b = Image.new('RGBA', (24 * 13 * 6, 240), (60, 46, 40, 255)); b.alpha_composite(q.resize((q.width * 6, q.height * 6), Image.NEAREST)); b.convert('RGB').save('/tmp/dg0/items.png')

# ------------------------------------------------------------------ garden beds (assets/dig/beds.png: 40 x 40 each; a row a crop, across: just planted, sprouted, half grown, ripe; the last row an empty bed) and the basement door
def prop(n, look=0):
    p = json.load(open(ROOT + '/data/props.json'))[n]; sh = Image.open(ROOT + '/assets/' + p.get('sheet', 'world/props') + '.png').convert('RGBA'); at = p['looks'][look] if p.get('looks') and p.get('sheet') else [p['x'], p['y']]
    if p.get('looks') and not p.get('sheet'): sh = Image.open(ROOT + '/assets/world/props_looks.png').convert('RGBA') if os.path.exists(ROOT + '/assets/world/props_looks.png') else sh; at = p['looks'][look] if os.path.exists(ROOT + '/assets/world/props_looks.png') else [p['x'], p['y']]
    c = sh.crop((at[0], at[1], at[0] + p['w'], at[1] + p['h'])); b = c.getbbox(); return c.crop(b) if b else c
def bed_box():
    im = Image.new('RGBA', (40, 40)); w = R('wood'); s = R('mud'); d = R('soil'); px = im.load()
    def P(x, y, c, a=255): px[x, y] = tuple(int(v) for v in c[:3]) + (a,)
    for y in range(21, 39):                                          # a box of boards, 34 wide, with dark earth in it, a little higher at the back
        for x in range(4, 36):
            rim = x < 7 or x > 32 or y < 24 or y > 33
            if y > 33: q = w[3 if y == 34 else (2 if y < 37 else 1)]
            elif rim: q = w[4 if (y == 21 or x == 4) else (3 if x < 33 else 2)]
            else: q = s[1 + (1 if (y % 4) < 2 else 0) + (1 if (x * 7 + y * 5) % 11 == 0 else 0)]
            if y == 24 and 7 <= x <= 32: q = d[0]
            P(x, y, q)
    for x in (4, 5, 34, 35):
        for y in range(19, 39): P(x, y, w[4] if x in (4, 34) and y < 37 else w[1 if y > 36 else 2])
    for x in range(4, 36): P(x, 38, w[0])
    for y in range(20, 39): P(3, y, R('ink')[0], 200); P(36, y, R('ink')[0], 200)
    for x in range(4, 36): P(x, 39, R('ink')[0], 150)
    return im
def beds():
    crops = [('clump_meadow_grass', 'straw'), ('pig_woad', 'petal_blue'), ('bush_berry', 'berry'), ('pig_marigold', 'hair_ginger')]; im = Image.new('RGBA', (160, 200)); box = bed_box(); g = R('leaf'); st = R('straw')
    def stand(cell, spr, x, y): cell.alpha_composite(spr, (int(x - spr.width // 2), int(y - spr.height)))
    for j, (n, rn) in enumerate(crops):
        full = prop(n)
        if n == 'clump_meadow_grass':                                  # flax: tall thin stems with straw-colored heads
            full = Image.new('RGBA', (28, 24)); q = full.load()
            for k in range(13):
                x = 2 + k * 2; h = 15 + (k * 7) % 6
                for y in range(h): q[x + (1 if y > h * .6 and k % 3 == 0 else 0), 23 - y] = tuple(int(v) for v in (g[2] if y < h * .55 else (g[3] if y < h * .8 else st[3]))) + (255,)
                for yy in range(3): q[min(27, x + 1), 23 - h + yy + 1] = tuple(int(v) for v in st[4 - yy % 2]) + (255,)
        for i in range(4):
            c = box.copy(); q = c.load()
            if i == 0:
                for x in range(9, 33, 5): q[x, 29] = tuple(int(v) for v in R('ui_paper')[1]) + (255,); q[x + 1, 30] = tuple(int(v) for v in R('soil')[0]) + (255,)
            elif i == 1:
                for k, x in enumerate(range(9, 33, 5)):
                    y = 29 + k % 2
                    for dx, dy, cc in ((0, 0, 1), (0, -1, 2), (-1, -2, 3), (1, -2, 4), (0, -2, 2)): q[x + dx, y + dy] = tuple(int(v) for v in g[cc]) + (255,)
            else:
                s = full if i == 3 else full.resize((max(1, int(full.width * .62)), max(1, int(full.height * .62))), Image.NEAREST)
                if i == 2:                                              # not in flower yet: what is not green turns green
                    z = s.load()
                    for y in range(s.height):
                        for x in range(s.width):
                            r_, g_, b_, a_ = z[x, y]
                            if a_ and not (g_ > r_ * 1.05 and g_ > b_ * 1.05): v = int(min(4, max(1, (r_ + g_ + b_) / 150.))); z[x, y] = tuple(int(t) for t in g[v]) + (a_,)
                if full.width < 24:                                      # two plants to a bed when they are narrow
                    stand(c, s, 13, 32); stand(c, s, 27, 33)
                else: stand(c, s, 20, 33)
            im.paste(c, (i * 40, j * 40))
    for i in range(4): im.paste(box, (i * 40, 160))
    return im
def stair_down():
    """The way to the basement: the frame of the shop's other doorways, with worn stone steps going down into lamplight."""
    r = json.load(open(ROOT + '/data/room.json'))['door_staff']; im = Image.open(ROOT + '/assets/interior/room.png').convert('RGBA').crop((r[0], r[1], r[0] + r[2], r[1] + r[3])); px = im.load(); s = R('stone_warm'); e = R('ember')
    xs = [x for x in range(im.width) for y in (24,) if sum(px[x, y][:3]) < 110 and px[x, y][3]]; x0, x1 = min(xs) + 1, max(xs)
    ys = [y for y in range(im.height) if sum(px[im.width // 2, y][:3]) < 110 and px[im.width // 2, y][3]]; y0, y1 = min(ys), im.height - 4
    n = 7
    for y in range(y0, y1 + 1):
        t = (y - y0) / float(y1 - y0); k = int(t * n); f = t * n - k; dark = 1.0 - .13 * (n - 1 - k)       # nearest step at the bottom, brightest; each step back a shade darker and narrower
        dark = max(.2, dark)
        for x in range(x0, x1):
            inset = (n - 1 - k) * .8
            if x < x0 + inset or x >= x1 - inset: px[x, y] = tuple(int(v * .5 * dark) for v in s[1]) + (255,); continue
            c = s[4] if f < .30 else (s[3] if f < .5 else s[1]); c = [v * dark for v in c]
            if (x * 7 + k * 13) % 17 == 0 and f < .5: c = [v * .8 for v in c]
            glow = max(0., 1 - abs(x - (x0 + x1) / 2.) / 12.) * max(0., .5 - t) * 1.3; c = [c[0] + e[3][0] * glow * .8, c[1] + e[3][1] * glow * .7, c[2] + e[3][2] * glow * .5]
            px[x, y] = tuple(int(min(255, v)) for v in c) + (255,)
    return im
if __name__ == '__main__':
    b = beds(); b.save(OUT + 'beds.png'); d = stair_down(); d.save(OUT + 'stair_down.png')
    if 'look' in sys.argv:
        L = Image.new('RGBA', (900, 820), (96, 70, 52, 255)); L.alpha_composite(b.resize((640, 800), Image.NEAREST), (4, 4)); L.alpha_composite(d.resize((d.width * 4, d.height * 4), Image.NEAREST), (660, 20)); L.convert('RGB').save('/tmp/dg0/beds.png')

# ------------------------------------------------------------------ booster packs up close (assets/dig/packs.png: a column a kind, 156 x 250 each; row 0 the pack below the tear, row 1 the strip that comes off, row 2 the pack before it is opened). The window (WX, WY, WW, WH) is left open: the game lays a creature's picture under it
PW, PH = 156, 250
WX, WY, WW, WH = 18, 72, 120, 98
def big_pack(i):
    import random
    rn = random.Random(i * 7 + 3); a = [R(n) for n in ('copper', 'silver', 'gold')][i]; ink = R('ink'); gd = R('gold'); seal = [R('cloth_red'), R('cloth_blue'), R('cloth_purple')][i]; im = np.zeros((PH, PW, 4)); top = len(a) - 1; C = 21
    for y in range(PH):
        for x in range(4, PW - 4):
            zig = (1 if (x // 4) % 2 else 0) * 3                                   # its two ends are cut in teeth
            if y < 3 + zig or y > PH - 4 - zig: continue
            crimp = y < C or y > PH - C - 1; e = min(x - 4, PW - 5 - x)
            k = (x - 4 + (y * .42)) / (PW - 8 + PH * .42) + .016 * math.sin(y / 13. + i) + .012 * math.sin(y / 31. + x / 43.)
            lum = 2.5                                                               # foil: broad bands of light running down it on a slant
            for c, w, s in ((.17, .07, 1.4), (.30, .022, .9), (.55, .045, .8), (.61, .015, .7), (.90, .05, .7)): lum += s * max(0., 1 - abs(k - c) / w)
            lum -= .9 * max(0., (k - .72)) * 2.2 + .55 * max(0., .10 - k) * 6
            if e < 4: lum -= (4 - e) * .4
            if crimp: lum = 1.4 + (1.6 if x % 4 < 2 else 0) + .5 * max(0., 1 - abs(k - .19) / .1)
            if y in (C, PH - C - 1): lum = .8
            if y in (C + 1, PH - C - 2): lum += .7
            for q in range(7):                                                      # soft creases running in from the crimps
                cx = 14 + q * 21; d = (y - C - 1) if y < 70 else (PH - C - 2 - y)
                if 0 < d < 9 + q * 5 % 12 and abs(x - cx - d * (.25 if q % 2 else -.2)) < 1.0: lum += .5 * (1 - d / 20.)
            q = a[int(min(top, max(0, math.floor(lum + (.5 if (x + y) % 2 and lum % 1 > .62 else 0)))))]
            if e == 0 or y == 3 + zig or y == PH - 4 - zig: q = ink[0]
            im[y, x] = [q[0], q[1], q[2], 255]
    for y in range(WY - 5, WY + WH + 5):                                            # the window, with a dark and a bright rim round it, and corners cut off
        for x in range(WX - 5, WX + WW + 5):
            dx = max(WX - x, x - (WX + WW - 1), 0); dy = max(WY - y, y - (WY + WH - 1), 0); cut = min(x - WX, WX + WW - 1 - x) + min(y - WY, WY + WH - 1 - y); m = max(dx, dy) if cut >= 7 else max(dx, dy, 7 - cut)
            up = y < WY + WH / 2
            if m <= 0: im[y, x] = 0
            elif m == 1 or m == 5: im[y, x] = [*ink[0], 255]
            elif m == 2: im[y, x] = [*gd[4 if up else 3], 255]
            elif m == 3: im[y, x] = [*gd[3 if up else 2], 255]
            elif m == 4: im[y, x] = [*gd[2 if up else 1], 255]
    cx, cy = PW / 2., 50.                                                           # the seal over the window: two cards, one behind the other, on a disc
    for y in range(30, 72):
        for x in range(50, 106):
            m = math.hypot(x + .5 - cx, y + .5 - cy)
            if m <= 18.5: im[y, x] = [*(ink[0] if m > 17.5 else (gd[4 if y < cy else 2] if m > 15.4 else (ink[1] if m > 14.6 else seal[1 + (1 if y < cy - 2 else 0)]))), 255]
    for (ang, ox, dark) in ((-.32, -3.4, 1), (.2, 2.6, 0)):
        for y in range(30, 72):
            for x in range(50, 106):
                dx, dy = x + .5 - cx - ox, y + .5 - cy; u = dx * math.cos(ang) + dy * math.sin(ang); v = -dx * math.sin(ang) + dy * math.cos(ang)
                if abs(u) <= 5.6 and abs(v) <= 8.2:
                    star = abs(u) + abs(v) <= 2.6 or (abs(u) < .8 and abs(v) < 4) or (abs(v) < .8 and abs(u) < 3.4)
                    im[y, x] = [*(ink[1] if abs(u) > 4.7 or abs(v) > 7.3 else (R('ui_paper')[1 if dark else 2] if not star else gd[3])), 255]
    for y in range(185, 208):                                                       # a plain band for its name
        for x in range(16, PW - 16):
            edge = y in (185, 207) or x in (16, PW - 17); im[y, x] = [*(ink[0] if edge else (seal[2] if y < 188 else seal[1])), 255]
    out = Image.fromarray(im.astype(np.uint8), 'RGBA'); body = out.copy(); strip = Image.new('RGBA', (PW, PH)); bp, sp = body.load(), strip.load(); rn = random.Random(5 + i); t = 24.
    for x in range(PW):                                                             # where it tears: a ragged line a little under the crimp
        t = min(26, max(21, t + rn.choice((-1, 0, 0, 1)))); y1 = int(t)
        for y in range(PH):
            if y < y1: sp[x, y] = bp[x, y]; bp[x, y] = (0, 0, 0, 0)
        if 4 < x < PW - 5:
            for d, c in ((0, (250, 246, 236, 255)), (1, (214, 206, 198, 255))): bp[x, y1 + d] = c      # the white of the foil's inside along the tear
            sp[x, y1 - 1] = (236, 230, 220, 255)
    return body, strip, out
def packs():
    im = Image.new('RGBA', (PW * 3, PH * 3))
    for i in range(3): b, s, w = big_pack(i); im.paste(b, (i * PW, 0)); im.paste(s, (i * PW, PH)); im.paste(w, (i * PW, PH * 2))
    return im
if __name__ == '__main__':
    p = packs(); p.save(OUT + 'packs.png')
    if 'look' in sys.argv:
        L = Image.new('RGBA', (PW * 6 + 20, PH + 20), (46, 38, 48, 255)); L.alpha_composite(p.crop((0, PH * 2, PW * 3, PH * 3)), (0, 10)); L.alpha_composite(p.crop((0, 0, PW * 3, PH)), (PW * 3 + 20, 10)); L.resize((L.width * 2 * 2 // 3, L.height * 2 * 2 // 3), Image.NEAREST).convert('RGB').save('/tmp/dg0/packs.png')
