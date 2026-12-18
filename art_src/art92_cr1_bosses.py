# 0.92.0 (cr1): the Greenlands' bosses (96 px frames). The Slime King (Greenmeadow) is drawn in art92_cr1_blobs.py; here:
# THE HOLLOW STAG (Thornwood): the forest's own hunter, a stag taller than a house built of dark bark and moss, on four long legs with split
#   hooves. Its flanks are HOLLOW: between shoulder and hip the hide is gone and dark ribs stand over a green light burning in the empty
#   chest. A mane of moss hangs down the front of the neck and strands of it from the belly; a long narrow head with eyes that are only
#   green lights; two vast antlers branching like bare oaks, five tines each, their tips pale and glowing, a clump of green leaves where a
#   tine leaves the beam. Drawn with the stag rig (art92_cr1_deer.py) twice the size.
# THE HARVEST WARDEN (Emberleaf Vale, the region's last boss): a wicker man three times a man's height with a lantern for a head. Two legs
#   of straw sheaves bound with rope at knee and ankle, splaying into loose straw at the feet; a flaring straw kilt on a rope belt; a torso
#   of open wickerwork (upright withies, level hoops) with embers glowing between them; a rough beam through the shoulders, a mantle of dead
#   leaves (red, orange, gold) hung over it point down; two long arms of bound straw with twig fingers: the near hand grips a SCYTHE (a
#   long haft, a wide curved blade sweeping forward and down), the far hand holds up an iron LANTERN on a short chain; for a head a great
#   ribbed PUMPKIN with two triangle eyes and a zigzag mouth cut in it and fire inside, a crooked stem, and a black CROW perched beside it.
#   Its wind-up raises the scythe high behind it (frames 6 and 9: the telegraph), the strike sweeps it down in front.
from art92_cr1_rig import *
import art92_cr1_deer as deer

S = 96; G = 93


# ------------------------------------------------------------------ the hollow stag
HOLLOW = dict(S=96, u=2.0, body=(21.0, 28.0), body_r=(8.4, 4.8), chest_r=(4.2, 5.0), haunch_r=(4.2, 4.8), leg_w=2.0, hoof=1.5,
              head=(32.8, 16.0), skull=(2.6, 2.1), muzzle=5.4, neck_w=2.6, ant_h=13.0, ant_w=1, oak=True, tip_glow='magic_green', ribs=True, mane=True, selective=True, leg_tones=2, min_patch=9,
              fw=6.2, fleg=2.0, fhead_y=16.0, fbody_y=28.0, fbody_r=5.2)
HOLLOW_FORMS = [
    {'name': 'common', 'body': 'bark_dark', 'first': 1, 'belly': 'leaf_dark', 'hoof': 'coal', 'dark': 'coal', 'antler': 'bark', 'eye': ('magic_green', 4), 'glow': 'magic_green', 'moss': 'leaf_dark', 'leaves': 'leaf'},
    {'name': 'Wildmark', 'body': 'basalt', 'first': 2, 'belly': 'moss_fungal', 'hoof': 'coal', 'dark': 'coal', 'antler': 'bark_dark', 'eye': ('magic_teal', 4), 'glow': 'magic_teal', 'moss': 'moss_fungal', 'leaves': 'leaf_teal'},
    {'name': 'Dusk', 'body': 'obsidian', 'first': 1, 'belly': 'cloth_purple', 'hoof': 'coal', 'dark': 'coal', 'antler': 'obsidian', 'eye': ('magic_pink', 4), 'glow': 'magic_pink', 'moss': 'cloth_purple', 'leaves': 'magic_pink'},
    {'name': 'Storm', 'body': 'cloth_navy', 'first': 1, 'belly': 'adamant', 'hoof': 'coal', 'dark': 'coal', 'antler': 'cloth_navy', 'eye': ('magic_gold', 3), 'glow': 'magic_gold', 'moss': 'adamant', 'leaves': 'petal_yellow', 'fins': 'petal_yellow'},
    {'name': 'Gilded', 'body': 'gold', 'first': 1, 'belly': 'brass', 'hoof': 'brass', 'dark': 'brass', 'antler': 'salt', 'eye': ('salt', 4), 'glow': 'petal_white', 'moss': 'leaf', 'leaves': 'leaf'},
]


