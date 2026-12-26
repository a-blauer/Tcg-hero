"""1.0: THE HOLLOW STAG (144 px frames): the forest's guardian, that hunts those who take too much.

A stag the size of a hay cart, its hide the dark of wet bark, moss growing down its back. Its face is bare bone, a deer's skull with
two green lights burning in the sockets, and from it rises a crown of antlers wider than it is long, hung with moss and leaves. Its
chest is hollow: the ribs stand open like the slats of a cage, and inside them burns the green light of the forest itself. To charge
it drops its head and brings the antlers down level.

Frames (the game's): 0-1 standing; 2-5 walking; 6 head going down, a fore hoof pawing; 9 head right down, antlers level; 7 the charge,
stretched out at a gallop; 10 pulling up; 8 hurt, rearing; 11-12 toward you; 13-14 away."""
import math
import numpy as np
from art101_rig import Canvas, R, shift, forms, rot, add, lerp, blade, eye, seams, top_light, main
from art281_kit import step, leg4, WALK4, GALLOP4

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


def skull_head(C, fm, at, hd, hurt, jaw=0.0):
    BN, GL, HI = fm['bone'], fm['glow'], fm['hide']
    P = lambda o: add(at, rot(o, hd))
    if jaw:                                                           # 1.18.0: it bellows: the lower jaw hangs open, dark behind it
        J = lambda o: add(P((-2, 4)), rot(o, hd - jaw * 0.6)); jw = C.blob([J(p) for p in ((-2, -1), (14, -1), (25, 0), (24, 4), (12, 6), (0, 5))], 1)
        C.flat(C.poly([P((0, 5)), P((17, 4)), J((17, 0)), J((0, 0))]), R(['ink:0', 'ink:1', 'leaf_dark:0']), 0); C.paint(jw, BN, steps=[1, 2, 3], mix=0.4)
    sk = C.blob([P(p) for p in ((-8, -6), (0, -9), (10, -7), (20, -4), (27, -1), (27, 3), (18, 5), (6, 7), (-6, 6))], 2)
    C.paint(sk, BN, steps=[1, 2, 3, 4], mix=0.4)
    C.set(C.cap(P((10, 2)), P((25, 1)), 0.7) & sk, 1, BN)                 # the line of the jaw
    C.set(C.ell(*P((24, -1)), 1.5, 1.2, -hd) & sk, 0, BN)                 # nostril
    eye(C, GL, *P((6, -3)), 2.6, 1.0 if hurt else 2.2, -hd, sock=BN, sock_step=0, socket=2.0, hot=5)
    C.set(C.cap(P((0, -7)), P((10, -6)), 0.8) & sk, 4, BN)
    for x in (-6, 0): blade(C, HI, P((x, -8)), P((x - 6, -14)), 2.0)    # ears
    return sk


