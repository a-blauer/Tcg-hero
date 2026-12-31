# 1.1.0: the weapons the enemies of each zone carry (src/db.gd ZONE_WEAPONS): four to a zone, one of each kind the hero knows how to fight
# with (sword, greatsword, dagger, crossbow), each drawn as a strip of 32 angles like every other held thing (art92_people_gear.py), with
# the grip in the same place as the kind it is fought as, so the hands close on it where they should:
#   a sword kind     held by the grip under the guard, one hand
#   a great kind     two hands on the haft or the long grip, the head or blade well out beyond them
#   a dagger kind    one in each hand, by the grip
#   a bow kind       the back hand on the string (or the stock's butt), the front hand on the stave (or under the stock)
#   python3 art110_zone_weapons.py          writes assets/actors/wz_<zone>_<k>.png and a preview sheet
import os, sys, math
import numpy as np
from PIL import Image
from art92_people_gear import Canvas2, SIZES, N, RAMPS
from art92_leftover_common import P, PREVIEW

ZONES = ['meadow', 'forest', 'autumn', 'coast', 'swamp', 'fungal', 'steppe', 'desert', 'barrens', 'volcanic', 'crystal', 'tundra']
for m in ['leaf', 'copper', 'water_teal', 'foam', 'reed', 'moss_fungal', 'petal_violet', 'magic_pink', 'wheat', 'sandstone', 'salt', 'barrens', 'ember', 'fire', 'obsidian', 'basalt', 'ice', 'snow', 'crystal_pink',
          'cloth_red', 'cloth_teal', 'cloth_purple', 'cloth_orange', 'cloth_green', 'cloth_blue', 'cloth_white', 'cloth_brown', 'fur_cream', 'mud', 'lava', 'light_warm', 'leaf_autumn', 'leaf_gold', 'leaf_red', 'magic_teal', 'magic_blue', 'marble', 'petal_yellow', 'sand', 'bark_pale', 'grass_swamp', 'coal']:
    RAMPS[m] = m


def field(c):
    yy, xx = np.mgrid[0:c.S, 0:c.S]; px = xx + 0.5 - c.c; py = yy + 0.5 - c.c
    return px * c.di[0] + py * c.di[1], px * c.ni[0] + py * c.ni[1]


def blade(c, u0, u1, mat, wf, cf=None, tones=(4, 2), edge=None):
    """A blade of any outline: wf(t) is its half width and cf(t) how far its middle line is off the weapon's own, for t from 0 at u0 to 1 at
    u1. Lit on the side that faces the light, like every strip."""
    u, v = field(c); t = np.clip((u - u0) / max(0.01, u1 - u0), 0, 1)
    hw = np.vectorize(wf)(t); cen = np.vectorize(cf)(t) if cf is not None else np.zeros(t.shape)
    if c.diag: hw = np.maximum(hw, 0.95) * (hw > 0.05)
    if c.W < 1.0: hw = np.maximum(hw, 0.56 / c.W) * (hw > 0.05)                         # (2.0.0: edge on, still a pixel thick)
    m = (u >= u0) & (u <= u1) & (np.abs(v - cen) <= hw + 0.02) & (hw > 0.05)
    lit = (v - cen) * c.lit_side > 0.0
    tn = np.where(lit, tones[0], tones[1])
    if c.diag: tn = np.where(hw < 1.4, tones[0], tn)
    c.f.fill(m, mat, tn)
    if edge is not None and not c.diag: c.f.fill(m & ((v - cen) * c.lit_side > hw - 0.9) & lit, edge[0], edge[1])
    return m


def blob(c, uc, vc, ru, rv, mat, tones=(3, 2)):
    if c.L < 1.0: ru = max(ru * c.L, 0.85 * min(ru, rv)) / c.L                             # (something round stays round from every side)
    if c.W < 1.0: rv = max(rv * c.W, 0.85 * min(rv, 1.6)) / c.W
    u, v = field(c); m = ((u - uc) / ru) ** 2 + ((v - vc) / rv) ** 2 <= 1.0
    c.f.fill(m, mat, np.where((v - vc) * c.lit_side > 0, tones[0], tones[1]) if not c.diag else tones[0]); return m


