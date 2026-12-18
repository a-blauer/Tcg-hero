# 0.92.2 new card pictures: the ruins (Hollow Armor, Vault Scarab, Candle Wisp, Hoard Mimic, Ledge Gargoyle, Archive Serpent).
import math
import numpy as np
from art93_kit import *          # noqa: F401,F403
from art93_scenes import *       # noqa: F401,F403
from art93_c_a import eye_px, INK, WHITE, PAL_STEP


def library_bg(s, f, mood):
    """Tall bookshelves to either side, a lit window between."""
    wd = ramp('wood_dark', None); cols = [C('cloth_red', 2), C('cloth_blue', 2), C('cloth_green', 2), C('leather', 2), C('cloth_purple', 2), C('petal_yellow', 2)]
    rng = np.random.RandomState(4)
    for (x0, x1) in ((-2, 30), (104, 136)):
        s.fill((s.xx >= x0) & (s.xx < x1) & (s.yy < 92), wd[1])
        for y in range(-20, 90, 14):
            s.fill((s.xx >= x0) & (s.xx < x1) & (np.abs(s.yy - y) < 0.8), wd[2])
            x = x0 + 1
            while x < x1 - 2:
                w = rng.randint(2, 4); h = rng.randint(8, 12)
                s.fill((s.xx >= x) & (s.xx < x + w) & (s.yy < y - 1) & (s.yy >= y - 1 - h), cols[rng.randint(0, len(cols))]); x += w + (rng.rand() < 0.2)
    s.fill((np.abs(s.xx - 67) < 14) & (s.yy > -10) & (s.yy < 40), C('light_cool', 2) if mood in ('night', 'dusk') else C('light_warm', 1))
    s.fill((np.abs(s.xx - 67) < 0.8) & (s.yy > -10) & (s.yy < 40), wd[1]); s.fill((np.abs(s.yy - 15) < 0.8) & (np.abs(s.xx - 67) < 14), wd[1])


