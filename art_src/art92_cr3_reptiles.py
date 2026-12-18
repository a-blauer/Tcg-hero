# 0.92.0 (cr3): the Drylands' lizards and snakes.
# SAND SKINK (Sunscar Dunes, 32 px): a glossy pale sand-coloured cylinder of a lizard with almost no neck, dark bands across the back,
#   a wedge head with small side eyes, four short legs that stick out sideways, a thick tail as long as the body.
# CLAY BASKER (clay_lizard, Bone Barrens, 32 px): stocky, red clay with darker bands and a pale belly, propped up on straightened front
#   legs, a blunt wedge head with a heavy jaw, side eyes, an orange DEWLAP under the throat, a row of short spines along the neck and
#   back, four splayed legs with long toes, a thick tail curling to one side.
# SUN COBRA (Sunscar Dunes, 48 px): reared, golden yellow with dark diamonds down the back, the pale front of the hood and throat, a small
#   blunt head, the hind two thirds coiled on the ground, a fine pointed tail. Spits fire: the hood flares, the head jerks forward.
# GRASS VIPER (Stormcrag Steppe, 32 px): olive with a pale belly and a dark ZIGZAG the whole length of its back, a flat arrow-shaped head
#   wider than the neck, slit-pupil eyes, tight S-bends, a tail tapering to a point. Bites from an S drawn back.
# DUNE STALKER (foe_dunestalker, an enemy of the Sunscar Dunes, 48 px): a horned sand viper that lies buried with only its eyes showing:
#   it rears out of its own small dune, sand-coloured with rust bands, a horn over each glowing amber eye, and spits.
# Frames as Creature reads them: 0-1 idle, 2-5 walk, 6 wind-up, 7 strike, 8 hurt, 9 deep wind-up, 10 follow-through, 11-12 toward you,
# 13-14 away. Side frames face right.
from art92_cr3_rig import *


# ------------------------------------------------------------------ a body along a spine
def spine_body(c, pts, radii, mat, belly=None, belly_k=0.55, belly_dir=None, lit=0.6, amb=0.26):
    """A long round body (a snake, a lizard's trunk and tail) along the spine `pts` (base px), each point a ball of its radius, lit
    from the top left as one tube; the belly (a second material) fills the side of the tube that faces `belly_dir(i)` (default:
    down). Returns the body's mask (output pixels)."""
    n = len(pts); out = c.blank()
    for i, ((x, y), r) in enumerate(zip(pts, radii)):
        m = c.ellipse(x, y, r, r); c.sphere(m & ~out, mat, x - r * 0.25, y - r * 0.35, r + lit, r + lit, amb=amb); out |= m
    if belly is not None:
        bm = c.blank()
        for i, ((x, y), r) in enumerate(zip(pts, radii)):
            dx, dy = belly_dir(i) if belly_dir else (0.0, 1.0)
            bm |= c.ellipse(x + dx * r * (1 - belly_k), y + dy * r * (1 - belly_k), r * belly_k, r * belly_k)
        bm &= out
        c.fill(bm & (c.m == mat), belly, 0.62)
    return out


def along(pts, t):
    """The point and the unit tangent at fraction t (0..1) along a polyline."""
    d = [0.0]
    for i in range(1, len(pts)): d.append(d[-1] + math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]))
    L = d[-1] * min(max(t, 0.0), 1.0)
    for i in range(1, len(pts)):
        if d[i] >= L:
            u = (L - d[i - 1]) / max(1e-6, d[i] - d[i - 1]); x = pts[i - 1][0] + (pts[i][0] - pts[i - 1][0]) * u; y = pts[i - 1][1] + (pts[i][1] - pts[i - 1][1]) * u
            l = max(1e-6, d[i] - d[i - 1]); return (x, y), ((pts[i][0] - pts[i - 1][0]) / l, (pts[i][1] - pts[i - 1][1]) / l)
    l = max(1e-6, math.hypot(pts[-1][0] - pts[-2][0], pts[-1][1] - pts[-2][1]))
    return pts[-1], ((pts[-1][0] - pts[-2][0]) / l, (pts[-1][1] - pts[-2][1]) / l)


def resample(pts, n):
    return [along(pts, i / (n - 1.0))[0] for i in range(n)]


def marks(c, pts, radii_fn, mask, mat, ts, kind, up_sign=-1.0, light=0.36, w=1.0):
    """Dark marks down the top of a body: 'band' (a band across), 'diamond' (a diamond on the back), 'zigzag' (one unbroken zigzag)."""
    if kind == 'zigzag':
        zz = []
        for j, t in enumerate(ts):
            (x, y), (tx, ty) = along(pts, t); nx, ny = -ty * up_sign * -1, tx * up_sign * -1
            r = radii_fn(t); off = (0.15 if j % 2 == 0 else 0.62) * r
            zz.append((x - nx * off, y - ny * off))
        for i in range(len(zz) - 1):
            c.fill(seg_mask(c, zz[i], zz[i + 1], 1.5 * w) & mask, mat, light)
        return
    for t in ts:
        (x, y), (tx, ty) = along(pts, t); nx, ny = ty * up_sign, -tx * up_sign       # the back's side of the tube
        r = radii_fn(t)
        if kind == 'band':
            pts_ = [(x - tx * 0.8 * w + nx * r * 1.3, y - ty * 0.8 * w + ny * r * 1.3), (x + tx * 0.8 * w + nx * r * 1.3, y + ty * 0.8 * w + ny * r * 1.3),
                    (x + tx * 0.8 * w - nx * r * 0.15, y + ty * 0.8 * w - ny * r * 0.15), (x - tx * 0.8 * w - nx * r * 0.15, y - ty * 0.8 * w - ny * r * 0.15)]
        else:
            cx_, cy_ = x + nx * r * 0.55, y + ny * r * 0.55; a_ = 1.3 * w; b_ = r * 0.6
            pts_ = [(cx_ - tx * a_, cy_ - ty * a_), (cx_ + nx * b_, cy_ + ny * b_), (cx_ + tx * a_, cy_ + ty * a_), (cx_ - nx * b_, cy_ - ny * b_)]
        c.fill(c.poly(pts_) & mask, mat, light)


