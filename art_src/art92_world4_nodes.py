# 0.92.0: every ore node but iron (the pilot's), the four glowing rare veins, and the cave's own boulder, redrawn to the art guide.
# Each is a boulder lit from the top left in three planes (top, front, side), with its material showing at a glance: coal in thick black
# seams with a dull sheen, mithril in pale blue veins that branch through slate, adamant as a fan of green crystal growing out of dark rock (the
# game's text: "green-crystal rocks"), salt as white cubes heaped on a warm stone, and the rare veins glowing in their own colours.
# They must stay apart from each other and from every zone's plain rock: tests/smoke.gd _nodes91 reads five colour shares from each
# picture (signature() below does the same) and wants each node's own share at 0.1 or more and every pair 0.2 apart.
# Only these cells of assets/world/props.png (and their "light" in data/props.json) are touched.  Run from art_src:  python3 art92_world4_nodes.py
import math, random
import numpy as np
from art92_world4_kit import *

PROPS = load_json('data/props.json')
ATLAS = P('assets/world/props.png')
TOP, FRONT, SIDE = (-0.3, -0.92, 0.5), (-0.2, 0.2, 1.0), (0.95, 0.05, 0.4)

def boulder(c, mat, top, front, side, amb=0.14, foot_dark=-0.14, foot_y=18):
    """A rock as three flat faces, each lit once, so the edges between them are crisp; its foot in its own shade."""
    m = facets(c, [(top, TOP), (front, FRONT), (side, SIDE)], mat, amb=amb)
    c.add(c.rect(0, foot_y, c.w, c.h) & (c.m == mat), foot_dark)
    return m

SHAPE_A = ([(3, 11), (6, 6), (11, 3), (18, 2), (24, 5), (22, 10), (12, 11)], [(2, 21), (2, 15), (3, 11), (12, 11), (22, 10), (22, 21)], [(22, 21), (22, 10), (24, 5), (28, 11), (27, 21)])
SHAPE_B = ([(4, 12), (7, 6), (13, 3), (20, 3), (25, 7), (21, 11), (12, 12)], [(2, 21), (3, 15), (4, 12), (12, 12), (21, 11), (21, 21)], [(21, 21), (21, 11), (25, 7), (28, 13), (27, 21)])

# ---------------------------------------------------------------- the ores
def ore_coal(seed=31):
    """Coal: a grey stone split by two thick seams of coal running across it, black, with a dull sheen along the top of each seam where it
    catches the light; lumps of coal sit proud on its top, each black with a pale crescent of sheen on its upper left."""
    w, h = 30, 24; c = Canvas(w, h, PAL, seed); st = c.material('stone'); co = c.material('coal'); ik = c.material('ink')
    top = [(3, 11), (6, 6), (11, 3), (18, 2), (24, 5), (23, 10), (12, 11)]; front = [(2, 21), (2, 14), (3, 11), (12, 11), (23, 10), (23, 21)]; side = [(23, 21), (23, 10), (24, 5), (28, 11), (27, 21)]
    boulder(c, st, top, front, side, amb=0.10)
    yy, xx = np.mgrid[0:h, 0:w]
    s = yy + (xx - 15) * 0.16 + 0.7 * np.sin(xx * 0.5 + 0.8)                     # the beds dip a little to the left and wander
    seam = (((s > 9.0) & (s < 13.4 + 0.7 * np.sin(xx * 0.8))) | ((s > 16.0) & (s < 20.0 + 0.6 * np.sin(xx * 0.6 + 2)))) & (c.m == st)
    c.m[seam] = ik; c.l[seam] = 0.2                                             # coal: black, whichever face it is on
    up = seam & ~np.roll(seam, 1, 0)                                            # each seam's top edge catches the light: the coal's sheen
    c.m[up] = co; c.l[up] = 0.62
    for (nx, ny, rx, ry) in ((9.5, 6.0, 3.2, 2.3), (17.0, 4.5, 2.8, 2.0), (21.5, 8.0, 2.2, 1.7)):      # lumps of coal on the top
        mm = c.ellipse(nx, ny, rx, ry) & (c.m >= 0); c.fill(mm, ik, 0.2)
        rim = mm & ~np.roll(mm, 1, 0) | (mm & ~np.roll(mm, 1, 1))                # their upper left edge: the sheen
        rim &= (yy <= ny) & (xx <= nx + 1); c.m[rim] = co; c.l[rim] = 0.7
    img = finish(c, (15, 21.5, 13.5, 2.6), steps={st: ([0.40, 0.66], 1), ik: ([0.30], 0), co: ([0.50, 0.72], 2)})
    return img

