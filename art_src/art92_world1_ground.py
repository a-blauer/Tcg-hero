# 0.92.0: region 1's grounds (world1): Emberleaf Vale's grass, the tilled soil of fields, camps and the Harvest Barrow's floor, and the earth
# rock that region 1's dungeons, grottos, cliffs and ridges are cut from (wall_earth), plus Thornwood's root-bound rock (wall_root: see the note
# at W1_ROOT). The grounds are plain tiles on the palette's ground ramps (World.TONE lays the large lighter and darker patches over them in
# world space); the small things on Emberleaf's grass are marks laid in drifts (data/decals.json "autumn", a new row of decals.png at y 58).
# The rock tiles are drawn to be stood up by the RELIEF shader: strata, stones and roots that read on a 12 px face and a dim top.
# Run from art_src:  python3 art92_world1_ground.py
from art92_world1_common import *
from art92_ground import S, tnoise, clean, paint, stamp, calm

ORDER = load_json('data/ground.json')['order']
# wall_root is listed for world-2 in PLAN.md (and world-2 redrew it), though Thornwood is what uses it (its cliffs, its ridge to Emberleaf
# Vale and its grottos). So world1 leaves it alone by default; W1_ROOT=1 installs world1's dark mossy version instead, if the lead wants it.
W1_ROOT = os.environ.get('W1_ROOT', '0') == '1'

def autumn():
    """Emberleaf Vale's grass: one calm olive-gold field with a few faint strokes one step off it (they keep it from reading as a flat carpet
    underground, where the Harvest Barrow has it in patches and no marks are laid). Its leaves, tufts and asters are marks in drifts."""
    img = calm('grass_autumn', 4, 81)
    for k, (x, y) in enumerate(scatter(S, S, 8, 36, seed=87)):
        stamp(img, [["5 5"], ["3", "3"], ["5 5 ."], [". 3", "3 ."]][k % 4], x, y, 'grass_autumn')
    return img

