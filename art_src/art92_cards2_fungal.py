# 0.92.0 (cards2): Sporehollow's card pictures (CARD_ART_BRIEFS.md section F, 73-80). Each species: pic(form_index, f) -> the tall
# picture (134 x 224) of that form and its focus point (master coordinates), its creature drawn in its brief's pose and camera, its
# colours the world sheet's (the form dicts of the region's creature rigs, art92_cr2_*.py, read only), in its scene and light.
import math
import numpy as np
from art92_cards2_zones import *          # noqa: F401,F403
from art92_cards2_swamp import toad_creature
import art92_cr2_shrooms as SHROOM
import art92_cr2_slimes as SLIMES
import art92_cr2_beasts as BEASTS
import art92_cr2_frogs as FROGS
import art92_cr2_reptiles as REPT

GROVE = {   # Sporehollow by hour: ground (moss_fungal step), far caps (ramp, step), near caps, stems, glow colour of flowers and spots
    'twilight': dict(ground=('moss_fungal', 3), ground2=('moss_fungal', 2), cap_far=('water_teal', 3), cap=('crystal_violet', 1), stem=('bark_pale', 2), glow=('magic_teal', 4)),
    'night': dict(ground=('moss_fungal', 2), ground2=('moss_fungal', 1), cap_far=('cloth_navy', 2), cap=('cloth_purple', 1), stem=('bark_pale', 1), glow=('magic_teal', 4)),
    'gold': dict(ground=('moss_fungal', 4), ground2=('moss_fungal', 3), cap_far=('leaf_teal', 2), cap=('crystal_violet', 2), stem=('bark_pale', 3), glow=('magic_gold', 4)),
    'dusk': dict(ground=('moss_fungal', 2), ground2=('moss_fungal', 1), cap_far=('cloth_purple', 2), cap=('cloth_purple', 1), stem=('bark_pale', 1), glow=('magic_teal', 3)),
    'fog': dict(ground=('moss_fungal', 4), ground2=('moss_fungal', 3), cap_far=('stone', 4), cap=('crystal_violet', 2), stem=('bark_pale', 3), glow=('magic_teal', 4)),
}


def grove(t, k):
    d = GROVE.get(t['name'], GROVE['twilight']); return lift(t, d[k])


def grove_backdrop(s, t, hz, seed=1, far=((14, 30, 26), (52, 38, 30), (98, 34, 36), (128, 26, 24)), near=(), spores_n=24):
    """Sporehollow behind: the teal twilight sky, rows of giant mushroom trees fading back (paler, flatter), the mossy floor, glowing
    flowers in drifts, spores drifting in the air."""
    sky(s, hz)
    gc = C(*grove(t, 'glow'))
    fr, ff = grove(t, 'cap_far')
    for (x, h, w) in far:
        giant_mushroom(s, x, hz + 2, h, w, t, cap=fr, cap_first=max(1, ff), stem=fr, stem_first=max(1, ff + 1), far=2, seed=int(x), gills=False)
    hills(s, roll(hz, 2, 0.08, seed, 2, 0.15), C(*grove(t, 'ground2')))
    band_wave(s, lambda x: hz + 6 + 1.5 * math.sin(x * 0.06 + seed), 210, C(*grove(t, 'ground')))
    cr, cf = grove(t, 'cap'); sr, sf = grove(t, 'stem')
    for (x, h, w) in near:
        giant_mushroom(s, x, hz + 8, h, w, t, cap=cr, cap_first=max(1, cf), stem=sr, stem_first=max(1, sf), far=1, seed=int(x) + 3, spots=gc)
    for i, (x, y) in enumerate(scatter_pts(0, hz + 8, 134, 200, 30, 9, seed + 2)):
        if (x * 0.11 + y * 0.07) % 2 < 1.0:
            flowers(s, [(x, y)], gc if i % 3 else C('magic_violet', 4), C('salt', 3), size=3)


def air_spores(img, t, n=24, seed=5, box=(0, -22, 134, 110), avoid=None):
    gc = C(*grove(t, 'glow')); g2 = PAL.darker(gc, 1)
    pts = scatter_pts(box[0], box[1], box[2], box[3], n, 9, seed, avoid=avoid)
    img = motes(img, pts[::3], [gc], 'plus' if False else 'big')
    return motes(img, [p for i, p in enumerate(pts) if i % 3], [gc, g2], 'dot')


# =========================================================================== 73. Lantern Capling: walking toward us with its light
def capling_creature(f, t, key, ox=0.0, oy=0.0):
    """The capling walking toward us and to the right, 3/4: a stout pale stem body with its face on it (two dark eyes, a small mouth),
    two stubby legs with round feet (the near one stepping forward), two short arms, a broad round cap with pale glowing spots and pale
    gills under its rim, ONE glowing bulb hanging from the cap's front edge on a thin stalk like an angler's lantern."""
    dl = t['dl']; amb = t['amb'] + 0.04; layers = []
    X = lambda x: x + ox; Y = lambda y: y + oy
    st = (f['stem'], 3, max(1, min(len(PAL.ramp(f['stem'])) - 3, f.get('stem_first', 2))))
    cp = (f['cap'], 4, max(1, min(len(PAL.ramp(f['cap'])) - 4, f.get('cap_first', 1))))
    # -- the far leg and far arm
    c = PC(key=key); sm = c.mat(*st)
    c.form(c.limbm([(X(46), Y(72)), (X(44), Y(84))], [8, 7]), sm, amb=amb, dl=dl - 0.18, sigma=1.4)
    c.form(c.ellipse(X(43), Y(86), 6, 3), sm, amb=amb, dl=dl - 0.2, sigma=1.0)
    c.form(c.limbm([(X(40), Y(60)), (X(34), Y(68))], [6, 5]), sm, amb=amb, dl=dl - 0.18, sigma=1.0)
    layers.append(layer(c))
    # -- the body (the stem) and the near leg stepping out, the near arm
    c = PC(key=key); sm = c.mat(*st)
    body = c.ellipse(X(54), Y(64), 15, 17)
    c.form(body, sm, amb=amb, dl=dl, sigma=4.0)
    c.form(c.limbm([(X(60), Y(74)), (X(64), Y(86))], [8.5, 7.5]), sm, amb=amb, dl=dl, sigma=1.4)
    c.form(c.ellipse(X(66), Y(88), 7, 3.4), sm, amb=amb, dl=dl, sigma=1.0)
    c.form(c.limbm([(X(66), Y(60)), (X(74), Y(64))], [6.4, 5.4]), sm, amb=amb, dl=dl + 0.04, sigma=1.0)
    layers.append(layer(c))
    # -- the cap: a broad dome, its gills under the rim, glowing spots; the lantern stalk from its front edge
    c = PC(key=key); cm = c.mat(*cp); gm = c.mat(f['gill'], 2, f.get('gill_first'))
    gl = c.mat(f['glow'], 3, max(1, len(PAL.ramp(f['glow'])) - 3))
    capm = c.ellipse(X(52), Y(44), 32, 20) & c.rect(0, -30, 134, Y(47))
    c.form(capm, cm, amb=amb, dl=dl, sigma=6.0)
    und = c.ellipse(X(52), Y(47), 30, 5) & ~capm
    c.paint(und, gm, 0.45)
    for i in range(-5, 6):                                                    # the gills: fine lines radiating under the rim
        x0 = X(52 + i * 5)
        for px, py in line_pts(X(52) + i * 1.2, Y(46) + OY, x0, Y(50) + OY):
            if und[py, px]: c.l[py, px] -= 0.3
    if f.get('crest'):
        cr = c.mat(f['crest'], 3, None)
        for dx in (-14, 0, 14):
            y = Y(44) - 20 * math.sqrt(max(0.0, 1 - (dx / 32.0) ** 2)) + 3
            c.form(c.poly([(X(52 + dx) - 3, y + 2), (X(52 + dx), y - 7), (X(52 + dx) + 3, y + 2)]), cr, sigma=0.9, dl=0.15)
    if f.get('horns'):
        hn = c.mat(f['horns'], 3, None)
        for s_ in (-1, 1): c.form(c.poly([(X(52 + s_ * 10) - 2.4, Y(28)), (X(52 + s_ * 13), Y(18)), (X(52 + s_ * 10) + 2.4, Y(27))]), hn, sigma=0.9, dl=0.1)
    layers.append(layer(c))
    img = creature(layers, rim=dict(dx=0.8, dy=-0.4, col=f['glow'] if t['name'] in ('night', 'twilight', 'dusk') else None, up=1, width=1))
    # the glowing spots on the cap and the lantern: drawn bright, not outlined
    d = PC(key=key)
    sc_ = C(*f['spot'])
    for (dx, dy) in ((-18, -8), (-8, -14), (4, -16), (16, -10), (24, -4), (-24, -2), (-2, -6), (10, -4)):
        d.dots([(X(52 + dx), Y(44 + dy)), (X(53 + dx), Y(44 + dy)), (X(52 + dx), Y(45 + dy)), (X(53 + dx), Y(45 + dy))], sc_)
    stalk = C(f['stem'], 1)
    d.line([(X(76), Y(46)), (X(80), Y(49)), (X(82), Y(54))], stalk)
    gl1, gl2, gl3 = C(f['glow'], -1), C(f['glow'], -2), C(f['glow'], -3)
    bx, by = X(82.5), Y(59.5)                                                  # the bulb: a bright ball, hottest at its middle
    for yy in range(int(by) - 5, int(by) + 6):
        for xx in range(int(bx) - 5, int(bx) + 6):
            r2 = (xx + 0.5 - bx) ** 2 + (yy + 0.5 - by) ** 2
            if r2 <= 4.6 ** 2: d.dot(xx, yy, gl1 if r2 <= 1.6 ** 2 else (gl2 if r2 <= 3.2 ** 2 else gl3))
    ec = C(*f['eye'])
    eye(d, X(52), Y(58), ec, 3, 4, glint=C('foam', 1) if f['eye'][0] == 'ink' else None); eye(d, X(60), Y(58), ec, 3, 4, glint=C('foam', 1) if f['eye'][0] == 'ink' else None)
    mc = PAL.darker(C(f['stem'], st[2]), 2)
    d.dots([(X(55), Y(66)), (X(56), Y(67)), (X(57), Y(67)), (X(58), Y(66))], mc)
    return face_layer(img, d), (X(56), Y(60)), (X(82.5), Y(59.5))


