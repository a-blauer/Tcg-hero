"""1.0: THE HARVEST WARDEN (144 px frames): the guardian of the autumn fields.

A scarecrow three men tall that walks. Its body is bundled straw bound with rope under a long tattered coat; its legs are two poles
wrapped in straw, its hands are knots of twig. Its head is a great pumpkin, the face carved in jagged slits with a fire burning
inside, under a broad-brimmed hat gone ragged at the edge; a crow sits on the brim. It carries a scythe as tall as itself and, to
strike, swings it up behind its head and brings it down.

Frames (the game's): 0-1 standing, the fire flickering; 2-5 the stalking walk; 6 the scythe swinging up; 9 the scythe high behind it;
7 the stroke, the blade down in front; 10 dragging it back; 8 hurt; 11-12 toward you; 13-14 away."""
import math
import numpy as np
from art101_rig import Canvas, R, shift, forms, rot, add, lerp, blade, eye, seams, top_light, main

S = 144; G = 141.0
FORMS = forms(dict(straw=['ink:0', 'straw:0', 'straw:1', 'straw:2', 'straw:3', 'straw:4'],
                   pump=['ink:0', 'leaf_autumn:0', 'leaf_autumn:1', 'leaf_autumn:2', 'leaf_autumn:3', 'leaf_autumn:4'],
                   coat=['ink:0', 'cloth_brown:0', 'cloth_brown:1', 'cloth_brown:2', 'cloth_brown:3', 'cloth_brown:4'],
                   hat=['ink:0', 'cloth_black:1', 'cloth_black:2', 'cloth_black:3', 'cloth_black:4'],
                   wood=['ink:0', 'bark:0', 'bark:1', 'bark:2', 'bark:3', 'bark:4'],
                   glow=['ember:0', 'fire:1', 'fire:2', 'fire:3', 'fire:4', 'fire:5']),
              ['', 'Wildmark', 'Pale', 'Ember', 'Gilded'], dict(pump='main', coat='dark', straw='accent', glow='glow'))
STEEL = R(['ink:1', 'steel:0', 'steel:1', 'steel:2', 'steel:4', 'steel:5'])
CROW = R(['ink:0', 'cloth_black:1', 'cloth_black:2', 'cloth_black:3'])


def scythe(C, fm, grip, ang, far=False, out=1, L=34):
    """The pole through the grip at angle ang (0 = straight up), the blade off its top, curving forward and down."""
    up = (math.sin(ang), -math.cos(ang))
    top = (grip[0] + up[0] * 46, grip[1] + up[1] * 46); bot = (grip[0] - up[0] * 30, grip[1] - up[1] * 30)
    C.paint(C.cap(bot, top, 1.3), fm['wood'], steps=[2, 3, 4], mix=0.0)
    fw = (up[1] * -1, up[0])                                          # forward, at right angles to the pole
    fw = (-fw[0], -fw[1]) if fw[0] * out < 0 else fw
    pts = [top]
    for i in range(1, 9):
        t = i / 8; pts.append((top[0] + fw[0] * L * t - up[0] * 14 * t * t, top[1] + fw[1] * L * t - up[1] * 14 * t * t))
    bl = C.limb(pts, [3.4, 3.2, 3.0, 2.8, 2.5, 2.1, 1.6, 1.0, 0.4])
    C.paint(bl, STEEL, steps=[1, 2, 3], mix=0.0)
    edge = bl & ~shift(bl, -1, 0) if up[1] < 0 else bl & ~shift(bl, 1, 0)
    C.set(edge, 5, STEEL)
    return top


