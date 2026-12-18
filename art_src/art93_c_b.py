# 0.92.2 new card pictures, batch B: Furnace Beetle, Ash Hound, Quartz Ram, Geode Crab, Stalagmite Crab (and the crab body
# shared with the Tide Crab).
import math
import numpy as np
from PIL import Image
from art93_kit import *          # noqa: F401,F403
from art93_scenes import *       # noqa: F401,F403
from art93_c_a import eye_px, INK, WHITE, PAL_STEP


# ===================================================================== Furnace Beetle: charging, horn up, its shell cracked with fire
def furnace_draw(f, rim):
    place(rot=0, cx=64, cy=60, k=1.0, dx=0, dy=0)
    pt = Painter(rim_col=rim, seed=43, key=(-0.4, -0.8, 0.45))
    body = R(f, 'body', main=True); sh = R(f, 'shield', -1); gl = R(f, 'glow', -1); hr = R(f, 'horn', -1); lg = R(f, 'leg', -1)
    for (a, b, c_) in [((52, 66), (40, 70), (32, 82)), ((62, 70), (54, 80), (48, 90)), ((80, 70), (90, 76), (94, 88))]:
        pt.add(limb([a, b, c_], [5, 4, 2.6]), lg, bias=-0.14, thick=2)
    # the shell: a great glossy dome, cracked along its seam and its sides with the fire inside
    shell = blob([(22, 64), (28, 46), (44, 34), (64, 30), (80, 36), (88, 50), (86, 66), (70, 76), (44, 78), (28, 74)])
    pt.add(shell, body, thick=20, flat=-0.15, bias=0.04,
           marks=[(poly([(58, 30), (61, 30), (64, 77), (60, 77)]), gl, 0.0, 0.9)])
    # pronotum shield and head
    pt.add(blob([(76, 44), (88, 36), (102, 40), (108, 52), (104, 66), (90, 70), (78, 62)]), sh, thick=10, bias=0.02)
    pt.add(blob([(98, 56), (108, 54), (114, 60), (110, 68), (100, 68)]), body, thick=5)
    # the horn: a thick curved spike swept up from the head, and a short one on the shield
    pt.add(limb([(106, 60), (114, 50), (118, 38), (114, 26)], [9, 7, 4.5, 1.4], n=10), hr, thick=3.5, seam='all')
    pt.add(limb([(94, 40), (98, 32), (96, 26)], [5, 3, 1]), hr, thick=2)
    for (a, b, c_) in [((66, 74), (60, 84), (56, 94)), ((78, 72), (82, 84), (80, 95)), ((96, 66), (106, 76), (110, 88))]:
        pt.add(limb([a, b, c_], [5.4, 4.2, 2.8]), lg, thick=2, seam='all')
    img = pt.render(); px = Px(img)
    eye_px(px, 104, 58, f, default=('fire', 4))
    rng = np.random.RandomState(3)                                                                      # hairline cracks glowing
    for (x0, y0) in [(34, 50), (46, 40), (72, 40), (40, 60), (76, 56)]:
        pts = [(x0, y0)]
        for k in range(4): pts.append((pts[-1][0] + rng.uniform(-3, 3), pts[-1][1] + rng.uniform(1.5, 3)))
        px.line(pts, gl[3])
    px.dot(48, 38, C('petal_white', 4)); px.dot(49, 38, gl[-1])
    extras(px, f, spine=None, head=None)
    place()
    return px.img()


def lava_fg(s, f, mood):
    """A crack of lava across the ground in front, and embers."""
    for (x0, x1, y) in [(0, 60, 96), (40, 134, 100)]:
        for x in range(x0, x1):
            yy = y + 2 * math.sin(x * 0.3) + (x % 7 == 0)
            s.fill((np.abs(s.xx - x) < 0.6) & (np.abs(s.yy - yy) < 1.2), C('lava', 3))
            s.fill((np.abs(s.xx - x) < 0.6) & (np.abs(s.yy - yy) < 0.5), C('lava', 5))


