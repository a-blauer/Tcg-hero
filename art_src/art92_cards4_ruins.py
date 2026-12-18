# 0.92.0 (cards4): the ruins' card pictures (CARD_ART_BRIEFS.md section F, 103-108): the creatures that live in the ruins under every
# region. Each species: pic(form_index, f) -> (the tall picture, 134 x 224, of that form; the focus point in master coordinates).
# Broken halls, a drowned library and treasure vaults, near black and lit only by strong pools from the named source (a torch, a candle,
# a shaft through a broken roof), in the world's colours for those lights (Lighting.KINDS: torch, candle).
import math
import numpy as np
from art92_cards4_kit import *            # noqa: F401,F403
from art92_cards4_scene import *          # noqa: F401,F403
from art92_cards4_look import ruin_look


def blocks(s, x0, y0, x1, y1, cols, bh=7, bw=14, seed=1):
    """A wall of dressed stone blocks in courses: each block one flat colour (two shades alternating at random), a dark joint line."""
    rng = np.random.RandomState(seed); y = y0; row = 0
    while y < y1:
        x = x0 - (bw / 2.0 if row % 2 else 0)
        while x < x1:
            s.fill(RECT(x + 1, y + 1, x + bw, y + bh), cols[1 + rng.randint(0, len(cols) - 1)] if len(cols) > 2 else cols[1])
            x += bw
        s.fill(RECT(x0, y, x1, y + 1), cols[0]); y += bh; row += 1
    for xx in np.arange(x0, x1, bw): pass


def column(s, x, y_top, y_bot, w, cols, broken=None):
    """A stone column: a shaft lit on its left, shaded on its right, a capital and a base; broken: the jagged top's height."""
    top = y_top if broken is None else broken
    sh = RECT(x - w / 2.0, top, x + w / 2.0, y_bot); s.fill(sh, cols[1])
    s.fill(RECT(x - w / 2.0, top, x - w / 6.0, y_bot), cols[2]); s.fill(RECT(x + w / 4.0, top, x + w / 2.0, y_bot), cols[0])
    s.fill(RECT(x - w / 2.0 - 2, y_bot - 4, x + w / 2.0 + 2, y_bot), cols[1]); s.fill(RECT(x - w / 2.0 - 2, y_bot - 4, x + w / 2.0 + 2, y_bot - 3), cols[2])
    if broken is None:
        s.fill(RECT(x - w / 2.0 - 2, y_top, x + w / 2.0 + 2, y_top + 4), cols[1]); s.fill(RECT(x - w / 2.0 - 2, y_top + 3, x + w / 2.0 + 2, y_top + 4), cols[0])
    else:
        s.fill(POLY([(x - w / 2.0, top), (x - w / 6.0, top - 4), (x + w / 8.0, top - 1), (x + w / 2.0, top - 5), (x + w / 2.0, top + 1), (x - w / 2.0, top + 1)]), cols[1])


def floor(s, y0, cols, vx=67, n=7):
    """A floor of flagstones in perspective: courses widening toward us, joints running to a vanishing point."""
    s.band(y0, 210, cols[0])
    for i in range(1, n):
        yy = y0 + (i * i) * 1.2
        if yy > 210: break
        s.fill(RECT(0, yy, 134, yy + 1), PAL.darker(cols[0], 1))
    for k in range(-6, 7):
        s.line([(vx + k * 4, y0), (vx + k * 40, y0 + 120)], PAL.darker(cols[0], 1))


def torch(s, x, y, t):
    """A wall torch: an iron bracket, a flame, its warm pool on the wall."""
    light_pool(s, x, y - 4, 26, 30, k=2, rings=3)
    s.fill(RECT(x - 1, y, x + 1, y + 8), C('iron', 1)); s.fill(RECT(x - 3, y - 1, x + 3, y + 1), C('iron', 2))
    flame(s, x, y - 1, 8, 5, lean=0.5)


def candle(s, x, y, h=6, t=None, lit=True):
    """A candle in a small holder: a pale wax stub, a flame (when lit) and its small pool."""
    if lit: light_pool(s, x, y - h - 2, 12, 12, k=1, rings=2)
    s.fill(RECT(x - 1, y - h, x + 2, y), C('fur_cream', 2)); s.fill(RECT(x - 1, y - h, x, y), C('fur_cream', 3))
    s.fill(RECT(x - 3, y, x + 4, y + 1), C('brass', 2))
    if lit: flame(s, x + 0.5, y - h, 4, 3, outer=3, inner=4, core=None)


def shelves(s, x0, x1, y0, y1, t, seed=3, lit=None):
    """A tall bookshelf: dark wooden boards, rows of book spines in a few muted cloth colours."""
    rng = np.random.RandomState(seed); s.fill(RECT(x0, y0, x1, y1), t['wall'][0])
    spines = ['cloth_red', 'cloth_navy', 'cloth_green', 'leather', 'cloth_purple', 'cloth_brown']
    y = y0 + 2
    while y + 10 < y1:
        x = x0 + 1
        while x < x1 - 2:
            w = 2 + rng.randint(0, 2); h = 7 + rng.randint(0, 3); r = spines[rng.randint(0, len(spines))]
            st = 1 if lit is None or not lit(x, y) else 2
            s.fill(RECT(x, y + 10 - h, min(x + w, x1 - 1), y + 10), C(r, st))
            x += w + (1 if rng.rand() < 0.2 else 0)
        s.fill(RECT(x0, y + 10, x1, y + 12), t['wall'][1]); y += 12


