"""1.0: THE STORM SENTINEL (144 px frames): the last guard left by riders who are long gone.

A warhorse and its rider, both of them armour and nothing else. The horse is barded in plate from its spiked faceplate to its tail,
a tattered blue caparison hanging from its back; the rider is an empty suit sitting tall, its visor a slit of storm-light. Where the
plates part, lightning shows through instead of flesh. The rider carries a lance with a torn pennant; when it charges it lowers the
lance level and the lightning runs down it to the point.

Frames (the game's): 0-1 standing, the horse stamping; 2-5 the walk; 6 the lance coming down, the horse pawing; 9 the lance level,
crackling; 7 the charge at full gallop; 10 pulling up; 8 hurt, the horse rearing; 11-12 toward you; 13-14 away."""
import math
import numpy as np
from art101_rig import Canvas, R, shift, forms, rot, add, lerp, blade, eye, seams, top_light, main
from art281_kit import step, leg4, WALK4, GALLOP4

S = 144; G = 141.0
FORMS = forms(dict(arm=['ink:0', 'iron:0', 'iron:1', 'iron:2', 'steel:2', 'steel:3', 'steel:5'],
                   under=['ink:0', 'coal:1', 'coal:2', 'coal:3', 'coal:4'],
                   cloth=['ink:0', 'cloth_navy:0', 'cloth_navy:1', 'cloth_navy:2', 'cloth_navy:3', 'cloth_navy:4'],
                   trim=['ink:1', 'gold:0', 'gold:1', 'gold:2', 'gold:3', 'gold:4'],
                   glow=['cloth_navy:1', 'magic_blue:1', 'magic_blue:2', 'magic_blue:3', 'magic_blue:4', 'foam:2']),
              ['', 'Wildmark', 'Pale', 'Bloom', 'Gilded'], dict(arm='main', cloth='dark', glow='glow', trim='accent'))
WOOD = R(['ink:0', 'wood_dark:1', 'wood_dark:2', 'wood:2', 'wood:3'])


def bolt(C, glow, a, b, seed, lvl=3, w=0.5):
    rng = np.random.RandomState(seed); pts = [a]
    for i in range(1, 6):
        p = lerp(a, b, i / 6); pts.append((p[0] + (rng.rand() - 0.5) * 4, p[1] + (rng.rand() - 0.5) * 4))
    pts.append(b)
    for i in range(len(pts) - 1): C.flat(C.cap(pts[i], pts[i + 1], w) & ~C.op.copy(), glow, lvl, glow=True)


def sky_bolt(C, GL, tip, seed, k=1.0):
    """Lightning out of the sky to the point of the lance."""
    rng = np.random.RandomState(seed); pts = [tip]; n = 7; x = tip[0]; hi = min(56.0 * k, tip[1] + 60.0)
    if hi < 8: return
    for i in range(1, n + 1): x += (rng.rand() - .5) * 15; pts.append((x, tip[1] - i * hi / n))
    for i in range(n): w = 1.7 * (1 - i / n) + .3; C.flat(C.cap(pts[i], pts[i + 1], w + 1.0), GL, 2, glow=True)
    for i in range(n): w = 1.2 * (1 - i / n) + .2; C.flat(C.cap(pts[i], pts[i + 1], w), GL, 4 if i > 3 else 5, glow=True)
    for i in ((2, 4) if hi > 40 else ()): q = add(pts[i], ((-1 if i == 2 else 1) * 11, -7)); C.flat(C.cap(pts[i], q, .6), GL, 3, glow=True); C.flat(C.cap(q, add(q, ((-1 if i == 2 else 1) * 4, -7)), .4), GL, 2, glow=True)
    C.flat(C.ell(*tip, 5, 5) & ~C.ell(*tip, 3.6, 3.6), GL, 3, glow=True); C.flat(C.ell(*tip, 2.6, 2.6), GL, 5, glow=True)
def sparks(C, GL, at, n, r, seed, lvl=4):
    rng = np.random.RandomState(seed)
    for k in range(n):
        a = 6.283 * (k + rng.rand() * .6) / n; p = add(at, (math.cos(a) * r * .55, math.sin(a) * r * .4)); q = add(at, (math.cos(a + .2) * r, math.sin(a + .2) * r * .75)); C.flat(C.cap(p, q, .6) & (C.yy < G), GL, lvl, glow=True)
