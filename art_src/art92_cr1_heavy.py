# 0.92.0 (cr1): the Greenlands' heavy beasts: the Pasture Ram (Greenmeadow, 48 px frames) and the Elder Bear (Thornwood, 64 px
# frames, also a mount: its back stays where the saddle expects it, MOUNTS seat 19 / cut 25).
# PASTURE RAM: a deep woolly barrel of a body (fleece drawn as soft lobes, never speckle) on four dark legs with cloven hooves; a dark bare
# face with a blunt muzzle and a cap of wool on the forehead; TWO horns, one from each side of the crown, each sweeping back, down behind
# the ear, forward under it and up again beside the cheek in a full curl; the ears stick out sideways under the roots of the horns; amber
# eyes; a short tail.
# ELDER BEAR: massive. On all fours the highest point is the hump of muscle over the shoulders; the rump is lower and round. Four thick
# legs that end FLAT on the ground in broad paws with pale claws; a big wide head with a short paler muzzle and a black nose, small eyes,
# two small round ears; a stub of a tail; moss over the hump and along the back.
from art92_cr1_rig import *

G = 45


# ------------------------------------------------------------------ the ram
def wool(c, cx, cy, rx, ry, mat, n=9, seed=0, amb=0.16):
    """A fleece: overlapping lobes round an ellipse, lit as one ball with each lobe's lower rim a step darker (the kit's foliage)."""
    lobes = []
    for i in range(n):
        a = math.pi + i * math.pi / (n - 1)                           # over the top half, left to right
        lobes.append((cx + math.cos(a) * rx * 0.78, cy + math.sin(a) * ry * 0.62, rx * 0.36, ry * 0.42))
    lobes += [(cx - rx * 0.55, cy + ry * 0.25, rx * 0.42, ry * 0.5), (cx + rx * 0.55, cy + ry * 0.25, rx * 0.42, ry * 0.5), (cx, cy + ry * 0.3, rx * 0.6, ry * 0.55), (cx, cy - ry * 0.1, rx * 0.7, ry * 0.6)]
    return sfoliage(c, lobes, mat, (cx - 1, cy - 2), (rx + 1, ry + 1), rim=0.16, amb=amb)