def pumpkin(C, fm, c, ang, glow, hurt, view='side'):
    PU, GL = fm['pump'], fm['glow']
    m = C.ell(c[0], c[1], 15, 12.5)
    C.paint(m, PU, steps=[1, 2, 3, 4], mix=0.4, k=1.4)
    for dx in (-8, -3, 3, 8): C.set(C.ell(c[0] + dx, c[1], 0.7, 11) & m, 1, PU)   # ribs
    sd = 1 if view == 'side' else 0
    C.paint(C.limb([(c[0] - 1, c[1] - 11), (c[0] - 3, c[1] - 15), (c[0] - 1, c[1] - 18)], [2.4, 1.8, 1.4]), fm['wood'], steps=[1, 2, 3], mix=0.0)
    # the carved face: jagged slit eyes and a grin of teeth, the fire inside
    ex = [(c[0] + 2 + sd * 3, c[1] - 3), (c[0] + 10 + sd * 1, c[1] - 3)] if view == 'side' else [(c[0] - 6, c[1] - 3), (c[0] + 6, c[1] - 3)]
    lit = 3 + int(glow > 0.5) + int(glow > 0.85)
    for i, (x, y) in enumerate(ex):
        if hurt: C.flat(C.cap((x - 3, y), (x + 3, y + 1), 0.6) & m, GL, 2, glow=True); continue
        k = 1 if (i == 1 or view != 'side') else -1
        tri = C.poly([(x - 3.5, y - 2 + (k > 0) * 2), (x + 3.5, y - 2 + (k < 0) * 2), (x, y + 3)]) & m
        C.flat(tri, GL, lit, glow=True); C.flat(tri & ~shift(tri, 1, 0), GL, lit - 2, glow=True)
    mx0, mx1 = (c[0] + 0, c[0] + 14) if view == 'side' else (c[0] - 10, c[0] + 10)
    my = c[1] + 5
    mo = C.poly([(mx0, my - 1), ((mx0 + mx1) / 2, my + 1), (mx1, my - 2), (mx1 - 1, my + 3), ((mx0 + mx1) / 2, my + 6), (mx0 + 1, my + 3)]) & m
    C.flat(mo, GL, lit - 1, glow=True)
    for k in range(4):                                                # the teeth left standing in the grin
        x = mx0 + 2 + k * (mx1 - mx0 - 4) / 3
        C.set(C.tri((x - 1.4, my - 1.5), (x + 1.4, my - 1.5), (x, my + 1.8 + (k % 2))) & m, 3, PU)
        C.set(C.tri((x + 1.5 - 1.2, my + 5.5), (x + 1.5 + 1.2, my + 5.5), (x + 1.5, my + 2.5)) & m, 3, PU)
    return m


def hat(C, fm, c, tilt, crow=True, crow_x=-16):
    HT = fm['hat']; P = lambda dx, dy: add(c, rot((dx, dy), tilt))
    brim = C.blob([P(-22, 0), P(-12, -4), P(12, -5), P(24, -1), P(16, 3), P(-14, 3)], 1)
    for k in range(5): brim |= C.tri(P(-20 + k * 10, 2), P(-16 + k * 10, 2), P(-18 + k * 10 + (k % 2) * 2, 6))
    C.paint(brim, HT, steps=[1, 2, 3], mix=0.3)
    crown = C.blob([P(-10, -2), P(-9, -16), P(-2, -22), P(6, -26), P(4, -18), P(9, -14), P(10, -2)], 1)
    C.paint(crown, HT, steps=[1, 2, 3, 4], mix=0.4)
    C.paint(crown & C.cap(P(-11, -5), P(11, -5), 1.8), fm['coat'], steps=[1, 2], mix=0.2, edge=False)
    if crow:                                                          # a crow perched on the brim
        b = P(crow_x, -4); body = C.ell(b[0], b[1] - 4, 4, 3.4); C.paint(body, CROW, steps=[1, 2, 3], mix=0.0)
        C.paint(C.ell(b[0] + 3, b[1] - 8, 2.4, 2.2), CROW, steps=[1, 2, 3], mix=0.0)
        C.flat(C.tri((b[0] + 5, b[1] - 9), (b[0] + 5, b[1] - 7), (b[0] + 8, b[1] - 7.5)), fm['straw'], 2)
        C.flat(C.ell(b[0] + 3.5, b[1] - 8.5, 0.6, 0.6), fm['glow'], 4, glow=True)
        C.paint(C.tri((b[0] - 3, b[1] - 5), (b[0] - 3, b[1] - 3), (b[0] - 9, b[1] - 1)), CROW, steps=[1, 2], mix=0.0)


