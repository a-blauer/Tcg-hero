"""1.0: THE BURIED COLOSSUS (144 px frames): a giant statue carved for a king long ago.

The upper half of a sandstone king, the rest of it still under the dune it rises from. Its face is broad and calm and cracked through,
one eye socket burning turquoise, the other dark; on its head is a tall crown of carved stone banded in gold and lapis, its top broken
off. The shoulders are huge, one of them chipped away; bands of lapis and gold cross its chest. Turquoise light shows through the cracks
in it and sand runs out of them. To strike it lifts a fist like a boulder and brings it down.

Frames (the game's): 0-1 still, sand trickling; 2-5 grinding forward through the dune; 6 the fist rising; 9 the fist high; 7 the slam;
10 lifting the fist off the ground; 8 hurt, rocked back; 11-12 toward you; 13-14 away."""
import math
import numpy as np
from art101_rig import Canvas, R, shift, forms, rot, add, lerp, ik, blade, eye, seams, top_light, main

S = 144; G = 141.0
FORMS = forms(dict(stone=['ink:1', 'sandstone:0', 'sandstone:1', 'sandstone:2', 'sandstone:3', 'sandstone:4', 'sandstone:5'],
                   sand=['ink:1', 'sand:0', 'sand:1', 'sand:2', 'sand:3', 'sand:4', 'sand:5'],
                   gold=['ink:1', 'gold:0', 'gold:1', 'gold:2', 'gold:3', 'gold:4'],
                   lapis=['ink:0', 'cloth_blue:0', 'cloth_blue:1', 'cloth_blue:2', 'cloth_blue:3', 'cloth_blue:4'],
                   glow=['water_teal:1', 'magic_teal:0', 'magic_teal:1', 'magic_teal:2', 'magic_teal:3', 'magic_teal:4']),
              ['', 'Wildmark', 'Pale', 'Storm', 'Gilded'], dict(stone='main', glow='glow', gold='accent', lapis='dark'))


def cracks(C, mask, glow, segs, lvl=2):
    for a, b in segs:
        C.flat(C.cap(a, b, 0.55) & mask, glow, lvl, glow=True)


def fist(C, fm, at, r, ang=0.0):
    ST = fm['stone']
    f = C.blob([add(at, rot(p, ang)) for p in ((-r, -r * 0.7), (r * 0.6, -r * 0.9), (r, -r * 0.1), (r * 0.8, r * 0.8), (-r * 0.6, r * 0.9), (-r * 1.05, r * 0.2))], 2)
    C.paint(f, ST, steps=[1, 2, 3, 4], mix=0.4)
    for k in (-1, 0, 1): C.set(C.cap(add(at, rot((r * 0.3, k * r * 0.45), ang)), add(at, rot((r * 0.95, k * r * 0.4), ang)), 0.5) & f, 1, ST)
    return f


