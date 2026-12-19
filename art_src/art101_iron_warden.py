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
    IR, DK = fm['iron'], fm['dark']
    f = C.ell(*at, r, r * 0.9, ang)
    C.paint(f, IR, steps=[1, 2, 3] if far else [1, 2, 3, 4], mix=0.4)
    for k in (-1, 0, 1):                                              # knuckle plates
        p = add(at, rot((r * 0.55, k * r * 0.45), ang)); kn = C.ell(*p, r * 0.32, r * 0.3) & f
        C.set(kn, 2 if far else 4, IR); C.set(kn & ~shift(kn, 1, 0), 1, IR)
    return f


def arm(C, fm, sh, fs, near, chain_ph=0.0, raise_=False):
    IR, DK, TR = fm['iron'], fm['dark'], fm['trim']
    el = ik(sh, fs, 22, 22, 1 if not raise_ else -1)
    up = C.limb([sh, el], [7.5, 7.0]); fo = C.limb([el, fs], [8.5, 9.5])
    C.paint(up, DK, steps=[1, 2, 3] if near else [1, 1, 2], mix=0.3)
    C.paint(fo, IR, steps=[1, 2, 3, 4] if near else [1, 2, 3], mix=0.4)
    seams(C, fo, IR, period=7, ang=math.atan2(fs[1] - el[1], fs[0] - el[0]), amp=0.5, origin=el)
    wr = lerp(el, fs, 0.72); cuff = C.cap(lerp(el, fs, 0.62), lerp(el, fs, 0.82), 10.5)
    C.paint(cuff & ~C.ell(*fs, 10, 9), TR, steps=[1, 2] if near else [1, 1], mix=0.3)
    f = fist(C, fm, add(fs, (0, 1)), 11.5 if near else 10.5, math.atan2(fs[1] - el[1], fs[0] - el[0]) * 0 , far=not near)
    if near:                                                          # the broken chain off the shackle
        p = add(wr, (-4, 6)); g = 0
        for i in range(4):
            q = add(p, (-1.5 + math.sin(chain_ph + i) * 1.5, 5.0))
            ln = C.ell(*lerp(p, q, 0.5), 1.6 + (i % 2) * 0.6, 2.8 - (i % 2) * 0.8) & ~C.ell(*lerp(p, q, 0.5), 0.6, 1.4 - (i % 2) * 0.6)
            ln &= (~C.op.copy() | ~f) & (C.yy < G)
            C.paint(ln, TR, steps=[2, 3], mix=0.0, edge=False); p = q
    return el


