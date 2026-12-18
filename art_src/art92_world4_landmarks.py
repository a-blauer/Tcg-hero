# 0.92.0: the High Reaches' landmarks, dungeon mouths and the cave mouth, redrawn to the art guide. Each is a place with a story (DB.LORE):
#   The Heartshard (lm_great_crystal): a colossal crystal standing in its geode, light moving inside it.
#   The Black Spires (lm_obsidian_spire): a blade of volcanic glass, melt still glowing in the cracks at its root.
#   The Ember Altar (lm_altar): a stepped dais of basalt blocks with a fire bowl the cult keeps fed, and their offerings at its foot.
#   The Frost Gate (lm_ice_arch): an arch of glacier ice that grew, icicles hanging from its span, snow lying on it.
#   The Cutters' Mine (lm_mine): a timbered adit cut into a hill of crystal-veined rock, rails running out, a lantern by the door.
#   The Icebound Ship (lm_frozen_ship): a sailing ship locked in heaved ice, listing, its sails frozen stiff, icicles on every rail.
#   and the mouths of the three dungeons (mouth_volcanic, mouth_crystal, mouth_tundra) and the generic mouth of a secret cave (cave_mouth).
# Each keeps its cell in assets/world/props.png; lights are named in data/props.json ("light").  Run from art_src:  python3 art92_world4_landmarks.py [ids]
import math, random
import numpy as np
from art92_world4_kit import *

PROPS = load_json('data/props.json')
ATLAS = P('assets/world/props.png')
TOP, FRONT, SIDE = (-0.3, -0.92, 0.5), (-0.2, 0.2, 1.0), (0.95, 0.05, 0.4)
FAC3 = ((-0.6, -0.55, 0.6), (0.2, -0.2, 1.0), (0.95, 0.0, 0.35))

def shard(c, mat, x0, yb, w, h, lean=0.0, tip=None):
    """A tall crystal or glass blade: like kit crystal_point, but its tip can be set higher or broken off (tip = height of the point)."""
    return crystal_point(c, mat, x0, yb, w, h, lean=lean, facets_light=FAC3)

def rocks(c, mat, blobs, amb=0.16):
    """A heap of boulders: each (x, y, rx, ry) lit as a squashed ball, back to front."""
    m = np.zeros((c.h, c.w), bool)
    for (x, y, rx, ry) in blobs:
        e = c.ellipse(x, y, rx, ry); c.sphere(e, mat, x - rx * 0.3, y - ry * 0.4, rx * 1.2, ry * 1.25, amb=amb); m |= e
    return m

def prism(c, mat, cx, yb, w, h, lean=0.0, tip=None, lights=(0.86, 0.58, 0.26), grad=0.16, edge=True, streaks=(), split=None):
    """A big crystal (or glass blade) seen from the front: a six-sided prism showing three long faces (a narrow lit one on the left, a wide
    front, a narrow one in shade on the right) under a pointed tip, each face lit once and a little brighter toward the top, a bright line
    where the lit face meets the front, and optional streaks of inner light running along the front face [(offset across, from, to)].
    split: a light for the right half of the front face, so a big crystal shows four planes."""
    tip = tip if tip is not None else max(4, int(w * 0.8))
    top = yb - h; ts = top + tip
    xl = cx - w / 2.0; xa = cx - w / 2.0 + w * 0.24; xb = cx + w / 2.0 - w * 0.24; xr = cx + w / 2.0; xm = (xa + xb) / 2.0 + w * 0.06
    sk = lambda y: lean * (yb - y) / max(1.0, h)
    ax = cx - w * 0.06 + sk(top)
    faces = [[(xl + sk(yb), yb), (xl + sk(ts), ts), (ax, top), (xa + sk(ts + 1), ts + 1), (xa + sk(yb), yb)],
             [(xa + sk(yb), yb), (xa + sk(ts + 1), ts + 1), (ax, top), (xb + sk(ts + 1), ts + 1), (xb + sk(yb), yb)],
             [(xb + sk(yb), yb), (xb + sk(ts + 1), ts + 1), (ax, top), (xr + sk(ts), ts), (xr + sk(yb), yb)]]
    yy = np.mgrid[0:c.h, 0:c.w][0] + 0.5; m_all = np.zeros((c.h, c.w), bool)
    for f, lv in zip(faces, lights):
        m = c.poly(f) & ~c.lock
        L = lv + grad * np.clip((yb - yy) / max(1.0, h), 0, 1) - grad * 0.5
        L = np.where(yy < ts + 1, L + 0.08, L)                                            # the tip's faces catch more light
        c.m[m] = mat; c.l[m] = L[m]; m_all |= m
    if split is not None:                                                                 # the front's right half: a fourth plane, turned a little from the light
        fr = c.poly([(xm + sk(yb), yb), (xm + sk(ts + 2), ts + 2), (ax + 1, top + 2), (xb + sk(ts + 1), ts + 1), (xb + sk(yb), yb)]) & (c.m == mat)
        c.l[fr] = split
    if edge:
        for (x, y) in line_pts(xa + sk(yb - 2), yb - 2, xa + sk(ts + 2), ts + 2):
            if 0 <= y < c.h and 0 <= x < c.w and c.m[y, x] == mat: c.l[y, x] += 0.30
    for (off, y0, y1) in streaks:
        for (x, y) in line_pts(cx + off + sk(y0), y0, cx + off + sk(y1), y1):
            if 0 <= y < c.h and 0 <= x < c.w and c.m[y, x] == mat: c.l[y, x] += 0.22
    return m_all

