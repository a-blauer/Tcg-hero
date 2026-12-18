# 0.92.0: the Drylands' ground (world-3), redrawn to the art guide with the shared kit.
#   steppe          Stormcrag Steppe's grass: a calm golden olive. Its wind-bent tufts, pale wind streaks, wildflowers and burrows are marks
#                   laid in drifts (decals "steppe").
#   desert          Sunscar Dunes' sand: warm and bright. Wind ripples, pebbles, dry twigs and bleached bone come as marks (decals "desert").
#   barrens         The Bone Barrens' red clay. Cracks, salt crust, bone and grit come as marks (decals "barrens").
#   ruin_floor      old worn flagstones (the Sentinels, Sunbreak, the Buried City, the barrow halls, the ruins underground, a vault, the arena)
#   tomb_floor      a tomb's sandstone slabs (the Sunken Tomb, Sunscar's secret caves)
#   ruin_wall       dressed grey blocks (the Khan's Barrow and the steppe's caves, the ruins underground, and the city wall)
#   wall_sandstone  the Sunken Tomb's walls: big sandstone courses
#   wall_bone       the Ossuary's walls: long bones stacked with their ends out, a band of skulls
# The three zone grounds are plain tiles on ramps in World.TONE_RAMPS, so the world's tone lays its lighter and darker patches over them
# (ART_GUIDE section 6); the built floors and walls are laid in stone with two-pixel joints (a one-pixel ruled line reads as noise).
# Each tile keeps its column in assets/world/ground.png (found by name in data/ground.json "order"), so nothing in the game moves.
# The marks go in world-3's row of assets/world/decals.png (y 90 to 105). Run from art_src:   python3 art92_world3_ground.py
import math, random
import numpy as np
from scipy import ndimage
from art92_world3_common import *

S = 128
DECAL_Y = 90                       # world-3's row in decals.png (PLAN.md): y 90 to 105


def tnoise(cells, seed, octaves=2, pers=0.45):
    """Tileable smooth value noise, S x S, 0..1."""
    out = np.zeros((S, S)); amp = 1.0; tot = 0.0; rng = np.random.RandomState(seed)
    for o in range(octaves):
        n = cells * (2 ** o); g = rng.rand(n, n); xs = np.arange(S) * n / S; i0 = np.floor(xs).astype(int); t = xs - i0; t = t * t * (3 - 2 * t); i1 = (i0 + 1) % n
        a = g[np.ix_(i0, i0)]; b = g[np.ix_(i0, i1)]; c = g[np.ix_(i1, i0)]; d = g[np.ix_(i1, i1)]; ty = t[:, None]; tx = t[None, :]
        out += amp * ((a * (1 - tx) + b * tx) * (1 - ty) + (c * (1 - tx) + d * tx) * ty); tot += amp; amp *= pers
    out /= tot; return (out - out.min()) / (out.max() - out.min() + 1e-9)


def paint_idx(idx, ramp):
    r = np.array(PAL.ramp(ramp), np.uint8); img = np.zeros((S, S, 4), np.uint8); img[..., :3] = r[idx]; img[..., 3] = 255
    return Image.fromarray(img, 'RGBA').copy()


def stamp(img, design, x, y, ramp, legend=None, flip=False):
    """A small detail drawn by hand: rows of ramp steps ('.' leaves the ground). Wraps round the tile's edges."""
    a = img.load()
    for j, row in enumerate(design):
        cells = row.split()
        if flip: cells = cells[::-1]
        for i, ch in enumerate(cells):
            if ch == '.': continue
            rk, st = (legend[ch] if legend and ch in legend else (ramp, int(ch)))
            a[(x + i) % S, (y + j) % S] = tuple(PAL.col(rk, st)) + (255,)


# ---------------------------------------------------------------- the three zone grounds: plain, the world's tone does the rest
def steppe():
    """Golden olive grass, one step quieter than the tufts and flowers laid on it. A few long faint streaks where the wind has combed it
    (two pixels each, never a lone dot); everything else is a mark in a drift."""
    img = paint_idx(np.full((S, S), 4), 'grass_steppe')
    for k, (x, y) in enumerate(scatter(S, S, 5, 46, seed=601)):
        stamp(img, ["5 5 5 . .", ". . 5 5 5"] if k % 2 == 0 else ["5 5 5 5"], x, y, 'grass_steppe')
    return img


def desert():
    """Warm bright sand. Two long low ripples, one step either side of the sand (the lit crest over its shaded lee): the rest of the ripples,
    the stones and the bleached bits are marks laid in drifts, so the dunes are rippled in places and smooth in others."""
    img = paint_idx(np.full((S, S), 4), 'desert')
    rip = [". . 5 5 5 5 . . . . . .", "5 5 3 3 3 3 5 5 5 . . .", ". . . . . . 3 3 3 5 5 ."]
    for k, (x, y) in enumerate(scatter(S, S, 2, 60, seed=611)):
        stamp(img, rip, x, y, 'desert', flip=k % 2 == 1)
    return img