def helm(C, fm, T, hurt, dark=False):
    AR, GL, CL = fm['arm'], fm['glow'], fm['cloth']
    hm = C.poly([T(p) for p in ((-6, -24), (-6, -34), (-1, -38), (6, -36), (7, -26))]); C.paint(hm, AR, steps=[2, 3, 4, 5], mix=0.5)
    C.flat(C.cap(T((0, -30)), T((7, -30)), 1.0) & hm, GL if not dark else R(['ink:0'] * 6), 4 if not hurt else 2, glow=not dark)


def draw(fm, view='side', bx=0.0, by=0.0, gait=None, run=None, lance=0.0, rear=0.0, hurt=False, glow=0.4, paw=0.0, pitch=0.0, sky=0.0, thrust=0.0, nod=0.0, lean=0.0, feet=None, far_feet=None,
         sway=0.0, la=None, apart=0.0, bolt_=0, dead=False, spark=0.0):
    """gait: how far through a walking stride, run: through a gallop's. lance: from upright (0) to level (1); la: its angle itself. sky: the lance held up to the
    sky (1), bolt_: with lightning coming down to it. lean: the rider's (forward above 0). nod: the horse's head, down. apart: the empty suit coming to pieces."""
    C = Canvas(S); AR, UN, CL, TR, GL = fm['arm'], fm['under'], fm['cloth'], fm['trim'], fm['glow']
    if view != 'side': return draw_front(fm, C, view, gait, glow, by=by, run=run, rear=rear, lance=lance, sky=sky, nod=nod, sway=sway, hurt=hurt, bolt_=bolt_, spark=spark, bx=bx)
    st = 0.0
    if run is not None: a_ = 2 * math.pi * run; by += 1.0 - 4.4 * math.cos(a_ - 0.6 + math.pi) * 0.8; pitch += 0.10 * math.sin(a_ + 0.35); st = 1.0
    cx, cy = 60 + bx - rear * 5, 92 + by - rear * 14; tilt = rear * .66 + pitch
    P = lambda o: add((cx, cy), rot(o, tilt)); sh = P((23, 0)); hp = P((-23, 0)); wv = 2 * math.pi * (run if run is not None else (gait or 0.0))
    C.body_light(C.ell(cx, cy - 10, 34, 30), flat=0.25, top=0.3)
    g = G - 2; LF, LH = (20, 20, 8), (18, 17, 16); base = [(60 + 26, g), (60 - 24, g), (60 + 22, g), (60 - 20, g)]; ft = []       # far fore, far hind, near fore, near hind
    for i in range(4):
        fr = i % 2 == 0; x, y = base[i]; x += bx * (0 if run is None else 1); fd = 0.0
        if gait is not None: d, h = step(gait - WALK4[i], 9.0, 0.62, 8.0); x += d; y -= h; fd = h / 8.0 * 0.8
        if run is not None: d, h = step(run - GALLOP4[i], 25.0, 0.30, 20.0); x += d + (4 if fr else -2); y -= h; fd = min(1.0, h / 14.0)
        if fr and rear: k = min(1.0, rear * 1.4); q = P((39 + (6 if i else 0), 18 - 8 * (i == 0))); x, y = x + (q[0] - x) * k, y + (q[1] - y) * k; fd = k
        if paw and i == 2: x += 9 - 16 * (1 - paw); y -= 12 * paw; fd = paw * 0.7
        ft.append(((x, y), fd))
    for lst, o_ in ((far_feet, 0), (feet, 2)):
        if lst is not None:
            for k in range(2): ft[o_ + k] = (lst[k][:2], lst[k][2] if len(lst[k]) > 2 else 0.0)
    leg4(C, UN, add(hp, (2, 2)), ft[1][0], False, LH, (7.0, 5.0, 3.0), far=True, hoof=UN, fold=ft[1][1]); leg4(C, UN, add(sh, (3, 2)), ft[0][0], True, LF, (6.4, 4.4, 3.0), far=True, hoof=UN, fold=ft[0][1])
    tl = C.limb([P((-31, -6)), P((-41 - st * 3, -1 - st * 5)), P((-46 - st * 8, 13 - st * 13 + math.sin(wv) * 3))], [4, 3, 1.4]); C.paint(tl, AR, steps=[1, 2, 3], mix=0.3)       # a tail of plates
    body = C.ell(cx, cy, 33, 15, -tilt); C.paint(body, AR, steps=[1, 2, 3, 4], mix=0.5)
    seams(C, body, AR, period=10, ang=-tilt, amp=0.5, origin=(cx, cy), lit=1)
    leg4(C, UN, add(hp, (2, 4)), ft[3][0], False, LH, (8.6, 6.0, 3.5), hoof=AR, fold=ft[3][1]); leg4(C, UN, add(sh, (-2, 4)), ft[2][0], True, LF, (7.8, 5.2, 3.4), hoof=AR, fold=ft[2][1])
    for i in (3, 2):                                                  # greaves on the near legs
        f_, fd = ft[i]; q = add(f_, rot((-1.5 + (fd * 4 if i == 2 else -fd * 3), -8), 0)); C.paint(C.limb([add(q, (0, -8)), q], [4.2, 3.8]) & (C.yy < G - 3), AR, steps=[1, 2, 3], mix=0.3)
    # the caparison, hanging over the tops of the legs, its torn hem blowing back as it runs
    hem = lambda k: math.sin(wv * 1.0 + k * .9) * (1.6 + st * 1.6) if (run is not None or gait is not None) else 0.0
    cap_ = C.poly([P((-28, -10)), P((18, -12)), P((22, 8)), P((14 - st * 3, 16)), P((-26 - st * 5, 14))])
    for k in range(8): cap_ |= C.tri(P((-26 + k * 6, 12)), P((-21 + k * 6, 12)), P((-24 + k * 6 - st * 6, 20 + (k % 2) * 3 + hem(k) - st * 2)))
    C.paint(cap_, CL, steps=[1, 2, 3, 4], mix=0.5)
    C.paint(cap_ & C.cap(P((-30, 9)), P((24, 9)), 1.6), TR, steps=[1, 2, 3], mix=0.3, edge=False)
    for k in range(3): C.paint(cap_ & C.cap(P((-12 + k * 3, -4 + k * 3)), P((-2 + k * 3, -4 + k * 3)), 0.8), TR, steps=[2, 3], mix=0.0, edge=False)       # a storm-cloud sign on the cloth: three bars
    # neck and the armored head, and along its crest a mane that is lightning
    fwd = st + thrust * .3; nk_top = P((38 + fwd * 7 - nod * 1, -26 + fwd * 11 + nod * 25 - rear * 3)); hd = 0.55 + fwd * 0.42 - rear * 0.45 + nod * .55 - tilt * .6; H = lambda o: add(nk_top, rot(o, -hd))
    if glow > .15 and not dead:
        for k in range(6):
            t = .12 + k * .16; r0 = lerp(P((15, -14)), add(nk_top, (-5, -4)), t); fl = math.sin(wv + k * 1.3) * 2; q = add(r0, (-9 - st * 6 - (k % 2) * 3, -5 + st * 3 + fl)); C.flat(C.limb([r0, add(r0, (-4, -5 + fl * .4)), q], [2.2, 1.5, .5]) & ~C.op.copy(), GL, 2 + (k % 2) + int(glow > .8), glow=True)
    nk = C.limb([P((22, -6)), nk_top], [10, 7]); C.paint(nk, AR, steps=[1, 2, 3, 4], mix=0.5)
    seams(C, nk, AR, period=5, ang=0.8 - nod * .8, amp=0, origin=nk_top)
    head = C.poly([H((-4, -6)), H((6, -6)), H((22, -3)), H((24, 4)), H((20, 7)), H((2, 6)), H((-4, 4))])
    C.paint(head, AR, steps=[2, 3, 4, 5], mix=0.45, flat=0.5)
    C.set(C.cap(H((8, -5)), H((22, 0)), 0.6) & head, 1, AR)
    blade(C, AR, H((8, -5)), H((11, -12)), 1.8)                        # the spike on its faceplate
    for e in (H((-2, -8)), H((2, -8))): blade(C, AR, e, add(e, rot((-2, -6), -hd)), 1.4)
    eye(C, GL if not dead else R(['ink:0'] * 6), *H((6, -1)), 2.2, 0.7 if hurt else 1.3, -hd, sock=AR, sock_step=0, socket=1.2, hot=5)
    C.flat(C.ell(*H((22, 4)), 1.2, 1.0), GL if not dead else R(['ink:0'] * 6), 3, glow=not dead)
    if (rear > .5 or nod < -.2) and not dead: C.flat(C.tri(H((14, 6)), H((23, 5)), H((20, 10))), R(['ink:0']), 0)
    if not dead:                                                      # lightning through the gaps in the plate
        for k, (a, b) in enumerate(((P((-16, 4)), P((-8, 12))), (P((10, 2)), P((16, 10))), (P((24, -4)), P((30, -14))))): C.flat(C.cap(a, b, 0.7) & C.op, GL, 3 + int(glow > 0.6), glow=True)
    # the rider: an empty suit sitting tall
    seat = P((-2, -14)); ra = -lean + tilt * .35; T = lambda o: add(seat, rot(o, ra))
    leg_r = C.limb([seat, add(seat, rot((6, 10), tilt)), add(seat, rot((4, 20), tilt * .7))], [4.5, 4, 3.4]); C.paint(leg_r, AR, steps=[2, 3, 4], mix=0.3)
    # the lance, and the arm that holds it
    a0 = -1.35 + lance * 1.35 if la is None else la; la_ = a0 - tilt * (.35 if la is None else 0)
    if sky: la_ = la_ + (-1.5 - la_) * sky
    gr = (12 + thrust * 10 - sky * 2, -10 - lance * 2 - sky * 34); grip = T(gr); tip = add(grip, (math.cos(la_) * 52, math.sin(la_) * 52)); butt = add(grip, (-math.cos(la_) * 18, -math.sin(la_) * 18))
    def lance_():
        C.paint(C.cap(butt, tip, 1.5), WOOD, steps=[2, 3, 4], mix=0.0)
        blade(C, AR, lerp(grip, tip, 0.84), tip, 2.8)
        pn = lerp(grip, tip, 0.7); bk_ = -9 - st * 7; f1 = math.sin(wv * 2) * 2
        flag = C.poly([pn, add(pn, (bk_ * .8, 1 + f1)), add(pn, (bk_ * 1.5, 5 - f1)), add(pn, (bk_ * .7, 8)), add(pn, (-math.cos(la_) * 10, -math.sin(la_) * 10))])
        C.paint(flag, CL, steps=[2, 3], mix=0.0)
        vam = C.poly([add(grip, rot(p, -la_)) for p in ((-2, -4.5), (8, -2), (8, 2), (-2, 4.5))]); C.paint(vam, AR, steps=[3, 4], mix=0.0)
    if apart: grip = (78 + bx, G - 4); la_ = .02; tip = add(grip, (46, 0)); butt = add(grip, (-24, 0)); lance_()
    pl_ = C.limb([T((-2, -37)), T((-10, -40 - st)), T((-18 - st * 3, -36 + st * 2 + math.sin(wv) * 2))], [2.6, 2.2, 1.0])
    if apart < .4: C.paint(pl_, CL, steps=[2, 3, 4], mix=0.0)
    tor = C.poly([T(p) for p in ((-8, 0), (-9, -18), (-4, -24), (8, -24), (10, -14), (6, 0))])
    C.paint(tor, AR, steps=[2, 3, 4, 5], mix=0.5, flat=0.4)
    C.set(C.cap(T((1, -22)), T((1, -2)), 0.6) & tor, 2, AR)
    C.paint(tor & C.cap(T((-10, -2)), T((8, -2)), 1.6), TR, steps=[1, 2, 3], mix=0.2, edge=False)
    if apart < .4: helm(C, fm, T, hurt, dead)
    else:                                                             # the helmet has rolled off, and there is nobody in it
        C.flat(C.ell(*T((2, -23)), 6, 2.4, -ra) & tor, R(['ink:0']), 0); h0 = (cx + 40, G - 6); helm(C, fm, lambda o: add(h0, rot((o[0], o[1] + 30), -1.9)), True, True); C.paint(C.limb([add(h0, (-8, -1)), add(h0, (-15, 2)), add(h0, (-20, 4))], [2.4, 2.0, 1.0]) & (C.yy < G), CL, steps=[2, 3], mix=0.0)
    if not apart: lance_()
    arm = C.limb([T((2, -20)), lerp(T((2, -20)), grip, .5) if sky > .4 else T((8 + thrust * 4, -11)), grip], [3.4, 3.0, 2.8]) if not apart else C.limb([T((2, -20)), T((10, -16)), T((14, -6))], [3.4, 3.0, 2.8]); C.paint(arm, AR, steps=[2, 3, 4], mix=0.3)
    blade(C, AR, T((2, -21)), T((9, -28)), 3.0)                       # the spike on his shoulder, over the arm
    C.paint(C.ell(*T((3, -20)), 4.6, 4.0), AR, steps=[2, 3, 4], mix=0.3)
    if not apart and not dead:
        if lance > 0.6 or glow > 0.7:
            for q in range(1 + int(glow > .9)): bolt(C, GL, lerp(grip, tip, 0.3), tip, 3 + q * 7 + int(spark * 5), 3 + int(glow > 0.8), .6 + q * .1)
            if not sky: bolt(C, GL, tip, add(tip, (6, -5)), 5, 4)
        if bolt_: sky_bolt(C, GL, tip, bolt_)
        if spark: sparks(C, GL, tip, 7, 9 + spark * 8, int(spark * 10) + 2, 4)
    top_light(C, [AR, CL])
    return C.image()


