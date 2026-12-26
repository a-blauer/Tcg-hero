"""1.18.0: THE GREAT BEASTS. The second boss of a zone used to be one of its ordinary enemies drawn larger. Each is now a beast of its own, painted as the lords
are (art281_kit.py), with acts of its own: how it draws back for each move, strikes, runs, leaps, lies dazed, and falls.

    python3 art281_lords.py look beasts/<zone> [act ...]     draws its acts
    python3 art281_lords.py sheet beasts/<zone>              writes assets/creatures/beasts/<zone>.png (25 pictures, one row)
    python3 art281_lords.py acts beasts/<zone>               writes assets/creatures/beasts/<zone>_act.png and its part of data/boss_acts.json

(Old Bristleback has art211_boar.py, the Broodmother art101_broodmother.py.)"""
import math
import numpy as np
from art101_rig import Canvas, R, shift, rot, add, lerp, blade, eye, seams, top_light, ik, TOOTH, MOUTH
from art281_kit import step, leg4, WALK4, GALLOP4
S = 144; G = 141.0
INK = R(['ink:0'])
F_, B_ = dict(view='front'), dict(view='back')
def seq(n, fn): return [fn(i / n) for i in range(n)]
FM, DRAW, FRAMES, ACTS = {}, {}, {}, {}
def tooth(C, base, tip, w): blade(C, TOOTH, base, tip, w, glint=False)
def dust_(C, ramp, x, r, seed, n=6):
    """What flies up where something heavy lands."""
    rng = np.random.RandomState(seed); m = np.zeros(C.xx.shape, bool)
    for sg in (-1, 1):
        for i in range(3): q = 6.4 - i * 1.4; m |= C.ell(x + sg * (r * (.55 + i * .40) + rng.rand() * 2), G - 3 - rng.rand() * 3, q * 1.2, q * .8)
    C.paint(m & (C.yy < G) & ~C.op.copy(), ramp, steps=[2, 3, 4], mix=.4)
    for i in range(n): a = -math.pi * (.12 + .76 * i / (n - 1)); d = r * (1.0 + rng.rand() * .7); C.flat(C.ell(x + math.cos(a) * d * 1.3, G - 5 + math.sin(a) * d * .8, 1.3 + (i % 2) * .5, 1.2) & (C.yy < G) & ~C.op.copy(), ramp, 3 + i % 2)


# ================================================================== on four legs: the Hyena Matriarch, and Gravejaw
def four(p, base, LF, LH, stride=(9.0, 8.0), run=(26.0, 20.0)):
    """Where its body and its feet are in this pose. Gives (P: a place on the body, the tilt, [(foot, how folded)...], the phase of the gait)."""
    gait, rn, rear = p.get('gait'), p.get('run'), p.get('rear', 0.0); by, bx = p.get('by', 0.0), p.get('bx', 0.0); pitch = p.get('pitch', 0.0)
    if gait is not None: by += 1.3 * math.cos(gait * 12.566 + .4); pitch += .02 * math.sin(gait * 12.566)
    if rn is not None: a = 6.283 * rn; by += 1.0 - 4.6 * math.cos(a - .6 + math.pi) * .8; pitch += .12 * math.sin(a + .35)
    cx, cy = 64 + bx - rear * 8, 92 + by - rear * 12; tl = rear * .74 + pitch; P = lambda o: add((cx, cy), rot(o, tl)); ft = []; g = G - 2
    for i in range(4):                                                # far fore, far hind, near fore, near hind
        fr = i % 2 == 0; x, y = base[i], g; x += bx * (0 if rn is None else 1); fd = 0.0
        if gait is not None: d, h = step(gait - WALK4[i], stride[0], .62, stride[1]); x += d; y -= h; fd = h / 8.0 * .8
        if rn is not None: d, h = step(rn - GALLOP4[i], run[0], .30, run[1]); x += d + (4 if fr else -2); y -= h; fd = min(1.0, h / 14.0)
        if fr and rear: k = min(1.0, rear * 1.4); q = P((44 + (6 if i else 0), 16 - 9 * (i == 0))); x, y = x + (q[0] - x) * k, y + (q[1] - y) * k; fd = k * .7
        fs = p.get('feet') or {}
        if i in fs: f = fs[i]; x, y, fd = f[0], f[1], (f[2] if len(f) > 2 else 0.0)
        ft.append(((x, y), fd))
    return P, tl, ft, 6.283 * (rn if rn is not None else (gait or 0.0))


FM['steppe'] = dict(fur=R(['ink:0', 'bark_dark:1', 'bark:1', 'wood:2', 'wood_light:2', 'wood_light:3', 'wood_light:4']), spot=R(['ink:0', 'bark_dark:0', 'bark_dark:1', 'bark_dark:2']), mane=R(['ink:0', 'cloth_red:0', 'cloth_red:1', 'cloth_red:2', 'cloth_red:3', 'cloth_red:4']),
    dark=R(['ink:0', 'ink:1', 'bark_dark:0', 'bark_dark:1', 'bark_dark:2']), bone=R(['ink:1', 'bark_pale:0', 'bark_pale:2', 'salt:2', 'salt:4']), glow=R(['gold:1', 'magic_gold:0', 'magic_gold:1', 'magic_gold:2', 'magic_gold:3', 'magic_gold:4']), gold=R(['ink:1', 'gold:1', 'gold:2', 'gold:3', 'gold:4']), dust=R(['ink:1', 'sand:1', 'sand:2', 'sand:3', 'sand:4']))


def matriarch(fm, view='side', head=0.0, jaw=0.0, glow=.5, hurt=False, tail=0.0, up=0.0, bristle=0.0, dead=False, dust=0, sway=0.0, reach=0.0, roll=0.0, **p):
    """The Hyena Matriarch: high in the shoulder, low behind, a crest dyed red, and round her neck what is left of the last who came."""
    C = Canvas(S); FU, SP, MA, DK, BN, GL = (fm[k] for k in ('fur', 'spot', 'mane', 'dark', 'bone', 'glow'))
    if view != 'side': return matriarch_front(fm, C, view == 'back', head, jaw, glow, hurt, tail, up, bristle, sway, dust, **p)
    P, tl, ft, wv = four(p, (96, 40, 90, 36), None, None); rn = p.get('run') is not None
    if rn: head = max(head, .35); tail += .5
    hump, mid, rump = P((20, -6)), P((-4, 0)), P((-25, 6)); C.body_light(C.limb([rump, mid, hump], [15, 17, 22]) | C.limb([hump, P((38, -22))], [16, 11]), flat=.2, top=.3)
    leg4(C, FU, P((-22, 8)), ft[1][0], False, (17, 16, 14), (8.6, 5.4, 3.4), far=True, hoof=DK, fold=ft[1][1]); leg4(C, FU, P((22, 4)), ft[0][0], True, (22, 19, 8), (8.6, 5.2, 3.6), far=True, hoof=DK, fold=ft[0][1])
    tq = [P((-36, 0)), P((-46, 2 - tail * 9 + math.sin(wv) * 2)), P((-53, 8 - tail * 18 + math.sin(wv - .7) * 3)), P((-57, 16 - tail * 26 + math.sin(wv - 1.2) * 4))]
    C.paint(C.limb(tq[:3], [4.4, 3.6, 3.0]), FU, steps=[1, 2, 3], mix=.3); C.paint(C.blob([tq[1], add(tq[2], (-5, -2)), add(tq[3], (-3, 3)), add(tq[3], (3, 4)), add(tq[2], (4, 3))], 2), DK, steps=[2, 3, 4], mix=.3)
    na = head * .95 - up * .55; nk = add(P((26, -12)), rot((17 + reach * 8, -14 + head * 2), tl * .6 - na)); hd = tl * .5 - head * .62 + up * .75 - .10; H = lambda o: add(nk, rot(o, hd))
    # the crest: a stiff red mane from between her ears to the middle of her back
    for i in range(12):
        t = i / 11.0; r0 = lerp(H((-6, -7)), P((12, -26)), min(1, t * 1.9)) if t < .52 else lerp(P((12, -26)), P((-22, -12)), (t - .52) / .48); ln = (12 + 6 * math.sin(math.pi * min(1, t * 1.25))) * (1 + bristle * .5) * (1 - .35 * t); an = 2.0 + .35 * t - bristle * .22 + tl * .6 - na * .3 * (1 - t) + math.sin(wv + i) * .06
        blade(C, MA, add(r0, (0, 3)), add(r0, (math.cos(an) * ln, -math.sin(an) * ln)), 3.0 - t)
    body = C.limb([rump, mid, hump], [15, 17, 22]); C.paint(body, FU, steps=[1, 2, 3, 4, 5], mix=.55, pw=1.1)
    U = (C.xx - P((0, 0))[0]) * math.cos(tl) - (C.yy - P((0, 0))[1]) * math.sin(tl); V = (C.xx - P((0, 0))[0]) * math.sin(tl) + (C.yy - P((0, 0))[1]) * math.cos(tl)
    C.paint(body & (V > 12 - (U + 20) * .06 + np.sin(U * .5) * 1.2), FU, steps=[2, 3], mix=.4, edge=False)
    for u, v, r in ((-30, 2, 3.0), (-22, -3, 2.6), (-20, 7, 2.4), (-12, 1, 3.0), (-9, 9, 2.2), (-2, -6, 2.8), (1, 5, 2.6), (9, -13, 3.0), (12, 0, 2.8), (10, 9, 2.0), (22, -14, 2.4), (24, 2, 2.4)): C.flat(C.ell(*P((u, v)), r, r * .78, -tl) & body, SP, 1)
    leg4(C, FU, P((-24, 10)), ft[3][0], False, (18, 16, 14), (11.0, 6.4, 4.0), hoof=DK, fold=ft[3][1], steps=[1, 2, 3, 4]); C.set(C.ell(*add(P((-24, 12)), (0, 2)), 2.4, 2) & C.op, 1, SP)
    neck = C.limb([P((22, -8)), lerp(P((22, -8)), nk, .55), nk], [17, 13.5, 11]); C.paint(neck, FU, steps=[1, 2, 3, 4, 5], mix=.5)
    C.paint(neck & C.limb([P((14, -22)), add(nk, rot((-6, -8), hd))], [7, 5]), MA, steps=[1, 2, 3], mix=.4, edge=False)
    leg4(C, FU, P((18, 6)), ft[2][0], True, (22, 19, 8), (11.0, 6.4, 4.2), hoof=DK, fold=ft[2][1], steps=[1, 2, 3, 4])
    for i in (2, 3):                                                  # dark paws, claws
        f, fd = ft[i]; C.paint(C.ell(f[0] + 2, f[1] + .5, 5.4, 3.0, -fd * .8) & (C.yy < G), DK, steps=[2, 3, 4], mix=.2); [C.flat(C.ell(f[0] + 4 + k * 2.0, f[1] + 1.4, .8, .8), BN, 3) for k in range(2)] if fd < .4 else None
    # her necklace: a cord hung with small skulls and teeth
    a_, b_ = lerp(P((14, -24)), nk, .40), lerp(P((30, 6)), nk, .34); cord = [lerp(a_, b_, t) for t in (0, .25, .5, .75, 1)]; cord = [add(q, (3 * math.sin(math.pi * k / 4) + 1, 4 * math.sin(math.pi * k / 4))) for k, q in enumerate(cord)]
    C.paint(C.limb(cord, [1.2] * 5), DK, steps=[2, 3], mix=0)
    for k in (1, 2, 3):
        q = add(cord[k], (0, 4.5)); 
        if k == 2: C.paint(C.ell(q[0], q[1] + 1, 4.0, 3.8) | C.ell(q[0], q[1] + 4, 2.6, 2.2), BN, steps=[2, 3, 4], mix=.3); [C.set(C.ell(q[0] + s * 1.5, q[1] + 1, 1.0, 1.1), 0, BN) for s in (-1, 1)]
        else: tooth(C, add(q, (0, -3)), add(q, (0, 4)), 1.6)
    # the head: broad, blunt, a torn ear, one eye scarred
    J = lambda o: H(add((0, 5), rot((o[0], o[1] - 5), -jaw * .66)))
    ear = C.poly([H(p_) for p_ in ((-10, -5), (-14, -17), (-8, -21), (-5, -16), (-1, -19), (1, -8))]); C.paint(C.poly([H(p_) for p_ in ((-4, -8), (-4, -20), (2, -20), (5, -9))]), FU, steps=[1, 2], mix=.2)
    low = C.poly([J(p_) for p_ in ((-5, 4), (8, 5), (25, 4), (26, 8), (18, 12), (4, 13), (-6, 10))]); C.paint(low, FU, steps=[1, 2, 3], mix=.4)
    if jaw > .08:
        C.flat(C.poly([H((0, 4)), H((26, 4)), lerp(H((23, 5)), J((23, 5)), .5), J((25, 4)), J((2, 6))]), MOUTH, 0); C.flat(C.limb([J((4, 6)), J((14, 4.4)), J((21, 3 - jaw * 2))], [2.2, 2.0, 1.2]), R(['ink:0', 'cloth_pink:1', 'cloth_pink:2']), 2)
        for x, l_ in ((22, 5.5), (15, 3.5), (9, 3)): tooth(C, J((x, 5)), J((x + .6, 5 - l_)), 1.4)
    sk = C.blob([H(p_) for p_ in ((-11, -6), (-3, -12), (8, -11), (15, -6), (27, -4), (30, 0), (28, 5), (14, 7), (0, 9), (-10, 7))], 2); C.paint(sk, FU, steps=[2, 3, 4, 5], mix=.5)
    C.paint(sk & C.blob([H(p_) for p_ in ((14, -6), (28, -5), (31, 0), (28, 6), (15, 6), (11, 0))], 2), DK, steps=[2, 3, 4], mix=.35, edge=False); C.paint(C.ell(*H((28.5, -2.5)), 2.6, 2.2, -hd), INK, steps=[0], mix=0); C.paint(ear, FU, steps=[2, 3, 4], mix=.3); C.flat(C.poly([H(p_) for p_ in ((-9, -7), (-11, -16), (-7, -18), (-4, -9))]) & ear, SP, 1)
    for x, l_ in ((25, 6.5), (18, 4.0), (12, 3.4)): tooth(C, H((x, 4.5)), H((x + .5, 4.5 + l_ * (.75 if jaw < .08 else 1))), 1.5)
    if not dead: eye(C, GL, *H((8, -4.5)), 2.6, .7 if hurt else 1.5 + glow * .5, hd - .2, sock=DK, sock_step=0, socket=1.4, hot=5)
    else: C.set(C.cap(H((5.5, -4)), H((10.5, -4)), .7), 0, DK)
    C.set(C.cap(H((3, -11)), H((13, 3)), .55) & sk & ~C.ell(*H((8, -4.5)), 3.4, 2.6), 5, FU); C.flat(C.cap(H((3, -9)), H((12, -8.4)), 1.1) & sk, SP, 1)      # the scar over it, her brow
    if dust: dust_(C, fm['dust'], ft[2][0][0], 13, dust)
    C.op &= C.yy < G; top_light(C, [FU, MA])
    return C.image()


def matriarch_front(fm, C, back, head, jaw, glow, hurt, tail, up, bristle, sway, dust, by=0.0, bx=0.0, gait=None, run=None, rear=0.0, **_):
    FU, SP, MA, DK, BN, GL = (fm[k] for k in ('fur', 'spot', 'mane', 'dark', 'bone', 'glow')); ph = run if run is not None else (gait or 0.0); wv = 6.283 * ph; cx = 72 + sway * 3; moving = run is not None or gait is not None
    if gait is not None: by += 1.2 * math.cos(wv * 2); cx += 1.6 * math.sin(wv)
    if run is not None: by += -3 - 3 * math.sin(wv); head = max(head, .5)
    by -= rear * 12; C.body_light(C.ell(cx, 88 + by, 22, 24), flat=.2, top=.3)
    def legs(fore):
        near = fore != back
        for sg in (-1, 1):
            lift = 0.0
            if gait is not None: _, lift = step(gait - (.25 if fore else 0) - (.5 if sg > 0 else 0), 9, .62, 8)
            if run is not None: _, lift = step(run - (.46 if fore else 0) - (.12 if sg > 0 else 0), 9, .3, 19)
            if rear and fore: lift = max(lift, (32 if sg > 0 else 26) * rear)
            dx = 12 if near else 14; y = G - 2 - lift - (0 if near else 4); top = (cx + sg * (dx - 1), 98 + by); kn = (cx + sg * (dx + 2 + lift * .14), (top[1] + y) / 2 + lift * .1); m = C.limb([top, kn, (72 + sg * (dx + 1), y - 2)], [8.6, 5.4, 4.0]) & (C.yy < G - 1); C.paint(m, FU, steps=[1, 2, 3, 4] if near else [1, 1, 2], mix=.35)
            C.paint(C.ell(72 + sg * (dx + 1), y - .5, 5.2, 3.0 + min(1.5, lift * .08)) & (C.yy < G - 1), DK, steps=[2, 3, 4], mix=.2)
            if near and not back: [C.flat(C.ell(72 + sg * (dx + 1) + q * 2.2, y + 1, .7, .7), BN, 3) for q in (-1, 0, 1)]
    legs(back)
    if back: C.paint(C.limb([(cx + sway * 2, 62 + by), (cx + sway * 2, 74 + by)], [11, 15]), FU, steps=[1, 2, 3], mix=.4)
    body = C.ell(cx, 88 + by, 21, 24) if not back else C.ell(cx, 94 + by, 18, 20); 
    if back:
        top_ = C.ell(cx, 80 + by, 21, 20); C.paint(top_, FU, steps=[1, 2, 3, 4], mix=.5)
        hd0 = (cx + sway * 4, 60 + by + head * 18 - up * 8); C.paint(C.ell(*hd0, 12, 10), FU, steps=[1, 2, 3, 4], mix=.4)
        for sg in (-1, 1): e_ = C.poly([(hd0[0] + sg * 5, hd0[1] - 6), (hd0[0] + sg * 12, hd0[1] - 17), (hd0[0] + sg * 14, hd0[1] - 5)]); C.paint(e_, FU, steps=[1, 2, 3], mix=.3)
        for i in range(8): y = hd0[1] - 6 + i * (90 + by - hd0[1]) / 8; ln = (13 + 5 * math.sin(math.pi * i / 7)) * (1 + bristle * .4); blade(C, MA, (cx, y + 7), (cx + (i % 2 - .5) * 3, y - ln * .75), 4.2 - i * .2)
    C.paint(body, FU, steps=[1, 2, 3, 4, 5], mix=.55, pw=1.1)
    if back:
        for x, y in ((-10, 88), (-3, 82), (8, 86), (11, 97), (-12, 100), (3, 101), (-5, 95)): C.flat(C.ell(cx + x, y + by, 2.6, 2.2) & body, SP, 1)
        tq = [(cx, 96 + by), (cx + math.sin(wv) * 4, 108 + by - tail * 10), (cx + math.sin(wv - .7) * 7, 121 + by - tail * 22)]; C.paint(C.limb(tq, [4, 3.4, 4.4]), DK, steps=[2, 3, 4], mix=.3)
    legs(not back)
    if not back:
        hy = 66 + by + head * 22 - up * 8 - rear * 4; hx = cx + sway * 4; H = lambda x, y: (hx + x, hy + y); jy = jaw * 13
        for i in range(7): x = (i - 3) * 4.2; blade(C, MA, H(x * .8, -6), H(x * 1.35, -21 - (3 - abs(i - 3)) * 3.2 * (1 + bristle * .5)), 3.4)
        C.paint(C.limb([(cx, 86 + by), H(0, 4)], [17, 13]), FU, steps=[1, 2, 3, 4], mix=.45); C.paint(C.limb([(cx - 15, 80 + by), (cx - 8, 90 + by), (cx, 93 + by), (cx + 8, 90 + by), (cx + 15, 80 + by)], [1.2] * 5), DK, steps=[2, 3], mix=0)
        for x, y in ((-10, 90), (10, 90)): tooth(C, (cx + x, y + by - 2), (cx + x, y + by + 6), 1.6)
        q = (cx, 97 + by); C.paint(C.ell(q[0], q[1], 4.2, 4.0) | C.ell(q[0], q[1] + 3.4, 2.7, 2.2), BN, steps=[2, 3, 4], mix=.3); [C.set(C.ell(q[0] + s * 1.6, q[1], 1.0, 1.1), 0, BN) for s in (-1, 1)]
        for sg in (-1, 1): e_ = C.poly([H(sg * 6, -6), H(sg * 11, -20), H(sg * 15, -18), H(sg * 14, -5)] if sg > 0 else [H(-6, -6), H(-10, -19), H(-12, -13), H(-15, -17), H(-14, -4)]); C.paint(e_, FU, steps=[2, 3, 4], mix=.3); C.flat(C.poly([H(sg * 8, -7), H(sg * 11, -15), H(sg * 12, -7)]) & e_, SP, 1)
        if jy > 1: C.paint(C.blob([H(-9, 8), H(9, 8), H(8, 14 + jy), H(0, 17 + jy), H(-8, 14 + jy)], 1), FU, steps=[1, 2, 3], mix=.4); C.flat(C.blob([H(-7, 7), H(7, 7), H(6, 11 + jy), H(-6, 11 + jy)], 1), MOUTH, 0); C.flat(C.ell(*H(0, 11 + jy * .7), 3.4, 1.5 + jy * .22), R(['ink:0', 'cloth_pink:1', 'cloth_pink:2']), 2); [tooth(C, H(x, 12 + jy), H(x, 7 + jy), 1.3) for x in (-4.5, 4.5)]
        sk = C.blob([H(-14, -5), H(-7, -12), H(7, -12), H(14, -5), H(12, 3), H(8, 11), H(0, 13), H(-8, 11), H(-12, 3)], 2); C.paint(sk, FU, steps=[2, 3, 4, 5], mix=.5); C.paint(sk & C.ell(*H(0, 8), 8.5, 8), DK, steps=[2, 3, 4], mix=.35, edge=False); C.paint(C.ell(*H(0, 3.4), 3.6, 2.4), INK, steps=[0], mix=0)
        for x in (-6, -2.6, 2.6, 6): tooth(C, H(x, 9.5), H(x, 13.5 + jaw * 2), 1.3)
        for sg in (-1, 1): eye(C, GL, *H(sg * 7, -2.5), 2.4, .7 if hurt else 1.4 + glow * .5, sg * .35, sock=DK, sock_step=0, socket=1.4, hot=5)
        C.set(C.cap(H(-10, -9), H(-5, 5), .55) & sk & ~C.ell(*H(-7, -2.5), 3.2, 2.4), 5, FU)
    if dust: [dust_(C, fm['dust'], 72 + s * 13, 9, dust + s, 4) for s in (-1, 1)]
    C.op &= C.yy < G; top_light(C, [FU, MA])
    return C.image()


def std_frames(D, wind, hit, hurt, wind2=None, back_to=None, fw=None, fh=None, bw=None, bh=None, idle=None, n_side=None):
    """The twenty-five pictures of its own sheet (Creature.STEPS), from a drawing that walks (gait)."""
    side = [D(gait=i / 8.0) for i in range(8)]; fr = [D(view=v, gait=i / 4.0) for v in ('front', 'back') for i in range(4)]
    return [D(), D(**(idle or dict(by=1))), side[0], side[2], side[4], side[6], D(**wind), D(**hit), D(**hurt), D(**(wind2 or wind)), D(**(back_to or {})), fr[0], fr[2], fr[4], fr[6], side[1], side[3], side[5], side[7], fr[1], fr[5], D(**dict(F_, **(fw or {}))), D(**dict(F_, **(fh or {}))), D(**dict(B_, **(bw or {}))), D(**dict(B_, **(bh or {})))]
DRAW['steppe'] = matriarch
FRAMES['steppe'] = lambda fm: std_frames(lambda **k: matriarch(fm, **k), dict(by=5, head=.5, bristle=.6, jaw=.2, bx=-1), dict(by=2, head=.35, jaw=.9, reach=.7, bx=-4, glow=1.0), dict(rear=.18, up=.5, jaw=.5, hurt=True), dict(by=7, head=.62, bristle=1.0, bx=-2, jaw=.35), dict(head=.3, jaw=.3), dict(head=.5, by=4, bristle=1), dict(head=.7, jaw=1.0, by=3), dict(by=4, bristle=1), dict(by=2, head=.6), dict(by=1, head=.05))
def _matriarch():
    A = {}; F = lambda **k: dict(F_, **k); B = lambda **k: dict(B_, **k)
    A['crouch'] = dict(s=[dict(by=5, head=.4, bristle=.4, bx=-2), dict(by=9, head=.6, bristle=.8, bx=-5, jaw=.2, tail=.4), dict(by=11, head=.66, bristle=1.0, bx=-7, jaw=.35, tail=.6, pitch=-.04)], f=[F(by=4, head=.4, bristle=.5), F(by=8, head=.7, bristle=1.0, jaw=.3)], b=[B(by=4, bristle=.5), B(by=8, bristle=1.0, head=.4)])
    A['bite'] = dict(s=[dict(by=1, head=.35, jaw=1.0, reach=.8, bx=2, glow=1.0, feet={2: (98, 134, .3)}), dict(by=3, head=.42, jaw=1.0, reach=1.6, bx=6, glow=1.0, feet={2: (106, 139)}, tail=.6), dict(by=3, head=.46, jaw=.05, reach=1.5, bx=6, feet={2: (106, 139)}, tail=.5)], f=[F(head=.4, jaw=.9), F(head=.9, jaw=1.1, by=3, glow=1.0), F(head=.95, jaw=.05, by=4)], b=[B(head=.5), B(head=.7, by=2)], t=[.05, .08, .12])
    A['laugh'] = dict(s=[dict(head=.2, bristle=.3, by=2), dict(up=.5, jaw=.5, bristle=.6, head=0), dict(up=1.0, jaw=1.0, bristle=1.0, by=-1, bx=-2), dict(up=.85, jaw=.6, bristle=.9, by=1, bx=-2), dict(up=1.05, jaw=1.05, bristle=1.0, by=-1, bx=-2), dict(up=.88, jaw=.6, bristle=.9, by=1, bx=-2), dict(up=1.05, jaw=1.05, bristle=1.0, by=-1, bx=-2)], f=[F(head=.2), F(up=.7, jaw=1.0, bristle=1), F(up=.5, jaw=.5, bristle=.9, by=1), F(up=.8, jaw=1.1, bristle=1), F(up=.5, jaw=.5, bristle=.9, by=1)], b=[B(up=.6, bristle=1), B(up=.3, bristle=.9, by=1)])
    A['cackle'] = dict(s=[dict(up=1.0, jaw=1.05, bristle=1.0, by=-1), dict(up=.85, jaw=.55, bristle=.9, by=1)], f=[F(up=.8, jaw=1.1, bristle=1), F(up=.5, jaw=.5, bristle=.9, by=1)], b=[B(up=.6, bristle=1), B(up=.3, bristle=.9, by=1)], loop=9)
    A['toss'] = dict(s=[dict(head=.75, jaw=.2, by=4, bx=-2), dict(head=.1, up=.3, jaw=.9, bx=4, reach=.9, by=-1, glow=1), dict(up=.5, jaw=.7, bx=4, reach=.6, by=-1)], f=[F(head=.8, by=3), F(up=.4, jaw=1.0)], b=[B(head=.7, by=3), B(up=.4)], t=[.04, .07, .12])
    A['run'] = dict(s=seq(8, lambda k: dict(run=k, jaw=.5, glow=1.0, bristle=.4)), f=seq(6, lambda k: F(run=k, jaw=.6, glow=1.0)), b=seq(6, lambda k: B(run=k)), loop=16)
    A['hop'] = dict(s=[dict(by=11, head=.55, bristle=.8, bx=-4), dict(run=.30, pitch=.26, by=-2, jaw=.4), dict(run=.86, by=-6, pitch=.03, jaw=.8, reach=.6), dict(run=.45, pitch=-.18, by=-3, jaw=1.0, reach=.8, head=.5)], f=[F(by=9, head=.6), F(run=.25), F(run=.75, jaw=1.0)], b=[B(by=9), B(run=.25), B(run=.75)])
    A['bound'] = dict(s=[dict(by=12, head=.62, jaw=.5, dust=2, tail=.6), dict(by=8, head=.4), dict(by=3, head=.15)], f=[F(by=9, head=.7, jaw=.5, dust=2), F(by=3, head=.3)], t=[.09, .09, .10])
    A['wake'] = dict(s=[dict(by=22, head=.85, hurt=True, glow=.1, dead=True, feet={2: (108, 139), 0: (114, 139), 3: (30, 139), 1: (36, 139)}, tail=-.4), dict(by=22, head=.8, glow=.6, feet={2: (108, 139), 0: (114, 139), 3: (30, 139), 1: (36, 139)}, tail=-.2), dict(by=12, head=.5, glow=.8, bristle=.4), dict(by=3, head=.1, glow=1.0, bristle=.8, jaw=.3), dict(up=1.0, jaw=1.05, bristle=1.0, by=-1), dict(up=.85, jaw=.55, bristle=.9, by=1), dict(up=1.05, jaw=1.05, bristle=1.0, by=-1), dict(up=.85, jaw=.55, bristle=.9, by=1), dict(head=.3, bristle=.8, jaw=.3, by=3)])
    A['daze'] = dict(s=[dict(by=9 + i % 2, head=(1.0, 1.05, .95, 1.02)[i], hurt=True, glow=.1, jaw=.3, bx=(0, 1, 2, 1)[i], tail=-.5) for i in range(4)], loop=4)
    A['spent'] = dict(s=[dict(by=4, head=.62, jaw=.45, glow=.3, tail=-.3), dict(by=6, head=.7, jaw=.75, glow=.25, tail=-.3), dict(by=5, head=.66, jaw=.55, glow=.3, tail=-.3)], f=[F(by=4, head=.6, jaw=.5, glow=.3, hurt=True), F(by=6, head=.7, jaw=.85, glow=.3, hurt=True)], loop=4)
    lie = lambda k: {2: (104 + k * 14, 139, .5 * k), 0: (112 + k * 12, 139, .5 * k), 3: (30 - k * 10, 139, .9 * k), 1: (38 - k * 6, 139, .9 * k)}
    A['fall'] = dict(s=[dict(rear=.4, up=.9, jaw=1.1, hurt=True, bristle=1.0), dict(by=10, head=.4, jaw=.6, hurt=True, feet=lie(.2)), dict(by=22, head=.8, jaw=.4, hurt=True, pitch=-.06, feet=lie(.7), dust=2), dict(by=29, head=1.05, jaw=.35, hurt=True, dead=True, pitch=-.05, feet=lie(1), tail=-.9), dict(by=30, head=1.08, jaw=.25, hurt=True, dead=True, pitch=-.05, feet=lie(1.05), tail=-1.0)], t=[.2, .14, .13, .2, 9.])
    return A, {'*': dict(w='crouch', h='bite', r='run', s='wake', l='cackle'), 'bite': dict(w='crouch', h='bite', r=''), 'laugh': dict(w='laugh', l='cackle'), 'call': dict(w='laugh', h='cackle'), 'pounce': dict(w='crouch'), 'bones': dict(w='crouch', h='toss'), 'rouse': dict(w='laugh', h='bite')}
ACTS['steppe'] = _matriarch


FM['barrens'] = dict(bone=R(['ink:1', 'bark_pale:0', 'bark_pale:1', 'marble:1', 'marble:2', 'marble:3', 'marble:4']), stone=R(['ink:1', 'slate:0', 'slate:1', 'slate:2', 'slate:3', 'slate:4']), moss=R(['ink:0', 'leaf_dark:0', 'leaf_dark:1', 'leaf_dark:2', 'leaf_dark:3']), iron=R(['ink:0', 'coal:1', 'coal:2', 'coal:3', 'coal:4']),
    glow=R(['water_teal:1', 'magic_teal:0', 'magic_teal:1', 'magic_teal:2', 'magic_teal:3', 'magic_teal:4']), dust=R(['ink:1', 'barrens:1', 'barrens:2', 'barrens:3', 'barrens:4']))


def bleg(C, BN, top, foot, front, L, far, fold):
    """A leg of bare bones: thin, with a knob at every joint."""
    if front: an = add(foot, (-1.5 + fold * 6, -L[2] + abs(fold) * 2.5)); kn = ik(top, an, L[0], L[1], 1); pts = [top, kn, an, foot]
    else: hk = add(foot, (-L[2] * .32 - fold * 5, -L[2] * .95 + abs(fold) * 3)); st = ik(top, hk, L[0], L[1], 1); pts = [top, st, hk, foot]
    sp = [1, 2] if far else [2, 3, 4]; m = C.limb(pts, [3.2, 2.4, 2.0, 1.8]) & (C.yy < G - 1); C.paint(m, BN, steps=sp, mix=.2)
    for q, r in zip(pts[:3], (5.0, 3.8, 3.0)): C.paint(C.ell(*q, r, r * .9), BN, steps=sp, mix=.2)
    a = -fold * .9; pw = C.ell(foot[0] + 2, foot[1], 4.6, 2.4, a) & (C.yy < G - 1); C.paint(pw, BN, steps=sp, mix=.2)
    for k in (1, 3.6, 6.0): blade(C, BN, add(foot, rot((k, -.4), a)), add(foot, rot((k + 3.4, 1.8), a)), 1.3, far=far, glint=False)
    return pts
def wisp(C, GL, at, ln, a, seed, w=3.4, lv=3):
    """A tongue of ghost fire."""
    b = add(at, (math.cos(a) * ln * .5 + math.sin(seed) * 2, -math.sin(a) * ln * .5)); c = add(at, (math.cos(a + .25 * math.sin(seed * 1.7)) * ln, -math.sin(a + .25 * math.sin(seed * 1.7)) * ln)); C.flat(C.limb([at, b, c], [w, w * .62, .5]) & ~C.op.copy(), GL, lv - 1, glow=True); C.flat(C.limb([at, lerp(at, b, .9), lerp(b, c, .5)], [w * .55, w * .34, .3]), GL, lv + 1, glow=True)


def gravejaw(fm, view='side', head=0.0, jaw=0.0, glow=.5, hurt=False, tail=0.0, up=0.0, dead=False, dust=0, sway=0.0, reach=0.0, flare=0.0, heap=0.0, **p):
    """Gravejaw: what a very large dog leaves behind, with a cold fire in it. It wears the stone it was buried under, on the chain it was buried with."""
    C = Canvas(S); BN, ST, MO, IR, GL = (fm[k] for k in ('bone', 'stone', 'moss', 'iron', 'glow'))
    if view != 'side': return gravejaw_front(fm, C, view == 'back', head, jaw, glow, hurt, tail, up, sway, dust, flare, **p)
    P, tl, ft, wv = four(p, (98, 38, 90, 32), None, None, (10.0, 9.0), (28.0, 21.0)); rn = p.get('run') is not None; lit = glow if not dead else 0.0
    if rn: head = max(head, .32); tail += .6
    C.body_light(C.limb([P((-28, 0)), P((22, -2))], [13, 18]), flat=.2, top=.3)
    bleg(C, BN, P((-26, 4)), ft[1][0], False, (19, 18, 16), True, ft[1][1]); bleg(C, BN, P((24, 4)), ft[0][0], True, (22, 20, 9), True, ft[0][1])
    # the tail: a string of bones
    tq = [P((-34, -8)), P((-43, -8 - tail * 8 + math.sin(wv) * 2)), P((-51, -4 - tail * 14 + math.sin(wv - .7) * 3)), P((-58, 3 - tail * 18 + math.sin(wv - 1.2) * 4))]
    for i in range(7): t = i / 6.0 * 2.99; k = int(t); q = lerp(tq[k], tq[k + 1], t - k); C.paint(C.ell(*q, 3.0 - i * .28, 2.6 - i * .24), BN, steps=[2, 3, 4], mix=.2)
    # the fire in the hollow of it
    hol = C.limb([P((-24, 0)), P((22, 0))], [9, 15]); C.flat(hol, INK, 0)
    if lit > .05:
        C.flat(hol & C.limb([P((-12, 3)), P((18, 2))], [5 + lit * 3, 8 + lit * 4]), GL, 1, glow=True); C.flat(hol & C.limb([P((0, 4)), P((18, 3))], [2 + lit * 3, 4 + lit * 4]), GL, 3, glow=True); C.flat(hol & C.ell(*P((14, 3)), 2 + lit * 2.4, 2 + lit * 2.6), GL, 5, glow=True)
    for k in range(8):                                                # ribs
        u = -20 + k * 6; dp = 8 + 8 * math.sin(math.pi * (k + 1.5) / 9.5); C.paint(C.limb([P((u, -11)), P((u + 4, -3)), P((u + 3, dp - 1)), P((u - 1, dp + 3))], [1.9, 2.1, 1.7, 1.0]), BN, steps=[2, 3, 4], mix=.3)
    C.paint(C.limb([P((8, 15)), P((22, 14)), P((30, 6))], [2.0, 2.6, 2.4]), BN, steps=[1, 2, 3], mix=.2)      # breastbone
    pv = C.blob([P(q) for q in ((-34, -10), (-22, -13), (-18, -2), (-24, 7), (-33, 4))], 2); C.paint(pv, BN, steps=[2, 3, 4], mix=.35); C.flat(C.ell(*P((-26, -3)), 2.6, 3.2) & pv, INK, 0)
    sc = C.blob([P(q) for q in ((14, -15), (28, -13), (30, -2), (22, 8), (17, 0))], 2); C.paint(sc, BN, steps=[2, 3, 4], mix=.35)      # shoulder blade
    # the stone on its back, and the chain round it
    sa = tl + .13; at = P((-6, -14)); Q = lambda o: add(at, rot(o, sa)); slab = C.blob([Q(q) for q in ((-15, 3), (-16, -20), (-12, -28), (0, -31), (11, -28), (14, -20), (14, 3))], 1)
    for k in range(5): blade(C, MO, Q((-14 + k * 7, 2)), Q((-16 + k * 7.5, -7 - (k % 2) * 4)), 2.0)
    C.paint(slab, ST, steps=[2, 3, 4], mix=.5, flat=.5); C.set(slab & ~shift(slab, -2, 0), 1, ST); C.set(slab & ~shift(slab, 0, 1), 5, ST)
    for a_, b_ in (((-8, -20), (8, -20)), ((-9, -15), (6, -15)), ((-7, -10), (7, -10))): C.set(C.cap(Q(a_), Q(b_), .55) & slab, 1, ST)
    C.set(C.limb([Q((9, -28)), Q((5, -19)), Q((9, -11)), Q((6, -2))], [.7] * 4) & slab, 0, ST); mo = slab & C.limb([Q((-15, -4)), Q((-9, -1)), Q((8, 1))], [5, 3.4, 2.6]); C.paint(mo, MO, steps=[1, 2, 3], mix=.4, edge=False)
    for k in range(11):                                               # the spine over the foot of it: knuckles, each with a spur
        u = -32 + k * 6; q = P((u, -12 - 2 * math.sin(k * .5))); C.paint(C.ell(*q, 3.4, 2.9), BN, steps=[2, 3, 4], mix=.3)
        if k < 3 or k > 6: blade(C, BN, q, add(q, rot((-2, -7), tl)), 1.7)
    for a_, b_ in ((P((-14, -12)), P((-10, 14))), (P((6, -12)), P((8, 16)))):
        for i in range(6): t = (i + .5) / 6; q = lerp(a_, b_, t); q = (q[0] + 3 * math.sin(t * 3.14), q[1]); C.paint((C.ell(*q, 1.7, 2.3) & ~C.ell(*q, .5, 1.0)) if i % 2 else C.ell(*q, .9, 2.0), IR, steps=[2, 3, 4], mix=0, cast=False)
    pts = bleg(C, BN, P((-27, 6)), ft[3][0], False, (20, 18, 16), False, ft[3][1])
    na = head * .95 - up * .60; nb = P((28, -10)); nk = add(nb, rot((15 + reach * 9, -13 + head * 2), tl * .6 - na)); hd = tl * .5 - head * .60 + up * .75 - .08; H = lambda o: add(nk, rot(o, hd))
    if lit > .05:                                                     # its mane is fire
        for k in range(7): r0 = lerp(P((14, -15)), H((-6, -6)), k / 6.0); wisp(C, GL, r0, (11 + (k % 3) * 4) * (.75 + flare * .7 + lit * .25) + (4 if rn else 0), 2.0 + (.45 if rn else 0) + tl * .5 - na * .3, k * 1.3 + wv, 3.4 + flare)
    for k in range(5): q = lerp(nb, nk, k / 4.0); C.paint(C.ell(*q, 4.6 - k * .2, 3.8), BN, steps=[2, 3, 4], mix=.3); blade(C, BN, q, add(q, rot((-3, -7), tl * .6 - na)), 1.6)
    q0 = lerp(nb, nk, .30); C.paint(C.limb([add(q0, rot((-3, -6), -na)), add(q0, rot((3, 8), -na))], [3.0, 3.0]), IR, steps=[1, 2, 3], mix=.2)      # the collar, and the end of a chain
    ch = [add(q0, rot((3, 9), -na))]; 
    for k in range(4): ch.append(add(ch[-1], (math.sin(wv + k) * 1.4 - (2.4 if rn else 0), 4.4 - (1.4 if rn else 0)))); C.paint((C.ell(*lerp(ch[-2], ch[-1], .5), 1.7, 2.5) & ~C.ell(*lerp(ch[-2], ch[-1], .5), .5, 1.1)) if k % 2 == 0 else C.ell(*lerp(ch[-2], ch[-1], .5), 1.0, 2.2), IR, steps=[2, 3, 4], mix=0, cast=False)
    bleg(C, BN, P((21, 6)), ft[2][0], True, (22, 20, 9), False, ft[2][1])
    # the head: most of it is jaw
    J = lambda o: H(add((-1, 5), rot((o[0] + 1, o[1] - 5), -jaw * .70)))
    low = C.blob([J(q) for q in ((-5, 2), (4, 8), (14, 8), (30, 5), (33, 9), (27, 16), (12, 18), (-1, 14))], 1)
    if jaw > .08: C.flat(C.poly([H((0, 4)), H((29, 4)), lerp(H((27, 5)), J((28, 6)), .5), J((29, 6)), J((2, 7))]), INK, 0); C.flat(C.ell(*lerp(H((6, 5)), J((6, 8)), .5), 3 + jaw * 3, 1.5 + jaw * 3, -hd), GL, 2, glow=True) if lit else None; C.flat(C.ell(*lerp(H((5, 5)), J((5, 8)), .5), 1.6 + jaw * 1.6, .8 + jaw * 1.7, -hd), GL, 5, glow=True) if lit else None
    C.paint(low, BN, steps=[1, 2, 3, 4], mix=.4, flat=.4)
    for x, w, l_ in ((9, 2.2, 5), (15, 2.4, 6), (21, 2.4, 6), (28, 2.6, 9)): t_ = C.poly([J((x - w, 7)), J((x + w, 7)), J((x + w * .8, 7 - l_)), J((x - w * .8, 7 - l_))]) if x < 28 else C.tri(J((x - w, 7)), J((x + w, 7)), J((x + .5, 6 - l_))); C.paint(t_, TOOTH, v=.5, steps=[2, 3, 4], mix=0, edge=True)
    sk = C.blob([H(q) for q in ((-12, -4), (-7, -12), (3, -14), (12, -9), (22, -8), (33, -4), (35, 1), (29, 5), (8, 6), (-8, 6))], 1); C.paint(sk, BN, steps=[2, 3, 4, 5], mix=.45, flat=.4)
    C.flat(C.ell(*H((31, -2.5)), 2.2, 1.7, -hd) & sk, INK, 0); C.set(C.cap(H((14, -6)), H((27, -4)), .5) & sk, 2, BN); C.set(C.limb([H((-6, -10)), H((0, -5)), H((-3, 1))], [.5] * 3) & sk, 1, BN)
    for x, w, l_ in ((10, 2.0, 4), (16, 2.2, 5), (22, 2.2, 5), (29, 2.4, 8.5)): t_ = C.poly([H((x - w, 4)), H((x + w, 4)), H((x + w * .8, 4 + l_)), H((x - w * .8, 4 + l_))]) if x < 28 else C.tri(H((x - w, 4)), H((x + w, 4)), H((x + .5, 4 + l_))); C.paint(t_, TOOTH, v=.5, steps=[2, 3, 4], mix=0, edge=True)
    for e_, f_ in (((-9, -8), (-17, -15)), ((-4, -12), (-9, -21))): blade(C, BN, H(e_), H(f_), 3.0)                    # what is left of its ears
    C.flat(C.ell(*H((6, -5)), 5.0, 4.2, -hd) & sk, INK, 0)
    if lit > .05: C.flat(C.ell(*H((6.5, -5)), 2.4 + lit * .8, .9 if hurt else 1.7 + lit * .9), GL, 3, glow=True); C.flat(C.ell(*H((7, -5)), 1.2, .6 if hurt else 1.2), GL, 5, glow=True); wisp(C, GL, H((3, -8)), 7 + flare * 8 + lit * 3, 2.4 + hd, 2 + wv, 2.0) if not hurt else None
    if dust: dust_(C, fm['dust'], ft[2][0][0], 13, dust)
    C.op &= C.yy < G; top_light(C, [BN, ST])
    return C.image()


def gravejaw_front(fm, C, back, head, jaw, glow, hurt, tail, up, sway, dust, flare, by=0.0, bx=0.0, gait=None, run=None, rear=0.0, **_):
    BN, ST, MO, IR, GL = (fm[k] for k in ('bone', 'stone', 'moss', 'iron', 'glow')); wv = 6.283 * (run if run is not None else (gait or 0.0)); cx = 72 + sway * 3
    if gait is not None: by += 1.2 * math.cos(wv * 2); cx += 1.6 * math.sin(wv)
    if run is not None: by += -3 - 3 * math.sin(wv); head = max(head, .5)
    by -= rear * 12; C.body_light(C.ell(cx, 88 + by, 20, 22), flat=.2, top=.3)
    def legs(fore):
        near = fore != back
        for sg in (-1, 1):
            lift = 0.0
            if gait is not None: _, lift = step(gait - (.25 if fore else 0) - (.5 if sg > 0 else 0), 9, .62, 9)
            if run is not None: _, lift = step(run - (.46 if fore else 0) - (.12 if sg > 0 else 0), 9, .3, 20)
            if rear and fore: lift = max(lift, (32 if sg > 0 else 26) * rear)
            dx = 13 if near else 17; y = G - 2 - lift - (0 if near else 4); top = (cx + sg * (dx - 2), 94 + by); kn = (cx + sg * (dx + 3 + lift * .16), (top[1] + y) / 2 + lift * .1); ft = (72 + sg * (dx + 1), y); st = [2, 3, 4] if near else [1, 2]
            C.paint(C.limb([top, kn, ft], [3.4, 2.6, 2.0]) & (C.yy < G - 1), BN, steps=st, mix=.2); C.paint(C.ell(*top, 5.0, 4.6), BN, steps=st, mix=.2); C.paint(C.ell(*kn, 4.0, 3.6), BN, steps=st, mix=.2); C.paint(C.ell(ft[0], ft[1] - .5, 5.0, 2.8) & (C.yy < G - 1), BN, steps=st, mix=.2)
            if near and not back: [C.flat(C.ell(ft[0] + q * 2.4, ft[1] + 1, .8, 1.0), INK, 0) for q in (-.5, .5)]
    legs(back)
    def slab():
        O = lambda x, y: (cx + x, y + by); sl = C.blob([O(-16, 84), O(-17, 58), O(-13, 48), O(0, 44), O(13, 48), O(17, 58), O(16, 84)], 1); C.paint(sl, ST, steps=[2, 3, 4], mix=.5, flat=.5); C.set(sl & ~shift(sl, 0, 1), 5, ST); C.set(sl & ~shift(sl, -2, 0), 1, ST)
        for y in (57, 62, 67): C.set(C.cap(O(-8, y), O(7, y), .6) & sl, 1, ST)
        C.set(C.limb([O(9, 47), O(5, 56), O(10, 66), O(6, 80)], [.7] * 4) & sl, 0, ST); C.paint(sl & C.limb([O(-17, 76), O(-6, 82), O(12, 82)], [5, 3.4, 3]), MO, steps=[1, 2, 3], mix=.4, edge=False)
    if not back: slab()
    cg = C.ell(cx, 90 + by, 17, 19); C.flat(cg, INK, 0); C.flat(cg & C.ell(cx, 92 + by, 9 + glow * 4, 10 + glow * 4), GL, 1, glow=True); C.flat(cg & C.ell(cx, 93 + by, 5 + glow * 3, 5 + glow * 3), GL, 3, glow=True); C.flat(cg & C.ell(cx, 93 + by, 2 + glow * 2, 2 + glow * 2), GL, 5, glow=True)
    for k in range(5): y = 78 + by + k * 5.6; C.paint((C.cap((cx - 2, y - 2), (cx - 18, y + 4), 1.7) | C.cap((cx + 2, y - 2), (cx + 18, y + 4), 1.7)) & C.ell(cx, 90 + by, 18.5, 20.5), BN, steps=[2, 3, 4], mix=.3)
    if back:
        slab()
        for sg in (-1, 1):
            for i in range(5): q = (cx + sg * (15 - i * 1.0), 60 + by + i * 7); C.paint((C.ell(*q, 1.8, 2.5) & ~C.ell(*q, .5, 1.1)) if i % 2 else C.ell(*q, 1.0, 2.2), IR, steps=[2, 3, 4], mix=0, cast=False)
        C.paint(C.blob([(cx - 15, 92 + by), (cx, 86 + by), (cx + 15, 92 + by), (cx + 10, 106 + by), (cx - 10, 106 + by)], 2), BN, steps=[2, 3, 4], mix=.35)
        for i in range(7): C.paint(C.ell(cx + math.sin(wv - i * .5) * i * .9, 98 + by + i * 4.2 - tail * i * 2.4, 3.2 - i * .28, 2.8 - i * .2), BN, steps=[2, 3, 4], mix=.2)
        for k in range(5): wisp(C, GL, (cx - 8 + k * 4, 46 + by + head * 10), 9 + (k % 2) * 4 + flare * 7, 1.57 + (k - 2) * -.18, k * 1.3 + wv, 3.2)
    else: C.paint(C.cap((cx, 74 + by), (cx, 104 + by), 2.4), BN, steps=[2, 3, 4], mix=.3)
    legs(not back)
    if not back:
        hy = 64 + by + head * 24 - up * 8 - rear * 4; hx = cx + sway * 4; H = lambda x, y: (hx + x, hy + y); jy = 3 + jaw * 14
        for k in range(7): wisp(C, GL, H((k - 3) * 3.6, -6), 10 + (3 - abs(k - 3)) * 2.6 + flare * 8 + glow * 3, 1.57 - (k - 3) * .20, k * 1.3 + wv, 3.4)
        for k in range(3): C.paint(C.ell(*lerp((cx, 82 + by), H(0, 4), k / 2.0), 6.5, 4.6), BN, steps=[1, 2, 3], mix=.3)
        C.paint(C.limb([(cx - 11, 80 + by), (cx, 87 + by), (cx + 11, 80 + by)], [2.6] * 3), IR, steps=[1, 2, 3], mix=.2); [C.paint(C.ell(cx, 91 + by + i * 4, 1.0 + (i % 2), 2.2), IR, steps=[2, 3, 4], mix=0, cast=False) for i in range(3)]
        C.paint(C.blob([H(-11, 8), H(11, 8), H(10, 15 + jy), H(4, 20 + jy), H(-4, 20 + jy), H(-10, 15 + jy)], 1), BN, steps=[1, 2, 3, 4], mix=.4); C.flat(C.blob([H(-8, 8), H(8, 8), H(7, 13 + jy), H(-7, 13 + jy)], 1), INK, 0)
        if jaw > .2: C.flat(C.ell(*H(0, 10 + jy * .5), 3 + jaw * 3, 1 + jaw * 4), GL, 2, glow=True); C.flat(C.ell(*H(0, 10 + jy * .5), 1.6 + jaw * 1.4, .6 + jaw * 2), GL, 5, glow=True)
        for x in (-6, -2, 2, 6): C.paint(C.poly([H(x - 1.8, 14 + jy), H(x + 1.8, 14 + jy), H(x + 1.4, 9 + jy), H(x - 1.4, 9 + jy)]), TOOTH, v=.5, steps=[2, 3, 4], mix=0, edge=True)
        sk = C.blob([H(-12, -6), H(-6, -12), H(6, -12), H(12, -6), H(11, 2), H(8, 11), H(-8, 11), H(-11, 2)], 1); C.paint(sk, BN, steps=[2, 3, 4, 5], mix=.45, flat=.4)
        C.flat(C.poly([H(0, 2), H(-3, 7), H(3, 7)]) & sk, INK, 0)
        for x in (-6.6, -2.4, 2.4, 6.6): C.paint(C.poly([H(x - 1.8, 9), H(x + 1.8, 9), H(x + 1.4, 14.5), H(x - 1.4, 14.5)]) if abs(x) < 5 else C.tri(H(x - 2, 9), H(x + 2, 9), H(x, 18)), TOOTH, v=.5, steps=[2, 3, 4], mix=0, edge=True)
        for sg in (-1, 1): blade(C, BN, H(sg * 9, -8), H(sg * 17, -18), 3.0); C.flat(C.ell(*H(sg * 5.6, -2.5), 4.0, 3.8, sg * .3) & sk, INK, 0); C.flat(C.ell(*H(sg * 5.6, -2.5), 2.3, .8 if hurt else 1.9 + glow * .6), GL, 3, glow=True); C.flat(C.ell(*H(sg * 5.6, -2.5), 1.1, .6 if hurt else 1.1), GL, 5, glow=True)
    if dust: [dust_(C, fm['dust'], 72 + s * 14, 9, dust + s, 4) for s in (-1, 1)]
    C.op &= C.yy < G; top_light(C, [BN, ST])
    return C.image()
DRAW['barrens'] = gravejaw
FRAMES['barrens'] = lambda fm: std_frames(lambda **k: gravejaw(fm, **k), dict(by=5, head=.5, flare=.5, jaw=.2, bx=-1), dict(by=2, head=.32, jaw=.9, reach=.5, bx=-6, glow=1.0), dict(rear=.16, up=.5, jaw=.5, hurt=True, glow=.3), dict(by=8, head=.62, flare=1.0, bx=-2, jaw=.35, glow=.9), dict(head=.3, jaw=.3, bx=-3), dict(head=.5, by=4, flare=1), dict(head=.7, jaw=1.0, by=3, glow=1), dict(by=4, flare=1), dict(by=2, head=.6), dict(by=1, head=.05, glow=.7, flare=.2))
def _gravejaw():
    A = {}; F = lambda **k: dict(F_, **k); B = lambda **k: dict(B_, **k)
    A['crouch'] = dict(s=[dict(by=5, head=.4, flare=.3, bx=-2), dict(by=10, head=.62, flare=.7, bx=-5, jaw=.2, tail=.4, glow=.8), dict(by=12, head=.68, flare=1.0, bx=-7, jaw=.4, tail=.7, pitch=-.04, glow=1.0)], f=[F(by=4, head=.4, flare=.4), F(by=8, head=.7, flare=1.0, jaw=.3, glow=1.0)], b=[B(by=4, flare=.4), B(by=8, flare=1.0, head=.4)])
    A['snap'] = dict(s=[dict(by=1, head=.32, jaw=1.1, reach=.8, bx=2, glow=1.1), dict(by=3, head=.42, jaw=1.1, reach=1.5, bx=5, glow=1.2, tail=.6), dict(by=3, head=.46, jaw=.0, reach=1.4, bx=5, tail=.5)], f=[F(head=.4, jaw=.9), F(head=.9, jaw=1.2, by=3, glow=1.1), F(head=.95, jaw=.0, by=4)], b=[B(head=.5), B(head=.7, by=2)], t=[.05, .08, .12])
    A['howl'] = dict(s=[dict(head=.4, flare=.2, by=3), dict(head=.0, up=.3, jaw=.1, flare=.5, glow=.8), dict(up=.95, jaw=.6, flare=1.0, by=-1, bx=-3, glow=1.1), dict(up=1.15, jaw=.75, flare=1.3, by=-2, bx=-4, glow=1.25), dict(up=1.1, jaw=.68, flare=1.15, by=-2, bx=-4, glow=1.15), dict(up=1.15, jaw=.75, flare=1.35, by=-2, bx=-4, glow=1.25)], f=[F(head=.3), F(up=.5, jaw=.4, flare=.7, glow=.9), F(up=1.0, jaw=1.0, flare=1.3, glow=1.2), F(up=.95, jaw=.9, flare=1.1, glow=1.1)], b=[B(up=.6, flare=.8), B(up=1.0, flare=1.3, by=-1)])
    A['wail'] = dict(s=[dict(up=1.15, jaw=.75, flare=1.35, by=-2, bx=-4, glow=1.25), dict(up=1.1, jaw=.66, flare=1.1, by=-2, bx=-4, glow=1.1)], f=[F(up=1.0, jaw=1.0, flare=1.3, glow=1.2), F(up=.95, jaw=.9, flare=1.1, glow=1.1)], b=[B(up=1.0, flare=1.3, by=-1), B(up=.9, flare=1.1, by=-1)], loop=8)
    A['dig'] = dict(s=[dict(by=9, head=1.0, feet={2: (104, 134, .2)}, tail=1.0, dust=2), dict(by=10, head=1.05, feet={2: (88, 130, .6), 0: (110, 133, .2)}, tail=1.2, dust=3), dict(by=9, head=1.0, feet={2: (104, 134, .2), 0: (94, 131, .6)}, tail=1.0, dust=4), dict(by=10, head=1.05, feet={2: (88, 130, .6), 0: (110, 133, .2)}, tail=1.2, dust=5)], f=[F(by=8, head=1.0, dust=2), F(by=9, head=1.05, dust=3)], loop=9)
    A['run'] = dict(s=seq(8, lambda k: dict(run=k, jaw=.45, glow=1.0, flare=.6)), f=seq(6, lambda k: F(run=k, jaw=.6, glow=1.0, flare=.6)), b=seq(6, lambda k: B(run=k, flare=.6)), loop=16)
    A['hop'] = dict(s=[dict(by=11, head=.55, flare=.8, bx=-4), dict(run=.30, pitch=.26, by=-2, jaw=.4), dict(run=.86, by=-6, pitch=.03, jaw=.8), dict(run=.45, pitch=-.18, by=-3, jaw=1.0, head=.5)], f=[F(by=9, head=.6), F(run=.25), F(run=.75, jaw=1.0)], b=[B(by=9), B(run=.25), B(run=.75)])
    A['bound'] = dict(s=[dict(by=12, head=.62, jaw=.5, dust=2, tail=.6), dict(by=8, head=.4), dict(by=3, head=.15)], f=[F(by=9, head=.7, jaw=.5, dust=2), F(by=3, head=.3)], t=[.09, .09, .10])
    lie = lambda k: {2: (108 + k * 14, 139, .4 * k), 0: (116 + k * 12, 139, .4 * k), 3: (22 - k * 10, 139, .8 * k), 1: (30 - k * 6, 139, .8 * k)}
    A['wake'] = dict(s=[dict(by=30, head=1.0, hurt=True, dead=True, feet=lie(1), tail=-1.0), dict(by=30, head=1.0, glow=.3, hurt=True, feet=lie(1), tail=-1.0), dict(by=24, head=.85, glow=.7, flare=.3, feet=lie(.6), tail=-.6, dust=2), dict(by=12, head=.5, glow=.9, flare=.6), dict(by=1, head=.1, glow=1.0, flare=.8, jaw=.3), dict(up=.95, jaw=.6, flare=1.0, by=-1, bx=-3, glow=1.1), dict(up=1.15, jaw=.75, flare=1.35, by=-2, bx=-4, glow=1.25), dict(up=1.1, jaw=.68, flare=1.15, by=-2, bx=-4, glow=1.15), dict(head=.3, flare=.8, jaw=.4, by=3, glow=1.0)])
    A['daze'] = dict(s=[dict(by=10 + i % 2, head=(1.0, 1.05, .95, 1.02)[i], hurt=True, glow=.15, jaw=.4, bx=(0, 1, 2, 1)[i], tail=-.6) for i in range(4)], loop=4)
    A['spent'] = dict(s=[dict(by=5, head=.62, jaw=.35, glow=.3, tail=-.3), dict(by=7, head=.7, jaw=.6, glow=.25, tail=-.3), dict(by=6, head=.66, jaw=.45, glow=.3, tail=-.3)], f=[F(by=4, head=.6, jaw=.4, glow=.3, hurt=True), F(by=6, head=.7, jaw=.7, glow=.3, hurt=True)], loop=3)
    A['fall'] = dict(s=[dict(rear=.4, up=.9, jaw=1.1, hurt=True, flare=1.4, glow=1.3), dict(by=10, head=.4, jaw=.7, hurt=True, feet=lie(.2), glow=.7, flare=.4), dict(by=22, head=.8, jaw=.5, hurt=True, pitch=-.06, feet=lie(.7), dust=2, glow=.35), dict(by=31, head=1.05, jaw=.45, hurt=True, dead=True, pitch=-.05, feet=lie(1), tail=-1.0), dict(by=32, head=1.08, jaw=.3, hurt=True, dead=True, pitch=-.05, feet=lie(1.05), tail=-1.1)], t=[.2, .14, .13, .2, 9.])
    return A, {'*': dict(w='crouch', h='snap', r='run', s='wake', l='wail'), 'howl': dict(w='howl', l='wail', h='wail'), 'ghosts': dict(w='howl', l='wail', h='wail'), 'bury': dict(w='dig', h='dig'), 'rouse': dict(w='howl', h='snap')}
ACTS['barrens'] = _gravejaw


# ================================================================== on two: the Slag Golem, Old Whitemane, Old Rotcap
def two(p, A=10.0, H=9.0, w=11.0):
    """Hip, lean and feet of something that walks on two legs. Gives (hip, up: a place above the hip, [(far foot, fold), (near foot, fold)], phase)."""
    gait = p.get('gait'); by, bx = p.get('by', 0.0), p.get('bx', 0.0); lean = p.get('lean', 0.0)
    if gait is not None: by += -1.0 + 2.2 * math.cos(gait * 12.566 + .5); lean += .03 * math.sin(gait * 12.566 + 1)
    hip = (64 + bx, 100 + by); U = lambda o: add(hip, rot(o, -lean)); ft = []
    for i in (0, 1):
        x, y, fd = 64 + bx * .3 + (-w if i == 0 else w * .7), G - 2, 0.0
        if gait is not None: d, h = step(gait + (.5 if i == 0 else 0), A, .62, H); x = 64 + d + (-2 if i == 0 else 2); y -= h; fd = h / H * .5
        fs = p.get('feet') or {}
        if i in fs: f = fs[i]; x, y, fd = f[0], f[1], (f[2] if len(f) > 2 else 0.0)
        ft.append(((x, y), fd))
    return hip, U, ft, 6.283 * (gait or 0.0), lean
def rockpoly(at, r, seed, n=8, sx=1.0, sy=1.0, a0=0.0):
    rng = np.random.RandomState(seed); return [(at[0] + math.cos(a0 + 6.283 * i / n) * r * sx * (.84 + rng.rand() * .28), at[1] + math.sin(a0 + 6.283 * i / n) * r * sy * (.84 + rng.rand() * .28)) for i in range(n)]
def rock(C, RK, at, r, seed, steps=(1, 2, 3, 4), sx=1.0, sy=1.0, a0=0.0, n=8):
    m = C.poly(rockpoly(at, r, seed, n, sx, sy, a0)) & (C.yy < G); C.paint(m, RK, steps=list(steps), mix=.45, flat=.55); return m
def crack(C, GL, pts, w, mask, lv=3): C.flat(C.limb(pts, [w] * len(pts)) & mask, GL, lv, glow=True)
def puff_(C, ramp, at, k, seed, n=4):
    for i in range(n): x = at[0] - i * 3.2 * k + math.sin(seed + i * 2) * 2.4; y = at[1] - 3 - i * 6.0; C.flat(C.ell(x, y, 3.0 + i * 1.2, 2.6 + i) & ~C.op.copy(), ramp, 3 + i % 2)


FM['volcanic'] = dict(rock=R(['ink:0', 'basalt:1', 'basalt:2', 'basalt:3', 'basalt:4', 'basalt:5']), slag=R(['ink:0', 'rust:0', 'rust:1', 'rust:2', 'rust:3', 'rust:4']), iron=R(['ink:0', 'coal:1', 'coal:2', 'coal:3', 'coal:4']), glow=R(['ember:0', 'ember:1', 'fire:1', 'fire:2', 'fire:3', 'fire:4', 'fire:5']), smoke=R(['ink:0', 'coal:1', 'coal:2', 'coal:3', 'coal:4', 'neutral:3']), dust=R(['ink:0', 'basalt:2', 'basalt:3', 'basalt:4', 'basalt:5']))


def slag(fm, view='side', near=None, far=None, glow=.6, hurt=False, jaw=0.0, head=0.0, open_=0.0, blob=0.0, dust=0, smoke=0, dead=False, heap=0.0, sway=0.0, hands=None, **p):
    """The Slag Golem: a furnace that was walked out of. A grate in its belly, two broken stacks on its back, and arms made of what ran out of it."""
    C = Canvas(S); RK, SL, IR, GL = (fm[k] for k in ('rock', 'slag', 'iron', 'glow')); lit = 0.0 if dead else glow
    if view != 'side': return slag_front(fm, C, view == 'back', glow, hurt, jaw, head, open_, dust, smoke, sway, hands, **p)
    hip, U, ft, wv, lean = two(p, 11.0, 10.0, 12.0); fN = near or (94 + p.get('bx', 0), 116 + p.get('by', 0) * .5); fF = far or (46 + p.get('bx', 0), 114 + p.get('by', 0) * .5)
    if p.get('gait') is not None: s_ = math.sin(wv); fN = (92 - 15 * s_, 114 - 3 * abs(s_)); fF = (56 + 15 * s_, 112 - 3 * abs(s_))
    C.body_light(C.poly([U(q) for q in ((-26, 6), (-34, -30), (-20, -54), (18, -56), (34, -34), (26, 6))]), flat=.3, top=.35)
    def leg(i, st):
        (x, y), fd = ft[i]; top = U((-9 if i == 0 else 9, 0)); kn = ((top[0] + x) / 2 + 5, (top[1] + y) / 2 - 1); rock(C, RK, lerp(top, kn, .45), 12, 3 + i, st, 1.0, 1.05); rock(C, RK, lerp(kn, (x, y - 8), .55), 11, 5 + i, st, .95, 1.1); f = C.poly([(x - 10, y + 2), (x - 9, y - 7), (x + 2, y - 10), (x + 12, y - 6), (x + 14, y + 2)]) & (C.yy < G); C.paint(f, RK, steps=st, mix=.4, flat=.5)
        if lit > .1: crack(C, GL, [add(kn, (-3, -2)), add(kn, (2, 3)), add(kn, (0, 9))], .6, C.op, 3)
    def arm(sh, f, st, near_):
        el = ik(sh, f, 27, 30, -1 if f[1] < sh[1] + 8 else 1) if near_ else ik(sh, f, 27, 30, -1 if f[1] < sh[1] + 8 else 1); rock(C, RK, lerp(sh, el, .55), 9.5, 11 + near_, st, 1.0, 1.2); q = rock(C, SL, lerp(el, f, .38), 11.5, 13 + near_, st, 1.05, 1.15); fm_ = rock(C, RK, f, 14.5 if near_ else 12.5, 17 + near_, st, 1.1, 1.0, n=9)
        if lit > .1:
            for a_ in (.6, 1.5, 2.5): c0 = add(f, (math.cos(a_) * 4, math.sin(a_) * 3)); crack(C, GL, [c0, add(c0, (math.cos(a_) * 7, math.sin(a_) * 6))], .5 + lit * .5, fm_, 3 + int(lit > .9))
            C.flat(C.ell(*el, 4.6, 4.2) & ~q, GL, 3, glow=True); crack(C, GL, [lerp(el, f, .15), add(lerp(el, f, .4), (3, 0)), lerp(el, f, .62)], .5 + lit * .5, q, 4)
        return el
    leg(0, (1, 2)); arm(U((-14, -40)), fF, (1, 2), 0)
    # two stacks on its back
    for (x, h, a_) in ((-20, 28, .22), (-8, 34, .06)):
        b0 = U((x, -46)); T_ = lambda o: add(b0, rot(o, a_ - lean)); st_ = C.poly([T_((-6, 6)), T_((-5, -h)), T_((5, -h + 3)), T_((6, 6))]); C.paint(st_, IR, steps=[1, 2, 3, 4], mix=.4); C.paint(C.poly([T_((-6.6, -h + 7)), T_((-6.6, -h + 1)), T_((6.6, -h + 3)), T_((6.6, -h + 9))]), IR, steps=[2, 3, 4], mix=.3); C.flat(C.ell(*T_((0, -h + 1)), 4.2, 1.8), GL if lit > .5 else INK, 3 if lit > .5 else 0, glow=lit > .5)
        if smoke and not dead: puff_(C, fm['smoke'], T_((0, -h)), 1.0, smoke + x)
    rock(C, SL, U((-22, -34)), 15, 21, (1, 2, 3), 1.0, 1.1); rock(C, RK, U((-12, -48)), 13, 22, (1, 2, 3))
    bd = C.poly([U(q) for q in ((-24, 5), (-31, -18), (-28, -42), (-8, -54), (14, -54), (27, -40), (30, -16), (22, 6), (0, 10))]); C.paint(bd, RK, steps=[1, 2, 3, 4], mix=.5, flat=.45); seams(C, bd, RK, period=15, ang=.5 - lean, amp=3, origin=hip, lit=1)
    rock(C, SL, U((-16, -10)), 10, 24, (1, 2, 3), 1.2, 1.0); C.paint(bd & C.limb([U((-26, -40)), U((-10, -50)), U((8, -52))], [6, 5, 4]), SL, steps=[1, 2, 3], mix=.4, edge=False)
    # the mouth of the furnace, seen from a little to one side, and the grate over it
    fc = U((15, -17)); K = lambda o: add(fc, rot(o, -lean)); mouth = C.blob([K(q) for q in ((-11, 12), (-12, -4), (-5, -13), (6, -13), (12, -4), (11, 12))], 2) & bd; C.paint(C.blob([K((q[0] * 1.22, q[1] * 1.18)) for q in ((-11, 12), (-12, -4), (-5, -13), (6, -13), (12, -4), (11, 12))], 2) & bd, IR, steps=[1, 2, 3, 4], mix=.3); C.flat(mouth, INK, 0)
    if lit > .05:
        for q, lv in ((1.0, 1), (.8, 3), (.55, 4), (.3, 6 if lit > .9 else 5)): C.flat(mouth & C.ell(*K((0, 4 + (1 - q) * 5)), 12 * q * (.75 + lit * .3), 15 * q * (.6 + lit * .45)), GL, lv, glow=True)
    if open_ < .5:
        for k in range(4): x = -8 + k * 5.4; C.paint(C.cap(K((x, -13)), K((x, 12)), 1.0) & mouth, IR, steps=[2, 3], mix=0, edge=False)
        C.paint(C.cap(K((-11, 1)), K((11, 1)), 1.0) & mouth, IR, steps=[2, 3], mix=0, edge=False)
    if lit > .1: [crack(C, GL, [U(q) for q in L], .5 + lit * .5, bd, 3 + int(lit > .9)) for L in (((4, -36), (10, -44), (8, -52)), ((-8, -24), (-2, -30), (-4, -38)), ((-18, -4), (-24, -14)))]
    leg(1, (1, 2, 3, 4))
    # the head: a lump sunk between its shoulders, a slot for a mouth
    hc = U((17, -56)); hd = -lean * .6 - head; H = lambda o: add(hc, rot(o, hd)); hm = C.poly([H(q) for q in ((-12, 7), (-13, -7), (-5, -14), (7, -13), (13, -5), (13, 5), (6, 10))]); C.paint(hm, RK, steps=[2, 3, 4, 5], mix=.45, flat=.5); C.paint(hm & C.poly([H(q) for q in ((-13, -4), (-5, -15), (8, -14), (13, -6), (0, -8))]), SL, steps=[2, 3], mix=.3, edge=False)
    if jaw > .1: jm = C.poly([H(q) for q in ((-1, 5), (13, 5), (12, 9 + jaw * 7), (2, 10 + jaw * 7))]); C.paint(jm, RK, steps=[1, 2, 3], mix=.4, flat=.5); C.flat(C.poly([H(q) for q in ((2, 4), (13, 4), (11, 6 + jaw * 6), (3, 7 + jaw * 6))]), GL if lit else INK, 3 if lit else 0, glow=lit > 0); C.flat(C.poly([H(q) for q in ((4, 4), (12, 4), (10, 4 + jaw * 5), (5, 4 + jaw * 5))]), GL if lit else INK, 5 if lit else 0, glow=lit > 0)
    else: C.flat(C.cap(H((3, 4)), H((13, 3)), 1.0) & hm, GL if lit else INK, 4 if lit else 0, glow=lit > 0)
    if lit: C.flat(C.poly([H((2, -5)), H((10, -4 + (1.6 if hurt else 0))), H((10, -1)), H((3, -1.4))]) & hm, GL, 3 if hurt else 5, glow=True)
    else: C.flat(C.cap(H((3, -3)), H((9, -3)), 1.0) & hm, INK, 0)
    sh = U((12, -44)); 
    if blob: C.paint(C.ell(fN[0], fN[1] - 12 - blob * 3, 7 + blob * 4, 6 + blob * 4), SL, steps=[1, 2], mix=.3); C.flat(C.ell(fN[0], fN[1] - 12 - blob * 3, 5 + blob * 4, 4.4 + blob * 4), GL, 4, glow=True); C.flat(C.ell(fN[0] + 1, fN[1] - 13 - blob * 3, 2.6 + blob * 2, 2.2 + blob * 2), GL, 6, glow=True)
    arm(sh, fN, (1, 2, 3, 4), 1); rock(C, RK, add(sh, (-3, -5)), 15.5, 31, (1, 2, 3, 4), 1.1, .95, n=9); C.paint(C.on(C.ell(sh[0] - 5, sh[1] - 13, 11, 5), RK), SL, steps=[2, 3], mix=.3, edge=False)
    if dust: dust_(C, fm['dust'], fN[0] if fN[1] > 118 else ft[1][0][0], 15, dust, 7)
    C.op &= C.yy < G; top_light(C, [RK, SL])
    return C.image()


def slag_front(fm, C, back, glow, hurt, jaw, head, open_, dust, smoke, sway, hands, by=0.0, bx=0.0, gait=None, lean=0.0, feet=None, **_):
    RK, SL, IR, GL = (fm[k] for k in ('rock', 'slag', 'iron', 'glow')); wv = 6.283 * (gait or 0); cx = 72 + sway * 4; hs = hands or ((-39, 112), (39, 112))
    if gait is not None: by += -1 + 2.0 * math.cos(wv * 2 + .5); cx += 3.2 * math.sin(wv); s_ = math.sin(wv); hs = ((-38, 110 + 5 * s_), (38, 110 - 5 * s_))
    O = lambda x, y: (cx + x, y + by + lean * 10 * (100 - y) / 50); C.body_light(C.ell(cx, 72 + by, 34, 38), flat=.3, top=.35)
    for sg in (-1, 1):
        lift = step(gait - (.5 if sg > 0 else 0), 9, .62, 11)[1] if gait is not None else 0.0; x, y = 72 + sg * 15, G - 2 - lift
        rock(C, RK, (cx + sg * 14, (106 + by)), 13, 3 + sg, (1, 2, 3)); rock(C, RK, ((cx + sg * 14 + x) / 2, (112 + by + y) / 2), 12, 6 + sg, (1, 2, 3, 4)); f = C.poly([(x - 13, y + 2), (x - 11, y - 8), (x, y - 11), (x + 11, y - 8), (x + 13, y + 2)]) & (C.yy < G); C.paint(f, RK, steps=[1, 2, 3, 4], mix=.4, flat=.5)
        crack(C, GL, [(x - 2, y - 16), (x + 2, y - 11), (x - 1, y - 6)], .6, C.op, 3)
    def stacks():
        for x, h in ((-13, 24), (9, 32)): b0 = O(x, 48); st_ = C.poly([add(b0, q) for q in ((-6, 6), (-5.4, -h), (5.4, -h + 2), (6, 6))]); C.paint(st_, IR, steps=[1, 2, 3, 4], mix=.4); C.paint(C.poly([add(b0, q) for q in ((-7, -h + 7), (-7, -h), (7, -h + 2), (7, -h + 9))]), IR, steps=[2, 3, 4], mix=.3); puff_(C, fm['smoke'], add(b0, (0, -h)), .3, smoke + x) if smoke else None
    if not back: stacks()
    bd = C.poly([O(q[0], q[1]) for q in ((-24, 108), (-34, 86), (-35, 62), (-20, 46), (20, 46), (35, 62), (34, 86), (24, 108), (0, 113))]); C.paint(bd, RK, steps=[1, 2, 3, 4], mix=.5, flat=.45); seams(C, bd, RK, period=15, ang=.4, amp=3, origin=(cx, 80 + by), lit=1)
    if not back:
        fc = O(0, 86); W = ((-14, 14), (-16, -4), (-8, -15), (8, -15), (16, -4), (14, 14)); C.paint(C.blob([add(fc, (q[0] * 1.2, q[1] * 1.18)) for q in W], 2), IR, steps=[1, 2, 3, 4], mix=.3); mouth = C.blob([add(fc, q) for q in W], 2); C.flat(mouth, INK, 0)
        for q, lv in ((1.0, 1), (.8, 3), (.55, 4), (.3, 6 if glow > .9 else 5)): C.flat(mouth & C.ell(fc[0], fc[1] + 4 + (1 - q) * 5, 16 * q * (.75 + glow * .3), 17 * q * (.6 + glow * .45)), GL, lv, glow=True)
        if open_ < .5: [C.paint(C.cap((fc[0] + x, fc[1] - 15), (fc[0] + x, fc[1] + 14), 1.1) & mouth, IR, steps=[2, 3], mix=0, edge=False) for x in (-10, -5, 0, 5, 10)]; C.paint(C.cap((fc[0] - 15, fc[1] + 1), (fc[0] + 15, fc[1] + 1), 1.1) & mouth, IR, steps=[2, 3], mix=0, edge=False)
        [crack(C, GL, [O(*q) for q in L], .5 + glow * .5, bd, 3 + int(glow > .9)) for L in (((-22, 62), (-14, 58), (-16, 50)), ((22, 60), (26, 70), (22, 76)), ((-26, 82), (-28, 92), (-22, 98)))]
    else:
        rock(C, SL, O(-14, 70), 14, 24, (1, 2, 3)); rock(C, SL, O(13, 82), 12, 25, (1, 2, 3)); [crack(C, GL, [O(*q) for q in L], .6 + glow * .5, C.op, 3) for L in (((0, 54), (-3, 66), (4, 76), (0, 90)), ((4, 76), (14, 72)), ((-3, 66), (-14, 62)))]; stacks()
    hc = O(0, 45 + head * 10); hm = C.poly([add(hc, q) for q in ((-13, 7), (-14, -6), (-7, -14), (7, -14), (14, -6), (13, 7), (0, 11))]); C.paint(hm, RK, steps=[2, 3, 4, 5], mix=.45, flat=.5); C.paint(hm & C.poly([add(hc, q) for q in ((-14, -4), (-7, -15), (7, -15), (14, -4), (0, -8))]), SL, steps=[2, 3], mix=.3, edge=False)
    if not back:
        if jaw > .1: C.paint(C.poly([add(hc, q) for q in ((-9, 5), (9, 5), (7, 10 + jaw * 7), (-7, 10 + jaw * 7))]), RK, steps=[1, 2, 3], mix=.4, flat=.5); C.flat(C.poly([add(hc, q) for q in ((-7, 4), (7, 4), (5, 7 + jaw * 6), (-5, 7 + jaw * 6))]), GL, 3, glow=True); C.flat(C.poly([add(hc, q) for q in ((-5, 4), (5, 4), (3, 5 + jaw * 5), (-3, 5 + jaw * 5))]), GL, 5, glow=True)
        else: C.flat(C.cap(add(hc, (-7, 4)), add(hc, (7, 4)), 1.1) & hm, GL, 4, glow=True)
        for sg in (-1, 1): C.flat(C.poly([add(hc, q) for q in ((sg * 2.5, -3.4), (sg * 10, -5.4 + (2 if hurt else 0)), (sg * 9, -1), (sg * 3.5, -.6))]) & hm, GL, 3 if hurt else 5, glow=True)
    for sg in (-1, 1):
        h = hs[0 if sg < 0 else 1]; f = (72 + sway * 4 + h[0], h[1] + by * .5); sh = O(sg * 30, 60); el = ik(sh, f, 25, 27, 1 if (sg > 0) == (f[1] > sh[1]) else -1); rock(C, RK, lerp(sh, el, .55), 10, 11 + sg, (1, 2, 3, 4)); q = rock(C, SL, lerp(el, f, .38), 11.5, 13 + sg, (1, 2, 3, 4)); fq = rock(C, RK, f, 14, 17 + sg, (1, 2, 3, 4), 1.1, 1.0, n=9); C.flat(C.ell(*el, 4.4, 4.0) & ~q, GL, 3, glow=True)
        crack(C, GL, [add(f, (-3, -3)), add(f, (2, 2)), add(f, (0, 8))], .5 + glow * .5, fq, 3 + int(glow > .9)); rock(C, RK, add(sh, (sg * 2, -4)), 15.5, 31 + sg, (1, 2, 3, 4), 1.05, .95, n=9)
    if dust: [dust_(C, fm['dust'], 72 + h[0], 12, dust + i, 5) for i, h in enumerate(hs) if h[1] > 116] or dust_(C, fm['dust'], 72, 26, dust, 7)
    C.op &= C.yy < G; top_light(C, [RK, SL])
    return C.image()
DRAW['volcanic'] = slag
FRAMES['volcanic'] = lambda fm: std_frames(lambda **k: slag(fm, **k), dict(near=(74, 40), far=(48, 44), lean=-.10, glow=.9), dict(near=(108, 122), far=(86, 118), lean=.24, by=5, glow=1.1, jaw=.8), dict(lean=-.2, hurt=True, near=(98, 96), far=(30, 92), glow=.35, head=-.2, jaw=.5), dict(near=(70, 26), far=(50, 30), lean=-.16, glow=1.0, jaw=.4), dict(near=(100, 118), lean=.1, by=2), dict(hands=((-30, 26), (30, 26)), glow=1, jaw=.4), dict(hands=((-22, 122), (22, 122)), lean=.6, by=4, jaw=.8, glow=1.1), dict(hands=((-30, 26), (30, 26)), glow=1), dict(hands=((-28, 118), (28, 118)), lean=.4, by=4), dict(by=1, glow=.75))
def _slag():
    A = {}; F = lambda **k: dict(F_, **k); B = lambda **k: dict(B_, **k); H2 = lambda x, y: ((-x, y), (x, y))
    A['draw_arm'] = dict(s=[dict(near=(76, 104), lean=.0, glow=.7), dict(near=(46, 86), lean=-.10, glow=.85, by=1), dict(near=(34, 62), lean=-.18, glow=1.0, by=2, far=(70, 108)), dict(near=(33, 54), lean=-.21, glow=1.1, by=2, far=(74, 108), jaw=.3)], f=[F(hands=((-39, 112), (48, 88))), F(hands=((-36, 110), (52, 52)), sway=.6, glow=.9), F(hands=((-34, 110), (48, 36)), sway=1.0, glow=1.1, jaw=.3)], b=[B(hands=((-48, 88), (39, 112))), B(hands=((-50, 44), (36, 110)), sway=-1)])
    A['punch'] = dict(s=[dict(near=(86, 60), lean=.05, glow=1.1, jaw=.5), dict(near=(122, 112), lean=.30, by=5, bx=5, glow=1.25, jaw=.9, dust=2, far=(44, 100)), dict(near=(120, 118), lean=.32, by=6, bx=5, glow=1.0, jaw=.6, dust=4, far=(44, 102))], f=[F(hands=((-38, 108), (30, 70)), glow=1.1), F(hands=((-38, 108), (12, 122)), lean=.7, by=4, sway=-.6, glow=1.2, jaw=.9, dust=2), F(hands=((-38, 108), (11, 124)), lean=.7, by=5, sway=-.6, glow=1.0, jaw=.5, dust=4)], b=[B(hands=((-30, 70), (38, 108)), glow=1.1), B(hands=((-14, 118), (38, 108)), lean=.5, by=4, sway=.6)], t=[.05, .10, .16])
    A['heave'] = dict(s=[dict(near=(92, 92), far=(60, 92), lean=.0), dict(near=(92, 52), far=(66, 50), lean=-.05, glow=.85), dict(near=(78, 22), far=(56, 22), lean=-.16, glow=1.0, jaw=.3, head=-.2), dict(near=(70, 14), far=(50, 15), lean=-.22, glow=1.15, jaw=.5, head=-.3, smoke=2)], f=[F(hands=H2(44, 88)), F(hands=H2(40, 48), glow=.9), F(hands=H2(20, 18), glow=1.1, jaw=.5, smoke=2)], b=[B(hands=H2(44, 88)), B(hands=H2(20, 18), glow=1.1, smoke=2)])
    A['pound'] = dict(s=[dict(near=(108, 54), far=(90, 54), lean=.12, glow=1.2, jaw=.8), dict(near=(108, 124), far=(88, 122), lean=.34, by=8, glow=1.4, jaw=1.0, dust=2, smoke=3), dict(near=(108, 126), far=(88, 124), lean=.36, by=9, glow=1.2, jaw=.7, dust=4), dict(near=(104, 124), far=(80, 122), lean=.24, by=5, glow=.9)], f=[F(hands=H2(22, 64), glow=1.2, jaw=.8), F(hands=H2(18, 123), lean=.8, by=7, glow=1.4, jaw=1.0, dust=2), F(hands=H2(18, 125), lean=.8, by=8, glow=1.1, jaw=.6, dust=4)], b=[B(hands=H2(22, 64)), B(hands=H2(24, 120), lean=.7, by=7, dust=2)], t=[.05, .10, .15, .14])
    A['scoop'] = dict(s=[dict(near=(90, 98), glow=.8, open_=1.0), dict(near=(80, 88), glow=1.0, open_=1.0, head=.2, lean=.05), dict(near=(56, 66), glow=1.0, blob=.5, lean=-.10), dict(near=(38, 50), glow=1.1, blob=1.0, lean=-.18, jaw=.3)], f=[F(hands=((-39, 112), (12, 92)), glow=1.0, open_=1.0, head=.3), F(hands=((-39, 112), (44, 46)), glow=1.1, sway=.8)], b=[B(glow=.8), B(hands=((-44, 46), (39, 112)), glow=1.0, sway=-.8)])
    A['lob'] = dict(s=[dict(near=(72, 26), lean=.0, glow=1.1, blob=.8), dict(near=(118, 62), lean=.22, glow=1.1, jaw=.6), dict(near=(112, 92), lean=.2, glow=.9)], f=[F(hands=((-39, 112), (26, 30)), glow=1.1), F(hands=((-39, 112), (14, 76)), lean=.4, glow=1.0, jaw=.6)], b=[B(hands=((-26, 30), (39, 112)), glow=1.1), B(hands=((-14, 80), (39, 112)), lean=.3)], t=[.05, .08, .10])
    A['vent'] = dict(s=[dict(near=(96, 104), far=(40, 104), lean=.14, by=5, glow=.9), dict(near=(100, 108), far=(38, 108), lean=.22, by=9, glow=1.1, head=.2), dict(near=(102, 110), far=(36, 110), lean=.26, by=11, glow=1.3, head=.3, smoke=1), dict(near=(102, 110), far=(36, 110), lean=.26, by=12, glow=1.45, head=.3, smoke=3)], f=[F(by=5, glow=.9), F(by=9, glow=1.2, hands=H2(44, 110), head=.3), F(by=12, glow=1.45, hands=H2(46, 112), head=.4, smoke=3)], b=[B(by=5), B(by=12, glow=1.4, smoke=3)])
    A['blow'] = dict(s=[dict(near=(108, 78), far=(22, 80), lean=-.10, glow=1.5, open_=1.0, jaw=1.0, head=-.35, smoke=5, by=-2), dict(near=(110, 72), far=(20, 74), lean=-.13, glow=1.4, open_=1.0, jaw=.9, head=-.35, smoke=8, by=-2), dict(near=(104, 92), far=(30, 94), glow=1.1, jaw=.4)], f=[F(hands=H2(54, 74), glow=1.5, open_=1.0, jaw=1.0, by=-2, smoke=5), F(hands=H2(55, 70), glow=1.4, open_=1.0, jaw=.9, by=-2, smoke=8)], b=[B(hands=H2(54, 74), glow=1.5, by=-2, smoke=5)], t=[.10, .12, .12])
    A['walk'] = dict(s=seq(8, lambda k: dict(gait=k, lean=.10, glow=.9, jaw=.3)), f=seq(6, lambda k: F(gait=k, glow=.9, jaw=.3)), b=seq(6, lambda k: B(gait=k, glow=.9)), loop=9)
    A['hop'] = dict(s=[dict(by=10, lean=.1, near=(92, 114)), dict(by=-5, near=(110, 74), far=(26, 76), feet={0: (50, 132), 1: (70, 128)}, glow=1), dict(by=-5, near=(106, 60), far=(30, 62), feet={0: (54, 124), 1: (76, 122)}, glow=1.1, jaw=.5), dict(by=-4, near=(108, 88), far=(26, 90), feet={0: (52, 134), 1: (76, 134)}, glow=1.1, jaw=.7)], f=[F(by=9), F(by=-4, hands=H2(52, 70)), F(by=-3, hands=H2(48, 90), jaw=.7)], b=[B(by=9), B(by=-4, hands=H2(52, 70)), B(by=-3)])
    A['bound'] = dict(s=[dict(by=13, near=(100, 124), far=(34, 122), lean=.16, dust=2, glow=1.1), dict(by=8, near=(96, 120), lean=.1), dict(by=3)], f=[F(by=12, hands=H2(40, 120), dust=2), F(by=5)], t=[.10, .10, .12])
    A['wake'] = dict(s=[dict(by=33, near=(92, 130), far=(36, 130), lean=.3, dead=True, head=.5, feet={0: (46, 141), 1: (84, 141)}), dict(by=33, near=(92, 130), far=(36, 130), lean=.3, glow=.3, head=.5, hurt=True, feet={0: (46, 141), 1: (84, 141)}), dict(by=32, near=(94, 128), far=(34, 130), lean=.28, glow=.7, head=.4, smoke=1, feet={0: (46, 141), 1: (84, 141)}), dict(by=18, near=(104, 124), far=(34, 122), lean=.24, glow=.9, head=.2, smoke=2, dust=2), dict(by=4, near=(100, 110), lean=.05, glow=1.0, smoke=3), dict(near=(108, 78), far=(22, 80), lean=-.10, glow=1.4, open_=1.0, jaw=1.0, head=-.35, smoke=5, by=-2), dict(near=(110, 72), far=(20, 74), lean=-.13, glow=1.5, open_=1.0, jaw=1.0, head=-.35, smoke=8, by=-2), dict(near=(108, 78), far=(22, 80), lean=-.10, glow=1.3, open_=1.0, jaw=.8, head=-.3, smoke=6, by=-1), dict(glow=.9, smoke=2)])
    A['daze'] = dict(s=[dict(by=10 + i % 2, lean=(.30, .27, .24, .27)[i], near=(96, 126), far=(40, 126), head=.45, hurt=True, glow=.15 + .1 * (i % 2), smoke=(1, 3, 5, 7)[i]) for i in range(4)], loop=4)
    A['spent'] = dict(s=[dict(by=5, lean=.16, near=(94, 124), far=(42, 122), head=.25, glow=.35, jaw=.2, smoke=1), dict(by=7, lean=.19, near=(94, 126), far=(42, 124), head=.3, glow=.25, jaw=.4, smoke=3), dict(by=6, lean=.17, near=(94, 125), far=(42, 123), head=.27, glow=.3, jaw=.3, smoke=5)], f=[F(by=5, head=.4, glow=.35, hurt=True), F(by=7, head=.5, glow=.25, hurt=True, jaw=.3)], loop=3)
    A['fall'] = dict(s=[dict(lean=-.24, near=(112, 60), far=(16, 62), glow=1.5, jaw=1.0, head=-.4, hurt=True, open_=1, smoke=4), dict(by=12, lean=.12, near=(104, 116), far=(32, 116), glow=.9, jaw=.6, head=.2, hurt=True, smoke=2), dict(by=24, lean=.36, near=(108, 128), far=(34, 128), glow=.55, jaw=.3, head=.5, hurt=True, dust=2, feet={0: (44, 141), 1: (86, 141)}), dict(by=33, lean=.55, near=(116, 130), far=(34, 132), glow=.2, head=.7, hurt=True, dust=4, feet={0: (40, 141), 1: (88, 141)}), dict(by=34, lean=.58, near=(117, 131), far=(34, 132), dead=True, head=.75, hurt=True, feet={0: (40, 141), 1: (88, 141)})], t=[.22, .15, .14, .2, 9.])
    return A, {'*': dict(w='heave', h='pound', r='walk', s='wake', l='blow'), 'fist': dict(w='draw_arm', h='punch'), 'lob': dict(w='scoop', h='lob'), 'vents': dict(w='vent', h='blow'), 'rouse': dict(w='heave', h='blow')}
ACTS['volcanic'] = _slag


def shag(C, ramp, pts, ln, w, seed, steps=(2, 3, 4), dirn=-1.571, spread=.35, mask=None, n=None):
    """A fringe of long hair hanging along a line: one row of locks, a light down each."""
    rng = np.random.RandomState(seed); segs = [math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]) for i in range(len(pts) - 1)]; L = sum(segs); n = n or max(2, int(L / (w * 1.15))); M = np.zeros(C.xx.shape, bool); lit = np.zeros(C.xx.shape, bool); sh_ = np.zeros(C.xx.shape, bool)
    for k in range(n):
        d = L * (k + .5) / n; i = 0
        while i < len(segs) - 1 and d > segs[i]: d -= segs[i]; i += 1
        q = lerp(pts[i], pts[i + 1], min(1, d / max(1e-3, segs[i]))); a = dirn + (rng.rand() - .5) * spread; l_ = ln * (.72 + rng.rand() * .55); u = (math.cos(a), -math.sin(a)); v = (u[1], -u[0]); q = add(q, (-u[0] * 2, -u[1] * 2)); bow = (rng.rand() - .5) * w * .9
        m = C.poly([add(q, (v[0] * w, v[1] * w)), add(q, (u[0] * l_ * .55 + v[0] * (w * .85 + bow), u[1] * l_ * .55 + v[1] * (w * .85 + bow))), add(q, (u[0] * l_ + v[0] * bow, u[1] * l_ + v[1] * bow)), add(q, (u[0] * l_ * .5 - v[0] * (w * .85 - bow), u[1] * l_ * .5 - v[1] * (w * .85 - bow))), add(q, (-v[0] * w, -v[1] * w))])
        M |= m; lit |= C.cap(add(q, (u[0] * l_ * .12, u[1] * l_ * .12)), add(q, (u[0] * l_ * .62 + v[0] * bow, u[1] * l_ * .62 + v[1] * bow)), .55) & m; sh_ |= C.cap(add(q, (v[0] * w * .95, v[1] * w * .95 + l_ * .2)), add(q, (u[0] * l_ * .7 + v[0] * w * .5, u[1] * l_ * .7 + v[1] * w * .5)), .5) & m
    M &= (C.yy < G)
    if mask is not None: M &= mask
    C.paint(M, ramp, steps=list(steps), mix=.4, cast=False); C.set(sh_ & M, max(1, steps[0]), ramp); C.set(lit & M, min(len(ramp) - 1, steps[-1] + 1), ramp)


FM['tundra'] = dict(fur=R(['ink:1', 'slate:3', 'snow:1', 'snow:3', 'snow:5', 'snow:6', 'snow:7']), skin=R(['ink:0', 'cloth_navy:1', 'slate:1', 'slate:2', 'slate:3', 'slate:4']), horn=R(['ink:1', 'bark_pale:0', 'bark_pale:1', 'bark_pale:2', 'salt:2', 'salt:4']), ice=R(['ink:1', 'crystal_blue:0', 'crystal_blue:1', 'crystal_blue:2', 'crystal_blue:3', 'crystal_blue:4']), wood=R(['ink:0', 'wood_dark:1', 'wood_dark:2', 'wood:2']),
    glow=R(['gold:0', 'magic_gold:0', 'magic_gold:1', 'magic_gold:2', 'magic_gold:3', 'magic_gold:4']), dust=R(['ink:1', 'snow:2', 'snow:4', 'snow:6', 'snow:7']))


def snowball(C, fm, at, r):
    if r <= 0: return
    m = C.ell(*at, r, r * .95); C.paint(m, fm['fur'], steps=[2, 3, 4, 5], mix=.5); C.set(C.ell(at[0] - r * .35, at[1] - r * .4, r * .28, r * .2) & m, 6, fm['fur'])


def whitemane(fm, view='side', stand=0.0, near=None, far=None, head=0.0, jaw=0.0, glow=.5, hurt=False, ball=0.0, dust=0, dead=False, sway=0.0, hands=None, blow=0.0, **p):
    """Old Whitemane: the oldest of them, and the spears in his back are older than you are. He goes on his knuckles until he is angry."""
    C = Canvas(S); FU, SK, HN, IC, WD, GL = (fm[k] for k in ('fur', 'skin', 'horn', 'ice', 'wood', 'glow'))
    if view != 'side': return whitemane_front(fm, C, view == 'back', stand, head, jaw, glow, hurt, ball, dust, sway, hands, **p)
    gait = p.get('gait'); wv = 6.283 * (gait or 0); by, bx = p.get('by', 0.0), p.get('bx', 0.0); lean = p.get('lean', 0.0)
    if gait is not None: by += 1.6 * math.cos(wv * 2 + .4); lean += .03 * math.sin(wv * 2)
    phi = .66 + stand * .82 - lean; hip = (47 + bx + stand * 13, 105 + by - stand * 2); L = 47.0; sh = add(hip, (math.cos(phi) * L, -math.sin(phi) * L)); tl = phi - 1.571; B_t = lambda o: add(sh, rot(o, tl))      # a place by his shoulders, upright when he is
    g = G - 2; ft = [(56 + bx * .3 + stand * 6, g, 0.0), (42 + bx * .3 + stand * 8, g, 0.0)]; hn = [far or (90 + bx, g - 3), near or (102 + bx, g - 3)]
    if stand > .5 and not near: hn[1] = (sh[0] + 22, sh[1] + 46)
    if stand > .5 and not far: hn[0] = (sh[0] - 6, sh[1] + 46)
    if gait is not None:
        for i in (0, 1):
            d, h = step(gait + .5 * i, 11, .62, 9); ft[i] = (ft[i][0] + d, g - h, h / 9 * .5); d, h = step(gait + .5 * i + .25, 14, .62, 13); hn[i] = (hn[i][0] + d, g - 3 - h)
    for i, f in (p.get('feet') or {}).items(): ft[i] = (f[0], f[1], f[2] if len(f) > 2 else 0.0)
    C.body_light(C.limb([hip, lerp(hip, sh, .5), sh], [18, 22, 24]), flat=.2, top=.3)
    def leg(i, st):
        x, y, fd = ft[i]; top = add(hip, (2 if i == 0 else -2, 2)); kn = ik(top, (x - 2, y - 7), 17, 17, -1); C.paint(C.limb([top, kn, (x - 2, y - 6)], [14, 10, 7.5]) & (C.yy < G), FU, steps=st, mix=.45); C.paint(C.blob([(x - 8, y + 2), (x - 7, y - 6), (x + 3, y - 6), (x + 12, y - 2), (x + 12, y + 2)], 1) & (C.yy < G), SK, steps=[1, 2, 3], mix=.3); shag(C, FU, [(kn[0] - 6, kn[1] + 4), (x + 3, y - 8)], 8, 3.0, 5 + i, [max(1, s - 1) for s in st] if i == 0 else (2, 3, 4), -1.6)
    def arm(i, st, s0):
        f = hn[i]; el = ik(s0, f, 29, 31, -1 if f[1] > s0[1] - 4 else 1); C.paint(C.limb([s0, el], [12.5, 10]), FU, steps=st, mix=.45); fo = C.limb([el, f], [11.5, 8.5]); C.paint(fo & (C.yy < G), FU, steps=st, mix=.45); d = lerp(el, f, .55); an = math.atan2(-(f[1] - el[1]), f[0] - el[0]); bk = (math.cos(an + 1.571 * (1 if f[0] > el[0] else -1)) * -7, 0)
        shag(C, FU, [add(el, (-6, 3)), add(lerp(el, f, .5), (-5, 3)), add(lerp(el, f, .85), (-3, 2))], 11, 3.4, 9 + i, st[-3:], -1.75 if f[1] > el[1] - 6 else an + 2.4, .3)
        fm_ = C.blob([add(f, q) for q in ((-8, -6), (4, -8), (10, -3), (10, 4), (3, 7), (-7, 5))], 2) & (C.yy < G); C.paint(fm_, SK, steps=[1, 2, 3] if i == 0 else [2, 3, 4], mix=.35); [C.set(C.cap(add(f, (4, -4 + k * 3.4)), add(f, (9, -4 + k * 3.4)), .5) & fm_, 1, SK) for k in range(3)]
        return el
    leg(0, (1, 2, 3)); snowball(C, fm, add(hn[0], (4, -10)), 0); arm(0, (1, 2, 3), B_t((-3, 9)))
    body = C.limb([hip, lerp(hip, sh, .5), sh], [18, 21.5, 23]); C.paint(body, FU, steps=[1, 2, 3, 4, 5], mix=.55, pw=1.1)
    U = add(lerp(hip, sh, .5), (0, 0)); nrm = lambda t, d: add(lerp(hip, sh, t), (-math.sin(phi) * d, -math.cos(phi) * d))      # out from the line of his back
    shag(C, FU, [nrm(.05, -8), nrm(.5, -14), nrm(.95, -12)], 13, 4.4, 21, (1, 2, 3), -1.7, .3); shag(C, FU, [nrm(-.1, 2), nrm(.4, 2), nrm(.95, 0)], 15, 5, 22, (2, 3, 4), -1.9, .35)
    # what other people have left in his back, and what the winter has
    for t, d, a_, l_ in ((.32, 16, 2.25, 25), (.62, 18, 1.95, 19)): q = nrm(t, d); e = add(q, (math.cos(a_ + tl * .6) * l_, -math.sin(a_ + tl * .6) * l_)); C.paint(C.cap(q, e, 1.1), WD, steps=[1, 2, 3], mix=0); C.paint(C.poly([lerp(q, e, .92), add(e, (-4, -2)), add(e, (-1, 4))]), R(['ink:0', 'cloth_red:1', 'cloth_red:2']), steps=[1, 2], mix=0) if l_ > 20 else None
    for t, l_ in ((.02, 9), (.18, 13), (.45, 15), (.78, 14), (.96, 10)): q = nrm(t, 17); blade(C, IC, add(q, (math.sin(phi) * 4, math.cos(phi) * 4)), add(q, (-math.sin(phi) * l_ * .8, -math.cos(phi) * l_)), 3.2)
    shag(C, FU, [nrm(-.02, 14), nrm(.3, 17), nrm(.7, 19), nrm(1.05, 17)], 14, 4.6, 23, (3, 4, 5), -2.1, .35)
    leg(1, (1, 2, 3, 4))
    shag(C, FU, [nrm(.45, 20), nrm(.8, 23), B_t((-2, -23)), B_t((14, -18))], 17, 5, 24, (3, 4, 5), -2.25 + tl * .4, .4)
    # the head, low before his shoulders; the mane all round it
    hc = B_t((20 - stand * 6, 4 - stand * 14)) if stand < .5 else add(sh, (15, -13)); hc = add(hc, (0, head * 9)); hd = -head * .55 + stand * .05 - lean * .3; H = lambda o: add(hc, rot(o, hd))
    shag(C, FU, [H((-13, -12)), H((-16, 2)), H((-10, 14))], 20, 5, 31, (2, 3, 4), -1.9, .4)
    def horn_(far_):
        o = (5, 0) if far_ else (0, 0); pts = [(-4, -9), (-9, -17), (-3, -24), (7, -24), (11, -18)] if far_ else [(-6, -8), (-13, -15), (-10, -23)]; pts = [H(add(q, o)) for q in pts]; m = C.limb(pts, [5, 4.6, 3.8, 2.6, 1.0] if far_ else [5.6, 5.4, 4.8]); C.paint(m, HN, steps=[1, 2, 3] if far_ else [2, 3, 4], mix=.3)
        for i in range(len(pts) - 1): C.set(C.cap(lerp(pts[i], pts[i + 1], .5), lerp(pts[i], pts[i + 1], .56), 3.0) & m, 1, HN)
        if not far_: C.paint(C.poly([add(pts[-1], q) for q in ((-5, 1), (-3, -4), (0, -1), (3, -5), (5, 1))]), HN, steps=[4, 5], mix=0)      # broken off short
    horn_(True)
    sk0 = C.blob([H(q) for q in ((-12, -8), (-4, -14), (8, -12), (12, -2), (10, 9), (-2, 14), (-12, 8))], 2); C.paint(sk0, FU, steps=[2, 3, 4, 5], mix=.5)
    face = C.blob([H(q) for q in ((1, -9), (10, -9), (14, -2), (17, 4), (13, 10), (3, 11), (-1, 2))], 2)
    if jaw > .1: C.paint(C.blob([H(q) for q in ((0, 7), (15, 6 + jaw * 4), (14, 13 + jaw * 9), (4, 15 + jaw * 8))], 1), SK, steps=[1, 2, 3], mix=.35)
    C.paint(face, SK, steps=[2, 3, 4], mix=.45, flat=.3)
    if jaw > .1: C.flat(C.blob([H(q) for q in ((4, 6), (15, 5), (14, 8 + jaw * 9), (6, 9 + jaw * 8))], 1), MOUTH, 0); C.flat(C.ell(*H((9, 8 + jaw * 6)), 3, 1 + jaw * 2), R(['ink:0', 'cloth_pink:1', 'cloth_pink:2']), 2); [tooth(C, H((x, 4.5)), H((x + .4, 8.5)), 1.3) for x in (7, 13.5)]; [tooth(C, H((x, 9 + jaw * 8)), H((x, 3 + jaw * 7)), 1.7) for x in (6.5, 13)]
    else: C.set(C.cap(H((6, 7)), H((16, 6)), .7) & face, 0, SK); [tooth(C, H((x, 8.5)), H((x + .3, 2.8)), 1.6) for x in (8, 14)]
    C.set(C.ell(*H((15, 1.5)), 1.4, 1.0) & face, 0, SK); C.paint(C.limb([H((1, -8)), H((9, -8.4)), H((14, -5))], [3.4, 3.2, 1.8]), FU, steps=[3, 4, 5], mix=.3)
    if dead: C.set(C.cap(H((6, -3)), H((11, -3)), .8), 0, SK)
    else: eye(C, GL, *H((9, -3.4)), 2.2, .7 if hurt else 1.3 + glow * .5, hd - .2, sock=SK, sock_step=0, socket=1.2, hot=5)
    horn_(False)
    shag(C, FU, [H((-6, 9)), H((3, 12 + jaw * 8)), H((13, 12 + jaw * 9))], 20, 4.4, 33, (3, 4, 5), -1.65 - blow * .3, .3); [blade(C, IC, H((x, 13 + jaw * 8)), H((x - 1, 25 + (i % 2) * 5 + jaw * 7)), 1.8) for i, x in enumerate((1, 7, 12))]
    shag(C, FU, [H((-14, -8)), H((-6, -14)), H((4, -13))], 13, 4.0, 34, (3, 4, 5), -2.5, .4)
    snowball(C, fm, add(hn[1], (3, -8 - ball * 9)) if hn[1][1] < 100 else add(hn[1], (4, -6 - ball * 6)), ball * 14)
    arm(1, (1, 2, 3, 4), B_t((2, 7))); shag(C, FU, [B_t((-16, -2)), B_t((-3, 6)), B_t((10, 4))], 17, 5, 41, (3, 4, 5), -1.75, .4)
    if dust: dust_(C, fm['dust'], hn[1][0] if hn[1][1] > 126 else ft[1][0], 14, dust, 7)
    C.op &= C.yy < G; top_light(C, [FU])
    return C.image()


def whitemane_front(fm, C, back, stand, head, jaw, glow, hurt, ball, dust, sway, hands, by=0.0, bx=0.0, gait=None, lean=0.0, feet=None, **_):
    FU, SK, HN, IC, WD, GL = (fm[k] for k in ('fur', 'skin', 'horn', 'ice', 'wood', 'glow')); wv = 6.283 * (gait or 0); cx = 72 + sway * 4; g = G - 2; up = stand * 14; hs = [list(h) for h in (hands or ((-36, g - 3), (36, g - 3)))]; fl = [0.0, 0.0]
    if gait is not None:
        by += 1.4 * math.cos(wv * 2); cx += 3.0 * math.sin(wv)
        for i in (0, 1): hs[i][1] -= step(gait + .5 * i + .25, 9, .62, 13)[1]; fl[i] = step(gait + .5 * i, 9, .62, 9)[1]
    O = lambda x, y: (cx + x, y + by - up * (1 if y < 96 else .4)); C.body_light(C.ell(cx, 80 + by - up, 34, 34), flat=.2, top=.3)
    def legs():
        for i, sg in enumerate((-1, 1)): x = 72 + sg * 17; y = g - fl[i]; C.paint(C.limb([O(sg * 12, 104), (x, y - 5)], [14, 9]) & (C.yy < G), FU, steps=[1, 2, 3], mix=.45); C.paint(C.ell(x, y - 1, 10, 4.4) & (C.yy < G), SK, steps=[1, 2, 3], mix=.3); shag(C, FU, [(x - 8, y - 10), (x + 8, y - 10)], 8, 3, 5 + i, (2, 3, 4), -1.571, .3)
    def arm(i):
        sg = (-1, 1)[i]; f = (72 + sway * 4 + hs[i][0], hs[i][1]); s0 = O(sg * 27, 66); el = ik(s0, f, 29, 31, 1 if (sg > 0) == (f[1] > s0[1]) else -1); st = (1, 2, 3, 4); C.paint(C.limb([s0, el], [13, 10.5]), FU, steps=st, mix=.45); C.paint(C.limb([el, f], [12, 9]) & (C.yy < G), FU, steps=st, mix=.45); shag(C, FU, [add(el, (sg * 5, 3)), add(lerp(el, f, .8), (sg * 3, 2))], 12, 3.6, 9 + i, (2, 3, 4), -1.571 + sg * .2 if f[1] > el[1] - 6 else -1.571 + sg * .5, .3); fq = C.blob([add(f, q) for q in ((-9, -5), (0, -8), (9, -5), (9, 4), (0, 7), (-9, 4))], 2) & (C.yy < G); C.paint(fq, SK, steps=[2, 3, 4], mix=.35); [C.set(C.cap(add(f, (x, 1)), add(f, (x, 6)), .5) & fq, 1, SK) for x in (-4, 0, 4)] if not back else None
        shag(C, FU, [add(s0, (-sg * 12, -8)), add(s0, (sg * 2, -7)), add(s0, (sg * 12, 0))], 17, 5, 41 + i, (3, 4, 5), -1.571 + sg * .25, .4)
        return f
    raised = [h[1] < 60 for h in hs]; legs()
    for i in (0, 1):
        if back or not raised[i]: arm(i) if back else None
    body = C.blob([O(-26, 108), O(-34, 84), O(-31, 58), O(-14, 46), O(14, 46), O(31, 58), O(34, 84), O(26, 108), O(0, 114)], 2); C.paint(body, FU, steps=[1, 2, 3, 4, 5], mix=.55, pw=1.1)
    shag(C, FU, [O(-26, 98), O(0, 104), O(26, 98)], 15, 5, 21, (1, 2, 3), -1.571, .3); shag(C, FU, [O(-28, 80), O(0, 86), O(28, 80)], 17, 5.4, 22, (2, 3, 4), -1.571, .35)
    if back:
        shag(C, FU, [O(-26, 60), O(0, 62), O(26, 60)], 20, 5.6, 23, (3, 4, 5), -1.571, .4)
        for x, y, a_, l_ in ((-10, 74, 2.0, 27), (12, 66, 1.2, 21)): q = O(x, y); e = add(q, (math.cos(a_) * l_, -math.sin(a_) * l_)); C.paint(C.cap(q, e, 1.1), WD, steps=[1, 2, 3], mix=0)
        for x, y, l_ in ((-22, 62, 12), (-8, 56, 15), (6, 58, 16), (20, 64, 12), (-2, 80, 12)): blade(C, IC, O(x, y + 4), add(O(x, y), (0, -l_)), 3.2)
    else: [arm(i) for i in (0, 1) if not raised[i]]
    hc = add(O(0, 62), (sway * 3, head * 10)); H = lambda x, y: (hc[0] + x, hc[1] + y)
    for sg in (-1, 1):
        pts = [H(sg * 9, -10), H(sg * 18, -13), H(sg * 25, -21), H(sg * 23, -31), H(sg * 16, -34)] if sg < 0 or back else [H(9, -10), H(17, -13), H(22, -19)]
        if back and sg < 0: pts = pts[:3]
        elif back: pts = [H(sg * 9, -10), H(sg * 18, -13), H(sg * 25, -21), H(sg * 23, -31), H(sg * 16, -34)]
        m = C.limb(pts, [5.4, 5, 4.2, 2.8, 1.0][:len(pts)] if len(pts) > 3 else [5.6, 5.4, 4.8]); C.paint(m, HN, steps=[2, 3, 4], mix=.3); [C.set(C.cap(lerp(pts[i], pts[i + 1], .5), lerp(pts[i], pts[i + 1], .57), 3) & m, 1, HN) for i in range(len(pts) - 1)]
        if len(pts) == 3: C.paint(C.poly([add(pts[-1], q) for q in ((-5, 1), (-3, -4), (0, -1), (3, -5), (5, 1))]), HN, steps=[4, 5], mix=0)
    shag(C, FU, [H(-15, -8), H(-18, 6), H(-10, 16)], 20, 5, 31, (2, 3, 4), -1.75, .3); shag(C, FU, [H(15, -8), H(18, 6), H(10, 16)], 20, 5, 32, (2, 3, 4), -1.4, .3)
    sk0 = C.blob([H(-13, -8), H(-6, -15), H(6, -15), H(13, -8), H(12, 8), H(0, 14), H(-12, 8)], 2); C.paint(sk0, FU, steps=[2, 3, 4, 5], mix=.5)
    if not back:
        if jaw > .1: C.paint(C.blob([H(-9, 6), H(9, 6), H(8, 14 + jaw * 9), H(-8, 14 + jaw * 9)], 1), SK, steps=[1, 2, 3], mix=.35)
        face = C.blob([H(-9, -8), H(9, -8), H(11, 2), H(8, 10), H(-8, 10), H(-11, 2)], 2); C.paint(face, SK, steps=[2, 3, 4], mix=.45, flat=.3); C.set(C.ell(*H(-2, 1.5), 1.2, 1.0) & face, 0, SK); C.set(C.ell(*H(2, 1.5), 1.2, 1.0) & face, 0, SK)
        if jaw > .1: C.flat(C.blob([H(-7, 5), H(7, 5), H(6, 9 + jaw * 9), H(-6, 9 + jaw * 9)], 1), MOUTH, 0); C.flat(C.ell(*H(0, 9 + jaw * 6), 3.4, 1 + jaw * 2), R(['ink:0', 'cloth_pink:1', 'cloth_pink:2']), 2); [tooth(C, H(x, 4.6), H(x, 8.6), 1.3) for x in (-4, 4)]; [tooth(C, H(x, 9 + jaw * 9), H(x, 3 + jaw * 7), 1.7) for x in (-5.5, 5.5)]
        else: C.set(C.cap(H(-6, 6), H(6, 6), .7) & face, 0, SK); [tooth(C, H(x, 8), H(x, 2), 1.6) for x in (-5, 5)]
        C.paint(C.limb([H(-11, -8), H(0, -5.6), H(11, -8)], [2.6, 3.4, 2.6]), FU, steps=[3, 4, 5], mix=.3)
        for sg in (-1, 1): eye(C, GL, *H(sg * 5, -2.6), 2.2, .7 if hurt else 1.3 + glow * .5, sg * .25, sock=SK, sock_step=0, socket=1.2, hot=5)
        shag(C, FU, [H(-10, 10), H(0, 13 + jaw * 9), H(10, 10)], 21, 4.4, 33, (3, 4, 5), -1.571, .3); [blade(C, IC, H(x, 13 + jaw * 8), H(x, 26 + (i % 2) * 5 + jaw * 7), 1.8) for i, x in enumerate((-6, 0, 6))]
    else: shag(C, FU, [H(-12, -8), H(0, -12), H(12, -8)], 22, 5, 34, (3, 4, 5), -1.571, .5)
    shag(C, FU, [H(-10, -12), H(0, -15), H(10, -12)], 11, 4, 35, (3, 4, 5), -1.571, .8)
    if not back: [arm(i) for i in (0, 1) if raised[i]]
    if ball: snowball(C, fm, (72 + sway * 4 + (hs[0][0] + hs[1][0]) / 2, min(hs[0][1], hs[1][1]) - 6 - ball * 6), ball * 15)
    if dust: [dust_(C, fm['dust'], 72 + h[0], 11, dust + i, 5) for i, h in enumerate(hs) if h[1] > 122]
    C.op &= C.yy < G; top_light(C, [FU])
    return C.image()
DRAW['tundra'] = whitemane
FRAMES['tundra'] = lambda fm: std_frames(lambda **k: whitemane(fm, **k), dict(stand=.8, near=(92, 48), far=(70, 44), jaw=.3), dict(near=(116, 132), far=(100, 130), lean=.12, jaw=.8, head=.3, by=3), dict(stand=.5, hurt=True, jaw=.5, head=-.3, near=(102, 96)), dict(stand=1.0, near=(78, 28), far=(58, 30), jaw=.7, head=-.2, glow=1), dict(stand=.2, near=(106, 128)), dict(hands=((-28, 26), (28, 26)), stand=.6, jaw=.5), dict(hands=((-22, 130), (22, 130)), head=.6, jaw=.9, by=4), dict(hands=((-28, 26), (28, 26)), stand=.6), dict(hands=((-26, 130), (26, 130)), by=4), dict(by=1, head=.08))
def _whitemane():
    A = {}; F = lambda **k: dict(F_, **k); B = lambda **k: dict(B_, **k); H2 = lambda x, y: ((-x, y), (x, y))
    A['scoop'] = dict(s=[dict(near=(104, 134), far=(94, 132), head=.4, by=4), dict(stand=.3, near=(100, 120), far=(92, 118), ball=.5, head=.2), dict(stand=.8, near=(86, 64), far=(74, 60), ball=.9), dict(stand=1.0, near=(64, 34), far=(54, 36), ball=1.0, head=-.2, lean=-.10, jaw=.3)], f=[F(hands=H2(14, 126), head=.5, ball=.5), F(hands=H2(13, 80), stand=.6, ball=.9), F(hands=H2(13, 22), stand=1.0, ball=1.0, jaw=.3)], b=[B(hands=H2(16, 126)), B(hands=H2(13, 24), stand=1.0, ball=1.0)])
    A['throw'] = dict(s=[dict(stand=.95, near=(98, 34), far=(88, 38), ball=.8, lean=.05, jaw=.6), dict(stand=.6, near=(122, 78), far=(108, 80), lean=.18, jaw=.8, head=.2), dict(stand=.5, near=(118, 100), far=(102, 100), lean=.18, head=.25)], f=[F(hands=H2(14, 40), stand=.8, ball=.9, jaw=.6), F(hands=H2(20, 88), stand=.3, lean=.3, jaw=.8, head=.3)], b=[B(hands=H2(16, 40), stand=.8), B(hands=H2(26, 84), stand=.3)], t=[.04, .08, .12])
    A['draw_arm'] = dict(s=[dict(stand=.5, near=(84, 110), jaw=.2), dict(stand=.8, near=(50, 82), lean=-.05, jaw=.4), dict(stand=.9, near=(36, 58), lean=-.10, jaw=.5, head=-.1, glow=1)], f=[F(hands=((-36, 130), (46, 70)), stand=.5), F(hands=((-34, 128), (50, 44)), stand=.7, sway=.8, jaw=.4)], b=[B(hands=((-46, 70), (36, 130)), stand=.5), B(hands=((-50, 44), (34, 128)), stand=.7, sway=-.8)])
    A['swipe'] = dict(s=[dict(stand=.8, near=(104, 60), lean=.05, jaw=.8, glow=1), dict(stand=.45, near=(124, 104), lean=.2, jaw=.9, head=.3, glow=1, bx=3), dict(stand=.4, near=(104, 126), lean=.2, jaw=.5, head=.3, bx=3)], f=[F(hands=((-36, 128), (30, 60)), stand=.6, jaw=.8), F(hands=((-36, 128), (-8, 96)), stand=.3, sway=-.6, jaw=.9), F(hands=((-36, 128), (-26, 112)), stand=.2, sway=-1.0, jaw=.5)], b=[B(hands=((-30, 60), (36, 128)), stand=.6), B(hands=((8, 100), (36, 128)), stand=.3, sway=.6)], t=[.04, .08, .13])
    A['rear'] = dict(s=[dict(stand=.4, near=(102, 104), far=(88, 104)), dict(stand=.85, near=(94, 56), far=(74, 54), jaw=.4), dict(stand=1.05, near=(78, 26), far=(58, 28), lean=-.08, jaw=.8, head=-.3, glow=1), dict(stand=1.1, near=(74, 21), far=(54, 24), lean=-.12, jaw=1.0, head=-.35, glow=1)], f=[F(stand=.4, hands=H2(38, 100)), F(stand=.8, hands=H2(36, 50), jaw=.5), F(stand=1.1, hands=H2(22, 20), jaw=1.0, head=-.3, glow=1)], b=[B(stand=.4, hands=H2(38, 100)), B(stand=1.1, hands=H2(22, 20))])
    A['smash'] = dict(s=[dict(stand=.7, near=(110, 56), far=(94, 56), lean=.1, jaw=1.0, glow=1), dict(stand=.0, near=(114, 134), far=(100, 133), lean=.12, by=7, jaw=1.0, head=.4, dust=2, glow=1.1), dict(stand=.0, near=(114, 135), far=(100, 134), lean=.12, by=8, jaw=.7, head=.4, dust=4), dict(near=(108, 134), far=(96, 133), by=4, jaw=.3, head=.2)], f=[F(stand=.6, hands=H2(24, 62), jaw=1.0), F(hands=H2(20, 132), by=8, head=.6, jaw=1.0, dust=2, glow=1), F(hands=H2(20, 133), by=8, head=.6, jaw=.6, dust=4)], b=[B(stand=.6, hands=H2(24, 62)), B(hands=H2(26, 130), by=8, dust=2)], t=[.05, .10, .14, .12])
    A['bellow'] = dict(s=[dict(stand=.95, near=(98, 92), far=(50, 90), jaw=1.0, head=-.45, lean=-.10, glow=1.1, blow=1), dict(stand=1.0, near=(100, 88), far=(48, 86), jaw=1.15, head=-.5, lean=-.12, glow=1.2, blow=1)], f=[F(stand=1.0, hands=H2(48, 76), jaw=1.1, head=-.4, glow=1.1), F(stand=1.0, hands=H2(50, 72), jaw=1.25, head=-.45, glow=1.2)], b=[B(stand=1.0, hands=H2(48, 76)), B(stand=1.0, hands=H2(50, 72))], loop=8)
    A['beat'] = dict(s=[dict(stand=1.0, near=(88, 78), far=(70, 58), jaw=.7, head=-.2), dict(stand=1.0, near=(82, 58), far=(88, 80), jaw=.9, head=-.3)], f=[F(stand=1.0, hands=((-10, 72), (26, 50)), jaw=.7), F(stand=1.0, hands=((-26, 50), (10, 72)), jaw=.9)], b=[B(stand=1.0, hands=((-24, 64), (30, 50))), B(stand=1.0, hands=((-30, 50), (24, 64)))], loop=7)
    A['hop'] = dict(s=[dict(by=9, near=(104, 135), far=(92, 134), head=.3), dict(stand=.35, near=(116, 88), far=(104, 86), feet={0: (44, 132, .6), 1: (32, 134, .6)}, by=-4, jaw=.5), dict(stand=.6, near=(108, 50), far=(92, 48), feet={0: (62, 122, .2), 1: (50, 120, .2)}, by=-6, jaw=.8), dict(stand=.3, near=(118, 92), far=(104, 90), feet={0: (62, 134), 1: (50, 134)}, by=-3, jaw=1.0)], f=[F(by=8, head=.3), F(stand=.6, hands=H2(46, 70)), F(stand=.4, hands=H2(34, 46), jaw=1.0)], b=[B(by=8), B(stand=.6, hands=H2(46, 70)), B(stand=.4, hands=H2(34, 46))])
    A['bound'] = dict(s=[dict(by=12, near=(114, 135), far=(100, 134), head=.45, jaw=.6, dust=2, lean=.08), dict(by=7, near=(108, 135), far=(96, 134), head=.25), dict(by=2, head=.1)], f=[F(by=11, head=.6, jaw=.6, dust=2), F(by=4, head=.2)], t=[.10, .10, .12])
    A['wake'] = dict(s=[dict(by=15, near=(110, 136), far=(98, 135), head=1.0, dead=True, hurt=True), dict(by=15, near=(110, 136), far=(98, 135), head=1.0, hurt=True, glow=.2), dict(by=10, head=.6, glow=.6), dict(stand=.5, near=(102, 100), head=.1, glow=.9, jaw=.3), dict(stand=1.0, near=(88, 78), far=(70, 58), jaw=.7, head=-.2), dict(stand=1.0, near=(82, 58), far=(88, 80), jaw=.9, head=-.3), dict(stand=1.0, near=(88, 78), far=(70, 58), jaw=.8, head=-.3), dict(stand=1.0, near=(100, 88), far=(48, 86), jaw=1.15, head=-.5, lean=-.12, glow=1.2, blow=1), dict(stand=.95, near=(98, 92), far=(50, 90), jaw=1.0, head=-.45, lean=-.10, glow=1.1, blow=1)])
    A['daze'] = dict(s=[dict(by=8 + i % 2, head=(.95, 1.0, .9, .98)[i], hurt=True, glow=.1, jaw=.3, bx=(0, 1, 2, 1)[i], near=(106, 136), far=(94, 135)) for i in range(4)], loop=4)
    A['spent'] = dict(s=[dict(by=4, head=.5, jaw=.4, glow=.3), dict(by=6, head=.6, jaw=.8, glow=.25), dict(by=5, head=.55, jaw=.55, glow=.3)], f=[F(by=4, head=.6, jaw=.4, glow=.3, hurt=True), F(by=6, head=.7, jaw=.8, glow=.3, hurt=True)], loop=3)
    A['fall'] = dict(s=[dict(stand=1.05, near=(102, 60), far=(44, 62), jaw=1.2, head=-.6, lean=-.15, hurt=True), dict(stand=.4, by=8, near=(112, 118), far=(98, 116), jaw=.7, head=.3, hurt=True), dict(by=16, near=(118, 135), far=(104, 134), jaw=.5, head=.9, hurt=True, dust=2), dict(by=24, near=(126, 136), far=(112, 136), jaw=.3, head=1.3, hurt=True, dead=True, feet={0: (36, 139), 1: (24, 139)}), dict(by=25, near=(127, 137), far=(113, 137), jaw=.2, head=1.35, hurt=True, dead=True, feet={0: (35, 139), 1: (23, 139)})], t=[.22, .15, .14, .2, 9.])
    return A, {'*': dict(w='rear', h='smash', s='wake', l='bellow'), 'throw': dict(w='scoop', h='throw'), 'swipe': dict(w='draw_arm', h='swipe'), 'swipe3': dict(w='rear', h='smash'), 'slide': dict(w='beat', h='smash'), 'roar': dict(w='beat', h='bellow', l='bellow'), 'rouse': dict(w='beat', h='bellow')}
ACTS['tundra'] = _whitemane


FM['fungal'] = dict(earth=R(['ink:0', 'bark_dark:1', 'bark_dark:2', 'bark:1', 'bark:2', 'bark:3']), moss=R(['ink:0', 'moss_fungal:0', 'moss_fungal:1', 'moss_fungal:2', 'moss_fungal:3', 'moss_fungal:4']), cap=R(['ink:0', 'cloth_red:0', 'rust:0', 'cloth_red:1', 'cloth_red:2', 'rust:3', 'rust:4']), pale=R(['ink:1', 'bark_pale:1', 'bark_pale:2', 'salt:2', 'salt:3', 'salt:4']),
    root=R(['ink:0', 'wood_dark:0', 'wood_dark:1', 'wood_dark:2', 'wood:2', 'wood:3']), stone=R(['ink:1', 'slate:1', 'slate:2', 'slate:3', 'slate:4', 'slate:5']), glow=R(['leaf:1', 'magic_green:0', 'magic_green:1', 'magic_green:2', 'magic_green:3', 'magic_green:4']), slime=R(['ink:0', 'cloth_purple:1', 'magic_violet:1', 'magic_violet:2', 'magic_violet:3']), dust=R(['ink:0', 'bark:1', 'bark:2', 'bark:3', 'bark:4']))



def shroom(C, fm, at, h, w, lean=0.0, ramp='cap'):
    t = add(at, (lean * h, -h)); C.paint(C.limb([at, t], [w * .32, w * .26]) & (C.yy < G), fm['pale'], steps=[2, 3, 4], mix=.3); m = C.blob([add(t, q) for q in ((-w, 1), (-w * .7, -w * .7), (0, -w), (w * .7, -w * .7), (w, 1))], 2); C.paint(m, fm[ramp], steps=[2, 3, 4, 5], mix=.4); C.flat(C.ell(t[0] - w * .3, t[1] - w * .5, w * .22, w * .16) & m, fm['pale'], 4)
def rotcap_cap(C, fm, at, a, k=1.0, squash=0.0, drip=0.0, front=False):
    """The cap itself: broad, sagging, holed, and dripping."""
    CA, PA, SL = fm['cap'], fm['pale'], fm['slime']; Q = lambda o: add(at, rot((o[0] * k * (1 + squash * .12), o[1] * k * (1 - squash * .25)), a))
    for i, (x, l_) in enumerate(((-34, 11), (-20, 7), (-6, 12), (9, 8), (22, 13), (35, 8))): q = Q((x, 3)); C.paint(C.limb([q, add(q, (0, l_ * (.6 + drip * .6))), add(q, (math.sin(i + drip * 3), l_ * (1 + drip)))], [2.6, 1.7, 1.9]), SL, steps=[2, 3, 4], mix=.3)
    m = C.blob([Q(q) for q in ((-44, 7), (-45, -3), (-36, -17), (-20, -27), (2, -31), (24, -26), (39, -14), (45, -1), (43, 8), (20, 5), (0, 8), (-22, 5))], 2); C.paint(m, CA, steps=[1, 2, 3, 4, 5], mix=.55, pw=1.1)
    un = m & C.poly([Q(q) for q in ((-46, 9), (-42, 1), (-20, 0), (0, 3), (20, 0), (42, 2), (46, 10))]); C.paint(un, PA, steps=[1, 2, 3], mix=.3, edge=False); [C.set(C.cap(Q((x, 0)), Q((x * 1.04, 8)), .5) & un, 1, PA) for x in range(-40, 42, 6)]
    for x, y, rx, ry in ((-30, -11, 6, 4.2), (-14, -20, 7, 4.6), (5, -14, 5, 3.6), (18, -21, 6, 4), (31, -9, 5.4, 4), (-4, -27, 4, 2.4), (-22, -4, 3.4, 2.2), (14, -5, 3.4, 2.2)): w_ = C.ell(*Q((x, y)), rx * k, ry * k, a) & m & ~un; C.paint(w_, PA, steps=[2, 3, 4], mix=.3, line=1)
    for x, y, r in ((-6, -8, 3.6), (25, -13, 2.8)): h_ = C.ell(*Q((x, y)), r * k, r * .8 * k, a) & m; C.flat(h_, INK, 0); C.set(shift(h_, 1, 0) & ~h_ & m, 5, CA)      # rotted through
    return m


def rotcap(fm, view='side', near=None, far=None, glow=.5, hurt=False, jaw=0.0, cap=1.0, squash=0.0, dust=0, dead=False, sway=0.0, hands=None, tip=0.0, drip=0.0, rise=0.0, **p):
    """Old Rotcap: a hill that got up. There is grass on it, a stump, somebody's fence, and on top the cap of the mushroom that grew through it all."""
    C = Canvas(S); EA, MO, CA, PA, RO, ST, GL = (fm[k] for k in ('earth', 'moss', 'cap', 'pale', 'root', 'stone', 'glow'))
    if view != 'side': return rotcap_front(fm, C, view == 'back', glow, hurt, jaw, cap, squash, dust, sway, hands, tip, drip, **p)
    hip, U, ft, wv, lean = two(p, 9.0, 7.0, 15.0); bx, by = p.get('bx', 0), p.get('by', 0); k_ = 1 - squash * .16; V = lambda o: U((o[0] * (1 + squash * .10), o[1] * k_)); fN = near or (100 + bx, 126 + min(0, by * .3)); fF = far or (34 + bx, 124)
    if p.get('gait') is not None: d1, h1 = step(p['gait'] + .3, 11, .62, 13); d2, h2 = step(p['gait'] + .8, 10, .62, 11); fN = (100 + d1, 126 - h1); fF = (38 + d2, 125 - h2)
    C.body_light(C.blob([V(q) for q in ((-42, 24), (-44, -4), (-30, -36), (0, -48), (28, -36), (40, -4), (38, 24))], 2), flat=.25, top=.35)
    def leg(i, st):
        (x, y), fd = ft[i]; top = U((-14 if i == 0 else 12, 8)); C.paint(C.limb([top, (x, y - 5)], [13, 11]) & (C.yy < G), EA, steps=st, mix=.45); [C.paint(C.limb([add(lerp(top, (x, y), .3), (q * 5, 0)), (x + q * 6, y - 3), (x + q * 9 + 3, y + 1)], [2.6, 2.2, 1.0]) & (C.yy < G), RO, steps=[max(1, s) for s in st[-3:]], mix=.2) for q in (-1, 0, 1)]
    def arm(sh, f, st, near_):
        el = ik(sh, f, 29, 30, -1 if f[1] < sh[1] + 6 else 1); C.paint(C.limb([sh, el], [11, 9.5]), EA, steps=st, mix=.45); C.paint(C.limb([el, f], [10.5, 9.5]) & (C.yy < G), EA, steps=st, mix=.45)
        for q in (-1, 1): a0 = add(sh, (q * 5, 2)); C.paint(C.limb([a0, add(lerp(sh, el, .6), (q * 6, 0)), add(el, (-q * 4, 2)), add(lerp(el, f, .55), (q * 6, 0)), add(f, (-q * 4, -6))], [2.4, 2.4, 2.4, 2.2, 1.8]) & (C.yy < G), RO, steps=[max(1, s) for s in st[-3:]], mix=.2)
        C.paint(C.blob([add(sh, q) for q in ((-12, 0), (-9, -11), (3, -13), (12, -5), (10, 5), (0, 3))], 2), MO, steps=st, mix=.4); fq = rock(C, ST, f, 14 if near_ else 12, 41 + near_, st, 1.12, 1.0, n=9); C.paint(C.limb([add(f, (-12, -7)), add(f, (-2, -12)), add(f, (10, -8))], [2.6, 3, 2.2]) & C.op, RO, steps=[max(1, s) for s in st[-3:]], mix=.2); [C.set(C.cap(add(f, (5, -5 + q * 4.5)), add(f, (13, -5 + q * 4)), .6) & fq, 1, ST) for q in range(3)]
        if near_: shroom(C, fm, add(lerp(sh, el, .5), (-9, 0)), 6, 4.6, -.5)
    leg(0, (1, 2)); arm(V((-22, -20)), fF, (1, 2, 3), 0)
    # the stalk of it, and then the hill
    st0 = V((-4, -40)); ct = add(st0, rot((0, -13 - rise), -lean - tip * .4)); C.paint(C.poly([add(st0, rot(q, -lean)) for q in ((-15, 6), (-10, -4), (10, -4), (15, 6))]) | C.limb([add(st0, (0, 2)), ct], [10, 9]), PA, steps=[1, 2, 3, 4], mix=.4); sk_ = C.poly([add(lerp(st0, ct, .55), rot(q, -lean)) for q in ((-10, -3), (10, -3), (14, 3), (7, 2), (3, 5), (-2, 2), (-7, 5), (-14, 3))]); C.paint(sk_, PA, steps=[2, 3, 4, 5], mix=.3)
    hill = C.blob([V(q) for q in ((-42, 26), (-46, 4), (-41, -22), (-24, -42), (0, -49), (22, -42), (37, -23), (43, 2), (40, 25), (0, 31))], 3) & (C.yy < G); C.paint(hill, EA, steps=[1, 2, 3, 4], mix=.55, pw=1.1)
    su = (C.xx - hip[0]) * math.cos(lean) + (C.yy - hip[1]) * math.sin(lean); sv = ((C.xx - hip[0]) * -math.sin(lean) + (C.yy - hip[1]) * math.cos(lean)) / k_
    for y0, st in ((-2, 1), (13, 1)): C.set(hill & (np.abs(sv - y0 - 3 * np.sin(su * .14 + y0)) < .7), st, EA)      # layers in the ground
    [C.paint(C.ell(*V((x, y)), r, r * .8) & hill, ST, steps=[2, 3, 4], mix=.3) for x, y, r in ((-30, 9, 4.5), (-14, 18, 3.6), (9, 22, 4.2), (-36, -6, 3.0), (-6, 4, 2.6))]
    turf = hill & (sv < -24 + np.sin(su * .32) * 3.2 + (np.abs(su) > 26) * 6); C.paint(turf, MO, steps=[1, 2, 3, 4], mix=.5, edge=False); C.set(turf & ~shift(turf, -1, 0) & hill, 1, MO)
    for x in (-36, -29, -21, 27, 33): q = V((x, -24 + abs(x + 4) * .20 - 6)); [blade(C, MO, add(q, (j * 2, 2)), add(q, (j * 3.4 + math.sin(wv) * 1.2, -6 - (j % 2) * 3)), 1.3) for j in (-1, 0, 1)]
    for x, y, l_ in ((-34, 0, 12), (-22, -8, 16), (24, 6, 13), (-12, -4, 12)): C.paint(C.limb([V((x, y)), V((x - 2, y + l_ * .5)), V((x + 1, y + l_))], [1.9, 1.4, .7]) & hill, RO, steps=[2, 3], mix=.2)      # roots hanging out of it
    fp = V((-33, -29)); [C.paint(C.poly([add(fp, (i * 7 - 2, 6 + i * -3)), add(fp, (i * 7 - 4, -8 + i * -3)), add(fp, (i * 7 - 1, -11 + i * -3)), add(fp, (i * 7 + 2, 5 + i * -3))]), RO, steps=[2, 3, 4], mix=.3) for i in range(3)]; C.paint(C.cap(add(fp, (-6, -2)), add(fp, (15, -9)), 1.2), RO, steps=[2, 3], mix=0)      # what is left of a fence
    leg(1, (1, 2, 3, 4))
    # its face: two burrows and a cave
    H = lambda o: V((o[0] + 22, o[1] - 14)); jy = jaw * 12
    C.paint(C.blob([H(q) for q in ((-15, -9), (-4, -14), (10, -13), (18, -6), (12, -3), (-4, -5), (-13, -2))], 2), MO, steps=[2, 3, 4], mix=.4)
    for x, y, rx, ry in ((-3, -1, 5.0, 4.6), (12, -1, 3.8, 4.4)):
        C.flat(C.ell(*H((x, y)), rx, ry, -lean), INK, 0)
        if not dead: C.flat(C.ell(*H((x + 1, y)), 1.6 + glow, .8 if hurt else 1.5 + glow), GL, 3, glow=True); C.flat(C.ell(*H((x + 1, y)), .9 + glow * .5, .5 if hurt else .9 + glow * .4), GL, 5, glow=True)
    mo_ = C.blob([H(q) for q in ((-9, 9), (2, 7), (15, 9), (17, 13 + jy * .5), (12, 15 + jy), (-4, 16 + jy), (-11, 13 + jy * .5))], 2) & hill; C.flat(mo_, INK, 0)
    if jaw > .2 and not dead: C.flat(C.ell(*H((3, 13 + jy * .55)), 6, 1 + jy * .28) & mo_, GL, 1, glow=True)
    for x, up_ in ((-6, 1), (0, 1), (6.5, 1), (12, 1), (-3, 0), (4, 0), (10, 0)): C.paint(C.poly([H(q) for q in (((x - 2.4, 7.5), (x + 2.4, 7.5), (x + 1.6, 12), (x - 1.6, 12)) if up_ else ((x - 2.2, 16 + jy), (x + 2.2, 16 + jy), (x + 1.4, 12.5 + jy), (x - 1.4, 12.5 + jy)))]) & C.op, ST, steps=[2, 3, 4], mix=.2)
    [C.paint(C.limb([H((x, 15 + jy)), H((x - 1, 22 + jy)), H((x + 1, 28 + jy + (i % 2) * 4))], [2.0, 1.5, .6]) & (C.yy < G), RO, steps=[2, 3, 4], mix=.2) for i, x in enumerate((-6, 0, 6, 12))]      # a beard of roots
    # the top: the stalk and the cap, or what is under it
    if cap > .5: rotcap_cap(C, fm, ct, -lean * .7 - tip, .92, squash, drip)
    else: C.paint(C.ell(ct[0], ct[1] - 1, 12, 5, -lean), PA, steps=[2, 3, 4], mix=.3); C.set(C.ell(ct[0], ct[1] - 1, 7, 2.4, -lean) & C.op, 1, PA)
    for x, y, h, w in ((-40, -14, 7, 5.5), (33, -30, 6, 4.6), (-29, -32, 9, 6)): shroom(C, fm, V((x, y)), h, w, -.25 if x < 0 else .3)
    arm(V((-6, -9)), fN, (1, 2, 3, 4), 1)
    if dust: dust_(C, fm['dust'], fN[0] if fN[1] > 118 else ft[1][0][0], 16, dust, 7)
    C.op &= C.yy < G; top_light(C, [MO, CA])
    return C.image()


def rotcap_front(fm, C, back, glow, hurt, jaw, cap, squash, dust, sway, hands, tip, drip, by=0.0, bx=0.0, gait=None, lean=0.0, feet=None, **_):
    EA, MO, CA, PA, RO, ST, GL = (fm[k] for k in ('earth', 'moss', 'cap', 'pale', 'root', 'stone', 'glow')); wv = 6.283 * (gait or 0); cx = 72 + sway * 4; hs = [list(h) for h in (hands or ((-41, 125), (41, 125)))]; fl = [0, 0]
    if gait is not None:
        by += 1.6 * math.cos(wv * 2); cx += 3.4 * math.sin(wv)
        for i in (0, 1): hs[i][1] -= step(gait + .5 * i + .3, 9, .62, 12)[1]; fl[i] = step(gait + .5 * i, 9, .62, 7)[1]
    k_ = 1 - squash * .16; O = lambda x, y: (cx + x * (.93 + squash * .1), 122 + by + (y - 122) * k_ + lean * 12 * (122 - y) / 60); C.body_light(C.ell(cx, 88 + by, 44, 40), flat=.25, top=.35)
    for i, sg in enumerate((-1, 1)): x = 72 + sg * 18; y = G - 2 - fl[i]; C.paint(C.limb([(cx + sg * 16, 108 + by), (x, y - 5)], [14, 12]) & (C.yy < G), EA, steps=[1, 2, 3], mix=.45); [C.paint(C.limb([(x + q * 5, y - 14), (x + q * 7, y - 3), (x + q * 11, y + 1)], [2.6, 2.2, 1.0]) & (C.yy < G), RO, steps=[2, 3, 4], mix=.2) for q in (-1, 0, 1)]
    def arm(i):
        sg = (-1, 1)[i]; f = (72 + sway * 4 + hs[i][0], hs[i][1]); sh = O(sg * 35, 84); el = ik(sh, f, max(23, math.hypot(f[0] - sh[0], f[1] - sh[1]) * .53), max(23, math.hypot(f[0] - sh[0], f[1] - sh[1]) * .53), 1 if (sg > 0) == (f[1] > sh[1]) else -1); C.paint(C.limb([sh, el], [11, 9.5]), EA, steps=[1, 2, 3, 4], mix=.45); C.paint(C.limb([el, f], [10.5, 9.5]) & (C.yy < G), EA, steps=[1, 2, 3, 4], mix=.45)
        for q in (-1, 1): C.paint(C.limb([add(sh, (q * 5, 2)), add(lerp(sh, el, .6), (q * 6, 0)), add(el, (-q * 4, 2)), add(lerp(el, f, .55), (q * 6, 0)), add(f, (-q * 4, -6))], [2.4, 2.4, 2.4, 2.2, 1.8]) & (C.yy < G), RO, steps=[2, 3, 4], mix=.2)
        C.paint(C.blob([add(sh, q) for q in ((-12, 0), (-9, -11), (3, -13), (12, -5), (10, 5), (0, 3))], 2), MO, steps=[1, 2, 3, 4], mix=.4); fq = rock(C, ST, f, 13.5, 41 + i, (1, 2, 3, 4), 1.12, 1.0, n=9); C.paint(C.limb([add(f, (-12, -7)), add(f, (0, -12)), add(f, (12, -7))], [2.6, 3, 2.4]) & C.op, RO, steps=[2, 3, 4], mix=.2); [C.set(C.cap(add(f, (x, 1)), add(f, (x, 9)), .6) & fq, 1, ST) for x in (-5, 0, 5)]
    over = [h[1] < 70 for h in hs]
    if back: [arm(i) for i in (0, 1)]
    st0 = O(0, 56); ct = add(st0, (tip * 6, -10)); C.paint(C.poly([add(st0, q) for q in ((-15, 6), (-10, -4), (10, -4), (15, 6))]) | C.limb([add(st0, (0, 2)), ct], [11, 10]), PA, steps=[1, 2, 3, 4], mix=.4); C.paint(C.poly([add(st0, q) for q in ((-11, -7), (11, -7), (15, -1), (8, -2), (3, 1), (-2, -2), (-7, 1), (-15, -1))]), PA, steps=[2, 3, 4, 5], mix=.3)
    hill = C.blob([O(-42, 126), O(-46, 102), O(-40, 74), (O(-22, 56)), O(0, 50), O(22, 56), O(40, 74), O(46, 102), O(42, 126), O(0, 131)], 3) & (C.yy < G); C.paint(hill, EA, steps=[1, 2, 3, 4], mix=.55, pw=1.1); su = C.xx - cx; sv = (C.yy - 122 - by) / k_ + 122
    for y0 in (100, 114): C.set(hill & (np.abs(sv - y0 - 3 * np.sin(su * .14 + y0)) < .7), 1, EA)
    [C.paint(C.ell(*O(x, y), r, r * .8) & hill, ST, steps=[2, 3, 4], mix=.3) for x, y, r in ((-32, 108, 4.5), (-12, 121, 3.6), (14, 119, 4.2), (34, 104, 3.4), (-38, 92, 3))]
    turf = hill & (sv < (76 if not back else 88) + np.sin(su * .32) * 3.2); C.paint(turf, MO, steps=[1, 2, 3, 4], mix=.5, edge=False); C.set(turf & ~shift(turf, -1, 0) & hill, 1, MO)
    for x, y, l_ in ((-34, 84, 13), (-24, 92, 14), (30, 88, 14), (22, 98, 12)): C.paint(C.limb([O(x, y), O(x - 2, y + l_ * .5), O(x + 1, y + l_)], [1.9, 1.4, .7]) & hill, RO, steps=[2, 3], mix=.2)
    if not back:
        jy = jaw * 13; C.paint(C.blob([O(-22, 78), O(-10, 72), O(0, 76), O(10, 72), O(22, 78), O(18, 82), O(0, 82), O(-18, 82)], 2), MO, steps=[2, 3, 4], mix=.4)
        for sg in (-1, 1): e = O(sg * 10, 87); C.flat(C.ell(*e, 5.4, 5.0, sg * .3), INK, 0); C.flat(C.ell(*e, 1.8 + glow, .8 if hurt else 1.6 + glow), GL, 3, glow=True); C.flat(C.ell(*e, 1 + glow * .5, .5 if hurt else 1 + glow * .4), GL, 5, glow=True)
        mo_ = C.blob([O(-15, 99), O(0, 97), O(15, 99), O(17, 104 + jy * .5), O(10, 107 + jy), O(-10, 107 + jy), O(-17, 104 + jy * .5)], 2) & hill; C.flat(mo_, INK, 0)
        if jaw > .2: C.flat(C.ell(*O(0, 103 + jy * .55), 8, 1 + jy * .28) & mo_, GL, 1, glow=True)
        for x, u_ in ((-11, 1), (-4, 1), (4, 1), (11, 1), (-7, 0), (0, 0), (7, 0)): C.paint(C.poly([O(*q) for q in (((x - 2.6, 97.5), (x + 2.6, 97.5), (x + 1.8, 102.5), (x - 1.8, 102.5)) if u_ else ((x - 2.4, 108 + jy), (x + 2.4, 108 + jy), (x + 1.5, 104 + jy), (x - 1.5, 104 + jy)))]) & C.op, ST, steps=[2, 3, 4], mix=.2)
        [C.paint(C.limb([O(x, 107 + jy), O(x - 1, 114 + jy), O(x + 1, 120 + jy + (i % 2) * 4)], [2.0, 1.5, .6]) & (C.yy < G), RO, steps=[2, 3, 4], mix=.2) for i, x in enumerate((-10, -4, 2, 8))]
        [arm(i) for i in (0, 1) if not over[i]]
    else:
        fp = O(-20, 78); [C.paint(C.poly([add(fp, (i * 9 - 2, 6)), add(fp, (i * 9 - 3, -9 - (i % 2) * 2)), add(fp, (i * 9, -12 - (i % 2) * 2)), add(fp, (i * 9 + 2, 6))]), RO, steps=[2, 3, 4], mix=.3) for i in range(5)]; C.paint(C.cap(add(fp, (-6, -3)), add(fp, (41, -4)), 1.2), RO, steps=[2, 3], mix=0)
    if cap > .5: rotcap_cap(C, fm, ct, -tip * .5 - sway * .03, .98, squash, drip, True)
    else: C.paint(C.ell(ct[0], ct[1] - 1, 13, 5), PA, steps=[2, 3, 4], mix=.3); C.set(C.ell(ct[0], ct[1] - 1, 8, 2.4) & C.op, 1, PA)
    for x, y, h, w in ((-37, 76, 7, 5.5), (36, 74, 8, 5)): shroom(C, fm, O(x, y), h, w, -.25 if x < 0 else .3)
    if not back: [arm(i) for i in (0, 1) if over[i]]
    if dust: [dust_(C, fm['dust'], 72 + h[0], 12, dust + i, 5) for i, h in enumerate(hs) if h[1] > 118]
    C.op &= C.yy < G; top_light(C, [MO, CA])
    return C.image()
DRAW['fungal'] = rotcap
FRAMES['fungal'] = lambda fm: std_frames(lambda **k: rotcap(fm, **k), dict(near=(84, 48), far=(48, 52), lean=-.08, glow=.8), dict(near=(108, 126), far=(80, 124), lean=.16, by=4, jaw=.8, glow=1), dict(lean=-.14, hurt=True, near=(96, 110), far=(28, 104), jaw=.4, tip=-.15), dict(near=(80, 30), far=(52, 34), lean=-.12, glow=1, jaw=.4), dict(near=(100, 126), by=2, squash=.3), dict(hands=((-34, 34), (34, 34)), jaw=.4), dict(hands=((-24, 126), (24, 126)), lean=.4, by=3, jaw=.9), dict(hands=((-34, 34), (34, 34))), dict(hands=((-34, 126), (34, 126)), lean=.3, by=3), dict(squash=.12, drip=.3))
def _rotcap():
    A = {}; F = lambda **k: dict(F_, **k); B = lambda **k: dict(B_, **k); H2 = lambda x, y: ((-x, y), (x, y))
    A['draw_arm'] = dict(s=[dict(near=(80, 108), lean=.0), dict(near=(52, 84), lean=-.08, glow=.8), dict(near=(42, 58), lean=-.14, glow=1, tip=-.08, jaw=.3)], f=[F(hands=((-45, 125), (52, 80))), F(hands=((-43, 124), (50, 42)), sway=.8, glow=1, jaw=.3)], b=[B(hands=((-52, 80), (45, 125))), B(hands=((-50, 42), (43, 124)), sway=-.8)])
    A['punch'] = dict(s=[dict(near=(98, 70), lean=.05, jaw=.6), dict(near=(122, 122), lean=.18, by=3, jaw=1, glow=1, tip=.12, dust=2, bx=2), dict(near=(121, 126), lean=.18, by=4, jaw=.6, tip=.10, dust=4, bx=2)], f=[F(hands=((-43, 124), (30, 70)), jaw=.6), F(hands=((-43, 124), (12, 126)), lean=.4, sway=-.5, jaw=1, dust=2), F(hands=((-43, 124), (12, 127)), lean=.4, sway=-.5, jaw=.5, dust=4)], b=[B(hands=((-30, 70), (43, 124))), B(hands=((-20, 124), (43, 124)), lean=.3, sway=.5)], t=[.05, .10, .16])
    A['heave'] = dict(s=[dict(near=(96, 96), far=(46, 94)), dict(near=(92, 54), far=(52, 52), lean=-.05, glow=.8), dict(near=(80, 26), far=(50, 28), lean=-.12, glow=1, jaw=.5, tip=-.10), dict(near=(74, 18), far=(46, 21), lean=-.16, glow=1.1, jaw=.7, tip=-.14)], f=[F(hands=H2(48, 92)), F(hands=H2(44, 50), glow=.8), F(hands=H2(26, 22), glow=1.1, jaw=.7)], b=[B(hands=H2(48, 92)), B(hands=H2(26, 22))])
    A['pound'] = dict(s=[dict(near=(108, 62), far=(86, 62), lean=.08, jaw=1, glow=1), dict(near=(112, 128), far=(84, 126), lean=.24, by=6, squash=.6, jaw=1, glow=1.1, tip=.2, drip=1, dust=2), dict(near=(112, 129), far=(84, 127), lean=.24, by=6, squash=.4, jaw=.6, tip=.16, dust=4), dict(near=(112, 129), far=(84, 127), lean=.2, by=4, jaw=.3, tip=.1)], f=[F(hands=H2(26, 66), jaw=1), F(hands=H2(20, 127), lean=.6, by=5, squash=.6, jaw=1, drip=1, dust=2), F(hands=H2(20, 128), lean=.6, by=5, squash=.4, jaw=.5, dust=4)], b=[B(hands=H2(26, 66)), B(hands=H2(32, 126), lean=.5, by=5, squash=.6, dust=2)], t=[.05, .11, .14, .14])
    A['stamp_w'] = dict(s=[dict(squash=.3, by=3), dict(feet={1: (84, 128, .3)}, lean=-.08, near=(100, 104), glow=.8), dict(feet={1: (88, 114, .4)}, lean=-.14, near=(98, 92), far=(26, 108), glow=1, jaw=.4, tip=-.1)], f=[F(squash=.3, by=3), F(sway=-1.0, hands=H2(48, 104), jaw=.4, glow=1)], b=[B(squash=.3), B(sway=1.0, hands=H2(48, 104))])
    A['stomp'] = dict(s=[dict(squash=.7, by=8, lean=.08, jaw=.9, drip=1, dust=2, tip=.1, glow=1), dict(squash=.35, by=4, lean=.05, jaw=.6, dust=4), dict(squash=.1, by=1, jaw=.2)], f=[F(squash=.7, by=7, jaw=.9, drip=1, dust=2), F(squash=.3, by=3, jaw=.5, dust=4)], b=[B(squash=.7, by=7, dust=2), B(squash=.3, by=3)], t=[.10, .12, .12])
    A['shake'] = dict(s=[dict(lean=(.10, -.10, .12, -.12, .13, -.13)[i], tip=(.14, -.14, .17, -.17, .18, -.18)[i], drip=.3 + i * .12, jaw=.3 + i * .08, glow=.6 + i * .08, squash=.15 * (i % 2)) for i in range(6)], f=[F(sway=(.8, -.8, .9, -.9)[i], tip=(.2, -.2, .24, -.24)[i], drip=.4 + i * .15, jaw=.3 + i * .12, glow=.7 + i * .1) for i in range(4)], b=[B(sway=(.8, -.8, .9, -.9)[i], tip=(.2, -.2, .24, -.24)[i]) for i in range(4)])
    A['grab_cap'] = dict(s=[dict(near=(94, 74), far=(50, 70)), dict(near=(90, 48), far=(30, 48), rise=0, glow=.8), dict(near=(92, 34), far=(28, 36), rise=6, lean=-.08, glow=1, tip=-.1), dict(near=(80, 22), far=(18, 28), rise=13, lean=-.16, glow=1.1, tip=-.25, jaw=.5)], f=[F(hands=H2(44, 74)), F(hands=H2(42, 46), jaw=.3), F(hands=H2(42, 36), tip=.2, jaw=.5)], b=[B(hands=H2(44, 74)), B(hands=H2(42, 40))])
    A['fling_cap'] = dict(s=[dict(near=(112, 60), far=(86, 58), cap=0, lean=.10, jaw=.9, glow=1.1), dict(near=(122, 88), far=(96, 88), cap=0, lean=.2, jaw=1, glow=1), dict(near=(110, 112), cap=0, lean=.08, jaw=.4)], f=[F(hands=H2(22, 60), cap=0, jaw=1), F(hands=H2(24, 98), cap=0, lean=.4, jaw=.8)], b=[B(hands=H2(26, 60), cap=0), B(hands=H2(32, 104), cap=0, lean=.3)], t=[.06, .10, .30])
    A['hop'] = dict(s=[dict(squash=.6, by=8), dict(squash=-.3, by=-3, near=(112, 90), far=(20, 90), feet={0: (52, 134), 1: (74, 134)}), dict(squash=-.2, by=-3, near=(108, 70), far=(22, 74), feet={0: (54, 128), 1: (74, 128)}, jaw=.5), dict(squash=-.2, by=-2, near=(110, 96), far=(22, 98), feet={0: (50, 136), 1: (76, 136)}, jaw=.8)], f=[F(squash=.6, by=7), F(squash=-.3, hands=H2(56, 84)), F(squash=-.2, hands=H2(52, 100), jaw=.8)], b=[B(squash=.6, by=7), B(squash=-.3, hands=H2(56, 84)), B(squash=-.2)])
    A['bound'] = dict(s=[dict(squash=.8, by=10, drip=1, dust=2, jaw=.6), dict(squash=.4, by=5), dict(squash=.1, by=1)], f=[F(squash=.8, by=9, drip=1, dust=2), F(squash=.3, by=3)], t=[.10, .12, .12])
    A['wake'] = dict(s=[dict(by=30, near=(104, 146), far=(30, 146), dead=True, feet={0: (46, 150), 1: (80, 150)}), dict(by=30, near=(104, 146), far=(30, 146), glow=.2, hurt=True, feet={0: (46, 150), 1: (80, 150)}), dict(by=28, near=(106, 130), far=(28, 130), glow=.6, tip=.06, feet={0: (46, 150), 1: (80, 150)}, dust=2), dict(by=14, near=(108, 128), far=(28, 128), glow=.8, tip=-.06, dust=4, jaw=.2), dict(by=2, near=(104, 124), glow=1, lean=.04), dict(near=(108, 84), far=(20, 84), lean=-.12, jaw=1, glow=1.1, tip=-.15, by=-2), dict(near=(110, 78), far=(18, 79), lean=-.14, jaw=1.1, glow=1.2, tip=-.18, by=-2, drip=.6), dict(near=(108, 84), far=(20, 84), lean=-.12, jaw=1, glow=1.1, tip=-.12, by=-2), dict(squash=.1)])
    A['rattle'] = dict(s=A['shake']['s'][2:], f=A['shake']['f'], b=A['shake']['b'], loop=12)
    A['roar'] = dict(s=[dict(near=(108, 84), far=(20, 84), lean=-.12, jaw=1, glow=1.1, tip=-.15, by=-2), dict(near=(110, 78), far=(18, 79), lean=-.14, jaw=1.15, glow=1.2, tip=-.18, by=-2, drip=.6)], f=[F(hands=H2(54, 80), jaw=1, glow=1.1), F(hands=H2(56, 75), jaw=1.15, glow=1.2, drip=.6)], b=[B(hands=H2(54, 80)), B(hands=H2(56, 75))], loop=7)
    A['daze'] = dict(s=[dict(by=9 + i % 2, lean=(.16, .13, .10, .13)[i], near=(108, 128), far=(34, 128), hurt=True, glow=.1, squash=.3, tip=(.2, .1, -.05, .1)[i], jaw=.3) for i in range(4)], loop=4)
    A['spent'] = dict(s=[dict(by=5, lean=.10, near=(106, 128), far=(34, 127), glow=.3, squash=.25, jaw=.3, tip=.06), dict(by=6, lean=.12, near=(106, 128), far=(34, 127), glow=.25, squash=.4, jaw=.55, tip=.08), dict(by=5, lean=.11, near=(106, 128), far=(34, 127), glow=.3, squash=.3, jaw=.4, tip=.07)], f=[F(by=5, glow=.3, squash=.25, jaw=.3, hurt=True), F(by=6, glow=.25, squash=.4, jaw=.55, hurt=True)], loop=3)
    A['fall'] = dict(s=[dict(near=(112, 76), far=(14, 78), lean=-.2, jaw=1.2, glow=1.2, tip=-.3, hurt=True), dict(by=10, near=(110, 124), far=(28, 124), lean=.06, jaw=.8, glow=.7, tip=.1, hurt=True, squash=.3), dict(by=20, near=(114, 130), far=(24, 130), lean=.14, jaw=.6, glow=.35, tip=.25, hurt=True, squash=.4, feet={0: (46, 146), 1: (80, 146)}, dust=2), dict(by=29, near=(118, 134), far=(20, 134), lean=.16, jaw=.4, glow=.1, tip=.4, hurt=True, squash=.35, feet={0: (46, 150), 1: (80, 150)}, dust=4), dict(by=30, near=(119, 135), far=(19, 135), lean=.16, jaw=.3, dead=True, tip=.45, hurt=True, squash=.3, feet={0: (46, 150), 1: (80, 150)})], t=[.24, .16, .14, .2, 9.])
    return A, {'*': dict(w='heave', h='pound', s='wake', l='roar'), 'fists': dict(w='draw_arm', h='punch'), 'fists3': dict(w='heave', h='pound'), 'march': dict(w='heave', h='pound'), 'rain': dict(w='shake', l='rattle'), 'stomp': dict(w='stamp_w', h='stomp'), 'cap': dict(w='grab_cap', h='fling_cap'), 'rouse': dict(w='shake', h='roar')}
ACTS['fungal'] = _rotcap


# ================================================================== Black Wing
FM['autumn'] = dict(plume=R(['ink:0', 'obsidian:0', 'obsidian:1', 'obsidian:2', 'obsidian:3', 'cloth_purple:3', 'magic_violet:3']), dark=R(['ink:0', 'ink:1', 'obsidian:0', 'obsidian:1', 'obsidian:2']), beak=R(['ink:0', 'coal:2', 'coal:3', 'coal:4', 'bark_pale:2', 'bark_pale:4']), leg=R(['ink:0', 'coal:1', 'coal:3', 'bark_pale:0', 'bark_pale:2']),
    gold=R(['ink:1', 'gold:1', 'gold:2', 'gold:3', 'gold:4', 'gold:5']), card=R(['ink:1', 'cloth_red:1', 'cloth_red:2', 'ui_paper:3', 'ui_paper:4']), straw=R(['ink:0', 'straw:1', 'straw:2', 'straw:3', 'straw:4']), glow=R(['magic_red:0', 'magic_red:1', 'magic_red:2', 'magic_red:3', 'magic_red:4', 'petal_white:4']), dust=R(['ink:0', 'leaf_autumn:0', 'leaf_autumn:1', 'leaf_autumn:2', 'leaf_autumn:3']))


def quill(C, ramp, at, a, ln, w, st, tip=.5):
    """One long feather, its shaft a light line down it."""
    u = (math.cos(a), -math.sin(a)); v = (u[1], -u[0]); Q = lambda d, k: (at[0] + u[0] * d + v[0] * k, at[1] + u[1] * d + v[1] * k); m = C.poly([Q(0, -w * .5), Q(ln * .35, -w), Q(ln * .8, -w * .85), Q(ln, 0), Q(ln * .82, w * .7), Q(ln * .35, w), Q(0, w * .5)]) & (C.yy < G); C.paint(m, ramp, steps=st, mix=.3); C.set(C.cap(Q(ln * .1, 0), Q(ln * .86, 0), .45) & m, min(len(ramp) - 1, st[-1] + 1), ramp)
    return m
def wing_(C, fm, sh, a, b, s, far=False, k=1.0):
    """A wing: its arm at angle a, the ends of its feathers at angle b, trailing on the side s (1: behind her as she faces right)."""
    PL = fm['plume']; st = [1, 1, 2] if far else [1, 2, 3]; el = add(sh, (math.cos(a) * 15 * k, -math.sin(a) * 15 * k)); wr = add(el, (math.cos(a - .35 * s) * 17 * k, -math.sin(a - .35 * s) * 17 * k))
    for i in range(7): t = i / 6.0; quill(C, PL, lerp(wr, add(wr, (math.cos(b) * 4, -math.sin(b) * 4)), t), b + s * (1.15 * (1 - t) - .05), (50 - 15 * abs(t - .75) - 12 * (1 - t)) * k, 3.6 * k, st)
    for i in range(6): t = i / 5.0; q = lerp(sh, wr, t); quill(C, PL, q, a + s * (1.55 - .30 * t) if abs(a - b) < 1.4 else lerp((a + s * 1.5, 0), (b + s * 1.1, 0), t)[0], (30 + 5 * t) * k, 4.2 * k, st)
    for i in range(7): t = i / 6.0; q = lerp(add(sh, (0, 0)), wr, t); quill(C, PL, q, a + s * (1.35 - .2 * t), 15 * k, 3.4 * k, [2, 3, 4] if not far else [1, 2, 2])
    C.paint(C.limb([sh, el, wr], [6.4 * k, 5.0 * k, 3.6 * k]), PL, steps=[2, 3, 4] if not far else [1, 2, 2], mix=.4)
    return wr
def talon(C, fm, hip, ft, far, fd=0.0):
    PL, LG = fm['plume'], fm['leg']; an = add(ft, (-3 - fd * 6, -11 + fd * 2)); C.paint(C.limb([hip, lerp(hip, an, .55), an], [8.5, 6, 3]) & (C.yy < G), PL, steps=[1, 1, 2] if far else [1, 2, 3], mix=.4); st = [1, 2] if far else [2, 3, 4]; C.paint(C.limb([an, ft], [2.6, 2.4]), LG, steps=st, mix=.2)
    for dx, dy in ((9, 1), (7, -2), (4, 2), (-6, 1)): a = rot((dx, dy), -fd * .9); e = add(ft, a); C.paint(C.limb([ft, e], [2.2, 1.7]) & (C.yy < G), LG, steps=st, mix=.2); blade(C, LG, e, add(e, rot((4 if dx > 0 else -4, 2.6), -fd * .9)), 1.6, far=far, glint=False)


def blackwing(fm, view='side', head=0.0, jaw=0.0, wing=None, far_wing=None, tuck=0.0, glow=.6, hurt=False, fan=0.0, ruff=0.0, dust=0, dead=False, sway=0.0, reach=0.0, leaves=0, **p):
    """Black Wing: older than the fence posts. What shines, she takes, and she wears what she has taken."""
    C = Canvas(S); PL, DK, BK, LG, GD, CD, SW, GL = (fm[k] for k in ('plume', 'dark', 'beak', 'leg', 'gold', 'card', 'straw', 'glow'))
    if view != 'side': return blackwing_front(fm, C, view == 'back', head, jaw, wing, tuck, glow, hurt, fan, ruff, dust, sway, leaves, **p)
    gait = p.get('gait'); wv = 6.283 * (gait or 0); by, bx, lean = p.get('by', 0.0), p.get('bx', 0.0), p.get('lean', 0.0)
    if gait is not None: by += 1.6 * math.cos(wv * 2 + .4); lean += .05 * math.sin(wv * 2); head += .12 * math.sin(wv * 2 - .8); reach += .3 * math.sin(wv * 2 - .4)
    c0 = (70 + bx, 90 + by); P = lambda o: add(c0, rot(o, lean)); ft = [(62 + bx * .4, G - 3, 0.0), (76 + bx * .4, G - 3, 0.0)]
    if gait is not None:
        for i in (0, 1): d, h = step(gait + .5 * i, 11, .6, 11); ft[i] = (70 + d, G - 3 - h, h / 11 * .7)
    if tuck:
        for i in (0, 1): q = P((8 + i * 8 + tuck * 6, 26 - tuck * 4)); ft[i] = (ft[i][0] + (q[0] - ft[i][0]) * min(1, tuck), ft[i][1] + (q[1] - ft[i][1]) * min(1, tuck), 0.3 * tuck)
    for i, f in (p.get('feet') or {}).items(): ft[i] = (f[0], f[1], f[2] if len(f) > 2 else 0.0)
    C.body_light(C.ell(*c0, 28, 20, .3 + lean) | C.ell(*P((28, -28)), 14, 14), flat=.2, top=.3)
    if wing is not None or far_wing is not None: w2 = far_wing or (wing[0] - .16, wing[1] - .1); wing_(C, fm, P((12, -12)), w2[0] + lean * .6, w2[1] + lean * .6, 1, True)
    for i in range(5): quill(C, PL, P((-20, 4)), 3.36 + lean + (i - 2) * (.10 + fan * .16), 40 + (2 - abs(i - 2)) * 4, 5.0, [1, 2, 3] if i % 2 else [1, 2, 2])      # her tail
    talon(C, fm, P((-2, 12)), ft[0][:2], True, ft[0][2])
    body = C.blob([P(q) for q in ((-28, 2), (-14, -14), (8, -20), (24, -16), (28, -2), (18, 14), (0, 18), (-18, 13))], 3); C.paint(body, PL, steps=[1, 2, 3, 4], mix=.5, pw=1.1)
    for r in range(3): shag(C, PL, [P((-16 + r * 10, 2 + r)), P((-4 + r * 10, 10 + r)), P((8 + r * 8, 9 - r * 3))], 11, 3.6, 3 + r, (1, 2, 3), -2.2 + lean, .4)
    talon(C, fm, P((8, 13)), ft[1][:2], False, ft[1][2])
    nb = P((20, -14)); hc = add(nb, rot((12 + reach * 10, -18 + head * 24 - reach * 2), lean * .5)); hd = lean * .35 - head * .55 + .04; H = lambda o: add(hc, rot(o, hd))
    C.paint(C.limb([nb, lerp(nb, hc, .5), hc], [15, 12.5, 11]), PL, steps=[1, 2, 3, 4], mix=.5)
    shag(C, PL, [P((10, -20)), lerp(P((8, -22)), hc, .6), H((-9, -4))], 13 + ruff * 5, 3.6, 11, (2, 3, 4), 2.75 + lean - ruff * .5, .4); shag(C, PL, [P((28, -6)), lerp(P((30, -8)), H((2, 10)), .55), H((4, 9))], 14 + ruff * 6, 3.8, 12, (2, 3, 4), -1.9 + ruff * .5, .5)
    if wing is None:                                                  # folded: layer upon layer, down to the points crossed over her tail
        sh = P((13, -12))
        for i in range(6): quill(C, PL, P((6 - i * 2, -8 + i * 2.4)), 3.40 + lean + i * .075, 52 - i * 5, 4.8, [1, 2, 3])
        for i in range(5): quill(C, PL, P((10 - i * 3.6, -10 + i * 3.4)), 3.60 + lean + i * .12, 27 - i * 1.6, 5.0, [2, 3, 4] if i % 2 else [1, 2, 3])
        for i in range(5): quill(C, PL, P((13 - i * 4.0, -14 + i * 4.0)), 3.85 + lean + i * .08, 13, 4.4, [2, 3, 4])
        C.paint(C.ell(*add(sh, (-2, 1)), 8, 7), PL, steps=[2, 3, 4, 5], mix=.4)
    # what she has taken, on a string
    a_, b_ = lerp(P((8, -20)), hc, .42), lerp(P((30, -4)), hc, .30); cord = [add(lerp(a_, b_, t), (5 * math.sin(math.pi * t), 6 * math.sin(math.pi * t))) for t in (0, .25, .5, .75, 1)]; C.paint(C.limb(cord, [1.0] * 5), SW, steps=[2, 3], mix=0)
    q = cord[1]; C.paint(C.ell(q[0], q[1] + 4, 3.2, 3.2), GD, steps=[2, 3, 4], mix=.3); C.set(C.ell(q[0], q[1] + 4, 1.2, 1.4) & C.op, 1, GD)
    q = add(cord[2], (0, 1)); cd = C.poly([add(q, rot(o, .18)) for o in ((-3.6, 0), (3.6, 0), (3.6, 10), (-3.6, 10))]); C.paint(cd, CD, steps=[3, 4], mix=0); C.flat(C.poly([add(q, rot(o, .18)) for o in ((-2.4, 1.4), (2.4, 1.4), (2.4, 8.6), (-2.4, 8.6))]), CD, 1); C.flat(C.ell(*add(q, rot((0, 5), .18)), 1.4, 1.7), GD, 4)      # somebody's card
    q = cord[3]; C.paint(C.ell(q[0], q[1] + 4, 2.8, 3.0), GD, steps=[2, 3, 4], mix=.3); C.flat(C.cap((q[0] - 2.4, q[1] + 6), (q[0] + 2.4, q[1] + 6), .5), GD, 1)
    # the head
    J = lambda o: H(add((8, 3), rot((o[0] - 8, o[1] - 3), -jaw * .55)))
    if jaw > .06: C.flat(C.poly([H((8, 1)), H((34, 1)), J((30, 5)), J((8, 5))]), MOUTH, 0); C.flat(C.limb([J((10, 4)), J((20, 3)), J((26, 1 - jaw * 2))], [1.8, 1.5, .6]), R(['ink:0', 'cloth_red:1', 'cloth_red:2']), 2)
    C.paint(C.blob([J(o) for o in ((4, 3), (16, 3.6), (31, 4.4), (22, 8), (8, 9))], 1), BK, steps=[1, 2, 3], mix=.3)
    C.paint(C.ell(*hc, 13, 12, hd), PL, steps=[1, 2, 3, 4, 5], mix=.5)
    bk = C.blob([H(o) for o in ((5, -7), (14, -8), (25, -5), (34, 0), (36, 6), (31, 3), (18, 3), (6, 4))], 1); C.paint(bk, BK, steps=[1, 2, 3, 4], mix=.4); C.set(C.cap(H((8, -5)), H((28, -2)), .7) & bk, 5, BK); C.set(C.ell(*H((13, -3)), 2.2, 1.0, hd) & bk, 0, BK)
    shag(C, PL, [H((4, -6)), H((10, -8))], 8, 2.4, 14, (2, 3, 4), .1 + hd, .3); shag(C, PL, [H((-11, -4)), H((-4, -11)), H((3, -10))], 9 + ruff * 9, 2.8, 15, (2, 3, 4), 2.5 + hd - ruff * .5, .4)
    if dead: C.flat(C.cap(H((1, -3)), H((6, -3)), .8), DK, 0)
    else:
        eye(C, GL, *H((3.5, -2.5)), 2.8, .8 if hurt else 1.8 + glow * .7, hd - .15, sock=DK, sock_step=0, socket=1.6, hot=5); C.set(C.cap(H((-1, -9)), H((8, 5)), .5) & C.on(C.ell(*hc, 13, 12, hd), PL) & ~C.ell(*H((3.5, -2.5)), 4, 3.2), 5, PL)
        if glow > .95: C.flat(C.limb([H((3, -3)), H((-6, -5)), H((-14, -5))], [1.3, .9, .3]), GL, 3, glow=True)
    if wing is not None: wing_(C, fm, P((13, -11)), wing[0] + lean * .6, wing[1] + lean * .6, 1)
    if leaves: [C.flat(C.poly([add(q, rot(o, a)) for o in ((-3, 0), (0, -1.6), (3, 0), (0, 1.6))]) & ~C.op.copy() & (C.yy < G), fm['dust'], 2 + i % 3) for i, (q, a) in enumerate(((c0[0] + math.cos(i * .7 + leaves) * (40 + (i * 7) % 26), G - 6 - (i * 11 + leaves * 9) % 50), i * 1.3 + leaves) for i in range(9))]
    if dust: dust_(C, fm['dust'], ft[1][0], 15, dust, 7)
    C.op &= C.yy < G; top_light(C, [PL])
    return C.image()


def blackwing_front(fm, C, back, head, jaw, wing, tuck, glow, hurt, fan, ruff, dust, sway, leaves, by=0.0, bx=0.0, gait=None, lean=0.0, feet=None, **_):
    PL, DK, BK, LG, GD, CD, SW, GL = (fm[k] for k in ('plume', 'dark', 'beak', 'leg', 'gold', 'card', 'straw', 'glow')); wv = 6.283 * (gait or 0); cx = 72 + sway * 4; fl = [0.0, 0.0]
    if gait is not None: by += 1.6 * math.cos(wv * 2 + .4); cx += 3.4 * math.sin(wv); head += .1 * math.sin(wv * 2); fl = [step(gait + .5 * i, 9, .6, 11)[1] for i in (0, 1)]
    O = lambda x, y: (cx + x, y + by); C.body_light(C.ell(cx, 86 + by, 22, 28), flat=.2, top=.3)
    if not back: [quill(C, PL, O(0, 104), -1.571 + (i - 2) * (.10 + fan * .2), 26 + (2 - abs(i - 2)) * 3, 4.6, [1, 1, 2]) for i in range(5)] if tuck < .5 or fan else None
    if wing is not None:
        for sg in (-1, 1): wing_(C, fm, O(sg * 17, 74), wing[0] if sg > 0 else math.pi - wing[0], wing[1] if sg > 0 else math.pi - wing[1], -sg if not back else -sg, back is False and False)
    for i, sg in enumerate((-1, 1)):
        ft = (72 + sg * 10, G - 3 - fl[i]) if not tuck else O(sg * 11, 112 + 8 * (1 - tuck)); an = add(ft, (0, -11)); C.paint(C.limb([O(sg * 9, 102), an], [8.5, 3.2]) & (C.yy < G), PL, steps=[1, 2, 3], mix=.4); C.paint(C.limb([an, ft], [2.6, 2.4]), LG, steps=[2, 3, 4], mix=.2)
        for dx in (-6, 0, 6): e = add(ft, (dx, 2 + (6 if tuck else 0))); C.paint(C.limb([ft, e], [2.2, 1.7]) & (C.yy < G), LG, steps=[2, 3, 4], mix=.2); blade(C, LG, e, add(e, (dx * .3, 3.4)), 1.6, glint=False)
    body = C.blob([O(-14, 62), O(14, 62), O(24, 78), O(22, 98), O(10, 110), O(-10, 110), O(-22, 98), O(-24, 78)], 3); C.paint(body, PL, steps=[1, 2, 3, 4], mix=.5, pw=1.1)
    for r in range(3): shag(C, PL, [O(-19 + r * 2, 84 + r * 9 if not back else 74 + r * 11), O(0, 90 + r * 9 if not back else 80 + r * 11), O(19 - r * 2, 84 + r * 9 if not back else 74 + r * 11)], 12, 3.8, 3 + r, (1, 2, 3) if r else (2, 3, 4), -1.571, .4)
    if back: [quill(C, PL, O(0, 98), -1.571 + (i - 2) * (.12 + fan * .2), 34 + (2 - abs(i - 2)) * 4, 5.2, [1, 2, 3]) for i in range(5)]
    if wing is None:
        for sg in (-1, 1):
            for i in range(5): quill(C, PL, O(sg * (23 - i * 1.5), 76 + i * 4), -1.571 + sg * (.10 - i * .10), 40 - i * 3, 4.8, [1, 2, 3])
            for i in range(4): quill(C, PL, O(sg * (24 - i * 2.4), 72 + i * 4), -1.571 + sg * (.05 - i * .12), 17, 4.8, [2, 3, 4])
            C.paint(C.ell(*O(sg * 21, 72), 7.5, 7), PL, steps=[2, 3, 4, 5], mix=.4)
    hc = O(sway * 3, 52 + head * 22); H = lambda x, y: (hc[0] + x, hc[1] + y); C.paint(C.limb([O(0, 70), hc], [15, 12]), PL, steps=[1, 2, 3, 4], mix=.5); shag(C, PL, [O(-15, 66), O(0, 71), O(15, 66)], 14 + ruff * 6, 3.8, 12, (2, 3, 4), -1.571, .5 + ruff * .5)
    if not back:
        cord = [O(-14, 70), O(-8, 78), O(0, 81), O(8, 78), O(14, 70)]; C.paint(C.limb(cord, [1.0] * 5), SW, steps=[2, 3], mix=0); C.paint(C.ell(cord[1][0], cord[1][1] + 4, 3.2, 3.2), GD, steps=[2, 3, 4], mix=.3); C.set(C.ell(cord[1][0], cord[1][1] + 4, 1.2, 1.4) & C.op, 1, GD); C.paint(C.ell(cord[3][0], cord[3][1] + 4, 2.8, 3.0), GD, steps=[2, 3, 4], mix=.3)
        q = cord[2]; C.paint(C.poly([add(q, o) for o in ((-4, 0), (4, 0), (4, 11), (-4, 11))]), CD, steps=[3, 4], mix=0); C.flat(C.poly([add(q, o) for o in ((-2.7, 1.5), (2.7, 1.5), (2.7, 9.5), (-2.7, 9.5))]), CD, 1); C.flat(C.ell(q[0], q[1] + 5.5, 1.5, 1.8), GD, 4)
    C.paint(C.ell(*hc, 13, 12), PL, steps=[1, 2, 3, 4, 5], mix=.5); shag(C, PL, [H(-10, -7), H(0, -11), H(10, -7)], 8 + ruff * 9, 2.8, 15, (2, 3, 4), 1.571 if not back else -1.571, .9)
    if not back:
        if jaw > .06: C.paint(C.poly([H(-4, 4), H(4, 4), H(1.5, 13 + jaw * 9), H(-1.5, 13 + jaw * 9)]), BK, steps=[1, 2, 3], mix=.3); C.flat(C.poly([H(-3, 4), H(3, 4), H(.8, 10 + jaw * 7), H(-.8, 10 + jaw * 7)]), MOUTH, 1)
        bk = C.blob([H(-6, -3), H(6, -3), H(5, 5), H(1.4, 16), H(-1.4, 16), H(-5, 5)], 1); C.paint(bk, BK, steps=[1, 2, 3, 4], mix=.4); C.set(C.cap(H(-1, -1), H(-.6, 12), .7) & bk, 5, BK)
        for sg in (-1, 1): eye(C, GL, *H(sg * 7.4, -3), 2.6, .8 if hurt else 1.7 + glow * .7, sg * .35, sock=DK, sock_step=0, socket=1.4, hot=5)
        shag(C, PL, [H(-5, -5), H(0, -6), H(5, -5)], 6, 2.2, 14, (2, 3, 4), -1.571, .5)
    if dust: dust_(C, fm['dust'], 72, 22, dust, 7)
    C.op &= C.yy < G; top_light(C, [PL])
    return C.image()
DRAW['autumn'] = blackwing
FRAMES['autumn'] = lambda fm: std_frames(lambda **k: blackwing(fm, **k), dict(by=6, head=.35, ruff=.8, lean=-.05), dict(head=.6, reach=1.0, jaw=.9, lean=-.18, by=3, glow=1), dict(head=-.1, jaw=.6, hurt=True, lean=.2, ruff=.6), dict(by=8, head=.45, ruff=1, jaw=.3, glow=1), dict(head=.3, reach=.4), dict(ruff=1, by=3, head=.3), dict(head=.8, jaw=1, by=4), dict(ruff=1, by=3), dict(head=.6, by=4), dict(by=1, head=.06, ruff=.2))
def _blackwing():
    A = {}; F = lambda **k: dict(F_, **k); B = lambda **k: dict(B_, **k); UPW, MID, LOW = (2.05, 1.75), (2.75, 3.0), (-2.35, -2.0)
    A['mantle'] = dict(s=[dict(by=4, head=.25, ruff=.5), dict(by=7, head=.4, ruff=.9, wing=(2.6, 2.7), jaw=.3, lean=-.05), dict(by=9, head=.45, ruff=1.1, wing=(2.3, 2.2), jaw=.5, lean=-.08, glow=1, bx=-3)], f=[F(by=3, ruff=.6), F(by=6, ruff=1, wing=(.7, .5), jaw=.4, head=.3, glow=1)], b=[B(by=3, ruff=.6), B(by=6, ruff=1, wing=(.7, .5), head=.2)])
    A['peck'] = dict(s=[dict(head=.3, jaw=.9, reach=.6, wing=(2.4, 2.3), glow=1), dict(head=1.0, jaw=.5, reach=1.4, wing=(2.7, 3.0), lean=-.25, by=5, bx=5, glow=1), dict(head=1.05, jaw=.05, reach=1.3, wing=(2.8, 3.1), lean=-.25, by=5, bx=5)], f=[F(head=.3, jaw=.9, wing=(.6, .4)), F(head=1.2, jaw=.6, wing=(.2, -.2), by=4), F(head=1.25, by=4, wing=(.1, -.4))], b=[B(wing=(.6, .4)), B(head=1, by=4, wing=(.2, -.2))], t=[.05, .08, .13])
    A['lift'] = dict(s=[dict(by=9, head=.3, ruff=.6, wing=(2.7, 2.9)), dict(by=5, head=.15, ruff=.8, wing=(2.2, 2.0), glow=1, leaves=1), dict(by=-4, head=.0, ruff=.8, wing=(1.75, 1.45), lean=.12, glow=1, jaw=.4, leaves=2), dict(by=-10, wing=(1.55, 1.25), lean=.2, glow=1.1, jaw=.7, tuck=.7, leaves=3, bx=-4)], f=[F(by=6, wing=(.4, .1)), F(wing=(.9, .8), glow=1, leaves=1), F(by=-9, wing=(1.25, 1.35), glow=1.1, jaw=.7, tuck=.6, fan=.6)], b=[B(by=6, wing=(.4, .1)), B(by=-9, wing=(1.25, 1.35), tuck=.6, fan=.6)])
    fl = lambda k: 1.6 * math.sin(k * 6.283)
    A['swoop'] = dict(s=[dict(by=-14 + 2 * math.sin(k * 1.571), lean=-.42, wing=((2.5, 2.7), (2.75, 3.05), (2.95, 3.35), (2.72, 3.0))[k], tuck=1.3, head=.1, reach=1.0, jaw=.6, glow=1.2, fan=.3) for k in range(4)], f=[F(by=-6, wing=((.5, .3), (.25, -.05), (0.0, -.35), (.25, 0))[k], tuck=1, head=.6, jaw=.7, glow=1.2) for k in range(4)], b=[B(by=-6, wing=((.5, .3), (.25, -.05), (0.0, -.35), (.25, 0))[k], tuck=1, head=.2, fan=.5) for k in range(4)], loop=13)
    A['open'] = dict(s=[dict(by=4, wing=(2.7, 2.9), ruff=.5), dict(by=0, wing=(2.2, 2.0), ruff=.9, glow=1, lean=.08), dict(by=-3, wing=(1.8, 1.5), ruff=1.1, glow=1.1, lean=.16, jaw=.4)], f=[F(by=3, wing=(.3, .0), ruff=.5), F(wing=(.8, .7), ruff=1, glow=1), F(by=-3, wing=(1.2, 1.25), ruff=1.1, glow=1.1, jaw=.4)], b=[B(by=3, wing=(.3, .0)), B(by=-3, wing=(1.2, 1.25), fan=.4)])
    beat = [(1.8, 1.5), (2.3, 2.1), (-2.75, -2.9), (-2.3, -2.2), (-2.8, -3.28), (2.4, 2.4)]; fb = [(1.2, 1.25), (.6, .5), (-.1, -.4), (-.6, -.9), (-.1, -.2), (.6, .8)]
    A['flurry'] = dict(s=[dict(by=(-4, -3, 0, 2, 1, -2)[i], wing=beat[i], ruff=1, jaw=.6, glow=1.1, lean=.10, leaves=i + 1) for i in range(6)], f=[F(by=(-4, -3, 0, 2, 1, -2)[i], wing=fb[i], ruff=1, jaw=.6, glow=1.1, leaves=i + 1) for i in range(6)], b=[B(by=(-4, -3, 0, 2, 1, -2)[i], wing=fb[i], fan=.4) for i in range(6)], loop=16)
    A['caw'] = dict(s=[dict(head=.35, by=3), dict(head=-.25, jaw=.9, lean=.16, ruff=.8, wing=(2.6, 2.7), glow=1), dict(head=.0, jaw=.3, lean=.08, ruff=.6, wing=(2.7, 2.9)), dict(head=-.3, jaw=1.1, lean=.18, ruff=1, wing=(2.45, 2.45), glow=1.1), dict(head=.0, jaw=.3, lean=.08, ruff=.7, wing=(2.6, 2.8)), dict(head=-.35, jaw=1.2, lean=.2, ruff=1.1, wing=(2.3, 2.2), glow=1.2)], f=[F(head=.3), F(head=-.3, jaw=1, ruff=.8, wing=(.5, .3)), F(jaw=.3, wing=(.3, .1)), F(head=-.35, jaw=1.2, ruff=1.1, wing=(.8, .7), glow=1.2)], b=[B(head=.3), B(head=-.3, wing=(.8, .7))])
    A['crow'] = dict(s=[dict(head=-.35, jaw=1.2, lean=.2, ruff=1.1, wing=(2.3, 2.2), glow=1.2), dict(head=.0, jaw=.4, lean=.1, ruff=.8, wing=(2.6, 2.7), glow=1)], f=[F(head=-.35, jaw=1.2, ruff=1.1, wing=(.8, .7), glow=1.2), F(jaw=.3, wing=(.4, .2))], b=[B(head=-.3, wing=(.8, .7)), B(wing=(.4, .2))], loop=5)
    A['hop'] = dict(s=[dict(by=9, wing=(2.7, 2.9), head=.3), dict(by=-6, wing=(1.7, 1.4), lean=.15, tuck=.8, leaves=2), dict(by=-8, wing=(-2.6, -2.7), tuck=1, lean=.05), dict(by=-6, wing=(2.0, 1.8), tuck=.4, lean=.12, jaw=.4)], f=[F(by=8, wing=(.3, 0)), F(by=-6, wing=(1.2, 1.25), tuck=.8), F(by=-6, wing=(.5, .4), tuck=.5)], b=[B(by=8, wing=(.3, 0)), B(by=-6, wing=(1.2, 1.25), tuck=.8, fan=.4), B(by=-6, wing=(.5, .4), tuck=.5)])
    A['bound'] = dict(s=[dict(by=11, wing=(2.5, 2.5), head=.4, dust=2, ruff=.6), dict(by=7, wing=(2.8, 3.0), head=.25), dict(by=2, ruff=.3)], f=[F(by=10, wing=(.4, .1), head=.4, dust=2), F(by=3)], t=[.09, .10, .10])
    A['wake'] = dict(s=[dict(by=13, head=.75, dead=True, ruff=.3, feet={0: (54, 139), 1: (66, 139)}), dict(by=13, head=.7, glow=.4, ruff=.3, hurt=True), dict(by=8, head=.3, glow=.9, ruff=.6), dict(by=2, head=.0, glow=1, ruff=.8, wing=(2.7, 2.9)), dict(by=-1, head=-.1, glow=1.1, wing=(2.2, 2.0), ruff=1, leaves=1), dict(head=-.35, jaw=1.2, lean=.2, ruff=1.1, wing=(1.7, 1.4), glow=1.2, by=-3, leaves=2), dict(head=.0, jaw=.4, lean=.1, ruff=.8, wing=(1.9, 1.7), glow=1, by=-2, leaves=3), dict(head=-.35, jaw=1.2, lean=.2, ruff=1.1, wing=(1.7, 1.4), glow=1.2, by=-3, leaves=4), dict(by=2, head=.2, ruff=.6, wing=(2.7, 2.9))])
    A['daze'] = dict(s=[dict(by=11 + i % 2, head=(.75, .8, .7, .78)[i], hurt=True, glow=.1, jaw=.4, wing=(-2.75, -2.55) if i % 2 else (-2.7, -2.5), lean=(-.05, -.02, .02, -.01)[i]) for i in range(4)], loop=4)
    A['spent'] = dict(s=[dict(by=5, head=.45, jaw=.45, glow=.3, wing=(-2.8, -2.8)), dict(by=7, head=.52, jaw=.8, glow=.25, wing=(-2.75, -2.7)), dict(by=6, head=.48, jaw=.6, glow=.3, wing=(-2.8, -2.75))], f=[F(by=5, head=.5, jaw=.5, glow=.3, hurt=True, wing=(-.5, -.8)), F(by=7, head=.6, jaw=.9, glow=.3, hurt=True, wing=(-.55, -.9))], loop=4)
    A['fall'] = dict(s=[dict(by=-8, lean=.45, wing=(1.4, 1.1), head=-.3, jaw=1.2, hurt=True, tuck=.8, leaves=2), dict(by=2, lean=.7, wing=(2.2, 1.9), head=-.2, jaw=.8, hurt=True, tuck=.7, leaves=4), dict(by=20, lean=.25, wing=(-2.9, -3.18), head=.4, jaw=.5, hurt=True, tuck=.5, dust=2), dict(by=33, lean=-.10, wing=(3.0, 2.85), far_wing=(2.9, 2.6), head=1.05, jaw=.4, hurt=True, dead=True, tuck=.35, reach=.8, dust=4), dict(by=34, lean=-.12, wing=(3.05, 2.95), far_wing=(2.95, 2.7), head=1.1, jaw=.3, hurt=True, dead=True, tuck=.35, reach=.8)], t=[.18, .15, .14, .2, 9.])
    return A, {'*': dict(w='mantle', h='peck', r='swoop', s='wake', l='crow'), 'dive': dict(w='lift', r='swoop'), 'quills': dict(w='open', h='flurry'), 'murder': dict(w='caw', l='crow'), 'gust': dict(w='open', h='flurry', l='flurry'), 'rouse': dict(w='caw', h='flurry')}
ACTS['autumn'] = _blackwing


# ================================================================== Kingclaw
FM['coast'] = dict(shell=R(['ink:0', 'cloth_red:0', 'cloth_red:1', 'petal_red:1', 'petal_red:2', 'petal_red:3']), under=R(['ink:1', 'cloth_red:0', 'sand:2', 'sand:3', 'sand:4']), blue=R(['ink:0', 'cloth_navy:0', 'cloth_navy:1', 'cloth_navy:2', 'cloth_navy:3']), coral=R(['ink:1', 'gold:1', 'gold:2', 'gold:3', 'gold:4', 'gold:5']), barn=R(['ink:1', 'slate:2', 'salt:1', 'salt:2', 'salt:4']), iron=R(['ink:0', 'coal:2', 'coal:3', 'rust:2', 'rust:3']), weed=R(['ink:0', 'leaf_teal:0', 'leaf_teal:1', 'leaf_teal:2', 'leaf_teal:3']),
    white=R(['ink:1', 'salt:1', 'salt:2', 'salt:4', 'petal_white:4']), foam=R(['water_teal:1', 'water_teal:3', 'foam:0', 'foam:1', 'foam:2']), dust=R(['ink:1', 'sand:1', 'sand:2', 'sand:3', 'sand:4']))


def pincer(C, fm, at, a, op, k, far=False, big=True):
    """A claw, pointing along a: op is how wide it stands open."""
    SH, UN, WH = fm['shell'], fm['under'], fm['white']; Q = lambda o: add(at, rot((o[0] * k, o[1] * k), a)); st = [1, 2, 3] if far else [2, 3, 4, 5]
    J = lambda o: Q(add((8, -7), rot((o[0] - 8, o[1] + 7), op * .8))); up = C.blob([J(q) for q in ((4, -13), (14, -18), (28, -14), (38, -3), (30, -7), (20, -7), (8, -4))], 2); C.paint(up, SH, steps=st, mix=.45)
    for x, y in ((14, -6.6), (20, -7), (26, -7)): C.paint(C.ell(*J((x, y + 1.4)), 2.2 * k, 1.8 * k), WH, steps=[2, 3], mix=0)
    pm = C.blob([Q(q) for q in ((-15, -5), (-9, -14), (4, -16), (12, -8), (22, -2), (36, 2), (39, 0), (32, 11), (14, 15), (-4, 14), (-14, 7))], 2); C.paint(pm, SH, steps=st, mix=.5, pw=1.1); C.paint(pm & C.blob([Q(q) for q in ((-12, 9), (8, 9), (30, 6), (36, 2), (30, 13), (8, 18), (-12, 16))], 2), UN, steps=[2, 3, 4], mix=.35, edge=False)
    for x, y in ((15, -4.6), (21, -1.8), (27, .2)): C.paint(C.ell(*Q((x, y)), 2.2 * k, 1.9 * k), WH, steps=[2, 3], mix=0)
    if big: [C.paint(C.ell(*Q((x, y)), r * k, r * .8 * k), SH, steps=[4, 5], mix=0, line=1) for x, y, r in ((-6, -8, 2.2), (0, -11, 1.8), (2, -3, 2.0), (-8, 0, 1.8))]
def crab(fm, view='side', big=None, bo=.25, ba=None, small=None, so=.2, sa=None, look=0.0, shut=False, glow=.5, hurt=False, froth=0.0, dust=0, dead=False, roll=0.0, scut=None, flat_=0.0, **p):
    """Kingclaw: a crab the size of a boat, with an anchor somebody lost to it, and a crown of coral it grew itself. big, small: where its claws are, from the
    middle of its shell; ba, sa: which way they point; bo, so: how open."""
    C = Canvas(S); SH, UN, BL, CO, BA, IR, WE, WH = (fm[k] for k in ('shell', 'under', 'blue', 'coral', 'barn', 'iron', 'weed', 'white')); back = view == 'back'; gait = p.get('gait'); by, bx = p.get('by', 0.0), p.get('bx', 0.0); ph = scut if scut is not None else gait; wv = 6.283 * (ph or 0)
    if gait is not None: by += 1.5 * math.cos(wv * 2); roll += .035 * math.sin(wv)
    if scut is not None: by += 5 + 1.8 * math.cos(wv * 2); roll += .05 * math.sin(wv)
    X0 = 81 if back else 63; cx, cy = X0 + bx, 98 + by; M = lambda o: add((cx, cy), rot(o, roll)); sg_b = -1 if back else 1; C.body_light(C.ell(cx, cy, 36, 24), flat=.2, top=.3)
    # eight legs, three of them each side to be seen
    for sg in (-1, 1):
        for k in range(4):
            r0 = M((sg * (20 + k * 2.4), 8 - k * 3.2)); x, y = X0 + bx * .6 + sg * (32 + k * 9.4), G - 2 - k * 1.2; far = k > 1
            if ph is not None: d, h = step(ph + (k * .5 + (.5 if sg > 0 else 0)) % 1.0, 7 if scut is None else 12, .6 if scut is None else .5, 8 if scut is None else 12); x += d; y -= h
            if dead: x, y = X0 + bx + sg * (26 + k * 8), cy + 2 + k * 5
            kn = (lerp(r0, (x, y), .5)[0] + sg * 3, min(r0[1], y) - 15 + k * 2.5 + by * -.35 if not dead else r0[1] - 8); md = lerp(kn, (x, y), .5); C.paint(C.limb([r0, kn], [5.4 - k * .5, 5.0 - k * .5]) & (C.yy < G), SH, steps=[1, 2, 3] if far else [2, 3, 4], mix=.35); C.paint(C.limb([kn, md], [4.6 - k * .4, 3.8 - k * .4]) & (C.yy < G), SH, steps=[1, 2, 3] if far else [2, 3, 4], mix=.35); blade(C, BL, md, (x, y + 1), 3.6 - k * .3, far=far); C.paint(C.ell(*kn, 4.6 - k * .4, 4.2 - k * .4), SH, steps=[2, 3, 4], mix=.3)
    def arm(which):
        b_ = which == 'big'; sg = sg_b if b_ else -sg_b; at = (big or (37, -35)) if b_ else (small or (-36, -8)); at = add((cx, cy), rot((abs(at[0]) * sg if (b_ and at[0] > 0) or (not b_ and at[0] < 0) else -abs(at[0]) * sg, at[1]), roll * .6)); s0 = M((sg * 27, -4)); a = (ba if ba is not None else 1.12) if b_ else (sa if sa is not None else 2.0)
        if back: a = math.pi - a
        el = ik(s0, at, 21 if b_ else 14, 21 if b_ else 14, (1 if sg > 0 else -1) * (1 if at[1] > s0[1] - 30 else 1)); C.paint(C.limb([s0, el], [8 if b_ else 6, 7 if b_ else 5]), SH, steps=[1, 2, 3, 4], mix=.4); C.paint(C.limb([el, at], [7.4 if b_ else 5, 9 if b_ else 6]), SH, steps=[1, 2, 3, 4], mix=.4); C.paint(C.ell(*el, 7.6 if b_ else 5.4, 7 if b_ else 5), SH, steps=[2, 3, 4], mix=.3)
        f = 1 if math.cos(a) >= 0 else -1; k = 1.14 if b_ else .66; q = add(at, (math.cos(a) * 12 * k, -math.sin(a) * 12 * k))
        if f > 0: pincer(C, fm, q, a, bo if b_ else so, k, False, b_)
        else: mirror(C, lambda c2: pincer(c2, fm, (-q[0], q[1]), math.pi - a, bo if b_ else so, k, False, b_))
    if back: arm('big'); arm('small')
    # the shell: broad, ridged, crusted
    sh = C.blob([M(q) for q in ((-38, -2), (-34, -15), (-18, -25), (0, -28), (18, -25), (34, -15), (38, -2), (33, 9), (0, 14), (-33, 9))], 3); C.paint(sh, SH, steps=[1, 2, 3, 4, 5], mix=.55, pw=1.1)
    U = (C.xx - cx) * math.cos(roll) - (C.yy - cy) * math.sin(roll); V = (C.xx - cx) * math.sin(roll) + (C.yy - cy) * math.cos(roll)
    for r in (.52, .80): C.set(sh & (np.abs(np.sqrt((U / 38) ** 2 + ((V + 6) / 22) ** 2) - r) < .022) & (V < 2), 1, SH)
    for x, y, r in ((-14, -14, 3.4), (3, -18, 3.0), (16, -11, 3.6), (-2, -8, 2.6), (-24, -7, 2.6), (26, -4, 2.4)): C.paint(C.ell(*M((x, y)), r, r * .8) & sh, SH, steps=[4, 5], mix=0, line=1)
    for i in range(6): x = -34 + i * 13.6; blade(C, SH, M((x, 6)), M((x * 1.10, 12 + (i % 2))), 2.6) if back else None
    for x, y, r in ((-28, -13, 4), (-22, -18, 3.2), (-32, -5, 3), (22, -19, 3.4), (30, -11, 3)): q = M((x, y)); m = C.ell(*q, r, r * .9); C.paint(m, BA, steps=[2, 3, 4], mix=.4); C.flat(C.ell(q[0], q[1] - .6, r * .42, r * .34), INK, 0); [C.set(C.cap(q, add(q, (math.cos(j) * r, math.sin(j) * r)), .4) & m & ~C.ell(q[0], q[1] - .6, r * .5, r * .4), 1, BA) for j in (0, 1.05, 2.1, 3.1, 4.2, 5.2)]
    for i, (x, l_) in enumerate(((-30, 13), (-12, 9), (12, 11), (31, 14))): q = M((x, 7)); C.paint(C.limb([q, add(q, (math.sin(wv + i) * 2, l_ * .5)), add(q, (math.sin(wv + i - .8) * 3.4, l_))], [2.6, 2.0, .7]), WE, steps=[1, 2, 3], mix=.2)
    # the crown
    for i, (x, h, t) in enumerate(((-14, 15, -4), (-7, 21, -2), (0, 25, 0), (7, 21, 2), (14, 15, 4))):
        q = M((x, -24 + abs(x) * .14)); e = add(q, rot((t, -h), roll)); C.paint(C.limb([q, lerp(q, e, .55), e], [3.4, 2.6, 1.9]), CO, steps=[2, 3, 4], mix=.3); C.paint(C.ell(*e, 2.7, 2.5), CO, steps=[3, 4, 5], mix=.2); s_ = -1 if x < 0 else 1; b2 = lerp(q, e, .55); C.paint(C.limb([b2, add(b2, (s_ * 4.5, -5))], [2.0, 1.4]), CO, steps=[2, 3, 4], mix=.2)
    C.paint(C.limb([M((-17, -20)), M((0, -26)), M((17, -20))], [2.8] * 3), CO, steps=[2, 3, 4], mix=.3)
    # the anchor on its back, and the end of its chain
    if back or view == 'front' or True:
        q = M((-25 if not back else 20, -24)); aa = .5 if not back else -.5; A_ = lambda o: add(q, rot(o, aa + roll)); 
        C.paint(C.cap(A_((0, 12)), A_((0, -14)), 1.7), IR, steps=[1, 2, 3, 4], mix=0); C.paint(C.cap(A_((-6, -9)), A_((6, -9)), 1.4), IR, steps=[1, 2, 3], mix=0); C.paint(C.ell(*A_((0, -17)), 3.2, 3.2) & ~C.ell(*A_((0, -17)), 1.4, 1.4), IR, steps=[2, 3, 4], mix=0); C.paint(C.limb([A_((-10, 4)), A_((-6, 10)), A_((0, 12)), A_((6, 10)), A_((10, 4))], [1.6, 2, 2.2, 2, 1.6]) & ~sh, IR, steps=[1, 2, 3], mix=0)
    if not back:
        face = C.blob([M(q) for q in ((-27, 5), (-16, 0), (0, -1), (16, 0), (27, 5), (20, 15), (0, 18), (-20, 15))], 2); C.paint(face, UN, steps=[1, 2, 3, 4], mix=.45); [C.set(C.cap(M((x, 3)), M((x * .85, 15)), .5) & face, 1, UN) for x in (-15, 15)]
        w = 1 + froth * 3; C.flat(C.blob([M(q) for q in ((-8, 7), (0, 5.4), (8, 7), (6, 9 + w), (0, 10 + w), (-6, 9 + w))], 1), INK, 0)
        for sg in (-1, 1): C.paint(C.limb([M((sg * 9, 4)), M((sg * 7, 9 + froth * 2)), M((sg * 2.4, 11.5 + froth * 3))], [2.8, 2.5, 1.4]), SH, steps=[2, 3, 4], mix=.3)
        if froth: 
            rng = np.random.RandomState(int(froth * 10) + int(wv * 3)); [C.paint(C.ell(*M(((rng.rand() - .5) * (18 + froth * 12), 11 + rng.rand() * (3 + froth * 9))), 1.6 + rng.rand() * 2.2 * froth, 1.5 + rng.rand() * 2.0 * froth) & (C.yy < G), fm['foam'], steps=[2, 3, 4], mix=.2) for _ in range(int(5 + froth * 9))]
        for sg in (-1, 1):                                            # its eyes on their stalks
            b0 = M((sg * 9, -1)); e = add(b0, (sg * (3 + look * sg * 1.5), -15 + (8 if hurt or shut else 0))); C.paint(C.limb([b0, e], [2.6, 2.2]), SH, steps=[2, 3, 4], mix=.3); C.paint(C.ell(e[0], e[1] - 2, 5.0, 4.6), WH, steps=[2, 3, 4], mix=.3)
            if dead: [C.flat(C.cap((e[0] - 2.4, e[1] - 2 + z * 2.4), (e[0] + 2.4, e[1] - 2 - z * 2.4), .6), INK, 0) for z in (-1, 1)]
            else: C.flat(C.ell(e[0] + look * 1.8, e[1] - 1.8, 2.2, 2.6 if not hurt else 1.0), INK, 0); C.flat(C.ell(e[0] + look * 1.8 - .7, e[1] - 2.8, .8, .8), WH, 4); C.paint(C.on(C.ell(e[0], e[1] - 6 + glow * 1.6, 5.4, 3.0, sg * .35), WH), SH, steps=[2, 3], mix=0)
        arm('small'); arm('big')
    if dust: dust_(C, fm['dust'], cx, 40, dust, 8)
    C.op &= C.yy < G; top_light(C, [SH])
    return C.image()
def mirror(C, fn):
    """Paints with left and right the other way about."""
    xx = C.xx; C.xx = -C.xx; P0, L0 = C.poly, C.limb
    C.poly = lambda pts: P0([(-x, y) for x, y in pts])
    try: fn(C)
    finally: C.xx = xx; C.poly = P0; C.limb = L0
DRAW['coast'] = crab
FRAMES['coast'] = lambda fm: [crab(fm, **k) for k in (dict(), dict(by=1.2, bo=.32, froth=.15), *[dict(gait=i / 8.0) for i in (0, 2, 4, 6)], dict(big=(30, -40), ba=1.7, bo=.7, by=3), dict(big=(29, 4), ba=-.55, bo=.1, by=4, roll=-.06, look=1, bx=-8), dict(hurt=True, roll=.10, big=(36, -32), ba=1.3, bo=.9, so=.8), dict(big=(26, -42), ba=2.0, bo=.9, by=4, roll=.05), dict(big=(32, -20), ba=.9, by=2, bx=-3), dict(view='front', gait=0), dict(view='front', gait=.5), dict(view='back', gait=0), dict(view='back', gait=.5), *[dict(gait=i / 8.0) for i in (1, 3, 5, 7)], dict(view='front', gait=.25), dict(view='back', gait=.25), dict(view='front', big=(26, -42), ba=2.0, bo=.9, by=3), dict(view='front', big=(20, 4), ba=-1.1, bo=.15, by=4), dict(view='back', big=(26, -42), ba=1.8, bo=.9), dict(view='back', big=(34, -30), ba=1.3, bo=.1, by=3))]
def _crab():
    A = {}
    A['draw_claw'] = dict(s=[dict(big=(40, -38), ba=1.2, bo=.5, by=2), dict(big=(26, -50), ba=1.9, bo=.8, by=4, roll=.05), dict(big=(16, -54), ba=2.3, bo=1.0, by=6, roll=.08, look=1), dict(big=(13, -55), ba=2.45, bo=1.05, by=6, roll=.09, look=1)], f=[dict(F_, big=(30, -48), ba=1.6, bo=.7, by=3), dict(F_, big=(16, -56), ba=1.75, bo=1.05, by=6)], b=[dict(B_, big=(30, -48), ba=1.6, bo=.7), dict(B_, big=(16, -56), ba=1.75, bo=1.05, by=4)])
    A['smash'] = dict(s=[dict(big=(50, -26), ba=.6, bo=.6, roll=-.03, by=2, look=1), dict(big=(58, 14), ba=-.45, bo=.0, roll=-.12, by=6, dust=2, look=1, bx=2), dict(big=(58, 17), ba=-.5, bo=.0, roll=-.12, by=7, look=1, bx=2, dust=4), dict(big=(58, 16), ba=-.5, bo=.12, roll=-.10, by=6, look=1, bx=2)], f=[dict(F_, big=(34, -20), ba=.2, bo=.6), dict(F_, big=(20, 18), ba=-1.35, bo=0, by=6, dust=2), dict(F_, big=(20, 20), ba=-1.4, bo=0, by=7, dust=4)], b=[dict(B_, big=(34, -40), ba=1.4, bo=.6), dict(B_, big=(24, -44), ba=1.6, bo=0, by=5, dust=2)], t=[.04, .10, .14, .5])
    A['spread'] = dict(s=[dict(big=(46, -30), ba=.8, bo=.7, small=(-40, -18), so=.8, by=2), dict(big=(54, -24), ba=.7, bo=1.1, small=(-44, -26), so=1.2, by=4, look=1), dict(big=(56, -28), ba=.85, bo=1.2, small=(-45, -32), so=1.3, by=5, look=1)], f=[dict(F_, big=(48, -28), ba=.9, bo=.8, small=(-42, -20), so=.9), dict(F_, big=(52, -34), ba=1.1, bo=1.2, small=(-45, -32), so=1.3, by=3)], b=[dict(B_, bo=1.0, so=1.1)])
    A['snip'] = dict(s=[dict(big=(50, -12), ba=.1, bo=.6, small=(-34, 0), sa=2.6, so=.6, by=3), dict(big=(42, 6), ba=-.3, bo=.0, small=(-26, 8), sa=-2.4, so=.0, by=5, look=1), dict(big=(43, 4), ba=-.25, bo=.05, small=(-27, 7), sa=-2.5, so=.05, by=5, look=1)], f=[dict(F_, big=(40, -8), ba=.0, bo=.6, small=(-34, 0)), dict(F_, big=(24, 10), ba=-2.6, bo=.0, small=(-22, 12), sa=-.6, so=0, by=5), dict(F_, big=(25, 9), ba=-2.6, bo=.05, small=(-23, 11), sa=-.6, so=.05, by=5)], b=[dict(B_, bo=.4), dict(B_, bo=0, so=0, by=4)], t=[.04, .08, .12])
    A['froth'] = dict(s=[dict(froth=.3, by=2), dict(froth=.6, by=4, bo=.4), dict(froth=.9, by=5, bo=.5, so=.5)], f=[dict(F_, froth=.3, by=2), dict(F_, froth=.9, by=5)], b=[dict(B_, by=2), dict(B_, by=5)])
    A['bubble'] = dict(s=[dict(froth=1.0, by=0, bo=.6, so=.6, look=1), dict(froth=1.3, by=-1, bo=.7, so=.7, look=1), dict(froth=.7, by=2, look=1)], f=[dict(F_, froth=1.1, by=0), dict(F_, froth=1.4, by=-1)], b=[dict(B_, by=0), dict(B_, by=-1)], t=[.08, .12, .12])
    A['brace'] = dict(s=[dict(by=4, big=(40, -20), ba=1.2, small=(-30, -4)), dict(by=9, big=(34, -14), ba=1.5, small=(-26, 0), sa=1.7, look=1), dict(by=10, big=(33, -13), ba=1.55, small=(-25, 1), sa=1.65, look=1, roll=.05)], f=[dict(F_, by=5), dict(F_, by=10, big=(34, -14), ba=1.5)], b=[dict(B_, by=5), dict(B_, by=10)])
    A['run'] = dict(s=seq(8, lambda k: dict(scut=k, big=(36, -20), ba=1.35, bo=.5, small=(-28, -6), sa=1.8, look=1)), f=seq(6, lambda k: dict(F_, scut=k, big=(36, -20), ba=1.35)), b=seq(6, lambda k: dict(B_, scut=k)), loop=18)
    A['dig'] = dict(s=[dict(by=8, roll=.06, dust=2, big=(40, -24)), dict(by=13, roll=-.06, dust=3, big=(38, -28)), dict(by=17, roll=.06, dust=4, big=(36, -32)), dict(by=20, roll=-.04, dust=5, big=(34, -36))], f=[dict(F_, by=10, dust=2), dict(F_, by=18, dust=4)])
    A['hop'] = dict(s=[dict(by=10), dict(by=-2, big=(46, -40), small=(-42, -24)), dict(by=-4, big=(42, -48), small=(-42, -32), bo=.8), dict(by=-2, big=(48, -34), small=(-42, -20))], f=[dict(F_, by=10), dict(F_, by=-3, big=(42, -44)), dict(F_, by=-2)])
    A['bound'] = dict(s=[dict(by=13, big=(48, -10), ba=.5, small=(-40, 4), dust=2), dict(by=8, big=(47, -20)), dict(by=3)], f=[dict(F_, by=12, dust=2), dict(F_, by=4)], t=[.10, .10, .12])
    A['wake'] = dict(s=[dict(by=22, shut=True, big=(30, -6), ba=1.6, bo=0, small=(-26, 2), so=0, hurt=True), dict(by=22, shut=True, big=(30, -6), ba=1.6, bo=0, small=(-26, 2), so=0, dust=2, hurt=True), dict(by=14, big=(34, -16), bo=.2, dust=3), dict(by=4, big=(42, -30), bo=.5), dict(by=-2, big=(50, -40), ba=1.1, bo=1.1, small=(-44, -32), so=1.2, froth=.5), dict(by=-1, big=(50, -38), ba=1.0, bo=.0, small=(-44, -30), so=.0, froth=.7), dict(by=-2, big=(51, -41), ba=1.1, bo=1.15, small=(-45, -33), so=1.25, froth=.6), dict(by=-1, big=(50, -38), ba=1.0, bo=.0, small=(-44, -30), so=.0, froth=.7), dict(by=1)])
    A['clack'] = dict(s=[dict(by=-2, big=(50, -40), ba=1.1, bo=1.1, small=(-44, -32), so=1.2, froth=.5), dict(by=-1, big=(50, -38), ba=1.0, bo=.0, small=(-44, -30), so=.0, froth=.7)], f=[dict(F_, by=-2, big=(48, -40), bo=1.1, so=1.2, small=(-44, -32)), dict(F_, by=-1, big=(48, -38), bo=0, so=0, small=(-44, -30))], loop=6)
    A['daze'] = dict(s=[dict(by=14 + i % 2, roll=(.12, .06, 0, .06)[i], hurt=True, big=(50, 6), ba=.2, bo=.4, small=(-40, 10), sa=2.8, look=(-1, 0, 1, 0)[i]) for i in range(4)], loop=4)
    A['spent'] = dict(s=[dict(by=7, big=(50, 2), ba=.2, bo=.3, small=(-38, 6), froth=.2), dict(by=9, big=(50, 5), ba=.15, bo=.45, small=(-38, 8), froth=.4), dict(by=8, big=(50, 3), ba=.18, bo=.35, small=(-38, 7), froth=.3)], f=[dict(F_, by=7, big=(44, 2), ba=.2, froth=.2), dict(F_, by=9, big=(44, 5), ba=.15, froth=.4)], loop=3)
    A['fall'] = dict(s=[dict(by=-6, big=(44, -48), ba=1.3, bo=1.2, small=(-42, -36), so=1.3, hurt=True, roll=.2, froth=1), dict(by=8, big=(50, -8), ba=.4, bo=.9, small=(-42, 0), hurt=True, roll=-.15, froth=.6), dict(by=20, big=(54, 2), ba=.1, bo=.6, small=(-42, 8), hurt=True, roll=.05, dust=2), dict(by=25, big=(56, 6), ba=.0, bo=.35, small=(-42, 10), sa=2.9, hurt=True, dead=True, roll=.03, dust=4), dict(by=26, big=(56, 7), ba=-.05, bo=.3, small=(-42, 10), sa=2.9, hurt=True, dead=True, roll=.03)], t=[.2, .15, .13, .2, 9.])
    return A, {'*': dict(w='spread', h='snip', r='run', s='wake', l='clack'), 'claw': dict(w='draw_claw', h='smash'), 'bubbles': dict(w='froth', h='bubble'), 'scuttle': dict(w='brace', r='run'), 'pinch': dict(w='spread', h='snip'), 'dig': dict(w='dig', h='snip'), 'rouse': dict(w='spread', h='clack')}
ACTS['coast'] = _crab


# ================================================================== the Great Gulper
FM['swamp'] = dict(skin=R(['ink:0', 'leaf_dark:0', 'moss_fungal:2', 'water_swamp:4', 'water_swamp:5', 'reed:2', 'reed:3']), belly=R(['ink:1', 'mud:3', 'mud:5', 'reed:3', 'reed:4']), wart=R(['ink:0', 'mud:2', 'mud:4', 'mud:6', 'fur_cream:3']), moss=R(['ink:0', 'leaf:0', 'leaf:1', 'leaf:2', 'leaf:4']), gum=R(['ink:0', 'berry:0', 'berry:1', 'berry:2', 'berry:3', 'berry:4']), wood=R(['ink:0', 'wood_dark:1', 'wood_dark:2', 'wood:2', 'wood:3']), eye_=R(['ink:0', 'gold:2', 'magic_gold:1', 'magic_gold:2', 'magic_gold:3', 'magic_gold:4']),
    lamp=R(['ember:0', 'fire:2', 'fire:3', 'fire:4', 'fire:5']), flower=R(['ink:0', 'petal_red:1', 'petal_red:3', 'petal_white:3', 'petal_white:4']), dust=R(['ink:0', 'mud:2', 'mud:3', 'mud:5', 'water_swamp:6']))


def gulper(fm, view='side', jaw=0.0, sac=0.0, tongue=0.0, ta=0.0, squash=0.0, tilt=0.0, ext=0.0, look=0.0, shut=False, hurt=False, dead=False, dust=0, gob=0.0, sway=0.0, feet=None, **p):
    """The Great Gulper: it swallowed the ferry, and the ferry did not all go down. squash: sat low; ext: its hind legs driven out; sac: its throat blown up;
    tongue: how far out its tongue is, ta: at what angle; gob: a mouthful about to come up."""
    C = Canvas(S); SK, BE, WA, MO, GU, WD, EY = (fm[k] for k in ('skin', 'belly', 'wart', 'moss', 'gum', 'wood', 'eye_')); gait = p.get('gait'); by, bx = p.get('by', 0.0), p.get('bx', 0.0); wv = 6.283 * (gait or 0)
    if view != 'side': return gulper_front(fm, C, view == 'back', jaw, sac, squash, look, shut, hurt, dust, gait, by, tongue, gob, sway)
    if gait is not None: by += 1.6 * math.cos(wv * 2 + .4); tilt += .035 * math.sin(wv * 2); sac += .12 + .12 * math.sin(wv * 2)
    k = 1 - squash * .22; c0 = (60 + bx, 104 + by + squash * 7); P = lambda o: add(c0, rot((o[0] * (1 + squash * .10), o[1] * k), tilt)); g = G - 2
    C.body_light(C.ell(*P((0, -12)), 42, 32), flat=.25, top=.35)
    f1 = [(84 + bx * .5, g, 0), (76 + bx * .5, g, 0), (30 + bx * .4, g, 0), (24 + bx * .4, g, 0)]                 # far fore, near fore, far hind, near hind
    if gait is not None:
        for i, ph in enumerate((.25, .75, 0.0, .5)): d, h = step(gait + ph, 9, .62, 8); f1[i] = (f1[i][0] + d, g - h, h / 8 * .5)
    for i, f in (feet or {}).items(): f1[i] = (f[0], f[1], f[2] if len(f) > 2 else 0.0)
    def web(ft, st, sz=1.0): 
        for dx, dy in ((11, 0), (9, -3), (6, 2)): e = add(ft[:2], rot((dx * sz, dy), -ft[2] * .9)); C.paint(C.limb([ft[:2], e], [3.2, 2.6]) & (C.yy < G), SK, steps=st, mix=.2); C.paint(C.ell(e[0], e[1], 2.6, 2.2) & (C.yy < G), SK, steps=st, mix=0)
    def fore(ft, st, top): el = ik(top, ft[:2], 15, 15, -1); C.paint(C.limb([top, el, ft[:2]], [8, 6.4, 4.6]) & (C.yy < G), SK, steps=st, mix=.4); web(ft, st)
    def hind(ft, st, top):
        kn = ik(top, add(ft[:2], (4 - ext * 10, -5)), 24, 22, 1); C.paint(C.limb([top, lerp(top, kn, .6), kn], [14, 13, 9]) & (C.yy < G), SK, steps=st, mix=.45); C.paint(C.limb([kn, add(ft[:2], (2, -4))], [8.4, 5.4]) & (C.yy < G), SK, steps=st, mix=.4); C.paint(C.limb([add(ft[:2], (-6, -1)), add(ft[:2], (8, 0))], [4.4, 3.4]) & (C.yy < G), SK, steps=st, mix=.3); web((ft[0] + 8, ft[1], ft[2]), st, 1.1)
    hind(f1[2], (1, 2), P((-16, 2))); fore(f1[0], (1, 2), P((24, 8)))
    # what stuck in its back: planks, a rail, and the lamp still lit
    dk = P((-12, -34)); W_ = lambda o: add(dk, rot(o, tilt + .22))
    for pts, st in ((((-20, 10), (-24, -6), (-15, -9), (-10, 8)), (2, 3)), (((-9, 9), (-12, -14), (-3, -16), (1, 8)), (2, 3, 4)), (((3, 8), (2, -8), (10, -9), (12, 8)), (1, 2, 3))): C.paint(C.poly([W_(q) for q in pts]), WD, steps=list(st), mix=.3, flat=.4)
    C.paint(C.cap(W_((-22, -2)), W_((13, -4)), 1.5), WD, steps=[3, 4], mix=0); po = [W_((5, 6)), W_((8, -30))]; C.paint(C.limb(po, [2.0, 1.7]), WD, steps=[1, 2, 3], mix=.2); C.paint(C.cap(po[1], W_((18, -29)), 1.2), WD, steps=[2, 3], mix=0); lt = add(W_((17, -28)), (0, 7 + math.sin(wv) * .5)); C.paint(C.poly([add(lt, q) for q in ((-3.4, -3), (3.4, -3), (4, 5), (-4, 5))]), WD, steps=[1, 2], mix=0); C.flat(C.ell(*add(lt, (0, 1)), 2.4, 2.8), fm['lamp'], 2 if not dead else 0, glow=not dead); C.flat(C.ell(*add(lt, (0, 1)), 1.1, 1.6), fm['lamp'], 4 if not dead else 0, glow=not dead)
    body = C.blob([P(q) for q in ((-38, 10), (-40, -8), (-28, -28), (-6, -38), (16, -38), (34, -28), (42, -10), (38, 10), (14, 20), (-18, 19))], 3); C.paint(body, SK, steps=[1, 2, 3, 4, 5], mix=.55, pw=1.1)
    be = body & C.blob([P(q) for q in ((-20, 12), (0, 6), (20, 2), (42, -6), (46, 14), (14, 26), (-20, 24))], 2); C.paint(be, BE, steps=[1, 2, 3, 4], mix=.45, edge=False)
    for x, y, r in ((-28, -14, 4), (-20, -24, 3.4), (-8, -29, 4.2), (-14, -12, 3.2), (4, -31, 3), (-32, 0, 3.4), (-2, -18, 2.8), (-22, -2, 2.8), (10, -22, 2.6)): m = C.ell(*P((x, y)), r, r * .85) & body; C.paint(m, WA, steps=[2, 3, 4], mix=.3, line=1)
    mo = body & (C.yy < P((0, -27))[1] + np.sin(C.xx * .35) * 2 + np.abs(C.xx - c0[0]) * .22 + (C.xx - c0[0]) * -math.tan(tilt)); C.paint(mo, MO, steps=[1, 2, 3, 4], mix=.5, edge=False)
    for x, y, l_ in ((-30, -18, 9), (-18, -26, 11), (2, -30, 8), (18, -30, 9)): q = P((x, y)); C.paint(C.limb([q, add(q, (math.sin(wv + x) * 1.2, l_ * .6)), add(q, (math.sin(wv + x - .7) * 2, l_))], [2.4, 1.7, .6]), MO, steps=[1, 2, 3], mix=.2)
    lp = P((-27, -23)); C.paint(C.ell(lp[0], lp[1] - 1, 8, 2.6, tilt), MO, steps=[2, 3, 4], mix=.3); [C.paint(C.tri(add(lp, (j * 2.2 - 1.6, -1)), add(lp, (j * 2.2 + 1.6, -1)), add(lp, (j * 3.2, -8 + abs(j) * 1.6))), fm['flower'], steps=[2, 3], mix=0) for j in (-1, 1, 0)]
    # the head is most of it: a mouth from here to there
    hg = P((8, -8)); up = -.10 + jaw * .34 + tilt * 0; H = lambda o: add(hg, rot((o[0], o[1] * (k if not jaw else 1)), tilt + up)); J = lambda o: add(hg, rot((o[0], o[1] * (k if not jaw else 1)), tilt - jaw * .52))
    if sac > 0: sc = C.blob([J(q) for q in ((4, 6), (30, 4), (38 + sac * 5, 14 + sac * 9), (22, 22 + sac * 17), (4, 18 + sac * 9))], 3) & (C.yy < G); C.paint(sc, BE, steps=[2, 3, 4], mix=.45, pw=1.1); C.set(C.ell(*J((26, 9 + sac * 5)), 3 + sac * 2, 1.4 + sac) & sc, 4, BE)
    low = C.blob([J(q) for q in ((-4, 2), (18, 5), (38, 1), (42, 6), (34, 14), (12, 17), (-4, 12))], 2) & (C.yy < G); C.paint(low, BE, steps=[1, 2, 3, 4], mix=.45); C.paint(low & C.limb([J((-4, 3)), J((18, 6)), J((40, 3))], [2.6, 2.4, 2.4]), SK, steps=[2, 3, 4], mix=.3, edge=False)
    if jaw > .05:
        C.flat(C.blob([hg, H((20, 1)), H((41, 2)), lerp(H((34, 2)), J((34, 3)), .5), J((39, 3)), J((18, 6)), J((0, 5))], 1), GU, 0); C.flat(C.blob([lerp(hg, H((14, 3)), .6), H((20, 3)), lerp(H((26, 3)), J((26, 5)), .5), J((18, 6)), J((4, 5))], 1), GU, 1)
        if not tongue: C.paint(C.limb([J((6, 4)), J((20, 3)), J((30, 0 - jaw * 2))], [4, 4, 3]), GU, steps=[2, 3, 4], mix=.3)
    top_ = C.blob([H(q) for q in ((-10, -4), (-4, -17), (10, -23), (28, -20), (40, -10), (43, -1), (38, 3), (18, 2), (-4, 3))], 2); C.paint(top_, SK, steps=[2, 3, 4, 5], mix=.5); C.set(C.limb([H((-6, 2)), H((18, 1)), H((40, 0))], [.6] * 3) & top_, 1, SK)
    for i in range(9): x = 2 + i * 4.4; tooth(C, H((x, 1.5)), H((x + .3, 5.0 + (i % 2) * 1.4)), 1.5); tooth(C, J((x - 1, 4.4)), J((x - .8, 1.2 - (i % 2))), 1.4) if jaw > .1 else None
    C.flat(C.ell(*H((36, -8)), 1.5, 1.1), GU, 0); [C.paint(C.ell(*H((x, y)), r, r * .85) & top_, WA, steps=[2, 3, 4], mix=.3, line=1) for x, y, r in ((22, -9, 2.4), (30, -13, 2.0), (4, -9, 2.6))]
    # its eyes, that go down when it swallows
    for far in (True, False):
        e = H((20 if far else 12, -20 + (7 if shut else 0))); C.paint(C.ell(*e, 8.6, 8), SK, steps=[1, 2, 3] if far else [2, 3, 4, 5], mix=.45)
        if dead: C.flat(C.cap(add(e, (-4, 1)), add(e, (6, 1)), .9), INK, 0); continue
        if shut or hurt: C.set(C.cap(add(e, (-3, 1)), add(e, (7, 1.6)), 1.0) & C.op, 0, SK); continue
        q = add(e, (2.4, .4)); C.flat(C.ell(*q, 5.6, 5.2), INK, 0); C.flat(C.ell(*q, 4.6, 4.3), EY, 2, glow=True); C.flat(C.ell(q[0] - .8, q[1] - 1.2, 3.0, 2.4), EY, 3, glow=True); C.flat(C.ell(q[0] + .8 + look, q[1] + .2, 3.0, 1.1), INK, 0); C.paint(C.on(C.ell(e[0] + 1, e[1] - 5.6, 7.4, 3.2, .1), EY), SK, steps=[3, 4], mix=0)
    if tongue:
        t0 = J((26, 1)); L = 24 + tongue * 50; u = (math.cos(ta), -math.sin(ta)); e = add(t0, (u[0] * L, u[1] * L)); md = add(lerp(t0, e, .5), (0, -3)); C.paint(C.limb([t0, md, e], [4.6, 3.4, 4.0]), GU, steps=[2, 3, 4], mix=.35); C.paint(C.ell(*e, 7, 6), GU, steps=[2, 3, 4, 5], mix=.4); C.flat(C.ell(e[0] - 2, e[1] - 2, 2, 1.4), GU, 5)
    if gob: C.paint(C.ell(*lerp(H((32, 3)), J((32, 4)), .5), 5 + gob * 4, 4.4 + gob * 4), fm['dust'], steps=[2, 3, 4], mix=.4)
    fore(f1[1], (2, 3, 4), P((14, 10))); hind(f1[3], (2, 3, 4, 5), P((-22, 4)))
    if dust: dust_(C, fm['dust'], 58 + bx, 36, dust, 8)
    C.op &= C.yy < G; top_light(C, [SK, MO])
    return C.image()


def gulper_front(fm, C, back, jaw, sac, squash, look, shut, hurt, dust, gait, by, tongue, gob, sway):
    SK, BE, WA, MO, GU, WD, EY = (fm[k] for k in ('skin', 'belly', 'wart', 'moss', 'gum', 'wood', 'eye_')); wv = 6.283 * (gait or 0); cx = 72 + sway * 4; fl = [0.0] * 2; hl = [0.0] * 2
    if gait is not None: by += 1.6 * math.cos(wv * 2 + .4); cx += 3 * math.sin(wv); fl = [step(gait + .5 * i, 9, .62, 9)[1] for i in (0, 1)]; hl = [step(gait + .5 * i + .25, 9, .62, 9)[1] for i in (0, 1)]
    by += squash * 6; O = lambda x, y: (cx + x * (1 + squash * .08), 128 + by + (y - 128) * (1 - squash * .16)); C.body_light(C.ell(cx, 92 + by, 40, 34), flat=.25, top=.35)
    def web(ft, st): [C.paint(C.limb([ft, add(ft, (dx, 2))], [3.4, 2.8]) & (C.yy < G), SK, steps=st, mix=.2) for dx in (-9, 0, 9)]
    for i, sg in enumerate((-1, 1)):                                  # hind legs, folded either side
        kn = O(sg * 47, 100); ft = (72 + sg * 47, G - 3 - hl[i]); C.paint(C.limb([O(sg * 26, 112), kn], [15, 11]), SK, steps=[1, 2, 3, 4], mix=.45); C.paint(C.limb([kn, ft], [9, 5.4]) & (C.yy < G), SK, steps=[1, 2, 3], mix=.4); web(ft, [1, 2, 3])
    def deck():
        dk = O(-4, 66); W_ = lambda o: add(dk, o)
        for pts, st in ((((-24, 10), (-27, -6), (-17, -9), (-13, 8)), (2, 3)), (((-11, 9), (-12, -13), (-2, -15), (0, 8)), (2, 3, 4)), (((3, 8), (3, -8), (12, -10), (14, 8)), (1, 2, 3))): C.paint(C.poly([W_(q) for q in pts]), WD, steps=list(st), mix=.3, flat=.4)
        C.paint(C.cap(W_((-25, -2)), W_((14, -4)), 1.5), WD, steps=[3, 4], mix=0); C.paint(C.limb([W_((8, 6)), W_((9, -28))], [2.0, 1.7]), WD, steps=[1, 2, 3], mix=.2); C.paint(C.cap(W_((9, -28)), W_((20, -28)), 1.2), WD, steps=[2, 3], mix=0); lt = W_((19, -20)); C.paint(C.poly([add(lt, q) for q in ((-3.4, -4), (3.4, -4), (4, 5), (-4, 5))]), WD, steps=[1, 2], mix=0); C.flat(C.ell(*lt, 2.4, 2.8), fm['lamp'], 2, glow=True); C.flat(C.ell(*lt, 1.1, 1.6), fm['lamp'], 4, glow=True)
    if not back: deck()
    body = C.blob([O(-34, 120), O(-41, 100), O(-36, 78), O(-18, 64), O(18, 64), O(36, 78), O(41, 100), O(34, 120), O(0, 129)], 3); C.paint(body, SK, steps=[1, 2, 3, 4, 5], mix=.55, pw=1.1)
    for x, y, r in ((-28, 84, 4), (-20, 74, 3.4), (24, 78, 4), (32, 92, 3.2), (-34, 98, 3), (10, 69, 3)) + (((-8, 88, 4), (12, 98, 3.4), (-18, 104, 3), (4, 112, 3.6)) if back else ()): C.paint(C.ell(*O(x, y), r, r * .85) & body, WA, steps=[2, 3, 4], mix=.3, line=1)
    mo = body & (C.yy < O(0, 74 if not back else 82)[1] + np.sin(C.xx * .35) * 2 + np.abs(C.xx - cx) * .2); C.paint(mo, MO, steps=[1, 2, 3, 4], mix=.5, edge=False)
    if back: deck(); lp = O(-20, 84); C.paint(C.ell(lp[0], lp[1], 9, 3.4), MO, steps=[2, 3, 4], mix=.3); [C.paint(C.tri(add(lp, (j * 2.2 - 1.6, -1)), add(lp, (j * 2.2 + 1.6, -1)), add(lp, (j * 3.2, -8 + abs(j) * 1.6))), fm['flower'], steps=[2, 3], mix=0) for j in (-1, 1, 0)]
    else:
        jy = jaw * 22; C.paint(body & C.blob([O(-30, 122), O(-26, 108), O(26, 108), O(30, 122), O(0, 134)], 2), BE, steps=[1, 2, 3, 4], mix=.45, edge=False)
        if sac: C.paint(C.ell(*O(0, 118 + sac * 5), 20 + sac * 9, 9 + sac * 10) & (C.yy < G), BE, steps=[2, 3, 4], mix=.45, pw=1.1)
        C.paint(C.blob([O(-36, 92), O(-20, 96), O(0, 97), O(20, 96), O(36, 92), O(31, 104 + jy * .7), O(0, 109 + jy), O(-31, 104 + jy * .7)], 2) & (C.yy < G), BE, steps=[1, 2, 3, 4], mix=.45)
        mth = C.blob([O(-34, 90), O(-18, 93), O(0, 94), O(18, 93), O(34, 90), O(29, 96 + jy * .7), O(0, 98 + jy), O(-29, 96 + jy * .7)], 2) & (C.yy < G); C.flat(mth, GU, 0); 
        if jaw > .1: C.flat(mth & C.ell(*O(0, 97 + jy * .55), 22, 1 + jy * .42), GU, 1); C.paint(mth & C.ell(*O(0, 99 + jy * .85), 13, 2 + jy * .28), GU, steps=[2, 3, 4], mix=.3, edge=False)
        up_ = C.blob([O(-37, 90), O(-34, 78), O(-18, 70), O(18, 70), O(34, 78), O(37, 90), O(18, 94), O(-18, 94)], 2); C.paint(up_, SK, steps=[2, 3, 4, 5], mix=.5)
        for i in range(11): x = -30 + i * 6; tooth(C, O(x, 92.5 - abs(x) * .05), O(x, 96.5 + (i % 2) * 1.4 - abs(x) * .05), 1.6); tooth(C, O(x * .9, 98 + jy * (1 - abs(x) * .010)), O(x * .9, 94.5 + jy * (1 - abs(x) * .010)), 1.5) if jaw > .1 else None
        for sg in (-1, 1):
            C.flat(C.ell(*O(sg * 5, 83), 1.4, 1.0), GU, 0); e = O(sg * 20, 68 + (7 if shut else 0)); C.paint(C.ell(*e, 9.4, 8.6), SK, steps=[2, 3, 4, 5], mix=.45)
            if shut or hurt: C.set(C.cap(add(e, (-6, 1.6)), add(e, (6, 1.6)), 1.0) & C.op, 0, SK); continue
            q = add(e, (0, .8)); C.flat(C.ell(*q, 6.0, 5.4), INK, 0); C.flat(C.ell(*q, 5.0, 4.5), EY, 2, glow=True); C.flat(C.ell(q[0] - .8, q[1] - 1.2, 3.2, 2.5), EY, 3, glow=True); C.flat(C.ell(q[0], q[1] + .4, 3.4, 1.2), INK, 0); C.paint(C.on(C.ell(e[0], e[1] - 5.4, 8, 3.2, -sg * .15), EY), SK, steps=[3, 4], mix=0)
        if tongue: C.paint(C.limb([O(0, 98 + jy * .6), O(sway, 112 + tongue * 10), O(sway * 2, 122 + tongue * 14)], [6, 6, 8]) & (C.yy < G), GU, steps=[2, 3, 4, 5], mix=.4)
        if gob: C.paint(C.ell(*O(0, 99 + jy * .4), 7 + gob * 4, 6 + gob * 4), fm['dust'], steps=[2, 3, 4], mix=.4)
    for i, sg in enumerate((-1, 1)): ft = (72 + sg * 27, G - 3 - fl[i]); C.paint(C.limb([O(sg * 25, 108), O(sg * 33, 120), ft], [8, 6.6, 4.6]) & (C.yy < G), SK, steps=[1, 2, 3, 4], mix=.4); web(ft, [2, 3, 4])
    if dust: dust_(C, fm['dust'], 72, 42, dust, 8)
    C.op &= C.yy < G; top_light(C, [SK, MO])
    return C.image()
DRAW['swamp'] = gulper
FRAMES['swamp'] = lambda fm: std_frames(lambda **k: gulper(fm, **k), dict(squash=.6, sac=.9, jaw=.1), dict(jaw=1.0, tilt=.06, bx=-6, squash=-.1), dict(shut=True, jaw=.3, tilt=.10, hurt=True, bx=-2), dict(squash=.8, sac=1.2), dict(jaw=.3, squash=.2), dict(sac=1.0, squash=.5), dict(jaw=1.0), dict(squash=.6), dict(squash=-.2), dict(squash=.12, sac=.35))
def _gulper():
    A = {}; F = lambda **k: dict(F_, **k); B = lambda **k: dict(B_, **k)
    A['swell'] = dict(s=[dict(squash=.3, sac=.5), dict(squash=.5, sac=.9, jaw=.1), dict(squash=.7, sac=1.3, look=1), dict(squash=.8, sac=1.5, look=1)], f=[F(squash=.3, sac=.5), F(squash=.6, sac=1.1), F(squash=.7, sac=1.5)], b=[B(squash=.3), B(squash=.7)])
    A['inhale'] = dict(s=[dict(jaw=1.15 + .08 * (i % 2), tilt=.03, squash=-.05 - .05 * (i % 2), look=1, bx=(-1, 0, 1, 0)[i]) for i in range(4)], f=[F(jaw=1.1 + .1 * (i % 2), squash=-.05 * (i % 2)) for i in range(4)], b=[B(squash=.1 * (i % 2)) for i in range(2)], loop=9)
    A['gulp'] = dict(s=[dict(jaw=.9, tilt=-.04, bx=5, squash=.1, look=1), dict(jaw=.0, shut=True, squash=.4, sac=.8, bx=4), dict(jaw=.0, shut=True, squash=.7, sac=1.2, bx=2), dict(squash=.4, sac=.7)], f=[F(jaw=.8), F(shut=True, squash=.4, sac=.9), F(shut=True, squash=.7, sac=1.3)], b=[B(squash=.2), B(squash=.6)], t=[.05, .10, .16, .12])
    A['aim'] = dict(s=[dict(squash=.3, look=1), dict(squash=.55, tilt=.04, look=1, jaw=.05, bx=-4), dict(squash=.7, tilt=.06, look=1, jaw=.1, bx=-7, sac=.3)], f=[F(squash=.3), F(squash=.7, sac=.3)], b=[B(squash=.3), B(squash=.7)])
    A['lick'] = dict(s=[dict(jaw=.5, bx=-3, look=1, squash=.1), dict(jaw=.75, bx=2, look=1, tilt=-.03), dict(jaw=.7, bx=1, look=1, tilt=-.03), dict(jaw=.5, bx=-2), dict(jaw=.1, squash=.2, bx=-2)], f=[F(jaw=.5), F(jaw=.8), F(jaw=.5)], b=[B(squash=-.1), B()], t=[.04, .12, .14, .08, .08])      # (the tongue itself: src/boss_reach.gd)
    A['cough'] = dict(s=[dict(squash=.4, sac=.6), dict(squash=.7, sac=1.4, shut=True), dict(squash=.8, sac=1.7, shut=True, tilt=.05)], f=[F(squash=.4, sac=.6), F(squash=.8, sac=1.7, shut=True)], b=[B(squash=.4), B(squash=.8)])
    A['spit'] = dict(s=[dict(jaw=.6, gob=.8, tilt=.14, squash=.0, sac=.6), dict(jaw=.9, tilt=.18, squash=-.1, look=1), dict(jaw=.4, tilt=.08, squash=.2, sac=.6)], f=[F(jaw=.6, gob=.8), F(jaw=.9, squash=-.1), F(jaw=.3, squash=.2, sac=.6)], b=[B(squash=-.1), B(squash=.2)], t=[.05, .09, .08])
    A['hop'] = dict(s=[dict(squash=.9, sac=.3, look=1), dict(tilt=.42, ext=1.0, squash=-.1, by=-4, feet={0: (100, 104, .4), 1: (94, 110, .4), 2: (24, 138, .9), 3: (18, 139, .9)}), dict(tilt=.06, ext=.6, by=-8, feet={0: (104, 112, .3), 1: (98, 116, .3), 2: (14, 118, 1.2), 3: (8, 122, 1.2)}, jaw=.2), dict(tilt=-.22, by=-6, feet={0: (100, 134, 0), 1: (94, 138, 0), 2: (20, 116, .6), 3: (14, 120, .6)}, jaw=.3)], f=[F(squash=.9), F(squash=-.3, by=-4), F(squash=-.1, by=-4, jaw=.2)], b=[B(squash=.9), B(squash=-.3, by=-4), B(squash=-.1, by=-4)])
    A['bound'] = dict(s=[dict(squash=1.1, sac=.5, dust=2, shut=True), dict(squash=.6, sac=.3), dict(squash=.15)], f=[F(squash=1.1, sac=.6, dust=2, shut=True), F(squash=.4)], t=[.10, .11, .12])
    A['wake'] = dict(s=[dict(squash=1.0, shut=True, by=8), dict(squash=.9, shut=True, by=8, sac=.4), dict(squash=1.0, by=6, look=-1), dict(squash=.6, by=2, look=1, sac=.4), dict(squash=.2, sac=1.0), dict(jaw=1.1, tilt=.10, squash=-.1), dict(jaw=1.2, tilt=.12, squash=-.15, tongue=.12, ta=.3), dict(jaw=1.1, tilt=.10, squash=-.1), dict(squash=.3, sac=.7)])
    A['croak'] = dict(s=[dict(jaw=1.1, tilt=.10, squash=-.1), dict(squash=.3, sac=1.5, tilt=.04)], f=[F(jaw=1.0, squash=-.1), F(squash=.3, sac=1.5)], b=[B(squash=-.1), B(squash=.3)], loop=5)
    A['daze'] = dict(s=[dict(squash=.8, by=4, hurt=True, jaw=.5, tongue=.02, ta=-1.0, tilt=(-.05, -.02, .02, -.02)[i], look=(-1, 0, 1, 0)[i]) for i in range(4)], loop=4)
    A['spent'] = dict(s=[dict(squash=.5, jaw=.3, sac=.3, by=2), dict(squash=.75, jaw=.55, sac=.6, by=3), dict(squash=.6, jaw=.4, sac=.4, by=2)], f=[F(squash=.5, jaw=.25, sac=.3), F(squash=.75, jaw=.5, sac=.6)], loop=3)
    A['fall'] = dict(s=[dict(jaw=1.2, tilt=.25, squash=-.2, hurt=True, by=-3), dict(jaw=.7, tilt=.0, squash=.4, hurt=True, sac=.8), dict(jaw=.5, squash=1.0, by=6, hurt=True, sac=.5, tilt=-.04, dust=2), dict(jaw=.35, squash=1.3, by=8, dead=True, tongue=.12, ta=-.45, tilt=-.05, feet={0: (104, 139), 1: (98, 139), 2: (12, 139), 3: (6, 139)}), dict(jaw=.3, squash=1.4, by=9, dead=True, tongue=.14, ta=-.5, tilt=-.05, feet={0: (106, 139), 1: (100, 139), 2: (10, 139), 3: (4, 139)})], t=[.22, .14, .14, .2, 9.])
    return A, {'*': dict(w='swell', h='gulp', s='wake', l='croak'), 'breath': dict(w='swell', h='gulp', l='inhale'), 'hop': dict(w='aim'), 'tongue': dict(w='aim', h='lick'), 'spit': dict(w='cough', h='spit'), 'rouse': dict(w='swell', h='croak')}
ACTS['swamp'] = _gulper


# ================================================================== the Great Scarab
FM['desert'] = dict(shell=R(['ink:0', 'cloth_blue:0', 'cloth_blue:1', 'cloth_blue:2', 'magic_blue:2', 'magic_blue:4']), gold=R(['ink:1', 'gold:0', 'gold:1', 'gold:2', 'gold:3', 'gold:4', 'gold:5']), leg=R(['ink:0', 'brass:0', 'brass:1', 'brass:2', 'brass:3', 'brass:4']), belly=R(['ink:0', 'obsidian:1', 'obsidian:2', 'obsidian:3', 'obsidian:4']), teal=R(['ink:1', 'leaf_teal:1', 'magic_teal:1', 'magic_teal:2', 'magic_teal:3']), red=R(['ink:1', 'petal_red:0', 'petal_red:1', 'petal_red:2', 'petal_red:4']),
    sun=R(['gold:1', 'magic_gold:1', 'magic_gold:2', 'magic_gold:3', 'magic_gold:4']), wing=R(['brass:1', 'brass:3', 'gold:4', 'gold:5', 'magic_gold:4']), ball=R(['ink:1', 'sandstone:0', 'sandstone:1', 'sandstone:2', 'sandstone:3', 'sandstone:4', 'sandstone:5']), dust=R(['ink:1', 'sandstone:1', 'sandstone:2', 'sandstone:3', 'sandstone:5']))


def sunball(C, fm, at, r, a=0.0):
    """What it rolls: a ball of stone with the sun cut into it."""
    BA = fm['ball']; m = C.ell(*at, r, r) & (C.yy < G); C.paint(m, BA, steps=[1, 2, 3, 4, 5, 6], mix=.5, pw=1.2)
    U = (C.xx - at[0]) * math.cos(a) - (C.yy - at[1]) * math.sin(a); V = (C.xx - at[0]) * math.sin(a) + (C.yy - at[1]) * math.cos(a); d = np.sqrt(U ** 2 + V ** 2); th = np.arctan2(V, U)
    C.set(m & (np.abs(d - r * .36) < .75), 1, BA); C.set(m & (np.abs(d - r * .80) < .6), 2, BA); C.set(m & (d > r * .46) & (d < r * .70) & (np.abs(np.mod(th / (TAU_ / 8) + .5, 1) - .5) < .11), 1, BA); C.flat(m & (d < r * .30), fm['sun'], 1); C.flat(m & (d < r * .18), fm['sun'], 2)
TAU_ = 2 * math.pi
def scarab(fm, view='side', lean=0.0, wings=0.0, flap=0.0, ball=0.0, bax=0.0, ba=0.0, horn=0.0, glow=.6, hurt=False, dead=False, dust=0, legs=None, head=0.0, sand=0.0, tuck=0.0, jaw=0.0, **p):
    """The Great Scarab. lean: it rears; wings: how far its case is open, flap: where the wings are in their beat; ball: how much of a ball it has made; horn: its head thrown up."""
    C = Canvas(S); SH, GO, LE, BE, TE, RE, SU, WI = (fm[k] for k in ('shell', 'gold', 'leg', 'belly', 'teal', 'red', 'sun', 'wing')); gait = p.get('gait'); by, bx = p.get('by', 0.0), p.get('bx', 0.0); wv = TAU_ * (gait or 0)
    if view != 'side': return scarab_front(fm, C, view == 'back', wings, flap, ball, horn, glow, hurt, dust, gait, by, lean, sand, tuck, ba)
    if gait is not None: by += 1.3 * math.cos(wv * 2); lean += .025 * math.sin(wv * 2)
    c0 = (57 + bx, 104 + by); P = lambda o: add(c0, rot(o, lean)); g = G - 2; C.body_light(C.ell(*P((-4, -14)), 46, 30), flat=.25, top=.35)
    ft = [(94 + bx * .5, g), (102 + bx * .5, g), (62 + bx * .5, g), (68 + bx * .5, g), (24 + bx * .5, g), (16 + bx * .5, g)]   # far, near: fore, middle, hind
    if gait is not None:
        for i, ph in enumerate((.0, .5, .5, .0, .0, .5)): d, h = step(gait + ph, 8, .6, 7); ft[i] = (ft[i][0] + d, g - h)
    if tuck: ft = [(lerp(f, P(q), tuck)) for f, q in zip(ft, ((34, 20), (36, 22), (6, 22), (8, 24), (-22, 20), (-26, 22)))]
    for i, f in (legs or {}).items(): ft[i] = f
    hips = [P((22, 8)), P((24, 10)), P((2, 11)), P((2, 13)), P((-18, 9)), P((-18, 12))]
    def leg(i):
        near = i % 2 == 1; st = [2, 3, 4, 5] if near else [1, 2, 3]; h, f = hips[i], ft[i]; sg = (1, 1, 1, 1, -1, -1)[i]; kn = ik(h, add(f, (-sg * 5, -7)), 15, 16, -sg); an = add(f, (-sg * 5, -6))
        C.paint(C.limb([h, kn], [6.2, 5.0]) & (C.yy < G), LE, steps=st, mix=.4); C.paint(C.limb([kn, an], [4.6, 3.4]) & (C.yy < G), LE, steps=st, mix=.4)
        for t in (.3, .62, .92): q = lerp(kn, an, t); tooth_(C, LE, q, add(q, (sg * 5.2, -1.0)), 1.9, st)
        C.paint(C.limb([an, add(f, (sg * 4, 0))], [2.4, 1.6]) & (C.yy < G), LE, steps=st, mix=.3)
    for i in (4, 2, 0): leg(i)
    def horns(far):
        hd = P((41 + head * 2, -2)); H = lambda o: add(hd, rot(o, lean * .3 + horn)); st = [1, 2, 3] if far else [2, 3, 4, 5, 6]; x = 4 if far else 0
        C.paint(C.limb([H((-2 + x, -8)), H((10 + x, -20)), H((14 + x * .6, -35)), H((4 + x * .4, -50)), H((-7, -55))], [6.4, 5.4, 4.2, 2.8, .9]), GO, steps=st, mix=.45)
        for t, q in ((0, (5 + x, -14)), (1, (11 + x, -23)), (2, (13 + x, -32))): C.set(C.cap(H(add(q, (-6, 1))), H(add(q, (6, -1))), .55) & C.op & C.limb([H((-2 + x, -8)), H((10 + x, -20)), H((14 + x * .6, -35))], [6, 5.2, 4]), 1, GO)
        return H
    H = horns(True)
    dc = H((-5, -36)); C.flat(C.ell(*dc, 13.2, 13.2), GO, 1); C.flat(C.ell(*dc, 12, 12), SU, 1, glow=glow > .2); C.flat(C.ell(*dc, 10, 10), SU, 2, glow=glow > .2); C.flat(C.ell(dc[0] - 1.5, dc[1] - 2, 6.4, 6), SU, 3 if glow > .4 else 2, glow=glow > .4)
    if glow > .8: C.flat(C.ell(dc[0] - 1.5, dc[1] - 2, 3.6, 3.4), SU, 4, glow=True); [C.flat(C.cap(add(dc, (math.cos(k * TAU_ / 8 + .2) * 15.5, math.sin(k * TAU_ / 8 + .2) * 15.5)), add(dc, (math.cos(k * TAU_ / 8 + .2) * (18 + glow * 4), math.sin(k * TAU_ / 8 + .2) * (18 + glow * 4))), .9), SU, 3, glow=True) for k in range(8)]
    # its belly in rings
    bl = C.blob([P(q) for q in ((-44, -2), (-36, 12), (-10, 18), (20, 15), (38, 6), (30, -8), (-20, -14))], 2); C.paint(bl, BE, steps=[1, 2, 3, 4], mix=.4)
    for x in (-34, -26, -18, -10): C.set(C.cap(P((x, -6)), P((x + 3, 18)), .55) & bl, 0, BE); C.paint(C.cap(P((x + 1.4, 8)), P((x + 2.8, 15)), .9) & bl, GO, steps=[2, 3], mix=0, edge=False)
    if wings > .05:                                                   # under the case, wings like leaded glass
        for far in (True, False):
            a = .55 + flap * .8 + (.14 if far else 0); q0 = P((8, -20)); W = lambda o: add(q0, rot((o[0] * wings, o[1]), -a + lean)); W2 = lambda o: add(q0, rot((-o[0] * (0.35 + .65 * wings), -o[1]), -a + lean))
            w = C.blob([W2(q) for q in ((0, 0), (22, 10), (50, 14), (64, 6), (60, -7), (34, -12), (10, -7))], 3); C.paint(w, WI, steps=[1, 2, 3] if far else [2, 3, 4], mix=.35); [C.set(C.cap(W2((2, 0)), W2(e), .5) & w, 0, WI) for e in ((62, 5), (56, -5), (46, 12), (34, -10), (26, 9))]
    def case(far):
        up = wings * 1.05; h0 = P((12, -24)); K = lambda o: add(h0, rot((o[0] - 12, o[1] + 24), lean - up * (1 if not far else 1.12)))
        m = C.blob([K(q) for q in ((14, -26), (2, -36), (-16, -37), (-34, -28), (-47, -11), (-49, 2), (-36, 5), (-10, 4), (13, 0))], 3); C.paint(m, SH, steps=[1, 2, 3] if far else [1, 2, 3, 4, 5], mix=.55, pw=1.15); return K, m
    if wings > .05: case(True)
    K, m = case(False)
    C.paint(m & C.limb([K((13, 0)), K((-10, 4)), K((-36, 5)), K((-50, 1))], [2.8] * 4), GO, steps=[2, 3, 4, 5], mix=.3, edge=False); C.paint(m & C.limb([K((14, -26)), K((16, -12)), K((13, 1))], [3.0] * 3), GO, steps=[2, 3, 4, 5], mix=.3, edge=False)
    for r in ((-3, -31, -44, -4), (3, -22, -40, 0), (6, -12, -30, 1)): C.set(C.limb([K((9, r[1] + 1)), K((-16, r[1])), K((r[2], r[3]))], [.6] * 3) & m, 1, SH)
    for x, y, r, f in ((-12, -24, 3.6, RE), (-27, -17, 3.2, TE), (-14, -9, 3.4, TE), (1, -17, 2.8, RE), (-36, -6, 2.6, RE)): q = K((x, y)); C.paint(C.ell(*q, r + 1.5, r + 1.3) & m, GO, steps=[2, 3, 4], mix=.2, line=1); C.paint(C.ell(*q, r, r * .9) & m, f, steps=[2, 3, 4], mix=.3, edge=False); C.flat(C.ell(q[0] - r * .3, q[1] - r * .4, .9, .7) & m, f, 4)
    # its collar, with a winged sun beaten into it
    co = C.blob([P(q) for q in ((10, -29), (22, -31), (34, -23), (41, -8), (38, 6), (22, 10), (13, 3))], 2); C.paint(co, GO, steps=[1, 2, 3, 4, 5, 6], mix=.5, pw=1.1); q = P((27, -12)); C.paint(C.ell(*q, 4.2, 4.2), RE, steps=[1, 2, 3], mix=.3)
    for sg in (-1, 1): C.paint(C.poly([add(q, rot(o, lean)) for o in ((0, 3 * sg), (4, 7 * sg), (2, 15 * sg), (-3, 13 * sg), (-4, 6 * sg))]) & co, TE, steps=[1, 2, 3], mix=.3)
    for i in (5, 3): leg(i)
    # head: a shovel with teeth, and an eye like a bead
    hd = P((41 + head * 2, -2)); D = lambda o: add(hd, rot(o, lean * .3 + horn * .8)); m = C.blob([D(q) for q in ((-8, -11), (6, -10), (17, -3), (21, 5), (12, 9), (-6, 9))], 2); 
    for i, (x, y) in enumerate(((21, -1), (23, 4), (20, 9), (14, 11))): tooth_(C, GO, D((x - 6, y - 2)), D((x + 3, y + 1)), 2.8, [2, 3, 4])
    C.paint(m, GO, steps=[1, 2, 3, 4, 5], mix=.45); C.paint(m & C.limb([D((-6, -8)), D((6, -7)), D((17, 0))], [2.4, 2.2, 1.4]), SH, steps=[2, 3, 4], mix=.3, edge=False)
    e = D((3, 0)); C.flat(C.ell(*e, 4.2, 4.0), INK, 0)
    if dead: C.flat(C.ell(*e, 2.6, 2.4), BE, 2)
    elif hurt: C.flat(C.cap(add(e, (-2.4, .6)), add(e, (2.4, -.6)), .9), RE, 3)
    else: C.flat(C.ell(*e, 3.0, 2.8), RE, 2, glow=True); C.flat(C.ell(e[0] + .4, e[1] - .6, 1.7, 1.5), SU, 3, glow=True)
    C.paint(C.limb([D((9, -9)), D((17, -14)), D((23, -13))], [1.4, 1.2, .8]), LE, steps=[2, 3], mix=0); [C.paint(C.ell(*D((24 + k, -15 + k * 2)), 1.9, 1.2), LE, steps=[3, 4], mix=0) for k in (0, 1.4)]
    horns(False); leg(1)
    if ball: r = 5 + ball * 17; sunball(C, fm, (min(104 + bx + r * .9 + bax, 200), G - 1 - r), r, ba)
    if sand: 
        rng = np.random.RandomState(int(sand * 7) + int(wings * 20) + int(abs(flap) * 30)); [C.paint(C.ell(30 + rng.rand() * 96 + bx, G - 4 - rng.rand() * 22 * sand, 2 + rng.rand() * 4 * sand, 1.6 + rng.rand() * 3 * sand) & ~C.op.copy() & (C.yy < G), fm['dust'], steps=[2, 3, 4], mix=.3) for _ in range(int(9 * sand))]
    if dust: dust_(C, fm['dust'], 58 + bx, 40, dust, 8)
    C.op &= C.yy < G; top_light(C, [SH])
    return C.image()
def tooth_(C, ramp, base, tip, w, st): d = math.hypot(tip[0] - base[0], tip[1] - base[1]) or 1; n = ((base[1] - tip[1]) / d * w, (tip[0] - base[0]) / d * w); C.paint(C.poly([add(base, n), tip, add(base, (-n[0], -n[1]))]) & (C.yy < G), ramp, steps=st, mix=.3)
def scarab_front(fm, C, back, wings, flap, ball, horn, glow, hurt, dust, gait, by, lean, sand, tuck, ba):
    SH, GO, LE, BE, TE, RE, SU, WI = (fm[k] for k in ('shell', 'gold', 'leg', 'belly', 'teal', 'red', 'sun', 'wing')); wv = TAU_ * (gait or 0); cx = 72.0
    if gait is not None: by += 1.3 * math.cos(wv * 2); cx += 1.6 * math.sin(wv)
    by -= lean * 14; O = lambda x, y: (cx + x, y + by); C.body_light(C.ell(cx, 92 + by, 42, 34), flat=.25, top=.35)
    def legs_(k0, k1):
        for k in range(k0, k1):
            for i, sg in enumerate((-1, 1)):
                f = (72 + sg * (42 + k * 8), G - 2 - k * 1.5); h = O(sg * (22 + k * 2), 110 - k * 6)
                if gait is not None: f = (f[0], f[1] - step(gait + .5 * ((i + k) % 2), 8, .6, 8)[1])
                if tuck: f = lerp(f, O(sg * 20, 128), tuck)
                kn = add(lerp(h, f, .5), (sg * 7, -11)); st = [2, 3, 4, 5] if k == 0 else [1, 2, 3]; C.paint(C.limb([h, kn], [6, 4.8]), LE, steps=st, mix=.4); C.paint(C.limb([kn, f], [4.6, 2.4]) & (C.yy < G), LE, steps=st, mix=.4)
                for t in (.3, .6, .88): q = lerp(kn, f, t); tooth_(C, LE, q, add(q, (sg * 5, .5)), 1.8, st)
    legs_(1, 3)
    def disc():
        dc = O(0, 42 - horn * 6); C.flat(C.ell(*dc, 14.2, 14.2), GO, 1); C.flat(C.ell(*dc, 13, 13), SU, 1, glow=glow > .2); C.flat(C.ell(*dc, 11, 11), SU, 2, glow=glow > .2); C.flat(C.ell(dc[0] - 1.5, dc[1] - 2, 7, 6.6), SU, 3 if glow > .4 else 2, glow=glow > .4)
        if glow > .8: C.flat(C.ell(dc[0] - 1.5, dc[1] - 2, 4, 3.8), SU, 4, glow=True); [C.flat(C.cap(add(dc, (math.cos(k * TAU_ / 8 + .2) * 16.5, math.sin(k * TAU_ / 8 + .2) * 16.5)), add(dc, (math.cos(k * TAU_ / 8 + .2) * (19 + glow * 4), math.sin(k * TAU_ / 8 + .2) * (19 + glow * 4))), .9), SU, 3, glow=True) for k in range(8)]
    def horns_():
        for sg in (-1, 1): h = horn * 6; C.paint(C.limb([O(sg * 10, 86), O(sg * 21, 72 - h * .4), O(sg * 25, 54 - h), O(sg * 19, 36 - h), O(sg * 9, 25 - h)], [6.4, 5.6, 4.6, 3.2, .9]), GO, steps=[2, 3, 4, 5, 6] if not back else [1, 2, 3, 4], mix=.45); [C.set(C.cap(O(sg * (x - 5), y - h * .6), O(sg * (x + 6), y - 1 - h * .6), .55) & C.op & C.limb([O(sg * 10, 86), O(sg * 21, 72 - h * .4), O(sg * 25, 54 - h)], [6, 5.4, 4.4]), 1, GO) for x, y in ((17, 78), (22, 68), (24.5, 58))]
    if back: horns_(); disc(); head_(C, fm, O, True, hurt, glow, horn)
    if wings > .05:
        for sg in (-1, 1): q0 = O(sg * 8, 82); W = lambda o: add(q0, rot((o[0] * sg, o[1]), sg * (.35 + flap * .7))); w = C.blob([W(q) for q in ((0, 0), (20 * wings, -10), (46 * wings, -12), (60 * wings, -3), (52 * wings, 9), (26 * wings, 10))], 3); C.paint(w, WI, steps=[2, 3, 4], mix=.35); [C.set(C.cap(W((2, 0)), W((e[0] * wings, e[1])), .5) & w, 0, WI) for e in ((58, -3), (48, 7), (44, -10), (28, 8), (26, -9))]
    if back:
        if wings > .05: C.paint(C.blob([O(-24, 84), O(24, 84), O(28, 112), O(0, 126), O(-28, 112)], 2), BE, steps=[1, 2, 3, 4], mix=.4); [C.paint(C.cap(O(-18 + k * 2, 92 + k * 8), O(18 - k * 2, 92 + k * 8), .9), GO, steps=[2, 3], mix=0) for k in range(4)]
        for sg in (-1, 1):
            h0 = O(sg * 4, 74); K = lambda o: add(h0, rot((sg * o[0], o[1]), sg * wings * .95)); m = C.blob([K(q) for q in ((-3, -4), (14, -4), (30, 8), (37, 28), (31, 45), (14, 55), (-3, 58))], 3); C.paint(m, SH, steps=[1, 2, 3, 4, 5], mix=.55, pw=1.15); C.paint(m & C.limb([K((14, -5)), K((31, 7)), K((38, 28)), K((32, 46)), K((14, 56))], [2.8] * 5), GO, steps=[2, 3, 4, 5], mix=.3, edge=False); C.paint(m & C.cap(K((-3, -4)), K((-3, 58)), 2.4), GO, steps=[2, 3, 4, 5], mix=.3, edge=False)
            for x in (9, 20): C.set(C.limb([K((x * .8, 0)), K((x + 3, 26)), K((x * .8, 50))], [.6] * 3) & m, 1, SH)
            for x, y, r, f in ((14, 14, 3.4, RE), (25, 27, 3.0, TE), (13, 36, 3.2, TE)): q = K((x, y)); C.paint(C.ell(*q, r + 1.5, r + 1.3) & m, GO, steps=[2, 3, 4], mix=.2, line=1); C.paint(C.ell(*q, r, r * .9) & m, f, steps=[2, 3, 4], mix=.3, edge=False)
        co = C.blob([O(-26, 80), O(-18, 68), O(0, 64), O(18, 68), O(26, 80), O(0, 86)], 2); C.paint(co, GO, steps=[1, 2, 3, 4, 5], mix=.5); C.paint(C.ell(*O(0, 75), 4.2, 4), RE, steps=[1, 2, 3], mix=.3)
        for sg in (-1, 1): C.paint(C.poly([O(sg * 5, 73), O(sg * 18, 71), O(sg * 20, 76), O(sg * 6, 78)]) & co, TE, steps=[1, 2, 3], mix=.3)
        legs_(0, 1)
    else:
        for sg in (-1, 1):
            h0 = O(sg * 4, 70); K = lambda o: add(h0, rot((sg * o[0], o[1]), -sg * wings * .8)); m = C.blob([K(q) for q in ((-4, -2), (14, -2), (30, 10), (38, 28), (34, 44), (-4, 48))], 3); C.paint(m, SH, steps=[1, 2, 3, 4, 5], mix=.55, pw=1.15); C.paint(m & C.limb([K((14, -3)), K((31, 9)), K((39, 28)), K((34, 45))], [2.6] * 4), GO, steps=[2, 3, 4, 5], mix=.3, edge=False); q = K((28, 22)); C.paint(C.ell(*q, 4.4, 4) & m, GO, steps=[2, 3, 4], mix=.2, line=1); C.paint(C.ell(*q, 2.9, 2.6) & m, RE, steps=[2, 3, 4], mix=.3, edge=False)
        C.paint(C.blob([O(-26, 104), O(26, 104), O(20, 122), O(0, 127), O(-20, 122)], 2), BE, steps=[1, 2, 3, 4], mix=.4); [C.paint(C.cap(O(-15 + k * 3, 113 + k * 5), O(15 - k * 3, 113 + k * 5), .8), GO, steps=[2, 3], mix=0) for k in range(3)]
        co = C.blob([O(-29, 100), O(-26, 84), O(-12, 75), O(12, 75), O(26, 84), O(29, 100), O(16, 112), O(-16, 112)], 2); C.paint(co, GO, steps=[1, 2, 3, 4, 5, 6], mix=.5, pw=1.1)
        for sg in (-1, 1): C.paint(C.poly([O(sg * 13, 84), O(sg * 23, 88), O(sg * 25, 97), O(sg * 18, 95), O(sg * 13, 92)]) & co, TE, steps=[1, 2, 3], mix=.3)
        legs_(0, 1); disc(); head_(C, fm, O, False, hurt, glow, horn); horns_()
        if ball: r = 5 + ball * 15; sunball(C, fm, O(0, 0)[:1] + (G - 1 - r,), r, ba)
    if sand: rng = np.random.RandomState(int(sand * 7) + int(abs(flap) * 30)); [C.paint(C.ell(16 + rng.rand() * 112, G - 4 - rng.rand() * 22 * sand, 2 + rng.rand() * 4 * sand, 1.6 + rng.rand() * 3 * sand) & ~C.op.copy() & (C.yy < G), fm['dust'], steps=[2, 3, 4], mix=.3) for _ in range(int(9 * sand))]
    if dust: dust_(C, fm['dust'], 72, 44, dust, 8)
    C.op &= C.yy < G; top_light(C, [SH])
    return C.image()
def head_(C, fm, O, back, hurt, glow, horn):
    GO, SH, RE, SU, LE, h = fm['gold'], fm['shell'], fm['red'], fm['sun'], fm['leg'], horn * 5; Q = lambda x, y: O(x, y - h)
    if back: C.paint(C.ell(*Q(0, 72), 15, 9), GO, steps=[1, 2, 3], mix=.4); return
    for x in (-15, -8, 0, 8, 15): tooth_(C, GO, Q(x * .8, 108 - abs(x) * .25), Q(x * 1.12, 119 - abs(x) * .42), 3.4, [2, 3, 4])
    m = C.blob([Q(-19, 96), Q(-13, 84), Q(13, 84), Q(19, 96), Q(16, 109), Q(0, 113), Q(-16, 109)], 2); C.paint(m, GO, steps=[1, 2, 3, 4, 5], mix=.45); C.paint(m & C.blob([Q(-9, 84), Q(9, 84), Q(5, 101), Q(0, 105), Q(-5, 101)], 1), SH, steps=[2, 3, 4, 5], mix=.4)
    for sg in (-1, 1):
        e = Q(sg * 13, 97); C.flat(C.ell(*e, 4.4, 4.0), INK, 0)
        if hurt: C.flat(C.cap(add(e, (-2.4, sg * .6)), add(e, (2.4, -sg * .6)), .9), RE, 3)
        else: C.flat(C.ell(*e, 3.1, 2.8), RE, 2, glow=True); C.flat(C.ell(e[0], e[1] - .6, 1.7, 1.5), SU, 3, glow=True)
        C.paint(C.limb([Q(sg * 16, 101), Q(sg * 25, 103), Q(sg * 30, 108)], [1.4, 1.2, 1.4]), LE, steps=[2, 3], mix=0)
DRAW['desert'] = scarab
FRAMES['desert'] = lambda fm: std_frames(lambda **k: scarab(fm, **k), dict(horn=.35, lean=-.06, by=3, bx=-4, glow=.9), dict(horn=-.45, lean=.05, bx=2, head=2), dict(hurt=True, lean=.14, wings=.25, horn=.3), dict(horn=.4, lean=-.08, by=4, bx=-6, glow=1.0), dict(horn=-.2, bx=1), dict(horn=.4, by=3, glow=1.0), dict(horn=-.6, by=4), dict(horn=.4, by=3, glow=1.0), dict(horn=-.5, by=2), dict(by=1, glow=.75))
def _scarab():
    A = {}; F = lambda **k: dict(F_, **k); B = lambda **k: dict(B_, **k)
    A['lower'] = dict(s=[dict(horn=.15, by=2, glow=.7), dict(horn=-.35, by=5, lean=-.08, bx=-5, glow=.85), dict(horn=-.5, by=7, lean=-.11, bx=-9, glow=1.0, dust=1)], f=[F(horn=.1, by=2, glow=.7), F(horn=-.5, by=5, glow=1.0)], b=[B(horn=.1, by=2, glow=.7), B(horn=-.4, by=5, glow=1.0)])
    A['toss'] = dict(s=[dict(horn=-.5, bx=4, lean=-.05, head=2), dict(horn=.25, bx=7, lean=.16, head=2), dict(horn=.55, bx=6, lean=.24, by=-3, glow=.9), dict(horn=.35, bx=3, lean=.10)], f=[F(horn=-.5, by=3), F(horn=.7, lean=.3), F(horn=.4)], b=[B(horn=-.4, by=3), B(horn=.7, lean=.3), B(horn=.3)], t=[.04, .07, .14, .08])
    A['gather'] = dict(s=[dict(horn=-.3, by=3, ball=.15, dust=1, bx=-8), dict(horn=-.25, by=4, ball=.45, ba=.8, bx=-11, dust=2), dict(horn=-.18, by=4, ball=.75, ba=1.6, bx=-14, legs={0: (100, 126)}), dict(horn=-.12, by=5, ball=1.0, ba=2.4, bx=-18, glow=.9), dict(horn=-.12, by=6, ball=1.0, ba=2.5, bx=-20, bax=1, glow=1.0)], f=[F(by=2, ball=.3, dust=1), F(by=3, ball=.7, ba=.8), F(by=3, ball=1.0, ba=1.5, glow=1.0)], b=[B(by=2, horn=-.2), B(by=4, horn=-.4, glow=1.0)])
    A['shove'] = dict(s=[dict(horn=-.3, bx=-4, ball=1.0, bax=9, lean=-.05), dict(horn=-.1, bx=6, lean=-.02, head=3, dust=1), dict(horn=.1, bx=8, lean=.04, head=2, dust=2), dict(horn=.0, bx=4)], f=[F(by=4, ball=1.0), F(by=5, horn=-.4), F(by=2)], b=[B(by=3, horn=-.5), B(by=2)], t=[.04, .07, .14, .06])
    A['run'] = dict(s=[dict(gait=i / 8.0, horn=-.5, lean=-.07, by=4, bx=2, glow=.9) for i in range(8)], f=[F(gait=i / 8.0, horn=-.5, by=4, glow=.9) for i in range(8)], b=[B(gait=i / 8.0, horn=-.4, by=4, glow=.9) for i in range(8)], loop=20)
    A['spread'] = dict(s=[dict(wings=.3, by=3, horn=.1), dict(wings=.7, by=4, flap=.2, horn=.15, lean=.04), dict(wings=1.0, by=5, flap=.6, horn=.2, lean=.06, glow=.9)], f=[F(wings=.4, by=2), F(wings=1.0, by=4, flap=.6, glow=.9)], b=[B(wings=.4, by=2), B(wings=1.0, by=4, flap=.6)])
    A['beat'] = dict(s=[dict(wings=1.0, flap=(-.35, .1, .55, .1)[i], horn=.05, by=(1, 2, 3, 2)[i], sand=1.0 + .4 * (i % 2)) for i in range(4)], f=[F(wings=1.0, flap=(-.35, .1, .55, .1)[i], by=(0, 1, 2, 1)[i], sand=1.0 + .4 * (i % 2)) for i in range(4)], b=[B(wings=1.0, flap=(-.35, .1, .55, .1)[i], by=(0, 1, 2, 1)[i], sand=1.0 + .4 * (i % 2)) for i in range(4)], loop=16)
    A['hop'] = dict(s=[dict(by=7, wings=.6, flap=.7, horn=-.1), dict(by=-4, wings=1.0, flap=-.4, lean=.20, tuck=.55), dict(by=-6, wings=1.0, flap=.5, lean=.08, tuck=.7), dict(by=-4, wings=1.0, flap=-.3, lean=-.10, tuck=.4)], f=[F(by=6, wings=.6, flap=.7), F(by=-5, wings=1.0, flap=-.4, tuck=.6), F(by=-4, wings=1.0, flap=.5, tuck=.6)], b=[B(by=6, wings=.6, flap=.7), B(by=-5, wings=1.0, flap=-.4, tuck=.6), B(by=-4, wings=1.0, flap=.5, tuck=.6)])
    A['bound'] = dict(s=[dict(by=11, wings=.8, flap=.8, horn=-.25, dust=2), dict(by=7, wings=.4, flap=.5), dict(by=2, wings=.1)], f=[F(by=8, wings=.8, flap=.8, dust=2), F(by=3, wings=.3)], b=[B(by=8, wings=.8, flap=.8, dust=2), B(by=3, wings=.3)], t=[.10, .11, .12])
    A['wake'] = dict(s=[dict(by=17, tuck=.5, horn=-.4, glow=.1, hurt=True), dict(by=17, tuck=.5, horn=-.4, glow=.3, hurt=True, dust=1), dict(by=12, tuck=.3, horn=-.2, glow=.6, dust=3), dict(by=5, horn=.1, glow=.8), dict(by=0, horn=.35, lean=.12, wings=.6, flap=.2, glow=1.0), dict(by=-1, horn=.45, lean=.18, wings=1.0, flap=-.3, glow=1.0), dict(by=-1, horn=.45, lean=.18, wings=1.0, flap=.4, glow=1.0), dict(by=-1, horn=.45, lean=.18, wings=1.0, flap=-.3, glow=1.0), dict(by=1, horn=.1, wings=.3, glow=.8)])
    A['shine'] = dict(s=[dict(horn=.45, lean=.18, wings=1.0, flap=-.3, glow=1.0), dict(horn=.45, lean=.18, wings=1.0, flap=.4, glow=.9)], f=[F(horn=.4, wings=1.0, flap=-.3, glow=1.0), F(horn=.4, wings=1.0, flap=.4, glow=.9)], b=[B(horn=.4, wings=1.0, flap=-.3, glow=1.0), B(horn=.4, wings=1.0, flap=.4)], loop=10)
    U = {i: (57 + x, 74 + y) for i, (x, y) in enumerate(((30, 2), (24, -2), (6, -6), (0, -8), (-20, 0), (-26, -2)))}
    A['daze'] = dict(s=[dict(by=12, lean=(.06, .02, -.04, .02)[i], hurt=True, horn=(-.3, -.2, -.1, -.2)[i], glow=.3, wings=.25, flap=.8, tuck=.15) for i in range(4)], loop=4)
    A['spent'] = dict(s=[dict(by=6, horn=-.3, glow=.4), dict(by=8, horn=-.36, glow=.3, wings=.12), dict(by=7, horn=-.33, glow=.35, wings=.06)], f=[F(by=5, horn=-.3, glow=.4), F(by=7, horn=-.4, glow=.3)], b=[B(by=5, horn=-.3, glow=.4), B(by=7, horn=-.4, glow=.3)], loop=3)
    A['fall'] = dict(s=[dict(by=-4, lean=.35, horn=.5, wings=1.0, flap=-.4, hurt=True, glow=1.0), dict(by=6, lean=.1, wings=.9, flap=.6, hurt=True, horn=0, glow=.6), dict(by=16, lean=-.05, wings=.6, flap=.8, hurt=True, horn=-.4, tuck=.3, glow=.4, dust=2), dict(by=19, lean=-.05, wings=.45, flap=.95, dead=True, horn=-.6, tuck=.45, glow=.15, dust=4), dict(by=20, lean=-.05, wings=.4, flap=1.0, dead=True, horn=-.62, tuck=.5, glow=.1)], t=[.2, .15, .14, .2, 9.])
    return A, {'*': dict(w='lower', h='toss', r='run', s='wake', l='shine'), 'push': dict(w='gather', h='shove'), 'wings': dict(w='spread'), 'sand': dict(w='spread', h='beat', l='beat'), 'horn': dict(w='lower', h='toss', r=''), 'rouse': dict(w='spread', h='shine')}
ACTS['desert'] = _scarab


# ================================================================== the Great Prism Eye
FM['crystal'] = dict(cry=R(['ink:0', 'crystal_violet:0', 'crystal_violet:1', 'crystal_violet:2', 'crystal_violet:3', 'crystal_violet:4', 'petal_white:3']), blue=R(['ink:0', 'crystal_blue:0', 'crystal_blue:1', 'crystal_blue:2', 'crystal_blue:3', 'crystal_blue:4', 'petal_white:4']), pink=R(['ink:0', 'crystal_pink:0', 'crystal_pink:1', 'crystal_pink:2', 'crystal_pink:3', 'crystal_pink:4', 'petal_white:4']), ball=R(['ink:1', 'petal_violet:0', 'petal_violet:2', 'petal_white:1', 'petal_white:2', 'petal_white:3', 'petal_white:4']), root=R(['ink:0', 'ground_crystal:0', 'ground_crystal:1', 'ground_crystal:2', 'ground_crystal:4', 'ground_crystal:5', 'ground_crystal:7']),
    light=R(['crystal_pink:2', 'magic_pink:2', 'magic_pink:3', 'magic_gold:4', 'petal_white:4']), iris=[R(['ink:0', 'magic_violet:0', 'magic_violet:2', 'magic_violet:3']), R(['ink:0', 'magic_blue:0', 'magic_blue:2', 'magic_blue:3']), R(['ink:0', 'magic_teal:0', 'magic_teal:2', 'magic_teal:3']), R(['ink:0', 'magic_pink:0', 'magic_pink:2', 'magic_pink:3'])], dust=R(['ink:0', 'ground_crystal:2', 'ground_crystal:4', 'ground_crystal:6', 'ground_crystal:7']))


def shard(C, ramp, base, tip, w, st=(1, 2, 3, 4, 5), cut=.25, twist=0.0):
    """One crystal: a long six-sided stone, a lit face and a dark face."""
    dx, dy = tip[0] - base[0], tip[1] - base[1]; d = math.hypot(dx, dy) or 1; n = (-dy / d, dx / d); q = lerp(base, tip, 1 - cut); A_ = add(base, (n[0] * w * .8, n[1] * w * .8)); B2 = add(base, (-n[0] * w * .8, -n[1] * w * .8)); C1 = add(q, (n[0] * w, n[1] * w)); D1 = add(q, (-n[0] * w, -n[1] * w)); m = C.poly([A_, C1, tip, D1, B2]) & (C.yy < G)
    C.paint(m, ramp, steps=[st[1], st[2]], mix=.2, flat=.6); sg = 1 if n[0] < 0 or (abs(n[0]) < .2 and n[1] < 0) else -1; md = add(q, (n[0] * w * .25 * sg, n[1] * w * .25 * sg)); mb = add(base, (n[0] * w * .2 * sg, n[1] * w * .2 * sg))
    lit = C.poly([A_, C1, tip, md, mb] if sg > 0 else [B2, D1, tip, md, mb]) & m; C.set(lit, st[-2], ramp); C.set(C.poly([C1, tip, md] if sg > 0 else [D1, tip, md]) & m, st[-1], ramp)
    dk = C.poly([B2, D1, lerp(md, D1, .45), lerp(mb, B2, .45)] if sg > 0 else [A_, C1, lerp(md, C1, .45), lerp(mb, A_, .45)]) & m; C.set(dk, st[0], ramp)
def prism(fm, view='side', shut=0.0, look=(0.0, 0.0), pupil=1.0, glow=.4, spin=0.0, orbit=0.0, lean=0.0, reach=0.0, hurt=False, dead=False, dust=0, flash=0.0, bloom=0.0, roots=None, crackd=0.0, **p):
    """The Great Prism Eye. shut: its crystal lids (0 open, 1 closed); pupil: how wide; look: where it looks; spin: how far its iris has turned; orbit: where the
    loose stones round it are; bloom: how far the cradle opens; flash: the light leaving it."""
    C = Canvas(S); CR, BL, PK, EB, RT, LI = (fm[k] for k in ('cry', 'blue', 'pink', 'ball', 'root', 'light')); gait = p.get('gait'); by, bx = p.get('by', 0.0), p.get('bx', 0.0); back = view == 'back'; side = view == 'side'; wv = TAU_ * (gait or 0)
    if gait is not None: by += 1.6 * math.cos(wv * 2); lean += .03 * math.sin(wv)
    cx = 68 if side else 72; g = G - 2; b0 = (cx + bx * .6, 116 + by); P = lambda o: add(b0, rot(o, lean)); ec = P((0, -48)); C.body_light(C.ell(ec[0], ec[1] + 8, 38, 44), flat=.2, top=.3)
    # its loose stones, behind
    def stones(front_):
        for k in range(5):
            a = TAU_ * (k / 5.0 + orbit); z = math.sin(a)
            if (z > 0) != front_: continue
            q = (ec[0] + math.cos(a) * (47 + bloom * 5), ec[1] + 6 + z * 13 + math.sin(a * 2 + k) * 3); r = 4.6 + z * 1.4; shard(C, (PK, BL, CR)[k % 3], add(q, (-r * .4, r * 1.3)), add(q, (r * .5, -r * 1.7)), r * .72, (2, 3, 4, 5, 6) if front_ else (1, 1, 2, 3, 4), .45)
    if not dead: stones(False)
    # roots: it walks on them, one after another
    R_ = [(-34, 0, .0), (34, 0, .5), (-20, 1, .5), (21, 1, .0), (-3, 2, .25)] if not side else [(-32, 0, .0), (36, 0, .5), (-16, 1, .5), (22, 1, .0), (3, 2, .25)]
    for i, (x, far, ph) in sorted(enumerate(R_), key=lambda t: {0: 1, 1: 1, 2: 0}[t[1][1]] if t[1][1] != 1 else 2):
        f = (cx + bx * .3 + x, g - (3 if far == 2 else 0) + (1 if far == 1 else 0)); h = 0
        if gait is not None: d, h = step(gait + ph, 7 if side else 0, .6, 8); f = (f[0] + d, f[1] - h)
        if roots and i in roots: f = roots[i]
        q0 = P((x * .22, 2)); kn = add(lerp(q0, f, .55), ((x > 0) * 14 - 7, -15 - reach * 4)); st = (1, 2, 3, 4, 5) if far != 2 else (1, 1, 2, 3, 3); w = 6.0 if far != 2 else 5.0; C.paint(C.limb([q0, kn], [w + 1.6, w + .4]) & (C.yy < G), RT, steps=list(st[1:4]), mix=.35); shard(C, RT if i % 2 else CR, add(kn, (0, -4)), add(f, (0, 1)), w, st, .7); C.paint(C.poly([add(kn, (-5, 2)), add(kn, (-3, -7)), add(kn, (3, -6)), add(kn, (5, 2))]) & (C.yy < G), CR if i % 2 else RT, steps=[3, 4, 5], mix=.2)
    # the stem: a sheaf of crystals
    for x, l_, w, r_, st in ((-13, 26, 5, RT, (1, 1, 2, 3, 4)), (13, 26, 5, RT, (1, 1, 2, 3, 4)), (-7, 30, 6, CR, (1, 2, 3, 4, 5)), (8, 30, 6, CR, (1, 2, 3, 4, 5)), (0, 32, 7, BL if not back else CR, (1, 2, 3, 4, 5))): shard(C, r_, P((x * .8, 9)), P((x * 1.25, 9 - l_)), w, st, .2)
    for x, y, h, r_ in ((-20, 6, 15, PK), (19, 7, 13, BL), (-11, 10, 10, BL), (10, 11, 11, PK)): shard(C, r_, P((x * .7, y)), P((x * 1.35, y - h)), 3.2, (1, 2, 3, 4, 5), .5)
    # the cradle: tall splinters that hold the eye like a claw holds a stone
    op = .16 + bloom * .34; cr_ = [(-1.25, 45, 7), (-.62, 53, 7.6), (.0, 57, 8), (.62, 53, 7.6), (1.25, 45, 7)]
    def splinter(a, l_, w, ramp, st, inw=0.0):
        q = add(ec, rot((math.sin(a) * 23, 20 - math.cos(a) * 10), lean)); aa = a * (.78 + op) - inw; m1 = add(q, (math.sin(aa) * l_ * .55, -math.cos(aa) * l_ * .55)); tp = add(m1, (math.sin(aa - a * .75) * l_ * .52, -math.cos(aa - a * .75) * l_ * .52)); C.paint(C.limb([q, m1], [w, w * .96]), ramp, steps=list(st[1:4]), mix=.3); shard(C, ramp, add(m1, (0, w * .4)), tp, w, st, .55)
    for a, l_, w in cr_: splinter(a, l_, w, CR if abs(a) > .7 else (BL if abs(a) > .3 else PK), (1, 1, 2, 3, 4) if not back else (1, 1, 2, 2, 3))
    r = 25.0
    if back:
        C.paint(C.ell(*ec, r + 3, r + 3), CR, steps=[1, 2, 3], mix=.4)
        for k, (a, d) in enumerate(((-2.4, 15), (-1.5, 17), (-.6, 15), (.3, 13), (1.6, 14), (2.7, 13), (0, 0))): q = add(ec, (math.cos(a) * d, math.sin(a) * d)); C.paint(C.poly([add(q, (math.cos(j * TAU_ / 6 + a) * 12.5, math.sin(j * TAU_ / 6 + a) * 12.5)) for j in range(6)]) & C.ell(*ec, r + 3, r + 3), (CR, BL, CR, RT, CR, PK, BL)[k], steps=[(2, 3), (3, 4), (3, 4), (2, 3), (1, 2), (2, 3), (3, 4, 5)][k], mix=.15, flat=.5)
        C.flat(C.on(C.ell(*ec, r + 3, r + 3) & ~C.ell(ec[0], ec[1], r + 1.2, r + 1.2), CR), CR, 5) if glow > .7 else None
    else:
        eb = C.ell(*ec, r, r); C.paint(eb, EB, steps=[1, 2, 3, 4, 5, 6], mix=.4, pw=1.2)
        for k in range(9): a = TAU_ * k / 9 + .3; C.set(C.limb([add(ec, (math.cos(a) * r, math.sin(a) * r)), add(ec, (math.cos(a + .12) * r * .78, math.sin(a + .12) * r * .78)), add(ec, (math.cos(a - .1) * r * .62, math.sin(a - .1) * r * .62))], [.7, .55, .4]) & eb, 2, EB)
        lx, ly = look; lx = lx * 8 + (7.5 if side else 0); ly = ly * 7 + (1.5 if not side else 0); sq = math.sqrt(max(.25, 1 - (lx / r) ** 2)); ic = (ec[0] + lx, ec[1] + ly); ir = 14.5
        im = C.ell(ic[0], ic[1], ir * sq, ir) & eb; C.flat(C.ell(ic[0], ic[1], ir * sq + 1.2, ir + 1.2) & eb, INK, 0); U = (C.xx - ic[0]) / sq; V = C.yy - ic[1]; th = np.mod(np.arctan2(V, U) / TAU_ + spin, 1.0); rr = np.sqrt(U ** 2 + V ** 2)
        for k in range(8): sc = im & (th >= k / 8.0) & (th < (k + 1) / 8.0); I = fm['iris'][k % 4]; C.flat(sc, I, 2, glow=glow > .3 and not dead); C.flat(sc & (rr > ir * .74), I, 1, glow=glow > .3 and not dead); C.flat(sc & (rr < ir * .52), I, 3, glow=glow > .3 and not dead); C.flat(sc & (np.abs(np.mod(th * 8, 1.0)) < .09), INK, 0)
        pr = (2.2 + 4.6 * pupil); 
        if dead: C.flat(im, fm['iris'][0], 1); [C.flat(C.cap(add(ic, (-5, -5 * z)), add(ic, (5, 5 * z)), 1.2), INK, 0) for z in (-1, 1)]
        else:
            pm = (np.abs(U) / (pr * .72) + np.abs(V) / (pr * 1.35)) < 1; C.flat(pm & eb, INK, 0)
            if glow > .6: k_ = min(1.0, (glow - .5) * 1.6); C.flat(((np.abs(U) / (pr * .72 * k_) + np.abs(V) / (pr * 1.35 * k_)) < 1) & eb, LI, 1 if glow < .8 else 3, glow=True); C.flat(((np.abs(U) / (pr * .4 * k_) + np.abs(V) / (pr * .75 * k_)) < 1) & eb, LI, 4, glow=True)
        C.flat(C.ell(ec[0] - 9, ec[1] - 12, 4.4, 3.0, .5) & eb, EB, 6); C.flat(C.ell(ec[0] - 13, ec[1] - 6, 1.7, 1.5) & eb, EB, 6)
        if crackd: [C.flat(C.limb([add(ec, q) for q in L_], [.8, .7, .5]) & eb, INK, 0) for L_ in (((-22, -4), (-10, -8), (-4, -18)), ((-10, -8), (-6, 2), (-14, 12)), ((22, 6), (12, 8), (6, 18)))[:int(1 + crackd * 2)]]
        # lids of cut crystal, one from above and one from below
        for sg, ramp in ((-1, CR), (1, RT)):
            sh = min(1.0, shut + (.16 if sg < 0 else .10)) if not hurt else .7; y0 = ec[1] + sg * (r + 2.5) * (1 - sh); lid = C.ell(*ec, r + 3.2, r + 3.2) & ((C.yy - y0 - (np.abs(C.xx - ec[0]) * .24 - 2.0) * -sg * -1) * sg > 0)
            if lid.any():
                C.paint(lid, ramp, steps=[2, 3, 4], mix=.25, flat=.5)
                for k in range(6): x = ec[0] - 25 + k * 10; C.set(lid & C.poly([(x, ec[1]), (x + 5, ec[1] + sg * 40), (x + 9, ec[1] + sg * 40), (x + 7, ec[1])]), 5 if (k % 2 == 0) == (sg < 0) else 2, ramp)
                C.set(lid & ((C.yy - y0 - (np.abs(C.xx - ec[0]) * .24 - 2.0) * -sg * -1) * sg < 1.7), 6 if sg < 0 else 5, ramp)
                if shut > .9 and glow > .5: C.flat(C.ell(*ec, r + 2, r + 2) & (np.abs(C.yy - ec[1] - (np.abs(C.xx - ec[0]) * .24 - 2.0) * 1) < 1.1), LI, 2 if glow < .8 else 4, glow=True)
    for a, l_, w in ((-1.62, 36, 6.6), (1.62, 36, 6.6)): splinter(a, l_, w, BL if a < 0 else PK, (1, 2, 3, 4, 5))
    if back: [splinter(a, l_, w, r_, (2, 3, 4, 5, 6)) for a, l_, w, r_ in ((-.9, 34, 7, CR), (.9, 34, 7, CR), (0, 38, 8, BL))]
    else: [splinter(a, l_, w, r_, (2, 3, 4, 5, 6)) for a, l_, w, r_ in ((-2.25, 20, 6, CR), (2.25, 20, 6, CR))]
    if flash and not back:                                            # the light as it goes
        ic = (ec[0] + (15.5 if side else 0) + look[0] * 8, ec[1] + look[1] * 7); 
        for k in range(8): a = TAU_ * k / 8; l_ = (26 if k % 2 == 0 else 13) * flash; C.flat(C.poly([add(ic, rot((0, 2.2), a)), add(ic, rot((l_, 0), a)), add(ic, rot((0, -2.2), a))]), LI, 3 if k % 2 == 0 else 1, glow=True)
        C.flat(C.ell(*ic, 5.5 * flash, 5.5 * flash), LI, 4, glow=True)
    if not dead: stones(True)
    else: [shard(C, (PK, BL, CR)[k % 3], (cx - 46 + k * 23, G - 2), (cx - 40 + k * 23, G - 9), 3.4, (2, 3, 4, 5, 6), .45) for k in (0, 1, 4)]
    if dust: dust_(C, fm['dust'], cx + bx, 38, dust, 8)
    C.op &= C.yy < G
    return C.image()
DRAW['crystal'] = prism
def _prism_frames(fm):
    L = [dict(), dict(by=1.2, pupil=.85, orbit=.08), *[dict(gait=i / 8.0, orbit=i / 40.0) for i in (0, 2, 4, 6)], dict(shut=.45, pupil=.3, glow=.8, by=2, orbit=.05), dict(pupil=1.2, glow=1.0, flash=.8, lean=.08, bx=-3, bloom=.4), dict(hurt=True, lean=.14, shut=.6, by=2), dict(shut=.6, pupil=.15, glow=1.0, by=4), dict(pupil=.8, glow=.6, lean=.03), dict(view='front', gait=0), dict(view='front', gait=.5, orbit=.1), dict(view='back', gait=0), dict(view='back', gait=.5, orbit=.1), *[dict(gait=i / 8.0, orbit=i / 40.0) for i in (1, 3, 5, 7)], dict(view='front', gait=.25, orbit=.05), dict(view='back', gait=.25, orbit=.05), dict(view='front', shut=.5, pupil=.3, glow=.9, by=3), dict(view='front', pupil=1.2, glow=1.0, flash=.9, bloom=.4), dict(view='back', by=3, glow=.9), dict(view='back', glow=1.0, bloom=.5)]
    return [prism(fm, **k) for k in L]
FRAMES['crystal'] = _prism_frames
def _prism():
    A = {}; F = lambda **k: dict(F_, **k); B = lambda **k: dict(B_, **k); n4 = range(4)
    A['focus'] = dict(s=[dict(shut=.25, pupil=.6, glow=.6, by=1, orbit=.03), dict(shut=.45, pupil=.3, glow=.85, by=3, orbit=.10, lean=-.03), dict(shut=.60, pupil=.12, glow=1.0, by=4, orbit=.20, lean=-.05), dict(shut=.58, pupil=.16, glow=1.0, by=4, orbit=.24, lean=-.05)], f=[F(shut=.3, pupil=.5, glow=.7, by=1), F(shut=.55, pupil=.15, glow=1.0, by=4, orbit=.1)], b=[B(by=1, glow=.7), B(by=4, glow=1.0, orbit=.1)])
    A['blink'] = dict(s=[dict(pupil=1.3, glow=1.0, flash=1.1, lean=.10, bx=-4, bloom=.5), dict(pupil=1.0, glow=1.0, flash=.6, lean=.08, bx=-3, bloom=.35), dict(pupil=.9, glow=.7, lean=.03)], f=[F(pupil=1.3, glow=1.0, flash=1.1, bloom=.5), F(pupil=1.0, glow=1.0, flash=.5, bloom=.3), F(pupil=.9, glow=.7)], b=[B(glow=1.0, bloom=.6, by=-1), B(glow=.8, bloom=.3)], t=[.06, .07, .08])
    A['stare'] = dict(s=[dict(pupil=(.5, .62)[i % 2], glow=1.0, flash=(.75, .55, .85, .6)[i], bloom=.55 + .1 * (i % 2), lean=.05, bx=(-2, -3)[i % 2], spin=i / 16.0, orbit=i / 20.0) for i in n4], f=[F(pupil=(.5, .62)[i % 2], glow=1.0, flash=(.75, .55, .85, .6)[i], bloom=.6, spin=i / 16.0, orbit=i / 20.0) for i in n4], b=[B(glow=1.0, bloom=.6 + .1 * (i % 2), orbit=i / 20.0) for i in n4], loop=14)
    A['gather'] = dict(s=[dict(shut=.5, glow=.6, by=2, orbit=.1, pupil=.5), dict(shut=.95, glow=.7, by=4, orbit=.25), dict(shut=1.0, glow=.9, by=6, orbit=.45), dict(shut=1.0, glow=1.0, by=6, orbit=.6, bloom=.1)], f=[F(shut=.5, glow=.6, by=2, orbit=.1), F(shut=1.0, glow=.7, by=4, orbit=.25), F(shut=1.0, glow=1.0, by=6, orbit=.45)], b=[B(by=2, orbit=.1), B(by=5, orbit=.3, glow=1.0)])
    A['burst'] = dict(s=[dict(pupil=1.5, glow=1.0, flash=1.5, bloom=1.0, by=-3, orbit=.1), dict(pupil=1.3, glow=1.0, flash=.9, bloom=.8, by=-2, orbit=.15), dict(pupil=1.0, glow=.8, bloom=.4, orbit=.2)], f=[F(pupil=1.5, glow=1.0, flash=1.5, bloom=1.0, by=-3), F(pupil=1.3, glow=1.0, flash=.9, bloom=.8, by=-2, orbit=.1), F(bloom=.4, glow=.8, orbit=.15)], b=[B(glow=1.0, bloom=1.0, by=-3), B(glow=1.0, bloom=.6, by=-1, orbit=.1)], t=[.07, .09, .1])
    A['roll'] = dict(s=[dict(spin=i / 8.0, pupil=.4, glow=1.0, bloom=.8, look=(math.cos(TAU_ * i / 8) * .5 - .5, math.sin(TAU_ * i / 8) * .8), orbit=i / 40.0) for i in range(8)], f=[F(spin=i / 8.0, pupil=.4, glow=1.0, bloom=.8, look=(math.cos(TAU_ * i / 8), math.sin(TAU_ * i / 8)), orbit=i / 40.0) for i in range(8)], b=[B(glow=1.0, bloom=.8, orbit=i / 20.0) for i in n4], loop=12)
    A['grow'] = dict(s=[dict(by=2, reach=.2, look=(0, .6), glow=.6), dict(by=5, reach=.6, look=(-.2, 1.0), glow=.8, shut=.2, dust=1), dict(by=8, reach=1.0, look=(-.3, 1.0), glow=1.0, shut=.3, dust=2), dict(by=8, reach=1.1, look=(-.3, 1.0), glow=1.0, shut=.35, dust=3)], f=[F(by=2, look=(0, .6)), F(by=7, look=(0, 1.0), glow=1.0, shut=.3, dust=2)], b=[B(by=2), B(by=7, dust=2)])
    A['hop'] = dict(s=[dict(by=8, shut=.3, orbit=.0), dict(by=-4, bloom=.5, orbit=.1, pupil=1.2, roots={0: (44, 126), 1: (92, 126), 2: (58, 130), 3: (80, 130), 4: (69, 126)}), dict(by=-5, bloom=.6, orbit=.2, pupil=1.2, roots={0: (46, 128), 1: (90, 128), 2: (58, 132), 3: (80, 132), 4: (69, 128)}), dict(by=-3, bloom=.3, orbit=.3)], f=[F(by=8, shut=.3), F(by=-4, bloom=.5, roots={0: (50, 127), 1: (94, 127), 2: (62, 131), 3: (84, 131), 4: (71, 127)}), F(by=-3, bloom=.3, orbit=.2)])
    A['bound'] = dict(s=[dict(by=11, shut=.6, dust=2, orbit=.3), dict(by=6, shut=.3, orbit=.36), dict(by=2, orbit=.4)], f=[F(by=10, shut=.6, dust=2), F(by=3, shut=.2)], t=[.10, .11, .12])
    A['wake'] = dict(s=[dict(shut=1.0, by=10, glow=.1), dict(shut=1.0, by=10, glow=.7, orbit=.05), dict(shut=1.0, by=7, glow=1.0, orbit=.15, dust=2), dict(shut=.7, by=4, glow=.7, pupil=.4, orbit=.25, look=(-1.4, 0)), dict(shut=.3, by=2, glow=.6, pupil=.7, orbit=.3, look=(-1.4, .2)), dict(shut=.3, by=1, pupil=.8, orbit=.35, look=(.2, 0)), dict(pupil=1.4, glow=1.0, flash=1.3, bloom=1.0, by=-3, orbit=.4), dict(pupil=1.3, glow=1.0, flash=.9, bloom=.9, by=-2, orbit=.45), dict(pupil=1.0, glow=.7, bloom=.4, orbit=.5)])
    A['shine'] = dict(s=[dict(pupil=1.4, glow=1.0, flash=1.2, bloom=1.0, by=-2, spin=.0, orbit=.1), dict(pupil=1.2, glow=1.0, flash=.8, bloom=.9, by=-1, spin=.06, orbit=.15)], f=[F(pupil=1.4, glow=1.0, flash=1.2, bloom=1.0, by=-2), F(pupil=1.2, glow=1.0, flash=.8, bloom=.9, by=-1, spin=.06, orbit=.05)], b=[B(glow=1.0, bloom=1.0, by=-2), B(glow=.9, bloom=.8, by=-1, orbit=.05)], loop=10)
    A['daze'] = dict(s=[dict(by=8, shut=.35, pupil=1.4, glow=.1, crackd=.6, lean=(.10, .04, -.04, .04)[i], look=((-1.2, -.6), (-.4, .6), (.2, .2), (-.6, -.5))[i], orbit=i * .02) for i in n4], loop=4)
    A['spent'] = dict(s=[dict(by=5, shut=.45, pupil=.8, glow=.1, look=(0, .5)), dict(by=7, shut=.62, pupil=.7, glow=.1, look=(0, .7), orbit=.03), dict(by=6, shut=.5, pupil=.8, glow=.1, look=(0, .6), orbit=.06)], f=[F(by=5, shut=.45, look=(0, .5)), F(by=7, shut=.62, look=(0, .7), orbit=.03)], loop=3)
    A['fall'] = dict(s=[dict(pupil=1.6, glow=1.0, flash=1.4, bloom=1.0, by=-4, crackd=.5, lean=.10), dict(pupil=1.2, glow=.7, flash=.5, bloom=.8, by=4, crackd=1.0, lean=-.12, hurt=False), dict(shut=.4, pupil=.6, glow=.1, by=14, crackd=1.0, lean=.2, dust=2, bloom=1.0), dict(shut=.5, dead=True, glow=0, by=24, crackd=1.0, lean=.34, dust=4, bloom=1.2), dict(shut=.62, dead=True, glow=0, by=26, crackd=1.0, lean=.36, bloom=1.25)], t=[.22, .16, .14, .2, 9.])
    return A, {'*': dict(w='focus', h='blink', s='wake', l='shine'), 'stare': dict(w='gather', h='stare', l='stare'), 'rings': dict(w='gather', h='burst'), 'bounce': dict(w='focus', h='blink'), 'wheel': dict(w='gather', h='burst', l='roll'), 'regrow': dict(w='grow', h='shine'), 'rouse': dict(w='gather', h='shine')}
ACTS['crystal'] = _prism


# ================================================================== Old Bristleback
FM['meadow'] = dict(fur=R(['ink:0', 'bark_dark:1', 'bark_dark:2', 'bark:2', 'bark:3', 'wood:3', 'wood_light:3']), dark=R(['ink:0', 'ink:1', 'bark_dark:0', 'bark_dark:1', 'bark_dark:2']), thorn=R(['ink:0', 'leaf_dark:0', 'leaf_dark:1', 'leaf_dark:2', 'leaf:3', 'reed:3']), moss=R(['ink:0', 'leaf:0', 'leaf:1', 'leaf:2', 'leaf:3']), flower=R(['ink:0', 'petal_violet:0', 'petal_violet:1', 'petal_violet:2', 'petal_violet:3', 'petal_violet:4']),
    ivory=R(['ink:1', 'bark_pale:1', 'bark_pale:3', 'salt:2', 'salt:4']), snout=R(['ink:0', 'clay:0', 'clay:2', 'cloth_pink:2', 'cloth_pink:3']), eye_=R(['ember:0', 'ember:2', 'fire:3', 'fire:4', 'fire:5']), wood=R(['ink:0', 'wood:1', 'wood:3', 'wood:4', 'wood_light:3']), steel=R(['ink:0', 'iron:2', 'steel:2', 'steel:3', 'steel:4']), dust=R(['ink:0', 'soil:2', 'dirt:2', 'dirt:4', 'sand:3']))


def thornrow(C, fm, pts, ln, a0, flare, wv, big=1.0):
    """The hedge that has grown along its back: thorns as long as swords, and thistles in flower between them."""
    n = len(pts)
    for i, q in enumerate(pts):
        t = i / (n - 1.0); l = ln * (.62 + .5 * math.sin(math.pi * min(1, t * 1.15 + .12))) * (1 + flare * .3); a = a0 + .5 * (t - .5) - flare * .16 + math.sin(wv + i * .8) * .04; e = add(q, (math.cos(a) * l, -math.sin(a) * l)); fl = i % 4 == 2
        if fl:
            e = add(q, (math.cos(a) * l * .86, -math.sin(a) * l * .86)); C.paint(C.limb([q, e], [1.8, 1.3]), fm['thorn'], steps=[1, 2, 3], mix=.2); C.paint(C.ell(e[0], e[1] + .6, 3.2 * big, 2.8 * big), fm['thorn'], steps=[2, 3, 4], mix=.3); [C.paint(C.tri(add(e, (j * 1.5 - 1.3, 0)), add(e, (j * 1.5 + 1.3, 0)), add(e, (j * 2.7 * big, (-6.4 + abs(j) * 1.2) * big))), fm['flower'], steps=[3, 4], mix=0) for j in (-1, 1, 0)]
        else: blade(C, fm['thorn'], add(q, (0, 3)), e, 3.2 * big)
def bristle(fm, view='side', head=0.0, up=0.0, jaw=0.0, glow=.5, hurt=False, dead=False, dust=0, flare=0.0, tail=0.0, clod=0.0, sway=0.0, breath=0.0, **p):
    """Old Bristleback: a boar as big as a hay cart. The hedge on its back is its own; the broken spear is not. head: down; up: tossed up; clod: earth on its tusks."""
    C = Canvas(S); FU, DK, TH, MO, IV, SN, EY = (fm[k] for k in ('fur', 'dark', 'thorn', 'moss', 'ivory', 'snout', 'eye_'))
    if view != 'side': return bristle_front(fm, C, view == 'back', head, up, jaw, glow, hurt, dust, flare, sway, clod, breath, **p)
    P, tl, ft, wv = four(p, (92, 38, 84, 32), None, None, (8.0, 7.0), (24.0, 18.0)); rn = p.get('run') is not None
    if rn: head = max(head, .5); flare = max(flare, .5)
    hump, mid, rump = P((16, -12)), P((-6, 0)), P((-26, 6)); C.body_light(C.limb([rump, mid, hump], [18, 22, 28]) | C.limb([hump, P((42, 2))], [20, 14]), flat=.2, top=.35)
    leg4(C, FU, P((-22, 12)), ft[1][0], False, (14, 13, 11), (10, 6.0, 4.0), far=True, hoof=DK, fold=ft[1][1]); leg4(C, FU, P((22, 10)), ft[0][0], True, (17, 15, 7), (10, 6.0, 4.2), far=True, hoof=DK, fold=ft[0][1])
    tq = [P((-42, -2)), P((-49, -4 - tail * 5)), P((-52, 2 - tail * 9)), P((-48, 5 - tail * 9)), P((-46, 0 - tail * 7))]; C.paint(C.limb(tq, [3.4, 2.6, 2.4, 2.0, 1.4]), FU, steps=[2, 3], mix=.2)
    thornrow(C, fm, [lerp(P((26, -34)), P((-4, -32)), t / 5.0) if t < 6 else lerp(P((-4, -32)), P((-40, -8)), (t - 5) / 6.0) for t in range(12)], 21, 2.05 + tl * .6, flare, wv)
    spq = P((-12, -20)); se = P((-26, -46)); C.paint(C.limb([spq, se], [1.6, 1.5]), fm['wood'], steps=[2, 3, 4], mix=.2); C.paint(C.poly([add(se, (-2, 1)), add(se, (-3.6, -4)), add(se, (0, -2.4)), add(se, (2.4, -5)), add(se, (2, 1))]), fm['wood'], steps=[3, 4], mix=0)
    body = C.limb([rump, mid, hump], [18, 22, 28]); C.paint(body, FU, steps=[1, 2, 3, 4, 5], mix=.55, pw=1.1)
    U = (C.xx - P((0, 0))[0]) * math.cos(tl) - (C.yy - P((0, 0))[1]) * math.sin(tl); V = (C.xx - P((0, 0))[0]) * math.sin(tl) + (C.yy - P((0, 0))[1]) * math.cos(tl)
    C.paint(body & (V < -22 - (U - 10) * .02 * np.sign(U - 10) * np.abs(U - 10) * .30 + np.sin(U * .55) * 2.4), MO, steps=[1, 2, 3, 4], mix=.5, edge=False)
    for u, v, l in ((-30, 0, 5), (-22, 8, 6), (-24, -6, 5), (-12, 2, 6), (-14, 12, 6), (-3, -6, 5), (0, 8, 6), (10, -12, 6), (12, 4, 6), (20, -4, 5), (24, 10, 5)): a = P((u, v)); b = P((u - l - 2, v + 3.4)); m = C.limb([a, lerp(a, b, .6), b], [1.4, 1.1, .5]) & body; C.flat(m, FU, 2 if v > 1 else 3); C.flat(C.cap(add(a, (0, -1.6)), add(b, (2, -1.6)), .5) & body, FU, 4 if v > 1 else 5)
    leg4(C, FU, P((-24, 13)), ft[3][0], False, (15, 13, 11), (13.5, 7.4, 4.6), hoof=DK, fold=ft[3][1], steps=[1, 2, 3, 4])
    # the head: a wedge as long as a man's arm, carried low
    nk = add(P((30, -6)), rot((8, 6 + head * 7 - up * 9), tl * .5)); hd = tl * .5 - .30 - head * .52 + up * .80; H = lambda o: add(nk, rot(o, hd)); J = lambda o: H(add((2, 8), rot((o[0] - 2, o[1] - 8), -jaw * .6)))
    neck = C.limb([P((14, -8)), nk], [26, 17]); C.paint(neck, FU, steps=[1, 2, 3, 4, 5], mix=.5)
    for k in range(6): a = lerp(P((8, 10)), P((26, 14)), k / 5.0); C.paint(C.limb([a, add(a, (-1 + math.sin(wv + k) * .8, 9 + (k % 2) * 3))], [2.8, .7]), FU, steps=[1, 2], mix=.2)      # the shag under its throat
    leg4(C, FU, P((18, 12)), ft[2][0], True, (17, 15, 7), (13, 7.2, 4.8), hoof=DK, fold=ft[2][1], steps=[1, 2, 3, 4])
    C.paint(C.poly([H(q) for q in ((-6, -10), (-10, -23), (-2, -22), (3, -10))]), FU, steps=[1, 2], mix=.2)
    if jaw > .05: C.flat(C.blob([H((0, 6)), H((28, 4)), J((26, 7)), J((2, 9))], 1), SN, 0)
    low = C.blob([J(q) for q in ((-6, 4), (10, 6), (27, 5), (28, 9), (12, 13), (-6, 11))], 2); C.paint(low, FU, steps=[1, 2, 3], mix=.4)
    for a, k in ((20, .74), (0, 1.0)):                                # tusks: a small pair behind a great pair
        b = J((22 if a == 0 else 16, 7)); C.paint(C.limb([b, add(b, rot((6 * k, -1), hd)), add(b, rot((9 * k, -8 * k), hd)), add(b, rot((7 * k, -17 * k), hd))], [3.4 * k, 3.1 * k, 2.4 * k, .7]), IV, steps=[2, 3, 4], mix=.3)
    hm = C.blob([H(q) for q in ((-14, -6), (-4, -14), (8, -12), (22, -5), (32, -4), (34, 3), (28, 7), (8, 8), (-10, 9))], 2); C.paint(hm, FU, steps=[1, 2, 3, 4, 5], mix=.5, pw=1.1)
    sn = H((32, .5)); C.paint(C.ell(sn[0], sn[1], 4.0, 6.0, -hd), SN, steps=[2, 3, 4], mix=.35); [C.flat(C.ell(*H((32.6, y)), 1.0, 1.5, -hd), SN, 0) for y in (-1.8, 2.4)]
    e = H((6, -5)); C.paint(C.limb([add(e, (-5, -4)), add(e, (5, -3))], [2.8, 2.0]), FU, steps=[2, 3], mix=.2)
    if dead: [C.flat(C.cap(add(e, (-2.4, -1.6 * z + .6)), add(e, (2.4, 1.6 * z + .6)), .7), INK, 0) for z in (-1, 1)]
    elif hurt: C.flat(C.cap(add(e, (-2.6, 1)), add(e, (2.6, .2)), .9), INK, 0)
    else: C.flat(C.ell(e[0], e[1] + 1, 3.0, 2.2, .2), INK, 0); C.flat(C.ell(e[0] + .4, e[1] + 1, 2.0, 1.5, .2), EY, 2 if glow < .8 else 3, glow=True); C.flat(C.ell(e[0] + 1, e[1] + .6, .8, .8), EY, 4, glow=True)
    for k in range(3): a = H((12 + k * 3.4, -9 + k * 1.6)); C.set(C.cap(a, add(a, rot((-2.4, 9), hd)), .7) & hm, 5, FU); C.set(C.cap(add(a, (.9, 0)), add(a, rot((-1.5, 9), hd)), .4) & hm, 1, FU)      # three old claw marks
    b0 = H((-9, -8)); er = lambda o: add(b0, rot(o, tl * .5 + (.5 if hurt else 0) + up * .3 - head * .12)); ear = C.blob([er(q) for q in ((-5, 2), (-8, -8), (-9, -19), (-1, -13), (4, -3), (1, 3))], 1); C.paint(ear, FU, steps=[2, 3, 4, 5], mix=.3); C.flat(C.blob([er(q) for q in ((-3, 0), (-5, -8), (-6.6, -14), (-1.4, -10), (1, -3))], 1) & ear, SN, 2)
    if clod: 
        q = J((34, -6)); r = np.random.RandomState(4); [C.paint(C.ell(q[0] + (r.rand() - .5) * 14 * clod, q[1] - r.rand() * 12 * clod, 2 + r.rand() * 4 * clod, 1.8 + r.rand() * 3 * clod), fm['dust'], steps=[1, 2, 3], mix=.4) for _ in range(6)]; C.paint(C.ell(q[0], q[1], 7 * clod, 5.4 * clod), fm['dust'], steps=[1, 2, 3], mix=.4); [blade(C, MO, add(q, (j * 3, -3)), add(q, (j * 4.4, -10 * clod)), 1.4, glint=False) for j in (-1, 0, 1)]
    if breath: [C.flat(C.ell(sn[0] + 4 + k * 4.4 * breath, sn[1] + 3 + (k % 2) * 2, 2.6 - k * .5, 1.9 - k * .3) & ~C.op.copy(), fm['ivory'], 4 - k // 2) for k in range(4)]
    if dust: dust_(C, fm['dust'], 62 + p.get('bx', 0.0), 38, dust, 8)
    C.op &= C.yy < G; top_light(C, [FU, MO])
    return C.image()
def bristle_front(fm, C, back, head, up, jaw, glow, hurt, dust, flare, sway, clod, breath, by=0.0, bx=0.0, gait=None, run=None, rear=0.0, kick=0.0, **_):
    FU, DK, TH, MO, IV, SN, EY = (fm[k] for k in ('fur', 'dark', 'thorn', 'moss', 'ivory', 'snout', 'eye_')); ph = run if run is not None else (gait or 0.0); wv = 6.283 * ph; cx = 72 + sway * 3
    if gait is not None: by += 1.2 * math.cos(wv * 2); cx += 1.8 * math.sin(wv)
    if run is not None: by += -2 - 3 * math.sin(wv); head = max(head, .5); flare = max(flare, .5)
    by -= rear * 12; C.body_light(C.ell(cx, 84 + by, 31, 32), flat=.2, top=.35)
    def legs(fore):
        near = fore != back
        for sg in (-1, 1):
            lift = 0.0
            if gait is not None: _, lift = step(gait - (.25 if fore else 0) - (.5 if sg > 0 else 0), 9, .62, 7)
            if run is not None: _, lift = step(run - (.46 if fore else 0) - (.12 if sg > 0 else 0), 9, .3, 17)
            if rear and fore: lift = max(lift, (28 if sg > 0 else 22) * rear)
            if kick and not fore: lift = max(lift, 26 * kick)
            dx = 17 if near else 15; y = G - 2 - lift - (0 if near else 4); top = (cx + sg * dx, 100 + by); kn = (cx + sg * (dx + 1), (top[1] + y) / 2); C.paint(C.limb([top, kn, (72 + sg * (dx + 1), y - 2)], [10.4, 6.6, 5.0]) & (C.yy < G - 1), FU, steps=[1, 2, 3, 4] if near else [1, 1, 2], mix=.35); C.paint(C.ell(72 + sg * (dx + 1), y - .5, 5.6, 3.4) & (C.yy < G - 1), DK, steps=[2, 3, 4], mix=.2); C.set(C.cap((72 + sg * (dx + 1), y - 3), (72 + sg * (dx + 1), y + 2), .5) & C.op, 0, DK)
    legs(back); top_ = 52 + by
    if not back: thornrow(C, fm, [(cx - 22 + i * 4.4, top_ + 5 + abs(i - 5) * 1.7) for i in range(11)], 19, 1.57, flare, wv)
    body = C.blob([(cx - 24, top_ + 14), (cx - 12, top_ + 1), (cx + 12, top_ + 1), (cx + 24, top_ + 14), (cx + 30, 86 + by), (cx + 25, 107 + by), (cx, 113 + by), (cx - 25, 107 + by), (cx - 30, 86 + by)], 3); C.paint(body, FU, steps=[1, 2, 3, 4, 5], mix=.55, pw=1.1); C.paint(body & (C.yy < top_ + 14 + np.abs(C.xx - cx) * .34 + np.sin(C.xx * .6) * 2), MO, steps=[1, 2, 3, 4], mix=.5, edge=False)
    if back:
        for j in range(5): thornrow(C, fm, [(cx - 12 + j * 1.0 + i * 6 - j * .4, top_ + 8 + j * 8) for i in range(5)], 15 - j, 1.57, flare, wv + j, .9)
        rump = C.ell(cx, 98 + by, 25, 19); C.paint(rump, FU, steps=[1, 2, 3, 4, 5], mix=.5); C.set(C.cap((cx, 92 + by), (cx, 112 + by), .6) & rump, 1, FU); tq = [(cx, 90 + by), (cx + 6 + math.sin(wv), 86 + by), (cx + 9, 92 + by), (cx + 4, 95 + by)]; C.paint(C.limb(tq, [3, 2.4, 2.1, 1.3]), FU, steps=[2, 3, 4], mix=.2)
        for sg in (-1, 1): C.paint(C.poly([(cx + sg * 15, top_ + 8), (cx + sg * 27, top_ - 3), (cx + sg * 26, top_ + 12)]), FU, steps=[1, 2, 3], mix=.3)
        legs(False)
    else:
        legs(True); hy = 84 + by + head * 17 - up * 14 - rear * 4; H = lambda x, y: (cx + sway * 3 + x, hy + y); jy = jaw * 9
        for k in range(7): a = (cx - 18 + k * 6, 103 + by); C.paint(C.limb([a, add(a, (math.sin(wv + k), 9 + (k % 2) * 3))], [3, .7]), FU, steps=[1, 2], mix=.2)
        for sg in (-1, 1): ear = C.poly([H(sg * 11, -13), H(sg * 25, -23 + (7 if hurt else 0)), H(sg * 24, -10), H(sg * 15, -5)]); C.paint(ear, FU, steps=[2, 3, 4], mix=.3); C.flat(C.poly([H(sg * 14, -13), H(sg * 22, -19 + (7 if hurt else 0)), H(sg * 21, -11)]) & ear, SN, 2)
        if jaw > .05: C.paint(C.ell(*H(0, 21 + jy), 9, 6), FU, steps=[1, 2, 3], mix=.4); C.flat(C.ell(*H(0, 18 + jy * .6), 8, 2 + jy * .6), SN, 0)
        hm = C.blob([H(-17, -10), H(-8, -17), H(8, -17), H(17, -10), H(16, 6), H(11, 19), H(-11, 19), H(-16, 6)], 3); C.paint(hm, FU, steps=[1, 2, 3, 4, 5], mix=.5, pw=1.1)
        for sg in (-1, 1):
            C.paint(C.limb([H(sg * 9, 17 + jy * .5), H(sg * 16, 17 + jy * .5), H(sg * 20, 9 + jy * .5), H(sg * 18, -1 + jy * .5)], [3.4, 3.2, 2.4, .7]), IV, steps=[2, 3, 4], mix=.3); e = H(sg * 9, -3); C.paint(C.limb([H(sg * 4, -5), H(sg * 14, -9)], [2.6, 2.2]), FU, steps=[2, 3], mix=.2)
            if hurt: C.flat(C.cap(add(e, (-2.4, 0)), add(e, (2.4, 0)), .9), INK, 0)
            else: C.flat(C.ell(e[0], e[1], 2.8, 2.2), INK, 0); C.flat(C.ell(e[0], e[1], 1.9, 1.5), EY, 2 if glow < .8 else 3, glow=True); C.flat(C.ell(e[0], e[1] - .5, .8, .7), EY, 4, glow=True)
        C.paint(C.ell(*H(0, 13), 9.4, 7.0), SN, steps=[1, 2, 3, 4], mix=.35); [C.flat(C.ell(*H(sg * 3.6, 13), 1.5, 2.2), SN, 0) for sg in (-1, 1)]
        for k in range(3): C.set(C.cap(H(-7 + k * 3, -13), H(-5 + k * 3, -5), .7) & hm, 5, FU)
        if clod: C.paint(C.ell(*H(0, 24), 12 * clod, 6 * clod), fm['dust'], steps=[1, 2, 3], mix=.4); [blade(C, MO, H(j * 5, 22), H(j * 7, 12), 1.5, glint=False) for j in (-1, 0, 1)]
        if breath: [C.flat(C.ell(*H(sg * (9 + k * 4 * breath), 19 + k), 2.4 - k * .5, 1.8 - k * .3) & ~C.op.copy(), IV, 4 - k // 2) for sg in (-1, 1) for k in range(3)]
    if dust: dust_(C, fm['dust'], 72, 34, dust, 8)
    C.op &= C.yy < G; top_light(C, [FU, MO])
    return C.image()
DRAW['meadow'] = bristle
FRAMES['meadow'] = lambda fm: std_frames(lambda **k: bristle(fm, **k), dict(by=4, head=.5, flare=.5, bx=-3, breath=.6), dict(head=.25, up=.35, bx=-2, jaw=.4, glow=1.0), dict(rear=.12, up=.5, jaw=.6, hurt=True, bx=-3), dict(by=7, head=.75, flare=1.0, bx=-5, breath=1.0, glow=1.0), dict(head=.2, up=.1, bx=-1), dict(head=.6, by=4, flare=1.0, breath=1.0), dict(head=.1, up=.4, jaw=.6, by=2, glow=1.0), dict(by=4, flare=1.0), dict(by=2, flare=.4), dict(by=1, head=.06, breath=.4))
def _bristle():
    A = {}; F = lambda **k: dict(F_, **k); B = lambda **k: dict(B_, **k)
    A['paw'] = dict(s=[dict(by=3, head=.4, flare=.4, bx=-2), dict(by=5, head=.6, flare=.7, bx=-5, feet={2: (88, 128, .7)}, breath=.5), dict(by=6, head=.7, flare=.8, bx=-7, feet={2: (68, 138, .2)}, dust=2, breath=.9, glow=1.0), dict(by=6, head=.72, flare=.9, bx=-7, feet={2: (86, 126, .8)}, breath=.4, glow=1.0), dict(by=7, head=.78, flare=1.0, bx=-9, feet={2: (66, 138, .2)}, dust=3, breath=1.0, glow=1.0)], f=[F(by=3, head=.4, flare=.5), F(by=5, head=.6, flare=.9, breath=.6, glow=1.0), F(by=6, head=.7, flare=1.0, breath=1.0, glow=1.0)], b=[B(by=3, flare=.5), B(by=6, flare=1.0, dust=2)])
    A['run'] = dict(s=seq(8, lambda k: dict(run=k, head=.62, flare=.7, glow=1.0, tail=1.0)), f=seq(6, lambda k: F(run=k, head=.6, glow=1.0)), b=seq(6, lambda k: B(run=k)), loop=17)
    A['hook_w'] = dict(s=[dict(head=.5, by=4, bx=-3, flare=.3), dict(head=.95, by=7, bx=-7, flare=.6, pitch=-.05, glow=1.0), dict(head=1.05, by=8, bx=-8, flare=.7, pitch=-.06, glow=1.0)], f=[F(head=.6, by=3, flare=.4), F(head=1.0, by=6, flare=.8, glow=1.0)], b=[B(by=3, flare=.4), B(by=6, flare=.8)])
    A['hook'] = dict(s=[dict(head=.6, bx=3, by=3, glow=1.0), dict(up=.6, bx=6, by=0, jaw=.5, glow=1.0, pitch=.06), dict(up=1.0, bx=6, by=-1, jaw=.7, glow=1.0, pitch=.12), dict(up=.6, bx=3, jaw=.3, pitch=.05)], f=[F(head=.6, by=3), F(up=.9, jaw=.7, glow=1.0), F(up=.5, jaw=.3)], b=[B(by=2), B(by=-2, flare=.6)], t=[.04, .06, .12, .08])
    A['bunch'] = dict(s=[dict(by=3, head=.3, bx=2), dict(by=6, head=.6, bx=5, pitch=-.10, flare=.5), dict(by=7, head=.7, bx=6, pitch=-.13, flare=.6)], f=[F(by=3, head=.3), F(by=6, head=.7)], b=[B(by=3), B(by=6, flare=.6)])
    A['kick'] = dict(s=[dict(by=2, head=.7, bx=5, pitch=-.24, feet={1: (18, 112, .9), 3: (12, 114, .9)}, flare=.8, jaw=.4), dict(by=1, head=.75, bx=5, pitch=-.30, feet={1: (6, 104, .5), 3: (0, 107, .5)}, flare=1.0, jaw=.6), dict(by=3, head=.5, bx=3, pitch=-.12, feet={1: (24, 124, .6), 3: (18, 126, .6)}, flare=.6)], f=[F(by=1, head=.8, flare=.8), F(by=0, head=.9, flare=1.0)], b=[B(by=-2, kick=.6, flare=.8), B(by=-3, kick=1.0, flare=1.0), B(by=0, kick=.3)], t=[.05, .10, .10])
    A['root'] = dict(s=[dict(head=.7, by=5, bx=1, flare=.2), dict(head=1.15, by=8, bx=3, pitch=-.08, dust=1), dict(head=1.2, by=9, bx=6, pitch=-.09, dust=3, clod=.4)], f=[F(head=.8, by=4), F(head=1.2, by=7, clod=.6, dust=2)], b=[B(by=4), B(by=7, dust=2)])
    A['fling'] = dict(s=[dict(head=1.0, by=8, bx=5, clod=1.0, dust=2), dict(up=.5, by=2, bx=7, clod=1.1, jaw=.3, pitch=.05), dict(up=.95, by=0, bx=6, jaw=.6, pitch=.09), dict(head=.6, by=5, bx=4)], f=[F(head=1.0, by=6, clod=1.0), F(up=.7, clod=1.0, jaw=.4), F(up=.9, jaw=.6), F(head=.6, by=3)], b=[B(by=6), B(by=-1), B(by=3)], t=[.04, .06, .08, .08])
    A['rear'] = dict(s=[dict(by=4, head=.4, flare=.3, bx=-2), dict(rear=.32, up=.2, flare=.6, jaw=.3), dict(rear=.62, up=.35, flare=.9, jaw=.7, glow=1.0), dict(rear=.68, up=.4, flare=1.0, jaw=.8, glow=1.0)], f=[F(by=4, head=.4), F(rear=.6, up=.3, jaw=.4, flare=.7), F(rear=1.0, up=.5, jaw=.8, flare=1.0, glow=1.0)], b=[B(by=4), B(rear=.6, flare=.8), B(rear=1.0, flare=1.0)])
    A['stamp'] = dict(s=[dict(rear=.25, head=.4, bx=3, jaw=.5), dict(by=9, head=.75, bx=4, dust=3, pitch=-.05), dict(by=7, head=.65, bx=3, dust=5, flare=.5)], f=[F(rear=.4, jaw=.5), F(by=7, head=.7, dust=3), F(by=5, head=.6, dust=5)], b=[B(rear=.3), B(by=6, dust=3), B(by=4)], t=[.05, .12, .12])
    A['hop'] = dict(s=[dict(by=9, head=.6, flare=.6, bx=-3), dict(run=.30, pitch=.22, by=-2, up=.2), dict(run=.86, by=-5, pitch=.03, jaw=.5), dict(run=.45, pitch=-.16, by=-3, head=.4)], f=[F(by=8, head=.6), F(run=.25), F(run=.75, jaw=.6)], b=[B(by=8), B(run=.25), B(run=.75)])
    A['bound'] = dict(s=[dict(by=11, head=.8, dust=2, flare=1.0), dict(by=7, head=.5), dict(by=3, head=.2)], f=[F(by=8, head=.7, dust=2), F(by=3, head=.3)], t=[.09, .10, .10])
    low = {0: (100, 139), 1: (24, 139), 2: (94, 139), 3: (20, 139)}
    A['wake'] = dict(s=[dict(by=26, head=.5, feet=low, hurt=True), dict(by=25, head=.45, feet=low, hurt=True, breath=.7), dict(by=24, head=.3, feet=low, breath=.4), dict(by=12, head=.3, flare=.3, dust=2), dict(by=2, up=.2, flare=.6), dict(up=.8, jaw=.9, flare=1.0, by=-1, glow=1.0), dict(up=.95, jaw=1.1, flare=1.1, by=-1, glow=1.1), dict(up=.8, jaw=.9, flare=1.0, by=-1, glow=1.0), dict(head=.3, flare=.5, breath=1.0)])
    A['bellow'] = dict(s=[dict(up=.95, jaw=1.1, flare=1.1, by=-1, glow=1.1), dict(up=.8, jaw=.8, flare=1.0, by=1, glow=1.0)], f=[F(up=.8, jaw=1.1, flare=1.1, glow=1.1), F(up=.6, jaw=.8, flare=1.0, by=1, glow=1.0)], b=[B(flare=1.1), B(flare=.9, by=1)], loop=8)
    A['daze'] = dict(s=[dict(by=8, head=(.7, .55, .45, .55)[i], hurt=True, pitch=(-.05, .02, .04, .0)[i], jaw=.35, feet={0: (100, 139), 2: (92, 139)}) for i in range(4)], f=[F(by=6, head=.7, hurt=True, sway=(-1, 0, 1, 0)[i], jaw=.3) for i in range(4)], b=[B(by=6, sway=(-1, 0, 1, 0)[i]) for i in range(4)], loop=4)
    A['spent'] = dict(s=[dict(by=5, head=.6, jaw=.3, breath=.3), dict(by=8, head=.72, jaw=.55, breath=1.0), dict(by=6, head=.65, jaw=.4, breath=.6)], f=[F(by=4, head=.55, jaw=.3), F(by=7, head=.7, jaw=.6, breath=1.0)], b=[B(by=4), B(by=7)], loop=3)
    A['fall'] = dict(s=[dict(rear=.4, up=.8, jaw=1.1, hurt=True, flare=1.0), dict(by=8, up=.3, jaw=.8, hurt=True, pitch=-.06), dict(by=20, head=.3, jaw=.6, hurt=True, dust=2, feet=low), dict(by=28, head=.62, jaw=.35, dead=True, dust=4, feet=low, flare=-.4), dict(by=29, head=.68, jaw=.3, dead=True, feet=low, flare=-.6)], t=[.2, .15, .13, .2, 9.])
    return A, {'*': dict(w='hook_w', h='hook', r='run', s='wake', l='bellow'), 'charge': dict(w='paw', r='run'), 'kick': dict(w='bunch', h='kick'), 'clods': dict(w='root', h='fling'), 'stamp': dict(w='rear', h='stamp'), 'rouse': dict(w='rear', h='stamp')}
ACTS['meadow'] = _bristle


# ================================================================== the Broodmother
FM['forest'] = dict(chitin=R(['ink:0', 'obsidian:1', 'obsidian:2', 'ground_crystal:2', 'obsidian:3', 'obsidian:4', 'ground_crystal:6']), leg=R(['ink:0', 'obsidian:0', 'obsidian:1', 'obsidian:2', 'obsidian:3', 'obsidian:4']), mark=R(['magic_red:0', 'magic_red:1', 'petal_red:2', 'magic_red:2', 'magic_red:3', 'petal_white:4']), hair=R(['ink:0', 'bark_dark:1', 'bark:2', 'bark:4', 'bark_pale:3']), silk=R(['snow:3', 'snow:4', 'snow:5', 'snow:6', 'snow:7']), venom=R(['ink:0', 'leaf:2', 'magic_green:1', 'magic_green:2', 'magic_green:3']), dust=R(['ink:0', 'soil:2', 'dirt:2', 'dirt:4', 'sand:3']))


def sleg(C, fm, hip, foot, arch, near=True, k=1.0, side=1):
    """One leg: out of the body, up to a knee above it, and down on a point; hairy, with a red band where it bends the second time."""
    LG, MK = fm['leg'], fm['mark']; st = [1, 2, 3, 4] if near else [1, 1, 2]; kn = (lerp(hip, foot, .46)[0] + side * 3, min(hip[1], foot[1]) - arch); up_ = foot[1] < hip[1] - 14
    if up_: kn = add(lerp(hip, foot, .50), (-side * 5, -7))                          # held up: out of the body, bent once, and pointing at you
    an = lerp(kn, foot, .50 if up_ else .60); an = (an[0] + side * (-1.5 if up_ else 3.4), an[1] - (3 if up_ else 1))
    for i, t in enumerate((.25, .5, .75)): q = lerp(kn, an, t); blade(C, LG, q, add(q, (side * 5, -3.4)), 1.2, far=not near, glint=False)
    m = C.limb([hip, lerp(hip, kn, .5), kn], [4.8 * k, 4.6 * k, 3.6 * k]); C.paint(m, LG, steps=st, mix=.35); C.paint(C.limb([kn, an], [3.5 * k, 2.6 * k]), LG, steps=st, mix=.35); C.paint(C.limb([an, foot], [2.3 * k, .8]) & (C.yy < G), LG, steps=st, mix=.3)
    C.paint(C.ell(*kn, 3.9 * k, 3.7 * k), LG, steps=st[1:], mix=.3); C.flat(C.ell(*an, 2.8 * k, 2.6 * k) & C.op, MK, 3 if near else 1, glow=near); C.flat(C.ell(an[0] - .8, an[1] - .8, 1.0, .9) & C.op, MK, 4 if near else 2, glow=near)
def brood(fm, view='side', lean=0.0, sac=0.0, fangs=.15, reach=None, gather=0.0, hurt=False, dead=False, dust=0, silk=0.0, thread=0.0, glow=.6, look=0.0, drip=0.0, swell=0.0, curl=0.0, sway=0.0, **p):
    """The Broodmother: a spider the size of a cart, a red hourglass burning on a sack as big as a door, and her youngest riding on it. reach: {near leg: (foot x, y, arch)};
    gather: the legs drawn in under her; sac: her hind part lifted (up) or let down (below nought); silk: a thread out behind; thread: a thread she hangs by; curl: dead."""
    C = Canvas(S); CH, LG, MK, HA, SI = (fm[k] for k in ('chitin', 'leg', 'mark', 'hair', 'silk')); gait, rn = p.get('gait'), p.get('run'); by, bx = p.get('by', 0.0), p.get('bx', 0.0); ph = rn if rn is not None else gait; wv = 6.283 * (ph or 0)
    if ph is not None: by += (1.2 if rn is None else 2.2) * math.cos(wv * 2)
    if view != 'side': return brood_front(fm, C, view == 'back', sac, fangs, reach, gather, hurt, dust, silk, thread, glow, ph, rn is not None, by, bx, swell, sway, lean)
    c0 = (80 + bx, 92 + by); P = lambda o: add(c0, rot(o, lean)); sa = lean * .7 + sac * .55; ab = add(P((-10, -5)), rot((-25, -9), sa)); hd = P((20, 2)); C.body_light(C.ell(*ab, 32, 27) | C.ell(*c0, 18, 13), flat=.15, top=.35)
    if thread: C.flat(C.box(ab[0] - 1, -70, ab[0] + 1, ab[1] - 20) if hasattr(C, 'box') else C.cap((ab[0], -70), (ab[0], ab[1] - 20), .8), SI, 3)
    N_ = [(127, G - 2, 40), (105, G - 1, 46), (55, G - 1, 46), (24, G - 2, 40)]; F_a = [(119, G - 6, 38), (97, G - 6, 42), (63, G - 6, 42), (38, G - 6, 38)]
    def feet(L, near):
        out = []
        for i, (x, y, a) in enumerate(L):
            x += bx * .3; h = 0
            if ph is not None: d, h = step(ph + (i % 2) * .5 + (0 if near else .5) + i * .06, 9 if rn is None else 15, .6 if rn is None else .5, 8 if rn is None else 12); x += d
            q = [x, y - h, a + by * -.2]
            if gather: g_ = add(c0, ((x - c0[0]) * .42, 26)); q = [q[0] + (g_[0] - q[0]) * gather, q[1] + (min(G - 2, g_[1]) - q[1]) * gather, q[2] - 8 * gather]
            if curl: g_ = add(c0, ((i - 1.5) * -9, -34)); q = [q[0] + (g_[0] - q[0]) * curl, q[1] + (g_[1] - q[1]) * curl, 10]
            if near and reach and i in reach: q = [reach[i][0], reach[i][1], reach[i][2] if len(reach[i]) > 2 else a]
            if not near and reach and i + 4 in reach: q = [reach[i + 4][0], reach[i + 4][1], reach[i + 4][2] if len(reach[i + 4]) > 2 else a]
            out.append(q)
        return out
    hips = [P((12, 2)), P((5, 5)), P((-4, 5)), P((-11, 2))]
    for i, q in enumerate(feet(F_a, False)): sleg(C, fm, add(hips[i], (2, -3)), q[:2], q[2], False, .92, 1 if i < 2 else -1)
    if silk:                                                          # a thread, or a cloud of it, from behind
        s0 = add(ab, rot((-31, 6), sa)); [C.paint(C.limb([s0, add(s0, (-6 * silk - k * 4, -8 + k * 7)), add(s0, (-16 * silk - (k % 2) * 6, -10 + k * 10))], [1.6, 1.1, .7]), SI, steps=[2, 3, 4], mix=.2) for k in range(4)]
    # the sack
    rx, ry = 31 * (1 + swell * .08), 25.5 * (1 + swell * .10); A = C.ell(*ab, rx, ry, sa * .8 + .18); C.paint(A, CH, steps=[1, 2, 3, 4, 5], mix=.55, pw=1.2); X = lambda o: add(ab, rot(o, sa * .8 + .18))
    for k in range(5): a = X((-22 + k * 10.5, 0)); C.set(C.limb([add(a, rot((3, -25), sa)), add(a, rot((-2, 0), sa)), add(a, rot((3, 25), sa))], [.6] * 3) & A, 1, CH)
    for k in range(26): r = np.random.RandomState(k); q = X(((r.rand() - .5) * 54, (r.rand() - .55) * 40)); C.set(C.cap(q, add(q, (-3, 2.4)), .5) & A, 5 if q[1] < ab[1] - 4 else 3, CH)
    X_ = X; X = lambda o: X_((o[0] - 6, o[1])); hg = C.poly([X(q) for q in ((-17, -9), (-4, -2.2), (9, -10), (9, 9), (-4, 2.2), (-17, 8))]) & A; C.flat(hg, MK, 1, glow=True); C.flat(hg & C.poly([X(q) for q in ((-15, -6.4), (-4, -.6), (7, -7), (7, 6), (-4, .6), (-15, 5.4))]), MK, 3 if glow > .4 else 2, glow=True)
    if glow > .8: C.flat(hg & C.poly([X(q) for q in ((-12, -3.4), (-4, 0), (5, -4), (5, 3), (-4, 0), (-12, 2.6))]), MK, 4, glow=True)
    X = X_
    for k in range(9): t = k / 8.0; q = X((-24 + 46 * t, -ry * math.sqrt(max(0, 1 - ((-24 + 46 * t) / rx) ** 2)) + 1)); blade(C, HA, add(q, (0, 2)), add(q, (-3 - 2 * (k % 2), -6 - (k % 3))), 1.3, glint=False)
    if not dead:                                                       # the youngest, holding on
        for k, (x, y) in enumerate(((-13, -21), (-3, -24), (7, -21), (14, -16), (-20, -15))): q = add(X((x, y)), (0, math.sin(wv * 2 + k * 2) * .8 - 1.4)); [C.flat(C.cap(add(q, (j * 1.6, 0)), add(q, (j * 4.4, 2.6 - abs(j) * .4)), .5), INK, 0) for j in (-1, -.5, .5, 1)]; C.paint(C.ell(*q, 3.2, 2.6), LG, steps=[2, 3, 4], mix=.3); C.flat(C.ell(q[0] + 1.6, q[1] - .4, .9, .8), MK, 4, glow=True)
    sp = X((-30, 4)); C.paint(C.ell(*sp, 5, 4.4, sa), CH, steps=[1, 2], mix=.3)
    # the front of her, and the near legs
    T_ = C.blob([P(q) for q in ((-15, -4), (-8, -13), (6, -13), (17, -6), (17, 6), (4, 12), (-10, 9))], 2); C.paint(T_, CH, steps=[1, 2, 3, 4, 5], mix=.5, pw=1.1); C.set(C.limb([P((-9, -9)), P((2, -5)), P((10, -9))], [.7] * 3) & T_, 1, CH)
    order = (3, 2, 1, 0); fN = feet(N_, True)
    for i in order: sleg(C, fm, hips[i], fN[i][:2], fN[i][2], True, 1.0, 1 if i < 2 else -1)
    # head: eight eyes, and what is under them
    H = lambda o: add(hd, rot(o, lean))
    for j, far in ((0, True), (1, False)):
        b = H((7 - (3 if far else 0), 6)); op = .35 + fangs * .9; k1 = add(b, rot((6, 7), lean + op * .8)); C.paint(C.limb([b, k1], [5.0, 4.0]), CH, steps=[1, 2, 3] if far else [2, 3, 4, 5], mix=.3); tp = add(k1, rot((1.5 - 3 * (1 - fangs), 12), lean + op * .7 * fangs)); blade(C, R(['ink:0', 'magic_red:0', 'magic_red:1', 'petal_red:3', 'petal_white:3', 'petal_white:4']), k1, tp, 3.0)
        if drip and not far: C.flat(C.ell(tp[0], tp[1] + 2 + drip * 4, 1.4, 2.0), fm['venom'], 3, glow=True)
    HD = C.ell(*H((3, 0)), 13, 11, lean); C.paint(HD, CH, steps=[2, 3, 4, 5, 6], mix=.5); [blade(C, HA, H((-5 + k * 3.4, -9)), H((-8 + k * 3.4, -15 - (k % 2) * 2)), 1.1, glint=False) for k in range(5)]
    for ex, ey, r in ((11, -2, 3.4), (4.5, -3.4, 3.2), (12.5, 4, 1.7), (7, 3.4, 1.6), (0, -7, 1.7), (6, -8.4, 1.6), (11, -7.4, 1.4), (-3, -2, 1.5)):
        q = H((ex + look, ey))
        if dead: C.set(C.ell(*q, r, r * .9), 1, CH); continue
        C.flat(C.ell(q[0], q[1], r + .9, r + .7), INK, 0)
        if hurt and r > 2: C.flat(C.cap(add(q, (-r * .7, .6)), add(q, (r * .7, .2)), .8), MK, 3); continue
        C.flat(C.ell(*q, r, r * .92), MK, 2 if glow < .8 else 3, glow=True); C.flat(C.ell(q[0] - r * .3, q[1] - r * .35, r * .42, r * .36), MK, 5, glow=True)
    if dust: dust_(C, fm['dust'], 72 + bx, 40, dust, 8)
    C.op &= C.yy < G; top_light(C, [CH])
    return C.image()
def brood_front(fm, C, back, sac, fangs, reach, gather, hurt, dust, silk, thread, glow, ph, running, by, bx, swell, sway, lean):
    CH, LG, MK, HA, SI = (fm[k] for k in ('chitin', 'leg', 'mark', 'hair', 'silk')); wv = 6.283 * (ph or 0); cx = 72 + sway * 4; by -= lean * 10
    ab = (cx, (64 if not back else 82) + by - sac * (4.5 if not back else 6)); ce = (cx, (96 if not back else 74) + by); C.body_light(C.ell(*ab, 33, 28), flat=.15, top=.35)
    if thread: C.flat(C.cap((cx, -70), (cx, ab[1] - 22), .8), SI, 3)
    def legs(which):
        for i in which:
            for sg in (-1, 1):
                x, y, a = 72 + sg * (60 - i * 9), G - 2 - i * 1.6, 40 - i * 2; h = 0
                if ph is not None: _, h = step(ph + (i % 2) * .5 + (.5 if sg > 0 else 0) + i * .06, 9, .6 if not running else .5, 9 if not running else 13)
                y -= h; hp = (cx + sg * (13 - i * .6), ce[1] - 2 + i * 3)
                if gather: x += (cx + sg * (22 + i * 3) - x) * gather; y += (min(G - 2, ce[1] + 30) - y) * gather
                key = i * 2 + (sg > 0)
                if reach and key in reach: x, y, a = reach[key]
                sleg(C, fm, hp, (x, y), a - 8, i in (0, 3), .95, sg)
    A = C.ell(*ab, 32 * (1 + swell * .08), 26 * (1 + swell * .1))
    def sack():
        C.paint(A, CH, steps=[1, 2, 3, 4, 5], mix=.55, pw=1.2)
        for k in range(4): C.set(C.limb([(cx - 31, ab[1] - 15 + k * 10), (cx, ab[1] - 9 + k * 10), (cx + 31, ab[1] - 15 + k * 10)], [.6] * 3) & A, 1, CH)
        for k in range(26): r = np.random.RandomState(k + 40); q = (cx + (r.rand() - .5) * 56, ab[1] + (r.rand() - .55) * 44); C.set(C.cap(q, add(q, (0, 3.4)), .5) & A, 5 if q[1] < ab[1] - 4 else 3, CH)
        y0 = ab[1] + (2 if back else -4); hg = C.poly([(cx - 9, y0 - 14), (cx + 9, y0 - 14), (cx + 2.4, y0), (cx + 9, y0 + 14), (cx - 9, y0 + 14), (cx - 2.4, y0)]) & A; C.flat(hg, MK, 1, glow=True); C.flat(hg & C.poly([(cx - 6.4, y0 - 12), (cx + 6.4, y0 - 12), (cx + .7, y0), (cx + 6.4, y0 + 12), (cx - 6.4, y0 + 12), (cx - .7, y0)]), MK, 3 if glow > .4 else 2, glow=True)
        for k in range(9): a = math.pi * (.12 + .76 * k / 8.0); q = (cx + math.cos(a) * 32, ab[1] - math.sin(a) * 26); blade(C, HA, q, add(q, (math.cos(a) * 4, -math.sin(a) * 7)), 1.3, glint=False)
        for k, (x, y) in enumerate(((-15, -21), (-5, -26), (7, -25), (17, -19))): q = (cx + x, ab[1] + y + math.sin(wv * 2 + k * 2) * .8); [C.flat(C.cap(add(q, (j * 1.6, 0)), add(q, (j * 4.4, 2.6)), .5), INK, 0) for j in (-1, 1)]; C.paint(C.ell(*q, 3.2, 2.6), LG, steps=[2, 3, 4], mix=.3); C.flat(C.ell(q[0] + (0 if back else -1), q[1] + .2, .8, .8), MK, 4, glow=True) if not back else None
    if back:
        C.paint(C.ell(ce[0], ce[1] - 13, 11, 9), CH, steps=[1, 2, 3], mix=.4); C.paint(C.ell(*ce, 19, 15), CH, steps=[1, 2, 3, 4], mix=.5); legs((0, 1, 2, 3)); sack(); C.paint(C.ell(cx, ab[1] + 24, 6, 5), CH, steps=[1, 2, 3], mix=.3)
        if silk: [C.paint(C.limb([(cx, ab[1] + 26), (cx + (k - 1.5) * 8, ab[1] + 34), (cx + (k - 1.5) * 16 * silk, ab[1] + 40 + (k % 2) * 6)], [1.6, 1.1, .7]) & (C.yy < G), SI, steps=[2, 3, 4], mix=.2) for k in range(4)]
    else:
        C.paint(C.limb([(cx, ab[1] + 16), ce], [11, 12]), CH, steps=[1, 2, 3], mix=.4); sack(); legs((3, 2, 1)); C.paint(C.ell(*ce, 19, 15), CH, steps=[1, 2, 3, 4, 5], mix=.5, pw=1.1); legs((0,)); hd = (cx, ce[1] + 5)
        for sg in (-1, 1): b = (cx + sg * 5, hd[1] + 7); k1 = add(b, (sg * (2 + fangs * 5), 8)); C.paint(C.limb([b, k1], [4.6, 3.8]), CH, steps=[2, 3, 4, 5], mix=.3); blade(C, R(['ink:0', 'magic_red:0', 'magic_red:1', 'petal_red:3', 'petal_white:3', 'petal_white:4']), k1, add(k1, (-sg * (4 - fangs * 4), 10)), 2.6)
        C.paint(C.ell(*hd, 14, 11), CH, steps=[2, 3, 4, 5, 6], mix=.5)
        for ex, ey, r in ((-5, 0, 3.3), (5, 0, 3.3), (-11, -2, 1.7), (11, -2, 1.7), (-7, -6.4, 1.6), (7, -6.4, 1.6), (-2.2, -7, 1.4), (2.2, -7, 1.4)):
            q = (hd[0] + ex, hd[1] + ey); C.flat(C.ell(q[0], q[1], r + .9, r + .7), INK, 0)
            if hurt and r > 2: C.flat(C.cap(add(q, (-r * .7, .4)), add(q, (r * .7, .4)), .8), MK, 3); continue
            C.flat(C.ell(*q, r, r * .92), MK, 2 if glow < .8 else 3, glow=True); C.flat(C.ell(q[0] - r * .3, q[1] - r * .35, r * .42, r * .36), MK, 5, glow=True)
    if dust: dust_(C, fm['dust'], 72, 42, dust, 8)
    C.op &= C.yy < G; top_light(C, [CH])
    return C.image()
DRAW['forest'] = brood
FRAMES['forest'] = lambda fm: std_frames(lambda **k: brood(fm, **k), dict(by=9, bx=-5, fangs=.7, lean=-.06, sac=.3, glow=1.0), dict(by=4, bx=2, fangs=1.0, lean=-.10, reach={0: (134, 122, 26), 1: (128, 134, 34)}, glow=1.0), dict(hurt=True, lean=.20, by=-4, fangs=.9), dict(by=13, bx=-7, fangs=1.0, sac=.5, glow=1.0), dict(by=3, fangs=.5), dict(by=8, fangs=.8, glow=1.0), dict(by=5, fangs=1.0, reach={0: (50, 134, 30), 1: (94, 134, 30)}, glow=1.0), dict(by=6, sac=.6), dict(by=2, sac=-.3), dict(by=1.2, fangs=.25, swell=.4))
def _brood():
    A = {}; F = lambda **k: dict(F_, **k); B = lambda **k: dict(B_, **k)
    A['crouch'] = dict(s=[dict(by=6, bx=-3, fangs=.4, sac=.2), dict(by=12, bx=-7, fangs=.8, sac=.4, lean=-.04, glow=1.0), dict(by=15, bx=-9, fangs=1.0, sac=.5, lean=-.05, glow=1.0)], f=[F(by=5, fangs=.5), F(by=11, fangs=1.0, sac=.4, glow=1.0)], b=[B(by=5), B(by=10, sac=.5, glow=1.0)])
    A['bite'] = dict(s=[dict(by=2, bx=6, lean=-.12, fangs=1.1, glow=1.0, reach={0: (136, 120, 24), 1: (128, 128, 30)}), dict(by=6, bx=9, lean=-.18, fangs=.1, glow=1.0, reach={0: (138, 138, 34), 1: (126, 139, 38)}), dict(by=5, bx=6, lean=-.10, fangs=.3, drip=.5)], f=[F(by=2, fangs=1.1, glow=1.0), F(by=7, fangs=.1, glow=1.0), F(by=5, fangs=.3)], b=[B(by=1), B(by=5, sac=-.2)], t=[.05, .09, .12])
    A['raise'] = dict(s=[dict(lean=.14, by=-3, fangs=.5, reach={0: (120, 84, 18), 4: (112, 78, 16)}), dict(lean=.30, by=-7, bx=-3, fangs=.9, glow=1.0, reach={0: (124, 52, 10), 4: (114, 46, 8), 1: (124, 128, 40)}), dict(lean=.34, by=-8, bx=-4, fangs=1.0, glow=1.0, reach={0: (126, 46, 8), 4: (116, 40, 6), 1: (124, 128, 40)})], f=[F(by=-3, fangs=.6), F(by=-6, fangs=1.0, glow=1.0, reach={0: (34, 52, 10), 1: (110, 52, 10)})], b=[B(by=-3), B(by=-6, glow=1.0, reach={0: (34, 48, 10), 1: (110, 48, 10)})])
    A['jab'] = dict(s=[dict(lean=.16, by=-2, fangs=.7, glow=1.0, reach={0: (142, 112, 14), 4: (120, 66, 12)}), dict(lean=.10, by=1, bx=3, fangs=.6, glow=1.0, reach={0: (150, 138, 20), 4: (118, 62, 12)}), dict(lean=.16, by=-2, fangs=.6, reach={0: (134, 100, 14), 4: (120, 62, 12)})], f=[F(by=2, fangs=.8, glow=1.0, reach={0: (52, 137, 26), 1: (112, 60, 10)}), F(by=0, fangs=.7, reach={0: (40, 90, 16), 1: (110, 56, 10)})], b=[B(by=2, reach={0: (46, 60, 8), 1: (110, 56, 10)}), B(by=0)], t=[.05, .10, .08])
    A['jab2'] = dict(s=[dict(lean=.16, by=-2, fangs=.7, glow=1.0, reach={4: (138, 108, 14), 0: (124, 62, 12)}), dict(lean=.10, by=1, bx=3, fangs=.6, glow=1.0, reach={4: (146, 133, 20), 0: (122, 58, 12)}), dict(lean=.16, by=-2, fangs=.6, reach={4: (130, 96, 14), 0: (124, 58, 12)})], f=[F(by=2, fangs=.8, glow=1.0, reach={1: (92, 137, 26), 0: (32, 60, 10)}), F(by=0, fangs=.7, reach={1: (104, 90, 16), 0: (34, 56, 10)})], b=[B(by=2, reach={1: (98, 60, 8), 0: (34, 56, 10)}), B(by=0)], t=[.05, .10, .08])
    A['arch'] = dict(s=[dict(lean=-.08, sac=.5, by=2, swell=.5), dict(lean=-.18, sac=1.2, by=5, swell=1.0, glow=1.0, bx=2), dict(lean=-.22, sac=1.5, by=6, swell=1.3, glow=1.0, bx=3, silk=.3)], f=[F(sac=.8, by=3, swell=.6), F(sac=1.8, by=6, swell=1.2, glow=1.0)], b=[B(sac=.6, swell=.6), B(sac=1.4, swell=1.2, silk=.4, glow=1.0)])
    A['spin'] = dict(s=[dict(lean=-.20, sac=1.7, by=6, silk=1.4, glow=1.0, bx=4), dict(lean=-.16, sac=1.4, by=5, silk=1.0, bx=3), dict(lean=-.08, sac=.8, by=3, silk=.6)], f=[F(sac=1.9, by=6, glow=1.0), F(sac=1.0, by=3)], b=[B(sac=1.5, silk=1.3, glow=1.0), B(sac=.8, silk=.8)], t=[.08, .12, .12])
    A['lay'] = dict(s=[dict(sac=-.3, by=3, lean=.05, swell=.6), dict(sac=-.8, by=8, lean=.12, swell=1.3, glow=1.0), dict(sac=-.9, by=10, lean=.14, swell=1.0, glow=1.0), dict(sac=-.8, by=8, lean=.12, swell=1.5, glow=1.0)], f=[F(by=4, swell=.6), F(by=9, swell=1.4, sac=-.6)], b=[B(by=4, sac=-.4, swell=.6), B(by=9, sac=-1.0, swell=1.4, glow=1.0)])
    A['done'] = dict(s=[dict(sac=.3, by=-1, lean=-.04, swell=-.4), dict(sac=.1, by=2, swell=-.3)], f=[F(by=-2, swell=-.4), F(by=1, swell=-.3)], b=[B(by=-2, sac=.4, swell=-.4), B(by=1, swell=-.3)], t=[.14, .14])
    A['run'] = dict(s=seq(8, lambda k: dict(run=k, fangs=.8, lean=-.05, glow=1.0, by=3)), f=seq(6, lambda k: F(run=k, fangs=.8, by=3, glow=1.0)), b=seq(6, lambda k: B(run=k, by=3)), loop=22)
    A['hop'] = dict(s=[dict(by=14, bx=-4, fangs=.6, sac=.3), dict(by=-4, lean=.16, fangs=1.0, gather=.35, glow=1.0, reach={0: (132, 96, 14), 4: (122, 92, 12)}), dict(by=-6, lean=.0, fangs=1.1, gather=.5, glow=1.0, reach={0: (140, 112, 16), 4: (130, 108, 14)}), dict(by=-3, lean=-.14, fangs=1.1, gather=.2, glow=1.0, reach={0: (140, 132, 22), 4: (130, 128, 20)})], f=[F(by=12, fangs=.6), F(by=-4, gather=.6, fangs=1.0), F(by=-2, gather=.3, fangs=1.1)], b=[B(by=12), B(by=-4, gather=.6), B(by=-2, gather=.3)])
    A['spring'] = dict(s=[dict(by=15, sac=.4), dict(by=-4, gather=.7, lean=.10, sac=.5), dict(by=-4, gather=.95, sac=.7)], f=[F(by=12), F(by=-4, gather=.8)], b=[B(by=12), B(by=-4, gather=.8)])
    A['drop'] = dict(s=[dict(by=-4, gather=.15, fangs=1.1, glow=1.0, sac=.7)], f=[F(by=-4, gather=.1, fangs=1.1, glow=1.0)], b=[B(by=-4, gather=.1)])
    A['splat'] = dict(s=[dict(by=18, fangs=1.0, dust=3, sac=-.2), dict(by=12, fangs=.7, dust=5), dict(by=5, fangs=.4), dict(by=1)], f=[F(by=14, fangs=1.0, dust=3), F(by=7, fangs=.6), F(by=1)], b=[B(by=14, dust=3), B(by=7), B(by=1)], t=[.10, .10, .11, .12])
    A['bound'] = dict(s=[dict(by=16, bx=4, fangs=1.0, dust=2), dict(by=9, bx=2, fangs=.6), dict(by=3, fangs=.3)], f=[F(by=13, fangs=1.0, dust=2), F(by=5, fangs=.5)], b=[B(by=13, dust=2), B(by=5)], t=[.09, .10, .12])
    A['wake'] = dict(s=[dict(by=20, gather=.6, glow=.2, fangs=0), dict(by=20, gather=.6, glow=.9, fangs=0), dict(by=18, gather=.4, glow=.5, fangs=.3), dict(by=8, fangs=.5, sac=.3, glow=.8, dust=2), dict(by=0, fangs=.8, lean=.12, glow=1.0), dict(lean=.32, by=-7, bx=-3, fangs=1.1, glow=1.0, reach={0: (126, 46, 8), 4: (114, 40, 6)}), dict(lean=.36, by=-8, bx=-3, fangs=.7, glow=1.0, reach={0: (130, 52, 8), 4: (118, 36, 6)}), dict(lean=.32, by=-7, bx=-3, fangs=1.1, glow=1.0, reach={0: (126, 46, 8), 4: (114, 40, 6)}), dict(by=2, fangs=.4)])
    A['hiss'] = dict(s=[dict(lean=.32, by=-7, bx=-3, fangs=1.1, glow=1.0, reach={0: (126, 46, 8), 4: (114, 40, 6)}), dict(lean=.28, by=-6, bx=-3, fangs=.6, glow=1.0, reach={0: (130, 54, 8), 4: (118, 46, 6)})], f=[F(by=-6, fangs=1.1, glow=1.0, reach={0: (34, 52, 10), 1: (110, 52, 10)}), F(by=-5, fangs=.6, glow=1.0, reach={0: (30, 58, 10), 1: (114, 58, 10)})], b=[B(by=-5, reach={0: (34, 48, 10), 1: (110, 48, 10)}), B(by=-4)], loop=9)
    A['daze'] = dict(s=[dict(by=15, hurt=True, lean=(.05, .0, -.05, .0)[i], fangs=.6, sac=(-.3, -.2, -.1, -.2)[i], drip=(.2, .6, 1.0, .4)[i], glow=.3) for i in range(4)], loop=4)
    A['spent'] = dict(s=[dict(by=9, fangs=.4, glow=.4, sac=-.2, swell=.2), dict(by=13, fangs=.5, glow=.3, sac=-.35, swell=-.2), dict(by=11, fangs=.45, glow=.35, sac=-.3)], f=[F(by=8, fangs=.4, glow=.4), F(by=12, fangs=.5, glow=.3)], b=[B(by=8, glow=.4), B(by=12, glow=.3)], loop=3)
    A['fall'] = dict(s=[dict(lean=.4, by=-8, fangs=1.1, hurt=True, reach={0: (128, 44, 8), 4: (116, 38, 6)}), dict(by=8, hurt=True, fangs=.9, lean=-.1, gather=.2), dict(by=20, hurt=True, fangs=.6, gather=.5, dust=2, glow=.3), dict(by=24, dead=True, fangs=.3, gather=.8, dust=4, glow=.1), dict(by=25, dead=True, fangs=.2, gather=.95, glow=.1)], t=[.22, .15, .15, .2, 9.])
    return A, {'*': dict(w='crouch', h='bite', r='run', s='wake', l='hiss'), 'legs': dict(w='raise', h='jab'), 'legs2': dict(w='raise', h='jab2'), 'web': dict(w='arch', h='spin'), 'eggs': dict(w='lay', h='done'), 'drop': dict(w='crouch', h='hiss'), 'threads': dict(w='arch', r='run'), 'rouse': dict(w='raise', h='hiss')}
ACTS['forest'] = _brood


# ================================================================== what stands and lies in their rings
def _silk(C, SI, L, w=.6, step_=4):
    for a, b in L: C.flat(C.cap(a, b, w), SI, step_)
def ring_props():
    """The Broodmother's eggs and the webs she hangs between dead trees, and the Tide Queen's eggs. Name: (picture, the ground it covers)."""
    global G
    from PIL import Image, ImageDraw
    out = {}; was = G; G = 999.0; r5 = lambda *a: R(list(a)); SI = r5('ink:0', 'cloth_gray:2', 'cloth_white:1', 'cloth_white:2', 'cloth_white:3', 'cloth_white:4'); RD = r5('ink:0', 'magic_red:0', 'magic_red:1', 'magic_red:2', 'magic_red:3', 'petal_white:4'); BK = r5('ink:0', 'bark_dark:0', 'bark_dark:1', 'bark_dark:2', 'bark_dark:3', 'bark:4'); LF = r5('ink:0', 'leaf_teal:0', 'leaf_teal:1', 'leaf_teal:2', 'leaf_teal:3')
    hexc = lambda c: tuple(int(str(R([c])[0]).lstrip('#')[k:k + 2], 16) for k in (0, 2, 4)) + (255,); T0, T1, T2 = hexc('cloth_gray:3'), hexc('cloth_white:3'), hexc('cloth_white:4')
    def line(d, pts, col): d.line([(int(round(x)), int(round(y))) for x, y in pts], fill=col, width=1)
    # an egg: a ball of silk made fast to the ground, something moving in it
    C = Canvas(144); bx, by = 72.0, 88.0; C.body_light(C.ell(bx, by, 14, 16), flat=.25, top=.35)
    C.paint(C.blob([(bx - 17, by + 20), (bx - 8, by + 15), (bx + 8, by + 15), (bx + 17, by + 20), (bx + 11, by + 25), (bx - 11, by + 25)], 2), SI, steps=[1, 2, 3], mix=.4); m = C.blob([(bx - 8, by - 13), (bx + 1, by - 18), (bx + 9, by - 12), (bx + 14.5, by + 2), (bx + 11, by + 16), (bx, by + 21), (bx - 11, by + 16), (bx - 14.5, by + 2)], 2); C.paint(m, SI, steps=[1, 2, 3, 4, 5], mix=.45, pw=1.0)
    for k in range(6): y = -16 + k * 7.0; C.set(C.limb([(bx - 16, by + y + 6 - (k % 2) * 7), (bx - 1, by + y + 1), (bx + 16, by + y - 3 + (k % 2) * 8)], [.5, .8, .5]) & m, 2 if k % 2 else 5, SI)
    for x, y, rx, ry in ((-5, 4, 4.8, 3.8), (6, -4, 3.8, 3.0), (5, 10, 4.2, 3.2)):
        o = (bx + x, by + y); C.set(C.ell(*o, rx + 1.4, ry + 1.4) & m, 1, SI); C.flat(C.ell(*o, rx, ry) & m, RD, 1); [C.flat(C.cap(add(o, (j * rx * .7, 0)), add(o, (j * (rx + 2.2), 1.6 + abs(j))), .5) & m, RD, 1) for j in (-1, 1)]; C.flat((C.ell(o[0] - 1.4, o[1] - .4, .8, .8) | C.ell(o[0] + 1.4, o[1] - .4, .8, .8)) & m, RD, 4, glow=True)
    im = C.image(); d = ImageDraw.Draw(im); under = Image.new('RGBA', im.size, (0, 0, 0, 0)); du = ImageDraw.Draw(under)
    for x, y, h in ((-27, 23, -4), (-21, 27, 4), (21, 27, 3), (28, 22, -6), (-24, 13, -12), (25, 11, -13)): line(du, [(bx + x * .3, by + h), (bx + x * .72, by + h + (y - h) * .62), (bx + x, by + y)], T1); du.ellipse([bx + x - 1, by + y - 1, bx + x + 1, by + y], fill=T0)
    under.alpha_composite(im); out['brood_egg'] = (under, (1, 1))
    # a web between two dead saplings, and what she caught in it
    C = Canvas(144); bx, by = 72.0, 118.0; C.body_light(C.ell(bx, by - 22, 30, 30), flat=.3, top=.3)
    for sg in (-1, 1):
        [C.paint(C.limb([(bx + sg * a, by - h), (bx + sg * (a + dx * .6), by - h - dy * .4), (bx + sg * (a + dx), by - h - dy)], [2.0, 1.5, .6]), BK, steps=[2, 3, 4], mix=.3) for a, h, dx, dy in ((25, 20, 10, 9), (22, 34, 9, 13), (17, 44, -1, 12), (22, 6, 9, 3))]
        C.paint(C.limb([(bx + sg * 21, by), (bx + sg * 25, by - 18), (bx + sg * 21, by - 36), (bx + sg * 11, by - 51)], [4.8, 3.7, 2.8, 1.0]), BK, steps=[1, 2, 3, 4, 5], mix=.5); [C.set(C.cap((bx + sg * 23, by - 6 - k * 9), (bx + sg * 25, by - 12 - k * 9), .5), 1, BK) for k in range(3)]
        C.paint(C.blob([(bx + sg * 21 - 8, by + 1), (bx + sg * 21 - 3, by - 5), (bx + sg * 21 + 4, by - 5), (bx + sg * 21 + 8, by + 1), (bx + sg * 21, by + 3)], 1), BK, steps=[1, 2, 3], mix=.4)
    im = C.image(); d = ImageDraw.Draw(im); cx, cy = bx, by - 27; ends = [(cx + math.cos(a) * rx, cy + math.sin(a) * ry) for a, rx, ry in ((0, 24, 0), (.62, 27, 28), (1.25, 24, 25), (1.89, 24, 25), (2.52, 27, 28), (math.pi, 24, 0), (3.75, 27, 28), (4.45, 28, 24), (4.97, 28, 24), (5.67, 27, 28))]
    for k in (.24, .42, .6, .78, .94):
        L = [lerp((cx, cy), e, k) for e in ends]
        for a, b in zip(L, L[1:] + L[:1]): q = lerp(a, b, .5); line(d, [a, (q[0] + (cx - q[0]) * .10, q[1] + (cy - q[1]) * .10), b], T0 if k > .5 else T1)
    for e in ends: line(d, [(cx, cy), e], T2)
    C = Canvas(144); C.body_light(C.ell(cx + 5, cy + 4, 7, 11), flat=.3, top=.3); m = C.blob([(cx + 5, cy - 8), (cx + 11, cy - 2), (cx + 10, cy + 10), (cx + 5, cy + 16), (cx - 1, cy + 10), (cx - 1, cy - 2)], 2); C.paint(m, SI, steps=[1, 2, 3, 4, 5], mix=.45); [C.set(C.cap((cx - 3, cy - 1 + k * 5), (cx + 12, cy - 5 + k * 5), .5) & m, 1 if k % 2 else 2, SI) for k in range(4)]; im.alpha_composite(C.image())
    for x, y in ((-15, -13), (14, -17), (-12, 13)): d.point((cx + x, cy + y), fill=(255, 255, 255, 255))
    out['brood_web'] = (im, (2, 1))
    # the Tide Queen's: a clutch of clear eggs on weed, a small jelly curled up in each
    EG = r5('crystal_blue:0', 'crystal_blue:1', 'crystal_blue:2', 'crystal_blue:3', 'crystal_blue:4', 'petal_white:4'); PK = r5('ink:0', 'cloth_pink:1', 'cloth_pink:2', 'cloth_pink:3', 'cloth_pink:4'); C = Canvas(144); bx, by = 72.0, 100.0; C.body_light(C.ell(bx, by - 8, 18, 16), flat=.3, top=.4)
    for k, (x, h, b) in enumerate(((-18, 15, -6), (-12, 22, -3), (13, 21, 4), (19, 14, 6), (2, 26, 2))): C.paint(C.limb([(bx + x, by + 8), (bx + x + b * .4, by + 8 - h * .5), (bx + x + b, by + 8 - h)], [2.4, 2.8, .8]), LF, steps=[1, 2, 3, 4], mix=.4)
    C.paint(C.ell(bx, by + 8, 21, 4.6), LF, steps=[1, 2, 3], mix=.5)
    for x, y, q in ((-9, -8, 8.4), (8, -9, 8.0), (0, -1, 9.2), (-14, 3, 7.0), (14, 2, 7.4)):
        o = (bx + x, by + y); C.paint(C.ell(*o, q, q), EG, steps=[1, 2, 2, 3], mix=.4); C.paint(C.blob([(o[0] - q * .45, o[1] + 1), (o[0], o[1] - q * .5), (o[0] + q * .45, o[1] + 1), (o[0], o[1] + q * .25)], 1), PK, steps=[2, 3, 4], mix=.3, edge=False); [C.flat(C.cap((o[0] + j * 1.8, o[1] + q * .2), (o[0] + j * 1.4, o[1] + q * .62), .5), PK, 2) for j in (-1, 0, 1)]; C.flat(C.ell(o[0] - q * .38, o[1] - q * .46, q * .24, q * .17), EG, 5, glow=True); C.flat(C.ell(o[0] + q * .42, o[1] + q * .52, q * .16, q * .1), EG, 4, glow=True)
    out['tide_egg'] = (C.image(), (1, 1)); G = was
    return {k: (im.crop(im.getbbox()), ft) for k, (im, ft) in out.items()}
