"""1.0: THE GLACIER HEART (144 px frames): something alive, frozen deep in the ice.

A beast the size of a hut made of glacier: four legs like pillars of old ice, a broad back crusted with snow and split by a ridge of
blue crystal spikes, a heavy head hung low between two tusks of clear ice. You can see into it: under the pale surface the ice goes
deep blue, and in the middle of its chest, dark against the blue, beats a red heart that glows brighter when it is angry. Its eyes are
two small cold lights. To strike it rears up on its hind legs and brings its forefeet down like falling ice.

Frames (the game's): 0-1 standing, the heart beating; 2-5 the heavy walk; 6 rearing; 9 reared right up; 7 crashing down; 10 rising
from the crash; 8 hurt; 11-12 toward you; 13-14 away."""
import math
import numpy as np
from art101_rig import Canvas, R, shift, forms, rot, add, lerp, blade, eye, seams, top_light, main

S = 144; G = 141.0
FORMS = forms(dict(ice=['ink:1', 'slate:1', 'ice:0', 'ice:1', 'ice:2', 'ice:3', 'ice:4'],
                   deep=['ink:0', 'cloth_navy:0', 'water:0', 'water:1', 'water:2', 'water:3'],
                   spike=['ink:1', 'crystal_blue:0', 'crystal_blue:1', 'crystal_blue:2', 'crystal_blue:3', 'crystal_blue:4'],
                   snow=['ink:1', 'snow:1', 'snow:3', 'snow:5', 'snow:7'],
                   heart=['ember:0', 'magic_red:0', 'magic_red:1', 'magic_red:2', 'magic_red:3', 'magic_red:4']),
              ['', 'Wildmark', 'Dusk', 'Storm', 'Gilded'], dict(ice='main', spike='accent', heart='glow', deep='dark'))


def pillar(C, fm, top, foot, r, far, lift=0.0):
    IC = fm['ice']; ft = (foot[0], foot[1] - lift)
    m = C.limb([top, lerp(top, ft, 0.55), ft], [r, r * 0.85, r * 0.9]) & (C.yy < G)
    C.paint(m, IC, steps=[1, 2, 3] if far else [2, 3, 4], mix=0.3, flat=0.4)
    toe = C.ell(ft[0] + 1, ft[1] - 1, r * 1.05, 3.2) & (C.yy < G); C.paint(toe, IC, steps=[1, 2], mix=0.0)
    for k in (-1, 0, 1): C.set(C.cap((ft[0] + k * r * 0.6, ft[1] - 3), (ft[0] + k * r * 0.6, ft[1] + 1), 0.5) & toe, 0, IC)
    C.set(m & C.cap(lerp(top, ft, 0.3), lerp(top, ft, 0.9), 0.7) & (C.xx < lerp(top, ft, 0.5)[0] - r * 0.3), 5, IC)   # a glint down its edge
    return m