def coins(s, cx, cy, rx, ry, seed=1, glints_=True):
    """A heap of gold coins: a mound of the gold ramp, its lit top, rows of coin rims, a few bright glints."""
    m = E(cx, cy, rx, ry) & RECT(cx - rx - 1, cy - ry - 1, cx + rx + 1, cy + 0.5)
    s.fill(m, C('gold', 2)); s.fill(m & E(cx - rx * 0.2, cy - ry * 0.6, rx * 0.6, ry * 0.5), C('gold', 3))
    rng = np.random.RandomState(seed)
    for (x, y) in scatter_pts(cx - rx, cy - ry, cx + rx, cy, int(rx * ry / 14), 4, seed):
        if m[int(y) + OY, int(x)] if 0 <= int(y) + OY < H and 0 <= int(x) < W else False:
            s.line([(x - 1.5, y), (x + 1.5, y)], C('gold', 4 if rng.rand() < 0.5 else 1))
    if glints_:
        for (x, y) in scatter_pts(cx - rx * 0.8, cy - ry, cx + rx * 0.8, cy - 2, 4, 10, seed + 7):
            s.px(x, y, C('gold', 5)); s.px(x - 1, y, C('magic_gold', 4)); s.px(x + 1, y, C('magic_gold', 4))


def hall(t, seed=1, back=40, door=None):
    """A ruined hall: the back wall of blocks (door: an arched doorway (x, w) into the dark), the flagstone floor from `back` down."""
    s = Scene(t); s.band(-30, 210, t['dark'])
    blocks(s, 0, -30, 134, back, t['wall'], seed=seed)
    if door:
        x, w = door; dm = RECT(x - w / 2.0, back - 48, x + w / 2.0, back + 1) | E(x, back - 48, w / 2.0, w / 2.0)
        s.fill(grow(dm, 2), t['wall'][2]); s.fill(dm, t['dark'])
    floor(s, back, t['floor'])
    return s


# =========================================================================== 103. Hollow Armor: standing guard in a ruined doorway
def knight_creature(f, t):
    """A suit of plate armour with nobody in it, standing guard, 3/4 and facing right with the helmet turned to us: both gauntlets on the
    pommel of the long sword, its point on the floor; the closed helm with a dark eye slit and two cold glints; the plume falling back;
    round pauldrons, a ridged breastplate, a skirt of plates; each leg a thigh plate, a round knee-cop, a greave and a broad pointed
    shoe; the torn half-cloak; rust at the joints. Every plate meets the next at a joint."""
    key = t['key']; dl = t['dl']; amb = t['amb']
    ar = lambda part: (f.get(part, 'iron'), f.get(part + '_first', 2))
    def M(c, part, tones=3): r, fs = ar(part); return c.mat(r, tones, fs)
    layers = []
    c = PC(key=key); cl = c.mat('cloth_red', 3, 1)
    c.form(c.poly([(38, 34), (26, 48), (24, 70), (30, 78), (34, 74), (38, 80), (42, 60)]), cl, amb=amb, dl=dl - 0.1)   # the torn half-cloak
    pl = c.mat(f['plume'], 3, f.get('plume_first'))
    c.form(c.poly([(50, 8), (40, 6), (30, 12), (26, 24), (30, 22), (34, 16), (42, 12), (50, 14)]), pl, amb=amb, dl=dl)  # the plume, falling back
    c.form(c.limbm([(48, 66), (46, 76), (45, 86)], [9, 7, 6]), M(c, 'legs'), amb=amb, dl=dl - 0.2)               # the far leg
    c.form(c.poly([(40, 86), (50, 86), (52, 92), (36, 92)]), M(c, 'boot'), amb=amb, dl=dl - 0.2)
    layers.append(layer(c))
    c = PC(key=key)
    c.form(c.poly([(42, 40), (64, 40), (66, 58), (60, 64), (46, 64), (40, 58)]), M(c, 'shirt'), amb=amb, dl=dl)     # the breastplate
    c.form(c.poly([(40, 60), (66, 60), (70, 70), (38, 70)]), M(c, 'belt'), amb=amb, dl=dl - 0.08)                   # the skirt of plates
    layers.append(layer(c))
    c = PC(key=key)
    c.form(c.limbm([(60, 68), (62, 78), (63, 86)], [10, 8, 7]), M(c, 'legs'), amb=amb, dl=dl)                     # the near leg
    c.form(c.ellipse(62, 76, 5, 4.4), M(c, 'shin'), amb=amb, dl=dl + 0.04)                                        # the knee-cop
    c.form(c.poly([(58, 86), (70, 86), (78, 92), (56, 92)]), M(c, 'boot'), amb=amb, dl=dl)                         # the broad pointed shoe
    layers.append(layer(c))
    c = PC(key=key); mt = c.mat(f.get('metal', 'steel'), 3, f.get('metal_first', 2)); gd = c.mat(f.get('guard', 'brass'), 3, f.get('guard_first', 2))
    c.paint(c.poly([(52, 56), (56, 56), (55.5, 90), (54, 96), (52.5, 90)]), mt, 0.75)                             # the blade, its point on the floor
    c.paint(c.poly([(54, 56), (56, 56), (55.5, 90), (54, 96)]), mt, 0.45)
    c.paint(c.rect(46, 53, 62, 56), gd, 0.7); c.paint(c.rect(52.5, 46, 55.5, 53), c.mat('leather', 2, 1), 0.5)
    layers.append(layer(c))
    c = PC(key=key)
    for (sh, el, hd, d_) in (((40, 40), (38, 48), (50, 50), -0.12), ((66, 40), (68, 48), (58, 50), 0.0)):
        c.form(c.limbm([sh, el, hd], [8, 7, 6]), M(c, 'sleeve'), amb=amb, dl=dl + d_)
        c.form(c.ellipse(el[0], el[1], 3.6, 3.4), M(c, 'shin'), amb=amb, dl=dl + d_ + 0.04)                        # the elbow-cops
    c.form(c.ellipse(54, 48, 8, 4.6), M(c, 'glove'), amb=amb, dl=dl + 0.04)                                        # the gauntlets, one over the other on the pommel
    c.form(c.ellipse(54, 44.5, 4, 2.4), c.mat(f.get('guard', 'brass'), 3, f.get('guard_first', 2)), amb=amb)
    for (x, y) in ((40, 36), (66, 36)): c.form(c.ellipse(x, y, 9, 7), M(c, 'pauldron'), amb=amb, dl=dl + 0.04)       # the round pauldrons
    helm = c.poly([(44, 14), (60, 12), (64, 18), (64, 32), (54, 36), (44, 32)])
    c.form(helm, M(c, 'helm'), amb=amb, dl=dl + 0.06)
    c.paint(c.poly([(46, 22), (62, 21), (62, 24), (46, 25)]), c.mat('ink', 2, 0), 0.0)                           # the dark eye slit
    c.paint(c.rect(53, 14, 55, 34), M(c, 'helm'), 0.85)                                                           # the helm's ridge
    layers.append(layer(c))
    img = creature(layers, rim=t['rim'])
    d = PC(key=key); ec = C(*f['eye'])
    d.dots([(49, 23), (50, 23)], ec); d.dots([(57, 23), (58, 22.5)], ec)
    if f.get('rust'):
        rc = C(f['rust'], f.get('rust_first', 1) + 1)
        d.dots([(40, 39), (41, 39), (41, 40), (64, 62), (65, 62), (61, 79), (62, 80), (45, 52), (46, 53)], rc)
    for y in (44, 49, 54): d.line([(45, y), (61, y)], PAL.darker(C(*ar('shirt')), 2))                            # the breastplate's ridges
    return over_layer(img, d)


