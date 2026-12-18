# 0.92.0 (cr3): the Drylands' birds, 48 px frames.
# STEPPE RUNNER (Stormcrag Steppe): a roadrunner: a slim sandy body held level, a pale belly, a long neck stretched forward and up, a
#   small head with a long straight orange beak and a shaggy blue crest swept back, a very long straight blue tail with a dark tip, two
#   small wings folded flat, two long bare orange legs, three toes forward and one back.
# DUNE STRIDER (Sunscar Dunes): an ostrich: a big egg-shaped body of dark feathers, small wings edged with white plumes, a white plume
#   tail, very long bare pale legs, two toes a foot (one much bigger), a very long thin bare neck, a small flat head with large eyes and a
#   broad flat beak.
# CARRION BIRD (Bone Barrens): a vulture, waiting: a big dark body held upright and hunched, two huge wings, a long bare pink neck in an S
#   with a ruff of pale fluffy feathers at its base, a small bald pink head, a heavy hooked pale beak dark at the tip, two thick scaly legs.
# BONE VULTURE (foe_vulture, an enemy of the Stormcrag Steppe): a lappet-faced vulture whose bare head is as pale as a skull: dark brown
#   plumage, a pale ruff, a heavy dark hooked beak, a red eye; it leaps onto its prey, wings up and talons out.
# STORM HAWK (Stormcrag Steppe): always on the wing: a compact hawk, a rounded head, a fierce brow, a short hooked yellow beak, two long
#   broad wings with splayed finger primaries and a yellow band across each, a fanned tail, yellow feet with talons, dark slate above,
#   pale below. It dives with its talons thrown forward.
# Two legs: the backward joint is the ankle (the knee hides in the feathers). Frames as Creature reads them: 0-1 idle, 2-5 walk,
# 6 wind-up, 7 strike, 8 hurt, 9 deep wind-up, 10 follow-through, 11-12 toward you, 13-14 away. Side frames face right.
from art92_cr3_rig import *

S = 48; G = 45


def bird_leg(c, hip, foot, mat, far=False, w=1.6, toes=3, toe_mat=None, ankle_back=2.0, ankle_h=None, lift=0.0, thick=False):
    """A bird's leg: from the hip down and back to the ANKLE (the joint that bends backward), then the bare shank down to the foot,
    the toes spread along the ground (three forward and one back, or an ostrich's two)."""
    ah = ankle_h if ankle_h is not None else (foot[1] - hip[1]) * 0.5
    ank = (foot[0] - ankle_back + lift * 0.6, foot[1] - ah + lift * 0.3)
    m = limb(c, [hip, ank, foot], [w + (1.2 if thick else 0.6), w, w], mat, far=far)
    tm = toe_mat if toe_mat is not None else mat; lt = 0.42 - (0.2 if far else 0)
    fx, fy = foot
    if lift > 0.6:                                                        # a lifted foot: the toes curl under
        c.fill(c.rect(fx - 0.5, fy, fx + 1.5, fy + 1), tm, lt)
    elif toes == 2:
        c.fill(c.rect(fx - 0.5, fy, fx + 3.0, fy + 1), tm, lt)
    else:
        c.fill(c.rect(fx - 1.6, fy, fx + 2.6, fy + 1), tm, lt)
    return m