def draw(fm, view='side', bob=0.0, gr=(24, -14), ang=-0.1, glow=0.5, hurt=False, gait=0.0, lean=0.0):
    C = Canvas(S); ST, CO, WO = fm['straw'], fm['coat'], fm['wood']
    if view != 'side': return draw_front(fm, C, view, bob, glow, gait)
    cx, wy = 64.0, 98.0 + bob
    P = lambda o: add((cx, wy), rot(o, -lean))
    sil = C.blob([P(p) for p in ((-22, 6), (-20, -34), (18, -36), (23, 6))], 1)
    C.body_light(sil, flat=0.3, top=0.3)
    sw = math.sin(gait) * 8
    for k, (dx, far) in enumerate(((-6, True), (6, False))):
        if not far: continue
        hip = P((dx, 2)); ft = (hip[0] - sw + 2, G - 2)
        C.paint(C.cap(hip, ft, 3.2) & (C.yy < G), WO, steps=[1, 2], mix=0.2)
        C.paint(C.limb([hip, lerp(hip, ft, 0.6)], [7, 5]) , ST, steps=[1, 2], mix=0.2)
    # the far arm (a branch) and, when it swings, the scythe behind
    shF = P((-10, -30)); hF = P((-20, -10))
    C.paint(C.limb([lerp(shF, hF, 0.5), hF, add(hF, (-2, 4))], [2.2, 1.8, 1.2]), WO, steps=[1, 2], mix=0.0)
    C.paint(C.limb([shF, lerp(shF, hF, 0.55)], [5, 4.4]), CO, steps=[1, 2], mix=0.2)
    # coat over the straw body, ragged hem, straw bursting out at the cuffs and collar
    coat = C.blob([P(p) for p in ((-22, 8), (-20, -22), (-15, -38), (14, -40), (20, -28), (23, 8))], 1)      # 1.0.1: a fuller coat, flared at the hem
    for k in range(9): coat |= C.tri(P((-22 + k * 5, 6)), P((-18 + k * 5, 6)), P((-20 + k * 5 + (k % 2), 14 + (k % 3) * 3)))
    C.paint(coat, CO, steps=[1, 2, 3, 4], mix=0.5)
    for k in range(4): C.set(C.cap(P((-12 + k * 8, -30)), P((-18 + k * 11, 8)), 0.5) & coat, 1, CO)
    for a, b in ((P((-6, -26)), P((2, -22))), (P((4, -12)), P((12, -8)))):                    # patches
        C.paint(C.cap(a, b, 3.0) & coat, fm['pump'], steps=[1, 2], mix=0.2, edge=False)
    rope = C.cap(P((-22, -6)), P((23, -6)), 1.8) & coat; C.paint(rope, ST, steps=[1, 2, 3], mix=0.0, edge=False)
    for k in range(9):                                                # straw sticking out at the hem and the collar
        x = -20 + k * 4.8; blade(C, ST, P((x, 10)), P((x + math.sin(k) * 3, 20 + (k % 3) * 3)), 1.3, glint=False)
        if k < 6: blade(C, ST, P((-8 + k * 3.5, -38)), P((-9 + k * 3.5 + math.sin(k * 2) * 3, -44)), 1.0, glint=False)
    # near leg
    hip = P((6, 2)); ft = (hip[0] + sw + 2, G - 2)
    C.paint(C.cap(hip, ft, 3.4) & (C.yy < G), WO, steps=[1, 2, 3], mix=0.2)
    C.paint(C.limb([hip, lerp(hip, ft, 0.65)], [7.5, 5.5]), ST, steps=[1, 2, 3], mix=0.2)
    for t in (0.3, 0.55): C.paint(C.cap(add(lerp(hip, ft, t), (-5, 0)), add(lerp(hip, ft, t), (5, 0)), 1.0), WO, steps=[2], mix=0.0)
    # the pumpkin head and its hat
    hc = P((4, -52)); pumpkin(C, fm, hc, 0, glow, hurt)
    hat(C, fm, add(hc, (-1, -11)), -0.12 + (0.3 if hurt else 0) - lean * 0.5)
    # the scythe in the near hand
    sh = P((10, -32)); grip = P(gr); scythe(C, fm, grip, ang)
    el = lerp(sh, grip, 0.55)                                         # 1.0.1: a coat sleeve to the elbow, straw at its cuff, a twig arm and a knot of twig for a hand
    C.paint(C.limb([el, grip], [2.4, 2.0]), WO, steps=[1, 2, 3], mix=0.0)
    C.paint(C.limb([sh, el], [5.5, 4.8]), CO, steps=[1, 2, 3, 4], mix=0.3)
    for k in range(3): blade(C, ST, add(el, (-2 + k * 2, 2)), add(el, (-3 + k * 3 + (grip[0] - el[0]) * 0.15, 7 + (grip[1] - el[1]) * 0.15)), 0.9, glint=False)
    C.paint(C.ell(*grip, 3.6, 3.0), WO, steps=[2, 3], mix=0.0)
    for k in range(3): C.paint(C.cap(grip, add(grip, (math.cos(k * 1.6 + 0.4) * 5, math.sin(k * 1.6 + 0.4) * 5)), 0.9), WO, steps=[2, 3], mix=0.0, edge=False)
    top_light(C, [CO, ST, fm['pump']])
    return C.image()


