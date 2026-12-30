# 1.12.0: five new kinds of weapon (bows, throwing axes, hand cannons, staffs, wands with a tome), in six grades each, and what the zones add to them.
# Strips of 32 angles like every other held thing (art92_people_gear.py), the grip at the cell's middle. A bow's strip has five rows: at rest, an arrow
# on the string, and three steps of the draw; the string is a line of light with no outline of its own.
#   python3 art220_arms.py            installs everything into assets/actors
#   python3 art220_arms.py look       draws a sheet of them all to /tmp/arms.png
import os, sys, math
import numpy as np
from PIL import Image
from art92_people_gear import Canvas2, GRADES, BLADE, RAMPS, N, Fig, PAL
from art110_zone_weapons import field, blade, blob
from art92_leftover_common import P

CELL = {'bow': 48, 'axes': 30, 'cannon': 48, 'staff': 72, 'wand': 34}
for m in ['wood_light', 'petal_yellow', 'cloth_pink', 'petal_white', 'petal_red', 'petal_blue', 'petal_violet', 'leaf', 'leaf_red', 'leaf_autumn', 'fire', 'ember', 'light_warm', 'salt', 'ice', 'foam', 'water_teal', 'magic_teal', 'magic_pink', 'magic_blue',
          'crystal_pink', 'obsidian', 'lava', 'moss_fungal', 'cloth_red', 'cloth_white', 'cloth_green', 'cloth_teal', 'cloth_purple', 'cloth_brown', 'cloth_orange', 'copper', 'wheat', 'sandstone', 'basalt', 'silver', 'reed', 'neutral', 'coal', 'bark', 'gold']:
    try: PAL.ramp(m); RAMPS.setdefault(m, m)
    except Exception: pass


def polar(c, u, v): return c.at(u, v)

def curve(c, pts, mat, tones=(3, 2), thick=1.0):
    """A bent bar through (u, v) points, thick px across, lit on the side toward the light."""
    yy, xx = np.mgrid[0:c.S, 0:c.S]; px = xx + 0.5 - c.c; py = yy + 0.5 - c.c                    # 1.29.1: measured on the screen, so that a bar is as thick from every side
    best = np.full(px.shape, 99.0); side = np.zeros(px.shape)
    for (u0, v0), (u1, v1) in zip(pts[:-1], pts[1:]):
        A = c.d * u0 + c.n * v0; B = c.d * u1 + c.n * v1; du, dv = B - A; L = max(0.001, du * du + dv * dv); t = np.clip(((px - A[0]) * du + (py - A[1]) * dv) / L, 0, 1)
        ox = px - A[0] - du * t; oy = py - A[1] - dv * t; d = np.hypot(ox, oy); near = d < best      # which way is up-left on the screen from the bar's middle line
        side = np.where(near, -(ox + oy * 1.2), side); best = np.where(near, d, best)
    m = best <= thick; c.f.fill(m, mat, np.where(side > -0.15, tones[0], tones[1])); return m

def line_px(img, a, b, col):
    n = max(abs(b[0] - a[0]), abs(b[1] - a[1]), 1)
    for i in range(n + 1):
        x = int(round(a[0] + (b[0] - a[0]) * i / n)); y = int(round(a[1] + (b[1] - a[1]) * i / n))
        if 0 <= x < img.width and 0 <= y < img.height and img.getpixel((x, y))[3] == 0: img.putpixel((x, y), tuple(col) + (255,))

# ---------------------------------------------------------------- bows
PULL = [0.0, 3.0, 5.5, 8.0, 10.0]                      # how far back the string is in each row (src/hold_pose.gd BOW_PULL)
BOWS = {      # stave, tips, grip, accent, half length, how it bends, how its tips curl forward, the arrow's fletching
    1: ('wood', 'wood_dark', 'leather', None, 11.5, 3.0, 0.0, 'cloth_white'), 2: ('wood_dark', 'iron', 'leather', None, 11.5, 3.0, 2.2, 'cloth_red'), 3: ('leather', 'steel', 'cloth_navy', 'brass', 12.5, 3.2, 1.6, 'cloth_white'),
    4: ('mithril', 'silver', 'cloth_navy', 'crystal_blue', 13.0, 3.4, 2.4, 'petal_blue'), 5: ('leaf_dark', 'leaf_dark', 'cloth_black', 'magic_green', 13.0, 3.0, 2.8, 'leaf'), 6: ('adamant', 'gold', 'cloth_navy', 'magic_gold', 13.5, 3.6, 3.0, 'petal_yellow'),
    'meadow': ('wood_light', 'cloth_pink', 'cloth_green', 'petal_yellow', 9.5, 2.8, 1.8, 'petal_yellow'), 'forest': ('bark', 'leaf', 'leather', 'leaf', 14.5, 3.0, 0.0, 'leaf'), 'steppe': ('wheat', 'cloth_red', 'leather', 'cloth_red', 10.5, 2.6, 3.4, 'cloth_red'),
    'barrens': ('salt', 'salt', 'cloth_brown', 'magic_violet', 12.0, 3.0, 2.4, 'cloth_brown'), 'tundra': ('ice', 'foam', 'cloth_navy', 'foam', 12.5, 3.2, 1.6, 'cloth_white')}

