# 0.92.0 (cards3): the Sunscar Dunes' card pictures (CARD_ART_BRIEFS.md F 17-24).
import math
import numpy as np
from art92_cards3_bodies import *
from art92_cards3_scene import *


def proj_pts(cam, pts):
    return [cam.project(p)[:2] for p in pts]


def contact(bg, cam, feet, rx=3.0, ry=1.2, k=1, dx=0.5):
    """A contact shadow on the painted ground under each foot (the ground one or two steps darker along its own ramp)."""
    for p in feet:
        x, y = cam.project(p)[:2]; bg.darken(bg.ell(x + dx, y + 0.6, rx, ry), k)


# ================================================================== 21 dust_jackal: the pack's call on a dune crest at sunset
from art92_cr3_canids import JACKAL_FORMS
JACKAL_Q = dict(len=27, depth=12.5, back=31, slope=1.2, chest=(8.0, 7.6), haunch=6.6, width=5.8, fore=(6.5, 15.5, 5.5), hind=(10.5, 10.5, 8.0),
                fore_r=(3.0, 2.0, 1.4, 1.3), hind_r=(5.0, 2.9, 1.6, 1.3), neck=(4.5, 9.0), neck_r=(5.2, 4.2, 3.4), head_off=(2.2, 0.8),
                skull=(5.4, 4.5, 4.2), muzzle=(8.0, 2.1), ear=(2.5, 8.6), tail_len=16, tail_r=(2.4, 4.2, 3.0), tail_tip=4.6, saddle=True, gape=2.6,
                hock_back=2.4, sock_h=0)
JACKAL_SPEC = dict(body=('body', 3), belly=('belly', 2), saddle=('saddle', 2), dark=('dark', 2), tip=('tip', 2), socks=('socks', 2, 'body'),
                   spikes=('spikes', 2), horns=('horns', 2))

SUNSET = {
    'base': dict(sky=[(-40, C('cloth_purple', 1)), (0, C('cloth_purple', 2)), (13, C('leaf_blossom', 2)), (25, C('berry', 3)), (36, C('leaf_red', 3)),
                      (46, C('leaf_autumn', 3)), (55, C('cloth_orange', 3)), (61, C('cloth_orange', 4))],
                 sun=[(17, 12, C('cloth_orange', 4)), (11, 9, C('fire', 4)), (7, 7, C('fire', 5))], cloud=(C('cloth_orange', 4), C('leaf_blossom', 3), C('cloth_purple', 2)),
                 far=C('leaf_blossom', 1), slope=C('barrens', 3), slope2=C('barrens', 2), deep=C('barrens', 1), crest=C('fire', 4), rip=C('barrens', 2),
                 rim=C('fire', 4), amb=0.40, star=True),
    'pale': dict(sky=[(-40, C('cloth_pink', 2)), (0, C('cloth_pink', 3)), (16, C('cloth_pink', 4)), (34, C('leaf_blossom', 6)), (48, C('light_warm', 2)),
                      (58, C('fire', 5))],
                 sun=[(17, 12, C('light_warm', 2)), (11, 9, C('fire', 5)), (7, 7, C('salt', 4))], cloud=(C('salt', 4), C('cloth_pink', 4), C('cloth_pink', 3)),
                 far=C('cloth_pink', 3), slope=C('barrens', 5), slope2=C('barrens', 4), deep=C('barrens', 3), crest=C('fire', 5), rip=C('barrens', 4),
                 rim=C('fire', 5), amb=0.52, star=False),
    'dusk': dict(sky=[(-40, C('cloth_navy', 1)), (0, C('cloth_navy', 2)), (16, C('adamant', 2)), (30, C('adamant', 3)), (44, C('cloth_purple', 3)),
                      (54, C('cloth_pink', 3)), (61, C('cloth_pink', 4))],
                 sun=[(14, 6, C('cloth_pink', 4)), (9, 4, C('leaf_blossom', 6))], cloud=(C('cloth_pink', 3), C('cloth_purple', 2), C('cloth_navy', 2)),
                 far=C('ground_crystal', 3), slope=C('ground_crystal', 2), slope2=C('ground_crystal', 1), deep=C('ground_crystal', 0), crest=C('cloth_pink', 4),
                 rip=C('ground_crystal', 1), rim=C('cloth_pink', 4), amb=0.38, star=True),
    'gilded': dict(sky=[(-40, C('cloth_orange', 2)), (0, C('cloth_orange', 3)), (18, C('cloth_orange', 4)), (34, C('light_warm', 1)), (48, C('light_warm', 2)),
                        (58, C('fire', 5))],
                   sun=[(18, 13, C('light_warm', 2)), (12, 10, C('fire', 5)), (7, 7, C('magic_gold', 4))], cloud=(C('fire', 5), C('cloth_orange', 4), C('leaf_autumn', 3)),
                   far=C('desert', 3), slope=C('desert', 3), slope2=C('desert', 2), deep=C('desert', 1), crest=C('fire', 5), rip=C('desert', 2),
                   rim=C('fire', 5), amb=0.44, star=False),
}


def jackal_pack(fi, f, mats):
    s = Sculpt(); out = {}
    spikes = bool(f.get('spikes')); horns = bool(f.get('horns'))
    ec = C(*f['eye'])
    # the lead: on the crest right of centre, facing left and a little toward us, head thrown up, yipping
    g = s.group()
    lead = canid(s, JACKAL_Q, dict(feet={'nf': (2.5, 0, 0.5), 'ff': (-1.0, 0, -0.5), 'nh': (2.5, 0, 0), 'fh': (-0.5, 0, 0)}, head_yaw=10, head_pitch=50,
                                   mouth=0.8, ears_back=0.3, near=-1, tail=-80, tail_z=2.0, neck_off=(0.5, 3.0, 0), spikes=spikes, horns=horns,
                                   eye=eye_stamp(ec, None, 2, 1)))
    R = rot(heading(150)); T = V(22, 0, 0); s.xform(R, T, g)
    out['lead'] = (R, T, lead)
    # the pack mates, farther back along the crest to the left: one calling with it, one turned toward the lead
    for key, at, hd, hp, hy, mo in (('m1', V(-50, 0, -100), 125, 42, 0, 0.6), ('m2', V(-16, 0, -160), 55, 12, -14, 0.0)):
        g = s.group()
        info = canid(s, JACKAL_Q, dict(feet={'nf': (1.5, 0, 0), 'ff': (-1.5, 0, 0), 'nh': (2.0, 0, 0), 'fh': (-0.5, 0, 0)}, head_yaw=hy, head_pitch=hp,
                                       mouth=mo, near=-1 if hd > 90 else 1, tail=-75, spikes=spikes, horns=horns, eye=eye_stamp(ec, None, 1, 1)))
        R = rot(heading(hd)); s.xform(R, at, g); out[key] = (R, at, info)
    return s, out


def jackal_paint(fi, f, W, H, oy, look):
    LK = SUNSET[look if look in SUNSET else 'base']
    mats = form_mats(f, JACKAL_SPEC); mats['nose'] = ('ink', 1, 1); mats['mouth'] = ('petal_red', 1, 2)
    s, parts = jackal_pack(fi, f, mats)
    cam = Cam((0, 18, -40), scale=0.95, sx=66, sy=56, pitch=-3, dist=210)
    L = (0.72, 0.30, -0.62)
    rim = LK['rim'] if look != 'elem' else ELEMENT_AIR[f['name']]['rim']
    img, info = creature(s, cam, mats, L=L, amb=LK['amb'], rim=rim, rim_dir=(0.9, 0.35, -0.3), rim_thr=0.05, rim_w=1, bounce=((0, -1, 0.8), 0.16),
                         min_patch=4)
    bg = Bg(W, H, oy)
    sky(bg, LK['sky'], wave=1.0, period=90)
    # long thin clouds lit from below by the low sun
    for (cx, cy, w) in ((34, 22, 26), (98, 33, 20), (62, 8, 18)):
        cloud(bg, [(cx - w * 0.5, cy, w * 0.42, 2.2), (cx, cy - 1, w * 0.5, 2.8), (cx + w * 0.45, cy + 0.5, w * 0.38, 1.8)], LK['cloud'][0], LK['cloud'][1], LK['cloud'][2], lit_dir=(0.5, 0.9), cut=0.15)
    if LK['star']:
        bg.px(44, 9, C('snow', 7))
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)): bg.px(44 + dx, 9 + dy, C('snow', 5))
    # where each jackal's feet fall on screen: the crest runs along them
    feet = {k: [to_world(R, T, info_['legs'][n]['foot']) for n in ('nf', 'ff', 'nh', 'fh')] for k, (R, T, info_) in parts.items()}
    fs = {k: [cam.project(p) for p in v] for k, v in feet.items()}
    ly = max(p[1] for p in fs['lead']); m1y = max(p[1] for p in fs['m1']); m2y = max(p[1] for p in fs['m2'])
    lx = np.mean([p[0] for p in fs['lead']]); m1x = np.mean([p[0] for p in fs['m1']]); m2x = np.mean([p[0] for p in fs['m2']])
    glow_disc(bg, 118, ly - 6, LK['sun'])
    # a far dune range low behind the crest, hazy in the glow
    land(bg, [(-10, m1y - 6), (14, m1y - 10), (44, m1y - 5), (74, m2y - 2), (104, ly - 9), (144, ly - 7)], LK['far'])
    crest = [(-10, m1y + 1.2), (m1x, m1y + 0.4), (m2x + 6, m2y + 0.6), (lx - 16, ly - 3.0), (lx + 6, ly - 3.4), (144, ly - 0.5)]
    m, ys = land(bg, crest, LK['slope'])
    # the crest line catches the sun: a bright lip along its top
    for x in range(bg.W):
        y = int(math.floor(ys[x] + oy))
        if 0 <= y < bg.H: bg.a[y, x] = LK['crest']
    # the near slope falls away below: a darker shelf, ripples, and (on the Mythic) a long calm foot
    land(bg, [(-10, ly + 11), (40, ly + 8), (90, ly + 12), (144, ly + 10)], LK['slope2'])
    ripples(bg, m & (bg.y > ys[None, :] + 3) & (bg.y < ly + 9), LK['rip'], 0, ly - 1, 134, ly + 9, gap=4, amp=0.8, len_=11, seed=4)
    ripples(bg, bg.y > ly + 13, LK['rip'] if look != 'pale' else LK['deep'], 0, ly + 15, 134, 200, gap=7, amp=1.0, len_=18, seed=9)
    land(bg, [(-10, ly + 70), (60, ly + 66), (144, ly + 72)], LK['deep'])
    ripples(bg, bg.y > ly + 76, shade(LK['deep'], 1), 0, ly + 78, 134, 210, gap=9, amp=1.0, len_=20, seed=12)
    for k in feet: contact(bg, cam, feet[k], 3.4 if k == 'lead' else 2.0, 1.0, 1)
    if look == 'elem': element_air(bg, f['name'], bg.y < ly - 6, seed=41)
    if look == 'gilded': gold_motes(bg, bg.y < ly - 6, 16, 43)
    bg.paste(img, 0, 0)
    if look == 'elem': element_air(bg, f['name'], (bg.y > ly + 2) & (bg.y < 100), seed=47, n=5)
    R, T, li = parts['lead']; hx, hy = cam.project(to_world(R, T, li['head']))[:2]
    return bg.image(), (hx, hy + oy)


