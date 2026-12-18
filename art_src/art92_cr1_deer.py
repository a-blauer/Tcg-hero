# 0.92.0 (cr1): the Greenlands' deer: the Clover Stag (Greenmeadow, 48 px frames) and the Maple Stag (Emberleaf Vale, 64 px frames,
# also a mount: its back stays where the saddle expects it, MOUNTS seat 17 / cut 23).
# A level body carried high on four long thin legs with small dark hooves; the hind leg shows its hock bent back halfway down; a long
# neck rising forward from the shoulders; a small head with a tapering muzzle and a dark nose; two ears held out BELOW the antlers;
# two antlers, one from above each eye: a main beam that climbs up and back and curves forward at the top, a brow tine forward low
# down and a second tine higher. A short tail, white beneath, over a pale rump; pale belly and throat. The Clover Stag is dappled with
# pale spots along the back; the Maple Stag is darker, with a shaggy ruff down the front of its neck and red antlers with a maple leaf
# rooted at the tip of two tines on each side. Drawn in a 48 px design frame; the Maple Stag's numbers are scaled up by u.
from art92_cr1_rig import *

D = 48; G = 45


def antler(c, root, P, mat, far=False, flip=1, light=0.7, tilt=0.0):
    """One antler from `root` (above the eye): main beam up and back, curving forward at the top; brow tine and upper tines forward.
    tilt (radians, 0.92.0): the whole antler leans forward about its root, as when the head goes down to charge."""
    x, y = root; h = P['ant_h']; w = max(1, int(round(c.k * P.get('ant_w', 1))))
    beam = [(x, y), (x - 1.4 * flip, y - h * 0.36), (x - 2.2 * flip, y - h * 0.70), (x - 1.4 * flip, y - h)]      # up and back, the tip turning forward
    tines = [((x - 0.4 * flip, y - h * 0.16), (x + 2.0 * flip, y - h * 0.40)),                                  # the brow tine, forward and up
             ((x - 1.9 * flip, y - h * 0.56), (x + 0.2 * flip, y - h * 0.84))]                                  # a tine higher up
    if P.get('ant_more'): tines += [((x - 2.1 * flip, y - h * 0.76), (x - 3.6 * flip, y - h * 0.98))]
    if P.get('oak'):
        beam = [(x, y), (x - 1.2 * flip, y - h * 0.3), (x - 1.0 * flip, y - h * 0.62), (x + 0.6 * flip, y - h)]
        tines = [((x - 0.8 * flip, y - h * 0.18), (x + 3.0 * flip, y - h * 0.34)), ((x - 1.2 * flip, y - h * 0.36), (x - 4.4 * flip, y - h * 0.58)),
                 ((x - 1.1 * flip, y - h * 0.56), (x + 2.6 * flip, y - h * 0.74)), ((x - 0.8 * flip, y - h * 0.72), (x - 3.6 * flip, y - h * 0.94)),
                 ((x + 0.2 * flip, y - h * 0.86), (x + 2.8 * flip, y - h * 1.02))]
    if tilt:
        ca, sa = math.cos(tilt * flip), math.sin(tilt * flip)
        rot = lambda p: (x + (p[0] - x) * ca - (p[1] - y) * sa, y + (p[0] - x) * sa + (p[1] - y) * ca)
        beam = [rot(p) for p in beam]; tines = [(rot(a), rot(b)) for a, b in tines]
    ramp = PAL.ramp(mat); n = len(ramp)
    hi = ramp[min(n - 1, P.get('ant_hi', 2))]; lo = ramp[P.get('ant_lo', 1)]
    if far: hi, lo = lo, ramp[max(0, P.get('ant_lo', 1) - 1)]
    c.thin_line(beam, [hi, lo, lo], w=P.get('ant_w', 1))
    tips = [beam[-1]]
    for a, b in tines: c.thin_line([a, ((a[0] + b[0]) / 2.0, (a[1] + b[1]) / 2.0 - 0.4), b], lo); tips.append(b)
    if P.get('oak') and P.get('tip_glow'):                                     # the tips of the tines glow pale
        gl = PAL.ramp(P['tip_glow'])
        for t in tips: c.thin_line([t, t], gl[-1 if not far else -2])
    return tips


