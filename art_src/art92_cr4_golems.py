# 0.92.0 (cr4): the High Reaches' golems, 64 px frames: the Ice Golem (Frostreach), the Lava Golem (Emberfall), the Crystal Golem
# (Glimmer Highlands) and the Slag Golem (Emberfall's great enemy beast).
# A golem is a heavy body of stone on two short thick legs: a deep chest, a small head sunk between high shoulders, long arms whose huge
# fists hang to the knee. Each is built of its own stuff:
#   ICE GOLEM: blocks of glacier ice with crisp faces, ice spikes on the shoulders and crown, pale glowing eyes.
#   LAVA GOLEM: boulders of black basalt stacked into a body, magma glowing in every seam, ember eyes, short spikes down the back.
#   CRYSTAL GOLEM: dark violet stone with clusters of pink crystal bursting from the shoulders and back, white eyes.
#   SLAG GOLEM: slabs of black slag bound with molten seams, a furnace glow in its chest, a brute's hunch.
# Frames: 0-1 idle, 2-5 walk (heavy steps, the arms swing against the legs), 6 wind-up (both fists up), 7 strike (the slam, or the arm
# thrust out to fire), 8 hurt, 9 deep wind-up, 10 follow-through, 11-12 toward you, 13-14 away. Side frames face right; feet on row 61.
from art92_cr4_rig import *

S = 64; G = 61


def _rock(c, mat, cx_, cy_, rx, ry, P, f, seam=None, facet=False, amb=0.25):
    """One block of the golem: a boulder (lit as a ball) or, faceted, a block with a lit top face and a shaded side."""
    if facet:
        m = c.rrect(cx_ - rx, cy_ - ry, cx_ + rx, cy_ + ry, 2)
        c.face(m, mat, (0.0, -0.1, 1.0), amb=amb)                                     # the front face
        c.face(m & c.rect(cx_ - rx, cy_ - ry, cx_ + rx, cy_ - ry + max(1.5, ry * 0.45)), mat, (-0.3, -0.9, 0.4), amb=amb)      # the top, to the light
        c.face(m & c.rect(cx_ + rx * 0.45, cy_ - ry, cx_ + rx, cy_ + ry), mat, (0.9, 0.0, 0.4), amb=amb)                      # the side, in shade
        return m
    m = c.ellipse(cx_, cy_, rx, ry); c.sphere(m, mat, cx_ - rx * 0.35, cy_ - ry * 0.45, rx * 1.25, ry * 1.25, amb=amb)
    return m


def _facets(c, mat, mask, cx_, cy_, P, n=2):
    """Crisp light planes on a block of ice or slag (hard things are planes with crisp edges, ART_GUIDE 3)."""
    for (dx_, dy_, w_, h_) in P.get('planes', ())[:n]:
        px_, py_ = cx_ + dx_, cy_ + dy_
        pts = [(px_ - w_ / 2, py_ + h_ * 0.1), (px_ - w_ / 3, py_ - h_ / 2), (px_ + w_ / 2, py_ - h_ / 2 + 0.8), (px_ + w_ / 3, py_ + h_ / 2)]
        c.face(c.poly(pts) & mask, mat, (-0.65, -0.6, 0.45), amb=0.55)


