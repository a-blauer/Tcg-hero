# 0.92.0 (cr3): the Drylands' hoofed beasts: the Thunder Ram (Stormcrag Steppe, 48 px), the Mesa Ram (Bone Barrens, 48 px) and the
# Plains Bison (Stormcrag Steppe, 64 px).
# THUNDER RAM: a heavy wild sheep buried in a fleece of big rounded lumps like a thundercloud (storm grey, darker underneath), four bare
#   dark legs with cloven hooves, a dark bare face carried level, a pale muzzle, two bright yellow horns in full curls round the ears.
# MESA RAM: an ibex of the red cliffs: a compact deep-chested body, four sturdy legs with dark hooves set close, a short neck held up,
#   a narrow face with a pale muzzle and a BEARD, two very long dark ridged horns sweeping up and back over the shoulders in one
#   scimitar curve, small ears below them, a short upturned tail, a red-brown coat with a pale belly, rump and leg fronts.
# PLAINS BISON: a bull: a huge hump over the shoulders (its highest point), the back sloping to small lean hindquarters, dark shaggy wool
#   over the whole front half, lighter short hair behind, a massive low head with a woolly cap and a long beard, two short horns curving
#   out and up, small eyes, dark hooves, a thin tufted tail.
# All three attack by charging: the wind-up drops the head, the strike drives the horns forward. Frames as Creature reads them:
# 0-1 idle, 2-5 walk (diagonal pairs), 6 wind-up, 7 strike, 8 hurt, 9 deep wind-up, 10 follow-through, 11-12 toward you, 13-14 away.
from art92_cr3_rig import *


def legs4(c, f, P, G, sh, hp, legs, lift, far, mats):
    """The four legs of a hoofed animal (two at a time: the far pair or the near pair), thin and bare below the body, a dark hoof each."""
    bd, sk, hf = mats; (nf, nh), (ff, fh) = legs; b = P.get('feet', (0.6, -2.0, 1.2, 3.2)); lw = P['leg_w']
    if far:
        quad_leg(c, (sh[0] - 1.4, sh[1] + 0.5), (sh[0] + b[1] + ff, G - lift[2]), sk, True, far=True, w=lw, up=lift[2], hoof=hf, hoof_h=P.get('hoof_h', 1.6))
        quad_leg(c, (hp[0] - 0.6, hp[1] + 0.5), (hp[0] + b[3] + fh, G - lift[3]), sk, False, far=True, w=lw, up=lift[3], hoof=hf, hoof_h=P.get('hoof_h', 1.6), hock=P.get('hock'), hock_back=P.get('hock_back', 1.6))
    else:
        quad_leg(c, sh, (sh[0] + b[0] + nf, G - lift[0]), sk, True, w=lw, up=lift[0], hoof=hf, hoof_h=P.get('hoof_h', 1.6))
        quad_leg(c, hp, (hp[0] + b[2] + nh, G - lift[1]), sk, False, w=lw, up=lift[1], hoof=hf, hoof_h=P.get('hoof_h', 1.6), hock=P.get('hock'), hock_back=P.get('hock_back', 1.6))


# ------------------------------------------------------------------ the thunder ram
def ram_side(f, P, k=1.0, body=(0, 0), head=(0, 0), legs=((1, -1), (-1, 1)), lift=(0, 0, 0, 0), crouch=0, squint=False, butt=0.0):
    S = 48; G = 45; bx, by = body[0], body[1] + crouch; layers = []
    cx, cy = 21.0 + bx, 32.6 + by; sh = (cx + 5.4, cy + 2.6); hp = (cx - 5.6, cy + 2.6)
    c0 = SC(S, k, 2); sk0 = c0.mat(f['legs'], 2, f.get('legs_first')); hf0 = c0.mat(f['hoof'], 2, f.get('hoof_first'))
    legs4(c0, f, P, G, sh, hp, legs, lift, True, (None, sk0, hf0)); layers.append(flat(c0))
    c = SC(S, k, 4); fl = c.mat(f['fleece'], 3, f.get('first')); sk = c.mat(f['legs'], 2, f.get('legs_first')); hf = c.mat(f['hoof'], 2, f.get('hoof_first'))
    fc = c.mat(f['face'], 2, f.get('face_first')); mz = c.mat(f['muzzle'], 2, f.get('muzzle_first')); hn = c.mat(f['horn'], 3, f.get('horn_first'))
    legs4(c, f, P, G, sh, hp, legs, lift, False, (None, sk, hf))
    lobes = [(cx - 1.4, cy - 0.2, 6.0, 4.2), (cx - 7.2, cy + 0.6, 3.0, 3.4), (cx - 4.6, cy - 3.6, 3.0, 2.8), (cx - 0.4, cy - 5.0, 3.2, 2.8), (cx + 3.8, cy - 3.8, 3.0, 2.8),
             (cx + 6.8, cy + 0.2, 2.8, 3.2), (cx - 5.0, cy + 3.2, 3.2, 2.4), (cx - 0.6, cy + 3.4, 3.6, 2.4), (cx + 3.8, cy + 3.2, 3.0, 2.4)]
    fleece(c, lobes, fl, (cx - 2, cy - 2), (11, 8), rim=0.24, big_k=0.86)
    c.add(c.ellipse(cx, cy + 4.6, 9.0, 1.8) & (c.m == fl), -0.18)                 # darker underneath, like a cloud
    if f.get('crystals'):
        cr = c.mat(f['crystals'], 2, f.get('crystals_first'))
        for (dx_, h_) in ((-4.0, 3.0), (-0.4, 4.0), (3.2, 3.0)):
            x_ = cx + dx_; y_ = cy - 5.6 + abs(dx_) * 0.15; c.face(c.poly([(x_ - 1.3, y_ + 1.0), (x_ + 0.1, y_ - h_), (x_ + 1.3, y_ + 1.0)]), cr, (-0.5, -0.7, 0.5), amb=0.4)
    # the head, carried level off the front of the fleece; on the charge it drops and the horns lead
    hx, hy = cx + 11.2 + head[0] + butt * 1.5, cy - 2.2 + head[1] + butt * 2.5
    c.sphere(c.poly([(cx + 6.0, cy - 2.6), (hx - 2.0, hy - 2.4), (hx - 0.6, hy + 2.2), (cx + 6.4, cy + 2.2)]), fc, cx + 6, cy - 3, 4, 4)
    skull = c.ellipse(hx, hy, 3.0, 2.6); c.sphere(skull, fc, hx - 1, hy - 1, 3.6, 3.2)
    snout = c.poly([(hx + 0.6, hy - 1.8), (hx + 4.4, hy + 0.2 + butt * 0.6), (hx + 4.0, hy + 2.0 + butt * 0.6), (hx + 0.2, hy + 2.4)]); c.face(snout, fc, (0.1, -0.5, 0.8), amb=0.35)
    c.face(c.poly([(hx + 2.6, hy + 0.0), (hx + 4.5, hy + 0.6 + butt * 0.6), (hx + 4.0, hy + 2.0 + butt * 0.6), (hx + 2.4, hy + 2.2)]), mz, (0.2, -0.3, 0.9), amb=0.5)
    # the horn: a full curl round the ear, thick at the root
    pts = []; ccx, ccy = hx - 2.2, hy + 0.2
    for i in range(14):
        t = i / 13.0; a_ = math.radians(-62 - 275 * t) + butt * 0.3; r_ = 3.3 - 1.5 * t
        pts.append((ccx + math.cos(a_) * r_, ccy + math.sin(a_) * r_ * 1.05))
    horn_curve(c, pts, 1.6, 0.8, hn, ridges=3)
    eyx, eyy = hx + 1.6, hy - 0.8
    if squint: c.put(eyx - 1, eyy + 0.4, PAL.col('ink', 1)); c.put(eyx, eyy + 0.4, PAL.col('ink', 1))
    else: c.put(eyx, eyy, PAL.col(*f['eye']))
    c.put(hx + 4.2, hy + 0.6 + butt * 0.6, PAL.col('ink', 1))
    layers.append(flat(c))
    return compose(layers)


