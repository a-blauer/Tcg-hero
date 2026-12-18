# 0.92.0 (cr1): the Greenlands' dogs: the Moss Wolf (Thornwood) and the Bramble Fox (Emberleaf Vale), 48 px frames.
# MOSS WOLF: bigger and deeper in the chest than a fox, on longer, stronger legs; a broad head with a blunter muzzle, a black nose, pale
# cheeks and throat; two upright ears, rounder at the tip than a fox's; a thick ruff; a bushy tail that HANGS behind the hocks; a darker
# saddle along the spine with tufts of green moss down the back. BRAMBLE FOX: slender, rust red, dark stockings, a long bushy tail held
# out behind with a white tip, white chin, throat and chest, green burrs stuck in the fur along the back and tail.
# Frames as Creature reads them: 0-1 idle, 2-5 walk, 6 wind-up, 7 strike (a pounce: both attack with a leap), 8 hurt, 9 deep wind-up,
# 10 follow-through, 11-12 walking toward you, 13-14 walking away. Side frames face right.
from art92_cr1_rig import *

S = 48; G = 45                                   # frame size, feet row


def side(f, P, k=1.0, body=(0, 0), head=(0, 0), legs=((2, -2), (-2, 2)), lift=(0, 0, 0, 0), tail=0.0, mouth=False, crouch=0,
         ears_back=False, squint=False, stretch=0, pounce=False):
    """legs: ((near front dx, near back dx), (far front dx, far back dx)); lift: how far each foot is off the ground (nf, nb, ff, fb).
    Three layers: the far legs, the tail, then the body with its near legs and head; an inner line where a nearer one overlaps."""
    bx, by = body[0], body[1] + crouch
    L = P['len']; top = P['back']; D = P['depth']
    cx = P['cx'] + bx; cy = top + D / 2.0 + by
    sh = (cx + L * 0.30 + stretch, cy); hp = (cx - L * 0.32 - stretch, cy)
    (nf, nb), (ff, fb) = legs; lf = lift; lw = P['leg_w']
    layers = []
    def leg(c, bd, sk, hip, dxf, up, front, far):
        foot = (hip[0] + dxf, G - up); mx = (hip[0] + foot[0]) / 2.0
        if front: knee = (mx + (0.6 if up else 0.2), (hip[1] + foot[1]) / 2.0 + 1)
        else: knee = (mx - 1.6 - (0.8 if up else 0), (hip[1] + foot[1]) / 2.0 + 0.5)     # the hock bends back
        m = limb(c, [(hip[0], hip[1] + 1), knee, foot], [lw + 1.2, lw, lw - 0.4], bd, far=far)
        if f.get('socks'): c.fill(m & c.rect(0, foot[1] - P['sock'] + 1, S, S), sk, 0.42 - (0.18 if far else 0))
        c.fill(c.ellipse(foot[0] + 1.0, foot[1] + 0.3, lw / 2.0 + 0.7, 0.9), sk if f.get('socks') else bd, 0.38 - (0.18 if far else 0))
        return m
    # 1. far legs, a step darker
    c0 = SC(S, k, 2); bd0 = c0.mat(f['body'], 3, f.get('first')); sk0 = c0.mat(f.get('socks', f['body']), 2)
    leg(c0, bd0, sk0, (sh[0] - 1.5, sh[1] + 1), ff, lf[2], True, True); leg(c0, bd0, sk0, (hp[0] - 1.5, hp[1] + 1), fb, lf[3], False, True)
    layers.append(flat(c0))
    # 2. the tail
    c1 = SC(S, k, 3); bd1 = c1.mat(f['body'], 3, f.get('first')); tp1 = c1.mat(f['tip'], 2, ramp_len(f['tip']) - 3)
    a = tail; tb = (hp[0] - 2.0, top + 2 + by)
    if P['tail'] == 'hang':                                   # a wolf's tail hangs behind the hocks
        tpts = bez(tb, (tb[0] - 5, tb[1] + 1 - 3 * a), (tb[0] - 7 - 3 * a, tb[1] + 10 - 6 * a), 9)
        tm = tube(c1, tpts, 2.2, 3.3, bd1)
        c1.sphere(c1.ellipse(tpts[-1][0], tpts[-1][1] + 0.5, 2.6, 2.8) & tm, tp1, tpts[-1][0], tpts[-1][1], 3.2, 3.2, amb=0.32)
    else:                                                     # a fox's brush is carried out behind
        tpts = bez(tb, (tb[0] - 5.5, tb[1] - 1 - 3 * math.sin(a)), (tb[0] - 9.5, tb[1] - 3 - 5 * math.sin(a) + 2 * (1 - math.cos(a))), 9)
        tm = tube(c1, tpts, 2.2, 3.4, bd1)
        c1.sphere(c1.ellipse(tpts[-1][0] - 0.6, tpts[-1][1] - 0.2, 3.0, 3.2) & tm, tp1, tpts[-1][0], tpts[-1][1], 3.6, 3.6, amb=0.35)
    if f.get('burrs'):
        br = c1.mat(f['burrs'], 2)
        for t in (0.5, 0.82):
            q = tpts[int(t * (len(tpts) - 1))]; c1.sphere(c1.ellipse(q[0], q[1] - 2.0, 1.2, 1.1), br, q[0] - 0.5, q[1] - 2.6, 1.8, 1.8, amb=0.35)
    layers.append(flat(c1))
    # 3. the body, near legs, neck and head
    c = SC(S, k, 4); bd = c.mat(f['body'], 3, f.get('first')); bl = c.mat(f['belly'], 2, f.get('belly_first', ramp_len(f['belly']) - 3))
    dk = c.mat(f['dark'], 2); sk = c.mat(f.get('socks', f['body']), 2)
    c.sphere(c.ellipse(cx, cy, L / 2.0 + stretch * 0.6, D / 2.0 - crouch * 0.2), bd, cx - 2, cy - 2, L / 2.0 + 2, D / 2.0 + 2)
    c.sphere(c.ellipse(hp[0] + 1, cy - 0.5, P['haunch'], D / 2.0 + 0.3), bd, hp[0] - 1, cy - 2.5, P['haunch'] + 1.5, D / 2.0 + 1.5)
    chest = (sh[0] + 1.5, cy + P['chest_dy']); c.sphere(c.ellipse(chest[0], chest[1], P['chest'][0], P['chest'][1]), bd, chest[0] - 1.5, chest[1] - 2, P['chest'][0] + 1.5, P['chest'][1] + 1.5)
    bely = cy + D / 2.0 - 1.4 - crouch * 0.2
    c.sphere(c.ellipse(cx + L * 0.18, bely, L * 0.26, 1.5) & (c.m == bd), bl, cx, bely - 1, L / 2.0, 3, amb=0.45)
    c.sphere(c.ellipse(chest[0] + 1.2, chest[1] + 0.8, P['chest'][0] - 1.4, P['chest'][1] - 0.6) & (c.m == bd), bl, chest[0], chest[1] - 1, 4, 4, amb=0.5)
    if f.get('saddle'):
        sd = c.mat(f['saddle'], 2); sm = c.ellipse(cx - 0.5, top + 1.6 + by, L / 2.0 - 1.5, 2.2) & (c.m == bd); c.sphere(sm, sd, cx - 2, top + by, L / 2.0, 3)
    if f.get('stripes'):
        sd = c.mat(f['stripes'], 1)
        for i in range(4):
            x0 = cx - L * 0.32 + i * L * 0.2; c.fill(c.poly([(x0, top + by), (x0 + 1.6, top + by), (x0 + 0.8, top + 4.5 + by), (x0 - 0.6, top + 4.2 + by)]) & (c.m == bd), sd, 0.45)
    leg(c, bd, sk, sh, nf, lf[0], True, False); leg(c, bd, sk, hp, nb, lf[1], False, False)
    hd = (cx + P['head'][0] + head[0] + stretch, top + P['head'][1] + head[1] + by)
    neck = c.poly([(sh[0] - 3, top + 1 + by), (hd[0] - 2.5, hd[1] - 2.5), (hd[0] + 1.5, hd[1] + 2.8), (sh[0] + 3.5, cy + 1.5)])
    c.sphere(neck, bd, sh[0], top + by, 5, 5)
    if P.get('ruff'): c.sphere(c.ellipse(hd[0] - 2.2, hd[1] + 3.0, 3.2, 3.6), bd, hd[0] - 3, hd[1] + 1.5, 4, 4)
    sx, sy = hd
    skull = c.ellipse(sx, sy, P['skull'][0], P['skull'][1]); c.sphere(skull, bd, sx - 1, sy - 1.2, P['skull'][0] + 0.8, P['skull'][1] + 0.8)
    mL, mH = P['muzzle']
    snout = c.poly([(sx + 1.5, sy - 1.6), (sx + 1.5 + mL, sy + 0.2), (sx + 1.5 + mL - 0.4, sy + 1.6), (sx + 1.5, sy + mH)])
    c.face(snout, bd, (0.1, -0.6, 0.8), amb=0.35)
    if not mouth: jaw = c.poly([(sx - 1.5, sy + 1.0), (sx + mL + 0.8, sy + 1.5), (sx + mL - 0.6, sy + 3.0), (sx, sy + 3.4)])
    else: jaw = c.poly([(sx - 1.5, sy + 1.4), (sx + mL, sy + 3.8), (sx + mL - 1.2, sy + 5.0), (sx - 0.5, sy + 3.8)])
    c.face(jaw, bl, (0, 0.4, 1.0), amb=0.45)
    c.sphere(c.ellipse(sx - 0.6, sy + 1.4, 2.2, 1.5) & skull, bl, sx - 1, sy + 0.5, 3, 2, amb=0.45)
    if mouth:
        mo = c.mat('berry', 1, 1); c.fill(c.poly([(sx + 0.6, sy + 1.2), (sx + mL + 1.2, sy + 1.6), (sx + mL - 0.2, sy + 3.4), (sx + 0.4, sy + 2.4)]), mo, 0.3)
        c.put(sx + mL - 0.2, sy + 2, PAL.col('salt', 3)); c.put(sx + 2.0, sy + 2, PAL.col('salt', 3))
    ew = P['ear_w']; eh = P['ear_h']
    for kk, (ex, lean) in enumerate(((-2.2, -1.4), (0.6, 0.0))):
        ebx = sx + ex - (2.2 if ears_back else 0); topp = (ebx + lean - (3.2 if ears_back else 0), sy - P['skull'][1] - eh + (3.0 if ears_back else 0))
        wb = ew + (0.6 if ears_back else 0)
        em = c.poly([(ebx - wb, sy - P['skull'][1] + 1.6), topp, (ebx + wb, sy - P['skull'][1] + 1.6)])
        c.face(em, bd, (-0.4, -0.6, 0.6), amb=0.3 - 0.14 * (kk == 0))
        if not ears_back and P.get('ear_tip'): c.fill(em & c.ellipse(topp[0], topp[1] + 0.9, 1.6, 2.0), dk, 0.4)
        if not ears_back and kk == 1 and P.get('ear_in'): c.fill(em & c.ellipse(ebx + 0.2, topp[1] + 2.8, 0.9, 1.8), bl, 0.45)
    nose = (sx + 1.5 + mL - 0.6, sy - 0.2); c.put(nose[0], nose[1], PAL.col('ink', 1)); c.put(nose[0], nose[1] + 1, PAL.col('ink', 1))
    ex_, ey_ = sx + 1.4, sy - 1.6
    if squint: c.put(ex_ - 1, ey_ + 1, PAL.col('ink', 1)); c.put(ex_, ey_ + 1, PAL.col('ink', 1)); c.put(ex_ + 1, ey_ + 1, PAL.col('ink', 1))
    else:
        c.put(ex_, ey_, PAL.col(*f['eye'])); c.put(ex_, ey_ + 1, PAL.col(*f['eye']))
        if P.get('brow'): c.put(ex_ - 1, ey_ - 1, PAL.col('ink', 1)); c.put(ex_, ey_ - 1, PAL.col('ink', 1))
    if f.get('moss'):
        ms = c.mat(f['moss'], 2)
        for (mx_, mw, mh) in P['moss']:
            mm = c.ellipse(cx + mx_, top + by - 0.2, mw, mh); c.sphere(mm, ms, cx + mx_ - 0.8, top + by - 1.2, mw + 0.6, mh + 0.6, amb=0.25)
    if f.get('burrs'):
        br = c.mat(f['burrs'], 2)
        for (bx_, byy) in P['burrs']:
            c.sphere(c.ellipse(cx + bx_, top + by + byy, 1.3, 1.1), br, cx + bx_ - 0.5, top + by + byy - 0.6, 1.8, 1.8, amb=0.35)
    if f.get('crystals'):
        cr = c.mat(f['crystals'], 2)
        for (cx_, h_) in ((-5, 3), (-1, 4.5), (3, 3.5)):
            c.face(c.poly([(cx + cx_ - 1.3, top + by + 1), (cx + cx_ + 0.2, top + by + 1 - h_), (cx + cx_ + 1.6, top + by + 1)]), cr, (-0.5, -0.7, 0.5), amb=0.4)
    if f.get('fins'):
        fn = c.mat(f['fins'], 2)
        for (cx_, h_) in ((-5, 3), (-0.5, 4), (4, 3)):
            c.face(c.poly([(cx + cx_ - 2.2, top + by + 1), (cx + cx_ + 1.4, top + by + 1 - h_), (cx + cx_ + 1.8, top + by + 1)]), fn, (-0.4, -0.7, 0.5), amb=0.45)
    if f.get('spikes'):
        sp = c.mat(f['spikes'], 2)
        for (cx_, h_) in ((-6, 2.5), (-2.5, 3.5), (1, 3.5), (4.5, 2.5)):
            c.face(c.poly([(cx + cx_ - 1.2, top + by + 1), (cx + cx_ - 0.2, top + by + 1 - h_), (cx + cx_ + 1.3, top + by + 1)]), sp, (-0.5, -0.7, 0.5), amb=0.4)
    if f.get('horns'):
        hm = c.mat(f['horns'], 2)
        c.face(c.poly([(sx - 1.2, sy - P['skull'][1] + 1.0), (sx - 2.6, sy - P['skull'][1] - 2.4), (sx + 0.4, sy - P['skull'][1] + 0.6)]), hm, (-0.5, -0.5, 0.7), amb=0.5)
    layers.append(flat(c))
    return compose(layers)


