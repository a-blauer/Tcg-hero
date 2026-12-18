# 0.92.0 (cr4): the High Reaches' shelled things and the snake: the Furnace Beetle (Emberfall), the Prism Moth, the Geode Crab and the
# Gem Serpent (Glimmer Highlands), and the Shard Stalker (Glimmer Highlands' enemy beast).
# FURNACE BEETLE (48): a rhinoceros beetle: a domed black shell split down the back with a furnace glowing orange in the seam and round its
#   rim, a red-brown shield over its head carrying one great curved horn; six jointed legs, three a side.
# PRISM MOTH (32): a soft white moth with broad pale wings that catch the light in violet and pink, feathery antennae, six thin legs; it
#   flutters low over the ground.
# GEODE CRAB (48): a grey crab with a rough rock shell, a cluster of violet crystal breaking out of its back, two claws (the right one
#   bigger), four walking legs a side; it walks sideways and crushes.
# SHARD STALKER (48): a scorpion of dark violet chitin crusted with cyan crystals, two pincers, eight legs, and a jointed tail curled over
#   its back ending in a crystal sting.
# GEM SERPENT (48): a teal snake coiled on itself, pink diamonds down its back, a pale belly, short horns, slit eyes; it rears and spits.
from art92_cr4_rig import *


def _insect_leg(c, mat, root, knee, foot, w, far):
    return limb(c, [root, knee, foot], [w + 0.3, w, w * 0.8], mat, far=far, shade='flat', lit=0.4)


# ================================================================== FURNACE BEETLE
def beetle(f, k=1.0, dy=0, step=0, head_dn=0.0, horn_up=0.0, glow=0, squint=False, lunge=0.0, view='side'):
    S = 48; G = 45; layers = []; cx = 22.0 + lunge * 2.0; cy = 37.0 + dy
    legs_far = [((-5, 1), -7.0), ((0, 1), -1.0), ((5, 1), 5.0)]; legs_near = [((-4, 2), -6.0), ((1, 2), 1.0), ((6, 2), 7.5)]
    sw = (1.5 if step % 2 else -1.5) if step else 0.0
    if view == 'side':
        c0 = SC(S, k, 2); lg0 = c0.mat(f['leg'], 2, f.get('leg_first'))
        for i, ((rx, ry), fx) in enumerate(legs_far):
            s_ = sw if i % 2 == 0 else -sw
            _insect_leg(c0, lg0, (cx + rx, cy + ry), (cx + rx + (fx - rx) * 0.5 + s_ * 0.5, cy - 1.5), (cx + fx + s_, G - (1 if s_ > 0.5 else 0)), 1.4, True)
        layers.append(flat(c0))
    c = SC(S, k, 3); sh = c.mat(f['body'], 3, f.get('first')); pr = c.mat(f['shield'], 3, f.get('shield_first')); gl = c.mat(f['glow'], 3, f.get('glow_first'))
    hn = c.mat(f['horn'], 3, f.get('horn_first')); lg = c.mat(f['leg'], 2, f.get('leg_first'))
    if view == 'side':
        shell = c.ellipse(cx - 2.0, cy - 1.0, 10.5, 7.0) & c.rect(0, 0, S, cy + 4.5)
        c.sphere(shell, sh, cx - 6, cy - 6, 12, 8)
        c.fill(c.ellipse(cx - 2.0, cy + 3.2, 10.0, 1.6) & shell, gl, 0.55 + 0.3 * glow)                 # the glowing rim
        c.thin_line([(cx - 11.0, cy - 2.0), (cx - 4.0, cy - 7.4), (cx + 4.0, cy - 6.0)], PAL.col(f['glow'], 3 + glow))   # the seam down the back
        sx, sy = cx + 8.0, cy - 1.0 + head_dn * 2.0
        shield = c.ellipse(sx, sy, 4.6, 4.6); c.sphere(shield, pr, sx - 1.5, sy - 2, 5, 5)
        hx, hy = sx + 4.0, sy + 1.5 + head_dn * 1.5
        c.sphere(c.ellipse(hx, hy, 2.4, 2.2), sh, hx - 1, hy - 1, 3, 3)
        hb = (sx + 2.6, sy - 2.6); a = math.radians(70 + horn_up * 25 - head_dn * 35)
        tip = (hb[0] + 4.5 + math.cos(a) * 3.0, hb[1] - 3.0 - math.sin(a) * 4.0)
        tube(c, bez(hb, (hb[0] + 4.0, hb[1] - 0.6), tip, 8), 1.8, 0.5, hn, amb=0.35)
        if squint: c.put(hx + 0.6, hy - 0.6, PAL.col('ink', 1)); c.put(hx + 1.6, hy - 0.6, PAL.col('ink', 1))
        else: c.put(hx + 1.0, hy - 0.8, PAL.col(*f['eye']))
        for i, ((rx, ry), fx) in enumerate(legs_near):
            s_ = -sw if i % 2 == 0 else sw
            _insect_leg(c, lg, (cx + rx, cy + ry), (cx + rx + (fx - rx) * 0.5 + s_ * 0.5, cy + 0.6), (cx + fx + s_, G - (1 if s_ > 0.5 else 0)), 1.6, False)
    else:
        for sgn in (-1, 1):
            for j, dy_ in enumerate((-1.0, 1.5, 4.0)):
                up = 1 if ((j + (1 if sgn > 0 else 0) + step) % 2 == 0 and step) else 0
                _insect_leg(c, lg, (cx + sgn * 6.0, cy + dy_), (cx + sgn * 10.5, cy + dy_ - 1.5), (cx + sgn * 12.0, G - up), 1.5, False)
        shell = c.ellipse(cx, cy - 0.5, 9.0, 7.0); c.sphere(shell, sh, cx - 3, cy - 4, 10, 8)
        c.fill(c.ellipse(cx, cy + 4.0, 8.4, 2.0) & shell, gl, 0.55 + 0.3 * glow)
        if view == 'back': c.thin_line([(cx, cy - 7.0), (cx, cy + 4.0)], PAL.col(f['glow'], 3))
        else:
            c.sphere(c.ellipse(cx, cy + 1.0, 5.4, 4.6), pr, cx - 1.5, cy - 1, 6, 5)
            tube(c, bez((cx, cy - 1.0), (cx, cy - 6.0), (cx + 0.5, cy - 10.0), 7), 1.8, 0.6, hn, amb=0.4)
            c.sphere(c.ellipse(cx, cy + 5.0, 2.6, 2.0), sh, cx - 1, cy + 4, 3, 2.5)
            c.put(cx - 2, cy + 4.6, PAL.col(*f['eye'])); c.put(cx + 1, cy + 4.6, PAL.col(*f['eye']))
    layers.append(flat(c))
    return compose(layers)