def glow_capling(fi, f, base='night'):
    kind = form_kind(f['name']); t = TT(base, kind)
    s = Scene(t); hz = 60
    grove_backdrop(s, t, hz, seed=3, far=((8, 34, 24), (40, 44, 30), (96, 40, 34), (126, 30, 22)), near=((118, 70, 40), (14, 62, 30)))
    # the mossy root it walks along: a thick root running down toward us across the floor
    c = PC(key=(0.6, -0.4, 0.6)); m = c.mat('bark_dark', 3, 1); mm = c.mat('moss_fungal', 3, 3)
    root = c.limbm(c.curve([(-4, 104), (30, 96), (70, 92), (110, 98), (138, 108)], 10), [20, 18, 18, 18, 20])
    c.form(root, m, sigma=3.0); c.form(root & c.rect(0, -30, 134, 90), mm, sigma=1.2, dl=0.1)
    s.over(single(c, 4))
    key = (0.75, -0.25, 0.6)                                                   # the lantern is the key: in front, to the right
    cap, foc, bulb = capling_creature(f, t, key, ox=0, oy=0)
    glow_pool(s, bulb[0], bulb[1] + 26, 34, 12, None, k=2)
    glow_pool(s, bulb[0], bulb[1], 14, 14, None, k=2)
    s.set(shadow_on(s.img(), 56, 89, 18, 2.2, k=1))
    s.over(cap)
    img = air_spores(s.img(), t, n=18, seed=9, avoid=lambda p: 18 < p[0] < 90 and 20 < p[1] < 92)
    img = motes(img, [(28, 40), (24, 46), (32, 34)], [C(f['glow'], -2)], 'dot')            # spore motes following it like moths
    calm = Scene(t); calm.set(img); calm_bottom(calm, 118, 2)
    return finish(calm.img(), kind, 79, avoid=lambda p: 18 < p[0] < 92 and 20 < p[1] < 92), foc


# =========================================================================== 74. Spore Slime: the sneeze
def spore_slime_creature(f, t, key, cx=67.0, base=90.0):
    """The slime facing us, squashed in a sneeze: a wide purple dome (it keeps its volume: wider as it flattens), pale spore specks
    placed on its sides, a darker core low inside, two eyes squeezed shut, a small open mouth; three small mushrooms rooted in its top,
    the middle one tallest."""
    dl = t['dl']; amb = t['amb'] + 0.04; layers = []
    bd = (f['body'], 4, max(1, min(len(PAL.ramp(f['body'])) - 4, f.get('first', 1))))
    # -- the three mushrooms (behind the dome's top edge: their stems rooted in it)
    c = PC(key=key); cm = c.mat(f['cap'], 3, max(1, min(len(PAL.ramp(f['cap'])) - 3, f.get('cap_first', 1)))); sm = c.mat(f['stem'], 2, None)
    gm = c.mat(f['gill'], 2, max(1, f.get('gill_first', 1)))
    tops = []
    for (dx, h, r) in ((-15, 14, 8), (0, 22, 10), (15, 13, 7.5)):
        x = cx + dx; root_y = base - 36 + abs(dx) * 0.3
        c.form(c.rect(x - 2, root_y - h, x + 2.4, root_y + 4), sm, sigma=1.0)
        c.paint(c.ellipse(x + 0.2, root_y - h + 1.2, r - 0.6, 1.6), gm, 0.4)
        c.form(c.ellipse(x + 0.2, root_y - h, r, r * 0.66) & c.rect(0, -30, 134, root_y - h + 0.6), cm, sigma=2.0, dl=0.06)
        tops.append((x, root_y - h - r * 0.5))
    layers.append(layer(c))
    # -- the dome, squashed wide
    c = PC(key=key); bm = c.mat(*bd); co = c.mat(f['core'], 2, max(1, f.get('core_first', 1)))
    dome = c.ellipse(cx, base - 18, 40, 22) & c.rect(0, -30, 134, base)
    L = c.shade(dome, amb=amb, sigma=8.0); c.paint(dome, bm, L, dl)
    c.add(c.ellipse(cx - 10, base - 9, 20, 7) & dome, -0.12)                  # the darker core, low inside
    if f.get('stripes'):
        sd = c.mat(f['stripes'], 2, max(1, f.get('stripe_first', 1)))
        for dx in (-26, -14, 14, 26): c.paint(c.rell(cx + dx, base - 26, 2.2, 7, dx * 0.6) & dome, sd, 0.45)
    if f.get('crystals'):
        cr = c.mat(f['crystals'], 3, None)
        for (dx, hh) in ((-30, 7), (30, 7)):
            c.form(c.poly([(cx + dx - 3, base - 28), (cx + dx + dx * 0.05, base - 30 - hh), (cx + dx + 3, base - 28)]), cr, sigma=0.8, dl=0.15)
    if f.get('horns'):
        hn = c.mat(f['horns'], 3, None)
        for s_ in (-1, 1): c.form(c.poly([(cx + s_ * 24 - 2.6, base - 34), (cx + s_ * 28, base - 46), (cx + s_ * 25 + 2.6, base - 33)]), hn, sigma=0.9, dl=0.1)
    layers.append(layer(c))
    img = creature(layers, rim=dict(dx=0.0, dy=-1.0, col=None, up=1, width=1))
    d = PC(key=key)
    ec = C('ink', 1)
    for s_ in (-1, 1):                                                        # eyes squeezed shut: > <, thick strokes
        ex = cx + s_ * 13
        for (dx, dy) in ((-4, -3), (-3, -3), (-2, -2), (-1, -2), (0, -1), (1, 0), (0, 1), (-1, 2), (-2, 2), (-3, 3), (-4, 3)):
            d.dot(ex + s_ * -dx, base - 26 + dy, ec)
    mo = C('berry', 1); mi = C('cloth_pink', 2)
    for yy in range(-4, 5):
        for xx in range(-4, 5):
            r2 = xx * xx * 1.2 + yy * yy
            if r2 <= 15: d.dot(cx + xx, base - 14 + yy, mo if r2 > 6 else mi)
    sp = C(*f['spore'])
    for (dx, dy) in ((-30, -14), (-34, -6), (-24, -4), (28, -12), (33, -5), (22, -6), (-18, -28), (20, -30)):
        d.dots([(cx + dx, base + dy), (cx + dx + 1, base + dy)], sp)
    return face_layer(img, d), tops


