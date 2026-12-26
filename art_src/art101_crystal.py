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


def crys(C, ramp, at, ang, ln, w, far=False):
    """A loose crystal, pointed at both ends, turned by ang (0 is up)."""
    P = lambda o: add(at, rot(o, -ang)); shard(C, ramp, P((-w, 0)), P((w, 0)), P((0, -ln)), far); shard(C, ramp, P((w, 0)), P((-w, 0)), P((0, ln * .45)), far)
def prism(C, fm, pr, glow, ph, up=0.0, dead=False):
    """The prism at the head of her sceptre, and its light."""
    CR, GL = fm['crys'], fm['glow']; sz = 6 + min(glow, 1.4) * 2; Q = lambda o: add(pr, rot(o, -up))
    if glow > 0.5 and not dead:
        for k in range(8):
            a = k * math.pi / 4 + ph * 0.3; L = sz + 4 + glow * 9 * (1 if k % 2 == 0 else 0.55); w = .6 + max(0.0, glow - .8) * .9
            C.flat(C.limb([pr, (pr[0] + math.cos(a) * L, pr[1] + math.sin(a) * L)], [w + .8, .3]) & ~C.op.copy(), GL, 2 + int(glow > 0.8), glow=True)
            if glow > .8: C.flat(C.limb([pr, (pr[0] + math.cos(a) * L * .62, pr[1] + math.sin(a) * L * .62)], [w, .3]), GL, 4, glow=True)
    shard(C, CR, Q((-sz * 0.6, 0)), Q((sz * 0.6, 0)), Q((0, -sz * 1.5))); shard(C, CR, Q((sz * 0.6, 0)), Q((-sz * 0.6, 0)), Q((0, sz * 0.9)))
    if not dead: C.flat(C.ell(*add(pr, (0, -1)), 1.5 + glow * 2, 1.5 + glow * 2), GL, 3 + int(glow > 0.6) + int(glow > 0.9), glow=True)
def orbit(C, fm, cx, cy, ph, n, rad, near, tall=0.0):
    """The loose crystals turning about her: those behind her, or those in front."""
    for k in range(n):
        a = ph + k * 6.283 / n; x = cx + math.cos(a) * rad; y = cy + math.sin(a) * rad * .20 + math.sin(a * 2 + k) * 3
        if (math.sin(a) >= 0) == near: crys(C, fm['crys'], (x, y), math.cos(a) * .5 * min(1.5, rad / 46), 8.5 + tall * 3 if near else 7 + tall * 2, 3.4 if near else 2.8, far=not near)
def gown_(C, fm, cx, wy, wave, amp, drag, sp, cracked=0.0):
    """The gown: great pleats of crystal, and along the floor a hem of points that grow ahead of her and sink behind as she moves."""
    CR, GL = fm['crys'], fm['glow']; n = 6; bx = lambda k: cx + (-35 + 70 * k / n) * sp - drag + math.sin(wave - k * .9) * amp * (.35 + k * .05)
    gown = C.poly([(bx(0), G - 1), (cx - 12, wy), (cx + 12, wy), (bx(n), G - 1)])
    for k in range(n):
        ta = cx - 12 + 24 * k / n; tb = cx - 12 + 24 * (k + 1) / n; ma = lerp((bx(k), G - 1), (ta, wy), .5); mb = lerp((bx(k + 1), G - 1), (tb, wy), .5); o = math.sin(wave - k * .9 + .8) * amp * .35 - drag * .22
        pl = C.poly([(bx(k), G - 1), (ma[0] + o, ma[1]), (ta, wy), (tb, wy), (mb[0] + o, mb[1]), (bx(k + 1), G - 1)]); C.paint(pl, CR, v=0.5, steps=[[4], [5], [3], [4], [2], [3]][k], mix=0.0, edge=(k > 0), line=1)
    if cracked:
        for a_, b_ in (((-14, 40), (-6, 24)), ((-6, 24), (2, 34)), ((10, 38), (6, 20)), ((6, 20), (12, 10)), ((-20, 44), (-14, 40))): C.flat(C.cap((cx + a_[0], wy + a_[1] * (G - wy) / 47), (cx + b_[0], wy + b_[1] * (G - wy) / 47), .4 + cracked * .5) & C.op, GL, 3 + int(cracked > .6), glow=True)
    for k in range(9): x = cx + (-36 + k * 9) * sp - drag; h = 7 + (k % 3) * 4 + (math.sin(wave - k * .75) * amp * 1.5 if amp else 0); shard(C, CR, (x - 4.4 * sp, G - 1), (x + 4.4 * sp, G - 1), (x + (k - 4) * 0.6 + drag * .4, G - 1 - max(3, h)))
