# 0.92.0 (cr3): the Drylands' arthropods.
# DUNE SCORPION (Sunscar Dunes, 48 px): tan-orange armoured plates, darker pincer hands, EIGHT walking legs from the front half (four a
#   side), two big pincer arms, a tail of FIVE beads arching up and forward over the back to a bulb with a down-curved sting, small
#   eyes on top of the front plate. It stings: the tail cocks back, then whips over its head.
# BONE BEETLE (Bone Barrens, 32 px): a carrion beetle: a long oval abdomen under wing cases (dark brown with a pale band across), a broad
#   domed bone-pale thorax plate overhanging the small head like a helmet, two strong curved pale jaws, two short clubbed antennae, SIX
#   legs, all from the thorax.
# CARRION SCARAB (foe_scarab, an enemy of the Sunscar Dunes, 32 px): a blue-black dung scarab with a single horn and gold-tipped legs,
#   shoving the ball it has rolled from its leftovers.
# Insects have six legs, all from the thorax; scorpions eight, all from the front half; every leg climbs to a knee and comes down to
# the ground. Thin legs are their own dark line (ART_GUIDE 4); the far legs are a step darker. Frames as Creature reads them:
# 0-1 idle, 2-5 walk, 6 wind-up, 7 strike, 8 hurt, 9 deep wind-up, 10 follow-through, 11-12 toward you, 13-14 away.
from art92_cr3_rig import *


def thin_leg(c, pts, col, w=1):
    c.thin_line(pts, col, w=w)


