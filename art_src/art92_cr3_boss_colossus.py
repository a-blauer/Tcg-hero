# 0.92.0 (cr3): THE BURIED COLOSSUS (boss_desert, the Sunken Tomb), 96 px frames.
# A giant statue of a forgotten king, risen to its waist out of a dune. Seen three-quarter on: broad sandstone shoulders and a
# sculpted chest under a wide collar of turquoise and gold bands; a striped headcloth (turquoise and gold) whose lappets fall in
# front of the shoulders, a gold cobra on the brow, a long false beard; one eye lit turquoise, the other dark under a crack. Both
# great arms come down to block fists that rest on the dune, gold cuffs at the wrists. It heaves its near fist up over its head and
# slams it into the sand, which bursts up round the blow. Moving, it ploughs through the dune (the sand heaps in front, ripples run
# back). Frames as Creature reads them: 0-1 idle, 2-5 walk, 6 wind-up, 7 strike, 8 hurt, 9 deep wind-up, 10 follow-through,
# 11-12 toward you, 13-14 away. Side frames face right. Nothing floats: the burst sand is joined to the dune.
from art92_cr3_rig import *
from art92_cr3_folk import ik

S = 96; G = 93.0


def _mats(c, f):
    return dict(st=c.mat(f['stone'], 4, f.get('first')), sd=c.mat(f['dune'], 3, f.get('dune_first')), gd=c.mat(f['gold'], 3, f.get('gold_first')),
                jw=c.mat(f['jewel'], 2, f.get('jewel_first')), sp=c.mat(f['stripe'], 3, f.get('stripe_first')),
                sb=c.mat(f['dune'], 3, max(1, f.get('dune_first', 3) - 2)))


def dune(c, M, cx, phase=0, heap=0.0, view='side'):
    """The dune the statue stands buried in: a wide low mound lit from the top left, with ripples; heap pushes sand up in front (moving)."""
    hp = heap * 3.0
    pts = [(cx - 45.0, G + 0.9), (cx - 41.0, G - 5.0), (cx - 32.0, G - 11.4), (cx - 18.0, G - 15.6), (cx - 4.0, G - 17.0), (cx + 12.0, G - 16.4 - hp * 0.5),
           (cx + 26.0, G - 13.4 - hp), (cx + 36.0, G - 8.4 - hp * 0.6), (cx + 43.0, G - 2.0), (cx + 45.0, G + 0.9)]
    if view != 'side':
        pts = [(cx - 45.0, G + 0.9), (cx - 41.0, G - 5.0), (cx - 31.0, G - 11.6), (cx - 16.0, G - 16.0), (cx, G - 17.0), (cx + 16.0, G - 16.0),
               (cx + 31.0, G - 11.6), (cx + 41.0, G - 5.0), (cx + 45.0, G + 0.9)]
    m = c.poly(pts)
    if heap > 0 and view == 'side':                                       # ploughing on: the sand heaps up in a crest in front of it
        m |= c.ellipse(cx + 33.0, G - 10.0, 7.0, 2.0 + 3.0 * heap)
    c.sphere(m, M["sd"], cx - 18, G - 20, 52, 26, amb=0.52)
    for j, (y0, x0, x1) in enumerate(((G - 9.0, cx - 30.0, cx - 12.0), (G - 5.0, cx + 10.0, cx + 30.0), (G - 3.0, cx - 24.0, cx - 6.0))):
        sh_ = ((phase + j) % 3 - 1) * 2.0
        rip = seg_mask(c, (x0 + sh_, y0 + 0.6), ((x0 + x1) / 2.0 + sh_, y0 - 0.8), 2.0) | seg_mask(c, ((x0 + x1) / 2.0 + sh_, y0 - 0.8), (x1 + sh_, y0 + 0.4), 2.0)
        c.add(rip & m, -0.3)                                              # the wind ripples, running back along it as it moves
    return m


