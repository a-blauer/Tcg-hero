# 0.92.4: redrawn cards from the second honest review (anatomy and appeal). This file loads last, so its CARDS replace the
# earlier drawings of the same ids. Shared rules: legs are drawn as real legs (a thick thigh or shoulder that sinks into the body, a
# joint, a thin shin, then a hoof or a paw with toes), far limbs darker and behind; every head in clear profile with its eye,
# nose and mouth where they belong; horns, wings and claws grow from the right place and never cross the face.
import math
import numpy as np
from art93_kit import *          # noqa: F401,F403
from art93_kit import spline
from art93_scenes import *       # noqa: F401,F403
from art93_c_a import eye_px, INK, WHITE, PAL_STEP


# ===================================================================== shared anatomy helpers
def leg(pt, pts, widths, rmp, far=False, end=None, end_rmp=None, **kw):
    """A leg through pts (hip/shoulder first) with the given widths; far legs are darker. end = (x, y, rx, ry, ang) for a hoof or
    paw drawn over the foot."""
    b = kw.pop('bias', 0.0) + (-0.17 if far else 0.0)
    kw.setdefault('seam', True if far else 'all')
    pt.add(limb(pts, widths, n=kw.pop('n', 8)), rmp, bias=b, **kw)
    if end:
        x, y, rx, ry, a = end if len(end) == 5 else tuple(end) + (0,)
        pt.add(ell(x, y, rx, ry, a), end_rmp or rmp, cast=False, bias=b - 0.03, thick=max(rx, ry))


def ridges(px, pts, widths, col, every=2, n=10, start=1, skip_end=1):
    """Ring lines across a horn or a segmented tail, perpendicular to its centre line."""
    c = spline(pts, False, n); ws = np.interp(np.linspace(0, 1, len(c)), np.linspace(0, 1, len(widths)), widths)
    for i in range(start, len(c) - skip_end, every):
        a = c[max(0, i - 1)]; b = c[min(len(c) - 1, i + 1)]; dx, dy = b[0] - a[0], b[1] - a[1]; d = math.hypot(dx, dy) or 1
        nx, ny = -dy / d, dx / d; w = ws[i] / 2 - 0.6
        px.line([(c[i][0] + nx * w, c[i][1] + ny * w), (c[i][0] - nx * w, c[i][1] - ny * w)], col)


def scallop(cx, cy, rx, ry, nb=14, amp=1.6, phase=0.0, squash=None):
    """A closed outline scalloped like a fleece or a cloud: nb bumps round an ellipse. squash(t) -> radius factor for shaping."""
    pts = []
    for i in range(nb * 4):
        t = 2 * math.pi * i / (nb * 4) + phase
        b = abs(math.sin(nb * (t - phase) / 2)) ** 0.6
        k = (squash(t) if squash else 1.0)
        pts.append((cx + (rx * k + amp * b) * math.cos(t), cy + (ry * k + amp * b) * math.sin(t)))
    return blob(pts, n=3)


def toes(px, x, y, col, n=3, dx=1.6, dy=0.0):
    for i in range(n): px.dot(x + i * dx, y + i * dy, col)


# ===================================================================== rams: one body for the Quartz, Pasture and Thunder Rams
def ram_body(f, rim, wool, face, legs, hoof, horn, muzzle=None, belly=None, seed=85, horn_glint=False):
    """A ram side on, head lowered to charge: a heavy fleece on slim jointed legs, the forelegs braced, a hind leg driving. The
    horn grows from the top of the skull, sweeps back and curls down round the ear, so its coil sits behind the eye and the long
    face is clear in front of it."""
    place(rot=0, cx=64, cy=56, k=1.0, dx=0, dy=0)
    pt = Painter(rim_col=rim, seed=seed, key=(-0.45, -0.8, 0.42))
    # far legs, behind the fleece
    leg(pt, [(48, 62), (50, 72), (44, 80), (45, 90)], [11, 6, 4.2, 3.8], legs, far=True, end=(45.5, 91.5, 3.4, 2.1), end_rmp=hoof)
    leg(pt, [(74, 62), (75, 74), (74, 84), (75, 90)], [9, 5.2, 4.0, 3.8], legs, far=True, end=(75.5, 91.5, 3.4, 2.1), end_rmp=hoof)
    # the fleece: a deep round body of curls, rump higher than the shoulder in the charge
    fleece = scallop(55, 51, 28, 18, nb=13, amp=2.2, squash=lambda t: 1.0 + 0.08 * math.sin(t) - 0.06 * math.cos(t))
    marks = []
    if belly: marks.append((blob([(36, 64), (56, 70), (78, 64), (76, 71), (54, 74), (36, 71)]), belly, 0.3, 0.05))
    if f.get('stripes'):
        st = R(f, 'stripes', 0)
        marks += [(poly([(x, 32), (x + 3, 32), (x - 1, 70), (x - 4, 70)]), st, 0.25) for x in (40, 52, 64, 76)]
    pt.add(fleece, wool, thick=15, fur=0.24, flow=30, marks=marks)
    # tail tuft
    pt.add(ell(21, 50, 4.5, 5.5, 20), wool, thick=4, fur=0.2, flow=80, bias=-0.04)
    # near legs: woolly thigh and forearm, slim jointed shins
    leg(pt, [(36, 64), (40, 73), (33, 81), (29, 90)], [10, 6.4, 4.8, 4.4], legs, end=(28.5, 91.5, 3.8, 2.2, -12), end_rmp=hoof)
    leg(pt, [(80, 64), (82, 73), (87, 81), (91, 89)], [10, 6.0, 4.6, 4.4], legs, end=(92, 90.5, 3.8, 2.2, 10), end_rmp=hoof)
    pt.add(blob([(28, 56), (40, 56), (45, 66), (39, 73), (31, 69)]), wool, thick=6, fur=0.22, flow=80, seam=False, cast=False)
    pt.add(blob([(76, 58), (86, 58), (88, 68), (83, 74), (77, 69)]), wool, thick=6, fur=0.22, flow=80, seam=False, cast=False)
    # neck and head: the long Roman-nosed face in profile, lowered
    pt.add(blob([(74, 40), (86, 38), (96, 46), (98, 58), (92, 64), (80, 58)]), wool, fur=0.22, flow=40, thick=8, seam=False, cast=False)
    hm = []
    if muzzle: hm.append((blob([(110, 56), (116, 57), (120, 63), (117, 68), (110, 67), (107, 62)]), muzzle, 0.0, 0.05))
    pt.add(blob([(92, 47), (99, 43), (106, 46), (112, 53), (118, 59), (120, 64), (117, 68), (110, 68), (102, 63), (95, 58)]), face,
           thick=6, marks=hm)
    # the far horn's tip peeking past the brow, then the near horn's coil
    pt.add(limb([(101, 44), (106, 39), (110, 40)], [5, 3.6, 2]), horn, bias=-0.18, thick=2)
    hp = [(99, 45), (95, 38), (88, 35.5), (81, 39), (78.5, 47), (80.5, 55), (86, 59.5), (92.5, 59.5), (97, 56)]
    hw = [8.5, 9.5, 9.5, 9, 8, 7, 5.8, 4.2, 2.2]
    pt.add(limb(hp, hw, n=8), horn, thick=4, seam='all', flat=0.25)
    img = pt.render(); px = Px(img)
    ridges(px, hp, hw, PAL.darker(horn[1], 1), every=3, n=8, start=2, skip_end=3)
    if horn_glint:
        for (x, y) in [(91, 37), (82, 41), (81, 51)]: px.dot(x, y, horn[-1])
    px.line([(101, 47), (105, 47)], face[-1]); px.dot(100, 50, face[-1]); px.dot(105, 50, face[-2])  # the lit socket round the eye
    eye_px(px, 102, 48, f, default=('petal_yellow', 2))
    px.dot(117.5, 61, INK); px.dot(118.5, 61, INK)                                                     # nostril
    px.line([(112, 65.5), (117, 66)], PAL.darker(face[0], 1))                                          # mouth
    return px


