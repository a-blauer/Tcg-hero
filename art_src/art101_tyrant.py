"""1.0: THE CINDER TYRANT, third try (144 px frames).

A tyrant lizard of cooled black lava, built to read at a glance: a dark heavy silhouette (a wedge of a head on a thick neck, a deep
chest, two drumstick thighs, a long tail held out level), a row of obsidian blades down its spine, two horns swept back off its
skull. Its hide is basalt in broad plates, each plate's top edge catching the light. The fire is kept to a few places so it means
something: the hot eye under a heavy brow, the nostril, the seams between the scutes of its belly and throat, a few cracks over the
thigh. They burn brighter as it winds up.

The mouth reads as a mouth at game zoom: when the jaws part, the inside is black (only a small coal of fire far back in the throat),
rimmed by a lit lower jaw and a row of big separate fangs top and bottom, so the opening is the darkest shape on it.

Frames (the game's): 0-1 standing, breathing; 2-5 the stride; 6 rearing back, jaws opening; 9 reared right up, jaws wide; 7 the bite,
lunging down and forward, jaws wide; 10 coming back up; 8 hurt, head flung up; 11-12 coming toward you; 13-14 going away."""
import math, sys
import numpy as np
from scipy import ndimage
from art101_kit import Canvas, R, shift, chaikin, install, check, sheet_preview

S = 144; G = 141.0

FORMS = [
    dict(name='common', hide=R(['ink:0', 'basalt:1', 'basalt:2', 'basalt:3', 'basalt:4', 'basalt:5', 'neutral:5']),
         blade=R(['ink:0', 'obsidian:1', 'obsidian:2', 'obsidian:3', 'obsidian:4', 'neutral:5']),
         fire=R(['ember:0', 'ember:1', 'fire:1', 'fire:2', 'fire:3', 'fire:4', 'fire:5']), scute=R(['ink:0', 'ember:0', 'barrens:0', 'barrens:1', 'barrens:2'])),
    dict(name='Wildmark', hide=R(['ink:0', 'coal:1', 'leaf_dark:0', 'leaf_dark:1', 'leaf_dark:2', 'leaf_dark:3', 'leaf_dark:5']),
         blade=R(['ink:0', 'cloth_black:1', 'cloth_black:2', 'cloth_black:3', 'cloth_black:4', 'neutral:5']),
         fire=R(['gold:0', 'gold:1', 'magic_gold:0', 'magic_gold:1', 'magic_gold:2', 'magic_gold:3', 'magic_gold:4']), scute=R(['ink:0', 'bark_dark:0', 'bark_dark:1', 'bark_dark:2', 'bark_dark:3'])),
    dict(name='Dusk', hide=R(['ink:0', 'obsidian:1', 'cloth_navy:0', 'cloth_navy:1', 'cloth_navy:2', 'cloth_navy:3', 'cloth_navy:4']),
         blade=R(['ink:0', 'adamant:0', 'adamant:1', 'adamant:2', 'adamant:3', 'adamant:5']),
         fire=R(['cloth_purple:0', 'magic_violet:0', 'magic_violet:1', 'magic_violet:2', 'magic_violet:3', 'magic_violet:4', 'foam:2']), scute=R(['ink:0', 'obsidian:1', 'cloth_purple:0', 'cloth_purple:1', 'cloth_purple:2'])),
    dict(name='Frost', hide=R(['ink:1', 'slate:0', 'slate:1', 'slate:2', 'slate:3', 'slate:4', 'slate:5']),
         blade=R(['ink:1', 'mithril:0', 'mithril:1', 'mithril:2', 'mithril:3', 'mithril:5']),
         fire=R(['cloth_navy:1', 'magic_blue:0', 'magic_blue:1', 'magic_blue:2', 'magic_blue:3', 'magic_blue:4', 'foam:2']), scute=R(['ink:1', 'water:0', 'water:1', 'water:2', 'water:3'])),
    dict(name='Gilded', hide=R(['ink:1', 'brass:0', 'brass:1', 'brass:2', 'brass:3', 'brass:4', 'brass:5']),
         blade=R(['ink:1', 'steel:0', 'steel:1', 'steel:2', 'steel:4', 'steel:5']),
         fire=R(['magic_red:0', 'magic_red:1', 'magic_red:2', 'magic_red:3', 'magic_red:4', 'petal_white:3', 'petal_white:4']), scute=R(['ink:1', 'bark:0', 'gold:0', 'gold:1', 'gold:2'])),
]
TOOTH = R(['coal:2', 'salt:0', 'salt:1', 'salt:2', 'salt:4'])
MOUTH = R(['ink:0', 'ink:1', 'ember:0', 'ember:1'])