def husk(C, fm, cx, wy, shut, glow, ph, near=True):
    """The crystals that close over her (1: shut quite)."""
    CR, GL = fm['crys'], fm['glow']; top = wy - 74
    for i, (x0, x1, tx, ty, ox, oy) in enumerate(((-39, -15, -27, 30, -50, 78), (17, 41, 28, 35, 54, 80)) if not near else ((-32, -6, -16, 14, -40, 92), (8, 34, 17, 19, 44, 94), (-13, 15, 0, -4, 2, 104))):
        t = lerp((cx + ox, top + oy), (cx + tx, top + ty), shut); w = .55 + .45 * shut; mx = (x0 + x1) / 2; L, R_ = (cx + mx + (x0 - mx) * w, G - 1), (cx + mx + (x1 - mx) * w, G - 1); mL, mR = lerp(L, t, .52), lerp(R_, t, .52); bow = (4 + 3 * shut)
        A = C.poly([L, (mL[0] - bow, mL[1]), t, (cx + mx, G - 1)]); B = C.poly([(cx + mx, G - 1), t, (mR[0] + bow, mR[1]), R_]); lo = 0 if near else 2
        C.paint(A, CR, v=.5, steps=[4 - lo, 5 - lo], mix=0.0, edge=True, line=0); C.paint(B, CR, v=.5, steps=[2 - min(1, lo), 3 - lo], mix=0.0, edge=False); C.set(C.cap(lerp((cx + mx, G - 1), t, .12), lerp((cx + mx, G - 1), t, .94), .5) & (A | B), 6 - lo * 2, CR)
        if near and shut > .85 and glow > .3: C.flat(C.cap(lerp(L, t, .10), lerp(L, t, .90), .3 + glow * .55) & C.op, GL, 2 + int(glow > .6) + int(glow > 1.0), glow=True)
        if near and i == 2 and shut > .85 and glow > .3:                    # her light, coming through the crystal
            for q, lv in ((1.0, 2), (.7, 3), (.4, 5)): h_ = (13 + glow * 15) * q; w_ = (3.0 + glow * 3.4) * q; C.flat(C.poly([(cx + 1, wy - 18 - h_), (cx + 1 + w_, wy - 16), (cx + 1, wy - 14 + h_), (cx + 1 - w_, wy - 16)]) & C.op, GL, min(5, lv - int(glow < .6)), glow=True)
def fling_(C, fm, at, k, n=9, seed=0):
    """Crystals flung off all round."""
    for i in range(n): a = 6.283 * (i + .5 * (seed % 2)) / n + .2; d = 26 + k * 46; crys(C, fm['crys'], (at[0] + math.cos(a) * d, at[1] + math.sin(a) * d * .82), a + 1.571, 11 - k * 4, 3.6 - k * 1.2)


