# 0.92.2 new card pictures, batch A: Fern Raptor, Rib Stalker, Puff Moth, Veil Toad, Dune Scorpion, Bone Beetle.
import math
import numpy as np
from art93_kit import *          # noqa: F401,F403
from art93_scenes import *       # noqa: F401,F403

INK = C('ink', 0); WHITE = C('petal_white', 4)


def eye_px(px, x, y, f, big=False, default=('petal_yellow', 2)):
    iris = C(*f['eye']) if f.get('eye') and f['eye'][0] != 'ink' else C(*default)
    from art93_kit import STYLE
    if STYLE.get('eyes'):
        # 0.92.5: a readable eye at card size: a dark rim, the iris, a pupil and a white catchlight toward the light
        if big: px.stamp(x - 1, y - 1, ['.kkk.', 'kwyyk', 'kyppk', '.kkk.'], {'k': INK, 'y': iris, 'w': WHITE, 'p': INK})
        else: px.stamp(x - 1, y, ['.kkk', 'kwyk', '.kk.'], {'k': INK, 'y': iris, 'w': WHITE})
    elif big: px.stamp(x, y, ['.kk.', 'kywk', 'kyyk', '.kk.'], {'k': INK, 'y': iris, 'w': WHITE})
    else: px.stamp(x, y, ['kkk', 'kyw', '.k.'], {'k': INK, 'y': iris, 'w': WHITE})


# ===================================================================== Fern Raptor: springing out of the ferns, claws first
def raptor_draw(f, rim):
    place(rot=-6, cx=64, cy=52, k=1.0, dx=0, dy=2)
    pt = Painter(rim_col=rim, seed=31)
    body = R(f, 'body', main=True); bel = R(f, 'belly'); st = R(f, 'stripe'); fr = R(f, 'frond', -2); cl = R(f, 'claw', 0)
    stripes = lambda xs, y0, y1: [(poly([(x - 1.5, y0), (x + 1.5, y0), (x - 0.5, y1), (x - 3.5, y1)]), st, 0.2) for x in xs]
    # far leg pushing off behind, far arm
    pt.add(limb([(46, 54), (38, 64), (30, 73), (22, 80)], [12, 7, 4, 3.5]), body, bias=-0.15, fur=0.05, flow=200)
    pt.add(limb([(22, 80), (14, 83)], [3.5, 2.5]), body, bias=-0.15)
    pt.add(limb([(70, 46), (78, 52), (84, 50)], [4, 3, 2.5]), body, bias=-0.15)
    # the long stiff tail, held out for balance
    pt.add(limb([(46, 50), (32, 52), (18, 56), (4, 62)], [13, 9, 5, 2]), body, fur=0.04, flow=190,
           marks=stripes([14, 24, 34], 50, 58) + [(blob([(4, 62), (20, 58), (36, 55), (46, 56), (36, 60), (18, 62)]), bel, 0.1, 0.06)])
    # body
    pt.add(blob([(40, 48), (50, 42), (64, 38), (74, 38), (80, 44), (78, 52), (66, 58), (52, 58), (42, 55)]), body, fur=0.06, flow=180,
           thick=9, marks=stripes([48, 56, 64, 72], 38, 48) + [(blob([(80, 46), (77, 54), (64, 59), (50, 58), (58, 53), (72, 50)]), bel, 0.2, 0.1)])
    # near leg: tucked up for the strike, the sickle claw raised
    pt.add(blob([(46, 47), (58, 46), (64, 56), (60, 64), (50, 62), (44, 55)]), body, fur=0.06, flow=200, thick=8,
           marks=stripes([50, 57], 46, 56))
    pt.add(limb([(58, 60), (66, 68), (62, 78), (70, 84)], [8, 5, 3.5, 3]), body, seam='all')
    pt.add(limb([(70, 84), (78, 85)], [3, 2.2]), body)
    # neck in an S, the head forward, jaws open
    pt.add(limb([(74, 42), (82, 34), (86, 26), (90, 21)], [12, 9, 7.5, 7]), body, seam=False, cast=False, fur=0.04, flow=240,
           marks=[(blob([(80, 46), (86, 36), (91, 26), (94, 28), (88, 40), (82, 48)]), bel, 0.0, 0.1)] + stripes([80, 85], 26, 34))
    pt.add(blob([(88, 23), (96, 26.5), (106, 28.5), (110, 30), (106, 32), (96, 31), (89, 28)]), body, thick=2.6)          # lower jaw
    pt.add(blob([(84, 20), (89, 15), (96, 14), (104, 16), (114, 19.5), (114, 22.5), (104, 23.5), (94, 24.5), (87, 25)]), body, thick=4.5,
           marks=[(blob([(92, 23), (104, 23), (114, 22), (112, 24.5), (100, 25.5), (92, 25.5)]), bel, 0.0)])
    # the fern crest: fronds of leaflets down the back of the head and neck
    for i, (x, y, a, L) in enumerate([(88, 15, -150, 9), (85, 18, -165, 10), (82, 23, -175, 9), (80, 29, 170, 8), (78, 35, 160, 7),
                                      (90, 13, -125, 7)]):
        r = math.radians(a); tip = (x + L * math.cos(r), y + L * math.sin(r))
        m = limb([(x, y), ((x + tip[0]) / 2, (y + tip[1]) / 2 - 1.5), tip], [3.2, 2.6, 0.8])
        for k in range(1, 4):
            t = k / 4.0; cx_, cy_ = x + (tip[0] - x) * t, y + (tip[1] - y) * t
            m |= ell(cx_ - 1.2 * math.sin(r), cy_ - 2.4, 1.4, 1.0, a + 60)
        pt.add(m, fr, thick=1.4, seam=False, cast=False, bias=0.05)
    # near arm with hooked claws
    pt.add(limb([(76, 46), (84, 52), (90, 50)], [4.5, 3.2, 2.6]), body, seam='all')
    img = pt.render(); px = Px(img)
    eye_px(px, 96, 16.5, f)
    for x in range(95, 113, 3):                                                       # teeth
        px.dot(x, 24, WHITE); px.dot(x + 1, 26.5, WHITE)
    px.stamp(103, 24.5, ['.mmmm', 'mmmmmm', '.mm...'], {'m': C('berry', 0)})
    for (x, y) in [(91, 51), (79, 86), (15, 84)]:
        px.stamp(x, y - 1, ['cc', '.c'], {'c': cl[-1]})
    px.stamp(68, 79, ['.c', 'cc', 'c.'], {'c': cl[-1]})                                 # the raised sickle claw
    extras(px, f, spine=[(52, 39), (60, 37), (68, 36)], head=(92, 15))
    place()
    return px.img()


