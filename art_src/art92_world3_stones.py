# 0.92.0: the Drylands' stones and bones (world-3), redrawn to the art guide with the shared kit: the sandstone and red rock boulders, the
# bones and skulls that lie about the dunes and the barrens, a heap of them worth picking through, the clay urn,
# two kinds of grave and the sword left standing on the Last Field, and the three zones' ruined pillars. Light from the top left, hard
# things as flat faces with crisp edges, 3-5 tones a material, a 1 px outline in a dark step of each part's own colour, a soft contact
# shadow. Each keeps its atlas cell (data/props.json). Run from art_src:   python3 art92_world3_stones.py [names...]
import math, random
import numpy as np
from scipy import ndimage
from art92_world3_common import *


def banded(c, mat, mask, y_of, rows, dl=-0.2):
    """Lay strata across a part: where y lies in one of `rows` (bands measured from the curve y_of(x)), the light drops by dl. The bands
    keep the face's own light, so they turn with the rock."""
    yy, xx = np.mgrid[0:c.h, 0:c.w]; rel = yy - y_of(xx)
    sel = np.zeros_like(mask)
    for (a, b) in rows: sel |= (rel >= a) & (rel < b)
    c.add(sel & mask, dl)


# ---------------------------------------------------------------- boulders
def rock_sand():
    """A sandstone boulder, worn by the wind into a tilted slab: a broad sunlit crown sloping away to the right, a front in half light and a
    side in shade (three flat faces, crisp edges, as the grey boulder is drawn); the layers of the stone run across its faces, tilted with
    it, and a crack runs down from the crown. Never a table, a stool or a loaf."""
    w, h = 30, 24; c = Canvas(w, h, PAL, 71); st = c.material('sandstone')
    top = [(2, 13), (4, 7), (8, 3), (13, 3), (20, 5), (26, 8), (23, 11), (13, 12), (4, 13)]
    front = [(2, 21), (2, 13), (4, 13), (13, 12), (23, 11), (23, 21)]
    side = [(23, 21), (23, 11), (26, 8), (28, 13), (27, 21)]
    facets(c, [(top, L_TOP), (front, (-0.2, 0.2, 1.0)), (side, (0.95, 0.05, 0.4))], st, amb=0.2)
    yy, xx = np.mgrid[0:h, 0:w]
    c.add(c.rect(5, 19, 23, h) & (c.m == st), -0.12)                     # the foot, out of the light
    fr = (c.poly(front) | c.poly(side)) & ~c.poly(top)
    lay = np.round(yy - 0.1 * (xx - 15)).astype(int)
    c.add(fr & ((lay == 15) | (lay == 18)) & (xx >= 4) & (xx <= 26), -0.16)      # the stone's layers, tilted with it
    for (x, y) in ((11, 12), (11, 13), (12, 14), (12, 15), (11, 16)): c.step(x, y, st, 1)       # a crack from the crown...
    for (x, y) in ((10, 13), (11, 14), (11, 15)): c.step(x, y, st, -2)                         # ...with a lit lip above it
    for (x, y) in ((7, 5), (8, 4), (9, 4), (10, 4)): c.step(x, y, st, -1)                      # where the crown catches the light
    return finish(c, (15, 21.5, 13.5, 2.6), steps={st: ([0.42, 0.6, 0.8], 1)})


def rock_red():
    """A little mesa of the barrens' red rock: steep layered sides stepping out to a ledge on the right, a flat sunlit top, a dark crack down
    its face. The same shape as the Mesa Heights, small enough to quarry."""
    w, h = 30, 24; c = Canvas(w, h, PAL, 73); st = c.material('clay')
    body = c.poly([(3, 21), (4, 14), (6, 8), (8, 5), (20, 5), (22, 8), (22, 12), (26, 13), (27, 21)])
    c.face(body & c.rect(0, 0, 14, h), st, L_LEFT, amb=0.26); c.face(body & c.rect(14, 0, w, h), st, L_FRONT, amb=0.22)
    c.face(body & c.rect(22, 0, w, h), st, L_RIGHT, amb=0.2)
    c.face(c.poly([(6, 8), (8, 4), (20, 4), (22, 8)]), st, L_TOP, amb=0.3)                                # the flat top
    c.face(c.poly([(22, 12), (23, 11), (27, 12), (26, 13)]), st, L_TOP, amb=0.3)                          # the ledge
    yy, xx = np.mgrid[0:h, 0:w]
    for y0 in (11, 16): c.add(body & (yy == y0) & ~c.poly([(6, 8), (8, 4), (20, 4), (22, 8)]), -0.22)      # the layers, right round it
    for (x, y) in ((12, 9), (12, 10), (13, 11), (13, 12), (12, 13), (12, 14), (13, 15), (13, 16), (13, 17)): c.step(x, y, st, 0)   # the crack
    for (x, y) in ((11, 10), (11, 11), (12, 12), (11, 14), (11, 15)): c.step(x, y, st, 4)
    for (x, y) in ((9, 5), (10, 5), (11, 5)): c.step(x, y, st, -1)
    return finish(c, (15, 21.5, 13, 2.5), steps={st: ([0.38, 0.56, 0.76], 1)})