def side(f, P, k=1.0, body=(0, 0), legs=(2, -2), lift=(0, 0), arm_n=0.0, arm_f=0.0, raise_=0.0, thrust=0.0, squint=False, glow=0, lean=0.0, mouth_open=0):
    """A hunched golem side on: a great rounded back and chest over a small pelvis, the head low and forward between the shoulders,
    the near arm hanging from a round shoulder in front of the body, the far arm behind it. legs: (near foot dx, far foot dx); lift:
    (near, far). arm_n / arm_f: each arm's swing (+ forward). raise_: both fists lifted overhead (the slam's wind-up). thrust: the near arm
    straight out in front (the shot). lean: the body pitched forward."""
    bx, by = body
    tw, th = P['torso']; cx = P['cx'] + bx + lean * 2.0; cy = P['torso_y'] + by + lean * 0.8
    pel = (cx - 1.0 - lean, cy + th * 0.95); hip_y = pel[1]; shy = cy - th * 0.6; layers = []
    def leg(c, mat, x, dx, up, far):
        foot = (x + dx, G - up)
        m = limb(c, [(x, hip_y), (x + dx * 0.5 + 0.8, (hip_y + G) / 2.0 - up * 0.5), (foot[0], foot[1] - 2.0)], [P['leg_w'] + 1.2, P['leg_w'], P['leg_w'] + 0.6], mat, far=far, shade='flat', lit=0.5)
        fm = c.rrect(foot[0] - P['leg_w'] * 0.6 - 0.4, foot[1] - 3.0, foot[0] + P['leg_w'] * 0.6 + 2.2, foot[1] + 1.0, 1)
        c.fill(fm, mat, 0.42 - (0.18 if far else 0))
        return m | fm
    def arm(c, mat, sx, sy, swing, far, thr=0.0, up=0.0):
        L1, L2 = P['arm']
        if up > 0:                                                    # lifted overhead, the fists together above the head
            el = (sx + 2.0 - 1.0 * up, sy - L1 * 0.85 * up); fi = (sx + 4.0 - 2.0 * up, sy - (L1 + L2) * 0.9 * up)
        elif thr > 0:                                                 # thrust out in front, the fist (or palm) leading
            el = (sx + L1 * 0.75 * thr, sy + 1.5); fi = (sx + (L1 + L2) * 0.92 * thr, sy + 1.0)
        else:
            a = math.radians(10.0 + swing * 26.0)
            el = (sx + math.sin(a) * L1, sy + math.cos(a) * L1); fi = (el[0] + math.sin(a * 1.3) * L2, el[1] + math.cos(a * 1.3) * L2)
        m = limb(c, [(sx, sy), el, fi], [P['arm_w'] + 1.6, P['arm_w'] + 0.4, P['arm_w']], mat, far=far, shade='flat', lit=0.58 if not far else 0.5)
        fr = P['fist']
        fm = c.ellipse(fi[0], fi[1] + 0.6, fr, fr * 0.9) if not P.get('block_fist') else c.rrect(fi[0] - fr, fi[1] - fr * 0.7, fi[0] + fr, fi[1] + fr * 1.1, 2)
        c.sphere(fm, mat, fi[0] - fr * 0.4, fi[1] - fr * 0.4, fr * 1.3, fr * 1.3, amb=0.32 - (0.18 if far else 0))
        return m | fm, fi
    # 1. far leg and far arm, a step darker
    c0 = SC(S, k, 2); bd0 = c0.mat(f['body'], 3, f.get('first'))
    leg(c0, bd0, pel[0] - 2.0, legs[1], lift[1], True)
    arm(c0, bd0, cx - 3.5, shy + 2.0, arm_f, True, 0.0, raise_)
    layers.append(flat(c0))
    # 2. the body: pelvis, the near leg, the hunched chest and back, crests, the head
    c = SC(S, k, 3); bd = c.mat(f['body'], 3, f.get('first')); acc = c.mat(f['acc'], 3, f.get('acc_first'))
    leg(c, bd, pel[0] + 1.5, legs[0], lift[0], False)
    pm = c.ellipse(pel[0], pel[1] - 1.0, tw * 0.62, 4.6)
    chest = c.ellipse(cx + 1.0, cy, tw, th) | c.ellipse(cx - 2.6, shy + 1.0, tw * 0.72, th * 0.62)
    if P.get('fur'):                                                              # 0.92.0 (cr4): a shaggy coat: the body's edge in tufts
        lobes = [(cx + 1.0 + dx_, cy + dy_, r_, r_ * 0.9) for (dx_, dy_, r_) in P['fur']]
        foliage(c, lobes + [(pel[0], pel[1] - 1.0, tw * 0.62, 4.6)], bd, (cx - 3, shy), (tw + 3, th + 4), rim=0.22, big_k=0.65, amb=0.12)
        chest = c.m == bd
    else: c.sphere(pm | chest, bd, cx - 3, shy - 1, tw + 3, th + 4)
    _facets(c, bd, chest, cx, cy, P, 3)
    if P.get('boulders'):
        for (dx_, dy_, r_) in P['boulders']: _rock(c, bd, cx + dx_, cy + dy_, r_, r_ * 0.9, P, f)
    if f.get('seams'):
        for pts in P['seams']: c.thin_line([(cx + x_, cy + y_) for x_, y_ in pts], PAL.col(f['seams'], f.get('seams_s', 3)))
    if P.get('core'):
        cm = c.ellipse(cx + tw * 0.45, cy + 1.0, P['core'], P['core'] * 1.2); c.sphere(cm, acc, cx + tw * 0.4, cy, P['core'] * 1.5, P['core'] * 1.5, amb=0.5 + 0.2 * glow)
    if P.get('crest'):
        cr = c.mat(f['crest'], 3, f.get('crest_first'))
        for (dx_, dy_, h_, ang) in P['crest']:
            bx_, by_ = cx + dx_ - 2.0, shy + dy_ + 1.5; a_ = math.radians(ang)
            shard(c, cr, (bx_, by_), (bx_ + math.cos(a_) * h_, by_ - math.sin(a_) * h_), P.get('crest_w', 3.0))
    c.add(chest & ~c.ellipse(cx - 2, cy - 3, tw * 0.7, th * 0.6), -0.06)           # the body a little in shadow, so the near arm stands off it
    layers.append(flat(c))
    # the head: low and forward between the shoulders, a dark brow over two glowing eyes
    ch = SC(S, k, 5); bdh = ch.mat(f['body'], 3, f.get('first'))
    hx, hy = cx + tw * 0.85 + lean * 1.2, shy + P['head'][1] * 0.5 + lean * 0.6; hw, hh = P['head']
    hm = _rock(ch, bdh, hx, hy, hw, hh, P, f, facet=P.get('facet', False))
    if P.get('face'):                                                              # 0.92.0 (cr4): the yeti's bare blue face, a dark mouth and fangs
        fc = ch.mat(f['face'], 3, f.get('face_first'))
        fm_ = ch.ellipse(hx + hw * 0.45, hy + 0.6, hw * 0.75, hh * 0.75) & hm; ch.sphere(fm_, fc, hx + 1, hy - 1, hw, hh)
        if f.get('horn'):
            hn = ch.mat(f['horn'], 3, f.get('horn_first'))
            for (dx_, far_) in ((-1.4, True), (0.4, False)): tube(ch, bez((hx + dx_, hy - hh + 0.8), (hx + dx_ - 1.0, hy - hh - 2.6), (hx + dx_ + 1.0, hy - hh - 4.6), 6), 1.2, 0.5, hn, amb=0.3 if far_ else 0.45)
        if mouth_open: ch.fill(ch.ellipse(hx + hw * 0.6, hy + hh * 0.5, 1.6, 1.0 + mouth_open) & fm_, ch.mat('ink', 2, 1), 0.5); ch.put(hx + hw * 0.6 + 1, hy + hh * 0.3, PAL.col('salt', 4))
        ex_, ey_ = hx + hw * 0.45, hy - 0.4
        if squint: ch.thin_line([(ex_ - 1.0, ey_ + 0.5), (ex_ + 1.5, ey_ + 0.5)], PAL.col('ink', 1))
        else: ch.put(ex_, ey_, PAL.col(*f['eye'])); ch.put(ex_ + 2, ey_, PAL.col(*f['eye']))
        layers.append(flat(ch))
    else:
        ch.fill(hm & ch.rect(hx - hw, hy - hh * 0.15, hx + hw + 1, hy + hh * 0.55), bdh, 0.22)        # the shadowed face under the brow
        ex_, ey_ = hx + hw * 0.25, hy + 0.2
        eyc = PAL.col(*f['eye'])
        if squint: ch.thin_line([(ex_ - 1.5, ey_ + 0.5), (ex_ + 1.5, ey_ + 0.5)], PAL.col('ink', 1))
        else: ch.put(ex_, ey_, eyc); ch.put(ex_ + 1, ey_, eyc); ch.put(ex_ + 2.6, ey_, eyc)
    if not P.get('face'): layers.append(flat(ch))
    # 3. the near shoulder and arm, over the body
    c2 = SC(S, k, 4); bd2 = c2.mat(f['body'], 3, f.get('first'))
    sr = P['arm_w'] + 1.8
    sm = _rock(c2, bd2, cx - 0.5, shy + 2.2, sr, sr * 0.92, P, f)
    if P.get('crest') and P.get('arm_crest'):
        cr2 = c2.mat(f['crest'], 3, f.get('crest_first'))
        shard(c2, cr2, (cx - 1.0, shy + 0.5), (cx - 3.0, shy + 0.5 - P['arm_crest']), P.get('crest_w', 3.0))
    am, fi = arm(c2, bd2, cx - 0.2, shy + 3.0, arm_n, False, thrust, raise_)
    if f.get('seams') and P.get('fist_seam'):
        c2.thin_line([(fi[0] - P['fist'] * 0.5, fi[1]), (fi[0] + P['fist'] * 0.4, fi[1] + 0.8)], PAL.col(f['seams'], f.get('seams_s', 3)))
    layers.append(flat(c2))
    return compose(layers, contrast=0.0)


