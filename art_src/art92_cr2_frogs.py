# 0.92.0 (cr2): the Tidelands' toads, 48 px frames: the Bog Toad (Mirefen), the Veil Toad (Sporehollow) and the Bog Gulper (Mirefen's
# greater monster, an enemy: one row).
# BOG TOAD: squat and wide, wider than tall, no neck: the head is the front of the body. A very wide mouth. Two eyes that BULGE up from
#   the top of the head. A pale throat sac under the chin (it sings: the idle breath swells it). Warty: dark spots over the back. Short
#   FORE legs, elbows out, hands turned in. Big HIND legs folded beside the body: the thigh runs forward to a knee beside the belly, the
#   shin folds back to the heel, a long flat foot points forward on the ground. Pale belly. Four legs, two eyes, no tail.
# VEIL TOAD: a toad in every part, smaller, violet, its warts glowing teal; a lacy VEIL, a pale scalloped skirt of skin, hangs all the
#   way round its body at its widest; TWO small mushrooms grow on its back, rooted there. It spits.
# BOG GULPER: a toad that is all mouth. The mouth splits the whole front from side to side and is held OPEN: the upper jaw a wide flat
#   lid with two small eyes bulging on top, far apart; the lower jaw a deep sack like a pelican's; inside dark red with a thick tongue;
#   a row of small blunt teeth along both rims. Short fore legs braced under the jaw, elbows out; big hind legs folded beside the body,
#   long feet forward. No neck, no tail. Dark slate skin with red warts (its warm accent, and the mouth).
# Frames as Creature reads them: 0-1 idle (the throat swells), 2-5 a hop (gather, push off, in the air, land), 6 wind-up (crouches),
# 7 strike (the leap or the spit, mouth open), 8 hurt (flinches, eyes shut), 9 deep wind-up, 10 follow-through (lands), 11-12 toward
# you, 13-14 away. Side frames face right.
from art92_cr2_rig import *

S = 48; G = 45


def foot(c, heel, toe, mat, w=1.6, far=False, toes=3):
    """A long flat foot from heel to toe along the ground, its toes spread a little at the tip."""
    m = limb(c, [heel, toe], [w + 0.4, w], mat, far=far)
    for i in range(toes):
        dy = (i - (toes - 1) / 2.0) * 0.9
        m |= limb(c, [toe, (toe[0] + 1.6, toe[1] + dy * 0.4 - 0.2)], [1.0, 1.0], mat, far=far)
    return m


def hind_leg(c, hip, P, mat, pose, base, far=False, dx=0.0):
    """The big hind leg, from the hip. 'sit': folded flat (the thigh forward to a knee by the belly, the shin back to the heel, the long
    foot forward along the ground); 'gather': folded tighter; 'push': opening (the knee swings back, the foot pushes off behind);
    'air': stretched out behind; 'land': folding again."""
    tw = P['thigh']; hx, hy = hip; fl = P['foot']
    if pose == 'sit':
        knee = (hx + P['knee'][0] + dx, hy + P['knee'][1]); heel = (hx - 1.6 + dx, base - 1.6); toe = (heel[0] + fl, base - 1.0)
    elif pose == 'gather':
        knee = (hx + P['knee'][0] + 0.6 + dx, hy + P['knee'][1] - 0.6); heel = (hx - 2.2 + dx, base - 1.6); toe = (heel[0] + fl - 0.4, base - 1.0)
    elif pose == 'push':
        knee = (hx - 2.6 + dx, hy + 3.4); heel = (hx - 6.4 + dx, base - 2.0); toe = (heel[0] - 2.6, base - 1.0)
    elif pose == 'air':
        knee = (hx - 4.4 + dx, hy + 1.6); heel = (hx - 9.0 + dx, hy + 2.8); toe = (heel[0] - 4.2, hy + 3.8)
    else:   # land
        knee = (hx + 1.6 + dx, hy + 3.2); heel = (hx - 3.6 + dx, base - 2.2); toe = (heel[0] + fl - 1.6, base - 1.4)
    m = limb(c, [hip, knee], [tw, tw - 1.2], mat, far=far, shade='cyl')
    m |= limb(c, [knee, heel], [tw - 2.0, tw - 2.6], mat, far=far)
    m |= foot(c, heel, toe, mat, P['foot_w'], far=far) if toe[0] >= heel[0] else limb(c, [heel, toe], [P['foot_w'] + 0.4, P['foot_w']], mat, far=far)
    return m


def fore_leg(c, sh, hand, mat, far=False, w=2.2):
    """A short fore leg, the elbow out (bent back a little in profile), the hand flat with its fingers turned forward."""
    el = ((sh[0] + hand[0]) / 2.0 - 1.0, (sh[1] + hand[1]) / 2.0 + 0.4)
    m = limb(c, [sh, el, hand], [w + 0.6, w, w - 0.2], mat, far=far)
    m |= limb(c, [hand, (hand[0] + 2.0, hand[1] + 0.2)], [1.2, 1.0], mat, far=far)
    return m