def ram_side(f, P, k=1.0, body=(0, 0), head=(0, 0), legs=((1, -1), (-1, 1)), lift=(0, 0, 0, 0), crouch=0, squint=False, mouth=False, butt=0):
    bx, by = body[0], body[1] + crouch
    cx, cy = 22.0 + bx, 33.5 + by; layers = []; lw = 2.2
    (nf, nb), (ff, fb) = legs
    def leg(c, mat, hf, x, dxf, up, far):
        m = limb(c, [(x, cy + 3.0), (x + dxf * 0.5, 40.5), (x + dxf, G - up)], [lw + 0.6, lw, lw], mat, far=far)
        c.fill(m & c.rect(0, G - up - 1, 48, 48), hf, 0.42 - (0.2 if far else 0)); return m
    c0 = SC(48, k, 2); fc0 = c0.mat(f['face'], 2); hf0 = c0.mat(f['hoof'], 2)
    leg(c0, fc0, hf0, cx + 4.6, ff, lift[2], True); leg(c0, fc0, hf0, cx - 7.0, fb, lift[3], True)
    layers.append(flat(c0))
    c = SC(48, k, 3); wl = c.mat(f['wool'], 3, f.get('first')); fc = c.mat(f['face'], 2); hf = c.mat(f['hoof'], 2); hn = c.mat(f['horn'], 3, f.get('horn_first'))
    leg(c, fc, hf, cx + 6.6, nf, lift[0], False); leg(c, fc, hf, cx - 5.0, nb, lift[1], False)
    wool(c, cx, cy, 10.5, 6.6, wl)
    if f.get('stripes'):
        st_ = c.mat(f['stripes'], 2)
        for dx_ in (-5, -1, 3): c.fill(c.ellipse(cx + dx_, cy - 3.0, 1.6, 2.6) & (c.m == wl), st_, 0.5)
    c.sphere(c.ellipse(cx - 10.0, cy - 1.8, 1.8, 2.0), wl, cx - 10.5, cy - 2.6, 2.4, 2.4, amb=0.25)                   # the short tail
    for dec in ('crystals', 'spikes', 'fins'):
        if f.get(dec):
            dm = c.mat(f[dec], 2)
            for (dx_, h_) in ((-5, 3), (-1, 3.8), (3, 3)):
                c.face(c.poly([(cx + dx_ - 1.3, cy - 5.6), (cx + dx_ + (0.8 if dec == 'fins' else 0), cy - 5.6 - h_), (cx + dx_ + 1.4, cy - 5.6)]), dm, (-0.5, -0.7, 0.5), amb=0.4)
    if f.get('moss'):
        ms = c.mat(f['moss'], 2)
        for (dx_, w_) in ((-4, 2.2), (0.5, 2.6), (4, 2.0)): c.sphere(c.ellipse(cx + dx_, cy - 6.0, w_, 1.4), ms, cx + dx_ - 0.6, cy - 6.8, w_ + 0.6, 2, amb=0.25)
    layers.append(flat(c))
    # the head over the fleece: dark face, wool cap, curled horn, ear
    c2 = SC(48, k, 4); fc2 = c2.mat(f['face'], 3, f.get('face_first')); wl2 = c2.mat(f['wool'], 2, f.get('first')); hn2 = c2.mat(f['horn'], 3, f.get('horn_first'))
    hx, hy = cx + 10.6 + head[0] + butt, cy - 3.6 + head[1]
    hm = c2.ellipse(hx, hy, 3.2, 2.8) | c2.poly([(hx + 0.6, hy - 2.2), (hx + 5.2 - butt * 0.3, hy + 0.6), (hx + 4.8 - butt * 0.3, hy + 2.6), (hx + 0.2, hy + 2.8)])
    c2.sphere(hm, fc2, hx - 0.5, hy - 1.2, 5.0, 3.8)
    c2.put(hx + 4.6 - butt * 0.3, hy + 0.8, PAL.col('ink', 1))
    if mouth: c2.put(hx + 4.0, hy + 2.0, PAL.col('berry', 1))
    c2.sphere(c2.ellipse(hx - 0.2, hy - 2.6, 2.6, 1.6), wl2, hx - 0.6, hy - 3.2, 3, 2, amb=0.3)                    # the cap of wool
    ear = c2.poly([(hx - 1.4, hy + 0.2), (hx - 4.6, hy + 1.8), (hx - 1.8, hy + 1.6)]); c2.face(ear, fc2, (-0.3, -0.6, 0.7), amb=0.3)
    # the horn: back, down behind the ear, forward under it, up beside the cheek
    hc = (hx - 1.6, hy + 0.6); R = P['horn_r']
    pts = [(hc[0] + R * math.cos(a) * 1.05, hc[1] + R * math.sin(a) * 0.95) for a in np.linspace(-math.pi * 0.42, math.pi * 1.28, 9)]
    pts = [(x, y) for (x, y) in pts]
    ws = [P['horn_w'] - (P['horn_w'] - 1.0) * i / (len(pts) - 1) for i in range(len(pts))]
    m = limb(c2, pts, ws, hn2, shade='cyl')
    c2.add(m & c2.poly([(hc[0] - 8, hc[1] - 8), (hc[0] + 8, hc[1] - 8), (hc[0] + 8, hc[1] - 1.0), (hc[0] - 8, hc[1] - 1.0)]), 0.12)     # the top of the curl catches the light
    if squint: c2.put(hx + 0.8, hy - 0.4, PAL.col('ink', 1)); c2.put(hx + 1.8, hy - 0.4, PAL.col('ink', 1))
    else: c2.put(hx + 1.2, hy - 0.8, PAL.col(*f['eye'])); c2.put(hx + 2.0, hy - 0.8, PAL.col('ink', 1))       # amber eye, a bar of a pupil
    if f.get('horns2'):
        pass
    layers.append(flat(c2))
    return compose(layers)