def hollow_frames(f, P, k=1.0):
    S_ = lambda **kw: deer.side(f, P, k, **kw)
    return [S_(legs=((1, -1), (-1, 1))), S_(head=(0, 1), legs=((1, -1), (-1, 1)), tail=0.6),
            S_(legs=((4, -3), (-3, 3))), S_(body=(0, -1), legs=((0, 1), (1, -1)), lift=(0, 2, 2, 0), tail=0.4),
            S_(legs=((-3, 3), (4, -3))), S_(body=(0, -1), legs=((1, -1), (0, 1)), lift=(2, 0, 0, 2), tail=0.4),
            S_(body=(-2, 0), head=(-1, 6), legs=((3, 1), (2, 1)), crouch=1, ears_back=True, tilt=0.75),       # 6 wind-up: head down, antlers lowered at you
            S_(body=(1, 0), head=(1, 7), legs=((5, -4), (4, -3)), lift=(1, 0, 0, 0), stretch=1, mouth=True, tilt=1.05),   # 7 strike: the charge, antlers first
            S_(body=(-2, 0), head=(-2, -1), legs=((-1, 2), (1, 1)), squint=True, ears_back=True, tail=0.8, tilt=-0.15),   # 8 hurt: head flung up
            S_(body=(-3, 0), head=(-2, 8), legs=((4, 2), (3, 2)), crouch=2, ears_back=True, tilt=1.0, lift=(2, 0, 0, 0)),  # 9 deep wind-up: antlers to the ground, a fore hoof pawing
            S_(body=(1, 0), head=(2, 4), legs=((2, -2), (2, -2)), stretch=1, tilt=0.5),                       # 10 follow-through: the head coming back up
            deer.front(f, P, k, 0), deer.front(f, P, k, 1), deer.front(f, P, k, 0, True), deer.front(f, P, k, 1, True)]


# ------------------------------------------------------------------ the harvest warden
def _lattice(c, torso, cols, rows_y, wk, em, hot, base_pts, top_pts):
    """The wicker cage: upright withies (cols: fractions across, following the lean) and level hoops (rows_y), 2 px each and lit across
    the body in two tones; the gaps between them glow, the middle ones hottest (each gap one tone: a speck of fire is noise)."""
    from scipy import ndimage
    lat = c.blank()
    for t_ in cols:
        b = (base_pts[0] + (base_pts[1] - base_pts[0]) * t_, base_pts[2]); t = (top_pts[0] + (top_pts[1] - top_pts[0]) * t_, top_pts[2])
        lat |= limb_mask(c, [b, t], [2.0, 2.0])
    for yy in rows_y: lat |= c.rect(-10, yy - 1.0, 200, yy + 1.0)
    lat &= torso
    gaps = torso & ~lat; lab, n = ndimage.label(gaps)
    ys, xs = np.nonzero(torso); mx, my = xs.mean(), ys.mean(); span = max(1.0, (xs.max() - xs.min()) / 2.0)
    for i in range(1, n + 1):
        g = lab == i; gy, gx = np.nonzero(g)
        if len(gx) < 3: lat |= g; continue                                     # a sliver of a gap is part of the weave
        d = abs(gx.mean() - mx) / span
        c.fill(g, hot if d < 0.45 and gy.mean() > my - 2 else em, 0.5)
    xs_ = np.nonzero(lat.any(0))[0]
    if len(xs_):
        x_mid = (xs_.min() + xs_.max()) / 2.0 - 0.5
        lit = lat & (np.arange(c.w)[None, :] < x_mid)
        c.fill(lit, wk, 0.85); c.fill(lat & ~lit, wk, 0.25)
    return lat


def _pumpkin(c, hx, hy, rx, ry, pk, lobes=5):
    """A ribbed pumpkin: lobes side by side, each lit as its own ball (bright on its left), so the grooves between them read by
    themselves without lines. The outer lobes first, the middle one last (nearest)."""
    offs = np.linspace(-1.0, 1.0, lobes) * rx * 0.62
    order = sorted(range(lobes), key=lambda i: -abs(offs[i]))
    whole = c.ellipse(hx, hy, rx, ry)
    for i in order:
        o = offs[i]; w = rx * (0.36 if abs(o) > rx * 0.5 else 0.42); h = ry * (0.86 if abs(o) > rx * 0.5 else 0.98)
        m = c.ellipse(hx + o, hy, w + 0.4, h) & whole
        c.sphere(m, pk, hx + o - w * 0.5, hy - h * 0.5, w + 1.2, h + 1.0, amb=0.25)
    return whole


