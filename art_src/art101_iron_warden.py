"""1.0: THE IRON WARDEN (144 px frames): built to keep something in.

A hunched gaoler of riveted iron, all shoulders and fists. Its head is a small helm sunk between two great round pauldrons, a single
slit of blue light for a face; its chest is a barred grate with the blue fire it runs on behind the bars. Its arms hang to the ground
and end in fists like the heads of rams for breaking gates, each wrist still in a shackle with a length of broken chain. It walks on
two short heavy legs. To strike it lifts both fists over its head and brings them down.

Frames (the game's): 0-1 standing, its core pulsing; 2-5 the heavy walk; 6 fists going up; 9 fists high over its head; 7 the slam,
fists into the ground; 10 straightening; 8 hurt, rocked back; 11-12 coming toward you; 13-14 going away."""
import math
import numpy as np
from art101_rig import Canvas, R, shift, forms, rot, add, lerp, ik, blade, eye, seams, top_light, main

S = 144; G = 141.0
FORMS = forms(dict(iron=['ink:0', 'iron:0', 'iron:1', 'iron:2', 'iron:3', 'iron:4', 'iron:5'],
                   dark=['ink:0', 'coal:1', 'coal:2', 'coal:3', 'coal:4'],
                   trim=['ink:0', 'rust:0', 'rust:1', 'rust:2', 'rust:3', 'rust:4'],
                   glow=['cloth_navy:1', 'magic_blue:0', 'magic_blue:1', 'magic_blue:2', 'magic_blue:3', 'magic_blue:4']),
              ['', 'Wildmark', 'Pale', 'Storm', 'Gilded'], dict(iron='main', dark='dark', trim='accent', glow='glow'))


def rivets(C, mask, ramp, pts):
    for p in pts:
        m = C.ell(*p, 1.0, 1.0) & mask
        C.set(m, len(ramp) - 2, ramp); C.set(shift(m, 1, 1) & mask & ~m, 1, ramp)


def fist(C, fm, at, r=11.0, ang=0.0, far=False):
    """A round fist (the front view's): knuckle plates across its face."""
    IR, DK = fm['iron'], fm['dark']
    f = C.ell(*at, r, r * 0.9, ang)
    C.paint(f, IR, steps=[1, 2, 3] if far else [1, 2, 3, 4], mix=0.4)
    for k in (-1, 0, 1):                                              # knuckle plates
        p = add(at, rot((r * 0.55, k * r * 0.45), ang)); kn = C.ell(*p, r * 0.32, r * 0.3) & f
        C.set(kn, 2 if far else 4, IR); C.set(kn & ~shift(kn, 1, 0), 1, IR)
    return f


def block_fist(C, fm, at, w=13.0, h=11.0, ang=0.0, far=False):
    """1.0.1: a fist like a ram's head for breaking gates: a squared block of iron, knuckle plates along its leading face, dark gaps
    between the fingers, the thumb plate on its near side. ang turns it (0: knuckles forward, resting on them)."""
    IR, DK = fm['iron'], fm['dark']
    pts = [(-w, -h), (w * 0.7, -h), (w, -h * 0.5), (w, h * 0.7), (w * 0.6, h), (-w, h)]
    f = C.blob([add(at, rot(p, -ang)) for p in pts], 2)
    C.paint(f, IR, steps=[1, 2, 3] if far else [1, 2, 3, 4], mix=0.35, k=1.3)
    for k in range(4):
        p = add(at, rot((w * 0.62, -h * 0.72 + k * h * 0.48), -ang)); kn = C.ell(*p, w * 0.3, h * 0.24, -ang) & f
        C.set(kn, 2 if far else 4, IR); C.set(kn & ~shift(kn, 1, 0), 1 if far else 2, IR)
    for k in range(3):
        a = add(at, rot((w * 0.05, -h * 0.48 + k * h * 0.48), -ang)); b = add(at, rot((w * 0.95, -h * 0.48 + k * h * 0.48), -ang))
        C.set(C.cap(a, b, 0.55) & f, 1, IR)
    if not far:
        th = C.ell(*add(at, rot((-w * 0.2, -h * 0.35), -ang)), w * 0.42, h * 0.36, -ang) & f
        C.set(th, 3, IR); C.set(th & ~shift(th, -1, 0), 1, IR)
    return f


