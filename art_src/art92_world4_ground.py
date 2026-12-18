# 0.92.0: the High Reaches' grounds and ground marks, redrawn to the art guide (round 2: plain tiles, tone from the world, details in drifts).
#   Frostreach: clean snow (snow ramp, toned by the world) and the frozen lakes' ice; Emberfall: dark ash (ash ramp) and molten lava;
#   the Glimmer Highlands: violet crystal ground (ground_crystal); the generic cave floor and the rock round every underground place; and the
#   three rocks of the region's dungeons, which also stand as ridges out of doors: basalt columns, shard rock with crystals in it, glacier ice.
# Only this task's tiles in assets/world/ground.png, their lips in data/ground.json, the marks in our own row of assets/world/decals.png
# (y 106) and the "volcanic", "crystal" and "tundra" lists in data/decals.json are touched.  Run from art_src:  python3 art92_world4_ground.py
import math, random, json, os
import numpy as np
from scipy import ndimage
from art92_world4_kit import *

ORDER = load_json('data/ground.json')['order']
MINE = ['tundra', 'volcanic', 'crystal', 'lava', 'cave_floor', 'cave_wall', 'ice', 'wall_ice', 'wall_basalt', 'wall_shard']

def plain(ramp, base):
    return paint_idx(np.full((S, S), base), ramp)

def faint(img, ramp, design_sets, n, min_d, seed, legend=None):
    """A few faint marks on a plain tile (round 2: the tile stays quiet; the drifts of marks come from World._decals)."""
    r = random.Random(seed)
    for k, (x, y) in enumerate(scatter(S, S, n, min_d, seed=seed)):
        d = design_sets[k % len(design_sets)]; stamp(img, d, x, y, legend or {}, base=ramp, flip=r.random() < 0.5)
    return img

# ---------------------------------------------------------------- open ground (toned by the world: World.TONE_RAMPS has snow, ash, ground_crystal)
def tundra():
    """Frostreach's snow: one clean field of snow (step 6), a few soft wind crests on it. The world lays the blue shadows and bright patches."""
    img = plain('snow', 6)
    crests = [[". 7 7 7 7 .", "7 . . . . 7"], [". 7 7 7 7 7 7 .", "7 . . . . . . 7"], [". 7 7 7 ."], [". . 7 7 7 7", "7 7 . . . ."]]
    return faint(img, 'snow', crests, 7, 34, 401)

def volcanic():
    """Emberfall's ash: a dark field (ash step 3); a few paler streaks of fallen ash. Cinders, ember cracks and obsidian come as marks."""
    img = plain('ash', 3)
    streaks = [["4 4 4"], [". 4 4 4", "4 4 . ."], ["4 4"], ["4 4 4 4"]]
    return faint(img, 'ash', streaks, 8, 30, 411)

def crystal():
    """The Glimmer Highlands' ground: a deep violet (ground_crystal step 3) with a few soft paler flecks of crystal grit."""
    img = plain('ground_crystal', 3)
    flecks = [["4 4 ."], [". 4", "4 ."], ["4 4 4"], ["4", "4"]]
    return faint(img, 'ground_crystal', flecks, 8, 30, 421)