# ================================================================ the Heartshard
def lm_great_crystal(seed=201):
    """The Heartshard: one colossal blue crystal standing in a broken geode, lesser crystals round it (violet and pink in its shade, blue
    in the light), streaks of pale light running up through its heart, and glints at the tips. It hums if you stand close (light:
    "crystal", 70 px up)."""
    w, h = 104, 140; c = Canvas(w, h, PAL, seed); cb = c.material('crystal_blue'); cv = c.material('crystal_violet'); cp = c.material('crystal_pink')
    rk = c.material('slate'); gc = c.material('crystal_violet')
    foot = h - 3; cx = 52
    # the geode behind: the back of its broken shell, a dark rim lined with small violet crystals
    rocks(c, rk, [(cx - 30, foot - 14, 16, 10), (cx + 30, foot - 15, 17, 11), (cx, foot - 15, 26, 8)], amb=0.10)
    for (x0, yb, cw, chh, ln) in ((cx - 40, foot - 18, 4, 7, -2), (cx - 32, foot - 21, 4, 9, -1), (cx + 27, foot - 22, 4, 9, 1), (cx + 36, foot - 19, 4, 7, 2)):
        crystal_point(c, gc, x0, yb, cw, chh, lean=ln, facets_light=FAC3)
    # lesser crystals behind the great one
    for (dx, yb, cw, chh, ln, m) in ((-30, foot - 12, 9, 46, -8, cv), (29, foot - 12, 10, 54, 7, cp), (-20, foot - 10, 12, 74, -5, cb), (20, foot - 10, 11, 64, 5, cv)):
        prism(c, m, cx + dx, yb, cw, chh, lean=ln, grad=0.0, streaks=((-1, yb - 6, yb - chh + 14),))
    # the great crystal, with light running up its heart
    prism(c, cb, cx, foot - 9, 28, 128, lean=-2, lights=(0.90, 0.60, 0.16), grad=0.0, streaks=((-3, foot - 22, 30), (0, foot - 40, 44)), split=0.42)
    # the front of the geode's shell, broken, and crystals at the great one's foot
    rocks(c, rk, [(cx - 38, foot - 6, 12, 7), (cx + 37, foot - 6, 13, 7), (cx - 16, foot - 3, 14, 5), (cx + 17, foot - 3, 14, 5)], amb=0.14)
    for (dx, yb, cw, chh, ln, m) in ((-11, foot - 3, 8, 30, -4, cv), (11, foot - 3, 8, 24, 4, cp), (-27, foot - 4, 6, 17, -5, cb), (27, foot - 4, 6, 15, 5, cv), (0, foot - 1, 6, 11, 0, cp)):
        prism(c, m, cx + dx, yb, cw, chh, lean=ln, grad=0.0)
    for (x, y) in ((cx - 3, 14), (cx - 21, 60), (cx + 21, 72), (cx - 29, 72), (cx + 29, 88), (cx - 11, 108)): c.put(x, y, ('foam', 2))
    for (x, y) in ((cx - 4, 14), (cx - 2, 14), (cx - 3, 13), (cx - 3, 15)): c.put(x, y, ('light_cool', 2))
    img = finish(c, (cx, foot + 0.5, 44.0, 4.0), steps={cb: ([0.34, 0.52, 0.70, 0.88], 0), cv: ([0.36, 0.56, 0.76], 1), cp: ([0.36, 0.56, 0.76], 1), rk: ([0.30, 0.52], 1)}, min_patch=3)
    return img

# ================================================================ the Black Spires
def lm_obsidian_spire(seed=211):
    """One of the Black Spires: a blade of black volcanic glass thrust up out of the ground and leaning a little, two lesser shards at its
    root, every plane lit once (deep violet where it faces the light, near black where it turns away), bright streaks along its edges and
    across its faces where the glass shines, and melt still glowing in the cracks at its foot ("glass from the mountain's own heart";
    light: "brazier", from the melt)."""
    w, h = 64, 120; c = Canvas(w, h, PAL, seed); ob = c.material('obsidian'); ba = c.material('basalt'); em = c.material('ember')
    foot = h - 3; cx = 32
    rocks(c, ba, [(cx - 15, foot - 4, 10, 5), (cx + 15, foot - 4, 10, 5), (cx, foot - 3, 17, 4)], amb=0.12)
    prism(c, ob, cx - 17, foot - 4, 9, 58, lean=-9, tip=12, lights=(0.62, 0.36, 0.12), grad=0.0, streaks=((-1, foot - 10, foot - 40),))
    prism(c, ob, cx + 16, foot - 4, 10, 74, lean=10, tip=13, lights=(0.62, 0.36, 0.12), grad=0.0, streaks=((0, foot - 12, foot - 52),))
    prism(c, ob, cx - 9, foot - 3, 7, 34, lean=-4, tip=9, lights=(0.62, 0.36, 0.12), grad=0.0)
    prism(c, ob, cx + 1, foot - 3, 16, 113, lean=4, tip=20, lights=(0.64, 0.36, 0.12), grad=0.0, streaks=((-2, foot - 14, foot - 60), (1, foot - 50, foot - 92)))
    for (x0, y0, x1, y1) in ((cx - 2, foot - 30, cx + 3, foot - 40), (cx - 2, foot - 62, cx + 2, foot - 70)):      # glints of reflection across the front
        for (x, y) in line_pts(x0, y0, x1, y1):
            if c.m[y, x] == ob: c.l[y, x] = 0.78
    for pts in ([(cx - 6, foot - 2), (cx - 4, foot - 9), (cx - 5, foot - 15)], [(cx + 5, foot - 2), (cx + 7, foot - 8)], [(cx - 16, foot - 2), (cx - 14, foot - 6)], [(cx + 14, foot - 2), (cx + 15, foot - 5)]):
        line = []
        for i in range(len(pts) - 1): line += line_pts(*pts[i], *pts[i + 1])
        for k, (x, y) in enumerate(line):
            c.step(x, y, em, 3 if k % 3 else 2)
            if c.m[y, x + 1] >= 0: c.step(x + 1, y, em, 1)
    c.put(cx + 2, foot - 109, ('light_magic', 1))
    img = finish(c, (cx, foot + 0.5, 22.0, 3.0), steps={ob: ([0.20, 0.40, 0.62, 0.80], 0), ba: ([0.36, 0.58], 1)}, min_patch=3)
    return img

# ================================================================ the Ember Altar
def block_tier(c, mat, x0, x1, y_top, y_face, y_bot, amb=0.18, joints=()):
    """One tier of a stepped dais of dressed stone: its top (lit), its front face, mortar joints cut into the face at the given x places."""
    top = c.rect(int(x0), int(y_top), int(x1), int(y_face)); c.face(top, mat, (-0.25, -0.95, 0.3), amb=amb)
    face = c.rect(int(x0), int(y_face), int(x1), int(y_bot)); c.face(face, mat, (-0.2, 0.25, 1.0), amb=amb)
    for x in joints:
        for y in range(int(y_face) + 1, int(y_bot)):
            if c.m[y, int(x)] == mat: c.l[y, int(x)] -= 0.30
    for x in range(int(x0), int(x1)):                                                  # the lit lip along the top edge of the face
        if c.m[int(y_face), x] == mat: c.l[int(y_face), x] += 0.18
    return top | face

