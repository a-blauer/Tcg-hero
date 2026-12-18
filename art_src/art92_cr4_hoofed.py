# 0.92.0 (cr4): the High Reaches' hoofed beasts: the Woolly Yak and the Winter Elk (Frostreach, both ridden as mounts), the Quartz Ram and
# the Star Stag (Glimmer Highlands).
# WOOLLY YAK (64): a massive shaggy ox, a hump over the shoulders, a long fur skirt hanging to the knees, short thick legs, the head carried
#   low with a paler muzzle and long cream horns that sweep out and up; a rope tail with a tuft. Its back sits where a rider sits
#   (DB.MOUNTS: cut 27 side on, 30 seen from the front), so its back line is kept on row 34.
# WINTER ELK (64): tall and long-legged, a deep chest, the neck carried high with a dark mane under it, pale rump and belly, broad pale
#   antlers glazed with ice. Ridden too (cut 24, 32): its back line stays on row 37.
# QUARTZ RAM (48): a stocky ram in a thick white fleece, a grey face and legs, great pink crystal horns curled round its ears, and cyan
#   crystals growing from the fleece along its back.
# STAR STAG (64): a slender white deer, very long legs, a violet mane down the neck, golden antlers whose tips bud into violet stars, and
#   a long plumed tail.
# Frames: 0-1 idle, 2-5 walk, 6 wind-up, 7 strike (they charge: head down, horns first), 8 hurt, 9 deep wind-up, 10 follow-through,
# 11-12 toward you, 13-14 away. Side frames face right; feet on row S-3.
from art92_cr4_rig import *


def _hoofleg(c, mat, sock, hoof, f, P, G, hip, foot_dx, up, front, far):
    """One leg, side on: the upper leg is buried in the body; then the forearm (or gaskin), a straight cannon, the fetlock and a dark hoof.
    A front leg bends forward at the knee when lifted; a hind leg bends back at the hock."""
    G = G + 1.0                                                     # 0.92.0 (cr4): the hoof's last row is S-3 (its outline on S-2), as in the front and back views
    lw = P['leg_w']; foot = (hip[0] + foot_dx, G - up); dk = 0.18 if far else 0.0
    if front:
        elbow = (hip[0] - 0.8, hip[1] + P['depth'] * 0.40)
        if up: knee = (foot[0] + 1.2, G - P['knee'] - up * 0.5); fet = (foot[0] - 0.6, G - up - 1.2)
        else: knee = (foot[0] - 0.2, G - P['knee']); fet = (foot[0] + 0.2, G - P['hoof_h'] - 0.6)
        pts = [hip, elbow, knee, fet]; ws = [lw + 2.6, lw + 1.0, lw + 0.1, lw]
    else:
        stifle = (hip[0] + 2.2, hip[1] + P['depth'] * 0.36)
        if up: hock = (foot[0] - 3.0, G - P['hock'] - up * 0.6); fet = (foot[0] - 1.0, G - up - 1.2)
        else: hock = (foot[0] - 2.6, G - P['hock']); fet = (foot[0] - 0.1, G - P['hoof_h'] - 0.6)
        pts = [hip, stifle, hock, fet]; ws = [lw + 3.2, lw + 1.2, lw + 0.1, lw]
    m = limb(c, pts, ws, mat, far=far)
    if f.get('socks'): c.fill(m & c.rect(0, int(fet[1] - P['sock']), c.S, c.S), sock, 0.42 - dk)
    hx, hy = fet[0], fet[1] + 0.4
    hw = lw * 0.5 + 0.45; hh = P['hoof_h']
    hm = c.poly([(hx - hw, hy), (hx + hw, hy), (hx + hw + 0.5, hy + hh), (hx - hw - 0.1, hy + hh)])
    c.fill(hm, hoof, 0.45 - dk)
    return m | hm


def _antlers(c, f, base, spread, P, front=False, side_sign=1):
    """Antlers as lines (thin parts are their own dark line, ART_GUIDE 4): side on, the beam sweeps up and back and the tines point
    forward and up, the first (brow) tine low and level; from the front, two beams spread into a wide U with the tines standing up.
    The beam is a mid tone so it reads as a dark line against snow and sky; the tips are the light tone."""
    beam = PAL.col(f['antler'], f.get('antler_s', 2)); tipc = PAL.col(f.get('antler_tip', f['antler']), f.get('antler_tip_s', 4))
    bx, by = base; H = P['antler_h']; Wd = P.get('antler_w', 1)
    if not front:
        for side_, dx0 in ((-1, -1.4), (1, 0.0)):                      # far antler a little behind and darker, then the near one
            ox = bx + dx0; col_b = beam if side_ > 0 else PAL.darker(beam, 1)
            sweep = P.get('antler_back', 4.5)
            pts = [(ox, by), (ox - sweep * 0.25, by - H * 0.38), (ox - sweep * 0.75, by - H * 0.72), (ox - sweep, by - H)]
            q = curve_pts(pts)
            c.thin_line(pts, col_b, w=Wd if side_ > 0 else 1)
            for t_, ln, ang in P['tines']:
                i = min(len(q) - 1, int(t_ * (len(q) - 1))); x0, y0 = q[i]
                a_ = math.radians(ang); c.thin_line([(x0 + 0.5, y0 + 0.5), (x0 + 0.5 + math.cos(a_) * ln, y0 + 0.5 - math.sin(a_) * ln)], [col_b, col_b, tipc])
            c.thin_line([pts[-1], (pts[-1][0] + 0.6, pts[-1][1] - 1.0)], tipc)
    else:
        for sgn in (-1, 1):
            ox = bx + sgn * 1.4
            pts = [(ox, by), (ox + sgn * spread * 0.55, by - H * 0.30), (ox + sgn * spread * 0.95, by - H * 0.68), (ox + sgn * spread * 0.9, by - H)]
            q = curve_pts(pts); c.thin_line(pts, beam)
            for t_, ln, ang in P['tines']:
                i = min(len(q) - 1, int(t_ * (len(q) - 1))); x0, y0 = q[i]
                c.thin_line([(x0 + 0.5, y0 + 0.5), (x0 + 0.5 - sgn * ln * 0.25, y0 + 0.5 - ln * 0.9)], [beam, beam, tipc])
            c.thin_line([pts[-1], (pts[-1][0], pts[-1][1] - 1.0)], tipc)


def _horns_side(c, f, P, sx, sy, rh):
    """Horns seen side on. 'sweep' (the yak's): out and forward from the poll, then up; 'curl' (the ram's): a thick spiral round the ear."""
    hm = c.mat(f['horn'], 3, f.get('horn_first'))
    kind = P['horns']
    if kind == 'sweep':                                         # out from the poll, forward, then up; the far one rises behind the head
        far = bez((sx - 1.4, sy - rh + 0.8), (sx + 1.6, sy - rh - 0.8), (sx + 1.0, sy - rh - 4.8), 7)
        tube(c, far, 1.2, 0.5, hm, amb=0.16)
        pts = bez((sx - 0.6, sy - rh + 1.6), (sx + 6.0, sy - rh + 1.0), (sx + 5.0, sy - rh - 4.8), 10)
        tube(c, pts, 1.8, 0.6, hm, amb=0.35)
    elif kind == 'curl':                                        # a spiral from the crown, back, down round the ear and forward under it
        R = P['curl']; ox, oy = sx - P['skull'][0] * 0.95, sy + 0.2
        pts = [(sx - 0.4, sy - rh - 0.2)]
        for i, a in enumerate(np.linspace(-1.75, 3.4, 13)):
            r_ = R * (1.0 - 0.32 * i / 12.0); pts.append((ox + r_ * 0.95 * math.cos(math.pi - a), oy + r_ * math.sin(a)))
        tube(c, pts, R * 0.44, R * 0.2, hm, amb=0.32)
        if f.get('horn_glint'): c.put(ox - R * 0.3, oy - R * 0.85, PAL.col(f['horn'], -1))
    elif kind == 'short':
        c.face(c.poly([(sx - 1.4, sy - rh + 1.2), (sx - 2.6, sy - rh - 2.4), (sx + 0.2, sy - rh + 0.6)]), hm, (-0.5, -0.5, 0.7), amb=0.5)