def fern_fg(s, f, mood):
    """Fern fronds in the foreground corners."""
    pt = Painter(seed=8, key=(-0.4, -0.78, 0.48))
    lf = ramp('leaf', None) if mood not in ('night', 'dusk') else ramp('leaf_dark', None)
    for (bx, by, a, L) in [(4, 104, -60, 26), (14, 106, -80, 22), (-2, 96, -35, 20), (122, 106, -110, 24), (132, 100, -140, 20)]:
        r = math.radians(a); tip = (bx + L * math.cos(r), by + L * math.sin(r))
        m = limb([(bx, by), ((bx + tip[0]) / 2 + 2, (by + tip[1]) / 2), tip], [2, 1.5, 0.8])
        for k in range(1, 8):
            t = k / 8.0; cx_, cy_ = bx + (tip[0] - bx) * t, by + (tip[1] - by) * t; w = 5 * (1 - t) + 1.5
            m |= ell(cx_ + w * 0.6, cy_ + 0.8, w, 1.3, a + 70) | ell(cx_ - w * 0.6, cy_ - 0.8, w, 1.3, a - 70)
        pt.add(m, lf, thick=1.5, seam=False)
    s.over(pt.render())


def fern_raptor(fi, f):
    return card(f, 'forest', raptor_draw, (96, 18), glow=(62, 46, 40), horizon_y=66, shadow=(58, 90, 30, 3.5), fg=fern_fg,
                avoid=lambda x, y: 84 < x < 116 and 10 < y < 32)


