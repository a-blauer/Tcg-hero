"""1.0: THE TIDE MOTHER (144 px frames): an ancient sea creature that rules the coast.

A nautilus as big as a cottage, drifting a little above the sand. Its shell is a great coiled spiral banded cream and rust, its
lip crusted with barnacles; out of its mouth comes the creature itself, deep blue and soft, a hood of flesh over one huge eye that
glows sea-green, a hooked beak under it, and a mass of thick tentacles that curl over the ground and coil at their tips. To strike it
lifts its tentacles and spits balls of sea water.

Frames (the game's): 0-1 drifting; 2-5 hauling itself along; 6 tentacles lifting; 9 tentacles raised, the eye bright; 7 the volley,
beak open; 10 settling; 8 hurt; 11-12 toward you; 13-14 away."""
import math
import numpy as np
from art101_rig import Canvas, R, shift, forms, rot, add, lerp, blade, eye, seams, top_light, main, MOUTH

S = 144; G = 141.0
FORMS = forms(dict(shell=['ink:0', 'sandstone:1', 'sandstone:3', 'sand:5', 'salt:2', 'salt:4'],
                   stripe=['ink:0', 'rust:0', 'rust:1', 'rust:2', 'rust:3', 'rust:4'],
                   flesh=['ink:0', 'cloth_navy:1', 'water:1', 'water:2', 'water:3', 'water:4', 'water:5'],
                   glow=['water_teal:1', 'magic_teal:0', 'magic_teal:1', 'magic_teal:2', 'magic_teal:3', 'magic_teal:4'],
                   barn=['ink:1', 'salt:0', 'salt:1', 'salt:2', 'salt:4']),
              ['', 'Wildmark', 'Dusk', 'Bloom', 'Gilded'], dict(flesh='main', shell='accent', stripe='dark', glow='glow'))


def tentacle(C, fm, root, ang, ln, curl, r0, far=False, ph=0.0):
    """A thick tentacle from root, along angle ang, curling at its tip; suckers on its underside."""
    FL = fm['flesh']; pts = [root]; a = ang; p = root; n = 10
    for i in range(n):
        a += curl * (i / n) ** 1.5 * 0.6 + math.sin(ph + i * 0.7) * 0.05
        p = (p[0] + math.cos(a) * ln / n, p[1] + math.sin(a) * ln / n); pts.append(p)
    rs = [r0 * (1 - i / (n + 1)) ** 0.9 + 0.6 for i in range(n + 1)]
    m = C.limb(pts, rs) & (C.yy < G)
    C.paint(m, FL, steps=[1, 2, 3] if far else [2, 3, 4], mix=0.3)
    for i in range(1, n - 1, 2):                                       # suckers
        q = pts[i]; nx, ny = -math.sin(math.atan2(pts[i + 1][1] - q[1], pts[i + 1][0] - q[0])), math.cos(math.atan2(pts[i + 1][1] - q[1], pts[i + 1][0] - q[0]))
        if ny < 0: nx, ny = -nx, -ny
        sk = C.ell(q[0] + nx * rs[i] * 0.6, q[1] + ny * rs[i] * 0.6, max(0.8, rs[i] * 0.35), max(0.8, rs[i] * 0.3)) & m
        C.set(sk, 5 if not far else 3, FL)
    return m


def shell(C, fm, c, r, rot_=0.0, view='side'):
    SH, ST, BA = fm['shell'], fm['stripe'], fm['barn']
    m = C.ell(c[0], c[1], r, r * 0.95)
    C.paint(m, SH, steps=[1, 2, 3, 4], mix=0.6, flat=0.1)
    ca, sa = math.cos(rot_), math.sin(rot_); d0 = C.xx - c[0]; d1 = C.yy - c[1]; dx = d0 * ca + d1 * sa; dy = -d0 * sa + d1 * ca; rr = np.hypot(dx, dy) + 1e-3; th = np.arctan2(dy, dx)      # 1.18.0: turned whole, so that it can roll
    b = 0.22; s = np.log(rr) / b - th / (2 * math.pi) * (2 * math.pi / b) * 0.16
    band = np.mod(s, 6.0)
    stp = m & (band < 2.2) & (rr < r - 1)
    C.paint(stp, ST, steps=[1, 2, 3], mix=0.6, edge=False, cast=False)
    # the whorls: the spiral seam
    sp = m & (np.mod(np.log(rr) / 0.18 - th, 2 * math.pi) < 0.35)
    C.set(sp, 0, SH); C.set(sp & C.on(m, ST), 0, ST)
    for k in range(7):                                                # barnacles along the lip
        a = -0.6 + k * 0.35 + rot_; p = (c[0] + math.cos(a) * (r - 2), c[1] + math.sin(a) * (r - 2))
        bm = C.ell(*p, 2.4, 2.0); C.paint(bm, BA, steps=[1, 2, 3], mix=0.0); C.set(C.ell(*p, 0.8, 0.7), 0, BA)
    return m