def side(f, P, k=1.0, body=(0, 0), head=(0, 0), legs=((2, -2), (-2, 2)), lift=(0, 0, 0, 0), tail=0.0, mouth=False, crouch=0, ears_back=False,
         squint=False, stretch=0, dip=0.0):
    """legs: ((near front dx, near back dx), (far front dx, far back dx)); lift: (nf, nb, ff, fb) off the ground. dip: how far the head is
    lowered toward a charge (0 carried as usual, 1 horns forward)."""
    S = P['S']; G = S - 3; bx, by = body[0], body[1] + crouch
    L = P['len']; top = P['back']; D = P['depth']
    cx = P['cx'] + bx; cy = top + D / 2.0 + by
    sh = (cx + L * 0.30 + stretch, cy - 0.6); hp = (cx - L * 0.31 - stretch, cy - 0.6)
    (nf, nb), (ff, fb) = legs; lf = lift; layers = []
    # 1. far legs
    c0 = SC(S, k, 2); c0.S = S; bd0 = c0.mat(f['body'], 3, f.get('first')); sk0 = c0.mat(f.get('socks', f['body']), 2, f.get('socks_first')); hf0 = c0.mat(f['hoof'], 2, f.get('hoof_first'))
    lm0 = c0.mat(f.get('legs', f['body']), 3, f.get('legs_first', f.get('first')))
    _hoofleg(c0, lm0, sk0, hf0, f, P, G, (sh[0] - 1.6, sh[1]), ff, lf[2], True, True); _hoofleg(c0, lm0, sk0, hf0, f, P, G, (hp[0] - 1.6, hp[1]), fb, lf[3], False, True)
    layers.append(flat(c0))
    # 2. the tail
    c1 = SC(S, k, 3); bd1 = c1.mat(f['body'], 3, f.get('first'))
    tb = (hp[0] - P['haunch'] + 1.2, top + 2.0 + by)
    if P['tail'] == 'tuft':                                    # a rope tail hanging, with a tuft of long hair at its end
        tp_ = bez(tb, (tb[0] - 2.0, tb[1] + 3.0 - 2.0 * tail), (tb[0] - 2.6 - 2.0 * tail, tb[1] + P['tail_len'] - 3.0 * tail), 8)
        tube(c1, tp_, 1.0, 0.9, bd1)
        tf = c1.mat(f.get('tuft', f['body']), 2, f.get('tuft_first')); e = tp_[-1]
        c1.sphere(c1.poly([(e[0] - 1.6, e[1] - 1.6), (e[0] + 1.4, e[1] - 1.4), (e[0] + 1.0, e[1] + P['tuft']), (e[0] - 0.6, e[1] + P['tuft'] + 0.6), (e[0] - 2.0, e[1] + P['tuft'] - 0.6)]), tf, e[0] - 1, e[1], 2.5, 3)
    elif P['tail'] == 'plume':                                 # a long plumed tail, held out and swinging
        tp_ = bez(tb, (tb[0] - 4.0, tb[1] - 1.0 - 2.0 * tail), (tb[0] - 6.5, tb[1] + 4.0 - 4.0 * tail), 9)
        tf = c1.mat(f.get('tuft', f['body']), 3, f.get('tuft_first')); tube(c1, tp_, 1.4, 2.4, tf)
    else:                                                      # a short stub
        tp_ = bez(tb, (tb[0] - 1.6, tb[1] + 0.4 - 1.0 * tail), (tb[0] - 2.4, tb[1] + 2.2 - 1.6 * tail), 5)
        tf = c1.mat(f.get('tuft', f['body']), 2, f.get('tuft_first')); tube(c1, tp_, 1.5, 1.3, tf)
    layers.append(flat(c1))
    # 3. the body, near legs, neck and head
    c = SC(S, k, 4); c.S = S; bd = c.mat(f['body'], 3, f.get('first')); bl = c.mat(f['belly'], 2, f.get('belly_first', ramp_len(f['belly']) - 3))
    sk = c.mat(f.get('socks', f['body']), 2, f.get('socks_first')); hf = c.mat(f['hoof'], 2, f.get('hoof_first'))
    lm = c.mat(f.get('legs', f['body']), 3, f.get('legs_first', f.get('first')))
    trunk = c.ellipse(cx, cy, L / 2.0 + stretch * 0.5, D / 2.0 - crouch * 0.12)
    haunch = c.ellipse(hp[0] + 1, cy - 0.4, P['haunch'], D / 2.0 + 0.2)
    chest = (sh[0] + 1.0, cy + P['chest_dy']); chm = c.ellipse(chest[0], chest[1], P['chest'][0], P['chest'][1])
    shape = trunk | haunch | chm
    if P.get('hump'): shape |= c.ellipse(sh[0] - 1.6, top + by + P['hump'] * 0.4, L * 0.24, P['hump'])
    if P.get('wool'):                                          # a fleece: the body's edge is a row of round lobes
        wl = c.mat(f['wool'], 3, f.get('wool_first'))
        lobes = [(cx + dx_, cy + dy_, r_, r_ * 0.9) for (dx_, dy_, r_) in P['wool']]
        foliage(c, lobes, wl, (cx - 2, cy - 3), (L / 2.0 + 2, D / 2.0 + 2), rim=0.16, big_k=0.6, amb=0.2)
        body_m = c.m == wl
    else:
        c.sphere(shape, bd, cx - 2.5, cy - 3.0, L / 2.0 + 2.5, D / 2.0 + 2.5)
        bely = cy + D / 2.0 - 1.4 - crouch * 0.12
        if P.get('belly', True): c.sphere(c.ellipse(cx + 0.5, bely, L * 0.30, 1.6) & (c.m == bd), bl, cx, bely - 1, L / 2.0, 3, amb=0.45)
        if P.get('rump'): c.sphere(c.ellipse(hp[0] - P['haunch'] * 0.45, cy - 0.6, P['haunch'] * 0.6, D * 0.36) & (c.m == bd), bl, hp[0] - 2, cy - 2, 3, 4, amb=0.5)
        body_m = c.m == bd
    if P.get('skirt'):                                         # the yak's skirt: long hair hanging from the flank, a fringe at the bottom
        sm = c.mat(f.get('skirt', f['body']), 3, f.get('skirt_first', f.get('first')))
        y0 = cy + 0.5; yb = G - P['skirt'] + crouch * 0.3
        xs = np.linspace(hp[0] - P['haunch'] + 1.2, sh[0] + P['chest'][0] - 0.4, 9)
        pts = [(hp[0] - P['haunch'] + 0.6, y0)]
        for i, x in enumerate(xs): pts.append((x, yb + (1.6 if i % 2 else -0.8)))
        pts.append((sh[0] + P['chest'][0], y0))
        skm = c.poly(pts) & ~shape | (c.poly(pts) & c.rect(0, int(cy + D * 0.25), S, S))
        c.sphere(skm, sm, cx - 3, cy - 2, L / 2.0 + 2, D / 2.0 + 5)
        for x in xs[2:-1:3]: c.thin_line([(x, cy + D * 0.35), (x - 0.4, yb - 0.8)], PAL.col(f.get('skirt', f['body']), max(1, (f.get('skirt_first') or 2) - 1)))
    if f.get('saddle'):
        sd = c.mat(f['saddle'], 2, f.get('saddle_first')); c.sphere(c.ellipse(cx - 0.5, top + 1.8 + by, L / 2.0 - 2.5, 2.2) & body_m, sd, cx - 2, top + by, L / 2.0, 3)
    if f.get('spots'):
        sp = c.mat(f['spots'], 1, f.get('spots_first'))
        for (sx_, sy_, r_) in P.get('spots', ()): c.fill(c.ellipse(cx + sx_, cy + sy_, r_ * 1.3, r_) & body_m, sp, 0.5)
    if f.get('stripes'):
        st = c.mat(f['stripes'], 1, f.get('stripes_first'))
        for i in range(4):
            x0 = cx - L * 0.30 + i * L * 0.19
            c.fill(c.poly([(x0 - 0.5, top + by - 0.5), (x0 + 1.4, top + by - 0.5), (x0 + 0.9, top + by + D * 0.5), (x0 - 0.8, top + by + D * 0.45)]) & body_m, st, 0.5)
    _hoofleg(c, lm, sk, hf, f, P, G, sh, nf, lf[0], True, False); _hoofleg(c, lm, sk, hf, f, P, G, hp, nb, lf[1], False, False)
    if P.get('skirt'):                                         # the skirt hangs in front of the near legs' tops too
        sm2 = c.mat(f.get('skirt', f['body']), 3, f.get('skirt_first', f.get('first')))
        c.sphere(skm & c.rect(0, 0, S, int(G - P['skirt'] + 1)), sm2, cx - 3, cy - 2, L / 2.0 + 2, D / 2.0 + 5)
    # back crest: crystals (the ram), a mane (the stag), spikes, fins or moss on the forms that grow them
    _crest(c, f, P, cx, top + by, L)
    # neck and head
    ang = math.radians(P['neck_ang'] - 34 * dip)
    nl = P['neck_len']; hd = (sh[0] + 1.0 + math.cos(ang) * nl + head[0], sh[1] - 2.0 - math.sin(ang) * nl + head[1])
    nw = P['neck_w']
    neck = c.poly([(sh[0] - nw, top + 0.6 + by), (hd[0] - 1.8, hd[1] - 2.0), (hd[0] + 1.6, hd[1] + 1.6), (sh[0] + nw + 1.0, cy + 1.6)])
    c.sphere(neck, bd, sh[0], top + by - 1, 5, 5)
    if P.get('mane_neck'):                                     # a dark mane under the neck (the elk), or a flowing mane on top (the stag)
        mm = c.mat(f['mane'], 3, f.get('mane_first'))
        if P['mane_neck'] == 'under':
            c.sphere(c.poly([(sh[0] + 1.0, cy - 1.0), (hd[0] - 0.6, hd[1] + 1.6), (hd[0] - 1.6, hd[1] + 4.6), (sh[0] + 2.6, cy + 3.6)]), mm, sh[0], cy - 1, 4, 4, amb=0.3)
        else:
            pts = [(sh[0] - nw - 1.0, top + by + 0.6), (hd[0] - 2.6, hd[1] - 2.6), (hd[0] - 1.0, hd[1] - 3.6), (hd[0] - 1.4, hd[1] - 1.4), (sh[0] - nw + 2.4, top + by + 1.6)]
            c.sphere(c.poly(pts), mm, hd[0] - 3, hd[1] - 3, 5, 5, amb=0.3)
    layers.append(flat(c))
    c = SC(S, k, 6); c.S = S                                   # the head is a layer of its own: an inner line parts it from the neck
    sx, sy = hd; rw, rh = P['skull']
    hl = c.mat(f.get('face', f['body']), 3, f.get('face_first', f.get('first')))
    skull = c.ellipse(sx, sy, rw, rh); c.sphere(skull, hl, sx - 1, sy - 1.2, rw + 0.8, rh + 0.8)
    mL, mH = P['muzzle']; drop = P['drop'] + 2.0 * dip
    md = (math.cos(math.radians(-drop * 8)), 0)
    tip = (sx + rw * 0.4 + mL, sy + drop)
    snout = c.poly([(sx + 0.4, sy - rh * 0.75), (tip[0] - 0.6, tip[1] - mH * 0.5), (tip[0] + 0.4, tip[1] + mH * 0.15), (tip[0] - 0.2, tip[1] + mH * 0.55), (sx + 0.2, sy + rh * 0.9)])
    c.face(snout, hl, (0.15, -0.55, 0.8), amb=0.38)
    mz = c.mat(f.get('muzzle', f.get('face', f['body'])), 2, f.get('muzzle_first'))
    c.fill(c.ellipse(tip[0] - 0.8, tip[1] + 0.2, mH * 0.55 + 0.3, mH * 0.55) & snout, mz, 0.55)
    if mouth: c.thin_line([(tip[0] - 2.8, tip[1] + mH * 0.35), (tip[0] - 0.2, tip[1] + mH * 0.5)], PAL.col('ink', 1))
    c.put(tip[0] - 0.2, tip[1] - 0.2, PAL.col('ink', 1))                       # the nostril
    # the ear: a leaf behind the skull, laid back when it is hurt or charging
    ea = c.mat(f.get('face', f['body']), 2, f.get('face_first', f.get('first')))
    eb = (sx - rw * 0.4, sy - rh * 0.5); ang_e = math.radians(150 if not ears_back else 172)
    etip = (eb[0] + math.cos(ang_e) * P['ear'], eb[1] - math.sin(ang_e) * P['ear'] * 0.8)
    nxe, nye = -math.sin(ang_e) * 1.1, -math.cos(ang_e) * 1.1
    c.face(c.poly([(eb[0] + nxe, eb[1] + nye), ((eb[0] + etip[0]) / 2.0 + nxe * 1.3, (eb[1] + etip[1]) / 2.0 + nye * 1.3), etip, ((eb[0] + etip[0]) / 2.0 - nxe * 0.8, (eb[1] + etip[1]) / 2.0 - nye * 0.8), (eb[0] - nxe, eb[1] - nye)]), ea, (-0.3, -0.7, 0.6), amb=0.32)
    ex_, ey_ = sx + rw * 0.2, sy - rh * 0.25
    if squint:
        c.put(ex_ - 1, ey_ + 0.5, PAL.col('ink', 1)); c.put(ex_, ey_ + 0.5, PAL.col('ink', 1))
    else: c.put(ex_, ey_, PAL.col(*f['eye']))
    if P.get('forelock'):                                      # a shock of hair on the brow, between the horns
        fm_ = c.mat(f.get('skirt', f['body']), 2, f.get('skirt_first', f.get('first')))
        c.sphere(c.poly([(sx - rw * 0.8, sy - rh * 0.5), (sx - 0.2, sy - rh - 0.8), (sx + rw * 0.6, sy - rh * 0.6), (sx + rw * 0.2, sy + 0.4), (sx - rw * 0.6, sy + 0.8)]), fm_, sx - 1, sy - rh, rw, rh, amb=0.3)
    if P.get('horns'): _horns_side(c, f, P, sx, sy, rh)
    elif f.get('horns_g'): _horns_side(c, dict(f, horn=f['horns_g']), dict(P, horns='short'), sx, sy, rh)
    if P.get('antler_h'): _antlers(c, f, (sx - rw * 0.3, sy - rh + 0.2), 0, P)
    layers.append(flat(c))
    return compose(layers)