def ore_mithril(seed=37):
    """Mithril: cool slate split by pale cyan veins that branch across its faces, bright at their core, swelling into nuggets where they
    meet, each with a white sparkle. Precious, clean and cold (HELPER_RULES: pale cyan / blue-silver with a sparkle)."""
    w, h = 30, 24; c = Canvas(w, h, PAL, seed); sl = c.material('slate'); mi = c.material('mithril')
    top, front, side = SHAPE_B
    boulder(c, sl, top, front, side, amb=0.08)
    veins = [[(2, 16), (7, 13), (12, 13), (16, 9), (21, 6)], [(12, 13), (14, 17), (20, 19), (24, 18)], [(7, 13), (7, 8), (11, 5)], [(20, 11), (24, 13), (27, 17)], [(16, 9), (19, 12), (20, 11)]]
    core = np.zeros((h, w), bool)
    for v in veins:
        for (x, y) in curve_pts(v): core[y, x] = True
    body = (core | np.roll(core, 1, 0)) & (c.m == sl)                           # a vein two pixels across: a pale edge under a bright core
    c.m[body] = mi; c.l[body] = 0.55; cc = core & (c.m == mi); c.l[cc] = 0.86
    for (nx, ny, r) in ((12, 13, 2.4), (21, 6.5, 2.0), (20, 19, 2.0), (7, 8, 1.6)):   # the nuggets where veins meet
        mm = c.ellipse(nx, ny, r, r * 0.85) & (c.m >= 0); c.sphere(mm, mi, nx - 0.8, ny - 0.8, r + 1.0, r + 0.9, amb=0.40)
        c.put(int(nx - r * 0.4), int(ny - r * 0.5), ('foam', 2))                # the sparkle
    img = finish(c, (15, 21.5, 13.5, 2.6), steps={sl: ([0.38, 0.62], 1), mi: ([0.45, 0.70, 0.88], 2)})
    return img

def ore_adamant(seed=41):
    """Adamant: sharp green crystal grown out of green-black rock, a fan of emerald points, the tallest in the middle, the outer ones leaning
    out, and one small point breaking out between the front stones (HELPER_RULES "Material colors": adamant is dark green; the palette ramp
    named "adamant" is violet and is not used for it)."""
    w, h = 30, 26; c = Canvas(w, h, PAL, seed); rk = c.material('leaf_dark'); gr = c.material('magic_green')
    bed(c, rk, 0.02, [(gr, 3, 17, 3, 6, -3.2), (gr, 6, 16, 5, 9, -3.0), (gr, 18, 16, 5, 9, 3.0), (gr, 22, 17, 3, 5, 3.4), (gr, 11, 16, 6, 13, 0.4)],
        [(gr, 7, 23, 4, 5, -1.8)], dy=-2)
    c.l[c.m == rk] *= 0.72                                                      # green-black: the stone keeps to the dark end of its ramp
    return finish(c, (15, 23.5, 13.5, 2.6), steps={rk: ([0.30, 0.52], 1), gr: ([0.40, 0.60, 0.84], 1)})