def spore_slime(fi, f, base='twilight'):
    kind = form_kind(f['name']); t = TT(base, kind)
    key = (-0.5, -0.7, 0.5)
    s = Scene(t); hz = 62
    grove_backdrop(s, t, hz, seed=5, far=((10, 36, 30), (46, 30, 24), (92, 42, 34), (124, 32, 26)))
    mist(s, lambda x: hz - 10 + 2 * math.sin(x * 0.06), h=12, k=1)
    s.set(shadow_on(s.img(), 67, 91, 40, 2.6, k=1))
    sl, tops = spore_slime_creature(f, t, key)
    s.over(sl)
    # the sneeze: one puff of spores leaving the three mushrooms, billowing up (a lobed cloud, paler toward its top)
    c = PC(); puff = c.blank()
    for (x, y, r) in ((52, 30, 9), (64, 20, 12), (78, 28, 9), (60, 8, 10), (74, 10, 9), (68, -2, 8), (46, 18, 7), (86, 16, 7)):
        puff |= c.ellipse(x, y, r, r * 0.85)
    for (tx, ty) in tops: puff |= c.limbm([(tx, ty), (67, 26)], [5, 8])
    puff &= ~mask_of(sl)
    pc1 = C(f['spore'][0], max(0, f['spore'][1] - 1)) if f['spore'][0] != 'foam' else C('foam', 0)
    pc2 = C(*f['spore']); gc = C(*grove(t, 'glow'))
    s.fill(puff, pc1); s.fill(puff & c.rect(0, -30, 134, 18) & shrink(puff, 2), pc2)
    s.fill(puff & ~shrink(puff, 1), PAL.darker(pc1, 1))
    img = motes(s.img(), [(40, 6), (96, 4), (34, 24), (98, 26), (50, -6), (84, -8)], [gc, pc2], 'big')
    img = air_spores(img, t, n=16, seed=11, avoid=lambda p: 20 < p[0] < 114 and -10 < p[1] < 92)
    calm = Scene(t); calm.set(img); calm_bottom(calm, 116, 2)
    return finish(calm.img(), kind, 83, avoid=lambda p: 20 < p[0] < 114 and -10 < p[1] < 92), (67, 64)


# =========================================================================== 75. Mycelid: reaching toward us
def mycelid_creature(f, t, key):
    """The fungus figure stooping and reaching one long root-hand toward us, 3/4 front: man-shaped but wrong, too thin and too long in
    the arm; two long legs and a narrow body of pale stringy fungus ribbed like rope; no neck; a broad flat bracket cap tilted forward
    like a hat with pale gills under it; two dim round eyes in its shadow; small brackets on one shoulder; arms to the knees, three
    root-fingers on each hand."""
    dl = t['dl']; amb = t['amb']; layers = []
    bd = (f['body'], 3, max(1, min(len(PAL.ramp(f['body'])) - 3, f.get('first', 1))))
    cp = (f['cap'], 3, max(1, min(len(PAL.ramp(f['cap'])) - 3, f.get('cap_first', 1))))
    fc = C(f['body'], max(1, bd[2]))
    # -- the far arm hanging to the knee (behind), the far leg
    c = PC(key=key); bm = c.mat(*bd)
    c.form(c.limbm([(38, 36), (32, 52), (30, 68)], [4.4, 3.6, 3.2]), bm, amb=amb, dl=dl - 0.18, sigma=1.0)
    for a in (-0.4, 0.0, 0.4):
        c.form(c.limbm([(30, 68), (30 + math.sin(a) * 5, 68 + math.cos(a) * 6)], [2.2, 1.4]), bm, amb=amb, dl=dl - 0.18, sigma=0.6)
    c.form(c.limbm([(40, 62), (36, 78), (34, 93)], [5.4, 4.4, 4.0]), bm, amb=amb, dl=dl - 0.16, sigma=1.0)
    c.form(c.ellipse(36, 94, 4.4, 1.8), bm, amb=amb, dl=dl - 0.16, sigma=0.8)
    layers.append(layer(c))
    # -- the body, stooped, ribbed like rope; the near leg
    c = PC(key=key); bm = c.mat(*bd)
    torso = c.limbm(c.curve([(44, 62), (42, 50), (44, 38), (48, 30)], 6), [8, 7, 7.5, 9])
    c.form(torso, bm, amb=amb, dl=dl, sigma=2.0)
    leg_n = c.limbm([(46, 62), (50, 78), (50, 93)], [6.0, 5.0, 4.4])
    rope(c, torso, 36, 64, 3)
    c.add(c.ellipse(52, 31, 9, 5) & torso, -0.45)                             # the face, deep in the cap's shadow
    c.form(c.limbm([(46, 62), (50, 78), (50, 93)], [6.0, 5.0, 4.4]), bm, amb=amb, dl=dl, sigma=1.0)
    c.form(c.ellipse(52, 94, 5.0, 2.0), bm, amb=amb, dl=dl, sigma=0.8)
    rope(c, leg_n, 64, 92, 4)
    layers.append(layer(c))
    # -- the cap: a broad flat bracket tilted forward like a hat, pale gills under it; brackets on the near shoulder
    c = PC(key=key); cm = c.mat(*cp); gm = c.mat(f['gill'], 2, None); fm_ = c.mat(*bd)
    capm = c.rell(52, 24, 24, 6.5, 10)
    c.form(capm, cm, amb=amb, dl=dl + 0.04, sigma=2.0)
    und = c.rell(54, 28.5, 21, 3.0, 10) & ~capm
    c.paint(und, gm, 0.45)
    for i in range(-6, 7):
        x0 = 54 + i * 3.2
        for px, py in line_pts(54 + i * 0.8, 27 + i * 0.14 + OY, x0, 30 + i * 0.6 + OY):
            if 0 <= px < W and und[py, px]: c.l[py, px] -= 0.3
    c.paint(c.ellipse(53, 33.5, 6.5, 3.6) & ~capm, fm_, 0.0)                 # the face under the cap: its own fungus, deep in the cap's shadow
    for (bx, by, r) in ((43, 38, 5), (42, 43, 4)):                            # the brackets on one shoulder (the far one, its back)
        c.form(c.ellipse(bx, by, r, r * 0.45) & c.rect(0, -30, 134, by + 1), cm, sigma=0.8, dl=dl)
    if f.get('crest'):
        cr = c.mat(f['crest'], 3, None)
        for dx in (-12, 0, 12): c.form(c.poly([(52 + dx - 2.4, 20 + dx * 0.18), (52 + dx, 11 + dx * 0.18), (52 + dx + 2.4, 20 + dx * 0.18)]), cr, sigma=0.8, dl=0.12)
    if f.get('horns'):
        hn = c.mat(f['horns'], 3, None)
        for dx in (-8, 8): c.form(c.poly([(52 + dx - 2.2, 20 + dx * 0.2), (52 + dx + 1, 10), (52 + dx + 2.4, 20 + dx * 0.2)]), hn, sigma=0.8, dl=0.1)
    layers.append(layer(c))
    # -- the near arm reaching forward and down toward us, the three root-fingers spread
    c = PC(key=key); bm = c.mat(*bd)
    arm = c.limbm([(48, 38), (64, 50), (82, 60)], [6.0, 5.0, 4.4])
    c.form(arm, bm, amb=amb, dl=dl + 0.06, sigma=1.2)
    rope(c, arm, 36, 64, 4, across=True)
    hand = (84, 62); fingers = []
    for a in (-0.55, 0.0, 0.55):
        ang = math.atan2(14, 16) + a; tip = (hand[0] + math.cos(ang) * 9, hand[1] + math.sin(ang) * 9)
        c.form(c.limbm([hand, ((hand[0] + tip[0]) / 2 + 1, (hand[1] + tip[1]) / 2 - 1), tip], [3.2, 2.4, 1.4]), bm, amb=amb, dl=dl + 0.06, sigma=0.7)
        fingers.append(tip)
    layers.append(layer(c))
    img = creature(layers, rim=dict(dx=0.9, dy=-0.3, col='magic_teal', up=2, width=1))
    d = PC(key=key); er, es = f['eye']
    ec = C(er, min(len(PAL.ramp(er)) - 1, es + 1)) if er != 'ink' else C('ink', 0)          # the eyes glow dimly: a step up from their own colour
    d.dots([(50, 33), (51, 33), (50, 34), (51, 34), (55, 33), (56, 33), (55, 34), (56, 34)], ec)
    return face_layer(img, d), fingers