def side_arm(C, fm, sh, el, wr, fist_at, fist_ang, near, chain_ph=0.0, swing=0.0):
    """An arm seen side on: a dark upper arm from under the pauldron, a plated forearm, a rust shackle at the wrist with a length
    of broken chain, and the block fist."""
    IR, DK, TR = fm['iron'], fm['dark'], fm['trim']
    up = C.limb([sh, el], [8.0, 7.0]); fo = C.limb([el, wr], [8.5, 10.0])
    C.paint(up, DK, steps=[2, 3, 4] if near else [1, 1, 2], mix=0.3)
    C.set(C.ell(*el, 6.5, 6.5) & up, 3 if near else 2, DK)
    C.paint(fo, IR, steps=[2, 3, 4, 5] if near else [1, 2, 3], mix=0.3)
    seams(C, fo, IR, period=7, ang=math.atan2(wr[1] - el[1], wr[0] - el[0]), amp=0.4, origin=el)
    f = block_fist(C, fm, fist_at, 13.0 if near else 12.0, 11.0 if near else 10.0, fist_ang, far=not near)
    cuff = C.cap(lerp(el, wr, 0.72), wr, 11.0) & ~f
    C.paint(cuff, TR, steps=[1, 2, 3] if near else [1, 2], mix=0.3)
    if near:
        p = add(lerp(el, wr, 0.86), (-9, 3)); hang = [(math.sin(chain_ph + i * 0.8) * 1.2 - swing * (i + 1) * 0.8, 4.6) for i in range(4)]
        for i, d in enumerate(hang):
            q = add(p, d); c = lerp(p, q, 0.5)
            ln = (C.ell(*c, 1.7, 2.7) & ~C.ell(*c, 0.6, 1.4)) if i % 2 == 0 else C.ell(*c, 1.0, 2.2)
            ln &= ~f & (C.yy < G)
            C.paint(ln, TR, steps=[2, 3], mix=0.0, edge=False, cast=False); p = q
    return f


