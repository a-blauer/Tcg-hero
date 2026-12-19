"""1.0: THE DEEP WYRM (144 px frames): an ancient dragon from deep underground.

A wingless dragon, all neck and coil, that lives in a pool of magma. Its body lies in a great loop in the glowing pool, the tail
curling out of it; from the loop its neck rises in an S, thick as a barrel, scaled dark red on the back with a ridge of black fins,
its belly a band of pale gold plates. The head is long and heavy-browed, two horns swept back and a fan of spines behind the jaw; the
eyes are coals. When it breathes fire the jaws open wide and the inside is black, the fire showing only deep in the throat.

Frames (the game's): 0-1 swaying; 2-5 the coil rolling; 6 drawing back, jaws parting; 9 reared high, the throat bright; 7 the breath,
head thrust forward, jaws wide; 10 drawing back after; 8 hurt; 11-12 toward you; 13-14 away."""
import math
import numpy as np
from art101_rig import Canvas, R, shift, forms, rot, add, lerp, blade, fang, eye, seams, top_light, main, MOUTH

S = 144; G = 141.0
FORMS = forms(dict(scale=['ink:0', 'barrens:0', 'barrens:1', 'barrens:2', 'barrens:3', 'barrens:4', 'barrens:6'],
                   belly=['ink:0', 'gold:0', 'sandstone:1', 'sandstone:2', 'sandstone:3', 'sandstone:4'],
                   horn=['ink:0', 'basalt:1', 'basalt:2', 'basalt:3', 'basalt:4', 'basalt:5'],
                   glow=['ember:0', 'fire:1', 'fire:2', 'fire:3', 'fire:4', 'fire:5'],
                   pool=['ink:0', 'lava:0', 'lava:1', 'lava:2', 'lava:3', 'lava:4', 'lava:5']),
              ['', 'Wildmark', 'Dusk', 'Frost', 'Gilded'], dict(scale='main', belly='accent', horn='dark', glow='glow'))


def bez(p0, p1, p2, p3, n=24):
    out = []
    for i in range(n + 1):
        t = i / n; a = (1 - t) ** 3; b = 3 * (1 - t) ** 2 * t; c = 3 * (1 - t) * t * t; d = t ** 3
        out.append((a * p0[0] + b * p1[0] + c * p2[0] + d * p3[0], a * p0[1] + b * p1[1] + c * p2[1] + d * p3[1]))
    return out


def tube(C, fm, pts, r0, r1, far=False, fins=True, belly_side=1):
    """A length of the wyrm along pts: scaled hide, a band of belly plates on the lower front side, fins along the top."""
    SC, BE, HO = fm['scale'], fm['belly'], fm['horn']
    rs = [r0 + (r1 - r0) * i / (len(pts) - 1) for i in range(len(pts))]
    m = C.limb(pts, rs) & (C.yy < G)
    C.paint(m, SC, steps=[1, 2, 3] if far else [1, 2, 3, 4], mix=0.5, pw=1.3)
    # belly: the tube offset toward its lower front side
    bp = []; br = []
    for i in range(len(pts)):
        a, b = pts[max(0, i - 1)], pts[min(len(pts) - 1, i + 1)]; tx, ty = b[0] - a[0], b[1] - a[1]; L = max(1e-3, math.hypot(tx, ty))
        nx, ny = ty / L * belly_side, -tx / L * belly_side                       # the side normal
        if ny < 0 and nx < 0: nx, ny = -nx, -ny
        bp.append((pts[i][0] + nx * rs[i] * 0.68, pts[i][1] + ny * rs[i] * 0.68)); br.append(rs[i] * 0.36)
    bm = C.limb(bp, br) & m
    C.paint(bm, BE, steps=[1, 2] if far else [1, 2, 3], mix=0.5, edge=False, cast=False)
    for i in range(0, len(pts) - 1, 2):                               # plates across the belly
        a, b = pts[i], pts[i + 1]; tx, ty = b[0] - a[0], b[1] - a[1]; L = max(1e-3, math.hypot(tx, ty))
        c = bp[i]; nx, ny = ty / L, -tx / L
        C.set(C.cap((c[0] - nx * br[i], c[1] - ny * br[i]), (c[0] + nx * br[i], c[1] + ny * br[i]), 0.5) & bm, 1, BE)
    # scales: a faint lattice on the hide
    lat = m & ~bm & ((np.mod(C.xx + C.yy * 0.6, 7) < 1) | (np.mod(C.xx - C.yy * 0.6, 7) < 1))
    C.step(lat, -1, SC, lo=1)
    if fins:
        for i in range(2, len(pts) - 1, 3):                            # fins down its back
            a, b = pts[i - 1], pts[i + 1]; tx, ty = b[0] - a[0], b[1] - a[1]; L = max(1e-3, math.hypot(tx, ty))
            nx, ny = -ty / L * -belly_side, tx / L * -belly_side
            if ny > 0: nx, ny = -nx, -ny
            base = (pts[i][0] + nx * rs[i] * 0.8, pts[i][1] + ny * rs[i] * 0.8)
            tip = (base[0] + nx * (4 + rs[i] * 0.45) - tx / L * 4, base[1] + ny * (4 + rs[i] * 0.45) - ty / L * 4)
            blade(C, HO, base, tip, 1.6 + rs[i] * 0.12, far=far)
    return m