def rust_knight(fi, f, base='shaft'):
    kind = form_kind(f['name']); t = ruin_look(base, kind)
    s = hall(t, seed=3, back=74, door=(56, 40))
    column(s, 16, -30, 74, 12, t['wall'], broken=-6); column(s, 104, -30, 74, 12, t['wall']); column(s, 124, -30, 74, 10, t['wall'], broken=20)
    for (x, y, w, h) in ((84, 86, 10, 4), (20, 92, 14, 5), (118, 96, 12, 4)): s.fill(E(x, y, w / 2.0, h / 2.0), t['wall'][1])   # fallen stones
    lifted(s, t)
    if t['name'] in ('shaft', 'gold', 'dusk'): shaft(s, 110, 24, 56, 40, -30, 110, k=1 if t['name'] != 'dusk' else 1)
    cr = knight_creature(f, t)
    s.set(shadow_on(s.img(), 56, 92, 24, 2.4, k=1))
    s.over(cr)
    s.set(motes(s.img(), scatter_pts(56, -10, 120, 90, 12, 10, 4, lambda p: abs(p[0] - 54) < 10 and abs(p[1] - 24) < 8), [C('salt', 3), C('light_warm', 1)], 'dot'))
    calm_bottom(s, 114, 1)
    av = lambda p: abs(p[0] - 54) < 12 and abs(p[1] - 24) < 10
    return finish(s, t, kind, seed=103, avoid=av), (54, 24)


