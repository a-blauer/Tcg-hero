"""1.0: THE BROODMOTHER (144 px frames): the mother of every spider in the caves.

A spider the size of a cart. Her abdomen is a great swollen sack of black chitin, banded with glowing crimson chevrons and studded with
a clutch of pale eggs about to hatch; the head is a hard plate crowned with eight red eyes (two big, six small) over two hooked fangs
that spread when she strikes. Eight long legs, angular and spurred, arch high over her body before they come down to the ground: the
near four over everything, the far four darker behind.

Frames (the game's): 0-1 still, breathing; 2-5 scuttling; 6 crouching to spring; 9 crouched right down, fangs wide; 7 the leap, legs
thrown forward, fangs open; 10 landing; 8 hurt, reared back; 11-12 coming toward you; 13-14 going away."""
import math
import numpy as np
from art101_rig import Canvas, R, shift, forms, rot, add, lerp, ik, blade, fang, eye, seams, top_light, main, MOUTH

S = 144; G = 141.0
FORMS = forms(dict(chitin=['ink:0', 'obsidian:1', 'obsidian:2', 'obsidian:3', 'obsidian:4', 'neutral:4', 'neutral:5'],
                   mark=['magic_red:0', 'magic_red:1', 'magic_red:2', 'magic_red:3', 'magic_red:4', 'petal_white:4'],
                   egg=['ink:1', 'salt:0', 'salt:1', 'salt:2', 'salt:3', 'salt:4'],
                   leg=['ink:0', 'obsidian:0', 'obsidian:1', 'obsidian:2', 'obsidian:3', 'obsidian:4']),
              ['', 'Wildmark', 'Pale', 'Ember', 'Gilded'], dict(chitin='main', leg='dark', mark='glow'))


