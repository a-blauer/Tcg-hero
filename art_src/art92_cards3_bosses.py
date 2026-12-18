# 0.92.0 (cards3): the Drylands' three bosses' card pictures (CARD_ART_BRIEFS.md F 115, 123, 124).
import math
import numpy as np
from art92_cards3_bodies import *
from art92_cards3_scene import *
from art92_cards3_dunes import DLOOK, dlook, desert_ground, ground_mat
from art92_cards3_steppe import SLOOK, slook, steppe_land
from art92_cards3_barrens import BLOOK, blook, calm_foot
from art92_cr3_boss_colossus import COLOSSUS_FORMS as PHARAOH_FORMS
from art92_cr3_boss_sentinel import SENTINEL_FORMS as CENTAUR_FORMS
from art92_cr3_boss_walker import WALKER_FORMS

CARDS = {}


def rim_of(LK, look, f):
    return ELEMENT_AIR[f['name']]['rim'] if look == 'elem' else LK['rim']


# ================================================================== 115 boss_desert: The Buried Colossus heaves up out of the dune
def pharaoh(s, f):
    """A sandstone king, waist up out of a rippled dune: coursed blocks, a gold-and-turquoise collar, a scarab on the chest, a striped
    headcloth with two lappets, a gold cobra on the brow, a false beard; the near arm whole with a gold bracer and a block fist; the far
    arm broken at the elbow."""
    course = [(lambda Pm, Nm: np.mod(Pm[:, 1], 5.0) < 0.55, 'seam')]
    s.ell((0, 16, 0), (9.0, 14.0, 14.0), 'stone', paint=course)                          # chest and belly
    s.box((0, 4, 0), (8.6, 4.0, 12.0), 'stone', paint=course)
    s.ell((2.0, 29.5, 0), (8.4, 2.6, 14.0), 'gold', paint=[(lambda Pm, Nm: np.mod(np.hypot(Pm[:, 0] - 2.0, Pm[:, 2]) , 3.2) < 1.1, 'jewel')])
    sc = s.part(); s.ell((8.4, 21.0, 0), (1.4, 2.6, 2.0), 'jewel', part=sc)              # the scarab, its gold wings
    for zs in (1, -1): s.ell((8.0, 21.6, zs * 3.0), (0.8, 1.6, 2.6), 'gold', part=sc, R=rotX(zs * 30))
    # the head: a face block under a striped headcloth that falls in two lappets over the shoulders
    hd = s.part()
    s.box((1.2, 38.0, 0), (5.2, 6.0, 5.2), 'stone', part=hd)
    stripe = [(lambda Pm, Nm: np.mod(Pm[:, 1], 2.4) < 1.0, 'stripe')]
    s.box((-0.6, 42.4, 0), (5.6, 3.0, 6.6), 'cloth', R=rotZ(-6), paint=stripe)
    for zs in (1, -1): s.box((3.4, 33.2, zs * 6.6), (1.6, 5.0, 1.6), 'cloth', R=rotX(zs * 6), paint=stripe)
    s.box((-3.6, 36.0, 0), (2.0, 6.0, 6.0), 'cloth', paint=stripe)
    s.box((6.8, 31.2, 0), (0.9, 2.6, 0.9), 'gold')                                       # the false beard
    s.tube([(6.4, 44.0, 0), (7.4, 46.2, 0), (8.0, 45.4, 0)], [0.8, 0.7, 0.6], 'gold', s.part())     # the gold cobra on the brow
    s.eye((6.5, 39.4, -2.2), [(0, 0, C(*f['eye'])), (1, 0, C(*f['eye_hi'])), (0, 1, C(*f['eye'])), (1, 1, C(*f['eye']))])   # the lit eye
    s.eye((6.5, 39.4, 2.2), [(0, 0, C('ink', 1)), (1, 0, C('ink', 1)), (1, -1, C('ink', 2)), (2, -2, C('ink', 2)), (0, 1, C('ink', 2))])  # the dark, cracked one
    if f.get('horns'):
        for zs in (1, -1): s.cone((-1.0, 45.0, zs * 3.6), (-3.0, 50.0, zs * 5.0), 1.2, 0.3, 'gold')
    # the near arm (toward us, -z): shoulder, elbow, a gold bracer, the block fist slamming down on the dune
    sh = V(0.0, 30.0, -15.0); el = V(9.0, 17.0, -20.0); wr = V(22.0, 6.5, -19.0)
    s.ell(sh, (5.0, 5.0, 4.6), 'stone')
    box_between(s, sh, el, 7.0, 6.6, 'stone'); box_between(s, el, wr, 6.4, 6.2, 'stone')
    box_between(s, lerp(el, wr, 0.55), lerp(el, wr, 0.8), 7.4, 7.0, 'gold')
    s.box(wr + V(2.6, -2.4, 0), (4.4, 4.4, 4.4), 'stone', R=rotZ(-20))
    # the far arm, broken off at the elbow: a clean stone break
    sh2 = V(-1.0, 30.0, 15.0); el2 = V(5.0, 17.0, 19.0)
    s.ell(sh2, (5.0, 5.0, 4.6), 'stone', dl=-0.12); box_between(s, sh2, el2, 7.0, 6.6, 'stone', dl=-0.12)
    return dict(fist=wr + V(2.6, -4.6, 0), stump=el2 + V(0.6, -1.0, 0))