def ram_front(f, P, k=1.0, step=0, back_view=False):
    c = SC(48, k, 5 if back_view else 4); wl = c.mat(f['wool'], 3, f.get('first')); fc = c.mat(f['face'], 3, f.get('face_first')); hf = c.mat(f['hoof'], 2)
    hn = c.mat(f['horn'], 3, f.get('horn_first')); mid = 24
    for kk, lx in enumerate((mid - 4.0, mid + 4.0)):
        up = 1 if kk == step % 2 else 0
        m = limb(c, [(lx, 37), (lx, G - up)], [2.4, 2.2], fc); c.fill(m & c.rect(0, G - up - 1, 48, 48), hf, 0.42)
    lobes = [(mid - 5.2, 33.5, 3.6, 3.6), (mid + 5.2, 33.5, 3.6, 3.6), (mid - 2.6, 31.0, 3.8, 3.4), (mid + 2.6, 31.0, 3.8, 3.4), (mid, 35.5, 5.6, 3.4), (mid, 32.5, 5.0, 3.6)]
    sfoliage(c, lobes, wl, (mid - 1, 31), (8, 6), rim=0.16, amb=0.16)
    if back_view:
        c.sphere(c.ellipse(mid, 31.8, 1.8, 1.8), wl, mid - 0.6, 31, 2.4, 2.4, amb=0.25)
        hy = 27.0
        c.sphere(c.ellipse(mid, hy, 3.0, 2.8), wl, mid - 1, hy - 1, 3.6, 3.2, amb=0.25)
    else:
        hy = 29.0
        face_ = c.ellipse(mid, hy, 2.8, 2.6) | c.poly([(mid - 2.2, hy), (mid + 2.2, hy), (mid + 1.6, hy + 4.4), (mid - 1.6, hy + 4.4)])
        c.sphere(face_, fc, mid - 0.8, hy - 0.6, 3.4, 4.2)
        c.sphere(c.ellipse(mid, hy - 2.4, 2.8, 1.6), wl, mid - 0.6, hy - 3, 3.2, 2, amb=0.3)
        c.put(mid - 1, hy + 3.4, PAL.col('ink', 1)); c.put(mid, hy + 3.4, PAL.col('ink', 1))
        for sgn in (-1, 1): c.put(mid + sgn * 1.6 - (1 if sgn < 0 else 0), hy, PAL.col(*f['eye']))
    for sgn in (-1, 1):                                                         # the curls either side of the head
        hc = (mid + sgn * 4.0, hy + 0.6); R = P['horn_r']
        pts = [(hc[0] + sgn * R * math.cos(a) * 0.9, hc[1] + R * math.sin(a)) for a in np.linspace(-math.pi * 0.85, math.pi * 0.75, 8)]
        m = limb(c, pts, [P['horn_w'] - (P['horn_w'] - 1.1) * i / 7 for i in range(8)], hn, shade='cyl')
        ear = c.poly([(mid + sgn * 2.2, hy + 1.0), (mid + sgn * 6.4, hy + 3.2), (mid + sgn * 2.6, hy + 2.6)]); c.face(ear, fc, (-0.3 * sgn, -0.6, 0.7), amb=0.3)
    for dec in ('crystals', 'spikes', 'fins'):
        if f.get(dec):
            dm = c.mat(f[dec], 2)
            for dx_ in (-4.5, 4.5): c.face(c.poly([(mid + dx_ - 1.2, 28.6), (mid + dx_, 25.6), (mid + dx_ + 1.3, 28.6)]), dm, (-0.5, -0.7, 0.5), amb=0.4)
    return finish(c)


