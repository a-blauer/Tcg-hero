# 0.92.0: the camps and farmsteads of region 1 (world1): each zone's tent and banner (Greenmeadow's goblins pitch patched canvas, Thornwood's
# stitch hides over bent poles, Emberleaf's strawmen thatch round huts), the scarecrow and the training dummy, the lantern post, and the camp
# kit every camp in the region is built from: the campfire, the torch, the brazier, the palisade of stakes, the cage and the skull pole.
# Each keeps its cell. Things that give off light are drawn bright in their own sprite (fire steps 3-5, a lantern's glass in light_warm) and
# get their light from the game (Lighting.kind_for / the atlas "light" field). Run from art_src:  python3 art92_world1_camp.py [names...]
from art92_world1_common import *

def pole(c, mat, x0, x1, top, bottom, amb=0.25):
    m = c.rect(x0, top, x1, bottom); c.cylinder(m, mat, x0, x1, amb=amb); return m

def rope(c, mat, pts, light=0.55):
    for (x, y) in pts:
        if 0 <= x < c.w and 0 <= y < c.h: c.m[y, x] = mat; c.l[y, x] = light

def flame(c, fire, cx, base, height, width, seed=0):
    """A flame: a teardrop of fire, white-gold at its heart and orange at its edges, with a lick or two off to the side."""
    yy, xx = np.mgrid[0:c.h, 0:c.w]; X = xx + 0.5; Y = yy + 0.5
    t = np.clip((base - Y) / height, 0, 1)
    half = width * (np.sin(np.pi * np.clip(t * 0.85 + 0.08, 0, 1)) ** 0.8) * (1 - t * 0.55)
    sway = 0.9 * np.sin(t * 5.0 + seed)
    m = (np.abs(X - cx - sway * t) <= half) & (Y <= base) & (Y >= base - height)
    core = np.clip(1.0 - np.abs(X - cx - sway * t) / np.maximum(half, 0.5), 0, 1) * (1.0 - t * 0.6)
    c._put(m, fire, 0.35 + 0.65 * core)
    return m

# ---------------------------------------------------------------- tents
def tent_meadow(seed=111):
    """Greenmeadow's goblins: an A-frame tent of patched green canvas over a ridge pole, its front flap tied back on a dark inside, guy ropes
    to pegs, and a patch of other cloth sewn over a tear."""
    w, h = 44, 40; c = Canvas(w, h, PAL, seed); cv = c.material('cloth_green'); pt = c.material('cloth_yellow'); wd = c.material('wood'); dk = c.material('ink')
    left = [(4, 35), (22, 5), (22, 35)]; right = [(22, 5), (40, 35), (22, 35)]
    c.face(c.poly(left), cv, (-0.6, -0.5, 0.6), amb=0.25); c.face(c.poly(right), cv, (0.7, -0.3, 0.6), amb=0.25)
    door = c.poly([(16, 35), (22, 14), (28, 35)]); c.fill(door, dk, 0.4)
    flapL = c.poly([(14, 35), (21, 16), (17, 35)]); c.face(flapL, cv, (-0.2, -0.2, 1.0), amb=0.3)
    flapR = c.poly([(27, 35), (23, 16), (30, 35)]); c.face(flapR, cv, (0.4, -0.2, 1.0), amb=0.3)
    for (x0, y0, x1, y1) in ((22, 6, 9, 34), (22, 6, 35, 34)):              # the canvas sags between the poles: a fold down each side
        for (px, py) in line_pts(x0, y0, x1, y1):
            if c.m[py, px] == cv: c.l[py, px] -= 0.16
    for (x0, y0, x1, y1) in ((8, 27, 12, 27), (32, 28, 36, 28)):            # a seam across each side
        for (px, py) in line_pts(x0, y0, x1, y1):
            if c.m[py, px] == cv: c.l[py, px] -= 0.2
    patch = c.poly([(29, 18), (33, 18), (34, 23), (30, 23)]); c.face(patch, pt, (0.6, -0.3, 0.7), amb=0.3)
    pole(c, wd, 21, 23, 2, 6)
    rope(c, c.material('straw'), line_pts(4, 35, 1, 37) + line_pts(40, 35, 42, 37), 0.6)
    return finish(c, (22, 36.5, 20, 2.6), steps={cv: ([0.34, 0.52, 1.1], 1), pt: ([0.5, 0.75], 2)})