# ===================================================================== Rib Stalker: crouched to spring, wearing its kills
def stalker_draw(f, rim):
    place(rot=0, cx=64, cy=52, k=1.0, dx=0, dy=0)
    pt = Painter(rim_col=rim, seed=33)
    hide = R(f, 'hide', main=True); bel = R(f, 'belly'); st = R(f, 'stripe'); bn = R(f, 'bone', -1); sp = R(f, 'strap')
    stripes = lambda xs, y0, y1: [(poly([(x - 1.2, y0), (x + 1.8, y0), (x + 0.5, y1), (x - 2.5, y1)]), st, 0.2) for x in xs]
    # far leg (crouched), far arm
    pt.add(limb([(44, 56), (56, 66), (46, 78), (54, 88)], [12, 7, 4, 3.5]), hide, bias=-0.15)
    pt.add(limb([(54, 88), (62, 89)], [3.5, 2.6]), hide, bias=-0.15)
    pt.add(limb([(78, 54), (88, 62), (94, 60)], [4.5, 3.2, 2.6]), hide, bias=-0.15)
    # tail low behind, swishing
    pt.add(limb([(40, 54), (28, 56), (16, 54), (4, 48)], [12, 8, 4.5, 2]), hide, fur=0.04, flow=180, marks=stripes([12, 22, 30], 48, 58))
    # hunched body, low and forward
    pt.add(blob([(36, 52), (46, 42), (62, 38), (76, 42), (84, 50), (80, 60), (64, 64), (48, 62), (38, 59)]), hide, thick=10, fur=0.06,
           flow=180, marks=stripes([46, 54, 70], 40, 52) + [(blob([(84, 50), (80, 62), (64, 66), (52, 62), (66, 58), (78, 54)]), bel, 0.2, 0.1)])
    # the bones it wears: a rib cage strapped round its chest
    for i, x in enumerate((56, 62, 68, 74)):
        pt.add(limb([(x - 2, 40 + i * 0.6), (x + 1, 48), (x - 1, 58 - i)], [2.8, 2.6, 2.2]), bn, thick=1.4, seam='all', cast=True)
    pt.add(limb([(52, 46), (64, 47), (80, 50)], [2.4, 2.4, 2.2]), sp, thick=1.2)
    # near leg crouched under it, ready
    pt.add(blob([(40, 50), (54, 50), (60, 60), (56, 68), (44, 66), (38, 58)]), hide, thick=8, marks=stripes([46, 52], 50, 60))
    pt.add(limb([(54, 64), (64, 74), (54, 84), (60, 92)], [8, 5, 3.5, 3]), hide, seam='all')
    pt.add(limb([(60, 92), (70, 93)], [3, 2.4]), hide)
    # neck stretched forward, the skull helmet, jaws parted
    pt.add(limb([(78, 46), (88, 42), (96, 40)], [12, 9, 8]), hide, seam=False, cast=False,
           marks=[(blob([(80, 52), (90, 46), (98, 44), (96, 48), (86, 52)]), bel, 0.0, 0.1)])
    pt.add(blob([(94, 43), (102, 45), (112, 46), (116, 48), (110, 50), (100, 49), (94, 47)]), hide, thick=2.6)            # lower jaw
    pt.add(blob([(92, 38), (98, 35), (106, 36), (116, 40), (118, 43.5), (108, 45), (98, 45), (92, 43)]), hide, thick=4)
    helm = blob([(90, 37), (94, 31), (102, 29), (110, 32), (116, 38), (110, 39), (102, 37), (95, 39)])
    pt.add(helm, bn, thick=3, bias=0.05)
    img = pt.render(); px = Px(img)
    horns(px, bn, (100, 30), (92, 18), w=3, back=((106, 31), (102, 20)))                              # the skull's horns
    px.stamp(104, 33, ['kkk', 'k.k'], {'k': C('ink', 0)})                                                  # its empty socket
    eye_px(px, 104, 39.5, f, default=('petal_red', 2))
    for x in range(102, 116, 3): px.dot(x, 45, WHITE); px.dot(x + 1, 46.5, WHITE)
    for (x, y) in [(95, 60), (71, 93), (63, 89)]: px.stamp(x, y - 1, ['cc', '.c'], {'c': bn[-1]})
    extras(px, f, spine=[(50, 41), (58, 38), (66, 37)])
    place()
    return px.img()


def bones_fg(s, f, mood):
    pt = Painter(seed=5)
    bn = ramp('salt', None)
    pt.add(limb([(96, 100), (108, 96), (122, 98)], [3, 2.6, 3]), bn, thick=1.2, seam=False)
    pt.add(ell(124, 98, 3, 2.4), bn, thick=1.2, seam=False); pt.add(ell(95, 100, 2.6, 2.2), bn, thick=1.2, seam=False)
    for x in (10, 16, 22):
        pt.add(limb([(x, 104), (x + 3, 96), (x + 8, 94)], [2.2, 2, 1.6]), bn, thick=1.1, seam=False)
    s.over(pt.render())


def rib_stalker(fi, f):
    return card(f, 'barrens', stalker_draw, (104, 39), glow=(66, 56, 40), horizon_y=60, shadow=(60, 93, 32, 3.5), fg=bones_fg,
                sun=(24, 22), avoid=lambda x, y: 88 < x < 120 and 28 < y < 50)


