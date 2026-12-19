"""1.0: THE STORM SENTINEL (144 px frames): the last guard left by riders who are long gone.

A warhorse and its rider, both of them armour and nothing else. The horse is barded in plate from its spiked faceplate to its tail,
a tattered blue caparison hanging from its back; the rider is an empty suit sitting tall, its visor a slit of storm-light. Where the
plates part, lightning shows through instead of flesh. The rider carries a lance with a torn pennant; when it charges it lowers the
lance level and the lightning runs down it to the point.

Frames (the game's): 0-1 standing, the horse stamping; 2-5 the walk; 6 the lance coming down, the horse pawing; 9 the lance level,
crackling; 7 the charge at full gallop; 10 pulling up; 8 hurt, the horse rearing; 11-12 toward you; 13-14 away."""
import math
import numpy as np
from art101_rig import Canvas, R, shift, forms, rot, add, lerp, blade, eye, seams, top_light, main, quad_leg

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


def draw(fm, view='side', bx=0.0, by=0.0, gait=0.0, gallop=0.0, lance=0.0, rear=0.0, hurt=False, glow=0.4, paw=0.0):
    C = Canvas(S); AR, UN, CL, TR, GL = fm['arm'], fm['under'], fm['cloth'], fm['trim'], fm['glow']
    if view != 'side': return draw_front(fm, C, view, gait, glow)
    tilt = rear * 0.4 - gallop * 0.04
    cx, cy = 60 + bx, 92 + by - rear * 6
    P = lambda o: add((cx, cy), rot(o, tilt))
    sh = P((24, 0)); hp = P((-22, 0))
    C.body_light(C.ell(cx, cy - 10, 34, 30), flat=0.25, top=0.3)
    sw = math.sin(gait) * 8; st = gallop * 14
    # far legs
    quad_leg(C, UN, sh, (sh[0] + 4 - sw + st, G - 2 - rear * 10), True, (6, 4.5, 3.2), far=True, hoof=UN, lift=max(0, math.sin(gait)) * 4 + gallop * 6)
    quad_leg(C, UN, hp, (hp[0] - 2 + sw - st, G - 2), False, (7, 5, 3.2), far=True, hoof=UN, lift=max(0, -math.sin(gait)) * 4)
    # tail of plates
    tl = C.limb([P((-32, -6)), P((-42, 0)), P((-46, 14 - gallop * 10))], [4, 3, 1.4]); C.paint(tl, AR, steps=[1, 2, 3], mix=0.3)
    # the body: barded in plate, the caparison hanging over it
    body = C.ell(cx, cy, 33, 15, -tilt); C.paint(body, AR, steps=[1, 2, 3, 4], mix=0.5)
    seams(C, body, AR, period=10, ang=-tilt, amp=0.5, origin=(cx, cy), lit=1)
    cap_ = C.poly([P((-28, -10)), P((18, -12)), P((22, 8)), P((14, 16)), P((-26, 14))])
    for k in range(8): cap_ |= C.tri(P((-26 + k * 6, 12)), P((-22 + k * 6, 12)), P((-24 + k * 6 + gallop * -2, 19 + (k % 2) * 3)))
    C.paint(cap_, CL, steps=[1, 2, 3, 4], mix=0.5)
    C.paint(cap_ & C.cap(P((-30, 9)), P((24, 9)), 1.6), TR, steps=[1, 2, 3], mix=0.3, edge=False)
    for k in range(3):                                                # a storm-cloud sign on the cloth: three bars
        C.paint(cap_ & C.cap(P((-12 + k * 3, -4 + k * 3)), P((-2 + k * 3, -4 + k * 3)), 0.8), TR, steps=[2, 3], mix=0.0, edge=False)
    # neck and the armoured head
    nk_top = P((38 + gallop * 6, -26 + gallop * 10 - rear * 4))
    nk = C.limb([P((22, -6)), nk_top], [10, 7]); C.paint(nk, AR, steps=[1, 2, 3, 4], mix=0.5)
    seams(C, nk, AR, period=5, ang=0.8, amp=0, origin=nk_top)
    mane = C.limb([P((20, -10)), lerp(P((20, -10)), nk_top, 0.6), add(nk_top, (-4, -2))], [3, 3, 2]) & ~C.op.copy() | (nk & C.limb([P((18, -12)), nk_top], [3, 2]))
    hd = 0.55 + gallop * 0.5 - rear * 0.5
    H = lambda o: add(nk_top, rot(o, -hd))
    head = C.poly([H((-4, -6)), H((6, -6)), H((22, -3)), H((24, 4)), H((20, 7)), H((2, 6)), H((-4, 4))])
    C.paint(head, AR, steps=[2, 3, 4, 5], mix=0.45, flat=0.5)
    C.set(C.cap(H((8, -5)), H((22, 0)), 0.6) & head, 1, AR)
    blade(C, AR, H((8, -5)), H((11, -12)), 1.8)                        # the spike on its faceplate
    for e in (H((-2, -8)), H((2, -8))): blade(C, AR, e, add(e, rot((-2, -6), -hd)), 1.4)
    eye(C, GL, *H((6, -1)), 2.2, 0.7 if hurt else 1.3, -hd, sock=AR, sock_step=0, socket=1.2, hot=5)
    C.flat(C.ell(*H((22, 4)), 1.2, 1.0), GL, 3, glow=True)
    # lightning through the gaps in the plate
    for k, (a, b) in enumerate(((P((-16, 4)), P((-8, 12))), (P((10, 2)), P((16, 10))), (P((24, -4)), P((30, -14))))):
        C.flat(C.cap(a, b, 0.7) & C.op, GL, 3 + int(glow > 0.6), glow=True)
    # the rider: an empty suit sitting tall
    seat = P((-2, -14))
    leg_r = C.limb([seat, add(seat, (6, 10)), add(seat, (4, 20))], [4.5, 4, 3.4]); C.paint(leg_r, AR, steps=[2, 3, 4], mix=0.3)
    tor = C.poly([add(seat, p) for p in ((-8, 0), (-9, -18), (-4, -24), (8, -24), (10, -14), (6, 0))])
    C.paint(tor, AR, steps=[2, 3, 4, 5], mix=0.5, flat=0.4)
    C.set(C.cap(add(seat, (1, -22)), add(seat, (1, -2)), 0.6) & tor, 2, AR)
    C.paint(tor & C.cap(add(seat, (-10, -2)), add(seat, (8, -2)), 1.6), TR, steps=[1, 2, 3], mix=0.2, edge=False)
    hm = C.poly([add(seat, p) for p in ((-6, -24), (-6, -34), (-1, -38), (6, -36), (7, -26))])
    C.paint(hm, AR, steps=[2, 3, 4, 5], mix=0.5)
    C.flat(C.cap(add(seat, (0, -30)), add(seat, (7, -30)), 1.0) & hm, GL, 4 if not hurt else 2, glow=True)
    plume = C.limb([add(seat, (-2, -37)), add(seat, (-10, -40)), add(seat, (-18, -36 + gallop * 4))], [2.6, 2.2, 1.0]); C.paint(plume, CL, steps=[2, 3, 4], mix=0.0)
    blade(C, AR, add(seat, (4, -22)), add(seat, (12, -28)), 3.0)       # pauldron spike
    # the lance and the arm that holds it
    grip = add(seat, (12, -10))
    la = -1.35 + lance * 1.35 + rear * 0.3                             # angle from level (0) to nearly upright
    tip = add(grip, (math.cos(la) * 52, math.sin(la) * 52)); butt = add(grip, (-math.cos(la) * 18, -math.sin(la) * 18))
    C.paint(C.cap(butt, tip, 1.5), WOOD, steps=[2, 3, 4], mix=0.0)
    vam = C.poly([add(grip, rot(p, -la)) for p in ((-2, -4.5), (8, -2), (8, 2), (-2, 4.5))]); C.paint(vam, AR, steps=[3, 4], mix=0.0)
    blade(C, AR, lerp(grip, tip, 0.86), tip, 2.4)
    pn = lerp(grip, tip, 0.7)
    flag = C.poly([pn, add(pn, (-math.sin(la) * 9 - 8, math.cos(la) * 9 + 2)), add(pn, (-12, 6)), add(pn, (-math.cos(la) * 10, -math.sin(la) * 10))])
    C.paint(flag, CL, steps=[2, 3], mix=0.0)
    arm = C.limb([add(seat, (2, -20)), add(seat, (8, -12)), grip], [3.4, 3.0, 2.8]); C.paint(arm, AR, steps=[2, 3, 4], mix=0.3)
    if lance > 0.6 or glow > 0.7:
        bolt(C, GL, lerp(grip, tip, 0.4), tip, 3, 3 + int(glow > 0.8)); bolt(C, GL, tip, add(tip, (6, -5)), 5, 4)
    # near legs
    quad_leg(C, UN, add(sh, (-2, 4)), (sh[0] + 2 + sw + st * 1.3 - rear * 6, G - 2 - rear * 34), True, (7, 5, 3.4), hoof=AR, lift=max(0, -math.sin(gait)) * 4 + paw * 8 + gallop * 8)
    quad_leg(C, UN, add(hp, (2, 4)), (hp[0] + 2 - sw - st * 1.3, G - 2), False, (8, 5.5, 3.4), hoof=AR, lift=max(0, math.sin(gait)) * 4)
    top_light(C, [AR, CL])
    return C.image()


