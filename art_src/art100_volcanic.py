"""1.0: THE CINDER TYRANT, redrawn big (144 px frames; it was 96).

A tyrant lizard built of cooled black lava, heavy in the chest, on two thick legs that bend like a bird's, its long tail held out behind
for balance. Its hide is plates of basalt with magma glowing in the cracks between them; the cracks run thickest over the chest and the
throat and burn brighter as it winds up, so the bite you are about to take is the brightest thing on the screen. A ridge of obsidian
spikes runs from the back of its skull down to the tip of its tail, a crown of three horns sweeps back from the skull, and the eyes are
two coals under a heavy brow. Its jaw is full of fire.

Frames (the game's): 0-1 standing, breathing, the glow pulsing; 2-5 the stride; 6 rearing back with the jaws opening, 9 reared right
up with the jaws wide and the fire at its hottest; 7 the bite, lunging down and forward; 10 coming back up; 8 hurt, the head flung up;
11-12 coming toward you, 13-14 going away."""
import math, sys
import numpy as np
from art100_kit import Frame, PAL, install, check, preview

S = 144; GROUND = S - 3; K = 0.78

FORMS = [
    dict(name='common', body='basalt', belly='ash', spike='obsidian', crack='fire', halo='lava', maw='fire', eye='petal_yellow', tooth='petal_white'),
    dict(name='Wildmark', body='coal', belly='ash', spike='ink', crack='magic_gold', halo='gold', maw='magic_gold', eye='leaf', tooth='petal_white'),
    dict(name='Dusk', body='obsidian', belly='coal', spike='adamant', crack='magic_blue', halo='magic_violet', maw='magic_blue', eye='petal_yellow', tooth='petal_white'),
    dict(name='Frost', body='slate', belly='stone', spike='mithril', crack='foam', halo='ice', maw='ice', eye='petal_yellow', tooth='petal_white'),
    dict(name='Gilded', body='gold', belly='brass', spike='petal_white', crack='petal_white', halo='petal_yellow', maw='fire', eye='ink', tooth='petal_white'),
]


def rot(o, a):
    ca, sa = math.cos(a), math.sin(a); return (o[0] * ca + o[1] * sa, -o[0] * sa + o[1] * ca)


def add(p, q): return (p[0] + q[0], p[1] + q[1])


def leg_ik(hip, foot, l1, l2):
    """The knee of a leg from hip to ankle: two bones, the knee bending forward."""
    dx, dy = foot[0] - hip[0], foot[1] - hip[1]; d = max(1e-3, math.hypot(dx, dy)); d2 = min(d, l1 + l2 - 0.5)
    a = math.atan2(dy, dx); c = (l1 * l1 + d2 * d2 - l2 * l2) / (2 * l1 * d2); b = math.acos(max(-1, min(1, c)))
    ang = a - b
    return (hip[0] + l1 * math.cos(ang), hip[1] + l1 * math.sin(ang))


def cracks(F, origin, a, mask, seed=3, g=22.0, keep=0.62):
    """Cracks between plates: the edges of a Voronoi pattern laid in the body's own frame, so they move with it. Plates of about the
    same size (seeds on a jittered grid), and only some of the edges between them cracked open, so they read as fissures, not a net."""
    rng = np.random.RandomState(seed); g = g * K
    gx, gy = np.meshgrid(np.arange(-90, 90, g), np.arange(-70, 70, g))
    pts = np.c_[gx.ravel() + (rng.rand(gx.size) - 0.5) * g * 0.8, gy.ravel() + (rng.rand(gx.size) - 0.5) * g * 0.8]
    lx = F.xx + 0.5 - origin[0]; ly = F.yy + 0.5 - origin[1]
    ca, sa = math.cos(-a), math.sin(-a)
    ux = lx * ca + ly * sa; uy = -lx * sa + ly * ca
    d = np.sqrt((ux[..., None] - pts[:, 0]) ** 2 + (uy[..., None] - pts[:, 1]) ** 2)
    o = np.argsort(d, axis=2)[..., :2]; ds = np.take_along_axis(d, o, axis=2)
    i, j = np.minimum(o[..., 0], o[..., 1]), np.maximum(o[..., 0], o[..., 1])
    open_ = ((i * 7919 + j * 104729 + seed * 31) % 100) < keep * 100
    return mask & ((ds[..., 1] - ds[..., 0]) < 1.25) & open_


