# 0.92.0: the Tidelands' ground (world-2). The open grounds are plain tiles on the palette's ground ramps (World.TONE gives them their large
# lighter and darker patches, ART_GUIDE section 6): beach sand, Mirefen's bog grass, Sporehollow's moss. Their small details are marks laid in
# drifts (data/decals.json "coast", "swamp", "fungal"; the cells are the world-2 row of decals.png at y 74). The rock of the region's caves,
# which also stands above ground as each zone's ridges and cliffs (World.rock_g), is drawn as rounded stones lit from the top left, so the
# RELIEF shader can stand it up as a cliff face and dim its top: the coast's wet sea rock with barnacles (wall_grotto) and the wet slabs of
# its cave floors (wet_rock), Mirefen's mud bank with roots and moss (wall_mud), Sporehollow's dark rock grown over with moss and mycelium
# (wall_fungus), and the Thornroot Warren's earth bound with roots (wall_root). Run from art_src:  python3 art92_world2_ground.py
from art92_world2_common import *
from scipy import ndimage

S = 128
GROUNDS = ['sand', 'swamp', 'fungal', 'wet_rock', 'wall_mud', 'wall_grotto', 'wall_fungus', 'wall_root']


# ---------------------------------------------------------------- tileable helpers
def tnoise(cells, seed, octaves=2, pers=0.45):
    """Tileable smooth value noise, S x S, 0..1."""
    out = np.zeros((S, S)); amp = 1.0; tot = 0.0; rng = np.random.RandomState(seed)
    for o in range(octaves):
        n = cells * (2 ** o); g = rng.rand(n, n); xs = np.arange(S) * n / S; i0 = np.floor(xs).astype(int); t = xs - i0; t = t * t * (3 - 2 * t); i1 = (i0 + 1) % n
        a = g[np.ix_(i0, i0)]; b = g[np.ix_(i0, i1)]; c = g[np.ix_(i1, i0)]; d = g[np.ix_(i1, i1)]; ty = t[:, None]; tx = t[None, :]
        out += amp * ((a * (1 - tx) + b * tx) * (1 - ty) + (c * (1 - tx) + d * tx) * ty); tot += amp; amp *= pers
    out /= tot; return (out - out.min()) / (out.max() - out.min() + 1e-9)


def voronoi(pts, stretch=(1.0, 1.0), warp=None):
    """Tileable Voronoi: for each pixel the nearest point's index, and the gap to the second nearest (small on a border)."""
    yy, xx = np.mgrid[0:S, 0:S].astype(float)
    if warp is not None: xx = xx + warp[0]; yy = yy + warp[1]
    best = np.full((S, S), 1e9); second = np.full((S, S), 1e9); lab = np.zeros((S, S), int)
    for i, (px, py) in enumerate(pts):
        dx = (xx - px + S / 2) % S - S / 2; dy = (yy - py + S / 2) % S - S / 2
        d = np.sqrt((dx * stretch[0]) ** 2 + (dy * stretch[1]) ** 2)
        closer = d < best
        second = np.where(closer, best, np.minimum(second, d)); lab = np.where(closer, i, lab); best = np.where(closer, d, best)
    return lab, second - best


def roll(a, dy, dx): return np.roll(np.roll(a, dy, 0), dx, 1)


def paint(idx, ramp):
    r = np.array(PAL.ramp(ramp), np.uint8); img = np.zeros((S, S, 4), np.uint8); img[..., :3] = r[np.clip(idx, 0, len(r) - 1)]; img[..., 3] = 255
    return Image.fromarray(img, 'RGBA').copy()


def paint_multi(layers):
    """layers: list of (mask, ramp, idx_array_or_int) painted in order."""
    img = np.zeros((S, S, 4), np.uint8); img[..., 3] = 255
    for m, ramp, idx in layers:
        r = np.array(PAL.ramp(ramp), np.uint8); v = idx if np.ndim(idx) else np.full((S, S), idx)
        img[m, :3] = r[np.clip(v[m], 0, len(r) - 1)]
    return Image.fromarray(img, 'RGBA').copy()


