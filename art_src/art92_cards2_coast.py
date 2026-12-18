# 0.92.0 (cards2): the Saltwind Coast's card pictures (CARD_ART_BRIEFS.md section F, 57-64). Each species: pic(form_index, f) -> the
# tall picture (134 x 224) of that form and its focus point (master coordinates), its creature drawn in its brief's pose and camera,
# its colours the world sheet's (the form dicts of the region's creature rigs, art92_cr2_*.py, read only), in its scene and light.
import math
import numpy as np
from art92_cards2_zones import *          # noqa: F401,F403
import art92_cr2_shore as SHORE
import art92_cr2_birds as BIRDS
import art92_cr2_beasts as BEASTS
import art92_cr2_jellies as JELLY
import art92_cr2_serpents as SERP


# =========================================================================== 57. Tide Crab: standing its ground as a wave breaks behind it
def crab_creature(f, t, mid=67.0, cy=62.0, RX=27.0, RY=11.0, ground=84.0):
    """The crab head-on from a low camera: a wide flat shell, two eyes on short stalks at its front edge, both claws raised high and
    open (the same size), four walking legs a side from under the shell fanning out to the sides, the back pairs higher and wider
    (further off), each rising to a knee and coming down to a point on the rock."""
    key = t['key']; dl = t['dl']; amb = t['amb']; layers = []
    sh_r = f['shell']; sh_f = max(1, f.get('first', 1)); cl_r = f.get('claw', sh_r); cl_f = max(1, f.get('claw_first', sh_f))
    lg_r = f.get('legs', sh_r); lg_f = max(1, f.get('leg_step', 1))
    feet = []
    # -- the legs, back pairs first (higher, wider, a step darker), the front pair last; each a femur up to a knee, a shin down to a point
    for i in (3, 2, 1, 0):
        c = PC(key=key); lm = c.mat(lg_r, 3, min(len(PAL.ramp(lg_r)) - 3, lg_f + 1))
        for sgn in (-1, 1):
            hip = (mid + sgn * (RX * 0.74 - i * 3.0), cy + 5.0 - i * 2.2)
            knee = (mid + sgn * (RX + 2.0 + i * 5.0), cy + 1.0 - i * 5.2)
            foot = (mid + sgn * (RX + 7.0 + i * 7.6), ground - i * 2.4)
            feet.append(foot)
            dk = -0.09 * i
            c.form(c.limbm([hip, knee], [4.6, 3.8]), lm, amb=amb, dl=dl + dk + 0.04, sigma=1.3)
            c.form(c.limbm([knee, (knee[0] * 0.4 + foot[0] * 0.6, knee[1] * 0.4 + foot[1] * 0.6), foot], [3.6, 2.6, 1.0]), lm, amb=amb, dl=dl + dk - 0.04, sigma=1.0)
        layers.append(layer(c))
    # -- the shell: a wide flat dome, lit from above (the sun is behind it), its front rim in its own shade, the pale underside showing
    c = PC(key=key); sm = c.mat(sh_r, 4, min(len(PAL.ramp(sh_r)) - 4, sh_f)); bl = c.mat(f['belly'], 2, None)
    body = c.ellipse(mid, cy, RX, RY) | c.ellipse(mid, cy + 3.0, RX * 0.88, RY * 0.8)
    c.ball(body, sm, mid - RX * 0.25, cy - RY * 1.4, RX * 1.25, RY * 2.6, amb=amb, base=dl)
    rim = body & c.ellipse(mid, cy + RY * 0.72, RX * 0.96, RY * 0.6) & ~c.ellipse(mid, cy - RY * 0.05, RX * 0.98, RY * 0.84)
    c.add(rim, -0.2)
    under = body & c.ellipse(mid, cy + RY * 1.0, RX * 0.5, RY * 0.34)
    c.form(under, bl, dl=dl + 0.08, sigma=1.2)
    for sgn in (-1, 1):                                                       # two shallow grooves on the carapace, curving back from the eyes
        for px, py in curve_pts([(mid + sgn * 10, cy - RY * 0.6 + OY), (mid + sgn * 15, cy - RY * 0.25 + OY), (mid + sgn * 19, cy + 1 + OY)]):
            if 0 <= px < W and 0 <= py < H and body[py, px]: c.l[py, px] -= 0.22
    if f.get('spots'):                                                        # Wildmark: darker spots over the carapace
        sp = c.mat(f['spots'], 2, max(1, f.get('spot_first', 1)))
        for (dx, dy, r) in ((-13, -3, 2.8), (12, -4, 2.4), (-3, -7, 2.0), (20, 1, 2.0), (-21, 1, 2.0), (4, -1, 1.7)):
            c.form(c.ellipse(mid + dx, cy + dy, r, r * 0.75) & body & ~under, sp, sigma=0.8)
    if f.get('spikes'):                                                       # Ember: three flame spikes along the shell's back edge
        spk = c.mat(f['spikes'], 3, 2)
        for dx, hh in ((-14, 7), (0, 9), (14, 7)):
            c.form(c.poly([(mid + dx - 3.4, cy - RY + 3.0), (mid + dx + 0.6, cy - RY - hh), (mid + dx + 3.4, cy - RY + 3.0)]), spk, sigma=1.0, dl=0.15)
    for sgn in (-1, 1):                                                       # the eye stalks rise from the front edge
        ex = mid + sgn * 6.5
        c.form(c.rect(ex - 1.3, cy - RY - 7, ex + 1.4, cy - RY + 3), sm, dl=dl + 0.12, sigma=0.8)
    layers.append(layer(c))
    # -- the claws: an arm from under the shell's front corner out to an elbow, up to the wrist, then a big swollen palm with two
    #    fingers held open in a V (the fixed finger outside, the moving finger inside), dark at the tips
    pincer_pts = []
    for sgn in (-1, 1):
        c = PC(key=key); cm = c.mat(cl_r, 3, min(len(PAL.ramp(cl_r)) - 3, cl_f)); tm = c.mat(f['tip'], 2, max(1, f.get('tip_first', 1)))
        base = (mid + sgn * RX * 0.42, cy + RY * 0.5); elbow = (mid + sgn * (RX + 3.0), cy - 4.0); wrist = (mid + sgn * (RX - 3.0), cy - RY - 9.0)
        c.form(c.limbm([base, elbow], [6.2, 5.6]), cm, amb=amb, dl=dl - 0.04, sigma=1.5)
        c.form(c.limbm([elbow, wrist], [5.6, 6.2]), cm, amb=amb, dl=dl, sigma=1.5)
        px, py = wrist[0] + sgn * 0.5, wrist[1] - 8.0
        palm = c.rell(px, py, 7.2, 9.0, sgn * 10)
        c.form(palm, cm, amb=amb, dl=dl + 0.1, sigma=2.4)
        top = py - 7.5
        fo = c.poly([(px + sgn * 1.5, top + 2.0), (px + sgn * 6.4, top + 1.0), (px + sgn * 6.2, top - 4.0), (px + sgn * 4.4, top - 9.0), (px + sgn * 2.6, top - 8.6), (px + sgn * 2.4, top - 3.0)])
        fi = c.poly([(px - sgn * 0.6, top + 2.0), (px - sgn * 5.6, top + 1.4), (px - sgn * 7.6, top - 3.0), (px - sgn * 7.0, top - 8.0), (px - sgn * 5.2, top - 8.0), (px - sgn * 3.6, top - 3.2), (px - sgn * 0.4, top - 0.6)])
        c.form(fo | fi, cm, amb=amb, dl=dl + 0.12, sigma=1.4)
        c.paint((fo | fi) & c.rect(0, top - 10, 134, top - 5.4), tm, 0.5)
        pincer_pts.append((px, top - 6))
        layers.append(layer(c))
    img = creature(layers, rim=dict(dx=0.0, dy=-1.0, col=None, up=2 if t['name'] in ('gold', 'dusk') else 1, width=1))
    # -- the eyes: dark balls with a glint on the stalk tops
    d = PC(key=key); ec = C(*f.get('eye', ('ink', 0))); gl = C('foam', 1)
    for sgn in (-1, 1):
        ex = int(mid + sgn * 6.5) - 1
        eye(d, ex - 1, cy - RY - 11, ec, 4, 4, glint=gl)
    return face_layer(img, d), pincer_pts, feet


