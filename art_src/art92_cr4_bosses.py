# 0.92.0 (cr4): the High Reaches' three island bosses, 96 px frames, 15 frames x 5 forms (an island's boss always wears its own colours,
# creature.gd "look"; the other forms are its cards'). The final region's bosses: big, slow to read wrong, every telegraph frame readable.
# THE GLACIER HEART (Frostreach): a mountain of glacier ice on four pillar legs, a hunched back bristling with great ice spikes, a low
#   heavy head with two ice tusks, and, deep in its chest, a red heart beating through the ice. Wind-up: it rears and the spikes stand;
#   strike: it slams down with its forelegs and jaw.
# THE CINDER TYRANT (Emberfall): a tyrant lizard of cooled black lava on two great legs, glowing cracks of magma all over its hide, a
#   ridge of obsidian spikes, short clawed arms, a long heavy tail for balance, and a huge jaw full of fire. Wind-up: it rears back, jaws
#   wide, the glow brightens; strike: the bite, head thrust down and forward.
# THE PRISM SOVEREIGN (Glimmer Highlands): the crystal queen: a tall crowned figure of violet crystal in a long gown of shards that
#   catch the light in bands of pink and cyan, a high collar of crystal, a sceptre tipped with a prism. Wind-up: the sceptre raised;
#   strike: the sceptre thrust forward, the prism blazing.
from art92_cr4_rig import *

S = 96; G = 93


# ================================================================== THE GLACIER HEART
def _gh_leg(c, mat, claw, x, top, foot_dx, up, far, w, front):
    foot = (x + foot_dx, G - up)
    knee = (x + (0.8 if front else 2.0) + foot_dx * 0.3, top + (G - top) * 0.5 - up * 0.4)
    m = limb(c, [(x, top), knee, (foot[0], foot[1] - 1.5)], [w + 2.0, w + 0.8, w + 0.4], mat, far=far)
    pm = c.ellipse(foot[0] + 0.8, foot[1] - 0.6, w * 0.5 + 1.8, 1.8); c.fill(pm, mat, 0.42 - (0.18 if far else 0))
    if not far:
        for t_ in (-1, 1, 3): c.face(c.poly([(foot[0] + t_ + 0.6, foot[1] - 1.2), (foot[0] + t_ + 2.4, foot[1] + 0.4), (foot[0] + t_ + 0.4, foot[1] + 0.4)]), claw, (-0.3, -0.6, 0.7), amb=0.45)
    return m | pm


def _heart(c, f, hc, beat, size=1.0):
    """The Glacier Heart's core: a jagged red crystal of a heart, lit from inside, in a window of deep dark ice (dark ice round it, not a
    pale ring: the red reads as a glow in the depths, not as an eye)."""
    deep = c.mat(f['deep'], 2, f.get('deep_first')); core = c.mat(f['core'], 4, f.get('core_first'))
    w = c.poly([(hc[0] - 6.4 * size, hc[1] - 1.0), (hc[0] - 2.0 * size, hc[1] - 7.4 * size), (hc[0] + 5.6 * size, hc[1] - 4.0 * size), (hc[0] + 6.2 * size, hc[1] + 3.0 * size), (hc[0] + 0.6 * size, hc[1] + 7.0 * size), (hc[0] - 5.2 * size, hc[1] + 4.2 * size)])
    c.face(w, deep, (0.4, 0.4, 0.8), amb=0.3)
    cm = c.poly([(hc[0] - 0.6, hc[1] - 4.8 * size), (hc[0] + 3.4 * size, hc[1] - 1.6 * size), (hc[0] + 2.6 * size, hc[1] + 1.4 * size), (hc[0] - 0.2, hc[1] + 4.6 * size), (hc[0] - 3.0 * size, hc[1] + 1.0 * size), (hc[0] - 2.8 * size, hc[1] - 2.2 * size)])
    c.sphere(cm, core, hc[0] - 1, hc[1] - 2, 4.5 * size, 5 * size, amb=0.42 + 0.18 * beat)
    c.fill(c.ellipse(hc[0] - 0.5, hc[1] - 1.0, 1.5 * size, 1.7 * size) & cm, core, 1.0)
    return w


