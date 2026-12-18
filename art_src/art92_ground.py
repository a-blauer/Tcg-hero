# 0.92.0: the pilot's ground. Greenmeadow's grass, the dirt road, beach sand and open water (two frames), redrawn to the art guide:
# calm mid-value fields, a few large patches one quiet step apart with clean edges, and hand-designed details (tufts, pebbles, glints)
# placed evenly. No dither, no speckle. Also the shared edge masks every ground uses where it meets another (clean curves, a 1 px lip),
# plus two new masks for shores (a band of shallows and a line of foam just off the land). Run from art_src:  python3 art92_ground.py
import math, random
import numpy as np
from scipy import ndimage
from art92_common import *

S = 128
ORDER = load_json('data/ground.json')['order']

def tnoise(cells, seed, octaves=2, pers=0.45):
    """Tileable smooth value noise, S x S, 0..1."""
    out = np.zeros((S, S)); amp = 1.0; tot = 0.0; rng = np.random.RandomState(seed)
    for o in range(octaves):
        n = cells * (2 ** o); g = rng.rand(n, n); xs = np.arange(S) * n / S; i0 = np.floor(xs).astype(int); t = xs - i0; t = t * t * (3 - 2 * t); i1 = (i0 + 1) % n
        a = g[np.ix_(i0, i0)]; b = g[np.ix_(i0, i1)]; c = g[np.ix_(i1, i0)]; d = g[np.ix_(i1, i1)]; ty = t[:, None]; tx = t[None, :]
        out += amp * ((a * (1 - tx) + b * tx) * (1 - ty) + (c * (1 - tx) + d * tx) * ty); tot += amp; amp *= pers
    out /= tot; return (out - out.min()) / (out.max() - out.min() + 1e-9)

def clean(idx, base, min_size=14, passes=3):
    """Patches with clean edges: islands smaller than min_size merge into the base, then a wrap-around majority filter rounds the edges."""
    for v in np.unique(idx):
        if v == base: continue
        big = np.tile(idx == v, (3, 3)); lab, n = ndimage.label(big); sizes = ndimage.sum(big, lab, range(1, n + 1))
        small = np.isin(lab, np.nonzero(sizes < min_size)[0] + 1)[S:2 * S, S:2 * S]; idx[small] = base
    for _ in range(passes):
        votes = {}
        for v in np.unique(idx):
            m = (idx == v).astype(int); s = sum(np.roll(np.roll(m, dy, 0), dx, 1) for dy in (-1, 0, 1) for dx in (-1, 0, 1)); votes[v] = s
        keys = list(votes); stack = np.stack([votes[k] for k in keys]); win = np.array(keys)[stack.argmax(0)]
        idx = np.where(stack.max(0) >= 6, win, idx)
    return idx

def paint(idx, ramp_name):
    r = np.array(PAL.ramp(ramp_name), np.uint8); img = np.zeros((S, S, 4), np.uint8); img[..., :3] = r[idx]; img[..., 3] = 255; return Image.fromarray(img, 'RGBA').copy()

def stamp(img, design, x, y, ramp_name, flip=False):
    """A small hand-designed detail: rows of ramp steps ('.' = leave the ground). Wraps around the tile's edges."""
    r = PAL.ramp(ramp_name); a = img.load()
    for j, row in enumerate(design):
        cells = row.split()
        if flip: cells = cells[::-1]
        for i, ch in enumerate(cells):
            if ch == '.': continue
            a[(x + i) % S, (y + j) % S] = tuple(r[int(ch)]) + (255,)