def quartz_ram_draw(f, rim):
    wl = R(f, 'wool', -1); fc = R(f, 'face'); lg = R(f, 'legs'); hf = R(f, 'hoof', 0); hr = R(f, 'horn', -1); bel = R(f, 'belly')
    px = ram_body(f, rim, wl, fc, lg, hf, hr, belly=bel, seed=47, horn_glint=True)
    px.stamp(74, 30, ['..w..', '..w..', 'wwhww', '..w..', '..w..'], {'w': hr[-1], 'h': WHITE})          # the ring of the horn
    if f.get('crystals'):
        spikes(px, R(f, 'crystals', 0), [(34, 38), (44, 31), (56, 28), (66, 30)], h=7, w=3, lean=-0.15)
    place()
    return px.img()


def quartz_ram(fi, f):
    from art93_c_b import crystal_fg
    return card(f, 'crystal', quartz_ram_draw, (102, 50), glow=(64, 54, 44), horizon_y=64, shadow=(62, 93, 42, 3.5), fg=crystal_fg,
                avoid=lambda x, y: 90 < x < 122 and 40 < y < 70)


def pasture_ram_draw(f, rim):
    wl = R(f, 'wool', main=True); fc = R(f, 'face', 0); hf = R(f, 'hoof', 0); hr = R(f, 'horn', -1)
    px = ram_body(f, rim, wl, fc, fc, hf, hr, seed=85)
    if f.get('moss'):
        q = Painter(seed=21); q.add(blob([(38, 32), (50, 27), (64, 27), (74, 31), (62, 33), (48, 34)]), ramp(f['moss'], None), thick=2, fur=0.3)
        paste_over(px, q.render())
    extras(px, f, spine=[(40, 32), (50, 28), (60, 27), (70, 30)], head=None)
    place()
    return px.img()


def pasture_ram(fi, f):
    from art93_c_meadow import dust_puffs, flowers_fg
    def bg(s, f_, m):
        st = ramp('stone', None)
        for i in range(14): s.disc(-2 + i * 10, 60, 6, st[2] if i % 2 else st[3], ry=4)
    return card(f, 'meadow', pasture_ram_draw, (102, 50), glow=(64, 54, 42), horizon_y=58, shadow=(62, 93, 42, 3.5), bg=bg,
                fg=lambda s, f_, m: (dust_puffs(s, [(104, 92, 9), (116, 95, 7)], m), flowers_fg(s, f_, m, seed=8)),
                avoid=lambda x, y: 90 < x < 122 and 40 < y < 70)


def thunder_ram_draw(f, rim):
    wl = ramp(f.get('fleece', 'slate'), max(0, f.get('first', 2) - 1)); lg = R(f, 'legs'); hf = R(f, 'hoof', 0)
    fc = R(f, 'face'); mz = R(f, 'muzzle', 0); hr = R(f, 'horn', -1)
    px = ram_body(f, rim, wl, fc, lg, hf, hr, muzzle=mz, seed=95, horn_glint=True)
    # sparks crackling round the horn
    lt = hr[-1]
    for pts in [[(74, 30), (71, 26), (73, 23), (70, 19)], [(70, 54), (66, 57), (67, 60)], [(100, 32), (103, 28), (101, 25)]]:
        px.line(pts, lt)
    extras(px, f, spine=[(36, 37), (46, 31), (58, 28), (68, 31)], head=None)
    place()
    return px.img()


def thunder_ram(fi, f):
    from art93_c_steppe import thunder_bg, grass_fg
    from art93_c_meadow import dust_puffs
    return card(f, 'steppe', thunder_ram_draw, (102, 50), glow=(64, 54, 42), horizon_y=62, shadow=(62, 93, 42, 3.5), bg=thunder_bg,
                fg=lambda s, f_, m: (dust_puffs(s, [(104, 92, 9), (118, 95, 7), (96, 95, 6)], m), grass_fg(s, f_, m)),
                avoid=lambda x, y: 90 < x < 122 and 40 < y < 70)


CARDS = {'quartz_ram': quartz_ram, 'pasture_ram': pasture_ram, 'thunder_ram': thunder_ram}


# ===================================================================== crabs: the eyes on their stalks stand in front of the crystals
def crab_eyes(px, f, sh, cx, top, eye_col):
    """Two stalked eyes over whatever grows on the shell, and a mouth under them."""
    q = Painter(seed=17, key=(-0.35, -0.82, 0.45))
    for side in (-1, 1):
        q.add(limb([(cx + side * 5, top + 8), (cx + side * 7, top + 0), (cx + side * 8.5, top - 6)], [3.6, 3.0, 2.8]), sh, thick=1.4,
              cast=False, seam=False)
        q.add(ell(cx + side * 8.5, top - 8, 3.8, 3.8), sh, thick=2, cast=False, seam=False)
    paste_over(px, q.render())
    for side in (-1, 1):
        x = cx + side * 8.5 - 1.5; y = top - 10
        px.stamp(x, y, ['kk.', 'kwk', 'kkk'] if side > 0 else ['.kk', 'kwk', 'kkk'], {'k': INK, 'w': eye_col})
    px.line([(cx - 4, top + 13), (cx - 1, top + 14), (cx + 1, top + 14), (cx + 4, top + 13)], INK)   # the mouthparts


def geode_draw2(f, rim):
    from art93_c_b import crab_body
    place()
    pt = Painter(rim_col=rim, seed=49, key=(-0.35, -0.82, 0.45))
    sh = R(f, 'body', main=True); bel = R(f, 'belly'); cl = R(f, 'claw'); lg = R(f, 'leg'); cr = R(f, 'crystal', -1)
    crab_body(pt, sh, cl, lg, bel, cx=64, cy=70, w=34, h=19)
    img = pt.render(); px = Px(img)
    # the geode: a crack along the back of the shell, crystals standing out of it, leaning back
    q = Painter(seed=13, key=(-0.35, -0.82, 0.45))
    q.add(blob([(44, 58), (52, 53), (64, 52), (76, 53), (84, 58), (74, 59), (64, 58), (52, 59)]), [PAL.darker(c, 2) for c in cr], thick=2, seam=False)
    for (x, y, h_, w_, a) in [(48, 57, 9, 5, -24), (54, 55, 14, 6, -12), (61, 54, 17, 6, -4), (68, 54, 16, 6, 6), (75, 55, 13, 6, 14), (81, 57, 8, 5, 26)]:
        r = math.radians(a)
        q.add(poly([(x - w_ / 2, y + 1), (x + w_ / 2, y + 1), (x + w_ * 0.25 + h_ * math.sin(r), y - h_), (x - w_ * 0.25 + h_ * math.sin(r), y - h_ + 2)]),
              cr, thick=2, seam=False, flat=0.6)
    paste_over(px, q.render())
    crab_eyes(px, f, sh, 64, 54, WHITE if f['eye'][0] == 'ink' else C(*f['eye']))
    px.stamp(66, 32, ['.w.', 'whw', '.w.'], {'w': cr[-1], 'h': WHITE})
    place()
    return px.img()