def furnace_beetle(fi, f):
    return card(f, 'volcanic', furnace_draw, (104, 58), glow=(66, 56, 44), horizon_y=62, shadow=(64, 92, 40, 4), fg=lava_fg,
                avoid=lambda x, y: 96 < x < 120 and 48 < y < 66)


# ===================================================================== Ash Hound: the cinder dash, flames streaming off its back
def hound_draw(f, rim):
    place(rot=0, cx=64, cy=56, k=1.0, dx=0, dy=0)
    pt = Painter(rim_col=rim, seed=45, back=(0.8, -0.5, -0.3))
    body = R(f, 'body', main=True); bel = R(f, 'belly'); dk = R(f, 'dark', 0); st = R(f, 'stripes', 0) if f.get('stripes') else None
    mw = ramp(f.get('maw', 'fire'), None); fl = ramp(f.get('flame', 'fire'), None)
    sock = R(f, 'socks', 0) if f.get('socks') else dk
    sockm = lambda y0: poly([(0, y0), (134, y0), (134, 120), (0, 120)])
    # far legs (gallop: far front reaching, far hind thrown back)
    pt.add(limb([(82, 50), (90, 60), (100, 66), (108, 67)], [11, 7, 5, 4.6]), body, bias=-0.16, marks=[(sockm(62), sock, 0.15)])
    pt.add(ell(110, 67.5, 4, 2.6, 10), sock, bias=-0.16, cast=False)
    pt.add(limb([(42, 50), (34, 60), (22, 63), (13, 61)], [14, 8, 5, 4.4]), body, bias=-0.16, marks=[(sockm(60), sock, 0.15)])
    pt.add(ell(11, 61, 4, 2.6, -10), sock, bias=-0.16, cast=False)
    # the tail streaming, flame at its tip
    pt.add(limb([(34, 46), (24, 42), (14, 40), (6, 36)], [5, 4, 3, 2]), body, fur=0.08, flow=190)
    # lean body, deep chest, tucked belly
    bm = [(blob([(86, 52), (84, 60), (72, 62), (58, 56), (48, 54), (60, 52), (76, 54)]), bel, 0.25, 0.06)]
    if st: bm += [(poly([(x - 1.5, 38), (x + 1.5, 38), (x - 1, 52), (x - 4, 52)]), st, 0.15, 0.5 if f.get('stripes_glow') else 0.0)
                  for x in (48, 56, 64, 72)]
    pt.add(blob([(34, 46), (44, 38), (60, 36), (76, 38), (88, 44), (90, 54), (82, 62), (70, 60), (56, 56), (44, 54), (36, 52)]), body,
           fur=0.12, flow=190, thick=9, marks=bm)
    # near hind leg thrown back, near front leg reaching
    pt.add(blob([(34, 40), (48, 40), (54, 52), (46, 60), (34, 56)]), body, thick=8, fur=0.1, flow=200)
    pt.add(limb([(44, 52), (36, 62), (24, 64), (15, 62)], [12, 7, 5, 4.6]), body, seam='all', marks=[(sockm(56), sock, 0.15)])
    pt.add(ell(12, 62, 4.2, 2.8, -10), sock, cast=False)
    pt.add(limb([(84, 48), (95, 55), (106, 58), (114, 57)], [12, 7.5, 5, 4.6]), body, marks=[(sockm(54), sock, 0.15)])
    pt.add(ell(117, 57.5, 4.4, 2.8, 5), sock, cast=False)
    # neck and head: a hound's long skull, ears pinned back by the speed, jaws open and glowing
    pt.add(blob([(80, 38), (90, 34), (96, 38), (96, 48), (88, 52), (82, 46)]), body, seam=False, cast=False, fur=0.1, flow=150)
    pt.add(tri((88, 32), (94, 31), (82, 22)), body, bulge=0.6, cast=False, bias=-0.1)                   # far ear
    pt.add(blob([(94, 44), (102, 45), (112, 46), (116, 48.5), (108, 50.5), (98, 50)]), body, thick=2.4)  # lower jaw
    pt.add(blob([(88, 34), (96, 31), (104, 33), (114, 38), (119, 41.5), (116, 44), (106, 44.5), (96, 45), (89, 42)]), body, thick=5)
    pt.add(tri((90, 33), (97, 32), (86, 21)), body, bulge=0.6, cast=False)                              # near ear, laid back
    img = pt.render(); px = Px(img)
    px.stamp(100, 44.5, ['mmmmmmmmmmmm.', '.mmmhhhhmmm..', '..mmmmmm.....'], {'m': mw[2], 'h': mw[-1]})   # the glowing maw
    for x in range(101, 117, 3): px.dot(x, 44, WHITE); px.dot(x + 1, 46, WHITE)
    px.stamp(117, 40, ['kk', 'kk'], {'k': INK})
    eye_px(px, 100, 37, f, default=('petal_yellow', 3))
    # flames rising off its back and tail, swept back by the run
    rng = np.random.RandomState(5); q = Painter(seed=12, outline=False, amb=0.5)
    for i, (x, y, h_) in enumerate([(50, 37, 9), (58, 35, 11), (66, 35, 10), (74, 36, 9), (82, 38, 7), (8, 36, 8), (14, 39, 6)]):
        q.add(blob([(x - 3, y + 2), (x + 3, y + 2), (x + 1, y - h_ * 0.5), (x - 6, y - h_), (x - 2, y - h_ * 0.4)]), fl[1:], thick=2, seam=False, cast=False)
    paste_over(px, q.render())
    extras(px, f, spine=None, head=(96, 32))
    if f.get('spikes'):
        spikes(px, R(f, 'spikes', 0), [(52, 38), (60, 36), (68, 36), (76, 38)], h=5, w=2.4, lean=-0.6)
    place()
    return px.img()


