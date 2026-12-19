"""1.0: THE PALE SCHOLAR (144 px frames): the ghost of a teacher, still at work.

A great owl gone to ghost, tall as two men, in the tattered black gown of a master of the old school; its wings are the gown's
sleeves, ragged at their ends, and below the gown there are no feet, only a trail of cold mist. Its feathers are pale and faintly blue.
The face is a wide pale disc with two huge round eyes that burn ice-blue behind a pair of round spectacles; on its head sits the square
cap of its office, the tassel swinging. An open book floats before it, its pages giving off a cold light. When it lectures, the wings
are flung wide and the book blazes.

Frames (the game's): 0-1 hovering; 2-5 drifting; 6 lifting its wings; 9 wings raised, the book brightening; 7 the burst, wings flung
wide; 10 folding again; 8 hurt; 11-12 toward you; 13-14 away."""
import math
import numpy as np
from art101_rig import Canvas, R, shift, forms, rot, add, lerp, blade, eye, seams, top_light, main

S = 144; G = 141.0
FORMS = forms(dict(plume=['ink:1', 'slate:1', 'slate:2', 'slate:3', 'ice:1', 'ice:2', 'ice:4'],
                   gown=['ink:0', 'cloth_black:1', 'cloth_navy:0', 'cloth_navy:1', 'cloth_navy:2', 'cloth_navy:3'],
                   cap=['ink:0', 'cloth_black:1', 'cloth_black:2', 'cloth_black:3', 'cloth_black:4'],
                   gold=['ink:1', 'gold:0', 'gold:1', 'gold:2', 'gold:3', 'gold:4'],
                   glow=['water_teal:1', 'magic_teal:0', 'magic_teal:1', 'magic_teal:2', 'magic_teal:3', 'magic_teal:4'],
                   page=['ink:1', 'salt:0', 'salt:1', 'salt:2', 'salt:3', 'salt:4']),
              ['', 'Wildmark', 'Pale', 'Storm', 'Gilded'], dict(plume='main', gown='dark', glow='glow', gold='accent'))


def feathers(C, mask, ramp, cx, cy, period=6.0):
    """Rows of scalloped feather edges over a mask: a dark arc at the foot of each feather."""
    u = C.xx - cx; v = C.yy - cy
    row = np.floor(v / period); x2 = u + (row % 2) * period / 2
    fu = np.mod(x2, period) - period / 2; fv = np.mod(v, period)
    edge = mask & (np.abs(fv - (period - 1.2) + (fu / (period / 2)) ** 2 * 2.0) < 0.6)
    C.step(edge, -1, ramp, lo=1)


def wing(C, fm, root, dirx, span, near, spread):
    """A wing that is also a gown's sleeve: folded down along the body, or flung up and out; ragged feather-ends on its trailing edge."""
    GO, PL = fm['gown'], fm['plume']
    tip = add(root, (dirx * (10 + 34 * spread), 44 - 78 * spread))
    trail = add(root, (dirx * (-4 + 26 * spread), 40 - 20 * spread))
    elbow = add(root, (dirx * (6 + 18 * spread), 8 - 26 * spread))
    m = C.blob([add(root, (0, -5)), elbow, lerp(elbow, tip, 0.6), lerp(trail, tip, 0.3), trail, add(root, (-dirx * 6, 18))], 2)
    hand = lerp(elbow, tip, 0.6)
    for k in range(6):                                                 # the long flight feathers fanning out from the hand
        a0 = math.atan2(tip[1] - hand[1], tip[0] - hand[0]); a1 = math.atan2(trail[1] - hand[1], trail[0] - hand[0])
        aa = a0 + (a1 - a0) * k / 5.0 * (0.7 + 0.3 * spread); L = math.hypot(tip[0] - hand[0], tip[1] - hand[1]) * (1.3 - k * 0.07) + 10
        q = (hand[0] + math.cos(aa) * L, hand[1] + math.sin(aa) * L)
        m |= C.limb([hand, lerp(hand, q, 0.55), q], [5.0, 4.0, 1.6])
    C.paint(m, GO, steps=[1, 2, 3, 4] if near else [1, 1, 2, 3], mix=0.4)
    for k in range(4):
        C.set(C.cap(lerp(elbow, tip, 0.2 + k * 0.2), lerp(trail, add(root, (-dirx * 6, 18)), k * 0.25), 0.5) & m, 1, GO)
    pl = (C.cap(add(root, (0, -3)), elbow, 4.0) | C.cap(elbow, lerp(elbow, tip, 0.7), 3.0)) & m
    C.paint(pl, PL, steps=[2, 3, 4] if near else [2, 3], mix=0.4, edge=False)
    feathers(C, pl, PL, root[0], root[1], 5)
    return m