def geode_crab(fi, f):
    from art93_c_b import crystal_fg
    return card(f, 'crystal', geode_draw2, (64, 46), glow=(64, 52, 46), horizon_y=66, shadow=(64, 93, 46, 4), fg=crystal_fg,
                avoid=lambda x, y: 44 < x < 86 and 24 < y < 60)


def stalag_draw2(f, rim):
    from art93_c_b import crab_body
    from art93_c_a import PAL_STEP
    place()
    pt = Painter(rim_col=rim, seed=51, key=(-0.35, -0.82, 0.45))
    sh = R(f, 'body', main=True); cl = R(f, 'claw'); lg = R(f, 'leg'); sp = R(f, 'spike', -1)
    crab_body(pt, sh, cl, lg, None, cx=64, cy=72, w=35, h=18, claw_k=0.95)
    img = pt.render(); px = Px(img)
    q = Painter(seed=14, key=(-0.35, -0.82, 0.45))
    for (x, y, h_, w_) in [(44, 63, 9, 6), (52, 58, 16, 7), (64, 57, 20, 8), (76, 58, 15, 7), (84, 63, 9, 6)]:
        q.add(poly([(x - w_ / 2, y + 2), (x + w_ / 2, y + 2), (x + 0.6, y - h_), (x - 0.6, y - h_ + 1)]), sp, thick=2.4, seam=False, flat=0.2,
              marks=[(poly([(x - w_, y - h_ * 0.4), (x + w_, y - h_ * 0.4), (x + w_, y - h_ * 0.35), (x - w_, y - h_ * 0.35)]), PAL_STEP(sp), 0.0)])
    if f.get('moss'):
        ms = ramp(f['moss'], None)
        q.add(blob([(40, 66), (54, 60), (74, 60), (90, 66), (70, 64), (56, 65)]), ms, thick=1.6, seam=False, fur=0.3)
    paste_over(px, q.render())
    crab_eyes(px, f, sh, 64, 57, C(*f['eye']) if f['eye'][0] != 'ink' else WHITE)
    place()
    return px.img()


def stalag_crab(fi, f):
    from art93_c_b import stalag_fg
    return card(f, 'cave', stalag_draw2, (64, 48), glow=(64, 56, 46), horizon_y=66, shadow=(64, 94, 48, 4), fg=stalag_fg,
                avoid=lambda x, y: 44 < x < 86 and 30 < y < 60)


CARDS.update({'geode_crab': geode_crab, 'stalag_crab': stalag_crab})


# ===================================================================== lizards: one sprawling body for the skink, basker, shard lizard,
# salamander and newt. Seen side on from a little above: the near legs bend out from the body with the elbow and knee showing,
# the far legs' feet peek out beyond the body, every foot spreads its toes on the ground.
LZ_SPINE = [(6, 74), (16, 82), (30, 84), (44, 78), (58, 74), (72, 73), (84, 70), (92, 66)]
LZ_W = [1.6, 4.4, 7.4, 11.5, 13.5, 13, 11, 9.5]


def lizard(f, rim, body, belly, seed=1, spine=None, widths=None, leg_k=1.0, head='lizard', sh=(0, 0), marks=None,
           tail_marks=None, toe_col=None, lift=0.0):
    """Returns (Px, head anchor dict). head: 'lizard' (wedge snout), 'round' (salamander), 'newt' (wide flat axolotl head)."""
    dx, dy = sh
    sp = [(x + dx, y + dy) for (x, y) in (spine or LZ_SPINE)]; ws = widths or LZ_W
    pt = Painter(rim_col=rim, seed=seed, key=(-0.4, -0.82, 0.42))
    T = lambda x, y: (x + dx, y + dy)
    k = leg_k
    # far legs: only the forearm and foot show past the body, darker
    leg(pt, [T(54, 74), T(62, 72 - 2 * k), T(66, 76), T(68, 79)], [6 * k, 4.4 * k, 3.6 * k, 3.2 * k], body, far=True)
    leg(pt, [T(84, 70), T(92, 68 - 2 * k), T(96, 72), T(99, 75)], [5.4 * k, 4 * k, 3.2 * k, 2.8 * k], body, far=True)
    # the body along the spine: tail, hips, ribs, shoulders, neck
    bm = []
    if belly: bm.append((limb([(p[0], p[1] + w * 0.28) for p, w in zip(sp[2:], ws[2:])], [w * 0.42 for w in ws[2:]]), belly, 0.0, 0.04))
    bm += (marks or [])
    pt.add(limb(sp, ws, n=8), body, thick=7, marks=bm)
    # near hind leg: thigh out and forward to the knee, shin back down to the ankle, a long foot with toes splayed back
    leg(pt, [T(46, 80), T(56, 86 + lift), T(50, 92 + lift), T(42, 93.5 + lift)], [9.5 * k, 6 * k, 4.2 * k, 3.6 * k], body)
    # near foreleg: upper arm back to the elbow, forearm down and forward, the hand
    leg(pt, [T(80, 76), T(76, 84 + lift), T(82, 91 + lift), T(88, 92.5 + lift)], [8 * k, 5.4 * k, 4 * k, 3.4 * k], body)
    a = dict(pt=pt, T=T, body=body, k=k, lift=lift)
    return a


def lizard_finish(a, toe_col):
    """Render, then toes on every foot (a few short pixel lines)."""
    pt = a['pt']; T = a['T']; k = a['k']; lift = a['lift']
    img = pt.render(); px = Px(img)
    for (x, y, dirs) in [(42, 93.5 + lift, [(-4, -0.5), (-3.5, 1.6), (-1.5, 2.4)]), (88, 92.5 + lift, [(3.6, -0.6), (3.6, 1.2), (1.8, 2.4)]),
                         (68, 79, [(2.8, 0.2), (2, 1.8)]), (99, 75, [(2.6, 0.2), (1.8, 1.6)])]:
        X, Y = T(x, y)
        for (u, v) in dirs: px.line([(X, Y), (X + u * k, Y + v * k)], toe_col)
    return px


def spine_at(spine, ws, t):
    """Point and width a fraction t along a spine (0 = tail tip)."""
    c = spline(spine, False, 8); w = np.interp(np.linspace(0, 1, len(c)), np.linspace(0, 1, len(ws)), ws)
    i = int(round(t * (len(c) - 1))); return c[i], w[i]


def lz_head(pt, body, kind, dx=0, dy=0, jaw=None, open_=0.0, lift=0.0):
    T = lambda x, y: (x + dx, y + dy - lift * max(0, x - 86) / 26)
    if kind == 'lizard':
        if open_:
            pt.add(blob([T(92, 68), T(100, 69), T(110, 70 + open_), T(114, 72 + open_), T(106, 74 + open_ * 0.6), T(94, 73)]), jaw or body, thick=3)
        pt.add(blob([T(86, 62), T(94, 58), T(103, 59), T(111, 62), T(115, 65), T(111, 68), T(100, 69), T(90, 70)]), body, thick=5.5)
        return T(100, 61), T(114, 66)
    if kind == 'round':
        if open_:
            pt.add(blob([T(92, 68), T(102, 69), T(110, 70 + open_), T(112, 72 + open_), T(104, 75 + open_ * 0.6), T(94, 73)]), jaw or body, thick=3)
        pt.add(blob([T(86, 62), T(94, 57), T(104, 57), T(112, 61), T(114, 66), T(108, 70), T(96, 71), T(88, 70)]), body, thick=6.5)
        return T(101, 61), T(113, 66)
    # newt: a wide flat head, the smile right across it
    pt.add(blob([T(84, 62), T(92, 56), T(104, 55), T(113, 59), T(116, 65), T(112, 70), T(98, 72), T(88, 70)]), body, thick=7)
    return T(104, 60), T(115, 66)