def ram_front(f, P, k=1.0, step=0, back=False):
    S = 48; G = 45; c = SC(S, k, 5 if back else 4); fl = c.mat(f['fleece'], 3, f.get('first')); sk = c.mat(f['legs'], 2, f.get('legs_first')); hf = c.mat(f['hoof'], 2, f.get('hoof_first'))
    fc = c.mat(f['face'], 2, f.get('face_first')); mz = c.mat(f['muzzle'], 2, f.get('muzzle_first')); hn = c.mat(f['horn'], 3, f.get('horn_first'))
    mid = 24; cy = 33.0
    for kk, lx in enumerate((mid - 4.8, mid + 4.8)):                      # the far pair, darker and a little shorter
        up = 1 if kk != step % 2 else 0
        limb(c, [(lx, 38), (lx, G - up)], [2.0, 2.0], sk, far=True); c.fill(c.rect(lx - 1.0, G - up - 1, lx + 1.0, G - up + 1), hf, 0.2)
    if back:
        lobes = [(mid - 5.0, cy - 0.4, 3.6, 3.8), (mid + 5.0, cy - 0.4, 3.6, 3.8), (mid, cy - 2.8, 5.0, 4.2), (mid - 3.2, cy + 2.6, 4.0, 3.0), (mid + 3.2, cy + 2.6, 4.0, 3.0)]
        # the head beyond the fleece: the curls show at either side of it
        right = [(mid + 2.6 + math.cos(a_) * 2.8, cy - 7.6 + math.sin(a_) * 2.6) for a_ in np.linspace(-2.6, 1.6, 9)]      # 0.92.0: the two curls mirror each other
        for pts in (right, [(2 * mid - x, y) for (x, y) in right]): horn_curve(c, pts, 1.5, 0.9, hn)
        c.sphere(c.ellipse(mid, cy - 7.4, 3.0, 2.6), fc, mid - 1, cy - 8.4, 3.5, 3)
        fleece(c, lobes, fl, (mid - 1.5, cy - 2), (9, 7.5), rim=0.24, big_k=0.86)
    else:
        lobes = [(mid, cy + 0.4, 5.6, 4.4), (mid - 5.4, cy + 0.4, 3.2, 3.4), (mid + 5.4, cy + 0.4, 3.2, 3.4), (mid - 3.2, cy - 3.0, 3.4, 3.0), (mid + 3.2, cy - 3.0, 3.4, 3.0)]
        fleece(c, lobes, fl, (mid - 1.5, cy - 2), (9, 7.5), rim=0.24, big_k=0.86)
    for kk, lx in enumerate((mid - 3.0, mid + 3.0)):
        up = 1 if kk == step % 2 else 0
        limb(c, [(lx, 38), (lx, G - up)], [2.2, 2.0], sk); c.fill(c.rect(lx - 1.0, G - up - 1, lx + 1.2, G - up + 1), hf, 0.4)
    if f.get('crystals'):
        cr = c.mat(f['crystals'], 2, f.get('crystals_first'))
        for dx_ in (-4.0, 4.0): c.face(c.poly([(mid + dx_ - 1.2, cy - 4.4), (mid + dx_ + (0.8 if dx_ > 0 else -0.8), cy - 8.6), (mid + dx_ + 1.2, cy - 4.4)]), cr, (-0.5, -0.7, 0.5), amb=0.4)
    if not back:
        hy = cy - 3.4
        for sgn in (-1, 1):                                               # a curl either side of the face: back from the brow, out, down and forward
            pts = []
            for i in range(12):
                t = i / 11.0; a_ = math.radians(-150 + 270 * t); r_ = 2.6 - 0.9 * t
                pts.append((mid + sgn * (3.9 + math.cos(a_) * r_), hy + 0.6 + math.sin(a_) * r_))
            horn_curve(c, pts, 1.5, 0.8, hn, ridges=2)
        c.sphere(c.poly([(mid - 2.4, hy - 2.8), (mid + 2.4, hy - 2.8), (mid + 1.6, hy + 4.0), (mid - 1.6, hy + 4.0)]), fc, mid - 1, hy - 2, 3.4, 4)
        c.face(c.poly([(mid - 1.5, hy + 2.0), (mid + 1.5, hy + 2.0), (mid + 1.1, hy + 4.4), (mid - 1.1, hy + 4.4)]), mz, (0, 0.2, 1), amb=0.5)
        c.put(mid - 2, hy - 0.2, PAL.col(*f['eye'])); c.put(mid + 1, hy - 0.2, PAL.col(*f['eye']))
    return finish(c)