def book(C, fm, at, glow):
    PG, GL, GO = fm['page'], fm['glow'], fm['gown']
    cv = C.blob([add(at, p) for p in ((-11, 2), (0, 5), (11, 2), (12, -2), (0, 1), (-12, -2))], 0)
    C.paint(cv, GO, steps=[1, 2], mix=0.0)
    pg = C.blob([add(at, p) for p in ((-11, -1), (-1, 2), (-1, -5), (-10, -8))], 0) | C.blob([add(at, p) for p in ((1, 2), (11, -1), (10, -8), (1, -5))], 0)
    C.paint(pg, PG, v=0.5, steps=[2, 3, 4], mix=0.0, edge=False)
    for k in range(3):
        C.set(C.cap(add(at, (-9, -5 + k * 2)), add(at, (-3, -3 + k * 2)), 0.4) & pg, 1, PG)
        C.set(C.cap(add(at, (3, -3 + k * 2)), add(at, (9, -5 + k * 2)), 0.4) & pg, 1, PG)
    for k in range(3):                                                 # 1.0.1: it floats on its own cold light: a faint glow and motes under the cover
        m = C.ell(at[0] - 7 + k * 7, at[1] + 8 + (k % 2) * 2, 1.0, 0.8) & ~C.op.copy()
        C.flat(m, GL, 2 + (k % 2), glow=True)
    C.flat(C.cap(add(at, (-9, 6)), add(at, (9, 6)), 0.6) & ~C.op.copy(), GL, 1, glow=True)
    if glow > 0.4:                                                     # light off the pages
        for k in range(5):
            a = -1.57 + (k - 2) * 0.35; L = 6 + glow * 10
            C.flat(C.cap(add(at, (0, -8)), add(at, (math.cos(a) * L, -8 + math.sin(a) * L)), 0.6) & ~C.op.copy(), GL, 2 + int(glow > 0.8), glow=True)
        C.flat(C.ell(at[0], at[1] - 7, 3 + glow * 2, 1.5), GL, 4, glow=True)


def cap(C, fm, at, tilt, sw):
    CP, GD = fm['cap'], fm['gold']
    P = lambda dx, dy: add(at, rot((dx, dy), tilt))
    skull = C.blob([P(-10, 2), P(-10, -4), P(10, -4), P(10, 2)], 0); C.paint(skull, CP, steps=[1, 2], mix=0.2)
    board = C.poly([P(-17, -5), P(2, -10), P(19, -5), P(0, -1)]); C.paint(board, CP, v=0.6, steps=[2, 3], mix=0.0)
    C.set(board & ~shift(board, -1, 0), 4, CP)
    C.flat(C.ell(*P(1, -6), 1.5, 1.0), GD, 3)
    t0 = P(1, -6); t1 = P(15 + sw * 2, -4); t2 = add(t1, (sw, 9))
    C.flat(C.cap(t0, t1, 0.5) | C.cap(t1, t2, 0.6), GD, 3)
    tas = C.tri(add(t2, (-2, 0)), add(t2, (2, 0)), add(t2, (sw * 0.5, 6))); C.paint(tas, GD, steps=[2, 4], mix=0.0)


