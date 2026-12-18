# 0.92.0 (cr4): the High Reaches' lizards: the Ember Salamander and the Shard Lizard (32 px), and the Ember Drake (64 px).
# EMBER SALAMANDER: a long, low, soft-skinned newt the colour of hot coals, dark brown spots, a pale cream belly, a blunt round head with
#   small dark eyes, four short sprawling legs with splayed toes, and a thick tail whose tip burns.
# SHARD LIZARD: a lean violet lizard, a pointed head, a long whip tail, and a ridge of cyan crystal shards along its spine.
# EMBER DRAKE: a young dragon. Four strong legs (it walks on all fours), a long neck, a horned wedge of a head, a spiked ridge, a long
#   tail ending in a spade; and two bat wings that grow from the shoulders, above the front legs, folded along its sides when it walks
#   and thrown open when it strikes. Six limbs, all joined to the body.
# Frames: 0-1 idle, 2-5 walk (the body sways, legs in diagonal pairs), 6 wind-up, 7 strike (a snap or a burst of fire), 8 hurt,
# 9 deep wind-up, 10 follow-through, 11-12 toward you, 13-14 away. Side frames face right; feet on row S-3.
from art92_cr4_rig import *


def _sprawl_leg(c, mat, f, P, G, root, foot_dx, up, front, far):
    """A lizard's leg, side on: the upper limb goes out and down from the body to a bent elbow (or knee), the lower limb to a flat foot
    with two toes showing. Front: the elbow points back; hind: the knee points forward."""
    lw = P['leg_w']; dk = 0.18 if far else 0.0; foot = (root[0] + foot_dx, G - up)
    joint = (root[0] + (-1.4 if front else 1.6) + foot_dx * 0.3, root[1] + (G - root[1]) * 0.45 - up * 0.4)
    m = limb(c, [root, joint, (foot[0], foot[1] - 0.4)], [lw + 0.6, lw, lw - 0.2], mat, far=far)
    toes = c.poly([(foot[0] - 1.2, foot[1] - 0.6), (foot[0] + P['toe'], foot[1] - 0.2), (foot[0] + P['toe'], foot[1] + 0.9), (foot[0] - 1.4, foot[1] + 0.9)])
    c.fill(toes, mat, 0.42 - dk)
    return m | toes


def _drake_leg(c, mat, claw, f, P, G, hip, foot_dx, up, front, far):
    """The drake's legs stand under it like a big cat's: a thick upper leg, the elbow back (front) or the hock high (hind), and a broad
    clawed foot."""
    lw = P['leg_w']; dk = 0.18 if far else 0.0; foot = (hip[0] + foot_dx, G - up)
    if front: pts = [hip, (hip[0] - 1.0, hip[1] + P['depth'] * 0.45), (foot[0] - 0.2, G - 3.0 - up * 0.6), (foot[0], foot[1] - 0.6)]; ws = [lw + 2.2, lw + 0.8, lw + 0.1, lw]
    else: pts = [hip, (hip[0] + 2.0, hip[1] + P['depth'] * 0.40), (foot[0] - 2.4, G - P['hock'] - up * 0.6), (foot[0] - 0.3, foot[1] - 0.6)]; ws = [lw + 3.0, lw + 1.0, lw + 0.1, lw]
    m = limb(c, pts, ws, mat, far=far)
    fm = c.ellipse(foot[0] + 1.0, foot[1] + 0.1, lw * 0.5 + 1.2, 1.1); c.fill(fm, mat, 0.42 - dk)
    if not far: c.put(foot[0] + 2.2, foot[1] + 0.6, PAL.col(f['claw'], 3))
    return m | fm


def _tail_pts(base, L, sway, lift, n=12):
    """A tail behind the body: base is where it leaves the hips; it runs back, curving down then up as sway and lift say."""
    bx, by = base
    return bez((bx, by), (bx - L * 0.5, by + 1.6 - lift * 0.4 + sway), (bx - L, by + 0.6 - lift - sway * 0.6), n)