# ---------------------------------------------------------------- bones: old bone, a warm cream, outlined in its own dark step
BONE = {'o': ('fur_cream', 0), 'B': ('fur_cream', 4), 'b': ('fur_cream', 3), 'n': ('fur_cream', 2), 'N': ('fur_cream', 1), 'k': ('ink', 1), 'K': ('ink', 2),
        'h': ('bark_pale', 3), 'H': ('bark_pale', 2), 'j': ('bark_pale', 1)}


def bone_mask(c, x0, y0, x1, y1, r=1.1, knob=1.9):
    """A long bone between two points: a shaft r thick with a round knob at each end."""
    m = np.zeros((c.h, c.w), bool)
    for (x, y) in line_pts(x0, y0, x1, y1): m |= c.ellipse(x + 0.5, y + 0.5, r, r)
    for (x, y) in ((x0, y0), (x1, y1)):
        dx, dy = (x1 - x0), (y1 - y0); L = max(1e-6, math.hypot(dx, dy)); px, py = -dy / L, dx / L
        m |= c.ellipse(x + 0.5 + px * 0.9, y + 0.5 + py * 0.9, knob * 0.8, knob * 0.8) | c.ellipse(x + 0.5 - px * 0.9, y + 0.5 - py * 0.9, knob * 0.8, knob * 0.8)
    return m


def bone_light(c, m, mat):
    d = ndimage.distance_transform_edt(m); c.height(m, mat, np.sqrt(d) * 2.4, strength=1.0, amb=0.3)


def bones():
    """Bones lying in the open: a long thigh bone on the ground, and a curved rib beside it standing out of the earth: bleached, lit along
    their tops, outlined in their own dark step, nothing floating."""
    w, h = 20, 12; c = Canvas(w, h, PAL, 77); b = c.material('fur_cream')
    fem = bone_mask(c, 2, 8, 12, 6)
    rib = np.zeros((h, w), bool)
    for (x, y) in curve_pts([(13, 9), (14, 5), (16, 3), (18, 4), (18, 6)]): rib |= c.ellipse(x + 0.5, y + 0.5, 0.75, 0.75)
    bone_light(c, rib, b); bone_light(c, fem, b)
    img = finish(c, (10, 9.0, 8.5, 1.6), steps={b: ([0.5, 0.75], 2)})
    return img


def skull():
    """A horned skull on the ground, as a steer's: a long face with two dark sockets, a nose slot, the horns sweeping out and up."""
    rows = [". . . . . . . . . . . . . .",
            ". o o . . . . . . . . o o .",
            "o h o . . . . . . . . o h o",
            "o H o . o o o o o o . o H o",
            ". o H o B B B b b b o H o .",
            ". . o b B b b b b n n o . .",
            ". . o b k k b b k k n o . .",
            ". . o n K k n n K k N o . .",
            ". . . o n n k k n N o . . .",
            ". . . . o N k k N o . . . .",
            ". . . . . o o o o . . . . .",
            ". . . . . . . . . . . . . ."]
    return unchecker(grid(rows, BONE, (7, 10.5, 5.5, 1.3)))


