# 0.92.0: the Drylands' plants (world-3), redrawn to the art guide with the shared kit: dry grass bent by the wind, the dry scrub bush, the
# saguaro with its red fruit (prickly pear), the flat-topped acacia of the steppe, the bleached dead tree of the dunes and the barrens, and
# the two wild crops (barley on the steppe, chili in the barrens). Light from the top left, 3-5 tones a material, a 1 px outline in a dark
# step of each part's own colour, a soft contact shadow. Each keeps its atlas cell (data/props.json), so nothing in the game moves.
# Run from art_src:   python3 art92_world3_plants.py [names...]
import math, random
import numpy as np
from scipy import ndimage
from art92_world3_common import *


def tube_light(c, mask, mat, k=1.0, amb=0.18, squash=1.0):
    """Light a rounded part (a limb, a trunk, a cactus arm) from its own shape: the distance to its edge is its height, so it is lit like a
    tube or a dome from the top left, whatever its outline."""
    d = ndimage.distance_transform_edt(mask)
    hmap = np.sqrt(np.clip(d, 0, None)) * 2.2 * k
    return c.height(mask, mat, hmap, strength=1.0 * squash, amb=amb)


def limb_mask(c, pts, r0, r1):
    """A tapering limb along a polyline: discs from radius r0 at the first point to r1 at the last."""
    m = np.zeros((c.h, c.w), bool); n = len(pts); total = sum(math.dist(pts[i], pts[i + 1]) for i in range(n - 1)) or 1.0; run = 0.0
    for i in range(n - 1):
        (x0, y0), (x1, y1) = pts[i], pts[i + 1]; L = max(1, int(math.dist(pts[i], pts[i + 1]) * 2))
        for k in range(L + 1):
            t = k / L; x = x0 + (x1 - x0) * t; y = y0 + (y1 - y0) * t; f = (run + math.dist(pts[i], (x, y))) / total
            r = r0 + (r1 - r0) * f; m |= c.ellipse(x, y, r, r)
        run += math.dist(pts[i], pts[i + 1])
    return m


# ---------------------------------------------------------------- grass: blades drawn one by one, outlined in a dark step of the straw
def blade_tuft(w, h, blades, ramp, tones=(1, 2, 3), tip=4, shadow=None, root_rows=1):
    """A tuft from blades, back to front: each blade a 1 px path from root to tip, dark at the root and lit at the tip, then the whole
    tuft outlined in the ramp's darkest step (so each blade reads as a slim stroke with its own edge, as the pilot's grass does)."""
    im = Image.new('RGBA', (w, h)); a = im.load(); r = PAL.ramp(ramp)
    for pts in blades:
        path = curve_pts(pts) if len(pts) > 2 else line_pts(*pts[0], *pts[1]); n = len(path)
        for i, (x, y) in enumerate(path):
            f = i / max(1, n - 1)
            st = tones[0] if f < 0.25 else (tones[1] if f < 0.55 else (tones[2] if f < 0.85 else tip))
            if 0 <= x < w and 0 <= y < h: a[x, y] = tuple(r[st]) + (255,)
    im = outline(im, PAL, lit_lighter=False)
    if shadow: im = contact_shadow(im, *shadow, pal=PAL)
    return im


def drygrass():
    """Tall dry grass, every blade bent the same way by the wind, the tips lit gold, a seed head standing up out of it."""
    B = [[(4, 12), (3, 9), (2, 6)], [(6, 12), (6, 7), (8, 3)], [(8, 12), (10, 8), (13, 5)], [(7, 12), (8, 9), (11, 8), (14, 8)], [(5, 12), (5, 9), (5, 4)]]
    im = blade_tuft(16, 14, B, 'straw', tones=(1, 2, 2), tip=3, root_rows=1)
    a = im.load(); r = PAL.ramp('straw')
    for (x, y) in ((8, 3), (5, 4)):                                      # seed heads: a lit grain on top of the stalk
        if a[x, y][3]: a[x, y] = tuple(r[4]) + (255,)
    return unchecker(contact_shadow(im, 7.5, 12.5, 6.0, 1.4, pal=PAL))