def draw(fm, view='side', bob=0.0, spread=0.0, glow=0.3, hurt=False, ph=0.0, lean=0.0):
    C = Canvas(S); PL, GO, GL = fm['plume'], fm['gown'], fm['glow']
    if view != 'side': return draw_front(fm, C, view, bob, ph, glow)
    cx, cy = 64.0, 72.0 + bob
    body = C.ell(cx, cy, 29, 36) | C.ell(cx + 4, cy - 32, 24, 19)
    mist = C.blob([(cx - 24, cy + 22), (cx + 22, cy + 22), (cx + 14 + math.sin(ph) * 3, cy + 46), (cx + 2, G - 8), (cx - 12 + math.sin(ph + 1) * 3, cy + 44)], 2)
    for k, (dx, ln) in enumerate(((-10, 1.0), (2, 1.0), (12, 0.8))):        # wisps of it reaching to the ground
        x0 = cx + dx; m_ = C.limb([(x0, cy + 36), (x0 + math.sin(ph + k) * 5, cy + 52), (x0 - 4 + math.sin(ph + k + 1) * 4, G - 1 - (1 - ln) * 10)], [6, 3.5, 1.2])
        mist |= m_
    mist &= (C.yy < G)
    C.body_light(body | mist, flat=0.2, top=0.35)
    wing(C, fm, (cx - 8, cy - 18), -1, 44, False, spread)
    C.paint(mist, fm['glow'], steps=[0, 0, 1], mix=0.4, edge=False)
    for k in range(4):
        y = cy + 28 + k * 7; C.step(mist & (np.abs(C.yy - y - np.sin(C.xx * 0.25 + ph + k) * 2) < 0.7), -1, fm['glow'], lo=0)
    gown = C.ell(cx - 2, cy + 6, 28, 32); C.paint(gown, GO, steps=[1, 2, 3], mix=0.5)
    breast = C.ell(cx + 8, cy - 6, 19, 25); C.paint(breast & C.ell(cx, cy, 29, 37), PL, steps=[2, 3, 4], mix=0.5)
    feathers(C, breast, PL, cx, cy - 20, 6)
    hd = C.ell(cx + 4 + lean * 4, cy - 32, 24, 19); C.paint(hd, PL, steps=[2, 3, 4, 5], mix=0.5)
    for sgn, dx in ((-1, -12), (1, 10)):                                # ear tufts
        blade(C, PL, (cx + 4 + dx, cy - 44), (cx + 4 + dx * 1.3 - 2, cy - 60), 3.4)
    # the face, 1.0.1: turned with the body, three-quarters to the right: the near eye full, the far one half behind the curve of
    # the face, the beak at the front edge pointing the way it goes, the spectacles following the turn
    fc = (cx + 16 + lean * 4, cy - 30)
    disc = C.ell(fc[0], fc[1], 13, 14) & hd; C.paint(disc, PL, steps=[4, 5, 6], mix=0.4, edge=False)
    C.set(disc & ~C.ell(fc[0], fc[1], 10, 11), 3, PL)
    for ex, r in ((fc[0] - 7, 3.4), (fc[0] + 4, 5.0)):
        eye(C, GL, ex, fc[1] - 1, r * 0.72, r * 0.72 if not hurt else 1.0, sock=PL, sock_step=0, socket=1.6, hot=5, shut=hurt)
        rim = C.ell(ex, fc[1] - 1, r + 1.4, r + 1.4) & ~C.ell(ex, fc[1] - 1, r + 0.5, r + 0.5)
        C.flat(rim, fm['gold'], 3)
    C.flat(C.cap((fc[0] - 2.6, fc[1] - 2), (fc[0] - 1.6, fc[1] - 2), 0.6), fm['gold'], 3)
    C.flat(C.cap((fc[0] + 10.5, fc[1] - 2), (fc[0] + 13, fc[1] - 3), 0.5), fm['gold'], 3)            # the arm of the spectacles back toward the ear
    for sgn in (-1, 1): C.set(C.cap((fc[0] + sgn * 9 + 1, fc[1] - 10), (fc[0] + sgn * 1 - 1, fc[1] - 6), 1.1) & hd, 1, PL)
    bk = C.poly([(fc[0] + 7, fc[1] + 1), (fc[0] + 13, fc[1] + 3), (fc[0] + 12, fc[1] + 8), (fc[0] + 9, fc[1] + 6)])          # the hooked beak, in profile
    C.paint(bk, fm['gold'], steps=[1, 2, 3], mix=0.0)
    cap(C, fm, (cx + 4 + lean * 4, cy - 48), -0.12 + (0.35 if hurt else 0) + lean * 0.2, math.sin(ph) * 2)
    # near wing, the book
    wing(C, fm, (cx + 2, cy - 14), 1, 46, True, spread)
    rt = (cx + 2, cy - 14); tip = add(rt, (10 + 34 * spread, 44 - 78 * spread)); el = add(rt, (6 + 18 * spread, 8 - 26 * spread)); hand = lerp(el, tip, 0.6)
    at = add(hand, (10, -1)) if spread < 0.3 else (cx + 34, cy + 2)      # 1.0.1: held open in the wing's hand; with the wings flung up it hangs in the air before it
    book(C, fm, at, glow)
    top_light(C, [PL, GO])
    return C.image()


