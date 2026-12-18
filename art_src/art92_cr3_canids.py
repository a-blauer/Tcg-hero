# 0.92.0 (cr3): the Drylands' dogs, 48 px frames: the Dust Jackal (Sunscar Dunes), the Cackle Hound (laughing_hyena, Bone Barrens) and
# the Dust Hyena (foe_dusthyena, an enemy of the Stormcrag Steppe).
# DUST JACKAL: lean and long-legged, golden tan with a dark saddle from shoulder to hip, a pale throat, belly and inner legs, a fine
#   pointed muzzle, two big upright pointed ears, a short bushy tail that hangs with a dark tip.
# CACKLE HOUND: built downhill: the shoulders highest, the back sloping to low hindquarters, long forelegs and shorter hind legs, a thick
#   neck, a big head with a broad dark muzzle and a grin, two ROUND ears, a crest of coarse hair along neck and shoulders, a short tail
#   with a dark bushy tip, a sandy coat with dark spots, dark lower legs.
# DUST HYENA: the striped hyena of the steppe raids: the same downhill build, grey-brown with dark stripes across body and legs, a tall
#   bristling mane from the ears to the rump, a dark muzzle, pointed ears, a bushy tail; an enemy, so a warm accent: amber eyes and a red
#   open mouth on the bite.
# Frames as Creature reads them: 0-1 idle, 2-5 walk (a trot: diagonal pairs), 6 wind-up, 7 strike (the bite), 8 hurt, 9 deep wind-up,
# 10 follow-through, 11-12 walking toward you, 13-14 walking away. Side frames face right; feet on row 45.
from art92_cr3_rig import *

S = 48; G = 45