def bands_on(px, spine, ws, col, ts, k=0.5):
    for t in ts:
        (x, y), w = spine_at(spine, ws, t)
        px.line([(x - 0.8, y - w * 0.48), (x + 0.6, y - w * 0.05)], col); px.line([(x + 0.2, y - w * 0.48), (x + 1.4, y - w * 0.1)], col)


# -------------------------------------------------- Sand Skink: out on the hot sand, tongue flicking
def skink_draw2(f, rim):
    place(k=1.15, cx=60, cy=94)
    body = R(f, 'body', main=True); bel = R(f, 'belly'); dk = R(f, 'dark', 0)
    sp = [(4, 80), (16, 86), (32, 86), (46, 80), (60, 76), (74, 75), (86, 72), (93, 68)]
    ws = [1.6, 4, 6.4, 9.5, 11, 11, 9.5, 8.5]
    a = lizard(f, rim, body, bel, seed=71, spine=sp, widths=ws, leg_k=0.78)
    eye, snout = lz_head(a['pt'], body, 'lizard', dx=-1, dy=4)
    px = lizard_finish(a, PAL.darker(body[0], 1))
    if f.get('bands'): bands_on(px, sp, ws, dk[1], [0.32, 0.42, 0.52, 0.62, 0.72, 0.82])
    eye_px(px, eye[0], eye[1], f, default=('ink', 0))
    px.line([snout, (snout[0] + 4, snout[1] + 1), (snout[0] + 6, snout[1] - 0.5)], C('cloth_red', 3))
    px.dot(snout[0] + 5.5, snout[1] + 1.5, C('cloth_red', 3))
    px.line([(snout[0] - 12, snout[1] + 2.5), (snout[0] - 2, snout[1] + 1)], PAL.darker(body[0], 1))      # the mouth line
    extras(px, f, spine=[(48, 72), (58, 70), (68, 70), (78, 68)], head=(eye[0] - 4, eye[1] - 3), hscale=0.8)
    place()
    return px.img()


def sand_skink(fi, f):
    return card(f, 'desert', skink_draw2, (106, 62), glow=(64, 60, 44), horizon_y=58, shadow=(60, 96, 50, 3),
                avoid=lambda x, y: 80 < x < 124 and 52 < y < 76)


# -------------------------------------------------- Shard Lizard: crystals bristling down its back, jaws open to hiss
def shard_draw2(f, rim):
    place(k=1.15, cx=60, cy=94)
    body = R(f, 'body', main=True); bel = R(f, 'belly'); mw = ramp(f.get('maw', 'berry'), None)
    sp = LZ_SPINE; ws = LZ_W
    marks = []
    if f.get('stripes'):
        st = R(f, 'stripes', 0)
        for t in (0.35, 0.47, 0.59, 0.71):
            (x, y), w = spine_at(sp, ws, t); marks.append((ell(x, y - w * 0.25, 1.6, w * 0.3), st, 0.1))
    a = lizard(f, rim, body, bel, seed=73, marks=marks)
    eye, snout = lz_head(a['pt'], body, 'lizard', dy=-1, jaw=body, open_=4)
    px = lizard_finish(a, PAL.darker(body[0], 1))
    q = Painter(seed=4); q.add(blob([(eye[0] - 4, eye[1] + 7), (snout[0] - 3, eye[1] + 8), (snout[0] - 2, eye[1] + 10.5), (eye[0], eye[1] + 10)]), mw, thick=1.5, seam=False, cast=False)
    paste_over(px, q.render())
    for x in range(int(eye[0]) + 1, int(snout[0]) - 2, 3): px.dot(x, eye[1] + 7.5, WHITE)
    eye_px(px, eye[0], eye[1], f)
    cr = R(f, 'crystals', 0)
    pts = [spine_at(sp, ws, t) for t in (0.36, 0.44, 0.52, 0.6, 0.68, 0.76, 0.84)]
    spikes(px, cr, [(x, y - w * 0.42) for (x, y), w in pts], h=8, w=3.2, lean=-0.25)
    extras(px, f, spine=None, head=(eye[0] - 3, eye[1] - 3))
    place()
    return px.img()


def shard_lizard(fi, f):
    from art93_c_deep import crystal_rock_bg
    return card(f, 'crystal', shard_draw2, (106, 58), glow=(64, 60, 44), horizon_y=64, bg=crystal_rock_bg, shadow=(56, 95, 50, 3),
                avoid=lambda x, y: 84 < x < 120 and 50 < y < 76)


# -------------------------------------------------- Clay Basker: head up on a warm rock, its frill spread
def clay_draw2(f, rim):
    place(k=1.12, cx=60, cy=94)
    body = R(f, 'body', main=True); bel = R(f, 'belly'); dk = R(f, 'dark', 0); dw = R(f, 'dewlap', 0)
    sp = [(6, 78), (16, 84), (30, 84), (44, 78), (58, 72), (72, 68), (82, 62), (88, 56)]
    ws = [1.6, 4.4, 7.4, 11.5, 13.5, 13, 11, 9.5]
    a = lizard(f, rim, body, bel, seed=75, spine=sp, widths=ws)
    pt = a['pt']
    # the frill: a fan of skin round the neck, ribbed, behind the head
    pt.add(blob([(76, 60), (76, 44), (84, 34), (96, 34), (104, 44), (100, 60), (90, 68), (80, 68)]), dw, thick=2.5, seam='all', flat=0.3)
    eye, snout = lz_head(pt, body, 'lizard', dx=-2, dy=-8, lift=0)
    px = lizard_finish(a, PAL.darker(body[0], 1))
    for (u, v) in [(78, 46), (82, 38), (90, 35), (97, 37), (102, 45)]: px.line([(89, 58), (u, v)], dw[1])                      # frill ribs
    if f.get('bands'): bands_on(px, sp, ws, dk[1], [0.4, 0.5, 0.6, 0.7])
    eye_px(px, eye[0], eye[1], f, default=('ink', 0))
    px.line([(snout[0] - 12, snout[1] + 2.5), (snout[0] - 2, snout[1] + 1)], PAL.darker(body[0], 1))
    if f.get('spikes'):
        pts = [spine_at(sp, ws, t) for t in (0.4, 0.48, 0.56, 0.64, 0.72)]
        spikes(px, R(f, 'spikes', 0), [(x, y - w * 0.45) for (x, y), w in pts], h=4, w=2.4, lean=-0.3)
    extras(px, f, spine=None, head=(eye[0] - 3, eye[1] - 3))
    place()
    return px.img()


def clay_lizard(fi, f):
    from art93_c_dry import redrock_bg
    def rock(s, f_, m):
        st = ramp('barrens', None) if m not in ('night', 'dusk') else [PAL.darker(c, 1) for c in ramp('barrens', None)]
        pt = Painter(seed=6); pt.add(blob([(-6, 104), (-4, 90), (20, 84), (70, 84), (112, 88), (140, 96), (140, 106)]), st, thick=8, flat=0.2)
        s.over(pt.render())
    return card(f, 'barrens', clay_draw2, (100, 48), glow=(64, 56, 44), horizon_y=62, sun=(26, 18), bg=lambda s, f_, m: (redrock_bg(s, f_, m), rock(s, f_, m)),
                avoid=lambda x, y: 80 < x < 120 and 34 < y < 64)


