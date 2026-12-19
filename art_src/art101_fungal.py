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

S = 144; G = 141.0
FORMS = forms(dict(cap=['ink:0', 'cloth_purple:0', 'cloth_brown:0', 'cloth_brown:1', 'cloth_brown:2', 'cloth_brown:3', 'cloth_brown:4'],
                   stalk=['ink:0', 'bark_pale:0', 'bark_pale:1', 'bark_pale:2', 'bark_pale:3', 'bark_pale:4'],
                   root=['ink:0', 'bark_dark:0', 'bark_dark:1', 'bark_dark:2', 'bark_dark:3'],
                   small=['ink:0', 'petal_violet:0', 'petal_violet:1', 'petal_violet:2', 'petal_violet:3'],
                   glow=['moss_fungal:1', 'magic_teal:0', 'magic_teal:1', 'magic_teal:2', 'magic_teal:3', 'magic_teal:4']),
              ['', 'Wildmark', 'Dusk', 'Frost', 'Gilded'], dict(cap='main', root='dark', glow='glow', small='accent'))


def cap(C, fm, base, w, h, swell, glow, lean=0.0):
    CA, GL = fm['cap'], fm['glow']; bx, by = base
    w = w * (1 + swell * 0.18); h = h * (1 + swell * 0.06)
    pts = [(bx - w, by), (bx - w * 0.95, by - h * 0.3), (bx - w * 0.7 + lean * 4, by - h * 0.7), (bx + lean * 8, by - h),
           (bx + w * 0.7 + lean * 4, by - h * 0.7), (bx + w * 0.95, by - h * 0.3), (bx + w, by), (bx, by + 4)]
    m = C.blob(pts, 2)
    C.paint(m, CA, steps=[2, 3, 4, 5], mix=0.55)
    # the honeycomb: irregular pits between raised ridges (cells around scattered points); some pits hold light
    rng = np.random.RandomState(9)
    ys, xs = np.nonzero(m)
    pts = []
    for r_ in range(9):
        for c_ in range(6):
            pts.append((bx + (c_ - 2.5 + (r_ % 2) * 0.5) * w * 0.36 + (rng.rand() - 0.5) * 4, by - h * (r_ + 0.5) / 9 + (rng.rand() - 0.5) * 3))
    P_ = np.array(pts)
    d = np.sqrt((xs[:, None] + 0.5 - P_[:, 0]) ** 2 + ((ys[:, None] + 0.5 - P_[:, 1]) * 1.3) ** 2)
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
        C.flat(cell & (depth < 1.2), GL, 5, glow=True)
    return m


def roots(C, fm, cx, gait, far):
    RO = fm['root']
    for k, (dx, ln) in enumerate(((-30, 1.0), (-14, 0.8), (12, 0.8), (30, 1.0)) if not far else ((-22, 0.7), (22, 0.7))):
        sw = math.sin(gait + k * 1.7) * 3
        a = (cx + dx * 0.3, G - 18); b = (cx + dx * 0.8 + sw, G - 6); c = (cx + dx * 1.2 + sw, G - 2)
        m = C.limb([a, b, c], [5.5, 4, 1.8]) & (C.yy < G)
        C.paint(m, RO, steps=[1, 2] if far else [1, 2, 3], mix=0.3)