STRING = None                                          # another colour for the string (the menus' pictures lie on cream paper)
def arrow_on(c, u0, shaft, head, fletch):
    """One pixel of shaft, a barbed head and a fletching, from the nock at u0."""
    for q in range(2, 30): x, y = c.at(u0 + q * 0.5, 0.0); c.f.put(x, y, shaft, 4 if q % 7 else 3)
    for s in (-1, 1):
        for q, w in ((0.6, 1.2), (1.4, 1.2), (2.4, 1.0)): x, y = c.at(u0 + q, s * w); c.f.put(x, y, fletch, 4 if s == c.lit_side or c.diag else 2)
        x, y = c.at(u0 + 14.0, s * 1.0); c.f.put(x, y, head, 4 if s == c.lit_side or c.diag else 3)
    for q in (14.0, 14.8, 15.6): x, y = c.at(u0 + q, 0.0); c.f.put(x, y, head, 5)
    if c.VIEW is not None and abs(math.cos(c.a)) < 0.45:                                          # 1.29.1: end on: a point coming at you (or the fletching, going away)
        x, y = c.at(u0 + (15.2 if math.sin(c.a) > 0 else 1.0), 0.0)
        for dx, dy, t in ((0, 0, 5), (-1, 0, 4), (1, 0, 4), (0, -1, 4), (0, 1, 3)): c.f.put(x + dx, y + dy, head if math.sin(c.a) > 0 else fletch, t)

def bow(k, ang, row):
    c = Canvas2(CELL['bow'], ang); wood, tip, grip, acc, R, bend, curl, fletch = BOWS[k]; pull = PULL[row]
    flex = pull / 10.0; R2 = R - 1.6 * flex; b = bend + 2.6 * flex
    def at(t): return (-b * t ** 1.8 + curl * max(0.0, t - 0.68) / 0.32 * (1.0 - 0.45 * flex), R2 * t)
    met = wood; hi, lo = (4, 2) if wood in ('mithril', 'ice', 'salt', 'adamant') else (4, 2)
    for s in (-1, 1): curve(c, [(at(t)[0], s * at(t)[1]) for t in np.linspace(0, 1, 9)], met, (hi, lo), 1.05)
    for s in (-1, 1):
        u, v = at(1.0); curve(c, [(at(0.84)[0], s * at(0.84)[1]), (u, s * v)], tip, (4, 2), 1.05)
        if acc and k != 'forest': u5, v5 = at(0.55); x, y = c.at(u5, s * v5); c.f.put(x, y, acc, 4)
    curve(c, [(0, -2.4), (0, 2.4)], grip, (3, 2), 1.25)
    if k == 'forest':
        for s, t in ((-1, 0.45), (1, 0.6), (1, 0.9)):
            u, v = at(t); blob(c, u + 1.6, s * v, 1.3, 1.0, 'leaf', (4, 3))
    if k == 'meadow':
        for s in (-1, 1): u, v = at(0.5); blob(c, u + 0.8, s * v, 1.5, 1.5, 'petal_white', (4, 3)); x, y = c.at(u + 0.8, s * v); c.f.put(x, y, 'petal_yellow', 3)
    if k == 'barrens':
        for s in (-1, 1):
            for t in (0.3, 0.6): u, v = at(t); blade(c, u + 0.5, u + 3.2, 'salt', lambda q: 0.9 * (1 - q) + 0.1, lambda q, vv=s * v: vv, (4, 3))
    if k == 'tundra':
        for s in (-1, 1): u, v = at(0.62); blade(c, u + 0.5, u + 3.6, 'foam', lambda q: 0.9 * (1 - q) + 0.1, lambda q, vv=s * v: vv, (4, 3))
    if row > 0:                                                                                  # the arrow on the string
        arrow_on(c, -pull, 'wood' if k not in ('tundra', 'barrens') else ('ice' if k == 'tundra' else 'wood_dark'), 'steel' if k != 'barrens' else 'salt', fletch)
    img = c.img(); sc = PAL.col(*STRING) if STRING else (PAL.col('straw', 4) if k != 'tundra' else PAL.col('foam', 2)); nock = c.at(-pull if row > 0 else at(1.0)[0], 0.0)
    for s in (-1, 1): line_px(img, c.at(at(1.0)[0] - 0.2, s * at(1.0)[1]), nock, sc[:3])
    return img