def front(f, P, k=1.0, step=0, back=False):
    """Toward you (or away): the broad chest (the back), the small head between the shoulders, both arms hanging with the fists by the
    knees, two short legs, one lifted."""
    mid = 32.0; tw, th = P['ftorso']; cy = P['torso_y']; hip_y = cy + th * 0.75; layers = []
    c = SC(S, k, 3 if not back else 4); bd = c.mat(f['body'], 3, f.get('first')); acc = c.mat(f['acc'], 3, f.get('acc_first'))
    for kk, lx in enumerate((mid - tw * 0.45, mid + tw * 0.45)):
        up = 1 if kk == step % 2 else 0
        limb(c, [(lx, hip_y), (lx, G - up - 2.0)], [P['leg_w'] + 1.4, P['leg_w'] + 1.0], bd, shade='flat', lit=0.48)
        c.fill(c.rrect(lx - P['leg_w'] * 0.8 - 0.6, G - up - 3.0, lx + P['leg_w'] * 0.8 + 0.6, G - up + 1.0, 1), bd, 0.42)
    _rock(c, bd, mid, cy, tw, th, P, f, facet=P.get('facet', False))
    _rock(c, bd, mid, hip_y - 1.0, tw * 0.8, 3.4, P, f, facet=P.get('facet', False))
    if P.get('boulders'):
        for (dx_, dy_, r_) in P['boulders'][:2]: _rock(c, bd, mid + dx_ * 0.8, cy + dy_, r_, r_ * 0.9, P, f)
    if f.get('seams'):
        for pts in P['fseams']: c.thin_line([(mid + x_, cy + y_) for x_, y_ in pts], PAL.col(f['seams'], f.get('seams_s', 3)))
    if P.get('core') and not back:
        cm = c.ellipse(mid, cy - 0.5, P['core'], P['core'] * 1.2); c.sphere(cm, acc, mid - 0.5, cy - 1.5, P['core'] * 1.5, P['core'] * 1.5, amb=0.5 + 0.2 * step)
    hy = cy - th - P['head'][1] * 0.25
    _rock(c, bd, mid, hy, P['head'][0] + 0.4, P['head'][1], P, f, facet=P.get('facet', False))
    if P.get('face'):
        if f.get('horn'):
            hn = c.mat(f['horn'], 3, f.get('horn_first'))
            for sgn in (-1, 1): tube(c, bez((mid + sgn * 2.0, hy - P['head'][1] + 1.0), (mid + sgn * 3.6, hy - P['head'][1] - 1.6), (mid + sgn * 3.2, hy - P['head'][1] - 4.2), 6), 1.2, 0.5, hn, amb=0.4)
        if not back:
            fc = c.mat(f['face'], 3, f.get('face_first')); fm_ = c.ellipse(mid, hy + 0.8, P['head'][0] * 0.75, P['head'][1] * 0.7); c.sphere(fm_, fc, mid - 1, hy - 1, P['head'][0], P['head'][1])
            for sgn in (-1, 1): c.put(mid + sgn * 1.4 - (1 if sgn < 0 else 0), hy - 0.2, PAL.col(*f['eye']))
            c.thin_line([(mid - 1.4, hy + 2.0), (mid + 1.4, hy + 2.0)], PAL.col('ink', 1))
    elif not back:
        eyc = PAL.col(*f['eye'])
        for sgn in (-1, 1): c.put(mid + sgn * 1.6 - (1 if sgn < 0 else 0), hy - 0.4, eyc); c.put(mid + sgn * 1.6 - (1 if sgn < 0 else 0) + (1 if sgn > 0 else -1) * 0, hy - 0.4, eyc)
    if P.get('crest'):
        cr = c.mat(f['crest'], 3, f.get('crest_first'))
        for (dx_, h_, ang) in P['fcrest']:
            a_ = math.radians(ang); bx_, by_ = mid + dx_, cy - th + 1.0
            shard(c, cr, (bx_, by_), (bx_ + math.cos(a_) * h_, by_ - math.sin(a_) * h_), P.get('crest_w', 3.0))
    layers.append(flat(c))
    c2 = SC(S, k, 5); bd2 = c2.mat(f['body'], 3, f.get('first'))
    for kk, sgn in enumerate((-1, 1)):
        sw = (1 if (kk == step % 2) else -1) * 0.6
        sx = mid + sgn * (tw + 0.6); L1, L2 = P['arm']
        el = (sx + sgn * 1.2, cy - th * 0.4 + L1); fi = (sx + sgn * 1.4, cy - th * 0.4 + L1 + L2 + sw)
        limb(c2, [(sx, cy - th * 0.5), el, fi], [P['arm_w'] + 1.2, P['arm_w'], P['arm_w']], bd2, shade='flat', lit=0.45 if sgn < 0 else 0.38)
        fr = P['fist']; c2.sphere(c2.ellipse(fi[0], fi[1] + 0.6, fr, fr * 0.9), bd2, fi[0] - fr * 0.4, fi[1] - fr * 0.4, fr * 1.3, fr * 1.3, amb=0.28)
    layers.append(flat(c2))
    return compose(layers)