def bone_pile():
    """A heap of bones worth picking through (loot): long bones crossed every way, a horned skull on top looking out, a rib curling out of
    the heap. Brighter and busier than the bones strewn about, so it reads as something to search."""
    w, h = 32, 20; c = Canvas(w, h, PAL, 79); b = c.material('fur_cream'); hp = c.material('bark_pale')
    heap = c.ellipse(16, 15, 13, 4.6)
    c.sphere(heap, hp, 13, 12, 15, 7, amb=0.18)                         # the heap itself: older, greyer bone and grit, darker than the bones on top
    for (x0, y0, x1, y1) in ((3, 16, 14, 11), (17, 10, 29, 16), (6, 12, 17, 15), (15, 16, 27, 12), (9, 17, 22, 17)):
        m = bone_mask(c, x0, y0, x1, y1, r=1.0, knob=1.7); bone_light(c, m, b)
    rib = np.zeros((h, w), bool)
    for (x, y) in curve_pts([(24, 13), (25, 9), (27, 7), (29, 8)]): rib |= c.ellipse(x + 0.5, y + 0.5, 0.75, 0.75)
    bone_light(c, rib, b)
    img = finish(c, (16, 17.5, 15, 2.6), steps={b: ([0.55], 2), hp: ([0.5], 1)}, min_patch=3)
    SK = [". o o . . . . . . . o o .", "o h H o o o o o o o H h o", ". o H b B B b b b b H o .", ". . o b B b b b b n o . .", ". . o b k k b b k k n o .",
          ". . o n k k n n k k N o .", ". . . o n n k k n N o . .", ". . . . o N k k N o . . .", ". . . . . o o o o . . . ."]
    a = img.load()
    for j, row in enumerate(SK):
        for i, ch in enumerate(row.split()):
            if ch != '.': a[9 + i, 1 + j] = tuple(PAL.col(*BONE[ch])) + (255,)
    return unchecker(img)


def urn():
    """A clay urn (loot): a round belly lit on the upper left, a narrow neck and a lip, a painted band of dark slip round its shoulder, a
    chip off the lip. Warmer and brighter than the sand, so it reads as something to break open."""
    w, h = 14, 18; c = Canvas(w, h, PAL, 91); cl = c.material('clay'); pt = c.material('fur_cream')
    belly = c.ellipse(7, 10.5, 5.6, 5.6); neck = c.rect(5, 3, 9, 7); lip = c.rrect(3, 1, 11, 4, 1); foot = c.rect(5, 14, 9, 16)
    c.sphere(belly | foot, cl, 5.5, 8.5, 7.5, 7.5, amb=0.2)
    c.cylinder(neck, cl, 4.5, 9.5, amb=0.25); c.cylinder(lip, cl, 2.5, 11.5, amb=0.3)
    c.add(c.rect(4, 4, 10, 5) & (c.m == cl), -0.25)                    # the shadow under the lip
    band = (c.ellipse(7, 10.5, 5.6, 5.6) & c.rect(0, 7, w, 9))
    c.fill(band & (c.m == cl), pt, 0.5)
    c.sphere(band, pt, 5.5, 8.5, 7.5, 7.5, amb=0.25)
    img = finish(c, (7, 16.0, 5.5, 1.5), steps={cl: ([0.36, 0.56, 0.78], 1), pt: ([0.5], 1)})
    a = img.load()
    for (x, y) in ((10, 1), (10, 2)):                                   # a chip off the lip
        if a[x, y][3]: a[x, y] = tuple(PAL.col('clay', 1)) + (255,)
    return unchecker(img)


# ---------------------------------------------------------------- graves
def grave0():
    """A headstone, rounded at the top, its face lit from the left and worn, a crack across one shoulder, settled a little into the ground
    with a low mound in front of it."""
    w, h = 16, 22; c = Canvas(w, h, PAL, 101); st = c.material('stone_warm'); md = c.material('barrens')
    stone = c.rrect(3, 3, 13, 19, 3)
    c.fill(stone, st, 0.62)
    c.add(c.rect(10, 3, 13, 19) & stone, -0.24)                         # its right side, in shade
    c.add(c.rect(3, 3, 13, 5) & stone, 0.14)                            # the rounded top, catching the light
    for (x, y) in ((5, 8), (6, 8), (7, 8), (8, 8), (9, 8), (5, 11), (6, 11), (7, 11), (8, 11)): c.step(x, y, st, 2)      # worn lines where words were
    for (x, y) in ((9, 4), (10, 5), (10, 6), (11, 7)): c.step(x, y, st, 1)                                                    # a crack across its shoulder
    mound = c.ellipse(8, 19.5, 6.5, 2.2) & ~stone
    c.fill(mound, md, 0.45); c.add(c.ellipse(7, 18.8, 4, 1.2) & mound, 0.2)
    return finish(c, (8, 19.5, 7.0, 1.8), steps={st: ([0.36, 0.56, 0.76], 1), md: ([0.5], 3)})