def barrens():
    """Red clay, baked hard. Two faint hairline cracks in the tile (each a dark line with its lit lip); the cracks, salt and bone that make
    the barrens what they are come as marks in drifts."""
    img = paint_idx(np.full((S, S), 4), 'barrens')
    cr = [". . . . . . 2 2", ". . . 2 2 2 6 .", "2 2 2 6 6 . . .", "6 6 . . . . . ."]
    for k, (x, y) in enumerate(scatter(S, S, 2, 60, seed=621)):
        stamp(img, cr, x, y, 'barrens', flip=k % 2 == 1)
    return img


# ---------------------------------------------------------------- laid stone: floors and walls
def laid(ramp, base, joint, seed, row_hs, widths, light=0.12, dark=0.12, stagger=True, light_step=None, dark_step=None):
    """A seamless S x S field of stones in rows: each stone one whole tone (most the base, some a step lighter or darker), two-pixel joints
    of one tone between them (along the top of each row and at the left end of each stone). Returns (idx, stones): stones lists each
    stone as (x, y, w, h) with x wrapping."""
    r = random.Random(seed); idx = np.full((S, S), base, int); stones = []
    assert sum(row_hs) == S, row_hs
    y = 0
    for h in row_hs:
        x = r.randint(0, widths[1]) if stagger else 0; start = x; pieces = []
        while x < start + S:
            w = r.randint(*widths)
            if x + w > start + S: w = start + S - x
            if w < widths[0] * 0.6 and pieces: pieces[-1] = (pieces[-1][0], pieces[-1][1] + w); x += w; continue
            pieces.append((x, w)); x += w
        for (px, w) in pieces:
            roll = r.random(); t = (light_step or base + 1) if roll < light else ((dark_step or base - 1) if roll < light + dark else base)
            for xx in range(px, px + w): idx[y:y + h, xx % S] = t
            for xx in (px, px + 1): idx[y:y + h, xx % S] = joint
            stones.append((px, y, w, h))
        idx[y:y + 2, :] = joint
        y += h
    return idx, stones


def chip(idx, stones, n, joint, seed, size=(2, 3)):
    """Knock a corner off n stones: the joint's tone fills a small stepped triangle at the corner."""
    r = random.Random(seed)
    for (px, py, w, h) in r.sample(stones, min(n, len(stones))):
        s = r.randint(*size); corner = r.choice(((0, 0), (1, 0), (0, 1), (1, 1)))
        for j in range(s):
            for i in range(s - j):
                xx = (px + 2 + i) if corner[0] == 0 else (px + w - 1 - i); yy = (py + 2 + j) if corner[1] == 0 else (py + h - 1 - j)
                idx[yy % S, xx % S] = joint


def crack(idx, pts, joint_step):
    """A crack across a stone: a one-pixel path in the joint's tone."""
    for i in range(len(pts) - 1):
        for (x, y) in line_pts(*pts[i], *pts[i + 1]): idx[y % S, x % S] = joint_step