# ------------------------------------------------------------------ lizards
def lizard_side(f, P, k=1.0, body=(0, 0), legs=0, head=(0, 0), tail=0.0, mouth=0.0, squint=False, prop=0.0, dew=0.0, lunge=0.0):
    """legs: the walk phase (0 rest, 1 and 3 one diagonal pair forward, 2 and 4 the other); prop: how far the front legs straighten.
    lunge: the head and front of the body thrown forward (the bite)."""
    S = 32; G = 29; bx, by = body[0], body[1]; layers = []
    y0 = P['body_y'] + by - prop * 1.2; xt, xh = P['tail_x'] + bx, P['head_x'] + bx + lunge
    # the spine: tail tip, hips, shoulders, neck (rising when propped up)
    sp = [(xt, y0 + 1.6 - tail * 2.0), (xt + 4, y0 + 1.0 - tail * 1.0), (xt + 8, y0 + 0.2), (P['hip_x'] + bx, y0), (P['sh_x'] + bx + lunge * 0.5, y0 - prop * 0.8),
          (xh - 2.0, y0 - prop * 1.4 - 0.4 + head[1])]
    pts = resample(bez_chain(sp), 20)
    R = P['r']; radii = [max(0.7, R * (0.30 + 0.70 * min(1.0, (i / 19.0) / 0.55))) for i in range(20)]
    hipx = P['hip_x'] + bx; shx = P['sh_x'] + bx + lunge * 0.5
    # far legs (a step darker), then the body, then near legs; feet splay out with long toes
    phase = [(0, 0, 0, 0), (2, -2, -2, 2), (0, 0, 0, 0), (-2, 2, 2, -2), (0, 0, 0, 0)][legs]
    lift = [(0, 0, 0, 0), (1, 0, 0, 1), (0, 0, 0, 0), (0, 1, 1, 0), (0, 0, 0, 0)][legs]
    def leg(c_, mat, base, dx, up, far, front):
        kx = base[0] + (1.0 if front else -1.0) * 0.4; foot = (base[0] + dx + (1.2 if front else -1.0), G - up)
        knee = (kx + (0.6 if front else -0.6), base[1] + 1.6 - prop * (0.8 if front else 0))
        limb(c_, [base, knee, foot], [P['leg_w'], P['leg_w'] - 0.2, P['leg_w'] - 0.4], mat, far=far)
        tx_ = foot[0] + (1 if front else -1)
        c_.fill(c_.rect(foot[0] - 0.5, foot[1], tx_ + 1.2, foot[1] + 1), mat, 0.42 - (0.2 if far else 0))      # long toes along the ground
    c0 = SC(S, k, 2); bd0 = c0.mat(f['body'], 3, f.get('first'))
    leg(c0, bd0, (shx - 1.0, y0 + 0.6), phase[2], lift[2], True, True); leg(c0, bd0, (hipx - 1.0, y0 + 0.8), phase[3], lift[3], True, False)
    layers.append(flat(c0))
    c = SC(S, k, 4); bd = c.mat(f['body'], 3, f.get('first')); bl = c.mat(f['belly'], 2, f.get('belly_first')); dk = c.mat(f['dark'], 2, f.get('dark_first'))
    m = spine_body(c, pts, radii, bd, bl, belly_k=P.get('belly_k', 0.5))
    if f.get('bands'): marks(c, pts, lambda t: R * (0.30 + 0.70 * min(1.0, t / 0.55)), m & (c.m == bd), dk, P['band_at'], 'band', light=0.3, w=P.get('band_w', 1.0))
    if f.get('spikes') or P.get('spines'):
        spk = c.mat(f.get('spikes', f['dark']), 2, f.get('spikes_first', f.get('dark_first')))
        for t in P.get('spine_at', (0.6, 0.68, 0.76, 0.84, 0.92)):
            (x, y), _ = along(pts, t); r = R
            c.face(c.poly([(x - 0.9, y - r + 0.8), (x + 0.2, y - r - P.get('spine_h', 1.6)), (x + 0.9, y - r + 0.8)]), spk, (-0.4, -0.7, 0.5), amb=0.45)
    if f.get('crystals'):
        cr = c.mat(f['crystals'], 2, f.get('crystals_first'))
        for t in (0.58, 0.74):
            (x, y), _ = along(pts, t); c.face(c.poly([(x - 1.1, y - R + 0.8), (x + 0.1, y - R - 2.4), (x + 1.1, y - R + 0.8)]), cr, (-0.5, -0.7, 0.5), amb=0.4)
    leg(c, bd, (shx, y0 + 0.8), phase[0], lift[0], False, True); leg(c, bd, (hipx, y0 + 1.0), phase[1], lift[1], False, False)
    # the head: a wedge, the jaw dropping to bite; the clay basker's dewlap fans out under the throat
    hx, hy = xh + head[0], y0 - prop * 1.4 + head[1] - 0.4
    if f.get('dewlap'):
        dw = c.mat(f['dewlap'], 2, f.get('dewlap_first')); dd = P.get('dewlap', 0.0) + dew
        c.sphere(c.ellipse(hx - 2.0, hy + 1.6 + dd * 0.6, 1.6 + dd * 0.4, 1.4 + dd * 0.8), dw, hx - 2.4, hy + 1.2, 2.4, 2.4, amb=0.45)
    hl = P['head_l']; hh = P['head_h']; gape = mouth * 1.8
    top = c.poly([(hx - 2.6, hy - hh * 0.55), (hx + hl * 0.45, hy - hh * 0.6), (hx + hl, hy - 0.2), (hx + hl - 0.4, hy + 0.4), (hx - 2.6, hy + 0.5)])
    c.sphere(top, bd, hx - 1, hy - hh, hl, hh + 1)
    jaw = c.poly([(hx - 2.4, hy + 0.2), (hx + hl - 0.6, hy + 0.4 + gape * 0.7), (hx + hl - 1.2, hy + hh * 0.45 + gape), (hx - 2.0, hy + hh * 0.5)])
    c.face(jaw, bl, (0, 0.4, 1.0), amb=0.45)
    if mouth > 0.2: c.fill(c.poly([(hx - 0.5, hy + 0.4), (hx + hl - 0.6, hy + 0.5), (hx + hl - 1.2, hy + 0.5 + gape * 0.8)]), c.mat('petal_red', 2, 1), 0.4)
    if f.get('horns'):
        hn = c.mat(f['horns'], 2, f.get('horns_first')); c.face(c.poly([(hx - 1.6, hy - hh * 0.5), (hx - 2.8, hy - hh * 0.5 - 2.0), (hx - 0.4, hy - hh * 0.55)]), hn, (-0.5, -0.5, 0.7), amb=0.5)
    ex, ey = hx + hl * 0.25, hy - hh * 0.2
    if squint: c.put(ex - 1, ey, PAL.col('ink', 1)); c.put(ex, ey, PAL.col('ink', 1))
    else: c.put(ex, ey, PAL.col(*f['eye']))
    layers.append(flat(c))
    return compose(layers)