def side(f, P, k=1.0, body=(0, 0), head=(0, 0), legs=((1, -1), (-1, 1)), lift=(0, 0, 0, 0), tail=0.0, mouth=0.0, crouch=0, ears_back=False,
         squint=False, stretch=0.0, neck=0.0):
    """legs: ((near front dx, near hind dx), (far front dx, far hind dx)): each foot's distance ahead of where it stands; lift: how far
    each foot is off the ground (nf, nh, ff, fh). tail: swing in radians (up is positive). mouth: 0 shut to 1 wide open.
    neck: raises (negative) or drops (positive) the head on its neck, for the howl and the lunge."""
    bx, by = body[0], body[1] + crouch
    L = P['len']; D = P['depth']; sl = P.get('slope', 0.0)
    cx = P['cx'] + bx
    sy = P['back'] + by                                       # top of the shoulders
    hy_ = sy + sl                                             # top of the hips (lower on a hyena)
    shx = cx + L * 0.30 + stretch; hpx = cx - L * 0.32 - stretch * 0.5
    sh = (shx, sy + D * 0.55); hp = (hpx, hy_ + D * 0.45)
    (nf, nh), (ff, fh) = legs; lf = lift; lw = P['leg_w']
    ffl = P.get('fore', 0.0); hfl = P.get('hind', 0.0)
    layers = []

    def legs_of(c, bd, sk, far):
        b = P.get('feet', (0.8, -2.2, 1.4, 3.6))                 # where each foot stands at rest: near fore, far fore, near hind, far hind (from the joint)
        if far:
            quad_leg(c, (sh[0] - 1.6, sh[1] + 0.5), (sh[0] + b[1] + ff, G - lf[2]), bd, True, far=True, w=lw, up=lf[2], sock=sk, sock_h=P.get('sock', 0))
            quad_leg(c, (hp[0] - 0.6, hp[1] + 0.5), (hp[0] + b[3] + fh, G - lf[3]), bd, False, far=True, w=lw, up=lf[3], sock=sk, sock_h=P.get('sock', 0), hock=P.get('hock'), hock_back=P.get('hock_back', 2.2))
        else:
            quad_leg(c, sh, (sh[0] + b[0] + nf, G - lf[0]), bd, True, w=lw, up=lf[0], sock=sk, sock_h=P.get('sock', 0))
            quad_leg(c, hp, (hp[0] + b[2] + nh, G - lf[1]), bd, False, w=lw, up=lf[1], sock=sk, sock_h=P.get('sock', 0), hock=P.get('hock'), hock_back=P.get('hock_back', 2.2))

    # 1. the far legs, a step darker
    c0 = SC(S, k, 2); bd0 = c0.mat(f['body'], 3, f.get('first')); sk0 = c0.mat(f.get('socks', f['body']), 2, f.get('socks_first'))
    legs_of(c0, bd0, sk0 if f.get('socks') or P.get('sock') else None, True)
    layers.append(flat(c0))
    # 2. the tail, behind the haunch
    c1 = SC(S, k, 3); bd1 = c1.mat(f['body'], 3, f.get('first')); tp1 = c1.mat(f['tip'], 2, f.get('tip_first'))
    a = tail; tb = (hp[0] - 2.2, hy_ + P.get('tail_y', 1.0))
    if P['tail'] == 'hang':                                   # a jackal's short brush hangs, its dark tip clear of the hocks
        tpts = bez(tb, (tb[0] - 3.2, tb[1] + 2 - 2.4 * a), (tb[0] - 4.2 - 2.6 * a, tb[1] + P['tail_len'] - 5.0 * a), 9)
        tm = tube(c1, tpts, 1.9, P['tail_r'], bd1)
    else:                                                     # a hyena's thin tail ends in a dark bush
        tpts = bez(tb, (tb[0] - 2.6, tb[1] + 1.0 - 2.0 * a), (tb[0] - 3.8 - 2.0 * a, tb[1] + P['tail_len'] - 4.0 * a), 9)
        tm = tube(c1, tpts, 1.0, P['tail_r'], bd1)
    q = tpts[-1]; tipm = c1.ellipse(q[0] - 0.2, q[1] + 0.6, P['tail_r'] + 0.3, P['tail_r'] * 0.8) & tm
    if P['tail'] != 'hang':
        tipm = c1.ellipse(q[0], q[1] - 1.0, P['tail_r'] + 0.6, P['tail_r'] + 1.4); tipm |= tm & c1.ellipse(q[0], q[1], 3.0, 3.0)
    c1.sphere(tipm, tp1, q[0] - 0.5, q[1] - 1.4, 3.0, 3.4, amb=0.32)
    layers.append(flat(c1))
    # 3. the body, near legs, neck and head
    c = SC(S, k, 4); bd = c.mat(f['body'], 3, f.get('first')); bl = c.mat(f['belly'], 2, f.get('belly_first'))
    dk = c.mat(f['dark'], 2, f.get('dark_first')); sk = c.mat(f.get('socks', f['body']), 2, f.get('socks_first'))
    mz = c.mat(f.get('muzzle', f['dark']), 2, f.get('muzzle_first'))
    # torso: the chest and shoulders (higher and deeper on a hyena), the barrel, the haunch
    chest = (shx + 0.6, sy + D * 0.52); c.sphere(c.ellipse(chest[0], chest[1], P['chest'][0], P['chest'][1]), bd, chest[0] - 2, chest[1] - 2.4, P['chest'][0] + 2, P['chest'][1] + 2)
    bar = c.poly([(shx - 0.5, sy), (hpx + 0.5, hy_ + 0.4), (hpx, hy_ + D * 0.9), (shx, sy + D * 0.98)])
    c.sphere(bar, bd, cx - 2, sy + D * 0.15, L / 2.0 + 3, D * 0.9)
    c.sphere(c.ellipse(hpx + 0.6, hy_ + D * 0.45, P['haunch'], D * 0.5 + 0.2), bd, hpx - 1.4, hy_ + D * 0.1, P['haunch'] + 1.6, D * 0.6 + 1.2)
    # the pale underside and throat
    bely = sy + D * 0.92 + sl * 0.4
    c.sphere(c.poly([(shx - 1.0, sy + D * 0.75), (hpx + 2.6, hy_ + D * 0.72), (hpx + 3.4, hy_ + D * 0.9), (shx - 0.4, sy + D * 1.02)]) & (c.m == bd), bl, cx, bely - 2, L / 2.0, 3, amb=0.45)
    if f.get('saddle'):                                      # a dark blanket from the shoulders to the rump
        sd = c.mat(f['saddle'], 2, f.get('saddle_first'))
        th = P.get('saddle_th', 2.8)
        sm = c.poly([(shx + 1.6, sy - 1.0), (hpx - 1.4, hy_ - 1.0), (hpx - 1.0, hy_ + th * 0.8), (cx, (sy + hy_) / 2.0 + th + 0.6), (shx - 1.0, sy + th)]) & (c.m == bd)
        c.fill(sm, sd, 0.3)
    if f.get('spots'):                                        # a clear pattern of round spots on the flank and haunch
        sp_ = c.mat(f['spots'], 2, f.get('spots_first', f.get('dark_first')))
        for (u, v_, r_) in P.get('spot_at', ()):
            x_ = hpx + (shx - hpx) * u; y_ = sy + sl * (1 - u) + D * v_          # u: 0 at the hips, 1 at the shoulders; v_: down the flank
            c.fill(c.ellipse(x_, y_, r_, r_ * 0.8) & (c.m == bd), sp_, 0.42)
    if f.get('stripes'):                                      # dark stripes down the flank and the haunch
        st_ = c.mat(f['stripes'], 2, f.get('stripes_first', f.get('dark_first')))
        for u in P.get('stripe_at', ()):
            x_ = hpx + (shx - hpx) * u; y0 = sy + sl * (1 - u)
            c.fill(c.poly([(x_ - 0.6, y0 + 0.4), (x_ + 0.8, y0 + 0.4), (x_ + 0.2, y0 + D * 0.66), (x_ - 1.0, y0 + D * 0.62)]) & (c.m == bd), st_, 0.42)
    legs_of(c, bd, sk if (f.get('socks') or P.get('sock')) else None, False)
    # the neck up to the head
    hd = (shx + P['head'][0] + head[0], sy + P['head'][1] + head[1] + neck)
    nk = c.poly([(shx - 3.2, sy + 0.6), (hd[0] - 3.0, hd[1] - 2.2), (hd[0] + 1.2, hd[1] + 2.6), (shx + 3.2, sy + D * 0.62)])
    c.sphere(nk, bd, shx - 1, sy - 1, 5, 5)
    c.sphere(c.poly([(hd[0] - 0.5, hd[1] + 1.2), (shx + 3.4, sy + D * 0.66), (shx + 1.0, sy + D * 0.4), (hd[0] - 2.4, hd[1] + 1.0)]) & (c.m == bd), bl, hd[0], hd[1] + 2, 4, 4, amb=0.5)
    if P.get('mane'):                                         # a crest of coarse hair from the ears down the neck and over the shoulders
        mn = c.mat(f.get('mane', f['dark']), 2, f.get('mane_first'))
        mpts = [(hd[0] - 2.4, hd[1] - 2.6), (shx - 1.0, sy - 1.4), (cx, sy + sl * 0.5 - 0.6), (hpx + 2.0, hy_ - 0.2)]
        for i in range(len(mpts) - 1):
            (x0, y0), (x1, y1) = mpts[i], mpts[i + 1]; h0 = P['mane'] * (1.0 - 0.28 * i); h1 = P['mane'] * (1.0 - 0.28 * (i + 1))
            c.sphere(c.poly([(x0 - 0.6, y0 + 1.2), (x0, y0 - h0), (x1, y1 - h1), (x1 + 0.4, y1 + 1.2)]), mn, (x0 + x1) / 2.0, min(y0, y1) - 2, 5, 3, amb=0.35)
    if f.get('spikes'):
        spk = c.mat(f['spikes'], 2, f.get('spikes_first'))
        for t_ in (0.25, 0.5, 0.75):
            x_ = shx + (hpx - shx) * t_; y_ = sy + (hy_ - sy) * t_ - 0.2
            c.face(c.poly([(x_ - 1.3, y_ + 0.6), (x_ - 0.2, y_ - 3.2), (x_ + 1.2, y_ + 0.6)]), spk, (-0.5, -0.7, 0.5), amb=0.4)
    sx, sy_ = hd
    skull = c.ellipse(sx, sy_, P['skull'][0], P['skull'][1]); c.sphere(skull, bd, sx - 1, sy_ - 1.2, P['skull'][0] + 0.8, P['skull'][1] + 0.8)
    mL, mH = P['muzzle']; jaw_drop = mouth * P.get('gape', 2.6)
    up = c.poly([(sx + 1.0, sy_ - 1.6), (sx + 1.6 + mL, sy_ + 0.1), (sx + 1.4 + mL, sy_ + 1.3), (sx + 1.0, sy_ + mH - 0.4)])
    c.face(up, bd, (0.1, -0.6, 0.8), amb=0.38)
    if f.get('muzzle'): c.fill(up & c.rect(sx + 1.4 + mL * 0.45, sy_ - 2, sx + 3 + mL, sy_ + 3), mz, 0.42)
    jaw = c.poly([(sx - 1.0, sy_ + 1.0), (sx + mL + 0.8, sy_ + 1.4 + jaw_drop * 0.7), (sx + mL - 0.2, sy_ + 2.6 + jaw_drop), (sx + 0.2, sy_ + 2.8 + jaw_drop * 0.4)])
    c.face(jaw, bl if not f.get('muzzle') else mz, (0, 0.4, 1.0), amb=0.45)
    if mouth > 0.2:
        mo = c.mat(f.get('mouth', 'petal_red'), 2, f.get('mouth_first', 1))
        c.fill(c.poly([(sx + 1.6, sy_ + 0.9), (sx + mL + 0.8, sy_ + 1.0 + jaw_drop * 0.25), (sx + mL - 0.2, sy_ + 1.5 + jaw_drop * 0.75), (sx + 1.4, sy_ + 1.8)]), mo, 0.45)
        tc = PAL.col('salt', 3)
        c.put(sx + mL + 0.4, sy_ + 1.0, tc); c.put(sx + mL - 0.4, sy_ + 1.4 + jaw_drop * 0.6, tc)
    c.sphere(c.ellipse(sx - 0.8, sy_ + 1.2, 2.0, 1.3) & skull, bl if not f.get('muzzle') else bd, sx - 1, sy_ + 0.4, 3, 2, amb=0.45)
    # ears: tall and pointed on a jackal, round on a hyena; the far one first, a step darker
    for kk, (ex, lean) in enumerate(((-1.3, -0.8), (0.9, 0.3))):
        far = kk == 0; eh = P['ear_h'] * (0.55 if ears_back else 1.0); ew = P['ear_w']
        ebx = sx + ex - (1.6 if ears_back else 0); eby = sy_ - P['skull'][1] + 1.2
        if P['ears'] == 'round':
            em = c.ellipse(ebx - (1.0 if ears_back else 0), eby - eh * 0.6, ew, eh * 0.62)
            c.sphere(em, bd, ebx - 1, eby - eh, ew + 1, eh, amb=0.3 - 0.14 * far)
            if not ears_back and not far: c.fill(c.ellipse(ebx - 0.1, eby - eh * 0.55, ew * 0.45, eh * 0.36) & em, dk, 0.4)
        else:
            top = (ebx + lean - (3.0 if ears_back else 0), eby - eh + (0.4 if ears_back else 0))
            em = c.poly([(ebx - ew, eby + 0.8), top, (ebx + ew, eby + 0.8)]); c.face(em, bd, (-0.4, -0.6, 0.6), amb=0.3 - 0.14 * far)
            if not ears_back and not far: c.fill(em & c.poly([(ebx - ew * 0.2, eby + 0.6), (top[0] + 0.3, top[1] + 2.0), (ebx + ew * 0.9, eby + 0.6)]), dk, 0.42)
            if P.get('ear_tip') and not ears_back: c.fill(em & c.ellipse(top[0], top[1] + 0.6, 1.2, 1.4), dk, 0.3)
    if f.get('horns'):
        hm = c.mat(f['horns'], 2, f.get('horns_first'))
        c.face(c.poly([(sx - 0.6, sy_ - P['skull'][1] + 0.8), (sx - 1.6, sy_ - P['skull'][1] - 2.0), (sx + 0.8, sy_ - P['skull'][1] + 0.6)]), hm, (-0.5, -0.5, 0.7), amb=0.5)
    nose = (sx + 1.4 + mL, sy_ - 0.1); c.put(nose[0], nose[1], PAL.col('ink', 1))
    ex_, ey_ = sx + 1.0, sy_ - 0.9
    if squint: c.put(ex_ - 1, ey_ + 0.4, PAL.col('ink', 1)); c.put(ex_, ey_ + 0.4, PAL.col('ink', 1))
    else:
        c.put(ex_, ey_, PAL.col(*f['eye']))
        if P.get('brow'): c.put(ex_ - 1, ey_ - 1, PAL.col(f['dark'], 1)); c.put(ex_, ey_ - 1, PAL.col(f['dark'], 1))
    layers.append(flat(c))
    return compose(layers)


