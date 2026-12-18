# 0.92.0 (cards3): the Bone Barrens' card pictures (CARD_ART_BRIEFS.md F 89-96).
import math
import numpy as np
from art92_cards3_bodies import *
from art92_cards3_scene import *
from art92_cards3_dunes import arc_len_pts, worm, ground_mat, contact

CARDS = {}

BLOOK = {
    'day': dict(sky=[(-200, C('water', 5)), (-46, C('water', 6)), (-28, C('water', 7)), (-12, C('cloth_orange', 4)), (-5, C('light_warm', 2))],
                mesa=(C('barrens', 5), C('barrens', 3), C('barrens', 2)), far=C('barrens', 4), ground=(C('barrens', 5), C('barrens', 4), C('barrens', 3)),
                bone=(C('salt', 3), C('salt', 2)), cloud=(C('snow', 7), C('snow', 5), C('cloth_orange', 4)), L=(-0.55, 0.75, 0.40), amb=0.34, rim='own'),
    'dusk': dict(sky=[(-200, C('cloth_navy', 2)), (-48, C('cloth_purple', 2)), (-32, C('berry', 2)), (-18, C('leaf_red', 3)), (-8, C('fire', 4))],
                 mesa=(C('barrens', 2), C('barrens', 1), C('ink', 3)), far=C('cloth_purple', 1), ground=(C('barrens', 3), C('barrens', 2), C('barrens', 1)),
                 bone=(C('stone_warm', 3), C('stone_warm', 2)), cloud=(C('fire', 4), C('leaf_red', 3), C('cloth_purple', 2)), L=(0.75, 0.40, -0.50), amb=0.34, rim=C('fire', 4)),
    'violet': dict(sky=[(-200, C('cloth_navy', 1)), (-48, C('cloth_navy', 2)), (-30, C('adamant', 2)), (-16, C('adamant', 3)), (-6, C('cloth_pink', 3))],
                   mesa=(C('ground_crystal', 2), C('ground_crystal', 1), C('obsidian', 2)), far=C('adamant', 1), ground=(C('barrens', 3), C('barrens', 2), C('ground_crystal', 1)),
                   bone=(C('stone_warm', 3), C('stone_warm', 2)), cloud=(C('cloth_pink', 3), C('adamant', 3), C('cloth_navy', 2)), L=(-0.4, 0.6, 0.6), amb=0.30, rim=C('petal_violet', 3)),
    'dawn': dict(sky=[(-200, C('water', 6)), (-42, C('petal_blue', 3)), (-26, C('cloth_pink', 4)), (-12, C('light_warm', 2)), (-5, C('fire', 5))],
                 mesa=(C('barrens', 5), C('barrens', 4), C('barrens', 3)), far=C('cloth_pink', 2), ground=(C('barrens', 5), C('barrens', 4), C('barrens', 3)),
                 bone=(C('salt', 3), C('salt', 2)), cloud=(C('light_warm', 2), C('cloth_pink', 4), C('cloth_pink', 2)), L=(-0.80, 0.45, 0.40), amb=0.36, rim=C('light_warm', 2)),
    'dust': dict(sky=[(-200, C('barrens', 4)), (-46, C('barrens', 5)), (-26, C('barrens', 6)), (-10, C('clay', 4))],
                 mesa=(C('barrens', 4), C('barrens', 3), C('barrens', 2)), far=C('barrens', 5), ground=(C('barrens', 4), C('barrens', 3), C('barrens', 2)),
                 bone=(C('stone_warm', 4), C('stone_warm', 3)), cloud=(C('barrens', 6), C('barrens', 5), C('barrens', 4)), L=(0.6, 0.6, -0.5), amb=0.36, rim=C('cloth_orange', 4)),
    'soft': dict(sky=[(-200, C('ice', 3)), (-40, C('ice', 4)), (-22, C('cloth_pink', 4)), (-8, C('salt', 4))],
                 mesa=(C('barrens', 6), C('barrens', 5), C('barrens', 4)), far=C('cloth_pink', 3), ground=(C('barrens', 6), C('barrens', 5), C('barrens', 4)),
                 bone=(C('salt', 4), C('salt', 3)), cloud=(C('salt', 4), C('snow', 6), C('cloth_pink', 4)), L=(-0.4, 0.8, 0.5), amb=0.48, rim='own'),
    'gold': dict(sky=[(-200, C('cloth_orange', 4)), (-46, C('light_warm', 1)), (-30, C('light_warm', 2)), (-14, C('fire', 5)), (-6, C('fire', 4))],
                 mesa=(C('barrens', 6), C('barrens', 5), C('barrens', 4)), far=C('cloth_orange', 3), ground=(C('barrens', 6), C('barrens', 5), C('barrens', 4)),
                 bone=(C('salt', 4), C('salt', 3)), cloud=(C('fire', 5), C('cloth_orange', 4), C('leaf_autumn', 3)), L=(-0.80, 0.42, 0.42), amb=0.36, rim=C('fire', 5)),
}


def blook(look, base):
    return {'base': base, 'elem': base, 'pale': 'soft', 'dusk': 'violet' if base != 'violet' else 'dusk', 'gilded': 'gold'}[look]


def rim_of(LK, look, f):
    return ELEMENT_AIR[f['name']]['rim'] if look == 'elem' else LK['rim']


def mesa(bg, x0, x1, top, base, cols, step=6):
    """A red mesa: a flat top, steep sides lit on the left and shaded on the right, strata lines across."""
    m = bg.poly([(x0, base), (x0 + 3, top + 4), (x0 + 6, top), (x1 - 6, top), (x1 - 3, top + 4), (x1, base)])
    bg.put(m, cols[0]); bg.put(m & (bg.x > (x0 + x1) / 2 + 4), cols[1])
    for yy in range(int(top + 5), int(base), step): bg.put(m & (bg.y >= yy) & (bg.y < yy + 1), cols[2])
    bg.put(m & (bg.y < top + 1.5), shade(cols[0], -1))
    return m


def barrens_land(bg, LK, hz, mesas=((4, 40, 22), (88, 128, 16)), seed=1):
    sky(bg, [(hz + d, c) for d, c in LK['sky']], 0.8, 110)
    land(bg, [(-10, hz - 3), (40, hz - 6), (90, hz - 2), (144, hz - 5)], LK['far'])
    for (x0, x1, h) in mesas: mesa(bg, x0, x1, hz - h, hz + 2, LK['mesa'])
    m, ys = land(bg, [(-10, hz + 1), (144, hz + 2)], LK['ground'][0])
    cracks(bg, m & (bg.y > hz + 3), LK['ground'][1], hz + 4, 210, seed=seed, cell0=11, cell1=40, keep=0.55)
    return m


def boulder(s, at, size, mat='rock', seed=1):
    """A boulder of a few hewn faces (rotated blocks), its top flat enough to stand on (at the given height)."""
    rng = np.random.RandomState(seed); x, top, z = at; w, h, d = size; p = s.part()
    s.box((x, top - h / 2, z), (w / 2, h / 2, d / 2), mat, part=p, R=rotY(rng.uniform(-12, 12)))
    s.box((x - w * 0.3, top - h * 0.62, z + d * 0.18), (w * 0.32, h * 0.42, d * 0.36), mat, part=s.part(), R=rotY(rng.uniform(20, 40)) @ rotZ(rng.uniform(-10, 10)))
    s.box((x + w * 0.34, top - h * 0.7, z - d * 0.1), (w * 0.28, h * 0.36, d * 0.4), mat, part=s.part(), R=rotY(rng.uniform(-40, -20)) @ rotX(rng.uniform(-8, 8)))
    return p