def stamp(a, design, x, y, legend, base=None, flip=False):
    """A hand-designed detail drawn into an RGBA array (wrapping): rows of characters, '.' leaves what is there; a digit is a step of
    `base`; a letter is named in `legend` as (ramp, step)."""
    for j, row in enumerate(design):
        cells = row.split()
        if flip: cells = cells[::-1]
        for i, ch in enumerate(cells):
            if ch == '.': continue
            ramp, st = legend[ch] if ch in legend else (base, int(ch))
            a[(y + j) % S, (x + i) % S, :3] = PAL.col(ramp, st); a[(y + j) % S, (x + i) % S, 3] = 255


def clean_tile(img, passes=2):
    """Lone pixels (no same-colour 8-neighbour, wrapping) take their most common neighbour: tiles must read as clean clusters."""
    a = np.array(img); key = (a[..., 0].astype(np.int64) << 16) | (a[..., 1].astype(np.int64) << 8) | a[..., 2]
    for _ in range(passes):
        same = np.zeros((S, S), int)
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                if dx or dy: same += roll(key, dy, dx) == key
        lone = np.argwhere(same == 0)
        if not len(lone): break
        for (y, x) in lone:
            votes = {}
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    if dx or dy:
                        k = key[(y + dy) % S, (x + dx) % S]; votes[k] = votes.get(k, 0) + 1
            k = max(votes, key=votes.get); key[y, x] = k
            a[y, x, 0] = (k >> 16) & 255; a[y, x, 1] = (k >> 8) & 255; a[y, x, 2] = k & 255
    return Image.fromarray(a, 'RGBA').copy()


def degrain(img, passes=2, keep=()):
    """A pixel that differs from five or more of its eight neighbours, where four or more of them share one colour, takes that colour:
    the busy pixels where three tones meet go, the shapes stay. `keep`: colours left alone (barnacles, caps)."""
    a = np.array(img); key = (a[..., 0].astype(np.int64) << 16) | (a[..., 1].astype(np.int64) << 8) | a[..., 2]
    keepk = {(c[0] << 16) | (c[1] << 8) | c[2] for c in keep}
    for _ in range(passes):
        nbs = [roll(key, dy, dx) for dy in (-1, 0, 1) for dx in (-1, 0, 1) if dx or dy]
        diff = sum((n != key).astype(int) for n in nbs)
        ys, xs = np.nonzero(diff >= 5)
        changed = 0
        for y, x in zip(ys, xs):
            if int(key[y, x]) in keepk: continue
            votes = {}
            for n in nbs: k = int(n[y, x]); votes[k] = votes.get(k, 0) + 1
            k, v = max(votes.items(), key=lambda kv: kv[1])
            if v >= 4 and k != key[y, x]: key[y, x] = k; changed += 1
        if not changed: break
    a[..., 0] = (key >> 16) & 255; a[..., 1] = (key >> 8) & 255; a[..., 2] = key & 255
    return Image.fromarray(a, 'RGBA').copy()


# ---------------------------------------------------------------- the open grounds: plain
def plain(ramp, step):
    return paint(np.full((S, S), step), ramp)

def sand(): return plain('sand', 4)                  # the beach: clean pale sand; ripples, shells and wrack are marks in drifts ("coast")
def swamp(): return plain('grass_swamp', 4)          # Mirefen: dark olive bog grass; puddles, tussocks, sedge and bog flowers are marks ("swamp")
def fungal(): return plain('moss_fungal', 4)         # Sporehollow: dark teal moss; mycelium, tiny caps and puffballs are marks ("fungal")


# ---------------------------------------------------------------- rock: rounded boulders packed together, lit from the top left
from artkit import LIGHT

def domes(seed, n, rmin, rmax, min_d, squash=0.8):
    """A height field of rounded boulders (each a dome; where two meet, the higher wins, so the seam between them is crisp). Tileable.
    Returns the height and which boulder each pixel belongs to."""
    pts = scatter(S, S, n, min_d, seed=seed); r = random.Random(seed + 5)
    yy, xx = np.mgrid[0:S, 0:S].astype(float) + 0.5
    h = np.zeros((S, S)); lab = np.full((S, S), -1); info = []
    for i, (px, py) in enumerate(pts):
        rx = r.uniform(rmin, rmax); ry = rx * squash * r.uniform(0.85, 1.1)
        dx = (xx - px + S / 2) % S - S / 2; dy = (yy - py + S / 2) % S - S / 2
        q = 1 - (dx / rx) ** 2 - (dy / ry) ** 2
        d = np.where(q > 0, rx * np.sqrt(np.clip(q, 0, 1)), -1)
        better = d > h
        lab = np.where(better, i, lab); h = np.where(better, d, h); info.append((px, py, rx, ry))
    return h, lab, info