def gh_side(f, k=1.0, body=(0, 0), head=(0, 0), legs=((2, -2), (-2, 2)), lift=(0, 0, 0, 0), rear=0.0, mouth=False, squint=False, beat=0, crouch=0):
    """rear: how far the forequarters rise (0 standing, 1 reared for the slam). beat: the heart's glow, 0 or 1 (it pulses)."""
    bx, by = body[0], body[1] + crouch
    L = 50.0; D = 32.0; top = 42.0 + by; cx = 44.0 + bx; cy = top + D / 2.0
    lift_f = rear * 8.0
    sh = (cx + 15.0, cy - 1.0 - lift_f); hp = (cx - 15.0, cy)
    (nf, nb), (ff, fb) = legs; layers = []
    c0 = SC(S, k, 2); bd0 = c0.mat(f['body'], 3, f.get('first')); cl0 = c0.mat(f['claw'], 2, f.get('claw_first'))
    _gh_leg(c0, bd0, cl0, sh[0] - 4.0, sh[1] + 8.0, ff, lift[2] + int(lift_f * 0.8), True, 8.5, True)
    _gh_leg(c0, bd0, cl0, hp[0] - 4.0, hp[1] + 8.0, fb, lift[3], True, 9.5, False)
    layers.append(flat(c0))
    c = SC(S, k, 3); bd = c.mat(f['body'], 3, f.get('first')); bl = c.mat(f['belly'], 2, f.get('belly_first'))
    sp = c.mat(f['spike'], 3, f.get('spike_first')); cl = c.mat(f['claw'], 2, f.get('claw_first'))
    tail = c.poly([(hp[0] - 10.0, cy - 6.0), (hp[0] - 19.0, cy - 1.0 - rear * 2), (hp[0] - 17.0, cy + 3.0), (hp[0] - 9.0, cy + 6.0)])
    c.sphere(tail, bd, hp[0] - 16, cy - 4, 9, 7)
    hump = c.ellipse(sh[0] - 6.0, top + 10.0 - lift_f * 0.9, 17.0, 14.0)
    trunk = c.ellipse(cx, cy, L / 2.0, D / 2.0) | c.ellipse(hp[0] + 2.0, cy + 1.0, 13.0, 15.0) | hump | c.ellipse(sh[0] + 2.0, cy + 3.0 - lift_f * 0.7, 11.0, 13.0)
    c.sphere(trunk, bd, cx - 8, top - 4, L / 2.0 + 6, D / 2.0 + 8)
    c.sphere(c.ellipse(cx + 2.0, cy + D / 2.0 - 3.0, L / 2.0 - 6.0, 4.0) & trunk, bl, cx, cy + D / 2.0 - 6, L / 2.0, 6, amb=0.45)
    for (dx_, dy_, w_, h_) in ((-16, -2, 10, 8), (-5, -8, 11, 8), (-11, 6, 9, 6)):      # plates of clearer ice on the flank, crisp-edged
        px_, py_ = cx + dx_, cy + dy_
        pts = [(px_ - w_ / 2, py_), (px_ - w_ / 4, py_ - h_ / 2), (px_ + w_ / 2, py_ - h_ / 2 + 1), (px_ + w_ / 3, py_ + h_ / 2), (px_ - w_ / 3, py_ + h_ / 2 - 0.5)]
        c.face(c.poly(pts) & trunk, bd, (-0.65, -0.6, 0.45), amb=0.52)
    _gh_leg(c, bd, cl, sh[0] - 1.0, sh[1] + 11.0, nf, lift[0] + int(lift_f), False, 8.5, True)
    _gh_leg(c, bd, cl, hp[0] + 1.0, hp[1] + 10.0, nb, lift[1], False, 9.5, False)
    _heart(c, f, (sh[0] - 3.0, cy - 2.0 - lift_f * 0.6), beat)
    for (t_, h_, lean, w_) in ((-0.40, 9, -3.4, 5.0), (-0.24, 14, -3.0, 6.0), (-0.07, 19, -2.2, 7.0), (0.10, 23, -1.2, 7.4), (0.25, 17, 0.0, 6.4), (0.36, 11, 1.2, 5.2)):
        x0 = cx + t_ * L; base_y = top + 3.0 + (abs(t_ - 0.08) * 10.0) - (lift_f * max(0.0, t_ + 0.3))
        shard(c, sp, (x0, base_y + 5.0), (x0 + lean, base_y - h_ * (1.0 + 0.2 * rear)), w_)
    layers.append(flat(c))
    c2 = SC(S, k, 4); bd2 = c2.mat(f['body'], 3, f.get('first')); bl2 = c2.mat(f['belly'], 2, f.get('belly_first')); tk = c2.mat(f['tusk'], 3, f.get('tusk_first'))
    hx, hy = sh[0] + 14.0 + head[0], cy + 6.0 - lift_f * 1.1 + head[1]
    skull = c2.ellipse(hx, hy, 10.0, 8.5) | c2.poly([(hx - 2, hy - 7.5), (hx + 14.0, hy - 3.0), (hx + 14.0, hy + 3.0), (hx, hy + 7.0)])
    c2.sphere(skull, bd2, hx - 3, hy - 5, 12, 10)
    jaw_open = 5.0 if mouth else 0.0
    jaw = c2.poly([(hx - 5.0, hy + 3.0), (hx + 12.5, hy + 3.4 + jaw_open * 0.6), (hx + 11.5, hy + 7.5 + jaw_open), (hx - 3.0, hy + 9.0)])
    c2.face(jaw, bl2, (0, 0.4, 1.0), amb=0.45)
    if mouth:
        mo = c2.mat(f['deep'], 2, f.get('deep_first')); c2.fill(c2.poly([(hx - 1, hy + 3.4), (hx + 12.5, hy + 3.0), (hx + 11.0, hy + 3.4 + jaw_open)]), mo, 0.3)
        for tx_ in (hx + 4, hx + 7, hx + 10): c2.face(c2.poly([(tx_ - 0.8, hy + 3.0), (tx_ + 0.8, hy + 3.0), (tx_, hy + 5.0)]), tk, (0, -0.3, 1), amb=0.6)
    for (tx, tl) in ((hx + 7.0, 0), (hx + 3.0, 1)):                       # two ice tusks curving up from the lower jaw
        tube(c2, bez((tx, hy + 7.0 + jaw_open * 0.6), (tx + 5.0, hy + 6.0), (tx + 7.0 - tl, hy - 1.5 - tl), 8), 2.0 - tl * 0.5, 0.7, tk, amb=0.4 - 0.15 * tl)
    ex_ = hx + 1.0
    if squint: c2.thin_line([(ex_ - 2, hy - 3.4), (ex_ + 2, hy - 2.6)], PAL.col('ink', 1))
    else:
        for (dx_, dy_) in ((0, 0), (1, 0), (1, 1)): c2.put(ex_ + dx_, hy - 3.6 + dy_, PAL.col(*f['eye']))
    sp2 = c2.mat(f['spike'], 3, f.get('spike_first'))
    for (dx_, h_) in ((-4.0, 7.0), (0.0, 5.0)): shard(c2, sp2, (hx + dx_, hy - 6.0), (hx + dx_ - 2.4, hy - 6.0 - h_), 3.6)
    if f.get('horns'):
        hn = c2.mat(f['horns'], 2); c2.face(c2.poly([(hx - 5, hy - 6), (hx - 9, hy - 13), (hx - 2, hy - 7)]), hn, (-0.5, -0.5, 0.7), amb=0.5)
    layers.append(flat(c2))
    return compose(layers)


