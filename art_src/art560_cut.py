"""The ground under the shop, cut open from the street to the bottom: assets/ui/cut.png (640 wide), cut_day.png (its top by day) and data/cut.json (where things are in it).
The way down in the lift, the opening and both endings are shown on it (src/cut_view.gd).
    python3 art560_cut.py            paints it (half a minute)
    python3 art560_cut.py look [n]   and lays layer n (or the top, "top") at twice its size in /tmp/cutlook
Creatures come from /tmp/cut (dev_tools/cut_creatures.gd saves them there: it needs the game), everything else from the game's own sheets.
"""
import os, sys, math, json
import numpy as np
from PIL import Image
from scipy import ndimage as nd
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); C = '/tmp/cut/'
W, TOP, BASE, LH, BOT = 640, 336, 120, 216, 400
Z = ['meadow', 'forest', 'autumn', 'coast', 'swamp', 'fungal', 'steppe', 'desert', 'barrens', 'volcanic', 'crystal', 'tundra', 'deep']
H = TOP + BASE + 12 * LH + BOT; S0, S1 = 282, 358                      # the shaft
load = lambda p: Image.open(ROOT + '/assets/' + p + '.png')
arr = lambda im: np.asarray(im.convert('RGB')).astype(float)
P = json.load(open(ROOT + '/data/props.json')); PIM = load('world/props').convert('RGBA'); B = json.load(open(ROOT + '/data/buildings_atlas.json')); BIM = load('buildings/buildings').convert('RGBA'); BLIT = load('buildings/buildings_lit').convert('RGBA')
SH = {}
def prop(n, look=0):
    q = P[n]; sh = q.get('sheet', 'world/props'); im = SH.setdefault(sh, load(sh).convert('RGBA')); x, y = (q['looks'][look % len(q['looks'])] if q.get('looks') and 'sheet' in q else (q['x'], q['y'])); return im.crop((x, y, x + q['w'], y + q['h']))
def beast(n, view=0, pose='idle0'): im = Image.open(C + 'c_%s_%d_%s.png' % (n, view, pose)).convert('RGBA'); return im.crop(im.getbbox())
def house(n, lit=True):
    q = B[n]; bx = (q['x'], q['y'], q['x'] + q['w'], q['y'] + q['h']); im = BIM.crop(bx); im.alpha_composite(BLIT.crop(bx)) if lit else None; return im
def noise(seed, w, h, s, oct=3):
    r = np.random.RandomState(seed); out = np.zeros((h, w)); amp = 1.0; tot = 0
    for o in range(oct):
        g = r.rand(int(h / s) + 4, int(w / s) + 4); y, x = np.mgrid[0:h, 0:w] / float(s); out += amp * nd.map_coordinates(g, [y + 1, x + 1], order=1); tot += amp; amp *= .5; s = max(3, s / 2.)
    return out / tot
TT = {z: arr(load('dig/%s_tops' % z)) for z in Z}; FF = {z: arr(load('dig/%s_faces' % z)) for z in Z}; FL = {z: arr(load('dig/%s_floors' % z)) for z in Z}

