"""1.0: THE HOLLOW STAG (144 px frames): the forest's guardian, that hunts those who take too much.

A stag the size of a hay cart, its hide the dark of wet bark, moss growing down its back. Its face is bare bone, a deer's skull with
two green lights burning in the sockets, and from it rises a crown of antlers wider than it is long, hung with moss and leaves. Its
chest is hollow: the ribs stand open like the slats of a cage, and inside them burns the green light of the forest itself. To charge
it drops its head and brings the antlers down level.

Frames (the game's): 0-1 standing; 2-5 walking; 6 head going down, a fore hoof pawing; 9 head right down, antlers level; 7 the charge,
stretched out at a gallop; 10 pulling up; 8 hurt, rearing; 11-12 toward you; 13-14 away."""
import math
import numpy as np
from art101_rig import Canvas, R, shift, forms, rot, add, lerp, blade, eye, seams, top_light, main, quad_leg

S = 144; G = 141.0
FORMS = forms(dict(hide=['ink:0', 'bark_dark:0', 'bark_dark:1', 'bark_dark:2', 'bark_dark:3', 'bark_dark:4'],
                   moss=['ink:0', 'leaf_dark:1', 'leaf_dark:2', 'leaf_dark:3', 'leaf_dark:4', 'leaf_dark:5'],
                   bone=['ink:1', 'bark_pale:0', 'bark_pale:1', 'bark_pale:2', 'bark_pale:3', 'bark_pale:4'],
                   glow=['leaf:1', 'magic_green:0', 'magic_green:1', 'magic_green:2', 'magic_green:3', 'magic_green:4'],
                   hoof=['ink:0', 'coal:1', 'coal:2', 'coal:3']),
              ['', 'Wildmark', 'Dusk', 'Storm', 'Gilded'], dict(hide='dark', moss='main', glow='glow', bone='accent'))


def antlers(C, fm, base, ang, far=False, k=1.0):
    """A crown of antler: a main beam sweeping up and back, tines off it, moss hanging from it."""
    BN, MO = fm['bone'], fm['moss']
    pts = [base, add(base, rot((-4 * k, -12 * k), ang)), add(base, rot((-12 * k, -24 * k), ang)), add(base, rot((-24 * k, -32 * k), ang)), add(base, rot((-36 * k, -34 * k), ang))]
    m = C.limb(pts, [2.8 * k, 2.4 * k, 2.0 * k, 1.6 * k, 0.8])
    for i, (u, L, a) in enumerate(((1, 12, 0.6), (2, 14, 0.25), (3, 11, -0.1), (2, 9, 1.0), (1, 8, 1.4))):
        p = pts[u] if i < 3 else lerp(pts[u], pts[u + 1], 0.5)
        tip = add(p, rot((L * k * math.cos(a + 1.2), -L * k * math.sin(a + 1.2)), ang))
        m |= C.limb([p, lerp(p, tip, 0.6), tip], [1.8 * k, 1.3 * k, 0.6])
    C.paint(m, BN, steps=[1, 2] if far else [1, 2, 3, 4], mix=0.3, k=0.6)
    for j in (1, 2, 3):                                               # moss hanging off the beam
        p = pts[j]; mo = C.limb([p, add(p, (1, 5)), add(p, (-1, 9))], [2.4, 1.8, 0.8]) & ~C.op.copy()
        C.paint(mo, MO, steps=[1, 2] if far else [2, 3, 4], mix=0.0)
        C.flat(C.ell(p[0] + 2, p[1] - 1, 1.6, 1.2) & ~m, fm['glow'] if j == 2 else MO, 2)
    return m


def skull_head(C, fm, at, hd, hurt):
    BN, GL, HI = fm['bone'], fm['glow'], fm['hide']
    P = lambda o: add(at, rot(o, hd))
    sk = C.blob([P(p) for p in ((-8, -6), (0, -9), (10, -7), (20, -4), (27, -1), (27, 3), (18, 5), (6, 7), (-6, 6))], 2)
    C.paint(sk, BN, steps=[1, 2, 3, 4], mix=0.4)
    C.set(C.cap(P((10, 2)), P((25, 1)), 0.7) & sk, 1, BN)                 # the line of the jaw
    C.set(C.ell(*P((24, -1)), 1.5, 1.2, -hd) & sk, 0, BN)                 # nostril
    eye(C, GL, *P((6, -3)), 2.6, 1.0 if hurt else 2.2, -hd, sock=BN, sock_step=0, socket=2.0, hot=5)
    C.set(C.cap(P((0, -7)), P((10, -6)), 0.8) & sk, 4, BN)
    for x in (-6, 0): blade(C, HI, P((x, -8)), P((x - 6, -14)), 2.0)    # ears
    return sk


