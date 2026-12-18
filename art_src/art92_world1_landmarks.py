# 0.92.0: region 1's landmarks (world1), redrawn to the art guide as places with a story: the Elder Oak (an ancient oak with offerings tied in
# its boughs and a swing), the Old Mill (a stone tower mill under a shingled dome, with lattice sails), the Hollow King (a dead giant of
# Thornwood, flared at the foot, with a glowing hall in it), the Mossgate (an overgrown arch you walk through), the Roofless Chapel (a broken
# gable front between two aisles, its nave open to the sky) and the dolmens of the Barrowdowns. Each keeps its cell. Run from art_src:  python3 art92_world1_landmarks.py [names...]
from art92_world1_common import *
from art92_world1_trees import trunk, grooves, knot, glints, LEAF7
from art92_world1_camp import flame

def crown_lobes(cx, cy, rx, ry, n, seed, rmin, rmax, flat=0.0):
    """Leaf lobes filling a crown ellipse, back to front (top to bottom), jittered, smaller toward the rim: a crown with texture in it."""
    r = random.Random(seed); pts = []
    tries = 0
    while len(pts) < n and tries < n * 60:
        tries += 1; a = r.random() * math.tau; d = math.sqrt(r.random())
        x = cx + math.cos(a) * d * rx; y = cy + math.sin(a) * d * ry * (1 - flat * (1 if math.sin(a) < 0 else 0))
        if any((x - q[0]) ** 2 + (y - q[1]) ** 2 < (rmin * 1.25) ** 2 for q in pts): continue
        s = rmax - (rmax - rmin) * d ** 1.5
        pts.append((x, y, s, s * 0.72))
    pts.sort(key=lambda q: q[1])
    return pts

def tex_lines(c, mat, segs, dl=-0.2):
    for (x0, y0, x1, y1) in segs:
        for (px, py) in line_pts(x0, y0, x1, y1):
            if 0 <= px < c.w and 0 <= py < c.h and c.m[py, px] == mat: c.l[py, px] += dl

