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


def draw(fm, view='side', bx=0.0, by=0.0, reach=0.0, jaw=0.0, gait=0.0, hurt=False, tuck=0.0):
    C = Canvas(S); SH, SK, MO, BK = fm['shell'], fm['skin'], fm['moss'], fm['beak']
    if view != 'side': return draw_front(fm, C, view, gait, jaw)
    cx, cy = 58 + bx, 108 + by
    shell = C.blob([(cx - 40.3, cy + 10), (cx - 37.0, cy - 10), (cx - 21.8, cy - 28), (cx + 3.4, cy - 34), (cx + 25.2, cy - 26), (cx + 38.6, cy - 8), (cx + 40.3, cy + 10)], 3)
    C.body_light(shell, flat=0.2, top=0.35)
    sw = math.sin(gait) * 5
    leg(C, fm, (cx + 25.2, cy + 8), (cx + 31.9 - sw, G - 3), 7, True)
    leg(C, fm, (cx - 26.9, cy + 8), (cx - 33.6 + sw, G - 3), 7, True)
    # tail, spiked
    tl = C.limb([(cx - 33.6, cy + 10), (cx - 42, cy + 16), (cx - 46, cy + 24)], [7, 4.5, 1.5]); C.paint(tl, SK, steps=[1, 2, 3], mix=0.3)
    for t in (0.2, 0.5, 0.8): p = lerp((cx - 33.6, cy + 6), (cx - 52.1, cy + 24), t); blade(C, SH, p, add(p, (-3, -5)), 1.6)
    # neck and head (behind the shell's front edge)
    nb = (cx + 33.6, cy + 6); ha = 0.1 - tuck * 0.2 + reach * 0.05 + jaw * 0.4
    hp = (cx + 40 + reach * 14 - tuck * 14, cy - 2 + reach * 2 + tuck * 4)
    nk = C.limb([nb, lerp(nb, hp, 0.5), hp], [11, 10, 9]); C.paint(nk, SK, steps=[1, 2, 3], mix=0.4)
    for k in range(4): C.set(C.cap(lerp(nb, hp, 0.2 + k * 0.2), add(lerp(nb, hp, 0.2 + k * 0.2), (0, 8)), 0.5) & nk, 1, SK)
    # the shell: three rows of ridged plates, knobs along the ridges
    C.paint(shell, SH, steps=[1, 2, 3, 4], mix=0.55, pw=1.15)
    rim = shell & (C.yy > cy + 2); C.paint(rim, SH, steps=[1, 2], mix=0.3, edge=False)
    for k in range(6): C.set(C.cap((cx - 37.0 + k * 18, cy + 3), (cx - 33.6 + k * 18, cy + 12), 0.6) & rim, 0, SH)
    for row, (yo, n) in enumerate(((-30, 4), (-18, 5), (-6, 6))):
        xs = np.linspace(cx - 31.9 + row * -4 + 8, cx + 31.9 - row * -4 - 8, n) if row == 0 else np.linspace(cx - 33.6, cx + 33.6, n)
        for x in xs:
            y = cy + yo + abs(x - cx) * (0.18 if row == 0 else 0.1)
            pl = C.blob([(x - 8, y + 6), (x - 7, y - 2), (x, y - 6), (x + 7, y - 2), (x + 8, y + 6)], 1) & shell
            C.set(pl & ~shift(pl, -1, 0), 1, SH); C.set(pl & ~shift(pl, 1, 0), 4, SH)
            blade(C, SH, (x, y - 3), (x - 1, y - 9 - (3 if row == 0 else 0)), 2.2)
    # moss, mud, reeds and a sapling on top
    mo = shell & (C.yy < cy - 22 + np.sin(C.xx * 0.4) * 2.5) & (C.xx < cx + 20.2)
    C.paint(mo, MO, steps=[1, 2, 3, 4], mix=0.5, edge=False)
    for k, x in enumerate((cx - 15.1, cx - 11.8, cx - 8.4, cx + 6.7)):
        h = 18 + (k % 2) * 8; C.paint(C.cap((x, cy - 28), (x - 2 + k, cy - 28 - h), 0.7), REED, steps=[2, 3], mix=0.0)
        C.paint(C.ell(x - 2 + k, cy - 28 - h - 2, 1.1, 2.8), R(['ink:0', 'bark:1', 'bark:2', 'bark:3']), steps=[1, 2], mix=0.0)
    for k in range(5):                                                # strands of weed hanging off the rim
        x = cx - 33.6 + k * 18; C.paint(C.limb([(x, cy + 8), (x + 1, cy + 14), (x - 1, cy + 18)], [1.8, 1.2, 0.6]) & ~C.op.copy(), MO, steps=[2, 3], mix=0.0)
    leg(C, fm, (cx + 20.2, cy + 12), (cx + 25.2 + sw, G - 2), 9, False)
    leg(C, fm, (cx - 23.5, cy + 12), (cx - 26.9 - sw, G - 2), 9, False)
    head(C, fm, hp, ha, jaw, hurt, 1.05)
    top_light(C, [SH, MO])
    return C.image()


