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
    dx = C.xx - c[0]; dy = C.yy - c[1]; rr = np.hypot(dx, dy) + 1e-3; th = np.arctan2(dy, dx) + rot_
    b = 0.22; s = np.log(rr) / b - th / (2 * math.pi) * (2 * math.pi / b) * 0.16
    band = np.mod(s, 6.0)
    stp = m & (band < 2.2) & (rr < r - 1)
    C.paint(stp, ST, steps=[1, 2, 3], mix=0.6, edge=False, cast=False)
    # the whorls: the spiral seam
    sp = m & (np.mod(np.log(rr) / 0.18 - th, 2 * math.pi) < 0.35)
    C.set(sp, 0, SH); C.set(sp & C.on(m, ST), 0, ST)
    for k in range(7):                                                # barnacles along the lip
        a = -0.6 + k * 0.35; p = (c[0] + math.cos(a) * (r - 2), c[1] + math.sin(a) * (r - 2))
        bm = C.ell(*p, 2.4, 2.0); C.paint(bm, BA, steps=[1, 2, 3], mix=0.0); C.set(C.ell(*p, 0.8, 0.7), 0, BA)
    return m


def draw(fm, view='side', bob=0.0, lift=0.0, beak=0.0, glow=0.4, hurt=False, ph=0.0, lean=0.0):
    C = Canvas(S); FL, GL = fm['flesh'], fm['glow']
    if view != 'side': return draw_front(fm, C, view, bob, ph, glow, lift)
    sc = (50.0 - lean * 4, 70.0 + bob); r = 38
    bodyc = (84.0 + lean * 4, 95.0 + bob)
    C.body_light(C.ell(*sc, r, r) | C.ell(*bodyc, 22, 18), flat=0.2, top=0.3)
    # the far tentacles
    for k, (a, ln, cu) in enumerate(((1.9, 40, -1.2), (1.2, 44, 1.0), (0.6 - lift, 46, 1.2))):
        tentacle(C, fm, add(bodyc, (-4 + k * 4, 6)), a - lift * 1.2 * (k == 2), ln, cu, 6, far=True, ph=ph + k)
    shell(C, fm, sc, r, rot_=ph * 0.05)
    # the creature coming out of the shell's mouth: a hood of flesh, the eye, the beak
    hood = C.blob([add(bodyc, p) for p in ((-22, -18), (-6, -24), (12, -20), (22, -8), (20, 8), (4, 14), (-18, 12))], 2)
    C.paint(hood, FL, steps=[1, 2, 3, 4, 5], mix=0.5)
    for k in range(4): C.set(C.cap(add(bodyc, (-14 + k * 7, -20 + k)), add(bodyc, (-10 + k * 7, -6)), 0.6) & hood, 2, FL)
    ec = add(bodyc, (8, -6))
    C.set(C.ell(*ec, 8, 7) & hood, 1, FL)
    if hurt: C.flat(C.cap(add(ec, (-5, 0)), add(ec, (5, 0.5)), 0.8), GL, 2, glow=True)
    else:
        e = C.ell(*ec, 5.6, 5.0); C.flat(e, GL, 3 + int(glow > 0.7), glow=True)
        C.flat(C.ell(ec[0] + 1, ec[1], 1.6, 3.6), R(['ink:0']), 0)            # a slot of a pupil
        C.flat(C.ell(ec[0] - 2.5, ec[1] - 2.5, 1.2, 1.0), GL, 5, glow=True)
    C.set(C.cap(add(ec, (-8, -8)), add(ec, (6, -9)), 1.2) & hood, 4, FL)       # the heavy lid over it
    bk = add(bodyc, (16, 8)); o = beak * 4
    up = C.poly([add(bk, (-4, -3)), add(bk, (6, -2)), add(bk, (4, 3))]); lo = C.poly([add(bk, (-4, 1 + o)), add(bk, (4, 3 + o)), add(bk, (0, 7 + o))])
    if beak > 0.1: C.flat(C.ell(bk[0], bk[1] + 2 + o / 2, 4, 2 + o / 2), MOUTH, 0)
    C.paint(up | lo, R(['ink:0', 'coal:1', 'coal:2', 'coal:3', 'coal:4']), steps=[1, 2, 3], mix=0.0)
    # the near tentacles over everything
    for k, (a, ln, cu) in enumerate(((2.3, 38, -1.4), (1.6, 48, -1.0), (0.9 - lift, 50, 1.3), (0.3 - lift * 1.5, 46, 1.6))):
        tentacle(C, fm, add(bodyc, (-8 + k * 6, 10)), a, ln, cu, 7.5, ph=ph + k * 1.3)
    if glow > 0.6:                                                    # a ball of sea water gathering at the beak
        w = C.ell(bk[0] + 9, bk[1] + 2, 3 + glow * 2, 3 + glow * 2); C.paint(w, R(['ink:0', 'water:4', 'water:6', 'water:7', 'foam:1']), steps=[1, 2, 3], mix=0.0, glow=True)
    top_light(C, [fm['shell'], FL])
    return C.image()


