"""1.0: THE PRISM SOVEREIGN (144 px frames): it has ruled the crystal caves longer than anyone knows.

A queen grown out of crystal. Below the waist she is a gown of great violet shards that spread out over the cave floor in a jagged
hem; above it a narrow bodice of darker crystal, sharp shoulders, thin arms of cut stone. Her face is a smooth faceless mask, two
slits of pink light for eyes, and behind it rises a crown of tall shards. In one hand she holds a sceptre topped with a prism that
burns; a few loose shards turn in the air about her. When she strikes she lifts the sceptre high and the prism blazes.

Frames (the game's): 0-1 still, the shards turning; 2-5 gliding; 6 the sceptre lifting; 9 the sceptre high, the prism bright; 7 the
volley, sceptre thrust forward, the prism blazing; 10 lowering; 8 hurt, cracking; 11-12 toward you; 13-14 away."""
import math
import numpy as np
from art101_rig import Canvas, R, shift, forms, rot, add, lerp, blade, eye, seams, top_light, main

S = 144; G = 141.0
FORMS = forms(dict(crys=['ink:0', 'crystal_violet:0', 'crystal_violet:1', 'crystal_violet:2', 'crystal_violet:3', 'crystal_violet:4', 'petal_white:4'],
                   core=['ink:0', 'obsidian:1', 'obsidian:2', 'cloth_purple:0', 'cloth_purple:1', 'cloth_purple:2'],
                   gold=['ink:1', 'gold:0', 'gold:1', 'gold:2', 'gold:3', 'gold:4'],
                   glow=['crystal_pink:0', 'magic_pink:0', 'magic_pink:1', 'magic_pink:2', 'magic_pink:3', 'magic_pink:4']),
              ['', 'Wildmark', 'Pale', 'Storm', 'Gilded'], dict(crys='main', core='dark', glow='glow', gold='accent'))


def shard(C, ramp, base_l, base_r, tip, far=False, tone=0.0):
    """A crystal: two facets, the one toward the light bright, a bright edge where they meet."""
    mid = lerp(base_l, base_r, 0.5)
    A = C.poly([base_l, mid, tip]); B = C.poly([mid, base_r, tip])
    n = len(ramp); hi = n - 2 if not far else n - 4
    C.paint(A, ramp, v=0.5, steps=[hi - 1 + int(tone), hi], mix=0.0, edge=True, line=0)
    C.paint(B, ramp, v=0.5, steps=[max(1, hi - 3), hi - 2], mix=0.0, edge=False)
    C.set(C.cap(lerp(mid, tip, 0.15), lerp(mid, tip, 0.85), 0.5) & (A | B), n - 1 if not far else n - 3)
    return A | B


