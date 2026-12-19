"""1.0: THE CINDER TYRANT, redrawn big (144 px frames; it was 96).

A tyrant lizard built of cooled black lava. Everything about it is heavy: a deep barrel of a chest, a short thick neck, a huge wedge of a
head, and two great drumstick thighs on legs that bend like a bird's down to broad three-toed feet; the long tail is held straight out
behind for balance. Its back and flanks are armoured in bands of basalt plate, each band's upper edge catching the light; underneath
it is still molten, a dark red belly split by seams of fire that glow brighter as it winds up. A row of black obsidian blades runs
down its spine, three horns sweep back from its skull, and the eye is a hot coal under a heavy brow.

Its mouth is drawn properly open: the dark inside of the jaws, a tongue, rows of teeth top and bottom, strings of molten drool between
them, and the fire deep in its throat that is the brightest thing on it when it bites.

Frames (the game's): 0-1 standing, breathing; 2-5 the stride; 6 rearing back, jaws opening; 9 reared right up, jaws wide, the fire at
its hottest; 7 the bite, lunging down and forward; 10 coming back up; 8 hurt, the head flung up; 11-12 coming toward you; 13-14 going."""
import math, sys
import numpy as np
from scipy import ndimage
from art100_kit import Frame, PAL, nramp, shift, install, check, preview, strip

S = 144; GROUND = S - 3; Z = 0.79

FORMS = [
    dict(name='common', hide='basalt', belly='ember', spike='obsidian', seam='fire', glow='lava', eye='petal_yellow', tooth='petal_white', tongue='magic_red', mouth='ember'),
    dict(name='Wildmark', hide='coal', belly='leaf_dark', spike='ink', seam='magic_gold', glow='gold', eye='leaf', tooth='petal_white', tongue='magic_red', mouth='bark_dark'),
    dict(name='Dusk', hide='obsidian', belly='cloth_navy', spike='adamant', seam='magic_blue', glow='magic_violet', eye='petal_yellow', tooth='petal_white', tongue='magic_violet', mouth='cloth_navy'),
    dict(name='Frost', hide='slate', belly='water', spike='mithril', seam='foam', glow='ice', eye='petal_yellow', tooth='petal_white', tongue='magic_blue', mouth='water'),
    dict(name='Gilded', hide='brass', belly='gold', spike='petal_white', seam='petal_white', glow='petal_yellow', eye='magic_red', tooth='petal_white', tongue='magic_red', mouth='bark_dark'),
]


def rot(o, a):
    ca, sa = math.cos(a), math.sin(a); return (o[0] * ca + o[1] * sa, -o[0] * sa + o[1] * ca)


def add(p, q): return (p[0] + q[0], p[1] + q[1])


def ik(a, b, l1, l2, fwd=1):
    dx, dy = b[0] - a[0], b[1] - a[1]; d = max(1e-3, math.hypot(dx, dy)); d2 = min(d, l1 + l2 - 0.5)
    ang = math.atan2(dy, dx); c = (l1 * l1 + d2 * d2 - l2 * l2) / (2 * l1 * d2); bb = math.acos(max(-1, min(1, c)))
    k = ang - bb * fwd
    return (a[0] + l1 * math.cos(k), a[1] + l1 * math.sin(k))


def fissures(F, origin, a, mask, seed=3, g=10.0, keep=0.7, width=1.1):
    """Fissures between plates: the edges of a Voronoi pattern laid in the body's own frame (so they move with it), plates of about
    the same size, only some of the edges cracked open."""
    rng = np.random.RandomState(seed)
    gx, gy = np.meshgrid(np.arange(-100, 100, g), np.arange(-80, 80, g))
    pts = np.c_[gx.ravel() + (rng.rand(gx.size) - 0.5) * g * 0.8, gy.ravel() + (rng.rand(gx.size) - 0.5) * g * 0.8]
    lx = F.xx + 0.5 - origin[0]; ly = F.yy + 0.5 - origin[1]
    ux = lx * math.cos(a) - ly * math.sin(a); uy = lx * math.sin(a) + ly * math.cos(a)
    ys, xs = np.nonzero(mask)
    if not len(ys): return mask
    d = np.sqrt((ux[ys, xs][:, None] - pts[:, 0]) ** 2 + (uy[ys, xs][:, None] - pts[:, 1]) ** 2)
    o = np.argsort(d, axis=1)[:, :2]; ds = np.take_along_axis(d, o, axis=1)
    i, j = np.minimum(o[:, 0], o[:, 1]), np.maximum(o[:, 0], o[:, 1])
    hit = ((ds[:, 1] - ds[:, 0]) < width) & (((i * 7919 + j * 104729 + seed * 31) % 100) < keep * 100)
    out = np.zeros_like(mask); out[ys[hit], xs[hit]] = True; return out