# ------------------------------------------------------------------ walking birds
def walker_side(f, P, k=1.0, body=(0, 0), step=0, head=(0, 0), neck=0.0, wing=0.0, tail=0.0, mouth=0.0, squint=False, crouch=0, lunge=0.0, hop=0.0):
    """step: 0 rest, 1-4 the walk (contact, passing, contact, passing); wing: 0 folded .. 1 spread up; neck: the head drawn back (-)
    or thrust out (+); lunge: the whole bird thrown forward (the strike); hop: off the ground (the leap)."""
    bx, by = body[0], body[1] + crouch - hop
    cx, cy = P['cx'] + bx, P['cy'] + by; L, D = P['body']; tilt = P.get('tilt', 0.0)
    hip = (cx - L * 0.12, cy + D * 0.55)
    stride = P['stride']
    pos = [(0.0, 0.0, 0.0, 0.0), (stride, 0.0, -stride, 0.0), (0.0, 2.2, 0.0, 0.0), (-stride, 0.0, stride, 0.0), (0.0, 0.0, 0.0, 2.2)][step]
    if hop: pos = (2.0, 2.5, 1.0, 2.5)
    nf, nl, ff, fl = pos                                                  # near foot dx and lift, far foot dx and lift
    layers = []
    c0 = SC(S, k, 2); lg0 = c0.mat(f['legs'], 2, f.get('legs_first'))
    bird_leg(c0, (hip[0] - 0.8, hip[1]), (hip[0] + ff + P.get('foot_dx', 0.6) - 1.0, G - fl - hop * 0.3), lg0, far=True, w=P['leg_w'], toes=P.get('toes', 3),
             ankle_back=P.get('ankle_back', 2.0), ankle_h=P.get('ankle_h'), lift=fl, thick=P.get('thick', False))
    if P.get('wing_far') and wing > 0.3:                                  # the far wing, raised behind the body
        wg0 = c0.mat(f['wing'], 3, f.get('wing_first'))
        wp = [(cx + 1.0, cy - D * 0.4), (cx - 2.0, cy - D * 0.4 - 7.0 * wing), (cx - 8.0, cy - D * 0.3 - 9.0 * wing), (cx - 6.0, cy - 0.6)]
        c0.sphere(c0.poly(wp), wg0, cx - 3, cy - 6, 8, 6, base=-0.18)
    layers.append(flat(c0))
    c1 = SC(S, k, 3); tl = c1.mat(f['tail'], 3, f.get('tail_first'))
    tb = (cx - L * 0.52, cy - D * 0.1)
    ta = math.radians(P['tail_ang'] + tail * 18)
    te = (tb[0] - math.cos(ta) * P['tail_len'], tb[1] - math.sin(ta) * P['tail_len'])
    if P.get('tail_kind') == 'plume':                                      # an ostrich's white plumes, a fluffy fan
        fleece(c1, [(tb[0] - 2.0, tb[1] - 1.6, 3.2, 2.4), (tb[0] - 3.6, tb[1] + 0.6, 2.6, 2.4), (tb[0] - 1.4, tb[1] + 1.6, 2.4, 2.0)], tl, (tb[0] - 2, tb[1] - 1), (4, 3.5), rim=0.0, big_k=0.9)
    else:
        tw = P.get('tail_w', 1.6)
        tm = c1.poly([(tb[0] + 0.6, tb[1] - tw), (te[0], te[1] - tw * 0.6), (te[0] - 0.4, te[1] + tw * 0.6), (tb[0] + 0.6, tb[1] + tw)])
        c1.sphere(tm, tl, (tb[0] + te[0]) / 2.0, tb[1] - 2, P['tail_len'] / 2.0 + 1, 3)
        if f.get('tail_tip'):
            tt = c1.mat(f['tail_tip'], 2, f.get('tail_tip_first')); c1.fill(tm & c1.ellipse(te[0], te[1], 2.6, 2.6), tt, 0.4)
    layers.append(flat(c1))
    c = SC(S, k, 4); bd = c.mat(f['body'], 3, f.get('first')); bl = c.mat(f['belly'], 2, f.get('belly_first')); lg = c.mat(f['legs'], 2, f.get('legs_first'))
    wg = c.mat(f['wing'], 3, f.get('wing_first')); nk = c.mat(f['neck'], 3, f.get('neck_first')); bk = c.mat(f['beak'], 2, f.get('beak_first'))
    # the body: an egg, belly pale below
    bm = c.ellipse(cx, cy, L / 2.0, D / 2.0); c.sphere(bm, bd, cx - 2, cy - D * 0.4, L / 2.0 + 2, D / 2.0 + 1.5)
    c.sphere(c.ellipse(cx + L * 0.08, cy + D * 0.28, L * 0.36, D * 0.26) & bm, bl, cx, cy + D * 0.1, L / 2.0, D / 2.0, amb=0.45)
    # the folded wing over the body (or raised)
    if wing <= 0.3:
        wk = P.get('wing_k', 1.0)
        wpts = [(cx + L * 0.32 * wk, cy - D * 0.38), (cx - L * 0.12, cy - D * 0.5), (cx - L * 0.55, cy - D * 0.05 + P.get('wing_drop', 0)), (cx - L * 0.1, cy + D * 0.28 * wk)]
        wm = c.poly(wpts); c.sphere(wm, wg, cx - 2, cy - D * 0.5, L * 0.5, D * 0.6)
        if f.get('wing_edge'):
            we = c.mat(f['wing_edge'], 2, f.get('wing_edge_first')); c.fill(wm & c.poly([(cx - L * 0.4, cy - D * 0.2), (cx - L * 0.58, cy - D * 0.05 + P.get('wing_drop', 0)), (cx - L * 0.2, cy + D * 0.3), (cx - L * 0.1, cy + D * 0.1)]), we, 0.55)
        if f.get('band'):
            bn = c.mat(f['band'], 2, f.get('band_first')); c.fill(wm & c.ellipse(cx - L * 0.12, cy - D * 0.05, 0.9, D * 0.5), bn, 0.5)
    else:
        wpts = [(cx + L * 0.25, cy - D * 0.3), (cx + 1.0, cy - D * 0.4 - 8.0 * wing), (cx - 6.0, cy - D * 0.3 - 10.0 * wing), (cx - 7.0, cy - D * 0.1 - 6.0 * wing), (cx - L * 0.3, cy + 0.4)]
        wm = c.poly(wpts); c.sphere(wm, wg, cx - 2, cy - 6, 8, 7)
        if f.get('wing_edge'):
            we = c.mat(f['wing_edge'], 2, f.get('wing_edge_first')); c.fill(wm & c.poly([(cx - 6.0, cy - D * 0.3 - 10.0 * wing), (cx - 7.4, cy - D * 0.1 - 6.0 * wing), (cx - 4.0, cy - D * 0.1 - 5.0 * wing), (cx - 3.0, cy - D * 0.3 - 8.0 * wing)]), we, 0.55)
    if f.get('crystals') or f.get('spikes') or f.get('moss'):
        key = 'crystals' if f.get('crystals') else ('spikes' if f.get('spikes') else 'moss'); em = c.mat(f[key], 2, f.get(key + '_first'))
        for dx_ in (-2.6, 0.6):
            if key == 'moss': c.sphere(c.ellipse(cx + dx_, cy - D * 0.5, 1.6, 1.1), em, cx + dx_ - 0.5, cy - D * 0.5 - 0.6, 2, 1.6, amb=0.4)
            else: c.face(c.poly([(cx + dx_ - 1.1, cy - D * 0.42), (cx + dx_ + 0.2, cy - D * 0.42 - 3.0), (cx + dx_ + 1.2, cy - D * 0.42)]), em, (-0.5, -0.7, 0.5), amb=0.4)
    # near leg
    bird_leg(c, hip, (hip[0] + nf + P.get('foot_dx', 0.6), G - nl - hop * 0.3), lg, w=P['leg_w'], toes=P.get('toes', 3), ankle_back=P.get('ankle_back', 2.0),
             ankle_h=P.get('ankle_h'), lift=nl, thick=P.get('thick', False))
    # the neck and head
    nb = (cx + L * 0.38, cy - D * 0.2); hx, hy = cx + P['head'][0] + head[0] + neck * 1.6 + lunge, cy + P['head'][1] + head[1] - neck * 0.3
    if P.get('ruff'):
        rf = c.mat(f['ruff'], 2, f.get('ruff_first'))
        fleece(c, [(nb[0] - 0.6, nb[1] - 0.6, 2.8, 2.2), (nb[0] + 1.0, nb[1] + 0.6, 2.4, 2.0)], rf, (nb[0], nb[1] - 1), (3, 2.6), rim=0.0, big_k=0.9)
    mid_ = ((nb[0] + hx) / 2.0 + P.get('neck_s', 0.0), (nb[1] + hy) / 2.0)
    npts = bez(nb, mid_, (hx - 0.6, hy + 1.0), 10)
    tube(c, npts, P['neck_w'][0], P['neck_w'][1], nk)
    hr = P['head_r']; c.sphere(c.ellipse(hx, hy, hr, hr * 0.9), nk if P.get('bald') else bd, hx - 0.8, hy - 1, hr + 0.6, hr + 0.4)
    if P.get('crest'):
        cr = c.mat(f['crest'], 2, f.get('crest_first'))
        c.sphere(c.poly([(hx - 0.6, hy - hr + 0.2), (hx - 4.6, hy - hr - 1.6), (hx - 3.6, hy - hr + 0.6), (hx - 5.0, hy - hr + 0.8), (hx - 1.4, hy + 0.4)]), cr, hx - 3, hy - hr - 1, 3, 2.4, amb=0.35)
    bl_, bh_ = P['beak']; gape = mouth * 1.6
    if P.get('hook'):
        c.face(c.poly([(hx + hr - 0.8, hy - 1.0), (hx + hr + bl_ * 0.7, hy - 1.0), (hx + hr + bl_, hy + 0.4), (hx + hr + bl_ - 0.6, hy + 1.4), (hx + hr - 0.6, hy + 0.6)]), bk, (0, -0.4, 0.9), amb=0.45)
        if f.get('beak_tip'): c.put(hx + hr + bl_ - 0.4, hy + 0.8, PAL.col(f['beak_tip'], 1))
    else:
        c.face(c.poly([(hx + hr - 0.8, hy - bh_ * 0.5), (hx + hr + bl_, hy - 0.2), (hx + hr + bl_ - 0.2, hy + 0.4), (hx + hr - 0.8, hy + bh_ * 0.5)]), bk, (0, -0.4, 0.9), amb=0.45)
        if mouth > 0.2: c.face(c.poly([(hx + hr - 0.6, hy + 0.6), (hx + hr + bl_ - 0.6, hy + 0.8 + gape), (hx + hr - 0.6, hy + 1.6)]), bk, (0, 0.4, 1), amb=0.3)
    if f.get('horns'):
        hn = c.mat(f['horns'], 2, f.get('horns_first')); c.face(c.poly([(hx - 0.6, hy - hr + 0.4), (hx - 1.4, hy - hr - 2.2), (hx + 0.6, hy - hr + 0.2)]), hn, (-0.5, -0.5, 0.7), amb=0.5)
    ex, ey = hx + hr * 0.3, hy - hr * 0.3
    if squint: c.put(ex - 1, ey, PAL.col('ink', 1)); c.put(ex, ey, PAL.col('ink', 1))
    else:
        c.put(ex, ey, PAL.col(*f['eye']))
        if P.get('brow'): c.put(ex - 1, ey - 1, PAL.col(f['body'], 1)); c.put(ex, ey - 1, PAL.col(f['body'], 1))
    layers.append(flat(c))
    return compose(layers)