# ---------------------------------------------------------------- Greenmeadow: the Elder Oak
def lm_elder_oak(seed=201):
    """The Elder Oak: an oak older than the villages, its crown a hill of leaf clusters, its trunk three stems grown into one with a hollow
    at its foot and roots like buttresses. Ribbons are tied to its low bough (the valley's wishes) and a rope swing hangs from it."""
    w, h = 156, 156; c = Canvas(w, h, PAL, seed); b = c.material('bark'); lf = c.material('leaf'); rb = c.material('cloth_red'); rb2 = c.material('cloth_blue')
    rp = c.material('straw'); wd = c.material('wood'); dk = c.material('ink'); ms = c.material('leaf_dark')
    yy, xx = np.mgrid[0:h, 0:w]; X = xx + 0.5; Y = yy + 0.5
    # roots first (behind the trunk's foot): buttresses splaying out, lit along their tops, gaps of ground between
    for (xa, xe, top, sgn) in ((62, 40, 136, -1), (64, 50, 140, -1), (94, 116, 136, 1), (92, 106, 140, 1)):
        pts = [(xa, 152), (xa, top), (xa + sgn * 6, top + 3), ((xa + xe) / 2, top + 8), (xe, 151), (xe, 152)]
        m = c.poly(pts if sgn < 0 else pts[::-1]) & (c.m < 0); c.cylinder(m, b, min(xa, xe), max(xa, xe), amb=0.18)
        c.add(m & (Y > top + 6), -0.08)
    # the trunk: wide at the foot, three stems twisting together
    body = c.poly([(60, 150), (59, 128), (63, 108), (66, 92), (64, 78), (70, 72), (86, 72), (92, 78), (90, 92), (93, 108), (97, 128), (96, 150)])
    c.cylinder(body, b, 57, 99, amb=0.2)
    tex_lines(c, b, [(70, 148, 68, 120), (68, 120, 71, 96), (71, 96, 69, 80), (80, 150, 79, 118), (79, 118, 82, 90), (88, 148, 89, 124), (89, 124, 86, 100),
                     (64, 136, 66, 112), (92, 136, 90, 112)], -0.24)
    tex_lines(c, b, [(71, 146, 69, 121), (81, 148, 80, 119), (65, 134, 67, 113)], 0.14)
    for (x, y) in ((74, 112), (75, 112), (74, 113), (85, 100), (86, 100)): c.step(x, y, b, 1)
    hollow = c.ellipse(78, 136, 7, 10) & c.rect(0, 0, w, 147); c.fill(hollow, dk, 0.2)
    c.l[c.ellipse(78, 141, 5, 6) & hollow] = 0.42
    # boughs out into the crown; the low one to the right carries the ribbons and the swing
    for (pts, wdt) in (([(70, 88), (56, 76), (40, 70)], 5), ([(86, 88), (102, 78), (118, 72)], 5), ([(90, 100), (108, 98), (128, 100)], 4), ([(76, 84), (74, 66)], 5)):
        for k in range(len(pts) - 1):
            for (px, py) in line_pts(*pts[k], *pts[k + 1]):
                for d in range(wdt): c.m[py + d - wdt // 2, px] = b; c.l[py + d - wdt // 2, px] = 0.58 if d == 0 else 0.30
    lobes = [(78, 20, 26, 15), (50, 28, 20, 14), (106, 28, 20, 14), (30, 44, 16, 13), (126, 44, 16, 13), (64, 36, 24, 15), (94, 36, 24, 15),
             (18, 60, 13, 11), (138, 60, 13, 11), (42, 54, 20, 14), (114, 54, 20, 14), (78, 50, 26, 16), (30, 72, 14, 10), (126, 72, 13, 9),
             (56, 70, 18, 11), (100, 70, 16, 10), (78, 70, 16, 10), (42, 80, 14, 8), (64, 84, 15, 8), (92, 84, 14, 8), (114, 80, 12, 8)]
    lobes += [(58, 16, 11, 7), (86, 12, 12, 7), (36, 34, 10, 7), (70, 30, 12, 8), (48, 44, 11, 7), (22, 52, 8, 6), (96, 24, 10, 7)]     # clusters on the sunny side
    foliage(c, lobes, lf, (76, 46), (66, 40), rim=0.22, big_k=0.62)
    glints(c, lf, lobes, (76, 46), n=14)
    under = (c.m == lf) & (Y > 74) & (np.abs(X - 78) < 44); c.l[under] -= 0.12      # the crown's underside, over the trunk, in its own shade
    for (x, y, rx, ry) in ((100, 50, 5, 3), (60, 58, 5, 3), (120, 64, 4, 3), (36, 62, 4, 2.6), (84, 62, 4, 2.4)):   # deep hollows in the leaves
        m = c.ellipse(x, y, rx, ry) & (c.m == lf); c.l[m] = np.minimum(c.l[m], 0.2)
    for (x0, y0, n) in ((40, 84, 10), (41, 84, 7), (54, 90, 12), (55, 90, 8), (104, 88, 9), (118, 82, 11), (119, 82, 7), (130, 76, 8), (28, 80, 8), (66, 92, 6)):
        for i in range(n):                                                 # old-man's-beard moss hanging from the crown's underside
            x = x0 + (1 if (i // 4) % 2 else 0); y = y0 + i
            if c.m[y, x] < 0 or c.m[y, x] == lf: c.m[y, x] = ms; c.l[y, x] = 0.62 if i < n - 2 else 0.42
    for (x, top, n, mt) in ((112, 99, 7, rb), (117, 100, 6, rb2), (122, 100, 8, rb)):
        for i in range(n): c.m[top + i, x + (1 if i > 3 else 0)] = mt; c.l[top + i, x + (1 if i > 3 else 0)] = 0.62 if i < 3 else 0.48
    for x in (101, 111):
        for y in range(100, 126): c.m[y, x] = rp; c.l[y, x] = 0.55
    seat = c.rect(99, 126, 114, 128); c.face(seat, wd, (0, -0.8, 0.6), amb=0.35)
    moss = (c.m == b) & (Y > 138) & (Y < 146) & ((X < 58) | (X > 100))
    c.l[moss] += 0.0; c.m[moss & (Y < 142)] = ms
    img = finish(c, (78, 151.0, 48, 4.0), steps={lf: [0.36, 0.54, 0.72, 0.90, 1.04], b: ([0.32, 0.52, 0.72, 0.90], 1), ms: ([0.45, 0.7], 2), wd: ([0.5, 0.7], 2)})      # older, deeper greens than the young oaks round it
    return img

# ---------------------------------------------------------------- Greenmeadow: the Old Mill
def _sail(c, wd, fr, cv, hub, ang, length, width, canvas):
    """One sail: a stock out from the hub, a lattice frame along its trailing side (rails and cross bars), and on two of the four a canvas
    laid over the inner part of the lattice, its bars showing through as seams."""
    ux, uy = math.cos(ang), math.sin(ang); px, py = -uy, ux
    x0, y0 = hub
    def P(t, s): return (x0 + ux * t + px * s, y0 + uy * t + py * s)
    if canvas:
        m = c.poly([P(9, 1), P(length - 2, 1), P(length - 2, width * 0.72), P(9, width * 0.72)])
        c.fill(m, cv, 0.55); c.l[m & c.poly([P(9, width * 0.45), P(length - 2, width * 0.45), P(length - 2, width * 0.72), P(9, width * 0.72)])] = 0.34
    for k in range(11, int(length) + 1, 5):                                   # the lattice's cross bars
        for (qx, qy) in line_pts(*P(k, 1), *P(k, width)):
            if 0 <= qx < c.w and 0 <= qy < c.h:
                if canvas and c.m[qy, qx] == cv: c.l[qy, qx] -= 0.2
                else: c.m[qy, qx] = fr; c.l[qy, qx] = 0.4
    for s in (width,):                                                          # the outer rail
        for (qx, qy) in line_pts(*P(9, s), *P(length, s)):
            if 0 <= qx < c.w and 0 <= qy < c.h: c.m[qy, qx] = fr; c.l[qy, qx] = 0.4
    for (qx, qy) in line_pts(*P(0, 0), *P(length + 1, 0)):                       # the stock, two pixels thick
        for (ox, oy) in ((0, 0), (round(px), round(py))):
            if 0 <= qx + ox < c.w and 0 <= qy + oy < c.h: c.m[qy + oy, qx + ox] = wd; c.l[qy + oy, qx + ox] = 0.62 if (ox, oy) == (0, 0) else 0.34

def lm_windmill(seed=202):
    """The Old Mill: a round tower of warm stone narrowing as it rises, under a domed cap of red clay shingles with a finial; four lattice
    sails in an X on a wooden hub (two of them carry weathered canvas), an arched plank door at the foot on a stone step, two small windows."""
    w, h = 104, 132; c = Canvas(w, h, PAL, seed); st = c.material('stone_warm'); cp = c.material('clay'); wd = c.material('wood_dark'); fr = c.material('wood')
    cv = c.material('cloth_white'); dk = c.material('ink'); dr = c.material('wood'); ir = c.material('iron')
    yy, xx = np.mgrid[0:h, 0:w]; X = xx + 0.5; Y = yy + 0.5
    half = 17 + (Y - 44) * (25 - 17) / (128 - 44)
    tower = (np.abs(X - 52) <= half) & (Y >= 42) & (Y <= 128)
    nx = np.clip((X - 52) / np.maximum(half, 1), -1, 1); nz = np.sqrt(np.clip(1 - nx * nx, 0, 1))
    c._put(tower, st, 0.16 + 0.80 * np.clip(nx * LIGHT[0] + nz * LIGHT[2] + 0.10, 0, 1))
    rr = random.Random(seed)
    for k, y in enumerate(range(52, 124, 6)):                              # courses of stone, with staggered joints
        c.l[(Y.astype(int) == y) & tower] -= 0.18
        for jx in range(29 + (k % 2) * 5, 78, 10):
            m = tower & (X.astype(int) == jx + rr.randint(-1, 1)) & (Y > y - 6) & (Y < y)
            c.l[m] -= 0.14
    plinth = (np.abs(X - 52) <= half + 1.5) & (Y >= 121) & (Y <= 128)        # a wider plinth course at the foot
    c._put(plinth, st, 0.16 + 0.80 * np.clip(nx * LIGHT[0] + nz * LIGHT[2] + 0.04, 0, 1)); c.l[(Y.astype(int) == 121) & plinth] += 0.12
    c.add(tower & (Y < 50), -0.22)                                         # the cap's shadow on the tower's top
    door = c.rrect(45, 108, 59, 128, 4); c.fill(door, dr, 0.52)
    for x in (48, 52, 56): c.l[door & (X.astype(int) == x)] = 0.34          # planks
    for y in (113, 122):
        for x in range(46, 58): c.m[y, x] = ir; c.l[y, x] = 0.45            # iron straps
    arch = c.rrect(43, 106, 61, 109, 2) & tower; c.l[arch] += 0.16
    step = c.rect(42, 127, 62, 130); c.face(step, st, (0, -0.9, 0.4), amb=0.3)
    for (x0, y0, x1, y1) in ((61, 76, 66, 85), (39, 58, 44, 66)):
        win = c.rrect(x0, y0, x1, y1, 1); c.fill(win, dk, 0.35); c.l[c.rect(x0 - 1, y1, x1 + 1, y1 + 1) & tower] += 0.2
    # the cap: a dome of clay shingles in rows, overhanging the tower, with a finial
    cap_h = 24.0; cap_b = 47.0; cap_w = 23.0
    t = np.clip((cap_b - Y) / cap_h, 0, 1)
    capm = (np.abs(X - 52) <= cap_w * np.sqrt(np.clip(1 - t * t, 0, 1)) + 0.3) & (Y >= cap_b - cap_h) & (Y <= cap_b)
    c.sphere(capm, cp, 50, 40, 22, 22, amb=0.16)
    for k, y in enumerate(range(int(cap_b) - 2, int(cap_b - cap_h) + 2, -4)):          # rows of shingles, their lower edges dark
        c.l[(Y.astype(int) == y) & capm] -= 0.20
        for jx in range(20 + (k % 2) * 3, 86, 6):
            c.l[capm & (X.astype(int) == jx) & (Y > y - 4) & (Y < y)] -= 0.12
    eave = capm & (Y > cap_b - 2); c.l[eave] -= 0.12
    for (x, y) in ((52, 20), (52, 21), (52, 22), (51, 22), (53, 22)): c.m[y, x] = wd; c.l[y, x] = 0.6
    c.m[19, 52] = wd; c.l[19, 52] = 0.8
    hub = (52, 38)
    for (ang, canvas) in ((math.radians(-128), True), (math.radians(-38), False), (math.radians(52), True), (math.radians(142), False)):
        _sail(c, wd, fr, cv, hub, ang, 46, 10, canvas)
    hb = c.ellipse(52.5, 38.5, 3.2, 3.2); c.sphere(hb, wd, 51.5, 37.5, 3.5, 3.5, amb=0.35)
    return finish(c, (52, 128.5, 30, 3.2), steps={st: ([0.30, 0.50, 0.70, 0.88], 1), cp: ([0.30, 0.48, 0.66, 0.84], 1), cv: ([0.45], 1), fr: ([0.5], 2), dr: ([0.45], 2), ir: ([0.5], 1)})

# ---------------------------------------------------------------- Thornwood: the Hollow King
def _limb(c, mat, pts, w0, w1, lit_top=0.62, body=0.32, under=0.16):
    """A bare limb along a polyline, tapering from w0 to w1 pixels, lit along its top edge and dark underneath."""
    path = []
    for k in range(len(pts) - 1):
        seg = line_pts(*pts[k], *pts[k + 1]); path += seg if not path else seg[1:]
    n = max(1, len(path) - 1)
    for i, (px, py) in enumerate(path):
        wd = max(1, int(round(w0 + (w1 - w0) * i / n)))
        for d in range(wd):
            y = py - wd // 2 + d
            if 0 <= y < c.h and 0 <= px < c.w:
                c.m[y, px] = mat; c.l[y, px] = lit_top if d == 0 else (under if d == wd - 1 and wd > 2 else body)

def lm_hollow_tree(seed=203):
    """The Hollow King: the dead giant of Thornwood. A trunk wider than a house that flares at its foot into buttress roots gripping the
    ground; it is broken off high up, its rim jagged with spires and its hollow heart open to the sky; bare limbs reach out, one snapped
    short; shelves of orange bracket fungus climb its side and moss hangs from it in beards. In its foot a tall arched hollow glows teal
    from within, and the glow lies on the roots at its door (the landmark gives off that light at night)."""
    w, h = 136, 150; c = Canvas(w, h, PAL, seed); b = c.material('bark_dark'); dk = c.material('ink'); gl = c.material('magic_teal')
    fu = c.material('leaf_autumn'); ms = c.material('leaf_dark')
    yy, xx = np.mgrid[0:h, 0:w]; X = xx + 0.5; Y = yy + 0.5
    rr = random.Random(seed)
    cx = 68.0
    # the trunk's outline: wide at the foot, flaring out over the last rows, a little uneven
    def hw(y): return 21.0 + 22.0 * math.exp(-(146.0 - y) / 13.0) + 1.2 * math.sin(y * 0.21)
    left = [(cx - hw(y) + 1.0 * math.sin(y * 0.13 + 1.0), y) for y in range(146, 33, -4)]
    right = [(cx + hw(y) + 1.0 * math.sin(y * 0.11 + 2.0) + 2, y) for y in range(34, 147, 4)]
    top = [(46, 34), (48, 24), (52, 30), (56, 14), (61, 26), (66, 20), (70, 4), (75, 22), (80, 12), (84, 26), (88, 18), (91, 34)]
    body = c.poly(left + top + right)
    c.cylinder(body, b, cx - 26, cx + 28, amb=0.16)
    c.add(body & (Y > 128), -0.06)
    # buttress roots: wedges splaying from the foot, lit along their tops; the far ones darker
    for (x0, y0, x1, y1, wd) in ((40, 128, 16, 147, 7), (48, 136, 32, 148, 5), (94, 126, 122, 146, 7), (88, 134, 108, 148, 5), (60, 138, 56, 148, 4), (80, 138, 86, 148, 4)):
        steps_ = max(abs(x1 - x0), abs(y1 - y0))
        for i in range(steps_ + 1):
            t = i / steps_; px = int(round(x0 + (x1 - x0) * t)); py = int(round(y0 + (y1 - y0) * t)); wdt = max(2, int(round(wd * (1 - t) + 2)))
            for d in range(wdt):
                y = py - wdt + 1 + d
                if 0 <= y < h and 0 <= px < w:
                    c.m[y, px] = b; c.l[y, px] = 0.66 if d == 0 else (0.14 if d == wdt - 1 else 0.36)
    # the bark: a few deep grooves that follow the flare, two pixels wide, each with a lit lip on its left; plates of bark between them,
    # split here and there by a short crack
    for k, xo in enumerate((-17, -11, -5, 1, 6, 12, 18)):
        x_top = cx + 1 + xo + rr.uniform(-1, 1)
        y_start = rr.randint(40, 58); y_end = rr.randint(116, 136)
        for y in range(y_start, y_end):
            s = hw(y) / 21.0
            px = int(round(cx + 1 + (x_top - cx - 1) * s + 0.9 * math.sin(y * 0.08 + k * 1.7)))
            for d in (0, 1):
                if body[y, px + d]: c.l[y, px + d] = 0.06 if d == 0 else min(c.l[y, px + d], 0.24)
            if body[y, px - 1]: c.l[y, px - 1] += 0.14
    for (x0, y0, x1, y1) in ((52, 74, 56, 75), (74, 96, 79, 97), (60, 58, 64, 59), (84, 110, 88, 111), (64, 120, 68, 121)):
        for (px, py) in line_pts(x0, y0, x1, y1):
            if body[py, px]: c.l[py, px] = 0.08
    # the broken top: the hollow heart open to the sky, its far wall in shade, its near rim catching the light
    heart = c.poly([(53, 37), (56, 33), (62, 32), (66, 33), (72, 31), (79, 32), (85, 35), (86, 38), (80, 41), (70, 42), (60, 41), (54, 40)]) & body; c.fill(heart, dk, 0.22)
    c.l[heart & (Y < 35.5)] = 0.40
    far = c.poly([(52, 36), (52, 30), (56, 18), (61, 28), (66, 22), (70, 8), (75, 24), (80, 14), (84, 28), (86, 36)]) & body & ~heart
    c.l[far] -= 0.22
    lip = grow(heart, 1) & ~heart & body & (Y > 37); c.l[lip] = 0.75
    for (x, y) in ((56, 15), (70, 5), (71, 6), (80, 13), (48, 25), (88, 19)):
        if body[y, x]: c.l[y, x] = 0.85                                        # sunlit tips of the spires
    # the limbs: one up to the left, one up to the right with a fork, one snapped short low on the right
    _limb(c, b, [(48, 66), (34, 56), (22, 50), (12, 50)], 7, 2)
    _limb(c, b, [(26, 52), (20, 40), (18, 32)], 3, 1)
    _limb(c, b, [(88, 60), (102, 50), (114, 40), (124, 34)], 7, 2)
    _limb(c, b, [(108, 46), (118, 48), (126, 54)], 3, 1)
    _limb(c, b, [(90, 92), (98, 88), (102, 88)], 6, 5)
    stub = c.ellipse(102.5, 88.5, 1.6, 2.6); c.fill(stub & (c.m == b), b, 0.8)
    # the hollow at the foot: a tall arch glowing teal from within, darker up in its crown, its bark lip lit on the left
    hollow = c.poly([(58, 146), (57, 124), (60, 112), (65, 105), (71, 104), (76, 108), (80, 118), (81, 146)])
    c._put(hollow, gl, np.clip(1.0 - np.hypot(X - 69, (Y - 143) * 0.85) / 28.0, 0.15, 0.97))
    crown = hollow & (np.hypot(X - 69, (Y - 144) * 0.9) > 17); c.fill(crown, dk, 0.32)
    rim_ = grow(hollow, 1) & ~hollow & body
    c.l[rim_ & (X < 69)] = 0.70; c.l[rim_ & (X >= 69)] = 0.12
    spill = (c.m == b) & (np.hypot(X - 69, (Y - 147) * 2.6) < 17) & (Y > 141) & (Y < 146) & ~hollow      # the glow lies on the roots by the door
    c.m[spill] = gl; c.l[spill] = np.clip(0.42 - np.hypot(X - 69, (Y - 147) * 2.4)[spill] / 80.0, 0.18, 0.42)
    # shelf fungus: flat orange brackets in two clusters, lit on top, a dark lip below
    for (x, y, rx) in ((47, 96, 6), (49, 101, 4.5), (46, 106, 3.5), (90, 70, 5.5), (92, 75, 4)):
        m = c.ellipse(x, y, rx, 2.0) & (Y < y + 1)
        c.fill(m, fu, 0.72); c.l[m & (Y < y - 0.6)] = 0.9
        und = c.ellipse(x, y + 1.0, rx - 0.5, 1.0) & ~m; c.m[und] = fu; c.l[und] = 0.28
    # moss: cushions on the lit tops of the roots and the left flank, beards hanging from the limbs
    for (x, y, rx, ry) in ((30, 138, 5, 2.2), (38, 132, 4, 2.0), (100, 132, 4, 1.8), (45, 80, 3, 5), (46, 56, 2.5, 4)):
        m = c.ellipse(x, y, rx, ry) & (c.m == b); c.fill(m, ms, 0.62); c.l[m & (Y > y + ry * 0.3)] = 0.42
    for (x0, y0, n) in ((22, 52, 9), (23, 52, 6), (34, 58, 7), (104, 50, 10), (105, 50, 7), (116, 42, 6), (120, 50, 8), (97, 90, 5)):
        for i in range(n):
            xx_ = x0 + (1 if (i // 3) % 2 else 0)
            if 0 <= y0 + i < h: c.m[y0 + i, xx_] = ms; c.l[y0 + i, xx_] = 0.62 if i < n - 2 else 0.4
    img = finish(c, (69, 146.5, 44, 3.6), steps={b: ([0.24, 0.42, 0.62, 0.80], 1), gl: ([0.30, 0.52, 0.76], 1), fu: ([0.45, 0.8], 2), ms: ([0.5], 3)})
    return img

# ---------------------------------------------------------------- Thornwood: the Mossgate
def lm_moss_arch(seed=204):
    """The Mossgate: an arch of dressed stone on two piers, older than the forest round it, that you walk through. Its voussoirs are split
    by dark joints round a keystone; moss lies thick along its crown and ivy hangs down its left side; its piers stand on worn plinths."""
    w, h = 92, 80; c = Canvas(w, h, PAL, seed); st = c.material('stone'); ms = c.material('leaf'); iv = c.material('leaf_dark')
    yy, xx = np.mgrid[0:h, 0:w]; X = xx + 0.5; Y = yy + 0.5
    cx, cy = 46.0, 40.0
    for (x0, x1, nl) in ((7, 22, (-0.45, -0.05, 1.0)), (70, 85, (0.35, -0.05, 1.0))):
        for k, y0 in enumerate(range(40, 74, 7)):                          # the piers, block by block
            m = c.rect(x0, y0, x1, min(74, y0 + 7)); c.face(m, st, nl, amb=0.24); c.l[min(73, y0 + 6), x0:x1] = 0.05
            jx = x0 + (5 if k % 2 else 9); c.l[y0:min(74, y0 + 6), jx] = 0.05
        plinth = c.rect(x0 - 2, 72, x1 + 2, 77); c.face(plinth, st, (-0.2, -0.6, 0.8), amb=0.28); c.l[72, x0 - 2:x1 + 2] += 0.1
    ox, oy, ix, iy = 39.5, 36.0, 24.5, 22.0
    ring = (((X - cx) / ox) ** 2 + ((Y - cy) / oy) ** 2 <= 1) & (((X - cx) / ix) ** 2 + ((Y - cy) / iy) ** 2 > 1) & (Y <= cy + 0.5)
    ang = np.arctan2(Y - cy, X - cx)
    nrm = np.stack([(X - cx) / ox, (Y - cy) / oy, np.full_like(X, 0.9)], -1); nrm /= np.linalg.norm(nrm, axis=-1, keepdims=True)
    c._put(ring, st, 0.22 + 0.78 * np.clip(nrm @ LIGHT + 0.15, 0, 1))
    for k in range(1, 11):                                                 # joints between the voussoirs, fanning from the centre
        a0 = -math.pi + k * math.pi / 11
        for t in np.linspace(ix - 0.5, ox + 0.5, 30):
            px, py = int(cx + math.cos(a0) * t * (ox / 39.5)), int(cy + math.sin(a0) * t * (oy / 36.0) * (iy / ix if t < ix else 1.0))
            qx, qy = int(round(cx + math.cos(a0) * t)), int(round(cy + math.sin(a0) * t * oy / ox))
            if 0 <= qx < w and 0 <= qy < h and ring[qy, qx]: c.l[qy, qx] = 0.05
    key = ring & (np.abs(X - cx) < 4.5) & (Y < cy - iy + 3); c.l[key] += 0.12
    lobes = [(30, 9, 9, 3.5), (44, 5, 10, 3.2), (58, 8, 9, 3.5), (20, 16, 7, 3.2), (70, 15, 7, 3.4), (37, 7, 6, 2.6), (52, 5.5, 6, 2.4), (13, 26, 5, 3), (79, 25, 5, 3)]
    foliage(c, lobes, ms, (44, 8), (36, 8), rim=0.25, amb=0.18)
    for (x0, y0, n) in ((15, 28, 22), (18, 30, 16), (12, 30, 12), (24, 24, 8), (75, 28, 9), (78, 30, 6)):        # ivy down the stones
        for i in range(n):
            x = x0 + (1 if (i // 4) % 2 else 0)
            if 0 <= y0 + i < h:
                c.m[y0 + i, x] = iv; c.l[y0 + i, x] = 0.55
                if i % 3 == 1 and c.m[y0 + i, x + 1] >= 0: c.m[y0 + i, x + 1] = iv; c.l[y0 + i, x + 1] = 0.75
    return finish(c, (46, 76.5, 42, 2.6), steps={st: ([0.30, 0.50, 0.70, 0.88], 1), ms: ([0.36, 0.58, 0.82], 2), iv: ([0.45, 0.7], 2)})

# ---------------------------------------------------------------- Emberleaf Vale: the Roofless Chapel
def pointed(c, cx, top, half, bottom):
    """A pointed (lancet) opening: two arcs meeting at the top, straight sides below."""
    yy, xx = np.mgrid[0:c.h, 0:c.w]; X = xx + 0.5; Y = yy + 0.5
    spring = top + half * 1.4
    arcs = (((X - (cx - half * 0.6)) ** 2 + (Y - spring) ** 2) <= (half * 1.6) ** 2) & (((X - (cx + half * 0.6)) ** 2 + (Y - spring) ** 2) <= (half * 1.6) ** 2) & (Y < spring) & (Y >= top)
    return (arcs | ((np.abs(X - cx) <= half) & (Y >= spring) & (Y <= bottom)))

def coursed(c, mat, m, base, seed, courses=(5, 6, 7), blocks=(6, 14), joint=0.06, vary=0.07):
    """Coursed rubble: courses of uneven height, blocks of uneven length, each block lit a little differently, dark joints between."""
    rr = random.Random(seed)
    ys, xs = np.nonzero(m)
    if not len(ys): return
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    y = y1
    while y > y0:
        ch = rr.choice(courses); yt = max(y0, y - ch)
        x = x0 - rr.randint(0, blocks[1] // 2)
        while x < x1:
            bl = rr.randint(*blocks); blk = m & c.rect(x, yt, x + bl, y)
            if blk.any():
                c.l[blk] = base + rr.uniform(-vary, vary)
                c.l[blk & c.rect(x + bl - 1, yt, x + bl, y)] = joint                   # the joint at the block's right end
            x += bl
        c.l[m & c.rect(0, yt, c.w, yt + 1)] = joint                                     # the bed joint above the course
        y = yt

def lm_chapel(seed=205):
    """The Roofless Chapel: a small stone chapel whose roof fell long ago. A tall gable front between two lower aisle fronts, buttressed at the
    corners; the bellcote on the apex still holds its bell. The gable's right shoulder has broken away, and through the gap you see the far
    wall's inner face and charred rafters left hanging; the aisle tops are broken into steps. A rose window with stone tracery, two lancets
    and a pointed door (the sunlit, leaf-strewn floor of the roofless nave shows through it); ivy climbing the left side; fallen blocks in a
    heap at the right corner; leaves drifted along the foot."""
    w, h = 116, 116; c = Canvas(w, h, PAL, seed); st = c.material('stone'); sw = c.material('stone_warm'); dk = c.material('ink')
    iv = c.material('leaf_dark'); lf = c.material('leaf_autumn'); lr = c.material('leaf_red'); bl = c.material('brass'); wd = c.material('wood_dark')
    fl = c.material('dirt')
    yy, xx = np.mgrid[0:h, 0:w]; X = xx + 0.5; Y = yy + 0.5
    # behind the break: the far gable's inner face in shade, and charred rafters hanging from it
    back = c.poly([(62, 72), (62, 30), (70, 34), (90, 50), (90, 72)]); c.fill(back, st, 0.3); coursed(c, st, back, 0.30, seed + 1, vary=0.04)
    for (x0, y0, x1, y1) in ((66, 40, 80, 56), (72, 38, 88, 52)):
        for (px, py) in line_pts(x0, y0, x1, y1):
            for d in (0, 1): c.m[py + d, px] = wd; c.l[py + d, px] = 0.40 if d == 0 else 0.18
    # the aisle fronts, lower, their tops broken into steps
    la = c.poly([(14, 112), (14, 66), (18, 64), (22, 66), (26, 62), (30, 63), (36, 60), (36, 112)])
    ra = c.poly([(80, 112), (80, 70), (85, 68), (88, 72), (93, 71), (96, 75), (100, 74), (102, 78), (102, 112)])
    for m, sd in ((la, 3), (ra, 4)): c.fill(m, st, 0.5); coursed(c, st, m, 0.52, seed + sd)
    for m in (la, ra):
        tp = m & ~shrink(m, 1) & ~c.rect(0, 100, w, h) & ~grow(c.rect(0, 0, 13, h) | c.rect(103, 0, w, h), 0); c.l[tp & (Y < 80)] = 0.80     # broken tops, lit
    # the gable: tall, its right shoulder broken away in steps
    gable = c.poly([(36, 112), (36, 62), (58, 30), (62, 34), (66, 40), (68, 47), (73, 50), (75, 57), (80, 60), (80, 112)])
    c.fill(gable, st, 0.58); coursed(c, st, gable, 0.60, seed + 5)
    cope = (grow(gable, 1) & ~gable) | (gable & ~shrink(gable, 2))
    coping = cope & (Y < 64) & (X < 59) & (c.m == st); c.m[coping] = sw; c.l[coping] = 0.78                 # dressed coping on the surviving slope
    brk = gable & ~shrink(gable, 1) & (X > 60) & (Y < 62); c.l[brk] = 0.82                                   # the broken shoulder, its block tops lit
    # buttresses at the gable's corners, stepping in as they rise
    for (x0, x1) in ((33, 39), (77, 83)):
        for (yt, inset) in ((70, 1), (88, 0)):
            bm = c.rect(x0 + inset, yt, x1 - inset, 112); c.fill(bm, sw, 0.55)
            c.l[bm & (X < x0 + inset + 2)] = 0.74; c.l[bm & (X >= x1 - inset - 1)] = 0.30
            c.l[c.rect(x0 + inset, yt, x1 - inset, yt + 1)] = 0.86
    # the bellcote and its bell
    cote = c.poly([(51, 36), (51, 22), (58, 14), (65, 22), (65, 36)]); c.fill(cote, sw, 0.6); coursed(c, sw, cote, 0.62, seed + 6, courses=(4, 5), blocks=(4, 7))
    c.l[cote & (X < 53)] += 0.1
    hole = pointed(c, 58, 20, 3.5, 32); c.fill(hole, dk, 0.25)
    bell = c.poly([(55, 31), (55.5, 26), (58, 24), (60.5, 26), (61, 31)]); c.sphere(bell, bl, 56.5, 26, 4, 5, amb=0.3)
    for y in (21, 22, 23): c.m[y, 58] = wd; c.l[y, 58] = 0.5
    # the rose window: a ring of dressed stone, six spokes of tracery, dark behind
    rose = c.ellipse(58, 54, 8.0, 8.0); c.fill(rose, sw, 0.66); c.l[rose & (X + Y > 58 + 54 + 6)] = 0.40
    glass = c.ellipse(58, 54, 6.0, 6.0); c.fill(glass, dk, 0.22)
    for ang in range(0, 360, 60):
        for t in (1, 2, 3, 4, 5):
            px, py = int(math.floor(58 + math.cos(math.radians(ang + 30)) * t)), int(math.floor(54 + math.sin(math.radians(ang + 30)) * t))
            c.m[py, px] = sw; c.l[py, px] = 0.62
    c.m[53:55, 57:59] = sw; c.l[53:55, 57:59] = 0.7
    # the door: a pointed arch in dressed stone; through it, the sunlit floor of the roofless nave strewn with leaves
    jamb = pointed(c, 58, 79, 10, 112); c.fill(jamb, sw, 0.62); c.l[jamb & (X > 60)] = 0.42
    door = pointed(c, 58, 82, 7, 112); c._put(door, dk, np.clip(0.22 + 0.004 * (Y - 82), 0.22, 0.3))
    floor = door & (Y > 106); c.m[floor] = fl; c.l[floor] = 0.62; c.l[floor & (Y < 108)] = 0.40
    for (x, y, mt) in ((54, 109, lf), (55, 109, lf), (60, 108, lr), (61, 108, lr), (57, 111, lf), (58, 111, lf)):
        c.m[y, x] = mt; c.l[y, x] = 0.6
    # lancets either side of the door
    for wx in (46, 70):
        jm = pointed(c, wx, 74, 4, 96); c.fill(jm, sw, 0.6); c.l[jm & (X > wx + 1)] = 0.40
        m = pointed(c, wx, 76, 2.5, 94); c.fill(m, dk, 0.24)
    for wx in (24, 92):                                                         # a smaller lancet in each aisle
        jm = pointed(c, wx, 80, 3, 96); c.fill(jm, sw, 0.6); m = pointed(c, wx, 82, 1.6, 94); c.fill(m, dk, 0.24)
    # ivy climbing the left aisle and up the gable's foot: vines with leaves in pairs along them, thicker low down
    for (pts, n0) in (([(17, 111), (16, 100), (19, 90), (16, 80), (19, 70), (22, 66)], 3), ([(26, 111), (27, 102), (25, 94), (28, 86), (31, 76), (37, 70), (40, 64)], 2)):
        path = []
        for k in range(len(pts) - 1): path += line_pts(*pts[k], *pts[k + 1])
        for i, (px, py) in enumerate(path):
            if c.m[py, px] >= 0: c.m[py, px] = iv; c.l[py, px] = 0.30
            if i % 4 == 0:
                for (dx, dy, l) in ((-1, 0, 0.62), (-2, 0, 0.75), (-1, -1, 0.75), (1, 1, 0.45), (2, 1, 0.55), (1, 0, 0.45)):
                    qx, qy = px + dx, py + dy
                    if 0 <= qx < w and 0 <= qy < h and c.m[qy, qx] >= 0: c.m[qy, qx] = iv; c.l[qy, qx] = l
    # fallen blocks heaped at the right corner, and one at the left
    for (pts, nl) in (([(98, 104), (104, 102), (108, 106), (102, 109)], (-0.3, -0.8, 0.5)), ([(98, 104), (102, 109), (102, 113), (97, 112)], (-0.6, 0.2, 0.8)),
                      ([(102, 109), (108, 106), (109, 111), (102, 113)], (0.5, 0.1, 0.8)), ([(104, 98), (109, 97), (111, 101), (106, 103)], (-0.3, -0.8, 0.5)),
                      ([(106, 103), (111, 101), (111, 105), (108, 106)], (0.5, 0.1, 0.8)), ([(8, 108), (13, 107), (14, 112), (9, 113)], (-0.4, -0.5, 0.7))):
        c.face(c.poly(pts) & (c.m < 0), st, nl, amb=0.24)
    rr = random.Random(seed)
    for k in range(10):                                                      # leaves drifted along the foot, in little clusters
        x = rr.randint(14, 100); y = rr.randint(110, 112); mt = lf if k % 3 else lr
        for (dx, dy, l) in ((0, 0, 0.7), (1, 0, 0.5), (1, -1, 0.7)):
            if 0 <= x + dx < w and c.m[y + dy, x + dx] in (-1, st): c.m[y + dy, x + dx] = mt; c.l[y + dy, x + dx] = l
    return finish(c, (58, 112.5, 52, 3.0), steps={st: ([0.30, 0.46, 0.62, 0.80], 1), sw: ([0.36, 0.52, 0.70, 0.84], 1), iv: ([0.36, 0.56, 0.78], 2),
                                                  bl: ([0.45, 0.7], 2), fl: ([0.5], 3), lf: ([0.6], 3), lr: ([0.6], 2)})

def lm_dolmen(seed=206):
    """A dolmen of the Barrowdowns: a long, uneven capstone, thick as a cart, laid across two uprights and a back stone over a dark chamber.
    Its top is hewn into planes and weathered; its front edge is chipped and cracked; a little moss grows in its hollows, and a small cairn
    of offering stones stands by its right foot."""
    w, h = 92, 68; c = Canvas(w, h, PAL, seed); st = c.material('stone'); dk = c.material('ink'); ms = c.material('leaf_dark'); s2 = c.material('stone_warm')
    yy, xx = np.mgrid[0:h, 0:w]; X = xx + 0.5; Y = yy + 0.5
    # the chamber, dark, and the back stone dim inside it
    cham = c.poly([(26, 34), (66, 34), (66, 64), (26, 64)]); c._put(cham, dk, np.clip(0.10 + 0.010 * (Y - 34), 0.10, 0.34))
    back = c.poly([(32, 35), (60, 35), (59, 44), (50, 46), (40, 45), (33, 44)]); c.fill(back, st, 0.22)
    c.l[back & (Y < 37)] = 0.36
    # the uprights: each a rough block, a lit left bevel, a front face, a dark right bevel; feet on row 65
    for (pts_l, pts_f, pts_r) in (
        ([(12, 34), (15, 31), (17, 65), (13, 65)], [(15, 31), (25, 30), (28, 65), (17, 65)], [(25, 30), (29, 33), (30, 65), (28, 65)]),
        ([(63, 33), (66, 31), (66, 65), (62, 65)], [(66, 31), (74, 30), (76, 65), (66, 65)], [(74, 30), (79, 34), (79, 65), (76, 65)])):
        c.fill(c.poly(pts_l), st, 0.72); c.fill(c.poly(pts_f), st, 0.54); c.fill(c.poly(pts_r), st, 0.32)
    for (x0, x1) in ((12, 31), (62, 80)): c.add(c.rect(x0, 59, x1, 66) & (c.m == st), -0.12)        # earth-stained feet
    for pts in ([(21, 40), (22, 44), (21, 47)], [(70, 46), (71, 50), (70, 54), (71, 56)]):         # cracks down the uprights
        for k in range(len(pts) - 1):
            for (px, py) in line_pts(*pts[k], *pts[k + 1]): c.l[py, px] = 0.04
    # the capstone: a tilted slab, its left end low and wedge-like, its right end high and blunt; hewn planes on top, a chipped front edge
    # below them, overhanging both uprights
    topa = c.poly([(2, 25), (6, 20), (14, 16), (26, 13), (31, 14), (35, 26), (18, 27)])
    topb = c.poly([(31, 14), (44, 10), (54, 9), (52, 25), (35, 26)])
    topc = c.poly([(54, 9), (64, 7), (76, 7), (84, 9), (88, 12), (89, 20), (86, 22), (68, 25), (52, 25)])
    c.fill(topa, st, 0.74); c.fill(topb, st, 0.60); c.fill(topc, st, 0.50)
    tops = topa | topb | topc
    rim = tops & ~shrink(tops, 1) & (Y < 18) & (X < 60); c.l[rim] = 0.92                       # the sunlit back edge
    for (px, py) in line_pts(31, 14, 35, 26): c.l[py, px] = 0.40                                    # the creases between the planes
    for (px, py) in line_pts(54, 9, 52, 25): c.l[py, px] = 0.40
    endr = c.poly([(88, 12), (90, 14), (90, 26), (89, 20)]); c.fill(endr, st, 0.30)
    front = c.poly([(2, 25), (18, 27), (35, 26), (52, 25), (68, 25), (86, 22), (90, 20), (90, 26), (84, 29), (68, 31), (52, 33), (34, 35), (18, 35), (8, 33), (2, 29)])
    c.fill(front, st, 0.42)
    c.add(front & (Y > 31), -0.10)
    chip = c.poly([(56, 25), (63, 25), (61, 30), (57, 29)]); c.fill(chip, st, 0.62)                # a chip out of the front edge, its broken face catching the light
    notch = c.poly([(78, 6), (83, 6), (82, 10)]); c.clear(notch)
    for (px, py) in line_pts(28, 27, 30, 31) + line_pts(30, 31, 29, 34) + line_pts(73, 25, 71, 29): c.l[py, px] = 0.04        # cracks in the front edge
    for (px, py) in line_pts(16, 18, 22, 22) + line_pts(66, 12, 70, 18): c.l[py, px] = 0.40        # weathered grooves on the top
    # moss in the creases of the top
    lobes = [(32, 20, 5, 2.2), (37, 23, 4, 1.8), (55, 16, 4.5, 2.2), (58, 20, 5, 2.2), (11, 24, 4, 1.8)]
    mm = foliage(c, lobes, ms, (40, 18), (22, 6), rim=0.20, amb=0.10); c.l[mm] = np.maximum(c.l[mm], 0.3)
    # the cairn of offering stones by the right foot
    for (x, y, rx, ry) in ((85, 63, 4.2, 2.6), (84.5, 59.5, 3.2, 2.0), (85, 56.5, 2.2, 1.6)):
        m = c.ellipse(x, y, rx, ry) & (c.m < 0); c.sphere(m, s2, x - 1, y - 1, rx + 0.8, ry + 0.6, amb=0.3)
    for (x, y, rx, ry) in ((9, 64, 2.6, 1.6), (35, 65, 2.0, 1.2)):                                    # a few stones fallen at the feet
        m = c.ellipse(x, y, rx, ry) & (c.m < 0); c.sphere(m, st, x - 1, y - 1, rx + 0.6, ry + 0.5, amb=0.3)
    return finish(c, (46, 64.5, 42, 3.0), steps={st: ([0.30, 0.48, 0.66, 0.86], 1), ms: ([0.55], 4), s2: ([0.45, 0.7], 2)})

PIECES = {'lm_elder_oak': lm_elder_oak, 'lm_windmill': lm_windmill, 'lm_hollow_tree': lm_hollow_tree, 'lm_moss_arch': lm_moss_arch, 'lm_chapel': lm_chapel, 'lm_dolmen': lm_dolmen}

def build(only=None): return {k: fn() for k, fn in PIECES.items() if not only or k in only}

def install(only=None):
    imgs = build(only); props = load_json('data/props.json')
    for k, im in imgs.items(): paste_cell(k, im, props)
    save_atlas(); return imgs

if __name__ == '__main__':
    only = sys.argv[1:] or None
    imgs = install(only) if not FLAT else build(only)
    report_all(list(imgs.items()))
    sheet(list(imgs.items()), os.path.join(PREVIEW, 'landmarks.png'), scale=3, cols=3, bg=PAL.col('grass_meadow', 4))