def beetle_frames(f, k=1.0):
    b = lambda **kw: beetle(f, k, **kw)
    return [b(), b(dy=1, glow=1), b(step=1), b(step=0, dy=-1, glow=1), b(step=2), b(step=0, dy=-1),
            b(lunge=-1.0, horn_up=1.0, glow=1), b(lunge=1.5, head_dn=1.0, glow=1), b(lunge=-0.8, squint=True), b(lunge=-1.5, horn_up=1.4, dy=1, glow=1), b(lunge=0.8, head_dn=0.6),
            b(view='front'), b(view='front', step=1, glow=1), b(view='back'), b(view='back', step=1, glow=1)]


# ================================================================== PRISM MOTH
def moth(f, k=1.0, dy=0, wing=0, squint=False, flash=False, view='side', lean=0.0):
    """wing: 0 up, 1 open, 2 down (the beat). 0.92.1: drawn a third bigger (z): it was a speck in its cell, hard to see in the world."""
    S = 32; G = 29; layers = []; z = 1.32; cx = (17.0 if view == 'side' else 16.0) + lean; cy = 19.0 + dy
    wa = {0: -1.0, 1: 0.0, 2: 0.8}[wing]
    def wingpair(c, wm, spot, sgn, far):
        root = (cx + (0 if view != 'side' else -0.6 * z), cy - 1.0 * z)
        if view == 'side':
            up = (root[0] - 4.5 * z, root[1] - (9.0 + wa * 3.0) * z); out = (root[0] - 10.0 * z, root[1] - (5.0 + wa * 4.5) * z); lo = (root[0] - 7.5 * z, root[1] + 3.0 * z)
            m = c.poly([root, up, out, lo]); c.face(m, wm, (-0.3, -0.5, 0.8), amb=0.45 - (0.15 if far else 0))
            if not far and spot is not None: c.fill(c.ellipse(root[0] - 4.6 * z, root[1] - (3.6 + wa * 2.0) * z, 1.4 * z, 1.4 * z) & m, spot, 0.6)
        else:
            up = (cx + sgn * 7.5 * z, cy - (8.5 + wa * 2.5) * z); out = (cx + sgn * 10.5 * z, cy - (1.5 + wa * 1.5) * z); lo = (cx + sgn * 5.5 * z, cy + 4.5 * z)
            m = c.poly([(cx + sgn * 1.0 * z, cy - 2.0 * z), up, out, lo, (cx + sgn * 1.0 * z, cy + 1.0 * z)]); c.face(m, wm, (sgn * 0.3 - 0.2, -0.5, 0.8), amb=0.45 - (0.12 if view == 'back' else 0))
            if spot is not None and view == 'front': c.fill(c.ellipse(cx + sgn * 5.0 * z, cy - (3.0 + wa * 1.5) * z, 1.3 * z, 1.3 * z) & m, spot, 0.6)
        return m
    if view == 'side':
        c0 = SC(S, k, 2); wm0 = c0.mat(f['wing'], 3, f.get('wing_first')); wingpair(c0, wm0, None, -1, True); layers.append(flat(c0))
    c = SC(S, k, 3); bd = c.mat(f['body'], 3, f.get('first')); wm = c.mat(f['wing'], 3, f.get('wing_first')); sp = c.mat(f['spot'], 2, f.get('spot_first'))
    lg = c.mat(f['leg'], 2, f.get('leg_first'))
    for i in range(3):
        lx = cx + (-2.0 + i * 2.0) * z
        c.thin_line([(lx, cy + 2.6 * z), (lx + 0.6 * z, cy + 4.4 * z), (lx + (1.0 + (i - 1) * 0.6) * z, cy + 6.0 * z)], PAL.col(f['leg'], 1))
    body = c.ellipse(cx - (1.0 * z if view == 'side' else 0), cy + 1.0 * z, (4.0 if view == 'side' else 2.4) * z, (2.6 if view == 'side' else 3.6) * z)
    c.sphere(body, bd, cx - 2 * z, cy - 1 * z, 4 * z, 3 * z)
    hd = (cx + 3.0 * z, cy - 1.0 * z) if view == 'side' else (cx, cy - 2.6 * z)
    c.sphere(c.ellipse(hd[0], hd[1], 2.2 * z, 2.0 * z), bd, hd[0] - 1, hd[1] - 1, 2.6 * z, 2.4 * z)
    for sgn in ((1, 0.4) if view == 'side' else (-1, 1)):                        # the feathery antennae
        a0 = (hd[0] + sgn * 0.6 * z, hd[1] - 1.6 * z); a1 = (hd[0] + (sgn * 2.6 + (1.0 if view == 'side' else 0)) * z, hd[1] - 5.2 * z)
        c.thin_line([a0, a1], PAL.col(f['leg'], 1)); c.put(a1[0] - 1, a1[1] + 1, PAL.col(f['leg'], 2))
    if view != 'back':
        if squint: c.put(hd[0] + 0.6 * z, hd[1], PAL.col('ink', 1))
        elif view == 'side': c.put(hd[0] + 1.0 * z, hd[1] - 0.4, PAL.col(*f['eye']))
        else: c.put(hd[0] - 1, hd[1] - 0.4, PAL.col(*f['eye'])); c.put(hd[0] + 1, hd[1] - 0.4, PAL.col(*f['eye']))
    if view == 'side':
        layers.append(flat(c)); c2 = SC(S, k, 4); wm2 = c2.mat(f['wing'], 3, f.get('wing_first')); sp2 = c2.mat(f['spot'], 2, f.get('spot_first'))
        m = wingpair(c2, wm2, sp2, 1, False)
        if flash: c2.add(m, 0.3)
        layers.append(flat(c2)); return compose(layers)
    for sgn in (-1, 1): wingpair(c, wm, sp, sgn, False)
    c.sphere(c.ellipse(cx, cy + 1.0 * z, 2.0 * z, 3.4 * z), bd, cx - 1, cy - 1, 2.6 * z, 3.6 * z)
    c.sphere(c.ellipse(hd[0], hd[1], 2.0 * z, 1.8 * z), bd, hd[0] - 1, hd[1] - 1, 2.4 * z, 2.2 * z)
    if view == 'front':
        c.put(hd[0] - 1, hd[1] - 0.4, PAL.col(*f['eye'])); c.put(hd[0] + 1, hd[1] - 0.4, PAL.col(*f['eye']))
    return finish(c)


