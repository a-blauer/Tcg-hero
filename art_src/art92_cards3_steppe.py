# 0.92.0 (cards3): the Stormcrag Steppe's card pictures (CARD_ART_BRIEFS.md F 81-88).
import math
import numpy as np
from art92_cards3_bodies import *
from art92_cards3_scene import *
from art92_cards3_dunes import arc_len_pts, worm, ground_mat, contact

CARDS = {}

SLOOK = {
    'day': dict(sky=[(-200, C('water', 4)), (-48, C('water', 5)), (-30, C('water', 6)), (-14, C('water', 7)), (-5, C('ice', 4))],
                cloud=(C('snow', 7), C('snow', 5), C('snow', 3)), hill=(C('grass_steppe', 3), C('grass_steppe', 2)), far=C('leaf_dark', 4),
                grass=(C('grass_steppe', 3), C('grass_steppe', 4), C('grass_steppe', 5), C('grass_steppe', 6)), ground=C('grass_steppe', 4),
                dirt=(C('dirt', 5), C('dirt', 4), C('dirt', 6)), stone=(C('stone', 4), C('stone', 3), C('stone', 2)), L=(0.55, 0.75, 0.40), amb=0.34, rim='own'),
    'storm': dict(sky=[(-200, C('slate', 1)), (-50, C('slate', 2)), (-30, C('slate', 3)), (-14, C('stone', 3)), (-5, C('stone', 4))],
                  cloud=(C('slate', 4), C('slate', 3), C('slate', 1)), hill=(C('grass_steppe', 2), C('grass_steppe', 1)), far=C('slate', 2),
                  grass=(C('grass_steppe', 1), C('grass_steppe', 2), C('grass_steppe', 3), C('grass_steppe', 4)), ground=C('grass_steppe', 2),
                  dirt=(C('dirt', 3), C('dirt', 2), C('dirt', 4)), stone=(C('stone', 3), C('stone', 2), C('stone', 1)), L=(-0.4, 0.6, 0.6), amb=0.30, rim=C('light_cool', 2)),
    'dawn': dict(sky=[(-200, C('water', 6)), (-44, C('petal_blue', 3)), (-28, C('cloth_pink', 3)), (-14, C('cloth_pink', 4)), (-6, C('light_warm', 2))],
                 cloud=(C('light_warm', 2), C('cloth_pink', 4), C('cloth_pink', 2)), hill=(C('grass_steppe', 4), C('grass_steppe', 3)), far=C('cloth_pink', 2),
                 grass=(C('grass_steppe', 3), C('grass_steppe', 4), C('grass_steppe', 5), C('wheat', 4)), ground=C('grass_steppe', 4),
                 dirt=(C('dirt', 5), C('dirt', 4), C('dirt', 6)), stone=(C('stone_warm', 4), C('stone_warm', 3), C('stone_warm', 2)), L=(0.75, 0.45, 0.40), amb=0.36, rim=C('light_warm', 2)),
    'overcast': dict(sky=[(-200, C('cloth_gray', 2)), (-48, C('cloth_gray', 3)), (-26, C('neutral', 5)), (-10, C('neutral', 6))],
                     cloud=(C('neutral', 6), C('neutral', 5), C('cloth_gray', 2)), hill=(C('grass_steppe', 3), C('grass_steppe', 2)), far=C('neutral', 4),
                     grass=(C('grass_steppe', 2), C('grass_steppe', 3), C('grass_steppe', 4), C('grass_steppe', 5)), ground=C('grass_steppe', 3),
                     dirt=(C('dirt', 4), C('dirt', 3), C('dirt', 5)), stone=(C('stone', 4), C('stone', 3), C('stone', 2)), L=(-0.3, 0.8, 0.5), amb=0.38, rim='own'),
    'night': dict(sky=[(-200, C('ink', 1)), (-50, C('cloth_navy', 1)), (-30, C('cloth_navy', 2)), (-12, C('slate', 2))],
                  cloud=(C('slate', 3), C('slate', 2), C('cloth_navy', 1)), hill=(C('slate', 2), C('slate', 1)), far=C('cloth_navy', 2),
                  grass=(C('leaf_dark', 1), C('leaf_dark', 2), C('slate', 2), C('slate', 3)), ground=C('leaf_dark', 1),
                  dirt=(C('slate', 2), C('slate', 1), C('slate', 3)), stone=(C('slate', 3), C('slate', 2), C('slate', 1)), L=(0.5, 0.7, 0.5), amb=0.28, rim=C('petal_yellow', 3)),
    'soft': dict(sky=[(-200, C('ice', 3)), (-40, C('ice', 4)), (-22, C('snow', 7)), (-8, C('salt', 4))],
                 cloud=(C('salt', 4), C('snow', 6), C('snow', 5)), hill=(C('grass_steppe', 5), C('grass_steppe', 4)), far=C('snow', 5),
                 grass=(C('grass_steppe', 4), C('grass_steppe', 5), C('grass_steppe', 6), C('grass_steppe', 7)), ground=C('grass_steppe', 5),
                 dirt=(C('dirt', 6), C('dirt', 5), C('dirt', 7)), stone=(C('stone', 5), C('stone', 4), C('stone', 3)), L=(-0.4, 0.8, 0.5), amb=0.48, rim='own'),
    'dusk': dict(sky=[(-200, C('cloth_navy', 1)), (-50, C('cloth_navy', 2)), (-34, C('adamant', 2)), (-20, C('adamant', 3)), (-10, C('cloth_purple', 3)), (-4, C('cloth_pink', 3))],
                 cloud=(C('cloth_pink', 3), C('cloth_purple', 2), C('cloth_navy', 2)), hill=(C('ground_crystal', 3), C('ground_crystal', 2)), far=C('adamant', 2),
                 grass=(C('ground_crystal', 1), C('ground_crystal', 2), C('ground_crystal', 3), C('cloth_purple', 3)), ground=C('ground_crystal', 2),
                 dirt=(C('ground_crystal', 3), C('ground_crystal', 2), C('ground_crystal', 4)), stone=(C('ground_crystal', 4), C('ground_crystal', 3), C('ground_crystal', 1)),
                 L=(-0.55, 0.55, 0.45), amb=0.32, rim=C('cloth_pink', 4)),
    'gold': dict(sky=[(-200, C('cloth_orange', 4)), (-46, C('light_warm', 1)), (-30, C('light_warm', 2)), (-14, C('fire', 5)), (-6, C('fire', 4))],
                 cloud=(C('fire', 5), C('cloth_orange', 4), C('leaf_autumn', 3)), hill=(C('grass_steppe', 5), C('grass_steppe', 4)), far=C('cloth_orange', 3),
                 grass=(C('wheat', 2), C('wheat', 3), C('wheat', 4), C('wheat', 5)), ground=C('grass_steppe', 5),
                 dirt=(C('dirt', 6), C('dirt', 5), C('dirt', 7)), stone=(C('stone_warm', 4), C('stone_warm', 3), C('stone_warm', 2)), L=(-0.80, 0.42, 0.42), amb=0.36, rim=C('fire', 5)),
}


def slook(look, base):
    return {'base': base, 'elem': base, 'pale': 'soft', 'dusk': 'dusk', 'gilded': 'gold'}[look]


def rim_of(LK, look, f):
    return ELEMENT_AIR[f['name']]['rim'] if look == 'elem' else LK['rim']


def steppe_land(bg, LK, hz, hills=None, seed=1):
    """Sky, a line of far hills, and the plain."""
    sky(bg, [(hz + d, c) for d, c in LK['sky']], 0.8, 110)
    land(bg, hills or [(-10, hz - 5), (30, hz - 11), (70, hz - 6), (110, hz - 12), (144, hz - 7)], LK['far'])
    land(bg, [(-10, hz - 1), (50, hz - 3), (100, hz), (144, hz - 2)], LK['hill'][1])
    m, ys = land(bg, [(-10, hz + 1), (144, hz + 2)], LK['ground'])
    return m


