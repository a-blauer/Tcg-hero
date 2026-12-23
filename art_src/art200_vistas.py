# 1.10.0: a view over each of the twelve zones and over Inkhaven, in layers that slide past one another: the sky, the far country, the middle distance and
# the ground close by. The blimp's chart shows a cut of each; the flight rises out of one and comes down into the next. The trees, rocks and landmarks
# are the game's own (assets/world), set back into the air of the place. Writes assets/ui/vista/<zone>.png: four layers of 860 x 360 stacked in one sheet
# (sky, far, mid, near), <zone>_card.png (112 x 72, the picture on its ticket), and the airship the flight is made in (assets/ui/airship.png, four frames).
#   python3 art200_vistas.py [zones] | ship | view
import sys
import numpy as np
from art170_kit import *
W, H, HZ = 860, 360, 232
PROPS = json.load(open(ROOT + 'data/props.json')); _sheet = {}
M4 = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]])
def S(n):
    if n not in _sheet: _sheet[n] = Image.open(ROOT + 'assets/world/%s.png' % n).convert('RGBA')
    return _sheet[n]
def prop(id, look=0):
    m = PROPS[id]; lk = m.get('looks') or []
    if lk: x, y = lk[look % len(lk)]; return S('looks').crop((x, y, x + m['w'], y + m['h']))
    return S('props').crop((m['x'], m['y'], m['x'] + m['w'], m['y'] + m['h']))