def ram_frames(f, P, k=1.0):
    S_ = lambda **kw: ram_side(f, P, k, **kw)
    return [S_(), S_(head=(0, 1)),
            S_(legs=((3, -3), (-2, 2))), S_(body=(0, -1), legs=((0, 1), (1, -1)), lift=(0, 2, 2, 0)),
            S_(legs=((-2, 3), (3, -3))), S_(body=(0, -1), legs=((1, -1), (0, 1)), lift=(2, 0, 0, 2)),
            S_(body=(-2, 0), legs=((2, 1), (1, 2)), crouch=1, butt=0.6),                        # 6 wind-up: head down, weight back
            S_(body=(2, 0), legs=((4, -3), (3, -2)), lift=(1, 0, 0, 0), butt=1.0),             # 7 strike: the horns drive in
            S_(body=(-2, -1), head=(-1, -1), legs=((-1, 2), (1, 1)), squint=True),             # 8 hurt
            S_(body=(-3, 0), legs=((3, 2), (2, 2)), crouch=2, butt=1.0),                       # 9 deep wind-up: pawing, head low
            S_(body=(1, 0), legs=((2, -2), (1, -1)), butt=0.5),                                # 10 follow-through
            ram_front(f, P, k, 0), ram_front(f, P, k, 1), ram_front(f, P, k, 0, True), ram_front(f, P, k, 1, True)]


