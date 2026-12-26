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
from art281_kit import step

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


def flame(C, Fi, at, ang, ln, seed, w=6.0):
    """Fire out of its mouth: a stream that widens, breaks into tongues and ends in sparks."""
    rng = np.random.RandomState(seed); u = (math.cos(ang), -math.sin(ang)); n = (u[1], -u[0]); Q = lambda d, k: (at[0] + u[0] * d + n[0] * k, at[1] + u[1] * d + n[1] * k)
    for lv, f, q in ((2, 1.0, 1.25), (3, .84, .95), (4, .66, .66), (6, .42, .36)):
        m = np.zeros(C.xx.shape, bool)
        for i in range(5):
            k = (i - 2) / 2.0; l_ = ln * f * (1 - .24 * abs(k)) * (.82 + rng.rand() * .3); m |= C.limb([Q(0, 0), Q(l_ * .4, k * w * .55 * q), Q(l_ * .75, k * w * 1.0 * q + math.sin(seed + i) * 1.5), Q(l_, k * w * 1.25 * q + math.sin(seed * 1.7 + i) * 3)], [2.0 * q, w * .52 * q, w * .40 * q, .6])
        C.flat(m, Fi, lv, glow=True)
    for i in range(4): d = ln * (1.02 + rng.rand() * .25); C.flat(C.ell(*Q(d, (rng.rand() - .5) * w * 3.2), 1.2, 1.0), Fi, 3 + i % 3, glow=True)
def smoke(C, at, k, seed):
    SM = R(['ink:0', 'coal:1', 'coal:2', 'coal:3', 'coal:4', 'neutral:3'])
    for i in range(3): x = at[0] + (i - 1) * 3 + math.sin(seed + i * 2) * 3; y = at[1] - 4 - i * 5 * k; C.flat(C.ell(x, y, 2.6 + i * 1.1, 2.2 + i) & ~C.op.copy(), SM, 3 + (i % 2))


