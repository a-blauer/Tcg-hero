# 0.92.0: the Drylands' camps (world-3), redrawn to the art guide with the shared kit: each zone's tents and banners (the steppe riders'
# felt yurt, the dune raiders' striped tent, the bone-pickers' hide tent on its rib frame), the steppe's prayer flags, the dressing of the
# dig camps at the landmarks (a small tent, a campfire, stacked crates, a scaffold). The camp kit every region shares (campfire, brazier,
# palisade, cage, skull pole) is region 1's and is left alone here. Light from the top left, a 1 px outline in a dark step of each part's own
# colour, a soft contact shadow; fires drawn bright in their own sprite (the atlas's glow puts a light on them). Each keeps its atlas cell.
# Run from art_src:   python3 art92_world3_camp.py [names...]
import math, random
import numpy as np
from scipy import ndimage
from art92_world3_common import *


def fire(c, cx, base, hgt, wid, mat_fire, mat_ember=None):
    """A flame: a teardrop of fire, white-gold at its heart and red at its edges, its tip leaning a little with the draught."""
    m = np.zeros((c.h, c.w), bool)
    for k in range(hgt):
        f = k / max(1, hgt - 1); r = wid * (1 - f) ** 0.8 * (0.6 + 0.4 * math.sin(math.pi * min(1.0, f * 1.6)))
        x = cx + 0.8 * math.sin(f * 2.4); m |= c.ellipse(x, base - k, max(0.6, r), 0.8)
    yy, xx = np.mgrid[0:c.h, 0:c.w]
    hot = np.clip(1.0 - np.hypot((xx + 0.5 - cx) / (wid + 0.5), (yy + 0.5 - (base - hgt * 0.32)) / (hgt * 0.55)), 0, 1)
    c._put(m, mat_fire, 0.25 + 0.75 * hot)
    return m


# ---------------------------------------------------------------- tents
def tent_steppe():
    """A riders' yurt: a round wall of cream felt with a dark woven band under the eave, a domed roof of red felt with rope ribs running up
    to the smoke ring at its crown, and a painted wooden door. Lit from the left; the right of the wall and roof in shade."""
    w, h = 52, 42; c = Canvas(w, h, PAL, 201); felt = c.material('fur_cream'); roof = c.material('cloth_red'); band = c.material('cloth_navy')
    wd = c.material('wood'); crown = c.material('wood_dark'); rope = c.material('cloth_brown')
    foot = h - 3
    wall = c.rect(5, 22, 47, foot + 1)
    c.cylinder(wall, felt, 4, 48, amb=0.3)
    c.add(c.rect(5, foot - 1, 47, foot + 1) & wall, -0.14)
    c.cylinder(c.rect(5, 24, 47, 27), band, 4, 48, amb=0.3)
    dome = c.ellipse(26, 24, 24.5, 15) & c.rect(0, 0, w, 25)
    c.sphere(dome, roof, 19, 15, 26, 16, amb=0.2)
    c.add(c.rect(0, 22, w, 25) & dome, -0.2)                            # the eave, its underside in shade
    for k in (-2, 0, 2):                                                # rope ribs from the eave up to the crown, two pixels wide
        for (x, y) in curve_pts([(26 + k * 8, 23), (26 + k * 4.2, 15), (26 + k * 1.6, 11)]):
            for dx in (0, 1):
                if c.m[y, x + dx] == roof: c.m[y, x + dx] = rope; c.l[y, x + dx] = c.l[y, x + dx] - 0.05
    c.sphere(c.ellipse(26, 9.5, 5.5, 2.6), crown, 24, 8, 6, 3, amb=0.25)  # the smoke ring
    door = c.rect(21, 28, 31, foot + 1); c.fill(door, wd, 0.62); c.add(c.rect(26, 28, 31, foot + 1) & door, -0.22)
    img = finish(c, (26, foot + 0.5, 23, 3.0), steps={felt: ([0.5, 0.72], 2), roof: ([0.4, 0.66], 2), band: ([0.5], 1), wd: ([0.45, 0.65], 1), crown: ([0.5], 1), rope: ([0.5], 1)})
    return img