# ------------------------------------------------------------------ the mesa ram
def ibex_side(f, P, k=1.0, body=(0, 0), head=(0, 0), legs=((1, -1), (-1, 1)), lift=(0, 0, 0, 0), crouch=0, squint=False, butt=0.0, tail=0.0):
    S = 48; G = 45; bx, by = body[0], body[1] + crouch; layers = []
    cx, cy = 21.0 + bx, 33.2 + by; sh = (cx + 5.0, cy + 2.2); hp = (cx - 5.2, cy + 2.0)
    c0 = SC(S, k, 2); bd0 = c0.mat(f['body'], 3, f.get('first')); hf0 = c0.mat(f['hoof'], 2, f.get('hoof_first'))
    legs4(c0, f, P, G, sh, hp, legs, lift, True, (None, bd0, hf0)); layers.append(flat(c0))
    c = SC(S, k, 4); bd = c.mat(f['body'], 3, f.get('first')); bl = c.mat(f['belly'], 2, f.get('belly_first')); hf = c.mat(f['hoof'], 2, f.get('hoof_first'))
    hn = c.mat(f['horn'], 3, f.get('horn_first')); dk = c.mat(f['dark'], 2, f.get('dark_first'))
    # the short upturned tail, the pale rump, the deep chest
    c.sphere(c.ellipse(hp[0] - 2.6, cy - 2.6 - tail, 1.3, 1.8), bd, hp[0] - 3, cy - 3.4, 2, 2.4)
    c.sphere(c.ellipse(cx, cy, 7.6, 4.6), bd, cx - 2, cy - 2.4, 9, 6)
    c.sphere(c.ellipse(cx + 4.4, cy + 0.6, 3.8, 4.4), bd, cx + 3, cy - 1.6, 4.6, 5)
    c.sphere(c.ellipse(hp[0] - 1.0, cy - 0.4, 2.0, 3.2) & (c.m == bd), bl, hp[0] - 1.5, cy - 1.5, 2.4, 3.4, amb=0.5)
    c.sphere(c.ellipse(cx + 0.4, cy + 3.6, 6.0, 1.4) & (c.m == bd), bl, cx, cy + 2.6, 7, 2.4, amb=0.45)
    legs4(c, f, P, G, sh, hp, legs, lift, False, (None, bd, hf))
    if f.get('fins'):
        fn = c.mat(f['fins'], 2, f.get('fins_first'))
        for (dx_, h_) in ((-3.0, 2.6), (0.4, 3.4), (3.6, 2.6)): c.face(c.poly([(cx + dx_ - 1.6, cy - 4.0), (cx + dx_ + 0.8, cy - 4.0 - h_), (cx + dx_ + 1.6, cy - 4.0)]), fn, (-0.4, -0.7, 0.5), amb=0.45)
    # neck held up, the narrow head, the beard, the horns sweeping back over the shoulders
    hx, hy = cx + 9.0 + head[0] + butt * 1.4, cy - 7.4 + head[1] + butt * 4.0
    c.sphere(c.poly([(cx + 3.0, cy - 3.6), (hx - 1.8, hy - 1.0), (hx + 0.6, hy + 2.0), (cx + 7.6, cy + 1.6)]), bd, cx + 4, cy - 4, 4, 5)
    c.sphere(c.ellipse(hx, hy, 2.4, 2.2), bd, hx - 1, hy - 1, 3, 3)
    c.face(c.poly([(hx + 0.4, hy - 1.4), (hx + 3.8, hy + 1.2 + butt * 0.4), (hx + 3.4, hy + 2.6 + butt * 0.4), (hx + 0.2, hy + 2.0)]), bd, (0.1, -0.5, 0.8), amb=0.35)
    c.face(c.poly([(hx + 1.8, hy + 0.8), (hx + 3.9, hy + 1.4 + butt * 0.4), (hx + 3.4, hy + 2.6 + butt * 0.4), (hx + 1.6, hy + 2.4)]), bl, (0.2, -0.3, 0.9), amb=0.5)
    c.fill(c.poly([(hx + 0.6, hy + 2.0), (hx + 2.6, hy + 2.4), (hx + 1.6, hy + 4.6), (hx + 0.6, hy + 4.4)]), dk, 0.4)       # the beard
    c.face(c.poly([(hx - 1.6, hy - 0.4), (hx - 3.6, hy + 0.6), (hx - 1.2, hy + 0.8)]), bd, (-0.4, -0.5, 0.7), amb=0.3)         # the small ear
    # the horn sweeps up from the brow and back over the shoulders; lowered for the charge
    ctrl = [(hx - 0.2, hy - 1.6), (hx - 1.6 - butt * 0.4, hy - 5.6 + butt * 2.6), (hx - 5.8 + butt * 2.0, hy - 7.4 + butt * 3.6), (hx - 9.6 + butt * 4.2, hy - 5.2 + butt * 4.8)]
    pts = bez(ctrl[0], ctrl[1], ctrl[2], 6)[:-1] + bez(ctrl[2], (ctrl[2][0] - 2.0, ctrl[2][1] + 0.2), ctrl[3], 5)
    horn_curve(c, pts, 1.5, 0.7, hn, ridges=4, ridge_mat=hn)
    eyx, eyy = hx + 1.2, hy - 0.6
    if squint: c.put(eyx - 1, eyy + 0.4, PAL.col('ink', 1)); c.put(eyx, eyy + 0.4, PAL.col('ink', 1))
    else: c.put(eyx, eyy, PAL.col(*f['eye']))
    c.put(hx + 3.6, hy + 1.2 + butt * 0.4, PAL.col('ink', 1))
    layers.append(flat(c))
    return compose(layers)


def ibex_front(f, P, k=1.0, step=0, back=False):
    S = 48; G = 45; c = SC(S, k, 5 if back else 4); bd = c.mat(f['body'], 3, f.get('first')); bl = c.mat(f['belly'], 2, f.get('belly_first'))
    hf = c.mat(f['hoof'], 2, f.get('hoof_first')); hn = c.mat(f['horn'], 3, f.get('horn_first')); dk = c.mat(f['dark'], 2, f.get('dark_first'))
    mid = 24; cy = 33.6; hy = 26.4
    for kk, lx in enumerate((mid - 4.4, mid + 4.4)):
        up = 1 if kk != step % 2 else 0
        limb(c, [(lx, 36), (lx, G - up)], [2.2, 2.2], bd, far=True); c.fill(c.rect(lx - 1.1, G - up - 1, lx + 1.1, G - up + 1), hf, 0.2)
    if back:
        for sgn in (-1, 1):                                   # the horns rise beyond the head and arch back toward us
            pts = bez((mid + sgn * 1.0, hy - 1.8), (mid + sgn * 1.8, hy - 9.0), (mid + sgn * 4.4, hy - 9.4), 10); horn_curve(c, pts, 1.3, 0.7, hn, ridges=3)
        c.sphere(c.ellipse(mid, hy, 2.6, 2.4), bd, mid - 1, hy - 1, 3, 3)
        c.sphere(c.ellipse(mid, cy, 5.2, 5.0), bd, mid - 1.6, cy - 2.4, 6.4, 6)
        c.sphere(c.ellipse(mid, cy + 0.6, 3.4, 3.4) & (c.m == bd), bl, mid - 1, cy, 3.6, 3.6, amb=0.5)      # the pale rump
        c.sphere(c.ellipse(mid, cy - 3.0, 1.0, 1.4), bd, mid - 0.5, cy - 3.6, 1.4, 1.8)                    # the short tail, up
    else:
        c.sphere(c.ellipse(mid, cy, 5.6, 4.8), bd, mid - 1.6, cy - 2.4, 6.6, 6)
        c.sphere(c.ellipse(mid, cy + 1.0, 2.6, 3.2) & (c.m == bd), bl, mid - 1, cy, 3, 3.4, amb=0.5)
    if f.get('fins'):
        fn = c.mat(f['fins'], 2, f.get('fins_first'))
        for dx_ in (-3.0, 3.0): c.face(c.poly([(mid + dx_ - 1.2, cy - 3.4), (mid + dx_ * 1.3, cy - 7.4), (mid + dx_ + 1.2, cy - 3.4)]), fn, (-0.4, -0.7, 0.5), amb=0.45)
    for kk, lx in enumerate((mid - 2.6, mid + 2.6)):
        up = 1 if kk == step % 2 else 0
        m = limb(c, [(lx, 36), (lx, G - up)], [2.4, 2.2], bd)
        if not back: c.fill(m & c.rect(lx - 0.2, 36, lx + 2, G), bl, 0.5)
        c.fill(c.rect(lx - 1.1, G - up - 1, lx + 1.2, G - up + 1), hf, 0.4)
    if not back:
        for sgn in (-1, 1):
            pts = bez((mid + sgn * 1.0, hy - 1.8), (mid + sgn * 1.8, hy - 9.0), (mid + sgn * 4.4, hy - 9.4), 10); horn_curve(c, pts, 1.3, 0.7, hn, ridges=3)
            c.face(c.poly([(mid + sgn * 2.0, hy - 0.2), (mid + sgn * 3.8, hy + 0.6), (mid + sgn * 2.0, hy + 1.2)]), bd, (-0.3, -0.5, 0.7), amb=0.35)
        c.sphere(c.poly([(mid - 2.2, hy - 2.2), (mid + 2.2, hy - 2.2), (mid + 1.4, hy + 3.4), (mid - 1.4, hy + 3.4)]), bd, mid - 1, hy - 2, 3, 4)
        c.face(c.poly([(mid - 1.4, hy + 1.6), (mid + 1.4, hy + 1.6), (mid + 1.0, hy + 3.6), (mid - 1.0, hy + 3.6)]), bl, (0, 0.2, 1), amb=0.5)
        c.fill(c.poly([(mid - 1.0, hy + 3.4), (mid + 1.0, hy + 3.4), (mid + 0.4, hy + 6.0), (mid - 0.4, hy + 6.0)]), dk, 0.4)
        c.put(mid - 2, hy - 0.4, PAL.col(*f['eye'])); c.put(mid + 1, hy - 0.4, PAL.col(*f['eye']))
    return finish(c)