# -------------------------------------------------- Ember Salamander: spotted, flames licking off its back, mouth open
def sala_draw2(f, rim):
    place(k=1.15, cx=60, cy=94)
    body = R(f, 'body', main=True); bel = R(f, 'belly'); mw = ramp(f.get('maw', 'fire'), f.get('maw_first'))
    fl = ramp(f.get('flame', 'fire'), f.get('flame_first'))
    sp = LZ_SPINE; ws = [2.4, 5.4, 8.4, 12, 14, 13.5, 12, 11]
    marks = []
    spk = 'spots' if f.get('spots') else ('stripes' if f.get('stripes') else None)
    if spk:
        sc = R(f, spk, 0)
        for t in (0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8):
            (x, y), w = spine_at(sp, ws, t); marks.append((ell(x + 1, y - w * 0.18, 2.2, 1.7), sc, 0.0))
    a = lizard(f, rim, body, bel, seed=77, spine=sp, widths=ws, marks=marks)
    eye, snout = lz_head(a['pt'], body, 'round', dy=-1, jaw=body, open_=3)
    px = lizard_finish(a, PAL.darker(body[0], 1))
    q = Painter(seed=4); q.add(blob([(eye[0] - 3, eye[1] + 7), (snout[0] - 3, eye[1] + 8), (snout[0] - 3, eye[1] + 10), (eye[0], eye[1] + 10)]), mw, thick=1.5, seam=False, cast=False)
    # the flames along its back, swept back
    for t in (0.42, 0.52, 0.62, 0.72):
        (x, y), w = spine_at(sp, ws, t); y -= w * 0.45; h_ = 7 + 3 * ((t * 10) % 2)
        q.add(blob([(x - 3, y + 2), (x + 3, y + 2), (x + 1, y - h_ * 0.5), (x - 5, y - h_), (x - 2, y - h_ * 0.4)]), fl[1:], thick=2, seam=False, cast=False)
    paste_over(px, q.render())
    eye_px(px, eye[0], eye[1], f, big=True, default=('ink', 0))
    extras(px, f, spine=[(50, 66), (60, 64), (70, 64), (80, 62)], head=(eye[0] - 3, eye[1] - 3))
    place()
    return px.img()


def ember_salamander(fi, f):
    from art93_c_fire import lavapool_bg, embers_up
    return card(f, 'volcanic', sala_draw2, (108, 58), glow=(66, 60, 44), horizon_y=62, bg=lavapool_bg, fg=lambda s, f_, m: embers_up(s, m, 16),
                shadow=(56, 95, 50, 3), avoid=lambda x, y: 90 < x < 120 and 50 < y < 72)


# -------------------------------------------------- Pale Newt: the cave axolotl, gills spread, smiling at the edge of its pool
def newt_draw2(f, rim):
    place(k=1.15, cx=60, cy=94)
    body = R(f, 'body', main=True); bel = R(f, 'belly'); gl = R(f, 'gill', 0); fn = R(f, 'fin', 0)
    sp = [(4, 70), (16, 76), (30, 80), (44, 78), (58, 74), (72, 73), (84, 70), (90, 66)]
    ws = [2, 5, 8, 11.5, 13, 12.5, 11, 10]
    q0 = Painter(rim_col=rim, seed=78)
    a = lizard(f, rim, body, bel, seed=79, spine=sp, widths=ws, leg_k=0.85)
    pt = a['pt']
    # the fin along the tail and back, under the body in drawing order
    pt.parts.insert(2, pt.parts[-1].__class__(limb([(4, 66), (14, 68), (28, 71), (44, 70), (56, 68)], [1, 4, 6, 4, 1]), fn, thick=1.5, seam=False,
                                                bias=0.0, flat=0.4))
    if f.get('saddle'):
        pt.parts[2].marks = []
    # gills: three feathery fronds each side, far ones darker
    for (bx, by, tips, b_) in [(96, 58, [(98, 45), (104, 44), (109, 48)], -0.16), (91, 64, [(84, 49), (80, 55), (79, 62)], 0.0)]:
        for (tx, ty) in tips:
            pt.add(limb([(bx, by), ((bx + tx) / 2, (by + ty) / 2 - 1), (tx, ty)], [3.4, 3.0, 2.0]), gl, bias=b_, thick=1.4, seam=False, fur=0.25, flow=90)
    eye, snout = lz_head(pt, body, 'newt', dx=0, dy=0)
    px = lizard_finish(a, PAL.darker(body[0], 1))
    px.stamp(eye[0], eye[1], ['kk', 'kw'], {'k': C(*f['eye']) if f['eye'][0] != 'ink' else INK, 'w': WHITE})
    px.line([(snout[0] - 14, snout[1] + 0.5), (snout[0] - 8, snout[1] + 2.5), (snout[0] - 2, snout[1] + 0.5)], PAL.darker(body[0], 1))  # the smile
    extras(px, f, spine=[(48, 70), (58, 67), (68, 67), (78, 66)], head=(eye[0] - 3, eye[1] - 3))
    place()
    return px.img()


def blind_newt(fi, f):
    from art93_c_deep import cavepool_bg
    from art93_c_b import stalag_fg
    return card(f, 'cave', newt_draw2, (110, 58), glow=(64, 60, 44), horizon_y=72, bg=cavepool_bg, fg=stalag_fg,
                avoid=lambda x, y: 80 < x < 120 and 40 < y < 74)


CARDS.update({'sand_skink': sand_skink, 'shard_lizard': shard_lizard, 'clay_lizard': clay_lizard, 'ember_salamander': ember_salamander,
              'blind_newt': blind_newt})