def draw(fm, view='side', bob=0.0, lift=0.0, thrust=0.0, glow=0.4, hurt=False, ph=0.0):
    C = Canvas(S); CR, CO, GD, GL = fm['crys'], fm['core'], fm['gold'], fm['glow']
    if view != 'side': return draw_front(fm, C, view, bob, ph, glow)
    cx = 64.0; wy = 94.0 + bob
    C.body_light(C.poly([(cx - 34, G), (cx - 14, wy), (cx - 22, wy - 36), (cx + 24, wy - 36), (cx + 14, wy), (cx + 36, G)]), flat=0.4, top=0.35)
    # loose shards turning about her (the far ones)
    for k in range(3):
        a = ph + k * 2.1; x = cx + math.cos(a) * 46; y = wy - 30 + math.sin(a * 1.3) * 10
        if math.sin(a) < 0: shard(C, CR, (x - 3, y + 3), (x + 3, y + 3), (x, y - 7), far=True)
    # the far arm
    shF = (cx - 8, wy - 32); hF = (cx - 14 - lift * 4, wy - 8 - lift * 10)
    C.paint(C.limb([shF, lerp(shF, hF, 0.5), hF], [4.2, 3.8, 3.2]), CO, steps=[1, 2], mix=0.2)
    # the gown: shards spreading out over the floor, a jagged hem
    for k, (x0, x1, tx, ty, far) in enumerate(((-36, -18, -40, -26, True), (24, 40, 44, -24, True))):
        shard(C, CR, (cx + x0, G - 1), (cx + x1, G - 1), (cx + tx, wy + 18 + ty * 0.3), far=far)
    gown = C.poly([(cx - 34, G - 1), (cx - 12, wy), (cx + 12, wy), (cx + 36, G - 1)])
    pleats = 6
    for k in range(pleats):
        xa = cx - 34 + 70 * k / pleats; xb = cx - 34 + 70 * (k + 1) / pleats
        ta = cx - 12 + 24 * k / pleats; tb = cx - 12 + 24 * (k + 1) / pleats
        pl = C.poly([(xa, G - 1), (ta, wy), (tb, wy), (xb, G - 1)])
        C.paint(pl & gown, CR, v=0.5, steps=[[4], [5], [3], [4], [2], [3]][k], mix=0.0, edge=(k > 0), line=1)
    for k in range(9):                                                # the hem: points of crystal along the floor
        x = cx - 36 + k * 9; h = 7 + (k % 3) * 4
        shard(C, CR, (x - 4, G - 1), (x + 4, G - 1), (x + (k - 4) * 0.6, G - 1 - h))
    # bodice, shoulders
    bod = C.poly([(cx - 7, wy + 2), (cx - 10, wy - 14), (cx - 15, wy - 30), (cx - 10, wy - 36), (cx + 14, wy - 36), (cx + 20, wy - 30), (cx + 12, wy - 14), (cx + 8, wy + 2)])
    C.paint(bod, CO, steps=[1, 2, 3, 4], mix=0.5, flat=0.5)
    C.paint(C.poly([(cx + 3, wy - 30), (cx + 11, wy - 30), (cx + 7, wy - 6)]), GL, v=0.5, steps=[2, 3], mix=0.0, glow=True)   # the heart-stone, turned toward the front
    C.flat(C.ell(cx + 7, wy - 24, 1.4, 1.4), GL, 5, glow=True)
    C.paint(C.cap((cx - 9, wy - 1), (cx + 9, wy - 1), 2.2), GD, steps=[1, 2, 3], mix=0.2)
    for sx in (-1, 1):                                                # sharp shoulders (1.0.1: side on, the far one smaller, behind)
        if sx < 0: shard(C, CR, (cx - 12, wy - 31), (cx - 4, wy - 31), (cx - 16, wy - 42), far=True)
        else: shard(C, CR, (cx + 14 - 6, wy - 30), (cx + 14 + 6, wy - 30), (cx + 24, wy - 44))
    # head: a faceless mask, two slits of light, a crown of tall shards behind it
    hx, hy = cx + 6, wy - 46
    for k, (dx, h, tilt) in enumerate(((-10, 16, -5), (-5, 24, -2), (0, 30, 0), (5, 24, 2), (10, 16, 5), (-14, 10, -8), (14, 10, 8))):
        shard(C, CR, (hx + dx - 3, hy - 6), (hx + dx + 3, hy - 6), (hx + dx + tilt, hy - 6 - h), far=k in (5, 6))
    # 1.0.1: a face carved in crystal, in profile: a high brow, a straight nose, closed lips, a pointed chin, one slit eye looking ahead
    mask = C.poly([(hx - 7, hy - 8), (hx + 6, hy - 8), (hx + 8, hy - 3), (hx + 11, hy + 3), (hx + 8, hy + 4), (hx + 8, hy + 7), (hx + 7, hy + 8),
                   (hx + 6, hy + 11), (hx + 2, hy + 13), (hx - 4, hy + 11), (hx - 8, hy + 3)])
    C.paint(mask, CR, steps=[3, 4, 5], mix=0.5, flat=0.5)
    C.set(mask & C.poly([(hx - 8, hy - 8), (hx - 2, hy - 8), (hx - 2, hy + 12), (hx - 8, hy + 6)]), 2, CR)          # the shaded side of the head
    C.set(mask & C.poly([(hx + 3, hy - 3), (hx + 11, hy + 3), (hx + 6, hy + 4)]), 5, CR)                          # the lit ridge of the nose
    C.set(C.cap((hx + 4, hy + 7), (hx + 8, hy + 7), 0.5) & mask, 1, CR)                                            # the line of the lips
    C.set(C.cap((hx - 1, hy + 2), (hx + 3, hy + 9), 0.5) & mask, 2, CR)                                            # the cheek's facet
    C.paint(C.cap((hx - 8, hy - 7), (hx + 7, hy - 7), 1.4), GD, steps=[2, 3, 4], mix=0.0)
    C.flat(C.cap((hx + 2, hy - 1), (hx + 7, hy - 2), 0.9 if not hurt else 0.5), GL, 4 if not hurt else 2, glow=True)
    C.flat(C.ell(hx + 5.5, hy - 1.5, 1.0, 0.7), GL, 5, glow=True)
    if hurt:
        for a, b in (((hx - 2, hy - 8), (hx + 1, hy + 4)), ((hx + 1, hy + 4), (hx - 1, hy + 10))): C.set(C.cap(a, b, 0.5) & mask, 1, CR)
    # the near arm and the sceptre
    shN = (cx + 18, wy - 30)
    hand = (cx + 30 + thrust * 12, wy - 10 - lift * 34 - thrust * 8)
    el = lerp(shN, hand, 0.5); el = (el[0] + 4, el[1] + 4 - lift * 4)
    arm = C.limb([shN, el, hand], [4.6, 4.0, 3.4]); C.paint(arm, CO, steps=[1, 2, 3, 4], mix=0.2)
    shard(C, CR, lerp(el, hand, 0.25), lerp(el, hand, 0.75), add(lerp(el, hand, 0.45), (5, 3)))                 # a shard grown on the forearm
    ang = 0.25 * thrust - 0.08
    top = add(hand, rot((0, -26), -ang)); bot = add(hand, rot((0, 22), -ang))
    C.paint(C.cap(bot, top, 1.3), GD, steps=[1, 2, 3, 4], mix=0.0)
    for t in (0.35, 0.7): C.paint(C.ell(*lerp(bot, top, t), 2.2, 1.4), GD, steps=[2, 3], mix=0.0)
    pr = top; sz = 6 + glow * 2
    if glow > 0.5:
        for k in range(8):
            a = k * math.pi / 4 + ph * 0.3; L = sz + 4 + glow * 8 * (1 if k % 2 == 0 else 0.6)
            C.flat(C.cap(pr, (pr[0] + math.cos(a) * L, pr[1] + math.sin(a) * L), 0.6) & ~C.op.copy(), GL, 2 + int(glow > 0.8), glow=True)
    shard(C, CR, (pr[0] - sz * 0.6, pr[1]), (pr[0] + sz * 0.6, pr[1]), (pr[0], pr[1] - sz * 1.5))
    shard(C, CR, (pr[0] + sz * 0.6, pr[1]), (pr[0] - sz * 0.6, pr[1]), (pr[0], pr[1] + sz * 0.9))
    C.flat(C.ell(*add(pr, (0, -1)), 1.5 + glow * 2, 1.5 + glow * 2), GL, 3 + int(glow > 0.6) + int(glow > 0.9), glow=True)
    C.paint(C.cap((hand[0] - 3, hand[1]), (hand[0] + 3, hand[1]), 2.2), CO, steps=[2, 3], mix=0.0)
    for k in range(3):                                                # the near loose shards
        a = ph + k * 2.1; x = cx + math.cos(a) * 46; y = wy - 30 + math.sin(a * 1.3) * 10
        if math.sin(a) >= 0: shard(C, CR, (x - 3.5, y + 3), (x + 3.5, y + 3), (x, y - 8))
    top_light(C, [CR, CO])
    return C.image()