def draw(fm, view='side', bob=0.0, glow=0.4, hurt=False, ph=0.0, gait=None, lean=0.0, hN=(30, -10), hF=(-14, -8), sa=0.08, head=0.0, n=3, rad=46.0, shut=0.0, fling=0.0, crack=0.0, dead=False, over=0.0, drag=0.0, spread=1.0, both=False, sway=0.0, heap=0.0, tall=0.0, hands=None):
    """gait: how far through a glide. lean: above the waist, forward. hN, hF: her near hand (with the sceptre) and far one, from the waist. sa: how far the sceptre
    is tipped forward. n, rad: the loose crystals, and how far out they turn. shut: the crystals closed over her. fling: crystals thrown off. over: crystals
    gathered above her, points down. heap: fallen to pieces."""
    C = Canvas(S); CR, CO, GD, GL = fm['crys'], fm['core'], fm['gold'], fm['glow']; wave = 0.0; amp = 0.0
    if view != 'side': return draw_front(fm, C, view, bob, ph, glow, gait=gait, lean=lean, hands=hands, sa=sa, n=n, rad=rad, shut=shut, fling=fling, crack=crack, over=over, spread=spread, head=head, hurt=hurt, sway=sway, both=both, tall=tall)
    if gait is not None: wave = gait * 6.283; amp = 4.2; bob += -1.2 + 1.2 * math.sin(wave * 1); lean += .045 + .02 * math.sin(wave); drag += 4.0; ph += wave / 3.0; hN = (hN[0] + 1.5 * math.sin(wave), hN[1] - 1.5 + 1.5 * math.cos(wave)); hF = (hF[0] - 3 - 2 * math.sin(wave), hF[1]); sa += .05 * math.sin(wave - .7)
    cx = 64.0; wy = 94.0 + bob; U = lambda o: add((cx, wy), rot(o, -lean)); orb_y = wy - 30
    if heap: return heap_(fm, C, cx, heap, glow, dead)
    C.body_light(C.poly([(cx - 34, G), (cx - 14, wy), U((-22, -36)), U((24, -36)), (cx + 14, wy), (cx + 36, G)]), flat=0.4, top=0.35)
    orbit(C, fm, cx, orb_y, ph, n, rad, False, tall)
    if shut: husk(C, fm, cx, wy, shut, glow, ph, near=False)
    full = shut < .97
    if full:
        # the far arm
        shF = U((-8, -32)); hf = U(hF); C.paint(C.limb([shF, add(lerp(shF, hf, 0.5), (-3, 2)), hf], [4.2, 3.8, 3.2]), CO, steps=[1, 2], mix=0.2)
        # the gown: shards spreading out over the floor, a jagged hem
        for x0, x1, tx, ty in ((-36, -18, -40, -26), (24, 40, 44, -24)): shard(C, CR, (cx + x0 - drag, G - 1), (cx + x1 - drag, G - 1), (cx + tx - drag * .4, wy + 18 + ty * 0.3 - (math.sin(wave - tx * .05) * amp if amp else 0)), far=True)
        gown_(C, fm, cx, wy, wave, amp, drag, spread, crack)
        # bodice, shoulders
        bod = C.poly([U(p) for p in ((-7, 2), (-10, -14), (-15, -30), (-10, -36), (14, -36), (20, -30), (12, -14), (8, 2))])
        C.paint(bod, CO, steps=[1, 2, 3, 4], mix=0.5, flat=0.5)
        if not dead: C.paint(C.poly([U(p) for p in ((3, -30), (11, -30), (7, -6))]), GL, v=0.5, steps=[2, 3] if glow < 1 else [3, 4], mix=0.0, glow=True); C.flat(C.ell(*U((7, -24)), 1.4 + max(0, glow - .6), 1.4 + max(0, glow - .6)), GL, 5, glow=True)      # the heart-stone, turned toward the front
        C.paint(C.cap((cx - 9, wy - 1), (cx + 9, wy - 1), 2.2), GD, steps=[1, 2, 3], mix=0.2)
        shard(C, CR, U((-12, -31)), U((-4, -31)), U((-16, -42)), far=True); shard(C, CR, U((8, -30)), U((20, -30)), U((24, -44)))      # sharp shoulders (1.0.1: side on, the far one smaller, behind)
        # head: a faceless mask, two slits of light, a crown of tall shards behind it
        hc = U((6, -46)); H = lambda o: add(hc, rot(o, -lean * .6 - head))
        for k, (dx, h, tilt) in enumerate(((-10, 16, -5), (-5, 24, -2), (0, 30, 0), (5, 24, 2), (10, 16, 5), (-14, 10, -8), (14, 10, 8))): shard(C, CR, H((dx - 3, -6)), H((dx + 3, -6)), H((dx + tilt, -6 - h)), far=k in (5, 6))
        # 1.0.1: a face carved in crystal, in profile: a high brow, a straight nose, closed lips, a pointed chin, one slit eye looking ahead
        mask = C.poly([H(p) for p in ((-7, -8), (6, -8), (8, -3), (11, 3), (8, 4), (8, 7), (7, 8), (6, 11), (2, 13), (-4, 11), (-8, 3))])
        C.paint(mask, CR, steps=[3, 4, 5], mix=0.5, flat=0.5)
        C.set(mask & C.poly([H(p) for p in ((-8, -8), (-2, -8), (-2, 12), (-8, 6))]), 2, CR); C.set(mask & C.poly([H(p) for p in ((3, -3), (11, 3), (6, 4))]), 5, CR)      # the shaded side of the head, the lit ridge of the nose
        C.set(C.cap(H((4, 7)), H((8, 7)), 0.5) & mask, 1, CR); C.set(C.cap(H((-1, 2)), H((3, 9)), 0.5) & mask, 2, CR)                     # the line of the lips, the cheek's facet
        C.paint(C.cap(H((-8, -7)), H((7, -7)), 1.4), GD, steps=[2, 3, 4], mix=0.0)
        if not dead:
            C.flat(C.cap(H((2, -1)), H((7, -2)), 0.9 + max(0, glow - .7) * .6 if not hurt else 0.5), GL, 4 if not hurt else 2, glow=True); C.flat(C.ell(*H((5.5, -1.5)), 1.0, 0.7), GL, 5, glow=True)
            if glow > 1.0: C.flat(C.limb([H((6, -1.5)), H((-1, -4)), H((-9, -5))], [1.2, .8, .2]), GL, 3, glow=True)      # its light trailing back
        if hurt or crack > .5:
            for a_, b_ in (((-2, -8), (1, 4)), ((1, 4), (-1, 10))): C.set(C.cap(H(a_), H(b_), 0.5) & mask, 1, CR)
        # the near arm and the sceptre
        shN = U((18, -30)); hand = U(hN); d = math.hypot(hand[0] - shN[0], hand[1] - shN[1]); mid = lerp(shN, hand, 0.5); bend = max(0.0, 30 - d) * .45; el = add(mid, (4 - bend * .5, 4 + bend) if hand[1] > shN[1] - 10 else (5 + bend * .7, 1 + bend * .2))
        arm = C.limb([shN, el, hand], [4.6, 4.0, 3.4])
        top = add(hand, rot((0, -26), -sa)); bot = add(hand, rot((0, 22), -sa))
        if bot[1] > G - 2: k_ = (G - 2 - hand[1]) / max(1e-3, bot[1] - hand[1]); bot = lerp(hand, bot, k_); top = add(hand, rot((0, -26 - 22 * (1 - k_)), -sa))
        if both: C.paint(C.limb([U((-6, -32)), add(lerp(U((-6, -32)), hand, .5), (6, 5)), lerp(hand, bot, .35)], [4.0, 3.6, 3.2]), CO, steps=[1, 2, 3], mix=.2)
        C.paint(C.cap(bot, top, 1.3), GD, steps=[1, 2, 3, 4], mix=0.0)
        for t in (0.35, 0.7): C.paint(C.ell(*lerp(bot, top, t), 2.2, 1.4), GD, steps=[2, 3], mix=0.0)
        prism(C, fm, top, glow, ph, sa, dead)
        C.paint(arm, CO, steps=[1, 2, 3, 4], mix=0.2); shard(C, CR, lerp(el, hand, 0.25), lerp(el, hand, 0.75), add(lerp(el, hand, 0.45), (5, 3)))                 # a shard grown on the forearm
        C.paint(C.ell(*hand, 3.4, 3.0), CO, steps=[2, 3, 4], mix=0.0)
    if over:
        for k in range(5): x = cx - 34 + k * 17; crys(C, CR, (x + 4, wy - 88 - 9 * math.sin(math.pi * k / 4) + (1 - over) * 22 + math.sin(ph + k) * 2), 3.1416 + (k - 2) * .10, 13 * min(1, over + .3), 3.6)
    if shut: husk(C, fm, cx, wy, shut, glow, ph)
    orbit(C, fm, cx, orb_y, ph, n, rad, True, tall)
    if fling: fling_(C, fm, (cx, wy - 26), fling, 10, int(ph * 3))
    C.op &= C.yy < G; top_light(C, [CR, CO])
    return C.image()