def flames(c, fi, cx, base_y, w, h, seed=0):
    """A fire: tongues of flame, white-gold at the heart, orange, then red at the edges, licking upward (whole pixels, no blur)."""
    yy, xx = np.mgrid[0:c.h, 0:c.w] + 0.5; r = random.Random(seed)
    m = np.zeros((c.h, c.w), bool)
    for k in range(5):                                                                 # five tongues, the middle one tallest
        tx = cx + (k - 2) * w * 0.2 + r.uniform(-1, 1); th = h * (1.0 - abs(k - 2) * 0.22) * r.uniform(0.85, 1.05); tw = w * 0.24
        t = np.clip((base_y - yy) / th, 0, 1); half = tw * (1 - t) ** 0.8 * (1 + 0.15 * np.sin(yy * 0.9 + k))
        m |= (yy <= base_y) & (yy >= base_y - th) & (np.abs(xx - tx - (t * 1.5 * (k - 2) * 0.3)) <= half)
    heat = 1.0 - np.clip(np.abs(xx - cx) / (w * 0.6), 0, 1) * 0.6 - np.clip((base_y - yy) / h, 0, 1) * 0.55
    c.m[m] = fi; c.l[m] = np.clip(heat[m], 0.05, 1.0)
    return m

def lm_altar(seed=221):
    """The Ember Altar: a dais of basalt blocks in three steps, a stair cut up its front, and on the top a bronze fire bowl where the cult
    keeps a fire burning; two lesser braziers burn on the lowest step, and their offerings (bones, a skull, a broken urn) lie at its foot.
    Light: "brazier", from the great bowl."""
    w, h = 104, 80; c = Canvas(w, h, PAL, seed); ba = c.material('basalt'); br = c.material('copper'); fi = c.material('fire'); bn = c.material('fur_cream'); em = c.material('ember')
    foot = h - 3; cx = 52
    block_tier(c, ba, 4, 100, foot - 20, foot - 14, foot - 1, joints=(16, 30, 44, 60, 74, 88))
    block_tier(c, ba, 16, 88, foot - 32, foot - 27, foot - 20, joints=(28, 42, 62, 76))
    block_tier(c, ba, 28, 76, foot - 42, foot - 38, foot - 32, joints=(40, 64))
    st = c.material('stone_warm')
    for i, (y0, y1, hw) in enumerate(((foot - 14, foot - 1, 10), (foot - 27, foot - 20, 8), (foot - 38, foot - 32, 7))):      # the stair up the front
        for k in range(0, y1 - y0, 3):
            tread = c.rect(cx - hw, y0 + k, cx + hw, y0 + k + 1); c.fill(tread, st, 0.82)
            riser = c.rect(cx - hw, y0 + k + 1, cx + hw, min(y1, y0 + k + 3)); c.fill(riser, st, 0.46)
    for (y0, xs) in ((foot - 10, (10, 23, 37, 63, 77, 90)), (foot - 25, (22, 35, 66, 79))):    # carved panels sunk into the faces: dark on their top and left, lit on their foot
        for x in xs:
            for yy0 in range(y0, y0 + 5):
                for xx0 in range(x, x + 6):
                    if c.m[yy0, xx0] != ba: continue
                    c.l[yy0, xx0] = 0.10 if (yy0 == y0 or xx0 == x) else (0.62 if yy0 == y0 + 4 else 0.30)
    bowl = c.ellipse(cx, foot - 46, 13, 4) | c.poly([(cx - 13, foot - 46), (cx + 13, foot - 46), (cx + 8, foot - 41), (cx - 8, foot - 41)])
    c.sphere(bowl, br, cx - 5, foot - 49, 15, 8, amb=0.2)
    stem = c.rect(cx - 3, foot - 42, cx + 3, foot - 38); c.cylinder(stem, br, cx - 3, cx + 3, amb=0.2)
    rim = c.ellipse(cx, foot - 47, 12, 2.6) & ~c.ellipse(cx, foot - 47.5, 10, 1.6); c.fill(rim & (c.m == br), br, 0.9)
    flames(c, fi, cx, foot - 47, 22, 28, seed=3)
    for bx in (14, 90):                                                                # the lesser braziers on the lowest step
        b = c.ellipse(bx, foot - 22, 5, 2) | c.poly([(bx - 5, foot - 22), (bx + 5, foot - 22), (bx + 2, foot - 19), (bx - 2, foot - 19)])
        c.sphere(b, br, bx - 2, foot - 24, 6, 4, amb=0.2); flames(c, fi, bx, foot - 22, 8, 11, seed=bx)
    for (x, y) in ((22, foot - 6), (23, foot - 7), (24, foot - 7), (25, foot - 6)): c.step(x, y, em, 2)          # an ember-lit crack in the lowest face
    for (x, y) in ((79, foot - 10), (80, foot - 9), (80, foot - 8)): c.step(x, y, em, 2)
    sk = c.ellipse(31, foot - 1, 3, 2.4); c.sphere(sk, bn, 30, foot - 3, 4, 3, amb=0.4); c.step(30, foot - 1, bn, 0); c.step(32, foot - 1, bn, 0)   # a skull
    for (x0, y0, x1, y1) in ((66, foot, 72, foot - 2), (69, foot - 2, 74, foot)): 
        for (x, y) in line_pts(x0, y0, x1, y1): c.m[y, x] = bn; c.l[y, x] = 0.7
    img = finish(c, (cx, foot + 0.5, 50.0, 3.2), steps={ba: ([0.26, 0.44, 0.64], 1), br: ([0.36, 0.56, 0.78], 1), fi: ([0.30, 0.52, 0.72, 0.88], 1), bn: ([0.5, 0.7], 2), st: ([0.6], 2)}, min_patch=3)
    return img