# ---------------------------------------------------------------- throwing axes (and what flies like them)
def axes(k, ang, _row=0):
    c = Canvas2(CELL['axes'], ang)
    if k == 'meadow':                                                                             # a horseshoe, held by its bend
        u, v = field(c); r = np.hypot((u - 4.6) / 1.05, v); ring = (r <= 5.6) & (r >= 2.9) & (u <= 7.6); lit = (v * c.lit_side > 0) | (u < 1.5)
        c.f.fill(ring, 'iron', np.where(lit, 4, 2)); 
        for a in (-1.15, -0.55, 0.55, 1.15): x, y = c.at(4.6 - math.cos(a) * 4.2, math.sin(a) * 4.2 * (1 if a else 1)); c.f.put(x, y, 'iron', 1)
        for s in (-1, 1): blob(c, 7.4, s * 4.0, 1.3, 1.4, 'brass', (4, 3))
        return c.img()
    met, trim, grip, acc = GRADES[k] if isinstance(k, int) else ('steel', 'leaf', 'bark', 'leaf'); hi, lo, gl = BLADE[k] if isinstance(k, int) else (4, 2, 5)
    wood = grip if k not in (1, 2, 3) else ('wood', 'wood_dark', 'wood_dark')[k - 1]
    c.seg(-4.6, 9.6, wood, 0.7, (3, 2)); c.seg(-1.6, 1.8, 'leather' if k != 'forest' else 'cloth_green', 0.9, (3, 2)); c.seg(-5.2, -4.0, trim, 1.1, (3, 2))
    u, v = field(c); double = k in (4, 6)
    for s in ((-1, 1) if double else (-1,)):
        vv = v * -s; e = 6.0 if not double else 5.0
        bl = (vv > 0.5) & (vv <= e) & (u >= 6.4 - (vv - 0.5) * (0.62 if k != 'forest' else 0.2)) & (u <= 9.2 + (vv - 0.5) * 0.30)
        c.f.fill(bl, met, np.where(v * c.lit_side > 0, hi - 1 if hi > 3 else hi, lo)); c.f.fill(bl & (vv > e - 1.1), met if met != 'iron' else 'steel', 5 if met != 'iron' else 4)
    if not double: c.f.fill((v > 0.6) & (v <= 2.3) & (u >= 6.4) & (u <= 8.9), met, 3)
    c.f.fill((np.abs(v) <= 1.2) & (u >= 5.8) & (u <= 9.6), trim if k != 1 else 'iron', np.where(v * c.lit_side > 0, 3, 2))
    if acc: c.dot(7.8, 0, acc, 4 if acc != 'crystal_blue' else 3)
    if k == 'forest': blob(c, -5.4, 1.4, 1.2, 1.2, 'leaf', (4, 3))
    return c.img()

# ---------------------------------------------------------------- hand cannons: the butt behind the first hand, the second under the barrel
def cannon(k, ang, _row=0):
    c = Canvas2(CELL['cannon'], ang)
    if k == 'autumn':                                                                             # a long gourd, ribbed, its flower end cut open for a muzzle
        c.seg(-6.0, 1.0, 'wood_dark', 1.3, (3, 2)); c.seg(-6.4, -3.0, 'wood_dark', 2.0, (3, 2))
        blade(c, 0.0, 14.0, 'cloth_orange', lambda t: 3.4 if t < 0.35 else (2.2 if t < 0.72 else 2.2 + (t - 0.72) * 7.0), None, (4, 2))
        u, v = field(c)
        for vv in (-1.6, 1.6): c.f.fill((np.abs(v - vv) < 0.5) & (u > 1.0) & (u < 9.0) & c.f.filled(), 'cloth_orange', 1)
        c.seg(13.0, 15.0, 'leaf', 3.6, (4, 2)); c.mouth(15.0, 3.9, 'leaf', 'wood_dark'); c.seg(-0.6, 1.0, 'brass', 2.4, (4, 2)); blob(c, 3.0, -3.0 * c.lit_side * 0 - 3.4, 1.2, 1.2, 'leaf', (4, 3)); return c.img()
    if k == 'desert':                                                                             # Sunshot: gold, with a sun round its mouth
        c.seg(-6.0, 1.0, 'wood_dark', 1.3, (3, 2)); c.seg(-6.4, -3.0, 'wood_dark', 2.0, (3, 2)); c.seg(0.0, 12.0, 'gold', 2.3, (4, 2)); c.seg(3.4, 5.0, 'cloth_red', 2.7, (3, 2)); c.seg(8.0, 9.2, 'cloth_red', 2.7, (3, 2))
        c.seg(11.4, 13.0, 'magic_gold', 3.4, (4, 3)); [blade(c, 12.4, 15.8, 'magic_gold', lambda t: 1.3 * (1 - t) + 0.2, lambda t, q=vv: q * (0.85 + 0.35 * t), (4, 3)) for vv in (-3.6, 0.0, 3.6)]; c.mouth(13.2, 3.7, 'magic_gold', 'wood_dark')
        return c.img()
    if k == 'volcanic':                                                                           # Firespitter: basalt, cracked with fire, a mouth of embers
        c.seg(-6.0, 1.0, 'obsidian', 1.4, (3, 2)); c.seg(-6.4, -3.0, 'obsidian', 2.0, (3, 2)); blade(c, 0.0, 14.0, 'basalt', lambda t: 2.6 + (0.0 if t < 0.7 else (t - 0.7) * 4.0), None, (3, 2))
        for u0, vv in ((2, 1), (4, -1), (6, 1), (8, 0), (10, -1)): c.dot(u0, vv, 'lava', 3); c.dot(u0 + 1, vv * 0.4, 'lava', 4)
        c.seg(13.4, 14.6, 'fire', 2.6, (4, 3)); c.mouth(14.6, 3.4, 'basalt', 'fire', (3, 4)); return c.img()
    if k == 'fungal':                                                                             # the Puffball Launcher: a stem with a round cap swelling at its mouth
        c.seg(-6.0, 6.0, 'salt', 1.5, (4, 3)); c.seg(-6.4, -3.4, 'moss_fungal', 2.1, (3, 2)); blob(c, 9.4, 0, 5.0, 4.6, 'magic_pink', (3, 2)); c.seg(12.6, 14.6, 'salt', 2.2, (4, 3))
        for u0, vv in ((7, -2), (8, 2), (10, 0), (11, -3), (10.6, 3)): c.dot(u0, vv, 'petal_white', 4)
        c.seg(3.6, 5.0, 'salt', 2.4, (4, 3)); c.mouth(14.6, 2.7, 'salt', 'moss_fungal'); return c.img()
    met, trim, _g, acc = GRADES[k]; hi, lo, gl = BLADE[k]; wood = 'wood' if k < 3 else ('wood_dark' if k < 6 else 'cloth_navy')
    c.seg(-6.0, 7.0, wood, 1.25, (3, 2)); c.seg(-7.0, -2.6, wood, 2.0, (3, 2)); c.seg(-7.4, -6.4, trim if trim != 'rust' else 'iron', 2.2, (3, 2))
    flare = {1: 3.2, 2: 3.8, 3: 3.0, 4: 3.4, 5: 3.4, 6: 3.9}[k]; body = {1: 2.0, 2: 2.0, 3: 2.3, 4: 2.2, 5: 2.5, 6: 2.4}[k]
    blade(c, 0.4, 14.5, met, lambda t: body if t < 0.72 else body + (flare - body) * (t - 0.72) / 0.28, None, (hi, lo))
    if not c.diag: c.seg(1.4, 11.0, met, 0.3, (gl, hi), None, None) if False else None
    band = 'brass' if k < 4 else trim
    for u0 in (1.2, 6.4) + ((10.2,) if k >= 3 else ()): c.seg(u0, u0 + 1.3, band, body + 0.35, (4, 2))
    c.seg(14.0, 15.0, band if k > 1 else met, flare + 0.2, (4, 2)); c.mouth(15.0, flare + 0.4, band if k > 1 else met, 'iron'); c.f.fill(field(c)[0] > 99, met, 0)
    x, y = c.at(2.6, -(body + 0.9) * 1.0); c.f.put(x, y, 'iron', 2)                                # the pan the fuse goes in
    if acc:
        for u0 in (4.4, 9.0): c.dot(u0, 0, acc, 4 if acc != 'crystal_blue' else 3)
    return c.img()