def scorch_fg(s, f, mood):
    """Scorched footprints and a trail of embers behind it."""
    for (x, y) in [(20, 92), (34, 94), (50, 91), (64, 95)]:
        s.shade(((s.xx - x) / 4) ** 2 + ((s.yy - y) / 1.4) ** 2 <= 1, 2)
        s.fill(((s.xx - x) / 1.6) ** 2 + ((s.yy - y) / 0.7) ** 2 <= 1, C('fire', 3))


def ash_hound(fi, f):
    return card(f, 'volcanic', hound_draw, (100, 38), glow=(64, 48, 42), horizon_y=62, shadow=(64, 86, 38, 3.5), fg=scorch_fg,
                avoid=lambda x, y: 90 < x < 120 and 28 < y < 50)


# ===================================================================== Quartz Ram: head down, horns ringing, crystal flying
def ram_draw(f, rim):
    place(rot=0, cx=64, cy=56, k=1.0, dx=0, dy=0)
    pt = Painter(rim_col=rim, seed=47)
    body = R(f, 'body', main=True); wl = R(f, 'wool', -1); bel = R(f, 'belly'); fc = R(f, 'face'); lg = R(f, 'legs')
    hf = R(f, 'hoof', 0); hr = R(f, 'horn', -1)
    # far legs
    pt.add(limb([(40, 64), (36, 78), (34, 92)], [7, 4.5, 4]), lg, bias=-0.15); pt.add(ell(34, 93, 3.6, 2), hf, cast=False, bias=-0.1)
    pt.add(limb([(78, 64), (84, 78), (90, 90)], [7, 4.5, 4]), lg, bias=-0.15); pt.add(ell(90.5, 91, 3.6, 2), hf, cast=False, bias=-0.1)
    # the fleece: a heavy round body of curls
    fleece = None
    for (x, y, r) in [(34, 52, 12), (46, 44, 13), (60, 42, 13), (74, 46, 12), (82, 56, 10), (66, 60, 13), (46, 62, 13), (32, 62, 9)]:
        e = ell(x, y, r, r * 0.86); fleece = e if fleece is None else fleece | e
    pt.add(fleece, wl, thick=14, fur=0.22, flow=30, marks=[(blob([(36, 66), (60, 70), (80, 64), (78, 74), (50, 76), (34, 72)]), bel, 0.3, 0.06)])
    # near legs, braced for the charge
    pt.add(limb([(46, 66), (42, 80), (40, 93)], [8, 5, 4.5]), lg, seam='all'); pt.add(ell(40, 94, 4, 2.2), hf, cast=False)
    pt.add(limb([(80, 62), (90, 74), (98, 84)], [8, 5, 4.5]), lg, seam='all'); pt.add(ell(99, 85.5, 4, 2.2), hf, cast=False)
    # neck, the head lowered, and the crystal horns curling round the ears
    pt.add(blob([(78, 44), (90, 46), (100, 56), (98, 64), (88, 62), (80, 54)]), wl, fur=0.2, flow=40, thick=6, seam=False, cast=False)
    pt.add(blob([(92, 52), (102, 50), (110, 56), (118, 66), (119, 72), (112, 75), (104, 70), (96, 62)]), fc, thick=6)
    hornm = limb([(100, 52), (94, 48), (92, 58), (96, 68), (104, 70), (108, 62), (104, 56), (99, 60)],
                 [8, 8, 7.5, 7, 6, 5, 4, 3], n=8)
    pt.add(hornm, hr, thick=3, seam='all', flat=0.3)
    img = pt.render(); px = Px(img)
    eye_px(px, 108, 57, f, default=('petal_yellow', 2))
    px.stamp(116, 71, ['kk'], {'k': INK})
    for (a_, b_) in [((92, 52), (96, 54)), ((90, 60), (94, 60)), ((94, 67), (97, 64)), ((102, 70), (102, 66))]: px.line([a_, b_], PAL.darker(hr[1], 1))
    for (x, y) in [(93, 50), (91, 57), (100, 69)]:                                                       # facets catching light
        px.dot(x, y, hr[-1])
    # the ring of the clash: a glint and shards
    px.stamp(86, 44, ['..w..', '..w..', 'wwhww', '..w..', '..w..'], {'w': hr[-1], 'h': WHITE})
    q = Painter(seed=9)
    for (x, y, r, a) in [(124, 44, 2.2, 20), (126, 56, 1.8, -30), (120, 24, 1.6, 60), (128, 34, 1.4, 0)]:
        q.add(poly([(x + r * math.cos(math.radians(a + d)), y + r * math.sin(math.radians(a + d))) for d in (0, 120, 240)]), hr, thick=1, seam=False)
    paste_over(px, q.render())
    if f.get('crystals'):
        spikes(px, R(f, 'crystals', 0), [(40, 34), (50, 31), (60, 30), (70, 33)], h=7, w=3, lean=0.1)
    place()
    return px.img()