# ------------------------------------------------------------------ the scorpion
def scorpion_side(f, P, k=1.0, body=(0, 0), step=0, cock=0.0, strike=0.0, claws=0.0, squint=False, crouch=0):
    """cock: the tail drawn back and up (the wind-up); strike: the tail whipped over the head; claws: the pincers raised and opened."""
    S = 48; G = 45; bx, by = body[0], body[1] + crouch; layers = []
    px, py = 27.0 + bx, 41.0 + by                                     # the front plate (prosoma)
    lc_far = PAL.col(f['leg'], 0); lc = PAL.col(f['leg'], 1)
    sw = [0, 1, 0, -1][step % 4] if step else 0
    def legs(c_, far, col):
        for i in range(4):
            hx_ = px - 1.0 - i * 2.4 + (-0.4 if far else 0.4); alt = (i % 2 == 0) == (sw > 0)
            dx_ = (sw * (1.4 if alt else -1.4)) * (-1 if far else 1)
            foot = (hx_ + (4.4, 1.8, -1.4, -4.2)[i] + dx_ + (-1.0 if far else 0.6), G - (1 if (alt and sw and not far) else 0))
            knee = (hx_ + ((foot[0] - hx_) * 0.55), py + 0.2 + (0.4 if far else 0))        # out from under the body: a low arch to the ground
            thin_leg(c_, [(hx_, py + 1.6), knee, foot], col)
    c0 = SC(S, k, 2); legs(c0, True, lc_far)
    sh0 = c0.mat(f['shell'], 3, f.get('first'))
    c0.fill(c0.blank(), sh0, 0.5)
    layers.append(flat(c0))
    c = SC(S, k, 4); sh = c.mat(f['shell'], 3, f.get('first')); hd = c.mat(f['claw'], 3, f.get('claw_first')); st = c.mat(f['sting'], 2, f.get('sting_first'))
    # the body: front plate and the segmented back, low over the ground
    segs = 5; body_pts = []
    for i in range(segs):
        x_ = px - 3.0 - i * 2.4; y_ = py - 0.2 + i * 0.1; body_pts.append((x_, y_))
    for i, (x_, y_) in enumerate(reversed(body_pts)):
        m = c.ellipse(x_, y_, 1.9, 2.4 - 0.1 * i); c.sphere(m, sh, x_ - 0.6, y_ - 1.4, 2.4, 2.6)
    c.sphere(c.ellipse(px, py - 0.2, 3.2, 2.6), sh, px - 1, py - 1.6, 3.6, 3)
    # the tail: five beads arching up and over, the bulb and the down-curved sting
    t0 = body_pts[-1]
    ang = [math.radians(a_) for a_ in (-112, -86, -58, -28, 4)]
    if cock: ang = [a_ - cock * math.radians(18) * (j / 4.0) for j, a_ in enumerate(ang)]
    if strike: ang = [a_ + strike * math.radians(38) * (j / 4.0) for j, a_ in enumerate(ang)]
    pts = [(t0[0] - 1.6, t0[1] - 0.8)]; seg = P['seg']
    for a_ in ang:
        x_, y_ = pts[-1]; pts.append((x_ + math.cos(a_) * seg, y_ + math.sin(a_) * seg))
    for j, (x_, y_) in enumerate(pts[1:]):
        r_ = 1.7 - 0.12 * j; c.sphere(c.ellipse(x_, y_, r_, r_), sh, x_ - 0.5, y_ - 0.8, r_ + 0.5, r_ + 0.5, amb=0.3)
    bx_, by_ = pts[-1]; a_end = ang[-1] + math.radians(50)
    bulb = (bx_ + math.cos(a_end) * 2.0, by_ + math.sin(a_end) * 2.0)
    c.sphere(c.ellipse(bulb[0], bulb[1], 1.9, 1.7), st, bulb[0] - 0.5, bulb[1] - 0.8, 2.4, 2.2, amb=0.4)
    a_st = a_end + math.radians(55)
    tip = (bulb[0] + math.cos(a_st) * 3.0, bulb[1] + math.sin(a_st) * 3.0)
    c.face(c.poly([(bulb[0] + 1.2, bulb[1] - 0.6), (tip[0], tip[1]), (bulb[0] - 0.2, bulb[1] + 1.2)]), st, (0.3, -0.6, 0.6), amb=0.35)
    if f.get('spikes'):
        sp_ = c.mat(f['spikes'], 2, f.get('spikes_first'))
        for (x_, y_) in body_pts[1:4]: c.face(c.poly([(x_ - 0.9, y_ - 1.8), (x_ + 0.2, y_ - 4.2), (x_ + 1.0, y_ - 1.8)]), sp_, (-0.5, -0.7, 0.5), amb=0.4)
    if f.get('horns'):
        hn = c.mat(f['horns'], 2, f.get('horns_first')); c.face(c.poly([(px - 0.4, py - 2.4), (px + 0.4, py - 5.0), (px + 1.4, py - 2.4)]), hn, (-0.5, -0.5, 0.7), amb=0.5)
    # the pincers: an upper arm forward, the hand with its two fingers, opening when raised
    for far in (True, False):
        sx_ = px + 2.0 + (-1.0 if far else 0.4); sy_ = py + 0.2
        el = (sx_ + 2.8, sy_ - 1.6 - claws * 2.2 + (0.6 if far else 0)); hx_ = el[0] + 3.0 + (0.2 if far else 0); hy_ = el[1] - 0.4 - claws * 1.0
        m1 = limb(c, [(sx_, sy_), el], [1.6, 1.4], hd, far=far)
        hm = c.ellipse(hx_, hy_, 2.8, 2.0); c.sphere(hm, hd, hx_ - 1, hy_ - 1, 3.2, 2.6, base=-0.2 if far else 0.0)
        op = 0.6 + claws * 1.4
        c.face(c.poly([(hx_ + 1.6, hy_ - 1.6), (hx_ + 5.0, hy_ - 1.4 - op), (hx_ + 4.8, hy_ - 0.6 - op * 0.6), (hx_ + 2.0, hy_ - 0.4)]), hd, (-0.3, -0.7, 0.6), amb=0.35, base=-0.2 if far else 0.0)
        c.face(c.poly([(hx_ + 1.6, hy_ + 0.6), (hx_ + 4.6, hy_ + 0.6 + op * 0.4), (hx_ + 4.2, hy_ + 1.4 + op * 0.5), (hx_ + 1.4, hy_ + 1.8)]), hd, (0, 0.4, 1.0), amb=0.3, base=-0.2 if far else 0.0)
    if squint: c.put(px + 0.6, py - 2.2, PAL.col('ink', 1)); c.put(px + 1.6, py - 2.2, PAL.col('ink', 1))
    else: c.put(px + 1, py - 2.4, PAL.col(*f['eye'])); c.put(px - 0.4, py - 2.4, PAL.col(*f['eye']))
    legs(c, False, lc)
    layers.append(flat(c))
    return compose(layers)


