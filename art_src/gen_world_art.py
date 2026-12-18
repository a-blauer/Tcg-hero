import random
import os, math, json
import numpy as np
from forge import *
OUT = '../assets/world'; os.makedirs(OUT, exist_ok=True)
TAU = math.pi * 2
rs = np.random.RandomState(11)

def tnoise(n, cells, seed):
    """Tileable value noise n x n."""
    r = np.random.RandomState(seed); g = r.rand(cells, cells)
    ys, xs = np.mgrid[0:n, 0:n] / n * cells
    x0, y0 = xs.astype(int) % cells, ys.astype(int) % cells; x1, y1 = (x0 + 1) % cells, (y0 + 1) % cells
    fx, fy = xs - np.floor(xs), ys - np.floor(ys); fx = fx * fx * (3 - 2 * fx); fy = fy * fy * (3 - 2 * fy)
    return (g[y0, x0] * (1 - fx) + g[y0, x1] * fx) * (1 - fy) + (g[y1, x0] * (1 - fx) + g[y1, x1] * fx) * fy

BIG = ('clump', 'flower', 'stone', 'leaf')
def ground(base, seed, tones=(-1, 0, 0, 1), marks=None, n=128, cells=(5, 13)):
    v = tnoise(n, cells[0], seed) * .65 + tnoise(n, cells[1], seed + 1) * .35
    q = np.digitize(v, np.quantile(v, [.22, .55, .86]))
    cols = [shade(rgb(base), t * .42) for t in tones]            # the patches are soft: the detail on the ground does the talking, not the blotches
    img = np.zeros((n, n, 3), np.uint8)
    for i, c in enumerate(cols): img[q == i] = c
    r = np.random.RandomState(seed + 5)
    for (kind, count, col) in (marks or []):
        col = rgb(col) if isinstance(col, str) else col
        for _ in range(count * 4):
            x, y = r.randint(0, n), r.randint(0, n)
            if kind in BIG: continue
            pts = {'dot': [(0, 0)], 'tuft': [(0, 0), (-1, -1), (1, -1), (0, -1)], 'blade': [(0, 0), (0, -1), (1, -2)], 'pebble': [(0, 0), (1, 0), (0, 1), (1, 1)],
                   'crack': [(0, 0), (1, 1), (2, 1), (3, 2), (3, 3)], 'spark': [(0, 0), (-1, 0), (1, 0), (0, -1), (0, 1)], 'dash': [(0, 0), (1, 0), (2, 0)],
                   'ripple': [(0, 0), (1, 0), (2, -1), (3, -1), (4, 0)]}[kind]
            for dx, dy in pts: img[(y + dy) % n, (x + dx) % n] = col
    for (kind, count, col) in (marks or []):                    # the larger things, drawn over the small: each has a lit side and a shadow, like anything else in the world
        if kind not in BIG: continue
        col = rgb(col) if isinstance(col, str) else col; lo = shade(col, -1.4); hi = shade(col, 1.0); under = shade(rgb(base), -1.5)
        for _ in range(count * 4):
            x, y = r.randint(0, n), r.randint(0, n)
            def put(dx, dy, c): img[(y + dy) % n, (x + dx) % n] = c
            if kind == 'clump':                                 # a clump of grass: blades fanned from one root
                for dx, dy, c in ((-2, 0, lo), (-2, -1, col), (-1, -1, lo), (-1, -2, col), (0, 0, lo), (0, -1, col), (0, -2, col), (0, -3, hi), (1, -1, col), (1, -2, hi), (2, 0, lo), (2, -1, col), (-1, 1, under), (0, 1, under), (1, 1, under)): put(dx, dy, c)
            elif kind == 'flower':
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)): put(dx, dy, col)
                put(0, 0, (244, 226, 122)); put(0, 2, shade(rgb(base), -1.2)); put(1, 1, under)
            elif kind == 'stone':
                for dx, dy, c in ((0, 0, hi), (1, 0, col), (2, 0, col), (0, 1, col), (1, 1, col), (2, 1, lo), (3, 1, lo), (1, -1, hi), (2, -1, col), (0, 2, under), (1, 2, under), (2, 2, under), (3, 2, under)): put(dx, dy, c)
            elif kind == 'leaf':
                for dx, dy, c in ((0, 0, col), (1, 0, hi), (1, 1, col), (2, 1, lo), (0, 1, under)): put(dx, dy, c)
    return Image.fromarray(img, 'RGB')