def front(f, P, k=1.0, step=0):
    """Walking toward you: the head and ears on top, the pale throat and chest, the two forelegs (one lifted), the hind legs just
    showing behind and outside them, a step darker."""
    c = SC(S, k, 4); bd = c.mat(f['body'], 3, f.get('first')); bl = c.mat(f['belly'], 2, f.get('belly_first')); dk = c.mat(f['dark'], 2, f.get('dark_first'))
    sk = c.mat(f.get('socks', f['body']), 2, f.get('socks_first')); mz = c.mat(f.get('muzzle', f['dark']), 2, f.get('muzzle_first'))
    F = P['front']; mid = 24; hy = F['head_y']; hr = F['head']; cy = F['chest_y']; cr = F['chest']
    hasock = bool(f.get('socks') or P.get('sock')); sh_ = P.get('sock', 3)
    for kk, lx in enumerate((mid - F['hind_x'], mid + F['hind_x'])):             # hind legs behind, a step darker
        up = 1 if kk != step % 2 else 0
        m = limb(c, [(lx, cy + 1), (lx, G - up)], [P['leg_w'] + 0.6, P['leg_w']], bd, far=True)
        if hasock: c.fill(m & c.rect(0, G - sh_ + 1 - up, S, S), sk, 0.22)
    if F.get('rump'): c.sphere(c.ellipse(mid, cy + 0.5, F['rump'], cr[1] - 0.6), bd, mid - 2, cy - 2, F['rump'] + 2, cr[1] + 1, base=-0.12)
    c.sphere(c.ellipse(mid, cy, cr[0], cr[1]), bd, mid - 1.8, cy - 2.4, cr[0] + 1.6, cr[1] + 1.4)
    c.sphere(c.ellipse(mid, cy + 0.2, cr[0] * 0.5, cr[1] * 0.82), bl, mid - 1, cy - 1, 3.5, cr[1], amb=0.5)
    if P.get('mane'):
        mn = c.mat(f.get('mane', f['dark']), 2, f.get('mane_first'))
        c.sphere(c.ellipse(mid, cy - cr[1] + 0.6, cr[0] * 0.5, 2.0), mn, mid - 1, cy - cr[1] - 1, 4, 3, amb=0.35)
    if f.get('spikes'):
        spk = c.mat(f['spikes'], 2, f.get('spikes_first'))
        for sx_ in (-cr[0] + 1.4, cr[0] - 1.4): c.face(c.poly([(mid + sx_ - 1.2, cy - cr[1] + 2.4), (mid + sx_ + (0.6 if sx_ > 0 else -0.6), cy - cr[1] - 1.6), (mid + sx_ + 1.2, cy - cr[1] + 2.4)]), spk, (-0.5, -0.7, 0.5), amb=0.4)
    for kk, lx in enumerate((mid - F['leg_x'], mid + F['leg_x'])):
        up = 1 if kk == step % 2 else 0
        m = limb(c, [(lx, cy + 1), (lx, cy + 5), (lx, G - up)], [P['leg_w'] + 1.0, P['leg_w'] + 0.2, P['leg_w']], bd)
        if hasock: c.fill(m & c.rect(0, G - sh_ + 1 - up, S, S), sk, 0.42)
        c.fill(c.ellipse(lx, G - up + 0.1, P['leg_w'] / 2.0 + 0.4, 0.7), sk if hasock else bd, 0.4)
    # the head: skull, muzzle toward us, ears
    for sgn in (-1, 1):
        ex0 = mid + sgn * (hr[0] - 1.0)
        if P['ears'] == 'round':
            em = c.ellipse(ex0 + sgn * 0.9, hy - hr[1] - P['ear_h'] * 0.3, P['ear_w'] + 0.4, P['ear_h'] * 0.62)
            c.sphere(em, bd, ex0 - 1, hy - hr[1] - P['ear_h'], 2.5, 3, amb=0.3)
            c.fill(c.ellipse(ex0 + sgn * 0.9, hy - hr[1] - P['ear_h'] * 0.25, P['ear_w'] * 0.5, P['ear_h'] * 0.36) & em, dk, 0.4)
        else:
            tip = (ex0 + sgn * 1.2, hy - hr[1] - P['ear_h'] + 1.0)
            em = c.poly([(ex0 - P['ear_w'] - 0.2, hy - hr[1] + 1.8), tip, (ex0 + P['ear_w'] + 0.2, hy - hr[1] + 1.4)]); c.face(em, bd, (-0.3, -0.6, 0.7), amb=0.3)
            c.fill(em & c.poly([(ex0 - P['ear_w'] * 0.45, hy - hr[1] + 1.2), (tip[0], tip[1] + 1.8), (ex0 + P['ear_w'] * 0.55, hy - hr[1] + 1.0)]), dk, 0.42)
    hm = c.ellipse(mid, hy, hr[0], hr[1]); c.sphere(hm, bd, mid - 1.4, hy - 1.6, hr[0] + 1, hr[1] + 1)
    mw = F.get('muzzle', 1.8)
    c.face(c.poly([(mid - mw, hy + 0.4), (mid + mw, hy + 0.4), (mid + mw * 0.75, hy + hr[1] + 1.6), (mid - mw * 0.75, hy + hr[1] + 1.6)]), mz if f.get('muzzle') else bl, (0, 0.3, 1), amb=0.5)
    if f.get('horns'):
        hn = c.mat(f['horns'], 2, f.get('horns_first'))
        for sgn in (-1, 1): c.face(c.poly([(mid + sgn * 1.4 - 0.9, hy - hr[1] + 0.8), (mid + sgn * 1.9, hy - hr[1] - 2.2), (mid + sgn * 1.4 + 0.9, hy - hr[1] + 0.8)]), hn, (-0.5, -0.5, 0.7), amb=0.5)
    c.put(mid - 1, hy + hr[1] + 0.4, PAL.col('ink', 1)); c.put(mid, hy + hr[1] + 0.4, PAL.col('ink', 1))
    c.put(mid - 2, hy - 0.6, PAL.col(*f['eye'])); c.put(mid + 1, hy - 0.6, PAL.col(*f['eye']))
    return finish(c)