def lizard_side(f, P, k=1.0, body=(0, 0), head=(0, 0), legs=((2, -2), (-2, 2)), lift=(0, 0, 0, 0), sway=0.0, tail_lift=0.0,
                mouth=False, crouch=0, squint=False, stretch=0, flick=0):
    S = P['S']; G = S - 3; bx, by = body[0], body[1] + crouch
    L = P['len']; D = P['depth']; cx = P['cx'] + bx; cy = P['belly_y'] - D / 2.0 + by
    sh = (cx + L * 0.30 + stretch, cy + 0.2); hp = (cx - L * 0.32, cy + 0.2)
    (nf, nb), (ff, fb) = legs; lf = lift; layers = []
    c0 = SC(S, k, 2); bd0 = c0.mat(f['body'], 3, f.get('first'))
    _sprawl_leg(c0, bd0, f, P, G, (sh[0] - 1.2, sh[1] + 0.6), ff, lf[2], True, True); _sprawl_leg(c0, bd0, f, P, G, (hp[0] - 1.2, hp[1] + 0.6), fb, lf[3], False, True)
    layers.append(flat(c0))
    c = SC(S, k, 3); bd = c.mat(f['body'], 3, f.get('first')); bl = c.mat(f['belly'], 2, f.get('belly_first', ramp_len(f['belly']) - 3))
    tp_ = _tail_pts((hp[0] - P['haunch'] + 1.4, cy - 0.2), P['tail'], sway, tail_lift)
    tm = tube(c, tp_, D / 2.0 - 0.2, 0.7, bd)
    if P.get('flame_tail') and f.get('flame'):
        fl = c.mat(f['flame'], 4, f.get('flame_first', 1)); e = tp_[-1]
        fm = flame_mask(c, (e[0] + 0.6, e[1] + 1.0), P['flame'][0] + flick * 0.6, P['flame'][1], -1.4)
        c.sphere(fm, fl, e[0], e[1] - P['flame'][0] * 0.4, P['flame'][1], P['flame'][0], amb=0.55)
        c.fill(flame_mask(c, (e[0] + 0.7, e[1] + 0.8), P['flame'][0] * 0.5, P['flame'][1] * 0.45, -0.8) & fm, fl, 1.0)
    trunk = c.ellipse(cx, cy, L / 2.0 + stretch * 0.5, D / 2.0) | c.ellipse(hp[0] + 0.6, cy, P['haunch'], D / 2.0 + 0.2)
    c.sphere(trunk, bd, cx - 2, cy - 2, L / 2.0 + 2, D / 2.0 + 1.5)
    c.fill(c.ellipse(cx + 0.5, cy + D / 2.0 + 0.2, L / 2.0 - 1.0, 1.2) & trunk & ~c.ellipse(cx, cy - 0.6, L / 2.0 + 1, D / 2.0 - 0.4), bl, 0.55)      # the pale belly: a band along the underside
    body_m = (c.m == bd)
    if f.get('spots'):
        sp = c.mat(f['spots'], 1, f.get('spots_first'))
        for (sx_, sy_, r_) in P['spots']: c.fill(c.ellipse(cx + sx_, cy + sy_, r_ * 1.3, r_ * 0.9) & body_m, sp, 0.5)
    if f.get('stripes'):
        st = c.mat(f['stripes'], 1, f.get('stripes_first'))
        for i in range(4):
            x0 = cx - L * 0.36 + i * L * 0.22; c.fill(c.poly([(x0, cy - D / 2.0 - 0.5), (x0 + 1.3, cy - D / 2.0 - 0.5), (x0 + 0.9, cy + 0.5), (x0 - 0.4, cy + 0.5)]) & body_m, st, 0.5)
    _sprawl_leg(c, bd, f, P, G, sh, nf, lf[0], True, False); _sprawl_leg(c, bd, f, P, G, hp, nb, lf[1], False, False)
    # crest along the back: crystals, spikes, fins, moss
    for key in ('crystals', 'spikes', 'fins', 'moss'):
        if not f.get(key): continue
        mt = c.mat(f[key], 3, f.get(key + '_first'))
        for i, (t_, h_) in enumerate(P['crest']):
            x0 = cx + t_ * L; y0 = cy - D / 2.0 + 0.6
            if key == 'crystals': shard(c, mt, (x0, y0 + 0.6), (x0 - 0.5, y0 - h_), 2.0 if h_ < 3 else 2.4)
            elif key == 'spikes': c.face(c.poly([(x0 - 1.0, y0 + 0.4), (x0 - 0.2, y0 - h_ * 0.8), (x0 + 1.0, y0 + 0.4)]), mt, (-0.5, -0.7, 0.5), amb=0.4)
            elif key == 'fins': c.face(c.poly([(x0 - 1.6, y0 + 0.4), (x0 + 0.8, y0 - h_ * 0.8), (x0 + 1.4, y0 + 0.4)]), mt, (-0.4, -0.7, 0.5), amb=0.45)
            else: c.sphere(c.ellipse(x0, y0, 1.4, 1.0), mt, x0 - 0.6, y0 - 0.6, 1.8, 1.4, amb=0.3)
    # the head
    hd = (sh[0] + P['neck'] + head[0], cy - 0.6 + head[1]); hx, hy = hd; hw, hh = P['head']
    skull = c.ellipse(hx, hy, hw, hh); c.sphere(skull, bd, hx - 1, hy - 1, hw + 0.6, hh + 0.6)
    snout = c.poly([(hx, hy - hh + 0.2), (hx + hw + P['snout'], hy - 0.2), (hx + hw + P['snout'] - 0.4, hy + hh * 0.6), (hx, hy + hh)])
    c.face(snout, bd, (0.1, -0.6, 0.8), amb=0.38)
    jaw_y = hy + hh * (0.55 if not mouth else 1.4)
    c.face(c.poly([(hx - 0.6, hy + 0.4), (hx + hw + P['snout'] - 0.8, jaw_y - 0.2), (hx + hw + P['snout'] - 1.2, jaw_y + 0.8), (hx - 0.4, hy + hh)]), bl, (0, 0.4, 1), amb=0.45)
    if mouth:
        mo = c.mat(f.get('maw', 'berry'), 2, f.get('maw_first', 1))
        c.fill(c.poly([(hx + 0.4, hy + hh * 0.3), (hx + hw + P['snout'] - 0.4, hy + 0.1), (hx + hw + P['snout'] - 1.0, jaw_y)]), mo, 0.7)
    ex_, ey_ = hx + hw * 0.35, hy - hh * 0.35
    if squint: c.put(ex_ - 1, ey_ + 0.4, PAL.col('ink', 1)); c.put(ex_, ey_ + 0.4, PAL.col('ink', 1))
    else: c.put(ex_, ey_, PAL.col(*f['eye']))
    if f.get('horns'):
        hn = c.mat(f['horns'], 2); c.face(c.poly([(hx - 1.0, hy - hh + 0.6), (hx - 2.4, hy - hh - 1.8), (hx + 0.2, hy - hh + 0.2)]), hn, (-0.5, -0.5, 0.7), amb=0.5)
    layers.append(flat(c))
    return compose(layers)