# ===================================================================== Ash Hound: the cinder gallop (the Bramble Fox's run, a hound's build)
def hound2_draw(f, rim):
    place(rot=-2, cx=64, cy=50, k=1.0, dx=-3, dy=8)
    Hd = lambda pts: [(x + 3, y - 9) for (x, y) in pts]
    pt = Painter(back=(0.8, -0.5, -0.3), rim_col=rim, seed=45)
    fur = R(f, 'body', main=True, shift=0); belly = R(f, 'belly'); dk = R(f, 'dark', 0)
    sock = R(f, 'socks', 0) if f.get('socks') else dk
    mw = ramp(f.get('maw', 'fire'), None); fl = ramp(f.get('flame', 'fire'), f.get('flame_first'))
    st = R(f, 'stripes', 0) if f.get('stripes') else None
    sock_f = poly([(99, 62), (124, 62), (124, 96), (101, 96)])
    pt.add(limb([(82, 53), (89, 64), (100, 73), (107, 77)], [11, 7, 5, 4.6]), fur, bias=-0.15, fur=0.06, flow=60, marks=[(sock_f, sock, 0.2)])
    pt.add(limb([(48, 45), (41, 56), (29, 61), (19, 60)], [13, 7.5, 5, 4.4]), fur, bias=-0.15, fur=0.06, flow=200,
           marks=[(poly([(4, 54), (25, 54), (25, 72), (4, 72)]), sock, 0.2)])
    pt.add(ell(109, 78, 3.8, 2.3, 20), sock, bias=-0.12, cast=False)
    pt.add(ell(17, 60, 3.6, 2.2, -10), sock, bias=-0.12, cast=False)
    pt.add(limb([(36, 36), (27, 33), (18, 32), (10, 28)], [7, 5.5, 4.2, 3]), fur, fur=0.1, flow=200, thick=3)        # the whip tail
    body = blob([(31, 34), (40, 27), (52, 25), (66, 27), (79, 33), (89, 39), (96, 49), (95, 60), (87, 65), (78, 62), (68, 56),
                 (57, 52), (47, 50), (38, 48), (31, 42)])
    bm = [(blob([(97, 49), (96, 60), (87, 66), (76, 63), (64, 56), (70, 55), (82, 56), (90, 52)]), belly, 0.3, 0.1)]
    if st:
        for x in (46, 56, 66, 76):
            bm.append((poly([(x - 2, 20), (x + 3, 20), (x + 1, 40), (x - 3, 40)]), st, 0.2, 0.5 if f.get('stripes_glow') else 0.0))
    pt.add(body, fur, fur=0.12, flow=195, thick=10, marks=bm)
    pt.add(blob([(35, 33), (47, 35), (51, 44), (45, 53), (35, 55), (28, 49), (29, 39)]), fur, fur=0.1, flow=210, thick=8)
    pt.add(limb([(34, 51), (24, 54), (14, 52), (7, 48)], [8, 5.5, 4.8, 4.4]), fur, fur=0.06, flow=190, seam='all',
           marks=[(poly([(0, 42), (16, 44), (16, 64), (0, 64)]), sock, 0.2)])
    pt.add(ell(6, 47.5, 3.8, 2.5, -25), sock, cast=False)
    pt.add(blob([(80, 36), (88, 30), (98, 32), (103, 42), (100, 56), (92, 62), (85, 57)]), fur, fur=0.1, flow=150, seam=False, cast=False,
           marks=[(blob([(103, 44), (100, 58), (90, 63), (88, 56), (96, 50)]), belly, 0.25, 0.1)])
    pt.add(limb([(87, 52), (94, 62), (104, 70), (112, 73)], [12, 7.5, 5.4, 5]), fur, fur=0.06, flow=40, marks=[(sock_f, sock, 0.2)])
    pt.add(ell(114, 73.5, 4.2, 2.6, 15), sock, cast=False)
    # head: a hound's long skull with a stop, ears laid back by the speed, the jaws parted and glowing
    pt.add(tri(*Hd([(90, 44), (97, 41), (84, 30)])), fur, bulge=0.6, cast=False, bias=-0.12)
    pt.add(blob(Hd([(96, 57), (104, 59), (113, 61), (119, 63), (114, 66), (104, 65), (97, 62)])), fur, thick=3)            # lower jaw, dropped
    pt.add(blob(Hd([(91, 45), (96, 39), (104, 39), (110, 44), (116, 50), (122, 54), (121, 58), (113, 59), (104, 58), (97, 57), (92, 52)])), fur,
           thick=7, fur=0.05, flow=20)
    pt.add(tri(*Hd([(96, 43), (106, 43), (88, 31)])), fur, bulge=0.6, marks=[(tri(*Hd([(97, 42), (102, 42), (91, 34)])), dk, 0.0)])
    img = pt.render(); px = Px(img)
    px.stamp(106, 50, ['mmmmmmmmmmmmmmm', '.mmhhhhhmmmmm..', '..mmmmmmm......'], {'m': mw[2], 'h': mw[-1]})          # the glowing maw
    for x in range(108, 122, 3): px.dot(x, 50, WHITE); px.dot(x - 1, 52, WHITE)
    px.stamp(123, 45, ['kk', 'kk'], {'k': INK})
    iris = C(*f['eye']) if f['eye'][0] != 'ink' else C('petal_yellow', 3)
    px.stamp(106, 37, ['.kkkk.', 'kwyykk', '.kkkkk'], {'k': INK, 'w': WHITE, 'y': iris})
    # flames rising off its back and streaming from the tail tip
    q = Painter(seed=12, outline=False, amb=0.5)
    for (x, y, h_) in [(48, 27, 9), (57, 25, 11), (66, 26, 10), (75, 29, 9), (83, 33, 7), (9, 27, 9), (14, 30, 6)]:
        q.add(blob([(x - 3, y + 2), (x + 3, y + 2), (x + 1, y - h_ * 0.5), (x - 6, y - h_), (x - 2, y - h_ * 0.4)]), fl[1:], thick=2, seam=False, cast=False)
    paste_over(px, q.render())
    extras(px, f, spine=None, head=(101, 29))
    if f.get('spikes') and not f.get('flame'):
        spikes(px, R(f, 'spikes', 0), [(52, 26), (60, 25), (68, 26), (76, 29)], h=5, w=2.4, lean=-0.6)
    place()
    return px.img()


def ash_hound(fi, f):
    from art93_c_b import scorch_fg
    return card(f, 'volcanic', hound2_draw, (106, 44), glow=(64, 52, 42), horizon_y=62, shadow=(62, 94, 44, 3.5), fg=scorch_fg,
                avoid=lambda x, y: 92 < x < 124 and 40 < y < 66)


CARDS.update({'ash_hound': ash_hound})


# ===================================================================== birds: a wing built like a wing (arm, wrist, fingered primaries)
def wing_mask(S, Wr, T, depth, nf=7, fingers=0.0, tip_depth=0.25):
    """A spread wing: the leading edge shoulder S -> wrist Wr -> tip T; the trailing edge set back `depth` (perpendicular, toward
    the body's tail side) with a scallop per feather; fingers > 0 notches the primaries apart."""
    lead = spline([S, Wr, T], False, 12)
    n = len(lead)
    # which side is "behind": the side away from the wing's mean normal pointing toward +y (down) in screen
    pts_t = []
    for i in range(n - 1, -1, -1):
        t = i / float(n - 1)
        a = lead[max(0, i - 1)]; b = lead[min(n - 1, i + 1)]; dx, dy = b[0] - a[0], b[1] - a[1]; d = math.hypot(dx, dy) or 1
        nx, ny = dy / d, -dx / d
        dep = depth * (tip_depth + (1 - tip_depth) * (1 - t ** 1.8))
        bump = 0.18 * depth * abs(math.sin(t * nf * math.pi)) if t > 0.15 else 0
        notch = fingers * depth * (abs(math.sin(t * nf * math.pi)) ** 3) if t > 0.55 else 0
        k_ = dep - bump * 0.4 - notch
        pts_t.append((lead[i][0] + nx * k_, lead[i][1] + ny * k_))
    return poly(lead + pts_t)


def add_wing(pt, S, Wr, T, depth, rmp, tip=None, cov=None, dl=0.0, nf=7, fingers=0.0, tip_from=0.62, flip=False, round_=0.25, prim=0, plen=1.0):
    """Paint a wing with darker primaries toward the tip and a lighter band of coverts along the leading edge. prim > 0: the hand
    is drawn as that many separate primary feathers fanning from the wrist (a spread wing seen from the front or below)."""
    if flip: depth = -depth
    if prim:
        ux, uy = T[0] - Wr[0], T[1] - Wr[1]; L = math.hypot(ux, uy) or 1; ux, uy = ux / L, uy / L
        nx, ny = uy, -ux                                                     # the trailing side, as in wing_mask
        if depth < 0: nx, ny = -nx, -ny
        for i in range(prim):
            t = i / max(1, prim - 1)
            ang = t * 0.95                                                   # fan from along the arm toward the trailing edge
            dx_ = ux * math.cos(ang) + nx * math.sin(ang); dy_ = uy * math.cos(ang) + ny * math.sin(ang)
            ln = (L * (1.08 - 0.42 * t) + abs(depth) * 0.3) * plen
            b0 = (Wr[0] + ux * L * 0.15 + nx * abs(depth) * 0.3 * t, Wr[1] + uy * L * 0.15 + ny * abs(depth) * 0.3 * t)
            e_ = (b0[0] + dx_ * ln, b0[1] + dy_ * ln)
            pt.add(limb([b0, ((b0[0] + e_[0]) / 2, (b0[1] + e_[1]) / 2), e_], [abs(depth) * 0.36 * max(1, 1 / plen), abs(depth) * 0.32 * max(1, 1 / plen), 1.4]),
                   tip if (tip and t < 0.75) else rmp, thick=1.6, bias=dl - 0.05 * t, flat=0.4, seam='all')
        T = (Wr[0] + ux * L * 0.55, Wr[1] + uy * L * 0.55); fingers = 0.0; round_ = max(round_, 0.55); tip = None
    m = wing_mask(S, Wr, T, depth, nf, fingers, tip_depth=round_)
    marks = []
    if tip:
        lead = spline([S, Wr, T], False, 12); a = lead[int((len(lead) - 1) * tip_from)]
        ux, uy = T[0] - a[0], T[1] - a[1]; d = math.hypot(ux, uy) or 1; ux, uy = ux / d, uy / d; vx, vy = -uy, ux
        L = 80
        marks.append((poly([(a[0] + vx * L, a[1] + vy * L), (a[0] - vx * L, a[1] - vy * L), (a[0] - vx * L + ux * L, a[1] - vy * L + uy * L),
                            (a[0] + vx * L + ux * L, a[1] + vy * L + uy * L)]) & m, tip, 0.0))
    if cov:
        cm = limb([S, Wr, (Wr[0] + (T[0] - Wr[0]) * 0.35, Wr[1] + (T[1] - Wr[1]) * 0.35)], [abs(depth) * 0.6, abs(depth) * 0.45, abs(depth) * 0.25])
        marks.append((cm & m, cov, 0.0, 0.05))
    pt.add(m, rmp, thick=3, bias=dl, flat=0.35, seam='all', marks=marks)
    return m