# ===================================================================== Puff Moth: hovering among the caps, shaking off dust
def moth_draw(f, rim):
    place(rot=-8, cx=64, cy=50, k=1.0, dx=0, dy=0)
    pt = Painter(rim_col=rim, seed=35, key=(-0.35, -0.75, 0.56))
    body = R(f, 'body', main=True); wing = R(f, 'wing', -1); band = R(f, 'band', -1); lg = R(f, 'legs', -1)
    # far wings (right side, behind the body), a step darker
    fw = blob([(66, 40), (84, 22), (104, 12), (118, 14), (122, 26), (114, 40), (96, 50), (72, 50)])
    pt.add(fw, wing, bias=-0.08, fur=0.12, flow=30, thick=8, marks=[(blob([(84, 30), (104, 20), (116, 22), (110, 30), (94, 38), (80, 40)]), band, 0.2),
                                                                   (ell(106, 24, 4, 3.5), band, 0.0)])
    hw = blob([(66, 50), (88, 50), (104, 58), (106, 72), (94, 80), (78, 74), (68, 62)])
    pt.add(hw, wing, bias=-0.12, fur=0.12, flow=60, thick=7, marks=[(blob([(84, 60), (100, 62), (100, 70), (90, 72)]), band, 0.2)])
    # near wings (left side)
    nw = blob([(60, 40), (44, 22), (24, 12), (10, 14), (6, 28), (14, 42), (32, 52), (56, 50)])
    pt.add(nw, wing, fur=0.12, flow=150, thick=8, marks=[(blob([(44, 30), (24, 20), (12, 22), (18, 32), (34, 40), (48, 40)]), band, 0.2),
                                                         (ell(22, 24, 4, 3.5), band, 0.0)])
    nh = blob([(60, 50), (40, 50), (24, 58), (22, 72), (34, 80), (50, 74), (60, 62)])
    pt.add(nh, wing, bias=-0.04, fur=0.12, flow=120, thick=7, marks=[(blob([(44, 60), (28, 62), (28, 70), (38, 72)]), band, 0.2)])
    # the fuzzy body: thorax, abdomen, a mane of fluff, little legs
    for (a, b) in [((58, 60), (52, 70)), ((66, 60), (72, 70)), ((60, 62), (58, 74))]:
        pt.add(limb([a, b], [1.6, 1.2]), lg, thick=1, seam=False)
    pt.add(blob([(58, 54), (64, 52), (70, 56), (70, 68), (66, 78), (62, 79), (57, 72), (56, 60)]), body, fur=0.2, flow=90, thick=6,
           marks=[(poly([(50, 64), (78, 64), (78, 66), (50, 66)]), band, 0.0), (poly([(50, 70), (78, 70), (78, 72), (50, 72)]), band, 0.0)])
    pt.add(ell(63, 46, 8, 7), body, fur=0.3, flow=90, thick=5, bias=0.06)                         # the fluffy collar
    pt.add(ell(63, 38, 5.5, 5), body, thick=4)                                                      # head
    # feathery antennae
    for side in (-1, 1):
        base = (63 + side * 2.5, 34); tip = (63 + side * 13, 20)
        m = limb([base, (63 + side * 8, 25), tip], [1.4, 1.2, 0.8])
        for k in range(1, 7):
            t = k / 7.0; x = base[0] + (tip[0] - base[0]) * t; y = base[1] + (tip[1] - base[1]) * t
            m |= limb([(x, y), (x + side * 2.2, y + 2.4)], [0.9, 0.6], cap=False)
        pt.add(m, body, thick=1, seam=False, cast=False)
    img = pt.render(); px = Px(img)
    for side in (-1, 1):                                                                            # big dark fuzzy eyes
        px.stamp(63 + side * 3 - 1, 37, ['kk', 'kw'] if side < 0 else ['kk', 'wk'], {'k': INK, 'w': C('cloth_gray', 3)})
    if f.get('eye') and f['eye'][0] != 'ink':
        px.dot(60.5, 38, C(*f['eye'])); px.dot(65.5, 38, C(*f['eye']))
    extras(px, f, spine=None, head=(61, 34), hscale=0.6)
    if f.get('crest'):
        spikes(px, ramp(f['crest'], None), [(58, 32), (63, 30), (68, 32)], h=6, w=2.4, lean=0)
    place()
    return px.img()