def ram_frames(f, P, k=1.0):
    S_ = lambda **kw: ram_side(f, P, k, **kw)
    return [S_(), S_(head=(0, 1)),
            S_(legs=((3, -3), (-2, 2))), S_(body=(0, -1), legs=((0, 1), (1, -1)), lift=(0, 2, 2, 0)),
            S_(legs=((-2, 3), (3, -3))), S_(body=(0, -1), legs=((1, -1), (0, 1)), lift=(2, 0, 0, 2)),
            S_(body=(-2, 0), head=(-1, 2), legs=((3, 1), (2, 1)), crouch=1),                    # 6 wind-up: head lowered, horns forward
            S_(body=(2, 0), head=(1, 3), legs=((4, -4), (3, -3)), lift=(1, 0, 0, 0), butt=1),     # 7 strike: the headlong butt
            S_(body=(-2, 0), head=(-1, -1), legs=((-1, 2), (1, 1)), squint=True),               # 8 hurt
            S_(body=(-3, 0), head=(-1, 3), legs=((4, 2), (3, 2)), crouch=2),                    # 9 deep wind-up
            S_(body=(1, 0), head=(1, 2), legs=((2, -2), (2, -2))),                             # 10 follow-through
            ram_front(f, P, k, 0), ram_front(f, P, k, 1), ram_front(f, P, k, 0, True), ram_front(f, P, k, 1, True)]