def bez_chain(pts, per=5):
    """A smooth path through points (quadratic pieces through the midpoints)."""
    if len(pts) < 3: return pts
    out = [pts[0]]; mids = [((pts[i][0] + pts[i + 1][0]) / 2.0, (pts[i][1] + pts[i + 1][1]) / 2.0) for i in range(len(pts) - 1)]
    out += bez(pts[0], pts[0], mids[0], 2)[1:]
    for i in range(1, len(pts) - 1): out += bez(mids[i - 1], pts[i], mids[i], per)[1:]
    out += [pts[-1]]
    return out


def lizard_front(f, P, k=1.0, step=0, back=False):
    """Toward you: the wedge head, two eyes on its sides, the front legs splayed out to either side, the body running back behind.
    Away: the tail coming toward you and the hind legs splayed."""
    S = 32; G = 29; c = SC(S, k, 5 if back else 4); bd = c.mat(f['body'], 3, f.get('first')); bl = c.mat(f['belly'], 2, f.get('belly_first'))
    dk = c.mat(f['dark'], 2, f.get('dark_first')); mid = 16; y0 = P['body_y'] + 0.6 - P.get('front_prop', 0.0)
    for sgn in (-1, 1):                                                  # far (hind or front) legs, small, behind
        up = 1 if (sgn > 0) == (step % 2 == 1) else 0
        limb(c, [(mid + sgn * 2.4, y0 - 0.6), (mid + sgn * 4.4, y0 - 0.2), (mid + sgn * 5.0, G - 1 - up)], [1.4, 1.2, 1.2], bd, far=True)
    c.sphere(c.ellipse(mid, y0 - 1.6, P['r'] * 0.9, P['r'] * 0.8), bd, mid - 1, y0 - 2.6, P['r'] + 1, P['r'])
    if f.get('spikes') or P.get('spines'):
        spk = c.mat(f.get('spikes', f['dark']), 2, f.get('spikes_first', f.get('dark_first')))
        c.face(c.poly([(mid - 0.9, y0 - 2.6 - P['r'] * 0.6), (mid, y0 - 4.6 - P['r'] * 0.6), (mid + 0.9, y0 - 2.6 - P['r'] * 0.6)]), spk, (-0.4, -0.7, 0.5), amb=0.45)
    if back:
        tp = [(mid, y0 + 0.4), (mid + (1 if step else -1) * 1.0, y0 + 2.4), (mid + (1 if step else -1) * 1.6, G)]
        tube(c, bez(tp[0], tp[1], tp[2], 7), P['r'] * 0.8, 0.8, bd)
        if f.get('bands'):
            for yy in (y0 - 2.4, y0 + 0.6): c.fill(c.rect(mid - 3, yy, mid + 3, yy + 1) & (c.m == bd), dk, 0.36)
    for sgn in (-1, 1):
        up = 1 if (sgn > 0) == (step % 2 == 0) else 0
        limb(c, [(mid + sgn * 2.0, y0), (mid + sgn * 4.6, y0 + 0.6), (mid + sgn * 5.4, G - up)], [1.6, 1.4, 1.4], bd)
        c.fill(c.rect(mid + sgn * 5.4 - 1.0, G - up, mid + sgn * 5.4 + 1.2, G - up + 1), bd, 0.42)
    if not back:
        hy = y0 - 0.6 - P.get('front_head_up', 0.0)
        if f.get('dewlap'):
            dw = c.mat(f['dewlap'], 2, f.get('dewlap_first')); c.sphere(c.ellipse(mid, hy + 2.6, 1.6, 1.8), dw, mid - 0.6, hy + 2, 2.4, 2.4, amb=0.45)
        c.sphere(c.poly([(mid - 2.6, hy - 1.6), (mid + 2.6, hy - 1.6), (mid + 2.0, hy + 1.6), (mid - 2.0, hy + 1.6)]), bd, mid - 1, hy - 1.6, 3, 2.6)
        c.fill(c.poly([(mid - 1.8, hy + 1.0), (mid + 1.8, hy + 1.0), (mid + 1.2, hy + 2.0), (mid - 1.2, hy + 2.0)]), bl, 0.6)
        if f.get('horns'):
            hn = c.mat(f['horns'], 2, f.get('horns_first'))
            for sgn in (-1, 1): c.face(c.poly([(mid + sgn * 1.2 - 0.6, hy - 1.4), (mid + sgn * 1.8, hy - 3.4), (mid + sgn * 1.2 + 0.6, hy - 1.4)]), hn, (-0.5, -0.5, 0.7), amb=0.5)
        c.put(mid - 3, hy - 0.4, PAL.col(*f['eye'])); c.put(mid + 2, hy - 0.4, PAL.col(*f['eye']))
    return finish(c)