def draw(fm, view='side', hip=(58, 88), a=0.06, head=0.0, jaw=0.05, glow=0.4, near=(12, 0), far=(-10, 0), arm=0.0, tail=0.0,
         hurt=False, breath=0.0, gait=None, run=None, nk=None, st=0.0, reach=0.0, puff=0.0, fire=0, fume=0, wag=0.0, dead=False, sway=0.0, hdn=0.0, dust=0, arms=0.0):
    """1.18.0. gait: how far through a stride, run: through a running one's. nk: how its neck lies, if not as its head does. st: its neck stretched out. reach: its
    arms thrown out. puff: its chest swelled. fire: breathing it (each number another flicker), fume: smoke from its nostrils. near, far: (how far ahead of the
    hip a foot is, how high, how far it hangs)."""
    C = Canvas(S); t = T(fm, C, glow)
    if view != 'side': return draw_front(fm, C, t, view, glow, near, far, breath, gait=gait, run=run, jaw=jaw, sway=sway, hdn=hdn, hurt=hurt, fire=fire, arms=arms, hip=hip, dust=dust, fume=fume)
    hx, hy = hip[0], hip[1] + breath
    if gait is not None:
        w_ = gait * 6.283; hy += -1.2 + 1.8 * math.cos(w_ * 2 + .5); a += .025 * math.sin(w_ * 2 + 1.2); head += .05 * math.sin(w_ * 2 - .4); wag += 2.6 * math.sin(w_ - .6); arm += .18 * math.sin(w_ * 2); hx += 1.0 * math.cos(w_ * 2)
        for k in (0, 1):
            d, h = step(gait + .5 * k, 17.0, .60, 9.5); q = (2.0 + d, h, h / 9.5 * .8)
            if k == 0: near = q
            else: far = q
    if run is not None:
        w_ = run * 6.283; hy += 4.0 - 4.2 * math.cos(w_ * 2 - .9); a += -.10 + .05 * math.sin(w_ * 2 + .3); head += -.10 + .07 * math.sin(w_ * 2 - 1.0); wag += 5.0 * math.sin(w_ * 2 - .8); tail += .5; arm += -.5 + .3 * math.sin(w_ * 2); st += .5
        for k in (0, 1):
            d, h = step(run + .5 * k, 25.0, .36, 19.0); q = (3.0 + d, h, h / 19.0)
            if k == 0: near = q
            else: far = q
    P = lambda o, ang=a: add((hx, hy), rot(o, ang))
    H = fm['hide']
    # ---- the whole silhouette, for the body's light
    nb = P((31, -14)); hd = a + head
    na = a + (nk if nk is not None else head * 0.5); nu = a + (nk * .6 if nk is not None else head * 0.3)
    Hb = add(nb, rot((10 + st * 9, -24 - st * 2), na))
    PH = lambda o: add(Hb, rot(o, hd))
    torso_pts = [P(p) for p in ((-18, -12), (-4, -21), (14, -23), (30, -19 - puff * 2), (40 + puff * 5, -8), (41 + puff * 7, 6 + puff * 2), (32 + puff * 4, 16 + puff * 4), (14, 21 + puff * 2), (-4, 17), (-16, 8))]
    tail_pts = [P((-8, -4)), P((-24, -5 - tail * 2 + wag * .15), a * 0.7), P((-36, -3 - tail * 5 + wag * .5), a * 0.5), P((-47, 1 - tail * 8 + wag * 1.0), a * 0.3), P((-57, 4 - tail * 10 + wag * 1.7), a * 0.2)]      # 1.18.0: longer, and it sways
    if C.xx.shape[0] == S: tail_pts = [(max(3.5, q[0]), q[1]) for q in tail_pts]
    tail_rs = [15, 11, 7, 4, 1.6]
    neck_pts = [P((26, -6)), nb, add(nb, rot((6 + st * 5, -13 - st), nu)), Hb]; neck_rs = [15, 13, 11.5, 10]
    skull_pts = [(x * 1.12, y * 1.12) for x, y in [(-9, 2), (-10, -8), (-4, -14), (6, -16), (16, -16), (22, -13), (30, -10), (36, -7), (38, -3), (37, 1), (20, 2), (4, 3)]]
    piv = PH((-2, 1)); ja = hd - jaw
    J = lambda o: add(piv, rot(o, ja))
    jaw_pts = [(x * 1.12, y * 1.12) for x, y in [(-6, -2), (8, -1), (34, 0), (35, 2.5), (24, 5), (6, 8), (-6, 6)]]
    sil = C.blob(torso_pts, 3) | C.limb(tail_pts, tail_rs) | C.limb(neck_pts, neck_rs) | C.blob([PH(p) for p in skull_pts], 2) | C.blob([J(p) for p in jaw_pts], 2)
    C.body_light(sil, flat=0.2, top=0.3, k=1.2)

    # ---- legs
    def leg(foot_x, lift, far_, fd=0.0):
        top = P((2, 4)); ball = (hx + foot_x, G - 3 - lift); ank = add(ball, rot((-6, -13), -fd * .75))
        knee = ik(top, ank, 25, 21, -1)
        ang = math.atan2(knee[1] - top[1], knee[0] - top[0]) - math.pi / 2
        thigh = C.ell((top[0] + knee[0]) / 2 + 1, (top[1] + knee[1]) / 2 - 2, 14 if not far_ else 12, 19, ang)
        shin = C.limb([knee, ank], [9.0, 5.8]); meta = C.limb([ank, ball], [5.4, 4.4])
        toes = np.zeros_like(thigh); claws = []
        for dx_, dy_ in ((9, 0.6), (7, -0.8), (5, 1.6)):
            tp = (ball[0] + dx_, G - 3.2 - lift * 0.4 + dy_ * 0.3) if not fd else add(ball, rot((dx_, dy_ * .8), -fd * 1.1)); toes |= C.limb([ball, tp], [3.4, 2.3]); claws.append(tp)
        t.hide(meta | toes | shin, far_, mix=0.3)
        for tp in claws:
            t.blade((tp[0] - 1, tp[1] - 0.5), (tp[0] + 4.5, G - 1.2 - lift * 0.4) if not fd else add(tp, rot((5, 1.6), -fd * 1.1)), 1.4, far_)
        t.blade((ank[0] - 0.5, ank[1] + 2), (ank[0] - 7, ank[1] + 5), 1.8, far_)
        return thigh, knee, top

    fthigh, _, _ = leg(far[0], far[1], True, far[2] if len(far) > 2 else 0.0)
    t.hide(fthigh, True, mix=0.3)
    # far arm
    def arm_(far_):
        rk = 1 + reach * .75; ar_ = arm * (1.0 if not far_ else .8); sh_ = P((36 + puff * 3, 4)); el = add(sh_, rot((4 * rk, 9 * rk), ar_ * 0.6)); hd_ = add(el, rot((8 * rk, -1), ar_))
        m = C.limb([sh_, el, hd_], [4.6 + reach, 3.4 + reach, 2.6 + reach * .8]); t.hide(m, far_, mix=0.2)
        for c in ((-1.2, 1.4) if not reach else (-3.0, 0.0, 3.0)): t.blade(add(hd_, rot((0.5, c), ar_)), add(hd_, rot((4.5 + reach * 5, c * 1.4 + (2.0 if not reach else 1.0)), ar_)), 1.0 + reach * .6, far_)
        return m
    arm_(True)
    # ---- the spine's blades (the body covers their roots)
    spine = [(-38, -2, 0.35, 4), (-31, -6, 0.5, 6), (-26, -10, 0.6, 8), (-12, -17, 0.8, 10), (2, -21, 1, 12), (16, -22, 1, 13), (28, -19, 1, 11)]
    for u, v, k, sz in spine:
        pt = P((u, v - tail * (2 if u < -20 else 0) + (wag * .3 if u < -28 else 0)), a * k)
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
    thigh, knee, ttop = leg(near[0], near[1], False, near[2] if len(near) > 2 else 0.0)
    t.hide(thigh, mix=0.45)
    # ---- the belly and throat: scutes with fire between them
    under = C.blob([P((-16, 6)), P((4, 10)), P((26, 4)), P((38, -6)), add(nb, rot((8, -4), a + (nk or 0) * .5)), add(Hb, rot((4, 6), hd)), add(Hb, rot((30, 40), hd)), P((70, 60)), P((-16, 60))], 3)
    belly = (torso | neckm) & under & ~thigh
    sc_u = C.xx * math.cos(a) - C.yy * math.sin(a)                    # across the scutes
    C.paint(belly, t.Sc, steps=[1, 2, 3], mix=0.6, edge=False, cast=False)
    gap = belly & (np.mod(sc_u + 0.0, 6.5) < 1.2) & (ndimage.distance_transform_edt(belly) > 1.2)
    fs = [2, 3, 4] if glow < 0.5 else [3, 4, 5] if glow < 0.85 else [4, 5, 6]
    hot = C.ell(*P((38, 2)), 18, 24, -a)
    if not dead: C.flat(gap, t.Fi, fs[1], glow=True); C.flat(gap & hot, t.Fi, fs[2], glow=True); C.flat(gap & ~hot & (C.body < 0.35), t.Fi, fs[0], glow=True)
    if puff > .3: wide_ = belly & (np.mod(sc_u + 1.0, 6.5) < 1.6 + puff * 1.5) & (hot | (puff > 1.2)); C.flat(wide_, t.Fi, 3, glow=True); C.flat(wide_ & hot & (np.mod(sc_u + 1.0, 6.5) < 1.0 + puff * .8), t.Fi, 4, glow=True); C.flat(gap & hot, t.Fi, 5, glow=True)      # the fire in its chest, showing through
    top_of_belly = belly & ~shift(belly, 1, 0)
    C.set(top_of_belly & ~C.glow, 0, t.Sc)
    # fire cracks over the thigh, few and bold
    for (u0, v0, u1, v1) in ((-2, 2, 5, 9), (5, 9, 3, 15), (5, 9, 11, 12), (-6, 12, -1, 17)):
        base_ = add(ttop, (0, 10)); cr = C.cap(add(base_, (u0, v0)), add(base_, (u1, v1)), 0.55) & thigh
        if not dead: C.flat(cr, t.Fi, fs[0] + 1, glow=True)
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
    if not dead: C.flat(eye, E, 4 if glow < 0.7 else 5, glow=True); C.flat(eye & C.ell(*PH((14.5, -7.8)), 1.2, 0.8, -hd), E, 6, glow=True)
    brow = C.limb([PH((6, -13)), PH((13, -14)), PH((20, -11))], [2.4, 2.8, 1.6])
    t.blade(PH((7, -12)), PH((22, -12)), 2.6)
    C.flat(C.ell(*PH((39, -5.5)), 1.6, 1.0, -hd), E if not dead else MOUTH, 3 if not dead else 0, glow=not dead)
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
    if glow > 0.6 and not dead: C.flat(near_fire & ~shift(belly, -1, 0), t.Fi, 0)
    if fire: flame(C, t.Fi, lerp_(PH((20, 3)), J((26, 0)), .5), hd - jaw * .5, 30 + 7 * (fire % 2), fire, 5.0 + jaw * 3)
    if fume: smoke(C, PH((40, -7)), 1.0, fume)
    if dust:
        E_ = R(['ink:0', 'basalt:1', 'basalt:2', 'basalt:3', 'basalt:4', 'basalt:5']); bx_ = hx + near[0]
        for i, dx in enumerate((-15, -9, 8, 15, 20)): h = 5 + (i * 3 + dust) % 5; C.flat(C.ell(bx_ + dx, G - 3 - h * .4, 5 - i % 2, 2.4 + h * .3) & (C.yy < G) & ~C.op.copy(), E_, 3 + i % 2); C.flat(C.ell(bx_ + dx * 1.25, G - 9 - h * 1.4, 1.3, 1.1) & ~C.op.copy(), t.Fi, 3 + i % 2, glow=True)
    C.op &= C.yy < G + 1
    return C.image()


