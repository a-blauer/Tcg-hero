"""1.0: THE HARVEST WARDEN (144 px frames): the guardian of the autumn fields.

A scarecrow three men tall that walks. Its body is bundled straw bound with rope under a long tattered coat; its legs are two poles
wrapped in straw, its hands are knots of twig. Its head is a great pumpkin, the face carved in jagged slits with a fire burning
inside, under a broad-brimmed hat gone ragged at the edge; a crow sits on the brim. It carries a scythe as tall as itself and, to
strike, swings it up behind its head and brings it down.

Frames (the game's): 0-1 standing, the fire flickering; 2-5 the stalking walk; 6 the scythe swinging up; 9 the scythe high behind it;
7 the stroke, the blade down in front; 10 dragging it back; 8 hurt; 11-12 toward you; 13-14 away."""
import math
import numpy as np
from art101_rig import Canvas, R, shift, forms, rot, add, lerp, ik, blade, eye, seams, top_light, main
from art281_kit import step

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


LEAF = [R(['leaf_autumn:0', 'leaf_autumn:2', 'leaf_autumn:3', 'leaf_autumn:4', 'leaf_autumn:5']), R(['leaf_red:0', 'leaf_red:1', 'leaf_red:2', 'leaf_red:3', 'leaf_red:4']), R(['leaf_gold:0', 'leaf_gold:1', 'leaf_gold:2', 'leaf_gold:3', 'leaf_gold:4'])]
def leaves(C, at, r, k, n=26, seed=3):
    """Leaves blowing round and round a place. k: how far round they have gone."""
    rng = np.random.RandomState(seed)
    for i in range(n):
        a = rng.rand() * 6.28 + k * 6.28 * (0.6 + rng.rand() * 0.5); d = r * (0.35 + rng.rand() * 0.75); y = (rng.rand() - 0.5) * r * 2.2; x, y = at[0] + math.cos(a) * d, at[1] + y + math.sin(a) * d * 0.25
        if y > G - 2: y = G - 2 - rng.rand() * 6
        t = rng.rand() * 3.1 + k * 4; q = 2.2 + rng.rand() * 2.0; u = (math.cos(t) * q, math.sin(t) * q); v = (-u[1] * 0.45, u[0] * 0.45)
        C.paint(C.poly([(x - u[0], y - u[1]), (x + v[0], y + v[1]), (x + u[0], y + u[1]), (x - v[0], y - v[1])]), LEAF[i % 3], v=0.5, steps=[2, 3, 4], mix=0.0, cast=False)
def fray(C, k, seed=5):
    """It comes apart: k (0 to 1) of it is gone, from the edges in."""
    from scipy import ndimage
    rng = np.random.RandomState(seed); q = ndimage.gaussian_filter(rng.rand(*C.op.shape), 2.2); q = (q - q.min()) / (q.max() - q.min()); C.op &= q > 0.18 + k * 0.62
def pumpkin(C, fm, c, ang, glow, hurt, view='side'):
    PU, GL = fm['pump'], fm['glow']
    if glow > 1.0:                                                    # 1.18.0: the fire bursts out of the top of it
        for i, (dx, h) in enumerate(((-8, 14), (-3, 24), (3, 28), (8, 16), (0, 18))): C.flat(C.blob([(c[0] + dx - 4, c[1] - 6), (c[0] + dx - 3, c[1] - 10 - h * .5), (c[0] + dx + (2 if i % 2 else -2), c[1] - 10 - h), (c[0] + dx + 3, c[1] - 10 - h * .5), (c[0] + dx + 4, c[1] - 6)], 1), GL, 2 + i % 3 if i < 4 else 5, glow=True)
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


def draw(fm, view='side', bob=0.0, gr=(24, -14), ang=-0.1, glow=0.5, hurt=False, gait=None, lean=0.0, gf=(-20, -10), flare=0.0, legs=None, tip=0.0, gone=0.0, blow=None, bx=0.0, L=34, hands=None, scy=None, droop=0.0):
    """gait: how far through a stride. gr, gf: the near hand (it holds the scythe) and the far one, from the middle of him. legs: his two feet, if they
    are not under him. flare: how far his coat swings out. tip: the hat. gone: how much of him has turned to leaves; blow: how far round they have blown."""
    C = Canvas(S); ST, CO, WO = fm['straw'], fm['coat'], fm['wood']
    if view != 'side': draw_front(fm, C, view, bob, glow, gait, hands=hands, scy=scy, flare=flare, hurt=hurt, tip=tip, bx=bx, legs=legs, droop=droop, L=L)
    else: draw_side(fm, C, bob, gr, ang, glow, hurt, gait, lean, gf, flare, legs, tip, bx, L, droop)
    if gone: fray(C, gone)
    if blow is not None: leaves(C, (72.0 + bx, 92.0), 34, blow)
    top_light(C, [CO, ST, fm['pump']])
    return C.image()


