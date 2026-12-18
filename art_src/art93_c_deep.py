# 0.92.2 new card pictures: the Crystal Hollows and the caves (Shard Lizard, Prism Moth, Crystal Golem, Glimmer Wisp, Star Stag,
# Gem Serpent, Cave Bat, Ore Crawler, Pale Newt, Deep Slime, Tunnel Worm).
import math
import numpy as np
from art93_kit import *          # noqa: F401,F403
from art93_scenes import *       # noqa: F401,F403
from art93_c_a import eye_px, INK, WHITE, PAL_STEP, moth_draw
from art93_c_b import crystal_fg, stalag_fg
from art93_c_meadow import slime_core, stag_core, antlers
from art93_c_dry import golem_core
from art93_c_wood import bat_draw
from art93_c_cold import wisp_draw


def moon_bg(s, f, mood, x=104, y=14):
    if mood in ('base', 'night', 'dusk', 'wild'):
        s.disc(x, y, 11, C('snow', 7)); s.disc(x + 3, y - 2, 3, C('snow', 6)); s.disc(x - 3, y + 4, 2, C('snow', 6))


def rainbow(px, origin, ang0, ang1, L=50, seed=1):
    cols = [C('petal_red', 3), C('cloth_orange', 3), C('petal_yellow', 3), C('leaf', 3), C('petal_blue', 3), C('petal_violet', 3)]
    for k, c in enumerate(cols):
        a = math.radians(ang0 + (ang1 - ang0) * k / (len(cols) - 1))
        px.line([origin, (origin[0] + L * math.cos(a), origin[1] + L * math.sin(a))], c)


# ===================================================================== Shard Lizard: hissing on its rock under the full moon, spines alight
def shard_draw(f, rim):
    place(rot=0, cx=64, cy=60, k=1.0, dx=0, dy=0)
    pt = Painter(rim_col=rim, seed=271, key=(-0.4, -0.8, 0.45))
    body = R(f, 'body', main=True); bel = R(f, 'belly'); mw = ramp(f.get('maw', 'berry'), None)
    pt.add(limb([(40, 70), (32, 78), (26, 84)], [6, 4.6, 4]), body, bias=-0.14)
    pt.add(limb([(78, 66), (86, 74), (92, 80)], [6, 4.6, 4]), body, bias=-0.14)
    pt.add(limb([(2, 82), (16, 78), (32, 72), (52, 66), (72, 62), (86, 58)], [2, 5, 9, 12, 12, 11], n=10), body, thick=5,
           marks=[(limb([(20, 82), (40, 76), (60, 72), (80, 66)], [3, 4, 4, 4]), bel, 0.0, 0.06)])
    pt.add(limb([(46, 72), (40, 82), (34, 88)], [7, 5, 4.4]), body, seam='all')
    pt.add(limb([(80, 64), (90, 72), (98, 78)], [7, 5, 4.4]), body, seam='all')
    pt.add(blob([(84, 50), (96, 46), (108, 48), (118, 52), (118, 56), (106, 58), (92, 60), (84, 58)]), body, thick=5)
    pt.add(blob([(92, 58), (104, 60), (116, 58), (110, 64), (98, 64)]), body, thick=2.4, bias=-0.06)
    img = pt.render(); px = Px(img)
    eye_px(px, 100, 49, f, default=('petal_yellow', 3))
    px.stamp(104, 57.5, ['mmmmmmmmmmmm', '.mmmmmmmmm..'], {'m': mw[0]})
    for x in range(105, 117, 3): px.dot(x, 57, WHITE)
    cr = R(f, 'crystals', 0, default='crystal_blue') if f.get('crystals') else ramp('crystal_blue', None)
    spikes(px, cr, [(30, 70), (40, 66), (50, 62), (60, 60), (70, 58), (80, 56), (90, 50)], h=12, w=4, lean=-0.1)
    if f.get('spikes') and not f.get('crystals'): spikes(px, R(f, 'spikes', 0), [(40, 66), (60, 60), (80, 56)], h=8, w=3)
    extras(px, f, spine=None, head=(102, 44), hscale=0.8)
    place()
    return px.img()