def lizard_frames(f, P, k=1.0):
    S_ = lambda **kw: lizard_side(f, P, k, **kw)
    pr = P.get('prop', 0.0)
    return [S_(prop=pr), S_(prop=pr, head=(0, -0.4), tail=0.3, dew=0.6),
            S_(prop=pr, legs=1, body=(0, 0)), S_(prop=pr, legs=2, body=(0, -0.4), tail=0.4), S_(prop=pr, legs=3), S_(prop=pr, legs=4, body=(0, -0.4), tail=0.4),
            S_(prop=pr * 0.5, body=(-1, 0.6), head=(-0.4, 0.4), tail=0.6, dew=1.0),                         # 6 wind-up: low, coiled
            S_(prop=pr + 0.6, lunge=2.0, mouth=1.0, tail=-0.2, dew=1.2),                                       # 7 strike: the bite
            S_(prop=pr, body=(-1, -0.6), head=(-0.6, -0.6), tail=0.9, squint=True),                            # 8 hurt
            S_(prop=0.0, body=(-2, 0.8), head=(-0.6, 0.6), tail=0.8, mouth=0.4, dew=1.4),                       # 9 deep wind-up: mouth open, dewlap out
            S_(prop=pr + 0.3, lunge=1.0, mouth=0.4, tail=0.2),                                                  # 10 follow-through
            lizard_front(f, P, k, 0), lizard_front(f, P, k, 1), lizard_front(f, P, k, 0, True), lizard_front(f, P, k, 1, True)]


# ------------------------------------------------------------------ snakes: reared (cobra, dune stalker) and in an S (viper)
def loop_pts(cx, cy, rx, ry, a0, n=22, sweep=2 * math.pi):
    return [(cx + math.cos(a0 + sweep * i / (n - 1.0)) * rx, cy + math.sin(a0 + sweep * i / (n - 1.0)) * ry) for i in range(n)]


def cobra_side(f, P, k=1.0, sway=0.0, rear=0.0, lean=0.0, coil=0, mouth=0.0, squint=False, hood=1.0, spit=0.0, sink=0.0):
    """Reared up from two stacked coils. rear: how high the neck stands (1 = full); lean: the head forward (+) or back (-);
    coil: the coils' phase as it slides (0-3); hood: how far the hood is spread (side on: a flap behind the neck);
    sink: how deep it lies in its own small dune (the dune stalker)."""
    S = 48; G = P.get('G', 44); layers = []
    cx = P['cx']; R = P['r']; ph = [0.0, 0.6, 0.0, -0.6][coil % 4]
    c0 = SC(S, k, 2); bd0 = c0.mat(f['body'], 3, f.get('first')); dk0 = c0.mat(f['dark'], 2, f.get('dark_first'))
    back = loop_pts(cx - 1.6 + ph, G - 5.2, 6.4, 1.8, math.pi * 0.95, 20, math.pi * 1.1)          # the far half of the upper coil
    bm = spine_body(c0, back, [R * 0.95] * 20, bd0)
    marks(c0, back, lambda t: R, bm & (c0.m == bd0), dk0, [0.1, 0.35, 0.6, 0.85], P['pattern'], up_sign=-1.0, light=0.3)
    layers.append(flat(c0))
    c = SC(S, k, 4); bd = c.mat(f['body'], 3, f.get('first')); bl = c.mat(f['belly'], 2, f.get('belly_first')); dk = c.mat(f['dark'], 2, f.get('dark_first'))
    tail = resample(bez_chain([(cx - 7.0 + ph, G - 2.4), (cx - 10.6, G - 1.6), (cx - 13.6 - ph * 0.5, G - 1.4)]), 8)
    spine_body(c, tail, [R * 0.85 * (1 - i / 9.0) + 0.45 for i in range(8)], bd)
    front = loop_pts(cx + ph * 0.6, G - 2.6, 8.0, 2.2, math.pi * 0.98, 24, math.pi * 1.2)          # the near half of the lower coil
    fm = spine_body(c, front, [R] * 24, bd, bl, belly_k=0.42)
    marks(c, front, lambda t: R, fm & (c.m == bd), dk, [0.08, 0.28, 0.48, 0.68, 0.88], P['pattern'], up_sign=-1.0, light=0.36)
    ty = P['top_y'] + (1 - rear) * 6.0 + sink
    base = front[-1]
    neck = [base, (base[0] + 1.6 + sway * 0.4, base[1] - 3.6), (base[0] - 0.4 + lean * 0.5 + sway, (base[1] + ty) / 2.0), (base[0] + 0.8 + lean + sway, ty + 2.6)]
    np_ = resample(bez_chain(neck), 16); rr = [R * (1.05 - 0.2 * i / 15.0) for i in range(16)]
    if P.get('hood'):                                                     # side on, the spread hood is a flap down the back of the neck
        hd = c.mat(f['hood'], 2, f.get('hood_first')); hm = c.blank()
        for j, t in enumerate((0.62, 0.74, 0.86, 0.96)):
            (x, y), (tx, ty_) = along(np_, t); w_ = (0.8 + hood * 1.3) * (0.55 + 0.45 * math.sin(math.pi * (j + 1) / 5.0))
            hm |= c.ellipse(x - w_ * 0.9, y, w_ + 0.6, 1.6)
        c.sphere(hm, hd, np_[10][0] - 3, np_[10][1] - 2, 4, 5, amb=0.3)
    nm = spine_body(c, np_, rr, bd, bl, belly_k=0.5, belly_dir=lambda i: (0.9, 0.25))
    marks(c, np_, lambda t: R, nm & (c.m == bd), dk, (0.15, 0.4), P['pattern'], up_sign=1.0, light=0.36)
    hx, hy = np_[-1][0] + 0.8, np_[-1][1] - 1.0
    hl, hh = P['head_l'], P['head_h']; gape = mouth * 2.0
    c.sphere(c.poly([(hx - 2.0, hy - hh * 0.6), (hx + hl * 0.5, hy - hh * 0.7), (hx + hl, hy - 0.2), (hx + hl - 0.4, hy + 0.6), (hx - 2.0, hy + 0.8)]), bd, hx - 1, hy - hh, hl, hh + 1)
    c.face(c.poly([(hx - 1.6, hy + 0.5), (hx + hl - 0.4, hy + 0.6 + gape * 0.6), (hx + hl - 1.2, hy + hh * 0.5 + gape), (hx - 1.4, hy + hh * 0.55)]), bl, (0, 0.4, 1.0), amb=0.45)
    if mouth > 0.2: c.fill(c.poly([(hx, hy + 0.6), (hx + hl - 0.4, hy + 0.7), (hx + hl - 1.2, hy + 0.7 + gape * 0.8)]), c.mat('petal_red', 2, 1), 0.4)
    if P.get('horned'):
        hn = c.mat(f['horn'], 2, f.get('horn_first')); c.face(c.poly([(hx - 0.2, hy - hh * 0.6), (hx - 0.4, hy - hh * 0.6 - 2.6), (hx + 1.4, hy - hh * 0.65)]), hn, (-0.5, -0.5, 0.7), amb=0.5)
    ex, ey = hx + hl * 0.3, hy - hh * 0.25
    if squint: c.put(ex - 1, ey, PAL.col('ink', 1)); c.put(ex, ey, PAL.col('ink', 1))
    else:
        c.put(ex, ey, PAL.col(*f['eye']))
        if P.get('big_eye'): c.put(ex + 1, ey, PAL.col(*f['eye']))
    if spit > 0:                                                          # a glob of fiery venom just leaving the mouth
        sp_ = c.mat(f.get('spit', 'fire'), 2, f.get('spit_first', 3))
        c.sphere(c.ellipse(hx + hl + 1.4, hy + 0.8, 1.2, 1.0), sp_, hx + hl + 1.0, hy + 0.4, 1.6, 1.4, amb=0.6)
    if sink > 0:                                                          # its own small dune, heaped round the coils
        sd = c.mat(f['sand'], 3, f.get('sand_first'))
        c.sphere(c.poly([(cx - 14.0, G + 0.4), (cx - 9.0, G - 3.0 - sink * 0.6), (cx + 1.0, G - 4.4 - sink * 0.6), (cx + 9.0, G - 2.8), (cx + 12.0, G + 0.4)]), sd, cx - 2, G - 6, 12, 5, amb=0.3)
    layers.append(flat(c))
    return compose(layers)