class Cut:
    def __init__(s):
        s.a = np.zeros((H, W, 3)); s.cave = np.zeros((H, W), bool); s.L = np.zeros((H, W, 3)); s.glow = np.zeros((H, W, 3)); s.lit = np.zeros((H, W)); s.lights = []; s.sprites = []; s.gl = []; s.str_ = []; s.chalk = []
    # ---- rock
    def rock(s):
        ys, xs = np.mgrid[0:H, 0:W]; n = noise(3, W, H, 90, 2); wob = 7 * np.sin(xs * .021) + (noise(5, W, 1, 40)[0] - .5) * 26; lay = np.clip(np.floor((ys - TOP - BASE - wob) / LH), 0, 12).astype(int); s.lay = lay
        k1 = noise(11, W, H, 46, 3); k2 = noise(12, W, H, 70, 2); k3 = noise(13, W, H, 60, 2)
        for l, z in enumerate(Z):
            m = lay == l; kind = np.where(k1 < .55, 1, 2); kind = np.where((k2 > .64) & (l < 12), 7, kind); kind = np.where((k3 > .68), 4, kind) if l > 2 else kind
            t = TT[z]; s.a[m] = t[ys[m] % 256, kind[m] * 256 + xs[m] % 256]
        # where one layer lies on the next: a dark line, and a light one under it
        e = np.zeros((H, W), bool); e[1:] = lay[1:] != lay[:-1]; s.a[e] = s.a[e] * .35
        for k, f in ((1, 1.35), (2, 1.15)): r = np.roll(e, k, 0); s.a[r] = np.minimum(255, s.a[r] * f)
        ed = noise(21, W, H, 30, 2); s.a *= (.86 + .3 * ed)[..., None]
    # ---- a cavern: x0..x1 at floor y fl, h high; open to the sides named in "ends" ("l", "r": it goes on there)
    def cavern(s, l, x0, x1, fl, h, seed, ends='', wall=1, floor=0, water=None, tint=(1, 1, 1)):
        z = Z[l]; w = x1 - x0; u = (np.arange(w) + .5) / w; sh = np.ones(w); a = np.sin(np.pi * u) ** .42
        if 'l' in ends: a = np.where(u < .5, np.maximum(a, .93), a)
        if 'r' in ends: a = np.where(u > .5, np.maximum(a, .93), a)
        n = noise(seed, w, 1, 26)[0]; n2 = noise(seed + 1, w, 1, 9, 2)[0]; ce = (fl - h * a * (.84 + .3 * (n - .3)) - (n2 - .5) * 8).astype(int); fy = (fl + (noise(seed + 2, w, 1, 34, 2)[0] - .5) * 5).astype(int)
        F = FF[z][wall * 40:wall * 40 + 40]; G = FL[z][:, floor * 256:floor * 256 + 256]; r = np.random.RandomState(seed); course = r.randint(0, 128, 12)
        for i in range(w):
            x = x0 + i
            if x < 0 or x >= W: continue
            top, bot = max(0, ce[i]), fy[i]
            if top >= bot - 8: top = bot - 8 if a[i] < .3 else top
            for y in range(top, bot + 7):
                if y < bot - 11:
                    d = bot - 11 - y; c = d // 33; v = F[39 - (d % 33), (x + course[c % 12]) % 128]; k = 1.0 - .55 * min(1., d / float(max(40, h))); s.a[y, x] = v * k * np.array(tint)
                else: s.a[y, x] = G[(y * 3 + seed * 7) % 256, (x + seed * 31) % 256] * (.82 + .024 * (y - bot + 11))
                s.cave[y, x] = True
            if water is not None:
                deep, lite = water
                for y in range(bot - 7, bot + 7): g = (math.sin(x * .21 + y * 1.7) + math.sin(x * .083 - y * .9)); s.a[y, x] = np.array(lite if g > 1.35 else deep) * (1.0 if y > bot - 6 else 1.25)
            rim = FF[z][wall * 40 + 1, x % 128]
            for k, f in ((7, 1.15), (8, .95)):
                if bot + k < H: s.a[bot + k, x] = np.minimum(255, rim * f)
            if bot + 9 < H: s.a[bot + 9, x] *= .45
            for k in range(3):
                if top - 1 - k >= 0 and not s.cave[top - 1 - k, x]: s.a[top - 1 - k, x] = np.minimum(255, rim * (.62, .5, .4)[k])
        return fl
    def put(s, im, x, base, flip=False, shade=1.0, sh=True, own=False):
        """A sprite with its feet at (x, base): kept until the ground is done, then drawn from the back to the front."""
        s.sprites.append((base, len(s.sprites), im.transpose(Image.FLIP_LEFT_RIGHT) if flip else im, x, shade, sh, own))
    def light(s, x, y, r, col, p=1.0, glow=0.0): s.lights.append((x, y, r, np.array(col, float) / 255., p, glow))
    def draw(s):
        for base, _, im, x, shade, sh, own in sorted(s.sprites, key=lambda q: (q[0], q[1])):
            q = np.asarray(im).astype(float); h, w = q.shape[:2]; x0, y0 = int(round(x - w / 2.)), base - h
            if sh:                                                        # what it stands on is darker
                rx = w * .42; 
                for yy in range(base - 4, base + 3):
                    for xx in range(int(x - rx), int(x + rx) + 1):
                        if 0 <= xx < W and 0 <= yy < H and ((xx - x) / rx) ** 2 + ((yy - base + 1) / 3.6) ** 2 <= 1: s.a[yy, xx] *= .62
            ya, yb, xa, xb = max(0, y0), min(H, y0 + h), max(0, x0), min(W, x0 + w)
            if ya >= yb or xa >= xb: continue
            v = q[ya - y0:yb - y0, xa - x0:xb - x0]; al = v[..., 3:] / 255.; s.a[ya:yb, xa:xb] = s.a[ya:yb, xa:xb] * (1 - al) + v[..., :3] * shade * al
            if own: s.lit[ya:yb, xa:xb] = np.maximum(s.lit[ya:yb, xa:xb], al[..., 0] * own)
            s.cave[ya:yb, xa:xb] |= al[..., 0] > .5
    def shine(s, amb_rock=.30, amb_cave=.34):
        d = nd.distance_transform_edt(~s.cave); soak = np.exp(-d / 9.0); L = np.where(s.cave, amb_cave, amb_rock)[..., None] * np.ones(3)
        for x, y, r, col, p, glow in s.lights:
            x0, x1, y0, y1 = max(0, int(x - r)), min(W, int(x + r) + 1), max(0, int(y - r)), min(H, int(y + r) + 1); yy, xx = np.mgrid[y0:y1, x0:x1]; f = np.clip(1 - np.hypot(xx - x, (yy - y) * 1.12) / r, 0, 1) ** 1.35
            L[y0:y1, x0:x1] += (f * soak[y0:y1, x0:x1] * p)[..., None] * col
            if glow: g = np.clip(1 - np.hypot(xx - x, yy - y) / (r * .42), 0, 1) ** 2.2; s.glow[y0:y1, x0:x1] += (g * glow * 255)[..., None] * col
        L = np.maximum(L, s.lit[..., None]); s.L = L; s.a = np.clip(s.a * np.minimum(L, 1.45) + s.glow, 0, 255)
        for x, y, k in s.chalk: s.a[y, x] = s.a[y, x] * (1 - k * .8) + np.array((226, 222, 236)) * k * .8
        s.flow = np.zeros((H, W, 3))
        for x, y, col, k in s.str_: s.flow[y, x] = np.minimum(255, s.flow[y, x] + col * 235 * k)

FIRE, TEAL, GREEN, VIO, BLUE, LAVA, GOLD, PALE = (255, 190, 110), (90, 235, 205), (150, 235, 110), (190, 130, 255), (120, 190, 255), (255, 120, 50), (255, 214, 120), (190, 215, 255)