def titan_skull(bg, x, y, w, col, col2):
    """The Titan: a giant skull far off on the horizon, one eye socket dark."""
    bg.put(bg.ell(x, y - w * 0.32, w * 0.5, w * 0.34) & (bg.y < y), col)
    bg.put(bg.rect(x - w * 0.36, y - w * 0.12, x + w * 0.36, y), col)
    bg.put(bg.ell(x - w * 0.18, y - w * 0.28, w * 0.1, w * 0.08), col2); bg.put(bg.ell(x + w * 0.18, y - w * 0.28, w * 0.1, w * 0.08), col2)
    for i in range(4): bg.put(bg.rect(x - w * 0.3 + i * w * 0.16, y - w * 0.08, x - w * 0.24 + i * w * 0.16, y), col2)


def ossuary_gate(bg, x, base, w, h, col, col2):
    """The Ossuary Gate: two pillars of stacked bones under a lintel of skulls, dark against the sky."""
    for px in (x - w / 2, x + w / 2 - w * 0.18):
        bg.put(bg.rect(px, base - h, px + w * 0.18, base), col)
        for yy in range(int(base - h + 3), int(base), 5): bg.put(bg.ell(px + w * 0.09, yy, w * 0.11, 1.6), col)
    bg.put(bg.rect(x - w / 2 - 2, base - h - 5, x + w / 2 + 2, base - h + 1), col)
    for i in range(5): bg.put(bg.ell(x - w / 2 + i * w / 4, base - h - 6, 2.4, 2.4), col)
    bg.put(bg.rect(x - w / 2 + w * 0.18, base - h + 1, x + w / 2 - w * 0.18, base), col2)


def bones_scatter(bg, pts, col, col2):
    for (x, y, ln, a) in pts:
        dx, dy = math.cos(a) * ln, math.sin(a) * ln * 0.4
        bg.line([(x, y), (x + dx, y + dy)], col, 1)
        bg.px(x - 1, y, col); bg.px(x + dx + 1, y + dy, col); bg.px(x, y + 1, col2)


def calm_foot(bg, col, col2, from_y=112):
    """The Mythic's lower ground under the text plates: calm, a step darker toward the bottom, a few long marks."""
    if bg.oy == 0: return
    m = bg.y >= from_y; bg.put(m, col); bg.put(bg.y >= from_y + 46, col2)
    for i, yy in enumerate(range(int(from_y + 8), 200, 13)): bg.line([(8 + (i * 37) % 70, yy), (34 + (i * 37) % 70, yy)], col2 if yy < from_y + 46 else shade(col2, 1))


# ================================================================== 89 bone_beetle: dragging a clean bone across the clay
from art92_cr3_bugs import BEETLE_FORMS


def beetle_paint(fi, f, W, H, oy, look):
    LK = BLOOK[blook(look, 'day')]
    mats = form_mats(f, dict(shell=('shell', 3), plate=('plate', 3), jaw=('jaw', 2), band=('band', 2), leg=('leg', 2), spikes=('spikes', 2), horns=('horns', 2)))
    mats['bone'] = ('bark_pale', 2, 3) if look != 'pale' else ('stone_warm', 3, 2)
    s = Sculpt(); g = s.group()
    s.ell((-4.5, 5.0, 0), (8.0, 4.2, 5.6), 'shell', paint=[(lambda Pm, Nm: np.abs(Pm[:, 0] + 3.5) < 1.6, 'band'),
                                                          (lambda Pm, Nm: (np.abs(Pm[:, 2]) < 0.35) & (Pm[:, 1] > 7.0), 'leg')])
    s.ell((4.2, 6.0, 0), (4.6, 3.4, 6.2), 'plate')
    s.ell((8.6, 4.4, 0), (2.9, 2.4, 3.2), 'shell')                       # 0.92.0: a bigger head, so the jaws read
    if f.get('spikes'):
        for x0 in (-8, -4.5, -1): s.cone((x0, 8.6, 0), (x0 - 0.8, 12.0, 0), 1.2, 0.2, 'spikes')
    if f.get('horns'):
        for zs in (1, -1): s.cone((5.6, 8.8, zs * 2.0), (5.0, 11.6, zs * 3.2), 0.8, 0.2, 'horns')
    for zs in (1, -1):
        s.tube([(10.2, 3.6, zs * 1.6), (13.0, 3.2, zs * 1.8), (14.4, 2.6, zs * 0.6)], [0.9, 0.7, 0.4], 'jaw', s.part())       # curved jaws, clamped on the bone
        s.tube([(9.6, 5.8, zs * 1.6), (11.4, 8.2, zs * 2.8)], [0.4, 0.35], 'shell', s.part()); s.ball((11.6, 8.6, zs * 3.0), 0.9, 'shell')
        s.eye((9.8, 5.0, zs * 2.2), [(0, 0, C(*f['eye']))])
        for i, (rx, fx, fz) in enumerate(((5.6, 9.5, 7.5), (3.8, 2.5, 9.0), (2.2, -6.0, 8.0))):      # six legs from the thorax, braced
            root = V(rx, 4.0, zs * 4.6); foot = V(fx * 0.8 + rx * 0.2, 0.0, zs * (fz - 1.2)); knee = root + (foot - root) * 0.5 + V(0, 1.8, 0)
            lp = s.part(); s.tube([root, knee, foot + V(0, 0.6, 0)], [1.25, 1.0, 0.7], 'leg', lp, dl=-0.1 if zs < 0 else 0.0)
            s.tube([foot + V(0, 0.6, 0), foot + unit(V(foot[0] - root[0], 0, foot[2] - root[2])) * 1.6], [0.6, 0.35], 'leg', lp)   # the foot and claw
    # the bone it drags, twice its length, the end in its jaws
    bone(s, V(14.4, 2.2, 0), V(-20, 1.4, 9), 1.15, 'bone')
    R = rot(heading(52)); T = V(0, 0, 0); s.xform(R, T, g)
    for d in s.P:
        if d['mat'] != 'bone': d['tag'] = 'bug'
    cam = fit_cam(s, (0, 4, 0), (30, 26, 122, 94), pitch=9, dist=100, anchor=(0.6, 0.8), only=("bug",))
    hz = int(cam.horizon()) if cam.horizon() else 40
    img, inf = creature(s, cam, mats, L=LK['L'], amb=LK['amb'], rim=rim_of(LK, look, f), rim_dir=(0.6, 0.7, -0.3), rim_thr=0.45, min_patch=4, eps=0.8,
                        spec=('shell', 'plate'), spec_thr=0.95, bounce=((0, -1, 0.3), 0.22))
    bg = Bg(W, H, oy)
    m = barrens_land(bg, LK, hz, mesas=((92, 132, 12),))
    titan_skull(bg, 30, hz - 1, 16, shade(LK['far'], 1), shade(LK['far'], 3))
    bones_scatter(bg, [(10, hz + 14, 8, 0.3), (110, hz + 22, 10, -0.2), (24, hz + 50, 12, 0.5), (118, hz + 60, 9, 2.6)], LK['bone'][0], LK['bone'][1])
    sh, ct = ground_shadow(s, cam, LK['L'], 0.0)
    bg.darken_m(sh, 1); bg.darken_m(ct, 1)
    bg.paste(img, 0, 0)
    calm_foot(bg, LK['ground'][1], LK['ground'][2])
    if look == 'elem': element_air(bg, f['name'], bg.y < 100, seed=141)
    if look == 'gilded': gold_motes(bg, bg.y < hz + 20, 14, 143)
    fx, fy = cam.project(to_world(R, T, V(9.0, 5.0, 0)))[:2]
    return bg.image(), (fx, fy + oy)