def lizard_front(f, P, k=1.0, step=0, back=False):
    """Toward you: the flat head with its eyes on the sides, the shoulders and the two front legs splayed out at the elbows; the hind legs
    behind, a step darker. Away: the hips, the hind legs and the tail running up the middle toward you."""
    S = P['S']; G = S - 3; c = SC(S, k, 5 if back else 4); mid = S / 2.0
    bd = c.mat(f['body'], 3, f.get('first')); bl = c.mat(f['belly'], 2, f.get('belly_first', ramp_len(f['belly']) - 3))
    W2 = P['fw']; lw = P['leg_w']; yb = P['belly_y'] - P['depth'] * 0.5
    for kk, sgn in enumerate((-1, 1)):                                      # far pair, splayed
        up = 1 if kk != step % 2 else 0; root = (mid + sgn * (W2 - 1.5), yb + 0.5)
        limb(c, [root, (mid + sgn * (W2 + 2.2), yb + 1.4 - up), (mid + sgn * (W2 + 2.6), G - up)], [lw + 0.4, lw, lw], bd, far=True)
    if back:
        tp_ = bez((mid, yb), (mid + (1 if step else -1), yb + 3.0), (mid + (2 if step else -2), G - 0.4), 7); tube(c, tp_, P['depth'] / 2.0 - 0.6, 0.8, bd)
    c.sphere(c.ellipse(mid, yb, W2, P['depth'] / 2.0 + 0.4), bd, mid - 1.5, yb - 1.5, W2 + 2, P['depth'] / 2.0 + 2)
    for key in ('crystals', 'spikes', 'fins', 'moss'):
        if not f.get(key): continue
        mt = c.mat(f[key], 3, f.get(key + '_first'))
        for t_ in (-1, 0, 1):
            x0 = mid + t_ * 1.6; y0 = yb - P['depth'] / 2.0 + 0.2 - (0 if back else 0.5); h_ = 2.6 if t_ == 0 else 1.8
            if key == 'crystals': shard(c, mt, (x0, y0 + 0.6), (x0 + t_ * 0.5, y0 - h_), 1.9)
            elif key == 'moss': c.sphere(c.ellipse(x0, y0, 1.2, 0.9), mt, x0 - 0.5, y0 - 0.5, 1.6, 1.2, amb=0.3)
            else: c.face(c.poly([(x0 - 0.9, y0 + 0.6), (x0 + t_ * 0.3, y0 - h_), (x0 + 0.9, y0 + 0.6)]), mt, (-0.5, -0.7, 0.5), amb=0.4)
    for kk, sgn in enumerate((-1, 1)):
        up = 1 if kk == step % 2 else 0; root = (mid + sgn * (W2 - 1.0), yb + 0.8)
        limb(c, [root, (mid + sgn * (W2 + 1.4), yb + 1.6 - up), (mid + sgn * (W2 + 1.8), G - up)], [lw + 0.6, lw, lw], bd)
        c.fill(c.ellipse(mid + sgn * (W2 + 2.0), G - up + 0.2, P['toe'] * 0.6 + 0.6, 0.8), bd, 0.42)
    if not back:
        hy = yb + 0.4; hw = P['head'][1] + 1.4
        c.sphere(c.ellipse(mid, hy, hw, P['head'][1]), bd, mid - 1, hy - 1, hw + 1, P['head'][1] + 1)
        c.fill(c.ellipse(mid, hy + P['head'][1] * 0.55, hw - 0.8, 1.0), bl, 0.55)
        for sgn in (-1, 1): c.put(mid + sgn * (hw - 1.2) - (1 if sgn < 0 else 0) * 0, hy - 0.6, PAL.col(*f['eye']))
        if f.get('horns'):
            hn = c.mat(f['horns'], 2)
            for sgn in (-1, 1): c.face(c.poly([(mid + sgn * 1.6 - 0.7, hy - P['head'][1] + 0.6), (mid + sgn * 2.4, hy - P['head'][1] - 1.6), (mid + sgn * 1.6 + 0.7, hy - P['head'][1] + 0.6)]), hn, (-0.5, -0.5, 0.7), amb=0.5)
    else:
        if P.get('flame_tail') and f.get('flame'):
            fl = c.mat(f['flame'], 4, f.get('flame_first', 1)); e = tp_[-1]
            fm = flame_mask(c, (e[0], e[1] + 0.6), P['flame'][0] * 0.8, P['flame'][1], 0.8 if step else -0.8); c.sphere(fm, fl, e[0], e[1] - 2, P['flame'][1], P['flame'][0], amb=0.55)
    if not back and P.get('flame_tail') and f.get('flame'):
        fl = c.mat(f['flame'], 4, f.get('flame_first', 1)); tx = mid + (W2 + 3.4) * (1 if step else -1)
        fm = flame_mask(c, (tx, yb + 0.8), P['flame'][0] * 0.8, P['flame'][1], 0.0); c.sphere(fm, fl, tx, yb - 1, P['flame'][1], P['flame'][0], amb=0.55)
    return finish(c)


def lizard_frames(f, P, k=1.0):
    S_ = lambda **kw: lizard_side(f, P, k, **kw)
    return [
        S_(legs=((1, -1), (-1, 1)), sway=0.0),                                           # 0 idle
        S_(head=(0, 0.6), legs=((1, -1), (-1, 1)), sway=0.6, flick=1),                   # 1 idle: the head lowers, the tail curls
        S_(legs=((3, -3), (-2, 2)), sway=-0.8),                                          # 2 walk: near front and far back forward
        S_(body=(0, -0.5), legs=((0, 0), (0, 0)), lift=(0, 1, 1, 0), sway=0.0, flick=1), # 3 passing
        S_(legs=((-2, 2), (3, -3)), sway=0.8),                                           # 4 walk: the other pair
        S_(body=(0, -0.5), legs=((0, 0), (0, 0)), lift=(1, 0, 0, 1), sway=0.0, flick=1), # 5 passing
        S_(body=(0, 0.5), head=(-0.5, 0.5), legs=((2, 0), (1, 1)), sway=1.0, tail_lift=1.0),           # 6 wind-up: draws back, tail raised
        S_(body=(0.5, -0.5), head=(0.5, -0.5), legs=((3, -3), (2, -2)), mouth=True, stretch=0.5, sway=-0.6, flick=1),   # 7 strike: lunges, jaws open
        S_(body=(0, 0), head=(-1, -0.6), legs=((-1, 1), (1, 1)), sway=1.2, squint=True, tail_lift=0.6),           # 8 hurt
        S_(body=(0, 1), head=(-0.5, 1), legs=((3, 1), (2, 1)), sway=1.4, tail_lift=1.6),                          # 9 deep wind-up
        S_(body=(1, 0), head=(1, 0), legs=((2, -2), (1, -1)), sway=-0.3),                                        # 10 follow-through
        lizard_front(f, P, k, 0), lizard_front(f, P, k, 1), lizard_front(f, P, k, 0, back=True), lizard_front(f, P, k, 1, back=True),
    ]