def tent_forest(seed=112):
    """Thornwood's warren folk: a round hut of stitched hides over bent poles, the poles crossing out of its smoke hole, a doorway hung with
    a hide, and a ring of stones round its foot."""
    w, h = 44, 40; c = Canvas(w, h, PAL, seed); hd = c.material('leather'); wd = c.material('wood_dark'); dk = c.material('ink'); st = c.material('stone')
    dome = c.ellipse(22, 26, 18, 18) & c.rect(0, 0, w, 35)
    c.sphere(dome, hd, 17, 17, 20, 18, amb=0.25)
    h2 = c.material('cloth_brown')                                         # hides of two kinds, sewn in panels
    yy0, xx0 = np.mgrid[0:h, 0:w]
    panel = dome & (((xx0 >= 16) & (xx0 < 22) & (yy0 > 14)) | ((xx0 >= 28) & (xx0 < 34) & (yy0 < 26)))
    c.m[panel] = h2
    yy, xx = np.mgrid[0:h, 0:w]
    for k, x0 in enumerate((10, 16, 22, 28, 34)):                         # seams where the hides are sewn, following the dome down
        for y in range(10, 35):
            x = int(round(22 + (x0 - 22) * math.sqrt(max(0.0, 1 - ((y - 26) / 18.5) ** 2)) * (1.0 if y > 26 else 1.0)))
            if c.m[y, x] in (hd, h2): c.l[y, x] = min(c.l[y, x], 0.18)
    for (x0, y0, x1, y1) in ((19, 9, 15, 2), (25, 9, 29, 2), (22, 9, 22, 1)):      # the poles crossing out of the smoke hole
        for (px, py) in line_pts(x0, y0, x1, y1): c.m[py, px] = wd; c.l[py, px] = 0.55
    door = c.rrect(17, 22, 27, 35, 2); c.fill(door, dk, 0.4)
    flap = c.poly([(17, 22), (22, 21), (22, 30), (18, 33), (17, 35)]); c.face(flap, hd, (-0.3, -0.1, 1.0), amb=0.2)
    for (x, y, r) in ((6, 34.5, 2.2), (11, 36, 2.0), (31, 36, 2.0), (37, 34.5, 2.4)):
        m = c.ellipse(x, y, r, r * 0.7) & (c.m < 0); c.sphere(m, st, x - 0.7, y - 0.7, r + 0.5, r, amb=0.3)
    for (x, y) in ((17, 22), (18, 21), (19, 21), (20, 21), (21, 21), (22, 21), (23, 21), (24, 21), (25, 21), (26, 22)): c.m[y, x] = c.material('fur_cream') if False else c.m[y, x]
    return finish(c, (22, 36.0, 20, 2.6), steps={hd: ([0.36, 0.56, 0.78], 1), h2: ([0.36, 0.56, 0.78], 1), wd: ([0.5, 0.7], 2)})