def hilt(c, butt, grip_end, guard_w, trim, grip):
    c.seg(butt, butt + 1.4, trim, 1.1, (3, 2)); c.seg(butt + 1.4, grip_end, grip, 0.55, (3, 2)); c.seg(grip_end, grip_end + 1.4, trim, guard_w, (3, 2))
    return grip_end + 1.4


def taper(t, w, at=0.72, tip=0.15): return w if t < at else w + (tip - w) * (t - at) / (1.0 - at)


# ---- the sword kinds: butt at -4.0 (the hand closes at +0.5, under the guard)
def sword(c, zone):
    S = {'meadow': ('leaf', 'brass', 'wood'), 'forest': ('bark', 'leaf_dark', 'leather'), 'autumn': ('copper', 'brass', 'leather'), 'coast': ('crystal_pink', 'silver', 'cloth_teal'),
         'swamp': ('rust', 'reed', 'leather'), 'fungal': ('petal_violet', 'moss_fungal', 'cloth_purple'), 'steppe': ('steel', 'brass', 'cloth_red'), 'desert': ('gold', 'sandstone', 'cloth_teal'),
         'barrens': ('salt', 'barrens', 'leather'), 'volcanic': ('obsidian', 'ember', 'cloth_black'), 'crystal': ('crystal_blue', 'silver', 'cloth_navy'), 'tundra': ('ice', 'steel', 'cloth_blue')}[zone]
    met, trim, grip = S; gw = {'coast': 3.4, 'steppe': 2.0, 'desert': 2.2, 'crystal': 3.0}.get(zone, 2.6)
    b0 = hilt(c, -4.0, 2.0, gw, trim, grip)
    if zone == 'meadow':      # Clover Blade: a leaf-shaped blade, widest past the middle, a clover on the pommel
        blade(c, b0, 18.0, met, lambda t: 0.5 + 1.5 * math.sin(math.pi * min(1.0, t * 1.08)) ** 0.8, tones=(4, 2)); c.seg(b0, 16.0, met, 0.55, (5, 4)); c.dot(-3.4, 0, 'magic_green', 4)
    elif zone == 'forest':    # Bramble Saber: a curved back-sword, thorns along its spine
        cf = lambda t: -2.2 * t * t; blade(c, b0, 18.5, met, lambda t: taper(t, 1.15, 0.7), cf, (3, 1), edge=('leaf', 4))
        for uu in (7.0, 10.5, 14.0): c.dot(uu, -2.2 * ((uu - b0) / 15.0) ** 2 + 1.9 * c.lit_side * -1, 'leaf_dark', 3)
    elif zone == 'autumn':    # Harvest Falchion: broadens toward a clipped point
        blade(c, b0, 18.0, met, lambda t: (0.9 + 1.3 * t) if t < 0.8 else (1.94 - 1.94 * (t - 0.8) / 0.2 * 0.92), lambda t: -0.6 * t, (4, 2), edge=('brass', 4)); c.dot(-3.4, 0, 'leaf_red', 3)
    elif zone == 'coast':     # Coral Cutlass: a short broad blade behind a wide basket guard
        blade(c, b0, 16.5, met, lambda t: taper(t, 1.5, 0.75, 0.2), lambda t: -1.2 * t * t, (4, 2), edge=('foam', 3)); blob(c, 1.2, 2.2 * c.lit_side, 1.6, 0.8, trim)
    elif zone == 'swamp':     # Leech Blade: a waved blade
        blade(c, b0, 18.5, met, lambda t: taper(t, 1.05, 0.8), lambda t: 0.9 * math.sin(t * math.pi * 3.0) * (1.0 - 0.6 * t), (4, 2)); c.dot(-3.4, 0, 'magic_green', 3)
    elif zone == 'fungal':    # Mycelium Blade: a soft violet blade, pale spots down it
        blade(c, b0, 18.0, met, lambda t: taper(t, 1.25, 0.7), None, (4, 2))
        for uu in (6.0, 9.5, 13.0): c.dot(uu, 0, 'magic_pink', 4)
    elif zone == 'steppe':    # Steppe Saber: long, slim and curved
        blade(c, b0, 19.5, met, lambda t: taper(t, 0.95, 0.8, 0.12), lambda t: -3.0 * t * t, (4, 2), edge=('silver', 4)); c.dot(-3.4, 0, 'cloth_red', 3)
    elif zone == 'desert':    # Sun Khopesh: straight, then a sickle's sweep
        blade(c, b0, 9.5, met, lambda t: 0.9, None, (4, 2)); blade(c, 9.5, 18.0, met, lambda t: taper(t, 1.3, 0.75, 0.2), lambda t: -3.4 * math.sin(t * math.pi * 0.9) , (4, 2), edge=('magic_gold', 4))
    elif zone == 'barrens':   # Bone Saw: a bone blade, teeth down one edge
        blade(c, b0, 17.5, met, lambda t: taper(t, 1.2, 0.85, 0.4), None, (4, 2))
        for uu in np.arange(5.0, 17.0, 2.0): c.dot(uu, 1.9, met, 3); c.dot(uu + 0.6, 1.9, met, 2)
    elif zone == 'volcanic':  # Magma Edge: black glass with fire down its middle
        blade(c, b0, 18.5, met, lambda t: taper(t, 1.3, 0.72), None, (3, 1))
        for uu in np.arange(5.0, 16.5, 1.6): c.dot(uu, 0, 'fire' if int(uu) % 3 else 'lava', 4)
    elif zone == 'crystal':   # Prism Blade: a broad cut crystal
        blade(c, b0, 18.0, met, lambda t: 1.5 if t < 0.55 else 1.5 - 1.4 * (t - 0.55) / 0.45, None, (5, 2)); c.seg(b0, 14.0, 'light_magic', 0.55, (3, 3)); c.dot(-3.4, 0, 'crystal_pink', 3)
    else:                     # Rime Blade: ice, with a spur each side above the guard
        blade(c, b0, 18.5, met, lambda t: taper(t, 1.05, 0.72), None, (4, 2)); c.seg(b0, 15.5, 'snow', 0.55, (3, 3)); blade(c, b0 + 1.0, b0 + 3.5, met, lambda t: 2.4 * (1.0 - t), None, (4, 2))