# ------------------------------------------------------------------ the drake
def drake_wing(c, f, P, root, pose, far):
    """A bat wing from the shoulder. pose: 0 folded along the side, 1 half raised, 2 raised high (wind-up), 3 spread forward (strike).
    The arm runs from the shoulder to the wrist; the fingers fan from the wrist and the membrane spans them, scalloped at its edge."""
    arm = c.mat(f['wing_arm'], 3, f.get('wing_arm_first')); mem = c.mat(f['wing'], 3, f.get('wing_first'))
    rx, ry = root; W = P['wing']
    wrist = {0: (rx - W * 0.35, ry - W * 0.45), 1: (rx - W * 0.15, ry - W * 0.75), 2: (rx + W * 0.05, ry - W * 1.0), 3: (rx + W * 0.55, ry - W * 0.65)}[pose]
    tips = {0: [(rx - W * 1.05, ry - W * 0.2), (rx - W * 0.95, ry + W * 0.05), (rx - W * 0.7, ry + W * 0.18)],
            1: [(rx - W * 0.95, ry - W * 0.85), (rx - W * 1.05, ry - W * 0.35), (rx - W * 0.8, ry + W * 0.02)],
            2: [(rx - W * 0.55, ry - W * 1.45), (rx - W * 0.95, ry - W * 0.9), (rx - W * 0.9, ry - W * 0.35)],
            3: [(rx + W * 0.25, ry - W * 1.25), (rx - W * 0.35, ry - W * 1.05), (rx - W * 0.75, ry - W * 0.45)]}[pose]
    if far: wrist = (wrist[0] - 1.5, wrist[1] + 0.5); tips = [(x - 1.5, y + 0.5) for x, y in tips]
    edge = [wrist] + tips + [(rx - 1.0, ry + 1.2)]
    m = c.poly(edge); c.face(m, mem, (-0.3, -0.5, 0.8) if not far else (0.5, 0.2, 0.7), amb=0.30 - (0.12 if far else 0))
    if pose >= 2:                                              # open: notch the trailing edge between the fingers, and show the fingers
        for a, b in zip(tips, tips[1:] + [(rx - 1.0, ry + 1.2)]):
            mx, my = (a[0] + b[0]) / 2.0, (a[1] + b[1]) / 2.0; cxn, cyn = (wrist[0] + mx * 2) / 3.0, (wrist[1] + my * 2) / 3.0
            c.clear(c.ellipse(mx + (mx - cxn) * 0.30, my + (my - cyn) * 0.30, 1.8, 1.8) & m)
        for t in tips: c.thin_line([wrist, t], PAL.col(f['wing'], 0))
    limb(c, [root, ((root[0] + wrist[0]) / 2.0, (root[1] + wrist[1]) / 2.0 - 0.8), wrist], [2.2, 1.8, 1.4], arm, far=far, shade='flat', lit=0.55)
    c.put(wrist[0], wrist[1] - 1, PAL.col(f['claw'], 3))
    return m