def draw_front(fm, C, view, gait, jaw):
    SH, SK, MO, BK, GL = fm['shell'], fm['skin'], fm['moss'], fm['beak'], fm['glow']; cx = 72; back = view == 'back'
    shell = C.blob([(cx - 50, 112), (cx - 46, 86), (cx - 24, 68), (cx + 24, 68), (cx + 46, 86), (cx + 50, 112)], 3)
    C.body_light(shell, flat=0.2, top=0.35)
    for sgn in (-1, 1):
        lift = max(0, math.sin(gait + (sgn > 0) * 3.1)) * 3
        leg(C, fm, (cx + sgn * 34, 112), (cx + sgn * 40, G - 2 - lift), 9, False)
    C.paint(shell, SH, steps=[1, 2, 3, 4], mix=0.55, pw=1.15)
    for row, y in enumerate((76, 88, 100)):
        for x in np.linspace(cx - 36 + row * 2, cx + 36 - row * 2, 5 - (row == 0)):
            pl = C.blob([(x - 8, y + 6), (x - 7, y - 2), (x, y - 6), (x + 7, y - 2), (x + 8, y + 6)], 1) & shell
            C.set(pl & ~shift(pl, -1, 0), 1, SH); C.set(pl & ~shift(pl, 1, 0), 4, SH)
            blade(C, SH, (x, y - 3), (x, y - 9), 2.2)
    mo = shell & (C.yy < 74 + np.sin(C.xx * 0.4) * 2.5); C.paint(mo, MO, steps=[1, 2, 3, 4], mix=0.5, edge=False)
    for k, x in enumerate((cx - 10, cx - 4, cx + 6)):
        h = 13 + (k % 2) * 6; C.paint(C.cap((x, 70), (x - 1 + k, 70 - h), 0.7), REED, steps=[2, 3], mix=0.0)
        C.paint(C.ell(x - 1 + k, 70 - h - 2, 1.1, 2.8), R(['ink:0', 'bark:1', 'bark:2', 'bark:3']), steps=[1, 2], mix=0.0)      # 1.0.1: the cattail heads, as seen side on
    rim = shell & (C.yy > 106); C.paint(rim, SH, steps=[1, 2], mix=0.3, edge=False)
    if not back:
        hc = (cx, 108)
        nk = C.ell(cx, 112, 12, 10); C.paint(nk, SK, steps=[1, 2, 3], mix=0.4)
        h = C.poly([(cx - 15, 98), (cx - 8, 92), (cx + 8, 92), (cx + 15, 98), (cx + 14, 110), (cx + 4, 124), (cx - 4, 124), (cx - 14, 110)])
        C.paint(h, SK, steps=[1, 2, 3, 4], mix=0.45)
        o = 2 + jaw * 6
        mo_ = C.poly([(cx - 10, 112), (cx + 10, 112), (cx + 5, 116 + o), (cx - 5, 116 + o)]) & h; C.flat(mo_, MOUTH, 0)
        bk = C.poly([(cx - 4, 112), (cx + 4, 112), (cx, 126)]); C.paint(bk, BK, steps=[2, 3, 4], mix=0.3)
        for sgn in (-1, 1): eye(C, GL, cx + sgn * 8, 102, 2.0, 1.5, sgn * 0.3, sock=SK, sock_step=0, socket=1.5, hot=5)
    else:
        tl = C.limb([(cx, 112), (cx + 4, 124), (cx + 2, 134)], [7, 4.5, 1.5]); C.paint(tl, SK, steps=[1, 2, 3], mix=0.3)
    top_light(C, [SH, MO])
    return C.image()


def frames(fm):
    D = lambda **k: draw(fm, **k)
    return [D(), D(by=1),
            D(gait=0.0), D(gait=1.57, by=-1), D(gait=3.14), D(gait=4.71, by=-1),
            D(tuck=0.6, jaw=0.2),                                                                   # 6 drawing in
            D(reach=0.72, jaw=0.75, bx=-4),                                                          # 7 the snap
            D(tuck=1.0, hurt=True, by=1),                                                           # 8 hurt
            D(tuck=1.0, jaw=0.45),                                                                  # 9 drawn in, jaws parting
            D(reach=0.4, jaw=0.15, bx=-2),                                                          # 10 pulling back
            D(view='front', gait=0), D(view='front', gait=3.1, jaw=0.4), D(view='back', gait=0), D(view='back', gait=3.1)]


if __name__ == '__main__':
    main('boss_swamp', frames, FORMS)