def side(f, P, k=1.0, body=(0, 0), head=(0, 0), legs=((1, -1), (-1, 1)), lift=(0, 0, 0, 0), crouch=0, squint=False, ears_back=False,
         stretch=0, rear=0, mouth=False, tail=0.0, tilt=0.0):
    """rear: lifts the front end (the antlers lowered to charge are a head offset; tilt leans them forward)."""
    c_args = dict(D=D, u=P['u'])
    bx, by = body[0], body[1] + crouch
    cx, cy = P['body'][0] + bx, P['body'][1] + by; rx, ry = P['body_r']
    chest = (cx + rx * 0.72 + stretch, cy + 0.4 - rear); haunch = (cx - rx * 0.78 - stretch * 0.4, cy - 0.3)
    lw = P['leg_w']; layers = []
    (nf, nb), (ff, fb) = legs
    def leg(c, bd, hf, front, x, dxf, up, far):
        top_ = (x, cy + ry * 0.5 - (rear if front else 0))
        foot = (x + dxf, G - up)
        if front:
            knee = (x + dxf * 0.45 + (0.5 if up else 0.1), top_[1] + (foot[1] - top_[1]) * 0.55 - (0.6 if up else 0))
            pts = [top_, knee, foot]; ws = [lw + 1.6, lw, lw - 0.2]
        else:
            stifle = (x + 1.4, top_[1] + 3.0); hock = (x - 1.6 + dxf * 0.35 - (0.6 if up else 0), top_[1] + (foot[1] - top_[1]) * 0.62 - (0.8 if up else 0))
            pts = [top_, stifle, hock, foot]; ws = [lw + 2.2, lw + 1.0, lw - 0.1, lw - 0.3]
        m = limb(c, pts, ws, bd, far=far)
        c.fill(m & c.rect(-10, foot[1] - P['hoof'] + 1, D + 10, D + 2), hf, 0.42 - (0.2 if far else 0))
        return m
    # 1. far legs
    lt = P.get('leg_tones', 3)                                                  # a 96 px boss: legs lit in two tones (three make 1 px bands)
    c0 = SC(P['S'], k, 2, **c_args); bd0 = c0.mat(f['body'], lt, f.get('first')); hf0 = c0.mat(f['hoof'], 2)
    leg(c0, bd0, hf0, True, chest[0] - 2.8, ff, lift[2], True); leg(c0, bd0, hf0, False, haunch[0] - 2.4, fb, lift[3], True)
    layers.append(flat(c0, P.get("min_patch", 3)))
    # 2. far antler (behind the head)
    hx, hy = P['head'][0] + bx + head[0] + stretch, P['head'][1] + by + head[1] - rear
    c1 = SC(P['S'], k, 3, **c_args)
    tips_far = antler(c1, (hx - 2.8, hy - 1.2), P, f['antler'], far=True, tilt=tilt)
    if f.get('leaves'):
        lv = c1.mat(f['leaves'], 2)
        t = tips_far[2]; c1.sphere(c1.ellipse(t[0] + 0.4, t[1] + 0.6, 1.8, 1.5), lv, t[0], t[1], 2.2, 2.2, amb=0.2, base=-0.12)
    layers.append(flat(c1, P.get("min_patch", 3)))
    # 3. body, near legs, neck, head
    c = SC(P['S'], k, 4, **c_args); bd = c.mat(f['body'], 3, f.get('first')); bl = c.mat(f['belly'], 2); hf = c.mat(f['hoof'], 2)
    dk = c.mat(f['dark'], 2)
    c.sphere(c.ellipse(cx, cy, rx + stretch * 0.5, ry), bd, cx - 2, cy - 2, rx + 2, ry + 2)
    c.sphere(c.ellipse(haunch[0], haunch[1], P['haunch_r'][0], P['haunch_r'][1]), bd, haunch[0] - 1.2, haunch[1] - 2, P['haunch_r'][0] + 1.2, P['haunch_r'][1] + 1.5)
    c.sphere(c.ellipse(chest[0], chest[1], P['chest_r'][0], P['chest_r'][1]), bd, chest[0] - 1.5, chest[1] - 2, P['chest_r'][0] + 1.4, P['chest_r'][1] + 1.4)
    c.sphere(c.ellipse(cx + 0.5, cy + ry - 1.0, rx * 0.72, 1.3) & (c.m == bd), bl, cx, cy + ry - 2, rx, 2.5, amb=0.45)               # pale belly
    c.sphere(c.ellipse(haunch[0] - P['haunch_r'][0] + 1.6, haunch[1] - 0.6, 1.7, 2.6) & (c.m == bd), bl, haunch[0] - 3, haunch[1] - 1.5, 2.5, 3, amb=0.5)   # pale rump
    if f.get('spots'):
        sp_ = c.mat(f['spots'], 1, f.get('spots_first', ramp_len(f['spots']) - 2))
        for (dx_, dy_) in P['spots']: c.fill(c.ellipse(cx + dx_, cy + dy_, 1.1, 0.8) & (c.m == bd), sp_, 0.6)
    if f.get('stripes'):
        st_ = c.mat(f['stripes'], 1, 1)
        for i in range(4):
            x0 = cx - rx * 0.6 + i * rx * 0.42; c.fill(c.poly([(x0, cy - ry), (x0 + 1.4, cy - ry), (x0 + 0.6, cy + 0.6), (x0 - 0.6, cy + 0.4)]) & (c.m == bd), st_, 0.5)
    if P.get('ribs'):                                                           # the hollow flank: three dark ribs, bowed back, over a green light
        gl_ = c.mat(f['glow'], 2, ramp_len(f['glow']) - 3)
        hol = c.ellipse(cx + 0.8, cy + 0.4, rx * 0.5, ry * 0.62)
        c.fill(hol, gl_, 0.9); c.fill(hol & c.rect(-10, -10, D + 10, cy - ry * 0.22), gl_, 0.2)       # lit inside, the top in the flank's shadow
        for i in range(3):
            xr = cx - rx * 0.22 + i * rx * 0.27; w_ = 0.55
            c.fill(c.poly([(xr - w_, cy - ry * 0.8), (xr + w_, cy - ry * 0.8), (xr + w_ - 0.5, cy), (xr + w_ + 0.1, cy + ry * 0.8), (xr - w_ + 0.1, cy + ry * 0.8), (xr - w_ - 0.5, cy)]) & hol, dk, 0.35)
    if f.get('moss') and P.get('mane'):                                       # strands of moss hang from the belly
        ms_ = c.mat(f['moss'], 2)
        for i, dx_ in enumerate((-4.0, -1.6, 1.0, 3.4)):
            x_ = cx + dx_; y_ = cy + ry - 0.6
            c.fill(c.poly([(x_ - 0.8, y_), (x_ + 0.8, y_), (x_ + 0.3, y_ + 2.0 + (i % 2)), (x_ - 0.3, y_ + 2.0 + (i % 2))]), ms_, 0.45)
    # the short tail over the rump
    tb = (haunch[0] - P['haunch_r'][0] + 0.6, haunch[1] - P['haunch_r'][1] + 1.2)
    c.sphere(c.ellipse(tb[0] - 0.6, tb[1] + 0.8 - tail, 1.1, 1.7), bd, tb[0], tb[1], 1.6, 2, amb=0.3)
    c.fill(c.ellipse(tb[0] - 0.4, tb[1] + 1.6 - tail, 0.7, 1.0), bl, 0.6)
    lg = bd if lt == 3 else c.mat(f['body'], lt, f.get('first'))
    leg(c, lg, hf, True, chest[0] + 0.4, nf, lift[0], False); leg(c, lg, hf, False, haunch[0] + 0.6, nb, lift[1], False)
    # the neck rises forward from the shoulders to the head
    nw = P['neck_w']
    neck = c.poly([(chest[0] - 2.6, cy - ry + 0.8), (hx - 1.6, hy - 0.4), (hx + 1.4, hy + 2.2), (chest[0] + P['chest_r'][0] - 0.4, chest[1] - 0.6)])
    c.sphere(neck, bd, hx - 2, hy, nw + 3, (cy - hy) + 2)
    c.fill(c.poly([(hx + 1.0, hy + 2.4), (chest[0] + P['chest_r'][0] - 0.8, chest[1] - 0.4), (chest[0] + P['chest_r'][0] - 2.0, chest[1] + 0.6), (hx - 0.2, hy + 3.0)]) & neck, bl, 0.62)   # pale throat
    if f.get('ruff'):
        rf = c.mat(f['ruff'], 2)
        for i in range(4):
            t_ = 0.2 + i * 0.2; x_ = hx + 0.8 + (chest[0] + P['chest_r'][0] - 1.0 - hx - 0.8) * t_; y_ = hy + 2.6 + (chest[1] - hy - 2.6) * t_
            c.face(c.poly([(x_ - 1.2, y_ - 1.0), (x_ + 1.4, y_ + 0.4), (x_ + 0.2, y_ + 2.6)]), rf, (0.2, 0.2, 1), amb=0.35)
    # the head: skull, tapering muzzle, dark nose
    sk = c.ellipse(hx, hy, P['skull'][0], P['skull'][1]); c.sphere(sk, bd, hx - 1, hy - 1, P['skull'][0] + 0.8, P['skull'][1] + 0.8)
    ml = P['muzzle']
    mz = c.poly([(hx + 1.0, hy - 1.6), (hx + ml, hy + 0.4), (hx + ml - 0.2, hy + 1.8), (hx + 0.4, hy + P['skull'][1] + (1.0 if mouth else 0))])
    c.face(mz, bd, (0.1, -0.6, 0.8), amb=0.4)
    c.fill(c.poly([(hx - 0.6, hy + 1.0), (hx + ml - 0.8, hy + 1.6), (hx + ml - 1.4, hy + 2.2), (hx, hy + P['skull'][1])]) & (mz | sk), bl, 0.55)
    c.put(hx + ml - 0.6, hy + 0.2, PAL.col('ink', 1)); c.put(hx + ml - 0.6, hy + 1.0, PAL.col('ink', 1))
    if squint: c.put(hx + 0.4, hy - 0.2, PAL.col('ink', 1)); c.put(hx + 1.2, hy - 0.2, PAL.col('ink', 1))
    else: c.put(hx + 0.8, hy - 0.8, PAL.col(*f['eye'])); c.put(hx + 0.8, hy + 0.2, PAL.col(*f['eye']))
    if f.get('moss') and P.get('mane'):                                       # a long mane of moss down the front of the neck
        ms_ = c.mat(f['moss'], 2)
        for i in range(5):
            t_ = 0.1 + i * 0.19; x_ = hx + 0.6 + (chest[0] + P['chest_r'][0] - 1.4 - hx - 0.6) * t_; y_ = hy + 2.0 + (chest[1] - hy - 2.0) * t_
            c.sphere(c.poly([(x_ - 1.2, y_ - 0.8), (x_ + 1.4, y_ + 0.2), (x_ + 0.4, y_ + 3.0 + (i % 2) * 0.8), (x_ - 0.6, y_ + 1.6)]), ms_, x_, y_, 2, 2, amb=0.35)
    # the near ear, out to the side and back, below the antlers
    if ears_back: em = c.poly([(hx - 1.2, hy - 1.4), (hx - 5.0, hy - 0.4), (hx - 1.0, hy + 0.4)])
    else: em = c.poly([(hx - 0.8, hy - 1.6), (hx - 4.6, hy - 3.0), (hx - 3.6, hy - 1.4), (hx - 0.8, hy + 0.2)])
    c.face(em, bd, (-0.3, -0.6, 0.7), amb=0.34)
    c.fill(em & c.ellipse(hx - 3.0, hy - 1.7, 1.2, 0.6), bl, 0.5)
    # the near antler
    tips = antler(c, (hx + 0.2, hy - 1.8), P, f['antler'], tilt=tilt)
    if f.get('leaves') and P.get('oak'):                      # clumps of green leaves where the tines leave the beam
        lv = c.mat(f['leaves'], 2)
        for t in tips[1:5:2]: c.sphere(c.ellipse(t[0] - 0.6, t[1] + 1.4, 1.5, 1.1), lv, t[0] - 1, t[1] + 1, 1.8, 1.4, amb=0.35)
    elif f.get('leaves'):                                     # a maple leaf rooted at the tip of two tines
        lv = c.mat(f['leaves'], 2)
        for t in (tips[1], tips[2]):
            c.sphere(c.poly([(t[0] - 0.4, t[1] - 0.6), (t[0] + 2.6, t[1] + 0.2), (t[0] + 2.0, t[1] + 2.8), (t[0] - 0.2, t[1] + 2.0)]), lv, t[0] + 0.5, t[1], 2.6, 2.6, amb=0.3)
    for dec in ('crystals', 'fins', 'spikes'):
        if f.get(dec):
            dm = c.mat(f[dec], 2)
            for (dx_, h_) in ((-5, 2.6), (-1.5, 3.4), (2.0, 2.8)):
                xx = cx + dx_; yy = cy - ry + 0.8
                pts = [(xx - 1.3, yy), (xx + (0.8 if dec == 'fins' else 0), yy - h_), (xx + (1.6 if dec == 'fins' else 1.3), yy)]
                c.face(c.poly(pts), dm, (-0.5, -0.7, 0.5), amb=0.4)
    if f.get('moss'):
        ms = c.mat(f['moss'], 2)
        for (dx_, w_) in ((-4, 2.0), (-0.5, 2.4), (3, 1.8)): c.sphere(c.ellipse(cx + dx_, cy - ry + 0.3, w_, 1.3), ms, cx + dx_ - 0.6, cy - ry - 0.6, w_ + 0.6, 1.8, amb=0.25)
    layers.append(flat(c, P.get("min_patch", 3)))
    return compose(layers, selective=P.get('selective', False))