def heap_(fm, C, cx, k, glow, dead):
    """What is left of her: broken crystal, the crown and the mask lying on it."""
    CR, GD, GL, CO = fm['crys'], fm['gold'], fm['glow'], fm['core']; C.body_light(C.ell(cx, G - 10, 50, 24), flat=.3, top=.4)
    C.paint(C.cap((cx + 12, G - 3), (cx + 58, G - 8), 1.3), GD, steps=[1, 2, 3], mix=0.0); prism(C, fm, (cx + 62, G - 9), .4, 0, 1.4, dead)
    for i, (x, w, h, t) in enumerate(((-44, 8, 11, -12), (-30, 10, 24, -10), (30, 9, 20, 12), (44, 7, 12, 10), (-16, 11, 31, -4), (18, 11, 27, 7), (2, 12, 23, 1), (-38, 7, 8, -2), (38, 7, 9, 3), (-24, 9, 13, -4), (26, 9, 14, 6), (-6, 9, 13, -5), (11, 9, 12, 4))):
        shard(C, CR, (cx + x - w, G - 1), (cx + x + w, G - 1), (cx + x + t, G - 1 - h * k), far=i < 4)
    if not dead: [C.flat(C.cap((cx + x, G - 3), (cx + x + 3, G - 12), .6 + glow * .5) & C.op, GL, 3, glow=True) for x in (-26, -8, 12, 26)]
    hc = (cx + 8, G - 27 * k); H = lambda o: add(hc, rot(o, -1.15))
    for dx, h, tilt in ((-10, 16, -5), (-5, 22, -2), (0, 14, 0), (5, 24, 2), (10, 16, 5)): shard(C, CR, H((dx - 3, -6)), H((dx + 3, -6)), H((dx + tilt, -6 - h)))
    mask = C.poly([H(p) for p in ((-7, -8), (6, -8), (8, -3), (11, 3), (8, 4), (8, 7), (7, 8), (6, 11), (2, 13), (-4, 11), (-8, 3))]); C.paint(mask, CR, steps=[3, 4, 5], mix=0.5, flat=0.5); C.paint(C.cap(H((-8, -7)), H((7, -7)), 1.4), GD, steps=[2, 3, 4], mix=0.0)
    C.set(C.cap(H((-2, -8)), H((1, 4)), .6) & mask, 1, CR); C.set(C.cap(H((1, 4)), H((-2, 11)), .6) & mask, 1, CR); C.set(C.cap(H((2, -1)), H((7, -2)), .8) & mask, 0, CR)
    C.op &= C.yy < G; top_light(C, [CR, CO])
    return C.image()