# ---------------------------------------------------------------- staffs
def gem(c, u0, ru, rv, mat, tones=(4, 2), glint=True):
    blob(c, u0, 0, ru, rv, mat, tones)
    if glint: x, y = c.at(u0, 0); c.f.put(x, y, mat, 5 if len(PAL.ramp(mat)) > 5 else 4)

def hung(img, c, u, tpl, legend, drop=1):
    """Something that hangs straight down from the staff's end, whichever way the staff points."""
    x, y = c.at(u, 0); f = Fig(RAMPS, c.S, c.S); f.blit(tpl, x - len(tpl[0]) // 2, y + drop, 'gold', legend); o = f.render(); img.alpha_composite(o); return img
LANTERN = ['..bb..', '.bbbb.', '.bwyb.', '.byyb.', '.byob.', '.bbbb.', '..bb..']
LANTERN_L = {'b': ('wood_dark', 2), 'w': ('light_warm', 2), 'y': ('fire', 4), 'o': ('fire', 3)}
SKULL = ['.www.', 'wwwww', 'wkwkw', 'wwwww', '.wkw.']

def staff(k, ang, _row=0):
    c = Canvas2(CELL['staff'], ang); hung_t = None
    if isinstance(k, int):
        met, trim, _g, acc = GRADES[k]; hi, lo, gl = BLADE[k]; wood = {1: 'wood', 2: 'wood_dark', 3: 'steel', 4: 'cloth_navy', 5: 'leaf_dark', 6: 'cloth_navy'}[k]
        c.seg(-15.0, 13.5, wood, 0.95, (3, 2)); c.seg(-1.8, 1.8, 'leather' if k < 4 else 'cloth_purple', 1.2, (3, 2)); c.seg(-8.6, -5.4, 'leather' if k < 4 else 'cloth_purple', 1.2, (3, 2))
        c.seg(-16.0, -13.6, met if k > 1 else 'wood_dark', 1.3, (hi, lo)); G = {1: 'crystal_blue', 2: 'petal_blue', 3: 'crystal_blue', 4: 'magic_teal', 5: 'magic_green', 6: 'magic_gold'}[k]
        if k == 1: curve(c, [(12, 0), (15, -2.6), (18.5, -2.4), (20.5, 0.2), (19.4, 2.6), (17.2, 2.9)], 'wood', (3, 2), 1.1); gem(c, 17.0, 1.9, 1.9, G)
        elif k == 2: curve(c, [(12, 0), (14, -3.2), (18, -4.0), (21, -1.6), (21.2, 1.6), (19, 3.4), (16.6, 2.4)], 'iron', (4, 2), 1.05); gem(c, 17.2, 2.0, 1.8, G)
        elif k == 3: c.seg(12.0, 14.4, 'brass', 2.4, (4, 2)); gem(c, 17.6, 3.2, 2.7, G); [curve(c, [(14, s * 2.6), (17, s * 3.8), (20.4, s * 2.6)], 'steel', (4, 2), 0.95) for s in (-1, 1)]
        elif k == 4: c.seg(12.0, 13.4, 'silver', 2.6, (4, 2)); [curve(c, [(13, s * 1.4), (15.4, s * 4.2), (19.0, s * 4.4), (22.0, s * 2.2)], 'mithril', (4, 2), 1.0) for s in (-1, 1)]; gem(c, 18.0, 2.9, 1.9, G)
        elif k == 5: c.seg(11.6, 13.6, 'leaf_dark', 2.6, (3, 1)); [blade(c, 13.0, 19.5 + (3.0 if vv == 0 else 0.0), 'magic_green', lambda t: 1.5 * (1 - t) + 0.2, lambda t, q=vv: q * (0.6 + 0.8 * t), (4, 2)) for vv in (-3.0, 3.0, 0.0)]
        else:
            c.seg(12.0, 13.6, 'gold', 2.8, (4, 2)); u, v = field(c); r = np.hypot(u - 18.0, v); c.f.fill((r <= 5.0) & (r >= 3.4), 'adamant', np.where(v * c.lit_side > 0, 4, 2))
            for a in range(4): curve(c, [(18.0, 0), (18.0 + math.cos(a * math.pi / 2) * 3.2, math.sin(a * math.pi / 2) * 3.2)], 'magic_gold', (4, 3), 0.75)
            c.dot(18.0, 0, 'magic_gold', 5)
        return c.img()
    wood = {'forest': 'bark', 'autumn': 'wood_dark', 'swamp': 'reed', 'steppe': 'wheat', 'barrens': 'salt', 'crystal': 'silver'}[k]
    c.seg(-15.5, 13.5, wood, 0.95, (3 if k != 'barrens' else 4, 2)); c.seg(-1.8, 1.8, 'leather', 1.2, (3, 2)); c.seg(-8.6, -5.4, 'leather', 1.2, (3, 2))
    if k == 'forest':
        for s, q in ((-1, 3.6), (1, 3.0)): curve(c, [(11, 0), (14, s * q), (18.5, s * (q + 1.0)), (21.5, s * 1.6)], 'bark', (4, 2), 1.05)
        gem(c, 17.2, 2.4, 2.0, 'magic_green')
        for u0, v0 in ((15, -5.4), (21.6, 3.4), (12.4, 3.2), (6.0, -2.0)): blob(c, u0, v0, 1.7, 1.2, 'leaf', (4, 3))
    elif k == 'autumn': curve(c, [(12, 0), (15.6, -0.4), (18.0, 0.0)], wood, (3, 2), 1.0); blob(c, 9.0, 1.6, 1.4, 1.2, 'leaf_red', (4, 3)); blob(c, 11.4, -1.8, 1.4, 1.2, 'leaf_autumn', (4, 3)); return hung(c.img(), c, 17.5, LANTERN, LANTERN_L)
    elif k == 'swamp':
        curve(c, [(11, 0), (15, -3.0), (19, -2.6), (21, 0.6), (19.6, 3.4)], 'reed', (3, 2), 1.1); gem(c, 16.8, 2.1, 1.9, 'magic_green'); img = c.img()
        for u0, n_ in ((20.6, 6), (18.6, 5), (14.6, 4)):                                             # willow leaves hanging
            x, y = c.at(u0, 0.0 if u0 > 20 else -2.6)
            for q in range(n_):
                for dx, t in ((0, 3), (1, 2)):
                    if 0 <= x + dx < c.S and 0 <= y + 1 + q < c.S and img.getpixel((x + dx, y + 1 + q))[3] == 0: img.putpixel((x + dx, y + 1 + q), tuple(PAL.col('leaf', t))[:3] + (255,))
        return img
    elif k == 'steppe':
        u, v = field(c); r = np.hypot(u - 17.4, v); c.f.fill((r <= 4.6) & (r >= 3.0), 'wood_light', np.where(v * c.lit_side > 0, 4, 2)); gem(c, 17.4, 1.7, 1.7, 'foam', (2, 1), False); c.dot(17.4, 0, 'petal_blue', 3); c.seg(11.6, 13.2, 'cloth_red', 1.7, (3, 2)); img = c.img()
        for vv, col in ((-3.4, 'cloth_red'), (0.0, 'cloth_white'), (3.4, 'cloth_red')):                 # feathers on cords, blowing
            x, y = c.at(15.0, vv)
            f = Fig(RAMPS, c.S, c.S); f.blit(['.a.', '.a.', 'aab', 'aab', '.b.'], x - 1, y + 2, col, {'a': (col, 4), 'b': (col, 2)}); o = f.render(); o.alpha_composite(img); img = o
        return img
    elif k == 'barrens':
        for q in range(-12, 12, 4): c.seg(q, q + 1.0, 'salt', 1.7, (4, 3))
        c.seg(11.0, 12.6, 'cloth_brown', 1.6, (3, 2)); img = c.img(); x, y = c.at(17.0, 0); f = Fig(RAMPS, c.S, c.S); f.blit(['.wwwww.', 'wwwwwww', 'wkkwkkw', 'wkkwkkw', 'wwwkwww', '.wwwww.', '.wkwkw.'], x - 3, y - 3, 'salt', {'w': ('salt', 4), 'k': ('magic_violet', 2)}); img.alpha_composite(f.render()); return img
    elif k == 'crystal':
        c.seg(12.0, 13.6, 'silver', 2.4, (4, 2)); blade(c, 13.4, 23.0, 'crystal_pink', lambda t: (1.2 + 3.6 * t if t < 0.4 else 2.64 * (1 - (t - 0.4) / 0.6) + 0.2), None, (4, 2)); blade(c, 14.0, 18.6, 'ice', lambda t: 1.4 * (1 - t) + 0.2, lambda t: 3.0 + 1.2 * t, (4, 3)); blade(c, 14.0, 18.0, 'crystal_violet', lambda t: 1.4 * (1 - t) + 0.2, lambda t: -3.0 - 1.2 * t, (4, 3)); c.dot(17.4, 0, 'foam', 2)
    return c.img()

# ---------------------------------------------------------------- wands
def wand(k, ang, _row=0):
    c = Canvas2(CELL['wand'], ang)
    if isinstance(k, int):
        met, trim, _g, acc = GRADES[k]; hi, lo, gl = BLADE[k]; shaft = {1: 'wood', 2: 'iron', 3: 'steel', 4: 'mithril', 5: 'leaf_dark', 6: 'adamant'}[k]; G = {1: 'magic_violet', 2: 'petal_red', 3: 'crystal_blue', 4: 'magic_teal', 5: 'magic_green', 6: 'magic_gold'}[k]
        c.seg(-3.6, 1.8, 'leather' if k < 4 else 'cloth_navy', 1.0, (3, 2)); c.seg(-4.4, -3.2, trim if trim != 'rust' else 'wood_dark', 1.3, (4, 2)); c.seg(1.8, 9.0, shaft, 0.7, (hi if k > 1 else 3, lo if k > 1 else 2)); c.seg(1.6, 2.6, trim if trim != 'rust' else 'wood_dark', 1.3, (4, 2))
        gem(c, 10.6, 1.9, 1.7, G)
        if k >= 4: [curve(c, [(8.2, 0), (9.8, s * 2.6), (11.8, s * 2.2)], trim, (4, 2), 0.75) for s in (-1, 1)]
        return c.img()
    if k == 'meadow':
        c.seg(-4.0, 8.0, 'leaf', 0.7, (4, 2)); c.seg(-3.6, 1.4, 'cloth_green', 1.0, (3, 2)); blob(c, 4.6, 1.7, 1.6, 0.9, 'leaf', (4, 3))
        for a in range(8): blob(c, 10.4 + math.cos(a * math.pi / 4) * 2.7, math.sin(a * math.pi / 4) * 2.7, 1.25, 1.25, 'petal_white', (4, 3))
        blob(c, 10.4, 0, 1.6, 1.6, 'petal_yellow', (4, 3))
    elif k == 'coast':
        c.seg(-4.0, 2.0, 'cloth_teal', 1.0, (3, 2)); c.seg(2.0, 8.0, 'cloth_pink', 0.75, (4, 2)); [curve(c, [(7, 0), (9.4, s * 2.8), (11.6, s * 3.0)], 'cloth_pink', (4, 2), 0.8) for s in (-1, 1)]; gem(c, 10.4, 2.0, 1.9, 'foam', (2, 1), False)
    elif k == 'fungal':
        c.seg(-4.0, 8.6, 'salt', 0.8, (4, 3)); c.seg(-3.6, 1.4, 'moss_fungal', 1.05, (3, 2)); u, v = field(c); cap = (u >= 8.0) & (((u - 8.0) / 4.2) ** 2 + (v / 4.4) ** 2 <= 1.0); c.f.fill(cap, 'magic_pink', np.where(v * c.lit_side > 0, 3, 2))
        for u0, v0 in ((10.4, 0), (9.2, -2.6), (9.2, 2.6)): c.dot(u0, v0, 'petal_white', 4)
    elif k == 'desert':
        c.seg(-4.0, 8.0, 'gold', 0.8, (4, 2)); c.seg(-3.4, 1.4, 'cloth_red', 1.05, (3, 2)); blob(c, 10.2, 0, 2.6, 2.2, 'petal_blue', (4, 2)); [curve(c, [(8.6, s * 1.6), (10.6, s * 3.8), (12.8, s * 3.0)], 'gold', (4, 2), 0.8) for s in (-1, 1)]; c.dot(12.4, 0, 'magic_gold', 4)
    elif k == 'volcanic':
        c.seg(-4.0, 8.4, 'obsidian', 0.85, (3, 2)); c.seg(-3.4, 1.4, 'leather', 1.05, (3, 2)); c.dot(4.0, 0, 'lava', 4); c.dot(6.4, 0, 'lava', 3); blob(c, 10.6, 0, 2.4, 2.2, 'lava', (4, 2)); c.dot(10.6, 0, 'fire', 5); c.dot(12.0, 1.4, 'basalt', 2); c.dot(9.6, -1.6, 'basalt', 2)
    elif k == 'tundra':
        c.seg(-4.0, 8.0, 'ice', 0.75, (4, 2)); c.seg(-3.4, 1.4, 'cloth_white', 1.05, (3, 2))
        for a in range(6): t = a * math.pi / 3; curve(c, [(10.6, 0), (10.6 + math.cos(t) * 3.6, math.sin(t) * 3.6)], 'foam' if a % 2 else 'ice', (4 if not a % 2 else 2, 3 if not a % 2 else 1), 0.7)
        c.dot(10.6, 0, 'foam', 2)
    return c.img()

# ---------------------------------------------------------------- the tome in the other hand: rows of [side shut, side open, side open (a page turning), front shut, front open, back open]
TOMES = [('cloth_brown', 'brass', 'magic_violet'), ('cloth_red', 'iron', 'petal_red'), ('cloth_navy', 'brass', 'crystal_blue'), ('cloth_teal', 'silver', 'magic_teal'), ('cloth_black', 'leaf_dark', 'magic_green'), ('cloth_purple', 'gold', 'magic_gold'),
         ('cloth_green', 'petal_yellow', 'petal_yellow'), ('cloth_blue', 'foam', 'cloth_pink'), ('moss_fungal', 'salt', 'magic_pink'), ('cloth_orange', 'gold', 'petal_blue'), ('obsidian', 'lava', 'lava'), ('cloth_white', 'ice', 'ice')]      # six grades, then meadow, coast, fungal, desert, volcanic, tundra (src/hold_pose.gd TOME_ROW)
SHUT = ['.ccccc..', '.cttTcp.', '.ctGtcp.', '.ctTtcp.', '.cttTcp.', '.ccccc..', '..pppp..']
OPEN_S = ['..........', 'pp......pp', 'cppp..pppc', 'clplppplpc', '.cclppplc.', '...cTTc...']
OPEN_S2 = ['.....p....', 'pp...pp.pp', 'cppp.ppppc', 'clplppplpc', '.cclppplc.', '...cTTc...']
FRONT = ['.ccccccc.', '.cttGttc.', '.ctGGGtc.', '.cttGttc.', '.ccccccc.']
OPEN_F = ['cc.....cc', 'cccc.cccc', 'ctccscctc', 'cGccsccGc', 'ctccscctc', 'cccc.cccc', '.pp...pp.']
OPEN_B = ['cpp...ppc', 'cppp.pppc', 'cllpppllc', 'cppp.pppc', 'cllp.pllc', 'cppp.pppc', '.ccc.ccc.']
def tome(i, pose):
    cov, trim, gm = TOMES[i]; f = Fig(RAMPS, 15, 13); tpl = [SHUT, OPEN_S, OPEN_S2, FRONT, OPEN_F, OPEN_B][pose]
    leg = {'c': (cov, 3), 't': (cov, 2), 'T': (trim, 3), 'G': (gm, 4), 'p': ('cloth_white', 4), 'l': ('cloth_white', 2), 's': (cov, 1)}
    f.blit(tpl, 7 - len(tpl[0]) // 2, 6 - len(tpl) // 2, cov, leg); return f.render()

# ---------------------------------------------------------------- the quiver on an archer's back: [side on, over the shoulder from the front, from behind], a row for each grade
QUIVER = [['f.g......', 'fgfg.....', '.sfs.....', '.TTTT....', '.lLlt....', '..lLlt...', '..lLlt...', '...lLlt..', '...TTTT..', '.........', '.........'],
          ['.f.g.....', 'fgfg.....', '.s.s.....', '.TTT.....', '.........', '.........', '.........', '.........', '.........', '.........', '.........'],
          ['.....g.f.', '....fgfg.', '.....sfs.', '....TTTT.', '...lLLlt.', '...lLLlt.', '..lLLlt..', '..lLLlt..', '.lLLlt...', '.TTTT....', '.........']]
QUIV = [('leather', 'wood_dark', 'cloth_white'), ('leather', 'iron', 'cloth_red'), ('cloth_navy', 'brass', 'cloth_white'), ('cloth_navy', 'silver', 'petal_blue'), ('cloth_black', 'leaf_dark', 'leaf'), ('cloth_purple', 'gold', 'petal_yellow')]
def quiver(g, pose):
    l, t, fl = QUIV[g]; f = Fig(RAMPS, 13, 13); f.blit(QUIVER[pose], 2, 1, l, {'f': (fl, 4), 'g': (fl, 3), 's': ('wood_light', 3), 'T': (t, 3), 'l': (l, 3), 'L': (l, 4), 't': (l, 2)}); return f.render()

# ---------------------------------------------------------------- things that fly on their own
def small(w, h, tpl, legend, base='wood'):
    f = Fig(RAMPS, w, h); f.blit(tpl, 1, 1, base, legend); return f.render()
def arrow(fl, head='steel', shaft='wood_light', long=0):
    row = ['ff' + '.' * (11 + long) + 'h.', 'ffffs' + 's' * (8 + long) + 'hhh', 'gg' + '.' * (11 + long) + 'h.']
    return small(18 + long, 5, row, {'f': (fl, 4), 'g': (fl, 2), 's': (shaft, 3), 'h': (head, 4)})
FLY = {'arrow': lambda: arrow('cloth_white'), 'arrow_lark': lambda: arrow('petal_yellow', 'cloth_pink'), 'arrow_yew': lambda: arrow('leaf', 'steel', 'bark', 3), 'arrow_bone': lambda: arrow('cloth_brown', 'salt'), 'arrow_ice': lambda: arrow('cloth_white', 'ice', 'ice'), 'arrow_red': lambda: arrow('cloth_red'),
       'bomb': lambda: small(11, 12, ['....s..', '...s...', '..bBb..', '.bBbbb.', 'bBwbbbb', 'bbbbbbd', 'bbbbbdd', '.bbbdd.', '..ddd..'], {'s': ('straw', 3), 'b': ('iron', 2), 'B': ('iron', 3), 'w': ('iron', 5), 'd': ('iron', 1)}),
       'ball': lambda: small(10, 10, ['..bbb..', '.bBBbb.', 'bBwBbbb', 'bBBbbbd', 'bbbbbdd', '.bbbdd.', '..ddd..'], {'b': ('iron', 2), 'B': ('iron', 3), 'w': ('iron', 5), 'd': ('iron', 1)}),
       'keg': lambda: small(13, 11, ['.iwwwwwi.', 'wiwWwWwiw', 'wiWwwwWiw', 'wiwwwwwiw', 'diwdwdwid', 'didddddid', '.iddddди.'.replace('д', 'd').replace('и', 'i')], {'w': ('wood', 3), 'W': ('wood', 4), 'd': ('wood', 2), 'i': ('copper', 3)}),
       'lantern': lambda: small(8, 9, LANTERN, LANTERN_L), 'gourd': lambda: small(13, 11, ['....ll...', '..oolo...', '.oOoodoo.', 'oOoodooOd', 'oOoodoood', 'ooodooodd', '.oododdd.', '..ddddd..'], {'o': ('cloth_orange', 3), 'O': ('cloth_orange', 4), 'd': ('cloth_orange', 2), 'l': ('leaf', 3)}),
       'mote': lambda: small(5, 5, ['.w.', 'wWw', '.w.'], {'w': ('magic_violet', 4), 'W': ('foam', 2)})}

KINDS = {'bow': bow, 'axes': axes, 'cannon': cannon, 'staff': staff, 'wand': wand}
ZONE = {('meadow', 3): ('bow', 'meadow'), ('forest', 3): ('bow', 'forest'), ('steppe', 3): ('bow', 'steppe'), ('barrens', 3): ('bow', 'barrens'), ('tundra', 3): ('bow', 'tundra'), ('fungal', 3): ('cannon', 'fungal'), ('desert', 3): ('cannon', 'desert'), ('volcanic', 3): ('cannon', 'volcanic'),
        ('meadow', 4): ('wand', 'meadow'), ('coast', 4): ('wand', 'coast'), ('fungal', 4): ('wand', 'fungal'), ('desert', 4): ('wand', 'desert'), ('volcanic', 4): ('wand', 'volcanic'), ('tundra', 4): ('wand', 'tundra'),
        ('forest', 4): ('staff', 'forest'), ('autumn', 4): ('staff', 'autumn'), ('swamp', 4): ('staff', 'swamp'), ('steppe', 4): ('staff', 'steppe'), ('barrens', 4): ('staff', 'barrens'), ('crystal', 4): ('staff', 'crystal'),
        ('meadow', 5): ('axes', 'meadow'), ('forest', 5): ('axes', 'forest'), ('autumn', 5): ('cannon', 'autumn')}

def strip(kind, k):
    S = CELL[kind]; rows = 5 if kind == 'bow' else 1; out = Image.new('RGBA', (S * N, S * rows))
    for r in range(rows):
        for i in range(N): out.alpha_composite(KINDS[kind](k, i * 2 * math.pi / N, r), (i * S, r * S))
    return out

if __name__ == '__main__':
    A = P('assets/actors')
    if 'look' in sys.argv:
        want = [a for a in sys.argv[2:]]; rows = [(kd, k) for kd in KINDS for k in range(1, 7)] + [v for v in ZONE.values()]
        if want: rows = [r for r in rows if r[0] in want or str(r[1]) in want]
        Z = 3; W = 74; cols = 8; sheet = Image.new('RGBA', (W * cols * 2 * Z, ((len(rows) + 1) // 2) * 60 * Z), (88, 128, 84, 255))
        for i, (kd, k) in enumerate(rows):
            S = CELL[kd]; ox = (i % 2) * cols * W; oy = (i // 2) * 60
            for a in range(cols):
                ang = [0, 4, 8, 12, 16, 20, 24, 28][a]; r = min(a % 5, 4) if kd == 'bow' else 0; im = KINDS[kd](k, ang * 2 * math.pi / N, r).resize((S * Z, S * Z), Image.NEAREST); sheet.alpha_composite(im, (max(0, (ox + a * W + (W - S) // 2) * Z), max(0, (oy + (60 - S) // 2) * Z)))
        sheet.save('/tmp/arms.png'); print('/tmp/arms.png', sheet.size); sys.exit()
    made = 0
    for kd in KINDS:
        for g in range(1, 7): strip(kd, g).save(os.path.join(A, 'wr_%s_%d.png' % (kd, g))); made += 1
        KINDS[kd](1, -math.pi / 2, 0).save(os.path.join(A, 'w_%s.png' % kd))
    for (z, i), (kd, k) in ZONE.items(): strip(kd, k).save(os.path.join(A, 'wz_%s_%d.png' % (z, i))); made += 1
    t = Image.new('RGBA', (15 * 6, 13 * len(TOMES)))
    for i in range(len(TOMES)):
        for p in range(6): t.alpha_composite(tome(i, p), (p * 15, i * 13))
    t.save(os.path.join(A, 'w_tome.png'))
    q = Image.new('RGBA', (13 * 3, 13 * 6))
    for g in range(6):
        for p in range(3): q.alpha_composite(quiver(g, p), (p * 13, g * 13))
    q.save(os.path.join(A, 'w_quiver.png'))
    for nm, fn in FLY.items(): fn().save(os.path.join(A, 'sh_%s.png' % nm))
    print('strips', made, 'and the tomes, and', len(FLY), 'things that fly')