def rot(o, a):
    ca, sa = math.cos(a), math.sin(a); return (o[0] * ca + o[1] * sa, -o[0] * sa + o[1] * ca)


def add(p, q): return (p[0] + q[0], p[1] + q[1])


def ik(a, b, l1, l2, fwd=1):
    dx, dy = b[0] - a[0], b[1] - a[1]; d = max(1e-3, math.hypot(dx, dy)); d2 = min(d, l1 + l2 - 0.5)
    ang = math.atan2(dy, dx); c = (l1 * l1 + d2 * d2 - l2 * l2) / (2 * l1 * d2); bb = math.acos(max(-1, min(1, c)))
    k = ang - bb * fwd; return (a[0] + l1 * math.cos(k), a[1] + l1 * math.sin(k))


class T:
    def __init__(s, fm, C, glow):
        s.fm, s.C, s.glow = fm, C, glow; s.H = fm['hide']; s.B = fm['blade']; s.Fi = fm['fire']; s.Sc = fm['scute']

    def hide(s, m, far=False, mix=0.55, **kw):
        kw.setdefault('pw', 1.5)
        return s.C.paint(m, s.H, steps=[1, 2, 3] if far else [1, 2, 3, 4], mix=mix, **kw)

    def blade(s, base, tip, w, far=False):
        """An obsidian blade: its face toward the light bright, the other dark, a lit edge between."""
        C = s.C; (bx, by), (tx, ty) = base, tip
        nx, ny = -(ty - by), tx - bx; L = max(1e-3, math.hypot(nx, ny)); nx, ny = nx / L * w, ny / L * w
        A = C.tri((bx - nx, by - ny), (bx, by), (tx, ty)); Bm = C.tri((bx, by), (bx + nx, by + ny), (tx, ty))
        lit, dark = (A, Bm) if (-nx - ny) > 0 else (Bm, A)
        C.paint(dark, s.B, v=0.2, steps=[1, 2] if not far else [1, 1], mix=0.0)
        C.paint(lit, s.B, v=0.5, steps=[3, 4] if not far else [2, 2], mix=0.0, edge=False)
        C.set(C.cap(((bx + 2 * tx) / 3, (by + 2 * ty) / 3), (tx, ty), 0.5) & (A | Bm), 5 if not far else 3)
        return A | Bm

    def fang(s, base, tip, w):
        C = s.C; (bx, by), (tx, ty) = base, tip
        nx, ny = -(ty - by), tx - bx; L = max(1e-3, math.hypot(nx, ny)); nx, ny = nx / L * w, ny / L * w
        m = C.tri((bx - nx, by - ny), (bx + nx, by + ny), (tx, ty))
        C.paint(m, TOOTH, v=0.5, steps=[2, 3], mix=0.0, edge=True, line=1, cast=False)
        C.set(m & (C.xx < (bx + tx) / 2 + 0.2), 3, TOOTH)
        return m