CARDS['bone_beetle'] = (beetle_paint, BEETLE_FORMS)


# ================================================================== 90 carrion_bird: wings spread like an emblem on a dead tree
from art92_cr3_birds import VULTURE_FORMS


def vulture_wing(s, zs, mat='wing'):
    """A spread wing seen from the front: its flat face toward us (thin along x), the chord running up and down (y), the span
    out to the side (z); six finger primaries at the tip, fanned evenly. Built for the right side, mirrored for the left."""
    g = s.group(); wp = s.part()
    s.ell((0, 0.5, 5.5), (1.4, 6.0, 6.0), mat, part=wp)
    s.ell((0, 0.0, 12.5), (1.2, 5.4, 5.2), mat, part=wp)
    for i in range(6):
        a = math.radians(-38 + i * 15)
        tip = V(0, math.sin(a) * 6.0 - 1.0, 17.0 + math.cos(a) * 7.0)
        s.tube([V(0, math.sin(a) * 3.0, 15.0), tip], [1.5, 0.6], mat, wp)
    s.ell((0, -5.0, 9.0), (1.2, 2.6, 8.5), mat, part=wp)                    # the trailing secondaries along the bottom edge
    if zs < 0: s.xform(np.diag([1.0, 1.0, -1.0]), (0, 0, 0), g)
    return g


def vulture_paint(fi, f, W, H, oy, look):
    LK = BLOOK[blook(look, 'day')]
    mats = form_mats(f, dict(body=('body', 3), belly=('belly', 2), legs=('legs', 2), wing=('wing', 3), neck=('neck', 2), beak=('beak', 2),
                             ruff=('ruff', 2), tail=('tail', 2), spikes=('spikes', 2), horns=('horns', 2)))
    mats['beak_tip'] = (f.get('beak_tip', 'hair_black'), 1, 1); mats['wood'] = ('bark_pale', 1, 3) if look != 'dusk' else ('bark_dark', 1, 3)
    s = Sculpt(); g = s.group()
    s.ell((0, 22, 0), (5.6, 8.4, 6.0), 'body', R=rotZ(-8), paint=[(lambda Pm, Nm: Nm[:, 0] > 0.6, 'belly')])
    for zs in (1, -1):
        gw = vulture_wing(s, zs); s.xform(rotX(-zs * 12), (-0.6, 26.0, zs * 3.4), gw)
    s.ell((-4.5, 15.0, 0), (3.6, 1.2, 4.0), 'tail', R=rotZ(-50))
    rp = s.part()                                                         # the pale ruff at the base of the neck
    for (x, y, z) in ((2.0, 29.0, 0), (1.0, 28.4, 3.0), (1.0, 28.4, -3.0), (3.0, 27.6, 1.6), (3.0, 27.6, -1.6)): s.ball((x, y, z), 2.4, 'ruff', part=rp)
    s.tube([(2.4, 29.5, 0), (4.6, 32.0, 0), (3.6, 34.5, 0), (5.0, 36.2, 0)], [1.6, 1.3, 1.2, 1.2], 'neck', s.part())     # the bare S neck
    hg = s.group(); hp = s.part()
    s.ell((0, 0, 0), (2.4, 2.0, 2.2), 'neck', part=hp)
    s.ell((0.6, 1.2, 0), (2.0, 0.8, 2.3), 'neck', part=hp)                                                                 # the brow
    s.tube([(2.0, 0.2, 0), (3.6, 0.2, 0), (4.4, -1.2, 0)], [1.1, 0.9, 0.5], 'beak', s.part(), paint=[(lambda Pm, Nm: Pm[:, 0] > 3.7, 'beak_tip')])
    for zs in (1, -1): s.eye((1.2, 0.6, zs * 1.9), [(0, 0, C(*f['eye']))])
    if f.get('horns'):
        for zs in (1, -1): s.cone((-0.6, 1.6, zs * 1.2), (-2.0, 3.8, zs * 1.8), 0.6, 0.2, 'horns')
    s.xform(rotY(-55), (5.4, 37.0, 0), hg)
    for zs in (1, -1):                                                    # thick scaly legs gripping the branch
        lp = s.part(); s.tube([(0.5, 16.0, zs * 2.6), (1.4, 13.2, zs * 2.8)], [1.5, 1.2], 'legs', lp)
        for dx in (1.8, 0.8, -1.6): s.tube([(1.4, 13.2, zs * 2.8), (1.4 + dx, 11.4, zs * 2.8 + dx * 0.3)], [0.7, 0.45], 'legs', lp)
    # the dead tree: a stub of trunk and the branch it grips
    s.tube([(-14, 11.0, 0), (0, 11.2, 0), (14, 12.6, 1)], [1.8, 1.6, 1.1], 'wood', s.part())
    s.tube([(-10, -30, -2), (-11, -6, -1), (-12, 11, 0)], [3.2, 2.8, 2.0], 'wood', s.part())
    s.tube([(-12, 10, 0), (-18, 18, 1), (-20, 26, 1)], [1.6, 1.1, 0.5], 'wood', s.part())
    R = rot(heading(98)); T = V(0, 0, 0); s.xform(R, T, g)
    for d in s.P:
        if d['c'][1] > 8: d['tag'] = 'bird'
    cam = fit_cam(s, (0, 24, 0), (-6, 4, 140, 84), pitch=-6, dist=150, anchor=(0.5, 0.3), only=('bird',))
    hz = int(cam.horizon()) if cam.horizon() else 86
    backlit = look in ('base', 'elem')
    L = (0.5, 0.6, -0.6) if backlit else LK['L']
    img, inf = creature(s, cam, mats, L=L, amb=0.36, rim=rim_of(LK, look, f) if not backlit or look == 'elem' else C('light_warm', 2), rim_dir=(0.6, 0.7, -0.4),
                        rim_thr=0.1, min_patch=4, eps=0.8, bounce=((0, -1, 0.5), 0.16))
    bg = Bg(W, H, oy)
    sky(bg, [(hz + d, c) for d, c in LK['sky']], 0.8, 110)
    if backlit: glow_disc(bg, 118, 8, [(14, 12, C('light_warm', 2)), (8, 8, C('fire', 5)), (5, 5, C('salt', 4))])
    # the vast canyon far below: layered mesas fading into haze, the mesa edge the tree stands on in front
    for i, (y0, col) in enumerate(((hz + 2, LK['far']), (hz + 8, LK['mesa'][0]), (hz + 14, LK['mesa'][1]))):
        land(bg, [(-10, y0 + (i * 7) % 5), (30 + i * 13, y0 - 4), (70, y0 + 2), (110 - i * 9, y0 - 3), (144, y0 + 1)], col)
    edge = bg.poly([(-10, hz + 20), (70, hz + 16), (90, 200), (-10, 200)]); bg.put(edge, LK['ground'][1]); bg.put(edge & (bg.y < hz + 18), LK['ground'][0])
    bg.paste(img, 0, 0)
    calm_foot(bg, LK['ground'][1], LK['ground'][2])
    if look == 'elem': element_air(bg, f['name'], bg.all(), seed=145)
    if look == 'gilded': gold_motes(bg, bg.y < hz, 14, 147)
    fx, fy = cam.project(to_world(R, T, V(5.4, 37.0, 0)))[:2]
    return bg.image(), (fx, fy + oy)


CARDS['carrion_bird'] = (vulture_paint, VULTURE_FORMS)


