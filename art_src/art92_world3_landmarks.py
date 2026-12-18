# 0.92.0: the Drylands' landmarks (world-3), redrawn to the art guide with the shared kit, each one a place with a story you can read
# from across the screen: the obelisks of the Sun Road (whole and broken), the Wind Arch, the Sand Leviathan's bones, a colossal crowned
# head sunk in the dunes (new), the Stone Ring's dolmen, the Burn (a spire the lightning finds every storm), the Titan's skull and the
# ribs along its spine, the Ossuary Gate the pickers built from both, and the three ways underground (the barrow, the tomb, the ossuary).
# Hard things are flat faces with crisp edges, bone is lit as round, light from the top left, a 1 px outline in a dark step of each part's
# own colour, a soft contact shadow. Each keeps its atlas cell; the new head goes in world-3's band. Run from art_src:
#     python3 art92_world3_landmarks.py [names...]
import math, random
import numpy as np
from scipy import ndimage
from art92_world3_common import *

L_TOP = (-0.3, -0.92, 0.5); L_FRONT = (-0.2, 0.15, 1.0); L_LEFT = (-0.8, 0.0, 0.6); L_RIGHT = (0.9, 0.0, 0.42); L_UNDER = (0.0, 0.9, 0.4)


def tube(c, m, mat, k=2.4, amb=0.3, base=0.0):
    """Light a rounded part from its own shape (bone, a limb, a rounded rock): its distance to its edge is its height."""
    d = ndimage.distance_transform_edt(m); return c.height(m, mat, np.sqrt(d) * k, strength=1.0, amb=amb, base=base)


def stroke(c, pts, r0, r1=None, curve=True):
    """A tapering stroke along a path (a rib, a horn, a branch): discs from radius r0 to r1."""
    r1 = r0 if r1 is None else r1; path = curve_pts(pts) if curve and len(pts) > 2 else [p for i in range(len(pts) - 1) for p in line_pts(*pts[i], *pts[i + 1])]
    m = np.zeros((c.h, c.w), bool); n = len(path)
    for i, (x, y) in enumerate(path):
        r = r0 + (r1 - r0) * i / max(1, n - 1); m |= c.ellipse(x + 0.5, y + 0.5, r, r)
    return m