def draw_front(fm, C, view, gait, glow, by=0.0, run=None, rear=0.0, lance=0.0, sky=0.0, nod=0.0, sway=0.0, hurt=False, bolt_=0, spark=0.0, bx=0.0):
    AR, UN, CL, TR, GL = fm['arm'], fm['under'], fm['cloth'], fm['trim'], fm['glow']; cx = 72.0 + bx; back = view == 'back'; wv = 2 * math.pi * (run if run is not None else (gait or 0.0))
    if run is not None: by += -4 - 4 * math.sin(wv); nod = max(nod, .5)
    if rear: by -= 10 * rear
    C.body_light(C.ell(cx, 84 + by, 26, 36), flat=0.25, top=0.3)
    for hind in (True, False):                                        # the pair farther from us first
        fr = (not hind) if not back else hind
        if back: fr = hind
        for sgn in (-1, 1):
            lift = 0.0
            if gait is not None: _, lift = step(gait - (0.25 if fr else 0.0) - (0.5 if sgn > 0 else 0.0), 9, 0.62, 7)
            if run is not None: _, lift = step(run - (0.46 if fr else 0.0) - (0.12 if sgn > 0 else 0.0), 9, 0.3, 18)
            if rear and fr: lift = max(lift, (34 if sgn > 0 else 27) * rear)
            far = hind; dx = 12 if far else 9.5; fy = G - 2 - lift - (4 if far else 0); top = (cx + sgn * dx, 100 + by); kn = (cx + sgn * (dx + 2 + lift * .16), (top[1] + fy) / 2 - 1 + lift * .10)
            m = C.limb([top, kn, (cx + sgn * (dx + 2), fy - 2)], [6.6, 4.6, 3.4]) & (C.yy < G - 1); C.paint(m, UN, steps=[1, 1, 2] if far else [1, 2, 3], mix=0.3)
            if not far: C.paint(C.limb([lerp(kn, (cx + sgn * (dx + 2), fy - 2), .35), (cx + sgn * (dx + 2), fy - 5)], [4.4, 4.0]) & (C.yy < G - 1), AR, steps=[1, 2, 3], mix=0.3)
            C.paint(C.ell(cx + sgn * (dx + 2), fy - .5, 4, 2.4 + min(1.6, lift * .08)) & (C.yy < G - 1), AR if not far else UN, steps=[2, 3], mix=0.0)
    body = C.ell(cx, 92 + by, 20, 17); C.paint(body, AR, steps=[1, 2, 3, 4], mix=0.5)
    cap_ = C.poly([(cx - 24, 82 + by), (cx + 24, 82 + by), (cx + 25, 102 + by), (cx - 25, 102 + by)])
    for k in range(10): cap_ |= C.tri((cx - 25 + k * 5, 101 + by), (cx - 21 + k * 5, 101 + by), (cx - 23 + k * 5 + math.sin(wv + k) * (1.4 if (run is not None or gait is not None) else 0), 107 + (k % 2) * 3 + by - (rear * 3)))
    C.paint(cap_, CL, steps=[1, 2, 3, 4], mix=0.5)
    if back: tl = C.limb([(cx, 96 + by), (cx + 2 + math.sin(wv) * 2, 112 + by), (cx - 2 + math.sin(wv - .8) * 4, 124 + by * .5 - (6 if run is not None else 0))], [4, 3, 1.4]); C.paint(tl, AR, steps=[1, 2, 3], mix=0.3)
    # 1.0.1: the rider, drawn whole and in order: legs down the horse's flanks outside the caparison, his body, his lance arm; seen from the front the horse's neck and head come last, in front of him, as they would.
    seat = (cx + sway * 3, (72 if not back else 78) + by); ws = 1 if back else -1; lx = seat[0] + ws * 17; hand = (lx, seat[1] - 6)
    if sky: hand = (lx - ws * 3, seat[1] - 6 - 30 * sky); lx = hand[0]
    level = lance > .5
    def lance_():                                                     # the lance in his right hand: on our left as he rides at us
        if level and back:                                            # held level, away from us: only its butt shows, under his arm
            C.paint(C.cap((lx - ws * 2, seat[1] - 8), (lx + ws * 2, seat[1] + 6), 1.8), WOOD, steps=[2, 3, 4], mix=0.0); return None
        if level:                                                     # held level, at us: short, and its point the nearest thing there is
            t = (cx + ws * 6, seat[1] + 34); C.paint(C.limb([(lx, seat[1] - 6), t], [1.5, 2.6]), WOOD, steps=[2, 3, 4], mix=0.0); C.paint(C.ell(lx, seat[1] - 5, 5.4, 5.0), AR, steps=[2, 3, 4], mix=0.3)
            C.paint(C.poly([add(t, p) for p in ((-ws * 1, -9), (5, 0), (0, 12), (-5, 0))]), AR, steps=[3, 4, 5], mix=0.4); C.flat(C.ell(t[0], t[1] + 2, 1.6, 2.4), GL, 5, glow=True)
            if glow > .7: sparks(C, GL, t, 7, 12, 4 + int(wv), 4)
            return t
        t = (lx + ws * 1, hand[1] - 56); C.paint(C.cap((lx, hand[1] + 28), (lx + ws * 1, hand[1] - 52), 1.5), WOOD, steps=[2, 3, 4], mix=0.0)
        blade(C, AR, (lx + ws * 0.9, hand[1] - 44), t, 2.8)
        C.paint(C.poly([(lx + ws * 2, hand[1] - 38), (lx + ws * 14, hand[1] - 34 + math.sin(wv) * 2), (lx + ws * 2, hand[1] - 30)]), CL, steps=[2, 3], mix=0.0); return t
    for sgn in (-1, 1):
        leg = C.limb([(seat[0] + sgn * 8, seat[1] + 2), (cx + sgn * 24, seat[1] + 10), (cx + sgn * 26, seat[1] + 26)], [4.4, 4.0, 3.6])
        C.paint(leg, AR, steps=[1, 2, 3, 4], mix=0.4)
        C.paint(C.ell(cx + sgn * 26, seat[1] + 29, 4.4, 2.6), TR, steps=[1, 2, 3], mix=0.0)      # foot in the stirrup
    dn = 3 * nod if run is not None else 0.0; W = lambda x, y: (seat[0] + x + sway * (-y) * .16, seat[1] + y + dn)
    tor = C.poly([W(*p) for p in ((-10, 2), (-11, -18), (-6, -24), (6, -24), (11, -18), (10, 2))])
    C.paint(tor, AR, steps=[2, 3, 4, 5], mix=0.5, flat=0.4)
    for sgn in (-1, 1): blade(C, AR, W(sgn * 9, -22), W(sgn * 16, -28), 3.0)
    hm = C.poly([W(*p) for p in ((-6, -24), (-6, -34), (0, -38), (6, -34), (6, -24))])
    C.paint(hm, AR, steps=[2, 3, 4, 5], mix=0.5)
    if not back: C.flat(C.cap(W(-4, -30), W(4, -30), 1.0), GL, 4 if not hurt else 2, glow=True)
    C.paint(C.limb([W(0, -37), W(-3 + math.sin(wv) * 2, -44)], [2.6, 1.4]), CL, steps=[2, 3, 4], mix=0.0)
    tip = lance_() if back or not level else None
    if level and not back: pass
    arm = C.limb([W(ws * 10, -20), W(ws * 15, -12) if not sky else lerp(W(ws * 10, -20), hand, .5), hand], [3.8, 3.4, 3.0]); C.paint(arm, AR, steps=[2, 3, 4], mix=0.3)
    C.paint(C.ell(*hand, 3.2, 2.8), AR, steps=[2, 3], mix=0.0)
    if back:                                                          # from behind, the other hand on the reins shows at his side
        h2 = W(-ws * 9, -2); C.paint(C.limb([W(-ws * 10, -20), W(-ws * 13, -10), h2], [3.6, 3.2, 3.0]), AR, steps=[2, 3, 4], mix=0.3)
    else:                                                             # the horse's neck and long face in front of him, its ears up
        nd = by + nod * 20 - rear * 2; nk = C.limb([(cx, 88 + by), (cx + sway * 2, 72 + nd)], [9, 7]); C.paint(nk, AR, steps=[1, 2, 3, 4], mix=0.5); hx = cx + sway * 4
        if glow > .15:
            for sgn in (-1, 1):
                for k in range(3): q = (hx + sgn * 5, 60 + nd + k * 7); C.flat(C.limb([q, add(q, (sgn * (6 + k % 2 * 3), -3 + math.sin(wv + k) * 2))], [1.8, .5]) & ~C.op.copy(), GL, 2 + k % 2, glow=True)
        head = C.blob([(hx - 6, 54 + nd), (hx + 6, 54 + nd), (hx + 8, 64 + nd), (hx + 6, 78 + nd), (hx + 6, 88 + nd), (hx - 6, 88 + nd), (hx - 6, 78 + nd), (hx - 8, 64 + nd)], 1)
        C.paint(head, AR, steps=[2, 3, 4, 5], mix=0.45, flat=0.4)
        C.paint(head & (C.yy > 78 + nd), UN, steps=[1, 2, 3], mix=0.3, edge=False)                     # the dark muzzle
        for sgn in (-1, 1):
            C.flat(C.ell(hx + sgn * 3, 85 + nd, 1.0, 1.2) & head, R(['ink:0']), 0)                     # nostrils
            eye(C, GL, hx + sgn * 6.5, 63 + nd, 1.3, 1.4 if not hurt else .7, sock=AR, sock_step=0, socket=1.0, hot=5)
            blade(C, AR, (hx + sgn * 4, 56 + nd), (hx + sgn * 6, 45 + nd), 1.8)
        C.set(C.cap((hx, 56 + nd), (hx, 76 + nd), 1.0) & head, 5, AR)                                  # the blaze of its chanfron
        if level: tip = lance_()
    if tip is not None:
        if bolt_: sky_bolt(C, GL, tip, bolt_)
        if spark: sparks(C, GL, tip, 7, 9 + spark * 8, int(spark * 10) + 2, 4)
    top_light(C, [AR, CL])
    return C.image()