def back(f, P, k=1.0, step=0):
    """Walking away: the backs of the ears and head over the rump, the tail hanging between two hind legs."""
    c = SC(S, k, 5); bd = c.mat(f['body'], 3, f.get('first')); dk = c.mat(f['dark'], 2, f.get('dark_first')); tp = c.mat(f['tip'], 2, f.get('tip_first'))
    sk = c.mat(f.get('socks', f['body']), 2, f.get('socks_first'))
    F = P['front']; mid = 24; hy = F['head_y']; hr = F['head']; cy = F['chest_y']; cr = F['chest']
    hasock = bool(f.get('socks') or P.get('sock')); sh_ = P.get('sock', 3)
    for sgn in (-1, 1):
        ex0 = mid + sgn * (hr[0] - 1.0)
        if P['ears'] == 'round': c.sphere(c.ellipse(ex0 + sgn * 0.9, hy - hr[1] - P['ear_h'] * 0.3, P['ear_w'] + 0.4, P['ear_h'] * 0.62), dk, ex0 - 1, hy - hr[1] - P['ear_h'], 2.5, 3, amb=0.32)
        else:
            tip = (ex0 + sgn * 1.2, hy - hr[1] - P['ear_h'] + 1.0)
            c.face(c.poly([(ex0 - P['ear_w'] - 0.2, hy - hr[1] + 1.8), tip, (ex0 + P['ear_w'] + 0.2, hy - hr[1] + 1.4)]), dk, (-0.3, -0.6, 0.7), amb=0.35)
    c.sphere(c.ellipse(mid, hy, hr[0] - 0.2, hr[1] - 0.2), bd, mid - 1.4, hy - 1.6, hr[0] + 1, hr[1] + 1)
    for kk, lx in enumerate((mid - F['hind_x'] + 0.6, mid + F['hind_x'] - 0.6)):
        up = 1 if kk == step % 2 else 0
        m = limb(c, [(lx, cy + 1), (lx + (0.8 if kk == 0 else -0.8), cy + 5.5), (lx, G - up)], [P['leg_w'] + 1.6, P['leg_w'] + 0.4, P['leg_w']], bd)
        if hasock: c.fill(m & c.rect(0, G - sh_ + 1 - up, S, S), sk, 0.42)
    rr = F.get('rump', cr[0] + 0.4)
    c.sphere(c.ellipse(mid, cy - 0.4, rr, cr[1] + 0.6), bd, mid - 1.8, cy - 3, rr + 2, cr[1] + 2)
    if f.get('saddle'):
        sd = c.mat(f['saddle'], 2, f.get('saddle_first')); c.sphere(c.ellipse(mid, cy - cr[1] + 1.6, rr * 0.62, 2.4) & (c.m == bd), sd, mid - 1, cy - cr[1], 4, 3)
    if P.get('mane'):
        mn = c.mat(f.get('mane', f['dark']), 2, f.get('mane_first')); c.sphere(c.ellipse(mid, cy - cr[1] + 1.4, 1.4, 3.0), mn, mid - 0.6, cy - cr[1], 2.5, 4, amb=0.35)
    if f.get('spikes'):
        spk = c.mat(f['spikes'], 2, f.get('spikes_first'))
        for dx_ in (-2.6, 2.6): c.face(c.poly([(mid + dx_ - 1.2, cy - cr[1] + 1.8), (mid + dx_, cy - cr[1] - 1.8), (mid + dx_ + 1.2, cy - cr[1] + 1.8)]), spk, (-0.5, -0.7, 0.5), amb=0.4)
    sw = 1 if step % 2 else -1; t0 = (mid, cy - 1.0)
    if P['tail'] == 'hang': tpts = bez(t0, (mid + sw * 0.5, cy + 3), (mid + sw * 1.2, cy + 1 + P['tail_len'] * 0.8), 7); tm = tube(c, tpts, 1.8, P['tail_r'], bd)
    else: tpts = bez(t0, (mid + sw * 0.5, cy + 3), (mid + sw * 1.0, cy + 1 + P['tail_len'] * 0.8), 7); tm = tube(c, tpts, 1.0, P['tail_r'] - 0.3, bd)
    q = tpts[-1]; c.sphere(c.ellipse(q[0], q[1] - 0.4, P['tail_r'] + 0.1, P['tail_r'] + 0.7) | (tm & c.ellipse(q[0], q[1], 2.4, 2.4)), tp, q[0] - 0.5, q[1] - 1.4, 3.0, 3.4, amb=0.32)
    return finish(c)


