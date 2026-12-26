"""1.0: OLD SNAPJAW (144 px frames): it has lived in the same pool for a hundred years.

A snapping turtle as big as a boat. Its shell is a craggy dome of three rows of ridged plates, each ridge raised in a knob, half of it
furred with moss, reeds and a sapling growing out of the mud caught on top. The skin is olive and warty, the legs short and thick with
hooked claws. The head is huge and armoured, a hooked beak like a pick, small hot yellow eyes deep under a ridge. When it bites the
neck shoots out and the jaws gape: the inside is black, with the pink worm of its lure on the tongue.

Frames (the game's): 0-1 resting; 2-5 the slow walk; 6 drawing the head in; 9 drawn right in, jaws parting; 7 the snap, neck shot out,
jaws wide; 10 pulling back; 8 hurt, head tucked; 11-12 toward you; 13-14 away."""
import math
import numpy as np
from art101_rig import Canvas, R, shift, forms, rot, add, lerp, blade, eye, seams, top_light, main, MOUTH
from art281_kit import step, WALK4

S = 144; G = 141.0
FORMS = forms(dict(shell=['ink:0', 'mud:0', 'mud:1', 'mud:2', 'mud:3', 'mud:4', 'mud:5'],
                   skin=['ink:0', 'grass_swamp:0', 'grass_swamp:1', 'grass_swamp:2', 'grass_swamp:3', 'grass_swamp:4'],
                   moss=['ink:0', 'leaf_dark:1', 'leaf_dark:2', 'leaf_dark:3', 'leaf_dark:4', 'leaf_dark:5'],
                   beak=['ink:0', 'bark_dark:1', 'bark_dark:2', 'bark_pale:1', 'bark_pale:2', 'bark_pale:3'],
                   glow=['gold:0', 'magic_gold:0', 'magic_gold:1', 'magic_gold:2', 'magic_gold:3', 'magic_gold:4']),
              ['', 'Wildmark', 'Pale', 'Ember', 'Gilded'], dict(shell='main', skin='dark', moss='accent', glow='glow'))
LURE = R(['magic_pink:0', 'magic_pink:1', 'magic_pink:2', 'magic_pink:3'])
REED = R(['ink:0', 'reed:0', 'reed:1', 'reed:2', 'reed:3'])


def leg(C, fm, top, ft, r, far):
    SK = fm['skin']
    m = C.limb([top, lerp(top, ft, 0.5), ft], [r, r * 0.9, r * 0.8]) & (C.yy < G)
    C.paint(m, SK, steps=[1, 1, 2] if far else [1, 2, 3], mix=0.3)
    for k in range(3):                                                # warts / scales
        C.set(C.ell(*lerp(top, ft, 0.3 + k * 0.2), 1.5, 1.2) & m, 3 if not far else 2, SK)
    for k in (-1, 0, 1):
        b = (ft[0] + k * r * 0.5 + 2, ft[1] - 1); blade(C, fm['beak'], b, add(b, (4, 2)), 1.2, far=far, glint=False)