G = {
 'water':   ground('#3a86b4', 1, (-1, 0, 0, 0), [('ripple', 16, '#7cc0dc'), ('dash', 10, '#2c6c9c')]),
 'sand':    ground('#e6cf96', 2, (0, 0, 0, 1), [('dot', 46, '#c8ae78'), ('pebble', 5, '#f6ecc8'), ('dash', 8, '#d6bc84'), ('stone', 2, '#d8c8a0')]),
 'desert':  ground('#dcae68', 3, (-1, 0, 0, 1), [('ripple', 26, '#c4924e'), ('dot', 30, '#f0cc8c'), ('crack', 4, '#b07c44'), ('stone', 4, '#c89a5c')]),
 'swamp':   ground('#55683c', 4, (-1, 0, 0, 1), [('tuft', 26, '#7a8c48'), ('dot', 30, '#3c4a30'), ('pebble', 6, '#6c5a40'), ('clump', 14, '#748a44'), ('stone', 2, '#6a5c4c')]),
 'meadow':  ground('#6cb04e', 5, (-1, 0, 0, 1), [('tuft', 34, '#9ad466'), ('blade', 26, '#4c8a40'), ('dot', 10, '#f4e27a'), ('clump', 20, '#8ccc5e'), ('flower', 4, '#f6f2ea'), ('flower', 3, '#f0a0c0'), ('stone', 2, '#9a9aa2')]),
 'forest':  ground('#3f7a46', 6, (-1, 0, 0, 1), [('tuft', 30, '#5c9a50'), ('blade', 30, '#2a5a3a'), ('dot', 14, '#7a5a3a'), ('clump', 16, '#4e8e4a'), ('leaf', 12, '#8a6a3a'), ('stone', 3, '#6a7a6a')]),
 'tundra':  ground('#e6eef6', 7, (-1, 0, 0, 1), [('spark', 7, '#ffffff'), ('dot', 30, '#c4d4e6'), ('dash', 12, '#d2deec'), ('stone', 3, '#a8b6c8')]),
 'volcanic':ground('#4c4046', 8, (-1, 0, 0, 1), [('crack', 12, '#2c2228'), ('dot', 22, '#6c5a5e'), ('dot', 8, '#e86a2a'), ('pebble', 5, '#3a3036'), ('stone', 4, '#5c5054')]),
 'crystal': ground('#8a78b4', 9, (-1, 0, 0, 1), [('spark', 9, '#f4c8f4'), ('tuft', 18, '#a898d0'), ('dot', 20, '#6a5a96'), ('pebble', 4, '#8ae0f0'), ('stone', 3, '#a898d0')]),
 'path':    ground('#b89a6c', 10, (-1, 0, 0, 1), [('pebble', 12, '#d0b68a'), ('dot', 34, '#96784e'), ('dash', 8, '#a48858'), ('stone', 6, '#c8ae82')]),
 'lava':    ground('#e8641e', 12, (-1, 0, 1, 2), [('ripple', 14, '#ffd75e'), ('dash', 12, '#a8321a'), ('pebble', 6, '#5a2a22')]),
 'soil':    ground('#6e4c34', 13, (-1, 0, 0, 1), [('dash', 40, '#52382a'), ('dot', 14, '#8a6648')]),
 'barrens': ground('#b4684a', 21, (-1, 0, 0, 1), [('crack', 14, '#8a4632'), ('dot', 26, '#d08a64'), ('pebble', 6, '#e8d8c0'), ('stone', 4, '#c07a5a')]),
 'steppe':  ground('#b4ac5c', 22, (-1, 0, 0, 1), [('tuft', 30, '#d4cc7c'), ('blade', 24, '#8c8840'), ('dot', 8, '#e8e0a0'), ('clump', 18, '#cfc672'), ('stone', 3, '#a09a8c')]),
 'autumn':  ground('#9c9440', 23, (-1, 0, 0, 1), [('tuft', 20, '#b8aa50'), ('dot', 18, '#e08a30'), ('dot', 12, '#c8502a'), ('blade', 14, '#7a7430'), ('clump', 10, '#b0a44c'), ('leaf', 12, '#e08a30'), ('leaf', 8, '#c8502a')]),
 'fungal':  ground('#3c6464', 24, (-1, 0, 0, 1), [('spark', 6, '#a8f0e0'), ('tuft', 18, '#4e7e7c'), ('dot', 22, '#6a4a8a'), ('pebble', 4, '#8a5ac8'), ('clump', 10, '#5a8e8a'), ('flower', 3, '#a8f0e0')]),
 'cave_floor': ground('#5c5464', 25, (-1, 0, 0, 1), [('pebble', 10, '#746c7c'), ('dot', 30, '#48424e'), ('crack', 5, '#3e3844')]),
 'ruin_floor': ground('#8c867a', 26, (0, 0, 0, 0), [('dot', 30, '#7a7468'), ('crack', 6, '#6a6458')]),
 'cave_wall':  ground('#2a2430', 27, (-1, 0, 0, 1), [('dot', 26, '#3a3442'), ('pebble', 5, '#1e1a24')]),
 'ruin_wall':  ground('#4a4652', 28, (0, 0, 0, 0), [('dot', 10, '#5a5662')]),
 'water2':  ground('#3a86b4', 1, (-1, 0, 0, 0), [('ripple', 16, '#7cc0dc'), ('dash', 10, '#2c6c9c')]),
}
import numpy as _np
_w = _np.array(G['water2']); _w = _np.roll(_w, (5, 9), (0, 1)); G['water2'] = Image.fromarray(_w, 'RGB')
_r = _np.array(G['ruin_floor'])
for _y in range(128):
    for _x in range(128):
        if _y % 16 == 0 or (_x + (_y // 16 % 2) * 8) % 16 == 0: _r[_y, _x] = rgb('#6e685c')
        elif _y % 16 == 1 or (_x + (_y // 16 % 2) * 8) % 16 == 1: _r[_y, _x] = rgb('#a09a8c')
G['ruin_floor'] = Image.fromarray(_r, 'RGB')
_r = _np.array(G['ruin_wall'])
for _y in range(128):
    for _x in range(128):
        if _y % 8 == 0 or (_x + (_y // 8 % 2) * 8) % 16 == 0: _r[_y, _x] = rgb('#34303c')
G['ruin_wall'] = Image.fromarray(_r, 'RGB')
# ---- indoor floors for the shop: boards, a carpet, a tiled floor, and the dark beyond the walls
def _boards():
    a = _np.zeros((128, 128, 3), _np.uint8); cols = ['#b07a48', '#a87242', '#b88250', '#a06a3c']; r = random.Random(41)
    for row in range(16):
        y0 = row * 8; x = -r.randrange(0, 40)
        while x < 128:
            ln = r.choice([32, 40, 48, 56]); c = rgb(cols[r.randrange(4)])
            for yy in range(y0, y0 + 8):
                for xx in range(max(0, x), min(128, x + ln)):
                    cc = c
                    if yy == y0: cc = rgb('#c8935c')
                    if yy == y0 + 7 or xx == x + ln - 1: cc = rgb('#7a4e2c')
                    a[yy, xx] = cc
            if 0 <= x + 3 < 128: a[y0 + 3, x + 3] = rgb('#6a4226')
            x += ln
    for _ in range(60): a[r.randrange(128), r.randrange(128)] = rgb('#96643a')
    return Image.fromarray(a, 'RGB')
def _tiles():
    a = _np.zeros((128, 128, 3), _np.uint8)
    for yy in range(128):
        for xx in range(128):
            lite = ((xx // 16) + (yy // 16)) % 2 == 0; c = rgb('#e6dcc4') if lite else rgb('#b8a488')
            if xx % 16 == 0 or yy % 16 == 0: c = rgb('#8a7a64')
            elif xx % 16 == 1 or yy % 16 == 1: c = rgb('#f4ecd8') if lite else rgb('#c8b498')
            a[yy, xx] = c
    return Image.fromarray(a, 'RGB')
def _rug():
    a = _np.zeros((128, 128, 3), _np.uint8)
    for yy in range(128):
        for xx in range(128):
            c = rgb('#8a2a34')
            if (xx + yy) % 8 == 0 or (xx - yy) % 8 == 0: c = rgb('#a03a40')
            if xx % 16 == 8 and yy % 16 == 8: c = rgb('#e8b230')
            a[yy, xx] = c
    return Image.fromarray(a, 'RGB')
def _flags():
    # the back room: plain square pavers, flat and worn, so it reads as a floor and never as a wall
    a = _np.zeros((128, 128, 3), _np.uint8); cols = ['#6e6a64', '#726e68', '#6a6660', '#747069']; r = random.Random(77)
    for ty in range(8):
        for tx in range(8):
            c = rgb(cols[(tx + ty * 3 + r.randrange(2)) % 4])
            for yy in range(16):
                for xx in range(16):
                    cc = c
                    if yy == 15 or xx == 15: cc = rgb('#57534e')
                    a[ty * 16 + yy, tx * 16 + xx] = cc
            for k in range(2): a[ty * 16 + r.randrange(2, 13), tx * 16 + r.randrange(2, 13)] = rgb('#625e58')
            if r.random() < .25:
                x0 = r.randrange(3, 9); y0 = r.randrange(3, 11)
                for k in range(4): a[ty * 16 + y0 + k // 2, tx * 16 + x0 + k] = rgb('#5c5852')
    return Image.fromarray(a)
G['workfloor'] = _flags()
G['wall_dark'] = Image.new('RGB', (128, 128), rgb('#1a1418')); G['planks'] = _boards(); G['tile'] = _tiles(); G['rug'] = _rug()
G['ice'] = ground('#c8e6f4', 31, (-1, 0, 0, 1), [('crack', 9, '#9cc8e2'), ('spark', 8, '#ffffff'), ('dash', 12, '#e2f3fb')])
_b = _np.array(_boards()).astype(_np.float32) * _np.array([.82, .8, .84], _np.float32); G['bridge'] = Image.fromarray(_b.clip(0, 255).astype(_np.uint8), 'RGB')
ORDER = ['water', 'sand', 'desert', 'barrens', 'swamp', 'steppe', 'meadow', 'autumn', 'forest', 'fungal', 'tundra', 'volcanic', 'crystal', 'path', 'lava', 'soil', 'cave_floor', 'ruin_floor', 'cave_wall', 'ruin_wall', 'water2', 'wall_dark', 'planks', 'tile', 'rug', 'workfloor']
RIM = {'water': None, 'sand': '#f6f0d8', 'desert': '#b88a4c', 'swamp': '#3a482c', 'meadow': '#4a8a3e', 'forest': '#2a5a36', 'tundra': '#b4c8de',
       'volcanic': '#2e262c', 'crystal': '#5e4e8a', 'path': '#8e7450', 'lava': '#3a2228', 'soil': '#4a3224', 'barrens': '#8a4632', 'steppe': '#8c8840', 'autumn': '#7a7430',
       'fungal': '#2a4a4c', 'cave_floor': '#3e3844', 'ruin_floor': '#5e584e', 'cave_wall': '#6a6078', 'ruin_wall': '#8a8696', 'water2': None, 'wall_dark': None, 'planks': '#6a4226', 'tile': '#7a6a56', 'rug': '#5a1a24', 'workfloor': '#5e584e'}
ORDER += ['ice', 'bridge']; RIM['ice'] = '#8ab8d8'; RIM['bridge'] = '#3a2618'
import gen_dungeons
gen_dungeons.grounds(G, ORDER, RIM, ground)      # each zone's dungeon: its walls and floors, after everything older so no ground changes its number
atl = Image.new('RGB', (128 * len(ORDER), 128))  # one 128px tile per ground
for i, k in enumerate(ORDER): atl.paste(G[k], (i * 128, 0))
atl.save(f'{OUT}/ground.png')

# marching-square masks: bit1=TL bit2=TR bit4=BL bit8=BR. R channel = fill, G channel = rim.
VAR = 4
m = np.zeros((16 * VAR, 16 * 16, 4), np.uint8)
ys, xs = (np.mgrid[0:16, 0:16] + .5) / 16
for v in range(VAR):
    nz = tnoise(16, 4, 100 + v) - .5; env = np.sin(xs * math.pi) * np.sin(ys * math.pi)
    nz2 = tnoise(16, 8, 140 + v) - .5
    for c in range(16):
        tl, tr, bl, br = c & 1, (c >> 1) & 1, (c >> 2) & 1, (c >> 3) & 1
        f = (tl * (1 - xs) + tr * xs) * (1 - ys) + (bl * (1 - xs) + br * xs) * ys
        fill = (f + (nz * .55 + nz2 * .25) * (env ** .5)) > .5
        if c == 15: fill[:] = True
        if c == 0: fill[:] = False
        rim = np.zeros_like(fill)
        pad = np.pad(fill, 1, mode='edge')
        for dy, dx in ((0, 1), (2, 1), (1, 0), (1, 2)):
            rim |= fill & ~pad[dy:dy + 16, dx:dx + 16]
        blk = m[v * 16:(v + 1) * 16, c * 16:(c + 1) * 16]
        blk[..., 0] = fill * 255; blk[..., 1] = rim * 255; blk[..., 3] = 255
Image.fromarray(m, 'RGBA').save(f'{OUT}/masks.png')
mf = np.zeros_like(m); mf[..., :3] = 255; mf[..., 3] = m[..., 0]; Image.fromarray(mf, 'RGBA').save(f'{OUT}/masks_fill.png')
mr = np.zeros_like(m); mr[..., :3] = 255; mr[..., 3] = m[..., 1]; Image.fromarray(mr, 'RGBA').save(f'{OUT}/masks_rim.png')
json.dump(dict(order=ORDER, rim=RIM, variants=VAR), open('../data/ground.json', 'w'))

# ---------------- props ----------------
PROPS = {}
def reg(name, img, solid=0, harvest=None, hp=0, foot=None, sway=False, glow=False):
    PROPS[name] = dict(img=img, solid=solid, harvest=harvest, hp=hp, sway=sway, glow=glow)

def canopy(cv, cx, cy, rx, ry, leaf, leaf2, seed, n=9):
    r = np.random.RandomState(seed); p = None
    blobs = [(cx, cy, rx * .72, ry * .72)]
    for i in range(n):
        a = i / n * TAU + r.uniform(-.3, .3); d = r.uniform(.45, .7)
        blobs.append((cx + math.cos(a) * rx * d, cy + math.sin(a) * ry * d * .9, rx * r.uniform(.36, .5), ry * r.uniform(.36, .5)))
    blobs.sort(key=lambda b: b[1])
    for i, (x, y, a, b) in enumerate(blobs):
        cv.ell(x, y, a, b, leaf if i % 3 else leaf2)
    return blobs

def canopy2(cv, cx, cy, rx, ry, cols, seed, n=15):
    """A crown built the way a painter blocks one in: a dark mass, then clumps of leaves laid over it from the shaded side round to
    the lit side, each clump its own rounded form, so the crown has an underside, a body and a sunlit top."""
    r = np.random.RandomState(seed); L0, L1, L2 = cv.m(shade(rgb(cols[1]), -1)), cv.m(cols[1]), cv.m(cols[0])
    blobs = []
    for i in range(n):
        a = i / n * TAU + r.uniform(-.22, .22); d = r.uniform(.5, .76); blobs.append((cx + math.cos(a) * rx * d, cy + math.sin(a) * ry * d, r.uniform(.30, .40)))
    for i in range(n // 2):
        a = r.uniform(0, TAU); d = r.uniform(0, .38); blobs.append((cx + math.cos(a) * rx * d, cy + math.sin(a) * ry * d - ry * .1, r.uniform(.34, .44)))
    cv.ell(cx, cy, rx * .76, ry * .76, L0)
    score = lambda b: (b[0] - cx) / rx * .6 + (b[1] - cy) / ry
    blobs.sort(key=score, reverse=True)
    for b in blobs:
        sc = score(b); cv.ell(b[0], b[1], rx * b[2], ry * b[2] * 1.05, L0 if sc > .38 else (L1 if sc > -.22 else L2))
    leaf = np.isin(cv.mat, [L0, L1, L2]); nz = r.rand(cv.h, cv.w)
    cv.lit[leaf & (((cv.X * 1.0 + cv.Y * 2.0) % 5) < 1.2) & (nz > .45)] -= .13         # leaves turned from the light
    cv.lit[leaf & (((cv.X * 2.0 - cv.Y * 1.0) % 7) < 1.0) & (nz > .68)] += .13         # and leaves that catch it
    return L0, L1, L2

def trunk(cv, cx, gy, top, r0, r1, bark, lean=0.0):
    """A trunk that stands on roots, tapers, and shows its bark."""
    t = cv.cap(cx, gy - 1, cx + lean, top, r0, r1, bark)
    for dx, ln, rr in ((-1, r0 * 1.5, r0 * .5), (1, r0 * 1.5, r0 * .5), (-.3, r0 * .7, r0 * .55)):
        cv.cap(cx + dx * r0 * .5, gy - 2, cx + dx * (r0 * .5 + ln), gy - .2, rr, max(.9, rr * .45), bark, part=t)
    sel = cv.part == t
    cv.lit[sel & (((cv.X + np.sin(cv.Y * .5) * 1.2) % 3.2) < 1.0) & (cv.Y < gy - 2)] -= .2            # furrows in the bark
    cv.lit[sel & (((cv.Y + cv.X * 2) % 11) < 1.0)] -= .1
    ky = int(gy - (gy - top) * .45); kx = int(cx - r0 * .2)
    for (a, b) in ((0, 0), (1, 0), (0, 1), (-1, 0), (0, -1)):
        if 0 <= ky + b < cv.h and cv.part[ky + b, kx + a] == t: cv.lit[ky + b, kx + a] -= (.34 if (a, b) == (0, 0) else .16)       # a knot
    return t

def tree(kind, seed=0, w=48, h=64):
    if kind in ('oak', 'darkoak', 'willow', 'autumn', 'blossom', 'maple', 'gold', 'acacia'): w, h = 60, 80
    elif kind in ('pine', 'snowpine'): w, h = 46, 82
    elif kind == 'palm': w, h = 60, 78
    cv = Cv(w, h); gy = h - 3.5; cx = w / 2
    if kind in ('oak', 'darkoak', 'willow', 'autumn', 'blossom', 'maple', 'gold', 'acacia'):
        bark = cv.m({'oak': '#7a5636', 'darkoak': '#4e3a2c', 'willow': '#5a5038', 'autumn': '#6a4a36', 'blossom': '#6a4a4a', 'maple': '#5a3a30', 'gold': '#7a5a3a', 'acacia': '#8a6a48'}[kind])
        lc = {'oak': ('#5aa84a', '#3f8a40'), 'darkoak': ('#34784a', '#28583a'), 'willow': ('#78984e', '#587a40'), 'autumn': ('#eb9a3a', '#c8602a'), 'blossom': ('#f6b4cc', '#e080a8'), 'maple': ('#d8503a', '#a83024'), 'gold': ('#f0c840', '#d09a28'), 'acacia': ('#9aa858', '#788a44')}[kind]
        r = np.random.RandomState(seed + 9)
        if kind == 'acacia':                           # a flat crown on a forked trunk, wide as a roof
            t = trunk(cv, cx, gy, gy - 26, 4.4, 3.0, bark, -2)
            cv.cap(cx - 2, gy - 24, cx - 15, gy - 42, 2.6, 1.6, bark, part=t); cv.cap(cx - 1, gy - 24, cx + 13, gy - 44, 2.6, 1.6, bark, part=t); cv.cap(cx + 4, gy - 33, cx + 2, gy - 46, 1.8, 1.2, bark, part=t)
            L = canopy2(cv, cx, gy - 50, 25, 9.5, lc, seed + 3, 16); cv.ell(cx - 6, gy - 57, 13, 5.5, L[2]); cv.ell(cx + 9, gy - 56, 9, 4.5, L[1])
        else:
            tall = kind == 'darkoak'
            t = trunk(cv, cx, gy, gy - (34 if tall else 30), 5.4, 3.6, bark, (seed % 3 - 1) * 1.2)
            cv.cap(cx, gy - 24, cx - 11, gy - 37, 2.6, 1.6, bark, part=t); cv.cap(cx, gy - 26, cx + 11, gy - 38, 2.6, 1.6, bark, part=t)
            cyc = gy - (52 if tall else 50); L = canopy2(cv, cx, cyc, 21 if tall else 23, 21 if tall else 19, lc, seed + 3, 15)
            if kind == 'willow':                       # the crown spills: curtains of leaf to the grass
                for i in range(15):
                    x = cx - 21 + i * 3.0 + (seed % 3); ln = 14 + ((i * 7 + seed) % 13) + (5 if 3 < i < 11 else 0)
                    q = cv.cap(x, cyc + 8, x + ((i % 3) - 1) * 1.2, cyc + 8 + ln, 1.6, .8, L[1 + (i % 2)])
                    cv.lit[(cv.part == q) & ((cv.Y % 4) < 1.0)] -= .14
        cv.lit[(cv.part == t) & (cv.Y < gy - 21)] -= .26                                    # the crown's shade on the trunk
        leaf = np.argwhere(np.isin(cv.mat, list(L)) & (cv.lit > .6))
        if kind == 'blossom':
            for i in r.choice(len(leaf), 34, replace=False): cv.px(leaf[i][1], leaf[i][0], (255, 242, 248))
            for i in r.choice(len(leaf), 10, replace=False): cv.px(leaf[i][1], leaf[i][0], (255, 214, 120))
        if kind in ('autumn', 'maple', 'gold'):
            for i in r.choice(len(leaf), 16, replace=False): cv.px(leaf[i][1], leaf[i][0], (255, 226, 150) if kind != 'maple' else (255, 150, 110))
    elif kind in ('pine', 'snowpine'):
        bark = cv.m('#5a4030'); leaf = cv.m('#2f6a4a' if kind == 'pine' else '#3a6a5e'); deep = cv.m('#1f4a38' if kind == 'pine' else '#284e48'); snow = cv.m('#f0f6fc')
        trunk(cv, cx, gy, gy - 18, 3.6, 2.6, bark)
        for i in range(5):                              # five skirts of boughs, each a clean slope down to a ragged hem with a dark underside
            yy = gy - 9 - i * 13.0; ww = 21 - i * 3.6; nt = 4 - i // 2; top = yy - ww * 1.8                 # tall, so each skirt narrows no faster than the next one above it is wide
            hem = [(cx + ww - 2 * ww * j / (nt * 2), yy + (4.2 if j % 2 else -1.2) - abs(j - nt) * .15) for j in range(nt * 2 + 1)]
            if i > 0: cv.poly([(cx - ww * .92, yy + 1), (cx + ww * .92, yy + 1), (cx + ww * .7, yy + 4.5), (cx - ww * .7, yy + 4.5)], deep, lit=.3)      # the shade a skirt throws on the one below
            p = cv.poly([(cx - 1.2, top), (cx + 1.2, top)] + hem, leaf, grad=(.84, .36)); sel = cv.part == p
            cv.lit[sel & (cv.X < cx - 1 - (cv.Y - top) * .12)] += .13; cv.lit[sel & (cv.Y > yy - 4)] -= .2; cv.lit[sel & (cv.X > cx + ww * .45)] -= .1
            cv.lit[sel & (((cv.X * 2 + cv.Y * 3) % 7) < 1.3) & (cv.Y > top + 6)] -= .15
            if kind == 'snowpine':
                cv.repaint(sel & (cv.Y < top + 7 + np.abs(cv.X - cx) * .62 + ((cv.X * 3) % 4)), snow)
                for q in range(3): cv.repaint(sel & (np.abs(cv.X - (cx - ww * .55 + q * ww * .55)) < 1.3) & (cv.Y < yy - 1) & (cv.Y > yy - 8), snow)       # snow sliding off the hem
    elif kind == 'palm': w, h = 60, 78
    cv = Cv(w, h); gy = h - 3.5; cx = w / 2
    if kind in ('oak', 'darkoak', 'willow', 'autumn', 'blossom', 'maple', 'gold', 'acacia'):
        bark = cv.m({'oak': '#7a5636', 'darkoak': '#4e3a2c', 'willow': '#5a5038', 'autumn': '#6a4a36', 'blossom': '#6a4a4a', 'maple': '#5a3a30', 'gold': '#7a5a3a', 'acacia': '#8a6a48'}[kind])
        lc = {'oak': ('#5aa84a', '#3f8a40'), 'darkoak': ('#34784a', '#28583a'), 'willow': ('#78984e', '#587a40'), 'autumn': ('#eb9a3a', '#c8602a'), 'blossom': ('#f6b4cc', '#e080a8'), 'maple': ('#d8503a', '#a83024'), 'gold': ('#f0c840', '#d09a28'), 'acacia': ('#9aa858', '#788a44')}[kind]
        r = np.random.RandomState(seed + 9)
        if kind == 'acacia':                           # a flat crown on a forked trunk, wide as a roof
            t = trunk(cv, cx, gy, gy - 26, 4.4, 3.0, bark, -2)
            cv.cap(cx - 2, gy - 24, cx - 15, gy - 42, 2.6, 1.6, bark, part=t); cv.cap(cx - 1, gy - 24, cx + 13, gy - 44, 2.6, 1.6, bark, part=t); cv.cap(cx + 4, gy - 33, cx + 2, gy - 46, 1.8, 1.2, bark, part=t)
            L = canopy2(cv, cx, gy - 50, 25, 9.5, lc, seed + 3, 16); cv.ell(cx - 6, gy - 57, 13, 5.5, L[2]); cv.ell(cx + 9, gy - 56, 9, 4.5, L[1])
        else:
            tall = kind == 'darkoak'
            t = trunk(cv, cx, gy, gy - (34 if tall else 30), 5.4, 3.6, bark, (seed % 3 - 1) * 1.2)
            cv.cap(cx, gy - 24, cx - 11, gy - 37, 2.6, 1.6, bark, part=t); cv.cap(cx, gy - 26, cx + 11, gy - 38, 2.6, 1.6, bark, part=t)
            cyc = gy - (52 if tall else 50); L = canopy2(cv, cx, cyc, 21 if tall else 23, 21 if tall else 19, lc, seed + 3, 15)
            if kind == 'willow':                       # the crown spills: curtains of leaf to the grass
                for i in range(15):
                    x = cx - 21 + i * 3.0 + (seed % 3); ln = 14 + ((i * 7 + seed) % 13) + (5 if 3 < i < 11 else 0)
                    q = cv.cap(x, cyc + 8, x + ((i % 3) - 1) * 1.2, cyc + 8 + ln, 1.6, .8, L[1 + (i % 2)])
                    cv.lit[(cv.part == q) & ((cv.Y % 4) < 1.0)] -= .14
        cv.lit[(cv.part == t) & (cv.Y < gy - 21)] -= .26                                    # the crown's shade on the trunk
        leaf = np.argwhere(np.isin(cv.mat, list(L)) & (cv.lit > .6))
        if kind == 'blossom':
            for i in r.choice(len(leaf), 34, replace=False): cv.px(leaf[i][1], leaf[i][0], (255, 242, 248))
            for i in r.choice(len(leaf), 10, replace=False): cv.px(leaf[i][1], leaf[i][0], (255, 214, 120))
        if kind in ('autumn', 'maple', 'gold'):
            for i in r.choice(len(leaf), 16, replace=False): cv.px(leaf[i][1], leaf[i][0], (255, 226, 150) if kind != 'maple' else (255, 150, 110))
    elif kind in ('pine', 'snowpine'):
        bark = cv.m('#5a4030'); leaf = cv.m('#2f6a4a' if kind == 'pine' else '#3a6a5e'); deep = cv.m('#1f4a38' if kind == 'pine' else '#284e48'); snow = cv.m('#f0f6fc')
        trunk(cv, cx, gy, gy - 18, 3.6, 2.6, bark)
        for i in range(5):                              # five skirts of boughs, each with a ragged hem and a dark underside
            yy = gy - 9 - i * 13.5; ww = 20 - i * 3.3; nt = 7 - i
            hem = [(cx + ww - 2 * ww * j / (nt * 2), yy + (2.6 if j % 2 else -1.2) - abs(j - nt) * .25) for j in range(nt * 2 + 1)]
            cv.poly([(cx - ww * .96, yy + 1.5), (cx + ww * .96, yy + 1.5), (cx + ww * .5, yy + 5), (cx - ww * .5, yy + 5)], deep, lit=.3) if i < 4 else None
            p = cv.poly([(cx - 1.6, yy - 19), (cx + 1.6, yy - 19), (cx + ww * .5, yy - 8)] + hem + [(cx - ww * .5, yy - 8)], leaf, grad=(.82, .36)); sel = cv.part == p
            cv.lit[sel & (cv.X < cx - 1)] += .13; cv.lit[sel & (cv.Y > yy - 4)] -= .2
            cv.lit[sel & (((cv.X * 2 + cv.Y * 3) % 7) < 1.3) & (cv.Y > yy - 14)] -= .16; cv.lit[sel & (((cv.X * 3 - cv.Y * 2) % 9) < 1.0) & (cv.X < cx + 2)] += .1
            if kind == 'snowpine':
                cv.repaint(sel & (cv.Y < yy - 8 + np.abs(cv.X - cx) * .42 + ((cv.X * 3) % 4)), snow)
                for q in range(3): cv.repaint(sel & (np.abs(cv.X - (cx - ww * .6 + q * ww * .6)) < 1.2) & (cv.Y < yy - 1) & (cv.Y > yy - 9), snow)       # snow sliding off the hem
    elif kind == 'palm':
        bark = cv.m('#a8824e'); leaf = cv.m('#58a84a'); leaf2 = cv.m('#3f8a3a'); rib = cv.m('#9ac86a')
        p = None; x, y = cx - 6, gy - 1
        for i in range(10):                             # a trunk that leans out and straightens, ringed where old fronds fell
            nx, ny = x + (1.6 if i < 4 else .5), y - 5.4
            p = cv.cap(x, y, nx, ny, 3.6 - i * .17, 3.5 - i * .17, bark, part=p); x, y = nx, ny
        cv.cap(cx - 6, gy - 1.5, cx - 11, gy - .3, 2.2, 1.1, bark, part=p); cv.cap(cx - 5, gy - 1.5, cx, gy - .3, 2.2, 1.1, bark, part=p)
        cv.relit((cv.part == p) & ((cv.Y % 4) < 1.1), -.22); cv.lit[(cv.part == p) & (cv.Y < gy - 44)] -= .18
        for i, a in enumerate((-2.75, -.4, 3.45, -.05, -2.2, -.95, -1.57)):                       # fronds, back ones first: an arching rib with a comb of leaflets hanging from it
            ln = 25 if i < 4 else 21; m_ = leaf2 if i < 4 else leaf; q = None
            ex, ey = x + math.cos(a) * ln, y + math.sin(a) * ln * .55 + 10; mx, my = x + math.cos(a) * ln * .6, y + math.sin(a) * ln * .8 - 6
            prev = (x, y)
            for st_ in range(1, 9):
                u = st_ / 8.0; bx_ = (1 - u) ** 2 * x + 2 * u * (1 - u) * mx + u * u * ex; by_ = (1 - u) ** 2 * y + 2 * u * (1 - u) * my + u * u * ey
                q = cv.cap(prev[0], prev[1], bx_, by_, 1.5 - u * .6, 1.4 - u * .6, m_, part=q)
                ll = (7.5 if i < 4 else 6.5) * math.sin(min(1.0, u * 1.25) * math.pi) + 1.5
                cv.cap(bx_, by_, bx_ - math.cos(a) * 1.5, by_ + ll, 1.3, .5, m_, part=q)                                       # the leaflet hangs
                if abs(math.cos(a)) < .8: cv.cap(bx_, by_, bx_ + math.cos(a) * 2.5, by_ - ll * .35, 1.1, .5, m_, part=q)       # and its pair lifts on the upright fronds
                prev = (bx_, by_)
            cv.lit[(cv.part == q) & (((cv.X + cv.Y) % 3) < 1.0)] -= .1
        cv.ell(x - 2, y + 3, 2.4, 2.2, cv.m('#7a4a2a')); cv.ell(x + 3, y + 3.5, 2.2, 2.1, cv.m('#6a4026')); cv.ell(x + .5, y + 5, 2.0, 1.9, cv.m('#5a361e'))
    elif kind in ('dead', 'charred'):
        bark = cv.m('#6a5a4e' if kind == 'dead' else '#2e262a')
        t = cv.cap(cx, gy - 1, cx + 1, gy - 26, 3.6, 2.2, bark)
        for (x0, y0, x1, y1, r_) in ((cx, gy - 18, cx - 12, gy - 32, 1.8), (cx - 8, gy - 27, cx - 10, gy - 40, 1.2), (cx + 1, gy - 22, cx + 13, gy - 34, 1.8), (cx + 9, gy - 30, cx + 16, gy - 44, 1.1), (cx + 1, gy - 26, cx - 1, gy - 46, 1.6), (cx - 2, gy - 1.5, cx - 7, gy - .5, 2, 1.1)[:5]):
            cv.cap(x0, y0, x1, y1, r_, .7, bark, part=t)
        cv.cap(cx - 2, gy - 1.5, cx - 7, gy - .5, 2.0, 1.1, bark, part=t); cv.cap(cx + 2, gy - 1.5, cx + 7, gy - .5, 2.0, 1.1, bark, part=t)
        if kind == 'charred':
            for (x, y) in ((cx - 1, gy - 12), (cx + 1, gy - 20), (cx - 9, gy - 29), (cx + 10, gy - 31)): cv.px(x, y, rgb('#ff8a2a'), True)
    elif kind == 'shroomtree':
        st = cv.m('#e0d8c8'); cp = cv.m('#7a4ab8' if seed % 2 else '#3aa8a8'); sp_ = cv.m('#d8fff0')
        cp_ = cv.ell(cx + 1, gy - 40, 21, 15, cp); cv.mat[(cv.part == cp_) & (cv.Y > gy - 35)] = -1
        t = cv.cap(cx, gy - 1, cx + 1, gy - 34, 4.6, 3.2, st, part=cp_); cv.relit((cv.part == cp_) & (cv.mat == st) & ((cv.Y % 6) < 1), -.15)
        cv.ell(cx + 1, gy - 36, 20.4, 3.4, sp_, flat=.4, part=cp_)
        r = np.random.RandomState(seed + 4)
        for _ in range(8):
            a = r.uniform(-2.7, -.4); rr = r.uniform(.25, .85); x, y = cx + 1 + math.cos(a) * 21 * rr, gy - 40 + math.sin(a) * 15 * rr * .9; q = r.uniform(1.4, 2.8)
            cv.repaint((cv.part == cp_) & (((cv.X - x) ** 2 + ((cv.Y - y) * 1.3) ** 2) < q * q), sp_, only=cp)
    elif kind == 'crystaltree':
        bark = cv.m('#5a4a7a'); c1 = cv.m('#f08ad8'); c2 = cv.m('#8ae0f0')
        t = cv.cap(cx, gy - 1, cx, gy - 22, 3.6, 2.4, bark)
        cv.cap(cx - 2, gy - 1.5, cx - 6, gy - .5, 2.0, 1.1, bark, part=t); cv.cap(cx + 2, gy - 1.5, cx + 6, gy - .5, 2.0, 1.1, bark, part=t)
        for i, (ox, oy, hh, ww, ln) in enumerate(((-11, -24, 16, 4.5, -4), (10, -25, 18, 4.5, 4), (0, -27, 26, 6, 0), (-6, -30, 14, 3.5, -2), (6, -31, 13, 3.5, 2))):
            x, y = cx + ox, gy + oy
            cv.poly([(x - ww, y), (x - ww * .8 + ln, y - hh * .7), (x + ln, y - hh), (x + ww * .8 + ln, y - hh * .68), (x + ww, y), (x, y + 3)], c1 if i % 2 else c2, grad=(.98, .3))
    return cv.render()

def rock(kind, seed=0, w=30, h=24):
    """An outcrop, not a pebble: a tall block, a shoulder and a chip at its foot, cracked along the grain and settled into the ground."""
    cv = Cv(w, h); gy = h - 2.5; cx = w / 2
    col = {'red': '#b06a4e', 'cave': '#6a6470', 'stone': '#8a8a92', 'moss': '#7a8272', 'sand': '#c8a070', 'snow': '#9aa6b8', 'mud': '#6a5c4c', 'obsidian': '#3a3040', 'ash': '#5c5054', 'glim': '#7a6a9a', 'beach': '#a09a8c', 'ore': '#7a7078'}[kind]
    st = cv.m(col); r = np.random.RandomState(seed + 5)
    def facet(x, y, rx, ry, rot=.5):
        pts = [(x + math.cos(i * TAU / 7 + rot) * rx * (1 if i % 2 else .9), y + math.sin(i * TAU / 7 + rot) * ry * (1 if i % 2 else .88)) for i in range(7)]
        p = cv.poly(pts, st, grad=(.86, .34)); sel = cv.part == p
        cv.lit[sel & (cv.X - x < -rx * .3 - (cv.Y - y) * .3)] += .13; cv.lit[sel & (cv.X - x > rx * .45)] -= .15; cv.lit[sel & (cv.Y - y > ry * .55)] -= .1
        cv.mat[sel & (cv.Y > gy)] = -1; return p
    facet(cx - w * .2, gy - h * .24, w * .24, h * .28, .9); big = facet(cx + w * .08, gy - h * .36, w * .33, h * .43); facet(cx + w * .28, gy - h * .14, w * .16, h * .17, .2); facet(cx - w * .04, gy - h * .1, w * .13, h * .13, 1.4)
    x_, y_ = cx + w * .02, gy - h * .72                                       # a crack down the big block, along its grain
    for i in range(int(h * .5)):
        x_ += r.choice([0, 0, 1, -1]); y_ += 1
        if 0 <= int(y_) < h and cv.part[int(y_), int(x_)] == big: cv.lit[int(y_), int(x_)] -= .3
    cv.lit[(cv.mat == st) & (((cv.Y * 3 + cv.X) % 13) < 1.0)] -= .09                    # strata
    if kind == 'moss':
        ms = cv.m('#5e9a3a'); cv.repaint((cv.Y < gy - h * .5 + ((cv.X * 7) % 3) + np.abs(cv.X - cx) * .15), ms, only=st)
    if kind == 'snow':
        ms = cv.m('#f0f6fc'); cv.repaint((cv.Y < gy - h * .48 + ((cv.X * 5) % 3) + np.abs(cv.X - cx) * .12), ms, only=st)
    if kind in ('stone', 'moss', 'mud'):
        g = rgb('#5e9a3a') if kind != 'mud' else rgb('#6a7a3a')
        for x in (int(cx - w * .36), int(cx - w * .3), int(cx + w * .34)):                 # grass grown up against it
            if cv.mat[int(gy), x] >= 0 or cv.mat[int(gy), x + 1] >= 0 or cv.mat[int(gy), x - 1] >= 0: cv.px(x, gy, g); cv.px(x, gy - 1, g); cv.px(x + 1, gy, shade(g, -1))
    if kind == 'ore':
        for _ in range(9):
            x, y = int(cx + r.uniform(-8, 9)), int(gy - r.uniform(2, 13))
            if cv.mat[y, x] == st: cv.px(x, y, rgb('#f0b060')); cv.px(x + 1, y, rgb('#ffe0a0'))
    if kind in ('obsidian', 'glim'):
        for _ in range(5):
            x, y = int(cx + r.uniform(-7, 8)), int(gy - r.uniform(3, 13))
            if cv.mat[y, x] == st: cv.px(x, y, rgb('#c8a8f0') if kind == 'obsidian' else rgb('#f0c8ff'))
    return cv.render()

def bush(kind, seed=0, w=28, h=22):
    cv = Cv(w, h); gy = h - 2.5; cx = w / 2
    lc = {'green': ('#5aa84a', '#3f8a40'), 'berry': ('#54a04e', '#3c7e40'), 'dark': ('#34784a', '#28583a'), 'dry': ('#b89c62', '#8a7446'), 'frost': ('#b8d6e4', '#88b0c8'), 'swamp': ('#6a8a44', '#4a6a34'), 'sea': ('#56aa88', '#3a8468')}[kind]
    L = canopy2(cv, cx, gy - h * .38, w * .4, h * .36, lc, seed, 8)
    cv.mat[cv.Y > gy] = -1
    for x in (int(cx - 3), int(cx + 2)): cv.px(x, gy, cv.ramps[cv.m('#5a4030')][1])                 # a glimpse of stem at the foot
    if kind == 'berry':
        r = np.random.RandomState(seed + 2)
        for _ in range(7):
            x, y = int(cx + r.uniform(-8, 8)), int(gy - r.uniform(3, 12))
            if cv.mat[y, x] >= 0 and cv.mat[y, x + 1] >= 0: cv.px(x, y, rgb('#e83a5a')); cv.px(x + 1, y, rgb('#b02a48')); cv.px(x, y - 1, rgb('#ff9ab0'))
    return cv.render()

def poi(kind):
    if kind == 'crate':
        cv = Cv(16, 16); w = cv.m('#a8824e'); d = cv.m('#6a4a2e'); p = cv.rect(2, 3, 14, 14, d, .5); cv.rect(3, 4, 13, 13, w, .68, part=p); cv.relit((cv.part == p) & (cv.mat == w) & ((cv.Y % 3) < 1), -.18); cv.cap(3.5, 4.5, 12.5, 12.5, .6, .6, d, flat=.5, part=p); return cv.render()
    if kind == 'urn':
        cv = Cv(14, 18); c = cv.m('#b8704a'); p = cv.ell(7, 11, 4.8, 5.2, c); cv.rect(5, 3, 9, 6.5, c, .7, part=p); cv.rect(4, 2, 10, 4, c, .9, part=p); cv.relit((cv.part == p) & (abs(cv.Y - 10) < .6), -.25); return cv.render()
    if kind in ('chest', 'chest_open'):
        cv = Cv(20, 18); w = cv.m('#8a5a2a'); g = cv.m('#e8b230'); dk = cv.m('#3a2418')
        p = cv.rect(2, 8, 18, 16, w, .6); cv.relit((cv.part == p) & ((cv.X % 4) < 1), -.18)
        if kind == 'chest':
            l = cv.ell(10, 8.5, 8, 5, w, part=p); cv.mat[(cv.part == p) & (cv.Y < 3.5)] = -1; cv.rect(2, 8, 18, 9.5, g, .8, part=p); cv.rect(8.5, 7, 11.5, 12, g, .9, part=p); cv.px(10, 10, (60, 40, 20))
        else:
            cv.rect(3, 6, 17, 9, dk, .3, part=p); cv.poly([(2, 6), (4, 1.5), (16, 1.5), (18, 6)], w, grad=(.9, .55), part=p); cv.rect(2, 8.5, 18, 10, g, .8, part=p)
            for (x, y) in ((6, 7), (9, 6), (12, 7), (14, 6)): cv.px(x, y, rgb('#ffe9a8'), True)
        for x in (2, 16.5): cv.rect(x, 8, x + 1.5, 16, g, .7, part=p)
        return cv.render()
    if kind == 'torch':
        cv = Cv(10, 22); w = cv.m('#6a4a2e'); f = cv.m('#ff8a2a'); p = cv.rect(4, 8, 6, 20, w, .6); cv.ell(5, 6, 2.6, 3.4, f, part=p); cv.ell(5, 6.8, 1.3, 1.8, cv.m('#ffe9a8'), flat=.98, part=p); cv.rect(3, 8, 7, 10, cv.m('#4a4a52'), .7, part=p); return cv.render()
    if kind == 'stairs':
        cv = Cv(32, 30); st = cv.m('#8a8478'); dk = cv.m('#1e1a24'); p = cv.rect(3, 4, 29, 27, st, .6)
        for i in range(5): cv.rect(6, 7 + i * 4, 26, 11 + i * 4, dk if i == 0 else st, .25 + i * .14, part=p)
        cv.rect(6, 7, 26, 9, dk, .2, part=p); return cv.render()
    if kind == 'cave_mouth':
        cv = Cv(56, 44); st = cv.m('#6a6470'); dk = cv.m('#141018'); gy = 41.5
        pts = [(3, gy), (5, 22), (12, 9), (24, 3), (36, 4), (47, 11), (52, 24), (53, gy)]
        p = cv.poly(pts, st, grad=(.9, .38)); cv.lit[(cv.part == p) & (cv.X < 16)] += .1; cv.lit[(cv.part == p) & (cv.X > 42)] -= .12
        q = cv.ell(28, 30, 13, 15, dk, flat=.2, part=p); cv.mat[(cv.part == p) & (cv.Y > gy)] = -1; cv.rect(15, 30, 41, gy, dk, .2, part=p)
        cv.relit((cv.part == p) & (cv.mat == st) & (((cv.X * 2 + cv.Y * 3) % 11) < 1), -.2); return cv.render()
    if kind in ('dungeon_gate', 'boss_door'):
        cv = Cv(48, 50); st = cv.m('#8a8696' if kind == 'dungeon_gate' else '#5a4a6a'); dk = cv.m('#141018'); g = cv.m('#e8b230'); gy = 47.5
        p = cv.rect(4, 12, 44, gy, st, .62); cv.poly([(2, 13), (24, 2), (46, 13)], st, grad=(.92, .6), part=p)
        cv.relit((cv.part == p) & ((cv.Y % 6) < 1), -.18); cv.relit((cv.part == p) & (((cv.X + (cv.Y // 6 % 2) * 5) % 10) < 1), -.18)
        cv.rect(15, 24, 33, gy, dk, .2, part=p); cv.ell(24, 24, 9, 8, dk, flat=.2, part=p)
        for x in (8, 37): cv.rect(x, 16, x + 3, gy, st, .85, part=p)
        cv.ell(24, 9.5, 2.6, 2.6, g, part=p)
        if kind == 'boss_door': cv.rect(15, 24, 33, gy, cv.m('#3a2a4a'), .5, part=p); cv.rect(23.4, 20, 24.6, gy, dk, .2, part=p); cv.ell(21, 34, 1.3, 1.3, g, part=p); cv.ell(27, 34, 1.3, 1.3, g, part=p)
        return cv.render()
    if kind in ('statue', 'hero_statue'):
        cv = Cv(24, 40); st = cv.m('#9a9aa2' if kind == 'statue' else '#c8b070'); gy = 37.5
        p = cv.rect(4, 30, 20, gy, st, .55); cv.rect(6, 27, 18, 30, st, .8, part=p)
        cv.ell(12, 21, 4.2, 6.5, st, part=p); cv.ell(12, 12, 4, 3.8, st, part=p); cv.cap(9, 19, 5, 13, 1.4, 1.1, st, part=p); cv.cap(5, 13, 5, 4, .7, .7, st, part=p)
        cv.poly([(8, 16), (16, 16), (18, 28), (6, 28)], st, grad=(.75, .4), part=p)
        if kind == 'statue': cv.repaint((cv.part == p) & (cv.Y > 31 + ((cv.X * 3) % 3)), cv.m('#6a8a4a'))
        return cv.render()
    if kind == 'den':
        cv = Cv(48, 30); st = cv.m('#6a5c4c'); b = cv.m('#efe6d0'); dk = cv.m('#1e1a20'); gy = 27.5
        p = cv.ell(24, 20, 20, 9, st); cv.mat[(cv.part == p) & (cv.Y > gy)] = -1; cv.ell(24, 20, 13, 5.5, dk, flat=.2, part=p)
        for (x0, y0, x1, y1) in ((6, 22, 12, 8), (40, 22, 35, 7), (16, 15, 19, 5), (31, 15, 29, 6)): cv.cap(x0, y0, x1, y1, 1.6, .7, b, part=p)
        return cv.render()
    if kind == 'spring':
        cv = Cv(34, 22); st = cv.m('#8a8a92'); w = cv.m('#6ae0d0'); p = cv.ell(17, 12, 14.5, 8, st); cv.ell(17, 11.5, 11, 5.4, w, flat=.7, part=p); cv.ell(15, 10.5, 5, 2, w, flat=.98, part=p)
        cv.px(22, 12, (255, 255, 255), True); cv.px(12, 13, (255, 255, 255), True); return cv.render()
    if kind == 'well':
        cv = Cv(26, 32); st = cv.m('#9a9aa2'); w = cv.m('#7a5636'); rf = cv.m('#b0503a'); gy = 29.5
        p = cv.rect(4, 18, 22, gy, st, .62); cv.relit((cv.part == p) & ((cv.Y % 4) < 1), -.18); cv.ell(13, 18, 9, 3, cv.m('#2a4a6a'), flat=.5, part=p)
        for x in (4, 20): cv.rect(x, 6, x + 2, 19, w, .6, part=p)
        cv.poly([(1, 8), (13, 1.5), (25, 8)], rf, grad=(.9, .5), part=p); cv.cap(13, 8, 13, 14, .5, .5, w, flat=.4, part=p); return cv.render()
    if kind == 'lamp':
        cv = Cv(12, 30); ir = cv.m('#3a3a44'); gl = cv.m('#ffd884'); p = cv.rect(5, 9, 7, 27.5, ir, .6); cv.rect(3, 26, 9, 27.5, ir, .5, part=p)
        cv.rect(3, 3, 9, 9, ir, .5, part=p); cv.rect(4, 4, 8, 8, gl, .9, part=p); cv.poly([(2, 3.5), (6, .8), (10, 3.5)], ir, .7, part=p); return cv.render()
    if kind == 'bench':
        cv = Cv(26, 16); w = cv.m('#a8824e'); p = cv.rect(2, 8, 24, 10.5, w, .78); cv.rect(2, 3, 24, 6.5, w, .6, part=p)
        for x in (3, 21): cv.rect(x, 3, x + 2, 13.5, cv.m('#6a4a2e'), .55, part=p)
        return cv.render()
    if kind == 'fountain':
        cv = Cv(44, 40); st = cv.m('#a8a8b0'); w = cv.m('#5ab0e0'); gy = 37.5
        p = cv.ell(22, 28, 19, 9.5, st); cv.ell(22, 27, 15.5, 6.6, w, flat=.7, part=p); cv.cap(22, 28, 22, 13, 2.4, 1.8, st, part=p); cv.ell(22, 13, 7, 2.8, st, part=p); cv.ell(22, 12.4, 5, 1.6, w, flat=.8, part=p)
        cv.cap(22, 11, 22, 5, 1.0, .6, w, flat=.95, part=p)
        for (x, y) in ((16, 17), (28, 17), (14, 22), (30, 22)): cv.px(x, y, (220, 244, 255))
        return cv.render()
    if kind == 'fence':
        cv = Cv(16, 16); wd = cv.m('#a8824e'); p = cv.rect(0, 6, 16, 8, wd, .8); cv.rect(0, 10, 16, 12, wd, .62, part=p); cv.rect(6.5, 2, 9.5, 14.5, wd, .6, part=p); cv.rect(6.5, 2, 9.5, 3.5, wd, .9, part=p); return cv.render()
    if kind == 'dummy':
        cv = Cv(20, 30); wd = cv.m('#7a5636'); st = cv.m('#e0c070'); gy = 27.5
        p = cv.rect(9, 12, 11, gy, wd, .55); cv.rect(5, gy - 2, 15, gy, wd, .5, part=p); cv.ell(10, 15, 5, 6, st, part=p); cv.ell(10, 6.5, 3.6, 3.4, st, part=p); cv.cap(3, 13, 17, 13, 1.2, 1.2, wd, part=p)
        cv.relit((cv.part == p) & (cv.mat == st) & ((cv.Y % 3) < 1), -.18); cv.px(9, 6, (40, 28, 40)); cv.px(11, 6, (40, 28, 40)); return cv.render()
    if kind == 'flowerbed':
        cv = Cv(30, 16); so = cv.m('#6e4c34'); st = cv.m('#9a9aa2'); gr = cv.m('#4f9a44'); p = cv.rect(1, 6, 29, 13.5, st, .6); cv.rect(2.5, 7, 27.5, 12, so, .45, part=p)
        for i, col in enumerate(('#e85a6a', '#f4d040', '#f6f2ea', '#6a8ae8', '#f08ad8', '#e85a6a', '#f4d040')):
            x = 5 + i * 3.4; cv.cap(x, 10, x, 5.5, .6, .6, gr, flat=.5, part=p); cv.ell(x, 4.6, 1.7, 1.6, cv.m(col), part=p)
        return cv.render()

def small(kind, seed=0):
    if kind.startswith('flower_'):
        cv = Cv(12, 12); st = cv.m('#4a8a3e'); pc = {'flower_r': '#e85a6a', 'flower_y': '#f4d040', 'flower_w': '#f6f2ea', 'flower_b': '#6a8ae8', 'flower_glow': '#8af0f0'}[kind]
        for (x, hh) in ((3.5, 5), (7.5, 7)):
            p = cv.cap(x, 10, x, 10 - hh, .6, .6, st, flat=.5); pm = cv.m(pc); cv.ell(x, 10 - hh, 1.9, 1.7, pm, part=p); cv.px(x, 10 - hh, rgb('#fff3b0'), kind == 'flower_glow')
        return cv.render()
    if kind in ('grass', 'drygrass', 'reeds', 'seagrass', 'frostgrass'):
        cv = Cv(16, 18 if kind == 'reeds' else 14); gy = cv.h - 2
        col = {'grass': '#5aa048', 'drygrass': '#c0a058', 'reeds': '#7a8a48', 'seagrass': '#6aa878', 'frostgrass': '#b8d0de'}[kind]; g = cv.m(col); g2 = cv.m(shade(rgb(col), -1))
        r = np.random.RandomState(seed); p = None
        for i in range(7):
            x = 3 + i * 1.7; hh = r.uniform(5, 9) if kind != 'reeds' else r.uniform(9, 14); ln = r.uniform(-2.5, 2.5)
            p = cv.cap(x, gy, x + ln, gy - hh, 1.0, .5, g if i % 2 else g2, part=p)
            if kind == 'reeds' and i % 3 == 0: cv.cap(x + ln, gy - hh, x + ln, gy - hh + 3, 1.2, 1.1, cv.m('#6a4a2e'), part=p)
        return cv.render()
    if kind == 'stump':
        cv = Cv(18, 14); b = cv.m('#7a5636'); t = cv.m('#d8b98a')
        p = cv.cap(9, 11, 9, 6, 6, 5.6, b); cv.mat[(cv.part == p) & (cv.Y < 5.5)] = -1
        cv.ell(9, 5.8, 5.6, 2.4, t, flat=.78, part=p); cv.ell(9, 5.8, 3, 1.2, t, flat=.5, part=p); cv.mat[cv.Y > 12] = -1
        return cv.render()
    if kind in ('mushrooms', 'glowshrooms'):
        cv = Cv(16, 14); st = cv.m('#f2e3c6'); cp = cv.m('#c0453a' if kind == 'mushrooms' else '#6ad8e8')
        for (x, y, r_) in ((5, 11, 3.4), (11, 12, 2.6), (8.5, 12, 1.8)):
            p = cv.cap(x, y, x, y - r_ * .9, r_ * .36, r_ * .36, st); q = cv.ell(x, y - r_ * 1.2, r_, r_ * .8, cp, part=p); cv.mat[(cv.part == p) & (cv.mat == cp) & (cv.Y > y - r_ * .95)] = -1
            cv.px(x - 1, y - r_ * 1.5, rgb('#fff4dc'), kind == 'glowshrooms')
        return cv.render()
    if kind == 'cactus':
        cv = Cv(18, 28); g = cv.m('#5a9a4a'); gy = 25.5
        p = cv.cap(9, gy, 9, 6, 3.4, 3.2, g); q = cv.cap(9, 15, 3.5, 15, 1.9, 1.9, g, part=p); cv.cap(3.5, 15, 3.5, 9, 1.9, 1.7, g, part=p)
        cv.cap(9, 18, 14.5, 18, 1.9, 1.9, g, part=p); cv.cap(14.5, 18, 14.5, 11, 1.9, 1.7, g, part=p)
        cv.relit((cv.part == p) & ((cv.X % 3) < 1), -.2); cv.ell(9.5, 3.6, 2.2, 1.8, cv.m('#e86a8a'), part=p); return cv.render()
    if kind == 'bones':
        cv = Cv(20, 12); b = cv.m('#efe6d0')
        p = cv.cap(3, 9, 16, 8, 1.2, 1.2, b)
        for i in range(4): cv.cap(5 + i * 3.2, 9, 6 + i * 3.2, 3.5, .9, .6, b, part=p)
        cv.ell(17, 7.5, 2.4, 2.2, b, part=p); return cv.render()
    if kind == 'standing_stone':
        cv = Cv(18, 34); st = cv.m('#7a8290'); ms = cv.m('#8a9a5a')
        p = cv.poly([(4, 31.5), (3, 10), (6, 3), (12, 2), (15, 9), (14.5, 31.5)], st, grad=(.9, .4)); cv.lit[(cv.part == p) & (cv.X < 7)] += .12
        cv.repaint((cv.part == p) & (cv.Y > 24 + ((cv.X * 3) % 4)), ms); cv.relit((cv.part == p) & (abs(cv.Y - 14) < .6) & (cv.X > 5) & (cv.X < 13), -.25); return cv.render()
    if kind == 'pumpkin':
        cv = Cv(14, 12); o = cv.m('#e88a2a'); p = cv.ell(7, 7, 5.2, 3.8, o); cv.relit((cv.part == p) & ((cv.X % 3) < 1), -.18); cv.cap(7, 3.5, 8, 1.5, .8, .6, cv.m('#4f8a38'), part=p); return cv.render()
    if kind == 'skull':
        cv = Cv(14, 12); b = cv.m('#efe6d0'); p = cv.ell(7, 6, 4.6, 4, b); cv.rect(4.5, 8, 9.5, 10.5, b, .5, part=p); cv.px(5, 6, (40, 28, 40)); cv.px(8, 6, (40, 28, 40)); cv.px(6, 9, (40, 28, 40)); cv.px(8, 9, (40, 28, 40)); return cv.render()
    if kind in ('crate', 'urn', 'chest', 'chest_open', 'torch', 'stairs', 'cave_mouth', 'dungeon_gate', 'statue', 'den', 'spring', 'well', 'lamp', 'bench', 'fountain', 'flowerbed', 'hero_statue', 'boss_door', 'fence', 'dummy'):
        return poi(kind)
    if kind in ('crystal_p', 'crystal_c'):
        cv = Cv(22, 26); c1 = cv.m('#f08ad8' if kind == 'crystal_p' else '#8ae0f0'); gy = 23.5
        for (x, hh, ww, ln) in ((6, 12, 3.2, -2), (15.5, 14, 3.4, 2.5), (11, 20, 4.4, 0)):
            cv.poly([(x - ww, gy), (x - ww * .85 + ln, gy - hh * .72), (x + ln, gy - hh), (x + ww * .85 + ln, gy - hh * .7), (x + ww, gy), (x, gy + 1.5)], c1, grad=(1.0, .28))
        cv.px(10, 8, (255, 255, 255), True); cv.px(11, 7, (255, 255, 255), True); return cv.render()
    if kind == 'icespike':
        cv = Cv(18, 26); c1 = cv.m('#b8e4f6'); gy = 23.5
        for (x, hh, ww, ln) in ((5, 10, 2.8, -1), (13, 13, 3.0, 1.5), (9, 20, 3.8, 0)):
            cv.poly([(x - ww, gy), (x + ln - .8, gy - hh), (x + ln + .8, gy - hh), (x + ww, gy), (x, gy + 1.5)], c1, grad=(1.0, .34))
        return cv.render()
    if kind == 'vent':
        cv = Cv(18, 12); st = cv.m('#3a3038'); lv = cv.m('#ff8a2a')
        p = cv.ell(9, 7.5, 7.5, 3.6, st); cv.ell(9, 7, 4.6, 1.9, lv, flat=.75, part=p); cv.ell(9, 7, 2.4, .9, lv, flat=.99, part=p); return cv.render()
    if kind == 'driftwood':
        cv = Cv(24, 12); b = cv.m('#a89478')
        p = cv.cap(3, 9, 20, 7, 2.0, 1.5, b); cv.cap(12, 8, 16, 3, 1.1, .6, b, part=p); cv.cap(7, 8.5, 5, 4.5, 1.0, .6, b, part=p); return cv.render()
    if kind == 'shell':
        cv = Cv(10, 9); s_ = cv.m('#f6c8c0'); p = cv.ell(5, 5, 3.4, 2.8, s_); cv.relit((cv.part == p) & ((cv.X % 2) < 1), -.2); return cv.render()
    if kind == 'lily':
        cv = Cv(14, 10); g = cv.m('#4a8a4a'); p = cv.ell(7, 6, 5.4, 2.8, g, flat=.62); cv.mat[(cv.part == p) & (cv.X > 8) & (abs(cv.Y - 5.4) < .6)] = -1
        cv.ell(5, 4.6, 1.5, 1.2, cv.m('#f6a8c8'), part=p); return cv.render()
    if kind == 'fern':
        cv = Cv(18, 14); g = cv.m('#3f8a4a'); p = None
        for a in (-2.7, -2.1, -1.57, -1.0, -.45):
            p = cv.cap(9, 12, 9 + math.cos(a) * 8, 12 + math.sin(a) * 9, 1.5, .5, g, part=p)
        return cv.render()

for i, k in enumerate(('oak', 'darkoak', 'willow', 'autumn', 'blossom', 'pine', 'snowpine', 'palm', 'dead', 'charred', 'crystaltree', 'maple', 'gold', 'acacia', 'shroomtree')):
    for v in range(2 if k in ('oak', 'darkoak', 'pine', 'snowpine', 'shroomtree', 'maple') else 1):
        reg(f'tree_{k}{v}', tree(k, v * 7 + i), solid=1, harvest='wood', hp=4, sway=k not in ('dead', 'charred', 'crystaltree', 'shroomtree'), glow=k in ('crystaltree', 'shroomtree'))
PROPS['tree_crystaltree0']['harvest'] = 'crystal'
for k in ('stone', 'moss', 'sand', 'snow', 'mud', 'obsidian', 'ash', 'glim', 'beach', 'red', 'cave'):
    reg(f'rock_{k}', rock(k, 3), solid=1, harvest='stone', hp=4)
reg('rock_ore', rock('ore', 5), solid=1, harvest='ore', hp=5)
for k in ('green', 'berry', 'dark', 'dry', 'frost', 'swamp', 'sea'):
    reg(f'bush_{k}', bush(k, 2), solid=0, harvest='berries' if k == 'berry' else 'fiber', hp=2, sway=True)
for k in ('flower_r', 'flower_y', 'flower_w', 'flower_b', 'flower_glow', 'shell', 'lily', 'bones', 'vent', 'driftwood', 'fern', 'mushrooms', 'glowshrooms'):
    reg(k, small(k), glow=k in ('flower_glow', 'vent', 'glowshrooms'))
for k in ('grass', 'drygrass', 'reeds', 'seagrass', 'frostgrass'): reg(k, small(k, 3), harvest='fiber', hp=1, sway=True)
for k in ('standing_stone',): reg(k, small(k), solid=1, harvest='stone', hp=6)
for k in ('pumpkin', 'skull'): reg(k, small(k), harvest='berries' if k == 'pumpkin' else None, hp=1)
for k in ('crate', 'urn'): reg(k, small(k), solid=1, harvest='loot', hp=1)
for k in ('chest', 'chest_open', 'torch', 'stairs', 'cave_mouth', 'dungeon_gate', 'boss_door', 'statue', 'hero_statue', 'den', 'spring', 'well', 'lamp', 'bench', 'fountain', 'flowerbed', 'fence', 'dummy'): reg(k, small(k), glow=k in ('torch', 'spring', 'lamp'))
reg('stump', small('stump')); reg('cactus', small('cactus'), solid=1, harvest='fiber', hp=3)
reg('crystal_p', small('crystal_p'), solid=1, harvest='crystal', hp=5, glow=True); reg('crystal_c', small('crystal_c'), solid=1, harvest='crystal', hp=5, glow=True)
reg('icespike', small('icespike'), solid=1, harvest='stone', hp=4)

import gen_landmarks
for _n, _d in gen_landmarks.L.items(): PROPS[_n] = dict(_d)
for _n, _d in gen_dungeons.props().items(): PROPS[_n] = dict(_d)
# pack atlas
names = sorted(PROPS, key=lambda n: -PROPS[n]['img'].height)
W = 512; x = y = rowh = 0; meta = {}
for n in names:
    im = PROPS[n]['img']
    if x + im.width > W: x = 0; y += rowh; rowh = 0
    meta[n] = dict(x=x, y=y, w=im.width, h=im.height, solid=PROPS[n]['solid'], harvest=PROPS[n]['harvest'], hp=PROPS[n]['hp'], sway=PROPS[n]['sway'], glow=PROPS[n]['glow'], foot=PROPS[n].get('foot'))
    x += im.width; rowh = max(rowh, im.height)
atlas = Image.new('RGBA', (W, y + rowh), (0, 0, 0, 0))
for n in names: atlas.paste(PROPS[n]['img'], (meta[n]['x'], meta[n]['y']))
atlas.save(f'{OUT}/props.png'); json.dump(meta, open('../data/props.json', 'w'), indent=0)
bad = [n for n in names if components(PROPS[n]['img']) != 1]
print('props', len(names), atlas.size, 'multi-piece:', bad)