def front(f, P, k=1.0, step=0, back_view=False):
    """Toward you (or, back_view, going away): the head on its neck in the middle, ears out to the sides under two spreading antlers;
    the chest (or rump) and four long legs, the hind pair outside and behind (the front pair, going away)."""
    c = SC(P['S'], k, 5 if back_view else 4, D=D, u=P['u']); bd = c.mat(f['body'], 3, f.get('first')); bl = c.mat(f['belly'], 2); hf = c.mat(f['hoof'], 2)
    dk = c.mat(f['dark'], 2)
    mid = 24; W2 = P['fw']; lw = P.get('fleg', P['leg_w']); hy = P['fhead_y']; top = P['fbody_y']
    lg = c.mat(f['body'], P.get('leg_tones', 3), f.get('first'))
    def legs_(xs, y0, far, lifted):
        for kk, lx in enumerate(xs):
            up = 1 if kk == lifted else 0
            m = limb(c, [(lx, y0), (lx, (y0 + G) / 2.0), (lx, G - up)], [lw + 0.8, lw, lw - 0.2], lg, far=far)
            c.fill(m & c.rect(-10, G - P['hoof'] + 1 - up, D + 10, D + 2), hf, 0.42 - (0.2 if far else 0))
    legs_((mid - W2 + 0.4, mid + W2 - 0.4), top + 4.4, True, (step + 1) % 2)          # the far pair, outside
    c.sphere(c.ellipse(mid, top + 2.4, W2 - 0.2, P['fbody_r']), bd, mid - 1.5, top, W2 + 1.5, P['fbody_r'] + 1.5)
    if back_view:
        c.sphere(c.ellipse(mid, top + 2.0, W2 - 2.0, P['fbody_r'] - 1.4), bl, mid, top + 1, W2, 3, amb=0.55)        # the pale rump patch
        c.sphere(c.ellipse(mid, top - 0.6, 1.1, 1.6), bd, mid - 0.4, top - 1, 1.6, 2, amb=0.3)                     # the tail
    else:
        c.sphere(c.ellipse(mid, top + 2.8, W2 - 2.4, P['fbody_r'] - 1.0), bl, mid, top + 2, W2, 3, amb=0.5)
    legs_((mid - W2 + 2.4, mid + W2 - 2.4), top + 3.4, False, step % 2)
    # the neck and head
    nk = c.poly([(mid - 2.6, top - 0.6), (mid - 1.8, hy + 1.0), (mid + 1.8, hy + 1.0), (mid + 2.6, top - 0.6)])
    c.sphere(nk, bd, mid - 1, hy + 2, 3, (top - hy))
    if f.get('ruff') and not back_view:
        rf = c.mat(f['ruff'], 2); c.face(c.poly([(mid - 2.2, hy + 3.4), (mid + 2.2, hy + 3.4), (mid + 1.0, top + 0.6), (mid - 1.0, top + 0.6)]), rf, (0, 0.2, 1), amb=0.4)
    if f.get('moss') and P.get('mane') and not back_view:                 # the moss mane down the front of the neck, ragged at the chest
        ms_ = c.mat(f['moss'], 2)
        c.sphere(c.poly([(mid - 1.6, hy + 3.0), (mid + 1.6, hy + 3.0), (mid + 1.8, top + 0.6), (mid + 0.6, top + 2.2), (mid - 0.4, top + 1.0), (mid - 1.6, top + 2.0)]), ms_, mid - 1, hy + 5, 3, 6, amb=0.35)
    elif f.get('moss') and P.get('mane'):                                 # going away: moss over the withers and down the rump
        ms_ = c.mat(f['moss'], 2)
        c.sphere(c.ellipse(mid, top - 0.6, W2 - 1.6, 1.4) | c.poly([(mid - 1.4, top), (mid + 1.4, top), (mid + 0.8, top + 2.8), (mid - 0.8, top + 2.8)]), ms_, mid - 2, top - 2, W2, 3, amb=0.35)
    for sgn in (-1, 1):                                                   # ears, out to the sides under the antlers
        em = c.poly([(mid + sgn * 1.6, hy - 1.6), (mid + sgn * 5.6, hy - 2.8), (mid + sgn * 5.0, hy - 1.0), (mid + sgn * 1.8, hy - 0.2)])
        c.face(em, bd, (-0.3 * sgn, -0.6, 0.7), amb=0.34)
        if not back_view: c.fill(em & c.ellipse(mid + sgn * 4.0, hy - 1.8, 1.2, 0.6), bl, 0.5)
    if back_view:
        c.sphere(c.ellipse(mid, hy - 0.4, P['skull'][0] - 0.2, P['skull'][1]), bd, mid - 1, hy - 1.5, 3, 3)
    else:
        face_ = c.ellipse(mid, hy - 0.6, P['skull'][0] - 0.2, P['skull'][1]) | c.poly([(mid - 1.8, hy), (mid + 1.8, hy), (mid + 1.0, hy + P['muzzle'] * 0.75), (mid - 1.0, hy + P['muzzle'] * 0.75)])
        c.sphere(face_, bd, mid - 1, hy - 1.5, 3, 4)
        c.fill(c.poly([(mid - 1.2, hy + 1.4), (mid + 1.2, hy + 1.4), (mid + 0.8, hy + P['muzzle'] * 0.75 - 0.2), (mid - 0.8, hy + P['muzzle'] * 0.75 - 0.2)]) & face_, bl, 0.55)
        c.put(mid - 1, hy + P['muzzle'] * 0.75 - 0.6, PAL.col('ink', 1)); c.put(mid, hy + P['muzzle'] * 0.75 - 0.6, PAL.col('ink', 1))
        for sgn in (-1, 1): c.put(mid + sgn * 1.6 - (1 if sgn < 0 else 0), hy - 0.8, PAL.col(*f['eye']))
    for sgn in (-1, 1):                                                   # antlers spread up and out from above the eyes
        root = (mid + sgn * 1.0 - (0.5 if sgn < 0 else 0), hy - P['skull'][1] + 0.6)
        h = P['ant_h']; ramp = PAL.ramp(f['antler']); n = len(ramp); hi = ramp[min(n - 1, P.get('ant_hi', 2))]; lo = ramp[P.get('ant_lo', 1)]
        beam = [root, (root[0] + sgn * 1.6, root[1] - h * 0.35), (root[0] + sgn * 3.4, root[1] - h * 0.66), (root[0] + sgn * 3.6, root[1] - h)]
        c.thin_line(beam, [hi, lo, lo] if sgn < 0 else lo, w=P.get('ant_w', 1))          # lit only near the root: a thin part's edge stays dark
        tines = [((root[0] + sgn * 0.8, root[1] - h * 0.2), (root[0] + sgn * 0.2, root[1] - h * 0.42)), ((root[0] + sgn * 2.6, root[1] - h * 0.55), (root[0] + sgn * 1.6, root[1] - h * 0.86))]
        if P.get('oak'): tines += [((root[0] + sgn * 1.4, root[1] - h * 0.32), (root[0] + sgn * 4.4, root[1] - h * 0.48)), ((root[0] + sgn * 3.2, root[1] - h * 0.72), (root[0] + sgn * 5.6, root[1] - h * 0.9))]
        for a, b in tines: c.thin_line([a, b], lo)
        if P.get('oak') and P.get('tip_glow'):
            for a, b in tines + [(beam[-2], beam[-1])]: c.thin_line([b, b], PAL.ramp(P['tip_glow'])[-1])
        if f.get('leaves') and P.get('oak'):
            lv = c.mat(f['leaves'], 2)
            for a, b in tines[:2]: c.sphere(c.ellipse(a[0], a[1] + 0.6, 1.3, 1.0), lv, a[0] - 0.5, a[1], 1.6, 1.4, amb=0.35)
        elif f.get('leaves'):
            lv = c.mat(f['leaves'], 2)
            for a, b in tines: c.sphere(c.ellipse(b[0], b[1] - 0.2, 1.4, 1.2), lv, b[0] - 0.5, b[1] - 0.8, 1.8, 1.8, amb=0.3)
    for dec in ('crystals', 'fins', 'spikes'):
        if f.get(dec):
            dm = c.mat(f[dec], 2)
            for dx_ in (-W2 + 1.2, W2 - 1.2): c.face(c.poly([(mid + dx_ - 1.1, top - 0.4), (mid + dx_, top - 3.2), (mid + dx_ + 1.2, top - 0.4)]), dm, (-0.5, -0.7, 0.5), amb=0.4)
    return finish(c, min_patch=P.get("min_patch", 3))