def _crest(c, f, P, cx, top, L, front=False, mid=None, y=None):
    """What grows along the back. Side on: a row along the spine; front=True: a pair over the shoulders."""
    for key in ('crystals', 'spikes', 'fins', 'moss'):
        if not f.get(key): continue
        mt = c.mat(f[key], 3, f.get(key + '_first'))
        pos = P.get('crest', ((-0.28, 2.6), (-0.10, 3.4), (0.08, 3.0), (0.24, 2.2)))
        if front:
            pos = ((-1, 2.8), (1, 2.8)) if key != 'crystals' else ((-1, 3.2), (0, 4.0), (1, 3.2))
            for (t_, h_) in pos:
                x0 = mid + t_ * P['fw'] * 0.55
                if key == 'crystals': shard(c, mt, (x0, y + 1.2), (x0 + t_ * 0.8, y - h_), 2.4)
                elif key == 'moss': c.sphere(c.ellipse(x0, y, 1.8, 1.3), mt, x0 - 0.8, y - 0.8, 2.4, 2.0, amb=0.3)
                else: c.face(c.poly([(x0 - 1.2, y + 1), (x0 + t_ * 0.6, y - h_), (x0 + 1.2, y + 1)]), mt, (-0.5, -0.7, 0.5), amb=0.4)
            continue
        for (t_, h_) in pos:
            x0 = cx + t_ * L
            if key == 'crystals': shard(c, mt, (x0, top + 1.8), (x0 - 0.6, top + 1.2 - h_ - 0.8), 2.6)
            elif key == 'spikes': c.face(c.poly([(x0 - 1.3, top + 1.2), (x0 - 0.2, top + 1.2 - h_), (x0 + 1.4, top + 1.2)]), mt, (-0.5, -0.7, 0.5), amb=0.4)
            elif key == 'fins': c.face(c.poly([(x0 - 2.0, top + 1.2), (x0 + 1.2, top + 1.0 - h_), (x0 + 1.8, top + 1.2)]), mt, (-0.4, -0.7, 0.5), amb=0.45)
            else: c.sphere(c.ellipse(x0, top + 0.6, 1.9, 1.4), mt, x0 - 0.8, top - 0.2, 2.4, 2.0, amb=0.3)