class Tyrant:
    def __init__(s, fm, F):
        s.fm, s.F = fm, F
        s.H, s.BE, s.SP = fm['hide'], fm['belly'], fm['spike']; s.nH = nramp(s.H)

    def hide(s, m, far=False, spec=0.6, lo=0, hi=None, **kw):
        hi = (s.nH - (4 if far else 3)) if hi is None else hi
        s.F.shade(m, s.H, lo, hi, amb=0.12 if far else 0.16, spec=0 if far else spec, shine=12, top=0.18, **kw)

    def blade(s, base, tip, w, glow=False):
        """An obsidian blade or horn: two facets, the one toward the light bright, the other dark, an edge of light between them."""
        F = s.F; bx, by = base; tx, ty = tip; nx, ny = -(ty - by), tx - bx; L = max(1e-3, math.hypot(nx, ny)); nx, ny = nx / L * w, ny / L * w
        left = F.poly([(bx - nx, by - ny), (bx, by), (tx, ty)]); right = F.poly([(bx, by), (bx + nx, by + ny), (tx, ty)])
        lit, dark = (left, right) if (nx + ny) > 0 else (right, left)
        nS = nramp(s.SP)
        F.paint(dark, s.SP, np.full(F.xx.shape, 0.1), 0, 1, cast=True); F.paint(lit, s.SP, np.full(F.xx.shape, 0.9), 2, nS - 2, cast=False)
        edge = F.capsule(((bx + tx) / 2, (by + ty) / 2), (tx, ty), 0.5) & (left | right)
        F.flat(edge, s.SP, nS - 1)
        return left | right