def draw(fm, view='side', bx=0.0, by=0.0, head=0.0, gait=None, stretch=0.0, rear=0.0, hurt=False, paw=0.0, glow=0.5, up=0.0, jaw=0.0, pitch=0.0, run=None, feet=None, far_feet=None, sway=0.0, low=0.0):
    """gait: how far through a walking stride (0 to 1), run: through a gallop's. feet, far_feet: where the near and the far feet are, the fore one first, if
    they are not under it: ((x, y), (x, y)), and how far each is folded."""
    C = Canvas(S); HI, MO, BN, GL, HO = fm['hide'], fm['moss'], fm['bone'], fm['glow'], fm['hoof']
    if view != 'side': return draw_front(fm, C, view, gait, glow, by=by, low=low, run=run, rear=rear, jaw=jaw, sway=sway, hurt=hurt)
    if run is not None: a_ = 2 * math.pi * run; by += 2.0 - 5.0 * math.cos(a_ - 0.6 + math.pi) * 0.8; pitch += 0.11 * math.sin(a_ + 0.35); stretch += 0.35 + 0.3 * math.sin(a_ - 1.0)
    cx, cy = 62 + bx, 86 + by
    tilt = rear * 0.62 + pitch
    if rear: cy -= rear * 15; cx -= rear * 4
    P = lambda o: add((cx, cy), rot(o, tilt))
    sh = P((26, -2)); hp = P((-26, -2))
    sil = C.ell(cx, cy, 38, 21, -tilt) | C.limb([P((26, -6)), P((36, -24))], [13, 10])
    C.body_light(sil, flat=0.2, top=0.3)
    g = G - 2; LF, LH = (23.5, 21.5, 8), (20, 19, 19); base = [(62 + 26 + 5, g), (62 - 26 - 1, g), (62 + 26 + 1, g), (62 - 26 + 3, g)]; ft = []       # far fore, far hind, near fore, near hind
    for i in range(4):
        fr = i % 2 == 0; x, y = base[i]; x += bx * (0 if run is None else 1); fd = 0.0
        if gait is not None: d, h = step(gait - WALK4[i], 9.0, 0.62, 8.0); x += d; y -= h; fd = h / 8.0 * 0.8
        if run is not None: d, h = step(run - GALLOP4[i], 25.0, 0.30, 21.0); x += d + (4 if fr else -2); y -= h; fd = min(1.0, h / 14.0)
        if fr and rear: k = min(1.0, rear * 1.5); q = P((40 + (6 if i else 0), 20 - 6 * (i == 0))); x, y = x + (q[0] - x) * k, y + (q[1] - y) * k; fd = k
        if paw and i == 2: x += 9 - 16 * (1 - paw); y -= 12 * paw; fd = paw * 0.7
        ft.append(((x, y), fd))
    for lst, o_ in ((far_feet, 0), (feet, 2)):
        if lst is not None:
            for k in range(2): ft[o_ + k] = (lst[k][:2], lst[k][2] if len(lst[k]) > 2 else 0.0)
    ground = run is None and not rear and feet is None
    leg4(C, HI, add(hp, (2, 2)), ft[1][0], False, LH, (9.0, 6.0, 3.6), far=True, hoof=HO, fold=ft[1][1]); leg4(C, HI, add(sh, (3, 3)), ft[0][0], True, LF, (8.0, 5.0, 3.4), far=True, hoof=HO, fold=ft[0][1])
    # the neck and the far antler, behind the body
    nk_top = P((38 - head * 4 + stretch * 6 - up * 5, -26 + head * 30 + stretch * 14 - up * 7)); hd = -0.35 - head * 0.9 + rear * 0.35 - stretch * 0.3 + pitch * 0.5 + up * 0.85
    antlers(C, fm, add(nk_top, rot((-2, -6), hd)), hd * 0.5 + 0.15, far=True, k=0.8)
    body = C.ell(cx, cy, 38, 21, -tilt)
    C.paint(body, HI, steps=[1, 2, 3, 4], mix=0.5, pw=1.2)
    # moss down its back
    back = body & (C.yy < cy - 6 + (C.xx - cx) * math.tan(-tilt) + np.sin(C.xx * 0.4) * 2.0)
    C.paint(back, MO, steps=[1, 2, 3, 4], mix=0.5, edge=False)
    for k in range(6):
        x = cx - 24 + k * 9; d = C.limb([(x, cy - 8 + math.sin(x) * 2 - math.tan(tilt) * (x - cx)), (x + 1, cy - 3 - math.tan(tilt) * (x - cx))], [1.6, 0.8]) & body
        C.set(d, 2, MO)
    tl = C.limb([P((-34, -8)), P((-41, -5 - stretch * 5)), P((-44, 2 - stretch * 9))], [4, 3.4, 1.2]) & ~body; C.paint(tl, MO, steps=[1, 2, 3], mix=0.2)      # 1.18.0: a short tail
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
    leg4(C, HI, add(hp, (2, 5)), ft[3][0], False, LH, (11.0, 7.4, 4.2), hoof=HO, fold=ft[3][1]); leg4(C, HI, add(sh, (-3, 5)), ft[2][0], True, LF, (9.5, 6.0, 4.0), hoof=HO, fold=ft[2][1])
    skull_head(C, fm, nk_top, hd, hurt, jaw)
    antlers(C, fm, add(nk_top, rot((2, -7), hd)), hd * 0.5 + 0.05, k=0.9)
    top_light(C, [HI, MO])
    return C.image()