def crystal_fg(s, f, mood):
    pt = Painter(seed=10)
    cr = ramp('crystal_violet', None) if mood != 'gilded' else ramp('gold', None)
    for (x, y, h_, w_, a) in [(8, 104, 20, 6, -10), (16, 104, 13, 5, 12), (126, 104, 18, 6, 14), (118, 104, 11, 4, -8)]:
        r = math.radians(a)
        pt.add(poly([(x - w_ / 2, y), (x + w_ / 2, y), (x + w_ * 0.2 + h_ * math.sin(r), y - h_), (x - w_ * 0.25 + h_ * math.sin(r), y - h_ + 2)]), cr, thick=2, flat=0.5)
    s.over(pt.render())


def quartz_ram(fi, f):
    return card(f, 'crystal', ram_draw, (104, 58), glow=(64, 54, 44), horizon_y=64, shadow=(66, 93, 38, 3.5), fg=crystal_fg,
                avoid=lambda x, y: 94 < x < 120 and 48 < y < 68)


# ===================================================================== crabs: the body seen from the front, claws up
def crab_body(pt, sh, cl, lg, bel=None, cx=64, cy=62, w=30, h=18, claw_k=1.0, dl_far=-0.14):
    """A crab from the front: four legs a side splayed out, a wide shell, eyes on stalks, two big claws raised."""
    for side in (-1, 1):
        for i in (3, 2, 1, 0):                                                                          # walking legs, outermost (rearmost) first
            x0 = cx + side * (w * 0.78 - i * 3.5); y0 = cy + 3 + i * 1.2
            k_ = (cx + side * (w + 1 + i * 5.5), cy - 5 + i * 2.5); e_ = (cx + side * (w + 4 + i * 7.5), cy + 21 - i * 0.6)
            pt.add(limb([(x0, y0), k_, e_], [5.6, 4.4, 1.6]), lg, thick=2.2, bias=dl_far * (0.15 + 0.3 * i), seam='all')
    pt.add(blob([(cx - w, cy + 2), (cx - w * 0.8, cy - h * 0.7), (cx - w * 0.3, cy - h), (cx + w * 0.3, cy - h), (cx + w * 0.8, cy - h * 0.7),
                 (cx + w, cy + 2), (cx + w * 0.6, cy + h * 0.6), (cx, cy + h * 0.75), (cx - w * 0.6, cy + h * 0.6)]), sh, thick=h * 0.8,
           marks=[(blob([(cx - w * 0.6, cy + 4), (cx + w * 0.6, cy + 4), (cx + w * 0.4, cy + h * 0.7), (cx - w * 0.4, cy + h * 0.7)]), bel, 0.0, 0.05)] if bel else [])
    for side in (-1, 1):                                                                                # eye stalks
        pt.add(limb([(cx + side * 6, cy - h * 0.8), (cx + side * 8, cy - h - 6)], [2.6, 2.2]), sh, thick=1.2, cast=False)
        pt.add(ell(cx + side * 8, cy - h - 7, 2.6, 2.6), sh, thick=1.6, cast=False)
    for side in (-1, 1):                                                                                # claws raised high
        k = claw_k; dl = -0.06 if side < 0 else 0.0
        a = (cx + side * w * 0.8, cy - 2); b = (cx + side * (w + 6 * k), cy - 14 * k); c_ = (cx + side * (w + 4 * k), cy - 26 * k)
        pt.add(limb([a, b, c_], [7 * k, 6 * k, 5.5 * k]), cl, thick=3 * k, seam='all', bias=dl)
        pc = (c_[0] + side * 1 * k, c_[1] - 6 * k)
        pt.add(ell(pc[0], pc[1], 8 * k, 10 * k, side * 15), cl, thick=6 * k, bias=dl)
        pt.add(limb([(pc[0] - side * 3 * k, pc[1] - 8 * k), (pc[0] - side * 4 * k, pc[1] - 16 * k), (pc[0] - side * 1 * k, pc[1] - 20 * k)],
                    [5.5 * k, 4 * k, 1.4 * k]), cl, thick=2 * k, bias=dl, seam='all')
        pt.add(limb([(pc[0] + side * 4 * k, pc[1] - 7 * k), (pc[0] + side * 7 * k, pc[1] - 14 * k), (pc[0] + side * 4 * k, pc[1] - 18 * k)],
                    [4.6 * k, 3.4 * k, 1.2 * k]), cl, thick=1.8 * k, bias=dl, seam='all')
    return (cx - 8, cy - h - 8), (cx + 8, cy - h - 8)