def draw(fm, view='side', hip=(66, 80), a=0.14, head=0.0, jaw=0.06, glow=0.45, near=(10, 0), far=(-8, 0), arm=0.0, tail=0.0,
         hurt=False, breath=0.0):
    F = Frame(S, Z if view == 'side' else 0.95, (72, GROUND)); T = Tyrant(fm, F)
    if view != 'side': return draw_front(fm, F, T, view, glow, near, far, breath)
    hx, hy = hip[0], hip[1] + breath
    P = lambda o, ang=a: add((hx, hy), rot(o, ang))
    nS = nramp(T.SP); nSe = nramp(fm['seam'])
    # ---- a leg: a great drumstick thigh, the shin raking back, the foot bones forward to three toes
    s_hi_near = nramp(T.H) - 2
    def leg(foot_x, lift, far_):
        top = P((2, 6)); ball = (hx + foot_x, GROUND - 3 - lift); ank = (ball[0] - 7, ball[1] - 15)
        knee = ik(top, ank, 24, 22, -1)
        sh = 0.75 if far_ else 1.0
        ang = math.atan2(knee[1] - top[1], knee[0] - top[0]) - math.pi / 2
        thigh = F.ell((top[0] + knee[0]) / 2 + 1, (top[1] + knee[1]) / 2 - 3, 13.5 * sh + 1, 19, ang)
        shin = F.limb([knee, ank], [8.5, 5.5]); meta = F.limb([ank, ball], [5.2, 4.2])
        toes = np.zeros_like(thigh); claws = np.zeros_like(thigh)
        for dx_, dy_ in ((10, 0.5), (8, -1.2), (6.5, 1.8)):
            tp = (ball[0] + dx_, GROUND - 3.0 - lift * 0.4 + dy_ * 0.3); toes |= F.limb([ball, tp], [3.6, 2.4])
            claws |= F.poly([(tp[0] - 1, tp[1] - 2.2), (tp[0] + 4.5, GROUND - 1.4 - lift * 0.4), (tp[0] - 0.5, GROUND - 1.4 - lift * 0.4)])
        spur = F.poly([(ank[0] - 1, ank[1] + 1), (ank[0] - 7, ank[1] + 6), (ank[0] + 1, ank[1] + 5)])
        T.hide(meta | toes, far_); F.paint(spur | claws, T.SP, np.full(F.xx.shape, 0.6), 1, nS - 2, cast=False)
        T.hide(shin, far_)
        if not far_: T.hide(thigh, far_, spec=0.8, hi=s_hi_near)
        return thigh, shin | meta | toes
    def arm_(far_):
        sh_ = P((40, 2)); el = add(sh_, rot((5, 10), arm * 0.6)); hd = add(el, rot((9, -2), arm))
        m = F.limb([sh_, el, hd], [5.2, 3.8, 3.0]); T.hide(m, far_)
        for c in (-1.4, 1.4):
            cb = add(hd, (1.2, c)); F.paint(F.poly([add(cb, (0, -1.1)), add(cb, (4.5, 1.6)), add(cb, (0, 1.1))]), T.SP, np.full(F.xx.shape, 0.7), 1, nS - 2, cast=False)
        return m
    fthigh, flow = leg(far[0], far[1], True)
    T.hide(fthigh, True)
    arm_(True)
    # ---- the spine's blades, behind the body (it covers their roots)
    spine = [P((-58, 4), a * 0.2), P((-46, -4), a * 0.35), P((-32, -10), a * 0.6), P((-16, -16)), P((2, -21)), P((18, -24)), P((32, -24)), P((42, -21))]
    sizes = [5, 7, 9, 11, 13, 13, 11, 9]
    for pt, sz in zip(spine, sizes):
        tip = add(pt, rot((-sz * 0.55, -sz * 1.15), a * 0.7)); base = add(pt, rot((sz * 0.12, 3), a))
        T.blade(base, tip, sz * 0.42)
    # ---- the tail, held out behind
    tp = [P((-4, -2)), P((-26, -1 - tail * 3), a * 0.7), P((-46, 3 - tail * 6), a * 0.45), P((-62, 9 - tail * 9), a * 0.25), P((-72, 14 - tail * 11), a * 0.1)]
    tailm = F.limb(tp, [17, 13, 8.5, 4.5, 1.8])
    T.hide(tailm)
    # ---- the body: a deep barrel, the chest thrust forward
    outline = [P(p) for p in ((-14, -16), (0, -21), (18, -25), (34, -24), (46, -16), (52, -4), (50, 10), (40, 19), (24, 22), (6, 19), (-10, 12), (-16, 0))]
    torso = F.smooth_poly(outline, 4)
    T.hide(torso, spec=0.8)
    # ---- the near thigh, over the body
    thigh, low = leg(near[0], near[1], False)
    # ---- the neck and the head
    nb = P((40, -16)); hd = a + head
    Hb = add(nb, rot((10, -16), a + head * 0.5))
    PH = lambda o: add(Hb, rot(o, hd))
    neck = F.limb([nb, add(nb, rot((6, -9), a + head * 0.4)), Hb], [16, 14, 12])
    T.hide(neck)
    under_poly = F.smooth_poly([P((-16, 8)), P((6, 12)), P((28, 8)), P((44, -2)), add(nb, rot((12, -6), a)), PH((14, 7)), PH((44, 40)), P((70, 50)), P((-16, 50))], 4)
    belly = (torso | neck) & under_poly
    v, _ = F.light(F.dome(belly), belly, 0.3)
    F.paint(belly, T.BE, v * (0.45 + 0.3 * glow), 0, nramp(T.BE) - 2, cast=False, line=False)
    throat = belly
    # the lower jaw, hinged at the back of the head, under the skull
    piv = PH((0, 3)); ja = hd - jaw
    J = lambda o: add(piv, rot(o, ja))
    jaw_m = F.smooth_poly([J((-7, -1)), J((10, 0)), J((36, 0.5)), J((37, 3)), J((22, 7.5)), J((6, 9.5)), J((-6, 7))], 2)
    # the inside of the mouth: dark jaws, a tongue, the fire in the throat
    if jaw > 0.1:
        inside = F.poly([PH((-2, 2)), PH((38, 2)), J((37, 0)), J((-2, 0))]) | (F.ell(*PH((2, 4)), 7, 6, -hd) & ~jaw_m)
        M = fm['mouth']; nM = nramp(M)
        F.flat(inside, M, 0)                                            # the inside of the jaws: dark
        F.flat(inside & F.ell(*J((20, -1.5)), 18, 3.4 + jaw * 4, -ja), M, 1)
        throat_fire = inside & F.ell(*PH((1, 3)), 9 + 7 * glow, 4.5 + 4 * glow, -hd)       # and the fire deep in the throat
        d0 = np.hypot(F.xx - PH((0, 3))[0], F.yy - PH((0, 3))[1]) / (10 + 7 * glow)
        F.paint(throat_fire, fm['seam'], np.clip(1.15 - d0, 0, 1) * (0.6 + 0.4 * glow), 1, nSe - 1, cast=False, line=False, glow=True, blur=0.8)
        tongue = F.ell(*J((17, -1.2)), 12, 2.4, -ja) & inside & ~throat_fire
        F.shade(tongue, fm['tongue'], 0, 2, amb=0.35, cast=False, line=False)
    T.hide(jaw_m)
    # the skull: a heavy wedge with a brow and a cheek
    skull = F.smooth_poly([PH(p) for p in ((-8, 3), (-9, -6), (-2, -12), (8, -14), (16, -13), (24, -10), (33, -7), (39, -4), (41, 0), (39, 3), (20, 3.5), (2, 4))], 2)
    T.hide(skull, spec=0.9)
    cheek = F.ell(*PH((0, 0)), 8, 7, -hd) & skull
    T.hide(cheek, spec=0.4, lo=1)
    # teeth: the upper row hanging from the skull, the lower standing on the jaw
    TT = fm['tooth']; nT = nramp(TT)
    for i in range(7):                                                # fangs: the upper row hanging from the skull, the lower on the jaw
        x = 9 + i * 4.6; ln = 3.0 + (1.6 if i in (0, 4) else 0)
        t = F.poly([PH((x - 1.25, 3.4)), PH((x + 1.25, 3.4)), PH((x + 0.2, 3.4 + ln))]); F.flat(t, TT, nT - 3); F.flat(t & ~shift(t, 0, -1), TT, nT - 2)
        if jaw > 0.1 and i < 6:
            lnl = 2.6 + (1.2 if i in (1, 4) else 0)
            t = F.poly([J((x - 1.15, 0.2)), J((x + 1.15, 0.2)), J((x - 0.2, 0.2 - lnl))]); F.flat(t, TT, nT - 3); F.flat(t & ~shift(t, 0, -1), TT, nT - 2)
    if jaw > 0.3:                                                     # strings of molten drool between the jaws
        for x, w_ in ((26.5, 0.8),):
            F.paint(F.capsule(PH((x, 4)), J((x - 1, -1)), w_) & inside,
                    fm['seam'], np.full(F.xx.shape, 0.75), 2, nSe - 2, cast=False, line=False, glow=True, blur=0)
    # the brow, the eye, the nostril, the horns
    brow = F.limb([PH((8, -12)), PH((15, -12.5)), PH((22, -9))], [2.6, 2.8, 1.8])
    F.paint(brow, T.SP, np.full(F.xx.shape, 0.7), 1, nS - 2, cast=True)
    E = fm['eye']; nE = nramp(E)
    eye = F.ell(*PH((15, -8)), 3.4, 1.0 if hurt else 2.3, -hd)
    F.flat(F.ell(*PH((15, -8)), 4.6, 3.2, -hd) & skull, T.H, 0)
    F.flat(eye, E, nE - 2, glow=True); F.flat(eye & F.ell(*PH((16, -8.4)), 1.4, 1.0), E, nE - 1, glow=True)
    if not hurt: F.flat(F.capsule(PH((15.5, -9.6)), PH((15.5, -6.4)), 0.4) & eye, 'ink', 0)
    F.flat(F.ell(*PH((37, -3.5)), 1.5, 1.0, -hd), fm['glow'], 1, glow=True)
    for base, tip, w in (((-4, -10), (-22, -20), 3.4), ((-7, -5), (-25, -5), 3.0), ((2, -13), (-10, -25), 2.6)):
        T.blade(PH(base), PH(tip), w)
    # ---- the near arm, and the near leg's lower half over everything
    arm_(False)
    # ---- the armour: bands of plate across the back and tail, each band's top edge catching the light
    hide_all = (torso | tailm | neck) & ~belly & ~F.glow & (F.mat >= 0)
    lx = F.xx + 0.5 - hx; ly = F.yy + 0.5 - hy
    ux = lx * math.cos(a) - ly * math.sin(a); uy = lx * math.sin(a) + ly * math.cos(a)
    band = np.mod(ux + 2.0 * np.sin(uy * 0.2), 13.0)
    seam = hide_all & (band < 1.0) & ~thigh
    F.darken(seam, 2)
    F.lighten(hide_all & (band >= 1.0) & (band < 2.2) & ~seam & ~thigh, 1, cap=nramp(T.H) - 2)
    sc = fissures(F, (hx, hy), a, thigh, seed=4, g=8.5, keep=0.55, width=0.9) & ~F.glow           # scales on the thigh
    F.darken(sc, 1)
    # the molten fissures of the underside, hottest at the chest and throat
    hot = F.ell(*P((40, 0)), 22, 26, -a) | F.ell(*add(nb, rot((10, -8), a)), 14, 14)
    fis = fissures(F, (hx, hy), a, belly, seed=9, g=9.0, keep=0.8, width=1.15)
    heat = np.where(hot, 0.55 + 0.45 * glow, 0.25 + 0.4 * glow)
    F.paint(fis, fm['seam'], heat, 1, nSe - 2, cast=False, line=False, glow=True, blur=0)
    halo = (shift(fis, 1, 0) | shift(fis, -1, 0) | shift(fis, 0, 1) | shift(fis, 0, -1)) & belly & ~fis
    F.lighten(halo & hot, 1)
    rim = (shift(belly, 1, 0) | shift(belly, 2, 0)) & ~belly & hide_all
    if glow > 0.35: F.flat(rim & ~shift(belly, -1, 0), fm['glow'], 0 if glow < 0.8 else 1)       # the hide just above the fire takes its colour
    F.rim(2)
    return F.image()