PX = np.array([C(r, i)[:3] for r in PAL for i in range(len(PAL[r]))], int)
_near = {}
def snap(c):
    c = tuple(int(v) // 4 * 4 for v in c)
    if c not in _near: _near[c] = tuple(int(v) for v in PX[np.argmin(((PX - np.array(c)) ** 2).sum(1))])
    return _near[c]
def air(sp, col, k):
    """A thing seen through k of the place's air, back on palette colours."""
    a = np.array(sp).astype(int); o = a.copy(); m = a[..., 3] > 0; mix = a[..., :3] * (1 - k) + np.array(col[:3]) * k
    for y, x in zip(*np.nonzero(m)): o[y, x, :3] = snap(mix[y, x])
    return Image.fromarray(o.astype(np.uint8), 'RGBA')

def sky(z):
    bands = [np.array(C(*b)[:3]) for b in z['sky']]; im = np.zeros((H, W, 4), np.uint8); im[..., 3] = 255; n = len(bands) - 1
    for y in range(H):
        b = min(1.0, y / (HZ + 16.0)) ** 1.05 * n; k = min(n - 1, int(b)); f = b - k; row = np.tile(M4[y % 4], W // 4 + 1)[:W]; hi = f > (row + .5) / 16; im[y, :, :3] = np.where(hi[:, None], bands[k + 1], bands[k])
    im = Image.fromarray(im, 'RGBA'); d = ImageDraw.Draw(im); r = random.Random(z['seed'])
    if z.get('stars'):
        for _ in range(110): x, y = r.randint(0, W - 1), int(r.random() ** 1.6 * 150); im.putpixel((x, y), C('light_cool', 2))
    if z.get('sun'):
        sx, sy, sr, c = z['sun']
        for q, a in ((2.4, 22), (1.8, 30), (1.35, 40)): o = new(w=W); ImageDraw.Draw(o).ellipse([sx - sr * q, sy - sr * q, sx + sr * q, sy + sr * q], fill=C(*c)[:3] + (a,)); im.alpha_composite(o)
        d = ImageDraw.Draw(im); d.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=C(*c))
    for i in range(z.get('clouds', 5)):
        cloud(im, r.randint(0, W), r.randint(34, 170), r.uniform(.8, 1.9), z['cl'], r.randint(0, 9999))
    return im

def cloud(im, x, y, s, cl, seed):
    """A heaped cloud: rounded heads lit from the upper left, a flat shaded base."""
    q = random.Random(seed); w = int(84 * s); h = int(34 * s); N = np.zeros((h + 6, w + 6), bool); yy, xx = np.mgrid[0:h + 6, 0:w + 6]; heads = []
    for i in range(7):
        t = (i + .5) / 7; rr = (7 + 9 * math.sin(t * math.pi) * q.uniform(.7, 1.1)) * s; cx = 6 + t * (w - 12); cy = h - rr * .62 - 2; heads.append((cx, cy, rr)); N |= (xx - cx) ** 2 + ((yy - cy) * 1.12) ** 2 <= rr * rr
    N &= yy <= h - 2; o = np.zeros((h + 6, w + 6, 4), np.uint8); lit = np.zeros(N.shape)
    for cx, cy, rr in heads: m = (xx - cx) ** 2 + ((yy - cy) * 1.12) ** 2 <= rr * rr; v = 1 - (((xx - cx + rr * .35) ** 2 + (yy - cy + rr * .45) ** 2) ** .5) / (rr * 1.35); lit = np.where(m, np.maximum(lit, v), lit)
    v = lit - (yy / h) * .55 + .28 + (M4[yy % 4, xx % 4] / 16 - .5) * .10
    for i, t in ((2, -9), (1, .10), (0, .42)): o[N & (v > t)] = C(*cl[i])
    if x - w // 2 < im.width and x + w // 2 + 6 > 0 and y - h < im.height: over(im, Image.fromarray(o, 'RGBA'), x - w // 2, y - h)

def far(z):
    im = new(w=W); r = random.Random(z['seed'] + 5); px = im.load()
    for (kind, base, amp, n, body, lit, cap) in z['far']:
        P = [((i + .5 + r.uniform(-.34, .34)) * W / n, r.uniform(.45, 1.0) * amp, r.uniform(.8, 1.25)) for i in range(-1, n + 1)]; j = 0.; hs = []
        for x in range(W):
            j = j * .75 + r.uniform(-1, 1) * .9
            if kind == 'peaks': y = min(base - a + abs(x - p) * .62 * s for p, a, s in P) + j * 1.2
            elif kind == 'hills': y = base - max(a * math.exp(-((x - p) / (W / n * .62)) ** 2) for p, a, s in P) + j * .3
            elif kind == 'dunes': y = min(base - a + (abs(x - p) * .30 if x < p else abs(x - p) * .55) for p, a, s in P) + math.sin(x / 19) * 1.2
            elif kind == 'mesa': y = min(base if abs(x - p) > W / n * .36 * s else base - a + max(0, abs(x - p) - W / n * .27 * s) * 1.5 for p, a, s in P) + j * .6
            elif kind == 'spires': y = min(base - a * 1.25 + abs(x - p) * (2.5 + s) for p, a, s in P + [(p + 13, a * .6, s) for p, a, s in P]) + j * .4
            else: y = base - amp * .5 - abs(math.sin(x / 9.0 + s0(x, z['seed']))) * amp * .32 - math.sin(x / 57) * amp * .2      # canopy
            hs.append(int(min(base, y)))
        for x in range(W):
            up = hs[min(W - 1, x + 4)] - hs[max(0, x - 4)]; sunny = up < -1 if z.get('sun', [0])[0] > x else up > 1
            for y in range(hs[x], H):
                dep = y - hs[x]; c = C(*body)
                if kind in ('peaks', 'spires', 'mesa') and sunny and dep < 12 + (x * 7 % 11) + amp * .2: c = C(*lit)
                elif dep < 2: c = C(*lit)
                if kind == 'mesa' and (y // 9) % 3 == 0 and (x + y) % 7: c = C(*lit) if not sunny else c
                if cap and dep < (base - hs[x]) * .34 - 6 + (x * 5 % 7): c = C(*cap)
                px[x, y] = c
    haze(im, z); return im
def s0(x, s): return math.sin(x / 31.0 + s) * 2.0
def haze(im, z):
    """The far country fades into the air at its foot."""
    a = np.array(im); c = np.array(C(*z['sky'][-1])[:3])
    for y in range(HZ - 26, H):
        k = min(.55, (y - HZ + 26) / 60.0); row = np.tile(M4[y % 4], W // 4 + 1)[:W]; m = (a[y, :, 3] > 0) & (k > (row + .5) / 16); a[y, m, :3] = c
    im.paste(Image.fromarray(a, 'RGBA'))

def hill(im, f, ramp, i, lit, r, grain=True):
    px = im.load()
    for x in range(W):
        y0 = int(f(x)); slope = f(x + 5) - f(x - 5)
        for y in range(max(0, y0), H):
            d_ = y - y0; k = i + (1 if d_ < 10 and slope < 0.4 and (x + y * 3) % 5 else 0) - (1 if d_ > 26 and (M4[y % 4, x % 4] / 16.0) < (d_ - 26) / 60.0 else 0); px[x, y] = C(ramp, lit) if d_ < 2 else C(ramp, k)
    if grain:
        for _ in range(300): x = r.randint(0, W - 20); y = int(f(x)) + r.randint(6, 90); [px.__setitem__((min(W - 1, x + q), min(H - 1, y)), C(ramp, i - 1)) for q in range(r.randint(3, 12)) if y < H]

def mid(z):
    im = new(w=W); r = random.Random(z['seed'] + 9); g = z['mid']; f = lambda x: 262 + 7 * math.sin(x / 74 + z['seed']) + 3 * math.sin(x / 29 + 1); a = C(*z['sky'][-1])
    if g.get('water'):
        w = g['water']; rect(im, 0, 240, W, 40, C(w, g.get('wi', 4))); [rect(im, r.randint(0, W), 241 + r.randint(0, 34), r.randint(4, 18), 1, C(w, g.get('wi', 4) + 2)) for _ in range(150)]
    hill(im, f, g['ramp'], g['i'], g['i'] + 2, r); things = []
    for id, n in g['trees']:
        for q in range(n): x = r.randint(10, W - 10); things.append((f(x) + r.randint(0, 26), x, id))
    things.append((f(z['at']) + 16, z['at'], z['mark'])); keep = z['at']
    for y, x, id in sorted(things):
        if id != z['mark'] and abs(x - keep) < PROPS[z['mark']]['w'] * .55 and y > f(keep) + 4: continue
        sp = air(prop(id, r.randint(0, 3)), a, .34 - .10 * (y - 255) / 30); foot(im, x, int(y), sp.width); over(im, sp, x - sp.width // 2, int(y) - sp.height + 2)
    return im
def foot(im, x, y, w):
    o = new(w=W); ImageDraw.Draw(o).ellipse([x - w * .32, y - 3, x + w * .36, y + 3], fill=(16, 10, 24, 70)); im.alpha_composite(o)

def near(z):
    im = new(w=W); r = random.Random(z['seed'] + 13); g = z['near']; f = lambda x: 318 + 8 * math.sin(x / 97 + z['seed'] * 2) + 3 * math.sin(x / 37)
    hill(im, f, g['ramp'], g['i'], g['i'] + 2, r); th = []
    for id, n in g['trees']:
        for q in range(n):
            x = r.randint(4, W - 4)
            if PROPS[id]['h'] > 40 and 200 < x < 590: x = (x + 420) % W if (x + 420) % W < 180 or (x + 420) % W > 620 else 90      # nothing tall between you and the ship
            th.append((f(x) + r.randint(2, 30), x, id))
    for y, x, id in sorted(th): sp = air(prop(id, r.randint(0, 3)), (18, 14, 34), .16); foot(im, x, int(y), sp.width); over(im, sp, x - sp.width // 2, int(y) - sp.height + 2)
    return im

DAY = [('cloth_blue', 2), ('water', 5), ('water', 6), ('water', 7), ('cloth_blue', 4), ('ice', 4), ('foam', 0)]
WHITE = [('cloth_white', 4), ('cloth_white', 3), ('cloth_blue', 4)]; WARM = [('fur_cream', 4), ('leaf_blossom', 5), ('cloth_pink', 3)]; DIM = [('cloth_navy', 4), ('cloth_navy', 3), ('cloth_navy', 2)]
Z = {
 'meadow': dict(sky=[('cloth_blue', 2), ('water', 5), ('water', 6), ('water', 7), ('ice', 3), ('ice', 4)], sun=(640, 74, 20, ('fire', 5)), cl=WHITE, far=[('hills', 240, 46, 7, ('leaf_teal', 2), ('leaf_teal', 3), None), ('hills', 248, 30, 9, ('grass_meadow', 5), ('grass_meadow', 6), None)],
    mid=dict(ramp='grass_meadow', i=4, trees=[('tree_oak0', 7), ('tree_blossom0', 4), ('hay_bale', 6), ('stook', 4)]), mark='lm_windmill', near=dict(ramp='grass_meadow', i=3, trees=[('hay_bale', 3), ('bush_green', 9), ('flower_y', 26), ('flower_r', 18), ('grass', 26), ('tree_oak1', 2)])),
 'forest': dict(sky=[('leaf_teal', 0), ('leaf_teal', 1), ('leaf_teal', 2), ('leaf_teal', 3), ('leaf_teal', 4)], sun=(560, 96, 22, ('foam', 0)), clouds=3, cl=[('leaf_teal', 4), ('leaf_teal', 3), ('leaf_teal', 2)], far=[('canopy', 246, 50, 1, ('leaf_teal', 1), ('leaf_teal', 2), None), ('canopy', 254, 36, 1, ('leaf_dark', 3), ('leaf_dark', 4), None)],
    mid=dict(ramp='grass_forest', i=3, trees=[('tree_pine0', 12), ('tree_pine1', 9), ('tree_darkoak0', 9)]), mark='lm_hollow_tree', near=dict(ramp='grass_forest', i=2, trees=[('tree_darkoak1', 4), ('fern', 24), ('fallen_log', 3), ('mushrooms', 9), ('bush_dark', 8)])),
 'autumn': dict(sky=[('cloth_orange', 1), ('cloth_orange', 2), ('cloth_orange', 3), ('fire', 4), ('fire', 5)], sun=(600, 150, 30, ('fire', 5)), cl=[('fur_cream', 4), ('cloth_orange', 4), ('cloth_orange', 3)], far=[('hills', 240, 50, 6, ('leaf_autumn', 3), ('leaf_autumn', 4), None), ('hills', 250, 34, 9, ('leaf_autumn', 1), ('leaf_autumn', 3), None)],
    mid=dict(ramp='grass_autumn', i=4, trees=[('tree_maple0', 9), ('tree_gold0', 8), ('tree_autumn0', 7), ('stook', 4)]), mark='lm_chapel', near=dict(ramp='grass_autumn', i=3, trees=[('tree_maple1', 3), ('pumpkin', 14), ('grass_russet', 26), ('bush_ember', 8), ('hay_bale', 2)])),
 'coast': dict(sky=[('cloth_blue', 2), ('water', 5), ('water', 6), ('water', 7), ('ice', 4), ('foam', 0)], sun=(520, 70, 20, ('fire', 5)), cl=WHITE, far=[('mesa', 240, 30, 5, ('leaf_teal', 2), ('leaf_teal', 3), None)],
    mid=dict(ramp='sand', i=4, water='water', wi=5, trees=[('tree_palm0', 8), ('tree_palm1', 7), ('rock_beach', 8), ('bush_sea', 6)]), mark='lm_lighthouse', near=dict(ramp='sand', i=3, trees=[('tree_palm1', 2), ('driftwood', 6), ('shell', 14), ('seagrass', 22), ('rock_beach', 5), ('anchor', 1)])),
 'swamp': dict(sky=[('grass_swamp', 1), ('grass_swamp', 3), ('water_swamp', 5), ('water_swamp', 6), ('grass_swamp', 7)], sun=(330, 110, 18, ('foam', 0)), clouds=6, cl=[('grass_swamp', 7), ('water_swamp', 6), ('water_swamp', 5)], far=[('canopy', 246, 40, 1, ('water_swamp', 4), ('water_swamp', 5), None)],
    mid=dict(ramp='grass_swamp', i=3, water='water_swamp', wi=4, trees=[('tree_willow0', 9), ('tree_willow1', 7), ('tree_snag0', 6), ('reeds', 24)]), mark='lm_stilt_hut', near=dict(ramp='grass_swamp', i=2, trees=[('reeds_rush', 26), ('tree_snag0', 2), ('lantern_post', 2), ('bush_swamp', 9), ('mushrooms', 6)])),
 'fungal': dict(sky=[('cloth_navy', 0), ('cloth_purple', 0), ('cloth_purple', 1), ('cloth_purple', 2), ('leaf_teal', 1), ('leaf_teal', 2)], stars=True, clouds=3, cl=[('cloth_purple', 3), ('cloth_purple', 2), ('cloth_purple', 1)], far=[('hills', 242, 44, 8, ('cloth_purple', 1), ('cloth_purple', 2), None), ('canopy', 252, 34, 1, ('moss_fungal', 1), ('moss_fungal', 3), None)],
    mid=dict(ramp='moss_fungal', i=3, trees=[('tree_shroomtree0', 12), ('tree_shroomtree1', 12), ('shroom_lamp', 9)]), mark='lm_giant_cap', near=dict(ramp='moss_fungal', i=2, trees=[('glowshrooms', 20), ('shroom_lamp', 5), ('mushrooms', 9), ('tree_shroomtree0', 3), ('flower_glow', 24)])),
 'steppe': dict(sky=[('slate', 2), ('slate', 3), ('slate', 4), ('cloth_navy', 4), ('wheat', 4), ('wheat', 5)], sun=(610, 190, 22, ('fire', 5)), clouds=9, cl=[('slate', 5), ('slate', 4), ('slate', 2)], far=[('mesa', 242, 40, 6, ('grass_steppe', 3), ('grass_steppe', 4), None), ('hills', 250, 20, 7, ('grass_steppe', 4), ('grass_steppe', 6), None)],
    mid=dict(ramp='grass_steppe', i=4, trees=[('tree_acacia0', 8), ('standing_stone', 6), ('bush_dry', 12)]), mark='lm_storm_spire', near=dict(ramp='grass_steppe', i=3, trees=[('drygrass', 34), ('menhir1', 2), ('banner_steppe', 2), ('bush_dry', 9)])),
 'desert': dict(sky=[('water', 5), ('water', 6), ('water', 7), ('sand', 6), ('sand', 7), ('fire', 5)], sun=(430, 80, 26, ('fire', 5)), clouds=2, cl=WARM, far=[('dunes', 242, 42, 5, ('desert', 4), ('desert', 6), None), ('dunes', 250, 28, 7, ('desert', 3), ('desert', 5), None)],
    mid=dict(ramp='desert', i=5, trees=[('cactus', 14), ('tree_palm0', 5), ('rock_sand', 8), ('pillar_desert', 4)]), mark='lm_sand_head', near=dict(ramp='desert', i=4, trees=[('cactus', 6), ('bush_dry', 9), ('bones', 5), ('pillar_desert', 2), ('rock_sand', 5), ('urn', 2)])),
 'barrens': dict(sky=[('barrens', 0), ('barrens', 1), ('barrens', 3), ('leaf_red', 2), ('leaf_red', 3), ('leaf_red', 4)], sun=(560, 160, 34, ('leaf_autumn', 5)), clouds=5, cl=[('leaf_red', 4), ('leaf_red', 3), ('barrens', 3)], far=[('mesa', 242, 56, 5, ('barrens', 2), ('barrens', 4), None), ('mesa', 250, 28, 8, ('barrens', 1), ('barrens', 3), None)],
    mid=dict(ramp='barrens', i=4, trees=[('tree_dead0', 9), ('bone_pile', 7), ('rock_red', 9), ('pillar_barrens', 4)]), mark='lm_titan_skull', near=dict(ramp='barrens', i=3, trees=[('tree_dead0', 3), ('bones', 14), ('skull', 6), ('skull_pole', 3), ('drygrass', 18), ('rock_red', 4)])),
 'volcanic': dict(sky=[('ash', 0), ('ash', 1), ('fire', 0), ('fire', 1), ('fire', 2), ('fire', 3)], clouds=7, cl=[('lava', 3), ('ash', 3), ('ash', 1)], far=[('peaks', 242, 96, 4, ('basalt', 1), ('lava', 2), ('lava', 3)), ('peaks', 250, 40, 9, ('basalt', 0), ('basalt', 2), None)],
    mid=dict(ramp='ash', i=3, water='lava', wi=2, trees=[('tree_charred0', 12), ('rock_ash', 12), ('rock_obsidian', 7)]), mark='lm_obsidian_spire', near=dict(ramp='ash', i=2, trees=[('rock_ash', 8), ('brazier', 3), ('vent', 9), ('tree_charred0', 3), ('rock_obsidian', 4)])),
 'crystal': dict(sky=[('cloth_navy', 0), ('cloth_blue', 0), ('crystal_violet', 0), ('crystal_violet', 1), ('crystal_violet', 2), ('crystal_violet', 4)], stars=True, clouds=3, cl=[('crystal_violet', 4), ('crystal_violet', 2), ('crystal_violet', 1)], far=[('spires', 244, 74, 9, ('ground_crystal', 1), ('crystal_violet', 2), None), ('spires', 252, 40, 13, ('ground_crystal', 0), ('ground_crystal', 4), None)],
    mid=dict(ramp='ground_crystal', i=3, trees=[('tree_crystaltree0', 16), ('crystal_p', 12), ('crystal_c', 10)]), mark='lm_great_crystal', near=dict(ramp='ground_crystal', i=2, trees=[('crystal_p', 8), ('crystal_c', 8), ('tree_crystaltree0', 3), ('flower_glow', 26), ('lamp', 2)])),
 'tundra': dict(sky=[('cloth_blue', 0), ('cloth_blue', 1), ('water', 4), ('water', 6), ('ice', 3), ('ice', 4)], sun=(610, 176, 18, ('foam', 0)), clouds=4, cl=[('snow', 7), ('snow', 5), ('snow', 2)], far=[('peaks', 240, 104, 5, ('water', 4), ('water', 6), ('snow', 7)), ('peaks', 250, 50, 8, ('water', 3), ('water', 5), ('snow', 6))],
    mid=dict(ramp='snow', i=4, trees=[('tree_snowpine0', 14), ('tree_snowpine1', 12), ('rock_snow', 8)]), mark='lm_frozen_ship', near=dict(ramp='snow', i=3, trees=[('tree_snowpine1', 4), ('icespike', 6), ('frostgrass', 24), ('rock_snow', 5), ('fallen_log', 2)])),
 'vault': dict(sky=[('cloth_navy', 0), ('cloth_navy', 1), ('cloth_blue', 0), ('cloth_blue', 1), ('water', 4), ('water', 5)], sun=(560, 86, 22, ('foam', 0)), stars=True, clouds=5, cl=DIM, far=[('spires', 244, 30, 6, ('cloth_navy', 1), ('cloth_navy', 3), None)],
    mid=dict(ramp='slate', i=2, water='water', wi=2, trees=[('rock_beach', 9), ('standing_stone', 7), ('tree_dead0', 4)]), mark='lm_sunk_chapel', near=dict(ramp='slate', i=1, trees=[('rock_beach', 6), ('menhir0', 3), ('seagrass', 18), ('driftwood', 5), ('lantern_post', 2)])),
}
for i, k in enumerate(Z): Z[k]['seed'] = 11 + i * 7; Z[k].setdefault('at', 600)      # to the right of where the ship lifts off and sets down

def home():
    """Inkhaven by day: its wall and towers from the title's own picture, under a clear sky."""
    z = dict(Z['meadow'], seed=3, sun=(250, 80, 20, ('fire', 5)), at=600); L = [sky(z), far(z)]; c = Image.open(ROOT + 'assets/ui/title_city.png').convert('RGBA'); a = np.array(c).astype(int)
    m = a[..., 3] > 0; k = np.array([[1.28, 1.24, 1.16]]); a[m, :3] = np.clip(a[m, :3] * k + 38, 0, 255); o = np.array(c)
    for y, x in zip(*np.nonzero(m)): o[y, x, :3] = snap(a[y, x, :3])
    o[236:254, :, :] = np.where((np.arange(700)[None, :, None] < 205) | (np.arange(700)[None, :, None] > 566), 0, o[236:254]); city = Image.fromarray(o, 'RGBA'); mm = new(w=W); r = random.Random(4); f = lambda x: 258 + 5 * math.sin(x / 80); over(mm, city, 214, 8); hill(mm, f, 'grass_meadow', 4, 6, r)
    for q in range(15): x = r.randint(8, W - 8); y = f(x) + r.randint(6, 34); sp = air(prop(r.choice(['tree_oak0', 'tree_blossom0', 'tree_oak1']), q), C(*z['sky'][-1]), .25); foot(mm, x, int(y), 50); (abs(x - 600) > 60) and over(mm, sp, x - 30, int(y) - sp.height + 2)
    L += [mm, near(z)]; return L

def make(name):
    z = Z.get(name); L = home() if name == 'home' else [sky(z), far(z), mid(z), near(z)]; os.makedirs(ROOT + 'assets/ui/vista', exist_ok=True)
    s = Image.new('RGBA', (W, H * 4)); [s.paste(l, (0, i * H)) for i, l in enumerate(L)]; s.save(ROOT + 'assets/ui/vista/%s.png' % name)
    o = L[0].copy(); [o.alpha_composite(l) for l in L[1:]]; at = 600; top = {'home': 158, 'volcanic': 150, 'forest': 136, 'fungal': 138, 'steppe': 156, 'desert': 182, 'barrens': 170}.get(name, 150)
    c = o.crop((at - 84, top, at + 84, top + 108)); c = c.crop((0, 0, 168, 108)); c.save(ROOT + 'assets/ui/vista/%s_card.png' % name); return o

def ship():
    """The Wayfarer: a red and cream airship with an open deck slung under it, two brass propellers turning at the stern. The passenger is drawn by the game."""
    fr = []; w, h = 200, 132
    for k in range(4):
        im = np.zeros((h, w, 4), np.uint8); yy, xx = np.mgrid[0:h, 0:w]; cx, cy, a, b = 100., 40., 86., 33.
        def ell(cx, cy, a, b): return ((xx - cx) / a) ** 2 + ((yy - cy) / b) ** 2
        def put(m, c): im[m] = c
        for s in (-1, 1): put((abs(xx - 22 - (yy - cy) * s * .10) < 15 - np.abs(yy - cy - s * 26) * .55) & ((yy - cy) * s > 8) & ((yy - cy) * s < 36), C('cloth_red', 1)); put((abs(xx - 24 - (yy - cy) * s * .10) < 11 - np.abs(yy - cy - s * 24) * .5) & ((yy - cy) * s > 10) & ((yy - cy) * s < 32), C('cloth_red', 2))
        e = ell(cx, cy, a, b); body = e <= 1; u = (xx - cx) / a; v = (yy - cy) / b; pro = np.sqrt(np.clip(1 - u * u, 0, 1)); g = v / np.maximum(pro, .02)          # where on the gore's round a pixel sits
        nz = np.sqrt(np.clip(1 - np.clip(e, 0, 1), 0, 1)); li = -u * .25 - v * .72 + nz * .55 + (M4[yy % 4, xx % 4] / 16 - .5) * .05; q = np.digitize(li, (-.30, .06, .44, .80)); gore = np.digitize(g, (-.62, -.2, .24, .64))
        for i in range(5):
            for col, ramp in ((0, 'cloth_red'), (1, 'fur_cream')): put(body & (q == i) & ((gore % 2 == 0) == (col == 0)), C(ramp, min(i, len(PAL[ramp]) - 1)))
        for t in (-.62, -.2, .24, .64): put(body & (np.abs(g - t) * pro * b < .6), C('cloth_red', 0))
        for ux in (-.55, 0, .55): put(body & (np.abs(u - ux * pro ** .12) * a < .6), C('gold', 2 if ux else 3))
        put((np.abs(xx - 186) < 4) & (np.abs(yy - cy) < 6), C('gold', 3)); put((np.abs(xx - 185) < 3) & (np.abs(yy - cy + 2) < 2), C('gold', 5))
        im2 = Image.fromarray(im, 'RGBA'); d = ImageDraw.Draw(im2)
        # the emblem: a card
        rect(im2, 92, 29, 17, 24, C('ink', 1)); rect(im2, 93, 30, 15, 22, C('ui_paper', 4)); rect(im2, 95, 32, 11, 18, C('cloth_blue', 2)); d.polygon([(100, 34), (105, 41), (100, 48), (96, 41)], fill=C('gold', 4))
        # ropes, the deck and its rail
        for x0, x1 in ((52, 66), (76, 80), (124, 120), (148, 134)): d.line([(x0, 66 + (4 if 60 < x0 < 140 else 0)), (x1, 96)], fill=C('straw', 1))
        rect(im2, 62, 97, 76, 3, C('wood', 4)); [rect(im2, x, 91, 2, 7, C('wood', 3)) for x in range(63, 138, 9)]; rect(im2, 61, 90, 78, 2, C('wood', 5))
        d.polygon([(58, 100), (142, 100), (136, 112), (128, 116), (72, 116), (64, 112)], fill=C('wood', 2)); d.polygon([(58, 100), (142, 100), (141, 103), (59, 103)], fill=C('wood', 4)); [d.line([(61 + i, 105 + i * 1), (139 - i, 105 + i * 1)], fill=C('wood', 3 if i % 4 else 1)) for i in range(0, 11)]
        for x in (76, 91, 106, 121): d.ellipse([x - 4, 104, x + 4, 112], fill=C('brass', 3)); d.ellipse([x - 3, 105, x + 3, 111], fill=C('fire', 4)); im2.putpixel((x - 1, 106), C('fire', 5))
        for x in (66, 130): rect(im2, x, 114, 7, 7, C('leather', 2)); rect(im2, x, 114, 7, 1, C('leather', 3))          # sandbags
        rect(im2, 135, 82, 2, 10, C('iron', 3)); rect(im2, 132, 78, 8, 7, C('light_warm', 2)); d.rectangle([131, 77, 140, 85], outline=C('iron', 1))          # the lamp at the bow
        rect(im2, 48, 104, 12, 3, C('iron', 3)); rect(im2, 44, 102, 5, 7, C('brass', 3)); L_ = (15, 11, 4, 11)[k]; tw = (2, 3, 3, 3)[k]; d.ellipse([44 - tw, 105 - L_, 45 + tw // 2, 105 + L_], fill=C('brass', 4), outline=C('brass', 2)); rect(im2, 43, 104, 3, 3, C('gold', 5))      # the propeller
        a_ = np.array(im2); al = a_[..., 3] > 0; ed = np.zeros_like(al)
        for dy, dx in ((0, 1), (1, 0), (0, -1), (-1, 0)): ed |= np.roll(np.roll(al, dy, 0), dx, 1)
        ed &= ~al; ed[:, 0] = ed[:, -1] = False; a_[ed] = C('ink', 0); fr.append(Image.fromarray(a_, 'RGBA'))
    s = Image.new('RGBA', (w * 4, h)); [s.paste(x, (i * w, 0)) for i, x in enumerate(fr)]; s.save(ROOT + 'assets/ui/airship.png'); return fr[0]

def clouds():
    """Six heaped clouds, white, for the flight (the game tints them for the hour), and a bank of them that runs on into itself."""
    s = new(w=640, h=230); x = 4
    for i, k in enumerate((.7, 1.0, 1.35, 1.7)): cloud(s, x + int(44 * k), 70, k, WHITE, 40 + i); x += int(88 * k) + 10
    r = random.Random(8); lp = new(w=640, h=120); rect(lp, 0, 74, 640, 46, C('cloth_white', 3))
    for row, y in ((0, 66), (1, 92), (2, 122)):
        for i in range(9):
            x, yy, k, sd = int((i + .5 * (row % 2)) * 71), y + r.randint(-4, 4), r.uniform(1.25, 1.75), 90 + row * 20 + i
            for w_ in [q for q in (-640, 0, 640) if -140 < x + q < 780]: cloud(lp, x + w_, yy, k, WHITE if row else [('cloth_white', 3), ('cloth_blue', 4), ('cloth_blue', 3)], sd)
    a = np.array(lp); s.paste(Image.fromarray(a, 'RGBA'), (0, 108)); s.save(ROOT + 'assets/ui/vista/clouds.png')

if __name__ == '__main__':
    A = sys.argv[1:]; names = [a for a in A if a in Z or a == 'home'] or (['home'] + list(Z) if 'ship' not in A else [])
    out = [(n, make(n)) for n in names]
    if 'ship' in A or not A: ship(); clouds()
    if out:
        o = Image.new('RGB', (3 * 430, ((len(out) + 2) // 3) * 180)); [o.paste(im.convert('RGB').resize((430, 180), Image.LANCZOS), ((i % 3) * 430, (i // 3) * 180)) for i, (n, im) in enumerate(out)]; o.save('/tmp/vistas.png')