def draw_front(fm, C, view, bob, ph, glow, lift):
    FL, GL = fm['flesh'], fm['glow']; cx = 72.0; back = view == 'back'
    sc = (cx, 70 + bob); C.body_light(C.ell(*sc, 38, 38), flat=0.2, top=0.3)
    if back:
        shell(C, fm, sc, 38, rot_=ph * 0.05)
        for k in range(6): tentacle(C, fm, (cx - 25 + k * 10, 104 + bob), 1.57 + (k - 2.5) * 0.35, 34, (1 if k > 2 else -1) * 1.2, 6.5, ph=ph + k)
    else:
        m = C.ell(*sc, 38, 36); C.paint(m, fm['shell'], steps=[1, 2, 3, 4], mix=0.6)
        for k in range(5): C.paint(m & (np.abs(C.xx - cx - (k - 2) * 15) < 4) & (C.yy < sc[1] + 10), fm['stripe'], steps=[1, 2, 3], mix=0.6, edge=False)
        hood = C.ell(cx, 86 + bob, 24, 20); C.paint(hood, FL, steps=[1, 2, 3, 4, 5], mix=0.5)
        for sgn in (-1, 1):
            ec = (cx + sgn * 10, 82 + bob); e = C.ell(*ec, 4.6, 4.2); C.set(C.ell(*ec, 7, 6) & hood, 1, FL)
            C.flat(e, GL, 3 + int(glow > 0.7), glow=True); C.flat(C.ell(ec[0], ec[1], 1.2, 3.0), R(['ink:0']), 0)
            C.set(C.poly([(ec[0] - 7, ec[1] - 7 + (sgn < 0) * 4), (ec[0] + 7, ec[1] - 7 + (sgn > 0) * 4), (ec[0] + 7, ec[1] - 2 + (sgn > 0) * 3), (ec[0] - 7, ec[1] - 2 + (sgn < 0) * 3)]) & hood, 4, FL)
        C.paint(C.poly([(cx - 3, 92 + bob), (cx + 3, 92 + bob), (cx, 99 + bob)]), R(['ink:0', 'coal:1', 'coal:2', 'coal:3']), steps=[1, 2, 3], mix=0.0)
        for k in range(6): tentacle(C, fm, (cx - 20 + k * 8, 102 + bob), 1.57 + (k - 2.5) * 0.4 - lift * (k - 2.5) * 0.3, 36, (1 if k > 2 else -1) * 1.3, 7, ph=ph + k)
    top_light(C, [fm['shell'], FL])
    return C.image()


def frames(fm):
    D = lambda **k: draw(fm, **k)
    return [D(ph=0.0), D(ph=0.8, bob=-2),
            D(ph=1.6, lean=0.5), D(ph=2.4, bob=-1), D(ph=3.2, lean=-0.5), D(ph=4.0, bob=-1),
            D(lift=0.4, glow=0.6, ph=0.5, bob=-2),                                                  # 6 tentacles lifting
            D(lift=0.4, beak=1.0, glow=1.0, ph=0.9, lean=0.0),                                      # 7 the volley
            D(hurt=True, glow=0.2, ph=1.2, lean=-1.0, bob=1),                                       # 8 hurt
            D(lift=0.8, glow=0.9, ph=0.7, bob=-4),                                                  # 9 raised
            D(lift=0.2, beak=0.3, glow=0.5, ph=1.1),                                                # 10 settling
            D(view='front', ph=0.0), D(view='front', ph=1.5, bob=-2), D(view='back', ph=0.0), D(view='back', ph=1.5, bob=-2)]


if __name__ == '__main__':
    main('boss_coast', frames, FORMS)