# ================================================================== 91 laughing_hyena: the pack's cackle on a rock at dusk
from art92_cr3_canids import HYENA_FORMS
HYENA_Q = dict(len=24, depth=12.5, back=27, slope=4.5, chest=(7.8, 7.6), haunch=5.6, width=6.0, fore=(6.0, 14.0, 5.0), hind=(8.5, 8.5, 6.0),
               fore_r=(3.4, 2.4, 1.6, 1.4), hind_r=(4.6, 2.8, 1.6, 1.4), neck=(5.5, 4.5), neck_r=(5.6, 5.0, 4.4), head_off=(2.6, 0.4),
               skull=(5.6, 5.0, 4.8), muzzle=(5.8, 2.8), ear=(2.4, 3.4), ear_round=True, tail_len=10, tail_r=(1.0, 1.1, 2.6), tail_tip=3.4,
               gape=3.4, mane=2.4, dark_muzzle=True, spots=[(-6, 22, 1, 2.0), (-1, 23, 1, 2.2), (4, 21.5, 1, 2.0), (-9, 18, 1, 1.8), (0, 18.5, 1, 1.9), (6, 18, 1, 1.8),
                                                             (-6, 22, -1, 2.0), (-1, 23, -1, 2.2), (4, 21.5, -1, 2.0)], sock_h=6)


def hyena_paint(fi, f, W, H, oy, look):
    LK = BLOOK[blook(look, 'dusk')]
    mats = form_mats(f, dict(body=('body', 3), belly=('belly', 2), dark=('dark', 2), tip=('tip', 2), socks=('socks', 2), mane=('mane', 2), muzzle=('muzzle', 2),
                             spots=('spots', 2, 'stripes'), horns=('horns', 2)))
    mats['nose'] = ('ink', 1, 1); mats['mouth'] = ('petal_red', 1, 2); mats['rock'] = (LK['mesa'][0] and step_of(LK['mesa'][1])[0], None, 3)
    s = Sculpt(); parts = {}
    for key, at, hd, hp, hy, mo, sc_ in (('lead', V(0, 0, 0), 30, 42, 10, 1.0, 1.0), ('m1', V(-34, 0, -40), 60, 30, -10, 0.8, 1.0), ('m2', V(14, 0, -66), 140, 18, 12, 0.7, 1.0)):
        g = s.group()
        info = canid(s, HYENA_Q, dict(feet={'nf': (1.5, 0, 0.3), 'ff': (-1.0, 0, -0.3), 'nh': (1.5, 0, 0), 'fh': (-0.5, 0, 0)}, head_yaw=hy, head_pitch=hp,
                                      mouth=mo, near=1 if hd < 90 else -1, tail=-70, spikes=False, horns=bool(f.get('horns')),
                                      eye=eye_stamp(C(*f['eye']), None, 1 if key != 'lead' else 2, 1)))
        R = rot(heading(hd)); s.xform(R, at + V(0, 0, 0), g); parts[key] = (R, at, info)
    # the rock they stand on
    boulder(s, (-8, 0.0, -26), (80, 14, 70), 'rock', 3)
    for d in s.P:
        if d['mat'] != 'rock': d['tag'] = 'pack'
    cam = fit_cam(s, (0, 14, 0), (4, 8, 130, 86), pitch=6, dist=170, anchor=(0.5, 0.8), only=('pack',))
    hz = int(cam.horizon()) if cam.horizon() else 50
    img, inf = creature(s, cam, mats, L=LK['L'], amb=0.36, rim=rim_of(LK, look, f), rim_dir=(0.9, 0.3, -0.3), rim_thr=0.1, min_patch=4, eps=1.4)
    bg = Bg(W, H, oy)
    m = barrens_land(bg, LK, hz, mesas=((96, 134, 14),))
    ossuary_gate(bg, 24, hz + 1, 26, 24, LK['mesa'][2], shade(LK['mesa'][2], 1))
    bg.paste(img, 0, 0)
    calm_foot(bg, LK['ground'][1], LK['ground'][2])
    if look == 'elem': element_air(bg, f['name'], bg.all(), seed=151)
    if look == 'gilded': gold_motes(bg, bg.y < hz, 14, 153)
    R, T, li = parts['lead']; fx, fy = cam.project(to_world(R, T, li['head']))[:2]
    return bg.image(), (fx, fy + oy)


CARDS['laughing_hyena'] = (hyena_paint, HYENA_FORMS)


# ================================================================== 92 clay_lizard: basking on a hot rock, dewlap flared
from art92_cr3_reptiles import CLAY_FORMS


def clay_paint(fi, f, W, H, oy, look):
    LK = BLOOK[blook(look, 'dawn')]
    mats = form_mats(f, dict(body=('body', 3), belly=('belly', 2), dark=('dark', 2), dewlap=('dewlap', 3), spikes=('spikes', 2), horns=('horns', 2)))
    mats['rock'] = (step_of(LK['mesa'][0])[0], None, 3)
    s = Sculpt(); g = s.group()
    ctrl = [(-30, 2.2, -8), (-24, 2.4, -2), (-18, 3.0, 2), (-11, 4.6, 0), (-4, 6.6, 0), (3, 8.4, 0)]
    def R_(t): return 0.6 + 3.8 * min(1.0, t / 0.6)
    def paint_at(t, q, d):
        P_ = [(lambda Pm, Nm: Nm[:, 1] < -0.4, 'belly')]
        if int(t * 12) % 2 == 0 and t > 0.25: P_.append((lambda Pm, Nm: Nm[:, 1] > 0.2, 'dark'))
        return P_
    worm(s, ctrl, R_, 'body', paint_at)
    hp = s.part()                                                             # the blunt wedge head with its heavy jaw
    s.ell((7.4, 10.0, 0), (4.6, 2.8, 3.4), 'body', part=hp, R=rotZ(14), paint=[(lambda Pm, Nm: Nm[:, 1] < -0.4, 'belly')])
    s.ell((7.0, 8.6, 0), (3.6, 1.8, 3.0), 'belly', part=hp, R=rotZ(14))
    s.ell((4.8, 5.4, 0), (3.6, 3.8, 0.9), 'dewlap', R=rotZ(10))              # the dewlap: a fan of skin under the throat, flared
    for zs in (1, -1): s.eye((8.6, 11.6, zs * 2.8), [(0, 0, C(*f['eye'])), (1, 0, C(*f['eye'])), (0, -1, shade(PAL.col(f['body'], 1), 0)), (1, -1, shade(PAL.col(f['body'], 1), 0))])
    for i, x in enumerate((-16, -12, -8, -4, 0, 4)):                         # one row of short spines along the neck and back
        q = arc_len_pts([V(*c) for c in ctrl], 30)[min(29, int((x + 30) / 33 * 29))][0]
        s.cone(q + V(0, R_(0.8) * 0.8, 0), q + V(-0.8, R_(0.8) * 0.8 + 2.2, 0), 0.9, 0.15, 'spikes')
    if f.get('horns'):
        for zs in (1, -1): s.cone((5.6, 12.2, zs * 1.6), (4.2, 14.6, zs * 2.2), 0.7, 0.2, 'horns')
    for zs in (1, -1):                                                        # front legs straightened, hind legs splayed; long spread toes
        dl = -0.12 if zs < 0 else 0.0
        fp = s.part(); sh = V(0.5, 7.0, zs * 3.2); ft = V(2.5, 0.2, zs * 6.5)
        s.tube([sh, V(1.5, 4.0, zs * 5.0), ft], [1.6, 1.3, 1.1], 'body', fp, dl=dl)
        for a in (-0.5, 0, 0.5): s.tube([ft, ft + V(2.2 * math.cos(a), -0.2, zs * 2.2 * math.sin(a) + zs * 0.6)], [0.55, 0.3], 'body', fp, dl=dl)
        hp_ = s.part(); hip = V(-15.0, 3.0, zs * 3.2); ft2 = V(-14.0, 0.2, zs * 8.5)
        s.tube([hip, V(-12.5, 4.2, zs * 6.5), ft2], [1.8, 1.4, 1.1], 'body', hp_, dl=dl)
        for a in (-0.6, 0, 0.6): s.tube([ft2, ft2 + V(2.4 * math.cos(a), -0.2, zs * 2.4 * math.sin(a) + zs * 0.4)], [0.55, 0.3], 'body', hp_, dl=dl)
    R = rot(heading(140)); T = V(0, 7.0, 0); s.xform(R, T, g)
    for d in s.P: d['tag'] = 'liz'
    boulder(s, (-2, 7.0, 0), (46, 16, 24), 'rock', 5)                             # the hot red rock it basks on
    cam = fit_cam(s, (0, 10, 0), (14, 14, 126, 76), pitch=8, dist=120, anchor=(0.6, 0.7), only=('liz',))
    hz = int(cam.horizon()) if cam.horizon() else 50
    img, inf = creature(s, cam, mats, L=LK['L'], amb=LK['amb'], rim=rim_of(LK, look, f), rim_dir=(0.8, 0.5, -0.3), rim_thr=0.35, min_patch=4, eps=1.0,
                        spec=('body',), spec_thr=0.96)
    bg = Bg(W, H, oy)
    m = barrens_land(bg, LK, hz, mesas=((2, 34, 20), (74, 108, 12)))
    for (x, y) in ((116, hz + 8), (20, hz + 12)):                             # chili bushes: dark leaves and red pods
        bg.put(bg.ell(x, y, 7, 4) & (bg.y < y + 1), C('leaf_dark', 2)); bg.put(bg.ell(x - 1, y - 1, 5, 2.6) & (bg.y < y), C('leaf_dark', 3))
        for dx in (-3, 1, 4): bg.px(x + dx, y - 1 + (dx % 2), C('petal_red', 2)); bg.px(x + dx, y + (dx % 2), C('petal_red', 1))
    bg.paste(img, 0, 0)
    calm_foot(bg, LK['ground'][1], LK['ground'][2])
    if look == 'elem': element_air(bg, f['name'], bg.all(), seed=155)
    if look == 'gilded': gold_motes(bg, bg.y < hz, 14, 157)
    fx, fy = cam.project(to_world(R, T, V(8.6, 11.6, 0)))[:2]
    return bg.image(), (fx, fy + oy)


