# 0.92.0 (cr4): the High Reaches' odd ones: the Tusk Seal and the Snowcap Penguin (Frostreach), the Magma Slime and the Cinder Imp
# (Emberfall).
# TUSK SEAL (48): a walrus: a great sack of a body lying along the ground, propped up on two front flippers, the hind flippers trailing,
#   the head raised on a thick neck with a bristled muzzle and two long ivory tusks hanging from it. It moves by humping forward; it
#   attacks by rearing up and throwing its weight down.
# SNOWCAP PENGUIN (32): upright: a slate-blue back and head, a white front, an orange beak and feet, two flippers. It waddles (a tilt from
#   foot to foot) and pecks.
# MAGMA SLIME (32): a dome of molten rock: orange, with a dark crust in plates over its top, yellow light in the cracks between them and a
#   drip of yellow on its crown. It moves by squashing and stretching (each drawn, never scaled at runtime).
# CINDER IMP (32): a small red imp on two legs: horns, pointed ears, a pot belly, clawed hands, little bat wings on its back, and a long
#   thin tail whose tip is a live flame. It flicks sparks.
from art92_cr4_rig import *


# ================================================================== TUSK SEAL
def seal_side(f, k=1.0, hump=0.0, head=(0, 0), rear=0.0, squint=False, mouth=False, flip_f=0.0, slam=False):
    """hump: the body arched (a step of its galumph, 0..1). rear: the front raised off the ground (the wind-up of the flop). slam: flat
    and spread, the flop landing."""
    S = 48; G = 45; layers = []
    cx = 22.0; top = 31.0 - hump * 2.0 - rear * 3.0; D = 13.0 - (2.0 if slam else 0)
    c0 = SC(S, k, 2); bd0 = c0.mat(f['body'], 3, f.get('first'))
    ff = (cx + 7.0 + flip_f, G); c0.fill(c0.poly([(cx + 4.0, top + 8.0 - rear), (ff[0] + 3.0, ff[1] - 1.0), (ff[0] + 3.4, ff[1] + 0.6), (ff[0] - 2.0, ff[1] + 0.6)]), bd0, 0.3)   # the far flipper
    layers.append(flat(c0))
    c = SC(S, k, 3); bd = c.mat(f['body'], 3, f.get('first')); bl = c.mat(f['belly'], 2, f.get('belly_first'))
    tail = c.poly([(cx - 9.0, G - 4.0), (cx - 17.0, G - 2.0 - hump), (cx - 18.0, G + 0.6), (cx - 14.0, G - 0.2), (cx - 9.0, G + 0.6)])
    c.sphere(tail, bd, cx - 15, G - 4, 6, 4)
    body = c.ellipse(cx - 2.0, G - D / 2.0 + 0.4 - hump * 0.5, 11.5 + (1.5 if slam else 0), D / 2.0 + hump * 0.6) | c.ellipse(cx + 5.0, top + 6.0, 6.5, 6.5 + rear)
    c.sphere(body, bd, cx - 4, top, 13, 9)
    c.sphere(c.ellipse(cx + 1.0, G - 1.5, 9.0, 2.0) & body, bl, cx, G - 3, 10, 3, amb=0.45)
    if f.get('saddle'): sd = c.mat(f['saddle'], 2); c.sphere(c.ellipse(cx - 3.0, top + 3.0, 7.0, 2.6) & body, sd, cx - 5, top + 1, 8, 3)
    if f.get('fins'):
        fn = c.mat(f['fins'], 2, f.get('fins_first'))
        for t_ in (-5.0, -1.0): c.face(c.poly([(cx + t_ - 1.6, top + 2.6), (cx + t_ + 0.8, top - 1.8), (cx + t_ + 1.6, top + 2.6)]), fn, (-0.4, -0.7, 0.5), amb=0.45)
    nf = (cx + 8.0 - flip_f, G); c.fill(c.poly([(cx + 4.0, top + 9.0 - rear), (nf[0] + 2.6, nf[1] - 1.4), (nf[0] + 3.4, nf[1] + 0.6), (nf[0] - 2.6, nf[1] + 0.6), (cx + 2.6, top + 11.0)]), bd, 0.52)
    layers.append(flat(c))
    c2 = SC(S, k, 4); bd2 = c2.mat(f['body'], 3, f.get('first')); mz = c2.mat(f['muzzle'], 2, f.get('muzzle_first')); tk = c2.mat(f['tusk'], 3, f.get('tusk_first'))
    hx, hy = cx + 10.5 + head[0], top + 2.6 + head[1] - rear * 1.5
    c2.sphere(c2.ellipse(hx, hy, 4.0, 3.6), bd2, hx - 1.5, hy - 1.5, 4.6, 4.2)
    mzm = c2.ellipse(hx + 3.0, hy + 1.6, 2.8, 2.2); c2.sphere(mzm, mz, hx + 2, hy + 0.6, 3, 2.6, amb=0.4)
    for (dx_, dy_) in ((2.0, 1.0), (3.6, 1.4), (2.6, 2.6)): c2.put(hx + dx_, hy + dy_, PAL.col(f['muzzle'], 0))      # the bristles
    for i, (dx_, a_) in enumerate(((2.2, 0.35), (3.6, 0.15))):                   # two long tusks, hanging from the upper lip
        tl = 6.5 if not mouth else 6.0
        tube(c2, [(hx + dx_, hy + 2.6), (hx + dx_ + a_ * 3.0, hy + 2.6 + tl * 0.55), (hx + dx_ + a_ * 4.5, hy + 2.6 + tl)], 0.9 - i * 0.15, 0.5, tk, amb=0.5 - 0.2 * i)
    if squint: c2.put(hx + 0.6, hy - 1.0, PAL.col('ink', 1)); c2.put(hx + 1.6, hy - 1.0, PAL.col('ink', 1))
    else: c2.put(hx + 1.0, hy - 1.4, PAL.col(*f['eye']))
    if f.get('horns'): hn = c2.mat(f['horns'], 2); c2.face(c2.poly([(hx - 1, hy - 3), (hx - 2.6, hy - 6), (hx + 0.6, hy - 3.4)]), hn, (-0.5, -0.5, 0.7), amb=0.5)
    layers.append(flat(c2))
    return compose(layers)