def pharaoh_paint(fi, f, W, H, oy, look):
    LK = DLOOK[dlook(look, 'noon')]
    mats = form_mats(f, dict(stone=('stone', 3), gold=('gold', 3), jewel=('jewel', 2), stripe=('stripe', 2), dune=('dune', 3)))
    mats['seam'] = (f['stone'], f.get('first') or 1, 1); mats['cloth'] = mats['gold']
    s = Sculpt(); g = s.group()
    info = pharaoh(s, f)
    R = rot(heading(128), 4); T = V(0, 4.0, 0); s.xform(R, T, g)
    for d in s.P: d['tag'] = 'king'
    # the dune it rises from: heaped round its waist, sand running off its shoulders
    s.ell((0, -2, 0), (46, 10.5, 36), 'dune', clip=((0, -1, 0), 0.0), paint=[(lambda Pm, Nm: np.mod(Pm[:, 0] * 0.4 + Pm[:, 2] * 0.3, 5.0) < 0.7, 'dune_rip')])
    mats['dune_rip'] = (f['dune'], max(1, (f.get('dune_first') or 2) - 1), 1)
    cam = fit_cam(s, (0, 26, 0), (34, 4, 140, 100), pitch=-10, dist=150, anchor=(0.6, 0.8), only=('king',))
    hz = int(cam.horizon()) if cam.horizon() else 70
    L = (-0.75, 0.55, 0.40) if dlook(look, 'noon') == 'noon' else LK['L']
    img, inf = creature(s, cam, mats, L=L, amb=0.28, rim=rim_of(LK, look, f), rim_dir=(0.8, 0.5, -0.3), rim_thr=0.45, min_patch=4, eps=0.6,
                        spec=('gold', 'jewel'), spec_thr=0.95)
    bg = Bg(W, H, oy)
    sky(bg, [(hz + d, c) for d, c in LK['sky']], 0.6, 100)
    # the collapsed courtyard round it: broken walls of coursed blocks, sand pouring from their tops
    st = LK['stone']
    for (x0, x1, top) in ((-6, 30, hz - 46), (110, 140, hz - 30), (30, 52, hz - 22)):
        w_ = bg.rect(x0, top, x1, hz + 10); bg.put(w_, st[1]); bg.put(w_ & (bg.x < x0 + 4), st[0])
        for yy in range(int(top + 6), int(hz + 10), 8): bg.put(w_ & (bg.y >= yy) & (bg.y < yy + 1), st[2])
        for xx in range(int(x0) + 3, int(x1), 9): bg.put(w_ & bg.rect(xx, top, xx + 1, hz + 10) & (np.mod(bg.y - top, 16) < 8), st[2])
        bg.put(bg.rect(x0 + 2, top - 3, x0 + 9, top), st[0])
        stream(bg, x1 - 3, top + 1, hz + 10, [LK['haze'], LK['near'][0]], 0.4, int(x0 + 300), 2)
    land(bg, [(-10, hz + 4), (144, hz + 6)], LK['near'][1])
    bg.paste(img, 0, 0)
    # sand pouring out of the broken arm, and bursting up where the fist lands
    sx, sy = cam.project(to_world(R, T, info['stump']))[:2]
    stream(bg, sx, sy, sy + 30, [LK['haze'], LK['near'][0], LK['near'][1]], 0.5, 7, 2)
    fx_, fy_ = cam.project(to_world(R, T, info['fist']))[:2]
    for (dx, dy, r_) in ((-8, -2, 4), (7, -3, 3.4), (-3, -7, 3.0), (3, -9, 2.2), (-11, -6, 2.4)):
        bg.put(bg.ell(fx_ + dx, fy_ + dy, r_ * 1.2, r_), LK['near'][0]); bg.put(bg.ell(fx_ + dx - 0.8, fy_ + dy - 0.8, r_ * 0.7, r_ * 0.6), LK['haze'])
    calm_foot(bg, LK['near'][1], LK['near'][2])
    if look == 'elem': element_air(bg, f['name'], bg.all(), seed=181)
    if look == 'gilded': gold_motes(bg, bg.y < hz, 16, 183)
    ex, ey = cam.project(to_world(R, T, V(6.5, 39.4, -2.2)))[:2]
    return bg.image(), (ex, ey + oy)


