"""The rock and the floors of every layer of the dig, a set for each of the old zones' themes (test 1 to 3 had one layer: art500_dig.py, whose pictures are the first set).
    python3 art510_layers.py            writes assets/dig/<zone>_tops.png, _faces.png, _floors.png and laid.png (the floors you lay yourself, the same everywhere)
    python3 art510_layers.py look       the same, and a sheet of them all in /tmp/dg0/layers.png
tops: eight squares of 256 side by side, faces: eight strips of 128 x 40 one under another, both in DigGen's order of what a tile is made of:
    0 nothing, 1 soft ground, 2 stone, 3 what an axe cuts, 4 hard rock, 5 bedrock, 6 old brick, 7 the layer's own (loose sand, coral, black ice ...)
floors: seven squares: earth, stone, what grows, path, the layer's own, old brick, one more. The old brick is the floor of the lords' halls: keep it darker and duller than the lord who stands on it.
Whatever the game already had of a theme (assets/world/ground.png, wall_faces.png) is used here, and what was missing is painted after it.
"""
import sys, os
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from art500_dig import *
import art500_dig as D0
W_F = Image.open(ROOT + '/assets/world/wall_faces.png').convert('RGB'); F_ROW = json.load(open(ROOT + '/data/wall_faces.json'))['order']
def strip(n): i = F_ROW.index(n); return np.asarray(W_F.crop((0, i * 40, 128, i * 40 + 40))).astype(float).copy()
def lum(a): return a[..., 0] * .30 + a[..., 1] * .55 + a[..., 2] * .15
def mix_ramp(a, b, k): x, y = R(a), R(b); n = max(len(x), len(y)); i = np.linspace(0, len(x) - 1, n); j = np.linspace(0, len(y) - 1, n); s = lambda r, q: np.stack([np.interp(q, range(len(r)), r[:, c]) for c in range(3)], 1); return s(x, i) * (1 - k) + s(y, j) * k
def rr(n): return R(n) if isinstance(n, str) else np.array(n, float)
def retone(a, rn, lo=0, hi=None, keep=None, flat=.55):
    """The same picture in other colors: its darkest color becomes the ramp's step lo, its lightest hi. keep: which pixels stay as they are (moss, bones, embers). flat: 1 goes by how light a color is, 0 by how many are darker."""
    a = np.asarray(a, float); r = rr(rn); hi = len(r) - 1 if hi is None else hi; L = lum(a); m = np.zeros(L.shape, bool) if keep is None else keep(a); v = L[~m]; order = np.sort(v); q = np.searchsorted(order, L) / float(len(order)); lin = (L - v.min()) / max(1., v.max() - v.min()); s = lo + (hi - lo) * np.clip(lin * flat + q * (1 - flat), 0, 1); out = r[np.clip(np.round(s).astype(int), 0, len(r) - 1)]; out[m] = a[m]; return out
hot = lambda a: a[..., 0] > a[..., 2] + 60
greenish = lambda a: (a[..., 1] > a[..., 0] * 1.12) & (a[..., 1] > a[..., 2] * 1.05)
def clod(rn, seed=5, n=330, peb='stone_warm', npeb=40, mid=3.0, hair=None):
    r = rr(rn); own, edge, dx, dy = clods(seed, n, 1.0, 1.15); tone = np.random.RandomState(seed + 3).choice([-.5, 0, 0, .45], n)[own]; big = noise(seed + 9, 64, 2); s = mid + tone + (big - .5) * 1.6; lit = (-dx - dy * 1.3)
    s += np.where((lit > 4.2) & (edge > 1.6), .9, 0) - np.where((lit < -5.0) & (edge > 1.6), .8, 0); s = np.where(edge < 1.5, mid - 2.0 + (big > .55) * .5, s); a = paint(s, r); speck(a, seed + 31, npeb, pebble(peb))
    if hair:
        c = R(hair)
        def h(a, x, y, rs):
            q = rs.rand() * 6.28
            for k in range(rs.randint(5, 13)): put(a, int(x), int(y), c[2]); q += rs.uniform(-.5, .5); x += math.cos(q); y += math.sin(q)
        speck(a, seed + 37, 26, h)
    return a
def dust(a, rn, seed, n, k=(2, 3)):
    """Small bright things lying about: leaves, shells, sparks, glowing dots."""
    r = rr(rn)
    def d(a, x, y, rs):
        c = r[rs.randint(k[0], k[1] + 1)]; put(a, x, y, c); put(a, x + 1, y, c * .86)
        if rs.rand() < .5: put(a, x, y + 1, c * .62)
    speck(a, seed, n, d); return a
