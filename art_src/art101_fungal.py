"""1.0: THE ELDER MOREL (144 px frames): the giant fungus at the heart of the hollow.

A morel mushroom grown as tall as a tower's door, and old. Its cap is a tall dark cone of honeycomb, every pit of it holding a speck
of pale green light; its stalk is thick and pale and wrinkled, and in it is a face: a heavy frowning brow, two eyes glowing deep in
their pits, a long beard of hanging root and mould. It stands on a spread of roots like the fingers of a hand, small mushrooms
crowding round its foot. When it strikes, its cap swells and bursts out a cloud of glowing spores.

Frames (the game's): 0-1 still, the pits pulsing; 2-5 creeping on its roots; 6 the cap swelling; 9 swollen, the light bright; 7 the
burst, spores flying; 10 settling; 8 hurt; 11-12 toward you; 13-14 away."""
import math
import numpy as np
from art101_rig import Canvas, R, shift, forms, rot, add, lerp, blade, eye, seams, top_light, main
from art281_kit import step

S = 144; G = 141.0
FORMS = forms(dict(cap=['ink:0', 'cloth_purple:0', 'cloth_brown:0', 'cloth_brown:1', 'cloth_brown:2', 'cloth_brown:3', 'cloth_brown:4'],
                   stalk=['ink:0', 'bark_pale:0', 'bark_pale:1', 'bark_pale:2', 'bark_pale:3', 'bark_pale:4'],
                   root=['ink:0', 'bark_dark:0', 'bark_dark:1', 'bark_dark:2', 'bark_dark:3'],
                   small=['ink:0', 'petal_violet:0', 'petal_violet:1', 'petal_violet:2', 'petal_violet:3'],
                   glow=['moss_fungal:1', 'magic_teal:0', 'magic_teal:1', 'magic_teal:2', 'magic_teal:3', 'magic_teal:4']),
              ['', 'Wildmark', 'Dusk', 'Frost', 'Gilded'], dict(cap='main', root='dark', glow='glow', small='accent'))


def cap(C, fm, base, w, h, swell, glow, lean=0.0, ang=0.0, squash=0.0):
    """ang: how far over it is tipped (1.18.0)."""
    CA, GL = fm['cap'], fm['glow']; bx, by = base; Q = lambda o: add(base, rot(o, ang)); ca, sa = math.cos(ang), math.sin(ang)
    w = w * (1 + swell * 0.18 + squash * .16); h = h * (1 + swell * 0.06 - squash * .2)
    pts = [Q(p) for p in ((-w, 0), (-w * 0.95, -h * 0.3), (-w * 0.7 + lean * 4, -h * 0.7), (lean * 8, -h),
           (w * 0.7 + lean * 4, -h * 0.7), (w * 0.95, -h * 0.3), (w, 0), (0, 4))]
    m = C.blob(pts, 2)
    C.paint(m, CA, steps=[2, 3, 4, 5], mix=0.55)
    # the honeycomb: irregular pits between raised ridges (cells around scattered points); some pits hold light
    rng = np.random.RandomState(9)
    ys, xs = np.nonzero(m)
    pts = []
    for r_ in range(9):
        for c_ in range(6):
            pts.append(((c_ - 2.5 + (r_ % 2) * 0.5) * w * 0.36 + (rng.rand() - 0.5) * 4, -h * (r_ + 0.5) / 9 + (rng.rand() - 0.5) * 3))
    P_ = np.array(pts); X_, Y_ = C.xx[ys, xs] - bx, C.yy[ys, xs] - by; U_, V_ = X_ * ca - Y_ * sa, X_ * sa + Y_ * ca
    d = np.sqrt((U_[:, None] - P_[:, 0]) ** 2 + ((V_[:, None] - P_[:, 1]) * 1.3) ** 2)
    o = np.argsort(d, axis=1)[:, :2]; dd = np.take_along_axis(d, o, axis=1)
    ridge = np.zeros_like(m); ridge[ys, xs] = (dd[:, 1] - dd[:, 0]) < 1.6
    near = np.zeros(m.shape, int); near[ys, xs] = o[:, 0]
    depth = np.zeros(m.shape); depth[ys, xs] = dd[:, 0]
    pit = m & ~ridge
    C.set(pit, 1, CA); C.set(pit & (depth < 2.2), 0, CA)
    C.set(pit & shift(ridge, 1, 0), 2, CA)                           # the lit lip under each ridge
    lit_cells = [i for i in range(len(pts)) if (i * 7) % 3 == 0]
    for i in lit_cells:
        cell = pit & (near == i) & (depth < 2.6)
        C.flat(cell, GL, 2 + int(glow > 0.5) + int(glow > 0.85), glow=True)
        C.flat(cell & (depth < (1.2 if glow < 1 else 2.0)), GL, 5, glow=True)
    return m