def gh_front(f, k=1.0, step=0, back=False):
    """Toward you: the great head low between the shoulders, tusks out, the spikes fanned over the back behind it, the red heart glowing
    in the chest over the head, four pillar legs. Away: the spiked back, the hind legs, the stub of a tail."""
    mid = 48.0; c0 = SC(S, k, 2); bd0 = c0.mat(f['body'], 3, f.get('first')); sp0 = c0.mat(f['spike'], 3, f.get('spike_first'))
    for (dx_, h_, w_) in ((-16, 12, 5.4), (-8, 18, 6.4), (0, 22, 7.0), (8, 18, 6.4), (16, 12, 5.4)):
        shard(c0, sp0, (mid + dx_, 48), (mid + dx_ * 1.3, 48 - h_ - (2 if (step and abs(dx_) < 9) else 0)), w_)
    layers = [flat(c0)]
    c = SC(S, k, 3); bd = c.mat(f['body'], 3, f.get('first')); bl = c.mat(f['belly'], 2, f.get('belly_first')); cl = c.mat(f['claw'], 2, f.get('claw_first'))
    for kk, lx in enumerate((mid - 17, mid + 17)):
        up = 1 if kk != step % 2 else 0; limb(c, [(lx, 70), (lx, G - up)], [11.0, 10.0], bd, far=True)
    c.sphere(c.ellipse(mid, 62, 24, 18), bd, mid - 7, 52, 27, 20)
    if not back: _heart(c, f, (mid, 57), step, 0.9)
    for kk, lx in enumerate((mid - 12, mid + 12)):
        up = 1 if kk == step % 2 else 0
        limb(c, [(lx, 70), (lx, G - up - 1.5)], [12.0, 11.0], bd)
        c.fill(c.ellipse(lx, G - up - 0.6, 6.4, 1.8), bd, 0.42)
        for t_ in (-4, 0, 4): c.face(c.poly([(lx + t_ - 1.2, G - up - 1.2), (lx + t_, G - up + 0.6), (lx + t_ + 1.2, G - up - 1.2)]), cl, (-0.3, -0.6, 0.7), amb=0.45)
    if back:
        c.sphere(c.ellipse(mid, 74, 7, 6), bd, mid - 2, 71, 7, 6)
        sp = c.mat(f['spike'], 3, f.get('spike_first'))
        for (dx_, h_) in ((-9, 9), (0, 12), (9, 9)): shard(c, sp, (mid + dx_, 54), (mid + dx_ * 1.1, 54 - h_), 5.0)
    layers.append(flat(c))
    if not back:
        c2 = SC(S, k, 4); bd2 = c2.mat(f['body'], 3, f.get('first')); bl2 = c2.mat(f['belly'], 2, f.get('belly_first')); tk = c2.mat(f['tusk'], 3, f.get('tusk_first'))
        hy = 75.0
        head_m = c2.ellipse(mid, hy - 1.0, 11.5, 8.0) | c2.poly([(mid - 9, hy + 2), (mid + 9, hy + 2), (mid + 6, hy + 9), (mid - 6, hy + 9)])
        c2.sphere(head_m, bd2, mid - 4, hy - 6, 13, 11)
        c2.face(c2.poly([(mid - 5.5, hy + 3), (mid + 5.5, hy + 3), (mid + 4.5, hy + 8.5), (mid - 4.5, hy + 8.5)]), bl2, (0, 0.4, 1), amb=0.5)     # the muzzle
        c2.face(c2.poly([(mid - 10, hy - 4.5), (mid + 10, hy - 4.5), (mid + 8, hy - 2.0), (mid - 8, hy - 2.0)]) & head_m, bd2, (0, -0.2, 1), amb=0.15)  # the heavy brow
        for sgn in (-1, 1): tube(c2, bez((mid + sgn * 5.0, hy + 8.0), (mid + sgn * 10.0, hy + 7.0), (mid + sgn * 11.0, hy - 1.0), 7), 2.0, 0.7, tk, amb=0.4)
        for sgn in (-1, 1):
            for (dx_, dy_) in ((0, 0), (sgn, 0)): c2.put(mid + sgn * 4.5 + dx_, hy - 1.4 + dy_, PAL.col(*f['eye']))
        c2.put(mid - 2, hy + 4, PAL.col('ink', 1)); c2.put(mid + 1, hy + 4, PAL.col('ink', 1))
        layers.append(flat(c2))
    return compose(layers)


def gh_frames(f, k=1.0):
    S_ = lambda **kw: gh_side(f, k, **kw)
    return [
        S_(legs=((1, -1), (-1, 1))),                                                      # 0 idle
        S_(body=(0, 1), legs=((1, -1), (-1, 1)), beat=1),                                 # 1 idle: a heavy breath, the heart beats
        S_(legs=((5, -5), (-4, 4))),                                                      # 2 walk
        S_(body=(0, -1), legs=((1, 0), (0, -1)), lift=(0, 3, 3, 0), beat=1),              # 3 passing
        S_(legs=((-4, 5), (5, -5))),                                                      # 4 walk
        S_(body=(0, -1), legs=((0, -1), (1, 0)), lift=(3, 0, 0, 3), beat=1),              # 5 passing
        S_(body=(-2, 0), legs=((1, 1), (0, 2)), rear=0.6, beat=1),                        # 6 wind-up: the forequarters rise
        S_(body=(3, 1), head=(2, 3), legs=((5, -3), (4, -3)), mouth=True, crouch=1),      # 7 strike: slams down, jaws open
        S_(body=(-2, 0), head=(-2, -2), legs=((-1, 2), (1, 1)), squint=True),             # 8 hurt
        S_(body=(-3, 0), legs=((1, 2), (0, 2)), rear=1.0, mouth=True, beat=1),            # 9 deep wind-up: reared high, roaring
        S_(body=(2, 1), head=(1, 2), legs=((4, -2), (3, -2)), crouch=1),                  # 10 follow-through
        gh_front(f, k, 0), gh_front(f, k, 1), gh_front(f, k, 0, back=True), gh_front(f, k, 1, back=True),
    ]


# ================================================================== THE CINDER TYRANT
def _rex_leg(c, mat, claw, hip, foot_dx, up, far, scale=1.0):
    """A great bird-like leg: the thigh (a heavy oval), the shin down and back, a long ankle forward to a three-clawed foot."""
    foot = (hip[0] + foot_dx, G - up); dk = 0.18 if far else 0.0
    c.sphere(c.ellipse(hip[0] + 1.0, hip[1] + 4.0, 10.5 * scale, 12.5 * scale), mat, hip[0] - 4, hip[1], 11, 13, amb=0.24 - dk)    # the great thigh (0.92.0 (cr4): heavier, the legs shorter)
    knee = (hip[0] + 5.5, hip[1] + 12.0 - up * 0.5); ankle = (foot[0] - 4.0, G - 7.0 - up * 0.6)
    m = limb(c, [knee, ankle, (foot[0] - 0.5, foot[1] - 2.0)], [10.0 * scale, 7.4 * scale, 6.2 * scale], mat, far=far)
    fm = c.poly([(foot[0] - 5.0, foot[1] - 3.0), (foot[0] + 4.6, foot[1] - 2.8), (foot[0] + 7.0, foot[1] + 0.6), (foot[0] - 5.4, foot[1] + 0.6)]); c.fill(fm, mat, 0.4 - dk)
    if not far:
        for t_ in (-1.5, 1.8, 5.0): c.face(c.poly([(foot[0] + t_, foot[1] - 1.6), (foot[0] + t_ + 2.6, foot[1] + 0.6), (foot[0] + t_, foot[1] + 0.6)]), claw, (-0.3, -0.6, 0.7), amb=0.5)
    return m