def scenes(c):
    y = lambda l: TOP + BASE + l * LH + 172                                   # the floor of layer l
    def room(l, side, h, seed, **k):
        x0, x1 = (-30, S0 - 12) if side == 'l' else (S1 + 12, W + 30); c.cavern(l, x0, x1, y(l), h, seed, 'l' if side == 'l' else 'r', **k); return y(l)
    def way(l):                                                               # from the shaft into both caverns
        for x0, x1 in ((S0 - 34, S0 + 2), (S1 - 2, S1 + 34)): c.cavern(l, x0, x1, y(l), 40, 900 + l * 2 + (x0 > 300), 'lr')
        lamp = {'meadow': 'lantern_post', 'forest': 'yd_forest_lamp', 'autumn': 'yd_autumn_lantern', 'coast': 'yd_coast_lamp', 'swamp': 'yd_swamp_lamp', 'fungal': 'yd_fungal_lamp', 'steppe': 'yd_steppe_lamp', 'desert': 'yd_desert_lamp', 'barrens': 'yd_barrens_lamp', 'volcanic': 'yd_volcanic_lamp', 'crystal': 'yd_crystal_lamp', 'tundra': 'yd_tundra_brazier'}[Z[l]]
        col = {'swamp': GREEN, 'fungal': TEAL, 'crystal': BLUE}.get(Z[l], FIRE)
        c.put(prop(lamp), S0 - 24, y(l) + 1); c.light(S0 - 22, y(l) - 24, 92, col, .85, .22)
    def many(l, x0, x1, names, n, seed, dy=(-6, 5), shade=1.0):
        r = np.random.RandomState(seed)
        for i in range(n): x = x0 + (x1 - x0) * (i + r.rand() * .8) / n; c.put(prop(names[r.randint(len(names))], r.randint(9)), x, y(l) + r.randint(dy[0], dy[1] + 1), r.rand() < .5, shade)
    # 0 the Topsoil: a goblin camp, and the king over there
    l = 0; f = room(l, 'l', 118, 31); c.put(prop('tent_meadow'), 44, f - 4); c.put(prop('tent_meadow'), 196, f - 5, True); c.put(prop('banner_meadow'), 82, f - 6); c.put(prop('bonfire'), 122, f - 1, own=.9); c.light(122, f - 16, 168, FIRE, 1.15, .3)
    c.put(beast('foe_poacher'), 92, f + 2); c.put(beast('foe_poacher'), 158, f + 1, True); c.put(beast('foe_poacher_captain'), 176, f + 4, True); c.put(prop('crate'), 226, f - 2); c.put(prop('barrel'), 240, f + 1); c.put(prop('chest'), 14, f + 2)
    f = room(l, 'r', 146, 32, floor=2); many(l, 390, 640, ['clump_meadow_daisy', 'clump_meadow_gold', 'clump_meadow_poppy', 'clump_meadow_grass', 'mushrooms'], 9, 5); c.put(beast('boss_king_slime', 3), 520, f + 2, True); c.put(beast('dew_slime', 3), 432, f + 3); c.put(beast('gloom_slime', 0), 604, f + 4, True); c.light(520, f - 90, 190, (225, 240, 190), .95); c.light(430, f - 20, 70, GREEN, .5)
    # 1 the Rootwood
    l = 1; f = room(l, 'l', 160, 33, wall=3, floor=2); c.put(prop('lm_hollow_tree'), 106, f - 4); c.light(100, f - 12, 120, TEAL, .95, .28); c.light(120, f - 90, 150, (170, 220, 150), .5); many(l, 10, 250, ['clump_forest_fern', 'clump_forest_cap', 'clump_forest_bell', 'mushrooms', 'fern'], 9, 6); c.put(beast('capling', 3), 186, f + 4); c.put(beast('moss_wolf', 3), 218, f + 1, True); c.put(beast('hollow_owl', 1), 30, f - 2)
    f = room(l, 'r', 158, 34, wall=3, floor=2); c.put(prop('tree_darkoak0'), 408, f - 6); c.put(prop('tree_darkoak0'), 616, f - 7); c.put(beast('boss_hollow_stag', 0), 514, f + 2, True); c.light(514, f - 70, 170, (175, 235, 170), .85); c.light(596, f - 8, 60, TEAL, .7, .2); many(l, 390, 640, ['clump_forest_fern', 'clump_forest_anemone', 'glowshrooms', 'fern'], 8, 7); c.put(beast('foe_goblin'), 432, f + 4)
    # 2 the Amber Barrows
    l = 2; f = room(l, 'l', 156, 35, wall=1, floor=2); c.put(prop('lm_windmill'), 96, f - 4); c.light(96, f - 60, 176, GOLD, .95, .1); c.put(beast('foe_scarecrow'), 176, f + 2); c.put(prop('scarecrow_post'), 28, f - 1); c.put(beast('leaf_hare'), 222, f + 4, True); many(l, 10, 250, ['pumpkin', 'clump_autumn_gold', 'hay_bale', 'clump_autumn_grass', 'clump_autumn_heap'], 9, 8)
    f = room(l, 'r', 150, 36, wall=1, floor=2); c.put(prop('tree_maple0'), 414, f - 5); c.put(prop('tree_maple0'), 606, f - 6, True); c.put(beast('boss_autumn', 3), 512, f + 3, True); c.light(512, f - 60, 170, FIRE, 1.0, .12); c.put(beast('foe_gourd'), 456, f + 4); c.put(beast('foe_murdercrow'), 566, f - 74, sh=False); many(l, 390, 640, ['pumpkin', 'clump_autumn_aster', 'clump_autumn_heap', 'mushrooms'], 7, 9)
    # 3 the Drowned Shore
    l = 3; sea = ((36, 104, 142), (128, 214, 222)); f = room(l, 'l', 146, 37, wall=1, floor=0); c.put(prop('lm_shipwreck'), 104, f - 2); c.light(110, f - 60, 170, GOLD, .75); c.light(40, f - 10, 80, BLUE, .5); c.put(beast('foe_deckhand'), 206, f + 3, True); c.put(beast('tide_crab', 3), 232, f + 5); c.put(prop('chest'), 176, f + 1); many(l, 8, 250, ['shell', 'clump_coast_grass', 'driftwood', 'seagrass'], 6, 10)
    f = room(l, 'r', 150, 38, wall=1, floor=0, water=sea); c.put(beast('boss_coast', 0), 512, f + 4, True, sh=False); c.light(512, f - 60, 180, (130, 220, 235), .95, .08); c.put(prop('tree_palm0'), 402, f - 7); c.put(beast('harbor_pelican'), 604, f - 5, True, sh=False)
    # 4 the Black Fen
    l = 4; f = room(l, 'l', 140, 39, wall=1, floor=2); c.put(prop('lm_stilt_hut'), 70, f - 3); c.put(prop('yd_swamp_cauldron'), 150, f - 1, own=.6); c.light(150, f - 14, 120, GREEN, 1.0, .3); c.light(66, f - 56, 90, GOLD, .75, .1); c.put(beast('foe_bogwitch'), 186, f + 2, True); c.put(beast('foe_lizard'), 220, f + 4, True); c.put(beast('bog_toad', 3), 112, f + 5); many(l, 8, 250, ['reeds', 'clump_swamp_cap', 'clump_swamp_fern', 'mushrooms'], 8, 11)
    f = room(l, 'r', 132, 40, wall=1, floor=2, water=((44, 66, 46), (96, 128, 72))); c.put(beast('boss_swamp', 0), 510, f + 4, True, sh=False); c.light(510, f - 60, 180, (170, 215, 130), .85); many(l, 390, 640, ['reeds', 'lily', 'reeds_tall', 'reeds_rush'], 9, 12); c.put(beast('lantern_jelly'), 430, f - 40, sh=False, own=.9); c.light(430, f - 52, 70, TEAL, .8, .25)
    # 5 the Glowcap Deep
    l = 5; f = room(l, 'l', 160, 41, wall=1, floor=2); c.put(prop('lm_giant_cap'), 96, f - 3); c.light(96, f - 44, 130, GOLD, .5); c.light(96, f - 110, 140, VIO, .75, .06); many(l, 6, 252, ['glowshrooms', 'clump_fungal_glow', 'clump_fungal_lamp', 'flower_glow', 'glowshrooms'], 9, 13); [c.light(x, f - 6, 52, TEAL, .75, .2) for x in (24, 160, 236)]; c.put(beast('glow_capling', 3), 190, f + 4); c.put(beast('mycelid', 3), 216, f + 1, True)
    f = room(l, 'r', 156, 42, wall=2, floor=3); c.put(prop('tree_shroomtree1'), 402, f - 5); c.put(prop('tree_shroomtree0'), 614, f - 6); c.put(beast('boss_fungal', 3), 510, f + 2, True); c.light(510, f - 70, 170, VIO, 1.0, .1); [c.light(x, f - 6, 60, TEAL, .8, .22) for x in (436, 590)]; many(l, 392, 640, ['glowshrooms', 'clump_fungal_glow', 'flower_glow'], 7, 14); c.put(beast('puff_moth'), 452, f - 84, sh=False)
    # 6 the Broken Steppe
    l = 6; f = room(l, 'l', 134, 43, wall=1, floor=0); c.put(prop('tent_steppe'), 40, f - 4); c.put(prop('tent_steppe'), 206, f - 5); c.put(prop('banner_steppe'), 76, f - 6); c.put(prop('bonfire'), 124, f - 1, own=.9); c.light(124, f - 16, 172, FIRE, 1.15, .28); c.put(beast('foe_marauder'), 92, f + 3); c.put(beast('foe_howler'), 162, f + 2, True); c.put(beast('foe_dusthyena'), 238, f + 4, True)
    f = room(l, 'r', 150, 44, wall=2, floor=0); c.put(prop('lm_dolmen_steppe'), 606, f - 3); c.put(prop('standing_stone'), 404, f - 3); c.put(prop('standing_stone'), 428, f - 5, True); c.put(beast('boss_steppe', 0), 510, f + 2, True); c.light(520, f - 64, 176, (190, 205, 255), .9, .06); c.light(420, f - 20, 70, GOLD, .5); many(l, 392, 640, ['clump_steppe_grass', 'clump_steppe_gold', 'cairn'], 6, 15)
    # 7 the Buried City
    l = 7; f = room(l, 'l', 140, 45, wall=6, floor=5); c.put(prop('lm_sand_head'), 92, f - 2); c.put(prop('lm_obelisk'), 26, f - 4); c.put(prop('pillar_desert'), 164, f - 4); c.put(prop('pillar_desert'), 236, f - 4); c.put(prop('brazier'), 150, f + 2, own=.9); c.light(150, f - 18, 150, FIRE, 1.0, .25); c.light(60, f - 60, 120, GOLD, .5); c.put(beast('foe_raider'), 196, f + 3, True); c.put(prop('urn'), 218, f + 1); c.put(prop('urn'), 228, f + 4); c.put(beast('tomb_scarab', 3), 126, f + 6)
    f = room(l, 'r', 146, 46, wall=6, floor=5); c.put(prop('yd_desert_column'), 400, f - 4) if 'yd_desert_column' in P else None; c.put(prop('pillar_desert'), 424, f - 5); c.put(prop('pillar_desert'), 598, f - 5); c.put(prop('lm_obelisk'), 624, f - 5); c.put(beast('boss_desert', 3), 512, f + 3, True); c.light(512, f - 60, 176, GOLD, 1.05, .1); c.put(prop('brazier'), 440, f + 3, own=.9); c.light(440, f - 14, 80, FIRE, .7, .22)
    # 8 the Bone Fields
    l = 8; f = room(l, 'l', 136, 47, wall=1, floor=0); c.put(prop('lm_ribcage'), 96, f - 2); c.light(110, f - 40, 160, FIRE, .75); c.put(prop('yd_barrens_candles'), 196, f + 1, own=.8); c.light(196, f - 12, 96, FIRE, .95, .25); c.put(beast('foe_bonepicker'), 224, f + 3, True); c.put(beast('foe_gravewisp', 3), 172, f - 50, sh=False, own=.85); c.light(172, f - 62, 70, TEAL, .7, .22); c.put(prop('skull_heap'), 24, f + 3)
    f = room(l, 'r', 156, 48, wall=1, floor=0); c.put(prop('lm_ossuary_gate'), 594, f - 5); c.put(beast('boss_barrens', 0), 494, f + 3, True); c.light(494, f - 66, 176, (215, 190, 235), .9, .05); c.light(560, f - 20, 90, TEAL, .45); many(l, 392, 456, ['grave0', 'grave1', 'grave0'], 3, 16); c.put(prop('bone_pile'), 556, f + 4)
    # 9 the Fire Below
    l = 9; lava = ((214, 74, 22), (255, 204, 96)); f = room(l, 'l', 138, 49, wall=2, floor=0); c.put(prop('lm_obsidian_spire'), 56, f - 4); c.put(prop('yd_volcanic_block'), 142, f + 1); c.put(prop('yd_volcanic_ingots'), 176, f, own=.8); c.light(176, f - 12, 130, LAVA, 1.15, .3); c.light(56, f - 6, 110, LAVA, .95, .2); c.put(beast('foe_cultist'), 118, f + 3); c.put(beast('foe_cinder', 3), 214, f + 3, True, own=.6); c.put(prop('vent'), 90, f + 4, own=.9); c.light(214, f - 14, 60, LAVA, .7, .15)
    f = room(l, 'r', 150, 50, wall=2, floor=0, water=lava); c.put(beast('boss_volcanic', 0), 508, f - 2, True, sh=False); c.light(508, f + 2, 200, LAVA, 1.15, .06); c.light(420, f, 110, LAVA, .8, .1); c.light(604, f, 110, LAVA, .8, .1); c.light(500, f - 80, 130, (255, 160, 90), .55)
    # 10 the Crystal Halls
    l = 10; f = room(l, 'l', 158, 51, wall=2, floor=0); c.put(prop('lm_great_crystal'), 88, f - 3, own=.75); c.light(88, f - 70, 176, BLUE, .95, .14); c.light(88, f - 20, 90, (255, 140, 220), .5); c.put(beast('star_stag', 3), 190, f + 2, True); c.put(prop('crystal_p'), 236, f - 2, own=.8); c.put(prop('crystal_c'), 20, f + 2, own=.8); c.light(236, f - 12, 66, (255, 130, 210), .75, .2); c.put(beast('prism_moth'), 158, f - 88, sh=False); many(l, 130, 250, ['clump_crystal_glow', 'clump_crystal_pink'], 3, 17)
    f = room(l, 'r', 152, 52, wall=2, floor=0); c.put(beast('boss_crystal', 3), 510, f + 2, True, own=.55); c.light(510, f - 60, 180, VIO, 1.0, .12); c.put(prop('crystal_c'), 424, f - 3, own=.8); c.put(prop('crystal_p'), 402, f + 2, own=.8); c.put(prop('crystal_p'), 596, f - 4, own=.8); c.put(prop('tree_crystaltree0'), 622, f - 3, own=.6); c.light(414, f - 14, 80, BLUE, .8, .2); c.light(604, f - 24, 90, (255, 140, 220), .7, .16); c.put(beast('geode_crab', 3), 450, f + 5)
    # 11 the Frozen Deep
    l = 11; f = room(l, 'l', 146, 53, wall=2, floor=0); c.put(prop('lm_frozen_ship'), 104, f - 2); c.light(104, f - 60, 176, BLUE, .85, .05); c.put(prop('bonfire'), 206, f + 1, own=.9); c.light(206, f - 14, 110, FIRE, 1.0, .28); c.put(beast('foe_troll'), 236, f + 3, True); c.put(prop('stalag_ice'), 14, f + 3)
    f = room(l, 'r', 152, 54, wall=2, floor=0); c.put(prop('lm_ice_arch'), 590, f - 5); c.put(beast('boss_tundra', 0), 502, f + 3, True); c.light(502, f - 64, 180, PALE, 1.0, .06); c.put(prop('icespike'), 408, f - 2); c.put(prop('stalag_ice'), 430, f + 3); c.put(prop('icespike'), 622, f + 2)
    for l in range(12): way(l)
    return [y(l) for l in range(12)]