CARDS = {'dust_jackal': (jackal_paint, JACKAL_FORMS)}


# ================================================================== the Sunscar Dunes' shared looks (horizon-relative sky stops)
DLOOK = {
    'noon': dict(sky=[(-200, C('water', 4)), (-46, C('water', 5)), (-30, C('water', 6)), (-16, C('water', 7)), (-6, C('ice', 4))],
                 far=(C('sand', 6), C('sand', 5)), mid=(C('desert', 6), C('desert', 4)), near=(C('desert', 6), C('desert', 5), C('desert', 4)),
                 haze=C('sand', 7), stone=(C('sandstone', 4), C('sandstone', 3), C('sandstone', 2)), L=(-0.30, 0.90, 0.32), amb=0.36, rim='own',
                 sun=(C('salt', 4), C('fire', 5), C('light_warm', 2))),
    'soft': dict(sky=[(-200, C('ice', 3)), (-40, C('ice', 4)), (-22, C('snow', 7)), (-8, C('salt', 4))],
                 far=(C('sand', 7), C('sand', 6)), mid=(C('sand', 7), C('sand', 5)), near=(C('sand', 7), C('sand', 6), C('sand', 5)),
                 haze=C('salt', 4), stone=(C('sandstone', 5), C('sandstone', 4), C('sandstone', 3)), L=(-0.30, 0.90, 0.40), amb=0.50, rim='own',
                 sun=(C('salt', 4), C('fire', 5), C('light_warm', 2))),
    'dusk': dict(sky=[(-200, C('cloth_navy', 1)), (-50, C('cloth_navy', 2)), (-34, C('adamant', 2)), (-20, C('adamant', 3)), (-10, C('cloth_purple', 3)), (-4, C('cloth_pink', 3))],
                 far=(C('ground_crystal', 4), C('ground_crystal', 3)), mid=(C('ground_crystal', 5), C('ground_crystal', 3)), near=(C('ground_crystal', 5), C('ground_crystal', 4), C('ground_crystal', 3)),
                 haze=C('cloth_pink', 3), stone=(C('stone_warm', 2), C('ground_crystal', 2), C('ground_crystal', 1)), L=(-0.55, 0.55, 0.45), amb=0.34, rim=C('cloth_pink', 4),
                 sun=(C('cloth_pink', 4), C('cloth_pink', 3), C('cloth_purple', 3))),
    'gold': dict(sky=[(-200, C('cloth_orange', 4)), (-46, C('light_warm', 1)), (-30, C('light_warm', 2)), (-14, C('fire', 5)), (-6, C('fire', 4))],
                 far=(C('desert', 5), C('desert', 4)), mid=(C('desert', 7), C('barrens', 5)), near=(C('desert', 7), C('desert', 5), C('barrens', 5)),
                 haze=C('fire', 5), stone=(C('sandstone', 5), C('sandstone', 3), C('barrens', 3)), L=(-0.80, 0.42, 0.42), amb=0.36, rim=C('fire', 5),
                 sun=(C('fire', 5), C('fire', 4), C('light_warm', 2))),
}


def dlook(look, base):
    """Which shared look a form's picture uses: the brief's own for Common, Wildmark and the Epic; softer for Pale; dusk for Dusk;
    golden hour for Gilded."""
    return {'base': base, 'elem': base, 'pale': 'soft', 'dusk': 'dusk', 'gilded': 'gold'}[look]


def desert_ground(bg, LK, hz, far_pts=None, mid_pts=None, seed=1, haze=True):
    """Sky, far dunes, middle dunes and the near sand, from a horizon line at master row hz."""
    sky(bg, [(hz + d, c) for d, c in LK['sky']], wave=0.8, period=110)
    if far_pts is None: far_pts = [(-10, hz - 4), (24, hz - 9), (60, hz - 5), (96, hz - 10), (144, hz - 6)]
    dune(bg, far_pts, 6, LK['far'][0], LK['far'][1], side=1)
    if mid_pts is None: mid_pts = [(-10, hz + 1), (30, hz - 3), (74, hz + 2), (110, hz - 2), (144, hz + 2)]
    dune(bg, mid_pts, 8, LK['mid'][0], LK['mid'][1], side=1)
    m, ys = land(bg, [(-10, hz + 4), (60, hz + 3), (144, hz + 5)], LK['near'][0])
    if haze:
        for i, y in enumerate((hz - 1, hz + 1)):
            bg.line([(4 + i * 30, y), (30 + i * 30, y - 0.6), (60 + i * 30, y)], LK['haze'])
    return m


def wind_arch(bg, x, base, h, w, col, col2):
    """The Wind Arch, small on the horizon: two leaning legs of rock under a thin span."""
    outer = bg.poly([(x - w / 2, base), (x - w / 2 + 2, base - h * 0.7), (x - w / 4, base - h), (x + w / 4, base - h), (x + w / 2 - 1, base - h * 0.75), (x + w / 2, base)])
    inner = bg.ell(x, base, w * 0.3, h * 0.66)
    bg.put(outer & ~inner, col); bg.put(outer & ~inner & (bg.x > x + w * 0.15), col2)


# ================================================================== 17 dune_scorpion: the ambush, erupting from the sand
from art92_cr3_bugs import SCORP_FORMS


def scorpion(s, pose, f):
    """A desert scorpion in model space (x forward). pose: claw spread and opening, tail cock, body lift. Each plate, tail bead and
    claw segment is its own part, so a line separates it from the next."""
    # the body: a carapace and five overlapping plates, each its own part
    s.ell((7.0, 5.4, 0), (5.6, 3.4, 5.8), 'shell')
    for i, x0 in enumerate((2.2, -1.6, -5.2, -8.6, -11.6)):
        w = 6.4 - i * 0.55
        s.ell((x0, 5.6 - i * 0.15, 0), (2.6, 3.5 - i * 0.2, w), 'shell')
    if f.get('spikes'):
        for x0 in (-7.8, -4.4, -1.0):
            s.cone((x0, 8.6, 0), (x0 - 0.8, 12.6, 0), 1.4, 0.2, 'spikes')
    if f.get('horns'):
        for zs in (1, -1): s.cone((10.2, 7.8, zs * 1.8), (11.8, 11.0, zs * 2.8), 0.9, 0.2, 'horns')
    # eight walking legs from under the front half, four a side, fanned, each bent up at its knee
    feet = []
    for zs in (1, -1):
        for i, (rx, fx, fz) in enumerate(((7.5, 12.5, 9.5), (4.8, 7.0, 12.0), (1.8, 0.0, 12.5), (-1.4, -6.5, 11.0))):
            root = V(rx, 4.0, zs * 5.0); foot = V(fx, pose.get('foot_y', 0.0), zs * fz)
            knee = root + (foot - root) * 0.42 + V(0, 5.0, 0)
            p = s.part(); dl = -0.10 if zs < 0 else 0.0
            s.tube([root, knee, foot], [1.2, 0.95, 0.5], 'leg', p, dl=dl, smooth=True)
            feet.append(foot)
    # the pincer arms: upper arm, forearm, a long swollen hand, a fixed finger above and a moving one below, gaping
    sp, op, rs = pose.get('spread', 1.0), pose.get('open', 1.0), pose.get('raise_', 0.0)
    for zs in (1, -1):
        sh = V(10.5, 4.8, zs * 3.6); el = V(13.5, 6.5 + rs * 0.5, zs * (7.0 + 2.5 * sp)); wr = V(17.5, 7.5 + rs, zs * (7.0 + 3.0 * sp))
        s.tube([sh, el], [1.6, 1.5], 'claw', s.part()); s.tube([el, wr], [1.5, 1.6], 'claw', s.part())
        hp = s.part(); hand = wr + V(3.0, 0.3, -zs * 0.4)
        s.ell(hand, (3.6, 2.2, 2.0), 'claw', part=hp, R=rotY(zs * 10))
        base = hand + V(2.8, 0.0, -zs * 0.3)
        fp = s.part()
        s.tube([base + V(0, 0.8, 0), base + V(2.4, 1.6 + 1.6 * op, 0), base + V(5.2, 1.2 + 2.0 * op, -zs * 0.3)], [1.0, 0.8, 0.3], 'claw', fp, smooth=True)
        mp = s.part()
        s.tube([base + V(0, -0.8, 0), base + V(2.2, -1.6 - 1.4 * op, 0), base + V(4.8, -1.2 - 1.8 * op, -zs * 0.3)], [0.9, 0.7, 0.3], 'claw', mp, smooth=True)
    # the tail: five beads on a thin cord, arching up and forward over the back; a bulb; a sting curving down toward the head
    ck = pose.get('cock', 1.0)
    ctrl = [V(-13.2, 6.4, 0), V(-16.8, 10.6, 0), V(-17.4, 15.6, 0), V(-14.6 + ck, 19.8, 0), V(-9.8 + 2 * ck, 21.6 + ck, 0)]
    curve = path(ctrl); acc = np.cumsum([0] + [np.linalg.norm(b - a) for a, b in zip(curve[:-1], curve[1:])])
    pts = [curve[int(np.searchsorted(acc, acc[-1] * t))] if t < 1 else curve[-1] for t in np.linspace(0, 1, 5)]
    for i, q in enumerate(pts):                                    # five beads, each touching the next: a line where they meet
        s.ell(q, (2.6 - i * 0.12, 2.6 - i * 0.12, 2.4 - i * 0.12), 'shell')
    d_ = unit(pts[-1] - pts[-2]); bulb = pts[-1] + d_ * 3.6 + V(0, -0.4, 0)
    s.ell(bulb, (2.8, 2.2, 2.1), 'sting')
    s.tube([bulb + V(1.9, -0.6, 0), bulb + V(3.6, -1.9, 0), bulb + V(3.9, -4.2, 0)], [1.0, 0.6, 0.2], 'sting', s.part(), smooth=True)
    for zs in (1, -1): s.eye((10.8, 8.6, zs * 1.1), eye_stamp(C(*f['eye']), None, 1, 1))
    return dict(feet=feet, tail=pts, bulb=bulb)


