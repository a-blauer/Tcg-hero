# 0.92.0 (cr2): the Tidelands' long bodies: the Mud Eel (Mirefen, 32 px), the Sea Serpent (Saltwind Coast, 64 px), the Mire Leech
# (Mirefen's lesser monster, an enemy, 32 px) and the Brine Eel (the coast's greater monster, an enemy, 48 px).
# MUD EEL: no limbs. One long, smooth, slippery body lying on the ground in S-bends, thickest just behind the head and tapering to a flat
#   tail; a blunt head held a little off the ground, a wide mouth, small eyes set well forward; a low ribbon of FIN along the top of the
#   back from behind the head round the tail tip; two small fins behind the head; a row of pale green dots down each flank. Dark brown
#   above, pale below.
# SEA SERPENT: no limbs. A very long thick body: the hind part lies in a heavy COIL on the ground; the front rears up from it in a tall
#   curve and carries the head high and forward. A long head, a long jaw with fangs, eyes to the sides; behind the head on each side a
#   webbed FIN like an ear; a tall webbed FIN-SAIL down the back of the raised neck; two long whiskers at the snout. Deep blue above, a
#   pale plated belly; the fins gold. The tail ends in a fluke.
# MIRE LEECH: no limbs, no eyes. A fat soft body in rings, flat underneath, tapering toward both ends. It moves like an inchworm: the hind
#   end planted on a round SUCKER, the body arched up in a hump, the front coming down and reaching forward. The front end is a round open
#   MOUTH, a second sucker, red inside, ringed with tiny white teeth. Nearly black, a dull red stripe down each side, a paler belly.
# BRINE EEL: a moray that comes ashore. A long, thick, slippery body, deeper than wide; the hind part in a loose coil; the front rears up
#   and leans forward, mouth open. A continuous yellow FIN along the whole back like a ribbon. A blunt, heavy-jawed head, a small round eye
#   far forward, a wide gape full of needle teeth, the lower jaw jutting. A row of bright yellow spots down each side like portholes.
#   Dark sea-blue above, pale beneath.
# Frames as Creature reads them: 0-1 idle, 2-5 the slither (or the inchworm's loop), 6 wind-up, 7 strike, 8 hurt, 9 deep wind-up,
# 10 follow-through, 11-12 toward you, 13-14 away. Side frames face right.
from art92_cr2_rig import *


def body_tube(c, pts, radii, mat, belly=None, fin=None, fin_h=1.2, spots=None, spot_every=3, rings=None, lit=0.6, belly_k=0.32):
    """A long body along pts (back to front), lit as ONE smooth tube: each pixel takes its surface normal from the nearest point of the
    spine (so there are no bumps where balls meet), light from the top left. Its pale belly is the part of the tube whose normal turns
    down and forward (the underside on the ground, the front of a rising neck): a clean band, no stair steps. Rings: a darker seam
    every few points. Spots: a row of placed dots down the flank. Returns the mask."""
    out = c.blank()
    for i, (x, y) in enumerate(pts):
        r = radii[i]; out |= c.ellipse(x, y, r, r * 0.92)
    out &= ~c.lock
    ys, xs = np.nonzero(out)
    if not len(xs): return out
    P = np.array([(c.X(x), c.Y(y)) for (x, y) in pts]); Rr = np.array([max(0.5, r * c.k) for r in radii])
    px = xs + 0.5; py = ys + 0.5
    # the nearest point on the spine's segments (not its vertices), so the normal turns smoothly along the body
    A = P[:-1]; B = P[1:]; AB = B - A; L2 = np.maximum((AB ** 2).sum(1), 1e-9)
    t = np.clip(((px[:, None] - A[None, :, 0]) * AB[None, :, 0] + (py[:, None] - A[None, :, 1]) * AB[None, :, 1]) / L2[None, :], 0, 1)
    qx = A[None, :, 0] + t * AB[None, :, 0]; qy = A[None, :, 1] + t * AB[None, :, 1]
    rr = Rr[:-1][None, :] + t * (Rr[1:] - Rr[:-1])[None, :]
    d = ((px[:, None] - qx) ** 2 + (py[:, None] - qy) ** 2) / (rr ** 2)
    jj = np.argmin(d, axis=1); ii = np.arange(len(px))
    cx_ = qx[ii, jj]; cy_ = qy[ii, jj]; rq = rr[ii, jj]; tq = t[ii, jj]
    j = np.clip(np.round(jj + tq).astype(int), 0, len(pts) - 1)
    nx = (px - cx_) / rq; ny = (py - cy_) / rq / 0.92
    nn = np.clip(nx * nx + ny * ny, 0, 1); nz = np.sqrt(1 - nn)
    L = LIGHT; lit_v = 0.22 + 0.78 * np.clip(nx * L[0] + ny * L[1] + nz * L[2], 0, 1)
    c.m[ys, xs] = mat; c.l[ys, xs] = lit_v
    for p_ in [p_ for p_ in c.fixed if out[p_[1], p_[0]]]: c.fixed.pop(p_)
    if belly is not None:
        nrm = np.array(front_normals(pts))
        bdir = nrm[j]; dot = nx * bdir[:, 0] + ny * bdir[:, 1]
        sel = dot > belly_k
        c.m[ys[sel], xs[sel]] = belly; c.l[ys[sel], xs[sel]] = 0.45 + 0.4 * np.clip(-ny[sel] * 0.3 + nz[sel] * 0.7, 0, 1)
    if rings is not None:
        for i in range(rings[0], len(pts), rings[1]):
            x, y = pts[i]; r = radii[i]
            c.add(c.ellipse(x, y, r * 0.35, r * 0.95) & ~c.ellipse(x + 0.7, y, r * 0.35, r * 0.95) & out, -0.18)
    if spots is not None:
        col = PAL.col(*spots)
        for i in range(1, len(pts) - 1, spot_every):
            x, y = pts[i]; r = radii[i]
            if r >= 1.6: c.put(x, y + r * 0.1, col)
    return out