def _head_front(c, f, P, mid, hy, look=1):
    """The head seen from the front: a long face narrowing to the muzzle, eyes on the sides, ears out to the sides, horns or antlers."""
    rw, rh = P['fskull']; hl = c.mat(f.get('face', f['body']), 3, f.get('face_first', f.get('first')))
    mz = c.mat(f.get('muzzle', f.get('face', f['body'])), 2, f.get('muzzle_first'))
    ea = c.mat(f.get('face', f['body']), 2, f.get('face_first', f.get('first')))
    for sgn in (-1, 1):                                        # ears out to the sides
        e0 = (mid + sgn * (rw - 0.6), hy - rh * 0.45); et = (mid + sgn * (rw + P['ear'] * 0.9), hy - rh * 0.3)
        c.face(c.poly([(e0[0], e0[1] - 1.2), et, (e0[0], e0[1] + 1.2)]), ea, (sgn * 0.5, -0.5, 0.7), amb=0.3)
    face = c.ellipse(mid, hy - rh * 0.25, rw, rh * 0.75) | c.poly([(mid - rw * 0.8, hy), (mid + rw * 0.8, hy), (mid + rw * 0.5, hy + P['fmuzzle']), (mid - rw * 0.5, hy + P['fmuzzle'])])
    c.sphere(face, hl, mid - 1.2, hy - rh, rw + 1, rh + 2)
    c.fill(c.ellipse(mid, hy + P['fmuzzle'] - 1.0, rw * (0.7 if P.get('forelock') else 0.55), 1.6 + (0.8 if P.get('forelock') else 0.0)) & face, mz, 0.55)
    if P.get('forelock'):                                      # 0.92.1: the yak's shaggy forelock over the brow, a step lighter, so the face reads against the body
        fl = c.mat(f.get('skirt', f['body']), 3, (f.get('skirt_first') or 1) + 1)
        pts = [(mid - rw - 0.4, hy - rh * 0.55)] + [(mid - rw + i * (2 * rw) / 6.0, hy - rh * 0.05 + (1.2 if i % 2 else 0.0)) for i in range(7)] + [(mid + rw + 0.4, hy - rh * 0.55), (mid + rw * 0.6, hy - rh * 1.05), (mid - rw * 0.6, hy - rh * 1.05)]
        c.sphere(c.poly(pts), fl, mid - 1.5, hy - rh * 1.2, rw + 1, rh)
    c.put(mid - 1.5, hy + P['fmuzzle'] - 1.0, PAL.col('ink', 1)); c.put(mid + 0.5, hy + P['fmuzzle'] - 1.0, PAL.col('ink', 1))
    for sgn in (-1, 1): c.put(mid + sgn * (rw - 1.0) - (1 if sgn < 0 else 0) * 0, hy - rh * 0.25, PAL.col(*f['eye']))
    if P.get('horns') == 'sweep':
        hm = c.mat(f['horn'], 3, f.get('horn_first'))
        for sgn in (-1, 1):
            pts = bez((mid + sgn * (rw - 1.0), hy - rh * 0.8), (mid + sgn * (rw + 4.5), hy - rh * 0.9), (mid + sgn * (rw + 5.0), hy - rh - 4.5), 8)
            tube(c, pts, 1.5, 0.6, hm, amb=0.35)
    elif P.get('horns') == 'curl':                              # from the crown, out and down round each side of the face, the tips forward
        hm = c.mat(f['horn'], 3, f.get('horn_first')); R = P['curl']
        for sgn in (-1, 1):
            ox, oy = mid + sgn * (rw + R * 0.55), hy - rh * 0.05
            pts = [(mid + sgn * (rw * 0.4), hy - rh * 0.95)] + [(ox + sgn * R * 0.75 * math.cos(a), oy + R * 0.9 * math.sin(a)) for a in np.linspace(-2.2, 1.7, 10)]
            tube(c, pts, R * 0.42, R * 0.24, hm, amb=0.32)
    elif f.get('horns_g'):
        hm = c.mat(f['horns_g'], 2)
        for hx_ in (mid - 2.0, mid + 2.0): c.face(c.poly([(hx_ - 1, hy - rh + 0.8), (hx_ + (-0.6 if hx_ < mid else 0.6), hy - rh - 2.6), (hx_ + 1, hy - rh + 0.8)]), hm, (-0.5, -0.5, 0.7), amb=0.5)
    if P.get('antler_h'): _antlers(c, f, (mid, hy - rh + 0.4), P['antler_spread'], P, front=True)


def _fleg(c, f, P, G, x, up, far, lm, sk, hf, top):
    lw = P['leg_w']; S = c.S
    m = limb(c, [(x, top), (x, G - P['hoof_h'] - up - 0.4)], [lw + 1.0, lw + 0.2], lm, far=far)
    if f.get('socks'): c.fill(m & c.rect(0, G - P['hoof_h'] - P['sock'] - up, S, S), sk, 0.42 - (0.18 if far else 0))
    c.fill(c.rect(x - lw * 0.5 - 0.5, G - P['hoof_h'] - up, x + lw * 0.5 + 0.9, G - up + 1), hf, 0.45 - (0.18 if far else 0))


def _mats(c, f):
    bd = c.mat(f['body'], 3, f.get('first')); bl = c.mat(f['belly'], 2, f.get('belly_first', ramp_len(f['belly']) - 3))
    hf = c.mat(f['hoof'], 2, f.get('hoof_first')); sk = c.mat(f.get('socks', f['body']), 2, f.get('socks_first'))
    lm = c.mat(f.get('legs', f['body']), 3, f.get('legs_first', f.get('first')))
    return bd, bl, hf, sk, lm