def draw_front(fm, C, view, gait, glow):
    AR, UN, CL, TR, GL = fm['arm'], fm['under'], fm['cloth'], fm['trim'], fm['glow']; cx = 72.0; back = view == 'back'
    C.body_light(C.ell(cx, 84, 26, 36), flat=0.25, top=0.3)
    for sgn in (-1, 1):
        lift = max(0, math.sin(gait + (sgn > 0) * 3.1)) * 4
        m = C.limb([(cx + sgn * 10, 96), (cx + sgn * 11, 118), (cx + sgn * 11, G - 4 - lift)], [7, 5, 3.4]) & (C.yy < G); C.paint(m, UN, steps=[1, 2, 3], mix=0.3)
        C.paint(C.ell(cx + sgn * 11, G - 3 - lift, 4, 2.4) & (C.yy < G), AR, steps=[2, 3], mix=0.0)
    body = C.ell(cx, 92, 20, 17); C.paint(body, AR, steps=[1, 2, 3, 4], mix=0.5)
    cap_ = C.poly([(cx - 24, 82), (cx + 24, 82), (cx + 25, 102), (cx - 25, 102)])
    for k in range(10): cap_ |= C.tri((cx - 25 + k * 5, 101), (cx - 21 + k * 5, 101), (cx - 23 + k * 5, 107 + (k % 2) * 3))
    C.paint(cap_, CL, steps=[1, 2, 3, 4], mix=0.5)
    if back:
        tl = C.limb([(cx, 96), (cx + 2, 112), (cx - 2, 124)], [4, 3, 1.4]); C.paint(tl, AR, steps=[1, 2, 3], mix=0.3)
    # 1.0.1: the rider, drawn whole and in order: legs down the horse's flanks outside the caparison, his body, his lance arm;
    # seen from the front the horse's neck and head come last, in front of him, as they would.
    seat = (cx, 72 if not back else 78)
    for sgn in (-1, 1):
        leg = C.limb([(seat[0] + sgn * 8, seat[1] + 2), (seat[0] + sgn * 24, seat[1] + 10), (seat[0] + sgn * 26, seat[1] + 26)], [4.4, 4.0, 3.6])
        C.paint(leg, AR, steps=[1, 2, 3, 4], mix=0.4)
        C.paint(C.ell(seat[0] + sgn * 26, seat[1] + 29, 4.4, 2.6), TR, steps=[1, 2, 3], mix=0.0)      # foot in the stirrup
    tor = C.poly([(seat[0] - 10, seat[1] + 2), (seat[0] - 11, seat[1] - 18), (seat[0] - 6, seat[1] - 24), (seat[0] + 6, seat[1] - 24), (seat[0] + 11, seat[1] - 18), (seat[0] + 10, seat[1] + 2)])
    C.paint(tor, AR, steps=[2, 3, 4, 5], mix=0.5, flat=0.4)
    for sgn in (-1, 1): blade(C, AR, (seat[0] + sgn * 9, seat[1] - 22), (seat[0] + sgn * 16, seat[1] - 28), 3.0)
    hm = C.poly([(seat[0] - 6, seat[1] - 24), (seat[0] - 6, seat[1] - 34), (seat[0], seat[1] - 38), (seat[0] + 6, seat[1] - 34), (seat[0] + 6, seat[1] - 24)])
    C.paint(hm, AR, steps=[2, 3, 4, 5], mix=0.5)
    if not back: C.flat(C.cap((seat[0] - 4, seat[1] - 30), (seat[0] + 4, seat[1] - 30), 1.0), GL, 4, glow=True)
    C.paint(C.limb([(seat[0], seat[1] - 37), (seat[0] - 3, seat[1] - 44)], [2.6, 1.4]), CL, steps=[2, 3, 4], mix=0.0)
    ws = 1 if back else -1                                            # the lance in his right hand: on our left as he rides at us
    lx = seat[0] + ws * 17; hand = (lx, seat[1] - 6)
    C.paint(C.cap((lx, seat[1] + 22), (lx + ws * 1, seat[1] - 58), 1.5), WOOD, steps=[2, 3, 4], mix=0.0)
    blade(C, AR, (lx + ws * 0.9, seat[1] - 50), (lx + ws * 1, seat[1] - 62), 2.4)
    C.paint(C.poly([(lx + ws * 2, seat[1] - 44), (lx + ws * 14, seat[1] - 40), (lx + ws * 2, seat[1] - 36)]), CL, steps=[2, 3], mix=0.0)
    arm = C.limb([(seat[0] + ws * 10, seat[1] - 20), (seat[0] + ws * 15, seat[1] - 12), hand], [3.8, 3.4, 3.0]); C.paint(arm, AR, steps=[2, 3, 4], mix=0.3)
    C.paint(C.ell(*hand, 3.2, 2.8), AR, steps=[2, 3], mix=0.0)
    if back:                                                          # from behind, the other hand on the reins shows at his side
        h2 = (seat[0] - ws * 9, seat[1] - 2)
        C.paint(C.limb([(seat[0] - ws * 10, seat[1] - 20), (seat[0] - ws * 13, seat[1] - 10), h2], [3.6, 3.2, 3.0]), AR, steps=[2, 3, 4], mix=0.3)
    else:                                                             # the horse's neck and long face in front of him, its ears up
        nk = C.limb([(cx, 88), (cx, 72)], [9, 7]); C.paint(nk, AR, steps=[1, 2, 3, 4], mix=0.5)
        head = C.blob([(cx - 6, 54), (cx + 6, 54), (cx + 8, 64), (cx + 6, 78), (cx + 6, 88), (cx - 6, 88), (cx - 6, 78), (cx - 8, 64)], 1)
        C.paint(head, AR, steps=[2, 3, 4, 5], mix=0.45, flat=0.4)
        C.paint(head & (C.yy > 78), UN, steps=[1, 2, 3], mix=0.3, edge=False)                     # the dark muzzle
        for sgn in (-1, 1):
            C.flat(C.ell(cx + sgn * 3, 85, 1.0, 1.2) & head, R(['ink:0']), 0)                     # nostrils
            eye(C, GL, cx + sgn * 6.5, 63, 1.3, 1.4, sock=AR, sock_step=0, socket=1.0, hot=5)
            blade(C, AR, (cx + sgn * 4, 56), (cx + sgn * 6, 45), 1.8)
        C.set(C.cap((cx, 56), (cx, 76), 1.0) & head, 5, AR)                                        # the blaze of its chanfron
    top_light(C, [AR, CL])
    return C.image()


def frames(fm):
    D = lambda **k: draw(fm, **k)
    return [D(), D(by=1, glow=0.5),
            D(gait=0.0), D(gait=1.57, by=-1), D(gait=3.14), D(gait=4.71, by=-1),
            D(lance=0.5, paw=1.0, glow=0.6),                                                        # 6 lance coming down
            D(lance=1.0, gallop=1.0, glow=1.0, by=-4, bx=-6),                                       # 7 the charge
            D(rear=0.6, hurt=True, glow=0.2),                                                       # 8 hurt, rearing
            D(lance=1.0, glow=0.9),                                                                 # 9 lance level, crackling
            D(lance=0.4, gait=1.0, glow=0.5),                                                       # 10 pulling up
            D(view='front', gait=0), D(view='front', gait=3.1, glow=0.6), D(view='back', gait=0), D(view='back', gait=3.1)]


if __name__ == '__main__':
    main('boss_steppe', frames, FORMS)