def tent_desert():
    """A dune raiders' tent: sun-bleached canvas pitched to a ridge, the front lit and the long side in shade, a broad orange band round its
    hem, the door flap tied back on a dark inside, two poles and the guy ropes pegged into the sand."""
    w, h = 44, 40; c = Canvas(w, h, PAL, 211); cv = c.material('cloth_white'); st = c.material('cloth_orange'); dk = c.material('ink'); pl = c.material('wood')
    foot = h - 3
    front = c.poly([(4, foot + 1), (17, 6), (30, foot + 1)])
    side = c.poly([(17, 6), (34, 9), (41, foot + 1), (30, foot + 1)])
    c.face(side, cv, (0.7, -0.3, 0.6), amb=0.22); c.face(front, cv, (-0.3, -0.2, 0.93), amb=0.22)
    for m, nrm in ((front, (-0.3, -0.2, 0.93)), (side, (0.7, -0.3, 0.6))):
        hem = m & c.rect(0, foot - 7, w, foot - 3); c.face(hem, st, nrm, amb=0.25)
    for (x, y) in line_pts(17, 6, 30, foot): c.m[y, x] = cv; c.l[y, x] = 0.42      # the seam where front meets side
    door = c.poly([(12, foot + 1), (17, 17), (22, foot + 1)]); c.fill(door, dk, 0.4)
    flap = c.poly([(17, 17), (22, foot + 1), (25, foot - 4), (20, 18)]); c.face(flap, cv, (0.2, -0.2, 0.95), amb=0.3)
    c.face(flap & c.rect(0, foot - 7, w, foot - 3), st, (0.2, -0.2, 0.95), amb=0.3)
    for (x0, y0, x1, y1) in ((17, 2, 17, 7), (34, 6, 34, 10)):            # pole tips through the ridge
        for (x, y) in line_pts(x0, y0, x1, y1): c.m[y, x] = pl; c.l[y, x] = 0.6
    img = finish(c, (22, foot + 0.5, 19, 2.8), steps={cv: ([0.45, 0.7], 2), st: ([0.5], 2), pl: ([0.5], 2)})
    a = img.load(); rope = PAL.col('straw', 1)
    for (x0, y0, x1, y1) in ((4, foot - 1, 1, foot + 1), (41, foot, 43, foot + 1)):
        for (x, y) in line_pts(x0, y0, x1, y1):
            if 0 <= x < w and 0 <= y < h and not a[x, y][3] or (0 <= x < w and 0 <= y < h and a[x, y][3] < 255): a[x, y] = tuple(rope) + (255,)
    return unchecker(img)


def tent_barrens():
    """The bone-pickers' tent: hides of every shade stitched together and stretched over a frame of great curved ribs, the rib tips standing
    up out of the roof; a low dark way in, the flap held open with a bone. Lit from the left."""
    w, h = 44, 40; c = Canvas(w, h, PAL, 221); hd = c.material('leather'); pt = c.material('cloth_brown'); bn = c.material('fur_cream'); dk = c.material('ink')
    foot = h - 3
    body = c.ellipse(22, foot + 3, 19.5, 27) & c.rect(0, 0, w, foot + 1)
    c.sphere(body, hd, 15, 18, 24, 26, amb=0.2)
    for (x0, y0, x1, y1) in ((8, 20, 17, 30), (24, 12, 33, 22), (12, 9, 20, 16)):     # patches of a different hide, stitched on
        m = c.rect(x0, y0, x1, y1) & body; c.sphere(m, pt, 15, 18, 24, 26, amb=0.22)
    door = c.ellipse(22, foot + 1, 5.5, 10) & c.rect(0, 0, w, foot + 1); c.fill(door, dk, 0.4)
    for k, ox in enumerate((-15, -7, 7, 15)):                           # the ribs over it: each pair crosses over the crown like the poles of a frame
        x0 = 22 + ox; tip = 22 - (4 if ox > 0 else -4) * (1 if abs(ox) > 10 else 0.5)
        pts = curve_pts([(x0 + (1 if ox < 0 else -1) * 2, foot), (x0, foot - 14), (22 + ox * 0.45, 8), (tip, 3)])
        rib = np.zeros((h, w), bool)
        for (x, y) in pts: rib |= c.ellipse(x + 0.5, y + 0.5, 1.25, 1.25)      # great ribs: three pixels across, so each reads as one clean bone
        c.fill(rib, bn, 0.72 if ox < 0 else 0.55)                       # each rib one tone: the left pair in the light, the right pair a step back
    img = finish(c, (22, foot + 0.5, 19, 2.8), steps={hd: ([0.45], 1), pt: ([0.45], 2), bn: ([0.62], 2)}, min_patch=3)
    return img