def grave1():
    """A grave marked with a weathered wooden cross, a little cairn of stones piled round its foot to keep it standing."""
    w, h = 16, 22; c = Canvas(w, h, PAL, 103); wd = c.material('bark_pale'); st = c.material('stone_warm')
    post = c.rect(7, 2, 10, 17); arm = c.rect(3, 6, 14, 9)
    c.cylinder(post, wd, 6.5, 10.5, amb=0.3); c.fill(arm, wd, 0.62); c.add(c.rect(3, 8, 14, 9), -0.2)
    c.cylinder(post & c.rect(0, 6, w, 9), wd, 6.5, 10.5, amb=0.3, base=0.04)
    for (cx, cy, rx, ry) in ((4.5, 18, 2.6, 2.0), (11.5, 18, 2.6, 2.0), (8, 17, 3.0, 2.2), (8, 19.5, 3.6, 1.6)):
        m = c.ellipse(cx, cy, rx, ry); c.sphere(m, st, cx - 1, cy - 1, rx + 1, ry + 1, amb=0.2)
    return finish(c, (8, 19.8, 7.0, 1.8), steps={wd: ([0.5], 2), st: ([0.42, 0.68], 2)})


def sword_grave():
    """A sword left standing where its owner fell: the blade driven into a low mound, steel lit down its left edge, a brass guard and pommel,
    a strip of faded cloth tied round the grip and stirring."""
    w, h = 14, 32; c = Canvas(w, h, PAL, 105); sl = c.material('steel'); br = c.material('brass'); cl = c.material('cloth_blue'); md = c.material('barrens')
    blade = c.poly([(6, 12), (9, 12), (9, 26), (7.5, 28), (6, 26)])
    c.fill(blade, sl, 0.55); c.add(c.rect(6, 12, 7, 28) & blade, 0.28); c.add(c.rect(8, 12, 9, 28) & blade, -0.18)
    guard = c.rect(2, 10, 12, 12); grip = c.rect(6, 4, 9, 10); pommel = c.ellipse(7.5, 3, 2.0, 1.8)
    c.cylinder(guard, br, 1.5, 12.5, amb=0.3); c.cylinder(grip, br, 5.5, 9.5, amb=0.25); c.add(grip, -0.2); c.sphere(pommel, br, 6.5, 2, 2.6, 2.6, amb=0.3)
    strip = c.poly([(9, 6), (11, 6), (13, 13), (12, 16), (11, 12), (9, 8)])
    c.fill(strip, cl, 0.55); c.add(c.poly([(11, 10), (13, 13), (12, 16), (11, 12)]), -0.18)
    mound = c.ellipse(7, 27.5, 6.0, 2.4) & ~blade
    c.fill(mound, md, 0.45); c.add(c.ellipse(6, 26.8, 3.6, 1.2) & mound, 0.2)
    return finish(c, (7, 28.5, 6.5, 1.8), steps={sl: ([0.45, 0.72], 2), br: ([0.45, 0.7], 2), cl: ([0.45], 2), md: ([0.5], 3)})


# ---------------------------------------------------------------- the zones' ruined pillars (16 x 38, two tiles of foot)
def pillar(ramp, cap, seed, broken=False, deco=None):
    """A ruined column: a square plinth, a round shaft lit from the left with two shallow flutes, a capital (or a broken top), chipped."""
    w, h = 16, 38; c = Canvas(w, h, PAL, seed); st = c.material(ramp)
    plinth = c.rect(1, h - 8, 15, h - 3); shaft_top = 9 if not broken else 13
    shaft = c.rect(4, shaft_top, 12, h - 8)
    c.cylinder(shaft, st, 3.5, 12.5, amb=0.22)
    for fx in (6, 9):                                                   # two shallow flutes
        for y in range(shaft_top + 1, h - 9):
            if c.m[y, fx] == st: c.l[y, fx] -= 0.14
    c.facets = None
    c.face(c.rect(1, h - 8, 15, h - 6), st, (-0.3, -0.9, 0.4), amb=0.2)          # the plinth's top
    c.face(c.rect(1, h - 6, 15, h - 3), st, (-0.2, 0.2, 1.0), amb=0.2)           # and its front
    c.add(c.rect(12, h - 8, 15, h - 3) & (c.m == st), -0.18)
    if not broken:
        if cap == 'block':
            c.face(c.rect(2, 4, 14, 7), st, (-0.3, -0.9, 0.4), amb=0.2); c.face(c.rect(2, 7, 14, 9), st, (-0.2, 0.2, 1.0), amb=0.2)
            c.add(c.rect(11, 4, 14, 9) & (c.m == st), -0.16)
        elif cap == 'lotus':                                            # a flared capital, wider at the top
            c.face(c.poly([(1, 3), (15, 3), (12, 9), (4, 9)]), st, (-0.2, 0.0, 1.0), amb=0.24); c.face(c.rect(1, 2, 15, 4), st, (-0.3, -0.9, 0.4), amb=0.2)
            c.add(c.poly([(10, 3), (15, 3), (12, 9), (10, 9)]) & (c.m == st), -0.18)
        elif cap == 'skull':                                            # a capital carved as a skull, facing out
            c.face(c.rect(3, 2, 13, 9), st, (-0.2, 0.0, 1.0), amb=0.24); c.add(c.rect(10, 2, 13, 9) & (c.m == st), -0.16)
    else:                                                               # the break: a jagged top
        c.clear(c.poly([(4, 12), (7, 15), (9, 13), (12, 16), (12, 12)]) & ~c.rect(0, 16, w, h))
        c.face(c.poly([(4, 13), (7, 15), (9, 13), (12, 15), (12, 14), (9, 12), (7, 14), (4, 12)]) & (c.m == st), st, (-0.3, -0.9, 0.4), amb=0.2)
    for (x, y) in ((13, h - 7), (14, h - 7), (14, h - 6)): c.clear(c.rect(x, y, x + 1, y + 1))      # a chip off the plinth's corner
    img = finish(c, (8, h - 2.5, 7.5, 1.8), steps={st: ([0.38, 0.58, 0.78], 1)})
    if deco: img = deco(img)
    return unchecker(img)