def seal_front(f, k=1.0, step=0, back=False):
    S = 48; G = 45; c = SC(S, k, 4); bd = c.mat(f['body'], 3, f.get('first')); bl = c.mat(f['belly'], 2, f.get('belly_first'))
    mz = c.mat(f['muzzle'], 2, f.get('muzzle_first')); tk = c.mat(f['tusk'], 3, f.get('tusk_first')); mid = 24.0
    for sgn in (-1, 1):                                                          # the front flippers out to the sides
        up = 1 if (sgn > 0) == bool(step) else 0
        c.fill(c.poly([(mid + sgn * 5.0, G - 6.0), (mid + sgn * 11.0, G - 1.4 - up), (mid + sgn * 11.4, G + 0.6 - up), (mid + sgn * 4.0, G + 0.6)]), bd, 0.45)
    c.sphere(c.ellipse(mid, G - 6.0, 9.5, 6.6), bd, mid - 3, G - 10, 11, 8)
    if back:
        c.sphere(c.ellipse(mid, G - 9.0, 5.0, 4.4), bd, mid - 2, G - 12, 6, 5)
        c.fill(c.poly([(mid - 2, G - 2), (mid - 6, G + 0.6), (mid + 6, G + 0.6), (mid + 2, G - 2)]), bd, 0.4)
        return finish(c)
    c.sphere(c.ellipse(mid, G - 3.5, 6.5, 3.0), bl, mid - 1, G - 5, 7, 3, amb=0.45)
    hy = G - 13.0
    c.sphere(c.ellipse(mid, hy, 4.6, 4.0), bd, mid - 1.5, hy - 1.5, 5, 4.6)
    c.sphere(c.ellipse(mid, hy + 2.6, 3.6, 2.2), mz, mid - 1, hy + 1.6, 4, 2.6, amb=0.4)
    for sgn in (-1, 1):
        tube(c, [(mid + sgn * 1.6, hy + 4.0), (mid + sgn * 1.9, hy + 7.0), (mid + sgn * 2.1, hy + 10.0)], 0.9, 0.5, tk, amb=0.45)
        c.put(mid + sgn * 2.4 - (1 if sgn < 0 else 0), hy - 1.6, PAL.col(*f['eye']))
    return finish(c)


def seal_frames(f, k=1.0):
    s_ = lambda **kw: seal_side(f, k, **kw)
    return [s_(), s_(head=(0, 1)), s_(hump=1.0, flip_f=1.5), s_(hump=0.4), s_(hump=0.0, flip_f=-1.5), s_(hump=0.4, head=(0, 1)),
            s_(rear=1.0, head=(-1, -1)), s_(slam=True, head=(2, 3), mouth=True), s_(head=(-1, -1), squint=True, hump=0.6), s_(rear=1.6, head=(-1, -2), mouth=True), s_(slam=True, head=(1, 2)),
            seal_front(f, k, 0), seal_front(f, k, 1), seal_front(f, k, 0, back=True), seal_front(f, k, 1, back=True)]