def draw(fm, view='side', bx=0.0, by=0.0, crouch=0.0, fangs=0.1, lift=0.0, legs=0.0, rear=0.0, hurt=False, phase=0.0):
    C = Canvas(S); CH, MK, EG, LG = fm['chitin'], fm['mark'], fm['egg'], fm['leg']
    if view != 'side': return draw_front(fm, C, view, phase)
    # body anchor: the waist between abdomen and head
    wx, wy = 70 + bx, 88 + by + crouch * 10 - lift
    ab = (wx - 26, wy - 12 - rear * 6); ce = (wx + 16, wy + 2 + rear * -6)
    hd = (wx + 34, wy + 2 - rear * 10)
    sil = C.ell(*ab, 34, 27, 0.25 + rear * 0.3) | C.ell(*ce, 18, 13, -rear * 0.4) | C.ell(*hd, 11, 10)
    C.body_light(sil, flat=0.1, top=0.3)
    # legs: hips round the front body; each arches up to its knee and comes down to its foot
    def legs_(near):
        hips = [(ce[0] + 9, ce[1] + 2), (ce[0] + 4, ce[1] + 4), (ce[0] - 2, ce[1] + 4), (ce[0] - 8, ce[1] + 2)]
        feet = [(132, G - 2), (112, G - 1), (44, G - 1), (16, G - 2)] if near else [(124, G - 5), (100, G - 5), (56, G - 5), (28, G - 6)]
        out = []
        for i, (hp, ft) in enumerate(zip(hips, feet)):
            sw = math.sin(phase + i * 1.7 + (0 if near else 1.2)) * 6 * (1 if legs == 0 else 0)
            fx = ft[0] + sw + legs * (14 if i < 2 else 8) - crouch * (6 if i < 2 else -6)
            fy = ft[1] - (abs(sw) * 0.6 if sw > 0 else 0) - lift * (0.9 if i < 2 else 0.4) - (legs * 18 if i < 2 else 0)
            fx = min(max(fx, 5), S - 6)
            hp2 = (hp[0], hp[1] - (0 if near else 2))
            top_y = wy - 44 - rear * 6 + crouch * 14
            knee = (hp2[0] + (fx - hp2[0]) * (0.42 if i in (0, 3) else 0.32), top_y + (4 if i in (1, 2) else 0) + (5 if not near else 0))
            seg1 = C.limb([hp2, knee], [4.6 if near else 3.6, 3.6]); seg2 = C.limb([knee, lerp(knee, (fx, fy), 0.7)], [3.4, 2.4])
            seg3 = C.limb([lerp(knee, (fx, fy), 0.7), (fx, fy)], [2.0, 1.0])
            C.paint(seg1 | seg2 | seg3, LG, steps=[1, 2, 3] if near else [1, 1, 2], mix=0.3)
            C.set(C.ell(*knee, 3.4, 3.4) & (seg1 | seg2), 4 if near else 2, LG)
            band = C.ell(*lerp(knee, (fx, fy), 0.7), 2.8, 2.8) & (seg2 | seg3)
            C.flat(band, MK, 1 if not near else 2, glow=near)
            for t in (0.25, 0.55):                                    # spurs along the leg
                p = lerp(knee, (fx, fy), t); blade(C, LG, p, add(p, (3 if fx > knee[0] else -3, -3.5)), 0.9, far=not near, glint=False)
            out.append((knee, (fx, fy)))
        return out
    legs_(False)
    # the abdomen: a swollen sack, its chevrons glowing, eggs bulging from its back
    A = C.ell(*ab, 33, 26, 0.25 + rear * 0.3)
    C.paint(A, CH, steps=[1, 2, 3, 4], mix=0.6, pw=1.2)
    seams(C, A, CH, period=9, ang=0.25 + rear * 0.3 + 1.57, amp=1.5, origin=ab)
    an = 0.25 + rear * 0.3
    for k in range(3):                                                 # crimson chevrons down its back, the middle one the brightest
        c0 = add(ab, rot((-16 + k * 11, -2 + k * 1.0), an)); hh = 13 - abs(k - 1) * 2
        ch = C.poly([add(c0, (-6, -hh)), add(c0, (2, 0)), add(c0, (-6, hh)), add(c0, (-2, hh)), add(c0, (6, 0)), add(c0, (-2, -hh))]) & C.ell(*ab, 29, 21, an)
        C.flat(ch, MK, 2 + (k == 1), glow=True); C.flat(ch & ~shift(ch, 1, 0), MK, 1, glow=True)
    for k in range(7):                                                 # bristles along her back
        p = add(ab, rot((-24 + k * 8, -25 + abs(k - 3) * 1.8), an)); blade(C, CH, add(p, (0, 3)), add(p, (-3, -5)), 1.2, glint=False)
    C.set(A & C.ell(ab[0] - 28, ab[1] + 10, 6, 4), 0, CH)                # spinnerets
    # the front body and head
    CE = C.ell(*ce, 18, 13, -rear * 0.4); C.paint(CE, CH, steps=[1, 2, 3, 4], mix=0.5, pw=1.2)
    seams(C, CE, CH, period=7, ang=1.3, amp=1.0, origin=ce)
    near = legs_(True)
    HD = C.ell(*hd, 13, 11); C.paint(HD, CH, steps=[2, 3, 4, 5], mix=0.5)
    # fangs: two hooked chelicerae below the head, spreading as she strikes
    fb = (hd[0] + 6, hd[1] + 8)
    for k, sp in ((0, -1), (1, 1)):
        base = (fb[0] - 3 + k * 5, fb[1]); ang = (0.25 + fangs * 0.9) * sp
        root = C.limb([base, add(base, rot((2, 9), -ang * 0.3))], [4.4, 3.6]); C.paint(root, CH, steps=[1, 2, 3], mix=0.2)
        tip0 = add(base, rot((2, 9), -ang * 0.3)); tip = add(tip0, rot((3 + sp * 5 * fangs, 11), -ang))
        blade(C, R(['ink:0', 'magic_red:0', 'magic_red:1', 'leaf_red:2', 'petal_white:2', 'petal_white:4']), tip0, tip, 2.6)
    if fangs > 0.5:
        m = C.ell(fb[0] + 1, fb[1] + 6, 3.5, 3.0) & ~C.op.copy(); C.flat(m, MOUTH, 0)
    # eight eyes: two big at the front, six small in a crown
    E = MK
    for (ex, ey, r) in ((5, -3, 3.2), (10, 0, 3.0), (-1, -7, 1.8), (4, -9, 1.7), (9, -7, 1.6), (-5, -2, 1.5), (12, 5, 1.4), (6, 4, 1.3)):
        eye(C, E, hd[0] + ex, hd[1] + ey, r, r * 0.9, socket=1.0, shut=hurt and r > 2, hot=5)
    top_light(C, [CH, LG])
    return C.image()


