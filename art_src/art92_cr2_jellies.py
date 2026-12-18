# 0.92.0 (cr2): the Tidelands' floaters: the Reef Jelly (Saltwind Coast, 32 px), the Lantern Jelly (Mirefen, 48 px) and the Tide Mother
# (the coast's boss, 96 px). All three hover: the game lifts them 7 px over their shadow and bobs them, so nothing is drawn below row S-3.
# REEF JELLY: a tall rounded BELL like a thimble, pink and spotted, hanging in the air; its rim scalloped; from under the middle of the bell
#   hang FOUR long frilly ribbons, from the rim EIGHT thin tentacles longer than the bell is tall, evenly spaced, trailing and swaying,
#   every one rooted in the bell; two small eyes on the front of the bell. No lantern. No legs.
# LANTERN JELLY: a round BELL like an open umbrella with a frilled rim; inside it, low in its middle, a glowing yellow LANTERN that shows
#   below the rim; round the lantern FOUR short frilly arms; from the rim EIGHT long thin tentacles, evenly spaced, trailing and swaying;
#   two small dark eyes on the front of the bell. It glows as it drifts over the water at night (the lantern is drawn bright).
# THE TIDE MOTHER: a nautilus old enough to have a reef on her shell, guarding her clutch. A great SPIRAL SHELL standing on edge, higher
#   than long: cream with rust-brown tiger STRIPES fanning out from the centre of the coil over the top and back, fading toward the
#   opening, the centre of the coil a dark whorl; barnacles and a sprig of pink coral on her crown. The opening faces forward and down,
#   covered by a leathery spotted HOOD; under it a soft head with a huge EYE (pale, gold-ringed, a dark slot of a pupil) and EIGHT arms
#   spreading forward and down, thick at the root, each curling up at its tip, paler underneath. Her CLUTCH of five pearls lies cradled
#   in her two middle arms. Two arms rise high to strike: that is her telegraph.
# Frames as Creature reads them: 0-1 idle, 2-5 the swim (the bell pulses), 6 wind-up, 7 strike, 8 hurt, 9 deep wind-up,
# 10 follow-through, 11-12 toward you, 13-14 away. Side frames face right.
from art92_cr2_rig import *
from art92_cr2_serpents import body_tube                    # 0.92.0: smooth tube light with a pale underside, for her arms


def wavy(p0, length, ang, amp, phase, n=8, curl=0.0):
    """A tentacle from p0, hanging along angle ang (radians from straight down; + swings back to the left), swaying (amp, phase); curl
    bends its tip."""
    pts = []
    for i, t in enumerate(np.linspace(0, 1, n)):
        a = ang + curl * t * t
        x = p0[0] - math.sin(a) * length * t + amp * math.sin(phase + t * 4.2) * t
        y = p0[1] + math.cos(a) * length * t
        pts.append((x, y))
    return pts