def rex_side(f, k=1.0, body=(0, 0), head=(0, 0), legs=(4, -4), lift=(0, 0), tail=0.0, jaw=0.0, rear=0.0, glow=0, squint=False, lunge=0.0):
    """jaw: how wide the jaws are open (0..1). rear: the head and chest thrown up (the roar). lunge: the head thrust down and forward (the bite)."""
    bx, by = body; cx = 44.0 + bx + lunge * 3.0; cy = 53.0 + by - rear * 3.0; layers = []
    hip = (cx - 8.0, cy + 2.0)
    c0 = SC(S, k, 2); bd0 = c0.mat(f['body'], 3, f.get('first')); cl0 = c0.mat(f['claw'], 2, f.get('claw_first'))
    _rex_leg(c0, bd0, cl0, (hip[0] - 3.0, hip[1]), legs[1], lift[1], True)
    layers.append(flat(c0))
    c = SC(S, k, 3); bd = c.mat(f['body'], 3, f.get('first')); bl = c.mat(f['belly'], 3, f.get('belly_first')); sp = c.mat(f['spike'], 3, f.get('spike_first'))
    cl = c.mat(f['claw'], 2, f.get('claw_first'))
    # the tail: long and heavy, held out level for balance, swinging
    tp_ = bez((cx - 14.0, cy - 2.0), (cx - 29.0, cy - 2.0 + tail * 4.0 + rear * 3.0), (cx - 38.0 + max(0.0, -bx) * 0.8, cy - 9.0 + tail * 6.0 + rear * 5.0), 14)
    tm = tube(c, tp_, 7.5, 1.4, bd, amb=0.24)
    torso = c.ellipse(cx, cy, 18.0, 12.0) | c.ellipse(cx + 10.0, cy - 4.0 - rear * 2.0, 10.0, 10.0)
    c.sphere(torso | tm, bd, cx - 8, cy - 10, 24, 16)
    c.sphere(c.ellipse(cx + 5.0, cy + 9.4, 14.0, 2.6) & torso, bl, cx, cy + 8, 14, 3, amb=0.35 + 0.25 * glow)     # the molten underside
    for pts in (((-12, -7), (-7, -3), (-9, 2), (-6, 6)), ((-2, -10), (1, -5), (-1, 0), (3, 4), (2, 8)), ((7, -8), (10, -4), (8, 0)),
                ((-15, -5), (-17, 0), (-14, 4)), ((13, -10), (15, -5), (18, -2)), ((4, 2), (8, 6))):
        c.thin_line([(cx + x_, cy + y_) for x_, y_ in pts], PAL.col(f['crack'], 3 + glow))
    for idx in ((2, 4, 6), (8, 10)):                                            # 0.92.0 (cr4): the tail's cracks follow the tail as it swings (they floated off it)
        c.thin_line([(tp_[i][0], tp_[i][1] - 1.4 + (0.8 if j % 2 else 0)) for j, i in enumerate(idx)], PAL.col(f['crack'], 3 + glow))
    for (t_, h_) in ((0.15, 5.0), (0.3, 6.0), (0.45, 5.0), (0.6, 4.0), (0.75, 3.0)):            # obsidian spikes down the back and tail
        q = tp_[int((1 - t_) * 4)] if t_ > 0.5 else None
    for (x_, y_, h_, a_) in ((-13, -11.5, 5.0, 115), (-7, -12.5, 7.0, 105), (-1, -12.5, 8.0, 97), (5, -13 - rear * 2, 7.0, 92), (11, -13 - rear * 3, 6.0, 88)):
        b_ = (cx + x_, cy + y_ + 2.0); ar = math.radians(a_); shard(c, sp, b_, (b_[0] + math.cos(ar) * h_, b_[1] - math.sin(ar) * h_), 3.6)
    for i in (3, 6, 9):
        q = tp_[i]; shard(c, sp, (q[0], q[1] - 5.0 + i * 0.3), (q[0] - 2.0, q[1] - 9.0 + i * 0.4), 3.0)
    _rex_leg(c, bd, cl, (hip[0] + 1.0, hip[1]), legs[0], lift[0], False)
    # the short arms
    sh = (cx + 12.0, cy + 2.0 - rear * 2.0)
    limb(c, [sh, (sh[0] + 3.0, sh[1] + 4.0), (sh[0] + 5.5, sh[1] + 3.0 - rear * 3.0)], [3.0, 2.4, 2.0], bd, shade='flat', lit=0.5)
    c.put(sh[0] + 6.6, sh[1] + 3.0 - rear * 3.0, PAL.col(f['claw'], 3))
    layers.append(flat(c))
    # the head: a great box of a skull, the brow horned, the jaws lined with teeth, the mouth full of fire
    ch = SC(S, k, 4); bdh = ch.mat(f['body'], 3, f.get('first')); blh = ch.mat(f['belly'], 3, f.get('belly_first')); sph = ch.mat(f['spike'], 3, f.get('spike_first'))
    hx = cx + 21.0 + head[0] + lunge * 3.0; hy = cy - 15.0 + head[1] - rear * 6.0 + lunge * 6.0
    ch.sphere(ch.poly([(cx + 10.0, cy - 11.0 - rear * 2), (hx - 5.0, hy - 5.0), (hx - 2.0, hy + 6.0), (cx + 15.0, cy + 2.0)]), bdh, cx + 12, cy - 10, 9, 10)     # the neck
    ang = math.radians(-12.0 + rear * 25.0 - lunge * 20.0); d = (math.cos(ang), -math.sin(ang)); n = (-d[1], d[0])
    def P_(t, o): return (hx + d[0] * t + n[0] * o, hy + d[1] * t + n[1] * o)
    upper = ch.poly([P_(-7, -7.0), P_(5, -7.6), P_(17, -4.0), P_(18, 0.6), P_(-5, 2.0)])
    ch.sphere(upper, bdh, hx - 2, hy - 6, 14, 7)
    jo = jaw * 7.0
    lower = ch.poly([P_(-5, 2.2), P_(16, 1.2 + jo * 0.9), P_(15, 4.2 + jo), P_(-4, 6.4)])
    ch.sphere(lower, bdh, hx, hy + 2, 10, 4, amb=0.2)
    if jaw > 0.05:
        fire = ch.mat(f['maw'], 4, f.get('maw_first', 1))
        ch.fill(ch.poly([P_(-2, 1.4), P_(16.5, 0.6), P_(15.6, 1.2 + jo * 0.9), P_(-2, 2.4)]) | ch.poly([P_(-2, 1.6), P_(15.0, 1.4 + jo * 0.7), P_(-1.4, 4.6)]), fire, 0.85)
        for t_ in (2.0, 5.5, 9.0, 12.5):
            q = P_(t_, 1.0); ch.face(ch.poly([(q[0] - 0.8, q[1] - 0.4), (q[0] + 0.8, q[1] - 0.4), (q[0] + n[0] * 1.8, q[1] + n[1] * 1.8)]), ch.mat('salt', 2, 2), (0, -0.4, 1), amb=0.6)
    else:
        for t_ in (3.0, 7.0, 11.0, 15.0): q = P_(t_, 1.4); ch.put(q[0], q[1], PAL.col('salt', 3))
    ch.thin_line([P_(-5, -2.0), P_(5, -5.0), P_(9, -4.0)], PAL.col(f['crack'], 3 + glow)); ch.thin_line([P_(-3, 4.0), P_(6, 4.4)], PAL.col(f['crack'], 3 + glow))
    hb = P_(0, -6.0); shard(ch, sph, hb, (hb[0] - 3.0, hb[1] - 5.0), 3.0)                         # the brow horn
    e = P_(3.0, -3.4)
    if squint: ch.thin_line([(e[0] - 1.5, e[1]), (e[0] + 1.5, e[1] + 0.5)], PAL.col('ink', 1))
    else: ch.put(e[0], e[1], PAL.col(*f['eye'])); ch.put(e[0] + 1, e[1], PAL.col(*f['eye']))
    layers.append(flat(ch))
    return compose(layers)