def tent_autumn(seed=113):
    """The strawmen of Emberleaf: a round hut of wattle and daub under a tall cone of thatch, its eaves shaggy, a plank door ajar, and a
    sheaf of corn leaning by the door."""
    w, h = 44, 40; c = Canvas(w, h, PAL, seed); th = c.material('straw'); wl = c.material('wood_light'); wd = c.material('wood'); dk = c.material('ink')
    wall = c.rect(9, 22, 35, 36); c.cylinder(wall, wl, 8, 36, amb=0.3)
    door = c.rrect(18, 24, 26, 36, 2); c.fill(door, dk, 0.4)
    leaf = c.poly([(18, 24), (21, 24), (21, 36), (18, 36)]); c.face(leaf, wd, (-0.3, 0.0, 1.0), amb=0.3)
    yy, xx = np.mgrid[0:h, 0:w]; X = xx + 0.5; Y = yy + 0.5
    eave = 24.0 + 1.2 * np.sin(X * 1.3) + 0.8 * np.sin(X * 0.55 + 1)
    roof = (np.abs(X - 22) <= (Y - 2.0) * 0.78) & (Y <= eave) & (Y >= 2)
    nx = np.clip((X - 22) / np.maximum(0.5, (Y - 2.0) * 0.78), -1, 1)
    c._put(roof, th, 0.25 + 0.75 * np.clip(-0.55 * nx + 0.5, 0, 1) * (0.75 + 0.25 * (Y / 24.0)))
    for (y0, x0, x1) in ((9, 15, 29), (15, 11, 33), (20, 8, 36)):          # the courses of thatch: a shadow under each
        for x in range(x0, x1):
            if c.m[y0, x] == th: c.l[y0, x] -= 0.22
    for (x, y) in ((22, 1), (22, 2), (21, 2), (23, 2)): c.m[y, x] = wd; c.l[y, x] = 0.55
    sheaf = c.poly([(28, 36), (29, 27), (31, 26), (32, 27), (32, 36)]); c.face(sheaf, th, (-0.4, -0.3, 0.8), amb=0.35)
    for y in (30, 31): c.m[y, 29] = wd; c.m[y, 30] = wd; c.m[y, 31] = wd; c.l[y, 29:32] = 0.4
    return finish(c, (22, 36.5, 19, 2.6), steps={th: ([0.36, 0.58, 0.82], 1), wl: ([0.42, 0.68], 2)})

# ---------------------------------------------------------------- banners
def banner(seed, cloth, mark, sign):
    """A camp's banner: a pole with a finial, a crossbar, and a swallow-tailed cloth hanging from it, folded once down its length, with the
    zone's plain sign on it (a disc, a chevron, a diamond: shapes, never letters or runes)."""
    w, h = 18, 42; c = Canvas(w, h, PAL, seed); wd = c.material('wood'); cl = c.material(cloth); mk = c.material(mark); br = c.material('brass')
    pole(c, wd, 3, 5, 3, 40)
    for (x, y) in ((3, 2), (4, 2), (3, 1), (4, 1)): c.m[y, x] = br; c.l[y, x] = 0.7
    bar = c.rect(3, 5, 16, 7); c.face(bar, wd, (0, -1, 0.4), amb=0.3)
    cloth_m = c.poly([(6, 7), (15, 7), (15, 29), (13, 26), (10.5, 30), (8, 26), (6, 29)])
    yy, xx = np.mgrid[0:h, 0:w]; fold = 0.18 * np.cos((xx + 0.5 - 6) / 9.0 * math.pi * 1.4)
    c._put(cloth_m, cl, 0.55 + fold - 0.12 * ((yy - 7) / 22.0))
    sm = {'disc': c.ellipse(10.5, 15.5, 2.6, 2.6), 'chevron': c.poly([(7.5, 14), (10.5, 17), (13.5, 14), (13.5, 16.5), (10.5, 19.5), (7.5, 16.5)]),
          'diamond': c.poly([(10.5, 11.5), (13.5, 15.5), (10.5, 19.5), (7.5, 15.5)]),
          'pine': c.poly([(10.5, 10.5), (13.5, 16), (12, 16), (14, 19.5), (7, 19.5), (9, 16), (7.5, 16)])}[sign]
    c._put(sm & cloth_m, mk, 0.62 + fold * 0.5)
    for (x, y) in ((6, 8), (15, 8)): c.l[y, x] -= 0.1
    return finish(c, (5, 40.0, 4.5, 1.4), steps={cl: ([0.40, 0.62], 2), mk: ([0.5, 0.72], 2)})