def sand_burst(c, M, bx, bh):
    """Sand thrown up round a blow at x = bx: a billowing cloud of puffs rising off the dune, bh px high, lit as one ball with each
    puff's lower right rim a step darker (the kit's foliage shading), a step darker than the dune so it stands out. It sits on the
    dune (joined); nothing flies free."""
    base_y = G - 12.0; s_ = bh / 12.0
    lobes = [(bx - 12.0, base_y + 1.0, 4.4, 3.2), (bx + 11.0, base_y + 1.6, 4.0, 3.0), (bx - 6.0, base_y - 4.0 * s_, 5.0, 4.2), (bx + 5.0, base_y - 3.6 * s_, 5.0, 4.2),
             (bx - 0.6, base_y - 8.4 * s_, 5.4, 4.6), (bx - 1.0, base_y + 1.0, 7.0, 3.6)]
    m = fleece(c, lobes, M['sd'], (bx - 2, base_y - 6 * s_), (15, 10 * s_ + 2), rim=0.14, big_k=0.75)      # the dune's own sand, thrown up
    c.add(m & c.rect(bx - 20.0, base_y - 1.0, bx + 20.0, base_y + 6.0), -0.18)                                # its foot in its own shadow
    return m


def fist(c, M, at, far=False, down=False):
    """A block fist: a squared stone fist with its knuckles a lit band on top (or toward you when it slams down), a gold cuff above."""
    x, y = at; d = -0.14 if far else 0.0
    c.face(c.poly([(x - 6.0, y - 5.0), (x + 6.0, y - 5.0), (x + 6.4, y + 5.0), (x - 6.0, y + 5.4)]), M['st'], (-0.2, -0.2, 1.0), amb=0.36, base=d)
    c.face(c.poly([(x - 6.0, y - 5.0), (x + 6.0, y - 5.0), (x + 5.0, y - 2.6), (x - 5.6, y - 2.6)]), M['st'], (-0.3, -0.95, 0.3), amb=0.36, base=d)
    c.face(c.poly([(x + 3.6, y - 2.6), (x + 6.0, y - 5.0), (x + 6.4, y + 5.0), (x + 3.8, y + 5.2)]), M['st'], (0.95, 0.1, 0.3), amb=0.3, base=d)
    for i in range(1, 3):                                                 # the finger grooves, two pixels of shade each
        gx = x - 5.6 + i * 3.4
        c.add(c.rect(gx, y - 2.0, gx + 0.9, y + 3.4) & (c.m == M['st']), -0.16)


def cuff(c, M, a, b, t0, t1, mask, far=False):
    """A gold band round a limb: the part of the limb's mask between t0 and t1 of the way from a to b (cut square across the limb,
    so it reads as a band, not a disc). Lit across like the limb (its left side lit)."""
    yy, xx = np.mgrid[0:c.h, 0:c.w]; ax, ay, bx, by = c.X(a[0]), c.Y(a[1]), c.X(b[0]), c.Y(b[1])
    dx, dy = bx - ax, by - ay; L2 = max(1e-6, dx * dx + dy * dy)
    t = ((xx + 0.5 - ax) * dx + (yy + 0.5 - ay) * dy) / L2
    m = mask & (t >= t0) & (t <= t1)
    lit = c.l.copy() + 0.04
    c._put(m, M['gd'], lit)


def arm(c, M, sh, hand, far=False, bend=1, l1=15.0, l2=14.0, band=True):
    """A great stone arm from the shoulder to the fist (two thick segments lit like cylinders), a gold band on the upper arm and a
    gold cuff at the wrist."""
    el = ik(sh, hand, l1, l2, bend)
    dk = 0.14 if far else 0.0
    up = limb(c, [sh, el], [10.4, 9.0], M['st'], far=False, dark=dk, shade='cyl')
    lo = limb(c, [el, hand], [9.0, 8.4], M['st'], far=False, dark=dk, shade='cyl')
    if band: cuff(c, M, sh, el, 0.42, 0.56, up & ~lo, far)
    cuff(c, M, el, hand, 0.6, 0.78, lo, far)
    return el