def stone_ring(bg, cx, base, w, h, cols):
    """The Stone Ring small on a hill: a few upright stones, one lintel across two."""
    xs = [cx - w * 0.5, cx - w * 0.28, cx - w * 0.06, cx + w * 0.16, cx + w * 0.38, cx + w * 0.5]
    for i, x in enumerate(xs):
        hh = h * (0.8 + 0.2 * (i % 2)); bg.put(bg.rect(x - 1, base - hh, x + 1.5, base), cols[0] if i % 2 else cols[1])
    bg.put(bg.rect(xs[1] - 1.5, base - h - 1.5, xs[2] + 2, base - h), cols[0])


def yurt(bg, x, base, w, cols):
    """A hobgoblin yurt: a round felt wall under a low cone roof, a dark door."""
    h = w * 0.42
    bg.put(bg.rect(x - w / 2, base - h, x + w / 2, base), cols[0]); bg.put(bg.rect(x + w * 0.1, base - h, x + w / 2, base), cols[1])
    bg.put(bg.poly([(x - w / 2 - 1, base - h), (x, base - h - w * 0.32), (x + w / 2 + 1, base - h)]), cols[2])
    bg.put(bg.rect(x - w * 0.1, base - h * 0.75, x + w * 0.08, base), cols[3])
    bg.put(bg.rect(x - w / 2, base - h * 0.62, x + w / 2, base - h * 0.55), cols[3])


# ================================================================== 81 steppe_runner: racing down the track, Swift
from art92_cr3_birds import RUNNER_FORMS, HAWK_FORMS


def runner_paint(fi, f, W, H, oy, look):
    LK = SLOOK[slook(look, 'day')]
    mats = form_mats(f, dict(body=('body', 3), belly=('belly', 2), legs=('legs', 2), wing=('wing', 3), neck=('neck', 3), beak=('beak', 2),
                             tail=('tail', 3), tail_tip=('tail_tip', 2), crest=('crest', 2), spikes=('spikes', 2), horns=('horns', 2)))
    s = Sculpt(); g = s.group()
    s.ell((0, 15.0, 0), (8.0, 4.6, 4.4), 'body', R=rotZ(4), paint=[(lambda Pm, Nm: Pm[:, 1] < 13.0, 'belly')])
    for zs in (1, -1): s.ell((-1.0, 16.0, zs * 3.6), (6.5, 2.6, 1.4), 'wing', R=rotZ(6), dl=-0.1 if zs < 0 else 0.0)
    # the long straight tail streaming out behind, dark at its tip
    s.tube([(-6.5, 16.0, 0), (-16, 17.0, 0), (-30, 18.0, 0)], [1.9, 1.5, 1.3], 'tail', s.part(),
           paint=[(lambda Pm, Nm: Pm[:, 0] < -24.0, 'tail_tip')])
    # neck stretched forward, the small head, the long straight beak, the shaggy crest swept back
    s.tube([(6.0, 17.0, 0), (9.5, 20.5, 0), (11.6, 22.6, 0)], [2.6, 2.2, 2.0], 'neck', s.part(), paint=[(lambda Pm, Nm: Nm[:, 1] < -0.3, 'belly')])
    hp = s.part(); s.ell((12.6, 23.4, 0), (2.9, 2.5, 2.4), 'neck', part=hp)
    s.cone((14.6, 23.0, 0), (21.5, 22.2, 0), 1.0, 0.25, 'beak', part=hp)
    for i, (dx, dy) in enumerate(((-6.0, 2.4), (-5.4, 4.2), (-4.0, 5.4))):
        s.cone((11.6, 25.0, 0), (11.6 + dx, 25.0 + dy, 0), 1.0, 0.2, 'crest', part=s.part())
    for zs in (1, -1): s.eye((13.5, 24.0, zs * 2.0), eye_stamp(C(*f['eye']), C('snow', 7) if f['eye'][0] == 'ink' else None, 1, 1))
    if f.get('spikes'):
        for x0 in (-3, 0, 3): s.cone((x0, 19.2, 0), (x0 - 1.2, 22.4, 0), 1.0, 0.2, 'spikes')
    if f.get('horns'):
        for zs in (1, -1): s.cone((12.0, 25.4, zs * 1.2), (10.6, 27.6, zs * 1.8), 0.7, 0.2, 'horns')
    # legs: near one reaching forward, far one kicking back; three toes forward, one back
    for zs, (kn, an, ft, td) in ((1, ((2.0, 12.0), (6.5, 6.0), (11.0, 0.8), (1, -0.1, 0))), (-1, ((-1.0, 12.0), (-5.5, 7.0), (-9.0, 2.0), (-0.5, -1, 0)))):
        p = bird_leg(s, V(0.5, 14.0, zs * 2.2), V(kn[0], kn[1], zs * 2.4), V(an[0], an[1], zs * 2.6), V(ft[0], ft[1], zs * 2.6), 'legs', (1.2, 0.8, 0.6),
                     ((2.4, 0.0), (2.0, 0.9), (2.0, -0.9)), dl=0.0 if zs > 0 else -0.12, toe_dir=V(*td))
        s.tube([V(ft[0], ft[1], zs * 2.6), V(ft[0], ft[1], zs * 2.6) - unit(V(*td)) * 1.6], [0.6, 0.35], 'legs', p)
    R = rot(heading(150), 4); s.xform(R, (0, 0.6, 0), g)
    cam = fit_cam(s, (0, 12, 0), (8, 22, 112, 92), pitch=-2, dist=150, anchor=(0.4, 0.85))
    hz = int(cam.horizon()) if cam.horizon() else 66
    img, inf = creature(s, cam, mats, L=LK['L'], amb=LK['amb'], rim=rim_of(LK, look, f), rim_dir=(0.6, 0.7, -0.3), rim_thr=0.4, min_patch=3, eps=1.0)
    bg = Bg(W, H, oy)
    m = steppe_land(bg, LK, hz)
    for (cx, cy, w) in ((28, hz - 44, 24), (96, hz - 52, 30)):
        cloud(bg, [(cx - w * 0.4, cy, w * 0.4, 6), (cx, cy - 3, w * 0.45, 8), (cx + w * 0.45, cy, w * 0.35, 5)], *LK['cloud'], lit_dir=(0.6, -0.8))
    stone_ring(bg, 104, hz - 5, 18, 6, LK['stone'])
    # barley and grass rippling in the wind, the track running through
    grass(bg, m, hz + 2, 120, LK['grass'], 5, 0.7, 2, 10, lean=-3.0)
    fl = cam.project(to_world(R, V(0, 0.6, 0), V(0, 0, 0)))
    trk = bg.poly([(fl[0] + 30, hz + 2), (fl[0] + 36, hz + 2), (fl[0] + 26, 112), (fl[0] - 30, 112)]) & m & (bg.y < 112)
    bg.put(trk, LK['dirt'][0])
    bg.put(bg.poly([(fl[0] + 33, hz + 2), (fl[0] + 34, hz + 2), (fl[0] + 4, 112), (fl[0] - 2, 112)]) & trk, LK['dirt'][2])
    sh, ct = ground_shadow(s, cam, LK['L'], 0.0)
    bg.darken_m(sh | ct, 1)
    bg.paste(img, 0, 0)
    # the legs as a blur: motion arcs behind each foot, and dust puffs at each footfall
    for q in ((11.0, 0.8, 2.6), (-9.0, 2.0, -2.6)):
        x, y = cam.project(to_world(R, V(0, 0.6, 0), V(*q)))[:2]
        bg.line([(x + 3, y - 6), (x + 6, y - 2), (x + 5, y + 1)], LK['grass'][3])
        for k_, (dx, dy, r_) in enumerate(((4, -1, 2.4), (8, -3, 1.8), (11, -2, 1.3))):
            bg.put(bg.ell(x + dx, y + dy, r_ * 1.3, r_), LK['dirt'][2] if k_ % 2 else LK['dirt'][0])
    if look == 'elem': element_air(bg, f['name'], bg.y < hz + 20, seed=101)
    if look == 'gilded': gold_motes(bg, bg.y < hz, 14, 103)
    fx, fy = cam.project(to_world(R, V(0, 0.6, 0), V(13, 24, 0)))[:2]
    return bg.image(), (fx, fy + oy)