STUFF = load('dig/stuffs').convert('RGBA')
def glints(c):
    """What the rock holds: ore, essence that glows, a card here and there."""
    r = np.random.RandomState(77); d = nd.distance_transform_edt(~c.cave); had = []
    for k in range(900):
        x, y = r.randint(10, W - 10), r.randint(TOP + 26, TOP + BASE + 12 * LH); l = c.lay[y, x]
        if d[y, x] < 13 or S0 - 12 < x < S1 + 12 or any(abs(x - a) < 26 and abs(y - b) < 22 for a, b in had): continue
        if len(had) > 128: break
        q = r.rand(); row = 0 if q < .16 else (1 if q < .34 and l < 6 else (4 if q < .34 else (2 if q < .62 else (3 if q < .84 else (6 if q < .90 else 7))))); im = STUFF.crop((r.randint(4) * 16, row * 16, 0, 0)) if 0 else STUFF.crop((lambda a: (a, row * 16, a + 16, row * 16 + 16))(r.randint(4) * 16))
        had.append((x, y)); c.put(im, x, y + 8, sh=False, own={2: .8, 3: .85, 7: .6, 6: .5}.get(row, 0))
        if row in (2, 3): c.gl.append((x, y, 34, np.array((225, 232, 255) if row == 2 else (130, 240, 140)) / 255., .75, .16))