def banner_meadow(): return banner(121, 'cloth_green', 'cloth_yellow', 'disc')
def banner_forest(): return banner(122, 'cloth_teal', 'cloth_white', 'pine')
def banner_autumn(): return banner(123, 'cloth_red', 'cloth_yellow', 'diamond')

# ---------------------------------------------------------------- the farm: scarecrow and dummy
def scarecrow_post(seed=131):
    """A scarecrow: a post and a crossbar dressed in a patched shirt, straw bursting from the cuffs and the waist, a sack head with a stitched
    smile under a broad straw hat."""
    w, h = 32, 50; c = Canvas(w, h, PAL, seed); wd = c.material('wood'); sk = c.material('cloth_brown'); sh = c.material('cloth_purple')
    st = c.material('straw'); pa = c.material('cloth_yellow'); dk = c.material('ink')
    pole(c, wd, 15, 18, 24, 48); c.face(c.rect(3, 19, 29, 21), wd, (0, -1, 0.4), amb=0.3)
    shirt = c.poly([(10, 18), (22, 18), (24, 22), (22, 33), (10, 33), (8, 22)])
    c.cylinder(shirt, sh, 8, 24, amb=0.25)
    for side in (-1, 1):                                                   # sleeves along the crossbar
        x0, x1 = (4, 10) if side < 0 else (22, 28)
        sl = c.rect(x0, 18, x1, 22); c.face(sl, sh, (-0.2 * side, -0.6, 0.6), amb=0.3)
    patch = c.rect(17, 25, 21, 29); c.face(patch, pa, (0.2, -0.2, 1.0), amb=0.35)
    for (x0, y0, x1, y1) in ((1, 18, 4, 19), (1, 21, 4, 22), (28, 18, 31, 19), (28, 21, 31, 22), (11, 33, 13, 36), (15, 33, 16, 37), (19, 33, 21, 36)):
        for (px, py) in line_pts(x0, y0, x1, y1): c.m[py, px] = st; c.l[py, px] = 0.7
    head = c.ellipse(16, 13, 5, 4.6); c.sphere(head, sk, 14.5, 11.5, 6, 5.5, amb=0.3)
    for (x, y) in ((14, 13), (18, 13)): c.put(x, y, ('ink', 1))
    for (x, y) in ((14, 15), (15, 16), (16, 16), (17, 16), (18, 15)): c.put(x, y, ('cloth_brown', 0))
    brim = c.ellipse(16, 9, 9, 2.2); c.face(brim, st, (-0.2, -0.9, 0.4), amb=0.35)
    crown = c.poly([(12, 9), (13, 3), (19, 3), (20, 9)]); c.face(crown, st, (-0.4, -0.3, 0.8), amb=0.3)
    band = c.rect(12, 7, 21, 8); c.fill(band & crown, c.material('cloth_red'), 0.5)
    return finish(c, (16, 47.5, 7, 2.0), steps={sh: ([0.40, 0.62, 0.84], 1), st: ([0.40, 0.66, 0.88], 1), sk: ([0.45, 0.70], 2)})

def dummy(seed=132):
    """A training dummy: a burlap sack stuffed with straw, tied round the middle, on a post with a crossbar for arms and a sack head; a red
    target sewn on its chest."""
    w, h = 20, 30; c = Canvas(w, h, PAL, seed); wd = c.material('wood'); bl = c.material('cloth_brown'); rp = c.material('straw'); tg = c.material('cloth_red')
    pole(c, wd, 9, 11, 18, 28); c.face(c.rect(2, 11, 18, 13), wd, (0, -1, 0.4), amb=0.3)
    body = c.rrect(5, 10, 15, 22, 3); c.cylinder(body, bl, 5, 15, amb=0.28)
    for x in range(5, 15): c.m[16, x] = rp; c.l[16, x] = 0.6
    head = c.ellipse(10, 6.5, 3.6, 3.4); c.sphere(head, bl, 9, 5.5, 4.2, 4, amb=0.3)
    for x in range(8, 13): c.m[9, x] = rp; c.l[9, x] = 0.55
    tgt = c.ellipse(10, 13, 2.2, 1.8); c.fill(tgt, tg, 0.62); c.step(10, 13, tg, 1)
    for (x, y) in ((3, 10), (2, 11), (17, 10), (18, 11)): c.m[y, x] = rp; c.l[y, x] = 0.75
    return finish(c, (10, 27.5, 5, 1.6), steps={bl: ([0.42, 0.66], 2)})

