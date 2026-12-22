"""1.8.0: what stands, hangs, rolls and falls underground.
    python3 art180_under.py       adds its props to assets/world/props.png + data/props.json, and writes assets/world/under.png + data/under.json (the moving things)
"""
import json, math, os, random
import numpy as np
from PIL import Image
from art180_walls import RAMPS, ramp, ROOT

class Pic:
    def __init__(self, w, h): self.w, self.h = w, h; self.a = np.zeros((h, w, 4), np.uint8)
    def px(self, x, y, c):
        x, y = int(x), int(y)
        if 0 <= x < self.w and 0 <= y < self.h: self.a[y, x] = (*c, 255)
    def rect(self, x, y, w, h, c):
        for yy in range(int(y), int(y + h)):
            for xx in range(int(x), int(x + w)): self.px(xx, yy, c)
    def shade(self, inside, r, lo, hi, lx=-.6, ly=-.8):
        """Fills where inside(x, y) gives (nx, ny, nz) with steps lo..hi of ramp r by how it faces the light."""
        for y in range(self.h):
            for x in range(self.w):
                n = inside(x + .5, y + .5)
                if n is None: continue
                l = max(0, min(1, .5 + .5 * (n[0] * lx + n[1] * ly + n[2] * .55))); self.px(x, y, r[int(round(lo + (hi - lo) * l))])
    def ball(self, cx, cy, rx, ry, r, lo, hi, cut=None):
        def f(x, y):
            dx, dy = (x - cx) / rx, (y - cy) / ry; d = dx * dx + dy * dy
            if d > 1 or (cut and not cut(x, y)): return None
            return (dx, dy, math.sqrt(1 - d))
        self.shade(f, r, lo, hi)
    def poly(self, pts, c):
        ys = [p[1] for p in pts]
        for y in range(int(min(ys)), int(max(ys)) + 1):
            xs = []
            for i in range(len(pts)):
                (x0, y0), (x1, y1) = pts[i], pts[(i + 1) % len(pts)]
                if (y0 <= y + .5) != (y1 <= y + .5): xs.append(x0 + (y + .5 - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for i in range(0, len(xs) - 1, 2): self.rect(round(xs[i]), y, round(xs[i + 1]) - round(xs[i]), 1, c)
    def line(self, x0, y0, x1, y1, c, w=1):
        n = int(max(abs(x1 - x0), abs(y1 - y0), 1))
        for i in range(n + 1): self.rect(round(x0 + (x1 - x0) * i / n), round(y0 + (y1 - y0) * i / n), w, w, c)
    def outline(self, c):
        s = self.a[..., 3] > 0; o = np.zeros_like(s)
        o[1:] |= s[:-1]; o[:-1] |= s[1:]; o[:, 1:] |= s[:, :-1]; o[:, :-1] |= s[:, 1:]; self.a[o & ~s] = (*c, 255); return self
    def paste(self, p, x, y):
        for yy in range(p.h):
            for xx in range(p.w):
                if p.a[yy, xx, 3]: self.px(x + xx, y + yy, tuple(p.a[yy, xx, :3]))

INK = ramp('ink')[1]; FIRE = ramp('fire'); IRON = ramp('iron'); BONE = ramp('salt'); STONE = ramp('stone_warm'); WOOD = ramp('wood'); WD = ramp('wood_dark'); ICE = ramp('ice'); SNOW = ramp('snow'); TEAL = ramp('magic_teal'); VIO = ramp('petal_violet'); SAND = ramp('sandstone'); STRAW = ramp('straw'); SOIL = ramp('soil'); GRAY = ramp('stone')

def flame(p, x, y, r=FIRE, big=1):
    for (dx, dy, s) in [(0, 0, 3), (1, 0, 3), (-1, -1, 2), (0, -1, 4), (1, -1, 4), (2, -1, 2), (0, -2, 4), (1, -2, 5), (0, -3, 3), (1, -3, 4), (1, -4, 3)] + ([(0, -4, 3), (0, -5, 2)] if big else []): p.px(x + dx, y + dy, r[min(len(r) - 1, s)])

# ---- on the walls: tall pictures with nothing in their lower half, so that they hang on the face of the rock behind the tile they are on
def sconce():
    p = Pic(12, 48); p.rect(4, 14, 3, 9, WD[3]); p.rect(6, 14, 1, 9, WD[1]); p.rect(3, 13, 5, 2, IRON[4]); p.rect(3, 19, 5, 1, IRON[2]); p.rect(4, 23, 3, 2, IRON[3]); p.outline(INK); flame(p, 5, 12); return p
def sconce_lamp():
    p = Pic(14, 48); p.rect(3, 9, 7, 1, IRON[4]); p.rect(3, 9, 1, 5, IRON[3]); p.rect(9, 10, 1, 3, IRON[2]); p.rect(6, 13, 7, 9, IRON[1]); p.rect(7, 15, 5, 6, FIRE[4]); p.rect(8, 16, 3, 4, FIRE[5]); p.rect(6, 13, 7, 1, IRON[4]); p.rect(6, 21, 7, 1, IRON[3]); p.outline(INK); return p
def sconce_shroom():
    p = Pic(22, 48)
    for (cx, cy, rx) in [(8, 16, 7), (15, 23, 5), (6, 27, 4)]:
        p.rect(cx - 1, cy, 2, 3, TEAL[1]); p.ball(cx, cy, rx, rx * .6, TEAL, 1, 4, lambda x, y, cy=cy: y < cy + 1)
        for i in range(-rx + 2, rx - 1, 2): p.px(cx + i, cy + 1, TEAL[4])
    return p.outline(INK)
def sconce_skull():
    p = Pic(16, 48); p.rect(2, 22, 12, 2, SAND[4]); p.rect(2, 24, 12, 1, SAND[1]); p.ball(8, 18, 4.5, 4.5, BONE, 1, 4); p.rect(5, 18, 2, 2, INK); p.rect(9, 18, 2, 2, INK); p.rect(6, 21, 4, 1, BONE[2])
    for x, h in ((3, 5), (12, 4)): p.rect(x, 22 - h, 2, h, ramp('cloth_white')[3])
    p.rect(7, 9, 2, 5, ramp('cloth_white')[3]); p.outline(INK)
    for x, y in ((3, 16), (12, 17), (7, 8)): p.px(x, y, FIRE[5]); p.px(x, y - 1, FIRE[4]); p.px(x + 1, y, FIRE[4])
    return p

# ---- the gates between the parts of a dungeon: each its own, 56 by 44 like the old one
def gate_autumn():
    p = Pic(56, 44)
    for x in (2, 46): p.rect(x, 4, 8, 40, STONE[3]); p.rect(x, 4, 2, 40, STONE[5]); p.rect(x + 6, 4, 2, 40, STONE[1]); [p.rect(x, y, 8, 1, STONE[1]) for y in range(11, 44, 7)]
    p.rect(0, 2, 56, 7, WD[3]); p.rect(0, 2, 56, 2, WD[4]); p.rect(0, 8, 56, 1, WD[1])
    for i in range(6): p.rect(11 + i * 6, 9, 4, 33, WOOD[3]); p.rect(11 + i * 6, 9, 1, 33, WOOD[5]); p.rect(14 + i * 6, 9, 1, 33, WOOD[1]); p.poly([(11 + i * 6, 42), (15 + i * 6, 42), (13 + i * 6, 44)], WOOD[2])
    for y in (15, 28): p.rect(10, y, 36, 4, WD[3]); p.rect(10, y, 36, 1, WD[4]); p.rect(10, y + 3, 36, 1, WD[1])
    p.ball(28, 24, 8, 8, STONE, 1, 5); p.ball(28, 24, 2.4, 2.4, SOIL, 0, 1)      # a millstone for a boss
    for k in range(8): p.line(28 + 3 * math.cos(k * .785), 24 + 3 * math.sin(k * .785), 28 + 6.5 * math.cos(k * .785 + .3), 24 + 6.5 * math.sin(k * .785 + .3), STONE[2])
    return p.outline(INK)
def gate_fungal():
    p = Pic(56, 44); r = random.Random(5); B = ramp('basalt'); M = ramp('moss_fungal')
    for x in range(4, 52, 3):                                 # a curtain of threads grown across, thick as rope
        c = M if r.random() < .6 else VIO; x0 = x
        for y in range(3, 44):
            x0 += r.uniform(-.45, .45); p.rect(x0, y, 3, 1, c[2]); p.px(x0, y, c[4] if len(c) > 4 else c[-1])
    for _ in range(16):
        x, y, w = r.randrange(4, 48), r.randrange(6, 40), r.choice([4, 5, 7]); c = TEAL if r.random() < .5 else VIO; p.ball(x + w / 2, y, w / 2 + .5, 3, c, 1, 4, lambda xx, yy, y=y: yy < y + 1)
    p.ball(28, 23, 9, 8, M, 1, 6); p.ball(28, 23, 4, 4, B, 0, 1); p.px(26, 21, TEAL[4]); p.px(30, 24, TEAL[4])
    return p.outline(INK)
def gate_barrens():
    p = Pic(56, 44)
    for x in (1, 47): p.rect(x, 3, 8, 41, SAND[3]); p.rect(x, 3, 2, 41, SAND[5]); p.rect(x + 6, 3, 2, 41, SAND[1]); p.rect(x - 1, 3, 10, 3, SAND[4]); p.rect(x - 1, 40, 10, 4, SAND[2])
    for i in range(6):                                        # bars of long bones
        x = 11 + i * 6; p.rect(x, 7, 3, 36, BONE[3]); p.rect(x, 7, 1, 36, BONE[4]); p.rect(x + 2, 7, 1, 36, BONE[1])
        for y in (7, 24, 41): p.rect(x - 1, y, 5, 2, BONE[4]); p.rect(x - 1, y + 2, 5, 1, BONE[1])
    p.rect(9, 3, 38, 4, SAND[3]); p.rect(9, 3, 38, 1, SAND[5]); p.ball(28, 19, 7, 7, BONE, 1, 4); p.rect(23, 18, 4, 4, INK); p.rect(30, 18, 4, 4, INK); p.rect(27, 23, 2, 2, INK); p.rect(24, 26, 9, 3, BONE[2]); [p.px(x, 27, INK) for x in range(25, 33, 2)]
    return p.outline(INK)
def gate_tundra():
    p = Pic(56, 44); r = random.Random(9); x = 2
    while x < 53:                                             # a wall of ice pillars, with timbers frozen into it
        w = r.choice([5, 6, 7, 8]); t = r.randrange(0, 9); p.poly([(x, 44), (x, t + 5), (x + w / 2, t), (x + w, t + 5), (x + w, 44)], ICE[2]); p.rect(x, t + 5, 2, 39 - t, ICE[4]); p.rect(x + w - 2, t + 6, 2, 38 - t, ICE[0]); p.line(x + 2, t + 14, x + w - 2, t + 24, ICE[3]); x += w - 1
    for y in (14, 31): p.rect(1, y, 54, 4, WD[3]); p.rect(1, y, 54, 1, SNOW[7]); p.rect(1, y + 3, 54, 1, WD[1])
    for x in (12, 28, 42): p.rect(x, 12, 3, 25, IRON[3]); p.rect(x, 12, 1, 25, IRON[5])
    return p.outline(INK)

# ---- on the floor
def tomb(ramp_, lid):
    p = Pic(38, 26); r = ramp_; p.rect(1, 6, 36, 12, r[4]); p.rect(1, 6, 36, 1, r[5]); p.rect(3, 8, 32, 8, r[3]); p.rect(1, 18, 36, 8, r[2]); p.rect(1, 18, 36, 1, r[1]); [p.rect(x, 20, 5, 4, r[1]) for x in range(4, 34, 8)]
    if lid == 'sword': p.rect(8, 11, 20, 2, IRON[4]); p.rect(8, 9, 2, 6, IRON[3]); p.rect(4, 11, 4, 2, WD[3])
    elif lid == 'skull': p.ball(10, 12, 3.6, 3.4, BONE, 1, 4); p.px(9, 12, INK); p.px(11, 12, INK); p.rect(16, 11, 14, 2, BONE[3]); p.rect(16, 13, 14, 1, BONE[1])
    else: p.ball(19, 12, 4, 3.4, STRAW, 1, 4); [p.line(19, 12, 19 + 9 * math.cos(a), 12 + 3.4 * math.sin(a), STRAW[3]) for a in (0, .8, 2.4, 3.1, 3.9, 5.5)]
    return p.outline(INK)
def sacks():
    p = Pic(34, 26); c = ramp('cloth_brown')
    for (x, y, rx, ry) in [(9, 18, 8, 7), (24, 18, 8, 7), (17, 10, 8, 6.5)]: p.ball(x, y, rx, ry, c, 0, 4); p.rect(x - 2, y - ry - 1, 4, 3, c[2]); p.rect(x - 2, y - ry + 1, 4, 1, STRAW[3])
    p.rect(27, 24, 5, 1, STRAW[4]); p.rect(29, 23, 2, 1, STRAW[4]); return p.outline(INK)
def millstone_lean():
    p = Pic(32, 30); p.ball(16, 15, 14, 14, STONE, 1, 5); p.ball(16, 15, 4, 4, SOIL, 0, 1)
    for k in range(10): a = k * math.tau / 10; p.line(16 + 5 * math.cos(a), 15 + 5 * math.sin(a), 16 + 12 * math.cos(a + .35), 15 + 12 * math.sin(a + .35), STONE[2])
    return p.outline(INK)
def stalag(r, seed, w=22, h=30):
    p = Pic(w, h); q = random.Random(seed)
    for (cx, b, t, hw) in [(w * .3, h, h * .38, w * .2), (w * .72, h, h * .5, w * .17), (w * .5, h, 1, w * .27)]:
        for y in range(int(t), int(b)):
            k = hw * (max(0, y - t) / (b - t)) ** .8 + .6; wob = .5 * math.sin(y * .9 + cx)
            for x in range(int(cx - k + wob), int(cx + k + wob) + 1):
                u = (x - cx - wob) / max(.6, k); s = 4 if u < -.55 else (5 if u < -.1 and y % 7 < 2 else (3 if u < .25 else (2 if u < .7 else 1))); p.px(x, y, r[min(len(r) - 1, s)])
    return p.outline(INK)
def ice_pillar():
    p = Pic(28, 50)
    p.poly([(5, 50), (8, 38), (10, 24), (9, 10), (4, 0), (24, 0), (19, 10), (18, 24), (20, 38), (23, 50)], ICE[2]); p.poly([(5, 50), (8, 38), (10, 24), (9, 10), (4, 0), (10, 0), (12, 10), (13, 24), (11, 38), (9, 50)], ICE[4]); p.poly([(18, 50), (17, 38), (16, 24), (17, 10), (19, 0), (24, 0), (19, 10), (18, 24), (20, 38), (23, 50)], ICE[0])
    p.line(14, 4, 15, 20, ICE[3]); p.line(13, 28, 15, 44, ICE[3]); p.rect(4, 47, 20, 3, SNOW[7]); return p.outline(ramp('slate')[1])
def frozen_troll():
    p = Pic(34, 44); G = ramp('skin_goblin'); p.ball(17, 28, 10, 13, G, 0, 2); p.ball(17, 13, 7, 7, G, 0, 2); p.rect(8, 22, 4, 14, G[1]); p.rect(23, 20, 4, 14, G[1]); p.rect(13, 12, 2, 2, INK); p.rect(19, 12, 2, 2, INK); p.rect(14, 17, 7, 1, INK); p.px(14, 16, BONE[4]); p.px(20, 16, BONE[4])
    out = Pic(34, 44); out.poly([(2, 44), (1, 20), (7, 3), (17, 0), (28, 4), (33, 22), (32, 44)], ICE[2])
    for y in range(44):
        for x in range(34):
            if p.a[y, x, 3] and out.a[y, x, 3]: c = p.a[y, x, :3]; i = ICE[2]; out.px(x, y, tuple(int(c[k] * .45 + i[k] * .55) for k in range(3)))
    out.line(5, 8, 3, 34, ICE[4], 2); out.line(12, 3, 22, 2, ICE[4]); out.line(29, 10, 31, 38, ICE[1], 2); out.line(20, 6, 27, 22, ICE[4]); return out.outline(ramp('slate')[1])
def bone_altar():
    p = Pic(48, 34); p.rect(3, 14, 42, 8, SAND[4]); p.rect(3, 14, 42, 1, SAND[5]); p.rect(5, 22, 38, 12, SAND[2]); [p.ball(9 + i * 8, 27, 3.4, 3.2, BONE, 1, 4) for i in range(5)]
    for i in range(5): p.px(8 + i * 8, 27, INK); p.px(10 + i * 8, 27, INK)
    p.ball(24, 8, 5.5, 5.5, BONE, 1, 4); p.rect(20, 8, 3, 3, INK); p.rect(25, 8, 3, 3, INK); p.rect(21, 13, 7, 1, BONE[2])
    for x in (8, 38): p.rect(x, 7, 3, 7, ramp('cloth_white')[3]); 
    p.outline(INK); [flame(p, x, 6, TEAL, 0) for x in (9, 39)]; return p
def pews():
    p = Pic(40, 20); p.rect(1, 2, 38, 4, WOOD[4]); p.rect(1, 6, 38, 6, WOOD[2]); p.rect(1, 12, 38, 3, WOOD[4]); p.rect(3, 15, 3, 5, WOOD[1]); p.rect(34, 15, 3, 5, WOOD[1]); p.rect(1, 2, 38, 1, WOOD[5]); [p.rect(x, 7, 1, 4, WOOD[1]) for x in range(8, 38, 8)]; return p.outline(INK)
def hanging_roots():
    p = Pic(44, 48); r = random.Random(3); B = ramp('bark')
    for _ in range(13):
        x = r.uniform(3, 40); w = r.choice([1, 2, 3])
        for y in range(8, 8 + r.randrange(16, 34)): p.rect(x, y, w, 1, B[3]); p.px(x, y, B[5]); x += r.uniform(-.6, .6); w = max(1, w - (1 if r.random() < .03 else 0))
    return p.outline(INK)

PROPS = {'sconce': (sconce, 0, None, 'torch'), 'sconce_lamp': (sconce_lamp, 0, None, 'lamp'), 'sconce_shroom': (sconce_shroom, 0, None, 'glowshroom'), 'sconce_skull': (sconce_skull, 0, None, 'candle'),
    'gate_autumn': (gate_autumn, 0, None, None), 'gate_fungal': (gate_fungal, 0, None, None), 'gate_barrens': (gate_barrens, 0, None, None), 'gate_tundra': (gate_tundra, 0, None, None),
    'tomb_autumn': (lambda: tomb(STONE, 'wheat'), 1, [2, 1], None), 'tomb_knight': (lambda: tomb(GRAY, 'sword'), 1, [2, 1], None), 'tomb_barrens': (lambda: tomb(SAND, 'skull'), 1, [2, 1], None),
    'grain_sacks': (sacks, 1, [2, 1], None), 'millstone': (millstone_lean, 1, [2, 1], None), 'stalag_earth': (lambda: stalag(ramp('dirt'), 1), 1, [1, 1], None), 'stalag_stone': (lambda: stalag(ramp('slate'), 2), 1, [1, 1], None), 'stalag_dark': (lambda: stalag(ramp('basalt'), 3), 1, [1, 1], None),
    'stalag_sand': (lambda: stalag(SAND, 4), 1, [1, 1], None), 'stalag_red': (lambda: stalag(ramp('barrens'), 5), 1, [1, 1], None), 'stalag_glim': (lambda: stalag(ramp('ground_crystal'), 6), 1, [1, 1], None), 'stalag_ice': (lambda: stalag([ramp('slate')[1]] + ICE, 7), 1, [1, 1], None),
    'ice_pillar': (ice_pillar, 1, [1, 1], None), 'frozen_troll': (frozen_troll, 1, [2, 1], None), 'bone_altar': (bone_altar, 1, [3, 1], 'candle'), 'pew': (pews, 1, [2, 1], None), 'hanging_roots': (hanging_roots, 0, None, None)}

def install():
    pj = ROOT + '/data/props.json'; P = json.load(open(pj)); im = Image.open(ROOT + '/assets/world/props.png').convert('RGBA'); W = im.width; new = []
    for k, (f, solid, foot, light) in PROPS.items():
        p = f(); m = P.get(k)
        if m and (m['w'], m['h']) == (p.w, p.h): im.paste(Image.fromarray(p.a), (m['x'], m['y'])); m.update(solid=solid, foot=foot, glow=light is not None); (m.update(light=light) if light else None)
        else: new.append((k, p, solid, foot, light))
    x = y = rh = 0; at = {}
    for k, p, *_ in new:
        if x + p.w > W: x = 0; y += rh + 1; rh = 0
        at[k] = (x, im.height + y); x += p.w + 1; rh = max(rh, p.h)
    if new:
        big = Image.new('RGBA', (W, im.height + y + rh + 1)); big.paste(im, (0, 0)); im = big
        for k, p, solid, foot, light in new:
            im.paste(Image.fromarray(p.a), at[k]); P[k] = {'x': at[k][0], 'y': at[k][1], 'w': p.w, 'h': p.h, 'solid': solid, 'harvest': None, 'hp': 0, 'sway': False, 'glow': light is not None, 'foot': foot}
            if light: P[k]['light'] = light
    im.save(ROOT + '/assets/world/props.png'); json.dump(P, open(pj, 'w')); print(len(new), 'new props')

# ---- what moves
def wheel(k, side=True):
    """A millstone rolling: seen side on it is a disc turning; coming or going it is its rim, the grooves running over it."""
    if side:
        p = Pic(34, 34); p.ball(17, 17, 15.5, 15.5, STONE, 1, 5); p.ball(17, 17, 4, 4, SOIL, 0, 1)
        for i in range(10): a = i * math.tau / 10 + k * math.tau / 40; p.line(17 + 5 * math.cos(a), 17 + 5 * math.sin(a), 17 + 13 * math.cos(a + .35), 17 + 13 * math.sin(a + .35), STONE[2])
        for i in range(40): a = i * math.tau / 40; p.px(17 + 14.6 * math.cos(a), 17 + 14.6 * math.sin(a), IRON[4 if math.sin(a) < 0 else 2])
        return p.outline(INK)
    p = Pic(24, 34)
    for y in range(34):
        u = (y - 16.5) / 16.5
        if abs(u) > 1: continue
        hw = 9 if abs(u) < .94 else 7
        for x in range(-hw, hw + 1): s = 4 if u < -.4 else (3 if u < .3 else (2 if u < .75 else 1)); s += 1 if x < -hw + 2 else (-1 if x > hw - 3 else 0); g = (math.asin(max(-1, min(1, u))) * 6 + k * .75) % 1.5 < .32; p.px(12 + x, y, STONE[max(0, min(5, s - (2 if g else 0)))])
        p.px(12 - hw, y, IRON[4]); p.px(12 + hw, y, IRON[2])
    return p.outline(INK)
def puffball(k):
    """0-1 ripe, breathing; 2-3 swelling; 4 burst; 5 a new one coming."""
    p = Pic(28, 28); w = ramp('petal_white'); M = ramp('moss_fungal')
    if k == 4: p.ball(14, 23, 8, 4, M, 1, 5); p.ball(14, 21, 5, 2.4, SOIL, 0, 1); [p.px(x, y, w[3]) for x, y in ((7, 20), (20, 19), (10, 17), (18, 16))]
    elif k == 5: p.ball(14, 23, 5, 4, w, 1, 4)
    else:
        r = [8, 8.5, 10, 11.5][k]; p.ball(14, 26 - r * .9, r, r * .9, w if k < 2 else ramp('petal_yellow'), 1, 4)
        for i in range(9): a = i * 2.4; rr = r * .75 * math.sqrt((i + 1) / 9.0); x, y = 14 + rr * math.cos(a), 26 - r * .9 + rr * .85 * math.sin(a); p.rect(x, y, 2, 1, VIO[2 if k < 2 else 3])
        p.rect(12, 26 - int(r * 1.8), 4, 1, VIO[1])
    return p.outline(INK)
def glowcap(on, k=0):
    p = Pic(30, 40); c = TEAL if on else ramp('slate'); s = ramp('petal_white') if on else ramp('stone'); hi = 4
    p.rect(12, 18, 7, 20, s[2]); p.rect(12, 18, 2, 20, s[4]); p.rect(17, 18, 2, 20, s[1]); p.ball(15, 39, 9, 3, ramp('moss_fungal'), 1, 5)
    p.ball(15, 17, 13, 12, c, 1, hi, lambda x, y: y < 18); [p.rect(x, 18, 1, 2, c[hi if on else 1]) for x in range(4, 27, 3)]
    for x, y, w in ((8, 10, 4), (17, 7, 5), (21, 13, 3), (12, 14, 3)): p.rect(x, y, w, 2, (ramp('foam')[2] if on else c[4])); 
    if on and k: p.rect(9, 9, 2, 1, ramp('foam')[2]); p.rect(20, 15, 2, 1, ramp('foam')[2])
    return p.outline(INK)
def gravelight(on, k=0):
    p = Pic(22, 40); g = GRAY; p.rect(5, 34, 12, 6, g[3]); p.rect(5, 34, 12, 1, g[5]); p.rect(8, 22, 6, 12, g[2]); p.rect(8, 22, 2, 12, g[4]); p.rect(4, 19, 14, 4, g[4]); p.rect(4, 22, 14, 1, g[1]); p.ball(11, 14, 6, 5.6, BONE, 1, 4); p.rect(7, 14, 3, 3, INK); p.rect(12, 14, 3, 3, INK); p.rect(9, 19, 5, 1, BONE[2]); p.outline(INK)
    if on:
        f = ramp('magic_green'); p.rect(8, 15, 1, 1, f[4]); p.rect(13, 15, 1, 1, f[4]); h = [9, 11, 8][k]
        for y in range(h):
            w = [3, 3.4, 3.2, 2.6, 2.4, 2, 1.6, 1.2, .8, .6, .5][y]; x0 = 11 + math.sin(y * .8 + k * 2) * .9
            for x in range(int(x0 - w), int(x0 + w) + 1): p.px(x, 9 - y, f[4 if abs(x - x0) < w * .45 and y < h - 3 else (3 if y < h - 2 else 2)])
    else: p.px(11, 8, g[4]); p.px(12, 6, g[3])
    return p
def icicle(k):
    p = Pic(18, 34)
    if k == 0: p.poly([(3, 0), (15, 0), (12, 12), (10, 26), (9, 33), (8, 26), (6, 12)], ICE[2]); p.poly([(3, 0), (8, 0), (8, 12), (9, 28), (6, 12)], ICE[4]); p.poly([(12, 0), (15, 0), (12, 12), (10, 26)], ICE[0]); return p.outline(ramp('slate')[1])
    r = random.Random(4)                                      # in pieces
    for _ in range(9): x, y, s = r.randrange(1, 15), r.randrange(23, 32), r.choice([2, 3, 4]); p.poly([(x, y + s), (x + s / 2, y), (x + s, y + s)], ICE[r.choice([2, 3, 4])])
    return p.outline(ramp('slate')[1])
def moving():
    out = {}; L = {'stone_side': [wheel(k) for k in range(4)], 'stone_front': [wheel(k, False) for k in range(4)], 'puff': [puffball(k) for k in range(6)], 'glowcap': [glowcap(0), glowcap(1), glowcap(1, 1)], 'gravelight': [gravelight(0), gravelight(1, 0), gravelight(1, 1), gravelight(1, 2)], 'icicle': [icicle(0), icicle(1)]}
    W = 256; x = y = rh = 0; im = Image.new('RGBA', (W, 512))
    for k, fs in L.items():
        at = []
        for p in fs:
            if x + p.w > W: x = 0; y += rh + 1; rh = 0
            im.paste(Image.fromarray(p.a), (x, y)); at.append([x, y]); x += p.w + 1; rh = max(rh, p.h)
        out[k] = {'w': fs[0].w, 'h': fs[0].h, 'at': at}
    im.crop((0, 0, W, y + rh + 1)).save(ROOT + '/assets/world/under.png'); json.dump(out, open(ROOT + '/data/under.json', 'w'))

if __name__ == '__main__':
    install(); moving()
    ps = [f[0]() for f in PROPS.values()]; sheet = Image.new('RGBA', (980, 480), (60, 52, 58, 255)); x = y = rh = 0
    for p in ps:
        i = Image.fromarray(p.a).resize((p.w * 3, p.h * 3), 0)
        if x + i.width > 980: x = 0; y += rh + 6; rh = 0
        sheet.paste(i, (x, y), i); x += i.width + 6; rh = max(rh, i.height)
    m = Image.open(ROOT + '/assets/world/under.png'); m = m.resize((m.width * 3, m.height * 3), 0); f = Image.new('RGBA', (980, 480 + m.height), (60, 52, 58, 255)); f.paste(sheet, (0, 0)); f.paste(m, (0, 480), m); f.save('/tmp/dg/props.png')