def crystal_rock_bg(s, f, mood):
    moon_bg(s, f, mood)
    pt = Painter(seed=272, key=(-0.4, -0.8, 0.45))
    rk = ramp('ground_crystal', None)
    pt.add(blob([(-6, 108), (-2, 86), (30, 78), (90, 76), (126, 82), (140, 108)]), rk, thick=10, flat=0.4)
    s.over(pt.render())


def shard_lizard(fi, f):
    return card(f, 'crystal', shard_draw, (100, 50), glow=(64, 56, 44), horizon_y=64, bg=crystal_rock_bg,
                avoid=lambda x, y: 84 < x < 120 and 40 < y < 64)


# ===================================================================== Prism Moth: its wings throwing light in every colour
def prism_moth(fi, f):
    def draw(f_, rim):
        g = dict(f_); g['band'] = f_.get('spot', 'petal_violet'); g['band_first'] = f_.get('spot_first', 2); g['legs'] = f_.get('leg', 'crystal_violet')
        img = moth_draw(g, rim)
        px = Px(img); place()
        rainbow(px, (20, 22), 180, 230, 40); rainbow(px, (110, 16), -50, 0, 40)
        return px.img()
    return card(f, 'crystal', draw, (62, 38), glow=(64, 46, 46), horizon_y=72, fg=crystal_fg, avoid=lambda x, y: 48 < x < 80 and 26 < y < 50)


# ===================================================================== Crystal Golem: humming, a prism lance of light from its chest
def cgolem_draw(f, rim):
    place(rot=0, cx=64, cy=60, k=1.0, dx=0, dy=0)
    pt = Painter(rim_col=rim, seed=273, key=(-0.4, -0.8, 0.45))
    st = R(f, 'body', main=True); acc = R(f, 'acc', 0, default='salt'); cr = R(f, 'crest', 0, default='crystal_pink')
    golem_core(pt, st, [PAL.darker(c, 1) for c in st])
    img = pt.render(); px = Px(img)
    spikes(px, cr, [(28, 28), (34, 25), (40, 27), (88, 27), (94, 25), (100, 28), (56, 14), (64, 11), (72, 14)], h=13, w=4.6, lean=0)
    q = Painter(seed=274, outline=False, amb=0.7); q.add(ell(64, 52, 7, 7), cr, thick=3, seam=False, cast=False); paste_over(px, q.render())
    rainbow(px, (64, 52), -8, 8, 70)                                                                                   # the prism lance
    ey = C(*f['eye']) if f.get('eye') else WHITE
    px.stamp(58, 22, ['eeee..eeee', 'ehhe..ehhe'], {'e': cr[2], 'h': ey})
    for k in range(3): px.stamp(14 - k * 4, 30 + k * 8, ['w'], {'w': acc[-1]})                                          # the hum: little rings of light
    place()
    return px.img()


def crystal_golem(fi, f):
    from art93_c_dry import quake_fg
    return card(f, 'crystal', cgolem_draw, (63, 23), glow=(64, 50, 50), horizon_y=62, fg=crystal_fg, avoid=lambda x, y: 52 < x < 76 and 14 < y < 30)


