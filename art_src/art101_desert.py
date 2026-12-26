"""1.0: THE BURIED COLOSSUS (144 px frames): a giant statue carved for a king long ago.

The upper half of a sandstone king, the rest of it still under the dune it rises from. Its face is broad and calm and cracked through,
one eye socket burning turquoise, the other dark; on its head is a tall crown of carved stone banded in gold and lapis, its top broken
off. The shoulders are huge, one of them chipped away; bands of lapis and gold cross its chest. Turquoise light shows through the cracks
in it and sand runs out of them. To strike it lifts a fist like a boulder and brings it down.

Frames (the game's): 0-1 still, sand trickling; 2-5 grinding forward through the dune; 6 the fist rising; 9 the fist high; 7 the slam;
10 lifting the fist off the ground; 8 hurt, rocked back; 11-12 toward you; 13-14 away."""
import math
import numpy as np
from art101_rig import Canvas, R, shift, forms, rot, add, lerp, ik, blade, eye, seams, top_light, main
from art281_kit import step

S = 144; G = 141.0
FORMS = forms(dict(stone=['ink:1', 'sandstone:0', 'sandstone:1', 'sandstone:2', 'sandstone:3', 'sandstone:4', 'sandstone:5'],
                   sand=['ink:1', 'sand:0', 'sand:1', 'sand:2', 'sand:3', 'sand:4', 'sand:5'],
                   gold=['ink:1', 'gold:0', 'gold:1', 'gold:2', 'gold:3', 'gold:4'],
                   lapis=['ink:0', 'cloth_blue:0', 'cloth_blue:1', 'cloth_blue:2', 'cloth_blue:3', 'cloth_blue:4'],
                   glow=['water_teal:1', 'magic_teal:0', 'magic_teal:1', 'magic_teal:2', 'magic_teal:3', 'magic_teal:4']),
              ['', 'Wildmark', 'Pale', 'Storm', 'Gilded'], dict(stone='main', glow='glow', gold='accent', lapis='dark'))


def cracks(C, mask, glow, segs, lvl=2):
    for a, b in segs:
        C.flat(C.cap(a, b, 0.55) & mask, glow, lvl, glow=True)


def fist(C, fm, at, r, ang=0.0):
    ST = fm['stone']
    f = C.blob([add(at, rot(p, ang)) for p in ((-r, -r * 0.7), (r * 0.6, -r * 0.9), (r, -r * 0.1), (r * 0.8, r * 0.8), (-r * 0.6, r * 0.9), (-r * 1.05, r * 0.2))], 2)
    C.paint(f, ST, steps=[1, 2, 3, 4], mix=0.4)
    for k in (-1, 0, 1): C.set(C.cap(add(at, rot((r * 0.3, k * r * 0.45), ang)), add(at, rot((r * 0.95, k * r * 0.4), ang)), 0.5) & f, 1, ST)
    return f


def block(a, b, ra, rb):
    """A squared limb of stone from a to b."""
    dx, dy = b[0] - a[0], b[1] - a[1]; d = max(1e-3, math.hypot(dx, dy)); n = (-dy / d, dx / d); return [add(a, (n[0] * ra, n[1] * ra)), add(a, (-n[0] * ra, -n[1] * ra)), add(b, (-n[0] * rb, -n[1] * rb)), add(b, (n[0] * rb, n[1] * rb))]
def pour(C, SA, at, ln, seed, w=1.0):
    """Sand running down off him."""
    for k in range(3):
        x = at[0] + (k - 1) * 3.2 * w; l_ = ln * (1 - .25 * ((k + seed) % 3)); C.paint(C.limb([(x, at[1]), (x + .4, at[1] + l_ * .6), (x + ((k + seed) % 2) * 1.5, at[1] + l_)], [1.3 * w, .9, .4]) & (C.yy < G - 2), SA, steps=[3, 4, 5], mix=0.2, edge=False)