def drift(c, mat, cx, cy, rx, ry, lit=0.62, seed=0):
    """A drift of sand (or dust) heaped against something: a low mound of a few overlapping humps (never a smooth lens), lit on its top
    left, a quiet step darker toward its foot."""
    r = random.Random(int(cx * 31 + cy * 7 + seed)); m = np.zeros((c.h, c.w), bool)
    n = max(2, int(rx // 7))
    for k in range(n):
        f = (k + 0.5) / n; hx = cx - rx + 2 * rx * f + r.uniform(-2, 2); hr = rx / n * r.uniform(1.2, 1.6); hy = ry * r.uniform(0.7, 1.0)
        m |= c.ellipse(hx, cy, hr, hy * (1.0 - 0.55 * abs(f - 0.5)))
    m &= c.rect(0, 0, c.w, int(cy + 0.5))
    c.sphere(m, mat, cx - rx * 0.3, cy - ry * 0.7, rx * 1.2, ry * 1.6, amb=0.3, base=lit - 0.62)
    return m


def aged(c, bn, hn, cut=0.5):
    """Old bone: where a bone part falls into shadow it takes the warm grey of old bone (bark_pale) instead of a darker cream, so the
    light side reads cream and the shade side grey-brown, as weathered bone does."""
    sel = (c.m == bn) & (c.l < cut); c.m[sel] = hn


# ---------------------------------------------------------------- the Sun Road's obelisks
def lm_obelisk():
    """An obelisk of the Sun Road: a tall four-sided shaft of sandstone tapering to a gilded capstone that catches the sun, a carved sun-disc
    and two bands near its top, cracks from age, a stepped plinth and the sand of centuries drifted against it."""
    w, h = 44, 104; c = Canvas(w, h, PAL, 401); st = c.material('sandstone'); gd = c.material('gold'); sd = c.material('desert')
    foot = h - 3; cx = 22
    # the shaft: two faces, the left lit and the right in shade, tapering
    yt, yb = 14, 86; tl, tr, bl, br = cx - 5, cx + 6, cx - 9, cx + 10
    left = c.poly([(tl, yt), (cx, yt - 1), (cx + 1, yb), (bl, yb)]); right = c.poly([(cx, yt - 1), (tr, yt), (br, yb), (cx + 1, yb)])
    c.face(left, st, L_LEFT, amb=0.3); c.face(right, st, L_RIGHT, amb=0.22)
    cap = c.poly([(cx, 2), (tr + 1, yt), (tl - 1, yt)]); c.face(c.poly([(cx, 2), (cx, yt), (tl - 1, yt)]), gd, (-0.7, -0.4, 0.6), amb=0.3)
    c.face(c.poly([(cx, 2), (tr + 1, yt), (cx, yt)]), gd, (0.7, -0.3, 0.5), amb=0.2)
    c.fill(c.rect(tl - 1, yt, tr + 2, yt + 2), gd, 0.55)                # the gilt collar under the capstone
    for y0 in (24, 29):                                                 # two carved bands round the shaft
        band = c.rect(0, y0, w, y0 + 2) & (left | right); c.add(band, -0.2)
    disc = c.ellipse(cx - 2.5, 40, 3.2, 3.2) & left                     # a carved sun on the lit face: a ring with its middle left standing
    c.add(disc & ~c.ellipse(cx - 2.5, 40, 1.6, 1.6), -0.22)
    for (x, y) in ((cx - 4, 55), (cx - 4, 56), (cx - 3, 57), (cx - 3, 58), (cx - 4, 59), (cx - 4, 60), (cx + 4, 68), (cx + 5, 69), (cx + 5, 70), (cx + 4, 71)):
        c.step(x, y, st, 1)                                             # cracks
    # the plinth: two steps, each a lit top and a front
    for (x0, x1, y0, y1) in ((cx - 13, cx + 14, 86, 92), (cx - 17, cx + 18, 92, foot + 1)):
        c.face(c.rect(x0, y0, x1, y0 + 2), st, L_TOP, amb=0.25); c.face(c.rect(x0, y0 + 2, x1, y1), st, L_FRONT, amb=0.22)
        c.add(c.rect(x1 - 4, y0, x1, y1) & (c.m == st), -0.2)
    drift(c, sd, cx - 12, foot + 1, 11, 6)                              # sand drifted against the plinth's foot
    drift(c, sd, cx + 15, foot + 1, 7, 3.5)
    img = finish(c, (cx, foot + 0.5, 19, 3.2), steps={st: ([0.36, 0.55, 0.76], 1), gd: ([0.45, 0.7], 2), sd: ([0.45, 0.7], 3)})
    return img


def lm_obelisk_broken():
    """An obelisk of the Sun Road, fallen: the stump on its plinth with a jagged break at the top, and the toppled shaft lying beside it in
    the sand, its gilded capstone still pointing the way. Every piece touches: nothing floats."""
    w, h = 48, 56; c = Canvas(w, h, PAL, 403); st = c.material('sandstone'); gd = c.material('gold'); sd = c.material('desert')
    foot = h - 3; cx = 15
    yt, yb = 18, 42
    left = c.poly([(cx - 7, yt + 4), (cx - 3, yt), (cx, yt + 3), (cx + 1, yb), (cx - 9, yb)]); right = c.poly([(cx, yt + 3), (cx + 3, yt + 1), (cx + 6, yt + 5), (cx + 8, yb), (cx + 1, yb)])
    c.face(left, st, L_LEFT, amb=0.3); c.face(right, st, L_RIGHT, amb=0.22)
    c.face(c.poly([(cx - 7, yt + 4), (cx - 3, yt), (cx, yt + 3), (cx + 3, yt + 1), (cx + 6, yt + 5), (cx + 1, yt + 6)]), st, L_TOP, amb=0.3)   # the broken top, lit
    for (x0, x1, y0, y1) in ((cx - 11, cx + 12, 42, 47), (cx - 14, cx + 15, 47, foot + 1)):
        c.face(c.rect(x0, y0, x1, y0 + 2), st, L_TOP, amb=0.25); c.face(c.rect(x0, y0 + 2, x1, y1), st, L_FRONT, amb=0.22)
        c.add(c.rect(x1 - 4, y0, x1, y1) & (c.m == st), -0.2)
    # the fallen shaft, lying across to the right, its end against the plinth
    top = c.poly([(cx + 13, 44), (44, 38), (45, 41), (cx + 14, 47)]); front = c.poly([(cx + 14, 47), (45, 41), (45, 46), (cx + 15, foot)])
    c.face(top, st, L_TOP, amb=0.3); c.face(front, st, L_FRONT, amb=0.24)
    c.face(c.poly([(44, 38), (47, 38), (47, 43), (45, 46), (45, 41)]), gd, (0.6, -0.5, 0.6), amb=0.3)      # its gilded point
    for (x, y) in ((30, 42), (30, 43), (31, 44), (31, 45)): c.step(x, y, st, 1)
    drift(c, sd, 30, foot + 1, 14, 5); drift(c, sd, cx - 12, foot + 1, 6, 3.5)
    return finish(c, (24, foot + 0.5, 22, 3.0), steps={st: ([0.36, 0.55, 0.76], 1), gd: ([0.45, 0.7], 2), sd: ([0.45, 0.7], 3)})


# ---------------------------------------------------------------- the Wind Arch
def lm_sand_arch():
    """The Wind Arch: a span of layered sandstone the wind has carved through, two thick, uneven legs and the arch between them (you walk
    under it), its layers running right across in bands of light and darker stone, the underside of the span in shade, the inner face of
    the left leg turned from the light, a wind-scoop in the right leg, rubble and sand at its feet."""
    w, h = 112, 88; c = Canvas(w, h, PAL, 411); st = c.material('sandstone'); sd = c.material('desert')
    foot = h - 3
    yy, xx = np.mgrid[0:h, 0:w]; ang = np.arctan2(yy - 76.0, xx - 56.0)
    wob_o = 2.2 * np.sin(ang * 5 + 0.7) + 1.4 * np.sin(ang * 11 + 2.1)    # the outline wanders: worn by the wind, not drawn with compasses
    wob_i = 1.8 * np.sin(ang * 4 + 1.9) + 1.2 * np.sin(ang * 9 + 0.4)
    ro = np.hypot((xx - 56.0) / 56.0, (yy - 74.0) / 66.0) * 60.0; ri = np.hypot((xx - 55.0) / 35.0, (yy - 78.0) / 50.0) * 60.0
    outer = (ro <= 60.0 + wob_o) & (yy <= foot); inner = (ri <= 60.0 + wob_i)
    arch = outer & ~inner
    c.face(arch, st, L_FRONT, amb=0.26)
    top = arch & ~((ro <= 57.5 + wob_o))                                # the top of the span, lit
    c.face(top, st, L_TOP, amb=0.3)
    under = arch & (ri <= 64.0 + wob_i) & (yy < 64)                     # the underside of the span, in shade
    c.face(under, st, L_UNDER, amb=0.2)
    c.add(arch & (ri <= 65.0 + wob_i) & (xx < 40) & (yy >= 50), -0.2)   # the left leg's inner face, turned from the light
    c.add(arch & (xx > 92) & ~top, -0.12)                               # the right leg's outer side
    for y0, dl in ((14, 0.0), (24, -0.16), (31, 0.1), (42, -0.16), (51, 0.08), (63, -0.16), (72, 0.08)):    # the layers: bands of lighter and darker stone
        band = (yy >= np.round(y0 + 1.4 * np.sin(xx / 15.0 + y0)).astype(int)) & (yy < np.round(y0 + 4 + 1.4 * np.sin(xx / 15.0 + y0)).astype(int)) & arch & ~top
        c.add(band, dl)
    scoop = c.ellipse(98, 46, 4.5, 6.0) & arch; c.face(scoop, st, (0.6, 0.5, 0.6), amb=0.15)      # a wind-scoop worn into the right leg
    for (x, y) in ((30, 30), (31, 31), (31, 32), (32, 33), (78, 22), (78, 23), (79, 24)): c.step(x, y, st, 1)
    drift(c, sd, 10, foot + 1, 14, 6); drift(c, sd, 101, foot + 1, 14, 6)
    for (rx, ry, r) in ((26, foot - 1, 3.0), (31, foot, 2.2), (84, foot - 1, 2.6)):              # rubble fallen from the span
        m = c.ellipse(rx, ry, r, r * 0.75); c.sphere(m, st, rx - 1, ry - 1, r + 1, r, amb=0.25)
    return finish(c, None, steps={st: ([0.36, 0.55, 0.76], 1), sd: ([0.45, 0.7], 3)})


# ---------------------------------------------------------------- the colossal head in the dunes (new: the desert's own, not the swamp's)
def lm_sand_head():
    """The head of a fallen colossus, buried to its chin in a dune: a sandstone king in a striped headcloth of gold and lapis that falls in two
    lappets beside his face, a gold band across his brow, his face cut in clean planes (brow, cheek, nose, lips) and lit from the left, his
    eyes carved dark, a crack running across one cheek. Plain stripes, no writing, no runes."""
    w, h = 90, 78; c = Canvas(w, h, PAL, 421); st = c.material('sandstone'); gd = c.material('gold'); lp = c.material('cloth_blue'); sd = c.material('desert'); dk = c.material('ink')
    foot = h - 3; cx = 45
    cloth = c.poly([(cx - 20, 6), (cx, 1), (cx + 20, 6), (cx + 28, 22), (cx + 34, 66), (cx + 20, 70), (cx - 20, 70), (cx - 34, 66), (cx - 28, 22)])
    c.sphere(cloth, gd, cx - 14, 14, 44, 46, amb=0.25)
    yy, xx = np.mgrid[0:h, 0:w]
    stripes = cloth & (((yy - 3) // 3) % 2 == 1)                         # the headcloth's stripes: gold and lapis, three rows each
    lap = c.poly([(cx - 28, 22), (cx - 18, 22), (cx - 17, 70), (cx - 34, 66)]) | c.poly([(cx + 28, 22), (cx + 18, 22), (cx + 17, 70), (cx + 34, 66)])
    c.m[(stripes & (lap | (yy < 22))) & (c.m == gd)] = lp
    face = c.poly([(cx - 17, 20), (cx + 17, 20), (cx + 18, 38), (cx + 15, 54), (cx + 8, 63), (cx - 8, 63), (cx - 15, 54), (cx - 18, 38)])
    c.face(face & (xx < cx - 5), st, L_LEFT, amb=0.32); c.face(face & (xx >= cx - 5) & (xx < cx + 6), st, L_FRONT, amb=0.28); c.face(face & (xx >= cx + 6), st, L_RIGHT, amb=0.24)
    c.fill(c.rect(cx - 18, 16, cx + 19, 21) & cloth, gd, 0.78)           # the band across the brow
    c.add(c.rect(cx - 17, 26, cx + 18, 28) & face, 0.12)                 # the brow ridge, catching light
    for ex in (cx - 8, cx + 8):                                         # the eyes: carved dark, lined
        c.fill(c.ellipse(ex, 32, 4.2, 1.8) & face, dk, 0.35); c.add(c.ellipse(ex, 30.2, 4.8, 1.1) & face, -0.2)
    nose = c.poly([(cx - 2, 31), (cx + 1, 31), (cx + 4, 45), (cx - 4, 45)]); c.face(nose & (xx < cx), st, L_LEFT, amb=0.42); c.face(nose & (xx >= cx), st, L_RIGHT, amb=0.22)
    c.add(c.rect(cx - 5, 45, cx + 6, 47) & face, -0.24)                  # the shadow under the nose
    c.add(c.rect(cx - 7, 51, cx + 8, 52) & face, -0.3); c.add(c.rect(cx - 6, 52, cx + 7, 54) & face, 0.1)      # the lips
    for (x, y) in ((cx + 9, 37), (cx + 10, 38), (cx + 10, 39), (cx + 11, 40), (cx + 12, 41), (cx + 12, 42), (cx + 13, 43), (cx + 13, 44)): c.step(x, y, st, 1)   # a crack across the cheek
    crest = 60 + 0.004 * (xx - cx + 8) ** 2 + 1.5 * np.sin(xx / 7.0)          # the dune, up over his chin: a lit windward slope and a crest line
    dune = (yy >= np.round(crest).astype(int)) & (np.abs(xx - cx) <= 45) & (yy <= foot)
    c.fill(dune, sd, 0.72)
    c.add(dune & (xx > cx + 10) & (yy > crest + 3), -0.22)                # its lee side, in shade
    c.add(dune & (yy <= crest + 1), 0.14)                                 # the crest, catching the sun
    for k in range(3):                                                   # wind ripples on the slope
        rip = (yy == np.round(crest + 6 + k * 4 + 1.2 * np.sin(xx / 9.0 + k)).astype(int)) & dune & (xx < cx + 8)
        c.add(rip, -0.14)
    return finish(c, (cx, foot + 0.5, 40, 3.0), steps={st: ([0.34, 0.52, 0.72], 1), gd: ([0.42, 0.66], 2), lp: ([0.45], 1), sd: ([0.42, 0.6, 0.78], 2), dk: ([0.9], 1)})


# ---------------------------------------------------------------- the Sand Leviathan
def lm_ribcage():
    """The Sand Leviathan's bones: a serpent's spine breaking out of the sand in a long low arch, its ribs bowing out from it and down into
    the sand on the near side (bright) and the far side (a step back in shadow), and its long skull at the end, the jaw dropped open,
    half sunk in a drift. Every rib grows from the spine; every bone goes into the sand."""
    w, h = 164, 100; c = Canvas(w, h, PAL, 431); bn = c.material('fur_cream'); fb = c.material('bark_pale'); sd = c.material('sand'); dk = c.material('ink')
    foot = h - 3
    spine_pts = [(4, foot - 4), (18, 64), (40, 50), (66, 44), (92, 46), (112, 54), (124, 62)]
    path = curve_pts(spine_pts)
    sel = path[16:-6:11]
    for k, (sx, sy) in enumerate(sel):                                  # the far ribs: bowing up and back over the spine, into the sand beyond
        m = stroke(c, [(sx, sy), (sx + 6, sy - 10), (sx + 14, sy - 12), (sx + 20, sy - 2), (sx + 22, min(foot - 16, sy + 12))], 2.0, 1.2); tube(c, m, fb, base=-0.06)
    sp = np.zeros((h, w), bool)
    for i, (x, y) in enumerate(path):
        r = 3.4 if i % 7 < 5 else 2.8                                    # vertebrae: knobbed every few pixels
        sp |= c.ellipse(x + 0.5, y + 0.5, r, r * 0.9)
    for (x, y) in path[4::7]: sp |= c.ellipse(x + 0.5, y - 3.0, 1.4, 2.0)      # the spines standing up from each vertebra
    tube(c, sp, bn)
    for (x, y) in path[3::7]: c.add(c.ellipse(x + 0.5, y + 0.5, 1.2, 3.2) & sp, -0.2)
    for k, (sx, sy) in enumerate(sel):                                  # the near ribs: bowing out toward you and down into the sand
        gy = min(foot - 1, sy + 34)
        m = stroke(c, [(sx, sy + 1), (sx - 7, sy + 8), (sx - 11, sy + 18), (sx - 9, gy - 6), (sx - 5, gy)], 2.6, 1.4); tube(c, m, bn)
    # the skull: long and low, a heavy brow over a deep eye socket, the snout tapering, the jaw dropped open on a few great teeth
    skull = c.poly([(119, 57), (128, 50), (142, 49), (154, 53), (163, 58), (163, 61), (152, 63), (134, 66), (121, 65)])
    tube(c, skull, bn, k=1.8)
    c.add(c.poly([(124, 54), (130, 49), (144, 49), (138, 53)]) & skull, 0.12)                  # the brow, catching the light
    jaw = c.poly([(126, 68), (146, 67), (160, 71), (158, 74), (140, 76), (126, 74)]); tube(c, jaw, bn, k=1.8)
    c.fill(c.poly([(132, 65), (152, 63), (160, 69), (146, 68), (130, 68)]), dk, 0.3)       # the open mouth
    for x in (137, 144, 151):                                           # a few great teeth, upper and lower
        c.fill(c.poly([(x, 64), (x + 3, 64), (x + 1.5, 68)]), bn, 0.78); c.fill(c.poly([(x + 3, 69), (x + 6, 69), (x + 4.5, 65.5)]), bn, 0.78)
    c.fill(c.ellipse(135, 56, 4.6, 3.0), dk, 0.3); c.fill(c.ellipse(158, 58, 1.4, 1.0), dk, 0.3)     # the eye socket and the nostril
    aged(c, bn, fb, 0.5)
    for (cx, cy, rx, ry) in ((8, foot + 1, 13, 7), (34, foot + 1, 18, 5), (70, foot + 1, 20, 5), (104, foot + 1, 18, 5), (138, foot + 1, 26, 9)):
        drift(c, sd, cx, cy, rx, ry)                                    # the sand it lies in, heaped where the bones go under
    return finish(c, (82, foot + 0.5, 74, 3.4), steps={bn: ([0.5], 2), fb: ([0.36], 1), sd: ([0.42, 0.62, 0.8], 2), dk: ([0.9], 1)}, min_patch=4)      # lit bone one clean cream


# ---------------------------------------------------------------- the Stone Ring's dolmen
def lm_dolmen():
    """The dolmen at the heart of the Stone Ring: three great uprights of grey stone and a capstone laid across them, a dark chamber under
    it; each stone cut in clean planes (the tops and left faces lit), gold lichen on the old stone, dry grass round their feet."""
    w, h = 92, 68; c = Canvas(w, h, PAL, 441); st = c.material('stone'); lc = c.material('leaf_gold'); dk = c.material('ink'); gr = c.material('straw')
    foot = h - 3
    c.fill(c.poly([(30, 30), (62, 30), (62, foot - 2), (30, foot - 2)]), dk, 0.3)          # the chamber, dark
    c.face(c.poly([(39, 28), (53, 28), (54, foot - 4), (38, foot - 4)]), st, L_FRONT, amb=0.12, base=-0.06)      # the back stone, deep in shade
    for (x0, x1, top) in ((13, 31, 26), (61, 79, 25)):                  # the two front uprights: a lit left face and a shaded right one
        mid = (x0 + x1) // 2
        c.face(c.poly([(x0, top + 2), (mid, top), (mid, foot + 1), (x0 + 1, foot + 1)]), st, L_LEFT, amb=0.28)
        c.face(c.poly([(mid, top), (x1, top + 2), (x1 - 1, foot + 1), (mid, foot + 1)]), st, L_RIGHT, amb=0.2)
    top = [(5, 17), (19, 8), (70, 6), (88, 13), (80, 21), (12, 23)]; front = [(12, 23), (80, 21), (82, 29), (11, 31)]; end = [(80, 21), (88, 13), (89, 21), (82, 29)]
    c.face(c.poly(top), st, L_TOP, amb=0.3); c.face(c.poly(front), st, L_FRONT, amb=0.24); c.face(c.poly(end), st, L_RIGHT, amb=0.2)
    c.face(c.poly([(5, 17), (12, 23), (11, 31), (4, 24)]), st, L_LEFT, amb=0.3)
    for (lx, ly, rx, ry) in ((28, 12, 4.5, 1.6), (34, 13, 2.5, 1.2), (60, 11, 3.5, 1.4), (20, 42, 1.8, 2.6), (68, 46, 1.6, 2.4), (15, 54, 1.8, 2.2)):   # old lichen, crusted on the stone
        m = c.ellipse(lx, ly, rx, ry) & (c.m == st); c.fill(m, lc, 0.32)
    for (x, y) in ((40, 25), (41, 26), (42, 27), (24, 34), (24, 35), (25, 36)): c.step(x, y, st, 1)            # cracks
    for (gx, lean) in ((10, 1), (33, -1), (58, 1), (82, -1)):            # dry grass round the feet
        for k in range(3):
            for (x, y) in line_pts(gx + k * 2, foot, gx + k * 2 + lean * 2, foot - 5 - (k % 2) * 2): c.m[y, x] = gr; c.l[y, x] = 0.4 + 0.15 * k
    return finish(c, (46, foot + 0.5, 42, 3.2), steps={st: ([0.36, 0.55, 0.76], 1), lc: ([0.5], 1), dk: ([0.9], 1), gr: ([0.5], 1)})


# ---------------------------------------------------------------- the Burn
def lm_storm_spire():
    """The Burn: a tall, broken spire of dark slate the lightning finds in every storm. It splits near the top into two prongs with a growth of
    pale crystal between them; ledges step out down its shaded side; scars down its faces still glow a cold blue-white (it gives off
    light); the ground at its foot is scorched black and strewn with shattered stone."""
    w, h = 60, 124; c = Canvas(w, h, PAL, 451); sl = c.material('slate'); gl = c.material('magic_blue'); cr = c.material('crystal_blue'); ash = c.material('ash')
    foot = h - 3; cx = 30
    left = c.poly([(cx - 6, 14), (cx - 2, 20), (cx, 26), (cx, foot + 1), (cx - 16, foot + 1), (cx - 13, 96), (cx - 14, 80), (cx - 10, 62), (cx - 11, 46), (cx - 7, 30)])
    right = c.poly([(cx, 26), (cx + 3, 18), (cx + 7, 8), (cx + 9, 22), (cx + 9, 40), (cx + 13, 44), (cx + 12, 60), (cx + 16, 66), (cx + 15, 84), (cx + 19, 92), (cx + 18, foot + 1), (cx, foot + 1)])
    c.face(left, sl, L_LEFT, amb=0.3); c.face(right, sl, L_RIGHT, amb=0.2)
    for (pts) in ([(cx + 9, 40), (cx + 13, 44), (cx + 10, 45)], [(cx + 12, 60), (cx + 16, 66), (cx + 12, 64)], [(cx + 15, 84), (cx + 19, 92), (cx + 15, 89)]):
        c.face(c.poly(pts), sl, L_TOP, amb=0.3)                         # the ledges' tops, catching the light
    c.face(c.poly([(cx - 6, 14), (cx - 9, 4), (cx - 4, 10), (cx - 2, 20)]), sl, L_LEFT, amb=0.34)      # the left prong
    tip = c.poly([(cx - 3, 18), (cx - 5, 9), (cx - 1, 12), (cx + 1, 3), (cx + 3, 11), (cx + 5, 7), (cx + 4, 18), (cx, 22)])
    c.sphere(tip, cr, cx - 2, 8, 9, 11, amb=0.35)                       # pale crystal grown between the prongs
    for (x0, y0, x1, y1) in ((cx - 3, 26, cx - 6, 50), (cx - 6, 50, cx - 3, 66), (cx - 3, 66, cx - 9, 98), (cx + 4, 30, cx + 6, 54), (cx + 6, 54, cx + 3, 76), (cx + 3, 76, cx + 7, 100)):
        for (x, y) in line_pts(x0, y0, x1, y1):                         # the glowing scars, two pixels wide, one bright tone
            for dx in (0, 1):
                if c.m[y, x + dx] == sl: c.m[y, x + dx] = gl; c.l[y, x + dx] = 0.9
    base = c.ellipse(cx + 1, foot + 1, 27, 7) & c.rect(0, 0, w, foot + 2) & ~(left | right)
    c.sphere(base, ash, cx - 8, foot - 3, 30, 9, amb=0.25)
    for (rx, ry, r) in ((cx - 21, foot - 1, 2.4), (cx + 22, foot - 2, 2.8), (cx + 26, foot, 1.8)):       # shattered stone round its foot
        m = c.ellipse(rx, ry, r, r * 0.75); c.sphere(m, sl, rx - 1, ry - 1, r + 1, r, amb=0.25)
    return finish(c, (cx + 1, foot + 0.5, 26, 3.0), steps={sl: ([0.36, 0.55, 0.76], 1), gl: ([0.8], 3), cr: ([0.5, 0.72], 2), ash: ([0.45, 0.7], 2)})


# ---------------------------------------------------------------- the Titan
def lm_titan_skull():
    """The Titan: the skull of something vast, sunk muzzle-first into the red earth. A broad cranium of old, yellowed bone under heavy brow
    ridges, deep slanted sockets, the nasal pit in a long muzzle, a few great teeth showing at the ground, cracks across it all; ridged horns
    as thick as a man sweeping out from its temples and up. Lit from the upper left; red dust heaped round where it went in."""
    w, h = 140, 108; c = Canvas(w, h, PAL, 461); bn = c.material('fur_cream'); hn = c.material('bark_pale'); dk = c.material('ink'); ea = c.material('barrens')
    foot = h - 3; cx = 70
    for side in (-1, 1):                                                # the horns: out from the temples, then up, ridged with growth rings
        pts = [(cx + side * 26, 40), (cx + side * 44, 38), (cx + side * 58, 28), (cx + side * 63, 13), (cx + side * 58, 2)]
        m = stroke(c, pts, 8.0, 2.0); tube(c, m, hn, k=2.0, base=0.02 if side < 0 else -0.06)
        path = curve_pts(pts)
        for t in range(4):
            x, y = path[8 + t * 11]
            c.add(stroke(c, [(x - 1, y - 6), (x + 1, y + 6)], 0.6, 0.6, curve=False) & m, -0.2)
    dome = c.ellipse(cx, 46, 34, 27)
    muzzle = c.poly([(cx - 26, 56), (cx + 26, 56), (cx + 17, 90), (cx + 9, 100), (cx - 9, 100), (cx - 17, 90)])
    skull = dome | muzzle
    tube(c, skull, bn, k=1.2, amb=0.32)
    yy, xx = np.mgrid[0:h, 0:w]
    c.add(skull & (xx > cx + 8), -0.12); c.add(skull & (xx > cx + 22), -0.08)                    # the right side turned from the light
    for side in (-1, 1):                                                # the sockets: slanted, deep, under a heavy brow
        ex = cx + side * 15
        sock = c.poly([(ex - side * 11, 48), (ex + side * 6, 51), (ex + side * 8, 60), (ex - side * 2, 66), (ex - side * 10, 60)])
        brow = c.poly([(ex - side * 13, 44), (ex + side * 7, 46), (ex + side * 8, 50), (ex - side * 12, 48)])
        c.add(brow & skull, 0.16); c.fill(sock, dk, 0.3)
        c.add(c.poly([(ex - side * 10, 61), (ex - side * 2, 67), (ex + side * 8, 61), (ex + side * 8, 64), (ex - side * 2, 70), (ex - side * 10, 64)]) & skull & ~sock, -0.16)   # the shadow under each socket
    nose = c.poly([(cx - 5, 72), (cx + 5, 72), (cx + 3, 84), (cx, 86), (cx - 3, 84)]); c.fill(nose, dk, 0.3)
    c.add(c.rect(cx - 1, 56, cx + 1, 72) & skull, 0.1)                   # the ridge down the muzzle, catching light
    for k, x in enumerate((cx - 12, cx - 5, cx + 3, cx + 10)):           # great teeth showing at the ground
        tooth = c.poly([(x - 3, 92), (x + 3, 92), (x + 2, 102), (x - 2, 102)]); tube(c, tooth, bn, k=1.4, base=-0.04 if x > cx else 0.0)
    for (x0, y0, x1, y1) in ((cx - 4, 21, cx - 9, 31), (cx - 9, 31, cx - 6, 40), (cx + 12, 24, cx + 19, 34), (cx + 19, 34, cx + 17, 41), (cx - 24, 52, cx - 29, 60)):
        for (x, y) in line_pts(x0, y0, x1, y1): c.step(x, y, bn, 1)      # cracks across the bone
    for side in (-1, 1):                                                # the cheekbones, standing out beside the sockets
        cb = c.ellipse(cx + side * 27, 62, 6, 4) & ~skull; tube(c, cb, bn, k=1.4, base=0.0 if side < 0 else -0.12)
    aged(c, bn, hn, 0.6)
    for (dx0, rx, ry) in ((-40, 26, 14), (0, 30, 11), (40, 26, 14)):     # red earth heaped round where it went in, over the foot of its teeth
        drift(c, ea, cx + dx0, foot + 1, rx, ry, lit=0.6)
    return finish(c, (cx, foot + 0.5, 62, 3.6), steps={bn: ([0.72, 0.86], 2), hn: ([0.36, 0.5], 2), dk: ([0.9], 1), ea: ([0.45, 0.66], 3)}, min_patch=3)


def lm_bone_ribs():
    """A stretch of the Titan's spine: knobbed vertebrae breaking out of the red earth, and colossal ribs arching up from them and over, their
    tips curving back down; the near ribs lit, the far ones a step darker behind; red earth heaped where they go in."""
    w, h = 144, 84; c = Canvas(w, h, PAL, 471); bn = c.material('fur_cream'); fb = c.material('bark_pale'); ea = c.material('barrens')
    foot = h - 3
    spine = [(4, foot - 2), (40, foot - 10), (80, foot - 13), (120, foot - 10), (142, foot - 4)]
    path = curve_pts(spine)
    for k, (sx, sy) in enumerate(path[14:-8:24]):                       # the far ribs: behind, darker
        m = stroke(c, [(sx + 6, sy), (sx + 14, sy - 30), (sx + 30, sy - 50), (sx + 42, sy - 44)], 3.0, 1.6); tube(c, m, fb, base=-0.06)
    sp = np.zeros((h, w), bool)
    for i, (x, y) in enumerate(path): sp |= c.ellipse(x + 0.5, y + 0.5, 4.2 if i % 9 < 6 else 3.4, 3.6)
    tube(c, sp, bn)
    for (x, y) in path[5::9]: c.add(c.ellipse(x + 0.5, y + 0.5, 1.4, 3.8) & sp, -0.2)
    for k, (sx, sy) in enumerate(path[6:-14:24]):                       # the near ribs: up from the spine, over, and their tips curling down
        m = stroke(c, [(sx, sy), (sx + 4, sy - 34), (sx + 18, sy - 62), (sx + 34, sy - 64), (sx + 40, sy - 52)], 4.2, 1.8); tube(c, m, bn)
    aged(c, bn, fb, 0.5)
    for (cx, rx) in ((14, 16), (60, 22), (108, 22), (136, 10)):
        drift(c, ea, cx, foot + 1, rx, 6, lit=0.58)
    return finish(c, (72, foot + 0.5, 66, 3.2), steps={bn: ([0.5], 2), fb: ([0.36], 1), ea: ([0.45, 0.66], 3)}, min_patch=4)      # the lit bone one clean cream, its shade old grey


# ---------------------------------------------------------------- the Ossuary Gate
def lm_ossuary_gate():
    """The Ossuary Gate, as the pickers built it from what they found: two squat towers of rough stone with bones set into their courses and a
    skull on each corner, a colossal thigh bone laid across them for a lintel, a horned skull the size of a cart mounted on top, a gate of lashed
    bones in the dark passage between, and a torch burning on each tower (it gives off light)."""
    w, h = 116, 104; c = Canvas(w, h, PAL, 481); st = c.material('stone_warm'); bn = c.material('fur_cream'); dk = c.material('ink'); fr = c.material('fire'); wd = c.material('wood_dark')
    foot = h - 3
    c.fill(c.rect(32, 40, 84, foot + 1), dk, 0.3)                       # the passage, dark
    for x in range(37, 82, 8):                                          # the gate: thigh bones lashed upright across it, lit on their left halves
        m = c.rect(x - 2, 47, x + 2, foot) | c.ellipse(x, 46.5, 3.0, 2.0) | c.ellipse(x, foot - 0.5, 3.0, 1.6)
        c.fill(m, bn, 0.7); c.add(m & c.rect(x, 0, w, h), -0.3)
    for y in (58, 78):
        m = c.rect(34, y, 82, y + 2); c.fill(m, wd, 0.4)
    for (x0, x1) in ((4, 34), (82, 112)):                               # the towers: courses of stone, bones laid in every other one
        tw = c.rect(x0, 30, x1, foot + 1)
        c.face(tw & c.rect(0, 0, x0 + (x1 - x0) * 2 // 3, h), st, L_LEFT if x0 < 50 else L_FRONT, amb=0.28)
        c.face(tw & c.rect(x0 + (x1 - x0) * 2 // 3, 0, w, h), st, L_RIGHT, amb=0.2)
        for y in range(36, foot, 16):
            c.add(c.rect(x0, y, x1, y + 8) & tw, -0.12)               # the courses: every other one a shade darker
        for k, y in enumerate((44, 76)):                                # two bands of bone ends set into the stone: round knobs, dark at the marrow
            for bx in range(x0 + 4 + (k % 2) * 3, x1 - 3, 7):
                m = c.ellipse(bx, y, 2.9, 2.9); tube(c, m, bn, k=1.4); c.fill(c.ellipse(bx + 0.3, y + 0.3, 0.9, 0.9), dk, 0.3)
        for k, bx in enumerate(range(x0 + 5, x1 - 4, 10)):              # and a row of skulls between them
            m = c.ellipse(bx + 0.5, 60, 4.0, 3.4) | c.rect(bx - 2, 60, bx + 4, 65); tube(c, m, bn, k=1.5)
            c.fill(c.rect(bx - 2, 60, bx, 62), dk, 0.3); c.fill(c.rect(bx + 2, 60, bx + 4, 62), dk, 0.3)
        for (sx) in (x0 + 2, x1 - 9):                                   # a skull on each corner of the top
            m = c.ellipse(sx + 3.5, 27, 4.2, 3.6) | c.rect(sx + 1, 27, sx + 7, 31); tube(c, m, bn, k=1.6)
            c.fill(c.rect(sx + 1, 27, sx + 3, 29), dk, 0.3); c.fill(c.rect(sx + 5, 27, sx + 7, 29), dk, 0.3)
        c.face(c.rect(x0, 30, x1, 33), st, L_TOP, amb=0.3)
    lintel = stroke(c, [(14, 37), (58, 34), (102, 37)], 5.0, 5.0) | c.ellipse(13, 37, 7, 7) | c.ellipse(103, 37, 7, 7)
    tube(c, lintel, bn, k=1.8)
    skull = c.ellipse(58, 22, 15, 12) | c.poly([(47, 26), (69, 26), (66, 36), (50, 36)])         # the great skull on top, horns sweeping out
    for side in (-1, 1):
        m = stroke(c, [(58 + side * 12, 18), (58 + side * 24, 14), (58 + side * 30, 4), (58 + side * 27, 0)], 3.6, 1.4); tube(c, m, bn, k=2.0, base=-0.04)
    tube(c, skull, bn, k=1.6)
    for ex in (52, 64): c.fill(c.ellipse(ex, 24, 3.6, 3.0), dk, 0.3)
    c.fill(c.poly([(56, 29), (60, 29), (59, 32), (57, 32)]), dk, 0.3)
    for tx in (19, 97):                                                 # a torch on each tower
        c.fill(c.rect(tx - 1, 50, tx + 2, 58), wd, 0.5); c.fill(c.rect(tx - 3, 50, tx + 4, 52), wd, 0.6)
        m = np.zeros((h, w), bool)
        for k in range(9):
            r = 2.6 * (1 - k / 9.0) ** 0.8 + 0.4; m |= c.ellipse(tx + 0.5 + 0.5 * math.sin(k * 0.7), 49 - k, r, 0.8)
        yy, xx = np.mgrid[0:h, 0:w]; hot = np.clip(1.0 - np.hypot((xx + 0.5 - tx - 0.5) / 3.0, (yy + 0.5 - 46) / 5.0), 0, 1)
        c._put(m, fr, 0.3 + 0.7 * hot)
    for (dx0, rx) in ((-40, 22), (40, 22)): drift(c, c.material('barrens'), 58 + dx0, foot + 1, rx, 6, lit=0.58)
    return finish(c, (58, foot + 0.5, 54, 3.4), steps={st: ([0.38, 0.58, 0.78], 1), bn: ([0.55], 2), dk: ([0.9], 1), fr: ([0.4, 0.62, 0.84], 2), wd: ([0.5], 1)}, min_patch=3)      # bone in two clean tones


# ---------------------------------------------------------------- the ways underground (76 x 60): a doorway and steps down into the dark
def mouth(kind):
    w, h = 76, 60; c = Canvas(w, h, PAL, {'steppe': 491, 'desert': 493, 'barrens': 495}[kind]); dk = c.material('ink'); foot = h - 3; cx = 38
    if kind == 'steppe':                                                # a barrow: a grassed mound with a stone doorway
        gr = c.material('grass_steppe'); st = c.material('stone')
        mound = c.ellipse(cx, foot + 6, 37, 34) & c.rect(0, 0, w, foot + 1); c.sphere(mound, gr, cx - 12, 22, 40, 36, amb=0.25)
        frame = c.rect(cx - 13, 22, cx + 14, foot + 1)
        c.face(frame & c.rect(0, 0, cx, h), st, L_LEFT, amb=0.3); c.face(frame & c.rect(cx, 0, w, h), st, L_RIGHT, amb=0.22)
        c.face(c.poly([(cx - 17, 22), (cx - 14, 15), (cx + 15, 15), (cx + 18, 22)]), st, L_TOP, amb=0.3); c.face(c.rect(cx - 17, 22, cx + 18, 26), st, L_FRONT, amb=0.25)
        lit = gr; lc = c.material('leaf_gold')
        for (lx, ly) in ((cx - 9, 18), (cx + 8, 17)): c.fill(c.ellipse(lx, ly, 2.6, 1.4) & (c.m == st), lc, 0.6)
    elif kind == 'desert':                                              # a tomb door: a sandstone frame half buried, a sun on its lintel
        st = c.material('sandstone'); gd = c.material('gold'); sd = c.material('desert')
        frame = c.poly([(cx - 22, foot + 1), (cx - 18, 10), (cx + 19, 10), (cx + 23, foot + 1)])
        c.face(frame & c.rect(0, 0, cx, h), st, L_LEFT, amb=0.3); c.face(frame & c.rect(cx, 0, w, h), st, L_RIGHT, amb=0.24)
        c.face(c.poly([(cx - 24, 10), (cx - 20, 4), (cx + 21, 4), (cx + 25, 10)]), st, L_TOP, amb=0.3); c.face(c.rect(cx - 24, 10, cx + 26, 16), st, L_FRONT, amb=0.26)
        c.sphere(c.ellipse(cx + 0.5, 13, 3.2, 2.4), gd, cx - 0.5, 12, 4, 3, amb=0.4)
        lit = sd
    else:                                                               # the Ossuary: red rock, a doorway framed in bone, a horned skull over it
        st = c.material('clay'); bn = c.material('fur_cream')
        mound = c.ellipse(cx, foot + 6, 37, 32) & c.rect(0, 0, w, foot + 1); c.sphere(mound, st, cx - 12, 24, 40, 34, amb=0.22)
        for (x0, y0, x1, y1) in ((cx - 15, foot, cx - 13, 20), (cx + 15, foot, cx + 13, 20)):
            m = stroke(c, [(x0, y0), (x1, y1)], 2.4, 2.0, curve=False); tube(c, m, bn)
        m = stroke(c, [(cx - 17, 20), (cx, 17), (cx + 17, 20)], 2.6, 2.6) | c.ellipse(cx - 17, 20, 3.4, 3.4) | c.ellipse(cx + 17, 20, 3.4, 3.4); tube(c, m, bn)
        sk = c.ellipse(cx, 11, 6.5, 5.5) | c.rect(cx - 4, 12, cx + 5, 17); tube(c, sk, bn, k=1.6)
        for side in (-1, 1):
            m = stroke(c, [(cx + side * 5, 9), (cx + side * 12, 6), (cx + side * 15, 1)], 1.8, 1.0); tube(c, m, bn, base=-0.05)
        for ex in (cx - 3, cx + 3): c.fill(c.rect(ex - 1, 10, ex + 1, 13), dk, 0.3)
        for sx in (cx - 26, cx + 22):                                   # skulls set in niches beside the door
            c.fill(c.ellipse(sx + 2, 36, 4.5, 4.0), dk, 0.3); m = c.ellipse(sx + 2, 37, 3.0, 2.6) | c.rect(sx, 37, sx + 5, 40); tube(c, m, bn, k=1.5, base=-0.08)
        lit = st
    door = c.poly([(cx - 9, foot + 1), (cx - 9, 30), (cx - 5, 26), (cx + 5, 26), (cx + 9, 30), (cx + 9, foot + 1)]) if kind != 'desert' else c.poly([(cx - 10, foot + 1), (cx - 8, 20), (cx + 8, 20), (cx + 10, foot + 1)])
    c.fill(door, dk, 0.25)
    for k, y in enumerate(range(foot - 2, foot - 20, -4)):              # the first steps down, lit at their edges, vanishing into the dark
        m = c.rect(cx - 8 + k, y, cx + 9 - k, y + 1) & door; c.fill(m, lit, 0.62 - k * 0.12)
    if kind == 'desert':
        sd = [m for m in range(len(c.names)) if c.names[m] == 'desert'][0]
        drift(c, sd, cx - 22, foot + 1, 14, 7); drift(c, sd, cx + 24, foot + 1, 12, 6)
    steps = {i: (([0.6], 2) if c.names[i] == 'fur_cream' else ([0.38, 0.58, 0.78], 1)) for i in range(len(c.names))}; steps[dk] = ([0.9], 1)
    return finish(c, (cx, foot + 0.5, 34, 3.0), steps=steps, min_patch=3)


def mouth_steppe(): return mouth('steppe')
def mouth_desert(): return mouth('desert')
def mouth_barrens(): return mouth('barrens')


# ---------------------------------------------------------------- a caravan's wagon (new)
def wagon():
    """A caravan wagon, left where the road gave out: a wooden bed on two big spoked wheels, a canvas hood stretched over hoops (lit on its top
    and left, its folds a step darker), a pole run out to the front, a crate and a sack still aboard; the near wheel cracked."""
    w, h = 48, 36; c = Canvas(w, h, PAL, 501); wd = c.material('wood'); cv = c.material('cloth_white'); ir = c.material('iron'); sk = c.material('cloth_brown')
    foot = h - 3
    c.face(c.rect(6, 19, 42, 25), wd, L_FRONT, amb=0.25); c.face(c.poly([(6, 19), (9, 16), (44, 16), (42, 19)]), wd, L_TOP, amb=0.3)    # the bed
    for y in (21, 23): c.add(c.rect(6, y, 42, y + 1), -0.14)              # its boards
    hood = c.poly([(8, 17), (8, 8), (11, 4), (37, 4), (41, 8), (41, 17)])
    c.sphere(hood, cv, 18, 5, 30, 14, amb=0.3)
    for x in (14, 22, 30, 38): c.add(c.rect(x, 4, x + 2, 17) & hood, -0.14)   # the folds where the hoops are
    c.face(c.poly([(41, 8), (44, 10), (44, 16), (41, 17)]), cv, L_RIGHT, amb=0.22)                       # the hood's back, in shade
    c.fill(c.poly([(10, 9), (14, 7), (14, 16), (10, 16)]), c.material('ink'), 0.3)                       # the dark inside, at its open front
    c.sphere(c.ellipse(19, 15, 3, 2), sk, 18, 14, 3.4, 2.4, amb=0.3)                                    # a sack aboard
    dkm = c.material('ink')
    for (cx, cr) in ((14, 8.0), (35, 8.0)):                              # the wheels: iron tyre, wooden spokes on the dark under the wagon, a hub
        cy = foot - 7.5
        c.fill(c.ellipse(cx, cy, cr - 1.5, cr - 1.5), dkm, 0.3)
        rim = c.ellipse(cx, cy, cr, cr) & ~c.ellipse(cx, cy, cr - 1.8, cr - 1.8); c.fill(rim, ir, 0.62); c.add(rim & c.rect(0, int(cy), w, h), -0.2)
        for a in range(0, 360, 60):
            for (x, y) in line_pts(cx, cy, cx + math.cos(math.radians(a + 15)) * (cr - 1.8), cy + math.sin(math.radians(a + 15)) * (cr - 1.8)):
                if c.m[y, x] == dkm: c.m[y, x] = wd; c.l[y, x] = 0.6
        c.fill(c.ellipse(cx, cy, 1.6, 1.6), ir, 0.75)
    for (x, y) in ((16, foot - 3), (17, foot - 2), (17, foot - 1)): c.step(x, y, ir, 0)                  # the crack in the near wheel's tyre
    for (x, y) in line_pts(42, 22, 47, 26): c.m[y, x] = wd; c.l[y, x] = 0.5                             # the pole
    return finish(c, (25, foot + 0.5, 21, 2.6), steps={wd: ([0.38, 0.58], 1), cv: ([0.45, 0.68], 2), ir: ([0.5], 1), sk: ([0.5], 2), dkm: ([0.9], 1)})


PIECES = {'lm_obelisk': lm_obelisk, 'lm_obelisk_broken': lm_obelisk_broken, 'lm_sand_arch': lm_sand_arch, 'lm_ribcage': lm_ribcage,
          'lm_storm_spire': lm_storm_spire, 'lm_titan_skull': lm_titan_skull, 'lm_bone_ribs': lm_bone_ribs, 'lm_ossuary_gate': lm_ossuary_gate,
          'mouth_steppe': mouth_steppe, 'mouth_desert': mouth_desert, 'mouth_barrens': mouth_barrens}
NEW = {'lm_sand_head': (lm_sand_head, {'solid': 1, 'foot': [4, 1]}), 'wagon': (wagon, {'solid': 1, 'foot': [3, 1]}),
       'lm_dolmen_steppe': (lm_dolmen, {'solid': 1, 'foot': [5, 1]})}      # 0.92.0 merge: world-1 owns lm_dolmen (mossy, Emberleaf Vale); the steppe's dry, lichened one is a cell of its own
PARTS = {'lm_sand_arch': 1}


def install(only=None):
    done = paint_props(PIECES, only)
    new = [(k, fn(), meta) for k, (fn, meta) in NEW.items() if not only or k in only]
    if new: done += add_props(new)
    if not only or 'lm_storm_spire' in only: set_meta('lm_storm_spire', light='crystal')      # the Burn's scars and crystal glow cold blue, not violet
    rows = report_all(done, PARTS)
    items = [(k, base_cell(k), im) for k, im in done]
    for gname, ramp in (('desert', 'desert'), ('steppe', 'grass_steppe'), ('barrens', 'barrens')):
        if items: pairs_sheet(items, os.path.join(OUT, 'cmp_landmarks_%s_2x.png' % gname), scale=2, cols=3, bg=PAL.col(ramp, 4),
                              title='Drylands landmarks on the %s, 2x: before (0.91) | after (0.92)' % gname)
    return rows


if __name__ == '__main__':
    install(sys.argv[1:] or None)