def shaft(c):
    """The way down: posts, beams, a rope in the middle and a small platform at every layer."""
    y0 = TOP + 104; y1 = TOP + BASE + 12 * LH + 60; wd = [(38, 24, 20), (66, 42, 30), (98, 64, 42), (132, 90, 58), (164, 118, 78)]
    for y in range(y0, y1):
        for x in range(S0, S1):
            e = min(x - S0, S1 - 1 - x); v = np.array((30, 22, 30)) * (.8 + .25 * math.sin(math.pi * (x - S0) / (S1 - S0)))
            if e < 6: v = np.array(wd[(3, 4, 3, 2, 2, 1)[e]]) * (1.0 if (y + (x > 320) * 11) % 34 else .6)
            elif (y - y0) % 24 < 5: v = np.array(wd[(3, 2, 2, 1, 0)[(y - y0) % 24]]) * .72
            c.a[y, x] = v; c.cave[y, x] = True
def basement(c):
    f = TOP + 104; c.cavern(0, 176, 464, f, 84, 61, '', wall=1, floor=0); wd = arr(load('dig/laid'))
    for x in range(204, 440):                                                 # boards on the floor
        for y in range(f - 11, f + 7): c.a[y, x] = wd[(y * 2 + 12) % 256, x % 256] * (.8 + .02 * (y - f + 11))
    for x, h in ((206, 82), (434, 82), (270, 84), (370, 84)):                 # beams under the shop's floor
        for y in range(f - h, f - 8): c.a[y, x:x + 5] = np.array([(98, 64, 42), (150, 106, 68), (132, 90, 58), (110, 74, 48), (66, 42, 30)]) * .9
        c.cave[f - h:f, x:x + 5] = True
    for y in range(TOP + 14, TOP + 21): c.a[y, 196:446] = np.array((132, 90, 58)) * (1.1 if y == TOP + 14 else (.55 if y == TOP + 20 else .85)); c.cave[y, 196:446] = True
    for y in range(TOP - 2, f - 4):                                           # the ladder up to the shop
        for x in (226, 227, 240, 241): c.a[y, x] = (176, 130, 84) if x in (226, 240) else (112, 76, 48)
        if y % 7 == 0: c.a[y, 228:240] = (190, 144, 94); c.a[y + 1, 228:240] = (104, 70, 44)
        c.cave[y, 225:243] = True
    for x, n in ((194, 'barrel'), (212, 'crate'), (446, 'crate')): c.put(prop(n), x, f - 2)
    c.put(prop('chest'), 430, f + 1); c.put(prop('torch'), 258, f - 34, sh=False, own=.9); c.put(prop('torch'), 392, f - 34, sh=False, own=.9); c.light(258, f - 48, 130, FIRE, 1.0, .26); c.light(392, f - 48, 130, FIRE, 1.0, .26)
    beds = load('dig/beds').convert('RGBA'); c.put(beds.crop((64, 0, 96, 40)), 414, f + 3)