def front(f, P, k=1.0, step=0):
    """Walking toward you: the head with its pale muzzle and throat, the chest, two front legs (one lifted), the hind legs a step back,
    outside them and darker, the tail swung out to one side."""
    c = SC(S, k, 4); bd = c.material(f['body']); bl = c.material(f['belly']); dk = c.material(f['dark']); tp_ = c.material(f['tip'])
    sk = c.material(f.get('socks', f['body']))
    W2 = P['fw']; mid = 24; lw = P['leg_w']; hy = P['fhead_y']; hr = P['fhead']
    if P['tail'] == 'hang': tpts = bez((mid + 4, 37), (mid + 8.5, 38), (mid + 10, 43 - step), 7)
    else: tpts = bez((mid + 4, 37), (mid + 10, 37 - step), (mid + 12, 30 - step), 8)
    tm = tube(c, tpts, 2.4, 3.1, bd); c.sphere(c.ellipse(tpts[-1][0], tpts[-1][1], 2.6, 2.8) & tm, tp_, tpts[-1][0], tpts[-1][1], 3.2, 3.2, amb=0.35)
    for kk, lx in enumerate((mid - W2 + 0.5, mid + W2 - 0.5)):               # hind legs, behind and outside the front ones
        up = 1 if kk != step % 2 else 0
        m = limb(c, [(lx, 37), (lx, 41.5), (lx, G - up)], [lw + 0.6, lw, lw - 0.2], bd, far=True)
        if f.get('socks'): c.fill(m & c.rect(0, G - P['sock'] - up, S, S), sk, 0.24)
    c.sphere(c.ellipse(mid, 35, W2 + 0.4, 6.2), bd, mid - 2, 32, W2 + 2, 7)                        # shoulders and chest
    c.sphere(c.ellipse(mid, 35.5, W2 - 2.6, 5.0), bl, mid - 1, 33, W2, 6, amb=0.5)
    for kk, lx in enumerate((mid - W2 + 3.2, mid + W2 - 3.2)):
        up = 1 if kk == step % 2 else 0
        m = limb(c, [(lx, 37), (lx, 41.5), (lx, G - up)], [lw + 0.8, lw + 0.2, lw], bd)
        if f.get('socks'): c.fill(m & c.rect(0, G - P['sock'] - up, S, S), sk, 0.42)
        c.fill(c.ellipse(lx, G - up + 0.3, lw / 2.0 + 0.6, 0.9), sk if f.get('socks') else bd, 0.38)
    if P.get('ruff'): c.sphere(c.ellipse(mid, 31.5, W2 - 0.5, 3.4), bd, mid - 2, 30, W2 + 1, 4)
    if f.get('moss'):                                                         # tufts on the shoulders, either side of the head
        ms = c.material(f['moss'])
        for mx_ in (mid - W2 + 1.5, mid + W2 - 1.5): c.sphere(c.ellipse(mx_, 30.6, 1.9, 1.5), ms, mx_ - 0.8, 29.8, 2.4, 2.0, amb=0.25)
    if f.get('crystals'):
        cr = c.material(f['crystals'])
        for (cx_, h_) in ((mid - W2 + 1, 3), (mid + W2 - 1, 3)): c.face(c.poly([(cx_ - 1, 31), (cx_, 31 - h_), (cx_ + 1.5, 31)]), cr, (-0.5, -0.7, 0.5), amb=0.4)
    if f.get('fins'):
        fn = c.material(f['fins'])
        for (cx_, h_) in ((mid - W2 + 1, 3), (mid + W2 - 1, 3)): c.face(c.poly([(cx_ - 1.4, 31), (cx_ + 0.6, 31 - h_), (cx_ + 1.4, 31)]), fn, (-0.4, -0.7, 0.5), amb=0.45)
    if f.get('spikes'):
        sp = c.material(f['spikes'])
        for (cx_, h_) in ((mid - W2 + 1, 2.5), (mid + W2 - 1, 2.5)): c.face(c.poly([(cx_ - 1, 31), (cx_, 31 - h_), (cx_ + 1.2, 31)]), sp, (-0.5, -0.7, 0.5), amb=0.4)
    # the head
    c.sphere(c.ellipse(mid, hy, hr[0], hr[1]), bd, mid - 1.5, hy - 1.5, hr[0] + 1, hr[1] + 1)
    c.sphere(c.ellipse(mid - hr[0] + 1.6, hy + 1.2, 1.6, 1.6) | c.ellipse(mid + hr[0] - 1.6, hy + 1.2, 1.6, 1.6), bl, mid, hy, 5, 4, amb=0.45)     # pale cheeks
    c.face(c.poly([(mid - 2.6, hy + 0.6), (mid + 2.6, hy + 0.6), (mid + 2.0, hy + 4.4), (mid - 2.0, hy + 4.4)]), bl, (0, 0.3, 1), amb=0.5)     # muzzle
    eh = P['ear_h']; ew = P['ear_w']
    for (ex0, ex1, tpx) in ((mid - hr[0] + 0.2, mid - 1.2, mid - hr[0] + 0.8), (mid + 1.2, mid + hr[0] - 0.2, mid + hr[0] - 0.8)):
        em = c.poly([(ex0, hy - hr[1] + 2.4), (tpx, hy - hr[1] - eh + 1), (ex1, hy - hr[1] + 1.0)]); c.face(em, bd, (-0.3, -0.6, 0.7), amb=0.3)
        if P.get('ear_tip'): c.fill(em & c.ellipse(tpx, hy - hr[1] - eh + 2.2, 1.5, 1.8), dk, 0.4)
        elif P.get('ear_in'): c.fill(em & c.ellipse((ex0 + ex1) / 2.0, hy - hr[1] + 0.2, 0.9, 1.6), bl, 0.45)
    c.put(mid - 1, hy + 1.6, PAL.col('ink', 1)); c.put(mid, hy + 1.6, PAL.col('ink', 1)); c.put(mid - 1, hy + 2.6, PAL.col('ink', 2)); c.put(mid, hy + 2.6, PAL.col('ink', 2))
    for ex in (mid - 3, mid + 2):
        c.put(ex, hy - 1.4, PAL.col(*f['eye'])); c.put(ex, hy - 0.4, PAL.col(*f['eye']))
    if f.get('horns'):
        hm = c.material(f['horns'])
        for hx_ in (mid - 2.4, mid + 2.4): c.face(c.poly([(hx_ - 1, hy - hr[1] + 1.5), (hx_ + (-0.6 if hx_ < mid else 0.6), hy - hr[1] - 2.2), (hx_ + 1, hy - hr[1] + 1.5)]), hm, (-0.5, -0.5, 0.7), amb=0.5)
    steps = {bd: tone(c, f['body'], 3, f.get('first')), bl: ([0.6], f.get('belly_first', ramp_len(f['belly']) - 3)), tp_: ([0.55], ramp_len(f['tip']) - 3)}
    return finish(c, steps)