def ground_mat(col, tones=3, up=1):
    """A material on the ramp of a painted ground colour, so a heap of sand in 3D matches the painted sand round it."""
    st = step_of(col); n = len(PAL.ramp(st[0])); first = max(1, min(n - tones, st[1] - tones + 1 + up))
    return (st[0], first, tones)


def sand_bank(bg, pts, LK, depth=6, seed=1):
    """A bank of loose sand thrown up in front of something bursting out: a lumpy lip through `pts`, lit along its top, and grains
    flying off it."""
    xs = np.arange(bg.W) + 0.5; ys = ridge_y(xs, pts); m = bg.under(ys) & (bg.y < ys[None, :] + depth + 40)
    bg.put(m, LK['near'][0]); lip = m & (bg.y < ys[None, :] + 1.0); bg.put(lip, LK['haze'])
    bg.put(m & (bg.y > ys[None, :] + depth), LK['near'][1])
    rng = np.random.RandomState(seed)
    for (x, y) in pts[1:-1]:
        for j in range(5):
            gx = x + rng.uniform(-8, 8); gy = y - rng.uniform(2, 9)
            bg.px(gx, gy, LK['near'][0] if j % 2 else LK['haze'])
    return ys


def scorpion_paint(fi, f, W, H, oy, look):
    LK = DLOOK[dlook(look, 'noon')]
    mats = form_mats(f, dict(shell=('shell', 4), claw=('claw', 3), sting=('sting', 3), leg=('leg', 2), spikes=('spikes', 2), horns=('horns', 2)))
    s = Sculpt(); g = s.group()
    info = scorpion(s, dict(spread=1.2, open=1.3, cock=1.0, raise_=3.0, reach=0.0, foot_y=-1.2), f)
    R = rot(heading(62), 10); T = V(0, 1.2, 0); s.xform(R, T, g)
    cam = fit_cam(s, (0, 8, 0), (8, 14, 118, 92), pitch=5, dist=140, anchor=(0.3, 0.6))
    hz = int(cam.horizon()) if cam.horizon() else 60
    rim = LK['rim'] if look != 'elem' else ELEMENT_AIR[f['name']]['rim']
    L = (-0.55, 0.78, 0.40) if dlook(look, 'noon') == 'noon' else LK['L']
    img, inf = creature(s, cam, mats, L=L, amb=0.22, rim=rim, rim_dir=(0.6, 0.8, -0.4), rim_thr=0.45, bounce=((0, -1, 0.3), 0.22),
                        cut_below=0.0, min_patch=4, spec=('shell', 'claw', 'sting'), spec_thr=0.96, eps=1.0)
    bg = Bg(W, H, oy)
    desert_ground(bg, LK, hz, far_pts=[(-10, hz - 3), (40, hz - 6), (80, hz - 3), (120, hz - 8), (144, hz - 5)],
                  mid_pts=[(-10, hz + 2), (20, hz - 1), (64, hz + 2), (104, hz - 1), (144, hz + 1)])
    wind_arch(bg, 16, hz - 2, 11, 16, shade(LK['far'][1], 1), shade(LK['far'][1], 2))
    ripples(bg, bg.y > hz + 4, LK['near'][1], 0, hz + 8, 134, 220, gap=5, amp=0.9, len_=13, seed=21)
    sh, ct = ground_shadow(s, cam, L, 0.0)
    bg.darken_m(sh | ct, 1)
    bg.paste(img, 0, 0)
    # the sand it bursts from: a lip of loose sand over its feet, and sand pouring off its back
    fp = sorted([cam.project(to_world(R, T, q))[:2] for q in info['feet']])
    gy = np.mean([p[1] for p in fp])
    sand_bank(bg, [(-10, gy + 6), (fp[0][0] - 6, gy + 1), ((fp[0][0] + fp[-1][0]) / 2, gy - 2), (fp[-1][0] + 6, gy + 1), (144, gy + 7)], LK, 5, 7)
    rng = np.random.RandomState(5)                                   # grains thrown up off its back by the burst
    for i in range(16):
        q = V(rng.uniform(-12, 6), rng.uniform(9.5, 15), rng.uniform(-7, 7)); x, y = cam.project(to_world(R, T, q))[:2]
        bg.px(x, y, LK['haze'] if i % 3 else LK['near'][1])
        if i % 4 == 0: bg.px(x + 1, y, LK['near'][0])
    if look == 'elem': element_air(bg, f['name'], bg.y < hz + 30, seed=51)
    if look == 'gilded': gold_motes(bg, bg.y < hz, 14, 53)
    fx, fy = cam.project(to_world(R, T, V(11, 8, 0)))[:2]
    return bg.image(), (fx, fy + oy)


CARDS['dune_scorpion'] = (scorpion_paint, SCORP_FORMS)


def arc_len_pts(ctrl, n):
    """n points evenly spaced along a smooth path through ctrl, and the path's direction at each."""
    curve = path(ctrl); acc = np.cumsum([0] + [np.linalg.norm(b - a) for a, b in zip(curve[:-1], curve[1:])])
    out = []
    for t in np.linspace(0, 1, n):
        i = min(len(curve) - 2, int(np.searchsorted(acc, acc[-1] * t))); out.append((curve[i], unit(curve[i + 1] - curve[i]), t))
    return out


def worm(s, ctrl, radius, mat, paint_at=None, part=None, n=None):
    """A long body (a snake, a skink) as balls along a path; radius(t) its thickness at t in 0..1 (head end at t = 1);
    paint_at(t) -> painter list for the ball at t (bands, belly). One part, so it reads as one smooth body."""
    total = sum(np.linalg.norm(V(*b) - V(*a)) for a, b in zip(ctrl[:-1], ctrl[1:]))
    n = n or max(8, int(total / 0.9)); seg = max(1, int(round(n * 9.0 / max(1.0, total))))   # a new part every 9 units of length
    first = None
    for i, (q, d, t) in enumerate(arc_len_pts([V(*c) for c in ctrl], n)):
        if part is None and i % seg == 0: cur = s.part(); first = first or cur
        s.ball(q, radius(t), mat, part=part if part is not None else cur, paint=paint_at(t, q, d) if paint_at else None)
    return part if part is not None else first


# ================================================================== 18 sand_skink: swimming up out of a dune toward us
from art92_cr3_reptiles import SKINK_FORMS, COBRA_FORMS


def sand_collar(bg, cam, q, d, r, LK):
    """Where a body goes into or comes out of the sand: a heaped lip round it, lit on top, a shaded groove on the near side, and a
    wake of two ripples spreading back from it, as from a swimmer."""
    x, y = cam.project(V(q[0], 0, q[2]))[:2]; rx = r * cam.scale * 1.9; ry = r * cam.scale * 0.85
    ring = bg.ell(x, y, rx + 2.5, ry + 1.8) & ~bg.ell(x, y - 0.3, rx * 0.55, ry * 0.5)
    bg.put(ring, LK['near'][0]); bg.put(ring & (bg.y < y - ry * 0.25), LK['haze'])
    bg.put(bg.ell(x, y + 0.8, rx + 2.5, ry + 1.8) & ~bg.ell(x, y, rx + 2.5, ry + 1.8), LK['near'][2])
    dx, dz = -d[0], -d[2]; n_ = math.hypot(dx, dz) or 1; dx, dz = dx / n_, dz / n_
    for side in (1, -1):
        px_, pz_ = -dz * side, dx * side
        a0 = cam.project(V(q[0] + px_ * r * 1.6, 0, q[2] + pz_ * r * 1.6))[:2]
        a1 = cam.project(V(q[0] + (px_ * 2.6 + dx * 5) * r, 0, q[2] + (pz_ * 2.6 + dz * 5) * r))[:2]
        bg.line([a0, ((a0[0] + a1[0]) / 2, (a0[1] + a1[1]) / 2 + 0.6), a1], LK['near'][2])
        bg.line([(a0[0], a0[1] - 1), ((a0[0] + a1[0]) / 2, (a0[1] + a1[1]) / 2 - 0.4), (a1[0], a1[1] - 1)], LK['haze'])