def draw(fm, view='side', lean=0.0, step=0.0, hurt=False, pulse=0.0, bob=0.0, pose='stand', walk=0.0):
    """1.0.1: the side view redrawn: a hunched gaoler leaning on its fists like an ape, its arms clearly arms (shoulder, elbow,
    shackled wrist, a squared fist on its knuckles), its head sunk low at the front of the shoulders."""
    C = Canvas(S); IR, DK, TR, GL = fm['iron'], fm['dark'], fm['trim'], fm['glow']
    if view != 'side': return draw_front(fm, C, view, pulse, step)
    hx, hy = 52.0, 100.0 + bob
    P = lambda o: add((hx, hy), rot(o, -lean))
    shN = P((30, -40)); shF = P((16, -44)); head = P((50, -34))
    if pose == 'up':
        fN, fF = P((60, -50)), P((48, -56)); aN, aF = -1.3, -1.3
    elif pose == 'high':
        fN, fF = P((36, -76)), P((24, -78)); aN, aF = -1.9, -1.9
    elif pose == 'slam':
        fN, fF = (116.0, G - 12), (102.0, G - 13); aN, aF = 0.0, 0.0
    elif pose == 'hurt':
        fN, fF = P((62, -26)), P((48, -32)); aN, aF = -0.6, -0.6
    else:
        fN = (100.0 + walk * 7, G - 12 - max(0.0, walk) * 6); fF = (82.0 - walk * 7, G - 13 - max(0.0, -walk) * 6); aN = aF = 0.0
    def wrist(fist_at, ang):
        return add(fist_at, rot((-13.0, -3.0), -ang)) if ang != 0.0 else add(fist_at, (-5.0, -12.0))
    def elbow(sh, wr):
        return ik(sh, wr, 24, 23, -1 if pose in ('high', 'up', 'hurt') else 1)
    torso = [(-16, 2), (-21, -14), (-17, -32), (-4, -44), (14, -50), (32, -48), (46, -38), (48, -22), (36, -6), (14, 2)]
    sil = C.blob([P(p) for p in torso], 2)
    C.body_light(sil, flat=0.2, top=0.3)
    def leg(dx, near):
        hip = P((dx, -2)); fx = hip[0] + (6 if near else -2) + step * (9 if near else -9)
        ft = (fx, G - 5 - max(0.0, step if near else -step) * 5)
        kn = ik(hip, ft, 16, 15, 1)
        m = (C.limb([hip, kn], [11, 9.5]) | C.limb([kn, ft], [9.0, 8.0])) & (C.yy < G)
        C.paint(m, IR if near else DK, steps=[1, 2, 3] if near else [1, 1, 2], mix=0.3)
        C.set(C.ell(*kn, 6.0, 6.0) & m, 3 if near else 2, IR if near else DK)
        boot = C.blob([(ft[0] - 11, G), (ft[0] - 11, ft[1] - 4), (ft[0] + 1, ft[1] - 7), (ft[0] + 12, ft[1] - 1), (ft[0] + 14, G)], 1) & (C.yy < G)
        C.paint(boot, IR, steps=[1, 2, 3] if near else [1, 1, 2], mix=0.3); seams(C, boot, IR, period=6, ang=0, amp=0, origin=ft)
    leg(-10, False)
    wF = wrist(fF, aF); side_arm(C, fm, shF, elbow(shF, wF), wF, fF, aF, False)
    pf = C.ell(*shF, 14, 11, -0.2); C.paint(pf, IR, steps=[1, 2, 3], mix=0.5)
    body = C.blob([P(p) for p in torso], 2)
    C.paint(body, IR, steps=[1, 2, 3, 4], mix=0.45, pw=1.35)
    seams(C, body, IR, period=12, ang=1.57 - lean, amp=0.8, origin=(hx, hy), lit=1)
    C.paint(body & (C.yy > P((0, -12))[1]), DK, steps=[1, 2, 3], mix=0.4, edge=False)
    belt = body & C.cap(P((-26, -13)), P((44, -15)), 2.6); C.paint(belt, TR, steps=[1, 2], mix=0.2, edge=False)
    rivets(C, body, IR, [P((x, y)) for x, y in ((-14, -34), (-2, -42), (12, -47), (-18, -20), (-8, -14))])
    gr = C.blob([P(p) for p in ((36, -38), (47, -32), (46, -16), (34, -12))], 1) & body
    C.flat(gr, GL, 0, glow=True); pl = 2 + pulse; cc = P((41, -25))
    C.flat(gr & C.ell(*cc, 6, 9), GL, int(min(4, pl)), glow=True); C.flat(gr & C.ell(*cc, 2.5, 5), GL, int(min(5, pl + 1)), glow=True)
    for k in range(3):
        x = 37 + k * 4; C.paint(C.cap(P((x, -38)), P((x + 0.5, -12)), 1.0) & gr, DK, steps=[2, 3], mix=0.0, edge=False)
    leg(8, True)
    hm = C.blob([add(head, p) for p in ((-9, 7), (-10, -5), (-4, -11), (6, -11), (11, -5), (12, 4), (5, 9))], 2)
    C.paint(hm, IR, steps=[1, 2, 3, 4], mix=0.5)
    C.flat(C.cap(add(head, (0, -2)), add(head, (12, -1)), 2.4) & hm, DK, 0)
    sl = C.cap(add(head, (1, -2)), add(head, (12, -1)), 1.3) & hm
    if hurt: C.flat(sl & C.cap(add(head, (5, -2)), add(head, (9, -1.5)), 0.8), GL, 3, glow=True)
    else: C.flat(sl, GL, 3, glow=True); C.flat(sl & C.ell(*add(head, (9, -1.5)), 2.5, 1.2), GL, 5, glow=True)
    C.set(C.cap(add(head, (-8, 4)), add(head, (10, 6)), 1.0) & hm, 1, IR)
    blade(C, TR, add(head, (-3, -10)), add(head, (-11, -20)), 2.6)
    wN = wrist(fN, aN); side_arm(C, fm, shN, elbow(shN, wN), wN, fN, aN, True, chain_ph=bob + walk, swing=walk * 0.3)
    pn = C.blob([add(shN, p) for p in ((-13, 6), (-12, -5), (-4, -11), (7, -10), (13, -3), (12, 7), (0, 10))], 2)
    C.paint(pn, IR, steps=[1, 2, 3, 4, 5], mix=0.5)
    C.paint(pn & C.cap(add(shN, (-14, 7)), add(shN, (14, 8)), 3.0), TR, steps=[1, 2], mix=0.5, edge=False)
    for k in range(2): C.set(C.cap(add(shN, (-12, -2 + k * 5)), add(shN, (13, -1 + k * 5)), 0.6) & pn, 1, IR)
    rivets(C, pn, IR, [add(shN, (-8, 6)), add(shN, (0, 8)), add(shN, (8, 6))])
    if pose == 'slam':
        for dx, dy, a in ((-14, 0, 0.4), (18, -1, -0.3), (4, 1, 0.0), (24, 0, -0.7), (-6, 1, 0.9)):
            p = (108 + dx, G - 2 + dy); C.paint(C.tri(p, add(p, (math.sin(a) * 6 + 3, -7)), add(p, (6, 0))) & (C.yy < G) & ~C.op.copy(),
                                                 R(['ink:1', 'dirt:1', 'dirt:3', 'dirt:5']), steps=[1, 2, 3], mix=0.0)
    top_light(C, [IR, DK])
    return C.image()