def draw_front(fm, C, view, gait, glow, by=0.0, low=0.0, run=None, rear=0.0, jaw=0.0, sway=0.0, hurt=False):
    HI, MO, BN, GL, HO = fm['hide'], fm['moss'], fm['bone'], fm['glow'], fm['hoof']; cx = 72; back = view == 'back'
    if run is not None: a_ = 2 * math.pi * run; by += -4 - 4 * math.sin(a_); low = max(low, 0.55)
    if rear: by -= 9 * rear
    cy = 82 + by
    C.body_light(C.ell(cx, cy, 22, 22), flat=0.2, top=0.3)
    for sgn in (-1, 1):
        for fr, dx, rr in ((False, 13, (6, 4.5, 3)), (True, 10, (7, 5, 3.4))):
            lift = 0.0; fd = 0.0
            if gait is not None: _, lift = step(gait - (0.25 if fr else 0.0) - (0.5 if sgn > 0 else 0.0), 9, 0.62, 8)
            if run is not None: _, lift = step(run - (0.46 if fr else 0.0) - (0.12 if sgn > 0 else 0.0), 9, 0.3, 20)
            if rear and fr != back and fr: lift = max(lift, (30 if sgn > 0 else 24) * rear)
            fy = G - 2 - lift - (0 if fr != back else 4) * (0 if run is None else 1); top = (cx + sgn * dx, 86 + by); kn = (cx + sgn * (dx + 1 + lift * .16), (top[1] + fy) / 2 - 1 + lift * .12)
            m = C.limb([top, kn, (cx + sgn * (dx + 2), fy - 2)], list(rr)) & (C.yy < C.S - 3)
            C.paint(m, HI, steps=[1, 1, 2] if fr == back else [1, 2, 3], mix=0.3)
            h = C.ell(cx + sgn * (dx + 2), fy - .5, 3.6, 2.2 + min(1.6, lift * .1)) & (C.yy < C.S - 3); C.paint(h, HO, steps=[1, 2], mix=0.0)
    body = C.ell(cx, cy, 22, 22); C.paint(body, HI, steps=[1, 2, 3, 4], mix=0.5, pw=1.2)
    if back:
        C.paint(body & C.ell(cx, cy - 8, 14, 14), MO, steps=[2, 3, 4], mix=0.5, edge=False)
        C.paint(C.limb([(cx, cy + 14), (cx + 2 + sway * 3, cy + 23)], [4, 1.8]), HI, steps=[2, 3], mix=0.0)
        nk_top = (cx + sway * 2, 54 + by + low * 16)
    else:
        cg = C.ell(cx, 90 + by, 12, 13) & body; C.flat(cg, R(['ink:0']), 0)
        C.flat(cg & C.ell(cx, 91 + by, 8, 8), GL, 1 + int(glow > 0.6), glow=True); C.flat(cg & C.ell(cx, 91 + by, 3.5, 3.5), GL, 4, glow=True)
        for k in range(5):
            y = 82 + by + k * 4; rib = (C.cap((cx - 12, y), (cx - 2, y + 2), 1.1) | C.cap((cx + 12, y), (cx + 2, y + 2), 1.1)) & C.ell(cx, 90 + by, 13, 14)
            C.paint(rib, BN, steps=[2, 3], mix=0.0, edge=False)
        nk_top = (cx + sway * 5, 50 + by + low * 34)
    nk = C.limb([(cx, 70 + by), nk_top], [10, 8]); C.paint(nk, HI, steps=[1, 2, 3, 4], mix=0.5)
    for sgn in (-1, 1):
        b = (nk_top[0] + sgn * 6, nk_top[1] - 10)
        pts = [b, (b[0] + sgn * 8, b[1] - 8), (b[0] + sgn * 20, b[1] - 16), (b[0] + sgn * 34, b[1] - 20)]
        m = C.limb(pts, [2.6, 2.2, 1.8, 0.8])
        for i, (u, dx, dy) in enumerate(((1, 2, -12), (2, 4, -14), (3, 2, -10), (2, 10, 2))):
            p = pts[u]; m |= C.limb([p, (p[0] + sgn * dx, p[1] + dy)], [1.6, 0.6])
        C.paint(m, BN, steps=[1, 2, 3, 4], mix=0.3, k=0.6)
        for j in (1, 2):
            p = pts[j]; C.paint(C.limb([p, add(p, (0, 6)), add(p, (-sgn, 9))], [2.2, 1.6, 0.8]) & ~C.op.copy(), MO, steps=[2, 3, 4], mix=0.0)
        blade(C, HI, (nk_top[0] + sgn * 7, nk_top[1] - 4), (nk_top[0] + sgn * 15, nk_top[1] - 8), 2.2)
    if back:
        hb = C.ell(nk_top[0], nk_top[1] - 4, 9, 8); C.paint(hb, HI, steps=[1, 2, 3, 4], mix=0.4)
    else:
        x_ = nk_top[0]; f_ = 1 - low * 0.12
        if jaw: C.flat(C.ell(x_, nk_top[1] + 14 + jaw * 3, 4, 3 + jaw * 3), R(['ink:0']), 0); C.paint(C.blob([(x_ - 4, nk_top[1] + 14 + jaw * 5), (x_ + 4, nk_top[1] + 14 + jaw * 5), (x_ + 2, nk_top[1] + 19 + jaw * 5), (x_ - 2, nk_top[1] + 19 + jaw * 5)], 1), BN, steps=[1, 2, 3], mix=0.4)
        sk = C.blob([(x_ - 8, nk_top[1] - 10), (x_ + 8, nk_top[1] - 10), (x_ + 6, nk_top[1] + 6), (x_ + 3, nk_top[1] + 14 * f_), (x_ - 3, nk_top[1] + 14 * f_), (x_ - 6, nk_top[1] + 6)], 2)
        C.paint(sk, BN, steps=[1, 2, 3, 4], mix=0.4)
        for sgn in (-1, 1): eye(C, GL, x_ + sgn * 4, nk_top[1] - 3, 2.0, 0.9 if hurt else 2.2, sock=BN, sock_step=0, socket=1.8, hot=5)
        C.set(C.ell(x_, nk_top[1] + 11 * f_, 2.5, 1.2) & sk, 0, BN)
    top_light(C, [HI, MO])
    return C.image()