def back(f, P, k=1.0, step=0):
    """Walking away: the rump and back, the tail, two hind legs (one lifted), the backs of the ears and the head above the shoulders."""
    c = SC(S, k, 5); bd = c.material(f['body']); dk = c.material(f['dark']); tp_ = c.material(f['tip']); sk = c.material(f.get('socks', f['body']))
    W2 = P['fw']; mid = 24; hy = P['fhead_y'] - 1; hr = P['fhead']
    # the head, seen from behind, above the shoulders
    c.sphere(c.ellipse(mid, hy, hr[0] - 0.3, hr[1] - 0.2), bd, mid - 1.5, hy - 1.5, hr[0] + 1, hr[1] + 1)
    eh = P['ear_h']
    for (ex0, ex1, tpx) in ((mid - hr[0] + 0.4, mid - 1.4, mid - hr[0] + 1.2), (mid + 1.4, mid + hr[0] - 0.4, mid + hr[0] - 1.2)):
        em = c.poly([(ex0, hy - hr[1] + 2.2), (tpx, hy - hr[1] - eh + 1), (ex1, hy - hr[1] + 1.2)]); c.face(em, dk if P.get('ear_tip') else bd, (-0.3, -0.6, 0.7), amb=0.35)
    # front legs, mostly hidden
    for kk, lx in enumerate((mid - W2 + 2.5, mid + W2 - 3.5)):
        up = 1 if kk == step % 2 else 0
        limb(c, [(lx, 37), (lx, G - up)], [P['leg_w'], P['leg_w'] - 0.3], bd, far=True)
    c.sphere(c.ellipse(mid, 34, W2 + 1.0, 6.8), bd, mid - 2.5, 31, W2 + 3, 8)
    if f.get('saddle'): sd = c.material(f['saddle']); c.sphere(c.ellipse(mid, 31.5, W2 - 1.5, 3.2) & (c.m == bd), sd, mid - 2, 30, W2, 4)
    if f.get('moss'):
        ms = c.material(f['moss'])
        for (mx_, my_) in ((mid - 2, 29.0), (mid + 2, 29.4), (mid, 32.0)): c.sphere(c.ellipse(mx_, my_, 2.0, 1.3), ms, mx_ - 1, my_ - 1, 3, 2, amb=0.3)
    if f.get('burrs'):
        br = c.material(f['burrs'])
        for (mx_, my_) in ((mid - 3, 30), (mid + 2.5, 31)): c.sphere(c.ellipse(mx_, my_, 1.3, 1.1), br, mx_ - 0.5, my_ - 0.6, 1.8, 1.8, amb=0.35)
    if f.get('crystals'):
        cr = c.material(f['crystals'])
        for (cx_, h_) in ((mid - 3, 3), (mid, 4), (mid + 3, 3)): c.face(c.poly([(cx_ - 1, 29), (cx_, 29 - h_), (cx_ + 1.5, 29)]), cr, (-0.5, -0.7, 0.5), amb=0.4)
    if f.get('fins'):
        fn = c.material(f['fins'])
        for (cx_, h_) in ((mid - 3, 3), (mid + 2, 4)): c.face(c.poly([(cx_ - 1.6, 29), (cx_ + 1, 29 - h_), (cx_ + 1.6, 29)]), fn, (-0.4, -0.7, 0.5), amb=0.45)
    if f.get('spikes'):
        sp = c.material(f['spikes'])
        for (cx_, h_) in ((mid - 3, 2.5), (mid, 3.5), (mid + 3, 2.5)): c.face(c.poly([(cx_ - 1.1, 29), (cx_, 29 - h_), (cx_ + 1.2, 29)]), sp, (-0.5, -0.7, 0.5), amb=0.4)
    for kk, lx in enumerate((mid - W2 + 2, mid + W2 - 3)):
        up = 1 if kk == step % 2 else 0
        m = limb(c, [(lx, 36), (lx - (0.6 if kk == 0 else -0.6), 41), (lx, G - up)], [P['leg_w'] + 1.4, P['leg_w'] + 0.2, P['leg_w']], bd)
        if f.get('socks'): c.fill(m & c.rect(0, G - P['sock'] - up, S, S), sk, 0.42)
    sw = 1 if step % 2 else -1
    if P['tail'] == 'hang': tpts = bez((mid, 33), (mid + sw * 0.5, 37), (mid + sw * 1.5, 42), 7); tm = tube(c, tpts, 2.6, 3.0, bd)
    else: tpts = bez((mid, 33), (mid + sw, 37), (mid + sw * 2, 41), 7); tm = tube(c, tpts, 2.8, 3.2, bd)
    tipm = c.blank()
    for (x, y) in tpts[-2:]: tipm |= c.ellipse(x, y, 2.8, 2.8)
    c.sphere(tipm & tm, tp_, tpts[-1][0], tpts[-1][1], 3.2, 3.2, amb=0.35)
    if f.get('horns'):
        hm = c.material(f['horns'])
        for hx_ in (mid - 2.4, mid + 2.4): c.face(c.poly([(hx_ - 1, hy - hr[1] + 1.5), (hx_ + (-0.6 if hx_ < mid else 0.6), hy - hr[1] - 2.2), (hx_ + 1, hy - hr[1] + 1.5)]), hm, (-0.5, -0.5, 0.7), amb=0.5)
    steps = {bd: tone(c, f['body'], 3, f.get('first')), tp_: ([0.55], ramp_len(f['tip']) - 3)}
    return finish(c, steps)