# =========================================================================== 104. Vault Scarab: settled on top of a heap of gold
def scarab_creature(f, t, cx=67, cy=46):
    """The scarab on top of the coins, seen from above and in front, its head toward us: the two domed wing-cases meeting in a seam and
    edged in gold, the smooth thorax plate with its gold rim, the small flat head with the gold shovel of four blunt teeth, two short
    antennae ending in little fans, six legs (the front pair broad, flat and toothed for digging), braced on the coins."""
    key = t['key']; dl = t['dl']; amb = t['amb']
    bd_r = f['body']; first = max(1, f.get('first', 1))
    layers = []
    c = PC(key=key); lg = c.mat(f['leg'], 3, max(1, f.get('leg_first', 1)))
    for sgn in (-1, 1):
        c.form(c.limbm([(cx + sgn * 14, cy + 4), (cx + sgn * 26, cy - 4), (cx + sgn * 30, cy + 4)], [3.4, 2.6, 2.0]), lg, amb=amb, dl=dl)       # the hind legs
        c.form(c.limbm([(cx + sgn * 14, cy + 10), (cx + sgn * 26, cy + 12), (cx + sgn * 30, cy + 20)], [3.4, 2.6, 2.0]), lg, amb=amb, dl=dl)    # the middle legs
    layers.append(layer(c))
    c = PC(key=key); bd = c.mat(bd_r, 3, first); tr = c.mat(f['trim'], 3, max(1, f.get('trim_s', 3) - 1)); pt = c.mat(f['pat'], 2, f.get('pat_first'))
    for sgn in (-1, 1):
        case = c.ellipse(cx + sgn * 9, cy - 2, 10, 15) & (c.rect(cx, -30, 140, 120) if sgn > 0 else c.rect(-10, -30, cx, 120))
        c.form(case, bd, amb=amb, dl=dl + 0.06)
        c.paint(case & ~c.ellipse(cx + sgn * 9, cy - 2, 8.6, 13.6), tr, 0.7)                                 # the gold edge
        c.paint(case & c.ellipse(cx + sgn * 9, cy - 6, 2.6, 3.6), pt, 0.6)                                   # a gold mark on each case
    layers.append(layer(c))
    c = PC(key=key); bd = c.mat(bd_r, 3, first); tr = c.mat(f['trim'], 3, max(1, f.get('trim_s', 3) - 1)); hn = c.mat(f['horn'], 3, f.get('horn_first'))
    lg = c.mat(f['leg'], 3, max(1, f.get('leg_first', 1)))
    for sgn in (-1, 1):                                                                                   # the front legs: broad, flat, toothed for digging
        fl = c.poly([(cx + sgn * 8, cy + 16), (cx + sgn * 18, cy + 20), (cx + sgn * 24, cy + 28), (cx + sgn * 20, cy + 30), (cx + sgn * 14, cy + 24), (cx + sgn * 6, cy + 20)])
        c.form(fl, lg, amb=amb, dl=dl + 0.04)
    thor = c.ellipse(cx, cy + 16, 13, 6)
    c.form(thor, bd, amb=amb, dl=dl + 0.08); c.paint(thor & ~c.ellipse(cx, cy + 16, 11.6, 4.8), tr, 0.7)
    head = c.ellipse(cx, cy + 23, 8, 4)
    c.form(head, bd, amb=amb, dl=dl + 0.04)
    shovel = c.poly([(cx - 9, cy + 24), (cx + 9, cy + 24), (cx + 8, cy + 29), (cx + 5, cy + 30), (cx + 4, cy + 28), (cx + 1.5, cy + 30), (cx - 1.5, cy + 30),
                     (cx - 4, cy + 28), (cx - 5, cy + 30), (cx - 8, cy + 29)])
    c.form(shovel, hn, amb=0.4, dl=0.06)                                                                  # the gold shovel with four blunt teeth
    layers.append(layer(c))
    img = creature(layers, rim=t['rim'])
    d = PC(key=key); ec = C(*f['eye']); ac = C(f['leg'], 2)
    d.dots([(cx - 5, cy + 22), (cx + 5, cy + 22)], ec)
    for sgn in (-1, 1):
        d.line([(cx + sgn * 6, cy + 20), (cx + sgn * 11, cy + 14)], ac); d.dots([(cx + sgn * 11, cy + 13), (cx + sgn * 12, cy + 13), (cx + sgn * 12, cy + 14), (cx + sgn * 11, cy + 12)], C(f['trim'], 3))   # the fan antennae
    d.line([(cx, cy - 16), (cx, cy + 12)], PAL.darker(C(bd_r, first), 1))                                 # the seam between the cases
    return over_layer(img, d)


def tomb_scarab(fi, f, base='torch'):
    kind = form_kind(f['name']); t = ruin_look(base, kind)
    s = hall(t, seed=5, back=10)
    for (x, y) in ((14, 30), (118, 40)):                                                                 # chests at the sides of the vault
        s.fill(RECT(x - 12, y - 8, x + 12, y + 8), C('wood', 1)); s.fill(RECT(x - 12, y - 8, x + 12, y - 4), C('wood', 2))
        s.fill(RECT(x - 12, y - 1, x + 12, y + 1), C('gold', 2)); s.fill(RECT(x - 2, y - 2, x + 2, y + 3), C('gold', 3))
    coins(s, 30, 78, 30, 12, seed=2, glints_=False); coins(s, 110, 72, 24, 10, seed=3, glints_=False)
    lifted(s, t)
    if t['name'] != 'dusk': torch(s, 8, 4, t)
    coins(s, 67, 86, 50, 30, seed=4)                                                                      # the heap it sits on
    s.fill(RECT(98, 70, 104, 78), C('gold', 3)); s.fill(E(101, 69, 5, 2), C('gold', 4)); s.fill(RECT(100, 78, 102, 82), C('gold', 2))   # a goblet
    cr = scarab_creature(f, t)
    s.set(shadow_on(s.img(), 67, 72, 30, 4, k=1))
    s.over(cr)
    s.set(motes(s.img(), [(40, 60), (46, 54), (92, 58), (96, 52)], [C('gold', 4), C('gold', 3)], 'big'))     # coins it flicks aside, close to it
    calm_bottom(s, 114, 1)
    av = lambda p: abs(p[0] - 67) < 16 and abs(p[1] - 60) < 14
    return finish(s, t, kind, seed=107, avoid=av), (67, 64)


# =========================================================================== 105. Candle Wisp: drifting down a dark library aisle
def candle_creature(f, t, cx=50, by=66, lean=-4):
    """The candle that woke up, floating upright, 3/4 toward us and moving right: a fat stub of wax with thick drips down its sides, set
    in its brass dish; a small face on its side (two dark eyes, a little mouth); the short dark wick; the tall teardrop flame on the wick,
    bigger than the candle, leaning back as it moves."""
    key = t['key']; dl = max(t['dl'], 0.0)
    layers = []
    c = PC(key=key); wx = c.mat(f['wax'], 3, f.get('wax_first')); ds = c.mat(f['dish'], 3, f.get('dish_first'))
    dish = c.ellipse(cx, by + 2, 16, 4.6)
    c.form(dish, ds, amb=0.4, dl=dl); c.paint(dish & c.ellipse(cx, by + 1, 12, 2.4), ds, 0.3)
    c.form(c.poly([(cx + 14, by + 1), (cx + 22, by - 2), (cx + 22, by + 1), (cx + 16, by + 3)]), ds, amb=0.4, dl=dl)   # its little handle
    body = c.rect(cx - 10, by - 22, cx + 10, by + 1) | c.ellipse(cx, by - 22, 10, 3)
    c.paint(body, wx, c.shade(body, amb=0.5) + 0.12, dl)
    for (x0, l) in ((cx - 8, 10), (cx - 2, 15), (cx + 5, 8), (cx + 9, 12)):                              # thick drips down its sides
        c.paint(c.limbm([(x0, by - 22), (x0, by - 22 + l)], [3.4, 3.0]), wx, 0.8, dl)
    c.paint(c.ellipse(cx, by - 22, 8, 2), wx, 0.95, dl)
    layers.append(layer(c))
    img = creature(layers, rim=t['rim'])
    d = PC(key=key); ec = C(*f['eye'])
    d.dots([(cx - 4, by - 12), (cx - 4, by - 11), (cx + 3, by - 12), (cx + 3, by - 11)], ec)
    d.dots([(cx - 1, by - 7), (cx, by - 6.5), (cx + 1, by - 7)], ec)
    d.line([(cx, by - 24), (cx, by - 27)], C('ink', 1))                                                    # the wick
    img = over_layer(img, d)
    return img