def jelly(f, P, k=1.0, pulse=0.0, lean=0.0, trail=0.0, phase=0.0, squint=False, lash=0.0, crumple=0.0, view='side'):
    """pulse: the bell's beat (-1 contracted: tall and narrow .. +1 open: wide and short); lean: the bell tips toward where it goes;
    trail: the tentacles stream back (moving); lash: they whip forward (the sting); crumple: hurt."""
    S = P['S']; G = S - 3; c = SC(S, k, 3)
    bd = c.mat(f['bell'], 4, f.get('first')); rimm = c.mat(f.get('rim', f['bell']), 2, f.get('rim_first', ramp_len(f.get('rim', f['bell'])) - 3))
    W = P['w'] * (1 + 0.12 * pulse - 0.1 * crumple); H = P['h'] * (1 - 0.12 * pulse + 0.06 * crumple)
    cx = S / 2.0 + P.get('dx', 0.0) + lean * 0.6; top = G - P['hang'] - H - P.get('lift', 0.0)
    rim_y = top + H
    tc = [PAL.col(f['tent'], f.get('tent_step', 2)), PAL.col(f['tent'], f.get('tent_step', 2) + 1)]
    # the tentacles: eight from round the rim, spread across the bell's width as it is seen; the far ones darker, drawn first
    nt = P['tents']
    for i in range(nt):
        u = (i + 0.5) / nt * 2 - 1                                         # -1 .. 1 across the rim
        far = (i % 2 == 1)
        x0 = cx + u * W * P.get('tent_root', 0.82); y0 = rim_y - 0.4 + abs(u) * 0.2
        ang = 0.25 * trail + P.get('spread', 0.35) * u * (1 + crumple) - 0.55 * lash
        ln = P['tent_len'] * (0.85 + 0.15 * math.cos(i * 1.7)) * (1 - 0.15 * crumple)
        pts = wavy((x0, y0), ln, ang, 0.9 + trail * 0.6, phase + i * 0.9, n=8, curl=0.4 * u)
        pts = [(x, min(y, G - 0.6)) for (x, y) in pts]
        c.thin_line(pts, tc[0] if far else tc[1], w=1)
    # the oral arms (frilly ribbons) under the middle, or the lantern and its short arms
    am = c.mat(f['arms'], 2, f.get('arms_first', ramp_len(f['arms']) - 3))
    for j, s_ in enumerate((-1, -0.35, 0.35, 1) if not P.get('thin_arms') else (-1, 1)):
        ax = cx + s_ * W * P.get('arm_spread', 0.28); L = P['arm_len'] * (1 - 0.2 * crumple)
        pts = wavy((ax, rim_y - 1.0), L, 0.2 * trail - 0.4 * lash + s_ * 0.16, 0.8, phase + j * 1.3, n=6)
        pts = [(x, min(y, G - 0.8)) for (x, y) in pts]
        if P.get('thin_arms'):                                            # small: the frilly ribbons are pale lines, a gap between each
            c.thin_line(pts, PAL.col(f['arms'], f.get('arms_first', ramp_len(f['arms']) - 3) + (1 if j % 2 else 0)), w=1)
        else:
            limb(c, pts, [P['arm_w'], P['arm_w'] * 0.9, P['arm_w'], P['arm_w'] * 0.8, P['arm_w'] * 0.9, 0.9], am)
    if P.get('lantern'):
        lt = c.mat(f['lantern'], 3, f.get('lantern_first', ramp_len(f['lantern']) - 4))
        ly = rim_y + P['lantern'] * 0.5 - 0.6
        c.sphere(c.ellipse(cx, ly, P['lantern'] * 0.8, P['lantern']), lt, cx - 1, ly - 1.4, P['lantern'] * 1.2, P['lantern'] * 1.4, amb=0.6)
    # the bell: a dome lit from the top left, a lighter frilled or scalloped rim, its spots
    bell = c.ellipse(cx, rim_y, W, H) & c.rect(0, 0, S, rim_y + 0.6)
    if P.get('tall'):
        bell = (c.ellipse(cx, top + H * 0.62, W * 0.92, H * 0.62) | c.rect(cx - W, top + H * 0.6, cx + W, rim_y + 0.6)) & c.rect(0, 0, S, rim_y + 0.6)
    scal = c.blank(); n_s = P['scallops']
    for i in range(n_s):
        x = cx - W + (i + 0.5) * (2 * W) / n_s; scal |= c.ellipse(x, rim_y + 0.2, W / n_s + 0.2, 1.3)
    c.sphere(bell, bd, cx - W * 0.45, top + H * 0.15, W * 1.3, H * 1.5, amb=0.28)
    c.fill(scal & ~bell, rimm, 0.6)
    c.fill(scal & bell & c.rect(0, rim_y - 0.8, S, S), rimm, 0.5)
    if f.get("spots") and W * c.k >= 4.0:                                # (not on a runt's tiny bell: they would be single specks)
        sp = c.mat(f['spots'], 1, f.get('spot_first', 1))
        for (dx, dy, r) in P['spots']: c.fill(c.ellipse(cx + dx * W, top + dy * H, r, r * 0.85) & bell, sp, 0.55)
    if P.get('lantern'):                                                   # the lantern's glow seen through the bell, low in its middle
        lt2 = c.mat(f['lantern'], 2, ramp_len(f['lantern']) - 3)
        c.fill(c.ellipse(cx, rim_y - H * 0.25, W * 0.32, H * 0.3) & bell, lt2, 0.5)
    if f.get('crest'):
        cr = c.mat(f['crest'], 2)
        for dx in (-0.4, 0.0, 0.4):
            x = cx + dx * W; y = top + H * (1 - math.sqrt(max(0.0, 1 - dx * dx))) * 0.9
            c.face(c.poly([(x - 1.2, y + 1.4), (x, y - 2.2), (x + 1.2, y + 1.4)]), cr, (-0.5, -0.7, 0.5), amb=0.4)
    if f.get('horns'):
        hn = c.mat(f['horns'], 2)
        for s_ in (-1, 1): c.face(c.poly([(cx + s_ * W * 0.35 - 1, top + H * 0.15), (cx + s_ * W * 0.45, top - 2.4), (cx + s_ * W * 0.35 + 1, top + H * 0.2)]), hn, (-0.5, -0.5, 0.7), amb=0.5)
    if view != 'back':                                                     # two small eyes on the front of the bell
        ex = cx + (P['eye_dx'] if view == 'side' else 0.0); ey = top + H * 0.55
        for s_ in (-1, 1):
            x = ex + s_ * P['eye_gap'] - (1 if s_ < 0 else 0)
            if squint: c.put(x, ey + 0.6, PAL.col('ink', 1)); c.put(x + s_, ey + 0.6, PAL.col('ink', 1))
            elif c.k < 1.0:                                                # a runt: still two pixels tall, so each eye stays one mark and not a speck
                ox, oy = c.cells(int(math.floor(x)), int(math.floor(ey)))[0]
                for d_ in (0, 1): Canvas.put(c, ox, oy + d_, PAL.col(*f['eye']))
            else: c.put(x, ey, PAL.col(*f['eye'])); c.put(x, ey + 1, PAL.col(*f['eye']))
    return finish(c)