def draw(fm, view='side', hip=(58, 88), a=0.06, head=0.0, jaw=0.05, glow=0.4, near=(12, 0), far=(-10, 0), arm=0.0, tail=0.0,
         hurt=False, breath=0.0):
    C = Canvas(S); t = T(fm, C, glow)
    if view != 'side': return draw_front(fm, C, t, view, glow, near, far, breath)
    hx, hy = hip[0], hip[1] + breath
    P = lambda o, ang=a: add((hx, hy), rot(o, ang))
    H = fm['hide']
    # ---- the whole silhouette, for the body's light
    nb = P((31, -14)); hd = a + head
    Hb = add(nb, rot((10, -24), a + head * 0.5))
    PH = lambda o: add(Hb, rot(o, hd))
    torso_pts = [P(p) for p in ((-18, -12), (-4, -21), (14, -23), (30, -19), (40, -8), (41, 6), (32, 16), (14, 21), (-4, 17), (-16, 8))]
    tail_pts = [P((-8, -4)), P((-24, -5 - tail * 2), a * 0.7), P((-35, -3 - tail * 5), a * 0.5), P((-43, 1 - tail * 8), a * 0.3), P((-49, 4 - tail * 10), a * 0.2)]
    tail_rs = [15, 11, 7, 4, 1.6]
    neck_pts = [P((26, -6)), nb, add(nb, rot((6, -13), a + head * 0.3)), Hb]; neck_rs = [15, 13, 11.5, 10]
    skull_pts = [(x * 1.12, y * 1.12) for x, y in [(-9, 2), (-10, -8), (-4, -14), (6, -16), (16, -16), (22, -13), (30, -10), (36, -7), (38, -3), (37, 1), (20, 2), (4, 3)]]
    piv = PH((-2, 1)); ja = hd - jaw
    J = lambda o: add(piv, rot(o, ja))
    jaw_pts = [(x * 1.12, y * 1.12) for x, y in [(-6, -2), (8, -1), (34, 0), (35, 2.5), (24, 5), (6, 8), (-6, 6)]]
    sil = C.blob(torso_pts, 3) | C.limb(tail_pts, tail_rs) | C.limb(neck_pts, neck_rs) | C.blob([PH(p) for p in skull_pts], 2) | C.blob([J(p) for p in jaw_pts], 2)
    C.body_light(sil, flat=0.2, top=0.3, k=1.2)

    # ---- legs
    def leg(foot_x, lift, far_):
        top = P((2, 4)); ball = (hx + foot_x, G - 3 - lift); ank = (ball[0] - 6, ball[1] - 13)
        knee = ik(top, ank, 25, 21, -1)
        ang = math.atan2(knee[1] - top[1], knee[0] - top[0]) - math.pi / 2
        thigh = C.ell((top[0] + knee[0]) / 2 + 1, (top[1] + knee[1]) / 2 - 2, 14 if not far_ else 12, 19, ang)
        shin = C.limb([knee, ank], [9.0, 5.8]); meta = C.limb([ank, ball], [5.4, 4.4])
        toes = np.zeros_like(thigh); claws = []
        for dx_, dy_ in ((9, 0.6), (7, -0.8), (5, 1.6)):
            tp = (ball[0] + dx_, G - 3.2 - lift * 0.4 + dy_ * 0.3); toes |= C.limb([ball, tp], [3.4, 2.3]); claws.append(tp)
        t.hide(meta | toes | shin, far_, mix=0.3)
        for tp in claws:
            t.blade((tp[0] - 1, tp[1] - 0.5), (tp[0] + 4.5, G - 1.2 - lift * 0.4), 1.4, far_)
        t.blade((ank[0] - 0.5, ank[1] + 2), (ank[0] - 7, ank[1] + 5), 1.8, far_)
        return thigh, knee, top

    fthigh, _, _ = leg(far[0], far[1], True)
    t.hide(fthigh, True, mix=0.3)
    # far arm
    def arm_(far_):
        sh_ = P((36, 4)); el = add(sh_, rot((4, 9), arm * 0.6)); hd_ = add(el, rot((8, -1), arm))
        m = C.limb([sh_, el, hd_], [4.6, 3.4, 2.6]); t.hide(m, far_, mix=0.2)
        for c in (-1.2, 1.4): t.blade(add(hd_, (0.5, c)), add(hd_, (4.5, c + 2.0)), 1.0, far_)
        return m
    arm_(True)
    # ---- the spine's blades (the body covers their roots)
    spine = [(-38, -2, 0.35, 4), (-31, -6, 0.5, 6), (-26, -10, 0.6, 8), (-12, -17, 0.8, 10), (2, -21, 1, 12), (16, -22, 1, 13), (28, -19, 1, 11)]
    for u, v, k, sz in spine:
        pt = P((u, v - tail * (2 if u < -20 else 0)), a * k)
        tip = add(pt, rot((-sz * 0.65, -sz * 1.1), a * 0.7)); base = add(pt, rot((sz * 0.25, 4), a))
        t.blade(base, tip, sz * 0.38)
    for u, sz in ((6, 8), (12, 9), (18, 8)):                         # and up the back of the neck
        pass
    # ---- tail, torso, neck
    tailm = C.limb(tail_pts, tail_rs); t.hide(tailm)
    torso = C.blob(torso_pts, 3); t.hide(torso)
    neckm = C.limb(neck_pts, neck_rs); t.hide(neckm)
    for i, (u, sz) in enumerate(((0.25, 9), (0.55, 8), (0.85, 7))):  # blades up the back of the neck
        p0 = (neck_pts[1][0] + (Hb[0] - neck_pts[1][0]) * u, neck_pts[1][1] + (Hb[1] - neck_pts[1][1]) * u)
        n_ang = a + head * 0.4
        base = add(p0, rot((-7, -9.5), n_ang)); tip = add(base, rot((-sz * 0.9, -sz * 0.6), n_ang))
        t.blade(base, tip, sz * 0.35)
    # ---- the near thigh over the body
    thigh, knee, ttop = leg(near[0], near[1], False)
    t.hide(thigh, mix=0.45)
    # ---- the belly and throat: scutes with fire between them
    under = C.blob([P((-16, 6)), P((4, 10)), P((26, 4)), P((38, -6)), add(nb, rot((8, -4), a)), add(Hb, rot((4, 6), hd)), add(Hb, rot((30, 40), hd)), P((70, 60)), P((-16, 60))], 3)
    belly = (torso | neckm) & under & ~thigh
    sc_u = C.xx * math.cos(a) - C.yy * math.sin(a)                    # across the scutes
    C.paint(belly, t.Sc, steps=[1, 2, 3], mix=0.6, edge=False, cast=False)
    gap = belly & (np.mod(sc_u + 0.0, 6.5) < 1.2) & (ndimage.distance_transform_edt(belly) > 1.2)
    fs = [2, 3, 4] if glow < 0.5 else [3, 4, 5] if glow < 0.85 else [4, 5, 6]
    hot = C.ell(*P((38, 2)), 18, 24, -a)
    C.flat(gap, t.Fi, fs[1], glow=True); C.flat(gap & hot, t.Fi, fs[2], glow=True)
    C.flat(gap & ~hot & (C.body < 0.35), t.Fi, fs[0], glow=True)
    top_of_belly = belly & ~shift(belly, 1, 0)
    C.set(top_of_belly & ~C.glow, 0, t.Sc)
    # fire cracks over the thigh, few and bold
    for (u0, v0, u1, v1) in ((-2, 2, 5, 9), (5, 9, 3, 15), (5, 9, 11, 12), (-6, 12, -1, 17)):
        base_ = add(ttop, (0, 10)); cr = C.cap(add(base_, (u0, v0)), add(base_, (u1, v1)), 0.55) & thigh
        C.flat(cr, t.Fi, fs[0] + 1, glow=True)
    # ---- the near arm
    arm_(False)
    # ---- the head: lower jaw, the inside of the mouth, the skull
    jaw_m = C.blob([J(p) for p in jaw_pts], 2)
    skull = C.blob([PH(p) for p in skull_pts], 2)
    if jaw > 0.12:
        ut, lt = PH((41, 1)), J((39, 0)); mid = ((ut[0] + lt[0]) / 2, (ut[1] + lt[1]) / 2); hg = PH((-5, 2))
        notch = (mid[0] + (hg[0] - mid[0]) * 0.22, mid[1] + (hg[1] - mid[1]) * 0.22)
        inside = C.blob([hg, PH((20, 1.5)), ut, notch, lt, J((20, 0)), J((-5, -1))], 1) | C.ell(*PH((-3, 2.5)), 3.5, 3.0, -hd)
        inside &= ~skull
        C.flat(inside, MOUTH, 0)
        throat = inside & C.ell(*PH((-3, 3.5)), 4.5 + 2 * glow, 3.2 + 1.5 * glow, -hd)
        C.flat(throat, MOUTH, 2); C.flat(throat & C.ell(*PH((-4, 4)), 2.2 + glow, 1.6 + glow * 0.8, -hd), t.Fi, 3 + int(glow > 0.7), glow=True)
    t.hide(jaw_m, mix=0.4, line=0)
    C.set(jaw_m & ~shift(jaw_m, 1, 0) & ~C.ell(*PH((-3, 3)), 6, 6), 4, H)          # the lit top edge of the lower jaw
    for i, (x, ln) in enumerate(((8, 4.0), (16, 5.0), (24, 4.0), (32, 3.5))):          # lower fangs, standing on the jaw
        if jaw > 0.12 or i in (1, 3): t.fang(J((x, 0.6)), J((x + 0.6, -ln - (0 if jaw > 0.12 else -1))), 1.4)
    t.hide(skull, mix=0.45)
    if jaw > 0.12:
        for x, ln in ((6, 4.5), (13, 6.5), (20, 5.0), (28, 6.5), (35, 4.0)):     # upper fangs, hanging from the skull, apart
            t.fang(PH((x, 1.2)), PH((x + 0.4, 1.2 + ln)), 1.5)
    else:
        for x, ln in ((11, 4.0), (19, 3.0), (27, 4.5), (34, 3.0)):
            t.fang(PH((x, 1.0)), PH((x + 0.4, 1.0 + ln)), 1.3)
    # brow, eye, nostril, cheek spikes, horns
    sock = C.ell(*PH((13, -8)), 5.0, 3.4, -hd) & skull
    C.set(sock, 0, H)
    eye = C.ell(*PH((13.5, -7.6)), 3.6, 1.0 if hurt else 1.9, -hd - 0.15) & sock
    E = t.Fi
    C.flat(eye, E, 4 if glow < 0.7 else 5, glow=True); C.flat(eye & C.ell(*PH((14.5, -7.8)), 1.2, 0.8, -hd), E, 6, glow=True)
    brow = C.limb([PH((6, -13)), PH((13, -14)), PH((20, -11))], [2.4, 2.8, 1.6])
    t.blade(PH((7, -12)), PH((22, -12)), 2.6)
    C.flat(C.ell(*PH((39, -5.5)), 1.6, 1.0, -hd), E, 3, glow=True)
    for i in range(3):                                                # a ridge of short spikes along the cheek
        b_ = PH((-2 + i * 5, -1)); t.blade(b_, add(b_, rot((-4, 2.5), hd)), 1.4)
    t.blade(PH((-4, -12)), PH((-24, -21)), 3.4)                       # the horns, swept back
    t.blade(PH((-8, -6)), PH((-26, -6)), 3.0)
    # plates on the hide: a seam every so often across the back, its top edge lit
    hide_all = C.on(tailm | torso | neckm | thigh, H) & ~belly
    lx = C.xx - hx; ly = C.yy - hy; ux = lx * math.cos(a) - ly * math.sin(a); uy = lx * math.sin(a) + ly * math.cos(a)
    bnd = np.mod(ux + 3.0 * np.sin(uy * 0.11), 14.0)
    seam = hide_all & (bnd < 1.0) & ~thigh & (uy < 4)
    C.step(seam, -1, H, lo=0)
    th_d = ndimage.distance_transform_edt(thigh)
    C.step(thigh & (th_d < 2.5) & (C.body > 0.55), 1, H, hi=5)
    # the light along the top of the silhouette, and the glow of the fire on the hide over the belly
    op = C.op.copy(); top1 = op & ~shift(op, 1, 0) & ~C.glow
    C.step(top1, 1, H, hi=5); C.step(top1, 1, t.B, hi=5)
    near_fire = (shift(belly, 1, 0) | shift(belly, 2, 0)) & ~belly & C.on(np.ones_like(op), H)
    if glow > 0.6: C.flat(near_fire & ~shift(belly, -1, 0), t.Fi, 0)
    return C.image()