def draw(fm, view="side", hip=(66, 84), a=0.16, head=0.0, jaw=0.08, glow=0.4, near=(8, 0), far=(-8, 0), lift=(0, 0), arm=0.0,
         tail=0.0, hurt=False, breath=0.0):
    F = Frame(S)
    B, BE, SP = fm['body'], fm['belly'], fm['spike']
    nB = len(PAL.ramps[B])
    hx, hy = hip; hy += breath
    P = lambda o, ang=a: add((hx, hy), rot((o[0] * K, o[1] * K), ang))
    if view != 'side': return draw_front(fm, F, view, hip, glow, near, far, lift, breath)
    # ---- the far leg and arm, in shade
    def leg(foot_dx, lft, far_):
        H = P((4, 4)); ank = (hx + foot_dx * K, GROUND - 7 * K - lft)
        kn = leg_ik(H, ank, 22 * K, 24 * K)
        toe = (ank[0] + 11 * K, GROUND - 2.4 - lft * 0.3)
        thigh = F.limb([H, kn], [13 * K, 8.5 * K]); shin = F.limb([kn, ank], [7.5 * K, 5.5 * K]); foot = F.limb([ank, toe], [5.5 * K, 3.2 * K])
        hi = nB - 4 if far_ else nB - 3; lo = 0
        F.shade(thigh, B, lo, hi, amb=0.25, edge_dark=1); F.shade(shin, B, lo, hi, amb=0.25); F.shade(foot, B, lo, hi, amb=0.25)
        for c in range(3):                                            # three claws on the toe, splayed
            cb = (toe[0] - 2 * K + c * 2.5 * K, toe[1] - 1); ct = (cb[0] + 5 * K, GROUND - 0.8)
            F.shade(F.limb([cb, ct], [1.8 * K, 0.7]), SP, 1, 3 if far_ else 4, amb=0.4, edge_dark=0)
        spur = F.limb([(ank[0] - 3 * K, ank[1] + 2 * K), (ank[0] - 8 * K, ank[1] + 5 * K)], [2.0 * K, 0.6])
        F.shade(spur, SP, 1, 3, amb=0.4, edge_dark=0)
        return thigh | shin | foot
    def armf(far_):
        sh = P((44, -4)); el = add(sh, rot((7 * K, 11 * K), arm * 0.6)); hd = add(el, rot((9 * K, -3 * K), arm))
        m = F.limb([sh, el, hd], [5.5 * K, 4 * K, 3.2 * K]); F.shade(m, B, 0 if far_ else 1, nB - (3 if far_ else 2), amb=0.25)
        for c in range(2):
            cb = add(hd, (1.5 * K, -1 + c * 2.4 * K)); F.shade(F.limb([cb, add(cb, (4 * K, 2.5 * K))], [1.3 * K, 0.6]), SP, 1, 4, amb=0.4, edge_dark=0)
        return m
    farleg = leg(far[0], lift[1], True); armf(True)
    # ---- the tail, held out behind, its tip curling down
    tpts = [P((-10, 0)), P((-34, 4 - tail * 4), a * 0.6), P((-54, 12 - tail * 8), a * 0.3), P((-70, 24 - tail * 10), a * 0.1)]
    tailm = F.limb(tpts, [17 * K, 12 * K, 7.5 * K, 3.0 * K])
    F.shade(tailm, B, 0, nB - 3, amb=0.16, spec=0.5, shine=14)
    # ---- the body: a heavy barrel, deeper at the chest
    torso = F.ell(*P((14, -6)), 33 * K, 21 * K, -a) | F.ell(*P((34, -12)), 21 * K, 19 * K, -a - 0.2)
    F.shade(torso, B, 0, nB - 3, amb=0.16, spec=0.7, shine=14)
    belly = torso & F.ell(*P((26, 6)), 28 * K, 13 * K, -a - 0.1)
    F.shade(belly, BE, 2, len(PAL.ramps[BE]) - 2, amb=0.3)
    for i in range(6):                                                # the belly's plates: bands across it
        bb = F.capsule(P((6 + i * 7, -2)), P((9 + i * 7, 18)), 0.6) & belly
        F.flat(bb, BE, 1)
    # ---- the neck and head
    nk0 = P((42, -16)); hd_a = a + head
    Hc = add(nk0, rot((14 * K, -18 * K), a + head * 0.6))
    neck = F.limb([nk0, Hc], [15 * K, 11 * K])
    F.shade(neck, B, 0, nB - 3, amb=0.16, spec=0.5, shine=14)
    PH = lambda o, ang=hd_a: add(Hc, rot((o[0] * K, o[1] * K), ang))
    skull = F.ell(*PH((2, -1)), 16 * K, 12 * K, -hd_a)
    snout = F.limb([PH((4, 1)), PH((29, 3))], [10 * K, 6.5 * K])
    piv = PH((-2, 6)); jang = hd_a - jaw
    J = lambda o: add(piv, rot((o[0] * K, o[1] * K), jang))
    jawm = F.limb([J((0, 0)), J((29, 1))], [6.5 * K, 3.8 * K])
    # the mouth: fire between the jaws
    maw = F.poly([PH((4, 6)), PH((30, 7)), J((28, -1)), J((2, -2))])
    F.shade(jawm, B, 1, nB - 2, amb=0.25)
    if jaw > 0.12:
        mh = len(PAL.ramps[fm['maw']]); F.flat(maw, fm['maw'], max(0, int(1 + glow * (mh - 3))))
        F.flat(maw & F.ell(*PH((10, 6)), 8 * K, 3 * K, -hd_a), fm['maw'], mh - 1)
    head_m = skull | snout
    F.shade(head_m, B, 0, nB - 3, amb=0.18, spec=0.8, shine=12)
    # teeth along the upper and lower jaw
    for i in range(5):
        tb = PH((9 + i * 4.6, 8.2)); F.flat(F.poly([add(tb, (-1.3, 0)), add(tb, (1.3, 0)), add(tb, rot((0.3, 3.6 * K), -hd_a))]), fm['tooth'], 2)
        if jaw > 0.12:
            lb = J((7 + i * 4.6, -3.0)); F.flat(F.poly([add(lb, (-1.2, 0)), add(lb, (1.2, 0)), add(lb, rot((0, -3.4 * K), -jang))]), fm['tooth'], 1)
    # the brow and the eye: a coal under a ridge
    brow = F.limb([PH((-1, -8)), PH((9, -6))], [3.4 * K, 2.6 * K]); F.shade(brow, B, 2, nB - 1, amb=0.5)
    eye = F.ell(*PH((7, -3)), 3.0 * K, (1.2 if hurt else 2.2) * K, -hd_a)
    ne = len(PAL.ramps[fm['eye']]); F.flat(eye, fm['eye'], ne - 2); F.flat(eye & F.ell(*PH((8, -3.4)), 1.2, 1.0), fm['eye'], ne - 1)
    nost = F.ell(*PH((28, -1)), 1.4, 1.0); F.flat(nost, fm['halo'], 1)
    # the crown of horns
    for (o, d, r0) in (((-8, -6), (-24, -13), 3.6), ((-9, -1), (-26, -2), 3.0), ((-4, -9), (-15, -20), 3.0)):
        hm = F.limb([PH(o), PH(d)], [r0 * K, 0.7]); F.shade(hm, SP, 1, len(PAL.ramps[SP]) - 1, amb=0.35, spec=0.6, shine=10)
    # ---- the near leg and arm
    nearleg = leg(near[0], lift[0], False); armf(False)
    # ---- the magma between the plates
    hide = (torso | tailm | neck | head_m | nearleg | farleg) & ~belly
    cr = cracks(F, P((10, -6)), a, hide, seed=5, g=21, keep=0.62) | cracks(F, P((10, -6)), a, belly, seed=9, g=12, keep=0.7)
    nc = len(PAL.ramps[fm['crack']]); nh = len(PAL.ramps[fm['halo']])
    hot = F.ell(*P((32, 2)), 30 * K, 24 * K, -a) | F.ell(*Hc, 16 * K, 16 * K)     # brightest over the chest and the throat
    warm = F.ell(*P((22, 0)), 52 * K, 34 * K, -a)
    lvl = np.where(hot, 1.0, np.where(warm, 0.62, 0.3)) * (0.45 + 0.55 * glow)
    idx = np.clip(np.round(lvl * (nc - 1.6)), 0, nc - 2).astype(int)
    rgbs = np.array(PAL.ramps[fm['crack']], np.uint8)[idx]
    dim = cr & (lvl < 0.3)
    F.rgb[cr] = rgbs[cr]; F.flat(dim, fm['halo'], 0)
    halo = (np.roll(cr, 1, 0) | np.roll(cr, 1, 1)) & ~cr & hide & hot
    if glow > 0.5: F.flat(halo, fm['halo'], min(nh - 1, int(glow * 2)))
    under = hide & ~np.roll(hide, -2, 0) & warm                       # the undersides catch the glow
    if glow > 0.3: F.flat(under & ~cr, fm['halo'], 1 if glow < 0.8 else 2)
    # ---- the spine's ridge, from the back of the skull to the tail's tip
    ridge = [PH((-12, -10)), add(nk0, rot((-2 * K, -14 * K), a)), P((26, -30)), P((10, -27)), P((-8, -21)), P((-28, -14), a * 0.6), P((-46, -6), a * 0.4), P((-62, 6), a * 0.2)]
    sizes = [5, 7, 9, 9, 8, 7, 5, 4]
    for i, (pt, sz) in enumerate(zip(ridge, sizes)):
        up = rot((-0.45, -1.0), a * (1 - i / len(ridge)))
        tip = add(pt, (up[0] * sz * 1.6 * K, up[1] * sz * 1.6 * K)); bdir = rot((1, 0), a)
        sp = F.poly([add(pt, (-bdir[0] * sz * 0.7 * K, -bdir[1] * sz * 0.7 * K)), add(pt, (bdir[0] * sz * 0.7 * K, bdir[1] * sz * 0.7 * K)), tip])
        sp &= ~(torso & ~F.ell(*pt, 30, 30)) | True
        F.shade(sp & ~head_m, SP, 1, len(PAL.ramps[SP]) - 1, amb=0.3, spec=0.6, shine=10, edge_dark=1)
    return F.image()