def candle_wisp(fi, f, base='candle'):
    kind = form_kind(f['name']); t = ruin_look(base, kind)
    s = Scene(t); s.band(-30, 210, t['dark'])
    cx, by = 52, 70
    # the aisle: shelves on both sides running back to a dark end, the floor between them
    shelves(s, -4, 30, -30, 92, t, seed=3, lit=lambda x, y: abs(x - cx) < 30 and abs(y - (by - 30)) < 40)
    shelves(s, 96, 138, -30, 92, t, seed=5, lit=lambda x, y: abs(x - cx) < 54 and abs(y - (by - 30)) < 30)
    s.fill(POLY([(30, 60), (96, 60), (96, 92), (30, 92)]), C('ink', 0))
    shelves(s, 46, 82, 10, 60, t, seed=9)                                                                   # the far end of the aisle
    s.steps(RECT(46, 10, 82, 60), -1)
    floor(s, 92, t['floor'])
    for (x, y) in ((24, 50), (112, 38)): candle(s, x, y, 5, t, lit=False)                                  # unlit candles in holders
    s.line([(96, -30), (110, -10), (130, -22)], C('stone', 2)); s.line([(100, -20), (118, -6)], C('stone', 2))   # a cobweb in the shelf's corner
    lifted(s, t)
    fl = f['flame']; nfl = nsteps(fl)
    light_pool(s, cx - 4, by - 40, 52, 56, k=2, rings=3)                                                  # its flame is the only light
    cr = candle_creature(f, t, cx, by)
    s.set(shadow_on(s.img(), cx, 100, 14, 2, k=1)) if False else None
    s.steps(E(cx, 100, 16, 2.4), 1)                                                                       # a soft glow on the floor below it, not a hard shadow
    s.over(cr)
    s.fill(flame_mask(cx, by - 26, 30, 14, -6), C(fl, max(1, nfl - 4)))
    s.fill(flame_mask(cx - 0.5, by - 26, 20, 9, -4), C(fl, max(1, nfl - 3)))
    s.fill(flame_mask(cx - 0.5, by - 26, 10, 5, -2), C(fl, nfl - 2))
    calm_bottom(s, 114, 1)
    av = lambda p: abs(p[0] - cx) < 14 and abs(p[1] - by + 30) < 30
    return finish(s, t, kind, seed=109, avoid=av), (cx, by - 14)