def jelly_frames(f, P, k=1.0):
    J = lambda **kw: jelly(f, P, k, **kw)
    return [J(phase=0.0), J(pulse=0.4, phase=0.8),
            J(pulse=-0.8, lean=0.8, trail=0.6, phase=0.0), J(pulse=0.0, lean=1.0, trail=1.0, phase=1.2), J(pulse=0.9, lean=0.8, trail=0.8, phase=2.4), J(pulse=0.2, lean=0.6, trail=1.0, phase=3.6),
            J(pulse=0.8, lean=-1.0, trail=-0.4, phase=0.5),                     # 6 wind-up: the bell opens wide, drawing back
            J(pulse=-1.0, lean=2.0, lash=1.0, phase=1.0),                       # 7 strike: it snaps shut and lashes its tentacles forward
            J(pulse=0.3, lean=-1.4, crumple=1.0, squint=True, phase=2.0),        # 8 hurt: crumples
            J(pulse=1.0, lean=-1.6, trail=-0.6, phase=0.9),                     # 9 deep wind-up
            J(pulse=-0.4, lean=1.0, lash=0.5, phase=1.6),                       # 10 follow-through
            J(view='front', phase=0.0), J(view='front', pulse=0.5, phase=1.5), J(view='back', phase=0.0), J(view='back', pulse=0.5, phase=1.5)]


# ------------------------------------------------------------------ the tide mother
def stripes_fan(c, cx, cy, R, mask, mat, n=7, start=-2.6, end=1.4, width=0.2, fade_from=0.6):
    """Tiger stripes fanning out from the coil's centre over the top and back of the shell, fading toward the opening (the light end)."""
    yy, xx = np.mgrid[0:c.h, 0:c.w]; X = (xx + 0.5 - c.X(cx)) / (R * c.k); Y = (yy + 0.5 - c.Y(cy)) / (R * c.k)
    ang = np.arctan2(Y, X); rad = np.sqrt(X * X + Y * Y)
    out = np.zeros((c.h, c.w), bool)
    for i in range(n):
        a0 = start + (end - start) * (i + 0.5) / n
        da = np.angle(np.exp(1j * (ang - a0 - rad * 0.55)))                     # the stripes curl with the coil
        w = width * (1.0 - 0.5 * i / n)
        out |= (np.abs(da) < w) & (rad > 0.28) & (rad < 0.97)
    out &= mask
    return out