def draw_front(fm, F, view, hip, glow, near, far, lift, breath):
    """Coming toward you (or going away): the chest and the head square on, the thick thighs either side, the tail behind (or toward
    you), the ridge of spikes showing over the shoulders."""
    B, BE, SP = fm['body'], fm['belly'], fm['spike']; nB = len(PAL.ramps[B]); nS = len(PAL.ramps[SP]); cx = 72; hy = hip[1] + breath
    back = view == 'back'
    for i, sgn in enumerate((-1, 1)):                                  # the spikes over the shoulders, behind everything
        for k_, (dx, dy, sz) in enumerate(((6, -34, 7), (13, -24, 6))):
            b0 = (cx + sgn * dx * K, hy + dy * K)
            F.shade(F.poly([(b0[0] - 3.5 * K, b0[1] + 2), (b0[0] + 3.5 * K, b0[1] + 2), (b0[0] + sgn * 3 * K, b0[1] - sz * 1.6 * K)]), SP, 1, nS - 1, amb=0.3)
    if not back:
        tailm = F.limb([(cx + 6 * K, hy), (cx + 30 * K, hy + 16 * K), (cx + 44 * K, hy + 36 * K)], [12 * K, 8 * K, 3 * K]); F.shade(tailm, B, 0, nB - 3, amb=0.16)
    legs = np.zeros_like(F.op)
    for sgn, lf in ((-1, lift[0]), (1, lift[1])):                     # the legs: a heavy thigh, the shin bending back under it, a broad foot
        th = F.ell(cx + sgn * 22 * K, hy + 4 * K - lf * 0.3, 13 * K, 16 * K)
        sh = F.limb([(cx + sgn * 24 * K, hy + 14 * K - lf * 0.5), (cx + sgn * 21 * K, GROUND - 6 * K - lf)], [7.5 * K, 5.5 * K])
        ft = F.ell(cx + sgn * 21 * K, GROUND - 3 * K - lf * 0.4, 8.5 * K, 4 * K)
        F.shade(sh | ft, B, 0, nB - 3, amb=0.18); F.shade(th, B, 0, nB - 2, amb=0.16, spec=0.5, shine=14)
        for c in (-1, 0, 1): F.shade(F.limb([(cx + sgn * 21 * K + c * 4 * K, GROUND - 3 - lf * 0.4), (cx + sgn * 21 * K + c * 5 * K, GROUND - 0.8)], [1.6 * K, 0.7]), SP, 1, 4, amb=0.4, edge_dark=0)
        legs |= th | sh
    torso = F.ell(cx, hy - 12 * K, 28 * K, 26 * K) | F.ell(cx, hy - 28 * K, 23 * K, 18 * K)
    F.shade(torso, B, 0, nB - 3, amb=0.16, spec=0.7, shine=14)
    if back:
        tailm = F.limb([(cx, hy + 2 * K), (cx - 4 * K, hy + 26 * K), (cx - 1, GROUND - 4)], [15 * K, 10 * K, 3.0 * K]); F.shade(tailm, B, 0, nB - 2, amb=0.2, spec=0.4)
        for i in range(7):                                             # the ridge down its back and tail
            yy = hy - 44 * K + i * 10 * K; sz = 8 - abs(i - 2) * 0.8
            F.shade(F.poly([(cx - sz * 0.75 * K, yy + 3 * K), (cx + sz * 0.75 * K, yy + 3 * K), (cx, yy - sz * 1.2 * K)]), SP, 1, nS - 1, amb=0.35, spec=0.5)
        hd = F.ell(cx, hy - 48 * K, 16 * K, 12 * K); F.shade(hd, B, 0, nB - 2, amb=0.2, spec=0.6)
        for sgn in (-1, 1):
            for (o, d, r0) in (((8, -52), (22, -64), 3.6), ((12, -46), (26, -50), 3.0)):
                F.shade(F.limb([(cx + sgn * o[0] * K, hy + o[1] * K), (cx + sgn * d[0] * K, hy + d[1] * K)], [r0 * K, 0.7]), SP, 1, nS - 1, amb=0.35)
        cr = cracks(F, (cx, hy - 20 * K), 0, torso | tailm | legs, seed=5, g=21, keep=0.55)
    else:
        belly = torso & F.ell(cx, hy - 10 * K, 17 * K, 22 * K); F.shade(belly, BE, 1, len(PAL.ramps[BE]) - 3, amb=0.3)
        for i in range(5): F.flat(F.capsule((cx - 16 * K, hy - 24 * K + i * 7 * K), (cx + 16 * K, hy - 24 * K + i * 7 * K), 0.6) & belly, BE, 0)
        for sgn in (-1, 1):                                            # the short arms, claws forward
            F.shade(F.limb([(cx + sgn * 20 * K, hy - 26 * K), (cx + sgn * 25 * K, hy - 14 * K), (cx + sgn * 19 * K, hy - 8 * K)], [5.5 * K, 4 * K, 3 * K]), B, 0, nB - 2, amb=0.2)
        neck = F.ell(cx, hy - 38 * K, 16 * K, 13 * K); F.shade(neck, B, 0, nB - 2, amb=0.16)
        skull = F.ell(cx, hy - 52 * K, 18 * K, 12 * K); snout = F.ell(cx, hy - 43 * K, 13 * K, 9 * K)
        F.shade(skull | snout, B, 0, nB - 2, amb=0.2, spec=0.8, shine=12)
        mh = len(PAL.ramps[fm['maw']])
        maw = F.ell(cx, hy - 38 * K, 10 * K, 3.6 * K + glow * 2); F.flat(maw, fm['maw'], max(0, int(1 + glow * (mh - 3))))
        F.flat(maw & F.ell(cx, hy - 38 * K, 5 * K, 1.5 + glow), fm['maw'], mh - 1)
        for i in range(6):
            tb = (cx - 8 * K + i * 3.2 * K, hy - 41 * K + glow); F.flat(F.poly([(tb[0] - 1.1, tb[1]), (tb[0] + 1.1, tb[1]), (tb[0], tb[1] + 2.8 * K)]), fm['tooth'], 2)
        ne = len(PAL.ramps[fm['eye']])
        for sgn in (-1, 1):
            F.shade(F.limb([(cx + sgn * 4 * K, hy - 56 * K), (cx + sgn * 15 * K, hy - 54 * K)], [3.0 * K, 2.4 * K]), B, 2, nB - 1, amb=0.5)
            e = F.ell(cx + sgn * 9 * K, hy - 51 * K, 2.8 * K, 2.0 * K); F.flat(e, fm['eye'], ne - 2); F.flat(F.ell(cx + sgn * 9 * K, hy - 51 * K, 1.0, 1.0), fm['eye'], ne - 1)
            for (o, d, r0) in (((12, -58), (26, -70), 3.6), ((16, -52), (30, -54), 3.0)):
                F.shade(F.limb([(cx + sgn * o[0] * K, hy + o[1] * K), (cx + sgn * d[0] * K, hy + d[1] * K)], [r0 * K, 0.7]), SP, 1, nS - 1, amb=0.35, spec=0.5)
        cr = cracks(F, (cx, hy - 20 * K), 0, (torso & ~belly) | neck | legs, seed=5, g=21, keep=0.55) | cracks(F, (cx, hy - 20 * K), 0, belly, seed=9, g=12, keep=0.7)
    nc = len(PAL.ramps[fm['crack']])
    hot = F.ell(cx, hy - 24 * K, 22 * K, 22 * K)
    F.flat(cr & ~hot, fm['halo'], 0); F.flat(cr & hot, fm['crack'], int(round(1 + glow * 0.8 * (nc - 3))))
    return F.image()