def draw(fm, view='side', bob=0.0, lift=0.0, beak=0.0, glow=0.4, hurt=False, ph=0.0, lean=0.0, inn=0.0, roll=0.0, gait=None, lash=0.0, limp=0.0, ball=None, tilt=0.0, swirl=None, bx=0.0):
    """inn: how far she has drawn into her shell. roll: how far it has rolled. gait: how far through hauling herself along. lash: her front tentacles thrown
    out ahead along the ground. limp: they lie as they fell. ball: the water at her beak. swirl: her tentacles streaming round her as she spins."""
    C = Canvas(S); FL, GL = fm['flesh'], fm['glow']; r = 38
    if view != 'side': return draw_front(fm, C, view, bob, ph, glow, lift, inn=inn, roll=roll, beak=beak, limp=limp, hurt=hurt, swirl=swirl, bx=bx)
    if gait is not None: g_ = 2 * math.pi * gait; lean += 0.9 * math.sin(g_); bob += -1.5 - 1.5 * math.cos(g_ * 2); ph += g_
    sc = (50.0 - lean * 4 + tilt * 6 + bx, 70.0 + bob + abs(tilt) * 4)
    bodyc = (84.0 + lean * 4 - inn * 26 + bx, 95.0 + bob - inn * 12 + tilt * 6); k_ = 1 - inn * 0.55; tl_ = 1 - inn * 0.75
    if swirl is not None:                                             # spinning: they stream out all round her, behind first
        for back_ in (True, False):
            if not back_: shell(C, fm, sc, r, rot_=roll)
            for k in range(7):
                a = swirl * 6.283 + k * 6.283 / 7; sy = math.sin(a)
                if (sy < 0) != back_: continue
                x0 = sc[0] + 14 + math.cos(a) * 30; y0 = 100 + bob + sy * 7; pts = [(x0, y0)]
                for j in range(1, 7): b = a - j * 0.16; q = 30 + j * 6.4; pts.append((sc[0] + 14 + math.cos(b) * q, 100 + bob + math.sin(b) * q * 0.27 + j * .6))
                C.paint(C.limb(pts, [7, 6.4, 5.6, 4.8, 3.8, 2.6, 1.2]) & (C.yy < G), FL, steps=[1, 2, 3] if back_ else [2, 3, 4, 5], mix=0.3)
        top_light(C, [fm['shell'], FL]); return C.image()
    C.body_light(C.ell(*sc, r, r) | C.ell(*bodyc, 22, 18), flat=0.2, top=0.3)
    # the far tentacles
    haul = (lambda k: 0.0) if gait is None else (lambda k: 0.34 * math.sin(2 * math.pi * gait + k * 1.9))
    for k, (a, ln, cu) in enumerate(((1.9, 40, -1.2), (1.2, 44, 1.0), (0.6 - lift, 46, 1.2))):
        a = a - lift * 1.2 * (k == 2) + haul(k + 4); cu = cu * (1 - limp)
        if lash and k > 0: a, ln, cu = lerp_(a, 0.22 + 0.1 * k, lash), ln + 16 * lash, cu * (1 - lash) + 0.5 * lash
        if limp: a = lerp_(a, (2.7, 1.0, 0.45)[k], limp)
        tentacle(C, fm, add(bodyc, (-4 + k * 4, 6 + limp * 6)), a, ln * tl_, cu, 6 * k_ + .6, far=True, ph=ph + k)
    shell(C, fm, sc, r, rot_=ph * 0.05 * (roll == 0) + roll)
    if inn > 0.98: top_light(C, [fm['shell'], FL]); return C.image()
    # the creature coming out of the shell's mouth: a hood of flesh, the eye, the beak
    H_ = lambda p: (p[0] * k_, p[1] * k_)
    hood = C.blob([add(bodyc, H_(p)) for p in ((-22, -18), (-6, -24), (12, -20), (22, -8), (20, 8), (4, 14), (-18, 12))], 2)
    C.paint(hood, FL, steps=[1, 2, 3, 4, 5], mix=0.5)
    for k in range(4): C.set(C.cap(add(bodyc, H_((-14 + k * 7, -20 + k))), add(bodyc, H_((-10 + k * 7, -6))), 0.6) & hood, 2, FL)
    ec = add(bodyc, H_((8, -6)))
    C.set(C.ell(*ec, 8 * k_, 7 * k_) & hood, 1, FL)
    if hurt: C.flat(C.cap(add(ec, (-5, 0)), add(ec, (5, 0.5)), 0.8), GL, 2, glow=True)
    else:
        w_ = 1.0 + max(0, glow - 0.9) * 2; e = C.ell(*ec, 5.6 * k_ * w_, 5.0 * k_ * w_); C.flat(e, GL, 3 + int(glow > 0.7), glow=True)
        C.flat(C.ell(ec[0] + 1, ec[1], 1.6, 3.6), R(['ink:0']), 0)            # a slot of a pupil
        C.flat(C.ell(ec[0] - 2.5, ec[1] - 2.5, 1.2, 1.0), GL, 5, glow=True)
    C.set(C.cap(add(ec, (-8, -8)), add(ec, (6, -9)), 1.2) & hood, 4, FL)       # the heavy lid over it
    bk = add(bodyc, H_((16, 8))); o = beak * 4
    up = C.poly([add(bk, (-4, -3)), add(bk, (6, -2)), add(bk, (4, 3))]); lo = C.poly([add(bk, (-4, 1 + o)), add(bk, (4, 3 + o)), add(bk, (0, 7 + o))])
    if beak > 0.1: C.flat(C.ell(bk[0], bk[1] + 2 + o / 2, 4, 2 + o / 2), MOUTH, 0)
    C.paint(up | lo, R(['ink:0', 'coal:1', 'coal:2', 'coal:3', 'coal:4']), steps=[1, 2, 3], mix=0.0)
    # the near tentacles over everything
    for k, (a, ln, cu) in enumerate(((2.3, 38, -1.4), (1.6, 48, -1.0), (0.9 - lift, 50, 1.3), (0.3 - lift * 1.5, 46, 1.6))):
        a += haul(k); cu = cu * (1 - limp)
        if lift > 1: a -= (lift - 1) * (0.0, 0.5, 0.4, 0.2)[k]
        if lash and k > 0: a, ln, cu = lerp_(a, (0, 0.55, 0.30, 0.12)[k], lash), ln + 20 * lash, cu * (1 - lash) + 0.6 * lash
        if limp: a = lerp_(a, (2.9, 2.2, 0.8, 0.3)[k], limp)
        tentacle(C, fm, add(bodyc, (-8 + k * 6, 10 + limp * 6)), a, ln * tl_, cu, 7.5 * k_ + .6, ph=ph + k * 1.3)
    if (glow > 0.6 and ball is None and not inn) or ball:                                                    # a ball of sea water gathering at the beak
        q_ = glow * 2 if ball is None else ball
        w = C.ell(bk[0] + 9, bk[1] + 2, 3 + q_, 3 + q_); C.paint(w, R(['ink:0', 'water:4', 'water:6', 'water:7', 'foam:1']), steps=[1, 2, 3], mix=0.0, glow=True)
    top_light(C, [fm['shell'], FL])
    return C.image()