def skink_paint(fi, f, W, H, oy, look):
    """0.92.0: swimming up out of the dune toward us: head and shoulders out of the sand, the near foreleg paddling, the far one
    digging in; behind it the sand bulges over its hidden back and tail in a ridge back toward the far dunes; sand streams off it."""
    LK = DLOOK[dlook(look, 'gold')]
    mats = form_mats(f, dict(body=('body', 3), belly=('belly', 2), dark=('dark', 2), crystals=('crystals', 2), horns=('horns', 2)))
    s = Sculpt(); g0 = s.group()
    ctrl = [(-52, -6.5, -24), (-40, -4.5, -16), (-27, -2.2, -8), (-14, 1.2, -2), (-3, 3.8, 3), (6, 5.4, 4.5), (12, 8.4, 9.5), (14.5, 9.6, 10.5)]
    def R_(t):
        return 1.0 + 3.6 * min(1.0, t / 0.45)
    def paint_at(t, q, d):
        band = (int(t * 16) % 2 == 0) and 0.12 < t < 0.92
        P_ = [(lambda Pm, Nm: Nm[:, 1] < -0.35, 'belly')]
        if band: P_.append((lambda Pm, Nm: Nm[:, 1] > 0.10, 'dark'))
        return P_
    worm(s, ctrl, R_, 'body', paint_at)
    # the wedge head, turned up toward us, almost no neck
    hp = s.part(); g = s.group()
    s.ell((0, 0, 0), (5.4, 3.3, 3.9), 'body', part=hp, paint=[(lambda Pm, Nm: Nm[:, 1] < -0.3, 'belly')])
    s.ell((4.2, -0.5, 0), (3.2, 2.2, 2.8), 'body', part=hp, paint=[(lambda Pm, Nm: Nm[:, 1] < -0.3, 'belly')])
    for zs in (1, -1): s.eye((2.0, 1.1, zs * 3.1), eye_stamp(C(*f['eye']), C('snow', 7) if f['eye'][0] == 'ink' else None, 2, 2))
    s.line([(6.8, -1.3, 2.0), (4.0, -1.1, 3.3), (1.0, -0.7, 3.7)], shade(PAL.col(f['body'], 1), 0))
    if f.get('horns'):
        for zs in (1, -1): s.cone((-1.5, 2.6, zs * 1.6), (-3.4, 5.2, zs * 2.4), 0.8, 0.2, 'horns')
    s.xform(rot(heading(62), 32), (14.2, 10.0, 11.2), g)
    # one foreleg paddling at the sand, out to the side, elbow out, toes spread
    lp = s.part(); sh = V(7.2, 4.8, 9.4); el = V(8.4, 2.4, 14.6); ft = V(13.4, 0.7, 15.6)
    s.tube([sh, el, ft], [1.7, 1.3, 1.0], 'body', lp)
    for dz in (-1.2, 0, 1.2): s.tube([ft, ft + V(1.9, -0.4, dz)], [0.6, 0.35], 'body', lp)
    lp2 = s.part(); s.tube([V(5.0, 4.2, 1.6), V(4.6, 1.2, -1.8), V(8.0, -1.6, -1.6)], [1.6, 1.3, 1.0], 'body', lp2)   # far foreleg, digging
    pts = arc_len_pts([V(*c) for c in ctrl], 80)
    cross = [i for i in range(1, len(pts)) if (pts[i - 1][0][1] > 0) != (pts[i][0][1] > 0)]     # where it goes in and out of the sand
    if f.get('crystals'):
        for t_ in (0.17, 0.25, 0.80, 0.88):
            q, d, _ = pts[int(t_ * 79)]
            if q[1] > 0.5: s.cone(q + V(0, R_(t_) * 0.8, 0), q + V(0, R_(t_) * 0.8 + 3.8, 0) - d * 1.2, 1.2, 0.2, 'crystals')
    RY = rot(heading(8), 0); s.xform(RY, (0, 0, 0), g0)                 # the whole swim turned more toward us
    pts = [(RY @ q, RY @ d, t) for q, d, t in pts]
    cam = fit_cam(s, (0, 2, 0), (6, 34, 120, 96), pitch=10, dist=150, anchor=(0.5, 0.64), above=0.5)
    rim = LK['rim'] if look != 'elem' else ELEMENT_AIR[f['name']]['rim']
    L = (-0.85, 0.42, 0.30) if dlook(look, 'gold') == 'gold' else LK['L']
    img, inf = creature(s, cam, mats, L=L, amb=0.32, rim=rim, rim_dir=(-0.8, 0.6, 0.0), rim_thr=0.35, cut_below=0.0, min_patch=4,
                        spec=('body', 'dark'), spec_thr=0.94)
    bg = Bg(W, H, oy)
    hz = cam.horizon(); hz = 20 if hz is None else int(hz)
    desert_ground(bg, LK, hz, far_pts=[(-10, hz - 5), (30, hz - 10), (70, hz - 4), (104, hz - 9), (144, hz - 5)],
                  mid_pts=[(-10, hz + 2), (40, hz - 2), (86, hz + 3), (144, hz - 1)])
    ripples(bg, bg.y > hz + 5, LK['near'][1], -10, hz + 8, 144, 240, gap=5, amp=1.0, len_=14, seed=27, slope=-0.08)
    for (px, py) in ((18, hz + 14), (112, hz + 52), (122, hz + 18)):
        bg.put(bg.ell(px, py, 1.6, 1.0), LK['stone'][1]); bg.px(px - 1, py - 1, LK['stone'][0])
    ridge = bg.all() & False; top = ridge.copy(); crest = ridge.copy()          # the sand bulging over its hidden back and tail
    for q, d, t in pts:
        if q[1] >= 0.3: continue
        x, y = cam.project(V(q[0], 0, q[2]))[:2]; w = max(2.2, (R_(t) * 0.8 + 1.2) * cam.scale)
        ridge |= bg.ell(x, y + 0.6, w * 1.1, w * 0.62); top |= bg.ell(x - 0.4, y - 0.7, w * 0.95, w * 0.42); crest |= bg.ell(x - 0.6, y - 1.4, w * 0.6, w * 0.2)
    bg.put(ridge, LK['near'][2]); bg.put(top, LK['near'][0]); bg.put(crest, LK['haze'])
    sh, ct = ground_shadow(s, cam, L, 0.0)
    bg.darken_m(sh, 1); bg.darken_m(ct, 2)
    bg.paste(img, 0, 0)
    for i in cross:
        q, d, t = pts[i]; sand_collar(bg, cam, q, d if pts[i][0][1] > pts[i - 1][0][1] else -d, R_(t) * 0.55, LK)
    rng = np.random.RandomState(9)                                                     # sand streaming off its glossy back
    for i in range(16):
        q, d, t = pts[rng.randint(6, 78)]
        if q[1] < 1.8: continue
        x, y = cam.project(q + V(0, R_(t) * 0.9, 0))[:2]
        stream(bg, x + rng.randint(-1, 2), y, y + rng.randint(3, 6), [LK['haze'], LK['near'][0]], 0.3, 70 + i, 1)
    if look == 'elem': element_air(bg, f['name'], bg.y < hz + 40, seed=57)
    if look == 'gilded': gold_motes(bg, bg.y < hz + 30, 14, 59)
    fx, fy = cam.project(RY @ V(15.5, 10.0, 11))[:2]
    return bg.image(), (fx, fy + oy)


CARDS['sand_skink'] = (skink_paint, SKINK_FORMS)


# ================================================================== 19 prickle_walker: arms up to the coming rain
from art92_cr3_misc import CACTUS_FORMS, TORTOISE_FORMS


def rib_paint(n=8, w=0.16, phase=0.0, axis_x=0.0, axis_z=0.0):
    return (lambda Pm, Nm: np.mod(np.arctan2(Pm[:, 2] - axis_z, Pm[:, 0] - axis_x) / (2 * math.pi) * n + phase, 1.0) < w, 'rib')


def cactus_body(s, f, pose):
    """A walking saguaro: one ribbed column, two arms out and up (not at the same height), a crown flower, a face, two root feet."""
    col = s.part(); lean = pose.get('lean', 0)
    s.ell((0, 17, 0), (6.4, 15.5, 6.4), 'body', part=col, clip=((0, -1, 0), -2.0), paint=[rib_paint(8, 0.15)])
    # arms: out from the trunk, an elbow, then up; the near (right) arm lower
    for zs, y0, top, out in ((1, 12.0, 25.0 + pose.get('lift', 0), 11.0), (-1, 16.5, 30.0 + pose.get('lift', 0), 10.5)):
        ap = s.part(); a0 = V(0, y0, zs * 4.6); el = V(0.6, y0 - 0.5, zs * out); up = V(0.8 + pose.get('reach', 0), top, zs * (out + 1.0))
        s.tube([a0, el + V(0, 0.2, -zs * 1.4), el, el + V(0.2, 3.0, zs * 0.4), up], [3.0, 3.0, 3.1, 3.0, 2.8], 'body', ap,
               paint=[rib_paint(6, 0.16, 0.0, 0.6, zs * out)])
        s.ball(up + V(0, 0.8, 0), 2.6, 'body', part=ap)
    # the crown flower: five petals round a pale centre
    fp = s.part(); top = V(0, 32.3, 0)
    for i in range(5):
        a = i * 2 * math.pi / 5 + 0.3; s.ell(top + V(math.cos(a) * 1.9, 0.6, math.sin(a) * 1.9), (1.5, 1.0, 1.5), 'flower', part=fp)
    s.ball(top + V(0, 1.2, 0), 1.0, 'center', part=fp)
    if f.get('spikes'):
        for zs in (-1, 0, 1):
            b_ = V(-3.0, 27.0 - abs(zs) * 3, zs * 3.0); s.cone(b_, b_ + V(-2.4, 3.6, zs * 0.8), 1.2, 0.2, 'spikes')
    # root feet
    for zs, dx in ((1, 0.8), (-1, -0.8)):
        s.ell((dx + pose.get('step', 0) * zs, 1.2, zs * 3.2), (3.2, 1.6, 2.6), 'root')
    # the face on the front of the trunk: two dark eyes, an open mouth
    for zs in (1, -1): s.eye((6.0, 21.0, zs * 1.9), [(0, 0, C(*f['eye'])), (0, 1, C(*f['eye'])), (1, 0, C(*f['eye'])), (1, 1, C(*f['eye']))])
    s.eye((6.3, 17.2, 0.0), [(0, 0, C('ink', 1)), (1, 0, C('ink', 1)), (0, 1, C('berry', 1)), (1, 1, C('berry', 1)), (-1, 0, C('ink', 1)), (-1, 1, C('ink', 1))])
    return dict(top=top)


def spine_ticks(s, cx, cy0, cy1, rx, n=8, col=None, step=3.2, rz=None, face_only=True, phase=0.0):
    """Rows of pale spines down each rib: short ticks set on the column's surface (hidden where the column turns away)."""
    rz = rz or rx
    for i in range(n):
        a = (i + 0.5 + phase) / n * 2 * math.pi
        for y in np.arange(cy0, cy1, step):
            k = math.sqrt(max(0.0, 1 - ((y - (cy0 + cy1) / 2) / ((cy1 - cy0) / 2 + 2)) ** 2))
            p = V(math.cos(a) * rx * k * 1.03, y, math.sin(a) * rz * k * 1.03)
            s.eye(p, [(0, 0, col), (1, 0, col)] if math.cos(a) > 0 else [(0, 0, col), (-1, 0, col)])