def ibex_frames(f, P, k=1.0):
    S_ = lambda **kw: ibex_side(f, P, k, **kw)
    return [S_(), S_(head=(0, 1), tail=0.6),
            S_(legs=((3, -3), (-2, 2))), S_(body=(0, -1), legs=((0, 1), (1, -1)), lift=(0, 2, 2, 0)),
            S_(legs=((-2, 3), (3, -3))), S_(body=(0, -1), legs=((1, -1), (0, 1)), lift=(2, 0, 0, 2)),
            S_(body=(-2, 0), legs=((2, 1), (1, 2)), crouch=1, butt=0.6),
            S_(body=(2, 0), legs=((4, -3), (3, -2)), lift=(1, 0, 0, 0), butt=1.0),
            S_(body=(-2, -1), head=(-1, -1), legs=((-1, 2), (1, 1)), squint=True, tail=0.8),
            S_(body=(-3, 0), legs=((3, 2), (2, 2)), crouch=2, butt=1.0, head=(0, 0)),
            S_(body=(1, 0), legs=((2, -2), (1, -1)), butt=0.5),
            ibex_front(f, P, k, 0), ibex_front(f, P, k, 1), ibex_front(f, P, k, 0, True), ibex_front(f, P, k, 1, True)]


# ------------------------------------------------------------------ the plains bison
def bison_side(f, P, k=1.0, body=(0, 0), head=(0, 0), legs=((1, -1), (-1, 1)), lift=(0, 0, 0, 0), crouch=0, squint=False, butt=0.0, tail=0.0):
    S = 64; G = 61; bx, by = body[0], body[1] + crouch; layers = []
    cx, cy = 30.0 + bx, 45.0 + by; sh = (cx + 7.6, cy + 3.4); hp = (cx - 9.6, cy + 3.0)
    c0 = SC(S, k, 2); bd0 = c0.mat(f['body'], 3, f.get('first')); wl0 = c0.mat(f['wool'], 3, f.get('wool_first')); hf0 = c0.mat(f['hoof'], 2, f.get('hoof_first'))
    legs4(c0, f, P, G, sh, hp, legs, lift, True, (None, bd0, hf0))
    c0.sphere(c0.ellipse(sh[0] - 1.6, sh[1] + 4.0, 3.0, 4.2), wl0, sh[0] - 2.4, sh[1] + 2.4, 3.6, 4.6, base=-0.2)       # the far foreleg's woolly sleeve
    layers.append(flat(c0))
    c1 = SC(S, k, 3); bd1 = c1.mat(f['body'], 3, f.get('first')); wl1 = c1.mat(f['wool'], 3, f.get('wool_first'))
    tb = (hp[0] - 3.2, cy - 3.6); tpts = bez(tb, (tb[0] - 2.4, tb[1] + 2.0 - tail * 2), (tb[0] - 2.4 - tail * 2.4, tb[1] + 9.0 - tail * 4), 8)
    tube(c1, tpts, 0.9, 0.8, bd1); q = tpts[-1]; c1.sphere(c1.ellipse(q[0], q[1] + 0.8, 1.5, 2.2), wl1, q[0] - 0.5, q[1], 2, 2.4)
    layers.append(flat(c1))
    c = SC(S, k, 4); bd = c.mat(f['body'], 3, f.get('first')); wl = c.mat(f['wool'], 3, f.get('wool_first')); hf = c.mat(f['hoof'], 2, f.get('hoof_first'))
    hn = c.mat(f['horn'], 2, f.get('horn_first')); fc = c.mat(f.get('face', f['wool']), 2, f.get('face_first'))
    # lean hindquarters and the barrel in short hair, sloping up to the hump
    c.sphere(c.poly([(hp[0] - 3.4, cy - 3.6), (cx + 2.0, cy - 9.0), (cx + 4.0, cy + 5.6), (hp[0] - 2.6, cy + 4.6)]), bd, cx - 6, cy - 6, 12, 8)
    c.sphere(c.ellipse(hp[0] - 0.4, cy - 0.2, 4.4, 5.0), bd, hp[0] - 2.4, cy - 3, 5.4, 6)
    legs4(c, f, P, G, sh, hp, legs, lift, False, (None, bd, hf))
    # the hump and the woolly front half: shoulders, chest and the sleeve of the near foreleg
    lobes = [(cx + 0.6, cy - 5.6, 5.0, 5.4), (cx + 4.4, cy - 8.4, 5.6, 4.6), (cx + 8.2, cy - 6.4, 4.8, 5.0), (cx + 2.8, cy + 0.4, 5.2, 5.2),
             (cx + 8.6, cy + 0.4, 4.6, 5.4), (cx + 5.6, cy - 2.6, 5.6, 5.0), (sh[0] + 0.6, sh[1] + 4.6, 3.0, 4.2)]
    fleece(c, lobes, wl, (cx + 3, cy - 5), (11, 10), rim=0.0, big_k=0.92)
    if f.get('crystals'):
        cr = c.mat(f['crystals'], 2, f.get('crystals_first'))
        for (dx_, h_) in ((0.0, 3.4), (3.8, 4.6), (7.6, 3.4)): c.face(c.poly([(cx + dx_ - 1.5, cy - 11.6 + abs(dx_ - 4) * 0.3), (cx + dx_ + 0.2, cy - 11.6 - h_), (cx + dx_ + 1.5, cy - 11.6 + abs(dx_ - 4) * 0.3)]), cr, (-0.5, -0.7, 0.5), amb=0.4)
    # the massive low head: a woolly cap, a dark face, the beard, the short horns out and up
    hx, hy = cx + 15.0 + head[0] + butt * 1.5, cy - 0.4 + head[1] + butt * 3.0
    fleece(c, [(hx - 1.4, hy - 3.0, 3.6, 3.2), (hx - 0.4, hy + 3.4, 2.6, 4.0)], wl, (hx - 2, hy - 2), (5, 6), rim=0.0, big_k=0.92)           # cap and beard
    c.sphere(c.poly([(hx - 1.2, hy - 1.6), (hx + 4.0, hy + 0.2), (hx + 4.2, hy + 2.8), (hx + 0.6, hy + 3.6), (hx - 1.6, hy + 1.2)]), fc, hx, hy - 0.4, 4, 3.6)
    hp_ = [(hx - 2.6, hy - 3.6), (hx - 1.0 + butt * 1.2, hy - 6.4 + butt * 1.0), (hx + 1.4 + butt * 2.0, hy - 6.8 + butt * 2.0)]
    horn_curve(c, bez(hp_[0], hp_[1], hp_[2], 6), 1.3, 0.6, hn)
    eyx, eyy = hx + 0.8, hy - 0.2
    if squint: c.put(eyx - 1, eyy + 0.4, PAL.col('ink', 1)); c.put(eyx, eyy + 0.4, PAL.col('ink', 1))
    else: c.put(eyx, eyy, PAL.col(*f['eye']))
    c.put(hx + 3.8, hy + 1.2, PAL.col('ink', 1))
    layers.append(flat(c))
    return compose(layers)