# ================================================================ the Frost Gate
def lm_ice_arch(seed=231):
    """The Frost Gate: an arch of glacier ice that grew where no one built one. Two thick legs of blue ice rise from drifts of snow and meet
    in a heavy span, the ice laid down in layers that follow its curve, lit along its outer top left and in shade on its inner face; snow
    lies deep along its top; icicles hang from the underside of the span; dark stones are frozen into its legs. You walk under it: only
    the legs are solid (IslePlan.ARCH, three tiles either side of its middle)."""
    w, h = 112, 88; c = Canvas(w, h, PAL, seed); ic = c.material('ice'); sn = c.material('snow'); st = c.material('slate')
    foot = h - 3; cx = 56
    yy, xx = np.mgrid[0:h, 0:w] + 0.5
    ro = np.sqrt(((xx - cx) / 55.5) ** 2 + ((yy - foot - 1) / 85.0) ** 2)                   # how far out toward the arch's outer face (1 = on it)
    ri = np.sqrt(((xx - cx) / 35.5) ** 2 + ((yy - foot - 2) / 63.0) ** 2)                   # and toward the opening (1 = on its inner face)
    arch = (ro <= 1.0) & (ri > 1.0) & (yy <= foot)
    t = np.clip((ri - 1.0) / np.maximum(0.05, (ri - 1.0) + (1.0 - ro)), 0, 1)               # 0 at the inner face, 1 at the outer
    ang = np.arctan2(yy - foot, xx - cx)
    rx_, ry_ = (xx - cx) / 55.5, (yy - foot) / 85.0; rl = np.sqrt(rx_ ** 2 + ry_ ** 2) + 1e-6   # the way out from the arch's middle, at each pixel
    ux, uy = rx_ / rl, ry_ / rl
    k = (2.0 * t - 1.0) * 0.85                                                             # the band is round in section: out at its outer edge, in at its inner
    nx, ny = ux * k, uy * k; nz = np.sqrt(np.clip(1.0 - nx * nx - ny * ny, 0, 1))
    L = np.array([-0.55, -0.70, 0.46]); L = L / np.linalg.norm(L)
    lit = 0.30 + 0.70 * np.clip(nx * L[0] + ny * L[1] + nz * L[2], 0, 1)
    c._put(arch, ic, lit)
    side = -np.cos(ang + 0.6)
    for lay in (0.30, 0.55, 0.78):                                                         # the layers it grew in, following its curve
        band = arch & (np.abs(t - lay) < 0.035); c.l[band] -= 0.14
    cap = arch & (ro > 0.91) & (yy < foot - 30)                                              # snow along the top of the span, deep
    drip = arch & (ro > 0.86) & (yy < foot - 36) & (np.sin(xx * 0.55) > 0.45)
    c.m[cap | drip] = sn; c.l[cap | drip] = (0.45 + 0.5 * np.clip(side, 0, 1))[cap | drip]
    for x in range(22, 92, 3):                                                             # icicles under the span
        ys = np.nonzero(arch[:, x])[0]
        if len(ys) == 0 or ys.max() > foot - 30: continue
        y0 = ys.max() + 1; n = 3 + (x * 7) % 6
        for k in range(n):
            if y0 + k >= h: break
            c.m[y0 + k, x] = ic; c.l[y0 + k, x] = 0.84 if k < n - 2 else 0.5
            if k < n // 2 and c.m[y0 + k, x + 1] < 0: c.m[y0 + k, x + 1] = ic; c.l[y0 + k, x + 1] = 0.40
    for pts in ([(14, foot - 50), (17, foot - 44), (16, foot - 38)], [(97, foot - 20), (94, foot - 13)], [(30, 30), (34, 26)]):      # cracks in the ice
        line = []
        for i in range(len(pts) - 1): line += line_pts(*pts[i], *pts[i + 1])
        for (x, y) in line:
            if c.m[y, x] == ic: c.l[y, x] = 0.30
    drift = c.ellipse(11, foot - 0.5, 13, 3.0) | c.ellipse(101, foot - 0.5, 13, 3.0); c.sphere(drift, sn, 8, foot - 3, 13, 4, amb=0.42)
    img = finish(c, None, steps={ic: ([0.40, 0.56, 0.72, 0.86], 0), sn: ([0.55, 0.72], 4), st: ([0.4], 1)})
    img = contact_shadow(img, 11, foot + 0.5, 14, 2.6, pal=PAL); img = contact_shadow(img, 101, foot + 0.5, 14, 2.6, pal=PAL)
    return img

# ================================================================ the Cutters' Mine
def timber(c, wd, x0, y0, x1, y1, vertical=True):
    """A squared beam: lit on its left (upright) or top (lying), a dark seam on the far side."""
    m = c.rect(int(x0), int(y0), int(x1), int(y1))
    if vertical: c.cylinder(m, wd, x0 - 0.5, x1 + 0.5, amb=0.3)
    else: c.face(m, wd, (-0.1, -0.9, 0.4), amb=0.3); c.add(m & c.rect(int(x0), int(y1) - 1, int(x1), int(y1)), -0.3)
    return m