def lerp_(p, q, k): return (p[0] + (q[0] - p[0]) * k, p[1] + (q[1] - p[1]) * k)


def draw_front(fm, C, t, view, glow, near, far, breath, gait=None, run=None, jaw=0.05, sway=0.0, hdn=0.0, hurt=False, fire=0, arms=0.0, hip=None, dust=0, fume=0):
    """Coming toward you (or going away): head and chest square on, the thighs either side, the tail behind (or toward you). hdn: its head lowered at you (below 0:
    thrown up), arms: its claws raised."""
    cx = 72 + sway * 4; hy = 86 + breath + (hip[1] - 88 if hip else 0); back = view == 'back'; H = fm['hide']; tsw = 0.0; O = near, far
    if gait is not None or run is not None:
        w_ = (gait if run is None else run) * 6.283; A_ = (.60, 9.5) if run is None else (.36, 19.0); hy += (-1.0 + 1.6 * math.cos(w_ * 2 + .5)) if run is None else (3 - 4 * math.cos(w_ * 2 - .9)); cx += 2.6 * math.sin(w_ + 1.0); tsw = 7 * math.sin(w_ - .4); near = (0, step(w_ / 6.283, 9, *A_)[1]); far = (0, step(w_ / 6.283 + .5, 9, *A_)[1])
        if run is not None: hdn = max(hdn, .5)
    fs = [2, 3, 4] if glow < 0.5 else [3, 4, 5]
    torso_pts = [(cx - 28, hy - 24), (cx, hy - 32), (cx + 28, hy - 24), (cx + 31, hy - 2), (cx + 22, hy + 15), (cx, hy + 19), (cx - 22, hy + 15), (cx - 31, hy - 2)]
    by_ = hy; hh = hy + hdn * 17; hq = cx + sway * 3; head_pts = [(hq - 22, hh - 50), (hq - 15, hh - 59), (hq + 15, hh - 59), (hq + 22, hh - 50), (hq + 20, hh - 40), (hq + 12, hh - 28), (hq, hh - 25), (hq - 12, hh - 28), (hq - 20, hh - 40)]
    sil = C.blob(torso_pts, 3) | C.blob(head_pts, 2) | C.ell(cx, hy - 34, 15, 12)
    for sgn in (-1, 1): sil |= C.ell(cx + sgn * 20, hy + 8, 13, 18)
    C.body_light(sil, flat=0.2, top=0.3, k=1.2)
    if not back:                                                      # the tail, behind, out to one side
        t.hide(C.limb([(cx + 8, hy + 10), (cx + 28 + tsw * .5, hy + 34), (cx + 38 + tsw, min(G - 4, hy + 51))], [10, 6, 2.0]), True, mix=0.3)      # 1.0.1: low behind it, its tip on the ground past one foot
    for sgn in (-1, 1):                                               # the blades over the shoulders
        for dx, dy, sz in ((4, -34, 9), (11, -27, 8), (17, -18, 6)):
            t.blade((cx + sgn * dx, hy + dy + 5), (cx + sgn * (dx + 5), hy + dy - sz * 1.2), sz * 0.42)
    thighs = np.zeros(C.op.shape, bool)
    for sgn, lift in ((-1, near[1]), (1, far[1])):
        kx = 72 + (cx - 72) * .4 + sgn * 20; lf = lift * .8
        sh = C.limb([(cx + sgn * 22, min(G - 14, hy + 18) - lift * 0.5), (kx, G - 8 - lift)], [8.5, 6.5]); ft = C.ell(kx, G - 3.5 - lf, 9.5, 4.0 + min(2.5, lift * .16))
        t.hide(sh | ft, mix=0.3)
        for c in (-1, 0, 1):
            tx = kx + c * 4.5; t.blade((tx, G - 3 - lf), (tx + c * 0.8, G - 0.2 - lf + min(3, lift * .2)), 1.4)
        thighs |= C.ell(cx + sgn * 20, hy + 8 - lift * 0.3, 13, 18)
    torso = C.blob(torso_pts, 3); t.hide(torso)
    for sgn in (-1, 1): t.hide(C.ell(cx + sgn * 20, hy + 8, 13, 18), mix=0.45)
    if back:
        tailm = C.limb([(cx, hy + 8), (cx - 3 + tsw * .6, min(G - 14, hy + 30)), (cx - 1 + tsw * 1.7, G - 5 - (10 if run is not None else 0))], [14, 9, 2.6]); t.hide(tailm)
        for i in range(7):
            yy = hy - 28 + i * 8.5; sz = 12 - abs(i - 1) * 1.3
            t.blade((cx, yy + 4), (cx - 2, yy - sz * 1.2), sz * 0.5)
        head = C.blob([(hq - 15, hh - 47), (hq, hh - 55), (hq + 15, hh - 47), (hq + 13, hh - 36), (hq - 13, hh - 36)], 2); t.hide(head)
        for sgn in (-1, 1): t.blade((hq + sgn * 7, hh - 50), (hq + sgn * 21, hh - 61), 3.2); t.blade((hq + sgn * 11, hh - 43), (hq + sgn * 25, hh - 45), 2.6)
        armour = C.on(torso | tailm | thighs, H)
    else:
        belly = torso & C.blob([(cx - 10, hy - 30), (cx + 10, hy - 30), (cx + 14, hy + 4), (cx, hy + 15), (cx - 14, hy + 4)], 2)
        C.paint(belly, t.Sc, steps=[1, 2, 3], mix=0.6, edge=False, cast=False)
        gap = belly & (np.mod(C.yy + 2 * np.abs(C.xx - cx) * 0.25, 7.0) < 1.0) & (ndimage.distance_transform_edt(belly) > 1.8)
        C.flat(gap, t.Fi, fs[0], glow=True); C.flat(gap & (np.abs(C.xx - cx) < 7), t.Fi, fs[1], glow=True); C.flat(gap & (np.abs(C.xx - cx) < 3) & (C.yy < hy - 10), t.Fi, fs[2], glow=True)
        for sgn in (-1, 1):                                           # the short arms, claws forward
            hx_ = cx + sgn * (19 + arms * 15); hy_ = hy - 3 - arms * 25; t.hide(C.limb([(cx + sgn * 21, hy - 22), (cx + sgn * (26 + arms * 6), hy - 10 - arms * 4), (hx_, hy_)], [6.2, 4.6, 3.6]), mix=0.2)      # 1.0.1: arms that read
            for c in (-1, 0, 1): t.blade((hx_ + c * 2.4, hy_ + 1 - arms * 2), (hx_ - sgn * (1 - arms * 2) + c * (3.0 + abs(arms) * 1.5), hy_ + 7 - arms * 12), 1.2 + abs(arms) * .5)
        neck = C.limb([(cx, hy - 28), (hq, hh - 34)], [14.5, 13]); t.hide(neck)
        C.paint(neck & C.ell(cx, hy - 28, 8, 8), t.Sc, steps=[1, 2], mix=0.6, edge=False, cast=False)
        jw_ = max(0.0, jaw - .12) * 26
        if jw_ > 2:                                                   # its lower jaw, dropped, and the dark of its throat with the fire far down in it
            lj = C.blob([(hq - 16, hh - 37), (hq + 16, hh - 37), (hq + 13, hh - 29 + jw_), (hq + 6, hh - 24 + jw_), (hq - 6, hh - 24 + jw_), (hq - 13, hh - 29 + jw_)], 1); t.hide(lj, mix=.4)
            C.flat(C.blob([(hq - 14, hh - 36), (hq + 14, hh - 36), (hq + 10, hh - 31 + jw_), (hq, hh - 28 + jw_), (hq - 10, hh - 31 + jw_)], 1), MOUTH, 0); C.flat(C.ell(hq, hh - 33 + jw_ * .45, 5 + glow * 2, 2 + jw_ * .25), MOUTH, 2); C.flat(C.ell(hq, hh - 33 + jw_ * .45, 2.4 + glow * 2, 1.2 + jw_ * .16 * glow), t.Fi, 3 + int(glow > .7), glow=True)
            for i in range(5): tx = hq - 9 + i * 4.5; t.fang((tx, hh - 29 + jw_ - abs(i - 2) * .8), (tx, hh - 34 + jw_ - abs(i - 2) * .8), 1.3)
        head = C.blob(head_pts[:5] + [(hq + 13, hh - 34), (hq, hh - 31), (hq - 13, hh - 34)] + head_pts[8:] if jw_ > 2 else head_pts, 2); t.hide(head)
        o = 2.0 + glow * 3.0 if jw_ <= 2 else 1.0
        mo = C.blob([(hq - 17, hh - 39), (hq - 6, hh - 36), (hq + 6, hh - 36), (hq + 17, hh - 39), (hq + 11, hh - 35 + o), (hq, hh - 33 + o), (hq - 11, hh - 35 + o)], 1) & head
        C.flat(mo, MOUTH, 0); C.flat(mo & C.ell(hq, hh - 34 + o * 0.5, 3.0, 1.0 + glow * 0.5), t.Fi, 3, glow=True)
        for i in range(7):
            tx = hq - 14 + i * 4.7; ty0 = hh - 38.5 + 2.5 * (1 - abs(tx - hq) / 17); t.fang((tx, ty0), (tx + 0.2, ty0 + 3.8 - abs(i - 3) * 0.3), 1.4)
        for i in range(4 if jw_ <= 2 else 0):
            tx = hq - 9 + i * 6; t.fang((tx, hh - 34 + o + 1), (tx, hh - 34 + o - 2.2), 1.2)
        C.set(head & ~mo & shift(mo, 1, 0), 4, H)
        for sgn in (-1, 1):
            C.set(C.ell(hq + sgn * 12, hh - 46, 5.0, 3.2, sgn * 0.45) & head, 0, H)
            e = C.ell(hq + sgn * 12.5, hh - 45.5, 3.6, .8 if hurt else 1.4 + max(0, glow - .7), sgn * 0.45); C.flat(e, t.Fi, 5, glow=True); C.flat(C.ell(hq + sgn * 12, hh - 45.5, 1.0, 0.8) & e, t.Fi, 6, glow=True)
            t.blade((hq + sgn * 5, hh - 47), (hq + sgn * 19, hh - 52), 2.4)
            C.flat(C.ell(hq + sgn * 4, hh - 41.5, 1.3, 0.9), t.Fi, 3, glow=True)                           # 1.0.1: nostrils on the snout, above the mouth
            t.blade((hq + sgn * 13, hh - 56), (hq + sgn * 26, hh - 67), 3.4); t.blade((hq + sgn * 19, hh - 48), (hq + sgn * 31, hh - 52), 2.6)
        armour = C.on(torso | thighs | neck, H) & ~belly
    bnd = np.mod(C.yy + 1.5 * np.sin(C.xx * 0.22), 11.0)
    seam = armour & (bnd < 1.0) & ~C.glow & (C.body < 0.75)
    C.step(seam, -1, H, lo=0)
    op = C.op.copy(); top1 = op & ~shift(op, 1, 0) & ~C.glow
    C.step(top1, 1, H, hi=5); C.step(top1, 1, t.B, hi=5)
    if fire and not back: flame(C, t.Fi, (hq, hh - 30), -1.57, 30 + 6 * (fire % 2), fire, 10.0)
    if fume and not back: smoke(C, (hq - 6, hh - 44), .8, fume); smoke(C, (hq + 6, hh - 44), .8, fume + 3)
    if dust:
        E_ = R(['ink:0', 'basalt:1', 'basalt:2', 'basalt:3', 'basalt:4', 'basalt:5'])
        for sg in (-1, 1):
            for i, dx in enumerate((34, 42, 49)): C.flat(C.ell(72 + sg * dx, G - 4 - (i + dust) % 3, 5 - i, 3.4 - i * .6) & (C.yy < G) & ~C.op.copy(), E_, 3 + i % 2)
    C.op &= C.yy < G + 1
    return C.image()