def head(C, fm, at, hd, jaw, glow, hurt, scale=1.0):
    SC, HO, GL = fm['scale'], fm['horn'], fm['glow']
    PH = lambda o: add(at, rot((o[0] * scale, o[1] * scale), hd))
    piv = PH((-2, 2)); ja = hd - jaw; J = lambda o: add(piv, rot((o[0] * scale, o[1] * scale), ja))
    skull_pts = [(-8, 2), (-9, -6), (-2, -11), (10, -12), (22, -9), (30, -7), (35, -4), (36, 0), (20, 2), (4, 3)]
    jaw_pts = [(-4, -1), (10, 0), (31, 0), (32, 2.5), (20, 5.5), (4, 6.5), (-4, 5)]
    for b_, t_ in (((-4, -2), (-18, 4)), ((-3, 1), (-15, 9)), ((-4, -5), (-17, -3))):   # the fan of spines behind the jaw
        blade(C, HO, PH(b_), PH(t_), 2.0 * scale)
    jm = C.blob([J(p) for p in jaw_pts], 2); sk = C.blob([PH(p) for p in skull_pts], 2)
    if jaw > 0.12:
        ut, lt = PH((35, 1)), J((31, 0)); mid = lerp(ut, lt, 0.5); hg = PH((-4, 2))
        inside = C.blob([hg, PH((18, 1.5)), ut, lerp(mid, hg, 0.22), lt, J((18, 0)), J((-4, -1))], 1) & ~sk
        C.flat(inside, MOUTH, 0)
        th = inside & C.ell(*PH((-2, 3)), 4.0 + 2.5 * glow, 3.0 + 1.5 * glow, -hd)
        C.flat(th, MOUTH, 2); C.flat(th & C.ell(*PH((-3, 3.4)), 1.8 + glow * 1.5, 1.3 + glow, -hd), GL, 3 + int(glow > 0.7) + int(glow > 0.9), glow=True)
    C.paint(jm, SC, steps=[1, 2, 3], mix=0.4)
    C.paint(jm & C.ell(*J((14, 4)), 18 * scale, 2.5 * scale, -ja), fm['belly'], steps=[2, 3], mix=0.4, edge=False)
    C.set(jm & ~shift(jm, 1, 0), 4, SC)
    for x, ln in ((7, 3.5), (14, 4.5), (21, 3.5), (27, 3.0)):
        if jaw > 0.12 or x in (14, 27): fang(C, J((x, 0.6)), J((x + 0.5, -ln * scale)), 1.3 * scale)
    C.paint(sk, SC, steps=[1, 2, 3, 4], mix=0.45)
    seams(C, sk, SC, period=6, ang=hd + 1.57, amp=0.5, origin=at)
    for x, ln in ((5, 4), (12, 5.5), (19, 4.5), (26, 5.5), (32, 3.5)) if jaw > 0.12 else ((10, 3.5), (18, 3), (26, 4), (32, 2.5)):
        fang(C, PH((x, 1.2)), PH((x + 0.4, 1.2 + ln * scale)), 1.4 * scale)
    blade(C, HO, PH((6, -11)), PH((22, -10)), 2.2 * scale)            # heavy brow
    eye(C, GL, *PH((13, -6.5)), 3.2 * scale, (0.9 if hurt else 1.8) * scale, -hd - 0.15, sock=SC, sock_step=0, hot=5)
    C.flat(C.ell(*PH((33, -4)), 1.4, 1.0, -hd), GL, 3, glow=True)
    blade(C, HO, PH((-2, -10)), PH((-22, -20)), 3.2 * scale); blade(C, HO, PH((-6, -6)), PH((-24, -9)), 2.6 * scale)
    return sk