def dust_fg(s, f, mood):
    """The dust it shakes from its wings: falling motes in the band colour."""
    b = ramp(f['band'], None); c = ramp(f['wing'], None)
    rng = np.random.RandomState(9)
    for i in range(46):
        x = rng.normal(64, 22); y = rng.uniform(58, 104)
        col = b[-1] if i % 3 == 0 else c[-1]
        s.fill((np.abs(s.xx - x) < 0.6) & (np.abs(s.yy - y) < 0.6), col)
        if i % 5 == 0: s.fill((np.abs(s.xx - x) < 1.2) & (np.abs(s.yy - y) < 0.6) | (np.abs(s.xx - x) < 0.6) & (np.abs(s.yy - y) < 1.2), col)


def puff_moth(fi, f):
    return card(f, 'fungal', moth_draw, (62, 38), glow=(64, 46, 46), horizon_y=72, fg=dust_fg, avoid=lambda x, y: 48 < x < 80 and 26 < y < 50)


# ===================================================================== Veil Toad: calm in the glow, its warts lit, a cap garden on its back
def toad_draw(f, rim):
    place(rot=0, cx=64, cy=60, k=1.0, dx=0, dy=0)
    pt = Painter(rim_col=rim, seed=37, key=(-0.4, -0.8, 0.45))
    body = R(f, 'body', main=True); bel = R(f, 'belly'); vl = R(f, 'veil', -1); cap = R(f, 'cap', 0); gl = R(f, 'gill', 0)
    stem = R(f, 'stem', 0); wt = R(f, 'warts', 0, default='magic_teal')
    stripes = R(f, 'stripes') if f.get('stripes') else None
    # far hind leg folded at the side, far front leg
    pt.add(blob([(84, 66), (98, 64), (104, 76), (100, 88), (86, 88), (80, 78)]), body, bias=-0.12, thick=8)
    pt.add(limb([(76, 74), (78, 85), (80, 93)], [8, 5.5, 5]), body, bias=-0.14)
    pt.add(ell(82, 94, 5.4, 2), body, bias=-0.14, cast=False)
    # the body: wide and low, squatting
    bm = [(blob([(44, 70), (58, 76), (74, 78), (88, 74), (84, 90), (64, 94), (46, 90)]), bel, 0.3, 0.12)]
    if stripes: bm += [(poly([(x - 2, 46), (x + 3, 46), (x + 1, 64), (x - 3, 64)]), stripes, 0.2) for x in (52, 64, 76)]
    pt.add(blob([(34, 74), (38, 58), (52, 48), (70, 46), (88, 52), (98, 64), (94, 82), (76, 92), (52, 92), (38, 86)]), body, thick=16,
           fur=0.05, flow=0, marks=bm)
    # the veil: a lacy frill of fungus hanging along the flank
    veil = None
    for i in range(6):
        x = 38 + i * 6.5; e = ell(x, 84 + (i % 2), 3.6, 4.6)
        veil = e if veil is None else veil | e
    veil &= ~blob([(40, 70), (60, 76), (90, 74), (92, 60), (40, 60)])
    pt.add(veil, vl, thick=2, seam='all', bias=0.05)
    # near hind leg folded, near front leg planted
    pt.add(blob([(28, 70), (42, 66), (50, 76), (46, 90), (32, 92), (24, 82)]), body, thick=9, fur=0.04, flow=0)
    pt.add(ell(36, 93, 9, 2.4), body, cast=False)
    pt.add(limb([(88, 72), (92, 84), (94, 93)], [10, 6.5, 5.6]), body, seam='all')                                   # near foreleg under the chest
    pt.add(ell(96, 94.5, 6.4, 2.2), body, cast=False)
    # head: wide mouth, bulging eyes on top
    pt.add(blob([(58, 52), (74, 50), (90, 54), (96, 62), (90, 70), (74, 72), (60, 68)]), body, thick=8,
           marks=[(blob([(64, 66), (80, 66), (94, 63), (90, 72), (74, 74), (62, 70)]), bel, 0.0, 0.1)])
    for (x, y) in [(70, 50), (86, 51)]:
        pt.add(ell(x, y, 5, 4.6), body, thick=4, cast=False)
    # the garden on its back: three caps on stems
    for (x, y, r, h) in [(42, 56, 7, 10), (52, 50, 9, 14), (34, 64, 5, 6)]:
        pt.add(limb([(x, y), (x + 1, y - h)], [3, 2.4]), stem, thick=1.5, seam=False)
        pt.add(blob([(x - r, y - h + 1), (x - r * 0.6, y - h - r * 0.5), (x + 1, y - h - r * 0.62), (x + r * 0.8, y - h - r * 0.4), (x + r + 1, y - h + 1),
                     (x, y - h + 2)]), cap, thick=r * 0.5, marks=[(poly([(x - r, y - h + 0.5), (x + r + 1, y - h + 0.5), (x + r + 1, y - h + 3), (x - r, y - h + 3)]), gl, 0.0)])
    img = pt.render(); px = Px(img)
    eye_px(px, 69, 49, f, big=True); eye_px(px, 85, 50, f, big=True)
    px.line([(62, 66), (70, 68), (80, 68), (92, 64)], PAL.darker(body[0], 1))                       # the long mouth line
    rng = np.random.RandomState(4)                                                                  # glowing warts
    for (x, y) in [(46, 60), (58, 58), (66, 60), (76, 58), (88, 60), (40, 70), (52, 66), (30, 78), (94, 70), (82, 64)]:
        px.stamp(x, y, ['gh', 'gg'], {'g': wt[2], 'h': wt[-1]})
    for (x, y) in [(52, 37), (42, 47), (60, 34)]:                                                   # cap spots
        px.dot(x, y, C('petal_white', 4))
    extras(px, f, spine=[(60, 46), (70, 45), (80, 47)], head=(70, 45), hscale=0.9)
    place()
    return px.img()