def _face(c, fx, hy, fi, sq=False, wide=False, rx=7.0):
    """Two triangle eyes and a grin cut into the pumpkin, the fire inside showing; two square teeth left standing in the grin."""
    for d_ in (-rx * 0.5, rx * 0.5):
        x = fx + d_
        if sq: c.fill(c.rect(x - 2.4, hy - 2.6, x + 2.4, hy - 0.6), fi, 0.9)
        else: c.fill(c.poly([(x - 2.8, hy - 0.4), (x + (0.6 if d_ < 0 else -0.6), hy - 5.0), (x + 2.8, hy - 0.4)]), fi, 0.9)
    my = hy + 2.2; mw = rx * 0.95; mh = 3.6 if wide else 2.6
    grin = c.ellipse(fx, my, mw, mh) & ~c.ellipse(fx, my - mh * 0.85, mw + 1.4, mh * 0.75)
    c.fill(grin, fi, 0.9)
    return grin, my


def warden_side(f, k=1.0, pose='idle'):
    ps = {'idle': {}, 'idle2': dict(dy=1, lant=1), 'run0': dict(step=1.0), 'run1': dict(dy=-1, pass_=1), 'run2': dict(step=-1.0), 'run3': dict(dy=-1, pass_=-1),
          'wind': dict(dx=-1, dy=1, lean=-0.12, act='wind'), 'strike': dict(dx=3, lean=0.25, act='strike', step=0.6), 'hurt': dict(dx=-3, lean=-0.25, act='hurt', squint=True),
          'guard': dict(dx=-3, dy=2, lean=-0.18, act='wind2'), 'follow': dict(dx=2, lean=0.15, act='follow', step=0.4)}[pose]
    dx, dy, lean = ps.get('dx', 0), ps.get('dy', 0), ps.get('lean', 0.0); step = ps.get('step', 0.0); pass_ = ps.get('pass_', 0); act = ps.get('act')
    layers = []; hip = (46.0 + dx, 64.0 + dy); th = 18.0
    sh = (hip[0] + math.sin(lean) * th, hip[1] - math.cos(lean) * th)
    def legs(c, st, rp, s_, far):
        lift_ = 3.0 if pass_ * (1 if far else -1) > 0 else 0
        foot = (hip[0] + s_ * 6.0 + (1.0 if not far else -1.4), G - lift_)
        knee = ((hip[0] + foot[0]) / 2.0 + 2.0, (hip[1] + foot[1]) / 2.0 - (1.5 if lift_ else 0))
        m = limb(c, [(hip[0] + (-1.6 if far else 1.6), hip[1] + 2), knee, (foot[0], foot[1] - 3)], [7.0, 6.0, 5.4], st, far=far, shade='cyl')
        for (pt, w_) in ((knee, 6.6), ((foot[0], foot[1] - 4.4), 6.0)):           # rope bindings at knee and ankle
            c.fill(m & c.rect(pt[0] - w_, pt[1] - 1.0, pt[0] + w_, pt[1] + 1.0), rp, 0.45 - (0.2 if far else 0))
        for d_ in (-3.0, -1.0, 1.0, 3.0):                                         # the sheaf splays into loose straw at the foot
            c.thin_line([(foot[0] + d_ * 0.6, foot[1] - 3.0), (foot[0] + d_ * 1.1 + 1.0, G - lift_)], PAL.col(f['straw'], 1 if far else 2))
    # 1. far leg, far arm with the lantern
    c0 = SC(S, k, 2); st0 = c0.mat(f['straw'], 1, f.get('straw_first', 1)); rp0 = c0.mat(f['rope'], 2); ir0 = c0.mat(f['iron'], 2, 1); gl0 = c0.mat(f['fire'], 1, ramp_len(f['fire']) - 2)
    legs(c0, st0, rp0, -step, True)
    la = {'wind': -0.5, 'wind2': -0.7, 'strike': 0.4, 'follow': 0.2, 'hurt': 0.6}.get(act, -0.1) - 0.15 * ps.get('lant', 0)
    sh_far = (sh[0] - 4.0, sh[1] + 2.0)
    hand = (sh_far[0] - 6.0 + math.sin(la) * 2, sh_far[1] - 9.0 + math.cos(la) * 1.5)
    limb(c0, [sh_far, ((sh_far[0] + hand[0]) / 2.0 - 1.0, (sh_far[1] + hand[1]) / 2.0 + 2.0), hand], [4.4, 3.8, 3.2], st0, far=True, shade='cyl')
    lt = (hand[0], hand[1] + 7.0)
    c0.fill(c0.rect(hand[0] - 0.5, hand[1], hand[0] + 0.5, lt[1] - 5.0), ir0, 0.2)                  # the short chain
    c0.face(c0.rect(lt[0] - 3.0, lt[1] - 3.6, lt[0] + 3.0, lt[1] + 3.6), ir0, (-0.3, -0.5, 0.8), amb=0.3)
    c0.fill(c0.rect(lt[0] - 2.0, lt[1] - 2.0, lt[0] + 2.0, lt[1] + 2.6), gl0, 0.9)                 # the flame inside
    c0.face(c0.poly([(lt[0] - 3.6, lt[1] - 3.6), (lt[0], lt[1] - 6.0), (lt[0] + 3.6, lt[1] - 3.6)]), ir0, (-0.4, -0.6, 0.6), amb=0.3)
    layers.append(flat(c0, 6))
    # 2. body: near leg, kilt, wicker torso with embers, beam and mantle, head, crow, near arm with the scythe
    c = SC(S, k, 3); st = c.mat(f['straw'], 2, f.get('straw_first', 1) + 1); rp = c.mat(f['rope'], 2); wk = c.mat(f['wicker'], 2, f.get('wicker_first'))
    em = c.mat(f['fire'], 1, ramp_len(f['fire']) - 3); hot = c.mat(f['fire'], 1, ramp_len(f['fire']) - 2); bm = c.mat(f['beam'], 2, f.get('beam_first'))
    legs(c, st, rp, step, False)
    hem = [(hip[0] + 11.0 + lean * 4, hip[1] + 9.0)]
    for i in range(1, 7):
        t_ = i / 7.0; hem.append((hip[0] + 11.0 + lean * 4 - t_ * 21.0, hip[1] + 9.0 - (2.0 if i % 2 else 0.0)))
    hem.append((hip[0] - 10.0 + lean * 4, hip[1] + 9.0))
    kilt = c.poly([(hip[0] - 7.0, hip[1] - 2.0), (hip[0] + 7.0, hip[1] - 2.0)] + hem)
    c.cylinder(kilt, st, hip[0] - 11.0, hip[0] + 11.0, amb=0.3)
    torso = c.poly([(hip[0] - 7.0, hip[1] - 2.0), (sh[0] - 9.0, sh[1] + 2.0), (sh[0] + 8.0, sh[1] + 2.0), (hip[0] + 6.6, hip[1] - 2.0)])
    _lattice(c, torso, (0.0, 0.36, 0.68, 1.0), (hip[1] - 5.0, (hip[1] + sh[1]) / 2.0 - 1.0), wk, em, hot,
             (hip[0] - 6.0, hip[0] + 5.6, hip[1] - 2.0), (sh[0] - 8.0, sh[0] + 7.0, sh[1] + 2.0))
    c.fill(c.rect(hip[0] - 7.6, hip[1] - 3.0, hip[0] + 7.6, hip[1] - 1.0) & (torso | kilt | c.rect(hip[0] - 7.6, hip[1] - 3.0, hip[0] + 7.6, hip[1] - 1.0)), rp, 0.45)   # the rope belt
    # the beam through the shoulders and the mantle of dead leaves over it, each leaf one colour, point down
    c.face(c.poly([(sh[0] - 13.0, sh[1] - 1.0), (sh[0] + 9.0, sh[1] - 2.0), (sh[0] + 9.0, sh[1] + 1.4), (sh[0] - 13.0, sh[1] + 2.4)]), bm, (-0.2, -0.6, 0.8), amb=0.35)
    lcols = [c.mat(f['leaf1'], 1, ramp_len(f['leaf1']) - 3), c.mat(f['leaf2'], 1, ramp_len(f['leaf2']) - 3), c.mat(f['leaf3'], 1, ramp_len(f['leaf3']) - 3)]
    for i in range(6):
        lx = sh[0] - 11.0 + i * 3.6; ly = sh[1] + 0.6 + (i % 2) * 1.2
        c.fill(c.poly([(lx - 2.6, ly - 1.4), (lx + 2.6, ly - 1.4), (lx + 1.6, ly + 3.0), (lx + 0.2, ly + 6.0 + (i % 3)), (lx - 1.4, ly + 3.0)]), lcols[i % 3], 0.5)
    # the head: a great ribbed pumpkin with fire inside, a crooked stem, the crow
    pk = c.mat(f['pumpkin'], 3, f.get('pumpkin_first')); fi = c.mat(f['fire'], 1, ramp_len(f['fire']) - 2)
    hx, hy = sh[0] + 1.0 + math.sin(lean) * 4, sh[1] - 9.4
    _pumpkin(c, hx, hy, 10.6, 8.6, pk)
    grin, my = _face(c, hx + 3.4, hy, fi, ps.get('squint', False), act in ('strike', 'wind2'), rx=6.6)
    for tx in (hx + 1.4, hx + 5.4): c.fill(c.rect(tx, my - 0.6, tx + 2.0, my + 1.2) & grin, pk, 0.55)      # two teeth
    c.thin_line([(hx - 0.6, hy - 8.2), (hx + 0.2, hy - 11.0), (hx + 2.4, hy - 12.4)], PAL.col(f['stem'], 1), w=2)
    cw = c.mat(f['crow'], 2, 1); cx_, cy_ = hx - 4.6, hy - 9.6
    c.sphere(c.ellipse(cx_, cy_, 3.2, 2.4), cw, cx_ - 1, cy_ - 1, 3.6, 2.8, amb=0.3)
    c.sphere(c.ellipse(cx_ + 2.4, cy_ - 2.6, 2.0, 1.8), cw, cx_ + 2, cy_ - 3, 2.2, 2.0, amb=0.3)
    c.fill(c.poly([(cx_ - 2.4, cy_ - 0.8), (cx_ - 6.4, cy_ + 0.8), (cx_ - 2.2, cy_ + 1.4)]), cw, 0.2)
    c.fill(c.poly([(cx_ + 4.0, cy_ - 3.2), (cx_ + 6.6, cy_ - 2.4), (cx_ + 4.0, cy_ - 1.6)]), c.mat(f['beak'], 1, 2), 0.5)
    c.put(cx_ + 2.8, cy_ - 3.0, PAL.col('magic_red', 2))
    for d_ in (-0.6, 0.8): c.thin_line([(cx_ + d_, cy_ + 2.2), (cx_ + d_, cy_ + 3.0)], PAL.col('coal', 1))
    # the near arm and the scythe
    ang = {'wind': -2.3, 'wind2': -2.6, 'strike': 0.55, 'follow': 1.0, 'hurt': -1.6}.get(act, -1.35)
    sh_n = (sh[0] + 6.0, sh[1] + 2.4)
    up_ = {'wind': -2.2, 'wind2': -2.5, 'strike': 0.2, 'follow': 0.6, 'hurt': 1.9}.get(act, 1.1); fo_ = {'wind': -1.6, 'wind2': -1.9, 'strike': 0.5, 'follow': 0.9, 'hurt': 2.4}.get(act, 0.4)
    el = (sh_n[0] + math.cos(up_) * 8.0, sh_n[1] + math.sin(up_) * 8.0); hd = (el[0] + math.cos(fo_) * 7.0, el[1] + math.sin(fo_) * 7.0)
    limb(c, [sh_n, el, hd], [4.6, 4.0, 3.4], st, shade='cyl')
    for d_ in (-1.0, 1.0): c.thin_line([hd, (hd[0] + math.cos(fo_) * 3.0 + d_ * 0.8, hd[1] + math.sin(fo_) * 3.0 + d_ * 0.6)], PAL.col(f['beam'], 1))   # twig fingers
    ca, sa = math.cos(ang), math.sin(ang)
    def at(d, side=0.0): return (hd[0] + ca * d - sa * side, hd[1] + sa * d + ca * side)
    rc = {'strike': 17.0}.get(act, 26.0)                                        # the strike grips the haft high, so the sweep stays in the frame
    c.thin_line([at(rc - 36.0), at(rc + 1.0)], PAL.col(f['beam'], 1), w=2)
    R = 10.0
    blade_out = [at(rc + R * math.sin(t), -R * (1 - math.cos(t)) * 1.0) for t in np.linspace(0.0, 2.3, 12)]
    blade_in = [at(rc + (R - 3.4) * math.sin(t), -(R - 3.4) * (1 - math.cos(t)) - 0.6) for t in np.linspace(2.1, 0.0, 10)]
    c.face(c.poly(blade_out + blade_in), c.mat(f['steel'], 2, 2), (-0.3, -0.7, 0.6), amb=0.45)
    layers.append(flat(c, 6))
    return compose(layers, selective=True)