# ---------------------------------------------------------------- details, drawn by hand (ramp steps; light from the top left)
TUFTS = [                                                                        # blades: dark at the root, a lit tip; tips come in pairs so none is a lone pixel
    [". 6 . . .", ". 6 . 6 .", "3 3 . 6 .", "3 2 . 3 3", ". 2 2 2 ."],
    [". . 6 6 .", ". 6 3 . .", "6 3 3 . .", "3 2 3 3 .", ". 2 2 2 ."],
    [". 6 . . 6", ". 6 . 6 3", "3 3 . 3 .", "3 2 2 2 .", ". 2 2 . ."],
    [". . 6 . .", ". 6 6 . .", "3 3 3 6 .", "2 3 2 3 .", ". 2 2 . ."],
]
CLOVER = [". 6 6 .", "6 5 5 6", ". 5 3 .", ". . 3 ."]
PEBBLES = [[". 6 5 .", "6 5 5 3", ". 2 2 ."], ["6 5", "3 2"], [". 6 6 5 .", "6 5 5 5 3", "3 4 4 3 2", ". 2 2 2 ."], ["6 5 .", "5 4 2", ". 2 ."]]
GLINT = [["6 7 7 6"], ["6 7 6"], ["6 7 7 7 6"], ["7 7"]]
RIPPLE = [". 6 6 6 6 .", "6 3 3 3 3 6"]

CLUMPS = [                                                                       # a flat clump of denser grass, seen from above: lit along its top left
    [". . 5 5 5 . .", ". 5 3 3 3 5 .", "5 3 3 3 3 3 .", "3 3 3 3 3 2 .", ". 2 3 3 2 . ."],
    [". 5 5 . .", "5 3 3 5 .", "3 3 3 3 5", ". 2 3 3 2", ". . 2 . ."],
    [". . 5 5 . . .", ". 5 3 3 5 5 .", "5 3 3 3 3 3 5", ". 3 3 2 3 3 2", ". . 2 . 2 . ."],
]
STROKES = [["5 5"], ["5", "5"], ["5 5 ."], [". 5", ". 5"]]

def calm(ramp, base, seed, n_small=0, small_step=3):
    """A field of one colour with a few small, rounded patches one step off it: variation without blotches that show the tile repeating."""
    idx = np.full((S, S), base)
    if n_small:
        r = random.Random(seed)
        for (x, y) in scatter(S, S, n_small, 30, seed=seed):
            rx, ry = r.uniform(3.5, 7.0), r.uniform(2.5, 5.0)
            yy, xx = np.mgrid[0:S, 0:S]; dx = (xx - x + S / 2) % S - S / 2; dy = (yy - y + S / 2) % S - S / 2
            idx[(dx / rx) ** 2 + (dy / ry) ** 2 <= 1.0] = small_step
        idx = clean(idx, base, min_size=10, passes=2)
    return paint(idx, ramp)

def meadow():
    """Greenmeadow's grass. Round 2: a calm field with nothing scattered on it. Every tuft, flower and pebble is now a mark laid in world
    space in drifts (World._decals), and the large lighter and darker patches come from the ground tone (World.TONE), so nothing repeats
    every 128 px."""
    return calm('grass_meadow', 4, 11)

def forest():
    """Thornwood's floor (it also lies in patches across Greenmeadow): darker, cooler grass. Round 2: plain, like the meadow; fallen leaves,
    ferns and twigs come as marks (decals "forest"), in drifts, wherever this ground lies."""
    return calm('grass_forest', 4, 71)

def dirt():
    """The road. Round 2: a few faint marks only; pebbles and cracks come as marks laid in drifts along it (decals "ground:path")."""
    img = calm('dirt', 4, 41); a = img.load(); rr = PAL.ramp('dirt')
    for k, (x, y) in enumerate(scatter(S, S, 4, 44, seed=43)):
        if k % 2 == 0: stamp(img, ["5 5"], x, y, 'dirt')
        else: stamp(img, ["5", "5"], x, y, 'dirt')
    return img