def rope(c, mask, y0, y1, gap, across=False):
    """Stringy fungus ribbed like rope: thin grooves wound slanting round a limb (a step darker), `gap` pixels apart."""
    for k_ in range(-30, 40):
        x0 = 20 + k_ * gap
        pts = line_pts(x0, y0 + OY, x0 + (y1 - y0) * (0.45 if not across else -0.9), y1 + OY) if not across else line_pts(x0, y0 + OY, x0 - 14, y1 + OY)
        for px, py in pts:
            if 0 <= px < W and 0 <= py < H and mask[py, px]: c.l[py, px] -= 0.22


def spore_shrine(s, x, y, w, h, t, far=1):
    """The Spore Shrine's ruins, faded back in the fog: two broken stone pillars of different heights and a fallen block of the
    lintel between them, moss on their tops."""
    c = PC(key=t['key']); m = c.mat('stone', 2, 2 + far); mm = c.mat('moss_fungal', 2, 3)
    pw = max(3.0, w * 0.16)
    left = c.rect(x - w / 2, y - h, x - w / 2 + pw, y); right = c.rect(x + w / 2 - pw, y - h * 0.6, x + w / 2, y)
    left |= c.rect(x - w / 2 - 1, y - h - 2, x - w / 2 + pw + 1, y - h + 1)
    block = c.poly([(x - w / 2 + pw, y - h + 1), (x - w / 2 + pw + w * 0.3, y - h + 3), (x - w / 2 + pw + w * 0.28, y - h + 6), (x - w / 2 + pw, y - h + 4)])
    c.form(left | right | block, m, sigma=1.2)
    c.form((c.rect(0, y - h - 3, 134, y - h) & left) | (c.rect(0, y - h * 0.6 - 1, 134, y - h * 0.6 + 1.5) & right), mm, sigma=0.8)
    s.over(render(c, 3))


def mycelid(fi, f, base='fog'):
    kind = form_kind(f['name']); t = TT(base, kind)
    key = (0.8, -0.4, 0.45)                                                    # a cold backlight from the right
    s = Scene(t); hz = 66
    grove_backdrop(s, t, hz, seed=7, far=((6, 50, 26), (70, 58, 30), (116, 46, 28)), near=())
    spore_shrine(s, 98, hz + 2, 30, 30, t)
    mist(s, lambda x: hz - 14 + 2 * math.sin(x * 0.05), h=14, k=1)
    for x in (16, 124):
        giant_mushroom(s, x, hz + 12, 74, 34, t, cap=grove(t, 'cap')[0], cap_first=max(1, grove(t, 'cap')[1]), stem=grove(t, 'stem')[0], stem_first=max(1, grove(t, 'stem')[1]), far=1, seed=x)
    my, fingers = mycelid_creature(f, t, key)
    # the white threads spreading from its fingertips across the ground toward the lower right
    tc = C('salt', 3) if f['name'] != 'Dusk' else C('petal_blue', 3); tc2 = C('salt', 2)
    for j, (fx, fy) in enumerate(fingers):
        pts = [(fx, fy)]
        for k_ in range(6):
            lx, ly = pts[-1]; pts.append((lx + 6 + j * 1.5, ly + 3.4 + (k_ % 2) * 1.2 - j * 0.4))
        for i in range(len(pts) - 1):
            for px, py in line_pts(pts[i][0], pts[i][1] + OY, pts[i + 1][0], pts[i + 1][1] + OY):
                if 0 <= px < W and 0 <= py < H: s.a[py, px, :3] = tc if i < 3 else tc2
            if i in (2, 4):
                bx, by = pts[i + 1]
                for px, py in line_pts(bx, by + OY, bx + 4, by + 5 + OY):
                    if 0 <= px < W and 0 <= py < H: s.a[py, px, :3] = tc2
    s.set(shadow_on(s.img(), 44, 94, 14, 2.0, k=1))
    s.over(my)
    mist(s, lambda x: 96 + 2 * math.sin(x * 0.07), h=8, k=1)
    img = air_spores(s.img(), t, n=14, seed=13, avoid=lambda p: 20 < p[0] < 96 and 10 < p[1] < 96)
    calm = Scene(t); calm.set(img); calm_bottom(calm, 118, 2)
    return finish(calm.img(), kind, 89, avoid=lambda p: 20 < p[0] < 96 and 10 < p[1] < 96), (53, 32)


# =========================================================================== 76. Puff Moth: shaking out its glowing dust
def moth_creature(f, t, key, cx=66.0, cy=40.0):
    """The moth above us, facing down toward the lens: a very round fluffy cream body, a little face low on its front (two dark eyes),
    two short feathery antennae from the head, four rounded wings rooted on top of the thorax (two big forewings up and out, two hind
    wings below them), each with a pale green band; six thin legs tucked under the body."""
    dl = t['dl']; amb = t['amb'] + 0.1; layers = []
    bdy = (f['body'], 3, max(1, min(len(PAL.ramp(f['body'])) - 3, f.get('first', 1))))
    wg = (f['wing'], 3, max(1, min(len(PAL.ramp(f['wing'])) - 3, f.get('wing_first', 1))))
    bn = (f['band'], 2, max(1, min(len(PAL.ramp(f['band'])) - 2, f.get('band_first', 1))))
    # -- the four wings (hind first), each a rounded fan rooted on the thorax with its pale band: the forewings up and out, the smaller
    #    hind wings out and down below them
    c = PC(key=key); wm = c.mat(*wg); bm_ = c.mat(*bn)
    for (ang, L, wdt, dk) in ((38, 26, 17, -0.12), (-24, 38, 23, 0.0)):        # degrees below (+) or above (-) the level, length, width
        for s_ in (-1, 1):
            a = math.radians(ang); root = (cx + s_ * 4, cy - 3)
            tip = (root[0] + s_ * math.cos(a) * L, root[1] + math.sin(a) * L)
            mid = ((root[0] + tip[0]) / 2, (root[1] + tip[1]) / 2); deg = math.degrees(math.atan2(tip[1] - root[1], tip[0] - root[0]))
            wing = c.rell(mid[0], mid[1], L * 0.56, wdt * 0.5, deg)
            c.form(wing, wm, amb=amb, dl=dl + dk, sigma=3.0)
            bx_, by_ = mid[0] + (tip[0] - root[0]) * 0.16, mid[1] + (tip[1] - root[1]) * 0.16
            c.paint(wing & c.rell(bx_, by_, 2.4, wdt * 0.46, deg), bm_, 0.55 + dk)
            c.add(wing & ~c.rell(mid[0], mid[1], L * 0.56 - 1.5, wdt * 0.5 - 1.5, deg), 0.18)     # the thin edge where the light passes
    layers.append(layer(c))
    # -- the body: a fluffy ball (a few lobes of down round its edge), the legs tucked under
    c = PC(key=key); bm = c.mat(*bdy)
    ball = c.ellipse(cx, cy, 14, 13)
    for i in range(12):
        a = i / 12.0 * math.tau; ball |= c.ellipse(cx + math.cos(a) * 12.5, cy + math.sin(a) * 11.5, 3.0, 3.0)
    c.form(ball, bm, amb=amb, dl=dl + 0.06, sigma=4.0)
    for i in range(12):                                                       # the down: soft lobes, their lower edge a step darker
        a = i / 12.0 * math.tau; c.add(c.ellipse(cx + math.cos(a) * 12.5, cy + math.sin(a) * 11.5 + 1.8, 2.6, 1.2) & ball, -0.12)
    if f.get('crest'):
        cr = c.mat(f['crest'], 3, None)
        for dx in (-7, 0, 7): c.form(c.poly([(cx + dx - 2.4, cy - 11), (cx + dx, cy - 19), (cx + dx + 2.4, cy - 11)]), cr, sigma=0.8, dl=0.15)
    layers.append(layer(c))
    img = creature(layers, rim=dict(dx=0.0, dy=1.0, col=f['band'], up=1, width=1))            # lit from below by its dust
    d = PC(key=key)
    ec = C(*f['eye'])
    eye(d, int(cx - 6), int(cy + 3), ec, 4, 4, glint=C('foam', 1) if f['eye'][0] == 'ink' else None); eye(d, int(cx + 3), int(cy + 3), ec, 4, 4, glint=C('foam', 1) if f['eye'][0] == 'ink' else None)
    ac = C(f.get('band', 'magic_teal'), 1); ac = C('cloth_teal', 3) if f['name'] == 'common' else PAL.darker(C(*bn[:1], bn[2] + 1), 1)
    for s_ in (-1, 1):                                                        # the feathery antennae: a stem with little side barbs
        base_ = (cx + s_ * 4, cy - 10); tip = (cx + s_ * 14, cy - 22)
        d.line([base_, tip], ac)
        for k_ in range(1, 5):
            px = base_[0] + (tip[0] - base_[0]) * k_ / 5.0; py = base_[1] + (tip[1] - base_[1]) * k_ / 5.0
            d.line([(px, py), (px + s_ * 2, py + 1)], ac); d.line([(px, py), (px - s_ * 1, py - 2)], ac)
    lc = C(f['legs'], max(1, f.get('leg_step', 1)) + 1)
    for s_ in (-1, 1):
        for j in range(3):
            x0 = cx + s_ * (2 + j * 3); d.line([(x0, cy + 11), (x0 + s_ * 2, cy + 15), (x0 + s_ * 1, cy + 17)], lc)
    return face_layer(img, d)