def frames(fm):
    """Its own sheet: twenty-five pictures, as every creature's (Creature.STEPS)."""
    D = lambda **k: draw(fm, **k); side = [D(a=0.045, gait=i / 8.0) for i in range(8)]; fr = [D(view=v, glow=0.45, gait=i / 4.0) for v in ('front', 'back') for i in range(4)]
    return [D(a=0.06, near=(14, 0), far=(-8, 0)), D(a=0.05, head=-0.04, glow=0.55, near=(14, 0), far=(-8, 0), breath=1, wag=1.5), side[0], side[2], side[4], side[6],
            D(hip=(60, 88), a=0.30, head=0.18, jaw=0.45, glow=0.8, near=(16, 0), far=(-10, 0), arm=0.5, tail=0.5, reach=.4), D(hip=(54, 91), a=-0.07, head=-0.17, jaw=0.78, glow=0.95, near=(24, 0), far=(-12, 0), arm=-0.4, tail=-0.4),
            D(hip=(60, 88), a=0.26, head=0.5, jaw=0.25, glow=0.2, near=(10, 0), far=(-8, 0), arm=0.8, hurt=True), D(hip=(60, 87), a=0.40, head=0.25, jaw=0.72, glow=1.0, near=(18, 0), far=(-10, 0), arm=0.7, tail=0.8, reach=.6), D(hip=(54, 90), a=-0.04, head=-0.12, jaw=0.2, glow=0.6, near=(22, 0), far=(-10, 0), arm=-0.2),
            fr[0], fr[2], fr[4], fr[6], side[1], side[3], side[5], side[7], fr[1], fr[5],
            D(view='front', glow=.8, jaw=.4, hdn=-.2, arms=.8), D(view='front', glow=1.0, jaw=.8, hdn=.7, arms=-.2, breath=3), D(view='back', glow=.8, hdn=-.2), D(view='back', glow=.8, hdn=.9, breath=3)]


if __name__ == '__main__':
    only = [int(a) for a in sys.argv[1:] if a.isdigit()]
    forms = FORMS if not only else [FORMS[only[0]]]
    rows = [frames(fm) for fm in forms]
    sheet_preview(rows[:1], '/tmp/r3/tyr_row.png', 2, order=[0, 2, 6, 9, 7, 10, 8, 11, 13])
    if len(rows) == 5:
        ok = check('boss_volcanic', rows, S); sheet_preview(rows, '/tmp/r3/tyr_all.png', 1)
        if '--install' in sys.argv and ok: install('boss_volcanic', rows, S); print('installed boss_volcanic')
        print('ok' if ok else 'PROBLEMS')
