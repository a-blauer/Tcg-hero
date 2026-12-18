# 0.92.0 (cardsframe): the pictures of every spell, utility, trap, gear and field card (120), after the briefs in
# /home/claude/ag/art/CARD_ART_BRIEFS.md section G: the moment of the effect, in the world's places and light, with the world's own creatures
# (from their world sheets, at their own size) and the hero's ink-stained printer's gloves. Writes assets/cards/spells.png (cells of 134 x 100,
# ten to a row, in Ring.SPELL_ORDER... order of this file's PICTURES) and data/spell_art.json {id: {"r": [x, y, w, h], "focus": [x, y]}}.
# Each picture is 124 x 100 (the window of a spell card), a field's 134 x 100 (its window runs the card's width). Only these two files.
import sys, os, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from art92_cardsframe_scene import *     # noqa

CW, FW, CH = 124, 134, 100
PICTURES = {}            # id -> (painter, kind)
def pic(id, kind='spell'):
    def deco(f): PICTURES[id] = (f, kind); return f
    return deco

# ================================================================ places
RF = None
def ring_field():
    global RF
    if RF is None: RF = np.array(Image.open(P('assets/ui/ring_field.png')).convert('RGBA'))[..., :3].astype(float)
    return RF

def place_ring(sc, time='day', ox=240):
    """The Ring seen low across the sand: the stands and their crowd, the wall, the sand and its chalked lanes running away from us."""
    rf = ring_field(); w = sc.w
    sc.rgb[0:27] = rf[0:27, ox:ox + w]                                # the crowd and the wall, as on the table
    sand = {'day': R('sand', 4), 'dusk': R('sand', 3), 'night': R('sand', 2), 'gold': R('sand', 5), 'dawn': R('sand', 4), 'noon': R('sand', 5)}.get(time, R('sand', 4))
    sc.rect(0, 27, w, CH, sand); sc.rect(0, 27, w, 30, R('sand', 2)); sc.rect(0, 30, w, 32, R('sand', 3))
    vx = w / 2
    for k in (-1.5, -0.5, 0.5, 1.5):                                  # the chalked lane lines run from us toward the wall
        sc.line(vx + k * 30, 34, vx + k * 92, CH, R('sand', 6))
    for (x, y) in ((20, 50), (100, 44), (60, 70), (16, 88), (112, 92)): sc.rect(x, y, x + 3, y + 1, R('sand', 3))
    if time in ('dusk', 'night'): sc.tint((0.78, 0.72, 0.9) if time == 'dusk' else (0.45, 0.5, 0.75))
    if time == 'gold': sc.tint((1.05, 0.95, 0.8))
    return sc

def place_ring_high(sc, time='day', cx=304, cy=120):
    """The Ring from above: its three chalked lanes a side, the centre line (the table's own arena, the part round (cx, cy))."""
    rf = ring_field(); w = sc.w; x0 = int(cx - w / 2); y0 = int(cy - 20 - CH / 2)
    sc.rgb[:, :] = rf[max(0, y0):max(0, y0) + CH, x0:x0 + w]
    if time == 'night': sc.tint((0.45, 0.5, 0.75))
    if time == 'dusk': sc.tint((0.8, 0.72, 0.88))
    return sc

def place_meadow(sc, time='day', grass='grass_meadow', hills=('5e8f45', '437a39'), trees=('2a672f', '437a39'), seed=1, horizon=50):
    sc.sky(time)
    if time in ('day', 'noon', 'dawn', 'gold'): sc.clouds(16, H('f9f3ea') if time != 'dusk' else H('f9b3c1'), H('cfedfb') if time in ('day', 'noon') else H('fee5b9'), seed)
    hcol = H(hills[0]); sc.hills(horizon - 6, 5, H('7aa367') if time in ('day', 'noon') else hcol * 0.85, seed, 0.8)
    sc.treeline(horizon + 2, (H(trees[0]), H(trees[1])), seed + 3, n=8)
    sc.ground(horizon + 2, R(grass, 4))
    for (cx, cy, rx, ry) in ((30, horizon + 18, 30, 4), (100, horizon + 34, 34, 5)): sc.ell(cx, cy, rx, ry, R(grass, 5))
    if time == 'dusk': sc.tint((0.82, 0.72, 0.86))
    if time == 'night': sc.dim(0.6, '161438')
    if time == 'gold': sc.tint((1.06, 0.97, 0.82))
    if time == 'overcast': sc.tint((0.86, 0.88, 0.9))
    return sc

def place_forest(sc, time='day', seed=2):
    sc.sky(time); sc.rect(0, 0, sc.w, 60, H('1e3a2c') if time != 'day' else H('2c5240'))
    for k in range(7):                                                # trunks in the gloom
        x = 8 + k * 19 + (k * 7) % 5; sc.rect(x, 0, x + 5, 66, R('bark_dark', 1)); sc.rect(x, 0, x + 1, 66, R('bark_dark', 2))
    sc.treeline(30, (R('leaf_dark', 1), R('leaf_dark', 2)), seed, n=7, r=(12, 18))
    sc.ground(64, R('grass_forest', 3)); sc.ell(70, 84, 50, 8, R('grass_forest', 4))
    for (x, y) in ((10, 70), (120, 74), (60, 96)): sc.poly([(x, y), (x + 6, y - 7), (x + 12, y)], R('leaf', 2))   # ferns
    if time == 'dusk': sc.tint((0.75, 0.68, 0.85))
    if time == 'night': sc.dim(0.62, '161438')
    return sc

def place_swamp(sc, time='dusk', seed=3):
    sc.sky(time); sc.hills(44, 4, R('grass_swamp', 2), seed, 0.6)
    sc.ground(56, R('water_swamp', 2)); sc.rect(0, 56, sc.w, 57, R('water_swamp', 3))
    for (x0, x1, y) in ((0, 40, 70), (80, 134, 82)): sc.ell((x0 + x1) / 2, y, (x1 - x0) / 2, 5, R('grass_swamp', 3))
    for k in range(9):                                                # reeds
        x = 4 + k * 15; hh = 14 + (k * 5) % 9; sc.line(x, 72 - hh, x, 72, R('reed', 2)); sc.line(x + 2, 74 - hh + 3, x + 2, 74, R('reed', 1))
        sc.rect(x - 1, 72 - hh, x + 2, 72 - hh + 4, R('reed', 3))
    if time == 'night': sc.dim(0.55, '161438')
    return sc

def place_snow(sc, time='overcast', seed=4):
    sc.sky(time); sc.hills(42, 6, H('b0bbc8'), seed, 0.7, H('ccd8e6')); sc.pines(54, (R('leaf_dark', 0), R('leaf_dark', 1)), seed, 9, (12, 20))
    sc.ground(54, R('snow', 5)); sc.ell(40, 78, 44, 6, R('snow', 6)); sc.ell(110, 92, 40, 5, R('snow', 4))
    if time == 'dusk': sc.tint((0.8, 0.75, 0.92))
    if time == 'night': sc.dim(0.55, '161438')
    return sc

def place_desert(sc, time='day', ground='desert', seed=5):
    sc.sky(time); sc.hills(46, 7, R(ground, 3), seed, 0.6, R(ground, 4)); sc.ground(58, R(ground, 4))
    sc.ell(30, 70, 40, 5, R(ground, 5)); sc.ell(110, 86, 44, 5, R(ground, 3))
    if time == 'dusk': sc.tint((0.85, 0.72, 0.82))
    if time == 'gold': sc.tint((1.05, 0.92, 0.78))
    if time == 'night': sc.dim(0.6, '161438')
    return sc

def place_room(sc, wall='wood_dark', floor=None, light=(30, 10), lamp=True, dark=0.0):
    """Inside: a plank wall, a table edge across the bottom, a lamp."""
    sc.rect(0, 0, sc.w, CH, R(wall, 1))
    for x in range(0, sc.w, 11): sc.rect(x, 0, x + 1, 70, R(wall, 0))
    sc.rect(0, 70, sc.w, CH, R('wood', 2)); sc.rect(0, 70, sc.w, 72, R('wood', 4)); sc.rect(0, 72, sc.w, 73, R('wood', 1))
    for y in (80, 91): sc.rect(0, y, sc.w, y + 1, R('wood', 1))
    if lamp:
        lx, ly = light; sc.pool(lx, ly + 10, 60, H('ffc884'), 0.35, 3); sc.rect(lx - 1, 0, lx, ly - 4, R('iron', 1))
        sc.poly([(lx - 6, ly + 2), (lx + 5, ly + 2), (lx + 3, ly - 4), (lx - 4, ly - 4)], R('brass', 2)); sc.ell(lx - 0.5, ly + 4, 3, 2, H('ffdcaa'))
    if dark: sc.dim(dark, '141019')
    return sc


# ================================================================ motifs many pictures share
def table_top(sc, y=70, wood='wood', back='ui_walnut', lamp=None, dark=0.0):
    """A table seen across, a dark room behind it, a lamp or candle as the key light."""
    sc.rect(0, 0, sc.w, y, R(back, 1)); sc.rect(0, y - 26, sc.w, y, R(back, 2))
    sc.rect(0, y, sc.w, CH, R(wood, 2)); sc.rect(0, y, sc.w, y + 2, R(wood, 4)); sc.rect(0, y + 2, sc.w, y + 3, R(wood, 1))
    for yy in (y + 12, y + 22): sc.rect(0, yy, sc.w, yy + 1, R(wood, 1))
    if lamp: sc.pool(lamp[0], lamp[1], lamp[2] if len(lamp) > 2 else 50, H('ffc884'), 0.3, 3)
    if dark: sc.dim(dark, '141019')
    return sc

def candle(sc, x, y, h=10, flame_col='fire'):
    """A candle standing on y, lit: a soft pool, a wax stick, a small flame."""
    sc.pool(x, y - h - 3, 26, H('ffd08a'), 0.28, 2)
    sc.rect(x - 2, y - h, x + 2, y, R('cloth_white', 2)); sc.rect(x - 2, y - h, x - 1, y, R('cloth_white', 3)); sc.rect(x - 2, y - h, x + 2, y - h + 1, R('cloth_white', 3))
    flame(sc, x, y - h, 4, 6, flame_col)

def orb(sc, x, y, r=3, ramp='magic_blue'):
    """A spirit orb (the game's spirit blue): a ring of light, a bright core."""
    sc.pool(x, y, r * 3.5, R(ramp, 2), 0.3, 2)
    sc.ell(x, y, r, r, R(ramp, 2)); sc.ell(x - 0.5, y - 0.5, r * 0.6, r * 0.6, R(ramp, 3)); sc.px(x - 1, y - 1, R(ramp, 4))

def beam(sc, x0, y0, x1, y1, w, cols):
    """A shaft or column of light from (x0, y0) to (x1, y1), w wide: an outer and an inner tone and a white-hot core line."""
    d = np.array([x1 - x0, y1 - y0], float); L = np.linalg.norm(d) or 1; nrm = np.array([-d[1], d[0]]) / L
    for k, c in enumerate(cols):
        ww = w * (1 - k / len(cols)) / 2
        pts = [(x0 + nrm[0] * ww, y0 + nrm[1] * ww), (x1 + nrm[0] * ww, y1 + nrm[1] * ww), (x1 - nrm[0] * ww, y1 - nrm[1] * ww), (x0 - nrm[0] * ww, y0 - nrm[1] * ww)]
        sc.poly(pts, H(c) if isinstance(c, str) else c)

def ribbon(sc, pts, cols, w=2):
    """A ribbon of light along a curve: two tones, the lighter on top."""
    sc.curve(pts, H(cols[0]) if isinstance(cols[0], str) else cols[0], w + 1)
    sc.curve([(x, y - 0.5) for x, y in pts], H(cols[1]) if isinstance(cols[1], str) else cols[1], max(1, w - 1))

def stars4(sc, pts, col='fff2dc'):
    for (x, y) in pts:
        sc.px(x, y, H('ffffff')); [sc.px(x + dx, y + dy, H(col)) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))]

def lane_glow(sc, ys, col, k=0.3):
    for (y0, y1) in ys:
        m = (sc.yy >= y0) & (sc.yy < y1); sc.rgb[m] = sc.rgb[m] * (1 - k) + H(col) * k

def card_flat(sc, x, y, w=22, h=30, face='7a9ab2', glow=None, back=False):
    return card_shape(sc, x, y, w, h, 'back' if back else face, glow)

def star_sprite(sc, sp, x, y, frame=0, form=0, flip=False, rim='fff2dc', tint=None):
    """The picture's main creature, small at its own size: a one-pixel rim of light round it so it reads at a glance."""
    m = sprite_mask(sc, sp, x, y, frame, form, flip); sc.rgb[edge_of(m) & ~m & (sc.yy < y - 1)] = H(rim)
    sc.sprite(sp, x, y, frame, form, flip, tint=tint); return m

def goblin(sc, x, y, frame=0, flip=True, who='foe_goblin'):
    return sc.sprite(who, x, y, frame, 0, flip)