def draw(fm, view='side', bx=0.0, by=0.0, head=0.0, gait=0.0, stretch=0.0, rear=0.0, hurt=False, paw=0.0, glow=0.5):
    C = Canvas(S); HI, MO, BN, GL, HO = fm['hide'], fm['moss'], fm['bone'], fm['glow'], fm['hoof']
    if view != 'side': return draw_front(fm, C, view, gait, glow)
    cx, cy = 62 + bx, 86 + by
    tilt = rear * 0.45 - stretch * 0.05
    P = lambda o: add((cx, cy), rot(o, tilt))
    sh = P((26, -2)); hp = P((-26, -2))
    sil = C.ell(cx, cy, 38, 21, -tilt) | C.limb([P((26, -6)), P((36, -24))], [13, 10])
    C.body_light(sil, flat=0.2, top=0.3)
    sw = math.sin(gait) * 8; reach = stretch * 14
    legs_far = [(sh, (sh[0] - sw + 6 + reach, G - 2), True), (hp, (hp[0] + sw - 2 - reach, G - 2), False)]
    legs_near = [(add(sh, (-4, 4)), (sh[0] + sw + 2 + reach * 1.3 - rear * 10, G - 2 - rear * 30), True), (add(hp, (2, 4)), (hp[0] - sw + 2 - reach * 1.3, G - 2), False)]
    for top, ft, fr in legs_far:
        quad_leg(C, HI, top, ft, fr, (8.0, 5.5, 3.6), far=True, hoof=HO, lift=max(0, math.sin(gait + (0 if fr else 3.1))) * 4)
    # the neck and the far antler, behind the body
    nk_top = P((38 - head * 4 + stretch * 6, -26 + head * 30 + stretch * 14)); hd = -0.35 - head * 0.9 + rear * 0.5 - stretch * 0.3
    antlers(C, fm, add(nk_top, rot((-2, -6), hd)), hd * 0.5 + 0.15, far=True, k=0.8)
    body = C.ell(cx, cy, 38, 21, -tilt)
    C.paint(body, HI, steps=[1, 2, 3, 4], mix=0.5, pw=1.2)
    # moss down its back
    back = body & (C.yy < cy - 6 + (C.xx - cx) * math.tan(-tilt) + np.sin(C.xx * 0.4) * 2.0)
    C.paint(back, MO, steps=[1, 2, 3, 4], mix=0.5, edge=False)
    for k in range(6):
        x = cx - 24 + k * 9; d = C.limb([(x, cy - 8 + math.sin(x) * 2 - tilt * (x - cx)), (x + 1, cy - 3 - tilt * (x - cx))], [1.6, 0.8]) & body
        C.set(d, 2, MO)
    # the hollow chest: a dark cage of ribs with the green light inside
    cg = C.ell(*P((-2, 3)), 17, 13, -tilt) & body
    C.flat(cg, R(['ink:0']), 0)
    C.flat(cg & C.ell(*P((-2, 4)), 10 + glow * 3, 7 + glow * 2), GL, 1 + int(glow > 0.6), glow=True)
    C.flat(cg & C.ell(*P((14, 5)), 3 + glow * 2, 2.5 + glow), GL, 4, glow=True)
    for k in range(6):
        x = -16 + k * 5.6; rib = C.limb([P((x, -9)), P((x + 2, 3)), P((x - 1, 15))], [1.4, 1.7, 1.1]) & C.ell(*P((-2, 3)), 18, 14, -tilt)
        C.paint(rib, BN, steps=[2, 3], mix=0.0, edge=False)
    # neck
    nk = C.limb([P((24, -4)), lerp(P((24, -4)), nk_top, 0.5), nk_top], [13, 11, 8])
    C.paint(nk, HI, steps=[1, 2, 3, 4], mix=0.5)
    C.paint(nk & C.limb([P((24, -10)), nk_top], [5, 3]), MO, steps=[2, 3], mix=0.5, edge=False)   # mane of moss
    for top, ft, fr in legs_near:
        quad_leg(C, HI, top, ft, fr, (9.5, 6.5, 4.2), hoof=HO, lift=max(0, math.sin(gait + (3.1 if fr else 0))) * 4 + (paw * 8 if fr else 0))
    skull_head(C, fm, nk_top, hd, hurt)
    antlers(C, fm, add(nk_top, rot((2, -7), hd)), hd * 0.5 + 0.05, k=0.9)
    top_light(C, [HI, MO])
    return C.image()