def draw_front(fm, C, view, bob, ph, glow):
    PL, GO, GL = fm['plume'], fm['gown'], fm['glow']; cx = 72; cy = 80.0 + bob; back = view == 'back'
    body = C.ell(cx, cy, 26, 32) | C.ell(cx, cy - 30, 22, 17)
    mist = C.blob([(cx - 22, cy + 18), (cx + 22, cy + 18), (cx + 14 + math.sin(ph) * 3, G - 4), (cx, G), (cx - 14, G - 4)], 2) & (C.yy < G)
    C.body_light(body | mist, flat=0.2, top=0.35)
    C.paint(mist, GL, steps=[0, 0, 1], mix=0.4, edge=False)
    for sgn in (-1, 1):
        m = C.blob([(cx + sgn * 14, cy - 20), (cx + sgn * 34, cy - 6), (cx + sgn * 36, cy + 26), (cx + sgn * 24, cy + 34), (cx + sgn * 14, cy + 20)], 2)
        for k in range(4): m |= C.tri((cx + sgn * (24 + k * 3), cy + 28), (cx + sgn * (28 + k * 3), cy + 28), (cx + sgn * (26 + k * 3), cy + 38 - k))
        C.paint(m, GO, steps=[1, 2, 3, 4], mix=0.4)
    C.paint(C.ell(cx, cy + 4, 22, 28), GO, steps=[1, 2, 3], mix=0.5)
    if not back:
        br = C.ell(cx, cy - 6, 15, 20); C.paint(br, PL, steps=[2, 3, 4], mix=0.5); feathers(C, br, PL, cx, cy - 20, 6)
    hd = C.ell(cx, cy - 30, 22, 17); C.paint(hd, PL, steps=[2, 3, 4, 5], mix=0.5)
    for sgn in (-1, 1): blade(C, PL, (cx + sgn * 13, cy - 40), (cx + sgn * 19, cy - 54), 3.0)
    if not back:
        disc = C.ell(cx, cy - 28, 18, 14) & hd; C.paint(disc, PL, steps=[4, 5, 6], mix=0.4, edge=False)
        for sgn in (-1, 1):
            ex = cx + sgn * 8; eye(C, GL, ex, cy - 29, 3.6, 3.6, sock=PL, sock_step=0, socket=1.8, hot=5)
            C.flat(C.ell(ex, cy - 29, 6.6, 6.6) & ~C.ell(ex, cy - 29, 5.6, 5.6), fm['gold'], 3)
            C.set(C.cap((cx + sgn * 16, cy - 39), (cx + sgn * 2, cy - 35), 1.2) & hd, 1, PL)
        bk = C.tri((cx - 2, cy - 24), (cx + 2, cy - 24), (cx, cy - 18)); C.paint(bk, fm['gold'], steps=[1, 2, 3], mix=0.0)
        book(C, fm, (cx, cy + 14), glow)
    cap(C, fm, (cx, cy - 44), 0.0, math.sin(ph) * 2)
    top_light(C, [PL, GO])
    return C.image()


def frames(fm):
    D = lambda **k: draw(fm, **k)
    return [D(bob=0, ph=0.0), D(bob=-2, ph=0.8),
            D(bob=-1, ph=1.6, lean=0.3), D(bob=-3, ph=2.4), D(bob=-1, ph=3.2, lean=-0.2), D(bob=0, ph=4.0),
            D(spread=0.45, glow=0.5, bob=-2),                                                       # 6 lifting its wings
            D(spread=0.92, glow=1.0, bob=-2, lean=0.4),                                              # 7 the burst
            D(spread=0.15, hurt=True, bob=1, lean=-0.6, glow=0.1),                                  # 8 hurt
            D(spread=0.8, glow=0.8, bob=-5),                                                        # 9 wings raised
            D(spread=0.3, glow=0.5, bob=-1),                                                        # 10 folding
            D(view='front', ph=0.0), D(view='front', ph=1.5, bob=-2), D(view='back', ph=0.0), D(view='back', ph=1.5, bob=-2)]


if __name__ == '__main__':
    main('boss_lich_owl', frames, FORMS)