def cobra_front(f, P, k=1.0, step=0, back=False, sink=0.0):
    """Toward you: the hood spread wide and pale in front, the small head on top, the coils below. Away: the back of the hood with its
    mark, the coils, the tail."""
    S = 48; G = P.get('G', 44); c = SC(S, k, 5 if back else 4); bd = c.mat(f['body'], 3, f.get('first')); bl = c.mat(f['belly'], 2, f.get('belly_first'))
    dk = c.mat(f['dark'], 2, f.get('dark_first')); mid = 24; ty = P['top_y'] + 1.0
    sw = 0.6 if step else -0.6
    lp = resample(bez_chain([(mid - 1, G - 2.0), (mid + 6.0, G - 1.6), (mid + 6.0, G - 4.6), (mid, G - 5.6), (mid - 6.0, G - 4.6), (mid - 6.4, G - 1.6), (mid - 1, G - 1.6)]), 22)
    lm = spine_body(c, lp, [P['r']] * 22, bd, bl if not back else None, belly_k=0.42)
    marks(c, lp, lambda t: P['r'], lm & (c.m == bd), dk, [0.1, 0.3, 0.7, 0.9], P['pattern'], up_sign=-1.0, light=0.36)
    np_ = resample(bez_chain([(mid, G - 5.0), (mid + sw, ty + 9.0), (mid + sw * 0.5, ty + 3.0)]), 12)
    nm = spine_body(c, np_, [P['r'] * (1 - 0.2 * i / 11.0) for i in range(12)], bd)
    hw = P.get('hood_w', 0.0)
    if P.get('hood'):
        hd = c.mat(f['hood'], 2, f.get('hood_first'))
        hm = c.ellipse(mid + sw * 0.5, ty + 5.0, hw, 4.6) | c.ellipse(mid + sw * 0.5, ty + 8.0, hw * 0.6, 3.4)
        c.sphere(hm, bd if back else hd, mid - 1.5, ty + 3, hw + 1, 5, amb=0.3)
        if back:                                                         # the spectacle mark on the back of the hood
            sm = (c.ellipse(mid + sw * 0.5 - 1.8, ty + 4.6, 1.3, 1.3) | c.ellipse(mid + sw * 0.5 + 1.8, ty + 4.6, 1.3, 1.3) | c.rect(mid + sw * 0.5 - 1.8, ty + 5.4, mid + sw * 0.5 + 1.8, ty + 6.2)) & hm
            c.fill(sm, dk, 0.4)
            c.fill((c.ellipse(mid + sw * 0.5 - 1.8, ty + 4.6, 0.5, 0.5) | c.ellipse(mid + sw * 0.5 + 1.8, ty + 4.6, 0.5, 0.5)) & hm, bd, 0.7)
        else:
            c.fill(c.ellipse(mid + sw * 0.5, ty + 6.6, hw * 0.45, 3.6) & hm, bl, 0.62)
    if not P.get('hood') and not back:
        c.sphere(c.ellipse(mid + sw * 0.5, ty + 6.0, P['r'] * 0.6, 2.6), bl, mid, ty + 5, 2, 3, amb=0.5)
    hx = mid + sw * 0.5; hy = ty + 1.4
    c.sphere(c.ellipse(hx, hy, P['head_h'] * 0.85 + 0.4, P['head_h'] * 0.7), bd, hx - 1, hy - 1, 3, 2.6)
    if P.get('horned'):
        hn = c.mat(f['horn'], 2, f.get('horn_first'))
        for sgn in (-1, 1): c.face(c.poly([(hx + sgn * 1.4 - 0.6, hy - 1.0), (hx + sgn * 2.0, hy - 3.4), (hx + sgn * 1.4 + 0.6, hy - 1.0)]), hn, (-0.5, -0.5, 0.7), amb=0.5)
    if not back:
        c.put(hx - 2, hy - 0.4, PAL.col(*f['eye'])); c.put(hx + 1, hy - 0.4, PAL.col(*f['eye']))
    if sink > 0:
        sd = c.mat(f['sand'], 3, f.get('sand_first'))
        c.sphere(c.poly([(mid - 12.0, G + 0.4), (mid - 7.0, G - 4.0 - sink * 0.3), (mid + 7.0, G - 4.0 - sink * 0.3), (mid + 12.0, G + 0.4)]), sd, mid - 2, G - 6, 12, 5, amb=0.3)
    return finish(c)


