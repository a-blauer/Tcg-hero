# 0.92.0 (cr1): the Greenlands' boars, 48 px frames: the Thistle Boar (Greenmeadow), the Harvest Boar (Emberleaf Vale) and the Hedge
# Mauler (the meadow's enemy boar).
# A boar is a wedge: tallest at the shoulder, falling away to narrow hindquarters; a barrel on four short thin legs with cloven hooves;
# a long cone of a head carried low, ending in a flat disc of a snout; two tusks rising from the LOWER jaw and curving up and back
# outside the lip; small pointed ears upright behind small eyes; a ridge down the spine (green thistle on the Thistle Boar, dark
# bristles on the Harvest Boar, long red spines on the Mauler); a thin tail with a tuft. The Mauler is bigger and swollen at the shoulder,
# with FOUR tusks (a great one curving up past the eye, a shorter one jutting forward) and small red eyes.
from art92_cr1_rig import *

S = 48; G = 45


def side(f, P, k=1.0, body=(0, 0), head=(0, 0), legs=((1, -1), (-1, 1)), lift=(0, 0, 0, 0), tail=0.0, mouth=False, crouch=0,
         ears_back=False, squint=False, stretch=0):
    bx, by = body[0], body[1] + crouch
    sx0 = P['shoulder'][0] + bx + stretch; top = P['shoulder'][1] + by          # the top of the hump
    rx0 = P['rump'][0] + bx - stretch * 0.5; rtop = P['rump'][1] + by
    lw = P['leg_w']; layers = []
    fl_x = sx0 + 1.5; hl_x = rx0 + 2.0                                         # where the near legs leave the body
    belly = P['belly_y'] + by
    (nf, nb), (ff, fb) = legs
    def leg(c, bd, hf, x, dxf, up, far, front):
        foot = (x + dxf, G - up); hip = (x, belly - 2)
        knee = ((hip[0] + foot[0]) / 2.0 + (0.4 if front else -0.8), (hip[1] + foot[1]) / 2.0)
        m = limb(c, [hip, knee, foot], [lw + 1.0, lw, lw], bd, far=far)
        c.fill(m & c.rect(0, foot[1] - 1, S, S) | c.ellipse(foot[0] + 0.3, foot[1] + 0.2, lw / 2.0 + 0.5, 0.8), hf, 0.42 - (0.2 if far else 0))   # the hoof
        return m
    # 1. far legs
    c0 = SC(S, k, 2); bd0 = c0.mat(f['body'], 3, f.get('first')); hf0 = c0.mat(f['hoof'], 2)
    leg(c0, bd0, hf0, fl_x - 2.5, ff, lift[2], True, True); leg(c0, bd0, hf0, hl_x - 2.0, fb, lift[3], True, False)
    layers.append(flat(c0))
    # 2. body, near legs, head
    c = SC(S, k, 3); bd = c.mat(f['body'], 3, f.get('first')); bl = c.mat(f['belly'], 2); hf = c.mat(f['hoof'], 2)
    ac = c.mat(f['tusk'], 2, ramp_len(f['tusk']) - 3); dk = c.mat(f['dark'], 2)
    # the tail: a thin whip with a tuft, from the top of the rump
    a = tail; tb = (rx0 - P['rump_r'][0] + 1.0, rtop + 2.5)
    tpts = [(tb[0] - i * 0.55, tb[1] + i * (0.9 - 0.6 * a)) for i in range(7)]
    for (x, y) in tpts[:-2]: c.px(x, y, bd, 0.35)
    c.sphere(c.ellipse(tpts[-1][0] - 0.3, tpts[-1][1] + 0.3, 1.2, 1.6), dk, tpts[-1][0], tpts[-1][1], 1.8, 1.8, amb=0.3)
    # barrel, hump and rump
    c.sphere(c.ellipse((sx0 + rx0) / 2.0, (top + rtop) / 2.0 + P['depth'] / 2.0 - 0.5, (sx0 - rx0) / 2.0 + 3.5, P['depth'] / 2.0), bd, (sx0 + rx0) / 2.0 - 3, top + 2, (sx0 - rx0) / 2.0 + 6, P['depth'] / 2.0 + 3)
    c.sphere(c.ellipse(sx0, top + P['hump_r'][1], P['hump_r'][0], P['hump_r'][1]), bd, sx0 - 2, top + 1.5, P['hump_r'][0] + 2, P['hump_r'][1] + 1.5)
    c.sphere(c.ellipse(rx0, rtop + P['rump_r'][1], P['rump_r'][0], P['rump_r'][1]), bd, rx0 - 1.5, rtop + 1.0, P['rump_r'][0] + 1.5, P['rump_r'][1] + 1.5)
    c.sphere(c.ellipse(sx0 - 2.0, belly - 1.0, 4.0, 1.2) & (c.m == bd), bl, sx0 - 3, belly - 3, 5, 3, amb=0.4)
    if f.get('spots'):
        sp_ = c.mat(f['spots'], 1, 1)
        for (dx_, dy_) in ((-6, 3), (-2, 2), (2, 3.5), (-4, 6), (1, 6.5), (5, 5)):
            c.fill(c.ellipse((sx0 + rx0) / 2.0 + dx_, top + dy_, 1.2, 0.9) & (c.m == bd), sp_, 0.4)
    if f.get('saddle'):
        sd = c.mat(f['saddle'], 2); c.sphere(c.ellipse((sx0 + rx0) / 2.0, top + 3.2, (sx0 - rx0) / 2.0 + 1.5, 2.6) & (c.m == bd), sd, (sx0 + rx0) / 2.0 - 2, top + 1, 9, 4)
    leg(c, bd, hf, fl_x, nf, lift[0], False, True); leg(c, bd, hf, hl_x, nb, lift[1], False, False)
    layers.append(flat(c))
    # 3. the head: a long cone carried low, the snout disc at its tip (a layer of its own: a line along the jaw and behind the ear)
    c = SC(S, k, 6); bd = c.mat(f['body'], 3, f.get('first')); bl = c.mat(f['belly'], 2); ac = c.mat(f['tusk'], 2, ramp_len(f['tusk']) - 3); dk = c.mat(f['dark'], 2)
    hx, hy = sx0 + P['head'][0] + head[0], top + P['head'][1] + head[1]        # the crown, behind the ears
    sl = P['snout_len']; tipx = hx + sl; tipy = hy + P['snout_drop']; J = P['jaw'] + (1.0 if mouth else 0)
    hm = c.poly([(hx - 3.5, hy - 1.2), (hx + 2.0, hy - 0.8), (tipx - 1.2, tipy - 1.9), (tipx + 0.6, tipy - 1.5), (tipx + 0.6, tipy + 1.6),
                 (tipx - 2.4, tipy + 2.6), (hx + 2.0, hy + J + 1.6), (hx - 4.0, hy + J + 2.4)])
    c.sphere(hm, bd, hx, hy - 1.0, sl * 0.75, 6.5)
    c.sphere(c.ellipse(hx + 1.6, hy + J - 0.2, 3.4, 1.8) & hm, bl, hx + 1, hy + J - 1.2, 4, 2.5, amb=0.4)     # a pale cheek over the jaw
    dsc = c.mat(f['disc'], 2)
    c.sphere(c.ellipse(tipx + 0.4, tipy + 0.2, 1.0, 1.7), dsc, tipx, tipy - 0.5, 1.6, 2.0, amb=0.4)
    c.put(tipx + 0.8, tipy, PAL.col('ink', 2))
    if mouth:
        mo = c.mat('berry', 1, 1); c.fill(c.poly([(hx + 3.0, hy + J - 0.6), (tipx - 1.8, tipy + 1.6), (tipx - 2.6, tipy + 2.6), (hx + 3.2, hy + J + 0.6)]), mo, 0.3)
    # tusks from the lower jaw, curving up and back
    for (tx0, ty0, tx1, ty1) in P['tusks']:
        pts = curve_pts([(c.X(hx + tx0), c.Y(hy + ty0)), (c.X(hx + (tx0 + tx1) / 2.0 + 0.8), c.Y(hy + (ty0 + ty1) / 2.0)), (c.X(hx + tx1), c.Y(hy + ty1))])
        for i, (x, y) in enumerate(pts):
            for dd in range(max(1, int(round(c.k * (2 if i < len(pts) - 2 else 1))))):
                if 0 <= x + dd < c.w and 0 <= y < c.h: c.m[y, x + dd] = ac; c.l[y, x + dd] = 0.75 - 0.2 * (i / max(1, len(pts) - 1)) + (0.1 if dd == 0 else 0)
    # the ear: small, pointed, upright behind the eye (laid back when hurt or gathering)
    ex0 = hx - 1.5
    if ears_back: em = c.poly([(ex0 - 2.0, hy - 0.4), (ex0 - 5.2, hy - 1.8), (ex0 + 0.8, hy - 1.6)])
    elif P.get('floppy'): em = c.poly([(ex0 - 1.6, hy - 0.8), (ex0 + 2.6, hy - 2.6), (ex0 + 3.6, hy + 0.8), (ex0 + 1.2, hy - 0.2)])
    else: em = c.poly([(ex0 - 2.0, hy - 0.4), (ex0 - 0.8, hy - P['ear']), (ex0 + 1.8, hy - 0.8)])
    c.face(em, bd, (-0.4, -0.6, 0.6), amb=0.32)
    if not ears_back and not P.get('floppy'): c.fill(em & c.ellipse(ex0 - 0.6, hy - P['ear'] + 1.4, 0.9, 1.4), dk, 0.4)
    # the eye: small, high on the head
    ex_, ey_ = hx + 2.2, hy + 0.6
    if squint: c.put(ex_ - 1, ey_ + 1, PAL.col('ink', 1)); c.put(ex_, ey_ + 1, PAL.col('ink', 1))
    else:
        c.put(ex_, ey_, PAL.col(*f['eye'])); c.put(ex_ - 1, ey_, PAL.col(*f['eye']) if f['eye'][0] != 'ink' else PAL.col('ink', 2))
        c.put(ex_ - 1, ey_ - 1, PAL.col('ink', 1)); c.put(ex_, ey_ - 1, PAL.col('ink', 1)); c.put(ex_ + 1, ey_ - 1, PAL.col('ink', 1))       # a heavy brow
    # the ridge along the spine
    rid = f.get('ridge')
    if rid:
        rm = c.mat(rid, 2, f.get('ridge_first'))
        n = P['ridge_n']; x0, x1 = hx - 1.0, sx0 - P['ridge_back']
        for i in range(n):
            t_ = i / max(1, n - 1); x = x0 + (x1 - x0) * t_; base_y = (hy - 0.6) + (top - (hy - 0.6)) * min(1, t_ * 2.2) + (rtop - top) * max(0, t_ - 0.45) * 0.9
            h_ = P['ridge_h'] * (1.0 - 0.45 * abs(t_ - 0.35))
            lean = P.get('ridge_lean', -1.2)
            c.face(c.poly([(x - 1.4, base_y + 1.2), (x + lean, base_y - h_), (x + 1.5, base_y + 1.2)]), rm, (-0.5, -0.7, 0.5), amb=0.35 + 0.15 * (i % 2))
        for (bi, col) in P.get('buds', ()):                    # thistle flowers among the leaves
            t_ = bi / max(1, n - 1); x = x0 + (x1 - x0) * t_; base_y = (hy - 0.6) + (top - (hy - 0.6)) * min(1, t_ * 2.2)
            bm = c.mat(f.get('bud', col), 2); c.sphere(c.ellipse(x - 0.4, base_y - P['ridge_h'] + 0.4, 1.2, 1.1), bm, x - 0.8, base_y - P['ridge_h'], 1.6, 1.6, amb=0.4)
    for dec in ('crystals', 'fins', 'spikes'):
        if f.get(dec):
            dm = c.mat(f[dec], 2)
            for (dx_, h_) in ((-7, 3), (-3, 4), (1, 4)):
                xx = sx0 + dx_; yy = top + 1.2 + max(0, -dx_ - 3) * 0.35
                pts = [(xx - 1.4, yy), (xx + (0.8 if dec == 'fins' else 0), yy - h_), (xx + (1.8 if dec == 'fins' else 1.4), yy)]
                c.face(c.poly(pts), dm, (-0.5, -0.7, 0.5), amb=0.4)
    if f.get('horns'):
        hm2 = c.mat(f['horns'], 2)
        c.face(c.poly([(hx + 0.2, hy - 0.4), (hx - 0.8, hy - 3.6), (hx + 1.6, hy - 0.6)]), hm2, (-0.5, -0.5, 0.7), amb=0.5)
    layers.append(flat(c, noline=c.poly([(0, 0), (hx - 0.5, 0), (hx - 0.5, hy + 2.0), (hx + 1.5, S), (0, S)])))      # the back of the head grows out of the neck: no line there
    return compose(layers)


