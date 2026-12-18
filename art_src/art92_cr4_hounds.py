# 0.92.0 (cr4): the High Reaches' cats and dogs, 48 px frames: the Frost Lynx (Frostreach), the Ash Hound (Emberfall) and the Magma
# Hound (Emberfall's enemy beast).
# FROST LYNX: a heavy-pawed snow cat, pale grey-white with slate spots; long hind legs, big round paws, a short stub of a tail with a black
# tip, black tufts on tall ears, a pale ruff flaring from the cheeks, a short muzzle and a hard stare.
# ASH HOUND: a lean, deep-chested sighthound the colour of cold ash, glowing ember stripes across its back and a row of short orange spikes
# down the spine; long narrow head, tall ears, yellow eyes, and a thin tail that ends in a live flame.
# MAGMA HOUND: heavier than the Ash Hound, black as cooled lava with molten cracks glowing through its hide, a mane of flame on the neck,
# a blazing tail and a glowing mouth: the pack hunter of the lava fields.
# Frames as Creature reads them: 0-1 idle, 2-5 walk, 6 wind-up, 7 strike (a lunge, jaws open), 8 hurt, 9 deep wind-up, 10 follow-through,
# 11-12 walking toward you, 13-14 walking away. Side frames face right. Feet on row 45.
from art92_cr4_rig import *

S = 48; G = 45


def _leg(c, mat, sock, f, P, hip, foot_dx, up, front, far, by=0.0):
    """One leg, side on. A front leg: elbow tucked under the chest, a straight forearm, a short pastern and a paw. A hind leg: the stifle
    forward, the shin back to a high hock, then near-vertical to the paw. up: how far the paw is off the ground."""
    lw = P['leg_w']; foot = (hip[0] + foot_dx, G - up)
    if front:
        elbow = (hip[0] - 0.6, hip[1] + P['depth'] * 0.42)
        wrist = (foot[0] - (0.9 if up else 0.2), G - 2.6 - up * 0.6)
        pts = [hip, elbow, wrist, (foot[0], foot[1] - 0.6)]; ws = [lw + 1.6, lw + 0.4, lw - 0.1, lw - 0.2]
    else:
        stifle = (hip[0] + 1.6, hip[1] + P['depth'] * 0.40)
        hock = (foot[0] - 2.2 - (0.8 if up else 0), G - P['hock'] - up * 0.7)
        pts = [hip, stifle, hock, (foot[0] - 0.4, foot[1] - 0.6)]; ws = [lw + 2.4, lw + 0.6, lw - 0.1, lw - 0.2]
    m = limb(c, pts, ws, mat, far=far)
    if f.get('socks'): c.fill(m & c.rect(0, G - P['sock'] - up, S, S), sock, 0.42 - (0.18 if far else 0))
    pw = c.ellipse(foot[0] + P['paw'] * 0.45, foot[1] + 0.2, P['paw'], 1.15)
    c.fill(pw, sock if f.get('socks') else mat, 0.40 - (0.18 if far else 0))
    return m | pw


def _flame(c, fl, base, h, w, sway, amb=0.0):
    """A live flame: the fire ramp, brightest low in the middle (it gives off light, ART_GUIDE 7)."""
    fm = flame_mask(c, base, h, w, sway)
    c.sphere(fm, fl, base[0] - w * 0.1, base[1] - h * 0.35, w * 0.8, h * 0.7, amb=0.55 + amb)
    core = flame_mask(c, (base[0] + sway * 0.12, base[1] - 0.2), h * 0.55, w * 0.5, sway * 0.5) & fm
    c.fill(core, fl, 1.0)
    return fm