def scorpion_front(f, P, k=1.0, step=0, back=False):
    S = 48; G = 45; c = SC(S, k, 5 if back else 4); sh = c.mat(f['shell'], 3, f.get('first')); hd = c.mat(f['claw'], 3, f.get('claw_first')); st = c.mat(f['sting'], 2, f.get('sting_first'))
    lc = PAL.col(f['leg'], 1); mid = 24; py = 40.4
    for sgn in (-1, 1):
        for i in range(4):
            up = 1 if ((i + step) % 2 == 0) and sgn > 0 else 0
            hx_ = mid + sgn * (2.4 + i * 0.4); foot = (mid + sgn * (8.0 + i * 1.6), G - up); knee = (mid + sgn * (5.0 + i * 1.2), py - 3.0 - i * 0.3)
            c.thin_line([(hx_, py), knee, foot], lc)
    # the tail rises from the far end, over the back: from the front it stands up behind the body and curls toward us
    tail = [(mid, py - 2.0), (mid + 0.2, py - 6.0), (mid + 0.4, py - 10.0), (mid, py - 13.6), (mid - 0.2, py - 16.0)]
    if back: tail = [(mid, py + 1.0), (mid + 0.2, py - 3.0), (mid + 0.4, py - 7.0), (mid, py - 10.6), (mid - 0.2, py - 13.6)]
    for j, (x_, y_) in enumerate(tail):
        r_ = 1.8 - 0.12 * j; c.sphere(c.ellipse(x_, y_, r_, r_), sh, x_ - 0.5, y_ - 0.8, r_ + 0.5, r_ + 0.5, amb=0.3)
    bulb = (mid - 0.2, tail[-1][1] - 2.0); c.sphere(c.ellipse(bulb[0], bulb[1], 1.9, 1.8), st, bulb[0] - 0.5, bulb[1] - 0.8, 2.4, 2.2, amb=0.4)
    c.face(c.poly([(bulb[0] - 1.0, bulb[1] + 0.6), (bulb[0], bulb[1] + 3.4 if not back else bulb[1] - 3.4), (bulb[0] + 1.0, bulb[1] + 0.6)]), st, (0, 0.3, 1), amb=0.4)
    c.sphere(c.ellipse(mid, py, 5.0, 3.0), sh, mid - 1.4, py - 1.6, 5.4, 3.4)
    if f.get('spikes'):
        sp_ = c.mat(f['spikes'], 2, f.get('spikes_first'))
        for dx_ in (-3.0, 3.0): c.face(c.poly([(mid + dx_ - 1.0, py - 2.0), (mid + dx_ * 1.2, py - 5.0), (mid + dx_ + 1.0, py - 2.0)]), sp_, (-0.5, -0.7, 0.5), amb=0.4)
    if not back:
        for sgn in (-1, 1):
            el = (mid + sgn * 5.6, py - 1.6); hxy = (mid + sgn * 6.2, py - 4.8)
            limb(c, [(mid + sgn * 3.0, py), el], [1.8, 1.6], hd)
            c.sphere(c.ellipse(hxy[0], hxy[1], 2.2, 2.6), hd, hxy[0] - 1, hxy[1] - 1.2, 2.8, 3)
            c.face(c.poly([(hxy[0] - 1.6, hxy[1] - 1.6), (hxy[0] - 1.0 * sgn - 0.6, hxy[1] - 5.0), (hxy[0] + 0.4, hxy[1] - 1.8)]), hd, (-0.3, -0.7, 0.6), amb=0.35)
            c.face(c.poly([(hxy[0] + 0.2, hxy[1] - 1.8), (hxy[0] + 1.2 * sgn + 0.4, hxy[1] - 4.6), (hxy[0] + 1.6, hxy[1] - 1.4)]), hd, (-0.3, -0.7, 0.6), amb=0.3)
        c.put(mid - 1, py - 2, PAL.col(*f['eye'])); c.put(mid + 1, py - 2, PAL.col(*f['eye']))
    else:
        for sgn in (-1, 1):
            hxy = (mid + sgn * 5.8, py - 3.0); c.sphere(c.ellipse(hxy[0], hxy[1], 2.0, 2.0), hd, hxy[0] - 1, hxy[1] - 1, 2.6, 2.6, base=-0.2)
    return finish(c)