def warden_front(f, k=1.0, step=0, back_view=False):
    c = SC(S, k, 5 if back_view else 4); st = c.mat(f['straw'], 2, f.get('straw_first', 1) + 1); rp = c.mat(f['rope'], 2); wk = c.mat(f['wicker'], 2, f.get('wicker_first'))
    em = c.mat(f['fire'], 1, ramp_len(f['fire']) - 3); hot = c.mat(f['fire'], 1, ramp_len(f['fire']) - 2); bm = c.mat(f['beam'], 2, f.get('beam_first')); ir = c.mat(f['iron'], 2, 1)
    mid = 48.0; hip_y = 64.0; sh_y = hip_y - 18.0; up = step % 2
    for sgn in (-1, 1):
        lift_ = 2.0 if (sgn > 0) == bool(up) else 0
        fx = mid + sgn * 5.0
        m = limb(c, [(fx, hip_y + 2), (fx + sgn * 0.6, (hip_y + G) / 2.0), (fx, G - 3 - lift_)], [7.0, 6.0, 5.4], st, shade='cyl')
        for yy in ((hip_y + G) / 2.0, G - 4.4 - lift_): c.fill(m & c.rect(fx - 4, yy - 1.0, fx + 4, yy + 1.0), rp, 0.45)
        for d_ in (-3.0, -1.0, 1.0, 3.0): c.thin_line([(fx + d_ * 0.6, G - 3.0 - lift_), (fx + d_ * 1.1, G - lift_)], PAL.col(f['straw'], 2))
    hem = [(mid + 11.0, hip_y + 9.0)]
    for i in range(1, 8): hem.append((mid + 11.0 - i * 22.0 / 8.0, hip_y + 9.0 - (2.0 if i % 2 else 0.0)))
    hem.append((mid - 11.0, hip_y + 9.0))
    kilt = c.poly([(mid - 7.4, hip_y - 2.0), (mid + 7.4, hip_y - 2.0)] + hem); c.cylinder(kilt, st, mid - 11.0, mid + 11.0, amb=0.3)
    torso = c.poly([(mid - 7.4, hip_y - 2.0), (mid - 10.0, sh_y + 2.0), (mid + 10.0, sh_y + 2.0), (mid + 7.4, hip_y - 2.0)])
    _lattice(c, torso, (0.0, 0.34, 0.66, 1.0), (hip_y - 5.0, (hip_y + sh_y) / 2.0 - 1.0), wk, em, hot,
             (mid - 6.4, mid + 6.4, hip_y - 2.0), (mid - 9.0, mid + 9.0, sh_y + 2.0))
    c.fill(c.rect(mid - 8.0, hip_y - 3.0, mid + 8.0, hip_y - 1.0), rp, 0.45)                        # the rope belt
    if back_view:                                                               # from behind: the cage is shut by a woven back
        c.fill(torso & c.rect(mid - 7, (hip_y + sh_y) / 2.0 + 1.0, mid + 7, hip_y - 5.0), wk, 0.5)
    c.face(c.rect(mid - 17.0, sh_y - 1.4, mid + 17.0, sh_y + 2.0), bm, (-0.2, -0.6, 0.8), amb=0.35)
    lcols = [c.mat(f['leaf1'], 1, ramp_len(f['leaf1']) - 3), c.mat(f['leaf2'], 1, ramp_len(f['leaf2']) - 3), c.mat(f['leaf3'], 1, ramp_len(f['leaf3']) - 3)]
    for i in range(8):
        lx = mid - 13.4 + i * 3.84; ly = sh_y + 1.0 + (i % 2) * 1.2
        c.fill(c.poly([(lx - 2.4, ly - 1.4), (lx + 2.4, ly - 1.4), (lx + 1.5, ly + 3.0), (lx + 0.1, ly + 6.0 + (i % 3)), (lx - 1.3, ly + 3.0)]), lcols[i % 3], 0.5)
    # arms out from the ends of the beam: the scythe in one hand, the lantern held up in the other
    for sgn in (-1, 1):
        a0 = (mid + sgn * 14.0, sh_y + 1.6); a1 = (mid + sgn * 17.0, sh_y + 9.0 - (6.0 if sgn < 0 else 0)); a2 = (mid + sgn * 18.0, sh_y + 15.0 - (14.0 if sgn < 0 else 0))
        limb(c, [a0, a1, a2], [4.4, 3.8, 3.2], st, shade='cyl')
        if sgn < 0:                                                             # the lantern on its chain
            lt = (a2[0], a2[1] + 7.0)
            c.fill(c.rect(a2[0] - 0.5, a2[1], a2[0] + 0.5, lt[1] - 5.0), ir, 0.2)
            c.face(c.rect(lt[0] - 3.0, lt[1] - 3.6, lt[0] + 3.0, lt[1] + 3.6), ir, (-0.3, -0.5, 0.8), amb=0.3)
            c.fill(c.rect(lt[0] - 2.0, lt[1] - 2.0, lt[0] + 2.0, lt[1] + 2.6), hot, 0.9)
            c.face(c.poly([(lt[0] - 3.6, lt[1] - 3.6), (lt[0], lt[1] - 6.0), (lt[0] + 3.6, lt[1] - 3.6)]), ir, (-0.4, -0.6, 0.6), amb=0.3)
        else:                                                                   # the scythe, upright, the blade curving out over the head
            c.thin_line([(a2[0], a2[1] + 12.0), (a2[0], a2[1] - 27.0)], PAL.col(f['beam'], 1), w=2)
            bo = [(a2[0] + 0.5 - 9.0 * math.sin(t), a2[1] - 26.0 + 9.0 * (1 - math.cos(t)) * 0.9) for t in np.linspace(0.0, 2.2, 10)]
            bi = [(a2[0] + 0.5 - 6.0 * math.sin(t), a2[1] - 26.0 + 6.0 * (1 - math.cos(t)) * 0.9 + 2.6) for t in np.linspace(2.0, 0.0, 8)]
            c.face(c.poly(bo + bi), c.mat(f['steel'], 2, 2), (-0.3, -0.7, 0.6), amb=0.45)
    pk = c.mat(f['pumpkin'], 3, f.get('pumpkin_first')); fi = c.mat(f['fire'], 1, ramp_len(f['fire']) - 2)
    hx, hy = mid, sh_y - 9.4
    _pumpkin(c, hx, hy, 11.0, 8.6, pk)
    if not back_view:
        grin, my = _face(c, hx, hy, fi, rx=8.0)
        for tx in (hx - 3.0, hx + 1.0): c.fill(c.rect(tx, my - 0.6, tx + 2.0, my + 1.2) & grin, pk, 0.55)
    c.thin_line([(hx - 0.6, hy - 8.2), (hx + 0.2, hy - 11.0), (hx + 2.4, hy - 12.4)], PAL.col(f['stem'], 1), w=2)
    cw = c.mat(f['crow'], 2, 1); cx_, cy_ = hx - 5.0, hy - 9.4
    c.sphere(c.ellipse(cx_, cy_, 2.8, 2.8), cw, cx_ - 1, cy_ - 1, 3.2, 3.2, amb=0.3)
    c.sphere(c.ellipse(cx_, cy_ - 3.2, 2.0, 1.8), cw, cx_ - 0.6, cy_ - 3.8, 2.2, 2.0, amb=0.3)
    if not back_view:
        c.fill(c.poly([(cx_ - 1.0, cy_ - 2.6), (cx_ + 1.0, cy_ - 2.6), (cx_, cy_ - 0.2)]), c.mat(f['beak'], 1, 2), 0.5)
        for d_ in (-1.0, 1.0): c.put(cx_ + d_ - (1 if d_ < 0 else 0) + 0.5, cy_ - 3.6, PAL.col('magic_red', 2))
    return finish(c, min_patch=6)