def frames(fm):
    """Its own sheet: twenty-five pictures, as every creature's (Creature.STEPS)."""
    D = lambda **k: draw(fm, **k); q = lambda i: i / 8.0; bob = lambda i: (-1, 0, 1, 0)[i % 4]
    side = [D(gait=q(i), by=bob(i), head=0.04 * bob(i)) for i in range(8)]
    fr = [D(view=v, gait=i / 4.0, by=(0, -1)[i % 2], sway=(0.3, 0, -0.3, 0)[i]) for v in ('front', 'back') for i in range(4)]
    return [D(), D(by=1, glow=0.7), side[0], side[2], side[4], side[6],
            D(head=0.5, paw=1.0, glow=0.7, bx=-2), D(head=0.9, run=0.62, glow=1.0, bx=2), D(rear=0.38, hurt=True, glow=0.2, bx=-2), D(head=1.0, glow=0.9, bx=-4, by=2), D(head=0.3, gait=0.1, glow=0.6, bx=2),
            fr[0], fr[2], fr[4], fr[6], side[1], side[3], side[5], side[7], fr[1], fr[5],
            D(view='front', low=0.7, glow=0.9, by=1), D(view='front', low=1.0, glow=1.0, run=0.6), D(view='back', low=0.8, glow=0.9, by=1), D(view='back', low=1.0, run=0.6)]


if __name__ == '__main__':
    main('boss_hollow_stag', frames, FORMS)