def patch(a, rn, seed, cut=.58, cell=40, steps=(2, 4), line=True):
    """Moss, frost or moss-like growth lying over a picture in patches, with an uneven edge."""
    r = rr(rn); b = noise(seed, cell, 3); f = noise(seed + 2, 12, 2); m = b + (f - .5) * .16 > cut; s = steps[0] + (f > .5) * 1 + (f > .72) * 1; s = np.clip(s, 0, steps[1]); out = a.copy(); out[m] = r[np.clip(s.astype(int), 0, len(r) - 1)][m]
    if line: e = m & ~np.roll(m, -1, 0); out[e] = r[max(0, steps[0] - 2)]
    return out
def veins(a, rn, seed, w=.035, lo=1, hi=3):
    """Thin bright seams through a rock: where two of three waves meet."""
    r = rr(rn); n = np.abs(noise(seed, 64, 3) - .5); g = noise(seed + 5, 20, 2); m = n < w * (.4 + g); out = a.copy(); out[m] = r[np.clip(np.round(lo + (1 - n / w) * (hi - lo)).astype(int), 0, len(r) - 1)][m]; return out
def ground(rn, seed, tuft=None, peb='stone_warm', npeb=30, mid=3.4, wide=2.4, crumb=140, tufts=0):
    r = rr(rn); b = noise(seed, 64, 3); f = noise(seed + 2, 16, 2); s = mid + (b - .5) * wide + (f > .66) * .5 - (f < .3) * .55; a = paint(s, r); speck(a, seed + 4, npeb, pebble(peb))
    def cr(a, x, y, rs): put(a, x, y, r[max(0, int(mid) - 1)]); put(a, x + 1, y, r[max(0, int(mid) - 1)]); put(a, x, y - 1, r[min(len(r) - 1, int(mid) + 2)])
    speck(a, seed + 6, crumb, cr)
    if tuft:
        t = rr(tuft)
        def tf(a, x, y, rs):
            for k in range(3): put(a, x + k * 2, y, t[1]); put(a, x + k * 2, y - 1, t[min(len(t) - 1, 3)]); put(a, x + k * 2 + (k - 1), y - 2, t[min(len(t) - 1, 4)])
        speck(a, seed + 8, tufts or 200, tf)
    return a
def crackle(rn, seed, mid=3.0, n=150, dark=1.0, glow=None):
    """Ground dried or cooled into plates."""
    r = rr(rn); own, edge, dx, dy = clods(seed, n, 1.0, 1.1, 3); tone = np.random.RandomState(seed).choice([-.4, 0, .4], n)[own]; big = noise(seed + 1, 64, 2); s = mid + tone + (big - .5) * 1.2; a = paint(s, r); e = edge < 1.2; a[e] = r[max(0, int(mid - dark - 1))]; l = (edge >= 1.2) & (edge < 2.2) & (-dx - dy > 2); a[l] = r[min(len(r) - 1, int(mid + 1))]
    if glow: g = R(glow); h = noise(seed + 7, 48, 2); m = e & (h > .5); a[m] = g[1]; m = e & (h > .60); a[m] = g[2]; m = e & (h > .70); a[m] = g[min(3, len(g) - 1)]
    return a
def ripples(rn, seed, mid=3.6):
    """Blown sand: long soft waves."""
    r = rr(rn); y, x = np.mgrid[0:S, 0:S]; w = noise(seed, 64, 3); u = (y + 14 * np.sin(x / S * 2 * np.pi * 3 + w * 6) + w * 30) / S * 22; b = u - np.floor(u); s = mid + np.where(b < .18, -1.0, np.where(b < .36, .9, 0)) + (noise(seed + 1, 24, 2) - .5) * 1.2; a = paint(s, r); speck(a, seed + 5, 90, lambda a, x, y, rs: put(a, x, y, r[1])); return a