def toad_fg(s, f, mood):
    """A glowing pool edge and two small caps in front."""
    pt = Painter(seed=6)
    cp = ramp(f.get('cap', 'magic_teal'), None); st = ramp('fur_cream', None)
    for (x, y, r) in [(112, 100, 5), (122, 102, 3.5), (12, 102, 4)]:
        pt.add(limb([(x, y + 2), (x, y - r)], [2, 1.6]), st, thick=1, seam=False)
        pt.add(ell(x, y - r, r, r * 0.5), cp, thick=1.6, seam=False)
    s.over(pt.render())


def rot_toad(fi, f):
    return card(f, 'fungal', toad_draw, (78, 50), glow=(64, 62, 44), horizon_y=66, shadow=(62, 94, 40, 4), fg=toad_fg,
                avoid=lambda x, y: 60 < x < 96 and 40 < y < 60)


# ===================================================================== Dune Scorpion: bursting from the sand, claws wide, sting cocked
def scorpion_draw(f, rim):
    place(rot=0, cx=78, cy=62, k=1.1, dx=-16, dy=4)
    pt = Painter(rim_col=rim, seed=39, key=(-0.35, -0.8, 0.5))
    sh = R(f, 'shell', main=True); cl = R(f, 'claw', -1); stg = R(f, 'sting', -1); lg = R(f, 'leg', -1, default=f.get('claw'))
    # far legs, behind the body
    for (a, b, c_) in [((60, 68), (50, 60), (42, 82)), ((66, 68), (60, 60), (54, 84)), ((76, 68), (82, 60), (88, 84)), ((82, 68), (92, 58), (100, 80))]:
        pt.add(limb([a, b, c_], [3.4, 2.8, 1.6]), lg, bias=-0.16, thick=1.5)
    # the tail: segments curling up and over, the sting poised forward
    tail = [(58, 66), (50, 58), (46, 47), (47, 36), (53, 26), (62, 20), (72, 18), (77, 19)]; tw = [12, 11.5, 11, 10.5, 10, 9.5, 9, 8]
    pt.add(limb(tail, tw, n=8), sh, thick=5, seam='all')
    pt.add(blob([(76, 16), (84, 18), (88, 24), (86, 30), (82, 32), (80, 26), (76, 22)]), stg, thick=3.5)          # the bulb
    pt.add(limb([(85, 29), (88, 34), (92, 36)], [2.4, 1.6, 0.6]), stg, thick=1, seam=False)                     # the barb
    def claw(a, b, c_, dl):
        """A pedipalp: arm segments from the side of the head, a swollen palm, two curved fingers held open."""
        pt.add(limb([a, b, c_], [6.5, 6, 5.5]), cl, thick=2.8, seam='all', bias=dl)
        ang = math.atan2(c_[1] - b[1], c_[0] - b[0]); ca, sa = math.cos(ang), math.sin(ang)
        pc = (c_[0] + ca * 6, c_[1] + sa * 6)
        pt.add(ell(pc[0], pc[1], 9.5, 6.4, math.degrees(ang)), cl, thick=5.5, bias=dl)
        tipb = (pc[0] + ca * 7.5, pc[1] + sa * 7.5); nx, ny = -sa, ca
        up = [(tipb[0] - nx * 2, tipb[1] - ny * 2), (tipb[0] + ca * 6 - nx * 5, tipb[1] + sa * 6 - ny * 5), (tipb[0] + ca * 11 - nx * 4, tipb[1] + sa * 11 - ny * 4)]
        lo_ = [(tipb[0] + nx * 2, tipb[1] + ny * 2), (tipb[0] + ca * 6 + nx * 5, tipb[1] + sa * 6 + ny * 5), (tipb[0] + ca * 10 + nx * 3, tipb[1] + sa * 10 + ny * 3)]
        pt.add(limb(up, [5.2, 3.6, 1.2]), cl, thick=2, bias=dl, seam='all')
        pt.add(limb(lo_, [4.6, 3.2, 1.1]), cl, thick=1.8, bias=dl, seam='all')
    # the far claw comes from the far side of the head, behind it, raised high and forward
    claw((94, 62), (104, 54), (108, 44), -0.1)
    # body: carapace and plated back, seen from the front quarter
    pt.add(blob([(52, 64), (62, 58), (78, 58), (88, 64), (86, 74), (72, 78), (58, 76), (50, 70)]), sh, thick=9,
           marks=[(poly([(54, 67), (88, 67), (88, 68.4), (54, 68.4)]), PAL_STEP(sh), 0.0)])
    pt.add(blob([(72, 62), (80, 58), (92, 59), (100, 65), (96, 72), (82, 72)]), sh, thick=6, bias=0.04)          # head shield
    # near legs
    for (a, b, c_) in [((64, 74), (52, 70), (46, 92)), ((70, 75), (62, 70), (58, 94)), ((80, 75), (86, 70), (90, 94)), ((86, 73), (96, 68), (104, 90))]:
        pt.add(limb([a, b, c_], [4, 3.2, 1.8]), lg, thick=1.6, seam='all')
    # the near claw from the near side of the head, held low and forward, clear of the face
    claw((96, 70), (106, 72), (114, 68), 0.0)
    img = pt.render(); px = Px(img)
    from art93_c_zfix import ridges
    ridges(px, tail, tw, PAL.darker(sh[0], 1), every=2, n=4, start=1, skip_end=2)
    px.stamp(82, 59, ['kk.kk', 'kw.kw'], {'k': INK, 'w': WHITE} if f['eye'][0] == 'ink' else {'k': INK, 'w': C(*f['eye'])})
    extras(px, f, spine=[(56, 62), (48, 52), (46, 40)], head=(84, 58), hscale=0.8)
    place()
    return px.img()