def draw_front(fm, F, T, view, glow, near, far, breath):
    """Coming toward you (or going away): the chest and the head square on, the great thighs either side, the tail behind (or toward
    you), the blades of its spine standing up over its shoulders."""
    cx = 72; hy = 82 + breath; back = view == 'back'; nS = nramp(T.SP); nSe = nramp(fm['seam'])
    for sgn in (-1, 1):                                                # the spine's blades over the shoulders
        for dx, dy, sz in ((5, -34, 9), (12, -26, 8), (17, -16, 6)):
            T.blade((cx + sgn * dx, hy + dy + 4), (cx + sgn * (dx + 4), hy + dy - sz * 1.3), sz * 0.45)
    if not back:
        T.hide(F.limb([(cx + 6, hy + 2), (cx + 30, hy + 18), (cx + 44, hy + 40)], [13, 8, 2.5]), True)
    thighs = np.zeros(F.xx.shape, bool); lows = np.zeros(F.xx.shape, bool)
    for sgn, lift in ((-1, near[1]), (1, far[1])):
        kx = cx + sgn * 22
        th = F.ell(kx, hy + 6 - lift * 0.3, 13, 18)
        sh = F.limb([(kx + sgn * 3, hy + 16 - lift * 0.5), (kx, GROUND - 8 - lift)], [8, 6])
        ft = F.ell(kx, GROUND - 4.6 - lift * 0.4, 8.5, 3.8)
        T.hide(sh | ft)
        for c in (-1, 0, 1):
            tx = kx + c * 4.5
            F.paint(F.poly([(tx - 1.3, GROUND - 3 - lift * 0.4), (tx + 1.3, GROUND - 3 - lift * 0.4), (tx + c * 0.8, GROUND - 1.4 - lift * 0.4)]), T.SP, np.full(F.xx.shape, 0.7), 1, nS - 2, cast=False)
        thighs |= th; lows |= sh | ft
    torso = F.smooth_poly([(cx - 26, hy - 30), (cx, hy - 38), (cx + 26, hy - 30), (cx + 30, hy - 6), (cx + 22, hy + 14), (cx, hy + 18), (cx - 22, hy + 14), (cx - 30, hy - 6)], 4)
    T.hide(torso, spec=0.8)
    for sgn in (-1, 1): T.hide(F.ell(cx + sgn * 22, hy + 6, 13, 18), spec=0.7)
    if back:
        tailm = F.limb([(cx, hy + 6), (cx - 4, hy + 28), (cx - 1, GROUND - 5)], [15, 10, 3.0]); T.hide(tailm, spec=0.6)
        for i in range(6):
            yy = hy - 30 + i * 9; sz = 9 - abs(i - 1) * 1.2
            T.blade((cx, yy + 4), (cx, yy - sz * 1.1), sz * 0.5)
        head = F.smooth_poly([(cx - 15, hy - 46), (cx, hy - 54), (cx + 15, hy - 46), (cx + 13, hy - 36), (cx - 13, hy - 36)], 4); T.hide(head, spec=0.6)
        for sgn in (-1, 1):
            T.blade((cx + sgn * 7, hy - 50), (cx + sgn * 20, hy - 62), 3.2); T.blade((cx + sgn * 11, hy - 44), (cx + sgn * 25, hy - 47), 2.8)
        armour = torso | tailm | thighs
    else:
        belly = torso & F.smooth_poly([(cx - 10, hy - 30), (cx + 10, hy - 30), (cx + 14, hy + 4), (cx, hy + 15), (cx - 14, hy + 4)], 4)
        v, _ = F.light(F.dome(belly), belly, 0.3); F.paint(belly, T.BE, v * (0.45 + 0.3 * glow), 0, nramp(T.BE) - 2, cast=False, line=False)
        lseam = fissures(F, (cx, hy), 0.0, belly, seed=9, g=9.0, keep=0.8, width=1.15)
        F.paint(lseam, fm['seam'], np.full(F.xx.shape, 0.45 + 0.5 * glow), 1, nSe - 2, cast=False, line=False, glow=True, blur=0)
        for sgn in (-1, 1):                                            # the short arms, claws forward
            T.hide(F.limb([(cx + sgn * 21, hy - 24), (cx + sgn * 26, hy - 12), (cx + sgn * 19, hy - 7)], [5.5, 4, 3]))
        neck = F.ell(cx, hy - 36, 16, 12); T.hide(neck)
        head = F.smooth_poly([(cx - 21, hy - 47), (cx - 10, hy - 59), (cx + 10, hy - 59), (cx + 21, hy - 47), (cx + 18, hy - 36), (cx, hy - 31), (cx - 18, hy - 36)], 4)
        T.hide(head, spec=0.9)
        M = fm['mouth']; mo = F.ell(cx, hy - 37, 13, 3.2 + glow * 1.5) & head
        F.flat(mo, M, 0); F.paint(mo & F.ell(cx, hy - 38, 5, 1.4 + glow), fm['seam'], np.full(F.xx.shape, 0.5 + 0.5 * glow), 1, nSe - 1, cast=False, line=False, glow=True, blur=0)
        TT = fm['tooth']; nT = nramp(TT)
        for i in range(9):
            tx = cx - 12 + i * 3
            F.flat(F.poly([(tx - 1.1, hy - 40.5), (tx + 1.1, hy - 40.5), (tx, hy - 37.8)]), TT, nT - 3)
        E = fm['eye']; nE = nramp(E)
        for sgn in (-1, 1):
            F.paint(F.limb([(cx + sgn * 3, hy - 53), (cx + sgn * 14, hy - 50)], [2.6, 2.0]), T.SP, np.full(F.xx.shape, 0.7), 1, nS - 2)
            F.flat(F.ell(cx + sgn * 9, hy - 48, 3.6, 2.6), T.H, 0)
            e = F.ell(cx + sgn * 9, hy - 48, 2.6, 1.8); F.flat(e, E, nE - 2, glow=True); F.flat(F.ell(cx + sgn * 9, hy - 48.4, 1.0, 0.8), E, nE - 1, glow=True)
            T.blade((cx + sgn * 11, hy - 54), (cx + sgn * 25, hy - 66), 3.2); T.blade((cx + sgn * 15, hy - 48), (cx + sgn * 29, hy - 50), 2.8)
        armour = (torso | thighs | neck) & ~belly
    band = np.mod(F.yy + 1.5 * np.sin(F.xx * 0.25), 10.0)
    seam = armour & (band < 1.0) & ~F.glow
    F.darken(seam, 2); F.lighten(armour & (band >= 1.0) & (band < 2.0) & ~seam & ~F.glow, 1, cap=nramp(T.H) - 2)
    F.rim(2)
    return F.image()