def frames(f, P, k=1.0):
    S_ = lambda **kw: side(f, P, k, **kw)
    return [
        S_(legs=((1, -1), (-1, 1)), tail=0.1),                                                    # 0 idle
        S_(head=(0, 1), legs=((1, -1), (-1, 1)), tail=0.25),                                      # 1 idle: breath, the head dips, the tail stirs
        S_(legs=((4, -4), (-3, 3)), tail=0.0),                                                    # 2 walk: near fore and far hind reach
        S_(body=(0, -1), legs=((0, 1), (1, -1)), lift=(0, 2, 2, 0), tail=0.15),                   # 3 passing: the other diagonal swings through
        S_(legs=((-3, 4), (4, -4)), tail=0.0),                                                    # 4 walk: far fore and near hind reach
        S_(body=(0, -1), legs=((1, -1), (0, 1)), lift=(2, 0, 0, 2), tail=0.15),                   # 5 passing
        S_(body=(-2, 0), head=(0, 2), legs=((3, 1), (2, 2)), tail=0.35, crouch=2, ears_back=True),         # 6 wind-up: gathers, head low
        S_(body=(2, -1), head=(2, 1), legs=((4, -4), (3, -3)), lift=(1, 0, 0, 0), tail=-0.15, mouth=1.0, stretch=1.0),   # 7 strike: the bite
        S_(body=(-2, 0), head=(-1, -1), legs=((-1, 2), (1, 1)), tail=0.5, ears_back=True, squint=True),   # 8 hurt: flinches back
        S_(body=(-3, 0), head=(0, 3), legs=((4, 2), (3, 2)), tail=0.45, crouch=3, ears_back=True, mouth=0.4),   # 9 deep wind-up: a snarl
        S_(body=(1, 0), head=(1, 0), legs=((3, -2), (2, -2)), tail=0.0, stretch=0.8, mouth=0.3),           # 10 follow-through
        front(f, P, k, 0), front(f, P, k, 1),
        back(f, P, k, 0), back(f, P, k, 1),
    ]