# ---------------------------------------------------------------- lights
def lantern_post(seed=141):
    """A lantern post: a squared timber post on a stone footing, an iron bracket at its head and a lantern hung from it, its glass lit warm."""
    w, h = 14, 38; c = Canvas(w, h, PAL, seed); wd = c.material('wood_dark'); fe = c.material('iron'); gl = c.material('light_warm'); st = c.material('stone')
    pole(c, wd, 3, 6, 3, 35)
    foot = c.rrect(1, 32, 8, 36, 1); c.face(foot, st, (-0.2, -0.4, 0.8), amb=0.15)
    arm = c.rect(5, 3, 11, 5); c.face(arm, fe, (0, -1, 0.4), amb=0.3)
    for y in range(5, 7): c.m[y, 9] = fe; c.l[y, 9] = 0.5
    cage = c.rrect(7, 7, 12, 14, 1); c.face(cage, fe, (0.2, 0.0, 1.0), amb=0.3)
    glass = c.rect(8, 8, 11, 13); c.fill(glass, gl, 0.6)
    for (x, y) in ((8, 9), (8, 10)): c.put(x, y, ('light_warm', 2))
    for x in range(7, 12): c.m[14, x] = fe; c.l[14, x] = 0.35
    return finish(c, (5, 35.5, 4.5, 1.4), steps={wd: ([0.42, 0.66], 1), fe: ([0.4, 0.62], 1), st: ([0.55, 0.85], 1)})

def campfire(seed=142):
    """A campfire: a ring of stones round crossed logs, the fire standing up out of them white-gold at its heart."""
    w, h = 22, 22; c = Canvas(w, h, PAL, seed); st = c.material('stone'); lg = c.material('bark'); fi = c.material('fire'); em = c.material('ember')
    for (x, y, r) in ((4, 16, 2.4), (8, 18.5, 2.5), (13, 18.8, 2.5), (17.5, 16.5, 2.4), (16, 13.6, 2.0), (6, 13.5, 2.0)):
        m = c.ellipse(x, y, r, r * 0.75); c.sphere(m, st, x - 0.8, y - 0.8, r + 0.6, r, amb=0.3)
    bed = c.ellipse(11, 15.5, 6, 2.6) & (c.m < 0); c.fill(bed, em, 0.55)
    for (x0, y0, x1, y1) in ((5, 17, 16, 12), (6, 12, 17, 17)):
        for (px, py) in line_pts(x0, y0, x1, y1):
            for dy in (0, 1): c.m[py + dy, px] = lg; c.l[py + dy, px] = 0.55 if dy == 0 else 0.3
    flame(c, fi, 11, 15.5, 13, 4.2, seed=1.0)
    flame(c, fi, 8.5, 15.0, 7, 2.0, seed=2.0); flame(c, fi, 14, 15.0, 8, 2.2, seed=0.5)
    return finish(c, (11, 18.5, 9.5, 2.2), steps={st: ([0.40, 0.66], 2), fi: ([0.48, 0.66, 0.82], 2), em: ([0.5], 2)})

def torch(seed=143):
    """A torch stuck in the ground: a stick, a head of pitch-soaked rag bound round it, and the flame."""
    w, h = 10, 22; c = Canvas(w, h, PAL, seed); wd = c.material('wood'); rg = c.material('leather'); fi = c.material('fire')
    pole(c, wd, 4, 6, 9, 20)
    head = c.rrect(3, 7, 7, 11, 1); c.cylinder(head, rg, 3, 7, amb=0.3)
    for x in range(3, 7): c.m[9, x] = rg; c.l[9, x] = 0.25
    flame(c, fi, 5, 7.5, 7.5, 2.4, seed=1.5)
    return finish(c, (5, 20.0, 2.6, 1.0), steps={fi: ([0.48, 0.66, 0.82], 2), rg: ([0.45], 1)})