# ------------------------------------------------------------------ the bear
def bear_side(f, P, k=1.0, body=(0, 0), head=(0, 0), legs=((1, -1), (-1, 1)), lift=(0, 0, 0, 0), crouch=0, squint=False, mouth=False,
              rear=0, ears_back=False):
    """Drawn in a 48 design frame, u = P['u'] (the bear's 64 px frame). rear: the front end lifts (a slam starts on the hind legs)."""
    ca = dict(D=48, u=P['u']); bx, by = body[0], body[1] + crouch; layers = []
    hump = (28.0 + bx, 30.2 + by - rear); rump = (14.5 + bx, 32.0 + by - rear * 0.2)
    (nf, nb), (ff, fb) = legs; lw = P['leg_w']
    def leg(c, mat, x, y0, dxf, up, far, front):
        foot = (x + dxf, G - up)
        m = limb(c, [(x, y0), (x + dxf * 0.5 + (0.6 if front else -0.6), (y0 + foot[1]) / 2.0 + 0.5), (foot[0], foot[1] - 0.8)], [lw + 1.6, lw + 0.6, lw], mat, far=far)
        pw = c.ellipse(foot[0] + 0.8, foot[1] - 0.4, lw / 2.0 + 1.3, 1.1); c.sphere(pw, mat, foot[0], foot[1] - 1, lw, 1.5, amb=0.3, base=-(0.2 if far else 0))
        if not far:                                                          # pale claws: one short row at the front of the paw
            for d in (2.0, 3.0): c.put(foot[0] + d, foot[1], PAL.col(f['claw'], -2))
        return m | pw
    c0 = SC(64, k, 2, **ca); bd0 = c0.mat(f['body'], 3, f.get('first'))
    leg(c0, bd0, hump[0] - 2.4, hump[1] + 5.0, ff, lift[2], True, True); leg(c0, bd0, rump[0] - 2.0, rump[1] + 4.0, fb, lift[3], True, False)
    layers.append(flat(c0))
    c = SC(64, k, 3, **ca); bd = c.mat(f['body'], 3, f.get('first')); bl = c.mat(f['belly'], 2); dk = c.mat(f['dark'], 2)
    bodym = c.ellipse((hump[0] + rump[0]) / 2.0, (hump[1] + rump[1]) / 2.0 + 3.6, 11.0, 5.6) | c.ellipse(hump[0], hump[1] + 4.0, 6.4, 6.0) | c.ellipse(rump[0], rump[1] + 3.4, 5.4, 5.2)
    c.sphere(bodym, bd, (hump[0] + rump[0]) / 2.0 - 3, hump[1] + 1.5, 14, 8)
    c.sphere(c.ellipse((hump[0] + rump[0]) / 2.0 + 1, (hump[1] + rump[1]) / 2.0 + 8.0, 8.0, 1.6) & bodym, bl, (hump[0] + rump[0]) / 2.0, hump[1] + 6, 9, 3, amb=0.35, base=-0.08)
    c.sphere(c.ellipse(rump[0] - 5.0, rump[1] + 1.6, 1.4, 1.3), bd, rump[0] - 5.4, rump[1] + 1, 2, 2, amb=0.3)       # the stub of a tail
    if f.get('stripes'):
        st_ = c.mat(f['stripes'], 2)
        for dx_ in (-7, -3, 1, 5): c.fill(c.poly([(hump[0] - 12 + dx_ + 9, hump[1] + 0.6), (hump[0] - 10.6 + dx_ + 9, hump[1] + 0.8), (hump[0] - 11.6 + dx_ + 9, hump[1] + 5.4), (hump[0] - 12.8 + dx_ + 9, hump[1] + 5.0)]) & bodym, st_, 0.4)
    leg(c, bd, hump[0] + 1.0, hump[1] + 5.4, nf, lift[0], False, True); leg(c, bd, rump[0] + 1.0, rump[1] + 4.4, nb, lift[1], False, False)
    if f.get('moss'):
        ms = c.mat(f['moss'], 2)
        for (mx_, my_, w_) in ((hump[0] - 1.0, hump[1] - 1.4, 3.0), (hump[0] - 5.4, hump[1] - 0.4, 2.6), (rump[0] + 4.0, rump[1] - 1.0, 2.4)):
            c.sphere(c.ellipse(mx_, my_, w_, 1.6), ms, mx_ - 0.8, my_ - 1, w_ + 0.6, 2, amb=0.25)
    for dec in ('crystals', 'spikes', 'fins'):
        if f.get(dec):
            dm = c.mat(f[dec], 2)
            for (dx_, h_) in ((-9, 3), (-5, 4), (-1, 4.5)):
                xx = hump[0] + dx_; yy = hump[1] + 0.6 + max(0, -dx_ - 4) * 0.3
                c.face(c.poly([(xx - 1.4, yy), (xx + (0.9 if dec == 'fins' else 0), yy - h_), (xx + 1.5, yy)]), dm, (-0.5, -0.7, 0.5), amb=0.4)
    layers.append(flat(c))
    # the head
    c2 = SC(64, k, 4, **ca); bd2 = c2.mat(f['body'], 3, f.get('first')); mz = c2.mat(f['muzzle'], 2); dk2 = c2.mat(f['dark'], 2)
    hx, hy = hump[0] + 6.2 + head[0], hump[1] + 4.4 + head[1]
    hm = c2.ellipse(hx, hy, 4.2, 3.8); c2.sphere(hm, bd2, hx - 1.2, hy - 1.6, 5, 4.6)
    snout = c2.ellipse(hx + 3.8, hy + 1.2, 2.6, 2.0) | c2.poly([(hx + 2.0, hy - 0.4), (hx + 6.2, hy + 0.6), (hx + 6.0, hy + 2.8), (hx + 2.0, hy + 3.2)])
    c2.sphere(snout, mz, hx + 3, hy, 3.4, 3, amb=0.35)
    c2.put(hx + 6.0, hy + 0.8, PAL.col('ink', 1)); c2.put(hx + 5.4, hy + 0.8, PAL.col('ink', 1))
    if mouth:
        mo = c2.mat('berry', 1, 1); c2.fill(c2.poly([(hx + 2.6, hy + 2.6), (hx + 6.2, hy + 2.8), (hx + 5.4, hy + 4.4), (hx + 2.4, hy + 3.8)]), mo, 0.3)
        c2.put(hx + 5.6, hy + 3.0, PAL.col('salt', 3))
    for kk, (ex, ey) in enumerate(((hx - 2.8, hy - 3.2), (hx - 0.8, hy - 3.6))):
        er = c2.ellipse(ex - (1.2 if ears_back else 0), ey + (0.8 if ears_back else 0), 1.5, 1.3); c2.sphere(er, bd2, ex - 0.5, ey - 0.5, 1.8, 1.8, amb=0.3, base=-0.14 * (kk == 0))
    if squint: c2.put(hx + 1.0, hy - 0.6, PAL.col('ink', 1)); c2.put(hx + 2.0, hy - 0.6, PAL.col('ink', 1))
    else: c2.put(hx + 1.6, hy - 1.0, PAL.col(*f['eye']))
    layers.append(flat(c2, noline=c2.poly([(0, 0), (hx - 2.6, 0), (hx - 2.6, hy - 1.0), (hx - 1.6, 64), (0, 64)])))
    return compose(layers)