def PAL_STEP(r):
    return [PAL.darker(c, 1) for c in r]


def sand_fg(s, f, mood):
    """Sand thrown up where it burst out: a ring of mounds and flying grains."""
    g = ground_ramp('desert', mood)
    pt = Painter(seed=4, outline=False)
    for (x, y, rx) in [(52, 94, 16), (90, 95, 18), (72, 98, 20), (36, 98, 10), (110, 98, 10)]:
        pt.add(ell(x, y, rx, rx * 0.28), g[1:], thick=3, seam=False, cast=False)
    s.over(pt.render())
    rng = np.random.RandomState(3)
    for i in range(40):
        x = rng.normal(72, 26); y = rng.uniform(70, 96)
        s.fill((np.abs(s.xx - x) < 0.6) & (np.abs(s.yy - y) < 0.6), g[-1] if i % 2 else g[2])


def dune_scorpion(fi, f):
    return card(f, "desert", scorpion_draw, (69, 62), glow=(76, 50, 44), horizon_y=62, shadow=(76, 92, 34, 3.5), fg=sand_fg,
                avoid=lambda x, y: 82 < x < 102 and 54 < y < 70)


# ===================================================================== Bone Beetle: on the skull it is cleaning, jaws open
def beetle_draw(f, rim):
    place(rot=0, cx=64, cy=56, k=1.0, dx=0, dy=0)
    pt = Painter(rim_col=rim, seed=41, key=(-0.4, -0.8, 0.45), back=(0.6, -0.75, -0.3))
    sh = R(f, 'shell', main=True); pl = R(f, 'plate', -1); jw = R(f, 'jaw', -1); bd = R(f, 'band', -1); lg = R(f, 'leg', -1)
    # far legs
    for (a, b, c_) in [((58, 60), (46, 56), (38, 66)), ((66, 64), (58, 70), (52, 80)), ((80, 62), (92, 62), (98, 72))]:
        pt.add(limb([a, b, c_], [3.6, 3, 2]), lg, bias=-0.14, thick=1.6)
    # the domed shell, seen from the front quarter; a bone-white plate fused across it
    shell = blob([(34, 52), (42, 36), (58, 28), (76, 30), (88, 40), (90, 54), (80, 64), (60, 68), (42, 64)])
    pt.add(shell, sh, thick=18, flat=-0.1,
           marks=[(poly([(60, 26), (63, 26), (66, 68), (63, 68)]), PAL_STEP(sh), 0.0),
                  (blob([(42, 38), (54, 32), (62, 33), (60, 44), (50, 50), (40, 48)]), pl, 0.0, 0.04),
                  (blob([(66, 33), (78, 34), (86, 42), (82, 52), (72, 48), (66, 40)]), pl, 0.0, 0.04),
                  (poly([(36, 54), (88, 50), (88, 54), (38, 58)]), bd, 0.0)])
    # head and pronotum
    pt.add(blob([(76, 46), (88, 42), (100, 46), (104, 56), (98, 64), (84, 64), (76, 58)]), sh, thick=8, bias=0.02)
    pt.add(blob([(94, 50), (104, 50), (110, 56), (106, 64), (96, 64), (92, 58)]), sh, thick=5, bias=-0.04)
    # mandibles: curved bone-white pincers, open
    pt.add(limb([(104, 54), (114, 48), (118, 52)], [4, 3, 1.4]), jw, thick=1.6, seam='all')
    pt.add(limb([(104, 62), (114, 66), (118, 62)], [4, 3, 1.4]), jw, thick=1.6, seam='all')
    # near legs
    for (a, b, c_) in [((62, 66), (54, 76), (48, 86)), ((72, 66), (70, 78), (66, 88)), ((86, 62), (94, 72), (100, 84))]:
        pt.add(limb([a, b, c_], [4, 3.2, 2.2]), lg, thick=1.8, seam='all')
    img = pt.render(); px = Px(img)
    for (x, y) in [(52, 36), (74, 36)]: px.dot(x, y, WHITE)                                          # glints on the plates
    px.stamp(99, 52, ['kk', 'kw'], {'k': INK, 'w': WHITE if f['eye'][0] == 'ink' else C(*f['eye'])})
    for (a, b) in [((104, 50), (112, 40)), ((105, 52), (116, 46))]:                                  # antennae
        px.line([a, b], PAL.darker(lg[1], 1))
    extras(px, f, spine=[(48, 36), (58, 30), (70, 30)], head=(96, 46), hscale=0.9)
    place()
    return px.img()