def roots(C, fm, cx, gait, far):
    RO = fm['root']
    for k, (dx, ln) in enumerate(((-30, 1.0), (-14, 0.8), (12, 0.8), (30, 1.0)) if not far else ((-22, 0.7), (22, 0.7))):
        sw = math.sin(gait + k * 1.7) * 3
        a = (cx + dx * 0.3, G - 18); b = (cx + dx * 0.8 + sw, G - 6); c = (cx + dx * 1.2 + sw, G - 2)
        m = C.limb([a, b, c], [5.5, 4, 1.8]) & (C.yy < G)
        C.paint(m, RO, steps=[1, 2] if far else [1, 2, 3], mix=0.3)


def tendril(C, fm, a, up, reach, sgn, far, wave=0.0):
    """One of its great roots torn out of the ground: up is how high it is raised, reach how far out it comes down."""
    RO = fm['root']; pts = [a, add(a, (sgn * 10, -8 - up * 10)), add(a, (sgn * (18 + reach * 8), -10 - up * 30)), add(a, (sgn * (26 + reach * 20) + wave * 4, -4 - up * 46)), add(a, (sgn * (30 + reach * 34) + wave * 8, 8 - up * 50 + (1 - up) * 4))]
    m = C.limb(pts, [8, 7, 5.4, 3.8, 1.4]) & (C.yy < G); C.paint(m, RO, steps=[1, 2] if far else [1, 2, 3, 4], mix=0.4)
    for i in (1, 2, 3): C.paint(C.limb([pts[i], add(pts[i], (sgn * 3, 7))], [1.6, .7]) & ~C.op.copy(), RO, steps=[2, 3], mix=0.0)