def toad_side(f, P, k=1.0, body=(0, 0), crouch=0.0, tilt=0.0, legs='sit', fore='down', mouth=0.0, throat=0.0, squint=False, lift=0.0):
    """A toad sitting propped on its fore legs, the head higher than the rump. tilt: nose up (+) or down (-), in px. lift: the whole
    toad off the ground (a hop). legs: the hind legs' pose; fore: 'down' (planted), 'reach' (stretched forward and down), 'up' (tucked)."""
    bx, by = body[0], body[1] + crouch - lift
    cx = P['cx'] + bx; base = G + by; ground = G
    RX, RY = P['rear']; HX, HY = P['head']
    rear = (cx - P['len'] * 0.18, base - RY - 0.4)                   # the rump and belly, low at the back
    head = (cx + P['len'] * 0.26, base - RY - P['rise'] - tilt)        # the head and shoulders, propped higher
    hip = (rear[0] - RX * 0.28, rear[1] + 0.6 + tilt * 0.2)
    sh = (head[0] + HX * 0.08, head[1] + HY * 0.6)
    layers = []
    # 1. the far legs, a step darker
    c0 = SC(S, k, 2); bd0 = c0.mat(f['body'], 3, f.get('first'))
    hind_leg(c0, (hip[0] + 1.6, hip[1] - 0.6), P, bd0, legs, ground, far=True, dx=1.4)
    if fore == 'down': fh = (sh[0] + 2.6, ground - 1.0)
    elif fore == 'reach': fh = (sh[0] + 5.0, min(ground - 1.0, sh[1] + 6.0))
    else: fh = (sh[0] + 2.4, sh[1] + 3.8)
    fore_leg(c0, (sh[0] + 1.2, sh[1] - 0.4), fh, bd0, far=True)
    layers.append(flat(c0))
    # 2. the body and head
    c = SC(S, k, 4)
    bd = c.mat(f['body'], 4, f.get('first')); bl = c.mat(f['belly'], 2, f.get('belly_first', ramp_len(f['belly']) - 3))
    bm = c.ellipse(rear[0], rear[1], RX, RY) | c.ellipse(head[0], head[1], HX, HY)
    bm |= c.poly([(rear[0] - RX * 0.2, rear[1] - RY + 0.2), (head[0] - HX * 0.3, head[1] - HY + 0.2), (head[0] + HX * 0.2, head[1] + HY * 0.8), (rear[0] + RX * 0.4, rear[1] + RY - 0.4)])
    bm &= c.rect(0, 0, S, ground)                                        # crouched, the belly presses on the ground, never through it
    c.sphere(bm, bd, rear[0] - 1.0, head[1] - HY - 1.5, P['len'] * 0.7, RY * 1.9, amb=0.2)
    # the pale belly: the underside, rising toward the chin
    under = c.poly([(rear[0] - RX * 0.6, rear[1] + RY * 0.6), (head[0] - HX * 0.2, head[1] + HY * 0.55), (head[0] + HX * 0.9, head[1] + HY * 0.6), (head[0] - HX * 0.4, base + 1), (rear[0] - RX, base + 1)])
    c.sphere(under & bm, bl, rear[0], rear[1] - RY, P['len'] * 0.6, RY * 2.0, amb=0.5)
    th = c.ellipse(head[0] + HX * 0.42, head[1] + HY * 0.72 + throat * 0.6, 2.0 + throat * 1.0, 1.1 + throat * 1.3)
    c.sphere(th, bl, head[0] - 0.4, head[1] + HY * 0.2, 4.0 + throat, 3.0 + throat, amb=0.55)
    if f.get('warts'):                                                   # warts: dark spots over the back, placed
        wt = c.mat(f['warts'], 1, f.get('wart_first', 1))
        for (wx, wy, r) in P['warts']:
            t = (wx + P['len'] * 0.5) / P['len']; yy = rear[1] + (head[1] - rear[1]) * t
            c.fill(c.ellipse(cx + wx, yy + wy, r, r * 0.8) & bm & ~under, wt, f.get('wart_lit', 0.5))
    if f.get('stripes'):
        sd = c.mat(f['stripes'], 1, f.get('stripe_first', 1))
        for i in range(3):
            x0 = rear[0] - RX * 0.5 + i * 3.6; t = (x0 - rear[0] + RX) / (P['len']); yt = rear[1] - RY + (head[1] - HY - rear[1] + RY) * t
            c.fill(c.poly([(x0, yt - 0.5), (x0 + 1.6, yt - 0.6), (x0 + 0.6, yt + 4.4), (x0 - 0.8, yt + 4.2)]) & bm & ~under, sd, 0.45)
    # the eye: a bump on top of the head, a gold iris with a dark bar of a pupil (shut: a dark slit)
    eb = (head[0] + P['eye'][0], head[1] - HY + P['eye'][1])
    c.sphere(c.ellipse(eb[0], eb[1], P['bump'], P['bump'] * 0.85), bd, eb[0] - 1, eb[1] - 1.4, P['bump'] + 1, P['bump'] + 1, amb=0.35)
    ex, ey = int(math.floor(eb[0] - 0.8)), int(math.floor(eb[1] - 1.2))
    if squint:
        for dx in (-1, 0, 1, 2): c.put(ex + dx, ey + 1, PAL.col('ink', 1))
    else:                                                                # a big round eye: a gold ring round a dark bar, a glint
        ir = PAL.col(*f['eye'])
        for (dx, dy) in ((0, 0), (1, 0), (2, 0), (0, 2), (1, 2), (2, 2), (2, 1)): c.put(ex + dx, ey + dy, ir)
        for dx in (0, 1): c.put(ex + dx, ey + 1, PAL.col('ink', 0))
        c.put(ex + 2, ey, PAL.col(*f.get('glint', ('foam', 2))))
    # the mouth: a long dark line from the snout back under the eye, its corner turned down; open, a dark gape and a pink tongue
    snout = (head[0] + HX - 0.4, head[1] + 0.4)
    if mouth <= 0.0:
        corner = (head[0] - HX * 0.45, head[1] + 1.6)
        for (x, y) in line_pts(c.X(snout[0]), c.Y(snout[1]), c.X(corner[0]), c.Y(corner[1] - 0.6)): Canvas.put(c, x, y, PAL.col('ink', 1))
        Canvas.put(c, int(c.X(corner[0])), int(c.Y(corner[1])), PAL.col('ink', 1))
    else:
        gm = c.poly([(snout[0] + 1.0, snout[1] - 1.8 * mouth), (head[0] - HX * 0.4, head[1] + 1.2), (snout[0] + 0.4, snout[1] + 2.8 * mouth)])
        c.fill(gm, c.mat('cloth_red', 2, 0), 0.25)
        c.fill(c.ellipse(snout[0] - 1.6, snout[1] + 1.4 * mouth, 1.8, 0.9) & gm, c.mat('berry', 2, 2), 0.6)
    if f.get('spikes'):                                                  # Ember: short spikes down the back
        sp = c.mat(f['spikes'], 2)
        for (sx_, hh) in P['spines']:
            t = (sx_ + P['len'] * 0.5) / P['len']; yy = rear[1] - RY + (head[1] - HY - rear[1] + RY) * t + 0.8
            c.face(c.poly([(cx + sx_ - 1.2, yy + 1.2), (cx + sx_ - 0.4, yy - hh), (cx + sx_ + 1.2, yy + 1.2)]), sp, (-0.5, -0.7, 0.5), amb=0.4)
    if f.get('horns'):                                                   # Gilded: a short pale horn behind each eye bump
        hn = c.mat(f['horns'], 2); hx = eb[0] - 2.6; hy = eb[1] + 0.4
        c.face(c.poly([(hx - 1.2, hy + 0.8), (hx - 2.6, hy - 3.0), (hx + 0.6, hy + 0.2)]), hn, (-0.5, -0.5, 0.7), amb=0.5)
    layers.append(flat(c))
    # 3. the near legs: the hind leg, then (the Veil Toad's veil hanging over its thigh), then the fore leg in front
    c2 = SC(S, k, 5); bd2 = c2.mat(f['body'], 4, f.get('first'))
    hind_leg(c2, hip, P, bd2, legs, ground)
    layers.append(flat(c2))
    if P.get('veil'):
        cv = SC(S, k, 7); _veil(cv, f, rear, head, RX, RY, HX, HY, P, tilt); layers.append(flat(cv))
    c3 = SC(S, k, 6); bd3 = c3.mat(f['body'], 4, f.get('first'))
    if fore == 'down': nh = (sh[0] + 1.8, ground - 1.0)
    elif fore == 'reach': nh = (sh[0] + 4.0, min(ground - 1.0, sh[1] + 6.0))
    else: nh = (sh[0] + 1.6, sh[1] + 3.6)
    fore_leg(c3, sh, nh, bd3)
    layers.append(flat(c3))
    if P.get('shrooms'): layers.append(_shrooms_layer(f, P, k, rear, head, RX, RY, HY))
    return compose(layers)