def storefront(im, lit):
    """The shop's empty front gets its windows, its door, the cards on show and an awning."""
    a = np.asarray(im).copy(); g = (140, 142, 150); X0, X1, Y0, Y1 = 11, 196, 108, 147; r = np.random.RandomState(4)
    wood = [(58, 36, 28), (92, 60, 42), (128, 86, 58), (164, 116, 76)]; glass = [(255, 214, 130), (255, 196, 104), (236, 164, 84)] if lit else [(64, 92, 140), (52, 76, 122), (42, 60, 102)]
    def box(x0, y0, x1, y1, col): a[y0:y1, x0:x1, :3] = col; a[y0:y1, x0:x1, 3] = 255
    box(X0, Y0, X1 + 1, Y1 + 1, wood[1]); cols = [(214, 70, 70), (84, 150, 220), (120, 200, 110), (240, 200, 90), (180, 110, 220), (240, 240, 230)]
    for x0, x1 in ((X0 + 5, 86), (122, X1 - 4)):
        box(x0, Y0 + 9, x1, Y1 - 5, glass[1]); box(x0, Y0 + 9, x1, Y0 + 13, glass[0]); box(x0, Y0 + 22, x1, Y0 + 24, wood[2]); box(x0, Y1 - 8, x1, Y1 - 5, wood[2])
        for y in (Y0 + 16, Y0 + 26):
            for x in range(x0 + 4, x1 - 5, 7): box(x, y, x + 4, y + 6, (250, 244, 226) if lit else (170, 176, 196)); box(x + 1, y + 1, x + 3, y + 3, cols[r.randint(6)])
        for x in (x0, (x0 + x1) // 2, x1 - 1): box(x, Y0 + 9, x + 1, Y1 - 5, wood[0])
        box(x0 - 1, Y0 + 8, x1 + 1, Y0 + 9, wood[3]); box(x0 - 1, Y1 - 5, x1 + 1, Y1 - 4, wood[3])
    box(92, Y0 + 10, 116, Y1 + 1, wood[0]); box(94, Y0 + 12, 114, Y1 + 1, (150, 66, 58)); box(97, Y0 + 15, 111, Y0 + 27, glass[0]); box(103, Y0 + 15, 105, Y0 + 27, wood[0]); box(110, Y0 + 29, 112, Y0 + 31, (250, 214, 120))
    for x in range(X0 - 3, X1 + 5):                                       # the awning, red and cream, with a scalloped edge
        c_ = (196, 66, 60) if ((x - X0 + 3) // 8) % 2 == 0 else (244, 232, 206); q = (x - X0 + 3) % 8
        for y in range(Y0 - 1, Y0 + 7 + (1 if 1 < q < 6 else 0)): a[y, x, :3] = np.array(c_) * (1.0 if y < Y0 + 5 else .8); a[y, x, 3] = 255
    return Image.fromarray(a)
def street(night, hall=False):
    """What is above: the evening sky, the street and the shop. night: the lamps are lit; otherwise the sun is just coming up. hall: the evening the Grand Card Hall is finished."""
    im = Image.new('RGBA', (W, TOP + BASE)); sky = load('ui/title_sky').convert('RGBA'); a = np.asarray(sky).astype(float).copy()
    if night:
        L = a[..., :3].mean(2, keepdims=True); sun = nd.gaussian_filter((np.hypot(np.mgrid[0:360, 0:640][1] - 356, np.mgrid[0:360, 0:640][0] - 223) < 46).astype(float), 2)[..., None]; yy = np.mgrid[0:360, 0:640][0][..., None] / 360.
        base = np.array((20, 22, 58)) * (1 - yy) + np.array((74, 66, 128)) * yy; a[..., :3] = np.where(np.asarray(L) > 0, base * (.55 + L / 255. * .62), 0) * (1 - sun) + (base * 1.02) * sun
        mx, my = 108, 94; q = np.hypot(np.mgrid[0:360, 0:640][1] - mx, np.mgrid[0:360, 0:640][0] - my); a[..., :3] += (np.clip(1 - q / 110., 0, 1) ** 2 * 46)[..., None] * np.array((.8, .85, 1.0)); m = (q < 17) & (np.hypot(np.mgrid[0:360, 0:640][1] - mx - 7, np.mgrid[0:360, 0:640][0] - my + 5) > 14); a[m, :3] = (246, 240, 214)
        r = np.random.RandomState(8)
        for k in range(90): x, y = r.randint(0, W), int(r.rand() ** 1.4 * 210); a[y, x, :3] = (236, 238, 255) if k % 3 else (170, 180, 230)
    im.paste(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).crop((0, 0, W, 360)), (0, 0)); far = load('ui/title_far').convert('RGBA').crop((30, 0, 670, 360)); city = load('ui/title_city').convert('RGBA').crop((0, 0, 640, 360))
    def tone(i, k, add=(0, 0, 0)): q = np.asarray(i).astype(float).copy(); q[..., :3] = np.clip(q[..., :3] * np.array(k) + np.array(add), 0, 255); return Image.fromarray(q.astype(np.uint8))
    im.alpha_composite(tone(far, (.42, .42, .62)) if night else far, (0, 18)); im.alpha_composite(tone(city, (.62, .62, .85)) if night else tone(city, (1.1, 1.0, 1.0), (24, 18, 22)), (-0, 4))
    g = TOP - 14; day = (.50, .52, .84); lit = Image.new('RGBA', im.size)
    def stand(i, li, x, base, k=1.0):
        o = (int(x - i.width / 2.), base - i.height); im.alpha_composite(tone(i, tuple(q * k for q in day)) if night else tone(i, (1.04, .98, .96)), (max(0, o[0]), o[1])) if o[0] >= 0 else im.alpha_composite((tone(i, tuple(q * k for q in day)) if night else i).crop((-o[0], 0, i.width, i.height)), (0, o[1]))
        if li is not None and night: li = tone(li, (k, k, k)); im.alpha_composite(li, (max(0, o[0]), o[1])) if o[0] >= 0 else im.alpha_composite(li.crop((-o[0], 0, li.width, li.height)), (0, o[1]))
    def pair(n): q = B[n]; bx = (q['x'], q['y'], q['x'] + q['w'], q['y'] + q['h']); return BIM.crop(bx), BLIT.crop(bx)
    sx = 130 if hall else 320
    for n, x in ((('row9_f', 14), ('row3_f', 262), ('row8_f', 626)) if hall else (('row9_f', 60), ('row3_f', 164), ('row0_f', 480), ('row8_f', 586))): i, li = pair(n); stand(i, li, x, g - 10, .72)
    for n, x in ((('row11_f', 268), ('row6_f', 616)) if hall else (('row1_f', 10), ('row7_f', 104), ('row11_f', 176), ('row5_f', 462), ('row6_f', 540), ('row4_f', 622))): i, li = pair(n); stand(i, li, x, g)
    i, li = pair('front2_1'); shop = storefront(i, night); lt = np.asarray(li).copy(); q = np.asarray(shop); warm = (q[..., 0] > 200) & (q[..., 1] > 150) & (np.mgrid[0:q.shape[0], 0:q.shape[1]][0] > 114); lt[warm] = q[warm]; stand(shop, Image.fromarray(lt), sx, g + 2)
    if hall: stand(load('world/grand_hall_12').convert('RGBA'), load('world/grand_hall_12_lit').convert('RGBA'), 440, g + 16, 1.12)
    cut = arr(load('world/ground')); a = np.asarray(im).astype(float).copy(); r = np.random.RandomState(12)
    for y in range(g, TOP):                                               # the street: courses of stones, wider toward us
        c0 = (y - g) // 5; t = (y - g) % 5
        for x in range(W):
            wd = 13 + c0 * 2; q = (x + c0 * 7) % wd; b = (int((x + c0 * 7) / wd) * 73 + c0 * 31) % 5; v = np.array((150, 146, 158)) * (.80 + b * .05)
            if t == 4 or q == 0: v = np.array((92, 86, 102))
            elif t == 0: v = v * 1.14
            a[y, x, :3] = v * (np.array(day) * 1.05 if night else np.array((1.04, .98, .94))); a[y, x, 3] = 255
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); lamps = (20, 246, 300, 590) if hall else (56, 140, 500, 584)
    if hall: stand(load('world/grand_hall_12').convert('RGBA').crop((66, 218, 182, 264)), None, 440, g + 16, 1.12)      # its steps come down over the pavement
    for x in lamps: stand(prop('lantern_post'), None, x, TOP - 3)
    for x in (() if hall else (207, 433)): stand(prop('d_topiary') if 'd_topiary' in P else prop('planter'), None, x, g + 7)
    if hall:                                                              # the whole town has come out to look up at it
        r = np.random.RandomState(15); who = ['villager_a', 'villager_m13', 'child_a', 'patron_a', 'villager_m31', 'collector_a', 'villager_c', 'child_b', 'player_tamsin', 'villager_m08', 'keeper_bakery', 'villager_m45', 'child_g', 'patron_e', 'villager_l', 'player_rurik', 'villager_m22', 'keeper_smith', 'child_f', 'villager_m18']
        for k, n in enumerate(who):
            q = load('actors/' + n).convert('RGBA').crop((0, 80, 32, 120)); x = 296 + k * 15 + r.randint(-3, 4); x = x + 0 if abs(x - 440) > 24 else x + 40 * (1 if x >= 440 else -1); stand(q, None, x, TOP - 2 + r.randint(-3, 9), 1.25)
    a = np.asarray(im).astype(float).copy()
    if night:                                                             # light that falls out of the windows and from the lamps
        yy, xx = np.mgrid[0:a.shape[0], 0:W]
        def fall(x, y, r_, p): a[..., :3] += (np.clip(1 - np.hypot(xx - x, (yy - y) * 1.25) / r_, 0, 1) ** 1.8 * p)[..., None] * np.array((255, 190, 110))
        for x in lamps: fall(x, TOP - 27, 62, .34); fall(x, TOP - 29, 12, .7)
        for x in (sx - 56, sx + 56): fall(x, TOP - 18, 66, .32)
        fall(sx, TOP - 16, 40, .2)
        if hall: fall(440, TOP - 40, 90, .45); fall(440, 130, 150, .20); fall(440, 90, 40, .25)
    return np.clip(a[..., :3], 0, 255)