def slope(rn, seed):
    """The front of loose sand: it runs down in thin streams and lies thicker at the foot."""
    r = rr(rn); rs = np.random.RandomState(seed); a = np.zeros((40, 128, 3)); h = np.interp(np.arange(128), np.arange(0, 129, 8), np.append(rs.uniform(-1.2, 1.2, 16), 0)); k = rs.rand(128)
    for y in range(40):
        for x in range(128): s = 4.4 - y * .055 + h[x] * .4 + (.8 if k[(x + y // 9) % 128] > .82 else (-.8 if k[(x + y // 7) % 128] < .16 else 0)) + (1.0 if y < 3 else 0) - (1.4 if y > 36 else 0); a[y, x] = r[int(max(0, min(len(r) - 1, round(s))))]
    return a
def frozen(rn, seed, mid=3):
    r = rr(rn); b = noise(seed, 64, 2); a = paint(mid + (b - .5) * 2.0, r); rs = np.random.RandomState(seed)
    for k in range(26):
        x, y = rs.randint(S), rs.randint(S); q = rs.uniform(-.6, .6)
        for i in range(rs.randint(8, 30)): put(a, int(x + math.cos(q) * i), int(y + math.sin(q) * i), r[min(len(r) - 1, mid + 2)])
    for k in range(12):
        x, y = rs.randint(S), rs.randint(S); q = rs.rand() * 6.28
        for i in range(rs.randint(10, 26)): q += rs.uniform(-.4, .4); x += math.cos(q); y += math.sin(q); put(a, int(x), int(y), r[max(0, mid - 2)])
    return a
def lip(f, rn, rows=5):
    """What lies on the rim of a wall, in another color (grass, snow, sand)."""
    r = rr(rn); out = f.copy(); base = strip('wall_earth'); L = lum(base)
    for y in range(rows): t = L[y]; out[y] = r[np.clip(np.round(2 + (t - t.min()) / max(1, t.max() - t.min()) * (len(r) - 3)).astype(int), 0, len(r) - 1)]
    return out
def bones_top(a, seed, n=16):
    r = R('marble')
    def b(a, x, y, rs):
        k = rs.randint(6, 11); up = rs.rand() < .4
        for i in range(k):
            X, Y = (x, y + i) if up else (x + i, y); put(a, X, Y, r[3]); put(a, X + (1 if up else 0), Y + (0 if up else 1), r[1])
        for e in (0, k - 1):
            X, Y = (x, y + e) if up else (x + e, y)
            for o in (-1, 1): put(a, X + (o if up else 0), Y + (0 if up else o), r[4])
    speck(a, seed, n, b); return a
def rings():
    """Heartwood: the cut face of something very old."""
    r = R('wood'); y, x = np.mgrid[0:S, 0:S]; a = np.zeros((S, S, 3)); w = noise(77, 40, 2); P = [(40, 60), (170, 40), (110, 160), (230, 190), (20, 210)]; d = np.min([np.hypot((x - px + S / 2) % S - S / 2, ((y - py + S / 2) % S - S / 2) * 1.1) for px, py in P], 0) + w * 9; s = 3.0 + np.where((d % 6) < 1.4, -1.6, np.where((d % 6) < 2.8, .7, 0)); return paint(s, r)
def coral(rn='leaf_blossom'):
    r = R(rn); own, edge, dx, dy = clods(91, 260, 1.0, 1.0); q = np.hypot(dx, dy); tone = np.random.RandomState(4).choice([-.6, 0, .6], 260)[own]; s = 3.2 + tone + np.where(q < 2.0, -2.2, np.where(q < 3.4, 1.4, 0)) - np.where(edge < 1.4, 2.2, 0); return paint(s, r)
def coral_face(rn='leaf_blossom'):
    r = R(rn); a = np.zeros((40, 128, 3)); rs = np.random.RandomState(6); a[:] = R('water_teal')[0]
    for k in range(46):
        x = rs.randint(128); h = rs.randint(12, 38); w = rs.randint(2, 5); t = rs.choice([0, 0, 1])
        for i in range(h):
            y = 39 - i; ww = w if i < h - 3 else max(1, w - 1)
            for j in range(ww): a[y, (x + j + (i // 9) % 2) % 128] = r[int(np.clip(2 + t + (1 if j == 0 else (-1 if j == ww - 1 else 0)) + (1 if i >= h - 2 else 0) + (-1 if i < 5 else 0), 0, len(r) - 1))]
    return a
def shards(rn, rn2, seed=3):
    """A mass of crystals standing close together, from above."""
    r = R(rn); r2 = R(rn2); own, edge, dx, dy = clods(seed, 210, 1.35, .8); pick = np.random.RandomState(seed).rand(210)[own]; lit = -dx - dy; s = 2.4 + np.where(lit > 1.5, 1.3, 0) - np.where(lit < -3, 1.2, 0) - np.where(edge < 1.2, 2.2, 0); a = paint(s, r); b = paint(s, r2); m = pick > .62; a[m] = b[m]; return a
def shards_face(rn, rn2, seed=3):
    r, r2 = R(rn), R(rn2); rs = np.random.RandomState(seed); a = np.zeros((40, 128, 3)); a[:] = r[0] * .5
    for k in range(40):
        x = rs.randint(128); h = rs.randint(16, 40); w = rs.randint(4, 9); c = r2 if rs.rand() < .35 else r; lean = rs.uniform(-.18, .18)
        for i in range(h):
            y = 39 - i; ww = w if i < h - w else max(1, h - i)
            for j in range(ww): a[y, int(x + (w - ww) / 2 + j + i * lean) % 128] = c[int(np.clip(3 if j < ww * .3 else (2 if j < ww * .7 else 1), 0, len(c) - 1))] * (1.0 if i > 4 else .7)
    return a

BED_T, BED_F = D0.top_bed(), None
def base_faces():
    global BED_F
    if BED_F is None: BED_F = D0.faces()[5]
    return BED_F
Z = np.zeros((S, S, 3)); ZF = np.zeros((40, 128, 3)); CW = old('cave_wall').astype(float); RW = old('ruin_wall').astype(float) * .92; RF = old('ruin_floor').astype(float); CF = old('cave_floor').astype(float); ROOT_T = top_root(); ROOT_F = face_root()
E_F, C_F, RU_F, B_F = strip('wall_earth'), strip('cave_wall'), strip('ruin_wall'), no_embers(strip('wall_basalt'))
def tint(a, k): return np.clip(a * np.array(k, float), 0, 255)

def layers():
    """zone -> (tops, faces, floors)"""
    out = {}; bt = BED_T; bf = base_faces()
    out['forest'] = ([Z, old('wall_root').astype(float), patch(retone(CW, 'stone', 1, 5), 'grass_forest', 201, .60), retone(ROOT_T, 'bark_dark', 0, 4), retone(CW, 'slate', 0, 4), bt, patch(retone(RW, 'stone', 1, 5), 'leaf_dark', 203, .57), rings()],
        [ZF, strip('wall_root'), lip(retone(C_F, 'stone', 1, 5), 'grass_forest'), retone(ROOT_F, 'bark_dark', 0, 4), retone(C_F, 'slate', 0, 4), bf, RU_F, retone(ROOT_F, 'wood', 0, 5)],
        [ground('soil', 301, mid=3.0, peb='stone'), patch(tint(CF, (.70, .78, .72)), 'grass_forest', 303, .62, 48, (1, 3)), ground('grass_forest', 305, 'leaf_dark', mid=2.8, crumb=40, tufts=240), ground('dirt', 307, mid=3.0, wide=1.6), dust(dust(ground('mud', 309, mid=2.2, crumb=30), 'leaf_autumn', 311, 260, (1, 3)), 'leaf_dark', 312, 240, (2, 4)), patch(tint(RF, (.50, .58, .54)), 'grass_forest', 313, .60, 32, (1, 3)), rings()])
    out['autumn'] = ([Z, dust(clod(mix_ramp('clay', 'soil', .45), 15, 330, 'stone_warm', 40, 2.6, 'straw'), 'leaf_gold', 401, 90, (1, 3)), retone(CW, 'stone_warm', 0, 4), retone(ROOT_T, 'bark_pale', 0, 4), retone(CW, 'basalt', 0, 4), bt, retone(RW, 'stone_warm', 0, 4), dust(clod('wheat', 17, 260, 'straw', 80, 3.0), 'straw', 403, 160, (2, 4))],
        [ZF, lip(retone(E_F, mix_ramp('clay', 'soil', .45), 0, 5), 'grass_autumn'), retone(C_F, 'stone_warm', 0, 4), retone(ROOT_F, 'bark_pale', 0, 4), retone(C_F, 'basalt', 0, 4), bf, strip('built_autumn'), retone(ROOT_F, 'wheat', 0, 5)],
        [ground(mix_ramp('dirt', 'clay', .4), 321, mid=2.8), tint(CF, (.92, .82, .68)), ground('grass_autumn', 325, 'grass_autumn', mid=3.0, crumb=50, tufts=230), ground('wheat', 327, mid=2.6, wide=1.8), dust(dust(ground('grass_autumn', 329, mid=2.0, crumb=20), 'leaf_autumn', 331, 420, (1, 4)), 'leaf_gold', 332, 260, (1, 3)), tint(RF, (.58, .51, .48)), ground('straw', 333, mid=2.6)])
    sand = mix_ramp('sand', 'stone_warm', .35)
    out['coast'] = ([Z, dust(clod(sand, 25, 330, 'salt', 44, 2.8), 'petal_white', 411, 60, (2, 4)), old('wall_grotto').astype(float), retone(ROOT_T, 'bark_pale', 0, 4), retone(CW, 'water_swamp', 0, 4), bt, patch(retone(RW, 'stone', 1, 5), 'leaf_teal', 205, .58), coral()],
        [ZF, lip(retone(E_F, sand, 0, 6), 'sand'), strip('wall_grotto'), retone(ROOT_F, 'bark_pale', 0, 4), retone(C_F, 'water_swamp', 0, 4), bf, retone(RU_F, 'water_swamp', 1, 6), coral_face()],
        [dust(ground(sand, 341, mid=3.6, peb='salt'), 'petal_white', 343, 40, (1, 3)), tint(old('wet_rock').astype(float), (.86, .92, .94)), ground(sand, 345, 'leaf_teal', mid=3.2, crumb=50, tufts=150), ground('sand', 347, mid=4.2, wide=1.6), patch(tint(old('wet_rock').astype(float), (.7, .8, .86)), 'leaf_teal', 349, .6, 32, (0, 2)), tint(RF, (.60, .74, .78)), coral('crystal_pink')])
    out['swamp'] = ([Z, old('wall_mud').astype(float), patch(retone(CW, 'mud', 0, 5), 'grass_swamp', 207, .58), retone(ROOT_T, 'bark_dark', 0, 3), retone(CW, 'coal', 0, 4), bt, patch(retone(RW, 'mud', 0, 5), 'grass_swamp', 209, .55), clod('coal', 27, 300, 'mud', 30, 1.6, 'reed')],
        [ZF, strip('wall_mud'), lip(retone(C_F, 'mud', 0, 5), 'grass_swamp'), retone(ROOT_F, 'bark_dark', 0, 3), retone(C_F, 'coal', 0, 4), bf, retone(RU_F, 'mud', 0, 5, greenish), retone(E_F, 'coal', 0, 3)],
        [ground('mud', 361, mid=2.4, peb='mud'), patch(retone(CF, 'mud', 1, 5), 'grass_swamp', 363, .6, 40, (1, 3)), ground('grass_swamp', 365, 'reed', mid=2.4, crumb=40, tufts=220), ground('dirt', 367, mid=2.6, wide=1.8), old('fen_moss').astype(float), patch(retone(RF, 'mud', 1, 6), 'grass_swamp', 369, .56, 32, (1, 3)), ground('coal', 371, mid=1.6)])
    fung = lambda a: (a[..., 1] > a[..., 0] + 24)
    out['fungal'] = ([Z, old('wall_fungus').astype(float), dust(retone(CW, 'moss_fungal', 0, 6), 'magic_teal', 421, 60, (1, 3)), retone(ROOT_T, 'fur_cream', 0, 4), retone(CW, 'obsidian', 0, 4), bt, patch(retone(RW, 'moss_fungal', 1, 7), 'magic_teal', 211, .66, 32, (0, 1)), dust(clod(mix_ramp('cloth_purple', 'obsidian', .35), 29, 280, 'fur_cream', 30, 2.6), 'crystal_pink', 423, 120, (1, 3))],
        [ZF, strip('wall_fungus'), lip(retone(C_F, 'moss_fungal', 0, 6), 'leaf_teal'), retone(ROOT_F, 'fur_cream', 0, 4), retone(C_F, 'obsidian', 0, 4), bf, retone(RU_F, 'moss_fungal', 1, 7), lip(retone(E_F, mix_ramp('cloth_purple', 'obsidian', .35), 0, 4), 'crystal_pink')],
        [ground('moss_fungal', 381, mid=1.8, peb='slate', wide=1.8), tint(CF, (.60, .76, .80)), dust(ground('moss_fungal', 385, 'leaf_teal', mid=2.8, crumb=40, tufts=170), 'magic_teal', 387, 60, (1, 3)), ground(mix_ramp('cloth_purple', 'stone_warm', .4), 389, mid=2.4), veins(ground('moss_fungal', 391, mid=1.6), 'fur_cream', 393, .030, 1, 3), tint(RF, (.52, .68, .70)), ground('fur_cream', 395, mid=2.0)])
    out['steppe'] = ([Z, dust(clod(mix_ramp('stone_warm', 'grass_steppe', .35), 35, 330, 'stone', 40, 2.6), 'straw', 425, 70, (1, 3)), retone(old('wall_sandstone').astype(float), 'stone', 1, 5), retone(ROOT_T, 'wood_light', 0, 4), retone(CW, 'slate', 0, 4), bt, retone(RW, 'stone_warm', 0, 4), crackle('grass_steppe', 37, 2.6, 160)],
        [ZF, lip(retone(E_F, mix_ramp('stone_warm', 'grass_steppe', .35), 0, 5), 'grass_steppe'), retone(C_F, 'stone', 1, 5), retone(ROOT_F, 'wood_light', 0, 4), retone(C_F, 'slate', 0, 4), bf, retone(RU_F, 'stone_warm', 0, 4), retone(E_F, 'grass_steppe', 0, 5)],
        [ground(mix_ramp('stone_warm', 'grass_steppe', .45), 401, mid=2.8), tint(CF, (.88, .86, .74)), ground('grass_steppe', 405, 'straw', mid=3.0, crumb=50, tufts=240), ground('dirt', 407, mid=3.4, wide=1.8), crackle(mix_ramp('stone_warm', 'grass_steppe', .5), 409, 3.0), tint(RF, (.59, .58, .55)), ground('stone_warm', 411, mid=2.8)])
    out['desert'] = ([Z, clod('desert', 45, 330, 'sandstone', 50, 2.8), retone(CW, 'sandstone', 0, 4), retone(ROOT_T, 'wood_dark', 0, 4), retone(CW, 'clay', 0, 4), bt, old('tomb_floor').astype(float) * .9, ripples('sand', 47)],
        [ZF, lip(retone(E_F, 'desert', 0, 6), 'sand'), retone(C_F, 'sandstone', 0, 4), retone(ROOT_F, 'wood_dark', 0, 4), retone(C_F, 'clay', 0, 4), bf, strip('wall_sandstone'), slope('sand', 49)],
        [ground('desert', 421, mid=3.4, peb='sandstone'), retone(CF, 'sandstone', 1, 4), ground('desert', 425, 'grass_steppe', mid=3.0, crumb=60, tufts=90), ripples('sand', 427, 4.0), dust(tint(old('tile').astype(float), (1.0, .82, .62)), 'cloth_teal', 429, 200, (1, 3)), tint(old('tomb_floor').astype(float), (.60, .57, .60)), ripples('desert', 431, 3.6)])
    out['barrens'] = ([Z, old('wall_bone').astype(float), retone(CW, 'barrens', 0, 6), retone(ROOT_T, 'marble', 0, 4), retone(CW, mix_ramp('obsidian', 'barrens', .3), 0, 4), bt, retone(RW, 'sandstone', 0, 4), bones_top(clod('barrens', 55, 300, 'marble', 60, 2.0), 57, 34)],
        [ZF, strip('wall_bone'), retone(C_F, 'barrens', 0, 6), retone(ROOT_F, 'marble', 0, 4), retone(C_F, mix_ramp('obsidian', 'barrens', .3), 0, 4), bf, strip('built_barrens'), retone(ROOT_F, 'fur_cream', 0, 4)],
        [bones_top(ground('barrens', 441, mid=2.6, peb='marble', npeb=16), 443, 7), tint(CF, (.92, .66, .56)), ground('barrens', 445, 'grass_steppe', mid=2.4, crumb=60, tufts=80), ground('barrens', 447, mid=3.8, wide=1.8), ground('salt', 449, mid=1.4, peb='marble', wide=1.4), tint(RF, (.76, .60, .46)), bones_top(ground('marble', 451, mid=1.2), 453, 30)])
    out['volcanic'] = ([Z, dust(clod('ash', 65, 330, 'basalt', 50, 2.4), 'ember', 431, 34, (1, 3)), old('wall_basalt').astype(float), veins(retone(ROOT_T, 'coal', 0, 4), 'ember', 433, .02, 1, 3), retone(CW, 'obsidian', 0, 4), bt, retone(RW, 'coal', 0, 4), crackle('coal', 67, 1.6, 170, 1.0, 'lava')],
        [ZF, lip(retone(E_F, 'ash', 0, 5), 'ash'), strip('wall_basalt'), retone(ROOT_F, 'coal', 0, 4), retone(C_F, 'obsidian', 0, 4), bf, retone(RU_F, 'coal', 0, 4), retone(strip('wall_basalt'), 'coal', 0, 4, hot)],
        [ground('ash', 461, mid=2.0, peb='coal'), tint(CF, (.60, .54, .58)), dust(ground('ash', 465, mid=2.6, crumb=70), 'ember', 467, 70, (1, 3)), ground('ash', 469, mid=3.6, wide=1.8), crackle('coal', 471, 1.8, 150, 1.0, 'ember'), tint(RF, (.35, .34, .42)), crackle('coal', 473, 1.4, 120)])
    out['crystal'] = ([Z, dust(clod('ground_crystal', 75, 330, 'crystal_violet', 34, 2.2), 'magic_pink', 441, 24, (1, 3)), old('wall_shard').astype(float), retone(ROOT_T, 'leaf_teal', 0, 4), retone(CW, 'adamant', 0, 3), bt, retone(RW, 'marble', 0, 4), shards('crystal_blue', 'crystal_pink')],
        [ZF, lip(retone(E_F, 'ground_crystal', 0, 5), 'ground_crystal'), strip('wall_shard'), retone(ROOT_F, 'leaf_teal', 0, 4), retone(C_F, 'adamant', 0, 3), bf, retone(RU_F, 'marble', 0, 4), shards_face('crystal_blue', 'crystal_pink')],
        [ground('ground_crystal', 481, mid=1.8, peb='crystal_violet', npeb=18), tint(CF, (.70, .66, .92)), dust(ground('ground_crystal', 485, 'leaf_teal', mid=2.6, crumb=40, tufts=150), 'magic_pink', 487, 50, (1, 3)), ground(mix_ramp('marble', 'ground_crystal', .45), 489, mid=2.8), dust(ground('adamant', 491, mid=1.4, peb='crystal_blue'), 'crystal_blue', 493, 110, (1, 4)), tint(RF, (.72, .70, .90)), frozen('crystal_violet', 495, 2)])
    icy = mix_ramp('snow', 'ice', .35)
    out['tundra'] = ([Z, clod(icy, 85, 330, 'snow', 40, 3.6), old('wall_ice').astype(float), retone(ROOT_T, mix_ramp('bark_pale', 'ice', .3), 0, 4), retone(old('wall_ice').astype(float), 'water', 1, 7), bt, retone(RW, 'ice', 0, 4), frozen(mix_ramp('water', 'obsidian', .4), 87, 3)],
        [ZF, lip(retone(E_F, icy, 0, 6), 'snow'), strip('wall_ice'), retone(ROOT_F, mix_ramp('bark_pale', 'ice', .3), 0, 4), retone(strip('wall_ice'), 'water', 1, 7), bf, retone(RU_F, 'ice', 0, 4), retone(strip('wall_ice'), mix_ramp('water', 'obsidian', .4), 0, 6)],
        [ground(icy, 501, mid=3.4, peb='stone', npeb=16, wide=1.8), tint(CF, (.78, .90, 1.02)), ground('snow', 505, 'leaf_teal', mid=5.0, crumb=60, tufts=70, wide=1.6), ground(mix_ramp('snow', 'stone_warm', .4), 507, mid=3.6, wide=1.6), frozen('ice', 509, 2), tint(RF, (.70, .82, .94)), frozen('ice', 511, 3)])
    gold = mix_ramp('basalt', 'ui_slate', .5)
    out['deep'] = ([Z, veins(clod('basalt', 95, 300, 'marble', 20, 2.0), 'gold', 451, .016, 1, 4), veins(retone(CW, 'marble', 0, 3), 'gold', 453, .02, 1, 4), retone(ROOT_T, 'gold', 0, 4), retone(CW, 'obsidian', 0, 4), bt, retone(RW, 'marble', 0, 4), veins(retone(CW, 'coal', 0, 4), 'gold', 455, .03, 1, 4)],
        [ZF, retone(E_F, 'basalt', 0, 5), retone(C_F, 'marble', 0, 4), retone(ROOT_F, 'gold', 0, 4), retone(C_F, 'obsidian', 0, 4), bf, lip(retone(RU_F, 'marble', 0, 4), 'gold'), retone(C_F, 'coal', 0, 4)],
        [ground('basalt', 521, mid=2.0), tint(CF, (.8, .78, .86)), ground('basalt', 523, 'gold', mid=2.4, tufts=60), ground('marble', 525, mid=2.2), veins(retone(old('tile').astype(float), 'marble', 1, 4), 'gold', 527, .02, 1, 4), veins(retone(RF, 'marble', 1, 4), 'gold', 529, .014, 1, 3), ground('marble', 531, mid=2.0)])
    return out

def checker(a, b, k=16):
    y, x = np.mgrid[0:S, 0:S]; m = ((x // k) + (y // k)) % 2 == 0; r, q = rr(a), rr(b); n = noise(601, 20, 2); o = np.where(m[..., None], r[len(r) // 2], q[len(q) // 2]) * (.94 + .12 * n[..., None]); e = (x % k == 0) | (y % k == 0); o[e] = o[e] * .74; hi = ((x % k == 1) | (y % k == 1)) & ~e; o[hi] = np.minimum(255, o[hi] * 1.12); return o
def redbrick():
    r = R('rust'); y, x = np.mgrid[0:S, 0:S]; row = y // 8; sh = (row % 2) * 8; bx = (x + sh) // 16; t = ((bx * 37 + row * 17) % 5) * .35; s = 2.0 + t + (noise(603, 12, 2) - .5); o = paint(s, r); e = (y % 8 == 7) | ((x + sh) % 16 == 15); o[e] = R('stone_warm')[1]; hi = (y % 8 == 0) & ~e; o[hi] = np.minimum(255, o[hi] * 1.15); return o
def carpet(rn):
    r = R(rn); y, x = np.mgrid[0:S, 0:S]; s = 1.6 + ((x + y) % 2) * .35 + (noise(605, 16, 2) - .5) * .9; o = paint(s, r); g = R('gold'); a = (x % 32) - 16; b = (y % 32) - 16; d = np.abs(a) + np.abs(b); o[(d < 3)] = g[2]; o[(d == 5)] = r[min(len(r) - 1, 3)]; return o
def deck():
    """Boards laid across, with the ends of the ropes that hold them."""
    r = R('wood'); y, x = np.mgrid[0:S, 0:S]; row = x // 8; s = 2.8 + ((row * 13) % 5 - 2) * .3 + (noise(607, 10, 2) - .5) * 1.2; o = paint(s, r); o[(x % 8 == 7)] = r[0]; o[(x % 8 == 0)] = r[4]; rp = R('straw'); m = (y % 16 == 3) | (y % 16 == 12); o[m & (x % 8 > 1) & (x % 8 < 6)] = rp[2]; return o
def rope():
    r = R('straw'); w = R('wood'); y, x = np.mgrid[0:S, 0:S]; o = np.zeros((S, S, 3)); o[:] = (14, 11, 18); m = (y % 16 >= 3) & (y % 16 <= 12) & (x % 8 < 5); o[m] = w[2]; o[m & (y % 16 == 3)] = w[4]; o[m & (x % 8 == 4)] = w[0]; t = ((y % 16 == 2) | (y % 16 == 13)); o[t] = r[2]; o[t & ((x % 4) == 0)] = r[1]; return o
def laid():
    """16 squares: what can be laid by hand, in the order of DigBuild's floors."""
    return [old('planks').astype(float), old('workfloor').astype(float) * .93, fl_bed(), checker('stone_warm', 'marble'), old('cobble').astype(float), redbrick(), retone(old('tile').astype(float), 'marble', 1, 4), carpet('cloth_red'), carpet('cloth_blue'), carpet('cloth_green'), fl_grass(), deck(), rope(), crackle('coal', 609, 2.2, 150), retone(old('planks').astype(float), 'wood_dark', 0, 4), checker('cloth_teal', 'marble', 16)]

def hexed(c): return '%02x%02x%02x' % tuple(int(max(0, min(255, v))) for v in c)
def colors(L):
    """data/dig_look.json: for the maps and the chips that fly: what each kind of rock looks like from afar, its three colors (middle, dark, light), and each floor."""
    D = {}
    for z, (t, f, n) in L.items():
        ch = []
        for i in range(8):
            v = np.asarray(f[i], float).reshape(-1, 3); q = np.argsort(lum(v)); k = len(q); ch.append([hexed(v[q[int(k * .45)]]), hexed(v[q[int(k * .18)]]), hexed(v[q[int(k * .86)]])])
        D[z] = {'rock': [hexed(np.asarray(a, float).reshape(-1, 3).mean(0) * .82) for a in t], 'chips': ch, 'floors': [hexed(np.asarray(a, float).reshape(-1, 3).mean(0)) for a in n]}
    D['laid'] = {'floors': [hexed(np.asarray(a, float).reshape(-1, 3).mean(0)) for a in laid()]}
    json.dump(D, open(ROOT + '/data/dig_look.json', 'w'), indent=0, sort_keys=True)
def pic(a, mode='RGB'): return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), mode)
def stack(fs):
    im = Image.new('RGB', (128, 40 * len(fs)))
    for i, a in enumerate(fs): im.paste(pic(a), (0, i * 40))
    return im
if __name__ == '__main__':
    L = layers()
    # the first layer keeps its pictures, with an eighth of each (nothing uses it) and its natural floors by themselves
    t0 = D0.tops(); f0 = D0.faces(); n0 = D0.floors()
    L = {'meadow': (t0 + [t0[1]], f0 + [f0[1]], n0[:6] + [n0[0]]), **L}
    # what is nearly white is a little darker than it was painted, or it burns out next to a lamp
    for z, k in {'tundra': (.80, .83, .87), 'deep': (.80, .78, .78), 'coast': (.94, .93, .92), 'desert': (.94, .93, .92)}.items(): t, f, n = L[z]; L[z] = (t, f, [np.asarray(a, float) * np.array(k) for a in n])
    for z, (t, f, n) in L.items(): sheet(t).save(OUT + z + '_tops.png'); stack(f).save(OUT + z + '_faces.png'); sheet(n).save(OUT + z + '_floors.png')
    sheet(laid()).save(OUT + 'laid.png'); colors(L); print(len(L), 'layers')
    if 'look' in sys.argv:
        os.makedirs('/tmp/dg0', exist_ok=True); H = 130; im = Image.new('RGB', (70 + 15 * 98, H * len(L) + 100), (20, 20, 20)); from PIL import ImageDraw; d = ImageDraw.Draw(im)
        for j, (z, (t, f, n)) in enumerate(L.items()):
            d.text((2, j * H + 40), z, fill=(255, 255, 255))
            for i in range(1, 8): im.paste(pic(t[i] * .72).crop((0, 0, 96, 84)), (70 + (i - 1) * 98, j * H)); im.paste(pic(f[i]).crop((0, 0, 96, 40)), (70 + (i - 1) * 98, j * H + 84))
            for i in range(7): im.paste(pic(n[i]).crop((0, 0, 96, 124)), (70 + (i + 7) * 98 + 8, j * H))
        for i, a in enumerate(laid()): im.paste(pic(a).crop((0, 0, 88, 96)), (70 + i * 90, H * len(L)))
        im.save('/tmp/dg0/layers.png'); print(im.size)