def sand():
    img = calm('sand', 4, 51, n_small=4, small_step=3)
    for k, (x, y) in enumerate(scatter(S, S, 8, 30, seed=53)): stamp(img, RIPPLE, x, y, 'sand', flip=k % 2 == 1)
    a = img.load(); shell = PAL.ramp('leaf_blossom'); salt = PAL.ramp('salt')
    for k, (x, y) in enumerate(scatter(S, S, 5, 44, seed=57)):           # a shell or two, a pale pebble
        c1 = shell[4] if k % 2 == 0 else salt[3]; c2 = shell[2] if k % 2 == 0 else salt[1]
        a[x % S, y % S] = tuple(c1) + (255,); a[(x + 1) % S, y % S] = tuple(c1) + (255,); a[(x + 1) % S, (y + 1) % S] = tuple(c2) + (255,)
    return img

SWELL = [["3 3 3 3 3 3"], [". 3 3 3 3 3 3 3 .", "3 . . . . . . . 3"], ["3 3 3 3"], [". . 3 3 3 3 3 3", "3 3 . . . . . ."]]
def water(frame):
    img = calm('water', 4, 61)
    pts = scatter(S, S, 30, 17, seed=63)
    for k, (x, y) in enumerate(pts):
        if k % 2 == 0:                                                    # a long low swell, darker: the same in both frames
            stamp(img, SWELL[(k // 2) % len(SWELL)], x, y, 'water')
        else:                                                             # a glint on a little wave: some stay, some move on in the second frame
            if frame == 1 and k % 4 == 1: x += 3; y += 1
            if frame == 1 and k % 6 == 3: continue
            stamp(img, GLINT[k % len(GLINT)], x, y, 'water')
    return img

# ---------------------------------------------------------------- the edge masks (marching squares, 16 cases x 4 variants)
def _ss(t): return t * t * (3 - 2 * t)
# each variant's wave along an edge, as amplitudes of sin(k pi s): a flat run, a bulge out, a dip in, an S. Zero at both ends of the cell.
VARIANT_WAVES = [[(1, 0.04)], [(1, 0.17), (3, 0.03)], [(1, -0.15), (2, 0.04)], [(2, 0.16), (1, 0.03)]]
def field(c, v, X=None, Y=None):
    """How much of a 16 x 16 cell belongs to the upper ground, given which corners do (bits: 1 top left, 2 top right, 4 bottom left,
    8 bottom right). Corners blend with bilinear weights, so a diagonal run of corners is a straight diagonal and a pair is a straight run; a gentle
    wave that is zero on the cell's borders bends the edge, different for each of the four variants (so neighbours always meet)."""
    if X is None: xs = (np.arange(16) + 0.5) / 16; X, Y = np.meshgrid(xs, xs)
    sx, sy = np.clip(X, 0, 1), np.clip(Y, 0, 1)                         # 0.92.0 round 2: plain bilinear weights; smoothstep made each corner a
                                                                        # rounded square, so a diagonal edge came out as a staircase of them
    tl, tr, bl, br = (c & 1) > 0, (c & 2) > 0, (c & 4) > 0, (c & 8) > 0
    B = tl * (1 - sx) * (1 - sy) + tr * sx * (1 - sy) + bl * (1 - sx) * sy + br * sx * sy
    inside = (X >= 0) & (X <= 1) & (Y >= 0) & (Y <= 1); W = np.zeros_like(B)
    vw = VARIANT_WAVES[(v + c) % 4]
    for k, amp in vw:                                                  # a wave along x for horizontal runs and along y for vertical ones, both tapered
        W += amp * (np.sin(k * math.pi * X) * np.sin(math.pi * Y) + np.sin(k * math.pi * Y) * np.sin(math.pi * X)) * 0.5
    if c in (6, 9): W += 0.10 * np.sin(math.pi * X) * np.sin(math.pi * Y)      # a diagonal pair: joined, not pinched
    return B + np.where(inside, W, 0.0)

def masks():
    fill = np.zeros((64, 256), bool); rim = np.zeros((64, 256), bool); shore = np.zeros((64, 256), bool); foam = np.zeros((64, 256), bool)
    apron = np.zeros((64, 256), bool)
    for v in range(4):
        for c in range(16):
            F = field(c, v); m = F > 0.5
            # neighbours beyond the cell: the shared corners, no wave (what the next cell decides there, to within a pixel)
            xs = (np.arange(-1, 17) + 0.5) / 16; X, Y = np.meshgrid(xs, xs)
            ext = field(c, v, X, Y) > 0.5; ext[1:17, 1:17] = m
            out4 = (~ext[0:16, 1:17]) | (~ext[2:18, 1:17]) | (~ext[1:17, 0:16]) | (~ext[1:17, 2:18])
            fill[v * 16:(v + 1) * 16, c * 16:(c + 1) * 16] = m
            rim[v * 16:(v + 1) * 16, c * 16:(c + 1) * 16] = m & out4 & (c != 15)
            shore[v * 16:(v + 1) * 16, c * 16:(c + 1) * 16] = F > 0.5 - 3.2 / 16
            foam[v * 16:(v + 1) * 16, c * 16:(c + 1) * 16] = (F > 0.5 - 1.1 / 16) & ~m
            apron[v * 16:(v + 1) * 16, c * 16:(c + 1) * 16] = F > 0.5 - 2.2 / 16     # round 2: a 2 px band just outside a ground (forest floor fading into the meadow)
    def png(b, name):
        a = np.zeros((64, 256, 4), np.uint8); a[b] = (255, 255, 255, 255); Image.fromarray(a, 'RGBA').save(P('assets/world', name))
    png(fill, 'masks_fill.png'); png(rim, 'masks_rim.png'); png(shore, 'masks_shore.png'); png(foam, 'masks_foam.png'); png(apron, 'masks_apron.png')
    return fill, rim, shore, foam

def check_masks(fill, rim, shore, foam, n=24, seed=5):
    """Lay the masks down over a random map exactly as World._bake does, and save it large, to look for seams and stray pixels."""
    rng = np.random.RandomState(seed); g = (rng.rand(n + 1, n + 1) < 0.5).astype(int)
    g = ndimage.binary_opening(ndimage.binary_closing(g)).astype(int)
    img = np.zeros((n * 16, n * 16, 3), np.uint8); img[:] = PAL.col('water', 3)
    for j in range(n):
        for i in range(n):
            c = g[j, i] | (g[j, i + 1] << 1) | (g[j + 1, i] << 2) | (g[j + 1, i + 1] << 3); v = (i * 7 + j * 13) % 4
            sl = (slice(j * 16, j * 16 + 16), slice(i * 16, i * 16 + 16)); cell = (slice(v * 16, v * 16 + 16), slice(c * 16, c * 16 + 16))
            sub = img[sl]
            if c not in (0, 15):
                sub[shore[cell]] = PAL.col('water', 5); sub[foam[cell]] = PAL.col('foam', 1)
            sub[fill[cell]] = PAL.col('grass_meadow', 4); sub[rim[cell]] = PAL.col('grass_meadow', 2)
    im = Image.fromarray(img, 'RGB').resize((n * 16 * 3, n * 16 * 3), Image.NEAREST); im.save(os.path.join(PREVIEW, 'masks_field.png'))
    rgba = Image.fromarray(img, 'RGB').convert('RGBA'); return rgba

def decals_meadow():
    """Greenmeadow's ground marks (data/decals.json "meadow"): small flowers in a clump, buttercups, clover, a tall tuft. Same rects as before."""
    dj = load_json('data/decals.json'); atlas = Image.open(P('assets/world/decals.png')).convert('RGBA')
    out = []
    for k, rr in enumerate(dj['meadow'][:4]):                                     # the first four are the old ones (round 2 adds more after them)
        x, y, w, h = rr[:4]
        im = Image.new('RGBA', (w, h)); a = im.load(); gr = PAL.ramp('grass_meadow')
        def put(px, py, col):
            if 0 <= px < w and 0 <= py < h: a[px, py] = tuple(col) + (255,)
        if k == 0:                                                                     # daisies: white petals, a warm middle
            wh = PAL.ramp('petal_white'); yl = PAL.ramp('petal_yellow')
            for (fx, fy) in [(5, 5), (10, 7)]:
                put(fx, fy - 1, wh[4]); put(fx - 1, fy, wh[4]); put(fx + 1, fy, wh[3]); put(fx, fy + 1, wh[2]); put(fx, fy, yl[3]); put(fx, fy + 2, gr[2])
        elif k == 1:                                                                   # buttercups
            yl = PAL.ramp('petal_yellow')
            for (fx, fy) in [(5, 4), (9, 6), (6, 8)]:
                put(fx, fy, yl[4]); put(fx + 1, fy, yl[3]); put(fx, fy + 1, yl[3]); put(fx + 1, fy + 1, yl[2]); put(fx, fy + 2, gr[2]); put(fx, fy + 3, gr[2])
        elif k == 2:                                                                   # a patch of clover
            for (fx, fy) in [(3, 4), (8, 3), (11, 6), (6, 7)]:
                for (dx, dy, s) in [(0, -1, 6), (-1, 0, 6), (1, 0, 5), (0, 0, 5), (0, 1, 3)]: put(fx + dx, fy + dy, gr[s])
        else:                                                                          # a tall tuft with seed heads
            for (dx, top, lean) in [(5, 3, -1), (7, 1, 0), (9, 2, 1), (11, 5, 1), (3, 6, -1)]:
                for yy in range(top, h - 2): put(dx + (lean if yy < top + 2 else 0), yy, gr[3] if yy > top + 1 else gr[6])
                put(dx, h - 2, gr[2])
            for xx in range(3, 13): put(xx, h - 1, gr[2]) if xx % 2 == 0 else None
        atlas.paste(Image.new('RGBA', (w, h)), (x, y)); atlas.alpha_composite(im, (x, y)); out.append(('decal%d' % k, im))
    atlas.save(P('assets/world/decals.png')); return out

# ---------------------------------------------------------------- round 2: more marks, laid in drifts (World._decals)
# Each mark is drawn pixel by pixel ('.' leaves the ground; a digit is a step of the mark's own ramp; a letter is named in its legend).
# Light from the top left; a mark sits on the ground with a pixel or two of the ground's own darker step under it.
NEW_DECALS = {      # name: (base ramp, rows, extra legend, flower?)
    'tuft1': ('grass_meadow', [". 6 . . .", ". 6 . 6 .", "3 5 . 5 .", "3 3 3 5 3", ". 2 2 2 ."], {}, False),
    'tuft2': ('grass_meadow', [". . 6 . . 6 .", "6 . 5 . 6 5 .", "5 . 5 3 5 . .", "3 5 3 3 3 3 .", ". 2 2 2 2 . ."], {}, False),
    'tuft3': ('grass_meadow', [". 5 5 . .", "5 3 3 5 .", "3 3 3 3 5", ". 2 3 3 2", ". . 2 . ."], {}, False),
    'pebbles': ('grass_meadow', [". a b . . . .", "a b b c . . .", ". c c d . a .", ". 2 2 . a c d", ". . . . 2 2 ."],
                {'a': ('stone', 5), 'b': ('stone', 4), 'c': ('stone', 3), 'd': ('stone', 2)}, False),
    'bluebells': ('grass_meadow', [". B b . . . .", ". b d . B b .", ". . 3 . b d .", ". . 3 . . 3 .", ". . 2 . . 2 ."],
                  {'B': ('petal_blue', 4), 'b': ('petal_blue', 3), 'd': ('petal_blue', 2)}, True),
    'leaves_a': ('grass_forest', [". A a . . . . .", "A A a . . . G .", ". a 2 . . G G g", ". . . . . . g 2", ". . R r . . . .", ". R R r . . . .", ". . r 2 . . . ."],
                 {'A': ('leaf_autumn', 4), 'a': ('leaf_autumn', 2), 'G': ('leaf_gold', 3), 'g': ('leaf_gold', 1), 'R': ('leaf_red', 3), 'r': ('leaf_red', 1)}, False),
    'leaves_b': ('grass_forest', [". . G G . . .", ". G G g . . .", ". . g 2 . A .", ". . . . A A a", ". . . . . a 2"],
                 {'A': ('leaf_autumn', 3), 'a': ('leaf_autumn', 1), 'G': ('leaf_gold', 2), 'g': ('leaf_gold', 1)}, False),
    'fern': ('grass_forest', [". . . . F . . . .", ". F . . E . . F .", ". . E . E . E . .", "F E . E D E . E F", ". . E D D D E . .", ". . . C D C . . .", ". . . . 2 . . . ."],
             {'F': ('leaf_dark', 5), 'E': ('leaf_dark', 4), 'D': ('leaf_dark', 3), 'C': ('leaf_dark', 2)}, False),
    'twig': ('grass_forest', [". . . . . . . T .", ". . . . . T t 2 .", ". . T T t 2 . . .", "T t 2 2 . . . .  .", "2 . . . . . . . ."],
             {'T': ('bark', 4), 't': ('bark', 3)}, False),
    'moss': ('grass_forest', [". M m . m .", "M m L M m L", ". L 2 m L 2", ". . . 2 2 ."], {'M': ('leaf_dark', 6), 'm': ('leaf_dark', 5), 'L': ('leaf_dark', 4)}, False),
    'stones_p': ('dirt', [". a b . . . .", "a b c d . . .", ". d d 2 . a .", ". . . . a c d", ". . . . . 2 2"],
                 {'a': ('stone_warm', 5), 'b': ('stone_warm', 4), 'c': ('stone_warm', 3), 'd': ('stone_warm', 2)}, False),
    'stones_q': ('dirt', [". a a b .", "a b b c d", ". c c d 2", ". . 2 2 ."], {'a': ('stone_warm', 5), 'b': ('stone_warm', 4), 'c': ('stone_warm', 3), 'd': ('stone_warm', 2)}, False),
    'crack': ('dirt', ["2 2 . . . . . .", ". . 2 . . . . .", ". . 6 2 2 . 2 .", ". . . . 6 2 . 2", ". . . . . 6 . ."], {}, False),
    'weeds': ('dirt', [". g . . g .", ". G . g G .", "G G g g G .", ". 2 2 2 . ."], {'G': ('grass_meadow', 5), 'g': ('grass_meadow', 3)}, False),
}
DECAL_ROW = 42                     # the marks added in round 2 sit in a new row of 16 px cells under the old ones (the atlas grows to 256 x 58)
LISTS = {                          # which marks each list uses (a name twice makes it twice as common); flowers are tagged "f": a drift has one kind
    'meadow+': ['tuft1', 'tuft2', 'tuft3', 'tuft1', 'tuft2', 'pebbles', 'bluebells'],
    'forest': ['leaves_a', 'leaves_b', 'fern', 'twig', 'moss', 'leaves_a', 'moss'],
    'ground:path': ['stones_p', 'stones_q', 'crack', 'stones_q'],          # roads run through every zone: no green weeds on a desert road
}

def draw_mark(name):
    base, rows, legend, _ = NEW_DECALS[name]; cells = [r.split() for r in rows]; gh = len(cells); gw = max(len(r) for r in cells)
    im = Image.new('RGBA', (gw, gh)); a = im.load()
    for j, row in enumerate(cells):
        for i, ch in enumerate(row):
            if ch == '.': continue
            ramp, st = legend[ch] if ch in legend else (base, int(ch))
            a[i, j] = tuple(PAL.ramp(ramp)[st]) + (255,)
    return im

def decals_more(meadow_old):
    """Round 2: the new marks, a row of 16 px cells under the old ones, and the lists in data/decals.json that lay them: Greenmeadow's
    old four (its two flowers tagged "f") plus tufts, pebbles and bluebells; the forest floor's fallen leaves, ferns, twigs and moss
    (wherever forest ground lies); and the road's stones, cracks and weeds."""
    atlas = Image.open(P('assets/world/decals.png')).convert('RGBA')
    if atlas.height < DECAL_ROW + 16:
        big = Image.new('RGBA', (atlas.width, DECAL_ROW + 16)); big.paste(atlas.crop((0, 0, atlas.width, DECAL_ROW)), (0, 0)); atlas = big
    atlas.paste(Image.new('RGBA', (atlas.width, 16)), (0, DECAL_ROW))
    rects = {}; out = []
    for k, name in enumerate(NEW_DECALS):
        im = draw_mark(name); cx = k * 16 + (16 - im.width) // 2; cy = DECAL_ROW + 16 - im.height
        atlas.alpha_composite(im, (cx, cy)); rects[name] = [cx, cy, im.width, im.height] + (["f"] if NEW_DECALS[name][3] else []); out.append((name, im))
    atlas.save(P('assets/world/decals.png'))
    dj = load_json('data/decals.json')
    old = [list(r[:4]) for r in dj['meadow'][:4]]
    dj['meadow'] = [old[0] + ["f"], old[1] + ["f"], old[2], old[3]] + [rects[n] for n in LISTS['meadow+']]
    dj['forest'] = [rects[n] for n in LISTS['forest']]
    dj['ground:path'] = [rects[n] for n in LISTS['ground:path']]
    json.dump(dj, open(P('data/decals.json'), 'w'))
    return out

def install():
    install_palette()
    gimg = Image.open(P('assets/world/ground.png')).convert('RGBA')
    tiles = {'meadow': meadow(), 'forest': forest(), 'path': dirt(), 'sand': sand(), 'water': water(0), 'water2': water(1)}
    for k, im in tiles.items(): gimg.paste(im, (ORDER.index(k) * S, 0))
    gimg.save(P('assets/world/ground.png'))
    gj = load_json('data/ground.json')                                              # the 1 px lip at each ground's edge: two quiet steps darker than the ground itself
    gj['rim']['meadow'] = rgbhex(PAL.col('grass_meadow', 2)); gj['rim']['forest'] = rgbhex(PAL.col('grass_forest', 2)); gj['rim']['path'] = rgbhex(PAL.col('dirt', 2)); gj['rim']['sand'] = rgbhex(PAL.col('sand', 2))
    gj['shore'] = {"shallow": rgbhex(PAL.col('water', 6)), "foam": rgbhex(PAL.col('foam', 1))}
    gj['rim']['forest'] = rgbhex(PAL.col('grass_forest', 3))                        # round 2: the forest floor's lip is one quiet step, not an outline,
    gj['apron'] = {"forest": rgbhex(PAL.col('grass_meadow', 3))}                     # and a 2 px band of darker meadow fades into it (masks_apron)
    save_json('data/ground.json', gj)
    fill, rim, shore, foam = masks(); check_masks(fill, rim, shore, foam)
    dec = decals_meadow(); dec += decals_more(dec)
    rows = []
    for k, im in tiles.items():
        r = report(im, PAL, 'tile', k); rows.append(r); print(report_line(r)); tile_preview(im, os.path.join(PREVIEW, 'tile_%s.png' % k), 3, 2)
    for k, im in dec: r = report(im, PAL, 'decal', k); print(report_line(r))
    sheet([(k, v) for k, v in tiles.items()] + dec, os.path.join(PREVIEW, 'ground_tiles.png'), scale=3, cols=5)
    return rows

if __name__ == '__main__':
    install()