def skull_fg(s, f, mood):
    """The big skull it stands on (drawn before the beetle by skull_bg)."""


def skull_bg(f, mood):
    pt = Painter(seed=7, key=(-0.4, -0.8, 0.45), back=(0.6, -0.75, -0.3))
    bn = ramp('salt', None) if mood not in ('night', 'dusk') else [PAL.darker(c, 1) for c in ramp('salt', None)]
    pt.add(blob([(18, 102), (20, 84), (34, 74), (58, 70), (84, 72), (104, 80), (114, 92), (112, 104)]), bn, thick=14, flat=0.2)
    pt.add(limb([(104, 88), (120, 84), (130, 76)], [8, 6, 3]), bn, thick=3, seam='all')                    # a horn core
    img = pt.render(); px = Px(img)
    for (x, y, r) in [(44, 88, 5), (76, 88, 6)]:                                                          # dark sockets
        m = ell(x, y, r, r * 0.8); a = cov(m) >= 0.5; px.a[a, :3] = C('ink', 1); px.a[a, 3] = 255
    for x in range(30, 100, 5): px.line([(x, 96), (x + 1, 101)], PAL.darker(bn[1], 1))
    return px.img()


def bone_beetle(fi, f):
    def draw(f_, rim):
        mood, kind = mood_of(f_)
        sk = skull_bg(f_, mood); bt = beetle_draw(f_, rim)
        a = np.array(sk); b = np.array(bt); a = np.where(b[..., 3:4] > 0, b, a)
        from PIL import Image
        return Image.fromarray(a, 'RGBA')
    return card(f, 'barrens', draw, (100, 52), glow=(64, 52, 44), horizon_y=60, sun=(22, 20), avoid=lambda x, y: 90 < x < 120 and 40 < y < 66)


CARDS = {'fern_raptor': fern_raptor, 'rib_stalker': rib_stalker, 'puff_moth': puff_moth, 'rot_toad': rot_toad,
         'dune_scorpion': dune_scorpion, 'bone_beetle': bone_beetle}