def frames(f, P, k=1.0):
    S_ = lambda **kw: side(f, P, k, **kw)
    return [
        S_(legs=((1, -1), (-1, 1))),
        S_(head=(0, 1), legs=((1, -1), (-1, 1)), tail=0.6),
        S_(legs=((4, -3), (-3, 3))),
        S_(body=(0, -1), legs=((0, 1), (1, -1)), lift=(0, 2, 2, 0), tail=0.4),
        S_(legs=((-3, 3), (4, -3))),
        S_(body=(0, -1), legs=((1, -1), (0, 1)), lift=(2, 0, 0, 2), tail=0.4),
        S_(body=(-2, 0), head=(-1, 3), legs=((3, 1), (2, 1)), crouch=1, ears_back=True),                     # 6 wind-up: antlers lowered
        S_(body=(2, 0), head=(3, 4), legs=((5, -4), (4, -3)), lift=(1, 0, 0, 0), stretch=1, mouth=True),       # 7 strike: the charge, antlers first
        S_(body=(-2, 0), head=(-2, -1), legs=((-1, 2), (1, 1)), squint=True, ears_back=True, tail=0.8),       # 8 hurt
        S_(body=(-3, 0), head=(-2, 4), legs=((4, 2), (3, 2)), crouch=2, ears_back=True),                     # 9 deep wind-up: head down, hind legs set
        S_(body=(1, 0), head=(1, 2), legs=((2, -2), (2, -2)), stretch=1),                                    # 10 follow-through
        front(f, P, k, 0), front(f, P, k, 1), front(f, P, k, 0, True), front(f, P, k, 1, True),
    ]