CARDS['clay_lizard'] = (clay_paint, CLAY_FORMS)


# ================================================================== 93 rib_stalker: creeping over the bone heap, staring at us
from art92_cr3_bones import STALKER_FORMS, COLOSSUS_FORMS


def stalker_paint(fi, f, W, H, oy, look):
    LK = BLOOK[blook(look, 'violet')]
    mats = form_mats(f, dict(hide=('hide', 3), belly=('belly', 2), stripe=('stripe', 2), bone=('bone', 3), strap=('strap', 2), spikes=('spikes', 2)))
    mats['heap'] = ('stone_warm', 2, 3) if look not in ('pale',) else ('salt', 2, 2); mats['tooth'] = ('salt', 3, 1)
    s = Sculpt(); g = s.group()
    st = [(lambda Pm, Nm: np.any([np.abs(Pm[:, 0] - x) < 0.8 for x in (-10, -6.5, -3)], axis=0) & (Nm[:, 1] > 0.1), 'stripe'), (lambda Pm, Nm: Nm[:, 1] < -0.5, 'belly')]
    s.ell((0, 14.0, 0), (8.0, 4.6, 4.4), 'hide', paint=st)
    s.tube([(-6, 14.5, 0), (-16, 15.0, 0), (-28, 15.6, 0)], [3.2, 1.8, 0.5], 'hide', s.part(), paint=st)         # the long stiff tail
    s.tube([(6, 15.0, 0), (9.0, 15.4, 0), (11.6, 14.0, 0)], [3.0, 2.6, 2.4], 'hide', s.part())                      # the neck, curved down
    hg = s.group(); hp = s.part()
    s.ell((2.6, -0.4, 0), (4.4, 1.9, 2.2), 'hide', part=hp, paint=[(lambda Pm, Nm: Pm[:, 1] < -1.2, 'belly')])
    for i in range(4):
        for zs in (1, -1): s.eye((3.6 + i * 1.1, -1.6, zs * 1.7), [(0, 0, C('salt', 3))])                          # teeth
    sk = s.part()                                                                                                    # the horned skull it wears
    s.ell((0.4, 1.0, 0), (3.6, 2.6, 2.9), 'bone', part=sk)
    s.ell((3.4, 0.4, 0), (2.6, 1.4, 2.3), 'bone', part=sk)
    for zs in (1, -1):
        s.tube([(-0.6, 2.6, zs * 1.8), (-3.0, 4.6, zs * 3.4), (-6.0, 4.4, zs * 3.6)], [0.9, 0.7, 0.3], 'bone', s.part())
        s.eye((2.0, 1.0, zs * 2.4), [(0, 0, C('ink', 1)), (1, 0, C('ink', 1)), (0, 1, C('ink', 1)), (1, 1, C(*f['eye']))])
    s.xform(rotZ(-16) @ rotY(-6), (12.0, 13.2, 0), hg)
    # the ribs strapped round its chest: four each side, curved, a strap across them
    for zs in (1, -1):
        for i in range(4):
            x = 4.6 - i * 2.4
            s.tube([(x, 18.4, zs * 0.6), (x - 0.3, 17.0, zs * 4.4), (x - 0.6, 12.6, zs * 4.8), (x - 0.4, 10.0, zs * 2.6)], [0.75, 0.75, 0.7, 0.55], 'bone', s.part())
    s.tube([(5.2, 15.0, 5.0), (-3.4, 14.4, 5.0)], [0.6, 0.6], 'strap', s.part()); s.tube([(5.2, 15.0, -5.0), (-3.4, 14.4, -5.0)], [0.6, 0.6], 'strap', s.part())
    if f.get('spikes'):
        for x0 in (-6, -9, -12): s.cone((x0, 17.6, 0), (x0 - 1.0, 21.0, 0), 1.0, 0.2, 'spikes')
    for zs in (1, -1):                                                         # small three-clawed arms
        s.tube([(7.0, 12.2, zs * 3.0), (9.0, 9.6, zs * 3.4), (10.6, 9.0, zs * 3.0)], [0.9, 0.7, 0.5], 'hide', s.part())
    # strong hind legs: thigh, the shin back, the long foot bone forward, three clawed toes; one foot lifted as it creeps
    for zs, lift in ((1, 1.0), (-1, 0.0)):
        dl = 0.0 if zs > 0 else -0.12
        if lift:
            bird_leg(s, V(-1.0, 13.0, zs * 3.6), V(3.4, 9.6, zs * 4.0), V(0.6, 5.8, zs * 4.2), V(5.6, 3.6, zs * 4.2), 'hide', (2.6, 1.4, 1.1),
                     ((2.6, 0.0), (2.2, 0.9), (2.2, -0.9)), dl=dl, toe_dir=V(1, -0.7, 0))
        else:
            bird_leg(s, V(-1.0, 13.0, zs * 3.6), V(2.6, 8.6, zs * 4.0), V(-1.8, 4.6, zs * 4.2), V(1.6, 0.4, zs * 4.2), 'hide', (2.6, 1.4, 1.1),
                     ((2.6, 0.0), (2.2, 0.9), (2.2, -0.9)), dl=dl)
    R = rot(heading(66), -6); T = V(0, 2.0, 0); s.xform(R, T, g)
    for d in s.P: d['tag'] = 'stalker'
    for i, (x, z, a, y) in enumerate(((-8, 4, 20, 1.2), (6, -4, -30, 1.2), (0, 8, 70, 2.4), (-4, -8, 120, 2.2), (10, 4, 160, 1.2), (-12, -2, 60, 2.6),
                                      (3, 1, 100, 3.0), (-6, 9, 150, 1.2))):     # the heap of old clean bones under it, each its own piece
        aa = math.radians(a); bone(s, V(x - math.cos(aa) * 6, y, z - math.sin(aa) * 6), V(x + math.cos(aa) * 6, y - 0.4, z + math.sin(aa) * 6), 1.0, 'heap')
    s.ell((-2, -1.6, 0), (13, 3.0, 11), 'heap', paint=[(lambda Pm, Nm: np.mod(Pm[:, 0] * 0.7 + Pm[:, 2] * 0.5, 3.0) < 0.5, 'heap_dk')])
    mats['heap_dk'] = (mats['heap'][0], mats['heap'][1], 1)
    cam = fit_cam(s, (0, 12, 0), (16, 10, 118, 88), pitch=-2, dist=140, anchor=(0.5, 0.9), only=('stalker',))
    hz = int(cam.horizon()) if cam.horizon() else 60
    img, inf = creature(s, cam, mats, L=LK['L'], amb=0.30, rim=rim_of(LK, look, f), rim_dir=(0.2, 0.8, -0.6), rim_thr=0.15, min_patch=3, eps=0.8,
                        bounce=((0, -1, 0.4), 0.2))
    bg = Bg(W, H, oy)
    m = barrens_land(bg, LK, hz, mesas=((100, 134, 12),))
    ossuary_gate(bg, 50, hz + 2, 70, 56, LK['mesa'][2], shade(LK['mesa'][2], 1))
    bg.paste(img, 0, 0)
    calm_foot(bg, LK['ground'][1], LK['ground'][2])
    if look == 'elem': element_air(bg, f['name'], bg.all(), seed=161)
    if look == 'gilded': gold_motes(bg, bg.y < hz, 14, 163)
    fx, fy = cam.project(to_world(R, T, V(14.0, 14.0, 0)))[:2]
    return bg.image(), (fx, fy + oy)