def breaking_wave(s, t, seed=2):
    """A wave breaking behind the crab: a dark wall of water rising from the sea, its crest high on the left curling over toward us and
    lower to the right where it peels away; the low sun shines through the top of the wall (translucent green), a white lip of foam
    hooks over at the front, a little spray lifts off it."""
    gold = t['name'] in ('gold', 'dawn'); night = t['name'] in ('night', 'dusk')
    deep = C(*lift(t, ('water', 2 if not night else 1))); face = C(*lift(t, ('water_teal', 2 if not night else 1)))
    glow = C(*lift(t, ('water_teal', 4) if not night else ('water_teal', 3)))
    glow2 = C(*lift(t, ('magic_teal', 2) if gold else (('water_teal', 6) if not night else ('water_teal', 4))))
    foam = C(*lift(t, ('fur_cream', 4) if gold else (('foam', 1) if not night else ('petal_blue', 3))))
    foam2 = C(*lift(t, ('fur_cream', 3) if gold else (('foam', 0) if not night else ('petal_blue', 2))))
    crest = lambda x: 18.0 + 34.0 * (x / 134.0) ** 1.5 + 1.2 * math.sin(x * 0.18 + seed)
    base = lambda x: 68.0 + 0.8 * math.sin(x * 0.11)
    band_wave(s, crest, base, face)
    band_wave(s, lambda x: crest(x) + 15 + 2 * math.sin(x * 0.07), base, deep)                      # the face darkens toward its foot
    band_wave(s, lambda x: crest(x) + 3, lambda x: crest(x) + 10 + 1.5 * math.sin(x * 0.13), glow)  # the sun through the top of the wall
    band_wave(s, lambda x: crest(x) + 4, lambda x: crest(x) + 6.5 + math.sin(x * 0.21), glow2)
    # the lip: a thick band of foam along the crest that hooks down over the face at the front (left, where it is breaking)
    band_wave(s, lambda x: crest(x) - 2.5 - 1.0 * (0.5 + 0.5 * math.sin(x * 0.45 + seed)), lambda x: crest(x) + 2.2, foam)
    band_wave(s, lambda x: crest(x) + 1.4, lambda x: crest(x) + 2.6, foam2)
    for x in range(0, 60):                                                     # the curl spilling down on the left
        h = 9 * (1 - x / 60.0) ** 1.3
        band_wave(s, lambda xx, x=x: crest(x) + 2.2, lambda xx, x=x, h=h: crest(x) + 2.2 + h, foam if (x // 4) % 3 else foam2, x, x + 1)
    pts = scatter_pts(0, 4, 134, 52, 26, 5, seed + 3, avoid=lambda p: p[1] > crest(p[0]) - 3 or p[1] < crest(p[0]) - 12)
    for i, (x, y) in enumerate(pts): put(s, x, y, foam if i % 3 else foam2)


def rock_shelf(s, t, y_top=82, seed=5, x0=2, x1=132):
    """The flat, wet rock it stands on, filling the foreground: an uneven lit top, a front of three faceted planes, cracks, barnacles
    and a fringe of weed at its foot, a puddle reflecting the sky."""
    night = t['name'] in ('night', 'dusk')
    c = PC(key=t['key'], seed=seed); m = c.mat('stone_warm' if not night else 'stone', 4, 1); rng = np.random.RandomState(seed)
    xs = np.linspace(x0, x1, 13); tops = [(x, y_top + (5.5 if i in (0, 12) else (2.0 if i in (1, 11) else 0.0)) + rng.rand() * 1.6 - 0.8) for i, x in enumerate(xs)]
    top = c.poly(tops + [(x1 - 3, y_top + 10), (x0 + 3, y_top + 10)])
    fr = [(x0 + 2, y_top + 9), (x1 - 2, y_top + 9), (x1 + 2, y_top + 34), (x0 - 2, y_top + 34)]
    c.plane(top, m, (-0.2, -0.95, 0.3), amb=0.3)
    mx = (x0 + x1) / 2
    c.plane(c.poly(fr) & c.rect(0, 0, mx - 22, 300), m, (-0.5, 0.1, 0.9), amb=0.2)
    c.plane(c.poly(fr) & c.rect(mx - 22, 0, mx + 26, 300), m, (0.05, 0.25, 1.0), amb=0.2)
    c.plane(c.poly(fr) & c.rect(mx + 26, 0, 134, 300), m, (0.6, 0.1, 0.8), amb=0.2)
    c.add(top & c.rect(0, y_top + 6, 134, y_top + 11), -0.1)
    whole = top | c.poly(fr)
    for (a0, b0, a1, b1) in ((30, y_top + 3, 37, y_top + 9), (96, y_top + 2, 104, y_top + 8), (60, y_top + 13, 66, y_top + 24), (20, y_top + 14, 16, y_top + 26)):
        for px, py in line_pts(a0, b0 + OY, a1, b1 + OY):
            if 0 <= px < W and 0 <= py < H and whole[py, px]: c.l[py, px] -= 0.32
    img = single(c, 4); s.over(img)
    sky_col = C(*lift(t, t['sky'][-1][:2])); sky2 = C(*lift(t, t['sky'][-2][:2]))
    pud = ellipse_mask(W, H, 30, y_top + 5 + OY, 9, 1.6); s.fill(pud, sky2); s.fill(pud & ellipse_mask(W, H, 28, y_top + 5 + OY, 5, 0.9), sky_col)
    for (bx, by) in ((14, y_top + 5), (19, y_top + 3), (112, y_top + 4), (117, y_top + 6), (108, y_top + 7)):          # barnacles
        put(s, bx, by, C('salt', 2)); put(s, bx + 1, by, C('salt', 3)); put(s, bx, by + 1, C('stone', 1))
    wc = C('leaf_dark', 2 if not night else 1); wc2 = C('leaf_dark', 3 if not night else 2)
    for i, x in enumerate(range(int(x0) + 6, int(x1) - 4, 9)):               # weed hanging over the lip of the front
        L = 3 + (i * 5) % 4
        for d_ in range(L): put(s, x + (1 if d_ > 1 and i % 2 else 0), y_top + 9 + d_, wc if d_ else wc2)
    return whole


def tide_crab(fi, f, base='gold'):
    kind = form_kind(f['name']); t = TT(base, kind)
    s = Scene(t); hz = 56
    sky(s, hz)
    sun = {'gold': ('petal_yellow', 4), 'dawn': ('fur_cream', 4), 'dusk': ('cloth_orange', 4), 'day': ('light_warm', 2)}.get(t['name'], ('light_warm', 2))
    sun_disc(s, 118, hz - 6, 5, col=C(*sun), halo=C(*lift(t, ('fur_cream', 4) if t['name'] == 'gold' else ('light_warm', 1))))
    sea(s, hz, 72, t, seed=4, sun_x=118)
    breaking_wave(s, t)
    sea(s, 68, 92, t, seed=7, glints=True, sun_x=118, near_y=78)               # the backwash in front of the wave
    cs = sea_cols(t)
    band_wave(s, lambda x: 76 + 1.2 * math.sin(x * 0.3), lambda x: 78 + math.sin(x * 0.2), cs['foam'])
    sand_ground(s, lambda x: 90 + 2 * math.sin(x * 0.05), t, wet=14)
    calm_bottom(s, 116, 2)
    rock_shelf(s, t)
    for x0, x1 in ((0, 14), (120, 134)):                                       # foam rushing round the rock
        band_wave(s, lambda x: 86 + 1.5 * math.sin(x * 0.5), lambda x: 89 + math.sin(x * 0.4), cs['foam'], x0, x1)
    cr, pins, feet = crab_creature(f, t)
    for (fx, fy) in feet:                                                      # each foot's contact shadow on the rock
        s.set(steps(s.img(), ellipse_mask(W, H, fx, fy + 1.0 + OY, 2.4, 0.9), -1))
    s.set(shadow_on(s.img(), 67, 85, 26, 2.6, k=1, soft=True))
    s.over(cr)
    img = s.img()
    for px, py in pins:                                                        # spray caught round the raised claws
        img = motes(img, [(px - 6, py - 7), (px + 5, py - 9), (px + 1, py - 13)], [cs['foam']], 'dot')
    return finish(img, kind, 13, avoid=lambda p: abs(p[0] - 67) < 34 and 30 < p[1] < 84), (67, 48)


# =========================================================================== 58. Salt Gull: swooping off with a stolen pastry
def gull_creature(f, t):
    """The gull flying over us toward the right, seen from below and in front: a plump white body, a short white fan of a tail with the
    yellow webbed feet tucked under it, a round head, the yellow hooked bill (red spot) gripping a pastry; both wings spread high in a
    shallow V from the shoulders, each an arm (leading edge) to the wrist and a hand of long primaries with black tips."""
    key = (-0.3, -0.9, 0.45); dl = t['dl']; amb = t['amb'] + 0.06; layers = []
    bd_r = f['body']; wg_r = f['wing']; tp_r = f['tip']
    wf = max(1, f.get('wing_first', 1)); tf = max(1, f.get('tip_first', 1))
    def wing(c, wm, tm, sh, wr, tip, trail, far):
        dk = -0.12 if far else 0.0
        arm = c.limbm([sh, wr], [7.0, 5.0])
        hand = c.poly([wr, tip] + trail)
        membrane = c.poly([sh, wr] + trail[::-1][:0] + [trail[-1], (sh[0] + (trail[-1][0] - sh[0]) * 0.2, sh[1] + 9)])
        c.form(hand | membrane, wm, amb=amb, dl=dl + dk + 0.08, sigma=2.0, key=key)
        c.form(arm, wm, amb=amb, dl=dl + dk - 0.02, sigma=1.6, key=key)
        # the primaries: the outer hand split into long feathers, black at the tip with a white spot
        ux, uy = tip[0] - wr[0], tip[1] - wr[1]; L = math.hypot(ux, uy); ux, uy = ux / L, uy / L; nx, ny = -uy, ux
        feathers = c.blank()
        for j in range(5):
            a0 = 0.42 + j * 0.13
            root = (wr[0] + ux * L * a0, wr[1] + uy * L * a0)
            back = 1 if far else -1
            end = (root[0] + ux * (L * (1.02 - a0)) + nx * back * (2 + j * 2.6), root[1] + uy * (L * (1.02 - a0)) + ny * back * (2 + j * 2.6))
            feathers |= c.limbm([root, end], [3.6, 2.2])
        c.paint(feathers & ~c.limbm([wr, (wr[0] + ux * L * 0.55, wr[1] + uy * L * 0.55)], [6, 5]), tm, 0.42 + dk)
        return arm | hand | membrane | feathers
    # -- far wing (screen right, behind the body and head)
    c = PC(key=key); wm = c.mat(wg_r, 3, min(len(PAL.ramp(wg_r)) - 3, wf + 1)); tm = c.mat(tp_r, 2, tf)
    wing(c, wm, tm, (73, 41), (94, 25), (124, 14), [(119, 21), (108, 28), (96, 35), (84, 42)], True)
    layers.append(layer(c))
    # -- tail and feet under it
    c = PC(key=key); bm = c.mat(bd_r, 3, None); lg = c.mat(f['legs'], 2, max(1, f.get('leg_step', 1) + 1))
    c.form(c.poly([(52, 50), (36, 55), (35, 60), (40, 62), (54, 57)]), bm, amb=amb, dl=dl - 0.04, sigma=1.6, key=key)
    for fx in (47, 53):
        c.form(c.poly([(fx, 57), (fx - 5, 60), (fx - 4.5, 62.5), (fx + 1, 60)]), lg, dl=dl, sigma=0.8, key=key)
    layers.append(layer(c))
    # -- body: plump, nose down to the right; its belly toward us in a little shade (the sun is above)
    c = PC(key=key); bm = c.mat(bd_r, 3, None); bl = c.mat(f['belly'], 2, None)
    body = c.rell(64, 48, 17, 9.5, 14)
    L = c.shade(body, amb=amb, key=key); c.paint(body, bm, L, dl)
    c.paint(body & c.rell(66, 53, 13, 5, 14), bl, L, dl - 0.02)
    layers.append(layer(c))
    # -- near wing (screen left, in front of the body)
    c = PC(key=key); wm = c.mat(wg_r, 3, min(len(PAL.ramp(wg_r)) - 3, wf)); tm = c.mat(tp_r, 2, tf)
    if f.get('bars'): br = c.mat(f['bars'], 2, max(1, f.get('bar_first', 1)))
    wmask = wing(c, wm, tm, (58, 45), (34, 27), (5, 17), [(9, 24), (22, 31), (36, 39), (50, 48)], False)
    if f.get('bars'):
        for t_ in (0.35, 0.6):
            x = 58 + (34 - 58) * t_ - 4; y = 45 + (27 - 45) * t_
            c.paint(wmask & c.rell(x, y + 5, 2.0, 6.5, -40), br, 0.45)
    layers.append(layer(c))
    # -- head, bill and the pastry
    c = PC(key=key); hm_ = c.mat(f.get('head', bd_r), 3, f.get('head_first')); bk = c.mat(f['beak'], 3, max(1, f.get('beak_first', 1)))
    pm = c.mat('fur_fox', 3, 2)
    head = c.ellipse(84, 43, 8.0, 7.2)
    c.form(head, hm_, amb=amb, dl=dl + 0.04, sigma=2.4, key=key)
    if f.get('crest'):
        cr = c.mat(f['crest'], 2, None)
        c.form(c.poly([(80, 37), (78, 30.5), (83, 36)]) | c.poly([(84, 36), (85, 29.5), (87, 36.5)]), cr, sigma=0.8, key=key)
    pastry = c.poly([(95, 50), (99, 47), (105, 46.5), (110, 48.5), (111, 51.5), (106, 50), (100, 50.5), (97, 52.5)])
    c.form(pastry, pm, dl=dl + 0.05, sigma=1.4, key=key)
    for x0 in (100, 104):
        for px, py in line_pts(x0, 47 + OY, x0 - 1, 51 + OY):
            if pastry[py, px]: c.l[py, px] -= 0.3
    upper = c.poly([(89, 41.5), (97, 43.5), (102, 46.0), (101.5, 48.0), (98, 46.5), (90, 46)])
    lower = c.poly([(90, 46.5), (97, 47.5), (99.5, 50.5), (95, 50), (90, 48.4)])
    c.form(lower, bk, dl=dl - 0.06, sigma=0.8, key=key); c.form(upper, bk, dl=dl + 0.08, sigma=0.8, key=key)
    layers.append(layer(c))
    img = creature(layers, rim=dict(dx=0.0, dy=-1.0, col=None, up=1, width=1))
    d = PC(key=key)
    d.dot(98, 47, C(*f.get('spot', ('cloth_red', 2)))); d.dot(99, 47, C(*f.get('spot', ('cloth_red', 2))))
    ec = C(*f['eye']); d.dots([(86, 40), (87, 40), (86, 41), (87, 41)], ec); d.dot(87, 41, C('ink', 0))
    lid = PAL.darker(C(f.get('head', bd_r), max(1, (f.get('head_first') or 1))), 2)
    d.dots([(85, 39), (86, 38), (87, 38), (88, 39)], lid)                                          # a pleased, half-shut eye
    return face_layer(img, d)


def bunting(s, pts, t, cols, size=4):
    """A string of small triangular flags along a sagging line through pts (master)."""
    line = curve_pts([(x, y + OY) for x, y in pts]); rope = C('wood_dark', 2)
    for px, py in line:
        if 0 <= px < W and 0 <= py < H: s.a[py, px, :3] = rope
    c = PC()
    for i in range(3, len(line) - 3, 7):
        x, y = line[i]; y -= OY; col = C(*lift(t, cols[(i // 7) % len(cols)]))
        tri = c.poly([(x - size * 0.6, y), (x + size * 0.6, y), (x, y + size * 1.1)])
        s.fill(tri, col); s.fill(tri & c.rect(x, y, x + 9, y + 9), PAL.darker(col, 1))


def awning(s, t, pts_top, depth, stripes=('cloth_red', 'cloth_white'), first=(2, 2), n=8):
    """A striped market awning seen from below: a slanting band of canvas with stripes along it and a scalloped valance edge."""
    (ax, ay), (bx, by) = pts_top
    c = PC(key=t['key'])
    for i in range(n):
        t0, t1 = i / float(n), (i + 1) / float(n)
        p0 = (ax + (bx - ax) * t0, ay + (by - ay) * t0); p1 = (ax + (bx - ax) * t1, ay + (by - ay) * t1)
        quad = c.poly([p0, p1, (p1[0], p1[1] + depth), (p0[0], p0[1] + depth)])
        r = stripes[i % 2]; col = C(*lift(t, (r, first[i % 2])))
        s.fill(quad, col)
        s.fill(quad & c.poly([p0, p1, (p1[0], p1[1] + 2), (p0[0], p0[1] + 2)]), PAL.darker(col, 1))
        mx, my = (p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2 + depth
        s.fill(c.ellipse(mx, my, (p1[0] - p0[0]) / 2 + 0.4, 2.6) & c.rect(0, my, 134, my + 4), PAL.darker(col, 1) if i % 2 else col)


def salt_gull(fi, f, base='day'):
    kind = form_kind(f['name']); t = TT(base, kind)
    s = Scene(t); hz = 92
    sky(s, hz, wave=2.4)
    clouds(s, [(26, 72, 30, 8), (104, 80, 26, 6), (88, 8, 22, 5)], seed=7)
    headland(s, [(84, hz), (96, hz - 6), (112, hz - 7), (126, hz - 4), (134, hz - 3), (134, hz + 1), (84, hz + 1)], t, col=C(*lift(t, ('leaf_teal', 2))))
    lighthouse(s, 113, hz - 6, 18, t)
    sea(s, hz, 104, t, seed=3, glints=True)
    awning(s, t, [(-6, 84), (60, 106)], 12)
    sea(s, 104, 202, t, seed=9, glints=False)
    calm_bottom(s, 118, 2)
    bunting(s, [(-2, 4), (40, 14), (86, 8), (136, 0)], t, [('cloth_yellow', 3), ('cloth_blue', 2), ('cloth_red', 2), ('cloth_green', 2)])
    gull = gull_creature(f, t)
    s.over(gull)
    return finish(s.img(), kind, 17, avoid=lambda p: 30 < p[0] < 110 and 30 < p[1] < 60), (88, 44)


# =========================================================================== 59. Shore Seal: lounging with its pack, yawning
def seal_creature(f, t, ox, oy, sc=1.0, curve=1.0, yawn=0.0, face=True, dk=0.0, key=None):
    """A seal lying on its belly, side on and turned a little to us, facing right, in a banana curve (curve: how high head and tail
    lift): a smooth plump torpedo body thickest at the chest, the pale belly below, darker spots over the back; the hind flippers together
    at the tail; the near fore flipper planted at the chest; a small round earless head, a short whiskered muzzle, very large dark eyes.
    Placed at (ox, oy) = the middle of its belly line, sc its size."""
    key = key or t['key']; dl = t['dl'] + dk; amb = t['amb']
    X = lambda x: ox + x * sc; Y = lambda y: oy + y * sc
    spine = []
    for i, u in enumerate(np.linspace(0, 1, 16)):
        x = -42 + 76 * u
        y = -9 - 10 * curve * ((1 - u) ** 2.6) - 15 * curve * (u ** 2.8) + 2.0 * math.sin(math.pi * u)
        spine.append((X(x), Y(y)))
    radii = [sc * (3.4 + 11.2 * math.sin(math.pi * (0.10 + 0.72 * u)) ** 0.7) for u in np.linspace(0, 1, 16)]
    c = PC(key=key); bm = c.mat(f['body'], 4, max(1, min(len(PAL.ramp(f['body'])) - 4, f.get('first', 1))))
    bl = c.mat(f['belly'], 2, f.get('belly_first')); fl = c.mat(f.get('flipper', f['body']), 3, max(1, f.get('flipper_first', 1)))
    # the hind flippers, together, fanning back and up from the tail
    tx, ty = spine[0]
    c.form(c.poly([(tx + 2 * sc, ty - 1 * sc), (tx - 9 * sc, ty - 9 * sc), (tx - 11 * sc, ty - 5 * sc), (tx - 7 * sc, ty - 1 * sc), (tx - 11 * sc, ty + 2 * sc), (tx - 9 * sc, ty + 5 * sc), (tx + 2 * sc, ty + 3 * sc)]),
           fl, amb=amb, dl=dl - 0.02, sigma=1.4)
    body = c.limbm(spine, radii * 1)
    body = c.blank()
    for (x, y), r in zip(spine, radii): body |= c.ellipse(x, y, r, r * 0.92)
    L = c.shade(body, amb=amb, sigma=max(2.0, 4.0 * sc))
    c.paint(body, bm, L, dl)
    belly = c.blank()
    for (x, y), r in zip(spine, radii): belly |= c.ellipse(x, y + r * 0.62, r * 0.88, r * 0.46)
    c.paint(body & belly, bl, L, dl + 0.06)
    if f.get('spots'):
        sp = c.mat(f['spots'], 2, max(1, min(len(PAL.ramp(f['spots'])) - 2, f.get('spot_first', 1))))
        for (i, dy, r) in ((3, -0.45, 1.4), (5, -0.6, 1.8), (6, -0.2, 1.3), (8, -0.55, 2.0), (9, -0.15, 1.4), (11, -0.5, 1.6), (12, -0.1, 1.2), (7, 0.05, 1.1)):
            x, y = spine[i]; c.form(c.ellipse(x, y + radii[i] * dy, r * sc * 1.2, r * sc * 0.85) & body & ~belly, sp, sigma=0.8, dl=dl)
    if f.get('stripes'):
        sd = c.mat(f['stripes'], 2, max(1, f.get('stripe_first', 1)))
        for i in (4, 7, 10):
            x, y = spine[i]; c.paint(c.rell(x, y - radii[i] * 0.45, 1.3 * sc, radii[i] * 0.55, -10) & body & ~belly, sd, 0.45)
    if f.get('fins'):                                                         # Storm: two fins down the back
        fn = c.mat(f['fins'], 3, None)
        for i in (6, 10):
            x, y = spine[i]; r = radii[i]
            c.form(c.poly([(x - 3.5 * sc, y - r + 1.5 * sc), (x + 1.5 * sc, y - r - 7 * sc), (x + 3.5 * sc, y - r + 1.5 * sc)]), fn, sigma=1.0, dl=0.1)
    # the head, turned a little to us: a round skull, the muzzle a pale rounded pad in front
    hx, hy = spine[-1][0] + 5 * sc, spine[-1][1] - 2.5 * sc
    head = c.ellipse(hx, hy, 9.2 * sc, 8.4 * sc)
    Lh = c.shade(head, amb=amb, sigma=3.0 * sc); c.paint(head, bm, Lh, dl + 0.04)
    muz = c.ellipse(hx + 6.5 * sc, hy + 3.2 * sc, 4.8 * sc, 3.6 * sc)
    c.form(muz, bl, amb=amb, dl=dl + 0.1, sigma=1.4 * sc)
    if f.get('horns'):
        hn = c.mat(f['horns'], 3, None)
        c.form(c.poly([(hx - 3 * sc, hy - 7.0 * sc), (hx - 5 * sc, hy - 13 * sc), (hx - 0.6 * sc, hy - 7.6 * sc)]) | c.poly([(hx + 2 * sc, hy - 7.8 * sc), (hx + 2.4 * sc, hy - 14 * sc), (hx + 5 * sc, hy - 7.0 * sc)]), hn, sigma=0.9, dl=0.1)
    # the near fore flipper, planted at the chest
    fx_, fy_ = spine[12]
    c.form(c.poly([(fx_ - 3 * sc, fy_ + 4 * sc), (fx_ + 3 * sc, fy_ + 5 * sc), (fx_ + 6 * sc, fy_ + radii[12] + 1 * sc), (fx_ - 1 * sc, fy_ + radii[12] + 1.5 * sc)]), fl, amb=amb, dl=dl, sigma=1.4)
    if yawn > 0:                                                              # the yawn: the jaw dropped, pink inside
        mm = c.mat('cloth_pink', 2, 2)
        c.paint(c.poly([(hx + 4 * sc, hy + 5.0 * sc), (hx + 11 * sc, hy + 4.4 * sc), (hx + 9.5 * sc, hy + 5.0 * sc + 5 * yawn * sc), (hx + 5 * sc, hy + 5.6 * sc + 3 * yawn * sc)]), mm, 0.5)
        c.form(c.poly([(hx + 4 * sc, hy + 6.0 * sc + 3 * yawn * sc), (hx + 10 * sc, hy + 5.0 * sc + 5 * yawn * sc), (hx + 9 * sc, hy + 7.5 * sc + 5 * yawn * sc), (hx + 4.5 * sc, hy + 8.4 * sc + 3 * yawn * sc)]), bl, dl=dl, sigma=1.0)
    img = creature([layer(c)], rim=dict(dx=0.9, dy=-0.5, col=None, up=1, width=1))
    d = PC(key=key)
    ec = C(*f['eye'])
    if face:
        ex, ey = int(hx + 1.0 * sc), int(hy - 2.4 * sc)
        eye(d, ex, ey, ec, 5, 5, glint=C('foam', 1), lid=PAL.darker(C(f['body'], max(1, f.get('first', 1)) + 1), 2) if yawn else None)
        eye(d, ex + 7, ey + 0, ec, 3, 4)
        d.dots([(int(hx + 11 * sc), int(hy + 2 * sc)), (int(hx + 11 * sc) + 1, int(hy + 2 * sc)), (int(hx + 11 * sc), int(hy + 2 * sc) + 1)], C('ink', 0))
        wc = C(f.get('whisker', 'salt'), 3)
        for k_, dy_ in enumerate((0.0, 2.0)):
            d.line([(hx + 10 * sc, hy + (3.5 + dy_) * sc), (hx + 15 * sc, hy + (2.5 + dy_ * 1.4) * sc), (hx + 18 * sc, hy + (3 + dy_ * 2) * sc)], wc)
    else:
        ex, ey = int(hx + 1.5 * sc), int(hy - 2 * sc)
        eye(d, ex, ey, ec, 3, 3)
    return face_layer(img, d), (hx, hy)


def shore_seal(fi, f, base='dawn'):
    kind = form_kind(f['name']); t = TT(base, kind)
    key = (0.75, -0.55, 0.45)                                                 # soft morning light from the right
    s = Scene(t); hz = 50
    sky(s, hz)
    sun_disc(s, 122, hz - 7, 4, col=C(*lift(t, t['sun'])), halo=C(*lift(t, ('fur_cream', 3))))
    clouds(s, [(40, 26, 30, 6), (98, 14, 20, 4)], seed=4)
    headland(s, [(0, hz + 1), (0, hz - 16), (10, hz - 18), (22, hz - 12), (34, hz - 6), (44, hz - 2), (52, hz + 1)], t, col=C(*lift(t, ('crystal_violet', 3) if t['name'] == 'dawn' else t['far2'])))
    sea(s, hz, 80, t, seed=11, sun_x=122)
    for (gx, gy) in ((64, 18), (72, 22), (108, 30)):                           # gulls far off
        for dx, dy in ((-2, -1), (-1, 0), (1, 0), (2, -1)): put(s, gx + dx, gy + dy, C('ui_slate', 2))
    # the warm rock the pack lies on
    c = PC(key=key, seed=3); m = c.mat('stone_warm', 4, 1)
    top = c.poly([(-2, 76), (14, 66), (40, 62), (78, 64), (110, 60), (136, 66), (136, 82), (-2, 84)])
    front = c.poly([(-2, 82), (136, 80), (136, 210), (-2, 210)])
    c.plane(top, m, (0.5, -0.85, 0.3), amb=0.3, key=key); c.plane(front & c.rect(0, 0, 70, 300), m, (-0.3, 0.2, 0.9), amb=0.2, key=key)
    c.plane(front & c.rect(70, 0, 134, 300), m, (0.5, 0.2, 0.8), amb=0.2, key=key)
    for (a0, b0, a1, b1) in ((22, 86, 30, 100), (96, 84, 90, 99), (56, 90, 60, 104)):
        for px, py in line_pts(a0, b0 + OY, a1, b1 + OY):
            if (top | front)[py, px]: c.l[py, px] -= 0.3
    s.over(single(c, 5))
    cs = sea_cols(t)
    for x0, x1, y in ((0, 30, 102), (104, 134, 100)):
        band_wave(s, lambda x, y=y: y + 1.2 * math.sin(x * 0.5), lambda x, y=y: y + 3, cs['foam'], x0, x1)
    s.band(106, 202, C(*lift(t, ('water', 3))))
    sea(s, 106, 202, t, seed=13, glints=False)
    calm_bottom(s, 118, 2)
    # the pack: two seals behind (separate, smaller, in the rock's light), the card's seal in front
    s.set(shadow_on(s.img(), 30, 63, 16, 1.8, k=1)); s.set(shadow_on(s.img(), 103, 62, 15, 1.8, k=1))
    b1, _ = seal_creature(f, t, 30, 63, sc=0.44, curve=0.3, face=True, dk=-0.12, key=key)
    b2, _ = seal_creature(f, t, 102, 62, sc=0.42, curve=0.8, face=True, dk=-0.08, key=key)
    s.over(b1); s.over(b2)
    s.set(shadow_on(s.img(), 58, 86, 32, 2.6, k=1))
    seal, (hx, hy) = seal_creature(f, t, 56, 86, sc=0.78, curve=1.0, yawn=1.0, key=key)
    s.over(seal)
    return finish(s.img(), kind, 19, avoid=lambda p: 50 < p[0] < 120 and 40 < p[1] < 85), (hx + 3, hy)


# =========================================================================== shared: a tide pool seen from above, its rim of rock
def tide_pool_scene(s, t, pool, seed=3, rock='stone_warm', water_steps=(3, 4, 5), caustic=True):
    """A rock shelf with a tide pool in it, seen from above: the rock round the pool in a few lit planes, the pool's water in three
    steps of water_teal (deeper in its middle), clean caustic lines of light on its floor, a pale rim where water meets rock."""
    c = PC(key=t['key'], seed=seed); m = c.mat(rock, 4, 1); rng = np.random.RandomState(seed)
    full = c.rect(0, -22, 134, 210); c.paint(full, m, 0.45)
    for i in range(12):
        cx, cy = rng.rand() * 134, -20 + rng.rand() * 228; r = 14 + rng.rand() * 16
        c.plane(c.rell(cx, cy, r * 1.5, r, rng.rand() * 50 - 25) & full, m, unit([rng.rand() - 0.6, rng.rand() - 0.7, 1.0]), amb=0.3)
    s.over(render(c, 6))
    wr = 'water_teal'; d0, d1, d2 = water_steps
    s.fill(pool, C(*lift(t, (wr, d2))))
    inner = shrink(pool, 4); s.fill(inner, C(*lift(t, (wr, d1))))
    s.fill(shrink(pool, 10), C(*lift(t, (wr, d0))))
    s.fill(pool & ~shrink(pool, 1), C(*lift(t, ('foam', 0))))
    if caustic:                                                                # light netting on the floor: a few clean curved lines
        cl = C(*lift(t, (wr, d2 + 1)))
        for i in range(9):
            y0 = -10 + i * 12 + rng.rand() * 6
            pts = curve_pts([(-2, y0 + OY), (30, y0 + 4 + OY), (64, y0 - 3 + OY), (100, y0 + 5 + OY), (136, y0 + OY)])
            for j, (px, py) in enumerate(pts):
                if 0 <= px < W and 0 <= py < H and shrink(pool, 2)[py, px] and (j // 7) % 3: s.a[py, px, :3] = cl


def anemone(s, x, y, r, t, ramp='cloth_pink', first=2, seed=1):
    """A sea anemone seen from above: a darker mouth disc ringed by stubby tentacles, each a short rounded spoke lit at its tip."""
    c = PC(key=t['key'], seed=seed); m = c.mat(ramp, 3, first)
    c.form(c.ellipse(x, y, r * 0.62, r * 0.5), m, sigma=1.0, dl=-0.1)
    for i in range(12):
        a = i / 12.0 * math.tau
        c.form(c.limbm([(x + math.cos(a) * r * 0.35, y + math.sin(a) * r * 0.28), (x + math.cos(a) * r, y + math.sin(a) * r * 0.78)], [2.2, 1.8]), m, sigma=0.7, dl=0.12)
    c.add(c.ellipse(x, y, r * 0.3, r * 0.22), -0.4)
    s.over(single(c, 1))


def starfish(s, x, y, r, t, ramp='cloth_orange', first=2, ang=0.3):
    c = PC(key=t['key']); m = c.mat(ramp, 3, first); st = c.blank()
    for i in range(5):
        a = ang + i / 5.0 * math.tau
        st |= c.poly([(x + math.cos(a + 0.5) * r * 0.32, y + math.sin(a + 0.5) * r * 0.32), (x + math.cos(a) * r, y + math.sin(a) * r), (x + math.cos(a - 0.5) * r * 0.32, y + math.sin(a - 0.5) * r * 0.32)])
    st |= c.ellipse(x, y, r * 0.36, r * 0.36)
    c.form(st, m, sigma=1.2, dl=0.05); s.over(single(c, 1))


def shell_bit(s, x, y, t, ramp='fur_cream', first=2, w=3):
    c = PC(key=t['key']); m = c.mat(ramp, 2, first); c.form(c.ellipse(x, y, w, w * 0.7) & c.rect(0, -30, 134, y + w * 0.3), m, sigma=0.8)
    s.over(single(c, 1))


def fish(s, x, y, t, d=1, ramp='cloth_orange', first=2):
    """A little fish darting (d = +1 right, -1 left): a body, a forked tail, a dark eye."""
    c = PC(key=t['key']); m = c.mat(ramp, 2, first)
    body = c.ellipse(x, y, 3.2, 1.5) | c.poly([(x - d * 2.5, y), (x - d * 5.5, y - 2), (x - d * 5, y), (x - d * 5.5, y + 2)])
    c.form(body, m, sigma=0.8, dl=0.1); img = single(c, 1); s.over(img); put(s, x + d * 1.6, y - 0.5, C('ink', 0))


# =========================================================================== 60. Reef Jelly: drifting low over a tide pool
def reef_jelly_creature(f, t, cx=66.0, top=10.0, Wb=17.0, Hb=30.0, water=86.0):
    """The jelly seen from a little above and in front, its bell's face turned up to us: a tall thimble-shaped bell, spotted, with a
    scalloped rim; four long frilly ribbons from under the middle; eight thin tentacles from round the rim trailing down into the pool;
    two small eyes on the front of the bell."""
    key = t['key']; dl = t['dl']; amb = t['amb'] + 0.1; layers = []
    bell_r = f['bell']; rim_r = f.get('rim', bell_r)
    rim_y = top + Hb
    tc0 = C(f['tent'], min(len(PAL.ramp(f['tent'])) - 1, f.get('tent_step', 1) + 2)); tc1 = C(f['tent'], min(len(PAL.ramp(f['tent'])) - 1, f.get('tent_step', 1) + 3))
    # -- tentacles (thin, their own line), far ones first; they reach the water
    c = PC(key=key)
    for i in range(8):
        u = (i + 0.5) / 8 * 2 - 1
        x0 = cx + u * Wb * 0.86; y0 = rim_y - 0.5
        pts = []
        for j in range(9):
            tt = j / 8.0; y = y0 + tt * (water - y0 + 1)
            x = x0 + u * 10 * tt + 2.2 * math.sin(tt * 5.0 + i * 1.3)
            pts.append((x, y))
        c.line(pts, tc0 if i % 2 else tc1)
    layers.append(layer(c))
    # -- the four frilly ribbons from under the middle: pale wavy bands that narrow as they go, their edges ruffled
    c = PC(key=key); am = c.mat(f['arms'], 3, max(1, min(len(PAL.ramp(f['arms'])) - 3, f.get('arms_first', 1) + 2)))
    for j, (s_, ln) in enumerate(((-0.5, 44), (-0.16, 54), (0.18, 50), (0.52, 40))):
        pts = []
        for k_ in range(12):
            tt = k_ / 11.0; pts.append((cx + s_ * Wb * 0.9 + 3.6 * math.sin(tt * 6.8 + j * 1.7) * tt + s_ * 7 * tt, rim_y - 2 + tt * ln))
        widths = [max(1.2, 4.0 - 2.8 * (k_ / 11.0)) + (1.0 if k_ % 2 else 0.0) for k_ in range(12)]
        c.form(c.limbm(pts, widths), am, amb=amb + 0.1, dl=dl + 0.06 - 0.06 * (j % 2), sigma=1.0)
    layers.append(layer(c))
    # -- the bell: a tall dome, translucent at its rim (a lighter band), spotted, a scalloped skirt
    c = PC(key=key); bm = c.mat(bell_r, 4, max(1, min(len(PAL.ramp(bell_r)) - 4, f.get('first', 1)))); rm = c.mat(rim_r, 2, None)
    bell = (c.ellipse(cx, top + Hb * 0.55, Wb * 0.95, Hb * 0.58) | c.rect(cx - Wb, top + Hb * 0.55, cx + Wb, rim_y)) & c.rect(0, -30, 134, rim_y)
    bell |= c.ellipse(cx, rim_y - 0.5, Wb, 2.6)
    L = c.shade(bell, amb=amb, sigma=5.0); c.paint(bell, bm, L, dl)
    for i in range(6):
        x = cx - Wb + (i + 0.5) * (2 * Wb) / 6
        sc_ = c.ellipse(x, rim_y + 1.0, Wb / 6 + 0.4, 2.4)
        c.form(sc_, rm, sigma=1.0, dl=dl + 0.15)
    c.paint(bell & c.rect(0, rim_y - 5, 134, rim_y - 1) & ~c.ellipse(cx, top + Hb * 0.4, Wb * 0.62, Hb * 0.8), rm, 0.55 + dl)
    if f.get('spots'):
        sp = c.mat(f['spots'], 2, max(1, min(len(PAL.ramp(f['spots'])) - 2, f.get('spot_first', 1))))
        for (dx, dy, r) in ((-0.5, 0.25, 2.2), (0.35, 0.18, 1.8), (-0.1, 0.06, 1.5), (0.62, 0.48, 1.6), (-0.66, 0.6, 1.6), (0.12, 0.42, 1.3)):
            c.form(c.ellipse(cx + dx * Wb, top + dy * Hb, r, r * 0.85) & bell, sp, sigma=0.8, dl=dl)
    if f.get('crest'):
        cr = c.mat(f['crest'], 3, None)
        for dx in (-0.45, 0.0, 0.45):
            x = cx + dx * Wb; y = top + Hb * 0.55 - Hb * 0.58 * math.sqrt(max(0.0, 1 - (dx / 0.95) ** 2)) + 1.5
            c.form(c.poly([(x - 3, y + 3), (x - 0.5, y - 5), (x + 3, y + 3)]), cr, sigma=0.9, dl=0.1)
    if f.get('horns'):
        hn = c.mat(f['horns'], 3, None)
        for s_ in (-1, 1):
            x = cx + s_ * Wb * 0.42
            c.form(c.poly([(x - 2.2, top + 4), (x + s_ * 1.5, top - 5), (x + 2.2, top + 4)]), hn, sigma=0.9, dl=0.1)
    layers.append(layer(c))
    img = creature(layers, rim=dict(dx=0.4, dy=-1.0, col=None, up=1, width=1))
    d = PC(key=key); ec = C(*f['eye'])
    for s_ in (-1, 1):
        ex = int(cx + s_ * 4.5) - 1; eye(d, ex, int(top + Hb * 0.56), ec, 3, 4, glint=C('foam', 1) if f['eye'][0] == 'ink' else None)
    return face_layer(img, d)


def reef_jelly(fi, f, base='day'):
    kind = form_kind(f['name']); t = TT(base, kind)
    s = Scene(t)
    pool = ellipse_mask(W, H, 66, 92 + OY, 74, 40) | ellipse_mask(W, H, 30, 118 + OY, 40, 30)
    tide_pool_scene(s, t, pool, seed=4)
    for (ax, ay, r, rp) in ((16, 52, 6, 'cloth_pink'), (116, 60, 7, 'leaf'), (124, 104, 5, 'cloth_pink'), (8, 92, 5, 'leaf_teal')):
        anemone(s, ax, ay, r, t, ramp=rp, first=2, seed=ax)
    starfish(s, 108, 40, 6, t)
    for (sx, sy) in ((30, 36), (94, 26), (120, 84)): shell_bit(s, sx, sy, t)
    for (fx_, fy_, d) in ((40, 96, -1), (98, 100, 1), (88, 110, 1)): fish(s, fx_, fy_, t, d)
    # where the tentacles touch the water: rings
    rc = C(*lift(t, ('water_teal', 6)))
    for x in range(42, 92, 2):
        put(s, x, 86 + 0.6 * math.sin(x * 0.7), rc)
    # its shadow on the pool floor, offset down and right (the sun is high, a little left)
    s.set(steps(s.img(), ellipse_mask(W, H, 74, 104 + OY, 18, 5) & pool, -1))
    jelly = reef_jelly_creature(f, t)
    s.over(jelly)
    calm_bottom(s, 128, 2)
    return finish(s.img(), kind, 23, avoid=lambda p: 40 < p[0] < 92 and 0 < p[1] < 60), (66, 27)


# =========================================================================== 61. Tidepool Snail: curious, on the lip of a tide pool
def snail_creature(f, t, ox=0.0, oy=0.0, sc=1.0):
    """The snail facing left and toward us, low macro camera: a soft flat foot longer than the shell, rising at the front into the
    head; two long eye-stalks bent toward us with an eye at each tip, two short feelers below; one whelk shell coiled on the back, a
    teal band spiralling in to its centre, the opening low at the front."""
    key = t['key']; dl = t['dl']; amb = t['amb']; layers = []
    X = lambda x: 70 + (x - 70) * sc + ox; Y = lambda y: 80 + (y - 80) * sc + oy; S_ = lambda v: v * sc
    body_r = f['body']; bf = max(1, f.get('first', 1))
    # -- the far eye-stalk and feeler (behind the head)
    c = PC(key=key); bm = c.mat(body_r, 3, min(len(PAL.ramp(body_r)) - 3, bf))
    c.form(c.limbm([(X(36), Y(62)), (X(30), Y(50)), (X(28), Y(42))], [S_(3.4), S_(2.6), S_(2.2)]), bm, dl=dl - 0.16, amb=amb, sigma=1.0)
    c.form(c.ellipse(X(27.5), Y(40.5), S_(2.6), S_(2.6)), bm, dl=dl - 0.1, amb=amb, sigma=1.0)
    layers.append(layer(c))
    # -- the foot: a long low soft sole from the head back to a tapering tail on the right
    c = PC(key=key); bm = c.mat(body_r, 3, min(len(PAL.ramp(body_r)) - 3, bf))
    foot = c.poly([(X(28), Y(78)), (X(30), Y(68)), (X(36), Y(62)), (X(44), Y(61)), (X(54), Y(70)), (X(84), Y(73)), (X(112), Y(76)), (X(124), Y(79)), (X(112), Y(81)), (X(40), Y(81))])
    c.form(foot | c.ellipse(X(36), Y(70), S_(9), S_(9)), bm, amb=amb, dl=dl, sigma=3.0)
    c.add(c.rect(0, Y(78), 134, Y(82)) & (foot | c.ellipse(X(36), Y(70), S_(9), S_(9))), -0.12)
    for xx in range(int(X(48)), int(X(118)), int(9 * sc)):                              # the sole's soft ripples
        c.add(c.rect(xx, Y(76), xx + 3, Y(80)) & foot, -0.14)
    if f.get('horns'):
        hn = c.mat(f['horns'], 3, None); c.form(c.poly([(X(40), Y(63)), (X(44), Y(54)), (X(46), Y(63))]), hn, sigma=0.8, dl=0.1)
    layers.append(layer(c))
    # -- the shell on its back
    c = PC(key=key); shm = c.mat(f['shell'], 4, max(1, min(len(PAL.ramp(f['shell'])) - 4, f.get('shell_first', 1)))); bn = c.mat(f['band'], 3, max(1, min(len(PAL.ramp(f['band'])) - 3, f.get('band_first', 1))))
    lip = c.mat(f['lip'], 2, f.get('lip_first'))
    scx, scy, R = X(76), Y(50), S_(22.0)
    sm = c.ellipse(scx, scy, R, R * 0.94)
    c.ball(sm, shm, scx - R * 0.45, scy - R * 0.7, R * 1.35, R * 1.35, amb=amb, base=dl)
    pts = []
    for tt in np.linspace(0, 1, 120):
        th = 0.4 + tt * 2.15 * 2 * math.pi; r = R * (0.84 - 0.70 * tt)
        pts.append((scx + r * math.cos(th), scy + r * 0.94 * math.sin(th)))
    band = c.blank()
    for i in range(len(pts) - 1): band |= c.seg(pts[i], pts[i + 1], S_(4.6 - 2.8 * i / len(pts)))
    c.paint(band & sm, bn, c.shade(sm, amb=amb + 0.05, sigma=6.0), dl)
    c.paint(c.ellipse(scx + 0.5, scy + 0.5, 1.6, 1.5), shm, 0.1)
    c.paint(c.ellipse(scx - R * 0.62, scy + R * 0.62, S_(5.2), S_(3.0)) & sm, lip, 0.4 + dl)              # the opening, low at the front
    if f.get('spots'):
        sp = c.mat(f['spots'], 2, max(1, f.get('spot_first', 1)))
        for (dx, dy) in ((-8, -10), (6, -15), (13, -3), (-14, 2), (4, 12)): c.form(c.ellipse(scx + dx, scy + dy, 1.8, 1.5) & sm & ~band, sp, sigma=0.6)
    if f.get('spikes'):
        sp = c.mat(f['spikes'], 3, 2)
        for a in (-2.5, -1.95, -1.4, -0.85):
            px, py = scx + R * math.cos(a), scy + R * 0.94 * math.sin(a)
            c.form(c.poly([(px - 2.6 * math.sin(a) * -1 - 2.0, py + 1.5), (px + math.cos(a) * 7, py + math.sin(a) * 7), (px + 2.0, py + 1.5)]), sp, sigma=0.9, dl=0.15)
    layers.append(layer(c))
    # -- the near eye-stalk and feeler, bent toward us
    c = PC(key=key); bm = c.mat(body_r, 3, min(len(PAL.ramp(body_r)) - 3, bf))
    c.form(c.limbm([(X(32), Y(64)), (X(24), Y(54)), (X(18), Y(47))], [S_(4.0), S_(3.0), S_(2.6)]), bm, dl=dl + 0.02, amb=amb, sigma=1.0)
    c.form(c.ellipse(X(17), Y(45), S_(3.2), S_(3.2)), bm, dl=dl + 0.08, amb=amb, sigma=1.0)
    c.form(c.limbm([(X(29), Y(71)), (X(22), Y(73)), (X(18), Y(76))], [S_(3.0), S_(2.4), S_(1.8)]), bm, dl=dl, amb=amb, sigma=0.8)
    layers.append(layer(c))
    img = creature(layers, rim=dict(dx=0.6, dy=-1.0, col=None, up=1, width=1))
    d = PC(key=key)
    eye(d, X(15.5) - 1, Y(43.5) - 1, C('ink', 0), 5, 5, glint=C('foam', 1)); eye(d, X(26.5) - 1, Y(39.5) - 1, C('ink', 0), 4, 4, glint=C('foam', 1))
    d.dots([(X(27), Y(72)), (X(28), Y(73))], PAL.darker(C(body_r, bf), 2))                           # its small mouth
    return face_layer(img, d)


def tidepool_snail(fi, f, base='day'):
    kind = form_kind(f['name']); t = TT(base, kind)
    s = Scene(t); hz = 30
    sky(s, hz)
    sea(s, hz, 46, t, seed=5)
    # the near rock: the pool's lip runs across the picture, the snail climbing it; the pool below to the left
    c = PC(key=t['key'], seed=5); m = c.mat('stone_warm', 4, 1)
    top = c.poly([(-2, 52), (30, 48), (70, 46), (110, 48), (136, 46), (136, 84), (-2, 88)])
    c.plane(top, m, (-0.3, -0.9, 0.4), amb=0.32)
    front = c.poly([(-2, 86), (136, 82), (136, 210), (-2, 210)])
    c.plane(front & c.rect(0, 0, 60, 300), m, (-0.4, 0.2, 0.9), amb=0.2); c.plane(front & c.rect(60, 0, 134, 300), m, (0.3, 0.2, 0.9), amb=0.2)
    s.over(single(c, 5))
    pool = ellipse_mask(W, H, 24, 112 + OY, 46, 18)
    s.fill(pool, C(*lift(t, ('water_teal', 4)))); s.fill(shrink(pool, 4), C(*lift(t, ('water_teal', 3)))); s.fill(pool & ~shrink(pool, 1), C('foam', 0))
    for (ax, ay, r, rp) in ((10, 62, 5, 'cloth_pink'), (124, 58, 5, 'leaf'), (118, 94, 6, 'cloth_pink')):
        anemone(s, ax, ay, r, t, ramp=rp, first=2, seed=ax)
    starfish(s, 106, 66, 7, t, ang=0.9)
    for (sx, sy) in ((52, 56), (8, 76)): shell_bit(s, sx, sy, t)
    # the shining trail behind it, back to the right edge
    tr = C(*lift(t, ('mithril', 5))); tr2 = C(*lift(t, ('mithril', 4)))
    for x in range(110, 136):
        put(s, x, 80 + (x - 110) * -0.05, tr2); put(s, x, 81 + (x - 110) * -0.05, tr if x % 4 else tr2)
    s.set(shadow_on(s.img(), 92, 87, 50, 2.6, k=1))
    snail = snail_creature(f, t, ox=18, oy=6, sc=1.15)
    s.over(snail)
    calm_bottom(s, 120, 2)
    return finish(s.img(), kind, 29, avoid=lambda p: 8 < p[0] < 134 and 10 < p[1] < 92), (26, 42)


# =========================================================================== 62. Surf Otter: floating on its back, cracking a shell
def kelp(s, pts, t, w=4.0, seed=1, floats=True):
    """A floating kelp frond along a path (master points): a broad flat ribbon, its midrib a step lighter, ruffled at the edges, with a
    round gas float at its root."""
    c = PC(key=t['key'], seed=seed); dark = t['name'] in ('night', 'dusk')
    m = c.mat('reed' if not dark else 'leaf_dark', 3, 1)
    q = c.curve(pts, 12)
    widths = [w * (0.55 + 0.45 * math.sin(math.pi * i / max(1, len(q) - 1))) + (0.8 if i % 4 < 2 else 0.0) for i in range(len(q))]
    rib = c.limbm(q, widths); c.form(rib, m, sigma=1.4, dl=-0.05)
    c.paint(c.limbm(q[1:-2], [1.2] * len(q[1:-2])) & rib, m, 0.75)
    if floats:
        x, y = q[0]; c.form(c.ellipse(x, y, 2.6, 2.4), m, sigma=0.8, dl=0.15)
    s.over(single(c, 2))


def otter_creature(f, t):
    """The otter floating on its back, seen from above: its big round head at the lower left looking up at us with a grin, the chest
    and belly running up to the right (pale face, throat and chest), a flat stone on its chest and a clam held up in both forepaws to
    crack on it; the two hind feet lifted either side of the tail, their webbed soles toward us; the thick tail floating beyond."""
    key = t['key']; dl = t['dl']; amb = t['amb']; layers = []
    bd_r = f['body']; bf = max(1, f.get('first', 1)); pl_r = f['pale']; pf = f.get('pale_first')
    nb = len(PAL.ramp(bd_r)); BM = (bd_r, 3, min(nb - 3, bf))
    # -- the tail and the hind feet (furthest from us)
    c = PC(key=key); bm = c.mat(*BM)
    c.form(c.limbm(c.curve([(96, 30), (108, 20), (118, 14), (128, 6)], 6), [15, 12, 8, 4]), bm, amb=amb, dl=dl - 0.06, sigma=2.0)
    for (hx_, hy_, ang) in ((90, 25, -115), (101, 35, 5)):
        a_ = math.radians(ang); ux, uy = math.cos(a_), math.sin(a_); nx, ny = -uy, ux
        foot = c.poly([(hx_ - nx * 3, hy_ - ny * 3), (hx_ + ux * 9 - nx * 5, hy_ + uy * 9 - ny * 5), (hx_ + ux * 11, hy_ + uy * 11), (hx_ + ux * 9 + nx * 5, hy_ + uy * 9 + ny * 5), (hx_ + nx * 3, hy_ + ny * 3)])
        c.form(foot, bm, amb=amb, dl=dl - 0.02, sigma=1.2)
        for j in (-1, 0, 1):                                                  # the toes' seams
            for px, py in line_pts(hx_ + ux * 4 + nx * j * 2.4, hy_ + uy * 4 + ny * j * 2.4 + OY, hx_ + ux * 9.5 + nx * j * 3.6, hy_ + uy * 9.5 + ny * j * 3.6 + OY):
                if foot[py, px]: c.l[py, px] -= 0.25
    layers.append(layer(c))
    # -- the body: chest and belly up, foreshortened toward the hips (further from us)
    c = PC(key=key); bm = c.mat(*BM); pm = c.mat(pl_r, 3, pf)
    body = c.limbm(c.curve([(48, 66), (66, 52), (84, 38), (98, 30)], 8), [34, 32, 26, 18])
    Lb = c.shade(body, amb=amb, sigma=6.0); c.paint(body, bm, Lb, dl)
    chest = c.limbm(c.curve([(48, 64), (64, 52), (76, 44)], 8), [24, 18, 9]) & body
    c.paint(chest, pm, Lb, dl + 0.1)
    if f.get('stripes'):
        sd = c.mat(f['stripes'], 2, max(1, f.get('stripe_first', 1)))
        for (x0, y0) in ((74, 30), (84, 26), (92, 22), (88, 50), (96, 42)):
            c.paint(c.rell(x0, y0 + 6, 1.6, 4.5, 50) & body & ~chest, sd, 0.4)
    if f.get('crystals'):
        cr = c.mat(f['crystals'], 3, None)
        for (x, y) in ((70, 34), (80, 27), (90, 21)):
            c.form(c.poly([(x - 3, y + 3), (x - 2.5, y - 6), (x + 1, y - 1), (x + 3, y + 3)]), cr, sigma=0.8, dl=0.15)
    layers.append(layer(c))
    # -- the stone on its chest, the clam in its forepaws
    c = PC(key=key); sm = c.mat('stone', 3, 2); bm = c.mat(*BM); cl = c.mat('fur_cream', 3, 1)
    c.form(c.rell(66, 52, 10, 6.5, -36), sm, amb=amb, dl=dl, sigma=2.4)
    clam = c.rell(60, 43, 5.4, 4.2, -20)
    c.form(clam, cl, sigma=1.2, dl=dl + 0.12)
    for i in range(3):
        for px, py in line_pts(57 + i * 2.4, 40 + OY, 58 + i * 2.6, 46.5 + OY):
            if clam[py, px]: c.l[py, px] -= 0.25
    for (sh_, pw) in (((48, 52), (56, 43)), ((70, 62), (64, 47))):              # the forepaws from each shoulder, gripping the clam
        c.form(c.limbm([sh_, pw], [7.0, 5.4]), bm, amb=amb, dl=dl + 0.02, sigma=1.4)
        c.form(c.ellipse(pw[0], pw[1], 3.4, 3.0), bm, amb=amb, dl=dl + 0.08, sigma=1.0)
    layers.append(layer(c))
    # -- the head: big and round, its face turned up to us; small round ears low on its sides; a broad pale muzzle
    c = PC(key=key); bm = c.mat(*BM); pm = c.mat(pl_r, 3, pf)
    hx, hy = 36, 70
    for (ex_, ey_) in ((24, 60), (48, 79)):
        c.form(c.ellipse(ex_, ey_, 3.6, 3.4), bm, dl=dl - 0.06, sigma=1.0)
    head = c.ellipse(hx, hy, 15.5, 14.5)
    Lh = c.shade(head, amb=amb, sigma=5.0); c.paint(head, bm, Lh, dl + 0.02)
    face = (c.ellipse(hx - 2, hy + 2, 12, 11) | c.ellipse(hx - 5, hy + 6, 9, 7)) & head
    c.paint(face, pm, Lh, dl + 0.14)
    if f.get('horns'):
        hn = c.mat(f['horns'], 3, None)
        for (bx_, by_, tx_, ty_) in ((32, 57, 34, 47), (42, 60, 48, 52)):
            c.form(c.poly([(bx_ - 2.5, by_ + 1), (tx_, ty_), (bx_ + 2.5, by_)]), hn, sigma=0.8, dl=0.1)
    layers.append(layer(c))
    img = creature(layers, rim=dict(dx=-0.6, dy=-0.8, col=None, up=1, width=1))
    d = PC(key=key); ec = C(*f['eye'])
    eye(d, 28, 63, ec, 4, 4, glint=C('foam', 1)); eye(d, 39, 65, ec, 4, 4, glint=C('foam', 1))
    mx, my = 30, 74
    d.dots([(mx, my - 1), (mx + 1, my - 1), (mx + 2, my - 1), (mx + 3, my - 1), (mx + 1, my), (mx + 2, my)], C('ink', 0))      # the button nose
    mouth = PAL.darker(C(pl_r, 1), 1)
    d.dots([(mx - 3, my + 3), (mx - 2, my + 4), (mx - 1, my + 5), (mx, my + 5), (mx + 1, my + 5), (mx + 2, my + 5), (mx + 3, my + 5), (mx + 4, my + 4), (mx + 5, my + 3)], mouth)
    d.dots([(mx + 1, my + 1), (mx + 2, my + 1), (mx + 1, my + 2), (mx + 2, my + 2), (mx + 1, my + 3), (mx + 2, my + 3), (mx + 1, my + 4), (mx + 2, my + 4)], mouth)
    wc = C('salt', 3) if f['name'] not in ('Pale', 'Frost', 'Gilded') else C('stone', 2)
    for dy_ in (0, 3):
        d.line([(mx - 3, my + dy_), (mx - 10, my - 1 + dy_), (mx - 15, my + 1 + dy_ * 1.4)], wc)
        d.line([(mx + 6, my + dy_), (mx + 12, my - 1 + dy_ * 1.2), (mx + 17, my + dy_ * 1.6)], wc)
    return face_layer(img, d), (34, 66)


def surf_otter(fi, f, base='day'):
    kind = form_kind(f['name']); t = TT(base, kind)
    s = Scene(t)
    cs = sea_cols(t)
    s.band(-22, 210, cs['mid'])
    for i in range(14):                                                        # the gentle swell: long, soft bands of lighter and darker water
        y = -18 + i * 16
        band_wave(s, lambda x, y=y: y + 3 * math.sin(x * 0.05 + i), lambda x, y=y: y + 6 + 3 * math.sin(x * 0.05 + i + 0.4), cs['near'] if i % 2 else cs['far'])
    pts = scatter_pts(0, -20, 134, 200, 70, 7, 5)
    for i, (x, y) in enumerate(pts): hline(s, x, x + 1 + i % 3, y, cs['glint'] if i % 4 else cs['foam'])
    kelp(s, [(4, 6), (16, 14), (28, 10), (40, 18)], t, seed=2)
    kelp(s, [(130, 66), (120, 78), (116, 92), (126, 102)], t, seed=3)
    kelp(s, [(2, 98), (14, 92), (24, 100), (36, 106)], t, seed=4)
    kelp(s, [(70, -18), (84, -8), (98, -10), (112, -20)], t, seed=5)
    kelp(s, [(110, 140), (96, 150), (86, 166)], t, seed=6)
    # a soft ring of calmer, lighter water round it
    for k_, (rx, ry) in enumerate(((60, 44), (56, 40))):
        s.set(steps(s.img(), ellipse_mask(W, H, 72, 48 + OY, rx, ry) & ~ellipse_mask(W, H, 72, 48 + OY, rx - 1.5, ry - 1.5), 1))
    otter, foc = otter_creature(f, t)
    s.over(otter)
    calm_bottom(s, 124, 2)
    return finish(s.img(), kind, 31, avoid=lambda p: 10 < p[0] < 120 and 0 < p[1] < 96), foc


# =========================================================================== 63. Sea Serpent: rising beside the wreck in a storm
def serpent_creature(f, t, base=(102, 108), head=(58, 30)):
    """The serpent rearing out of the storm sea facing left: one continuous neck rising from the water in a curve to a long head with
    the jaws open (spraying water), the pale plated belly on the front of the neck, darker bands across the blue back, a tall gold
    fin-sail rooted along the back of the neck, gold webbed ear-fins behind the jaw, eyes at the sides, two long whiskers at the snout.
    Further back, a hump of its body and the fluke of its tail break the water, in order."""
    key = (-0.4, -0.7, 0.55); dl = t['dl']; amb = t['amb']; layers = []
    bd_r = f['body']; bl_r = f['belly']; fn_r = f['fin']
    bm_args = (bd_r, 4, max(1, min(len(PAL.ramp(bd_r)) - 4, f.get('first', 1))))
    # -- far: the hump and the tail fluke out in the water to the right (small: further off)
    c = PC(key=key); bm = c.mat(*bm_args); fm = c.mat(fn_r, 3, max(1, min(len(PAL.ramp(fn_r)) - 3, f.get('fin_first', 1))))
    hump = c.limbm(c.curve([(108, 74), (116, 64), (126, 66), (132, 74)], 8), [6, 7, 7, 6]) & c.rect(0, -30, 134, 73)
    c.form(hump, bm, amb=amb, dl=dl - 0.12, sigma=1.6)
    c.form(c.poly([(120, 63), (124, 56), (128, 63)]), fm, sigma=0.8, dl=dl - 0.05)
    layers.append(layer(c))
    # -- the neck: a curve from the water up and over to the head; the sail along its back (the right / outer side of the curve)
    c = PC(key=key); bm = c.mat(*bm_args); bl = c.mat(bl_r, 2, f.get('belly_first')); fm = c.mat(fn_r, 3, max(1, min(len(PAL.ramp(fn_r)) - 3, f.get('fin_first', 1))))
    spine = c.curve([base, (110, 84), (104, 56), (88, 36), (70, 28), (head[0] + 6, head[1] + 2)], 10)
    n = len(spine); radii = [12.0 - 5.0 * (i / (n - 1.0)) for i in range(n)]
    # the sail: rooted along the outer side of the neck, tallest in its middle, webbed with darker spines
    nrm = []
    for i in range(n):
        a = spine[max(0, i - 1)]; b = spine[min(n - 1, i + 1)]; dx, dy = b[0] - a[0], b[1] - a[1]; L = math.hypot(dx, dy) or 1
        nrm.append((-dy / L, dx / L))                                       # the normal toward the back of the neck (the outer side of the curve)
    inner = []; outer = []
    for i in range(int(n * 0.22), int(n * 0.86)):
        x, y = spine[i]; r = radii[i]; nx, ny = nrm[i]; hgt = 9.5 * max(0.0, math.sin(math.pi * (i - n * 0.22) / (n * 0.64))) ** 0.7
        hgt *= 1.0 if (i % 4 == 0) else 0.72                                   # webbing scalloped between the spines
        inner.append((x + nx * r * 0.5, y + ny * r * 0.5)); outer.append((x + nx * (r + hgt), y + ny * (r + hgt) - hgt * 0.2))
    sail = c.poly(inner + outer[::-1])
    c.form(sail, fm, amb=amb + 0.05, dl=dl + 0.05, sigma=2.0)
    i0 = int(n * 0.22)
    for j in range(0, len(outer)):
        if (j + i0) % 4: continue
        for px, py in line_pts(inner[j][0], inner[j][1] + OY, outer[j][0], outer[j][1] + OY):
            if 0 <= px < W and 0 <= py < H and sail[py, px]: c.l[py, px] -= 0.45
    neck = c.blank()
    for (x, y), r in zip(spine, radii): neck |= c.ellipse(x, y, r, r)
    Ln = c.shade(neck, amb=amb, sigma=5.0); c.paint(neck, bm, Ln, dl)
    belly = c.blank()
    for (x, y), r, (nx, ny) in zip(spine, radii, nrm): belly |= c.ellipse(x - nx * r * 0.55, y - ny * r * 0.55, r * 0.55, r * 0.55)
    c.paint(belly & neck, bl, Ln, dl + 0.08)
    for i in range(3, n - 4, 5):                                               # the belly plates: level seams across the pale front
        x, y = spine[i]; nx, ny = nrm[i]; r = radii[i]
        for px, py in line_pts(x - nx * r, y - ny * r + OY, x - nx * r * 0.2 + ny * 2, y - ny * r * 0.2 - nx * 2 + OY):
            if 0 <= px < W and 0 <= py < H and (belly & neck)[py, px]: c.l[py, px] -= 0.25
    for i in range(2, n - 6, 6):                                               # darker bands across the back
        x, y = spine[i]; nx, ny = nrm[i]; r = radii[i]
        c.add(c.ellipse(x + nx * r * 0.45, y + ny * r * 0.45, r * 0.5, r * 0.5) & neck & ~belly, -0.22)
    if f.get('spots'):
        sp = c.mat(f['spots'][0], 2, max(1, f['spots'][1]))
        for i in range(3, n - 4, 4):
            x, y = spine[i]; nx, ny = nrm[i]; c.form(c.ellipse(x + nx * radii[i] * 0.4, y + ny * radii[i] * 0.4, 1.8, 1.6) & neck & ~belly, sp, sigma=0.6)
    layers.append(layer(c))
    # -- the head: a long head facing left, the jaws open (upper jaw up, lower down), fangs, an ear-fin behind the jaw
    c = PC(key=key); bm = c.mat(*bm_args); bl = c.mat(bl_r, 2, f.get('belly_first')); fm = c.mat(fn_r, 3, max(1, min(len(PAL.ramp(fn_r)) - 3, f.get('fin_first', 1))))
    mo = c.mat('cloth_red', 2, 1); th = c.mat('salt', 2, 2)
    hx, hy = head
    ef = c.poly([(hx + 12, hy + 2), (hx + 22, hy - 8), (hx + 24, hy - 2), (hx + 26, hy + 4), (hx + 17, hy + 7)])
    c.form(ef, fm, amb=amb, dl=dl + 0.05, sigma=1.4)
    for (a0, b0, a1, b1) in ((hx + 14, hy + 3, hx + 22, hy - 6), (hx + 15, hy + 5, hx + 24, hy + 1)):
        for px, py in line_pts(a0, b0 + OY, a1, b1 + OY):
            if ef[py, px]: c.l[py, px] -= 0.3
    skull = c.poly([(hx + 14, hy - 6), (hx - 4, hy - 9), (hx - 22, hy - 12), (hx - 26, hy - 9), (hx - 22, hy - 5), (hx - 4, hy - 1), (hx + 14, hy + 4)])
    jaw = c.poly([(hx + 12, hy + 3), (hx - 4, hy + 4), (hx - 20, hy + 9), (hx - 22, hy + 12), (hx - 16, hy + 12), (hx - 2, hy + 9), (hx + 13, hy + 8)])
    mouth = c.poly([(hx - 22, hy - 5), (hx - 4, hy - 1), (hx + 8, hy + 2), (hx - 4, hy + 4), (hx - 20, hy + 9)])
    c.paint(mouth, mo, 0.45)
    c.form(jaw, bm, amb=amb, dl=dl - 0.04, sigma=1.6)
    c.paint(jaw & c.poly([(hx + 12, hy + 6), (hx - 18, hy + 11), (hx - 16, hy + 13), (hx + 13, hy + 9)]), bl, 0.5 + dl)
    c.form(skull | c.ellipse(hx + 8, hy - 1, 9, 7.5), bm, amb=amb, dl=dl + 0.04, sigma=2.4)
    for (x0, up) in ((hx - 18, True), (hx - 10, True), (hx - 15, False), (hx - 7, False)):        # fangs: curved in
        if up: c.paint(c.poly([(x0 - 1.2, hy - 6 + (x0 - hx) * -0.05), (x0 + 1.2, hy - 5 + (x0 - hx) * -0.05), (x0 + 0.5, hy - 1.5)]), th, 0.6)
        else: c.paint(c.poly([(x0 - 1.2, hy + 7.2), (x0 + 1.2, hy + 6.4), (x0, hy + 3.4)]), th, 0.5)
    if f.get('horns'):
        hn = c.mat(f['horns'], 3, None)
        c.form(c.poly([(hx + 2, hy - 8), (hx + 9, hy - 18), (hx + 7, hy - 7)]) | c.poly([(hx + 8, hy - 7), (hx + 16, hy - 15), (hx + 13, hy - 5)]), hn, sigma=0.9, dl=0.1)
    layers.append(layer(c))
    img = creature(layers, rim=dict(dx=0.7, dy=-0.7, col='light_cool', up=2, width=1))
    d = PC(key=key); ec = C(*f['eye'])
    eye(d, int(hx - 3), int(hy - 8), ec, 4, 3, glint=None); d.dot(hx - 2, hy - 7, C('ink', 0)); d.dot(hx - 1, hy - 7, C('ink', 0))
    d.dots([(hx - 24, hy - 10), (hx - 23, hy - 10)], C('ink', 1))                                     # the nostril
    wc = C(fn_r, min(len(PAL.ramp(fn_r)) - 1, f.get('fin_first', 1) + 2))
    d.line([(hx - 22, hy - 8), (hx - 30, hy - 4), (hx - 36, hy + 4), (hx - 38, hy + 12)], wc)
    d.line([(hx - 20, hy - 6), (hx - 27, hy + 1), (hx - 30, hy + 10)], wc)
    return face_layer(img, d), (hx - 2, hy - 6)


def sea_serpent(fi, f, base='storm'):
    kind = form_kind(f['name']); t = TT(base, kind)
    s = Scene(t); hz = 62
    sky(s, hz, wave=2.0)
    clouds(s, [(30, 12, 40, 10), (96, 2, 50, 10), (70, 40, 34, 7)], seed=9)
    flash = t['name'] in ('storm', 'night', 'dusk', 'overcast')
    if flash:                                                                  # the lightning behind: a jagged bolt, a pale glow round it
        bolt = [(112, -22), (108, -6), (114, 4), (106, 20), (110, 30), (102, 50)]
        q = []
        for i in range(len(bolt) - 1): q += line_pts(bolt[i][0], bolt[i][1] + OY, bolt[i + 1][0], bolt[i + 1][1] + OY)
        s.set(steps(s.img(), ellipse_mask(W, H, 108, 18 + OY, 26, 40), 1))
        for px, py in q:
            for dx in (0, 1):
                if 0 <= px + dx < W and 0 <= py < H: s.a[py, px + dx, :3] = C('light_cool', 2) if dx else C('salt', 4)
    sea(s, hz, 110, t, seed=8)
    cs = sea_cols(t)
    for (x0, y0, L) in ((6, 76, 12), (40, 70, 9), (70, 92, 14), (16, 98, 16), (44, 84, 8)):        # whitecaps
        band_wave(s, lambda x, y0=y0: y0 + 0.8 * math.sin(x * 0.6), lambda x, y0=y0: y0 + 1.6, cs['foam'], x0, x0 + L)
    wreck(s, 26, hz + 1, 22, t)
    # the wave rearing behind it on the right
    band_wave(s, lambda x: 30 + 0.08 * (134 - x) ** 1.3 if x > 76 else 200, lambda x: 76, C(*lift(t, ('water', 2))), 76, 134)
    band_wave(s, lambda x: 30 + 0.08 * (134 - x) ** 1.3 - 2, lambda x: 30 + 0.08 * (134 - x) ** 1.3 + 1, cs['foam'], 80, 134)
    s.band(110, 210, C(*lift(t, ('water', 1))))
    calm_bottom(s, 116, 2)
    ser, foc = serpent_creature(f, t)
    s.over(ser)
    # the foam where the neck leaves the water
    band_wave(s, lambda x: 98 + 1.2 * math.sin(x * 0.7), lambda x: 101, cs['foam'], 86, 126)
    img = s.img()
    # the tidal spray: a jet of water from its jaws out to the left, breaking into drops
    hx, hy = 58, 30
    jet = [(hx - 24 - i * 2.6, hy + 1 + i * 0.5 + 0.06 * i * i) for i in range(16)]
    c = PC(); spray = c.blank()
    for i, (x, y) in enumerate(jet[:9]): spray |= c.ellipse(x, y, 2.6 - i * 0.12, 2.0 - i * 0.1)
    a0 = np.array(img); a0[spray, :3] = cs['foam']; a0[spray & ~shrink(spray, 1) & (np.arange(H)[:, None] > 0), :3] = cs['foam2']; img = Image.fromarray(a0, 'RGBA')
    img = motes(img, jet[9:], [cs['foam'], cs['foam2']], 'big')
    img = motes(img, [(x + 2, y - 5) for (x, y) in jet[2::2]] + [(x - 1, y + 5) for (x, y) in jet[3::3]], [cs['foam2']], 'plus')
    rain = C(*lift(t, ('slate', 4) if flash else ('mithril', 4)))
    a = np.array(img)
    for i, (x, y) in enumerate(scatter_pts(0, -22, 134, 100, 60, 9, 21)):        # rain: short slanting streaks
        for d_ in range(3):
            xx, yy = int(x) - d_, int(y) + OY + d_ * 2
            if 0 <= xx < W and 0 <= yy < H and not mask_of(ser)[yy, xx]: a[yy, xx, :3] = rain
    return finish(Image.fromarray(a, 'RGBA'), kind, 37, avoid=lambda p: 30 < p[0] < 120 and 10 < p[1] < 100), foc


# =========================================================================== 64. Harbor Pelican: tossing a fish to catch it
def pelican_creature(f, t, ox=0.0):
    """The pelican on a dock post, 3/4 front facing right: a big heavy white body, wings folded with dark tips at the back, two short
    thick legs with big orange webbed feet gripping the post; the S neck thrown back and the enormous bill pointing up and open: the
    upper bill raised with its hooked tip, the lower bill dropped with the deep orange pouch slung under its whole length; a small tuft
    on the back of the head."""
    key = (0.8, -0.5, 0.45); dl = t['dl']; amb = t['amb']; layers = []
    X = lambda x: x + ox
    bd_r = f['body']; wg_r = f['wing']; tp_r = f['tip']
    # -- far leg and foot
    c = PC(key=key); lg = c.mat(f['legs'], 3, max(1, f.get('leg_step', 1)))
    c.form(c.limbm([(X(44), 70), (X(42), 80)], [4.6, 4.0]), lg, dl=dl - 0.14, sigma=1.0)
    c.form(c.poly([(X(39), 80), (X(47), 79), (X(49), 82), (X(37), 82.5)]), lg, dl=dl - 0.14, sigma=0.8)
    layers.append(layer(c))
    # -- body and folded wing
    c = PC(key=key); bm = c.mat(bd_r, 3, max(1, min(len(PAL.ramp(bd_r)) - 3, f.get('first', 1)))); bl = c.mat(f['belly'], 2, None)
    wm = c.mat(wg_r, 3, max(1, min(len(PAL.ramp(wg_r)) - 3, f.get('wing_first', 1)))); tm = c.mat(tp_r, 2, max(1, f.get('tip_first', 1)))
    body = c.rell(X(46), 62, 19, 13, 18)
    Lb = c.shade(body, amb=amb, key=key, sigma=5.0); c.paint(body, bm, Lb, dl)
    c.paint(body & c.rell(X(52), 68, 13, 7, 14), bl, Lb, dl + 0.04)
    wing = c.poly([(X(56), 54), (X(40), 52), (X(24), 58), (X(14), 66), (X(26), 68), (X(42), 68), (X(54), 64)])
    c.form(wing, wm, amb=amb, dl=dl - 0.02, sigma=2.4, key=key)
    c.paint(wing & c.rect(0, 0, X(26), 80), tm, 0.42)
    if f.get('bars'):
        br = c.mat(f['bars'], 2, max(1, f.get('bar_first', 1)))
        for xx in (32, 42): c.paint(wing & c.rect(X(xx), 50, X(xx) + 2, 70), br, 0.45)
    layers.append(layer(c))
    # -- near leg and foot on the post
    c = PC(key=key); lg = c.mat(f['legs'], 3, max(1, f.get('leg_step', 1)))
    c.form(c.limbm([(X(52), 72), (X(52), 80)], [5.0, 4.4]), lg, dl=dl, sigma=1.0)
    c.form(c.poly([(X(47), 80.5), (X(57), 79.5), (X(61), 82.5), (X(45), 83)]), lg, dl=dl + 0.05, sigma=0.8)
    layers.append(layer(c))
    # -- the neck: an S from the chest up and back, then the head thrown back
    c = PC(key=key); hm = c.mat(f.get('head', bd_r), 3, f.get('head_first'))
    neck = c.limbm(c.curve([(X(58), 58), (X(62), 48), (X(56), 40), (X(58), 32)], 8), [10, 8, 7, 7])
    c.form(neck, hm, amb=amb, dl=dl + 0.04, sigma=2.0, key=key)
    head = c.ellipse(X(60), 29, 7.5, 6.8)
    c.form(head, hm, amb=amb, dl=dl + 0.06, sigma=2.2, key=key)
    tuft = c.poly([(X(54), 26), (X(48), 22), (X(50), 27), (X(47), 29), (X(54), 30)])
    c.form(tuft, hm, amb=amb, dl=dl - 0.02, sigma=0.8, key=key)
    if f.get('crest'):
        cr = c.mat(f['crest'], 3, None); c.form(c.poly([(X(56), 23), (X(54), 15), (X(60), 22)]) | c.poly([(X(60), 22.5), (X(62), 15), (X(64), 23.5)]), cr, sigma=0.8, dl=0.1)
    layers.append(layer(c))
    # -- the bill, open: the pouch and lower bill hanging, the upper bill raised; the tip hooked
    c = PC(key=key); bk = c.mat(f['beak'], 3, max(1, min(len(PAL.ramp(f['beak'])) - 3, f.get('beak_first', 1)))); po = c.mat(f['pouch'], 3, max(1, f.get('pouch_first', 1)))
    mo = c.mat('cloth_pink', 2, 1)
    b0 = (X(64), 30)
    up_tip = (X(98), 12); lo_tip = (X(96), 23)
    gape = c.poly([b0, up_tip, lo_tip])
    c.paint(gape, mo, 0.4)
    pouch = c.poly([(X(63), 32), lo_tip, (X(92), 28), (X(82), 38), (X(70), 41), (X(63), 38)])
    c.form(pouch, po, amb=amb, dl=dl - 0.02, sigma=2.4, key=key)
    lower = c.poly([(X(63), 31), lo_tip, (X(95), 25), (X(64), 34)])
    c.form(lower, bk, amb=amb, dl=dl, sigma=0.8, key=key)
    upper = c.poly([(X(62), 27), (X(66), 25.5), up_tip, (X(99), 13.5), (X(97), 15.5), (X(65), 31)])
    c.form(upper, bk, amb=amb, dl=dl + 0.1, sigma=1.0, key=key)
    c.paint(c.ellipse(up_tip[0] + 0.5, up_tip[1] + 2.0, 1.4, 1.6), bk, 0.25)                      # the hooked tip
    layers.append(layer(c))
    img = creature(layers, rim=dict(dx=0.9, dy=-0.4, col='light_warm' if t['name'] == 'gold' else None, up=1, width=1))
    d = PC(key=key); ec = C(*f['eye'])
    eye(d, int(X(61)), 26, ec, 3, 3, glint=C('foam', 1) if f['eye'][0] == 'ink' else None)
    return face_layer(img, d), (X(62), 27)


def harbor_boat(s, x, y, w, t, hull=('wood', 1), mast=True, sail=None):
    """A small moored boat, side on: a curved hull with a pale strake, a mast with a furled sail."""
    c = PC(key=t['key']); m = c.mat(hull[0], 3, hull[1])
    hullm = c.poly([(x - w / 2, y - w * 0.2), (x + w / 2, y - w * 0.24), (x + w * 0.38, y), (x - w * 0.36, y)])
    c.form(hullm, m, sigma=1.2)
    c.add(hullm & c.rect(0, y - w * 0.24, 134, y - w * 0.17), 0.3)
    img = single(c, 2); s.over(img)
    if mast:
        mc = C('wood_dark', 1)
        for yy in range(int(y - w * 0.24 - w * 0.9), int(y - w * 0.22)): put(s, x - 1, yy, mc)
        if sail: s.fill(PC().poly([(x - 1, y - w * 0.95), (x - 1, y - w * 0.4), (x - w * 0.36, y - w * 0.36)]), C(*sail))


def harbor_pelican(fi, f, base='gold'):
    kind = form_kind(f['name']); t = TT(base, kind)
    s = Scene(t); hz = 58
    sky(s, hz)
    sun_disc(s, 122, hz - 8, 5, col=C(*lift(t, t['sun'])), halo=C(*lift(t, ('fur_cream', 3))))
    clouds(s, [(24, 20, 30, 6), (90, 34, 22, 5)], seed=12)
    headland(s, [(96, hz + 1), (104, hz - 4), (120, hz - 5), (134, hz - 3), (134, hz + 1)], t, col=C(*lift(t, ('crystal_violet', 3) if t['name'] in ('gold', 'dawn', 'dusk') else t['far2'])))
    lighthouse(s, 114, hz - 4, 16, t)
    sea(s, hz, 104, t, seed=14, sun_x=122)
    harbor_boat(s, 100, 78, 26, t, hull=('wood', 2), sail=('cloth_white', 1))
    harbor_boat(s, 14, 72, 20, t, hull=('cloth_blue', 2), sail=None)
    # the dock: planks running across the bottom, the post it stands on, a net hung on a rail behind
    c = PC(key=(0.8, -0.5, 0.45)); pm = c.mat('wood', 4, 1)
    deck = c.poly([(-2, 92), (136, 90), (136, 210), (-2, 210)])
    c.plane(deck, pm, (0.2, -0.9, 0.4), amb=0.3)
    for yy in range(94, 210, 6): c.add(c.rect(0, yy, 134, yy + 1) & deck, -0.3)
    s.over(single(c, 4))
    net = C(*lift(t, ('wood_light', 2)))
    for x in range(64, 92, 4):
        for px, py in line_pts(x, 70 + OY, x + 6, 90 + OY): put(s, px, py - OY, net)
        for px, py in line_pts(x + 6, 70 + OY, x, 90 + OY): put(s, px, py - OY, net)
    hline(s, 60, 96, 70, C('wood_dark', 2))
    c = PC(key=(0.8, -0.5, 0.45)); pm = c.mat('wood', 4, 1); rp = c.mat('straw', 2, 2)
    post = c.rect(36, 88, 62, 130) | c.ellipse(49, 88, 13, 3)
    c.cylinder(post, pm, 36, 62, amb=0.3); c.paint(c.ellipse(49, 88, 13, 3), pm, 0.75)
    c.paint(c.rect(36, 98, 62, 101) & post, rp, 0.55)
    s.over(single(c, 3))
    s.set(steps(s.img(), ellipse_mask(W, H, 50, 88 + OY, 11, 2.2), -1))
    pel, foc = pelican_creature(f, t, ox=0)
    s.over(pel, 0, 6); foc = (foc[0], foc[1] + 6)
    # the fish, tossed above the open bill, and the arc it flies on
    c = PC(key=(0.8, -0.5, 0.45)); fm = c.mat('silver', 3, 1)
    fx, fy = 104, 9
    fishm = c.rell(fx, fy, 6, 2.6, -30) | c.poly([(fx - 4, fy + 3), (fx - 9, fy + 4), (fx - 8, fy + 9), (fx - 4, fy + 5)])
    c.form(fishm, fm, sigma=1.0, dl=0.1)
    fsh = single(c, 2); s.over(fsh); put(s, fx + 3, fy - 2, C('ink', 0))
    for i, (ax, ay) in enumerate([(100, 17), (101, 15)]): put(s, ax, ay, C(*lift(t, ('foam', 1))))
    calm_bottom(s, 112, 2)
    return finish(s.img(), kind, 41, avoid=lambda p: 30 < p[0] < 110 and -2 < p[1] < 90), foc


PICS = {'tide_crab': (tide_crab, SHORE.TIDE_FORMS), 'salt_gull': (salt_gull, BIRDS.GULL_FORMS), 'shore_seal': (shore_seal, BEASTS.SEAL_FORMS),
        'reef_jelly': (reef_jelly, JELLY.REEF_FORMS), 'tidepool_snail': (tidepool_snail, SHORE.SNAIL_FORMS),
        'surf_otter': (surf_otter, BEASTS.OTTER_FORMS), 'sea_serpent': (sea_serpent, SERP.SERPENT_FORMS), 'harbor_pelican': (harbor_pelican, BIRDS.PELICAN_FORMS)}

if __name__ == '__main__':
    import sys
    for sid in (sys.argv[1:] or PICS):
        fn, forms = PICS[sid]; tall = [fn(i, f)[0] for i, f in enumerate(forms)]
        sheet([(f['name'], im) for f, im in zip(forms, tall)], os.path.join(PREV, 'pic_%s.png' % sid), scale=2, cols=5)