# ---------------------------------------------------------------- liquids and floors (not toned: they carry a few quiet patches of their own)
def lava():
    """Molten rock: bright orange (lava step 3) flowing in streaks: each a crest of hotter, yellower melt (fire step 3) with a trough of
    cooler melt (lava step 2) behind it, the streaks bent by a soft field and coming and going so they never line up into stripes; a few
    small dark crusts of cooled rock drift on it, lit along their tops, and beads of the hottest melt well up. Not toned (it is not ground)."""
    yy, xx = np.mgrid[0:S, 0:S]
    n = tnoise(3, 431, octaves=2, pers=0.5) * 0.7 + tnoise(5, 439, octaves=1) * 0.3       # the field that bends the flow (tileable)
    band = ((yy + 44.0 * n + 3.0 * np.sin(xx * 2 * math.pi / 64)) * 4.0 / S) % 1.0   # whole periods across the tile: seamless
    keep = tnoise(6, 438, octaves=2, pers=0.5)                               # and the streaks come and go
    idx = np.full((S, S), 3)
    idx[(band > 0.64) & (band < 0.80) & (keep > 0.50)] = 2                  # the cooler melt behind a crest
    idx[(band > 0.80) & (band < 0.90) & (keep > 0.36)] = 6                  # the crest: hotter, yellower melt
    idx = clean_idx(idx, 3, min_size=26, passes=2)
    img = paint_idx(np.where(idx == 6, 3, idx), 'lava'); a = img.load()
    for (y0, x0) in zip(*np.nonzero(idx == 6)): a[int(x0), int(y0)] = C('fire', 3) + (255,)
    r = random.Random(433)
    for k, (x, y) in enumerate(scatter(S, S, 6, 44, seed=435)):                     # crusts: small dark plates of cooled rock
        rx = r.uniform(3.5, 6.0); ry = rx * r.uniform(0.5, 0.7)
        dx = (xx - x + S / 2) % S - S / 2; dy = (yy - y + S / 2) % S - S / 2
        ang = np.arctan2(dy, dx); wob = 1.0 + 0.28 * np.sin(ang * 3 + k * 1.7) + 0.14 * np.sin(ang * 5 + k)
        m = (dx / rx) ** 2 + (dy / ry) ** 2 <= wob
        m = ndimage.binary_opening(np.tile(m, (3, 3)), iterations=1)[S:2 * S, S:2 * S]
        if m.sum() < 8: continue
        top = m & ~np.roll(m, 1, 0); top2 = top | (np.roll(top, 1, 1) & m)
        for (y0, x0) in zip(*np.nonzero(m)): a[int(x0), int(y0)] = C('lava', 1) + (255,)
        for (y0, x0) in zip(*np.nonzero(top2)): a[int(x0), int(y0)] = C('lava', 2) + (255,)
    for k, (x, y) in enumerate(scatter(S, S, 8, 30, seed=437)):                     # beads of the hottest melt welling up
        d = [[". H H .", "H h h H", ". H H ."], ["H H H", ". h ."], [". H H", "H h ."], ["H H", "h h"]][k % 4]
        if any(a[(x + i) % S, (y + j) % S][:3] in (C('lava', 1), C('lava', 2)) for j in range(-1, 4) for i in range(-1, 5)): continue
        stamp(img, d, x, y, {'H': ('fire', 4), 'h': ('fire', 3)})
    return img