def frames(f, P, k=1.0):
    S_ = lambda **kw: side(f, P, k, **kw)
    return [
        S_(legs=((1, -1), (-1, 1)), tail=0.15),                                                   # 0 idle
        S_(head=(0, 1), legs=((1, -1), (-1, 1)), tail=0.3),                                       # 1 idle: the head dips, the tail lifts
        S_(legs=((4, -4), (-3, 3)), lift=(0, 0, 0, 0), tail=0.1),                                 # 2 walk: near front reaching, near back pushing
        S_(body=(0, -1), legs=((0, 1), (1, -1)), lift=(0, 2, 2, 0), tail=0.25),                   # 3 passing: near back and far front swing through
        S_(legs=((-3, 4), (4, -4)), tail=0.1),                                                    # 4 walk: the other diagonal
        S_(body=(0, -1), legs=((1, -1), (0, 1)), lift=(2, 0, 0, 2), tail=0.25),                   # 5 passing
        S_(body=(-2, 0), head=(0, 2), legs=((3, 1), (2, 2)), tail=0.5, crouch=2, ears_back=True),         # 6 wind-up: gathers, head low
        S_(body=(2, -2), head=(1, -1), legs=((6, -5), (5, -4)), lift=(3, 0, 2, 0), tail=-0.1, mouth=True, stretch=1),   # 7 strike: the pounce, jaws open
        S_(body=(-2, 0), head=(-1, -1), legs=((-1, 2), (1, 1)), tail=0.7, ears_back=True, squint=True),   # 8 hurt: flinches back
        S_(body=(-3, 0), head=(0, 3), legs=((4, 2), (3, 2)), tail=0.6, crouch=3, ears_back=True),         # 9 deep wind-up
        S_(body=(1, 0), head=(1, 0), legs=((3, -2), (2, -2)), tail=0.0, stretch=1),                       # 10 follow-through
        front(f, P, k, 0), front(f, P, k, 1),
        back(f, P, k, 0), back(f, P, k, 1),
    ]