def moth_frames(f, k=1.0):
    m = lambda **kw: moth(f, k, **kw)
    return [m(wing=0), m(dy=1, wing=1), m(wing=0, lean=0.5), m(dy=-1, wing=1), m(wing=2, lean=0.5), m(dy=1, wing=1),
            m(wing=0, lean=-1.0, dy=-1), m(wing=2, flash=True, lean=1.0), m(wing=1, squint=True, lean=-1.0, dy=1), m(wing=0, lean=-1.4, dy=-2), m(wing=1, flash=True),
            m(view='front', wing=0), m(view='front', wing=2, dy=1), m(view='back', wing=0), m(view='back', wing=2, dy=1)]


# ================================================================== GEODE CRAB and SHARD STALKER
def crab(f, P, k=1.0, dy=0, step=0, claws=0.0, slam=False, squint=False, sting=0.0, view='side'):
    """claws: how high the claws are raised (0 resting, 1 up); slam: brought down hard. Side on: four legs a side, the near ones lighter.
    The stalker adds its jointed tail curled over the back (sting: thrust forward)."""
    S = 48; G = 45; layers = []; cx = P['cx']; cy = P['cy'] + dy
    sw = (1.2 if step % 2 else -1.2) if step else 0.0
    if view == 'side':
        c0 = SC(S, k, 2); lg0 = c0.mat(f['leg'], 2, f.get('leg_first'))
        for i, rx in enumerate(P['legs']):
            s_ = sw if i % 2 == 0 else -sw
            _insect_leg(c0, lg0, (cx + rx, cy + 1.0), (cx + rx * 1.3 + 1.5 + s_ * 0.5, cy - 2.5), (cx + rx * 1.5 + 2.5 + s_, G - (1 if s_ > 0.6 else 0)), P['leg_w'], True)
        cw0 = c0.mat(f['body'], 3, f.get('first'))
        cl_y = cy - 2.0 - claws * 6.0 + (4.0 if slam else 0)
        limb(c0, [(cx + 4.0, cy), (cx + 8.0, cl_y + 1.0), (cx + 10.0, cl_y)], [1.8, 1.6, 1.4], cw0, far=True, shade='flat', lit=0.4)
        c0.sphere(c0.ellipse(cx + 11.0, cl_y - 0.5, 2.4, 1.8), cw0, cx + 10, cl_y - 1.5, 3, 2.2, amb=0.15)
        layers.append(flat(c0))
    c = SC(S, k, 3); bd = c.mat(f['body'], 3, f.get('first')); bl = c.mat(f['belly'], 2, f.get('belly_first')); lg = c.mat(f['leg'], 2, f.get('leg_first'))
    cr = c.mat(f['crystal'], 3, f.get('crystal_first'))
    if P.get('tail') and view != 'front':                                         # the stalker's tail: segments curling over the back to a sting
        segs = []; ang0 = math.radians(160 - sting * 60); x, y = cx - P['shell'][0] + 1.0, cy - 1.0
        for i in range(6):
            a = ang0 - i * math.radians(32 - sting * 10)
            x += math.cos(a) * 3.0; y -= math.sin(a) * 3.0; segs.append((x, y))
        if view == 'back': segs = [(cx + (sx - cx) * 0.15, sy) for sx, sy in segs]
        tube(c, [(cx - P['shell'][0] + 1.5, cy - 1.0)] + segs, 2.4, 1.6, bd, amb=0.3)
        e = segs[-1]; d = (e[0] - segs[-2][0], e[1] - segs[-2][1]); n_ = max(0.01, math.hypot(*d)); d = (d[0] / n_, d[1] / n_)
        shard(c, cr, (e[0] - d[0] * 0.5, e[1] - d[1] * 0.5), (e[0] + d[0] * 4.0 + d[1] * 1.0, e[1] + d[1] * 4.0 - d[0] * 1.0), 2.6)
    sw_, sh_ = P['shell']
    if view == 'side':
        shell = c.ellipse(cx, cy, sw_, sh_) & c.rect(0, 0, S, cy + sh_ * 0.6)
        c.sphere(shell, bd, cx - 3, cy - sh_, sw_ + 2, sh_ + 2)
        c.sphere(c.ellipse(cx + 1.0, cy + sh_ * 0.45, sw_ - 2.0, 1.4) & shell, bl, cx, cy + 1, sw_, 2, amb=0.45)
        if P.get('rough'):
            for (dx_, dy_) in ((-4, -3), (1, -4), (4, -1)): c.fill(c.ellipse(cx + dx_, cy + dy_, 1.6, 1.0) & shell, bd, 0.3)
        for (dx_, dy_, h_, ang) in P['crystals']:
            a_ = math.radians(ang); shard(c, cr, (cx + dx_, cy + dy_), (cx + dx_ + math.cos(a_) * h_, cy + dy_ - math.sin(a_) * h_), P['crystal_w'])
        ex_, ey_ = cx + sw_ - 1.0, cy - sh_ + 1.0
        for i, dx_ in enumerate((0.0, 1.6)):                                       # eyes on short stalks
            c.thin_line([(ex_ + dx_, ey_ + 1.6), (ex_ + dx_ + 0.4, ey_ - 0.6)], PAL.col(f['body'], 1))
            c.put(ex_ + dx_ + 0.4, ey_ - 1.2, PAL.col(*f['eye']) if not squint else PAL.col('ink', 1))
        for i, rx in enumerate(P['legs']):
            s_ = -sw if i % 2 == 0 else sw
            _insect_leg(c, lg, (cx + rx + 0.5, cy + 2.0), (cx + rx * 1.3 + 2.0 + s_ * 0.5, cy - 1.0), (cx + rx * 1.5 + 3.0 + s_, G - (1 if s_ > 0.6 else 0)), P['leg_w'] + 0.2, False)
        layers.append(flat(c))
        c2 = SC(S, k, 4); cw = c2.mat(f['claw'], 3, f.get('claw_first'))
        cl_y = cy - 3.0 - claws * 6.0 + (6.0 if slam else 0)
        limb(c2, [(cx + 5.0, cy + 1.0), (cx + 8.0, cl_y + 3.0), (cx + 10.0, cl_y + 1.0)], [2.2, 2.0, 1.8], cw, shade='flat', lit=0.55)
        R = P['claw']; ccx, ccy = cx + 11.0 + R * 0.4, cl_y; gap = 1.2 + claws * 1.0 - (0.8 if slam else 0)
        c2.sphere(c2.ellipse(ccx, ccy, R, R * 0.8), cw, ccx - 1, ccy - 1, R + 1, R)                                   # the palm of the claw
        c2.face(c2.poly([(ccx + R * 0.3, ccy - R * 0.7), (ccx + R + 3.4, ccy - gap - 1.6), (ccx + R + 3.0, ccy - gap - 0.4), (ccx + R * 0.6, ccy - 0.2)]), cw, (-0.3, -0.7, 0.6), amb=0.5)   # the upper finger, lit
        c2.face(c2.poly([(ccx + R * 0.6, ccy + 0.6), (ccx + R + 2.6, ccy + gap * 0.4 + 0.4), (ccx + R + 2.2, ccy + gap * 0.4 + 1.4), (ccx + R * 0.2, ccy + R * 0.8)]), cw, (0.2, 0.5, 0.8), amb=0.3)  # the lower finger
        layers.append(flat(c2))
        return compose(layers)
    # toward or away: the shell wide, both claws, the legs out to the sides
    lg2 = c.mat(f['leg'], 2, (f.get('leg_first') or 0) + 1)              # 0.92.1: the legs fan out, every other one a step lighter (they met at one knee and one foot and read as a dark lump)
    for sgn in (-1, 1):
        for j, ry in enumerate(P['flegs']):
            up = 1 if ((j + (1 if sgn > 0 else 0) + step) % 2 == 0 and step) else 0
            _insect_leg(c, lg2 if j % 2 == 0 else lg, (cx + sgn * (sw_ - 2.0 + j * 0.6), cy + ry), (cx + sgn * (sw_ + 2.4 + j * 1.6), cy + ry - 2.5 + j * 0.4), (cx + sgn * (sw_ + 3.4 + j * 2.2), G - up), P['leg_w'], False)
    shell = c.ellipse(cx, cy, sw_ + 1.0, sh_); c.sphere(shell, bd, cx - 3, cy - sh_, sw_ + 3, sh_ + 2)
    for (dx_, dy_, h_, ang) in P['fcrystals']:
        a_ = math.radians(ang); shard(c, cr, (cx + dx_, cy + dy_), (cx + dx_ + math.cos(a_) * h_, cy + dy_ - math.sin(a_) * h_), P['crystal_w'])
    if view == 'front':
        cw = c.mat(f['claw'], 3, f.get('claw_first'))
        for sgn in (-1, 1):
            R = P['claw'] * (1.0 if sgn > 0 else 0.8); ccx, ccy = cx + sgn * (sw_ - 1.0), cy + sh_ * 0.5 - claws * 5.0
            c.sphere(c.ellipse(ccx, ccy, R + 0.4, R * 0.75), cw, ccx - 1, ccy - 1, R + 1, R)
        for sgn in (-1, 1): c.put(cx + sgn * 1.6 - (1 if sgn < 0 else 0), cy - sh_ + 1.0, PAL.col(*f['eye']))
    return finish(c)