def head(C, fm, at, ang, jaw, hurt, k=1.0):
    SK, BK, GL = fm['skin'], fm['beak'], fm['glow']
    PH = lambda o: add(at, rot((o[0] * k, o[1] * k), ang))
    piv = PH((-4, 3)); ja = ang - jaw; J = lambda o: add(piv, rot((o[0] * k, o[1] * k), ja))
    lower = C.poly([J(p) for p in ((-4, -2), (20, -1), (28, 0), (24, 5), (8, 8), (-6, 6))])
    upper = C.poly([PH(p) for p in ((-12, -4), (-6, -12), (8, -14), (20, -10), (28, -4), (32, 2), (30, 8), (26, 4), (14, 3), (-6, 4))])
    if jaw > 0.1:
        ins = C.poly([PH((-6, 3)), PH((26, 4)), J((24, 0)), J((-6, -1))]) & ~upper
        C.flat(ins, MOUTH, 0); C.flat(ins & C.ell(*PH((0, 4)), 5, 3, -ang), MOUTH, 1)
        lu = C.cap(J((8, -1.5)), J((12, -3.5)), 1.2) & ins; C.flat(lu, LURE, 2); C.flat(C.ell(*J((12, -3.5)), 1.4, 1.2) & ins, LURE, 3)
    C.paint(lower, SK, steps=[1, 2, 3], mix=0.4)
    C.paint(lower & C.cap(J((12, -0.5)), J((28, 0.5)), 2.2), BK, steps=[2, 3, 4], mix=0.3, edge=False)
    C.paint(upper, SK, steps=[1, 2, 3, 4], mix=0.45, flat=0.3)
    bk = C.poly([PH(p) for p in ((16, -6), (26, -6), (32, 0), (33, 9), (29, 7), (24, 3), (14, 2))]) & upper
    C.paint(bk, BK, steps=[2, 3, 4, 5], mix=0.4, edge=False)
    for x, y in ((-2, -8), (4, -11), (10, -10), (0, -2)): C.set(C.ell(*PH((x, y)), 1.6, 1.3) & upper, 3, SK)   # plates on the skull
    eye(C, GL, *PH((10, -4)), 2.2, 0.7 if hurt else 1.6, -ang, sock=SK, sock_step=0, socket=1.5, hot=5)
    C.set(C.cap(PH((4, -8)), PH((16, -8)), 0.9) & upper, 4, SK)          # the ridge over the eye
    return upper


BELLY = R(['ink:0', 'sand:1', 'sand:3', 'sandstone:3', 'sandstone:4', 'sandstone:5'])


def shell_side(C, fm, c, ang, shut=0.0):
    """The shell from the side, turned by ang about its middle: its dome of plates with what grows on it, and under it the pale plates of its belly."""
    SH, MO = fm['shell'], fm['moss']; Q = lambda o: add(c, rot(o, ang)); ca, sa = math.cos(ang), math.sin(ang); dx, dy = C.xx - c[0], C.yy - c[1]; U = dx * ca - dy * sa; V = dx * sa + dy * ca      # each pixel's place on the shell as it is when it stands
    over = math.cos(ang) < 0.55
    if over or shut > 0.3:
        pl = C.blob([Q(p) for p in ((-39, 6), (39, 6), (34, 17), (16, 21), (-16, 21), (-34, 17))], 2); C.paint(pl, BELLY, steps=[1, 2, 3, 4], mix=0.5)
        for x in (-24, -8, 8, 24): C.set(C.cap(Q((x, 8)), Q((x * 0.86, 20)), 0.6) & pl, 1, BELLY)
        C.set(C.cap(Q((-36, 13)), Q((36, 13)), 0.6) & pl, 1, BELLY)
    m = C.blob([Q(p) for p in ((-40.3, 10), (-37.0, -10), (-21.8, -28), (3.4, -34), (25.2, -26), (38.6, -8), (40.3, 10))], 3)
    C.paint(m, SH, steps=[1, 2, 3, 4], mix=0.55, pw=1.15)
    rim = m & (V > 2); C.paint(rim, SH, steps=[1, 2], mix=0.3, edge=False)
    for k in range(6): C.set(C.cap(Q((-37.0 + k * 18, 3)), Q((-33.6 + k * 18, 12)), 0.6) & rim, 0, SH)
    for row, (yo, n) in enumerate(((-30, 4), (-18, 5), (-6, 6))):
        xs = np.linspace(-23.9 + row * -4, 23.9 - row * -4, n) if row == 0 else np.linspace(-33.6, 33.6, n)
        for x in xs:
            y = yo + abs(x) * (0.18 if row == 0 else 0.1)
            pl = C.blob([Q((x - 8, y + 6)), Q((x - 7, y - 2)), Q((x, y - 6)), Q((x + 7, y - 2)), Q((x + 8, y + 6))], 1) & m
            C.set(pl & ~shift(pl, -1, 0), 1, SH); C.set(pl & ~shift(pl, 1, 0), 4, SH)
            blade(C, SH, Q((x, y - 3)), Q((x - 1, y - 9 - (3 if row == 0 else 0))), 2.2)
    # moss, mud, reeds and a sapling on top
    mo = m & (V < -22 + np.sin(U * 0.4) * 2.5) & (U < 20.2); C.paint(mo, MO, steps=[1, 2, 3, 4], mix=0.5, edge=False)
    if abs(ang) < 0.9:
        for k, x in enumerate((-15.1, -11.8, -8.4, 6.7)):
            h = 18 + (k % 2) * 8; t = Q((x - 2 + k, -28 - h)); t = (t[0], t[1]); C.paint(C.cap(Q((x, -28)), t, 0.7), REED, steps=[2, 3], mix=0.0)
            C.paint(C.ell(t[0], t[1] - 2, 1.1, 2.8), R(['ink:0', 'bark:1', 'bark:2', 'bark:3']), steps=[1, 2], mix=0.0)
        for k in range(5):                                            # strands of weed hanging off the rim
            q = Q((-33.6 + k * 18, 8)); C.paint(C.limb([q, add(q, (1, 6)), add(q, (-1, 10))], [1.8, 1.2, 0.6]) & ~C.op.copy(), MO, steps=[2, 3], mix=0.0)
    return m