def puff_moth(fi, f, base='night'):
    kind = form_kind(f['name']); t = TT(base, kind)
    key = (0.0, 0.9, 0.5)                                                      # its own glowing dust lights it from below
    s = Scene(t)
    sky(s, 110, wave=2.0)
    if t['name'] in ('night', 'dusk', 'twilight'):
        for i, (x, y) in enumerate(scatter_pts(30, -20, 104, 40, 14, 9, 3)): put(s, x, y, C('salt', 3) if i % 2 else C('magic_teal', 4))
    # the undersides of two giant caps, left and right, gills radiating from their stems, glowing spots on their rims
    cr, cf = grove(t, 'cap'); sr, sf = grove(t, 'stem'); gc = C(*grove(t, 'glow'))
    for (x, y, rx, ry, sg) in ((-6, 4, 54, 40, 1), (140, 14, 52, 36, -1)):
        c = PC(key=(0.0, 0.9, 0.5)); gm = c.mat(sr, 3, max(1, sf)); cm = c.mat(cr, 3, max(1, cf))
        under = c.ellipse(x, y, rx, ry)
        c.paint(under, gm, 0.5)
        for i in range(28):                                                   # gills: lines from the stem out to the rim
            a = i / 28.0 * math.tau
            for px, py in line_pts(x, y + OY, x + math.cos(a) * rx, y + math.sin(a) * ry + OY):
                if 0 <= px < W and 0 <= py < H and under[py, px]: c.l[py, px] -= 0.22
        rim = c.ellipse(x, y, rx, ry) & ~c.ellipse(x, y, rx - 4, ry - 3)
        c.paint(rim, cm, 0.4)
        c.form(c.ellipse(x, y, 8, 6), gm, sigma=1.4, dl=0.05)                 # the stem's foot rising out of view
        s.over(single(c, 4))
        for i in range(10):
            a = i / 10.0 * math.tau
            px, py = x + math.cos(a) * (rx - 2), y + math.sin(a) * (ry - 1.5)
            put(s, px, py, gc); put(s, px + 1, py, gc)
    s.band(92, 210, C(*grove(t, 'ground2')))
    mo = moth_creature(f, t, key)
    # the glowing dust it shakes out: a cloud under and round it, pale yellow-green, with a few static sparks
    dc1 = C('magic_green', 4) if f['name'] != 'Ember' else C('fire', 4); dc2 = C('petal_yellow', 3); dc3 = C('magic_green', 3) if f['name'] != 'Ember' else C('fire', 3)
    c = PC(); cloud = c.blank()
    for (x, y, r) in ((50, 66, 12), (66, 72, 15), (84, 66, 12), (58, 84, 10), (78, 84, 11), (66, 58, 10)):
        cloud |= c.ellipse(x, y, r, r * 0.8)
    s.set(steps(s.img(), cloud, 1))
    s.over(mo)
    pts = scatter_pts(30, 50, 104, 96, 64, 3, 17)
    img = motes(s.img(), pts[::2], [dc1, dc2], 'dot'); img = motes(img, pts[1::4], [dc3], 'big')
    a = np.array(img)
    for (x, y) in ((44, 66), (88, 70), (60, 86), (76, 58)):                    # static: tiny zigzags
        for j, (dx, dy) in enumerate(((0, 0), (1, 1), (0, 2), (1, 3))):
            if 0 <= x + dx < W and 0 <= y + dy + OY < H: a[y + dy + OY, x + dx, :3] = C('salt', 4) if j % 2 else dc2
    img = Image.fromarray(a, 'RGBA')
    calm = Scene(t); calm.set(img); calm_bottom(calm, 112, 2)
    return finish(calm.img(), kind, 97, avoid=lambda p: 26 < p[0] < 108 and 10 < p[1] < 96), (66, 44)


PICS = {'glow_capling': (glow_capling, SHROOM.CAPLING_FORMS), 'spore_slime': (spore_slime, SLIMES.SPORE_FORMS), 'mycelid': (mycelid, SHROOM.MYCELID_FORMS),
        'puff_moth': (puff_moth, BEASTS.MOTH_FORMS)}


# =========================================================================== 77. Veil Toad: resting under a great cap
def cap_underside(s, t, cx, cy, rx, ry, stem_x=None, seed=1):
    """The underside of a giant mushroom cap filling the top of the picture: pale gills radiating from where the stem rises, the cap's
    dark rim round its edge, glowing spots along the rim; the stem coming down out of it if stem_x is given."""
    cr, cf = grove(t, 'cap'); sr, sf = grove(t, 'stem'); gc = C(*grove(t, 'glow'))
    c = PC(key=(0.0, 0.9, 0.5), seed=seed); gm = c.mat(sr, 3, max(1, sf)); cm = c.mat(cr, 3, max(1, cf))
    under = c.ellipse(cx, cy, rx, ry)
    c.paint(under, gm, 0.45)
    hub = (stem_x if stem_x is not None else cx, cy)
    for i in range(40):
        a = i / 40.0 * math.tau
        for px, py in line_pts(hub[0], hub[1] + OY, cx + math.cos(a) * rx, cy + math.sin(a) * ry + OY):
            if 0 <= px < W and 0 <= py < H and under[py, px]: c.l[py, px] -= 0.2
    c.paint(under & ~c.ellipse(cx, cy, rx - 4, ry - 3), cm, 0.35)
    s.over(single(c, 4))
    for i in range(16):
        a = math.pi * (0.05 + 0.9 * i / 15.0)
        px, py = cx + math.cos(a) * (rx - 1.5), cy + math.sin(a) * (ry - 1.2)
        put(s, px, py, gc); put(s, px + 1, py, gc)


