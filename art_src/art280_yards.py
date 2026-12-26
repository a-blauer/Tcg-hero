#!/usr/bin/env python3
"""1.18.0: the thirty-six blimp landings, each a yard of its own (src/landing.gd sets them down). Until now they were one round dirt yard with one dock in
twelve colors. Here every yard is drawn whole: its ground painted pixel by pixel (art280_ground.py), what the blimp ties up to and how you get up to it
(a small solid model, art280_kit.py), shelter for whoever waits, what is sent from there, a sign, a light for the night. A zone's three share what the
zone builds with (its props, yd_<zone>_...) and differ in plan.

The yards themselves are in art280_yards_green.py (meadow, forest, autumn), _tide.py (coast, swamp, fungal), _far.py (steppe, desert, barrens) and
_north.py (volcanic, crystal, tundra). Everything is measured in pixels from the corner of the tile you board on ("yard pixels": x right, y toward you):
the dock's own ground is x -16 to 48, y -32 to 0, and you stand at (8, 11) to board.

  python3 art280_yards.py                      installs: the props into rows 9170 to 9770 of assets/world/props.png (and data/props.json, names yd_...),
                                               the docks and the largest props into assets/world/yards.png, the ground into assets/world/yards_ground.png, the plans into data/yards.json
  python3 art280_yards.py look [zones|zone_0]  lays a yard over the bare land (photographs in /tmp/yards/bare, if there are any) into /tmp/yards/art/yard_*.png
  python3 art280_yards.py props [zones]        the props alone
"""
import json, os, sys, math
import numpy as np
from PIL import Image
from art280_kit import *
from art280_ground import Plot, R, GRASS, TAB, ID, shift, grow, shrink, skin
ZONES = ['meadow', 'forest', 'autumn', 'coast', 'swamp', 'fungal', 'steppe', 'desert', 'barrens', 'volcanic', 'crystal', 'tundra']
BAND = (9170, 9770); SHEET = 512
# where each lies in the world (its tile you board on): only so the grass of a painted yard runs on in the grass round it
SITE = {'meadow': [(847, 10723), (351, 10478), (910, 10622)], 'forest': [(704, 10189), (369, 10172), (911, 10067)], 'autumn': [(635, 9749), (370, 9620), (895, 9782)], 'coast': [(714, 9157), (369, 9288), (848, 9185)],
        'swamp': [(623, 8830), (377, 8699), (926, 8914)], 'fungal': [(719, 8434), (365, 8423), (910, 8318)], 'steppe': [(581, 7871), (370, 7862), (894, 8018)], 'desert': [(719, 7564), (363, 7589), (900, 7427)],
        'barrens': [(571, 7110), (382, 6992), (896, 7163)], 'volcanic': [(719, 6566), (374, 6728), (913, 6566)], 'crystal': [(576, 6285), (376, 6086), (905, 6266)], 'tundra': [(739, 5850), (379, 5843), (924, 5711)]}
SHIP_W, SHIP_H = 128, 78