def salt_cube(c, mat, x, y, s):
    """One cube of salt, s across, its top face at (x, y): the top in the palest step, the front a step down, the right side in shade."""
    d = max(1, s // 3)
    topf = [(x, y + d), (x + d, y), (x + s + d, y), (x + s, y + d)]
    left = [(x, y + d), (x + s, y + d), (x + s, y + d + s), (x, y + d + s)]
    right = [(x + s, y + d), (x + s + d, y), (x + s + d, y + s), (x + s, y + d + s)]
    for pts, lv in ((topf, 0.95), (left, 0.62), (right, 0.30)):
        c.fill(c.poly(pts), mat, lv)
    for yy in range(y + d, y + d + s):                                          # the cube's near edge, where front meets side: a crisp line
        if 0 <= yy < c.h and 0 <= x + s < c.w: c.step(x + s, yy, mat, 1)

def ore_salt(seed=43):
    """Salt: a low warm stone with a heap of white salt cubes on it, each cube's top lit, its sides stepping down into cool shade."""
    w, h = 30, 24; c = Canvas(w, h, PAL, seed); st = c.material('stone_warm'); sa = c.material('salt')
    top = [(3, 15), (7, 12), (14, 11), (22, 11), (26, 13), (22, 16), (12, 16)]; front = [(2, 21), (2, 18), (3, 15), (12, 16), (22, 16), (22, 21)]; side = [(22, 21), (22, 16), (26, 13), (28, 17), (27, 21)]
    boulder(c, st, top, front, side, amb=0.16, foot_y=19)
    for (x, y, s) in ((9, 3, 6), (15, 4, 7), (4, 9, 6), (20, 9, 5), (11, 10, 5), (6, 15, 3), (19, 14, 3)):
        salt_cube(c, sa, x, y, s)
    img = finish(c, (15, 21.5, 13.5, 2.6), steps={st: ([0.40, 0.66], 1), sa: ([0.45, 0.70, 0.90], 1)})
    return img

# ---------------------------------------------------------------- the rare veins (they glow: data/props.json "light")
def vein_base(c, mat, amb=0.14):
    top = [(3, 13), (6, 8), (11, 5), (18, 4), (24, 7), (22, 12), (12, 13)]; front = [(2, 24), (2, 17), (3, 13), (12, 13), (22, 12), (22, 25), (4, 25)]; side = [(22, 25), (22, 12), (24, 7), (28, 13), (27, 24), (25, 25)]
    boulder(c, mat, top, front, side, amb=amb, foot_y=21)

def bed(c, mat, amb, back, front, dy=0):
    """A crystal bed: a broad stone with crystal points fanned out of its top (back: (material, x0, y_base, w, h, lean) each), then two
    smaller stones in front of their feet, and the front points breaking out between those. Returns the crystals' mask."""
    gm = np.zeros((c.h, c.w), bool)
    stone(c, mat, 4, 10 + dy, 22, 14, amb=amb)
    for (m, x0, yb, cw, ch, lean) in back: gm |= crystal_point(c, m, x0, yb + dy, cw, ch, lean=lean)
    anchor(c, gm, mat)
    stone(c, mat, 1, 17 + dy, 11, 9, amb=amb)
    stone(c, mat, 18, 18 + dy, 11, 8, amb=amb)
    fm = np.zeros((c.h, c.w), bool)
    for (m, x0, yb, cw, ch, lean) in front: fm |= crystal_point(c, m, x0, yb + dy, cw, ch, lean=lean)
    anchor(c, fm, mat)
    return gm | fm

def vein_lines(c, mat, base, lines, light=0.82, wide=True):
    vm = np.zeros((c.h, c.w), bool)
    for v in lines:
        for (x, y) in curve_pts(v): vm[y, x] = True
    if wide: vm |= np.roll(vm, 1, 0) & (np.arange(c.w)[None, :] % 4 != 1)
    vm &= (c.m == base); c.m[vm] = mat; c.l[vm] = light
    return vm

def vein_gilt(seed=51):
    """Gilt leaf: a mossy dark stone with seams of bright gold running through it, glowing warm (a "candle" light), and flakes of gold
    where the seams meet."""
    w, h = 30, 28; c = Canvas(w, h, PAL, seed); st = c.material('stone'); go = c.material('gold'); ms = c.material('leaf_dark')
    vein_base(c, st, amb=0.06)
    lines = [[(2, 19), (8, 16), (14, 17), (20, 13), (27, 15)], [(8, 16), (10, 21), (16, 24)], [(20, 13), (19, 8), (14, 6)], [(14, 17), (18, 21)]]
    core = np.zeros((h, w), bool)
    for v in lines:
        for (x, y) in curve_pts(v): core[y, x] = True
    body = (core | np.roll(core, 1, 0)) & (c.m == st); c.m[body] = go; c.l[body] = 0.52; cc = core & (c.m == go); c.l[cc] = 0.90
    for (x, y, k) in ((5, 7, 5), (6, 6, 5), (7, 6, 4), (5, 8, 4), (6, 8, 3), (7, 7, 3), (8, 7, 3), (4, 9, 3), (6, 7, 4)): c.step(x, y, ms, k)
    for (x, y) in ((20, 12), (14, 16), (8, 15)): c.step(x, y, go, 5); c.step(x + 1, y, go, 4)
    return finish(c, (15, 25.5, 13.5, 2.6), steps={st: ([0.40, 0.66], 1), go: ([0.50, 0.75], 2)})

def vein_prism(seed=53):
    """Prism glass: a fan of glass crystals out of a bed of dark stones, each point a different colour of the rainbow, the tallest (blue) in
    the middle, the outer ones leaning out, one small violet point breaking out in front; it glows (a "magic" light)."""
    w, h = 30, 28; c = Canvas(w, h, PAL, seed); st = c.material('slate')
    B, Pk, G, E, V = (c.material(k) for k in ('crystal_blue', 'crystal_pink', 'magic_gold', 'magic_green', 'crystal_violet'))
    bed(c, st, 0.12, [(V, 3, 17, 3, 6, -3.5), (Pk, 6, 16, 5, 10, -3.5), (E, 18, 16, 5, 10, 3.2), (G, 23, 17, 3, 6, 3.6), (B, 11, 16, 7, 15, 0.4)],
        [(V, 7, 23, 4, 6, -2.0)])
    steps = {st: ([0.38, 0.62], 1)}
    for m in (B, Pk, G, E, V): steps[m] = ([0.42, 0.62, 0.84], 1)
    return finish(c, (15, 25.5, 13.5, 2.6), steps=steps)

def vein_moon(seed=57):
    """Moonsilver: a pale stone holding round beads of moon-white metal, three full and one half sunk, each shining with a cool glint."""
    w, h = 30, 28; c = Canvas(w, h, PAL, seed); st = c.material('slate'); mo = c.material('silver')
    vein_base(c, st, amb=0.08)
    for (nx, ny, r) in ((10, 9, 3.4), (18.5, 7.5, 2.7), (14, 17, 3.2), (23, 17.5, 2.3), (6.5, 18.5, 1.8)):
        mm = c.ellipse(nx, ny, r, r) & (c.m >= 0); c.sphere(mm, mo, nx - 1.0, ny - 1.0, r + 1.0, r + 1.0, amb=0.62)
        gx, gy = int(nx - r * 0.45), int(ny - r * 0.5); c.put(gx, gy, ('light_cool', 2)); c.put(gx + 1, gy, ('silver', 4))
    return finish(c, (15, 25.5, 13.5, 2.6), steps={st: ([0.38, 0.62], 1), mo: ([0.45, 0.66, 0.84], 1)})

def vein_star(seed=59):
    """Starglass: a fan of violet glass points (HELPER_RULES "Material colors": starglass is violet, the palette ramp named "adamant") out of
    a bed of black stones, each lit on its left face, with lights deep inside like stars, the brightest with a four-point sparkle."""
    w, h = 30, 28; c = Canvas(w, h, PAL, seed); st = c.material('obsidian'); vi = c.material('adamant')
    bed(c, st, 0.10, [(vi, 3, 17, 3, 6, -3.5), (vi, 6, 16, 5, 10, -3.5), (vi, 18, 16, 5, 10, 3.2), (vi, 23, 17, 3, 6, 3.6), (vi, 11, 16, 7, 15, 0.4)],
        [(vi, 7, 23, 4, 6, -2.0)])
    for (x, y) in ((7, 11), (9, 8), (13, 9), (20, 9), (21, 12), (16, 5), (14, 13), (7, 20)):
        if c.m[y, x] == vi: c.put(x, y, ('magic_gold', 4) if (x + y) % 3 else ('light_cool', 2))
    x, y = 14, 6; c.put(x, y, ('foam', 2)); c.put(x - 1, y, ('light_magic', 1)); c.put(x + 1, y, ('light_magic', 1)); c.put(x, y - 1, ('light_magic', 1)); c.put(x, y + 1, ('light_magic', 1))
    return finish(c, (15, 25.5, 13.5, 2.6), steps={st: ([0.34, 0.56], 1), vi: ([0.38, 0.58, 0.80], 1)})

# ---------------------------------------------------------------- the cave's own boulder
def rock_cave(seed=61):
    """A cave boulder: dark slate in three planes, a pale lip along its top, a crack, and a smear of pale cave lichen."""
    w, h = 30, 24; c = Canvas(w, h, PAL, seed); sl = c.material('slate'); li = c.material('salt')
    top, front, side = SHAPE_B
    boulder(c, sl, top, front, side, amb=0.08)
    for (x, y) in ((13, 12), (13, 13), (14, 14), (14, 15), (15, 16), (15, 17), (14, 18)): c.step(x, y, sl, 0)
    for (x, y) in ((12, 13), (12, 14), (13, 15), (14, 16)): c.step(x, y, sl, 3)
    for (x, y, k) in ((6, 9, 2), (7, 9, 2), (8, 10, 1), (7, 10, 1)): c.step(x, y, li, k)
    return finish(c, (15, 21.5, 13.5, 2.6), steps={sl: ([0.36, 0.60], 1)})

PIECES = {'ore_coal': ore_coal, 'ore_mithril': ore_mithril, 'ore_adamant': ore_adamant, 'ore_salt': ore_salt,
          'vein_gilt': vein_gilt, 'vein_prism': vein_prism, 'vein_moon': vein_moon, 'vein_star': vein_star, 'rock_cave': rock_cave}
LIGHTS = {'vein_gilt': 'candle', 'vein_prism': 'magic', 'vein_moon': 'crystal', 'vein_star': 'magic'}

# ---------------------------------------------------------------- the node test, as tests/smoke.gd _nodes91 reads it
NODE_IDX = {'ore_iron': 0, 'ore_coal': 1, 'ore_mithril': 2, 'ore_adamant': 3, 'ore_salt': 4}
def signature(img):
    a = np.array(img.convert('RGBA')).astype(float) / 255.0; h, w = a.shape[:2]; v = [0.0] * 5; lit = 0
    for y in range(1, h - 1):
        for x in range(1, w - 1):
            if a[y, x, 3] < 0.5 or a[y, x - 1, 3] < 0.5 or a[y, x + 1, 3] < 0.5 or a[y - 1, x, 3] < 0.5 or a[y + 1, x, 3] < 0.5: continue
            r, g, b = a[y, x, :3]; l = 0.299 * r + 0.587 * g + 0.114 * b; lit += 1
            if r - b > 0.25 and r > g + 0.1: v[0] += 1
            if l < 0.13: v[1] += 1
            if b > r + 0.06 and l > 0.55: v[2] += 1
            if g > r + 0.12 and g > b + 0.02: v[3] += 1
            if l > 0.8 and r >= b: v[4] += 1
    return [x / max(1, lit) for x in v], lit

def node_test(atlas_img=None):
    """The same judgement as _nodes91: each node's own share >= 0.1, its size, and every pair (node vs node, node vs a plain rock of a zone
    it stands in) at least 0.2 apart."""
    db = open(P('src/db.gd')).read(); props = load_json('data/props.json'); atlas = atlas_img or Image.open(ATLAS).convert('RGBA')
    import re
    biome = {}
    for m in re.finditer(r'"(\w+)": \{"name": "[^"]*", "town": .*?"props2": \{([^}]*)\}, "props": \{([^}]*)\}', db, re.S):
        ids = re.findall(r'"(\w+)":', m.group(2) + ',' + m.group(3)); main = re.findall(r'"(\w+)":', m.group(3)); biome[m.group(1)] = (ids, main)
    ids = list(NODE_IDX); beside = set()
    for bz, (allids, main) in biome.items():
        for k in allids:
            if k.startswith('rock_') and k not in ids: ids.append(k)
        for nd in NODE_IDX:
            if nd in main:
                for k in allids:
                    if k.startswith('rock_'): beside.add((nd, k))
    sig = {}; ok = True; out = []
    for k in ids:
        m = props[k]; reg = atlas.crop((m['x'], m['y'], m['x'] + m['w'], m['y'] + m['h'])); sig[k], lit = signature(reg)
        if k in NODE_IDX and (lit < 250 or abs(m['w'] - 30) > 2 or m['h'] < 22 or m['h'] > 26 or sig[k][NODE_IDX[k]] < 0.1): ok = False; out.append('%s own share %.2f lit %d' % (k, sig[k][NODE_IDX[k]], lit))
    close = []
    for a in NODE_IDX:
        for b in ids:
            if a == b or (b in NODE_IDX and b < a) or (b not in NODE_IDX and (a, b) not in beside): continue
            d = sum(abs(sig[a][i] - sig[b][i]) for i in range(5))
            if d < 0.2: close.append('%s~%s %.2f' % (a, b, d))
            if b in NODE_IDX or d < 0.35: out.append('  %s vs %s: %.2f' % (a, b, d))
    for k in ids: out.append('%-14s %s' % (k, ' '.join('%.2f' % x for x in sig[k])))
    return ok and not close, close, out

def install(only=None):
    items = []; cells = {}
    for k, fn in PIECES.items():
        if only and k not in only: continue
        im = fn(); m = PROPS[k]; assert im.size == (m['w'], m['h']), (k, im.size, (m['w'], m['h'])); cells[k] = im; items.append((k, im))
    paste_cells(ATLAS, cells, PROPS)
    props = load_json('data/props.json')
    for k, kind in LIGHTS.items(): props[k]['light'] = kind
    save_props_json(props)
    check_all(items)
    ok, close, lines = node_test()
    print('node test (as _nodes91):', 'PASS' if ok else 'FAIL', close); print('\n'.join(lines))
    sheet(items, os.path.join(PREVIEW4, 'w4_nodes.png'), scale=4, cols=5, bg=PAL.col('stone', 2))
    return items

if __name__ == '__main__':
    import sys
    install(sys.argv[1:] or None)