def cactus_paint(fi, f, W, H, oy, look):
    LK = DLOOK[dlook(look, 'noon')]
    stormy = look in ('base', 'elem')
    mats = form_mats(f, dict(body=('body', 3), rib=('rib', 2), flower=('flower', 2), spikes=('spikes', 2)))
    mats['center'] = ('petal_yellow', 3, 1); mats['root'] = (f['rib'], f.get('rib_first'), 2)
    s = Sculpt(); g = s.group()
    cactus_body(s, f, dict(lift=2.0, reach=0.8))
    sc = C(f['spine'], 2) if f['spine'] != 'fur_cream' else C('fur_cream', 2)
    spine_ticks(s, 0, 8, 28, 6.4, 8, sc, 5.0)
    R = rot(heading(62), -7); s.xform(R, (0, 0, 0), g)
    cam = fit_cam(s, (0, 16, 0), (8, 10, 76, 92), pitch=-7, dist=150, anchor=(0.35, 0.9))
    hz = int(cam.horizon()) if cam.horizon() else 70
    L = (0.70, 0.45, -0.50) if stormy else LK['L']
    rim = (C('light_warm', 2) if stormy else LK['rim']) if look != 'elem' else ELEMENT_AIR[f['name']]['rim']
    img, inf = creature(s, cam, mats, L=L, amb=0.40 if stormy else LK['amb'], rim=rim, rim_dir=(0.9, 0.3, -0.3), rim_thr=0.1, min_patch=4,
                        glow=('center',), bounce=((-0.6, 0.2, 0.8), 0.18) if stormy else None)
    bg = Bg(W, H, oy)
    if stormy:
        sky(bg, [(-200, C('slate', 2)), (hz - 54, C('slate', 3)), (hz - 34, C('stone', 3)), (hz - 18, C('stone', 4)), (hz - 6, C('salt', 2))], 0.6, 90)
        cloud(bg, [(80, hz - 52, 26, 12), (108, hz - 56, 26, 13), (134, hz - 50, 22, 12), (96, hz - 42, 24, 9), (124, hz - 40, 20, 8)],
              C('slate', 3), C('slate', 2), C('slate', 1), lit_dir=(-0.4, -0.9))
        beam = bg.poly([(60, hz - 46), (70, hz - 50), (98, hz + 4), (76, hz + 4)])
        bg.lighten(beam & (bg.y < hz + 4), 1)
        rain = bg.poly([(86, hz - 40), (140, hz - 44), (140, hz + 8), (98, hz + 8)])
        fx_drops(bg, 40, rain, [C('ice', 3), C('ice', 2)], 4, 1, 63, 5)
        plain = (C('barrens', 5), C('barrens', 4), C('barrens', 3))
    else:
        sky(bg, [(hz + d, c) for d, c in LK['sky']], 0.6, 90)
        cloud(bg, [(96, hz - 44, 22, 9), (118, hz - 48, 20, 10), (108, hz - 36, 18, 7)], LK['sky'][-1][1], LK['sky'][-2][1], LK['sky'][-3][1])
        plain = LK['near']
    land(bg, [(-10, hz - 2), (40, hz - 5), (90, hz - 2), (144, hz - 4)], shade(plain[1], 1))
    m, ys = land(bg, [(-10, hz + 1), (144, hz + 2)], plain[0])
    cracks(bg, m & (bg.y > hz + 3), plain[2], hz + 4, 210, seed=4, cell0=8, cell1=30)
    for (x, h_, arm) in ((20, 9, 1), (110, 7, -1), (122, 11, 1)):
        mini_cactus(bg, x, hz + 2, h_, C('leaf_dark', 2), C('leaf_dark', 3), arm)
    sh, ct = ground_shadow(s, cam, (0.6, 0.6, 0.5), 0.0)
    bg.darken_m(sh | ct, 1)
    bg.paste(img, 0, 0)
    if stormy:
        fx_drops(bg, 10, bg.rect(70, 10, 134, 90), [C('ice', 4)], 3, 1, 67, 9)
    if look == 'elem': element_air(bg, f['name'], bg.y < hz, seed=69)
    if look == 'gilded': gold_motes(bg, bg.y < hz, 14, 71)
    fx, fy = cam.project(to_world(R, V(0, 0, 0), V(6, 20, 0)))[:2]
    return bg.image(), (fx, fy + oy)


CARDS['prickle_walker'] = (cactus_paint, CACTUS_FORMS)


# ================================================================== 20 sun_cobra: reared, hood spread, spitting fiery venom
def cobra_paint(fi, f, W, H, oy, look):
    LK = DLOOK[dlook(look, 'noon')]
    mats = form_mats(f, dict(body=('body', 3), belly=('belly', 2), dark=('dark', 2), hood=('hood', 3), horns=('horns', 2)))
    mats['mouth'] = ('petal_red', 1, 2)
    s = Sculpt()
    # the coils: two loops on the sand, the upper one smaller; each loop its own parts, so a line shows where one lies on another
    ctrl = []
    for i in range(30):
        a = 0.4 + i / 29.0 * 3.7 * math.pi; r = 13.5 - i * 0.24
        ctrl.append((math.cos(a) * r, 2.8 + 2.6 * (i / 29.0), math.sin(a) * r * 0.85))
    ctrl += [(1.0, 8.0, 1.0), (2.2, 14, -0.6), (-0.8, 21, 0.6), (0.0, 26, 1.6)]
    def R_(t): return 0.5 + 2.9 * min(1.0, t / 0.16)
    def paint_at(t, q, d):
        P_ = [(lambda Pm, Nm: (Nm[:, 2] > 0.55) & (Pm[:, 1] > 9), 'belly')]
        if int(t * 30) % 3 == 0 and t < 0.86: P_.append((lambda Pm, Nm: Nm[:, 1] > 0.25, 'dark'))
        return P_
    worm(s, ctrl, R_, 'body', paint_at)
    # the hood: the spread neck, broad and flat from the front, narrowing into the neck; the pale throat panel down its middle
    hp = s.part()
    pal_ = [(lambda Pm, Nm: (Nm[:, 2] > 0.25) & (np.abs(Pm[:, 0]) < 2.8 + (Pm[:, 1] - 26) * 0.12), 'belly')]
    s.ell((0, 33.0, 1.8), (10.2, 7.6, 1.5), 'hood', part=hp, paint=pal_)
    s.ell((0, 28.0, 1.9), (6.4, 6.0, 1.7), 'hood', part=hp, paint=pal_)
    s.tube([(0, 24, 1.6), (0, 30, 2.0)], [3.1, 3.0], 'body', hp, paint=pal_)
    # the head: blunt, above the hood, tipped toward us, the mouth wide (no tongue), fangs curving in and down
    g = s.group(); hd = s.part()
    s.ell((0, 0, 0), (5.0, 3.0, 5.4), 'body', part=hd, paint=[(lambda Pm, Nm: Nm[:, 1] < -0.55, 'belly')])
    jw = s.part(); s.ell((0, -3.0, 1.8), (3.9, 1.2, 3.8), 'belly', part=jw)
    s.ell((0, -1.6, 3.1), (3.0, 1.3, 2.2), 'mouth', part=jw)
    for xs in (1, -1): s.eye((xs * 4.4, 0.8, 1.8), eye_stamp(C(*f['eye']), None, 1, 2))
    for xs in (1, -1): s.eye((xs * 1.8, -1.4, 5.1), [(0, 0, C('salt', 3)), (0, 1, C('salt', 3))])
    if f.get('horns'):
        for xs in (1, -1): s.cone((xs * 1.6, 1.8, -0.6), (xs * 2.8, 4.8, -1.6), 0.9, 0.2, 'horns')
    RH = rotY(-16) @ rotX(-20); s.xform(RH, (0.4, 41.0, 3.0), g)
    cam = fit_cam(s, (0, 22, 0), (26, 8, 114, 96), pitch=8, dist=120, anchor=(0.6, 0.75))
    hz = int(cam.horizon()) if cam.horizon() else 66
    L = (0.45, 0.80, 0.40) if dlook(look, 'noon') == 'noon' else LK['L']
    rim = LK['rim'] if look != 'elem' else ELEMENT_AIR[f['name']]['rim']
    img, inf = creature(s, cam, mats, L=L, amb=0.30, rim=rim, rim_dir=(-0.8, 0.4, -0.2), rim_thr=0.4, min_patch=4, spec=('body', 'hood', 'dark'), spec_thr=0.95,
                        bounce=((-1, 0, 0.4), 0.18), eps=1.2)
    bg = Bg(W, H, oy)
    desert_ground(bg, LK, hz, far_pts=[(-10, hz - 4), (40, hz - 8), (90, hz - 4), (144, hz - 9)], mid_pts=[(-10, hz + 1), (60, hz - 2), (144, hz + 2)])
    ox = 104; ob = bg.poly([(ox - 7, hz + 4), (ox - 5, hz - 46), (ox - 1, hz - 52), (ox + 3, hz - 47), (ox + 5, hz - 49), (ox + 7, hz + 4)])
    bg.put(ob, LK['stone'][0]); bg.put(ob & (bg.x > ox + 1), LK['stone'][1])
    for yy in range(int(hz - 40), int(hz), 9): bg.put(ob & (bg.y >= yy) & (bg.y < yy + 1), LK['stone'][2])
    bg.put(bg.ell(ox, hz + 4, 16, 4) & (bg.y > hz), LK['mid'][0])
    for (bx_, w_) in ((84, 6), (122, 5)): bg.put(bg.rect(bx_, hz - 1, bx_ + w_, hz + 3), LK['stone'][1]); bg.put(bg.rect(bx_, hz - 1, bx_ + w_, hz), LK['stone'][0])
    ripples(bg, bg.y > hz + 5, LK['near'][1], 0, hz + 9, 134, 220, gap=5, amp=0.9, len_=14, seed=29)
    sh, ct = ground_shadow(s, cam, L, 0.0)
    bg.darken_m(sh | ct, 1)
    bg.paste(img, 0, 0)
    # the venom: a bright arc of fire off to the left, drops trailing
    mx, my = cam.project(to_world(RH, V(0.4, 41.0, 3.0), V(0, -1.6, 5.0)))[:2]
    arc = [(mx - 3, my + 1), (mx - 18, my - 7), (mx - 36, my - 4), (mx - 60, my + 12)]
    q = curve_pts([(x, y + oy) for x, y in arc])
    vc = [C('fire', 5), C('fire', 4), C('fire', 3)] if f['name'] != 'Storm' else [C('magic_gold', 4), C('magic_gold', 3), C('cloth_yellow', 3)]
    for i, (x, y) in enumerate(q):
        if 0 <= x < W:
            for dy, cc in ((-1, vc[1]), (0, vc[0]), (1, vc[2])):
                if 0 <= y + dy < H: bg.a[y + dy, x] = cc
    for j, (x, y) in enumerate(q[::6][2:]):
        bg.px(x - 2, y - oy + 4 + j % 2 * 2, vc[1]); bg.px(x - 3, y - oy + 4 + j % 2 * 2, vc[2])
    if look == 'elem': element_air(bg, f['name'], bg.y < hz, seed=73)
    if look == 'gilded': gold_motes(bg, bg.y < hz, 14, 75)
    fx, fy = cam.project(to_world(RH, V(0.4, 41.0, 3.0), V(0, 0, 2)))[:2]
    return bg.image(), (fx, fy + oy)


CARDS['sun_cobra'] = (cobra_paint, COBRA_FORMS)


# ================================================================== 22 dune_strider: sprinting ahead of a sandstorm
from art92_cr3_birds import STRIDER_FORMS