def draw_front(fm, C, view, gait, glow):
    HI, MO, BN, GL, HO = fm['hide'], fm['moss'], fm['bone'], fm['glow'], fm['hoof']; cx = 72; back = view == 'back'
    C.body_light(C.ell(cx, 82, 22, 22), flat=0.2, top=0.3)
    for sgn in (-1, 1):
        for fr, dx, rr in ((False, 13, (6, 4.5, 3)), (True, 10, (7, 5, 3.4))):
            lift = max(0, math.sin(gait + (sgn > 0) * 3.1 + fr * 1.5)) * 4
            top = (cx + sgn * dx, 86); ft = (cx + sgn * (dx + 2), G - 2)
            m = C.limb([top, (cx + sgn * (dx + 1), 112), (cx + sgn * (dx + 2), G - 4 - lift)], list(rr))
            C.paint(m, HI, steps=[1, 1, 2] if fr == back else [1, 2, 3], mix=0.3)
            h = C.ell(cx + sgn * (dx + 2), G - 2.5 - lift, 3.6, 2.2); C.paint(h, HO, steps=[1, 2], mix=0.0)
    body = C.ell(cx, 82, 22, 22); C.paint(body, HI, steps=[1, 2, 3, 4], mix=0.5, pw=1.2)
    if back:
        C.paint(body & C.ell(cx, 74, 14, 14), MO, steps=[2, 3, 4], mix=0.5, edge=False)
        C.paint(C.limb([(cx, 96), (cx + 2, 104)], [3, 1.5]), HI, steps=[2, 3], mix=0.0)
        nk_top = (cx, 54)
    else:
        cg = C.ell(cx, 90, 12, 13) & body; C.flat(cg, R(['ink:0']), 0)
        C.flat(cg & C.ell(cx, 91, 8, 8), GL, 1 + int(glow > 0.6), glow=True); C.flat(cg & C.ell(cx, 91, 3.5, 3.5), GL, 4, glow=True)
        for k in range(5):
            y = 82 + k * 4; rib = (C.cap((cx - 12, y), (cx - 2, y + 2), 1.1) | C.cap((cx + 12, y), (cx + 2, y + 2), 1.1)) & C.ell(cx, 90, 13, 14)
            C.paint(rib, BN, steps=[2, 3], mix=0.0, edge=False)
        nk_top = (cx, 50)
    nk = C.limb([(cx, 70), nk_top], [10, 8]); C.paint(nk, HI, steps=[1, 2, 3, 4], mix=0.5)
    for sgn in (-1, 1):
        b = (cx + sgn * 6, nk_top[1] - 10)
        pts = [b, (b[0] + sgn * 8, b[1] - 8), (b[0] + sgn * 20, b[1] - 16), (b[0] + sgn * 34, b[1] - 20)]
        m = C.limb(pts, [2.6, 2.2, 1.8, 0.8])
        for i, (u, dx, dy) in enumerate(((1, 2, -12), (2, 4, -14), (3, 2, -10), (2, 10, 2))):
            p = pts[u]; m |= C.limb([p, (p[0] + sgn * dx, p[1] + dy)], [1.6, 0.6])
        C.paint(m, BN, steps=[1, 2, 3, 4], mix=0.3, k=0.6)
        for j in (1, 2):
            p = pts[j]; C.paint(C.limb([p, add(p, (0, 6)), add(p, (-sgn, 9))], [2.2, 1.6, 0.8]) & ~C.op.copy(), MO, steps=[2, 3, 4], mix=0.0)
        blade(C, HI, (cx + sgn * 7, nk_top[1] - 4), (cx + sgn * 15, nk_top[1] - 8), 2.2)
    if back:
        hb = C.ell(cx, nk_top[1] - 4, 9, 8); C.paint(hb, HI, steps=[1, 2, 3, 4], mix=0.4)
    else:
        sk = C.blob([(cx - 8, nk_top[1] - 10), (cx + 8, nk_top[1] - 10), (cx + 6, nk_top[1] + 6), (cx + 3, nk_top[1] + 14), (cx - 3, nk_top[1] + 14), (cx - 6, nk_top[1] + 6)], 2)
        C.paint(sk, BN, steps=[1, 2, 3, 4], mix=0.4)
        for sgn in (-1, 1): eye(C, GL, cx + sgn * 4, nk_top[1] - 3, 2.0, 2.2, sock=BN, sock_step=0, socket=1.8, hot=5)
        C.set(C.ell(cx, nk_top[1] + 11, 2.5, 1.2) & sk, 0, BN)
    top_light(C, [HI, MO])
    return C.image()


def frames(fm):
    D = lambda **k: draw(fm, **k)
    return [D(), D(by=1, glow=0.7),
            D(gait=0.0), D(gait=1.57, by=-1), D(gait=3.14), D(gait=4.71, by=-1),
            D(head=0.5, paw=1.0, glow=0.7, bx=-2),                                                  # 6 head going down, pawing
            D(head=0.9, stretch=1.0, glow=1.0, bx=4, by=-4),                                        # 7 the charge
            D(rear=0.6, hurt=True, glow=0.2, bx=-4),                                                # 8 hurt, rearing
            D(head=1.0, glow=0.9, bx=-4, by=2),                                                     # 9 head right down
            D(head=0.3, gait=1.0, glow=0.6, bx=2),                                                  # 10 pulling up
            D(view='front', gait=0), D(view='front', gait=3.1), D(view='back', gait=0), D(view='back', gait=3.1)]


if __name__ == '__main__':
    main('boss_hollow_stag', frames, FORMS)