def vault_bg(s, f, mood):
    """A vault: stone walls, an arch, coins heaped on the floor."""
    st = ramp('stone_warm', None)
    for y in range(-20, 80, 8):
        for x in range(-4 + (y // 8 % 2) * 6, 138, 12):
            s.fill((np.abs(s.xx - x - 6) < 5.4) & (np.abs(s.yy - y - 4) < 3.4), st[2] if (x + y) % 3 else st[1])
    s.fill((((s.xx - 67) / 24) ** 2 + ((s.yy - 40) / 34) ** 2 <= 1) & (s.yy < 80), st[0])


def coins_fg(s, f, mood, cx=64, cy=100, w=60):
    g = ramp('gold', None)
    s.fill((((s.xx - cx) / w) ** 2 + ((s.yy - cy) / 12) ** 2) <= 1, g[3])
    rng = np.random.RandomState(6)
    for i in range(60):
        x = rng.normal(cx, w * 0.45); y = rng.normal(cy - 2, 5)
        s.fill((((s.xx - x) / 1.8) ** 2 + ((s.yy - y) / 1.0) ** 2) <= 1, g[-1] if i % 3 == 0 else g[2])


# ===================================================================== Hollow Armor: the halberd raised, nothing inside the helm but two lights
def knight_draw(f, rim):
    place(rot=0, cx=64, cy=60, k=1.0, dx=0, dy=0)
    pt = Painter(rim_col=rim, seed=301, key=(-0.4, -0.8, 0.45))
    ar = R(f, 'helm', -1, default='iron') or R(f, 'skin', 0); lg = R(f, 'legs', -1, default='iron'); pa = R(f, 'pauldron', -1, default='iron')
    gl = R(f, 'glove', -1, default='iron'); bt = R(f, 'boot', -1, default='iron'); pl = R(f, 'plume', 0, default='cloth_red')
    cape = R(f, 'cape', 0, default='cloth_red') if f.get('cape') else ramp('cloth_red', None)
    pt.add(blob([(46, 40), (40, 70), (34, 94), (52, 90), (60, 60)]), cape, thick=4, bias=-0.1, fur=0.06, flow=90)       # cape behind
    for (x, dl) in [(56, -0.12), (72, 0)]:
        pt.add(limb([(x, 66), (x - 1, 80), (x - 2, 92)], [9, 7.5, 7]), lg, bias=dl, flat=0.4, seam='all')
        pt.add(blob([(x - 7, 90), (x + 4, 90), (x + 6, 96), (x - 8, 96)]), bt, bias=dl, flat=0.4)
    pt.add(blob([(50, 66), (48, 46), (54, 34), (76, 34), (82, 46), (80, 66), (64, 70)]), ar, thick=10, flat=0.3,
           marks=[(poly([(48, 50), (82, 50), (82, 52), (48, 52)]), PAL_STEP(ar), 0.0), (poly([(48, 62), (82, 62), (82, 66), (48, 66)]), PAL_STEP(ar), 0.0)])
    pt.add(ell(48, 36, 8, 6), pa, thick=4, flat=0.3, bias=-0.06); pt.add(ell(82, 36, 8, 6), pa, thick=4, flat=0.3)
    pt.add(limb([(46, 40), (40, 52), (46, 60)], [7, 6, 6]), ar, seam='all', bias=-0.06, flat=0.3)
    pt.add(limb([(84, 40), (92, 30), (96, 18)], [7, 6, 6]), ar, seam='all', flat=0.3)                                 # arm raising the halberd
    pt.add(ell(96, 16, 4.4, 4.4), gl, thick=2.4)
    pt.add(blob([(56, 32), (56, 18), (60, 12), (70, 12), (74, 18), (74, 32), (65, 34)]), ar, thick=6, flat=0.3)        # helm
    img = pt.render(); px = Px(img)
    q = Painter(seed=302)
    q.add(limb([(96, 2), (96, 96)], [2.6, 2.6]), ramp('wood', None), thick=1.2, seam=False)
    q.add(blob([(96, 4), (106, 6), (110, 14), (104, 20), (96, 16)]), ramp('steel', None), thick=2, seam=False, flat=0.5)   # halberd blade
    q.add(poly([(95, -4), (97, -4), (96, -14)]), ramp('steel', None), thick=1, seam=False)
    paste_over(px, q.render())
    px.stamp(58, 20, ['kkkkkkkkkkkkk', 'kgk.......kgk', 'kkkkkkkkkkkkk'], {'k': INK, 'g': C('magic_blue', 4)})             # the empty visor
    q2 = Painter(seed=303); q2.add(limb([(66, 12), (62, 2), (54, -2), (48, 4)], [4, 5, 4, 2]), pl, thick=2, fur=0.3, seam=False); paste_over(px, q2.render())
    place()
    return px.img()


def rust_knight(fi, f):
    def bg(s, f_, m):
        vault_bg(s, f_, m)
    return card(f, 'ruin', knight_draw, (65, 21), glow=(64, 50, 46), horizon_y=80, shadow=(62, 97, 24, 3), bg=bg, avoid=lambda x, y: 52 < x < 80 and 12 < y < 30)


# ===================================================================== Vault Scarab: guarding its hoard, wing cases cracked open
def scarab_draw(f, rim):
    place(rot=0, cx=64, cy=62, k=1.0, dx=0, dy=0)
    pt = Painter(rim_col=rim, seed=305, key=(-0.4, -0.8, 0.45), back=(0.6, -0.75, -0.3))
    body = R(f, 'body', main=True, shift=0); lg = R(f, 'leg', 0, default='ink'); hr = R(f, 'horn', -1, default='gold'); tr = ramp(f.get('trim', 'gold'), None)
    pat = R(f, 'pat', 0, default='gold'); wg = R(f, 'wing', 0, default='petal_yellow')
    for side in (-1, 1):
        pt.add(blob([(64 + side * 8, 52), (64 + side * 30, 36), (64 + side * 50, 40), (64 + side * 44, 52), (64 + side * 20, 62)]), wg, thick=2, bias=-0.06, flat=0.6)   # wings half out
        for i in range(3):
            x0 = 64 + side * (10 + i * 6); pt.add(limb([(x0, 70), (64 + side * (24 + i * 8), 76 + i * 3), (64 + side * (30 + i * 9), 90 + i * 2)], [4, 3, 2]), lg, thick=1.4, seam='all')
    pt.add(blob([(40, 64), (44, 50), (56, 44), (72, 44), (84, 50), (88, 64), (80, 80), (64, 84), (48, 80)]), body, thick=14,
           marks=[(poly([(63, 44), (65, 44), (65, 84), (63, 84)]), [tr[2]] * 5, 0.0), (ell(54, 62, 5, 7), pat, 0.0), (ell(74, 62, 5, 7), pat, 0.0)])
    pt.add(blob([(50, 46), (56, 36), (72, 36), (78, 46), (64, 50)]), body, thick=6, marks=[(poly([(50, 44), (78, 44), (78, 46), (50, 46)]), [tr[2]] * 5, 0.0)])
    pt.add(blob([(56, 36), (58, 28), (70, 28), (72, 36), (64, 38)]), body, thick=4)
    img = pt.render(); px = Px(img)
    horns(px, hr, (64, 28), (64, 14), w=3.6)
    ey = C(*f['eye']) if f.get('eye') else C('petal_yellow', 4)
    px.stamp(58, 30, ['e'], {'e': ey}); px.stamp(69, 30, ['e'], {'e': ey})
    for (x, y) in [(52, 56), (72, 56), (58, 74)]: px.dot(x, y, WHITE)
    place()
    return px.img()


def tomb_scarab(fi, f):
    return card(f, 'ruin', scarab_draw, (64, 30), glow=(64, 56, 46), horizon_y=80, bg=vault_bg, fg=lambda s, f_, m: None, avoid=lambda x, y: 50 < x < 78 and 20 < y < 40)


def tomb_wrap(fi, f):
    def draw(f_, rim):
        return scarab_draw(f_, rim)
    def bg(s, f_, m):
        vault_bg(s, f_, m); coins_fg(s, f_, m, 64, 96, 64)
    return card(f, 'ruin', draw, (64, 30), glow=(64, 56, 46), horizon_y=80, bg=bg, avoid=lambda x, y: 50 < x < 78 and 20 < y < 40)


# ===================================================================== Candle Wisp: the flame that never went out, firing a wax bolt
def candle_draw(f, rim):
    place(rot=0, cx=64, cy=60, k=1.0, dx=0, dy=0)
    pt = Painter(rim_col=rim, seed=307, key=(-0.4, -0.8, 0.45))
    wx = R(f, 'wax', 0); ds = R(f, 'dish', 0, default='brass'); fl = ramp(f.get('flame', 'fire'), None)
    pt.add(ell(64, 90, 26, 6), ds, thick=3, flat=0.4)
    pt.add(limb([(84, 90), (96, 88), (100, 82), (94, 80)], [3, 3, 2.4, 2]), ds, thick=1.2, seam=False)               # dish handle
    pt.add(blob([(48, 90), (48, 52), (52, 44), (76, 44), (80, 52), (80, 90), (64, 92)]), wx, thick=10,
           marks=[(limb([(52, 46), (50, 58), (52, 66)], [4, 3, 2]), [PAL.lighter(c, 1) for c in wx], 0.0)])
    for (x, y1) in [(54, 60), (74, 70), (62, 56)]: pt.add(limb([(x, 46), (x, y1)], [4, 3]), wx, thick=2, seam=False, cast=False)   # drips
    img = pt.render(); px = Px(img)
    px.line([(64, 44), (64, 38)], C('ink', 1))
    q = Painter(seed=308, outline=False, amb=0.7)
    q.add(blob([(56, 36), (64, 34), (72, 36), (70, 24), (64, 8), (58, 22)]), fl, thick=3, seam=False, cast=False)
    q.add(blob([(60, 36), (64, 34), (68, 36), (67, 28), (64, 18), (61, 28)]), fl[2:], thick=2, seam=False, cast=False)
    paste_over(px, q.render())
    px.stamp(56, 62, ['kk', 'kw'], {'k': INK, 'w': WHITE}); px.stamp(68, 62, ['kk', 'kw'], {'k': INK, 'w': WHITE})
    px.stamp(62, 70, ['k.k', '.k.'], {'k': INK})
    q2 = Painter(seed=309, outline=False, amb=0.6)                                                                    # the wax bolt flying off
    q2.add(limb([(76, 30), (94, 24), (112, 22)], [2, 4, 6]), wx, thick=2, seam=False, cast=False); paste_over(px, q2.render())
    q3 = Painter(seed=310, outline=False, amb=0.7); q3.add(ell(114, 22, 4, 3.4), fl[1:], thick=2, seam=False, cast=False); paste_over(px, q3.render())
    place()
    return px.img()


def candle_wisp(fi, f):
    fl = ramp(f.get('flame', 'fire'), None)
    return card(f, 'ruin', candle_draw, (62, 63), glow=None, horizon_y=80, bg=lambda s, f_, m: (library_bg(s, f_, m), s.glow(64, 26, [30, 18], [PAL.darker(fl[1], 1), fl[1]])),
                avoid=lambda x, y: 50 < x < 78 and 54 < y < 76)


# ===================================================================== Hoard Mimic: lid snapping open, the tongue lashing, coins flying
def mimic_draw(f, rim):
    place(rot=0, cx=64, cy=60, k=1.0, dx=0, dy=0)
    pt = Painter(rim_col=rim, seed=311, key=(-0.4, -0.8, 0.45))
    wd = R(f, 'wood', 0); mt = R(f, 'metal', 0, default='gold'); tg = R(f, 'tongue', 0, default='magic_pink')
    pt.add(poly([(30, 44), (30, 28), (34, 20), (44, 14), (84, 14), (94, 20), (98, 28), (98, 44)]), wd, thick=8, flat=0.3, bias=-0.04,
           marks=[(poly([(28, 38), (102, 38), (102, 42), (28, 42)]), mt, 0.0), (poly([(46, 10), (50, 10), (50, 44), (46, 44)]), mt, 0.0), (poly([(80, 10), (84, 10), (84, 44), (80, 44)]), mt, 0.0)])
    pt.add(blob([(34, 44), (64, 50), (94, 44), (92, 52), (64, 56), (36, 52)]), [C('berry', 0)] * 2 + [C('berry', 1)] * 3, thick=3)       # the maw inside
    pt.add(poly([(28, 52), (100, 52), (98, 92), (30, 92)]), wd, thick=8, flat=0.4,
           marks=[(poly([(28, 52), (100, 52), (100, 56), (28, 56)]), mt, 0.0), (poly([(46, 52), (50, 52), (50, 92), (46, 92)]), mt, 0.0),
                  (poly([(80, 52), (84, 52), (84, 92), (80, 92)]), mt, 0.0), (poly([(28, 88), (100, 88), (100, 92), (28, 92)]), mt, 0.0)])
    pt.add(limb([(64, 54), (76, 62), (96, 64), (112, 56), (118, 46)], [8, 7, 6, 5, 3], n=10), tg, thick=3, seam='all')          # tongue lashing out
    img = pt.render(); px = Px(img)
    for k in range(9):                                                                                                # teeth on lid and base
        x = 36 + k * 7; px.stamp(x, 42, ['w', 'w', '.'], {'w': WHITE}); px.stamp(x + 3, 52, ['.', 'w', 'w'], {'w': WHITE})
    for (x, y) in [(46, 30), (80, 30)]: px.stamp(x, y, ['eee', 'ehe'], {'e': C(*f['eye']) if f.get('eye') else C('petal_yellow', 4), 'h': WHITE})
    px.stamp(62, 66, ['.mm.', 'mkkm', '.mm.'], {'m': mt[2], 'k': INK})                                                       # keyhole lock
    g = ramp('gold', None); q = Painter(seed=312)
    for (x, y) in [(20, 30), (108, 30), (14, 50), (116, 74), (24, 16), (104, 12)]:
        q.add(ell(x, y, 2.4, 1.6, 30), g, thick=1, seam=False)
    paste_over(px, q.render())
    extras(px, f, spine=None, head=None)
    if f.get('horns'): horns(px, R(f, 'horns', 0), (38, 20), (30, 6), w=3.4); horns(px, R(f, 'horns', 0), (90, 20), (98, 6), w=3.4)
    place()
    return px.img()


def mimic(fi, f):
    def bg(s, f_, m):
        vault_bg(s, f_, m); coins_fg(s, f_, m, 64, 100, 70)
    g = dict(f); g.pop('horns', None)
    def draw(f_, rim):
        h = dict(f_); return mimic_draw(f, rim)
    return card(f, 'ruin', draw, (48, 31), glow=(64, 50, 48), horizon_y=80, bg=bg, avoid=lambda x, y: 36 < x < 92 and 24 < y < 40)


# ===================================================================== Ledge Gargoyle: the stone dive off its ledge
def gargoyle_draw(f, rim):
    place(rot=0, cx=64, cy=56, k=1.0, dx=0, dy=0)
    pt = Painter(rim_col=rim, seed=313, key=(-0.4, -0.8, 0.45))
    body = R(f, 'body', main=True); bel = R(f, 'belly'); wg = R(f, 'wing', 0, default='slate'); hr = R(f, 'horn', -1, default='marble')
    cl = ramp(f.get('claw', 'stone'), None)
    # crouched on the ledge, leaning out over the drop: the far wing half open behind its back
    pt.add(poly([(52, 42), (44, 24), (34, 10), (20, 2), (8, 6), (14, 12), (6, 16), (16, 20), (8, 28), (20, 30), (16, 38), (30, 40), (42, 50)]), wg, thick=3,
           bias=-0.12, flat=0.4)
    pt.add(limb([(52, 42), (36, 12), (20, 2)], [4, 3, 1.6]), body, thick=1.4, seam=False, cast=False, bias=-0.12, flat=0.3)
    pt.add(limb([(56, 70), (66, 64), (68, 78), (72, 80)], [8, 7, 5, 5]), body, flat=0.3, bias=-0.14)                    # far leg, knee up
    pt.add(limb([(44, 72), (34, 82), (30, 92), (36, 100)], [5, 4, 3, 2]), body, thick=1.6, flat=0.3)                    # tail hanging over the edge
    pt.add(tri((34, 98), (40, 98), (37, 104)), body, flat=0.3, cast=False)
    pt.add(blob([(44, 72), (42, 54), (50, 40), (64, 34), (78, 38), (84, 52), (78, 68), (60, 76)]), body, thick=10, flat=0.3,
           marks=[(blob([(66, 48), (82, 50), (78, 66), (64, 72)]), bel, 0.2, 0.06)])
    pt.add(limb([(50, 68), (64, 62), (66, 76), (74, 80)], [11, 9, 6, 6]), body, flat=0.3, seam='all')                  # near leg crouched, knee up
    pt.add(limb([(76, 44), (84, 60), (88, 76), (92, 80)], [7, 6, 5, 5]), body, flat=0.3, seam='all')                   # arm down to the ledge, gripping it
    pt.add(poly([(58, 40), (56, 22), (50, 10), (46, 18), (48, 32), (52, 44)]), wg, thick=2.4, flat=0.4)                 # near wing folded up
    pt.add(blob([(76, 34), (82, 26), (92, 24), (102, 30), (106, 38), (100, 46), (88, 46), (80, 42)]), body, thick=7, flat=0.25)   # head thrust forward
    img = pt.render(); px = Px(img)
    horns(px, hr, (84, 26), (74, 14), w=3.2, back=((90, 25), (88, 12)))
    eye_px(px, 94, 31, f, default=('petal_yellow', 4))
    px.stamp(96, 39, ['wkwkw', '.www.'], {'w': WHITE, 'k': INK})
    for (x, y) in [(92, 81), (94, 81), (96, 81), (72, 81), (74, 81), (76, 81)]: px.stamp(x, y, ['c', 'c'], {'c': cl[-1]})   # claws hooked over the edge
    place()
    return px.img()


def ledge_bg(s, f, mood):
    pt = Painter(seed=314, key=(-0.4, -0.8, 0.45))
    st = ramp('stone', None)
    pt.add(poly([(-10, 80), (100, 80), (100, 86), (-10, 86)]), st, thick=2, flat=0.5)
    pt.add(poly([(-10, 86), (94, 86), (94, 140), (-10, 140)]), st, thick=6, flat=0.5,
           marks=[(poly([(-10, 94 + k * 10), (94, 94 + k * 10), (94, 95 + k * 10), (-10, 95 + k * 10)]), [PAL.darker(c, 1) for c in st], 0.0) for k in range(4)])
    s.over(pt.render())
    for (x, w_, h_) in [(44, 10, 30), (74, 14, 40), (110, 10, 26)]:                                                  # towers far below
        s.fill((np.abs(s.xx - x) < w_ / 2) & (s.yy > 82 - h_) & (s.yy < 90), PAL.darker(mood_cols('ruin', mood)['far'], 1))


def gargoyle(fi, f):
    return card(f, 'ruin', gargoyle_draw, (94, 32), glow=(64, 46, 46), horizon_y=86, bg=ledge_bg, moods={'base': 'night'},
                avoid=lambda x, y: 78 < x < 104 and 22 < y < 42)


# ===================================================================== Archive Serpent: coiled on the old books, fanning its ink
def archive_draw(f, rim):
    place(rot=0, cx=64, cy=60, k=1.0, dx=0, dy=0)
    pt = Painter(rim_col=rim, seed=315, key=(-0.4, -0.8, 0.45))
    body = R(f, 'body', main=True, shift=0); bel = R(f, 'belly'); pat = R(f, 'pat', 0, default='gold'); hr = R(f, 'horn', -1, default='gold')
    bands = lambda pts: [(limb([(x - 1.5, y - 8), (x + 1.5, y + 8)], [2.4, 2.4]), pat, 0.0) for (x, y) in pts] if f.get('bands') else []
    pt.add(limb([(22, 88), (40, 80), (64, 82), (90, 84), (104, 92)], [12] * 5, n=8), body, thick=5, bias=-0.08, marks=bands([(40, 80), (64, 82), (88, 84)]))
    pt.add(limb([(100, 80), (84, 70), (64, 68), (44, 70), (34, 62), (40, 48), (56, 40), (70, 34)], [12, 12, 11, 11, 10, 10, 9, 9], n=8), body, thick=5,
           marks=bands([(84, 70), (64, 68), (44, 70), (40, 50)]) + [(limb([(98, 84), (82, 74), (62, 72), (44, 74)], [3, 3, 3, 3], n=8), bel, 0.0)])
    fan = None                                                                                                        # the ink fan: a ribbed frill
    for k in range(7):
        a = math.radians(-160 + k * 22); e = limb([(72, 32), (72 + 22 * math.cos(a), 32 + 18 * math.sin(a))], [3, 5]); fan = e if fan is None else fan | e
    pt.add(fan, bel, thick=2, flat=0.4, seam='all', marks=[(limb([(72, 32), (72 + 22 * math.cos(math.radians(-160 + k * 22)), 32 + 18 * math.sin(math.radians(-160 + k * 22)))], [1, 1]), PAL_STEP(body), 0.0) for k in range(7)])
    pt.add(blob([(66, 30), (72, 22), (82, 22), (90, 26), (90, 32), (80, 34), (70, 34)]), body, thick=5)
    img = pt.render(); px = Px(img)
    horns(px, hr, (74, 22), (70, 12), w=2.6)
    eye_px(px, 80, 25, f, default=('petal_yellow', 4))
    px.line([(90, 30), (96, 31), (98, 29)], C('petal_red', 3))
    rng = np.random.RandomState(4)                                                                                     # ink drops flung from the fan
    for i in range(14):
        x = rng.uniform(46, 104); y = rng.uniform(2, 30); px.stamp(x, y, ['kk', 'k.'], {'k': C('ink', 1)})
    place()
    return px.img()


def books_fg(s, f, mood):
    pt = Painter(seed=316, key=(-0.4, -0.8, 0.45))
    for (x, y, w, h_, c) in [(10, 100, 30, 6, 'cloth_red'), (14, 94, 24, 6, 'cloth_blue'), (96, 100, 34, 6, 'leather'), (100, 94, 26, 6, 'cloth_green'),
                             (40, 104, 56, 6, 'cloth_purple')]:
        pt.add(poly([(x, y), (x + w, y), (x + w, y + h_), (x, y + h_)]), ramp(c, None), thick=2, flat=0.5,
               marks=[(poly([(x + w - 3, y), (x + w, y), (x + w, y + h_), (x + w - 3, y + h_)]), ramp('ui_paper', None), 0.0)])
    s.over(pt.render())


def archive_serpent(fi, f):
    return card(f, 'ruin', archive_draw, (80, 26), glow=(64, 50, 46), horizon_y=86, bg=library_bg, fg=books_fg, avoid=lambda x, y: 64 < x < 96 and 14 < y < 36)


CARDS = {'rust_knight': rust_knight, 'tomb_scarab': tomb_wrap, 'candle_wisp': candle_wisp, 'mimic': mimic, 'gargoyle': gargoyle,
         'archive_serpent': archive_serpent}