def side(f, P, k=1.0, body=(0, 0), head=(0, 0), legs=((2, -2), (-2, 2)), lift=(0, 0, 0, 0), tail=0.0, mouth=False, crouch=0,
         ears_back=False, squint=False, stretch=0, flick=0):
    """legs: ((near front dx, near back dx), (far front dx, far back dx)): each paw's offset from under its joint. lift: each paw off the
    ground (nf, nb, ff, fb). Layers: far legs; the tail; the body with its near legs, neck and head (an inner line where one overlaps)."""
    bx, by = body[0], body[1] + crouch
    L = P['len']; top = P['back']; D = P['depth']
    cx = P['cx'] + bx; cy = top + D / 2.0 + by
    sh = (cx + L * 0.30 + stretch, cy - 0.5); hp = (cx - L * 0.31 - stretch, cy - 0.8)
    (nf, nb), (ff, fb) = legs; lf = lift
    layers = []
    # 1. far legs, a step darker
    c0 = SC(S, k, 2); bd0 = c0.mat(f['body'], 3, f.get('first')); sk0 = c0.mat(f.get('socks', f['body']), 2, f.get('socks_first'))
    _leg(c0, bd0, sk0, f, P, (sh[0] - 1.4, sh[1]), ff, lf[2], True, True); _leg(c0, bd0, sk0, f, P, (hp[0] - 1.4, hp[1]), fb, lf[3], False, True)
    layers.append(flat(c0))
    # 2. the tail
    c1 = SC(S, k, 3); bd1 = c1.mat(f['body'], 3, f.get('first'))
    tb = (hp[0] - P['haunch'] + 1.6, top + 1.6 + by); a = tail
    if P['tail'] == 'stub':                                   # the lynx's short stub, cocked up, only its very tip black
        tp_ = bez(tb, (tb[0] - 2.4, tb[1] - 0.4 - 1.0 * a), (tb[0] - 4.6, tb[1] - 1.0 - 2.4 * a), 6)
        tm = tube(c1, tp_, 1.7, 1.5, bd1); dk1 = c1.mat(f['dark'], 2, f.get('dark_first'))
        e = tp_[-1]; d0 = tp_[-3]; ux, uy = e[0] - d0[0], e[1] - d0[1]; n_ = max(0.01, math.hypot(ux, uy))
        c1.fill(tm & c1.ellipse(e[0] + ux / n_ * 0.6, e[1] + uy / n_ * 0.6, 1.4, 1.4), dk1, 0.45)
    else:                                                     # a long thin tail, lifted or swinging, a flame on its end
        tp_ = bez(tb, (tb[0] - 5, tb[1] + 1 - 4 * a), (tb[0] - 8 - 1.5 * a, tb[1] - 3 - 6 * a), 9)
        tm = tube(c1, tp_, P['tail_w'], P['tail_w'] * 0.6, bd1)
        if f.get('flame'):
            fl = c1.mat(f['flame'], 4, f.get('flame_first', 1)); e = tp_[-1]
            _flame(c1, fl, (e[0] + 0.3, e[1] + 1.4), P['flame'][0], P['flame'][1], -1.6 - flick)
    layers.append(flat(c1))
    # 3. body, near legs, neck and head
    c = SC(S, k, 4); bd = c.mat(f['body'], 3, f.get('first')); bl = c.mat(f['belly'], 2, f.get('belly_first', ramp_len(f['belly']) - 3))
    dk = c.mat(f['dark'], 2, f.get('dark_first')); sk = c.mat(f.get('socks', f['body']), 2, f.get('socks_first'))
    trunk = c.ellipse(cx, cy, L / 2.0 + stretch * 0.6, D / 2.0 - crouch * 0.15)
    haunch = c.ellipse(hp[0] + 1, cy - 0.6, P['haunch'], D / 2.0 + 0.4)
    chest = (sh[0] + 1.2, cy + P['chest_dy']); chm = c.ellipse(chest[0], chest[1], P['chest'][0], P['chest'][1])
    if P.get('tuck'):                                          # a sighthound's waist rises behind the deep chest
        trunk &= ~c.poly([(cx - L * 0.28, cy + D / 2.0 + 1), (cx - L * 0.05, cy + D * 0.18), (cx + L * 0.12, cy + D / 2.0 + 1)])
    c.sphere(trunk | haunch | chm, bd, cx - 2, cy - 2.4, L / 2.0 + 2, D / 2.0 + 2)
    bely = cy + D / 2.0 - 1.3 - crouch * 0.15
    if P.get('belly', True):
        c.sphere(c.ellipse(chest[0] - 1.0, bely - 0.4, L * 0.22, 1.5) & (c.m == bd), bl, cx, bely - 1, L / 2.0, 3, amb=0.45)
    c.sphere(c.ellipse(chest[0] + 1.0, chest[1] + 0.8, P['chest'][0] - 1.3, P['chest'][1] - 0.6) & (c.m == bd), bl, chest[0], chest[1] - 1, 4, 4, amb=0.5)
    body_m = c.m == bd
    # coat marks: spots, stripes, a darker saddle, glowing cracks
    if f.get('spots'):
        sp = c.mat(f['spots'], 1, f.get('spots_first'))
        for (sx_, sy_, r_) in P['spots']:
            c.fill(c.ellipse(cx + sx_, cy + sy_, r_ * 1.25, r_) & body_m, sp, 0.5)
    if f.get('stripes') and f.get('stripes_glow'):             # ember stripes: thin glowing lines curving down the flank from the spine
        for i in range(P.get('n_stripes', 4)):
            x0 = cx - L * 0.28 + i * L * 0.24
            c.thin_line([(x0 + 0.6, top + by + 1.0), (x0 - 0.2, top + by + D * 0.35), (x0 - 1.2, top + by + D * 0.62)], PAL.col(f['stripes'], f.get('stripes_first', 3)))
    elif f.get('stripes'):
        st = c.mat(f['stripes'], 1, f.get('stripes_first'))
        for i in range(P.get('n_stripes', 4)):
            x0 = cx - L * 0.30 + i * L * 0.19
            c.fill(c.poly([(x0 - 0.4, top + by - 0.5), (x0 + 1.5, top + by - 0.5), (x0 + 0.9, top + by + D * 0.55), (x0 - 0.7, top + by + D * 0.5)]) & body_m, st, 0.5)
    if f.get('saddle'):
        sd = c.mat(f['saddle'], 2); c.sphere(c.ellipse(cx - 0.5, top + 1.8 + by, L / 2.0 - 2.0, 2.2) & body_m, sd, cx - 2, top + by, L / 2.0, 3)
    _leg(c, bd, sk, f, P, sh, nf, lf[0], True, False); _leg(c, bd, sk, f, P, hp, nb, lf[1], False, False)
    if f.get('cracks'):                                       # molten cracks: bright lines that branch over the hide (drawn after the outline)
        for pts in P['cracks']:
            q = [(cx + x_, cy + y_) for x_, y_ in pts]; c.thin_line(q, PAL.col(f['cracks'], 3))
    # neck and head
    hd = (cx + P['head'][0] + head[0] + stretch, top + P['head'][1] + head[1] + by)
    neck = c.poly([(sh[0] - P['neck_w'], top + 0.6 + by), (hd[0] - 2.6, hd[1] - 2.2), (hd[0] + 1.2, hd[1] + 2.8), (sh[0] + 3.2, cy + 1.2)])
    c.sphere(neck, bd, sh[0], top + by, 5, 5)
    if P.get('mane') and f.get('flame'):                      # a crest of flame along the neck
        fl = c.mat(f['flame'], 4, f.get('flame_first', 1))
        for i, (t_, h_) in enumerate(((0.15, 4.2), (0.45, 5.2), (0.75, 4.4))):
            px = sh[0] - P['neck_w'] + (hd[0] - 2.6 - sh[0] + P['neck_w']) * t_; py = top + 0.6 + by + (hd[1] - 2.2 - top - 0.6 - by) * t_
            _flame(c, fl, (px + 0.4, py + 1.6), h_ + (flick if i == 1 else 0) * 0.5, 3.0, -1.8)
    sx, sy = hd
    skull = c.ellipse(sx, sy, P['skull'][0], P['skull'][1]); c.sphere(skull, bd, sx - 1, sy - 1.2, P['skull'][0] + 0.8, P['skull'][1] + 0.8)
    mL, mH = P['muzzle']
    snout = c.poly([(sx + 1.2, sy - 1.5), (sx + 1.2 + mL, sy + 0.0), (sx + 1.2 + mL - 0.2, sy + 1.4), (sx + 1.0, sy + mH)])
    c.face(snout, bd, (0.1, -0.6, 0.8), amb=0.35)
    if not mouth: jaw = c.poly([(sx - 1.6, sy + 1.0), (sx + mL + 0.6, sy + 1.4), (sx + mL - 0.6, sy + 2.8), (sx - 0.2, sy + 3.2)])
    else: jaw = c.poly([(sx - 1.6, sy + 1.4), (sx + mL - 0.2, sy + 3.8), (sx + mL - 1.4, sy + 5.0), (sx - 0.6, sy + 3.8)])
    c.face(jaw, bl, (0, 0.4, 1.0), amb=0.45)
    if P.get('ruff'):                                          # the lynx's cheek ruff: pale fur flaring down and back from the jaw
        c.face(c.poly([(sx - 1.0, sy - 0.2), (sx - 3.6, sy + 3.6), (sx - 0.8, sy + 4.4), (sx + 1.4, sy + 2.6)]), bl, (-0.2, 0.2, 1), amb=0.5)
    if mouth:
        mo = c.mat(f.get('maw', 'berry'), 1, 1 if not f.get('maw') else 3)
        c.fill(c.poly([(sx + 0.4, sy + 1.2), (sx + mL + 1.0, sy + 1.5), (sx + mL - 0.4, sy + 3.4), (sx + 0.2, sy + 2.6)]), mo, 0.3 if not f.get('maw') else 0.8)
        c.put(sx + mL - 0.2, sy + 2, PAL.col('salt', 4)); c.put(sx + 2.0, sy + 2.2, PAL.col('salt', 4))
    ew = P['ear_w']; eh = P['ear_h']
    for kk, (ex, lean) in enumerate(((-2.0, -1.2), (0.7, 0.1))):          # far ear, then near ear
        ebx = sx + ex - (2.0 if ears_back else 0)
        topp = (ebx + lean - (3.4 if ears_back else 0), sy - P['skull'][1] - eh + (3.2 if ears_back else 0))
        wb = ew + (0.5 if ears_back else 0)
        em = c.poly([(ebx - wb, sy - P['skull'][1] + 1.6), topp, (ebx + wb, sy - P['skull'][1] + 1.6)])
        c.face(em, bd, (-0.4, -0.6, 0.6), amb=0.3 - 0.14 * (kk == 0))
        if P.get('ear_tip') and not ears_back: c.fill(em & c.ellipse(topp[0], topp[1] + 0.6, 1.2, 1.5), dk, 0.45)
        if kk == 1 and not ears_back and P.get('ear_in'): c.fill(em & c.ellipse(ebx + 0.1, topp[1] + 2.7, 0.8, 1.6), bl, 0.5)
        if P.get('tufts') and not ears_back: c.thin_line([(topp[0], topp[1]), (topp[0] + 0.4, topp[1] - 2.2)], PAL.col(f['dark'], f.get('dark_first') or 1))
    nose = (sx + 1.2 + mL - 0.4, sy - 0.1); c.put(nose[0], nose[1], PAL.col(*f.get('nose', ('ink', 1))))
    ex_, ey_ = sx + 1.0, sy - 1.5
    if squint:
        for dx_ in (-1, 0, 1): c.put(ex_ + dx_, ey_ + 1, PAL.col('ink', 1))
    else:
        c.put(ex_, ey_, PAL.col(*f['eye'])); c.put(ex_, ey_ + 1, PAL.col(*f['eye']))
        if P.get('brow'): c.put(ex_ - 1, ey_ - 1, PAL.col('ink', 1)); c.put(ex_, ey_ - 1, PAL.col('ink', 1))
    # what grows along the back: spikes, crystals, fins, moss; short horns on the gilded
    _back_feature(c, f, cx, top + by, L)
    if f.get('horns'):
        hm = c.mat(f['horns'], 2)
        c.face(c.poly([(sx - 1.4, sy - P['skull'][1] + 1.2), (sx - 2.8, sy - P['skull'][1] - 2.4), (sx + 0.2, sy - P['skull'][1] + 0.6)]), hm, (-0.5, -0.5, 0.7), amb=0.5)
    layers.append(flat(c))
    return compose(layers)


