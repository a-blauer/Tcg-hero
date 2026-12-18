# 0.92.0 (cards2): Mirefen's card pictures (CARD_ART_BRIEFS.md section F, 33-40). Each species: pic(form_index, f) -> the tall picture
# (134 x 224) of that form and its focus point (master coordinates), its creature drawn in its brief's pose and camera, its colours the
# world sheet's (the form dicts of the region's creature rigs, art92_cr2_*.py, read only), in its scene and light.
import math
import numpy as np
from art92_cards2_zones import *          # noqa: F401,F403
import art92_cr2_frogs as FROGS
import art92_cr2_slimes as SLIMES
import art92_cr2_birds as BIRDS
import art92_cr2_reptiles as REPT
import art92_cr2_serpents as SERP
import art92_cr2_jellies as JELLY
import art92_cr2_shrooms as SHROOM

FEN = {   # the fen's water and far shapes by hour: water (ramp, step) far / near, far willows, reeds
    'day': dict(water=('water_swamp', 5), water2=('water_swamp', 4), far=('grass_swamp', 5), willow=('leaf_dark', 3), reed=('reed', 2), mud=('mud', 3)),
    'dawn': dict(water=('water_swamp', 5), water2=('water_swamp', 4), far=('crystal_violet', 3), willow=('leaf_dark', 3), reed=('reed', 2), mud=('mud', 3)),
    'gold': dict(water=('water_swamp', 5), water2=('water_swamp', 4), far=('grass_autumn', 5), willow=('leaf_dark', 3), reed=('reed', 2), mud=('mud', 3)),
    'dusk': dict(water=('water_swamp', 3), water2=('water_swamp', 2), far=('cloth_purple', 2), willow=('leaf_dark', 1), reed=('leaf_dark', 2), mud=('mud', 2)),
    'night': dict(water=('water_swamp', 2), water2=('water_swamp', 1), far=('cloth_navy', 1), willow=('leaf_dark', 0), reed=('leaf_dark', 1), mud=('mud', 1)),
    'fog': dict(water=('water_swamp', 6), water2=('water_swamp', 5), far=('stone', 4), willow=('water_swamp', 4), reed=('reed', 2), mud=('mud', 4)),
    'overcast': dict(water=('water_swamp', 5), water2=('water_swamp', 4), far=('grass_swamp', 4), willow=('leaf_dark', 2), reed=('reed', 2), mud=('mud', 3)),
}


def fen(t, k):
    d = FEN.get(t['name'], FEN['day']); return lift(t, d[k])