CARDS['steppe_runner'] = (runner_paint, RUNNER_FORMS)


# ================================================================== 82 prairie_pup: the sentry's warning chirp, Guard
from art92_cr3_misc import PUP_FORMS, DEVIL_FORMS


def pup_body(s, f, pose, scale=1.0):
    """A prairie dog bolt upright: a pear body widest at the hips, pale belly and cheeks, short arms held to the chest, a round head
    with no neck, blunt muzzle, dark nose, eyes high on the sides, small round ears set low, a short thin tail with a dark tip."""
    k = scale; bp = s.part()
    pl = [(lambda Pm, Nm: (Nm[:, 0] > 0.35) & (Pm[:, 1] < 19 * k), 'belly')]
    s.ell((0, 7.0 * k, 0), (6.6 * k, 6.6 * k, 6.4 * k), 'body', part=bp, paint=pl)
    s.ell((0.4 * k, 13.0 * k, 0), (5.0 * k, 7.0 * k, 5.0 * k), 'body', part=bp, paint=pl)
    hp = s.part()
    s.ell((0.8 * k, 21.0 * k, 0), (5.0 * k, 4.6 * k, 5.0 * k), 'body', part=hp,
          paint=[(lambda Pm, Nm: (Nm[:, 0] > 0.5) & (Pm[:, 1] < 21 * k), 'belly')])
    s.ell((4.6 * k, 20.0 * k, 0), (2.2 * k, 1.9 * k, 2.4 * k), 'belly', part=hp)
    s.ball((6.6 * k, 20.6 * k, 0), 0.9 * k, 'nose', part=hp)
    if pose.get('mouth'):
        s.ell((5.8 * k, 18.6 * k, 0), (1.0 * k, 0.9 * k, 1.2 * k), 'mouth', part=hp)
    for zs in (1, -1):
        s.ell((-0.4 * k, 22.4 * k, zs * 4.4 * k), (1.4 * k, 1.3 * k, 0.8 * k), 'dark', part=s.part())
        s.eye((3.2 * k, 22.6 * k, zs * 3.6 * k), eye_stamp(C(*f['eye']), C('snow', 7) if f['eye'][0] == 'ink' and k > 0.8 else None, 2 if k > 0.8 else 1, 2 if k > 0.8 else 1))
        if k > 0.8:
            ap = s.part(); s.tube([(1.6 * k, 15.6 * k, zs * 3.4 * k), (4.2 * k, 13.2 * k, zs * 1.6 * k), (5.0 * k, 13.8 * k, zs * 0.6 * k)], [1.4 * k, 1.2 * k, 1.1 * k], 'body', ap)
            s.ell((0.4 * k, 1.2 * k, zs * 3.4 * k), (3.2 * k, 1.2 * k, 1.8 * k), 'body', part=s.part())
    if f.get('crystals') and k > 0.8:
        for zs, h in ((0, 4.0), (1.6, 3.0), (-1.6, 3.0)): s.cone((-1.6 * k, 24.4 * k, zs * k), (-2.6 * k, (24.4 + h) * k, zs * 1.4 * k), 1.1 * k, 0.2, 'crystals')
    if f.get('horns'):
        for zs in (1, -1): s.cone((-0.4 * k, 24.8 * k, zs * 1.8 * k), (-1.8 * k, 27.6 * k, zs * 2.4 * k), 0.8 * k, 0.2, 'horns')
    if k > 0.8:
        s.tube([(-5.8, 3.0, 0), (-9.0, 1.2, 0.6), (-12.0, 0.9, 1.0)], [1.0, 0.8, 0.7], 'body', s.part(), paint=[(lambda Pm, Nm: Pm[:, 0] < -9.6, 'dark')])


def pup_paint(fi, f, W, H, oy, look):
    LK = SLOOK[slook(look, 'dawn')]
    mats = form_mats(f, dict(body=('body', 3), belly=('belly', 2), dark=('dark', 2), crystals=('crystals', 2), horns=('horns', 2)))
    mats['nose'] = ('ink', 1, 1); mats['mouth'] = ('berry', 1, 1); mats['dirt'] = ground_mat(LK['dirt'][0])
    s = Sculpt(); g = s.group()
    pup_body(s, f, dict(mouth=True))
    R = rot(heading(70), 6); s.xform(R, (0, 3.2, 0), g)
    # its mound, and two family members ducking into burrows behind (only their heads and backs above their mounds)
    s.ell((0, 0, 0), (14, 4.4, 12), 'dirt', clip=((0, -1, 0), 0.0))
    for (at, hd, sc_) in ((V(-22, 0, -42), 30, 0.75), (V(20, 0, -60), 120, 0.7)):
        g2 = s.group(); pup_body(s, f, {}, sc_); s.xform(rot(heading(hd), 14), at + V(0, -7.0, 0), g2)
        s.ell(at, (8.5, 3.4, 7.5), 'dirt', clip=((0, -1, 0), 0.0))
    cam = fit_cam(s, (0, 12, 0), (30, 10, 104, 96), pitch=-3, dist=140, anchor=(0.5, 0.9), only=None, above=-1)
    hz = int(cam.horizon()) if cam.horizon() else 60
    img, inf = creature(s, cam, mats, L=LK['L'], amb=LK['amb'], rim=rim_of(LK, look, f), rim_dir=(0.7, 0.6, -0.3), rim_thr=0.35, min_patch=4,
                        cut_below=0.0)
    bg = Bg(W, H, oy)
    m = steppe_land(bg, LK, hz)
    cloud(bg, [(26, hz - 46, 12, 5), (38, hz - 48, 12, 6), (48, hz - 45, 10, 4)], *LK['cloud'], lit_dir=(0.8, -0.6))
    # a hawk far up in the sky: a small dark M
    for dx, dy in ((0, 0), (1, -1), (2, -1), (3, 0), (4, 1), (-1, -1), (-2, -1), (-3, 0), (-4, 1)): bg.px(22 + dx, hz - 40 + dy, shade(LK['sky'][1][1], 2))
    for (x, w) in ((20, 12), (110, 10)):                                      # more mounds out in the grass
        bg.put(bg.ell(x, hz + 3, w, 2.6) & (bg.y < hz + 3), LK['dirt'][1]); bg.put(bg.ell(x - 1, hz + 2, w - 3, 1.6) & (bg.y < hz + 2.4), LK['dirt'][0])
    grass(bg, m, hz + 1, 130, LK['grass'], 11, 0.75, 2, 14, lean=1.0)
    sh, ct = ground_shadow(s, cam, LK['L'], 0.0)
    bg.darken_m(sh, 1)
    bg.paste(img, 0, 0)
    # tall grass in front, its blades crossing the bottom of the frame
    grass(bg, bg.y > 84, 92, 160, LK['grass'], 13, 0.5, 6, 16, lean=1.5)
    if look == 'elem': element_air(bg, f['name'], bg.y < hz + 10, seed=107)
    if look == 'gilded': gold_motes(bg, bg.y < hz, 14, 109)
    fx, fy = cam.project(to_world(R, V(0, 3.2, 0), V(3, 21, 0)))[:2]
    return bg.image(), (fx, fy + oy)


CARDS['prairie_pup'] = (pup_paint, PUP_FORMS)


# ================================================================== 83 thunder_ram: the charge along the ridge, lightning in its fleece
from art92_cr3_hoofed import RAM_FORMS, BISON_FORMS