def lm_mine(seed=241):
    """The Cutters' Mine: an adit cut into a hill of grey rock shot through with blue and pink crystal. Its mouth is framed in heavy timber
    (two posts, a lintel, braces), dark inside; rails run out of it onto the ground; a lantern hangs from the lintel (light: "lamp")."""
    w, h = 104, 84; c = Canvas(w, h, PAL, seed); rk = c.material('slate'); wd = c.material('wood'); ir = c.material('iron'); cb = c.material('crystal_blue'); cp = c.material('crystal_pink'); lt = c.material('fire'); dk = c.material('ink')
    foot = h - 3; cx = 52
    hill = [(cx - 50, foot), (cx - 46, foot - 26), (cx - 36, foot - 50), (cx - 18, foot - 66), (cx + 4, foot - 72), (cx + 26, foot - 62), (cx + 42, foot - 44), (cx + 50, foot - 20), (cx + 51, foot)]
    m = c.poly(hill)
    faces = [([(cx - 50, foot), (cx - 46, foot - 26), (cx - 36, foot - 50), (cx - 18, foot - 66), (cx - 6, foot - 40), (cx - 16, foot)], (-0.75, -0.45, 0.5)),
             ([(cx - 18, foot - 66), (cx + 4, foot - 72), (cx + 26, foot - 62), (cx + 14, foot - 38), (cx - 6, foot - 40)], (-0.2, -0.9, 0.4)),
             ([(cx - 16, foot), (cx - 6, foot - 40), (cx + 14, foot - 38), (cx + 18, foot)], (-0.1, 0.0, 1.0)),
             ([(cx + 18, foot), (cx + 14, foot - 38), (cx + 26, foot - 62), (cx + 42, foot - 44), (cx + 50, foot - 20), (cx + 51, foot)], (0.85, -0.2, 0.45))]
    facets(c, faces, rk, amb=0.14)
    for (x0, y0, x1, y1) in ((cx - 47, foot - 22, cx - 17, foot - 19), (cx + 19, foot - 18, cx + 49, foot - 23), (cx - 40, foot - 40, cx - 14, foot - 44), (cx + 16, foot - 42, cx + 40, foot - 38),
                             (cx - 20, foot - 58, cx + 14, foot - 60)):                   # ledges: the rock's beds, a dark seam under a lit lip
        for (x, y) in line_pts(x0, y0, x1, y1):
            if c.m[y, x] == rk: c.l[y, x] = 0.08
            if c.m[y - 1, x] == rk: c.l[y - 1, x] += 0.22
    rocks(c, rk, [(cx - 44, foot - 3, 7, 4), (cx - 34, foot - 2, 5, 3), (cx + 30, foot - 2, 6, 3.5), (cx + 42, foot - 3, 7, 4.5)], amb=0.16)      # rubble from the digging
    for (x0, yb, cw, chh, ln, mt) in ((cx - 37, foot - 42, 5, 11, -1.8, cb), (cx - 31, foot - 40, 4, 8, -0.6, cb), (cx - 27, foot - 41, 3, 5, 0.4, cp), (cx + 29, foot - 44, 5, 12, 1.6, cp), (cx + 35, foot - 42, 4, 8, 2.2, cb),
                                      (cx - 9, foot - 61, 4, 9, -0.8, cp), (cx + 3, foot - 64, 5, 11, 0.6, cb), (cx - 41, foot - 14, 4, 8, -1.4, cp), (cx + 39, foot - 16, 5, 9, 1.2, cb)):
        crystal_point(c, mt, x0, yb, cw, chh, lean=ln, facets_light=FAC3)
    door = c.poly([(cx - 12, foot), (cx - 12, foot - 26), (cx - 9, foot - 30), (cx + 9, foot - 30), (cx + 12, foot - 26), (cx + 12, foot)]); c.fill(door, dk, 0.0)
    timber(c, wd, cx - 15, foot - 32, cx - 11, foot); timber(c, wd, cx + 11, foot - 32, cx + 15, foot)
    timber(c, wd, cx - 17, foot - 35, cx + 17, foot - 31, vertical=False)
    for (x0, y0, x1, y1) in ((cx - 11, foot - 26, cx - 7, foot - 31), (cx + 11, foot - 26, cx + 7, foot - 31)):      # braces in the corners
        for (x, y) in line_pts(x0, y0, x1, y1): c.m[y, x] = wd; c.l[y, x] = 0.5; c.m[y, x + 1] = wd; c.l[y, x + 1] = 0.35
    for (x, y) in line_pts(cx + 7, foot - 31, cx + 7, foot - 27): c.m[y, x] = ir; c.l[y, x] = 0.5            # the lantern on its hook
    lan = c.rect(cx + 5, foot - 27, cx + 10, foot - 21); c.fill(lan, ir, 0.4); c.fill(c.rect(cx + 6, foot - 26, cx + 9, foot - 22), lt, 0.92)
    for rx in (cx - 6, cx + 4):                                                          # the rails, running out of the dark onto the ground
        for y in range(foot - 8, foot + 1):
            c.m[y, rx] = ir; c.l[y, rx] = 0.75; c.m[y, rx + 1] = ir; c.l[y, rx + 1] = 0.45
    for y in range(foot - 7, foot + 1, 3): c.fill(c.rect(cx - 8, y, cx + 8, y + 1), wd, 0.55)
    img = finish(c, (cx, foot + 0.5, 48.0, 3.0), steps={rk: ([0.32, 0.48, 0.66], 1), wd: ([0.38, 0.58], 1), ir: ([0.42, 0.62], 1), cb: ([0.40, 0.62, 0.80], 1), cp: ([0.40, 0.62, 0.80], 1), lt: ([0.5, 0.8], 3), dk: ([0.3], 0)}, min_patch=3)
    return img