def draw(fm, view='side', bob=0.0, swell=0.0, glow=0.4, hurt=False, gait=0.0, burst=0.0, lean=0.0, sway=0.0, open_=0.0):
    """1.0.1: a bigger face in a shorter stalk, the stalk swaying as it creeps and rearing as it swells, a side view in profile
    (one eye, the nose and beard jutting forward), the spores blown out forward."""
    C = Canvas(S); CA, SK, RO, SM, GL = fm['cap'], fm['stalk'], fm['root'], fm['small'], fm['glow']
    front = view != 'side'; back = view == 'back'
    cx = 66.0 if not front else 72.0; top_y = 66.0 + bob; tx = cx + sway
    stalk = C.blob([(cx - 19, G - 10), (tx - 16, top_y), (tx + 16, top_y), (cx + 20, G - 10), (cx, G - 4)], 1)
    C.body_light(stalk | C.ell(tx, top_y - 26, 30, 30), flat=0.2, top=0.3)
    roots(C, fm, cx, gait, True)
    C.paint(stalk, SK, steps=[1, 2, 3, 4], mix=0.5)
    for k in range(8):                                                # wrinkles down the stalk
        x = cx - 15 + k * 4.3; C.set(C.cap((x + sway, top_y + 4), (x + math.sin(k) * 2, G - 14), 0.5) & stalk, 1, SK)
    roots(C, fm, cx, gait, False)
    if not back:
        fx = tx + (9 if not front else 0); fy = top_y + 12
        C.paint(C.ell(fx, fy + 6, 15 if front else 11, 14) & stalk, SK, steps=[2, 3, 4], mix=0.4, edge=False)      # the face swells from the stalk
        if front:                                                     # a heavy frowning brow over both eyes
            brow = C.poly([(fx - 15, fy - 7), (fx - 2, fy - 2), (fx + 2, fy - 2), (fx + 15, fy - 7), (fx + 15, fy - 2), (fx + 2, fy + 2), (fx - 2, fy + 2), (fx - 15, fy - 2)])
            eyes = (-8, 8)
        else:                                                         # in profile: one eye, the brow jutting forward
            brow = C.poly([(fx - 9, fy - 5), (fx + 10, fy - 3), (fx + 12, fy + 1), (fx - 9, fy + 1)])
            eyes = (2,)
        C.paint(brow & stalk if front else brow, SK, steps=[3, 4], mix=0.3)
        for dx in eyes:
            eye(C, GL, fx + dx, fy + 4, 3.0, 0.8 if hurt else 2.0, 0.0, sock=SK, sock_step=0, socket=2.0, hot=5, shut=hurt)
        if front: nose = C.poly([(fx - 3, fy + 2), (fx + 3, fy + 2), (fx + 4, fy + 12), (fx - 4, fy + 12)])
        else: nose = C.blob([(fx + 6, fy + 1), (fx + 13, fy + 8), (fx + 15, fy + 13), (fx + 8, fy + 13), (fx + 4, fy + 6)], 1)
        C.paint(nose, SK, steps=[2, 3, 4], mix=0.3)
        mo = C.ell(fx + (0 if front else 6), fy + 16, (6 if front else 4) + open_ * 2, 1.0 + open_ * 3.5)      # a frowning mouth, wide open when it bursts
        C.flat(mo & C.op, RO, 0)
        for k in range(7):                                            # beard of hanging root and mould
            x = fx - (10 if front else 4) + k * (3.3 if front else 2.4); ln = 18 + (k % 3) * 6 - abs(k - 3) * 2
            d = 0 if front else 4
            C.paint(C.limb([(x, fy + 18 + open_ * 3), (x + d + math.sin(k + gait) * 2, fy + 18 + ln * 0.6), (x + d * 1.6 + 1, fy + 18 + ln)], [1.9, 1.4, 0.6]) & (C.yy < G),
                    RO, steps=[2, 3, 4] if k % 2 else [1, 2, 3], mix=0.2)
    cap(C, fm, (tx, top_y + 2), 31, 56, swell, glow, lean)
    for k, (dx, hh) in enumerate(((-28, 8), (-22, 12), (24, 10), (30, 7), (-34, 6))):
        x = cx + dx; st = C.cap((x, G - 1), (x, G - hh), 1.4) & (C.yy < G); C.paint(st, SK, steps=[2, 3], mix=0.0)
        cp = C.ell(x, G - hh, 4.0 + hh * 0.15, 2.6); C.paint(cp, SM, steps=[1, 2, 3], mix=0.0)
        C.flat(C.ell(x - 1, G - hh - 1, 0.8, 0.6), GL, 4, glow=True)
    if burst > 0 or swell > 0.6:                                       # the spores: blown out forward (and up) when it bursts
        rng = np.random.RandomState(4)
        for k in range(26 if burst else 7):
            if burst and not front: a = -2.6 + rng.rand() * 3.0                    # thrown out over the cap, most of it forward and up
            else: a = rng.rand() * 2 * math.pi
            d = (18 + rng.rand() * 14) * (0.55 + burst * 0.45)
            p = (tx + 4 * (burst > 0 and not front) + math.cos(a) * d * 1.05, top_y - 30 + math.sin(a) * d * 0.75)
            r_ = 1.0 + rng.rand() * 1.8
            m = C.ell(*p, r_ + 1, r_ + 1) & (C.yy > 2) & (C.xx > 2) & (C.xx < S - 3)      # 1.0.1: drawn over the cap, a cloud bursting out of it
            if not burst: m &= ~C.op.copy()
            C.flat(m, GL, 1, glow=True); C.flat(C.ell(*p, r_ * 0.6, r_ * 0.6) & m, GL, 3 + (k % 2), glow=True)
    top_light(C, [CA, SK])
    return C.image()


def frames(fm):
    D = lambda **k: draw(fm, **k)
    return [D(glow=0.4), D(glow=0.6, bob=1, sway=-1),
            D(gait=0.0, lean=0.4, sway=4, bob=-1), D(gait=1.57, bob=1, sway=1), D(gait=3.14, lean=-0.3, sway=-3, bob=-1), D(gait=4.71, bob=1, sway=0),
            D(swell=0.5, glow=0.7, lean=-0.5, sway=-5),                                             # 6 the cap swelling, rearing back
            D(swell=0.2, burst=1.0, glow=1.0, bob=2, lean=0.6, sway=6, open_=1.0),                  # 7 the burst, thrown forward
            D(hurt=True, glow=0.2, lean=-0.9, bob=2, sway=-6),                                      # 8 hurt, knocked back
            D(swell=1.0, glow=0.95, bob=-2, lean=-0.7, sway=-6, open_=0.4),                         # 9 swollen, reared right back
            D(swell=0.3, glow=0.6, burst=0.4, sway=2, open_=0.3),                                   # 10 settling
            D(view='front', gait=0, sway=-2), D(view='front', gait=3.1, glow=0.6, sway=2), D(view='back', gait=0, sway=-2), D(view='back', gait=3.1, sway=2)]


if __name__ == '__main__':
    main('boss_fungal', frames, FORMS)