def nemes_stripes(c, M, m, y0, y1, light):
    """Gold stripes across a turquoise headcloth: two-pixel gold bands with three of turquoise between (light: the cloth's own light,
    so a stripe is lit like the cloth under it)."""
    y = y0
    while y < y1:
        band = m & c.rect(0, y, c.D, y + 2.0)
        c._put(band, M['gd'], light)
        y += 5.0


def colossus(f, k=1.0, view='side', phase=0, heap=0.0, lean=0.0, raise_=0.0, slam=0.0, burst=0.0, squint=False, crack=False, bob=0.0):
    """raise_: the near fist from resting on the dune (0) to high over the head (1); slam: the fist driven into the sand in front
    (0..1); burst: sand thrown up round the blow; lean: the body forward (+) or back (-) (px at the head)."""
    if view != 'side': return colossus_front(f, k, view, phase)
    cx = 48.0; layers = []
    sy = 38.0 + bob; wy = 80.0
    def Lx(y): return lean * (wy - y) / (wy - sy)                        # the lean grows toward the head
    # ---- 1. the far arm (resting its fist on the dune behind) and the far shoulder
    c = SC(S, k, 2); M = _mats(c, f)
    fsh = (29.0 + Lx(sy), sy + 3.0)
    arm(c, M, fsh, (18.0, 77.0 + bob * 0.5), far=True, bend=1)
    fist(c, M, (18.0, 77.0 + bob * 0.5), far=True)
    layers.append(flat(c))
    # ---- 2. the torso, the collar, the head
    c = SC(S, k, 3); M = _mats(c, f)
    tor = c.poly([(30.0 + Lx(sy), sy), (68.0 + Lx(sy), sy), (71.0 + Lx(sy + 6), sy + 6.0), (66.0 + Lx(56), 56.0), (62.0, wy), (36.0, wy), (31.0 + Lx(56), 56.0), (27.0 + Lx(sy + 6), sy + 6.0)])
    L = np.zeros((c.h, c.w))
    c.cylinder(tor, M['st'], c.X(26.0 + Lx(sy)) if False else 26.0 + Lx(sy), 72.0 + Lx(sy), amb=0.3)
    for sgn, px_ in ((-1, 41.0), (1, 57.0)):                             # the chest: two broad pectorals, a shadow under them
        pc = c.ellipse(px_ + Lx(48), 47.0 + bob, 9.4, 6.4) & tor
        c.sphere(pc, M['st'], px_ - 3 + Lx(48), 44.0 + bob, 11, 8, amb=0.3)
    c.add(tor & c.poly([(32.0 + Lx(54), 53.6 + bob), (66.0 + Lx(54), 53.6 + bob), (65.0 + Lx(56), 56.4 + bob), (33.0 + Lx(56), 56.4 + bob)]), -0.2)
    c.add(tor & c.rect(48.6 + Lx(50), 42.0, 50.2 + Lx(50), 54.0 + bob), -0.14)
    c.add(tor & c.rect(34.0, 64.0 + bob, 65.0, 66.0 + bob), -0.14)          # the belly's one fold above the dune
    if crack:
        cr = seg_mask(c, (52.0 + Lx(44), 40.0), (49.0 + Lx(50), 49.0), 1.6) | seg_mask(c, (49.0 + Lx(50), 49.0), (53.0, 58.0), 1.6) | seg_mask(c, (53.0, 58.0), (50.0, 66.0), 1.6)
        c.add(cr & tor, -0.36)
    # the broad collar: three curved bands (gold, turquoise, gold) over the shoulders and chest
    cc = (49.0 + Lx(sy), sy - 4.0)
    for j, (mat, r0, r1) in enumerate((('gd', 16.0, 18.6), ('jw', 13.4, 16.0), ('gd', 10.8, 13.4))):
        band = (c.ellipse(cc[0], cc[1], r1 + 4.0, r1 * 0.78) & ~c.ellipse(cc[0], cc[1], r0 + 4.0, r0 * 0.78)) & c.rect(0, sy - 1.0, c.D, 70.0)
        c.sphere(band & (tor | c.ellipse(cc[0], sy, 22.0, 4.0)), M[mat], cc[0] - 8, cc[1] + 4, 24, 16, amb=0.4)
    # the head: the headcloth (lappets in front of the shoulders), the face, the beard, the cobra
    hx, hy = 51.0 + Lx(20) + (raise_ * -1.0), 22.0 + bob
    nem = c.poly([(hx - 15.0, hy + 2.0), (hx - 10.0, hy - 11.0), (hx - 2.0, hy - 15.0), (hx + 7.0, hy - 14.0), (hx + 11.0, hy - 8.0), (hx + 13.0, hy + 2.0),
                  (hx + 15.4, hy + 9.0), (hx + 16.0, hy + 22.0), (hx + 11.0, hy + 23.0), (hx + 9.0, hy + 10.0), (hx - 9.0, hy + 10.0), (hx - 13.0, hy + 23.0), (hx - 18.0, hy + 22.0), (hx - 17.0, hy + 9.0)])
    c.sphere(nem, M['sp'], hx - 6, hy - 9, 20, 22, amb=0.34)
    Ln = c.l.copy()
    nemes_stripes(c, M, nem, hy - 11.0, hy + 24.0, Ln)
    c.face(c.poly([(hx - 10.0, hy - 6.4), (hx + 11.4, hy - 6.4), (hx + 11.6, hy - 4.0), (hx - 10.6, hy - 4.0)]) & nem, M['gd'], (-0.2, -0.5, 1.0), amb=0.46)    # the brow band
    face = c.poly([(hx - 2.0, hy - 4.0), (hx + 10.6, hy - 4.0), (hx + 12.0, hy + 2.0), (hx + 14.0, hy + 5.0), (hx + 12.0, hy + 7.0), (hx + 11.6, hy + 11.0),
                   (hx + 9.0, hy + 13.4), (hx + 1.0, hy + 13.0), (hx - 2.6, hy + 7.0)])
    c.sphere(face, M['st'], hx + 4, hy + 1, 10, 12, amb=0.4)
    c.add(c.poly([(hx - 2.6, hy - 4.0), (hx + 1.0, hy - 4.0), (hx + 0.6, hy + 12.0), (hx - 2.6, hy + 7.0)]) & face, -0.1)        # the side of the face turned away
    c.add(c.rect(hx + 3.0, hy - 1.6, hx + 11.0, hy - 0.4) & face, -0.2)                                                         # the brow's shadow
    beard = c.poly([(hx + 5.6, hy + 12.0), (hx + 10.0, hy + 12.0), (hx + 9.6, hy + 21.0), (hx + 6.0, hy + 21.0)])
    c.face(beard, M['st'], (0.1, 0.2, 1.0), amb=0.34)
    nemes_stripes(c, M, beard, hy + 14.0, hy + 21.0, np.full((c.h, c.w), 0.5))
    c.add(c.rect(hx + 8.0, hy + 9.0, hx + 12.0, hy + 10.0) & face, -0.24)                                                        # the mouth
    cob = c.poly([(hx + 6.4, hy - 6.6), (hx + 7.6, hy - 11.0), (hx + 9.8, hy - 11.6), (hx + 10.4, hy - 9.0), (hx + 9.0, hy - 6.6)])
    c.face(cob, M['gd'], (-0.3, -0.6, 0.7), amb=0.55)
    ex, ey = hx + 7.4, hy + 0.4
    if squint:
        c.put(ex, ey, PAL.col('ink', 1)); c.put(ex + 1, ey, PAL.col('ink', 1)); c.put(ex + 2, ey, PAL.col('ink', 1))
    else:
        for (dx, dy) in ((0, 0), (1, 0), (2, 0), (1, -1), (0, 1), (1, 1)): c.put(ex + dx, ey + dy, PAL.col(*f['eye']))
        c.put(ex + 2, ey - 1, PAL.col(f['eye'][0], max(0, f['eye'][1] - 1)) if False else PAL.col(*f['eye_hi']))
    layers.append(flat(c))
    # ---- 3. the near arm and its fist
    c = SC(S, k, 4); M = _mats(c, f)
    nsh = (68.0 + Lx(sy), sy + 3.0)
    if slam > 0:
        hand = (84.0, 76.0 + 4.0 * slam); el = arm(c, M, nsh, hand, bend=-1, l1=16.0, l2=16.0)
    else:
        rest = (80.0, 75.0 + bob * 0.5); up_ = (74.0 + Lx(sy) * 0.6, 4.0)
        hand = (rest[0] + (up_[0] - rest[0]) * raise_, rest[1] + (up_[1] - rest[1]) * raise_)
        el = arm(c, M, nsh, hand, bend=-1 if raise_ < 0.35 else 1)
    fist(c, M, hand, down=slam > 0)
    layers.append(flat(c))
    # ---- 4. the dune over the waist, the burst
    c = SC(S, k, 5); M = _mats(c, f)
    dune(c, M, cx, phase, heap)
    layers.append(flat(c))
    if burst > 0:
        c = SC(S, k, 6); M = _mats(c, f); sand_burst(c, M, 81.0, 12.0 * burst); layers.append(flat(c))
    return compose(layers)