# ---------------------------------------------------------------- banners (18 x 42): a pole, a cross-bar, the zone's cloth
def banner(cloth, emblem, tip, seed, tail='swallow', tuft=None):
    w, h = 18, 42; c = Canvas(w, h, PAL, seed); pl = c.material('wood_dark'); cl = c.material(cloth); em = c.material(emblem[0]) if emblem else None
    foot = h - 3
    pole = c.rect(2, 3, 5, foot + 1); c.cylinder(pole, pl, 1.5, 5.5, amb=0.28)
    bar = c.rect(2, 6, 17, 8); c.fill(bar, pl, 0.5)
    if tail == 'swallow': flag = c.poly([(5, 8), (16, 8), (16, 31), (10.5, 26), (5, 31)])
    elif tail == 'tatter': flag = c.poly([(5, 8), (16, 8), (16, 27), (14, 30), (13, 26), (11, 31), (9, 27), (7, 30), (5, 26)])
    else: flag = c.poly([(5, 8), (16, 8), (16, 30), (5, 30)])
    c.fill(flag, cl, 0.62)
    c.add(c.rect(13, 8, 17, 32) & flag, -0.22)                          # the fold on its right, in shade
    c.add(c.rect(5, 8, 17, 10) & flag, -0.12)                           # under the bar
    if emblem: emblem[1](c, em)
    if tuft: tuft(c)
    img = finish(c, (4, foot + 0.5, 4.5, 1.4), steps={pl: ([0.5], 2), cl: ([0.45, 0.7], 1)} | ({em: ([0.55], 2)} if em is not None else {}))
    a = img.load()
    for (x, y, col) in tip: a[x, y] = tuple(PAL.col(*col)) + (255,)
    return unchecker(img)


def banner_steppe():
    """The riders' standard: red cloth with a white lozenge on it, a brass point on its pole."""
    def horn(c, em):
        c.fill(c.poly([(10.5, 12), (14, 16.5), (10.5, 21), (7, 16.5)]), em, 0.7); c.add(c.poly([(10.5, 12), (14, 16.5), (10.5, 21)]), -0.25)
    def tuft(c):
        hr = c.material('hair_black')
        for (x0, y0, x1, y1) in ((3, 3, 2, 12), (4, 3, 4, 13), (3, 3, 3, 14)):
            for (x, y) in line_pts(x0, y0, x1, y1): c.m[y, x] = hr; c.l[y, x] = 0.5
    return banner('cloth_red', ('cloth_white', horn), [(3, 0, ('brass', 4)), (3, 1, ('brass', 3)), (3, 2, ('brass', 2))], 231, 'swallow')


def banner_desert():
    """The dune raiders' banner: orange cloth with a golden sun on it, a brass spear-point on the pole."""
    def sun(c, em):
        c.sphere(c.ellipse(10.5, 16.5, 4.2, 4.2), em, 9.0, 15.0, 5, 5, amb=0.45)
    return banner('cloth_orange', ('gold', sun), [(3, 0, ('brass', 4)), (3, 1, ('brass', 3)), (3, 2, ('brass', 2))], 233, 'swallow')


def banner_barrens():
    """The pickers' banner: a black rag, torn at the foot, a bone-white skull daubed on it, a skull tied at the top of the pole."""
    def skullmark(c, em):
        c.fill(c.ellipse(10.5, 15, 3.2, 2.8) | c.rect(9, 16, 13, 20), em, 0.62)
        for (x, y) in ((9, 15), (12, 15), (10, 18), (11, 18)): c.m[y, x] = c.material('cloth_black'); c.l[y, x] = 0.2
    return banner('cloth_black', ('fur_cream', skullmark), [(2, 1, ('fur_cream', 3)), (3, 1, ('fur_cream', 3)), (4, 1, ('fur_cream', 2)), (2, 2, ('fur_cream', 2)), (4, 2, ('fur_cream', 1)), (3, 2, ('ink', 1))], 235, 'tatter')