def draw(fm, view='side', bx=0.0, by=0.0, rear=0.0, crash=0.0, gait=0.0, beat=0.0, hurt=False, head=0.0):
    C = Canvas(S); IC, DP, SP, SN, HT = fm['ice'], fm['deep'], fm['spike'], fm['snow'], fm['heart']
    if view != 'side': return draw_front(fm, C, view, gait, beat)
    tilt = rear * 0.5 - crash * 0.1
    cx, cy = 62 + bx - rear * 6, 86 + by - rear * 8 + crash * 4
    P = lambda o: add((cx, cy), rot(o, tilt))
    sh = P((28, 2)); hp = P((-28, 2))
    body = C.ell(cx, cy, 42, 26, -tilt) | C.ell(*P((24, -6)), 22, 24, -tilt)
    C.body_light(body, flat=0.3, top=0.35)
    sw = math.sin(gait) * 6
    fr_far = (sh[0] + 6 - sw + rear * 22 + crash * 8, G - 2 - rear * 30); hd_far = (hp[0] - 2 + sw, G - 2)      # 1.0.1: a raised forefoot reaches out ahead of the chest, its leg showing
    pillar(C, fm, add(sh, (6, -2)), fr_far, 9, True, max(0, math.sin(gait)) * 3)
    pillar(C, fm, add(hp, (4, -2)), hd_far, 10, True, max(0, -math.sin(gait)) * 3)
    # spikes along its back (behind the body's edge)
    for k, (u, h) in enumerate(((-34, 10), (-24, 16), (-12, 22), (0, 26), (12, 24), (24, 18), (32, 12))):
        b = P((u, -22 - abs(u) * 0.05)); t = P((u - 4, -22 - h))
        blade(C, SP, add(b, (0, 4)), t, 3.4 + h * 0.12)
    C.paint(body, IC, steps=[1, 2, 3, 4], mix=0.6, pw=1.1, flat=0.3)
    # the deep blue under the surface, and the heart in it
    deep = C.poly([P(p) for p in ((-18, -6), (-4, -12), (10, -9), (24, -14), (34, -2), (30, 12), (14, 16), (-6, 14), (-20, 6))]) & body
    C.paint(deep, DP, steps=[2, 3, 4], mix=0.5, edge=False, cast=False)
    C.set(deep & ~shift(deep, 1, 0), 5, DP)
    for a, b in ((P((-14, -4)), P((-2, 6))), (P((20, -10)), P((28, 6))), (P((0, 14)), P((16, 10)))):     # fractures in the ice
        C.set(C.cap(a, b, 0.5) & body, 1, IC)
    hc = P((2, 2)); br = 6 + beat * 1.5
    shadow = C.ell(hc[0] - 4, hc[1] + 2, 12, 9) & deep; C.set(shadow, 1, DP)                       # the dark of the thing frozen in it
    C.flat(C.ell(*hc, br + 3, br + 2) & deep, HT, 0, glow=True)
    hm = C.blob([add(hc, p) for p in ((-br, -br * 0.4), (-br * 0.4, -br), (0, -br * 0.5), (br * 0.4, -br), (br, -br * 0.4), (0, br))], 2)
    C.flat(hm, HT, 2 + int(beat > 0.5), glow=True); C.flat(C.ell(hc[0] - 1.5, hc[1] - 2, 2.2, 1.6), HT, 5, glow=True)
    # the snow crust on its back
    crust = body & (C.yy < P((0, -18))[1] + (C.xx - cx) * math.tan(-tilt) + np.sin(C.xx * 0.35) * 2.0)
    C.paint(crust, SN, steps=[2, 3, 4], mix=0.5, edge=False)
    C.set(crust & ~shift(crust, -1, 0) & body, 1, SN)
    # near legs
    fr_near = (sh[0] - 2 + sw + rear * 26 + crash * 12, G - 2 - rear * 34); hd_near = (hp[0] + 4 - sw, G - 2)
    pillar(C, fm, add(hp, (-2, 4)), hd_near, 11, False, max(0, math.sin(gait)) * 3)
    pillar(C, fm, add(sh, (-2, 4)), fr_near, 11, False, max(0, -math.sin(gait)) * 3)
    # the head, low between its tusks
    hd = P((46 + head * 4, 4 + head * 8)); ha = tilt * 0.6 - head * 0.3
    Q = lambda o: add(hd, rot(o, ha))
    for side_, far in ((-1, True), (1, False)):
        b = Q((6, 10 + side_ * 1)); t1 = Q((16, 22)); t2 = Q((26, 16))
        tusk = C.limb([b, t1, t2], [3.6, 2.8, 0.9]); C.paint(tusk, SP, steps=[2, 3] if far else [2, 3, 4, 5], mix=0.3)
        if side_ == -1:
            h = C.poly([Q(p) for p in ((-14, -10), (-2, -16), (12, -14), (24, -6), (26, 4), (18, 12), (4, 14), (-12, 10))])
            C.paint(h, IC, steps=[2, 3, 4, 5], mix=0.5, flat=0.6)
            jw = C.poly([Q(p) for p in ((8, 6), (24, 5), (22, 9), (10, 10))]); C.flat(jw, fm['deep'], 0)
            for x in (11, 15, 19): blade(C, R(['coal:2', 'salt:0', 'salt:1', 'salt:2', 'salt:4']), Q((x, 5)), Q((x + 0.5, 8.5)), 1.0, glint=False)
            C.paint(h & C.ell(*Q((-2, -10)), 14, 5), SN, steps=[2, 3, 4], mix=0.5, edge=False)
            C.set(C.cap(Q((8, 9)), Q((18, 6)), 0.7) & h, 1, IC)
            eye(C, fm['spike'], *Q((12, -5)), 3.0, 0.8 if hurt else 1.6, ha - 0.25, sock=DP, sock_step=0, socket=1.6, hot=5)
            for b_, t_ in (((-6, -12), (-14, -26)), ((2, -15), (-2, -30)), ((10, -13), (12, -24))): blade(C, SP, Q(b_), Q(t_), 3.0)
    top_light(C, [IC, SN])
    return C.image()