def _back_feature(c, f, cx, top, L, front=False):
    xs = (((-0.30, 2.4), (-0.12, 3.2), (0.06, 3.4), (0.22, 2.6)) if not front else ((-0.5, 2.6), (0.0, 3.2), (0.5, 2.6)))
    for key in ('spikes', 'crystals', 'fins', 'moss'):
        if not f.get(key): continue
        mt = c.mat(f[key], 3, f.get(key + '_first'))
        for (t_, h_) in xs:
            x0 = cx + t_ * L if not front else cx + t_ * 6
            if key == 'spikes': c.face(c.poly([(x0 - 1.3, top + 1.2), (x0 + 0.2, top + 1.2 - h_), (x0 + 1.4, top + 1.2)]), mt, (-0.5, -0.7, 0.5), amb=0.4)
            elif key == 'crystals': shard(c, mt, (x0, top + 1.6), (x0 + 0.6, top + 1.4 - h_ - 0.8), 2.4)
            elif key == 'fins': c.face(c.poly([(x0 - 2.0, top + 1.2), (x0 + 1.2, top + 1.0 - h_), (x0 + 1.8, top + 1.2)]), mt, (-0.4, -0.7, 0.5), amb=0.45)
            else: c.sphere(c.ellipse(x0, top + 0.6, 1.9, 1.4), mt, x0 - 0.8, top - 0.2, 2.4, 2.0, amb=0.3)