# ================================================================== SNOWCAP PENGUIN
def peng(f, k=1.0, tilt=0, step=0, lean=0.0, flap=0, squint=False, beak_open=False, view='side'):
    """tilt: the waddle (-1, 0, 1 px of sway); step: which foot is forward; lean: pitched forward (+) or back (-); flap: flippers raised."""
    S = 32; G = 29; c = SC(S, k, 3); bd = c.mat(f['body'], 3, f.get('first')); bl = c.mat(f['belly'], 2, f.get('belly_first')); ac = c.mat(f['acc'], 3, f.get('acc_first'))
    cx = 16.0 + tilt * 0.6 + lean; cy = 21.0
    for kk, dx_ in enumerate((-1.6, 1.6) if view != 'side' else (-0.8, 1.6)):     # the feet
        fx = cx + dx_ + (1.0 if (kk == step and view == 'side') else 0) - lean * 0.6; up = 1 if (kk == step and view != 'side') else 0
        c.fill(c.rrect(fx - 1.4, G - 1.0 - up, fx + 1.8 + (0.6 if view == 'side' else 0), G + 1.0 - up, 1), ac, 0.5)
    body = c.ellipse(cx, cy, 5.0, 7.6)
    c.sphere(body, bd, cx - 2, cy - 4, 6, 9)
    if view == 'side': c.sphere(c.ellipse(cx + 2.2, cy + 1.0, 3.2, 6.2) & body, bl, cx + 1, cy - 1, 4, 7, amb=0.5)
    elif view == 'front': c.sphere(c.ellipse(cx, cy + 1.0, 3.6, 6.4) & body, bl, cx - 1, cy - 1, 4, 7, amb=0.5)
    hy = cy - 7.6 + (1.0 if lean > 0 else 0)
    hx = cx + (1.0 + lean if view == 'side' else 0)
    c.sphere(c.ellipse(hx, hy, 3.6, 3.4), bd, hx - 1.5, hy - 1.5, 4, 4)
    if view != 'back':
        if view == 'side':
            c.fill(c.poly([(hx + 2.4, hy - 0.6), (hx + 6.0 + lean, hy + 0.4), (hx + 2.4, hy + (2.0 if beak_open else 1.2))]), ac, 0.6)
            if beak_open: c.fill(c.poly([(hx + 2.4, hy + 1.6), (hx + 5.0, hy + 2.6), (hx + 2.4, hy + 2.4)]), ac, 0.4)
            if squint: c.put(hx + 1, hy - 0.8, PAL.col('ink', 1)); c.put(hx + 2, hy - 0.8, PAL.col('ink', 1))
            else: c.put(hx + 1.4, hy - 1.0, PAL.col(*f['eye']))
            c.fill(c.ellipse(hx + 1.2, hy + 1.2, 1.4, 0.9), bl, 0.6)
        else:
            c.fill(c.poly([(hx - 1.2, hy + 0.8), (hx + 1.2, hy + 0.8), (hx, hy + 3.0)]), ac, 0.6)
            for sgn in (-1, 1): c.put(hx + sgn * 1.6 - (1 if sgn < 0 else 0), hy - 0.6, PAL.col(*f['eye']))
    if f.get('horns'):
        hn = c.mat(f['horns'], 2)
        for sgn in ((-1, 1) if view != 'side' else (-0.4,)): c.face(c.poly([(hx + sgn * 1.6 - 0.7, hy - 2.8), (hx + sgn * 2.2, hy - 5.0), (hx + sgn * 1.6 + 0.7, hy - 2.8)]), hn, (-0.5, -0.5, 0.7), amb=0.5)
    # the flippers
    fa = -0.9 if flap else 0.0
    for sgn in ((-1, 1) if view != 'side' else (1,)):
        root = (cx + sgn * 4.2 if view != 'side' else cx - 0.6, cy - 3.0)
        tip = (root[0] + sgn * (2.0 + 2.6 * (1 if flap else 0)) if view != 'side' else root[0] - 1.8 - 2.0 * (1 if flap else 0), root[1] + 6.0 + fa * 5.0)
        limb(c, [root, tip], [2.0, 1.2], bd, shade='flat', lit=0.4)
    return finish(c)