def draw_front(fm, C, view, phase):
    CH, MK, EG, LG = fm['chitin'], fm['mark'], fm['egg'], fm['leg']; cx = 72; back = view == 'back'
    ab = (cx, 70 if not back else 84); ce = (cx, 94 if not back else 80)
    C.body_light(C.ell(*ab, 32, 26) | C.ell(*ce, 20, 15), flat=0.1, top=0.3)
    def legs_front():
      for sgn in (-1, 1):
        for i in range(4):
            sw = math.sin(phase + i * 1.7 + (sgn > 0) * 2) * 3
            hp = (cx + sgn * 13, ce[1] - 4 + i * 3); knee = (cx + sgn * (34 + i * 7), (50 if not back else 56) + i * 6); ft = (cx + sgn * (64 - i * 9) + sw, G - 2 - (3 - i) * 1.5)
            far_ = i in (1, 2)
            m = C.limb([hp, knee], [4.0, 3.4]) | C.limb([knee, lerp(knee, ft, 0.7)], [3.2, 2.2]) | C.limb([lerp(knee, ft, 0.7), ft], [2.0, 1.0])
            C.paint(m, LG, steps=[1, 1, 2] if far_ else [1, 2, 3], mix=0.3); C.set(C.ell(*knee, 3.2, 3.2) & m, 2 if far_ else 4, LG)
            C.flat(C.ell(*lerp(knee, ft, 0.7), 2.6, 2.6) & m, MK, 1 if far_ else 2, glow=not far_)
    # 1.0.1: every leg grows from the front body (the cephalothorax), never from the abdomen: from the front they are drawn over the
    # abdomen and under the front body; from behind, the abdomen (nearer to us) covers their roots
    if back: legs_front()
    if back: C.paint(C.ell(*ce, 20, 15), CH, steps=[1, 2, 3, 4], mix=0.5, pw=1.2)
    A = C.ell(*ab, 32, 26); C.paint(A, CH, steps=[1, 2, 3, 4], mix=0.6, pw=1.2)
    seams(C, A, CH, period=9, ang=1.57, amp=1.5, origin=ab)
    if back:
        for k in range(4):
            y0 = ab[1] - 20 + k * 10
            ch = C.poly([(cx - 13, y0), (cx, y0 + 7), (cx + 13, y0), (cx + 13, y0 + 3.5), (cx, y0 + 10.5), (cx - 13, y0 + 3.5)]) & A
            C.flat(ch, MK, 2 + (k == 1), glow=True)
    else:
        hg = C.poly([(cx - 9, ab[1] - 22), (cx + 9, ab[1] - 22), (cx + 2, ab[1] - 14), (cx + 7, ab[1] - 6), (cx - 7, ab[1] - 6), (cx - 2, ab[1] - 14)])
        C.flat(hg & A, MK, 2, glow=True); C.flat(hg & A & ~shift(hg, 1, 0), MK, 3, glow=True)
    if not back:
        legs_front()
        C.paint(C.ell(*ce, 20, 15), CH, steps=[1, 2, 3, 4], mix=0.5, pw=1.2)
        hd = (cx, ce[1] + 4); C.paint(C.ell(*hd, 12, 10), CH, steps=[2, 3, 4, 5], mix=0.5)
        for sgn in (-1, 1):
            base = (cx + sgn * 4, hd[1] + 7); tip0 = add(base, (sgn * 1, 8))
            C.paint(C.limb([base, tip0], [3.4, 2.8]), CH, steps=[1, 2, 3], mix=0.2)
            blade(C, R(['ink:0', 'magic_red:0', 'magic_red:1', 'leaf_red:2', 'petal_white:2', 'petal_white:4']), tip0, add(tip0, (-sgn * 4, 7)), 1.8)
        for (ex, ey, r) in ((-4, -1, 2.5), (4, -1, 2.5), (-9, -4, 1.4), (9, -4, 1.4), (-6, -6, 1.3), (6, -6, 1.3), (-2, -6, 1.2), (2, -6, 1.2)):
            eye(C, MK, cx + ex, hd[1] + ey, r, r * 0.9, socket=1.0, hot=5)
    top_light(C, [CH, LG])
    return C.image()


def frames(fm):
    D = lambda **k: draw(fm, **k)
    return [D(phase=0.0), D(by=1, phase=0.0),
            D(phase=0.8, bx=1), D(phase=1.6, by=-1), D(phase=2.4, bx=-1), D(phase=3.2, by=-1),
            D(crouch=0.6, fangs=0.5, bx=-4),                                                        # 6 crouching to spring
            D(lift=24, legs=1.0, fangs=1.0, bx=4, rear=-0.2),                                        # 7 the leap
            D(rear=0.7, fangs=0.3, hurt=True, bx=-3),                                                # 8 hurt
            D(crouch=1.0, fangs=1.0, bx=-6),                                                         # 9 crouched right down
            D(crouch=0.4, fangs=0.6, bx=6, phase=0.4),                                               # 10 landing
            D(view='front', phase=0), D(view='front', phase=1.5), D(view='back', phase=0), D(view='back', phase=1.5)]


if __name__ == '__main__':
    main('boss_broodmother', frames, FORMS)