def ram_body(s, f, pose):
    """A heavy wild sheep buried in a fleece of big round lumps like a thundercloud, darker underneath; four bare dark legs with
    cloven hooves; a dark bare face carried level, a pale muzzle; two bright horns in full curls round the ears."""
    lobes = [(0, 15, 0, 7.5), (-6.5, 14.5, 0, 6.5), (6.0, 15.5, 0, 6.5), (-3, 19, 2.5, 5.5), (3, 19.5, -2.5, 5.5), (-3, 18.5, -3.5, 5.5),
             (2.0, 19.5, 3.5, 5.2), (-9.5, 15.5, 0, 5.0), (8.6, 16.5, 0, 5.2), (0, 11.8, 4.2, 5.2), (0, 11.8, -4.2, 5.2), (-6, 12, 3.8, 4.6),
             (-6, 12, -3.8, 4.6), (5.5, 12.4, 3.8, 4.6), (5.5, 12.4, -3.8, 4.6)]
    for (x, y, z, r) in lobes:
        s.ball((x, y, z), r, 'fleece', paint=[(lambda Pm, Nm: Pm[:, 1] < 11.5, 'fleece_dk')])
    if f.get('crystals'):
        for (x, z) in ((-4, 0), (0.5, 1.5), (4, -1)): s.cone((x, 23.0, z), (x - 0.6, 28.0, z), 1.4, 0.25, 'crystals')
    for key, (hip, foot, lift) in pose['legs'].items():
        front = key[1] == 'f'; zs = 1 if key[0] == 'n' else -1; zs *= pose.get('near', 1)
        root = V(hip, 10.0, zs * 3.8); ft = V(*foot) + V(0, 0, zs * 4.2)
        fn = foreleg if front else hindleg
        fn(s, root, ft, 'legs', (4.0, 4.6, 2.6) if front else (4.4, 4.0, 3.2), (1.7, 1.4, 1.1, 1.0), dl=-0.12 if key[0] == 'f' else 0.0, lift=lift, hoof='hoof')
    # the head carried level (lowered for the charge): dark face, pale muzzle, horns curled round the ears
    g = s.group(); hp = s.part()
    s.ell((0, 0, 0), (3.6, 3.2, 3.2), 'face', part=hp)
    s.ell((3.6, -1.0, 0), (2.8, 2.2, 2.2), 'face', part=hp)
    s.ell((5.6, -1.6, 0), (1.4, 1.6, 1.7), 'muzzle', part=hp)
    for zs in (1, -1):
        s.eye((2.6, 0.8, zs * 2.5), eye_stamp(C(*f['eye']), None, 1, 1))
        s.ell((-1.0, -0.6, zs * 3.6), (1.6, 0.8, 1.0), 'face', part=s.part())
        pts = []
        for i in range(16):
            t = i / 15.0; a = math.radians(70 - 330 * t); r = 4.4 - 2.2 * t
            pts.append(V(-1.6 + math.cos(a) * r, 0.8 + math.sin(a) * r * 1.05, zs * (3.0 + 2.6 * t)))
        s.tube(pts, [1.9, 1.6, 1.2, 0.7], 'horn', s.part(), paint=[(lambda Pm, Nm: np.mod(np.arctan2(Pm[:, 1] - 0.8, Pm[:, 0] + 1.6) * 3.0, 1.0) < 0.22, 'horn_dk')])
    s.xform(rotZ(pose.get('head_pitch', -12)), (12.5, 14.5, 0), g)
    return dict(head=V(12.5, 14.5, 0))


def ram_paint(fi, f, W, H, oy, look):
    LK = SLOOK[slook(look, 'storm')]
    mats = form_mats(f, dict(fleece=('fleece', 3), legs=('legs', 2), hoof=('hoof', 1), face=('face', 2), muzzle=('muzzle', 2), horn=('horn', 3), crystals=('crystals', 2)))
    mats['fleece_dk'] = (f['fleece'], max(1, (f.get('first') or 2) - 1), 2); mats['horn_dk'] = (f['horn'], max(1, (f.get('horn_first') or 1)), 1)
    s = Sculpt(); g = s.group()
    info = ram_body(s, f, dict(head_pitch=-18, legs={'nf': (6.0, (15.0, 0, 0), 0.6), 'ff': (6.0, (9.5, 0, 0), 0.0),
                                                     'nh': (-6.0, (-8.5, 0, 0), 0.0), 'fh': (-6.0, (-3.0, 0, 0), 0.4)}))
    R = rot(heading(140), -4); T = V(0, 0.5, 0); s.xform(R, T, g)
    cam = fit_cam(s, (0, 12, 0), (36, 18, 126, 90), pitch=2, dist=150, anchor=(0.5, 0.8))
    hz = int(cam.horizon()) if cam.horizon() else 62
    img, inf = creature(s, cam, mats, L=LK['L'], amb=LK['amb'], rim=rim_of(LK, look, f) if look != 'base' else C('petal_yellow', 4), rim_dir=(0.4, 0.8, -0.5),
                        rim_thr=0.3, min_patch=4, eps=1.4)
    bg = Bg(W, H, oy)
    m = steppe_land(bg, LK, hz, hills=[(-10, hz - 6), (40, hz - 14), (90, hz - 8), (144, hz - 16)])
    cloud(bg, [(10, hz - 50, 26, 12), (44, hz - 56, 24, 12), (80, hz - 52, 26, 13), (120, hz - 58, 26, 12), (100, hz - 40, 22, 8), (24, hz - 36, 20, 8)],
          *LK['cloud'], lit_dir=(-0.3, -0.9))
    if look in ('base', 'elem'):
        fx_drops(bg, 30, bg.poly([(0, hz - 34), (40, hz - 34), (30, hz), (0, hz)]), [LK['cloud'][1]], 4, 1, 111, 5)
        bolt(bg, [(116, hz - 44), (110, hz - 26), (118, hz - 6)], C('snow', 7), C('light_cool', 2), branch=((3, 8, 6),), seed=7)
    # the ridge it runs along, the grass ahead of it flattened by the shockwave
    grass(bg, m, hz + 1, 130, LK['grass'], 15, 0.7, 2, 11, lean=-2.0)
    hx, hy = cam.project(to_world(R, T, V(20, 0, 0)))[:2]
    for i, r_ in enumerate((10, 16, 22)):
        bg.put(bg.ell(hx, hy + 2, r_, r_ * 0.28) & ~bg.ell(hx, hy + 2, r_ - 1.5, r_ * 0.28 - 0.8) & (bg.x < hx + 4), LK['grass'][3 - i % 2])
    sh, ct = ground_shadow(s, cam, (0.3, 0.9, 0.3), 0.0)
    bg.darken_m(sh | ct, 1)
    bg.paste(img, 0, 0)
    # small lightning arcs crackling through its fleece
    arcs = [((-2, 22, 3), (3, 20, 6)), ((-8, 18, 4), (-4, 14, 7)), ((5, 18, 5), (9, 14, 4))]
    col = (C('petal_yellow', 4), C('cloth_yellow', 3)) if f['name'] != 'Frost' else (C('snow', 7), C('ice', 4))
    for (a, b) in arcs:
        p0 = cam.project(to_world(R, T, V(*a)))[:2]; p1 = cam.project(to_world(R, T, V(*b)))[:2]
        bolt(bg, [p0, p1], col[0], col[1], seed=int(abs(a[0]) * 7 + 40), jag=1.6)
    if look == 'elem': element_air(bg, f['name'], bg.y < hz + 10, seed=113)
    if look == 'gilded': gold_motes(bg, bg.y < hz, 14, 115)
    fx, fy = cam.project(to_world(R, T, info['head']))[:2]
    return bg.image(), (fx, fy + oy)


CARDS['thunder_ram'] = (ram_paint, RAM_FORMS)


# ================================================================== 84 grass_viper: drawn back in an S, aimed at us, Stealth
from art92_cr3_reptiles import VIPER_FORMS