# ------------------------------------------------------------------ the species
JACKAL = dict(len=15.0, depth=6.6, back=30.0, cx=21.0, slope=0.4, haunch=3.6, chest=(3.8, 4.0), leg_w=2.0, tail='hang', tail_len=6.5, tail_r=2.6, tail_y=0.6,
              head=(6.4, -3.6), skull=(3.2, 2.7), muzzle=(4.6, 1.8), ears='point', ear_h=6.0, ear_w=1.9, brow=False, hock=4.6, hock_back=2.4,
              front=dict(head_y=26.6, head=(3.8, 3.2), chest_y=33.0, chest=(4.8, 4.4), leg_x=2.6, hind_x=3.8, muzzle=1.5))
HYENA = dict(len=17.0, depth=7.8, back=28.4, cx=21.0, slope=2.6, haunch=3.4, chest=(4.4, 4.6), leg_w=2.4, tail='tuft', tail_len=6.5, tail_r=1.5,
             head=(7.0, 0.4), skull=(3.7, 3.2), muzzle=(3.6, 2.6), ears='round', ear_h=3.2, ear_w=1.6, mane=2.2, brow=True, gape=3.0, sock=4,
             spot_at=((0.18, 0.30, 1.0), (0.42, 0.22, 1.1), (0.62, 0.40, 1.0), (0.30, 0.62, 0.9), (0.80, 0.34, 0.9), (0.52, 0.66, 0.9), (0.05, 0.55, 0.9)),
             stripe_at=(0.15, 0.36, 0.57, 0.78),
             front=dict(head_y=26.4, head=(4.4, 3.8), chest_y=32.6, chest=(5.6, 5.0), leg_x=3.0, hind_x=4.4, muzzle=2.2))