# ---- the great kinds: butt at -9.5, two hands at -0.5 and -5.0. Everything heavy is out past +10.
def great(c, zone):
    haft = {'meadow': 'wood', 'forest': 'bark', 'autumn': 'wood_dark', 'coast': 'wood_dark', 'swamp': 'bark', 'fungal': 'bark_pale', 'steppe': 'wood', 'desert': 'sandstone', 'barrens': 'salt', 'volcanic': 'basalt', 'crystal': 'silver', 'tundra': 'wood_dark'}[zone]
    def pole(to=26.0): c.seg(-9.5, to, haft, 0.65, (3, 2)); c.seg(-9.5, -8.3, 'brass' if zone != 'barrens' else 'barrens', 1.0, (3, 2))
    def axe_head(at, reach, mat, both=False, edge=None):
        u, v = field(c)
        for side in ((-1, 1) if both else (-1,)):
            sv = v * side
            m = (sv > 0.5) & (sv <= reach) & (u >= at - 1.0 - sv * 0.55) & (u <= at + 2.6 + sv * 0.55)
            c.f.fill(m, mat, np.where(sv * side * c.lit_side > 0, 4, 2) if not c.diag else 3)
            if edge: c.f.fill(m & (sv > reach - 1.2), edge, 4)
        c.f.fill((np.abs(v) <= 1.2) & (u >= at - 0.6) & (u <= at + 2.2), mat, 3)
    if zone == 'meadow':      # Haymaker Scythe: a long snath, the blade swept back from its end
        pole(25.0); blade(c, 12.0, 25.5, 'steel', lambda t: 0.4 + 1.2 * t if t < 0.85 else 1.4, lambda t: -8.0 * (1.0 - t) ** 1.6 - 0.6, (4, 2), edge=('silver', 4))
    elif zone == 'forest':    # Woodcutter Greataxe: one great bearded blade
        pole(25.0); axe_head(19.5, 6.5, 'iron', False, 'steel')
    elif zone == 'autumn':    # Pumpkin Maul: a round orange head banded in iron
        pole(21.0); blob(c, 22.5, 0, 4.4, 4.0, 'cloth_orange', (4, 2)); c.seg(20.8, 24.2, 'leaf_autumn', 0.3, (2, 2)); blob(c, 26.6, 0, 1.0, 0.8, 'leaf_dark')
    elif zone == 'coast':     # Anchor Maul: a ship's anchor on a haft
        pole(25.0); c.seg(24.0, 26.0, 'iron', 1.0, (3, 2))
        blade(c, 18.0, 25.0, 'iron', lambda t: 0.9, lambda t: 6.0 * (1.0 - t) ** 0.5, (4, 2)); blade(c, 18.0, 25.0, 'iron', lambda t: 0.9, lambda t: -6.0 * (1.0 - t) ** 0.5, (4, 2)); c.seg(8.0, 9.4, 'iron', 2.6, (3, 2))
    elif zone == 'swamp':     # Bog Cleaver: a great square chopper
        c.seg(-9.5, 6.0, haft, 0.65, (3, 2)); c.seg(5.0, 6.6, 'reed', 2.4, (3, 2)); blade(c, 6.6, 26.0, 'rust', lambda t: 2.6 if t < 0.92 else 2.6 * (1.0 - (t - 0.92) / 0.08 * 0.5), lambda t: -1.4, (4, 2), edge=('iron', 4)); c.dot(22.0, -1.4, 'coal', 1)
    elif zone == 'fungal':    # Capbreaker: a mushroom cap for a hammer head
        pole(21.0); blade(c, 19.5, 25.5, 'petal_violet', lambda t: 5.0 * math.sqrt(max(0.0, 1.0 - t)) + 0.3, None, (4, 2))
        for vv in (-2.6, 0.0, 2.6): c.dot(21.0, vv, 'magic_pink', 4)
    elif zone == 'steppe':    # Horselord Glaive: a long curved blade on a pole, a red tassel under it
        pole(15.0); blade(c, 14.0, 27.0, 'steel', lambda t: taper(t, 1.7, 0.7, 0.2), lambda t: -2.6 * t * t, (4, 2), edge=('silver', 4)); c.seg(12.0, 14.0, 'brass', 1.2, (3, 2)); c.dot(11.5, 1.6, 'cloth_red', 3); c.dot(10.6, 2.2, 'cloth_red', 2)
    elif zone == 'desert':    # Obelisk Hammer: a block of cut stone, capped in gold
        pole(20.0); c.seg(19.0, 26.0, 'sandstone', 3.6, (4, 2)); c.seg(19.0, 20.2, 'gold', 3.9, (4, 3)); c.seg(24.8, 26.0, 'gold', 3.9, (4, 3))
    elif zone == 'barrens':   # Rib Cleaver: a great curved rib, sharpened
        c.seg(-9.5, 4.0, 'leather', 0.7, (3, 2)); blade(c, 3.0, 27.0, 'salt', lambda t: 0.9 + 1.3 * math.sin(math.pi * t) , lambda t: -4.0 * math.sin(math.pi * t * 0.9), (4, 2), edge=('snow', 3))
    elif zone == 'volcanic':  # Basalt Maul: a rough black block, fire in its cracks
        pole(20.0); c.seg(18.5, 26.0, 'obsidian', 3.8, (3, 1))
        for (uu, vv) in ((20.0, -1.5), (21.5, 0.5), (23.0, -0.5), (24.5, 1.8), (22.0, 2.4)): c.dot(uu, vv, 'fire', 4)
    elif zone == 'crystal':   # Geode Crusher: a split geode on a silver haft
        pole(20.0); blob(c, 22.5, 0, 4.2, 4.2, 'slate' if 'slate' in RAMPS else 'stone', (3, 2)); blob(c, 22.8, 0, 2.6, 2.6, 'crystal_violet', (4, 3)); c.dot(22.8, 0, 'light_magic', 3); c.dot(23.8, 1.0, 'crystal_pink', 4)
    else:                     # Glacier Greataxe: two blades of ice
        pole(25.0); axe_head(19.5, 6.0, 'ice', True, 'snow')