def draw(fm, view='side', bx=0.0, by=0.0, reach=0.0, jaw=0.0, gait=None, hurt=False, tuck=0.0, ang=0.0, shut=0.0, up=0.0, legs=None, tail=0.0, swing=0.0, splay=0.0, air=None):
    """gait: how far through a stride. tuck: its head drawn in; shut: everything drawn in. ang: how far over it has turned (3.14: on its back). up: its head
    raised to bellow. air: its feet off the ground, from the middle of the shell: far fore, far hind, near fore, near hind. swing: the tail, seen from behind."""
    C = Canvas(S); SH, SK, MO, BK = fm['shell'], fm['skin'], fm['moss'], fm['beak']
    if view != 'side': return draw_front(fm, C, view, gait, jaw, by=by, bx=bx, swing=swing, shut=shut, up=up, hurt=hurt, splay=splay)
    cx, cy = 58 + bx, 108 + by; c0 = (cx, cy - 8); Q = lambda o: add(c0, rot((o[0], o[1] + 8), ang)); g = G - 2
    C.body_light(C.blob([Q(p) for p in ((-40.3, 10), (-37.0, -10), (-21.8, -28), (3.4, -34), (25.2, -26), (38.6, -8), (40.3, 10))], 3), flat=0.2, top=0.35)
    top = [(25.2, 8), (-26.9, 8), (20.2, 12), (-23.5, 12)]; base = [(31.9 + splay * 6, g - 1), (-33.6 - splay * 6, g - 1), (25.2 + splay * 9, g), (-26.9 - splay * 8, g)]; ft = []
    for i in range(4):
        x, y = cx + base[i][0], base[i][1]
        if gait is not None: d, h = step(gait - WALK4[i], 7.5, 0.66, 5.5); x += d; y -= h
        if air is not None: x, y = Q(air[i])
        q = lerp((x, y), Q((top[i][0] * .8, 8)), shut); ft.append(q)
    def lg(i, r, far):
        if shut < 0.75: leg(C, fm, Q(top[i]), ft[i], r * (1 - shut * .5), far)
    lg(0, 7, True); lg(1, 7, True)
    if shut < 0.6:                                                    # tail, spiked
        T_ = [(-33.6, 10), (-42, 16 - tail * 8), (-46 - tail * 5, 24 - tail * 22)]; tl = C.limb([Q(p) for p in T_], [7, 4.5, 1.5]); C.paint(tl, SK, steps=[1, 2, 3], mix=0.3)
        for t in (0.2, 0.5, 0.8): p = lerp(Q((-33.6, 6)), Q((-50 - tail * 5, 22 - tail * 24)), t); blade(C, SH, p, add(p, rot((-3, -5), ang)), 1.6)
    # neck and head (behind the shell's front edge)
    nb = Q((33.6, 6)); ha = 0.1 - tuck * 0.2 + reach * 0.05 + jaw * 0.4 * (1 - min(1, up)) + up * 0.62 + ang
    hp = Q((40 + reach * 14 - tuck * 14 - up * 3 - shut * 16, -2 + reach * 2 + tuck * 4 - up * 17 + shut * 3))
    if shut < 0.75:
        nk = C.limb([nb, lerp(nb, hp, 0.5), hp], [11, 10, 9]); C.paint(nk, SK, steps=[1, 2, 3], mix=0.4)
        for k in range(4): C.set(C.cap(lerp(nb, hp, 0.2 + k * 0.2), add(lerp(nb, hp, 0.2 + k * 0.2), (0, 8)), 0.5) & nk, 1, SK)
    early = tuck > 0.95 and shut > 0.2
    if early and shut < 0.75: head(C, fm, hp, ha, jaw, hurt, 0.95)
    shell_side(C, fm, c0 if False else Q((0, 0)), ang, shut)
    lg(2, 9, False); lg(3, 9, False)
    if not early and shut < 0.75: head(C, fm, hp, ha, jaw, hurt, 1.05)
    top_light(C, [SH, MO])
    return C.image()