# ------------------------------------------------------------------ the two species and their forms
WOLF = dict(len=16, back=31, depth=8.6, cx=22.5, haunch=4.3, chest=(4.6, 5.0), chest_dy=0.6, leg_w=2.8, sock=3, tail='hang', head=(10.6, -3.6),
            skull=(4.0, 3.4), muzzle=(4.0, 2.6), ear_w=1.7, ear_h=3.9, ear_tip=False, ear_in=True, ruff=True, brow=True, fw=6.0, fhead_y=28.5, fhead=(4.8, 4.1),
            moss=((-4.8, 2.1, 1.6), (-0.8, 2.4, 1.8), (3.0, 1.9, 1.5)))
BFOX = dict(len=15, back=34, depth=7.0, cx=24.5, haunch=3.6, chest=(3.8, 4.1), chest_dy=0.4, leg_w=2.3, sock=3, tail='out', head=(10.2, -3.6),
            skull=(3.6, 3.1), muzzle=(4.6, 2.2), ear_w=1.8, ear_h=4.6, ear_tip=True, ear_in=False, ruff=False, brow=True, fw=5.0, fhead_y=31.5, fhead=(4.5, 3.8),
            burrs=((-6, 0.6), (-2, -0.2), (2.5, 0.4)))

WOLF_FORMS = [
    {'name': 'common', 'body': 'cloth_gray', 'belly': 'salt', 'dark': 'coal', 'tip': 'cloth_gray', 'eye': ('petal_yellow', 2), 'saddle': 'stone', 'moss': 'leaf', 'first': 1},
    {'name': 'Wildmark', 'body': 'slate', 'belly': 'snow', 'dark': 'coal', 'tip': 'slate', 'eye': ('petal_yellow', 2), 'saddle': 'leaf_dark', 'moss': 'leaf', 'socks': 'basalt', 'first': 2},
    {'name': 'Pale', 'body': 'salt', 'belly': 'petal_white', 'dark': 'stone', 'tip': 'salt', 'eye': ('petal_red', 1), 'moss': 'leaf_teal', 'first': 1},
    {'name': 'Storm', 'body': 'cloth_navy', 'belly': 'adamant', 'dark': 'coal', 'tip': 'cloth_navy', 'eye': ('petal_yellow', 3), 'saddle': 'obsidian', 'fins': 'petal_yellow', 'first': 1},
    {'name': 'Gilded', 'body': 'gold', 'belly': 'petal_yellow', 'dark': 'brass', 'tip': 'gold', 'eye': ('ink', 0), 'moss': 'leaf', 'horns': 'marble'},
]
BFOX_FORMS = [
    {'name': 'common', 'body': 'fur_fox', 'belly': 'fur_cream', 'dark': 'bark_dark', 'tip': 'fur_cream', 'socks': 'bark_dark', 'eye': ('ink', 0), 'burrs': 'leaf'},
    {'name': 'Wildmark', 'body': 'leaf_red', 'belly': 'fur_cream', 'dark': 'bark_dark', 'tip': 'fur_cream', 'socks': 'bark_dark', 'eye': ('ink', 0), 'burrs': 'leaf', 'stripes': 'barrens', 'first': 1},
    {'name': 'Pale', 'body': 'salt', 'belly': 'petal_white', 'dark': 'stone', 'tip': 'petal_white', 'socks': 'hair_gray', 'eye': ('petal_red', 1), 'burrs': 'leaf_teal', 'first': 1},
    {'name': 'Frost', 'body': 'ice', 'belly': 'snow', 'dark': 'slate', 'tip': 'snow', 'socks': 'water', 'eye': ('cloth_navy', 0), 'crystals': 'crystal_blue'},
    {'name': 'Gilded', 'body': 'gold', 'belly': 'petal_yellow', 'dark': 'brass', 'tip': 'salt', 'socks': 'brass', 'eye': ('ink', 0), 'burrs': 'leaf', 'horns': 'marble'},
]
SPECIES = {'moss_wolf': (WOLF, WOLF_FORMS), 'thorn_fox': (BFOX, BFOX_FORMS)}


def rows(sid, k=1.0):
    P_, forms = SPECIES[sid]; return [frames(f, P_, k) for f in forms]


if __name__ == '__main__':
    import sys
    for sid in (sys.argv[1:] or SPECIES):
        rs = rows(sid)
        sheet([(n, im) for n, im in zip(FRAME_NAMES, rs[0])], os.path.join(PREVIEW, '%s_frames.png' % sid), scale=4, cols=8, bg=PAL.col('grass_forest', 4), title=sid)
        sheet([(f['name'], fr[0]) for f, fr in zip(SPECIES[sid][1], rs)], os.path.join(PREVIEW, '%s_forms.png' % sid), scale=4, cols=5, bg=PAL.col('grass_forest', 4), title=sid)
        rep = check_frames(sid, rs); print(sid, 'pass', sum(r['pass'] for r in rep), '/', len(rep), 'box', used_box([im for fr in rs for im in fr[:11]]))
        for r in rep:
            if not r['pass']: print(report_line(r))