DHYENA = dict(len=17.0, depth=7.8, back=28.4, cx=21.0, slope=2.6, haunch=3.4, chest=(4.4, 4.6), leg_w=2.4, tail='tuft', tail_len=6.5, tail_r=1.8,
              head=(7.0, 0.6), skull=(3.7, 3.1), muzzle=(3.8, 2.4), ears='point', ear_h=4.2, ear_w=1.6, mane=2.6, brow=True, gape=3.4,
              stripe_at=(0.10, 0.28, 0.46, 0.64, 0.82),
              front=dict(head_y=26.6, head=(4.4, 3.8), chest_y=32.6, chest=(5.6, 5.0), leg_x=3.0, hind_x=4.4, muzzle=2.2))

JACKAL_FORMS = [
    {'name': 'common', 'body': 'wood_light', 'first': 1, 'belly': 'fur_cream', 'belly_first': 2, 'dark': 'hair_brown', 'saddle': 'hair_brown', 'saddle_first': 1,
     'tip': 'hair_brown', 'tip_first': 1, 'eye': ('ink', 0)},
    {'name': 'Wildmark', 'body': 'clay', 'first': 2, 'belly': 'wood_light', 'belly_first': 3, 'dark': 'bark', 'saddle': 'bark', 'saddle_first': 1,
     'tip': 'bark', 'tip_first': 1, 'socks': 'bark', 'socks_first': 1, 'eye': ('ink', 0)},
    {'name': 'Pale', 'body': 'cloth_white', 'first': 2, 'belly': 'salt', 'belly_first': 3, 'dark': 'stone_warm', 'saddle': 'stone_warm', 'saddle_first': 3,
     'tip': 'stone_warm', 'tip_first': 3, 'eye': ('petal_red', 1)},
    {'name': 'Ember', 'body': 'hair_auburn', 'first': 1, 'belly': 'hair_ginger', 'belly_first': 3, 'dark': 'skin_6', 'saddle': 'skin_6', 'saddle_first': 1,
     'tip': 'fire', 'tip_first': 2, 'spikes': 'fire', 'spikes_first': 2, 'eye': ('ink', 0)},
    {'name': 'Gilded', 'body': 'gold', 'first': 2, 'belly': 'cloth_yellow', 'belly_first': 3, 'dark': 'leaf_gold', 'saddle': 'leaf_gold', 'saddle_first': 1,
     'tip': 'petal_white', 'tip_first': 2, 'horns': 'marble', 'horns_first': 2, 'eye': ('ink', 0)},
]
HYENA_FORMS = [
    {'name': 'common', 'body': 'desert', 'first': 3, 'belly': 'sand', 'belly_first': 4, 'dark': 'soil', 'dark_first': 3, 'tip': 'soil', 'tip_first': 2,
     'socks': 'soil', 'socks_first': 3, 'mane': 'soil', 'mane_first': 3, 'muzzle': 'soil', 'muzzle_first': 2, 'spots': 'soil', 'eye': ('ink', 0)},
    {'name': 'Wildmark', 'body': 'barrens', 'first': 4, 'belly': 'sand', 'belly_first': 3, 'dark': 'bark', 'dark_first': 1, 'tip': 'bark', 'tip_first': 1,
     'socks': 'bark', 'socks_first': 1, 'mane': 'mud', 'mane_first': 2, 'muzzle': 'bark', 'muzzle_first': 1, 'stripes': 'bark', 'eye': ('ink', 0)},
    {'name': 'Pale', 'body': 'cloth_white', 'first': 2, 'belly': 'salt', 'belly_first': 3, 'dark': 'stone_warm', 'dark_first': 3, 'tip': 'stone_warm', 'tip_first': 2,
     'socks': 'skin_2', 'socks_first': 2, 'mane': 'stone_warm', 'mane_first': 3, 'muzzle': 'skin_2', 'muzzle_first': 2, 'spots': 'stone_warm', 'eye': ('petal_red', 1)},
    {'name': 'Storm', 'body': 'cloth_navy', 'first': 2, 'belly': 'cloth_blue', 'belly_first': 3, 'dark': 'ink', 'dark_first': 1, 'tip': 'cloth_yellow', 'tip_first': 2,
     'socks': 'cloth_navy', 'socks_first': 0, 'mane': 'cloth_yellow', 'mane_first': 2, 'muzzle': 'cloth_navy', 'muzzle_first': 0, 'spots': 'ink', 'eye': ('cloth_yellow', 3)},
    {'name': 'Gilded', 'body': 'gold', 'first': 2, 'belly': 'cloth_yellow', 'belly_first': 3, 'dark': 'leaf_gold', 'dark_first': 1, 'tip': 'petal_white', 'tip_first': 2,
     'socks': 'leaf_gold', 'socks_first': 1, 'mane': 'petal_white', 'mane_first': 2, 'muzzle': 'leaf_gold', 'muzzle_first': 1, 'spots': 'leaf_gold', 'horns': 'marble', 'horns_first': 2, 'eye': ('ink', 0)},
]
DHYENA_FORMS = [
    {'name': 'common', 'body': 'stone_warm', 'first': 2, 'belly': 'stone_warm', 'belly_first': 3, 'dark': 'soil', 'dark_first': 1, 'tip': 'soil', 'tip_first': 1,
     'mane': 'soil', 'mane_first': 1, 'muzzle': 'soil', 'muzzle_first': 1, 'stripes': 'soil', 'eye': ('cloth_orange', 3), 'mouth': 'petal_red'},
]
SPECIES = {'dust_jackal': (JACKAL, JACKAL_FORMS), 'laughing_hyena': (HYENA, HYENA_FORMS), 'foe_dusthyena': (DHYENA, DHYENA_FORMS)}


def rows(sid, k=1.0):
    P_, forms = SPECIES[sid]; return [frames(f, P_, k) for f in forms]


if __name__ == '__main__':
    import sys
    for sid in (sys.argv[1:] or SPECIES):
        rs = rows(sid)
        sheet([(n, im) for n, im in zip(FRAME_NAMES, rs[0])], os.path.join(PREVIEW, '%s_frames.png' % sid), scale=4, cols=8, bg=PAL.col('desert', 5), title=sid)
        sheet([(f['name'], fr[0]) for f, fr in zip(SPECIES[sid][1], rs)], os.path.join(PREVIEW, '%s_forms.png' % sid), scale=4, cols=5, bg=PAL.col('desert', 5), title=sid)
        rep = check_frames(sid, rs); print(sid, 'pass', sum(r['pass'] for r in rep), '/', len(rep), 'box', used_box([im for fr in rs for im in fr[:11]]))
        for r in rep:
            if not r['pass']: print(report_line(r))