def front_normals(pts):
    """For each point of a path, the unit normal on its down-and-forward side."""
    out = []
    for i in range(len(pts)):
        a = pts[max(0, i - 1)]; b = pts[min(len(pts) - 1, i + 1)]; dx, dy = b[0] - a[0], b[1] - a[1]; L = math.hypot(dx, dy) or 1.0
        n1 = (-dy / L, dx / L); n2 = (dy / L, -dx / L)
        out.append(n1 if (n1[1] + 0.6 * n1[0]) >= (n2[1] + 0.6 * n2[0]) else n2)
    return out


def fin_ribbon(c, pts, radii, mat, h=1.4, start=0, stop=None, lit=0.55):
    """A low fin along the top of a body (a ribbon on the upper edge of each ball)."""
    stop = len(pts) if stop is None else stop; m = c.blank()
    for i in range(start, stop):
        x, y = pts[i]; r = radii[i]
        m |= c.ellipse(x, y - r - h * 0.35, max(0.9, r * 0.55), h * 0.75)
    c.fill(m, mat, lit)
    return m


def wave(n, x0, x1, y, amp, phase, cycles=1.2):
    """n points along a gentle S from x0 to x1 (the body lying on the ground in bends, seen from above and in front)."""
    return [(x0 + (x1 - x0) * t, y + amp * math.sin((t * cycles + phase) * 2 * math.pi)) for t in np.linspace(0, 1, n)]