# ===================================================================== Geode Crab: crystal bursting from its cracked back
def geode_draw(f, rim):
    place(rot=0, cx=64, cy=60, k=1.0, dx=0, dy=0)
    pt = Painter(rim_col=rim, seed=49, key=(-0.35, -0.82, 0.45))
    sh = R(f, 'body', main=True); bel = R(f, 'belly'); cl = R(f, 'claw'); lg = R(f, 'leg'); cr = R(f, 'crystal', -1)
    (ex1, ey1), (ex2, ey2) = crab_body(pt, sh, cl, lg, bel, cx=64, cy=68, w=34, h=19)
    img = pt.render(); px = Px(img)
    # the geode: a jagged crack across the shell, crystals standing up out of it
    q = Painter(seed=13, key=(-0.35, -0.82, 0.45))
    q.add(blob([(44, 56), (52, 50), (64, 48), (76, 50), (84, 56), (74, 58), (64, 57), (52, 58)]), [PAL.darker(c, 2) for c in cr], thick=2, seam=False)
    for (x, y, h_, w_, a) in [(52, 56, 12, 5, -18), (59, 54, 18, 6, -6), (66, 54, 22, 7, 4), (73, 55, 15, 6, 14), (79, 57, 10, 5, 24)]:
        r = math.radians(a)
        q.add(poly([(x - w_ / 2, y + 1), (x + w_ / 2, y + 1), (x + w_ * 0.25 + h_ * math.sin(r), y - h_), (x - w_ * 0.25 + h_ * math.sin(r), y - h_ + 2)]),
              cr, thick=2, seam=False, flat=0.6)
    paste_over(px, q.render())
    for (x, y) in [(ex1, ey1 + 1), (ex2 - 1, ey2 + 1)]:
        px.stamp(x - 0.5, y, ['kk', 'kw'], {'k': INK, 'w': WHITE if f['eye'][0] == 'ink' else C(*f['eye'])})
    px.stamp(67, 30, ['.w.', 'whw', '.w.'], {'w': cr[-1], 'h': WHITE})
    place()
    return px.img()