def bottom(c):
    """What is under the last layer: a hall with nobody in it but him, and the light of every layer running down to him."""
    l = 12; by = TOP + BASE + 12 * LH; f = by + 318; z = 'deep'; c.cavern(l, -40, W + 40, f, 292, 71, 'lr', wall=6, floor=5); k = Image.open(C + 'c_boss_final_1_idle0.png').convert('RGBA'); k = k.crop(k.getbbox())
    r = np.random.RandomState(9)
    for x in (52, 150, 490, 588): 
        for q in range(6): s_ = prop('pillar_barrens'); c.put(s_, x, f - 8 - q * 30, sh=q == 0, shade=.62 - q * .05)
    for i, (x, g) in enumerate(((104, 24), (204, 10), (436, 10), (536, 24))): c.put(prop('yd_barrens_candles'), x, f - g + 14, own=.8); c.light(x, f - g + 4, 90, VIO, .85, .24)
    c.put(prop('lm_rot_altar'), 320, f - 9, shade=.8); c.light(320, f - 60, 210, (165, 115, 255), .8, .05); c.light(320, f - 108, 110, TEAL, .4)
    for x, g in ((-6, 30), (646, 30), (250, 22), (390, 22)):                       # more of them, farther back
        for q in range(6): c.put(prop('pillar_barrens'), x, f - 14 - q * 30, sh=q == 0, shade=.36 - q * .03)
    # somebody was here before you: chalk on the wall behind him, a card, a lantern, a few lines and an arrow up
    def chalk(x, y, k=.9): 
        if 0 <= x < W: c.chalk.append((int(x), int(y), k))
    X, Y = 292, f - 168
    for q in range(15): chalk(X, Y + q); chalk(X + 11, Y + q)
    for q in range(12): chalk(X + q, Y); chalk(X + q, Y + 15)
    for dx, dy in ((5, 3), (6, 3), (4, 5), (7, 5), (3, 6), (8, 6), (4, 7), (7, 7), (5, 9), (6, 9), (3, 12), (4, 12), (5, 12), (6, 12), (7, 12), (8, 12)): chalk(X + dx, Y + dy)
    for row, w_ in ((2, 26), (7, 30), (12, 18)):
        for q in range(w_):
            if q % 9 != 8: chalk(X + 19 + q, Y + row + (1 if math.sin(q * 1.9 + row) > .2 else 0) - (1 if q % 11 == 3 else 0), .8)
    for q in range(10): chalk(X + 58, Y + 3 + q)
    for q in range(1, 4): chalk(X + 58 - q, Y + 3 + q); chalk(X + 58 + q, Y + 3 + q)
    # the light of every layer, running down to him out of the cracks in the roof
    for i, (x0, col) in enumerate(((60, (130, 240, 140)), (168, (120, 190, 255)), (236, (225, 232, 255)), (404, (255, 190, 110)), (470, (190, 130, 255)), (586, (90, 235, 205)))):
        x1 = 320 + (x0 - 320) * .10; ph = i * 1.7
        for q in range(420):
            t = q / 419.; yy = by + 58 + (f - 92 - by - 58) * t; xx = x0 + (x1 - x0) * (t ** 2.2) + math.sin(t * 9 + ph) * 5 * (1 - t); w = 1.6 - t * .5
            for o in (-1, 0, 1):
                X, Y = int(xx) + o, int(yy)
                if 0 <= X < W: c.str_.append((X, Y, np.array(col) / 255., (.95 if o == 0 else .34) * (.55 + .45 * math.sin(q * .23 + ph) ** 2)))
    return f, k
