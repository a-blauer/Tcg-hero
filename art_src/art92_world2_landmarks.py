# 0.92.0: the Tidelands' landmarks (world-2), the places that make each zone worth exploring, redrawn to the art guide: Gullrest Light and
# the Wreck of the Marigold on the Saltwind Coast; the stilt huts of Reedmoor and Stiltwalk, the Drowned King and the Sunk Chapel in Mirefen;
# the Grandfather Cap, the Spore Shrine and the Rot's altar in Sporehollow. Each old cell keeps its place and size; the Sunk Chapel and the
# Rot's altar are new cells (the chapel and altar the other regions use are theirs to draw) with the same size and footing as the ones
# they stand in for, so the zones are laid out exactly as before. Run from art_src:  python3 art92_world2_landmarks.py [names]
from art92_world2_common import *
import art92_world2_props as PR

PROPS = load_props()
yyxx = lambda h, w: np.mgrid[0:h, 0:w]


def courses(c, mask, mat, x0, x1, y0, y1, h=4, dl=-0.22):
    """Stone courses on a wall: a darker line every h rows, and joints between blocks, staggered every other course."""
    yy, xx = yyxx(c.h, c.w)
    for y in range(y0, y1, h):
        c.add(mask & (yy == y), dl)
        off = 0 if (y // h) % 2 == 0 else 3
        for x in range(x0 + off, x1, 6): c.add(mask & (xx == x) & (yy > y) & (yy < y + h), dl * 0.8)


# ================================================================ the Saltwind Coast
def lighthouse():
    """Gullrest Light: a whitewashed stone tower on a knuckle of sea rock, banded in red, tapering up to an iron gallery and a lamp room
    whose great lamp burns bright behind its panes, under a red cap. Lit every night for two hundred years: the lamp gives the light."""
    w, h = 76, 150; c = Canvas(w, h, PAL, 81); yy, xx = yyxx(h, w)
    st = c.material('marble'); rd = c.material('cloth_red'); rk = c.material('slate'); ir = c.material('iron'); lt = c.material('fire')
    gl = c.material('light_warm'); cap = c.material('rust'); dk = c.material('ink'); sa = c.material('salt'); wd = c.material('wood')
    # the rock it stands on
    for (bx, by, rx, ry) in ((20, 136, 16, 10), (52, 137, 17, 10), (36, 131, 22, 10), (10, 142, 9, 5), (66, 142, 9, 5), (36, 143, 26, 5)):
        m = c.ellipse(bx, by, rx, ry) & (yy <= 147); c.sphere(m, rk, bx - rx * 0.4, by - ry * 0.5, rx * 1.2, ry * 1.2, amb=0.2)
    for (bx, by) in ((14, 141), (58, 140), (40, 143), (27, 139)):
        for (dx, dy, k) in ((0, 0, 3), (1, 0, 2), (0, 1, 1), (2, 1, 2)): c.step(bx + dx, by + dy, sa, k)
    # the keeper's store: a lean-to of planks against the rock, its roof tarred, a barrel beside it
    shed = c.rect(54, 116, 70, 134); c.m[shed] = wd; c.l[shed] = 0.50; c.l[shed & (xx >= 67)] = 0.32
    for x in range(55, 70, 3): c.l[shed & (xx == x)] -= 0.12
    sr = c.poly([(52, 117), (70, 110), (72, 113), (54, 120)]); c.m[sr] = dk; c.l[sr] = 0.55; c.l[sr & (yy <= 113)] = 0.75
    sd = c.rect(58, 124, 63, 134); c.m[sd] = dk; c.l[sd] = 0.3
    bar = c.ellipse(13, 130, 4, 5) & (yy <= 134); c.cylinder(bar, wd, 9, 17, amb=0.3)
    for y in (127, 132): c.l[bar & (yy == y)] -= 0.25
    # the tower: a tapering cylinder, lit from the left
    def half(y): return 9 + (y - 30) * (15 - 9) / (128 - 30)
    tower = np.zeros((h, w), bool)
    for y in range(30, 129):
        hw = half(y); tower[y, int(round(38 - hw)):int(round(38 + hw))] = True
    c.cylinder(tower, st, 23, 53, amb=0.3)
    for y0 in (52, 92):                                              # two red bands
        band = tower & (yy >= y0) & (yy < y0 + 12); c.m[band] = rd
    courses(c, tower, st, 22, 54, 32, 128, 5, -0.12)
    for (wy) in (44, 72, 104):                                       # small dark windows, deep in the wall
        win = c.rect(36, wy, 40, wy + 6); c.m[win] = dk; c.l[win] = 0.3; c.step(36, wy, dk, 3); c.step(37, wy, dk, 3)
    door = c.poly([(33, 128), (33, 120), (35, 117), (41, 117), (43, 120), (43, 128)]); c.m[door] = wd; c.l[door] = 0.36; c.l[door & (xx == 38)] = 0.22
    for (y, x0, x1) in ((128, 31, 46), (130, 29, 48)):              # steps up to the door
        s_ = c.rect(x0, y, x1, y + 2); c.m[s_] = st; c.l[s_] = 0.66; c.l[s_ & (yy == y + 1)] = 0.40
    # the gallery: a ledge and an iron rail
    ledge = c.rect(22, 28, 55, 31); c.m[ledge] = st; c.l[ledge] = 0.72; c.l[ledge & (yy == 30)] = 0.40
    rail = c.rect(23, 23, 54, 24); c.m[rail] = ir; c.l[rail] = 0.6
    for x in range(23, 55, 4): c.m[(yy >= 23) & (yy < 28) & (xx == x)] = ir; c.l[(yy >= 23) & (yy < 28) & (xx == x)] = 0.45
    # the lamp room: iron frame, glass panes lit from within, the lamp itself white-hot
    room = c.rect(28, 12, 49, 24); c.m[room] = gl; c.l[room] = 0.62
    c.l[room & (xx >= 44)] = 0.40
    for x in (28, 34, 41, 48): fr = room & (xx == x); c.m[fr] = ir; c.l[fr] = 0.4
    lamp = c.ellipse(38, 18, 3.2, 3.2); c.m[lamp] = lt; c.l[lamp] = 1.0
    # the cap: a cone in red-brown, a finial on top
    cone = c.poly([(26, 13), (38, 3), (51, 13)]); c.face(cone, cap, (-0.4, -0.8, 0.5), amb=0.3); c.l[cone & (xx > 38)] -= 0.22
    c.l[cone & (yy == 12)] -= 0.2
    fin = c.rect(37, 0, 39, 4); c.m[fin] = ir; c.l[fin] = 0.7
    return finish(c, (38, 146.5, 34, 3.0), steps={st: ([0.40, 0.56, 0.72], 1), rd: ([0.40, 0.60], 1), rk: ([0.30, 0.48, 0.66], 1), ir: ([0.50], 1),
                                                  lt: ([0.9], 4), gl: ([0.5], 1), cap: ([0.40, 0.60], 1), dk: ([0.4], 1), sa: ([0.5], 2), wd: ([0.3], 1)})


def shipwreck():
    """The Wreck of the Marigold: a merchantman run aground and broken in two, her stern gone. What is left lies listing on her keel,
    her bow lifted with its bowsprit, the broken end a cage of ribs standing over the dark hold, her mainmast snapped with a torn sail
    hanging from its yard, a gilt marigold on her bow, barnacles and weed along her keel, a crate and a barrel spilled from her. Her
    cargo was never claimed."""
    w, h = 150, 96; c = Canvas(w, h, PAL, 85); yy, xx = yyxx(h, w)
    wd = c.material('bark'); wl = c.material('bark_pale'); dk = c.material('ink'); sl = c.material('cloth_white'); go = c.material('gold')
    sa = c.material('salt'); wg = c.material('leaf_teal'); rp = c.material('wood_dark')
    X0, X1 = 26, 142
    def deck(x):                                                                # her sheer: the rail sweeping up to the bow
        t = np.clip((np.asarray(x, float) - X0) / (X1 - X0), 0, 1); return 54 - 20 * t ** 2.4
    def keel(x):                                                                # and her keel, rising to meet the stem
        t = np.clip((np.asarray(x, float) - 70) / (X1 - 70), 0, 1); return 88 - 30 * t ** 1.8
    hull = np.zeros((h, w), bool)
    for x in range(X0 - 8, X1 + 1):
        y0 = int(round(deck(x))); y1 = int(round(keel(x)))
        if y1 > y0: hull[y0:y1, x] = True
    r = random.Random(89)
    for y in range(0, h, 4):                                                     # the broken end: each strake snapped at its own length
        cut = X0 - 8 + r.choice([0, 2, 5, 8, 11, 3, 7])
        hull[y:y + 4, :cut] = False
    c.fill(hull, wd, 0.56)
    D = deck(xx); K = keel(xx); f = np.clip((yy - D) / np.maximum(1, K - D), 0, 1)
    c.l[hull] = (0.70 - 0.34 * f - 0.18 * np.clip((xx - 112) / 30, 0, 1))[hull]          # a rounded side: lit above, in shade below and toward the bow
    for k in range(1, 7):                                                        # strakes following the curve, converging at the stem
        line = hull & (np.abs(f - k / 7.0) < 0.5 / np.maximum(1, K - D)); c.l[line] -= 0.16
    c.l[hull & (yy <= D + 1)] = 0.80                                             # the rail catches the light
    for gx in (64, 80, 96):                                                      # a row of shuttered ports
        port = hull & (xx >= gx) & (xx < gx + 5) & (yy >= deck(gx) + 6) & (yy < deck(gx) + 10); c.m[port] = dk; c.l[port] = 0.25
    # the broken end: planking torn away, ribs standing over the dark hold
    torn = hull & (xx < X0 + 18 + 4 * np.sin(yy * 0.8) - 3 * np.cos(yy * 0.31)) & (yy > D + 2) & (yy < K - 4)
    c.m[torn] = dk; c.l[torn] = 0.18
    for k, x in enumerate(range(X0 - 3, X0 + 19, 7)):                            # ribs: heavy curved timbers of the hull's own wood, standing out of the hold
        top = int(deck(x)) - (10, 4, 7, 2)[k % 4]
        for y in range(top, int(keel(x)) - 2):
            f = (y - top) / max(1.0, keel(x) - top)
            bx = x - int(round(3.0 * (1.0 - f) ** 2))                            # each flares out toward the broken end, as the hull did
            for d, lv in enumerate((0.70, 0.56, 0.40)):                          # lit on its left, shaded on its right
                if 0 <= bx + d < w and (y > top or d == 0) and (y > top + 1 or d < 2):
                    c.m[y, bx + d] = wd; c.l[y, bx + d] = lv                     # 0.92.0: the snapped top steps down to the right, splintered, not capped
    ragged = grow(torn, 1) & ~torn & hull; c.l[ragged] = 0.88                    # splintered plank ends, pale
    # the gilt marigold on her bow
    for (dx, dy, k) in ((0, -1, 4), (-1, 0, 4), (1, 0, 3), (0, 1, 3), (0, 0, 2), (-1, -1, 3), (1, 1, 2), (1, -1, 3), (-1, 1, 3)):
        c.step(128 + dx, 44 + dy, go, k)
    for (px, py) in line_pts(139, 36, 149, 28):                                  # the bowsprit
        c.m[py, px] = wl; c.l[py, px] = 0.74; c.m[py + 1, px] = wl; c.l[py + 1, px] = 0.40
    # the snapped mainmast, its yard and the torn sail hanging down her side
    for (px, py) in line_pts(84, 50, 80, 8):
        for d in (0, 1, 2): c.m[py, px + d] = wl; c.l[py, px + d] = 0.80 - 0.20 * d
    for (dx, dy) in ((0, 0), (1, 0), (2, 1), (0, -1)): c.step(80 + dx, 7 + dy, wl, 4)
    for (px, py) in line_pts(62, 18, 104, 14):
        c.m[py, px] = rp; c.l[py, px] = 0.62; c.m[py + 1, px] = rp; c.l[py + 1, px] = 0.36
    sail = c.poly([(64, 19), (102, 15), (104, 24), (98, 21), (95, 34), (88, 28), (82, 44), (77, 31), (70, 38), (66, 27)])
    c.fill(sail, sl, 0.62); c.l[sail & (xx > 90)] = 0.46; c.l[sail & (xx < 70)] = 0.80
    for (hx, hy) in ((73, 24), (93, 22)): c.clear(c.ellipse(hx, hy, 1.6, 1.2) & sail)       # holes worn through it
    for (x0, y0, x1, y1) in ((80, 10, 40, 50), (83, 10, 136, 36)):              # what is left of her rigging
        for (px, py) in line_pts(x0, y0, x1, y1):
            if c.m[py, px] < 0: c.m[py, px] = rp; c.l[py, px] = 0.45
    # barnacles and weed along her keel
    for (bx, by) in ((44, 84), (62, 85), (84, 84), (104, 80), (118, 74), (130, 66)):
        for (dx, dy, k) in ((0, 0, 3), (1, 0, 2), (0, 1, 1), (2, 1, 2)): c.step(bx + dx, by + dy, sa, k)
    kl = hull & ~np.roll(hull, -1, 0)
    for (y, x) in zip(*np.nonzero(kl)):
        if (x // 3) % 2 == 0: c.m[y, x] = wg; c.l[y, x] = 0.4; c.m[y - 1, x] = wg; c.l[y - 1, x] = 0.62
    # spilled from her: a barrel and a crate in the sand
    bar = c.ellipse(16, 85, 5, 5.5); c.cylinder(bar, rp, 11, 21, amb=0.3)
    for y in (82, 88): c.l[bar & (yy == y)] -= 0.25
    crate = c.rect(2, 80, 11, 90); c.m[crate] = wl; c.l[crate] = 0.6; c.l[crate & (xx >= 9)] = 0.36; c.l[crate & (yy == 80)] = 0.82
    for (px, py) in line_pts(2, 90, 10, 80): c.m[py, px] = wl; c.l[py, px] = 0.40
    return finish(c, (80, 89.0, 66, 4.5), steps={wd: ([0.30, 0.42, 0.56, 0.68], 1), wl: ([0.40, 0.56, 0.72], 1), dk: ([0.3], 1), sl: ([0.52, 0.70], 2),
                                                 go: ([0.5], 3), sa: ([0.5], 2), wg: ([0.5], 1), rp: ([0.40, 0.56], 1)})


def sunken_head():
    """The Drowned King: the head of a fallen giant's statue, sunk to the chin in the fen. A face carved in the round: a heavy brow over
    deep sockets, the lids closed as if he sleeps, a long nose, cheekbones, set lips; a tarnished crown slipping over his left brow, moss
    running down from it and lichen on the lit side of his skull, a crack across his cheek, reeds round his jaw, still water at his chin
    and, beside him, the hilt of his stone sword standing out of the water."""
    w, h = 90, 78; c = Canvas(w, h, PAL, 87); yy, xx = yyxx(h, w)
    st = c.material('stone'); ms = c.material('grass_swamp'); go = c.material('brass'); wa = c.material('water_swamp'); rd = c.material('reed')
    li = c.material('leaf'); gm = c.material('cloth_purple')
    def g(cx, cy, sx, sy): return np.exp(-((xx - cx) ** 2 / (2.0 * sx * sx) + (yy - cy) ** 2 / (2.0 * sy * sy)))
    # 0.92.0: the head as a height field, so the light finds every carved form (was flat planes)
    skull = c.ellipse(46, 40, 26, 28); jaw = c.ellipse(46, 54, 20, 15); ears = c.ellipse(20, 45, 3.5, 7) | c.ellipse(72, 45, 3.5, 7)
    head = (skull | jaw | ears) & (yy < 70)
    q = np.clip(1 - ((xx - 46) / 27.0) ** 2 - ((yy - 44) / 32.0) ** 2, 0, 1)
    hm = 22 * np.sqrt(q)
    hm += 3.2 * g(46, 34, 11, 1.8)                                              # the brow ridge
    for ex in (37, 55):
        hm -= 4.6 * g(ex, 39.5, 4.2, 2.8)                                       # deep sockets...
        hm += 2.6 * g(ex, 40.5, 3.2, 1.3)                                       # ...and the closed lids in them
    for y in range(36, 52): hm += (2.0 + 3.6 * (y - 36) / 15.0) * g(46, y, 2.2, 1.0) * 0.55     # the long nose, standing out more toward its tip
    hm += 3.0 * g(46, 51, 3.0, 2.0) + 1.4 * g(43, 52.5, 1.6, 1.2) + 1.4 * g(49, 52.5, 1.6, 1.2)
    hm += 2.2 * g(31, 48, 4.5, 4.0) + 2.2 * g(61, 48, 4.5, 4.0)                 # cheekbones
    hm += 1.6 * g(46, 57.2, 5.0, 1.1) + 1.8 * g(46, 60.0, 4.4, 1.2) - 1.8 * g(46, 58.6, 5.4, 0.6)       # the set lips and the line between
    hm += 2.4 * g(46, 66, 6.0, 3.0)                                             # the chin
    hm -= 1.2 * g(20, 45, 1.5, 4) + 1.2 * g(72, 45, 1.5, 4)                     # the hollows of the ears
    c.height(head, st, hm, strength=1.25, amb=0.20)
    c.add(head & (yy == 39) & (np.abs(xx - 37) <= 2), -0.30); c.add(head & (yy == 39) & (np.abs(xx - 55) <= 2), -0.30)   # the lash lines of the closed eyes
    c.add(head & (yy == 58) & (np.abs(xx - 46) <= 4), -0.30)                    # the mouth
    for (x0, y0, x1, y1) in ((64, 30, 67, 41), (67, 41, 63, 52), (63, 52, 65, 58)):          # a crack across his cheek
        for (px, py) in line_pts(x0, y0, x1, y1):
            if head[py, px]: c.l[py, px] = 0.08
    lich = head & (c.ellipse(27, 33, 3.5, 2.2) | c.ellipse(23, 40, 2.2, 3.2) | c.ellipse(33, 29, 2.5, 1.5) | c.ellipse(25, 51, 2, 1.6))   # lichen on the lit side of his skull
    c.m[lich] = li; c.l[lich] = 0.62
    wl_ = head & (yy >= 64 + 1.5 * np.sin(xx * 0.7))                                          # weed and slime where the water has stood
    c.m[wl_] = ms; c.l[wl_] = 0.50
    # the crown, slipping over his left brow, tarnished: a band with five points, the back of the ring showing dark between them
    def band_y(x): return int(round(27.0 - (x - 18) * 0.16))                                  # tilted: low over his left brow
    for x in range(24, 68):                                                                   # the back of the ring, seen over the front
        for y in range(band_y(x) - 6, band_y(x) - 4):
            if not head[y, x]: c.m[y, x] = go; c.l[y, x] = 0.30
    for k, px in enumerate((21, 32, 44, 56, 67)):
        b0 = band_y(px) - 1; tip = b0 - (10 if k == 2 else 8)
        for y in range(tip, b0 + 1):
            half = int(round(4 * (y - tip) / max(1, b0 - tip)))
            for x in range(px - half, px + half + 1):
                c.m[y, x] = go; c.l[y, x] = 0.74 if x <= px else 0.50                        # each point lit on its left face
        orb = c.ellipse(px, tip - 1.5, 1.7, 1.7); c.fill(orb, go, 0.62); c.l[orb & (yy <= tip - 2) & (xx <= px)] = 0.86
    for x in range(17, 72):
        y0 = band_y(x)
        for y in range(y0 - 1, y0 + 3):
            c.m[y, x] = go; c.l[y, x] = (0.80, 0.62, 0.62, 0.40)[y - y0 + 1] - (0.12 if x > 52 else 0.0)   # a lit bead along its top, its lower edge in shade
    for gx in (32, 44, 56):                                                                   # three dull gems still in their settings
        gy = band_y(gx)
        for (dx, dy, sk) in ((0, 0, 3), (1, 0, 2), (0, 1, 2), (1, 1, 1)): c.step(gx + dx, gy + dy, gm, sk)
    # moss running down from the crown
    for (x, ln) in ((19, 14), (21, 9), (24, 18), (27, 7), (61, 10), (64, 16), (67, 8)):
        y_top = band_y(x) + 3
        for k in range(ln):
            y = y_top + k
            if 0 <= y < h and head[y, x]: c.m[y, x] = ms; c.l[y, x] = 0.70 if k < ln - 2 else 0.50
            if 0 <= y < h and head[y, x + 1] and k < ln - 4: c.m[y, x + 1] = ms; c.l[y, x + 1] = 0.58
    # the hilt of his stone sword, standing out of the fen at his right hand: pommel, grip and crossguard
    grip = c.rect(83, 48, 86, 70); c.cylinder(grip, st, 83, 86, amb=0.25)
    for y in range(50, 60, 3): c.l[grip & (yy == y)] -= 0.18                                # the binding of the grip
    guard = c.rrect(77, 58, 91, 61, 1); c.face(guard, st, (-0.3, -0.8, 0.6), amb=0.25); c.l[guard & (yy == 60)] -= 0.22
    pom = c.ellipse(84.5, 46, 2.6, 2.4); c.sphere(pom, st, 83.5, 45, 3, 3, amb=0.25)
    # the still water at his chin, a pale ripple line where it meets the stone
    water = c.ellipse(45, 72, 43, 6) & (yy >= 67)
    c.m[water] = wa; c.l[water] = 0.45; c.l[water & (yy >= 74)] = 0.32
    rip = water & (yy == 67) | (water & (yy == 69) & ((xx < 14) | (xx > 76)))
    c.l[rip] = 0.9
    for (x0, ht) in ((5, 12), (8, 16), (11, 10), (73, 9), (15, 8)):                         # reeds round his jaw
        for y in range(73 - ht, 74): c.m[y, x0] = rd; c.l[y, x0] = 0.78 if y < 73 - ht + 3 else 0.52
    return finish(c, (45, 74.5, 40, 3.0), steps={st: ([0.34, 0.50, 0.66, 0.82], 1), ms: ([0.6], 3), go: ([0.38, 0.56, 0.74], 1), wa: ([0.40, 0.80], 2),
                                                 rd: ([0.6], 2), li: ([0.6], 3)}, min_patch=3)


def stilt_hut():
    """A Mirefen house on stilts: a steep cap of reed thatch, plank walls dark with damp, a window lit warm from inside, a ladder from its
    porch down to the water, nets drying on a pole, and the stilts braced against each other where they go into the fen."""
    w, h = 80, 96; c = Canvas(w, h, PAL, 83); yy, xx = yyxx(h, w)
    pk = c.material('wood_dark'); th = c.material('grass_steppe'); po = c.material('bark_dark'); gl = c.material('light_warm'); dk = c.material('ink')
    rd = c.material('reed'); nt = c.material('cloth_brown'); wa = c.material('water_swamp')
    # the stilts, braced in pairs, each with a ripple where it goes into the water
    for x in (20, 34, 48, 60):
        s_ = c.rect(x, 54, x + 3, 92); c.cylinder(s_, po, x, x + 3, amb=0.25)
    for (x0, y0, x1, y1) in ((23, 62, 34, 78), (34, 62, 23, 78), (51, 62, 60, 78), (60, 62, 51, 78)):
        for (px, py) in line_pts(x0, y0, x1, y1): c.m[py, px] = po; c.l[py, px] = 0.5
    for x in (20, 34, 48, 60):
        r_ = c.ellipse(x + 1.5, 92, 4, 1.2) & ~c.ellipse(x + 1.5, 92, 2.4, 0.6) & (yy == 92); c.m[r_] = wa; c.l[r_] = 0.9
    # the porch: planks, the near edge in shade
    plat = c.rect(14, 52, 68, 56); c.m[plat] = pk; c.l[plat] = 0.7; c.l[plat & (yy >= 54)] = 0.42
    for x in range(14, 68, 5): c.l[plat & (xx == x) & (yy < 54)] -= 0.16
    # the plank walls, the door dark, the window lit warm from inside
    wall = c.rect(18, 30, 58, 52); c.m[wall] = pk; c.l[wall] = 0.52; c.l[wall & (xx < 22)] = 0.66; c.l[wall & (xx >= 54)] = 0.36
    for y in range(32, 52, 4): c.l[wall & (yy == y)] -= 0.14
    door = c.rect(23, 36, 30, 52); c.m[door] = dk; c.l[door] = 0.4
    win = c.rect(38, 37, 47, 44); c.m[win] = gl; c.l[win] = 0.7; c.l[win & (xx == 42)] = 0.45
    sill = c.rect(37, 44, 48, 45); c.m[sill] = pk; c.l[sill] = 0.7
    # the steep thatch, laid in rows, its eave ragged, the ridge poles crossed at the top
    roof = c.poly([(10, 33), (38, 4), (66, 33), (60, 35), (16, 35)])
    c.fill(roof, th, 0.5); c.l[roof & (xx < 38 - (yy - 4) * 0.2)] = 0.66; c.l[roof & (xx > 44)] = 0.34
    for y in range(9, 35, 5):
        c.l[roof & (yy == y)] -= 0.18
    for x in range(16, 61, 4): c.m[35, x] = th; c.l[35, x] = 0.3
    for (x0, y0, x1, y1) in ((36, 6, 32, 0), (40, 6, 44, 0)):
        for (px, py) in line_pts(x0, y0, x1, y1): c.m[py, px] = po; c.l[py, px] = 0.6
    # the ladder from the porch down to the water
    for x in (6, 11):
        for (px, py) in line_pts(x + 6, 53, x, 91): c.m[py, px] = po; c.l[py, px] = 0.55
    for k, y in enumerate(range(58, 91, 6)):
        x0 = 12 - (y - 53) * 6 // 38; c.m[(yy == y) & (xx >= x0) & (xx <= x0 + 5)] = po; c.l[(yy == y) & (xx >= x0) & (xx <= x0 + 5)] = 0.62
    # nets drying on a pole
    pole = c.rect(70, 20, 72, 52); c.cylinder(pole, po, 70, 72)
    net = c.poly([(62, 22), (71, 22), (71, 40), (66, 46), (62, 38)])
    c.m[net] = nt; c.l[net] = 0.62; c.l[net & (xx >= 68)] = 0.46                        # 0.92.0: the net hangs full, its mesh drawn darker on it (an open lattice
    c.l[net & (((xx + yy) % 3 == 0) | ((xx - yy) % 3 == 0))] -= 0.22                   # filled its holes with outline and read as dither)
    # reeds about the stilts
    for (x0, ht) in ((2, 9), (4, 12), (66, 10), (70, 13), (74, 8), (28, 7), (44, 8)):
        for y in range(93 - ht, 93): c.m[y, x0] = rd; c.l[y, x0] = 0.75 if y < 93 - ht + 3 else 0.5
    return finish(c, (40, 93.5, 34, 2.6), steps={pk: ([0.40, 0.56], 1), th: ([0.38, 0.54, 0.70], 1), po: ([0.40, 0.56], 1), gl: ([0.55], 1),
                                                 dk: ([0.4], 1), rd: ([0.6], 2), nt: ([0.34, 0.52], 1), wa: ([0.8], 6)})


def giant_cap():
    """The Grandfather Cap: a mushroom older than the forest round it, its violet cap spread wide and spotted pale, the gills underneath
    glowing lilac, its great stalk hollowed into a home: a round door with a lantern beside it, a round window lit warm, a few steps
    up, and younger caps sprouting from the stalk. Someone lives in the stalk."""
    w, h = 148, 146; c = Canvas(w, h, PAL, 91); yy, xx = yyxx(h, w)
    cp = c.material('cloth_purple'); gl = c.material('magic_violet'); stl = c.material('fur_cream'); wd = c.material('wood'); dk = c.material('ink')
    wn = c.material('light_warm'); lt = c.material('fire'); tl = c.material('magic_teal'); cu = c.material('copper'); ir = c.material('iron')
    # the great stalk, flaring into roots that grip the ground
    stalk = c.poly([(58, 56), (90, 56), (92, 120), (100, 136), (108, 142), (40, 142), (48, 136), (56, 120)])
    c.cylinder(stalk, stl, 42, 106, amb=0.28)
    for (x0, y0, x1, y1) in ((52, 136, 34, 143), (96, 136, 116, 143), (60, 140, 50, 144), (88, 140, 100, 144)):
        for (px, py) in line_pts(x0, y0, x1, y1):
            for d in (0, 1): c.m[py - d, px] = stl; c.l[py - d, px] = 0.62 - 0.22 * d
    for y in range(70, 132, 9): c.l[stalk & (yy == y) & (np.abs(xx - 74) < 15)] -= 0.08
    # the round door, its frame and latch, the steps up to it
    door = (c.rect(66, 124, 80, 140) | c.ellipse(73, 124, 7, 6)) & (yy < 140)
    c.m[door] = wd; c.l[door] = 0.42; c.l[door & (xx == 73)] = 0.26; c.l[door & (xx < 69)] = 0.56
    fr = grow(door, 1) & ~door & (yy < 140); c.m[fr] = wd; c.l[fr] = 0.72
    c.step(77, 132, ir, 4); c.step(78, 132, ir, 3)
    for (y, x0, x1) in ((140, 64, 83), (142, 62, 85)):
        stp = c.rect(x0, y, x1, y + 2); c.m[stp] = stl; c.l[stp] = 0.7; c.l[stp & (yy == y + 1)] = 0.44
    win = c.ellipse(73, 100, 5, 5); c.m[win] = wn; c.l[win] = 0.7; c.l[win & ((xx == 73) | (yy == 100))] = 0.4
    wfr = grow(win, 1) & ~win; c.m[wfr] = wd; c.l[wfr] = 0.6
    post = c.rect(88, 120, 90, 140); c.m[post] = wd; c.l[post] = 0.55
    lan = c.rect(87, 116, 92, 121); c.m[lan] = ir; c.l[lan] = 0.4; fl = c.rect(88, 117, 91, 120); c.m[fl] = lt; c.l[fl] = 0.95
    # younger caps sprouting from the stalk, each on a short stem, its gills glowing
    for (sx, sy, rx, mat) in ((52, 92, 7, cu), (95, 108, 6, cp), (93, 84, 5, cu)):
        st_ = c.rect(sx - 1, sy, sx + 2, sy + 6) if sx < 74 else c.rect(sx - 2, sy, sx + 1, sy + 6)
        c.m[st_] = stl; c.l[st_] = 0.55
        cap = c.ellipse(sx, sy, rx, rx * 0.55) & (yy <= sy + 1); c.sphere(cap, mat, sx - rx * 0.4, sy - 3, rx + 2, rx * 0.8, amb=0.2)
        g = c.ellipse(sx, sy + 1.5, rx - 1, 1.2) & ~cap & (yy >= sy + 1); c.m[g] = gl; c.l[g] = 0.6
    # the cap: wide, violet, lit from the top left; the gills beneath it glowing, in shadow near the stalk
    capm = c.ellipse(74, 54, 72, 50) & (yy <= 56)
    c.sphere(capm, cp, 50, 10, 80, 54, amb=0.2)
    gills = c.ellipse(74, 56, 68, 7) & (yy >= 55) & ~capm
    c.m[gills] = gl; c.l[gills] = 0.62; c.l[gills & (yy >= 59)] = 0.42; c.l[gills & (np.abs(xx - 74) < 17)] = 0.3
    for x in range(10, 140, 4): c.l[gills & (xx == x)] -= 0.14
    spots = [(40, 22, 7, 4.5), (66, 12, 6, 3.6), (92, 18, 6.5, 4), (118, 32, 5, 3.4), (22, 40, 5, 3.2), (56, 36, 5, 3), (84, 38, 4.5, 2.8), (108, 48, 4, 2.4), (30, 52, 3.5, 2)]
    for (sx, sy, rx, ry) in spots:
        m = c.ellipse(sx, sy, rx, ry) & capm; c.m[m] = stl; c.l[m] = 0.88; c.l[m & c.ellipse(sx + rx * 0.4, sy + ry * 0.5, rx * 0.7, ry * 0.6)] = 0.64
    # glowcaps in the grass at its foot
    for (gx, gy) in ((30, 140), (36, 142), (112, 141), (118, 139)):
        m = c.ellipse(gx, gy, 2.4, 1.5); c.m[m] = tl; c.l[m] = 0.85; c.m[gy + 1, gx] = stl; c.l[gy + 1, gx] = 0.5
    return finish(c, (74, 143.5, 46, 3.2), steps={cp: ([0.30, 0.46, 0.62, 0.80], 1), gl: ([0.36, 0.56], 1), stl: ([0.38, 0.56, 0.72], 1), wd: ([0.35, 0.50, 0.66], 1),
                                                  dk: ([0.4], 1), wn: ([0.55], 1), lt: ([0.9], 4), tl: ([0.6], 3), cu: ([0.36, 0.56], 1), ir: ([0.5], 1)})


def spore_shrine():
    """The Spore Shrine: an old stone gateway on a stepped dais, two pillars and a cracked lintel, an idol between them so grown over
    with caps and glowing spore-heads that its face is gone, pale mycelium hanging from the lintel. Whatever was worshiped here, the spores won."""
    w, h = 86, 84; c = Canvas(w, h, PAL, 93); yy, xx = yyxx(h, w)
    st = c.material('stone_warm'); ms = c.material('moss_fungal'); tl = c.material('magic_teal'); vi = c.material('cloth_purple'); cr = c.material('fur_cream'); gv = c.material('magic_violet')
    for (y0, x0, x1) in ((72, 4, 82), (66, 10, 76)):                                       # the dais: two broad steps
        top = c.rect(x0, y0, x1, y0 + 3); c.m[top] = st; c.l[top] = 0.72
        face = c.rect(x0, y0 + 3, x1, y0 + 7 if y0 == 66 else y0 + 9); c.m[face] = st; c.l[face] = 0.44
        for x in range(x0 + 6, x1, 10): c.l[face & (xx == x)] = 0.28
    for (px0, px1) in ((16, 26), (60, 70)):                                                  # the pillars
        pil = c.rect(px0, 20, px1, 66); c.cylinder(pil, st, px0, px1, amb=0.3)
        for y in range(26, 66, 8): c.l[pil & (yy == y)] -= 0.18
        cap_ = c.rect(px0 - 2, 18, px1 + 2, 22); c.m[cap_] = st; c.l[cap_] = 0.70; c.l[cap_ & (yy == 21)] = 0.42
    lint = c.poly([(10, 10), (76, 8), (76, 18), (10, 18)]); c.m[lint] = st; c.l[lint] = 0.62; c.l[lint & (yy >= 15)] = 0.40; c.l[lint & (yy <= 10)] = 0.80
    for (px, py) in line_pts(46, 8, 43, 18): c.l[py, px] = 0.12                             # the crack through it
    # the idol, swallowed by fungus
    idol = c.poly([(36, 66), (36, 40), (40, 34), (46, 34), (50, 40), (50, 66)]); c.cylinder(idol, st, 36, 50, amb=0.25)
    for (sx, sy, rx, mat) in ((43, 34, 8, vi), (38, 46, 5, vi), (49, 52, 5, vi), (40, 60, 4, vi)):
        cap = c.ellipse(sx, sy, rx, rx * 0.6) & (yy <= sy + 1); c.sphere(cap, mat, sx - rx * 0.4, sy - 3, rx + 2, rx * 0.9, amb=0.2)
        g = c.ellipse(sx, sy + 1.5, rx - 1, 1.2) & ~cap & (yy >= sy + 1); c.m[g] = gv; c.l[g] = 0.6
    for (gx, gy) in ((36, 52), (51, 44), (45, 62), (33, 64), (54, 64), (22, 64), (64, 64), (14, 70), (72, 70)):     # glowing spore-heads
        m = c.ellipse(gx, gy, 1.8, 1.8); c.m[m] = tl; c.l[m] = 0.9; c.l[m & c.ellipse(gx + 0.6, gy + 0.6, 1.0, 1.0)] = 0.6
    for (mx, my, rx) in ((14, 17, 5), (70, 16, 6), (28, 70, 7), (58, 70, 6)):                # moss on the stones
        m = c.ellipse(mx, my, rx, rx * 0.4) & (c.m >= 0); c.m[m] = ms; c.l[m] = 0.80; c.l[m & (yy > my)] = 0.60
    for (x, ln) in ((20, 10), (24, 6), (34, 8), (52, 12), (58, 7), (66, 9)):                 # mycelium hanging from the lintel
        for k in range(ln):
            if c.m[18 + k, x] < 0 or k < 2: c.m[18 + k, x] = cr; c.l[18 + k, x] = 0.6 if k < ln - 1 else 0.8
    return finish(c, (43, 81.0, 40, 2.8), steps={st: ([0.36, 0.52, 0.68], 1), ms: ([0.7], 5), tl: ([0.7], 3), vi: ([0.36, 0.56], 1), cr: ([0.7], 2), gv: ([0.5], 2)})


def rot_altar():
    """The Rot's altar, where the spore priests make their offerings: a stepped block of black stone gone soft with rot, shelf fungi
    stacked up its sides, a basin on top brimming with violet ooze that glows, caps sprouting at its corners and mycelium over all."""
    w, h = 104, 80; c = Canvas(w, h, PAL, 95); yy, xx = yyxx(h, w)
    st = c.material('basalt'); sh = c.material('copper'); oz = c.material('magic_violet'); vi = c.material('cloth_purple'); cr = c.material('fur_cream'); tl = c.material('magic_teal')
    for (y0, x0, x1, fh) in ((62, 6, 98, 12), (48, 16, 88, 14), (34, 28, 76, 14)):            # three steps, each top lit, each face in shade
        top = c.rect(x0, y0, x1, y0 + 3); c.m[top] = st; c.l[top] = 0.70
        face = c.rect(x0, y0 + 3, x1, y0 + fh); c.m[face] = st; c.l[face] = 0.42; c.l[face & (xx >= x1 - 4)] = 0.30
        mid = y0 + 3 + (fh - 3) // 2
        c.l[face & (yy == mid)] = 0.30                                                      # 0.92.0: laid in two courses of blocks, the joints staggered
        for x in range(x0 + 7, x1 - 2, 9): c.l[face & (xx == x) & (yy < mid)] = 0.26
        for x in range(x0 + 3, x1 - 2, 9): c.l[face & (xx == x) & (yy > mid)] = 0.26
        # a stair climbs the middle of each face, worn pale at the treads
        sx0, sx1 = 45, 59
        stair = face & (xx >= sx0) & (xx <= sx1)
        c.l[stair] = 0.50
        for y in range(y0 + 3, y0 + fh):
            if (y - y0 - 3) % 3 == 0: c.l[stair & (yy == y)] = 0.66
        c.l[stair & ((xx == sx0) | (xx == sx1))] = 0.30
    basin = c.rect(36, 24, 68, 35); c.m[basin] = st; c.l[basin] = 0.56; c.l[basin & (yy <= 25)] = 0.74; c.l[basin & (xx >= 64)] = 0.36
    ooze = c.ellipse(52, 25.5, 13, 2.2); c.m[ooze] = oz; c.l[ooze] = 0.8; c.l[ooze & (yy >= 26)] = 0.6
    for (dx, ln) in ((42, 7), (61, 5)):                                                       # ooze running down the basin
        for k in range(ln): c.m[27 + k, dx] = oz; c.l[27 + k, dx] = 0.62 if k < ln - 1 else 0.8
    for y in range(27, 76):                                                                   # 0.92.0: and spilling down the stair in a glowing rill, step by step
        x = 52 + int(round(1.4 * math.sin(y * 0.33)))
        c.m[y, x - 1:x + 2] = oz; c.l[y, x - 1] = 0.84; c.l[y, x] = 0.74; c.l[y, x + 1] = 0.60
    pool = c.ellipse(52, 75.5, 9, 2.2); c.m[pool] = oz; c.l[pool] = 0.66; c.l[pool & (yy <= 75) & (xx < 54)] = 0.84
    for (sx, sy, sw) in ((8, 66, 7), (20, 69, 6), (88, 66, 7), (18, 52, 6), (80, 53, 6), (30, 38, 5), (72, 40, 5)):     # shelf fungi
        sm = c.poly([(sx, sy + 2), (sx + 1, sy), (sx + sw, sy), (sx + sw + 1, sy + 2)]); c.m[sm] = sh; c.l[sm] = 0.72; c.l[sm & (yy == sy + 2)] = 0.40
    for (sx, sy, rx) in ((10, 60, 5), (94, 60, 5), (30, 46, 4), (74, 46, 4)):                  # caps at the corners
        stp = c.rect(sx, sy + 1, sx + 2, sy + 4); c.m[stp] = cr; c.l[stp] = 0.6
        cap = c.ellipse(sx + 1, sy, rx, rx * 0.6) & (yy <= sy + 1); c.sphere(cap, vi, sx - rx * 0.3, sy - 3, rx + 2, rx, amb=0.2)
    for (gx, gy) in ((38, 60), (66, 61), (34, 74), (24, 74), (84, 74), (70, 74)):              # glowing spore-heads
        m = c.ellipse(gx, gy, 1.6, 1.6); c.m[m] = tl; c.l[m] = 0.9
    for (pts) in ([(16, 49), (22, 56), (20, 62)], [(86, 49), (82, 57), (84, 62)], [(30, 35), (34, 42), (32, 48)],      # mycelium over the stone,
                  [(44, 73), (38, 70), (30, 71)], [(61, 73), (67, 69), (76, 71)], [(44, 59), (40, 56)], [(60, 58), (65, 55)]):  # spreading from the rill
        for (px, py) in curve_pts(pts): c.m[py, px] = cr; c.l[py, px] = 0.5
    return finish(c, (52, 76.0, 48, 3.0), steps={st: ([0.34, 0.50, 0.64], 1), sh: ([0.5], 2), oz: ([0.7], 2), vi: ([0.36, 0.56], 1), cr: ([0.55], 1), tl: ([0.7], 3)})


# ================================================================ Mirefen's chapel
def sunk_chapel():
    """The Sunk Chapel: a stone chapel the fen is swallowing. It leans, its foot in black water and reeds, moss up its walls; the roof
    has fallen in on one side, its rafters bare; the bell tower still stands, bell and all, and the tall windows are dark."""
    w, h = 116, 116; c = Canvas(w, h, PAL, 97); yy, xx = yyxx(h, w)
    st = c.material('stone_warm'); rf = c.material('slate'); bm = c.material('bark_dark'); dk = c.material('ink'); ms = c.material('grass_swamp')
    go = c.material('brass'); wa = c.material('water_swamp'); rd = c.material('reed')
    nave = c.rect(14, 54, 86, 104); c.m[nave] = st; c.l[nave] = 0.54; c.l[nave & (xx < 18)] = 0.70; c.l[nave & (xx >= 82)] = 0.38
    for y in range(58, 104, 6): c.l[nave & (yy == y)] -= 0.12
    for y in range(58, 104, 6):
        for x in range(16 + (3 if (y // 6) % 2 else 0), 86, 8): c.l[nave & (xx == x) & (yy > y) & (yy < y + 6)] -= 0.10
    gable = c.poly([(10, 56), (50, 26), (90, 56)]); c.m[gable] = st; c.l[gable] = 0.60; c.l[gable & (xx > 50)] = 0.44
    # the roof: slate on the left slope; fallen in on the right, the rafters bare against the dark
    roofl = c.poly([(8, 57), (50, 24), (52, 28), (14, 58)]); c.m[roofl] = rf; c.l[roofl] = 0.66; c.l[roofl & (yy > 45)] = 0.52
    hole = c.poly([(53, 33), (84, 55), (60, 55)]); c.m[hole] = dk; c.l[hole] = 0.2
    for k in range(4):
        for (px, py) in line_pts(55 + k * 7, 35 + k * 5, 58 + k * 7, 55): c.m[py, px] = bm; c.l[py, px] = 0.5
    for (px, py) in line_pts(51, 27, 88, 54): c.m[py, px] = bm; c.l[py, px] = 0.62; c.m[py + 1, px] = bm; c.l[py + 1, px] = 0.38
    rose = c.ellipse(36, 44, 5, 5); c.m[rose] = dk; c.l[rose] = 0.3                         # the rose window in the gable, its tracery still standing
    for (dx, dy) in ((0, -4), (0, 4), (-4, 0), (4, 0), (-3, -3), (3, 3), (-3, 3), (3, -3), (0, 0)):
        c.m[44 + dy, 36 + dx] = st; c.l[44 + dy, 36 + dx] = 0.66
    rim_r = grow(rose, 1) & ~rose; c.m[rim_r] = st; c.l[rim_r] = 0.74
    # tall windows, dark, with pointed heads; the door
    for (wx) in (22, 38, 66):
        win = (c.rect(wx, 66, wx + 6, 82) | c.ellipse(wx + 3, 66, 3, 4)) & (yy < 82); c.m[win] = dk; c.l[win] = 0.3
        sill = c.rect(wx - 1, 82, wx + 7, 83); c.m[sill] = st; c.l[sill] = 0.74
    door = (c.rect(48, 84, 58, 104) | c.ellipse(53, 84, 5, 6)) & (yy < 104); c.m[door] = dk; c.l[door] = 0.3
    # the bell tower on the right, its bell hanging in the open belfry
    tower = c.rect(86, 30, 104, 104); c.m[tower] = st; c.l[tower] = 0.50; c.l[tower & (xx >= 100)] = 0.36; c.l[tower & (xx <= 87)] = 0.64
    for y in range(34, 104, 6): c.l[tower & (yy == y)] -= 0.12
    belfry = c.rect(89, 36, 101, 48); c.m[belfry] = dk; c.l[belfry] = 0.25
    bell = c.poly([(93, 39), (97, 39), (99, 46), (91, 46)]); c.m[bell] = go; c.l[bell] = 0.62; c.l[bell & (xx >= 96)] = 0.40
    spire = c.poly([(84, 31), (95, 12), (106, 31)]); c.m[spire] = rf; c.l[spire] = 0.62; c.l[spire & (xx > 95)] = 0.40
    # moss creeping up from the water, ivy down the tower
    for x in range(14, 105):
        ht = 6 + int(4 * math.sin(x * 0.37)) + int(3 * math.sin(x * 0.13))
        for y in range(104 - ht, 104):
            if c.m[y, x] >= 0 and c.m[y, x] != dk: c.m[y, x] = ms; c.l[y, x] = 0.62 if y > 104 - ht + 1 else 0.78
    for (x, ln) in ((88, 22), (92, 14), (102, 26), (16, 12), (30, 8), (46, 18), (62, 10), (76, 20)):
        for k in range(ln):
            y = 50 + k
            if c.m[y, x] >= 0: c.m[y, x] = ms; c.l[y, x] = 0.70
    # lean: the whole chapel tips to the right as the fen takes it (each row shifted, drawn so, not turned at runtime)
    m2 = np.full_like(c.m, -1); l2 = np.zeros_like(c.l)
    for y in range(h):
        sh = int(round((104 - y) * 0.06)) if y < 104 else 0
        m2[y] = np.roll(c.m[y], sh); l2[y] = np.roll(c.l[y], sh)
        if sh > 0: m2[y, :sh] = -1
    c.m = m2; c.l = l2
    # its foot in black water, reeds standing in it
    water = c.ellipse(58, 108, 56, 6) & (yy >= 103)
    c.m[water] = wa; c.l[water] = 0.40; c.l[water & (yy == 103)] = 0.86; c.l[water & (yy >= 110)] = 0.28
    for (x0, ht) in ((4, 12), (7, 16), (10, 10), (100, 12), (106, 17), (110, 11), (40, 8), (74, 9)):
        for y in range(109 - ht, 110): c.m[y, x0] = rd; c.l[y, x0] = 0.78 if y < 109 - ht + 3 else 0.52
    return finish(c, (58, 111.5, 50, 3.0), steps={st: ([0.34, 0.48, 0.62], 1), rf: ([0.45, 0.60], 1), bm: ([0.45, 0.58], 1), dk: ([0.35], 1), ms: ([0.66, 0.74], 3),
                                                  go: ([0.5], 2), wa: ([0.40, 0.80], 2), rd: ([0.6], 2)})



PIECES = {'lm_lighthouse': lighthouse, 'lm_shipwreck': shipwreck, 'lm_stilt_hut': stilt_hut, 'lm_sunken_head': sunken_head, 'lm_sunk_chapel': sunk_chapel,
          'lm_giant_cap': giant_cap, 'lm_spore_shrine': spore_shrine, 'lm_rot_altar': rot_altar}
NEW = {'lm_sunk_chapel': ('lm_chapel', {}), 'lm_rot_altar': ('lm_altar', {'light': 'magic'})}      # new cells: the entry they stand in for (same size and footing), extra fields


LM_BAND_Y = BAND_Y + 90                  # the landmarks' new cells, under the props' row of new cells in the world-2 band


def install(only=None):
    props = load_props()
    bfile = '/home/claude/ag/base94/tcg-tamer/' + ATLAS_PATH; before = Image.open(bfile).convert('RGBA') if os.path.exists(bfile) else None
    band = Band(0, LM_BAND_Y); made = {}
    for k in NEW: made[k] = PIECES[k](); band.place(k, *made[k].size)
    atlas = open_atlas(ATLAS_PATH, band.bottom() + 1)
    pairs = []
    for k, fn in PIECES.items():
        if only and k not in only: continue
        im = made[k] if k in made else fn()
        if k in NEW:
            tmpl, extra = NEW[k]; x, y = band.places[k]
            props[k] = prop_entry(PROPS[tmpl], x, y, im, **extra)
        m = props[k]
        assert im.size == (m['w'], m['h']), (k, im.size, (m['w'], m['h']))
        put_cell(atlas, im, m['x'], m['y']); check(k, im)
        old = None
        src = NEW[k][0] if k in NEW else k
        if before is not None and src in PROPS: o = PROPS[src]; old = before.crop((o['x'], o['y'], o['x'] + o['w'], o['y'] + o['h']))
        pairs.append((k, old, im))
    atlas.save(P(ATLAS_PATH)); save_props(props)
    if pairs: sheet_pair(pairs, os.path.join(PREVIEW, 'w2_landmarks.png'), scale=3, cols=2, bg=PAL.col('grass_swamp', 4), title='landmarks: before | after, 3x')
    return pairs


if __name__ == '__main__':
    install(sys.argv[1:] or None)