def draw(fm, view='side', rise=0.0, fx=0.0, raise_=0.0, slam=0.0, lean=0.0, hurt=False, trickle=0.0):
    C = Canvas(S); ST, SA, GD, LA, GL = fm['stone'], fm['sand'], fm['gold'], fm['lapis'], fm['glow']
    if view != 'side': return draw_front(fm, C, view, trickle)
    wx, wy = 60.0, 128.0 - rise
    P = lambda o: add((wx, wy), rot(o, -lean))
    hd = P((12, -80)); sh = P((22, -60)); shF = P((-18, -62))
    if raise_ > 0: fN = lerp((104, 122), P((30, -104)), raise_)
    elif slam > 0: fN = (110, 124)
    else: fN = (104 + fx, 122)
    torso_pts = [(-22, 4), (-30, -40), (-26, -62), (-6, -70), (26, -68), (34, -50), (26, -14), (20, 4)]
    sil = C.poly([P(p) for p in torso_pts])
    C.body_light(sil, flat=0.5, top=0.35)
    # far arm, resting on the dune
    C.paint(C.limb([shF, add(shF, (-12, 30)), (30, 124)], [10, 9, 9]), ST, steps=[1, 2, 2], mix=0.3)
    fist(C, fm, (30, 125), 10)
    # far horn behind the head
    def horn(at, sgn, far):
        # 1.0.1: a ram's horn grows from the temple, behind the eye, sweeps back and curls down round the ear (it used to stand on
        # top of the head, over the crown)
        pts = [add(at, (sgn * 2, -6)), add(at, (sgn * -8, -13)), add(at, (sgn * -17, -9)), add(at, (sgn * -19, 2)), add(at, (sgn * -13, 9)), add(at, (sgn * -8, 4))]
        hm = C.limb(pts, [6.4, 6.0, 5.4, 4.6, 3.4, 2.2]); C.paint(hm, ST, steps=[1, 2, 3] if far else [1, 2, 3, 4], mix=0.3)
        for i in range(len(pts) - 1):
            for t in (0.3, 0.7): C.set(C.cap(lerp(pts[i], pts[i + 1], t), lerp(pts[i], pts[i + 1], t + 0.08), 1.0) & hm, 1, ST)
    horn(add(hd, (4, 0)), 1, True)
    # torso: broad and squared, bands of gold and lapis across the chest
    body = C.poly([P(p) for p in torso_pts])
    C.paint(body, ST, steps=[1, 2, 3, 4], mix=0.6, pw=1.2, flat=0.6)
    for y, ramp, w in ((-46, GD, 2.0), (-42, LA, 1.6), (-38, GD, 1.4)):
        C.paint(body & C.cap(P((-34, y)), P((40, y + 3)), w), ramp, steps=[1, 2, 3], mix=0.3, edge=False)
    C.set(body & C.cap(P((-2, -66)), P((6, -20)), 0.7), 2, ST)          # the line of the chest
    seams(C, body & (C.yy > P((0, -30))[1]), ST, period=10, ang=1.57 - lean, amp=0.3, origin=(wx, wy))
    cracks(C, body, GL, [(P((-10, -66)), P((-2, -52))), (P((-2, -52)), P((-6, -36))), (P((-2, -52)), P((8, -46))), (P((-16, -24)), P((-8, -12)))], 3)
    # the head: squared, the face a flat plane with a straight nose, one eye burning
    head = C.poly([add(hd, p) for p in ((-12, -12), (12, -14), (16, -6), (18, 4), (15, 14), (6, 18), (-10, 16), (-13, 2))])
    C.paint(head, ST, steps=[2, 3, 4, 5], mix=0.45, flat=0.6)
    face = C.poly([add(hd, p) for p in ((4, -12), (12, -13), (17, -5), (19, 4), (16, 14), (6, 17))]) & head
    C.paint(face, ST, steps=[3, 4, 5], mix=0.5, edge=False, flat=0.7)
    nose = C.poly([add(hd, p) for p in ((14, -4), (21, 5), (16, 7))]); C.paint(nose, ST, v=0.6, steps=[3, 4], mix=0.0)
    C.set(C.cap(add(hd, (10, 11)), add(hd, (17, 11)), 0.6) & face, 1, ST)
    eye(C, GL, *add(hd, (11, -3)), 2.8, 1.0 if hurt else 1.7, sock=ST, sock_step=0, socket=1.6, hot=5)
    C.set(C.cap(add(hd, (6, -7)), add(hd, (16, -7)), 0.9) & head, 1, ST)             # the brow's shadow
    cracks(C, head, GL, [(add(hd, (4, -12)), add(hd, (7, 2))), (add(hd, (7, 2)), add(hd, (4, 16)))], 2)
    beard = C.poly([add(hd, p) for p in ((4, 16), (14, 15), (12, 28), (6, 30))]); C.paint(beard, ST, steps=[1, 2, 3], mix=0.3)
    for k in range(3): C.set(C.cap(add(hd, (6 + k * 2.5, 17)), add(hd, (6 + k * 2, 29)), 0.4) & beard, 1, ST)
    C.paint(C.cap(add(hd, (5, 25)), add(hd, (13, 24)), 1.2), GD, steps=[2, 3], mix=0.0)
    horn(add(hd, (-2, 0)), 1, False)
    # the crown: a band of gold and lapis seated round the brow and over the crown of the head, its points rising from the top
    cr = C.poly([add(hd, p) for p in ((-13, -9), (-12, -17), (14, -19), (15, -10))])
    C.paint(cr, GD, steps=[1, 2, 3, 4], mix=0.4, flat=0.6)
    C.paint(cr & C.cap(add(hd, (-14, -13)), add(hd, (16, -14.5)), 1.4), LA, steps=[1, 2, 3], mix=0.3, edge=False)
    for x in (-7, 2, 11): blade(C, GD, add(hd, (x, -17)), add(hd, (x + 1, -27)), 2.4)
    # the dune, then the near arm over it
    dune = C.blob([(4, G), (14, G - 10), (40, G - 18 + rise * 0.3), (78, G - 19 + rise * 0.3), (112, G - 12), (136, G)], 2) & (C.yy < G)
    if slam > 0: dune |= C.ell(110, G - 4, 20, 6) & (C.yy < G)
    C.paint(dune, SA, steps=[1, 2, 3, 4], mix=0.4)
    C.set(dune & ~shift(dune, 1, 0), 5, SA)
    for k in range(3): C.set(dune & (np.abs(C.yy - (G - 6 - k * 5) - np.sin(C.xx * 0.15 + k) * 1.5) < 0.6), 2, SA)
    el = ik(sh, fN, 30, 30, 1 if raise_ < 0.3 else -1)
    up = C.poly([add(sh, (-12, -4)), add(sh, (12, -8)), add(el, (11, 0)), add(el, (-10, 0))])
    lo = C.poly([add(el, (-10, -2)), add(el, (11, -2)), add(fN, (10, 0)), add(fN, (-10, 0))])
    C.paint(up, ST, steps=[1, 2, 3, 4], mix=0.4, flat=0.6); C.paint(lo, ST, steps=[1, 2, 3, 4], mix=0.4, flat=0.6)
    C.paint(lo & C.cap(lerp(el, fN, 0.6), lerp(el, fN, 0.78), 12), GD, steps=[1, 2, 3], mix=0.2, edge=False)
    fist(C, fm, fN, 13, 0.0)
    pd = C.poly([add(sh, p) for p in ((-14, 4), (-12, -8), (2, -14), (14, -8), (14, 4))]); C.paint(pd, ST, steps=[2, 3, 4], mix=0.5, flat=0.6)
    cracks(C, pd, GL, [(add(sh, (-4, -12)), add(sh, (2, 4)))], 2)
    for (x, y) in ((P((-10, -24))), (P((18, -54)))):
        C.paint(C.cap((x, y), (x + 0.5, y + 10 + trickle * 4), 0.7) & ~C.op.copy(), SA, steps=[3, 4], mix=0.0, edge=False)
    if slam > 0:
        for dx, ln in ((-18, 9), (-6, 14), (8, 12), (20, 8)):
            C.paint(C.tri((108 + dx - 2, G - 6), (108 + dx + 2, G - 6), (108 + dx * 1.3, G - 6 - ln)) & ~C.op.copy(), SA, steps=[3, 4], mix=0.0)
    top_light(C, [ST, SA])
    return C.image()