def _skirt_front(c, f, P, G, mid, W2, cyf, wide=1.0):
    sm = c.mat(f.get('skirt', f['body']), 3, f.get('skirt_first', f.get('first'))); yb = G - P['skirt'] - 0.5; w = W2 + 2.0 * wide; wt = W2 - 0.4
    # 0.92.1: the skirt hangs from the shoulders and flares to a ragged hem of locks (it was a straight-sided box with a shallow zigzag)
    n_ = 12; pts = [(mid - wt, cyf - 2.0), (mid - w + 0.6, cyf + 3.0)] + [(mid - w + i * (2 * w) / n_, yb + (1.8 if i % 2 else -0.6)) for i in range(n_ + 1)] + [(mid + w - 0.6, cyf + 3.0), (mid + wt, cyf - 2.0)]
    c.sphere(c.poly(pts), sm, mid - 3, cyf - 4, W2 + 3, 9)
    for i in (2, 4, 7, 10): x = mid - w + i * (2 * w) / n_; c.thin_line([(x + (0.6 if i < n_ / 2 else -0.6), cyf + 2), (x, yb - 0.4)], PAL.col(f.get('skirt', f['body']), max(0, (f.get('skirt_first') or 2) - 1)))


def front(f, P, k=1.0, step=0):
    """Walking toward you, in three layers with an inner line between: the hind legs (behind, darker); the chest, the shaggy skirt or
    fleece and the front legs apart, one lifted; then the neck and head, its horns or antlers."""
    S = P['S']; G = S - 3; mid = S / 2.0; W2 = P['fw']; cyf = P['fbody_y']; layers = []
    c0 = SC(S, k, 3); c0.S = S; bd0, bl0, hf0, sk0, lm0 = _mats(c0, f)
    for kk, lx in enumerate((mid - W2 + 1.4, mid + W2 - 1.4)): _fleg(c0, f, P, G, lx, 1 if kk != step % 2 else 0, True, lm0, sk0, hf0, cyf + 2)
    layers.append(flat(c0))
    c = SC(S, k, 4); c.S = S; bd, bl, hf, sk, lm = _mats(c, f)
    if P.get('wool'):
        wl = c.mat(f['wool'], 3, f.get('wool_first'))
        foliage(c, [(mid + dx_, cyf + dy_, r_, r_ * 0.9) for (dx_, dy_, r_) in P['fwool']], wl, (mid - 2, cyf - 3), (W2 + 2, 7), rim=0.16, big_k=0.6, amb=0.2)
    else:
        c.sphere(c.ellipse(mid, cyf, W2 + 0.6, P['fbody_h']), bd, mid - 2.5, cyf - 3, W2 + 3, P['fbody_h'] + 2)
        if not P.get('skirt'): c.sphere(c.ellipse(mid, cyf + 1.0, W2 - 2.4, P['fbody_h'] - 2.0), bl, mid - 1, cyf - 0.5, W2, P['fbody_h'], amb=0.5)
    if P.get('skirt'): _skirt_front(c, f, P, G, mid, W2, cyf)
    for kk, lx in enumerate((mid - W2 + 3.2, mid + W2 - 3.2)): _fleg(c, f, P, G, lx, 1 if kk == step % 2 else 0, False, lm, sk, hf, cyf + 2)
    _crest(c, f, P, 0, 0, 1, front=True, mid=mid, y=cyf - P['fbody_h'] + 1.0)
    layers.append(flat(c))
    c2 = SC(S, k, 5); c2.S = S; bd2 = c2.mat(f['body'], 3, f.get('first'))
    if P.get('fneck'):
        nw = P['fneck'][0]
        c2.sphere(c2.poly([(mid - nw - 0.6, cyf - P['fbody_h'] + 2.5), (mid + nw + 0.6, cyf - P['fbody_h'] + 2.5), (mid + nw - 0.6, P['fhead_y'] + 1), (mid - nw + 0.6, P['fhead_y'] + 1)]), bd2, mid - 1.5, P['fhead_y'], 3, 6)
    if P.get('mane_neck'):
        mm = c2.mat(f['mane'], 3, f.get('mane_first'))
        if P['mane_neck'] == 'under': c2.sphere(c2.ellipse(mid, cyf - P['fbody_h'] + 2.4, P['fneck'][0] + 0.6, 3.6), mm, mid - 1, cyf - P['fbody_h'], 4, 4, amb=0.3)
        else: c2.sphere(c2.ellipse(mid - P['fneck'][0] + 0.4, (P['fhead_y'] + cyf - P['fbody_h']) / 2.0 + 1.5, 1.4, 4.0), mm, mid - 2, P['fhead_y'], 2.5, 5, amb=0.3)
    _head_front(c2, f, P, mid, P['fhead_y'])
    layers.append(flat(c2))
    return compose(layers)