def frames(fm):
    D = lambda **k: draw(fm, **k)
    return [D(a=0.16, glow=0.45, near=(10, 0), far=(-10, 0)),
            D(a=0.13, head=-0.04, glow=0.6, near=(10, 0), far=(-10, 0), breath=1),
            D(a=0.12, glow=0.45, near=(22, 0), far=(-18, 0), arm=0.2),                      # 2-5 the stride
            D(a=0.15, glow=0.45, near=(8, 0), far=(-4, 7), breath=-1),
            D(a=0.12, glow=0.45, near=(-16, 0), far=(20, 0), arm=-0.2),
            D(a=0.15, glow=0.45, near=(-2, 7), far=(8, 0), breath=-1),
            D(hip=(60, 84), a=0.42, head=0.12, jaw=0.45, glow=0.85, near=(14, 0), far=(-12, 0), arm=0.5, tail=0.5),     # 6 rears back
            D(hip=(66, 88), a=-0.12, head=-0.45, jaw=0.62, glow=0.95, near=(26, 0), far=(-14, 0), arm=-0.4, tail=-0.4),   # 7 the bite
            D(hip=(62, 84), a=0.34, head=0.55, jaw=0.3, glow=0.2, near=(6, 0), far=(-10, 0), arm=0.8, hurt=True),       # 8 hurt
            D(hip=(58, 83), a=0.56, head=0.22, jaw=0.75, glow=1.0, near=(16, 0), far=(-12, 0), arm=0.7, tail=0.8),      # 9 reared right up
            D(hip=(69, 86), a=0.02, head=-0.2, jaw=0.2, glow=0.7, near=(20, 0), far=(-12, 0), arm=-0.2),               # 10 coming back up
            D(view='front', glow=0.5, lift=(6, 0)), D(view='front', glow=0.5, lift=(0, 6)),
            D(view='back', glow=0.5, lift=(6, 0)), D(view='back', glow=0.5, lift=(0, 6))]


if __name__ == '__main__':
    rows = [frames(fm) for fm in FORMS]
    ok = check('boss_volcanic', rows, S)
    preview(rows, '/tmp/b100_volcanic.png', 1)
    if '--install' in sys.argv and ok: install('boss_volcanic', rows, S); print('installed boss_volcanic')
    print('ok' if ok else 'PROBLEMS')