def viper_paint(fi, f, W, H, oy, look):
    LK = SLOOK[slook(look, 'day')]
    mats = form_mats(f, dict(body=('body', 3), belly=('belly', 2), dark=('dark', 2), moss=('moss', 2), horns=('horns', 2)))
    s = Sculpt()
    # the coils in the grass (cut by the frame), then the neck drawn back in an S, the head aimed at us, then the neck drawn back in an S, the head aimed at us
    # 0.92.0: the coils a flat spiral on the ground (seen from a little above, so they read as loops), the neck rising from the middle
    ctrl = []
    for i in range(15):
        th = math.radians(200 + i * 30); r = 11.0 - i * 0.45
        ctrl.append((r * math.cos(th) - 1.0, 2.4 + (0.9 if i > 11 else 0.0), -8.0 + r * math.sin(th) * 0.9))
    ctrl += [(-1.0, 4.8, -6.5), (-4.0, 9.0, -6.0), (-2.6, 13.4, -3.4), (1.4, 16.0, -1.0), (4.4, 16.6, 0.6)]
    def R_(t): return 0.4 + 2.3 * min(1.0, t / 0.25)
    def paint_at(t, q, d):
        side = unit(np.cross(d, V(0, 1, 0))); ph = math.sin(t * 52.0) * 0.6
        zig = (lambda Pm, Nm, side=side, ph=ph: (Nm[:, 1] > -0.2) & (np.abs(Nm @ side - ph) < 0.36))
        return [(lambda Pm, Nm: Nm[:, 1] < -0.4, 'belly'), (zig, 'dark')]
    worm(s, ctrl, R_, 'body', paint_at)
    if f.get('moss'):
        for t_ in (0.35, 0.5, 0.65):
            q, d, _ = arc_len_pts([V(*c) for c in ctrl], 40)[int(t_ * 39)]; s.ell(q + V(0, 2.2, 0), (1.6, 0.9, 1.6), 'moss')
    # the head: a broad flat arrow wider than the neck, eyes on the sides with slit pupils, the mouth shut, the tongue out
    g = s.group(); hp = s.part()
    s.ell((0, 0, 0), (4.0, 1.8, 4.4), 'body', part=hp, paint=[(lambda Pm, Nm: Nm[:, 1] < -0.5, 'belly'),
                                                               (lambda Pm, Nm: (Nm[:, 1] > 0.5) & (np.abs(Pm[:, 2]) < 1.1) & (Pm[:, 0] < 1.5), 'dark')])
    s.ell((3.4, -0.2, 0), (2.6, 1.4, 2.6), 'body', part=hp, paint=[(lambda Pm, Nm: Nm[:, 1] < -0.5, 'belly')])
    for zs in (1, -1):
        ec = C(*f['eye']); s.eye((1.6, 0.9, zs * 3.1), [(0, 0, ec), (1, 0, ec), (0, 1, ec), (1, 1, ec), (0, 0, C('ink', 0)) if False else (1, 0, C('ink', 0)), (1, 1, C('ink', 0))])
    if f.get('horns'):
        for zs in (1, -1): s.cone((0.0, 1.4, zs * 1.8), (-1.6, 3.6, zs * 2.4), 0.7, 0.2, 'horns')
    s.line([(5.4, -0.4, 0), (7.2, -0.6, 0), (8.6, -0.2, 0.6)], C('petal_red', 2)); s.line([(7.2, -0.6, 0), (8.6, -1.2, -0.6)], C('petal_red', 2))
    s.xform(rot(heading(42), -12), (5.4, 16.6, 1.2), g)
    cam = fit_cam(s, (0, 8, 0), (14, 22, 116, 96), pitch=6, dist=110, anchor=(0.45, 0.5))
    hz = int(cam.horizon()) if cam.horizon() else 30
    img, inf = creature(s, cam, mats, L=LK['L'], amb=LK['amb'], rim=rim_of(LK, look, f), rim_dir=(0.6, 0.7, -0.3), rim_thr=0.45, min_patch=3, eps=1.0,
                        spec=('body',), spec_thr=0.96, bounce=((0, -1, 0.3), 0.18))
    bg = Bg(W, H, oy)
    m = steppe_land(bg, LK, hz)
    grass(bg, m, hz + 1, 220, LK['grass'], 17, 0.85, 4, 22, lean=0.8)
    # one small flower in the grass
    bg.line([(100, 76), (101, 64)], LK['grass'][1]); bg.put(bg.ell(101, 63, 2.2, 1.8), C('petal_yellow', 3)); bg.px(101, 63, C('fire', 4))
    sh, ct = ground_shadow(s, cam, LK['L'], 0.0)
    bg.darken_m(sh | ct, 1)
    bg.paste(img, 0, 0)
    # blades in front frame it, crossing its coils (it hides in the grass: Stealth)
    fg = bg.y > 58
    grass(bg, fg & ((bg.x < 34) | (bg.x > 92) | (bg.y > 80)), 70, 180, LK['grass'], 19, 0.55, 12, 30, lean=1.2)
    if look == 'elem': element_air(bg, f['name'], bg.all(), seed=117)
    if look == 'gilded': gold_motes(bg, bg.y < 60, 14, 119)
    fx, fy = cam.project(V(6.4, 16.6, 1.6))[:2]
    return bg.image(), (fx, fy + oy)


CARDS['grass_viper'] = (viper_paint, VIPER_FORMS)


# ================================================================== 85 storm_hawk: diving out of the thundercloud, talons forward
def hawk_body(s, f, pose):
    """A compact hawk: rounded head, a fierce brow, a short hooked yellow beak, two long broad wings each with five splayed finger
    primaries and a yellow band, a fanned tail, yellow feet with dark talons; dark slate above, pale below."""
    s.ell((0, 0, 0), (7.0, 4.4, 4.4), 'body', paint=[(lambda Pm, Nm: Nm[:, 1] < -0.2, 'belly')])
    gh = s.group(); hp = s.part()
    s.ell((7.4, 1.4, 0), (3.6, 3.4, 3.4), 'body', part=hp, paint=[(lambda Pm, Nm: (Nm[:, 1] < -0.3) & (Pm[:, 0] > 7.0), 'belly')])
    s.ell((8.6, 3.6, 0), (2.4, 0.9, 3.0), 'body', part=hp)                                  # the brow ridge
    bk = s.part(); s.tube([(10.4, 1.6, 0), (12.2, 1.4, 0), (12.8, 0.0, 0)], [1.3, 0.9, 0.4], 'beak', bk)
    for zs in (1, -1): s.eye((9.4, 2.6, zs * 2.6), eye_stamp(C(*f['eye']), C('ink', 0), 1, 1) + [(1, 0, C('ink', 0))])
    if f.get('spikes'):
        for x0 in (-3, 0, 3): s.cone((x0, 3.6, 0), (x0 - 1.4, 6.8, 0), 1.0, 0.2, 'spikes')
    if f.get('horns'):
        for zs in (1, -1): s.cone((6.6, 4.2, zs * 1.6), (5.0, 6.8, zs * 2.2), 0.7, 0.2, 'horns')
    if pose.get('head_pitch'):                                   # 0.92.0: the head bent down on its neck, eyes on the prey
        piv = V(5.0, 1.0, 0); s.xform(rotZ(pose['head_pitch']), piv - rotZ(pose['head_pitch']) @ piv, gh)
    # the wings: from the shoulder, an arm out to the wrist, then five finger feathers splayed; a yellow band across the middle
    sw = pose.get('sweep', 40); up = pose.get('up', 20)
    for zs in (1, -1):
        g = s.group(); wp = s.part()
        bandp = [(lambda Pm, Nm: np.abs(Pm[:, 2] - 9.5) < 1.5, 'band')]
        if pose.get('long_wings'):                                # 0.92.0: a long spread wing: arm, hand, five fingers pointing out
            s.ell((-0.6, 0, 5.5), (4.4, 0.9, 6.2), 'wing', part=wp)
            s.ell((-1.6, 0, 12.5), (3.9, 0.8, 4.6), 'wing', part=wp, paint=[(lambda Pm, Nm: np.abs(Pm[:, 2] - 11.0) < 1.6, 'band')])
            for i in range(5):
                a = -34 + i * 15; d = V(-math.sin(math.radians(a)), 0, math.cos(math.radians(a)))
                s.ell(V(-1.8, 0, 15.2) + d * 3.8, (1.05, 0.5, 4.2), 'wing', part=wp, R=rotY(-a))
        else:
            s.ell((0, 0, 4.5), (5.6, 1.0, 4.8), 'wing', part=wp)
            s.ell((-1.0, 0, 10.0), (5.2, 0.9, 4.0), 'wing', part=wp, paint=bandp)
            for i in range(5):                                       # five finger primaries, splayed, the same on both wings
                a = math.radians(-36 + i * 15)
                s.ell((-1.4 - math.sin(a) * 4.4, 0, 14.2 + math.cos(a) * 2.6), (4.2, 0.6, 1.2), 'wing', part=wp, R=rotY(-math.degrees(a) - 6))
        if zs < 0: s.xform(np.diag([1.0, 1.0, -1.0]), (0, 0, 0), g)
        s.xform(rotY(-zs * sw) @ rotX(-zs * up), (1.5, 1.6, zs * 3.0), g)
    tp = s.part()                                                                            # the fanned tail
    for i in range(5):
        a = math.radians(-24 + i * 12); s.ell((-8.5 - math.cos(a) * 3.0, 0.6, math.sin(a) * 4.6), (3.8, 0.7, 1.4), 'tail', part=tp, R=rotY(math.degrees(a)))
    # the talons thrown forward
    for zs in (1, -1):
        lp = s.part(); hip = V(1.5, -2.6, zs * 2.0); ft = V(*pose.get('foot', (7.0, -5.2, 2.4))) * V(1, 1, zs)
        s.tube([hip, (hip + ft) / 2 + V(0.8, 0.4, 0), ft], [1.3, 1.0, 0.8], 'feet', lp)
        for k, (dx, dz) in enumerate(((2.2, 0.0), (1.8, 1.0), (1.8, -1.0), (-1.4, 0.0))):
            tip = ft + V(dx, -0.4 - (0.6 if k < 3 else 0), dz * zs)
            s.tube([ft, tip], [0.6, 0.35], 'feet', lp); s.eye(tip, [(0, 0, C('ink', 1))])
    return {}