def crop_barley():
    """Wild barley: three ears nodding on their straw stalks, each ear a braid of plump grains under long awns that catch the light,
    and a green leaf at the foot. Reads as barley, not as the dry grass round it: heavier heads, green at the foot."""
    rows = [". . a . . . . a . . . . . . . .",
            ". . . a . . . a . . . . a . . .",
            ". . . a . . . a . . . a . . . .",
            ". . . o o . o o . . . a . . . .",
            ". . o W w o W w o . o o . . . .",
            ". . o W d o W d o o W w o . . .",
            ". . o w d o w d o o W d o . . .",
            ". . . o o . o o . o w d o . . .",
            ". . . . v . v . . . o o . . . .",
            ". . . . v . v . . . v . . . . .",
            ". . . . . v v . . v . . . . . .",
            ". . . G G . v . v . . G G . . .",
            ". . . o G G v v . . G G o . . .",
            ". . . . o G v v . G G o . . . .",
            ". . . . . . v v . . . . . . . .",
            ". . . . . . . . . . . . . . . ."]
    lg = {'o': ('reed', 0), 'W': ('wheat', 4), 'w': ('wheat', 3), 'd': ('wheat', 2), 'a': ('straw', 1), 'v': ('straw', 1), 'G': ('reed', 2)}
    im = grid(rows, lg)
    a = im.load()                                                        # the ears are outlined in the grain's own dark step, the leaves in the leaf's
    for y in range(3, 9):
        for x in range(16):
            if a[x, y][3] and tuple(a[x, y][:3]) == tuple(PAL.col('reed', 0)): a[x, y] = tuple(PAL.col('wheat', 1)) + (255,)
    return unchecker(contact_shadow(im, 7.5, 14.5, 4.5, 1.2, pal=PAL))


def crop_chili():
    """A chili plant: a low round bush of dark green leaves in three lobes (lit on the upper left), three red chilies hanging from it, each a
    curved pod lit along its top."""
    rows = [". . . . . . . . . . . . . . . .",
            ". . . . . o o o . o o o . . . .",
            ". . . o o L L G o L L G o . . .",
            ". . o L L L G G o L G G g o . .",
            ". o L L G G G g g G G g g o . .",
            ". o G G G g g g G g g g g o . .",
            ". o g g g o o g g g o o o . . .",
            ". . o o o R o o g o R o . . . .",
            ". . . . o R r o o o R r o . . .",
            ". . . o R r q o o R r q o . . .",
            ". . . o R q o . o R r q o . . .",
            ". . . . o o . . . o q o . . . .",
            ". . . . . . . . . . o . . . . .",
            ". . . . . . . . . . . . . . . .",
            ". . . . . . . . . . . . . . . ."]
    lg = {'o': ('leaf_dark', 0), 'L': ('leaf_dark', 5), 'G': ('leaf_dark', 4), 'g': ('leaf_dark', 3),
          'R': ('petal_red', 3), 'r': ('petal_red', 2), 'q': ('petal_red', 1)}
    im = grid(rows, lg)
    a = im.load()                                                        # each pod outlined in the red's own darkest step
    for y in range(7, 13):
        for x in range(16):
            if a[x, y][3] and tuple(a[x, y][:3]) == tuple(PAL.col('leaf_dark', 0)):
                nb = [a[x + dx, y + dy] for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)) if 0 <= x + dx < 16 and 0 <= y + dy < 15]
                if any(n[3] and tuple(n[:3]) in {tuple(PAL.col('petal_red', k)) for k in (1, 2, 3)} for n in nb) and y >= 8: a[x, y] = tuple(PAL.col('petal_red', 0)) + (255,)
    return unchecker(contact_shadow(im, 7.5, 12.5, 5.5, 1.4, pal=PAL))


# ---------------------------------------------------------------- the dry scrub bush
def bush_dry():
    """Dry scrub (sagebrush): a low, wide mound of small grey-green leaf clusters, each lobe lit on its upper left with a dark gap under it,
    pale twigs showing at its foot. Sage, not grass green: it reads as a living plant on orange sand, red clay and gold grass alike."""
    w, h = 28, 22; c = Canvas(w, h, PAL, 31); lf = c.material('leaf_dark'); tw = c.material('bark_pale')
    for (x0, y0, x1, y1) in ((13, 19, 9, 13), (14, 19, 19, 12), (14, 19, 14, 10)):       # the woody heart, seen through the gaps
        for (x, y) in line_pts(x0, y0, x1, y1):
            for dx in (0, 1): c.m[y, x + dx] = tw; c.l[y, x + dx] = 0.6 if dx == 0 else 0.4
    lobes = [(8, 8.5, 4.6, 3.8), (15, 6.5, 5.0, 4.0), (21, 9, 4.4, 3.6), (5, 13.5, 4.0, 3.4), (12, 12, 5.2, 3.8), (19, 13, 5.2, 3.8),
             (24, 14.5, 3.4, 3.0), (9, 16, 4.6, 2.8), (17, 16.5, 4.6, 2.8)]
    foliage(c, lobes, lf, (14, 11.5), (12.5, 8.5), rim=0.34, big_k=0.55)
    for (lx, ly, rx, ry) in lobes[:7]:                                    # a lit sprig on each lobe
        gx, gy = int(lx - rx * 0.4), int(ly - ry * 0.5)
        for (dx, dy) in ((0, 0), (1, 0), (1, -1)):
            if c.m[gy + dy, gx + dx] == lf: c.step(gx + dx, gy + dy, lf, 6)
    return finish(c, (14, 19.5, 11.5, 2.6), steps={lf: ([0.34, 0.52, 0.72], 3), tw: ([0.5], 2)})