def mother(f, P, k=1.0, arms=0.0, raise_=0.0, hood=0.0, squint=False, lean=0.0, phase=0.0, slam=0.0, view='side', curl=0.0):
    """arms: how far the arms spread (0 resting .. 1 spread); raise_: the two striking arms raised (the telegraph, 0..1.4); slam: they come
    down in front (the strike); hood: the hood drawn down over the eye (hurt); lean: the shell rocks (+ forward)."""
    S = 96; G = 93; layers = []
    R = P['R']; scx = 40.0 + lean * 0.8; scy = G - P['hang'] - R * 1.05
    def mats(c):
        return (c.mat(f['shell'], 4, f.get('shell_first')), c.mat(f['stripe'], 2, f.get('stripe_first', 1)), c.mat(f['skin'], 3, f.get('skin_first')),
                c.mat(f['under'], 2, f.get('under_first', ramp_len(f['under']) - 3)), c.mat(f['hood'], 3, f.get('hood_first')))
    hx0 = scx + R * 0.72; hy0 = scy + R * 0.38                                   # where the animal comes out: the shell's opening, forward and down
    def arm(c, sk, un, root, ln, ang, w0, crl, front=False):
        pts = []; N = 24; ts = np.linspace(0, 1, N)
        x, y = root
        for i, t in enumerate(ts):                                   # walk along the arm, turning as it curls, so its length stays true
            if i:
                a = ang + crl * t ** 2.2; x += math.cos(a) * ln / (N - 1); y += math.sin(a) * ln / (N - 1)
            pts.append((x, y))
        rs = [(w0 * (1 - 0.75 * t) + 0.9) * 0.5 for t in ts]
        pts = [(px, min(py, G - 0.8 - r_)) for (px, py), r_ in zip(pts, rs)]
        m = body_tube(c, pts, rs, sk, belly=un if front else None, belly_k=0.4)    # thick at the root, paler underneath
        if not front: c.add(m, -0.2)
        return pts
    # 1. the far arms and the shell's far side
    c0 = SC(S, k, 2); sh, st, sk, un, hd = mats(c0)
    if view == 'side':
        for j, a in enumerate((0.55, 0.85)):
            arm(c0, sk, un, (hx0 + 1.0, hy0 + 2.0), P['arm_len'] * (0.85 + 0.15 * arms), a - 0.25 * arms, P['arm_w'] * 0.8, -1.6 - curl, front=False)
    layers.append(flat(c0))
    # 2. the shell: a spiral on edge, tiger-striped over the top and back, the coil's centre a dark whorl; barnacles, a sprig of coral
    c1 = SC(S, k, 3); sh, st, sk, un, hd = mats(c1)
    if view == 'side':
        shell = c1.ellipse(scx, scy, R, R * 1.05)
        c1.sphere(shell, sh, scx - R * 0.45, scy - R * 0.7, R * 1.4, R * 1.4, amb=0.22)
        c1.fill(stripes_fan(c1, scx, scy, R, shell, st), st, 0.5)
        # the whorl: a darker spiral groove into the centre
        sp = []
        for t in np.linspace(0, 1, 40):
            th = -0.4 + t * 2.4 * math.pi; r = R * (0.62 - 0.52 * t)
            sp.append((scx - R * 0.08 + r * math.cos(th), scy + r * math.sin(th)))
        for i in range(len(sp) - 1):
            mm = seg_mask(c1, sp[i], sp[i + 1], 2.0) & shell
            c1.add(mm, -0.3)
        c1.fill(c1.ellipse(scx - R * 0.08, scy, R * 0.12, R * 0.12), st, 0.15)
    elif view == 'front':
        shell = c1.ellipse(48.0, scy, R * 0.55, R * 1.05)
        c1.sphere(shell, sh, 48 - R * 0.3, scy - R * 0.8, R * 0.8, R * 1.4, amb=0.22)
        c1.fill(stripes_fan(c1, 48.0, scy + R * 0.4, R * 1.1, shell & c1.rect(0, 0, S, scy), st, n=5, start=-2.8, end=-0.3, width=0.12), st, 0.5)
    else:
        shell = c1.ellipse(48.0, scy, R * 0.62, R * 1.05)
        c1.sphere(shell, sh, 48 - R * 0.3, scy - R * 0.8, R * 0.9, R * 1.4, amb=0.22)
        c1.fill(stripes_fan(c1, 48.0, scy + R * 0.5, R * 1.2, shell, st, n=6, start=-3.0, end=0.0, width=0.12), st, 0.5)
    top_x = scx if view == 'side' else 48.0; top_y = scy - R * 1.05
    bm = c1.mat(f.get('barnacle', 'stone'), 2, f.get('barnacle_first', 2))
    for (dx, dy, r) in ((-0.4, 0.12, 1.6), (-0.15, 0.0, 1.8), (0.3, 0.08, 1.4)):
        bx, by = top_x + dx * R, top_y + dy * R + 1.0
        c1.sphere(c1.ellipse(bx, by, r, r * 0.8), bm, bx - 0.6, by - 0.8, r + 0.6, r + 0.6, amb=0.35)
        c1.put(bx, by - 0.2, PAL.col(f.get('barnacle', 'stone'), 0))
    co = c1.mat(f['coral'], 3, f.get('coral_first', 1))
    cbx = top_x + (0.05 * R if view == 'side' else 0.0); cby = top_y + 1.2
    for (x0, y0, x1, y1) in ((0, 0, 0.4, -7.0), (0.2, -3.2, 3.4, -6.0), (0.2, -4.8, -2.6, -8.6), (2.4, -5.4, 3.0, -9.0)):
        limb(c1, [(cbx + x0, cby + y0), (cbx + x1, cby + y1)], [1.6, 1.2], co)
    layers.append(flat(c1))
    # 3. the hood over the opening, the head and its huge eye, the near arms; the clutch of pearls cradled in the middle arms
    c2 = SC(S, k, 4); sh, st, sk, un, hd = mats(c2)
    if view == 'side':
        hoodm = c2.ellipse(hx0 + 1.0, hy0 - R * 0.28 + hood * 2.0, R * 0.48, R * 0.42 + hood * 1.6) & ~c2.ellipse(scx - 2.0, scy, R * 0.98, R * 1.03)
        hoodm |= c2.ellipse(hx0 - 1.0, hy0 - R * 0.4 + hood * 2.0, R * 0.36, R * 0.36)
        c2.sphere(hoodm, hd, hx0 - 2, hy0 - R * 0.8, R * 0.7, R * 0.7, amb=0.3)
        for (dx, dy) in ((-2.0, -4.0), (2.4, -6.0), (4.0, -1.6), (-4.6, -7.4)):
            c2.fill(c2.ellipse(hx0 + dx, hy0 - R * 0.28 + dy * 0.5 + hood * 2, 1.2, 1.0) & hoodm, hd, 0.15)           # the hood's spots
        head = c2.ellipse(hx0 + 3.0, hy0 + 3.4, R * 0.36, R * 0.3)
        c2.sphere(head, sk, hx0 + 1, hy0 + 1, R * 0.5, R * 0.45, amb=0.3)
        ex, ey = hx0 + 2.6, hy0 + 2.4
        er = 3.2
        if not squint and hood < 0.6:
            c2.fill(c2.ellipse(ex, ey, er, er * 0.9), c2.mat(f['iris'], 2, f.get('iris_first', 2)), 0.6)             # the gold ring
            c2.fill(c2.ellipse(ex, ey, er - 1.0, er * 0.9 - 1.0), c2.mat('salt', 2, 2), 0.7)                          # the pale eye
            c2.fill(c2.rect(ex - 1.6, ey - 0.5, ex + 1.6, ey + 0.6), c2.mat('ink', 1, 0), 0.2)                       # the slot of a pupil
        else:
            c2.fill(c2.rect(ex - 2.4, ey - 0.2, ex + 2.4, ey + 0.8), c2.mat('ink', 1, 0), 0.2)
        # the near arms: thick at the root, spreading forward and down along the ground, their tips curling up
        roots = (hx0 + 2.0, hy0 + 6.0)
        angs = (0.95, 0.52, 0.12, 1.32)                                   # spreading forward and down to the ground
        tips = []
        for j, a in enumerate(angs):
            ln = P['arm_len'] * (1.0 - 0.08 * j) * (0.9 + 0.1 * arms)
            if j in (1, 2) and (raise_ > 0 or slam > 0):                    # the two striking arms: raised high, or brought down in front
                a2 = -1.3 * raise_ + slam * 0.55 + (0.12 if j == 2 else -0.05)
                tips.append(arm(c2, sk, un, roots, ln * (1.0 + 0.15 * slam), a2, P['arm_w'], -0.9 if raise_ > 0 else -0.6, front=True))
            else:
                tips.append(arm(c2, sk, un, roots, ln * (0.8 if j == 3 else 1.0), a - 0.12 * arms, P['arm_w'] * (1.0 - 0.08 * j), -0.55 - 0.6 * curl, front=True))
        # the clutch: five pearls cradled in the curl of her lowest arms, touching them (nothing lies loose: she bobs as she hovers)
        pm = c2.mat(f['pearl'], 2, f.get('pearl_first', 2))
        if raise_ <= 0 and slam <= 0:
            bx_, by_ = tips[1][14]; bx_ += 0.6; by_ = min(by_ + 2.2, G - 2.0)
            for (dx, dy) in ((0, 0), (2.6, 0.3), (5.0, 0.6), (1.3, -2.2), (3.8, -1.9)):
                c2.sphere(c2.ellipse(bx_ + dx, by_ + dy, 1.5, 1.4), pm, bx_ + dx - 0.6, by_ + dy - 0.8, 1.9, 1.9, amb=0.45)
    else:
        mid = 48.0
        for s_ in (-1, 1):
            for j in range(4):
                a = math.pi / 2 + s_ * (0.35 + 0.32 * j + 0.15 * arms)
                ln = P['arm_len'] * (0.7 - 0.08 * j)
                if view == 'front' and j == 0 and raise_ > 0: a = math.pi / 2 + s_ * 2.4
                arm(c2, sk, un, (mid + s_ * 2.0, scy + R * 0.7), ln, a, P['arm_w'] * 0.85, -s_ * 1.4, front=(view == 'front'))
        if view == 'front':
            hoodm = c2.ellipse(mid, scy + R * 0.32 + hood * 2, R * 0.5, R * 0.36)
            c2.sphere(hoodm, hd, mid - 3, scy, R * 0.7, R * 0.7, amb=0.3)
            for s_ in (-1, 1):
                ex, ey = mid + s_ * R * 0.42, scy + R * 0.62
                c2.fill(c2.ellipse(ex, ey, 2.6, 2.4), c2.mat(f['iris'], 2, f.get('iris_first', 2)), 0.6)
                c2.fill(c2.ellipse(ex, ey, 1.6, 1.4), c2.mat('salt', 2, 2), 0.7)
                c2.fill(c2.rect(ex - 1.2, ey - 0.4, ex + 1.2, ey + 0.5), c2.mat('ink', 1, 0), 0.2)
            pm = c2.mat(f['pearl'], 2, f.get('pearl_first', 2))
            for dx in (-4, -2, 0, 2, 4): c2.sphere(c2.ellipse(mid + dx, G - 2.2 - (1.4 if dx in (-2, 2) else 0), 1.3, 1.2), pm, mid + dx - 0.5, G - 3.4, 1.8, 1.8, amb=0.45)
    if f.get('horns'):
        hn = c2.mat(f['horns'], 2)
        for dx in ((-0.25, 0.2) if view == 'side' else (-0.3, 0.3)):
            x = top_x + dx * R; c2.face(c2.poly([(x - 1.4, top_y + 2.0), (x - 0.4, top_y - 4.0), (x + 1.4, top_y + 2.0)]), hn, (-0.5, -0.5, 0.7), amb=0.5)
    if f.get('crest'):
        cr = c2.mat(f['crest'], 2)
        for dx in (-0.55, -0.3):
            x = top_x + dx * R; y = top_y + R * (1 - math.sqrt(max(0, 1 - dx * dx))) + 0.6
            c2.face(c2.poly([(x - 1.4, y + 1.6), (x - 0.4, y - 3.2), (x + 1.4, y + 1.6)]), cr, (-0.5, -0.7, 0.5), amb=0.4)
    layers.append(flat(c2))
    return compose(layers)