# ================================================================ the pictures (briefs, section G)
@pic('spark')
def _(sc):
    place_meadow(sc, 'dusk', seed=11)
    sc.sprite('thistle_boar', 88, 84, 8, 0, flip=True)                  # the rival boar flinches, bristles up
    glove(sc, 20, 100, 'point')
    pts = zigzag(33, 77, 68, 74, 4, 2, 3); sc.pool(50, 75, 40, H('ffe0a1'), 0.4, 3); bolt(sc, pts, 'fff2dc', 'ffd04a')
    motes(sc, [(70, 72), (72, 76), (69, 70)], 'magic_gold', True)
    return (60, 72)

@pic('firebolt')
def _(sc):
    place_meadow(sc, 'dusk', seed=12)
    for (x, c) in ((70, 'cloth_red'), (104, 'cloth_brown')):         # the camp's tents and palisade
        sc.poly([(x - 14, 64), (x, 40), (x + 14, 64)], R(c, 2)); sc.poly([(x, 40), (x + 14, 64), (x + 3, 64)], R(c, 1)); sc.poly([(x - 3, 64), (x, 52), (x + 3, 64)], R('ink', 2))
    for x in range(0, 50, 5): sc.poly([(x, 66), (x + 2, 46 + (x * 7) % 5), (x + 4, 66)], R('wood', 2 + (x // 5) % 2))
    sc.sprite('foe_goblin', 100, 90, 0, 0, flip=True)
    sc.rect(84, 66, 95, 88, R('wood', 2)); sc.rect(84, 66, 86, 88, R('wood', 3)); sc.rect(84, 66, 95, 67, R('wood', 4)); sc.rect(89, 66, 90, 88, R('wood', 1))   # his raised shield
    glove(sc, 14, 100, 'point')
    sc.pool(60, 72, 46, H('ffb466'), 0.45, 3)
    for k in range(5): sc.px(28 + k * 6, 82 - k * 2, R('ash', 3))     # smoke behind
    sc.poly([(30, 82), (74, 72), (82, 74), (76, 79)], R('fire', 2)); sc.poly([(42, 80), (76, 73), (80, 75), (75, 78)], R('fire', 3)); sc.poly([(58, 77), (77, 74), (79, 76)], R('fire', 5))
    motes(sc, [(84, 70), (86, 76), (82, 80), (88, 73)], 'fire', True)
    return (76, 74)

@pic('mend')
def _(sc):
    place_room(sc, light=(24, 12))
    sc.rect(96, 46, 106, 70, R('cloth_white', 2)); sc.ell(101, 46, 5, 2, R('cloth_white', 3))          # spools and an ink pot on the bench
    sc.ell(114, 66, 6, 4, R('ink', 1)); sc.rect(110, 60, 118, 66, R('ink', 1)); sc.rect(111, 58, 117, 60, R('ink', 2))
    sc.sprite('burrow_fox', 60, 88, 0, 0)
    sc.rect(60, 78, 70, 82, R('cloth_white', 3)); sc.rect(60, 80, 70, 81, R('cloth_white', 2))         # the bandage round its foreleg
    glove(sc, 78, 100, 'palm', flip=True)
    motes(sc, [(64, 70), (68, 64), (62, 58)], 'magic_green', True)
    return (62, 76)

@pic('ward')
def _(sc):
    place_snow(sc, 'overcast', seed=13)
    sc.sprite('snow_hare', 62, 86, 6, 0)
    dome(sc, 62, 88, 24, 22)
    ring(sc, 74, 68, 3, 2, H('d0deff')); sc.ell(78, 62, 2.5, 2.5, R('ice', 4)); sc.px(77, 61, H('ffffff'))   # the hailstone bouncing off
    motes(sc, [(20, 20), (40, 34), (100, 12), (112, 40), (8, 50)], 'snow')
    return (62, 72)

@pic('fireball')
def _(sc):
    place_ring_high(sc, 'dusk')
    cx, cy = 62, 52
    sc.pool(cx, cy, 64, H('ffb466'), 0.5, 3, 40)
    ring(sc, cx, cy, 34, 16, R('fire', 3), 2); ring(sc, cx, cy, 28, 13, R('fire', 2))
    sc.ell(cx, cy, 13, 12, R('fire', 2)); sc.ell(cx - 1, cy - 1, 9, 8, R('fire', 3)); sc.ell(cx - 2, cy - 2, 5, 5, R('fire', 4)); sc.ell(cx - 3, cy - 3, 2, 2, R('fire', 5))
    puff(sc, cx + 2, cy - 18, 8, ('36323e', '23202b'), 4)
    motes(sc, scatter_pts(20, 30, 104, 76, 12, 5), 'fire')
    return (cx, cy)

@pic('war_drum', 'utility')
def _(sc):
    place_ring(sc, 'dusk')
    sc.ell(62, 92, 30, 6, R('sand', 1))
    sc.rect(36, 58, 88, 92, R('wood', 2)); sc.rect(36, 58, 40, 92, R('wood', 3)); sc.rect(84, 58, 88, 92, R('wood', 1))      # the drum's shell
    for x in range(42, 84, 8): sc.line(x, 62, x + 4, 88, R('leather', 1))                                          # its lacing
    sc.ell(62, 58, 26, 7, R('fur_cream', 2)); sc.ell(60, 57, 20, 5, R('fur_cream', 3))
    for k, r in enumerate((32, 42, 52)): ring(sc, 62, 58, r, r * 0.3, H(['ffdcaa', 'ffc884', 'ffb466'][k]))   # rings of sound
    glove(sc, 30, 100, 'fist'); glove(sc, 96, 100, 'fist', flip=True)
    sc.line(36, 84, 50, 60, R('wood', 1), 2); sc.ell(52, 57, 3, 2, R('cloth_white', 3))
    sc.line(90, 84, 74, 60, R('wood', 1), 2); sc.ell(72, 57, 3, 2, R('cloth_white', 3))
    return (62, 58)

@pic('snap_trap', 'trap')
def _(sc):
    place_ring(sc, 'dusk'); sc.dim(0.15, '161438')
    sc.poly([(0, 100), (0, 76), (124, 64), (124, 100)], R('sand', 2))                                 # a long shadow over it, evening light
    sc.ell(62, 86, 42, 8, R('sand', 1))
    for s_ in (-1, 1):                                                                             # the iron jaws, open, half in the sand
        cx = 62 + s_ * 18
        outer = ell_mask(sc.w, sc.h, cx, 86, 22, 16) & (sc.yy <= 86); inner = ell_mask(sc.w, sc.h, cx, 86, 18, 12) & (sc.yy <= 86)
        jaw = outer & ~inner; sc.rgb[jaw] = R('iron', 2); sc.rgb[jaw & (sc.yy < 76) & (sc.xx * s_ < cx * s_)] = R('iron', 4)
        for k in range(6):
            t = math.pi * (0.15 + k * 0.14); tx, ty = cx + math.cos(t) * -s_ * 18, 86 - math.sin(t) * 12
            sc.poly([(tx - 1.5, ty), (tx + 1.5, ty), (tx + (62 - tx) * 0.12, ty + 4)], R('iron', 4))
        sc.rgb[edge_of(jaw) & ~jaw & ~inner] = R('iron', 0)
    sc.ell(62, 86, 8, 3, R('iron', 3)); sc.ell(62, 85, 5, 2, R('rust', 3))                          # the trigger plate
    sc.poly([(78, 40), (88, 36), (92, 40), (84, 45)], R('leaf_autumn', 3)); sc.line(78, 41, 92, 39, R('leaf_autumn', 1))   # a leaf drifting down onto it
    return (62, 80)

@pic('banner', 'gear')
def _(sc):
    place_meadow(sc, 'day', seed=14)
    sc.sprite('pasture_ram', 64, 88, 2, 0)
    sc.line(58, 70, 56, 30, R('wood', 1), 2)                           # the pole, strapped to its back
    sc.poly([(57, 31), (84, 34), (78, 41), (86, 48), (57, 46)], R('cloth_blue', 2)); sc.poly([(57, 31), (84, 34), (80, 37), (57, 35)], R('cloth_blue', 3))
    sc.ell(67, 40, 3, 3, R('gold', 3))
    sc.sprite('meadow_hopper', 28, 92, 3, 0); sc.sprite('burrow_fox', 100, 94, 3, 0)
    return (66, 46)

@pic('fog', 'field')
def _(sc):
    place_ring(sc, 'day', ox=236)
    sc.sprite('moss_wolf', 34, 70, 0, 0); sc.sprite('thistle_boar', 104, 76, 0, 0, flip=True)
    sc.dim(0.45, 'adabb4')
    for (x, y, r) in ((20, 60, 16), (60, 50, 20), (110, 58, 18), (40, 86, 22), (96, 90, 24)): puff(sc, x, y, r, ('c0c0c5', 'adabb4'), x)
    for k in range(8): sc.line(70 + k * 2, 20 + k, 50 - k * 3, 90, H('fee5b9'))   # a spell's beam scattering in it
    return (67, 55)

@pic('venom')
def _(sc):
    place_swamp(sc, 'dusk', seed=21); sc.dim(0.25, '0f7674')
    sc.poly([(20, 52), (78, 44), (80, 47), (22, 55)], R('bark_pale', 2)); sc.poly([(20, 52), (78, 44), (79, 45), (21, 53)], R('bark_pale', 3))   # the hollow thorn dart, in flight
    sc.poly([(78, 44), (90, 44), (80, 48)], R('bark_pale', 1))
    for k, (x, y) in enumerate(((14, 54), (8, 58), (2, 56))): puff(sc, x, y, 5 - k, ('7a4c9c', '4f2d75'), k + 3)   # a curl of vapour behind it
    sc.pool(92, 46, 18, H('68dc88'), 0.35, 2); sc.ell(93, 47, 3.5, 4, R('magic_green', 2)); sc.ell(92, 46, 2, 2.5, R('magic_green', 3)); sc.px(91, 45, R('magic_green', 4))
    return (88, 46)

@pic('whet')
def _(sc):
    place_meadow(sc, 'dusk', seed=22)
    for x in range(0, 60, 12): sc.rect(x, 54, x + 2, 72, R('wood', 1))                                  # a fence and hay
    sc.rect(0, 58, 60, 60, R('wood', 2)); sc.ell(110, 66, 18, 9, R('straw', 2)); sc.ell(107, 63, 14, 6, R('straw', 3))
    sc.sprite('harvest_boar', 66, 88, 0, 0, flip=True)
    sc.pool(48, 74, 22, H('fff2dc'), 0.35, 2)
    glove(sc, 14, 98, 'fist', up=True)
    sc.poly([(30, 70), (46, 66), (48, 70), (32, 74)], R('stone', 3)); sc.poly([(30, 70), (46, 66), (46, 67), (30, 71)], R('stone', 5))   # the whetstone along the tusk
    sc.line(46, 72, 52, 70, H('fff2dc')); motes(sc, [(50, 66), (53, 68), (47, 64)], 'fire', True)
    return (52, 74)

@pic('quicken')
def _(sc):
    place_desert(sc, 'noon', 'grass_steppe', 23)
    sc.line(14, 86, 64, 96, R('grass_steppe', 0)); sc.line(14, 87, 64, 97, R('grass_steppe', 6))        # the start line scratched in the dirt
    for k in range(3): sc.sprite('steppe_runner', 46 + k * 10, 86, 3, 0, shadow=False, tint=(0.75, 0.85, 1.0) if k < 2 else None)   # two faint afterimages, then the runner
    for k in range(6): sc.line(8 + k * 3, 60 + k * 4, 34 + k * 3, 60 + k * 4, H('7beed9'))
    puff(sc, 30, 88, 7, ('d6c39b', 'b3a56a'), 2)
    return (68, 72)

@pic('recall')
def _(sc):
    place_ring(sc, 'gold')
    card_shape(sc, 58, 50, 22, 32, 'blank', glow='light_warm')
    sc.pool(69, 66, 40, H('ffdcaa'), 0.35, 3)
    sc.sprite('bramble_hen', 52, 86, 0, 0, tint=(1.1, 1.0, 0.85))
    motes(sc, [(58, 76), (62, 72), (66, 68), (64, 62), (60, 80)], 'light_warm', True)
    glove(sc, 86, 100, 'fist', flip=True, up=True)
    return (66, 66)

@pic('kindle', 'utility')
def _(sc):
    table_top(sc, 66, dark=0.15)
    sc.rect(96, 50, 108, 68, R('wood_light', 2)); sc.rect(96, 50, 98, 68, R('wood_light', 3)); sc.ell(102, 50, 6, 2, R('straw', 3))   # a mug
    for k in range(4): sc.ell(22, 70 - k * 2, 6, 2, R('gold', 3 - (k % 2))); sc.ell(22, 69 - k * 2, 6, 1, R('gold', 4))          # a coin stack
    card_shape(sc, 52, 70, 22, 14, 'back')
    sc.pool(63, 58, 36, H('84bffb'), 0.4, 3)
    for k, (w, h) in enumerate(((10, 18), (7, 13), (4, 8))): flame(sc, 63, 70, w, h, 'magic_blue')
    glove(sc, 34, 92, 'palm'); glove(sc, 92, 92, 'palm')
    return (63, 60)

@pic('dart')
def _(sc):
    place_ring(sc, 'day', ox=420)
    sc.rect(70, 6, 112, 52, R('cloth_red', 2)); sc.rect(70, 6, 112, 8, R('cloth_red', 3)); sc.line(70, 6, 112, 6, R('wood', 1), 2)     # the rival's banner
    for k, c in enumerate(('cloth_white', 'cloth_red', 'cloth_white', 'gold')): sc.ell(91, 29, 16 - k * 4, 16 - k * 4, R(c, 3 if c != 'cloth_red' else 1))
    sc.line(40, 50, 89, 30, R('wood', 1), 1); sc.line(40, 51, 89, 31, R('wood', 3)); sc.poly([(36, 48), (42, 50), (36, 54)], R('cloth_white', 2))   # the bolt in the bullseye
    for k in range(3): sc.line(20 - k * 4, 58 + k * 3, 34 - k * 4, 53 + k * 3, H('fbf1df'))
    stars4(sc, [(93, 24), (86, 34)])
    return (89, 30)

@pic('snare')
def _(sc):
    place_desert(sc, 'noon', 'clay', 24)
    for (x0, y0, x1, y1) in ((10, 70, 30, 82), (70, 64, 96, 74), (40, 90, 60, 96)): sc.line(x0, y0, x1, y1, R('clay', 1))   # cracks in the clay
    sc.sprite('laughing_hyena', 64, 86, 7, 0, flip=True)
    ring(sc, 52, 84, 10, 3, H('ffc884'), 2); ring(sc, 52, 84, 10, 3, H('ffdcaa')); sc.curve([(42, 84), (30, 76), (16, 80), (4, 72)], H('ffc884'), 2)
    puff(sc, 46, 90, 6, ('d8965b', 'c8763c'), 7)
    return (56, 78)

@pic('bark')
def _(sc):
    place_meadow(sc, 'day', seed=25)
    st = sc.sprite('pasture_ram', 62, 88, 0, 0)
    for (x, y) in ((52, 66), (60, 63), (68, 65), (56, 71), (66, 71)):
        sc.poly([(x - 4, y + 2), (x - 2, y - 3), (x + 4, y - 3), (x + 5, y + 2)], R('bark', 2)); sc.line(x - 2, y - 3, x + 4, y - 3, R('bark', 4)); sc.px(x, y, R('bark', 1))
    for (x, y) in ((48, 66), (74, 64), (62, 60)): sc.px(x, y, R('magic_green', 3)); sc.px(x + 1, y - 1, R('leaf', 4))
    return (62, 68)

@pic('tonic')
def _(sc):
    table_top(sc, 76, back='wood_dark')
    for k, c in enumerate(('magic_green', 'berry', 'magic_teal', 'cloth_yellow')):                      # bottles behind the bar
        x = 10 + k * 13; sc.rect(x, 30, x + 8, 48, R(c, 1)); sc.rect(x + 2, 25, x + 6, 30, R(c, 1)); sc.rect(x, 30, x + 2, 48, R(c, 2))
    sc.rect(0, 48, 64, 50, R('wood', 3))
    sc.rect(96, 8, 124, 40, H('fee5b9')); sc.rect(109, 8, 111, 40, R('wood_dark', 1)); sc.rect(96, 23, 124, 25, R('wood_dark', 1))   # the window, the light from the right
    sc.pool(100, 46, 40, H('ffdcaa'), 0.3, 3)
    sc.ell(84, 56, 8, 10, R('magic_red', 2)); sc.ell(86, 53, 4, 6, R('fire', 4)); sc.rect(81, 40, 87, 47, R('magic_red', 1)); sc.rect(81, 37, 87, 40, R('wood', 3))
    motes(sc, [(82, 58), (86, 52), (84, 48)], 'light_warm')
    glove(sc, 64, 100, 'fist', up=True)
    return (84, 54)

@pic('insight', 'utility')
def _(sc):
    table_top(sc, 70, back='ui_walnut', dark=0.25)
    sc.poly([(30, 70), (62, 64), (94, 70), (62, 74)], R('ui_paper', 3)); sc.poly([(30, 70), (62, 74), (62, 76), (30, 72)], R('ui_paper', 1)); sc.line(62, 64, 62, 74, R('ui_paper', 1))   # the open book on its lectern
    for k in range(4): sc.line(36 + k * 0, 68 - 0, 56, 66 + k * 2, R('ui_paper', 1)) if False else None
    sc.pool(62, 52, 44, H('ffd08a'), 0.35, 3)
    card_shape(sc, 50, 34, 14, 20, 'back', glow='light_warm'); card_shape(sc, 68, 24, 14, 20, 'back', glow='light_warm')
    motes(sc, [(58, 60), (66, 58), (72, 48), (52, 56)], 'light_warm', True)
    candle(sc, 106, 68)
    glove(sc, 98, 40, 'palm', flip=True) if False else glove(sc, 104, 100, 'palm')
    return (66, 44)

@pic('spikes', 'utility')
def _(sc):
    place_ring(sc, 'noon')
    sc.ell(62, 78, 48, 14, R('dirt', 1)); sc.ell(62, 80, 42, 10, R('ink', 2))                             # the pit, deep shadow inside
    for k in range(7): x = 26 + k * 12; sc.poly([(x - 2, 84), (x, 66 + (k % 2) * 4), (x + 2, 84)], R('wood_light', 2)); sc.px(x, 66 + (k % 2) * 4, R('wood_light', 4))
    sc.poly([(14, 74), (70, 68), (78, 82), (20, 88)], R('straw', 2))                                       # the reed mat half over it
    for k in range(6): sc.line(16 + k * 10, 74 - k, 22 + k * 10, 88 - k, R('straw', 1))
    sc.poly([(48, 76), (51, 66), (54, 76)], R('wood_light', 3))                                             # one tip poking through
    return (60, 76)

@pic('focus', 'utility')
def _(sc):
    table_top(sc, 74, dark=0.45)
    for k in range(3): sc.rect(10 + k * 10, 60, 14 + k * 10, 74, R('iron', 2))                            # tools
    beam(sc, 0, 20, 62, 50, 6, ('ffe0a1', 'fff2dc'))
    sc.rect(56, 64, 68, 74, R('brass', 2)); sc.rect(56, 64, 68, 65, R('brass', 4))
    sc.pool(62, 50, 40, H('c599fb'), 0.4, 3)
    sc.poly([(62, 36), (70, 48), (62, 64), (54, 48)], R('crystal_violet', 2)); sc.poly([(62, 36), (62, 64), (54, 48)], R('crystal_violet', 3)); sc.poly([(62, 36), (58, 46), (62, 50)], R('crystal_violet', 4))
    for k in range(4): sc.line(70, 48, 120, 30 + k * 12, H(['dbb7fd', 'c599fb', 'b07cff', '7c54c9'][k]))
    return (62, 50)

@pic('cull')
def _(sc):
    place_swamp(sc, 'dusk', seed=26); sc.dim(0.2, '161438')
    sc.sprite('mire_slime', 50, 74, 0, 0, tint=(0.8, 0.8, 0.9))
    card_shape(sc, 70, 62, 18, 26, 'blank', glow='light_warm'); sc.pool(79, 75, 30, H('ffc884'), 0.3, 2)
    motes(sc, [(58, 66), (62, 64), (66, 68), (60, 70), (68, 64)], 'magic_gold')
    glove(sc, 104, 100, 'fist', flip=True, up=True)
    return (62, 70)

@pic('wither')
def _(sc):
    place_meadow(sc, 'overcast', seed=27)
    sc.sprite('thistle_boar', 62, 86, 8, 0, flip=True, tint=(0.8, 0.8, 0.82))
    for (x, y) in scatter_pts(20, 10, 110, 80, 40, 9): sc.px(x, y, R('neutral', 5))
    for (x, y) in scatter_pts(40, 40, 90, 70, 18, 10): sc.px(x, y, R('neutral', 6))
    return (62, 70)

@pic('gust')
def _(sc):
    place_meadow(sc, 'day', seed=28)
    for k in range(6): y = 24 + k * 9; sc.curve([(0, y), (40, y - 4), (80, y + 2), (100, y - 2)], H('f9f3ea'))
    sc.sprite('meadow_hopper', 62, 62, 8, 0, flip=True, shadow=False); sc.shadow(62, 90, 10, 2)
    card_shape(sc, 96, 34, 18, 26, 'blank', glow='light_warm')
    sc.poly([(30, 40), (36, 38), (34, 42)], R('cloth_white', 3)); sc.poly([(80, 70), (85, 66), (86, 70)], R('leaf', 3)); sc.poly([(20, 64), (25, 61), (25, 65)], R('leaf', 4))
    return (70, 54)

@pic('fury')
def _(sc):
    place_forest(sc, 'dusk', seed=29); sc.dim(0.3, '161438')
    m = sprite_mask(sc, 'elder_bear', 62, 88, 6, 0); sc.pool(62, 70, 46, H('f6a63a'), 0.35, 3)
    aura(sc, m, ['f6a63a', 'e26a26', 'b0351f'], 3)
    sc.sprite('elder_bear', 62, 88, 6, 0, shadow=True)
    return (62, 66)

@pic('wellspring', 'utility')
def _(sc):
    sc.sky('dark'); sc.rect(0, 0, sc.w, CH, R('moss_fungal', 1)); sc.ell(62, 30, 70, 40, R('basalt', 1))
    for (x, y, r) in ((20, 76, 16), (100, 78, 18), (44, 90, 12), (82, 92, 14)): sc.ell(x, y, r, r * 0.6, R('stone', 2)); sc.ell(x - 2, y - 2, r * 0.7, r * 0.4, R('leaf', 2))
    sc.pool(62, 70, 50, H('7ae8d8'), 0.4, 3)
    sc.ell(62, 76, 18, 6, R('water_teal', 3)); sc.ell(62, 74, 10, 3, R('magic_teal', 3)); sc.ell(62, 72, 4, 4, R('magic_teal', 4))
    for k in range(5): sc.px(56 + k * 3, 66 - k % 2 * 3, R('magic_teal', 4))
    for (x, y) in ((8, 50), (116, 52)): sc.poly([(x, y + 20), (x + 6, y), (x + 12, y + 20)], R('leaf', 2))
    return (62, 72)

@pic('spring', 'utility')
def _(sc):
    sc.sky('dusk'); sc.pines(44, (R('leaf_dark', 0), R('leaf_dark', 1)), 30, 8, (16, 24)); sc.ground(44, R('stone', 2))
    sc.ell(62, 76, 54, 18, R('stone', 3)); sc.ell(62, 76, 48, 14, R('water_teal', 3)); sc.pool(62, 76, 52, H('ffc884'), 0.3, 2)
    sc.sprite('shore_seal', 46, 80, 11, 0, shadow=False); sc.sprite('bog_toad', 82, 82, 11, 0, shadow=False)
    sc.ell(62, 86, 46, 6, R('water_teal', 2))
    for k in range(5): puff(sc, 30 + k * 16, 58 - (k % 2) * 4, 4, ('e6e0d2', 'b3ada1'), k + 30)
    return (62, 72)

@pic('lantern', 'utility')
def _(sc):
    table_top(sc, 72, back='cloth_navy', dark=0.35)
    for k in range(3): sc.poly([(10 + k * 34, 74), (30 + k * 34, 72), (40 + k * 34, 76), (20 + k * 34, 80)], R('ui_paper', 3 - k % 2))   # open books
    sc.line(62, 0, 62, 26, R('iron', 1))
    sc.pool(62, 40, 64, H('ffd08a'), 0.45, 3)
    sc.rect(54, 26, 70, 46, R('brass', 1)); sc.rect(56, 28, 68, 44, H('ffdcaa')); sc.rect(61, 28, 63, 44, R('brass', 2)); sc.rect(52, 24, 72, 27, R('brass', 3)); sc.rect(54, 46, 70, 48, R('brass', 2))
    card_shape(sc, 74, 72, 14, 18, '6ea2c9')
    return (62, 40)

@pic('bulwark', 'utility')
def _(sc):
    place_ring(sc, 'day')
    for k in range(5):
        x = 14 + k * 22; y = 50 + k * 3
        sc.rect(x, y, x + 18, y + 36, R('wood', 2)); sc.rect(x, y, x + 3, y + 36, R('wood', 3)); sc.rect(x, y, x + 18, y + 2, R('iron', 4)); sc.rect(x, y + 34, x + 18, y + 36, R('iron', 2))
        sc.ell(x + 9, y + 18, 4, 4, R('iron', 3)); sc.px(x + 8, y + 17, R('iron', 5))
    sc.line(80, 30, 66, 54, R('wood', 1)); sc.poly([(64, 57), (68, 52), (69, 56)], R('iron', 3)); stars4(sc, [(66, 56)])   # a goblin arrow glancing off
    return (62, 60)

@pic('storm')
def _(sc):
    place_ring(sc, 'day')
    right = sc.xx >= 62; sc.rgb[right] = sc.rgb[right] * 0.66 + H('535a85') * 0.12             # the rival's half under the cloud, ours still in sun
    sc.rect(61, 27, 62, CH, R('sand', 7))
    puff(sc, 96, 12, 24, ('4d4b56', '33313c'), 31); puff(sc, 70, 6, 14, ('4d4b56', '33313c'), 32)
    for (x, y, sp) in ((92, 66, 'meadow_hopper'), (98, 96, 'burrow_fox')): sc.sprite(sp, x, y, 8, 0, flip=True)
    for (x, y) in scatter_pts(64, 24, 124, 98, 40, 11): sc.line(x, y, x - 1, y + 3, R('ice', 4)); sc.px(x - 1, y + 3, H('ffffff'))
    return (92, 56)

@pic('frenzy')
def _(sc):
    place_forest(sc, 'day', seed=32)
    sc.sprite('fern_raptor', 58, 88, 7, 0)
    for k, (a, b) in enumerate((((76, 46), (100, 80)), ((100, 46), (76, 80)))):
        sc.line(a[0], a[1], b[0], b[1], H('fff2dc'), 2); sc.line(a[0] + 1, a[1] + 2, b[0] + 1, b[1] + 2, H('f6a63a'))
    return (80, 62)

@pic('feast')
def _(sc):
    table_top(sc, 58, back='wood_dark', lamp=(30, 10, 60))
    for x in (20, 100): sc.line(x, 0, x, 8, R('iron', 1)); sc.ell(x, 10, 5, 3, H('ffc884'))
    sc.ell(30, 66, 14, 6, R('wheat', 3)); sc.ell(28, 64, 10, 4, R('wheat', 4))                           # bread
    sc.ell(66, 68, 14, 6, R('cloth_orange', 2)); sc.ell(66, 66, 12, 4, R('copper', 3))                    # a pumpkin pie
    sc.poly([(90, 70), (104, 62), (106, 72)], R('cloth_yellow', 3)); sc.poly([(90, 70), (104, 62), (99, 66)], R('cloth_yellow', 4))  # cheese
    for (x, y) in ((50, 76), (54, 78), (52, 74), (112, 76), (116, 78)): sc.ell(x, y, 2, 2, R('berry', 2))
    glove(sc, 70, 100, 'palm')
    return (62, 66)

@pic('study', 'utility')
def _(sc):
    table_top(sc, 74, dark=0.5)
    sc.rect(70, 8, 118, 44, R('wood', 1)); sc.rect(72, 10, 116, 42, R('cork', 2) if False else R('wood_light', 1))    # a board above the desk, three cards pinned
    for k in range(3): card_shape(sc, 76 + k * 14, 16, 10, 14, ['6ea2c9', '72ab47', 'd8783a'][k]); sc.px(81 + k * 14, 15, R('cloth_red', 2))
    for k in range(4): sc.poly([(6 + k * 16, 76 - k), (24 + k * 16, 74 - k), (28 + k * 16, 80 - k), (10 + k * 16, 82 - k)], R('ui_paper', 3 - k % 2))
    sc.rect(96, 62, 106, 76, R('wood_light', 2)); sc.ell(101, 62, 5, 2, R('wood_light', 1))                   # a mug gone cold
    candle(sc, 54, 76, 5)
    return (60, 54)

@pic('banish')
def _(sc):
    place_forest(sc, 'night', seed=33)
    beam(sc, 62, 0, 62, 92, 30, ('4f2d75', '7c54c9', 'b07cff', 'dbb7fd'))
    sc.sprite('gloom_bat', 62, 58, 8, 0, shadow=False, tint=(1.1, 0.95, 1.3))
    motes(sc, scatter_pts(50, 6, 76, 50, 14, 12), 'magic_violet', False)
    return (62, 52)

@pic('meteor')
def _(sc):
    place_ring(sc, 'night', ox=300); sc.sky('night') if False else None
    sc.rect(0, 0, sc.w, 18, H('161438')); [sc.px(x, y, H('cfedfb')) for (x, y) in ((10, 4), (40, 10), (70, 3), (118, 8))]
    sc.rect(92, 4, 104, 34, R('stone', 2)); sc.rect(92, 4, 94, 34, R('stone', 4)); sc.poly([(98, 4), (110, 8), (98, 12)], R('cloth_red', 2))   # the rival's banner tower
    sc.pool(80, 30, 60, H('ffb466'), 0.4, 3)
    sc.poly([(20, 2), (78, 26), (74, 30), (16, 6)], R('fire', 2)); sc.poly([(40, 10), (78, 26), (76, 28)], R('fire', 4))
    sc.ell(79, 28, 6, 6, R('fire', 3)); sc.ell(78, 27, 3, 3, R('fire', 5))
    for k in range(4): sc.shadow(30 + k * 24, 80, 8, 2, 0.5)
    return (78, 28)

@pic('zap')
def _(sc):
    place_forest(sc, 'night', seed=34)
    sc.poly([(84, 66), (100, 40), (116, 66)], R('cloth_brown', 2)); sc.poly([(100, 40), (116, 66), (104, 66)], R('cloth_brown', 1))
    goblin(sc, 80, 90, 8)
    sc.ell(74, 54, 5, 3, R('iron', 4)); sc.ell(74, 53, 4, 2, R('iron', 5))                                   # his tin helmet, hopping off
    glove(sc, 10, 98, 'point', up=True)
    sc.pool(50, 58, 40, H('ffe0a1'), 0.45, 3); bolt(sc, zigzag(24, 70, 70, 56, 5, 3, 5))
    card_shape(sc, 30, 34, 12, 16, 'back', glow='light_warm')
    return (60, 60)

@pic('cleanse')
def _(sc):
    place_room(sc, wall='wood_light', light=(100, 10))
    sc.rect(20, 60, 104, 72, R('stone', 4)); sc.rect(26, 62, 98, 70, R('stone', 2))                         # the back-room sink
    sc.sprite('capling', 62, 66, 0, 0, shadow=False)
    for (x, y) in ((56, 54), (66, 50), (60, 60)): sc.px(x, y, R('magic_violet', 2))
    sc.curve([(84, 20), (74, 30), (66, 44)], R('water', 6), 2); sc.curve([(85, 20), (75, 30), (67, 44)], R('foam', 1))
    for (x, y) in ((58, 46), (70, 48), (64, 56), (72, 54)): sc.px(x, y, R('foam', 1))
    glove(sc, 104, 34, 'fist', flip=True)
    return (64, 50)

@pic('bargain', 'utility')
def _(sc):
    sc.sky('night'); sc.rect(0, 0, 40, 100, R('stone_warm', 1)); sc.rect(84, 0, 124, 100, R('stone_warm', 1)); sc.ground(80, R('stone', 1))
    sc.line(30, 10, 30, 22, R('iron', 1)); sc.rect(26, 22, 34, 30, R('brass', 2)); sc.rect(28, 24, 32, 28, H('ffdcaa')); sc.pool(30, 26, 50, H('ffc884'), 0.4, 3)
    sc.rect(44, 70, 84, 84, R('wood', 2)); sc.rect(44, 70, 84, 72, R('wood', 3))                           # the crate-top table
    sc.sprite('foe_goblin_shaman', 74, 70, 11, 0, shadow=False)
    card_shape(sc, 54, 62, 12, 9, 'back')
    glove(sc, 20, 98, 'palm'); sc.ell(22, 82, 2, 2, R('magic_red', 3))
    return (64, 60)

@pic('spirit_tap', 'utility')
def _(sc):
    place_meadow(sc, 'dusk', seed=35)
    sc.sprite('clover_stag', 52, 88, 11, 0)
    orb(sc, 70, 50, 3); orb(sc, 82, 58, 3)
    sc.curve([(58, 52), (64, 48), (70, 50)], R('magic_blue', 3)); sc.curve([(62, 56), (74, 54), (82, 58)], R('magic_blue', 3))
    glove(sc, 96, 100, 'palm')
    return (70, 56)

@pic('siphon')
def _(sc):
    place_swamp(sc, 'night', seed=36)
    sc.sprite('mire_slime', 34, 82, 8, 0, flip=True)
    sc.pool(64, 60, 50, H('c599fb'), 0.35, 3)
    ribbon(sc, [(36, 72), (52, 56), (72, 66), (92, 52)], ('7c54c9', 'dbb7fd'), 2)
    glove(sc, 98, 100, 'palm')
    return (64, 60)

@pic('rally_cry')
def _(sc):
    place_ring(sc, 'day')
    for (x, y, sp) in ((40, 60, 'moss_wolf'), (66, 74, 'thistle_boar'), (92, 90, 'burrow_fox')): sc.sprite(sp, x, y, 3, 0)
    glove(sc, 8, 46, 'fist')
    sc.poly([(20, 32), (36, 26), (40, 36), (24, 38)], R('brass', 3)); sc.ell(40, 30, 4, 6, R('brass', 2)); sc.ell(40, 30, 2, 4, R('brass', 1))   # the curled horn
    for k in range(3): ring(sc, 44, 30, 6 + k * 6, 8 + k * 6, H('fee0b8'))
    return (50, 50)

@pic('stoneskin')
def _(sc):
    place_desert(sc, 'day', 'grass_steppe', 37)
    sc.ell(62, 86, 26, 6, R('stone', 3)); sc.ell(60, 84, 22, 4, R('stone', 4)); m = star_sprite(sc, 'prairie_pup', 62, 84, 11, 0)
    low = m & (sc.yy > 72); sc.rgb[low] = R('stone', 3); sc.rgb[low & (sc.xx < 62)] = R('stone', 4)
    sc.rgb[edge_of(low) & m & (sc.yy == 72)] = R('stone', 5)
    for (x, y) in ((58, 74), (66, 78), (60, 80)): sc.px(x, y, R('stone', 1))
    return (62, 70)

@pic('mass_mend')
def _(sc):
    place_ring(sc, 'dawn')
    for (x, y, sp) in ((30, 64, 'moss_wolf'), (62, 76, 'pasture_ram'), (96, 90, 'burrow_fox')): sc.sprite(sp, x, y, 0, 0)
    for (x, y) in scatter_pts(10, 4, 120, 92, 40, 13): sc.line(x, y, x, y + 2, R('magic_green', 3)); sc.px(x, y + 3, R('magic_gold', 3))
    return (62, 60)

@pic('offering', 'utility')
def _(sc):
    sc.sky('dark'); sc.rect(0, 0, sc.w, CH, R('stone_warm', 0)); sc.ground(74, R('stone_warm', 1))
    sc.rect(40, 62, 84, 80, R('stone', 3)); sc.rect(40, 62, 84, 64, R('stone', 4)); sc.rect(38, 80, 86, 84, R('stone', 2))
    for x in (34, 50, 74, 90): candle(sc, x, 64 if 40 < x < 84 else 82, 6)
    card_shape(sc, 54, 54, 16, 9, '8a8090')
    card_shape(sc, 48, 26, 12, 16, 'back', glow='light_warm'); card_shape(sc, 66, 22, 12, 16, 'back', glow='light_warm')
    orb(sc, 40, 40, 3); orb(sc, 86, 36, 3)
    return (62, 40)

@pic('dispel')
def _(sc):
    place_ring(sc, 'noon')
    glove(sc, 6, 96, 'palm')
    puff(sc, 40, 70, 9, ('36323e', '23202b'), 38); puff(sc, 66, 60, 8, ('4f4b56', '36323e'), 39); puff(sc, 90, 52, 6, ('6d6971', '4f4b56'), 40)
    for (x, y) in scatter_pts(70, 70, 120, 92, 16, 14): sc.px(x, y, R('straw', 2))                       # a snare's mat falling apart to dust
    sc.line(96, 80, 108, 86, R('straw', 1)); sc.line(100, 76, 112, 72, R('reed', 2))
    return (62, 62)

@pic('vengeance', 'trap')
def _(sc):
    table_top(sc, 66, dark=0.55)
    candle(sc, 100, 66, 8)
    card_shape(sc, 40, 70, 30, 18, 'back')
    sc.rect(66, 74, 78, 77, R('iron', 4)); sc.rect(62, 72, 66, 79, R('brass', 2)); sc.rect(56, 74, 62, 77, R('leather', 2)); sc.px(76, 75, R('iron', 5))   # a dagger's hilt under it
    return (60, 76)

@pic('thorn_mail', 'gear')
def _(sc):
    place_meadow(sc, 'day', grass='grass_autumn', hills=('8c8044', '796931'), trees=('a97b16', 'e0b43c'), seed=41)
    sc.sprite('harvest_boar', 56, 86, 0, 0)
    for x in range(42, 72, 5): sc.poly([(x, 68), (x + 2, 62), (x + 3, 68)], R('bark', 2)); sc.px(x + 2, 62, R('bark', 4))
    sc.rect(42, 68, 72, 72, R('leather', 2)); sc.rect(42, 68, 72, 69, R('leather', 3))
    goblin(sc, 98, 90, 7, who='foe_goblin_spear')
    sc.line(76, 66, 84, 72, R('wood', 2)); sc.line(72, 62, 76, 66, R('wood', 3)); stars4(sc, [(74, 66)])  # his stick, snapping
    return (60, 70)

@pic('full_moon', 'field')
def _(sc):
    place_ring(sc, 'night', ox=236)
    sc.rect(0, 0, sc.w, 14, H('161438'))
    sc.pool(67, 8, 70, H('d0deff'), 0.35, 3)
    sc.ell(67, 6, 16, 16, R('marble', 3)); sc.ell(64, 3, 6, 5, R('marble', 4)); sc.ell(72, 10, 4, 3, R('marble', 2)); sc.ell(60, 12, 3, 2, R('marble', 2))
    for (x, y, sp, fl) in ((28, 70, 'moss_wolf', False), (52, 88, 'burrow_fox', False), (90, 76, 'dust_jackal', True), (112, 92, 'snow_hare', True)): sc.sprite(sp, x, y, 11, 0, flip=fl)
    return (67, 20)

@pic('smite')
def _(sc):
    place_desert(sc, 'overcast', 'grass_steppe', 42); sc.rect(0, 0, sc.w, 30, H('4d4b56')); puff(sc, 62, 8, 30, ('535a85', '33313c'), 43)
    for x in (16, 104): sc.poly([(x - 12, 62), (x, 44), (x + 12, 62)], R('leather', 2))
    beam(sc, 62, 0, 62, 70, 20, ('c59503', 'ffd04a', 'ffe0a1', 'fff2dc'))
    sc.sprite('foe_marauder', 62, 92, 6, 0, flip=True)
    sc.ell(62, 70, 9, 4, R('iron', 3)); sc.ell(62, 69, 7, 2, R('iron', 5))
    motes(sc, scatter_pts(46, 56, 80, 76, 10, 15), 'magic_gold', True)
    return (62, 60)

@pic('chain')
def _(sc):
    place_ring_high(sc, 'night', 400, 120)
    pts = [(36, 26), (70, 50), (102, 76)]                                       # 0.92.2: spaced for the bigger table-model creatures
    for (x, y), sp in zip(pts, ('thistle_boar', 'moss_wolf', 'bog_toad')): sc.sprite(sp, x, y + 10, 8, 0, flip=True)
    sc.pool(60, 50, 60, H('fee5b9'), 0.35, 3)
    bolt(sc, zigzag(0, 6, 20, 18, 3, 2, 1) + zigzag(20, 18, 60, 42, 4, 3, 2)[1:] + zigzag(60, 42, 100, 68, 4, 3, 3)[1:], 'fff6d8', 'f3cf76')
    return (60, 46)

@pic('crescendo')
def _(sc):
    sc.sky('dark'); sc.rect(0, 70, sc.w, CH, R('wood', 1)); sc.rect(0, 70, sc.w, 72, R('wood', 3))
    beam(sc, 62, 0, 62, 70, 50, ('2b2536', '3a3346'))
    glove(sc, 62, 100, 'palm')
    for k, (x, y, r) in enumerate(((54, 70, 1), (70, 58, 2), (56, 44, 3))): orb(sc, x, y, r + 1, 'magic_gold')
    sc.pool(64, 26, 30, H('ffe0a1'), 0.5, 3); stars4(sc, [(64, 26), (58, 22), (72, 20), (66, 32), (60, 30)]); sc.ell(64, 26, 4, 4, R('magic_gold', 4))
    return (62, 46)

@pic('execute')
def _(sc):
    table_top(sc, 60, dark=0.6); sc.pool(62, 40, 46, H('ffdcaa'), 0.5, 3)
    sc.poly([(40, 30), (60, 28), (62, 74), (42, 76)], R('ui_paper', 3)); sc.poly([(66, 28), (86, 30), (84, 76), (64, 74)], R('ui_paper', 3))   # the card, torn in two
    sc.rect(44, 34, 58, 50, R('leaf', 3)); sc.rect(68, 34, 82, 50, R('leaf', 3))
    for y in range(28, 76, 3): sc.px(62 + (y % 2), y, R('ui_paper', 4)); sc.px(64 - (y % 2), y, R('ui_paper', 4))
    glove(sc, 30, 72, 'fist'); glove(sc, 96, 72, 'fist', flip=True)
    return (62, 50)

@pic('plague')
def _(sc):
    place_ring(sc, 'dusk')
    for (x, y, sp) in ((86, 70, 'thistle_boar'), (110, 86, 'moss_wolf')): sc.sprite(sp, x, y, 8, 0, flip=True)
    for (x, y, r) in ((70, 60, 18), (96, 54, 22), (120, 66, 16), (84, 84, 16)): puff(sc, x, y, r, ('7a4c9c', '4e8a4c'), x)
    sc.rgb[sc.xx > 60] = sc.rgb[sc.xx > 60] * np.array([0.9, 0.95, 0.85])
    for x in (30, 40, 50): sc.line(x, 90, x + 2, 82, R('leaf', 1)); sc.ell(x + 3, 82, 2, 1, R('petal_violet', 1))   # wilted flowers at its edge
    return (90, 66)

@pic('soul_pact', 'utility')
def _(sc):
    table_top(sc, 74, dark=0.75)
    sc.rect(58, 56, 66, 74, R('cloth_black', 2)); sc.pool(62, 50, 46, H('ff5a5a'), 0.4, 3); flame(sc, 62, 56, 6, 12, 'magic_red')
    for k in range(3): puff(sc, 62, 30 - k * 8, 6, ('36323e', '23202b'), 50 + k)
    for k, x in enumerate((44, 62, 80)): card_shape(sc, x - 6, 14 + abs(k - 1) * 6, 12, 16, 'back', glow='magic_red')
    glove(sc, 104, 100, 'palm'); sc.curve([(100, 82), (86, 70), (68, 58)], R('magic_red', 3))
    return (62, 40)

@pic('overcharge', 'utility')
def _(sc):
    table_top(sc, 76, dark=0.7)
    sc.pool(62, 50, 60, H('84bffb'), 0.5, 3)
    sc.ell(62, 58, 14, 16, R('crystal_violet', 1)); sc.ell(62, 56, 11, 13, R('magic_blue', 3)); sc.ell(58, 52, 4, 5, R('magic_blue', 4)); sc.rect(58, 34, 66, 42, R('crystal_violet', 2))
    sc.line(66, 44, 70, 52, R('foam', 1)); sc.line(70, 52, 68, 60, R('foam', 1))                              # the crack
    sc.curve([(70, 40), (84, 36), (96, 46), (100, 60)], R('magic_blue', 3), 2)
    card_shape(sc, 90, 56, 14, 18, 'back', glow='magic_blue')
    return (62, 52)

@pic('bone_altar', 'utility')
def _(sc):
    place_desert(sc, 'dusk', 'barrens', 44)
    for (x, y, w) in ((46, 82, 32), (50, 74, 24), (54, 66, 16)): sc.rect(x, y, x + w, y + 8, R('cloth_white', 2)); sc.rect(x, y, x + w, y + 2, R('cloth_white', 3)); sc.rect(x, y + 6, x + w, y + 8, R('cloth_white', 1))
    for x in (48, 60, 70): sc.ell(x, 84, 3, 2, R('salt', 3))
    sc.pool(62, 54, 40, H('c599fb'), 0.45, 3); flame(sc, 62, 66, 10, 18, 'magic_violet')
    return (62, 58)

@pic('toll_gate', 'utility')
def _(sc):
    place_ring(sc, 'day')
    sc.rect(10, 50, 14, 90, R('wood', 1)); sc.rect(110, 50, 114, 90, R('wood', 1))
    for y in (56, 70): sc.rect(10, y, 114, y + 6, R('wood', 2)); sc.rect(10, y, 114, y + 1, R('wood', 4))
    sc.line(14, 82, 110, 52, R('wood', 2), 2)
    sc.rect(56, 62, 66, 72, R('iron', 2)); sc.ell(61, 61, 4, 4, R('iron', 4)); sc.ell(61, 61, 2, 2, R('iron', 1)); sc.rect(60, 66, 62, 69, R('ink', 1))   # the padlock
    sc.rect(84, 74, 98, 86, R('iron', 1)); sc.rect(86, 74, 96, 75, R('iron', 4)); sc.rect(89, 76, 93, 77, R('ink', 1))   # the coin box
    return (62, 66)

@pic('pitfall', 'trap')
def _(sc):
    place_ring(sc, 'noon')
    sc.ell(62, 84, 40, 12, R('sand', 2)); sc.ell(62, 86, 34, 9, R('dirt', 0))
    for k in range(6): sc.line(30 + k * 12, 76, 40 + k * 6, 88, R('sand', 5))                              # sand pouring in
    sc.sprite('foe_marauder', 62, 80, 8, 0, flip=True, shadow=False)
    puff(sc, 30, 80, 6, ('e4c99c', 'bda375'), 60); puff(sc, 96, 78, 6, ('e4c99c', 'bda375'), 61)
    return (62, 70)

@pic('twin_fang', 'gear')
def _(sc):
    place_desert(sc, 'dusk', 'barrens', 62)
    sc.ell(62, 90, 30, 6, R('barrens', 2)); star_sprite(sc, 'laughing_hyena', 62, 88, 11, 0, rim='f6a63a')
    sc.rect(54, 70, 70, 73, R('leather', 2)); sc.rect(54, 70, 70, 71, R('leather', 3))
    for x in (56, 66): sc.poly([(x, 73), (x + 2, 73), (x + 1, 82)], R('steel', 4)); sc.px(x, 74, R('steel', 5))
    return (62, 72)

@pic('drought', 'field')
def _(sc):
    place_ring(sc, 'noon', ox=236); sc.tint((1.08, 1.02, 0.9))
    sc.rect(0, 0, sc.w, 18, H('fee5b9')); sc.ell(110, 6, 8, 8, H('fff2dc')); sc.pool(110, 6, 30, H('fff2dc'), 0.5, 2)
    for (x0, y0, x1, y1) in ((10, 50, 40, 62), (40, 62, 36, 80), (70, 46, 96, 58), (96, 58, 120, 70), (60, 80, 90, 96), (20, 88, 44, 98)): sc.line(x0, y0, x1, y1, R('sand', 1))
    sc.ell(30, 76, 14, 4, R('dirt', 3)); [sc.line(18 + k * 4, 76, 16 + k * 4, 68, R('straw', 1)) for k in range(7)]   # a dried spring, its reeds dead
    return (67, 50)

@pic('frost_nova')
def _(sc):
    place_ring_high(sc, 'day', 400, 120); sc.tint((0.8, 0.9, 1.05))
    sc.pool(62, 50, 64, H('a8c0ff'), 0.4, 3)
    ring(sc, 62, 50, 54, 34, R('ice', 4), 2); ring(sc, 62, 50, 40, 26, R('ice', 3))
    for k in range(12):
        t = k * math.pi / 6; x, y = 62 + math.cos(t) * 50, 50 + math.sin(t) * 31
        sc.poly([(x - 2, y), (x + math.cos(t) * 7, y + math.sin(t) * 5), (x + 2, y)], R('ice', 4))
    for (x, y, sp) in ((40, 40, 'thistle_boar'), (90, 50, 'moss_wolf'), (56, 80, 'bog_toad')):
        sc.sprite(sp, x, y, 8, 0, flip=True); sc.ell(x, y - 1, 10, 3, R('ice', 3)); sc.ell(x, y - 2, 8, 2, R('ice', 4))
    return (62, 50)

@pic('armory', 'utility')
def _(sc):
    place_room(sc, light=(20, 10), dark=0.2)
    sc.rect(8, 20, 116, 24, R('wood', 3)); sc.rect(8, 44, 116, 48, R('wood', 3))
    for k in range(5):
        x = 14 + k * 21; sc.pool(x + 7, 32, 12, H('ffc884'), 0.3, 2)
        sc.poly([(x, 24), (x + 14, 24), (x + 14, 34), (x + 7, 42), (x, 34)], R(['cloth_red', 'cloth_blue', 'cloth_green', 'brass', 'iron'][k], 2))
        sc.poly([(x, 24), (x + 14, 24), (x + 14, 26), (x, 26)], R('iron', 4))
    for k in range(3): sc.rect(16 + k * 34, 52, 40 + k * 34, 66, R('leather', 2)); sc.rect(16 + k * 34, 52, 40 + k * 34, 54, R('leather', 3))
    for (x, y) in ((10, 78), (60, 80), (96, 76)): sc.rect(x, y, x + 20, y + 16, R('wood_light', 1)); sc.rect(x, y, x + 20, y + 2, R('wood_light', 3))
    return (60, 36)

@pic('hush', 'trap')
def _(sc):
    table_top(sc, 64, dark=0.45)
    card_shape(sc, 44, 68, 36, 22, '7c54c9')
    for k in range(3): puff(sc, 62 + k * 3, 56 - k * 8, 3, ('6d6971', '4f4b56'), 70 + k)                 # its glow gone out like a candle: a thread of smoke
    sc.poly([(66, 40), (78, 30), (82, 32), (70, 42)], R('cloth_white', 3)); sc.line(66, 40, 82, 31, R('cloth_white', 1))   # the white feather
    return (62, 60)

@pic('lifeline', 'gear')
def _(sc):
    place_snow(sc, 'night', seed=63)
    sc.sprite('snow_hare', 62, 86, 6, 0)
    sc.pool(64, 72, 30, H('ff8a7c'), 0.45, 3)
    sc.curve([(56, 66), (62, 70), (68, 66)], R('magic_red', 1)); sc.ell(62, 72, 3, 3, R('silver', 3)); sc.line(61, 70, 63, 74, R('silver', 0))
    motes(sc, scatter_pts(10, 10, 120, 60, 22, 16), 'snow')
    return (62, 72)

@pic('inferno')
def _(sc):
    place_ring(sc, 'night', ox=360); sc.tint((1.1, 0.8, 0.7))
    sc.pool(62, 60, 80, H('ff8f45'), 0.45, 3)
    for k in range(9): flame(sc, 6 + k * 14, 92, 18, 36 + (k * 7) % 14, lean=(k % 3 - 1) * 3)
    for k in range(9): flame(sc, 12 + k * 14, 96, 12, 20 + (k * 5) % 8)
    motes(sc, scatter_pts(0, 10, 124, 50, 18, 17), 'fire')
    return (62, 70)

@pic('second_wind')
def _(sc):
    place_room(sc, wall='wood_light', lamp=False); sc.rect(86, 8, 116, 40, H('f9b3c1')); sc.rect(100, 8, 102, 40, R('wood', 1)); sc.rect(86, 23, 116, 25, R('wood', 1))
    sc.pool(62, 66, 50, H('fee0b8'), 0.5, 3)
    glove(sc, 40, 100, 'palm'); glove(sc, 84, 100, 'palm', flip=True)
    egg = ell_mask(sc.w, sc.h, 62, 80, 9, 11); sc.rgb[egg] = R('fur_cream', 3); sc.rgb[egg & (sc.xx < 60) & (sc.yy < 78)] = R('fur_cream', 4)
    sc.rgb[egg & (sc.yy < 74)] = R('magic_gold', 4)                                                   # its top broken open, light pouring out
    for x in range(53, 72, 3): sc.px(x, 74 - (x % 2) * 2, R('fur_cream', 1))
    sc.rgb[edge_of(egg) & ~egg] = R('fur_cream', 0)
    for k in range(5): sc.line(62, 70, 46 + k * 8, 30, R('magic_gold', 4 - (k % 2)))
    card_shape(sc, 55, 34, 14, 20, 'blank', glow='magic_gold')
    return (62, 50)

@pic('adrenaline')
def _(sc):
    place_desert(sc, 'noon', 'barrens', 64)
    sc.rect(20, 70, 104, 92, R('stone_warm', 2)); sc.rect(20, 70, 104, 72, R('stone_warm', 3))
    m = sprite_mask(sc, 'clay_lizard', 62, 74, 11, 0); aura(sc, m, ['e26a26', 'b0351f'], 2); star_sprite(sc, 'clay_lizard', 62, 74, 11, 0, rim='fc8a7c')
    for k in range(3): puff(sc, 52 + k * 10, 54 - k * 3, 3, ('e6e0d2', 'b3ada1'), 80 + k)
    return (62, 62)

@pic('wild_growth')
def _(sc):
    place_forest(sc, 'day', seed=65)
    sc.sprite('capling', 62, 88, 0, 0)
    sc.curve([(56, 90), (52, 80), (58, 70), (66, 64), (64, 58)], R('leaf', 3), 2); sc.curve([(56, 90), (52, 80), (58, 70), (66, 64)], R('leaf', 5))
    for (x, y) in ((52, 78), (66, 62), (58, 70)): sc.poly([(x, y), (x + 4, y - 3), (x + 5, y)], R('leaf', 4))
    motes(sc, [(70, 56), (50, 64), (72, 72)], 'magic_green', True)
    return (62, 72)

@pic('overgrowth')
def _(sc):
    place_forest(sc, 'day', seed=66)
    m = sprite_mask(sc, 'bark_stumpkin', 62, 88, 0, 0); sc.sprite('bark_stumpkin', 62, 88, 0, 0)
    for (x0, y0, x1, y1) in ((60, 56, 44, 34), (64, 56, 82, 30), (62, 56, 62, 26), (50, 86, 30, 96), (74, 86, 96, 96)): sc.line(x0, y0, x1, y1, R('bark', 2), 2)
    for (x, y) in ((44, 34), (82, 30), (62, 26), (50, 44), (76, 42)): sc.ell(x, y, 6, 5, R('leaf', 3)); sc.ell(x - 1, y - 1, 4, 3, R('leaf', 5))
    return (62, 52)

@pic('verdant_surge')
def _(sc):
    place_ring(sc, 'day')
    for (x, y, sp) in ((28, 64, 'moss_wolf'), (62, 78, 'pasture_ram'), (96, 92, 'burrow_fox')): sc.sprite(sp, x, y, 0, 0)
    for (x, y) in scatter_pts(0, 50, 124, 100, 46, 18):
        sc.px(x, y, R('leaf', 3)); sc.px(x, y - 1, R('leaf', 4))
        if (x + y) % 4 == 0: sc.px(x, y - 2, R(['petal_red', 'petal_yellow', 'petal_white', 'petal_violet'][(x // 3) % 4], 2))
    sc.curve([(0, 96), (30, 86), (60, 96), (90, 86), (124, 94)], R('leaf', 3), 2)
    return (62, 72)

@pic('hallow', 'utility')
def _(sc):
    place_ring(sc, 'dawn')
    sc.pool(70, 70, 50, H('ffdcaa'), 0.5, 3, 30)
    beam(sc, 96, 0, 66, 76, 26, ('fee0b8', 'fff2dc'))
    sc.line(56, 34, 30, 100, R('gold', 4), 2); sc.line(72, 34, 92, 100, R('gold', 4), 2)
    for (x, y) in scatter_pts(40, 50, 96, 96, 12, 19): sc.ell(x, y, 1.5, 1, R('leaf_blossom', 3))
    return (66, 64)

@pic('summoning_circle', 'utility')
def _(sc):
    sc.sky('dark'); sc.rect(0, 0, sc.w, CH, R('wood_dark', 0)); sc.ground(40, R('wood', 1))
    for y in range(44, 100, 9): sc.rect(0, y, sc.w, y + 1, R('wood', 0))
    card_shape(sc, 54, 60, 16, 22, 'blank', glow='light_warm')
    for k in range(8):
        t = k * math.pi / 4; x, y = 62 + math.cos(t) * 40, 72 + math.sin(t) * 20; candle(sc, int(x), int(y), 6)
    for k in range(8): t = k * math.pi / 4 + math.pi / 8; sc.ell(62 + math.cos(t) * 32, 72 + math.sin(t) * 16, 2, 1.5, R('petal_red', 2))
    return (62, 70)

@pic('vigor_totem', 'utility')
def _(sc):
    place_ring(sc, 'dusk')
    sc.rect(54, 30, 70, 92, R('wood', 2)); sc.rect(54, 30, 57, 92, R('wood', 3)); sc.rect(67, 30, 70, 92, R('wood', 1))
    for y in (44, 60, 76): sc.rect(54, y, 70, y + 2, R('wood', 1)); sc.rect(58, y - 8, 66, y - 4, R('wood', 1))   # carved bands and faces of the grain
    sc.pool(62, 24, 30, H('ff5a5a'), 0.5, 3)
    sc.poly([(62, 30), (54, 22), (56, 16), (62, 19), (68, 16), (70, 22)], R('magic_red', 2)); sc.poly([(56, 18), (60, 18), (58, 21)], R('magic_red', 4))
    return (62, 30)

@pic('kin_fury')
def _(sc):
    place_forest(sc, 'night', seed=67)
    sc.ell(100, 12, 9, 9, R('marble', 4)); sc.pool(100, 12, 30, H('d0deff'), 0.4, 2)
    sc.sprite('moss_wolf', 46, 84, 11, 0); sc.sprite('moss_wolf', 74, 90, 11, 0)
    sc.px(71, 74, R('fire', 5)); sc.px(77, 74, R('fire', 5)); sc.pool(74, 74, 12, H('ffb466'), 0.5, 2)
    for k in range(3): ring(sc, 74, 70, 8 + k * 5, 4 + k * 3, H('d0deff')) if False else None
    return (64, 74)

@pic('pack_unity')
def _(sc):
    place_desert(sc, 'gold', 'desert', 68)
    for k in range(3): sc.sprite('dust_jackal', 28 + k * 32, 66 + k * 12, 3, 0, shadow=False)
    sc.poly([(20, 96), (110, 80), (124, 86), (40, 100)], R('desert', 1))                                    # one long merged shadow
    return (60, 72)

@pic('blood_price')
def _(sc):
    place_meadow(sc, 'dusk', seed=69)
    sc.sprite('thistle_boar', 52, 86, 6, 0)
    sc.pool(62, 76, 24, H('ff5a5a'), 0.5, 3)
    sc.curve([(50, 78), (58, 74), (66, 74)], R('magic_red', 3), 1); stars4(sc, [(70, 76)], 'fc8a7c')
    sc.sprite('moss_wolf', 96, 86, 8, 0, flip=True)
    return (62, 74)

@pic('last_charge')
def _(sc):
    place_snow(sc, 'dawn', seed=70); sc.ell(20, 50, 12, 12, H('fee5b9')); sc.pool(20, 50, 40, H('fee5b9'), 0.4, 2)
    sc.sprite('winter_elk', 56, 88, 3, 0, tint=(1.15, 1.05, 0.8))
    motes(sc, scatter_pts(24, 50, 56, 84, 20, 20), 'magic_gold', True)
    sc.pool(104, 76, 20, H('ffe0a1'), 0.5, 2); stars4(sc, [(104, 74), (100, 80)])
    return (60, 66)

@pic('meditate', 'utility')
def _(sc):
    place_forest(sc, 'gold', seed=71); sc.tint((1.08, 0.98, 0.84))
    sc.rect(84, 0, 96, 70, R('bark', 1)); sc.ell(90, 8, 30, 16, R('leaf_dark', 2))
    sc.sprite('elder_bear', 70, 86, 11, 0)
    for (x, y) in ((24, 30), (34, 46), (22, 58)): card_shape(sc, x, y, 10, 14, 'back', glow='light_warm')
    glove(sc, 20, 100, 'palm')
    return (60, 60)

@pic('shield_wall')
def _(sc):
    place_snow(sc, 'dusk', seed=72)
    sc.ell(62, 92, 58, 8, R('ice', 3))
    sc.sprite('snowcap_penguin', 40, 90, 0, 0); sc.sprite('snow_hare', 86, 92, 0, 0)
    sc.sprite('tusk_seal', 62, 88, 11, 0)
    dome(sc, 62, 92, 50, 34)
    return (62, 70)

@pic('devour')
def _(sc):
    table_top(sc, 60, lamp=(62, 20, 60), dark=0.3)
    card_shape(sc, 24, 54, 26, 36, '72ab47'); card_shape(sc, 74, 54, 26, 36, 'd8783a', glow='light_warm')
    ribbon(sc, [(48, 66), (58, 58), (68, 64), (76, 60)], ('ffc884', 'fff2dc'), 2)
    sc.rgb[(sc.xx > 26) & (sc.xx < 48) & (sc.yy > 57) & (sc.yy < 70)] *= np.array([0.75, 0.75, 0.75])
    return (62, 62)

@pic('bone_armor')
def _(sc):
    place_desert(sc, 'day', 'barrens', 73)
    for (x, y, sp) in ((36, 88, 'prairie_pup'), (94, 90, 'clay_lizard')):
        sc.sprite(sp, x, y, 0, 0); m = sprite_mask(sc, sp, x, y, 0, 0); ys, xs = np.nonzero(m)
        if len(ys):
            top = ys.min(); cx = int(xs.mean())
            for k in range(3): sc.rect(cx - 6 + k * 4, top + 2, cx - 4 + k * 4, top + 9, R('cloth_white', 2)); sc.px(cx - 6 + k * 4, top + 2, R('cloth_white', 3))
    return (62, 72)

@pic('life_for_life')
def _(sc):
    sc.sky('night'); place_room(sc, wall='cloth_navy', lamp=False, dark=0.4)
    glove(sc, 20, 100, 'fist', up=True); card_shape(sc, 24, 50, 18, 26, 'blank', glow='light_warm')
    sc.pool(62, 60, 50, H('ffc884'), 0.4, 3)
    ribbon(sc, [(44, 62), (62, 54), (82, 62)], ('ffc884', 'fff2dc'), 2)
    glove(sc, 96, 100, 'palm')
    return (62, 60)

@pic('blood_rite')
def _(sc):
    place_desert(sc, 'storm', 'grass_steppe', 74)
    sc.sprite('thunder_ram', 72, 88, 11, 0)
    sc.pool(70, 62, 30, H('ff5a5a'), 0.5, 3)
    glove(sc, 12, 66, 'palm' if False else 'point')
    sc.curve([(40, 58), (52, 52), (64, 58)], R('magic_red', 3), 2)
    for (x, y) in ((64, 60), (80, 60), (72, 56)): sc.px(x, y, R('magic_red', 4))
    return (66, 60)

@pic('overexert')
def _(sc):
    place_desert(sc, 'noon', 'grass_steppe', 75)
    sc.sprite('steppe_runner', 56, 86, 7, 0, tint=(0.8, 0.85, 1.0), shadow=False); sc.sprite('steppe_runner', 62, 86, 10, 0)
    for k in range(4): sc.line(74, 66 + k * 4, 88, 64 + k * 4, H('fbf1df'))
    return (62, 70)

@pic('bog_trap', 'trap')
def _(sc):
    place_ring(sc, 'day'); sc.tint((0.85, 0.88, 0.92))
    sc.ell(62, 82, 40, 12, R('mud', 3)); sc.ell(62, 80, 34, 9, R('moss_fungal', 3)); sc.ell(56, 78, 20, 5, R('moss_fungal', 4))
    sc.ell(74, 82, 3, 2, R('mud', 5)); sc.px(73, 81, R('mud', 7)); ring(sc, 74, 83, 6, 2, R('mud', 2))
    return (62, 80)

@pic('counter_charm', 'trap')
def _(sc):
    table_top(sc, 66, dark=0.4); candle(sc, 106, 66, 8)
    sc.curve([(36, 0), (40, 30), (44, 44)], R('cloth_red', 2)); sc.rect(38, 44, 50, 54, R('iron', 2)); sc.ell(44, 44, 4, 4, R('iron', 4)); sc.ell(44, 44, 2, 2, R('ink', 1))
    card_shape(sc, 58, 70, 32, 18, '3a8a8c')
    for x in range(56, 92, 4): sc.ell(x, 79, 2, 1.5, R('iron', 4)); sc.px(x, 78, R('iron', 5))
    return (62, 66)

@pic('sidestep')
def _(sc):
    place_ring(sc, 'day')
    sc.sprite('burrow_fox', 76, 84, 3, 0)
    sc.ell(40, 84, 8, 3, R('sand', 2)); puff(sc, 40, 80, 6, ('efd3ae', 'd8c08e'), 90)
    sc.line(58, 70, 62, 100, R('sand', 7), 2)
    for k in range(3): sc.line(50 - k * 4, 74 + k * 4, 60 - k * 4, 74 + k * 4, H('fbf1df'))
    return (70, 74)

@pic('shove')
def _(sc):
    place_ring(sc, 'day')
    sc.sprite('dome_tortoise', 74, 88, 8, 0, flip=True)
    glove(sc, 20, 80, 'palm' if False else 'fist')
    sc.poly([(90, 92), (104, 84), (110, 94)], R('sand', 5)); sc.poly([(96, 92), (106, 86), (108, 94)], R('sand', 6))
    sc.line(60, 60, 66, 100, R('sand', 7), 2)
    return (70, 76)

@pic('tidal_wave')
def _(sc):
    place_ring(sc, 'day')
    sc.poly([(0, 100), (0, 40), (30, 12), (70, 8), (100, 24), (124, 50), (124, 100)], R('water', 4))
    sc.poly([(30, 12), (70, 8), (100, 24), (90, 26), (60, 16), (36, 20)], R('foam', 0)); sc.poly([(40, 14), (70, 10), (60, 14)], R('foam', 1))
    sc.rgb[(sc.yy > 40) & (sc.xx < 124)] = sc.rgb[(sc.yy > 40) & (sc.xx < 124)] * 0.85 + R('water_teal', 4) * 0.15
    for (x, y) in ((40, 60), (80, 70)): card_shape(sc, x, y, 12, 16, 'blank', glow='foam')
    sc.sprite('meadow_hopper', 70, 52, 8, 0, flip=True, shadow=False)
    for (x, y) in scatter_pts(0, 30, 124, 100, 20, 21): sc.px(x, y, R('foam', 1))
    return (62, 40)

@pic('mirror_image')
def _(sc):
    place_ring(sc, 'dusk')
    sc.sprite('frost_lynx', 42, 88, 0, 0)
    m = sprite_mask(sc, 'frost_lynx', 84, 82, 0, 0); sc.sprite('frost_lynx', 84, 82, 0, 0, shadow=False, tint=(0.8, 0.95, 1.25))
    sc.rgb[m] = sc.rgb[m] * 0.6 + H('d0deff') * 0.4; sc.rgb[edge_of(m) & ~m] = H('d0deff')
    stars4(sc, [(90, 62), (78, 70)], 'd0deff')
    return (62, 70)

@pic('doppelganger')
def _(sc):
    sc.sky('dark'); sc.rect(0, 70, sc.w, CH, R('stone', 1))
    sc.rect(70, 10, 110, 80, R('crystal_violet', 0)); sc.rect(73, 13, 107, 77, R('crystal_violet', 2)); sc.pool(90, 46, 60, H('c599fb'), 0.4, 3)
    sc.sprite('ember_drake', 34, 88, 0, 0, flip=False)
    sc.sprite('ember_drake', 86, 80, 0, 0, flip=True, shadow=False, tint=(0.9, 0.85, 1.3))
    for (x, y) in ((76, 16), (104, 30), (80, 70)): sc.px(x, y, R('crystal_violet', 4))
    return (60, 60)

@pic('steal_strength')
def _(sc):
    place_desert(sc, 'noon', 'barrens', 76)
    sc.sprite('mesa_ram', 96, 86, 8, 0, flip=True); sc.sprite('thistle_boar', 30, 88, 0, 0, tint=(1.15, 1.0, 0.9))
    ribbon(sc, [(88, 66), (70, 56), (52, 64), (40, 72)], ('e26a26', 'f6a63a'), 2)
    return (62, 66)

@pic('silence')
def _(sc):
    place_desert(sc, 'overcast', 'grass_steppe', 77)
    sc.sprite('storm_hawk', 62, 74, 0, 0, shadow=False, tint=(0.8, 0.8, 0.82)); sc.shadow(62, 94, 10, 2)
    sc.poly([(80, 40), (90, 34), (92, 36), (82, 42)], R('cloth_white', 3)); sc.line(80, 40, 92, 35, R('cloth_white', 1))
    return (64, 60)

@pic('weary')
def _(sc):
    place_desert(sc, 'dusk', 'grass_steppe', 78)
    sc.sprite('plains_bison', 62, 88, 8, 0, flip=True)
    for (x, y) in scatter_pts(30, 30, 96, 76, 30, 22): sc.px(x, y, R('neutral', 5))
    return (62, 66)

@pic('disarm')
def _(sc):
    place_forest(sc, 'day', seed=79)
    for x in (16, 106): sc.rect(x, 30, x + 2, 70, R('wood', 1)); sc.ell(x + 1, 28, 4, 4, R('cloth_white', 2))
    goblin(sc, 60, 90, 8, who='foe_goblin')
    sc.poly([(84, 40), (96, 34), (98, 36), (86, 42)], R('steel', 4)); sc.rect(80, 40, 85, 44, R('leather', 2))   # his dagger, spinning away
    for k in range(3): ring(sc, 90, 38, 10 + k * 3, 6 + k * 2, H('fbf1df')) if k == 0 else None
    return (72, 56)

@pic('provoke')
def _(sc):
    place_ring(sc, 'gold')
    sc.sprite('moss_wolf', 28, 62, 0, 0); sc.sprite('burrow_fox', 98, 64, 0, 0)
    sc.pool(62, 82, 30, H('d0deff'), 0.4, 3)
    sc.poly([(48, 66), (76, 66), (76, 82), (62, 92), (48, 82)], R('ice', 3)); sc.poly([(51, 69), (73, 69), (73, 81), (62, 89), (51, 81)], R('ice', 1))   # a shield-shaped glow
    sc.sprite('tide_crab', 62, 88, 11, 0)
    return (62, 78)

@pic('take_wing')
def _(sc):
    place_meadow(sc, 'day', seed=80)
    sc.pool(62, 54, 30, H('fff2dc'), 0.4, 2)
    for s in (-1, 1): sc.poly([(62, 52), (62 + s * 26, 34), (62 + s * 22, 44), (62 + s * 12, 54)], H('fee5b9')); sc.poly([(62, 52), (62 + s * 20, 40), (62 + s * 10, 52)], H('fff2dc'))
    sc.sprite('meadow_hopper', 62, 66, 11, 0, shadow=False); sc.shadow(62, 92, 9, 2)
    return (62, 54)

@pic('vampiric')
def _(sc):
    place_forest(sc, 'night', seed=81)
    sc.sprite('moss_wolf', 62, 88, 11, 0)
    sc.pool(62, 62, 20, H('ff5a5a'), 0.5, 3)
    for s in (-1, 1): sc.poly([(62, 60), (62 + s * 7, 55), (62 + s * 6, 62)], R('magic_red', 2))
    sc.px(62, 60, R('magic_red', 4)); sc.line(60, 62, 58, 68, R('magic_red', 3)); sc.line(64, 62, 66, 68, R('magic_red', 3))
    return (62, 64)

@pic('stampede')
def _(sc):
    place_ring(sc, 'dusk')
    for k in range(5): sc.line(4 + k * 6, 50, 10 + k * 6, 80, R('wood', 2), 2)                              # the broken fence
    for (x, y, sp) in ((42, 72, 'plains_bison'), (76, 84, 'thistle_boar'), (102, 94, 'woolly_yak')): sc.sprite(sp, x, y, 3, 0)
    for (x, y) in ((24, 80), (60, 90), (90, 100)): puff(sc, x, y, 7, ('d8c08e', 'a58961'), x)
    return (70, 76)

@pic('hex')
def _(sc):
    place_desert(sc, 'night', 'ash', 82)
    for x in (14, 40, 100): sc.poly([(x - 5, 60), (x, 20 + (x % 3) * 5), (x + 5, 60)], R('obsidian', 1))
    for (x, y, r) in ((56, 62, 14), (72, 56, 12), (64, 48, 10)): puff(sc, x, y, r, ('7a4c9c', '4f2d75'), x)
    sc.sprite('ember_drake', 64, 88, 0, 0) if False else sc.sprite('cinder_imp', 64, 88, 0, 0)
    return (64, 64)

@pic('shatter')
def _(sc):
    place_ring(sc, 'day')
    sc.sprite('dome_tortoise', 62, 88, 8, 0)
    for k in range(10):
        t = k * math.pi / 5; x, y = 62 + math.cos(t) * 30, 66 + math.sin(t) * 18
        sc.poly([(x, y), (x + math.cos(t) * 8, y + math.sin(t) * 5 - 2), (x + math.cos(t + 0.4) * 6, y + math.sin(t + 0.4) * 4)], R('ice', 3 + k % 2))
    sc.ell(52, 40, 7, 6, R('stone', 2)); sc.ell(50, 38, 4, 3, R('stone', 4)); stars4(sc, [(58, 48), (66, 50)])
    return (62, 60)

@pic('earthquake')
def _(sc):
    place_ring(sc, 'day'); sc.tint((1.04, 0.98, 0.9))
    sc.poly([(30, 100), (50, 60), (58, 64), (70, 44), (78, 50), (96, 100)], R('dirt', 0)); sc.poly([(46, 100), (56, 70), (66, 72), (74, 54), (80, 100)], R('ink', 1))
    sc.sprite('thistle_boar', 22, 74, 8, 0); sc.sprite('moss_wolf', 108, 78, 8, 0, flip=True)
    sc.sprite('salt_gull', 62, 20, 2, 0, shadow=False)
    for (x, y) in ((40, 80), (90, 84)): puff(sc, x, y, 6, ('d8c08e', 'a58961'), x)
    return (62, 62)

@pic('rummage', 'utility')
def _(sc):
    table_top(sc, 70, lamp=(100, 20, 50))
    sc.ell(54, 74, 34, 14, R('leather', 1)); sc.ell(54, 68, 30, 10, R('leather', 2)); sc.ell(54, 64, 22, 5, R('ink', 1))   # the canvas bag of cards
    for k in range(5): card_shape(sc, 36 + k * 7, 52 - (k % 2) * 3, 8, 12, ['72ab47', 'd8783a', '6ea2c9', 'back', 'c0304a'][k] if k != 3 else 'back')
    card_shape(sc, 90, 30, 12, 16, 'd8783a'); sc.line(84, 40, 88, 36, H('fbf1df'))
    glove(sc, 56, 100, 'fist', up=True)
    return (56, 54)

@pic('kindred_call', 'utility')
def _(sc):
    place_forest(sc, 'dusk', seed=83)
    sc.sprite('moss_wolf', 40, 88, 11, 0)
    sc.ell(92, 86, 12, 4, R('bark', 2)); sc.rect(82, 80, 102, 86, R('bark', 2)); sc.ell(92, 80, 10, 3, R('bark', 4))   # a stump
    card_shape(sc, 86, 70, 12, 9, 'back'); card_shape(sc, 86, 44, 12, 16, '72ab47', glow='magic_green'); sc.pool(92, 52, 26, H('93ea9b'), 0.4, 3)
    return (66, 60)

@pic('arcane_search', 'utility')
def _(sc):
    place_room(sc, light=(30, 10), dark=0.3)
    for y in (24, 52): sc.rect(4, y, 120, y + 3, R('wood', 3))
    for k in range(9):
        for y in (8, 36):
            x = 8 + k * 12; sc.rect(x, y, x + 10, y + 16, R(['cloth_red', 'cloth_blue', 'cloth_green', 'cloth_brown'][(k + y) % 4], 1)); sc.rect(x, y, x + 10, y + 2, R('ui_paper', 2))
    sc.pool(80, 44, 24, H('ffe0a1'), 0.5, 3); sc.rect(80, 36, 90, 52, R('magic_gold', 2)); sc.rect(80, 36, 90, 38, R('magic_gold', 4))
    glove(sc, 104, 76, 'point', flip=True)
    return (84, 44)

@pic('exhume')
def _(sc):
    place_meadow(sc, 'dawn', grass='soil', seed=84)
    for y in (66, 76, 88): sc.rect(0, y, sc.w, y + 2, R('soil', 2))
    card_shape(sc, 40, 56, 14, 20, 'back', glow='light_warm'); sc.rect(40, 70, 54, 76, R('soil', 3))
    sc.sprite('thistle_boar', 82, 86, 0, 0, tint=(1.05, 1.0, 0.9))
    sc.pool(47, 60, 24, H('fee0b8'), 0.4, 2)
    return (60, 66)

@pic('return_to_earth', 'utility')
def _(sc):
    place_meadow(sc, 'gold', grass='soil', seed=85)
    sc.rect(0, 70, sc.w, 84, R('soil', 1)); sc.rect(0, 70, sc.w, 72, R('soil', 3))
    for k in range(4): card_shape(sc, 10 + k * 22, 72, 14, 8, ['8a8090', '7a6a31', '8a8090', '6d6971'][k])
    for k in range(6): sc.curve([(12 + k * 18, 84), (16 + k * 18, 76), (10 + k * 18, 70)], R('bark', 3))
    sc.line(96, 70, 96, 50, R('leaf', 2)); card_shape(sc, 90, 34, 12, 16, '72ab47', glow='magic_green')
    return (96, 44)

@pic('scavenge', 'utility')
def _(sc):
    place_room(sc, wall='wood_light', lamp=False, light=(100, 10)); sc.rect(90, 8, 118, 36, H('fee5b9')); sc.pool(100, 30, 50, H('ffdcaa'), 0.3, 2)
    for k in range(6): card_shape(sc, 30 + (k * 9) % 30, 62 + (k * 5) % 10, 14, 10, ['8a8090', '6d6971', 'b3ada1'][k % 3])
    sc.sprite('carrion_bird', 70, 76, 7, 0, shadow=False)
    card_shape(sc, 80, 58, 8, 11, 'd8783a')
    return (70, 62)

@pic('arcane_echo', 'utility')
def _(sc):
    sc.sky('dark'); sc.rect(0, 0, sc.w, CH, R('basalt', 0)); sc.ell(62, 76, 60, 18, R('water', 1))
    sc.pool(62, 76, 60, H('84bffb'), 0.35, 3, 20)
    for k in range(4): ring(sc, 62, 76, 12 + k * 12, 4 + k * 4, R('magic_blue', 4 - k // 2))
    for k, (x, y) in enumerate(((50, 72), (76, 74), (36, 80), (92, 82))): card_shape(sc, x, y, 6, 8, 'back')
    for (x, y) in ((20, 20), (100, 14), (60, 10)): sc.poly([(x - 4, 0), (x, y), (x + 4, 0)], R('basalt', 2))
    return (62, 74)

@pic('momentum', 'utility')
def _(sc):
    table_top(sc, 80, dark=0.5)
    for k in range(6): card_shape(sc, 14 + k * 16, 30 + k * 8, 20, 4, ['back', 'blank'][k % 2])
    for k, (x, y) in enumerate(((20, 26), (48, 40), (80, 56), (104, 70))): orb(sc, x, y, 2 + (k > 1))
    return (62, 50)

@pic('royal_decree')
def _(sc):
    table_top(sc, 58, back='cloth_red', dark=0.35); candle(sc, 108, 60, 10)
    m = card_shape(sc, 30, 64, 40, 30, '6ea2c9'); fr = m & ~shrink(m, 2); sc.rgb[fr] = R('gold', 3); sc.rgb[m & ~shrink(m, 1)] = R('gold', 1)   # its frame turning gold
    sc.pool(50, 60, 34, H('ffe0a1'), 0.5, 3)
    sc.rect(46, 18, 54, 46, R('wood', 2)); sc.rect(46, 18, 48, 46, R('wood', 3)); sc.ell(50, 18, 5, 3, R('wood', 3))          # the seal stamp's handle
    sc.rect(40, 46, 60, 54, R('brass', 2)); sc.rect(40, 46, 60, 48, R('brass', 4)); sc.rect(42, 54, 58, 58, R('gold', 3))       # its brass head, pressing down
    for (x, y) in ((36, 58), (64, 56), (50, 61)): sc.px(x, y, R('magic_gold', 4))
    sc.ell(86, 84, 7, 3, R('magic_red', 1)); sc.ell(85, 83, 5, 2, R('magic_red', 2)); sc.rect(84, 76, 88, 84, R('magic_red', 1))   # a stick of red wax
    return (50, 58)

@pic('heirloom', 'utility')
def _(sc):
    table_top(sc, 46, back='ui_walnut', lamp=(62, 16, 60)); sc.rect(0, 46, sc.w, CH, R('cloth_purple', 1)); sc.rect(0, 46, sc.w, 49, R('cloth_purple', 2))
    for (x, y) in ((10, 60), (100, 84), (30, 92)): sc.curve([(x, y), (x + 8, y + 3), (x + 16, y)], R('cloth_purple', 0))   # folds in the velvet
    sc.curve([(62, 70), (72, 50), (84, 36), (100, 28)], R('silver', 3)); sc.curve([(63, 71), (73, 51), (85, 37), (101, 29)], R('silver', 1))   # its chain
    for cx, mirror in ((46, False), (78, True)):                                     # the two halves of the open locket, hinged in the middle
        m = ell_mask(sc.w, sc.h, cx, 72, 15, 17); sc.rgb[m] = R('silver', 2); sc.rgb[m & (sc.xx < cx - 4) & (sc.yy < 70)] = R('silver', 3)
        inner = ell_mask(sc.w, sc.h, cx, 72, 12, 14); sc.rgb[inner] = R('silver', 1) if mirror else R('cloth_red', 1)
        sc.rgb[edge_of(m) & ~m] = R('silver', 0)
    sc.rect(61, 70, 64, 75, R('silver', 3))
    sc.pool(46, 72, 20, H('ffe0a1'), 0.5, 3)
    card_shape(sc, 40, 62, 12, 18, 'e6b832', glow='magic_gold'); sc.ell(46, 68, 3, 3, R('gold', 4))
    stars4(sc, [(80, 64), (40, 60)])
    return (46, 72)

@pic('prism_burst')
def _(sc):
    sc.sky('dark'); sc.rect(0, 0, sc.w, CH, R('ink', 1))
    beam(sc, 0, 30, 44, 52, 5, ('fff2dc',))
    glove(sc, 30, 100, 'fist', up=True)
    sc.poly([(44, 44), (54, 62), (34, 62)], R('crystal_blue', 2)); sc.poly([(44, 44), (44, 62), (34, 62)], R('crystal_blue', 3))
    for k, c in enumerate(('ff5a5a', 'ffd04a', '68dc88', '5aa6ff', 'b07cff')): sc.line(50, 54, 106, 30 + k * 6, H(c)); sc.line(50, 55, 106, 31 + k * 6, H(c))
    sc.pool(106, 42, 20, H('fff2dc'), 0.6, 3); stars4(sc, [(106, 42)])
    return (70, 48)

@pic('ossuary_bell', 'utility')
def _(sc):
    place_desert(sc, 'dusk', 'barrens', 86)
    for x in (34, 90): sc.rect(x - 3, 30, x + 3, 92, R('cloth_white', 2)); sc.rect(x - 3, 30, x - 1, 92, R('cloth_white', 3))
    sc.curve([(34, 30), (62, 14), (90, 30)], R('cloth_white', 2), 3)
    sc.line(64, 18, 64, 34, R('iron', 1)); sc.poly([(54, 52), (58, 36), (70, 36), (74, 52)], R('copper', 2)); sc.poly([(54, 52), (58, 36), (62, 36), (60, 52)], R('copper', 3)); sc.ell(64, 52, 10, 2, R('copper', 1))
    for k in range(2): ring(sc, 64, 44, 18 + k * 8, 14 + k * 6, H('ffdcaa'))
    return (64, 44)

@pic('feather_cloak', 'gear')
def _(sc):
    place_meadow(sc, 'day', grass='sand', hills=('92c1e0', '6ea2c9'), trees=('5e8f45', '789b52'), seed=87)
    sc.shadow(62, 94, 12, 2); star_sprite(sc, 'thistle_boar', 62, 76, 11, 0)
    for k in range(7): sc.poly([(50 + k * 4, 62), (48 + k * 4, 76), (52 + k * 4, 76)], R('cloth_white', 3 - k % 2))
    return (62, 66)

@pic('war_harness', 'gear')
def _(sc):
    place_desert(sc, 'day', 'grass_steppe', 88)
    sc.sprite('plains_bison', 62, 88, 3, 0)
    sc.rect(44, 64, 76, 68, R('leather', 1)); [sc.px(46 + k * 4, 66, R('iron', 4)) for k in range(8)]
    sc.ell(84, 68, 5, 6, R('brass', 3)); sc.ell(83, 67, 3, 3, R('brass', 4))
    return (66, 68)

@pic('blood_charm', 'gear')
def _(sc):
    place_snow(sc, 'dusk', seed=89)
    star_sprite(sc, 'frost_lynx', 62, 88, 11, 0, rim='cfedfb')
    sc.pool(62, 72, 20, H('ff5a5a'), 0.5, 3); sc.curve([(56, 66), (62, 70), (68, 66)], R('leather', 1)); sc.ell(62, 72, 2.5, 3, R('magic_red', 2)); sc.px(61, 71, R('magic_red', 4))
    sc.curve([(100, 50), (84, 60), (66, 70)], R('magic_red', 3))
    return (62, 70)

@pic('tower_shield', 'gear')
def _(sc):
    place_snow(sc, 'overcast', seed=90)
    sc.sprite('woolly_yak', 62, 88, 0, 0)
    sc.rect(50, 52, 82, 84, R('iron', 2)); sc.rect(52, 54, 80, 82, R('wood', 2)); sc.rect(52, 54, 80, 56, R('wood', 4)); sc.rect(65, 54, 67, 82, R('iron', 3))
    for (x, y) in ((54, 56), (78, 56), (54, 80), (78, 80)): sc.px(x, y, R('iron', 5))
    return (66, 68)

@pic('thunderstorm', 'field')
def _(sc):
    place_ring(sc, 'night', ox=236); sc.rect(0, 0, sc.w, 18, H('23202b'))
    puff(sc, 40, 6, 24, ('36323e', '23202b'), 91); puff(sc, 100, 8, 26, ('36323e', '23202b'), 92)
    sc.pool(70, 50, 90, H('fee5b9'), 0.35, 2)
    bolt(sc, zigzag(70, 10, 82, 60, 6, 4, 9), 'fff6d8', 'f3cf76', 2)
    for (x, y) in scatter_pts(0, 14, 134, 100, 50, 23): sc.line(x, y, x - 2, y + 4, R('water', 6))
    for (x, y, sp, fl) in ((24, 78, 'moss_wolf', False), (110, 82, 'thistle_boar', True)): sc.sprite(sp, x, y, 8, 0, flip=fl)
    return (76, 40)

@pic('blood_moon', 'field')
def _(sc):
    place_ring(sc, 'night', ox=236); sc.rect(0, 0, sc.w, 14, H('56061c'))
    sc.tint((1.3, 0.6, 0.65))
    sc.pool(67, 8, 80, H('c32d3f'), 0.4, 3); sc.ell(67, 6, 16, 16, R('magic_red', 2)); sc.ell(64, 3, 6, 5, R('magic_red', 3))
    for (x, y, sp, fl) in ((30, 72, 'moss_wolf', False), (98, 80, 'dust_jackal', True)):
        sc.sprite(sp, x, y, 11, 0, flip=fl); m = sprite_mask(sc, sp, x, y, 11, 0, fl); ys, xs = np.nonzero(m)
        if len(ys): sc.px(int(xs.mean()) - 2, ys.min() + 6, R('magic_red', 4)); sc.px(int(xs.mean()) + 2, ys.min() + 6, R('magic_red', 4))
    return (67, 30)

# ================================================================ build
def ring_order():
    """The game's own order of the cards (Ring.SPELL_ORDER in src/ring.gd), so the sheet reads like the binder."""
    src = open(P('src/ring.gd')).read(); i = src.index('const SPELL_ORDER'); j = src.index(']', i)
    return [t.strip().strip('"') for t in src[src.index('[', i) + 1:j].replace('\n', ' ').split(',') if t.strip().strip('"')]

def build(only=None):
    order = ring_order(); ids = [i for i in order if i in PICTURES] + [i for i in PICTURES if i not in order]
    cols = 10; atlas = new(FW * cols, CH * ((len(ids) + cols - 1) // cols)); data = {}; pics = []
    for n, sid in enumerate(ids):
        f, kind = PICTURES[sid]; w = FW if kind == 'field' else CW
        sc = Scene(w, CH); focus = f(sc) or (w // 2, CH // 2); a = sc.finish()
        x, y = (n % cols) * FW, (n // cols) * CH; atlas[y:y + CH, x:x + w] = a
        data[sid] = {"r": [x, y, w, CH], "focus": [int(focus[0]), int(focus[1])]}; pics.append((sid, a))
    img(atlas).save(P('assets/cards/spells.png'))
    json.dump(data, open(P('data/spell_art.json'), 'w'), indent=0, sort_keys=True)
    return pics

if __name__ == '__main__':
    pics = build(); out = os.environ.get('CF_SHEETS', '/tmp/peek_cardsframe/sheets'); os.makedirs(out, exist_ok=True)
    for pg in range(0, len(pics), 20):
        sheet([(sid, img(a)) for sid, a in pics[pg:pg + 20]], out + '/spells_%d.png' % (pg // 20), scale=2, cols=5, bg=(42, 36, 48))
    print(len(pics), 'pictures')