def frames(fm):
    """Its own sheet: twenty-five pictures, as every creature's (Creature.STEPS)."""
    D = lambda **k: draw(fm, **k); side = [D(gait=i / 8.0, by=(1, 0, -1, 0)[i % 4], nod=0.10 * math.sin(i * .785), glow=(.4, .5)[i % 2]) for i in range(8)]; fr = [D(view=v, gait=i / 4.0, by=(0, -1)[i % 2], glow=(.4, .6)[i % 2]) for v in ('front', 'back') for i in range(4)]
    return [D(), D(by=1, glow=0.5, nod=.05), side[0], side[2], side[4], side[6],
            D(lance=0.5, paw=1.0, glow=0.6, nod=.15), D(lance=1.0, glow=1.0, thrust=1.0, bx=4, lean=.2), D(rear=0.6, hurt=True, glow=0.2, by=2), D(lance=1.0, glow=0.9, nod=.2), D(lance=0.4, glow=0.5, thrust=.2),
            fr[0], fr[2], fr[4], fr[6], side[1], side[3], side[5], side[7], fr[1], fr[5],
            D(view='front', rear=.5, glow=.8), D(view='front', lance=1.0, glow=1.0, by=2, nod=.3), D(view='back', rear=.5, glow=.8), D(view='back', lance=1.0, glow=1.0, by=2)]


if __name__ == '__main__':
    main('boss_steppe', frames, FORMS)