def geode(f, P, k=1.0, dy=0, step=0, claws=0.0, slam=False, squint=False, back=False, shuffle=0.0):
    """A crab walks sideways, so it is drawn face on in every frame, as crabs are: the wide shell with its crystal cluster, eyes on stalks,
    a claw on each side (the right one bigger), four legs a side that scuttle (step), the shell shuffling a pixel as it goes."""
    S = 48; G = 45; cx = P['cx'] + 2.0 + shuffle; cy = P['cy'] + dy; sw_, sh_ = P['shell']
    c = SC(S, k, 3); bd = c.mat(f['body'], 3, f.get('first')); bl = c.mat(f['belly'], 2, f.get('belly_first')); lg = c.mat(f['leg'], 2, f.get('leg_first'))
    cr = c.mat(f['crystal'], 3, f.get('crystal_first')); cw = c.mat(f['claw'], 3, f.get('claw_first'))
    for sgn in (-1, 1):                                                            # four legs a side, jointed, the tips on the ground
        for j in range(4):
            lift = 1 if (step and (j + (1 if sgn > 0 else 0) + step) % 2 == 0) else 0
            root = (cx + sgn * (sw_ - 3.0 + j * 0.6), cy + 1.0 + j * 0.8)
            knee = (cx + sgn * (sw_ + 2.0 + j * 1.3), cy - 2.0 + j * 0.6 - lift)
            foot = (cx + sgn * (sw_ + 3.0 + j * 1.7), G - lift)
            _insect_leg(c, lg, root, knee, foot, P['leg_w'] + 0.2, False)
    def _claws():
        for sgn in (-1, 1):                                                            # the claws: arm, palm, two fingers with a gap
            big = 1.0 if sgn > 0 else 0.78; R = P['claw'] * big
            lift_ = claws * 6.0 - (2.0 if slam else 0)
            el = (cx + sgn * (sw_ + 1.0), cy - 1.0 - lift_ * 0.5); pc = (cx + sgn * (sw_ + 2.5), cy - 4.0 - lift_ + (5.0 if slam else 0))
            if back: el = (cx + sgn * (sw_ - 0.5), cy); pc = (cx + sgn * (sw_ + 0.8), cy - 2.6)        # held out in front, mostly hidden by the shell
            limb(c, [(cx + sgn * (sw_ - 2.0), cy + 0.5), el, pc], [2.0, 1.8, 1.6], cw, shade='flat', lit=0.55 if sgn < 0 else 0.45)
            c.sphere(c.ellipse(pc[0], pc[1], R * 0.85, R), cw, pc[0] - 1, pc[1] - 1, R + 1, R + 1)
            gap = 1.0 + claws * 1.2 - (0.8 if slam else 0)
            c.face(c.poly([(pc[0] - sgn * R * 0.6, pc[1] - R * 0.5), (pc[0] - sgn * (gap * 0.5 + 0.4), pc[1] - R - 3.0), (pc[0] + sgn * 0.3, pc[1] - R - 2.6), (pc[0] + sgn * R * 0.2, pc[1] - R * 0.6)]), cw, (-0.3, -0.7, 0.6), amb=0.5)
            c.face(c.poly([(pc[0] + sgn * R * 0.2, pc[1] - R * 0.4), (pc[0] + sgn * (gap + 1.6), pc[1] - R - 2.0), (pc[0] + sgn * (gap + 2.4), pc[1] - R - 1.2), (pc[0] + sgn * R * 0.85, pc[1] - R * 0.2)]), cw, (0.4, -0.3, 0.8), amb=0.35)
    if back: _claws()                                                              # 0.92.0 (cr4): from behind, the claws are on the far side of the shell, only their tips showing
    shell = c.ellipse(cx, cy, sw_ + 1.5, sh_) | c.ellipse(cx, cy + sh_ * 0.4, sw_ - 1.0, sh_ * 0.7)
    c.sphere(shell, bd, cx - 3, cy - sh_, sw_ + 3, sh_ + 2)
    if not back:
        c.sphere(c.ellipse(cx, cy + sh_ * 0.75, sw_ - 2.5, 1.6) & shell, bl, cx, cy + sh_ * 0.5, sw_, 2, amb=0.45)
    if P.get('rough'):
        for (dx_, dy_) in ((-5, -2), (4, -3), (-1, 1)): c.fill(c.ellipse(cx + dx_, cy + dy_, 1.6, 1.0) & shell, bd, 0.3)
    for (dx_, dy_, h_, ang) in P['fcrystals']:
        a_ = math.radians(ang); shard(c, cr, (cx + dx_, cy + dy_), (cx + dx_ + math.cos(a_) * h_, cy + dy_ - math.sin(a_) * h_), P['crystal_w'])
    if not back:
        for sgn in (-1, 1):                                                        # the eyes, on short stalks at the front of the shell
            ex = cx + sgn * 2.4; c.fill(c.ellipse(ex, cy - 0.6, 1.1, 1.6), bd, 0.7)
            c.put(ex - (0.5 if sgn < 0 else 0.0), cy - 1.4, PAL.col(*f['eye']) if not squint else PAL.col('ink', 1))
    if not back: _claws()
    return finish(c)