def strider_body(s, f, pose):
    """An ostrich in model space: egg body, small half-open wings edged with plumes, a plume tail, a long bare neck stretched forward,
    a small flat head with big eyes and a broad flat beak, two long bare legs (the knee hidden in the body), two toes a foot."""
    s.ell((0, 30, 0), (11.5, 8.6, 8.2), 'body', R=rotZ(-8), paint=[(lambda Pm, Nm: Pm[:, 1] < 24.5, 'belly')])
    for zs in (1, -1):                                     # wings half open for balance, on the flanks, edged with white plumes
        wp = s.part(); g = s.group()
        s.ell((-1.0, 0, 0), (8.5, 1.8, 5.2), 'wing', part=wp)
        for i, x0 in enumerate((-8.0, -4.5, -1.0, 2.5)):
            s.ell((x0, -0.6, 4.6 - abs(x0) * 0.08), (2.2, 1.4, 2.0), 'wing_edge', part=wp)
        s.xform(rotX(zs * (32 + pose.get('wing', 10))) , (0.0, 33.0, zs * 6.2), g)
    tp = s.part()                                          # the white plume tail
    for (x, y, z, r) in ((-11.0, 34.5, 0, 3.0), (-12.5, 32.0, 2.4, 2.5), (-12.5, 32.0, -2.4, 2.5), (-13.6, 35.6, 0.0, 2.4)):
        s.ball((x, y, z), r, 'tail', part=tp)
    for x0 in (-4, 0, 4):
        s.ell((x0, 37.2, 0), (2.4, 1.2, 3.0), 'body', R=rotZ(-10))
    # the neck: long, thin and bare, stretched forward and up
    ne = V(*pose['head']); np_ = s.part()
    s.tube([V(8.0, 34.0, 0), V(13.5, 37.5 + pose.get('neck_bow', 0), 0), ne + V(-2.0, -0.6, 0)], [2.7, 2.0, 1.7], 'neck', np_)
    g = s.group(); hp = s.part()
    s.ell((0, 0, 0), (3.6, 2.5, 3.0), 'neck', part=hp)
    s.ell((3.6, -0.6, 0), (3.2, 0.9, 1.8), 'beak', part=hp)
    for zs in (1, -1): s.eye((0.8, 0.7, zs * 2.6), eye_stamp(C(*f['eye']), C('snow', 7) if f['eye'][0] == 'ink' else None, 2, 2))
    if f.get('spikes'):
        for i in range(3): s.cone((-1.0 - i * 1.6, 2.0, 0), (-2.6 - i * 1.6, 4.6, 0), 0.9, 0.2, 'spikes')
    if f.get('horns'):
        for zs in (1, -1): s.cone((-1.0, 2.0, zs * 1.4), (-2.8, 4.6, zs * 2.0), 0.8, 0.2, 'horns')
    s.xform(rotZ(pose.get('head_pitch', 0)), ne, g)
    # the legs: knee hidden in the body, the ankle bends backward, the long foot bone, two toes (the big one takes the weight)
    feet = []
    for zs, (kn, an, ft, td) in ((1, pose['near_leg']), (-1, pose['far_leg'])):
        hip = V(1.0, 27.0, zs * 4.0)
        bird_leg(s, hip, V(kn[0], kn[1], zs * 4.4), V(an[0], an[1], zs * 4.6), V(ft[0], ft[1], zs * 4.6), 'legs', (2.2, 1.3, 1.05),
                 ((4.2, 0.0), (2.4, zs * 1.2)), dl=0.0 if zs > 0 else -0.12, toe_dir=V(*td))
        feet.append(V(ft[0], ft[1], zs * 4.6))
    return dict(feet=feet, head=ne)


def strider_paint(fi, f, W, H, oy, look):
    LK = DLOOK[dlook(look, 'noon')]
    stormy = look in ('base', 'elem')
    mats = form_mats(f, dict(body=('body', 3), belly=('belly', 2), wing=('wing', 3), wing_edge=('wing_edge', 2), tail=('tail', 2), neck=('neck', 3),
                             beak=('beak', 2), legs=('legs', 3), spikes=('spikes', 2), horns=('horns', 2)))
    s = Sculpt(); g = s.group()
    info = strider_body(s, f, dict(head=(23.5, 43.0, 0), head_pitch=-6, wing=6,
                                   near_leg=((5.0, 22.0), (12.0, 12.5), (19.0, 1.4), (1, -0.15, 0)),
                                   far_leg=((-2.0, 22.0), (-7.0, 13.0), (-13.5, 4.5), (0.6, -1.0, 0))))
    R = rot(heading(28), -4); T = V(0, 1.0, 0); s.xform(R, T, g)
    cam = fit_cam(s, (0, 24, 0), (14, 6, 96, 90), pitch=-6, dist=160, anchor=(0.35, 0.8))
    hz = int(cam.horizon()) if cam.horizon() else 70
    if stormy:
        L = (0.65, 0.45, 0.60); rim = C('light_cool', 2) if look != 'elem' else ELEMENT_AIR[f['name']]['rim']; amb = 0.36
    else:
        L = LK['L']; rim = LK['rim']; amb = LK['amb']
    img, inf = creature(s, cam, mats, L=L, amb=amb, rim=rim, rim_dir=(-0.8, 0.4, -0.4), rim_thr=0.2, min_patch=4, eps=1.2)
    bg = Bg(W, H, oy)
    if stormy:
        # a dim ochre sky, and the storm wall towering over the left half, lightning flickering inside it
        sky(bg, [(-200, C('desert', 3)), (hz - 50, C('desert', 4)), (hz - 26, C('sand', 5)), (hz - 8, C('sand', 6))], 0.6, 80)
        rng = np.random.RandomState(8); lobes = []
        for row in range(5):                                       # big rolling billows, the wall leaning over the left half
            for i in range(4):
                x = -8 + i * 22 + row * 9 + rng.uniform(-4, 4); y = hz - 74 + row * 16 + i * 9 + rng.uniform(-3, 3)
                if x < 128: lobes.append((x, y, 16 + rng.uniform(0, 5), 12 + rng.uniform(0, 4)))
        cloud(bg, lobes, C('desert', 4), C('desert', 3), C('desert', 2), lit_dir=(0.6, -0.7), cut=0.3)
        bolt(bg, [(30, hz - 70), (38, hz - 50), (26, hz - 32)], C('light_cool', 2), C('sand', 6), branch=((4, 10, 8),), seed=5)
        land(bg, [(-10, hz), (144, hz + 1)], C('sand', 5)); flr = (C('sand', 5), C('sand', 4), C('desert', 4))
    else:
        desert_ground(bg, LK, hz, haze=False); flr = LK['near']
        if look == 'dusk' or look == 'pale':
            cloud(bg, [(20, hz - 30, 22, 14), (46, hz - 22, 22, 12), (8, hz - 10, 20, 10)], LK['far'][0], LK['far'][1], shade(LK['far'][1], 1))
    m = bg.y > hz + 1
    bg.put(m, flr[0]); ripples(bg, m, flr[1], 0, hz + 4, 134, 220, gap=6, amp=0.6, len_=16, seed=33)
    sh, ct = ground_shadow(s, cam, (0.5, 0.8, 0.3), 0.0)
    bg.darken_m(sh | ct, 1)
    # dust kicked up behind its feet
    for q in info['feet']:
        x, y = cam.project(to_world(R, T, q))[:2]
        for k_, (dx, dy, r_) in enumerate(((-6, -2, 3.0), (-11, -4, 2.4), (-15, -3, 1.8))):
            bg.put(bg.ell(x + dx, y + dy, r_ * 1.4, r_), flr[0] if k_ else shade(flr[0], -1))
    bg.paste(img, 0, 0)
    if look == 'elem': element_air(bg, f['name'], bg.y < hz, seed=77)
    if look == 'gilded': gold_motes(bg, bg.y < hz, 14, 79)
    fx, fy = cam.project(to_world(R, T, info['head']))[:2]
    return bg.image(), (fx, fy + oy)


CARDS['dune_strider'] = (strider_paint, STRIDER_FORMS)


# ================================================================== 23 dome_tortoise: drinking at the oasis
DAWN = dict(sky=[(-200, C('water', 6)), (-44, C('water', 7)), (-28, C('ice', 4)), (-14, C('cloth_pink', 4)), (-6, C('light_warm', 2))],
            far=(C('sand', 6), C('sand', 5)), mid=(C('desert', 6), C('desert', 5)), near=(C('desert', 6), C('desert', 5), C('desert', 4)),
            haze=C('sand', 7), stone=(C('sandstone', 4), C('sandstone', 3), C('sandstone', 2)), L=(-0.60, 0.65, 0.45), amb=0.40, rim='own',
            sun=(C('salt', 4), C('fire', 5), C('light_warm', 2)))
WATERS = {'base': (C('water', 5), C('water', 4), C('water', 6), C('water', 7)), 'soft': (C('water', 6), C('water', 5), C('water', 7), C('ice', 4)),
          'dusk': (C('cloth_navy', 3), C('cloth_navy', 2), C('cloth_purple', 3), C('cloth_pink', 3)), 'gold': (C('water', 6), C('water', 5), C('light_warm', 1), C('fire', 5))}