def walker_front(f, P, k=1.0, step=0, back=False, wing=0.0):
    c = SC(S, k, 5 if back else 4); bd = c.mat(f['body'], 3, f.get('first')); bl = c.mat(f['belly'], 2, f.get('belly_first')); lg = c.mat(f['legs'], 2, f.get('legs_first'))
    wg = c.mat(f['wing'], 3, f.get('wing_first')); nk = c.mat(f['neck'], 3, f.get('neck_first')); bk = c.mat(f['beak'], 2, f.get('beak_first')); tl = c.mat(f['tail'], 3, f.get('tail_first'))
    mid = 24; cy = P['cy'] + P.get('front_dy', 0.0); W = P['body'][1] * 0.55 + 1.0; D = P['body'][1]
    for kk, sgn in enumerate((-1, 1)):
        up = 1 if kk == step % 2 else 0; x_ = mid + sgn * P.get('front_leg_x', 2.2)
        limb(c, [(x_, cy + D * 0.3), (x_ + sgn * 0.4, (cy + G) / 2.0), (x_, G - up)], [P['leg_w'] + 0.6, P['leg_w'], P['leg_w']], lg)
        c.fill(c.rect(x_ - 1.4, G - up, x_ + 1.6, G - up + 1), lg, 0.42)
    if back:
        if P.get('tail_kind') == 'plume': fleece(c, [(mid, cy - 1.0, 3.6, 3.0), (mid - 2.4, cy + 1.0, 2.6, 2.4), (mid + 2.4, cy + 1.0, 2.6, 2.4)], tl, (mid - 1, cy - 1), (4, 3.5), rim=0.0, big_k=0.9)
        c.sphere(c.ellipse(mid, cy, W, D / 2.0 + 0.4), bd, mid - 1.5, cy - D * 0.3, W + 1, D / 2.0 + 1)
        for sgn in (-1, 1): c.sphere(c.ellipse(mid + sgn * (W - 1.2), cy - 0.4, 1.8, D / 2.0 - 0.4), wg, mid + sgn * (W - 1.2) - 0.6, cy - 1.6, 2.4, D / 2.0)
        if P.get('tail_kind') != 'plume':
            tm = c.poly([(mid - 1.4, cy + 0.6), (mid + 1.4, cy + 0.6), (mid + 1.0, min(G - 2, cy + P['tail_len'] * 0.45)), (mid - 1.0, min(G - 2, cy + P['tail_len'] * 0.45))])
            c.sphere(tm, tl, mid - 0.5, cy + 2, 2, 4)
    else:
        c.sphere(c.ellipse(mid, cy, W, D / 2.0 + 0.4), bd, mid - 1.5, cy - D * 0.3, W + 1, D / 2.0 + 1)
        c.sphere(c.ellipse(mid, cy + 1.0, W * 0.55, D * 0.36), bl, mid - 0.5, cy, W * 0.6, D * 0.4, amb=0.5)
        for sgn in (-1, 1): c.sphere(c.ellipse(mid + sgn * (W - 0.8), cy - 0.2, 1.6, D / 2.0 - 0.6), wg, mid + sgn * (W - 0.8) - 0.6, cy - 1.6, 2.4, D / 2.0)
    nb = (mid, cy - D * 0.4); hy = cy + P['front_head_y']
    if P.get('ruff'):
        rf = c.mat(f['ruff'], 2, f.get('ruff_first')); fleece(c, [(mid - 1.6, nb[1], 2.4, 2.0), (mid + 1.6, nb[1], 2.4, 2.0)], rf, (mid - 1, nb[1] - 1), (3, 2.4), rim=0.0, big_k=0.9)
    tube(c, bez(nb, (mid + P.get('front_neck_s', 0.0), (nb[1] + hy) / 2.0), (mid, hy + 1.2), 8), P['neck_w'][0], P['neck_w'][1], nk)
    hr = P['head_r']; c.sphere(c.ellipse(mid, hy, hr, hr * 0.9), nk if P.get('bald') else bd, mid - 0.8, hy - 1, hr + 0.6, hr + 0.4)
    if P.get('crest'):
        cr = c.mat(f['crest'], 2, f.get('crest_first')); c.sphere(c.poly([(mid - 1.6, hy - hr + 0.6), (mid - 0.6, hy - hr - 2.8), (mid + 0.6, hy - hr - 3.2), (mid + 1.6, hy - hr + 0.6)]), cr, mid - 1, hy - hr - 1, 2, 2.4, amb=0.35)
    if not back:
        bl_ = P['beak'][0]
        c.face(c.poly([(mid - 1.0, hy - 0.2), (mid + 1.0, hy - 0.2), (mid + 0.6, hy + min(bl_ * 0.4, 2.6) + 0.6), (mid - 0.6, hy + min(bl_ * 0.4, 2.6) + 0.6)]), bk, (0, -0.2, 1), amb=0.5)
        c.put(mid - 2, hy - 0.6, PAL.col(*f['eye'])); c.put(mid + 1, hy - 0.6, PAL.col(*f['eye']))
    return finish(c)