# ---- the dagger kinds: butt at -3.6, one in each hand
def dagger(c, zone):
    S = {'meadow': ('steel', 'brass', 'wood'), 'forest': ('leaf_dark', 'bark', 'leather'), 'autumn': ('copper', 'brass', 'wood_dark'), 'coast': ('foam', 'silver', 'cloth_teal'), 'swamp': ('reed', 'rust', 'leather'),
         'fungal': ('magic_pink', 'moss_fungal', 'cloth_purple'), 'steppe': ('steel', 'brass', 'cloth_red'), 'desert': ('gold', 'sandstone', 'cloth_black'), 'barrens': ('salt', 'barrens', 'leather'),
         'volcanic': ('ember', 'obsidian', 'cloth_black'), 'crystal': ('crystal_blue', 'silver', 'cloth_navy'), 'tundra': ('ice', 'steel', 'cloth_blue')}[zone]
    met, trim, grip = S
    c.seg(-3.6, -2.4, trim, 0.9, (3, 2)); c.seg(-2.4, 1.6, grip, 0.55, (3, 2)); c.seg(1.6, 2.8, trim, 1.7, (3, 2)); b0 = 2.8
    if zone in ('meadow', 'steppe'):        # shears' blades / kukris: a forward-bent chopping knife
        blade(c, b0, 12.5, met, lambda t: 0.6 + 1.0 * math.sin(math.pi * min(1.0, t * 1.15)), lambda t: 2.0 * t * t if zone == 'steppe' else 0.0, (4, 2), edge=('silver', 4))
    elif zone in ('autumn', 'desert'):      # sickles / stings: a hook
        blade(c, b0, 12.0, met, lambda t: taper(t, 0.95, 0.7, 0.15), lambda t: -4.2 * t ** 2.2, (4, 2), edge=('brass' if zone == 'autumn' else 'magic_gold', 4))
    elif zone in ('forest', 'swamp', 'tundra', 'volcanic'):      # fangs: a thick curved tooth
        blade(c, b0, 12.0, met, lambda t: 1.3 * (1.0 - t) ** 0.7 + 0.15, lambda t: -1.6 * t * t, (4, 2))
        if zone == 'volcanic': c.dot(5.0, 0, 'fire', 4); c.dot(7.0, -0.3, 'fire', 4)
        if zone == 'swamp': c.dot(11.0, -1.6, 'magic_green', 4)
    elif zone == 'barrens':                 # talons: three claws from the fist
        for off in (-1.6, 0.0, 1.6): blade(c, b0, 11.5 - abs(off), met, lambda t: 0.55 * (1.0 - 0.6 * t), lambda t, o=off: o - 1.4 * t * t, (4, 2))
    elif zone == 'fungal':                  # needles: long and thin
        blade(c, b0, 13.0, met, lambda t: 0.5, None, (4, 3)); c.dot(13.0, 0, 'magic_teal', 4)
    elif zone == 'coast':                   # shell knives: a broad fluted blade
        blade(c, b0, 11.5, met, lambda t: 0.4 + 1.5 * math.sin(math.pi * t) ** 0.7, None, (4, 2)); c.seg(b0, 10.0, 'crystal_pink', 0.55, (3, 3))
    else:                                   # shards: a splinter of crystal
        blade(c, b0, 12.5, met, lambda t: 1.2 if t < 0.3 else 1.2 * (1.0 - (t - 0.3) / 0.7) + 0.1, lambda t: 0.4 * t, (5, 2)); c.dot(5.0, 0, 'light_magic', 3)