def frames(f, P, k=1.0):
    S_ = lambda **kw: side(f, P, k, **kw)
    return [
        S_(legs=(2, -2), arm_n=0.1, arm_f=-0.1),                                          # 0 idle
        S_(body=(0, 1), legs=(2, -2), arm_n=0.15, arm_f=-0.05, glow=1),                   # 1 idle: settles, the glow swells
        S_(legs=(5, -4), arm_n=-0.5, arm_f=0.5),                                          # 2 walk: near leg forward, near arm back
        S_(body=(0, -1), legs=(1, -1), lift=(0, 3), arm_n=0.0, arm_f=0.0, glow=1),        # 3 passing
        S_(legs=(-4, 5), arm_n=0.5, arm_f=-0.5),                                          # 4 walk: the other leg
        S_(body=(0, -1), legs=(-1, 1), lift=(3, 0), arm_n=0.0, arm_f=0.0, glow=1),        # 5 passing
        S_(body=(-1, 1), legs=(3, -3), raise_=0.75, lean=-0.5, glow=1, mouth_open=1),     # 6 wind-up: both fists rise
        S_(body=(2, 2), legs=(5, -3), arm_n=1.6, arm_f=1.3, lean=1.0, thrust=P.get('shoot', 0.0), mouth_open=1),     # 7 strike: the slam (or the arm thrust out)
        S_(body=(-2, 0), legs=(1, -2), arm_n=-0.4, arm_f=-0.6, squint=True, lean=-0.6),   # 8 hurt
        S_(body=(-2, 2), legs=(3, -3), raise_=1.0, lean=-0.8, glow=1, mouth_open=2),      # 9 deep wind-up: fists high
        S_(body=(1, 1), legs=(4, -2), arm_n=1.0, arm_f=0.8, lean=0.6),                    # 10 follow-through
        front(f, P, k, 0), front(f, P, k, 1), front(f, P, k, 0, back=True), front(f, P, k, 1, back=True),
    ]


# ------------------------------------------------------------------ the snow yeti (its own figure: a great shaggy ape)
def _fur(c, mat, lobes, center, radius, amb=0.14):
    return foliage(c, lobes, mat, center, radius, rim=0.24, big_k=0.62, amb=amb)