def draw_front(fm, C, view, bob, glow, gait):
    ST, CO, WO = fm['straw'], fm['coat'], fm['wood']; cx = 72.0; wy = 98.0 + bob; back = view == 'back'
    C.body_light(C.poly([(cx - 16, wy), (cx - 18, wy - 38), (cx + 18, wy - 38), (cx + 16, wy)]), flat=0.3, top=0.3)
    for sgn in (-1, 1):
        lift = max(0, math.sin(gait + (sgn > 0) * 3.1)) * 3
        hip = (cx + sgn * 7, wy); ft = (cx + sgn * 9, G - 2 - lift)
        C.paint(C.cap(hip, ft, 2.8) & (C.yy < G), WO, steps=[1, 2, 3], mix=0.2); C.paint(C.limb([hip, lerp(hip, ft, 0.65)], [6, 4.5]), ST, steps=[1, 2, 3], mix=0.2)
    # arms out like a scarecrow's cross-piece
    C.paint(C.cap((cx - 34, wy - 34), (cx + 34, wy - 34), 2.6), WO, steps=[1, 2, 3], mix=0.0)
    coat = C.blob([(cx - 16, wy + 6), (cx - 20, wy - 28), (cx - 34, wy - 38), (cx + 34, wy - 38), (cx + 20, wy - 28), (cx + 16, wy + 6)], 1)
    for k in range(8): coat |= C.tri((cx - 16 + k * 4.5, wy + 4), (cx - 12 + k * 4.5, wy + 4), (cx - 14 + k * 4.5, wy + 12 + (k % 3) * 3))
    C.paint(coat, CO, steps=[1, 2, 3, 4], mix=0.5)
    C.paint(C.cap((cx - 17, wy - 6), (cx + 17, wy - 6), 1.6) & coat, ST, steps=[1, 2, 3], mix=0.0, edge=False)
    for sgn in (-1, 1):
        for k in range(3): blade(C, ST, (cx + sgn * 34, wy - 36 + k * 2), (cx + sgn * (40 + k), wy - 32 + k * 4), 1.0, glint=False)
    hc = (cx, wy - 52)
    if back:
        m = C.ell(hc[0], hc[1], 15, 12.5); C.paint(m, fm['pump'], steps=[1, 2, 3, 4], mix=0.4, k=1.4)
        for dx in (-8, -3, 3, 8): C.set(C.ell(hc[0] + dx, hc[1], 0.7, 11) & m, 1, fm['pump'])
    else:
        pumpkin(C, fm, hc, 0, glow, False, view='front')
    hat(C, fm, add(hc, (0, -11)), 0.0, crow=True, crow_x=16 if back else -16)      # the crow on the brim, seen from behind on the other side
    ws = 1 if back else -1                                            # 1.0.1: the scythe in its right hand (our left as it faces us), gripped where the cross-piece ends
    grip = (cx + ws * 37, wy - 34); scythe(C, fm, grip, 0.05 * ws, out=ws, L=27)
    C.paint(C.ell(*grip, 3.6, 3.0), WO, steps=[2, 3], mix=0.0)
    for k in range(3): C.paint(C.cap(grip, add(grip, (-ws * 4, -2 + k * 2)), 0.9), WO, steps=[2, 3], mix=0.0, edge=False)
    top_light(C, [CO, ST, fm['pump']])
    return C.image()


def frames(fm):
    D = lambda **k: draw(fm, **k)
    return [D(glow=0.5), D(glow=0.7, bob=1),
            D(gait=0.0, lean=0.04), D(gait=1.57, bob=-1), D(gait=3.14, lean=0.04), D(gait=4.71, bob=-1),
            D(gr=(14, -42), ang=-1.1, glow=0.7, lean=-0.05),                                                    # 6 scythe swinging up
            D(gr=(26, -16), ang=1.95, glow=1.0, lean=0.12, bob=2),                                               # 7 the stroke
            D(hurt=True, glow=0.2, lean=-0.15),                                                     # 8 hurt
            D(gr=(6, -50), ang=-1.75, glow=0.9, lean=-0.1),                                                     # 9 scythe high
            D(gr=(26, -10), ang=1.2, glow=0.6, lean=0.08),                                                      # 10 dragging back
            D(view='front', gait=0), D(view='front', gait=3.1, glow=0.7), D(view='back', gait=0), D(view='back', gait=3.1)]


if __name__ == '__main__':
    main('boss_autumn', frames, FORMS)