def drake_side(f, P, k=1.0, body=(0, 0), head=(0, 0), legs=((2, -2), (-2, 2)), lift=(0, 0, 0, 0), sway=0.0, tail_lift=0.0, wing=0,
               mouth=False, crouch=0, squint=False, stretch=0, neck=0.0, fire=False):
    S = P['S']; G = S - 3; bx, by = body[0], body[1] + crouch
    L = P['len']; D = P['depth']; top = P['back']; cx = P['cx'] + bx; cy = top + D / 2.0 + by
    sh = (cx + L * 0.30 + stretch, cy - 0.4); hp = (cx - L * 0.30, cy - 0.4)
    (nf, nb), (ff, fb) = legs; lf = lift; layers = []
    # 1. the far wing and far legs
    c0 = SC(S, k, 2); bd0 = c0.mat(f['body'], 3, f.get('first'))
    drake_wing(c0, f, P, (sh[0] - 2.0, top + by + 1.4), wing, True)
    _drake_leg(c0, bd0, None, f, P, G, (sh[0] - 1.4, sh[1]), ff, lf[2], True, True); _drake_leg(c0, bd0, None, f, P, G, (hp[0] - 1.4, hp[1]), fb, lf[3], False, True)
    layers.append(flat(c0))
    # 2. the tail
    c1 = SC(S, k, 3); bd1 = c1.mat(f['body'], 3, f.get('first'))
    tp_ = bez((hp[0] - P['haunch'] + 2.0, cy - 1.0), (hp[0] - P['tail'] * 0.55, cy + 3.0 - tail_lift + sway), (hp[0] - P['tail'], cy - 2.0 - 2.4 * tail_lift - sway), 12)
    tube(c1, tp_, D * 0.38, 1.0, bd1)
    e = tp_[-1]; d0 = tp_[-3]; ux, uy = e[0] - d0[0], e[1] - d0[1]; n_ = max(0.01, math.hypot(ux, uy)); ux, uy = ux / n_, uy / n_
    sp = c1.mat(f['spikes'], 3, f.get('spikes_first'))
    c1.face(c1.poly([(e[0] - uy * 2.2, e[1] + ux * 2.2), (e[0] + ux * 3.6, e[1] + uy * 3.6), (e[0] + uy * 2.2, e[1] - ux * 2.2), (e[0] - ux * 0.6, e[1] - uy * 0.6)]), sp, (-0.5, -0.6, 0.6), amb=0.4)
    for t_ in (0.45, 0.75):                                                # spikes down the tail
        i_ = int(t_ * (len(tp_) - 1)); q = tp_[i_]; q2 = tp_[i_ + 1]
        rt = D * 0.38 + (1.0 - D * 0.38) * i_ / (len(tp_) - 1); rt2 = D * 0.38 + (1.0 - D * 0.38) * (i_ + 1) / (len(tp_) - 1)      # 0.92.0 (cr4): rooted in the tail where it is that thin (it floated over it, drawn bigger)
        c1.face(c1.poly([(q[0] - 1.0, q[1] - rt * 0.7), (q[0] + 0.2, q[1] - rt - 1.8), (q2[0] + 0.8, q2[1] - rt2 * 0.7)]), sp, (-0.5, -0.7, 0.5), amb=0.4)
    layers.append(flat(c1))
    # 3. body, belly plates, near legs, back spikes, neck and head
    c = SC(S, k, 4); bd = c.mat(f['body'], 3, f.get('first')); bl = c.mat(f['belly'], 3, f.get('belly_first'))
    trunk = c.ellipse(cx, cy, L / 2.0 + stretch * 0.5, D / 2.0) | c.ellipse(hp[0] + 0.8, cy - 0.3, P['haunch'], D / 2.0 + 0.3) | c.ellipse(sh[0] + 0.8, cy + 0.5, P['chest'][0], P['chest'][1])
    c.sphere(trunk, bd, cx - 2.5, cy - 3, L / 2.0 + 2, D / 2.0 + 2)
    bm = c.ellipse(cx + 1.0, cy + D / 2.0 - 1.2, L / 2.0 - 0.6, 1.8) & trunk
    c.sphere(bm, bl, cx, cy + D / 2.0 - 2, L / 2.0, 3, amb=0.45)
    if f.get('saddle'):
        sd = c.mat(f['saddle'], 2, f.get('saddle_first')); c.sphere(c.ellipse(cx - 0.5, top + 1.8 + by, L / 2.0 - 2.0, 2.2) & trunk, sd, cx - 2, top + by, L / 2.0, 3)
    _drake_leg(c, bd, None, f, P, G, sh, nf, lf[0], True, False); _drake_leg(c, bd, None, f, P, G, hp, nb, lf[1], False, False)
    for (t_, h_) in ((-0.32, 2.4), (-0.12, 3.0), (0.08, 3.0), (0.26, 2.4)):
        x0 = cx + t_ * L; c.face(c.poly([(x0 - 1.3, top + by + 1.2), (x0 - 0.4, top + by + 1.2 - h_), (x0 + 1.3, top + by + 1.2)]), c.mat(f['spikes'], 3, f.get('spikes_first')), (-0.5, -0.7, 0.5), amb=0.4)
    if f.get('moss'):
        ms = c.mat(f['moss'], 3, f.get('moss_first'))
        for t_ in (-0.2, 0.1): c.sphere(c.ellipse(cx + t_ * L, top + by + 1.0, 1.8, 1.2), ms, cx + t_ * L - 0.6, top + by, 2.4, 1.8, amb=0.3)
    ang = math.radians(P['neck_ang'] - 40 * neck); nl = P['neck_len']
    hd = (sh[0] + 0.5 + math.cos(ang) * nl + head[0], sh[1] - 2.4 - math.sin(ang) * nl + head[1])
    nw = P['neck_w']
    c.sphere(c.poly([(sh[0] - nw, top + by + 0.4), (hd[0] - 1.8, hd[1] - 1.6), (hd[0] + 1.2, hd[1] + 1.8), (sh[0] + nw + 1.0, cy + 2.0)]), bd, sh[0], top + by, 5, 5)
    c.sphere(c.poly([(sh[0] + 1.2, cy), (hd[0] - 0.2, hd[1] + 1.4), (hd[0] - 1.6, hd[1] + 2.8), (sh[0] + 2.4, cy + 3.2)]), bl, sh[0], cy, 4, 4, amb=0.45)
    layers.append(flat(c))
    # 4. the head, then the near wing over the body
    c2 = SC(S, k, 5); bdh = c2.mat(f['body'], 3, f.get('first')); blh = c2.mat(f['belly'], 3, f.get('belly_first'))
    hx, hy = hd; hw, hh = P['head']
    c2.sphere(c2.ellipse(hx, hy, hw, hh), bdh, hx - 1, hy - 1, hw + 0.8, hh + 0.8)
    snout = c2.poly([(hx, hy - hh + 0.4), (hx + hw + P['snout'], hy - 0.2), (hx + hw + P['snout'] - 0.2, hy + 0.9), (hx, hy + hh * 0.7)])
    c2.face(snout, bdh, (0.1, -0.6, 0.8), amb=0.38)
    jaw_y = hy + hh * (0.6 if not mouth else 1.6)
    c2.face(c2.poly([(hx - 1.0, hy + 0.6), (hx + hw + P['snout'] - 0.8, jaw_y - 0.4), (hx + hw + P['snout'] - 1.4, jaw_y + 0.8), (hx - 0.6, hy + hh + 0.4)]), blh, (0, 0.4, 1), amb=0.45)
    if mouth:
        mo = c2.mat(f.get('maw', 'fire'), 3, 2); c2.fill(c2.poly([(hx + 0.6, hy + 0.8), (hx + hw + P['snout'] - 0.4, hy + 0.6), (hx + hw + P['snout'] - 1.2, jaw_y)]), mo, 0.8)
        c2.put(hx + hw + P['snout'] - 1.0, hy + 1.2, PAL.col('salt', 4))
    if fire:                                                               # a breath of fire from the open jaws
        fl = c2.mat(f.get('flame', 'fire'), 4, 1); x0 = hx + hw + P['snout'] + 0.4; y0 = hy + 1.2
        fm = c2.poly([(x0 - 0.5, y0 - 1.0), (x0 + 4.5, y0 - 2.6), (x0 + 7.0, y0 - 0.6), (x0 + 4.5, y0 + 2.4), (x0 - 0.5, y0 + 1.0)]) & c2.rect(0, 0, S - 3, S)
        c2.sphere(fm, fl, x0 + 1, y0, 6, 3, amb=0.6); c2.fill(c2.ellipse(x0 + 1.6, y0, 2.0, 1.0) & fm, fl, 1.0)
    hn = c2.mat(f['horn'], 3, f.get('horn_first'))
    for dx_, a_ in ((-1.4, 0.0), (0.0, 1.0)):                               # two horns swept back from the brow
        tube(c2, bez((hx - 0.6 + dx_ * 0.4, hy - hh + 0.8), (hx - 2.4 + dx_, hy - hh - 0.8), (hx - 4.6 + dx_, hy - hh - 1.6 + a_ * 0.4), 6), 1.0, 0.4, hn, amb=0.3 + 0.1 * a_)
    ex_, ey_ = hx + hw * 0.3, hy - hh * 0.3
    if squint: c2.put(ex_ - 1, ey_ + 0.5, PAL.col('ink', 1)); c2.put(ex_, ey_ + 0.5, PAL.col('ink', 1))
    else: c2.put(ex_, ey_, PAL.col(*f['eye'])); c2.put(ex_ + 1, ey_, PAL.col(*f['eye']))
    c2.put(hx + hw + P['snout'] - 0.6, hy - 0.4, PAL.col('ink', 1))
    layers.append(flat(c2))
    c3 = SC(S, k, 6)
    drake_wing(c3, f, P, (sh[0] - 1.0, top + by + 1.8), wing, False)
    layers.append(flat(c3))
    return compose(layers)