def yeti_side(f, k=1.0, body=(0, 0), legs=(2, -2), lift=(0, 0), arm_n=0.0, arm_f=0.0, raise_=0.0, squint=False, mouth_open=0, lean=0.0):
    """A hunched white ape side on: a great shaggy back and chest, the head sunk low at the front of the shoulders with a bare blue face,
    small blue horns, fangs; long shaggy arms with blue hands hanging to the knees; short legs on broad blue feet."""
    bx, by = body; cx = 28.0 + bx + lean * 2.0; cy = 35.0 + by + lean; layers = []
    sk_ = f['face']
    def leg(c, fur, skm, x, dx, up, far):
        foot = (x + dx, G - up)
        kx, ky = x + dx * 0.4 + 0.6, cy + 15.0 - up * 0.5                    # 0.92.0 (cr4): the shin's fur reaches the foot's, so the leg is one piece at every size
        _fur(c, fur, [(x, cy + 10.0, 3.6, 3.4), (kx, ky, 3.2, 3.6), (foot[0] - 0.2, foot[1] - 4.6, 2.8, 3.4)], (x - 1, cy + 11), (4, 8), amb=0.1 - (0.1 if far else 0))
        c.fill(c.rrect(foot[0] - 2.2, foot[1] - 2.0, foot[0] + 3.8, foot[1] + 1.0, 1), skm, 0.45 - (0.18 if far else 0))
    def arm(c, fur, skm, sx, sy, swing, far, up=0.0):
        if up > 0: hand = (sx + 3.0 - 2.0 * up, sy - 14.0 * up); el = (sx + 2.0, sy - 7.0 * up)
        else:
            a = math.radians(14.0 + swing * 26.0); el = (sx + math.sin(a) * 8.5, sy + math.cos(a) * 8.5); hand = (el[0] + math.sin(a * 1.3) * 8.0, el[1] + math.cos(a * 1.3) * 8.0)
        pts = bez((sx, sy), el, hand, 6)
        _fur(c, fur, [(x, y, 3.4 - i * 0.12, 3.2 - i * 0.12) for i, (x, y) in enumerate(pts[:-1])], (sx, sy + 4), (4, 9), amb=0.12 - (0.1 if far else 0))
        c.sphere(c.ellipse(hand[0], hand[1] + 0.6, 2.8, 2.4), skm, hand[0] - 1, hand[1] - 1, 3, 3, amb=0.3 - (0.15 if far else 0))
        return hand
    c0 = SC(S, k, 2); fur0 = c0.mat(f['body'], 3, f.get('first')); sk0 = c0.mat(sk_, 3, f.get('face_first'))
    leg(c0, fur0, sk0, cx - 3.0, legs[1], lift[1], True); arm(c0, fur0, sk0, cx - 3.0, cy - 6.0, arm_f, True, raise_)
    layers.append(flat(c0))
    c = SC(S, k, 3); fur = c.mat(f['body'], 3, f.get('first')); skm = c.mat(sk_, 3, f.get('face_first'))
    leg(c, fur, skm, cx + 1.0, legs[0], lift[0], False)
    _fur(c, fur, [(cx - 4.0, cy - 6.0, 5.4, 5.0), (cx + 1.0, cy - 7.0, 5.6, 5.0), (cx + 4.0, cy - 2.0, 5.0, 5.0), (cx - 5.0, cy + 1.0, 5.0, 5.0), (cx, cy + 2.0, 6.0, 5.6),
                  (cx - 2.0, cy + 7.0, 5.4, 4.6), (cx + 3.0, cy + 6.0, 4.6, 4.4)], (cx - 3, cy - 6), (10, 12))
    layers.append(flat(c))
    ch = SC(S, k, 4); furh = ch.mat(f['body'], 3, f.get('first')); skh = ch.mat(sk_, 3, f.get('face_first')); hn = ch.mat(f['horn'], 3, f.get('horn_first'))
    hx, hy = cx + 7.5 + lean, cy - 7.0 + lean * 0.5
    for (dx_, far_) in ((-2.0, True), (0.0, False)): tube(ch, bez((hx + dx_, hy - 4.0), (hx + dx_ - 1.6, hy - 7.0), (hx + dx_ + 0.6, hy - 9.0), 6), 1.3, 0.5, hn, amb=0.25 if far_ else 0.45)
    _fur(ch, furh, [(hx - 1.5, hy - 1.0, 4.4, 4.0), (hx - 3.0, hy + 2.0, 3.6, 3.4), (hx + 0.5, hy - 3.0, 3.4, 2.8)], (hx - 2, hy - 2), (5, 5))
    fm_ = ch.ellipse(hx + 2.2, hy + 0.8, 3.2, 3.6); ch.sphere(fm_, skh, hx + 1, hy - 1, 4, 4, amb=0.3)
    if mouth_open: ch.fill(ch.ellipse(hx + 3.0, hy + 2.8, 1.6, 0.8 + mouth_open * 0.6) & fm_, ch.mat('ink', 2, 1), 0.5); ch.put(hx + 3.6, hy + 2.0, PAL.col('salt', 4)); ch.put(hx + 2.2, hy + 2.0, PAL.col('salt', 4))
    else: ch.put(hx + 3.6, hy + 3.0, PAL.col('salt', 4))
    if squint: ch.thin_line([(hx + 1.6, hy - 0.6), (hx + 4.4, hy - 0.4)], PAL.col('ink', 1))
    else: ch.put(hx + 2.6, hy - 0.8, PAL.col(*f['eye'])); ch.put(hx + 4.4, hy - 0.8, PAL.col(*f['eye']))
    ch.thin_line([(hx + 1.6, hy - 2.0), (hx + 4.6, hy - 1.6)], PAL.col(f['body'], 1))                       # the heavy brow
    layers.append(flat(ch))
    c2 = SC(S, k, 5); fur2 = c2.mat(f['body'], 3, f.get('first')); sk2 = c2.mat(sk_, 3, f.get('face_first'))
    arm(c2, fur2, sk2, cx + 1.0, cy - 5.0, arm_n, False, raise_)
    layers.append(flat(c2))
    return compose(layers)