def ice():
    """The frozen lakes: clear blue ice (ice step 2), quiet and clean: long shallow sheens in pairs where the sky shines on it (the palest
    ice), hairline cracks and short glints. No patches: on a wide lake every 128 px repeat of a patch shows (round 2 had pale lozenges)."""
    img = paint_idx(np.full((S, S), 2), 'ice')
    r = random.Random(443)
    for k, (x, y) in enumerate(scatter(S, S, 6, 44, seed=461)):                                # sheens: a long shallow diagonal and a shorter one beside it
        L = r.randint(9, 15); L2 = max(4, L - r.randint(4, 7)); off = r.choice((2, 3))
        wrap_line(img, [(x + i, y - i // 2) for i in range(L)], C('ice', 4))
        wrap_line(img, [(x + off + 2 + i, y + off - i // 2) for i in range(L2)], C('ice', 3))
    for k, (x, y) in enumerate(scatter(S, S, 4, 52, seed=445)):                                # hairline cracks: a crooked line with a branch
        pts = [(x, y)]; ang = r.uniform(-0.6, 0.6) + (math.pi if k % 2 else 0)
        for s in range(r.randint(3, 4)):
            ang += r.uniform(-0.7, 0.7); L = r.uniform(4, 7); pts.append((pts[-1][0] + math.cos(ang) * L, pts[-1][1] + math.sin(ang) * L * 0.6))
        line = []
        for i in range(len(pts) - 1): line += line_pts(*pts[i], *pts[i + 1])
        wrap_line(img, pixel_perfect(line), C('ice', 1))
    for k, (x, y) in enumerate(scatter(S, S, 7, 34, seed=447)):                                # glints: short diagonal streaks of the palest ice
        d = [[". . 4", ". 4 .", "4 . ."], [". . . 4", ". . 4 .", ". 4 . ."], [". 4", "4 ."]][k % 3]
        stamp(img, d, x, y, {}, base='ice')
    return img

def cave_floor():
    """The floor of every cave, and of the stony patches up top: grey stone (stone step 2) worn flat, with a few patches of a bluer stone
    of the same weight (slate step 3: not paler, or they read as puddles), broken by long cracks into rough slabs (a dark line with a lit
    lip under it), with loose stones lying about, each lit on its top left. Neutral, so torchlight reads warm on it."""
    img = paint_idx(np.full((S, S), 2), 'stone'); a = img.load()
    pm = clean_idx(np.where(blobs(449, 5, 8, 14, 44, squash=0.55), 1, 0), 0, min_size=30, passes=3) == 1
    for (y0, x0) in zip(*np.nonzero(pm)): a[int(x0), int(y0)] = C('slate', 3) + (255,)
    r = random.Random(451)
    for k, (x, y) in enumerate(scatter(S, S, 8, 40, seed=453)):                 # cracks between slabs: a crooked line, a lit lip under it
        pts = [(x, y)]; ang = r.uniform(0, math.pi * 2)
        for s2 in range(r.randint(3, 5)):
            ang += r.uniform(-0.9, 0.9); L = r.uniform(4, 8); pts.append((pts[-1][0] + math.cos(ang) * L, pts[-1][1] + math.sin(ang) * L * 0.7))
        line = []
        for i in range(len(pts) - 1): line += line_pts(*pts[i], *pts[i + 1])
        line = pixel_perfect(line); wrap_line(img, [(px, py + 1) for (px, py) in line], C('stone', 3)); wrap_line(img, line, C('stone', 1))
    stones = [[". 4 3 .", "4 3 3 1", ". 1 1 ."], ["4 3", "1 1"], [". 4 4 3 .", "4 3 3 3 1", ". 1 1 1 ."], ["3 3 .", "3 3 1", ". 1 ."]]
    faint(img, 'stone', stones, 12, 24, 455)
    return img

# ---------------------------------------------------------------- rock: what dungeons are cut from (drawn standing up by World's RELIEF shader;
# basalt and shard rock also stand as ridges out of doors). Blocks of rock with crisp joints, each block lit once, a lit lip on its top left.
def voronoi_cells(seed, n_side, jitter, size=S, hexed=False, sy=1.0):
    """Seamless, jittered cells: an id per pixel, and the cell centres. hexed: every other row shifted half a cell (column tops)."""
    rng = np.random.RandomState(seed); step = size / n_side; pts = []
    for j in range(n_side):
        for i in range(n_side):
            sh = 0.5 if (hexed and j % 2) else 0.0
            pts.append(((i + 0.5 + sh + rng.uniform(-jitter, jitter)) * step % size, (j + 0.5 + rng.uniform(-jitter, jitter)) * step))
    pts = np.array(pts); yy, xx = np.mgrid[0:size, 0:size] + 0.5; best = np.full((size, size), 1e9); idx = np.zeros((size, size), int)
    for k, (px, py) in enumerate(pts):
        dx = (xx - px + size / 2) % size - size / 2; dy = ((yy - py + size / 2) % size - size / 2) * sy; d = dx * dx + dy * dy
        sel = d < best; best[sel] = d[sel]; idx[sel] = k
    return idx, pts

def blocks(ramp, seed, n_side, jitter, tones, joint, hexed=False, sy=1.0, facet=1, foot=-1):
    """Rock in blocks, every feature at least 2 px across so it reads clean: each block one tone (from `tones`), its upper left a facet one
    step lighter (it faces the light), a 2 px dark joint along its foot and right side, and a 2 px band one step darker above the joint."""
    cells, pts = voronoi_cells(seed, n_side, jitter, hexed=hexed, sy=sy)
    rng = random.Random(seed + 1); tone = np.array([rng.choice(tones) for _ in range(len(pts))])
    idx = tone[cells].copy(); yy, xx = np.mgrid[0:S, 0:S] + 0.5
    cx = pts[cells, 0]; cy = pts[cells, 1]; dx = (xx - cx + S / 2) % S - S / 2; dy = (yy - cy + S / 2) % S - S / 2
    rad = S / n_side * 0.5
    lit = (dx * 0.7 + dy * 0.85) < -rad * 0.22                                # the part of the block that faces the top left
    idx = np.where(lit, idx + facet, idx)
    edge1 = (np.roll(cells, -1, 0) != cells) | (np.roll(cells, -1, 1) != cells)
    edge2 = (np.roll(cells, -2, 0) != cells) | (np.roll(cells, -2, 1) != cells)
    edge3 = (np.roll(cells, -4, 0) != cells) | (np.roll(cells, -4, 1) != cells)
    idx = np.where(edge3 & ~edge2, idx + foot, idx)                           # the shade above the joint
    idx = np.where(edge2, joint, idx)                                         # the joint itself, 2 px
    return paint_idx(np.clip(idx, 0, len(PAL.ramp(ramp)) - 1), ramp), cells, pts

def cave_wall():
    """The rock round every underground place: dark slate in big blocks (slate 1 and 2), black joints, the top left of each block lit."""
    img, cells, pts = blocks('slate', 461, 5, 0.28, [1, 2, 1], 0)
    return img

def wall_basalt():
    """The Cinder Vents' rock, and Emberfall's ridges: basalt columns seen end on, six-sided blocks (basalt 2 and 3) with black joints, each
    top lit on its upper left; here and there a joint still glows with melt far below."""
    img, cells, pts = blocks('basalt', 471, 6, 0.12, [2, 3, 2], 0, hexed=True)
    a = img.load()
    edge2 = (np.roll(cells, -2, 0) != cells) | (np.roll(cells, -2, 1) != cells)
    for (x, y) in scatter(S, S, 5, 48, seed=475):                            # a glowing joint: a short run of it, ember hot
        win = edge2[max(0, y - 5):y + 5, max(0, x - 5):x + 5]
        lab, n = ndimage.label(win, structure=np.ones((3, 3)))
        if n == 0: continue
        big = max(range(1, n + 1), key=lambda q: (lab == q).sum()); ys, xs = np.nonzero(lab == big)
        if len(xs) < 6: continue
        order = np.argsort(xs + ys * 0.5)[:10]
        for k2, o in enumerate(order):
            px, py = int(max(0, x - 5) + xs[o]), int(max(0, y - 5) + ys[o])
            a[px, py] = C('ember', 2) + (255,) if k2 in (0, 1, 8, 9) else C('ember', 3) + (255,)
    return img

def wall_shard():
    """The Shardglass Mine's rock, and the Highlands' ridges: deep violet rock in blocks (ground_crystal 1 and 2) with clusters of blue and
    pink crystal grown out of the joints, each lit on its left with a glint at the tip."""
    img, cells, pts = blocks('ground_crystal', 481, 5, 0.3, [1, 2, 1], 0)
    r = random.Random(483)
    designs = [[". . B . .", ". b B . .", "b b B d .", "b B d d B", ". d d d d"],
               [". B . . .", "b B . B .", "b B d B d", ". d d d d"],
               [". . . B .", ". B . B d", "b B d b d", "b b d d d", ". d d d ."]]
    for k, (x, y) in enumerate(scatter(S, S, 7, 40, seed=485)):
        rp = 'crystal_blue' if k % 3 != 2 else 'crystal_pink'
        lg = {'B': (rp, 4), 'b': (rp, 3), 'd': (rp, 1)}
        stamp(img, designs[k % 3], x, y, lg, flip=r.random() < 0.5)
    return img

def wall_ice():
    """The Troll Ice Caves' walls: glacier ice in big blocks (ice 1 and 2), deep blue joints, the top left of each block pale, and a few long
    frozen-in bands of white where the ice took in snow."""
    img, cells, pts = blocks('ice', 491, 4, 0.3, [1, 2, 2], 0, sy=1.4)
    for k, (x, y) in enumerate(scatter(S, S, 6, 40, seed=493)):
        d = [[". 4 4 4 4 .", "4 4 . . 4 4"], ["4 4 4 4 4", ". 4 4 4 ."], [". . 4 4 4", "4 4 4 . ."]][k % 3]
        stamp(img, d, x, y, {}, base='ice')
    return img

TILES = {'tundra': tundra, 'volcanic': volcanic, 'crystal': crystal, 'lava': lava, 'ice': ice, 'cave_floor': cave_floor, 'cave_wall': cave_wall,
         'wall_basalt': wall_basalt, 'wall_shard': wall_shard, 'wall_ice': wall_ice}
RIM = {'tundra': ('snow', 2), 'volcanic': ('ash', 1), 'crystal': ('ground_crystal', 1), 'lava': ('lava', 1), 'ice': ('ice', 1), 'cave_floor': ('stone', 1),
       'cave_wall': ('slate', 0), 'wall_basalt': ('basalt', 0), 'wall_shard': ('ground_crystal', 0), 'wall_ice': ('ice', 0)}
APRON = {'lava': ('ash', 1)}            # round 2 soft edge: a 2 px band of scorched ground just outside every pool of lava

# ---------------------------------------------------------------- ground marks (decals), laid in drifts by World._decals on each zone's own ground
# '.' leaves the ground; a digit is a step of the mark's base ramp (the zone's ground: toned with it); a letter is named in the legend.
MARKS = {   # name: (zone, base ramp, rows, legend, flower?)
    # ---- Frostreach, on snow (step 5): crests the wind left, a stone through the snow, a hare's prints, a twig, frozen grass, snowdrops
    't_crest':   ('tundra', 'snow', [". . 7 7 7 7 .", ". 7 6 6 6 6 7", "7 4 4 . . 4 4", "4 . . . . . ."], {}, False),
    't_stone':   ('tundra', 'snow', [". 7 7 7 .", "7 7 a a b", "a a b b c", ". 3 c c 3", ". . 3 3 ."], {'a': ('slate', 4), 'b': ('slate', 3), 'c': ('slate', 2)}, False),
    't_tracks':  ('tundra', 'snow', [". . . . . . . 3 3", ". . . . . . . 3 .", ". . . . 3 3 . . .", ". . . . 3 . . . .", ". 3 3 . . . . . .", ". 3 . . . . . . .", "3 . . . . . . . ."], {}, False),
    't_twig':    ('tundra', 'snow', [". . . . . . . . T", ". . t . . . . T .", ". . . t . T T . .", "T T T T T 4 . . .", ". 4 4 4 4 . . . ."], {'T': ('bark_dark', 2), 't': ('bark_dark', 3)}, False),
    't_grass':   ('tundra', 'snow', [". g . . . g .", ". G . g . G .", "g G . G g G .", "G G G G G G g", "4 4 4 4 4 4 ."], {'G': ('leaf_teal', 2), 'g': ('leaf_teal', 4)}, False),
    't_drops':   ('tundra', 'snow', [". . . . . . .", ". W . . . . .", "W w s . W . .", ". s . W w s .", ". v . . s . .", ". v . . v . .", "4 v 4 4 v 4 ."], {'W': ('petal_white', 4), 'w': ('petal_white', 3), 's': ('petal_white', 1), 'v': ('leaf', 1)}, True),
    # ---- Emberfall, on ash (step 3): cinders with a live coal, an ember crack, pumice, obsidian chips, a crust of sulphur round a little vent
    'v_cinders': ('volcanic', 'ash', [". 5 4 . . . .", "5 4 2 . 5 4 .", ". 2 . 5 E 2 .", ". . . . 2 . .", ". . 4 4 . . .", ". . 2 . . . ."], {'E': ('ember', 3)}, False),
    'v_crack':   ('volcanic', 'ash', [". . . . . . . 1 1", "1 1 . . . . 1 e .", ". 1 1 . 1 e E 4 .", ". . 1 e E e 4 . .", ". . . 4 4 4 . . .", ". . . . . . . . ."], {'e': ('ember', 2), 'E': ('ember', 3)}, False),
    'v_pumice':  ('volcanic', 'ash', [". 7 6 . . .", "7 6 6 5 . .", ". 5 5 2 6 .", ". 2 2 6 5 2", ". . . 2 2 ."], {}, False),
    'v_glass':   ('volcanic', 'ash', [". o . . . .", "o O 1 . . .", ". 1 . . o .", ". . . o O o", ". . . . 1 1"], {'o': ('obsidian', 3), 'O': ('obsidian', 4)}, False),
    'v_sulphur': ('volcanic', 'ash', [". . y Y . . .", ". y Y g . . .", "y g 0 0 g . .", ". g 0 0 y Y .", ". . g g y . .", ". . . . 2 . ."], {'y': ('gold', 2), 'Y': ('gold', 3), 'g': ('gold', 1)}, False),
    # ---- the Glimmer Highlands, on violet ground (step 3): sprouts of blue crystal, of pink crystal, heather, quartz pebbles, glow moss
    'c_blue':    ('crystal', 'ground_crystal', [". . . B . . .", ". . . B d . .", ". B . B d . .", ". B d B d B .", ". B d B d B d", ". 1 1 1 1 1 1"], {'B': ('crystal_blue', 4), 'b': ('crystal_blue', 3), 'd': ('crystal_blue', 2)}, True),
    'c_pink':    ('crystal', 'ground_crystal', [". . P . . .", ". . P d . .", ". . P d P .", "P . P d P d", "P d P d P d", "1 1 1 1 1 1"], {'P': ('crystal_pink', 4), 'p': ('crystal_pink', 3), 'd': ('crystal_pink', 2)}, True),
    'c_heather': ('crystal', 'ground_crystal', [". h . . h . .", "h H . h H h .", ". 5 h 5 . 5 .", "5 4 5 4 5 4 .", ". 2 2 2 2 . ."], {'h': ('petal_violet', 3), 'H': ('petal_violet', 4)}, False),
    'c_quartz':  ('crystal', 'ground_crystal', [". Q q . . . .", "Q q q 2 . . .", ". 2 2 . Q q .", ". . . . q q 2", ". . . . 2 2 ."], {'q': ('marble', 2), 'Q': ('marble', 4)}, False),
    'c_moss':    ('crystal', 'ground_crystal', [". . M M . . .", ". M m m m . .", "M m m 2 M m .", ". 2 2 . m m 2", ". . . . 2 2 ."], {'m': ('magic_teal', 1), 'M': ('magic_teal', 2)}, False),
}
DECAL_ROW = 106                     # this task's band in assets/world/decals.png (PLAN.md): one row of 16 px cells
DECAL_H = DECAL_ROW + 16
LISTS = {'tundra': ['t_crest', 't_crest', 't_stone', 't_tracks', 't_twig', 't_grass', 't_grass', 't_drops'],
         'volcanic': ['v_cinders', 'v_cinders', 'v_crack', 'v_pumice', 'v_glass', 'v_glass', 'v_sulphur'],
         'crystal': ['c_heather', 'c_heather', 'c_quartz', 'c_moss', 'c_blue', 'c_pink']}

def draw_mark(name):
    zone, base, rows, legend, _ = MARKS[name]; cells = [r.split() for r in rows]; gh = len(cells); gw = max(len(r) for r in cells)
    im = Image.new('RGBA', (gw, gh)); a = im.load()
    for j, row in enumerate(cells):
        for i, ch in enumerate(row):
            if ch == '.': continue
            ramp, st = legend[ch] if ch in legend else (base, int(ch))
            a[i, j] = tuple(PAL.ramp(ramp)[st]) + (255,)
    return im

def install_decals():
    atlas = Image.open(P('assets/world/decals.png')).convert('RGBA')
    if atlas.height < DECAL_H:                                              # grow the atlas to hold our row, keeping everything above it
        big = Image.new('RGBA', (atlas.width, DECAL_H)); big.paste(atlas, (0, 0)); atlas = big
    atlas.paste(Image.new('RGBA', (atlas.width, 16)), (0, DECAL_ROW))
    rects = {}; out = []
    for k, name in enumerate(MARKS):
        im = draw_mark(name); cx = k * 16 + (16 - im.width) // 2; cy = DECAL_ROW + 16 - im.height
        atlas.alpha_composite(im, (cx, cy)); rects[name] = [cx, cy, im.width, im.height] + (["f"] if MARKS[name][4] else []); out.append((name, im))
    atlas.save(P('assets/world/decals.png'))
    raw = open(P('data/decals.json')).read(); dj = json.loads(raw)
    for zone, names in LISTS.items(): dj[zone] = [rects[n] for n in names]
    json.dump(dj, open(P('data/decals.json'), 'w'))
    return out

def install():
    gimg = Image.open(P('assets/world/ground.png')).convert('RGBA'); tiles = {}
    for k in MINE:
        im = TILES[k](); assert im.size == (S, S); tiles[k] = im; gimg.paste(im, (ORDER.index(k) * S, 0))
    gimg.save(P('assets/world/ground.png'))
    gj = load_json('data/ground.json')
    for k, (rp, st) in RIM.items(): gj['rim'][k] = rgbhex(PAL.col(rp, st))
    gj.setdefault('apron', {})
    for k, (rp, st) in APRON.items(): gj['apron'][k] = rgbhex(PAL.col(rp, st))
    save_json('data/ground.json', gj)
    dec = install_decals()
    for k, im in tiles.items():
        print(report_line(report(im, PAL, 'tile', k))); tile_preview(im, os.path.join(PREVIEW4, 'tile_%s.png' % k), 3, 2)
    for k, im in dec: print(report_line(report(im, PAL, 'decal', k)))
    sheet(list(tiles.items()), os.path.join(PREVIEW4, 'w4_grounds.png'), scale=2, cols=5)
    sheet(dec, os.path.join(PREVIEW4, 'w4_marks.png'), scale=6, cols=8, bg=PAL.col('ash', 3))
    return tiles, dec

if __name__ == '__main__':
    install()