def lerp_(a, b, k): return a + (b - a) * k
def draw_front(fm, C, view, bob, ph, glow, lift, inn=0.0, roll=0.0, beak=0.0, limp=0.0, hurt=False, swirl=None, bx=0.0):
    FL, GL = fm['flesh'], fm['glow']; cx = 72.0 + bx; back = view == 'back'; k_ = 1 - inn * 0.7
    sc = (cx, 70 + bob); C.body_light(C.ell(*sc, 38, 38), flat=0.2, top=0.3)
    if back:
        shell(C, fm, sc, 38, rot_=ph * 0.05 * (roll == 0) + roll)
        for k in range(6): tentacle(C, fm, (cx - 25 + k * 10, 104 + bob), 1.57 + (k - 2.5) * (0.35 + lift * .35) * -1 + 0.2 * math.sin(ph + k * 2), 34 * k_ + 2, (1 if k > 2 else -1) * 1.2, 6.5, ph=ph + k)
    else:
        m = C.ell(*sc, 38, 36); C.paint(m, fm['shell'], steps=[1, 2, 3, 4], mix=0.6)
        for k in range(5): C.paint(m & (np.abs(C.xx - cx - (k - 2) * 15) < 4) & (C.yy < sc[1] + 10), fm['stripe'], steps=[1, 2, 3], mix=0.6, edge=False)
        hood = C.ell(cx, 86 + bob - inn * 6, 24 * k_, 20 * k_); C.paint(hood, FL, steps=[1, 2, 3, 4, 5], mix=0.5)
        for sgn in (-1, 1) if inn < 0.6 else ():
            ec = (cx + sgn * 10 * k_, 82 + bob - inn * 6); e = C.ell(*ec, 4.6 * k_, (0.9 if hurt else 4.2) * k_); C.set(C.ell(*ec, 7, 6) & hood, 1, FL)
            C.flat(e, GL, 3 + int(glow > 0.7), glow=True); C.flat(C.ell(ec[0], ec[1], 1.2, 3.0), R(['ink:0']), 0)
            C.set(C.poly([(ec[0] - 7, ec[1] - 7 + (sgn < 0) * 4), (ec[0] + 7, ec[1] - 7 + (sgn > 0) * 4), (ec[0] + 7, ec[1] - 2 + (sgn > 0) * 3), (ec[0] - 7, ec[1] - 2 + (sgn < 0) * 3)]) & hood, 4, FL)
        if beak: C.flat(C.ell(cx, 96 + bob, 5 + beak * 2, 3 + beak * 3), MOUTH, 0)
        inn > 0.6 or C.paint(C.poly([(cx - 3, 92 + bob - beak * 2), (cx + 3, 92 + bob - beak * 2), (cx, 99 + bob - beak * 2)]), R(['ink:0', 'coal:1', 'coal:2', 'coal:3']), steps=[1, 2, 3], mix=0.0)
        if inn > 0.6: C.flat(C.ell(cx - 5, 82 + bob, 1.6, 1.6) | C.ell(cx + 5, 82 + bob, 1.6, 1.6), GL, 4, glow=True)
        for k in range(6): tentacle(C, fm, (cx - 20 + k * 8, 102 + bob), 1.57 - (k - 2.5) * (0.4 + lift * 0.42) + 0.22 * math.sin(ph + k * 2), 36 * k_ + 2, (1 if k > 2 else -1) * 1.3, 7, ph=ph + k)
    top_light(C, [fm['shell'], FL])
    return C.image()