def brazier(seed=144):
    """A brazier: an iron bowl of glowing coals on three legs, the fire leaping out of it."""
    w, h = 16, 24; c = Canvas(w, h, PAL, seed); fe = c.material('iron'); fi = c.material('fire'); em = c.material('ember')
    for (x0, y0, x1, y1) in ((5, 13, 3, 21), (11, 13, 13, 21), (8, 14, 8, 21)):
        for (px, py) in line_pts(x0, y0, x1, y1): c.m[py, px] = fe; c.l[py, px] = 0.45
    bowl = c.poly([(2, 9), (14, 9), (12, 14), (4, 14)]); c.cylinder(bowl, fe, 2, 14, amb=0.3)
    rim = c.rect(2, 9, 14, 10); c.l[rim & (c.m == fe)] += 0.25
    coals = c.ellipse(8, 9.5, 5, 1.4); c.fill(coals, em, 0.62)
    flame(c, fi, 8, 9.5, 9, 3.6, seed=0.3)
    return finish(c, (8, 21.5, 5.5, 1.5), steps={fe: ([0.38, 0.6, 0.8], 1), fi: ([0.48, 0.66, 0.82], 2), em: ([0.5], 2)})

# ---------------------------------------------------------------- camp works
def spikes(seed=151):
    """A length of palisade: six sharpened logs set shoulder to shoulder in the ground, of uneven height, bound by two rope lashings that
    wrap each log. Each log is lit as a round trunk (its left side bright, its right in shade, a dark seam where it meets the next); the cut
    points are fresh pale wood, so the wall's top still reads against the dark at night."""
    w, h = 44, 26; c = Canvas(w, h, PAL, seed); wd = c.material('bark'); cut = c.material('wood_light'); rp = c.material('straw')
    xs = [1, 8, 15, 22, 29, 36]; tops = [4, 2, 5, 3, 1, 4]
    for k, (x, t) in enumerate(zip(xs, tops)):
        x1 = x + 7
        m = c.poly([(x, 24), (x, t + 5), (x + 3.5, t), (x1, t + 5), (x1, 24)]); c.cylinder(m, wd, x - 1.0, x1 + 0.5, amb=0.16)
        c.l[m & c.rect(x1 - 1, 0, x1, h)] = 0.10                                  # the seam where it meets the next log
        tip = c.poly([(x + 0.5, t + 5), (x + 3.5, t), (x1 - 0.5, t + 5), (x + 3.5, t + 6.5)]) & m
        c.fill(tip, cut, 0.62); c.l[tip & c.poly([(x + 0.5, t + 5), (x + 3.5, t), (x + 3.5, t + 6.5)])] = 0.86
        for y in (9, 17):                                                         # the lashings wrap each log: lit on its crown, shaded below and to the right
            for dx in range(1, 6):
                for yy in (y, y + 1):
                    if c.m[yy, x + dx] == wd: c.m[yy, x + dx] = rp; c.l[yy, x + dx] = (0.75 if dx in (1, 2, 3) else 0.45) - (0.3 if yy > y else 0)
    c.add(c.rect(0, 21, w, 24) & (c.m == wd), -0.12)                              # earth-stained feet
    return finish(c, (22, 24.0, 22, 2.0), steps={wd: ([0.32, 0.56], 1), cut: ([0.5, 0.75], 2), rp: ([0.6], 2)})