def bear_front(f, P, k=1.0, step=0, back_view=False):
    c = SC(64, k, 5 if back_view else 4, D=48, u=P['u']); bd = c.mat(f['body'], 3, f.get('first')); mzm = c.mat(f['muzzle'], 2); bl = c.mat(f['belly'], 2)
    mid = 24; up = step % 2
    for kk, lx in enumerate((mid - 5.6, mid + 5.6)):                       # four thick legs: the far pair outside, a step darker
        limb(c, [(lx, 36), (lx, G - 0.8 - (1 if kk != up else 0))], [3.4, 3.0], bd, far=True)
    c.sphere(c.ellipse(mid, 35.0, 7.0, 6.6), bd, mid - 2.5, 32, 8.5, 8)
    if back_view:
        c.sphere(c.ellipse(mid, 38.4, 1.4, 1.2), bd, mid - 0.4, 38, 1.8, 1.8, amb=0.3)
    else:
        c.sphere(c.ellipse(mid, 37.0, 4.0, 3.6), bl, mid - 1, 36, 4.5, 4, amb=0.35, base=-0.06)
    for kk, lx in enumerate((mid - 3.6, mid + 3.6)):
        lup = 1 if kk == up else 0
        m = limb(c, [(lx, 37.5), (lx, G - 0.8 - lup)], [3.8, 3.4], bd)
        c.sphere(c.ellipse(lx, G - 0.6 - lup, 2.4, 1.0), bd, lx, G - 1 - lup, 2.4, 1.4, amb=0.3)
        if not back_view:
            for d in (-0.6, 0.6): c.put(lx + d, G - lup, PAL.col(f['claw'], -2))
    hy = 30.0 if not back_view else 29.4
    c.sphere(c.ellipse(mid, hy, 4.6, 4.0), bd, mid - 1.5, hy - 1.5, 5.4, 4.8)
    for sgn in (-1, 1): c.sphere(c.ellipse(mid + sgn * 3.6, hy - 3.4, 1.5, 1.4), bd, mid + sgn * 3.6 - 0.5, hy - 3.9, 1.8, 1.8, amb=0.3)
    if not back_view:
        c.sphere(c.ellipse(mid, hy + 1.8, 2.4, 1.9), mzm, mid - 0.6, hy + 1.2, 2.8, 2.4, amb=0.35)
        c.put(mid - 1, hy + 1.0, PAL.col('ink', 1)); c.put(mid, hy + 1.0, PAL.col('ink', 1))
        for sgn in (-1, 1): c.put(mid + sgn * 2.0 - (1 if sgn < 0 else 0), hy - 1.0, PAL.col(*f['eye']))
    if f.get('moss'):
        ms = c.mat(f['moss'], 2)
        for (mx_, my_, w_) in ((mid - 4.4, 29.6, 2.2), (mid + 4.4, 29.6, 2.2)) if not back_view else ((mid - 2.6, 29.6, 2.6), (mid + 2.4, 30.0, 2.4), (mid, 32.2, 2.6)):
            c.sphere(c.ellipse(mx_, my_, w_, 1.5), ms, mx_ - 0.8, my_ - 1, w_ + 0.6, 2, amb=0.25)
    for dec in ('crystals', 'spikes', 'fins'):
        if f.get(dec):
            dm = c.mat(f[dec], 2)
            for dx_ in (-5.4, 5.4): c.face(c.poly([(mid + dx_ - 1.3, 30.0), (mid + dx_, 26.6), (mid + dx_ + 1.4, 30.0)]), dm, (-0.5, -0.7, 0.5), amb=0.4)
    return finish(c)