CARDS['rib_stalker'] = (stalker_paint, STALKER_FORMS)


# ================================================================== 94 tar_slime: oozing over the old road, a boot stuck in it
from art92_cr3_misc import SLIME_FORMS


def tar_paint(fi, f, W, H, oy, look):
    LK = BLOOK[blook(look, 'dusk')] if look != 'base' and look != 'elem' else BLOOK['dusk']
    mats = form_mats(f, dict(body=('body', 3), bone=('bone', 3), sheen=('sheen', 2), crystals=('crystals', 2), horns=('horns', 2)))
    mats['boot'] = ('leather', 1, 3); mats['sole'] = ('bark_dark', 1, 1); mats['mouth'] = (f.get('mouth', 'berry'), 1, 1)
    s = Sculpt()
    bp = s.part()
    s.ell((0, 0, 0), (15, 11.5, 12), 'body', part=bp, clip=((0, -1, 0), 0.0))      # 0.92.1: a taller mound, so it reads as a creature and not a puddle
    for i in range(9):                                                          # a skirt of thick drips
        a = i / 9.0 * 2 * math.pi + 0.2; s.ell((math.cos(a) * 14.4, 1.8, math.sin(a) * 11.0), (3.6, 2.4, 3.2), 'body', part=bp)
    for (x, z, r) in ((-4, -2, 3.0), (3.5, -4, 2.2), (6, 1, 1.8)): s.ball((x, 10.6 - r * 0.3, z), r, 'body', part=bp)  # bubbles, joined to the top
    bone(s, V(-5.0, 7.0, -3.0), V(-10.0, 20.0, -4.0), 1.4, 'bone')                # a long bone standing out of its back at an angle
    s.tube([(2.0, 9.8, -6.0), (4.0, 15.0, -6.4), (8.0, 17.4, -6.0), (11.0, 16.0, -5.0)], [0.9, 0.9, 0.8, 0.6], 'bone', s.part())   # a curved rib
    if f.get('crystals'):
        for (x, z) in ((-1, 2), (2, -1)): s.cone((x, 10.0, z), (x, 14.4, z), 1.4, 0.2, 'crystals')
    if f.get('horns'):
        for zs in (1, -1): s.cone((4.0, 10.0, zs * 4.0), (2.6, 14.0, zs * 5.0), 1.1, 0.25, 'horns')
    s.eye((13.6, 6.4, -2.6), [(0, 0, C(*f['eye'])), (1, 0, C(*f['eye'])), (0, 1, C(*f['eye'])), (1, 1, C(*f['eye']))])      # 0.92.1: its eyes on the side toward us
    s.eye((13.2, 6.4, 3.4), [(0, 0, C(*f['eye'])), (1, 0, C(*f['eye'])), (0, 1, C(*f['eye'])), (1, 1, C(*f['eye']))])
    # a lost goblin boot stuck in its edge
    bt = s.part(); s.box((8.5, 3.6, 12.0), (1.6, 3.0, 1.8), 'boot', part=bt, R=rotZ(-20)); s.ell((10.5, 1.6, 12.0), (3.0, 1.6, 2.0), 'boot', part=bt)      # 0.92.1: at its side, not over its face
    s.box((10.5, 0.4, 12.0), (3.2, 0.4, 2.1), 'sole', part=bt)
    R = rot(heading(70)); s.xform(R, (0, 0, 0), (0, 0, 0))
    cam = fit_cam(s, (0, 5, 0), (6, 10, 128, 98), pitch=10, dist=95, anchor=(0.5, 0.82))      # 0.92.1: closer, so it fills the picture
    hz = int(cam.horizon()) if cam.horizon() else 44
    sunset = look in ('base', 'elem', 'gilded')
    L = (0.6, 0.3, -0.7) if sunset else LK['L']
    img, inf = creature(s, cam, mats, L=L, amb=0.34, rim=rim_of(LK, look, f), rim_dir=(0.7, 0.6, -0.4), rim_thr=0.3, min_patch=4, eps=1.0)
    # the long orange specular stripe of the sunset across its glossy black top
    if sunset:
        a = np.array(img); cs = inf['cast']; Hv = unit(unit((0.9, 0.25, -0.3)) - cam.f); sd = np.einsum('...i,i', cs['N'], Hv)
        sel = (inf['keys'] == 'body') & (cs['I'] >= 0) & (sd > 0.80) & (a[..., 3] > 0) & shrink(a[..., 3] > 0, 1)
        a[sel, :3] = C('fire', 3); a[sel & (sd > 0.90), :3] = C('fire', 4); img = Image.fromarray(a, 'RGBA')
    bg = Bg(W, H, oy)
    m = barrens_land(bg, LK, hz, mesas=((0, 30, 10),))
    if sunset: glow_disc(bg, 110, hz - 3, [(16, 7, LK['sky'][-1][1]), (9, 5, C('fire', 5))])
    # the old road: cracked paving running away to the horizon, a leaning signpost
    road = bg.poly([(60, hz + 2), (72, hz + 2), (130, 120), (0, 120)]) & m & (bg.y < 116)
    bg.put(road, shade(LK['ground'][0], -1)); cracks(bg, road, LK['ground'][1], hz + 4, 120, seed=9, cell0=5, cell1=20, keep=0.6)
    bg.line([(112, hz + 14), (116, hz - 12)], C('bark', 2), 2)
    bg.put(bg.poly([(112, hz - 10), (126, hz - 13), (125, hz - 8), (112, hz - 5)]), C('bark', 3))
    sh, ct = ground_shadow(s, cam, (0.1, 0.9, 0.3), 0.0)
    bg.darken_m(sh | ct, 1)
    bg.paste(img, 0, 0)
    bx, by = cam.project(V(-4 * 0.34 + 2 * 0.94, 12.6, -2))[:2]                  # a bubble on top just bursting: a ring of droplets
    for (dx, dy) in ((-3, -2), (0, -4), (3, -2), (-2, -5), (2, -5)): bg.px(bx + dx, by + dy, C(f['body'], 2) if f['body'] != 'gold' else C('gold', 3))
    calm_foot(bg, LK['ground'][1], LK['ground'][2])
    if look == 'elem': element_air(bg, f['name'], bg.all(), seed=165)
    if look == 'gilded': gold_motes(bg, bg.y < hz, 14, 167)
    fx, fy = cam.project(to_world(R, V(0, 0, 0), V(13.4, 6.4, 0.4)))[:2]
    return bg.image(), (fx, fy + oy)