def mother_frames(f, P, k=1.0):
    M = lambda **kw: mother(f, P, k, **kw)
    return [M(), M(arms=0.3, curl=0.3),
            M(arms=0.6, lean=0.6, curl=0.2), M(arms=0.2, lean=0.2, curl=0.5), M(arms=0.7, lean=0.6, curl=0.1), M(arms=0.3, lean=0.2, curl=0.4),
            M(raise_=0.7, lean=-0.6, arms=0.5),                                  # 6 wind-up: two arms rise
            M(slam=1.0, lean=1.2, arms=0.8),                                     # 7 strike: they come down in front
            M(hood=1.0, squint=True, lean=-1.0, arms=-0.4, curl=0.8),             # 8 hurt: the hood drawn down, arms curled in
            M(raise_=1.3, lean=-1.2, arms=0.8),                                  # 9 deep wind-up: the arms high, the telegraph
            M(slam=0.6, lean=0.6, arms=0.6),                                     # 10 follow-through
            M(view='front'), M(view='front', arms=0.4), M(view='back'), M(view='back', arms=0.4)]


# ------------------------------------------------------------------ the species
REEF = dict(tent_root=1.0, S=32, w=4.6, h=7.0, hang=12.0, tall=True, tents=4, spread=0.7, tent_len=11.0, arm_len=8.0, arm_w=1.2, thin_arms=True, arm_spread=0.26, scallops=4, eye_gap=1.6, eye_dx=1.2,
            spots=((-0.4, 0.3, 0.9), (0.35, 0.5, 0.8), (-0.1, 0.72, 0.7)))