def _spine(c, f, mid, y0, y1):
    """Seen from behind, what grows along the back stands in a row down the spine, from the shoulders to the rump."""
    for key in ('spikes', 'crystals', 'fins', 'moss'):
        if not f.get(key): continue
        mt = c.mat(f[key], 3, f.get(key + '_first'))
        for i, y in enumerate(np.linspace(y0, y1, 3)):
            h_ = 2.6 - 0.4 * i
            if key == 'moss': c.sphere(c.ellipse(mid, y, 1.8, 1.3), mt, mid - 0.8, y - 0.8, 2.4, 2.0, amb=0.3)
            elif key == 'crystals': shard(c, mt, (mid, y + 0.6), (mid + 0.3, y - h_), 2.2)
            else: c.face(c.poly([(mid - 1.1, y + 0.8), (mid, y - h_), (mid + 1.1, y + 0.8)]), mt, (-0.5, -0.7, 0.5), amb=0.4)


def front(f, P, k=1.0, step=0):
    """Walking toward you: the head (eyes, muzzle, ears) low over the chest, the pale bib, the two front legs apart (one lifted), the hind
    legs behind them and a step darker, showing only at their paws; a long tail swings out to one side."""
    c = SC(S, k, 4); bd = c.mat(f['body'], 3, f.get('first')); bl = c.mat(f['belly'], 2, f.get('belly_first', ramp_len(f['belly']) - 3))
    dk = c.mat(f['dark'], 2, f.get('dark_first')); sk = c.mat(f.get('socks', f['body']), 2, f.get('socks_first'))
    W2 = P['fw']; mid = 24; lw = P['leg_w']; hy = P['fhead_y']; hr = P['fhead']; sw = 1 if step % 2 else -1
    if P['tail'] != 'stub':
        tp_ = bez((mid + 3, 36), (mid + 8, 35 - step), (mid + 9.5, 29 - step), 8); tube(c, tp_, P['tail_w'], P['tail_w'] * 0.6, bd)
        if f.get('flame'):
            fl = c.mat(f['flame'], 4, f.get('flame_first', 1)); e = tp_[-1]; _flame(c, fl, (e[0], e[1] + 1.2), P['flame'][0], P['flame'][1], 1.2 * sw)
    for kk, lx in enumerate((mid - W2 + 1.4, mid + W2 - 1.4)):               # hind legs: behind the body, only the lower legs and paws show
        up = 1 if kk != step % 2 else 0
        m = limb(c, [(lx, 39), (lx, G - up)], [lw + 0.6, lw + 0.2], bd, far=True)
        c.fill(c.ellipse(lx, G - up + 0.2, P['paw'] * 0.7, 0.9), sk if f.get('socks') else bd, 0.2)
        if f.get('socks'): c.fill(m & c.rect(0, G - P['sock'] - up, S, S), sk, 0.24)
    c.sphere(c.ellipse(mid, 35.0, W2 + 0.4, 5.6), bd, mid - 2, 32, W2 + 2, 7)                       # shoulders and chest
    c.sphere(c.ellipse(mid, 36.4, W2 - 2.6, 4.0), bl, mid - 1, 34.5, W2, 5, amb=0.5)                # the pale bib
    if f.get('stripes') and f.get('stripes_glow'):
        for sgn in (-1, 1): c.thin_line([(mid + sgn * (W2 - 0.6), 31.6), (mid + sgn * (W2 - 0.2), 34.4)], PAL.col(f['stripes'], f.get('stripes_first', 3)))
    for kk, lx in enumerate((mid - W2 + 2.9, mid + W2 - 2.9)):              # front legs, apart, the paws broad
        up = 1 if kk == step % 2 else 0
        m = limb(c, [(lx, 37.5), (lx, 41.5), (lx, G - up)], [lw + 1.2, lw + 0.5, lw + 0.2], bd)
        if f.get('socks'): c.fill(m & c.rect(0, G - P['sock'] - up, S, S), sk, 0.42)
        c.fill(c.ellipse(lx, G - up + 0.2, P['paw'] * 0.85, 1.0), sk if f.get('socks') else bd, 0.42)
    if P.get('mane') and f.get('flame'):
        fl = c.mat(f['flame'], 4, f.get('flame_first', 1))
        for (fx_, h_) in ((mid - hr[0] - 0.6, 4.0), (mid + hr[0] + 0.6, 4.0)): _flame(c, fl, (fx_, hy + 3.4), h_, 2.6, 0.8 * sw)
    _back_feature(c, f, mid, 30.0, 1, front=True)
    # the head
    c.sphere(c.ellipse(mid, hy, hr[0], hr[1]), bd, mid - 1.5, hy - 1.5, hr[0] + 1, hr[1] + 1)
    if P.get('ruff'):
        for sgn in (-1, 1): c.face(c.poly([(mid + sgn * (hr[0] - 2.0), hy - 0.2), (mid + sgn * (hr[0] + 1.4), hy + 3.0), (mid + sgn * 1.2, hy + 4.2)]), bl, (sgn * 0.2, 0.2, 1), amb=0.5)
    c.face(c.poly([(mid - 2.2, hy + 0.8), (mid + 2.2, hy + 0.8), (mid + 1.6, hy + 3.8), (mid - 1.6, hy + 3.8)]), bl, (0, 0.3, 1), amb=0.5)     # muzzle
    eh = P['ear_h']; ew = P['ear_w']
    for sgn in (-1, 1):
        ex0, ex1 = (mid - hr[0] + 0.3, mid - 1.4) if sgn < 0 else (mid + 1.4, mid + hr[0] - 0.3); tpx = mid + sgn * (hr[0] - 0.9)
        em = c.poly([(ex0, hy - hr[1] + 2.4), (tpx, hy - hr[1] - eh + 1), (ex1, hy - hr[1] + 1.0)]); c.face(em, bd, (-0.3, -0.6, 0.7), amb=0.3)
        if P.get('ear_tip'): c.fill(em & c.ellipse(tpx, hy - hr[1] - eh + 1.8, 1.2, 1.4), dk, 0.45)
        elif P.get('ear_in'): c.fill(em & c.ellipse((ex0 + ex1) / 2.0, hy - hr[1] + 0.4, 0.8, 1.5), bl, 0.5)
        if P.get('tufts'): c.thin_line([(tpx, hy - hr[1] - eh + 1), (tpx + sgn * 0.4, hy - hr[1] - eh - 1.2)], PAL.col(f['dark'], f.get('dark_first') or 1))
    c.put(mid - 1, hy + 1.4, PAL.col(*f.get('nose', ('ink', 1)))); c.put(mid, hy + 1.4, PAL.col(*f.get('nose', ('ink', 1))))
    for ex in (mid - 3, mid + 2):
        c.put(ex, hy - 1.4, PAL.col(*f['eye'])); c.put(ex, hy - 0.4, PAL.col(*f['eye']))
        if P.get('brow'): c.put(ex + (1 if ex < mid else -1), hy - 2.4, PAL.col('ink', 1))
    if f.get('horns'):
        hm = c.mat(f['horns'], 2)
        for hx_ in (mid - 2.4, mid + 2.4): c.face(c.poly([(hx_ - 1, hy - hr[1] + 1.5), (hx_ + (-0.6 if hx_ < mid else 0.6), hy - hr[1] - 2.2), (hx_ + 1, hy - hr[1] + 1.5)]), hm, (-0.5, -0.5, 0.7), amb=0.5)
    if f.get('cracks'):
        c.thin_line([(mid - W2 + 2, 33), (mid - 2, 36), (mid - 1.5, 38.5)], PAL.col(f['cracks'], 3))
        c.thin_line([(mid + W2 - 2, 34), (mid + 2, 37)], PAL.col(f['cracks'], 3))
    return finish(c)