def draw_front(fm, C, view, gait, jaw, by=0.0, bx=0.0, swing=0.0, shut=0.0, up=0.0, hurt=False, splay=0.0):
    SH, SK, MO, BK, GL = fm['shell'], fm['skin'], fm['moss'], fm['beak'], fm['glow']; cx = 72 + bx; back = view == 'back'
    shell = C.blob([(cx - 50, 112 + by), (cx - 46, 86 + by), (cx - 24, 68 + by), (cx + 24, 68 + by), (cx + 46, 86 + by), (cx + 50, 112 + by)], 3)
    C.body_light(shell, flat=0.2, top=0.35)
    for i, sgn in enumerate((-1, 1)):
        lift = step(gait - 0.5 * i, 7, 0.62, 7)[1] if gait is not None else 0.0
        if shut < 0.75: leg(C, fm, (cx + sgn * 34, 112 + by), (cx + sgn * (40 + splay * 6), G - 2 - lift), 9, False)
    if back and swing: tl_ = [(cx, 112 + by), (cx + swing * 26, 124 + by * .5 - abs(swing) * 6), (cx + swing * 54, 126 - abs(swing) * 16), (cx + swing * 72, 118 - abs(swing) * 26)]
    if back and swing and abs(swing) > 0.75: pass
    C.paint(shell, SH, steps=[1, 2, 3, 4], mix=0.55, pw=1.15)
    for row, y in enumerate((76 + by, 88 + by, 100 + by)):
        for x in np.linspace(cx - 36 + row * 2, cx + 36 - row * 2, 5 - (row == 0)):
            pl = C.blob([(x - 8, y + 6), (x - 7, y - 2), (x, y - 6), (x + 7, y - 2), (x + 8, y + 6)], 1) & shell
            C.set(pl & ~shift(pl, -1, 0), 1, SH); C.set(pl & ~shift(pl, 1, 0), 4, SH)
            blade(C, SH, (x, y - 3), (x, y - 9), 2.2)
    mo = shell & (C.yy < 74 + by + np.sin(C.xx * 0.4) * 2.5); C.paint(mo, MO, steps=[1, 2, 3, 4], mix=0.5, edge=False)
    for k, x in enumerate((cx - 10, cx - 4, cx + 6)):
        h = 13 + (k % 2) * 6; C.paint(C.cap((x, 70 + by), (x - 1 + k, 70 + by - h), 0.7), REED, steps=[2, 3], mix=0.0)
        C.paint(C.ell(x - 1 + k, 70 + by - h - 2, 1.1, 2.8), R(['ink:0', 'bark:1', 'bark:2', 'bark:3']), steps=[1, 2], mix=0.0)      # 1.0.1: the cattail heads, as seen side on
    rim = shell & (C.yy > 106 + by); C.paint(rim, SH, steps=[1, 2], mix=0.3, edge=False)
    if not back:
        if shut > 0.75: C.flat(C.ell(cx, 110 + by, 13, 7) & shell, R(['ink:0']), 0); [C.flat(C.ell(cx + z * 5, 110 + by, 1.8, 1.2), GL, 4, glow=True) for z in (-1, 1)]; top_light(C, [SH, MO]); return C.image()
        y0 = by - up * 14; J = max(0.0, jaw - 0.4)
        nk = C.ell(cx, 112 + by, 12, 10); C.paint(nk, SK, steps=[1, 2, 3], mix=0.4)
        if J:                                                         # the lower jaw, dropped, and the dark of its throat
            lo = C.blob([(cx - 13, 110 + y0), (cx + 13, 110 + y0), (cx + 11, 122 + y0 + J * 9), (cx, 128 + y0 + J * 11), (cx - 11, 122 + y0 + J * 9)], 1); C.paint(lo, SK, steps=[1, 2, 3], mix=0.4)
            C.flat(C.blob([(cx - 11, 110 + y0), (cx + 11, 110 + y0), (cx + 8, 120 + y0 + J * 8), (cx, 124 + y0 + J * 9), (cx - 8, 120 + y0 + J * 8)], 1), MOUTH, 0); C.flat(C.ell(cx, 119 + y0 + J * 4, 4, 2 + J * 2), MOUTH, 1); C.flat(C.cap((cx, 120 + y0 + J * 7), (cx + 2, 117 + y0 + J * 5), 1.2), LURE, 2)
        h = C.poly([(cx - 15, 98 + y0), (cx - 8, 92 + y0), (cx + 8, 92 + y0), (cx + 15, 98 + y0), (cx + 14, 110 + y0), (cx + 4, 124 + y0 - J * 6), (cx - 4, 124 + y0 - J * 6), (cx - 14, 110 + y0)])
        C.paint(h, SK, steps=[1, 2, 3, 4], mix=0.45)
        if not J: o = 2 + jaw * 6; mo_ = C.poly([(cx - 10, 112 + y0), (cx + 10, 112 + y0), (cx + 5, 116 + o + y0), (cx - 5, 116 + o + y0)]) & h; C.flat(mo_, MOUTH, 0)
        bk = C.poly([(cx - 4, 112 + y0 - J * 4), (cx + 4, 112 + y0 - J * 4), (cx, 126 + y0 - J * 5)]); C.paint(bk, BK, steps=[2, 3, 4], mix=0.3)
        for sgn in (-1, 1): eye(C, GL, cx + sgn * 8, 102 + y0, 2.0, 0.7 if hurt else 1.5, sgn * 0.3, sock=SK, sock_step=0, socket=1.5, hot=5)
    elif swing:                                                       # thrown round behind it: the tail, longer than it looked, its spikes out
        tl = C.limb(tl_, [8, 6, 4, 1.4]) & (C.yy < G); C.paint(tl, SK, steps=[1, 2, 3, 4], mix=0.3)
        for t in (0.35, 0.6, 0.85): i = 0 if t < .5 else 1; p = lerp(tl_[i + 1], tl_[i + 2], (t - .35) * 1.6 if i == 0 else (t - .5) * 1.8); blade(C, SH, p, add(p, (-(1 if swing > 0 else -1) * 2, -7)), 2.0)
    elif shut < 0.75:
        tl = C.limb([(cx, 112 + by), (cx + 4, 124 + by * .6), (cx + 2, 134)], [7, 4.5, 1.5]); C.paint(tl, SK, steps=[1, 2, 3], mix=0.3)
    top_light(C, [SH, MO])
    return C.image()


def frames(fm):
    """Its own sheet: twenty-five pictures, as every creature's (Creature.STEPS)."""
    D = lambda **k: draw(fm, **k); side = [D(gait=i / 8.0, by=(1, 0, -1, 0)[i % 4], reach=0.10 * math.sin(i * .785)) for i in range(8)]; fr = [D(view=v, gait=i / 4.0, by=(0, -1)[i % 2]) for v in ('front', 'back') for i in range(4)]
    return [D(), D(by=1), side[0], side[2], side[4], side[6],
            D(tuck=0.6, jaw=0.2), D(reach=0.72, jaw=0.75, bx=-4), D(tuck=1.0, hurt=True, by=1), D(tuck=1.0, jaw=0.45), D(reach=0.4, jaw=0.15, bx=-2),
            fr[0], fr[2], fr[4], fr[6], side[1], side[3], side[5], side[7], fr[1], fr[5],
            D(view='front', up=0.3, jaw=0.3, by=2), D(view='front', jaw=1.3, by=3), D(view='back', by=2), D(view='back', by=-2, swing=0.5)]


if __name__ == '__main__':
    main('boss_swamp', frames, FORMS)