def _veil(c, f, rear, head, RX, RY, HX, HY, P, tilt=0.0):
    """The Veil Toad's veil: a pale skirt of skin hanging from round its body at its widest, over its thigh, its hem a row of rounded
    scallops, a row of small holes through it like lace."""
    vl = c.mat(f['veil'], 3, f.get('veil_first', ramp_len(f['veil']) - 4))
    x0 = rear[0] - RX * 0.98; x1 = head[0] + HX * 0.05
    y0 = rear[1] - RY * 0.05; y1 = head[1] + HY * 0.35
    drop = P.get('veil_drop', 4.0); n = 3
    m = c.poly([(x0, y0), (x1, y1), (x1 - 0.6, y1 + drop - 1.6), (x0 + 0.6, y0 + drop - 1.6)])
    for i in range(n):                                       # the hem: rounded scallops, each dipping lower than the gap beside it
        t = (i + 0.5) / n; x = x1 + (x0 - x1) * t; y = y1 + (y0 - y1) * t + drop - 1.4
        m |= c.ellipse(x, y, (x1 - x0) / (2.0 * n) - 0.2, 2.0)
    m &= c.rect(0, 0, c.D, G)
    c.sphere(m, vl, x0 + 1, min(y0, y1) - 4, (x1 - x0) * 0.6, drop + 4, amb=0.3)
    for i in range(n):                                       # the lace: a small hole in each scallop
        t = (i + 0.5) / n; x = x1 + (x0 - x1) * t; y = y1 + (y0 - y1) * t + drop * 0.62
        c.put(x, y, PAL.col(f['veil'], 1))
    return m


def _shrooms_layer(f, P, k, rear, head, RX, RY, HY):
    """Two small mushrooms rooted on the Veil Toad's back."""
    c3 = SC(S, k, 6)
    st = c3.mat(f['stem'], 2, ramp_len(f['stem']) - 3); cp = c3.mat(f['cap'], 3, f.get('cap_first', 1)); gl = c3.mat(f['gill'], 1, 1)
    for (dx_, ht, cr_) in P['shrooms']:
        sx = rear[0] + dx_; t = (sx - rear[0] + RX) / (P['len']); yb = rear[1] - RY + (head[1] - HY - rear[1] + RY) * t + 1.4
        c3.fill(c3.rect(sx - 0.6, yb - ht, sx + 0.7, yb + 1.0), st, 0.62)
        cyy = yb - ht
        capm = c3.ellipse(sx, cyy + 0.2, cr_, cr_ * 0.95) & c3.rect(sx - cr_ - 1, cyy - cr_ - 1, sx + cr_ + 1, cyy + 0.6)
        c3.sphere(capm, cp, sx - cr_ * 0.45, cyy - cr_ * 0.7, cr_ * 1.2, cr_ * 1.0, amb=0.25)
        c3.fill(c3.rect(sx - cr_ + 0.7, cyy, sx + cr_ - 0.5, cyy + 0.9), gl, 0.3)
    return flat(c3)