def crab_frames(f, P, k=1.0):
    if not P.get('tail'):
        g = lambda **kw: geode(f, P, k, **kw)
        return [g(), g(dy=1, claws=0.2), g(step=1, shuffle=0.5), g(step=0, dy=-1, shuffle=1.0), g(step=2, shuffle=0.5), g(step=0, dy=-1),
                g(claws=1.0), g(slam=True, dy=1), g(dy=1, squint=True, claws=0.4), g(claws=1.4, dy=1), g(slam=True, claws=0.3),
                g(step=2, claws=0.3), g(step=1, dy=-1, claws=0.3), g(back=True), g(back=True, step=1, dy=-1)]      # 0.92.0 (cr4): coming at you, claws up
    c_ = lambda **kw: crab(f, P, k, **kw)
    return [c_(), c_(dy=1, claws=0.2), c_(step=1), c_(step=0, dy=-1), c_(step=2), c_(step=0, dy=-1, claws=0.2),
            c_(claws=1.0, sting=-0.3), c_(slam=True, claws=0.0, sting=1.0), c_(dy=1, squint=True, claws=0.4), c_(claws=1.3, dy=1, sting=-0.5), c_(slam=True, claws=0.2, sting=0.6),
            c_(view='front'), c_(view='front', step=1, claws=0.2), c_(view='back'), c_(view='back', step=1)]


