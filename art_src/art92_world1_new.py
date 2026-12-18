# 0.92.0: world1's new cells, in its own band of the props atlas (y 2200 on): Emberleaf Vale's own undergrowth, so the vale is red and gold
# at knee height as well as in its crowns: a shrub of turning leaves (bush_ember, in place of the steppe's dry bush there) and a russet
# tuft of tall grass (grass_russet, in place of the dry grass). Each has the fields of the thing it replaces (both give fiber). Their
# entries are added to data/props.json by key; their places are fixed (band_layout), so a re-run puts them back where they were.
# Run from art_src:  python3 art92_world1_new.py
from art92_world1_common import *

def bush_ember(seed=301):
    """A shrub of turning leaves: the meadow bush's build in deep red, lit to orange, with gold sprigs where the light falls."""
    w, h = 28, 22; c = Canvas(w, h, PAL, seed)
    lf = c.material([PAL.col('leaf_red', 0), PAL.col('leaf_red', 1), PAL.col('leaf_red', 2), PAL.col('leaf_red', 3), PAL.col('leaf_autumn', 4)])
    lobes = [(14, 6, 6, 4.5), (7.5, 9, 5, 5), (20.5, 9, 5, 5), (10, 14, 6.5, 5), (18, 14, 6.5, 5), (4.5, 15, 3, 3.5), (23.5, 15, 3, 3.5)]
    foliage(c, lobes, lf, (14, 11), (13, 10), rim=0.30)
    gd = c.material('leaf_gold')
    for (lx, ly, rx, ry) in lobes[:5]:
        gx, gy = int(lx - rx * 0.45), int(ly - ry * 0.45)
        for (dx, dy) in ((0, 0), (1, 0), (1, -1)):
            if c.m[gy + dy, gx + dx] == lf: c.step(gx + dx, gy + dy, gd, 3)
    return finish(c, (14, 19.5, 11, 2.6), steps={lf: ([0.36, 0.56, 0.80], 1)})

def grass_russet(seed=302):
    """A tuft of tall autumn grass: blades gone russet and gold, pale at their tips, darker at the root."""
    rows = [". . . . . . . . . . . . . . . .",
            ". . . . . . . o . . . . . . . .",
            ". . . . o . o L o . . o . . . .",
            ". . . o L o o G o . o L o . . .",
            ". . . o G o o G g o o G o . . .",
            ". . o o G g o G g o o g o o . .",
            ". o L o G g o R g o G g o R o .",
            ". o G g R g o R g o G g o g o .",
            ". . o G R g g G g g R g G g o .",
            ". . o G g g g G g g G g g o . .",
            ". . o G g g g g g g g g g o . .",
            ". . o v g v g v g v g v g o . .",
            ". . . o o o o o o o o o o . . .",
            ". . . . . . . . . . . . . . . ."]
    lg = {'o': ('grass_autumn', 1), 'L': ('leaf_gold', 3), 'G': ('leaf_autumn', 3), 'g': ('grass_autumn', 5), 'v': ('grass_autumn', 3), 'R': ('leaf_red', 2)}
    from art92_world1_common import grid
    return grid(rows, lg, (8, 12.5, 6.0, 1.5))

# ---------------------------------------------------------------- the Harvest Barrow's own furniture
def barrow_niche(seed=303):
    """A burial niche built against a wall of the Harvest Barrow: a recess framed in dry stone with a skull and two lit candles on its sill
    (it gives off candlelight). Stands on the floor tile in front of the wall, so it reads as set into the wall's face."""
    w, h = 26, 34; c = Canvas(w, h, PAL, seed); st = c.material('stone_warm'); dk = c.material('ink'); bn = c.material('cloth_white'); cd = c.material('cloth_red')
    fi = c.material('fire')
    frame = c.rect(2, 4, 24, 31); c.face(frame, st, (-0.25, -0.1, 1.0), amb=0.24)
    for y in (10, 17, 24): c.l[y, 2:24] = 0.05
    for (y0, jx) in ((4, 9), (11, 16), (18, 7), (25, 14)): c.l[y0:y0 + 6, jx] = 0.05
    lint = c.rect(1, 2, 25, 6); c.face(lint, st, (-0.2, -0.7, 0.7), amb=0.3)
    rec = c.rrect(6, 8, 20, 24, 2); c._put(rec, dk, np.clip(0.2 + 0.02 * (np.mgrid[0:h, 0:w][0] - 8), 0.2, 0.5))
    sill = c.rect(5, 23, 21, 26); c.face(sill, st, (0, -0.9, 0.4), amb=0.35)
    sk = c.ellipse(13, 19, 3.6, 3.2); c.sphere(sk, bn, 12, 18, 4.2, 3.8, amb=0.3)
    for (x, y) in ((11, 19), (14, 19)): c.put(x, y, ('ink', 1))
    jaw = c.rect(11, 21, 16, 23); c.face(jaw, bn, (0, 0.2, 1.0), amb=0.3)
    for cx in (8, 18):
        cdl = c.rect(cx, 19, cx + 2, 23); c.cylinder(cdl, cd, cx, cx + 2, amb=0.4)
        for (x, y, l) in ((cx, 18, 0.6), (cx + 1, 18, 0.75), (cx, 17, 0.75), (cx + 1, 16, 0.85), (cx + 1, 17, 0.9)): c.m[y, x] = fi; c.l[y, x] = l
    return finish(c, (13, 31.5, 11, 1.8), steps={st: ([0.30, 0.50, 0.72], 1), bn: ([0.45, 0.7], 2), fi: ([0.7, 0.88], 2), cd: ([0.5], 2)})