def cobra_frames(f, P, k=1.0):
    S_ = lambda **kw: cobra_side(f, P, k, **kw); sk = P.get('sink', 0.0)
    return [S_(rear=1.0, sink=sk), S_(rear=0.92, sway=-0.6, sink=sk),
            S_(rear=0.95, coil=0, sway=0.5, sink=sk), S_(rear=0.9, coil=1, sway=0.0, sink=sk), S_(rear=0.95, coil=2, sway=-0.5, sink=sk), S_(rear=0.9, coil=3, sway=0.0, sink=sk),
            S_(rear=1.15, lean=-2.0, hood=1.3, mouth=0.3, sink=sk),                       # 6 wind-up: rears back, hood flared
            S_(rear=1.0, lean=2.2, hood=1.3, mouth=1.0, spit=1.0, sink=sk),               # 7 strike: the spit
            S_(rear=0.8, lean=-1.4, hood=0.6, squint=True, sink=sk),                      # 8 hurt
            S_(rear=1.25, lean=-2.8, hood=1.5, mouth=0.6, sink=sk),                       # 9 deep wind-up
            S_(rear=1.0, lean=1.2, hood=1.1, mouth=0.4, sink=sk),                         # 10 follow-through
            cobra_front(f, P, k, 0, sink=sk), cobra_front(f, P, k, 1, sink=sk), cobra_front(f, P, k, 0, True, sink=sk), cobra_front(f, P, k, 1, True, sink=sk)]


def viper_side(f, P, k=1.0, phase=0.0, draw=0.0, strike=0.0, mouth=0.0, squint=False, tongue=False, lift=0.0):
    """An S-bend along the ground, the neck raised in an S behind the head. phase slides the bends along (the walk); draw pulls the S
    back (the wind-up); strike throws the head forward."""
    S = 32; G = 29; layers = []
    y = G - P['r'] - 0.2
    pts = []
    for i in range(24):
        t = i / 23.0; x = 3.0 + t * 19.0 - draw * 2.0 * t + strike * 2.0 * t ** 2
        yy = y - math.sin(t * math.pi * 1.5 + phase) * (0.6 + 1.0 * t) * (1 - t) * P.get('bend', 1.2) * 1.4
        pts.append((x, yy))
    hx0, hy0 = pts[-1]
    neck = [pts[-1], (hx0 + 2.2 - draw * 1.0 + strike * 1.0, hy0 - 2.6 - lift - draw * 1.0), (hx0 + 1.2 - draw * 2.4 + strike * 3.0, hy0 - 5.0 - lift - draw * 0.6 + strike * 1.6),
            (hx0 + 3.4 - draw * 1.0 + strike * 3.6, hy0 - 6.2 - lift + strike * 2.6)]
    allp = resample(pts + bez_chain(neck)[1:], 30)
    rr = [max(0.6, P['r'] * min(1.0, 0.25 + 1.6 * i / 29.0) * (1.0 if i < 26 else 0.85)) for i in range(30)]
    c = SC(S, k, 4); bd = c.mat(f['body'], 3, f.get('first')); bl = c.mat(f['belly'], 2, f.get('belly_first')); dk = c.mat(f['dark'], 2, f.get('dark_first'))
    m = spine_body(c, allp, rr, bd, bl, belly_k=0.5)
    marks(c, allp, lambda t: P['r'], m & (c.m == bd), dk, [0.06 + i * 0.058 for i in range(16)], 'zigzag', up_sign=-1.0, light=0.34, w=0.9)
    if f.get('moss'):
        ms = c.mat(f['moss'], 2, f.get('moss_first'))
        for t in (0.35, 0.6): (x_, y_), _ = along(allp, t); c.sphere(c.ellipse(x_, y_ - P['r'] + 0.2, 1.4, 1.0), ms, x_ - 0.5, y_ - P['r'] - 0.4, 1.8, 1.4, amb=0.4)
    hx, hy = allp[-1][0] + 0.6, allp[-1][1] - 0.2
    hl, hh = P['head_l'], P['head_h']; gape = mouth * 1.6
    c.sphere(c.poly([(hx - 1.6, hy - hh * 0.55), (hx + hl * 0.4, hy - hh * 0.75), (hx + hl, hy - 0.2), (hx + hl - 0.4, hy + 0.5), (hx - 1.0, hy + hh * 0.5)]), bd, hx - 1, hy - hh, hl, hh + 1)
    c.face(c.poly([(hx - 1.0, hy + 0.4), (hx + hl - 0.4, hy + 0.5 + gape * 0.6), (hx + hl - 1.0, hy + hh * 0.45 + gape), (hx - 0.6, hy + hh * 0.5)]), bl, (0, 0.4, 1.0), amb=0.45)
    if mouth > 0.2: c.fill(c.poly([(hx, hy + 0.5), (hx + hl - 0.4, hy + 0.6), (hx + hl - 1.0, hy + 0.6 + gape * 0.8)]), c.mat('petal_red', 2, 1), 0.4)
    if f.get('horns'):
        hn = c.mat(f['horns'], 2, f.get('horns_first')); c.face(c.poly([(hx - 0.4, hy - hh * 0.6), (hx - 1.4, hy - hh * 0.6 - 1.8), (hx + 0.6, hy - hh * 0.7)]), hn, (-0.5, -0.5, 0.7), amb=0.5)
    ex, ey = hx + hl * 0.35, hy - hh * 0.3
    if squint: c.put(ex - 1, ey, PAL.col('ink', 1)); c.put(ex, ey, PAL.col('ink', 1))
    else: c.put(ex, ey, PAL.col(*f['eye']))
    img = finish(c)
    if tongue and mouth <= 0.2:                                           # the forked tongue, out only with the mouth shut
        a = np.array(img); tc = PAL.col('petal_red', 2); x0, y0 = int(round(c.X(hx + hl + 0.4))), int(round(c.Y(hy + 0.3)))
        for (dx, dy) in ((0, 0), (1, 0), (2, -1), (2, 1)):
            if 0 <= x0 + dx < a.shape[1] and 0 <= y0 + dy < a.shape[0] and a[y0 + dy, x0 + dx, 3] == 0: a[y0 + dy, x0 + dx, :3] = tc; a[y0 + dy, x0 + dx, 3] = 255
        img = Image.fromarray(a, 'RGBA')
    return img