def back(f, P, k=1.0, step=0):
    """Walking away: the head and the backs of the ears over the shoulders, the back and rump, the tail, two strong hind legs (one lifted)
    with the front legs a step darker between them."""
    c = SC(S, k, 5); bd = c.mat(f['body'], 3, f.get('first')); dk = c.mat(f['dark'], 2, f.get('dark_first')); sk = c.mat(f.get('socks', f['body']), 2, f.get('socks_first'))
    W2 = P['fw']; mid = 24; hy = P['fhead_y'] - 0.5; hr = P['fhead']; sw = 1 if step % 2 else -1
    c.sphere(c.ellipse(mid, hy, hr[0] - 0.4, hr[1] - 0.3), bd, mid - 1.5, hy - 1.5, hr[0] + 1, hr[1] + 1)
    eh = P['ear_h']
    for sgn in (-1, 1):
        ex0, ex1 = (mid - hr[0] + 0.5, mid - 1.5) if sgn < 0 else (mid + 1.5, mid + hr[0] - 0.5); tpx = mid + sgn * (hr[0] - 1.2)
        em = c.poly([(ex0, hy - hr[1] + 2.2), (tpx, hy - hr[1] - eh + 1), (ex1, hy - hr[1] + 1.2)]); c.face(em, bd, (-0.3, -0.6, 0.7), amb=0.3)
        if P.get('ear_tip'): c.fill(em & c.ellipse(tpx, hy - hr[1] - eh + 1.8, 1.2, 1.4), dk, 0.45)
        if P.get('tufts'): c.thin_line([(tpx, hy - hr[1] - eh + 1), (tpx + sgn * 0.4, hy - hr[1] - eh - 1.2)], PAL.col(f['dark'], f.get('dark_first') or 1))
    if P.get('mane') and f.get('flame'):
        fl = c.mat(f['flame'], 4, f.get('flame_first', 1))
        for (fx_, h_) in ((mid - 2.2, 4.0), (mid + 2.2, 4.4)): _flame(c, fl, (fx_, hy + 4.4), h_, 2.8, 0.8 * sw)
    for kk, lx in enumerate((mid - W2 + 3.0, mid + W2 - 3.0)):                 # front legs, between the hind ones and a step darker
        up = 1 if kk == step % 2 else 0
        limb(c, [(lx, 38), (lx, G - up)], [P['leg_w'] + 0.2, P['leg_w']], bd, far=True)
    c.sphere(c.ellipse(mid, 34.0, W2 + 0.8, 6.2), bd, mid - 2.5, 31, W2 + 3, 8)                  # back and rump
    if f.get('stripes') and f.get('stripes_glow'):           # the ember stripes run from the spine down both flanks
        for yy in (31.0, 34.0):
            for sgn in (-1, 1): c.thin_line([(mid + sgn * 1.6, yy), (mid + sgn * (W2 - 0.4), yy + 1.6)], PAL.col(f['stripes'], f.get('stripes_first', 3)))
    elif f.get('stripes'):
        st = c.mat(f['stripes'], 1, f.get('stripes_first'))
        for yy in (30.5, 33.5): c.fill(c.poly([(mid - W2 + 0.5, yy), (mid + W2 - 0.5, yy), (mid + W2 - 0.8, yy + 1.4), (mid - W2 + 0.8, yy + 1.4)]) & (c.m == bd), st, 0.5)
    if f.get('spots'):
        sp = c.mat(f['spots'], 1, f.get('spots_first'))
        for (sx_, sy_) in ((mid - 3.2, 33.0), (mid + 3.0, 34.0)): c.fill(c.ellipse(sx_, sy_, 1.3, 1.0) & (c.m == bd), sp, 0.5)
    _spine(c, f, mid, 29.4, 34.0)
    for kk, lx in enumerate((mid - W2 + 1.6, mid + W2 - 1.6)):                 # the hind legs: a round thigh, the hock, the paw
        up = 1 if kk == step % 2 else 0
        c.sphere(c.ellipse(lx + (0.4 if kk == 0 else -0.4), 37.0, 2.6, 3.0), bd, lx - 1.5, 35.5, 3.4, 3.6)
        m = limb(c, [(lx, 38.5), (lx - (0.5 if kk == 0 else -0.5), 41.5), (lx, G - up)], [P['leg_w'] + 1.0, P['leg_w'] + 0.2, P['leg_w']], bd)
        if f.get('socks'): c.fill(m & c.rect(0, G - P['sock'] - up, S, S), sk, 0.42)
        c.fill(c.ellipse(lx, G - up + 0.2, P['paw'] * 0.75, 0.9), sk if f.get('socks') else bd, 0.38)
    if P['tail'] == 'stub':                                                    # a short stub over the rump, its tip black
        tm = c.ellipse(mid, 31.0, 1.5, 2.0); c.sphere(tm, bd, mid - 0.6, 30.0, 2.2, 2.4); c.fill(tm & c.rect(0, 28, S, 30), dk, 0.45)
    else:
        tp_ = bez((mid, 31), (mid + sw * 2, 27), (mid + sw * 3.5, 23), 7); tube(c, tp_, P['tail_w'], P['tail_w'] * 0.6, bd)
        if f.get('flame'):
            fl = c.mat(f['flame'], 4, f.get('flame_first', 1)); e = tp_[-1]; _flame(c, fl, (e[0], e[1] + 1.2), P['flame'][0], P['flame'][1], sw * 1.2)
    if f.get('cracks'):
        c.thin_line([(mid - 3, 30), (mid - 1, 33), (mid - 2, 36)], PAL.col(f['cracks'], 3))
        c.thin_line([(mid + 3, 31), (mid + 2, 35)], PAL.col(f['cracks'], 3))
    return finish(c)