def hawk_paint(fi, f, W, H, oy, look):
    LK = SLOOK[slook(look, 'storm')]
    mats = form_mats(f, dict(body=('body', 3), belly=('belly', 2), wing=('wing', 3), band=('band', 2), beak=('beak', 2), feet=('feet', 2),
                             tail=('tail', 2), spikes=('spikes', 2), horns=('horns', 2)))
    s = Sculpt(); g = s.group()
    hawk_body(s, f, dict(sweep=-6, up=22, head_pitch=-40, long_wings=True, foot=(5.0, -11.0, 3.0)))
    R = rot(heading(66), 44); T = V(0, 30, 0); s.xform(R, T, g)            # 0.92.0: flaring up at us, wings spread, talons out
    cam = fit_cam(s, (0, 26, 0), (20, 4, 126, 90), pitch=-8, dist=130, anchor=(0.7, 0.4))
    img, inf = creature(s, cam, mats, L=(-0.2, 0.5, 0.8) if look in ('base', 'elem') else LK['L'], amb=0.34, rim=rim_of(LK, look, f) if look != 'base' else C('snow', 7),
                        rim_dir=(-0.6, 0.7, 0.2), rim_thr=0.25, min_patch=3, eps=0.8)
    bg = Bg(W, H, oy)
    hz = 96
    sky(bg, [(hz + d, c) for d, c in LK['sky']], 0.8, 100)
    # towering storm clouds, the hawk diving out of them
    cloud(bg, [(70, 0, 34, 18), (110, -6, 30, 18), (130, 14, 24, 14), (30, 4, 26, 14), (92, 22, 22, 10), (6, 24, 20, 10)], *LK['cloud'], lit_dir=(-0.4, -0.9), cut=0.3)
    cloud(bg, [(20, 70, 24, 10), (60, 78, 26, 10), (110, 74, 30, 12)], LK['cloud'][1], LK['cloud'][2], shade(LK['cloud'][2], 1), lit_dir=(0, -1))
    if look in ('base', 'elem'):
        bolt(bg, [(46, 10), (36, 40), (44, 60), (34, 92)], C('snow', 7), C('petal_yellow', 3), branch=((6, -10, 12), (12, 12, 10)), seed=13)
        fx_drops(bg, 26, bg.y > 30, [LK['cloud'][0]], 4, -1, 121, 7)
    land(bg, [(-10, hz + 2), (60, hz - 2), (144, hz + 1)], LK['hill'][1])
    bg.paste(img, 0, 0)
    if look == 'elem': element_air(bg, f['name'], bg.all(), seed=123)
    if look == 'gilded': gold_motes(bg, bg.all(), 14, 125)
    fx, fy = cam.project(to_world(R, T, V(9.4, 2.6, 0)))[:2]
    return bg.image(), (fx, fy + oy)


CARDS['storm_hawk'] = (hawk_paint, HAWK_FORMS)


# ================================================================== 86 plains_bison: leading the stampede out of the dust
def bison_body(s, f, pose):
    """A bull bison: a huge hump over the shoulders, the back sloping to small lean hindquarters; dark shaggy wool over the front
    half, short lighter hair behind; a massive low head with a woolly cap and a long beard; two short horns curving out and up;
    small eyes; dark hooves; a thin tufted tail."""
    s.ell((5.0, 20.0, 0), (10.0, 10.0, 8.2), 'wool')                                 # the hump and shoulders in wool
    s.ell((8.0, 14.0, 0), (8.0, 8.0, 7.6), 'wool')
    s.ell((-8.0, 15.0, 0), (9.0, 6.6, 6.4), 'body')                                  # the lean hindquarters
    if f.get('crystals'):
        for (x, z) in ((2, 0), (6, 1.5), (-1, -1.4)): s.cone((x, 28.5, z), (x - 1.0, 33.5, z), 1.5, 0.25, 'crystals')
    s.tube([(-15.5, 17.5, 0), (-17.5, 13.0, 0.4), (-18.0, 9.0, 0.6)], [0.7, 0.6, 0.5], 'body', s.part())
    s.ell((-18.0, 8.0, 0.6), (1.2, 1.8, 1.2), 'wool', part=s.part())
    for key, (root, ft, lift) in pose['legs'].items():
        front = key[1] == 'f'; zs = 1 if key[0] == 'n' else -1
        r0 = V(root, 12.0 if front else 12.5, zs * 4.4); f0 = V(*ft) + V(0, 0, zs * 4.6)
        fn = foreleg if front else hindleg
        fn(s, r0, f0, 'wool' if front else 'body', (5.0, 5.0, 3.0) if front else (5.4, 4.8, 3.4), (2.8, 2.2, 1.6, 1.5), dl=-0.12 if zs < 0 else 0.0,
           lift=lift, hoof='hoof')
    g = s.group(); hp = s.part()
    s.ell((0, 0, 0), (5.0, 5.6, 5.4), 'face', part=hp)
    s.ell((3.4, -2.4, 0), (3.0, 3.0, 3.6), 'face', part=hp)
    s.ell((-0.6, 3.4, 0), (4.2, 3.0, 5.2), 'wool', part=s.part())                     # the woolly cap
    s.ell((1.4, -6.0, 0), (2.4, 3.6, 2.6), 'wool', part=s.part())                     # the long beard
    s.ball((5.8, -3.0, 0), 1.6, 'nose', part=hp)
    for zs in (1, -1):
        s.eye((3.0, 0.6, zs * 4.2), eye_stamp(C(*f['eye']), C('snow', 6) if f['eye'][0] == 'ink' else None, 1, 1))
        s.tube([(0.0, 3.0, zs * 4.4), (0.2, 4.0, zs * 7.4), (1.0, 7.2, zs * 8.2)], [1.4, 1.0, 0.4], 'horn', s.part())
    s.xform(rotZ(pose.get('head_pitch', -30)), (16.0, 12.0, 0), g)
    return dict(head=V(16.0, 12.0, 0))