def walker_frames(f, P, k=1.0):
    S_ = lambda **kw: walker_side(f, P, k, **kw); A = P.get('attack', 'peck')
    if A == 'leap':
        atk = [S_(crouch=2, wing=0.6, neck=-1.0, head=(0, 1)), S_(hop=4, wing=1.0, neck=0.6, mouth=1.0, lunge=2.0), S_(body=(-2, -1), squint=True, neck=-0.6, wing=0.4, head=(-1, 0)),
               S_(crouch=3, wing=0.9, neck=-1.4, head=(0, 2), mouth=0.6), S_(hop=1, wing=0.5, neck=0.4, mouth=0.3, lunge=1.0)]
    elif A == 'charge':
        atk = [S_(body=(-1, 0), crouch=1, neck=-1.0, wing=0.5, head=(0, 1)), S_(body=(2, 0), neck=1.4, mouth=1.0, lunge=1.6, step=1, wing=0.4), S_(body=(-2, -1), squint=True, neck=-0.6, head=(-1, -1)),
               S_(body=(-2, 0), crouch=2, neck=-1.6, wing=0.8, mouth=0.6, head=(0, 2)), S_(body=(1, 0), neck=0.6, mouth=0.3, lunge=0.8)]
    else:
        atk = [S_(body=(-1, 0), neck=-1.2, head=(0, -1)), S_(body=(1, 0), neck=1.4, mouth=1.0, lunge=1.6), S_(body=(-2, -1), squint=True, neck=-0.6),
               S_(body=(-2, 0), crouch=1, neck=-1.8, head=(0, -1), mouth=0.6, tail=0.6), S_(body=(1, 0), neck=0.6, mouth=0.3, lunge=0.6)]
    return [S_(), S_(head=(0, 1), tail=0.3), S_(step=1), S_(step=2, body=(0, -1), tail=0.2), S_(step=3), S_(step=4, body=(0, -1), tail=0.2)] + atk + \
           [walker_front(f, P, k, 0), walker_front(f, P, k, 1), walker_front(f, P, k, 0, True), walker_front(f, P, k, 1, True)]