def draw(fm, view='side', lean=0.0, fx=0.0, fy=0.0, raise_=0.0, slam=0.0, step=0.0, hurt=False, pulse=0.0, bob=0.0):
    C = Canvas(S); IR, DK, TR, GL = fm['iron'], fm['dark'], fm['trim'], fm['glow']
    if view != 'side': return draw_front(fm, C, view, pulse, step)
    hx, hy = 58.0, 106.0 + bob
    P = lambda o: add((hx, hy), rot(o, -lean))
    head = P((30, -50)); shN = P((2, -38)); shF = P((-14, -40))
    if raise_ > 0:
        fN = lerp((100, 130), P((10, -92)), raise_); fF = lerp((60, 131), P((-12, -90)), raise_)
    elif slam > 0:
        fN = (116, 129); fF = (100, 131)
    else:
        fN = (98 + fx, 129 + fy); fF = (70 - fx * 0.5, 131)
    torso_pts = [(-12, 0), (-24, -18), (-28, -42), (-14, -54), (14, -56), (30, -46), (34, -26), (20, -6), (12, 2)]
    sil = C.blob([P(p) for p in torso_pts], 2)
    C.body_light(sil, flat=0.2, top=0.3)
    def leg(dx, near):
        hip = P((dx, -2)); ft = (hip[0] + (10 if near else -8) + step * (8 if near else -8), G - 5 - (max(0, step if near else -step) * 5))
        kn = ik(hip, ft, 15, 14, -1)
        m = (C.limb([hip, kn], [10, 9]) | C.limb([kn, ft], [8.5, 7.5])) & (C.yy < G)
        C.paint(m, IR if near else DK, steps=[1, 2, 3] if near else [1, 1, 2], mix=0.3)
        boot = C.blob([(ft[0] - 10, G), (ft[0] - 10, ft[1] - 3), (ft[0] + 2, ft[1] - 6), (ft[0] + 12, ft[1]), (ft[0] + 13, G)], 1) & (C.yy < G)
        C.paint(boot, IR, steps=[1, 2, 3] if near else [1, 1, 2], mix=0.3); seams(C, boot, IR, period=6, ang=0, amp=0, origin=ft)
        C.set(C.ell(*kn, 5.5, 5.5) & m, 3 if near else 2, IR)
    leg(-8, False)
    arm(C, fm, shF, fF, False, raise_=raise_ > 0.3)
    C.paint(C.ell(*shF, 13, 11, 0.2), IR, steps=[1, 2, 3], mix=0.5)
    body = C.blob([P(p) for p in torso_pts], 2)
    C.paint(body, IR, steps=[1, 2, 3, 4], mix=0.55, pw=1.2)
    seams(C, body, IR, period=12, ang=1.57 - lean, amp=0.8, origin=(hx, hy), lit=1)
    C.paint(body & (C.yy > P((0, -10))[1]), DK, steps=[1, 2, 3], mix=0.4, edge=False)            # the dark iron of its waist
    rivets(C, body, IR, [P((x, y)) for x, y in ((-20, -46), (-6, -50), (8, -52), (22, -48), (-22, -24), (-10, -14))])
    gr = C.blob([P(p) for p in ((16, -44), (30, -40), (31, -20), (18, -18))], 1) & body
    C.flat(gr, GL, 0, glow=True)
    pl = 2 + pulse; cc = P((24, -31))
    C.flat(gr & C.ell(*cc, 7, 9), GL, int(min(4, pl)), glow=True); C.flat(gr & C.ell(*cc, 3, 5), GL, int(min(5, pl + 1)), glow=True)
    for k in range(3):
        x = 19 + k * 4.5; bar = C.cap(P((x, -43)), P((x + 0.5, -18)), 1.0) & gr
        C.paint(bar, DK, steps=[2, 3], mix=0.0, edge=False)
    leg(10, True)
    hm = C.blob([add(head, p) for p in ((-9, 6), (-10, -6), (-4, -12), (6, -12), (11, -6), (12, 4), (4, 8))], 2)
    C.paint(hm, IR, steps=[1, 2, 3, 4], mix=0.5)
    sl = C.cap(add(head, (1, -3)), add(head, (12, -2)), 1.4) & hm
    C.flat(C.cap(add(head, (0, -3)), add(head, (12, -2)), 2.3) & hm, DK, 0)
    if hurt: C.flat(sl & C.cap(add(head, (4, -3)), add(head, (8, -2.5)), 0.8), GL, 3, glow=True)
    else: C.flat(sl, GL, 3, glow=True); C.flat(sl & C.ell(*add(head, (9, -2.5)), 2.5, 1.2), GL, 5, glow=True)
    blade(C, IR, add(head, (-2, -11)), add(head, (-10, -20)), 2.4)
    arm(C, fm, shN, fN, True, chain_ph=bob, raise_=raise_ > 0.3)
    pn = C.ell(*shN, 14, 12, -0.2); C.paint(pn, IR, steps=[1, 2, 3, 4, 5], mix=0.5)
    C.paint(pn & C.ell(shN[0], shN[1] + 8, 14, 4), TR, steps=[1, 2], mix=0.5, edge=False)
    seams(C, pn, IR, period=6, ang=1.57, amp=0, origin=shN)
    rivets(C, pn, IR, [add(shN, (-7, 4)), add(shN, (0, 6)), add(shN, (7, 4))])
    if slam > 0:
        for dx, dy, a in ((-14, 0, 0.4), (16, -1, -0.3), (2, 1, 0.0), (22, 0, -0.7)):
            p = (110 + dx, G - 2 + dy); C.paint(C.tri(p, add(p, (math.sin(a) * 6 + 3, -6)), add(p, (6, 0))) & (C.yy < G) & ~C.op.copy(),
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
    C.paint(body, IR, steps=[1, 2, 3, 4], mix=0.55, pw=1.2)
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
            D(step=1.0, bob=-1, fx=4), D(step=0.0, bob=0), D(step=-1.0, bob=-1, fx=-4), D(step=0.0, bob=0),
            D(raise_=0.55, lean=-0.06, pulse=1),                                                    # 6 fists going up
            D(slam=1.0, lean=0.22, pulse=2, bob=6),                                                 # 7 the slam
            D(lean=-0.14, hurt=True, fx=-6, fy=-6),                                                 # 8 hurt
            D(raise_=1.0, lean=-0.12, pulse=2),                                                     # 9 fists high
            D(lean=0.1, pulse=1, bob=3, fx=8),                                                      # 10 straightening
            D(view='front', step=0.6), D(view='front', step=-0.6, pulse=1), D(view='back', step=0.6), D(view='back', step=-0.6)]


if __name__ == '__main__':
    main('boss_iron_warden', frames, FORMS)