def draw_front(fm, C, view, bob, ph, glow, gait=None, lean=0.0, hands=None, sa=0.0, n=3, rad=46.0, shut=0.0, fling=0.0, crack=0.0, over=0.0, spread=1.0, head=0.0, hurt=False, sway=0.0, both=False, tall=0.0):
    CR, CO, GD, GL = fm['crys'], fm['core'], fm['gold'], fm['glow']; back = view == 'back'; ws = 1 if back else -1; wave = 0.0; amp = 0.0; hands = hands or ((28, -8), (22, -4))       # the sceptre's hand first, each from the waist, outward
    if gait is not None: wave = gait * 6.283; amp = 3.6; bob += -1.2 + 1.2 * math.sin(wave); ph += wave / 3.0; sway += .5 * math.sin(wave)
    cx = 72.0; wy = 94.0 + bob; tx = cx + sway * 3; W = lambda x, y: (tx + x + sway * (-y) * .05, wy + y + lean * 9 * (-y) / 46)
    C.body_light(C.poly([(cx - 36, G), (cx - 14, wy), (cx - 22, wy - 36), (cx + 22, wy - 36), (cx + 14, wy), (cx + 36, G)]), flat=0.4, top=0.35)
    orbit(C, fm, cx, wy - 30, ph, n, rad, False, tall)
    if shut: husk(C, fm, cx, wy, shut, glow, ph, near=False)
    if shut < .97:
        hx, hy = W(0, -46); hy += head * 6
        def crown():
            for k, (dx, h, tilt) in enumerate(((-12, 16, -5), (-6, 24, -2), (0, 30, 0), (6, 24, 2), (12, 16, 5))): shard(C, CR, (hx + dx - 3, hy - 6), (hx + dx + 3, hy - 6), (hx + dx + tilt, hy - 6 - h))
        crown()
        for sx, tx_ in ((-1, -42), (1, 42)): shard(C, CR, (cx + sx * 28 - 7, G - 1), (cx + sx * 28 + 7, G - 1), (cx + tx_, wy + 12 - (math.sin(wave + sx) * amp if amp else 0)), far=True)
        gown_(C, fm, cx, wy, wave, amp, 0.0, spread * 1.02, crack)
        bod = C.poly([W(-7, 2), W(-10, -14), W(-21, -30), W(-15, -36), W(15, -36), W(21, -30), W(10, -14), W(7, 2)])
        C.paint(bod, CO, steps=[1, 2, 3, 4], mix=0.5, flat=0.5); C.paint(C.cap((cx - 9, wy - 1), (cx + 9, wy - 1), 2.2), GD, steps=[1, 2, 3], mix=0.2)
        if not back: C.paint(C.poly([W(-5, -30), W(5, -30), W(0, -6)]), GL, v=0.5, steps=[2, 3] if glow < 1 else [3, 4], mix=0.0, glow=True)
        else:                                                         # down her back, crystals grown along the spine
            for k in range(4): shard(C, CR, W(-3.4, -28 + k * 7), W(3.4, -28 + k * 7), W(0, -37 + k * 7))
        for sx in (-1, 1): shard(C, CR, W(sx * 18 - 6, -30), W(sx * 18 + 6, -30), W(sx * 28, -44))
        def arm_(sx):
            hv = hands[0] if sx == ws else hands[1]; hand = (tx + sx * hv[0], wy + hv[1]); sh = W(sx * 20, -30); mid = lerp(sh, hand, .5); el = add(mid, (sx * (4 if hand[1] > sh[1] - 6 else 7), 2 if hand[1] > sh[1] - 6 else 3))
            if sx == ws:                                              # the sceptre, standing in her grip: in her right hand, on our left as she faces us
                a_ = sa * -sx; top = add(hand, rot((0, -32), a_)); bot = add(hand, rot((0, 30), a_)); bot = (bot[0], min(bot[1], G - 2))
                C.paint(C.cap(bot, top, 1.3), GD, steps=[1, 2, 3, 4], mix=0.0); prism(C, fm, top, glow if not back else glow * .9, ph, -a_)
            C.paint(C.limb([sh, el, hand], [4.6, 4.0, 3.4]), CO, steps=[1, 2, 3, 4], mix=0.2)
            shard(C, CR, lerp(el, hand, .15), lerp(el, hand, .7), add(lerp(el, hand, .4), (sx * 7, 0))); C.paint(C.ell(hand[0], hand[1], 3.4, 3.0), CO, steps=[2, 3, 4], mix=0.0)      # her fingers closed round it
        for sx in (-1, 1): arm_(sx)
        mask = C.poly([(hx - 8, hy - 8), (hx + 8, hy - 8), (hx + 9, hy + 2), (hx + 3, hy + 12), (hx - 3, hy + 12), (hx - 9, hy + 2)])
        if back:
            C.paint(mask, CR, steps=[2, 3, 4], mix=0.5, flat=0.5)
            for dx in (-6, 0, 6): shard(C, CR, (hx + dx - 3, hy - 6), (hx + dx + 3, hy - 6), (hx + dx * 1.3, hy + 14 - abs(dx) * .6), far=False)      # crystal falling down behind like hair
        else: C.paint(mask, CR, steps=[3, 4, 5], mix=0.5, flat=0.5)
        C.paint(C.cap((hx - 9, hy - 7), (hx + 9, hy - 7), 1.4), GD, steps=[2, 3, 4], mix=0.0)
        if not back:
            for sgn in (-1, 1): C.flat(C.cap((hx + sgn * 2, hy), (hx + sgn * 7, hy - 1.5), (0.9 if not hurt else .5) + max(0, glow - .7) * .7), GL, 4 if not hurt else 2, glow=True)
            C.set(mask & C.poly([(hx, hy + 1), (hx + 2, hy + 7), (hx, hy + 8)]), 5, CR); C.set(mask & C.poly([(hx, hy + 1), (hx - 2, hy + 7), (hx, hy + 8)]), 2, CR)      # 1.0.1: a nose
            C.set(C.cap((hx - 2.5, hy + 9.5), (hx + 2.5, hy + 9.5), 0.5) & mask, 1, CR)                                 # closed lips
            C.set(mask & C.poly([(hx - 9, hy + 2), (hx - 4, hy + 4), (hx - 3, hy + 12)]), 2, CR)                       # the shaded cheek
            if hurt or crack > .5: C.set(C.cap((hx + 3, hy - 8), (hx + 1, hy + 3), .5) & mask, 1, CR); C.set(C.cap((hx + 1, hy + 3), (hx + 4, hy + 9), .5) & mask, 1, CR)
    if over:
        for k in range(5): x = cx - 34 + k * 17; crys(C, CR, (x, wy - 88 - 9 * math.sin(math.pi * k / 4) + (1 - over) * 22 + math.sin(ph + k) * 2), 3.1416 + (k - 2) * .10, 13 * min(1, over + .3), 3.6)
    if shut: husk(C, fm, cx, wy, shut, glow, ph)
    orbit(C, fm, cx, wy - 30, ph, n, rad, True, tall)
    if fling: fling_(C, fm, (cx, wy - 26), fling, 10, int(ph * 3))
    C.op &= C.yy < G; top_light(C, [CR, CO])
    return C.image()