# ------------------------------------------------------------------ the storm hawk, on the wing
def hawk_side(f, P, k=1.0, flap=0.0, body=(0, 0), dive=0.0, talons=0.0, mouth=0.0, squint=False):
    """flap: the wings' beat, -1 fully down .. 1 fully up; dive: the body pitched head-down with the wings swept back; talons: feet
    thrown forward."""
    bx, by = body[0], body[1] + dive * 2.0; cx, cy = 23.0 + bx, 28.0 + by; layers = []
    c0 = SC(S, k, 2); wg0 = c0.mat(f['wing'], 3, f.get('wing_first'))
    def wing(c_, mat, far):
        """Side on, a beating wing is a broad triangle on the shoulders: raised high above the back, level along it, or thrust down
        below the belly; swept back in the dive. The far wing shows only when raised, behind and a step darker."""
        up = flap * 11.0 - dive * 2.0
        rf = (cx + 2.6, cy - 1.8 + (0.6 if far else 0)); rb = (cx - 3.6, cy - 1.0 + (0.6 if far else 0))
        if abs(up) < 3.0:                                                 # level: seen edge on, a long shape back over the body
            tip = (cx - 11.0 - dive * 2.0 + (1.0 if far else 0), cy - 2.6 - up * 0.4)
            poly = [(rf[0], rf[1] - 0.8), (cx - 3.0, cy - 3.6 - up * 0.3), tip, (cx - 6.0, cy - 0.6), (rb[0] + 1.0, rb[1] + 1.2)]
        else:
            tip = (cx - 4.0 - dive * 3.0 + (1.4 if far else 0) + (2.0 if up < 0 else 0), cy - 1.6 - up)
            poly = [rf, (rf[0] - 1.0 + (up > 0) * 0.0, (rf[1] + tip[1]) / 2.0 - (1.4 if up > 0 else -1.0)), tip, (tip[0] - 2.4, tip[1] + (1.6 if up > 0 else -1.6)), rb]
        m = c_.poly(poly); c_.sphere(m, mat, cx - 2, min(cy - 2, tip[1] + 2), 6, 6, base=-0.24 if far else 0.0)
        if abs(up) >= 3.0:                                                # the primaries: notches at the tip's trailing edge
            for j in range(2):
                t = 0.3 + j * 0.3; nx_ = tip[0] - 2.4 * t; ny_ = tip[1] + (1.6 if up > 0 else -1.6) * t
                c_.clear(c_.ellipse(nx_ - 0.4, ny_ + (0.9 if up > 0 else -0.9), 0.6, 0.6) & m)
        if f.get('band'):
            bn = c_.mat(f['band'], 2, f.get('band_first'))
            if abs(up) >= 3.0:
                yb = rf[1] + (tip[1] - rf[1]) * 0.62; c_.fill(m & c_.rect(cx - 12, yb - 0.6, cx + 6, yb + 0.7), bn, 0.5 - (0.2 if far else 0))
            else:
                c_.fill(m & c_.rect(cx - 6.6, cy - 6, cx - 5.4, cy + 2), bn, 0.5 - (0.2 if far else 0))
        return m
    if flap * 11.0 - dive * 2.0 >= 3.0: wing(c0, wg0, True)
    layers.append(flat(c0))
    c = SC(S, k, 4); bd = c.mat(f['body'], 3, f.get('first')); bl = c.mat(f['belly'], 2, f.get('belly_first')); wg = c.mat(f['wing'], 3, f.get('wing_first'))
    bk = c.mat(f['beak'], 2, f.get('beak_first')); ft = c.mat(f['feet'], 2, f.get('feet_first')); tl = c.mat(f['tail'], 3, f.get('tail_first'))
    # the fanned tail, the body (pitched for a dive), the talons
    tb = (cx - 4.6, cy + 0.6 - dive * 1.6)
    c.sphere(c.poly([(tb[0] + 1.0, tb[1] - 0.8), (tb[0] - 6.6, tb[1] - 2.2 + dive * 2), (tb[0] - 7.2, tb[1] + 1.4 + dive * 2), (tb[0] + 1.0, tb[1] + 0.9)]), tl, tb[0] - 3, tb[1] - 1, 4, 3)   # 0.92.0: slimmer at the root, fanned at the end
    bm = c.ellipse(cx, cy, 5.6, 3.0); c.sphere(bm, bd, cx - 1.6, cy - 1.8, 6, 4)
    c.sphere(c.ellipse(cx + 0.6, cy + 1.4, 3.8, 1.8) & bm, bl, cx, cy + 0.6, 4.4, 2.4, amb=0.45)
    fx = cx + 0.6 + talons * 4.0; fy = cy + 3.6 - talons * 0.8
    c.thin_line([(cx - 0.4, cy + 2.6), (fx, fy)], PAL.col(f['feet'], 1))
    c.fill(c.rect(fx - 0.5, fy, fx + 1.6, fy + 1), ft, 0.5)
    if f.get('spikes') or f.get('crystals'):
        key = 'spikes' if f.get('spikes') else 'crystals'; em = c.mat(f[key], 2, f.get(key + '_first'))
        c.face(c.poly([(cx - 2.0, cy - 2.6), (cx - 1.0, cy - 5.2), (cx + 0.2, cy - 2.8)]), em, (-0.5, -0.7, 0.5), amb=0.4)
    wing(c, wg, False)
    hx, hy = cx + 5.6, cy - 1.6 + dive * 1.2
    c.sphere(c.ellipse(hx, hy, 2.8, 2.5), bd, hx - 1, hy - 1, 3.2, 3)
    c.fill(c.ellipse(hx + 0.4, hy + 1.2, 1.8, 1.0) & c.ellipse(hx, hy, 2.8, 2.5), bl, 0.6)
    c.face(c.poly([(hx + 2.0, hy - 0.8), (hx + 4.2, hy - 0.4), (hx + 4.4, hy + 0.8), (hx + 3.6, hy + 1.6), (hx + 2.2, hy + 0.8)]), bk, (0, -0.4, 0.9), amb=0.45)
    if f.get('horns'):
        hn = c.mat(f['horns'], 2, f.get('horns_first')); c.face(c.poly([(hx - 1.0, hy - 2.0), (hx - 2.6, hy - 4.2), (hx + 0.2, hy - 2.2)]), hn, (-0.5, -0.5, 0.7), amb=0.5)
    ex, ey = hx + 0.8, hy - 0.8
    if squint: c.put(ex - 1, ey, PAL.col('ink', 1)); c.put(ex, ey, PAL.col('ink', 1))
    else: c.put(ex, ey, PAL.col(*f['eye'])); c.put(ex - 1, ey - 1, PAL.col(f['body'], 0)); c.put(ex, ey - 1, PAL.col(f['body'], 0))
    layers.append(flat(c))
    return compose(layers)