def frames(f, P, k=1.0):
    S_ = lambda **kw: side(f, P, k, **kw)
    return [
        S_(legs=((1, -1), (-1, 1)), tail=0.15),                                                   # 0 idle
        S_(head=(0, 1), legs=((1, -1), (-1, 1)), tail=0.35, flick=1),                             # 1 idle: the head dips, the tail lifts
        S_(legs=((4, -4), (-3, 3)), tail=0.1),                                                    # 2 walk: near front reaching, near back pushing
        S_(body=(0, -1), legs=((0, 1), (1, -1)), lift=(0, 2, 2, 0), tail=0.25, flick=1),         # 3 passing: near back and far front swing through
        S_(legs=((-3, 4), (4, -4)), tail=0.1),                                                    # 4 walk: the other diagonal
        S_(body=(0, -1), legs=((1, -1), (0, 1)), lift=(2, 0, 0, 2), tail=0.25, flick=1),         # 5 passing
        S_(body=(-1, 0), head=(0, 2), legs=((3, 1), (2, 2)), tail=0.45, crouch=2, ears_back=True),        # 6 wind-up: gathers, head low
        S_(body=(2, 0), head=(1, 1), legs=((4, -4), (3, -3)), lift=(2, 0, 1, 0), tail=0.0, mouth=True, stretch=1, flick=1),     # 7 strike: a low lunge, jaws open
        S_(body=(-1, 0), head=(-1, 0), legs=((-1, 2), (1, 1)), tail=0.5, ears_back=True, squint=True),    # 8 hurt: flinches back
        S_(body=(-1, 0), head=(0, 3), legs=((4, 2), (3, 2)), tail=0.5, crouch=3, ears_back=True),         # 9 deep wind-up
        S_(body=(1, 0), head=(1, 0), legs=((3, -2), (2, -2)), tail=0.05),                                 # 10 follow-through
        front(f, P, k, 0), front(f, P, k, 1),
        back(f, P, k, 0), back(f, P, k, 1),
    ]