def yeti_front(f, k=1.0, step=0, back=False):
    mid = 32.0; cy = 35.0; layers = []
    c = SC(S, k, 3); fur = c.mat(f['body'], 3, f.get('first')); skm = c.mat(f['face'], 3, f.get('face_first')); hn = c.mat(f['horn'], 3, f.get('horn_first'))
    for kk, sgn in enumerate((-1, 1)):
        up = 1 if kk == step % 2 else 0; x = mid + sgn * 4.6
        _fur(c, fur, [(x, cy + 11.0, 3.8, 3.6), (x, cy + 16.0 - up * 0.5, 3.4, 3.4), (x, G - 4.0 - up, 3.0, 2.6)], (x - 1, cy + 12), (4, 8))
        c.fill(c.rrect(x - 3.0, G - 2.0 - up, x + 3.0, G + 1.0 - up, 1), skm, 0.45)
    _fur(c, fur, [(mid - 5.0, cy - 5.0, 5.6, 5.0), (mid + 5.0, cy - 5.0, 5.6, 5.0), (mid, cy - 6.0, 5.4, 4.6), (mid - 6.0, cy + 2.0, 5.0, 5.0), (mid + 6.0, cy + 2.0, 5.0, 5.0),
                  (mid, cy + 1.0, 6.4, 6.0), (mid - 3.0, cy + 7.0, 5.0, 4.4), (mid + 3.0, cy + 7.0, 5.0, 4.4)], (mid - 2, cy - 5), (11, 12))
    for kk, sgn in enumerate((-1, 1)):
        sw = (1 if kk == step % 2 else -1) * 0.8; sx = mid + sgn * 10.0
        pts = [(sx, cy - 6.0), (sx + sgn * 1.4, cy), (sx + sgn * 1.8, cy + 6.0 + sw)]
        _fur(c, fur, [(x, y, 3.4, 3.2) for (x, y) in pts], (sx, cy), (4, 8))
        c.sphere(c.ellipse(sx + sgn * 2.0, cy + 9.0 + sw, 2.8, 2.4), skm, sx + sgn * 2.0 - 1, cy + 8 + sw, 3, 3, amb=0.3)
    hy = cy - 10.0
    for sgn in (-1, 1): tube(c, bez((mid + sgn * 2.6, hy - 3.5), (mid + sgn * 4.6, hy - 6.0), (mid + sgn * 3.8, hy - 8.4), 6), 1.3, 0.5, hn, amb=0.4)
    _fur(c, fur, [(mid, hy - 1.0, 4.8, 4.2), (mid - 3.4, hy + 1.6, 3.0, 3.0), (mid + 3.4, hy + 1.6, 3.0, 3.0)], (mid - 1, hy - 2), (5, 5))
    if not back:
        fm_ = c.ellipse(mid, hy + 1.4, 3.6, 3.4); c.sphere(fm_, skm, mid - 1, hy, 4, 4, amb=0.3)
        for sgn in (-1, 1): c.put(mid + sgn * 1.6 - (1 if sgn < 0 else 0), hy + 0.4, PAL.col(*f['eye']))
        c.thin_line([(mid - 1.6, hy + 3.0), (mid + 1.6, hy + 3.0)], PAL.col('ink', 1)); c.put(mid - 1, hy + 3.8, PAL.col('salt', 4)); c.put(mid + 1, hy + 3.8, PAL.col('salt', 4))
    return finish(c)


def yeti_frames(f, P, k=1.0):
    Y = lambda **kw: yeti_side(f, k, **kw)
    return [Y(legs=(2, -2), arm_n=0.1, arm_f=-0.1), Y(body=(0, 1), legs=(2, -2), arm_n=0.15, arm_f=-0.05),
            Y(legs=(5, -4), arm_n=-0.5, arm_f=0.5), Y(body=(0, -1), legs=(1, -1), lift=(0, 3)), Y(legs=(-4, 5), arm_n=0.5, arm_f=-0.5), Y(body=(0, -1), legs=(-1, 1), lift=(3, 0)),
            Y(body=(-1, 1), legs=(3, -3), raise_=0.75, lean=-0.5, mouth_open=1), Y(body=(2, 2), legs=(5, -3), arm_n=1.6, arm_f=1.3, lean=1.0, mouth_open=2),
            Y(body=(-2, 0), legs=(1, -2), arm_n=-0.4, arm_f=-0.6, squint=True, lean=-0.6), Y(body=(-2, 2), legs=(3, -3), raise_=1.0, lean=-0.8, mouth_open=2),
            Y(body=(1, 1), legs=(4, -2), arm_n=1.0, arm_f=0.8, lean=0.6),
            yeti_front(f, k, 0), yeti_front(f, k, 1), yeti_front(f, k, 0, back=True), yeti_front(f, k, 1, back=True)]