CARDS['tar_slime'] = (tar_paint, SLIME_FORMS)


# ================================================================== 95 mesa_ram: four hooves together on a pinnacle, looking down at us
from art92_cr3_hoofed import IBEX_FORMS
IBEX_Q = dict(len=20, depth=11.0, back=26, slope=0.5, chest=(7.2, 7.0), haunch=5.8, width=5.6, fore=(5.0, 11.5, 5.0), hind=(8.0, 8.0, 6.0),
              fore_r=(3.0, 2.0, 1.4, 1.2), hind_r=(4.2, 2.4, 1.4, 1.2), neck=(5.0, 7.5), neck_r=(4.2, 3.4, 2.8), head_off=(1.8, 0.8),
              skull=(3.8, 3.2, 3.0), muzzle=(4.6, 1.8), ear=(1.4, 3.6), tail_len=4, tail_r=(1.2, 1.4, 1.0), tail_tip=1.0, hoof=True, gape=1.0, sock_h=0)


def ibex_head(f):
    def extra(s, sk):
        for zs in (1, -1):                                                      # two very long ridged horns sweeping up and back in one curve
            pts = [V(-0.6 - 7 * t - 4 * t * t, sk[1] * 0.9 + 9 * t - 5 * t * t * t, zs * (1.4 + 1.4 * t)) for t in np.linspace(0, 1, 9)]
            s.tube(pts, [1.6, 1.4, 1.2, 1.0, 0.8, 0.6, 0.5, 0.4, 0.3], 'horn', s.part(),
                   paint=[(lambda Pm, Nm: np.mod(Pm[:, 1] * 1.2 + Pm[:, 0] * 0.4, 1.6) < 0.4, 'horn_dk')])
        s.ell((sk[0] * 0.9, -sk[1] * 1.1, 0), (1.2, 2.2, 1.0), 'dark', part=s.part())   # the beard
    return extra


def ibex_paint(fi, f, W, H, oy, look):
    LK = BLOOK[blook(look, 'day')]
    mats = form_mats(f, dict(body=('body', 3), belly=('belly', 2), dark=('dark', 2), hoof=('hoof', 1), horn=('horn', 3), fins=('fins', 2)))
    mats['horn_dk'] = (f['horn'], max(1, (f.get('horn_first') or 1)), 1); mats['nose'] = ('ink', 1, 1); mats['mouth'] = ('ink', 1, 1)
    mats['saddle'] = mats['dark']; mats['tip'] = mats['dark']; mats['rock'] = (step_of(LK['mesa'][0])[0], None, 3)
    s = Sculpt(); g = s.group()
    info = canid(s, dict(IBEX_Q, saddle=False), dict(feet={'nf': (-4.0, 0, -0.4), 'ff': (-4.6, 0, 0.4), 'nh': (5.5, 0, -0.6), 'fh': (6.0, 0, 0.6)},
                                                    head_yaw=10, head_pitch=-22, mouth=0.0, near=-1, tail=40, head_extra=ibex_head(f), eye=[(0, 0, C(*f['eye']))]))
    if f.get('fins'):
        for x0 in (-5, -1, 3): s.box((x0, 28.5, 0), (1.4, 2.0, 0.4), 'fins', R=rotZ(-15))
    R = rot(heading(118)); T = V(0, 40, 0); s.xform(R, T, g)
    # the pinnacle: a tiny flat top, sheer sides falling away
    s.tube([(0, -260, 0), (2, -60, 0), (1, 10, 0), (0, 36, 0), (0, 39.6, 0)], [16, 12, 7.5, 5.6, 5.2], 'rock', s.part(),
           paint=[(lambda Pm, Nm: np.mod(Pm[:, 1], 7.0) < 1.0, 'strata')])
    mats['strata'] = (mats['rock'][0], 1, 1)
    for d in s.P:
        if d['c'][1] > 30: d['tag'] = 'top'
    for d in s.P:
        if d['mat'] == 'rock': d['tag'] = None
    cam = fit_cam(s, (0, 40, 0), (26, 4, 108, 64), pitch=-24, dist=170, anchor=(0.5, 0.3), only=('top',))
    hz = int(cam.horizon()) if cam.horizon() else 130
    img, inf = creature(s, cam, mats, L=LK['L'], amb=LK['amb'], rim=rim_of(LK, look, f), rim_dir=(0.6, 0.7, -0.3), rim_thr=0.45, min_patch=4, eps=1.0)
    bg = Bg(W, H, oy)
    sky(bg, [(min(hz, 150) + d * 2.2, c) for d, c in LK['sky']], 0.8, 110)
    cloud(bg, [(20, 20, 16, 6), (34, 18, 14, 7), (110, 34, 18, 6), (124, 32, 12, 5)], *LK['cloud'], lit_dir=(-0.6, -0.8))
    for dx, dy in ((0, 0), (1, -1), (2, -1), (3, 0), (-1, -1), (-2, -1), (-3, 0)): bg.px(108 + dx, 18 + dy, shade(LK['sky'][1][1], 2))   # a hawk circling
    # the sheer red cliffs plunging toward us on both sides
    for (pts, col) in (([(-10, 30), (14, 40), (22, 104), (-10, 230)], LK['mesa'][1]), ([(144, 48), (122, 56), (112, 104), (144, 230)], LK['mesa'][0])):
        m_ = bg.poly(pts); bg.put(m_, col)
        for yy in range(30, 230, 9): bg.put(m_ & (bg.y >= yy) & (bg.y < yy + 1), LK['mesa'][2])
    sh, ct = ground_shadow(s, cam, LK['L'], 40.0)
    bg.paste(img, 0, 0)
    if look == 'elem': element_air(bg, f['name'], bg.all(), seed=171)
    if look == 'gilded': gold_motes(bg, bg.all(), 14, 173)
    fx, fy = cam.project(to_world(R, T, info['head']))[:2]
    return bg.image(), (fx, fy + oy)


CARDS['mesa_ram'] = (ibex_paint, IBEX_FORMS)