# ================================================================== GEM SERPENT
def serpent(f, k=1.0, rise=0.0, lunge=0.0, mouth=False, squint=False, sway=0.0, view='side'):
    """A snake coiled on the ground, its forebody raised in an S: rise lifts it higher, lunge throws the head forward, sway rocks it."""
    S = 48; G = 45; c = SC(S, k, 3); bd = c.mat(f['body'], 3, f.get('first')); bl = c.mat(f['belly'], 2, f.get('belly_first'))
    pt = c.mat(f['pat'], 2, f.get('pat_first')); hn = c.mat(f['horn'], 2, f.get('horn_first'))
    cx = 22.0
    coil = c.ellipse(cx, G - 3.6, 10.5, 4.2) | c.ellipse(cx - 1.0, G - 6.4, 7.6, 3.4)
    c.sphere(coil, bd, cx - 3, G - 9, 11, 6)
    c.thin_line([(cx - 9.0, G - 4.4), (cx - 2.0, G - 7.6), (cx + 6.0, G - 5.0)], PAL.col(f['body'], max(0, (f.get('first') or 1) - 1)))   # where the coils lie on each other
    if view == 'side':
        x0, y0 = cx + 4.0, G - 8.0; hx = cx + 9.0 + lunge * 6.0 + sway; hy = G - 18.0 - rise * 4.0 + lunge * 3.0
        neck = bez((x0, y0), (x0 + 6.0 + lunge * 2.0 - sway, y0 - 4.0 - rise * 2.0), (hx, hy), 10)
        nm = tube(c, neck, 2.8, 2.2, bd, amb=0.3)
        c.fill(c.poly([(x0 + 1.0, y0 + 1.0), (neck[5][0] + 2.0, neck[5][1] + 1.0), (hx + 1.5, hy + 2.0), (hx + 0.6, hy + 2.6), (neck[5][0] + 0.8, neck[5][1] + 2.0)]) & nm, bl, 0.55)
        if f.get('bands'):                                              # 0.92.0 (cr4): bands round the body (the Archive Serpent) in place of diamonds
            for t_ in (0.3, 0.55, 0.8):
                i_ = int(t_ * (len(neck) - 1)); (x0_, y0_), (x1_, y1_) = neck[max(0, i_ - 1)], neck[min(len(neck) - 1, i_ + 1)]
                L_ = max(0.01, math.hypot(x1_ - x0_, y1_ - y0_)); nx_, ny_ = -(y1_ - y0_) / L_, (x1_ - x0_) / L_; q = neck[i_]
                c.fill(seg_mask(c, (q[0] - nx_ * 3.0, q[1] - ny_ * 3.0), (q[0] + nx_ * 3.0, q[1] + ny_ * 3.0), 1.4) & nm, pt, 0.6)
            for dx_ in (-7.0, -3.0, 1.0, 5.0): c.fill(c.rect(cx + dx_, G - 11.0, cx + dx_ + 1.2, G) & coil, pt, 0.6)
        else:
            for t_ in (0.35, 0.7):
                q = neck[int(t_ * (len(neck) - 1))]; c.fill(c.poly([(q[0] - 1.4, q[1]), (q[0], q[1] - 1.6), (q[0] + 1.4, q[1]), (q[0], q[1] + 1.2)]) & nm, pt, 0.55)
            for (dx_, dy_) in ((-6.0, -6.0), (0.0, -8.2), (-2.0, -3.4)):
                q = (cx + dx_, G + dy_); c.fill(c.poly([(q[0] - 1.6, q[1]), (q[0], q[1] - 1.4), (q[0] + 1.6, q[1]), (q[0], q[1] + 1.2)]) & coil, pt, 0.55)
        head = c.ellipse(hx + 1.0, hy, 3.2, 2.4) | c.poly([(hx + 1.0, hy - 2.2), (hx + 6.0, hy - 0.4), (hx + 5.6, hy + 1.2), (hx + 1.0, hy + 2.2)])
        c.sphere(head, bd, hx, hy - 1.5, 4, 3)
        if mouth:
            c.fill(c.poly([(hx + 1.6, hy + 0.6), (hx + 6.4, hy + 0.4), (hx + 5.6, hy + 3.2)]), bl, 0.3); c.put(hx + 5.0, hy + 1.2, PAL.col('salt', 4))
        if f.get('fin'):                                                # 0.92.0 (cr4): a fan of a crest behind the head (the Archive Serpent)
            c.face(c.poly([(hx + 0.6, hy - 2.0), (hx - 1.6, hy - 5.4), (hx - 3.6, hy - 4.6), (hx - 4.6, hy - 2.0), (hx - 2.0, hy - 0.6)]), hn, (-0.5, -0.5, 0.7), amb=0.5)
            for a_ in ((-1.6, -5.4), (-3.6, -4.6)): c.thin_line([(hx - 0.6, hy - 1.6), (hx + a_[0], hy + a_[1])], PAL.col(f['horn'], max(0, (f.get('horn_first') or 1) - 1)))
        else: c.face(c.poly([(hx - 0.2, hy - 1.8), (hx - 2.4, hy - 4.6), (hx + 1.0, hy - 2.4)]), hn, (-0.5, -0.5, 0.7), amb=0.5)
        if squint: c.put(hx + 2.6, hy - 0.8, PAL.col('ink', 1)); c.put(hx + 3.6, hy - 0.8, PAL.col('ink', 1))
        else: c.put(hx + 3.0, hy - 0.9, PAL.col(*f['eye'])); c.put(hx + 3.0, hy - 0.1, PAL.col('ink', 0))
        if f.get('spikes'):
            sp = c.mat(f['spikes'], 2, f.get('spikes_first'))
            for t_ in (0.25, 0.55): q = neck[int(t_ * (len(neck) - 1))]; c.face(c.poly([(q[0] - 2.0, q[1] - 1.6), (q[0] - 3.0, q[1] - 3.6), (q[0] - 0.6, q[1] - 2.4)]), sp, (-0.5, -0.6, 0.6), amb=0.45)
    else:
        hx = cx + sway; hy = G - 17.0 - rise * 3.0
        neck = bez((cx, G - 8.0), (cx - 2.0 + sway, G - 12.0), (hx, hy + 2.0), 8); tube(c, neck, 2.8, 2.4, bd, amb=0.3)
        if view == 'front':
            c.fill(c.rect(cx - 1.0 + sway * 0.5, hy + 3.0, cx + 1.4 + sway * 0.5, G - 8.0), bl, 0.55)
        if f.get('fin'):                                                # 0.92.0 (cr4): the crest fanned out behind the head
            c.face(c.poly([(hx - 3.4, hy - 0.6), (hx - 4.4, hy - 4.0), (hx, hy - 5.6), (hx + 4.4, hy - 4.0), (hx + 3.4, hy - 0.6)]), hn, (0.0, -0.6, 0.8), amb=0.45)
        c.sphere(c.ellipse(hx, hy, 3.2, 2.8), bd, hx - 1, hy - 1.5, 3.6, 3.2)
        if not f.get('fin'):
            for sgn in (-1, 1): c.face(c.poly([(hx + sgn * 1.4 - 0.6, hy - 2.2), (hx + sgn * 2.6, hy - 5.0), (hx + sgn * 1.4 + 0.8, hy - 2.4)]), hn, (-0.5, -0.5, 0.7), amb=0.5)
        if f.get('bands'):
            for t_ in (0.35, 0.7): q = neck[int(t_ * (len(neck) - 1))]; c.fill(c.rect(q[0] - 3.0, q[1] - 0.6, q[0] + 3.0, q[1] + 0.6) & c.ellipse(q[0], q[1], 3.0, 3.0), pt, 0.6)
        if view == 'front':
            for sgn in (-1, 1): c.put(hx + sgn * 1.6 - (1 if sgn < 0 else 0), hy - 0.4, PAL.col(*f['eye']))
        else:
            for (dx_, dy_) in ((-0.5, -0.5),): c.fill(c.poly([(hx + dx_ - 1.6, hy + dy_), (hx + dx_, hy + dy_ - 1.4), (hx + dx_ + 1.6, hy + dy_), (hx + dx_, hy + dy_ + 1.2)]), pt, 0.55)
    return finish(c)