# ------------------------------------------------------------------ toward you, and away
def toad_front(f, P, k=1.0, step=0, away=False):
    """Toward you: the wide face with an eye bump at each top corner, the long mouth across it, the pale throat, fore legs at the sides
    with the elbows out, the folded hind legs outside them, knees out. Away: the warty back, the eye bumps over it, the hind legs."""
    c = SC(S, k, 4 if not away else 5)
    bd = c.mat(f['body'], 4, f.get('first')); bl = c.mat(f['belly'], 2, f.get('belly_first', ramp_len(f['belly']) - 3))
    mid = P.get('front_mid', 24.0); W2 = P['fw']; lift = 1.0 if step else 0.0; base = G - lift * 0.0      # front_mid: over the middle of its side-on box
    top = base - P['fh']
    # hind legs: the folded thighs at the sides, knees out, the feet forward on the ground
    for s_ in (-1, 1):
        kx = mid + s_ * (W2 + 1.6); ky = base - 4.0 - (0.6 if step and s_ > 0 else 0)
        m = limb(c, [(mid + s_ * (W2 - 2.0), base - 6.0), (kx, ky), (mid + s_ * (W2 - 0.6), base - 1.2)], [P['thigh'] - 0.4, P['thigh'] - 1.2, P['thigh'] - 2.2], bd, far=True, shade='cyl')
        foot(c, (mid + s_ * (W2 - 0.4), base - 1.0), (mid + s_ * (W2 + 2.6), base - 0.8), bd, 1.4, far=True)
    bm = c.ellipse(mid, base - P['fh'] * 0.46, W2, P['fh'] * 0.5)
    c.sphere(bm, bd, mid - W2 * 0.4, top + 1, W2 * 1.2, P['fh'] * 0.9, amb=0.2)
    if not away:
        c.sphere(c.ellipse(mid, base - P['fh'] * 0.12, W2 * 0.42, P['fh'] * 0.16) & bm, bl, mid - 1, base - P['fh'] * 0.3, W2 * 0.7, P['fh'] * 0.4, amb=0.5)
    if f.get('warts') and away:
        wt = c.mat(f['warts'], 1, f.get('wart_first', 1))
        for (wx, wy, r) in P['fwarts']:
            c.fill(c.ellipse(mid + wx, base - P['fh'] * 0.5 + wy, r, r * 0.8) & bm, wt, f.get('wart_lit', 0.5))
    if f.get('stripes') and away:
        sd = c.mat(f['stripes'], 1, f.get('stripe_first', 1))
        for x0 in (mid - 4.4, mid - 0.6, mid + 3.2):
            c.fill(c.rect(x0, top + 1.0, x0 + 1.6, base - P['fh'] * 0.4) & bm, sd, 0.45)
    if f.get('spikes') and away:
        sp = c.mat(f['spikes'], 2)
        for x0 in (mid - 3.0, mid, mid + 3.0):
            c.face(c.poly([(x0 - 1.1, top + 1.6), (x0, top - 1.4), (x0 + 1.1, top + 1.6)]), sp, (-0.5, -0.7, 0.5), amb=0.4)
    # eye bumps at the top corners
    for s_ in (-1, 1):
        ebx = mid + s_ * (W2 - 3.0); eby = top + 1.4
        c.sphere(c.ellipse(ebx, eby, P['bump'], P['bump'] * 0.9), bd, ebx - 1, eby - 1.2, P['bump'] + 1, P['bump'] + 1, amb=0.3)
        if not away:
            ex, ey = int(math.floor(ebx - 0.5)), int(math.floor(eby - 0.4))
            ir = PAL.col(*f['eye'])
            for (dx, dy) in ((0, 0), (1, 0), (0, 1), (1, 1)): c.put(ex + dx, ey + dy, ir)
            c.put(ex + (1 if s_ < 0 else 0), ey + 1, PAL.col('ink', 0)); c.put(ex + (0 if s_ < 0 else 1), ey, PAL.col(*f.get('glint', ('foam', 2))))
    if f.get('horns'):
        hn = c.mat(f['horns'], 2)
        for s_ in (-1, 1):
            hx = mid + s_ * (W2 - 5.4)
            c.face(c.poly([(hx - 1.0, top + 1.6), (hx + s_ * 0.6, top - 2.2), (hx + 1.0, top + 1.6)]), hn, (-0.5, -0.5, 0.7), amb=0.5)
    if not away:
        # the mouth: a long, slightly smiling line across the face
        y = int(math.floor(top + P['fh'] * 0.42))
        for x in range(int(mid - W2 + 3), int(mid + W2 - 2)):
            dy = 0 if abs(x + 0.5 - mid) < W2 - 5 else -1
            Canvas.put(c, int(c.X(x)), int(c.Y(y + dy)), PAL.col('ink', 1))
        th = c.ellipse(mid, top + P['fh'] * 0.58 + (0.4 if step else 0), 2.4 + (0.8 if step else 0), 1.3 + (0.6 if step else 0))
        c.sphere(th, bl, mid - 1, top + P['fh'] * 0.5, 4, 3, amb=0.55)
    # fore legs: elbows out, hands turned in on the ground
    for s_ in (-1, 1):
        shp = (mid + s_ * (W2 - 4.0), base - P['fh'] * 0.36); el = (mid + s_ * (W2 - 1.6), base - 3.0); hd = (mid + s_ * (W2 - 4.2), base - 1.0 - (1.0 if (step and s_ < 0) else 0))
        limb(c, [shp, el, hd], [2.6, 2.2, 2.0], bd, far=away)
        limb(c, [hd, (hd[0] - s_ * 1.8, hd[1] + 0.2)], [1.2, 1.0], bd, far=away)
    layers = [flat(c)]
    if P.get('veil'):                                       # the veil round its body at its widest, its scalloped hem over the legs
        cv = SC(S, k, 7); vl = cv.mat(f['veil'], 3, f.get('veil_first', ramp_len(f['veil']) - 4)); y0 = base - P['fh'] * 0.46; drop = 4.0; n = 5
        vm = cv.rect(mid - W2 - 0.4, y0, mid + W2 + 0.4, y0 + drop - 1.4)
        for i in range(n): vm |= cv.ellipse(mid - W2 + (i + 0.5) * (2 * W2) / n, y0 + drop - 1.4, W2 / n - 0.1, 2.0)
        if not away: vm &= ~cv.ellipse(mid, top + P['fh'] * 0.6, 3.0, 2.0)
        cv.sphere(vm, vl, mid - W2 * 0.5, y0 - 4, W2 * 1.2, drop + 4, amb=0.3)
        for i in range(n): cv.put(mid - W2 + (i + 0.5) * (2 * W2) / n, y0 + drop * 0.62, PAL.col(f['veil'], 1))
        layers.append(flat(cv))
    if P.get('shrooms'):
        # the two mushrooms on its back show over its crown from either side: behind the head seen from the front, in front from behind
        c3 = SC(S, k, 6)
        st = c3.mat(f['stem'], 2, ramp_len(f['stem']) - 3); cp = c3.mat(f['cap'], 3, f.get('cap_first', 1)); gl = c3.mat(f['gill'], 1, 1)
        for (dx_, ht, cr_) in ((-2.6, 2.6, 1.9), (2.8, 3.6, 2.3)):
            sx = mid + dx_; yb = top + 1.2
            c3.fill(c3.rect(sx - 0.6, yb - ht, sx + 0.7, yb + 1.0), st, 0.62)
            cyy = yb - ht
            capm = c3.ellipse(sx, cyy + 0.2, cr_, cr_ * 0.95) & c3.rect(sx - cr_ - 1, cyy - cr_ - 1, sx + cr_ + 1, cyy + 0.6)
            c3.sphere(capm, cp, sx - cr_ * 0.45, cyy - cr_ * 0.7, cr_ * 1.2, cr_ * 1.0, amb=0.25)
            c3.fill(c3.rect(sx - cr_ + 0.7, cyy, sx + cr_ - 0.5, cyy + 0.9), gl, 0.3)
        sl = flat(c3); layers = ([sl] + layers) if not away else (layers + [sl])
    return compose(layers)