def barrow_roots(seed=304):
    """Roots of the mound above coming down through a wall of the Barrow: a curtain of them, lit along their fronts, their tips curling,
    a little earth falling with them. Stands against the wall like the niche."""
    w, h = 24, 32; c = Canvas(w, h, PAL, seed); rt = c.material('bark'); so = c.material('soil')
    top = c.rect(1, 1, 23, 5); c.face(top, so, (0, 0.4, 1.0), amb=0.2)
    rr = random.Random(seed)
    for k, x0 in enumerate((3, 6, 9, 12, 15, 18, 21)):
        ln = rr.randint(14, 27); x = x0
        for i in range(ln):
            if i % 5 == 4: x += rr.choice((-1, 0, 1))
            x = max(1, min(w - 3, x))
            wdt = 2 if i < ln - 6 else 1
            for d in range(wdt): c.m[3 + i, x + d] = rt; c.l[3 + i, x + d] = 0.65 if d == 0 else 0.35
        c.m[3 + ln, x + 1] = rt; c.l[3 + ln, x + 1] = 0.5                  # the curling tip
    return finish(c, (12, 30.5, 9, 1.4), steps={rt: ([0.36, 0.56, 0.78], 1), so: ([0.4], 2)})

def barrow_slab(seed=305):
    """A grave slab set in the Barrow's floor: a long stone lid with a plain raised border, cracked across, a few leaves blown onto it."""
    w, h = 32, 18; c = Canvas(w, h, PAL, seed); st = c.material('stone_warm'); lf = c.material('leaf_autumn'); lr = c.material('leaf_red')
    body = c.rrect(2, 4, 30, 15, 1); c.face(body, st, (0, 0.35, 1.0), amb=0.2)
    top = c.rrect(2, 3, 30, 12, 1); c.face(top, st, (-0.2, -0.95, 0.3), amb=0.32)
    inner = c.rect(5, 5, 27, 10); c.face(inner, st, (-0.1, -0.95, 0.3), amb=0.22)
    for (x, y) in ((14, 5), (15, 6), (15, 7), (16, 8), (17, 9)): c.step(x, y, st, 1)
    for (x, y, mt) in ((8, 6, lf), (9, 6, lf), (22, 8, lr), (23, 8, lr), (23, 7, lr)): c.m[y, x] = mt; c.l[y, x] = 0.6
    return finish(c, (16, 15.0, 14, 1.8), steps={st: ([0.30, 0.50, 0.70], 1)})

NEW = {   # name: (draw, entry fields beside its place and size)
    'bush_ember': (bush_ember, {'solid': 0, 'harvest': 'fiber', 'hp': 2, 'sway': True, 'glow': False, 'foot': None}),
    'grass_russet': (grass_russet, {'solid': 0, 'harvest': 'fiber', 'hp': 1, 'sway': True, 'glow': False, 'foot': None}),
    'barrow_niche': (barrow_niche, {'solid': 1, 'harvest': None, 'hp': 0, 'sway': False, 'glow': True, 'foot': None, 'light': 'candle'}),
    'barrow_roots': (barrow_roots, {'solid': 0, 'harvest': None, 'hp': 0, 'sway': False, 'glow': False, 'foot': None}),
    'barrow_slab': (barrow_slab, {'solid': 0, 'harvest': None, 'hp': 0, 'sway': False, 'glow': False, 'foot': None}),
}

PIECES = {k: v[0] for k, v in NEW.items()}

def build(only=None): return {k: v[0]() for k, v in NEW.items() if not only or k in only}

def install(only=None):
    imgs = {k: v[0]() for k, v in NEW.items()}
    places = band_layout([(k, im.width + 2, im.height + 2) for k, im in imgs.items()])       # a 1 px empty edge all round: they sway
    need = max(y + imgs[k].height + 2 for k, (x, y) in places.items())
    a = atlas(need); props = load_json('data/props.json')
    for k, im in imgs.items():
        x, y = places[k]; a.paste(Image.new('RGBA', (im.width + 2, im.height + 2)), (x, y)); a.alpha_composite(im, (x + 1, y + 1))
        e = {'x': x + 1, 'y': y + 1, 'w': im.width, 'h': im.height}; e.update(NEW[k][1]); props[k] = e
    if not FLAT:
        save_atlas(); json.dump(props, open(P('data/props.json'), 'w'))
    return imgs

if __name__ == '__main__':
    imgs = install() if not FLAT else build()
    report_all(list(imgs.items()))
    sheet(list(imgs.items()), os.path.join(PREVIEW, 'new_autumn.png'), scale=6, cols=4, bg=PAL.col('grass_autumn', 4))