def scorpion_frames(f, P, k=1.0):
    S_ = lambda **kw: scorpion_side(f, P, k, **kw)
    return [S_(), S_(body=(0, 0), claws=0.3, cock=0.2),
            S_(step=1), S_(step=2, body=(0, -0.5)), S_(step=3), S_(step=4, body=(0, -0.5)),
            S_(cock=1.0, claws=0.8, body=(-1, 0)),                   # 6 wind-up: the tail drawn back, pincers up
            S_(strike=1.0, claws=0.2, body=(1, 0)),                  # 7 strike: the sting over the head
            S_(cock=0.4, claws=0.6, body=(-2, -1), squint=True),     # 8 hurt
            S_(cock=1.4, claws=1.0, body=(-2, 0), crouch=1),         # 9 deep wind-up
            S_(strike=0.5, claws=0.4),                               # 10 follow-through
            scorpion_front(f, P, k, 0), scorpion_front(f, P, k, 1), scorpion_front(f, P, k, 0, True), scorpion_front(f, P, k, 1, True)]


# ------------------------------------------------------------------ the beetles
def beetle_side(f, P, k=1.0, body=(0, 0), step=0, jaws=0.0, squint=False, crouch=0, ram=0.0, ball_roll=0):
    S = 32; G = 29; bx, by = body[0], body[1] + crouch; layers = []
    tx, ty = P['tx'] + bx, P['ty'] + by
    lc_far = PAL.col(f['leg'], 0); lc = PAL.col(f['leg'], 1)
    sw = [0, 1, 0, -1][step % 4] if step else 0
    def legs(c_, far, col):
        for i, (dx_, fdx) in enumerate(((1.4, 3.6), (0.0, 0.6), (-1.4, -3.4))):
            alt = (i % 2 == 0) == (sw > 0); mv = (sw * (1.2 if alt else -1.2)) * (-1 if far else 1)
            hip = (tx + dx_ + (-0.6 if far else 0.4), ty + 1.2)
            foot = (tx + fdx + mv + (-0.8 if far else 0.4), G - (1 if (alt and sw and not far) else 0))
            knee = ((hip[0] + foot[0]) / 2.0 + (0.6 if i == 0 else (-0.6 if i == 2 else 0)), ty - 0.4 + (0.6 if far else 0))
            c_.thin_line([hip, knee, foot], col)
            if f.get('legtip') and not far: c_.thin[(int(round(c_.X(foot[0]))), int(round(c_.Y(foot[1]))))] = PAL.col(f['legtip'], 2)
    c0 = SC(S, k, 2); legs(c0, True, lc_far); sh0 = c0.mat(f['shell'], 3, f.get('first')); c0.fill(c0.blank(), sh0, 0.5); layers.append(flat(c0))
    c = SC(S, k, 4); sh = c.mat(f['shell'], P.get('tones', 3), f.get('first')); pl = c.mat(f['plate'], P.get('tones', 3), f.get('plate_first')); jw = c.mat(f['jaw'], 2, f.get('jaw_first'))
    if P.get('ball'):
        bl = c.mat(f['ball'], 3, f.get('ball_first')); bxy = (tx + P['ball'][0] - 1.0 + ram * 0.6, G - P['ball'][2] + 0.2)      # 0.92.0: pressed against the horn, so it stays joined at every size
        c.sphere(c.ellipse(bxy[0], bxy[1], P['ball'][2], P['ball'][2]), bl, bxy[0] - 1.2, bxy[1] - 1.6, P['ball'][2] + 0.8, P['ball'][2] + 0.8)
        for j in range(2):                                                # a few clods stuck in it, turning as it rolls
            a_ = math.radians(ball_roll * 45 + j * 140 + 30); q = (bxy[0] + math.cos(a_) * P['ball'][2] * 0.5, bxy[1] + math.sin(a_) * P['ball'][2] * 0.5)
            c.fill(c.ellipse(q[0], q[1], 0.9, 0.8), bl, 0.3)
    ax, ay = tx - P['ab'][0] * 0.62, ty - 0.2
    ab = c.ellipse(ax, ay, P['ab'][0], P['ab'][1]); c.sphere(ab, sh, ax - 1.2, ay - 1.8, P['ab'][0] + 1.6, P['ab'][1] + 1.4)
    if f.get('band'):
        bn = c.mat(f['band'], 2, f.get('band_first')); c.fill(c.ellipse(ax + 0.4, ay, 1.2, P['ab'][1] + 0.4) & ab, bn, 0.55)
    if f.get('sheen'):                                                    # the shine on a dark shell: a short arc of a lighter blue
        sn = c.mat(f['sheen'], 2, f.get('sheen_first')); c.fill(c.ellipse(ax - 1.2, ay - P['ab'][1] * 0.55, P['ab'][0] * 0.5, 0.9) & ab, sn, 0.6)
    if f.get('spikes'):
        sp_ = c.mat(f['spikes'], 2, f.get('spikes_first'))
        for dx_ in (-2.4, 0.4): c.face(c.poly([(ax + dx_ - 1.0, ay - P['ab'][1] + 1.0), (ax + dx_ + 0.2, ay - P['ab'][1] - 1.8), (ax + dx_ + 1.1, ay - P['ab'][1] + 1.0)]), sp_, (-0.5, -0.7, 0.5), amb=0.4)
    # the thorax plate (a helmet over the small head), the head and jaws
    hx, hy = tx + 2.6 + ram * 0.8, ty + 0.6
    c.sphere(c.ellipse(hx + 0.8, hy + 0.2, 1.8, 1.6), sh, hx, hy - 0.4, 2.2, 2)
    o = jaws * 1.4
    if P.get('jaws'):                                                     # two curved jaws, one flat tone each
        c.fill(c.poly([(hx + 1.4, hy + 0.0), (hx + 3.6, hy - 0.2 - o), (hx + 3.8, hy + 0.6 - o * 0.4), (hx + 1.8, hy + 0.9)]), jw, 0.7)
        c.fill(c.poly([(hx + 1.4, hy + 1.0), (hx + 3.4, hy + 1.6 + o * 0.6), (hx + 2.8, hy + 2.2 + o * 0.6), (hx + 1.2, hy + 1.8)]), jw, 0.4)
    if P.get('horn'):
        hn = c.mat(f['horn'], 2, f.get('horn_first'))
        c.face(c.poly([(hx + 0.2, hy - 1.0), (hx + 3.0 + ram * 0.6, hy - 4.0 - ram * 0.4), (hx + 2.0, hy - 0.4)]), hn, (-0.4, -0.6, 0.6), amb=0.45)
    th = c.ellipse(tx + 0.8, ty - 0.6, P['plate'][0], P['plate'][1]); c.sphere(th, pl, tx, ty - 2, P['plate'][0] + 0.6, P['plate'][1] + 0.8)
    if P.get('antennae'):
        al = PAL.col(f['leg'], 1)
        c.thin_line([(hx + 2.4, hy - 0.2), (hx + 3.6, hy - 1.6)], al); c.thin[(int(round(c.X(hx + 3.8))), int(round(c.Y(hy - 2.0))))] = al     # a short clubbed antenna off the front of the head
    if f.get('horns'):
        hn2 = c.mat(f['horns'], 2, f.get('horns_first')); c.face(c.poly([(tx + 0.2, ty - P['plate'][1] - 0.2), (tx - 0.6, ty - P['plate'][1] - 2.6), (tx + 1.4, ty - P['plate'][1] - 0.4)]), hn2, (-0.5, -0.5, 0.7), amb=0.5)
    ex, ey = hx + 1.6, hy + 0.4
    if squint: c.put(ex, ey, PAL.col('ink', 1)); c.put(ex - 1, ey, PAL.col('ink', 1))
    else: c.put(ex, ey, PAL.col(*f['eye']))
    legs(c, False, lc)
    layers.append(flat(c))
    return compose(layers)