# ================================================================ the Icebound Ship
def lm_frozen_ship(seed=251):
    """The Icebound Ship, frozen in one night, crew and all: a two-masted ship locked in a ridge of heaved ice, listing a little with her bow
    lifted, her planked hull rimed along its seams, closed gunports, a stern castle with dark windows, snow lying on her deck and along
    every yard, her topsail frozen stiff and torn, the foresail in rags, icicles hanging from the rail and bowsprit, and slabs of the lake's
    ice pushed up against her side."""
    w, h = 150, 112; c = Canvas(w, h, PAL, seed); hl = c.material('wood_dark'); lw = c.material('wood_light'); ms = c.material('bark_dark'); sl = c.material('cloth_white')
    ic = c.material('ice'); sn = c.material('snow'); rp = c.material('bark_dark'); dk = c.material('ink')
    foot = h - 3; ang = math.radians(-4.0); ox, oy = 76.0, 76.0                                  # the ship lists: everything turns 4 degrees, bow up
    def R(x, y):
        dx, dy = x - ox, y - oy; return (ox + dx * math.cos(ang) - dy * math.sin(ang), oy + dx * math.sin(ang) + dy * math.cos(ang))
    def poly(pts): return c.poly([R(x, y) for (x, y) in pts])
    def line(x0, y0, x1, y1): a0 = R(x0, y0); a1 = R(x1, y1); return line_pts(a0[0], a0[1], a1[0], a1[1])
    yy, xx = np.mgrid[0:h, 0:w] + 0.5
    # ---- masts, yards and bowsprit (the sails and hull go over their feet)
    for (mx, top, bot) in ((64, 6, 72), (102, 18, 72)):
        for (x, y) in line(mx, top, mx, bot):
            for d in (-1, 0, 1):
                if 0 <= x + d < w: c.m[y, x + d] = ms; c.l[y, x + d] = (0.7, 0.5, 0.3)[d + 1]
    for (mx, y, hw) in ((64, 14, 18), (64, 40, 16), (102, 28, 14)):
        for (x, yv) in line(mx - hw, y, mx + hw, y):
            c.m[yv, x] = ms; c.l[yv, x] = 0.6; c.m[yv + 1, x] = ms; c.l[yv + 1, x] = 0.35
    for (x, y) in line(128, 60, 147, 44):
        c.m[y, x] = ms; c.l[y, x] = 0.65; c.m[y + 1, x] = ms; c.l[y + 1, x] = 0.35
    # ---- rigging: dark lines from the mast heads to the rail and the bowsprit
    for (x0, y0, x1, y1) in ((64, 7, 30, 62), (64, 7, 92, 66), (102, 19, 128, 61), (102, 19, 82, 66), (64, 7, 102, 19)):
        for (x, y) in line(x0, y0, x1, y1):
            if c.m[y, x] < 0: c.m[y, x] = rp; c.l[y, x] = 0.25
    # ---- sails: the main topsail set and frozen, torn along its foot; the course furled on its yard; the foresail in rags
    top_sail = poly([(48, 16), (80, 16), (78, 30), (72, 34), (68, 30), (60, 35), (53, 31), (49, 33)])
    c._put(top_sail, sl, 0.86 - np.clip((xx - 48) / 60.0, 0, 0.5))
    for (x0, y0, x1, y1) in ((56, 17, 55, 30), (64, 17, 64, 31), (72, 17, 73, 30)):      # its folds, frozen in
        for (x, y) in line(x0, y0, x1, y1):
            if c.m[y, x] == sl: c.l[y, x] -= 0.22
    furl = poly([(49, 42), (79, 42), (79, 45), (49, 45)]); c._put(furl, sl, 0.7); c.add(poly([(49, 44), (79, 44), (79, 45), (49, 45)]) & (c.m == sl), -0.3)
    rag = poly([(90, 30), (114, 30), (112, 38), (107, 44), (104, 39), (98, 47), (92, 41)]); c._put(rag, sl, 0.74 - np.clip((xx - 90) / 50.0, 0, 0.4))
    # ---- the hull: planked, rising to the stem at the bow and to the stern castle
    rail = lambda x: 62.0 - 0.0006 * (x - 76) ** 2 * 6.0 - (6.0 if x < 34 else 0.0)
    hull = poly([(14, 50), (34, 50), (34, 56), (60, 59), (100, 59), (124, 55), (134, 50), (131, 66), (124, 86), (26, 88), (16, 74)])
    c._put(hull, hl, 0.62 - 0.36 * np.clip((yy - 54) / 28.0, 0, 1))
    for k, yv in enumerate((61, 66, 71, 76)):                                             # the strakes: a seam every five rows
        for (x, y) in line(18, yv, 128, yv - (1 if k == 0 else 0)):
            if c.m[y, x] == hl: c.l[y, x] -= 0.20
    for gx in (50, 66, 82, 98):                                                           # closed gunports
        g = poly([(gx, 63), (gx + 4, 63), (gx + 4, 66), (gx, 66)]); c.fill(g & (c.m == hl), hl, 0.04)
    castle = poly([(14, 40), (34, 42), (34, 52), (14, 52)]); c._put(castle, hl, 0.56)
    for wx in (17, 23, 29):
        win = poly([(wx, 44), (wx + 3, 44), (wx + 3, 48), (wx, 48)]); c.fill(win, dk, 0.1)
    cap = poly([(13, 38), (35, 40), (35, 42), (13, 41)]); c.m[cap] = sn; c.l[cap] = 0.88               # snow on the castle's roof
    railm = poly([(34, 55), (60, 58), (100, 58), (124, 54), (134, 49), (134, 51), (124, 57), (100, 60), (60, 60), (34, 57)]); c._put(railm, lw, 0.7)
    deck = poly([(34, 52), (60, 55), (100, 55), (124, 51), (132, 47), (134, 49), (124, 54), (100, 58), (60, 58), (34, 55)])
    c.m[deck] = sn; c.l[deck] = (0.55 + 0.35 * np.clip((130 - xx) / 110.0, 0, 1))[deck]
    for (x, y) in ((48, 53), (49, 53), (50, 53), (86, 54), (87, 54), (88, 54), (89, 54)):      # snow-buried lumps on deck: a coil, a crate
        q = R(x, y); c.m[int(q[1]), int(q[0])] = sn; c.l[int(q[1]), int(q[0])] = 0.95
    for (x0, x1, y) in ((46, 82, 13), (48, 80, 39), (88, 116, 27)):                         # snow along the yards
        for (x, yv) in line(x0, y, x1, y): c.m[yv, x] = sn; c.l[yv, x] = 0.85 if x < (x0 + x1) / 2 else 0.6
    for x in (38, 45, 49, 58, 66, 71, 80, 87, 95, 101, 110, 116, 123):                   # icicles from the rail, uneven
        q = R(x, 60.5 if x > 34 else 57); y0 = int(q[1]) + 1; x0 = int(q[0]); n = 2 + (x * 7) % 4
        for k in range(n):
            if 0 <= y0 + k < h and c.m[y0 + k, x0] == hl: c.m[y0 + k, x0] = ic; c.l[y0 + k, x0] = 0.88 if k < n - 1 else 0.6
    # ---- the ice heaved up against her side, and the drift in front
    slabs = [([(2, foot - 2), (8, 80), (20, 74), (30, 82), (26, foot - 1)], (-0.75, -0.45, 0.5)), ([(24, foot - 1), (30, 82), (42, 76), (54, 84), (52, foot - 2)], (0.35, -0.55, 0.75)),
             ([(50, foot - 2), (54, 84), (68, 78), (82, 84), (80, foot - 3)], (-0.5, -0.6, 0.6)), ([(78, foot - 3), (82, 84), (96, 77), (110, 83), (108, foot - 2)], (0.4, -0.5, 0.75)),
             ([(106, foot - 2), (110, 82), (124, 74), (138, 80), (147, foot - 3)], (0.7, -0.45, 0.55))]
    for pts, n in slabs:
        facets(c, [(pts, n)], ic, amb=0.30)
        for i in range(len(pts) - 1):                                                     # the slab's edges: a deep line where it meets the next
            if i in (0, len(pts) - 2):
                for (x, y) in line_pts(*pts[i], *pts[i + 1]):
                    if 0 <= x < w and 0 <= y < h and c.m[y, x] == ic: c.l[y, x] = 0.25
        top = pts[1:-1]
        for i in range(len(top) - 1):                                                     # snow along the slab's top, two rows
            for (x, y) in line_pts(*top[i], *top[i + 1]):
                for d in (0, 1):
                    if 0 <= x < w and 0 <= y + d < h and c.m[y + d, x] == ic: c.m[y + d, x] = sn; c.l[y + d, x] = 0.86 if d == 0 else 0.6
    drift = c.ellipse(75, foot - 1, 72, 3.6); c.sphere(drift & ~(c.m >= 0), sn, 55, foot - 3, 74, 5, amb=0.45)
    img = finish(c, (75, foot + 0.5, 70.0, 3.2), steps={hl: ([0.26, 0.42, 0.58], 1), lw: ([0.5], 2), ms: ([0.42, 0.6], 1), sl: ([0.42, 0.62, 0.80], 1), ic: ([0.42, 0.62, 0.82], 1), sn: ([0.55, 0.72], 4), dk: ([0.3], 0)}, min_patch=3)
    return img