def viper_front(f, P, k=1.0, step=0, back=False):
    S = 32; G = 29; c = SC(S, k, 5 if back else 4); bd = c.mat(f['body'], 3, f.get('first')); bl = c.mat(f['belly'], 2, f.get('belly_first')); dk = c.mat(f['dark'], 2, f.get('dark_first'))
    mid = 16; sw = 0.8 if step else -0.8
    lp = resample(bez_chain([(mid - 1, G - 1.6), (mid + 5.4, G - 1.8), (mid + 4.6, G - 4.2), (mid - 3.4, G - 4.6), (mid - 5.6, G - 2.2), (mid - 2.0, G - 1.2)]), 20)
    lm = spine_body(c, lp, [P['r']] * 20, bd, None if back else bl)
    marks(c, lp, lambda t: P['r'], lm & (c.m == bd), dk, [0.05 + i * 0.09 for i in range(11)], 'zigzag', up_sign=-1.0, light=0.34)
    np_ = resample(bez_chain([(mid - 2.0, G - 4.2), (mid + sw, G - 7.4), (mid + sw * 0.6, G - 9.6)]), 10)
    spine_body(c, np_, [P['r'] * 0.85] * 10, bd, None if back else bl, belly_k=0.5, belly_dir=lambda i: (0, 0.6))
    hx, hy = np_[-1][0], np_[-1][1] - 1.2
    c.sphere(c.poly([(hx - 3.0, hy - 0.6), (hx, hy - 2.0), (hx + 3.0, hy - 0.6), (hx + 1.4, hy + 1.8), (hx - 1.4, hy + 1.8)]), bd, hx - 1, hy - 1.6, 3, 2.4)
    if f.get('horns'):
        hn = c.mat(f['horns'], 2, f.get('horns_first'))
        for sgn in (-1, 1): c.face(c.poly([(hx + sgn * 1.2 - 0.5, hy - 1.2), (hx + sgn * 1.8, hy - 3.0), (hx + sgn * 1.2 + 0.5, hy - 1.2)]), hn, (-0.5, -0.5, 0.7), amb=0.5)
    if not back:
        c.put(hx - 2, hy - 0.4, PAL.col(*f['eye'])); c.put(hx + 1, hy - 0.4, PAL.col(*f['eye']))
    else:
        c.fill(c.poly([(hx - 1.0, hy - 1.2), (hx + 1.0, hy - 1.2), (hx, hy + 1.2)]) & (c.m == bd), dk, 0.36)
    return finish(c)


def viper_frames(f, P, k=1.0):
    S_ = lambda **kw: viper_side(f, P, k, **kw)
    return [S_(phase=0.0, tongue=True), S_(phase=0.3, lift=0.6),
            S_(phase=0.0), S_(phase=1.6), S_(phase=3.1), S_(phase=4.7),
            S_(phase=0.0, draw=1.0, mouth=0.0), S_(phase=0.0, strike=1.0, mouth=1.0), S_(phase=0.8, draw=0.6, squint=True),
            S_(phase=0.0, draw=1.6, mouth=0.6, lift=0.6), S_(phase=0.0, strike=0.5, mouth=0.3),
            viper_front(f, P, k, 0), viper_front(f, P, k, 1), viper_front(f, P, k, 0, True), viper_front(f, P, k, 1, True)]


# ------------------------------------------------------------------ species and forms
SKINK = dict(body_y=26.0, tail_x=3.0, hip_x=13.0, sh_x=20.0, head_x=24.6, r=2.5, leg_w=2.0, head_l=4.6, head_h=2.8, band_at=(0.30, 0.43, 0.56, 0.69, 0.82), band_w=1.0, belly_k=0.36)
CLAY = dict(body_y=25.6, tail_x=4.0, hip_x=13.0, sh_x=19.6, head_x=23.6, r=2.6, leg_w=1.8, head_l=4.4, head_h=3.0, prop=1.0, spines=True, spine_at=(0.56, 0.64, 0.72, 0.80, 0.88),
            band_at=(0.34, 0.48, 0.62), band_w=0.9, front_prop=1.2, front_head_up=0.8)
COBRA = dict(cx=22.0, top_y=23.0, r=2.4, head_l=3.6, head_h=2.6, hood=True, hood_w=4.6, pattern='diamond')
STALKER = dict(cx=22.0, top_y=26.0, r=2.6, head_l=4.4, head_h=3.2, horned=True, pattern='band', sink=1.0, big_eye=True)
VIPER = dict(r=2.1, head_l=3.8, head_h=2.8, bend=1.8)