CARDS['boss_desert'] = (pharaoh_paint, PHARAOH_FORMS)


# ================================================================== 123 boss_steppe: The Storm Sentinel rears and levels its lance
def centaur(s, f):
    """A stone horse-lord in bronze: a horse's barrel on four legs with big hooves (rearing: the weight on the hind legs), a blue
    bronze-edged saddle-cloth, a storm cloud for a tail; a man's torso with a bronze breastplate (a bright disc) and shoulder plates;
    a round shield on the far arm; a lance longer than itself; a cheek-plated helm with one bright slit and two long ridged horns."""
    g = s.group()
    cloth = [(lambda Pm, Nm: (Pm[:, 1] > 25.5) & (np.abs(Pm[:, 0]) < 7.5), 'cloth'), (lambda Pm, Nm: (Pm[:, 1] > 24.5) & (Pm[:, 1] <= 25.5) & (np.abs(Pm[:, 0]) < 8.2), 'bronze')]
    s.ell((0, 23, 0), (14.0, 6.8, 6.4), 'stone', paint=cloth)
    s.ell((10.0, 24.5, 0), (5.6, 7.0, 6.0), 'stone')
    s.ell((-10.0, 23.0, 0), (5.4, 6.6, 6.2), 'stone')
    for zs, lift, ft in ((1, 0.9, (16.0, 14.0, 5.0)), (-1, 0.6, (17.0, 17.0, -5.0))):     # forelegs raised and folded
        foreleg(s, V(10.0, 19.0, zs * 4.0), V(*ft), 'stone', (5.6, 6.4, 4.6), (2.8, 2.2, 1.8, 1.6), dl=-0.12 if zs < 0 else 0.0, lift=lift, hoof='hoof')
    for c_ in ((-14, 25, 0, 3.6), (-17, 21, 1.5, 3.2), (-16, 17, -1.0, 3.0), (-19, 14, 0.5, 2.6), (-12.5, 21.5, -2.0, 2.8)):
        s.ball(c_[:3], c_[3], 'cloud')                                                    # the storm-cloud tail, joined to the rump
    # the rider's torso rising from the horse's chest
    tp = s.part()
    s.ell((12.0, 33.0, 0), (5.2, 5.0, 5.6), 'stone', part=tp)
    s.ell((12.0, 37.0, 0), (4.8, 7.0, 5.6), 'bronze', part=tp)
    s.ell((16.6, 38.0, 0), (0.8, 2.2, 2.2), 'light', part=s.part())                      # the bright disc
    for zs in (1, -1): s.ell((12.0, 43.0, zs * 5.6), (3.2, 2.4, 3.0), 'bronze', part=s.part())
    hp = s.part(); s.ell((13.0, 48.5, 0), (3.6, 4.0, 3.4), 'bronze', part=hp)
    s.box((16.0, 48.6, 0), (0.6, 0.6, 2.2), 'light', part=s.part())                     # the bright slit
    for zs in (1, -1):
        pts = [V(11.6 - 6 * t - 3 * t * t, 51.5 + 8 * t - 3 * t * t * t, zs * (2.2 + 2.6 * t)) for t in np.linspace(0, 1, 8)]
        s.tube(pts, [1.3, 1.1, 0.9, 0.8, 0.6, 0.5, 0.4, 0.3], 'horn', s.part(), paint=[(lambda Pm, Nm: np.mod(Pm[:, 1], 1.8) < 0.5, 'stone')])
    # the far arm with its round shield; the near arm holding the lance level at us
    s.tube([(12.0, 43.0, 6.0), (13.0, 37.0, 9.0), (16.0, 36.0, 9.4)], [1.8, 1.6, 1.5], 'stone', s.part(), dl=-0.12)
    s.ell((17.4, 37.0, 10.6), (5.6, 5.6, 1.0), 'bronze', part=s.part(), R=rotY(-60), paint=[(lambda Pm, Nm: np.hypot(Pm[:, 0] - 17.4, Pm[:, 1] - 37.0) < 3.0, 'cloth')])
    s.tube([(12.0, 43.0, -6.0), (15.0, 37.0, -8.0), (19.0, 37.4, -6.4)], [1.8, 1.6, 1.5], 'stone', s.part())
    lance_a = V(-6.0, 46.0, -5.0); lance_b = V(46.0, 22.0, -9.0)
    s.tube([lance_a, lance_b], [0.8, 0.8], 'hoof', s.part())
    s.cone(lance_b, lance_b + unit(lance_b - lance_a) * 6.0, 1.6, 0.2, 'bronze')
    s.ball(lance_b - unit(lance_b - lance_a) * 1.0, 1.4, 'hoof')                        # the black horsehair tuft
    # all of it rears back on the hind legs: turned about the hips
    Rr = rotZ(16); piv = V(-11.0, 17.0, 0); s.xform(Rr, piv - Rr @ piv, g)
    for zs in (1, -1):                                                                    # the hind legs planted, taking the weight
        hindleg(s, Rr @ (V(-11.0, 18.0, zs * 4.2) - piv) + piv, V(-8.0 + (2.0 if zs > 0 else -2.0), 0.0, zs * 4.6), 'stone', (8.6, 8.6, 6.0),
                (4.4, 2.8, 2.0, 1.8), dl=-0.12 if zs < 0 else 0.0, hoof='hoof')
    T_ = lambda p: Rr @ (V(*p) - piv) + piv
    return dict(tip=T_(lance_b + unit(lance_b - lance_a) * 6.0), head=T_(V(13.0, 48.5, 0)), lance=(T_(lance_a), T_(lance_b)))