def peng_frames(f, k=1.0):
    p = lambda **kw: peng(f, k, **kw)
    return [p(), p(flap=1), p(tilt=-1, step=0), p(tilt=0, step=1), p(tilt=1, step=1), p(tilt=0, step=0),
            p(lean=-1.0, flap=1), p(lean=1.6, beak_open=True), p(lean=-1.2, squint=True, flap=1), p(lean=-1.6, flap=1), p(lean=1.0),
            p(view='front', tilt=-1, step=0), p(view='front', tilt=1, step=1), p(view='back', tilt=-1, step=0), p(view='back', tilt=1, step=1)]


# ================================================================== MAGMA SLIME
def slime(f, k=1.0, sq=0.0, dy=0, eyes=True, squint=False, burst=False, front=False, back=False):
    """sq: squash (+, wide and low) or stretch (-, tall and narrow). The crust plates stay on top; the cracks between glow. front: the face
    in the middle, a small mouth, the plates even on both sides; back: no face, the plates seen from behind, one more low on its back."""
    S = 32; G = 29; c = SC(S, k, 3); bd = c.mat(f['body'], 3, f.get('first')); cr = c.mat(f['crust'], 2, f.get('crust_first'))
    gl = c.mat(f['glow'], 3, f.get('glow_first')); bl = c.mat(f['belly'], 2, f.get('belly_first'))
    rx = 7.4 + sq * 2.0; ry = 6.2 - sq * 1.8; cx, cy = 16.0, G - ry + 1.0 + dy          # 0.92.0 (cr4): its last row is S-3, its outline on S-2
    dome = c.ellipse(cx, cy, rx, ry) & c.rect(0, 0, S, G + 1)
    c.sphere(dome, bd, cx - 2.5, cy - 2.5, rx + 2, ry + 2)
    c.sphere(c.ellipse(cx, G - 0.8, rx - 1.0, 1.6) & dome, bl, cx, G - 2, rx, 2, amb=0.3)
    # the crust: three plates over the crown, glowing cracks between
    plates = [(-3.4, -3.2, 3.0, 2.2), (1.4, -4.0, 3.2, 2.2), (4.6, -1.2, 2.2, 1.8), (-5.4, -0.6, 2.0, 1.6)]
    if front: plates = [(-3.6, -3.0, 2.8, 2.2), (3.6, -3.0, 2.8, 2.2), (0.0, -4.6, 2.4, 1.6), (-6.0, 0.2, 1.6, 1.4), (6.0, 0.2, 1.6, 1.4)]
    if back: plates = [(-dx_, dy_, w_, h_) for (dx_, dy_, w_, h_) in plates] + [(0.4, 1.6, 3.2, 1.6)]
    for (dx_, dy_, w_, h_) in plates:
        pm = c.ellipse(cx + dx_ * (1 + sq * 0.25), cy + dy_ * (1 - sq * 0.25), w_, h_) & dome
        c.sphere(pm, cr, cx + dx_ - 1, cy + dy_ - 1, w_ + 1, h_ + 1, amb=0.3)
    c.thin_line([(cx - 1.0, cy - ry + 1.4), (cx - 0.6, cy - 2.0)], PAL.col(f['glow'], 3))
    if f.get('spikes'):
        sp = c.mat(f['spikes'], 3, f.get('spikes_first'))
        c.face(c.poly([(cx - 1.4, cy - ry + 1.0), (cx - 0.2, cy - ry - 2.8 + sq), (cx + 1.0, cy - ry + 1.0)]), sp, (-0.5, -0.6, 0.6), amb=0.5)
    drip = c.ellipse(cx + 0.2, cy - ry + 0.4, 1.2, 1.6); c.fill(drip & ~dome | (drip & dome), gl, 0.8)
    if burst:                                                                    # the cracks blaze (what it throws is drawn by the game's effects)
        for (dx_, dy_) in ((-3.0, -1.4), (2.6, -2.0)): c.thin_line([(cx + dx_, cy + dy_ - 1.0), (cx + dx_ + 0.6, cy + dy_ + 1.4)], PAL.col(f['glow'], 4))
    if eyes and not back:
        ey = cy + 0.6 - sq * 0.4; ex = (cx + 1.6, cx + 4.4) if not front else (cx - 1.6, cx + 1.6)
        if front: c.thin_line([(cx - 0.6, ey + 2.4), (cx + 0.6, ey + 2.4)], PAL.col(f['body'], 0))      # a small mouth under the eyes
        for e in ex:
            if squint: c.put(e - 0.5, ey, PAL.col(*f['eye'])); c.put(e + 0.5, ey, PAL.col(*f['eye']))
            else: c.put(e, ey - 0.5, PAL.col(*f['eye'])); c.put(e, ey + 0.5, PAL.col(*f['eye']))
    return finish(c)