def draw_front(fm, C, view, trickle):
    ST, SA, GD, LA, GL = fm['stone'], fm['sand'], fm['gold'], fm['lapis'], fm['glow']; cx = 72; back = view == 'back'
    C.body_light(C.blob([(cx - 34, 120), (cx - 36, 70), (cx + 36, 70), (cx + 34, 120)], 1), flat=0.15, top=0.3)
    for sgn in (-1, 1):
        sh = (cx + sgn * 34, 70); el = (cx + sgn * 44, 96); fs = (cx + sgn * 46, 124)
        C.paint(C.limb([sh, el, fs], [10, 9, 9]), ST, steps=[1, 2, 3, 4], mix=0.4); fist(C, fm, fs, 11)
    for sgn in (-1, 1):
        at = (cx + sgn * 13, 50)
        pts = [(at[0] - sgn * 2, 38), (at[0] + sgn * 8, 30), (at[0] + sgn * 18, 38), (at[0] + sgn * 18, 52), (at[0] + sgn * 10, 56), (at[0] + sgn * 8, 48)]
        hm = C.limb(pts, [7, 6.6, 6, 5, 3.6, 2.2]); C.paint(hm, ST, steps=[1, 2, 3, 4], mix=0.3)
    body = C.poly([(cx - 28, 126), (cx - 38, 80), (cx - 30, 62), (cx + 30, 62), (cx + 38, 80), (cx + 28, 126)])
    C.paint(body, ST, steps=[1, 2, 3, 4], mix=0.6, pw=1.2, flat=0.6)
    for y, ramp in ((84, GD), (88, LA), (92, GD)): C.paint(body & C.cap((cx - 36, y), (cx + 36, y), 1.6), ramp, steps=[1, 2, 3], mix=0.3, edge=False)
    cracks(C, body, GL, [((cx - 8, 64), (cx - 2, 78)), ((cx - 2, 78), (cx - 8, 94)), ((cx + 14, 100), (cx + 20, 112))], 3)
    face = C.poly([(cx - 13, 38), (cx + 13, 38), (cx + 14, 58), (cx + 7, 66), (cx - 7, 66), (cx - 14, 58)])
    C.paint(face, ST, steps=[2, 3, 4, 5], mix=0.45, flat=0.6)
    cr = C.poly([(cx - 14, 40), (cx - 12, 28), (cx + 12, 28), (cx + 14, 40)]); C.paint(cr, GD, steps=[1, 2, 3, 4], mix=0.4, flat=0.6)
    C.paint(cr & C.cap((cx - 15, 34), (cx + 15, 34), 1.5), LA, steps=[1, 2, 3], mix=0.3, edge=False)
    for x in (-8, 0, 8): blade(C, GD, (cx + x, 29), (cx + x, 20), 2.4)
    if not back:
        eye(C, GL, cx - 5, 50, 2.6, 1.6, sock=ST, sock_step=0, socket=1.4, hot=5)
        C.set(C.ell(cx + 5, 50, 2.6, 1.8) & face, 1, ST)
        C.set(C.cap((cx, 51), (cx, 57), 0.7) & face, 2, ST); C.set(C.cap((cx - 4, 61), (cx + 4, 61), 0.6) & face, 1, ST)
        cracks(C, face, GL, [((cx + 3, 42), (cx + 1, 54)), ((cx + 1, 54), (cx + 4, 66))], 2)
        for k in range(3): C.paint(C.cap((cx - 3 + k * 3, 66), (cx - 3 + k * 3, 74), 1.5), ST, steps=[1, 2, 3], mix=0.2)
    dune = C.blob([(4, G), (14, G - 12), (40, G - 22), (104, G - 22), (130, G - 12), (140, G)], 2) & (C.yy < G)
    C.paint(dune, SA, steps=[1, 2, 3, 4], mix=0.4); C.set(dune & ~shift(dune, 1, 0), 5, SA)
    for k in range(3): C.set(dune & (np.abs(C.yy - (G - 6 - k * 5) - np.sin(C.xx * 0.15 + k) * 1.5) < 0.6), 2, SA)
    top_light(C, [ST, SA])
    return C.image()


def frames(fm):
    D = lambda **k: draw(fm, **k)
    return [D(), D(trickle=1, rise=1),
            D(rise=2, fx=2, lean=0.03), D(rise=0, fx=-2), D(rise=2, fx=2, lean=-0.03), D(rise=1, fx=0, trickle=1),
            D(raise_=0.5, lean=-0.05, rise=2),                                                      # 6 fist rising
            D(slam=1.0, lean=0.18, rise=-2),                                                        # 7 the slam
            D(lean=-0.12, hurt=True, fx=-6),                                                        # 8 hurt
            D(raise_=1.0, lean=-0.1, rise=3),                                                       # 9 fist high
            D(lean=0.08, fx=8, rise=1),                                                             # 10 lifting off
            D(view='front'), D(view='front', trickle=1), D(view='back'), D(view='back', trickle=1)]


if __name__ == '__main__':
    main('boss_desert', frames, FORMS)