# ---------------------------------------------------------------- the saguaro
def cactus():
    """A saguaro: a ribbed green column with two arms turned up, rounded tops, lit from the left; ripe red fruit on its crown and on the tip
    of an arm (the prickly pear you gather from it)."""
    w, h = 18, 28; c = Canvas(w, h, PAL, 41); g = c.material('leaf_teal'); fr = c.material('berry')
    body = c.rrect(6, 3, 12, 26, 3)
    arm_l = c.rrect(1, 8, 5, 18, 2) | c.rect(3, 15, 7, 19)              # the left arm: out from the trunk low down, then up
    arm_r = c.rrect(13, 5, 17, 14, 2) | c.rect(11, 11, 15, 15)          # the right arm, higher
    for m, (x0, x1) in ((arm_l, (1, 5)), (arm_r, (13, 17)), (body, (6, 12))):
        c.cylinder(m, g, x0 - 0.5, x1 + 0.5, amb=0.18)
    c.add(c.rect(3, 15, 7, 19) & ~body, -0.12); c.add(c.rect(11, 11, 15, 15) & ~body, -0.08)      # where each arm turns, a little shaded
    c.cylinder(body, g, 5.5, 12.5, amb=0.18)                            # the trunk in front of where the arms join it
    for x, (y0, y1) in ((8, (5, 25)), (10, (5, 25)), (3, (10, 17)), (15, (7, 13))):         # ribs: a darker pleat down each part
        for y in range(y0, y1):
            if c.m[y, x] == g: c.l[y, x] -= 0.16
    for (x, y) in ((8, 2), (9, 2), (8, 3), (9, 3), (10, 3)):              # fruit on the crown
        c.m[y, x] = fr; c.l[y, x] = 0.85 if y == 2 else 0.6
    for (x, y) in ((14, 4), (15, 4), (15, 5)):                          # and on the right arm
        c.m[y, x] = fr; c.l[y, x] = 0.85 if y == 4 else 0.55
    img = finish(c, (9, 25.5, 6.5, 1.8), steps={g: ([0.34, 0.52, 0.74], 1), fr: ([0.7], 3)})
    return img