def soil():
    """Tilled and trodden earth (fields, camps, the Harvest Barrow's floor): a calm dark brown with clods, pebbles, a few hairline cracks and
    root ends, spread evenly and sparse enough that the tile never shows (World.TONE lays the large patches over it). Underground, where no
    marks are laid in drifts, these are what keep the floor from reading as a void."""
    img = calm('soil', 3, 83)
    designs = [[". 5 5 .", "5 4 4 2", ". 2 2 ."], ["2 2 .", "2 1 1"], ["4 4"], [". 5 .", "5 4 2", ". 2 ."], ["1 1 . .", ". 1 1 1"], [". . 1", ". 1 .", "1 . ."],
               ["4 4 .", ". 2 2"]]
    for k, (x, y) in enumerate(scatter(S, S, 14, 28, seed=85)):
        stamp(img, designs[k % len(designs)], x, y, 'soil', flip=(k // len(designs)) % 2 == 1)
    return img

def _blob_stone(img, x, y, rx, ry, ramp, base=1):
    """A stone set in the earth: an ellipse lit on its upper left in three tones, its lower right rim dark (wraps round the tile's edges)."""
    r = PAL.ramp(ramp); a = img.load()
    for j in range(-int(ry) - 1, int(ry) + 2):
        for i in range(-int(rx) - 1, int(rx) + 2):
            d = (i / rx) ** 2 + (j / ry) ** 2
            if d > 1.0: continue
            lit = -(i / rx) * 0.55 - (j / ry) * 0.75
            st = base - 1 if d > 0.72 and lit < 0 else (base + 2 if lit > 0.45 else (base + 1 if lit > -0.15 else base))
            st = max(0, st)
            a[(x + i) % S, (y + j) % S] = tuple(r[st]) + (255,)

def _root(img, pts, width, ramp, lit_step=3, mid_step=2, dark_step=1):
    """A root through the earth: a thick band along a path, lit along its top edge and dark along its bottom (wraps)."""
    r = PAL.ramp(ramp); a = img.load(); path = []
    for k in range(len(pts) - 1): path += line_pts(*pts[k], *pts[k + 1])
    for (x, y) in path:
        for d in range(width):
            st = lit_step if d == 0 else (dark_step if d == width - 1 else mid_step)
            a[x % S, (y + d) % S] = tuple(r[st]) + (255,)

def wall_earth():
    """Earth rock: dark packed earth in faint strata (bands one step apart with ragged edges), a few stones of warm grey set in it and a root
    or two threading down. Drawn dark and quiet, so the floors lead: on a dungeon wall the RELIEF shader stands it up, its top dimmed to near
    black and its 12 px face lit from the floor up, where the strata run across like courses; out of doors it is the cliffs' rock."""
    yy, xx = np.mgrid[0:S, 0:S]
    n1 = tnoise(2, 91, 2); n2 = tnoise(6, 92, 1)
    v = (yy + 12.0 * (n1 - 0.5) + 4.0 * (n2 - 0.5)) % 30
    idx = np.where(v < 5, 0, np.where(v < 24, 1, 2))
    idx = clean(idx, 1, min_size=30, passes=3)
    img = paint(idx, 'dirt')
    rr = random.Random(93)
    for k, (x, y) in enumerate(scatter(S, S, 6, 44, seed=93)):
        _blob_stone(img, x, y, rr.uniform(3.5, 5.0), rr.uniform(2.4, 3.2), 'stone_warm', base=0)
    for k in range(2):
        x = rr.randrange(S); y = rr.randrange(S)
        _root(img, [(x, y), (x + 2, y + 8), (x + 1, y + 16), (x + 3, y + 24)], 2, 'bark', 1, 0, 0)
    return img

def wall_root():
    """Thornwood's rock: a dark mossy loam, green as the woods over it, bound in roots that wander through it (lit only along their tops),
    with paler cushions of moss in its hollows. Dark and quiet like the earth rock, so a grotto's floor and the forest's paths lead."""
    img = calm('grass_forest', 1, 97); rr = random.Random(99)
    a = img.load(); mk = PAL.ramp('grass_forest'); base = tuple(PAL.col('grass_forest', 1))
    for (x, y) in scatter(S, S, 9, 30, seed=101):                         # moss cushions first, under the roots
        rx, ry = rr.uniform(4, 7), rr.uniform(2.5, 3.6)
        for j in range(-4, 5):
            for i in range(-8, 9):
                if (i / rx) ** 2 + (j / ry) ** 2 > 1: continue
                px, py = (x + i) % S, (y + j) % S
                a[px, py] = tuple(mk[3 if j < -ry * 0.3 else 2]) + (255,)
    for k in range(5):                                                      # roots: random walks across the tile, three pixels thick
        x = rr.randrange(S); y = rr.randrange(S); pts = [(x, y)]
        for i in range(6):
            x += rr.randint(10, 18); y += rr.randint(-6, 6); pts.append((x, y))
        _root(img, pts, 3, 'bark_dark', 3, 2, 0)
    for k in range(4):
        x = rr.randrange(S); y = rr.randrange(S)
        _root(img, [(x, y), (x + 2, y + 9), (x + 1, y + 18)], 2, 'bark_dark', 2, 1, 1)
    return img

# ---------------------------------------------------------------- Emberleaf Vale's marks (decals "autumn"), laid in drifts by World._decals
AUTUMN_MARKS = {      # name: (base ramp, rows, legend, flower?)
    'leaves_r': ('grass_autumn', [". R r . . . .", "R R r . . A .", ". r 2 . A A a", ". . . . . a 2"], {'R': ('leaf_red', 3), 'r': ('leaf_red', 1), 'A': ('leaf_autumn', 4), 'a': ('leaf_autumn', 2)}, False),
    'leaves_g': ('grass_autumn', [". . G G . . .", ". G G g . . .", ". . g 2 . R .", ". . . . R R r", ". . . . . r 2"], {'G': ('leaf_gold', 3), 'g': ('leaf_gold', 1), 'R': ('leaf_red', 3), 'r': ('leaf_red', 1)}, False),
    'leaves_o': ('grass_autumn', [". A A . . . . .", "A A a . . G . .", ". a 2 . G G g .", ". . . . . g 2 .", ". . R r . . . .", ". R r 2 . . . ."],
                 {'A': ('leaf_autumn', 4), 'a': ('leaf_autumn', 2), 'G': ('leaf_gold', 3), 'g': ('leaf_gold', 1), 'R': ('leaf_red', 3), 'r': ('leaf_red', 1)}, False),
    'tuft_dry': ('grass_autumn', [". 7 . . 7 .", ". 6 . 7 6 .", "6 5 . 6 5 .", "5 5 5 5 5 3", ". 3 3 3 3 ."], {}, False),
    'tuft_dry2': ('grass_autumn', [". . 7 . .", ". 7 6 . 7", "6 6 5 6 6", ". 3 5 5 3", ". . 3 3 ."], {}, False),
    'acorns': ('grass_autumn', [". c . c .", "b b . b b", "b k . b k", ". 2 . 2 ."], {'c': ('bark', 2), 'b': ('wood', 3), 'k': ('wood', 1)}, False),
    'twigs': ('grass_autumn', [". . . . . T .", ". . . T t 2 .", ". T T t 2 . .", "T t 2 . . . ."], {'T': ('bark', 4), 't': ('bark', 3)}, False),
    'asters': ('grass_autumn', [". V v . . . .", ". v y . V v .", ". . 3 . v y .", ". . 3 . . 3 .", ". . 2 . . 2 ."], {'V': ('petal_violet', 3), 'v': ('petal_violet', 2), 'y': ('petal_yellow', 3)}, True),
    'pebbles_a': ('grass_autumn', [". a b . . . .", "a b b c . . .", ". c c d . a .", ". 2 2 . a c d", ". . . . 2 2 ."], {'a': ('stone_warm', 5), 'b': ('stone_warm', 4), 'c': ('stone_warm', 3), 'd': ('stone_warm', 2)}, False),
}
AUTUMN_LIST = ['leaves_r', 'leaves_g', 'leaves_o', 'leaves_r', 'leaves_o', 'leaves_g', 'leaves_o', 'tuft_dry', 'tuft_dry2', 'tuft_dry', 'acorns', 'twigs', 'pebbles_a', 'asters']      # fallen leaves most often: the Vale's warmth on the ground
DECAL_ROW = 58                         # world1's row of decals.png (PLAN.md): one 16 px row of 16 px cells

def draw_mark(name):
    base, rows, legend, _ = AUTUMN_MARKS[name]; cells = [r.split() for r in rows]; gh = len(cells); gw = max(len(r) for r in cells)
    im = Image.new('RGBA', (gw, gh)); a = im.load()
    for j, row in enumerate(cells):
        for i, ch in enumerate(row):
            if ch == '.': continue
            ramp, st = legend[ch] if ch in legend else (base, int(ch))
            a[i, j] = tuple(PAL.ramp(ramp)[st]) + (255,)
    return im

def install_decals():
    atlas = Image.open(P('assets/world/decals.png')).convert('RGBA')
    if atlas.height < DECAL_ROW + 16:
        big = Image.new('RGBA', (atlas.width, DECAL_ROW + 16)); big.paste(atlas, (0, 0)); atlas = big
    atlas.paste(Image.new('RGBA', (atlas.width, 16)), (0, DECAL_ROW))
    rects = {}; out = []
    for k, name in enumerate(AUTUMN_MARKS):
        im = draw_mark(name); cx = k * 16 + (16 - im.width) // 2; cy = DECAL_ROW + 16 - im.height
        atlas.alpha_composite(im, (cx, cy)); rects[name] = [cx, cy, im.width, im.height] + (["f"] if AUTUMN_MARKS[name][3] else []); out.append((name, im))
    if not FLAT: atlas.save(P('assets/world/decals.png'))
    dj = load_json('data/decals.json'); dj['autumn'] = [rects[n] for n in AUTUMN_LIST]
    if not FLAT: json.dump(dj, open(P('data/decals.json'), 'w'))
    return out

TILES = {'autumn': autumn, 'soil': soil, 'wall_earth': wall_earth}
if W1_ROOT: TILES['wall_root'] = wall_root
RIMS = {'autumn': ('grass_autumn', 2), 'soil': ('soil', 1)}      # the 1 px lip at a ground's edge: two quiet steps darker than the ground

def build(): return {k: fn() for k, fn in TILES.items()}

def install():
    tiles = build()
    if not FLAT:
        gimg = Image.open(P('assets/world/ground.png')).convert('RGBA')
        for k, im in tiles.items(): gimg.paste(im, (ORDER.index(k) * S, 0))
        gimg.save(P('assets/world/ground.png'))
        gj = load_json('data/ground.json')
        for k, (rp, st) in RIMS.items(): gj['rim'][k] = rgbhex(PAL.col(rp, st))
        json.dump(gj, open(P('data/ground.json'), 'w'))
    return tiles

if __name__ == '__main__':
    tiles = install(); dec = install_decals()
    for k, im in tiles.items(): print(report_line(report(im, PAL, 'tile', k))); tile_preview(im, os.path.join(PREVIEW, 'tile_%s.png' % k), 3, 2)
    for k, im in dec: print(report_line(report(im, PAL, 'decal', k)))
    sheet([(k, v) for k, v in tiles.items()], os.path.join(PREVIEW, 'grounds.png'), scale=2, cols=4)
    sheet(dec, os.path.join(PREVIEW, 'decals_autumn.png'), scale=8, cols=6, bg=PAL.col('grass_autumn', 4))