def prod(c, u, n, curve, mat, string, back, thick=False):
    """1.13.0: the arms of a crossbow, n pixels to a side, bent back, and the string drawn from their tips to where the nut holds it."""
    for side in (-1, 1):
        lit = side == c.lit_side or c.diag
        for k in range(n):
            uu = u - k * k * curve; x, y = c.at(uu, side * (k + 0.5)); c.f.put(x, y, mat, 4 if lit else 3)
            if thick or c.diag: x2, y2 = c.at(uu - 0.8, side * (k + 0.5)); c.f.put(x2, y2, mat, 3 if lit else 2)
        tip = u - (n - 1) ** 2 * curve
        for k in range(0, n * 2):
            t = k / float(n * 2 - 1); x, y = c.at(back + (tip - back) * t - 0.8, side * (0.5 + (n - 1) * t))
            if c.f.m[y, x] == '': c.f.put(x, y, string, 3)


# ---- the bow kinds: butt at -5.0; the back hand at 0, the front hand at +6
def bow(c, zone):
    kind = {'meadow': 'bow', 'forest': 'bow', 'autumn': 'xbow', 'coast': 'harpoon', 'swamp': 'pipe', 'fungal': 'tube', 'steppe': 'bow', 'desert': 'xbow', 'barrens': 'bow', 'volcanic': 'tube', 'crystal': 'staff', 'tundra': 'bow'}[zone]
    wood = {'meadow': 'wood_light', 'forest': 'bark', 'autumn': 'wood_dark', 'coast': 'wood_dark', 'swamp': 'reed', 'fungal': 'moss_fungal', 'steppe': 'wheat', 'desert': 'gold', 'barrens': 'salt', 'volcanic': 'obsidian', 'crystal': 'silver', 'tundra': 'ice'}[zone]
    acc = {'meadow': 'petal_yellow', 'forest': 'leaf', 'autumn': 'leaf_red', 'coast': 'foam', 'swamp': 'magic_green', 'fungal': 'magic_pink', 'steppe': 'cloth_red', 'desert': 'magic_gold', 'barrens': 'barrens', 'volcanic': 'fire', 'crystal': 'light_magic', 'tundra': 'snow'}[zone]
    if kind == 'bow':         # the stave stands across the aim at the front hand; the string comes back to the back hand; an arrow lies on it
        reach = 10 if zone in ('forest', 'tundra') else 9; curve = 0.085 if zone != 'steppe' else 0.06
        for side in (-1, 1):
            for k in range(0, reach):
                uu = 6.6 - k * k * curve      # the steppe's horn bow curls forward at its tips
                x, y = c.at(uu, side * (k + 0.5)); c.f.put(x, y, wood, 4 if (side == c.lit_side or c.diag) else 2)
                x2, y2 = c.at(uu - 0.8, side * (k + 0.5)); c.f.put(x2, y2, wood, 3 if (side == c.lit_side or c.diag) else 2)
        tip_u = 6.6 - (reach - 1) ** 2 * curve
        for side in (-1, 1):
            for k in range(0, reach):
                t = k / float(reach - 1); x, y = c.at(0.2 + (tip_u - 0.2) * t - 0.8, side * (k + 0.5) * 1.0)
                if c.f.m[y, x] == '': c.f.put(x, y, 'straw', 2)
        c.seg(-0.5, 12.5, 'wood_light', 0.55, (3, 3)); blade(c, 12.0, 14.5, 'steel', lambda t: 1.1 * (1.0 - t) + 0.1, None, (4, 3)); c.dot(-0.6, 0.8, acc, 3); c.dot(-0.6, -0.8, acc, 3)
        c.dot(6.4, 0, acc, 4)
    elif kind == 'xbow':      # a crossbow of the zone's own make
        c.seg(-5.0, 13.0, wood, 1.0, (3, 2)); c.seg(-5.0, -1.0, wood, 1.6, (3, 2))
        for side in (-1, 1):
            for k in range(0, 8):
                x, y = c.at(11.0 - k * k * 0.05, side * (k + 0.5)); c.f.put(x, y, 'copper' if zone == 'autumn' else 'sandstone', 4 if (side == c.lit_side or c.diag) else 3)
                if c.diag: x2, y2 = c.at(10.3 - k * k * 0.05, side * (k + 0.5)); c.f.put(x2, y2, 'copper' if zone == 'autumn' else 'sandstone', 4)
        for k in range(-6, 7):
            x, y = c.at(7.6, k + 0.5)
            if c.f.m[y, x] == '': c.f.put(x, y, 'straw', 2)
        c.seg(3.0, 10.4, 'steel', 0.55, (4, 4)); c.dot(12.0, 0, acc, 4); c.dot(-3.0, 0, acc, 3)
    elif kind == 'harpoon':   # 1.13.0: a crossbow of ship's timber, with a barbed harpoon in it as long as an arm and its line coiled at the butt (it had no bow at all)
        c.seg(-5.0, 11.0, wood, 1.3, (3, 2)); c.seg(-5.0, -1.0, wood, 2.0, (3, 2)); prod(c, 9.0, 9, 0.050, 'silver', 'foam', 2.4, True); c.seg(1.0, 15.0, 'steel', 0.55, (4, 4))
        blade(c, 13.2, 17.0, 'steel', lambda t: 2.0 * (1.0 - t) + 0.1, None, (4, 2)); c.dot(12.6, 2.0, 'steel', 3); c.dot(12.6, -2.0, 'steel', 3); blob(c, -3.4, 0, 1.3, 1.3, 'straw'); c.seg(5.0, 6.0, 'brass', 1.7, (3, 2))
    elif kind == 'pipe':      # 1.13.0: the Reed Crossbow: a stock of reeds bound together, two green canes bent for a bow, a leaf at each tip, and a thorn for a bolt (it was a plain tube)
        c.seg(-5.0, 12.0, wood, 1.4, (4, 2)); c.seg(-5.0, -1.2, wood, 2.0, (3, 2)); prod(c, 9.6, 9, 0.075, 'leaf', 'straw', 3.2, True)
        for uu in (-1.4, 4.6, 8.8): c.seg(uu, uu + 1.0, 'rust', 1.8, (3, 2))
        for side in (-1, 1): c.dot(3.0, side * 9.4, acc, 4); c.dot(4.0, side * 9.9, acc, 3)
        c.seg(3.0, 13.4, 'bark', 0.5, (3, 3)); blade(c, 12.6, 15.6, acc, lambda t: 1.2 * (1.0 - t) + 0.1, None, (4, 3))
    elif kind == 'tube':      # a launcher: a fat barrel on a stock, something round in its mouth
        c.seg(-5.0, 4.0, 'wood_dark', 1.0, (3, 2)); c.seg(-5.0, -1.5, 'wood_dark', 1.7, (3, 2)); c.seg(2.0, 12.5, wood, 2.3, (4, 2)); c.seg(11.3, 12.8, 'ember' if zone == 'volcanic' else 'petal_violet', 2.7, (3, 2))
        c.mouth(12.8, 2.9, 'ember' if zone == 'volcanic' else 'petal_violet', 'ink'); blob(c, 13.4, 0, 1.6, 1.6, acc, (4, 3)); c.seg(4.0, 5.0, 'brass', 2.6, (3, 2))
    else:                     # 1.13.0: the Lightcaster: a silver crossbow strung with light, its arms two long crystals, and a third for a bolt
        c.seg(-5.0, 11.0, wood, 1.1, (4, 2)); c.seg(-5.0, -1.6, 'crystal_blue', 1.7, (4, 3)); prod(c, 9.6, 8, 0.055, 'crystal_violet', 'light_magic', 3.0, True)
        for side in (-1, 1): c.dot(6.4, side * 8.4, 'crystal_pink', 4); c.dot(5.6, side * 8.9, 'crystal_pink', 5)
        blade(c, 3.0, 15.5, 'crystal_blue', lambda t: 0.9 if t < 0.7 else 0.9 * (1.0 - (t - 0.7) / 0.3) + 0.1, None, (5, 3)); c.dot(13.0, 0, acc, 3); c.seg(5.5, 6.5, 'crystal_pink', 1.5, (3, 2))