def cage(seed=152):
    """A cage for whatever the camp has caught: a timber frame with iron bars, a plank roof, a door in front with a padlock."""
    w, h = 30, 30; c = Canvas(w, h, PAL, seed); wd = c.material('wood'); fe = c.material('iron'); dk = c.material('ink'); lk = c.material('brass')
    back = c.rect(4, 8, 26, 27); c.fill(back, dk, 0.35)
    roof = c.poly([(2, 8), (5, 3), (25, 3), (28, 8)]); c.face(roof, wd, (-0.2, -0.9, 0.5), amb=0.3)
    for y in (5,):
        for x in range(4, 27): c.l[y, x] -= 0.15
    for x0 in (3, 25):
        m = c.rect(x0, 8, x0 + 3, 28); c.cylinder(m, wd, x0, x0 + 3, amb=0.3)
    base = c.rect(3, 25, 28, 28); c.face(base, wd, (0, -0.6, 0.8), amb=0.3)
    for x in range(7, 25, 3):
        m = c.rect(x, 8, x + 1, 25); c.fill(m, fe, 0.75)
    for y in (12, 20):
        for x in range(6, 25): c.m[y, x] = fe; c.l[y, x] = 0.55
    for (x, y) in ((15, 15), (16, 15), (15, 16), (16, 16), (15, 17), (16, 17)): c.m[y, x] = lk; c.l[y, x] = 0.7 if y == 15 else 0.45
    return finish(c, (15, 27.5, 13, 2.2), steps={wd: ([0.36, 0.58, 0.80], 1), fe: ([0.5, 0.7], 2)})

def skull_pole(seed=153):
    """A skull pole marking the goblins' ground: a crooked stick with a horned beast's skull on it, rags and a feather tied under it."""
    w, h = 16, 40; c = Canvas(w, h, PAL, seed); wd = c.material('wood_dark'); bn = c.material('cloth_white'); rg = c.material('cloth_red'); fe = c.material('leaf_autumn')
    pole(c, wd, 7, 9, 11, 38)
    sk = c.ellipse(8, 6.5, 4.2, 3.8); c.sphere(sk, bn, 6.5, 5, 5, 4.6, amb=0.35)
    jaw = c.rect(6, 9, 11, 12); c.face(jaw, bn, (0, 0.3, 1.0), amb=0.3)
    for (x, y) in ((6, 6), (7, 6), (9, 6), (10, 6)): c.put(x, y, ('ink', 1))
    for (x, y) in ((8, 8),): c.put(x, y, ('cloth_white', 1))
    for (x0, y0, x1, y1) in ((4, 5, 1, 1), (12, 5, 15, 1)):
        for (px, py) in line_pts(x0, y0, x1, y1): c.m[py, px] = bn; c.l[py, px] = 0.6
    for (x, y) in ((6, 13), (6, 14), (5, 15), (5, 16), (6, 17)): c.m[y, x] = rg; c.l[y, x] = 0.5
    for (x, y) in ((10, 13), (10, 14), (11, 15), (11, 16), (12, 17), (11, 17)): c.m[y, x] = fe; c.l[y, x] = 0.6
    return finish(c, (8, 38.0, 3.5, 1.2), steps={bn: ([0.45, 0.70], 2), wd: ([0.42, 0.66], 1)})

PIECES = {'tent_meadow': tent_meadow, 'tent_forest': tent_forest, 'tent_autumn': tent_autumn, 'banner_meadow': banner_meadow, 'banner_forest': banner_forest,
          'banner_autumn': banner_autumn, 'scarecrow_post': scarecrow_post, 'dummy': dummy, 'lantern_post': lantern_post, 'campfire': campfire, 'torch': torch,
          'brazier': brazier, 'spikes': spikes, 'cage': cage, 'skull_pole': skull_pole}

def build(only=None): return {k: fn() for k, fn in PIECES.items() if not only or k in only}

def install(only=None):
    imgs = build(only); props = load_json('data/props.json')
    for k, im in imgs.items(): paste_cell(k, im, props)
    save_atlas(); return imgs

if __name__ == '__main__':
    only = sys.argv[1:] or None
    imgs = install(only) if not FLAT else build(only)
    report_all(list(imgs.items()))
    sheet(list(imgs.items()), os.path.join(PREVIEW, 'camp_soil.png'), scale=4, cols=8, bg=PAL.col('soil', 4))