def frames(fm):
    D = lambda **k: draw(fm, **k)
    return [D(a=0.14, glow=0.45, near=(14, 0), far=(-8, 0)),
            D(a=0.12, head=-0.04, glow=0.6, near=(14, 0), far=(-8, 0), breath=1),
            D(a=0.10, glow=0.45, near=(24, 0), far=(-16, 0), arm=0.2),                     # 2-5 the stride
            D(a=0.13, glow=0.45, near=(10, 0), far=(-2, 6), breath=-1),
            D(a=0.10, glow=0.45, near=(-12, 0), far=(22, 0), arm=-0.2),
            D(a=0.13, glow=0.45, near=(2, 6), far=(10, 0), breath=-1),
            D(hip=(62, 80), a=0.40, head=0.14, jaw=0.42, glow=0.85, near=(16, 0), far=(-10, 0), arm=0.5, tail=0.5),     # 6 rears back
            D(hip=(64, 84), a=-0.12, head=-0.42, jaw=0.6, glow=0.95, near=(26, 0), far=(-12, 0), arm=-0.4, tail=-0.4),   # 7 the bite
            D(hip=(64, 80), a=0.32, head=0.5, jaw=0.28, glow=0.2, near=(10, 0), far=(-8, 0), arm=0.8, hurt=True),        # 8 hurt
            D(hip=(61, 79), a=0.52, head=0.22, jaw=0.72, glow=1.0, near=(18, 0), far=(-10, 0), arm=0.7, tail=0.8),       # 9 reared right up
            D(hip=(67, 82), a=0.02, head=-0.18, jaw=0.18, glow=0.7, near=(22, 0), far=(-10, 0), arm=-0.2),              # 10 coming back up
            D(view='front', glow=0.5, near=(0, 5), far=(0, 0)), D(view='front', glow=0.5, near=(0, 0), far=(0, 5)),
            D(view='back', glow=0.5, near=(0, 5), far=(0, 0)), D(view='back', glow=0.5, near=(0, 0), far=(0, 5))]


if __name__ == '__main__':
    only = [a for a in sys.argv[1:] if a.isdigit()]
    forms = FORMS if not only else [FORMS[int(only[0])]]
    rows = [frames(fm) for fm in forms]
    strip('/tmp/vo_row.png', rows[0], 2)
    if len(rows) == 5:
        ok = check('boss_volcanic', rows, S); preview(rows, '/tmp/b100_volcanic.png', 1)
        if '--install' in sys.argv and ok: install('boss_volcanic', rows, S); print('installed boss_volcanic')
        print('ok' if ok else 'PROBLEMS')