def pool(C, fm, cx, w, ph=0.0):
    PO = fm['pool']
    m = C.ell(cx, G - 2.5, w, 5.0) & (C.yy < G)
    C.paint(m, PO, v=0.5, steps=[2, 3], mix=0.0, edge=False, glow=True)
    C.flat(m & ~C.ell(cx, G - 2.5, w - 2, 3.8), PO, 1, glow=True)
    for k in range(5):
        x = cx - w * 0.7 + k * w * 0.35 + math.sin(ph + k) * 3
        C.flat(C.ell(x, G - 3, 3.5, 1.0) & m, PO, 5, glow=True)
    return m


def draw(fm, view='side', neck=0.0, lean=0.0, jaw=0.06, glow=0.4, hurt=False, ph=0.0, rear=0.0):
    C = Canvas(S); GL = fm['glow']
    if view != 'side': return draw_front(fm, C, view, ph, glow)
    cx, cy = 60.0, 127.0
    C.body_light(C.ell(cx, cy, 40, 14) | C.ell(92, 70, 20, 40), flat=0.2, top=0.3)
    pool(C, fm, cx + 4, 56, ph)
    # the back of the loop, then the tail curling out of it
    back = [(cx + 34 * math.cos(a), cy - 2 + 10 * math.sin(a) + math.sin(a * 2 + ph) * 1.5) for a in np.linspace(-0.2, -math.pi - 0.3, 14)]
    tube(C, fm, back, 10, 11, far=True, fins=True, belly_side=-1)
    tail = bez(back[-1], (cx - 44, cy + 6), (cx - 46, cy - 14 + math.sin(ph) * 4), (cx - 36, cy - 22 + math.sin(ph) * 5), 12)
    tube(C, fm, tail, 10, 2.0, fins=True)
    # the neck, rising from the front of the loop
    base = (cx + 34, cy - 4)
    top = (94 + lean * 10 - rear * 12, 58 - neck * 10 + rear * -8 + lean * 14)
    nk = bez(base, (base[0] + 18, base[1] - 22), (top[0] - 22 - lean * 6, top[1] + 30), top, 18)
    tube(C, fm, nk, 13, 9.5, belly_side=1)
    # the front of the loop over the neck's root
    front = [(cx + 34 * math.cos(a), cy + 1 + 9 * math.sin(a) + math.sin(a * 2 + ph + 1) * 1.2) for a in np.linspace(0.1, math.pi + 0.15, 14)]
    tube(C, fm, front, 11, 10, fins=False, belly_side=1)
    lap = C.ell(cx + 4, G - 2, 58, 4.0) & (C.yy < G) & (C.yy > G - 3)
    C.flat(lap, fm['pool'], 3, glow=True); C.flat(lap & (C.yy > G - 2), fm['pool'], 2, glow=True)
    # the head on the neck
    d = (nk[-1][0] - nk[-3][0], nk[-1][1] - nk[-3][1]); hd = -math.atan2(d[1], d[0]) * 0 + (0.35 - lean * 0.9 + rear * 0.6 + neck * 0.2)
    head(C, fm, add(top, (2, 2)), hd, jaw, glow, hurt, 1.05)
    top_light(C, [fm['scale'], fm['horn']])
    return C.image()