def toad_frames(f, P, k=1.0):
    T = lambda **kw: toad_side(f, P, k, **kw)
    atk = P.get('attack', 'leap')
    if atk == 'spit':
        strike = T(body=(1, -1), tilt=2.0, mouth=1.0, throat=1.0, legs='gather')                # rears up, mouth wide: the spit
        follow = T(body=(1, 0), tilt=0.6, mouth=0.4, throat=0.4)
    else:
        strike = T(body=(4, 0), lift=4.0, tilt=1.2, legs='air', fore='reach', mouth=1.0)        # the leap, mouth open
        follow = T(body=(3, 0), lift=1.0, tilt=-0.6, legs='land', fore='down')
    return [
        T(), T(throat=1.0),                                                                    # 0-1 idle: the throat swells
        T(crouch=1.0, tilt=-0.6, legs='gather'),                                               # 2 hop: gathers
        T(body=(1, 0), lift=2.0, tilt=1.6, legs='push', fore='up'),                            # 3 pushes off, nose up
        T(body=(2, 0), lift=4.0, tilt=0.6, legs='air', fore='reach'),                          # 4 in the air
        T(body=(2, 0), lift=1.0, tilt=-1.0, legs='land', fore='down'),                         # 5 lands, front first
        T(body=(-1, 0), crouch=1.5, tilt=-0.4, legs='gather', squint=False),                   # 6 wind-up: crouches
        strike,                                                                                # 7 strike
        T(body=(-2, 0), crouch=0.6, tilt=1.0, squint=True, fore='up'),                         # 8 hurt: flinches back, eyes shut
        T(body=(-2, 0), crouch=2.5, tilt=-1.0, legs='gather'),                                 # 9 deep wind-up
        follow,                                                                                # 10 follow-through
        toad_front(f, P, k, 0), toad_front(f, P, k, 1),
        toad_front(f, P, k, 0, away=True), toad_front(f, P, k, 1, away=True),
    ]