def hawk_front(f, P, k=1.0, flap=0.0, back=False):
    c = SC(S, k, 5 if back else 4); bd = c.mat(f['body'], 3, f.get('first')); bl = c.mat(f['belly'], 2, f.get('belly_first')); wg = c.mat(f['wing'], 3, f.get('wing_first'))
    bk = c.mat(f['beak'], 2, f.get('beak_first')); ft = c.mat(f['feet'], 2, f.get('feet_first')); tl = c.mat(f['tail'], 3, f.get('tail_first'))
    mid = 24; cy = 28.0; up = flap * 5.0
    for sgn in (-1, 1):                                                   # 0.92.0: the two wings spread wide, seen edge on: a long tapering arm of
        sh_ = (mid + sgn * 2.4, cy - 1.6); wr = (mid + sgn * 9.0, cy - 4.4 - up); tip = (mid + sgn * 15.6, cy - 3.0 - up * 1.3)     # feathers from the shoulder up to the wrist
        m = limb(c, [sh_, wr, tip], [3.4, 2.6, 1.6], wg)                  # and out to the tip, then three primaries spread like fingers
        c.l[m & (c.m == wg)] = 0.5
        c.l[limb_mask(c, [(sh_[0], sh_[1] - 0.6), (wr[0], wr[1] - 0.6)], [1.4, 1.2]) & (c.m == wg)] = 0.7          # the leading edge catches the light
        for j, (dx_, dy_) in enumerate(((2.6, 0.4), (2.2, 1.6), (1.4, 2.6))):   # the primaries fan out past the tip
            t_ = j * 0.12; a0 = (tip[0] + (wr[0] - tip[0]) * t_, tip[1] + (wr[1] - tip[1]) * t_ + 0.3)                     # on the wing's own line: joined at every size
            c.thin_line([a0, (a0[0] + sgn * dx_, a0[1] + dy_)], PAL.col(f['wing'], max(1, f.get('wing_first', 2) - 1)))
        if f.get('band'):
            bn = c.mat(f['band'], 2, f.get('band_first')); c.fill(m & c.rect(mid + sgn * 10.4 - 1.4, cy - 12, mid + sgn * 10.4 + 1.4, cy + 4), bn, 0.55)
    if back:
        c.sphere(c.poly([(mid - 1.8, cy + 2.0), (mid + 1.8, cy + 2.0), (mid + 3.0, cy + 7.6), (mid - 3.0, cy + 7.6)]), tl, mid - 1, cy + 3, 3, 4)
    c.sphere(c.ellipse(mid, cy + 1.0, 3.2, 4.0), bd, mid - 1, cy - 1, 3.6, 4.4)
    if not back:
        c.sphere(c.ellipse(mid, cy + 2.0, 2.0, 2.8), bl, mid - 0.5, cy + 1, 2.4, 3, amb=0.5)
        for sgn in (-1, 1): c.fill(c.rect(mid + sgn * 1.2 - 0.5, cy + 5.0, mid + sgn * 1.2 + 0.6, cy + 6.6), ft, 0.5)
    hy = cy - 3.6; c.sphere(c.ellipse(mid, hy, 2.6, 2.4), bd, mid - 1, hy - 1, 3, 2.8)
    if not back:
        c.face(c.poly([(mid - 0.8, hy + 0.4), (mid + 0.8, hy + 0.4), (mid, hy + 2.4)]), bk, (0, -0.2, 1), amb=0.5)
        c.put(mid - 2, hy - 0.4, PAL.col(*f['eye'])); c.put(mid + 1, hy - 0.4, PAL.col(*f['eye']))
    return finish(c)


def hawk_frames(f, P, k=1.0):
    H = lambda **kw: hawk_side(f, P, k, **kw)
    return [H(flap=0.8), H(flap=0.45, body=(0, 1)),                    # 0.92.0: hanging on the wind, wings up, so it reads as a bird in flight
            H(flap=1.0, body=(0, 1)), H(flap=0.3), H(flap=-0.8, body=(0, -1)), H(flap=0.3),
            H(flap=1.0, body=(-2, -2), talons=0.2),                     # 6 wind-up: climbs, wings high
            H(flap=-0.4, dive=1.0, talons=1.0, body=(2, 2), mouth=1.0), # 7 strike: the dive, talons out
            H(flap=0.6, body=(-2, -1), squint=True),                    # 8 hurt
            H(flap=1.0, body=(-3, -3)),                                 # 9 deep wind-up: higher still
            H(flap=0.0, dive=0.5, talons=0.6, body=(1, 1)),             # 10 follow-through
            hawk_front(f, P, k, 0.4), hawk_front(f, P, k, -0.4), hawk_front(f, P, k, 0.4, True), hawk_front(f, P, k, -0.4, True)]


# ------------------------------------------------------------------ species and forms
RUNNER = dict(cx=23.0, cy=34.0, body=(11.0, 6.0), leg_w=1.4, stride=4.0, foot_dx=0.4, ankle_back=2.2, ankle_h=4.0, tail_len=12.0, tail_ang=4.0, tail_w=1.5, wing_k=0.75,
              head=(10.4, -6.8), head_r=2.2, neck_w=(1.8, 1.2), beak=(4.4, 1.4), crest=True, brow=False, front_head_y=-9.0, front_leg_x=1.6, attack='charge')
STRIDER = dict(cx=24.5, cy=25.0, body=(12.0, 8.0), leg_w=1.8, stride=4.6, foot_dx=0.6, toes=2, ankle_back=2.4, ankle_h=7.4, tail_len=5.0, tail_ang=-10.0, tail_kind='plume',
               head=(11.2, -14.0), head_r=2.0, neck_w=(1.4, 1.1), neck_s=-1.6, beak=(2.6, 1.4), bald=True, front_head_y=-14.0, front_leg_x=2.0, wing_drop=1.0, attack='charge')
VULTURE = dict(cx=23.0, cy=33.4, body=(10.0, 10.0), tilt=-30, leg_w=1.8, thick=True, stride=2.6, foot_dx=0.8, ankle_back=1.2, ankle_h=3.0, tail_len=5.0, tail_ang=-40.0, tail_w=2.0,
               head=(6.4, -6.0), head_r=2.0, neck_w=(1.5, 1.2), neck_s=2.0, beak=(2.6, 1.8), hook=True, bald=True, ruff=True, brow=True, wing_far=True, wing_drop=4.0,
               front_head_y=-7.0, front_leg_x=2.4, front_dy=0.0, attack='charge')
BONEVULT = dict(VULTURE, attack='leap', head=(6.8, -6.4))
# 0.92.0 (cr3): the strider is a mount (DB.MOUNTS: seat 19, cut 25; from the front seat 19, cut 33): its back stands at row 20 at the
# sheet's middle, where the rider sits, and its neck rises in front of the rider with the head well forward, clear of the rider's arms.
HAWK = dict()