if __name__ == '__main__':
    c = Cut(); c.rock(); FLO = scenes(c); fb, king = bottom(c); shaft(c); basement(c); glints(c); c.draw(); c.lights += c.gl; c.shine(); os.makedirs('/tmp/cutlook', exist_ok=True)
    for y in range(TOP, TOP + 14):                                            # the edge of the street, and the shop's floor
        for x in range(W): c.a[y, x] = c.a[y, x] if y > TOP + 7 else np.array(((118, 112, 126), (150, 146, 158), (108, 102, 116), (96, 90, 104), (84, 78, 92), (70, 64, 78), (52, 46, 58), (36, 30, 36))[y - TOP]) * (.62 if (x + 5) % 17 else .4)
    q = np.asarray(king).astype(float).copy(); x0, y0 = 320 - king.width // 2, fb - 6 - king.height; q[..., :3] = np.clip(q[..., :3] * np.minimum(c.L[y0:y0 + king.height, x0:x0 + king.width], 1.3), 0, 255); Image.fromarray(q.astype(np.uint8)).save(ROOT + '/assets/ui/cut_king.png')      # he stands in it by himself: at the end he is not there any more
    f0 = TOP + BASE + 12 * LH; fl = c.flow[f0:]; al = fl.max(2); Image.fromarray(np.dstack([np.where(al[..., None] > 0, fl / np.maximum(1, al[..., None]) * 255, 0), al]).astype(np.uint8)).save(ROOT + '/assets/ui/cut_flow.png')      # the light that runs down to him
    Image.fromarray(street(True, True)[:360].astype(np.uint8)).save(ROOT + '/assets/ui/cut_hall.png')
    for nm, night in (('cut', True), ('cut_day', False)):
        a = c.a.copy(); t = street(night); a[:TOP] = t[:TOP]
        if not night: a[TOP:TOP + 8] *= 1.5
        im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); im = im if night else im.crop((0, 0, W, TOP + BASE)); im.save(ROOT + '/assets/ui/%s.png' % nm); print(nm, im.size, os.path.getsize(ROOT + '/assets/ui/%s.png' % nm) // 1024, 'KB')
    json.dump({'w': W, 'h': H, 'top': TOP, 'base': BASE, 'lh': LH, 'shaft': [S0, S1], 'cellar': TOP + 104, 'floors': FLO, 'bottom': fb, 'street': TOP - 4, 'king': [320, fb - 6], 'flow': f0, 'last': f0 + 168, 'lights': [[int(x), int(y), int(r), [round(float(v), 2) for v in col], round(float(g), 2)] for x, y, r, col, p, g in c.lights if g >= .12]}, open(ROOT + '/data/cut.json', 'w'))