LANTERN = dict(S=48, w=8.6, h=6.6, hang=15.0, tents=8, tent_len=14.0, arm_len=5.0, arm_w=1.6, scallops=6, eye_gap=2.0, eye_dx=2.4, lantern=2.6,
               spots=((-0.45, 0.45, 1.0), (0.4, 0.4, 1.0)))
TIDE_MOTHER = dict(R=21.0, hang=8.0, arm_len=28.0, arm_w=4.4)

REEF_FORMS = [
    {'name': 'common', 'bell': 'leaf_blossom', 'first': 2, 'rim': 'leaf_blossom', 'rim_first': 4, 'tent': 'leaf_blossom', 'tent_step': 0, 'arms': 'leaf_blossom', 'arms_first': 0, 'spots': 'leaf_blossom', 'spot_first': 1, 'eye': ('ink', 0)},
    {'name': 'Wildmark', 'bell': 'berry', 'first': 1, 'rim': 'cloth_pink', 'tent': 'berry', 'tent_step': 0, 'arms': 'berry', 'arms_first': 0, 'spots': 'leaf_red', 'spot_first': 0, 'eye': ('ink', 0)},
    {'name': 'Dusk', 'bell': 'obsidian', 'first': 1, 'rim': 'petal_violet', 'tent': 'leaf', 'tent_step': 0, 'arms': 'leaf', 'arms_first': 0, 'spots': 'leaf', 'spot_first': 2, 'eye': ('petal_yellow', 2)},
    {'name': 'Bloom', 'bell': 'leaf_blossom', 'first': 3, 'rim': 'fur_cream', 'tent': 'leaf', 'tent_step': 1, 'arms': 'leaf', 'arms_first': 1, 'spots': 'leaf', 'spot_first': 2, 'eye': ('ink', 0), 'crest': 'leaf'},
    {'name': 'Gilded', 'bell': 'gold', 'first': 2, 'rim': 'salt', 'tent': 'brass', 'tent_step': 0, 'arms': 'brass', 'arms_first': 1, 'spots': 'brass', 'spot_first': 1, 'eye': ('ink', 0), 'horns': 'marble'},
]
LANTERN_FORMS = [
    {'name': 'common', 'bell': 'water_teal', 'first': 4, 'rim': 'foam', 'tent': 'water_teal', 'tent_step': 1, 'arms': 'magic_teal', 'lantern': 'fire', 'eye': ('ink', 0)},
    {'name': 'Wildmark', 'bell': 'water_teal', 'first': 2, 'rim': 'leaf_teal', 'tent': 'water_teal', 'tent_step': 0, 'arms': 'leaf_teal', 'lantern': 'fire', 'eye': ('ink', 0), 'spots': 'cloth_teal', 'spot_first': 0},
    {'name': 'Dusk', 'bell': 'obsidian', 'first': 1, 'rim': 'petal_blue', 'tent': 'petal_blue', 'tent_step': 0, 'arms': 'petal_blue', 'lantern': 'magic_pink', 'eye': ('petal_yellow', 2)},
    {'name': 'Frost', 'bell': 'ice', 'first': 0, 'rim': 'foam', 'tent': 'ice', 'tent_step': 0, 'arms': 'snow', 'lantern': 'magic_blue', 'eye': ('cloth_navy', 0), 'crest': 'crystal_blue'},
    {'name': 'Gilded', 'bell': 'gold', 'first': 2, 'rim': 'salt', 'tent': 'brass', 'tent_step': 0, 'arms': 'petal_yellow', 'lantern': 'magic_gold', 'eye': ('ink', 0), 'horns': 'marble'},
]
MOTHER_FORMS = [
    {'name': 'common', 'shell': 'fur_cream', 'shell_first': 1, 'stripe': 'rust', 'stripe_first': 1, 'skin': 'water', 'skin_first': 3, 'under': 'snow', 'hood': 'water', 'hood_first': 1,
     'iris': 'gold', 'iris_first': 3, 'coral': 'cloth_pink', 'coral_first': 1, 'pearl': 'petal_white', 'barnacle': 'stone'},
    {'name': 'Wildmark', 'shell': 'sand', 'shell_first': 3, 'stripe': 'bark', 'stripe_first': 1, 'skin': 'cloth_blue', 'skin_first': 1, 'under': 'snow', 'hood': 'cloth_navy', 'hood_first': 1,
     'iris': 'gold', 'iris_first': 3, 'coral': 'magic_green', 'coral_first': 1, 'pearl': 'petal_white', 'barnacle': 'stone'},
    {'name': 'Dusk', 'shell': 'cloth_purple', 'shell_first': 1, 'stripe': 'obsidian', 'stripe_first': 1, 'skin': 'obsidian', 'skin_first': 1, 'under': 'ui_slate', 'hood': 'obsidian', 'hood_first': 0,
     'iris': 'petal_yellow', 'iris_first': 2, 'coral': 'petal_blue', 'coral_first': 1, 'pearl': 'magic_violet', 'barnacle': 'ui_slate'},
    {'name': 'Bloom', 'shell': 'leaf_blossom', 'shell_first': 3, 'stripe': 'cloth_pink', 'stripe_first': 1, 'skin': 'cloth_purple', 'skin_first': 2, 'under': 'fur_cream', 'hood': 'cloth_purple', 'hood_first': 1,
     'iris': 'gold', 'iris_first': 3, 'coral': 'leaf', 'coral_first': 2, 'pearl': 'petal_white', 'barnacle': 'leaf', 'crest': 'leaf'},
    {'name': 'Gilded', 'shell': 'gold', 'shell_first': 2, 'stripe': 'brass', 'stripe_first': 1, 'skin': 'gold', 'skin_first': 1, 'under': 'petal_yellow', 'hood': 'brass', 'hood_first': 1,
     'iris': 'salt', 'iris_first': 2, 'coral': 'salt', 'coral_first': 1, 'pearl': 'petal_white', 'barnacle': 'brass', 'horns': 'marble'},
]

SPECIES = {'reef_jelly': (REEF, REEF_FORMS, jelly_frames), 'lantern_jelly': (LANTERN, LANTERN_FORMS, jelly_frames), 'boss_coast': (TIDE_MOTHER, MOTHER_FORMS, mother_frames)}


def rows(sid, k=1.0):
    P_, forms, fn = SPECIES[sid]; return [fn(f, P_, k) for f in forms]


if __name__ == '__main__':
    import sys
    args = [a for a in sys.argv[1:] if not a.startswith('-')]
    for sid in (args or SPECIES):
        rs = rows(sid)
        if '--peek' in sys.argv: print(peek(sid, rs)); continue
        install(sid, rs)