def rex_front(f, k=1.0, step=0, back=False):
    mid = 48.0; layers = []
    c = SC(S, k, 3); bd = c.mat(f['body'], 3, f.get('first')); bl = c.mat(f['belly'], 3, f.get('belly_first')); sp = c.mat(f['spike'], 3, f.get('spike_first')); cl = c.mat(f['claw'], 2, f.get('claw_first'))
    if back:
        sw = 1 if step else -1; tp_ = bez((mid, 56), (mid + sw * 5, 70), (mid + sw * 9, G - 2), 10); tube(c, tp_, 7.0, 2.0, bd)
    for kk, sgn in enumerate((-1, 1)):
        up = 2 if kk == step % 2 else 0; x = mid + sgn * 12.0                  # 0.92.0 (cr4): heavier thighs and shins, the body lower
        c.sphere(c.ellipse(x, 63, 8.6, 10.0), bd, x - 3, 58, 9, 11)
        limb(c, [(x, 68), (x + sgn * 0.6, G - 7 - up), (x, G - 2 - up)], [8.4, 6.6, 5.8], bd)
        c.fill(c.poly([(x - 5.4, G - 2.8 - up), (x + 5.4, G - 2.8 - up), (x + 6.0, G + 0.6 - up), (x - 6.0, G + 0.6 - up)]), bd, 0.4)
        for t_ in (-3.6, 0, 3.6): c.face(c.poly([(x + t_ - 1.2, G - 1.4 - up), (x + t_, G + 0.6 - up), (x + t_ + 1.2, G - 1.4 - up)]), cl, (-0.3, -0.6, 0.7), amb=0.5)
    c.sphere(c.ellipse(mid, 57, 17.0, 13.0), bd, mid - 6, 49, 19, 15)
    if not back:
        c.sphere(c.ellipse(mid, 66, 10.0, 3.0), bl, mid - 2, 65, 11, 3, amb=0.4 + 0.2 * step)
        for pts in (((-2, -8), (0, -3), (-1, 2), (1, 7)), ((-9, -5), (-6, 0), (-7, 4)), ((8, -6), (6, -1), (7, 4))): c.thin_line([(mid + x_, 59 + y_) for x_, y_ in pts], PAL.col(f['crack'], 3 + step))
        for sgn in (-1, 1): limb(c, [(mid + sgn * 8.0, 53), (mid + sgn * 10.0, 58), (mid + sgn * 8.0, 61)], [3.0, 2.4, 2.0], bd, shade='flat', lit=0.5)
    for (dx_, h_) in ((-10, 6), (-4, 8), (4, 8), (10, 6)): shard(c, sp, (mid + dx_, 46), (mid + dx_ * 1.2, 46 - h_), 3.6)
    for pts in (((-8, -4), (-4, 0), (-6, 4)), ((5, -5), (7, -1))): c.thin_line([(mid + x_, 57 + y_) for x_, y_ in pts], PAL.col(f['crack'], 3))
    layers.append(flat(c))
    c2 = SC(S, k, 4); bdh = c2.mat(f['body'], 3, f.get('first')); blh = c2.mat(f['belly'], 3, f.get('belly_first')); sph = c2.mat(f['spike'], 3, f.get('spike_first'))
    hy = 37.0
    c2.sphere(c2.poly([(mid - 6, 49), (mid + 6, 49), (mid + 5, hy + 4), (mid - 5, hy + 4)]), bdh, mid - 2, hy, 6, 10)
    for sgn in (-1, 1): shard(c2, sph, (mid + sgn * 4.0, hy - 5.0), (mid + sgn * 7.0, hy - 11.0), 3.0)
    c2.sphere(c2.rrect(mid - 8.0, hy - 6.0, mid + 8.0, hy + 7.0, 3), bdh, mid - 2, hy - 4, 9, 8)
    if not back:
        fire = c2.mat(f['maw'], 4, f.get('maw_first', 1)); c2.fill(c2.rrect(mid - 6.0, hy + 2.0, mid + 6.0, hy + 5.0, 1), fire, 0.8 + 0.1 * step)
        for t_ in (-4, -1.5, 1.5, 4): c2.face(c2.poly([(mid + t_ - 0.8, hy + 2.0), (mid + t_ + 0.8, hy + 2.0), (mid + t_, hy + 3.6)]), c2.mat('salt', 2, 2), (0, -0.4, 1), amb=0.6)
        for sgn in (-1, 1): c2.put(mid + sgn * 4.5 - (1 if sgn < 0 else 0), hy - 2.0, PAL.col(*f['eye'])); c2.put(mid + sgn * 4.5, hy - 2.0, PAL.col(*f['eye']))
    layers.append(flat(c2))
    return compose(layers if not back else [layers[1], layers[0]])


def rex_frames(f, k=1.0):
    R = lambda **kw: rex_side(f, k, **kw)
    return [R(legs=(3, -3)), R(body=(0, 1), legs=(3, -3), tail=0.4, glow=1),
            R(legs=(9, -8), tail=-0.4), R(body=(0, -2), legs=(2, -2), lift=(0, 5), tail=0.0, glow=1), R(legs=(-8, 9), tail=0.4), R(body=(0, -2), legs=(-2, 2), lift=(5, 0), tail=0.0, glow=1),
            R(body=(-3, 0), legs=(4, -6), rear=1.0, jaw=0.8, tail=0.8, glow=1),
            R(body=(4, 2), legs=(10, -5), lunge=1.0, jaw=0.5, tail=-0.6),
            R(body=(-3, 0), legs=(2, -3), head=(-2, -2), squint=True, tail=0.6),
            R(body=(-4, 1), legs=(4, -7), rear=1.5, jaw=1.0, tail=1.0, glow=1),
            R(body=(2, 1), legs=(7, -4), lunge=0.5, jaw=0.2, tail=-0.3),
            rex_front(f, k, 0), rex_front(f, k, 1), rex_front(f, k, 0, back=True), rex_front(f, k, 1, back=True)]