SKINK_FORMS = [
    {'name': 'common', 'body': 'straw', 'first': 1, 'belly': 'hair_blond', 'belly_first': 2, 'dark': 'wood', 'dark_first': 1, 'bands': True, 'eye': ('ink', 0)},
    {'name': 'Wildmark', 'body': 'reed', 'first': 1, 'belly': 'cloth_yellow', 'belly_first': 3, 'dark': 'leaf', 'dark_first': 2, 'bands': True, 'eye': ('ink', 0)},
    {'name': 'Dusk', 'body': 'obsidian', 'first': 1, 'belly': 'cloth_navy', 'belly_first': 2, 'dark': 'water', 'dark_first': 4, 'bands': True, 'eye': ('petal_yellow', 2)},
    {'name': 'Frost', 'body': 'water_teal', 'first': 5, 'belly': 'snow', 'belly_first': 5, 'dark': 'slate', 'dark_first': 2, 'bands': True, 'crystals': 'crystal_blue', 'crystals_first': 2, 'eye': ('cloth_navy', 0)},
    {'name': 'Gilded', 'body': 'gold', 'first': 2, 'belly': 'cloth_yellow', 'belly_first': 3, 'dark': 'leaf_gold', 'dark_first': 1, 'bands': True, 'horns': 'marble', 'horns_first': 2, 'eye': ('ink', 0)},
]
CLAY_FORMS = [
    {'name': 'common', 'body': 'cloth_red', 'first': 2, 'belly': 'cloth_orange', 'belly_first': 3, 'dark': 'fur_fox', 'dark_first': 1, 'bands': True, 'dewlap': 'fire', 'dewlap_first': 2,
     'spikes': 'fur_fox', 'spikes_first': 1, 'eye': ('ink', 0)},
    {'name': 'Wildmark', 'body': 'brass', 'first': 1, 'belly': 'straw', 'belly_first': 2, 'dark': 'leather', 'dark_first': 1, 'bands': True, 'dewlap': 'magic_green', 'dewlap_first': 1,
     'spikes': 'leather', 'spikes_first': 1, 'eye': ('ink', 0)},
    {'name': 'Dusk', 'body': 'obsidian', 'first': 1, 'belly': 'cloth_navy', 'belly_first': 2, 'dark': 'ink', 'dark_first': 1, 'bands': True, 'dewlap': 'cloth_blue', 'dewlap_first': 2,
     'spikes': 'water', 'spikes_first': 4, 'eye': ('petal_yellow', 2)},
    {'name': 'Storm', 'body': 'obsidian', 'first': 2, 'belly': 'cloth_purple', 'belly_first': 3, 'dark': 'ink', 'dark_first': 1, 'bands': True, 'dewlap': 'magic_gold', 'dewlap_first': 1,
     'spikes': 'petal_yellow', 'spikes_first': 2, 'eye': ('cloth_yellow', 3)},
    {'name': 'Gilded', 'body': 'gold', 'first': 2, 'belly': 'cloth_yellow', 'belly_first': 3, 'dark': 'leaf_gold', 'dark_first': 1, 'bands': True, 'dewlap': 'petal_white', 'dewlap_first': 2,
     'spikes': 'petal_white', 'spikes_first': 2, 'horns': 'marble', 'horns_first': 2, 'eye': ('ink', 0)},
]
COBRA_FORMS = [
    {'name': 'common', 'body': 'brass', 'first': 2, 'belly': 'straw', 'belly_first': 3, 'dark': 'rust', 'dark_first': 1, 'hood': 'brass', 'hood_first': 2, 'eye': ('ink', 0)},
    {'name': 'Wildmark', 'body': 'reed', 'first': 2, 'belly': 'cloth_yellow', 'belly_first': 3, 'dark': 'mud', 'dark_first': 3, 'hood': 'reed', 'hood_first': 2, 'eye': ('ink', 0)},
    {'name': 'Dusk', 'body': 'obsidian', 'first': 1, 'belly': 'cloth_navy', 'belly_first': 2, 'dark': 'water_teal', 'dark_first': 4, 'hood': 'obsidian', 'hood_first': 2, 'eye': ('petal_yellow', 2)},
    {'name': 'Storm', 'body': 'obsidian', 'first': 2, 'belly': 'snow', 'belly_first': 2, 'dark': 'ink', 'dark_first': 1, 'hood': 'wheat', 'hood_first': 2, 'eye': ('cloth_yellow', 3)},
    {'name': 'Gilded', 'body': 'gold', 'first': 2, 'belly': 'cloth_yellow', 'belly_first': 3, 'dark': 'leaf_gold', 'dark_first': 1, 'hood': 'petal_white', 'hood_first': 2, 'eye': ('ink', 0)},
]
STALKER_FORMS = [
    {'name': 'common', 'body': 'sandstone', 'first': 2, 'belly': 'sand', 'belly_first': 5, 'dark': 'rust', 'dark_first': 1, 'horn': 'bark_dark', 'horn_first': 2, 'sand': 'desert', 'sand_first': 3,
     'eye': ('cloth_orange', 3)},
]
VIPER_FORMS = [
    {'name': 'common', 'body': 'skin_goblin', 'first': 1, 'belly': 'cloth_yellow', 'belly_first': 3, 'dark': 'mud', 'dark_first': 2, 'eye': ('cloth_yellow', 3)},
    {'name': 'Wildmark', 'body': 'cloth_green', 'first': 1, 'belly': 'reed', 'belly_first': 3, 'dark': 'leaf_dark', 'dark_first': 1, 'eye': ('cloth_yellow', 3)},
    {'name': 'Dusk', 'body': 'obsidian', 'first': 1, 'belly': 'cloth_navy', 'belly_first': 2, 'dark': 'petal_violet', 'dark_first': 1, 'eye': ('petal_yellow', 2)},
    {'name': 'Bloom', 'body': 'cloth_pink', 'first': 2, 'belly': 'fur_cream', 'belly_first': 3, 'dark': 'cloth_pink', 'dark_first': 0, 'moss': 'leaf', 'moss_first': 3, 'eye': ('ink', 0)},
    {'name': 'Gilded', 'body': 'gold', 'first': 2, 'belly': 'cloth_yellow', 'belly_first': 3, 'dark': 'leaf_gold', 'dark_first': 1, 'horns': 'marble', 'horns_first': 2, 'eye': ('ink', 0)},
]
SPECIES = {'sand_skink': (SKINK, SKINK_FORMS, lizard_frames), 'clay_lizard': (CLAY, CLAY_FORMS, lizard_frames), 'sun_cobra': (COBRA, COBRA_FORMS, cobra_frames),
           'foe_dunestalker': (STALKER, STALKER_FORMS, cobra_frames), 'grass_viper': (VIPER, VIPER_FORMS, viper_frames)}


def rows(sid, k=1.0):
    P_, forms, fn = SPECIES[sid]; return [fn(f, P_, k) for f in forms]


if __name__ == '__main__':
    import sys
    BG = {'sand_skink': PAL.col('desert', 4), 'sun_cobra': PAL.col('desert', 4), 'foe_dunestalker': PAL.col('desert', 4), 'clay_lizard': PAL.col('barrens', 4), 'grass_viper': PAL.col('grass_steppe', 4)}
    for sid in (sys.argv[1:] or SPECIES):
        rs = rows(sid)
        sheet([(n, im) for n, im in zip(FRAME_NAMES, rs[0])], os.path.join(PREVIEW, '%s_frames.png' % sid), scale=4, cols=8, bg=BG[sid], title=sid)
        sheet([(f['name'], fr[0]) for f, fr in zip(SPECIES[sid][1], rs)], os.path.join(PREVIEW, '%s_forms.png' % sid), scale=4, cols=5, bg=BG[sid], title=sid)
        rep = check_frames(sid, rs); print(sid, 'pass', sum(r['pass'] for r in rep), '/', len(rep), 'box', used_box([im for fr in rs for im in fr[:6]]))
        for r in rep:
            if not r['pass']: print(report_line(r))