def feather_lines(px, S, Wr, T, depth, col, nf=7, flip=False):
    """Pixel lines between the flight feathers, from the leading edge back toward the trailing edge."""
    if flip: depth = -depth
    lead = spline([S, Wr, T], False, 12); n = len(lead)
    for kk in range(1, nf + 3):
        t = kk / float(nf + 3); i = int(t * (n - 1))
        if t < 0.25: continue
        a = lead[max(0, i - 1)]; b = lead[min(n - 1, i + 1)]; dx, dy = b[0] - a[0], b[1] - a[1]; d = math.hypot(dx, dy) or 1
        nx, ny = dy / d, -dx / d; dep = depth * 0.75
        px.line([(lead[i][0] + nx * dep * 0.35, lead[i][1] + ny * dep * 0.35), (lead[i][0] + nx * dep * 0.95 - dx / d * 2, lead[i][1] + ny * dep * 0.95 - dy / d * 2)], col)


# -------------------------------------------------- Salt Gull: wheeling over the surf with a stolen fish
def gull2_draw(f, rim):
    place(rot=-8, cx=64, cy=56, k=1.0, dx=2, dy=0)
    pt = Painter(rim_col=rim, seed=123, key=(-0.4, -0.8, 0.45))
    body = R(f, 'body', main=True); bel = R(f, 'belly'); hd = R(f, 'head', -1, default=f['body']); wg = R(f, 'wing', 1); tp = R(f, 'tip', 0)
    bk = R(f, 'beak', 0); lg = R(f, 'legs', 0, default=f.get('beak'))
    add_wing(pt, (68, 50), (62, 30), (42, 10), 11, wg, tip=tp, dl=-0.16, nf=6, fingers=0.15, tip_from=0.72)                   # far wing, raised
    pt.add(blob([(34, 56), (18, 52), (14, 58), (18, 62), (32, 62)]), body, thick=2.4)  # tail
    pt.add(blob([(30, 58), (42, 50), (60, 47), (76, 50), (84, 56), (78, 62), (58, 65), (40, 64)]), body, thick=9,
           marks=[(blob([(42, 62), (60, 64), (80, 58), (76, 64), (56, 67)]), bel, 0.2, 0.1)])
    pt.add(ell(44, 66, 3, 2, 0), lg, thick=1.4, cast=False)                                                      # feet tucked under the tail
    pt.add(ell(86, 50, 7.5, 6.6), hd, thick=5)
    pt.add(blob([(92, 48), (104, 50), (100, 52.5), (92, 52)]), bk, thick=1.6)
    pt.add(blob([(92, 53), (102, 55), (98, 57), (92, 56)]), bk, thick=1.4, bias=-0.08)
    add_wing(pt, (60, 58), (44, 72), (12, 78), 13, wg, tip=tp, nf=6, fingers=0.15, tip_from=0.72, flip=True)                             # near wing, raised and swept back
    img = pt.render(); px = Px(img)
    feather_lines(px, (60, 58), (44, 72), (12, 78), 13, PAL.darker(wg[1], 1), nf=6, flip=True)
    eye_px(px, 87, 48, f, default=('petal_yellow', 3))
    px.dot(101, 53, C('petal_red', 3))
    fish = Painter(seed=124); fr = ramp('silver', None) if 'silver' in PAL.ramps else ramp('steel', None)
    fish.add(blob([(98, 56), (104, 55), (110, 58), (106, 61), (100, 60)]), fr, thick=2, seam=False)
    fish.add(tri((98, 58), (93, 54), (93, 62)), fr, thick=1, seam=False)
    paste_over(px, fish.render())
    extras(px, f, spine=None, head=(84, 44), hscale=0.7)
    place()
    return px.img()


def salt_gull(fi, f):
    from art93_c_coast import water_band
    return card(f, 'coast', gull2_draw, (88, 50), glow=(64, 50, 46), horizon_y=56,
                fg=lambda s, f_, m: water_band(s, m, 82), avoid=lambda x, y: 76 < x < 112 and 40 < y < 64)


CARDS.update({'salt_gull': salt_gull})


# ===================================================================== The Pale Scholar: an owl's ghost in a gown, mid-lecture
def scholar2_draw(f, rim):
    place(rot=0, cx=64, cy=56, k=1.0, dx=0, dy=4)
    pt = Painter(rim_col=rim, seed=411, key=(-0.4, -0.8, 0.45), amb=0.25)
    body = R(f, 'body', main=True); bel = R(f, 'belly', -1, default=f['body']); wg = R(f, 'wing', 0, default=f['body']); cp = R(f, 'cap', 0, default='cloth_navy')
    ts = R(f, 'tassel', 0, default='gold'); bk = R(f, 'book', 0, default='cloth_navy'); be = R(f, 'beak', 0, default='gold'); er = R(f, 'eye_ring', 0, default='magic_teal')
    # the far wing raised like a lecturer's hand, its primaries spread as fingers
    add_wing(pt, (46, 40), (34, 26), (24, 4), 11, wg, dl=-0.12, nf=5, fingers=0.35, round_=0.45)
    # the gown, its hem fraying into mist
    gown = [(42, 40), (44, 30), (54, 26), (74, 26), (84, 30), (86, 40)]
    for k in range(6): gown += [(92 - k * 9, 98 + (k % 2) * 5), (88 - k * 9, 92)]
    gown += [(36, 98)]
    pt.add(poly(gown), body, thick=12, fur=0.08, flow=90, marks=[(blob([(54, 42), (74, 42), (72, 72), (56, 72)]), bel, 0.2, 0.08)])
    # the near wing holding the open book
    pt.add(blob([(76, 50), (98, 54), (100, 66), (78, 66)]), bk, thick=2, flat=0.5,
           marks=[(poly([(80, 52), (98, 55), (98, 57), (80, 54)]), ramp('ui_paper', None), 0.0)])
    add_wing(pt, (80, 34), (86, 48), (82, 62), 8, wg, nf=4, fingers=0.2, round_=0.5, flip=True)
    # the owl's head: broad and round with ear tufts, a pale facial disc
    for (bx, tx, dl) in [(50, 46, -0.1), (78, 82, 0.0)]:
        pt.add(tri((bx - 5, 12), (bx + 5, 10), (tx, -4)), body, bulge=0.5, cast=False, bias=dl)
    pt.add(blob([(44, 18), (48, 6), (58, 1), (70, 1), (80, 6), (84, 18), (80, 30), (64, 34), (48, 30)]), body, thick=9,
           marks=[(blob([(48, 14), (56, 8), (64, 13), (72, 8), (80, 14), (78, 26), (64, 31), (50, 26)]), bel, 0.0, 0.08)])
    pt.add(poly([(42, 0), (64, -9), (86, 0), (64, 7)]), cp, thick=2, flat=0.5)                                          # mortarboard
    img = pt.render(); px = Px(img)
    px.line([(64, 0), (82, 4), (84, 14)], ts[2]); px.stamp(83, 14, ['tt', 'tt', 'tt'], {'t': ts[-1]})
    for side in (-1, 1):
        x = 64 + side * 8
        px.stamp(x - 4, 12, ['.rrrr.', 'rwwwwr', 'rwkkwr', 'rwkkwr', 'rwwwwr', '.rrrr.'], {'r': er[2], 'w': C('snow', 7), 'k': C(*f['eye']) if f.get('eye') else INK})
        px.line([(x - 4, 10), (x + 3, 11 - side)], PAL.darker(body[1], 1))                                             # stern brows
    px.stamp(62, 19, ['bbb', 'bbb', '.b.'], {'b': be[2]})
    for (x, y) in [(84, 56), (88, 57), (92, 58)]: px.line([(x, y), (x + 3, y + 0.6)], INK)
    for (x, y) in [(104, 44), (108, 38), (100, 34), (112, 50)]: px.stamp(x - 1, y - 1, ['.w.', 'www', '.w.'], {'w': C('snow', 7)})
    extras(px, f, spine=None, head=None)
    place()
    return px.img()