def beetle_front(f, P, k=1.0, step=0, back=False):
    S = 32; G = 29; c = SC(S, k, 5 if back else 4); sh = c.mat(f['shell'], 3, f.get('first')); pl = c.mat(f['plate'], 3, f.get('plate_first')); jw = c.mat(f['jaw'], 2, f.get('jaw_first'))
    lc = PAL.col(f['leg'], 1); mid = 16; ty = P['ty'] - 0.4
    for sgn in (-1, 1):
        for i, (dy_, out) in enumerate(((-0.6, 5.4), (0.6, 6.6), (1.6, 5.4))):
            up = 1 if (i % 2 == step % 2) and sgn > 0 else 0
            c.thin_line([(mid + sgn * 2.4, ty + dy_), (mid + sgn * (out - 1.4), ty - 1.6 + dy_ * 0.4), (mid + sgn * out, G - up)], lc)
    if P.get('ball') and not back:
        bl = c.mat(f['ball'], 3, f.get('ball_first')); r_ = P['ball'][2]
        c.sphere(c.ellipse(mid, G - r_ + 0.4, r_, r_), bl, mid - 1.2, G - r_ - 1.2, r_ + 0.8, r_ + 0.8)
    if back:
        ab = c.ellipse(mid, ty, P['ab'][1] + 1.0, P['ab'][1] + 0.6); c.sphere(ab, sh, mid - 1, ty - 1.6, P['ab'][1] + 1.6, P['ab'][1] + 1.2)
        c.thin_line([(mid, ty - P['ab'][1] + 0.4), (mid, ty + P['ab'][1] - 0.6)], PAL.col(f['shell'], 1))
        if f.get('band'):
            bn = c.mat(f['band'], 2, f.get('band_first')); c.fill(c.rect(mid - 5, ty - 0.4, mid + 5, ty + 0.8) & ab & (c.m == sh), bn, 0.55)
        if P.get('ball'):
            bl = c.mat(f['ball'], 3, f.get('ball_first')); r_ = P['ball'][2] * 0.8
            c.sphere(c.ellipse(mid, ty - P['ab'][1] - r_ + 1.2, r_, r_), bl, mid - 1.2, ty - P['ab'][1] - r_, r_ + 0.8, r_ + 0.8)
    else:
        c.sphere(c.ellipse(mid, ty - 0.6, P['plate'][0] + 0.4, P['plate'][1]), pl, mid - 1, ty - 2, P['plate'][0] + 1, P['plate'][1] + 1)
        c.sphere(c.ellipse(mid, ty + 1.6, 1.8, 1.4), sh, mid - 0.5, ty + 1, 2, 1.8)
        if P.get('jaws'):
            for sgn in (-1, 1): c.face(c.poly([(mid + sgn * 0.6, ty + 2.2), (mid + sgn * 2.6, ty + 3.2), (mid + sgn * 1.4, ty + 3.8), (mid + sgn * 0.4, ty + 3.0)]), jw, (0, 0.3, 1), amb=0.45)
        if P.get('horn'):
            hn = c.mat(f['horn'], 2, f.get('horn_first')); c.face(c.poly([(mid - 0.8, ty + 0.4), (mid, ty - 3.6), (mid + 0.8, ty + 0.4)]), hn, (-0.4, -0.6, 0.6), amb=0.45)
        c.put(mid - 1.4, ty + 1.2, PAL.col(*f['eye'])); c.put(mid + 1.0, ty + 1.2, PAL.col(*f['eye']))
    return finish(c)