def slime_frames(f, k=1.0):
    s_ = lambda **kw: slime(f, k, **kw)
    return [s_(), s_(sq=0.25), s_(sq=0.5), s_(sq=-0.3, dy=-1), s_(sq=-0.15, dy=-1), s_(sq=0.35),      # 0.92.0 (cr4): a low hop: 19 px tall, 3x on the card field
            s_(sq=0.7), s_(sq=-0.55, dy=-3, burst=True), s_(sq=0.3, squint=True), s_(sq=0.9), s_(sq=0.2, burst=True),
            s_(front=True), s_(front=True, sq=0.3), s_(back=True), s_(back=True, sq=0.3)]


# ================================================================== CINDER IMP
def imp(f, k=1.0, step=0, walk=0, arm=0.0, lean=0.0, wing=0, flick=False, squint=False, view='side', dy=0):
    """A side-on imp: legs bent (walk: 0 standing, 1/2 the two strides), the near arm raised back to throw (arm 1) or flung forward
    (flick); its small bat wings lift (wing 1)."""
    S = 32; G = 29; layers = []; cx = 15.0 + lean; hip = 23.5 + dy
    c0 = SC(S, k, 2); bd0 = c0.mat(f['body'], 3, f.get('first')); wm0 = c0.mat(f['wing'], 2, f.get('wing_first'))
    wy = -2.0 if wing else 0.0
    for sgn in ((-1,) if view == 'side' else (-1, 1)):                            # the wings on its back
        root = (cx - 1.0 if view == 'side' else cx + sgn * 2.0, 16.5 + dy)
        tipx = root[0] + (-6.0 if view == 'side' else sgn * 6.5)
        c0.face(c0.poly([root, (tipx, 12.5 + dy + wy), (tipx + (1.6 if view == 'side' else -sgn * 1.2), 16.5 + dy + wy * 0.5), (root[0] - (2.0 if view == 'side' else sgn * 2.4) * 0.6, 19.0 + dy)]), wm0, (-0.3, -0.5, 0.8), amb=0.35)
    if view == 'side':
        tp_ = bez((cx - 2.0, hip), (cx - 7.0, hip + 2.0), (cx - 9.0, hip - 4.0 + (1 if walk == 1 else 0)), 9)
        c0.thin_line(tp_, PAL.col(f['body'], 1))
        e = tp_[-1]; fl = c0.mat(f['flame'], 4, f.get('flame_first', 1)); fm = flame_mask(c0, (e[0], e[1] + 0.6), 3.4, 2.2, -0.6)
        c0.sphere(fm, fl, e[0], e[1] - 1.4, 2, 3, amb=0.55)
        legs_dx = {0: (1.2, -1.2), 1: (2.6, -2.2), 2: (-2.0, 2.4)}[walk]
        limb(c0, [(cx - 0.6, hip), (cx - 0.6 + legs_dx[1] * 0.4 - 0.8, hip + 2.6), (cx - 0.6 + legs_dx[1], G - 0.4)], [1.8, 1.4, 1.4], bd0, far=True)
    layers.append(flat(c0))
    c = SC(S, k, 3); bd = c.mat(f['body'], 3, f.get('first')); bl = c.mat(f['belly'], 2, f.get('belly_first')); hn = c.mat(f['horn'], 2, f.get('horn_first'))
    if view == 'side':
        legs_dx = {0: (1.2, -1.2), 1: (2.6, -2.2), 2: (-2.0, 2.4)}[walk]
        lm = limb(c, [(cx + 0.6, hip), (cx + 0.6 + legs_dx[0] * 0.4 + 1.0, hip + 2.6), (cx + 0.6 + legs_dx[0], G - 0.4)], [2.0, 1.6, 1.6], bd)
        c.fill(c.ellipse(cx + 1.4 + legs_dx[0], G + 0.2, 1.6, 0.8), bd, 0.4)
        body = c.ellipse(cx, 19.5 + dy, 4.2, 4.8); c.sphere(body, bd, cx - 1.5, 17.5 + dy, 5, 5.5)
        c.sphere(c.ellipse(cx + 1.4, 21.0 + dy, 2.6, 3.0) & body, bl, cx + 1, 20 + dy, 3, 3, amb=0.5)
        hx, hy = cx + 2.2 + lean * 0.4, 12.0 + dy
        c.sphere(c.ellipse(hx, hy, 3.8, 3.6), bd, hx - 1.5, hy - 1.5, 4.4, 4.2)
        c.face(c.poly([(hx + 2.6, hy - 0.4), (hx + 5.6, hy + 0.8), (hx + 2.6, hy + 1.8)]), bd, (0.2, -0.4, 0.9), amb=0.45)       # the long nose
        c.face(c.poly([(hx - 3.0, hy - 0.8), (hx - 6.0, hy - 2.6), (hx - 2.4, hy + 1.0)]), bd, (-0.3, -0.6, 0.7), amb=0.35)       # the pointed ear
        for (dx_, ln) in ((-1.4, 3.4), (0.8, 3.0)): c.face(c.poly([(hx + dx_ - 1.0, hy - 2.8), (hx + dx_ - 1.6, hy - 2.8 - ln), (hx + dx_ + 0.8, hy - 3.0)]), hn, (-0.5, -0.5, 0.7), amb=0.5)
        if squint: c.put(hx + 1, hy - 0.6, PAL.col('ink', 1)); c.put(hx + 2, hy - 0.6, PAL.col('ink', 1))
        else: c.put(hx + 1.4, hy - 0.8, PAL.col(*f['eye'])); c.put(hx + 1.4, hy + 0.2, PAL.col(*f['eye']))
        # the near arm
        if flick: a_pts = [(cx + 1.0, 16.5 + dy), (cx + 4.0, 15.5 + dy), (cx + 7.0, 13.5 + dy)]
        elif arm > 0: a_pts = [(cx + 0.4, 16.5 + dy), (cx - 2.0, 13.5 + dy), (cx - 1.0, 10.5 + dy)]
        else: a_pts = [(cx + 0.6, 16.5 + dy), (cx + 1.4, 19.5 + dy), (cx + 2.6, 21.5 + dy)]
        limb(c, a_pts, [1.8, 1.5, 1.3], bd, shade='flat', lit=0.55)
        for t_ in (-0.7, 0.7): c.put(a_pts[-1][0] + 1, a_pts[-1][1] + t_, PAL.col(f['claw'], 3))
        if flick or arm > 0:
            fl = c.mat(f['flame'], 4, f.get('flame_first', 1)); e = a_pts[-1]
            fm = c.ellipse(e[0] + (1.4 if flick else 0.4), e[1] - (0.2 if flick else 1.6), 1.6, 1.6); c.sphere(fm, fl, e[0], e[1] - 1, 2, 2, amb=0.7)
    else:
        for sgn in (-1, 1):
            up = 1 if ((sgn > 0) == bool(step)) else 0
            limb(c, [(cx + sgn * 1.6, hip), (cx + sgn * 1.9, G - 0.4 - up)], [1.8, 1.6], bd)
            c.fill(c.ellipse(cx + sgn * 2.0, G + 0.2 - up, 1.6, 0.8), bd, 0.4)
        body = c.ellipse(cx, 19.5 + dy, 4.4, 4.8); c.sphere(body, bd, cx - 1.5, 17.5 + dy, 5, 5.5)
        if view == 'front': c.sphere(c.ellipse(cx, 21.0 + dy, 2.8, 3.0) & body, bl, cx, 20 + dy, 3, 3, amb=0.5)
        for sgn in (-1, 1): limb(c, [(cx + sgn * 3.6, 16.5 + dy), (cx + sgn * 4.6, 20.0 + dy), (cx + sgn * 4.4, 22.0 + dy)], [1.6, 1.4, 1.3], bd, shade='flat', lit=0.45)
        hx, hy = cx, 12.0 + dy
        for sgn in (-1, 1): c.face(c.poly([(hx + sgn * 2.8, hy - 0.6), (hx + sgn * 6.0, hy - 2.4), (hx + sgn * 2.6, hy + 1.0)]), bd, (sgn * 0.4, -0.6, 0.7), amb=0.35)
        c.sphere(c.ellipse(hx, hy, 3.8, 3.6), bd, hx - 1.5, hy - 1.5, 4.4, 4.2)
        for sgn in (-1, 1): c.face(c.poly([(hx + sgn * 1.6 - 1.0, hy - 2.8), (hx + sgn * 2.4, hy - 6.2), (hx + sgn * 1.6 + 1.0, hy - 2.8)]), hn, (-0.5, -0.5, 0.7), amb=0.5)
        if view == 'front':
            c.fill(c.poly([(hx - 0.8, hy + 0.2), (hx + 0.8, hy + 0.2), (hx, hy + 2.6)]), bd, 0.6)
            for sgn in (-1, 1): c.put(hx + sgn * 1.6 - (1 if sgn < 0 else 0), hy - 0.8, PAL.col(*f['eye']))
        else:
            tp_ = bez((cx, hip), (cx + 2.0 * (1 if step else -1), hip + 2.0), (cx + 3.0 * (1 if step else -1), hip - 3.0), 7); c.thin_line(tp_, PAL.col(f['body'], 1))
            fl = c.mat(f['flame'], 4, f.get('flame_first', 1)); e = tp_[-1]; c.sphere(flame_mask(c, (e[0], e[1] + 0.6), 3.4, 2.2, 0.4), fl, e[0], e[1] - 1.4, 2, 3, amb=0.55)
    layers.append(flat(c))
    return compose(layers)