def rot_toad(fi, f, base='twilight'):
    kind = form_kind(f['name']); t = TT(base, kind)
    s = Scene(t); hz = 66
    grove_backdrop(s, t, hz, seed=9, far=((20, 30, 26), (64, 34, 30), (110, 28, 24)))
    # the giant mushroom it rests under: its stem on the right, its cap's gills overhead
    sr, sf = grove(t, 'stem')
    c = PC(key=(-0.5, -0.7, 0.5)); m = c.mat(sr, 3, max(1, sf))
    stem = c.poly([(104, 100), (108, 20), (128, 20), (134, 100)])
    c.cylinder(stem, m, 106, 130, amb=0.3); s.over(single(c, 4))
    cap_underside(s, t, 70, -8, 96, 30, stem_x=118)
    # glowing flowers round it in the moss
    gc = C(*grove(t, 'glow'))
    for (x, y) in ((10, 88), (16, 94), (96, 92), (90, 98), (122, 96)): flowers(s, [(x, y)], gc, C('salt', 3), size=3)
    key = (0.55, -0.7, 0.46)                                                   # drawn facing right lit from the right, then turned to face left
    toad, foc = toad_creature(f, t, ox=6, oy=6, sac=0.25, lids=0.55, veil=True, key=key, dl0=-0.02)
    toad = toad.transpose(Image.FLIP_LEFT_RIGHT)
    fx, fy = foc; foc = (W - 1 - fx, fy)
    s.set(shadow_on(s.img(), 68, 90, 46, 2.6, k=1))
    s.over(toad)
    # the warts' glow: a soft teal pool on the moss round the veil's hem
    img = s.img()
    a = np.array(img); op = mask_of(toad)
    wc = C(f['warts'], -2) if f['warts'] != 'salt' else C('salt', 3)
    calm = Scene(t); calm.set(Image.fromarray(a, 'RGBA'))
    glow_pool(calm, 68, 92, 54, 6, None, k=1)
    calm.over(toad)
    img = air_spores(calm.img(), t, n=16, seed=15, avoid=lambda p: 10 < p[0] < 124 and 20 < p[1] < 96)
    calm.set(img); calm_bottom(calm, 116, 2)
    return finish(calm.img(), kind, 101, avoid=lambda p: 10 < p[0] < 124 and 20 < p[1] < 96), foc


# =========================================================================== 78. Gill Spider: dropping on its line
def spider_creature(f, t, key, cx=66.0):
    """The spider dropping head first on its silk toward us, seen from below: the large domed teal abdomen above (shaped like a mushroom
    cap, pale gill lines round its lower half), the silk running up from its tip; below it the small front part carrying the head and
    ALL eight legs, spread wide, each rising to a high knee and reaching out; two large front eyes with two small ones outside; two fangs
    pointing down."""
    dl = t['dl']; amb = t['amb'] + 0.05; layers = []
    bd = (f['body'], 3, max(1, min(len(PAL.ramp(f['body'])) - 3, f.get('first', 1))))
    ab = (f['abdomen'], 4, max(1, min(len(PAL.ramp(f['abdomen'])) - 4, f.get('ab_first', 1))))
    lc = C(f['legs'], max(1, f.get('leg_step', 0)) + 1); lc2 = C(f['legs'], max(1, f.get('leg_step', 0)))
    # -- the legs: eight from the front part, four a side, splayed out like a hand; each a femur up to a knee and a shin out and down
    c = PC(key=key); lm = c.mat(f['legs'], 3, max(1, f.get('leg_step', 0) + 1))
    hub = (cx, 52)
    for s_ in (-1, 1):
        for i in range(4):
            ang = math.radians(-60 + i * 34)                                  # from up-out (the front pair) to down-out (the back pair)
            knee = (hub[0] + s_ * (16 + i * 2) * math.cos(ang) * 1.3, hub[1] + (16 + i * 2) * math.sin(ang) - 8)
            foot = (knee[0] + s_ * (14 - i), knee[1] + 14 + i * 2)
            c.form(c.limbm([(hub[0] + s_ * 3, hub[1] - 1 + i), knee], [3.4, 2.6]), lm, amb=amb, dl=dl - 0.04 * i, sigma=0.8)
            c.form(c.limbm([knee, foot], [2.6, 1.2]), lm, amb=amb, dl=dl - 0.04 * i - 0.04, sigma=0.7)
    layers.append(layer(c))
    # -- the abdomen above, domed like a mushroom cap, its gills round the lower half
    c = PC(key=key); am = c.mat(*ab); gm = c.mat(f['gill'], 2, f.get('gill_first'))
    abd = c.ellipse(cx, 26, 20, 17)
    c.form(abd, am, amb=amb, dl=dl, sigma=5.0)
    for i in range(-4, 5):                                                    # gill lines: a few clean lines fanning round the lower half
        x0 = cx + i * 4.0
        for px, py in line_pts(cx + i * 1.6, 31 + OY, x0 + i * 0.8, 42 + OY):
            if abd[py, px] and abd[min(H - 1, py + 1), px]: c.paint(c.path([(px, py - OY)]), gm, 0.6)
    if f.get('crystals'):
        cr = c.mat(f['crystals'], 3, None)
        for dx in (-9, 0, 9): c.form(c.poly([(cx + dx - 3, 13 + abs(dx) * 0.3), (cx + dx, 3 + abs(dx) * 0.3), (cx + dx + 3, 13 + abs(dx) * 0.3)]), cr, sigma=0.8, dl=0.15)
    layers.append(layer(c))
    # -- the front part, the head toward us, the fangs
    c = PC(key=key); bm = c.mat(*bd); fm_ = c.mat(f.get('fang', 'bark_pale'), 2, 2)
    head = c.ellipse(cx, 52, 11, 10)
    c.form(head, bm, amb=amb, dl=dl + 0.04, sigma=3.0)
    for s_ in (-1, 1):
        c.form(c.poly([(cx + s_ * 4 - 1.8, 59), (cx + s_ * 4 + 1.8, 59), (cx + s_ * 3.2, 67)]), fm_, sigma=0.8, dl=0.1)
    if f.get('horns'):
        hn = c.mat(f['horns'], 3, None)
        for s_ in (-1, 1): c.form(c.poly([(cx + s_ * 6 - 2, 45), (cx + s_ * 9, 37), (cx + s_ * 7 + 2, 46)]), hn, sigma=0.8, dl=0.1)
    layers.append(layer(c))
    img = creature(layers, rim=dict(dx=0.0, dy=-1.0, col='magic_teal', up=2, width=1))
    d = PC(key=key); ec = C(*f['eye'])
    for s_ in (-1, 1):
        eye(d, int(cx + s_ * 3.5) - 2, 49, ec, 4, 4, glint=C('foam', 1))
        d.dots([(int(cx + s_ * 8.5), 47), (int(cx + s_ * 8.5), 48)], ec)
    # the silk line from the abdomen's tip up out of the picture
    sc_ = C('salt', 3)
    for yy in range(-22, 10): d.dot(cx, yy, sc_)
    return face_layer(img, d)


def stalker_spider(fi, f, base='night'):
    kind = form_kind(f['name']); t = TT(base, kind)
    key = (-0.3, 0.6, 0.7)                                                     # a dim glow from its own gills and the spores below
    s = Scene(t)
    sky(s, 120)
    cap_underside(s, t, 66, -10, 90, 28, stem_x=66)
    for (x, y, rx, ry) in ((-10, 40, 40, 16), (144, 30, 42, 18)):
        cap_underside(s, t, x, y, rx, ry, seed=int(abs(x)))
    s.band(96, 210, C(*grove(t, 'ground2')))
    sp = spider_creature(f, t, key)
    s.over(sp)
    img = air_spores(s.img(), t, n=20, seed=19, avoid=lambda p: 20 < p[0] < 112 and 0 < p[1] < 90)
    calm = Scene(t); calm.set(img); calm_bottom(calm, 112, 2)
    return finish(calm.img(), kind, 103, avoid=lambda p: 20 < p[0] < 112 and 0 < p[1] < 90), (66, 51)