CLOVER = dict(S=48, u=1.0, fleg=2.0, body=(21.0, 28.4), body_r=(7.8, 4.2), chest_r=(3.9, 4.6), haunch_r=(3.9, 4.4), leg_w=2.0, hoof=2,
              head=(32.6, 16.6), skull=(2.6, 2.2), muzzle=5.0, neck_w=2.4, ant_h=10.0, ant_w=1, fw=4.6, fhead_y=17.0, fbody_y=28.0, fbody_r=4.6,
              spots=((-5, -2.2), (-1.5, -2.8), (2.5, -2.4), (-3.4, 0.0), (0.8, -0.2)))
MAPLE = dict(S=64, u=1.3, fleg=1.6, ant_hi=3, body=(21.0, 30.2), body_r=(8.2, 4.6), chest_r=(4.2, 5.0), haunch_r=(4.2, 4.6), leg_w=1.8, hoof=2,
             head=(32.8, 18.8), skull=(2.7, 2.3), muzzle=5.2, neck_w=2.8, ant_h=11.0, ant_w=1, ant_more=True, fw=5.0, fhead_y=19.5, fbody_y=30.0, fbody_r=4.8)

CLOVER_FORMS = [
    {'name': 'common', 'body': 'wood', 'belly': 'wood_light', 'hoof': 'bark_dark', 'dark': 'bark', 'antler': 'bark_pale', 'antler_first': 3, 'eye': ('ink', 0), 'spots': 'fur_cream'},
    {'name': 'Wildmark', 'body': 'fur_fox', 'first': 1, 'belly': 'fur_cream', 'hoof': 'bark_dark', 'dark': 'bark', 'antler': 'bark_pale', 'antler_first': 3, 'eye': ('ink', 0), 'spots': 'fur_cream', 'stripes': 'bark'},
    {'name': 'Pale', 'body': 'salt', 'first': 1, 'belly': 'petal_white', 'hoof': 'stone', 'dark': 'stone', 'antler': 'marble', 'antler_first': 2, 'eye': ('petal_red', 1), 'spots': 'petal_white'},
    {'name': 'Storm', 'body': 'cloth_navy', 'belly': 'adamant', 'hoof': 'coal', 'dark': 'coal', 'antler': 'petal_yellow', 'antler_first': 2, 'eye': ('petal_yellow', 3), 'fins': 'petal_yellow'},      # no dapples: on navy they broke into specks
    {'name': 'Gilded', 'body': 'gold', 'belly': 'petal_yellow', 'hoof': 'brass', 'dark': 'brass', 'antler': 'salt', 'antler_first': 2, 'eye': ('ink', 0), 'spots': 'petal_yellow'},
]
MAPLE_FORMS = [
    {'name': 'common', 'body': 'hair_brown', 'first': 1, 'belly': 'wood_light', 'hoof': 'bark_dark', 'dark': 'bark', 'antler': 'leaf_red', 'antler_first': 1, 'eye': ('ink', 0), 'ruff': 'bark', 'leaves': 'leaf_autumn'},
    {'name': 'Wildmark', 'body': 'hair_auburn', 'first': 1, 'belly': 'fur_cream', 'hoof': 'bark_dark', 'dark': 'bark', 'antler': 'leaf_red', 'antler_first': 1, 'eye': ('ink', 0), 'ruff': 'bark_dark', 'leaves': 'leaf_gold', 'stripes': 'bark_dark'},   # an auburn coat with dark stripes (the hue turned, a pattern added)
    {'name': 'Pale', 'body': 'salt', 'first': 1, 'belly': 'petal_white', 'hoof': 'stone', 'dark': 'stone', 'antler': 'berry', 'antler_first': 2, 'eye': ('petal_red', 1), 'ruff': 'cloth_white', 'leaves': 'leaf_blossom'},
    {'name': 'Ember', 'body': 'rust', 'first': 1, 'belly': 'cloth_orange', 'hoof': 'bark_dark', 'dark': 'ember', 'antler': 'fire', 'antler_first': 2, 'eye': ('petal_yellow', 3), 'ruff': 'leaf_red', 'leaves': 'fire', 'spikes': 'fire'},
    {'name': 'Gilded', 'body': 'gold', 'belly': 'petal_yellow', 'hoof': 'brass', 'dark': 'brass', 'antler': 'salt', 'antler_first': 2, 'eye': ('ink', 0), 'ruff': 'brass', 'leaves': 'petal_white'},
]
SPECIES = {'clover_stag': (CLOVER, CLOVER_FORMS), 'maple_stag': (MAPLE, MAPLE_FORMS)}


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