# ================================================================ the mouths of the dungeons, and of the secret caves
def mound(c, mat, cx, foot, hw, hh, amb=0.16, seed=0, cracks=True):
    """A hump of rock or ice with a rough, uneven crown: planes lit from the top left (a lit left shoulder, the top, a shaded right), boulders
    at its shoulders, a few cracks with a lit lip, its foot in shade."""
    r = random.Random(seed)
    j = lambda v: v + r.uniform(-2.5, 2.5)
    L = [(cx - hw, foot), (cx - hw + 3, foot - hh * 0.40), (j(cx - hw * 0.72), j(foot - hh * 0.70)), (j(cx - hw * 0.42), foot - hh * 0.93), (cx - hw * 0.12, foot - hh * 0.55), (cx - hw * 0.28, foot)]
    T = [(j(cx - hw * 0.42), foot - hh * 0.93), (j(cx - hw * 0.15), foot - hh * 0.99), (j(cx + hw * 0.12), foot - hh), (j(cx + hw * 0.48), foot - hh * 0.84), (cx + hw * 0.30, foot - hh * 0.50), (cx - hw * 0.12, foot - hh * 0.55)]
    F = [(cx - hw * 0.28, foot), (cx - hw * 0.12, foot - hh * 0.55), (cx + hw * 0.30, foot - hh * 0.50), (cx + hw * 0.36, foot)]
    Rt = [(cx + hw * 0.36, foot), (cx + hw * 0.30, foot - hh * 0.50), (j(cx + hw * 0.48), foot - hh * 0.84), (j(cx + hw * 0.76), j(foot - hh * 0.62)), (cx + hw - 2, foot - hh * 0.34), (cx + hw, foot)]
    m = facets(c, [(L, (-0.78, -0.42, 0.48)), (T, (-0.2, -0.9, 0.4)), (F, (-0.1, 0.0, 1.0)), (Rt, (0.85, -0.2, 0.45))], mat, amb=amb)
    rocks(c, mat, [(cx - hw + 5, foot - 4, 6, 4.5), (cx + hw - 5, foot - 3, 7, 4)], amb=amb)
    if cracks:
        for pts in ([(cx - hw * 0.6, foot - hh * 0.75), (cx - hw * 0.5, foot - hh * 0.6), (cx - hw * 0.55, foot - hh * 0.45)], [(cx + hw * 0.6, foot - hh * 0.7), (cx + hw * 0.7, foot - hh * 0.5)]):
            line = []
            for i in range(len(pts) - 1): line += line_pts(*pts[i], *pts[i + 1])
            for (x, y) in line:
                if c.m[y, x] == mat: c.l[y, x] = 0.05; (c.l.__setitem__((y + 1, x), c.l[y + 1, x] + 0.2) if c.m[y + 1, x] == mat else None)
    c.add(c.rect(0, int(foot - 4), c.w, c.h) & (c.m == mat), -0.12)
    return m

def mouth_tundra(seed=261):
    """The Troll Ice Caves: a dark arched mouth in a hump of glacier ice, snow lying deep on its top, icicles hanging over the opening like
    teeth, and two great tusks the trolls planted either side of the way in."""
    w, h = 76, 60; c = Canvas(w, h, PAL, seed); ic = c.material('ice'); sn = c.material('snow'); dk = c.material('ink'); bn = c.material('fur_cream')
    foot = h - 3; cx = 38
    mound(c, ic, cx, foot, 34, 52, amb=0.34, seed=1)
    yy, xx = np.mgrid[0:h, 0:w] + 0.5
    cap = (c.m == ic) & (yy < foot - 34 + 4 * np.sin(xx * 0.4)); c.m[cap] = sn; c.l[cap] = (0.5 + 0.45 * np.clip((cx + 4 - xx) / 30.0, 0, 1))[cap]
    door = (((xx - cx) / 12.0) ** 2 + ((yy - foot) / 24.0) ** 2 <= 1.0) & (yy <= foot); c.fill(door, dk, 0.0)
    rimm = (((xx - cx) / 14.0) ** 2 + ((yy - foot) / 26.0) ** 2 <= 1.0) & ~door & (c.m == ic); c.l[rimm] = 0.92          # the lit lip of the opening
    for x in range(cx - 10, cx + 11, 3):                                                  # icicles over the mouth
        ys = np.nonzero(door[:, x])[0]
        if len(ys) == 0: continue
        y0 = ys.min(); n = 3 + (x * 3) % 4
        for k in range(n):
            if door[y0 + k, x]: c.m[y0 + k, x] = ic; c.l[y0 + k, x] = 0.9 if k < n - 1 else 0.6
    for (tx, sgn) in ((cx - 18, -1), (cx + 18, 1)):                                        # the tusks, planted either side, curving out and up, dark-edged ivory
        pts = curve_pts([(tx, foot), (tx + sgn * 1, foot - 8), (tx + sgn * 4, foot - 16), (tx + sgn * 9, foot - 21), (tx + sgn * 12, foot - 22)])
        n = len(pts)
        for k, (x, y) in enumerate(pts):
            wdt = 4 if k < n * 0.4 else (3 if k < n * 0.75 else 2)
            for d in range(wdt):
                xx_ = x + d - wdt // 2
                if not (0 <= xx_ < w): continue
                edge = d == 0 or d == wdt - 1
                c.put(xx_, y, ('fur_cream', 1) if edge else (('fur_cream', 4) if d == 1 else ('fur_cream', 3)))
    drift = c.ellipse(cx - 20, foot - 0.5, 14, 2.6) | c.ellipse(cx + 22, foot - 0.5, 12, 2.4); c.sphere(drift & ~(c.m >= 0), sn, cx - 24, foot - 2, 14, 3.5, amb=0.4)
    return finish(c, (cx, foot + 0.5, 34.0, 2.8), steps={ic: ([0.42, 0.60, 0.78], 1), sn: ([0.55, 0.72], 4), dk: ([0.3], 0), bn: ([0.6], 2)})