# ===================================================================== Glimmer Wisp: a curious light, darting closer
def glimmer_draw(f, rim):
    place(rot=0, cx=64, cy=50, k=1.0, dx=0, dy=0)
    pt = Painter(rim_col=rim, seed=275, key=(-0.4, -0.8, 0.45), amb=0.35)
    body = R(f, 'body', main=True); bel = R(f, 'belly', -1, default=f['body']); tl = R(f, 'tail', -1, default=f['body'])
    cx, cy = 74, 44
    pt.add(limb([(cx - 6, cy + 2), (cx - 26, cy + 8), (cx - 46, cy + 2), (cx - 62, cy - 10)], [14, 11, 7, 2], n=10), tl, thick=4, seam=False, fur=0.15, flow=170)
    star = poly([(cx, cy - 22), (cx + 5, cy - 5), (cx + 22, cy), (cx + 5, cy + 5), (cx, cy + 22), (cx - 5, cy + 5), (cx - 22, cy), (cx - 5, cy - 5)])
    pt.add(star | ell(cx, cy, 10, 10), body, thick=8, marks=[(ell(cx + 2, cy + 3, 6, 5), bel, 0.0)])
    img = pt.render(); px = Px(img)
    ey = C(*f['eye']) if f.get('eye') else C('magic_pink', 0)
    px.stamp(cx - 5, cy - 3, ['ee', 'eh'], {'e': ey, 'h': WHITE}); px.stamp(cx + 3, cy - 3, ['ee', 'he'], {'e': ey, 'h': WHITE})
    px.stamp(cx - 1, cy + 3, ['.e.'], {'e': ey})
    for (x, y) in [(cx - 30, cy - 16), (cx + 28, cy - 22), (cx + 26, cy + 18), (cx - 40, cy + 16), (cx - 14, cy + 26), (cx + 8, cy - 32)]:
        px.stamp(x - 1, y - 1, ['.w.', 'www', '.w.'], {'w': tl[-1]})
    extras(px, f, spine=None, head=(cx - 2, cy - 20), hscale=0.7)
    place()
    return px.img()


def glimmer_wisp(fi, f):
    return card(f, 'crystal', glimmer_draw, (74, 42), glow=(72, 44, 40), horizon_y=68, fg=crystal_fg, avoid=lambda x, y: 54 < x < 96 and 24 < y < 64)


# ===================================================================== Star Stag: very rarely seen, stars falling round its antlers
def starstag_draw(f, rim):
    place(rot=0, cx=64, cy=96, k=0.88, dx=-2, dy=0)
    pt = Painter(rim_col=rim, seed=277)
    body = R(f, 'body', main=True); bel = R(f, 'belly'); hf = R(f, 'hoof', 0); fc = R(f, 'face', -1, default=f['body'])
    mn = R(f, 'mane', -1, default=f.get('face')); tf = R(f, 'tuft', -1, default=f.get('mane'))
    ex, ey = stag_core(pt, f, body, bel, hf, fc, None)
    pt.add(ell(25, 50, 3.4, 4.4, 20), tf, thick=2, cast=False, fur=0.2, flow=100)                                      # a short tail
    img = pt.render(); px = Px(img)
    for (x, y) in [(44, 50), (50, 47), (57, 49), (63, 46), (70, 49), (48, 55), (60, 53), (88, 34), (86, 42)]:      # starlight in its coat
        px.dot(x, y, mn[-1]); px.dot(x + 1, y, mn[2])
    antlers(px, ramp(f.get('antler', 'gold'), None), (92, 20), 1.15, tips=4)
    eye_px(px, ex, ey + 1, f, big=True, default=('cloth_navy', 0))
    px.stamp(105, 30, ['kk'], {'k': INK})
    tip = ramp(f.get('antler_tip', 'magic_violet'), None)
    for (x, y) in [(70, 4), (84, -6), (100, -1), (108, 10), (64, 14)]:
        px.stamp(x - 2, y - 2, ['..t..', '..t..', 'tthtt', '..t..', '..t..'], {'t': tip[2], 'h': WHITE})
    extras(px, f, spine=[(44, 44), (54, 43), (64, 43)], head=None)
    place()
    return px.img()


def starfall_bg(s, f, mood):
    rng = np.random.RandomState(8)
    for i in range(5):
        x = rng.uniform(10, 124); y = rng.uniform(-20, 30); L = rng.uniform(8, 16)
        s.fill((np.abs((s.yy - y) - (s.xx - x) * 0.5) < 0.6) & (s.xx > x - L) & (s.xx < x), C('snow', 6))
        s.fill((np.abs(s.xx - x) < 0.8) & (np.abs(s.yy - y) < 0.8), C('snow', 7))


def star_stag(fi, f):
    return card(f, 'crystal', starstag_draw, (86, 42), glow=(60, 50, 44), horizon_y=64, shadow=(56, 99, 34, 3), bg=starfall_bg, fg=crystal_fg,
                moods={'base': 'night'}, avoid=lambda x, y: 80 < x < 108 and 18 < y < 40)