def front(f, P, k=1.0, step=0):
    """Toward you: the head fills the middle, the snout disc with its two nostrils at the front, a tusk curving up either side of it;
    the shoulders and front legs behind, the ridge rising over the crown."""
    c = SC(S, k, 4); bd = c.mat(f['body'], 3, f.get('first')); bl = c.mat(f['belly'], 2); hf = c.mat(f['hoof'], 2)
    ac = c.mat(f['tusk'], 2, ramp_len(f['tusk']) - 3); dk = c.mat(f['dark'], 2); dsc = c.mat(f['disc'], 2)
    mid = 24; W2 = P['fw']; lw = P['leg_w']; hy = P['fhead_y']
    for kk, lx in enumerate((mid - W2 + 1.0, mid + W2 - 1.0)):                     # hind legs, outside and behind
        up = 1 if kk != step % 2 else 0
        m = limb(c, [(lx, 39), (lx, G - up)], [lw + 0.4, lw], bd, far=True); c.fill(m & c.rect(0, G - 1 - up, S, S), hf, 0.24)
    c.sphere(c.ellipse(mid, 36, W2 + 0.5, 5.6), bd, mid - 2, 33, W2 + 2, 6.5)                               # shoulders
    for kk, lx in enumerate((mid - W2 + 3.2, mid + W2 - 3.2)):
        up = 1 if kk == step % 2 else 0
        m = limb(c, [(lx, 38), (lx, G - up)], [lw + 0.8, lw + 0.2], bd); c.fill(m & c.rect(0, G - 1 - up, S, S), hf, 0.42)
    rid = f.get('ridge')
    if rid:
        rm = c.mat(rid, 2, f.get('ridge_first'))
        for i, (dx_, h_) in enumerate(((-2.6, P['ridge_h'] - 1), (0, P['ridge_h'] + 0.4), (2.6, P['ridge_h'] - 1))):
            c.face(c.poly([(mid + dx_ - 1.6, hy - 2.4), (mid + dx_ + (-0.6 if dx_ < 0 else 0.6), hy - 2.4 - h_), (mid + dx_ + 1.6, hy - 2.4)]), rm, (-0.5, -0.7, 0.5), amb=0.35 + 0.15 * (i % 2))
    hr = P['fhead']
    hmask = c.ellipse(mid, hy - 0.6, hr[0], hr[1] - 0.6) | c.poly([(mid - hr[0] + 0.6, hy), (mid + hr[0] - 0.6, hy), (mid + 3.0, hy + 4.6), (mid - 3.0, hy + 4.6)])
    c.sphere(hmask, bd, mid - 1.5, hy - 2, hr[0] + 1, hr[1] + 2)
    c.sphere((c.ellipse(mid - 3.4, hy + 1.8, 1.8, 1.4) | c.ellipse(mid + 3.4, hy + 1.8, 1.8, 1.4)) & hmask, bl, mid, hy + 1, 5, 3, amb=0.4)
    for sgn in (-1, 1):                                                          # ears
        ex = mid + sgn * (hr[0] - 1.0)
        em = c.poly([(ex - 1.4 * sgn, hy - hr[1] + 1.4), (ex + 0.8 * sgn, hy - hr[1] - P['ear'] + 1.4), (ex + 1.4 * sgn, hy - hr[1] + 2.6)]) if not P.get('floppy') else \
             c.poly([(ex - 1.0 * sgn, hy - hr[1] + 1.2), (ex + 2.6 * sgn, hy - hr[1] + 1.8), (ex + 2.0 * sgn, hy - hr[1] + 4.0)])
        c.face(em, bd, (-0.3 * sgn, -0.6, 0.7), amb=0.3)
    c.sphere(c.ellipse(mid, hy + 3.4, 2.4, 1.8), dsc, mid - 0.6, hy + 2.6, 2.6, 2.2, amb=0.4)                  # the snout disc
    c.put(mid - 1.4, hy + 3.2, PAL.col('ink', 2)); c.put(mid + 0.6, hy + 3.2, PAL.col('ink', 2))
    for sgn in (-1, 1):                                                          # tusks either side of the disc, curving up
        for i, (dx_, dy_) in enumerate(((2.8, 4.2), (3.4, 3.2), (3.6, 2.2))):
            c.put(mid + sgn * dx_ - (1 if sgn < 0 else 0), hy + dy_, PAL.col(f['tusk'], -1 - (i == 0)))
        if P.get('four_tusks'): c.put(mid + sgn * 3.8 - (1 if sgn < 0 else 0), hy + 0.4, PAL.col(f['tusk'], -1))
    for sgn in (-1, 1):
        c.put(mid + sgn * 2.6 - (1 if sgn < 0 else 0), hy - 0.6, PAL.col(*f['eye']))
        c.put(mid + sgn * 2.6 - (1 if sgn < 0 else 0) - sgn, hy - 1.6, PAL.col('ink', 1)); c.put(mid + sgn * 2.6 - (1 if sgn < 0 else 0), hy - 1.6, PAL.col('ink', 1))
    if f.get('horns'):
        hm2 = c.mat(f['horns'], 2)
        for sgn in (-1, 1): c.face(c.poly([(mid + sgn * 1.4 - 1, hy - hr[1] + 1.4), (mid + sgn * 1.8, hy - hr[1] - 2.0), (mid + sgn * 1.4 + 1, hy - hr[1] + 1.4)]), hm2, (-0.5, -0.5, 0.7), amb=0.5)
    return finish(c)