def beetle_frames(f, P, k=1.0):
    S_ = lambda **kw: beetle_side(f, P, k, **kw)
    return [S_(), S_(body=(0, 0.4), jaws=0.3),
            S_(step=1, ball_roll=1), S_(step=2, body=(0, -0.4), ball_roll=2), S_(step=3, ball_roll=3), S_(step=4, body=(0, -0.4), ball_roll=4),
            S_(body=(-1, 0), jaws=0.8, crouch=1), S_(body=(1, 0), jaws=1.0, ram=1.0), S_(body=(-1, -0.6), squint=True),
            S_(body=(-2, 0), jaws=1.0, crouch=1), S_(body=(1, 0), jaws=0.5, ram=0.5),
            beetle_front(f, P, k, 0), beetle_front(f, P, k, 1), beetle_front(f, P, k, 0, True), beetle_front(f, P, k, 1, True)]


# ------------------------------------------------------------------ species and forms
SCORP = dict(seg=2.9)
SCORP_FORMS = [
    {'name': 'common', 'shell': 'cloth_orange', 'first': 1, 'claw': 'copper', 'claw_first': 1, 'sting': 'copper', 'sting_first': 1, 'leg': 'copper', 'eye': ('ink', 0)},
    {'name': 'Wildmark', 'shell': 'leaf_red', 'first': 1, 'claw': 'barrens', 'claw_first': 2, 'sting': 'barrens', 'sting_first': 1, 'leg': 'barrens', 'eye': ('ink', 0)},
    {'name': 'Pale', 'shell': 'cloth_white', 'first': 2, 'claw': 'skin_2', 'claw_first': 2, 'sting': 'stone_warm', 'sting_first': 3, 'leg': 'stone_warm', 'eye': ('petal_red', 1)},
    {'name': 'Ember', 'shell': 'copper', 'first': 1, 'claw': 'skin_6', 'claw_first': 1, 'sting': 'fire', 'sting_first': 2, 'leg': 'skin_6', 'spikes': 'fire', 'spikes_first': 2, 'eye': ('cloth_yellow', 3)},
    {'name': 'Gilded', 'shell': 'gold', 'first': 2, 'claw': 'leaf_gold', 'claw_first': 1, 'sting': 'petal_white', 'sting_first': 2, 'leg': 'leaf_gold', 'horns': 'marble', 'horns_first': 2, 'eye': ('ink', 0)},
]
BEETLE = dict(tx=18.0, ty=25.2, ab=(5.8, 3.4), plate=(3.2, 2.9), jaws=True, antennae=True, seam=False, tones=2)
BEETLE_FORMS = [
    {'name': 'common', 'shell': 'soil', 'first': 3, 'plate': 'cloth_white', 'plate_first': 1, 'jaw': 'marble', 'jaw_first': 2, 'band': 'stone_warm', 'band_first': 3, 'leg': 'soil', 'eye': ('ink', 0)},
    {'name': 'Wildmark', 'shell': 'soil', 'first': 2, 'plate': 'marble', 'plate_first': 1, 'jaw': 'fur_cream', 'jaw_first': 2, 'band': 'hair_black', 'band_first': 1, 'leg': 'soil', 'eye': ('ink', 0)},
    {'name': 'Pale', 'shell': 'cloth_white', 'first': 2, 'plate': 'salt', 'plate_first': 2, 'jaw': 'sandstone', 'jaw_first': 3, 'band': 'stone_warm', 'band_first': 3, 'leg': 'stone_warm', 'eye': ('petal_red', 1)},
    {'name': 'Ember', 'shell': 'rust', 'first': 1, 'plate': 'copper', 'plate_first': 2, 'jaw': 'fire', 'jaw_first': 3, 'band': 'soil', 'band_first': 2, 'leg': 'skin_6', 'spikes': 'fire', 'spikes_first': 2, 'eye': ('cloth_yellow', 3)},
    {'name': 'Gilded', 'shell': 'gold', 'first': 2, 'plate': 'petal_white', 'plate_first': 1, 'jaw': 'petal_white', 'jaw_first': 2, 'band': 'leaf_gold', 'band_first': 1, 'leg': 'leaf_gold', 'horns': 'marble', 'horns_first': 2, 'eye': ('ink', 0)},
]
SCARAB = dict(tx=13.4, ty=25.4, ab=(5.0, 3.6), plate=(2.8, 3.0), jaws=False, horn=True, ball=(10.4, 0, 3.6))
SCARAB_FORMS = [
    {'name': 'common', 'shell': 'cloth_navy', 'first': 1, 'plate': 'cloth_navy', 'plate_first': 1, 'jaw': 'cloth_navy', 'jaw_first': 1, 'horn': 'cloth_blue', 'horn_first': 2,
     'leg': 'cloth_navy', 'legtip': 'gold', 'ball': 'dirt', 'ball_first': 2, 'sheen': 'cloth_blue', 'sheen_first': 2, 'eye': ('cloth_yellow', 3)},
]
SPECIES = {'dune_scorpion': (SCORP, SCORP_FORMS, scorpion_frames), 'bone_beetle': (BEETLE, BEETLE_FORMS, beetle_frames), 'foe_scarab': (SCARAB, SCARAB_FORMS, beetle_frames)}


def rows(sid, k=1.0):
    P_, forms, fn = SPECIES[sid]; return [fn(f, P_, k) for f in forms]


if __name__ == '__main__':
    import sys
    BG = {'dune_scorpion': PAL.col('desert', 4), 'foe_scarab': PAL.col('desert', 4), 'bone_beetle': PAL.col('barrens', 4)}
    for sid in (sys.argv[1:] or SPECIES):
        rs = rows(sid)
        sheet([(n, im) for n, im in zip(FRAME_NAMES, rs[0])], os.path.join(PREVIEW, '%s_frames.png' % sid), scale=4, cols=8, bg=BG[sid], title=sid)
        sheet([(f['name'], fr[0]) for f, fr in zip(SPECIES[sid][1], rs)], os.path.join(PREVIEW, '%s_forms.png' % sid), scale=4, cols=5, bg=BG[sid], title=sid)
        rep = check_frames(sid, rs); print(sid, 'pass', sum(r['pass'] for r in rep), '/', len(rep), 'box', used_box([im for fr in rs for im in fr[:6]]))
        for r in rep:
            if not r['pass']: print(report_line(r))