def frames(fm):
    """Its own sheet: twenty-five pictures, as every creature's (Creature.STEPS)."""
    D = lambda **k: draw(fm, **k); side = [D(gait=i / 8.0) for i in range(8)]; fr = [D(view=v, ph=i * 1.57, bob=(0, -3)[i % 2]) for v in ('front', 'back') for i in range(4)]
    return [D(ph=0.0), D(ph=0.8, bob=-2), side[0], side[2], side[4], side[6],
            D(lift=0.4, glow=0.6, ph=0.5, bob=-2), D(lift=0.4, beak=1.0, glow=1.0, ph=0.9, lean=0.0), D(hurt=True, glow=0.2, ph=1.2, lean=-1.0, bob=1), D(lift=0.8, glow=0.9, ph=0.7, bob=-4), D(lift=0.2, beak=0.3, glow=0.5, ph=1.1),
            fr[0], fr[2], fr[4], fr[6], side[1], side[3], side[5], side[7], fr[1], fr[5],
            D(view='front', lift=0.9, glow=0.9, bob=-6, ph=0.5), D(view='front', lift=0.3, glow=1.0, beak=1.0, bob=3, ph=1.0), D(view='back', lift=0.9, bob=-6, ph=0.5), D(view='back', lift=0.3, bob=3, ph=1.0)]


if __name__ == '__main__':
    main('boss_coast', frames, FORMS)