def spray(C, SA, at, r, seed, n=9, k=1.0):
    """Sand thrown up where a fist lands: a low cloud either side of it, and grains flying."""
    rng = np.random.RandomState(seed); m = np.zeros(C.xx.shape, bool)
    for sg in (-1, 1):
        for i in range(4): x = sg * r * (.42 + i * .27) + (rng.rand() - .5) * 3; y = -r * (.30 - i * .02) * (1.1 - i * .2) - rng.rand() * 2; q = r * (.30 - i * .045); m |= C.ell(at[0] + x, at[1] + y + 3, q * 1.15, q)
    C.paint(m & (C.yy < G - 1), SA, steps=[2, 3, 4, 5], mix=0.4)
    for i in range(n):
        a = -math.pi * (0.10 + 0.80 * (i + rng.rand() * .5) / n); l_ = r * (.75 + rng.rand() * .7); q = add(at, (math.cos(a) * l_ * 1.3, math.sin(a) * l_ * k)); C.flat(C.ell(*q, 1.2 + (i % 3) * .5, 1.0 + (i % 3) * .4) & (C.yy < G - 1), SA, 4 + i % 2)
def rays(C, GL, at, k, seed, both=False):
    """The eye blazing: a long glint across it, a short one down it."""
    f = 9 + 9 * k + (seed % 2) * 3; w = 1.0 + k * .4
    for q, lv in ((1.0, 3), (.62, 5)):
        C.flat(C.limb([(at[0] - (f * q if both else 5 * q), at[1]), at, (at[0] + f * q, at[1])], [.3, w * q + .2, .3]), GL, lv, glow=True); v = (5 + 4 * k) * q; C.flat(C.limb([(at[0], at[1] - v), at, (at[0], at[1] + v)], [.3, w * q, .3]), GL, lv, glow=True)


def dune_(C, fm, lo=0.0, hump=0.0, slide=0.0, front=False):
    """The sand he stands in. hump: heaped up ahead of him as he drags himself on, slide: how far its ripples have gone by."""
    SA = fm['sand']; pts = [(4, G), (14, G - 12), (40, G - 22), (104, G - 22), (130, G - 12), (140, G)] if front else [(4, G), (14, G - 10), (40, G - 18 + lo), (78, G - 19 + lo), (112, G - 12 - hump), (128, G - 5 - hump * .8), (136, G)]
    dune = C.blob(pts, 2) & (C.yy < G); C.paint(dune, SA, steps=[1, 2, 3, 4], mix=0.4); C.set(dune & ~shift(dune, 1, 0), 5, SA)
    for k in range(3): C.set(dune & (np.abs(C.yy - (G - 6 - k * 5) - np.sin(C.xx * 0.15 + k + slide) * 1.5) < 0.6), 2, SA)
    return dune