def pillar_steppe():
    """The barrow-folk's pillar: grey stone, a plain block capital, weathered, a lichen stain on its lit side."""
    def lichen(img):
        a = img.load(); y0 = 18
        for (x, y) in ((5, y0), (6, y0), (5, y0 + 1), (6, y0 + 1), (5, y0 + 2), (7, y0 + 5), (7, y0 + 6), (6, y0 + 6)):
            if a[x, y][3]: a[x, y] = tuple(PAL.col('reed', 3)) + (255,)
        return img
    return pillar('stone', 'block', 111, deco=lichen)


def pillar_desert():
    """The sun-temple's pillar: warm sandstone with a flared capital, sand drifted against its plinth."""
    def drift(img):
        a = img.load(); h = img.height; ds = PAL.ramp('desert')
        for x in range(0, 9):
            for y in range(h - 5 + (x // 3), h - 2):
                if 0 <= x < img.width and a[x, y][3] and y >= h - 5 + x // 3: a[x, y] = tuple(ds[5] if y == h - 5 + x // 3 else ds[4]) + (255,)
        return img
    return pillar('sandstone', 'lotus', 113, deco=drift)


def pillar_barrens():
    """The Ossuary's pillar: pale bone-grey stone, its capital carved as a skull looking out over the graves."""
    def face(img):
        a = img.load()
        for (x, y) in ((5, 4), (6, 4), (5, 5), (6, 5), (9, 4), (10, 4), (9, 5), (10, 5)): a[x, y] = tuple(PAL.col('ink', 1)) + (255,)
        for (x, y) in ((7, 6), (8, 6)): a[x, y] = tuple(PAL.col('ink', 2)) + (255,)
        for x in range(5, 11, 2): a[x, 8] = tuple(PAL.col('bark_pale', 1)) + (255,)
        return img
    return pillar('bark_pale', 'skull', 115, deco=face)


PIECES = {'rock_sand': rock_sand, 'rock_red': rock_red, 'bones': bones, 'skull': skull, 'bone_pile': bone_pile, 'urn': urn,
          'grave0': grave0, 'grave1': grave1, 'sword_grave': sword_grave, 'pillar_steppe': pillar_steppe, 'pillar_desert': pillar_desert, 'pillar_barrens': pillar_barrens}
PARTS = {}


def install(only=None):
    done = paint_props(PIECES, only)
    rows = report_all(done, PARTS)
    for gname, ramp in (('steppe', 'grass_steppe'), ('desert', 'desert'), ('barrens', 'barrens')):
        items = [(k, base_cell(k), im) for k, im in done]
        pairs_sheet(items, os.path.join(OUT, 'cmp_stones_%s_4x.png' % gname), scale=4, cols=5, bg=PAL.col(ramp, 4),
                    title='Drylands stones and bones on the %s, 4x: before (0.91) | after (0.92)' % gname)
    return rows


if __name__ == '__main__':
    install(sys.argv[1:] or None)