def bear_frames(f, P, k=1.0):
    S_ = lambda **kw: bear_side(f, P, k, **kw)
    return [S_(), S_(head=(0, 1)),
            S_(legs=((3, -3), (-2, 2))), S_(body=(0, -1), legs=((0, 1), (1, -1)), lift=(0, 2, 2, 0)),
            S_(legs=((-2, 3), (3, -3))), S_(body=(0, -1), legs=((1, -1), (0, 1)), lift=(2, 0, 0, 2)),
            S_(body=(-1, 0), head=(-1, -2), legs=((1, 1), (1, 1)), lift=(3, 0, 2, 0), rear=3, ears_back=True),   # 6 wind-up: rears up on the hind legs
            S_(body=(2, 0), head=(1, 2), legs=((4, -3), (3, -2)), mouth=True),                                     # 7 strike: the ground pound
            S_(body=(-2, 0), head=(-1, -1), legs=((-1, 2), (1, 1)), squint=True, ears_back=True),                  # 8 hurt
            S_(body=(-2, 0), head=(-1, -3), legs=((1, 2), (1, 2)), lift=(5, 0, 4, 0), rear=5, ears_back=True),    # 9 deep wind-up: reared high
            S_(body=(1, 0), head=(1, 1), legs=((2, -2), (2, -2))),                                                 # 10 follow-through
            bear_front(f, P, k, 0), bear_front(f, P, k, 1), bear_front(f, P, k, 0, True), bear_front(f, P, k, 1, True)]


RAM = dict(horn_r=3.0, horn_w=2.6)
BEAR = dict(u=1.3, leg_w=3.0)
RAM_FORMS = [
    {'name': 'common', 'wool': 'cloth_white', 'first': 1, 'face': 'cloth_black', 'face_first': 1, 'hoof': 'coal', 'horn': 'wood_light', 'horn_first': 1, 'eye': ('petal_yellow', 2)},
    {'name': 'Wildmark', 'wool': 'reed', 'first': 2, 'face': 'cloth_black', 'face_first': 1, 'hoof': 'coal', 'horn': 'wood_light', 'horn_first': 1, 'eye': ('petal_yellow', 2), 'stripes': 'grass_swamp'},
    {'name': 'Dusk', 'wool': 'obsidian', 'first': 1, 'face': 'ash', 'face_first': 1, 'hoof': 'coal', 'horn': 'gold', 'horn_first': 2, 'eye': ('petal_yellow', 2)},
    {'name': 'Bloom', 'wool': 'cloth_pink', 'first': 2, 'face': 'berry', 'face_first': 1, 'hoof': 'berry', 'horn': 'salt', 'horn_first': 1, 'eye': ('ink', 0), 'moss': 'leaf'},
    {'name': 'Gilded', 'wool': 'gold', 'first': 2, 'face': 'brass', 'face_first': 1, 'hoof': 'brass', 'horn': 'salt', 'horn_first': 1, 'eye': ('ink', 0)},
]
BEAR_FORMS = [
    {'name': 'common', 'body': 'hair_brown', 'first': 1, 'belly': 'cloth_brown', 'muzzle': 'cloth_brown', 'dark': 'soil', 'claw': 'bark_pale', 'eye': ('ink', 0), 'moss': 'leaf'},
    {'name': 'Wildmark', 'body': 'bark', 'first': 2, 'belly': 'cloth_brown', 'muzzle': 'wood_light', 'dark': 'bark_dark', 'claw': 'bark_pale', 'eye': ('ink', 0), 'moss': 'leaf_dark', 'stripes': 'bark_dark'},
    {'name': 'Pale', 'body': 'salt', 'first': 1, 'belly': 'petal_white', 'muzzle': 'cloth_white', 'dark': 'stone', 'claw': 'stone', 'eye': ('petal_red', 1), 'moss': 'leaf_teal'},
    {'name': 'Storm', 'body': 'cloth_navy', 'belly': 'adamant', 'muzzle': 'adamant', 'dark': 'coal', 'claw': 'petal_yellow', 'eye': ('petal_yellow', 3), 'fins': 'petal_yellow'},
    {'name': 'Gilded', 'body': 'gold', 'belly': 'petal_yellow', 'muzzle': 'petal_yellow', 'dark': 'brass', 'claw': 'salt', 'eye': ('ink', 0), 'moss': 'leaf'},
]
SPECIES = {'pasture_ram': (RAM, RAM_FORMS, ram_frames), 'elder_bear': (BEAR, BEAR_FORMS, bear_frames)}


def rows(sid, k=1.0):
    P_, forms, fn = SPECIES[sid]; return [fn(f, P_, k) for f in forms]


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