def draw(fm, view='side', bob=0.0, swell=0.0, glow=0.4, hurt=False, gait=None, burst=0.0, lean=0.0, sway=0.0, open_=0.0, ang=0.0, roots_=None, down=0.0, rage=0.0, squash=0.0):
    """1.0.1: a bigger face in a shorter stalk, the stalk swaying as it creeps and rearing as it swells, a side view in profile
    (one eye, the nose and beard jutting forward), the spores blown out forward. 1.18.0: ang: how far over the top of it is bent, the face and the cap
    with it; down: how far it has sunk; roots_: (how high, how far out) its great roots are thrown; rage: the light in its eyes."""
    ang = -ang; C = Canvas(S); CA, SK, RO, SM, GL = fm['cap'], fm['stalk'], fm['root'], fm['small'], fm['glow']      # ang: above 0 is forward
    front = view != 'side'; back = view == 'back'; g_ = 0.0 if gait is None else 2 * math.pi * gait
    cx = 66.0 if not front else 72.0; L = 62.0 - bob - down; ba = (cx, G - 13); top = add(ba, rot((sway * .4, -L), ang * .8)); tx, top_y = top[0] + sway * .6, top[1]; T = lambda o: add((tx, top_y), rot(o, ang))
    mid = add(ba, rot((0, -L * .5), ang * .35))
    stalk = C.limb([ba, mid, (tx, top_y)], [18.5, 16.5, 16]) | C.blob([(cx - 21, G - 8), (cx - 17, G - 22), (cx + 17, G - 22), (cx + 22, G - 8), (cx, G - 4)], 1); stalk &= C.yy < G - 2      # (it ends on the ground, not under it)
    C.body_light(stalk | C.ell(*T((0, -26)), 30, 30), flat=0.2, top=0.3)
    roots(C, fm, cx, g_, True)
    if roots_ is not None:
        for sg in (-1, 1): tendril(C, fm, (cx + sg * 14, G - 14), roots_[0], roots_[1], sg, True, roots_[2] if len(roots_) > 2 else 0.0)
    C.paint(stalk, SK, steps=[1, 2, 3, 4], mix=0.5)
    for k in range(8):                                                # wrinkles down the stalk
        x = -15 + k * 4.3; C.set((C.cap(T((x, 4)), add(mid, rot((x, 0), ang * .5)), 0.5) | C.cap(add(mid, rot((x, 0), ang * .5)), (cx + x + math.sin(k) * 2, G - 14), 0.5)) & stalk, 1, SK)
    roots(C, fm, cx, g_, False)
    def face_():
        fc = T((9 if not front else 0, 12)); F = lambda o: add(fc, rot(o, ang))
        C.paint(C.ell(*F((0, 6)), 15 if front else 11, 14, -ang) & stalk, SK, steps=[2, 3, 4], mix=0.4, edge=False)      # the face swells from the stalk
        r_ = rage * 2.0
        if front:                                                     # a heavy frowning brow over both eyes
            brow = C.poly([F(p) for p in ((-15, -7 - r_), (-2, -2 + r_), (2, -2 + r_), (15, -7 - r_), (15, -2 - r_), (2, 2 + r_), (-2, 2 + r_), (-15, -2 - r_))]); eyes = (-8, 8)
        else:                                                         # in profile: one eye, the brow jutting forward
            brow = C.poly([F(p) for p in ((-9, -5 - r_), (10, -3), (12, 1), (-9, 1 - r_))]); eyes = (2,)
        C.paint(brow & stalk if front else brow, SK, steps=[3, 4], mix=0.3)
        for dx in eyes:
            eye(C, GL, *F((dx, 4)), 3.0 + rage * .8, 0.8 if hurt else 2.0 + rage * .9, -ang, sock=SK, sock_step=0, socket=2.0, hot=5, shut=hurt)
            if rage > .6: [C.flat(C.cap(F((dx, 4)), F((dx + (q - 1) * 5 + (0 if front else 6), -3 - 3 * (q % 2))), 0.7) & ~C.ell(*F((dx, 4)), 3, 2), GL, 3, glow=True) for q in range(3)]
        if front: nose = C.poly([F(p) for p in ((-3, 2), (3, 2), (4, 12), (-4, 12))])
        else: nose = C.blob([F(p) for p in ((6, 1), (13, 8), (15, 13), (8, 13), (4, 6))], 1)
        C.paint(nose, SK, steps=[2, 3, 4], mix=0.3)
        mo = C.ell(*F((0 if front else 6, 16 + open_)), (6 if front else 4) + open_ * 2, 1.0 + open_ * 3.5, -ang)      # a frowning mouth, wide open when it bursts
        C.flat(mo & C.op, RO, 0)
        for k in range(7):                                            # beard of hanging root and mould
            x = -(10 if front else 4) + k * (3.3 if front else 2.4); ln = 18 + (k % 3) * 6 - abs(k - 3) * 2; d = 0 if front else 4; r0 = F((x, 18 + open_ * 5)); h_ = ang * 20
            C.paint(C.limb([r0, add(r0, (d + math.sin(k + g_) * 2 + h_ * .3, ln * 0.6)), add(r0, (d * 1.6 + 1 + h_ * .4, ln))], [1.9, 1.4, 0.6]) & (C.yy < G),
                    RO, steps=[2, 3, 4] if k % 2 else [1, 2, 3], mix=0.2)
    if not back: face_()
    if roots_ is not None:
        for sg in (-1, 1): tendril(C, fm, (cx + sg * 17, G - 9), roots_[0] * .8, roots_[1] * 1.15, sg, False, roots_[2] if len(roots_) > 2 else 0.0)
    cap(C, fm, T((0, 2)), 31, 56, swell, glow, lean, ang, squash)
    for k, (dx, hh) in enumerate(((-28, 8), (-22, 12), (24, 10), (30, 7), (-34, 6))):
        x = cx + dx; st = C.cap((x, G - 1), (x, G - hh), 1.4) & (C.yy < G); C.paint(st, SK, steps=[2, 3], mix=0.0)
        cp = C.ell(x, G - hh, 4.0 + hh * 0.15, 2.6); C.paint(cp, SM, steps=[1, 2, 3], mix=0.0)
        C.flat(C.ell(x - 1, G - hh - 1, 0.8, 0.6), GL, 4, glow=True)
    if burst > 0 or swell > 0.6:                                       # the spores: blown out forward (and up) when it bursts
        rng = np.random.RandomState(4); wide = C.xx.shape[0] > 144
        for k in range(26 if burst else 7):
            if burst and not front: a = -2.6 + rng.rand() * 3.0                    # thrown out over the cap, most of it forward and up
            else: a = rng.rand() * 2 * math.pi
            d = (18 + rng.rand() * 14) * (0.55 + burst * 0.45) * (1.35 if wide else 1)
            p = add(T((0, -30)), (4 * (burst > 0 and not front) + math.cos(a) * d * 1.05, math.sin(a) * d * 0.75))
            r_ = 1.0 + rng.rand() * 1.8
            if wide and not (-27 < p[0] < 171): continue
            m = C.ell(*p, r_ + 1, r_ + 1)
            if not wide: m &= (C.yy > 2) & (C.xx > 2) & (C.xx < S - 3)      # 1.0.1: drawn over the cap, a cloud bursting out of it
            if not burst: m &= ~C.op.copy()
            C.flat(m, GL, 1, glow=True); C.flat(C.ell(*p, r_ * 0.6, r_ * 0.6) & m, GL, 3 + (k % 2), glow=True)
    top_light(C, [CA, SK])
    return C.image()