# ================================================================== 96 bone_colossus: striding toward us through the red dust
def skeleton(s, f, pose):
    """A man-shape of pale bones, every bone touching the next: legs (thigh, knob knee, shin, three toe bones), a broad pelvis, a spine
    of round vertebrae, a ribcage of five ribs a side round a violet light, arms from a collarbone ending in three claw bones, and the
    horned skull of a great beast with lit sockets."""
    for zs, (knee, foot) in ((1, pose['near']), (-1, pose['far'])):
        dl = 0.0 if zs > 0 else -0.12
        hip = V(0, 24.0, zs * 4.2); k_ = V(knee[0], knee[1], zs * 4.6); ft = V(foot[0], foot[1] + 1.2, zs * 4.8)
        bone(s, hip, k_, 1.6, 'bone', dl=dl); s.ball(k_, 2.3, 'bone', dl=dl); bone(s, k_, ft, 1.4, 'bone', dl=dl)
        for a in (-0.5, 0, 0.5): s.tube([ft, ft + V(3.2 * math.cos(a), -1.0, zs * 0.0 + 3.2 * math.sin(a))], [0.8, 0.4], 'bone', s.part(), dl=dl)
    s.ell((0, 25.0, 0), (3.6, 2.6, 6.8), 'bone')                                                 # the pelvis
    for i in range(6): s.ball((0.2 - i * 0.2, 27.5 + i * 2.2, 0), 1.6, 'bone')                    # the spine
    s.ell((0.2, 33.0, 0), (3.6, 5.0, 5.0), 'glow')                                              # the violet light inside the ribs
    for zs in (1, -1):
        for i in range(5):
            y = 37.4 - i * 2.0; w = 6.4 - i * 0.4
            s.tube([(-0.6, y, 0), (1.2, y + 0.6, zs * w * 0.7), (3.4, y - 0.6, zs * w * 0.55), (4.4, y - 1.6, zs * 0.8)], [0.75, 0.7, 0.6, 0.5], 'bone', s.part())
    s.tube([(0.6, 39.6, 7.6), (1.4, 40.4, 0), (0.6, 39.6, -7.6)], [1.0, 1.1, 1.0], 'bone', s.part())   # the collarbone
    for zs, (el, wr) in ((1, pose['near_arm']), (-1, pose['far_arm'])):
        dl = 0.0 if zs > 0 else -0.12
        sh = V(0.6, 39.6, zs * 7.6); e = V(*el) * V(1, 1, zs); w_ = V(*wr) * V(1, 1, zs)
        bone(s, sh, e, 1.3, 'bone', dl=dl); bone(s, e, w_, 1.1, 'bone', dl=dl)
        d_ = unit(w_ - e)
        for a in (-0.45, 0, 0.45):
            tip = w_ + (rotY(math.degrees(a)) @ d_) * 4.0 + V(0, -1.0, 0)
            s.tube([w_, w_ + (tip - w_) * 0.6 + V(0, 0.6, 0), tip], [0.8, 0.6, 0.3], 'bone', s.part(), dl=dl)
    hg = s.group(); hp = s.part()                                                                  # the beast skull, horns out and up
    s.ell((0, 0, 0), (4.2, 3.6, 3.6), 'bone', part=hp)
    s.ell((3.8, -1.4, 0), (3.2, 2.0, 2.4), 'bone', part=hp)
    for zs in (1, -1):
        s.tube([(-0.6, 2.4, zs * 2.6), (-0.4, 4.0, zs * 6.4), (0.6, 8.0, zs * 8.4), (0.2, 11.0, zs * 8.0)], [1.3, 1.0, 0.7, 0.3], 'horn', s.part())
        s.eye((3.0, 0.6, zs * 2.2), [(0, 0, C(*f['eye'])), (1, 0, C(*f['eye'])), (0, 1, shade(C(*f['eye']), 1)), (1, 1, C(*f['eye']))])
    for i in range(4): s.eye((6.2, -2.6, (i - 1.5) * 0.8), [(0, 0, C('salt', 3))])
    if f.get('moss'):
        for (x, y, z) in ((-1, 3.4, 1), (1, 3.0, -1.4)): s.ell((x, y, z), (1.8, 0.8, 1.6), 'moss', part=s.part())
    s.xform(rotZ(-8), (1.6, 45.4, 0), hg)
    if f.get('moss'):
        for (x, y, z) in ((0, 41.0, 4), (0, 26.6, -4)): s.ell((x, y, z), (2.0, 0.9, 1.8), 'moss')
    return {}


def colossus_paint(fi, f, W, H, oy, look):
    LK = BLOOK[blook(look, 'dust')]
    mats = form_mats(f, dict(bone=('bone', 3), glow=('glow', 2), horn=('horn', 3), moss=('moss', 2)))
    s = Sculpt(); g = s.group()
    skeleton(s, f, dict(near=((5.0, 13.0), (4.0, 0.0)), far=((-1.0, 12.0), (-6.0, 0.0)), near_arm=((6.0, 31.0, 11.0), (12.0, 30.5, 8.0)),
                        far_arm=((-1.0, 29.0, 10.0), (0.6, 19.0, 10.6))))
    R = rot(heading(98)); T = V(0, 0, 0); s.xform(R, T, g)
    cam = fit_cam(s, (0, 26, 0), (16, 4, 118, 96), pitch=-10, dist=130, anchor=(0.5, 0.9))
    hz = int(cam.horizon()) if cam.horizon() else 80
    img, inf = creature(s, cam, mats, L=LK['L'], amb=0.32, rim=rim_of(LK, look, f), rim_dir=(0.6, 0.7, -0.4), rim_thr=0.25, min_patch=3, eps=0.8,
                        glow=('glow',), bounce=((0, 0.1, -1), 0.0))
    # the violet core lights the inside of the ribs: bone pixels round the light a step lighter
    a = np.array(img); cx, cy = cam.project(to_world(R, T, V(0.2, 33, 0)))[:2]
    yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]]; near = ((xx - cx) ** 2 / 14.0 ** 2 + (yy - cy) ** 2 / 12.0 ** 2) < 1
    sel = near & (inf['keys'] == 'bone') & (a[..., 3] > 0)
    for y, x in zip(*np.nonzero(sel)): a[y, x, :3] = shade(tuple(int(v) for v in a[y, x, :3]), -1)
    img = Image.fromarray(a, 'RGBA')
    bg = Bg(W, H, oy)
    m = barrens_land(bg, LK, hz, mesas=((4, 30, 12), (104, 134, 16)))
    titan_skull(bg, 70, hz - 1, 40, shade(LK['far'], 1), shade(LK['far'], 2))
    cloud(bg, [(x, hz - 10 + (x % 3) * 3, 18, 8) for x in range(-6, 150, 24)], *LK['cloud'], lit_dir=(0.4, -0.9), cut=0.3)   # drifting red dust
    sh, ct = ground_shadow(s, cam, (0.3, 0.9, 0.3), 0.0)
    bg.darken_m(sh | ct, 1)
    bg.paste(img, 0, 0)
    fx_streaks(bg, 8, bg.y < 100, LK['cloud'][0], (8, 16), 175, 0.05, 12)
    calm_foot(bg, LK['ground'][1], LK['ground'][2])
    if look == 'elem': element_air(bg, f['name'], bg.all(), seed=177)
    if look == 'gilded': gold_motes(bg, bg.y < hz, 14, 179)
    fx, fy = cam.project(to_world(R, T, V(4.0, 46.0, 0)))[:2]
    return bg.image(), (fx, fy + oy)


CARDS['bone_colossus'] = (colossus_paint, COLOSSUS_FORMS)