def shade(h, cuts, first=1, strength=0.7):
    """Light a height field from the top left and cut it into ramp steps at the given thresholds."""
    hp = np.pad(h, 1, mode='wrap')
    gx = (hp[1:-1, 2:] - hp[1:-1, :-2]) / 2; gy = (hp[2:, 1:-1] - hp[:-2, 1:-1]) / 2
    n = np.stack([-gx * strength, -gy * strength, np.ones_like(gx)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True)
    lit = np.clip(n @ LIGHT, 0, 1)
    return np.searchsorted(np.array(cuts), lit, side='right') + first, lit


def majority(idx, passes=2):
    """Round off ragged tone edges: a pixel takes the tone that six or more of its 3 x 3 block share (wrapping)."""
    for _ in range(passes):
        vals = np.unique(idx); votes = np.stack([sum(roll((idx == v).astype(int), dy, dx) for dy in (-1, 0, 1) for dx in (-1, 0, 1)) for v in vals])
        win = vals[votes.argmax(0)]; idx = np.where(votes.max(0) >= 6, win, idx)
    return idx


def boulders(seed, n, rmin, rmax, min_d, squash=0.8, cuts=(0.38, 0.64, 0.88), crevice=1, low=2.0, strength=0.7, passes=2):
    """Cave rock: boulders lit from the top left (three tones), with a dark crevice where two meet low down."""
    h, lab, info = domes(seed, n, rmin, rmax, min_d, squash)
    idx, lit = shade(h, list(cuts), 1, strength)
    edge = (roll(lab, 1, 0) != lab) | (roll(lab, 0, 1) != lab) | (roll(lab, -1, 0) != lab) | (roll(lab, 0, -1) != lab)
    crev = edge & (h < low); crev = crev | roll(crev, 1, 0)                      # two pixels deep, so a seam reads as a seam and not as noise
    idx = np.where(crev, crevice, idx)
    return majority(idx, passes), lab, h, lit, info


DIM = np.array([0, 0, 1, 1, 2])                 # boulder tone (0 crevice, 1-4 shade to lit) -> ramp step: dark and calm, so the floor leads; each boulder's
                                                # shaded lower right joins the crevices and its lit crown joins its top, so it reads as a lump, not a streak
def dim(idx): return DIM[np.clip(idx, 0, 4)]


def wet_rock():
    """The wet floor of the coast's caves (Smugglers' Grotto's second floor): low, worn shelves of slate, flatter than the walls, with a few
    shallow puddles lying in the hollows, each with a cold glint."""
    idx, lab, h, lit, info = boulders(211, 34, 14, 26, 16, squash=0.75, cuts=(0.30,), strength=0.35)       # 0.92.0: the slabs' tops lit, only their lower edges in shade
    img = np.array(paint(idx + 1, 'slate'))
    wt = PAL.ramp('water_teal'); pud = np.zeros((S, S), bool)
    for k, (x, y) in enumerate(scatter(S, S, 6, 44, seed=213)):
        yy, xx = np.mgrid[0:S, 0:S]; dx = (xx - x + S / 2) % S - S / 2; dy = (yy - y + S / 2) % S - S / 2
        pud |= (dx / (3.5 + k % 3)) ** 2 + (dy / (1.8 + (k % 2) * 0.6)) ** 2 <= 1.0
    img[pud, :3] = wt[2]; img[pud & ~roll(pud, 1, 0), :3] = wt[1]                   # deep teal, its far (upper) rim in shade
    for (x, y) in scatter(S, S, 6, 44, seed=213):
        if pud[y % S, (x - 1) % S] and pud[y % S, x % S]: img[y % S, (x - 1) % S, :3] = wt[5]; img[y % S, x % S, :3] = wt[5]
    return clean_tile(Image.fromarray(img, 'RGBA'))


def wall_grotto():
    """The coast's rock: sea-worn boulders of blue slate piled together, each lit on its upper left. Barnacles crust the shaded underside
    of some, and a fringe of wet weed hangs in a few crevices. Smugglers' Grotto, the Teeth, and the coast's ridges."""
    idx, lab, h, lit, info = boulders(33, 60, 12, 24, 13, crevice=0)
    img = np.array(paint(dim(idx), 'slate'))
    r = random.Random(37); sa = PAL.ramp('salt'); wd = PAL.ramp('leaf_teal')
    for i, (px, py, rx, ry) in enumerate(info):
        if r.random() < 0.42:                                   # barnacles: a cluster of small pale cones, low on the boulder's shaded side
            bx = int(px + rx * 0.25); by = int(py + ry * 0.45)
            for (dx, dy) in [(-2, 0), (1, -1), (3, 1), (0, 2)][:r.randint(2, 4)]:
                x, y = (bx + dx) % S, (by + dy) % S
                if all(lab[(y + oy) % S, (x + ox) % S] == i and h[(y + oy) % S, (x + ox) % S] > 2.5 for ox in (0, 1) for oy in (0, 1)):
                    img[y, x, :3] = sa[2]; img[y, (x + 1) % S, :3] = sa[1]; img[(y + 1) % S, x, :3] = sa[0]; img[(y + 1) % S, (x + 1) % S, :3] = sa[0]
    crev = idx == 0
    under = crev & (roll(lab, 1, 0) != lab)                    # weed: where a boulder's foot meets the crevice below it
    for (y, x) in zip(*np.nonzero(under)):
        if (x * 7 + y * 3) % 11 < 4: img[y, x, :3] = wd[1]; img[(y - 1) % S, x, :3] = wd[0]
    return clean_tile(degrain(Image.fromarray(img, 'RGBA'), 2, (PAL.col('salt', 1), PAL.col('salt', 2), PAL.col('salt', 3))))


def wall_mud():
    """Mirefen's mud bank: soft, flattened clods of peat, moss lying on the lit tops of some and pale roots threading out between them.
    The Drowned Hollow's walls, and the swamp's mudbanks and ridges."""
    idx, lab, h, lit, info = boulders(41, 46, 14, 28, 14, squash=0.6, cuts=(0.42, 0.74, 0.94), strength=0.55, passes=4, crevice=0)
    img = np.array(paint(dim(idx) + 1, 'mud'))
    gs = PAL.ramp('grass_swamp'); bk = PAL.ramp('bark_pale'); r = random.Random(43)
    moss = np.zeros((S, S), bool)
    for i, (px, py, rx, ry) in enumerate(info):
        if r.random() > 0.5: continue
        moss |= (lab == i) & (h > ry * 0.55) & (idx >= 3)      # moss on the clods' lit crowns
    moss = majority(moss.astype(int), 2) > 0
    img[moss, :3] = gs[3]; img[moss & ~roll(moss, -1, 0) & roll(moss, 1, 0), :3] = gs[2]
    for k, (x0, y0) in enumerate(scatter(S, S, 5, 46, seed=47)):    # pale roots creeping out of the seams
        pts = [(x0, y0), (x0 + 6 + k % 3, y0 + 2), (x0 + 12, y0 + 1 + k % 2), (x0 + 17, y0 + 3)]
        for (x, y) in curve_pts(pts):
            img[y % S, x % S, :3] = bk[2]; img[(y + 1) % S, x % S, :3] = bk[1]; img[(y + 2) % S, x % S, :3] = bk[0]
    return clean_tile(degrain(Image.fromarray(img, 'RGBA'), 2, ()))


def wall_fungus():
    """Sporehollow's rock: dark violet boulders with teal moss lying in the hollows between them, and small glowing caps sprouting from
    the moss. The Mycelium Deeps, the Glowdeep and the fungal cliffs."""
    idx, lab, h, lit, info = boulders(51, 56, 11, 22, 12, cuts=(0.38, 0.66, 0.90), passes=3, crevice=0)
    img = np.array(paint(dim(idx) + 1, 'basalt'))
    mo = PAL.ramp('moss_fungal'); cr = PAL.ramp('fur_cream'); tl = PAL.ramp('magic_teal')
    moss = majority(((h < np.percentile(h, 30)) & (tnoise(5, 55, 2) > 0.52)).astype(int), 3) > 0      # moss lies in the hollows between boulders
    top = moss & ~(roll(moss, 1, 0) & roll(moss, 2, 0))                         # a lit fringe two pixels deep along its upper edge
    img[moss, :3] = mo[2]; img[top, :3] = mo[3]
    for (x, y) in scatter(S, S, 12, 26, seed=59):                     # small glowing caps on pale stalks, rooted in the moss
        if not moss[(y + 2) % S, x % S]: continue
        img[y % S, x % S, :3] = tl[2]; img[y % S, (x + 1) % S, :3] = tl[3]; img[(y + 1) % S, x % S, :3] = cr[2]; img[(y + 1) % S, (x + 1) % S, :3] = cr[1]
    return clean_tile(degrain(Image.fromarray(img, 'RGBA'), 2, (PAL.col('magic_teal', 2), PAL.col('magic_teal', 3))))


def wall_root():
    """The Thornroot Warren's earth: packed clods of soil bound by roots, the thick ones curving across with a lit top and a dark underside,
    and moss on the crowns of some clods. The forest's caves and ridges."""
    idx, lab, h, lit, info = boulders(61, 50, 12, 24, 13, squash=0.7, cuts=(0.40, 0.70, 0.92), strength=0.6, passes=4, crevice=0)
    img = np.array(paint(dim(idx) + 1, 'soil'))
    bk = PAL.ramp('bark'); gf = PAL.ramp('grass_forest'); r = random.Random(63)
    moss = np.zeros((S, S), bool)
    for i, (px, py, rx, ry) in enumerate(info):
        if r.random() > 0.35: continue
        moss |= (lab == i) & (h > ry * 0.6) & (idx >= 3)
    moss = majority(moss.astype(int), 2) > 0
    img[moss, :3] = gf[2]; img[moss & ~roll(moss, 1, 0) & roll(moss, -1, 0), :3] = gf[3]
    for k, (x0, y0) in enumerate(scatter(S, S, 5, 44, seed=67)):     # roots: four rows thick, the top lit, the underside dark
        dx = r.choice([-1, 1]); pts = [(x0, y0), (x0 + 9 * dx, y0 + r.randint(-2, 2)), (x0 + 18 * dx, y0 + r.randint(-1, 3)), (x0 + 26 * dx, y0 + r.randint(0, 4))]
        for (x, y) in curve_pts(pts):
            img[(y - 1) % S, x % S, :3] = bk[3]; img[y % S, x % S, :3] = bk[2]; img[(y + 1) % S, x % S, :3] = bk[2]; img[(y + 2) % S, x % S, :3] = bk[0]
    return clean_tile(degrain(Image.fromarray(img, 'RGBA'), 2, ()))


# ---------------------------------------------------------------- Mirefen's water: still, dark green, duckweed on it
DUCKWEED = [[". . 4 4 . . .", ". 4 4 5 4 . .", "4 3 4 4 4 3 .", ". 3 . 4 5 4 4", ". . . 3 3 3 ."], [". 4 4 . .", "4 5 4 4 .", "3 4 4 3 4", ". 3 . 3 3"],
            [". . . 4 4 . . . .", ". 4 4 4 5 4 . 4 .", "4 4 5 3 4 4 4 5 4", ". 3 4 4 3 . 3 3 .", ". . 3 3 . . . . ."], ["4 4 .", "4 5 4", ". 3 3"]]
STILL = [["4 4 4 4 4"], [". 4 4 4 4 4 4 .", "4 . . . . . . 4"], ["4 4 4"]]
SHINE = [["6 7 7 6"], ["6 7 6"], ["7 7"]]
def water_swamp(frame):
    """The fen's water: dark, still and green, a few long slow ripples, rafts of duckweed lying on it, and a rare pale glint that moves
    on in the second frame. Shown in place of open water while you are in Mirefen (World._process)."""
    a = np.array(plain('water_swamp', 3))
    pts = scatter(S, S, 22, 22, seed=303)
    for k, (x, y) in enumerate(pts):
        if k % 3 == 0: stamp(a, STILL[(k // 3) % len(STILL)], x, y, {}, 'water_swamp')
        elif k % 3 == 1: stamp(a, DUCKWEED[k % len(DUCKWEED)], x, y, {}, 'leaf')            # duckweed: rafts of tiny bright leaves
        else:
            if frame == 1 and k % 4 == 1: x += 2; y += 1
            if frame == 1 and k % 6 == 5: continue
            stamp(a, SHINE[k % len(SHINE)], x, y, {}, 'water_swamp')
    return Image.fromarray(a, 'RGBA').copy()


def install_water():
    """Two frames side by side in assets/world/water_swamp.png (the game swaps them 0.7 s apart, as it does the sea's)."""
    out = Image.new('RGBA', (S * 2, S)); f0 = water_swamp(0); f1 = water_swamp(1); out.paste(f0, (0, 0)); out.paste(f1, (S, 0))
    out.save(P('assets/world/water_swamp.png')); return {'water_swamp0': f0, 'water_swamp1': f1}


TILES = {'sand': sand, 'swamp': swamp, 'fungal': fungal, 'wet_rock': wet_rock, 'wall_mud': wall_mud, 'wall_grotto': wall_grotto,
         'wall_fungus': wall_fungus, 'wall_root': wall_root}
RIMS = {'sand': ('sand', 2), 'swamp': ('grass_swamp', 2), 'fungal': ('moss_fungal', 2), 'wet_rock': ('slate', 1), 'wall_mud': ('mud', 2),
        'wall_grotto': ('slate', 1), 'wall_fungus': ('basalt', 1), 'wall_root': ('soil', 1)}


# ---------------------------------------------------------------- the marks laid in drifts (decals)
# Each mark is drawn pixel by pixel: '.' leaves the ground; a digit is a step of the mark's base ramp (the ground's own, so World.TONE moves
# it with the ground); a letter is named in the legend. Light from the top left; most marks sit in a pixel or two of the ground's darker step.
SA = 'sand'; GS = 'grass_swamp'; MF = 'moss_fungal'
MARKS = {   # name: (base ramp, rows, legend, flower?)
    # ---- the Saltwind Coast
    'c_shells': (SA, [". P p . . . .", "P P p 3 . W .", ". 3 3 . W w 3", ". . . . . 3 ."],
                 {'P': ('leaf_blossom', 5), 'p': ('leaf_blossom', 3), 'W': ('salt', 4), 'w': ('salt', 2)}, False),
    'c_star': (SA, [". . . O . . .", ". . . O . . .", "O O O o O O .", ". . O o O 3 .", ". O o 3 . O .", ". o 3 . . o 3", ". . . . . . ."],
               {'O': ('cloth_orange', 3), 'o': ('cloth_orange', 2)}, False),
    'c_ripple': (SA, [". 5 5 5 . . . . . . . .", "5 3 3 3 5 5 . . . . . .", ". . . . 3 3 5 5 5 . . .", ". . . . . . 3 3 3 5 5 .", ". . . . . . . . . 3 3 ."], {}, False),
    'c_ripple2': (SA, [". . . . 5 5 5 .", ". . 5 5 3 3 3 5", "5 5 3 3 . . . 3", "3 3 . . . . . ."], {}, False),
    'c_wrack': (SA, [". . . . . . . K K . .", ". K K . . . K k k 2 .", "K k k 2 K K k 2 . K k", "2 2 . . k 2 2 . . 2 2"],
                {'K': ('grass_swamp', 4), 'k': ('grass_swamp', 3)}, False),       # kelp wrack: olive, washed up along the tide line
    'c_pebbles': (SA, [". A b . . . .", "A b b 3 . A .", ". 3 3 . A b 3", ". . . . 3 3 ."], {'A': ('stone_warm', 5), 'b': ('stone_warm', 4)}, False),
    'c_dollar': (SA, [". D D D .", "D D d D D", "D d e d D", "D D d D D", ". D D D 3", ". . 3 3 ."], {'D': ('salt', 3), 'd': ('salt', 1), 'e': ('salt', 2)}, False),
    'c_dune': (SA, [". . G . . . .", "G . G . G . .", ". G g . G . G", ". g g G g G .", ". 3 3 3 3 3 ."], {'G': ('reed', 4), 'g': ('reed', 3)}, False),
    'c_pool': (SA, [". . 3 3 3 3 3 . .", ". 3 T T T t t 3 .", "3 T t t T T t t 3", "3 t t O t T T t 3", ". 3 t t t t t 5 .", ". . 5 5 5 5 5 . ."],
               {'T': ('water_teal', 6), 't': ('water_teal', 4), 'O': ('cloth_orange', 3)}, False),
    # ---- Mirefen
    'm_puddle': (GS, [". . 2 2 2 2 2 . .", ". 2 M m m m m 2 .", "2 M m m S S m m 2", "2 m m m m m m m 5", ". 5 5 m m m 5 5 .", ". . . 5 5 5 . . ."],
                 {'M': ('mud', 2), 'm': ('mud', 1), 'S': ('water_swamp', 6)}, False),
    'm_tussock': (GS, [". . 6 . 6 . .", ". 6 5 6 5 . .", "6 5 5 5 5 6 .", "3 5 5 3 5 5 3", ". 3 3 2 3 3 ."], {}, False),
    'm_sedge': (GS, [". 7 . . . 7 .", ". 6 . 7 . 6 .", "7 . 6 6 . 6 .", ". 6 5 6 5 . .", ". 2 2 2 2 . ."], {}, False),
    'm_cotton': (GS, [". W . . . . .", "W w W . W . .", ". w . W w W .", ". 6 . . w . .", ". 6 . . 6 . .", ". 2 . . 6 . .", ". . . . 2 . ."],
                 {'W': ('petal_white', 4), 'w': ('petal_white', 2)}, True),
    'm_marigold': (GS, [". Y y . . . .", "Y y d . Y y .", ". d 6 . y d .", ". . 6 6 6 . .", ". 6 5 5 6 5 .", ". . 2 2 2 . ."],
                   {'Y': ('petal_yellow', 4), 'y': ('petal_yellow', 3), 'd': ('petal_yellow', 1)}, True),
    'm_leaves': (GS, [". L l . . . .", "L l 2 . . . .", ". . . . F f .", ". . . F f 2 .", ". . . . 2 . ."],
                 {'L': ('leaf_autumn', 2), 'l': ('leaf_autumn', 1), 'F': ('leaf_dark', 4), 'f': ('leaf_dark', 3)}, False),
    'm_root': (GS, [". . R R R . . . .", ". R r 2 r R R . .", "R r 2 . . 2 r R .", "2 . . . . . 2 r R", ". . . . . . . 2 2"],
               {'R': ('bark_dark', 3), 'r': ('bark_dark', 2)}, False),
    # ---- Sporehollow
    'f_mycel': (MF, [". . . . . C . . . . . .", "C C . . C . C C . . . .", ". . C C . . . . C . . C", ". . . C . . . . . C C .", ". . . . C . . . . . . ."], {'C': ('fur_cream', 1)}, False),
    'f_teal': (MF, [". T t . . .", "T t t . T .", ". 5 . T t t", ". 5 . . 5 .", ". 2 . . 5 .", ". . . . 2 ."], {'T': ('magic_teal', 3), 't': ('magic_teal', 2)}, True),
    'f_violet': (MF, [". V v . . .", "V v v . V .", ". 5 . V v v", ". 5 . . 5 .", ". 2 . . 5 .", ". . . . 2 ."], {'V': ('petal_violet', 4), 'v': ('petal_violet', 2)}, True),
    'f_puff': (MF, [". W W . . . .", "W W w 2 W . .", "w w w 2 w w .", ". 2 2 . 2 2 ."], {'W': ('cloth_white', 4), 'w': ('cloth_white', 2)}, False),
    'f_cushion': (MF, [". . 6 6 . . .", ". 6 5 5 6 . .", "6 5 5 5 5 6 .", "5 5 3 5 5 5 3", ". 3 3 3 3 3 ."], {}, False),
    'f_spores': (MF, [". V v . . . .", ". v 2 . V v .", ". . . . v 2 .", "V v . . . . ."], {'V': ('petal_violet', 3), 'v': ('petal_violet', 2)}, False),
    'f_shelf': (MF, [". . . O O o .", ". O O o o 2 .", "B b b 2 2 . .", "2 2 . . . . ."], {'O': ('cloth_orange', 3), 'o': ('cloth_orange', 2), 'B': ('bark_dark', 3), 'b': ('bark_dark', 2)}, False),
}
LISTS = {   # which marks each zone's list uses (a name twice is twice as common); "f" marks: a drift's flowers are all one kind
    'coast': ['c_shells', 'c_ripple', 'c_ripple2', 'c_wrack', 'c_pebbles', 'c_star', 'c_dollar', 'c_dune', 'c_ripple', 'c_shells', 'c_pool', 'c_ripple2'],
    'swamp': ['m_puddle', 'm_tussock', 'm_sedge', 'm_cotton', 'm_marigold', 'm_leaves', 'm_root', 'm_tussock', 'm_sedge', 'm_puddle'],
    'fungal': ['f_mycel', 'f_teal', 'f_violet', 'f_puff', 'f_cushion', 'f_spores', 'f_shelf', 'f_cushion', 'f_mycel'],
}


def draw_mark(name):
    base, rows, legend, _ = MARKS[name]; cells = [r.split() for r in rows]; gh = len(cells); gw = max(len(r) for r in cells)
    im = Image.new('RGBA', (gw, gh)); a = im.load()
    for j, row in enumerate(cells):
        for i, ch in enumerate(row):
            if ch == '.': continue
            ramp, st = legend[ch] if ch in legend else (base, int(ch))
            a[i, j] = tuple(PAL.ramp(ramp)[st]) + (255,)
    return im


def pack_marks(names):
    """Lay the marks into the world-2 row (16 rows tall, 256 wide): shelves inside 16 px tall strip, left to right."""
    x = 0; places = {}; row_h = 0; y = 0
    for nm in names:
        im = draw_mark(nm)
        if x + im.width > 256: raise SystemExit('the world-2 decal row is full')
        places[nm] = (x, DECAL_Y + 16 - im.height, im); x += im.width + 1
    return places


def install_decals():
    atlas = open_atlas('assets/world/decals.png', DECAL_Y + 16)
    atlas.paste(Image.new('RGBA', (atlas.width, 16)), (0, DECAL_Y))
    names = list(MARKS); places = pack_marks(names); rects = {}; out = []
    for nm in names:
        x, y, im = places[nm]; atlas.alpha_composite(im, (x, y)); rects[nm] = [x, y, im.width, im.height] + (["f"] if MARKS[nm][3] else []); out.append((nm, im))
    atlas.save(P('assets/world/decals.png'))
    dj = load_json('data/decals.json')
    for zb, l in LISTS.items(): dj[zb] = [rects[n] for n in l]
    json.dump(dj, open(P('data/decals.json'), 'w'))
    return out


def install_tiles():
    gj = load_json('data/ground.json'); order = gj['order']
    gimg = Image.open(P('assets/world/ground.png')).convert('RGBA')
    out = {}
    for k in GROUNDS:
        im = TILES[k](); gimg.paste(im, (order.index(k) * S, 0)); out[k] = im
        gj['rim'][k] = rgbhex(PAL.col(*RIMS[k]))
    gimg.save(P('assets/world/ground.png')); save_json('data/ground.json', gj)
    return out


def install():
    tiles = install_tiles(); dec = install_decals(); tiles.update(install_water())
    for k, im in tiles.items():
        r = report(im, PAL, 'tile', k); REPORTS.append(r); print(report_line(r)); tile_preview(im, os.path.join(PREVIEW, 'tile_%s.png' % k), 3, 2)
    for k, im in dec:
        r = report(im, PAL, 'decal', k); REPORTS.append(r); print(report_line(r))
    sheet(list(tiles.items()), os.path.join(PREVIEW, 'w2_tiles.png'), scale=2, cols=4)
    for zb, pre, base in (('coast', 'c_', ('sand', 4)), ('swamp', 'm_', ('grass_swamp', 4)), ('fungal', 'f_', ('moss_fungal', 4))):
        sheet([(k, im) for k, im in dec if k.startswith(pre)], os.path.join(PREVIEW, 'w2_marks_%s.png' % zb), scale=6, cols=8, bg=PAL.col(*base))
    return tiles, dec


if __name__ == '__main__':
    install()