def drake_front(f, P, k=1.0, step=0, back=False):
    """Toward you: the horned head on its neck, the chest plates, the wings half raised behind the shoulders, the front legs apart.
    Away: the folded wings on its back, the hips, hind legs and the spaded tail."""
    S = P['S']; G = S - 3; mid = S / 2.0; W2 = P['fw']; lw = P['leg_w']; cyf = P['fbody_y']; layers = []
    c0 = SC(S, k, 2); mem = c0.mat(f['wing'], 3, f.get('wing_first')); arm = c0.mat(f['wing_arm'], 3, f.get('wing_arm_first'))
    for sgn in (-1, 1):                                                    # the wings behind the shoulders
        root = (mid + sgn * (W2 - 2.0), cyf - P['fbody_h'] + 2.0); wr = (mid + sgn * (W2 + 7.0), cyf - P['fbody_h'] - 6.0 + step)
        tip_out = (mid + sgn * (W2 + 10.5), cyf - 1.0 + step); tip_low = (mid + sgn * (W2 + 4.0), cyf + 2.0)
        m = c0.poly([root, wr, tip_out, tip_low]); c0.face(m, mem, (sgn * 0.6, -0.3, 0.7), amb=0.3)
        c0.clear(c0.ellipse((tip_out[0] + tip_low[0]) / 2.0, (tip_out[1] + tip_low[1]) / 2.0 + 0.4, 1.6, 1.6) & m)
        c0.thin_line([wr, tip_out], PAL.col(f['wing_arm'], f.get('wing_arm_first') or 1)); c0.thin_line([wr, tip_low], PAL.col(f['wing_arm'], f.get('wing_arm_first') or 1))
        limb(c0, [root, wr], [2.0, 1.4], arm)
    layers.append(flat(c0))
    c = SC(S, k, 3); bd = c.mat(f['body'], 3, f.get('first')); bl = c.mat(f['belly'], 3, f.get('belly_first'))
    for kk, lx in enumerate((mid - W2 + 1.2, mid + W2 - 1.2)):
        up = 1 if kk != step % 2 else 0; limb(c, [(lx, cyf + 2), (lx, G - up)], [lw + 1.0, lw + 0.4], bd, far=True)
    c.sphere(c.ellipse(mid, cyf, W2 + 0.4, P['fbody_h']), bd, mid - 2, cyf - 3, W2 + 2, P['fbody_h'] + 2)
    if not back:
        c.sphere(c.ellipse(mid, cyf + 0.6, W2 - 2.6, P['fbody_h'] - 1.6), bl, mid - 1, cyf - 1, W2, P['fbody_h'], amb=0.45)
        for yy in (cyf - 2, cyf + 1, cyf + 4): c.thin_line([(mid - W2 + 3.2, yy), (mid + W2 - 3.2, yy)], PAL.col(f['belly'], max(1, (f.get('belly_first') or 2) - 1)))
    else:
        sp = c.mat(f['spikes'], 3, f.get('spikes_first'))
        for yy in (cyf - P['fbody_h'] + 1.5, cyf - 1.5, cyf + 2.0): c.face(c.poly([(mid - 1.2, yy + 1.0), (mid, yy - 2.0), (mid + 1.2, yy + 1.0)]), sp, (-0.5, -0.7, 0.5), amb=0.4)
    for kk, lx in enumerate((mid - W2 + 3.0, mid + W2 - 3.0)):
        up = 1 if kk == step % 2 else 0; limb(c, [(lx, cyf + 2), (lx, G - up)], [lw + 1.4, lw + 0.6], bd)
        c.fill(c.ellipse(lx, G - up + 0.2, lw * 0.5 + 1.2, 1.0), bd, 0.42)
        for t_ in (-1, 1): c.put(lx + t_, G - up + 1, PAL.col(f['claw'], 3))
    if back:
        sw = 1 if step else -1; tp_ = bez((mid, cyf + 2), (mid + sw * 2, cyf + 6), (mid + sw * 4, G - 0.5), 8); tube(c, tp_, 2.2, 0.9, bd)
    layers.append(flat(c))
    c2 = SC(S, k, 4); bdh = c2.mat(f['body'], 3, f.get('first')); blh = c2.mat(f['belly'], 3, f.get('belly_first')); hn = c2.mat(f['horn'], 3, f.get('horn_first'))
    hy = P['fhead_y']; hw, hh = P['fhead']
    c2.sphere(c2.poly([(mid - 2.6, cyf - P['fbody_h'] + 2), (mid + 2.6, cyf - P['fbody_h'] + 2), (mid + 2.0, hy + 1), (mid - 2.0, hy + 1)]), bdh, mid - 1, hy, 3, 6)
    for sgn in (-1, 1): tube(c2, bez((mid + sgn * 1.6, hy - hh + 0.6), (mid + sgn * 3.4, hy - hh - 1.4), (mid + sgn * 4.6, hy - hh - 3.4), 6), 1.0, 0.4, hn, amb=0.35)
    c2.sphere(c2.ellipse(mid, hy, hw, hh), bdh, mid - 1, hy - 1, hw + 1, hh + 1)
    if not back:
        c2.face(c2.poly([(mid - hw * 0.7, hy + 0.6), (mid + hw * 0.7, hy + 0.6), (mid + hw * 0.5, hy + hh + 1.4), (mid - hw * 0.5, hy + hh + 1.4)]), blh, (0, 0.3, 1), amb=0.45)
        for sgn in (-1, 1): c2.put(mid + sgn * (hw - 1.2) - (1 if sgn < 0 else 0), hy - 0.6, PAL.col(*f['eye']))
        c2.put(mid - 1, hy + hh, PAL.col('ink', 1)); c2.put(mid, hy + hh, PAL.col('ink', 1))
    layers.append(flat(c2))
    return compose(layers if not back else [layers[1], layers[2], layers[0]])