# ------------------------------------------------------------------ the species
ICE = dict(cx=28, torso=(8.0, 8.0), torso_y=35, planes=((-3, -3, 7, 6), (2, 2, 6, 5), (-4, 4, 5, 4)), head=(4.0, 3.6), leg_w=4.0, arm=(10.0, 9.5), arm_w=3.6, fist=4.2, facet=True, block_fist=True, shoot=1.0,
           crest=((-3.0, -1.0, 6.0, 115), (1.0, -1.5, 7.0, 80), (5.0, -6.0, 5.0, 70)), crest_w=3.2, arm_crest=5.0,
           ftorso=(10.0, 9.0), fcrest=((-7.0, 6.0, 120), (-3.0, 4.0, 100), (7.0, 6.0, 60), (3.0, 4.0, 80)))
LAVA = dict(cx=28, torso=(8.5, 8.5), torso_y=35, head=(4.2, 3.8), leg_w=4.4, arm=(9.5, 9.0), arm_w=3.8, fist=4.6,
            boulders=((-6.0, -6.0, 4.0), (-7.0, 3.0, 3.6), (4.0, 6.0, 3.4)), crest=((-6.0, -1.0, 4.0, 130), (-3.0, -3.5, 5.0, 115), (0.5, -4.5, 4.0, 100)), crest_w=2.6,
            seams=(((-5, -4), (-2, -1), (-3, 3)), ((1, -6), (3, -2), (2, 2), (4, 5)), ((-6, 2), (-3, 4))), fist_seam=True,
            ftorso=(11.0, 9.5), fcrest=((-6.0, 4.0, 115), (6.0, 4.0, 65)), fseams=(((-6, -4), (-2, -1), (-3, 4)), ((3, -6), (5, -1), (4, 4)), ((-1, 1), (1, 6))))
CRYS = dict(cx=28, torso=(8.0, 8.0), torso_y=35, planes=((-3, -2, 6, 5), (3, 3, 5, 4)), head=(3.8, 3.4), leg_w=3.8, arm=(10.0, 9.5), arm_w=3.4, fist=4.0, shoot=1.0,
            crest=((-5.0, -1.0, 9.0, 118), (-1.5, -2.5, 11.0, 95), (2.0, -1.0, 7.0, 75), (-5.6, 5.0, 7.0, 150)), crest_w=3.6, arm_crest=6.0, core=2.2,      # 0.92.0 (cr4): the low shard rooted inside the back (it came loose, drawn bigger)
            ftorso=(9.5, 9.0), fcrest=((-8.0, 8.0, 125), (-4.0, 11.0, 100), (4.0, 10.0, 80), (8.0, 7.0, 55)))
SLAG = dict(cx=28, torso=(9.0, 9.0), torso_y=34, planes=((-4, -3, 7, 6), (3, 2, 7, 5)), head=(4.0, 3.4), leg_w=4.6, arm=(10.0, 9.5), arm_w=4.2, fist=5.0, facet=True, block_fist=True, core=2.6,
            seams=(((-7, -6), (-2, -4), (3, -6)), ((-7, 2), (-1, 1), (5, 3)), ((-3, -4), (-2, 1))), fist_seam=True,
            crest=((-6.0, -2.0, 4.0, 125), (-2.0, -4.0, 5.0, 105)), crest_w=3.0,
            ftorso=(11.5, 10.0), fcrest=((-8.0, 4.0, 120), (8.0, 4.0, 60)), fseams=(((-9, -5), (-3, -3), (3, -5), (9, -4)), ((-8, 3), (0, 2), (8, 3))))