KINDS = [('sword', sword), ('greatsword', great), ('dagger', dagger), ('crossbow', bow)]


def draw(zone, k, ang):
    base, fn = KINDS[k]; c = Canvas2(SIZES[base], ang); fn(c, zone); return c.img()


def strip(zone, k):
    S = SIZES[KINDS[k][0]]; out = Image.new('RGBA', (S * N, S))
    for i in range(N): out.alpha_composite(draw(zone, k, i * 2 * math.pi / N), (i * S, 0))
    return out


if __name__ == '__main__':
    only = [a for a in sys.argv[1:] if a in ZONES] or ZONES; out_dir = P('assets/actors'); rows = []
    for z in only:
        for k in range(4):
            st = strip(z, k); S = st.height
            if '--look' not in sys.argv: st.save(os.path.join(out_dir, 'wz_%s_%d.png' % (z, k)))
            rows.append((z, k, st))
    # the preview: each weapon at eight angles, 3x
    W = max(60 * 8 for _ in rows); sheet = Image.new('RGBA', (60 * 8 * 4 * 3, 62 * len(only) * 3), (70, 110, 70, 255))
    for i, (z, k, st) in enumerate(rows):
        S = st.height; zi = only.index(z)
        for a in range(8):
            cell = st.crop((a * 4 * S, 0, a * 4 * S + S, S)).resize((S * 3, S * 3), Image.NEAREST)
            sheet.alpha_composite(cell, ((k * 8 + a) * 60 * 3 + (60 - S) * 3 // 2, zi * 62 * 3 + (60 - S) * 3 // 2))
    os.makedirs(PREVIEW, exist_ok=True); sheet.save(os.path.join(PREVIEW, 'zone_weapons.png')); print('wrote', len(rows), 'strips; preview in', PREVIEW)