def ruin_floor():
    """Old flagstones in warm grey stone, laid in rows of different depths, worn: corners knocked off, a few cracked, one or two gone and
    the dirt showing where they were. Calm enough to walk on: every stone is one tone."""
    idx, stones = laid('stone_warm', 3, 2, 701, [16, 14, 18, 12, 16, 20, 14, 18], (14, 30), light=0.12, dark=0.0)
    chip(idx, stones, 14, 2, 702)
    r = random.Random(703)
    for (px, py, w, h) in r.sample(stones, 6):                            # a crack from a joint into the stone
        x0 = px + 3 + r.randint(0, max(0, w - 8)); y0 = py + 2; crack(idx, [(x0, y0), (x0 + r.randint(-1, 2), y0 + h // 2), (x0 + r.randint(0, 3), y0 + h - 3)], 2)
    img = paint_idx(idx, 'stone_warm'); a = img.load(); sd = PAL.ramp('sand')
    for (px, py, w, h) in r.sample(stones, 3):                            # sand blown in along a joint
        L = r.randint(8, 13); x0 = px + r.randint(2, max(3, w - L - 2))
        for i in range(L):
            for yy in (py, py + 1): a[(x0 + i) % S, yy % S] = tuple(sd[3] if i not in (0, L - 1) else sd[2]) + (255,)
    return img


def tomb_floor():
    """A tomb's floor: big square sandstone slabs, laid true (no stagger), a few a step lighter or darker, a few corners worn away and
    sand blown into two of the joints."""
    idx, stones = laid('sandstone', 3, 2, 711, [32, 32, 32, 32], (30, 34), light=0.10, dark=0.0, stagger=True)
    chip(idx, stones, 8, 2, 712, size=(2, 4))
    r = random.Random(713)
    for (px, py, w, h) in r.sample(stones, 4):
        x0 = px + 4 + r.randint(0, w - 12); y0 = py + 2; crack(idx, [(x0, y0), (x0 + r.randint(1, 5), y0 + r.randint(6, 12)), (x0 + r.randint(3, 9), y0 + r.randint(14, h - 4))], 2)
    img = paint_idx(idx, 'sandstone'); a = img.load(); ds = PAL.ramp('desert')
    for (px, py, w, h) in r.sample(stones, 2):                            # sand drifted along a joint
        L = r.randint(8, 14); x0 = px + r.randint(2, max(3, w - L - 2))
        for i in range(L):
            for yy in (py, py + 1): a[(x0 + i) % S, yy % S] = tuple(ds[5] if i not in (0, L - 1) else ds[4]) + (255,)
    return img


def layered(ramp, bands, seed, wobble=2.0):
    """Seamless strata: bands [(rows, step)] summing to S, stacked down the tile. The whole stack swells gently across the tile (periodic, so
    it tiles), each edge wanders a little more on its own, and no band is ever thinner than two rows (edges never cross)."""
    r = random.Random(seed); xs = np.arange(S)
    g1, g2 = r.uniform(0, 6.28), r.uniform(0, 6.28)
    shared = wobble * np.sin(2 * np.pi * xs / S + g1) + wobble * 0.5 * np.sin(2 * np.pi * xs * 2 / S + g2)
    tops = []; y = 0
    for (rows, st) in bands:
        dev = 0.9 * np.sin(2 * np.pi * xs * r.choice((1, 2, 3)) / S + r.uniform(0, 6.28))
        tops.append(y + shared + dev); y += rows
    assert y == S, y
    tops = np.round(np.array(tops)).astype(int)
    for k in range(1, len(tops)): tops[k] = np.maximum(tops[k], tops[k - 1] + 2)
    tops[-1] = np.minimum(tops[-1], tops[0] + S - 2)
    idx = np.zeros((S, S), int)
    for xx in range(S):
        for k in range(len(bands)):
            t0 = tops[k][xx]; t1 = tops[k + 1][xx] if k + 1 < len(bands) else tops[0][xx] + S
            for yy in range(t0, t1): idx[yy % S, xx] = bands[k][1]
    return idx


def ruin_wall():
    """Rough grey stone laid in flat slabs, the steppe's scarps and crags (and so the walls of the barrow and the caves under it, the old
    ruins, and the city wall): irregular stones, longer than tall, each one tone, a few a step lighter, set with two-pixel dark joints. As a
    cliff it reads as layered rock; as a wall, as old dry-stone masonry. Drawn a step dimmer than the floors."""
    # 0.92.1: the stones laid in courses (rows of long stones, each row's joints offset from the next), each with a lit top edge and a
    # shaded foot, so it reads as stacked masonry and layered rock and not as paving seen from above.
    r = random.Random(721); pts = []; y0 = 0
    for j, hgt in enumerate((14, 18, 12, 20, 16, 14, 18, 16)):          # courses of uneven height, like layered rock and rubble walling (sums to 128)
        n = r.choice((3, 4, 4, 5)); off = r.uniform(0, S / n)
        for i in range(n): pts.append(((off + i * S / n + r.uniform(-5, 5)) % S, y0 + hgt / 2.0 + r.uniform(-1.0, 1.0), r.uniform(2.0, 3.8) * hgt / 16.0, hgt))
        y0 += hgt
    yy, xx = np.mgrid[0:S, 0:S]; best = np.full((S, S), 1e9); second = np.full((S, S), 1e9); owner = np.zeros((S, S), int); rely = np.zeros((S, S))
    for k, (px, py, sx, _h) in enumerate(pts):
        dx = (xx - px + S / 2) % S - S / 2; dy = (yy - py + S / 2) % S - S / 2; d = np.sqrt((dx / sx) ** 2 + dy ** 2)
        closer = d < best; second = np.where(closer, best, np.minimum(second, d)); owner = np.where(closer, k, owner); best = np.where(closer, d, best); rely = np.where(closer, dy, rely)
    tone = [3 if r.random() < 0.08 else 2 for _ in pts]
    idx = np.array(tone)[owner]
    half = np.array([q[3] / 2.0 for q in pts])[owner]
    idx[(rely < -(half - 3.0)) & (idx == 2)] = 3                         # the lit top edge of each stone (two pixels)
    idx[rely > half - 2.5] = 1                                           # its shaded foot, into the joint below
    idx[(second - best) < 1.6] = 1                                       # the joints: where two stones nearly meet (about two pixels wide)
    return paint_idx(idx, 'stone')


def wall_sandstone():
    """Layered sandstone, as the wind has cut it: the dunes' cliffs and the Wadi's walls (and so the tomb and the caves dug into them).
    Bands of a few rows to a dozen, each one tone and wandering a little, a darker seam here and there, and a few cracks down through the
    layers. A step dimmer than the sand, so the open ground leads."""
    bands = [(9, 2), (4, 3), (12, 2), (3, 1), (10, 3), (14, 2), (5, 3), (8, 2), (3, 1), (13, 3), (11, 2), (4, 3), (10, 2), (3, 1), (9, 3), (10, 2)]
    idx = layered('sandstone', bands, 731, wobble=1.6)
    r = random.Random(733)
    for (x0, y0) in scatter(S, S, 5, 40, seed=734):                      # cracks down through a few layers
        L = r.randint(10, 22); pts = [(x0, y0)]
        for k in range(3): pts.append((pts[-1][0] + r.choice((-1, 0, 1)), pts[-1][1] + L // 3))
        crack(idx, pts, 1)
    return paint_idx(idx, 'sandstone')


def wall_bone():
    """The Bone Barrens' red rock, full of the bones of whatever died here (the mesas, the Red Wall, and the Ossuary the pickers dug into
    it): layers of baked red clay a step and two darker than the ground, with long bones, ribs and skulls weathering out of them. Old bone,
    gone a warm grey, dark earth round each; every tone at least two pixels deep so nothing reads as noise."""
    bands = [(8, 3), (5, 2), (11, 3), (4, 1), (9, 2), (13, 3), (6, 2), (10, 3), (4, 1), (12, 2), (7, 3), (9, 2), (5, 3), (12, 2), (4, 1), (9, 3)]
    idx = layered('barrens', bands, 741, wobble=1.8)
    img = paint_idx(idx, 'barrens'); a = img.load(); bone = PAL.ramp('bark_pale'); dk = PAL.ramp('barrens')[0]
    def put(x, y, c): a[x % S, y % S] = tuple(c) + (255,)
    def draw(design, x, y):
        L = {'b': bone[3], 'c': bone[2], 'k': dk}                         # no outline: the rock round a bone is its edge (ground tiles are not outlined)
        for j, row in enumerate(design):
            for i, ch in enumerate(row.split()):
                if ch in L: put(x + i, y + j, L[ch])
    LONG = [". a a a . . . . . . . . . . . . a a a .", "a b b b a a a a a a a a a a a a b b b a", "a b b b b b b b b b b b b b b b b b c a",
            "a c c c c c c c c c c c c c c c c c c a", "a c c c a a a a a a a a a a a a c c c a", ". a a a . . . . . . . . . . . . a a a ."]
    SHORT = [". a a a . . . . . . . a a a .", "a b b b a a a a a a a b b b a", "a b b b b b b b b b b b b c a", "a c c c c c c c c c c c c c a",
             "a c c c a a a a a a a c c c a", ". a a a . . . . . . . a a a ."]
    SKULL = [". . a a a a a a a a . .", ". a b b b b b b b b a .", "a b b b b b b b b b b a", "a b b b b b b b b b b a", "a c c k k c c k k c c a",
             "a c c k k c c k k c c a", "a c c c c k k c c c c a", ". a c c c k k c c c a .", ". . a c c c c c c a . .", ". . a c c c c c c a . .", ". . . a a a a a a . . ."]
    RIB = [". . . . . . a a a a a a . . . .", ". . . . a a b b b b b b a a . .", ". . a a b b c c c c c c b b a .", ". a b b c c a a a a a a c c b a",
           "a b c c a a . . . . . . a a c a", "a c c a . . . . . . . . . a c a", "a c a . . . . . . . . . . . a .", ". a . . . . . . . . . . . . . ."]
    r = random.Random(745)
    spots = scatter(S, S, 7, 36, seed=746)                               # 0.92.1: fewer, so the tile's 128 px repeat does not show (13 with two skulls made a visible pattern)
    for k, (x, y) in enumerate(spots):
        d = [LONG, SHORT, SKULL, RIB, SHORT, LONG, RIB][k % 7]
        if r.random() < 0.5 and d in (LONG, SHORT, RIB): d = [row[::-1] for row in d]
        draw(d, x, y)
    return img


# ---------------------------------------------------------------- marks on the ground, laid in drifts (World._decals)
# Each mark is drawn pixel by pixel: '.' leaves the ground, a digit is a step of the mark's own ground ramp, a letter is named in its legend.
# Light from the top left; a mark sits on the ground with a pixel or two of the ground's own darker step under it.
STONE = {'a': ('stone_warm', 5), 'b': ('stone_warm', 4), 'c': ('stone_warm', 3), 'd': ('stone_warm', 2)}
SAND_ST = {'a': ('sandstone', 5), 'b': ('sandstone', 4), 'c': ('sandstone', 3), 'd': ('sandstone', 2)}
CLAY = {'a': ('clay', 5), 'b': ('clay', 4), 'c': ('clay', 3), 'd': ('clay', 2)}
BONE = {'B': ('fur_cream', 4), 'b': ('fur_cream', 3), 'n': ('fur_cream', 2), 'N': ('fur_cream', 1)}
STRAW = {'S': ('straw', 4), 's': ('straw', 3), 't': ('straw', 2), 'T': ('straw', 1)}
MARKS = {   # name: (zone ground ramp, rows, legend, flower?)
    # ---- the steppe: golden grass bent by the wind (every tuft leans the same way), combed streaks, seed heads, wildflowers, a burrow
    'st_tuft1': ('grass_steppe', [". . . . . S .", ". . . S . s S", ". S . s S . s", "S s S t s . .", "s t t t . . .", ". 3 3 2 . . ."], STRAW, False),
    'st_tuft2': ('grass_steppe', [". . . . . . 7 . .", ". . . 7 . 7 6 . 7", ". 7 . 6 7 6 . 7 6", "7 6 7 6 6 . 7 6 .", "6 5 6 5 5 6 6 . .", ". 3 5 3 3 5 3 . .", ". . 2 2 2 2 . . ."], {}, False),
    'st_tuft3': ('grass_steppe', [". . . . S S", ". . S S s .", ". S s s s S", "S s t t s .", "s t 3 3 . .", ". 2 2 . . ."], STRAW, False),
    'st_tuft4': ('grass_steppe', [". . . . 7 .", ". . 7 7 6 .", ". 7 6 6 . .", "7 6 5 . 7 7", "6 5 5 7 6 .", ". 3 3 5 3 .", ". . 2 2 . ."], {}, False),
    'st_streak': ('grass_steppe', [". . . 6 6 6 6 . . . . .", "6 6 6 5 5 5 5 6 6 6 . .", ". . . 3 3 3 3 5 5 5 6 6", ". . . . . . . 3 3 3 . ."], {}, False),
    'st_seeds': ('grass_steppe', [". S S . . S S .", ". s s . S s . .", ". . t . s . . .", ". . t s . . . .", ". 3 t t 3 . . .", ". . 2 2 . . . ."], STRAW, False),
    'st_burrow': ('grass_steppe', [". . . 6 6 6 . . .", ". 6 6 c c c 6 6 .", "6 c c d k d c c 6", "c c d k k k d c c", "3 c c d d d c c 3", ". 3 3 c c c 3 3 .", ". . . 3 3 3 . . ."], {'k': ('soil', 2), 'd': ('soil', 3), 'c': ('dirt', 4)}, False),
    'st_pebbles': ('grass_steppe', [". a b . . . .", "a b c . . . .", ". d 3 . a b .", ". . . a b c d", ". . . . 3 3 ."], STONE, False),
    'st_daisy': ('grass_steppe', [". W W . . . . .", "W W y W . W W .", ". W W 3 W W y W", ". . 3 . . W W 3", ". . 2 . . . 3 .", ". . . . . . 2 ."], {'W': ('petal_white', 3), 'y': ('petal_yellow', 3)}, True),
    'st_gold': ('grass_steppe', [". Y Y . . . .", "Y Y y . Y Y .", ". y 3 Y Y y .", ". . 3 . y 3 .", ". . 2 . . 2 ."], {'Y': ('petal_yellow', 4), 'y': ('petal_yellow', 2)}, True),
    'st_thistle': ('grass_steppe', [". V V . . . .", "V V v . . . .", ". G G . V V .", ". . 3 V V v .", ". . 3 . G G .", ". . 2 . . 3 .", ". . . . . 2 ."], {'V': ('petal_violet', 3), 'v': ('petal_violet', 2), 'G': ('reed', 2)}, True),
    # ---- the desert: ripples in the sand (the lit crest over its shaded lee), a small crescent dune, pebbles, a dry twig, a bit of old bone
    'de_rip1': ('desert', [". . . 5 5 5 5 . . . . . . . .", "5 5 5 3 3 3 3 5 5 5 5 . . . .", ". . . . . . . 3 3 3 3 5 5 5 .", ". . . . . . . . . . . 3 3 3 ."], {}, False),
    'de_rip2': ('desert', [". . 5 5 5 5 . . . . .", "5 5 3 3 3 3 5 5 . . .", ". . . . . . 3 3 5 5 .", ". . . 5 5 5 . . 3 3 .", ". 5 5 3 3 3 5 5 . . .", "5 3 3 . . . 3 3 5 5 .", ". . . . . . . . 3 3 ."], {}, False),
    'de_rip3': ('desert', [". . 5 5 5 . . .", "5 5 3 3 3 5 5 .", ". . . . . 3 3 ."], {}, False),
    'de_rip4': ('desert', [". . . . . . 5 5 5 5 . . . . . .", ". . . 5 5 5 3 3 3 3 5 5 . . . .", "5 5 5 3 3 3 . . . . 3 3 5 5 5 .", ". . . . . . . . . . . . 3 3 3 ."], {}, False),
    'de_dune': ('desert', [". . . . 6 6 6 6 . . . .", ". . 6 6 5 5 5 5 6 6 . .", ". 6 5 5 5 3 3 5 5 5 6 .", "6 5 5 3 3 . . 3 3 5 5 6", "3 3 3 . . . . . . 3 3 3"], {}, False),
    'de_pebbles': ('desert', [". a b . . . .", "a b c . . . .", ". d 3 . a b .", ". . . a c d .", ". . . . 3 3 ."], SAND_ST, False),
    'de_twig': ('desert', [". . . . . . T .", ". . . . . T s .", ". . T T t 3 . .", "T t 3 3 . . . .", "3 . . . . . . ."], STRAW, False),
    'de_bone': ('desert', [". n n . . . . . .", "n n N n n n n n .", ". N 3 N N N n N N", ". . . 3 3 3 . 3 3"], BONE, False),
    # ---- the barrens: cracks in the baked clay (a dark line, its lit lip on the upper left), a net of them, a crust of salt, grit, a dead stalk
    'ba_crack1': ('barrens', [". . . . . . . . . . 6 2", ". . . . . . . 6 6 6 2 .", ". . . . 6 6 6 2 2 2 . .", ". 6 6 6 2 2 2 . . 6 . .", "6 2 2 2 . . . . . 2 . .", "2 . . . . . . . . . . ."], {}, False),
    'ba_crack2': ('barrens', [". . . . 6 . . . . . . . . .", ". . . 6 2 . . . . . . 6 . .", "6 6 6 2 . 6 6 6 6 6 6 2 . .", "2 2 2 . . 2 2 2 2 2 2 . 6 .", ". . . . . . . 6 2 . . 6 2 .", ". . . . . . 6 2 . . . 2 . .", ". . . . . . 2 . . . . . . ."], {}, False),
    'ba_crack3': ('barrens', [". . . . 6 6", ". 6 6 6 2 2", "6 2 2 2 . .", "2 . . . . ."], {}, False),
    'ba_cells': ('barrens', [". . . . . . . . . . 6 2 . .", ". . . . . . . . 6 6 2 . . .", ". . 6 6 6 . . 6 2 2 . . . .", "6 6 2 2 2 6 6 2 . . . 6 6 2", "2 2 . . . 2 . 6 6 6 6 2 2 .", ". . . . . . . 2 2 . . . . .", ". . . . . . . . 6 2 . . . .", ". . . . . . . . 2 . . . . ."], {}, False),
    'ba_salt': ('barrens', [". . w w w w . .", ". w W W W W w .", "w W W W w w w 3", ". 3 3 w w 3 3 .", ". . . 3 3 . . ."], {'W': ('salt', 1), 'w': ('salt', 0)}, False),
    'ba_bone': ('barrens', [". n . . . . . n .", "n n n n n n n N n", ". N N N N N N N .", ". . 3 . . . . 3 ."], BONE, False),
    'ba_grit': ('barrens', [". a b . . . .", "a b c . . . .", ". d 3 . a b .", ". . . a c d .", ". . . . 3 3 ."], CLAY, False),
    'ba_stalk': ('barrens', [". . T . . T .", ". T s . T t .", ". . t . t . .", ". . 3 t 3 . .", ". . 2 2 2 . ."], STRAW, False),
    # ---- bigger marks: a crescent dune and a dune ridge (lit windward slope, sharp crest, shaded lee), the steppe combed flat by the wind,
    # and a long rift in the barrens' clay
    'de_barchan': ('desert', [". . . . . . . . . . . 6 6 6 6 6 6 . . . . . . . . . . . . . . .",
                              ". . . . . . . . 6 6 6 5 5 5 5 5 5 6 6 6 . . . . . . . . . . . .",
                              ". . . . . 6 6 5 5 5 5 5 5 5 5 5 5 5 5 5 6 6 . . . . . . . . . .",
                              ". . . 6 6 5 5 5 5 5 5 5 5 5 5 5 5 5 5 5 5 5 6 6 . . . . . . . .",
                              ". 6 6 5 5 5 5 5 5 5 5 6 6 6 6 6 6 6 5 5 5 5 5 5 6 6 . . . . . .",
                              "6 5 5 5 5 5 5 5 6 6 6 3 3 3 3 3 3 3 6 6 6 5 5 5 5 5 6 6 . . . .",
                              "3 3 5 5 5 5 6 6 3 3 3 3 3 3 3 3 3 3 3 3 3 6 6 5 5 5 5 5 6 . . .",
                              ". . 3 3 5 6 3 3 3 3 . . . . . . . . . 3 3 3 3 6 5 5 5 5 5 6 . .",
                              ". . . . 3 3 3 . . . . . . . . . . . . . . . . 3 3 6 5 5 5 5 6 .",
                              ". . . . . . . . . . . . . . . . . . . . . . . . . 3 3 3 3 3 3 3"], {}, False),
    'de_ridge': ('desert', [". . . . . . . . . 6 6 6 6 6 . . . . . . . . . . . .",
                            ". . . . . . 6 6 6 5 5 5 5 5 6 6 6 . . . . . . . . .",
                            ". . . 6 6 6 5 5 5 5 5 5 5 5 5 5 5 6 6 6 . . . . . .",
                            "6 6 6 5 5 5 5 5 5 5 6 6 6 6 5 5 5 5 5 5 6 6 6 . . .",
                            "3 3 3 3 5 5 5 6 6 6 3 3 3 3 6 6 6 5 5 5 5 5 5 6 6 .",
                            ". . . . 3 3 3 3 3 3 . . . . 3 3 3 3 3 3 3 3 3 3 3 3"], {}, False),
    'st_sweep': ('grass_steppe', [". . . . . 6 6 6 6 6 6 . . . . . . . . . . . .", ". . 6 6 6 5 5 5 5 5 5 6 6 6 6 6 . . . . . . .",
                                  "6 6 5 5 5 3 3 3 3 3 3 5 5 5 5 5 6 6 6 6 . . .", ". . 3 3 3 . . . . . . 3 3 3 3 3 5 5 5 5 6 6 .",
                                  ". . . . . . . . . . . . . . . . 3 3 3 3 5 5 6", ". . . . . . . . . . . . . . . . . . . . 3 3 3"], {}, False),
    'ba_rift': ('barrens', [". . . . . . . . . . . . . . . . . . . 6 2 .", ". . . . . . . . . . . . . . . . 6 6 6 2 . .",
                            ". . . . . . . . . . . . 6 6 6 6 2 2 2 . . .", ". . . . . . . . . 6 6 6 2 2 2 2 . . . . . .",
                            ". . . . . 6 6 6 6 2 2 2 . . . . 6 . . . . .", ". . 6 6 6 2 2 2 2 . . . . . . . 2 . . . . .",
                            "6 6 2 2 2 . . . 6 . . . . . . . . . . . . .", "2 2 . . . . . . 2 . . . . . . . . . . . . .",
                            ". . . . . . . 6 2 . . . . . . . . . . . . .", ". . . . . . . 2 . . . . . . . . . . . . . ."], {}, False),
}
LISTS = {         # which marks each zone's list lays (a name twice is twice as common); flowers ("f") come one kind to a drift
    'steppe': ['st_tuft1', 'st_tuft2', 'st_tuft3', 'st_tuft4', 'st_tuft1', 'st_tuft3', 'st_streak', 'st_sweep', 'st_sweep', 'st_seeds', 'st_pebbles', 'st_burrow', 'st_daisy', 'st_gold', 'st_thistle'],
    'desert': ['de_rip1', 'de_rip2', 'de_rip3', 'de_rip4', 'de_rip1', 'de_rip2', 'de_rip4', 'de_dune', 'de_barchan', 'de_ridge', 'de_ridge', 'de_pebbles', 'de_twig', 'de_bone'],
    'barrens': ['ba_crack1', 'ba_crack2', 'ba_crack3', 'ba_cells', 'ba_crack1', 'ba_crack2', 'ba_cells', 'ba_rift', 'ba_rift', 'ba_salt', 'ba_bone', 'ba_grit', 'ba_stalk'],
}


def draw_mark(name):
    base, rows, legend, _ = MARKS[name]; cells = [r.split() for r in rows]; gh = len(cells); gw = max(len(r) for r in cells)
    im = Image.new('RGBA', (gw, gh)); a = im.load()
    for j, row in enumerate(cells):
        for i, ch in enumerate(row):
            if ch == '.': continue
            rk, st = legend[ch] if ch in legend else (base, int(ch))
            a[i, j] = tuple(PAL.col(rk, st)) + (255,)
    return im


def decals():
    """Draw every mark into world-3's row of decals.png (packed left to right, 2 px apart, feet on the row's floor) and write the zones' lists
    into data/decals.json (other lists untouched)."""
    atlas = Image.open(P('assets/world/decals.png')).convert('RGBA')
    if atlas.height < DECAL_Y + 16:
        big = Image.new('RGBA', (atlas.width, DECAL_Y + 16)); big.paste(atlas, (0, 0)); atlas = big
    atlas.paste(Image.new('RGBA', (atlas.width, 16)), (0, DECAL_Y))
    rects = {}; out = []; ims = {n: draw_mark(n) for n in MARKS}
    tall = [n for n in MARKS if ims[n].height > 8]; short = [n for n in MARKS if ims[n].height <= 8]
    x = 0
    for name in tall:                                                   # the taller marks stand the row's full height, from the left
        im = ims[name]; y = DECAL_Y + 16 - im.height; atlas.alpha_composite(im, (x, y)); rects[name] = [x, y, im.width, im.height]; x += im.width + 2
    lanes = [x, x]                                                      # the short ones in two lanes of 8 rows, one over the other
    for name in short:
        im = ims[name]; k = 0 if lanes[0] <= lanes[1] else 1; y = DECAL_Y + 8 * (k + 1) - im.height
        atlas.alpha_composite(im, (lanes[k], y)); rects[name] = [lanes[k], y, im.width, im.height]; lanes[k] += im.width + 2
    assert max(lanes) <= atlas.width + 2, 'world-3 decal row is full (%d)' % max(lanes)
    for name in MARKS:
        if MARKS[name][3]: rects[name] = rects[name] + ['f']
        out.append((name, ims[name]))
    atlas.save(P('assets/world/decals.png'))
    dj = load_json('data/decals.json')
    for z, names in LISTS.items(): dj[z] = [rects[n] for n in names]
    json.dump(dj, open(P('data/decals.json'), 'w'))
    return out


TILES = {'steppe': steppe, 'desert': desert, 'barrens': barrens, 'ruin_floor': ruin_floor, 'tomb_floor': tomb_floor,
         'ruin_wall': ruin_wall, 'wall_sandstone': wall_sandstone, 'wall_bone': wall_bone}
RIM = {'steppe': ('grass_steppe', 2), 'desert': ('desert', 2), 'barrens': ('barrens', 2), 'ruin_floor': ('stone_warm', 1), 'tomb_floor': ('sandstone', 1),
       'ruin_wall': ('stone', 1), 'wall_sandstone': ('sandstone', 1), 'wall_bone': ('soil', 1)}


def install(only=None):
    order = load_json('data/ground.json')['order']; gimg = Image.open(P('assets/world/ground.png')).convert('RGBA'); made = {}
    for k, fn in TILES.items():
        if only and k not in only: continue
        im = fn(); made[k] = im; gimg.paste(im, (order.index(k) * S, 0))
    gimg.save(P('assets/world/ground.png'))
    gj = load_json('data/ground.json')
    for k in made: gj['rim'][k] = rgbhex(PAL.col(*RIM[k]))
    save_json('data/ground.json', gj)
    marks = decals() if not only or 'decals' in only else []
    rows = []
    for k, im in made.items():
        r = report(im, PAL, 'tile', k); rows.append(r); print(report_line(r)); tile_preview(im, os.path.join(OUT, 'tile_%s.png' % k), 3, 2)
    for k, im in marks:
        r = report(im, PAL, 'decal', k); rows.append(r); print(report_line(r))
    return made, marks, rows


def sheets(made, marks):
    """Before | after of each tile (2 x 2 repeats, 2x) and the marks at 6x on their own ground; and a mock of each zone's ground."""
    gb = json.load(open(os.path.join(BASE, 'data/ground.json')))['order']; ib = Image.open(os.path.join(BASE, 'assets/world/ground.png')).convert('RGBA')
    def rep(t):
        r = Image.new('RGBA', (256, 256))
        for y in (0, 128):
            for x in (0, 128): r.paste(t, (x, y))
        return r
    items = [(k, rep(ib.crop((gb.index(k) * 128, 0, gb.index(k) * 128 + 128, 128))), rep(im)) for k, im in made.items()]
    pairs_sheet(items, os.path.join(OUT, 'cmp_ground_2x.png'), scale=2, cols=2, title='Drylands grounds, each tile repeated 2 x 2, 2x: before (0.91) | after (0.92)')
    for z, ramp in (('steppe', 'grass_steppe'), ('desert', 'desert'), ('barrens', 'barrens')):
        ms = [(n, im) for n, im in marks if MARKS[n][0] == ramp]
        if ms: sheet(ms, os.path.join(OUT, 'marks_%s.png' % z), scale=6, cols=8, bg=PAL.col(ramp, 4))
    for z in ('steppe', 'desert', 'barrens'):
        if z not in made: continue
        ms = [(draw_mark(n), MARKS[n][3]) for n in LISTS[z]]
        mock_ground(made[z], ms).resize((1280, 720), Image.NEAREST).save(os.path.join(OUT, 'mock_%s.png' % z))


if __name__ == '__main__':
    only = sys.argv[1:] or None
    made, marks, rows = install(only)
    sheets(made, marks)