def warden_frames(f, P, k=1.0):
    S_ = lambda p: warden_side(f, k, p)
    return [S_('idle'), S_('idle2'), S_('run0'), S_('run1'), S_('run2'), S_('run3'), S_('wind'), S_('strike'), S_('hurt'), S_('guard'), S_('follow'),
            warden_front(f, k, 0), warden_front(f, k, 1), warden_front(f, k, 0, True), warden_front(f, k, 1, True)]


WARDEN_FORMS = [
    {'name': 'common', 'straw': 'straw', 'straw_first': 1, 'rope': 'wood_dark', 'wicker': 'wood', 'wicker_first': 2, 'fire': 'fire', 'beam': 'wood_dark', 'beam_first': 1, 'iron': 'iron',
     'pumpkin': 'cloth_orange', 'pumpkin_first': 1, 'rib': 'leaf_autumn', 'rib_first': 1, 'stem': 'leaf_dark', 'crow': 'cloth_black', 'beak': 'brass', 'steel': 'steel',
     'leaf1': 'leaf_red', 'leaf2': 'leaf_autumn', 'leaf3': 'leaf_gold'},
    {'name': 'Wildmark', 'straw': 'wheat', 'straw_first': 1, 'rope': 'wood_dark', 'wicker': 'wood_dark', 'wicker_first': 2, 'fire': 'fire', 'beam': 'bark_dark', 'beam_first': 1, 'iron': 'iron',
     'pumpkin': 'leaf_red', 'pumpkin_first': 1, 'rib': 'berry', 'rib_first': 1, 'stem': 'leaf_dark', 'crow': 'cloth_black', 'beak': 'brass', 'steel': 'steel',
     'leaf1': 'berry', 'leaf2': 'leaf_red', 'leaf3': 'leaf_autumn'},
    {'name': 'Pale', 'straw': 'salt', 'straw_first': 1, 'rope': 'stone', 'wicker': 'bark_pale', 'wicker_first': 2, 'fire': 'magic_teal', 'beam': 'bark_pale', 'beam_first': 1, 'iron': 'silver',
     'pumpkin': 'cloth_white', 'pumpkin_first': 1, 'rib': 'stone', 'rib_first': 2, 'stem': 'leaf_teal', 'crow': 'cloth_white', 'beak': 'petal_red', 'steel': 'silver',
     'leaf1': 'petal_white', 'leaf2': 'leaf_blossom', 'leaf3': 'salt'},
    {'name': 'Ember', 'straw': 'leaf_autumn', 'straw_first': 1, 'rope': 'ember', 'wicker': 'ember', 'wicker_first': 1, 'fire': 'fire', 'beam': 'ember', 'beam_first': 1, 'iron': 'coal',
     'pumpkin': 'leaf_red', 'pumpkin_first': 1, 'rib': 'ember', 'rib_first': 1, 'stem': 'ember', 'crow': 'ember', 'beak': 'fire', 'steel': 'lava',
     'leaf1': 'fire', 'leaf2': 'lava', 'leaf3': 'ember'},
    {'name': 'Gilded', 'straw': 'gold', 'straw_first': 2, 'rope': 'brass', 'wicker': 'brass', 'wicker_first': 2, 'fire': 'magic_gold', 'beam': 'brass', 'beam_first': 1, 'iron': 'brass',
     'pumpkin': 'gold', 'pumpkin_first': 2, 'rib': 'brass', 'rib_first': 2, 'stem': 'leaf', 'crow': 'salt', 'beak': 'gold', 'steel': 'silver',
     'leaf1': 'gold', 'leaf2': 'salt', 'leaf3': 'petal_yellow'},
]

SPECIES = {'boss_hollow_stag': (HOLLOW, HOLLOW_FORMS, hollow_frames), 'boss_autumn': (None, WARDEN_FORMS, warden_frames)}


def rows(sid, k=1.0):
    P_, forms, fn = SPECIES[sid]; return [fn(f, P_, k) for f in forms]


if __name__ == '__main__':
    import sys
    for sid in (sys.argv[1:] or SPECIES):
        rs = rows(sid)
        sheet([(n, im) for n, im in zip(FRAME_NAMES, rs[0])], os.path.join(PREVIEW, '%s_frames.png' % sid), scale=2, cols=8, bg=PAL.col('grass_autumn', 4), title=sid)
        sheet([(f['name'], fr[0]) for f, fr in zip(SPECIES[sid][1], rs)], os.path.join(PREVIEW, '%s_forms.png' % sid), scale=2, cols=5, bg=PAL.col('grass_autumn', 4), title=sid)
        rep = check_frames(sid, rs); b = used_box([im for fr in rs for im in fr[:6]])
        print(sid, 'pass', sum(r['pass'] for r in rep), '/', len(rep), 'box', b, 'field k', field_k(b))
        for r in rep:
            if not r['pass']: print(report_line(r))