def prayer_flags():
    """The steppe's prayer flags: two weathered posts and a rope sagging between them, hung with flags of five colours, each outlined in its
    own dark step, lit on its upper left, sewn over the rope and frayed at the hem. Nothing floats: every flag hangs from the rope."""
    w, h = 76, 44; c = Canvas(w, h, PAL, 241); pl = c.material('wood')
    foot = h - 3
    for x0 in (3, 70):
        c.cylinder(c.rect(x0, 6, x0 + 3, foot + 1), pl, x0 - 0.5, x0 + 3.5, amb=0.28)
    img = finish(c, None, steps={pl: ([0.5], 2)})
    a = img.load(); rope = PAL.col('straw', 1)
    pts = []
    for x in range(5, 71):
        t = (x - 5) / 65.0; y = int(round(7 + 8 * 4 * t * (1 - t))); pts.append((x, y))
    path = pixel_perfect(pts); ry = dict(path)
    for (x, y) in path: a[x, y] = tuple(rope) + (255,)
    cols = ['cloth_red', 'cloth_yellow', 'cloth_green', 'cloth_blue', 'cloth_white']
    fw, fh = 6, 8
    for k, x0 in enumerate(range(8, 64, 8)):
        y0 = max(ry.get(x0 + i, 10) for i in range(fw)) + 1; ramp = cols[k % 5]; flut = k % 2
        for j in range(fh):
            for i in range(fw):
                if j == fh - 1 and (i + flut) % 3 == 0: continue        # the hem, frayed by the wind
                edge = i == 0 or i == fw - 1 or j == fh - 1 or (j == fh - 2 and (i + flut) % 3 == 0)
                s = 0 if edge else (3 if (i <= 2 and j <= 3) else 2)
                if ramp == 'cloth_white' and edge: s = 1
                a[x0 + i, y0 + j] = tuple(PAL.col(ramp, s)) + (255,)
        for i in range(fw):                                              # sewn over the rope
            for y in range(ry.get(x0 + i, y0 - 1), y0): a[x0 + i, y] = tuple(PAL.col(ramp, 1)) + (255,)
    img = contact_shadow(img, 4.5, foot + 0.5, 3.5, 1.2, pal=PAL); img = contact_shadow(img, 71.5, foot + 0.5, 3.5, 1.2, pal=PAL)
    return unchecker(img)


def d_tent():
    """A small canvas tent at a dig: a ridge tent seen from the front, its flap open on the dark, a pole tip at the peak."""
    w, h = 34, 28; c = Canvas(w, h, PAL, 251); cv = c.material('cloth_white'); dk = c.material('ink'); pl = c.material('wood')
    foot = h - 3
    front = c.poly([(3, foot + 1), (14, 5), (25, foot + 1)]); side = c.poly([(14, 5), (25, 8), (31, foot + 1), (25, foot + 1)])
    c.face(side, cv, (0.7, -0.3, 0.6), amb=0.22); c.face(front, cv, (-0.3, -0.2, 0.93), amb=0.22)
    c.fill(c.poly([(10, foot + 1), (14, 13), (18, foot + 1)]), dk, 0.4)
    for (x, y) in line_pts(14, 1, 14, 6): c.m[y, x] = pl; c.l[y, x] = 0.6
    return finish(c, (17, foot + 0.5, 15, 2.4), steps={cv: ([0.45, 0.7], 2), pl: ([0.5], 2)})


def d_campfire():
    """A small campfire: a ring of stones, two logs crossed, and a lively flame, bright in its own right (it gives off light)."""
    w, h = 18, 14; c = Canvas(w, h, PAL, 261); st = c.material('stone'); lg = c.material('wood_dark'); fr = c.material('fire')
    foot = h - 3
    for (cx, cy) in ((3, 10), (6, 11.5), (11, 11.5), (14.5, 10), (5, 8.5), (12.5, 8.5)):
        m = c.ellipse(cx, cy, 2.0, 1.4); c.sphere(m, st, cx - 0.8, cy - 0.8, 2.4, 1.8, amb=0.25)
    for (x0, y0, x1, y1) in ((5, 10, 12, 8), (5, 8, 12, 10)):
        m = np.zeros((h, w), bool)
        for (x, y) in line_pts(x0, y0, x1, y1): m |= c.ellipse(x + 0.5, y + 0.5, 0.9, 0.9)
        c.cylinder(m, lg, 4, 13, amb=0.3)
    fire(c, 8.5, 8.5, 8, 2.6, fr)
    return finish(c, (9, foot + 0.6, 8, 1.6), steps={st: ([0.5], 2), lg: ([0.5], 1), fr: ([0.4, 0.62, 0.84], 2)})