# ---------------------------------------------------------------- the acacia of the steppe
def tree_acacia0():
    """A steppe acacia: a wide, flat crown in two layers of small olive leaf, lit on top and shaded underneath, held up on a trunk that
    forks twice into bare grey limbs. The crown sways; the trunk stands still (World.SWAY cuts 22 px above the foot)."""
    w, h = 60, 80; c = Canvas(w, h, PAL, 51); bk = c.material('bark'); lf = c.material('reed')
    foot = h - 3
    trunk = limb_mask(c, [(29, foot), (29, 58), (30, 50)], 3.4, 2.6)
    limbs = [limb_mask(c, [(30, 52), (22, 40), (13, 30)], 2.3, 1.2), limb_mask(c, [(30, 50), (37, 40), (47, 31)], 2.3, 1.2),
             limb_mask(c, [(30, 48), (31, 38), (28, 28)], 1.8, 1.0), limb_mask(c, [(22, 41), (20, 32)], 1.2, 0.8), limb_mask(c, [(38, 40), (40, 31)], 1.2, 0.8)]
    roots = c.poly([(24, foot + 1), (27, foot - 4), (32, foot - 4), (35, foot + 1)])
    wood = trunk | roots
    for m in limbs: wood |= m
    tube_light(c, wood, bk, amb=0.2)
    # the crown: flat pads of small leaf, one over another like plates, lit on top and dark along the underside; their rims bumpy with
    # clumps of leaf. Each pad is lit as one flattened dome, so it reads as a few large shapes (no busy lobes).
    pads = [(30, 29.5, 27, 5.0, 0.0), (11, 26.5, 8.5, 3.4, 0.0), (49, 26, 9, 3.6, 0.0), (29, 22.0, 21, 5.8, 0.10)]
    r = random.Random(52)
    for (cx, cy, rx, ry, lift) in pads:
        m = c.ellipse(cx, cy, rx, ry)
        for k in range(int(rx // 3)):                                    # clumps along the top edge
            ang = math.pi + (k + 0.5) / int(rx // 3) * math.pi; bx = cx + math.cos(ang) * rx * 0.86; by = cy + math.sin(ang) * ry * 0.9
            m |= c.ellipse(bx, by, r.uniform(2.0, 3.0), r.uniform(1.6, 2.2))
        c.sphere(m, lf, cx - rx * 0.25, cy - ry * 0.2, rx * 1.15, ry * 1.6, amb=0.08, base=lift)
        c.add(m & ~c.ellipse(cx, cy - 2.2, rx - 0.3, ry - 0.2), -0.16)   # the pad's underside rim, two pixels deep
    return finish(c, (30, foot + 0.5, 12, 2.8), steps={lf: ([0.30, 0.50, 0.90], 1), bk: ([0.52], 2)}, min_patch=3)


# ---------------------------------------------------------------- the dead tree
def tree_dead0():
    """A dead tree, bleached by the sun: a gnarled grey trunk flaring into roots, forking into a few bare limbs that reach up and out and
    end in short twigs. No leaves, no loose bits: every twig grows from a limb."""
    w, h = 48, 64; c = Canvas(w, h, PAL, 61); bk = c.material('bark_pale')
    foot = h - 3
    parts = [limb_mask(c, [(23, foot), (23, 46), (21, 36)], 3.6, 2.4),
             limb_mask(c, [(22, 40), (14, 30), (9, 18)], 2.2, 1.0), limb_mask(c, [(22, 36), (28, 26), (36, 16)], 2.2, 1.0),
             limb_mask(c, [(21, 37), (20, 24), (22, 10)], 1.9, 0.9), limb_mask(c, [(14, 30), (8, 28), (4, 23)], 1.2, 0.7),
             limb_mask(c, [(28, 27), (35, 26), (40, 22)], 1.2, 0.7), limb_mask(c, [(20, 24), (16, 15)], 1.0, 0.6),
             limb_mask(c, [(10, 20), (13, 13)], 0.9, 0.6), limb_mask(c, [(33, 19), (31, 12)], 0.9, 0.6), limb_mask(c, [(23, foot - 12), (28, foot - 16)], 1.0, 0.6),
             c.poly([(16, foot + 1), (20, foot - 5), (27, foot - 5), (31, foot + 1)])]
    wood = np.zeros((h, w), bool)
    for m in parts: wood |= m
    tube_light(c, wood, bk, amb=0.18)
    for (x, y) in ((22, 50), (22, 51), (23, 52), (24, 44), (24, 45)):    # a split in the trunk
        if c.m[y, x] == bk: c.step(x, y, bk, 1)
    return finish(c, (23.5, foot + 0.5, 10, 2.4), steps={bk: ([0.36, 0.56, 0.78], 1)})


PIECES = {'drygrass': drygrass, 'crop_barley': crop_barley, 'crop_chili': crop_chili, 'bush_dry': bush_dry, 'cactus': cactus,
          'tree_acacia0': tree_acacia0, 'tree_dead0': tree_dead0}
GROUNDS = {'drygrass': 'grass_steppe', 'crop_barley': 'grass_steppe', 'crop_chili': 'barrens', 'bush_dry': 'desert', 'cactus': 'desert',
           'tree_acacia0': 'grass_steppe', 'tree_dead0': 'barrens'}


def install(only=None):
    done = paint_props(PIECES, only)
    rows = report_all(done)
    for gname, ramp in (('steppe', 'grass_steppe'), ('desert', 'desert'), ('barrens', 'barrens')):
        items = [(k, base_cell(k), im) for k, im in done]
        small = [i for i in items if i[2].height < 40]
        if small: pairs_sheet(small, os.path.join(OUT, 'cmp_plants_%s_4x.png' % gname), scale=4, cols=5, bg=PAL.col(ramp, 4),
                              title='Drylands plants on the %s, 4x: before (0.91) | after (0.92)' % gname)
        big = [i for i in items if i[2].height >= 40]
        if big: pairs_sheet(big, os.path.join(OUT, 'cmp_trees_%s_4x.png' % gname), scale=4, cols=2, bg=PAL.col(ramp, 4), title='Drylands trees on the %s, 4x: before | after' % gname)
    return rows


if __name__ == '__main__':
    install(sys.argv[1:] or None)