# =========================================================================== shared: a toad, side on and turned a little to us
def toad_creature(f, t, ox=0.0, oy=0.0, sac=1.0, mouth_open=0.0, lids=0.0, veil=False, key=None, dl0=0.0):
    """A toad facing right, 3/4: squat and wide, no neck, a very wide mouth, two eyes bulging from the top of the head (the far one
    smaller), a pale throat sac (sac: how far it is blown up), cream belly, short forelegs with the elbows out, big hind legs folded in a
    Z beside the body (thigh forward, shin back, long foot forward). veil: the Veil Toad's scalloped skirt and two mushrooms on its back."""
    key = key or t['key']; dl = t['dl'] + dl0; amb = t['amb']; layers = []
    X = lambda x: x + ox; Y = lambda y: y + oy
    bd_r = f['body']; nb = len(PAL.ramp(bd_r)); BM = (bd_r, 4, max(1, min(nb - 4, f.get('first', 1) if f.get('first', 1) > 0 else 1)))
    # -- far legs: the far foreleg's hand and the far hind foot peeking out
    c = PC(key=key); bm = c.mat(*BM)
    c.form(c.limbm([(X(86), Y(66)), (X(92), Y(76)), (X(96), Y(80))], [5, 4, 3.4]), bm, amb=amb, dl=dl - 0.18, sigma=1.0)
    c.form(c.poly([(X(91), Y(80)), (X(100), Y(79)), (X(102), Y(82)), (X(90), Y(82.5))]), bm, amb=amb, dl=dl - 0.18, sigma=0.8)
    c.form(c.poly([(X(52), Y(80)), (X(64), Y(79)), (X(66), Y(82)), (X(50), Y(82.5))]), bm, amb=amb, dl=dl - 0.2, sigma=0.8)
    layers.append(layer(c))
    # -- the body and head as one squat form, the rump low at the back, the head propped higher at the front
    c = PC(key=key); bm = c.mat(*BM); bl = c.mat(f['belly'], 2, f.get('belly_first'))
    body = c.ellipse(X(46), Y(62), 26, 17) | c.ellipse(X(74), Y(54), 19, 15) | c.poly([(X(30), Y(48)), (X(70), Y(40)), (X(92), Y(56)), (X(80), Y(76)), (X(30), Y(78))])
    body &= c.rect(0, -30, 134, Y(81))
    L = c.shade(body, amb=amb, sigma=6.0); c.paint(body, bm, L, dl)
    under = body & (c.ellipse(X(62), Y(76), 26, 9) | c.ellipse(X(82), Y(66), 10, 8))
    c.paint(under, bl, L, dl + 0.1)
    eyes = []
    for (ex_, ey_, r) in ((X(70), Y(40), 6.6), (X(84), Y(42), 5.2)):          # the eye bumps on top of the head (near, far)
        c.form(c.ellipse(ex_, ey_, r, r * 0.9), bm, amb=amb, dl=dl + 0.06, sigma=1.6); eyes.append((ex_, ey_, r))
    if f.get('warts'):
        wt = c.mat(f['warts'], 2, max(1, min(len(PAL.ramp(f['warts'])) - 2, f.get('wart_first', 1))))
        for (wx, wy, r) in ((34, 54, 2.6), (44, 48, 2.2), (52, 56, 2.8), (40, 64, 2.0), (60, 48, 2.0), (58, 62, 1.8), (28, 62, 1.8), (66, 56, 1.6)):
            c.form(c.ellipse(X(wx), Y(wy), r, r * 0.8) & body & ~under, wt, sigma=0.8, dl=dl + f.get('wart_lit', 0.5) - 0.5)
    if f.get('stripes'):
        sd = c.mat(f['stripes'], 2, max(1, f.get('stripe_first', 1)))
        for x0 in (36, 46, 56):
            c.paint(c.poly([(X(x0), Y(46)), (X(x0 + 4), Y(45)), (X(x0 + 1), Y(60)), (X(x0 - 3), Y(60))]) & body & ~under, sd, 0.45)
    if f.get('spikes'):
        sp = c.mat(f['spikes'], 3, 2)
        for (sx_, sy_, hh) in ((32, 47, 6), (42, 43, 8), (52, 41, 8), (62, 41, 6)):
            c.form(c.poly([(X(sx_ - 3.4), Y(sy_ + 3)), (X(sx_ - 0.5), Y(sy_ - hh)), (X(sx_ + 3.4), Y(sy_ + 3))]), sp, sigma=0.9, dl=0.15)
    if f.get('horns'):
        hn = c.mat(f['horns'], 3, None)
        for (ex_, ey_, r) in eyes:
            c.form(c.poly([(ex_ - r - 1.5, ey_ - r * 0.2), (ex_ - r - 4, ey_ - r - 5), (ex_ - r + 2, ey_ - r * 0.6)]), hn, sigma=0.8, dl=0.1)
    layers.append(layer(c))
    # -- the throat sac, blown up under the chin: pale, glowing at its edge where light comes through it
    if sac > 0:
        c = PC(key=key); sm = c.mat(f['belly'], 3, None)
        R = 5 + 9 * sac
        sac_m = c.ellipse(X(83), Y(66 + R * 0.25), R, R * 0.82)
        c.form(sac_m, sm, amb=0.4, dl=dl + 0.12, sigma=3.0)
        layers.append(layer(c))
    # -- the near hind leg folded in a Z: the thigh forward along the flank, the shin back, the long foot forward
    c = PC(key=key); bm = c.mat(*BM)
    thigh = c.limbm([(X(30), Y(62)), (X(46), Y(70)), (X(54), Y(74))], [14, 11, 8])
    shin = c.limbm([(X(54), Y(74)), (X(38), Y(79)), (X(28), Y(80))], [7, 6, 5])
    foot = c.poly([(X(26), Y(78)), (X(44), Y(79)), (X(52), Y(80.5)), (X(56), Y(82.5)), (X(28), Y(83))])
    c.form(thigh, bm, amb=amb, dl=dl, sigma=2.4)
    c.form(shin, bm, amb=amb, dl=dl - 0.04, sigma=1.4)
    c.form(foot, bm, amb=amb, dl=dl - 0.02, sigma=1.0)
    layers.append(layer(c))
    if veil:                                                                   # the Veil Toad: a lacy skirt hanging round its widest point
        c = PC(key=key); vm = c.mat(f['veil'], 3, f.get('veil_first'))
        top = lambda x: Y(57) + 0.0035 * (x - X(54)) ** 2                       # the body's widest line, curving up at front and back
        vm_mask = c.blank()
        for x in range(int(X(12)), int(X(100)) + 1):
            if not (0 <= x < W): continue
            u = (x - X(12)) / (X(100) - X(12)); y0 = top(x)
            vm_mask[int(y0 + OY):int(Y(80) + OY), x] = True
        flare = c.poly([(X(16), top(X(16))), (X(8), Y(80)), (X(16), Y(80))]) | c.poly([(X(96), top(X(96))), (X(104), Y(80)), (X(96), Y(80))])
        vm_mask |= flare
        for i in range(14):                                                    # scallops at the hem
            x = X(9) + i * 7.0
            vm_mask |= c.ellipse(x + 3.5, Y(80), 3.6, 2.6)
        vm_mask &= c.rect(0, -30, 134, Y(83))
        if sac > 0: vm_mask &= ~c.ellipse(X(83), Y(66 + (5 + 9 * sac) * 0.25), 5 + 9 * sac + 1, (5 + 9 * sac) * 0.82 + 1)
        c.form(vm_mask, vm, amb=amb + 0.05, dl=dl + 0.04, sigma=3.0)
        for i in range(14):                                                    # a hole of lace in each scallop, soft folds down the skirt
            x = X(9) + i * 7.0 + 3.5
            c.paint(c.ellipse(x, Y(78), 1.6, 1.6) & vm_mask, vm, 0.0)
            c.paint(c.ellipse(x + 3.5, Y(73), 1.0, 1.0) & vm_mask, vm, 0.05)
            xf = int(x + 3.5)
            for yy in range(int(top(xf) + 3), int(Y(76))):
                py = yy + OY
                if 0 <= py < H and 0 <= xf < W and vm_mask[py, xf]: c.l[py, xf] -= 0.16
        layers.append(layer(c))
    # -- the near foreleg: short, the elbow out, the hand planted with splayed fingers
    c = PC(key=key); bm = c.mat(*BM)
    c.form(c.limbm([(X(74), Y(62)), (X(70), Y(72)), (X(76), Y(80))], [7, 5.4, 4.4]), bm, amb=amb, dl=dl + 0.04, sigma=1.2)
    for dx in (-3, 0, 3):
        c.form(c.limbm([(X(76), Y(80)), (X(77 + dx * 1.5), Y(82.5))], [2.6, 2.2]), bm, amb=amb, dl=dl, sigma=0.6)
    layers.append(layer(c))
    if veil:                                                                   # the two mushrooms rooted on its back
        c = PC(key=key); cm = c.mat(f['cap'], 3, None); sm = c.mat(f['stem'], 2, None); gm = c.mat(f.get('gill', f['cap']), 2, None)
        for (mx, my, h, r) in ((X(40), Y(46), 10, 7), (X(54), Y(42), 7, 5)):
            c.form(c.rect(mx - 1.5, my - h, mx + 2, my + 2), sm, sigma=0.8)
            c.paint(c.ellipse(mx + 0.2, my - h + 1, r - 0.5, 1.4), gm, 0.4)
            c.form(c.ellipse(mx + 0.2, my - h, r, r * 0.62) & c.rect(0, -30, 134, my - h + 0.5), cm, sigma=1.4, dl=0.06)
        layers.append(layer(c))
    img = creature(layers, rim=dict(dx=key[0], dy=key[1], col=None, up=1, width=1))
    d = PC(key=key)
    ir = C(*f['eye'])
    for j, (ex_, ey_, r) in enumerate(eyes):
        w_ = 5 if j == 0 else 4; x0 = int(ex_ - w_ / 2 + 1); y0 = int(ey_ - 2)
        if lids >= 0.95:
            for dx in range(w_): d.dot(x0 + dx, y0 + 2, C('ink', 1))
            continue
        for dy in range(w_ - 1):
            for dx in range(w_):
                if (dx in (0, w_ - 1)) and (dy in (0, w_ - 2)): continue
                d.dot(x0 + dx, y0 + dy, ir)
        for dx in range(1, w_ - 1): d.dot(x0 + dx, y0 + (w_ - 1) // 2, C('ink', 0))              # the dark bar of a pupil
        d.dot(x0 + 1, y0, C('foam', 1))
        if lids > 0:
            lc = PAL.darker(C(*BM[:1], BM[2] + 1) if False else C(bd_r, BM[2] + 1), 1)
            for dy in range(int(round((w_ - 1) * lids))):
                for dx in range(w_):
                    if not ((dx in (0, w_ - 1)) and dy == 0): d.dot(x0 + dx, y0 + dy, lc)
    mc = C('ink', 1)                                                           # the mouth: a long line from the snout back under the eye
    if mouth_open <= 0:
        d.line([(X(92), Y(54)), (X(86), Y(55)), (X(74), Y(55)), (X(66), Y(57))], mc)
    else:
        d.line([(X(94), Y(54)), (X(84), Y(56)), (X(68), Y(56))], mc)
    return face_layer(img, d), (eyes[0][0], eyes[0][1])


# =========================================================================== 33. Bog Toad: mid-croak on a lily pad at dusk
def ripples(s, x, y, radii, col, col2=None, k=0.32):
    """Rings of ripples on still water round (x, y): flat ellipses, every other pixel a step lighter."""
    for i, r in enumerate(radii):
        m = ellipse_mask(W, H, x, y + OY, r, r * k) & ~ellipse_mask(W, H, x, y + OY, r - 1, r * k - 0.8)
        s.fill(m, col if i % 2 == 0 or col2 is None else col2)


def fen_backdrop(s, t, hz, seed=1, willows=True, far_reeds=True):
    """The fen behind: the sky, a far bank of willows and reeds, the still water to the bottom."""
    sky(s, hz)
    hills(s, roll(hz, 3, 0.07, seed, 2, 0.13), C(*fen(t, 'far')))
    s.band(hz, 210, C(*fen(t, 'water')))
    if willows:
        for (x, h, w) in ((12, 24, 28), (44, 18, 22), (104, 26, 30), (128, 20, 22)):
            willow(s, x, hz + 1, h, w, t, ramp='leaf_dark', first=max(1, fen(t, 'willow')[1]), far=2, seed=int(x))
    if far_reeds:
        for x in range(0, 134, 9):
            reed_clump(s, x + (x * 7) % 5, hz + 2, 7 + (x * 3) % 5, t, n=4, ramp=fen(t, 'reed')[0], first=max(1, fen(t, 'reed')[1] - 1), cattail=False, seed=x)


def bog_toad(fi, f, base='dusk'):
    kind = form_kind(f['name']); t = TT(base, kind)
    key = (0.85, -0.35, 0.4)                                                   # the setting sun from the right
    s = Scene(t); hz = 56
    fen_backdrop(s, t, hz, seed=2)
    moon = C(*lift(t, ('salt', 4) if t['name'] in ('dusk', 'night') else ('fur_cream', 4)))
    sun_disc(s, 22, 16, 5, col=moon, halo=C(*lift(t, t['sky'][1][:2])))
    reflect(s, hz, hz - 30, hz + 30, k=-1, x0=0, x1=134)
    pad_c = C(*lift(t, ('leaf', 2 if t['name'] not in ('dusk', 'night') else 1)))
    ripples(s, 60, 88, (54, 62, 70), C(*lift(t, (fen(t, 'water')[0], fen(t, 'water')[1] + 1))))
    for (lx, ly, r) in ((14, 70, 9), (118, 76, 11), (104, 64, 6)): lily_pad(s, lx, ly, r, t, ramp='leaf', first=2 if t['name'] not in ('dusk', 'night') else 1)
    lily_pad(s, 112, 98, 14, t, ramp='leaf', first=2, flower='petal_white')
    # the big pad it sits on, dipping under its weight
    c = PC(key=key); pm = c.mat('leaf', 3, 2 if t['name'] not in ('dusk', 'night') else 1)
    pad = (c.ellipse(60, 86, 48, 9) | c.ellipse(60, 88, 30, 6)) & ~c.poly([(60, 86), (112, 80), (112, 90)])
    c.form(pad, pm, depth=0.5, sigma=2.0)
    for a in range(0, 360, 30):                                                # its veins
        ex, ey = 60 + math.cos(math.radians(a)) * 44, 86 + math.sin(math.radians(a)) * 8
        for px, py in line_pts(60, 86 + OY, ex, ey + OY):
            if pad[py, px] and abs(a - 0) > 12: c.l[py, px] -= 0.12
    s.over(single(c, 3))
    reed_clump(s, 126, 92, 40, t, n=6, ramp=fen(t, 'reed')[0], first=fen(t, 'reed')[1], seed=4, key=key)
    reed_clump(s, 4, 96, 34, t, n=5, ramp=fen(t, 'reed')[0], first=fen(t, 'reed')[1], seed=5, key=key)
    toad, foc = toad_creature(f, t, ox=-6, oy=4, sac=1.0, key=key)
    s.over(toad)
    img = s.img()
    if t['name'] in ('dusk', 'night', 'twilight'):
        img = fireflies(img, [(16, 40), (34, 30), (108, 22), (122, 44), (96, 38), (8, 60)])
    calm = Scene(t); calm.set(img); calm_bottom(calm, 112, 2)
    return finish(calm.img(), kind, 43, avoid=lambda p: 20 < p[0] < 110 and 26 < p[1] < 92), foc


# =========================================================================== 34. Mire Slime: pulling itself back together
def mire_creature(f, t, cx=67.0, base=86.0):
    """The mud slime facing us from ground level: a lumpy low dome with a smaller lump slumped against its back, darker wet patches low
    down, two pale round eyes set wide with dark pupils, a mouth, a broken reed standing in its top; splattered lumps round it flowing
    back in, each still joined to the body by a neck of mud."""
    key = t['key']; dl = t['dl']; amb = t['amb']; layers = []
    bd_r = f['body']; nb = len(PAL.ramp(bd_r)); BM = (bd_r, 4, max(1, min(nb - 4, f.get('first', 1))))
    wet_r = f.get('wet', bd_r)
    c = PC(key=key); bm = c.mat(*BM); wm = c.mat(wet_r, 3, max(1, min(len(PAL.ramp(wet_r)) - 3, f.get('wet_first', 1))))
    # the splattered lumps flowing back: flat drops lying on the mud, each drawn back in along a tapering neck of mud to the slime's foot
    lumps = [(14, base - 2, 7.0, 3.0, 22), (116, base - 1, 8.0, 3.2, 24), (104, base - 9, 5.0, 2.6, 16), (26, base - 10, 4.5, 2.4, 14)]
    mud = c.blank()
    for (lx, ly, rx, ry, reach) in lumps:
        mud |= c.ellipse(lx, ly, rx, ry)
        s_ = 1 if lx > cx else -1
        root = (cx + s_ * (reach + 6), base - 3)
        mud |= c.poly([(lx - s_ * rx * 0.6, ly - ry * 0.6), (root[0], root[1] - 5), (root[0] - s_ * 4, base + 0.5), (lx - s_ * rx * 0.4, ly + ry * 0.8)])
    mud &= c.rect(0, -30, 134, base + 1)
    c.form(mud, bm, amb=amb, dl=dl - 0.06, sigma=2.0)
    c.paint(mud & c.rect(0, base - 1.5, 134, base + 1), wm, 0.35 + dl)
    layers.append(layer(c))
    # the back lump, slumped against it
    c = PC(key=key); bm = c.mat(*BM)
    c.form(c.ellipse(cx - 20, base - 30, 15, 13) & c.rect(0, -30, 134, base), bm, amb=amb, dl=dl - 0.08, sigma=4.0)
    layers.append(layer(c))
    # the dome
    c = PC(key=key); bm = c.mat(*BM); wm = c.mat(wet_r, 3, max(1, min(len(PAL.ramp(wet_r)) - 3, f.get('wet_first', 1))))
    dome = (c.ellipse(cx, base - 18, 31, 22) | c.ellipse(cx + 12, base - 30, 13, 11) | c.ellipse(cx - 10, base - 32, 12, 9)) & c.rect(0, -30, 134, base)
    L = c.shade(dome, amb=amb, sigma=7.0); c.paint(dome, bm, L, dl)
    c.paint(dome & (c.ellipse(cx - 18, base - 3, 12, 6) | c.ellipse(cx + 16, base - 2, 14, 5) | c.ellipse(cx, base, 30, 4)), wm, L, dl - 0.05)
    if f.get('stripes'):
        sd = c.mat(f['stripes'], 2, max(1, f.get('stripe_first', 1)))
        for x0 in (-18, -6, 8, 20):
            c.paint(c.rell(cx + x0, base - 30, 2.0, 7, 10) & dome, sd, 0.45)
    if f.get('crystals'):
        cr = c.mat(f['crystals'], 3, None)
        for (x0, hh) in ((-10, 9), (2, 12), (14, 8)):
            c.form(c.poly([(cx + x0 - 3.4, base - 36), (cx + x0, base - 38 - hh), (cx + x0 + 3.4, base - 36)]), cr, sigma=0.9, dl=0.15)
    if f.get('horns'):
        hn = c.mat(f['horns'], 3, None)
        for s_ in (-1, 1): c.form(c.poly([(cx + s_ * 14 - 3, base - 34), (cx + s_ * 17, base - 46), (cx + s_ * 14 + 3, base - 35)]), hn, sigma=0.9, dl=0.1)
    layers.append(layer(c))
    img = creature(layers, rim=dict(dx=-0.8, dy=-0.6, col=None, up=1, width=1))
    d = PC(key=key)
    ec = C(*f['eye']); pc_ = C(*f.get('pupil', ('ink', 0)))
    for ex in (cx - 11, cx + 9):
        eye(d, int(ex) - 2, int(base - 24), ec, 6, 6)
        d.dots([(int(ex), int(base - 22)), (int(ex) + 1, int(base - 22)), (int(ex), int(base - 21)), (int(ex) + 1, int(base - 21))], pc_)
    mc = PAL.darker(C(*BM[:1], BM[2]), 1) if False else C('ink', 1)
    d.dots([(cx - 3, base - 12), (cx - 2, base - 11), (cx - 1, base - 11), (cx, base - 11), (cx + 1, base - 11), (cx + 2, base - 12)], mc)
    sh = C(f.get('shine', 'salt'), 2 if f.get('shine', 'salt') != 'foam' else 1)
    d.dots([(cx - 22, base - 30), (cx - 21, base - 31), (cx - 20, base - 31), (cx + 16, base - 36), (cx + 17, base - 36)], sh)
    img = face_layer(img, d)
    # the broken reed standing in its top (its own line), snapped and bent over
    a = np.array(img); rc = C(f.get('reed', 'reed'), 2); rc2 = C(f.get('reed', 'reed'), 3)
    for i, (px, py) in enumerate(line_pts(cx + 3, base - 38 + OY, cx + 5, base - 58 + OY) + line_pts(cx + 5, base - 58 + OY, cx + 13, base - 52 + OY)[1:]):
        for dx in (0, 1):
            if 0 <= px + dx < W and 0 <= py < H: a[py, px + dx, :3] = rc if dx else rc2; a[py, px + dx, 3] = 255
    return Image.fromarray(a, 'RGBA'), (cx, base - 22)


def old_boot(s, x, y, t):
    """An old boot half sunk in the mud: its leg and heel showing, dark leather."""
    c = PC(key=t['key']); m = c.mat('leather', 3, 1)
    boot = c.poly([(x - 6, y), (x - 6, y - 12), (x + 1, y - 13), (x + 2, y - 5), (x + 9, y - 4), (x + 10, y)])
    c.form(boot, m, sigma=1.4); c.add(c.rect(x - 7, y - 13, x + 2, y - 11) & boot, 0.25)
    s.over(single(c, 2))


def mire_slime(fi, f, base='fog'):
    kind = form_kind(f['name']); t = TT(base, kind)
    s = Scene(t); hz = 54
    sky(s, hz)
    hills(s, roll(hz, 3, 0.06, 1, 2, 0.12), C(*fen(t, 'far')))
    for (x, h, w) in ((90, 22, 26), (120, 16, 20)): willow(s, x, hz + 1, h, w, t, ramp='leaf_dark', first=max(1, fen(t, 'willow')[1]), far=2, seed=x)
    lantern_post(s, 22, hz + 6, 28, t, lit=True)
    # the mud flat: wet, a few shiny puddles, reeds
    mr, mf = fen(t, 'mud')
    band_wave(s, lambda x: hz + 2 + 1.5 * math.sin(x * 0.06), 210, C(mr, mf))
    band_wave(s, lambda x: hz + 16 + 2 * math.sin(x * 0.05 + 1), 210, C(mr, max(1, mf - 1)))
    for (px, py, rx, ry) in ((24, 74, 14, 2.4), (106, 70, 12, 2.0), (70, 98, 26, 3.0)):
        s.fill(ellipse_mask(W, H, px, py + OY, rx, ry), C(*fen(t, 'water2'))); s.fill(ellipse_mask(W, H, px - rx * 0.3, py + OY - 0.5, rx * 0.4, 0.8), C(*fen(t, 'water')))
    for x in (4, 46, 96, 128):
        reed_clump(s, x, hz + 6 + (x % 7), 16 + x % 9, t, n=4, ramp=fen(t, 'reed')[0], first=fen(t, 'reed')[1], seed=x)
    old_boot(s, 118, 92, t)
    mist(s, lambda x: hz - 6 + 2 * math.sin(x * 0.05), h=10, k=1)
    s.set(shadow_on(s.img(), 67, 87, 34, 2.4, k=1))
    sl, foc = mire_creature(f, t)
    s.over(sl)
    mist(s, lambda x: 94 + 1.5 * math.sin(x * 0.07 + 2), h=6, k=1, x0=0, x1=134)
    calm_bottom(s, 112, 2)
    return finish(s.img(), kind, 47, avoid=lambda p: 28 < p[0] < 108 and 24 < p[1] < 90), foc


# =========================================================================== 35. Reed Heron: the strike
def heron_creature(f, t, key):
    """The heron at the instant of its strike, 3/4 front: the small grey body high on two long thin legs, the neck shot out straight
    and down to the lower left, the dagger bill spearing into the water; one leg planted, the other lifted mid-step (bent back at the
    ankle, the toes curled); a dark stripe over the eye ending in a thin plume off the back of the head; dark wingtips."""
    dl = t['dl']; amb = t['amb']; layers = []
    bd_r = f['body']; BM = (bd_r, 3, max(1, min(len(PAL.ramp(bd_r)) - 3, f.get('first', 1))))
    legc = C(f['legs'], max(1, f.get('leg_step', 1)) + 1); legc2 = C(f['legs'], max(1, f.get('leg_step', 1)))
    # -- the legs (thin: their own lines, two px wide): the planted leg and the lifted one
    c = PC(key=key)
    for (pts, col) in (([(92, 52), (90, 66), (92, 84)], legc2), ([(98, 52), (104, 64), (110, 58)], legc)):
        for i in range(len(pts) - 1):
            for px, py in line_pts(pts[i][0], pts[i][1] + OY, pts[i + 1][0], pts[i + 1][1] + OY):
                for dx in (0, 1):
                    if 0 <= px + dx < W: c.thin[(px + dx, py)] = col
    for (x0, y0, toes) in ((92, 84, ((-5, 0), (4, 0), (6, 1), (-2, -1))), (110, 58, ((3, 3), (4, 1), (1, 4)))):
        for (dx, dy) in toes:
            for px, py in line_pts(x0, y0 + OY, x0 + dx, y0 + dy + OY): c.thin[(px, py)] = legc2
    layers.append(layer(c))
    # -- the body: small, tipped forward; the folded wing over it, dark at the tips; a pale breast
    c = PC(key=key); bm = c.mat(*BM); bl = c.mat(f['belly'], 2, None); wm = c.mat(f['wing'], 3, max(1, min(len(PAL.ramp(f['wing'])) - 3, f.get('wing_first', 1)))); tm = c.mat(f['tip'], 2, max(1, f.get('tip_first', 1)))
    body = c.rell(96, 44, 15, 9, 24)
    Lb = c.shade(body, amb=amb, key=key, sigma=4.0); c.paint(body, bm, Lb, dl)
    c.paint(body & c.rell(88, 46, 9, 7, 30), bl, Lb, dl + 0.06)
    wing = c.poly([(86, 36), (100, 34), (112, 40), (120, 50), (114, 52), (100, 50), (88, 44)])
    c.form(wing, wm, amb=amb, dl=dl, sigma=2.2, key=key)
    c.paint(wing & c.rect(110, 0, 134, 80), tm, 0.4)
    if f.get('bars'):
        br = c.mat(f['bars'], 2, max(1, f.get('bar_first', 1)))
        for xx in (98, 104): c.paint(wing & c.rect(xx, 30, xx + 2, 60), br, 0.45)
    layers.append(layer(c))
    # -- the neck shot straight out down to the left, the head and the dagger bill into the water
    c = PC(key=key); hm = c.mat(f.get('head', bd_r), 3, f.get('head_first')); bk = c.mat(f['beak'], 3, max(1, f.get('beak_first', 1)))
    neck = c.limbm([(86, 42), (72, 54), (60, 63)], [7.5, 6.0, 5.6])
    c.form(neck, hm, amb=amb, dl=dl + 0.05, sigma=1.6, key=key)
    head = c.rell(55, 66, 6.5, 5.0, 38)
    c.form(head, hm, amb=amb, dl=dl + 0.08, sigma=1.8, key=key)
    bill = c.poly([(53, 64), (50, 70), (34, 83), (37, 78)])
    c.form(bill, bk, amb=amb, dl=dl + 0.06, sigma=0.8, key=key)
    st = c.mat(f['stripe'], 2, max(1, f.get('stripe_first', 1)))
    c.paint(c.poly([(51, 63), (56, 61), (61, 64), (60, 66), (55, 64)]) & head, st, 0.4)
    if f.get('crest'):
        cr = c.mat(f['crest'], 3, None); c.form(c.poly([(56, 61), (60, 53), (60, 61)]) | c.poly([(59, 62), (64, 55), (63, 63)]), cr, sigma=0.8, dl=0.1)
    layers.append(layer(c))
    img = creature(layers, rim=dict(dx=0.9, dy=-0.4, col='light_warm' if t['name'] in ('dawn', 'gold') else None, up=1, width=1))
    d = PC(key=key)
    ec = C(*f['eye']); d.dots([(54, 63), (55, 63)], ec); d.dot(55, 64, C('ink', 0))
    pc_ = C(f['stripe'], max(1, f.get('stripe_first', 1)))
    d.line([(61, 63), (66, 61), (70, 61)], pc_)                                                 # the plume off the back of the head
    return face_layer(img, d), (55, 64)


def reed_heron(fi, f, base='dawn'):
    kind = form_kind(f['name']); t = TT(base, kind)
    key = (0.85, -0.4, 0.4)
    s = Scene(t); hz = 50
    fen_backdrop(s, t, hz, seed=4)
    sun_disc(s, 118, hz - 6, 5, col=C(*lift(t, t['sun'])), halo=C(*lift(t, ('fur_cream', 3))))
    mist(s, lambda x: hz - 8 + 2 * math.sin(x * 0.05), h=12, k=1)
    hr, foc = heron_creature(f, t, key)
    # its reflection in the still water (mirrored about the waterline at the planted foot), a step darker, broken by ripples
    wl = 85
    a = np.array(hr); ref = np.zeros_like(a)
    L = wl + OY
    for yy in range(L, H):
        src = 2 * L - yy
        if 0 <= src < H: ref[yy] = a[src]
    s.over(steps(Image.fromarray(ref, 'RGBA'), np.ones((H, W), bool), -1))
    reed_clump(s, 8, 98, 52, t, n=7, ramp=fen(t, 'reed')[0], first=fen(t, 'reed')[1], seed=6, key=key)
    reed_clump(s, 128, 100, 46, t, n=6, ramp=fen(t, 'reed')[0], first=fen(t, 'reed')[1], seed=7, key=key)
    s.over(hr)
    cs_w = C(*lift(t, ('foam', 0))); cs_w2 = C(*lift(t, ('water_swamp', 7)))
    ripples(s, 92, 85, (5, 9), cs_w2)
    # the crown of splash where the bill goes in
    for (dx, dy) in ((-7, -5), (-5, -9), (-2, -11), (1, -10), (4, -8), (6, -4), (-9, -1), (8, -1), (-4, -4), (3, -4)):
        put(s, 35 + dx, 84 + dy, cs_w); put(s, 35 + dx, 85 + dy, cs_w2); put(s, 36 + dx, 85 + dy, cs_w)
    ripples(s, 35, 85, (4, 8, 12), cs_w2, cs_w)
    calm_bottom(s, 112, 2)
    return finish(s.img(), kind, 53, avoid=lambda p: 28 < p[0] < 124 and 26 < p[1] < 90), foc


# =========================================================================== 36. Marsh Snapper: the bite
def dragonfly(s, x, y, t, body=('cloth_teal', 2), wing=('foam', 0)):
    """A dragonfly seen from above: a long thin body, a round head, two pairs of clear wings (four), six legs tucked."""
    c = PC(key=t['key']); bm = c.mat(body[0], 2, body[1])
    c.form(c.limbm([(x, y), (x + 10, y + 3)], [2.2, 1.2]) | c.ellipse(x - 1, y - 0.5, 1.8, 1.6), bm, sigma=0.7, dl=0.1)
    img = single(c, 1)
    s.over(img)
    wc = C(*wing); wc2 = PAL.darker(wc, 1)
    for (dx, dy, ex, ey) in ((1, -1, -3, -8), (2, -1, 6, -8), (1, 1, -4, 6), (2, 1, 6, 6)):
        for px, py in line_pts(x + dx, y + dy + OY, x + ex, y + ey + OY):
            for ddx in (0, 1):
                if 0 <= px + ddx < W and 0 <= py < H and not mask_of(img)[py, px + ddx]: s.a[py, px + ddx, :3] = wc if ddx == 0 else wc2


def snapper_creature(f, t, key):
    """The snapping turtle lunging from the water to the left: the rough flat shell behind like a mossy rock (three ridges of blunt
    knobs), the big head shot out on its thick wrinkled neck, the hooked beak open, a hard angry stare; the near front leg paddling at
    the surface with its claws splayed; the long knobbed tail behind."""
    dl = t['dl']; amb = t['amb']; layers = []
    sk = (f['skin'], 3, max(1, min(len(PAL.ramp(f['skin'])) - 3, f.get('skin_first', 1))))
    shr = (f['shell'], 4, max(1, min(len(PAL.ramp(f['shell'])) - 4, f.get('shell_first', 1))))
    # -- the shell: a rough mound like a rock in the water, three ridges of blunt knobs running front to back (the top one breaks the
    #    outline), a brim at the waterline
    c = PC(key=key); sm = c.mat(*shr); rm = c.mat(f['rim'], 3, max(1, f.get('rim_first', 1)))
    shell = c.ellipse(96, 74, 38, 24) & c.rect(0, -30, 134, 72)
    for i in range(6):                                                        # the top ridge's knobs on the outline
        x = 70 + i * 10; y = 74 - 24 * math.sqrt(max(0.0, 1 - ((x - 96) / 38.0) ** 2)) + 1
        shell |= c.ellipse(x, y, 3.6, 3.0)
    L = c.shade(shell, amb=amb, sigma=8.0); c.paint(shell, sm, L, dl)
    c.paint(shell & c.rect(0, 67, 134, 72), rm, L, dl - 0.05)
    for row, (dy_, k_) in enumerate(((7.0, 0.85), (13.0, 0.7))):              # the side ridges, lower on the flank
        for i in range(6):
            x = 68 + i * 10 + row * 4; y = 74 - 24 * math.sqrt(max(0.0, 1 - ((x - 96) / 38.0) ** 2)) + dy_
            if shell[int(y + OY), min(133, int(x))]: c.form(c.ellipse(x, y, 3.0 * k_ + 0.8, 2.2 * k_ + 0.6), sm, sigma=1.0, dl=dl + 0.14)
    for i in range(6):
        x = 70 + i * 10; y = 74 - 24 * math.sqrt(max(0.0, 1 - ((x - 96) / 38.0) ** 2)) + 1
        c.form(c.ellipse(x, y, 3.6, 3.0), sm, sigma=1.0, dl=dl + 0.16)
    if f.get('moss'):
        mm = c.mat(f['moss'], 3, max(1, f.get('moss_first', 1)))
        c.form(c.ellipse(98, 54, 20, 5) & shell, mm, sigma=1.4, dl=dl)
    layers.append(layer(c))
    # -- the tail, low behind the shell, its row of knobs
    c = PC(key=key); skm = c.mat(*sk)
    c.form(c.limbm([(128, 70), (134, 68)], [6, 4]), skm, amb=amb, dl=dl - 0.1, sigma=1.0)
    layers.insert(0, layer(c))
    # -- the neck and head, lunging left; the jaws open
    c = PC(key=key); skm = c.mat(*sk); bk = c.mat(f['beak'], 3, max(1, min(len(PAL.ramp(f['beak'])) - 3, f.get('beak_first', 1)))); mo = c.mat('cloth_pink', 2, 2)
    neck = c.limbm([(68, 66), (56, 58), (46, 54)], [15, 12, 11])
    c.form(neck, skm, amb=amb, dl=dl, sigma=2.4)
    for xx in range(52, 66, 4):                                                # wrinkles round the neck
        for px, py in line_pts(xx, 50 + OY, xx + 2, 66 + OY):
            if neck[py, px]: c.l[py, px] -= 0.2
    head = c.ellipse(36, 50, 13, 10)
    c.form(head, skm, amb=amb, dl=dl + 0.04, sigma=3.0)
    mouth = c.poly([(36, 52), (20, 46), (18, 58), (34, 56)])
    c.paint(mouth, mo, 0.45)
    upper = c.poly([(44, 46), (30, 42), (20, 43), (16, 47), (20, 47), (36, 51)])
    lower = c.poly([(40, 56), (24, 58), (18, 60), (20, 63), (34, 62), (44, 58)])
    c.form(upper, bk, amb=amb, dl=dl + 0.1, sigma=1.2); c.form(lower, bk, amb=amb, dl=dl - 0.02, sigma=1.2)
    c.paint(c.poly([(17, 45), (14, 49), (19, 48)]), bk, 0.3)                                  # the hooked tip
    if f.get('horns'):
        hn = c.mat(f['horns'], 3, None); c.form(c.poly([(40, 42), (44, 32), (46, 43)]) | c.poly([(34, 42), (34, 33), (38, 42)]), hn, sigma=0.8, dl=0.1)
    layers.append(layer(c))
    # -- the near front leg, paddling at the surface, claws splayed
    c = PC(key=key); skm = c.mat(*sk)
    c.form(c.limbm([(64, 70), (56, 74), (48, 72)], [8, 7, 6]), skm, amb=amb, dl=dl, sigma=1.4)
    layers.append(layer(c))
    img = creature(layers, rim=dict(dx=-0.5, dy=-1.0, col=None, up=1, width=1))
    d = PC(key=key)
    ec = C(*f['eye']); d.dots([(34, 44), (35, 44), (36, 44), (34, 45), (35, 45), (36, 45)], ec); d.dots([(35, 45), (35, 44)], C('ink', 0))
    brow = PAL.darker(C(f['skin'], sk[2]), 2)
    d.dots([(32, 42), (33, 42), (34, 43), (35, 43), (36, 43), (37, 43)], brow)                           # the hard, angry brow
    cl = C(*f.get('claw', ('bark_pale', 3)))
    for (x0, y0, x1, y1) in ((47, 70, 43, 68), (47, 72, 42, 72), (47, 74, 43, 76)):
        d.line([(x0, y0), (x1, y1)], cl)
    return face_layer(img, d), (35, 45)


def marsh_snapper(fi, f, base='day'):
    kind = form_kind(f['name']); t = TT(base, kind)
    key = (-0.4, -0.8, 0.45)
    s = Scene(t); hz = 30
    sky(s, hz)
    # the dark pool: a bank of trees close behind (dark), roots twisting into the water
    hills(s, roll(hz + 2, 4, 0.07, 1, 3, 0.15), C(*lift(t, ('leaf_dark', 2))))
    treeline(s, roll(hz - 4, 3, 0.09, 2), 'leaf_dark', 1, seed=8, lobe=6.0)
    wr, wf = fen(t, 'water2')
    s.band(hz + 6, 210, C(wr, max(1, wf - 2)))
    band_wave(s, lambda x: 74 + 1.2 * math.sin(x * 0.2), 210, C(wr, max(1, wf - 3)))
    for (x0, y0) in ((128, hz + 4),):                                          # roots twisting down into the pool
        c = PC(key=key); m = c.mat('bark_dark', 3, 1)
        for j in range(3):
            c.form(c.limbm(c.curve([(x0 + j * 3 - 3, y0), (x0 + j * 5 - 4, y0 + 10), (x0 + j * 2, y0 + 22), (x0 + j * 6 - 6, y0 + 34)], 6), [4, 3, 2.6, 2]), m, sigma=1.0)
        s.over(single(c, 2))
    for (lx, ly, r) in ((14, 86, 10), (110, 90, 12), (24, 98, 8), (96, 80, 7)): lily_pad(s, lx, ly, r, t, ramp='leaf', first=2)
    # a sunbeam picks out the dragonfly
    shaft(s, 4, 16, 14, 22, y0=-22, y1=70, k=1)
    tr, foc = snapper_creature(f, t, key)
    s.over(tr)
    cs_w = C(*lift(t, ('foam', 0)))
    band_wave(s, lambda x: 71 + math.sin(x * 0.6), lambda x: 72.5, cs_w, 40, 130)                  # the waterline round shell and neck
    for (dx, dy) in ((-8, -6), (-5, -9), (-2, -10), (-10, -2)): put(s, 44 + dx, 72 + dy, cs_w)
    dragonfly(s, 14, 29, t)
    calm_bottom(s, 112, 2)
    return finish(s.img(), kind, 59, avoid=lambda p: 10 < p[0] < 130 and 30 < p[1] < 80), foc


PICS = {'bog_toad': (bog_toad, FROGS.BOG_FORMS), 'mire_slime': (mire_slime, SLIMES.MIRE_FORMS), 'reed_heron': (reed_heron, BIRDS.HERON_FORMS),
        'marsh_snapper': (marsh_snapper, REPT.SNAPPER_FORMS)}


# =========================================================================== 37. Mud Eel: coiled round a sunken branch, sparking
def eel_creature(f, t, key):
    """The eel coiled in clear shallows round a sunken branch, seen from above, its head raised out of the water toward us: one long
    smooth body in loops (thickest behind the head, tapering to the tail), the pale belly showing where it turns, a low ribbon fin along
    its back to the tail tip, two small fins behind the head, a row of pale green dots down each flank; a blunt head with a wide mouth
    and small forward eyes. Yellow sparks crackle along it."""
    dl = t['dl']; amb = t['amb']; layers = []
    bd = (f['body'], 3, max(1, min(len(PAL.ramp(f['body'])) - 3, f.get('first', 1))))
    # the body's path: from the raised head (upper middle) down and round the branch in an S, to the tail at the lower right
    path = [(66, 30), (64, 40), (54, 50), (34, 54), (22, 64), (30, 76), (54, 78), (80, 70), (100, 62), (114, 70), (112, 84), (98, 92), (84, 96)]
    q = PC().curve(path, 10)
    n = len(q); radii = [6.4 * (1.0 - 0.75 * (i / (n - 1.0)) ** 1.3) + 0.8 for i in range(n)]
    c = PC(key=key); bm = c.mat(*bd); bl = c.mat(f['belly'], 2, f.get('belly_first')); fm = c.mat(f['fin'], 2, max(1, f.get('fin_first', 1)))
    body = c.blank()
    for (x, y), r in zip(q, radii): body |= c.ellipse(x, y, r, r)
    # the fin ribbon along the back: a thin band just outside the body on its upper side
    fin = c.blank()
    for i, ((x, y), r) in enumerate(zip(q, radii)):
        if i < n * 0.12: continue
        fin |= c.ellipse(x - 0.4, y - r * 0.8, r * 0.55, r * 0.55 + 1.2)
    c.form(fin & ~body, fm, amb=amb, dl=dl, sigma=1.0)
    L = c.shade(body, amb=amb, sigma=3.0); c.paint(body, bm, L, dl)
    belly = c.blank()
    for (x, y), r in zip(q, radii): belly |= c.ellipse(x + r * 0.15, y + r * 0.72, r * 0.6, r * 0.32)
    c.paint(belly & body, bl, L, dl + 0.04)
    if f.get('crest'):
        cr = c.mat(f['crest'], 3, None)
        for i in range(int(n * 0.25), int(n * 0.8), int(n * 0.12)):
            x, y = q[i]; r = radii[i]
            c.form(c.poly([(x - 2.4, y - r + 1), (x, y - r - 5), (x + 2.4, y - r + 1)]), cr, sigma=0.8, dl=0.15)
    layers.append(layer(c))
    # -- the raised head: blunt, toward us, a wide mouth; the two small fins behind it
    c = PC(key=key); bm = c.mat(*bd); bl = c.mat(f['belly'], 2, f.get('belly_first')); fm = c.mat(f['fin'], 2, max(1, f.get('fin_first', 1)))
    for s_ in (-1, 1):
        c.form(c.poly([(66 + s_ * 5, 32), (66 + s_ * 12, 30), (66 + s_ * 11, 36), (66 + s_ * 5, 36)]), fm, sigma=0.8, dl=dl)
    head = c.ellipse(66, 22, 10, 9) | c.ellipse(66, 28, 8, 6)
    c.form(head, bm, amb=amb, dl=dl + 0.06, sigma=3.0)
    c.paint(head & c.ellipse(66, 27, 7, 4.2), bl, 0.55 + dl)
    if f.get('horns'):
        hn = c.mat(f['horns'], 3, None)
        for s_ in (-1, 1): c.form(c.poly([(66 + s_ * 4 - 1.5, 15), (66 + s_ * 6, 6), (66 + s_ * 4 + 1.8, 15)]), hn, sigma=0.8, dl=0.1)
    layers.append(layer(c))
    img = creature(layers, rim=dict(dx=-0.5, dy=-0.9, col=None, up=1, width=1))
    d = PC(key=key); ec = C(*f['eye'])
    d.dots([(60, 18), (61, 18), (60, 19), (61, 19), (71, 18), (72, 18), (71, 19), (72, 19)], ec); d.dots([(61, 19), (71, 19)], C('ink', 0))
    mc = C('ink', 1)
    d.dots([(59, 26), (60, 27), (61, 27), (62, 28), (63, 28), (64, 28), (65, 28), (66, 28), (67, 28), (68, 28), (69, 28), (70, 27), (71, 27), (72, 26)], mc)
    sc_ = C(*f.get('spots', ('reed', 3)))
    for i in range(int(n * 0.14), int(n * 0.92), 3):
        x, y = q[i]; r = radii[i]
        d.dot(x - r * 0.1, y + r * 0.15, sc_)
    return face_layer(img, d), q, radii


def mud_eel(fi, f, base='overcast'):
    kind = form_kind(f['name']); t = TT(base, kind)
    key = (-0.4, -0.8, 0.5)
    s = Scene(t)
    # the clear shallows from above: a mud floor seen through the water, a few stones and floating leaves, the sunken branch
    mr, mf = fen(t, 'mud')
    s.band(-22, 210, C(mr, mf + 1))
    for i in range(9):
        y = -16 + i * 26
        band_wave(s, lambda x, y=y: y + 4 * math.sin(x * 0.05 + i), lambda x, y=y: y + 9 + 3 * math.sin(x * 0.07 + i), C(mr, mf))
    for (x, y, r) in ((14, 20, 4), (118, 28, 5), (100, 100, 4), (20, 96, 3), (124, 112, 6), (40, 120, 4)):
        c = PC(key=key); m = c.mat('stone', 3, 1); c.form(c.ellipse(x, y, r, r * 0.7), m, sigma=1.0); s.over(single(c, 1))
    c = PC(key=key); m = c.mat('bark_dark', 3, 1)
    br = c.limbm([(-4, 86), (30, 70), (60, 64), (96, 66), (138, 52)], [7, 6, 5.5, 5, 4]) | c.limbm([(60, 64), (74, 48), (80, 40)], [4, 3, 2])
    c.form(br, m, sigma=1.4); s.over(single(c, 3))
    # the water over it all: glints on its surface
    ws = C(*lift(t, ('water_swamp', 6))); wg = C(*lift(t, ('foam', 0)))
    for i, (x, y) in enumerate(scatter_pts(0, -20, 134, 200, 40, 9, 31)): hline(s, x, x + 2 + i % 3, y, ws if i % 3 else wg)
    for (lx, ly, ang) in ((24, 36, -20), (108, 44, 30), (88, 12, 10)):
        c = PC(key=key); m = c.mat('leaf_autumn', 2, 2); leaf_shape(c, lx, ly, 8, 2.6, ang, m, lit=0.6); s.over(single(c, 1))
    eel, q, radii = eel_creature(f, t, key)
    # its shadow on the mud below (down and right), then the eel
    a = np.array(eel); sh = np.zeros((H, W), bool); op = a[..., 3] > 0
    sh[4:, 3:] = op[:-4, :-3]; s.set(steps(s.img(), sh & ~op, -1))
    s.over(eel)
    # where the raised neck breaks the surface: a ring
    for x in list(range(50, 58)) + list(range(75, 83)):
        put(s, x, 40 + 0.6 * math.sin(x), wg)
    img = s.img()
    sp1 = C('magic_gold', 4) if kind != 'ember' else C('fire', 5); sp2 = C('petal_yellow', 3)
    a = np.array(img)
    for i in range(6, len(q) - 4, 7):                                          # sparks: little jagged bolts leaving the body's edge
        x, y = q[i]; r = radii[i]; ang = 1.0 + i * 1.7
        ux, uy = math.cos(ang), math.sin(ang)
        pts = [(x + ux * (r + 1), y + uy * (r + 1)), (x + ux * (r + 3) - uy * 1.5, y + uy * (r + 3) + ux * 1.5), (x + ux * (r + 5) + uy * 1.0, y + uy * (r + 5) - ux * 1.0)]
        for j in range(len(pts) - 1):
            for px, py in line_pts(pts[j][0], pts[j][1] + OY, pts[j + 1][0], pts[j + 1][1] + OY):
                if 0 <= px < W and 0 <= py < H: a[py, px, :3] = sp1 if j == 0 else sp2
    img = Image.fromarray(a, 'RGBA')
    calm = Scene(t); calm.set(img); calm_bottom(calm, 120, 2)
    return finish(calm.img(), kind, 61, avoid=lambda p: 10 < p[0] < 124 and 6 < p[1] < 100), (66, 20)


# =========================================================================== 38. Lantern Jelly: rising over the night fen
def lantern_jelly_creature(f, t, cx=64.0, cy=30.0, Wb=27.0, Hb=17.0, sc=1.0, face=True):
    """The jelly seen from below and in front: a round umbrella of a bell with a frilled rim, the glowing lantern hanging low inside it,
    four short frilly arms round the lantern, eight long thin tentacles from the rim trailing down in a gentle S, two small dark eyes
    on the bell's front."""
    key = (0.0, 0.8, 0.6); dl = t['dl']; amb = t['amb'] + 0.12; layers = []
    Wb *= sc; Hb *= sc
    bell_r = f['bell']; rim_r = f.get('rim', bell_r); rim_y = cy + Hb * 0.25
    tc0 = C(f['tent'], min(len(PAL.ramp(f['tent'])) - 1, f.get('tent_step', 1) + 1)); tc1 = C(f['tent'], min(len(PAL.ramp(f['tent'])) - 1, f.get('tent_step', 1) + 2))
    c = PC(key=key)
    for i in range(8):
        u = (i + 0.5) / 8 * 2 - 1
        x0 = cx + u * Wb * 0.86; y0 = rim_y + 1
        pts = [(x0 + u * 6 * sc * tt + 4 * sc * math.sin(tt * 4.2 + i * 0.7), y0 + tt * 62 * sc) for tt in np.linspace(0, 1, 9)]
        c.line(pts, tc0 if i % 2 else tc1)
    layers.append(layer(c))
    # the lantern and the four frilly arms round it
    c = PC(key=key); lt = c.mat(f['lantern'], 3, max(1, len(PAL.ramp(f['lantern'])) - 4)); am = c.mat(f['arms'], 3, max(1, min(len(PAL.ramp(f['arms'])) - 3, f.get('arms_first', 1) + 1)))
    for j, s_ in enumerate((-0.42, -0.14, 0.14, 0.42)):
        pts = [(cx + s_ * Wb + 2.2 * sc * math.sin(tt * 5 + j), rim_y + tt * 18 * sc) for tt in np.linspace(0, 1, 7)]
        c.form(c.limbm(pts, [3.6 * sc, 3.0 * sc, 3.4 * sc, 2.6 * sc, 2.8 * sc, 2.0 * sc, 1.4 * sc]), am, amb=amb, dl=dl, sigma=1.0)
    lan = c.ellipse(cx, rim_y + 6 * sc, 5.5 * sc, 6.5 * sc)
    c.paint(lan, lt, 0.7); c.paint(c.ellipse(cx - 1, rim_y + 5 * sc, 2.6 * sc, 3.4 * sc), lt, 0.98)
    layers.append(layer(c))
    # the bell: an open umbrella seen from below, the lantern's glow lighting it from inside; a frilled pale rim
    c = PC(key=key); bm = c.mat(bell_r, 4, max(1, min(len(PAL.ramp(bell_r)) - 4, f.get('first', 1)))); rm = c.mat(rim_r, 2, None)
    lt2 = c.mat(f['lantern'], 2, max(1, len(PAL.ramp(f['lantern'])) - 3))
    bell = c.ellipse(cx, cy, Wb, Hb) & c.rect(0, -30, 134, rim_y)
    L = c.shade(bell, amb=amb, sigma=5.0 * sc, key=(-0.4, -0.7, 0.55)); c.paint(bell, bm, L, dl)
    c.paint(bell & c.ellipse(cx, rim_y, Wb * 0.42, Hb * 0.55), lt2, 0.55)                                # the glow through the bell
    frill = c.blank()
    for i in range(10):
        x = cx - Wb + (i + 0.5) * (2 * Wb) / 10; frill |= c.ellipse(x, rim_y + 0.5, Wb / 10 + 0.6, 2.6 * sc)
    c.form(frill & ~c.ellipse(cx, rim_y + 8 * sc, Wb * 0.3, 5 * sc), rm, sigma=1.0, dl=dl + 0.1)
    if f.get('spots'):
        sp = c.mat(f['spots'], 2, max(1, f.get('spot_first', 1)))
        for (dx, dy, r) in ((-0.55, -0.45, 2.4), (0.45, -0.55, 2.0), (-0.1, -0.75, 1.8), (0.72, -0.1, 1.6), (-0.78, -0.05, 1.6)):
            c.form(c.ellipse(cx + dx * Wb, cy + dy * Hb, r * sc, r * 0.8 * sc) & bell, sp, sigma=0.8)
    if f.get('crest'):
        cr = c.mat(f['crest'], 3, None)
        for dx in (-0.5, 0.0, 0.5):
            x = cx + dx * Wb; y = cy - Hb * math.sqrt(max(0.0, 1 - dx * dx)) + 2
            c.form(c.poly([(x - 3 * sc, y + 2), (x, y - 7 * sc), (x + 3 * sc, y + 2)]), cr, sigma=0.9, dl=0.15)
    if f.get('horns'):
        hn = c.mat(f['horns'], 3, None)
        for s_ in (-1, 1):
            x = cx + s_ * Wb * 0.45; y = cy - Hb * 0.9
            c.form(c.poly([(x - 2.4, y + 3), (x + s_ * 1.5, y - 7), (x + 2.4, y + 3)]), hn, sigma=0.9, dl=0.1)
    layers.append(layer(c))
    img = creature(layers, rim=dict(dx=0.0, dy=-1.0, col='light_cool' if t['name'] in ('night', 'dusk') else None, up=1, width=1))
    if face:
        d = PC(key=key); ec = C(*f['eye'])
        for s_ in (-1, 1): eye(d, int(cx + s_ * 6 * sc) - 1, int(cy - 2 * sc), ec, 2, 3)
        img = face_layer(img, d)
    return img


def lantern_jelly(fi, f, base='night'):
    kind = form_kind(f['name']); t = TT(base, kind)
    s = Scene(t); hz = 84
    sky(s, hz)
    moon = C(*lift(t, ('salt', 4) if t['name'] in ('night', 'dusk') else ('fur_cream', 4)))
    sun_disc(s, 112, 14, 6, col=moon, halo=C(*lift(t, t['sky'][1][:2])))
    if t['name'] in ('night', 'dusk'):
        for i, (x, y) in enumerate(scatter_pts(0, -20, 134, 60, 22, 10, 7)): put(s, x, y, C('salt', 3) if i % 3 else C('petal_yellow', 3))
    hills(s, roll(hz - 4, 3, 0.07, 3, 2, 0.13), C(*fen(t, 'far')))
    for (x, h, w) in ((16, 22, 26), (92, 18, 20)): willow(s, x, hz - 3, h, w, t, ramp='leaf_dark', first=max(1, fen(t, 'willow')[1]), far=2, seed=x)
    s.band(hz, 210, C(*fen(t, 'water')))
    reflect(s, hz, hz - 40, hz + 40, k=-1)
    # the two others, far behind: small glows
    for (x, y, r) in ((20, 34, 0.26), (116, 56, 0.2)):
        far = lantern_jelly_creature(f, t, cx=x, cy=y, sc=r, face=False)
        s.over(steps(far, np.ones((H, W), bool), -1))
        glow_pool(s, x, y + 2, 9 * r * 3, 7 * r * 3, None, k=1)
    jl = lantern_jelly_creature(f, t)
    s.over(jl)
    # the lantern's light on the reed tips below: the near reeds a step lighter where it falls
    for x in range(-2, 140, 7):
        reed_clump(s, x + (x * 5) % 4, 112, 24 + (x * 7) % 9, t, n=3, ramp=fen(t, "reed")[0], first=max(1, fen(t, "reed")[1] - 1), seed=x + 10, key=(0.0, -0.9, 0.4))
    glow_pool(s, 64, 92, 40, 14, None, k=2)
    calm_bottom(s, 116, 2)
    return finish(s.img(), kind, 67, avoid=lambda p: 30 < p[0] < 100 and 6 < p[1] < 96), (64, 28)


# =========================================================================== 39. Bloom Shambler: unfurling at sunrise
def shambler_creature(f, t, key, ox=0.0):
    """The walking marsh flower, 3/4 front facing right, its leaf-arms thrown wide: a thick green stalk body on two short root legs with
    splayed rootlets, two long pointed leaf-arms rooted at its shoulders, a single great bloom for a head facing forward and a little up
    (a round yellow centre with the face, eight broad evenly spaced petals, a collar of green sepals)."""
    dl = t['dl']; amb = t['amb']; layers = []
    X = lambda x: x + ox
    st = (f['stalk'], 3, max(1, min(len(PAL.ramp(f['stalk'])) - 3, f.get('stalk_first', 1))))
    lf = (f['leaf'], 3, max(1, min(len(PAL.ramp(f['leaf'])) - 3, f.get('leaf_first', 1))))
    # -- the root legs and rootlets
    c = PC(key=key); sm = c.mat(*st)
    for (hx, fx) in ((X(38), X(34)), (X(48), X(52))):
        c.form(c.limbm([(hx, 80), (fx, 90)], [7, 6]), sm, amb=amb, dl=dl - (0.12 if hx < X(40) else 0), sigma=1.4)
        for dx in (-5, -1, 3, 6):
            c.form(c.limbm([(fx, 89), (fx + dx, 93)], [2.4, 1.4]), sm, amb=amb, dl=dl - 0.05, sigma=0.6)
    layers.append(layer(c))
    # -- the stalk body
    c = PC(key=key); sm = c.mat(*st)
    body = c.poly([(X(34), 84), (X(36), 62), (X(38), 48), (X(48), 48), (X(52), 62), (X(54), 84)])
    c.form(body, sm, amb=amb, dl=dl, sigma=3.0)
    for px, py in line_pts(X(44), 50 + OY, X(45), 82 + OY): c.l[py, px] -= 0.2                  # a groove down the stalk
    layers.append(layer(c))
    # -- the leaf-arms thrown wide, rooted at the shoulders
    c = PC(key=key); lm = c.mat(*lf)
    for (sh_, mid, tip) in (((X(38), 54), (X(22), 44), (X(6), 30)), ((X(48), 54), (X(64), 46), (X(80), 36))):
        ux, uy = tip[0] - sh_[0], tip[1] - sh_[1]; L = math.hypot(ux, uy); ux, uy = ux / L, uy / L; nx, ny = -uy, ux
        leaf = c.poly([sh_, (mid[0] + nx * 6, mid[1] + ny * 6), tip, (mid[0] - nx * 5, mid[1] - ny * 5)])
        c.form(leaf, lm, amb=amb, dl=dl + 0.04, sigma=2.0)
        for px, py in line_pts(sh_[0], sh_[1] + OY, tip[0] - ux * 3, tip[1] - uy * 3 + OY):
            if leaf[py, px]: c.l[py, px] += 0.25                                               # the midrib
    layers.append(layer(c))
    # -- the bloom: sepals, eight petals round the centre, the face on the centre
    c = PC(key=key); lm = c.mat(*lf); pm = c.mat(f['petal'], 3, max(1, min(len(PAL.ramp(f['petal'])) - 3, f.get('petal_first', 1))))
    cm = c.mat(f['centre'], 3, max(1, min(len(PAL.ramp(f['centre'])) - 3, f.get('centre_first', 1))))
    bx, by = X(44), 30
    for i in range(5):
        a = math.radians(60 + i * 15)
        c.form(c.poly([(bx - 4 + i * 2, by + 12), (bx - 6 + i * 3 + math.cos(a) * 2, by + 18), (bx - 2 + i * 2, by + 13)]), lm, sigma=0.8, dl=dl)
    for i in list(range(1, 8, 2)) + list(range(0, 8, 2)):                       # the back four first, then the front four over them
        a = math.radians(-100 + i * 45)
        ux, uy = math.cos(a), math.sin(a) * 0.86
        root = (bx + ux * 5, by + uy * 5); tip = (bx + ux * 21, by + uy * 21)
        nx, ny = -uy, ux
        w_ = 5.0 if i % 2 == 0 else 4.4
        pet = c.poly([(root[0] + nx * 2, root[1] + ny * 2), (bx + ux * 13 + nx * w_, by + uy * 13 + ny * w_), (tip[0] + nx * 2.8, tip[1] + ny * 2.8),
                      (bx + ux * 22.5, by + uy * 22.5), (tip[0] - nx * 2.8, tip[1] - ny * 2.8), (bx + ux * 13 - nx * w_, by + uy * 13 - ny * w_), (root[0] - nx * 2, root[1] - ny * 2)])
        c.form(pet, pm, amb=amb + 0.05, dl=dl + (0.0 if i % 2 == 0 else -0.16), sigma=2.0)
        if i % 2 == 0:                                                          # the front petals: an inner line round them parts them from the back ones
            edge = pet & ~shrink(pet, 1)
            c.l[edge & (c.m == pm)] -= 0.22
        for px, py in line_pts(root[0], root[1] + OY, tip[0] - ux * 2, tip[1] - uy * 2 + OY):
            if pet[py, px]: c.l[py, px] -= 0.1
    centre = c.ellipse(bx, by, 8.0, 7.4)
    c.form(centre, cm, amb=amb, dl=dl + 0.08, sigma=2.2)
    if f.get('crest'):
        cr = c.mat(f['crest'], 3, None)
        for dx in (-6, 0, 6): c.form(c.poly([(bx + dx - 2, by - 19), (bx + dx, by - 27), (bx + dx + 2, by - 19)]), cr, sigma=0.8, dl=0.1)
    if f.get('horns'):
        hn = c.mat(f['horns'], 3, None)
        for s_ in (-1, 1): c.form(c.poly([(bx + s_ * 4 - 1.5, by - 6), (bx + s_ * 6, by - 12), (bx + s_ * 4 + 1.8, by - 6)]), hn, sigma=0.7, dl=0.1)
    layers.append(layer(c))
    img = creature(layers, rim=dict(dx=0.9, dy=-0.4, col='cloth_pink' if t['name'] in ('dawn',) else None, up=1, width=1))
    d = PC(key=key)
    ec = C('ink', 0) if f['name'] != 'Pale' else C('petal_red', 1)
    eye(d, bx - 4, by - 3, ec, 2, 3); eye(d, bx + 2, by - 3, ec, 2, 3)
    mc = PAL.darker(C(f['centre'], max(1, f.get('centre_first', 1))), 2)
    d.dots([(bx - 2, by + 2), (bx - 1, by + 3), (bx, by + 3), (bx + 1, by + 2)], mc)
    return face_layer(img, d), (bx, by)


def bloom_shambler(fi, f, base='dawn'):
    kind = form_kind(f['name']); t = TT(base, kind)
    key = (0.85, -0.4, 0.4)
    s = Scene(t); hz = 58
    fen_backdrop(s, t, hz, seed=6)
    sun_disc(s, 104, hz - 6, 7, col=C(*lift(t, t['sun'])), halo=C(*lift(t, ('fur_cream', 3))))
    mist(s, lambda x: hz - 6 + 2 * math.sin(x * 0.05), h=10, k=1)
    # the little island garden: a mound of swamp grass with flowers and sprouts
    gr = ('grass_swamp', 5) if t['name'] not in ('dusk', 'night') else ('grass_swamp', 3)
    band_wave(s, lambda x: 78 - 10 * math.exp(-((x - 44) / 46.0) ** 2) + 1.5 * math.sin(x * 0.2), 210, C(*lift(t, gr)))
    band_wave(s, lambda x: 90 + 1.5 * math.sin(x * 0.1), 210, C(*lift(t, (gr[0], gr[1] - 1))))
    for i, (x, y) in enumerate(scatter_pts(0, 74, 134, 104, 22, 9, 5)):
        flowers(s, [(x, y)], C(*lift(t, ('cloth_pink', 3) if i % 2 else ('petal_yellow', 3))), C('petal_yellow', 2), size=3)
    # sprouts shooting up round its feet
    c = PC(key=key); m = c.mat('leaf', 3, 2)
    for (x, y, h) in ((18, 92, 9), (68, 90, 11), (80, 94, 7), (8, 96, 6), (60, 98, 7)):
        c.form(c.limbm([(x, y), (x + 1, y - h)], [2, 1.4]), m, sigma=0.6)
        leaf_shape(c, x + 1, y - h + 2, 5, 1.8, -40, m, 0.7); leaf_shape(c, x, y - h + 3, 4, 1.6, -150, m, 0.6)
    s.over(single(c, 1))
    s.set(shadow_on(s.img(), 44, 92, 16, 2.0, k=1))
    sh, foc = shambler_creature(f, t, key, ox=0)
    s.over(sh)
    # the swirl of petals and pollen sweeping off to the right
    pet = C(*lift(t, (f['petal'], min(len(PAL.ramp(f['petal'])) - 1, f.get('petal_first', 1) + 2)))); pol = C('petal_yellow', 4)
    swirl = [(62 + i * 4.4, 30 - 14 * math.sin(i * 0.32) + i * 1.6) for i in range(15)]
    img = motes(s.img(), swirl[::2], [pet], 'petal'); img = motes(img, swirl[1::2], [pol, pet], 'dot')
    img = motes(img, [(x + 3, y + 6) for (x, y) in swirl[2::3]], [pet], 'petal')
    calm = Scene(t); calm.set(img); calm_bottom(calm, 112, 2)
    return finish(calm.img(), kind, 71, avoid=lambda p: 0 < p[0] < 90 and 6 < p[1] < 96), foc


# =========================================================================== 40. Fen Croc: lunging out of the water at us
def croc_creature(f, t, key):
    """The crocodile lunging out of the water toward us and to the left, 3/4, jaws wide: the long flat upper jaw raised (teeth along
    its edge, the nostril bump at its tip), the lower jaw dropped (pale below, teeth along it, the pink tongue inside); both hinge at
    the back of the skull, under the eyes, which sit on raised bumps on top of the head; the plated neck and back trail behind it into
    the water; one front leg splayed at the surface."""
    dl = t['dl']; amb = t['amb']; layers = []
    bd = (f['body'], 3, max(1, min(len(PAL.ramp(f['body'])) - 3, f.get('first', 1))))
    bl = (f['belly'], 3, max(1, min(len(PAL.ramp(f['belly'])) - 3, f.get('belly_first', 1))))
    pl = (f['plates'], 3, max(1, min(len(PAL.ramp(f['plates'])) - 3, f.get('plates_first', 1))))
    # -- the back trailing into the water, its square plates, the far front leg
    c = PC(key=key); bm = c.mat(*bd); pm = c.mat(*pl)
    back = c.poly([(86, 46), (110, 52), (134, 62), (134, 84), (86, 84)])
    c.form(back, bm, amb=amb, dl=dl - 0.08, sigma=4.0)
    for i in range(5):
        x = 100 + i * 8; y = 50 + i * 2.6
        c.form(c.rect(x - 3, y - 2, x + 3, y + 2.5), pm, sigma=0.8, dl=dl)
    if f.get('stripes'):
        sd = c.mat(f['stripes'], 2, max(1, f.get('stripe_first', 0)))
        for i in range(4): c.paint(c.rell(104 + i * 8, 64 + i * 2, 2, 8, -10) & back, sd, 0.4)
    if f.get('moss'):
        mm = c.mat(f['moss'], 3, 2)
        for i in range(4): c.form(c.ellipse(103 + i * 8, 49 + i * 2.6, 2.2, 1.6), mm, sigma=0.6)
    layers.append(layer(c))
    # -- the lower jaw: from the hinge down to the chin, its pale underside, the tongue, teeth up along its edge
    c = PC(key=key); bm = c.mat(*bd); blm = c.mat(*bl); mo = c.mat('berry', 3, 1); tm = c.mat('salt', 2, 2)
    hinge = (84, 56)
    lower = c.poly([(hinge[0] + 6, 52), (hinge[0] + 4, 66), (60, 74), (32, 80), (24, 79), (26, 74), (56, 64)])
    c.form(lower, bm, amb=amb, dl=dl - 0.02, sigma=2.2)
    c.paint(lower & c.poly([(hinge[0] + 6, 62), (60, 72), (30, 80), (24, 79), (30, 82), (60, 78), (hinge[0] + 6, 70)]), blm, 0.5 + dl)
    inside = c.poly([(hinge[0], 52), (56, 63), (30, 72), (28, 74), (58, 66), (hinge[0] + 2, 58)])
    mouth = c.poly([(hinge[0] + 2, 48), (60, 36), (44, 30), (40, 50), (44, 68), (58, 64), (hinge[0] + 4, 58)])
    c.paint(mouth, mo, 0.4)
    c.form(c.ellipse(70, 56, 10, 4), mo, sigma=1.4, dl=0.15)                                   # the tongue, by the hinge
    for i in range(8):                                                         # the lower teeth: up along the jaw's edge
        tt = i / 7.0; x = 30 + tt * 46; y = 71 - tt * 12
        c.paint(c.poly([(x - 1.6, y + 1.0), (x + 1.6, y + 0.4), (x + 0.2, y - 3.6)]), tm, 0.6)
    layers.append(layer(c))
    # -- the upper jaw raised up and out to the left, teeth down along its edge; the skull and the eye bumps behind
    c = PC(key=key); bm = c.mat(*bd); tm = c.mat('salt', 2, 2)
    skull = c.ellipse(92, 44, 14, 11)
    upper = c.poly([(hinge[0] + 4, 52), (96, 36), (60, 22), (28, 10), (18, 12), (20, 18), (30, 22), (58, 36), (hinge[0] - 2, 50)])
    c.form(upper | skull, bm, amb=amb, dl=dl + 0.04, sigma=3.0)
    c.form(c.ellipse(20, 12, 4.5, 3.4), bm, amb=amb, dl=dl + 0.14, sigma=1.0)                     # the nostril bump at the tip
    for i in range(9):                                                         # the upper teeth: down along its edge
        tt = i / 8.0; x = 24 + tt * 56; y = 19 + tt * 29
        c.paint(c.poly([(x - 1.6, y - 0.8), (x + 1.6, y - 0.2), (x + 1.0, y + 3.8)]), tm, 0.7)
    for i in range(4):                                                         # the bumpy ridges along the snout's top
        c.add(c.ellipse(40 + i * 12, 24 + i * 5.4, 2.6, 1.6) & upper, 0.16)
    for (ex_, ey_, r) in ((88, 32, 5.6), (100, 36, 4.6)):                      # the eye bumps on top of the skull
        c.form(c.ellipse(ex_, ey_, r, r * 0.85), bm, amb=amb, dl=dl + 0.1, sigma=1.4)
    if f.get('horns'):
        hn = c.mat(f['horns'], 3, None)
        c.form(c.poly([(92, 29), (98, 18), (96, 30)]) | c.poly([(102, 33), (108, 24), (106, 35)]), hn, sigma=0.8, dl=0.1)
    layers.append(layer(c))
    # -- the near front leg, splayed out at the surface, clawed
    c = PC(key=key); bm = c.mat(*bd)
    c.form(c.limbm([(100, 70), (110, 78), (118, 80)], [9, 7, 6]), bm, amb=amb, dl=dl, sigma=1.4)
    layers.append(layer(c))
    img = creature(layers, rim=dict(dx=0.0, dy=-1.0, col='cloth_orange' if t['name'] in ('dusk', 'gold') else None, up=1, width=1))
    d = PC(key=key); ec = C(*f['eye'])
    for (ex_, ey_, w_) in ((86, 29, 4), (99, 34, 3)):
        eye(d, ex_, ey_, ec, w_, 3); d.dots([(ex_ + w_ // 2, ey_), (ex_ + w_ // 2, ey_ + 1), (ex_ + w_ // 2, ey_ + 2)], C('ink', 0))
    d.dots([(18, 10), (19, 10), (22, 10)], C('ink', 1))
    cl = C(*f.get('claw', ('bark_pale', 3)))
    for dy_ in (-2, 0, 2): d.line([(121, 80 + dy_ * 0.5), (125, 80 + dy_)], cl)
    return face_layer(img, d), (88, 31)


def fen_croc(fi, f, base='dusk'):
    kind = form_kind(f['name']); t = TT(base, kind)
    key = (0.6, -0.6, 0.5)
    s = Scene(t); hz = 50
    fen_backdrop(s, t, hz, seed=8, far_reeds=False, willows=False)
    treeline(s, roll(26, 4, 0.08, 1, 3, 0.17), fen(t, 'willow')[0], max(1, fen(t, 'willow')[1] - 1), seed=9, lobe=7.0)
    s.set(steps(s.img(), SCN.ridge_mask(PC(), roll(40, 3, 0.06, 2), bottom=hz), -1))
    reflect(s, hz, hz - 24, hz + 24, k=-1)
    for (x, h) in ((12, 10), (24, 7), (118, 12), (106, 8)):                    # cypress knees
        c = PC(key=key); m = c.mat('bark_dark', 3, 1)
        c.form(c.poly([(x - 4, hz + 14), (x - 1, hz + 14 - h), (x + 2, hz + 14 - h - 1), (x + 4, hz + 14)]), m, sigma=1.0)
        s.over(single(c, 1))
    cr, foc = croc_creature(f, t, key)
    s.over(cr)
    # the water exploding round it: a crown of spray, backlit
    sp = C(*lift(t, ('foam', 0))); sp2 = C(*lift(t, ('cloth_orange', 4) if t['name'] == 'dusk' else ('foam', 1)))
    c = PC(); spray = c.blank()
    rng = np.random.RandomState(5)
    for i in range(22):
        a = math.pi * (0.04 + 0.92 * i / 21.0); r = 44 + rng.rand() * 18
        x = 76 + math.cos(a) * r; y = 84 - math.sin(a) * r * (0.22 + 0.2 * rng.rand())
        spray |= c.ellipse(x, y, 2.6 - (i % 3) * 0.5, 2.0 - (i % 2) * 0.5)
    for i in range(9):
        x = 18 + i * 13 + rng.rand() * 4
        spray |= c.poly([(x - 4, 86), (x - 1, 80 - rng.rand() * 4), (x + 4, 86)])
    spray &= ~mask_of(cr)
    s.fill(spray, sp); s.fill(spray & ~shrink(spray, 1) & ~c.rect(0, -30, 134, 70), sp2)
    band_wave(s, lambda x: 84 + 1.4 * math.sin(x * 0.4), 210, C(*fen(t, 'water2')))
    band_wave(s, lambda x: 83 + 1.4 * math.sin(x * 0.4), lambda x: 85.5, sp)
    img = motes(s.img(), scatter_pts(0, 40, 134, 76, 12, 8, 3, avoid=lambda p: 14 < p[0] < 120 and p[1] < 84), [sp, sp2], 'big')
    calm = Scene(t); calm.set(img); calm_bottom(calm, 112, 2)
    return finish(calm.img(), kind, 73, avoid=lambda p: 20 < p[0] < 114 and -4 < p[1] < 96), foc


PICS.update({'mud_eel': (mud_eel, SERP.EEL_FORMS), 'lantern_jelly': (lantern_jelly, JELLY.LANTERN_FORMS),
             'bloom_shambler': (bloom_shambler, SHROOM.SHAMBLER_FORMS), 'fen_croc': (fen_croc, REPT.CROC_FORMS)})

if __name__ == '__main__':
    import sys
    for sid in (sys.argv[1:] or PICS):
        fn, forms = PICS[sid]; tall = [fn(i, f)[0] for i, f in enumerate(forms)]