def bison_paint(fi, f, W, H, oy, look):
    LK = SLOOK[slook(look, 'gold')] if look != 'base' and look != 'elem' else SLOOK['gold']
    mats = form_mats(f, dict(body=('body', 3), wool=('wool', 3), face=('face', 2), hoof=('hoof', 1), horn=('horn', 2), crystals=('crystals', 2)))
    mats['nose'] = ('ink', 1, 1)
    legs = {'nf': (12.0, (19.0, 0, 0), 0.0), 'ff': (12.0, (14.0, 0, 0), 0.7), 'nh': (-9.0, (-12.0, 0, 0), 0.0), 'fh': (-9.0, (-6.0, 0, 0), 0.5)}
    s = Sculpt(); g = s.group()
    info = bison_body(s, f, dict(head_pitch=-34, legs=legs))
    R = rot(heading(108)); T = V(0, 0, 0); s.xform(R, T, g)
    cam = fit_cam(s, (0, 14, 0), (24, 12, 112, 94), pitch=1, dist=150, anchor=(0.5, 0.9))
    hz = int(cam.horizon()) if cam.horizon() else 60
    backlit = look in ('base', 'elem', 'gilded')
    L = (0.2, 0.4, -0.9) if backlit else LK['L']
    img, inf = creature(s, cam, mats, L=L, amb=0.40, rim=rim_of(LK, look, f), rim_dir=(0.1, 0.8, -0.6), rim_thr=0.05, min_patch=4, eps=1.4,
                        bounce=((0, -0.4, 1), 0.18))
    # the herd breaking out of the dust behind, farther back and darker
    hs = Sculpt()
    for (at, hd) in ((V(-34, 0, -70), 116), (V(34, 0, -90), 100), (V(4, 0, -130), 104)):
        gg = hs.group(); bison_body(hs, f, dict(head_pitch=-34, legs=legs)); hs.xform(rot(heading(hd)), at, gg)
    himg, _ = creature(hs, cam, mats, L=L, amb=0.24, rim=None, min_patch=4, lines=False)
    bg = Bg(W, H, oy)
    m = steppe_land(bg, LK, hz)
    if backlit: glow_disc(bg, 70, hz - 4, [(26, 10, LK['sky'][-1][1]), (14, 7, C('fire', 5)), (8, 6, C('magic_gold', 4))])
    grass(bg, m, hz + 1, 220, LK['grass'], 21, 0.7, 2, 12, lean=0.5)
    # dust: a glowing cloud low behind the lead, the herd half inside it
    dust = (C('light_warm', 2), C('cloth_orange', 4), C('cloth_orange', 3)) if backlit else (LK['cloud'][0], LK['cloud'][1], LK['cloud'][2])
    cloud(bg, [(x, hz - 6 + (x % 3) * 2, 18, 12) for x in range(-6, 150, 20)], *dust, lit_dir=(0, -1), cut=0.3)
    bg.paste(himg, 0, 0)
    cloud(bg, [(x + 8, hz + 4, 16, 8) for x in range(-10, 150, 22)], *dust, lit_dir=(0, -1), cut=0.3)
    sh, ct = ground_shadow(s, cam, (-0.2, 0.6, 0.8), 0.0)
    bg.darken_m(sh | ct, 1)
    bg.paste(img, 0, 0)
    for q in ((19, 0, 4.6), (-12, 0, 4.6)):
        x, y = cam.project(to_world(R, T, V(*q)))[:2]
        bg.put(bg.ell(x - 4, y - 1, 4, 2.4), dust[1]); bg.put(bg.ell(x + 5, y - 2, 3, 2), dust[0])
    if look == 'elem': element_air(bg, f['name'], bg.all(), seed=127)
    if look == 'gilded': gold_motes(bg, bg.y < hz + 10, 16, 129)
    fx, fy = cam.project(to_world(R, T, info['head']))[:2]
    return bg.image(), (fx, fy + oy)


CARDS['plains_bison'] = (bison_paint, BISON_FORMS)


# ================================================================== 87 dust_devil: whirling through the abandoned camp, Enrage
def devil_paint(fi, f, W, H, oy, look):
    LK = SLOOK[slook(look, 'overcast')]
    mats = form_mats(f, dict(body=('body', 3), band=('band', 2), moss=('moss', 2)))
    s = Sculpt(); g = s.group()
    # a funnel on its point, widening upward in stacked turns that lean and wobble; pale bands; a ragged top
    for i in range(11):
        t = i / 10.0; y = 2.0 + t * 34.0; r = 1.2 + t * 11.0; off = math.sin(t * 5.0) * 2.2
        s.ell((off + t * 3.0, y, math.cos(t * 5.0) * 1.2), (r, 2.4 + t * 1.2, r * 0.9), 'body', R=rotZ(8 * math.sin(t * 6)),
              paint=[(lambda Pm, Nm, i=i: np.full(len(Pm), i % 2 == 1) & (Nm[:, 1] < 0.6), 'band')])
    for k in range(5):
        a = k * 1.3; s.cone((3.0 + math.cos(a) * 10, 37.5, math.sin(a) * 9), (3.0 + math.cos(a) * 13, 41.5 + (k % 2) * 2, math.sin(a) * 11), 2.2, 0.4, 'body')
    if f.get('moss'):
        for k in range(4): a = k * 1.6 + 0.4; s.ell((3 + math.cos(a) * 9, 36.5, math.sin(a) * 8), (2.4, 1.2, 2.2), 'moss')
    # two wispy dust arms trailing from its sides, joined to the funnel
    for zs in (1, -1):
        s.tube([(2 + zs * 6, 26, 2), (zs * 12, 24, 3), (zs * 17, 27, 2), (zs * 20, 31, 0)], [2.6, 1.9, 1.2, 0.5], 'body', s.part())
    # bright angry eyes under a slanted brow
    for xs in (1, -1):
        e = V(3.0 + xs * 3.0, 31.0, 9.5); ec = C(*f['eye'])
        s.eye(e, [(0, 0, ec), (1, 0, ec), (0, 1, shade(ec, -1)), (1, 1, ec)] + [(dx, -1 - (dx if xs > 0 else 1 - dx), shade(PAL.col(f['body'], 1), 0)) for dx in (0, 1)])
    s.xform(rotZ(-6), (0, 0, 0), g)
    cam = fit_cam(s, (0, 18, 0), (30, 8, 104, 92), pitch=-6, dist=150, anchor=(0.5, 0.9))
    hz = int(cam.horizon()) if cam.horizon() else 70
    img, inf = creature(s, cam, mats, L=LK['L'], amb=LK['amb'], rim=rim_of(LK, look, f), rim_dir=(0.7, 0.6, -0.3), rim_thr=0.3, min_patch=4, eps=0.6,
                        glow=())
    bg = Bg(W, H, oy)
    m = steppe_land(bg, LK, hz)
    # the camp: yurts, a pole of prayer flags whipping toward the spin
    yc = (C('cloth_white', 2), C('cloth_white', 1), C('cloth_red', 2), C('bark', 2)) if look != 'dusk' else (C('ground_crystal', 4), C('ground_crystal', 3), C('cloth_purple', 2), C('ink', 2))
    yurt(bg, 18, hz + 3, 26, yc); yurt(bg, 116, hz + 1, 18, yc)
    beam = bg.poly([(78, -40), (94, -40), (82, hz + 6), (64, hz + 6)])
    if look in ('base', 'elem'): bg.lighten(beam, 1)
    grass(bg, m, hz + 2, 220, LK['grass'], 23, 0.6, 2, 9, lean=-2.0)
    sh, ct = ground_shadow(s, cam, (0.2, 0.9, 0.3), 0.0)
    bg.darken_m(sh | ct, 1)
    bg.paste(img, 0, 0)
    # what it has picked up, flying round it along its spin: prayer flags on a string, a hat, a shirt off the line
    cx, cy = cam.project(V(3, 24, 0))[:2]
    flags = [C('cloth_red', 3), C('cloth_yellow', 3), C('cloth_blue', 3), C('cloth_green', 3), C('cloth_white', 3)]
    pts = [(cx - 34 + i * 5, cy - 18 + math.sin(i * 0.7) * 5 - i * 1.2) for i in range(9)]
    bg.line(pts, C('bark', 3))
    for i, (x, y) in enumerate(pts[1::2]):
        bg.put(bg.poly([(x, y), (x + 3, y + 0.5), (x + 1, y + 4)]), flags[i % len(flags)])
    hat = (cx + 30, cy - 4); bg.put(bg.ell(hat[0], hat[1], 5, 1.6), C('leather', 2)); bg.put(bg.ell(hat[0], hat[1] - 1.5, 2.6, 2), C('leather', 3))
    sh_ = (cx + 22, cy + 22); bg.put(bg.poly([(sh_[0] - 4, sh_[1]), (sh_[0] + 4, sh_[1] - 1), (sh_[0] + 3, sh_[1] + 6), (sh_[0] - 3, sh_[1] + 6)]), C('cloth_blue', 3))
    bg.put(bg.poly([(sh_[0] - 4, sh_[1]), (sh_[0] - 7, sh_[1] + 3), (sh_[0] - 4, sh_[1] + 3)]), C('cloth_blue', 2))
    fx_streaks(bg, 6, bg.ell(cx, cy, 44, 30) & ~bg.ell(cx, cy, 20, 26), LK['cloud'][0] if look != 'dusk' else C('cloth_pink', 3), (6, 12), 131, -0.15, 10)
    if look == 'elem': element_air(bg, f['name'], bg.all(), seed=133)
    if look == 'gilded': gold_motes(bg, bg.y < hz, 14, 135)
    fx, fy = cam.project(to_world(rotZ(-6), V(0, 0, 0), V(3.0, 31.0, 9.5)))[:2]
    return bg.image(), (fx, fy + oy)