def draw_front(fm, C, view, gait, beat):
    IC, DP, SP, SN, HT = fm['ice'], fm['deep'], fm['spike'], fm['snow'], fm['heart']; cx = 72; back = view == 'back'
    body = C.ell(cx, 86, 34, 30); C.body_light(body, flat=0.3, top=0.35)
    for k, (dx, h) in enumerate(((-18, 14), (-9, 22), (0, 28), (9, 22), (18, 14))):
        blade(C, SP, (cx + dx, 64), (cx + dx * 1.3, 60 - h), 3.6 + h * 0.1)
    for sgn in (-1, 1):
        for far, dx, r in ((True, 22, 9), (False, 20, 11)):
            if far == back: continue
            lift = max(0, math.sin(gait + (sgn > 0) * 3.1)) * 3
            pillar(C, fm, (cx + sgn * dx, 98), (cx + sgn * (dx + 2), G - 2), r, far, lift)
    C.paint(body, IC, steps=[1, 2, 3, 4], mix=0.6, pw=1.1, flat=0.3)
    if not back:
        deep = C.poly([(cx - 20, 84), (cx - 8, 76), (cx + 6, 80), (cx + 20, 78), (cx + 22, 96), (cx + 8, 106), (cx - 12, 104)]) & body
        C.paint(deep, DP, steps=[2, 3, 4], mix=0.5, edge=False, cast=False)
        br = 6 + beat * 1.5; hc = (cx, 92)
        C.flat(C.ell(*hc, br + 3, br + 2) & deep, HT, 0, glow=True)
        hm = C.blob([add(hc, p) for p in ((-br, -br * 0.4), (-br * 0.4, -br), (0, -br * 0.5), (br * 0.4, -br), (br, -br * 0.4), (0, br))], 2)
        C.flat(hm, HT, 2 + int(beat > 0.5), glow=True)
    crust = body & (C.yy < 70 + np.sin(C.xx * 0.35) * 2.0); C.paint(crust, SN, steps=[2, 3, 4], mix=0.5, edge=False)
    for sgn in (-1, 1):
        for far, dx, r in ((True, 22, 9), (False, 20, 11)):
            if far != back: continue
            pillar(C, fm, (cx + sgn * dx, 102), (cx + sgn * (dx + 2), G - 2), r, False, max(0, math.sin(gait + (sgn > 0) * 3.1)) * 3)
    if not back:
        hd = (cx, 100)
        for sgn in (-1, 1):
            tusk = C.limb([(cx + sgn * 8, 108), (cx + sgn * 16, 118), (cx + sgn * 12, 128)], [3.6, 2.8, 0.9]); C.paint(tusk, SP, steps=[2, 3, 4, 5], mix=0.3)
        h = C.poly([(cx - 15, 88), (cx - 6, 84), (cx + 6, 84), (cx + 15, 88), (cx + 16, 104), (cx + 8, 116), (cx - 8, 116), (cx - 16, 104)])
        C.paint(h, IC, steps=[2, 3, 4, 5], mix=0.5, flat=0.6)
        C.flat(C.poly([(cx - 7, 108), (cx + 7, 108), (cx + 5, 113), (cx - 5, 113)]), DP, 0)
        for sgn in (-1, 1): blade(C, SP, (cx + sgn * 8, 86), (cx + sgn * 16, 72), 3.0); C.paint(h & C.ell(cx, 88, 15, 5), SN, steps=[2, 3, 4], mix=0.5, edge=False)
        for sgn in (-1, 1):
            tusk = C.limb([(cx + sgn * 8, 108), (cx + sgn * 16, 118), (cx + sgn * 12, 128)], [3.6, 2.8, 0.9]) & ~h
            C.paint(tusk, SP, steps=[2, 3, 4, 5], mix=0.3)
            eye(C, SP, cx + sgn * 7, 97, 3.0, 1.5, sgn * 0.4, sock=DP, sock_step=0, socket=1.6, hot=5)
    top_light(C, [IC, SN])
    return C.image()


def frames(fm):
    D = lambda **k: draw(fm, **k)
    return [D(beat=0), D(beat=1, by=1),
            D(gait=0.0), D(gait=1.57, by=-1), D(gait=3.14), D(gait=4.71, by=-1),
            D(rear=0.5, beat=1, head=-0.3),                                                         # 6 rearing
            D(crash=1.0, beat=1, head=0.6, by=4),                                                   # 7 crashing down
            D(rear=0.25, hurt=True, beat=0, head=-0.5, bx=-4),                                      # 8 hurt
            D(rear=1.0, beat=1, head=-0.5),                                                         # 9 reared right up
            D(crash=0.4, beat=1, head=0.3, by=2),                                                   # 10 rising
            D(view='front', gait=0), D(view='front', gait=3.1, beat=1), D(view='back', gait=0), D(view='back', gait=3.1)]


if __name__ == '__main__':
    main('boss_tundra', frames, FORMS)