REX_FORMS = [
    {'name': 'common', 'body': 'basalt', 'first': 2, 'belly': 'lava', 'belly_first': 2, 'spike': 'obsidian', 'spike_first': 2, 'claw': 'obsidian', 'claw_first': 2, 'crack': 'fire', 'maw': 'fire', 'maw_first': 1, 'eye': ('petal_yellow', 4)},
    {'name': 'Wildmark', 'body': 'coal', 'first': 1, 'belly': 'magic_gold', 'belly_first': 1, 'spike': 'ink', 'spike_first': 1, 'claw': 'ink', 'claw_first': 2, 'crack': 'magic_gold', 'maw': 'magic_gold', 'maw_first': 1, 'eye': ('leaf', 4)},
    {'name': 'Dusk', 'body': 'obsidian', 'first': 2, 'belly': 'magic_blue', 'belly_first': 1, 'spike': 'adamant', 'spike_first': 2, 'claw': 'adamant', 'claw_first': 2, 'crack': 'magic_blue', 'maw': 'magic_blue', 'maw_first': 1, 'eye': ('petal_yellow', 2)},
    {'name': 'Frost', 'body': 'water', 'first': 3, 'belly': 'ice', 'belly_first': 2, 'spike': 'mithril', 'spike_first': 3, 'claw': 'foam', 'claw_first': 0, 'crack': 'foam', 'maw': 'ice', 'maw_first': 1, 'crystals': 'ice', 'eye': ('petal_yellow', 4)},
    {'name': 'Gilded', 'body': 'gold', 'first': 2, 'belly': 'petal_yellow', 'belly_first': 2, 'spike': 'petal_white', 'spike_first': 2, 'claw': 'petal_white', 'claw_first': 2, 'crack': 'petal_white', 'maw': 'fire', 'maw_first': 1, 'eye': ('ink', 0)},
]