CARDS['dust_devil'] = (devil_paint, DEVIL_FORMS)


# ================================================================== 88 stone_sentinel: stepping out of the Stone Ring, lightning on its fist
from art92_cr3_golems import SENTINEL_FORMS


def sentinel_body(s, f, pose):
    """A giant of rough standing stones: two upright slabs for legs, a slab for hips, a bigger slab chest, a long lintel across the
    top overhanging both ends as shoulders, arms of two long stones each with a heavy fist stone, a small upright head stone in the
    middle of the lintel with two glowing eyes, moss on the lintel and head. Light in every seam (the seams are drawn lit)."""
    moss = [(lambda Pm, Nm: Nm[:, 1] > 0.75, 'moss')]
    for zs, (foot, top) in ((1, pose['near']), (-1, pose['far'])):
        dl = 0.0 if zs == pose.get('near_side', 1) else -0.12
        box_between(s, V(foot[0], 0.0, zs * 4.6 + foot[1]), V(top[0], top[1], zs * 4.2), 6.0, 4.6, 'stone', dl=dl)
    s.box((0, 21.0, 0), (4.4, 2.4, 7.6), 'stone', R=rotY(3))
    s.box((0.4, 29.5, 0), (4.8, 5.6, 8.2), 'stone', R=rotY(-3))
    s.box((0.2, 37.4, 0), (3.6, 2.0, 15.0), 'stone', R=rotX(2), paint=moss)                 # the lintel shoulders
    s.box((0.8, 42.2, 0), (2.4, 3.0, 2.6), 'stone', paint=moss)                              # the head stone
    for zs in (1, -1): s.eye((3.3, 42.6, zs * 1.1), [(0, 0, C(*f['eye'])), (0, 1, C(*f['eye'])), (1, 0, shade(C(*f['eye']), 1))])
    if f.get('horns'):
        for zs in (1, -1): s.cone((0.6, 44.8, zs * 1.6), (-0.6, 48.6, zs * 2.8), 1.0, 0.25, 'horns')
    for zs, (el, wr) in ((1, pose['near_arm']), (-1, pose['far_arm'])):
        dl = 0.0 if zs == pose.get('near_side', 1) else -0.12
        sh = V(0.2, 36.0, zs * 13.0)
        box_between(s, sh, V(*el), 4.4, 4.0, 'stone', dl=dl)
        box_between(s, V(*el), V(*wr), 4.0, 3.8, 'stone', dl=dl)
        d_ = unit(V(*wr) - V(*el)); s.box(V(*wr) + d_ * 2.8, (3.6, 3.4, 3.6), 'stone', R=frame_from(d_), dl=dl)
    return {}


def sentinel_paint(fi, f, W, H, oy, look):
    LK = SLOOK[slook(look, 'night')]
    mats = form_mats(f, dict(stone=('stone', 3), moss=('moss', 2), horns=('horns', 2)))
    s = Sculpt(); g = s.group()
    sentinel_body(s, f, dict(near=((2.0, 0.0), (1.0, 18.6)), far=((-4.0, 0.0), (-1.0, 18.6)), near_side=1,
                             near_arm=((5.0, 44.0, 15.5), (6.0, 54.0, 13.0)), far_arm=((3.6, 26.0, -15.0), (6.4, 16.0, -14.0))))
    R = rot(heading(52), -2); T = V(0, 0, 0); s.xform(R, T, g)
    cam = fit_cam(s, (0, 26, 0), (10, 4, 92, 96), pitch=-10, dist=150, anchor=(0.4, 0.95))
    hz = int(cam.horizon()) if cam.horizon() else 80
    glowc = C(f['glow'], 3) if f['glow'] in ('petal_yellow', 'magic_green', 'magic_violet', 'petal_white') else C(f['glow'], 4)
    img, inf = creature(s, cam, mats, L=(0.5, 0.85, 0.3) if look in ('base', 'elem') else LK['L'], amb=0.26, rim=rim_of(LK, look, f) if look != 'base' else glowc,
                        rim_dir=(0.3, 0.9, -0.2), rim_thr=0.4, min_patch=4, eps=0.15, line_col=glowc)
    bg = Bg(W, H, oy)
    m = steppe_land(bg, LK, hz, hills=[(-10, hz - 4), (40, hz - 10), (80, hz - 18), (120, hz - 12), (144, hz - 8)])
    if look in ('base', 'dusk', 'elem'):
        stars(bg, 12, bg.y < hz - 40, [C('snow', 7), C('snow', 5)], 3, 9)
        cloud(bg, [(80, 6, 34, 12), (120, 2, 28, 12), (40, 0, 30, 10)], *LK['cloud'], lit_dir=(-0.5, 0.8))
    # the Stone Ring behind, on its hill: big uprights and lintels, one gap where it stood
    rc = LK['stone']
    for (x, w_, h_, lint) in ((96, 7, 34, True), (114, 6, 30, False), (126, 7, 36, True), (64, 6, 26, False), (48, 5, 22, True)):
        base = hz - 6 + (x - 80) * 0.06
        bg.put(bg.rect(x - w_ / 2, base - h_, x + w_ / 2, base + 6), rc[1]); bg.put(bg.rect(x - w_ / 2, base - h_, x - w_ / 2 + 2, base + 6), rc[0])
        if lint: bg.put(bg.rect(x - w_ / 2 - 3, base - h_ - 4, x + w_ / 2 + 9, base - h_), rc[0])
    grass(bg, m, hz + 1, 220, LK['grass'], 25, 0.6, 2, 9, lean=1.5)
    sh, ct = ground_shadow(s, cam, (0.3, 0.9, 0.3), 0.0)
    bg.darken_m(sh | ct, 1)
    bg.paste(img, 0, 0)
    # the lightning strikes its raised fist: the bolt from the clouds, sparks round the fist
    fx_, fy_ = cam.project(to_world(R, T, V(6.0, 58.0, 13.0)))[:2]
    if look in ('base', 'elem', 'dusk'):
        bolt(bg, [(fx_ + 30, -30), (fx_ + 18, fy_ - 30), (fx_ + 6, fy_ - 12), (fx_, fy_ - 2)], C('snow', 7), glowc, branch=((5, 10, -10),), seed=17)
        for (dx, dy) in ((-5, -2), (5, -3), (-3, 3), (6, 2), (0, -6)): bg.px(fx_ + dx, fy_ + dy, glowc)
    if look == 'elem': element_air(bg, f['name'], bg.all(), seed=137)
    if look == 'gilded': gold_motes(bg, bg.y < hz, 14, 139)
    ex, ey = cam.project(to_world(R, T, V(3.3, 42.6, 0)))[:2]
    return bg.image(), (ex, ey + oy)


CARDS['stone_sentinel'] = (sentinel_paint, SENTINEL_FORMS)