def back(f, P, k=1.0, step=0):
    """Walking away, in two layers: the back of the head, its ears and horns or antlers (behind); then the rump with the tail, the hind
    legs (one lifted) with the front legs between them, darker."""
    S = P['S']; G = S - 3; mid = S / 2.0; W2 = P['fw']; cyf = P['fbody_y'] + 0.5; lw = P['leg_w']; layers = []
    hy = P['fhead_y'] - 1.0; rw, rh = P['fskull']
    c1 = SC(S, k, 4); c1.S = S; bd1 = c1.mat(f['body'], 3, f.get('first'))
    hl = c1.mat(f.get('face', f['body']), 3, f.get('face_first', f.get('first')))
    if P.get('antler_h'): _antlers(c1, f, (mid, hy - rh + 0.4), P['antler_spread'], P, front=True)
    if P.get('horns') in ('sweep', 'curl'):
        hm = c1.mat(f['horn'], 3, f.get('horn_first'))
        for sgn in (-1, 1):
            if P['horns'] == 'sweep': pts = bez((mid + sgn * (rw - 1.0), hy - rh * 0.8), (mid + sgn * (rw + 4.5), hy - rh * 0.9), (mid + sgn * (rw + 5.0), hy - rh - 4.5), 8); tube(c1, pts, 1.5, 0.6, hm, amb=0.3)
            else:
                R = P['curl']; ox, oy = mid + sgn * (rw + R * 0.3), hy - rh * 0.1
                pts = [(mid + sgn * rw * 0.5, hy - rh * 0.9)] + [(ox + sgn * R * 0.8 * math.cos(a), oy + R * 0.9 * math.sin(a)) for a in np.linspace(-2.0, 1.6, 8)]
                tube(c1, pts, R * 0.42, R * 0.25, hm, amb=0.3)
    if P.get('fneck'):
        nw = P['fneck'][0]
        c1.sphere(c1.poly([(mid - nw - 0.6, cyf - P['fbody_h'] + 2.5), (mid + nw + 0.6, cyf - P['fbody_h'] + 2.5), (mid + nw - 0.6, hy + 1), (mid - nw + 0.6, hy + 1)]), bd1, mid - 1.5, hy, 3, 6)
    if P.get('mane_neck') == 'top':
        mm = c1.mat(f['mane'], 3, f.get('mane_first')); c1.sphere(c1.ellipse(mid, (hy + cyf - P['fbody_h']) / 2.0 + 1.0, 1.5, 4.4), mm, mid - 1, hy, 2.5, 5, amb=0.3)
    c1.sphere(c1.ellipse(mid, hy, rw - 0.4, rh * 0.8), hl, mid - 1.2, hy - rh, rw + 1, rh + 1)
    ea = c1.mat(f.get('face', f['body']), 2, f.get('face_first', f.get('first')))
    for sgn in (-1, 1):
        e0 = (mid + sgn * (rw - 0.8), hy - rh * 0.4); et = (mid + sgn * (rw + P['ear'] * 0.85), hy - rh * 0.3)
        c1.face(c1.poly([(e0[0], e0[1] - 1.1), et, (e0[0], e0[1] + 1.1)]), ea, (sgn * 0.5, -0.5, 0.7), amb=0.3)
    layers.append(flat(c1))
    c = SC(S, k, 5); c.S = S; bd, bl, hf, sk, lm = _mats(c, f)
    for kk, lx in enumerate((mid - W2 + 3.2, mid + W2 - 3.2)):
        up = 1 if kk == step % 2 else 0
        limb(c, [(lx, cyf + 2), (lx, G - P['hoof_h'] - up)], [lw + 0.4, lw], lm, far=True)
        c.fill(c.rect(lx - lw * 0.5 - 0.5, G - P['hoof_h'] - up, lx + lw * 0.5 + 0.9, G - up + 1), hf, 0.27)
    if P.get('wool'):
        wl = c.mat(f['wool'], 3, f.get('wool_first'))
        foliage(c, [(mid + dx_, cyf + dy_, r_, r_ * 0.9) for (dx_, dy_, r_) in P['fwool']], wl, (mid - 2, cyf - 3), (W2 + 2, 7), rim=0.16, big_k=0.6, amb=0.2)
    else:
        c.sphere(c.ellipse(mid, cyf, W2 + 1.0, P['fbody_h']), bd, mid - 2.5, cyf - 3, W2 + 3, P['fbody_h'] + 2)
        if P.get('rump'): c.sphere(c.ellipse(mid, cyf + 0.5, W2 - 1.6, P['fbody_h'] - 1.5), bl, mid - 1, cyf - 1, W2, P['fbody_h'], amb=0.5)
    if P.get('skirt'): _skirt_front(c, f, P, G, mid, W2, cyf - 1.0, wide=1.4)
    _crest(c, f, P, 0, 0, 1, front=True, mid=mid, y=cyf - P['fbody_h'] + 1.2)
    for kk, lx in enumerate((mid - W2 + 1.4, mid + W2 - 1.4)):
        up = 1 if kk == step % 2 else 0
        if not P.get('skirt'): c.sphere(c.ellipse(lx + (0.6 if kk == 0 else -0.6), cyf + P['fbody_h'] * 0.5, 2.8, 3.4), bd if not P.get('wool') else lm, lx - 1.5, cyf, 3.6, 4)
        m = limb(c, [(lx, cyf + P['fbody_h'] * 0.6), (lx - (0.4 if kk == 0 else -0.4), G - P['hock'] * 0.8), (lx, G - P['hoof_h'] - up)], [lw + 1.2, lw + 0.2, lw], lm)
        if f.get('socks'): c.fill(m & c.rect(0, G - P['hoof_h'] - P['sock'] - up, S, S), sk, 0.42)
        c.fill(c.rect(lx - lw * 0.5 - 0.5, G - P['hoof_h'] - up, lx + lw * 0.5 + 0.9, G - up + 1), hf, 0.45)
    tf = c.mat(f.get('tuft', f['body']), 2, f.get('tuft_first')); sw = 1 if step % 2 else -1
    if P['tail'] == 'tuft':
        tp_ = bez((mid, cyf - P['fbody_h'] + 2), (mid + sw * 0.6, cyf), (mid + sw * 1.2, cyf + P['tail_len'] - 2), 7); tube(c, tp_, 1.0, 0.9, bd)
        e = tp_[-1]; c.sphere(c.ellipse(e[0], e[1] + 1.4, 1.6, P['tuft'] * 0.7), tf, e[0] - 0.6, e[1], 2.2, 3)
    elif P['tail'] == 'plume':
        tp_ = bez((mid, cyf - P['fbody_h'] + 2), (mid + sw * 1.2, cyf), (mid + sw * 2.0, cyf + 4), 7); tube(c, tp_, 1.4, 2.2, tf)
    else:
        c.sphere(c.ellipse(mid, cyf - P['fbody_h'] + 2.6, 1.6, 2.0), tf, mid - 0.6, cyf - P['fbody_h'] + 1.6, 2.4, 2.6)
    layers.append(flat(c))
    return compose(layers)


def frames(f, P, k=1.0):
    S_ = lambda **kw: side(f, P, k, **kw)
    return [
        S_(legs=((1, -1), (-1, 1)), tail=0.1),                                                    # 0 idle
        S_(head=(0, 1), legs=((1, -1), (-1, 1)), tail=0.3),                                      # 1 idle: the head dips, the tail swings
        S_(legs=((4, -4), (-3, 3)), tail=0.0),                                                    # 2 walk: near front reaching, near back pushing
        S_(body=(0, -1), legs=((1, 0), (0, -1)), lift=(0, 3, 3, 0), tail=0.2),                    # 3 passing
        S_(legs=((-3, 4), (4, -4)), tail=0.0),                                                    # 4 walk: the other diagonal
        S_(body=(0, -1), legs=((0, -1), (1, 0)), lift=(3, 0, 0, 3), tail=0.2),                    # 5 passing
        S_(body=(-1, 0), head=(-1, -1), legs=((2, 1), (1, 2)), lift=(2, 0, 0, 0), tail=0.4, ears_back=True),       # 6 wind-up: rears its head, paws the ground
        S_(body=(2, 0), head=(1, 1), legs=((4, -4), (3, -3)), lift=(1, 0, 0, 0), tail=0.5, stretch=1, dip=1.0, ears_back=True),   # 7 strike: head down, horns first
        S_(body=(-1, 0), head=(-1, -1), legs=((-1, 2), (1, 1)), tail=0.6, ears_back=True, squint=True, mouth=True),  # 8 hurt: flinches back
        S_(body=(-1, 1), head=(0, 1), legs=((3, 2), (2, 2)), tail=0.4, dip=0.6, ears_back=True),                    # 9 deep wind-up: low, horns ready
        S_(body=(1, 0), head=(1, 0), legs=((3, -2), (2, -2)), tail=0.3, dip=0.4),                                  # 10 follow-through
        front(f, P, k, 0), front(f, P, k, 1),
        back(f, P, k, 0), back(f, P, k, 1),
    ]


# ------------------------------------------------------------------ the species
YAK = dict(S=64, len=28, back=34, depth=17, cx=29, haunch=7.0, chest=(7.0, 8.0), chest_dy=0.5, hump=4.2, leg_w=3.4, knee=8, hock=9.5, hoof_h=2.0, sock=4,
           tail='tuft', tail_len=10, tuft=4, skirt=7, neck_ang=-26, neck_len=7.0, neck_w=5.0, skull=(5.8, 5.0), muzzle=(4.8, 5.0), drop=3.0, ear=3.2, forelock=True,
           horns='sweep', fw=11.0, fbody_y=40, fbody_h=10, fhead_y=38, fskull=(5.8, 5.6), fmuzzle=6.8,      # 0.92.1: the head lower and a little bigger in the front view
          
           spots=((-6, -3, 1.6), (-1, -4, 1.4), (4, -3, 1.5), (-4, 1, 1.4), (1, 0, 1.4)))