def frames(fm):
    """Its own sheet: twenty-five pictures, as every creature's (Creature.STEPS)."""
    D = lambda **k: draw(fm, **k); side = [D(gait=i / 8.0, sway=4.5 * math.sin(i * .785), lean=0.35 * math.sin(i * .785 + .6), bob=(1, 0, -1, 0)[i % 4], ang=0.04 * math.sin(i * .785)) for i in range(8)]
    fr = [D(view=v, gait=i / 4.0, sway=(3, 0, -3, 0)[i], glow=(.4, .6)[i % 2], bob=(0, -1)[i % 2]) for v in ('front', 'back') for i in range(4)]
    return [D(glow=0.4), D(glow=0.6, bob=1, sway=-1), side[0], side[2], side[4], side[6],
            D(swell=0.5, glow=0.7, lean=-0.5, sway=-5), D(swell=0.2, burst=1.0, glow=1.0, bob=2, lean=0.6, sway=6, open_=1.0), D(hurt=True, glow=0.2, lean=-0.9, bob=2, sway=-6), D(swell=1.0, glow=0.95, bob=-2, lean=-0.7, sway=-6, open_=0.4), D(swell=0.3, glow=0.6, burst=0.4, sway=2, open_=0.3),
            fr[0], fr[2], fr[4], fr[6], side[1], side[3], side[5], side[7], fr[1], fr[5],
            D(view='front', swell=0.9, glow=0.95, bob=-2, open_=0.4, rage=.6), D(view='front', burst=1.0, glow=1.0, bob=2, open_=1.0, rage=.6), D(view='back', swell=0.9, glow=0.95, bob=-2), D(view='back', burst=1.0, glow=1.0, bob=2)]


if __name__ == '__main__':
    main('boss_fungal', frames, FORMS)