def frames(fm):
    """Its own sheet: twenty-five pictures, as every creature's (Creature.STEPS)."""
    D = lambda **k: draw(fm, **k); side = [D(gait=i / 8.0) for i in range(8)]; fr = [D(view=v, gait=i / 4.0) for v in ('front', 'back') for i in range(4)]
    return [D(ph=0.0), D(ph=0.5, bob=-1, glow=0.5), side[0], side[2], side[4], side[6],
            D(hN=(28, -30), glow=0.6, ph=0.3, lean=-.05), D(hN=(44, -26), sa=.5, lean=.14, glow=1.0, ph=0.6, hF=(-20, -14)), D(hurt=True, glow=0.2, bob=2, ph=0.9, lean=-.16, crack=.4, hF=(-22, -24), hN=(32, -14)), D(hN=(26, -48), glow=0.9, ph=0.4, bob=-2, lean=-.08), D(hN=(34, -20), glow=0.6, ph=0.8, sa=.2),
            fr[0], fr[2], fr[4], fr[6], side[1], side[3], side[5], side[7], fr[1], fr[5],
            D(view='front', hands=((26, -44), (24, -6)), glow=.9, bob=-2), D(view='front', hands=((16, -14), (30, -22)), glow=1.0, lean=.5, bob=2), D(view='back', hands=((26, -44), (24, -6)), glow=.9, bob=-2), D(view='back', hands=((18, -20), (30, -22)), glow=1.0, lean=.4, bob=2)]


if __name__ == '__main__':
    main('boss_crystal', frames, FORMS)