ELK = dict(S=64, len=25, back=37, depth=12.5, cx=28, haunch=5.6, chest=(5.6, 6.6), chest_dy=0.8, leg_w=2.4, knee=12, hock=14, hoof_h=2.0, sock=4, rump=True,
           tail='stub', neck_ang=44, neck_len=10.0, neck_w=4.0, skull=(3.8, 3.3), muzzle=(5.8, 3.0), drop=3.0, ear=3.6, mane_neck='under',
           antler_h=15, antler_back=6.5, antler_w=1, tines=((0.12, 4.0, 18), (0.38, 4.6, 40), (0.62, 4.4, 50), (0.86, 3.2, 60)), antler_spread=10,
           fw=7.5, fbody_y=40, fbody_h=8, fhead_y=27, fskull=(3.8, 4.4), fmuzzle=6.4, fneck=(3.4,),
           spots=((-6, -2, 1.3), (-2, -3, 1.2), (2, -2, 1.3), (-4, 1, 1.1)))
RAM = dict(S=48, len=17, back=28, depth=10, cx=22, haunch=4.6, chest=(4.4, 5.0), chest_dy=0.6, leg_w=2.2, knee=6.0, hock=6.6, hoof_h=1.6, sock=3,
           tail='stub', neck_ang=30, neck_len=4.4, neck_w=2.8, skull=(3.4, 3.2), muzzle=(3.6, 2.9), drop=2.2, ear=2.4, horns='curl', curl=3.6,
           wool=((-7.0, -1.0, 3.6), (-4.0, -3.6, 3.6), (-0.5, -4.0, 3.8), (3.0, -3.6, 3.6), (6.0, -1.6, 3.4), (-6.0, 2.2, 3.4), (-1.5, 2.0, 3.8), (3.0, 2.0, 3.6), (6.4, 1.4, 3.0)),
           fwool=((-4.6, -2.0, 3.4), (0, -3.4, 3.6), (4.6, -2.0, 3.4), (-4.4, 2.0, 3.2), (0, 1.6, 3.6), (4.4, 2.0, 3.2)),
           crest=((-0.30, 2.6), (-0.08, 3.6), (0.14, 2.8)),
           fw=6.4, fbody_y=34, fbody_h=6, fhead_y=28, fskull=(3.4, 3.6), fmuzzle=4.4)
STAG = dict(S=64, len=17, back=35, depth=9.0, cx=29, haunch=4.4, chest=(4.4, 5.0), chest_dy=0.6, leg_w=1.9, knee=14.0, hock=16.0, hoof_h=1.8, sock=4, rump=True,
            tail='plume', neck_ang=56, neck_len=10.0, neck_w=2.8, skull=(3.1, 2.8), muzzle=(4.8, 2.4), drop=2.4, ear=3.2, mane_neck='top',
            antler_h=12, antler_back=4.0, tines=((0.15, 3.2, 20), (0.45, 3.8, 48), (0.75, 3.2, 62)), antler_spread=7.5,
            fw=6.0, fbody_y=39, fbody_h=6.5, fhead_y=25, fskull=(3.2, 3.8), fmuzzle=5.4, fneck=(2.6,))