def drake_frames(f, P, k=1.0):
    S_ = lambda **kw: drake_side(f, P, k, **kw)
    return [
        S_(legs=((1, -1), (-1, 1)), wing=0),                                                       # 0 idle, wings folded
        S_(head=(0, 1), legs=((1, -1), (-1, 1)), wing=1, sway=0.6),                                 # 1 idle: the wings lift a little
        S_(legs=((4, -4), (-3, 3)), wing=0, sway=-0.8),                                             # 2 walk
        S_(body=(0, -1), legs=((1, 0), (0, -1)), lift=(0, 2, 2, 0), wing=0, sway=0.0),               # 3 passing
        S_(legs=((-3, 4), (4, -4)), wing=0, sway=0.8),                                              # 4 walk
        S_(body=(0, -1), legs=((0, -1), (1, 0)), lift=(2, 0, 0, 2), wing=0, sway=0.0),               # 5 passing
        S_(body=(-1, 0), head=(-1, -2), legs=((2, 1), (1, 2)), wing=2, neck=-0.4, tail_lift=0.6),   # 6 wind-up: rears, wings high, draws breath
        S_(body=(2, 0), head=(1, 1), legs=((4, -3), (3, -3)), wing=3, neck=0.5, mouth=True, fire=True, stretch=1),   # 7 strike: wings thrown forward, fire
        S_(body=(-1, 0), head=(-1, -1), legs=((-1, 2), (1, 1)), wing=1, squint=True, tail_lift=0.8, sway=1.0),       # 8 hurt
        S_(body=(-1, 1), head=(0, 0), legs=((3, 2), (2, 2)), wing=2, neck=-0.2, crouch=1, tail_lift=1.2),           # 9 deep wind-up: low, wings up
        S_(body=(1, 0), head=(1, 1), legs=((3, -2), (2, -2)), wing=1, neck=0.3, mouth=True),                         # 10 follow-through
        drake_front(f, P, k, 0), drake_front(f, P, k, 1), drake_front(f, P, k, 0, back=True), drake_front(f, P, k, 1, back=True),
    ]


# ------------------------------------------------------------------ the species
SALA = dict(S=32, len=11.0, depth=4.6, cx=16.5, belly_y=27.0, haunch=2.8, leg_w=1.5, toe=1.6, tail=7.5, neck=2.8, head=(2.9, 2.4), snout=1.3,
            flame_tail=True, flame=(4.6, 3.0), fw=4.2, crest=((-0.30, 2.2), (-0.10, 2.8), (0.10, 2.2)),
            spots=((-3.6, -1.0, 0.9), (0.0, -1.2, 0.9), (3.2, -0.8, 0.8)))
SHARD = dict(S=32, len=12.0, depth=4.0, cx=16.5, belly_y=27.0, haunch=2.6, leg_w=1.4, toe=1.6, tail=8.0, neck=3.2, head=(2.5, 1.9), snout=2.2,
             fw=3.8, crest=((-0.36, 2.0), (-0.16, 3.2), (0.04, 3.6), (0.22, 2.4)))
DRAKE = dict(S=64, len=22, depth=12, back=39, cx=32, haunch=5.6, chest=(5.6, 6.2), leg_w=3.4, hock=4.5, tail=19, neck_ang=46, neck_len=9.5, neck_w=3.8,
             head=(3.6, 3.0), snout=4.6, wing=15, fw=9.0, fbody_y=46, fbody_h=8.5, fhead_y=31, fhead=(4.0, 3.4))