class M(V):
    """A model measured in its own pixels: x0 to x1 across, y0 to y1 toward the viewer (whole tiles), h high."""
    def __init__(s, x0, y0, x1, y1, h):
        x0, y0, x1, y1 = (int(math.floor(x0 / 16.) * 16), int(math.floor(y0 / 16.) * 16), int(math.ceil(x1 / 16.) * 16), int(math.ceil(y1 / 16.) * 16)); super().__init__((x1 - x0) // 16, (y1 - y0) // 16, h); s.ax, s.ay = -x0, -y0; s.decals = []
    def _sub(s, x0, y0, z0, x1, y1, z1):
        g = super()._sub(x0 + s.ax, y0 + s.ay, z0, x1 + s.ax, y1 + s.ay, z1)
        if g is None: return None
        sl, (X, Y, Z) = g; return sl, (X - s.ax, Y - s.ay, Z)
    def _clip(s, x0, y0, z0, x1, y1, z1): return super()._clip(x0 + s.ax, y0 + s.ay, z0, x1 + s.ax, y1 + s.ay, z1)
    def cloth(s, f, x0, y0, x1, y1, cols, thick=1.0, step=1.0, stripe=6, axis='x', glow=False):
        super().cloth(lambda x, y: f(x - s.ax, y - s.ay), x0 + s.ax, y0 + s.ay, x1 + s.ax, y1 + s.ay, cols, thick, step, stripe, axis, glow)
    def cutaway(s, x0, y0, z0, x1, y1, z1):
        a, b, c, d, e, f = s._clip(x0, y0, z0, x1, y1, z1); s.m[a:d, b:e, c:f] = -1
    def decal(s, x, y, z, rows, cols, turned=False):
        """Pixels drawn straight onto the finished picture: their lower middle where (x, y, z) is seen. cols: a color for each letter."""
        s.decals.append((x, y, z, rows, cols, turned))
    def thread(s, pts, col):
        """A line one pixel wide through these points, drawn on the finished picture: a string, a wire."""
        s.decals.append((pts, None, None, None, col, False))
    def finish(s, a, oy=None):
        """draw()'s picture with the decals on it. oy: how near the viewer what each pixel shows is: a thread is hidden by what stands in front of it."""
        for x, y, z, rows, cols, turned in s.decals:
            if rows is None:
                r, k = spec(cols); q = [(p[0] + s.ax + 1, p[1] - p[2] + s.ay + s.H + 1, p[1] + s.ay) for p in x]
                for (x0, y0, d0), (x1, y1, d1) in zip(q, q[1:]):
                    n = max(1, int(max(abs(x1 - x0), abs(y1 - y0))))
                    for i in range(n + 1):
                        py, px = int(round(y0 + (y1 - y0) * i / n)), int(round(x0 + (x1 - x0) * i / n))
                        if 0 <= py < a.shape[0] and 0 <= px < a.shape[1] and (oy is None or oy[py, px] <= max(d0, d1) + 2.5): a[py, px] = tuple(RAMPS[r][k]) + (255,)
                continue
            w = max(len(q) for q in rows); c0 = math.floor(x - w / 2. + .5) + s.ax + 1; r0 = int(round(y - z)) + s.ay + s.H + 1 - len(rows) + 1
            for j, q in enumerate(rows):
                for i, c in enumerate(q):
                    if c not in cols: continue
                    r, k = spec(cols[c]); py, px = r0 + j, c0 + (w - 1 - i if turned else i)
                    if 0 <= py < a.shape[0] and 0 <= px < a.shape[1]: a[py, px] = tuple(RAMPS[r][k]) + (255,)
                    else: s.lost = getattr(s, 'lost', 0) + 1
        return a
    def picture(s, cast=(.30, .20), **kw):
        """(picture, where its corner lies in the model's own pixels, the info of draw())"""
        info = {}; a, _, oy = draw(s, cast=cast, info=info, **kw); a = s.finish(a, oy); ys, xs = np.nonzero(a[..., 3]);
        if not len(ys): return Image.new('RGBA', (1, 1)), (0, 0), info
        x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1; info['crop'] = (int(x0), int(y0)); return Image.fromarray(a[y0:y1, x0:x1], 'RGBA'), (int(x0) - s.ax - 1, int(y0) - s.ay - s.H - 1), info
    # ------------------------------------------------------------ a few more parts every yard uses
    def post(s, x, y, z0, z1, col=('wood', 3), r=1.5, cap=None):
        s.cyl(x, y, r, z0, z1, col)
        if cap: s.cyl(x, y, r + .7, z1 - 1, z1 + 1, cap)
    def deck(s, x0, y0, x1, y1, z, col=('wood', 4), h=2, board=5, axis='x', edge=None):
        """A floor of boards h thick, its top at z."""
        s.box(x0, y0, z - h, x1, y1, z, edge or dk(col)); s.box(x0, y0, z - 1, x1, y1, z, col, seam=(axis, board))
    def steps(s, x0, x1, y0, n, rise, tread, col=('wood', 4), z=0, back=None, solid=True):
        """Steps that come down toward the viewer from (y0, n * rise): the highest is the farthest off."""
        for i in range(n):
            t = z + (n - i) * rise; a = y0 + i * tread; s.box(x0, a, z if solid else t - 2, x1, a + tread, t, dk(col, 2) if solid else col); s.box(x0, a, t - 1, x1, a + tread, t, col)
    def stair_x(s, x0, y0, y1, n, rise, tread, col, way=1, z=0, solid=True):
        """Steps going up to the right (way 1) or to the left (-1) from x0."""
        for i in range(n):
            a = x0 + way * i * tread; b = a + way * tread; t = z + (i + 1) * rise; s.box(min(a, b), y0, z if solid else t - 2, max(a, b), y1, t, dk(col) if solid else col); s.box(min(a, b), y0, t - 1, max(a, b), y1, t, col)
    def rail(s, a, b, h=7, col=('wood', 3), every=8, r=.9, mid=True):
        n = max(1, int(round(math.dist(a[:2], b[:2]) / every)))
        for i in range(n + 1): t = i / n; x, y, z = (a[j] + (b[j] - a[j]) * t for j in range(3)); s.box(x - 1, y - 1, z, x + 1, y + 1, z + h + 1, col)
        s.rod((a[0], a[1], a[2] + h), (b[0], b[1], b[2] + h), r, lt(col), shaded=False)
        if mid: s.rod((a[0], a[1], a[2] + h * .5), (b[0], b[1], b[2] + h * .5), .72, col, shaded=False)
    def ladder(s, x, y, z0, z1, col=('wood', 3), w=8, lean=0.0):
        for k in (-w / 2., w / 2.): s.rod((x + k, y, z0), (x + k, y - lean, z1), .8, col, shaded=False)
        for z in range(int(z0) + 3, int(z1), 4): q = y - lean * (z - z0) / max(1, z1 - z0); s.rod((x - w / 2., q, z), (x + w / 2., q, z), .72, lt(col), shaded=False)
    def ball(s, x, y, z, r, col, **kw): s.ell(x, y, z, r, r * .74, r * .74, col, **kw)               # a round thing that looks round: seen from above and in front at once, a true ball would look tall
    def drum(s, x, y, r, z0, z1, col, flatly=.62, **kw): s.cyl(x, y, r, z0, z1, col, ry=max(1.0, r * flatly), **kw)
    TUFT = [["..4....4..", ".4.3.4.3.4", ".3433433.3", "3.3233233.", ".2122122.."], [".4...4...", "..3.4.4.4", "4.343.33.", ".3323332.", "..12212.."], ["...4.....", ".4.3..4..", "..343.3.4", "4.33433..", ".322332..", "..1212..."]]
    def tuft(s, x, y, r=4, col=('leaf', 3), n=7, z=0, seed=1, flowers=()):
        """A tuft of grass at the foot of something, flowers in it if any are named."""
        s.decal(x, y, z, s.TUFT[seed % 3] if r >= 4 else s.TUFT[seed % 3][1:], {'4': lt(col), '3': col, '2': dk(col), '1': dk(col, 2)}, seed % 2 == 0)
        for i, c in enumerate(flowers): u = (i - (len(flowers) - 1) / 2.) * 3.4; s.decal(x + u, y, z + 3 + (i + seed) % 2 * 2, [".f.", "fyf", ".f."] if (i + seed) % 3 else ["f.f", ".y.", "f.f"], {'f': c, 'y': ('petal_yellow', 3) if c[0] != 'petal_yellow' else ('gold', 2)})
    def bark(s, x, y, r, z0, z1, col=('bark', 3), ry=None, taper=0.0, seed=1, ribs=11, moss=None):
        """A tree's trunk: a round core and the ridges of its bark."""
        ry = ry or r * .8; s.cyl(x, y, r, z0, z1, col, ry=ry, taper=taper); h = z1 - z0
        for i in range(ribs):
            a = (i + .5) / ribs * math.pi; q = rnd(seed, i, 3); k = 1 - taper; j = .16 * math.sin(seed + i * 1.7)
            for m in range(3):
                b, c = z0 + h * (m + q * .5) / 3.4, z0 + h * (m + .8 + q * .4) / 3.4; f = lambda z: 1 - taper * (z - z0) / h
                s.rod((x + math.cos(a + j * m) * r * f(b), y + math.sin(a + j * m) * ry * f(b), b), (x + math.cos(a + j * (m + 1)) * r * f(c), y + math.sin(a + j * (m + 1)) * ry * f(c), c), max(.8, r * .06), (dk(col), lt(col), dk(col, 2) if i % 4 == 0 else dk(col))[(i + m) % 3], shaded=False)
        if moss:
            for i in range(5): a = .55 * math.pi + rnd(seed, i, 8) * .42 * math.pi; z = z0 + rnd(seed, i, 9) * h * .5; s.ell(x + math.cos(a) * r, y + math.sin(a) * ry, z, 3.4, 1.6, 4 + 3 * rnd(seed, i, 6), moss if i % 2 else dk(moss))
    def crown(s, x, y, z, rx, ry, rz, col=('leaf_dark', 3), n=26, size=(8, 13), seed=1, light=None):
        """A tree's crown: lobes of leaves over one another, the upper left ones in the light."""
        r = np.random.RandomState(seed); L = []
        for i in range(n):
            a = r.rand() * TAU; e = math.sqrt(r.rand()); w = r.uniform(-.75, 1); L.append((x + math.cos(a) * rx * e * math.sqrt(1 - .5 * abs(w)), y + abs(math.sin(a)) * ry * e, z + w * rz * math.sqrt(1 - e * e * .6), r.uniform(*size)))
        s.ell(x, y, z, rx * .8, ry * .7, rz * .8, dk(col, 2))
        for a, b, c, q in sorted(L, key=lambda t: t[1] + t[2] * .5):
            t = (c - z) / rz - (a - x) / rx * .45; k = lt(col) if t > .55 else (col if t > -.25 else dk(col)); s.ell(a, b, c, q, q * .72, q * .74, k); s.ell(a - q * .28, b + q * .2, c + q * .3, q * .5, q * .42, q * .42, light if light and t > .4 else lt(k))
            for j in range(5): e = r.uniform(.15, .85) * math.pi; s.box(a + math.cos(e) * q * .7, b + q * .62, c + math.sin(e) * q * .45 - q * .2, a + math.cos(e) * q * .7 + 2, b + q * .72 + 1, c + math.sin(e) * q * .45 - q * .2 + 1, lt(k) if t > -.1 else k)
    def slice_(s, x, y, z, r, front=True, wood=('wood_light', 4), bark=('bark', 2)):
        """The sawn end of a log, facing the viewer: bark, then the rings of its years."""
        s.ycyl(y - 2, y, x, z, r, bark); s.ycyl(y - 1, y + 1, x, z, r - 1.4, wood)
        g = s._sub(x - r, y, z - r, x + r, y + 1.5, z + r)
        if g is None: return
        sl, (X, Y, Z) = g; d = np.hypot(X - x, (Z - z)); m = (Y >= y) & (Y < y + 1) & (d < r - 1.6) & ((d + .4 * np.sin(np.arctan2(Z - z, X - x) * 3)) % 3.0 < 1.0); s._put(sl, m, dk(wood), flat=True)
    def flag(s, x, y, z, w, h, cols, wave=1.2, tail=True, way=1):
        """A flag on its pole's right (way 1), drawn from its upper corner at height z."""
        for i in range(int(w)):
            d = math.sin(i * .55) * wave * (.3 + i / w); k = int(h - (0 if not tail else max(0, i - w * .62) * .9)); px = x + way * i if way > 0 else x - i - 1
            for j in range(k):
                c = cols[int(j * len(cols) / h)] if isinstance(cols, list) else cols; zz = z - j - (i * .12); s.box(px, y + d, zz - 1, px + 1, y + d + 1, zz, c if (i // 4) % 2 == 0 else dk(c))


ICON = {'big': ["......1222221........", "aa..123344433221.....", "aaa12344444443332....", ".aa2sssssssssssss32..", ".aa3sssssssssssssss2.", ".aa22333333333333322.", "aaa.122222222222221..", "aa....11111111111....", "........b...b........", "......ccccccccc......", "......bcbcbcbcb......", ".......bbbbbbb......."],
        'small': ["....12221.....", "a.1234433321..", "aa2sssssssss2.", "aa1222333221..", "a...1122211...", ".....b..b.....", "....cccccc....", ".....bbbb....."]}
def icon(v, x, y, z, kind='big', ship=('petal_red', 3), fin=None, deck=('wood_dark', 2), turned=False, glow=False, stripe=('petal_white', 3)):
    """A little blimp drawn on something that faces the viewer: its middle at x, on the face at y, its lower edge at z."""
    fin = fin or dk(ship); v.decal(x, y, z, ICON[kind], {'a': fin, 'b': deck, 'c': lt(deck), 's': stripe, '1': dk(ship, 2), '2': dk(ship), '3': ship, '4': lt(ship)}, turned)
def blimp_sign(v, x, y, z, w=24, h=13, board=('wood_light', 3), frame=('wood', 2), ship=('petal_red', 3), deck=('wood_dark', 2), kind=None, glow=False, thick=2, fin=None, turned=False, stripe=('petal_white', 3)):
    """A board with a blimp on it, facing the viewer: its middle at x, its front at y, its lower edge at z."""
    a = x - w / 2.; v.box(a, y - thick, z, a + w, y, z + h, board)
    if frame: v.box(a - 1, y - thick, z - 1, a + w + 1, y, z, frame); v.box(a - 1, y - thick, z + h, a + w + 1, y, z + h + 1, lt(frame)); v.box(a - 1, y - thick, z, a, y, z + h, frame); v.box(a + w, y - thick, z, a + w + 1, y, z + h, frame)
    kind = kind or ('big' if w >= 22 and h >= 13 else 'small'); icon(v, x, y - .4, z + (h - len(ICON[kind])) / 2., kind, ship, fin, deck, turned, glow, stripe)


def planking(g, m, seed=1, axis='x', ramp='bark_pale', k=2.5, w=6, long=50):
    """Boards laid on the ground: a side in shade, a shadow under it."""
    g.add(shift(m, 1, 2) & ~m, -1.0); g.planks(m, ramp, k, w, long, axis, seed, (-.5, 0, 0, .5), gap=('wood_dark', 1)); f = shift(m, 0, 1) & ~m | shift(m, 0, 2) & ~m; g.put(f, ramp, 1)


# ==================================================================== the props
PROPS = {}                                       # name -> (maker, footprint, what else its entry says)
_PIC = {}
def prop(name, foot=(1, 1), room=(1, 1, 1, 0), h=48, solid=1, light=None, cast=None, **kw):
    """A thing that stands about in a yard: drawn by a function on a model whose (0, 0) is the middle of its footprint's lower edge. room: tiles of air left, right, behind, before.
    light: what kind of light it gives (Lighting.KINDS), from the middle of what glows on it, or from lit=(x, y, z) on the model; far: how far that falls (1)."""
    def reg(f): PROPS['yd_' + name] = (f, foot, room, h, dict(solid=solid, light=light, **kw), cast); return f
    return reg
def prop_pic(id):
    """[pictures], where the picture's corner lies from (0, 0), and its entry for data/props.json"""
    if id not in _PIC:
        f, foot, room, h, kw, cast = PROPS[id]; fx, fy = foot; l, r, b, fr = room; n = int(kw.get('anim', 1)); pics = []; at = None; info = {}
        for k in range(n):
            v = M(-math.ceil(fx / 2.) * 16 - l * 16, -fy * 16 - b * 16, math.ceil(fx / 2.) * 16 + r * 16, fr * 16, h); f(v, k) if n > 1 else f(v); i2 = {}; a, _, oy = draw(v, cast=cast, info=i2); a = v.finish(a, oy); print('cut off:', id, v.lost) if getattr(v, 'lost', 0) else None; pics.append(a); info = i2 if k == 0 else info; org = (v.ax, v.ay, v.H)
        al = np.max([p[..., 3] for p in pics], 0); ys, xs = np.nonzero(al); x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1; ims = [Image.fromarray(p[y0:y1, x0:x1], 'RGBA') for p in pics]; at = (int(x0) - org[0] - 1, int(y0) - org[1] - org[2] - 1)
        e = {'solid': kw.get('solid', 1), 'harvest': None, 'hp': 0, 'sway': bool(kw.get('sway', False)), 'glow': kw.get('light') is not None, 'foot': [fx, fy] if (fx, fy) != (1, 1) else None, 'band': 283}
        e['ox'] = at[0] + (8 if fx % 2 == 0 else 0); e['oy'] = at[1] + 3
        if kw.get('light'):
            q = kw.get('at') or ((kw['lit'][0] - at[0], kw['lit'][1] - kw['lit'][2] - at[1]) if 'lit' in kw else None) or ((info['glow'][0] - x0, info['glow'][1] - y0) if 'glow' in info else (ims[0].width / 2., 4)); e['light'] = kw['light']; e['lx'], e['ly'] = int(round(q[0])), int(round(q[1]))
        for q in ('flat', 'anim', 'fps', 'looks', 'noshade', 'far'):
            if q in kw: e[q] = kw[q]
        _PIC[id] = (ims, at, e)
    return _PIC[id]


# ==================================================================== a yard
class Yard:
    def __init__(s, zone, si):
        s.zone, s.si = zone, si; s.site = SITE[zone][si]; s.g = Plot(zone, s.site); s.props = []; s.dock = s.back = None; s.ship = None; s.ropes = []; s.lamps = []; s.air = []; s.folk = []; s.walls = set(); s.more = set(); s.free = set(); s.dry = None; s.open = True                      # open: a road that runs through its open ground shows
    def model(s, x0=-80, y0=-64, x1=112, y1=16, h=140): return M(x0, y0, x1, y1, h)
    def set_dock(s, v, cast=(.30, .20), **kw): s.dock = v.picture(cast, **kw)[:2]
    def set_back(s, v, cast=(.30, .20), **kw): s.back = v.picture(cast, **kw)[:2]                       # what stands behind the blimp
    def moor(s, x, y, way='r', shade=None): s.ship = (x, y, way, shade)                              # the middle of the blimp's foot; shade: how far under it its shadow lies
    def rope(s, a, b, slack=2, stuff='rope'):
        """From a point on the blimp (from the middle of its foot; +x toward its nose) to a point of the yard as it is seen."""
        x = a[0] if s.ship[2] == 'r' else -a[0]; s.ropes.append([x, a[1], b[0], b[1], slack, stuff])
    def nose(s, b, slack=2, stuff='rope'): s.rope((57, -49), b, slack, stuff)
    def tail(s, b, slack=3, stuff='rope'): s.rope((-26, -8), b, slack, stuff)                       # from the stern of its cabin
    def lamp(s, kind, x, y, strength=1.0): s.lamps.append([kind, x, y, strength])
    def smoke(s, kind, x, y, up=1.0): s.air.append([kind, x, y, up])
    def who(s, x, y, who, say=(), as_='the traveler', face='front', sit=False, flip=False):
        frame = {'front': 17, 'back': 34, 'side': 0}[face]; f = {'at': [x, y], 'who': who, 'frame': frame, 'as': as_, 'say': list(say)}
        if sit: f['sit'] = True
        if flip: f['flip'] = True
        s.folk.append(f)
    def wall(s, *t): s.walls |= set(t)
    def put(s, id, x, y, turned=False):
        """A prop with the middle of its foot at (x, y)."""
        id = 'yd_' + id if 'yd_' + id in PROPS else id
        if id in PROPS: fx, fy = PROPS[id][1]; own = True
        else: q = OLD()[id].get('foot'); fx, fy = q if q else (1, 1); own = False
        left = int(round((x - fx * 8) / 16.)); tx = left + (fx - 1) // 2; ty = int(math.floor((y - 1) / 16.)); mid = left * 16 + fx * 8
        if own: dx, dy = x - mid, y - (ty + 1) * 16; dx += 16 if turned and fx % 2 == 0 else 0
        else: dx, dy = x - (tx * 16 + 8), y - (ty * 16 + 13)
        s.props.append([id, tx, ty, int(round(dx)), int(round(dy)), bool(turned)])
    def cover(s, *t): s.more |= set(t)                                                               # tiles nothing else may stand on, though nothing is painted there
    def data(s):
        """This yard's entry in data/yards.json but for where its pictures lie."""
        im, at = s.g.image(s.open); on = s.g.r >= 0; keep = s.g.tiles(on, .25) | s.more | {(x, y) for x in range(-3, 5) for y in range(-3, 5)}; keep -= s.free; mx = lambda p: [p[0] - 16, p[1]]
        d = {'kinds': {k: Plot.rows(t) for k, t in s.g.kinds.items() if t}, 'keep': Plot.rows(keep), 'wall': sorted([list(t) for t in s.walls], key=lambda t: (t[1], t[0])), 'props': [[p[0], p[1], p[2]] + ([p[3], p[4]] + ([True] if p[5] else []) if p[3] or p[4] or p[5] else []) for p in sorted(s.props, key=lambda p: (p[2], p[1]))],
             'ship': mx(s.ship[:2]) + [s.ship[2]] + ([s.ship[3]] if s.ship[3] is not None else []), 'ropes': [[r[0], r[1], r[2] - 16, r[3], r[4], r[5]] for r in s.ropes], 'lamps': [[l[0], l[1] - 16, l[2], l[3]] for l in s.lamps], 'air': s.air, 'folk': s.folk}
        if s.dry: d['dry'] = list(s.dry)
        return d, im, at

_OLD = None
def OLD():
    global _OLD
    if _OLD is None: _OLD = json.load(open(R + '/data/props.json'))
    return _OLD
_YARDS = {}
def yard(zone, si):
    """The yard as it was drawn."""
    if (zone, si) not in _YARDS: y = Yard(zone, si); MAKE[(zone, si)](y); _YARDS[(zone, si)] = y
    return _YARDS[(zone, si)]
MAKE = {}
def makes(zone, si):
    def reg(f): MAKE[(zone, si)] = f; return f
    return reg


# ==================================================================== looking
_SHEETS = {}
def _sheet(p):
    if p not in _SHEETS: _SHEETS[p] = Image.open(R + '/assets/' + p).convert('RGBA')
    return _SHEETS[p]
def _shade(im, at, base, W, k=(.42, .22)):
    """Roughly what the game throws on the ground for a standing picture."""
    a = np.array(im)[..., 3] > 200; h, w = a.shape; ys, xs = np.nonzero(a); up = h - 2 - ys; X = (at[0] + xs + up * k[0]).astype(int); Y = (at[1] + h - 2 - up * k[1] * -1 - 0).astype(int); m = np.zeros((base.height, base.width), bool); ok = (X >= 0) & (X < base.width) & (Y >= 0) & (Y < base.height); m[Y[ok], X[ok]] = True; A = np.array(base).astype(float); A[m, :3] = A[m, :3] * .72 + np.array([20, 14, 44]) * .06; return Image.fromarray(A.astype(np.uint8), 'RGBA')
def tint(W, ox, oy, zone):
    """How the light of the photograph colors things: the open ground in it against the ground as it is painted."""
    from art280_ground import turf_piece
    a = np.array(W)[..., :3].reshape(-1, 3).astype(float); r, k = turf_piece('sand' if zone == 'coast' else zone)[:2]; raw = TAB[r, (k * 2).astype(int)].reshape(-1, 3).astype(float); m0 = np.median(raw, 0); n = a / np.maximum(a.sum(1, keepdims=True), 1); d = np.abs(n - m0 / m0.sum()).sum(1); near = a[(d < .10) & (np.abs(a.sum(1) - m0.sum()) < 160)]
    return np.clip(np.median(near, 0) / m0, .7, 1.35) if len(near) > 4000 else np.ones(3)
def look(zone, si, scale=2, box=None, bare='/tmp/yards/bare', out='/tmp/yards/art', shades=True):
    y = yard(zone, si); d, im, at = y.data(); sx, sy = y.site[0] * 16, y.site[1] * 16; p = '%s/g_%s_%d.png' % (bare, zone, si); near = []
    if os.path.exists(p):
        B = json.load(open('/tmp/yards/bare2.json'))['yards']['%s_%d' % (zone, si)]; W = Image.open(p).convert('RGBA').resize((640, 360), 0); ox, oy = sx - (B['cam'][0] - 320), sy - (B['cam'][1] - 180); ks = {(x, r[0]) for r in d['keep'] for x in range(r[1], r[2] + 1)}
        near = [[q[2], q[0], q[1], 0, 0, False] for q in B['props'] if (q[0], q[1]) not in ks]
    else: W = Image.new('RGBA', (640, 360), TABC(GRASS['sand' if zone == 'coast' else zone], 4)); ox, oy = 312, 200
    ox, oy = int(round(ox)), int(round(oy)); tn = tint(W, ox, oy, zone) if os.path.exists(p) else np.ones(3)
    def lit(i): q = np.array(i.convert('RGBA')).astype(float); q[..., :3] = np.clip(q[..., :3] * tn, 0, 255); return Image.fromarray(q.astype(np.uint8), 'RGBA')
    im = lit(im); wt = y.g.kinds.get('water', set()) | y.g.kinds.get('lava', set())
    if wt:
        q = Image.new('L', (640, 360)); px = q.load()
        for a, b in wt:
            for i in range(16):
                for j in range(16):
                    if 0 <= ox + a * 16 + i < 640 and 0 <= oy + b * 16 + j < 360: px[ox + a * 16 + i, oy + b * 16 + j] = 255
        from PIL import ImageFilter
        q = q.filter(ImageFilter.GaussianBlur(5)).point(lambda v: 255 if v > 118 else 0); rr = 'lava' if y.g.kinds.get('lava') else {'swamp': 'water_swamp', 'coast': 'water_teal'}.get(zone, 'water'); W.paste(Image.new('RGBA', (640, 360), TABC(rr, 4)), (0, 0), q)
    W.alpha_composite(im, (ox + at[0], oy + at[1])) if ox + at[0] >= 0 and oy + at[1] >= 0 else W.paste(im, (ox + at[0], oy + at[1]), im); L = []
    def pic(id):
        if id in PROPS: ims, a, e = prop_pic(id); return ims[0], e['ox'], e['oy']
        e = OLD()[id]; return _sheet('world/props.png').crop((e['x'], e['y'], e['x'] + e['w'], e['y'] + e['h'])), -(e['w'] // 2), -e['h'] + 2
    for id, tx, ty, dx, dy, fl in y.props + near:
        if id not in PROPS and id not in OLD(): continue
        i, a, b = pic(id); i = lit(i); px, py = tx * 16 + 8 + dx, ty * 16 + 13 + dy
        if fl: i = i.transpose(Image.FLIP_LEFT_RIGHT); a = -a - i.width
        z = -999 if (PROPS[id][4].get('flat') if id in PROPS else id.startswith('rug_')) else py; L.append((z, i, (px + a, py + b), z > -900))
    for f in y.folk:
        s2 = _sheet('actors/%s.png' % f['who']); fr = f['frame']; q = s2.crop((fr % 17 * 32, fr // 17 * 40, fr % 17 * 32 + 32, fr // 17 * 40 + 40));
        if f.get('sit'): q2 = Image.new('RGBA', (32, 40)); q2.paste(q.crop((0, 0, 32, 30)), (0, 4)); q2.paste(q.crop((0, 34, 32, 40)), (0, 34)); q = q2
        if f.get('flip'): q = q.transpose(Image.FLIP_LEFT_RIGHT)
        L.append((f['at'][1], lit(q), (f['at'][0] - 16, f['at'][1] - 37), True))
    def dockpic():
        if y.back: W.alpha_composite(lit(y.back[0]), (ox + y.back[1][0], oy + y.back[1][1]))
        if y.ship:
            Bt = json.load(open(R + '/data/buildings_atlas.json')); k = 'blimp_ship_%s_%s' % (zone if 'blimp_ship_%s_r' % zone in Bt else 'home', y.ship[2]); e = Bt[k]; W.alpha_composite(lit(_sheet('buildings/buildings.png').crop((e['x'], e['y'], e['x'] + e['w'], e['y'] + e['h']))), (ox + int(y.ship[0]) - e['w'] // 2, oy + int(y.ship[1]) - e['h']))
        if y.dock: W.alpha_composite(lit(y.dock[0]), (ox + y.dock[1][0], oy + y.dock[1][1]))
        px = W.load(); st = {'rope': ('straw', 3, 1), 'chain': ('iron', 4, 1), 'vine': ('leaf_dark', 4, 1), 'hide': ('leather', 3, 1), 'reed': ('reed', 3, 1), 'wire': ('silver', 3, 1), 'gilt': ('gold', 3, 1), 'silk': ('petal_white', 3, 1)}
        for a, b, c, e, sl, stf in y.ropes:
            p0 = (y.ship[0] + a, y.ship[1] + b); p1 = (c, e); n = max(2, int(max(abs(p1[0] - p0[0]), abs(p1[1] - p0[1]) + sl))); r = st[stf]; hi, lo = TABC(r[0], r[1]), TABC(r[0], r[2])
            for i in range(n + 1):
                u = i / n; q = (int(round(ox + p0[0] + (p1[0] - p0[0]) * u)), int(round(oy + p0[1] + (p1[1] - p0[1]) * u + sl * 4 * u * (1 - u))))
                if 0 <= q[0] < W.width and 0 <= q[1] < W.height - 1: px[q[0], q[1] + 1] = lo; px[q[0], q[1]] = hi
    L.append((0, None, None, False)); L.sort(key=lambda q: q[0])
    for z, i, a, st in L:
        if i is None: dockpic(); continue
        x, yy = int(ox + a[0]), int(oy + a[1])
        if st and shades and i.height >= 15: W = _shade(i, (x, yy), W, None)
        c = Image.new('RGBA', W.size); c.paste(i, (x, yy)); W = Image.alpha_composite(W, c)
    b = box or (0, 0, 640, 360); W = W.crop(b); os.makedirs(out, exist_ok=True); f = '%s/yard_%s_%d.png' % (out, zone, si); W.convert('RGB').resize((W.width * scale, W.height * scale), 0).save(f); return W
def clash(zone, si, p='/tmp/yards/roads.json'):
    """What would stand on a road (the game leaves it out) or in the water: needs the roads as they were baked (a dump of the game's)."""
    if not os.path.exists(p): return []
    y = yard(zone, si); D = json.load(open(p))['yards']['%s_%d' % (zone, si)]; road = {tuple(t) for t in D['road']} - y.g.kinds.get('road', set()); wet = y.g.kinds.get('water', set()) | y.g.kinds.get('lava', set()); out = []; at = {}
    for id, tx, ty, dx, dy, fl in y.props:
        e = prop_pic(id)[2] if id in PROPS else OLD()[id]; fx, fy = e.get('foot') or (1, 1); c = {(tx - (fx - 1) // 2 + i, ty - j) for i in range(fx) for j in range(fy)}
        if e['solid'] and c & (road | (wet - y.g.kinds.get('road', set()))): out.append((id, 'on the road' if c & road else 'in the water', (tx, ty), 'free of it by moving', sorted(((abs(a) + abs(b), a, b) for a in range(-6, 7) for b in range(-5, 6) if not {(q + a, r + b) for q, r in c} & (road | wet)))[:3]))
        for q in c:
            if q in at and e['solid']: out.append((id, 'stands in', at[q], q))
            at[q] = id
    for t in y.walls:
        if t in road: out.append(('wall', t, 'on the road'))
    return out
def TABC(r, k): return tuple(int(q) for q in TAB[ID[r], int(k * 2)]) + (255,)


# ==================================================================== installing
def install():
    pics = {}; names = sorted(PROPS, key=lambda n: (ZONES.index(n.split('_')[1]) if n.split('_')[1] in ZONES else 99, n)); used = {p[0] for k in MAKE for p in yard(*k).props}; idle = [n for n in names if n not in used]
    if idle: print('drawn but standing nowhere:', idle)
    for n in names:
        ims, at, e = prop_pic(n); w = sum(i.width + 1 for i in ims) - 1; h = ims[0].height; S = Image.new('RGBA', (w, h)); x = 0
        for i in ims: S.paste(i, (x, 0)); x += i.width + 1
        pics[n] = S
    big = {n: i for n, i in pics.items() if int(prop_pic(n)[2].get('anim', 1)) > 1 or i.width * i.height > 5000}        # the largest, and those that move, lie with the docks ("sheet" in their entry): the band has no room for them
    at, bottom = pack({n: i for n, i in pics.items() if n not in big}, SHEET, BAND[0]); assert bottom <= BAND[1], 'the props need rows up to %d' % bottom
    P = Image.open(R + '/assets/world/props.png').convert('RGBA')
    if P.height < BAND[1]: q = Image.new('RGBA', (P.width, BAND[1])); q.paste(P, (0, 0)); P = q
    P.paste((0, 0, 0, 0), (0, BAND[0], P.width, BAND[1])); J = json.load(open(R + '/data/props.json')); J = {k: v for k, v in J.items() if not k.startswith('yd_')}
    for n in names:
        x, y = at.get(n, (0, BAND[0])); ims, a, e = prop_pic(n); J[n] = dict(e, x=x, y=y, w=ims[0].width, h=ims[0].height)
        if n not in big: P.paste(pics[n], (x, y))
    docks, grounds, out = {}, {}, {}
    for k in sorted(MAKE, key=lambda q: (ZONES.index(q[0]), q[1])):
        y = yard(*k); d, im, a = y.data(); n = '%s_%d' % k; out[n] = d; grounds[n] = im; d['pic'] = [a[0], a[1]]; docks[n] = y.dock[0]; d['dock'] = [y.dock[1][0] - 16, y.dock[1][1]]
        if y.back: docks[n + 'b'] = y.back[0]; d['back'] = [y.back[1][0] - 16, y.back[1][1]]
    docks.update(big); pd, hd = pack(docks, 1024); pg, hg = pack(grounds, 2048)
    for n in big: J[n].update(x=pd[n][0], y=pd[n][1], sheet='world/yards')
    P.save(R + '/assets/world/props.png'); json.dump(J, open(R + '/data/props.json', 'w'), indent=_indent(R + '/data/props.json'))
    D = Image.new('RGBA', (1024, hd)); GR = Image.new('RGBA', (2048, hg))
    for n, im in docks.items(): D.paste(im, pd[n])
    for n, im in grounds.items(): GR.paste(im, pg[n])
    for n, d in out.items():
        d['pic'] = [pg[n][0], pg[n][1], grounds[n].width, grounds[n].height] + d['pic']; d['dock'] = [pd[n][0], pd[n][1], docks[n].width, docks[n].height] + d['dock']
        if 'back' in d: b = docks[n + 'b']; d['back'] = [pd[n + 'b'][0], pd[n + 'b'][1], b.width, b.height] + d['back']
    D.save(R + '/assets/world/yards.png'); GR.save(R + '/assets/world/yards_ground.png'); json.dump(out, open(R + '/data/yards.json', 'w'), separators=(',', ':')); print('installed', len(out), 'yards;', len(names), 'props, rows', BAND[0], 'to', bottom, '; docks', D.size, 'ground', GR.size)
def _indent(p):
    t = open(p).read(400); return (len(t.split('\n')[1]) - len(t.split('\n')[1].lstrip())) if '\n' in t else None


def load():
    import importlib
    sys.modules.setdefault('art280_yards', sys.modules[__name__])
    for m in ('green', 'tide', 'far', 'north'):
        if os.path.exists(R + '/art_src/art280_yards_%s.py' % m): importlib.import_module('art280_yards_' + m)
if __name__ == '__main__':
    load(); a = sys.argv[1:]
    if not a: install()
    elif a[0] == 'look':
        for k in sorted(MAKE, key=lambda q: (ZONES.index(q[0]), q[1])):
            if len(a) < 2 or k[0] in a[1:] or '%s_%d' % k in a[1:]: look(*k); print('yard_%s_%d' % k, *clash(*k), sep='\n   ')
    elif a[0] == 'clash':
        for k in sorted(MAKE, key=lambda q: (ZONES.index(q[0]), q[1])):
            q = clash(*k); print('%s_%d' % k, *q, sep='\n   ') if q else None
    elif a[0] == 'props':
        z = a[1:]; it = [(n, prop_pic(n)[0][0]) for n in PROPS if not z or n.split('_')[1] in z or n[3:] in z]; os.makedirs('/tmp/yards/art', exist_ok=True); sheet(it, '/tmp/yards/art/props.png', 3, 8, bg=(120, 128, 96))