YAK_FORMS = [
    {'name': 'common', 'body': 'ui_walnut', 'first': 2, 'belly': 'soil', 'belly_first': 2, 'skirt': 'ui_walnut', 'skirt_first': 1, 'face': 'ui_walnut', 'face_first': 2,
     'muzzle': 'stone_warm', 'muzzle_first': 3, 'hoof': 'ink', 'hoof_first': 1, 'horn': 'fur_cream', 'horn_first': 1, 'tuft': 'soil', 'tuft_first': 2, 'eye': ('ink', 0)},
    {'name': 'Wildmark', 'body': 'hair_brown', 'first': 1, 'belly': 'soil', 'belly_first': 2, 'skirt': 'hair_brown', 'skirt_first': 0, 'face': 'hair_brown', 'face_first': 1,
     'muzzle': 'stone_warm', 'muzzle_first': 2, 'hoof': 'ink', 'hoof_first': 1, 'horn': 'fur_cream', 'horn_first': 1, 'tuft': 'ink', 'tuft_first': 1, 'spots': 'ui_walnut', 'spots_first': 1,
     'socks': 'ink', 'socks_first': 2, 'eye': ('ink', 0)},
    {'name': 'Pale', 'body': 'cloth_white', 'first': 2, 'belly': 'salt', 'belly_first': 2, 'skirt': 'cloth_white', 'skirt_first': 1, 'face': 'cloth_white', 'face_first': 2,
     'muzzle': 'skin_2', 'muzzle_first': 2, 'hoof': 'stone', 'hoof_first': 2, 'horn': 'marble', 'horn_first': 2, 'tuft': 'salt', 'tuft_first': 2, 'eye': ('petal_red', 1)},
    {'name': 'Ember', 'body': 'rust', 'first': 1, 'belly': 'clay', 'belly_first': 2, 'skirt': 'rust', 'skirt_first': 0, 'face': 'rust', 'face_first': 1,
     'muzzle': 'cloth_orange', 'muzzle_first': 2, 'hoof': 'ink', 'hoof_first': 1, 'horn': 'magic_gold', 'horn_first': 2, 'tuft': 'fire', 'tuft_first': 2, 'spikes': 'ember', 'spikes_first': 1, 'eye': ('petal_yellow', 3)},
    {'name': 'Gilded', 'body': 'gold', 'first': 2, 'belly': 'brass', 'belly_first': 2, 'skirt': 'gold', 'skirt_first': 1, 'face': 'gold', 'face_first': 2,
     'muzzle': 'petal_yellow', 'muzzle_first': 3, 'hoof': 'brass', 'hoof_first': 1, 'horn': 'petal_white', 'horn_first': 2, 'tuft': 'petal_white', 'tuft_first': 2, 'eye': ('ink', 0)},
]
ELK_FORMS = [
    {'name': 'common', 'body': 'stone', 'first': 2, 'belly': 'neutral', 'belly_first': 5, 'face': 'stone', 'face_first': 2, 'muzzle': 'iron', 'muzzle_first': 1, 'mane': 'iron', 'mane_first': 1,
     'hoof': 'ink', 'hoof_first': 1, 'tuft': 'neutral', 'tuft_first': 5, 'antler': 'marble', 'antler_s': 1, 'antler_tip': 'ice', 'antler_tip_s': 4, 'eye': ('ink', 0)},
    {'name': 'Wildmark', 'body': 'hair_gray', 'first': 1, 'belly': 'neutral', 'belly_first': 5, 'face': 'hair_gray', 'face_first': 1, 'muzzle': 'iron', 'muzzle_first': 1, 'mane': 'slate', 'mane_first': 1,
     'hoof': 'ink', 'hoof_first': 1, 'tuft': 'neutral', 'tuft_first': 5, 'spots': 'slate', 'spots_first': 1, 'antler': 'marble', 'antler_s': 1, 'antler_tip': 'ice', 'antler_tip_s': 4, 'eye': ('ink', 0)},
    {'name': 'Dusk', 'body': 'obsidian', 'first': 2, 'belly': 'ui_slate', 'belly_first': 2, 'face': 'obsidian', 'face_first': 2, 'muzzle': 'obsidian', 'muzzle_first': 1, 'mane': 'ink', 'mane_first': 1,
     'legs': 'leaf_autumn', 'legs_first': 2, 'hoof': 'ink', 'hoof_first': 0, 'tuft': 'ui_slate', 'tuft_first': 2, 'antler': 'leaf_autumn', 'antler_s': 1, 'antler_tip': 'petal_yellow', 'antler_tip_s': 3, 'eye': ('petal_yellow', 2)},
    {'name': 'Storm', 'body': 'ground_crystal', 'first': 2, 'belly': 'cloth_blue', 'belly_first': 3, 'face': 'ground_crystal', 'face_first': 2, 'muzzle': 'cloth_navy', 'muzzle_first': 1, 'mane': 'cloth_navy', 'mane_first': 1,
     'hoof': 'ink', 'hoof_first': 1, 'tuft': 'cloth_blue', 'tuft_first': 3, 'fins': 'petal_yellow', 'fins_first': 2, 'antler': 'straw', 'antler_s': 1, 'antler_tip': 'petal_yellow', 'antler_tip_s': 4, 'eye': ('petal_yellow', 3)},
    {'name': 'Gilded', 'body': 'gold', 'first': 2, 'belly': 'petal_yellow', 'belly_first': 3, 'face': 'gold', 'face_first': 2, 'muzzle': 'brass', 'muzzle_first': 2, 'mane': 'brass', 'mane_first': 1,
     'hoof': 'brass', 'hoof_first': 0, 'tuft': 'petal_white', 'tuft_first': 2, 'antler': 'petal_white', 'antler_s': 1, 'antler_tip': 'petal_white', 'antler_tip_s': 4, 'eye': ('ink', 0)},
]
RAM_FORMS = [
    {'name': 'common', 'body': 'silver', 'first': 1, 'wool': 'snow', 'wool_first': 4, 'belly': 'snow', 'belly_first': 3, 'face': 'silver', 'face_first': 1, 'legs': 'silver', 'legs_first': 1,
     'hoof': 'cloth_navy', 'hoof_first': 1, 'horn': 'crystal_pink', 'horn_first': 2, 'horn_glint': True, 'crystals': 'crystal_blue', 'crystals_first': 2, 'tuft': 'snow', 'tuft_first': 4, 'eye': ('magic_teal', 3)},
    {'name': 'Wildmark', 'body': 'iron', 'first': 2, 'wool': 'hair_gray', 'wool_first': 2, 'belly': 'hair_gray', 'belly_first': 2, 'face': 'iron', 'face_first': 1, 'legs': 'iron', 'legs_first': 1,
     'hoof': 'ink', 'hoof_first': 1, 'horn': 'crystal_violet', 'horn_first': 2, 'horn_glint': True, 'crystals': 'petal_violet', 'crystals_first': 2, 'tuft': 'hair_gray', 'tuft_first': 2, 'socks': 'basalt', 'socks_first': 1, 'eye': ('magic_teal', 3)},
    {'name': 'Dusk', 'body': 'obsidian', 'first': 1, 'wool': 'obsidian', 'wool_first': 2, 'belly': 'ui_slate', 'belly_first': 2, 'face': 'obsidian', 'face_first': 1, 'legs': 'clay', 'legs_first': 3,
     'hoof': 'ink', 'hoof_first': 0, 'horn': 'crystal_pink', 'horn_first': 1, 'crystals': 'clay', 'crystals_first': 3, 'tuft': 'obsidian', 'tuft_first': 2, 'eye': ('petal_yellow', 2)},
    {'name': 'Frost', 'body': 'ice', 'first': 1, 'wool': 'water', 'wool_first': 5, 'belly': 'ice', 'belly_first': 2, 'face': 'ice', 'face_first': 1, 'legs': 'ice', 'legs_first': 1,
     'hoof': 'cloth_navy', 'hoof_first': 1, 'horn': 'petal_white', 'horn_first': 2, 'crystals': 'ice', 'crystals_first': 2, 'tuft': 'ice', 'tuft_first': 2, 'eye': ('cloth_navy', 0)},
    {'name': 'Gilded', 'body': 'brass', 'first': 2, 'wool': 'gold', 'wool_first': 2, 'belly': 'petal_yellow', 'belly_first': 3, 'face': 'brass', 'face_first': 2, 'legs': 'brass', 'legs_first': 2,
     'hoof': 'brass', 'hoof_first': 0, 'horn': 'petal_white', 'horn_first': 2, 'crystals': 'petal_white', 'crystals_first': 2, 'tuft': 'gold', 'tuft_first': 2, 'eye': ('ink', 0)},
]
STAG_FORMS = [
    {'name': 'common', 'body': 'petal_white', 'first': 2, 'belly': 'salt', 'belly_first': 2, 'face': 'petal_white', 'face_first': 2, 'muzzle': 'snow', 'muzzle_first': 3, 'mane': 'petal_violet', 'mane_first': 2,
     'hoof': 'cloth_navy', 'hoof_first': 1, 'tuft': 'petal_violet', 'tuft_first': 2, 'antler': 'gold', 'antler_s': 2, 'antler_tip': 'magic_violet', 'antler_tip_s': 2, 'eye': ('cloth_navy', 0)},
    {'name': 'Wildmark', 'body': 'neutral', 'first': 5, 'belly': 'salt', 'belly_first': 2, 'face': 'neutral', 'face_first': 5, 'muzzle': 'neutral', 'muzzle_first': 4, 'mane': 'crystal_violet', 'mane_first': 1,
     'hoof': 'cloth_navy', 'hoof_first': 1, 'tuft': 'crystal_violet', 'tuft_first': 1, 'stripes': 'neutral', 'stripes_first': 3, 'socks': 'crystal_violet', 'socks_first': 1,
     'antler': 'gold', 'antler_s': 1, 'antler_tip': 'magic_violet', 'antler_tip_s': 2, 'eye': ('cloth_navy', 0)},
    {'name': 'Pale', 'body': 'salt', 'first': 2, 'belly': 'petal_white', 'belly_first': 3, 'face': 'salt', 'face_first': 2, 'muzzle': 'cloth_pink', 'muzzle_first': 3, 'mane': 'petal_white', 'mane_first': 1,
     'hoof': 'stone', 'hoof_first': 2, 'tuft': 'petal_white', 'tuft_first': 2, 'antler': 'marble', 'antler_s': 1, 'antler_tip': 'petal_white', 'antler_tip_s': 4, 'eye': ('petal_red', 1)},
    {'name': 'Storm', 'body': 'ground_crystal', 'first': 3, 'belly': 'cloth_blue', 'belly_first': 3, 'face': 'ground_crystal', 'face_first': 3, 'muzzle': 'cloth_navy', 'muzzle_first': 2, 'mane': 'petal_yellow', 'mane_first': 2,
     'hoof': 'ink', 'hoof_first': 1, 'tuft': 'petal_yellow', 'tuft_first': 2, 'antler': 'straw', 'antler_s': 1, 'antler_tip': 'petal_yellow', 'antler_tip_s': 4, 'eye': ('petal_yellow', 3)},
    {'name': 'Gilded', 'body': 'gold', 'first': 2, 'belly': 'petal_yellow', 'belly_first': 3, 'face': 'gold', 'face_first': 2, 'muzzle': 'brass', 'muzzle_first': 2, 'mane': 'petal_white', 'mane_first': 1,
     'hoof': 'brass', 'hoof_first': 0, 'tuft': 'petal_white', 'tuft_first': 2, 'antler': 'petal_white', 'antler_s': 1, 'antler_tip': 'petal_white', 'antler_tip_s': 4, 'eye': ('ink', 0)},
]
SPECIES = {'woolly_yak': (YAK, YAK_FORMS, 'tundra'), 'winter_elk': (ELK, ELK_FORMS, 'tundra'), 'quartz_ram': (RAM, RAM_FORMS, 'crystal'), 'star_stag': (STAG, STAG_FORMS, 'crystal')}


def rows(sid, k=1.0):
    P_, forms, _ = SPECIES[sid]; return [frames(f, P_, k) for f in forms]


if __name__ == '__main__':
    import sys
    for sid in (sys.argv[1:] or SPECIES):
        rs = rows(sid); preview(sid, rs, SPECIES[sid][1], SPECIES[sid][2]); summary(sid, rs)