# =========================================================================== 106. Hoard Mimic: lid flying open as it lunges at us
def mimic(fi, f, base='torch'):
    kind = form_kind(f['name']); t = ruin_look(base, kind)
    s = hall(t, seed=7, back=50)
    for (x, y) in ((10, 62), (124, 58)):
        s.fill(RECT(x - 10, y - 7, x + 10, y + 7), C('wood', 1)); s.fill(RECT(x - 10, y - 1, x + 10, y + 1), C('gold', 2))
    coins(s, 106, 74, 22, 6, seed=9, glints_=False)
    lifted(s, t)
    if t['name'] != 'dusk': torch(s, 24, 14, t)
    key = t['key']; dl = t['dl']; amb = t['amb']; cx = 67
    wd_r = f['wood']; mt_r = f['metal']
    layers = []
    c = PC(key=key); wd = c.mat(wd_r, 3, f.get('wood_first')); mt = c.mat(mt_r, 3, f.get('metal_first'))
    lid = c.poly([(cx - 34, 36), (cx - 30, 16), (cx - 18, 6), (cx + 18, 6), (cx + 30, 16), (cx + 34, 36)])       # the lid flung open: we see its inside
    c.plane(lid, wd, (0, 0.3, 1.0), amb=amb, dl=dl - 0.1)
    c.paint(lid & c.poly([(cx - 30, 32), (cx - 26, 18), (cx - 16, 11), (cx + 16, 11), (cx + 26, 18), (cx + 30, 32)]), c.mat('ink', 2, 0), 0.2)
    for x0 in (cx - 22, cx + 20): c.paint(lid & c.rect(x0, 0, x0 + 3, 40), mt, 0.6)
    layers.append(layer(c))
    c = PC(key=key); wd = c.mat(wd_r, 3, f.get('wood_first')); mt = c.mat(mt_r, 3, f.get('metal_first'))
    box = c.poly([(cx - 34, 44), (cx + 34, 44), (cx + 32, 80), (cx - 32, 80)])
    c.plane(box, wd, (0.0, -0.1, 1.0), amb=amb, dl=dl)
    for y0 in (52, 64): c.paint(box & c.rect(0, y0, 140, y0 + 1), wd, 0.2)                               # the planks
    for x0 in (cx - 24, cx + 21): c.paint(box & c.rect(x0, 40, x0 + 3, 90), mt, 0.7)                         # the gold bands
    c.paint(box & c.rect(0, 44, 140, 47), mt, 0.75)
    c.paint(c.poly([(cx - 5, 56), (cx + 5, 56), (cx + 5, 66), (cx, 69), (cx - 5, 66)]), mt, 0.8)              # the lock plate
    layers.append(layer(c))
    c = PC(key=key)
    mouth = c.poly([(cx - 30, 36), (cx + 30, 36), (cx + 32, 44), (cx - 32, 44)])
    c.paint(mouth, c.mat('ink', 2, 0), 0.1)
    tg = c.mat(f['tongue'], 3, f.get('tongue_first'))
    tongue = c.tube([(cx + 4, 40), (cx + 10, 46), (cx + 12, 58), (cx + 8, 70), (cx + 2, 74)], 10, 8)
    c.form(tongue, tg, amb=0.35, dl=dl + 0.04)
    layers.append(layer(c))
    img = creature(layers, rim=t['rim'])
    d = PC(key=key); ec = C(*f['eye']); th = C('salt', 3); th2 = C('salt', 2)
    for x0 in range(cx - 28, cx + 29, 5):                                                                 # two rows of pale pointed teeth facing each other
        d.dots([(x0, 36), (x0 + 1, 36), (x0 + 2, 36), (x0, 37), (x0 + 1, 37), (x0 + 0.5, 38)], th)
        d.dots([(x0 + 1, 44), (x0 + 2, 44), (x0 + 3, 44), (x0 + 2, 43), (x0 + 3, 43), (x0 + 2.5, 42)], th2)
    for ex in (cx - 12, cx + 8): d.dots([(ex, 39), (ex + 1, 39), (ex + 2, 39), (ex, 40), (ex + 1, 40), (ex + 2, 40)], ec)   # two eyes glowing at the back of the mouth
    if f.get('horns'):
        hc = C(f['horns'], f.get('horns_first', 1) + 1)
        for sgn in (-1, 1): d.line([(cx + sgn * 30, 8), (cx + sgn * 34, 2), (cx + sgn * 36, -2)], hc)
    if f.get('frost'):
        for (x, y) in ((cx - 30, 46), (cx - 10, 46), (cx + 14, 46), (cx + 28, 46)): d.line([(x, y), (x, y + 4)], C(f['frost'], 3))
    img = over_layer(img, d)
    s.set(shadow_on(s.img(), cx, 94, 36, 3, k=1))                                                        # it is off the floor mid-hop: the shadow below it
    s.over(img)
    s.set(motes(s.img(), [(cx - 40, 30), (cx - 44, 46), (cx + 40, 28), (cx + 46, 42), (cx - 36, 20), (cx + 36, 16)], [C('gold', 4), C('gold', 3)], 'big'))   # spilling coins
    calm_bottom(s, 114, 1)
    av = lambda p: abs(p[0] - cx) < 36 and abs(p[1] - 40) < 30
    return finish(s, t, kind, seed=113, avoid=av), (cx, 42)