def bison_front(f, P, k=1.0, step=0, back=False):
    S = 64; G = 61; c = SC(S, k, 5 if back else 4); bd = c.mat(f['body'], 3, f.get('first')); wl = c.mat(f['wool'], 3, f.get('wool_first'))
    hf = c.mat(f['hoof'], 2, f.get('hoof_first')); hn = c.mat(f['horn'], 2, f.get('horn_first')); fc = c.mat(f.get('face', f['wool']), 2, f.get('face_first'))
    mid = 32; hy = 46.0
    if back:
        fleece(c, [(mid - 4.4, 38.0, 6.0, 5.6), (mid + 4.4, 38.0, 6.0, 5.6), (mid, 35.6, 6.4, 5.0)], wl, (mid - 2, 36), (11, 8), rim=0.0, big_k=0.92)     # the hump beyond
        for sgn in (-1, 1):
            pts = bez((mid + sgn * 5.0, 41.6), (mid + sgn * 8.4, 40.6), (mid + sgn * 8.8, 37.4), 6); horn_curve(c, pts, 1.2, 0.6, hn)
        for kk, lx in enumerate((mid - 4.6, mid + 4.6)):
            up = 1 if kk == step % 2 else 0
            limb(c, [(lx, 48), (lx + (0.6 if kk == 0 else -0.6), 54), (lx, G - up)], [3.6, 2.6, 2.4], bd); c.fill(c.rect(lx - 1.3, G - up - 1, lx + 1.4, G - up + 1), hf, 0.4)
        c.sphere(c.ellipse(mid, 46.0, 6.6, 6.4), bd, mid - 2, 43, 8, 7.5)
        tpts = bez((mid, 42.0), (mid + (1 if step else -1) * 0.6, 47.0), (mid + (1 if step else -1) * 1.0, 51.6), 7); tube(c, tpts, 0.9, 0.8, bd)
        q = tpts[-1]; c.sphere(c.ellipse(q[0], q[1] + 0.8, 1.5, 2.2), wl, q[0] - 0.5, q[1], 2, 2.4)
        return finish(c)
    for kk, lx in enumerate((mid - 6.4, mid + 6.4)):
        up = 1 if kk != step % 2 else 0
        limb(c, [(lx, 50), (lx, G - up)], [2.4, 2.4], bd, far=True); c.fill(c.rect(lx - 1.2, G - up - 1, lx + 1.3, G - up + 1), hf, 0.2)
    fleece(c, [(mid - 6.2, 40.0, 5.6, 6.0), (mid + 6.2, 40.0, 5.6, 6.0), (mid, 36.4, 7.6, 5.2), (mid - 4.0, 49.0, 4.0, 4.6), (mid + 4.0, 49.0, 4.0, 4.6)], wl, (mid - 2, 40), (12, 11), rim=0.0, big_k=0.92)
    for kk, lx in enumerate((mid - 4.0, mid + 4.0)):
        up = 1 if kk == step % 2 else 0
        limb(c, [(lx, 52), (lx, G - up)], [2.8, 2.6], bd); c.fill(c.rect(lx - 1.4, G - up - 1, lx + 1.5, G - up + 1), hf, 0.4)
    if f.get('crystals'):
        cr = c.mat(f['crystals'], 2, f.get('crystals_first'))
        for dx_ in (-4.0, 0.0, 4.0): c.face(c.poly([(mid + dx_ - 1.4, 32.4), (mid + dx_ * 1.2, 28.0 - (1.0 if dx_ == 0 else 0)), (mid + dx_ + 1.4, 32.4)]), cr, (-0.5, -0.7, 0.5), amb=0.4)
    for sgn in (-1, 1):
        pts = bez((mid + sgn * 4.4, hy - 4.0), (mid + sgn * 8.0, hy - 5.0), (mid + sgn * 8.4, hy - 8.6), 6); horn_curve(c, pts, 1.3, 0.6, hn)
    fleece(c, [(mid, hy - 4.6, 5.4, 3.6), (mid, hy + 5.0, 3.0, 4.2)], wl, (mid - 2, hy - 2), (6, 7), rim=0.0, big_k=0.92)
    c.sphere(c.poly([(mid - 3.6, hy - 2.6), (mid + 3.6, hy - 2.6), (mid + 2.6, hy + 3.6), (mid - 2.6, hy + 3.6)]), fc, mid - 1, hy - 2, 4.5, 5)
    c.put(mid - 3, hy - 1, PAL.col(*f['eye'])); c.put(mid + 2, hy - 1, PAL.col(*f['eye']))
    c.put(mid - 1, hy + 2.6, PAL.col('ink', 1)); c.put(mid, hy + 2.6, PAL.col('ink', 1))
    return finish(c)