def centaur_paint(fi, f, W, H, oy, look):
    LK = SLOOK[slook(look, 'storm')]
    mats = form_mats(f, dict(stone=('stone', 3), bronze=('bronze', 3), cloth=('cloth', 2), cloud=('cloud', 3), light=('light', 2), horn=('horn', 3), hoof=('hoof', 1)))
    s = Sculpt(); g = s.group()
    info = centaur(s, f)
    R = rot(heading(128)); T = V(0, 0, 0); s.xform(R, T, g)
    cam = fit_cam(s, (0, 26, 0), (6, 10, 128, 96), pitch=-10, dist=150, anchor=(0.7, 0.9))
    hz = int(cam.horizon()) if cam.horizon() else 84
    glowc = C(f['light'], 3) if f['light'] != 'petal_yellow' else C('petal_yellow', 3)
    img, inf = creature(s, cam, mats, L=(-0.5, 0.6, 0.6) if look in ('base', 'elem') else LK['L'], amb=0.28, rim=rim_of(LK, look, f) if look != 'base' else C('snow', 7),
                        rim_dir=(-0.6, 0.6, -0.4), rim_thr=0.3, min_patch=4, eps=0.8, glow=('light',), spec=('bronze',), spec_thr=0.95)
    bg = Bg(W, H, oy)
    m = steppe_land(bg, LK, hz, hills=[(-10, hz - 4), (30, hz - 16), (70, hz - 22), (110, hz - 12), (144, hz - 8)])
    for (x, h_) in ((26, 34), (34, 24), (120, 28)):                                            # the spires of the Burn
        bg.put(bg.poly([(x - 4, hz - 10), (x - 1, hz - 10 - h_), (x + 1, hz - 10 - h_ + 3), (x + 4, hz - 10)]), LK['far'])
    cloud(bg, [(20, -6, 30, 14), (64, -10, 34, 16), (112, -4, 30, 14), (40, 12, 24, 9), (96, 14, 26, 9)], *LK['cloud'], lit_dir=(-0.3, -0.9), cut=0.3)
    grass(bg, m, hz + 1, 116, LK['grass'], 31, 0.6, 2, 9, lean=1.5)
    sh, ct = ground_shadow(s, cam, (0.3, 0.9, 0.3), 0.0)
    bg.darken_m(sh | ct, 1)
    bg.paste(img, 0, 0)
    # lightning forking off the lance tip and crawling down the shaft
    la, lb = info['lance']; tip = cam.project(to_world(R, T, info['tip']))[:2]; a_ = cam.project(to_world(R, T, lerp(la, lb, 0.4)))[:2]
    core = C('snow', 7) if f['name'] != 'Bloom' else C('magic_green', 4)
    bolt(bg, [a_, ((a_[0] + tip[0]) / 2, (a_[1] + tip[1]) / 2 - 2), tip], core, glowc, seed=19, jag=1.4)
    bolt(bg, [tip, (tip[0] - 10, tip[1] + 8), (tip[0] - 16, tip[1] + 22)], core, glowc, branch=((2, -8, 6),), seed=23)
    calm_foot(bg, LK['ground'], shade(LK['ground'], 1))
    if look == 'elem': element_air(bg, f['name'], bg.all(), seed=185)
    if look == 'gilded': gold_motes(bg, bg.y < hz, 16, 187)
    ex, ey = cam.project(to_world(R, T, info['head']))[:2]
    return bg.image(), (ex, ey + oy)