def pole_leg(C, fm, hip, ft, far):
    ST, WO = fm['straw'], fm['wood']; kn = ik(hip, ft, 21, 21, 1)
    C.paint(C.limb([hip, kn, ft], [3.2, 3.0, 2.6]) & (C.yy < G), WO, steps=[1, 2] if far else [1, 2, 3], mix=0.2)
    C.paint(C.limb([hip, kn, lerp(kn, ft, 0.35)], [7, 5.6, 4.6]) & (C.yy < G), ST, steps=[1, 2] if far else [1, 2, 3], mix=0.2)
    if not far:
        for t in (0.5, 0.95): p = lerp(hip, kn, t); C.paint(C.cap(add(p, (-5, 0)), add(p, (5, 0)), 1.0), WO, steps=[2], mix=0.0)
    C.paint(C.ell(ft[0] + 2, ft[1] + 0.5, 4.0, 2.2) & (C.yy < G), WO, steps=[1, 2] if far else [1, 2, 3], mix=0.0)


def draw_side(fm, C, bob, gr, ang, glow, hurt, gait, lean, gf, flare, legs, tip, bx, L, droop):
    ST, CO, WO = fm['straw'], fm['coat'], fm['wood']
    cx, wy = 64.0 + bx, 98.0 + bob
    P = lambda o: add((cx, wy), rot(o, -lean))
    sil = C.blob([P(p) for p in ((-22, 6), (-20, -34), (18, -36), (23, 6))], 1)
    C.body_light(sil, flat=0.3, top=0.3)
    ft = [(cx - 6, G - 2), (cx + 8, G - 2)]
    if gait is not None:
        for i in range(2): d, h = step(gait - (0.5, 0.0)[i], 11.0, 0.6, 9.0); ft[i] = (cx + 1 + d, G - 2 - h)
    if legs is not None: ft = [(cx + q[0], G - 2 - q[1]) for q in legs]
    pole_leg(C, fm, P((-6, 2)), ft[0], True)
    # the far arm (a branch) and, when it swings, the scythe behind
    shF = P((-10, -30)); hF = P(gf); eF = ik(shF, hF, 15, 15, -1)
    C.paint(C.limb([eF, hF, add(hF, rot((-2, 4), 0))], [2.2, 1.8, 1.2]), WO, steps=[1, 2], mix=0.0)
    C.paint(C.limb([shF, eF], [5, 4.4]), CO, steps=[1, 2], mix=0.2)
    # coat over the straw body, ragged hem, straw bursting out at the cuffs and collar
    f0 = -flare * 7; coat = C.blob([P(p) for p in ((-22 + f0 * 1.4, 8 - abs(flare) * 4), (-20, -22), (-15, -38), (14, -40), (20, -28), (23 + f0 * .5, 8 - max(0, -flare) * 5))], 1)      # 1.0.1: a fuller coat, flared at the hem
    for k in range(9): coat |= C.tri(P((-22 + k * 5 + f0, 6)), P((-18 + k * 5 + f0, 6)), P((-20 + k * 5 + (k % 2) + f0 * 1.8, 14 + (k % 3) * 3 - abs(flare) * 5)))
    C.paint(coat, CO, steps=[1, 2, 3, 4], mix=0.5)
    for k in range(4): C.set(C.cap(P((-12 + k * 8, -30)), P((-18 + k * 11 + f0, 8)), 0.5) & coat, 1, CO)
    for a, b in ((P((-6, -26)), P((2, -22))), (P((4, -12)), P((12, -8)))):                    # patches
        C.paint(C.cap(a, b, 3.0) & coat, fm['pump'], steps=[1, 2], mix=0.2, edge=False)
    rope = C.cap(P((-22, -6)), P((23, -6)), 1.8) & coat; C.paint(rope, ST, steps=[1, 2, 3], mix=0.0, edge=False)
    for k in range(9):                                                # straw sticking out at the hem and the collar
        x = -20 + k * 4.8; blade(C, ST, P((x + f0 * .8, 10)), P((x + math.sin(k) * 3 + f0 * 1.8, 20 + (k % 3) * 3 - abs(flare) * 5)), 1.3, glint=False)
        if k < 6: blade(C, ST, P((-8 + k * 3.5, -38)), P((-9 + k * 3.5 + math.sin(k * 2) * 3, -44)), 1.0, glint=False)
    pole_leg(C, fm, P((6, 2)), ft[1], False)
    sh = P((10, -32)); grip = P(gr); behind = gr[0] < -6
    if behind: scythe(C, fm, grip, ang, L=L)
    # the pumpkin head and its hat
    hc = P((4 + droop * 7, -52 + droop * 9)); pumpkin(C, fm, hc, 0, glow, hurt)
    hat(C, fm, add(hc, (-1 + tip * 5, -11 + abs(tip) * 2)), -0.12 + (0.3 if hurt else 0) - lean * 0.5 - tip * 0.5 - droop * 0.35)
    # the scythe in the near hand
    if not behind: scythe(C, fm, grip, ang, L=L)
    el = ik(sh, grip, 18, 18, 1) if math.hypot(grip[0] - sh[0], grip[1] - sh[1]) < 35 else lerp(sh, grip, 0.55)
    C.paint(C.limb([el, grip], [2.4, 2.0]), WO, steps=[1, 2, 3], mix=0.0)
    C.paint(C.limb([sh, el], [5.5, 4.8]), CO, steps=[1, 2, 3, 4], mix=0.3)
    for k in range(3): blade(C, ST, add(el, (-2 + k * 2, 2)), add(el, (-3 + k * 3 + (grip[0] - el[0]) * 0.15, 7 + (grip[1] - el[1]) * 0.15)), 0.9, glint=False)
    C.paint(C.ell(*grip, 3.6, 3.0), WO, steps=[2, 3], mix=0.0)
    for k in range(3): C.paint(C.cap(grip, add(grip, (math.cos(k * 1.6 + 0.4) * 5, math.sin(k * 1.6 + 0.4) * 5)), 0.9), WO, steps=[2, 3], mix=0.0, edge=False)