RUNNER_FORMS = [
    {'name': 'common', 'body': 'sandstone', 'first': 2, 'belly': 'fur_cream', 'belly_first': 2, 'legs': 'cloth_orange', 'legs_first': 2, 'wing': 'water', 'wing_first': 3,
     'neck': 'sandstone', 'neck_first': 2, 'beak': 'cloth_orange', 'beak_first': 2, 'tail': 'water', 'tail_first': 3, 'tail_tip': 'cloth_navy', 'tail_tip_first': 1,
     'crest': 'water', 'crest_first': 4, 'eye': ('ink', 0)},
    {'name': 'Wildmark', 'body': 'clay', 'first': 2, 'belly': 'fur_cream', 'belly_first': 2, 'legs': 'cloth_orange', 'legs_first': 2, 'wing': 'cloth_blue', 'wing_first': 1,
     'neck': 'clay', 'neck_first': 2, 'beak': 'cloth_orange', 'beak_first': 2, 'tail': 'cloth_blue', 'tail_first': 1, 'tail_tip': 'skin_6', 'tail_tip_first': 1,
     'crest': 'cloth_blue', 'crest_first': 2, 'eye': ('ink', 0)},
    {'name': 'Pale', 'body': 'cloth_white', 'first': 2, 'belly': 'salt', 'belly_first': 3, 'legs': 'fur_cream', 'legs_first': 2, 'wing': 'petal_blue', 'wing_first': 2,
     'neck': 'cloth_white', 'neck_first': 2, 'beak': 'fur_cream', 'beak_first': 2, 'tail': 'petal_blue', 'tail_first': 2, 'tail_tip': 'slate', 'tail_tip_first': 3,
     'crest': 'petal_blue', 'crest_first': 2, 'eye': ('petal_red', 1)},
    {'name': 'Bloom', 'body': 'cloth_pink', 'first': 2, 'belly': 'fur_cream', 'belly_first': 3, 'legs': 'fur_cream', 'legs_first': 2, 'wing': 'leaf', 'wing_first': 3,
     'neck': 'cloth_pink', 'neck_first': 2, 'beak': 'fur_cream', 'beak_first': 2, 'tail': 'leaf', 'tail_first': 3, 'tail_tip': 'cloth_pink', 'tail_tip_first': 1,
     'crest': 'leaf', 'crest_first': 4, 'moss': 'leaf', 'moss_first': 3, 'eye': ('ink', 0)},
    {'name': 'Gilded', 'body': 'gold', 'first': 2, 'belly': 'cloth_yellow', 'belly_first': 3, 'legs': 'petal_white', 'legs_first': 2, 'wing': 'petal_white', 'wing_first': 1,
     'neck': 'gold', 'neck_first': 2, 'beak': 'petal_white', 'beak_first': 2, 'tail': 'petal_white', 'tail_first': 1, 'tail_tip': 'leaf_gold', 'tail_tip_first': 1,
     'crest': 'petal_white', 'crest_first': 2, 'horns': 'marble', 'horns_first': 2, 'eye': ('ink', 0)},
]
STRIDER_FORMS = [
    {'name': 'common', 'body': 'hair_black', 'first': 1, 'belly': 'hair_black', 'belly_first': 2, 'legs': 'skin_2', 'legs_first': 2, 'wing': 'hair_black', 'wing_first': 2,
     'wing_edge': 'petal_white', 'wing_edge_first': 2, 'neck': 'skin_2', 'neck_first': 2, 'beak': 'cloth_orange', 'beak_first': 2, 'tail': 'petal_white', 'tail_first': 1, 'eye': ('ink', 0)},
    {'name': 'Wildmark', 'body': 'mud', 'first': 1, 'belly': 'mud', 'belly_first': 2, 'legs': 'skin_goblin', 'legs_first': 3, 'wing': 'mud', 'wing_first': 2,
     'wing_edge': 'petal_white', 'wing_edge_first': 2, 'neck': 'skin_goblin', 'neck_first': 3, 'beak': 'cloth_orange', 'beak_first': 2, 'tail': 'petal_white', 'tail_first': 1, 'eye': ('ink', 0)},
    {'name': 'Dusk', 'body': 'obsidian', 'first': 1, 'belly': 'obsidian', 'belly_first': 2, 'legs': 'cloth_navy', 'legs_first': 2, 'wing': 'obsidian', 'wing_first': 2,
     'wing_edge': 'magic_teal', 'wing_edge_first': 2, 'neck': 'cloth_navy', 'neck_first': 2, 'beak': 'skin_1', 'beak_first': 2, 'tail': 'magic_teal', 'tail_first': 2, 'eye': ('petal_yellow', 2)},
    {'name': 'Ember', 'body': 'soil', 'first': 1, 'belly': 'soil', 'belly_first': 2, 'legs': 'hair_ginger', 'legs_first': 2, 'wing': 'soil', 'wing_first': 2,
     'wing_edge': 'leaf_autumn', 'wing_edge_first': 3, 'neck': 'hair_ginger', 'neck_first': 2, 'beak': 'leaf_gold', 'beak_first': 2, 'tail': 'leaf_autumn', 'tail_first': 3,
     'spikes': 'fire', 'spikes_first': 2, 'eye': ('cloth_yellow', 3)},
    {'name': 'Gilded', 'body': 'gold', 'first': 2, 'belly': 'gold', 'belly_first': 3, 'legs': 'petal_white', 'legs_first': 2, 'wing': 'gold', 'wing_first': 1,
     'wing_edge': 'petal_white', 'wing_edge_first': 2, 'neck': 'petal_white', 'neck_first': 1, 'beak': 'leaf_gold', 'beak_first': 2, 'tail': 'petal_white', 'tail_first': 2,
     'horns': 'marble', 'horns_first': 2, 'eye': ('ink', 0)},
]
VULTURE_FORMS = [
    {'name': 'common', 'body': 'hair_black', 'first': 1, 'belly': 'cloth_gray', 'belly_first': 1, 'legs': 'stone_warm', 'legs_first': 2, 'wing': 'hair_black', 'wing_first': 2,
     'neck': 'skin_1', 'neck_first': 1, 'beak': 'fur_cream', 'beak_first': 2, 'beak_tip': 'hair_black', 'ruff': 'fur_cream', 'ruff_first': 2, 'tail': 'hair_black', 'tail_first': 1, 'eye': ('ink', 0)},
    {'name': 'Wildmark', 'body': 'ash', 'first': 2, 'belly': 'coal', 'belly_first': 2, 'legs': 'stone_warm', 'legs_first': 2, 'wing': 'ash', 'wing_first': 1,
     'neck': 'skin_2', 'neck_first': 1, 'beak': 'sand', 'beak_first': 4, 'beak_tip': 'hair_black', 'ruff': 'sand', 'ruff_first': 5, 'tail': 'ash', 'tail_first': 1, 'eye': ('ink', 0)},
    {'name': 'Dusk', 'body': 'obsidian', 'first': 1, 'belly': 'cloth_navy', 'belly_first': 2, 'legs': 'cloth_navy', 'legs_first': 2, 'wing': 'obsidian', 'wing_first': 2,
     'neck': 'magic_green', 'neck_first': 1, 'beak': 'fur_cream', 'beak_first': 2, 'beak_tip': 'obsidian', 'ruff': 'magic_green', 'ruff_first': 1, 'tail': 'obsidian', 'tail_first': 1, 'eye': ('petal_yellow', 2)},
    {'name': 'Frost', 'body': 'mithril', 'first': 1, 'belly': 'silver', 'belly_first': 2, 'legs': 'slate', 'legs_first': 3, 'wing': 'mithril', 'wing_first': 1,
     'neck': 'hair_gray', 'neck_first': 2, 'beak': 'cloth_white', 'beak_first': 2, 'beak_tip': 'slate', 'ruff': 'snow', 'ruff_first': 5, 'tail': 'mithril', 'tail_first': 1,
     'crystals': 'crystal_blue', 'crystals_first': 2, 'eye': ('cloth_navy', 0)},
    {'name': 'Gilded', 'body': 'gold', 'first': 2, 'belly': 'cloth_yellow', 'belly_first': 3, 'legs': 'brass', 'legs_first': 3, 'wing': 'gold', 'wing_first': 1,
     'neck': 'petal_white', 'neck_first': 2, 'beak': 'petal_white', 'beak_first': 2, 'beak_tip': 'brass', 'ruff': 'petal_white', 'ruff_first': 2, 'tail': 'gold', 'tail_first': 1, 'eye': ('ink', 0)},
]
BONEVULT_FORMS = [
    {'name': 'common', 'body': 'soil', 'first': 1, 'belly': 'stone_warm', 'belly_first': 2, 'legs': 'bark_pale', 'legs_first': 2, 'wing': 'soil', 'wing_first': 2,
     'neck': 'cloth_white', 'neck_first': 1, 'beak': 'hair_black', 'beak_first': 2, 'ruff': 'stone_warm', 'ruff_first': 3, 'tail': 'soil', 'tail_first': 1, 'eye': ('petal_red', 2)},
]
HAWK_FORMS = [
    {'name': 'common', 'body': 'cloth_navy', 'first': 2, 'belly': 'snow', 'belly_first': 4, 'wing': 'cloth_navy', 'wing_first': 1, 'band': 'petal_yellow', 'band_first': 2,
     'beak': 'petal_yellow', 'beak_first': 2, 'feet': 'petal_yellow', 'feet_first': 2, 'tail': 'cloth_navy', 'tail_first': 1, 'eye': ('cloth_yellow', 3)},
    {'name': 'Wildmark', 'body': 'slate', 'first': 1, 'belly': 'snow', 'belly_first': 4, 'wing': 'cloth_navy', 'wing_first': 0, 'band': 'petal_yellow', 'band_first': 2,
     'beak': 'petal_yellow', 'beak_first': 2, 'feet': 'petal_yellow', 'feet_first': 2, 'tail': 'slate', 'tail_first': 1, 'eye': ('cloth_yellow', 3)},
    {'name': 'Pale', 'body': 'steel', 'first': 3, 'belly': 'salt', 'belly_first': 3, 'wing': 'petal_blue', 'wing_first': 2, 'band': 'cloth_white', 'band_first': 2,
     'beak': 'fur_cream', 'beak_first': 2, 'feet': 'fur_cream', 'feet_first': 2, 'tail': 'steel', 'tail_first': 3, 'eye': ('petal_red', 1)},
    {'name': 'Ember', 'body': 'clay', 'first': 1, 'belly': 'hair_ginger', 'belly_first': 3, 'wing': 'clay', 'wing_first': 1, 'band': 'magic_gold', 'band_first': 2,
     'beak': 'leaf_gold', 'beak_first': 2, 'feet': 'leaf_gold', 'feet_first': 2, 'tail': 'clay', 'tail_first': 1, 'spikes': 'fire', 'spikes_first': 2, 'eye': ('cloth_yellow', 3)},
    {'name': 'Gilded', 'body': 'gold', 'first': 2, 'belly': 'cloth_yellow', 'belly_first': 3, 'wing': 'gold', 'wing_first': 1, 'band': 'petal_white', 'band_first': 2,
     'beak': 'petal_white', 'beak_first': 2, 'feet': 'petal_white', 'feet_first': 2, 'tail': 'gold', 'tail_first': 1, 'horns': 'marble', 'horns_first': 2, 'eye': ('ink', 0)},
]
SPECIES = {'steppe_runner': (RUNNER, RUNNER_FORMS, walker_frames), 'dune_strider': (STRIDER, STRIDER_FORMS, walker_frames),
           'carrion_bird': (VULTURE, VULTURE_FORMS, walker_frames), 'foe_vulture': (BONEVULT, BONEVULT_FORMS, walker_frames), 'storm_hawk': (HAWK, HAWK_FORMS, hawk_frames)}


def rows(sid, k=1.0):
    P_, forms, fn = SPECIES[sid]; return [fn(f, P_, k) for f in forms]


if __name__ == '__main__':
    import sys
    BG = {'steppe_runner': PAL.col('grass_steppe', 4), 'storm_hawk': PAL.col('grass_steppe', 4), 'foe_vulture': PAL.col('grass_steppe', 4), 'dune_strider': PAL.col('desert', 4), 'carrion_bird': PAL.col('barrens', 4)}
    for sid in (sys.argv[1:] or SPECIES):
        rs = rows(sid)
        sheet([(n, im) for n, im in zip(FRAME_NAMES, rs[0])], os.path.join(PREVIEW, '%s_frames.png' % sid), scale=4, cols=8, bg=BG[sid], title=sid)
        sheet([(f['name'], fr[0]) for f, fr in zip(SPECIES[sid][1], rs)], os.path.join(PREVIEW, '%s_forms.png' % sid), scale=4, cols=5, bg=BG[sid], title=sid)
        rep = check_frames(sid, rs); print(sid, 'pass', sum(r['pass'] for r in rep), '/', len(rep), 'box', used_box([im for fr in rs for im in fr[:6]]))
        for r in rep:
            if not r['pass']: print(report_line(r))