def draw(fm, view='side', rise=0.0, near=None, far=None, lean=0.0, hurt=False, trickle=0.0, gait=None, look=0.0, jaw=0.0, blaze=0.0, turn=0.0, hump=0.0, hit=0, bx=0.0, dead=False, hands=None, sway=0.0, hd_=0.0, bent=1):
    """near, far: where his fists are. lean: forward above 0. look: his face raised. jaw: his mouth open. blaze: the light in his eye. turn: his far shoulder brought
    round. hump: the sand heaped ahead of him. hit: a fist has just struck the sand (each number throws it another way). dead: the light has gone out."""
    C = Canvas(S); ST, SA, GD, LA, GL = fm['stone'], fm['sand'], fm['gold'], fm['lapis'], fm['glow']; slide = 0.0; lx = (lambda s_: s_) if not dead else (lambda s_: 0)
    if view != 'side': return draw_front(fm, C, view, trickle, gait=gait, rise=rise, hands=hands, look=look, jaw=jaw, blaze=blaze, hurt=hurt, sway=sway, hit=hit, lean=lean)
    fN = near or (106, 122); fF = far or (28, 125)
    if gait is not None:                                              # he drags himself through the sand: a fist set down ahead, the whole of him hauled up to it
        d1, h1 = step(gait, 13, .62, 17); d2, h2 = step(gait + .5, 11, .62, 13); fN = (108 + d1, 123 - h1); fF = (34 + d2, 125 - h2); pull = math.sin(gait * 6.283); lean += .05 + .05 * math.sin(gait * 12.566 - .8); rise += 1.5 * math.sin(gait * 12.566); hump += 3 + 2.0 * math.sin(gait * 12.566 - 1.2); slide = gait * 6.283; turn += -.12 * pull; look += .04 * math.sin(gait * 12.566)
    wx, wy = 60.0 + bx, 128.0 - rise; P = lambda o: add((wx, wy), rot(o, -lean)); sh = P((22 - turn * 6, -60)); shF = P((-18 + turn * 30, -62)); hd = P((16 + hd_, -86)); hr = look * .8 - lean * .55; H = lambda o: add(hd, rot(o, hr))
    torso_pts = [(-22, 4), (-30, -40), (-26, -62), (-6, -70), (26, -68), (34, -50), (26, -14), (20, 4)]
    C.body_light(C.poly([P(p) for p in torso_pts]), flat=0.5, top=0.35)
    # the far arm
    eF = ik(shF, fF, 30, 32, -1 if fF[0] < shF[0] + 14 and fF[1] > shF[1] else 1); C.paint(C.poly(block(shF, eF, 10, 9)) | C.ell(*eF, 9, 9), ST, steps=[1, 2, 2], mix=0.3, flat=.5); lo_ = C.poly(block(eF, fF, 9.4, 8.6)); C.paint(lo_, ST, steps=[1, 2, 2], mix=0.3, flat=.5); C.paint(lo_ & C.cap(lerp(eF, fF, .55), lerp(eF, fF, .72), 11), GD, steps=[0, 1, 2], mix=0.2, edge=False)
    fist(C, fm, fF, 11.5, math.atan2(-(fF[1] - eF[1]), fF[0] - eF[0]) + 1.2)
    if fF[1] < 90: pour(C, SA, add(fF, (0, 9)), 12 + trickle * 6, 1)
    def horn(sgn, dark):
        # 1.0.1: a ram's horn grows from the temple, behind the eye, sweeps back and curls down round the ear (it used to stand on top of the head, over the crown)
        pts = [H((o[0] + (4 if dark else -2), o[1])) for o in ((sgn * 2, -6), (sgn * -8, -13), (sgn * -17, -9), (sgn * -19, 2), (sgn * -13, 9), (sgn * -8, 4))]
        hm = C.limb(pts, [6.4, 6.0, 5.4, 4.6, 3.4, 2.2]); C.paint(hm, ST, steps=[1, 2, 3] if dark else [1, 2, 3, 4], mix=0.3)
        for i in range(len(pts) - 1):
            for t in (0.3, 0.7): C.set(C.cap(lerp(pts[i], pts[i + 1], t), lerp(pts[i], pts[i + 1], t + 0.08), 1.0) & hm, 1, ST)
    horn(1, True)
    nk = C.poly([P((0, -66)), P((24, -64)), H((10, 10)), H((-10, 10))]); C.paint(nk, ST, steps=[1, 2, 3], mix=0.4, flat=.4)
    # torso: broad and squared, bands of gold and lapis across the chest
    body = C.poly([P(p) for p in torso_pts])
    C.paint(body, ST, steps=[1, 2, 3, 4], mix=0.6, pw=1.2, flat=0.6)
    for y, ramp, w in ((-46, GD, 2.0), (-42, LA, 1.6), (-38, GD, 1.4)): C.paint(body & C.cap(P((-34, y)), P((40, y + 3)), w), ramp, steps=[1, 2, 3], mix=0.3, edge=False)
    C.set(body & C.cap(P((-2, -66)), P((6, -20)), 0.7), 2, ST)          # the line of the chest
    U = (C.xx - wx) * math.cos(lean) + (C.yy - wy) * math.sin(lean); V = -(C.xx - wx) * math.sin(lean) + (C.yy - wy) * math.cos(lean)
    seams(C, body & (V > -30), ST, period=10, ang=1.57 - lean, amp=0.3, origin=(wx, wy))
    cw = .55 + blaze * .5
    if not dead:
        for q, w_ in enumerate(([(P((-10, -66)), P((-2, -52))), (P((-2, -52)), P((-6, -36))), (P((-2, -52)), P((8, -46))), (P((-16, -24)), P((-8, -12)))],)):
            for a, b in w_: C.flat(C.cap(a, b, cw) & body, GL, 3 + int(blaze > .7), glow=True)
        if blaze > .5: [C.flat(C.cap(P(a), P(b), .6) & body, GL, 3, glow=True) for a, b in (((8, -46), (18, -34)), ((-8, -12), (4, -4)), ((-6, -36), (-16, -24)))]
    # the head: squared, the face a flat plane with a straight nose, one eye burning
    if jaw > .05:                                                     # the mouth of a statue: the chin comes away, and there is light in there
        jw = C.poly([H(p) for p in ((-8, 10 + jaw * 5), (15, 9 + jaw * 7), (13, 17 + jaw * 9), (5, 20 + jaw * 9), (-9, 17 + jaw * 4))]); C.paint(jw, ST, steps=[1, 2, 3, 4], mix=0.4, flat=.5); C.flat(C.poly([H(p) for p in ((-4, 8), (15, 8), (14, 11 + jaw * 7), (-3, 11 + jaw * 5))]), R(['ink:0']), 0); C.flat(C.poly([H(p) for p in ((2, 9), (13, 9), (12, 10 + jaw * 5), (4, 10 + jaw * 4))]), GL, 2 + int(blaze > .5), glow=True) if not dead else None
    head = C.poly([H(p) for p in ((-12, -12), (12, -14), (16, -6), (18, 4), (16, 9 if jaw > .05 else 14), (6, 10 if jaw > .05 else 18), (-10, 12 if jaw > .05 else 16), (-13, 2))])
    C.paint(head, ST, steps=[2, 3, 4, 5], mix=0.45, flat=0.6)
    face = C.poly([H(p) for p in ((4, -12), (12, -13), (17, -5), (19, 4), (16, 14), (6, 17))]) & head
    C.paint(face, ST, steps=[3, 4, 5], mix=0.5, edge=False, flat=0.7)
    nose = C.poly([H(p) for p in ((14, -4), (21, 5), (16, 7))]); C.paint(nose, ST, v=0.6, steps=[3, 4], mix=0.0)
    if jaw <= .05: C.set(C.cap(H((10, 11)), H((17, 11)), 0.6) & face, 1, ST)
    eye(C, GL if not dead else R(['ink:0'] * 6), *H((11, -3)), 2.8 + blaze * .7, 1.0 if hurt else 1.7 + blaze * .8, hr, sock=ST, sock_step=0, socket=1.6, hot=5)
    C.set(C.cap(H((6, -7)), H((16, -7)), 0.9) & head, 1, ST)             # the brow's shadow
    if not dead: cracks(C, head, GL, [(H((4, -12)), H((7, 2))), (H((7, 2)), H((4, 16)))], 2 + int(blaze > .5))
    jy = jaw * 9; beard = C.poly([H(p) for p in ((4, 16 + jy), (14, 15 + jy), (12, 28 + jy), (6, 30 + jy))]); C.paint(beard, ST, steps=[1, 2, 3], mix=0.3)
    for k in range(3): C.set(C.cap(H((6 + k * 2.5, 17 + jy)), H((6 + k * 2, 29 + jy)), 0.4) & beard, 1, ST)
    C.paint(C.cap(H((5, 25 + jy)), H((13, 24 + jy)), 1.2), GD, steps=[2, 3], mix=0.0)
    horn(1, False)
    # the crown: a band of gold and lapis seated round the brow and over the crown of the head, its points rising from the top
    cr = C.poly([H(p) for p in ((-13, -9), (-12, -17), (14, -19), (15, -10))])
    C.paint(cr, GD, steps=[1, 2, 3, 4], mix=0.4, flat=0.6)
    C.paint(cr & C.cap(H((-14, -13)), H((16, -14.5)), 1.4), LA, steps=[1, 2, 3], mix=0.3, edge=False)
    for x in (-7, 2, 11): blade(C, GD, H((x, -17)), H((x + 1, -27)), 2.4)
    if blaze > .3 and not dead: rays(C, GL, H((12, -3)), blaze, int(blaze * 10) % 2)
    for (x, y) in ((P((-10, -24))), (P((18, -54)))): C.paint(C.cap((x, y), (x + 0.5, y + 10 + trickle * 4), 0.7) & ~C.op.copy(), SA, steps=[3, 4], mix=0.0, edge=False)
    if trickle > 1: [pour(C, SA, P(q), 14 + trickle * 5, i, 1.2) for i, q in enumerate(((-24, -48), (4, -34), (26, -40)))]
    # the dune, then the near arm over it
    dune_(C, fm, max(0.0, rise) * .3, hump, slide)
    if fF[1] > 116 and fF[0] > 60: fist(C, fm, fF, 11.5)
    el = ik(sh, fN, 30, 32, bent if bent != 1 else (-1 if fN[1] < sh[1] + 6 or fN[0] < sh[0] - 4 else 1))
    up = C.poly(block(sh, el, 12.5, 10.5)); lo = C.poly(block(el, fN, 10.8, 10))
    C.paint(up | (C.ell(*el, 10.4, 10.4) & ~lo), ST, steps=[1, 2, 3, 4], mix=0.4, flat=0.6); C.paint(lo, ST, steps=[1, 2, 3, 4], mix=0.4, flat=0.6)
    C.paint(lo & C.cap(lerp(el, fN, 0.55), lerp(el, fN, 0.74), 12.5), GD, steps=[1, 2, 3], mix=0.2, edge=False)
    fa = math.atan2(-(fN[1] - el[1]), fN[0] - el[0]) + 1.2; fist(C, fm, fN, 13.5, fa)
    if blaze > .5 and not dead: cracks(C, lo | up, GL, [(sh, lerp(sh, el, .6)), (lerp(el, fN, .1), lerp(el, fN, .5))], 3)
    pd = C.poly([add(sh, rot(p, -lean)) for p in ((-14, 5), (-13, -8), (1, -14), (14, -8), (14, 5))]); C.paint(pd, ST, steps=[2, 3, 4], mix=0.5, flat=0.6)
    if not dead: cracks(C, pd, GL, [(add(sh, (-4, -12)), add(sh, (2, 4)))], 2)
    if fN[1] < 96: pour(C, SA, add(fN, (0, 11)), 14 + trickle * 6, 0, 1.2); pour(C, SA, add(el, (0, 9)), 10 + trickle * 4, 2)
    if hit: spray(C, SA, (min(118, max(fN[0], fF[0] if fF[1] > 114 else 0)), G - 6), 22, hit)
    C.op &= C.yy < G; top_light(C, [ST, SA])
    return C.image()