def geode_crab(fi, f):
    return card(f, 'crystal', geode_draw, (64, 50), glow=(64, 52, 46), horizon_y=66, shadow=(64, 92, 46, 4), fg=crystal_fg,
                avoid=lambda x, y: 44 < x < 86 and 24 < y < 60)


# ===================================================================== Stalagmite Crab: the rock that moves
def stalag_draw(f, rim):
    place(rot=0, cx=64, cy=60, k=1.0, dx=0, dy=0)
    pt = Painter(rim_col=rim, seed=51, key=(-0.35, -0.82, 0.45))
    sh = R(f, 'body', main=True); cl = R(f, 'claw'); lg = R(f, 'leg'); sp = R(f, 'spike', -1)
    (ex1, ey1), (ex2, ey2) = crab_body(pt, sh, cl, lg, None, cx=64, cy=70, w=35, h=18, claw_k=0.95)
    img = pt.render(); px = Px(img)
    q = Painter(seed=14, key=(-0.35, -0.82, 0.45))
    for (x, y, h_, w_) in [(42, 62, 12, 6), (52, 56, 20, 7), (64, 54, 26, 8), (76, 56, 18, 7), (86, 62, 11, 6), (58, 60, 10, 5), (71, 60, 9, 5)]:
        q.add(poly([(x - w_ / 2, y + 2), (x + w_ / 2, y + 2), (x + 0.6, y - h_), (x - 0.6, y - h_ + 1)]), sp, thick=2.4, seam=False, flat=0.2,
              marks=[(poly([(x - w_, y - h_ * 0.4), (x + w_, y - h_ * 0.4), (x + w_, y - h_ * 0.35), (x - w_, y - h_ * 0.35)]), PAL_STEP(sp), 0.0)])
    if f.get('moss'):
        ms = ramp(f['moss'], None)
        q.add(blob([(40, 64), (54, 58), (74, 58), (90, 64), (70, 62), (56, 63)]), ms, thick=1.6, seam=False, fur=0.3)
    paste_over(px, q.render())
    for (x, y) in [(ex1, ey1 + 1), (ex2 - 1, ey2 + 1)]:
        px.stamp(x - 0.5, y, ['gg', 'gh'], {'g': C(*f['eye']) if f['eye'][0] != 'ink' else INK, 'h': WHITE})
    place()
    return px.img()


def stalag_fg(s, f, mood):
    pt = Painter(seed=15)
    st = ramp('stone', None)
    for (x, y, h_, w_) in [(6, 104, 26, 8), (16, 104, 14, 6), (124, 104, 22, 8), (114, 104, 12, 5)]:
        pt.add(poly([(x - w_ / 2, y), (x + w_ / 2, y), (x + 0.6, y - h_), (x - 0.6, y - h_ + 1)]), st, thick=2.4, flat=0.2)
    s.over(pt.render())


def stalag_crab(fi, f):
    return card(f, 'cave', stalag_draw, (64, 44), glow=(64, 56, 46), horizon_y=66, shadow=(64, 93, 48, 4), fg=stalag_fg,
                avoid=lambda x, y: 44 < x < 86 and 30 < y < 60)


CARDS = {'furnace_beetle': furnace_beetle, 'ash_hound': ash_hound, 'quartz_ram': quartz_ram, 'geode_crab': geode_crab, 'stalag_crab': stalag_crab}