SALA_FORMS = [
    {'name': 'common', 'body': 'cloth_orange', 'first': 2, 'belly': 'fur_cream', 'belly_first': 2, 'spots': 'leather', 'spots_first': 1, 'flame': 'fire', 'eye': ('ink', 0), 'maw': 'fire', 'maw_first': 1},
    {'name': 'Wildmark', 'body': 'petal_yellow', 'first': 1, 'belly': 'cloth_yellow', 'belly_first': 3, 'stripes': 'brass', 'stripes_first': 1, 'flame': 'fire', 'eye': ('ink', 0), 'maw': 'fire', 'maw_first': 1},
    {'name': 'Dusk', 'body': 'obsidian', 'first': 2, 'belly': 'ui_slate', 'belly_first': 2, 'spots': 'magic_teal', 'spots_first': 1, 'flame': 'magic_teal', 'flame_first': 1, 'eye': ('petal_yellow', 2), 'maw': 'magic_teal', 'maw_first': 1},
    {'name': 'Storm', 'body': 'adamant', 'first': 2, 'belly': 'cloth_blue', 'belly_first': 3, 'spots': 'cloth_navy', 'spots_first': 1, 'fins': 'petal_yellow', 'fins_first': 2, 'flame': 'petal_yellow', 'flame_first': 1, 'eye': ('petal_yellow', 3)},
    {'name': 'Gilded', 'body': 'gold', 'first': 2, 'belly': 'petal_yellow', 'belly_first': 3, 'spots': 'brass', 'spots_first': 1, 'flame': 'fire', 'eye': ('ink', 0), 'horns': 'marble'},
]
SHARD_FORMS = [
    {'name': 'common', 'body': 'crystal_violet', 'first': 1, 'belly': 'petal_violet', 'belly_first': 3, 'crystals': 'crystal_blue', 'crystals_first': 2, 'eye': ('petal_yellow', 3), 'maw': 'berry'},
    {'name': 'Wildmark', 'body': 'cloth_navy', 'first': 2, 'belly': 'cloth_blue', 'belly_first': 3, 'stripes': 'ink', 'stripes_first': 2, 'crystals': 'mithril', 'crystals_first': 2, 'eye': ('petal_yellow', 3), 'maw': 'berry'},
    {'name': 'Pale', 'body': 'petal_white', 'first': 2, 'belly': 'salt', 'belly_first': 3, 'crystals': 'mithril', 'crystals_first': 3, 'eye': ('petal_red', 1), 'maw': 'cloth_pink'},
    {'name': 'Ember', 'body': 'berry', 'first': 1, 'belly': 'cloth_orange', 'belly_first': 2, 'crystals': 'fire', 'crystals_first': 2, 'eye': ('petal_yellow', 3), 'maw': 'fire'},
    {'name': 'Gilded', 'body': 'gold', 'first': 2, 'belly': 'petal_yellow', 'belly_first': 3, 'crystals': 'petal_white', 'crystals_first': 2, 'eye': ('ink', 0), 'horns': 'marble'},
]
DRAKE_FORMS = [
    {'name': 'common', 'body': 'cloth_red', 'first': 1, 'belly': 'cloth_orange', 'belly_first': 2, 'wing': 'berry', 'wing_first': 0, 'wing_arm': 'cloth_red', 'wing_arm_first': 1,
     'spikes': 'fur_cream', 'spikes_first': 1, 'horn': 'fur_cream', 'horn_first': 1, 'claw': 'fur_cream', 'eye': ('petal_yellow', 3), 'maw': 'fire', 'flame': 'fire'},
    {'name': 'Wildmark', 'body': 'rust', 'first': 1, 'belly': 'cloth_yellow', 'belly_first': 2, 'wing': 'leather', 'wing_first': 0, 'wing_arm': 'rust', 'wing_arm_first': 0, 'saddle': 'wood_dark', 'saddle_first': 1,
     'spikes': 'fur_cream', 'spikes_first': 1, 'horn': 'fur_cream', 'horn_first': 1, 'claw': 'fur_cream', 'eye': ('petal_yellow', 3), 'maw': 'fire', 'flame': 'fire'},
    {'name': 'Dusk', 'body': 'obsidian', 'first': 1, 'belly': 'ui_slate', 'belly_first': 2, 'wing': 'magic_teal', 'wing_first': 0, 'wing_arm': 'obsidian', 'wing_arm_first': 1,
     'spikes': 'magic_teal', 'spikes_first': 1, 'horn': 'magic_teal', 'horn_first': 2, 'claw': 'magic_teal', 'eye': ('petal_yellow', 2), 'maw': 'magic_teal', 'flame': 'magic_teal'},
    {'name': 'Bloom', 'body': 'cloth_pink', 'first': 1, 'belly': 'fur_cream', 'belly_first': 2, 'wing': 'leaf', 'wing_first': 1, 'wing_arm': 'cloth_pink', 'wing_arm_first': 0, 'moss': 'leaf', 'moss_first': 2,
     'spikes': 'leaf', 'spikes_first': 2, 'horn': 'fur_cream', 'horn_first': 2, 'claw': 'fur_cream', 'eye': ('ink', 0), 'maw': 'cloth_pink', 'flame': 'fire'},
    {'name': 'Gilded', 'body': 'gold', 'first': 2, 'belly': 'petal_yellow', 'belly_first': 2, 'wing': 'petal_white', 'wing_first': 1, 'wing_arm': 'gold', 'wing_arm_first': 1,
     'spikes': 'petal_white', 'spikes_first': 2, 'horn': 'petal_white', 'horn_first': 2, 'claw': 'petal_white', 'eye': ('ink', 0), 'maw': 'fire', 'flame': 'fire'},
]
SPECIES = {'ember_salamander': (SALA, SALA_FORMS, lizard_frames, 'volcanic'), 'shard_lizard': (SHARD, SHARD_FORMS, lizard_frames, 'crystal'),
           'ember_drake': (DRAKE, DRAKE_FORMS, drake_frames, 'volcanic')}


def rows(sid, k=1.0):
    P_, forms, fn, _ = SPECIES[sid]; return [fn(f, P_, k) for f in forms]


if __name__ == '__main__':
    import sys
    for sid in (sys.argv[1:] or SPECIES):
        rs = rows(sid); preview(sid, rs, SPECIES[sid][1], SPECIES[sid][3]); summary(sid, rs)