def colossus_front(f, k, view, phase):
    back = view == 'back'; cx = 48.0; layers = []
    sy = 38.0; wy = 80.0
    c = SC(S, k, 2); M = _mats(c, f)
    tor = c.poly([(26.0, sy), (70.0, sy), (73.0, sy + 6.0), (67.0, 56.0), (63.0, wy), (33.0, wy), (29.0, 56.0), (23.0, sy + 6.0)])
    c.cylinder(tor, M['st'], 22.0, 74.0, amb=0.3)
    if not back:
        for px_ in (39.0, 57.0):
            pc = c.ellipse(px_, 47.0, 9.0, 6.4) & tor; c.sphere(pc, M['st'], px_ - 3, 44.0, 11, 8, amb=0.3)
        c.add(tor & c.poly([(30.0, 53.6), (66.0, 53.6), (65.0, 56.4), (31.0, 56.4)]), -0.2)
        c.add(tor & c.rect(47.4, 42.0, 49.0, 54.0), -0.14)
        c.add(tor & c.rect(33.0, 64.0, 63.0, 66.0), -0.14)
        cc = (48.0, sy - 4.0)
        for (mat, r0, r1) in (('gd', 16.0, 18.6), ('jw', 13.4, 16.0), ('gd', 10.8, 13.4)):
            band = (c.ellipse(cc[0], cc[1], r1 + 6.0, r1 * 0.78) & ~c.ellipse(cc[0], cc[1], r0 + 6.0, r0 * 0.78)) & c.rect(0, sy - 1.0, c.D, 70.0)
            c.sphere(band & (tor | c.ellipse(cc[0], sy, 24.0, 4.0)), M[mat], cc[0] - 8, cc[1] + 4, 26, 16, amb=0.4)
    else:
        c.add(tor & c.rect(47.4, 40.0, 49.0, 76.0), -0.16)                  # the spine
        for sgn in (-1, 1): c.add(tor & c.ellipse(48.0 + sgn * 9.0, 46.0, 6.0, 5.0) & c.rect(0, 46.0, c.D, 52.0), -0.12)   # the shoulder blades' shade
    hx, hy = 48.0, 22.0
    nem = c.poly([(hx - 13.0, hy - 8.0), (hx - 7.0, hy - 14.6), (hx + 7.0, hy - 14.6), (hx + 13.0, hy - 8.0), (hx + 15.0, hy + 4.0), (hx + 19.0, hy + 10.0), (hx + 19.0, hy + 23.0),
                  (hx + 12.0, hy + 23.0), (hx + 10.0, hy + 12.0), (hx - 10.0, hy + 12.0), (hx - 12.0, hy + 23.0), (hx - 19.0, hy + 23.0), (hx - 19.0, hy + 10.0), (hx - 15.0, hy + 4.0)])
    if back: nem |= c.poly([(hx - 6.0, hy + 8.0), (hx + 6.0, hy + 8.0), (hx + 3.0, hy + 20.0), (hx - 3.0, hy + 20.0)])       # the cloth gathered behind
    c.sphere(nem, M['sp'], hx - 6, hy - 9, 22, 22, amb=0.34)
    nemes_stripes(c, M, nem, hy - 11.0, hy + 24.0, c.l.copy())
    if not back:
        c.face(c.poly([(hx - 12.0, hy - 6.4), (hx + 12.0, hy - 6.4), (hx + 12.4, hy - 4.0), (hx - 12.4, hy - 4.0)]) & nem, M['gd'], (-0.2, -0.5, 1.0), amb=0.46)
        face = c.poly([(hx - 9.0, hy - 4.0), (hx + 9.0, hy - 4.0), (hx + 9.0, hy + 6.0), (hx + 6.0, hy + 12.4), (hx - 6.0, hy + 12.4), (hx - 9.0, hy + 6.0)])
        c.sphere(face, M['st'], hx - 2, hy + 1, 11, 12, amb=0.4)
        c.add(c.rect(hx - 7.0, hy - 1.6, hx + 7.0, hy - 0.4) & face, -0.2)
        c.add(c.rect(hx + 0.0, hy + 1.0, hx + 2.0, hy + 5.0) & face, -0.12)                                                     # the nose's shade
        c.add(c.rect(hx - 3.0, hy + 8.0, hx + 3.0, hy + 9.0) & face, -0.24)                                                     # the mouth
        beard = c.poly([(hx - 2.4, hy + 11.0), (hx + 2.4, hy + 11.0), (hx + 2.2, hy + 21.0), (hx - 2.2, hy + 21.0)])
        c.face(beard, M['st'], (0.1, 0.2, 1.0), amb=0.34)
        nemes_stripes(c, M, beard, hy + 14.0, hy + 21.0, np.full((c.h, c.w), 0.5))
        c.face(c.poly([(hx - 1.4, hy - 6.6), (hx - 1.0, hy - 11.6), (hx + 1.0, hy - 11.6), (hx + 1.4, hy - 6.6)]), M['gd'], (-0.3, -0.6, 0.7), amb=0.55)
        for (dx, dy) in ((0, 0), (1, 0), (2, 0), (1, -1), (0, 1), (1, 1)): c.put(hx - 6.0 + dx, hy + 0.4 + dy, PAL.col(*f['eye']))
        c.put(hx - 4.0, hy - 0.6, PAL.col(*f['eye_hi']))
        for dx in range(3): c.put(hx + 3.0 + dx, hy + 0.4, PAL.col('ink', 1)); c.put(hx + 3.0 + dx, hy + 1.4, PAL.col('ink', 1))  # the dark eye
        c.add(seg_mask(c, (hx + 6.0, hy - 4.0), (hx + 4.4, hy + 0.0), 1.4) & face, -0.3)                                         # and its crack
        c.add(seg_mask(c, (hx + 4.4, hy + 2.0), (hx + 6.6, hy + 7.0), 1.4) & face, -0.3)
    layers.append(flat(c))
    c = SC(S, k, 3); M = _mats(c, f)
    for sgn in (-1, 1):
        sh = (48.0 + sgn * 22.0, sy + 3.0); hand = (48.0 + sgn * 32.0, 76.0 + (phase % 2) * 0.0)
        arm(c, M, sh, hand, bend=sgn if not back else -sgn)
        fist(c, M, hand)
    layers.append(flat(c))
    c = SC(S, k, 4); M = _mats(c, f)
    dune(c, M, cx, phase, 0.0, view='front')
    layers.append(flat(c))
    return compose(layers)