def draw_front(fm, C, t, view, glow, near, far, breath):
    """Coming toward you (or going away): head and chest square on, the thighs either side, the tail behind (or toward you)."""
    cx = 72; hy = 86 + breath; back = view == 'back'; H = fm['hide']
    fs = [2, 3, 4] if glow < 0.5 else [3, 4, 5]
    torso_pts = [(cx - 28, hy - 24), (cx, hy - 32), (cx + 28, hy - 24), (cx + 31, hy - 2), (cx + 22, hy + 15), (cx, hy + 19), (cx - 22, hy + 15), (cx - 31, hy - 2)]
    head_pts = [(cx - 22, hy - 50), (cx - 15, hy - 59), (cx + 15, hy - 59), (cx + 22, hy - 50), (cx + 20, hy - 40), (cx + 12, hy - 28), (cx, hy - 25), (cx - 12, hy - 28), (cx - 20, hy - 40)]
    sil = C.blob(torso_pts, 3) | C.blob(head_pts, 2) | C.ell(cx, hy - 34, 15, 12)
    for sgn in (-1, 1): sil |= C.ell(cx + sgn * 20, hy + 8, 13, 18)
    C.body_light(sil, flat=0.2, top=0.3, k=1.2)
    if not back:                                                      # the tail, behind, out to one side
        t.hide(C.limb([(cx + 8, hy + 10), (cx + 28, hy + 34), (cx + 38, G - 4)], [10, 6, 2.0]), True, mix=0.3)      # 1.0.1: low behind it, its tip on the ground past one foot
    for sgn in (-1, 1):                                               # the blades over the shoulders
        for dx, dy, sz in ((4, -34, 9), (11, -27, 8), (17, -18, 6)):
            t.blade((cx + sgn * dx, hy + dy + 5), (cx + sgn * (dx + 5), hy + dy - sz * 1.2), sz * 0.42)
    thighs = np.zeros(C.op.shape, bool)
    for sgn, lift in ((-1, near[1]), (1, far[1])):
        kx = cx + sgn * 20
        sh = C.limb([(kx + sgn * 2, hy + 18 - lift * 0.5), (kx, G - 8 - lift)], [8.5, 6.5]); ft = C.ell(kx, G - 3.5 - lift * 0.4, 9.5, 4.0)
        t.hide(sh | ft, mix=0.3)
        for c in (-1, 0, 1):
            tx = kx + c * 4.5; t.blade((tx, G - 3 - lift * 0.4), (tx + c * 0.8, G - 0.2 - lift * 0.4), 1.4)
        thighs |= C.ell(kx, hy + 8 - lift * 0.3, 13, 18)
    torso = C.blob(torso_pts, 3); t.hide(torso)
    for sgn in (-1, 1): t.hide(C.ell(cx + sgn * 20, hy + 8, 13, 18), mix=0.45)
    if back:
        tailm = C.limb([(cx, hy + 8), (cx - 3, hy + 30), (cx - 1, G - 5)], [14, 9, 2.6]); t.hide(tailm)
        for i in range(7):
            yy = hy - 28 + i * 8.5; sz = 12 - abs(i - 1) * 1.3
            t.blade((cx, yy + 4), (cx - 2, yy - sz * 1.2), sz * 0.5)
        head = C.blob([(cx - 15, hy - 47), (cx, hy - 55), (cx + 15, hy - 47), (cx + 13, hy - 36), (cx - 13, hy - 36)], 2); t.hide(head)
        for sgn in (-1, 1): t.blade((cx + sgn * 7, hy - 50), (cx + sgn * 21, hy - 61), 3.2); t.blade((cx + sgn * 11, hy - 43), (cx + sgn * 25, hy - 45), 2.6)
        armour = C.on(torso | tailm | thighs, H)
    else:
        belly = torso & C.blob([(cx - 10, hy - 30), (cx + 10, hy - 30), (cx + 14, hy + 4), (cx, hy + 15), (cx - 14, hy + 4)], 2)
        C.paint(belly, t.Sc, steps=[1, 2, 3], mix=0.6, edge=False, cast=False)
        gap = belly & (np.mod(C.yy + 2 * np.abs(C.xx - cx) * 0.25, 7.0) < 1.0) & (ndimage.distance_transform_edt(belly) > 1.8)
        C.flat(gap, t.Fi, fs[0], glow=True); C.flat(gap & (np.abs(C.xx - cx) < 7), t.Fi, fs[1], glow=True); C.flat(gap & (np.abs(C.xx - cx) < 3) & (C.yy < hy - 10), t.Fi, fs[2], glow=True)
        for sgn in (-1, 1):                                           # the short arms, claws forward
            t.hide(C.limb([(cx + sgn * 21, hy - 22), (cx + sgn * 26, hy - 10), (cx + sgn * 19, hy - 3)], [6.2, 4.6, 3.6]), mix=0.2)      # 1.0.1: arms that read
            for c in (-1, 0, 1): t.blade((cx + sgn * 19 + c * 2.4, hy - 2), (cx + sgn * 18 + c * 3.0, hy + 4), 1.2)
        neck = C.ell(cx, hy - 34, 15, 12); t.hide(neck)
        C.paint(neck & C.ell(cx, hy - 28, 8, 8), t.Sc, steps=[1, 2], mix=0.6, edge=False, cast=False)
        head = C.blob(head_pts, 2); t.hide(head)
        o = 2.0 + glow * 3.0
        mo = C.blob([(cx - 17, hy - 39), (cx - 6, hy - 36), (cx + 6, hy - 36), (cx + 17, hy - 39), (cx + 11, hy - 35 + o), (cx, hy - 33 + o), (cx - 11, hy - 35 + o)], 1) & head
        C.flat(mo, MOUTH, 0); C.flat(mo & C.ell(cx, hy - 34 + o * 0.5, 3.0, 1.0 + glow * 0.5), t.Fi, 3, glow=True)
        for i in range(7):
            tx = cx - 14 + i * 4.7; ty0 = hy - 38.5 + 2.5 * (1 - abs(tx - cx) / 17); t.fang((tx, ty0), (tx + 0.2, ty0 + 3.8 - abs(i - 3) * 0.3), 1.4)
        for i in range(4):
            tx = cx - 9 + i * 6; t.fang((tx, hy - 34 + o + 1), (tx, hy - 34 + o - 2.2), 1.2)
        C.set(head & ~mo & shift(mo, 1, 0), 4, H)
        for sgn in (-1, 1):
            C.set(C.ell(cx + sgn * 12, hy - 46, 5.0, 3.2, sgn * 0.45) & head, 0, H)
            e = C.ell(cx + sgn * 12.5, hy - 45.5, 3.6, 1.4, sgn * 0.45); C.flat(e, t.Fi, 5, glow=True); C.flat(C.ell(cx + sgn * 12, hy - 45.5, 1.0, 0.8) & e, t.Fi, 6, glow=True)
            t.blade((cx + sgn * 5, hy - 47), (cx + sgn * 19, hy - 52), 2.4)
            C.flat(C.ell(cx + sgn * 4, hy - 41.5, 1.3, 0.9), t.Fi, 3, glow=True)                           # 1.0.1: nostrils on the snout, above the mouth
            t.blade((cx + sgn * 13, hy - 56), (cx + sgn * 26, hy - 67), 3.4); t.blade((cx + sgn * 19, hy - 48), (cx + sgn * 31, hy - 52), 2.6)
        armour = C.on(torso | thighs | neck, H) & ~belly
    bnd = np.mod(C.yy + 1.5 * np.sin(C.xx * 0.22), 11.0)
    seam = armour & (bnd < 1.0) & ~C.glow & (C.body < 0.75)
    C.step(seam, -1, H, lo=0)
    op = C.op.copy(); top1 = op & ~shift(op, 1, 0) & ~C.glow
    C.step(top1, 1, H, hi=5); C.step(top1, 1, t.B, hi=5)
    return C.image()