# ================================================================== THE PRISM SOVEREIGN
def _gown(c, f, cx, top, bot, w_top, w_bot, sway=0.0, view='side'):
    """The gown of shards: a tall bell of crystal panels, each a flat face lit once, two panels of pink and cyan crystal among the violet,
    and crystals grown out of it along the hem. 0.92.0 (cr4): wider, two bands not four, the hem crystals (it read as a striped dress)."""
    gm = c.mat(f['body'], 3, f.get('first')); pk = c.mat(f['band1'], 3, f.get('band1_first')); cy_ = c.mat(f['band2'], 3, f.get('band2_first'))
    n = 8; xs_t = np.linspace(cx - w_top, cx + w_top, n + 1); xs_b = np.linspace(cx - w_bot + sway, cx + w_bot + sway, n + 1)
    acc = {2: pk, 5: cy_} if view != 'back' else {1: cy_, 6: pk}
    for i in range(n):
        mat = acc.get(i, gm)
        hem = bot - (2.0 if i % 2 else 0.0)
        nx = -0.75 + 1.5 * (i + 0.5) / n
        c.face(c.poly([(xs_t[i], top), (xs_t[i + 1], top), (xs_b[i + 1], bot - (2.0 if (i + 1) % 2 else 0.0)), ((xs_b[i] + xs_b[i + 1]) / 2.0, hem + 1.5), (xs_b[i], bot - (2.0 if i % 2 else 0.0))]),
               mat, (nx, -0.15, 0.75), amb=0.32)
    for i in range(1, n, 2):                                                    # crystals grown out along the hem
        x = (xs_b[i] + xs_b[i + 1]) / 2.0 if i + 1 <= n else xs_b[i]; y = bot - 2.0
        shard(c, cy_ if (i // 2) % 2 else pk, (x, y), (x + (x - cx) * 0.10, y - 5.0 - (i % 3)), 3.0)


def queen_side(f, k=1.0, dy=0, sway=0.0, staff=0.0, thrust=0.0, raise_=0.0, squint=False, blaze=0, lean=0.0):
    """staff: the sceptre's lean (degrees from upright). thrust: the sceptre pointed out at the target (0..1). raise_: both arms up (the
    deep wind-up, the crown blazing). blaze: the prism and the crown lit up."""
    cx = 46.0 + lean; layers = []; waist = 52.0 + dy; sh_y = 34.0 + dy
    c0 = SC(S, k, 2)                                                            # the collar of crystal fanned behind the head
    cl = c0.mat(f['collar'], 3, f.get('collar_first'))
    for (dx_, h_, a_) in ((-6, 15, 122), (-3, 19, 106), (0, 20, 92), (3, 17, 78), (-8, 12, 142), (-9, 8, 160)):      # 0.92.0 (cr4): a bigger fan
        b_ = (cx + dx_ - 2.0, sh_y + 1.0); ar = math.radians(a_); shard(c0, cl, b_, (b_[0] + math.cos(ar) * h_, b_[1] - math.sin(ar) * h_), 4.6)
    bdf = c0.mat(f['skin'], 3, f.get('skin_first'))
    far_hand = (cx - 6.0 - raise_ * 1.0, sh_y + 12.0 - raise_ * 20.0)
    limb(c0, [(cx - 3.0, sh_y + 2.0), ((cx - 3.0 + far_hand[0]) / 2.0 - 1.0, (sh_y + 2.0 + far_hand[1]) / 2.0), far_hand], [3.2, 2.6, 2.4], bdf, far=True, shade='flat', lit=0.45)
    layers.append(flat(c0))
    c = SC(S, k, 3)
    _gown(c, f, cx - 1.0, waist, G + 0.6, 8.0, 18.0, sway)
    bd = c.mat(f['body'], 3, f.get('first')); sk = c.mat(f['skin'], 3, f.get('skin_first'))
    torso = c.poly([(cx - 6.0, waist + 1.0), (cx - 7.0, sh_y + 2.0), (cx - 3.0, sh_y - 1.0), (cx + 4.0, sh_y), (cx + 6.0, sh_y + 4.0), (cx + 4.5, waist + 1.0)])
    c.sphere(torso, bd, cx - 3, sh_y, 8, 12)
    gem = c.mat(f['band1'], 3, f.get('band1_first')); c.face(c.poly([(cx, sh_y + 6.0), (cx + 3.0, sh_y + 9.0), (cx, sh_y + 12.0), (cx - 3.0, sh_y + 9.0)]), gem, (-0.5, -0.5, 0.7), amb=0.5 + 0.2 * blaze)
    # the head: a crystal face, glowing eyes, the crown
    hx, hy = cx + 1.0 + lean * 0.5, sh_y - 7.0
    c.sphere(c.ellipse(hx, hy, 4.4, 5.0), sk, hx - 1.5, hy - 2, 5, 6)
    c.face(c.poly([(hx - 1.0, hy + 2.0), (hx + 4.4, hy + 0.5), (hx + 3.0, hy + 4.4), (hx, hy + 5.0)]), sk, (0.3, 0.3, 0.9), amb=0.35)
    cw = c.mat(f['crown'], 3, f.get('crown_first'))
    for (dx_, h_) in ((-3.0, 5.0), (-0.5, 7.0), (2.0, 5.5)): shard(c, cw, (hx + dx_, hy - 3.6), (hx + dx_ - 0.6, hy - 3.6 - h_ - blaze), 2.8)
    if squint: c.thin_line([(hx + 1.0, hy - 0.6), (hx + 3.4, hy - 0.4)], PAL.col('ink', 1))
    else: c.put(hx + 2.0, hy - 0.8, PAL.col(*f['eye'])); c.put(hx + 3.0, hy - 0.8, PAL.col(*f['eye']))
    layers.append(flat(c))
    c2 = SC(S, k, 4); sk2 = c2.mat(f['skin'], 3, f.get('skin_first')); st = c2.mat(f['staff'], 3, f.get('staff_first')); pr = c2.mat(f['prism'], 4, f.get('prism_first'))
    if raise_ > 0: hand = (cx + 4.0, sh_y - 9.0 * raise_)
    elif thrust > 0: hand = (cx + 7.0 + 6.0 * thrust, sh_y + 5.0 - 2.0 * thrust)
    else: hand = (cx + 8.0, sh_y + 11.0)
    limb(c2, [(cx + 2.0, sh_y + 2.0), ((cx + 2.0 + hand[0]) / 2.0 + 0.6, (sh_y + 2.0 + hand[1]) / 2.0 + 1.0), hand], [3.4, 2.8, 2.6], sk2, shade='flat', lit=0.58)
    ang = math.radians(90.0 - staff - thrust * 70.0 + raise_ * 0.0); d = (math.cos(ang), -math.sin(ang))
    bot = (hand[0] - d[0] * 14.0, hand[1] - d[1] * 14.0); topp = (hand[0] + d[0] * 18.0, hand[1] + d[1] * 18.0)
    limb(c2, [bot, topp], [1.8, 1.8], st, shade='flat', lit=0.6)
    pm = c2.poly([(topp[0] + d[1] * 3.2, topp[1] - d[0] * 3.2), (topp[0] + d[0] * 6.0, topp[1] + d[1] * 6.0), (topp[0] - d[1] * 3.2, topp[1] + d[0] * 3.2), (topp[0] - d[0] * 1.0, topp[1] - d[1] * 1.0)])
    c2.face(pm, pr, (-0.5, -0.6, 0.6), amb=0.55 + 0.25 * blaze)
    c2.face(pm & c2.poly([(topp[0], topp[1]), (topp[0] + d[0] * 6.0, topp[1] + d[1] * 6.0), (topp[0] - d[1] * 3.2, topp[1] + d[0] * 3.2)]), pr, (0.6, 0.3, 0.7), amb=0.45 + 0.25 * blaze)
    layers.append(flat(c2))
    return compose(layers)


def queen_front(f, k=1.0, step=0, back=False):
    mid = 48.0; waist = 52.0; sh_y = 34.0; layers = []
    c0 = SC(S, k, 2); cl = c0.mat(f['collar'], 3, f.get('collar_first'))
    for (dx_, h_, a_) in ((-13, 10, 160), (-9, 14, 140), (-5, 18, 115), (0, 20, 90), (5, 18, 65), (9, 14, 40), (13, 10, 20)):      # 0.92.0 (cr4): a bigger fan
        b_ = (mid + dx_ * 0.6, sh_y); ar = math.radians(a_); shard(c0, cl, b_, (b_[0] + math.cos(ar) * h_, b_[1] - math.sin(ar) * h_), 4.6)
    layers.append(flat(c0))
    c = SC(S, k, 3)
    _gown(c, f, mid, waist, G + 0.6, 8.0, 18.0, (1.0 if step else -1.0), view='back' if back else 'front')
    bd = c.mat(f['body'], 3, f.get('first')); sk = c.mat(f['skin'], 3, f.get('skin_first'))
    c.sphere(c.poly([(mid - 6.5, waist + 1.0), (mid - 8.0, sh_y + 2.0), (mid - 4.0, sh_y - 1.0), (mid + 4.0, sh_y - 1.0), (mid + 8.0, sh_y + 2.0), (mid + 6.5, waist + 1.0)]), bd, mid - 3, sh_y, 9, 12)
    if not back:
        gem = c.mat(f['band1'], 3, f.get('band1_first')); c.face(c.poly([(mid, sh_y + 6.0), (mid + 3.0, sh_y + 9.0), (mid, sh_y + 12.0), (mid - 3.0, sh_y + 9.0)]), gem, (-0.5, -0.5, 0.7), amb=0.5)
    for sgn in (-1, 1): limb(c, [(mid + sgn * 7.5, sh_y + 2.0), (mid + sgn * 9.0, sh_y + 9.0), (mid + sgn * 8.0, sh_y + 15.0)], [3.2, 2.8, 2.6], sk, shade='flat', lit=0.55 if sgn < 0 else 0.45)
    hy = sh_y - 7.0
    c.sphere(c.ellipse(mid, hy, 4.6, 5.0), sk, mid - 1.5, hy - 2, 5, 6)
    cw = c.mat(f['crown'], 3, f.get('crown_first'))
    for (dx_, h_) in ((-3.0, 5.0), (0.0, 7.0), (3.0, 5.0)): shard(c, cw, (mid + dx_, hy - 3.6), (mid + dx_ * 1.2, hy - 3.6 - h_), 2.8)
    if not back:
        for sgn in (-1, 1): c.put(mid + sgn * 1.8 - (1 if sgn < 0 else 0), hy - 0.4, PAL.col(*f['eye']))
    st = c.mat(f['staff'], 3, f.get('staff_first')); pr = c.mat(f['prism'], 4, f.get('prism_first'))
    sx = mid + 9.0; limb(c, [(sx, G - 1.0), (sx, sh_y - 14.0)], [1.8, 1.8], st, shade='flat', lit=0.6)
    c.face(c.poly([(sx - 3.0, sh_y - 15.0), (sx, sh_y - 21.0), (sx + 3.0, sh_y - 15.0), (sx, sh_y - 13.0)]), pr, (-0.5, -0.6, 0.6), amb=0.6)
    layers.append(flat(c))
    return compose(layers)


def queen_frames(f, k=1.0):
    Q = lambda **kw: queen_side(f, k, **kw)
    return [Q(staff=8.0), Q(dy=1, staff=6.0, blaze=1), Q(sway=-1.0, staff=10.0), Q(dy=-1, sway=0.0, staff=8.0), Q(sway=1.0, staff=6.0), Q(dy=-1, sway=0.0, staff=8.0),
            Q(staff=-15.0, lean=-1.5, blaze=1, raise_=0.6), Q(thrust=1.0, lean=2.0, blaze=1, sway=-1.0), Q(staff=20.0, lean=-2.0, squint=True, sway=1.0),
            Q(raise_=1.0, lean=-2.0, blaze=1), Q(thrust=0.6, lean=1.0, sway=-0.5),
            queen_front(f, k, 0), queen_front(f, k, 1), queen_front(f, k, 0, back=True), queen_front(f, k, 1, back=True)]


QUEEN_FORMS = [
    {'name': 'common', 'body': 'crystal_violet', 'first': 1, 'skin': 'petal_violet', 'skin_first': 2, 'band1': 'crystal_pink', 'band1_first': 2, 'band2': 'magic_teal', 'band2_first': 2,
     'collar': 'crystal_pink', 'collar_first': 2, 'crown': 'magic_gold', 'crown_first': 1, 'staff': 'gold', 'staff_first': 2, 'prism': 'magic_teal', 'prism_first': 1, 'eye': ('salt', 4)},
    {'name': 'Wildmark', 'body': 'cloth_navy', 'first': 2, 'skin': 'cloth_blue', 'skin_first': 2, 'band1': 'magic_pink', 'band1_first': 2, 'band2': 'crystal_blue', 'band2_first': 2,
     'collar': 'magic_pink', 'collar_first': 2, 'crown': 'magic_gold', 'crown_first': 1, 'staff': 'gold', 'staff_first': 2, 'prism': 'crystal_blue', 'prism_first': 2, 'eye': ('salt', 4)},
    {'name': 'Pale', 'body': 'petal_white', 'first': 1, 'skin': 'salt', 'skin_first': 2, 'band1': 'cloth_pink', 'band1_first': 2, 'band2': 'mithril', 'band2_first': 3,
     'collar': 'cloth_pink', 'collar_first': 2, 'crown': 'marble', 'crown_first': 2, 'staff': 'silver', 'staff_first': 2, 'prism': 'cloth_pink', 'prism_first': 2, 'eye': ('petal_red', 1)},
    {'name': 'Storm', 'body': 'adamant', 'first': 1, 'skin': 'cloth_blue', 'skin_first': 2, 'band1': 'petal_yellow', 'band1_first': 2, 'band2': 'cloth_blue', 'band2_first': 3,
     'collar': 'petal_yellow', 'collar_first': 2, 'crown': 'petal_yellow', 'crown_first': 2, 'staff': 'brass', 'staff_first': 2, 'prism': 'petal_yellow', 'prism_first': 1, 'eye': ('petal_yellow', 4)},
    {'name': 'Gilded', 'body': 'gold', 'first': 2, 'skin': 'petal_yellow', 'skin_first': 2, 'band1': 'petal_white', 'band1_first': 2, 'band2': 'brass', 'band2_first': 2,
     'collar': 'petal_white', 'collar_first': 2, 'crown': 'petal_white', 'crown_first': 2, 'staff': 'brass', 'staff_first': 2, 'prism': 'petal_white', 'prism_first': 1, 'eye': ('salt', 4)},
]


GH_FORMS = [
    {'name': 'common', 'body': 'ice', 'first': 1, 'belly': 'foam', 'belly_first': 0, 'spike': 'foam', 'spike_first': 0, 'claw': 'snow', 'claw_first': 5, 'tusk': 'foam', 'tusk_first': 0,
     'core': 'magic_red', 'core_first': 1, 'deep': 'water', 'deep_first': 1, 'eye': ('petal_yellow', 4)},
    {'name': 'Wildmark', 'body': 'cloth_blue', 'first': 2, 'belly': 'snow', 'belly_first': 5, 'spike': 'snow', 'spike_first': 4, 'claw': 'snow', 'claw_first': 5, 'tusk': 'snow', 'tusk_first': 5,
     'core': 'magic_gold', 'core_first': 1, 'deep': 'cloth_navy', 'deep_first': 0, 'eye': ('petal_yellow', 4)},
    {'name': 'Dusk', 'body': 'obsidian', 'first': 2, 'belly': 'ui_slate', 'belly_first': 2, 'spike': 'adamant', 'spike_first': 3, 'claw': 'adamant', 'claw_first': 3, 'tusk': 'adamant', 'tusk_first': 3,
     'core': 'magic_teal', 'core_first': 1, 'deep': 'ink', 'deep_first': 0, 'eye': ('petal_yellow', 2)},
    {'name': 'Storm', 'body': 'ground_crystal', 'first': 3, 'belly': 'cloth_blue', 'belly_first': 2, 'spike': 'petal_yellow', 'spike_first': 2, 'claw': 'petal_yellow', 'claw_first': 2, 'tusk': 'petal_yellow', 'tusk_first': 2,
     'core': 'magic_gold', 'core_first': 1, 'deep': 'cloth_navy', 'deep_first': 0, 'eye': ('petal_yellow', 4)},
    {'name': 'Gilded', 'body': 'gold', 'first': 2, 'belly': 'petal_yellow', 'belly_first': 2, 'spike': 'petal_white', 'spike_first': 2, 'claw': 'petal_white', 'claw_first': 2, 'tusk': 'petal_white', 'tusk_first': 2,
     'core': 'magic_red', 'core_first': 1, 'deep': 'brass', 'deep_first': 0, 'eye': ('ink', 0), 'horns': 'marble'},
]

SPECIES = {'boss_tundra': (None, GH_FORMS, gh_frames, 'tundra'), 'boss_volcanic': (None, REX_FORMS, rex_frames, 'volcanic'), 'boss_crystal': (None, QUEEN_FORMS, queen_frames, 'crystal')}


def rows(sid, k=1.0):
    P_, forms, fn, _ = SPECIES[sid]; return [fn(f, k) for f in forms]


if __name__ == '__main__':
    import sys
    for sid in (sys.argv[1:] or SPECIES):
        rs = rows(sid); preview(sid, rs, SPECIES[sid][1], SPECIES[sid][3]); summary(sid, rs)