def draw_front(fm, C, view, ph, glow):
    SC, BE, HO, GL = fm['scale'], fm['belly'], fm['horn'], fm['glow']; cx = 72; back = view == 'back'
    C.body_light(C.ell(cx, 120, 46, 18) | C.ell(cx, 70, 18, 40), flat=0.2, top=0.3)
    pool(C, fm, cx, 62, ph)
    loop_b = [(cx + 40 * math.cos(a), 124 + 9 * math.sin(a)) for a in np.linspace(-0.1, -math.pi + 0.1, 14)]
    tube(C, fm, loop_b, 11, 11, far=True, fins=True, belly_side=-1)
    nk = bez((cx + 6, 128), (cx + 4, 104), (cx - 6, 80), (cx, 52 + math.sin(ph) * 2), 16)
    tube(C, fm, nk, 13, 10, fins=back, belly_side=1)
    if back: C.paint(C.limb(nk, [13 - 3 * i / len(nk) for i in range(len(nk))]), SC, steps=[1, 2, 3, 4], mix=0.5, pw=1.3, edge=False)
    if not back:
        bm = C.limb(nk, [6 - 2 * i / len(nk) for i in range(len(nk))]); C.paint(bm, BE, steps=[1, 2, 3], mix=0.5, edge=False)
        for p in nk[::2]: C.set(C.cap((p[0] - 6, p[1]), (p[0] + 6, p[1]), 0.5) & bm, 1, BE)
    loop_f = [(cx + 40 * math.cos(a), 128 + 8 * math.sin(a)) for a in np.linspace(0.1, math.pi - 0.1, 14)]
    tube(C, fm, loop_f, 11, 11, fins=False, belly_side=1)
    hx, hy = nk[-1]; k = 1.35
    Q = lambda x, y: (hx + x * k, hy + y * k)
    sk = C.blob([Q(-12, 2), Q(-13, -8), Q(-6, -14), Q(6, -14), Q(13, -8), Q(12, 2), Q(7, 14), Q(-7, 14)], 2)
    for sgn in (-1, 1):
        blade(C, HO, Q(sgn * 8, -10), Q(sgn * 22, -24), 3.4); blade(C, HO, Q(sgn * 12, -2), Q(sgn * 24, -4), 2.6)
    C.paint(sk, SC, steps=[1, 2, 3, 4], mix=0.45)
    if not back:
        # 1.0.1: a snout coming at us down the middle, nostrils on its end, the eyes set back at the sides under heavy brows
        sn = C.blob([Q(-6, -6), Q(6, -6), Q(7, 5), Q(0, 7), Q(-7, 5)], 1) & sk
        C.paint(sn, SC, steps=[3, 4, 5], mix=0.3, edge=True, line=1)
        for sgn in (-1, 1): C.flat(C.ell(*Q(sgn * 2.8, 2.5), 1.0, 1.2) & sn, MOUTH, 0)
        mo = C.blob([Q(-10, 5), Q(0, 8), Q(10, 5), Q(7, 12 + glow * 2), Q(0, 13 + glow * 2), Q(-7, 12 + glow * 2)], 1) & sk & ~sn
        C.flat(mo, MOUTH, 0); C.flat(mo & C.ell(*Q(0, 10.5), 2.4, 1.4), GL, 4, glow=True)
        for i in range(6): fang(C, Q(-8 + i * 3.2, 6.5), Q(-8 + i * 3.2, 10), 1.1)
        for sgn in (-1, 1):
            eye(C, GL, *Q(sgn * 9.5, -4), 2.8, 1.5, sgn * 0.4, sock=SC, sock_step=0, hot=5)
            C.set(C.cap(Q(sgn * 6, -8), Q(sgn * 13, -6.5), 1.0) & sk, 1, SC)                      # the brow over each eye
            blade(C, HO, Q(sgn * 4, -11), Q(sgn * 14, -9), 2.0)
    else:                                                             # from behind: the spine's ridge of spikes running up the neck to the skull
        for i, p in enumerate(nk[2::2]):
            sz = 4 + i * 0.6; blade(C, HO, (p[0], p[1] + 2), (p[0] + (1 if i % 2 else -1), p[1] - sz), 1.8 + i * 0.1)
        for sgn in (-1, 1): C.set(C.cap(Q(sgn * 3, -12), Q(sgn * 5, 8), 0.6) & sk, 1, SC)
    top_light(C, [SC, HO])
    return C.image()


def frames(fm):
    D = lambda **k: draw(fm, **k)
    return [D(ph=0.0), D(ph=0.8, neck=0.2, glow=0.5),
            D(ph=1.6, lean=0.1), D(ph=2.4), D(ph=3.2, lean=-0.1), D(ph=4.0),
            D(rear=0.6, jaw=0.35, glow=0.7, neck=0.3),                                              # 6 drawing back
            D(lean=0.9, jaw=0.78, glow=1.0, neck=-0.6),                                             # 7 the breath
            D(rear=0.8, jaw=0.2, hurt=True, glow=0.2, neck=0.4),                                    # 8 hurt
            D(rear=1.0, jaw=0.6, glow=1.0, neck=0.8),                                               # 9 reared high
            D(lean=0.3, jaw=0.2, glow=0.6),                                                         # 10 after
            D(view='front', ph=0.0), D(view='front', ph=1.5, glow=0.6), D(view='back', ph=0.0), D(view='back', ph=1.5)]


if __name__ == '__main__':
    main('boss_wyrm', frames, FORMS)