# ------------------------------------------------------------------ the species
LYNX = dict(len=17, back=31, depth=8.2, cx=22.0, haunch=4.6, chest=(4.4, 4.6), chest_dy=0.4, leg_w=2.6, hock=5.2, paw=1.9, sock=3, tail='stub',
            head=(10.8, -2.6), neck_w=2.6, skull=(3.9, 3.5), muzzle=(2.4, 2.4), ear_w=1.35, ear_h=3.7, ear_tip=True, ear_in=False, tufts=True,
            ruff=True, brow=True, fw=6.0, fhead_y=28.6, fhead=(4.8, 4.2),
            spots=((-6.0, -1.6, 1.0), (-2.6, -2.4, 1.0), (0.8, -1.4, 1.0), (-4.4, 1.0, 0.9), (4.0, -2.2, 0.9), (-0.8, 1.4, 0.9)))
HOUND = dict(len=17, back=32, depth=7.4, cx=22.0, haunch=4.0, chest=(4.2, 5.0), chest_dy=1.0, leg_w=2.2, hock=5.6, paw=1.4, sock=3, tail='flame', tail_w=1.4,
             flame=(5.6, 3.6), tuck=True, head=(11.6, -4.8), neck_w=2.2, skull=(3.4, 3.0), muzzle=(4.8, 2.2), ear_w=1.4, ear_h=4.8, ear_tip=False, ear_in=True,
             brow=True, fw=5.4, fhead_y=28.0, fhead=(4.3, 3.8), n_stripes=3)
MAGMA = dict(len=19, back=30, depth=9.0, cx=23.0, haunch=4.8, chest=(5.0, 5.4), chest_dy=0.8, leg_w=2.8, hock=5.4, paw=1.8, sock=3, tail='flame', tail_w=1.8,
             flame=(7.6, 4.6), mane=True, head=(12.0, -2.8), neck_w=3.0, skull=(4.1, 3.5), muzzle=(4.4, 2.8), ear_w=1.6, ear_h=3.6, ear_tip=False, ear_in=False,
             brow=True, fw=6.6, fhead_y=28.4, fhead=(4.9, 4.2),
             cracks=(((-8.5, -2.5), (-6.0, -0.5), (-6.8, 2.5)), ((-3.0, -3.5), (-1.5, -0.6), (-2.4, 2.4)), ((2.6, -3.0), (3.6, 0.0), (5.2, 1.6)), ((-6.0, -0.5), (-3.8, 0.4))))