# ===================================================================== Gem Serpent: coiled round the biggest sparkle in the hollow
def gemserp_draw(f, rim):
    place(rot=0, cx=64, cy=60, k=1.0, dx=0, dy=0)
    pt = Painter(rim_col=rim, seed=279, key=(-0.4, -0.8, 0.45))
    body = R(f, 'body', main=True); bel = R(f, 'belly'); pat = R(f, 'pat', 0, default=f.get('belly')); hr = R(f, 'horn', -1, default='salt')
    gem = ramp('crystal_pink', None) if f.get('pat') != 'crystal_pink' else ramp('crystal_blue', None)
    # one continuous coil wound round the gem: the turns behind it are drawn first, then the gem, then the turns in front
    pts = []
    for k in range(0, 93):
        th = k / 92.0 * 4.5 * math.pi - 0.5 * math.pi
        y = 96 - (th + 0.5 * math.pi) * 4.4; r = 14 + (y - 30) * 0.12
        pts.append((64 + r * math.sin(th), y, math.cos(th)))
    segs = []; cur = [pts[0]]
    for q in pts[1:]:
        if (q[2] > 0) == (cur[-1][2] > 0): cur.append(q)
        else: cur.append(q); segs.append(cur); cur = [q]
    segs.append(cur)
    def coil(seg, dl):
        P_ = [(x, y) for x, y, _ in seg]
        if len(P_) < 2: return
        pt.add(limb(P_, [10] * len(P_), n=2), body, thick=4.5, bias=dl, seam=False if dl == 0 else 'all',
               marks=[(ell(x, y, 2.4, 1.8), pat, 0.0) for (x, y) in P_[2:-2:5]] + [(limb([(x, y + 3) for x, y in P_], [3] * len(P_), n=2), bel, 0.0)])
    for sg in segs:
        if sg[len(sg) // 2][2] <= 0: coil(sg, -0.14)
    pt.add(poly([(48, 96), (44, 60), (56, 30), (64, 22), (72, 30), (84, 60), (80, 96)]), gem, thick=6, flat=0.6,
           marks=[(poly([(64, 22), (72, 30), (84, 60), (80, 96), (64, 96)]), [PAL.darker(c, 1) for c in gem], 0.0)])        # the great gem
    for sg in segs:
        if sg[len(sg) // 2][2] > 0: coil(sg, 0.0)
    ex_, ey_ = pts[-1][0], pts[-1][1]
    pt.add(limb([(ex_, ey_), (ex_ + 10, ey_ - 6), (88, 34)], [10, 10, 9]), body, thick=4.5,
           marks=[(limb([(ex_, ey_ + 3), (ex_ + 10, ey_ - 3), (88, 37)], [3, 3, 3]), bel, 0.0)])                                # the neck rising to the head
    pt.add(blob([(84, 34), (92, 26), (102, 24), (112, 28), (114, 34), (104, 38), (92, 40)]), body, thick=5)
    img = pt.render(); px = Px(img)
    horns(px, hr, (94, 26), (90, 16), w=2.4)
    eye_px(px, 100, 28, f, default=('petal_yellow', 3))
    px.line([(114, 32), (120, 33), (122, 31)], C('petal_red', 3))
    for (x, y) in [(58, 40), (66, 70), (52, 88)]: px.stamp(x, y, ['.w.', 'www', '.w.'], {'w': WHITE})
    extras(px, f, spine=None, head=(98, 24), hscale=0.7)
    place()
    return px.img()


def gem_serpent(fi, f):
    return card(f, 'crystal', gemserp_draw, (100, 28), glow=(64, 54, 46), horizon_y=64, fg=crystal_fg, avoid=lambda x, y: 88 < x < 118 and 18 < y < 40)


# ===================================================================== Cave Bat: the shriek dive, sound rippling out
def cave_bat(fi, f):
    def draw(f_, rim):
        img = bat_draw(f_, rim, cx=64, cy=48)
        px = Px(img)
        for r in (10, 16, 22):                                                                                          # the shriek
            for t in np.linspace(-0.8, 0.8, 30):
                px.dot(64 + r * math.sin(t), 46 + r * math.cos(t), C('light_cool', 2), raw=True)
        return px.img()
    return card(f, 'cave', draw, (64, 38), glow=(64, 46, 46), horizon_y=72, fg=stalag_fg, avoid=lambda x, y: 52 < x < 76 and 30 < y < 46)


# ===================================================================== Ore Crawler: chewing through the rock, ore glinting on its back
def crawler_draw(f, rim):
    place(rot=0, cx=64, cy=62, k=1.0, dx=0, dy=0)
    pt = Painter(rim_col=rim, seed=281, key=(-0.4, -0.8, 0.45))
    body = R(f, 'body', main=True); hd = R(f, 'head', -1, default=f['body']); lg = R(f, 'leg', -1, default=f.get('head')); ore = R(f, 'ore', -1, default='copper')
    jw = R(f, 'jaw', -1, default=f.get('head'))
    for i in range(7):
        x = 24 + i * 11
        pt.add(limb([(x, 78), (x - 3, 88), (x - 6, 92)], [3, 2.4, 2]), lg, thick=1.2, seam='all', bias=-0.1 if i % 2 else 0)
    for i in range(7):                                                                                                 # plated segments, back to front
        x = 18 + i * 12
        pt.add(blob([(x - 7, 82), (x - 8, 66), (x - 2, 52 - math.sin(i / 6 * math.pi) * 6), (x + 6, 52 - math.sin(i / 6 * math.pi) * 6), (x + 9, 66), (x + 8, 82)]),
               body, thick=8, seam='all')
    pt.add(blob([(94, 64), (100, 56), (110, 56), (116, 64), (116, 76), (106, 80), (96, 78)]), hd, thick=6)
    pt.add(limb([(114, 72), (122, 70), (126, 64)], [4, 3, 1.6]), jw, thick=1.4, seam='all')
    pt.add(limb([(112, 78), (122, 80), (126, 76)], [4, 3, 1.6]), jw, thick=1.4, seam='all')
    img = pt.render(); px = Px(img)
    for (x, y, h_) in [(30, 50, 8), (42, 46, 10), (54, 44, 12), (66, 44, 10), (78, 46, 9)]:
        spikes(px, ore, [(x, y)], h=h_, w=4.6, lean=0)
    eye_px(px, 108, 62, f, default=('cloth_brown', 0))
    for (a, b) in [((110, 58), (118, 48)), ((112, 60), (124, 54))]: px.line([a, b], lg[1])
    q = Painter(seed=282)
    for (x, y, r) in [(128, 72, 2), (124, 84, 1.6), (130, 62, 1.4)]: q.add(ell(x, y, r, r), ramp('stone', None), thick=1, seam=False)
    paste_over(px, q.render())
    place()
    return px.img()


def ore_crawler(fi, f):
    def bg(s, f_, m):
        pt = Painter(seed=283, key=(-0.4, -0.8, 0.45)); st = ramp('stone', None)
        pt.add(blob([(118, 104), (120, 60), (130, 40), (142, 40), (142, 104)]), st, thick=8, flat=0.5)
        s.over(pt.render())
    return card(f, 'cave', crawler_draw, (108, 63), glow=(64, 60, 46), horizon_y=72, shadow=(62, 94, 50, 3.5), bg=bg, fg=stalag_fg,
                avoid=lambda x, y: 98 < x < 120 and 54 < y < 72)


# ===================================================================== Pale Newt: blind in its pool, gills fanned, sensing for us
def newt_draw(f, rim):
    place(rot=0, cx=64, cy=60, k=1.0, dx=0, dy=0)
    pt = Painter(rim_col=rim, seed=285, key=(-0.4, -0.8, 0.45))
    body = R(f, 'body', main=True); bel = R(f, 'belly'); gl = R(f, 'gill', 0, default='cloth_pink'); fn = R(f, 'fin', 0, default=f.get('belly'))
    pt.add(limb([(40, 72), (34, 80), (28, 84)], [5, 4, 3.6]), body, bias=-0.14)
    pt.add(limb([(78, 68), (86, 74), (92, 78)], [5, 4, 3.6]), body, bias=-0.14)
    pt.add(limb([(2, 72), (18, 70), (36, 70), (56, 66), (76, 64), (88, 60)], [6, 9, 11, 12, 12, 11], n=10), body, thick=5,
           marks=[(limb([(4, 66), (20, 64), (36, 64)], [5, 4, 2]), fn, 0.0), (limb([(24, 76), (44, 74), (64, 70), (82, 66)], [3, 4, 4, 4]), bel, 0.0, 0.06)])
    pt.add(limb([(46, 74), (42, 82), (38, 88)], [6, 4.6, 4]), body, seam='all')
    pt.add(limb([(80, 66), (90, 74), (96, 80)], [6, 4.6, 4]), body, seam='all')
    pt.add(blob([(84, 50), (96, 46), (110, 48), (118, 54), (116, 62), (104, 64), (90, 62), (84, 58)]), body, thick=6)
    for (base, tip) in [((92, 48), (86, 36)), ((96, 46), (94, 32)), ((100, 46), (104, 34)), ((90, 54), (80, 46))]:       # feathery gills
        m = limb([base, tip], [3.4, 2])
        for k in range(1, 4):
            t = k / 4.0; x = base[0] + (tip[0] - base[0]) * t; y = base[1] + (tip[1] - base[1]) * t; m |= ell(x - 1.6, y, 1.6, 1.2)
        pt.add(m, gl, thick=1.2, seam=False, cast=False)
    img = pt.render(); px = Px(img)
    px.stamp(104, 52, ['kk'], {'k': PAL.darker(body[1], 1)})                                                            # sightless eye
    px.line([(106, 59), (112, 60), (117, 58)], PAL.darker(body[0], 1))
    extras(px, f, spine=[(40, 66), (56, 62), (72, 60)], head=(104, 46), hscale=0.8)
    place()
    return px.img()


def cavepool_bg(s, f, mood):
    w = ramp('water_teal', None)
    if mood in ('night', 'dusk'): w = [PAL.darker(c, 1) for c in w]
    s.fill((((s.xx - 64) / 70) ** 2 + ((s.yy - 92) / 12) ** 2) <= 1, w[2])
    for y in (88, 94, 100): s.fill((np.abs(s.yy - y - np.sin(s.xx * 0.3) * 0.8) < 0.5) & (np.sin(s.xx * 0.5 + y) > 0.4), w[-1])


def blind_newt(fi, f):
    return card(f, 'cave', newt_draw, (104, 52), glow=(64, 60, 44), horizon_y=72, bg=cavepool_bg, fg=stalag_fg, avoid=lambda x, y: 82 < x < 120 and 30 < y < 64)


# ===================================================================== Deep Slime: the gem inside it bursting with light
def deep_draw(f, rim):
    place(rot=0, cx=64, cy=60, k=1.0, dx=0, dy=0)
    pt = Painter(rim_col=rim, seed=287, key=(-0.4, -0.8, 0.45), amb=0.3)
    body = R(f, 'body', main=True); gm = R(f, 'gem', 0, default='crystal_blue')
    slime_core(pt, None, body, body, cx=64, cy=66, w=32, h=30, squash=-0.1)
    img = pt.render(); px = Px(img)
    q = Painter(seed=288, key=(-0.4, -0.8, 0.45))
    q.add(poly([(64, 52), (74, 62), (64, 76), (54, 62)]), gm, thick=3, seam=False, flat=0.7,
          marks=[(poly([(64, 52), (74, 62), (64, 62)]), [PAL.lighter(c, 1) for c in gm], 0.0)])
    paste_over(px, q.render())
    for a in range(0, 360, 45):                                                                                       # the glint burst
        r = math.radians(a); px.line([(64 + 14 * math.cos(r), 64 + 14 * math.sin(r)), (64 + 22 * math.cos(r), 64 + 22 * math.sin(r))], gm[-1])
    px.stamp(42, 46, ['.ww', 'www', 'w..'], {'w': C('crystal_blue', -1)})
    ey = C(*f['eye']) if f.get('eye') else WHITE
    px.stamp(54, 54, ['ee', 'ek'], {'e': ey, 'k': INK}); px.stamp(72, 54, ['ee', 'ke'], {'e': ey, 'k': INK})
    extras(px, f, spine=[(52, 40), (64, 36), (76, 40)], head=None)
    place()
    return px.img()


def gloom_slime(fi, f):
    return card(f, 'cave', deep_draw, (64, 56), glow=(64, 60, 46), horizon_y=72, shadow=(64, 98, 32, 3), fg=stalag_fg, avoid=lambda x, y: 44 < x < 84 and 40 < y < 80)


# ===================================================================== Tunnel Worm: bursting through the wall, ring of teeth open
def worm_draw(f, rim):
    place(rot=0, cx=64, cy=56, k=1.0, dx=0, dy=0)
    pt = Painter(rim_col=rim, seed=289, key=(-0.4, -0.8, 0.45))
    body = R(f, 'body', main=True); bel = R(f, 'belly'); rg = ramp(f.get('ring', 'skin_5'), None); lp = R(f, 'lip', 0, default='cloth_pink')
    path = [(12, 98), (20, 80), (34, 64), (52, 52), (70, 46)]
    pt.add(limb(path, [20, 24, 28, 32, 36], n=10), body, thick=12,
           marks=[(limb([(p[0] + 4, p[1] + 6) for p in path], [6, 8, 9, 10, 10], n=10), bel, 0.0, 0.06)] +
                 [(limb([(p[0] - 9, p[1] - 9), (p[0] + 9, p[1] + 9)], [2.4, 2.4]), [PAL.darker(c, 1) for c in body], 0.0) for p in path[1:4]])
    pt.add(ell(84, 42, 22, 26, -20), body, thick=12)                                                                   # the head end, facing us
    pt.add(ell(86, 41, 17, 21, -20), lp, thick=8)
    img = pt.render(); px = Px(img)
    q = Painter(seed=290, outline=False, amb=0.2); q.add(ell(87, 41, 11, 14, -20), ramp('ink', None), thick=4, seam=False, cast=False); paste_over(px, q.render())
    for k in range(18):                                                                                               # the ring of teeth
        a = k / 18 * 2 * math.pi
        x0 = 87 + 14 * math.cos(a) * 0.85; y0 = 41 + 17 * math.sin(a); x1 = 87 + 10 * math.cos(a) * 0.85; y1 = 41 + 12 * math.sin(a)
        px.line([(x0, y0), (x1, y1)], WHITE)
    for k in range(10):
        a = k / 10 * 2 * math.pi; px.dot(87 + 6 * math.cos(a), 41 + 8 * math.sin(a), C('salt', 3))
    extras(px, f, spine=[(30, 60), (46, 50), (60, 44)], head=None)
    place()
    return px.img()


def worm_bg(s, f, mood):
    st = ramp('stone', None)
    s.fill((((s.xx - 10) / 22) ** 2 + ((s.yy - 104) / 14) ** 2) <= 1, st[0])                                       # the hole it came from
    q = Painter(seed=291)
    for (x, y, r) in [(36, 96, 3), (12, 82, 2.4), (30, 80, 2), (116, 30, 2.4), (122, 50, 2)]:
        q.add(blob([(x - r, y), (x, y - r), (x + r, y + 0.4), (x, y + r)]), st, thick=1.2, seam=False)
    s.over(q.render())


def tunnel_worm(fi, f):
    return card(f, 'cave', worm_draw, (86, 40), glow=(80, 44, 46), horizon_y=72, bg=worm_bg, avoid=lambda x, y: 66 < x < 108 and 16 < y < 68)


CARDS = {'shard_lizard': shard_lizard, 'prism_moth': prism_moth, 'crystal_golem': crystal_golem, 'glimmer_wisp': glimmer_wisp, 'star_stag': star_stag,
         'gem_serpent': gem_serpent, 'cave_bat': cave_bat, 'ore_crawler': ore_crawler, 'blind_newt': blind_newt, 'gloom_slime': gloom_slime,
         'tunnel_worm': tunnel_worm}