# =========================================================================== 107. Ledge Gargoyle: waking on a cathedral ledge at night
def gargoyle_creature(f, t):
    """The stone cat-demon crouched on the ledge, 3/4 toward us and facing left: two thick folded hind legs with clawed feet, the long arms
    with clawed hands resting on the ledge between the feet, the heavy head thrust forward (short muzzle, two fangs pointing up from the
    lower jaw, heavy brow, glowing eyes, pointed ears, two horns curving back), the two stone bat wings from the shoulder blades beginning
    to open (separate from the arms), the long tail with its spade hanging over the ledge."""
    key = t['key']; dl = t['dl']; amb = t['amb']
    bd_r = f['body']; first = f.get('first', 2); wg_r = f['wing']; hn_r = f['horn']
    layers = []
    c = PC(key=key); wg = c.mat(wg_r, 3, max(1, f.get('wing_first', 1))); bd = c.mat(bd_r, 3, first)
    for (sh, wr, tips, d_) in (((78, 34), (100, 6), [(122, 10), (126, 26), (118, 40)], -0.16), ((70, 36), (84, 2), [(104, -6), (110, 10), (100, 26)], 0.0)):
        chain = list(tips) + [(sh[0] + 6, sh[1] + 10)]; pts = [sh, wr, chain[0]]
        for a_, b_ in zip(chain[:-1], chain[1:]):
            mx, my = (a_[0] + b_[0]) / 2.0, (a_[1] + b_[1]) / 2.0; pts += [(mx + (wr[0] - mx) * 0.22, my + (wr[1] - my) * 0.22), b_]
        c.form(c.poly(pts), wg, amb=amb, dl=dl + d_, sigma=3)
        for tp in tips: c.form(c.limbm([wr, tp], [2.4, 1.4]), bd, amb=amb, dl=dl + d_)
        c.form(c.limbm([sh, wr], [5, 3]), bd, amb=amb, dl=dl + d_)
    c.form(c.tube([(84, 70), (96, 76), (104, 86), (102, 98)], 5, 2.6), bd, amb=amb, dl=dl - 0.1)           # the tail, over the ledge
    c.form(c.poly([(102, 96), (98, 101), (102, 106), (106, 101)]), bd, amb=amb, dl=dl - 0.1)
    layers.append(layer(c))
    c = PC(key=key); bd = c.mat(bd_r, 3, first); bl = c.mat(f['belly'], 3, f.get('belly_first'))
    body = c.rell(70, 54, 16, 18, 20)
    L = c.shade(body, amb=amb); c.paint(body, bd, L, dl); c.paint(body & c.rell(62, 58, 8, 13, 20), bl, L, dl + 0.06)
    c.form(c.ellipse(80, 68, 12, 11), bd, amb=amb, dl=dl - 0.06)                                           # the far haunch, folded
    layers.append(layer(c))
    c = PC(key=key); bd = c.mat(bd_r, 3, first); cl = c.mat(f['claw'], 2, max(1, f.get('claw_s', 4) - 1))
    c.form(c.ellipse(68, 70, 11, 10), bd, amb=amb, dl=dl)                                                 # the near haunch, folded
    c.form(c.poly([(64, 76), (76, 76), (78, 82), (58, 82)]), bd, amb=amb, dl=dl)                          # the near foot, flat on the ledge
    for x in (59, 63, 67): c.paint(c.poly([(x, 80), (x - 2, 83), (x + 1, 82.5)]), cl, 0.6)
    for (pts, d_) in (([(56, 46), (50, 60), (48, 74), (46, 80)], -0.14), ([(62, 46), (58, 62), (56, 74), (54, 80)], 0.0)):
        c.form(c.limbm(pts, [7, 6, 5, 4.6]), bd, amb=amb, dl=dl + d_)                                       # the long arms, hands on the ledge
        e = pts[-1]
        for dx in (-3, 0, 3): c.paint(c.poly([(e[0] + dx, e[1]), (e[0] + dx - 1.5, e[1] + 3), (e[0] + dx + 1, e[1] + 2.5)]), cl, 0.6)
    layers.append(layer(c))
    c = PC(key=key); bd = c.mat(bd_r, 3, first); hn = c.mat(hn_r, 3, f.get('horn_first'))
    for (pts, d_) in (([(56, 26), (60, 16), (68, 10), (72, 12)], -0.1), ([(50, 26), (52, 14), (58, 6), (62, 7)], 0.04)):
        c.form(c.tube(pts, 4, 1.6), hn, amb=0.35, dl=d_)                                                    # two horns curving back
    head = c.ellipse(52, 34, 11, 10) | c.rell(42, 40, 7, 5, -10)
    c.form(head, bd, amb=amb, dl=dl + 0.06)
    c.form(c.poly([(58, 26), (66, 18), (64, 30)]), bd, amb=amb, dl=dl)                                     # the pointed ear
    c.paint(c.poly([(36, 40), (48, 41), (46, 44), (38, 44)]), c.mat('ink', 2, 0), 0.2)                     # the mouth
    layers.append(layer(c))
    img = creature(layers, rim=t['rim'], contrast=0.2)
    d = PC(key=key); ec = C(*f['eye'])
    d.dots([(44, 32), (45, 32), (46, 32), (45, 33)], ec); d.dots([(53, 31), (54, 31), (55, 31), (54, 32)], ec)
    d.dots([(43, 30), (44, 30), (45, 30.6), (52, 29.6), (53, 29), (54, 29), (55, 29.6)], PAL.darker(C(bd_r, first), 2))   # the heavy brow
    fc = C('salt', 4)
    d.dots([(40, 42), (40, 41), (46, 42), (46, 41)], fc)                                                   # two fangs pointing up from the lower jaw
    return over_layer(img, d)


def gargoyle(fi, f, base='night'):
    kind = form_kind(f['name']); t = ruin_look(base, kind); hz = 80
    s = Scene(t); sky(s, hz, t['sky'], seed=4)
    stars(s, 26, (0, -20, 134, 60), t.get('star', [C('snow', 5)]), seed=11)
    disc(s, 22, 10, 8, t.get('moon', C('snow', 7)), halo=PAL.lighter(t['sky'][0][0], 1))
    # the ruined city far below on the left: broken roofs and a spire, flat and dim
    city = t['wall'][0]
    for (x, w, h) in ((4, 10, 16), (16, 12, 10), (30, 8, 22), (40, 14, 12), (56, 10, 8)):
        s.fill(RECT(x, hz - h, x + w, hz + 30), city); s.fill(POLY([(x - 1, hz - h), (x + w / 2.0, hz - h - 5), (x + w + 1, hz - h)]), city)
    s.fill(POLY([(33, hz - 22), (34, hz - 36), (35, hz - 22)]), city)
    s.band(hz, 210, city)
    # the cathedral's ledge and wall on the right: a stone cornice it crouches on
    s.fill(RECT(30, 82, 140, 90), t['wall'][2]); s.fill(RECT(30, 82, 140, 84), PAL.lighter(t['wall'][2], 1)); s.fill(RECT(34, 90, 140, 210), t['wall'][1])
    blocks(s, 34, 90, 140, 210, t['wall'], seed=9)
    lifted(s, t)
    cr = gargoyle_creature(f, t)
    s.over(cr)
    s.set(motes(s.img(), [(74, 30), (78, 38), (84, 44), (66, 26)], [t['wall'][2], PAL.lighter(t['wall'][2], 1)], 'big'))   # flakes of stone cracking off
    calm_bottom(s, 114, 1)
    av = lambda p: abs(p[0] - 48) < 14 and abs(p[1] - 34) < 12
    return finish(s, t, kind, seed=127, avoid=av), (48, 36)