# ------------------------------------------------------------------ the bog gulper: all mouth
def gulper_side(f, P, k=1.0, body=(0, 0), crouch=0.0, lift=0.0, gape=1.0, legs='sit', fore='down', squint=False, tongue=0.0):
    """The upper jaw a wide flat lid (eyes on top), the lower jaw a deep sack; gape opens the mouth (1 = its usual wide open)."""
    bx, by = body[0], body[1] + crouch - lift
    L = P['len']; H = P['h']; cx = P['cx'] + bx; base = G + by; cy = base - H * 0.5
    hip = (cx - L * 0.34, cy + 2.0); sh = (cx + L * 0.12, cy + 4.0)
    layers = []
    c0 = SC(S, k, 2); bd0 = c0.mat(f['body'], 3, f.get('first'))
    hind_leg(c0, (hip[0] + 1.5, hip[1] - 0.5), P, bd0, legs, G, far=True, dx=1.2)
    fore_leg(c0, (sh[0] + 1.6, sh[1]), (sh[0] + 4.0, G - 1.0) if fore == 'down' else (sh[0] + 6.0, min(G - 1.0, base + 0.4 - lift * 0.6)), bd0, far=True, w=2.6)
    layers.append(flat(c0))
    c = SC(S, k, 4)
    bd = c.mat(f['body'], 4, f.get('first')); bl = c.mat(f['belly'], 2, f.get('belly_first', ramp_len(f['belly']) - 3))
    mo = c.mat(f['mouth'], 3, f.get('mouth_first', 1)); tg = c.mat(f['tongue'], 2, f.get('tongue_first', 2)); te = c.mat(f['teeth'], 1, ramp_len(f['teeth']) - 2)
    wt = c.mat(f['warts'], 2, f.get('wart_first', 2))
    # the back and rump: a low dome behind the head
    bm = c.ellipse(cx - L * 0.18, cy + 1.0, L * 0.36, H * 0.44)
    # the upper jaw: a wide flat lid from the crown to the snout, tilted up as the mouth opens
    hinge = (cx + L * 0.02, cy - 0.6); snout = (cx + L * 0.52, cy - 3.2 - 2.4 * gape)
    lid = c.poly([(hinge[0] - 3.0, hinge[1] - H * 0.42), (snout[0] - 1.0, snout[1] - 2.6), (snout[0] + 1.2, snout[1] - 0.6), (snout[0] + 0.4, snout[1] + 1.2), (hinge[0], hinge[1] + 1.2)])
    lid |= c.ellipse(hinge[0] - 1.0, hinge[1] - H * 0.2, 4.4, H * 0.3)
    # the lower jaw: a deep sack slung under the mouth, as long as the lid
    jaw_tip = (cx + L * 0.50, cy + 2.6 + 1.0 * gape)
    sack = c.poly([(hinge[0] - 1.0, hinge[1] + 0.6), (jaw_tip[0] + 0.6, jaw_tip[1] - 1.2), (jaw_tip[0], jaw_tip[1] + 1.2), (jaw_tip[0] - 4.0, base - 3.6 + 0.6 * gape), (hinge[0] + 2.0, base - 2.4), (hinge[0] - 2.4, cy + H * 0.36)])
    sack |= c.ellipse(jaw_tip[0] - 5.0, base - 6.0 + gape * 0.6, 5.6, 3.6 + 0.4 * gape)
    bm &= c.rect(0, 0, S, G); sack &= c.rect(0, 0, S, G); lid &= c.rect(0, 0, S, G)       # crouched, it presses on the ground, never through it
    c.sphere(bm | lid, bd, cx - L * 0.22, cy - H * 0.74, L * 0.62, H * 0.95, amb=0.2)
    c.sphere(sack, bl, cx + L * 0.2, cy + 1.0, L * 0.4, H * 0.5, amb=0.4)
    # the mouth's inside: the dark red between the jaws, with the tongue lying in it
    inside = c.poly([(hinge[0] + 0.6, hinge[1] + 0.4), (snout[0] + 0.2, snout[1] + 1.6), (jaw_tip[0] - 0.6, jaw_tip[1] - 1.0), (hinge[0] + 2.0, hinge[1] + 2.4)])
    if gape > 0.15:
        c.sphere(inside, mo, hinge[0] + 2, hinge[1] - 1, L * 0.3, 4, amb=0.15)
        tm = c.ellipse(hinge[0] + 4.6 + tongue * 3.0, jaw_tip[1] - 1.6 - gape * 0.4, 3.6 + tongue * 2.0, 1.2) & (inside | c.ellipse(jaw_tip[0] + tongue * 3, jaw_tip[1] - 1, 3 * tongue + 0.1, 1.2))
        c.sphere(tm, tg, hinge[0] + 4, jaw_tip[1] - 3, 4, 2, amb=0.4)
        # a row of small blunt teeth along both rims
        tc = PAL.col(f['teeth'], -1)
        for i in range(4):                                  # blunt teeth along both rims, placed one by one so none is lost
            t = (i + 0.8) / 4.8
            ux = hinge[0] + 2.0 + (snout[0] - hinge[0] - 1.6) * t; uy = hinge[1] + 1.6 + (snout[1] + 1.8 - hinge[1] - 1.6) * t
            c.put(ux, uy, tc)
            lx = hinge[0] + 2.8 + (jaw_tip[0] - 1.8 - hinge[0] - 2.8) * t; ly = hinge[1] + 1.8 + (jaw_tip[1] - 1.8 - hinge[1] - 1.8) * t
            c.put(lx, ly, tc)
    else:
        pts = line_pts(c.X(hinge[0] + 0.4), c.Y(hinge[1] + 0.8), c.X(snout[0] + 0.4), c.Y(snout[1] + 1.2))
        for (x, y) in pts: Canvas.put(c, x, y, PAL.col('ink', 1))
    # red warts on the back and the lid
    for (wx, wy, r) in P['warts']:
        c.sphere(c.ellipse(cx + wx, cy + wy, r, r * 0.85) & (bm | lid), wt, cx + wx - 0.4, cy + wy - 0.4, r + 0.6, r + 0.6, amb=0.4)
    # two small eyes bulging on top of the lid, far apart: in profile the near one shows, the far one just over the crown
    for (dx_, near) in ((-1.4, False), (2.6, True)):
        eb = (hinge[0] + dx_ + 0.8, hinge[1] - H * 0.48 - 0.6 * gape + (0.6 if not near else 0))
        c.sphere(c.ellipse(eb[0], eb[1], P['bump'], P['bump'] * 0.9), bd, eb[0] - 1, eb[1] - 1.2, P['bump'] + 1, P['bump'] + 1, amb=0.3 if near else 0.15)
        if near:
            ex, ey = int(math.floor(eb[0])), int(math.floor(eb[1] - 0.4))
            if squint: c.put(ex - 1, ey + 1, PAL.col('ink', 1)); c.put(ex, ey + 1, PAL.col('ink', 1)); c.put(ex + 1, ey + 1, PAL.col('ink', 1))
            else:
                for (dx, dy) in ((0, 0), (1, 0), (0, 1), (1, 1)): c.put(ex + dx, ey + dy, PAL.col(*f['eye']))
                c.put(ex + 1, ey + 1, PAL.col('ink', 0))
    layers.append(flat(c))
    c2 = SC(S, k, 5); bd2 = c2.mat(f['body'], 4, f.get('first'))
    hind_leg(c2, hip, P, bd2, legs, G)
    fore_leg(c2, sh, (sh[0] + 2.8, G - 1.0) if fore == 'down' else (sh[0] + 5.0, min(G - 1.0, base + 0.4 - lift * 0.6)), bd2, w=2.6)
    layers.append(flat(c2))
    return compose(layers)