ICE_FORMS = [
    {'name': 'common', 'body': 'ice', 'first': 1, 'acc': 'foam', 'acc_first': 0, 'crest': 'foam', 'crest_first': 0, 'eye': ('light_cool', 2)},
    {'name': 'Wildmark', 'body': 'cloth_blue', 'first': 2, 'acc': 'snow', 'acc_first': 5, 'crest': 'petal_violet', 'crest_first': 2, 'eye': ('light_cool', 2)},
    {'name': 'Dusk', 'body': 'obsidian', 'first': 2, 'acc': 'clay', 'acc_first': 3, 'crest': 'clay', 'crest_first': 3, 'eye': ('petal_yellow', 2)},
    {'name': 'Ember', 'body': 'rust', 'first': 1, 'acc': 'fire', 'acc_first': 2, 'crest': 'fire', 'crest_first': 2, 'eye': ('petal_yellow', 4)},
    {'name': 'Gilded', 'body': 'gold', 'first': 2, 'acc': 'petal_white', 'acc_first': 2, 'crest': 'petal_white', 'crest_first': 2, 'eye': ('salt', 4)},
]
LAVA_FORMS = [
    {'name': 'common', 'body': 'basalt', 'first': 2, 'acc': 'fire', 'acc_first': 2, 'crest': 'obsidian', 'crest_first': 2, 'seams': 'fire', 'seams_s': 3, 'eye': ('petal_yellow', 4)},
    {'name': 'Wildmark', 'body': 'coal', 'first': 1, 'acc': 'fire', 'acc_first': 2, 'crest': 'ink', 'crest_first': 1, 'seams': 'magic_red', 'seams_s': 3, 'eye': ('petal_yellow', 4)},
    {'name': 'Pale', 'body': 'marble', 'first': 1, 'acc': 'cloth_pink', 'acc_first': 2, 'crest': 'salt', 'crest_first': 2, 'seams': 'cloth_pink', 'seams_s': 2, 'eye': ('petal_red', 1)},
    {'name': 'Bloom', 'body': 'cloth_pink', 'first': 1, 'acc': 'leaf', 'acc_first': 2, 'crest': 'leaf', 'crest_first': 2, 'seams': 'leaf', 'seams_s': 4, 'eye': ('petal_yellow', 4)},
    {'name': 'Gilded', 'body': 'gold', 'first': 2, 'acc': 'petal_white', 'acc_first': 2, 'crest': 'petal_white', 'crest_first': 2, 'seams': 'petal_white', 'seams_s': 3, 'eye': ('ink', 0)},
]
CRYS_FORMS = [
    {'name': 'common', 'body': 'ground_crystal', 'first': 2, 'acc': 'salt', 'acc_first': 2, 'crest': 'crystal_pink', 'crest_first': 2, 'eye': ('salt', 4)},
    {'name': 'Wildmark', 'body': 'cloth_navy', 'first': 2, 'acc': 'magic_pink', 'acc_first': 2, 'crest': 'magic_pink', 'crest_first': 2, 'eye': ('salt', 4)},
    {'name': 'Pale', 'body': 'petal_white', 'first': 1, 'acc': 'cloth_pink', 'acc_first': 2, 'crest': 'cloth_pink', 'crest_first': 2, 'eye': ('petal_red', 1)},
    {'name': 'Storm', 'body': 'adamant', 'first': 1, 'acc': 'petal_yellow', 'acc_first': 2, 'crest': 'petal_yellow', 'crest_first': 2, 'eye': ('petal_yellow', 4)},
    {'name': 'Gilded', 'body': 'gold', 'first': 2, 'acc': 'petal_white', 'acc_first': 2, 'crest': 'petal_white', 'crest_first': 2, 'eye': ('salt', 4)},
]
SLAG_FORMS = [
    {'name': 'enemy', 'body': 'ash', 'first': 2, 'acc': 'fire', 'acc_first': 2, 'crest': 'basalt', 'crest_first': 2, 'seams': 'fire', 'seams_s': 3, 'eye': ('fire', 4)},
]
YETI = dict(cx=28, torso=(9.0, 9.0), torso_y=34, head=(4.2, 3.8), leg_w=4.6, arm=(10.5, 10.0), arm_w=4.0, fist=4.2, face=True,
            fur=((-6.0, -6.0, 4.2), (-1.5, -7.5, 4.4), (3.5, -6.5, 4.0), (6.5, -2.0, 3.8), (-7.0, -1.0, 4.2), (-6.0, 4.0, 4.0), (0.0, 0.0, 6.0), (5.0, 4.0, 4.0), (0.0, 6.0, 4.4)),
            ftorso=(10.5, 9.5))
YETI_FORMS = [{'name': 'enemy', 'body': 'snow', 'first': 3, 'acc': 'snow', 'acc_first': 3, 'face': 'water', 'face_first': 4, 'horn': 'crystal_blue', 'horn_first': 1, 'eye': ('ink', 1), 'frames': yeti_frames}]
SPECIES = {'ice_golem': (ICE, ICE_FORMS, 'tundra'), 'foe_yeti': (YETI, YETI_FORMS, 'tundra'), 'lava_golem': (LAVA, LAVA_FORMS, 'volcanic'), 'crystal_golem': (CRYS, CRYS_FORMS, 'crystal'),
           'foe_slaggolem': (SLAG, SLAG_FORMS, 'volcanic')}


def _snow_edge(img):
    """0.92.1: the ice golem stands on snow in its own pale blues and was hard to pick out: its outer edge takes the slate ramp's step 2
    (a dark blue-grey) where the kit had put a pale step of the ice ramp, and the lit edge takes ice step 0. Only the silhouette's own rim."""
    import numpy as np
    from PIL import Image
    a = np.array(img.convert('RGBA')); op = a[..., 3] > 200
    pad = np.pad(op, 1); inner = pad[:-2, 1:-1] & pad[2:, 1:-1] & pad[1:-1, :-2] & pad[1:-1, 2:]
    rim = op & ~inner
    ice = [tuple(int(h[i:i + 2], 16) for i in (1, 3, 5)) for h in ('#566e85', '#7a9ab2', '#a6cde6')]
    dark = (0x49, 0x51, 0x62); mid = ice[0]
    for y, x in zip(*np.nonzero(rim)):
        c = tuple(int(v) for v in a[y, x, :3])
        if c == ice[0] or c == ice[1]: a[y, x, :3] = dark
        elif c == ice[2]: a[y, x, :3] = mid
    return Image.fromarray(a)


def rows(sid, k=1.0):
    P_, forms, _ = SPECIES[sid]; rs = [f.get('frames', frames)(f, P_, k) for f in forms]
    if sid == 'ice_golem': rs[0] = [_snow_edge(im) for im in rs[0]]      # 0.92.1: the common form, the one in its own pale ice
    return rs


if __name__ == '__main__':
    import sys
    for sid in (sys.argv[1:] or SPECIES):
        rs = rows(sid); preview(sid, rs, SPECIES[sid][1], SPECIES[sid][2]); summary(sid, rs)