# =========================================================================== 108. Archive Serpent: reared over an open book, hood spread
def archive_serpent(fi, f, base='candle'):
    kind = form_kind(f['name']); t = ruin_look(base, kind)
    s = Scene(t); s.band(-30, 210, t['dark'])
    shelves(s, -4, 28, -30, 70, t, seed=11); shelves(s, 106, 138, -30, 70, t, seed=13)
    # still water over the floor, reflecting the candles; the book stack and the open book in the middle
    s.fill(RECT(-4, 70, 140, 210), C('water', 1)); s.fill(ridge_mask(lambda x: 80 + math.sin(x * 0.2)), C('water', 0))
    for (x, y) in ((20, 66), (116, 64)): candle(s, x, y, 6, t, lit=t['name'] != 'dusk')
    for (x, y) in ((20, 74), (116, 72)): s.line([(x - 2, y), (x + 3, y)], C('light_warm', 1)); s.line([(x - 1, y + 3), (x + 2, y + 3)], C('light_warm', 0))
    for (y0, w0, col) in ((86, 46, 'cloth_red'), (80, 42, 'cloth_navy'), (75, 44, 'leather')):
        s.fill(RECT(67 - w0 / 2.0, y0 - 5, 67 + w0 / 2.0, y0), C(col, 1)); s.fill(RECT(67 - w0 / 2.0, y0 - 5, 67 + w0 / 2.0, y0 - 4), C(col, 2))
    book = POLY([(40, 72), (66, 68), (67, 70), (68, 68), (94, 72), (92, 76), (67, 74), (42, 76)])
    s.fill(book, C('ui_paper', 2)); s.fill(book & POLY([(40, 72), (66, 68), (67, 74), (42, 76)]), C('ui_paper', 3))
    lifted(s, t)
    light_pool(s, 80, 70, 40, 24, k=1, rings=2)
    s.fill(E(60, 71, 3, 1.4), C('magic_violet', 3)); s.fill(E(60, 71, 1.4, 0.8), C('magic_violet', 4))   # where the ink lands, the page glows
    key = (0.5, 0.4, 0.8); dl = t['dl']; amb = t['amb']; cx = 64
    bd_r = f['body']; first = max(1, f.get('first', 1))
    layers = []
    c = PC(key=key); bd = c.mat(bd_r, 3, first); pt = c.mat(f['pat'], 3, f.get('pat_first'))
    coil = c.tube([(36, 66), (50, 62), (80, 62), (96, 66), (84, 70), (50, 70)], 9, 9)
    c.form(coil, bd, amb=amb, dl=dl - 0.06)
    if f.get('bands'):
        for x0 in (44, 56, 72, 88): c.paint(coil & c.rect(x0, 0, x0 + 2, 120), pt, 0.7)
    layers.append(layer(c))
    c = PC(key=key); bd = c.mat(bd_r, 3, first); bl = c.mat(f['belly'], 3, f.get('belly_first')); pt = c.mat(f['pat'], 3, f.get('pat_first'))
    neck = c.tube([(cx, 64), (cx - 2, 50), (cx, 38)], 10, 9)
    hood = c.poly([(cx - 4, 50), (cx - 18, 36), (cx - 20, 22), (cx - 12, 12), (cx, 10), (cx + 12, 12), (cx + 20, 22), (cx + 18, 36), (cx + 4, 50)])
    L = c.shade(hood | neck, amb=amb)
    c.paint(hood, bd, L, dl); c.paint(neck, bd, L, dl)
    c.paint(hood & c.poly([(cx - 6, 46), (cx - 12, 32), (cx - 10, 20), (cx, 16), (cx + 10, 20), (cx + 12, 32), (cx + 6, 46)]), bl, L, dl + 0.1)   # the pale front of the hood
    c.paint((hood & ~c.poly([(cx - 3, 50), (cx - 17, 36), (cx - 19, 22), (cx - 11, 13), (cx, 11), (cx + 11, 13), (cx + 19, 22), (cx + 17, 36), (cx + 3, 50)])), pt, 0.7)   # the gold edge of the hood
    if f.get('bands'):
        for y0 in (52, 58): c.paint(neck & c.rect(0, y0, 140, y0 + 2), pt, 0.7)
    head = c.ellipse(cx, 14, 7, 6) | c.ellipse(cx, 19, 5, 4)
    c.form(head, bd, amb=amb, dl=dl + 0.06)
    if f.get('horns'): pass
    layers.append(layer(c))
    img = creature(layers, rim=dict(dx=0.9, dy=0.3, col='light_warm', up=1))
    d = PC(key=key); ec = C(*f['eye'])
    d.dots([(cx - 5, 13), (cx - 4, 13), (cx + 3, 13), (cx + 4, 13)], ec)
    d.dots([(cx - 3, 22), (cx - 3, 23), (cx + 2, 22), (cx + 2, 23)], C('salt', 4))                       # two white fangs, the mouth open
    d.line([(cx - 3, 24), (cx - 4, 30)], C('magic_violet', 2)) if False else None
    img = over_layer(img, d)
    s.over(img)
    s.line([(cx - 3, 25), (cx - 4, 34)], C('ink', 2)); s.line([(cx - 4, 44), (cx - 4, 66)], C('ink', 2)) if False else None
    for y in (27, 31): s.px(cx - 3, y, C('cloth_navy', 1))                                               # ink dripping from its fangs
    calm_bottom(s, 114, 1)
    av = lambda p: abs(p[0] - cx) < 22 and abs(p[1] - 26) < 22
    return finish(s, t, kind, seed=131, avoid=av), (cx, 18)


PICS = {'rust_knight': rust_knight, 'tomb_scarab': tomb_scarab, 'candle_wisp': candle_wisp, 'mimic': mimic, 'gargoyle': gargoyle, 'archive_serpent': archive_serpent}