def gulper_front(f, P, k=1.0, step=0, away=False):
    """Toward you: the mouth is the whole front, a wide dark red gape between the flat lid and the sack, teeth along both rims, the
    tongue in it, the eyes bulging at the lid's corners; fore legs braced under the jaw; hind legs folded at the sides. Away: the back."""
    c = SC(S, k, 4 if not away else 5)
    bd = c.mat(f['body'], 4, f.get('first')); bl = c.mat(f['belly'], 2, f.get('belly_first', ramp_len(f['belly']) - 3))
    mo = c.mat(f['mouth'], 3, f.get('mouth_first', 1)); tg = c.mat(f['tongue'], 2, f.get('tongue_first', 2)); te = c.mat(f['teeth'], 1, ramp_len(f['teeth']) - 2)
    wt = c.mat(f['warts'], 2, f.get('wart_first', 2))
    mid = 24.0; W2 = P['fw']; base = G; top = base - P['fh']
    for s_ in (-1, 1):
        kx = mid + s_ * (W2 + 1.4); ky = base - 4.4 - (0.6 if step and s_ > 0 else 0)
        limb(c, [(mid + s_ * (W2 - 2.0), base - 7.0), (kx, ky), (mid + s_ * (W2 - 0.6), base - 1.2)], [P['thigh'] - 0.2, P['thigh'] - 1.0, P['thigh'] - 2.0], bd, far=True, shade='cyl')
        foot(c, (mid + s_ * (W2 - 0.4), base - 1.0), (mid + s_ * (W2 + 2.8), base - 0.8), bd, 1.4, far=True)
    bm = c.ellipse(mid, base - P['fh'] * 0.5, W2, P['fh'] * 0.52)
    c.sphere(bm, bd, mid - W2 * 0.4, top + 1, W2 * 1.2, P['fh'] * 0.9, amb=0.2)
    if not away:
        sack = c.ellipse(mid, base - P['fh'] * 0.26, W2 * 0.8, P['fh'] * 0.28) & bm
        c.sphere(sack, bl, mid, base - P['fh'] * 0.62, W2 * 3.0, P['fh'] * 0.5, amb=0.45)
        gm = c.ellipse(mid, top + P['fh'] * 0.46, W2 * 0.78, P['fh'] * 0.2 + (0.6 if step else 0))
        c.sphere(gm, mo, mid, top + P['fh'] * 0.3, W2, 5, amb=0.12)
        c.sphere(c.ellipse(mid + 0.6, top + P['fh'] * 0.56, W2 * 0.4, 1.4) & gm, tg, mid, top + P['fh'] * 0.4, W2 * 0.6, 3, amb=0.4)
        gy0 = top + P['fh'] * 0.46
        for i in range(4):                                  # blunt teeth along the upper rim
            x = mid - W2 * 0.45 + i * (W2 * 0.9) / 3.0
            c.fill(c.rect(x - 0.4, gy0 - P['fh'] * 0.2 + 0.2, x + 0.6, gy0 - P['fh'] * 0.2 + 2.0) & gm, te, 0.7)
    for (wx, wy, r) in P['fwarts']:
        if away or wy < -P['fh'] * 0.3:
            c.sphere(c.ellipse(mid + wx, base - P['fh'] * 0.5 + wy, r, r * 0.85) & bm, wt, mid + wx - 0.4, base - P['fh'] * 0.5 + wy - 0.4, r + 0.6, r + 0.6, amb=0.4)
    for s_ in (-1, 1):
        ebx = mid + s_ * (W2 - 2.6); eby = top + 0.8
        c.sphere(c.ellipse(ebx, eby, P['bump'], P['bump'] * 0.9), bd, ebx - 1, eby - 1.2, P['bump'] + 1, P['bump'] + 1, amb=0.3)
        if not away:
            ex, ey = int(math.floor(ebx - 0.5)), int(math.floor(eby - 0.4))
            for (dx, dy) in ((0, 0), (1, 0), (0, 1), (1, 1)): c.put(ex + dx, ey + dy, PAL.col(*f['eye']))
            c.put(ex + (1 if s_ < 0 else 0), ey + 1, PAL.col('ink', 0))
    for s_ in (-1, 1):
        shp = (mid + s_ * (W2 - 4.0), base - 6.0); el = (mid + s_ * (W2 - 1.4), base - 3.0); hd = (mid + s_ * (W2 - 4.6), base - 1.0 - (1.0 if (step and s_ < 0) else 0))
        limb(c, [shp, el, hd], [3.0, 2.6, 2.2], bd, far=away)
        limb(c, [hd, (hd[0] - s_ * 1.8, hd[1] + 0.2)], [1.2, 1.0], bd, far=away)
    return finish(c)


def gulper_frames(f, P, k=1.0):
    T = lambda **kw: gulper_side(f, P, k, **kw)
    return [
        T(gape=0.9), T(gape=1.0, tongue=0.2),
        T(crouch=1.0, gape=0.8, legs='gather'), T(body=(1, 0), lift=2.0, gape=0.7, legs='push', fore='up'),
        T(body=(2, 0), lift=3.0, gape=0.7, legs='air', fore='reach'), T(body=(2, 0), lift=1.0, gape=0.8, legs='land'),
        T(body=(-1, 0), crouch=1.5, gape=0.5, legs='gather'),                                  # 6 wind-up: crouches, jaws half shut
        T(body=(4, 0), lift=3.0, gape=1.5, legs='air', fore='reach', tongue=1.0),              # 7 strike: the leap, jaws wide, tongue out
        T(body=(-2, 0), crouch=0.6, gape=0.2, squint=True, fore='up'),                         # 8 hurt: jaws snap shut, eyes shut
        T(body=(-2, 0), crouch=2.5, gape=0.3, legs='gather'),                                  # 9 deep wind-up
        T(body=(3, 0), lift=1.0, gape=1.2, legs='land', tongue=0.4),                           # 10 follow-through: lands, gulping
        gulper_front(f, P, k, 0), gulper_front(f, P, k, 1), gulper_front(f, P, k, 0, True), gulper_front(f, P, k, 1, True),
    ]


# ------------------------------------------------------------------ the species
BOG = dict(front_mid=21.5, len=21, cx=21.0, rear=(8.2, 5.4), head=(6.0, 4.6), rise=3.4, eye=(-0.6, -0.2), bump=2.6, thigh=5.2, knee=(6.4, 3.0), foot=7.6, foot_w=1.5,
           warts=((-6.6, 1.4, 1.1), (-3.0, -0.4, 1.2), (0.8, 0.6, 1.0), (-8.2, 4.0, 1.0), (-4.6, 3.4, 0.9), (3.6, 1.6, 0.9)),
           spines=((-6.4, 2.2), (-3.0, 3.0), (0.6, 2.4)), fw=11.5, fh=15.0,
           fwarts=((-4.6, -3.4, 1.2), (0.4, -5.0, 1.2), (4.4, -2.6, 1.1), (-1.6, -0.8, 1.0), (2.8, 0.4, 1.0)))