# =========================================================================== 79. Shelf Tortoise: plodding toward us along a glowing path
def tortoise_creature(f, t, key):
    """The tortoise coming toward us, 3/4 front, its head stretched out to the lower left: a high domed shell flat underneath with a
    rim, brown and furrowed like bark (furrows running front to back), a cap of green moss on top, three tiers of red bracket fungus
    (half-round plates with a pale rim) on its near flank; four thick straight legs with blunt claws; a blunt head on a wrinkled neck,
    kind eyes; a short pointed tail behind."""
    dl = t['dl']; amb = t['amb']; layers = []
    sk = (f['skin'], 3, max(1, min(len(PAL.ramp(f['skin'])) - 3, f.get('skin_first', 1))))
    shr = (f['shell'], 4, max(1, min(len(PAL.ramp(f['shell'])) - 4, f.get('shell_first', 1))))
    # -- the far legs (its left side, behind)
    c = PC(key=key); skm = c.mat(*sk)
    c.form(c.rect(40, 66, 50, 82) | c.ellipse(45, 82, 5.6, 2.4), skm, amb=amb, dl=dl - 0.16, sigma=1.4)
    c.form(c.rect(96, 62, 105, 78) | c.ellipse(100, 78, 5.0, 2.2), skm, amb=amb, dl=dl - 0.2, sigma=1.4)
    layers.append(layer(c))
    # -- the shell: a high dome, its rim and flat underside, bark furrows from front to back, the moss on top
    c = PC(key=key); sm = c.mat(*shr); rm = c.mat(f['rim'], 3, max(1, f.get('rim_first', 1))); mm = c.mat(f['moss'], 3, max(1, f.get('moss_first', 1)))
    shell = c.ellipse(76, 58, 36, 28) & c.rect(0, -30, 134, 66)
    L = c.shade(shell, amb=amb, sigma=8.0); c.paint(shell, sm, L, dl)
    rim = c.ellipse(76, 66, 38, 6) & ~c.rect(0, 67.5, 134, 120)
    c.form(rim, rm, amb=amb, dl=dl - 0.02, sigma=1.6)
    for i in range(-3, 4):                                                    # furrows: curves from the front (left) back over the dome
        pts = [(44 + abs(i) * 2, 58 + i * 2.6), (62, 44 + i * 3.4), (86, 38 + i * 3.6), (106, 48 + i * 3.0)]
        for px, py in curve_pts([(x, y + OY) for x, y in pts]):
            if 0 <= px < W and 0 <= py < H and shell[py, px] and not rim[py, px]: c.l[py, px] -= 0.24
    c.form(c.ellipse(78, 34, 22, 7) & shell, mm, amb=amb, dl=dl + 0.04, sigma=2.0)
    layers.append(layer(c))
    # -- the brackets: three tiers of half-round plates on the near flank, each with a pale rim (its underside), small glow-caps on them
    c = PC(key=key); bk = c.mat(f['bracket'], 3, max(1, f.get('bracket_first', 1))); br = c.mat(f['bracket_rim'], 2, None)
    glows = []
    for tier, (y, xs) in enumerate(((48, (98, 108)), (56, (92, 104, 114)), (63, (86, 100, 112)))):
        for x in xs:
            r = 6.5 - tier * 0.4
            plate = c.ellipse(x, y, r, r * 0.5) & c.rect(0, -30, 134, y + 0.5)
            c.form(plate, bk, amb=amb, dl=dl + 0.04, sigma=1.4)
            c.paint(c.ellipse(x, y + 0.6, r, 1.4) & ~plate & c.rect(0, y, 134, y + 2), br, 0.55)
            if (x + tier) % 3 == 0: glows.append((x - 1, y - r * 0.5))
    layers.append(layer(c))
    # -- the near legs (its right side), thick and straight, blunt claws
    c = PC(key=key); skm = c.mat(*sk)
    for (x, y0, y1) in ((60, 66, 86), (104, 64, 82)):
        c.form(c.rect(x - 6, y0, x + 6, y1) | c.ellipse(x, y1, 7, 2.8), skm, amb=amb, dl=dl, sigma=2.0)
        for i in range(4): c.add(c.rect(x - 6, y0 + 3 + i * 4, x + 6, y0 + 4 + i * 4) & c.rect(x - 6, y0, x + 6, y1), -0.14)
    layers.append(layer(c))
    # -- the neck stretched out and the blunt head, turned to us
    c = PC(key=key); skm = c.mat(*sk); bkm = c.mat(f['beak'], 3, max(1, f.get('beak_first', 1)))
    neck = c.limbm([(50, 62), (40, 66), (32, 68)], [13, 11, 10])
    c.form(neck, skm, amb=amb, dl=dl, sigma=2.0)
    for xx in range(36, 52, 4):
        for px, py in line_pts(xx, 58 + OY, xx - 2, 74 + OY):
            if neck[py, px]: c.l[py, px] -= 0.16
    head = c.ellipse(26, 68, 10, 8.5)
    c.form(head, skm, amb=amb, dl=dl + 0.06, sigma=2.6)
    c.form(c.ellipse(20, 72, 6, 4) & head, bkm, amb=amb, dl=dl + 0.02, sigma=1.2)
    if f.get('spikes'):
        sp = c.mat(f['spikes'], 3, None)
        for (x, y) in ((64, 34), (78, 30), (92, 33)): c.form(c.poly([(x - 3, y + 3), (x, y - 6), (x + 3, y + 3)]), sp, sigma=0.8, dl=0.15)
    if f.get('horns'):
        hn = c.mat(f['horns'], 3, None)
        c.form(c.poly([(24, 61), (22, 52), (28, 61)]) | c.poly([(30, 61), (32, 53), (34, 62)]), hn, sigma=0.8, dl=0.1)
    layers.append(layer(c))
    img = creature(layers, rim=dict(dx=0.9, dy=-0.4, col='magic_teal' if t['name'] in ('twilight', 'night') else None, up=1, width=1))
    d = PC(key=key); ec = C(*f['eye'])
    eye(d, 21, 64, ec, 3, 3, glint=C('foam', 1)); eye(d, 29, 64, ec, 3, 3, glint=C('foam', 1))
    lid = PAL.darker(C(*sk[:1], sk[2]), 1)
    d.dots([(21, 63), (22, 63), (23, 63), (29, 63), (30, 63), (31, 63)], lid)                     # the kind, heavy lids
    d.dots([(16, 73), (17, 74), (18, 74), (19, 74), (20, 73)], C('ink', 1))
    cl = C(*f.get('claw', ('bark_pale', 3)))
    for x in (55, 59, 63, 67): d.dots([(x, 88), (x, 89)], cl)
    gc = C(*grove(t, 'glow'))
    for (x, y) in glows:                                                       # the glow-caps on the shelves
        d.dots([(x, y - 1), (x + 1, y - 1), (x - 1, y), (x, y), (x + 1, y), (x + 2, y)], C('light_warm', 2))
        d.dots([(x, y + 1), (x + 1, y + 1)], C('bark_pale', 3))
    return face_layer(img, d), (25, 64)


def grandfather_cap(s, x, y, h, w, t):
    """The Grandfather Cap far behind: a giant mushroom with a little home in its stalk (a round door and a lit window)."""
    giant_mushroom(s, x, y, h, w, t, cap=grove(t, 'cap_far')[0], cap_first=max(1, grove(t, 'cap_far')[1] + 1), stem=grove(t, 'stem')[0], stem_first=max(1, grove(t, 'stem')[1] - 1), far=2, seed=7, gills=False)
    c = PC(); s.fill(c.ellipse(x, y - 3, 2.6, 3.6) & c.rect(0, -30, 134, y), C('wood_dark', 1))
    s.fill(c.rect(x + 2, y - h * 0.5, x + 4, y - h * 0.5 + 2), C('light_warm', 2))


def shelf_tortoise(fi, f, base='twilight'):
    kind = form_kind(f['name']); t = TT(base, kind)
    key = (-0.4, -0.75, 0.5)
    s = Scene(t); hz = 52
    grove_backdrop(s, t, hz, seed=11, far=((10, 26, 22), (36, 30, 24), (100, 28, 26), (124, 24, 20)), near=((6, 46, 26), (128, 50, 28)))
    grandfather_cap(s, 70, hz + 2, 40, 40, t)
    # the glowing path, winding back between the trees
    pc_ = C(*lift(t, ('moss_fungal', 5))); pc2 = C(*lift(t, ('moss_fungal', 4)))
    band_wave(s, lambda x: hz + 8 + 0.0 * x, lambda x: hz + 8, pc_)
    c = PC(); path = c.poly([(64, hz + 8), (76, hz + 8), (110, 104), (20, 104)])
    s.fill(path, pc2); s.fill(path & c.poly([(68, hz + 8), (72, hz + 8), (90, 104), (44, 104)]), pc_)
    gc = C(*grove(t, 'glow'))
    for (x, y) in ((30, 92), (102, 94), (40, 76), (92, 78), (52, 66), (82, 66)): flowers(s, [(x, y)], gc, C('salt', 3), size=3)
    s.set(shadow_on(s.img(), 70, 86, 46, 3.0, k=1))
    tt, foc = tortoise_creature(f, t, key)
    s.over(tt)
    img = air_spores(s.img(), t, n=16, seed=21, avoid=lambda p: 10 < p[0] < 120 and 20 < p[1] < 92)
    calm = Scene(t); calm.set(img); calm_bottom(calm, 116, 2)
    return finish(calm.img(), kind, 107, avoid=lambda p: 10 < p[0] < 120 and 20 < p[1] < 92), foc