def mouth_volcanic(seed=263):
    """The Cinder Vents: a jagged mouth in a hump of black basalt, the dark inside lit red by the melt below, cracks in the rock glowing,
    sulphur caked round the lip (light: "lava")."""
    w, h = 76, 60; c = Canvas(w, h, PAL, seed); ba = c.material('basalt'); fi = c.material('lava'); em = c.material('ember'); su = c.material('gold')
    foot = h - 3; cx = 38
    mound(c, ba, cx, foot, 34, 52, amb=0.16, seed=2)
    yy, xx = np.mgrid[0:h, 0:w] + 0.5
    door = (((xx - cx) / 12.0) ** 2 + ((yy - foot) / 23.0) ** 2 <= 1.0) & (yy <= foot) & ~((np.abs(xx - cx) > 7) & (yy < foot - 14 - (xx % 3)))
    glow = 1.0 - np.clip(np.sqrt(((xx - cx) / 12.0) ** 2 + ((yy - foot) / 18.0) ** 2), 0, 1); c._put(door, fi, 0.04 + 0.85 * glow)
    for pts in ([(cx - 26, foot - 6), (cx - 22, foot - 16), (cx - 24, foot - 26)], [(cx + 22, foot - 4), (cx + 25, foot - 14), (cx + 21, foot - 24)], [(cx - 6, foot - 30), (cx - 2, foot - 38), (cx + 3, foot - 44)]):
        line = []
        for i in range(len(pts) - 1): line += line_pts(*pts[i], *pts[i + 1])
        for k, (x, y) in enumerate(line): c.step(x, y, em, 3 if k % 3 else 2)
    for (x, y) in ((cx - 13, foot - 18), (cx - 14, foot - 17), (cx - 13, foot - 16), (cx + 12, foot - 20), (cx + 13, foot - 19)): c.step(x, y, su, 2)
    return finish(c, (cx, foot + 0.5, 34.0, 2.8), steps={ba: ([0.30, 0.48, 0.66], 1), fi: ([0.25, 0.5, 0.7], 1)})

def mouth_crystal(seed=267):
    """The Shardglass Mine: a timber-framed mouth cut into a hump of grey rock grown over with blue and pink crystal."""
    w, h = 76, 60; c = Canvas(w, h, PAL, seed); rk = c.material('stone'); wd = c.material('wood'); dk = c.material('ink'); cb = c.material('crystal_blue'); cp = c.material('crystal_pink')
    foot = h - 3; cx = 38
    mound(c, rk, cx, foot, 34, 50, amb=0.16, seed=3)
    for (x0, yb, cw, chh, ln, mt) in ((cx - 26, foot - 18, 5, 12, -2.0, cb), (cx - 20, foot - 30, 4, 9, -1.0, cp), (cx + 18, foot - 28, 5, 13, 1.5, cb), (cx + 24, foot - 14, 4, 9, 2.0, cp),
                                      (cx - 4, foot - 42, 4, 10, 0.0, cb), (cx + 4, foot - 40, 3, 7, 1.0, cp)):
        crystal_point(c, mt, x0, yb, cw, chh, lean=ln, facets_light=FAC3)
    door = c.rect(cx - 9, foot - 22, cx + 9, foot + 1); c.fill(door, dk, 0.0)
    timber(c, wd, cx - 12, foot - 24, cx - 9, foot + 1); timber(c, wd, cx + 9, foot - 24, cx + 12, foot + 1); timber(c, wd, cx - 14, foot - 27, cx + 14, foot - 23, vertical=False)
    return finish(c, (cx, foot + 0.5, 34.0, 2.8), steps={rk: ([0.32, 0.50, 0.68], 1), wd: ([0.4, 0.6], 1), dk: ([0.3], 0), cb: ([0.4, 0.62, 0.8], 1), cp: ([0.4, 0.62, 0.8], 1)})

def cave_mouth(seed=271):
    """The way into a secret cave, in any zone: a knuckle of grey rock with a low dark mouth at its foot, loose stones fallen round it."""
    w, h = 56, 44; c = Canvas(w, h, PAL, seed); rk = c.material('stone'); dk = c.material('ink')
    foot = h - 3; cx = 28
    mound(c, rk, cx, foot, 25, 38, amb=0.16, seed=4)
    yy, xx = np.mgrid[0:h, 0:w] + 0.5
    door = (((xx - cx) / 10.0) ** 2 + ((yy - foot) / 15.0) ** 2 <= 1.0) & (yy <= foot); c.fill(door, dk, 0.0)
    lip = (((xx - cx) / 12.0) ** 2 + ((yy - foot) / 17.0) ** 2 <= 1.0) & ~door & (c.m == rk) & (yy < foot - 6); c.l[lip] += 0.25
    rocks(c, rk, [(cx - 19, foot - 1, 4, 2.6), (cx + 17, foot - 1, 5, 3), (cx + 23, foot - 2, 3, 2.2)], amb=0.2)
    return finish(c, (cx, foot + 0.5, 25.0, 2.6), steps={rk: ([0.32, 0.50, 0.68], 1), dk: ([0.3], 0)})

PIECES = {'lm_great_crystal': lm_great_crystal, 'lm_obsidian_spire': lm_obsidian_spire, 'lm_altar': lm_altar, 'lm_ice_arch': lm_ice_arch, 'lm_mine': lm_mine, 'lm_frozen_ship': lm_frozen_ship,
          'mouth_tundra': mouth_tundra, 'mouth_volcanic': mouth_volcanic, 'mouth_crystal': mouth_crystal, 'cave_mouth': cave_mouth}
LIGHTS = {'lm_great_crystal': 'crystal', 'lm_obsidian_spire': 'brazier', 'lm_altar': 'brazier', 'lm_mine': 'lamp', 'mouth_volcanic': 'lava'}
PARTS = {'lm_ice_arch': 2, 'cave_mouth': 2}

def build(only=None):
    out = []
    for k, fn in PIECES.items():
        if only and k not in only: continue
        im = fn(); m = PROPS[k]
        if im.size != (m['w'], m['h']): raise SystemExit('%s is %s, its cell is %dx%d' % (k, im.size, m['w'], m['h']))
        out.append((k, im))
    return out

def install(only=None):
    items = build(only); paste_cells(ATLAS, dict(items), PROPS)
    props = load_json('data/props.json')
    for k, kind in LIGHTS.items():
        if not only or k in only: props[k]['light'] = kind
    save_props_json(props)
    check_all(items, parts=PARTS)
    sheet(items, os.path.join(PREVIEW4, 'w4_landmarks.png'), scale=2, cols=4, bg=PAL.col('ash', 3))
    return items

if __name__ == '__main__':
    import sys
    install(sys.argv[1:] or None)