def draw_front(fm, C, view, bob, glow, gait, hands=None, scy=None, flare=0.0, hurt=False, tip=0.0, bx=0.0, legs=None, droop=0.0, L=34):
    """hands: where his right and his left hand are from the middle of his chest (the first holds the scythe); scy: which way the scythe points."""
    ST, CO, WO = fm['straw'], fm['coat'], fm['wood']; cx = 72.0 + bx; wy = 98.0 + bob; back = view == 'back'
    C.body_light(C.poly([(cx - 16, wy), (cx - 18, wy - 38), (cx + 18, wy - 38), (cx + 16, wy)]), flat=0.3, top=0.3)
    for i, sgn in enumerate((-1, 1)):
        lift = step(gait - 0.5 * i, 9, 0.6, 9)[1] if gait is not None else 0.0
        hip = (cx + sgn * 7, wy); ft = (cx + sgn * 9, G - 2 - lift)
        if legs is not None: ft = (cx + legs[i][0], G - 2 - legs[i][1])
        kn = add(lerp(hip, ft, 0.5), (sgn * (2 + lift * .4 + max(0, bob) * .3), 0))
        C.paint(C.limb([hip, kn, ft], [2.8, 2.8, 2.6]) & (C.yy < G), WO, steps=[1, 2, 3], mix=0.2); C.paint(C.limb([hip, kn, lerp(kn, ft, 0.3)], [6, 5, 4.4]) & (C.yy < G), ST, steps=[1, 2, 3], mix=0.2); C.paint(C.ell(ft[0], ft[1] + .4, 4.2, 2.3) & (C.yy < G), WO, steps=[1, 2, 3], mix=0.0)
    ws = 1 if back else -1                                            # 1.0.1: the scythe in its right hand (our left as it faces us), gripped where the cross-piece ends
    H = [(37 * ws, -34), (-37 * ws, -34)] if hands is None else [(q[0] * ws * -1 if False else q[0] * ws, q[1]) for q in hands]
    grip = (cx + H[0][0], wy + H[0][1]); a_ = (0.05 if scy is None else scy) * ws; early = back
    if early: scythe(C, fm, grip, a_, out=ws, L=L if scy is not None else 27)
    # arms out like a scarecrow's cross-piece, or wherever they are
    for q in H:
        sg = 1 if q[0] >= 0 else -1; sh = (cx + sg * 13, wy - 33); hd = (cx + q[0], wy + q[1]); d = math.hypot(hd[0] - sh[0], hd[1] - sh[1]); el = lerp(sh, hd, 0.55) if d > 25 else ik(sh, hd, 14, 14, 1 if sg > 0 else -1)
        C.paint(C.limb([el, hd], [2.4, 2.2]), WO, steps=[1, 2, 3], mix=0.0); C.paint(C.limb([sh, el], [6.4, 6.6]), CO, steps=[1, 2, 3, 4], mix=0.5)
        for k in range(3): blade(C, ST, add(el, (sg * 2, -2 + k * 2)), add(lerp(el, hd, 0.75), (sg * 1, -3 + k * 3)), 1.0, glint=False)
    coat = C.blob([(cx - 16 - flare * 10, wy + 6 - flare * 3), (cx - 19, wy - 26), (cx - 17, wy - 39), (cx + 17, wy - 39), (cx + 19, wy - 26), (cx + 16 + flare * 10, wy + 6 - flare * 3)], 1)
    for k in range(8): w_ = 1 + flare * .55; coat |= C.tri((cx + (-16 + k * 4.5) * w_, wy + 4 - flare * 2), (cx + (-12 + k * 4.5) * w_, wy + 4 - flare * 2), (cx + (-14 + k * 4.5) * w_ * (1 + flare * .2), wy + 12 + (k % 3) * 3 - flare * 5))
    C.paint(coat, CO, steps=[1, 2, 3, 4], mix=0.5)
    C.paint(C.cap((cx - 17, wy - 6), (cx + 17, wy - 6), 1.6) & coat, ST, steps=[1, 2, 3], mix=0.0, edge=False)
    hc = (cx, wy - 52 + droop * 9)
    if back:
        m = C.ell(hc[0], hc[1], 15, 12.5); C.paint(m, fm['pump'], steps=[1, 2, 3, 4], mix=0.4, k=1.4)
        for dx in (-8, -3, 3, 8): C.set(C.ell(hc[0] + dx, hc[1], 0.7, 11) & m, 1, fm['pump'])
    else:
        pumpkin(C, fm, hc, 0, glow, hurt, view='front')
    hat(C, fm, add(hc, (tip * 5, -11 + abs(tip) * 2)), -tip * 0.4, crow=True, crow_x=16 if back else -16)      # the crow on the brim, seen from behind on the other side
    if not early: scythe(C, fm, grip, a_, out=ws, L=L if scy is not None else 27)
    for q in H:
        g_ = (cx + q[0], wy + q[1]); sg = 1 if q[0] >= 0 else -1; C.paint(C.ell(*g_, 3.6, 3.0), WO, steps=[2, 3], mix=0.0)
        for k in range(3): C.paint(C.cap(g_, add(g_, (sg * (4 if q is not H[0] else -4), -2 + k * 2)), 0.9), WO, steps=[2, 3], mix=0.0, edge=False)