def colossus_frames(f, k=1.0):
    C = lambda **kw: colossus(f, k, **kw)
    return [C(phase=0), C(phase=0, bob=1.0),
            C(phase=0, heap=1.0, lean=1.0), C(phase=1, heap=0.5, bob=1.0), C(phase=2, heap=1.0, lean=-1.0), C(phase=0, heap=0.5, bob=1.0),
            C(raise_=0.6, lean=-1.5), C(slam=1.0, lean=3.0, burst=1.4, bob=1.0), C(lean=-2.5, squint=True, crack=True),
            C(raise_=1.0, lean=-3.0), C(slam=0.6, lean=2.0, burst=0.6),
            C(view='front', phase=0), C(view='front', phase=1), C(view='back', phase=0), C(view='back', phase=1)]


COLOSSUS_FORMS = [
    {'name': 'common', 'stone': 'sandstone', 'first': 1, 'dune': 'sand', 'dune_first': 4, 'gold': 'gold', 'gold_first': 2, 'jewel': 'water_teal', 'jewel_first': 4,
     'stripe': 'water_teal', 'stripe_first': 2, 'eye': ('magic_teal', 3), 'eye_hi': ('magic_teal', 4)},
    {'name': 'Wildmark', 'stone': 'barrens', 'first': 3, 'dune': 'sand', 'dune_first': 4, 'gold': 'gold', 'gold_first': 2, 'jewel': 'water', 'jewel_first': 4,
     'stripe': 'water', 'stripe_first': 2, 'eye': ('magic_teal', 3), 'eye_hi': ('magic_teal', 4)},
    {'name': 'Pale', 'stone': 'cloth_white', 'first': 1, 'dune': 'salt', 'dune_first': 1, 'gold': 'gold', 'gold_first': 3, 'jewel': 'mithril', 'jewel_first': 3,
     'stripe': 'mithril', 'stripe_first': 2, 'eye': ('petal_red', 2), 'eye_hi': ('petal_red', 3)},
    {'name': 'Storm', 'stone': 'obsidian', 'first': 1, 'dune': 'ground_crystal', 'dune_first': 4, 'gold': 'petal_yellow', 'gold_first': 1, 'jewel': 'magic_gold', 'jewel_first': 2,
     'stripe': 'cloth_navy', 'stripe_first': 1, 'eye': ('magic_gold', 3), 'eye_hi': ('magic_gold', 4)},
    {'name': 'Gilded', 'stone': 'gold', 'first': 1, 'dune': 'sand', 'dune_first': 4, 'gold': 'petal_white', 'gold_first': 2, 'jewel': 'magic_teal', 'jewel_first': 2,
     'stripe': 'petal_white', 'stripe_first': 1, 'eye': ('magic_teal', 4), 'eye_hi': ('magic_teal', 4)},
]


if __name__ == '__main__':
    import sys, time
    t0 = time.time()
    BG = PAL.col('desert', 4)
    forms = COLOSSUS_FORMS if '--forms' in sys.argv else COLOSSUS_FORMS[:1]
    rs = [colossus_frames(f) for f in forms]
    sheet([(n, im) for n, im in zip(FRAME_NAMES, rs[0])], '/tmp/cr3work/boss/col_frames.png', scale=3, cols=8, bg=BG, title='boss_desert')
    if len(rs) > 1: sheet([(f['name'], fr[0]) for f, fr in zip(forms, rs)], '/tmp/cr3work/boss/col_forms.png', scale=3, cols=5, bg=BG, title='forms')
    rep = check_frames('boss_desert', rs); print('pass', sum(r['pass'] for r in rep), '/', len(rep), 'box', used_box([im for fr in rs for im in fr[:6]]), '%.1fs' % (time.time() - t0))
    for r in rep[:15]: print(report_line(r))