def bison_frames(f, P, k=1.0):
    S_ = lambda **kw: bison_side(f, P, k, **kw)
    return [S_(), S_(head=(0, 1), tail=0.3),
            S_(legs=((3, -3), (-2, 2))), S_(body=(0, -1), legs=((0, 1), (1, -1)), lift=(0, 2, 2, 0)),
            S_(legs=((-2, 3), (3, -3))), S_(body=(0, -1), legs=((1, -1), (0, 1)), lift=(2, 0, 0, 2)),
            S_(body=(-2, 0), legs=((2, 1), (1, 2)), crouch=1, butt=0.5, tail=0.5),
            S_(body=(2, 0), legs=((4, -3), (3, -2)), lift=(1, 0, 0, 0), butt=1.0, tail=0.8),
            S_(body=(-2, -1), head=(-1, -2), legs=((-1, 2), (1, 1)), squint=True, tail=0.6),
            S_(body=(-3, 0), legs=((3, 2), (2, 2)), crouch=2, butt=1.0, tail=0.9),
            S_(body=(1, 0), legs=((2, -2), (1, -1)), butt=0.5, tail=0.4),
            bison_front(f, P, k, 0), bison_front(f, P, k, 1), bison_front(f, P, k, 0, True), bison_front(f, P, k, 1, True)]