def frames(fm):
    """Its own sheet: twenty-five pictures, as every creature's (Creature.STEPS)."""
    D = lambda **k: draw(fm, **k); q = lambda i: i / 8.0; bob = lambda i: (1, 0, -1, 0)[i % 4]
    side = [D(gait=q(i), bob=bob(i), lean=0.05, flare=(0.3, 0.5, 0.2, 0.1)[i % 4], gr=(24 + math.sin(q(i) * 6.28) * 2, -14), gf=(-20 + math.sin(q(i) * 6.28) * 5, -10)) for i in range(8)]
    fr = [D(view=v, gait=i / 4.0, bob=(1, -1)[i % 2], tip=(0.12, 0, -0.12, 0)[i]) for v in ('front', 'back') for i in range(4)]
    return [D(glow=0.5), D(glow=0.7, bob=1), side[0], side[2], side[4], side[6],
            D(gr=(14, -42), ang=-1.1, glow=0.7, lean=-0.05), D(gr=(26, -16), ang=1.95, glow=1.0, lean=0.12, bob=2), D(hurt=True, glow=0.2, lean=-0.15), D(gr=(6, -50), ang=-1.75, glow=0.9, lean=-0.1), D(gr=(26, -10), ang=1.2, glow=0.6, lean=0.08),
            fr[0], fr[2], fr[4], fr[6], side[1], side[3], side[5], side[7], fr[1], fr[5],
            D(view='front', hands=((30, -52), (-26, -48)), scy=0.5, glow=0.9, L=30), D(view='front', hands=((16, -12), (-4, -16)), scy=2.5, glow=1.0, bob=3, L=30), D(view='back', hands=((30, -50), (-26, -46)), scy=0.4, L=30), D(view='back', hands=((14, -44), (-6, -40)), scy=-0.5, bob=2, L=30)]


if __name__ == '__main__':
    main('boss_autumn', frames, FORMS)