CARDS['boss_steppe'] = (centaur_paint, CENTAUR_FORMS)


# ================================================================== 124 boss_barrens: The Ossuary Walker strides over the bone field
def walker(s, f):
    """A four-legged walking frame of giant bones: a boat-long ribcage (a knobbed spine, seven pairs of ribs, a violet glow and a heap of
    small clean skulls inside); four stilt legs of two long bones each, the knees high above the spine, three-fingered bone feet; a
    horned beast skull at the front with lit sockets and a dropping jaw; a small steep-roofed shrine with a lit window on its back; an
    iron lantern swinging under the breastbone; a spine tail ending in a knob."""
    for i in range(12): s.ball((16.0 - i * 2.8, 36.0 - abs(i - 5) * 0.25, 0), 1.8, 'bone')          # the knobbed spine
    s.ell((0, 30.0, 0), (12.0, 4.2, 4.0), 'glow')                                                # the violet glow inside
    for (x, z) in ((-4, 1.6), (0, -1.0), (4, 1.0), (-1, 1.4)): s.ball((x, 27.6, z), 1.6, 'bone')   # small skulls in a heap
    for zs in (1, -1):
        for i in range(7):                                                                         # seven pairs of ribs
            x = 13.0 - i * 3.6; d_ = 7.0 - abs(i - 3) * 0.5
            s.tube([(x, 36.0, zs * 0.8), (x - 0.4, 34.6, zs * d_), (x - 0.8, 28.0, zs * (d_ + 0.4)), (x - 0.6, 24.6, zs * 1.6)], [0.9, 0.9, 0.8, 0.6], 'bone', s.part())
    s.tube([(-18, 35.0, 0), (-26, 31.0, 0), (-32, 26.0, 0)], [1.4, 1.1, 0.8], 'bone', s.part()); s.ball((-32.6, 25.2, 0), 2.0, 'bone')   # the spine tail
    # four stilt legs: hip at the spine, the knee high above it, the long shin down to a three-fingered foot; one leg lifted
    legs = {'nf': ((12.0, 34.0, 5.0), (18.0, 50.0, 9.0), (26.0, 0.0, 12.0), 0.0), 'ff': ((12.0, 34.0, -5.0), (16.0, 50.0, -10.0), (22.0, 9.0, -13.0), 1.0),
            'nh': ((-12.0, 34.0, 5.0), (-16.0, 50.0, 9.0), (-22.0, 0.0, 12.0), 0.0), 'fh': ((-12.0, 34.0, -5.0), (-18.0, 50.0, -10.0), (-26.0, 0.0, -12.0), 0.0)}
    feet = []
    for key, (hp, kn, ft, up) in legs.items():
        dl = -0.12 if key[0] == 'f' else 0.0
        bone(s, V(*hp), V(*kn), 1.4, 'bone', dl=dl); s.ball(V(*kn), 2.4, 'bone', dl=dl); bone(s, V(*kn), V(*ft) + V(0, 1.2, 0), 1.2, 'bone', dl=dl)
        for a in (-0.5, 0, 0.5):
            s.tube([V(*ft) + V(0, 1.2, 0), V(*ft) + V(3.0 * math.cos(a), 0.2 - up * 1.5, 3.0 * math.sin(a))], [0.8, 0.4], 'bone', s.part(), dl=dl)
        feet.append(V(*ft))
    # the horned skull at the front, jaw dropping, sockets lit
    hg = s.group(); hp_ = s.part()
    s.ell((0, 0, 0), (5.2, 4.2, 4.6), 'bone', part=hp_); s.ell((5.0, -1.4, 0), (4.0, 2.6, 3.2), 'bone', part=hp_)
    jw = s.part(); s.ell((4.2, -5.2, 0), (4.2, 1.2, 2.8), 'bone', part=jw, R=rotZ(-18))
    for zs in (1, -1):
        s.tube([(-1.0, 3.0, zs * 3.0), (-2.0, 6.0, zs * 7.0), (1.0, 9.6, zs * 9.0), (3.0, 10.4, zs * 8.0)], [1.6, 1.2, 0.8, 0.3], 'horn', s.part())
        s.eye((3.6, 1.0, zs * 2.8), [(0, 0, C(f['glow'], 4)), (1, 0, C(f['glow'], 4)), (0, 1, C(f['glow'], 3)), (1, 1, C(f['glow'], 3))])
    s.xform(rotZ(-12), (21.0, 33.0, 0), hg)
    # the shrine on its back: a box under a steep roof, a lit window
    s.box((-2.0, 41.4, 0), (4.0, 3.8, 3.6), 'iron'); s.box((-2.0, 47.0, 1.8), (4.6, 0.6, 2.8), 'dark', R=rotX(40)); s.box((-2.0, 47.0, -1.8), (4.6, 0.6, 2.8), 'dark', R=rotX(-40))
    s.eye((2.1, 41.8, 0), [(0, 0, C('light_warm', 1)), (1, 0, C('light_warm', 2)), (0, 1, C('light_warm', 2)), (1, 1, C('fire', 4)), (0, 2, C('fire', 4)), (1, 2, C('fire', 4))])
    # the lantern swinging on its chain under the breastbone
    s.line([(10.0, 24.6, 0), (12.0, 18.6, 0)], C('iron', 1)); s.box((12.4, 16.4, 0), (1.6, 2.2, 1.6), 'iron')
    s.eye((14.1, 16.6, 0), [(0, 0, C('light_warm', 2)), (0, 1, C('fire', 4))])
    return dict(feet=feet, head=V(21.0, 33.0, 0))