def imp_frames(f, k=1.0):
    i_ = lambda **kw: imp(f, k, **kw)
    return [i_(), i_(dy=1, wing=1), i_(walk=1), i_(walk=0, dy=-1, wing=1), i_(walk=2), i_(walk=0, dy=-1, wing=1),
            i_(arm=1.0, lean=-1.0, wing=1), i_(flick=True, lean=1.4), i_(lean=-1.2, squint=True, wing=1), i_(arm=1.0, lean=-1.6, dy=1, wing=1), i_(flick=True, lean=0.6),
            i_(view='front', step=0), i_(view='front', step=1, dy=-1), i_(view='back', step=0), i_(view='back', step=1, dy=-1)]


# ------------------------------------------------------------------ forms
SEAL_FORMS = [
    {'name': 'common', 'body': 'slate', 'first': 2, 'belly': 'silver', 'belly_first': 2, 'muzzle': 'stone', 'muzzle_first': 3, 'tusk': 'fur_cream', 'tusk_first': 2, 'eye': ('ink', 0)},
    {'name': 'Wildmark', 'body': 'iron', 'first': 2, 'belly': 'silver', 'belly_first': 2, 'muzzle': 'stone', 'muzzle_first': 3, 'tusk': 'fur_cream', 'tusk_first': 2, 'saddle': 'slate', 'eye': ('ink', 0)},
    {'name': 'Pale', 'body': 'snow', 'first': 4, 'belly': 'salt', 'belly_first': 3, 'muzzle': 'cloth_pink', 'muzzle_first': 3, 'tusk': 'marble', 'tusk_first': 2, 'eye': ('petal_red', 1)},
    {'name': 'Storm', 'body': 'cloth_navy', 'first': 2, 'belly': 'cloth_blue', 'belly_first': 3, 'muzzle': 'cloth_blue', 'muzzle_first': 2, 'tusk': 'petal_yellow', 'tusk_first': 3, 'fins': 'petal_yellow', 'fins_first': 2, 'eye': ('petal_yellow', 3)},
    {'name': 'Gilded', 'body': 'gold', 'first': 2, 'belly': 'petal_yellow', 'belly_first': 3, 'muzzle': 'brass', 'muzzle_first': 3, 'tusk': 'petal_white', 'tusk_first': 2, 'eye': ('ink', 0)},
]
PENG_FORMS = [
    {'name': 'common', 'body': 'slate', 'first': 1, 'belly': 'salt', 'belly_first': 3, 'acc': 'cloth_orange', 'acc_first': 2, 'eye': ('salt', 4)},
    {'name': 'Wildmark', 'body': 'cloth_navy', 'first': 1, 'belly': 'snow', 'belly_first': 5, 'acc': 'cloth_orange', 'acc_first': 2, 'eye': ('salt', 4)},
    {'name': 'Pale', 'body': 'snow', 'first': 3, 'belly': 'salt', 'belly_first': 3, 'acc': 'cloth_pink', 'acc_first': 2, 'eye': ('petal_red', 1)},
    {'name': 'Ember', 'body': 'rust', 'first': 1, 'belly': 'cloth_orange', 'belly_first': 3, 'acc': 'fire', 'acc_first': 3, 'eye': ('petal_yellow', 4)},
    {'name': 'Gilded', 'body': 'gold', 'first': 2, 'belly': 'petal_yellow', 'belly_first': 3, 'acc': 'petal_white', 'acc_first': 2, 'eye': ('ink', 0), 'horns': 'marble'},
]
SLIME_FORMS = [
    {'name': 'common', 'body': 'cloth_orange', 'first': 2, 'belly': 'ember', 'belly_first': 1, 'crust': 'rust', 'crust_first': 1, 'glow': 'fire', 'glow_first': 2, 'spikes': 'magic_gold', 'spikes_first': 2, 'eye': ('ink', 1)},
    {'name': 'Wildmark', 'body': 'petal_yellow', 'first': 1, 'belly': 'brass', 'belly_first': 1, 'crust': 'brass', 'crust_first': 0, 'glow': 'leaf', 'glow_first': 3, 'spikes': 'leaf', 'spikes_first': 3, 'eye': ('ink', 1)},
    {'name': 'Dusk', 'body': 'obsidian', 'first': 2, 'belly': 'ink', 'belly_first': 1, 'crust': 'ink', 'crust_first': 1, 'glow': 'magic_blue', 'glow_first': 2, 'spikes': 'magic_blue', 'spikes_first': 2, 'eye': ('petal_yellow', 2)},
    {'name': 'Bloom', 'body': 'cloth_pink', 'first': 2, 'belly': 'berry', 'belly_first': 2, 'crust': 'leaf', 'crust_first': 2, 'glow': 'leaf', 'glow_first': 4, 'spikes': 'leaf', 'spikes_first': 3, 'eye': ('ink', 1)},
    {'name': 'Gilded', 'body': 'gold', 'first': 2, 'belly': 'brass', 'belly_first': 1, 'crust': 'brass', 'crust_first': 1, 'glow': 'petal_white', 'glow_first': 2, 'spikes': 'petal_white', 'spikes_first': 2, 'eye': ('ink', 1)},
]
IMP_FORMS = [
    {'name': 'common', 'body': 'cloth_red', 'first': 2, 'belly': 'cloth_orange', 'belly_first': 2, 'wing': 'berry', 'wing_first': 0, 'horn': 'fur_cream', 'horn_first': 2, 'flame': 'fire', 'claw': 'fur_cream', 'eye': ('petal_yellow', 4)},
    {'name': 'Wildmark', 'body': 'berry', 'first': 1, 'belly': 'cloth_red', 'belly_first': 3, 'wing': 'ink', 'wing_first': 1, 'horn': 'fur_cream', 'horn_first': 2, 'flame': 'fire', 'claw': 'fur_cream', 'eye': ('petal_yellow', 4)},
    {'name': 'Pale', 'body': 'cloth_white', 'first': 2, 'belly': 'salt', 'belly_first': 3, 'wing': 'cloth_pink', 'wing_first': 2, 'horn': 'marble', 'horn_first': 2, 'flame': 'light_warm', 'flame_first': 0, 'claw': 'marble', 'eye': ('petal_red', 1)},
    {'name': 'Storm', 'body': 'cloth_purple', 'first': 1, 'belly': 'petal_violet', 'belly_first': 2, 'wing': 'cloth_navy', 'wing_first': 1, 'horn': 'petal_yellow', 'horn_first': 2, 'flame': 'petal_yellow', 'flame_first': 1, 'claw': 'petal_yellow', 'eye': ('petal_yellow', 4)},
    {'name': 'Gilded', 'body': 'gold', 'first': 2, 'belly': 'petal_yellow', 'belly_first': 3, 'wing': 'brass', 'wing_first': 1, 'horn': 'petal_white', 'horn_first': 2, 'flame': 'fire', 'claw': 'petal_white', 'eye': ('ink', 0)},
]
SPECIES = {'tusk_seal': (SEAL_FORMS, seal_frames, 'tundra'), 'snowcap_penguin': (PENG_FORMS, peng_frames, 'tundra'),
           'magma_slime': (SLIME_FORMS, slime_frames, 'volcanic'), 'cinder_imp': (IMP_FORMS, imp_frames, 'volcanic')}


def rows(sid, k=1.0):
    forms, fn, _ = SPECIES[sid]; return [fn(f, k) for f in forms]


if __name__ == '__main__':
    import sys
    for sid in (sys.argv[1:] or SPECIES):
        rs = rows(sid); preview(sid, rs, SPECIES[sid][0], SPECIES[sid][2]); summary(sid, rs)