def d_crates():
    """Crates stacked at a dig: a big one and a smaller one on it, set back, boards lit on their tops and fronts, a darker band of slats."""
    w, h = 26, 22; c = Canvas(w, h, PAL, 271); wd = c.material('wood')
    foot = h - 3
    def crate(x0, y0, x1, y1, d):
        c.face(c.rect(x0, y0 + d, x1, y1), wd, (-0.15, 0.1, 1.0), amb=0.22)
        c.face(c.poly([(x0, y0 + d), (x0 + d, y0), (x1 + d, y0), (x1, y0 + d)]), wd, (-0.3, -0.9, 0.4), amb=0.22)
        c.face(c.poly([(x1, y0 + d), (x1 + d, y0), (x1 + d, y1 - d), (x1, y1)]), wd, (0.95, 0.0, 0.3), amb=0.22)
        for y in range(y0 + d + 1, y1 - 1, 3): c.add(c.rect(x0 + 1, y, x1 - 1, y + 1), -0.16)        # the slats
        c.add(c.rect(x0 + 1, y0 + d, x0 + 2, y1), 0.12)
    crate(2, 6, 16, foot, 3)
    crate(12, 1, 22, 9, 2)
    return finish(c, (13, foot + 0.5, 12, 2.0), steps={wd: ([0.38, 0.56, 0.76], 1)})


def d_scaffold():
    """A dig's scaffold: two posts with cross-braces, a plank platform near the top, and a ladder leaning on its front."""
    w, h = 30, 40; c = Canvas(w, h, PAL, 281); wd = c.material('wood_light'); dk = c.material('wood')
    foot = h - 3
    for x0 in (4, 24):
        c.cylinder(c.rect(x0, 6, x0 + 3, foot + 1), dk, x0 - 0.5, x0 + 3.5, amb=0.28)
    for (x0, y0, x1, y1) in ((6, 12, 24, 30), (6, 30, 24, 12)):        # the cross-braces
        m = np.zeros((h, w), bool)
        for (x, y) in line_pts(x0, y0, x1, y1): m |= c.rect(x, y, x + 2, y + 1)
        c.fill(m, dk, 0.45)
    plat = c.rect(2, 8, 29, 12); c.face(plat & c.rect(0, 8, w, 10), wd, (-0.3, -0.9, 0.4), amb=0.25); c.face(plat & c.rect(0, 10, w, 12), wd, (-0.1, 0.2, 1.0), amb=0.2)
    for x in range(8, 28, 6): c.step(x, 9, wd, 1)
    for x0 in (12, 17):
        c.fill(c.rect(x0, 12, x0 + 1, foot + 1), wd, 0.6)
    for y in range(15, foot, 4): c.fill(c.rect(12, y, 18, y + 1), wd, 0.55)
    return finish(c, (15, foot + 0.5, 13, 2.0), steps={wd: ([0.45, 0.7], 2), dk: ([0.45], 1)})


PIECES = {'tent_steppe': tent_steppe, 'tent_desert': tent_desert, 'tent_barrens': tent_barrens, 'banner_steppe': banner_steppe, 'banner_desert': banner_desert,
          'banner_barrens': banner_barrens, 'prayer_flags': prayer_flags, 'd_tent': d_tent, 'd_campfire': d_campfire, 'd_crates': d_crates, 'd_scaffold': d_scaffold}
# 0.92.0: the shared camp kit (brazier, campfire, spikes, cage; skull_pole in the stones) is region 1's: not painted here, so a re-run cannot overwrite it
PARTS = {'prayer_flags': 1}


def install(only=None):
    done = paint_props(PIECES, only)
    rows = report_all(done, PARTS)
    for gname, ramp in (('steppe', 'grass_steppe'), ('desert', 'desert'), ('barrens', 'barrens')):
        items = [(k, base_cell(k), im) for k, im in done]
        if items: pairs_sheet(items, os.path.join(OUT, 'cmp_camp_%s_4x.png' % gname), scale=4, cols=4, bg=PAL.col(ramp, 4),
                              title='Drylands camps on the %s, 4x: before (0.91) | after (0.92)' % gname)
    return rows


if __name__ == '__main__':
    install(sys.argv[1:] or None)