def frames(fm):
    D = lambda **k: draw(fm, **k)
    return [D(a=0.06, glow=0.4, near=(14, 0), far=(-8, 0)),
            D(a=0.05, head=-0.04, glow=0.55, near=(14, 0), far=(-8, 0), breath=1),
            D(a=0.03, glow=0.4, near=(24, 0), far=(-16, 0), arm=0.2),                       # 2-5 the stride
            D(a=0.06, glow=0.4, near=(10, 0), far=(-2, 6), breath=-1),
            D(a=0.03, glow=0.4, near=(-12, 0), far=(22, 0), arm=-0.2),
            D(a=0.06, glow=0.4, near=(2, 6), far=(10, 0), breath=-1),
            D(hip=(60, 88), a=0.30, head=0.18, jaw=0.45, glow=0.8, near=(16, 0), far=(-10, 0), arm=0.5, tail=0.5),      # 6 rears back
            D(hip=(54, 91), a=-0.07, head=-0.17, jaw=0.78, glow=0.95, near=(24, 0), far=(-12, 0), arm=-0.4, tail=-0.4),  # 7 the bite
            D(hip=(60, 88), a=0.26, head=0.5, jaw=0.25, glow=0.2, near=(10, 0), far=(-8, 0), arm=0.8, hurt=True),       # 8 hurt
            D(hip=(60, 87), a=0.40, head=0.25, jaw=0.72, glow=1.0, near=(18, 0), far=(-10, 0), arm=0.7, tail=0.8),      # 9 reared right up
            D(hip=(54, 90), a=-0.04, head=-0.12, jaw=0.2, glow=0.6, near=(22, 0), far=(-10, 0), arm=-0.2),             # 10 coming back up
            D(view='front', glow=0.45, near=(0, 5), far=(0, 0)), D(view='front', glow=0.45, near=(0, 0), far=(0, 5)),
            D(view='back', glow=0.45, near=(0, 5), far=(0, 0)), D(view='back', glow=0.45, near=(0, 0), far=(0, 5))]


if __name__ == '__main__':
    only = [int(a) for a in sys.argv[1:] if a.isdigit()]
    forms = FORMS if not only else [FORMS[only[0]]]
    rows = [frames(fm) for fm in forms]
    sheet_preview(rows[:1], '/tmp/r3/tyr_row.png', 2, order=[0, 2, 6, 9, 7, 10, 8, 11, 13])
    if len(rows) == 5:
        ok = check('boss_volcanic', rows, S); sheet_preview(rows, '/tmp/r3/tyr_all.png', 1)
        if '--install' in sys.argv and ok: install('boss_volcanic', rows, S); print('installed boss_volcanic')
        print('ok' if ok else 'PROBLEMS')