def boss_lich_owl(fi, f):
    from art93_c_boss import library_bg
    return card(f, 'ruin', scholar2_draw, (64, 20), glow=(64, 40, 50), horizon_y=86, bg=library_bg, moods={'base': 'night'},
                avoid=lambda x, y: 48 < x < 82 and 8 < y < 32)


CARDS.update({'boss_lich_owl': boss_lich_owl})


# ===================================================================== bones: a shaft swelling to knobbed ends, not a tube
def bone(pt, a, b, w, rmp, knob=1.75, **kw):
    """One long bone from a to b: thin shaft, swollen knuckle at each end."""
    m1 = (a[0] + (b[0] - a[0]) * 0.18, a[1] + (b[1] - a[1]) * 0.18); m2 = (a[0] + (b[0] - a[0]) * 0.82, a[1] + (b[1] - a[1]) * 0.82)
    mid = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
    kw.setdefault('thick', max(1.2, w * 0.6)); kw.setdefault('seam', 'all')
    pt.add(limb([a, m1, mid, m2, b], [w * knob, w * 1.05, w * 0.9, w * 1.05, w * knob], n=6), rmp, **kw)


def colossus2_draw(f, rim):
    place(rot=0, cx=64, cy=60, k=1.0, dx=0, dy=2)
    pt = Painter(rim_col=rim, seed=221, key=(-0.4, -0.8, 0.45))
    bn = R(f, 'bone', main=True); gl = R(f, 'glow', 0); hr = R(f, 'horn', -1, default=f['bone'])
    far = dict(bias=-0.15)
    # far arm hanging, hand open
    bone(pt, (47, 31), (38, 45), 4, bn, **far); bone(pt, (38, 45), (31, 58), 3.4, bn, **far)
    # legs: thigh bones and shins, the far leg first
    bone(pt, (58, 68), (54, 82), 5, bn, **far); bone(pt, (54, 82), (52, 95), 4.2, bn, **far)
    pt.add(blob([(46, 96), (52, 94), (58, 96), (56, 99), (46, 99)]), bn, cast=False, **far)
    pt.add(limb([(64, 72), (64, 30)], [5, 6]), bn, thick=2, marks=[(poly([(58, y), (70, y), (70, y + 1), (58, y + 1)]), PAL_STEP(bn), 0.0) for y in range(34, 72, 4)])  # spine
    pt.add(blob([(52, 64), (58, 60), (70, 60), (76, 64), (72, 72), (64, 74), (56, 72)]), bn, thick=4)                  # pelvis
    for i, y in enumerate((36, 42, 48, 54)):                                                                           # ribs
        w = 16 - i * 1.5
        pt.add(limb([(64 - w, y + 4), (64 - w * 0.6, y - 2), (64, y)], [2.6, 2.6, 2]), bn, thick=1.2, seam='all')
        pt.add(limb([(64, y), (64 + w * 0.6, y - 2), (64 + w, y + 4)], [2, 2.6, 2.6]), bn, thick=1.2, seam='all')
    bone(pt, (70, 68), (77, 82), 5.4, bn); bone(pt, (77, 82), (79, 95), 4.6, bn)
    pt.add(blob([(74, 96), (80, 94), (88, 96), (86, 99), (74, 99)]), bn, cast=False)
    pt.add(blob([(42, 30), (52, 26), (76, 26), (86, 30), (80, 34), (48, 34)]), bn, thick=3)                             # collarbones
    # near arm raised, the fist clenched
    bone(pt, (82, 30), (94, 21), 4.6, bn); bone(pt, (94, 21), (101, 9), 4, bn)
    pt.add(blob([(97, 6), (101, 1), (107, 2), (109, 8), (105, 11), (99, 11)]), bn, thick=3)
    # the skull, a heavy jaw hanging open beneath it
    pt.add(blob([(56, 24), (58, 30), (64, 32), (70, 30), (72, 24), (64, 26)]), bn, thick=3, bias=-0.05)              # jaw
    pt.add(blob([(53, 20), (52, 12), (57, 5), (71, 5), (76, 12), (75, 20), (70, 24), (58, 24)]), bn, thick=6)
    img = pt.render(); px = Px(img)
    horns(px, hr, (56, 9), (44, -3), w=3.6, back=((72, 9), (84, -3)))
    q = Painter(seed=222, outline=False, amb=0.7); q.add(ell(64, 46, 7, 8), gl, thick=3, seam=False, cast=False); paste_over(px, q.render())
    ey = C(*f['eye']) if f.get('eye') else gl[-1]
    px.stamp(56, 12, ['.kkk..kkk', 'kkekkkkek', '.kkk..kkk'], {'k': INK, 'e': ey})
    px.stamp(62, 17, ['kk'], {'k': INK})                                                                                # nose hole
    px.stamp(59, 22, ['wkwkwkwkw'], {'w': bn[-1], 'k': INK}); px.stamp(60, 27, ['wkwkwkw'], {'w': bn[-1], 'k': INK})    # teeth
    for (u, v) in [(-2, 6), (0, 7), (2, 6)]: px.line([(31, 58), (31 + u, 58 + v)], bn[2])                               # finger bones
    for (x, y) in [(100, 6), (103, 5), (106, 6)]: px.dot(x, y, PAL.darker(bn[1], 1))                                     # knuckles
    extras(px, f, spine=None, head=None)
    place()
    return px.img()


def bone_colossus(fi, f):
    from art93_c_dry import quake_fg, bones_fg
    return card(f, 'barrens', colossus2_draw, (64, 16), glow=(64, 44, 48), horizon_y=62, sun=(22, 20), shadow=(64, 99, 30, 3),
                fg=lambda s, f_, m: (quake_fg(s, f_, m, 64, 99), bones_fg(s, f_, m)), avoid=lambda x, y: 50 < x < 78 and 6 < y < 28)


CARDS.update({'bone_colossus': bone_colossus})