# ------------------------------------------------------------------ forms (gen_creatures.variant's colours, as palette ramps)
RAM = dict(leg_w=2.0, feet=(0.6, -2.2, 1.0, 3.0), hoof_h=1.6, hock=3.4)
RAM_FORMS = [
    {'name': 'common', 'fleece': 'slate', 'first': 3, 'legs': 'ui_slate', 'legs_first': 1, 'hoof': 'ink', 'hoof_first': 1, 'face': 'ui_slate', 'face_first': 1,
     'muzzle': 'snow', 'muzzle_first': 2, 'horn': 'petal_yellow', 'horn_first': 1, 'eye': ('cloth_yellow', 3)},
    {'name': 'Wildmark', 'fleece': 'iron', 'first': 2, 'legs': 'basalt', 'legs_first': 2, 'hoof': 'ink', 'hoof_first': 1, 'face': 'basalt', 'face_first': 2,
     'muzzle': 'snow', 'muzzle_first': 2, 'horn': 'cloth_yellow', 'horn_first': 1, 'eye': ('cloth_yellow', 3)},
    {'name': 'Pale', 'fleece': 'snow', 'first': 4, 'legs': 'slate', 'legs_first': 3, 'hoof': 'slate', 'hoof_first': 1, 'face': 'slate', 'face_first': 3,
     'muzzle': 'petal_white', 'muzzle_first': 2, 'horn': 'petal_blue', 'horn_first': 2, 'eye': ('petal_red', 1)},
    {'name': 'Frost', 'fleece': 'mithril', 'first': 2, 'legs': 'water', 'legs_first': 2, 'hoof': 'cloth_navy', 'hoof_first': 1, 'face': 'water', 'face_first': 2,
     'muzzle': 'snow', 'muzzle_first': 5, 'horn': 'snow', 'horn_first': 4, 'crystals': 'crystal_blue', 'crystals_first': 2, 'eye': ('cloth_navy', 0)},
    {'name': 'Gilded', 'fleece': 'gold', 'first': 2, 'legs': 'leaf_gold', 'legs_first': 1, 'hoof': 'brass', 'hoof_first': 1, 'face': 'leaf_gold', 'face_first': 1,
     'muzzle': 'cloth_yellow', 'muzzle_first': 3, 'horn': 'petal_white', 'horn_first': 2, 'eye': ('ink', 0)},
]
IBEX = dict(leg_w=2.2, feet=(0.4, -1.8, 1.0, 2.8), hoof_h=1.6, hock=3.6, horn_len=9.0)
IBEX_FORMS = [
    {'name': 'common', 'body': 'rust', 'first': 1, 'belly': 'fur_cream', 'belly_first': 2, 'dark': 'bark', 'dark_first': 2, 'hoof': 'bark_dark', 'hoof_first': 1,
     'horn': 'bark_dark', 'horn_first': 1, 'eye': ('ink', 0)},
    {'name': 'Wildmark', 'body': 'leaf_red', 'first': 1, 'belly': 'skin_2', 'belly_first': 2, 'dark': 'barrens', 'dark_first': 1, 'hoof': 'bark_dark', 'hoof_first': 1,
     'horn': 'barrens', 'horn_first': 1, 'eye': ('ink', 0)},
    {'name': 'Pale', 'body': 'salt', 'first': 1, 'belly': 'petal_white', 'belly_first': 2, 'dark': 'stone_warm', 'dark_first': 3, 'hoof': 'stone_warm', 'hoof_first': 2,
     'horn': 'stone_warm', 'horn_first': 2, 'eye': ('petal_red', 1)},
    {'name': 'Storm', 'body': 'obsidian', 'first': 2, 'belly': 'cloth_purple', 'belly_first': 3, 'dark': 'ui_slate', 'dark_first': 1, 'hoof': 'ink', 'hoof_first': 1,
     'horn': 'ui_slate', 'horn_first': 2, 'fins': 'petal_yellow', 'fins_first': 2, 'eye': ('cloth_yellow', 3)},
    {'name': 'Gilded', 'body': 'gold', 'first': 2, 'belly': 'cloth_yellow', 'belly_first': 3, 'dark': 'leaf_gold', 'dark_first': 1, 'hoof': 'brass', 'hoof_first': 1,
     'horn': 'petal_white', 'horn_first': 2, 'eye': ('ink', 0)},
]
BISON = dict(leg_w=2.6, feet=(0.6, -2.6, 1.4, 3.8), hoof_h=1.8, hock=4.6)
BISON_FORMS = [
    {'name': 'common', 'body': 'hair_brown', 'first': 2, 'wool': 'soil', 'wool_first': 2, 'face': 'soil', 'face_first': 1, 'hoof': 'ink', 'hoof_first': 1,
     'horn': 'bark_pale', 'horn_first': 2, 'eye': ('ink', 0)},
    {'name': 'Wildmark', 'body': 'mud', 'first': 3, 'wool': 'mud', 'wool_first': 1, 'face': 'mud', 'face_first': 1, 'hoof': 'ink', 'hoof_first': 1,
     'horn': 'bark_pale', 'horn_first': 2, 'eye': ('ink', 0)},
    {'name': 'Dusk', 'body': 'obsidian', 'first': 1, 'wool': 'crystal_blue', 'wool_first': 1, 'face': 'obsidian', 'face_first': 1, 'hoof': 'ink', 'hoof_first': 1,
     'horn': 'water', 'horn_first': 4, 'eye': ('petal_yellow', 2)},
    {'name': 'Frost', 'body': 'mithril', 'first': 1, 'wool': 'hair_gray', 'wool_first': 2, 'face': 'water', 'face_first': 2, 'hoof': 'cloth_navy', 'hoof_first': 1,
     'horn': 'snow', 'horn_first': 4, 'crystals': 'crystal_blue', 'crystals_first': 2, 'eye': ('cloth_navy', 0)},
    {'name': 'Gilded', 'body': 'gold', 'first': 2, 'wool': 'petal_white', 'wool_first': 1, 'face': 'leaf_gold', 'face_first': 1, 'hoof': 'brass', 'hoof_first': 1,
     'horn': 'brass', 'horn_first': 3, 'eye': ('ink', 0)},
]
SPECIES = {'thunder_ram': (RAM, RAM_FORMS, ram_frames), 'mesa_ram': (IBEX, IBEX_FORMS, ibex_frames), 'plains_bison': (BISON, BISON_FORMS, bison_frames)}


def rows(sid, k=1.0):
    P_, forms, fn = SPECIES[sid]; return [fn(f, P_, k) for f in forms]


if __name__ == '__main__':
    import sys
    for sid in (sys.argv[1:] or SPECIES):
        rs = rows(sid); bgc = PAL.col('grass_steppe', 4) if sid != 'mesa_ram' else PAL.col('barrens', 4)
        sheet([(n, im) for n, im in zip(FRAME_NAMES, rs[0])], os.path.join(PREVIEW, '%s_frames.png' % sid), scale=4, cols=8, bg=bgc, title=sid)
        sheet([(f['name'], fr[0]) for f, fr in zip(SPECIES[sid][1], rs)], os.path.join(PREVIEW, '%s_forms.png' % sid), scale=4, cols=5, bg=bgc, title=sid)
        rep = check_frames(sid, rs); print(sid, 'pass', sum(r['pass'] for r in rep), '/', len(rep), 'box', used_box([im for fr in rs for im in fr[:6]]))
        for r in rep:
            if not r['pass']: print(report_line(r))