def draw_front(fm, C, view, bob, ph, glow):
    CR, CO, GD, GL = fm['crys'], fm['core'], fm['gold'], fm['glow']; cx = 72.0; wy = 94.0 + bob; back = view == 'back'
    C.body_light(C.poly([(cx - 36, G), (cx - 14, wy), (cx - 22, wy - 36), (cx + 22, wy - 36), (cx + 14, wy), (cx + 36, G)]), flat=0.4, top=0.35)
    for k in range(3):
        a = ph + k * 2.1; x = cx + math.cos(a) * 46; y = wy - 30 + math.sin(a * 1.3) * 10
        shard(C, CR, (x - 3, y + 3), (x + 3, y + 3), (x, y - 7), far=math.sin(a) < 0)
    hx, hy = cx, wy - 46
    for k, (dx, h, tilt) in enumerate(((-12, 16, -5), (-6, 24, -2), (0, 30, 0), (6, 24, 2), (12, 16, 5))):
        shard(C, CR, (hx + dx - 3, hy - 6), (hx + dx + 3, hy - 6), (hx + dx + tilt, hy - 6 - h))
    for k in range(6):
        xa = cx - 36 + 72 * k / 6; xb = cx - 36 + 72 * (k + 1) / 6; ta = cx - 12 + 24 * k / 6; tb = cx - 12 + 24 * (k + 1) / 6
        C.paint(C.poly([(xa, G - 1), (ta, wy), (tb, wy), (xb, G - 1)]), CR, v=0.5, steps=[[4], [5], [3], [4], [2], [3]][k], mix=0.0, edge=(k > 0), line=1)
    for k in range(9):
        x = cx - 36 + k * 9; shard(C, CR, (x - 4, G - 1), (x + 4, G - 1), (x, G - 1 - 7 - (k % 3) * 4))
    bod = C.poly([(cx - 7, wy + 2), (cx - 10, wy - 14), (cx - 21, wy - 30), (cx - 15, wy - 36), (cx + 15, wy - 36), (cx + 21, wy - 30), (cx + 10, wy - 14), (cx + 7, wy + 2)])
    C.paint(bod, CO, steps=[1, 2, 3, 4], mix=0.5, flat=0.5)
    if not back:
        C.paint(C.poly([(cx - 5, wy - 30), (cx + 5, wy - 30), (cx, wy - 6)]), GL, v=0.5, steps=[2, 3], mix=0.0, glow=True)
    ws = 1 if back else -1                                            # 1.0.1: the sceptre in her right hand: on our left as she faces us
    for sx in (-1, 1):
        shard(C, CR, (cx + sx * 18 - 6, wy - 30), (cx + sx * 18 + 6, wy - 30), (cx + sx * 28, wy - 44))
        hand = (cx + sx * 28, wy - 8) if sx == ws else (cx + sx * 22, wy - 4)
        if sx == ws:                                                  # the sceptre, standing in her grip
            top = (hand[0], wy - 40)
            C.paint(C.cap((hand[0], wy + 22), top, 1.3), GD, steps=[1, 2, 3, 4], mix=0.0)
            shard(C, CR, (top[0] - 4, top[1]), (top[0] + 4, top[1]), (top[0], top[1] - 10))
            if not back: C.flat(C.ell(top[0], top[1] - 2, 2.2, 2.2), GL, 4, glow=True)
        C.paint(C.limb([(cx + sx * 20, wy - 30), (cx + sx * 27, wy - 18), hand], [4.6, 4.0, 3.4]), CO, steps=[1, 2, 3, 4], mix=0.2)
        shard(C, CR, (cx + sx * 24, wy - 18), (cx + sx * 26, wy - 10), (cx + sx * 32, wy - 15))
        if sx == ws: C.paint(C.ell(hand[0], hand[1], 3.4, 3.0), CO, steps=[2, 3, 4], mix=0.0)      # her fingers closed round it
    mask = C.poly([(hx - 8, hy - 8), (hx + 8, hy - 8), (hx + 9, hy + 2), (hx + 3, hy + 12), (hx - 3, hy + 12), (hx - 9, hy + 2)])
    C.paint(mask, CR, steps=[3, 4, 5], mix=0.5, flat=0.5)
    C.paint(C.cap((hx - 9, hy - 7), (hx + 9, hy - 7), 1.4), GD, steps=[2, 3, 4], mix=0.0)
    if not back:
        for sgn in (-1, 1): C.flat(C.cap((hx + sgn * 2, hy), (hx + sgn * 7, hy - 1.5), 0.9), GL, 4, glow=True)
        C.set(mask & C.poly([(hx, hy + 1), (hx + 2, hy + 7), (hx, hy + 8)]), 5, CR); C.set(mask & C.poly([(hx, hy + 1), (hx - 2, hy + 7), (hx, hy + 8)]), 2, CR)      # 1.0.1: a nose
        C.set(C.cap((hx - 2.5, hy + 9.5), (hx + 2.5, hy + 9.5), 0.5) & mask, 1, CR)                                 # closed lips
        C.set(mask & C.poly([(hx - 9, hy + 2), (hx - 4, hy + 4), (hx - 3, hy + 12)]), 2, CR)                       # the shaded cheek

    top_light(C, [CR, CO])
    return C.image()


def frames(fm):
    D = lambda **k: draw(fm, **k)
    return [D(ph=0.0), D(ph=0.5, bob=-1, glow=0.5),
            D(ph=1.0, bob=-1), D(ph=1.5, bob=-2), D(ph=2.0, bob=-1), D(ph=2.5),
            D(lift=0.5, glow=0.6, ph=0.3),                                                          # 6 sceptre lifting
            D(thrust=1.0, glow=1.0, ph=0.6),                                                        # 7 the volley
            D(hurt=True, glow=0.2, bob=2, ph=0.9),                                                  # 8 hurt
            D(lift=1.0, glow=0.9, ph=0.4, bob=-2),                                                  # 9 sceptre high
            D(lift=0.3, glow=0.6, ph=0.8),                                                          # 10 lowering
            D(view='front', ph=0.0), D(view='front', ph=1.2, bob=-1), D(view='back', ph=0.0), D(view='back', ph=1.2, bob=-1)]


if __name__ == '__main__':
    main('boss_crystal', frames, FORMS)