def walker_paint(fi, f, W, H, oy, look):
    LK = BLOOK[blook(look, 'dusk')] if look not in ('base', 'elem') else BLOOK['dusk']
    mats = form_mats(f, dict(bone=('bone', 3), glow=('glow', 2), iron=('iron', 2), horn=('horn', 3), dark=('dark', 2)))
    s = Sculpt(); g = s.group()
    info = walker(s, f)
    R = rot(heading(150)); T = V(0, 0, 0); s.xform(R, T, g)
    cam = fit_cam(s, (0, 26, 0), (24, 6, 132, 96), pitch=-8, dist=170, anchor=(0.6, 0.9))
    hz = int(cam.horizon()) if cam.horizon() else 84
    img, inf = creature(s, cam, mats, L=LK['L'], amb=0.32, rim=rim_of(LK, look, f), rim_dir=(0.7, 0.5, -0.5), rim_thr=0.15, min_patch=3, eps=0.8, glow=('glow',))
    bg = Bg(W, H, oy)
    sky(bg, [(hz + d, c) for d, c in LK['sky']], 0.8, 110)
    # the Ossuary courtyard: walls of stacked bones, skulls along their tops
    wc = (LK['mesa'][1], LK['mesa'][2], LK['bone'][1])
    for (x0, x1, top) in ((-6, 46, hz - 34), (96, 140, hz - 40)):
        w_ = bg.rect(x0, top, x1, hz + 6); bg.put(w_, wc[0])
        for j, yy in enumerate(range(int(top + 3), int(hz + 6), 4)):
            for xx in range(int(x0) + (j % 2) * 3, int(x1), 6): bg.put(bg.ell(xx + 2.5, yy, 2.6, 1.3) & w_, wc[1] if (xx + j) % 3 else wc[0])
        for xx in range(int(x0) + 2, int(x1), 7): bg.put(bg.ell(xx, top - 1, 2.4, 2.2), wc[1]); bg.px(xx - 1, top - 1, shade(wc[1], 2)); bg.px(xx + 1, top - 1, shade(wc[1], 2))
    m, ys = land(bg, [(-10, hz + 2), (144, hz + 3)], LK['ground'][0])
    for i in range(18):                                                                      # the bone field
        x = (i * 37) % 134; y = hz + 6 + (i * 13) % 22; bg.line([(x, y), (x + 5, y - 1)], LK['bone'][1]); bg.px(x - 1, y, LK['bone'][0]); bg.px(x + 6, y - 1, LK['bone'][0])
    sh, ct = ground_shadow(s, cam, (0.2, 0.9, 0.4), 0.0)
    bg.darken_m(sh | ct, 1)
    bg.paste(img, 0, 0)
    calm_foot(bg, LK['ground'][1], LK['ground'][2])
    if look == 'elem': element_air(bg, f['name'], bg.all(), seed=189)
    if look == 'gilded': gold_motes(bg, bg.y < hz, 16, 191)
    ex, ey = cam.project(to_world(R, T, info['head']))[:2]
    return bg.image(), (ex, ey + oy)


CARDS['boss_barrens'] = (walker_paint, WALKER_FORMS)