# ------------------------------------------------------------------ the mud eel
def eel_side(f, P, k=1.0, phase=0.0, rear=0.0, lunge=0.0, mouth=0.0, squint=False, coil=0.0):
    """rear: how far the head and neck rise off the ground; lunge: thrown forward; coil: the body bunched (wind-up)."""
    S = P['S']; G = S - 3; c = SC(S, k, 3)
    bd = c.mat(f['body'], 4, f.get('first')); bl = c.mat(f['belly'], 2, f.get('belly_first', ramp_len(f['belly']) - 3))
    fn = c.mat(f['fin'], 2, f.get('fin_first', 1))
    n = P['n']; R = P['r']
    x0 = P['x0'] + coil * 3.0 + lunge * 0.4; x1 = P['x1'] + lunge
    pts = wave(n, x0, x1, G - R - 0.2, P['amp'] * (1 + coil * 0.8), phase, P['cycles'] + coil * 0.4)
    radii = [R * (0.35 + 0.65 * min(1.0, (i / (n * 0.75)) ** 0.7)) for i in range(n)]
    # the head held off the ground: the front few points rise
    for j in range(1, 5):
        i = n - j; t = (5 - j) / 4.0; x, y = pts[i]
        pts[i] = (x, y - rear * t * t - 0.6 * t)
    fin_ribbon(c, pts, radii, fn, h=P['fin_h'], start=2, stop=n - 3)
    body_tube(c, pts, radii, bd, belly=bl, spots=f.get('spots'), spot_every=2)
    hx, hy = pts[-1]; hr = radii[-1] + 0.6
    head = c.ellipse(hx + 1.2, hy - 0.2, hr + 1.0, hr * 0.9)
    c.sphere(head, bd, hx, hy - hr, hr * 1.6, hr * 1.4, amb=0.25)
    c.sphere(c.ellipse(hx + 1.4, hy + hr * 0.5, hr * 0.9, hr * 0.38) & head, bl, hx, hy, hr * 2, hr, amb=0.45)
    # the small fin behind the head
    c.face(c.poly([(hx - 1.4, hy - 0.4), (hx - 2.8, hy + 1.6), (hx - 0.4, hy + 1.0)]), fn, (-0.3, -0.5, 0.8), amb=0.4)
    if mouth > 0:
        c.fill(c.poly([(hx + hr + 1.6, hy - 0.6 - mouth), (hx + 0.4, hy + 0.4), (hx + hr + 1.4, hy + 0.8 + mouth)]), c.mat('cloth_red', 2, 0), 0.3)
    else:
        for (x, y) in line_pts(c.X(hx + hr + 1.8), c.Y(hy + 0.4), c.X(hx + 0.6), c.Y(hy + 0.6)): Canvas.put(c, x, y, PAL.col('ink', 1))
    ex, ey = hx + hr * 0.7 + 0.6, hy - hr * 0.45
    if squint: c.put(ex, ey, PAL.col('ink', 1)); c.put(ex - 1, ey, PAL.col('ink', 1))
    else: c.put(ex, ey, PAL.col(*f['eye']))
    if f.get('crest'):
        cr = c.mat(f['crest'], 2)
        for i in (n // 3, n // 2, 2 * n // 3):
            x, y = pts[i]; r = radii[i]
            c.face(c.poly([(x - 1.0, y - r + 0.4), (x - 0.2, y - r - 2.4), (x + 1.0, y - r + 0.4)]), cr, (-0.5, -0.7, 0.5), amb=0.4)
    if f.get('horns'):
        hn = c.mat(f['horns'], 2)
        c.face(c.poly([(hx - 0.2, hy - hr + 0.6), (hx - 1.2, hy - hr - 2.2), (hx + 0.8, hy - hr + 0.4)]), hn, (-0.5, -0.5, 0.7), amb=0.5)
    return finish(c)


def eel_view(f, P, k=1.0, step=0, away=False):
    """Toward you: the blunt head raised a little, the body going away behind it in bends (higher on screen, farther off). Away: the tail
    toward us and the body going off in bends to the head beyond."""
    S = P['S']; G = S - 3; c = SC(S, k, 4)
    bd = c.mat(f['body'], 4, f.get('first')); bl = c.mat(f['belly'], 2, f.get('belly_first', ramp_len(f['belly']) - 3)); fn = c.mat(f['fin'], 2, f.get('fin_first', 1))
    mid = S / 2.0; R = P['r']; n = 9; sw = (1.0 if step else -1.0)
    pts = [(mid + math.sin(t * 2.6 + (0.8 if step else 0)) * 3.0, G - R - 0.2 - t * P['depth']) for t in np.linspace(0, 1, n)]
    if not away: pts = pts[::-1]
    radii = [R * (0.5 + 0.5 * (i / (n - 1))) for i in range(n)] if not away else [R * (1.0 - 0.6 * (i / (n - 1))) for i in range(n)]
    if not away:
        body_tube(c, pts, radii, bd, belly=None)
        hx, hy = pts[-1]; hr = radii[-1] + 0.6
        head = c.ellipse(hx, hy - 0.6, hr + 0.6, hr)
        c.sphere(head, bd, hx - hr * 0.4, hy - hr * 1.2, hr * 1.6, hr * 1.4, amb=0.25)
        c.sphere(c.ellipse(hx, hy + hr * 0.3, hr * 0.8, hr * 0.4) & head, bl, hx, hy - hr, hr * 2, hr * 1.4, amb=0.5)
        for s_ in (-1, 1): c.put(hx + s_ * (hr * 0.55) - (1 if s_ < 0 else 0), hy - hr * 0.5, PAL.col(*f['eye']))
        for dx in (-1, 0, 1): c.put(hx + dx - 0.5, hy + hr * 0.1, PAL.col('ink', 1))
    else:
        body_tube(c, pts, radii, bd, belly=None)
        fin_ribbon(c, pts, radii, fn, h=P['fin_h'], start=1, stop=n)
    return finish(c)


def eel_frames(f, P, k=1.0):
    E = lambda **kw: eel_side(f, P, k, **kw)
    return [E(rear=1.0), E(rear=1.6, phase=0.04),
            E(phase=0.0, rear=1.0), E(phase=0.25, rear=1.4), E(phase=0.5, rear=1.0), E(phase=0.75, rear=1.4),
            E(coil=0.6, rear=2.4, lunge=-1.0), E(phase=0.1, rear=3.4, lunge=1.0, mouth=1.0), E(coil=0.3, rear=0.6, lunge=-1.0, squint=True),
            E(coil=1.0, rear=3.2, lunge=-1.6, mouth=0.5), E(phase=0.05, rear=2.0, lunge=1.0, mouth=0.4),
            eel_view(f, P, k, 0), eel_view(f, P, k, 1), eel_view(f, P, k, 0, True), eel_view(f, P, k, 1, True)]


# ------------------------------------------------------------------ the coiled ones: the sea serpent and the brine eel
def coil_side(f, P, k=1.0, rise=1.0, lean=0.0, mouth=0.0, squint=False, sway=0.0, roll=0.0, flinch=0.0):
    """The hind part in a coil on the ground, the front rearing out of it. rise: how high the neck stands (0..1.2); lean: the head
    thrown forward (+) or drawn back (-); mouth: the gape; sway: the neck's sway; roll: the coil's turn (the slither); flinch: hurt."""
    S = P['S']; G = S - 3; layers = []
    cx = P['coil'][0]; cw, ch = P['coil'][1], P['coil'][2]; R = P['r']
    cy = G - ch - R * 0.3
    def mats(c):
        return (c.mat(f['body'], 3, f.get('first')), c.mat(f['belly'], 2, f.get('belly_first', ramp_len(f['belly']) - 3)), c.mat(f['fin'], 3, f.get('fin_first', 1)))
    # 1. the back of the coil (the far half of the ring), and the tail with its fluke coming out of it
    c0 = SC(S, k, 2); bd, bl, fn = mats(c0)
    back = [(cx + cw * math.cos(a), cy + ch * math.sin(a)) for a in np.linspace(math.pi * 0.05 + roll, math.pi * 0.95 + roll, 10)][::-1]
    back = [(x, 2 * cy - y) for (x, y) in back]                       # the far side of the ring stands higher on screen
    body_tube(c0, back, [R * 0.92] * len(back), bd, belly=None, rings=(1, 3) if P.get('rings') else None)
    tail = bez(back[0], (back[0][0] - 3.0, back[0][1] + 2.0), (back[0][0] - 5.0, G - 2.0), 6)
    tm = body_tube(c0, tail, [R * 0.85 - i * R * 0.1 for i in range(6)], bd)
    if P.get('fluke'):
        tx, ty = tail[-1]; c0.face(c0.poly([(tx + 0.6, ty), (tx - 3.0, ty - 3.2), (tx - 1.4, ty + 0.4), (tx - 3.2, ty + 2.4)]), fn, (-0.4, -0.6, 0.7), amb=0.4)
    layers.append(flat(c0))
    # 2. the rearing neck, from the right of the coil up and forward to the head, a sail of fin down its back
    c1 = SC(S, k, 3); bd, bl, fn = mats(c1)
    base = (cx + cw * 0.72, cy + ch * 0.2)
    top = (base[0] + P['reach'] * (0.6 + 0.4 * rise) + lean * 3.0, G - P['height'] * rise + abs(lean) * 1.0 + flinch * 2.0)
    ctrl = (base[0] - 3.0 + sway - lean, (base[1] + top[1]) / 2.0 - 2.0)
    neck = bez(base, ctrl, (top[0] - 1.0, top[1] + 1.0), 12)
    radii = [R * (1.0 - 0.28 * i / 11.0) for i in range(12)]
    if P.get('sail'):                                                 # the tall webbed fin-sail down the back of the neck, rooted along the spine
        nrm = front_normals(neck); inner = []; outer = []
        for i in range(1, 11):
            x, y = neck[i]; r = radii[i]; nx, ny = nrm[i]; hgt = P['sail'] * math.sin(math.pi * (i - 0.5) / 10.5) ** 0.8
            inner.append((x - nx * r * 0.6, y - ny * r * 0.6)); outer.append((x - nx * (r + hgt) - 0.6, y - ny * (r + hgt) + 0.4 * hgt))
        sm = c1.poly(inner + outer[::-1])
        c1.sphere(sm, fn, base[0] - 8, top[1] - 4, 10, P['height'], amb=0.4)
        for j in range(1, len(outer) - 1, 2):                          # the sail's spines: darker lines from root to edge
            for (x, y) in line_pts(c1.X(inner[j][0]), c1.Y(inner[j][1]), c1.X(outer[j][0]), c1.Y(outer[j][1])):
                if 0 <= x < c1.w and 0 <= y < c1.h and sm[y, x]: c1.l[y, x] = 0.25
    body_tube(c1, neck, radii, bd, belly=bl, spots=f.get('spots'), spot_every=2)
    if P.get('ribbon'):                                               # the ribbon of fin along the back of the rearing neck
        nrm = front_normals(neck); rm = c1.blank()
        for i in range(1, 11):
            x, y = neck[i]; r = radii[i]; nx, ny = nrm[i]
            rm |= c1.ellipse(x - nx * (r + 0.6), y - ny * (r + 0.6), 0.9, 0.9)
        c1.fill(rm & ~c1.ellipse(-99, -99, 1, 1), fn, 0.6)
    layers.append(flat(c1))
    # 3. the near half of the coil, in front of the neck's root
    c2 = SC(S, k, 4); bd, bl, fn = mats(c2)
    front = [(cx + cw * math.cos(a), cy + ch * math.sin(a)) for a in np.linspace(math.pi * 0.98 + roll, math.pi * 2.02 + roll, 12)]
    front = [(x, 2 * cy - y) for (x, y) in front][::-1]
    front = [(cx + cw * math.cos(a), cy + ch * math.sin(a) * -1 + ch * 0.0) for a in np.linspace(math.pi * 1.0, math.pi * 2.0, 12)]
    front = [(x, cy + (cy - y)) for (x, y) in front]
    body_tube(c2, front, [R] * len(front), bd, belly=bl, spots=None, rings=(0, 3) if P.get('rings') else None)
    if P.get('ribbon'):                                               # on the coil, the fin is a thin line along its top
        for (x, y) in front[1:-1]: c2.fill(c2.rect(x - 0.6, y - R - 0.2, x + 0.7, y - R + 0.8) & c2.ellipse(x, y - 0.4, R + 0.6, R + 0.6), fn, 0.62)
    if f.get('spots'):                                                # the portholes: a row of bright spots down its side
        for (x, y) in front[1:-1:2]: c2.put(x, y - R * 0.1, PAL.col(*f['spots']))
    layers.append(flat(c2))
    # 4. the head: long, with a long jaw; ear-fins; whiskers
    c3 = SC(S, k, 5); bd, bl, fn = mats(c3)
    hx, hy = top; HL, HH = P['head']
    ang = 0.12 * lean - 0.1 * flinch
    skull = c3.ellipse(hx + 1.0, hy - 0.4, HL * 0.55, HH)
    snout = c3.poly([(hx + 1.0, hy - HH * 0.9), (hx + HL, hy - HH * 0.3 + ang * HL), (hx + HL + 0.4, hy + 0.6 + ang * HL), (hx + 1.0, hy + HH * 0.3)])
    c3.sphere(skull | snout, bd, hx - 1.0, hy - HH * 1.4, HL * 1.2, HH * 1.8, amb=0.25)
    jaw_d = mouth * P['gape']
    jaw = c3.poly([(hx - 0.4, hy + HH * 0.2), (hx + HL - 1.0 + P.get('jut', 0.0), hy + 1.2 + jaw_d + ang * HL), (hx + HL - 1.6, hy + 2.2 + jaw_d + ang * HL), (hx - 0.6, hy + HH * 0.95)])
    c3.sphere(jaw, bl, hx, hy - 1, HL, HH * 2, amb=0.4)
    if mouth > 0.2:
        gm = c3.poly([(hx + 0.6, hy + HH * 0.3), (hx + HL - 0.4, hy + 0.7 + ang * HL), (hx + HL - 1.2, hy + 1.2 + jaw_d + ang * HL)])
        c3.fill(gm, c3.mat('cloth_red', 2, 0), 0.3)
    else:
        for (x, y) in line_pts(c3.X(hx + 0.4), c3.Y(hy + HH * 0.35), c3.X(hx + HL), c3.Y(hy + 0.8 + ang * HL)): Canvas.put(c3, x, y, PAL.col('ink', 1))
    if P.get('earfin'):                                               # the webbed fin like an ear, behind the jaw
        ex0, ey0 = hx - 0.6, hy - 0.2; e = P['earfin']
        c3.face(c3.poly([(ex0 + 0.8, ey0 - 1.0), (ex0 - e, ey0 - e * 0.9), (ex0 - e * 0.8, ey0 + 0.2), (ex0 - e * 0.6, ey0 + e * 0.5), (ex0 + 0.6, ey0 + 1.4)]), fn, (-0.4, -0.6, 0.7), amb=0.42)
        c3.add(c3.poly([(ex0, ey0), (ex0 - e, ey0 - e * 0.9), (ex0 - e + 0.6, ey0 - e * 0.9 + 0.8), (ex0, ey0 + 0.6)]), -0.2)
    ex, ey = hx + HL * 0.35, hy - HH * 0.5
    if squint: c3.put(ex, ey + 0.4, PAL.col('ink', 1)); c3.put(ex + 1, ey + 0.4, PAL.col('ink', 1))
    else:
        c3.put(ex, ey, PAL.col(*f['eye']))
        if P['S'] >= 48: c3.put(ex + 1, ey, PAL.col(*f['eye']))
    if f.get('horns'):
        hn = c3.mat(f['horns'], 2)
        c3.face(c3.poly([(hx - 0.4, hy - HH + 0.4), (hx - 2.0, hy - HH - 3.0), (hx + 1.0, hy - HH + 0.2)]), hn, (-0.5, -0.5, 0.7), amb=0.5)
    layers.append(flat(c3))
    img = compose(layers)
    a = np.array(img)
    tcol = PAL.col(f.get('teeth', 'salt'), -1)
    if mouth > 0.2:                                                   # needle teeth along both jaws, placed
        for i in range(P.get('teeth', 3)):
            t = (i + 1.0) / (P.get('teeth', 3) + 1.0)
            for (y_off) in (0.9, 1.4 + jaw_d * 0.8):
                x = int(c3.X(hx + 1.0 + t * (HL - 2.4))); y = int(c3.Y(hy + y_off + ang * HL * t))
                if 0 <= x < a.shape[1] and 0 <= y < a.shape[0] and a[y, x, 3]: a[y, x, :3] = tcol
    if P.get('whiskers'):                                             # two long whiskers from the snout: thin lines, drooping
        wc = PAL.col(f['fin'], 1)
        for (dy, ln) in ((0.0, P['whiskers']), (1.0, P['whiskers'] - 1.4)):
            sx, sy = hx + HL - 0.6, hy + 0.2 + dy + ang * HL
            for (x, y) in curve_pts([(c3.X(sx), c3.Y(sy)), (c3.X(sx + ln * 0.5), c3.Y(sy + 1.0)), (c3.X(sx + ln * 0.8), c3.Y(sy + ln * 0.45))]):
                if 0 <= x < a.shape[1] and 0 <= y < a.shape[0] and a[y, x, 3] == 0: a[y, x, :3] = wc; a[y, x, 3] = 255
    return Image.fromarray(a, 'RGBA')


def coil_view(f, P, k=1.0, step=0, away=False):
    """Toward you: the coil on the ground, the neck rising out of its middle and the head looking at us, the ear-fins spread. Away: the
    coil, the neck rising away with the sail down its back."""
    S = P['S']; G = S - 3; c = SC(S, k, 4)
    bd = c.mat(f['body'], 4, f.get('first')); bl = c.mat(f['belly'], 2, f.get('belly_first', ramp_len(f['belly']) - 3)); fn = c.mat(f['fin'], 3, f.get('fin_first', 1))
    mid = S / 2.0; R = P['r']; cw = P['coil'][1] * 0.9; ch = P['coil'][2]; cy = G - ch - R * 0.3; sw = 0.8 if step else -0.8
    ring = [(mid + cw * math.cos(a), cy + ch * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 24, endpoint=False)]
    for (x, y) in sorted(ring, key=lambda p: p[1]):
        m = c.ellipse(x, y, R, R * 0.9); c.sphere(m, bd, x - R * 0.45, y - R * 0.7, R * 1.4, R * 1.4, amb=0.22)
    top_y = G - P['height'] * 0.95
    neck = [(mid + sw * math.sin(t * math.pi) * 0.8, cy - t * (cy - top_y)) for t in np.linspace(0, 1, 10)]
    radii = [R * (1.0 - 0.25 * i / 9.0) for i in range(10)]
    if away and P.get('sail'):
        sm = c.blank()
        for i in range(2, 9):
            x, y = neck[i]; sm |= c.rect(x - 0.8, y - 0.6, x + 0.8, y + 0.6) | c.ellipse(x, y, radii[i] + P['sail'] * 0.35, 1.2)
        c.sphere(sm, fn, mid - 3, top_y, 6, P['height'], amb=0.4)
    body_tube(c, neck, radii, bd, belly=None if away else bl)
    hx, hy = neck[-1]; HH = P['head'][1]
    if P.get('earfin'):
        e = P['earfin']
        for s_ in (-1, 1): c.face(c.poly([(hx + s_ * 1.6, hy - 1.0), (hx + s_ * (2.0 + e), hy - e * 0.8), (hx + s_ * (1.6 + e * 0.8), hy + e * 0.3), (hx + s_ * 1.4, hy + 1.2)]), fn, (-0.4 * s_, -0.6, 0.7), amb=0.42)
    hm = c.ellipse(hx, hy, HH * 1.15, HH * 1.1)
    c.sphere(hm, bd, hx - HH * 0.5, hy - HH, HH * 2, HH * 2, amb=0.25)
    if not away:
        c.sphere(c.ellipse(hx, hy + HH * 0.55, HH * 0.8, HH * 0.5) & hm, bl, hx, hy, HH * 2, HH, amb=0.45)
        for s_ in (-1, 1): c.put(hx + s_ * HH * 0.6 - (1 if s_ < 0 else 0), hy - HH * 0.3, PAL.col(*f['eye']))
        for dx in (-1, 0, 1): c.put(hx + dx - 0.5, hy + HH * 0.35, PAL.col('ink', 1))
    if f.get('horns'):
        hn = c.mat(f['horns'], 2)
        for s_ in (-1, 1): c.face(c.poly([(hx + s_ * 1.0 - 0.8, hy - HH + 0.4), (hx + s_ * 1.6, hy - HH - 2.6), (hx + s_ * 1.0 + 0.8, hy - HH + 0.4)]), hn, (-0.5, -0.5, 0.7), amb=0.5)
    return finish(c)


def coil_frames(f, P, k=1.0):
    C = lambda **kw: coil_side(f, P, k, **kw)
    return [C(), C(sway=1.0, rise=0.96),
            C(roll=0.0, sway=0.8), C(roll=0.12, sway=0.0, rise=0.94), C(roll=0.24, sway=-0.8), C(roll=0.36, sway=0.0, rise=0.94),
            C(lean=-1.0, rise=1.05, mouth=0.3, sway=1.4), C(lean=1.6, rise=0.85, mouth=1.0), C(lean=-1.4, squint=True, flinch=1.0, sway=1.6),
            C(lean=-1.6, rise=1.12, mouth=0.6, sway=2.0), C(lean=1.0, rise=0.9, mouth=0.5),
            coil_view(f, P, k, 0), coil_view(f, P, k, 1), coil_view(f, P, k, 0, True), coil_view(f, P, k, 1, True)]


# ------------------------------------------------------------------ the mire leech
def leech_side(f, P, k=1.0, hump=1.0, reach=0.0, mouth=0.0, squint=False, rear_x=0.0, front_up=0.0):
    """The inchworm: the hind sucker planted at rear_x, the body arched in a hump (hump 0 flat .. 1.4 high), the front reaching forward
    (reach) and lifted (front_up)."""
    S = P['S']; G = S - 3; c = SC(S, k, 3)
    bd = c.mat(f['body'], 3, f.get('first')); bl = c.mat(f['belly'], 2, f.get('belly_first', ramp_len(f['belly']) - 3))
    st = c.mat(f['stripe'], 2, f.get('stripe_first', 1)); mo = c.mat(f['mouth'], 2, f.get('mouth_first', 1))
    R = P['r']; x0 = P['x0'] + rear_x; x1 = P['x1'] + reach
    L = x1 - x0; hh = P['hump'] * hump
    n = 12; pts = []
    for i, t in enumerate(np.linspace(0, 1, n)):
        x = x0 + L * t; y = G - R * 0.8 - hh * math.sin(math.pi * t) ** 1.2 - front_up * max(0.0, t - 0.7) / 0.3
        pts.append((x, y))
    radii = [R * (0.7 + 0.3 * math.sin(math.pi * (0.15 + 0.7 * t))) for t in np.linspace(0, 1, n)]
    body_tube(c, pts, radii, bd, belly=bl, rings=(1, 2))
    for i in range(1, n - 1):                                          # the dull red stripe down its side
        x, y = pts[i]; r = radii[i]
        c.fill(c.ellipse(x, y + r * 0.15, r * 0.62, 0.55) & c.ellipse(x, y, r, r), st, 0.5)
    # the suckers: the hind one planted, a round disc; the front one a round open mouth, red inside, ringed with tiny teeth
    rx_, ry_ = pts[0]; c.sphere(c.ellipse(rx_ - 0.4, G - 1.0, R * 0.9, R * 0.5) & c.rect(0, 0, S, G + 0.5), bl, rx_ - 1, G - 2, R, R, amb=0.35)
    fx_, fy_ = pts[-1]; mr = R * 0.75 + mouth * 0.4
    c.fill(c.ellipse(fx_ + R * 0.6, fy_ + 0.2, mr * 0.55, mr), mo, 0.45)
    img = finish(c)
    a = np.array(img); tc = PAL.col('salt', 3)
    for ang in np.linspace(-1.2, 1.2, 4):                              # tiny white teeth round the mouth's rim
        x = int(c.X(fx_ + R * 0.6 + math.cos(ang) * mr * 0.2)); y = int(c.Y(fy_ + 0.2 + math.sin(ang) * mr * 0.9))
        if 0 <= x < a.shape[1] and 0 <= y < a.shape[0] and a[y, x, 3]: a[y, x, :3] = tc
    return Image.fromarray(a, 'RGBA')


def leech_view(f, P, k=1.0, step=0, away=False):
    """Toward you: the round red mouth with its ring of teeth, on the front of the arched body. Away: the hind sucker and the hump."""
    S = P['S']; G = S - 3; c = SC(S, k, 4)
    bd = c.mat(f['body'], 3, f.get('first')); bl = c.mat(f['belly'], 2, f.get('belly_first', ramp_len(f['belly']) - 3))
    st = c.mat(f['stripe'], 2, f.get('stripe_first', 1)); mo = c.mat(f['mouth'], 2, f.get('mouth_first', 1))
    mid = S / 2.0; R = P['r'] + 0.4; hy = G - R - (1.0 if step else 0.4) - P['hump'] * 0.35
    hump = c.ellipse(mid, hy - 1.0, R * 1.05, R * 1.6) | c.ellipse(mid, G - R * 0.7, R * 1.1, R * 0.7)
    c.sphere(hump, bd, mid - R * 0.5, hy - R * 1.6, R * 1.6, R * 2.4, amb=0.22)
    for s_ in (-1, 1): c.fill(c.rect(mid + s_ * R * 0.95 - 0.5, hy - R * 0.6, mid + s_ * R * 0.95 + 0.5, G - 1) & hump, st, 0.5)
    if not away:
        mm = c.ellipse(mid, hy + 0.6, R * 0.62, R * 0.62)
        c.fill(mm, mo, 0.45); c.fill(c.ellipse(mid, hy + 0.6, R * 0.3, R * 0.3), c.mat('cloth_red', 1, 0), 0.3)
        for ang in np.linspace(0, 2 * math.pi, 6, endpoint=False): c.put(mid + math.cos(ang) * R * 0.5, hy + 0.6 + math.sin(ang) * R * 0.5, PAL.col('salt', 3))
    else:
        c.sphere(c.ellipse(mid, G - 1.2, R * 0.9, R * 0.5) & c.rect(0, 0, S, G + 0.5), bl, mid - 1, G - 2, R, R, amb=0.35)
    return finish(c)


def leech_frames(f, P, k=1.0):
    Lc = lambda **kw: leech_side(f, P, k, **kw)
    return [Lc(hump=0.9), Lc(hump=1.0, front_up=0.6),
            Lc(hump=1.3, reach=-3.0), Lc(hump=0.7, reach=0.0, front_up=0.8), Lc(hump=0.25, reach=2.0), Lc(hump=0.9, reach=1.0, rear_x=2.0),   # 2-5 the inchworm's loop
            Lc(hump=1.5, reach=-2.0, front_up=1.6), Lc(hump=0.4, reach=3.0, front_up=1.2, mouth=1.0), Lc(hump=1.2, reach=-1.6, squint=True, front_up=-0.4),
            Lc(hump=1.7, reach=-3.0, front_up=2.0, mouth=0.4), Lc(hump=0.6, reach=2.0, mouth=0.6),
            leech_view(f, P, k, 0), leech_view(f, P, k, 1), leech_view(f, P, k, 0, True), leech_view(f, P, k, 1, True)]


# ------------------------------------------------------------------ the species
EEL = dict(S=32, n=14, r=2.4, x0=3.0, x1=24.0, amp=1.4, cycles=1.1, fin_h=1.0, depth=6.0)
SERPENT = dict(S=64, coil=(26.0, 11.0, 4.0), r=4.4, reach=10.0, height=36.0, head=(10.0, 3.2), gape=3.0, sail=5.0, earfin=4.2, whiskers=6.0, fluke=True, teeth=4)
BRINE = dict(S=48, coil=(19.0, 8.0, 3.2), r=3.4, reach=7.0, height=22.0, head=(7.4, 2.8), gape=2.6, ribbon=1.6, teeth=3, jut=1.0, rings=False)
LEECH = dict(S=32, r=3.0, x0=6.0, x1=24.0, hump=5.0)

EEL_FORMS = [
    {'name': 'common', 'body': 'soil', 'first': 3, 'belly': 'fur_cream', 'belly_first': 1, 'fin': 'soil', 'fin_first': 2, 'spots': ('reed', 3), 'eye': ('petal_yellow', 2)},
    {'name': 'Wildmark', 'body': 'clay', 'first': 1, 'belly': 'fur_cream', 'belly_first': 1, 'fin': 'leaf_dark', 'fin_first': 2, 'spots': ('magic_green', 3), 'eye': ('petal_yellow', 2)},
    {'name': 'Pale', 'body': 'petal_white', 'first': 0, 'belly': 'salt', 'fin': 'stone_warm', 'fin_first': 3, 'spots': ('magic_green', 2), 'eye': ('petal_red', 1)},
    {'name': 'Ember', 'body': 'rust', 'first': 0, 'belly': 'cloth_orange', 'fin': 'ember', 'fin_first': 2, 'spots': ('petal_yellow', 3), 'eye': ('petal_yellow', 3), 'crest': 'fire'},
    {'name': 'Gilded', 'body': 'gold', 'first': 1, 'belly': 'petal_yellow', 'fin': 'brass', 'fin_first': 2, 'spots': ('salt', 3), 'eye': ('ink', 0), 'horns': 'marble'},
]
SERPENT_FORMS = [
    {'name': 'common', 'body': 'water', 'first': 2, 'belly': 'snow', 'belly_first': 3, 'fin': 'gold', 'fin_first': 2, 'eye': ('petal_yellow', 3)},
    {'name': 'Wildmark', 'body': 'water_teal', 'first': 1, 'belly': 'foam', 'belly_first': 0, 'fin': 'petal_yellow', 'fin_first': 1, 'eye': ('petal_yellow', 3), 'spots': ('cloth_teal', 0)},
    {'name': 'Pale', 'body': 'snow', 'first': 2, 'belly': 'petal_white', 'fin': 'sand', 'fin_first': 4, 'eye': ('petal_red', 1)},
    {'name': 'Storm', 'body': 'cloth_blue', 'first': 0, 'belly': 'petal_blue', 'belly_first': 2, 'fin': 'magic_gold', 'fin_first': 1, 'eye': ('petal_yellow', 3)},
    {'name': 'Gilded', 'body': 'gold', 'first': 1, 'belly': 'petal_yellow', 'fin': 'salt', 'fin_first': 2, 'eye': ('ink', 0), 'horns': 'marble'},
]
BRINE_FORMS = [
    {'name': 'enemy', 'body': 'cloth_navy', 'first': 1, 'belly': 'snow', 'belly_first': 2, 'fin': 'petal_yellow', 'fin_first': 1, 'spots': ('petal_yellow', 3), 'eye': ('petal_yellow', 3)},
]
LEECH_FORMS = [
    {'name': 'enemy', 'body': 'coal', 'first': 1, 'belly': 'ui_slate', 'belly_first': 2, 'stripe': 'cloth_red', 'stripe_first': 1, 'mouth': 'cloth_red', 'mouth_first': 2},
]

SPECIES = {'mud_eel': (EEL, EEL_FORMS, eel_frames), 'sea_serpent': (SERPENT, SERPENT_FORMS, coil_frames), 'foe_brineeel': (BRINE, BRINE_FORMS, coil_frames),
           'foe_leech': (LEECH, LEECH_FORMS, leech_frames)}


def rows(sid, k=1.0):
    P_, forms, fn = SPECIES[sid]; return [fn(f, P_, k) for f in forms]


if __name__ == '__main__':
    import sys
    args = [a for a in sys.argv[1:] if not a.startswith('-')]
    for sid in (args or SPECIES):
        rs = rows(sid)
        if '--peek' in sys.argv: print(peek(sid, rs)); continue
        install(sid, rs)