def draw_front(fm, C, view, pulse, step):
    IR, DK, TR, GL = fm['iron'], fm['dark'], fm['trim'], fm['glow']; cx = 72; back = view == 'back'
    sil = C.blob([(cx - 34, 92), (cx - 36, 62), (cx - 18, 46), (cx + 18, 46), (cx + 36, 62), (cx + 34, 92), (cx, 104)], 2)
    C.body_light(sil, flat=0.2, top=0.3)
    for sgn in (-1, 1):                                               # legs
        lift = max(0, step * sgn) * 5
        m = C.limb([(cx + sgn * 13, 100), (cx + sgn * 15, G - 8 - lift)], [11, 9.5])
        C.paint(m, IR, steps=[1, 2, 3], mix=0.3)
        boot = C.ell(cx + sgn * 15, G - 5 - lift, 12, 5) & (C.yy < G); C.paint(boot, IR, steps=[1, 2, 3], mix=0.3)
    body = C.blob([(cx - 30, 96), (cx - 33, 62), (cx - 16, 48), (cx + 16, 48), (cx + 33, 62), (cx + 30, 96), (cx, 106)], 2)
    C.paint(body, IR, steps=[1, 2, 3, 4], mix=0.45, pw=1.35)
    seams(C, body, IR, period=13, ang=1.57, amp=0.8, origin=(cx, 60), lit=1)
    if not back:
        gr = C.blob([(cx - 12, 58), (cx + 12, 58), (cx + 11, 84), (cx - 11, 84)], 1)
        C.flat(gr, GL, 0, glow=True); C.flat(gr & C.ell(cx, 71, 9, 10), GL, int(min(4, 2 + pulse)), glow=True)
        C.flat(gr & C.ell(cx, 71, 4, 5), GL, int(min(5, 3 + pulse)), glow=True)
        for k in range(5):
            bar = C.cap((cx - 9 + k * 4.5, 58), (cx - 9 + k * 4.5, 84), 1.0) & gr; C.paint(bar, DK, steps=[2, 3], mix=0.0, edge=False)
    else:
        for k in range(3):                                            # vents down its back, the fire showing through
            v = C.cap((cx - 10, 60 + k * 9), (cx + 10, 60 + k * 9), 1.6); C.flat(v, GL, 2, glow=True)
    rivets(C, body, IR, [(cx + x, y) for x in (-24, -12, 12, 24) for y in (56, 92)])
    hm = C.blob([(cx - 9, 50), (cx - 10, 38), (cx - 5, 32), (cx + 5, 32), (cx + 10, 38), (cx + 9, 50)], 2)
    C.paint(hm, IR, steps=[1, 2, 3, 4], mix=0.5)
    if not back:
        C.flat(C.cap((cx - 7, 41), (cx + 7, 41), 2.2) & hm, DK, 0); C.flat(C.cap((cx - 6, 41), (cx + 6, 41), 1.1), GL, 3, glow=True)
        C.flat(C.ell(cx, 41, 2.5, 1.0), GL, 5, glow=True)
    blade(C, TR, (cx, 34), (cx + 1, 24), 2.6)
    for sgn in (-1, 1):
        sh = (cx + sgn * 32, 56); fs = (cx + sgn * 40, 124)
        el = (cx + sgn * 44, 90)
        C.paint(C.limb([sh, el], [7.5, 7.0]), DK, steps=[1, 2, 3], mix=0.3)
        fo = C.limb([el, fs], [8.5, 9.5]); C.paint(fo, IR, steps=[1, 2, 3, 4], mix=0.4)
        C.paint(C.cap(lerp(el, fs, 0.6), lerp(el, fs, 0.8), 10.5) & ~C.ell(*fs, 10, 9), TR, steps=[1, 2, 3], mix=0.3)
        fist(C, fm, (fs[0], fs[1] + 2), 11.5)
        pa = C.ell(*sh, 14, 12); C.paint(pa, IR, steps=[1, 2, 3, 4, 5], mix=0.5)
        C.paint(pa & C.ell(sh[0], sh[1] + 9, 14, 4), TR, steps=[1, 2, 3], mix=0.5, edge=False)
        rivets(C, pa, IR, [add(sh, (-7, 5)), add(sh, (0, 7)), add(sh, (7, 5))])
    top_light(C, [IR, DK])
    return C.image()


def frames(fm):
    D = lambda **k: draw(fm, **k)
    return [D(pulse=0), D(pulse=1, bob=1),
            D(step=1.0, bob=-1, walk=1.0), D(step=0.0, bob=0, walk=0.0), D(step=-1.0, bob=-1, walk=-1.0), D(step=0.0, bob=0, walk=0.0),
            D(pose='up', lean=-0.08, pulse=1),                                                      # 6 fists coming up
            D(pose='slam', lean=0.24, pulse=2, bob=8),                                              # 7 the slam
            D(pose='hurt', lean=-0.16, hurt=True),                                                  # 8 hurt, rocked back
            D(pose='high', lean=-0.14, pulse=2, bob=-2),                                            # 9 fists high over its head
            D(lean=0.1, pulse=1, bob=3, walk=0.6),                                                  # 10 straightening
            D(view='front', step=0.6), D(view='front', step=-0.6, pulse=1), D(view='back', step=0.6), D(view='back', step=-0.6)]


if __name__ == '__main__':
    main('boss_iron_warden', frames, FORMS)