# =========================================================================== 80. Elder Morel: raising its arms as the ring sprouts
def morel_creature(f, t, key, cx=67.0):
    """The morel towering over us from a worm's-eye camera: a thick pale stem, wrinkled lengthwise, splitting at its foot into FOUR
    stubby root-feet; its face on the stem (two glowing round eyes, a dark hollow mouth); two long thin root arms raised high, each
    ending in three rootlets; a tall violet cone of a cap half its height, honeycombed, some pits glowing teal."""
    dl = t['dl']; amb = t['amb']; layers = []
    st = (f['stem'], 3, max(1, min(len(PAL.ramp(f['stem'])) - 3, f.get('stem_first', 2))))
    cp = (f['cap'], 3, max(1, min(len(PAL.ramp(f['cap'])) - 3, f.get('cap_first', 1))))
    # -- the four root-feet and the stem
    c = PC(key=key); sm = c.mat(*st)
    for (x0, x1) in ((-12, -22), (-4, -8), (4, 8), (12, 22)):
        c.form(c.limbm([(cx + x0, 86), (cx + x1, 96)], [9, 7]), sm, amb=amb, dl=dl - (0.12 if abs(x0) < 8 else 0.0), sigma=1.6)
    stem = c.poly([(cx - 17, 90), (cx - 14, 40), (cx + 14, 40), (cx + 17, 90)])
    c.cylinder(stem, sm, cx - 17, cx + 17, amb=amb + 0.05)
    for i in range(-3, 4):
        x = cx + i * 4.4 + 0.5
        c.add(c.rect(x, 46 + abs(i) * 2, x + 1, 84 - abs(i) * 2) & stem, -0.16)
    layers.append(layer(c))
    # -- the arms raised high, from the stem's shoulders, three rootlets at each end
    c = PC(key=key); sm = c.mat(*st)
    ends = []
    for s_ in (-1, 1):
        sh_ = (cx + s_ * 13, 52); el = (cx + s_ * 30, 40); hand = (cx + s_ * 38, 20)
        c.form(c.limbm([sh_, el, hand], [5.4, 4.4, 3.6]), sm, amb=amb, dl=dl + 0.02, sigma=1.2)
        for a in (-0.6, 0.0, 0.6):
            ang = math.atan2(hand[1] - el[1], hand[0] - el[0]) + a
            tip = (hand[0] + math.cos(ang) * 8, hand[1] + math.sin(ang) * 8)
            c.form(c.limbm([hand, tip], [2.6, 1.2]), sm, amb=amb, dl=dl + 0.02, sigma=0.6); ends.append(tip)
    layers.append(layer(c))
    # -- the cap: a tall cone half its height, honeycombed, glowing pits
    c = PC(key=key); cm = c.mat(*cp); pm = c.mat(f['pit'], 2, max(1, f.get('pit_first', 1))); gw = c.mat(f['glow'], 2, max(1, len(PAL.ramp(f['glow'])) - 3))
    capm = c.poly([(cx - 22, 44), (cx - 20, 26), (cx - 12, 6), (cx - 2, -6), (cx + 2, -6), (cx + 12, 6), (cx + 20, 26), (cx + 22, 44)]) | c.ellipse(cx, 43, 22, 3.6)
    L = c.shade(capm, amb=amb, sigma=6.0); c.paint(capm, cm, L, dl)
    n = 0
    for r in range(8):
        y = -2 + r * 5.6; half = 22 * min(1.0, (y + 6) / 36.0) + 1
        m_ = max(1, int(half / 4.6))
        for q in range(m_ * 2):
            x = cx - half + (q + 0.5 + (0.5 if r % 2 else 0.0)) * (2 * half) / (m_ * 2 + (0.5 if r % 2 else 0.0))
            pit = c.ellipse(x, y, 1.8, 1.6) & capm
            n += 1
            if (n * 7) % 9 == 0: c.paint(pit, gw, 0.8)
            else: c.paint(pit, pm, 0.3)
    if f.get('crest'):
        cr = c.mat(f['crest'], 3, None)
        for s_ in (-1, 1): c.form(c.poly([(cx + s_ * 18, 30), (cx + s_ * 26, 22), (cx + s_ * 20, 34)]) | c.poly([(cx + s_ * 14, 14), (cx + s_ * 21, 6), (cx + s_ * 16, 18)]), cr, sigma=0.8, dl=0.15)
    if f.get('horns'):
        hn = c.mat(f['horns'], 3, None)
        for s_ in (-1, 1): c.form(c.poly([(cx + s_ * 16, 36), (cx + s_ * 25, 30), (cx + s_ * 19, 40)]), hn, sigma=0.8, dl=0.1)
    layers.append(layer(c))
    img = creature(layers, rim=dict(dx=0.0, dy=-1.0, col=f['glow'], up=1, width=1))
    d = PC(key=key)
    ec = C(*f['eye']); hol = C('ink', 1)
    for s_ in (-1, 1):
        ex = int(cx + s_ * 6) - 2
        for yy in range(4):
            for xx in range(5):
                if (xx in (0, 4)) and (yy in (0, 3)): continue
                d.dot(ex + xx, 58 + yy, hol)
        d.dots([(ex + 1, 59), (ex + 2, 59), (ex + 3, 59), (ex + 1, 60), (ex + 2, 60), (ex + 3, 60)], ec)
    for yy in range(5):
        for xx in range(-3, 4):
            if abs(xx) + yy * 0.6 <= 3.6: d.dot(cx + xx, 68 + yy, hol)
    return face_layer(img, d), ends


def elder_morel(fi, f, base='twilight'):
    kind = form_kind(f['name']); t = TT(base, kind)
    key = (0.0, 0.7, 0.7)                                                       # lit from below by the sprouting ring
    s = Scene(t); hz = 72
    grove_backdrop(s, t, hz, seed=13, far=((8, 50, 26), (34, 60, 24), (102, 56, 28), (128, 46, 22)), near=((4, 80, 28), (130, 86, 30)))
    gc = C(*grove(t, 'glow'))
    mo, ends = morel_creature(f, t, key)
    glow_pool(s, 67, 94, 50, 8, None, k=2)
    s.over(mo)
    # the ring of new glowing mushrooms sprouting round its feet
    c = PC(key=(0.0, -0.8, 0.5)); sm = c.mat('bark_pale', 2, 3); cm = c.mat(f['glow'], 3, max(1, len(PAL.ramp(f['glow'])) - 4))
    for i in range(9):
        a = math.pi * (0.05 + 0.9 * i / 8.0); x = 67 + math.cos(a) * 48; y = 96 + math.sin(a) * 6 - 2
        h = 5 + (i * 5) % 4
        c.form(c.rect(x - 0.8, y - h, x + 1.2, y), sm, sigma=0.6)
        c.form(c.ellipse(x + 0.2, y - h, 3.4, 2.4) & c.rect(0, -30, 134, y - h + 0.6), cm, sigma=0.8, dl=0.2)
    s.over(single(c, 1))
    img = s.img()
    sn = [(x, y) for (x, y) in scatter_pts(0, -22, 134, 100, 34, 8, 23)]                 # spores falling like snow
    img = motes(img, sn[::2], [C('salt', 3)], 'dot'); img = motes(img, sn[1::2], [gc], 'dot')
    calm = Scene(t); calm.set(img); calm_bottom(calm, 116, 2)
    return finish(calm.img(), kind, 109, avoid=lambda p: 20 < p[0] < 114 and -10 < p[1] < 100), (67, 60)


PICS.update({'rot_toad': (rot_toad, FROGS.VEIL_FORMS), 'stalker_spider': (stalker_spider, BEASTS.SPIDER_FORMS),
             'shelf_tortoise': (shelf_tortoise, REPT.TORTOISE_FORMS), 'elder_morel': (elder_morel, SHROOM.MOREL_FORMS)})

if __name__ == '__main__':
    import sys
    for sid in (sys.argv[1:] or PICS):
        fn, forms = PICS[sid]; tall = [fn(i, f)[0] for i, f in enumerate(forms)]