def back(f, P, k=1.0, step=0):
    """Going away: the rump and the hind legs, the tail with its tuft, the hump and the ridge above, the ears behind."""
    c = SC(S, k, 5); bd = c.mat(f['body'], 3, f.get('first')); hf = c.mat(f['hoof'], 2); dk = c.mat(f['dark'], 2)
    mid = 24; W2 = P['fw']; lw = P['leg_w']; hy = P['fhead_y'] - 1
    hr = P['fhead']
    c.sphere(c.ellipse(mid, hy + 0.5, hr[0] - 0.4, hr[1] - 0.4), bd, mid - 1.5, hy - 1, hr[0] + 1, hr[1] + 1)
    for sgn in (-1, 1):
        ex = mid + sgn * (hr[0] - 1.0)
        em = c.poly([(ex - 1.4 * sgn, hy - hr[1] + 1.6), (ex + 0.8 * sgn, hy - hr[1] - P['ear'] + 1.6), (ex + 1.4 * sgn, hy - hr[1] + 2.8)])
        c.face(em, bd, (-0.3 * sgn, -0.6, 0.7), amb=0.3)
    for kk, lx in enumerate((mid - W2 + 2.4, mid + W2 - 2.4)):                     # front legs, mostly hidden
        up = 1 if kk == step % 2 else 0
        m = limb(c, [(lx, 39), (lx, G - up)], [lw, lw], bd, far=True); c.fill(m & c.rect(0, G - 1 - up, S, S), hf, 0.24)
    c.sphere(c.ellipse(mid, 35, W2 + 0.5, 6.2), bd, mid - 2.5, 32, W2 + 3, 7.5)                                # hump and back
    c.sphere(c.ellipse(mid, 37.5, W2 - 0.8, 4.4), bd, mid - 2, 35, W2 + 1, 5.5)                                # the rump
    rid = f.get('ridge')
    if rid:
        rm = c.mat(rid, 2, f.get('ridge_first'))
        for i, (dx_, dy_, h_) in enumerate(((-1.8, 30.6, P['ridge_h'] - 1.0), (1.8, 30.6, P['ridge_h'] - 1.0), (0, 32.4, P['ridge_h'] - 0.4))):
            c.face(c.poly([(mid + dx_ - 1.5, dy_), (mid + dx_ * 1.2, dy_ - h_), (mid + dx_ + 1.5, dy_)]), rm, (-0.5, -0.7, 0.5), amb=0.35 + 0.15 * (i % 2))
    for kk, lx in enumerate((mid - W2 + 2.6, mid + W2 - 2.6)):
        up = 1 if kk == step % 2 else 0
        m = limb(c, [(lx, 38), (lx, G - up)], [lw + 1.4, lw + 0.2], bd); c.fill(m & c.rect(0, G - 1 - up, S, S), hf, 0.42)
    sw = 1 if step % 2 else -1                                                   # the tail and its tuft
    for i in range(5): c.px(mid + sw * (i // 2) * 0.5 - 0.5, 35.5 + i, bd, 0.3)
    c.sphere(c.ellipse(mid + sw * 1.2 - 0.3, 41.0, 1.2, 1.5), dk, mid + sw, 40.5, 1.8, 1.8, amb=0.3)
    return finish(c)


def frames(f, P, k=1.0):
    S_ = lambda **kw: side(f, P, k, **kw)
    return [
        S_(legs=((1, -1), (-1, 1)), tail=0.1),
        S_(head=(0, 1), body=(0, 0), legs=((1, -1), (-1, 1)), tail=0.4),
        S_(legs=((3, -3), (-2, 2)), tail=0.1),
        S_(body=(0, -1), legs=((0, 1), (1, -1)), lift=(0, 2, 2, 0), tail=0.3),
        S_(legs=((-2, 3), (3, -3)), tail=0.1),
        S_(body=(0, -1), legs=((1, -1), (0, 1)), lift=(2, 0, 0, 2), tail=0.3),
        S_(body=(-2, 0), head=(0, 2), legs=((3, 1), (2, 2)), tail=0.5, crouch=1, ears_back=True),           # 6 wind-up: head down, weight back
        S_(body=(2, 0), head=(2, 1), legs=((4, -4), (3, -3)), lift=(1, 0, 1, 0), tail=-0.2, mouth=True, stretch=1),      # 7 strike: the rush, tusks forward
        S_(body=(-2, 0), head=(-1, -1), legs=((-1, 2), (1, 1)), tail=0.8, ears_back=True, squint=True),       # 8 hurt
        S_(body=(-3, 0), head=(0, 3), legs=((4, 2), (3, 2)), tail=0.6, crouch=2, ears_back=True),             # 9 deep wind-up: pawing, head to the ground
        S_(body=(1, 0), head=(1, 1), legs=((2, -2), (2, -2)), tail=0.0, stretch=1),                           # 10 follow-through
        front(f, P, k, 0), front(f, P, k, 1), back(f, P, k, 0), back(f, P, k, 1),
    ]


THISTLE = dict(shoulder=(27.5, 31.0), rump=(15.0, 34.0), hump_r=(6.6, 5.8), rump_r=(4.8, 4.6), depth=10.5, belly_y=40.5, leg_w=2.4,
               head=(3.4, 2.2), snout_len=9.6, snout_drop=3.6, jaw=5.4, ear=4.4, tusks=((7.6, 5.8, 6.6, 2.4),),
               ridge_n=7, ridge_h=3.4, ridge_back=9, buds=((1, 'petal_violet'), (4, 'petal_violet')), fw=6.8, fhead_y=33.5, fhead=(5.4, 4.6))
HARVEST = dict(shoulder=(27.5, 31.5), rump=(15.0, 34.5), hump_r=(6.4, 5.6), rump_r=(4.6, 4.4), depth=10.0, belly_y=40.5, leg_w=2.4,
               head=(3.2, 2.2), snout_len=9.8, snout_drop=3.6, jaw=5.4, ear=3.0, floppy=True, tusks=((7.6, 5.8, 6.8, 2.6),),
               ridge_n=7, ridge_h=2.6, ridge_back=6, ridge_lean=-1.8, fw=6.6, fhead_y=34.0, fhead=(5.2, 4.4))
MAULER = dict(shoulder=(27.0, 28.5), rump=(14.0, 33.0), hump_r=(7.6, 7.0), rump_r=(4.6, 4.6), depth=12.0, belly_y=40.5, leg_w=2.8,
              head=(3.8, 3.0), snout_len=10.2, snout_drop=4.0, jaw=6.0, ear=4.6, eye_h=1, tusks=((7.4, 6.4, 4.8, 0.8), (8.8, 6.2, 10.6, 5.2)),
              four_tusks=True, ridge_n=8, ridge_h=4.6, ridge_back=12, ridge_lean=-2.0, fw=7.6, fhead_y=32.5, fhead=(5.8, 5.0))

THISTLE_FORMS = [
    {'name': 'common', 'body': 'hair_brown', 'belly': 'cloth_brown', 'hoof': 'bark_dark', 'tusk': 'salt', 'dark': 'soil', 'disc': 'clay', 'eye': ('ink', 0), 'ridge': 'leaf', 'first': 1},
    {'name': 'Wildmark', 'body': 'mud', 'first': 4, 'belly': 'grass_autumn', 'hoof': 'bark_dark', 'tusk': 'salt', 'dark': 'soil', 'disc': 'clay', 'eye': ('ink', 0), 'ridge': 'leaf', 'spots': 'mud'},
    {'name': 'Dusk', 'body': 'obsidian', 'belly': 'ui_slate', 'hoof': 'coal', 'tusk': 'salt', 'dark': 'coal', 'disc': 'cloth_purple', 'eye': ('petal_yellow', 2), 'ridge': 'magic_pink', 'bud': 'magic_teal'},
    {'name': 'Frost', 'body': 'ice', 'belly': 'snow', 'hoof': 'slate', 'tusk': 'foam', 'dark': 'slate', 'disc': 'slate', 'eye': ('cloth_navy', 0), 'ridge': 'crystal_blue', 'bud': 'snow'},
    {'name': 'Gilded', 'body': 'gold', 'belly': 'petal_yellow', 'hoof': 'brass', 'tusk': 'salt', 'dark': 'brass', 'disc': 'brass', 'eye': ('ink', 0), 'ridge': 'salt', 'bud': 'petal_white', 'horns': 'marble'},
]
HARVEST_FORMS = [
    {'name': 'common', 'body': 'wood', 'belly': 'cloth_brown', 'hoof': 'bark_dark', 'tusk': 'salt', 'dark': 'bark_dark', 'disc': 'clay', 'eye': ('ink', 0), 'ridge': 'hair_brown', 'ridge_first': 1, 'saddle': 'hair_brown'},
    {'name': 'Wildmark', 'body': 'grass_autumn', 'first': 3, 'belly': 'stone_warm', 'hoof': 'bark_dark', 'tusk': 'salt', 'dark': 'bark_dark', 'disc': 'clay', 'eye': ('ink', 0), 'ridge': 'soil', 'spots': 'mud'},
    {'name': 'Dusk', 'body': 'obsidian', 'belly': 'ui_slate', 'hoof': 'coal', 'tusk': 'salt', 'dark': 'coal', 'disc': 'cloth_purple', 'eye': ('petal_yellow', 2), 'ridge': 'petal_blue', 'ridge_first': 1},
    {'name': 'Bloom', 'body': 'cloth_pink', 'belly': 'petal_white', 'hoof': 'leather', 'tusk': 'salt', 'dark': 'berry', 'disc': 'berry', 'eye': ('ink', 0), 'ridge': 'leaf', 'ridge_first': 2},
    {'name': 'Gilded', 'body': 'gold', 'belly': 'petal_yellow', 'hoof': 'brass', 'tusk': 'salt', 'dark': 'brass', 'disc': 'brass', 'eye': ('ink', 0), 'ridge': 'salt', 'horns': 'marble'},
]
MAULER_FORMS = [
    {'name': 'enemy', 'body': 'basalt', 'first': 2, 'belly': 'neutral', 'hoof': 'coal', 'tusk': 'salt', 'dark': 'coal', 'disc': 'berry', 'eye': ('magic_red', 2), 'ridge': 'cloth_red', 'ridge_first': 1},
]
SPECIES = {'thistle_boar': (THISTLE, THISTLE_FORMS), 'harvest_boar': (HARVEST, HARVEST_FORMS), 'foe_mauler': (MAULER, MAULER_FORMS)}


def rows(sid, k=1.0):
    P_, forms = SPECIES[sid]; return [frames(f, P_, k) for f in forms]


if __name__ == '__main__':
    import sys
    for sid in (sys.argv[1:] or SPECIES):
        rs = rows(sid)
        sheet([(n, im) for n, im in zip(FRAME_NAMES, rs[0])], os.path.join(PREVIEW, '%s_frames.png' % sid), scale=4, cols=8, bg=PAL.col('grass_meadow', 4), title=sid)
        sheet([(f['name'], fr[0]) for f, fr in zip(SPECIES[sid][1], rs)], os.path.join(PREVIEW, '%s_forms.png' % sid), scale=4, cols=5, bg=PAL.col('grass_meadow', 4), title=sid)
        rep = check_frames(sid, rs); b = used_box([im for fr in rs for im in fr[:6]])
        print(sid, 'pass', sum(r['pass'] for r in rep), '/', len(rep), 'box', b, 'field k', field_k(b))
        for r in rep:
            if not r['pass']: print(report_line(r))