LYNX_FORMS = [
    {'name': 'common', 'body': 'snow', 'first': 3, 'belly': 'salt', 'belly_first': 3, 'dark': 'ink', 'dark_first': 1, 'spots': 'slate', 'spots_first': 4, 'eye': ('ink', 0)},
    {'name': 'Wildmark', 'body': 'hair_gray', 'first': 2, 'belly': 'salt', 'belly_first': 3, 'dark': 'ink', 'dark_first': 1, 'stripes': 'iron', 'stripes_first': 2, 'eye': ('ink', 0)},
    {'name': 'Dusk', 'body': 'obsidian', 'first': 2, 'belly': 'ui_slate', 'belly_first': 2, 'dark': 'ink', 'dark_first': 0, 'spots': 'fur_fox', 'spots_first': 3, 'socks': 'leaf_autumn', 'socks_first': 3, 'eye': ('petal_yellow', 2), 'nose': ('leaf_autumn', 4)},
    {'name': 'Storm', 'body': 'cloth_navy', 'first': 2, 'belly': 'cloth_blue', 'belly_first': 3, 'dark': 'ink', 'dark_first': 1, 'spots': 'obsidian', 'spots_first': 1, 'fins': 'petal_yellow', 'fins_first': 2, 'eye': ('petal_yellow', 3)},
    {'name': 'Gilded', 'body': 'gold', 'first': 2, 'belly': 'petal_yellow', 'belly_first': 3, 'dark': 'brass', 'dark_first': 0, 'spots': 'brass', 'spots_first': 1, 'eye': ('ink', 0), 'horns': 'marble'},
]
HOUND_FORMS = [
    {'name': 'common', 'body': 'basalt', 'first': 2, 'belly': 'ash', 'belly_first': 5, 'dark': 'ink', 'dark_first': 0, 'stripes': 'ember', 'stripes_first': 2, 'stripes_glow': True,
     'spikes': 'fire', 'spikes_first': 2, 'flame': 'fire', 'eye': ('petal_yellow', 3), 'maw': 'fire'},
    {'name': 'Wildmark', 'body': 'stone_warm', 'first': 1, 'belly': 'ash', 'belly_first': 5, 'dark': 'ink', 'dark_first': 0, 'stripes': 'ink', 'stripes_first': 1, 'socks': 'ink', 'socks_first': 1,
     'spikes': 'magic_gold', 'spikes_first': 1, 'flame': 'magic_gold', 'flame_first': 1, 'eye': ('petal_yellow', 3), 'maw': 'fire'},
    {'name': 'Pale', 'body': 'petal_white', 'first': 1, 'belly': 'salt', 'belly_first': 2, 'dark': 'stone', 'dark_first': 1, 'spikes': 'skin_2', 'spikes_first': 2,
     'flame': 'light_warm', 'flame_first': 0, 'eye': ('petal_red', 1), 'maw': 'cloth_pink'},
    {'name': 'Frost', 'body': 'ice', 'first': 1, 'belly': 'snow', 'belly_first': 4, 'dark': 'slate', 'dark_first': 1, 'stripes': 'slate', 'stripes_first': 3,
     'spikes': 'salt', 'spikes_first': 2, 'flame': 'light_cool', 'flame_first': 0, 'eye': ('cloth_navy', 0), 'maw': 'magic_blue'},
    {'name': 'Gilded', 'body': 'gold', 'first': 2, 'belly': 'petal_yellow', 'belly_first': 3, 'dark': 'brass', 'dark_first': 0, 'spikes': 'petal_white', 'spikes_first': 2,
     'flame': 'fire', 'eye': ('ink', 0), 'horns': 'marble', 'maw': 'fire'},
]
MAGMA_FORMS = [
    {'name': 'enemy', 'body': 'coal', 'first': 1, 'belly': 'basalt', 'belly_first': 3, 'dark': 'ink', 'dark_first': 0, 'flame': 'fire', 'cracks': 'fire',
     'eye': ('petal_yellow', 4), 'maw': 'fire'},
]
SPECIES = {'frost_lynx': (LYNX, LYNX_FORMS, 'tundra'), 'ash_hound': (HOUND, HOUND_FORMS, 'volcanic'), 'foe_magmahound': (MAGMA, MAGMA_FORMS, 'volcanic')}


def rows(sid, k=1.0):
    P_, forms, _ = SPECIES[sid]; return [frames(f, P_, k) for f in forms]


if __name__ == '__main__':
    import sys
    for sid in (sys.argv[1:] or SPECIES):
        rs = rows(sid); preview(sid, rs, SPECIES[sid][1], SPECIES[sid][2]); summary(sid, rs)