VEIL = dict(BOG, len=19, cx=21.5, rear=(7.6, 5.0), head=(5.6, 4.3), rise=3.0, bump=2.4, thigh=4.8, knee=(6.0, 2.8), foot=7.0, attack='spit', veil=True,
            warts=((-6.0, 1.2, 0.8), (-2.6, -0.4, 0.8), (1.0, 0.4, 0.8), (-7.6, 3.6, 0.7)),
            shrooms=((-3.6, 2.6, 1.9), (0.6, 3.6, 2.3)), fw=10.5, fh=14.0,
            fwarts=((-4.2, -3.0, 0.8), (0.4, -4.6, 0.8), (4.0, -2.4, 0.8), (-1.4, -0.6, 0.8)))
GULP = dict(len=28, h=18, cx=23.0, bump=2.4, thigh=5.6, knee=(7.0, 3.6), foot=7.4, foot_w=1.7,
            warts=((-9.0, -4.4, 1.1), (-5.2, -6.6, 1.2), (-1.2, -7.6, 1.0), (-10.6, -0.2, 1.0), (-6.4, -2.2, 0.9), (3.0, -6.0, 0.9)),
            fw=14.0, fh=20.0, fwarts=((-9.6, -7.4, 1.1), (8.8, -6.8, 1.1), (-6.0, -9.2, 1.0), (6.0, -9.4, 1.0), (-11.0, -2.0, 1.0), (11.0, -1.4, 1.0), (0.0, -9.8, 1.0)))

BOG_FORMS = [
    {'name': 'common', 'body': 'skin_goblin', 'first': 0, 'belly': 'fur_cream', 'warts': 'leaf_dark', 'wart_first': 1, 'eye': ('petal_yellow', 2)},
    {'name': 'Wildmark', 'body': 'grass_autumn', 'first': 2, 'belly': 'fur_cream', 'warts': 'mud', 'wart_first': 1, 'stripes': 'mud', 'stripe_first': 1, 'eye': ('petal_yellow', 2)},
    {'name': 'Pale', 'body': 'salt', 'first': 0, 'belly': 'petal_white', 'warts': 'stone', 'wart_first': 3, 'wart_lit': 0.5, 'eye': ('petal_red', 2)},
    {'name': 'Ember', 'body': 'rust', 'first': 0, 'belly': 'cloth_orange', 'warts': 'ember', 'wart_first': 1, 'spikes': 'fire', 'eye': ('petal_yellow', 3)},
    {'name': 'Gilded', 'body': 'gold', 'first': 1, 'belly': 'petal_yellow', 'warts': 'brass', 'wart_first': 1, 'horns': 'marble', 'eye': ('salt', 3)},
]
VEIL_FORMS = [
    {'name': 'common', 'body': 'ground_crystal', 'first': 3, 'belly': 'petal_violet', 'belly_first': 2, 'warts': 'magic_teal', 'wart_first': 2, 'wart_lit': 0.8, 'veil': 'petal_violet', 'veil_first': 1, 'cap': 'magic_teal', 'gill': 'cloth_teal', 'stem': 'fur_cream', 'eye': ('petal_yellow', 2)},
    {'name': 'Wildmark', 'body': 'cloth_navy', 'first': 1, 'belly': 'petal_blue', 'belly_first': 2, 'warts': 'magic_teal', 'wart_first': 2, 'wart_lit': 0.8, 'stripes': 'cloth_navy', 'stripe_first': 0, 'veil': 'petal_blue', 'veil_first': 1, 'cap': 'magic_green', 'gill': 'cloth_green', 'stem': 'fur_cream', 'eye': ('petal_yellow', 2)},
    {'name': 'Pale', 'body': 'petal_white', 'first': 0, 'belly': 'salt', 'warts': 'magic_teal', 'wart_first': 2, 'wart_lit': 0.8, 'veil': 'salt', 'cap': 'magic_teal', 'gill': 'cloth_teal', 'stem': 'salt', 'eye': ('petal_red', 2)},
    {'name': 'Ember', 'body': 'cloth_red', 'first': 0, 'belly': 'cloth_orange', 'warts': 'fire', 'wart_first': 3, 'wart_lit': 0.8, 'spikes': 'fire', 'veil': 'fur_cream', 'cap': 'cloth_orange', 'gill': 'cloth_red', 'stem': 'fur_cream', 'eye': ('petal_yellow', 3)},
    {'name': 'Gilded', 'body': 'gold', 'first': 1, 'belly': 'petal_yellow', 'warts': 'salt', 'wart_first': 2, 'wart_lit': 0.8, 'horns': 'marble', 'veil': 'salt', 'cap': 'salt', 'gill': 'brass', 'stem': 'petal_yellow', 'eye': ('salt', 3)},
]
GULP_FORMS = [
    {'name': 'enemy', 'body': 'slate', 'first': 0, 'belly': 'stone', 'belly_first': 2, 'mouth': 'berry', 'mouth_first': 0, 'tongue': 'cloth_pink', 'tongue_first': 1, 'teeth': 'bark_pale', 'warts': 'cloth_red', 'wart_first': 1, 'eye': ('petal_yellow', 2)},
]

SPECIES = {'bog_toad': (BOG, BOG_FORMS, toad_frames), 'rot_toad': (VEIL, VEIL_FORMS, toad_frames), 'foe_gulper': (GULP, GULP_FORMS, gulper_frames)}


def rows(sid, k=1.0):
    P_, forms, fn = SPECIES[sid]; return [fn(f, P_, k) for f in forms]


if __name__ == '__main__':
    import sys
    args = [a for a in sys.argv[1:] if not a.startswith('-')]
    for sid in (args or SPECIES):
        rs = rows(sid)
        if '--peek' in sys.argv: print(peek(sid, rs)); continue
        install(sid, rs)