def draw_front(fm, C, view, trickle, gait=None, rise=0.0, hands=None, look=0.0, jaw=0.0, blaze=0.0, hurt=False, sway=0.0, hit=0, lean=0.0):
    ST, SA, GD, LA, GL = fm['stone'], fm['sand'], fm['gold'], fm['lapis'], fm['glow']; cx = 72 + sway * 4; back = view == 'back'; hs = [list(h) for h in (hands or ((-46, 124), (46, 124)))]; slide = 0.0
    if gait is not None:
        for i in (0, 1): _, h = step(gait + .5 * i, 9, .62, 17); hs[i][1] -= h; hs[i][0] += (3 if i else -3) * (h / 17.0)
        rise += 1.5 * math.sin(gait * 12.566); cx += 2.5 * math.sin(gait * 6.283); slide = gait * 6.283
    dy = -rise + lean * 14; V = lambda x, y: (cx + x, y + dy)
    C.body_light(C.blob([V(-34, 120), V(-36, 70), V(36, 70), V(34, 120)], 1), flat=0.15, top=0.3)
    def arm(i, over):
        sgn = (-1, 1)[i]; sh = V(sgn * 34, 72); fs = (72 + sway * 4 + hs[i][0], hs[i][1] + (dy if hs[i][1] < 100 else 0)); el = ik(sh, fs, 28, 30, 1 if (sgn > 0) == (fs[1] > sh[1]) else -1)
        C.paint(C.poly(block(sh, el, 10.5, 9.5)) | C.ell(*el, 9.5, 9.5), ST, steps=[1, 2, 3, 4], mix=0.4, flat=.4); lo = C.poly(block(el, fs, 9.8, 9)); C.paint(lo, ST, steps=[1, 2, 3, 4], mix=0.4, flat=.4); C.paint(lo & C.cap(lerp(el, fs, .5), lerp(el, fs, .7), 11.5), GD, steps=[1, 2, 3], mix=0.2, edge=False); fist(C, fm, fs, 12)
        if fs[1] < 90: pour(C, SA, add(fs, (0, 10)), 14, i)
        return fs
    over = [abs(hs[i][0]) < 40 or (hs[i][0] > 0) != (i == 1) for i in (0, 1)]          # an arm brought across in front of him
    for i in (0, 1):
        if back == over[i] or not over[i]: arm(i, False)
    hy = -look * 5 + lean * 10
    for sgn in (-1, 1):
        pts = [V(sgn * 11, 38 + hy), V(sgn * 21, 30 + hy), V(sgn * 31, 38 + hy), V(sgn * 31, 52 + hy), V(sgn * 23, 56 + hy), V(sgn * 21, 48 + hy)]
        hm = C.limb(pts, [7, 6.6, 6, 5, 3.6, 2.2]); C.paint(hm, ST, steps=[1, 2, 3, 4], mix=0.3)
        for i in range(len(pts) - 1):
            for t in (0.3, 0.7): C.set(C.cap(lerp(pts[i], pts[i + 1], t), lerp(pts[i], pts[i + 1], t + 0.08), 1.0) & hm, 1, ST)
    body = C.poly([V(-28, 126 + max(0, rise)), V(-38, 80), V(-30, 62), V(30, 62), V(38, 80), V(28, 126 + max(0, rise))])
    C.paint(body, ST, steps=[1, 2, 3, 4], mix=0.6, pw=1.2, flat=0.6)
    for y, ramp in ((84, GD), (88, LA), (92, GD)): C.paint(body & C.cap(V(-40, y), V(40, y), 1.6), ramp, steps=[1, 2, 3], mix=0.3, edge=False)
    seams(C, body & (C.yy > 96 + dy), ST, period=10, ang=1.57, amp=0.3, origin=V(0, 100))
    if back:                                                          # from behind: the line of his back, the blades of his shoulders, a long cloth of stone under the crown
        C.set(body & C.cap(V(0, 66), V(0, 122), .7), 1, ST)
        for sgn in (-1, 1): C.set(body & C.limb([V(sgn * 8, 70), V(sgn * 22, 72), V(sgn * 24, 82)], [.8, .8, .5]), 2, ST)
    cw = .6 + blaze * .5
    for a, b in ((V(-8, 64), V(-2, 78)), (V(-2, 78), V(-8, 94)), (V(14, 100), V(20, 112))) + (((V(-8, 94), V(4, 108)), (V(16, 66), V(10, 80))) if blaze > .5 else ()): C.flat(C.cap(a, b, cw) & body, GL, 3 + int(blaze > .7), glow=True)
    E = lambda x, y: V(x, y + hy)
    if jaw > .05 and not back:
        jw = C.poly([E(-13, 58 + jaw * 4), E(13, 58 + jaw * 4), E(9, 68 + jaw * 9), E(-9, 68 + jaw * 9)]); C.paint(jw, ST, steps=[1, 2, 3, 4], mix=.4, flat=.5); C.flat(C.poly([E(-9, 57), E(9, 57), E(7, 61 + jaw * 8), E(-7, 61 + jaw * 8)]), R(['ink:0']), 0); C.flat(C.poly([E(-5, 58), E(5, 58), E(4, 60 + jaw * 6), E(-4, 60 + jaw * 6)]), GL, 2 + int(blaze > .5), glow=True)
    chin = 58 if jaw > .05 else 66
    face = C.poly([E(-13, 38), E(13, 38), E(14, 58), E(7, chin), E(-7, chin), E(-14, 58)])
    C.paint(face, ST, steps=[2, 3, 4, 5], mix=0.45, flat=0.6)
    if back: nm = C.poly([E(-13, 40), E(13, 40), E(16, 72), E(-16, 72)]); C.paint(nm, ST, steps=[1, 2, 3, 4], mix=.4, flat=.4); [C.set(C.cap(E(-10 + k * 5, 42), E(-12 + k * 6, 71), .5) & nm, 1, ST) for k in range(5)]
    cr = C.poly([E(-14, 40), E(-12, 28), E(12, 28), E(14, 40)]); C.paint(cr, GD, steps=[1, 2, 3, 4], mix=0.4, flat=0.6)
    C.paint(cr & C.cap(E(-15, 34), E(15, 34), 1.5), LA, steps=[1, 2, 3], mix=0.3, edge=False)
    for x in (-8, 0, 8): blade(C, GD, E(x, 29), E(x, 20), 2.4)
    if not back:
        eye(C, GL, *E(-5, 50), 2.6 + blaze * .8, .9 if hurt else 1.6 + blaze * .8, sock=ST, sock_step=0, socket=1.4, hot=5)
        C.set(C.ell(*E(5, 50), 2.6, 1.8) & face, 1, ST)
        C.set(C.cap(E(0, 51), E(0, 57), 0.7) & face, 2, ST)
        if jaw <= .05: C.set(C.cap(E(-4, 61), E(4, 61), 0.6) & face, 1, ST)
        cracks(C, face, GL, [(E(3, 42), E(1, 54)), (E(1, 54), E(4, chin))], 2 + int(blaze > .5))
        for k in range(3): C.paint(C.cap(E(-3 + k * 3, 66 + jaw * 8), E(-3 + k * 3, 74 + jaw * 8), 1.5), ST, steps=[1, 2, 3], mix=0.2)
        if blaze > .3: rays(C, GL, E(-5, 50), blaze * .8, int(blaze * 10) % 2, True)
    if trickle > 1: [pour(C, SA, V(*q), 14 + trickle * 4, i, 1.2) for i, q in enumerate(((-26, 78), (6, 96), (28, 80)))]
    dune_(C, fm, 0, 0, slide, True)
    for i in (0, 1):
        if over[i] and not back: arm(i, True)
        elif hs[i][1] > 112: fist(C, fm, (72 + sway * 4 + hs[i][0], hs[i][1]), 12)
    if hit: [spray(C, SA, (72 + hs[i][0], min(G - 6, hs[i][1] + 8)), 19, hit + i, 7) for i in (0, 1) if hs[i][1] > 112]
    C.op &= C.yy < G; top_light(C, [ST, SA])
    return C.image()


def frames(fm):
    """Its own sheet: twenty-five pictures, as every creature's (Creature.STEPS)."""
    D = lambda **k: draw(fm, **k); side = [D(gait=i / 8.0) for i in range(8)]; fr = [D(view=v, gait=i / 4.0) for v in ('front', 'back') for i in range(4)]
    return [D(), D(trickle=1, rise=1), side[0], side[2], side[4], side[6],
            D(near=(104, 78), lean=-0.05, rise=2, trickle=1), D(near=(114, 124), lean=0.18, rise=-2, hit=3, jaw=.3), D(lean=-0.12, hurt=True, near=(98, 122), look=.1, jaw=.2), D(near=(90, 14), lean=-0.1, rise=0), D(near=(112, 120), lean=0.08, rise=1),
            fr[0], fr[2], fr[4], fr[6], side[1], side[3], side[5], side[7], fr[1], fr[5],
            D(view='front', hands=((-34, 24), (34, 24)), rise=0), D(view='front', hands=((-22, 122), (22, 122)), lean=.4, hit=2, jaw=.4), D(view='back', hands=((-34, 24), (34, 24))), D(view='back', hands=((-40, 120), (40, 120)), lean=.3)]


if __name__ == '__main__':
    main('boss_desert', frames, FORMS)