def serpent_frames(f, k=1.0):
    s_ = lambda **kw: serpent(f, k, **kw)
    return [s_(), s_(rise=0.3, sway=0.6), s_(sway=-1.0), s_(rise=0.2, sway=0.0), s_(sway=1.0), s_(rise=0.2, sway=0.0),
            s_(rise=1.0, lunge=-0.4), s_(lunge=1.0, mouth=True), s_(rise=0.2, lunge=-0.6, squint=True), s_(rise=1.4, lunge=-0.6, mouth=True), s_(lunge=0.6),
            s_(view='front'), s_(view='front', sway=1.0, rise=0.2), s_(view='back'), s_(view='back', sway=1.0, rise=0.2)]


# ------------------------------------------------------------------ the species and forms
GEODE = dict(cx=21.0, cy=38.0, shell=(8.0, 5.4), legs=(-6.0, -3.0, 0.0, 3.0), flegs=(-1.0, 1.5, 3.5), leg_w=1.4, claw=3.2, rough=True, crystal_w=3.0,
             crystals=((-3.0, -4.0, 5.0, 105), (0.0, -5.0, 7.0, 88), (3.0, -4.0, 4.6, 70), (-5.5, -2.5, 3.6, 130)),
             fcrystals=((-3.4, -3.4, 5.0, 112), (0.0, -4.4, 7.4, 90), (3.4, -3.4, 5.0, 68)))
STALK = dict(cx=22.0, cy=39.0, shell=(8.0, 4.4), legs=(-6.0, -3.0, 0.0, 3.0), flegs=(-1.0, 1.0, 3.0), leg_w=1.2, claw=3.0, crystal_w=2.4, tail=True,
             crystals=((-3.0, -3.0, 3.6, 110), (1.0, -3.6, 4.0, 85)), fcrystals=((-3.0, -3.0, 3.6, 115), (3.0, -3.0, 3.6, 65)))