def tortoise_body(s, f, pose):
    """A giant tortoise: a high dome of plates over a ring of rim plates, flat underneath, four thick straight legs at its corners with
    blunt claws, a wrinkled neck from the front opening, a beaked head, a little garden on top."""
    SX, SY, SZ, CY = pose.get('shell', (15.5, 12.5, 13.0, 11.0)); LX = SX * 0.58     # 0.92.0: the shell's size can be set (a longer, lower dome)
    cen = [V(0, 1, 0)]                                         # scute centres on the dome: one on top, a ring of 6, a ring of 10
    for i in range(6): a_ = i * math.pi / 3 + 0.3; cen.append(V(math.cos(a_) * 0.62, 0.78, math.sin(a_) * 0.62))
    for i in range(10): a_ = i * math.pi / 5; cen.append(V(math.cos(a_) * 0.93, 0.36, math.sin(a_) * 0.93))
    cen = np.array([unit(c) for c in cen])
    def plates(Pm, Nm):
        u = np.stack([Pm[:, 0] / SX, (Pm[:, 1] - CY) / SY, Pm[:, 2] / SZ], 1); u = u / np.maximum(1e-6, np.linalg.norm(u, axis=1, keepdims=True))
        d = np.sort(np.arccos(np.clip(u @ cen.T, -1, 1)), axis=1)
        return ((d[:, 1] - d[:, 0]) < 0.075) & (Pm[:, 1] > 7.2) | ((Pm[:, 1] > 6.7) & (Pm[:, 1] < 7.3)) | \
               ((np.abs(np.mod(np.arctan2(Pm[:, 2], Pm[:, 0]) / (2 * math.pi) * 14, 1.0) - 0.5) < 0.06) & (Pm[:, 1] <= 7.2))
    sp = s.part()
    s.ell((0, CY, 0), (SX, SY, SZ), 'shell', part=sp, clip=((0, -1, 0), -4.6),
          paint=[(lambda Pm, Nm: Pm[:, 1] < 7.2, 'rim'), (plates, 'groove')])
    # legs at the corners, under the rim
    feet = []
    for (x, zs) in ((LX, 1), (-LX, 1), (LX, -1), (-LX, -1)):
        lp = s.part(); top = V(x, 6.5, zs * 8.5); ft = V(x + (0.6 if x > 0 else -0.4), 0.0, zs * 9.0)
        s.tube([top, ft + V(0, 1.4, 0)], [3.2, 3.0], 'skin', lp, dl=-0.1 if zs < 0 else 0.0, paint=[(lambda Pm, Nm: np.abs(Pm[:, 1] - 2.6) < 0.35, 'wrinkle')])
        s.ell(ft + V(0.2, 0.9, 0), (3.4, 1.2, 3.2), 'skin', part=lp)
        for dz in (-1.4, 0, 1.4): s.ell(ft + V(3.2, 0.7, dz), (0.9, 0.7, 0.7), 'claw', part=lp)
        feet.append(ft)
    # the neck, stretched down to the water, wrinkled in rings; the beaked head
    hd = V(*pose['head'])
    ctrl = [V(SX - 3.0, 8.0, 0), V(SX + 2.0, 7.0, 0.5), lerp(V(SX + 2.0, 7.0, 0.5), hd, 0.6) + V(0, 0.6, 0), hd + V(-2.6, 0.6, 0)]
    np_ = s.part()
    for i, (q, d, t) in enumerate(arc_len_pts(ctrl, 18)):
        s.ball(q, 2.9 - t * 0.6, 'skin', part=np_, paint=[(lambda Pm, Nm, w=(i % 5 == 2): np.full(len(Pm), w) & (Nm[:, 1] > -0.2), 'wrinkle')])
    g = s.group(); hp = s.part()
    s.ell((0, 0, 0), (3.6, 2.7, 2.8), 'skin', part=hp)
    s.ell((2.8, -0.7, 0), (1.6, 1.4, 1.6), 'beak', part=hp)
    for zs in (1, -1): s.eye((1.0, 0.9, zs * 2.4), eye_stamp(C(*f['eye']), C('snow', 7) if f['eye'][0] == 'ink' else None, 1, 1))
    if f.get('horns'):
        for zs in (1, -1): s.cone((-0.6, 2.2, zs * 1.2), (-2.0, 4.6, zs * 1.8), 0.8, 0.2, 'horns')
    s.xform(rotZ(pose.get('head_pitch', -20)), hd, g)
    # the garden on top: tufts of green and a flower (more of them on the Gilded form)
    gp = s.part()
    for (x, z, r) in ((-1.0, 0.0, 3.2), (2.6, 1.6, 2.4), (-4.0, -1.8, 2.2), (1.0, -2.6, 2.0), (-3.0, 2.4, 1.8)):
        y = CY + SY * math.sqrt(max(0.0, 1 - (x / SX) ** 2 - (z / SZ) ** 2)) - 0.8
        s.ell((x, y + r * 0.35, z), (r, r * 0.7, r), 'garden', part=gp)
    fl = [(0.6, 1.0)] + ([(-3.4, -1.0), (2.8, -2.0)] if f.get('more_flowers') else [])
    for (x, z) in fl:
        y = 11.0 + 12.5 * math.sqrt(max(0.0, 1 - (x / 15.5) ** 2 - (z / 13.0) ** 2)) + 2.0
        s.tube([(x, y - 2.0, z), (x + 0.3, y + 0.6, z)], [0.5, 0.4], 'garden', gp)
        for i in range(5):
            a = i * 2 * math.pi / 5; s.ell((x + math.cos(a) * 1.1 + 0.3, y + 1.0, z + math.sin(a) * 1.1), (0.9, 0.6, 0.9), 'flower', part=gp)
    if f.get('fins'):
        for i, x in enumerate((-6, -1.5, 3)):
            s.box((x, 24.6 - abs(x) * 0.25, 0), (1.6, 2.4, 0.4), 'fins', R=rotZ(-15))
    return dict(feet=feet, head=hd)


def tortoise_paint(fi, f, W, H, oy, look):
    key = dlook(look, 'noon'); LK = DAWN if key == 'noon' else DLOOK[key]
    wat = WATERS['base' if key == 'noon' else key]
    mats = form_mats(f, dict(shell=('shell', 3), rim=('rim', 2), groove=('groove', 1), skin=('skin', 3), garden=('garden', 2), flower=('flower', 2),
                             fins=('fins', 2), horns=('horns', 2)))
    mats['claw'] = (f['claw'], None, 1); mats['beak'] = (f['skin'], max(1, (f.get('skin_first') or 1) - 1), 2)
    mats['wrinkle'] = (f['skin'], max(1, (f.get('skin_first') or 1)), 1)
    s = Sculpt(); g = s.group()
    info = tortoise_body(s, f, dict(head=(26.5, 1.2, 0), head_pitch=-26, shell=(18.5, 11.0, 13.5, 10.0)))
    R = rot(heading(16)); T = V(-6, 0, -4); s.xform(R, T, g)
    cam = fit_cam(s, (0, 10, 0), (6, 20, 112, 64), pitch=7, dist=200, anchor=(0.35, 0.9))
    hz = int(cam.horizon()) if cam.horizon() else 40
    rim = LK['rim'] if look != 'elem' else ELEMENT_AIR[f['name']]['rim']
    img, inf = creature(s, cam, mats, L=LK['L'], amb=LK['amb'], rim=rim, rim_dir=(0.7, 0.6, -0.3), rim_thr=0.45, min_patch=4, spec=('shell',), spec_thr=0.97)
    # its reflection: the same sculpture mirrored in the water's surface (y = -0.6), from the same camera
    sm = Sculpt(); sm.P = [dict(d, c=d['c'] * V(1, -1, 1) + V(0, -1.2, 0), R=np.diag([1.0, -1.0, 1.0]) @ d['R'] @ np.diag([1.0, -1.0, 1.0]),
                                 clip=None if d.get('clip') is None else (d['clip'][0] * V(1, -1, 1), d['clip'][1] + 1.2 * d['clip'][0][1])) for d in s.P]
    rimg, _ = creature(sm, cam, mats, L=(LK['L'][0], -LK['L'][1], LK['L'][2]), amb=LK['amb'] - 0.08, rim=None, min_patch=4, lines=False)
    bg = Bg(W, H, oy)
    sky(bg, [(hz + d, c) for d, c in LK['sky']], 0.6, 100)
    dune(bg, [(-10, hz - 6), (30, hz - 14), (70, hz - 7), (110, hz - 13), (144, hz - 8)], 6, LK['far'][0], LK['far'][1], 1)
    # palms behind the pool: curved trunks, drooping fronds
    for (px, ph, lean) in ((104, 40, 5), (122, 30, -4), (14, 34, 3)):
        base = (px, hz + 2); top = (px + lean, hz + 2 - ph)
        for i in range(ph):
            t = i / float(ph); x = base[0] + lean * t * t; y = base[1] - i
            bg.put(bg.rect(x - 1, y, x + 1.5, y + 1), C('bark', 3) if i % 3 else C('bark', 2))
        for a in (-150, -120, -60, -30, -95, 200, 20):
            r_ = 10 + (a % 3) * 2; aa = math.radians(a)
            ex = top[0] + math.cos(aa) * r_; ey = top[1] + math.sin(aa) * r_ * 0.5 + 6
            bg.line([top, ((top[0] + ex) / 2, top[1] + math.sin(aa) * r_ * 0.3 - 2), (ex, ey)], C('leaf_dark', 3) if a > 0 or a < -100 else C('leaf', 3), 2)
    m, ys = land(bg, [(-10, hz + 1), (60, hz), (144, hz + 2)], LK['mid'][0])
    # the near shore under the tortoise, then the pool across the bottom of the picture
    fp = [cam.project(to_world(R, T, q)) for q in info['feet']]
    shore = max(p[1] for p in fp) + 2
    bg.put(bg.y > hz + 4, LK['near'][0])
    water = bg.y > shore + 1
    wcol = wat[0]; bg.put(water, wcol)
    bg.put(water & (bg.y < shore + 3), wat[2])
    # reeds at the water's edge
    for (rx, n_) in ((112, 6), (124, 5), (8, 5), (24, 4)):
        for i in range(n_):
            x0 = rx + i * 2 - n_; h_ = 8 + (i * 7) % 6
            bg.line([(x0, shore + 2), (x0 + (i % 3 - 1), shore + 2 - h_)], C('reed', 2) if i % 2 else C('reed', 3))
    sh, ct = ground_shadow(s, cam, LK['L'], 0.0)
    bg.darken_m((sh | ct) & ~water[oy:oy + MH] if oy == 0 else (sh | ct), 1)
    # the reflection, a step darker, broken into rows by little ripples
    # 0.92.0: tinted into the pool's own blues (two steps by the reflected brightness), so it reads as a reflection, not a twin
    ra = np.array(rimg); lum = (0.299 * ra[..., 0] + 0.587 * ra[..., 1] + 0.114 * ra[..., 2])
    sel = ra[..., 3] > 0; lo, hi = (np.percentile(lum[sel], 35), np.percentile(lum[sel], 80)) if sel.any() else (0, 0)
    tints = (shade(wcol, 2), shade(wcol, 1))
    for y in range(MH):
        dx = (1 if (y // 2) % 3 == 0 else (-1 if (y // 2) % 3 == 2 else 0))
        for x in range(MW):
            if ra[y, x, 3] > 0 and y + oy < H and water[y + oy, x]:
                xx = min(MW - 1, max(0, x + dx)); bg.a[y + oy, xx] = tints[0 if lum[y, x] < lo else 1]
    bg.paste(img, 0, 0)
    # ripples spreading from its beak; glints on the water
    bx, by = cam.project(to_world(R, T, V(27.0, -0.4, 0)))[:2]
    for i, (rx_, ry_) in enumerate(((5, 1.6), (10, 3.0), (16, 4.4))):
        ring = bg.ell(bx, by + 1, rx_, ry_) & ~bg.ell(bx, by + 1, rx_ - 1.2, ry_ - 0.8) & water
        bg.put(ring, wat[3] if i == 0 else wat[2])
    for (gx, gy) in ((20, 82), (52, 90), (90, 86), (118, 94), (36, 98)):
        if water[min(H - 1, int(gy + oy)), int(gx)]: bg.line([(gx, gy), (gx + 4, gy)], wat[2])
    if oy:                                                    # the Mythic: the pool runs on down, calm and a step darker
        deep = bg.y > MH + 10; bg.put(deep & water, wat[1])
        for yy in range(int(MH + 14), int(MH + 98), 9): bg.line([(10 + (yy * 7) % 40, yy), (30 + (yy * 7) % 40, yy)], wat[0])
    if look == 'elem': element_air(bg, f['name'], bg.y < shore, seed=81)
    if look == 'gilded': gold_motes(bg, bg.y < hz + 30, 14, 83)
    fx, fy = cam.project(to_world(R, T, info['head']))[:2]
    return bg.image(), (fx, fy + oy)


CARDS['dome_tortoise'] = (tortoise_paint, TORTOISE_FORMS)


# ================================================================== 24 sandstone_golem: stepping out of the temple door, guard up
from art92_cr3_golems import SANDGOLEM_FORMS


def golem_body(s, f, pose):
    """Ruins that got up: squared sandstone blocks whose courses do not quite line up, pillar legs on slab feet, a torso broader at the
    shoulders, a small block head sunk between them under a heavy brow with a dark slot and two lit eyes, long arms with great square
    fists, a crack down the chest. Every block is its own part (a seam between each), seams at the joints."""
    moss = [(lambda Pm, Nm: Nm[:, 1] > 0.8, 'moss')] if f.get('moss') else None
    for zs, (foot, knee) in ((1, pose['near']), (-1, pose['far'])):
        dl = 0.0 if zs == pose.get('near_side', 1) else -0.12
        s.box((foot[0], 1.4, zs * 4.8 + foot[1]), (4.2, 1.4, 3.0), 'stone', R=rotY(3 * zs), dl=dl)
        box_between(s, (foot[0] - 0.5, 2.6, zs * 4.8 + foot[1]), (knee[0], knee[1], zs * 4.8), 5.0, 5.0, 'stone', dl=dl, up=(0, 0, 1))
        box_between(s, (knee[0], knee[1] + 0.4, zs * 4.8), (0.2, 19.0, zs * 4.4), 5.6, 5.6, 'stone', dl=dl, up=(0, 0, 1))
    s.box((0, 20.5, 0), (3.8, 2.1, 7.4), 'stone', R=rotY(-2), paint=moss)
    s.box((0.2, 25.4, 0), (4.0, 3.0, 7.0), 'stone', R=rotY(3))
    crack = [(lambda Pm, Nm: (Nm[:, 0] > 0.7) & (np.abs(Pm[:, 2] - 1.2 * np.sign(np.sin(Pm[:, 1] * 0.9)) * 0.6 - 0.8) < 0.45), 'seam')]
    s.box((0.6, 32.0, 0), (4.8, 4.3, 9.6), 'stone', R=rotY(-2), paint=crack + (moss or []))
    # the head, sunk between the shoulders: a heavy brow over a dark slot, two lit eyes
    s.box((1.6, 38.4, 0), (2.9, 2.6, 3.1), 'stone')
    s.box((3.2, 40.6, 0), (1.9, 0.9, 3.5), 'stone', paint=moss)
    s.box((4.35, 38.6, 0), (0.25, 0.9, 2.5), 'slot')
    for zs in (1, -1): s.eye((4.7, 38.8, zs * 1.3), [(0, 0, C(*f['eye'])), (1, 0, C(*f['eye'])), (0, 1, shade(C(*f['eye']), 1)), (1, 1, shade(C(*f['eye']), 1))])
    if f.get('horns'):
        for zs in (1, -1): s.cone((1.0, 40.8, zs * 2.2), (-0.6, 45.0, zs * 3.4), 1.0, 0.25, 'horns')
    # arms: shoulder blocks, upper arm, forearm, a great square fist
    for zs, (el, wr) in ((1, pose['near_arm']), (-1, pose['far_arm'])):
        dl = 0.0 if zs == pose.get('near_side', 1) else -0.12
        sh = V(0.0, 34.6, zs * 10.6)
        s.box(sh, (2.8, 2.8, 2.4), 'stone', R=rotX(zs * 6), dl=dl, paint=moss)
        box_between(s, sh + V(0, -1.6, 0), V(*el), 4.6, 4.4, 'stone', dl=dl)
        box_between(s, V(*el), V(*wr), 4.8, 4.6, 'stone', dl=dl)
        d_ = unit(V(*wr) - V(*el)); s.box(V(*wr) + d_ * 2.6, (3.4, 3.4, 3.4), 'stone', R=frame_from(d_), dl=dl)
    return dict()


def temple(bg, LK, hz, x0, x1, top, door):
    """A half-buried temple front: a wall of coursed blocks under a cornice, thick columns, a dark doorway (door = (left, right)),
    sand drifted against it all."""
    st = (LK['stone'][1], LK['stone'][2], shade(LK['stone'][2], 1)); dark = shade(st[2], 1)     # the front in the shade: the lit figure stands out
    face = bg.rect(x0, top, x1, hz + 8); bg.put(face, st[1]); jn = shade(st[1], 1)
    for i, yy in enumerate(range(int(top + 6), int(hz + 8), 11)):
        bg.put(face & (bg.y >= yy) & (bg.y < yy + 1), jn)
        for xx in range(int(x0 + (i % 2) * 10), int(x1), 20): bg.put(face & bg.rect(xx, yy, xx + 1, yy + 11), jn)
    bg.put(bg.rect(door[0], top + 12, door[1], hz + 8), dark)
    bg.put(bg.rect(door[0] + 2, top + 12, door[1] - 2, top + 14), shade(dark, 1))
    for cx in (door[0] - 4, door[1] + 4, x0 + 6):
        bg.put(bg.rect(cx - 4, top + 6, cx + 4, hz + 8), st[0]); bg.put(bg.rect(cx + 1, top + 6, cx + 4, hz + 8), st[1])
        for yy in range(int(top + 12), int(hz + 8), 9): bg.put(bg.rect(cx - 4, yy, cx + 4, yy + 1), st[2])
        bg.put(bg.rect(cx - 5, top + 4, cx + 5, top + 7), st[0])
    bg.put(bg.rect(x0 - 3, top, x1 + 3, top + 5), st[0]); bg.put(bg.rect(x0 - 3, top + 4, x1 + 3, top + 5), st[2])
    # a broken corner of the cornice, its block fallen into the sand
    bg.put(bg.rect(x1 - 10, top - 1, x1 + 4, top + 5), LK['sky'][-2][1] if False else st[1])


def golem_paint(fi, f, W, H, oy, look):
    LK = DLOOK[dlook(look, 'gold')]
    mats = form_mats(f, dict(stone=('stone', 4), seam=('seam', 1), moss=('moss', 2), horns=('horns', 2)))
    mats['slot'] = ('ink', 1, 1)
    s = Sculpt(); g = s.group()
    golem_body(s, f, dict(near=((3.0, 0.4), (4.0, 10.5)), far=((-3.5, -0.6), (-2.0, 10.0)), near_side=-1,
                          far_arm=((5.0, 22.0, 12.4), (9.0, 6.4, 12.0)), near_arm=((7.0, 30.5, -13.0), (8.6, 41.5, -9.6))))
    # the lintel stone sliding off its shoulder, still resting on it
    box_between(s, (-9.0, 37.0, -13.5), (5.5, 40.4, -9.5), 3.2, 4.2, 'lintel', up=(1, 0, 0))
    R = rot(heading(112), 4); T = V(0, 0, 0); s.xform(R, T, g)
    cam = fit_cam(s, (0, 22, 0), (28, 4, 140, 99), pitch=-8, dist=150, anchor=(0.6, 0.9))
    hz = int(cam.horizon()) if cam.horizon() else 76
    L = (-0.80, 0.45, 0.40) if dlook(look, 'gold') == 'gold' else LK['L']
    mats['lintel'] = (f['stone'] if look != 'pale' else 'sandstone', 2 if f['stone'] in ('sandstone', 'gold', 'cloth_pink', 'skin_goblin') else 1, 3)
    if f['name'] in ('Dusk',): mats['lintel'] = ('stone_warm', 2, 3)
    rim = LK['rim'] if look != 'elem' else ELEMENT_AIR[f['name']]['rim']
    img, inf = creature(s, cam, mats, L=L, amb=0.26, rim=rim, rim_dir=(0.9, 0.3, -0.3), rim_thr=0.5, min_patch=4, eps=0.15)
    bg = Bg(W, H, oy)
    sky(bg, [(hz + d, c) for d, c in LK['sky']], 0.6, 100)
    dune(bg, [(-10, hz - 4), (40, hz - 10), (90, hz - 5), (144, hz - 9)], 6, LK['far'][0], LK['far'][1], 1)
    gx = cam.project(to_world(R, T, V(0, 20, 0)))[0]
    temple(bg, LK, hz, -6, gx + 30, hz - 66, (gx - 20, gx + 14))
    # sunken columns half in the sand on the right, sand drifts against everything
    for (cx, h_) in ((118, 26), (130, 18)):
        bg.put(bg.rect(cx - 3, hz - h_, cx + 3, hz + 4), LK['stone'][0]); bg.put(bg.rect(cx + 1, hz - h_, cx + 3, hz + 4), LK['stone'][1])
        bg.put(bg.rect(cx - 4, hz - h_ - 2, cx + 4, hz - h_), LK['stone'][2])
    m, ys = land(bg, [(-10, hz + 2), (20, hz - 6), (50, hz + 2), (144, hz + 3)], LK['near'][0])
    ripples(bg, m, LK['near'][1], -10, hz + 6, 144, 220, gap=6, amp=0.8, len_=15, seed=37)
    sh, ct = ground_shadow(s, cam, L, 0.0)
    bg.darken_m(sh, 1); bg.darken_m(ct, 1)
    bg.paste(img, 0, 0)
    # sand trickling from the lintel's lower end
    lx, ly = cam.project(to_world(R, T, V(-9.0, 36.0, -13.5)))[:2]
    stream(bg, lx, ly + 2, hz + 2, [LK['haze'], LK['near'][0]], 0.4, 91, 1)
    if look == 'elem': element_air(bg, f['name'], bg.y < hz + 10, seed=93)
    if look == 'gilded': gold_motes(bg, bg.y < hz, 14, 95)
    fx, fy = cam.project(to_world(R, T, V(4.6, 38.8, 0)))[:2]
    return bg.image(), (fx, fy + oy)


CARDS['sandstone_golem'] = (golem_paint, SANDGOLEM_FORMS)