BEETLE_FORMS = [
    {'name': 'common', 'body': 'coal', 'first': 1, 'shield': 'rust', 'shield_first': 1, 'glow': 'fire', 'glow_first': 2, 'horn': 'basalt', 'horn_first': 3, 'leg': 'coal', 'leg_first': 1, 'eye': ('fire', 4)},
    {'name': 'Wildmark', 'body': 'ink', 'first': 1, 'shield': 'leather', 'shield_first': 1, 'glow': 'magic_gold', 'glow_first': 1, 'horn': 'ink', 'horn_first': 2, 'leg': 'ink', 'leg_first': 1, 'eye': ('fire', 4)},
    {'name': 'Pale', 'body': 'cloth_white', 'first': 2, 'shield': 'cloth_pink', 'shield_first': 2, 'glow': 'cloth_pink', 'glow_first': 2, 'horn': 'marble', 'horn_first': 2, 'leg': 'stone', 'leg_first': 3, 'eye': ('petal_red', 1)},
    {'name': 'Storm', 'body': 'cloth_navy', 'first': 1, 'shield': 'adamant', 'shield_first': 2, 'glow': 'petal_yellow', 'glow_first': 2, 'horn': 'petal_yellow', 'horn_first': 2, 'leg': 'cloth_navy', 'leg_first': 1, 'eye': ('petal_yellow', 4)},
    {'name': 'Gilded', 'body': 'gold', 'first': 2, 'shield': 'brass', 'shield_first': 2, 'glow': 'petal_white', 'glow_first': 2, 'horn': 'petal_white', 'horn_first': 2, 'leg': 'brass', 'leg_first': 1, 'eye': ('ink', 0)},
]
MOTH_FORMS = [
    {'name': 'common', 'body': 'petal_white', 'first': 2, 'wing': 'petal_white', 'wing_first': 1, 'spot': 'petal_violet', 'spot_first': 2, 'leg': 'crystal_violet', 'leg_first': 1, 'eye': ('ink', 1)},
    {'name': 'Wildmark', 'body': 'neutral', 'first': 5, 'wing': 'neutral', 'wing_first': 5, 'spot': 'cloth_orange', 'spot_first': 2, 'leg': 'ash', 'leg_first': 4, 'eye': ('ink', 1)},
    {'name': 'Dusk', 'body': 'obsidian', 'first': 2, 'wing': 'obsidian', 'wing_first': 1, 'spot': 'magic_green', 'spot_first': 2, 'leg': 'ink', 'leg_first': 2, 'eye': ('petal_yellow', 2)},
    {'name': 'Frost', 'body': 'ice', 'first': 2, 'wing': 'ice', 'wing_first': 2, 'spot': 'water', 'spot_first': 3, 'leg': 'water', 'leg_first': 2, 'eye': ('cloth_navy', 0)},
    {'name': 'Gilded', 'body': 'gold', 'first': 2, 'wing': 'gold', 'wing_first': 2, 'spot': 'petal_white', 'spot_first': 2, 'leg': 'brass', 'leg_first': 1, 'eye': ('ink', 0)},
]
GEODE_FORMS = [
    {'name': 'common', 'body': 'stone', 'first': 2, 'belly': 'marble', 'belly_first': 1, 'claw': 'stone', 'claw_first': 2, 'leg': 'stone', 'leg_first': 1, 'crystal': 'crystal_violet', 'crystal_first': 2, 'eye': ('ink', 1)},
    {'name': 'Wildmark', 'body': 'stone_warm', 'first': 1, 'belly': 'marble', 'belly_first': 1, 'claw': 'stone_warm', 'claw_first': 1, 'leg': 'stone_warm', 'leg_first': 0, 'crystal': 'crystal_pink', 'crystal_first': 2, 'eye': ('ink', 1)},
    {'name': 'Dusk', 'body': 'obsidian', 'first': 2, 'belly': 'ui_slate', 'belly_first': 2, 'claw': 'obsidian', 'claw_first': 2, 'leg': 'ink', 'leg_first': 2, 'crystal': 'leaf', 'crystal_first': 3, 'eye': ('petal_yellow', 2)},
    {'name': 'Bloom', 'body': 'cloth_pink', 'first': 1, 'belly': 'fur_cream', 'belly_first': 2, 'claw': 'cloth_pink', 'claw_first': 1, 'leg': 'berry', 'leg_first': 2, 'crystal': 'leaf', 'crystal_first': 2, 'eye': ('ink', 1)},
    {'name': 'Gilded', 'body': 'gold', 'first': 2, 'belly': 'petal_yellow', 'belly_first': 2, 'claw': 'gold', 'claw_first': 2, 'leg': 'brass', 'leg_first': 1, 'crystal': 'petal_white', 'crystal_first': 2, 'eye': ('ink', 0)},
]
STALK_FORMS = [{'name': 'enemy', 'body': 'adamant', 'first': 0, 'belly': 'cloth_navy', 'belly_first': 2, 'claw': 'adamant', 'claw_first': 1, 'leg': 'ink', 'leg_first': 2,
                'crystal': 'magic_teal', 'crystal_first': 2, 'eye': ('magic_teal', 4)}]
SERP_FORMS = [
    {'name': 'common', 'body': 'water_teal', 'first': 3, 'belly': 'magic_teal', 'belly_first': 3, 'pat': 'magic_pink', 'pat_first': 2, 'horn': 'salt', 'horn_first': 2, 'eye': ('petal_yellow', 3)},
    {'name': 'Wildmark', 'body': 'water', 'first': 3, 'belly': 'magic_teal', 'belly_first': 3, 'pat': 'cloth_navy', 'pat_first': 1, 'horn': 'salt', 'horn_first': 2, 'eye': ('petal_yellow', 3)},
    {'name': 'Dusk', 'body': 'obsidian', 'first': 2, 'belly': 'ui_slate', 'belly_first': 2, 'pat': 'clay', 'pat_first': 3, 'horn': 'clay', 'horn_first': 3, 'eye': ('petal_yellow', 2)},
    {'name': 'Bloom', 'body': 'cloth_pink', 'first': 1, 'belly': 'fur_cream', 'belly_first': 2, 'pat': 'leaf', 'pat_first': 2, 'horn': 'fur_cream', 'horn_first': 2, 'eye': ('ink', 0)},
    {'name': 'Gilded', 'body': 'gold', 'first': 2, 'belly': 'petal_yellow', 'belly_first': 3, 'pat': 'brass', 'pat_first': 1, 'horn': 'petal_white', 'horn_first': 2, 'eye': ('ink', 0)},
]
SPECIES = {'furnace_beetle': (BEETLE_FORMS, lambda f, k: beetle_frames(f, k), 'volcanic'), 'prism_moth': (MOTH_FORMS, lambda f, k: moth_frames(f, k), 'crystal'),
           'geode_crab': (GEODE_FORMS, lambda f, k: crab_frames(f, GEODE, k), 'crystal'), 'foe_shardstalker': (STALK_FORMS, lambda f, k: crab_frames(f, STALK, k), 'crystal'),
           'gem_serpent': (SERP_FORMS, lambda f, k: serpent_frames(f, k), 'crystal')}


def rows(sid, k=1.0):
    forms, fn, _ = SPECIES[sid]; return [fn(f, k) for f in forms]


if __name__ == '__main__':
    import sys
    for sid in (sys.argv[1:] or SPECIES):
        rs = rows(sid); preview(sid, rs, SPECIES[sid][0], SPECIES[sid][2]); summary(sid, rs)
